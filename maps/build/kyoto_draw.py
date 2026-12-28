"""照 kyoto_design.py 的坐标连线，写出 maps/kyoto.json（由 kyoto.py 调用）。"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
import kyoto_design as D
from kyoto_names import N
THEME = json.load(open(HERE + 'paris_base.json'))['theme']
SEQ = D.SEQ; ORDER = list(SEQ); LN = {}
for l in ORDER:
    for k in SEQ[l]: LN.setdefault(k, []).append(l)
assert not [k for k in D.FIX if k not in LN], [k for k in D.FIX if k not in LN]
assert not [k for k in LN if k not in N], [k for k in LN if k not in N]
P = {}
for l in ORDER:
    s = SEQ[l]; last = None; assert s[0] in D.FIX and s[-1] in D.FIX, l
    for i, k in enumerate(s):
        if k not in D.FIX: continue
        P[k] = D.FIX[k]
        if last is not None:
            a, b = P[s[last]], P[k]; dx, dy = b[0] - a[0], b[1] - a[1]
            if min(abs(dx), abs(dy), abs(abs(dx) - abs(dy))) > .3: print('  不是横竖斜', l, s[last], '→', k, dx, dy)
            for j in range(last + 1, i): P[s[j]] = (a[0] + dx * (j - last) / (i - last), a[1] + dy * (j - last) / (i - last))
        last = i
LEFT, TOP, RIGHT, BOT = D.MARGIN
x0 = min(p[0] for p in P.values()) - LEFT; y0 = min(p[1] for p in P.values()) - TOP
W = int(max(p[0] for p in P.values()) - x0 + RIGHT); Ht = int(max(p[1] for p in P.values()) - y0 + BOT)
XY = lambda p: (p[0] - x0, p[1] - y0)
RAW = dict(P); P = {k: XY(p) for k, p in P.items()}
off = {}
for (a, b), sd in D.PAIRS:
    for l, o in sd.items():
        s = SEQ[l]; i, j = s.index(a), s.index(b)
        for t in range(min(i, j), max(i, j)): off[(l, frozenset(s[t:t + 2]))] = o
def unit(a, b):
    t = round(math.atan2(P[b][1] - P[a][1], P[b][0] - P[a][0]) / (math.pi / 4)) * math.pi / 4; return math.cos(t), math.sin(t)
def meet(p, d1, q, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]; t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den; return p[0] + t * d1[0], p[1] + t * d1[1]
paths = {}
for l in ORDER:
    s = SEQ[l]; pts = []
    for i, k in enumerate(s):
        a = off.get((l, frozenset((k, s[i - 1]))), (0, 0)) if i else None; b = off.get((l, frozenset((k, s[i + 1]))), (0, 0)) if i + 1 < len(s) else None
        pin = (P[k][0] + a[0], P[k][1] + a[1]) if a else None; pout = (P[k][0] + b[0], P[k][1] + b[1]) if b else None
        turn = bool(a and b) and math.dist(unit(s[i - 1], k), unit(k, s[i + 1])) > .02
        if turn and k not in D.HUBS: pin = pout = meet(pin, unit(s[i - 1], k), pout, unit(k, s[i + 1]))
        pts.append((k, pin or pout, pout or pin, turn))
    paths[l] = pts
ST = {}
for k, p in P.items():
    nm, en = N[k]; s = dict(name=D.WRAP.get(k, nm), en=D.EN_WRAP.get(k, en)); at = [q for l in LN[k] for kk, a, b, _ in paths[l] if kk == k for q in (a, b)]
    x, y = P[k]; nd = getattr(D, 'NODE', {})
    if len(LN[k]) > 1:
        if k in D.HUBS:
            s.update(kind='hub', r=D.HUBS[k])
            if k in nd: x, y = x + nd[k][0], y + nd[k][1]
        else:
            s['kind'] = 'interchange'; a, b = max(((a, b) for a in at for b in at), key=lambda z: math.dist(*z)); sp = math.dist(a, b)
            if k in nd:
                x, y = x + nd[k][0], y + nd[k][1]; s['angle'] = nd[k][3]
                if nd[k][2]: s['w'] = nd[k][2]
            elif sp > 3: x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; s.update(w=round(26.4 + sp, 1), angle=round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) % 180)
            elif k in D.ANGLES: s['angle'] = D.ANGLES[k]
    else: x, y = at[0]
    s.update(x=round(x, 1), y=round(y, 1))
    if k in D.PINS: s['pin'] = D.PINS[k]
    ST[k] = s
def items(l):
    out = []
    for k, a, b, turn in paths[l]:
        if math.dist(a, b) > .1: out.append([round(a[0], 1), round(a[1], 1), 0])
        it = dict(s=k); dx, dy = round(b[0] - ST[k]['x'], 1), round(b[1] - ST[k]['y'], 1)
        if abs(dx) > .06 or abs(dy) > .06: it.update(dx=dx, dy=dy)
        if turn: it['r'] = 0 if len(LN[k]) > 1 else 26
        out.append(it if len(it) > 1 else k)
    return out
import unicodedata
def bw(t, h): return sum(1 if unicodedata.east_asian_width(c) in 'WF' else {'J': .36, 'R': .68}.get(c, .42) for c in t) * h * .64 + h * (.5 if t[:2] == 'JR' else .28)      # 跟渲染器的算法一致
lines = []
for l in ORDER:
    L = dict(id=l, name=l if l in ('K', 'T') else D.BN[l], color=D.C[l], path=items(l), textColor='#ffffff')
    if l not in ('K', 'T'): L['style'] = 'suburban'; L['legendText'] = D.LT.get(l, D.BN[l])
    if l[0] == 'C': L.update(width=11, style='urban')
    if l == 'T': L['z'] = 5
    if l in ('K', 'T'): L['legend'] = {'K': '地铁乌丸线', 'T': '地铁东西线'}[l]
    if l in D.BREAK: L['legendBreak'] = True
    if l in D.HIDE: L['hideInLegend'] = True
    if l in getattr(D, 'BADGES', {}):
        L['badges'] = []
        for b in D.BADGES[l]:
            k, cx, cy = b[:3]; h = b[3] if len(b) > 3 else (46 if l in ('K', 'T') else 30); w = 24.5 if l in ('K', 'T') else bw(L['name'], h)
            L['badges'].append(dict(x=round(ST[k]['x'] + cx - w / 2, 1), y=round(ST[k]['y'] + cy - h / 2, 1), h=h))
    elif l not in ('K', 'T'): L['badges'] = [dict(at='start', h=30), dict(at='end', h=30)]
    lines.append(L)
def band(line, hw):
    p = [XY(q) for q in line]; A, B = [], []
    for i, c in enumerate(p):
        q = p[max(i - 1, 0):i + 2]; us = [((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)) for a, b in zip(q, q[1:])]
        n = [(-u[1], u[0]) for u in us]; b = (sum(v[0] for v in n), sum(v[1] for v in n)); L = math.hypot(*b); b = (b[0] / L, b[1] / L); m = hw / (b[0] * n[0][0] + b[1] * n[0][1])
        A.append([round(c[0] + b[0] * m, 1), round(c[1] + b[1] * m, 1)]); B.append([round(c[0] - b[0] * m, 1), round(c[1] - b[1] * m, 1)])
    return A + B[::-1]
terrain = [dict(type='water', polygons=[band(r, w)], r=26) for r, w in ((D.TAKANO, 12), (D.KAMO, 16), (D.UJI, 20), (D.KATSURA, 20), (D.SETA, 20))] + [dict(type='water', polygons=[[list(XY(p)) for p in D.LAKE]], r=50)]
for t, x, y, v, z in getattr(D, 'WATER_NAMES', []):
    x, y = XY((x, y)); terrain.append(dict(type='water', rect=[0, 0, 0, 0], label=dict(text=t, x=x, y=y, size=z, spacing=z * .6, **({'vertical': True} if v else {}))))
fu = D.furniture(W, Ht, XY) if hasattr(D, 'furniture') else {}
tr = [dict(type='walk', **{'from': a, 'to': b}, via=[], icon=False) for a, b in D.LINKS]
json.dump(dict(meta=dict(name='京都轨道交通线路图', width=W, height=Ht), theme=THEME, terrain=terrain, lines=lines, transfers=tr, stations=ST, furniture=fu), open(HERE + '../kyoto.json', 'w'), ensure_ascii=False, indent=1)
print(len(ST), '站', W, 'x', Ht, '线宽占比 %.2f%%' % (1540 / W))
