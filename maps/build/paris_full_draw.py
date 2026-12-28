"""照 paris_full_design.py 的坐标连线，写出 maps/paris-full.json。这里不做布局决定：只管连线、按写好的让位量错开并排的线、放站点符号。"""
import json, math, sys, collections
import paris_full_design as D, paris_full_names as NM
K = D.K; Q = math.sqrt(.5); T = D.T; F = D.F
PM = json.load(open(D.RP + 'maps/paris.json')); PB = json.load(open(D.RP + 'maps/build/paris_base.json'))
def unit(a, b):
    L = math.dist(a, b); return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
def normal(u):                      # 让位的正方向，和线往哪头画无关
    a = round(math.atan2(u[1], u[0]) / (math.pi / 4)) % 4; return [(0, 1), (Q, -Q), (1, 0), (Q, Q)][a]
# ── 1. 每条线整理成 [(站名或None, 点, 这一点之后的让位)]，没定坐标的站按里程等分
P = {k: F[k] for k in F}; path = {}; warn = []
def walk(l, q):
    vs = []                          # [key, pt|None, off_after]
    cur = 0.
    for x in q:
        if isinstance(x, (int, float)): cur = float(x); vs[-1][2] = cur if len(vs) else 0
        elif isinstance(x, tuple) and len(x) == 3: vs.append([x[0], x[1:], cur])
        elif isinstance(x, tuple): vs.append([None, x, cur])
        else: vs.append([x, P.get(x), cur])
    # vs[i][2] 是 i→i+1 的让位
    fx = [i for i, v in enumerate(vs) if v[0] and v[1]]
    out = []
    i = 0
    while i < len(vs):
        if vs[i][1] is not None: out.append(vs[i]); i += 1; continue
        j = i
        a = max(k for k in range(i) if vs[k][1] is not None)
        # 上一个定了坐标的站 → 下一个定了坐标的站，中间的折点当成折线
        sa = max(k for k in range(i) if vs[k][1] is not None and vs[k][0] or k == 0)
        sb = min((k for k in range(i, len(vs)) if vs[k][1] is not None and vs[k][0]), default=len(vs) - 1)
        seg = vs[sa:sb + 1]; ch = [v for v in seg if v[1] is not None]; cum = [0]
        for u, v in zip(ch, ch[1:]): cum.append(cum[-1] + math.dist(u[1], v[1]))
        st = [v for v in seg if v[1] is None]; n = len(st); at = [(c, v) for c, v in zip(cum, ch)]
        for m, v in enumerate(st):
            s = cum[-1] * (m + 1) / (n + 1); t = max(k for k in range(len(cum) - 1) if cum[k] <= s + 1e-6)
            r = (s - cum[t]) / (cum[t + 1] - cum[t]); p = tuple(ch[t][1][z] + (ch[t + 1][1][z] - ch[t][1][z]) * r for z in (0, 1))
            v[1] = p; P[v[0]] = p; at.append((s, v)); v[2] = ch[t][2]
        at.sort(key=lambda z: z[0]); 
        while out and out[-1] is not vs[sa]: out.pop()
        out += [v for _, v in at[1:]]; i = sb + 1
    return [tuple(v) for v in out]
for l in D.ORDER: path[l] = [walk(l, q) for q in D.SEQ[l]]
used = {v[0] for ps in path.values() for q in ps for v in q if v[0]}; P = {k: P[k] for k in used}
LN = collections.OrderedDict()
for l in D.ORDER:
    for q in path[l]:
        for k, _, _ in q:
            if k and l not in LN.setdefault(k, []): LN[k].append(l)
allp = [v[1] for ps in path.values() for q in ps for v in q]
ML, MT, MR, MB = D.MARGIN; X0 = min(p[0] for p in allp) * K - ML; Y0 = min(p[1] for p in allp) * K - MT
W_ = int(max(p[0] for p in allp) * K - X0 + MR); H_ = int(max(p[1] for p in allp) * K - Y0 + MB)
XY = lambda p: (p[0] * K - X0, p[1] * K - Y0)
# ── 2. 让位后的折线
def meet(p, d1, q, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]; t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den; return (p[0] + t * d1[0], p[1] + t * d1[1])
geo = {}
for l, ps in path.items():
    geo[l] = []
    for q in ps:
        pts = [XY(v[1]) for v in q]; us = []; os_ = []
        for i in range(len(q) - 1):
            dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            if min(abs(dx), abs(dy), abs(abs(dx) - abs(dy))) > 13: warn.append(f'不是横竖斜 {l} {q[i][0] or q[i][1]} → {q[i+1][0] or q[i+1][1]} {dx/K:.1f},{dy/K:.1f}')
            a = round(math.atan2(dy, dx) / (math.pi / 4)) * math.pi / 4; u = (math.cos(a), math.sin(a)); n = normal(u); us.append(u); os_.append((n[0] * q[i][2], n[1] * q[i][2]))
        # 同一走向、同一让位的连续几段当成一条直线：只差一点的斜率，误差收进枢纽里
        base = [None] * len(us); i = 0
        while i < len(us):
            j = i
            while j + 1 < len(us) and math.dist(us[j + 1], us[i]) < .02 and q[j + 1][0] not in D.HUBS: j += 1      # 到枢纽就断开：两边各自对准自己的定点，错开的一点藏在圆里
            A, B = pts[i], pts[j + 1]; ha, hb = q[i][0] in D.HUBS and q[i][0] not in D.HARD, q[j + 1][0] in D.HUBS and q[j + 1][0] not in D.HARD
            c = B if ha and not hb else A if hb and not ha else ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
            for t in range(i, j + 1): base[t] = c
            i = j + 1
        def on(i, p):
            c, u = base[i], us[i]; t = (p[0] - c[0]) * u[0] + (p[1] - c[1]) * u[1]; z = (c[0] + u[0] * t, c[1] + u[1] * t)
            if math.dist(z, p) > 5 and not any(abs(math.dist(p, w)) < .1 and v[0] in D.HUBS for w, v in zip(pts, q)): warn.append(f'偏离定点 {l} {[v[0] or v[1] for w, v in zip(pts, q) if math.dist(p, w) < .1]} {math.dist(z, p):.1f}')
            return (z[0] + os_[i][0], z[1] + os_[i][1])
        g = []
        for i, v in enumerate(q):
            p = pts[i]; a = os_[i - 1] if i else None; b = os_[i] if i < len(us) else None
            pin = on(i - 1, p) if a else None; pout = on(i, p) if b else None; turn = bool(a and b) and abs(us[i - 1][0] * us[i][1] - us[i - 1][1] * us[i][0]) > .02
            if a and b and us[i - 1][0] * us[i][0] + us[i - 1][1] * us[i][1] < -.9: warn.append(f'掉头 {l} {v[0] or v[1]}')
            if turn and v[0] not in D.HUBS: pin = pout = meet(pin, us[i - 1], pout, us[i])
            if a and b and not turn and math.dist(pin, pout) > 1 and len(LN.get(v[0], [])) < 2: warn.append(f'直线上错位 {l} {v[0] or v[1]} {q[i-1][2]}→{v[2]}')
            g.append((v[0], pin or pout, pout or pin, turn))
        geo[l].append(g)
# ── 3. 站点
S = collections.OrderedDict()
for k in LN:
    c = XY(P[k]); at = [z for l in LN[k] for g in geo[l] for kk, a, b, _ in g if kk == k for z in (a, b)]
    if k in NM.NEW: nm, en = NM.NEW[k]
    else: b = PB['stations'][k]; nm, en = b['name'], b.get('en', k)
    if k in NM.DUAL: nm, en = NM.DUAL[k]
    s = dict(name=nm, en=en); x, y = c
    if len(LN[k]) > 1:
        xs = [z[0] for z in at]; ys = [z[1] for z in at]
        a, b = max(((a, b) for a in at for b in at), key=lambda z: math.dist(*z)); sp = math.dist(a, b)
        if k in D.HUBS:
            h = D.HUBS[k]; r = h.get('r') or max(20.5, sp / 2 + 11); s.update(kind='hub', r=round(r, 1)); x, y = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
            x += h.get('dx', 0); y += h.get('dy', 0)
            if k in D.CAP: s.pop('r'); s.update(kind='interchange', w=D.CAP[k][0], angle=D.CAP[k][1]); x, y = c[0] + h.get('dx', 0), c[1] + h.get('dy', 0)
        else:
            s['kind'] = 'interchange'
            if sp > 3: x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; s.update(w=round(26.4 + sp, 1), angle=round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) / 45) * 45 % 180)
            if k in D.NODE:
                dx, dy, w, ang = D.NODE[k]; x += dx; y += dy; s['angle'] = ang
                if w: s['w'] = w
    else:
        x, y = at[0]; gs = geo[LN[k][0]]          # 只有线真的到头才画终点大圈；后面还有线（断头）的是普通站
        s['kind'] = 'terminal' if LN[k][0] != 'Fun' and any(k in (g[0][0], g[-1][0]) for g in gs) and not any(k == v[0] for g in gs for v in g[1:-1]) else 'stop'
    if len(LN[k]) == 1 and k in {z for t in D.LINKS for z in t[:2]}: s.update(kind='interchange', w=17.7, angle=0)      # 站内通道的端头画成小圆环
    s.pop('ln', None); s.update(x=round(x, 1), y=round(y, 1))
    if k in D.ICON: s['icons'] = D.ICON[k]
    if k in D.PINS: s['pin'] = D.PINS[k]
    if k in D.WRAP: s['name'] = D.WRAP[k]
    if k in D.EN_WRAP: s['en'] = D.EN_WRAP[k]
    if k in D.ICONS: s['iconAt'] = D.ICONS[k]
    S[k] = s
def items(l, g):
    out = []; r0 = 26 if D.kind(l) in 'rsm' else 20
    for k, a, b, turn in g:
        if k is None:
            if math.dist(a, b) > .1: out.append([round(a[0], 1), round(a[1], 1), 0])
            out.append([round(b[0], 1), round(b[1], 1), r0]); continue
        if math.dist(a, b) > .1: out.append([round(a[0], 1), round(a[1], 1), 0])
        it = dict(s=k); dx, dy = round(b[0] - S[k]['x'], 1), round(b[1] - S[k]['y'], 1)
        if abs(dx) > .06 or abs(dy) > .06: it.update(dx=dx, dy=dy)
        if turn: it['r'] = 0 if len(LN[k]) > 1 and k not in D.ROUND else r0
        out.append(it if len(it) > 1 else k)
    return out
def seg_d(p, a, b):
    L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2; t = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L2)) if L2 else 0
    return math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
lines = []; arrows = []
for l in D.ORDER:
    kd = D.kind(l); L = dict(id=l, name=l, color=D.COLOR[l], width=D.W[kd], path=items(l, geo[l][0]), textColor=D.TEXT.get(l, '#ffffff'), badges=[])
    if kd in 'rs': L['style'] = 'suburban'
    if l == '18': L['style'] = 'planned'; L['legendNote'] = '2027 年开通'
    L['legend'] = {'m': '地铁', 'r': 'RER', 's': '市郊铁路', 't': '电车'}[kd]
    if l in D.Z: L['z'] = D.Z[l]
    if l in ('Orlyval', 'C1', 'Fun'): L['legendText'] = {'Orlyval': '奥利机场内线 Orlyval', 'C1': 'C1 空中缆车', 'Fun': '蒙马特缆车'}[l]
    for z in D.BADGE.get(l, []):
        if isinstance(z, str): L['badges'].append(dict(at='start' if z == 's' else 'end', auto=False)); continue
        w = 24.5 if len(l) == 1 else 49 + max(0, len(l) - 2) * 13.8; L['badges'].append(dict(at='start', auto=False, x=round(S[z[0]]['x'] + z[1] - w / 2, 1), y=round(S[z[0]]['y'] + z[2] - 23, 1)))
    if len(geo[l]) > 1: L['branches'] = [dict(path=items(l, g), badges=[]) for g in geo[l][1:]]
    lines.append(L)
    for g in geo[l]:                       # 断在站外的线头：画箭头
        for e, nx in ((g[0], g[1]), (g[-1], g[-2])):
            joined = any(seg_d(e[1], y1[1], z[1]) < 26 for g2 in geo[l] if g2 is not g for y1, z in zip(g2, g2[1:]))
            if e[0] is None and not joined: u = unit(nx[1], e[1]); arrows.append(dict(x=round(e[1][0], 1), y=round(e[1][1], 1), dx=round(u[0], 4), dy=round(u[1], 4), w=D.W[kd], color=D.COLOR[l]))
for a in arrows:                           # 并排两条一起断头：箭头收窄到各自那半格，互不遮挡
    if any(b is not a and math.dist((a['x'], a['y']), (b['x'], b['y'])) < 26 and a['dx'] * b['dx'] + a['dy'] * b['dy'] > .9 for b in arrows): a['hw'] = a['w'] / 2 + 1.6
fu = {}
notes = []; DIR = dict(E=(1, 0), W=(-1, 0), N=(0, -1), S=(0, 1), NE=(Q, -Q), NW=(-Q, -Q), SE=(Q, Q), SW=(-Q, Q)); LL = {L['id']: L for L in lines}
def note(x, y, an, t, up=False):                # 去向：中文下面带一行法文小字，和站名同一格式
    fr = D.DEST_FR[t]; y -= 9 if up else 0
    notes.append(dict(x=round(x + (9 if an == 'end' and t.endswith('）') else 0), 1), y=round(y, 1), size=20, anchor=an, text=t, color='#231815'))
    notes.append(dict(x=round(x, 1), y=round(y + 10.5, 1), size=8.3, anchor=an, text=fr.upper(), color='#231815', font='Arial,Helvetica,sans-serif'))
for ls, p, dr, t in D.CUT:
    ids = [ls] if ls[0] in 'T1' or ls == 'C1' else list(ls); x, y = XY(p); u = DIR[dr]; ws = [24.5 if len(i) == 1 else 49 + max(0, len(i) - 2) * 13.8 for i in ids]; tot = sum(ws) + 6 * (len(ws) - 1)
    g = 26 + (tot / 2 * abs(u[0]) + 23 * abs(u[1])) + 4; cx, cy = x + u[0] * g, y + u[1] * g; px = cx - tot / 2
    if (ls, dr) in D.CUT_SHIFT: cx += D.CUT_SHIFT[ls, dr][0]; cy += D.CUT_SHIFT[ls, dr][1]; px = cx - tot / 2
    for i, w in zip(ids, ws): LL[i]['badges'].append(dict(at='start', auto=False, x=round(px, 1), y=round(cy - 23, 1))); px += w + 6
    side = D.CUT_TEXT.get((ls, dr)) or {'E': 'up', 'W': 'up', 'N': 'top', 'S': 'bot', 'NE': 'r', 'SE': 'r', 'NW': 'l', 'SW': 'l'}[dr]
    if side == 'top': note(cx, cy - 32, 'middle', t, True)
    elif side == 'bot' and '|' in t:
        for n_, tt in enumerate(t.split('|')): note(cx, cy + 43 + 36 * n_, 'middle', tt)
    elif side == 'bot': note(cx, cy + 43, 'middle', t)
    elif side == 'r': note(cx + tot / 2 + 8, cy + 7, 'start', t)
    elif side == 'l': note(cx - tot / 2 - 8, cy + 7, 'end', t)
    elif side in ('topS', 'botS'): note(cx - tot / 2, cy - 32 if side == 'topS' else cy + 43, 'start', t, side == 'topS')
    elif side in ('topE', 'botE'): note(cx + tot / 2, cy - 32 if side == 'topE' else cy + 43, 'end', t, side == 'topE')
    elif '|' in t:                                    # 两条线各去各的：一上一下分开写
        for yy, tt in zip((cy - 32, cy + 43), t.split('|')): note(cx + tot / 2 if dr == 'E' else cx - tot / 2, yy, 'end' if dr == 'E' else 'start', tt, yy < cy)
    elif side in ('up', 'dn'):
        yy = cy - 32 if side == 'up' else cy + 43
        note(cx + tot / 2 if dr == 'E' else cx - tot / 2, yy, 'end' if dr == 'E' else 'start', t, yy < cy)
fu['notes'] = notes
def band(line, hw):
    p = [XY(q) for q in line]; A, B = [], []
    for i, c in enumerate(p):
        us = [unit(r, q) for r, q in zip(p[max(i - 1, 0):], p[max(i - 1, 0) + 1:i + 2])]; n = [(-u[1], u[0]) for u in us]; b = (sum(v[0] for v in n), sum(v[1] for v in n)); L = math.hypot(*b); b = (b[0] / L, b[1] / L); m = hw / (b[0] * n[0][0] + b[1] * n[0][1])
        A.append([round(c[0] + b[0] * m, 1), round(c[1] + b[1] * m, 1)]); B.append([round(c[0] - b[0] * m, 1), round(c[1] - b[1] * m, 1)])
    return A + B[::-1]
terrain = [dict(type='water', polygons=[band(ln, hw)], r=30) for ln, hw in D.RIVERS]
for q in D.ISLES: terrain.append(dict(type='island', fill='#f3f9fd', points=[[round(z, 1) for z in XY(p)] for p in q]))
for t, x, y, v in D.WATER_NAMES: x, y = XY((x, y)); terrain.append(dict(type='water', rect=[0, 0, 0, 0], label=dict(text=t, x=x, y=y, **(dict(size=22, spacing=22, color='#4f8dc0') if t == '马恩河' else dict(size=34, spacing=30)), **({'vertical': True} if v else {}))))
for t, pts, x, y, v in D.WOODS:                        # 森林按图上的空处手工描边
    z = 40; tot = len(t) * z + (len(t) - 1) * 24
    terrain.append(dict(type='green', fill='#d3ecd8', r=22, points=[list(p) for p in pts], label=dict(text=t, x=x, y=y - tot / 2 if v else y, size=z, spacing=24, color='#5fae7c', **({'vertical': True} if v else {}))))
def mid(l, a, b):
    for g in geo[l]:
        ks = [v[0] for v in g]
        if a in ks and b in ks:
            i, j = ks.index(a), ks.index(b); p, z = (g[j - 1][2], g[j][1]) if i < j else (g[j + 1][1], g[j][2]); u = unit(p, z)      # 取靠近终点那一段
            return dict(x=round((p[0] + z[0]) / 2, 1), y=round((p[1] + z[1]) / 2, 1), dx=round(u[0], 4), dy=round(u[1], 4))
oneway = [mid(*t) for t in D.ONEWAY]
_c = XY((3400, 560)); mapicons = [dict(kind='airport', x=round(_c[0] - 132, 1), y=round(_c[1] - 66, 1))]
def dogleg(a, b, how):                 # 步行换乘的折点
    if not how: return []
    if isinstance(how, list): return how
    a, b = (S[a]['x'], S[a]['y']), (S[b]['x'], S[b]['y']); dx, dy = b[0] - a[0], b[1] - a[1]; m = min(abs(dx), abs(dy)); sx, sy = math.copysign(m, dx), math.copysign(m, dy)
    if how[0] == 'sds':
        n = how[1]; p = (a[0] + math.copysign(n, dx), a[1]) if abs(dx) > abs(dy) else (a[0], a[1] + math.copysign(n, dy)); return [[round(z, 1) for z in q] for q in (p, (p[0] + sx, p[1] + sy))]
    q = {'ds': (a[0] + sx, a[1] + sy), 'sd': (b[0] - sx, b[1] - sy), 'hv': (b[0], a[1])}[how]; return [[round(z, 1) for z in q]]
transfers = [dict([('from', a), ('to', b), ('joint', True), ('width', 9), ('via', [[round(z, 1) for z in XY(p)] for p in v])]) for a, b, v in D.LINKS] + [dict([('from', a), ('to', b), ('dots', True), ('dotR', 2.5), ('dotGap', 10), ('via', dogleg(a, b, v))] + ([('over', True)] if b == 'Stade de France–Saint-Denis' else [])) for a, b, v in D.WALKS]
D.furniture(fu, XY, W_, H_) if hasattr(D, 'furniture') else None
th = {**PB['theme'], 'stop': {**PB['theme'].get('stop', {}), 'outlined': True}, 'joinBranches': True}
json.dump(dict(meta=dict(name='巴黎轨道交通全图', width=W_, height=H_), theme=th, terrain=terrain, lines=lines, stations=S, arrows=arrows, oneway=oneway, mapIcons=mapicons, transfers=transfers, furniture=fu), open(D.RP + 'maps/paris-full.json', 'w'), ensure_ascii=False, indent=1)
print(len(S), '站', len(lines), '条线', W_, 'x', H_, '线宽占比 %.2f%%' % (1540 / W_)); print('\n'.join('  ' + w for w in warn))
