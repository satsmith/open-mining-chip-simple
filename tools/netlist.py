"""Calculates the finished circuit gate by gate, with nothing but Python, and compares it with known values.
usage: python3 tools/netlist.py [netlist]          default: result/sha256_round.nl.v.gz

What each cell does stands below, written from the public description of the library. All 2,194 rounds are calculated at once:
a wire is one long number, and each of its bits belongs to one round."""
import gzip, re, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]; file = Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'result/sha256_round.nl.v.gz'
text = gzip.open(file, 'rt').read() if file.suffix == '.gz' else file.read_text()
rounds = (root / 'build/vectors/rounds.hex').read_text().split(); N = len(rounds); ONE = (1 << N) - 1
n = lambda v: v ^ ONE
maj = lambda a, b, c: a & b | a & c | b & c
CELLS = {                                                                     # cell: {output: (inputs, what it does)}
    'inv': {'Y': ('A', n)}, 'bufinv': {'Y': ('A', n)}, **{k: {'X': ('A', lambda a: a)} for k in ('buf', 'clkbuf', 'clkdlybuf4s25')},
    'conb': {'HI': ('', lambda: ONE), 'LO': ('', lambda: 0)},
    'and2': {'X': ('A B', lambda a, b: a & b)}, 'or2': {'X': ('A B', lambda a, b: a | b)}, 'xor2': {'X': ('A B', lambda a, b: a ^ b)}, 'xnor2': {'Y': ('A B', lambda a, b: n(a ^ b))}, 'xor3': {'X': ('A B C', lambda a, b, c: a ^ b ^ c)},
    'nand2': {'Y': ('A B', lambda a, b: n(a & b))}, 'nand3': {'Y': ('A B C', lambda a, b, c: n(a & b & c))}, 'nand4': {'Y': ('A B C D', lambda a, b, c, d: n(a & b & c & d))}, 'nand2b': {'Y': ('A_N B', lambda a, b: n(n(a) & b))},
    'nor2': {'Y': ('A B', lambda a, b: n(a | b))}, 'nor3': {'Y': ('A B C', lambda a, b, c: n(a | b | c))}, 'nor2b': {'Y': ('A B_N', lambda a, b: n(a | n(b)))},
    'maj3': {'X': ('A B C', maj)}, 'mux2': {'X': ('A0 A1 S', lambda a, b, s: a & n(s) | b & s)},
    'fa': {'SUM': ('A B CIN', lambda a, b, c: a ^ b ^ c), 'COUT': ('A B CIN', maj)}, 'ha': {'SUM': ('A B', lambda a, b: a ^ b), 'COUT': ('A B', lambda a, b: a & b)},
    'a21o': {'X': ('A1 A2 B1', lambda a, b, c: a & b | c)}, 'a21oi': {'Y': ('A1 A2 B1', lambda a, b, c: n(a & b | c))}, 'a31o': {'X': ('A1 A2 A3 B1', lambda a, b, c, d: a & b & c | d)}, 'a31oi': {'Y': ('A1 A2 A3 B1', lambda a, b, c, d: n(a & b & c | d))},
    'a41oi': {'Y': ('A1 A2 A3 A4 B1', lambda a, b, c, d, e: n(a & b & c & d | e))}, 'a211oi': {'Y': ('A1 A2 B1 C1', lambda a, b, c, d: n(a & b | c | d))}, 'a311oi': {'Y': ('A1 A2 A3 B1 C1', lambda a, b, c, d, e: n(a & b & c | d | e))},
    'a221o': {'X': ('A1 A2 B1 B2 C1', lambda a, b, c, d, e: a & b | c & d | e)}, 'a221oi': {'Y': ('A1 A2 B1 B2 C1', lambda a, b, c, d, e: n(a & b | c & d | e))},
    'o21ai': {'Y': ('A1 A2 B1', lambda a, b, c: n((a | b) & c))}, 'o21bai': {'Y': ('A1 A2 B1_N', lambda a, b, c: n((a | b) & n(c)))}, 'o31ai': {'Y': ('A1 A2 A3 B1', lambda a, b, c, d: n((a | b | c) & d))}, 'o41ai': {'Y': ('A1 A2 A3 A4 B1', lambda a, b, c, d, e: n((a | b | c | d) & e))},
    'o211ai': {'Y': ('A1 A2 B1 C1', lambda a, b, c, d: n((a | b) & c & d))}, 'o311a': {'X': ('A1 A2 A3 B1 C1', lambda a, b, c, d, e: (a | b | c) & d & e)}, 'o311ai': {'Y': ('A1 A2 A3 B1 C1', lambda a, b, c, d, e: n((a | b | c) & d & e))}}
QUIET = ('tapvpwrvgnd', 'fill', 'decap', 'diode')                                # they carry no signal

wire, gates, flops, count = {}, {}, [], 0
def bus(name, column):                                                         # eight figures of each line of rounds.hex, turned into 32 wires
    v = [int(r[column:column + 8], 16) for r in rounds]
    for b in range(32): wire['%s[%d]' % (name, b)] = sum((x >> b & 1) << i for i, x in enumerate(v))
for i, name in enumerate(('a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'k', 'w')): bus(name, 8 * i)
clean = lambda s: s.strip().lstrip('\\').strip()
for kind, name, pins in re.findall(r'sky130_fd_sc_hd__(\w+?)_\d+ (\\\S+|\w+)\s*\((.*?)\);', text, re.S):
    count += 1; pin = {p: clean(w) for p, w in re.findall(r'\.(\w+)\(([^()]*)\)', pins)}
    if kind in QUIET: continue
    if kind == 'dfxtp': flops.append((pin['D'], pin['Q'])); continue
    if kind not in CELLS: sys.exit('no description of the cell ' + kind)
    for out, (ins, what) in CELLS[kind].items():
        if pin.get(out): gates[pin[out]] = ([pin[i] for i in ins.split()], what)
same = {clean(a): clean(b) for a, b in re.findall(r'^\s*assign (.*?) = (.*?);', text, re.M)}
combinational = len(gates); sys.setrecursionlimit(10000)
def value(w):
    if w not in wire:
        if w in same: wire[w] = value(same[w])
        else: ins, what = gates[w]; wire[w] = what(*map(value, ins))
    return wire[w]
before = {q: value(d) for d, q in flops}; wire.update(before)                     # the clock rises: each flip-flop takes what stands at its input
wrong = 0
for i, name in enumerate('abcdefgh'):
    want = [int(r[80 + 8 * i:88 + 8 * i], 16) for r in rounds]
    for b in range(32): wrong |= value('%s_next[%d]' % (name, b)) ^ sum((x >> b & 1) << j for j, x in enumerate(want))
bad = bin(wrong).count('1')
print('%s: %d cells, %d outputs of gates, %d flip-flops; %d rounds, %d wrong' % (file.name, count, combinational, len(flops), N, bad))
sys.exit(bad > 0 or len(flops) != 256)
