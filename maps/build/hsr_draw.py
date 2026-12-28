"""照 hsr_design.py 连线，写出 maps/hsr.json（由 hsr.py 调用）。"""
import json, math, os
import hsr_check as lay, hsr_design as D
from hsr_names import EN

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'hsr.json')
P, bad, lines = lay.layout(); assert not bad, bad
E = lay.edges(lines)
L0, T0, R0, B0 = D.MARGIN
x0 = min(p[0] for p in P.values()) - L0; y0 = min(p[1] for p in P.values()) - T0
W = int(max(p[0] for p in P.values()) - x0 + R0); Ht = int(max(p[1] for p in P.values()) - y0 + B0)
XY = lambda p: (p[0] - x0, p[1] - y0)
P = {k: XY(p) for k, p in P.items()}

off = {}
for chain, sd in D.PAIRS:
    c = chain.split()
    for l, o in sd.items():
        for s in lines[l]:
            s = s.split()
            for a, b in zip(s, s[1:]):
                if a in c and b in c: off[(l, frozenset((a, b)))] = o

def unit(a, b):
    t = round(math.atan2(P[b][1] - P[a][1], P[b][0] - P[a][0]) / (math.pi / 4)) * math.pi / 4
    return (math.cos(t), math.sin(t))
def meet(p, d1, q, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]
    t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den
    return (p[0] + t * d1[0], p[1] + t * d1[1])

LN, DEG = {}, {}
for l, ls in lines.items():
    for s in ls:
        for k in s.split():
            if k[0] != '_' and l not in LN.setdefault(k, []): LN[k].append(l)
for e in E:
    for k in e: DEG[k] = DEG.get(k, 0) + 1
def kind(k):
    n = len(LN[k])
    if n == 1: return 'interchange' if DEG[k] > 2 else 'terminal' if DEG[k] == 1 else 'stop'
    if DEG[k] == 2 and all(l in D.R for l in LN[k]): return 'stop'      # 两条区域线首尾相接，不算换乘
    if k in D.NOHUB: return 'interchange'
    # 枢纽口径：通道各算一条，区域线每两个方向算一条（贯通的灰线只算一条），合计三条及以上才用大圆
    ends, m = [], 0                                     # 区域线：穿过的算一条；两条在此终止又大致对着的，当作一条贯通线
    for l in LN[k]:
        if l not in D.R: continue
        s = lines[l][0].split(); i = s.index(k); m += 1
        if i in (0, len(s) - 1): b = s[1] if i == 0 else s[-2]; ends.append(math.atan2(P[b][1] - P[k][1], P[b][0] - P[k][0]))
    while ends:
        a = ends.pop(); o = [b for b in ends if abs(math.remainder(a - b, 2 * math.pi)) > 2.2]
        if o: ends.remove(max(o, key=lambda b: abs(math.remainder(a - b, 2 * math.pi)))); m -= 1
    n = sum(l in D.M for l in LN[k]) + m
    return 'hub' if n > 2 or k in D.HUBS else 'interchange'
K = {k: kind(k) for k in LN}

paths = {l: [] for l in lines}
for l, ls in lines.items():
    for s in ls:
        s = s.split(); pts = []
        for i, k in enumerate(s):
            a = off.get((l, frozenset((k, s[i - 1]))), (0, 0)) if i else None
            b = off.get((l, frozenset((k, s[i + 1]))), (0, 0)) if i + 1 < len(s) else None
            pin = (P[k][0] + a[0], P[k][1] + a[1]) if a else None
            pout = (P[k][0] + b[0], P[k][1] + b[1]) if b else None
            turn = bool(a and b) and math.dist(unit(s[i - 1], k), unit(k, s[i + 1])) > .02
            if turn and K.get(k) != 'hub': pin = pout = meet(pin, unit(s[i - 1], k), pout, unit(k, s[i + 1]))
            pts.append((k, pin or pout, pout or pin, turn))
        paths[l].append(pts)

S = {}
for k in LN:
    x, y = P[k]; s = dict(name=k, en=EN[k], kind=K[k])
    at = [q for l in LN[k] for p in paths[l] for kk, a, b, _ in p if kk == k for q in (a, b)]
    if K[k] == 'hub': s['r'] = D.HUB_R.get(k, 20.5)
    elif K[k] == 'interchange':
        a, b = max(((a, b) for a in at for b in at), key=lambda z: math.dist(*z)); sp = math.dist(a, b)
        if k in D.NODE:
            dx, dy, w, an = D.NODE[k]; x += dx; y += dy; s['angle'] = an
            if w: s['w'] = w
        elif sp > 3:
            x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            s.update(w=round(26.4 + sp, 1), angle=round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) % 180)
        elif k in D.ANGLES: s['angle'] = D.ANGLES[k]
    else: x, y = at[0]
    s.update(x=round(x, 1), y=round(y, 1))
    if k in D.PINS: s['pin'] = D.PINS[k]
    if k in D.WRAP: s['name'] = D.WRAP[k]
    if k in D.EN_WRAP: s['en'] = D.EN_WRAP[k]
    S[k] = s

def items(pts):
    out = []
    for k, a, b, turn in pts:
        if k[0] == '_': out.append([round(a[0], 1), round(a[1], 1), 26]); continue
        if math.dist(a, b) > .1: out.append([round(a[0], 1), round(a[1], 1), 0])
        it = dict(s=k); dx, dy = round(b[0] - S[k]['x'], 1), round(b[1] - S[k]['y'], 1)
        if abs(dx) > .06 or abs(dy) > .06: it.update(dx=dx, dy=dy)
        if turn: it['r'] = 26 if K[k] == 'stop' else 0
        out.append(it if len(it) > 1 else k)
    return out

out = []
reg = [items(p) for l in D.R if l != '广惠' for p in paths[l]]
out.append(dict(id='区域', name='区域', color=D.REGION, style='suburban', path=reg[0], branches=[dict(path=b,badges=[]) for b in reg[1:]], badges=[], hideInLegend=True))
for l in D.M:
    ps = [items(p) for p in paths[l]]; bs = []
    for q in D.BADGES.get(l, []):      # (甲, 乙, 比例, 文字)：压在甲乙之间的线上；乙为数字对时是相对甲的偏移
        a, b = q[0], q[1]
        if isinstance(b, tuple): x, y = P[a][0] + b[0], P[a][1] + b[1]; txt = q[2] if len(q) > 2 else l; halo = False
        else:
            pp = [(u, v) for p in paths[l] for u, v in zip(p, p[1:]) if {u[0], v[0]} == {a, b}]; assert pp, (l, a, b)
            u, v = pp[0]; u, v = (u[2], v[1]) if u[0] == a else (v[1], u[2]); f = q[2] if len(q) > 2 else .5
            x, y = u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f; txt = q[3] if len(q) > 3 else l; halo = True
            if len(q) > 4: x += q[4][0]; y += q[4][1]
        bs.append(dict(x=round(x, 1), y=round(y, 1), center=True, h=32, text=txt, halo=halo))
    out.append(dict(id=l, name={'京哈港澳': '京哈～京港澳'}.get(l, l), color=D.C[l], textColor='#ffffff', path=ps[0], branches=[dict(path=b,badges=[]) for b in ps[1:]], badges=bs, legend=''))
out.append(dict(id='区域2', name='区域2', color=D.REGION, style='suburban', z=99, path=items(paths['广惠'][0]), badges=[], hideInLegend=True))      # 末段贴着京港台进惠州，画在上层才看得出进站
theme = json.load(open(os.path.join(HERE, 'paris_base.json')))['theme']
json.dump(dict(meta=dict(name='中国高速铁路线路图', width=W, height=Ht), theme=theme, terrain=D.terrain(XY), lines=out, stations=S, furniture=D.furniture(XY, W, Ht)),
          open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(S), '城市', W, 'x', Ht, '枢纽', sum(v == 'hub' for v in K.values()), '换乘', sum(v == 'interchange' for v in K.values()))
