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
STYLE = json.load(open(os.path.join(ROOT, 'maps/build/paris_base.json')))   # 站名、颜色、图廓、河道（河道坐标只用来变形）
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
# ── 混合整数规划（Nöllenburg–Wolff 的做法）──
# 顶点 = 节点 + 每条链上靠两端的两个普通站（链只允许在这两个站拐弯）；边 = 相邻顶点之间的一段，最短长度 = 这段的站距数
# 每条边在“地理方向及其左右各一格”三个八方向里选一个；各顶点处出边的环绕次序必须和地理上一致（保持拓扑）
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
groups = collections.defaultdict(list)            # 首尾相同的链并成一束，走同一条几何线
def _lines_of(ci): return set().union(*[set(edges[(min(a_, b_), max(a_, b_))]) for a_, b_ in zip(chains[ci][2], chains[ci][2][1:])])
for ci, (u, v, seq) in enumerate(chains):            # 只有“不同线路”的链才并成一束；同一条线的两半（环线）各走各的
    k_ = 0
    while (min(u, v), max(u, v), k_) in groups and any(_lines_of(cj) & _lines_of(ci) for cj in groups[(min(u, v), max(u, v), k_)]): k_ += 1
    groups[(min(u, v), max(u, v), k_)].append(ci)
V = list(NODES); vid = {s: j for j, s in enumerate(V)}
ME = []                                           # (顶点a, 顶点b, 最短长度, [沿途车站]) —— 只对每束里最长的那条链建边
rep_chain = {}
for key, cis in groups.items():
    ci = max(cis, key=lambda c: len(chains[c][2])); rep_chain[key] = ci
    u, v, seq = chains[ci]; nE = len(seq) - 1
    if len(cis) > 1 or nE == 1: cuts = [0, nE]                       # 一束多条链或只有一段：不许拐
    elif nE == 2: cuts = [0, 1, 2]
    else: cuts = [0, 1, nE - 1, nE]
    for a_, b_ in zip(cuts, cuts[1:]):
        for s_ in (seq[a_], seq[b_]):
            if s_ not in vid: vid[s_] = len(V); V.append(s_)
        ME.append((vid[seq[a_]], vid[seq[b_]], b_ - a_, seq[a_:b_ + 1]))
NV = len(V); NE_ = len(ME)
sec0 = [int(round(ang(G[V[a_]], G[V[b_]]) / (math.pi / 4))) % 8 for a_, b_, _, _ in ME]
CH = [[(sec0[e] + d) % 8 for d in (-1, 0, 1)] for e in range(NE_)]
vinc = collections.defaultdict(list)              # 顶点 → [(边, 是否反向)]，按地理方位排好
for e, (a_, b_, _, _) in enumerate(ME): vinc[a_].append((e, 0)); vinc[b_].append((e, 1))
for v_ in vinc: vinc[v_].sort(key=lambda t: ang(G[V[v_]], G[V[ME[t[0]][1] if not t[1] else ME[t[0]][0]]]) % (2 * math.pi))
# 每条线经过的顶点序列（用来算拐弯）
vseq_lines = []
for lid, seq in seqs:
    vs = [vid[idx[x]] for x in seq if idx[x] in vid]
    vseq_lines.append((lid, vs))
medge = {}
for e, (a_, b_, _, _) in enumerate(ME): medge[(a_, b_)] = (e, 0); medge[(b_, a_)] = (e, 1)
triples = {}
for lid, vs in vseq_lines:
    for a_, b_, c_ in zip(vs, vs[1:], vs[2:]):
        if (a_, b_) in medge and (b_, c_) in medge: triples[(a_, b_, c_)] = 1
triples = [t for t in triples if (t[2], t[1], t[0]) not in triples or t[0] < t[2]]
triples_all = list(triples)
if not os.environ.get('TOPO_NODEBEND'): triples = [t for t in triples if len(T['stations'][names[V[t[1]]]]['lines']) == 1]   # 换乘节点里的拐弯不计代价，也就不用建模
NT = len(triples)
ix = lambda v_: 2 * v_; iy = lambda v_: 2 * v_ + 1
A0 = 2 * NV; iA = lambda e, c_: A0 + 3 * e + c_
D0 = A0 + 3 * NE_; iD = lambda e: D0 + e
B0 = D0 + NE_; iB = lambda t: B0 + 3 * t                # bend, δ1, δ2
nbeta = sum(len(vinc[v_]) for v_ in range(NV) if len(vinc[v_]) >= 2); G0i = B0 + 3 * NT
NVAR0 = G0i + nbeta
MBIG = 140.0
def DUB(ln): return 3.0 * ln + 3.0             # 一条边最多拉到多长


# 跨河的站间多留一点长度，河才有地方过（否则两站只隔一个站距，河会贴着站点和线）
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import riverbase
XTRA = float(os.environ.get('TOPO_RIVERGAP', 0.6))


# 站名实在摆不下的站（上一轮 place-labels 剩下的）：与它相邻的站间各多留一点
_rf = os.path.join(ROOT, 'reference', 'paris', 'label_room.json')
ROOMY = json.load(open(_rf)) if os.path.exists(_rf) else {}; ROOM_W = float(os.environ.get('TOPO_ROOM', 0.35))     # 站 → 轮数（越难摆的留得越多）


def gap_w(a_, b_):
    k = riverbase.crossing(names[a_], names[b_]) if names[a_] in riverbase.B0 and names[b_] in riverbase.B0 else None
    return 1.0 + (XTRA if k in ('seine', 'marne') else XTRA / 2 if k == 'island' else 0.0) + ROOM_W * (min(ROOMY.get(names[a_], 0), 3) + min(ROOMY.get(names[b_], 0), 3))


def gaps_w(sq): return [gap_w(a_, b_) for a_, b_ in zip(sq, sq[1:])]


XLEN = [sum(gaps_w(sq)) - ln for (_a, _b, ln, sq) in ME]
rows = []                                         # (系数字典, 下界, 上界)


def add(coef, lo, hi): rows.append((coef, lo, hi))


def coordexpr(kind, v_, sgn=1.0):                # x、y、x+y、x−y 的系数
    if kind == 'x': return {ix(v_): sgn}
    if kind == 'y': return {iy(v_): sgn}
    if kind == 'p': return {ix(v_): sgn, iy(v_): sgn}
    return {ix(v_): sgn, iy(v_): -sgn}


def merge_(*ds):
    out = {}
    for d_ in ds:
        for k_, v_ in d_.items(): out[k_] = out.get(k_, 0.0) + v_
    return out


SECT = {0: ('y', 'x', 1, 1), 4: ('y', 'x', -1, 1), 2: ('x', 'y', 1, 1), 6: ('x', 'y', -1, 1),
        1: ('m', 'p', 1, 2), 5: ('m', 'p', -1, 2), 3: ('p', 'm', -1, 2), 7: ('p', 'm', 1, 2)}       # 方向 → (保持相等的量, 增长的量, 符号, 长度倍数)
for e, (a_, b_, ln, _) in enumerate(ME):
    add({iA(e, 0): 1, iA(e, 1): 1, iA(e, 2): 1}, 1, 1)
    for c_ in range(3):
        same, grow, sg, mult = SECT[CH[e][c_]]; Me = 2 * DUB(ln) + 2 * ln + 1     # 这条边最长 DUB，所以 M 只需这么大（比统一取 140 紧得多）
        add(merge_(coordexpr(same, a_, 1), coordexpr(same, b_, -1), {iA(e, c_): Me}), -np.inf, Me)
        add(merge_(coordexpr(same, a_, -1), coordexpr(same, b_, 1), {iA(e, c_): Me}), -np.inf, Me)
        add(merge_(coordexpr(grow, b_, sg), coordexpr(grow, a_, -sg), {iA(e, c_): -Me}), (1.4142 if mult == 2 else 1.0) * ln - Me, np.inf)
    for kind, sg in (('x', 1), ('x', -1), ('y', 1), ('y', -1)):
        add(merge_({iD(e): 1}, coordexpr(kind, a_, sg), coordexpr(kind, b_, -sg)), 0, np.inf)


def direxpr(e, rev, sgn=1.0): return {iA(e, c_): sgn * ((CH[e][c_] + (4 if rev else 0)) % 8) for c_ in range(3)}


gi = G0i
for v_ in range(NV):
    lst = vinc[v_]
    if len(lst) < 2: continue
    cnt = len(lst); beta = list(range(gi, gi + cnt)); gi += cnt
    for j in range(cnt):
        e1, r1 = lst[j]; e2, r2 = lst[(j + 1) % cnt]
        add(merge_(direxpr(e2, r2, 1), direxpr(e1, r1, -1), {beta[j]: 8}), 1, np.inf)       # 环绕次序：下一条出边的方向严格更大（只允许绕回一次）
    add({b_: 1 for b_ in beta}, 1, 1)
is_inter = [len(T['stations'][names[V[v_]]]['lines']) > 1 for v_ in range(NV)]
wbend = np.zeros(NT)
for t, (a_, b_, c_) in enumerate(triples):
    e1, r1 = medge[(a_, b_)]; e2, r2 = medge[(b_, c_)]
    ex = merge_(direxpr(e1, r1, 1), direxpr(e2, r2, -1), {iB(t) + 1: -8, iB(t) + 2: 8})
    add(merge_(ex, {iB(t): 1}), 0, np.inf); add(merge_(ex, {iB(t): -1}), -np.inf, 0)
    wbend[t] = 3.0 * float(os.environ.get("TOPO_WNODE", 0.4)) if is_inter[b_] else 3.0     # 换乘节点里拐弯几乎不计代价（符号盖得住），普通站上拐弯代价大


def solve_mip(extra, nextra, tl):
    # 形状保真（同第二段）：换乘站相对“缩放 σ、平移后的地理位置”的偏差
    anch = [v_ for v_ in range(NV) if is_inter[v_]]; geo = G0[V] - G0[V].min(0); wan = float(os.environ.get('TOPO_ANCHOR', 0.25))
    base = NVAR0 + nextra; nv = base + 3 + 2 * len(anch); arows = []
    for q_, v_ in enumerate(anch):
        for ax, it_ in ((0, base + 1), (1, base + 2)):
            dv = base + 3 + 2 * q_ + ax
            arows.append(({2 * v_ + ax: 1.0, base: -geo[v_, ax], it_: -1.0, dv: -1.0}, -np.inf, 0.0))
            arows.append(({2 * v_ + ax: -1.0, base: geo[v_, ax], it_: 1.0, dv: -1.0}, -np.inf, 0.0))
    allr = rows + extra + arows
    A = lil_matrix((len(allr), nv)); lo = np.zeros(len(allr)); hi = np.zeros(len(allr))
    for r_, (cf, l_, h_) in enumerate(allr):
        for k_, val in cf.items(): A[r_, k_] = val
        lo[r_] = l_; hi[r_] = h_
    cobj = np.zeros(nv)
    for e in range(NE_): cobj[iD(e)] = 1.0; cobj[iA(e, 0)] += 1.2; cobj[iA(e, 2)] += 1.2       # 总长 + 偏离地理方向
    for t in range(NT): cobj[iB(t)] = wbend[t]
    integ = np.zeros(nv); integ[A0:D0] = 1; integ[G0i:] = 1
    for t in range(NT): integ[iB(t) + 1] = 1; integ[iB(t) + 2] = 1
    lb = np.zeros(nv); ub = np.full(nv, 1.0); ub[:A0] = 80.0; ub[D0:B0] = [DUB(ME[e][2]) for e in range(NE_)]
    cobj[base + 3:] = wan; integ[base:] = 0; lb[base] = 0.5; ub[base] = 3.0; lb[base + 1:base + 3] = -200.0; ub[base + 1:base + 3] = 200.0; ub[base + 3:] = 200.0
    if WIN > 0:                                   # 每个顶点只许落在“放大后的地理位置”周围的一个窗口里：既收紧搜索，也保住整体形状
        for v_ in range(NV):
            if not is_inter[v_]: continue             # 只约束换乘站；端点和普通站跟着线走
            for ax in (0, 1): lb[2 * v_ + ax] = max(0.0, TGT[v_, ax] - WIN); ub[2 * v_ + ax] = TGT[v_, ax] + WIN
    for t in range(NT): ub[iB(t)] = 4.0
    r_ = milp(cobj, constraints=LinearConstraint(A.tocsr(), lo, hi), integrality=integ, bounds=Bounds(lb, ub), options=dict(time_limit=tl, mip_rel_gap=0.03, disp=False))
    return r_


DMIN = float(os.environ.get('TOPO_DMIN', 0.8))          # 不相邻的两条线之间至少隔多少个站距


def seg_pairs(Xv):                                # 不相邻的两条边相交或靠得太近（< 1 个站距）的边对
    S_ = np.array([[Xv[a_][0], Xv[a_][1], Xv[b_][0], Xv[b_][1]] for a_, b_, _, _ in ME]); out = []
    for e in range(NE_):
        d, hit = segdist(S_[e], S_)
        for f_ in np.nonzero((d < 0.97 * DMIN))[0]:
            if f_ <= e: continue
            if {ME[e][0], ME[e][1]} & {ME[f_][0], ME[f_][1]}: continue
            out.append((e, int(f_), bool(hit[f_])))
    return out


def segdist(sg, S2):
    p1 = sg[:2]; p2 = sg[2:]; q1 = S2[:, :2]; q2 = S2[:, 2:]
    def pt_seg(p, a_, b_):
        ab = b_ - a_; t = ((p - a_) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12); t = np.clip(t, 0, 1)
        pr = a_ + ab * t[:, None]; return np.hypot(*(p - pr).T)
    P1 = np.tile(p1, (len(S2), 1)); P2_ = np.tile(p2, (len(S2), 1))
    d = np.minimum(np.minimum(pt_seg(p1, q1, q2), pt_seg(p2, q1, q2)), np.minimum(pt_seg(q1, P1, P2_), pt_seg(q2, P1, P2_)))
    r_ = p2 - p1; s_ = q2 - q1; den = r_[0] * s_[:, 1] - r_[1] * s_[:, 0]; qp = q1 - p1
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (qp[:, 0] * s_[:, 1] - qp[:, 1] * s_[:, 0]) / den; u_ = (qp[:, 0] * r_[1] - qp[:, 1] * r_[0]) / den
    hit = (np.abs(den) > 1e-9) & (t > 1e-6) & (t < 1 - 1e-6) & (u_ > 1e-6) & (u_ < 1 - 1e-6)
    return np.where(hit, 0.0, d), hit


edge_of_union = {}
for e, (a_, b_, _, sq) in enumerate(ME):
    for x_, y_ in zip(sq, sq[1:]): edge_of_union[(min(x_, y_), max(x_, y_))] = e
ALLOWM = set()
for cr in T['crossings']:
    ea = tuple(sorted((idx[cr['a']['between'][0]], idx[cr['a']['between'][1]]))); eb = tuple(sorted((idx[cr['b']['between'][0]], idx[cr['b']['between'][1]])))
    if ea in edge_of_union and eb in edge_of_union: ALLOWM.add(frozenset((edge_of_union[ea], edge_of_union[eb])))
_span = float((G0.max(0) - G0.min(0)).max())
WIN = float(os.environ.get('TOPO_WIN', 0)); TGT = G0[V] * (float(os.environ.get('TOPO_SPAN', 40)) / _span); TGT = TGT - TGT.min(0) + WIN
print(f'  地理跨度 {_span:.1f} 个站距 → 目标跨度 {float(os.environ.get("TOPO_SPAN", 40)):.0f}，位置窗口 ±{WIN:.0f}')
extra = []; nextra = 0; done = set()
TL = float(os.environ.get('TOPO_TL', 240))
CACHE = os.environ.get('TOPO_CACHE', os.path.join(ROOT, 'reference/paris/topology_start.json'))
_cached = json.load(open(CACHE)) if os.path.exists(CACHE) and not os.environ.get('TOPO_FRESH') else None
if _cached and len(_cached['sel']) == NE_: print('  用缓存的起点方向（整数规划的结果）')
for rnd in range(0 if (_cached and len(_cached['sel']) == NE_) else int(os.environ.get('TOPO_ROUNDS', 1))):
    r_ = solve_mip(extra, nextra, TL)
    if r_.x is None: print('  求解失败：', r_.message); sys.exit(1)
    xs = r_.x; Xv = xs[:A0].reshape(NV, 2)
    viol = [(e, f_, h_) for e, f_, h_ in seg_pairs(Xv) if (e, f_) not in done and not (h_ and frozenset((e, f_)) in ALLOWM)]
    nb_ = sum(1 for t in range(NT) if xs[iB(t)] > 0.5 and not is_inter[triples[t][1]])
    print(f'  第 {rnd + 1} 轮求解：目标值 {r_.fun:.1f}（{r_.message[:40]}）普通站上的拐 {nb_} 个；相交或过近的边对 {len(viol)}')
    if not viol: break
    for e, f_, _ in viol:                           # 追加：这两条边必须在八个方向之一上被分开至少 1 个站距
        done.add((e, f_)); gam = [NVAR0 + nextra + d_ for d_ in range(8)]; nextra += 8
        extra.append(({g_: 1 for g_ in gam}, 1, 8))
        for d_ in range(8):
            same, grow, sg, mult = SECT[d_]
            for pa in (ME[e][0], ME[e][1]):
                for pb in (ME[f_][0], ME[f_][1]):
                    extra.append((merge_(coordexpr(grow, pb, sg), coordexpr(grow, pa, -sg), {gam[d_]: -MBIG}), mult * 1.0 - MBIG, np.inf))
if _cached and len(_cached['sel']) == NE_: sel = list(_cached['sel'])
else:
    sel = [CH[e][int(np.argmax([xs[iA(e, c_)] for c_ in range(3)]))] for e in range(NE_)]
    json.dump(dict(sel=sel), open(CACHE, 'w'))

# ── 第二段：方向固定 → 线性规划求最紧凑的位置；在此基础上逐条边试着改方向（局部搜索），逐对追加“分开至少一个站距” ──
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
me_chain = []                                     # 每条边属于哪一束（同一条链的几段一起转向时用）
for key, cis in groups.items():
    u, v, seq = chains[rep_chain[key]]; nE = len(seq) - 1
    cnt = 1 if (len(cis) > 1 or nE == 1) else (2 if nE == 2 else 3)
    me_chain += [len(set(me_chain))] * cnt if False else [key] * cnt
GROW = {k_: (SECT[k_][1], SECT[k_][2], SECT[k_][3]) for k_ in range(8)}


def cvec(kind, v_, sg):
    if kind == 'x': return [(ix(v_), sg)]
    if kind == 'y': return [(iy(v_), sg)]
    if kind == 'p': return [(ix(v_), sg), (iy(v_), sg)]
    return [(ix(v_), sg), (iy(v_), -sg)]


def lp(sel_, seps):
    nv = 2 * NV + NE_; ri = []; ci_ = []; va = []; bu = []; r_ = 0; rie = []; cie = []; vae = []; be = []; re_ = 0
    def ub_row(terms, rhs):                      # Σ terms ≤ rhs
        nonlocal r_
        for j, c_ in terms: ri.append(r_); ci_.append(j); va.append(c_)
        bu.append(rhs); r_ += 1
    for e, (a_, b_, ln, _) in enumerate(ME):
        same, grow, sg, mult = SECT[sel_[e]]
        for j, c_ in cvec(same, a_, 1.0) + cvec(same, b_, -1.0): rie.append(re_); cie.append(j); vae.append(c_)
        be.append(0.0); re_ += 1
        ub_row(cvec(grow, a_, sg) + cvec(grow, b_, -sg), -(1.4142 if mult == 2 else 1.0) * (ln + XLEN[e]))        # 斜线也按等距：dx = dy ≥ 站距/√2
        for kind, s2 in (('x', 1.0), ('x', -1.0), ('y', 1.0), ('y', -1.0)): ub_row(cvec(kind, a_, s2) + cvec(kind, b_, -s2) + [(2 * NV + e, -1.0)], 0.0)
    for e, f_, d_ in seps:
        same, grow, sg, mult = SECT[d_]
        for pa in (ME[e][0], ME[e][1]):
            for pb in (ME[f_][0], ME[f_][1]): ub_row(cvec(grow, pa, sg) + cvec(grow, pb, -sg), -(1.4142 if mult == 2 else 1.0) * DMIN)
    # 形状保真：各换乘站相对“整体缩放 σ、平移 (tx,ty) 后的地理位置”的偏差 |dx|+|dy|，σ、tx、ty 也是变量
    base = nv; isig, itx, ity = base, base + 1, base + 2; nv2 = base + 3 + 2 * len(ANCH)
    for q_, v_ in enumerate(ANCH):
        for ax, it_ in ((0, itx), (1, ity)):
            dv = base + 3 + 2 * q_ + ax
            ub_row([(2 * v_ + ax, 1.0), (isig, -GEO[v_, ax]), (it_, -1.0), (dv, -1.0)], 0.0)
            ub_row([(2 * v_ + ax, -1.0), (isig, GEO[v_, ax]), (it_, 1.0), (dv, -1.0)], 0.0)
    c_ = np.zeros(nv2); c_[2 * NV:nv] = 1.0; c_[:2 * NV] = 1e-4; c_[base + 3:] = WANCH
    bnds = [(0, None)] * nv + [(0.5, 3.0), (None, None), (None, None)] + [(0, None)] * (2 * len(ANCH))
    r = linprog(c_, A_ub=csr_matrix((va, (ri, ci_)), shape=(r_, nv2)), b_ub=bu, A_eq=csr_matrix((vae, (rie, cie)), shape=(re_, nv2)), b_eq=be, bounds=bnds, method='highs')
    if r.status != 0: return None, None
    return r.x[:2 * NV].reshape(NV, 2), float(r.x[2 * NV:nv].sum() + WANCH * r.x[base + 3:].sum())


ANCH = [v_ for v_ in range(NV) if is_inter[v_]]; GEO = G0[V] - G0[V].min(0); WANCH = float(os.environ.get('TOPO_ANCHOR', 0.25))


def sep_dirs(Xv_, e, f_):                         # 这两条边在八个方向上分得有多开，从最开的排起
    out = []
    for d_ in range(8):
        same, grow, sg, mult = SECT[d_]
        val = lambda v_: sg * (Xv_[v_][0] if grow == 'x' else Xv_[v_][1] if grow == 'y' else Xv_[v_][0] + Xv_[v_][1] if grow == 'p' else Xv_[v_][0] - Xv_[v_][1]) / mult
        out.append((min(val(ME[f_][0]), val(ME[f_][1])) - max(val(ME[e][0]), val(ME[e][1])), d_))
    return [d_ for _, d_ in sorted(out, reverse=True)]


def circ_ok(sel_, verts):
    for v_ in verts:
        lst = vinc[v_]
        if len(lst) < 2: continue
        o = [(sel_[e] + (4 if r1 else 0)) % 8 for e, r1 in lst]
        if len(set(o)) < len(o): return False
        if len(o) > 2 and sum((o[(j + 1) % len(o)] - o[j]) % 8 for j in range(len(o))) != 8: return False
    return True


WNODE = float(os.environ.get('TOPO_WNODE', 0.4))     # 换乘站里拐弯的代价相对普通站的比例：符号能盖住，但一路来回折也不好看


def nbends(sel_, node=False):
    tot = 0.0
    for a_, b_, c_ in (triples_node if node else triples):
        e1, r1 = medge[(a_, b_)]; e2, r2 = medge[(b_, c_)]
        d1 = (sel_[e1] + (4 if r1 else 0)) % 8; d2 = (sel_[e2] + (4 if r2 else 0)) % 8; t = abs(((d1 - d2 + 4) % 8) - 4)
        tot += t
    return tot


def violations(Xv_, seps):
    have = {frozenset((a_, b_)) for a_, b_, _ in seps}
    return [(e, f_) for e, f_, h_ in seg_pairs(Xv_) if not (h_ and frozenset((e, f_)) in ALLOWM) and frozenset((e, f_)) not in have]


triples_node = [t for t in triples_all if t not in set(triples)]


def evaluate(sel_, seps, rounds=3, careful=False):
    seps = list(seps); Xv_, length = lp(sel_, seps)
    if Xv_ is None: return math.inf, None, seps, 0
    for _ in range(rounds):
        viol = violations(Xv_, seps)
        if not viol: break
        trial = seps + [(e, f_, sep_dirs(Xv_, e, f_)[0]) for e, f_ in viol]
        X2, l2 = lp(sel_, trial)
        if X2 is not None: seps, Xv_, length = trial, X2, l2; continue
        if not careful: break
        for e, f_ in viol:                         # 一起加不可行：一条一条加，每条试最开的三个方向
            for d_ in sep_dirs(Xv_, e, f_)[:3]:
                X2, l2 = lp(sel_, seps + [(e, f_, d_)])
                if X2 is not None: seps, Xv_, length = seps + [(e, f_, d_)], X2, l2; break
    left = len([1 for e, f_, h_ in seg_pairs(Xv_) if not (h_ and frozenset((e, f_)) in ALLOWM)])
    cost = length + 3.0 * nbends(sel_) + 3.0 * WNODE * nbends(sel_, True) + 1.2 * sum(1 for e in range(NE_) if sel_[e] != sec0[e]) + 60.0 * left
    return cost, Xv_, seps, left


t0 = __import__('time').time()
_seps0 = [tuple(x_) for x_ in (_cached or {}).get('seps', [])] if (_cached and len(_cached['sel']) == NE_ and abs(_cached.get('dmin', -1) - DMIN) < 1e-9) else []
cost, Xv, seps, left = evaluate(sel, _seps0, rounds=6, careful=True)   # 缓存里连同分隔约束一起存着，重建时得到完全相同的版面
print(f'  线性规划起点：代价 {cost:.1f}，普通站拐弯 {nbends(sel):.0f} 格，换乘站里拐弯 {nbends(sel, True):.0f} 格，仍过近 {left} 对，分隔约束 {len(seps)} 条')
by_chain = collections.defaultdict(list)
for e, key in enumerate(me_chain): by_chain[key].append(e)
LS_TIME = float(os.environ.get('TOPO_LS', 0))        # 默认不再搜索，直接用缓存里打磨好的方向；想继续打磨就给个秒数
TIME = __import__('time').time


def candidates():
    cands = [([e], d_, None) for e in range(NE_) for d_ in (-1, 1)] + [(es, d_, None) for es in by_chain.values() if len(es) > 1 for d_ in (-1, 1)]
    for es in by_chain.values():                  # 把整条链拉直：所有段取同一个方向
        if len(es) > 1:
            a0, b0 = ME[es[0]][0], ME[es[-1]][1]; kc = int(round(ang(G[V[a0]], G[V[b0]]) / (math.pi / 4))) % 8
            cands += [(es, 0, (kc + d_) % 8) for d_ in (-1, 0, 1)]
    return cands


def apply(sel_, cand):
    es, d_, fixk = cand; new = list(sel_)
    for e in es:
        k_ = (sel_[e] + d_) % 8 if fixk is None else fixk
        if min((k_ - sec0[e]) % 8, (sec0[e] - k_) % 8) > (1 if fixk is None else 2): return None
        new[e] = k_
    if new == sel_ or not circ_ok(new, {ME[e][0] for e in es} | {ME[e][1] for e in es}): return None
    return new


def descend(state, deadline, seed):
    sel_, cost_, Xv_, seps_, left_ = state; cands = candidates()
    for sweep in range(8):
        improved = 0
        for ci_ in np.random.default_rng(seed * 100 + sweep).permutation(len(cands)):
            if TIME() > deadline: break
            new = apply(sel_, cands[ci_])
            if new is None: continue
            es = cands[ci_][0]; keep = [sp_ for sp_ in seps_ if sp_[0] not in es and sp_[1] not in es]
            c2, X2, s2, l2 = evaluate(new, keep, rounds=3)
            if c2 < cost_ - 1e-6: sel_, cost_, Xv_, seps_, left_ = new, c2, X2, s2, l2; improved += 1
        if not improved or TIME() > deadline: break
    return sel_, cost_, Xv_, seps_, left_


state = (sel, cost, Xv, seps, left)
state = descend(state, t0 + min(LS_TIME, 240), 0)
print(f'  局部搜索：代价 {state[1]:.1f}，普通站拐弯 {nbends(state[0]):.0f} 格，仍过近 {state[4]} 对，用时 {TIME() - t0:.0f}s')
kick = 0
while TIME() - t0 < LS_TIME:                       # 扰动：随机改几条边（或整条链）的方向，再搜；变好才留
    kick += 1; rngk = np.random.default_rng(1000 + kick); cands = candidates(); new = list(state[0])
    for _ in range(int(rngk.integers(2, 5))):
        n2 = apply(new, cands[int(rngk.integers(len(cands)))])
        if n2 is not None: new = n2
    c2, X2, s2, l2 = evaluate(new, [], rounds=5, careful=True)
    if X2 is None: continue
    trial = descend((new, c2, X2, s2, l2), min(TIME() + 75, t0 + LS_TIME), kick)
    if trial[1] < state[1] - 1e-6:
        state = trial; print(f'  第 {kick} 次扰动后变好：代价 {state[1]:.1f}，普通站拐弯 {nbends(state[0]):.0f} 格，仍过近 {state[4]} 对，用时 {TIME() - t0:.0f}s', flush=True)
sel, cost, Xv, seps, left = state
print(f'  打磨结束：共扰动 {kick} 次，代价 {cost:.1f}，普通站拐弯 {nbends(sel):.0f} 格，换乘站里拐弯 {nbends(sel, True):.0f} 格')
json.dump(dict(sel=[int(x_) for x_ in sel], seps=[[int(a_), int(b_), int(d_)] for a_, b_, d_ in seps], dmin=DMIN, cost=round(cost, 1)), open(CACHE, 'w'))
P = np.zeros((n, 2)); sec = [0] * m
for e, (a_, b_, ln, sq) in enumerate(ME):
    pa, pb = Xv[a_], Xv[b_]
    cw = np.concatenate([[0.0], np.cumsum(gaps_w(sq))])
    for j, s_ in enumerate(sq): P[s_] = pa + (pb - pa) * cw[j] / cw[-1]
    for x_, y_ in zip(sq, sq[1:]):
        ei = eid[(min(x_, y_), max(x_, y_))]; sec[ei] = sel[e] if E[ei][0] == x_ else (sel[e] + 4) % 8
# 一束里其余的链：沿同一条几何线均匀放站
bundle_off = {}
for key, cis in groups.items():
    if len(cis) < 2: continue
    rc = rep_chain[key]; ru, rv, rseq = chains[rc]; pa, pb = P[rseq[0]], P[rseq[-1]]
    for ci in cis:
        u, v, seq = chains[ci]; nE = len(seq) - 1; q0, q1 = (pa, pb) if seq[0] == rseq[0] else (pb, pa)
        cw = np.concatenate([[0.0], np.cumsum(gaps_w(seq))])
        for j, s_ in enumerate(seq):
            if j in (0, nE): continue
            P[s_] = q0 + (q1 - q0) * cw[j] / cw[-1]
        kk = sel[edge_of_union[(min(rseq[0], rseq[1]), max(rseq[0], rseq[1]))]]; kk = kk if seq[0] == rseq[0] else (kk + 4) % 8
        for x_, y_ in zip(seq, seq[1:]):
            ei = eid[(min(x_, y_), max(x_, y_))]; sec[ei] = kk if E[ei][0] == x_ else (kk + 4) % 8
    for slot, ci in enumerate(sorted(cis)): bundle_off[ci] = (slot - (len(cis) - 1) / 2) * GAP
if os.environ.get('TOPO_PRINT'):
    for nm in os.environ['TOPO_PRINT'].split('|'):
        v_ = vid[idx[nm]]; print('  顶点', nm, [round(float(c_), 2) for c_ in Xv[v_]], [(names[V[ME[e][1] if not r1 else ME[e][0]]], (sel[e] + (4 if r1 else 0)) % 8, ME[e][2]) for e, r1 in vinc[v_]])
res = []
for i, (u, v) in enumerate(E):
    x = (ang(P[u], P[v]) - sec[i] * math.pi / 4 + math.pi) % (2 * math.pi) - math.pi; res.append(abs(math.degrees(x)))
bad = [(names[E[i][0]], names[E[i][1]], round(res[i], 1)) for i in range(m) if res[i] > 0.5]
_w = float(P[:, 0].max() - P[:, 0].min()); SP = min(SP, float(os.environ.get('TOPO_WIDTH', 3040)) / _w); print(f'  版面 {_w:.1f} × {float(P[:, 1].max() - P[:, 1].min()):.1f} 个站距，站距 {SP:.1f}px')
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

# 一束（首尾相同的几条链）里各条链的并排偏移
for key, cis in groups.items():
    if len(cis) < 2: continue
    rseq = chains[rep_chain[key]][2]; e0 = eid[(min(rseq[0], rseq[1]), max(rseq[0], rseq[1]))]
    krep = sec[e0] if E[e0][0] == rseq[0] else (sec[e0] + 4) % 8
    for ci in cis:
        seq = chains[ci][2]
        for x_, y_ in zip(seq, seq[1:]):
            ei = eid[(min(x_, y_), max(x_, y_))]; sg_ = 1 if sec[ei] == krep else -1
            for l in edges[E[ei]]: off[(l, ei)] = sg_ * bundle_off[ci]

def _toff(lid, a_, b_):                           # 以行进方向为准的偏移
    i = eid[(min(a_, b_), max(a_, b_))]; t = sec[i] if E[i][0] == a_ else (sec[i] + 4) % 8
    return i, (1 if t == sec[i] else -1), t
for _ in range(6):
    chg = 0
    for lid in ORDER:
        for seq in lineseq[lid]:
            for order_ in (seq, seq[::-1]):
                for x_, y_, z_ in zip(order_, order_[1:], order_[2:]):
                    i1, s1, t1 = _toff(lid, x_, y_); i2, s2, t2 = _toff(lid, y_, z_)
                    if t1 != t2: continue
                    o1 = off[(lid, i1)] * s1; o2 = off[(lid, i2)] * s2
                    if abs(o1 - o2) > 1e-6 and len(edges[E[i2]]) == 1 and tuple(sorted((x_, y_))) != tuple(sorted((y_, z_))):
                        off[(lid, i2)] = o1 * s2; chg += 1
    if not chg: break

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
W_CONTENT = P2[:, 0].max(); LX = int(W_CONTENT + 325); W = LX + 334 + 44
TS = round(W * 0.0745); TY = round(W * 0.03 + TS * 0.83); TSY = round(TY + TS * 0.612); OX = 185; OY = round(TSY + TS * 0.13 + 190)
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
    if len(stops[s]) == 1 and allp: x, y = round(sum(p[0] for p in allp) / len(allp), 1), round(sum(p[1] for p in allp) / len(allp), 1)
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
    if lid == '3bis': L1['badges'] = [dict(at='end')]             # 全线只有 4 站，线号标一处就够
    if len(paths[lid]) > 1: L1['branches'] = [dict(path=items(*b), badges=[]) for b in paths[lid][1:]]
    lines.append(L1)

# 河道、岛、森林、市界：按车站从官方版面到新版面的位移做反距离加权变形（只为保持“哪一岸、哪个岛”的关系）
src = np.array([[SS[k]['x'], SS[k]['y']] for k in names]); dst = np.array([XY(P[s]) for s in range(n)])


from scipy.interpolate import RBFInterpolator
_rbf = RBFInterpolator(src, dst, kernel='thin_plate_spline', smoothing=float(os.environ.get('TOPO_SMOOTH', 400.0)))   # 平滑的薄板样条：河、岛、森林跟着车站整体变形，不追求逐站精确


def warp(p):
    q = _rbf(np.array([p[:2]], float))[0]
    return [round(float(q[0]), 1), round(float(q[1]), 1)] + list(p[2:])


SEGPX = np.array([[*XY(P[u]), *XY(P[v])] for u, v in E])


def free_spot(cx, cy, w, h):
    best = None
    for dx in range(-420, 421, 30):
        for dy in range(-420, 421, 30):
            x0, y0 = cx + dx - w / 2, cy + dy - h / 2
            if x0 < 20 or y0 < OY - 60 or x0 + w > LX - 20 or y0 + h > H - 120: continue
            hit = False
            for a_ in np.linspace(0, 1, 13):
                px = SEGPX[:, 0] + (SEGPX[:, 2] - SEGPX[:, 0]) * a_; py = SEGPX[:, 1] + (SEGPX[:, 3] - SEGPX[:, 1]) * a_
                if ((px > x0 - 150) & (px < x0 + w + 150) & (py > y0 - 120) & (py < y0 + h + 120)).any(): hit = True; break   # 左右多留些，给站名让地方
            if not hit and (best is None or dx * dx + dy * dy < best[0]): best = (dx * dx + dy * dy, cx + dx, cy + dy)
    return (best[1], best[2]) if best else None


terrain = []
for t in STYLE['terrain']:
    t = json.loads(json.dumps(t))
    if t.get('type') == 'green':
        xs_ = [p[0] for p in t['points']]; ys_ = [p[1] for p in t['points']]; cw = warp([(min(xs_) + max(xs_)) / 2, (min(ys_) + max(ys_)) / 2])
        w_, h_ = (max(xs_) - min(xs_)), (max(ys_) - min(ys_)); w_, h_ = min(w_, 260), min(h_, 300)
        spot = free_spot(cw[0], cw[1], w_, h_)
        if not spot: continue
        cx, cy = spot; t['points'] = [[cx - w_ / 2, cy - h_ / 2], [cx + w_ / 2, cy - h_ / 2], [cx + w_ / 2, cy + h_ / 2], [cx - w_ / 2, cy + h_ / 2]]
        lb_ = t['label']; n_ = len(lb_['text']); tot_ = n_ * lb_.get('size', 28) + (n_ - 1) * lb_.get('spacing', lb_.get('size', 28) * 0.35)
        lb_['x'], lb_['y'] = cx, (cy - tot_ / 2 if lb_.get('vertical') else cy); terrain.append(t); continue   # 竖排文字的 y 是第一个字的顶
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
fu['notes'] = [dict(x=61, y=H - 45, size=20, text='南京地铁风格 · 线路版面由站序与换乘关系（拓扑）自动排出，不依据官方示意图 · 站名站序依据 OpenStreetMap · 中文站名依据中文维基百科条目名 · 仅地铁 1–14 号线（含 3bis、7bis），只标同站换乘')]
mp = dict(meta=dict(name='巴黎地铁运营线路图', width=W, height=H, source='版面: 由拓扑自动排版；站序与经纬度: OpenStreetMap'), theme=STYLE['theme'], terrain=terrain, lines=lines, stations=stations, furniture=fu)
json.dump(mp, open(OUT, 'w'), ensure_ascii=False, indent=1)
nb = sum(1 for lid, lst in paths.items() for s_, _ in lst for j in range(len(s_)) if bend(s_, j))
print(f'{n} 站 {m} 条边 | 画幅 {W}×{H} | 拐点 {nb} 个（全部在站上）| 方向没对正的边 {len(bad)}: {bad[:12]}')
