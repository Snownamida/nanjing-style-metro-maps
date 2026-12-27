#!/usr/bin/env python3
"""从 TCL 官方《Plan des lignes fortes》（pdftocairo 转出的 SVG）提取里昂地铁 A/B/C/D 与缆车 F1/F2 的走线、站位和河道中心线；
站名站序取自 OpenStreetMap。用法: python3 tcl_extract.py <tcl.svg> <lyon_lines.json> <out.json>"""
import sys, math, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from svgpaths import load, length
SRC, OSM, OUT = sys.argv[1:4]
P = load(SRC); osm = json.load(open(OSM))
hexc = lambda c: '%02x%02x%02x' % c
COL = {'ec1f9a': 'A', '1574c4': 'B', 'f68b1a': 'C', '0fab4b': 'D', '7fcd3d': 'F'}
def inside(p, poly):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly[:-1], poly[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
subs = {}; shapes = []; rivers = []
for p in P:
    c = p['stroke'] and hexc(p['stroke'])
    if c in COL and p['width'] > 10:
        for s in p['subs']:
            if length(s) > 20: subs.setdefault(COL[c], []).append(s)
    if c == 'bfe6f9' and p['width'] > 20:
        for s in p['subs']: rivers.append(dict(width=round(p['width'], 1), pts=[[round(q[0], 1), round(q[1], 1)] for q in s]))
    if p['fill'] and hexc(p['fill']) == 'ffffff':
        for s in p['subs']:
            xs = [q[0] for q in s]; ys = [q[1] for q in s]; w, h = max(xs) - min(xs), max(ys) - min(ys)
            # 线上的「M A」线路标记（14、19 的小圆，25×54 的方框及其 45° 旋转版 53×53）不是车站
            marker = (abs(w - h) < 1.5 and (13 < w < 15.5 or 18 < w < 20.5 or 51 < w < 56)) or (23 < min(w, h) < 26 and 52 < max(w, h) < 56)
            if len(s) > 6 and 9 < max(w, h) < 110 and min(w, h) > 8 and not marker: shapes.append(dict(bb=(min(xs), min(ys), max(xs), max(ys)), poly=s))
print({k: [(round(length(s)), [round(v) for v in s[0]], [round(v) for v in s[-1]]) for s in v] for k, v in subs.items()}, len(shapes), 'white shapes', len(rivers), 'river paths')

def chain(parts):
    parts = [list(s) for s in parts]; cur = parts.pop(0)
    while parts:
        best = None
        for i, s in enumerate(parts):
            for rev in (0, 1):
                t = s[::-1] if rev else s
                for end in (0, 1):
                    d = math.dist(cur[-1] if end else cur[0], t[0] if end else t[-1])
                    if best is None or d < best[0]: best = (d, i, rev, end)
        d, i, rev, end = best; s = parts.pop(i); s = s[::-1] if rev else s
        cur = cur + s if end else s + cur
    return cur
def stops_on(poly):
    out = []
    for sh in shapes:
        x0, y0, x1, y1 = sh['bb']; hits = []; acc = 0
        for a, b in zip(poly[:-1], poly[1:]):
            L = math.dist(a, b)
            if not (max(a[0], b[0]) < x0 - 2 or min(a[0], b[0]) > x1 + 2 or max(a[1], b[1]) < y0 - 2 or min(a[1], b[1]) > y1 + 2):
                n = max(2, int(L / 1.5))
                for k in range(n + 1):
                    q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                    if inside(q, sh['poly']): hits.append((acc + L * k / n, q))
            acc += L
        if len(hits) >= 2:
            t = sum(h[0] for h in hits) / len(hits); q = (sum(h[1][0] for h in hits) / len(hits), sum(h[1][1] for h in hits) / len(hits))
            out.append((t, q, (x1 - x0, y1 - y0)))
    out.sort()
    ded = []
    for o in out:
        if ded and o[0] - ded[-1][0] < 25: continue
        ded.append(o)
    return ded
res = {}
for lid in 'ABCD':
    poly = chain(subs[lid]); st = stops_on(poly)
    seq = max(osm[lid], key=lambda r: len(r['stops']))['stops']
    if lid == 'B': seq = [x for x in seq if not x[0].startswith(('Oullins Centre', 'Saint-Genis'))] if len(st) == 10 else seq
    print(lid, 'OSM', len(seq), '图上', len(st), [(round(o[1][0]), round(o[1][1]), round(o[2][0]), round(o[2][1])) for o in st])
    a, b = st[0][1], st[-1][1]
    if (b[0] - a[0]) * (seq[-1][2] - seq[0][2]) - (b[1] - a[1]) * (seq[-1][1] - seq[0][1]) < 0: st = st[::-1]
    res[lid] = dict(poly=[[round(q[0], 1), round(q[1], 1)] for q in poly],
                    stops=[dict(name=s[0], lat=s[1], lon=s[2], x=round(o[1][0], 1), y=round(o[1][1], 1)) for s, o in zip(seq, st)], n_map=len(st), n_osm=len(seq))
res['F'] = [dict(poly=[[round(q[0], 1), round(q[1], 1)] for q in s]) for s in subs['F']]
json.dump(dict(lines=res, rivers=rivers), open(OUT, 'w'), ensure_ascii=False)
for lid in 'ABCD': print(lid, [(s['name'][:14], s['x'], s['y']) for s in res[lid]['stops']])
print('F', [(f['poly'][0], f['poly'][-1]) for f in res['F']]); print([(r['width'], r['pts'][0], r['pts'][-1], len(r['pts'])) for r in rivers])
