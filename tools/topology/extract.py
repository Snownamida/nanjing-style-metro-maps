#!/usr/bin/env python3
"""从 OSM 线路数据抽出巴黎地铁的纯拓扑，不用官方示意图的任何坐标。
输出 reference/paris/topology.json：
  stations  每站的地理坐标（米）、所属线路
  lines     每条线的站序（主线 + 支线）
  nodes     每个换乘站 / 端点 / 分岔：各条线的出边按地理方位排成的环绕次序
  pairs     连续两站同行的线对（这两条线在这一段只能并排，或者在两个站里各交叉一次）
  crossings 两条线在站间的地理交叉（哪两段之间）；节点内部的交叉不记——节点里怎么拐、怎么交叉都可以藏住
用法: python3 tools/topology/extract.py
"""
import json, math, os, re, unicodedata, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
OSM = json.load(open(os.path.join(ROOT, 'reference/paris/osm_lines.json')))
MAP = json.load(open(os.path.join(ROOT, 'maps/build/paris_base.json')))   # 只取车站 ID 和站序（站序本身就是按 OSM 核对过的）


def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s.replace('saint', 'st'))


ALIAS = {'ladefensegrandearche': 'La Défense', 'portedepantinparcdelavillette': 'Porte de Pantin', 'creteillechathopitalhenrimondor': "Créteil–L'Échat",
         'asnieresgennevillierslescourtilles': 'Les Courtilles', 'stdenispleyel': 'Saint-Denis–Pleyel', 'garedelest': "Gare de l'Est"}


def sid(it): return it if isinstance(it, str) else it.get('s') if isinstance(it, dict) else None


ids = {norm(k): k for k in MAP['stations']}
geo = collections.defaultdict(list)
for lid, routes in OSM.items():
    for r in routes:
        for name, lat, lon in r['stops']:
            k = ALIAS.get(norm(name)) or ids.get(norm(name))
            if k: geo[k].append((lat, lon))
missing = [k for k in MAP['stations'] if k not in geo]
LAT0 = 48.8566; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540


def xy(k):                                                               # 以米为单位的平面坐标（x 向东，y 向南）
    la = sum(p[0] for p in geo[k]) / len(geo[k]); lo = sum(p[1] for p in geo[k]) / len(geo[k])
    return (round((lo - 2.3522) * KX, 1), round(-(la - LAT0) * KY, 1))


lines = {}
for L in MAP['lines']:
    lines[L['name']] = dict(main=[sid(i) for i in L['path'] if sid(i)],
                            branches=[[sid(i) for i in (b if isinstance(b, list) else b['path']) if sid(i)] for b in L.get('branches', [])])
st_lines = collections.defaultdict(set); edges = collections.defaultdict(set)             # 相邻两站 → 经过的线
for lid, L in lines.items():
    for seq in [L['main']] + L['branches']:
        for a in seq: st_lines[a].add(lid)
        for a, b in zip(seq, seq[1:]): edges[tuple(sorted((a, b)))].add(lid)
P = {k: xy(k) for k in MAP['stations'] if k in geo}
stations = {k: dict(x=P[k][0], y=P[k][1], lines=sorted(st_lines[k])) for k in P}


def bearing(a, b): return round(math.degrees(math.atan2(P[b][0] - P[a][0], -(P[b][1] - P[a][1]))) % 360, 1)   # 0=北，顺时针


nodes = {}
for k in P:
    out = []
    for (a, b), ls in edges.items():
        if k in (a, b):
            o = b if a == k else a
            for l in sorted(ls): out.append(dict(line=l, to=o, bearing=bearing(k, o)))
    if len(st_lines[k]) > 1 or len(out) != 2: nodes[k] = sorted(out, key=lambda e: e['bearing'])
pairs = [dict(lines=sorted(ls), between=list(e)) for e, ls in edges.items() if len(ls) > 1]


def ccw(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


crossings = []
for (e1, l1), (e2, l2) in itertools.combinations(list(edges.items()), 2):
    if set(e1) & set(e2): continue
    a, b, c, d = P[e1[0]], P[e1[1]], P[e2[0]], P[e2[1]]
    if ccw(a, b, c) * ccw(a, b, d) < 0 and ccw(c, d, a) * ccw(c, d, b) < 0:
        crossings.append(dict(a=dict(lines=sorted(l1), between=list(e1)), b=dict(lines=sorted(l2), between=list(e2))))
out = dict(note='纯拓扑：坐标只有地理坐标（米），没有任何官方示意图的版面信息', stations=stations, lines=lines, nodes=nodes, pairs=pairs, crossings=crossings)
json.dump(out, open(os.path.join(ROOT, 'reference/paris/topology.json'), 'w'), ensure_ascii=False, indent=1)
print('车站', len(stations), '缺经纬度', missing)
print('节点（换乘站/端点/分岔）', len(nodes), '| 换乘站', sum(1 for k in P if len(st_lines[k]) > 1))
print('连续两站同行的线对', len(pairs), '段 | 站间地理交叉', len(crossings), '处')
for c in crossings: print('  ', '/'.join(c['a']['lines']), '–'.join(c['a']['between']), ' × ', '/'.join(c['b']['lines']), '–'.join(c['b']['between']))
