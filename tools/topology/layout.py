#!/usr/bin/env python3
"""只从拓扑出发给巴黎地铁排版（不用官方示意图的任何版面坐标）。

输入 reference/paris/topology.json（站序、地理坐标、节点处各线的环绕次序、同行线对）。
做法：
  1. 每条“相邻两站之间的边”取一个八方向之一。代价 = 偏离地理方向 + 中间站拐弯 + 节点处两条边同方向 / 环绕次序被打乱。
     节点内部怎么拐、怎么交叉都不计代价——换乘符号盖得住。
  2. 方向定了以后解线性最小二乘：每条边严格沿所选方向，长度尽量相等（站距均匀），整体尽量贴近地理位置。
  3. 1、2 交替几轮。
  4. 同行的线对在边上并排（各偏半格），每条线在车站的停靠点取它前后两条轨迹的交点，保证出了车站每一段都是横、竖或正 45°。
输出 maps/paris.json（沿用现有的站名、颜色、图廓；河道和森林按车站的位移一起变形过去）。
用法: python3 tools/topology/layout.py [输出.json]
"""
import json, math, os, sys, subprocess, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
T = json.load(open(os.path.join(ROOT, 'reference/paris/topology.json')))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'maps/paris.json')
STYLE = json.loads(subprocess.run(['git', '-C', ROOT, 'show', '7035d46:maps/paris.json'], capture_output=True, text=True, check=True).stdout)   # 站名、颜色、图廓、河道（河道坐标只用来变形）
SP = float(os.environ.get('TOPO_SP', 74))        # 相邻两站的目标间距（像素）
GAP = 17.6                                       # 并排线的中心距
DIRS = [(math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)) for k in range(8)]      # 0=东，顺时针（y 向下）

names = list(T['stations']); idx = {k: i for i, k in enumerate(names)}; n = len(names)
G = np.array([[T['stations'][k]['x'], T['stations'][k]['y']] for k in names], float)
# 地理坐标先做一次“市中心放大”：离沙特莱越远压得越紧，给密集的市中心留地方
c = G[idx['Châtelet']]; d = G - c; r = np.hypot(d[:, 0], d[:, 1]); RM = r.max()
G0 = c + d * ((np.maximum(r, 1) / RM) ** -0.45)[:, None]
seqs = []                                        # (线, 站序)
for lid, L in T['lines'].items():
    seqs.append((lid, L['main']))
    for b in L['branches']: seqs.append((lid, b))
edges = {}                                       # (u,v) u<v → 线集合
for lid, seq in seqs:
    for a, b in zip(seq, seq[1:]):
        e = (min(idx[a], idx[b]), max(idx[a], idx[b])); edges.setdefault(e, []);
        if lid not in edges[e]: edges[e].append(lid)
E = list(edges); m = len(E); eid = {e: i for i, e in enumerate(E)}
inc = collections.defaultdict(list)              # 车站 → [(边号, 出边时是否反向)]
for i, (u, v) in enumerate(E): inc[u].append((i, 0)); inc[v].append((i, 1))
med = np.median([np.hypot(*(G0[v] - G0[u])) for u, v in E]); G0 = (G0 - G0.mean(0)) / med    # 以“站距”为单位


def ang(p, q): return math.atan2(q[1] - p[1], q[0] - p[0])


def adiff(a, k):                                 # 角度 a 与第 k 个方向相差多少格（45° 为一格）
    x = (a - k * math.pi / 4 + math.pi) % (2 * math.pi) - math.pi
    return abs(x) / (math.pi / 4)


def out_sector(sec, i, rev): return (sec[i] + 4) % 8 if rev else sec[i]


# ── 骨架：节点 = 换乘站、端点、分岔；链 = 两个节点之间一串只属于同一组线路的普通站 ──
deg = {s: len(inc[s]) for s in range(n)}
is_node = [len(T['stations'][names[s]]['lines']) > 1 or deg[s] != 2 for s in range(n)]
for s in range(n):                                # 线路组合在这里变化的站也算节点
    if not is_node[s] and len({tuple(sorted(edges[E[i]])) for i, _ in inc[s]}) > 1: is_node[s] = True
chains = []                                       # (u, v, [沿途车站含两端])
seen = set()
for s in range(n):
    if not is_node[s]: continue
    for i, rev in inc[s]:
        if i in seen: continue
        seq = [s]; cur = s; ei = i
        while True:
            seen.add(ei); nxt = E[ei][1] if E[ei][0] == cur else E[ei][0]; seq.append(nxt); cur = nxt
            if is_node[cur]: break
            ei = next(j for j, _ in inc[cur] if j != ei)
        chains.append((s, cur, seq))
NODES = [s for s in range(n) if is_node[s]]; nid = {s: j for j, s in enumerate(NODES)}; K = len(NODES)
CU = np.array([nid[c[0]] for c in chains]); CV = np.array([nid[c[1]] for c in chains]); CN = np.array([len(c[2]) - 1 for c in chains], float)
S45 = math.sin(math.pi / 4)


def decomp(D):                                    # 位移 D 分解成相邻两个八方向：D = a·d_k + b·d_(k+1)，a、b ≥ 0
    L = np.hypot(D[:, 0], D[:, 1]) + 1e-9; th = np.arctan2(D[:, 1], D[:, 0]) % (2 * np.pi)
    k = np.floor(th / (np.pi / 4)).astype(int) % 8; phi = th - k * (np.pi / 4)
    b = L * np.sin(phi) / S45; a = L * np.cos(phi) - b * S45
    return k, np.maximum(a, 0), np.maximum(b, 0), th


node_ch = collections.defaultdict(list)           # 节点 → [(链号, 是否为链的终点端)]
for ci, (u, v, seq) in enumerate(chains): node_ch[nid[u]].append((ci, 0)); node_ch[nid[v]].append((ci, 1))
ARM = [(a_[0], b_[0], a_[1], b_[1]) for lst in node_ch.values() for x, a_ in enumerate(lst) for b_ in lst[x + 1:]]
ARM = np.array(ARM) if ARM else np.zeros((0, 4), int)
X0 = G0[NODES].copy()


def cost(xf, wb, wa=3.0, wg=0.006):
    X = xf.reshape(K, 2); D = X[CV] - X[CU]; k, a, b, th = decomp(D); L = a + b
    c_len = 3.0 * (((L - CN) ** 2) / CN).sum() + 30.0 * (np.maximum(0, 0.9 * CN - L) ** 2).sum()   # 站距均匀：链长 ≈ 站数；压得太短要重罚
    small = np.minimum(a, b)
    c_bend = (wb * small / (L + 1e-9) * np.where(CN <= 1, 6.0, 1.0)).sum()   # 拐弯：越接近一条直线越好；只有一段的链不许拐
    c_geo = wg * ((X - X0) ** 2).sum()
    tha = np.where(ARM[:, 2] == 0, th[ARM[:, 0]], th[ARM[:, 0]] + np.pi); thb = np.where(ARM[:, 3] == 0, th[ARM[:, 1]], th[ARM[:, 1]] + np.pi)
    dlt = np.abs((tha - thb + np.pi) % (2 * np.pi) - np.pi)
    c_arm = (wa * np.maximum(0, (np.radians(50) - dlt) / np.radians(50)) ** 2).sum()   # 同一节点的两条出线别挤在同一个方向
    return c_len + c_bend + c_geo + c_arm


from scipy.optimize import minimize
xf = X0.ravel().copy()
for wb in (0.3, 1.0, 2.5, 5.0):
    r_ = minimize(cost, xf, args=(wb,), method='L-BFGS-B', options=dict(maxiter=400, maxfun=200000)); xf = r_.x
    X = xf.reshape(K, 2); k, a, b, th = decomp(X[CV] - X[CU])
    print(f'  拐弯权重 {wb}: 代价 {r_.fun:.1f}，明显带拐的链 {int((np.minimum(a, b) / (a + b) > 0.12).sum())} / {len(chains)}')

# ── 定型：每条链要么是一条直线，要么两段相邻方向、在一个站上拐一次；然后用线性最小二乘把直线链对得分毫不差 ──
X = xf.reshape(K, 2); WL = np.full(len(chains), 4.0)
for rnd in range(10):
    k, a, b, th = decomp(X[CV] - X[CU]); L = a + b
    straight = (np.minimum(a, b) / L < 0.13) | (CN <= 1) | (np.minimum(a, b) < 0.75)
    ks = np.where(a >= b, k, (k + 1) % 8)                               # 直线链取更近的那个方向
    rows = []; rhs = []
    def eq(coefs, val, w):
        row = np.zeros(2 * K)
        for j, cf in coefs: row[j] += cf * w
        rows.append(row); rhs.append(val * w)
    for ci in range(len(chains)):
        u, v = CU[ci], CV[ci]
        if straight[ci]:
            dx, dy = DIRS[ks[ci]]
            eq([(2 * v, -dy), (2 * u, dy), (2 * v + 1, dx), (2 * u + 1, -dx)], 0.0, 300.0)        # 垂直分量 = 0
            eq([(2 * v, dx), (2 * u, -dx), (2 * v + 1, dy), (2 * u + 1, -dy)], CN[ci], WL[ci])    # 长度 ≈ 站数
        else:
            d1 = DIRS[k[ci]]; d2 = DIRS[(k[ci] + 1) % 8]; det = d1[0] * d2[1] - d1[1] * d2[0]
            ca = (d2[1] / det, -d2[0] / det); cb = (-d1[1] / det, d1[0] / det)                     # a = ca·D，b = cb·D
            eq([(2 * v, ca[0] + cb[0]), (2 * u, -ca[0] - cb[0]), (2 * v + 1, ca[1] + cb[1]), (2 * u + 1, -ca[1] - cb[1])], CN[ci], WL[ci])
    for j in range(K):
        eq([(2 * j, 1.0)], X0[j, 0], 0.03); eq([(2 * j + 1, 1.0)], X0[j, 1], 0.03)
    Xn = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0].reshape(K, 2)
    k2, a2, b2, _ = decomp(Xn[CV] - Xn[CU]); short = (a2 + b2) / CN < 0.85
    if np.abs(Xn - X).max() < 1e-3 and not short.any(): X = Xn; break
    WL[short] *= 3.0; X = Xn
k, a, b, th = decomp(X[CV] - X[CU]); L = a + b
straight = (np.minimum(a, b) / L < 0.02) | (CN <= 1)
print(f'  定型：{int(straight.sum())} 条直线链，{int((~straight).sum())} 条带一个拐的链；最短站距 {float((L / CN).min()):.2f}，最长 {float((L / CN).max()):.2f}（单位：标准站距）')

# ── 展开成每个车站的位置和每条边的方向 ──
P = np.zeros((n, 2)); sec = [0] * m
end_sec = {}                                      # (节点, 链号) → 出线方向，用来挑拐点放在链的哪一头
plan = []
for ci, (u, v, seq) in enumerate(chains):
    nE = len(seq) - 1
    if straight[ci]:
        kk = int(k[ci] if a[ci] >= b[ci] else (k[ci] + 1) % 8); plan.append([(kk, nE, float(L[ci]))])
    else:
        n1 = int(min(max(round(nE * a[ci] / L[ci]), 1), nE - 1))
        plan.append([(int(k[ci]), n1, float(a[ci])), (int((k[ci] + 1) % 8), nE - n1, float(b[ci]))])


def ends(ci, pl): return pl[0][0], (pl[-1][0] + 4) % 8          # 链在起点、终点两端的出线方向


for _ in range(3):                                # 带拐的链：两段谁先谁后，取让两端节点“每个方向只有一条线”的那种
    for ci, (u, v, seq) in enumerate(chains):
        if len(plan[ci]) < 2: continue
        best = None
        for pl in (plan[ci], plan[ci][::-1]):
            e0, e1 = ends(ci, pl); clash = 0
            for node, mine in ((nid[u], e0), (nid[v], e1)):
                for cj, endj in node_ch[node]:
                    if cj == ci: continue
                    ej = ends(cj, plan[cj])[endj]
                    clash += 3 if ej == mine else (1 if (ej - mine) % 8 in (1, 7) else 0)
            if best is None or clash < best[0]: best = (clash, pl)
        plan[ci] = best[1]
for ci, (u, v, seq) in enumerate(chains):
    p = X[nid[u]].copy(); P[u] = p; j = 0
    for kk, cnt, length in plan[ci]:
        step = length / cnt
        for _ in range(cnt):
            a_, b_ = seq[j], seq[j + 1]; p = p + np.array(DIRS[kk]) * step
            if not is_node[b_]: P[b_] = p
            ei = eid[(min(a_, b_), max(a_, b_))]; sec[ei] = kk if E[ei][0] == a_ else (kk + 4) % 8; j += 1
for s in NODES: P[s] = X[nid[s]]
res = []
for i, (u, v) in enumerate(E):
    x = (ang(P[u], P[v]) - sec[i] * math.pi / 4 + math.pi) % (2 * math.pi) - math.pi; res.append(abs(math.degrees(x)))
bad = [(names[E[i][0]], names[E[i][1]], round(res[i], 1)) for i in range(m) if res[i] > 0.5]
clashes = 0
for node, lst in node_ch.items():
    o = [ends(ci, plan[ci])[e_] for ci, e_ in lst]; clashes += len(o) - len(set(o))
print(f'  节点上两条出线同方向的情况 {clashes} 处')
P = P * SP

# ── 并排线对：轨迹偏移；每条线在车站的停靠点 = 它前后两条轨迹的交点 ──
ORDER = list(T['lines'])
lineseq = collections.defaultdict(list)
for lid, seq in seqs: lineseq[lid].append([idx[s] for s in seq])


def neighbors(lid, s):
    out = []
    for seq in lineseq[lid]:
        for j, x in enumerate(seq):
            if x == s:
                if j > 0: out.append(seq[j - 1])
                if j + 1 < len(seq): out.append(seq[j + 1])
    return out


off = {}                                         # (线, 边号) → 垂直于边方向（u→v 左手法线）的偏移
for i, (u, v) in enumerate(E):
    ls = edges[E[i]]
    if len(ls) == 1: off[(ls[0], i)] = 0.0; continue
    dx, dy = DIRS[sec[i]]; nx, ny = dy, -dx      # 法线
    score = {}
    for l in ls:                                  # 哪条线该在哪一侧：看它在这一段两头往哪边岔出去
        sc = 0.0
        for end, other in ((u, v), (v, u)):
            for w in neighbors(l, end):
                if w == other: continue
                q = P[w] - P[end]; sc += q[0] * nx + q[1] * ny
        score[l] = sc
    order = sorted(ls, key=lambda l: (score[l], ORDER.index(l)))
    for j, l in enumerate(order): off[(l, i)] = (j - (len(ls) - 1) / 2) * GAP
# 同一条线连续走几段并排时，保持在同一侧（否则会来回穿）
for lid in ORDER:
    for seq in lineseq[lid]:
        prev = None
        for a, b2 in zip(seq, seq[1:]):
            i = eid[(min(a, b2), max(a, b2))]; sgn = 1 if a < b2 else -1
            cur = off[(lid, i)] * sgn
            if prev is not None and len(edges[E[i]]) > 1 and abs(cur + prev) < 1e-6 and abs(prev) > 1e-6:
                partner = [l for l in edges[E[i]] if l != lid]
                for l in partner: off[(l, i)] = -off[(l, i)]
                off[(lid, i)] = -off[(lid, i)]; cur = -cur
            prev = cur if len(edges[E[i]]) > 1 else None


def track(lid, a, b2):                           # 线 lid 从站 a 到站 b2 的轨迹：过点 + 方向
    i = eid[(min(a, b2), max(a, b2))]; dx, dy = DIRS[sec[i]]; nx, ny = dy, -dx; o = off[(lid, i)]
    return (P[a][0] + nx * o, P[a][1] + ny * o), (dx, dy)


def meet(t1, t2, fallback):
    (p, d1), (q, d2) = t1, t2; den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-6:
        return ((p[0] + q[0]) / 2 + 0 * fallback[0], (p[1] + q[1]) / 2)
    t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den
    return (p[0] + t * d1[0], p[1] + t * d1[1])


stops = collections.defaultdict(dict)            # 站 → {线: 停靠点}；支线和主线在同一站共用
paths = {}
for lid, seq in seqs:
    s_ = [idx[x] for x in seq]; pts = []
    for j, s in enumerate(s_):
        tr = []
        if j > 0: tr.append(track(lid, s, s_[j - 1]))
        if j + 1 < len(s_): tr.append(track(lid, s, s_[j + 1]))
        if len(tr) == 2: p = meet(tr[0], tr[1], P[s])
        else:
            (q, d1) = tr[0]; t = (P[s][0] - q[0]) * d1[0] + (P[s][1] - q[1]) * d1[1]; p = (q[0] + t * d1[0], q[1] + t * d1[1])
        pts.append(p)
        stops[s].setdefault(lid, []).append(p)
    paths.setdefault(lid, []).append((s_, pts))

# ── 组装地图 JSON ──
stations = {}
minx = min(P[:, 0]); miny = min(P[:, 1]); P2 = P - [minx, miny]
SS = STYLE['stations']
W_CONTENT = P2[:, 0].max(); LX = int(W_CONTENT + 150); W = LX + 334 + 44
TS = round(W * 0.0745); TY = round(W * 0.03 + TS * 0.83); TSY = round(TY + TS * 0.612); OX = 110; OY = round(TSY + TS * 0.13 + 190)
H = int(P2[:, 1].max() + OY + 220)


def XY(p): return (round(p[0] - minx + OX, 1), round(p[1] - miny + OY, 1))


for s, k in enumerate(names):
    st = dict(name=SS[k]['name'], en=SS[k].get('en', k)); x, y = XY(P[s])
    if 'icons' in SS[k]: st['icons'] = SS[k]['icons']
    allp = [XY(p) for l in stops[s] for p in stops[s][l]]
    if len(stops[s]) > 1:
        cx = (min(p[0] for p in allp) + max(p[0] for p in allp)) / 2; cy = (min(p[1] for p in allp) + max(p[1] for p in allp)) / 2
        spread = max(math.hypot(p[0] - cx, p[1] - cy) for p in allp)
        ndirs = len({out_sector(sec, i, rev) for i, rev in inc[s]})
        x, y = round(cx, 1), round(cy, 1)
        if spread < 1.0:
            st['kind'] = 'hub' if ndirs >= 5 else 'interchange'
            if st['kind'] == 'hub': st['r'] = 17.5
        elif len({(round(p[0]), round(p[1])) for p in allp}) == 2 and spread < 12:
            a = max(allp, key=lambda p: (p[0], p[1])); b2 = min(allp, key=lambda p: (p[0], p[1]))
            st.update(kind='interchange', w=55.8, angle=round(math.degrees(math.atan2(a[1] - b2[1], a[0] - b2[0])) / 45) * 45)
        else:
            st.update(kind='hub', r=round(max(17.5, spread + 9.5), 1))
    st['x'], st['y'] = x, y
    stations[k] = st


def bend(s_, j):
    if j == 0 or j + 1 >= len(s_): return False
    a = eid[(min(s_[j - 1], s_[j]), max(s_[j - 1], s_[j]))]; b2 = eid[(min(s_[j], s_[j + 1]), max(s_[j], s_[j + 1]))]
    da = sec[a] if E[a][0] == s_[j - 1] else (sec[a] + 4) % 8; db = sec[b2] if E[b2][0] == s_[j] else (sec[b2] + 4) % 8
    return da != db


lines = []
for L0 in STYLE['lines']:
    lid = L0['name']; L1 = {k: v for k, v in L0.items() if k not in ('path', 'branches', 'badges')}
    def items(s_, pts):
        out = []
        for j, (s, p) in enumerate(zip(s_, pts)):
            k = names[s]; q = XY(p); dx = round(q[0] - stations[k]['x'], 2); dy = round(q[1] - stations[k]['y'], 2)
            it = dict(s=k)
            if abs(dx) > 0.05 or abs(dy) > 0.05: it['dx'], it['dy'] = dx, dy
            if bend(s_, j): it['r'] = 12 if len(stops[s]) > 1 else 21.3
            out.append(it if len(it) > 1 else k)
        return out
    main = paths[lid][0]; L1['path'] = items(*main)
    if len(paths[lid]) > 1: L1['branches'] = [dict(path=items(*b), badges=[]) for b in paths[lid][1:]]
    lines.append(L1)

# 河道、岛、森林、市界：按车站从官方版面到新版面的位移做反距离加权变形（只为保持“哪一岸、哪个岛”的关系）
src = np.array([[SS[k]['x'], SS[k]['y']] for k in names]); dst = np.array([XY(P[s]) for s in range(n)])


def warp(p):
    d2 = ((src - np.array(p[:2])) ** 2).sum(1) + 1.0; kk = np.argsort(d2)[:6]; w = 1.0 / d2[kk] ** 1.5
    q = np.array(p[:2]) + ((dst[kk] - src[kk]) * w[:, None]).sum(0) / w.sum()
    return [round(float(q[0]), 1), round(float(q[1]), 1)] + list(p[2:])


terrain = []
for t in STYLE['terrain']:
    t = json.loads(json.dumps(t))
    if 'points' in t: t['points'] = [warp(p) for p in t['points']]
    if 'polygons' in t: t['polygons'] = [[warp(p) for p in poly] for poly in t['polygons']]
    if 'label' in t and t['label'].get('x') is not None: t['label']['x'], t['label']['y'] = warp([t['label']['x'], t['label']['y']])
    if t.get('type') == 'area' and t.get('dash'): continue                     # 市界虚线变形后不可靠，先不画
    for kk in ('r',): t.pop(kk, None) if t.get('type') == 'water' else None
    terrain.append(t)
fu = json.loads(json.dumps(STYLE['furniture']))
fu['title'].update(x=W / 2, y=TY, size=TS, spacing=round(TS * 0.107), subSize=round(TS * 0.55), subY=TSY)
fu['legend'].update(x=LX, bottom=H - int(H * 0.045)); fu['legend']['key'] = [k for k in fu['legend']['key'] if k.get('kind') != 'dash']
key = fu['legend']['key']; i_ = next(i for i, k in enumerate(key) if k['kind'] == 'interchange'); key.insert(i_ + 1, dict(kind='hub', text='换乘枢纽'))
fu['notes'] = [dict(x=61, y=H - 45, size=20, text='南京地铁风格 · 版面由站序与换乘关系（拓扑）自动排出，未使用官方示意图的版面 · 站名站序依据 OpenStreetMap · 中文站名依据中文维基百科条目名 · 仅地铁 1–14 号线（含 3bis、7bis），只标同站换乘')]
mp = dict(meta=dict(name='巴黎地铁运营线路图', width=W, height=H, source='版面: 由拓扑自动排版；站序与经纬度: OpenStreetMap'), theme=STYLE['theme'], terrain=terrain, lines=lines, stations=stations, furniture=fu)
json.dump(mp, open(OUT, 'w'), ensure_ascii=False, indent=1)
nb = sum(1 for lid, lst in paths.items() for s_, _ in lst for j in range(len(s_)) if bend(s_, j))
print(f'{n} 站 {m} 条边 | 画幅 {W}×{H} | 拐点 {nb} 个（全部在站上）| 方向没对正的边 {len(bad)}: {bad[:12]}')
