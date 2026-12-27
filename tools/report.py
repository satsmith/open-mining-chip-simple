"""The results in words: python3 tools/report.py [metrics.json]          default: result/metrics.json"""
import json, sys
from pathlib import Path
file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'result/metrics.json'
m = json.loads(file.read_text())
print('%-42s %s' % ('cells', m['design__instance__count']))
print('%-42s %s' % ('outline', ' x '.join('%.1f' % float(v) for v in m['design__die__bbox'].split()[2:]) + ' micrometres'))
for name, key in (('design rules, Magic', 'magic__drc_error__count'), ('design rules, KLayout', 'klayout__drc_error__count'), ('layout against netlist, Netgen', 'design__lvs_error__count'), ('nets with an antenna', 'antenna__violating__nets')):
    print('%-42s %s wrong' % (name, m[key]))
for say, corner in (('typical, 25 °C, 1.80 V', 'tt_025C_1v80'), ('fast, -40 °C, 1.95 V', 'ff_n40C_1v95'), ('slow, 100 °C, 1.60 V', 'ss_100C_1v60')):
    pick = lambda k: [m['%s__corner:%s_%s' % (k, x, corner)] for x in ('min', 'nom', 'max')]
    setup, hold, slew = min(pick('timing__setup__ws')), min(pick('timing__hold__ws')), max(pick('design__max_slew_violation__count'))
    print('%-42s %s, %.2f ns %s; hold %s; %d signals rise too slowly' % ('clock of 15 ns, ' + say, 'met' if setup >= 0 else 'NOT MET', abs(setup), 'to spare' if setup >= 0 else 'too late', 'met' if hold >= 0 else 'NOT MET', slew))
