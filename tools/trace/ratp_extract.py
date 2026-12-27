#!/usr/bin/env python3
"""从 RATP 官方矢量示意图（pdftocairo 转出的 SVG）提取巴黎地铁各线的走线与站点位置，
站名与站序取自 OpenStreetMap 的线路关系。输出 ratp_layout.json（单位：PDF 点）。
用法: python3 ratp_extract.py <ratp.svg> <paris_lines.json> <out.json>
"""
import sys, math, json, heapq, collections, re, unicodedata
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from svgpaths import load, length

SRC, OSM, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
P = load(SRC)
COL = {'fcc907': ['1'], '196abd': ['2'], '8f9828': ['3'], 'bb2e9e': ['4'], 'f57f3a': ['5'], '75cd89': ['6', '7bis'], 'f688b5': ['7'], 'c797d2': ['8'],
       'c4cc15': ['9'], 'dbac27': ['10'], '835d2e': ['11'], '0d8c5d': ['12'], '8fdade': ['13', '3bis'], '5e2590': ['14']}
hexc = lambda c: '%02x%02x%02x' % c
def bbox(s): xs = [q[0] for q in s]; ys = [q[1] for q in s]; return min(xs), min(ys), max(xs), max(ys)
def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s.replace('saint', 'st'))

subs_by = collections.defaultdict(list); marks_by = collections.defaultdict(list); shapes = []
def inside(p, poly):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly[:-1], poly[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
for p in P:
    for s in p['subs']:
        if p['stroke'] and hexc(p['stroke']) in COL and 2.5 < p['width'] < 2.8 and length(s) > 1:
            subs_by[hexc(p['stroke'])].append(s)
        x0, y0, x1, y1 = bbox(s); w, h = x1 - x0, y1 - y0
        if len(s) > 6 and abs(w - h) < 0.4 and 5.0 < w < 6.3 and p['fill'] and not p['stroke']:
            f = hexc(p['fill'])
            if f in COL: marks_by[f].append(((x0 + x1) / 2, (y0 + y1) / 2))
        # 换乘站：白底（黑边）的圆 / 胶囊
        if p['fill'] and hexc(p['fill']) == 'ffffff' and len(s) > 6 and 4.0 < max(w, h) < 80 and min(w, h) > 3.5:
            A = abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(s[:-1], s[1:]))) / 2
            if A > 0.55 * w * h * 0.5 and not any(abs(o['bb'][0]-x0) < 0.3 and abs(o['bb'][1]-y0) < 0.3 and abs(o['bb'][2]-x1) < 0.3 for o in shapes):
                shapes.append(dict(bb=(x0, y0, x1, y1), poly=s))

def seg_proj(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
    t = 0 if L2 == 0 else max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    q = (a[0] + vx * t, a[1] + vy * t); return math.hypot(p[0] - q[0], p[1] - q[1]), q, t

class Graph:
    def __init__(self, subs):
        self.pts = []; self.adj = collections.defaultdict(dict); self.key = {}
        for s in subs:
            ids = [self.node(q) for q in s]
            for a, b in zip(ids[:-1], ids[1:]):
                if a != b: self.edge(a, b)
        # 把相距很近的端点接起来
        ends = [i for i in range(len(self.pts)) if len(self.adj[i]) == 1]
        for i in ends:
            best = None
            for j in range(len(self.pts)):
                if j == i or j in self.adj[i]: continue
                d = math.dist(self.pts[i], self.pts[j])
                if d < 1.6 and (best is None or d < best[0]): best = (d, j)
            if best: self.edge(i, best[1]); continue
            # 端点落在另一段线的中间：在那一段上插一个点再接上
            bs = None
            for a in list(self.adj):
                for b in self.adj[a]:
                    if a < b and i not in (a, b):
                        d, q, t = seg_proj(self.pts[i], self.pts[a], self.pts[b])
                        if d < 1.6 and (bs is None or d < bs[0]): bs = (d, a, b, q)
            if bs:
                d, a, b, q = bs
                n = len(self.pts); self.pts.append(q)
                del self.adj[a][b]; del self.adj[b][a]; self.edge(a, n); self.edge(n, b); self.edge(i, n)
    def node(self, q):
        k = (round(q[0] / 0.25), round(q[1] / 0.25))
        if k not in self.key: self.key[k] = len(self.pts); self.pts.append((q[0], q[1]))
        return self.key[k]
    def edge(self, a, b):
        d = math.dist(self.pts[a], self.pts[b]); self.adj[a][b] = d; self.adj[b][a] = d
    def nearest(self, p):
        best = None
        for a in list(self.adj):
            for b in self.adj[a]:
                if a < b:
                    d, q, t = seg_proj(p, self.pts[a], self.pts[b])
                    if best is None or d < best[0]: best = (d, a, b, q)
        return best
    def insert(self, p):
        d, a, b, q = self.nearest(p)
        if math.dist(q, self.pts[a]) < 0.05: return a, d
        if math.dist(q, self.pts[b]) < 0.05: return b, d
        n = len(self.pts); self.pts.append(q)
        del self.adj[a][b]; del self.adj[b][a]; self.edge(a, n); self.edge(n, b)
        return n, d
    def comps(self):
        seen = {}; c = 0
        for i in list(self.adj):
            if i in seen: continue
            st = [i]; seen[i] = c
            while st:
                u = st.pop()
                for v in self.adj[u]:
                    if v not in seen: seen[v] = c; st.append(v)
            c += 1
        return seen
    def dijkstra(self, src):
        dist = {src: 0}; prev = {}; h = [(0, src)]
        while h:
            d, u = heapq.heappop(h)
            if d > dist.get(u, 1e18): continue
            for v, w in self.adj[u].items():
                if d + w < dist.get(v, 1e18): dist[v] = d + w; prev[v] = u; heapq.heappush(h, (d + w, v))
        return dist, prev

report = []
osm = json.load(open(OSM))
import numpy as np
from scipy.optimize import linear_sum_assignment

def build(c, join_mid):
    G = Graph(subs_by[c]) if join_mid else Graph0(subs_by[c])
    return G
class Graph0(Graph):
    """只接端点、不做“端点落在线段中间”的衔接（用于按路径数站，避免出现抄近路）"""
    def __init__(self, subs):
        self.pts = []; self.adj = collections.defaultdict(dict); self.key = {}
        for s in subs:
            ids = [self.node(q) for q in s]
            for a, b in zip(ids[:-1], ids[1:]):
                if a != b: self.edge(a, b)
        ends = [i for i in range(len(self.pts)) if len(self.adj[i]) == 1]
        for i in ends:
            best = None
            for j in range(len(self.pts)):
                if j == i or j in self.adj[i]: continue
                d = math.dist(self.pts[i], self.pts[j])
                if d < 1.6 and (best is None or d < best[0]): best = (d, j)
            if best: self.edge(i, best[1])

def find_stops(G, c):
    stops = []; shape_of = {}
    for m in marks_by[c]:
        if G.nearest(m)[0] < 1.2: stops.append(m)
    for si, sh in enumerate(shapes):
        x0, y0, x1, y1 = sh['bb']; hits = []
        for a in list(G.adj):
            for b in G.adj[a]:
                if a >= b: continue
                pa, pb = G.pts[a], G.pts[b]
                if max(pa[0], pb[0]) < x0 - 1 or min(pa[0], pb[0]) > x1 + 1 or max(pa[1], pb[1]) < y0 - 1 or min(pa[1], pb[1]) > y1 + 1: continue
                n = max(2, int(math.dist(pa, pb) / 0.4))
                for k in range(n + 1):
                    q = (pa[0] + (pb[0] - pa[0]) * k / n, pa[1] + (pb[1] - pa[1]) * k / n)
                    if inside(q, sh['poly']): hits.append(q)
        if len(hits) >= 2:
            m = (sum(q[0] for q in hits) / len(hits), sum(q[1] for q in hits) / len(hits))
            stops.append(m); shape_of[m] = si
    # 终点站没有圆点标记：线的自由端就是终点
    GJ = Graph(subs_by[c])
    for i in list(GJ.adj):
        if len(GJ.adj[i]) == 1 and G.nearest(GJ.pts[i])[0] < 0.5 and all(math.dist(GJ.pts[i], m) > 3.5 for m in stops):
            stops.append(GJ.pts[i])
    return stops, shape_of

# ── 第一轮：沿路径数站，与 OSM 站序逐一对应 ───────────────────────
L = {}   # lid -> dict(c, stops:[(x,y)], shape_of, names:{idx:key}, name_of)
for c, ids in COL.items():
    G0 = build(c, False)
    stops, shape_of = find_stops(G0, c)
    snode = {}
    for i, m in enumerate(stops):
        n, d = G0.insert(m); snode[n] = i
    comp = G0.comps()
    for lid in ids:
        routes = osm[lid]
        names_all = []
        for r in routes:
            for st in r['stops']:
                if norm(st[0]) not in [norm(x[0]) for x in names_all] and 'marcheinternational' not in norm(st[0]): names_all.append(st)
        name_of = {norm(st[0]): st for st in names_all}
        assigned = {}
        for r in sorted(routes, key=lambda r: -len(r['stops'])):
            if lid in ('7bis', '3bis'): break   # 与别的线同色，留给后两轮
            seq = [st for st in r['stops'] if norm(st[0]) in name_of]; N = len(seq); cand = []
            nodes = list(snode)
            for a in nodes:
                dist, prev = G0.dijkstra(a)
                for b in nodes:
                    if b <= a or b not in dist: continue
                    path = [b]
                    while path[-1] != a: path.append(prev[path[-1]])
                    on = [n for n in path if n in snode]
                    if len(on) == N: cand.append((dist[b], on[::-1]))
            for _, on in sorted(cand, reverse=True):
                ax, ay = stops[snode[on[0]]]; bx, by = stops[snode[on[-1]]]
                dot = (bx - ax) * (seq[-1][2] - seq[0][2]) - (by - ay) * (seq[-1][1] - seq[0][1]) * 1.5
                order = on if dot >= 0 else on[::-1]
                if all(assigned.get(snode[n], norm(st[0])) == norm(st[0]) for n, st in zip(order, seq)):
                    for n, st in zip(order, seq): assigned[snode[n]] = norm(st[0])
                    break
        L[lid] = dict(c=c, name_of=name_of, names=assigned, cand=None)
    for lid in ids: L[lid].update(stops=stops, shape_of=shape_of)

def named_points():
    out = {}
    for lid, o in L.items():
        for i, k in o['names'].items(): out.setdefault(k, []).append(o['stops'][i])
    return out
# ── 第二轮：同一个换乘胶囊里的各线站点是同一个站 ─────────────────
for _ in range(3):
    shape_name = {}
    for lid, o in L.items():
        for i, k in o['names'].items():
            si = o['shape_of'].get(o['stops'][i])
            if si is not None: shape_name[si] = k
    for lid, o in L.items():
        used = set(o['names'].values())
        for i, m in enumerate(o['stops']):
            si = o['shape_of'].get(m)
            if i not in o['names'] and si in shape_name and shape_name[si] in o['name_of'] and shape_name[si] not in used:
                o['names'][i] = shape_name[si]; used.add(shape_name[si])
# ── 第三轮：沿线路逐站外推——缺名的站，从已定名的相邻站出发找图上相邻的空闲站点 ──
GJ = {}
for c in COL:
    g = Graph(subs_by[c]); stops = L[COL[c][0]]['stops']; node = {}
    for i, m in enumerate(stops):
        n, d = g.insert(m); node[i] = n
    GJ[c] = (g, node)
def extend():
    changed = False
    for lid, o in L.items():
        g, node = GJ[o['c']]; inv = {n: i for i, n in node.items()}
        other = [L[x] for x in L if x != lid and L[x]['c'] == o['c']]
        byname = {k: i for i, k in o['names'].items()}
        best = None
        for r in osm[lid]:
            seq = [norm(st[0]) for st in r['stops'] if norm(st[0]) in o['name_of']]
            for j, k in enumerate(seq):
                if k in byname: continue
                for nb in (j - 1, j + 1):
                    if not (0 <= nb < len(seq)) or seq[nb] not in byname: continue
                    src = node[byname[seq[nb]]]; dist, prev = g.dijkstra(src)
                    gs, gk = o['name_of'][seq[nb]], o['name_of'][k]
                    gv = (gk[2] - gs[2], -(gk[1] - gs[1]) * 1.5)
                    for i in range(len(o['stops'])):
                        if i in o['names'] or any(i in oo['names'] for oo in other) or node[i] not in dist: continue
                        path = [node[i]]
                        while path[-1] != src: path.append(prev[path[-1]])
                        if any(n in inv and n not in (src, node[i]) for n in path): continue   # 中间隔着别的站
                        mv = (o['stops'][i][0] - o['stops'][byname[seq[nb]]][0], o['stops'][i][1] - o['stops'][byname[seq[nb]]][1])
                        cos = (mv[0] * gv[0] + mv[1] * gv[1]) / ((math.hypot(*mv) or 1) * (math.hypot(*gv) or 1))
                        score = dist[node[i]] * (2.2 - cos)
                        if dist[node[i]] < 90 and (best is None or score < best[0]): best = (score, i, k)
        if best: o['names'][best[1]] = best[2]; changed = True
    return changed
while extend(): pass
# ── 第三轮：剩下的按经纬度推算的图上位置就近匹配 ─────────────────
def predictor():
    pts = named_points(); G_, M_ = [], []
    allst = {}
    for o in L.values(): allst.update(o['name_of'])
    for k, ps in pts.items():
        st = allst[k]; G_.append((st[2], st[1] * 1.52)); M_.append((sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)))
    G_, M_ = np.array(G_), np.array(M_)
    def pred(st):
        g = np.array([st[2], st[1] * 1.52]); d = np.hypot(*(G_ - g).T); idx = np.argsort(d)[:7]
        A = np.c_[G_[idx], np.ones(len(idx))]; w = 1 / (d[idx] + 1e-4)
        X, *_ = np.linalg.lstsq(A * w[:, None], M_[idx] * w[:, None], rcond=None)
        return np.array([g[0], g[1], 1]) @ X
    return pred
for rnd in range(3):
    pred = predictor()
    for lid, o in L.items():
        miss = [k for k in o['name_of'] if k not in o['names'].values()]
        free = [i for i in range(len(o['stops'])) if i not in o['names']]
        # 共色线（6/7bis、13/3bis）的站点列表是共用的：别抢另一条线已命名的点
        other = [L[x] for x in L if x != lid and L[x]['c'] == o['c']]
        free = [i for i in free if all(i not in oo['names'] for oo in other)]
        if not miss or not free: continue
        C = np.array([[math.dist(pred(o['name_of'][k]), o['stops'][i]) for i in free] for k in miss])
        r_, c_ = linear_sum_assignment(C)
        for a_, b_ in zip(r_, c_):
            if C[a_, b_] < (25, 40, 60)[rnd]: o['names'][free[b_]] = miss[a_]
result = {}
for c, ids in COL.items():
    G = build(c, True)
    for lid in ids:
        o = L[lid]
        miss = [o['name_of'][k][0] for k in o['name_of'] if k not in o['names'].values()]
        report.append(f'{lid}: OSM {len(o["name_of"])} 站，已定位 {len(o["names"])}，缺 {miss}')
        result[lid] = dict(color='#' + c,
            stops={o['name_of'][k][0]: dict(lat=o['name_of'][k][1], lon=o['name_of'][k][2], x=round(o['stops'][i][0], 2), y=round(o['stops'][i][1], 2), shape=o['shape_of'].get(o['stops'][i])) for i, k in o['names'].items()},
            routes=[[st[0] for st in r['stops'] if norm(st[0]) in o['name_of']] for r in osm[lid]],
            edges=[[round(G.pts[a][0], 2), round(G.pts[a][1], 2), round(G.pts[b][0], 2), round(G.pts[b][1], 2)] for a in G.adj for b in G.adj[a] if a < b])
for r in report: print(r)
# 河道与巴黎市区轮廓
water = []; city = None
for p in P:
    if p['fill'] and hexc(p['fill']) == 'b3e6fa':
        for s in p['subs']:
            if len(s) > 8: water.append([[round(q[0], 2), round(q[1], 2)] for q in s])
    if p['fill'] and hexc(p['fill']) == 'ffffff':
        for s in p['subs']:
            x0, y0, x1, y1 = bbox(s)
            if (x1 - x0) > 600 and (y1 - y0) > 500: city = [[round(q[0], 2), round(q[1], 2)] for q in s]
print('water polygons', len(water), [len(w) for w in water], 'city', city and len(city))
json.dump(dict(lines=result, water=water, city=city, shapes=[dict(bb=[round(v, 2) for v in sh['bb']], poly=[[round(q[0], 2), round(q[1], 2)] for q in sh['poly']]) for sh in shapes]), open(OUT, 'w'), ensure_ascii=False)
if '--debug' in sys.argv:
    pred = predictor()
    allmarks = [(m, 'dot-' + COL[c][0]) for c in marks_by for m in marks_by[c]] + [(((sh['bb'][0] + sh['bb'][2]) / 2, (sh['bb'][1] + sh['bb'][3]) / 2), 'shape%d %dx%d' % (i, sh['bb'][2] - sh['bb'][0], sh['bb'][3] - sh['bb'][1])) for i, sh in enumerate(shapes)]
    for lid, o in L.items():
        for k in o['name_of']:
            if k in o['names'].values(): continue
            p = pred(o['name_of'][k])
            near = sorted(allmarks, key=lambda z: math.dist(z[0], p))[:3]
            fr = sorted([i for i in range(len(o['stops'])) if i not in o['names']], key=lambda i: math.dist(o['stops'][i], p))[:2]
            print(lid, o['name_of'][k][0], 'pred (%d,%d)' % tuple(p), '| 最近标记', [(n, round(math.dist(m, p)), (round(m[0]), round(m[1]))) for m, n in near], '| 最近空闲站点', [(round(o['stops'][i][0]), round(o['stops'][i][1]), round(math.dist(o['stops'][i], p))) for i in fr])
if '--overlay' in sys.argv:
    import cv2
    k = 300 / 72
    img = cv2.imread(sys.argv[sys.argv.index('--overlay') + 1])
    for sh in shapes:
        cv2.polylines(img, [np.array([[q[0] * k, q[1] * k] for q in sh['poly']], np.int32)], True, (255, 0, 0), 2)
    for lid, o in L.items():
        for i, m in enumerate(o['stops']):
            named = i in o['names'] or any(i in L[x]['names'] for x in L if L[x]['c'] == o['c'])
            cv2.circle(img, (int(m[0] * k), int(m[1] * k)), 9, (0, 160, 0) if named else (0, 0, 255), 3)
    cv2.imwrite(sys.argv[sys.argv.index('--overlay') + 2], img)
if '--verify' in sys.argv:
    bad = 0
    for lid, o in L.items():
        g, node = GJ[o['c']]; inv = {n: i for i, n in node.items()}; byname = {k: i for i, k in o['names'].items()}
        for r in osm[lid]:
            seq = [norm(st[0]) for st in r['stops'] if norm(st[0]) in byname]
            for a, b in zip(seq[:-1], seq[1:]):
                dist, prev = g.dijkstra(node[byname[a]])
                if node[byname[b]] not in dist: print('  断开', lid, o['name_of'][a][0], '→', o['name_of'][b][0]); bad += 1; continue
                path = [node[byname[b]]]
                while path[-1] != node[byname[a]]: path.append(prev[path[-1]])
                mid = [inv[n] for n in path[1:-1] if n in inv]
                if mid: print('  中间夹站', lid, o['name_of'][a][0], '→', o['name_of'][b][0], [o['name_of'].get(o['names'].get(i), ('?',))[0] for i in mid]); bad += 1
    print('站序核对问题', bad)
    for lid in ('11', '10', '7bis', '13', '3'):
        o = L[lid]
        print(lid, sorted([(round(m[0]), round(m[1]), o['name_of'][o['names'][i]][0] if i in o['names'] else '—') for i, m in enumerate(o['stops']) if (lid == '11' and m[0] > 880) or (lid == '10' and m[0] < 330) or (lid == '7bis' and m[0] > 740 and m[1] < 450) or (lid == '13' and m[1] < 200) or (lid == '3' and m[0] < 340)]))
