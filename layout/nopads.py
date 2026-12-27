"""Our round has no pads. ./run.sh kit fetches only the library that we need, so the lines about pad cells are taken out of the settings of the kit.
This changes only the copy of the kit in the folder kit/ of this repository. Running it twice does no harm."""
import os, re
p = os.path.join(os.environ['PDK_ROOT'], 'sky130A/libs.tech/librelane/config.tcl')
s = open(p).read(); s = re.sub(r'# Pad cells\n.*?(?=# magic setup)', '', s, flags=re.S); open(p, 'w').write(s)
p = os.path.join(os.path.dirname(p), 'sky130_ef_io/config.tcl')
if os.path.exists(p): s = open(p).read(); s = s.split('# Technology lib')[0]; open(p, 'w').write(s)
