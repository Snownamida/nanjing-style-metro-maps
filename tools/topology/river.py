#!/usr/bin/env python3
"""把河道重新画成南京图那样的等宽折线河（横、竖、正 45°）。

用法：python3 tools/topology/river.py maps/paris.json

官方示意图上的河只提供“哪些站在哪一岸、河从哪些站之间穿过”这层关系：
1. 从底图 (maps/build/paris_base.json) 的河道多边形取出中线（塞纳河一条，马恩河一条支流）；
2. 按车站从底图到新版面的位移把中线的拐点带过去，抽稀，每一段取八个方向里最近的一个；
3. 线性规划求拐点位置：离带过去的位置尽量近；每个车站必须留在原来那一岸、离河至少一个安全距离；
   西岱岛上的站（西岱）必须落在河中线上；
4. 中线两侧各偏半个河宽得到多边形；岛画成河里的小胶囊；河名摆在不压线的直段上。
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.optimize import linprog

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = sys.argv[1]
BASE = json.load(open(os.path.join(ROOT, 'maps', 'build', 'paris_base.json')))
MAP = json.load(open(OUT))
HW = float(os.environ.get('RIVER_HW', 20))            # 河的半宽
MARGIN = HW + float(os.environ.get('RIVER_GAP', 13))  # 车站中心离河中线至少这么远
LMIN = 70.0
ON_ISLAND = {'Cité'}
D8 = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]

names = [k for k in MAP['stations'] if k in BASE['stations']]
src = np.array([[BASE['stations'][k]['x'], BASE['stations'][k]['y']] for k in names], float)
dst = np.array([[MAP['stations'][k]['x'], MAP['stations'][k]['y']] for k in names], float)
rbf = RBFInterpolator(src, dst, kernel='thin_plate_spline', smoothing=400.0)
W, H = MAP['meta']['width'], MAP['meta']['height']


def warp(pts): return rbf(np.array(pts, float).reshape(-1, 2))


from riverbase import seine0, marne0, c2_0, bank1, bank2, nearest_on, side_of, chord_param, proj_param, B0 as _B0all

# ── 2. 在新版面上给河找路 ──
# 官方图只用来回答两件事：每个站在哪一岸；河依次从哪些“相邻两站之间”穿过。
# 然后在新版面上找一条最短、拐弯最少的八方向折线：按同样的次序穿过这些站间，别的线一概不许碰。
ST = {k: np.array([MAP['stations'][k]['x'], MAP['stations'][k]['y']], float) for k in names}
B0 = _B0all
UE = sorted({tuple(sorted((p[i], p[i + 1]))) for L in MAP['lines'] for path in [L['path']] + [b_['path'] for b_ in L.get('branches', [])]
             for p in [[it if isinstance(it, str) else it.get('s') for it in path if isinstance(it, (str, dict))]] for i in range(len(p) - 1) if p[i] and p[i + 1] and p[i] != p[i + 1]})
UE = [e for e in UE if e[0] in ST and e[1] in ST]


ISL = sorted(ON_ISLAND & set(ST))
isl_edges = {i for i, e in enumerate(UE) if e[0] in ISL or e[1] in ISL}
seine_targets = []; marne_targets = []
for i, (u, v) in enumerate(UE):
    if i in isl_edges: continue
    t = chord_param(seine0, B0[u], B0[v])
    if t is not None and bank1[u] != bank1[v]: seine_targets.append((t, 'edge', i))
    t = chord_param(marne0, B0[u], B0[v])
    if t is not None and bank2[u] != bank2[v]: marne_targets.append((t, 'edge', i))
for k_ in ISL: seine_targets.append((proj_param(seine0, B0[k_]), 'point', k_))
seine_targets.sort(); marne_targets.sort()
XSET = {t[2] for t in seine_targets + marne_targets if t[1] == 'edge'}

G = float(os.environ.get('RIVER_GRID', 16)); CL, CS = 15.0, 17.0
ys_all = [p[1] for p in ST.values()]
X0, Y0 = -2 * G, min(ys_all) - 6 * G
NX = int((W - X0) / G) + 2; NY = int((H - 60 - Y0) / G) + 1
gx, gy = np.meshgrid(X0 + np.arange(NX) * G, Y0 + np.arange(NY) * G); PX = gx.ravel(); PY = gy.ravel(); NN = NX * NY
STEP = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def orient(ax, ay, bx, by, cx, cy): return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


dN = np.full(NN, 1e9); dX = np.full(NN, 1e9)                        # 到不可碰的线 / 到可穿越的线的最近距离
crossX = [np.full(NN, -1, int) for _ in range(4)]; crossBad = [np.zeros(NN, bool) for _ in range(4)]
ok4 = []
for d in range(4):
    dx, dy = STEP[d]; ixs = np.arange(NN) % NX; iys = np.arange(NN) // NX
    ok4.append((ixs + dx >= 0) & (ixs + dx < NX) & (iys + dy >= 0) & (iys + dy < NY))
for ei, (u, v) in enumerate(UE):
    a, b = ST[u], ST[v]; ab = b - a; L2 = float(ab @ ab)
    t = np.clip(((PX - a[0]) * ab[0] + (PY - a[1]) * ab[1]) / L2, 0, 1); dd = np.hypot(PX - a[0] - ab[0] * t, PY - a[1] - ab[1] * t)
    if ei in XSET: dX = np.minimum(dX, dd)
    elif ei not in isl_edges: dN = np.minimum(dN, dd)
    near = np.nonzero(dd < 2.5 * G)[0]
    if not len(near): continue
    o = orient(a[0], a[1], b[0], b[1], PX, PY)
    for d in range(4):
        dx, dy = STEP[d]; idx = near[ok4[d][near]]; nb = idx + dx + dy * NX
        hit = (o[idx] * o[nb] < 0) & (orient(PX[idx], PY[idx], PX[nb], PY[nb], a[0], a[1]) * orient(PX[idx], PY[idx], PX[nb], PY[nb], b[0], b[1]) < 0)
        h = idx[hit]
        if ei in isl_edges: continue
        if ei in XSET:
            crossBad[d][h[crossX[d][h] >= 0]] = True; crossX[d][h] = ei
        else: crossBad[d][h] = True
dS = np.full(NN, 1e9)
for k_, p in ST.items():
    if k_ in ISL: continue
    dS = np.minimum(dS, np.hypot(PX - p[0], PY - p[1]))
_deg = {}
for _u, _v in UE: _deg[_u] = _deg.get(_u, 0) + 1; _deg[_v] = _deg.get(_v, 0) + 1
dT = np.full(NN, 1e9)                                                # 终点站旁边还有线号牌，河要离得更远
for k_, p in ST.items():
    if _deg.get(k_) == 1: dT = np.minimum(dT, np.hypot(PX - p[0], PY - p[1]))
blocked = (dN < CL) | (dS < CS) | (dT < 95)
SOFT_R = float(os.environ.get('RIVER_SOFT', 62))
soft = np.clip((SOFT_R - np.minimum(np.minimum(dN, dS), dX)) / SOFT_R, 0, 1) * 3.0 + np.clip((170 - dT) / 170, 0, 1) * 2.0   # 贴着线走（包括将要穿过的那条）都算代价：河应该干脆利落地横穿
B1, B2 = 55.0, 150.0
import heapq


def move(node, d):
    """从 node 朝 d 走一步：返回 (邻点, 穿过的可穿越边或 -1)；不能走返回 None。"""
    d4 = d % 4; dx, dy = STEP[d]
    base_ = node if d < 4 else node + dx + dy * NX
    ix, iy = node % NX, node // NX
    if not (0 <= ix + dx < NX and 0 <= iy + dy < NY): return None
    if crossBad[d4][base_]: return None
    return node + dx + dy * NX, int(crossX[d4][base_])


def stage(sources, target, final=None, slack=260.0, forbid=None):
    dist = {}; par = {}; heap = []; res = []; best = None
    for c, node, d, pk in sources:
        if c < dist.get((node, d), 1e18): dist[(node, d)] = c; par[(node, d)] = pk; heapq.heappush(heap, (c, node, -1 if d is None else d))
    tp = ST[target[2]] if target and target[1] == 'point' else None
    while heap:
        c, node, d = heapq.heappop(heap); dkey = None if d < 0 else d
        if c > dist.get((node, dkey), 1e18): continue
        if best is not None and c > best + slack: break
        if final is not None and final(node):
            res.append((c, node, dkey, (node, dkey))); best = c if best is None else min(best, c); continue
        if tp is not None and math.hypot(PX[node] - tp[0], PY[node] - tp[1]) <= 0.75 * G:
            res.append((c, node, dkey, (node, dkey))); best = c if best is None else min(best, c); continue
        for d2 in (range(8) if dkey is None else ((dkey + k) % 8 for k in (0, 1, -1, 2, -2))):
            mv = move(node, d2)
            if mv is None: continue
            nb, xid = mv
            if blocked[nb] or (forbid is not None and forbid[nb]): continue
            turn = 0 if dkey is None else min((d2 - dkey) % 8, (dkey - d2) % 8)
            ln = G * (1.41421356 if d2 % 2 else 1.0)
            c2 = c + ln * (1 + soft[nb]) + (0, B1, B2)[turn]
            if xid >= 0:
                if not (target and target[1] == 'edge' and xid == target[2]): continue
                u = UE[xid][0]; mx, my = STEP[d2]; sg = mx * (ST[u][1] - PY[node]) - my * (ST[u][0] - PX[node])
                if (1 if sg > 0 else -1) != target[3][u]: continue
                res.append((c2, nb, d2, (node, dkey))); best = c2 if best is None else min(best, c2); continue
            if c2 < dist.get((nb, d2), 1e18): dist[(nb, d2)] = c2; par[(nb, d2)] = (node, dkey); heapq.heappush(heap, (c2, nb, d2))
    return res, par


def route(sources, targets, final, bank, flip=1, forbid=None):
    pars = []; src_ = sources
    for i, tg in enumerate(list(targets) + [None]):
        tg2 = None if tg is None else (tg + ({k_: bank[k_] * flip for k_ in UE[tg[2]]},) if tg[1] == 'edge' else tg)
        res, par = stage(src_, tg2, final=final if tg is None else None, forbid=forbid)
        pars.append((par, res))
        if not res:
            print('  河道找路失败于第', i, '关：', None if tg is None else (UE[tg[2]] if tg[1] == 'edge' else tg[2])); return None
        src_ = [(c, node, d, ('prev', pk)) for c, node, d, pk in res]
    c, node, d, pk = min(pars[-1][1])
    path = [node]; si = len(pars) - 1; key = (node, d)
    while True:
        p = pars[si][0].get(key)
        if p is None: break
        if p[0] == 'prev':
            si -= 1; key = p[1]
            if key[0] != path[-1]: path.append(key[0])
            continue
        key = p
        if key[0] != path[-1]: path.append(key[0])
    marks = None
    return path[::-1]


left_edge = [(0.0, n_, None, None) for n_ in range(0, NN, NX) if not blocked[n_]]
sp_ = route(left_edge, seine_targets, lambda n_: n_ // NX == NY - 1, bank1)
assert sp_, '塞纳河找不到路'
# 马恩河：从塞纳河最后一段（最后一次穿越之后）上的某一点分出去，向东出图
last_x = max(i for i in range(len(sp_) - 1) if move(sp_[i], next(d for d in range(8) if sp_[i] + STEP[d][0] + STEP[d][1] * NX == sp_[i + 1]))[1] >= 0)
near_seine = np.zeros(NN, bool)
for n_ in sp_:
    near_seine |= (np.abs(PX - PX[n_]) < 3.5 * G) & (np.abs(PY - PY[n_]) < 3.5 * G)
jt = warp([marne0[0]])[0]
tail = sp_[last_x + 3:-3]
msrc = [(float(np.hypot(PX[n_] - jt[0], PY[n_] - jt[1])) * 0.5, n_, None, None) for n_ in tail]
forbid = near_seine.copy()
for n_ in tail: forbid[n_] = False
mp_ = None
for _c, n_, _d, _p in sorted(msrc)[:25]:                             # 逐个试汇流点：离带过去的汇流位置近的先试
    fb = near_seine.copy(); fb &= ~((np.abs(PX - PX[n_]) < 5.5 * G) & (np.abs(PY - PY[n_]) < 5.5 * G))
    mp_ = route([(0.0, n_, None, None)], marne_targets, lambda q: q % NX == NX - 1, bank2, flip=-1, forbid=fb)
    if mp_: break


def corners(path, keep=()):
    out = [0]
    for i in range(1, len(path) - 1):
        if (path[i] - path[i - 1]) != (path[i + 1] - path[i]) or path[i] in keep: out.append(i)
    return out + [len(path) - 1]


jn = mp_[0] if mp_ else None
ci = corners(sp_, keep={jn})
V = [(float(PX[sp_[i]]), float(PY[sp_[i]])) for i in ci]; NS = len(V)
segs = [(i, i + 1) for i in range(NS - 1)]; seine_seq = list(range(NS)); seine_segs = list(range(NS - 1))
J = None; marne_seq = []; marne_segs = []
if mp_:
    J = next(k for k, i in enumerate(ci) if sp_[i] == jn); cm = corners(mp_)
    V += [(float(PX[mp_[i]]), float(PY[mp_[i]])) for i in cm[1:]]
    marne_seq = [J] + list(range(NS, len(V)))
    for a_, b_ in zip(marne_seq[:-1], marne_seq[1:]): marne_segs.append(len(segs)); segs.append((a_, b_))
K, M = len(V), len(segs)


def sector(a, b): return int(round(math.atan2(b[1] - a[1], b[0] - a[0]) / (math.pi / 4))) % 8


dirs = [sector(V[i], V[j]) for i, j in segs]
LMIN = 0.5 * G
c2_seq = marne_seq[::-1] + seine_seq[:J][::-1] if J is not None else []
m_rel = {k for i, k in enumerate(names) if nearest_on(c2_0, src[i])[2] < len(marne0) - 1}       # 只有挨着马恩河的站才拿马恩河判断左右


def solve(cons, eqs):
    # 变量：x,y (2K) | t (M) | 偏差 (2K)
    nv = 4 * K + M; c = np.zeros(nv); c[2 * K + M:] = 1.0; c[2 * K:2 * K + M] = 0.02
    Aeq, beq, Aub, bub = [], [], [], []
    for k, (i, j) in enumerate(segs):
        dx, dy = D8[dirs[k]]
        r = np.zeros(nv); r[2 * j] = 1; r[2 * i] = -1; r[2 * K + k] = -dx; Aeq.append(r); beq.append(0)
        r = np.zeros(nv); r[2 * j + 1] = 1; r[2 * i + 1] = -1; r[2 * K + k] = -dy; Aeq.append(r); beq.append(0)
    for v in range(K):
        for a in range(2):
            r = np.zeros(nv); r[2 * v + a] = 1; r[2 * K + M + 2 * v + a] = -1; Aub.append(r); bub.append(V[v][a])
            r = np.zeros(nv); r[2 * v + a] = -1; r[2 * K + M + 2 * v + a] = -1; Aub.append(r); bub.append(-V[v][a])
    for (k, S, sg, mg) in cons:                       # sg·n·(S − p_i) ≥ mg，n 是该段的左法向
        i = segs[k][0]; dx, dy = D8[dirs[k]]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
        r = np.zeros(nv); r[2 * i] = sg * nx; r[2 * i + 1] = sg * ny; Aub.append(r); bub.append(sg * (nx * S[0] + ny * S[1]) - mg)
    for (k, S) in eqs:
        i = segs[k][0]; dx, dy = D8[dirs[k]]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
        r = np.zeros(nv); r[2 * i] = nx; r[2 * i + 1] = ny; Aeq.append(r); beq.append(nx * S[0] + ny * S[1])
    bnd = [(None, None)] * (2 * K) + [(LMIN, None)] * M + [(0, None)] * (2 * K)
    res = linprog(c, A_ub=np.array(Aub), b_ub=bub, A_eq=np.array(Aeq), b_eq=beq, bounds=bnd, method='highs')
    return np.array(res.x[:2 * K]).reshape(K, 2) if res.status == 0 else None


def seg_side(Pv, k, S):
    """S 相对第 k 段：有符号的垂直距离（左为正）、沿段的投影参数、到线段的真实距离。"""
    a, b = Pv[segs[k][0]], Pv[segs[k][1]]; t = b - a; L = np.hypot(*t); u = t / L; v = S - a
    al = float(v @ u); sd = float(u[0] * v[1] - u[1] * v[0]); cl = min(max(al, 0), L); d = float(np.hypot(*(v - u * cl)))
    return sd, al, L, d


def violations(Pv, margin):
    """哪些车站站错了岸或贴河太近：用“最近的那一段”判断。"""
    out = []
    for k_, S in ST.items():
        if k_ in ON_ISLAND: continue
        for sg_list, bank, flip in ((seine_segs, bank1, 1), (marne_segs, bank2, -1)):
            if not sg_list or (flip < 0 and k_ not in m_rel): continue
            best = None
            for k in sg_list:
                sd, al, L, d = seg_side(Pv, k, S)
                if best is None or d < best[0]: best = (d, k, sd, al, L)
            d, k, sd, al, L = best
            want = bank[k_] * flip
            if d < margin - 0.5 or (sd * want < 0 and -10 < al < L + 10): out.append((k, k_, want))
    return out


cons, eqs, Pv = [], [], np.array(V, float)
for k_ in ISL:
    S = ST[k_]; k = min(seine_segs, key=lambda k: seg_side(Pv, k, S)[3]); eqs.append((k, tuple(S)))
P2 = solve(cons, eqs)
if P2 is None: eqs = []; P2 = solve(cons, eqs)
Pv = P2 if P2 is not None else Pv
seen = set()
for rnd in range(120):
    vio = [v for v in violations(Pv, MARGIN) if (v[0], v[1]) not in seen]
    if not vio: break
    for k, k_, want in vio[:4]:
        seen.add((k, k_))
        for mg in (MARGIN, MARGIN * 0.8, MARGIN * 0.62, HW + 2):
            trial = cons + [(k, tuple(ST[k_]), want, mg)]; P2 = solve(trial, eqs)
            if P2 is not None: cons, Pv = trial, P2; break
wrong = violations(Pv, 0.0); tight = violations(Pv, HW + 2)
print(f'  河道：塞纳河 {len(seine_segs)} 段、马恩河 {len(marne_segs)} 段；依次穿过 {len(seine_targets)} + {len(marne_targets)} 处；约束 {len(cons)} 条；站错岸 {len(wrong)} 个 {[v[1] for v in wrong][:8]}；压到河上 {len(tight)} 个 {[v[1] for v in tight][:8]}')

# ── 4. 多边形、岛、河名 ──
FAR = 6000.0


def band(seq, ext_first, ext_last):
    pts = [Pv[v].copy() for v in seq]
    if ext_first: d = pts[0] - pts[1]; pts[0] = pts[0] + d / np.hypot(*d) * FAR
    if ext_last: d = pts[-1] - pts[-2]; pts[-1] = pts[-1] + d / np.hypot(*d) * FAR
    L_, R_ = [], []
    for i, p in enumerate(pts):
        u1 = (p - pts[i - 1]) / np.hypot(*(p - pts[i - 1])) if i else None
        u2 = (pts[i + 1] - p) / np.hypot(*(pts[i + 1] - p)) if i < len(pts) - 1 else None
        u1 = u2 if u1 is None else u1; u2 = u1 if u2 is None else u2
        n1 = np.array([-u1[1], u1[0]]); n2 = np.array([-u2[1], u2[0]]); b = n1 + n2; bl = np.hypot(*b)
        if bl < 1e-6: b, sc = n1, 1.0
        else: b = b / bl; sc = min(1.0 / max(b @ n1, 0.2), 3.0)
        L_.append(p + b * HW * sc); R_.append(p - b * HW * sc)
    return [[round(float(x), 1), round(float(y), 1)] for x, y in L_ + R_[::-1]]


polys = [band(seine_seq, True, True)] + ([band(marne_seq, False, True)] if marne_segs else [])
MSEGS = [(np.array([MAP['stations'][a]['x'], MAP['stations'][a]['y']]), np.array([MAP['stations'][b]['x'], MAP['stations'][b]['y']])) for a, b in
         {tuple(sorted((p[i], p[i + 1]))) for L in MAP['lines'] for path in [L['path']] + [b_['path'] for b_ in L.get('branches', [])]
          for p in [[it if isinstance(it, str) else it.get('s') for it in path if isinstance(it, (str, dict))]] for i in range(len(p) - 1) if p[i] and p[i + 1]}]


def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-9), 0, 1); return float(np.hypot(*(p - a - ab * t)))


def clear_of_lines(c, u, half, pad):
    for s in np.linspace(-half, half, 9):
        p = c + u * s
        if not (40 < p[0] < W - 440 and 40 < p[1] < H - 80): return False
        if any(seg_dist(p, a, b) < pad for a, b in MSEGS): return False
    return True


terrain = [t for t in MAP['terrain'] if t.get('type') not in ('water', 'island')]
greens = [t for t in terrain if t.get('type') == 'green']; others = [t for t in terrain if t.get('type') != 'green']
new = [dict(type='water', polygons=[pg], r=round(HW * 1.4)) for pg in polys]


def capsule(c, u, ln, th):
    n = np.array([-u[1], u[0]]); pts = [c - u * ln / 2 - n * th / 2, c + u * ln / 2 - n * th / 2, c + u * ln / 2 + n * th / 2, c - u * ln / 2 + n * th / 2]
    return dict(type='island', points=[[round(float(x), 1), round(float(y), 1)] for x, y in pts], r=round(th / 2 - 1))


isl_done = []
for t in BASE['terrain']:
    if t.get('type') != 'island': continue
    cen0 = np.array([p[:2] for p in t['points']], float).mean(0)
    on = [k_ for k_ in ON_ISLAND if np.hypot(*(np.array([BASE['stations'][k_]['x'], BASE['stations'][k_]['y']]) - cen0)) < 90]
    target = ST[on[0]] if on else warp([cen0])[0]
    k = min(seine_segs, key=lambda k: seg_side(Pv, k, target)[3]); sd, al, L, d = seg_side(Pv, k, target)
    a, b = Pv[segs[k][0]], Pv[segs[k][1]]; u = (b - a) / L; ln = 150.0 if on else 110.0
    if L < ln + 30 and not on: continue
    al = min(max(al, ln / 2 + 10), L - ln / 2 - 10) if not on else al
    c = a + u * al
    if any(np.hypot(*(c - c2)) < (ln + l2) / 2 + 26 for c2, l2 in isl_done):
        for sh in (1, -1):
            c_try = c + u * sh * 140
            if 0 < (c_try - a) @ u < L and not any(np.hypot(*(c_try - c2)) < (ln + l2) / 2 + 26 for c2, l2 in isl_done): c = c_try; break
        else: continue
    if not on and not clear_of_lines(c, u, ln / 2 + 10, HW + 6): continue
    isl_done.append((c, ln)); new.append(capsule(c, u, ln, HW * 2 - 12))

for t in BASE['terrain']:
    lb = t.get('label')
    if t.get('type') != 'water' or not lb: continue
    target = warp([[lb['x'], lb['y']]])[0]; size = 22; sp = 22; half = (len(lb['text']) * size + (len(lb['text']) - 1) * sp) / 2
    seglist = marne_segs if '马恩' in lb['text'] else seine_segs
    best = None
    for k in seglist:
        a, b = Pv[segs[k][0]], Pv[segs[k][1]]; L = np.hypot(*(b - a)); u = (b - a) / L
        if k == seglist[-1] or k == seine_segs[0]: L = L + 2500; b = a + u * L
        if k == seine_segs[0]: a = a - u * 2500; L += 2500
        for al in np.arange(half + 30, L - half - 30, 20):
            c = a + u * al
            if not clear_of_lines(c, u, half, HW + 4): continue
            if any(np.hypot(*(c - c2)) < half + l2 / 2 + 20 for c2, l2 in isl_done): continue
            if any(np.hypot(*(c - np.array([x['label']['x'], x['label']['y']]))) < 500 for x in new if x.get('label')): continue
            dd = float(np.hypot(*(c - target)))
            if best is None or dd < best[0]: best = (dd, c, dirs[k])
    if not best: continue
    _, c, dr = best; dx, dy = D8[dr]
    L2 = dict(text=lb['text'], size=size, spacing=sp)
    if dx == 0: L2.update(vertical=True, x=round(float(c[0]), 1), y=round(float(c[1] - half), 1))
    else:
        L2.update(x=round(float(c[0]), 1), y=round(float(c[1]), 1))
        if dy != 0: L2['rotate'] = 45 if dx * dy > 0 else -45
    new.append(dict(type='water', rect=[0, 0, 0, 0], label=L2))

MAP['terrain'] = others + new + greens
json.dump(MAP, open(OUT, 'w'), ensure_ascii=False, indent=1)
