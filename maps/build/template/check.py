"""核对成图：线与线的交叉、过河，是否和 OpenStreetMap 上的位置一致。"""
import json, math, os
import checks, @CITY@_design as D
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, '..', '..', 'reference', '@CITY@'); CFG = json.load(open(os.path.join(H, '..', '..', 'reference', 'sources.json')))['@CITY@']
G = json.load(open(os.path.join(REF, 'osm_stops_xy.json'))); S = json.load(open(os.path.join(H, '..', '@CITY@.json')))['stations']; pos = {}
for v in G.values():
    for n, x, y in v: pos.setdefault(n, []).append((x, y))
pos = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in pos.items()}
KNOWN = {}                                        # 查清楚的误报：{输出里的一段文字: 原因}
RIVER = {}                                        # 要核对的河：{OpenStreetMap 上的河名: D.RIVERS 里的第几条}
(lo, la), k = CFG['origin'], math.cos(math.radians(CFG['lat'])) * 111320; rv = {}
f = os.path.join(REF, 'osm_rivers.json')
for w in json.load(open(f))['elements'] if os.path.exists(f) else []: rv.setdefault(w['tags']['name'], []).append([((p['lon'] - lo) * k, (la - p['lat']) * 111320) for p in w['geometry']])
a = next(iter(D.FIX)); near = min(S, key=lambda q: q != a); dx, dy = S[near]['x'] - D.FIX[a][0] - D.NODE.get(a, (0, 0))[0], S[near]['y'] - D.FIX[a][1] - D.NODE.get(a, (0, 0))[1]      # 设计坐标 → 成图坐标
checks.compare(checks.owners({l: [s[0] for s in G[l]] for l in D.ORDER}), pos.get, lambda q: (S[q]['x'], S[q]['y']), [(n, rv.get(n, []), [[(x + dx, y + dy) for x, y in D.RIVERS[i][0]]]) for n, i in RIVER.items()], checks.Report(KNOWN))
