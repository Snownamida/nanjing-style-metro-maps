#!/usr/bin/env python3
"""南京地铁风格的巴黎地铁图（地铁 1–14 号线，含 3bis / 7bis）。

版面取自 RATP 官方示意图（2026-01 版矢量 PDF）：各线走线、站位、换乘胶囊、河道与市区轮廓
都由 tools/trace/ratp_extract.py 从官方图里提取；站名与站序来自 OpenStreetMap 的线路关系；
中文站名取自中文维基百科各站条目名（运营方 RATP 没有发布中文站名）。本脚本只负责把这些数据换算成南京风格的图。
运行: python3 maps/build/paris.py  →  maps/paris.json
"""
import json, math, os, re, heapq, unicodedata, collections
from paris_names import ZH

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, '..', '..', 'reference', 'paris')
D = json.load(open(os.path.join(REF, 'ratp_layout.json')))
S = float(os.environ.get('PARIS_S', 3.3))    # PDF 点 → 像素。越小画幅越紧、线相对越粗；并行线中心距 = 5.2 点 × S
OX = round(40 - 60 * S)                       # 内容左缘（官方图 x=60 点处）留 40px
LX = int(OX + 1045 * S)                       # 图例栏左缘：放在 1 号线东端以东、11 号线东段的下方
W = max(LX + 334 + 44, int(OX + 1125 * S) + 60)
TS = round(W * 0.0745)                        # 标题字号，按画幅宽定（南京是 271 / 3635）
TY = round(W * 0.03 + TS * 0.83); TSY = round(TY + TS * 0.612)
OY = round(TSY + TS * 0.13 + 170 - 60 * S)    # 上方给标题留位置
LW = 15.4                  # 线宽：与南京官方图相同（并行线中心距 24px，线间还剩 8.6px）
def X(p): return (round(OX + p[0] * S, 1), round(OY + p[1] * S, 1))
def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s.replace('saint', 'st'))

ALIAS = {'ladefensegrandearche': 'La Défense', 'portedepantinparcdelavillette': 'Porte de Pantin', 'creteillechathopitalhenrimondor': "Créteil–L'Échat",
         'asnieresgennevillierslescourtilles': 'Les Courtilles', 'stdenispleyel': 'Saint-Denis–Pleyel', 'garedelest': "Gare de l'Est"}
ZKEY = {norm(k): k for k in ZH}
def fr(osm_name):
    k = norm(osm_name)
    return ALIAS.get(k) or ZKEY.get(k) or osm_name

# ── 手工补位：官方图上用半圆刻度 / 省略画法、自动识别不到的几个站（坐标为 PDF 点） ──
PATCH = {
    '3': {'Pont de Levallois - Bécon': (298.9, 278.26), 'Anatole France': (310.8, 290.2)},
    '13': {'Garibaldi': (480.1, 223.2), 'Basilique de Saint-Denis': (664.0, 131.0), 'Saint-Denis - Université': (677.5, 117.8)},
    '10': {'Mirabeau': (225.0, 779.0), 'Chardon-Lagache': (198.0, 787.3), "Église d'Auteuil": (212.0, 759.3)},
    '7bis': {'Danube': (901.0, 367.5)},
    '4': {'Barbara': (548.07, 949.8), 'Bagneux-Lucie Aubrac': (547.95, 971.6)},
    # 官方图把 11 号线东段画成箭头省略，这里沿原方向补全
    '11': {'Montreuil - Hôpital': (1046.0, 383.18), 'La Dhuys': (1069.0, 383.18), 'Coteaux Beauclair': (1092.0, 383.18), 'Rosny - Bois-Perrier': (1115.0, 383.18)},
}
D['lines']['11']['edges'].append([1057.03, 383.18, 1115.0, 383.18])
# 7 号线南端：官方图最后一站挨得很近，站名摆不下，这里按前面的站距顺延
_la = D['lines']['7']['stops']['Villejuif - Louis Aragon']
_end = max((e for e in D['lines']['7']['edges'] if abs(e[0] - _la['x']) < 1 and abs(e[2] - _la['x']) < 1), key=lambda e: max(e[1], e[3]))   # 最南的那段竖线
_ye = max(_end[1], _end[3])
PATCH['7'] = {'Villejuif - Louis Aragon': (_la['x'], _la['y'] + 8.3)}
D['lines']['7']['edges'].append([_end[0] if _end[1] > _end[3] else _end[2], _ye, _la['x'], _la['y'] + 8.3])

COLORS = {'1': '#ffcd00', '2': '#0064b0', '3': '#9f9825', '3bis': '#98d4e2', '4': '#c04191', '5': '#f28e42', '6': '#83c491', '7': '#f3a4ba', '7bis': '#83c491',
          '8': '#ceadd2', '9': '#d5c900', '10': '#e3b32a', '11': '#8d5e2a', '12': '#00814f', '13': '#98d4e2', '14': '#662483'}
DARKTXT = {'1', '3bis', '5', '6', '7', '7bis', '8', '9', '10', '13'}
ORDER = ['1', '2', '3', '3bis', '4', '5', '6', '7', '7bis', '8', '9', '10', '11', '12', '13', '14']

class Graph:
    def __init__(self, edges):
        self.pts = []; self.key = {}; self.adj = collections.defaultdict(dict)
        for x1, y1, x2, y2 in edges: self.edge(self.node((x1, y1)), self.node((x2, y2)))
    def node(self, q):
        k = (round(q[0], 1), round(q[1], 1))
        if k not in self.key: self.key[k] = len(self.pts); self.pts.append((q[0], q[1]))
        return self.key[k]
    def edge(self, a, b):
        if a != b: d = math.dist(self.pts[a], self.pts[b]); self.adj[a][b] = d; self.adj[b][a] = d
    def insert(self, p):
        best = None
        for a in list(self.adj):
            for b in self.adj[a]:
                if a < b:
                    pa, pb = self.pts[a], self.pts[b]; vx, vy = pb[0] - pa[0], pb[1] - pa[1]; L2 = vx * vx + vy * vy
                    t = 0 if L2 == 0 else max(0, min(1, ((p[0] - pa[0]) * vx + (p[1] - pa[1]) * vy) / L2))
                    q = (pa[0] + vx * t, pa[1] + vy * t); d = math.dist(p, q)
                    if best is None or d < best[0]: best = (d, a, b, q)
        d, a, b, q = best
        if math.dist(q, self.pts[a]) < 0.05: return a
        if math.dist(q, self.pts[b]) < 0.05: return b
        n = len(self.pts); self.pts.append(q); del self.adj[a][b]; del self.adj[b][a]; self.edge(a, n); self.edge(n, b)
        return n
    def path(self, a, b):
        dist = {a: 0}; prev = {}; h = [(0, a)]
        while h:
            d, u = heapq.heappop(h)
            if u == b: break
            if d > dist.get(u, 1e18): continue
            for v, w in self.adj[u].items():
                if d + w < dist.get(v, 1e18): dist[v] = d + w; prev[v] = u; heapq.heappush(h, (d + w, v))
        out = [b]
        while out[-1] != a: out.append(prev[out[-1]])
        return [self.pts[i] for i in out[::-1]]

def rdp(P, eps):
    if len(P) < 3: return list(P)
    a, b = P[0], P[-1]; L = math.dist(a, b) or 1e-9
    k, dm = 0, 0
    for i in range(1, len(P) - 1):
        d = abs((b[0] - a[0]) * (a[1] - P[i][1]) - (a[0] - P[i][0]) * (b[1] - a[1])) / L
        if d > dm: k, dm = i, d
    if dm <= eps: return [a, b]
    return rdp(P[:k + 1], eps)[:-1] + rdp(P[k:], eps)

def simplify(pts):
    """把折线化的圆弧还原成“拐点 + 圆角半径”。返回 [(x, y, r|None)]（PDF 点）。"""
    P = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, P[-1]) > 0.02: P.append(p)
    # 1) 合并共线点
    def turn(a, b, c):
        v1 = (b[0] - a[0], b[1] - a[1]); v2 = (c[0] - b[0], c[1] - b[1])
        return abs(math.degrees(math.atan2(v1[0] * v2[1] - v1[1] * v2[0], v1[0] * v2[0] + v1[1] * v2[1])))
    Q = [P[0]]
    for i in range(1, len(P) - 1):
        if turn(Q[-1], P[i], P[i + 1]) > 0.6: Q.append(P[i])
    Q.append(P[-1]); P = Q
    if len(P) < 3: return [(p[0], p[1], None) for p in P]
    n = len(P) - 1
    seg = [math.dist(P[i], P[i + 1]) for i in range(n)]
    arc = [seg[i] < 2.6 and not (i == 0 or i == n - 1) or (seg[i] < 1.2) for i in range(n)]
    out = [(P[0][0], P[0][1], None)]
    i = 0
    def direction(k): d = (P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]); l = math.hypot(*d); return (d[0] / l, d[1] / l)
    while i < n:
        if not arc[i]:
            if i > 0 and not arc[i - 1]: out.append((P[i][0], P[i][1], None))   # 两条直线段直接相接的尖角
            i += 1; continue
        j = i
        while j < n and arc[j]: j += 1
        # 弧段 P[i..j]，前后直线段是 i-1 与 j
        if i > 0 and j < n:
            d1, d2 = direction(i - 1), direction(j); cr = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(cr) > 0.2:
                a, b = P[i], P[j]
                t = ((b[0] - a[0]) * d2[1] - (b[1] - a[1]) * d2[0]) / cr
                c = (a[0] + d1[0] * t, a[1] + d1[1] * t)
                ang = math.acos(max(-1, min(1, d1[0] * d2[0] + d1[1] * d2[1])))
                out.append((c[0], c[1], math.dist(c, a) / math.tan(ang / 2) if ang > 0.05 else None))   # 切线长 = r·tan(偏转角/2)
            else:
                for q in rdp(P[i:j + 1], 0.25): out.append((q[0], q[1], 1.2))
        else:
            for q in rdp(P[i:j + 1], 0.25)[(1 if i == 0 else 0):]: out.append((q[0], q[1], 1.2))
        i = j
    if math.dist(out[-1][:2], P[-1]) > 0.02: out.append((P[-1][0], P[-1][1], None))
    return out

# ── 站点 ───────────────────────────────────────────────────────
pts_of = collections.defaultdict(dict)     # 法文站名 -> {线: (x,y) 点}
shape_of = {}
graphs = {}
for lid in ORDER:
    Ld = D['lines'][lid]; G = Graph(Ld['edges']); graphs[lid] = G
    stops = {k: (v['x'], v['y']) for k, v in Ld['stops'].items()}
    stops.update(PATCH.get(lid, {}))
    Ld['pos'] = {}
    for name, p in stops.items():
        if lid == '11' and name == 'Montreuil - Hôpital' and p[0] > 1050 and p[0] < 1060: p = PATCH['11'][name]
        n = G.insert(p); Ld['pos'][name] = n
        pts_of[fr(name)][lid] = G.pts[n]
        sh = Ld['stops'].get(name, {}).get('shape')
        if sh is not None: shape_of.setdefault(fr(name), sh)

def inside(p, poly):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly[:-1], poly[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def official_capsule(P):
    """包含该站全部线路停靠点的最小官方换乘符号 → (中心, 长, 宽, 角度)；找不到返回 None"""
    best = None
    for sh in D['shapes']:
        bb = sh['bb']; w, h = bb[2] - bb[0], bb[3] - bb[1]
        if max(w, h) > 60: continue
        if all(bb[0] - 0.8 <= p[0] <= bb[2] + 0.8 and bb[1] - 0.8 <= p[1] <= bb[3] + 0.8 for p in P) and all(inside(p, sh['poly']) for p in P):
            if best is None or w * h < best[0]: best = (w * h, sh)
    if not best: return None
    poly = best[1]['poly'][:-1]
    a, b = max(((math.dist(p, q), p, q) for p in poly for q in poly), key=lambda z: z[0])[1:]
    if (a[0], a[1]) > (b[0], b[1]): a, b = b, a
    L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    T = max(abs((p[0] - a[0]) * -uy + (p[1] - a[1]) * ux) for p in poly) - min((p[0] - a[0]) * -uy + (p[1] - a[1]) * ux for p in poly) if False else (max((p[0] - a[0]) * -uy + (p[1] - a[1]) * ux for p in poly) - min((p[0] - a[0]) * -uy + (p[1] - a[1]) * ux for p in poly))
    cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    cx, cy = (min(p[0] for p in poly) + max(p[0] for p in poly)) / 2, (min(p[1] for p in poly) + max(p[1] for p in poly)) / 2
    return (cx, cy), L, T, math.degrees(math.atan2(uy, ux))

def linedir(lid, name):
    """某线在某站处的走向（单位向量）"""
    G = graphs[lid]; n = D['lines'][lid]['pos'][name]; nb = list(G.adj[n])
    a, b = (G.pts[nb[0]], G.pts[nb[1]]) if len(nb) >= 2 else (G.pts[n], G.pts[nb[0]])
    l = math.dist(a, b) or 1; return ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
name_on = collections.defaultdict(dict)     # 归一化站名 -> {线: 原始站名}
for lid in ORDER:
    for nm in D['lines'][lid]['pos']: name_on[fr(nm)][lid] = nm
CAP_H = 17.7
def fit_capsule(name, per, ang):
    """给定朝向，求刚好罩住各线（含线宽）的胶囊：返回 (中心pt, 内腔全长px, 垂向最大偏移px)"""
    a_ = math.radians(ang); ux, uy = math.cos(a_), math.sin(a_)
    lo, hi, ps = 1e9, -1e9, []
    for lid, p in per.items():
        d = linedir(lid, name_on[name][lid]); sn = abs(d[0] * uy - d[1] * ux)
        t = p[0] * ux + p[1] * uy; e = 0 if sn < 0.34 else min(LW / 2 / sn, LW * 1.2) / S      # 顺着胶囊走的线不用加宽
        lo, hi = min(lo, t - e), max(hi, t + e); ps.append(-p[0] * uy + p[1] * ux)
    mt, mp = (lo + hi) / 2, (min(ps) + max(ps)) / 2
    c = (ux * mt - uy * mp, uy * mt + ux * mp)
    return c, (hi - lo) * S + CAP_H + 5, (max(ps) - min(ps)) / 2 * S
def snap_capsule(name, per, ang):
    """朝向尽量吸附到 0/45/90/135°；吸附后罩不住各线停靠点就保留原朝向"""
    snapped = round(ang / 45) * 45
    for a in ([snapped] if abs(ang - snapped) <= 25 else []) + [ang]:
        c, w, off = fit_capsule(name, per, a)
        if off <= CAP_H / 2 + 1.5 or a == ang:
            a = ((a + 90) % 180) - 90
            return c, round(max(37.7, w), 1), (90 if abs(abs(a) - 90) < 0.6 else round(a, 1))
capsule_report = []
stations = {}
for name, per in pts_of.items():
    P = list(per.values())
    far = max(((math.dist(a, b), a, b) for a in P for b in P), key=lambda z: z[0])
    if far[0] * S < 6:
        cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
        st = dict(x=X((cx, cy))[0], y=X((cx, cy))[1])
        sh = shape_of.get(name)
        if len(P) >= 2 and sh is not None:
            poly = D['shapes'][sh]['poly']; bb = D['shapes'][sh]['bb']; w, h = bb[2] - bb[0], bb[3] - bb[1]
            if max(w, h) < 16 and max(w, h) / min(w, h) > 1.35:
                # 官方胶囊的朝向：取多边形上相距最远的两点
                a, b = max(((math.dist(p, q), p, q) for p in poly[::2] for q in poly[::2]), key=lambda z: z[0])[1:]
                c, w_, a_ = snap_capsule(name, per, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
                st['x'], st['y'] = X(c); st['w'] = w_; st['angle'] = a_
    else:
        a, b = far[1], far[2]
        if (a[0], a[1]) > (b[0], b[1]): a, b = b, a
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        c, w_, a_ = snap_capsule(name, per, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        st = dict(x=X(c)[0], y=X(c)[1], w=w_, angle=a_)
    if len(P) >= 2:
        st['kind'] = 'interchange'
        oc = official_capsule(P)
        if oc:
            (cx, cy), L, T, ang = oc
            mine = (st.get('w', 30) + 2 * 2.8 + 13, st.get('angle'))
            x_, y_ = X((cx, cy)); st['x'], st['y'] = x_, y_
            if L / T > 1.25:
                # 朝向照官方符号（吸附到 45° 的倍数）；长度收紧到“刚好罩住本图画出的各条线”（官方符号常常还罩着 RER 等本图不画的线）
                c, w_, a_ = snap_capsule(name, per, ang)
                st['x'], st['y'] = X(c); st['w'] = w_; st['angle'] = a_
            else:
                st.pop('w', None); st.pop('angle', None)
                if L * S >= 34: st['kind'] = 'hub'; st['r'] = round(L * S / 2 - 2.8, 1)   # 官方画成大圆的才当枢纽；小圆按南京画法用默认胶囊
            capsule_report.append((name, round(L * S), round(T * S), round(ang), 'official'))
        else:
            capsule_report.append((name, round(st.get('w', 30)), 13, st.get('angle'), 'SPAN(无单一官方符号)'))
    stations[name] = st

# ── 线路 ───────────────────────────────────────────────────────
def item(name, lid):
    st = stations[fr(name)]; p = X(pts_of[fr(name)][lid])
    dx, dy = round(p[0] - st['x'], 1), round(p[1] - st['y'], 1)
    return {'s': fr(name), 'dx': dx, 'dy': dy} if abs(dx) > 0.3 or abs(dy) > 0.3 else fr(name)

def build_path(lid, seq):
    G = graphs[lid]; pos = D['lines'][lid]['pos']; out = [item(seq[0], lid)]
    for a, b in zip(seq[:-1], seq[1:]):
        poly = simplify(G.path(pos[a], pos[b]))
        for x, y, r in poly[1:-1]:
            q = X((x, y)); out.append([q[0], q[1]] + ([round(min(max(r * S, 8), 70), 1)] if r else []))
        out.append(item(b, lid))
    return out

lines = []
for lid in ORDER:
    Ld = D['lines'][lid]
    routes = [[n for n in r if n in Ld['pos']] for r in Ld['routes']]
    for extra in PATCH.get(lid, {}):       # 补位的站要回填到站序里
        pass
    main = max(routes, key=len)
    if lid == '11': main = main if 'Rosny - Bois-Perrier' in main else main
    branches = []
    mset = set(main)
    for r in routes:
        for v in (r, r[::-1]):
            # 与主线同向的那个朝向
            common = [n for n in v if n in mset]
            if len(common) >= 2 and main.index(common[0]) > main.index(common[-1]): continue
            i = 0
            while i < len(v):
                if v[i] not in mset:
                    j = i
                    while j < len(v) and v[j] not in mset: j += 1
                    seq = ([v[i - 1]] if i > 0 else []) + v[i:j] + ([v[j]] if j < len(v) else [])
                    if seq not in branches and seq[::-1] not in branches: branches.append(seq)
                    i = j
                else: i += 1
            break
    L = dict(id=lid, name=lid, color=COLORS[lid], path=build_path(lid, main))
    if lid in DARKTXT: L['textColor'] = '#231815'
    if branches:
        L['branches'] = []
        for b in branches:
            ends_free = b[-1] not in mset or b[0] not in mset
            L['branches'].append(dict(path=build_path(lid, b), badges=[dict(at='end' if b[-1] not in mset else 'start')] if ends_free else []))
    if lid == '11':   # 沙特莱一端四周都是线，徽标放在 11 号线进站那一段的下方
        p = X(pts_of['Châtelet']['11']); L['badges'] = [dict(x=p[0] + 14, y=p[1] + 26), dict(at='end')]
    if lid == '14':   # 北端徽标放到终点环正右，给普莱耶尔十字路的站名让位
        north = 'start' if main[0].startswith('Saint-Denis') else 'end'; p = X(pts_of['Saint-Denis–Pleyel']['14'])
        L['badges'] = [dict(x=p[0] + 20, y=p[1] - 22) if e == north else dict(at=e) for e in ('start', 'end')]
    if lid == '6':    # 戴高乐–星形一端：徽标放在线头右下、1 号线左侧的空当
        end = 'start' if main[0].startswith('Charles') else 'end'; p = X(pts_of['Charles de Gaulle–Étoile']['6'])
        q = X(pts_of['Nation']['6'])       # 民族站一端贴住线头
        L['badges'] = [dict(x=p[0] + 19, y=p[1] + 27) if e == end else dict(x=q[0] - 52, y=q[1] + 4) for e in ('start', 'end')]
    if lid == '10':   # 奥斯特利茨一端：徽标放在线头左下、5 号线左侧（官方图位置）
        e10 = 'start' if main[0].startswith('Gare d') else 'end'; q = X(pts_of["Gare d'Austerlitz"]['10'])
        w10 = X(pts_of[fr(main[-1] if e10 == 'start' else main[0])]['10'])      # 西端：徽标离开塞纳河带
        L['badges'] = [dict(x=q[0] - 46, y=q[1] + 30) if e == e10 else dict(x=w10[0] - 40, y=w10[1] + 16) for e in ('start', 'end')]
    if lid == '3bis':   # 甘必大一端：徽标放在 3 号线上方、3bis 线右侧（官方图位置）
        eg = 'start' if main[0] == 'Gambetta' else 'end'; q = X(pts_of['Gambetta']['3bis'])
        L['badges'] = [dict(x=q[0] + 23, y=q[1] - 58) if e == eg else dict(at=e) for e in ('start', 'end')]
    if lid == '7bis':   # 路易·布朗一端：徽标贴在胶囊右下，不要漂到 2 号线旁边
        eb = 'start' if main[0] == 'Louis Blanc' else 'end'; q = X(pts_of['Louis Blanc']['7bis'])
        L['badges'] = [dict(x=q[0] + 24, y=q[1] + 20) if e == eb else dict(at=e) for e in ('start', 'end')]
    if lid == '5':    # 意大利广场一端：徽标放在胶囊正下方、7 号线右侧，贴着自己的线
        e5 = 'start' if main[0].startswith('Place d') else 'end'; q = X(pts_of["Place d'Italie"]['5'])
        L['badges'] = [dict(x=q[0] + 2, y=q[1] + 26) if e == e5 else dict(at=e) for e in ('start', 'end')]
    if lid == '2':    # 民族站一端：徽标放在 2 号线与 9 号线之间、紧挨胶囊上端
        e2 = 'start' if main[0] == 'Nation' else 'end'; q = X(pts_of['Nation']['2'])
        L['badges'] = [dict(x=q[0] + 22, y=q[1] - 62) if e == e2 else dict(at=e) for e in ('start', 'end')]
    if lid == '11':   # 东段从斜线转入水平：用一段圆弧，罗曼维尔–卡诺放到水平段起点
        pth = L['path']; nm = lambda it: it if isinstance(it, str) else it.get('s') if isinstance(it, dict) else None
        ix = {nm(it): i for i, it in enumerate(pth) if nm(it)}
        a, b, c, d = (stations[k] for k in ('Mairie des Lilas', 'Serge Gainsbourg', 'Romainville–Carnot', 'Montreuil–Hôpital'))
        cx = b['x'] + (d['y'] - b['y']) * (b['x'] - a['x']) / (b['y'] - a['y'])
        c['x'], c['y'] = round(cx + 26, 1), d['y']      # 紧接圆弧之后，和下一站拉开
        pth[ix['Serge Gainsbourg'] + 1:ix['Montreuil–Hôpital']] = [[round(cx, 1), d['y'], 70], 'Romainville–Carnot']
    lines.append(L)
    print(lid, len(main), '站', '支线', [len(b) for b in branches])

# ── 标签方位：沿用官方图上文字相对站点的方位 ───────────────────────
words = [(float(a), float(b), float(c), float(e), w) for a, b, c, e, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]+)</word>', open(os.path.join(REF, 'ratp_words.html')).read())]
for name, st in stations.items():
    toks = [norm(t) for t in re.split(r"[\s\-–—'’·]+", name) if len(norm(t)) >= 4] or [norm(name)]
    sx, sy = (st['x'] - OX) / S, (st['y'] - OY) / S
    near = [w for w in words if abs((w[0] + w[2]) / 2 - sx) < 60 and abs((w[1] + w[3]) / 2 - sy) < 30 and any(t in norm(w[4].replace('&apos;', "'")) or norm(w[4]) in t for t in toks if len(norm(w[4])) >= 3)]
    if not near: continue
    x0, y0, x1, y1 = min(w[0] for w in near), min(w[1] for w in near), max(w[2] for w in near), max(w[3] for w in near)
    dx = 0 if x0 - 2 < sx < x1 + 2 else (x0 - sx if x0 > sx else x1 - sx)
    dy = 0 if y0 - 1 < sy < y1 + 1 else (y0 - sy if y0 > sy else y1 - sy)
    pos = ('N' if dy < 0 else 'S' if dy > 0 else '') + ('E' if dx > 0 else 'W' if dx < 0 else '')
    if pos: st['label'] = dict(prefer=pos)

for n in ['Gare du Nord', "Gare de l'Est", 'Saint-Lazare', 'Montparnasse–Bienvenüe', 'Gare de Lyon', "Gare d'Austerlitz", 'Bercy']:
    stations[n]['icons'] = ['rail']
stations["Aéroport d'Orly"]['icons'] = ['airport']
# 少数几处官方图文字更小、照搬方位会压线的标签，手工定位（相对站心的像素偏移）
MANUAL = {'Châtelet': (-50, 40, 'end'), 'Louvre–Rivoli': (-8, -44, 'middle'), 'Palais Royal–Musée du Louvre': (-22, -74, 'end'),
          "Chaussée d'Antin–La Fayette": (-6, -82, 'end'), 'Montparnasse–Bienvenüe': (-28, 40, 'end'), 'Sèvres–Babylone': (-34, -22, 'end'), 'Opéra': (40, -15, 'start'), 'Boulogne–Jean Jaurès': (-10, -62, 'end'),
          'Jaurès': (42, -24, 'start'), 'Charles de Gaulle–Étoile': (66, -40, 'start'), 'Invalides': (-22, -52, 'end'), 'Botzaris': (40, -12, 'start'),
          'Pasteur': (-22, -42, 'end'), 'École Vétérinaire de Maisons-Alfort': (38, -4, 'start'), 'Nation': (80, -6, 'start'), 'Pont de Neuilly': (28, -14, 'start'),
          'Cluny–La Sorbonne': (-30, -46, 'start'), 'Saint-François-Xavier': (25, -15, 'start'), "Église d'Auteuil": (12, -48, 'start'), 'Edgar Quinet': (-40, 22, 'start'),
          'Arts et Métiers': (-16, -78, 'end'), 'Dupleix': (2, -50, 'start'), 'Havre–Caumartin': (0, 18, 'middle'),
          'Louise Michel': (31, -13, 'start'), 'Anatole France': (30, -20, 'start'), 'Richelieu–Drouot': (-20, -63, 'start'),
          'Maison Blanche': (30, -13, 'start'), 'Tolbiac': (-14, 6, 'end'), 'Denfert-Rochereau': (27, -25, 'start'), 'Raspail': (-21, 36, 'end'),
          'Château de Vincennes': (22, -13, 'start'), 'Bérault': (18, -42, 'start'), 'Villejuif–Louis Aragon': (22, -13, 'start'), "Place d'Italie": (32, -46, 'start'), 'Le Kremlin-Bicêtre': (22, -17, 'start'),
          'Villejuif–Léo Lagrange': (22, -23, 'start'), 'Villejuif–Paul Vaillant-Couturier': (22, -23, 'start')}   # 7 号线南支站距小，上面一站的站名要让开分岔，这几站依次往下排
for k, (dx, dy, a) in MANUAL.items(): stations[k]['label'] = dict(dx=dx, dy=dy, anchor=a)
stations['Anatole France']['label']['wrap'] = False
for k, pos in {'Chevilly-Larue': 'W', "L'Haÿ-les-Roses": 'W', 'Gallieni': 'N', 'Gare de Lyon': 'E',
               'Romainville–Carnot': 'N', 'La Dhuys': 'N', 'Montreuil–Hôpital': 'S', 'Coteaux Beauclair': 'S'}.items(): stations[k]['label'] = dict(pos=pos)   # 11 号线东段：站名上下交错，各自对准站点
stations['Charles de Gaulle–Étoile'].update(h=30, x=stations['Charles de Gaulle–Étoile']['x'] + 4, y=stations['Charles de Gaulle–Étoile']['y'] + 4)   # 胶囊加厚，把 6 号线的线头也罩进去
stations['Havre–Caumartin']['label']['halo'] = True     # 四周都是线，只能压在 3 号线上，垫白边
# 官方方位压到河岸 / 线路的几处，改指定方位
for k, pos in {'Carrefour Pleyel': 'SE', 'Cour Saint-Émilion': 'E', 'Bibliothèque François Mitterrand': 'NW', 'Porte de Pantin': 'N', 'Front Populaire': 'N', 'Château Rouge': 'W', 'Aimé Césaire': 'S', 'Ternes': 'SE', 'Nationale': 'N', 'Villejuif–Gustave Roussy': 'W'}.items():
    stations[k]['label'] = dict(prefer=pos)
for k, pos in {'Les Sablons': 'NE', 'Tuileries': 'N', 'Saint-Marcel': 'E', 'Porte de Vincennes': 'N'}.items(): stations[k]['label'] = dict(prefer=pos)
for k in ['Wagram', 'Malesherbes']: stations[k]['label'] = dict(pos='W')
stations['Saint-Sébastien–Froissart']['label'] = dict(pos='E')   # 位置不变，只是定死：自动摆放把折行站名的外接框角算作碰到 5 号线（实际墨迹不碰），会一直报软警告
stations["Gare d'Austerlitz"].update(label=dict(dx=76, dy=0, anchor='start'), iconAt=dict(dx=34, dy=-4))     # 与胶囊同高，略低一点避开 14 号线
stations['Gambetta']['label'] = dict(dx=0, dy=24, anchor='middle')
stations['Pont Neuf']['label'] = dict(dx=0, dy=24, anchor='middle')      # 整个落在水面上
stations['Miromesnil']['w'] -= 7; stations['Miromesnil']['x'] -= 1; stations['Miromesnil']['y'] -= 1   # 东南端不要碰到 12 号线
stations['Jaurès']['w'] += 4

# ── 地形：官方图上的河道与巴黎市区轮廓 ─────────────────────────────
def poly(pts, step=1):
    out = [list(X(p)) for p in pts[::step]]
    return out
H = int(OY + 1059 * S + 180)
river = max(D['water'], key=len); isles = [w for w in D['water'] if w is not river]
# 官方图的河道在图框处截断；这里把三个断头延到画布边（西北端转向正西，避开标题）
xl, xr, yb = -OX / S - 6, (W - OX) / S + 6, (H - OY) / S + 6
assert abs(river[391][0] - 859.5) < 0.2 and abs(river[417][0] - 872.9) < 0.2 and abs(river[442][1] - 885.3) < 0.2 and abs(river[468][1] - 872.0) < 0.2 and len(river) == 847
# 马恩河：向东一直画到图例栏下面（图例栏盖住它的尽头），不在半空留断头，也不从图例栏右侧再露出来
xm = (LX + 160 - OX) / S
river = ([[287.0, 65.4, 9]] + river[1:392] + [[859.5, yb], [872.9, yb]] + river[417:443] + [[xm, 885.3], [xm, 872.0]] + river[468:846] + [[292.5, 52.0, 14], [xl, 52.0], [xl, 65.4]])
def poly(pts): return [list(X(p)) + ([round(p[2] * S, 1)] if len(p) > 2 else []) for p in pts]
CITY = '#f5f6f8'
# 巴黎市区的表示法：line = 市区留白，只画一圈淡色市界线；outside = 市区留白，郊区上极淡的底色；fill = 市区整块淡灰（旧做法）
CITY_MODE = os.environ.get('PARIS_CITY', 'line')
if CITY_MODE == 'fill': city_layers = [dict(type='area', fill=CITY, points=poly(D['city']))]
elif CITY_MODE == 'outside': city_layers = [dict(type='area', fill='#f3f5f8', polygons=[[[0, OY - 40], [W, OY - 40], [W, H], [0, H]], poly(D['city'])])]
else: city_layers = [dict(type='area', fill='#ffffff', stroke='#c3ccd8', strokeWidth=3, dash='14 9', points=poly(D['city']))]
terrain = city_layers + [dict(type='water', polygons=[poly(river)])]
terrain += [dict(type='island', points=poly(w)) for w in isles]
def lab(text, px_, py_, **kw): return dict(type='water', rect=[0, 0, 0, 0], label=dict(text=text, x=X((px_, py_))[0], y=X((px_, py_))[1], **kw))
terrain += [lab('塞纳河', 308, 604.5, size=24, spacing=20), lab('塞纳河', 866.5, 1010, size=24, spacing=14, vertical=True), lab('马恩河', 1000, 878.6, size=22, spacing=18)]
# 两片森林：RATP 示意图不画，这里按地理关系补在市界之外的空处，作用相当于南京图的玄武湖、紫金山（图上直接标名，不进图例）。
# 布洛涅森林在 9 号线犬舍—欧特伊门以西、塞纳河弯以东；万塞讷森林在万塞讷城堡以南、镀金门以东、沙朗通以北
def wood(name, x0, y0, x1, y1, **kw):
    cx, cy = X(((x0 + x1) / 2, (y0 + y1) / 2))
    return dict(type='green', points=[list(X(p)) for p in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], r=round(11 * S), label=dict(text=name, x=cx, y=cy, **kw))
terrain += [wood('布洛涅森林', 103.5, 538, 136, 742, size=24, spacing=30, vertical=True), wood('万塞讷森林', 961, 758, 1032, 842, size=24, spacing=8)]

LOGO = '<circle r="44" fill="none" stroke="#142f5c" stroke-width="7"/><path d="M-24 22V-22h9L0 4l15-26h9V22h-9V-6L3 16h-6L-15-6V22z" fill="#142f5c"/>'
TX = (60 + LX) / 2
furniture = dict(
    title=dict(text='巴黎地铁运营线路图', x=W / 2, y=TY, size=TS, spacing=round(TS * 0.107), sub='Paris Métro System Map', subSize=round(TS * 0.55), subY=TSY, subSpacing=4),
    compass=dict(onLegend=32, size=102),
    legend=dict(x=LX, bottom=H - int(H * 0.045), w=334, headH=117, logo=LOGO, brand='巴黎地铁', brandSub='MÉTRO DE PARIS', title='运营线路图', titleSub='System Map',
                linesTitle='地铁线路号', keyTitle='图标', titleSize=45, rowH=38, badgeRight=234,
                key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='urban', text='地铁线路'),
                     dict(kind='icons', icons=['airport', 'rail'], text='机场/火车站'), 
                     (dict(kind='dash', stroke='#c3ccd8', dash='14 9', width=3, text='巴黎市界') if CITY_MODE == 'line' else dict(kind='swatch', fill='#ffffff' if CITY_MODE == 'outside' else CITY, stroke='#d5d9e0', text='巴黎市区'))]),
    notes=[dict(x=61, y=H - 45, size=20, text='南京地铁风格 · 版面依据 RATP 官方示意图（2026-01） · 站名站序依据 OpenStreetMap · 中文站名依据中文维基百科条目名 · 仅地铁 1–14 号线（含 3bis、7bis），只标同站换乘')])

# 中文站名：以中文维基百科各站条目名为准（reference/paris/names_zh.json，含出处与维基数据编号）
NAMES = json.load(open(os.path.join(REF, 'names_zh.json')))
# 同一个地名（Villejuif）在维基条目名里有“维勒瑞夫”“犹太城”两种写法，图上统一成前者
ZH_FIX = {k: v['zh'].replace('犹太城', '维勒瑞夫') for k, v in NAMES.items() if '犹太城' in (v.get('zh') or '')}
WRAP = {'Richard-Lenoir': 4, 'Arts et Métiers': 2, 'Mairie de Montreuil': 4}      # 个别站名强制折行（在第几个字后断），给旁边的线让地方
missing = []
for k, st in stations.items():
    zh = ZH_FIX.get(k) or (NAMES.get(k) or {}).get('zh') or ZH.get(k)
    if not zh: missing.append(k); zh = k
    if k in WRAP: zh = zh[:WRAP[k]] + '\n' + zh[WRAP[k]:]
    st['name'] = zh; st['en'] = k
# 线宽、站点、胶囊、终点环、徽标、字号全部用南京主题的原值，只调圆角和标签的折行/间距
theme = dict(cornerRadius=24, label=dict(offset=10, wrap={'from': 7.4}, condense={'from': 7.6, 'min': 0.82}), badge=dict(gap=10), icon=dict(before=True))
m = dict(meta=dict(name='巴黎地铁运营线路图', width=W, height=H,
                   source='版面: RATP Plan Métro 2026-01；站序: OpenStreetMap'), theme=theme, terrain=terrain, lines=lines, stations=stations, furniture=furniture)
# 底稿：只提供站名、站序、颜色、图廓和河道；线路版面不用它（见 tools/topology/layout.py）
json.dump(m, open(os.path.join(HERE, 'paris_base.json'), 'w'), ensure_ascii=False, indent=1)
import subprocess, sys
_root = os.path.join(HERE, '..', '..'); _out = os.path.join(HERE, '..', 'paris.json')
subprocess.run([sys.executable, os.path.join(_root, 'tools', 'topology', 'extract.py')], check=True)      # OSM → 纯拓扑
subprocess.run([sys.executable, os.path.join(_root, 'tools', 'topology', 'layout.py'), _out], check=True)  # 拓扑 → 版面
subprocess.run(['node', os.path.join(_root, 'tools', 'fix-corner-stations.mjs'), _out], check=True)        # 拐点上的车站挪到圆弧上
subprocess.run([sys.executable, os.path.join(_root, 'tools', 'topology', 'river.py'), _out], check=True)   # 河道：按“哪一岸、从哪两站之间穿过”在新版面上重新找路
for _ in range(3): subprocess.run(['node', os.path.join(_root, 'tools', 'place-labels.mjs'), _out], check=True)   # 站名精细摆放
subprocess.run(['node', os.path.join(_root, 'tools', 'place-labels.mjs'), _out, '--gap=135'], check=True)  # 还躲不开的：允许离站点再远一些
subprocess.run(['node', os.path.join(_root, 'tools', 'place-labels.mjs'), _out, '--halo'], check=True)     # 实在躲不开线的站名垫白边
print('S', S, 'OX', OX, 'OY', OY); print(len(stations), '站', len(lines), '线', W, 'x', H, '| 缺译名:', missing)
print('换乘站', len(capsule_report), '其中取官方符号', sum(1 for c in capsule_report if c[4] == 'official'), '| 其余:', [c[0] for c in capsule_report if c[4] != 'official'])
