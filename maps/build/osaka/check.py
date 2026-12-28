"""核对草图：线与线的交叉、每段过哪条河，是否和真实位置一致。"""
import json, math, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = os.path.join(H, '..', '..', 'reference', 'osaka')
from lib import checks; from osaka import design as D
from osaka.names import NAMES
G = json.load(open(REF + '/osm_stops_xy.json')); S = json.load(open(H + '/../osaka.json'))['stations']; pos = {}
for l, v in G.items():
    for n, x, y in v: pos.setdefault(NAMES[n][0], []).append((x, y))
pos = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in pos.items()}

# 查过的误报
KNOWN = {'四桥–本町': '四桥和心斋桥站内相通，画成同一个大圆，交叉收在圆里', '天王寺–昭和町': '谷町线与御堂筋线的交叉收在天王寺里', '木津川 玉川 – 阿波座': '木津川从中之岛西端分出，数据的起点正落在两站连线上'}
ed = checks.owners({l: [NAMES[q[0]][0] for q in v] for l, v in G.items()}); X = lambda k: (S[k]['x'], S[k]['y'])
P = lambda lon, lat: ((lon - 135.40) * math.cos(math.radians(34.68)) * 111320, (34.85 - lat) * 111320)
rv = {}
for w in json.load(open(REF + '/osm_rivers.json'))['elements']: rv.setdefault(w['tags']['name'], []).append([P(p['lon'], p['lat']) for p in w['geometry']])
sx = S['本町']['x'] + D.F / 2; sy = S['本町']['y']
GROUP = {'淀川': ['淀川'], '大和川': ['大和川'], '大川': ['大川', '堂島川', '安治川'], '寝屋川': ['寝屋川'], '木津川': ['木津川'], '道顿堀川': ['道頓堀川'], '东横堀川': ['東横堀川']}
rivers = [(nm, [w for n in GROUP[nm] for w in rv.get(n, [])], [[(x + sx, y + sy) for x, y in ln]]) for nm, ln in D.CHECK.items()]
checks.compare(ed, pos.get, X, rivers, checks.Report(KNOWN))
