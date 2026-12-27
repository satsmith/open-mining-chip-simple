"""Draws the finished layout as a map: each cell in the colour of the part of the round that it calculates.
usage: python3 tools/picture.py          writes pictures/cells.svg from result/sha256_round.def.gz"""
import gzip, re
from collections import defaultdict
from pathlib import Path
root = Path(__file__).resolve().parents[1]; text = gzip.open(root / 'result/sha256_round.def.gz', 'rt').read()
x0, y0, x1, y1 = (int(v) for v in re.search(r'DIEAREA \( (\S+) (\S+) \) \( (\S+) (\S+) \)', text).groups())
KINDS = (('Choose', '#ffb84d', r'u_choose'), ('Majority', '#ff6b57', r'u_major'), ('Sigma 1', '#ffd98a', r'u_sigma1'), ('Sigma 0', '#ff9e7a', r'u_sigma0'), ('Carry-save adders', '#4aa8ff', r'u_csa'), ('Final adder, new e', '#38e0b0', r'u_add_e'), ('Final adder, new a', '#7bea6a', r'u_add_a'),
         ('256 flip-flops', '#9b7cf0', r'=dfxtp'), ('Clock', '#ffffff', r'clkbuf_\w*clk|clkload'), ('Buffers, diodes', '#5d6b7e', r'(?!=(?:tap|decap|fill))'), ('Taps, capacitors, filler', '#1d2430', r''))
cells = defaultdict(list)
for name, kind, x, y in re.findall(r'^\s*- (\S+) sky130_fd_sc_hd__(\w+)[^;]*?\+ (?:PLACED|FIXED) \( (\S+) (\S+) \)', re.search(r'^COMPONENTS.*?^END COMPONENTS', text, re.S | re.M)[0], re.M):
    name = name.replace('\\', ''); which = 10 if kind.startswith(('tap', 'decap', 'fill')) else 7 if kind.startswith('dfxtp') else next((i for i, k in enumerate(KINDS[:7]) if re.match(k[2], name)), 8 if re.match(KINDS[8][2], name) else 9)
    cells[int(y)].append((int(x), which))
rows = sorted(cells); high = min(b - a for a, b in zip(rows, rows[1:])); right = max(max(x for x, _ in c) for c in cells.values())
count, paths = [0] * len(KINDS), [[] for _ in KINDS]
for y in rows:
    row = sorted(cells[y])
    for (x, k), (nx, _) in zip(row, row[1:] + [(x1 - row[0][0] + x0, 0)]):       # the rows have no holes: a cell ends where the next one begins
        count[k] += 1; paths[k].append('M%.2f %.2fh%.2fv%.2fh-%.2fz' % (x / 1000 + .05, (y1 - y - high) / 1000 + .1, (nx - x) / 1000 - .1, high / 1000 - .2, (nx - x) / 1000 - .1))
w, h = (x1 - x0) / 1000, (y1 - y0) / 1000
key = ''.join('<rect x="%.1f" y="%.1f" width="5" height="5" fill="%s"/><text x="%.1f" y="%.1f">%s</text><text x="%.1f" y="%.1f" class="n">%s</text>' % (w + 8, 16 + 14 * i, c, w + 17, 20.4 + 14 * i, n, w + 17, 26 + 14 * i, format(count[i], ',') + ' cells') for i, (n, c, _) in enumerate(KINDS))
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.1f %.1f" width="%d" height="%d"><title>One round of SHA-256: every cell of the layout, coloured by what it calculates</title>'
       '<style>text{font:5.6px sans-serif;fill:#e8e7e2}.n{font-size:4.4px;fill:#a3a7ab}</style><rect width="100%%" height="100%%" fill="#0e0f11"/>%s%s<path d="M10 %.1fh20M10 %.1fv3M30 %.1fv3" stroke="#e8e7e2" stroke-width=".6"/><text x="33" y="%.1f">20 micrometres</text></svg>\n'
       % (w + 84, h, (w + 84) * 4, h * 4, ''.join('<path fill="%s" d="%s"/>' % (KINDS[i][1], ''.join(p)) for i, p in enumerate(paths)), key, h - 5, h - 6.5, h - 6.5, h - 3))
(root / 'pictures/cells.svg').write_text(svg)
print(sum(count), 'cells;', ', '.join('%s %d' % (k[0], n) for k, n in zip(KINDS, count)))
