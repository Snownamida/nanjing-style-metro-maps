#!/usr/bin/env python3
"""从底图 (maps/build/paris_base.json) 的河道多边形里读出拓扑信息：河的中线、每个站在哪一岸、河从哪些相邻两站之间穿过。
排版 (layout.py) 用它给跨河的站间多留一点长度；画河 (river.py) 用它在新版面上给河找路。"""
import json, os
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
BASE = json.load(open(os.path.join(ROOT, 'maps', 'build', 'paris_base.json')))
ON_ISLAND = {'Cité'}
names = list(BASE['stations'])
src = np.array([[BASE['stations'][k]['x'], BASE['stations'][k]['y']] for k in names], float)

poly = np.array([p[:2] for p in next(t for t in BASE['terrain'] if t.get('type') == 'water' and t.get('polygons'))['polygons'][0]], float)
iS = int(np.argmax(poly[:, 1])); iS = iS if abs(poly[iS + 1, 1] - poly[iS, 1]) < 1 else iS - 1          # 南端（塞纳河上游出图处）
iE = int(np.argmax(poly[:, 0])); iE = iE if abs(poly[iE + 1, 0] - poly[iE, 0]) < 1 else iE - 1          # 东端（马恩河出图处）
A, B, C = poly[:iS + 1], poly[iS + 1:iE + 1], poly[iE + 1:-2]                                           # 三段河岸


def nearest_on(pl, p):
    a, b = pl[:-1], pl[1:]; ab = b - a; t = np.clip(((p - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
    q = a + ab * t[:, None]; d = np.hypot(*(q - p).T); i = int(np.argmin(d)); return q[i], d[i], i


def dp(pts, tol):
    pts = [tuple(p) for p in pts]
    if len(pts) < 3: return pts
    a, b = np.array(pts[0]), np.array(pts[-1]); ab = b - a; L = np.hypot(*ab) or 1e-9
    d = [abs(ab[0] * (p[1] - a[1]) - ab[1] * (p[0] - a[0])) / L for p in pts]
    i = int(np.argmax(d))
    if d[i] <= tol: return [pts[0], pts[-1]]
    return dp(pts[:i + 1], tol)[:-1] + dp(pts[i:], tol)


BC = np.vstack([B, C])
seine0 = np.array([(p + nearest_on(BC, p)[0]) / 2 for p in A])                                         # 西端 → 南端
jB = int(np.argmin(np.hypot(*(B - np.array([B[:, 0].min(), B[np.argmax(B[:, 0]), 1]])).T)))            # 马恩河南岸起点（汇流处拐角）
marne0 = np.array([(p + nearest_on(C, p)[0]) / 2 for p in B[jB:]])                                      # 汇流处 → 东端
jq, _, ji = nearest_on(seine0, marne0[0])                                                              # 汇流点落在塞纳河中线上
seine0 = np.vstack([seine0[:ji + 1], [jq], seine0[ji + 1:]]); JS0 = ji + 1
marne0 = np.vstack([[jq], marne0])


def side_of(pl, p):
    """点在有向折线的左 (+1) 还是右 (-1)，以及到折线的距离。"""
    q, d, i = nearest_on(pl, p); t = pl[i + 1] - pl[i]; v = p - pl[i]
    return (1 if t[0] * v[1] - t[1] * v[0] > 0 else -1), d


c2_0 = np.vstack([marne0[::-1], seine0[:JS0][::-1]])                                                   # 马恩河东端 → 汇流 → 塞纳河下游 → 西端
bank1 = {k: side_of(seine0, src[i])[0] for i, k in enumerate(names)}
bank2 = {k: side_of(c2_0, src[i])[0] for i, k in enumerate(names)}



def chord_param(pl, a, b):
    """线段 a–b 与折线 pl 的交点在折线上的里程（没有交点返回 None；多个取中间那个）。"""
    out = []; acc = 0.0
    for i in range(len(pl) - 1):
        p, q = pl[i], pl[i + 1]; r = q - p; s_ = b - a; den = r[0] * s_[1] - r[1] * s_[0]; L = float(np.hypot(*r))
        if abs(den) > 1e-9:
            t = ((a[0] - p[0]) * s_[1] - (a[1] - p[1]) * s_[0]) / den; u = ((a[0] - p[0]) * r[1] - (a[1] - p[1]) * r[0]) / den
            if 0 <= t <= 1 and 0 <= u <= 1: out.append(acc + t * L)
        acc += L
    return sorted(out)[len(out) // 2] if len(out) % 2 == 1 else None


def proj_param(pl, p):
    q, d, i = nearest_on(pl, p); return float(sum(np.hypot(*(pl[k + 1] - pl[k])) for k in range(i)) + np.hypot(*(q - pl[i])))


B0 = {k: src[i] for i, k in enumerate(names)}


def crossing(u, v):
    """相邻两站 u、v 之间有没有河：'seine' / 'marne' / 'island'（一端在岛上）/ None。"""
    if u in ON_ISLAND or v in ON_ISLAND: return 'island'
    if bank1[u] != bank1[v] and chord_param(seine0, B0[u], B0[v]) is not None: return 'seine'
    if bank2[u] != bank2[v] and chord_param(marne0, B0[u], B0[v]) is not None: return 'marne'
    return None
