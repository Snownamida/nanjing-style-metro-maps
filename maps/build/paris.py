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
S = 4.6                    # PDF 点 → 像素
OX, OY = 40, 560           # 整体平移（给标题留位置）
LW = 12                    # 线宽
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
                out.append((c[0], c[1], math.dist(c, a) / math.tan((math.pi - ang) / 2) if ang > 0.05 else None))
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
                st['angle'] = round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1)
                st['w'] = round(max(w, h) * S - 14, 1)
    else:
        a, b = far[1], far[2]
        if (a[0], a[1]) > (b[0], b[1]): a, b = b, a
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        st = dict(x=X((cx, cy))[0], y=X((cx, cy))[1], w=round(far[0] * S + 22, 1), angle=round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1))
    if len(P) >= 2:
        st['kind'] = 'interchange'
        oc = official_capsule(P)
        if oc:
            (cx, cy), L, T, ang = oc
            mine = (st.get('w', 30) + 2 * 2.8 + 13, st.get('angle'))
            x_, y_ = X((cx, cy)); st['x'], st['y'] = x_, y_
            if L / T > 1.25:
                st['w'] = round(L * S - 13 - 2 * 2.8, 1); st['angle'] = round(ang, 1)   # 长度、朝向照官方，粗细用南京画法
                if abs(st['angle']) < 1.5 or abs(abs(st['angle']) - 180) < 1.5: st['angle'] = 0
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
    if lid == '11': L['badges'] = [dict(at='end')]
    if lid == '3bis': L['badges'] = [dict(at='start' if main[0] == 'Gambetta' else 'end', dx=0, dy=6)]
    if lid == '7bis': L['badges'] = [dict(at='end' if main[-1].startswith('Pré') else 'start')]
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
MANUAL = {'Châtelet': (-24, 46, 'end'), 'Louvre–Rivoli': (0, -44, 'middle'), 'Palais Royal–Musée du Louvre': (-22, -44, 'end'),
          "Chaussée d'Antin–La Fayette": (-4, -42, 'end'), 'Montparnasse–Bienvenüe': (-72, 38, 'end'), 'Opéra': (40, -15, 'start'), 'Boulogne–Jean Jaurès': (-10, -42, 'end')}
for k, (dx, dy, a) in MANUAL.items(): stations[k]['label'] = dict(dx=dx, dy=dy, anchor=a)
stations['Havre–Caumartin']['label'] = dict(prefer='SW')
stations['Jaurès']['label'] = dict(dx=42, dy=-24, anchor='start')

# ── 地形：官方图上的河道与巴黎市区轮廓 ─────────────────────────────
def poly(pts, step=1):
    out = [list(X(p)) for p in pts[::step]]
    return out
terrain = [dict(type='area', fill='#ffffff', points=poly(D['city'])), dict(type='water', polygons=[poly(w) for w in D['water']])]
def lab(text, px_, py_, **kw): return dict(type='water', rect=[0, 0, 0, 0], label=dict(text=text, x=X((px_, py_))[0], y=X((px_, py_))[1], **kw))
terrain += [lab('塞纳河', 357, 604.5, size=24, spacing=20), lab('塞纳河', 866.5, 1010, size=24, spacing=14, vertical=True), lab('马恩河', 1010, 882.5, size=22, spacing=18)]

W, H = int(OX + 1134 * S + 420), int(OY + 1088 * S + 90)
LOGO = '<circle r="44" fill="none" stroke="#142f5c" stroke-width="7"/><path d="M-24 22V-22h9L0 4l15-26h9V22h-9V-6L3 16h-6L-15-6V22z" fill="#142f5c"/>'
LX = int(OX + 1134 * S + 10)
furniture = dict(
    title=dict(text='巴黎地铁运营线路图', x=(OX + 1134 * S) / 2 + 20, y=330, size=230, spacing=22, sub='Paris Métro System Map', subSize=132, subY=470, subSpacing=4),
    compass=dict(x=LX + 167, y=1010, size=112),
    legend=dict(x=LX, y=1110, w=334, headH=117, logo=LOGO, brand='巴黎地铁', brandSub='MÉTRO DE PARIS', title='运营线路图', titleSub='System Map',
                linesTitle='地铁线路号', keyTitle='图标', titleSize=45, rowH=38,
                key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='urban', text='地铁线路'),
                     dict(kind='icons', icons=['airport', 'rail'], text='机场/火车站'), dict(kind='swatch', fill='#c7e0f6', text='河流'), dict(kind='swatch', fill='#ffffff', stroke='#d9d6c4', text='巴黎市区')]),
    notes=[dict(x=OX + 60, y=H - 46, size=20, text='南京地铁风格 · 版面依据 RATP 官方示意图（2026-01）· 站名站序依据 OpenStreetMap · 中文站名依据中文维基百科条目名 · 仅地铁 1–14 号线（含 3bis、7bis）')])

# 中文站名：以中文维基百科各站条目名为准（reference/paris/names_zh.json，含出处与维基数据编号）
NAMES = json.load(open(os.path.join(REF, 'names_zh.json')))
missing = []
for k, st in stations.items():
    zh = (NAMES.get(k) or {}).get('zh') or ZH.get(k)
    if not zh: missing.append(k); zh = k
    st['name'] = zh; st['en'] = k
theme = dict(lineWidth=LW, cornerRadius=22, stop=dict(r=4.6), terminal=dict(r=7.5, ring=3.2), interchange=dict(w=30, h=13, stroke=2.8), hub=dict(r=15),
             label=dict(size=20, subSize=8, offset=8), badge=dict(h=40, w1=20, w2=41, gap=7), background='#fbfaf2')
m = dict(meta=dict(name='巴黎地铁运营线路图', width=W, height=H, background='#fbfaf2',
                   source='版面: RATP Plan Métro 2026-01；站序: OpenStreetMap'), theme=theme, terrain=terrain, lines=lines, stations=stations, furniture=furniture)
json.dump(m, open(os.path.join(HERE, '..', 'paris.json'), 'w'), ensure_ascii=False, indent=1)
print(len(stations), '站', len(lines), '线', W, 'x', H, '| 缺译名:', missing)
print('换乘站', len(capsule_report), '其中取官方符号', sum(1 for c in capsule_report if c[4] == 'official'), '| 其余:', [c[0] for c in capsule_report if c[4] != 'official'])
