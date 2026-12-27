"""Known values for the tests, calculated without our Verilog.
usage: python3 test/vectors.py [folder]          default: build/vectors

One round: a model of FIPS 180-4 of its own, which is itself compared with Python's hashlib.
Whole messages: hashlib, and the 80 bytes at the head of bitcoin block 957,382."""
import hashlib, random, struct, sys
from pathlib import Path

# The head of block 957,382 (10 July 2026), and its hash. Any node or block explorer gives you the same:
# https://blockstream.info/api/block/00000000000000000000f4f8c91a6c400c42a40577fafa2ca2231d78f1955424/header
HEADER = '00805921eca5f79eb92cd82f2b03f27908f20d8e4c04a1dc9adb0100000000000000000074be664d8cd17cf03870325b6cef5ee1b67dac1404937d3a12f629d1fc0d4afc5a67506a421a0217c201c981'
HASH = '00000000000000000000f4f8c91a6c400c42a40577fafa2ca2231d78f1955424'

M = 0xffffffff


def primes(n):
    p, x = [], 2
    while len(p) < n:
        if all(x % q for q in p): p.append(x)
        x += 1
    return p

def frac(p, root):                     # first 32 bits behind the point of a root
    n = p << (32 * root); lo, hi = 0, 1 << 80
    while lo < hi:
        m = (lo + hi + 1) // 2
        if m ** root <= n: lo = m
        else: hi = m - 1
    return lo & M
K = [frac(p, 3) for p in primes(64)]
H0 = [frac(p, 2) for p in primes(8)]
rot = lambda x, n: (x >> n | x << 32 - n) & M

def rnd(s, k, w):
    a, b, c, d, e, f, g, h = s
    t1 = h + (rot(e, 6) ^ rot(e, 11) ^ rot(e, 25)) + ((e & f) ^ (~e & g)) + k + w
    t2 = (rot(a, 2) ^ rot(a, 13) ^ rot(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))
    return [(t1 + t2) & M, a, b, c, (d + t1) & M, e, f, g]

def words(block):
    w = list(struct.unpack('>16I', block))
    for t in range(16, 64):
        s0 = rot(w[t-15], 7) ^ rot(w[t-15], 18) ^ w[t-15] >> 3
        s1 = rot(w[t-2], 17) ^ rot(w[t-2], 19) ^ w[t-2] >> 10
        w.append((w[t-16] + s0 + w[t-7] + s1) & M)
    return w
steps = []

def compress(h, block, log=False):
    s = list(h)
    for k, w in zip(K, words(block)):
        n = rnd(s, k, w)
        if log: steps.append((s, k, w, n))
        s = n
    return [(x + y) & M for x, y in zip(h, s)]

def pad(m): return m + b'\x80' + bytes((55 - len(m)) % 64) + struct.pack('>Q', 8 * len(m))

def sha(m, h=None, log=False, blocks=None):
    p, h = pad(m), H0
    for i in range(0, len(p), 64):
        n = compress(h, p[i:i+64], log)
        if blocks is not None: blocks.append((h, p[i:i+64], n))
        h = n
    return struct.pack('>8I', *h)
rng = random.Random(957382)
for n in range(200):
    m = rng.randbytes(n); assert sha(m) == hashlib.sha256(m).digest()
header = bytes.fromhex(HEADER)
blocks = []
two = b'abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq'
assert sha(b'abc', blocks=blocks).hex() == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
assert sha(two, blocks=blocks).hex() == '248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1'
first = sha(header, log=True, blocks=blocks); last = sha(first, log=True, blocks=blocks)
assert last == hashlib.sha256(hashlib.sha256(header).digest()).digest()
assert last[::-1].hex() == HASH
for _ in range(20): sha(rng.randbytes(rng.randrange(1, 200)), blocks=blocks)
for _ in range(2000):
    s = [rng.getrandbits(32) for _ in range(8)]; k, w = rng.getrandbits(32), rng.getrandbits(32)
    steps.append((s, k, w, rnd(s, k, w)))
for v in (0, M):                       # the corners
    steps.append(([v]*8, v, v, rnd([v]*8, v, v)))
hx = lambda ws: ''.join('%08x' % x for x in ws)
out = Path(sys.argv[1] if len(sys.argv) > 1 else 'build/vectors'); out.mkdir(parents=True, exist_ok=True)
(out / 'rounds.hex').write_text('\n'.join(hx(s) + hx([k, w]) + hx(n) for s, k, w, n in steps) + '\n')
(out / 'blocks.hex').write_text('\n'.join(hx(h) + m.hex() + hx(n) for h, m, n in blocks) + '\n')
print(len(steps), 'rounds,', len(blocks), 'blocks of 64 bytes; block', '957,382', 'gives', last[::-1].hex())
(out / 'sizes.vh').write_text(f"`define ROUNDS {len(steps)}\n`define BLOCKS {len(blocks)}\n")
