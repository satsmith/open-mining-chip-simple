"""Are the files the ones that were published? Compares them with SHA256SUMS.  python3 tools/sums.py [write]"""
import hashlib, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]; book = root / 'SHA256SUMS'
if sys.argv[1:] == ['write']:
    fs = sorted(p for d in ('rtl', 'test', 'synth', 'layout', 'result') for p in (root / d).iterdir() if p.is_file() and not p.name.startswith('.'))
    book.write_text(''.join('%s  %s\n' % (hashlib.sha256(p.read_bytes()).hexdigest(), p.relative_to(root)) for p in fs))
lines = [l.split('  ') for l in book.read_text().splitlines()]; bad = [f for h, f in lines if hashlib.sha256((root / f).read_bytes()).hexdigest() != h]
print('%d files, %s' % (len(lines), 'changed: ' + ', '.join(bad) if bad else 'all as published')); sys.exit(bool(bad))
