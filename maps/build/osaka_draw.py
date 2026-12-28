"""照 osaka_design.py 的坐标连线，写出 maps/osaka.json（由 osaka.py 调用）。"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'osaka.json')
import osaka_design as D
from osaka_names import NAMES
G = json.load(open(os.path.join(HERE, '..', '..', 'reference', 'osaka', 'osm_stops_xy.json')))
PB = json.load(open(os.path.join(HERE, 'paris_base.json')))
ORDER = ['M', 'T', 'Y', 'C', 'S', 'K', 'N', 'I', 'P', 'Q', 'KH']
SEQ = {k: [NAMES[s[0]][0] for s in v] for k, v in G.items()}
EN = {v[0]: v[1] for v in NAMES.values()}; LN = {}
for l in ORDER:
    for k in SEQ[l]: LN.setdefault(k, []).append(l)
miss = [k for k in list(D.FIX) + list(D.PINS) + list(D.WRAP) if k not in LN]; assert not miss, miss
P = {}
for l in ORDER:
    s = SEQ[l]; last = None; assert s[0] in D.FIX and s[-1] in D.FIX, (l, s[0], s[-1])
    for i, k in enumerate(s):
        if k not in D.FIX: continue
        P[k] = D.FIX[k]
        if last is not None:
            a, b = P[s[last]], P[k]; dx, dy = b[0] - a[0], b[1] - a[1]
            if min(abs(dx), abs(dy), abs(abs(dx) - abs(dy))) > .3: print('  不是横竖斜', l, s[last], '→', k, round(dx, 1), round(dy, 1))
            for j in range(last + 1, i): P[s[j]] = (a[0] + dx * (j - last) / (i - last), a[1] + dy * (j - last) / (i - last))
        last = i
LEFT, TOP, RIGHT, BOT = D.MARGIN
x0 = min(p[0] for p in P.values()) - LEFT; y0 = min(p[1] for p in P.values()) - TOP
W = int(max(p[0] for p in P.values()) - x0 + RIGHT); Ht = int(max(p[1] for p in P.values()) - y0 + BOT)
XY = lambda p: (p[0] - x0, p[1] - y0); P = {k: XY(p) for k, p in P.items()}
off = {}
for (a, b), sd in D.PAIRS:
    for l, o in sd.items():
        s = SEQ[l]; i, j = s.index(a), s.index(b)
        for t in range(min(i, j), max(i, j)): off[(l, frozenset(s[t:t + 2]))] = o


def unit(a, b):
    t = round(math.atan2(P[b][1] - P[a][1], P[b][0] - P[a][0]) / (math.pi / 4)) * math.pi / 4; return (math.cos(t), math.sin(t))


def meet(p, d1, q, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]; t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den; return (p[0] + t * d1[0], p[1] + t * d1[1])


paths = {}
for l in ORDER:
    s = SEQ[l]; pts = []
    for i, k in enumerate(s):
        a = off.get((l, frozenset((k, s[i - 1]))), (0, 0)) if i else None
        b = off.get((l, frozenset((k, s[i + 1]))), (0, 0)) if i + 1 < len(s) else None
        pin = (P[k][0] + a[0], P[k][1] + a[1]) if a else None; pout = (P[k][0] + b[0], P[k][1] + b[1]) if b else None
        turn = bool(a and b) and math.dist(unit(s[i - 1], k), unit(k, s[i + 1])) > .02
        if turn and k not in D.HUBS: pin = pout = meet(pin, unit(s[i - 1], k), pout, unit(k, s[i + 1]))
        pts.append((k, pin or pout, pout or pin, turn))
    paths[l] = pts
S = {}
for k, p in P.items():
    s = dict(name=D.WRAP.get(k, k), en=D.EN_WRAP.get(k, EN[k]))
    at = [q for l in LN[k] for kk, a, b, _ in paths[l] if kk == k for q in (a, b)]; x, y = P[k]
    if k in D.HUBS:
        s.update(kind='hub', r=D.HUB_R[k]); x, y = P[k][0] + D.NODE[k][0], P[k][1] + D.NODE[k][1]
    elif len(LN[k]) > 1 and k not in D.PLAIN:
        s['kind'] = 'interchange'; a, b = max(((a, b) for a in at for b in at), key=lambda z: math.dist(*z)); sp = math.dist(a, b)
        if sp > 3: x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; s.update(w=round(26.4 + sp, 1), angle=round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) % 180)
        else: s['angle'] = D.ANGLES.get(k, 0)
    else:
        x, y = at[0]
        if k in D.PLAIN: s['kind'] = 'stop'
    s.update(x=round(x, 1), y=round(y, 1))
    ic = (['airport'] if k in D.AIR else []) + (['rail'] if k in D.RAIL else [])
    if ic: s['icons'] = ic
    if k in D.ICONS: s['iconAt'] = D.ICONS[k]
    if k in D.PINS: s['pin'] = D.PINS[k]
    S[k] = s


def items(pts):
    out = []
    for k, a, b, turn in pts:
        if math.dist(a, b) > .1: out.append([round(a[0], 1), round(a[1], 1), 0])
        it = dict(s=k); dx, dy = round(b[0] - S[k]['x'], 1), round(b[1] - S[k]['y'], 1)
        if abs(dx) > .06 or abs(dy) > .06: it.update(dx=dx, dy=dy)
        if turn: it['r'] = 0 if S[k].get('kind') else 26
        out.append(it if len(it) > 1 else k)
    return out


C = dict(M='#e5171f', T='#522886', Y='#0078be', C='#019a66', S='#e44d93', K='#814721', N='#a9cc51', I='#ee7b1a', P='#00a0de', Q='#e5171f', KH='#019a66')
LG = dict(M='御堂筋线', T='谷町线', Y='四桥线', C='中央线', S='千日前线', K='堺筋线', N='长堀鹤见绿地线', I='今里筋线', P='南港港城线')
lines = []
for l in ORDER:
    L = dict(id=l, name={'Q': 'M', 'KH': 'C'}.get(l, l), color=C[l], path=items(paths[l]), textColor='#ffffff')
    if l in LG: L['legend'] = LG[l]
    else: L.update(style='suburban', hideInLegend=True)
    if l in D.Z: L['z'] = D.Z[l]
    if l in D.BADGES:
        L['badges'] = []
        for b in D.BADGES[l]:
            b = dict(b)
            if 'of' in b: k = b.pop('of'); b.update(x=round(S[k]['x'] + b.pop('cx') - 12.25, 1), y=round(S[k]['y'] + b.pop('cy') - 23, 1))
            L['badges'].append(b)
    lines.append(L)


def band(line, hw):
    p = [XY(q) for q in line]; A, B = [], []
    for i, c in enumerate(p):
        us = [((q[0] - r[0]) / math.dist(q, r), (q[1] - r[1]) / math.dist(q, r)) for r, q in zip(p[max(i - 1, 0):], p[max(i - 1, 0) + 1:i + 2])]
        n = [(-u[1], u[0]) for u in us]; b = (sum(v[0] for v in n), sum(v[1] for v in n)); L = math.hypot(*b); b = (b[0] / L, b[1] / L); m = hw / (b[0] * n[0][0] + b[1] * n[0][1])
        A.append([round(c[0] + b[0] * m, 1), round(c[1] + b[1] * m, 1)]); B.append([round(c[0] - b[0] * m, 1), round(c[1] - b[1] * m, 1)])
    return A + B[::-1]


def poly(ps): return [[round(v, 1) for v in XY(p)] for p in ps]


terrain = []; sea = D.SEA or {}
if sea: terrain.append(dict(type='water', polygons=[poly(sea['sea'])], r=30))
terrain += [dict(type='area', points=poly(i), r=24, fill='#ffffff') for i in sea.get('islands', [])]
terrain += [dict(type='water', polygons=[band(ln, w / 2)], r=r) for ln, w, r in D.RIVERS]
def corner(v, u, w, r):
    """岸角倒圆：补一小块水，把尖角换成与两岸相切的圆弧。"""
    u, w = [(a / math.hypot(a, b), b / math.hypot(a, b)) for a, b in (u, w)]; half = math.acos(u[0] * w[0] + u[1] * w[1]) / 2
    t = r / math.tan(half); m = (u[0] + w[0], u[1] + w[1]); k = r / math.sin(half) / math.hypot(*m); c = (v[0] + m[0] * k, v[1] + m[1] * k)
    p, q = [(v[0] + d[0] * t, v[1] + d[1] * t) for d in (u, w)]; a0, a1 = [math.atan2(z[1] - c[1], z[0] - c[0]) for z in (p, q)]
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    b = [(v[0] - m[0] / math.hypot(*m), v[1] - m[1] / math.hypot(*m))]
    return b + [(c[0] + r * math.cos(a0 + da * i / 12), c[1] + r * math.sin(a0 + da * i / 12)) for i in range(13)]


terrain += [dict(type='water', polygons=[poly(corner(*c))], r=0) for c in D.CORNERS]
terrain += [dict(type='water', polygons=[poly(i)], r=30) for i in D.SWELL]
terrain += [dict(type='area', points=poly(i), r=8, fill='#ffffff') for i in sea.get('mid', [])]
for t, x, y, v, z, *sp in D.WATER_NAMES:
    x, y = XY((x, y)); terrain.append(dict(type='water', rect=[0, 0, 0, 0], label=dict(text=t, x=x, y=y, size=z, spacing=sp[0] if sp else z * .6, **({'vertical': True} if v else {}))))
for t, ps, lx, ly, z in D.PARKS:
    lx, ly = XY((lx, ly)); terrain.append(dict(type='green', fill='#d3ecd8', r=14, points=poly(ps), label=dict(text=t, x=lx, y=ly, size=z, spacing=2, color='#5fae7c')))
fu = {}
if hasattr(D, 'TITLE'):
    tx, ty, ts = D.TITLE; tx, ty = XY((tx, ty))
    fu['title'] = dict(text='大阪地铁线路图', x=tx, y=ty, size=ts, spacing=ts * .107, sub='Osaka Metro System Map', subSize=ts * .5, subY=ty + ts * .76, subSpacing=2)
    fu['notes'] = [dict(x=tx, y=ty + ts * .76 + 46 + 28 * i, size=17, anchor='middle', text=t) for i, t in enumerate(D.NOTES)]
    x, y, w, c, sc = D.LEGEND; x, y = XY((x, y))
    # 标志：外形是大阪市花樱花（五瓣，瓣尖有缺口），对应南京标志的市花梅花；里面的 M 是一条卷起来的带子，正面白、背面浅紫，
    # 意思和颜色取自 Osaka Metro 官方标志，形状是重新画的
    LOGO = '<g transform="translate(0 1) scale(.95)"><path d="M-21.16 -29.12C-20.00 -38.00 -14.50 -46.50 -5.50 -48.00L0.00 -41.50L5.50 -48.00C14.50 -46.50 20.00 -38.00 21.16 -29.12L21.16 -29.12C29.96 -30.76 39.74 -28.16 43.95 -20.06L39.47 -12.82L47.35 -9.60C48.70 -0.58 42.32 7.28 34.24 11.12L34.24 11.12C38.52 18.99 39.06 29.10 32.66 35.60L24.39 33.57L23.76 42.07C15.60 46.14 6.16 42.50 0.00 36.00L0.00 36.00C-6.16 42.50 -15.60 46.14 -23.76 42.07L-24.39 33.57L-32.66 35.60C-39.06 29.10 -38.52 18.99 -34.24 11.12L-34.24 11.12C-42.32 7.28 -48.70 -0.58 -47.35 -9.60L-39.47 -12.82L-43.95 -20.06C-39.74 -28.16 -29.96 -30.76 -21.16 -29.12Z" fill="#1d2088" stroke="#1d2088" stroke-width="3.5" stroke-linejoin="round"/></g><path d="M-24.70 22.00C-25.92 22.00 -27.04 16.42 -28.13 9.24L-16.73 9.24C-15.64 16.42 -14.52 22.00 -13.30 22.00Z" fill="#a9a7d6"/><path d="M-15.20 -22.00C-11.78 -22.00 -9.12 22.00 -5.70 22.00h11.40C2.28 22.00 -0.38 -22.00 -3.80 -22.00Z" fill="#a9a7d6"/><path d="M3.80 -22.00C7.22 -22.00 9.88 22.00 13.30 22.00h11.40C21.28 22.00 18.62 -22.00 15.20 -22.00Z" fill="#a9a7d6"/><path d="M-24.70 22.00C-21.28 22.00 -18.62 -22.00 -15.20 -22.00h11.40C-7.22 -22.00 -9.88 22.00 -13.30 22.00Z" fill="#fff"/><path d="M-5.70 22.00C-2.28 22.00 0.38 -22.00 3.80 -22.00h11.40C11.78 -22.00 9.12 22.00 5.70 22.00Z" fill="#fff"/><path d="M13.30 22.00C14.52 22.00 15.64 16.42 16.73 9.24L28.13 9.24C27.04 16.42 25.92 22.00 24.70 22.00Z" fill="#fff"/>'
    fu['legend'] = dict(x=x, bottom=y, w=w, scale=sc, layout='row', cols=c, keyCols=D.KEYCOLS, hubLines=[C['C'], C['M'], C['Y']], logo=LOGO, brand='大阪地铁', brandSub='OSAKA METRO', title='线路图', titleSub='System Map',
                        linesTitle='线路号', keyTextDx=-3, keyTitle='图标', headH=117, titleSize=45, key=D.KEY)
    x, y = XY(D.COMPASS); fu['compass'] = dict(x=x, y=y, size=98)
fu.setdefault('notes', []); fu['notes'] += [dict(x=XY(p)[0], y=XY(p)[1], size=z, color=c, text=t, anchor=a) for t, p, z, c, a in D.TAGS]
tr = []
for t in D.WALKS:
    t = dict(t); t['via'] = poly(t['via'])
    if 'iconAt' in t: t['iconAt'] = poly([t['iconAt']])[0]
    tr.append(dict(type='walk', **t))
json.dump(dict(meta=dict(name='大阪地铁线路图', width=W, height=Ht), theme=PB['theme'], terrain=terrain, lines=lines, transfers=tr, stations=S, furniture=fu), open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(S), '站', W, 'x', Ht, '线宽占比 %.2f%%' % (1540 / W))
