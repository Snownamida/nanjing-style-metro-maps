"""核对成图：线与线的交叉、过河次数是否和真实位置一致。"""
import json, math, os
from lib import checks; from lyon import design as D
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = os.path.join(H, '..', '..', 'reference', 'lyon')
G = json.load(open(os.path.join(REF, 'osm_stops_xy.json'))); M = json.load(open(os.path.join(H, '..', 'lyon.json'))); S = M['stations']
pos = {}
for l, v in G.items():
    for n, x, y in v: pos.setdefault(n, []).append((x, y))
pos = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in pos.items()}

# 查过的误报
KNOWN = {'图上缺少交叉 Gare Part-Dieu': 'T1 也停这一站，两线在换乘符号里交叉'}
ed = checks.owners({l: [q[0] for q in v] for l, v in G.items() if l != 'RX'}); X = lambda k: (S[k]['x'], S[k]['y'])
rv = [[(p['lon'], p['lat']) for p in w['geometry']] for w in json.load(open(os.path.join(REF, 'osm_rivers.json')))['elements']]
P = lambda lon, lat: ((lon - 4.80) * math.cos(math.radians(45.75)) * 111320, (45.80 - lat) * 111320)
rv = [[P(*q) for q in w] for w in rv]; F = D.FIX
sx = S['Perrache']['x'] - F['Perrache'][0]; sy = S['Perrache']['y'] - F['Perrache'][1]
mine = [[(x + sx, y + sy) for x, y in ln] for ln in (D.RHONE, D.SAONE[:-1] + [(130, D.YG + 285)], D.CANAL)]
checks.compare(ed, pos.get, X, [('河', rv, mine)], checks.Report(KNOWN))
