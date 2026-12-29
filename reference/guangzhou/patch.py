#!/usr/bin/env python3
"""给 osm.py fetch 的结果补上 2026-12-30 开通的两段和一座站。用法：先 osm.py fetch guangzhou <目录>，再 python3 reference/guangzhou/patch.py <目录>

OpenStreetMap 截至 2026-12-29 还没有把这两段改成运营：
- 13 号线二期西段（鸦岗—员村山顶 19 站）没有线路关系：站序照官方线网图的站号 13-01…13-19，位置取靠近在建轨道的站台点，没有就取车站点
- 12 号线全线的关系里，建设六马路、麓湖、烈士陵园的次序是错的，照站号 12-10…12-16 改正；全线关系的轨道不全，按轨道编号补
- 4 号线官桥站（新造—石碁之间）：线路关系里还没有，位置是 OSM 的车站点
OSM 更新后（13 号线关系有 34 站、12 号线次序正确、4 号线有官桥）这个文件就可以删。
"""
import json, math, os, sys, time, urllib.parse, urllib.request
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
C = json.load(open(os.path.join(R, 'sources.json')))['guangzhou']
WEST = [('员村山顶', 'Yuancun Shanding'), ('暨大', 'Jinan University'), ('石牌南', 'Shipai South'), ('冼村', 'Xiancun'), ('花城广场北', 'Huacheng Square North'), ('梅东路', 'Meidong Road'), ('执信', 'Zhixin'),
        ('建设六马路', 'Jianshe 6th Road'), ('仓边路', 'Cangbian Road'), ('纪念堂', 'Sun Yat-sen Memorial Hall'), ('彩虹桥', 'Caihong Bridge'), ('西场', 'Xichang'), ('罗冲围', 'Luochongwei'), ('松洲', 'Songzhou'),
        ('槎龙', 'Chalong'), ('西洲', 'Xizhou'), ('凰岗', 'Huanggang'), ('庆丰', 'Qingfeng'), ('鸦岗', 'Yagang')]
MID = '东湖 烈士陵园 建设六马路 麓湖 中医药大学 柯子岭 景泰'.split()
W13 = (1433727395, 1433727396, 1433769690, 1433769691)
W12 = (1409205994, 1409205995, 1040530635, 1040530637, 1409205998, 1409205999)
(lo, la), k = C['origin'], math.cos(math.radians(C['lat'])) * 111320


def xy(p): return [round((p['lon'] - lo) * k, 1), round((la - p['lat']) * 111320, 1)]


def ask(q):
    for _ in range(5):
        try:
            r = urllib.request.Request('https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'metro-map-check/1.0'})
            return json.load(urllib.request.urlopen(r, timeout=100))['elements']
        except Exception as e: print(e); time.sleep(25)
    sys.exit('Overpass 没有响应')


def seg(p, a, b):
    """点到线段的距离"""
    d = (b[0] - a[0], b[1] - a[1]); t = ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / ((d[0] ** 2 + d[1] ** 2) or 1); t = max(0, min(1, t))
    return math.dist(p, (a[0] + t * d[0], a[1] + t * d[1]))


d = sys.argv[1]
net = json.load(open(os.path.join(d, 'net.json'))); tr = json.load(open(os.path.join(d, 'tracks.json')))
names = '|'.join(n for n, _ in WEST)
els = ask(f'[out:json][timeout:90];way(id:{",".join(map(str, W13 + W12))});out geom;node["name"~"^({names})(站)?$"]["public_transport"~"^(stop_position|station)$"](23.0,113.1,23.3,113.5);out body;')
G = {e['id']: [xy(p) for p in e['geometry']] for e in els if e['type'] == 'way'}
stop, station = {}, {}
for e in els:
    if e['type'] != 'node': continue
    p = xy(e); q = e['tags']['name'].removesuffix('站'); t = e['tags']['public_transport']
    if t == 'station': station.setdefault(q, []).append(p)
    elif min(seg(p, a, b) for i in W13 for a, b in zip(G[i], G[i][1:])) < 15: stop.setdefault(q, []).append(p)
for q, en in WEST:
    v = stop.get(q) or station.get(q) or sys.exit(f'没有 {q} 的位置')
    p = [sum(c[i] for c in v) / len(v) for i in (0, 1)]; on = [l for l, s in net['lines'].items() if q in s and l != '13']; o = net['pos'].get(q)
    if o:
        print(f'{q}：13 号线站台离 {"、".join(on)} 号线的平均位置 {math.dist(p, o):.0f} m')
        p = [(o[i] * len(on) + p[i]) / (len(on) + 1) for i in (0, 1)]
    net['pos'][q] = [round(c, 1) for c in p]; net['en'][q] = en
west = [q for q, _ in WEST]
net['lines']['13'] = [q for q in net['lines']['13'] if q not in west] + west
s = net['lines']['12']; i = min(s.index(q) for q in MID); assert set(s[i:i + 7]) == set(MID); s[i:i + 7] = MID
GQ = dict(lat=22.98351, lon=113.43888); s = net['lines']['4']
if '官桥' not in s:
    i = sorted((s.index('新造'), s.index('石碁')))[1]; s.insert(i, '官桥'); net['pos']['官桥'] = xy(GQ); net['en']['官桥'] = 'Guanqiao'
    print('官桥离 4 号线轨道 %.0f m' % min(seg(xy(GQ), a, b) for w in tr['4'] for a, b in zip(w, w[1:])))
have = {json.dumps(w) for w in tr['12'] + tr['13']}
for l, ids in (('13', W13), ('12', W12)):
    for i in ids:
        w = [[round(x), round(y)] for x, y in G[i]]
        if json.dumps(w) not in have: tr[l].append(w)
for f, o in (('net.json', net), ('tracks.json', tr)): json.dump(o, open(os.path.join(d, f), 'w'), ensure_ascii=False)
print('4 号线', len(net['lines']['4']), '站；12 号线', len(net['lines']['12']), '站；13 号线', len(net['lines']['13']), '站；共', len(net['pos']), '站')
