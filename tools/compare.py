"""Compares your own layout (build/result) with the published one (result): places of the cells, wires, netlist."""
import gzip, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]; mine, bad = root / 'build/result', 0
if not mine.exists(): sys.exit('first: ./run.sh layout')
for f, say in (('sha256_round.def', 'places and wires'), ('sha256_round.nl.v', 'netlist')):
    a, b = (mine / f).read_text(), gzip.open(root / 'result' / (f + '.gz'), 'rt').read()
    same = a == b; bad += not same
    print('%-18s %s' % (say, 'the same, letter by letter' if same else 'differs in %d of %d lines' % (len(set(a.splitlines()) ^ set(b.splitlines())), len(b.splitlines()))))
sys.exit(bad > 0)
