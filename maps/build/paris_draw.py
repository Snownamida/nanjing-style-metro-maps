"""照 paris_design.py 的手工坐标画出 maps/paris.json。这里不做任何布局决定，只管把线连上、把并排的线让开、把站点符号放对。"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, HERE)
import paris_design as D
T = json.load(open(os.path.join(ROOT, 'reference/paris/topology.json'))); BASE = json.load(open(os.path.join(HERE, 'paris_base.json')))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'maps/paris.json')
P0 = D.positions(T); K = D.SCALE; GAP = 17.6; Q = math.sqrt(.5)
SIDE = dict(N=(0, -1), S=(0, 1), E=(1, 0), W=(-1, 0), NE=(Q, -Q), SW=(-Q, Q), NW=(-Q, -Q), SE=(Q, Q))
minx = min(p[0] for p in P0.values()); maxx = max(p[0] for p in P0.values()); miny = min(p[1] for p in P0.values()); maxy = max(p[1] for p in P0.values())
# 画幅尽量贴着线路：线宽 15.4 要占到画幅宽的 0.41% 以上（南京图 0.42%）。标题和横排图例都放进四角的空处：左下图例、右下标题和说明、右上指北针
OX = 194; W = int(maxx - minx + OX + 136)
OY = 118; H = int(maxy - miny + OY + 112)
TS, TG = 84, 9;  TW = 9 * TS + 8 * TG; TX = W - 62 - TW / 2; TY = H - 262                               # 右下角标题：字号、字距、总宽、中心、基线


def XY(p): return (p[0] - minx + OX, p[1] - miny + OY)


P = {k: XY(p) for k, p in P0.items()}
off = {}
for run, sides in D.PAIRS:
    for lid, sd in sides.items():
        L = T['lines'][lid]
        for seq in [L['main']] + L['branches']:
            idx = [i for i, k in enumerate(seq) if k in run]
            if len(idx) < 2: continue
            for i in range(min(idx), max(idx)): off[(lid, frozenset(seq[i:i + 2]))] = tuple(c * GAP / 2 for c in SIDE[sd])


def o(lid, at, other):                          # 线在 at 这一端偏离站心多少：并排让位 + 枢纽出线端口
    a, b = off.get((lid, frozenset((at, other))), (0, 0)), D.port(lid, at, other); return (a[0] + b[0], a[1] + b[1])


def meet(p, d1, q, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]
    t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den
    return (p[0] + t * d1[0], p[1] + t * d1[1])


def unit(a, b):                                  # 走向取整到八个方向
    t = round(math.atan2(P[b][1] - P[a][1], P[b][0] - P[a][0]) / (math.pi / 4)) * math.pi / 4; return (math.cos(t), math.sin(t))


# 每个站记“进站点、出站点”：枢纽里两者可以不同（圆里换位），别处取两条轨迹的交点
paths = {}
for lid, L in T['lines'].items():
    for seq in [L['main']] + L['branches']:
        pts = []
        for i, k in enumerate(seq):
            a = o(lid, k, seq[i - 1]) if i else None; b = o(lid, k, seq[i + 1]) if i + 1 < len(seq) else None
            pin = (P[k][0] + a[0], P[k][1] + a[1]) if a else None; pout = (P[k][0] + b[0], P[k][1] + b[1]) if b else None
            turn = bool(a and b) and math.dist(unit(seq[i - 1], k), unit(k, seq[i + 1])) > .02
            if turn and k not in D.HUBS: pin = pout = meet(pin, unit(seq[i - 1], k), pout, unit(k, seq[i + 1]))
            pts.append((k, pin or pout, pout or pin, turn))
        paths.setdefault(lid, []).append(pts)
S = {}
paired = {k: next(iter(sides.values())) for run, sides in D.PAIRS for k in run}
paired.update(D.PAIRED_MID)
for k, p in P.items():
    b = BASE['stations'][k]; s = dict(name=b['name'], en=b.get('en', k), x=round(p[0], 1), y=round(p[1], 1))
    if 'icons' in b: s['icons'] = b['icons']
    if len(T['stations'][k]['lines']) > 1:
        if k in D.HUBS: s.update(kind='hub', r=20.5)
        elif k in paired:
            v = SIDE[paired[k]]; at = [q for ps in paths.values() for pts in ps for k1, a, b, _ in pts if k1 == k for q in (a, b)]
            s.update(kind='interchange', w=round(26.4 + max(math.dist(a, b) for a in at for b in at), 1), angle=round(math.degrees(math.atan2(v[1], v[0]))) % 180)      # 长度和其他城市同一个算法：线距 + 26.4
        else: s['kind'] = 'interchange'
        if k in D.ANGLES: s['angle'] = D.ANGLES[k]
    else:                                                        # 单线站落在自己那条线上，不落在并排两线的缝里
        q = next(p1 for ps in paths.values() for pts in ps for k1, _, p1, _ in pts if k1 == k); s['x'], s['y'] = round(q[0], 1), round(q[1], 1)
    if k in D.WRAP: s['name'] = D.WRAP[k]
    if k in D.EN_WRAP: s['en'] = D.EN_WRAP[k]
    if k in D.PINS: s['pin'] = D.PINS[k]
    if k in D.ICONS: s['iconAt'] = D.ICONS[k]
    S[k] = s


def items(pts):
    out = []
    for k, a, b, turn in pts:
        if math.dist(a, b) > .1: out.append([round(a[0], 1), round(a[1], 1), 0])
        it = dict(s=k); dx, dy = round(b[0] - S[k]['x'], 1), round(b[1] - S[k]['y'], 1)
        if abs(dx) > .06 or abs(dy) > .06: it.update(dx=dx, dy=dy)
        if turn: it['r'] = 0 if len(T['stations'][k]['lines']) > 1 or k in D.NO_ROUND else 26
        out.append(it if len(it) > 1 else k)
    return out


lines = []
for L0 in BASE['lines']:
    lid = L0['name']; L = {k: v for k, v in L0.items() if k not in ('path', 'branches', 'badges')}; L['path'] = items(paths[lid][0])
    if lid in D.BADGES:                                          # cx、cy：线号中心相对端点的位置（渲染器的 x、y 是左上角，单字宽 24.5、双字宽 49，高 46）
        L['badges'] = []
        for b in D.BADGES[lid]:
            b = dict(b)
            if 'cx' in b:
                k, _, _, _ = paths[lid][0][0 if b['at'] == 'start' else -1]; w = 49 if len(lid) > 1 else 24.5
                b.update(x=round(S[k]['x'] + b.pop('cx') - w / 2, 1), y=round(S[k]['y'] + b.pop('cy') - 23, 1))
            L['badges'].append(b)
    if len(paths[lid]) > 1: L['branches'] = [dict(path=items(q), badges=[]) for q in paths[lid][1:]]
    if lid in D.BRANCH_BADGES: L['branches'][0]['badges'] = D.BRANCH_BADGES[lid]
    lines.append(L)
terrain = []; HW = D.SEINE_HW


def along(c, t, n): x, y = XY((c[0] * K, c[1] * K)); return [round(x + (t - n) * Q, 1), round(y + (t + n) * Q, 1)]      # 沿河（东南向）t、横向 n


def band(line, HW, wide=None):
    pts = [XY((x * K, y * K)) for x, y in line]; A, B = [], []
    for i, p in enumerate(pts):
        us = [((q[0] - r[0]) / math.dist(q, r), (q[1] - r[1]) / math.dist(q, r)) for r, q in zip(pts[max(i - 1, 0):], pts[max(i - 1, 0) + 1:i + 2])]
        n = [(-u[1], u[0]) for u in us]; b = (sum(v[0] for v in n), sum(v[1] for v in n)); L = math.hypot(*b); b = (b[0] / L, b[1] / L); m = HW / (b[0] * n[0][0] + b[1] * n[0][1])
        A.append([round(p[0] + b[0] * m, 1), round(p[1] + b[1] * m, 1)]); B.append([round(p[0] - b[0] * m, 1), round(p[1] - b[1] * m, 1)])
    if wide:                                      # 西岱岛一段加宽：只改两头拐角处的四个点，岸线方向不变
        i, c, hb = wide; g = hb - HW / Q
        for k in (i, i + 1): t = (line[k][0] - c[0]) * K / Q; A[k], B[k] = along(c, t + g, -hb), along(c, t - g, hb)
    return A + B[::-1]


for ln, hw, wide in ((D.SEINE, HW, D.BULGE), (D.MARNE, D.MARNE_HW, None)): terrain.append(dict(type='water', polygons=[band(ln, hw, wide)], r=34))


for c, ln, w in D.ISLES: terrain.append(dict(type='island', fill='#f3f9fd', points=[along(c, t, n) for t, n in ((-ln / 2, -w * .16), (-ln / 2 + w * .34, -w / 2), (ln / 2 - w * .34, -w / 2), (ln / 2, -w * .16), (ln / 2, w * .16), (ln / 2 - w * .34, w / 2), (-ln / 2 + w * .34, w / 2), (-ln / 2, w * .16))], r=9))   # 两头收成船头形
for text, x, y, v in D.WATER_NAMES:
    x, y = XY((x * K, y * K)); terrain.append(dict(type='water', rect=[0, 0, 0, 0], label=dict(text=text, x=x, y=y, size=22, spacing=22, color='#4f8dc0', **({'vertical': True} if v else {}))))
for t in BASE['terrain']:
    if t.get('type') != 'green': continue
    t = json.loads(json.dumps(t)); lb = t['label']; t['points'], x, y, z = D.WOODS[lb['text']]
    n = len(lb['text']); tot = n * z + (n - 1) * D.WOOD_SPACING; t.update(r=22, fill='#d3ecd8'); lb.update(size=z, spacing=D.WOOD_SPACING, color='#5fae7c')
    lb['x'], lb['y'] = x, y - tot / 2 if lb.get('vertical') else y; terrain.append(t)
fu = json.loads(json.dumps(BASE['furniture']))
fu['title'].update(x=TX, y=TY, size=TS, spacing=TG, subSize=56, subY=TY + 72, subSpacing=2); fu['legend'] = dict(fu['legend'], x=62, bottom=H - 62, w=950, scale=1.1, layout='row', cols=4)
fu['compass'] = dict(x=W - 62 - 49, y=128, size=98)
key = fu['legend']['key'] = [k for k in fu['legend']['key'] if k.get('kind') not in ('dash', 'urban')]
if not any(k['kind'] == 'hub' for k in key): key.insert(next(i for i, k in enumerate(key) if k['kind'] == 'interchange') + 1, dict(kind='hub', text='换乘枢纽'))
fu['legend'].update(logo=D.LOGO, keyCols=3, hubLines=['#ffcd00', '#00814f', '#c04191']); key.insert(3, dict(kind='oneway', text='单向行驶', color='#e3b32a'))
fu['notes'] = [dict(x=TX, y=H - 60 - 27 * i, size=17, anchor='middle', text=t) for i, t in enumerate(('制图：两杯抹茶牛奶', '2026 年 12 月 · 法文站名与站序 © OpenStreetMap 贡献者 · 中文站名依据中文维基百科', '仅地铁 1–14 号线（含 3bis、7bis），只标同站换乘', '非官方地图 · 南京地铁风格 · 线路走向为手工设计，不按比例'))]
def mid(l, a, b):                      # 单向区间的箭头：画在两站正中
    for pts in paths[l]:
        for u, v in zip(pts, pts[1:]):
            if {u[0], v[0]} == {a, b}:
                p, z = (u[2], v[1]) if u[0] == a else (v[1], u[2]); d = math.dist(p, z); return dict(x=round((p[0] + z[0]) / 2, 1), y=round((p[1] + z[1]) / 2, 1), dx=round((z[0] - p[0]) / d, 4), dy=round((z[1] - p[1]) / d, 4))
    raise SystemExit(('单向区间不是相邻两站', l, a, b))
oneway = [mid(*t) for t in D.ONEWAY]
json.dump(dict(meta=dict(name='巴黎地铁运营线路图', width=W, height=H, source='版面: 手工设计；站序: OpenStreetMap'), theme=BASE['theme'], terrain=terrain, lines=lines, stations=S, oneway=oneway, furniture=fu),
          open(OUT, 'w'), ensure_ascii=False, indent=1)


# 核对：图上站间的交叉必须和真实的一致
def cr(a, b, c, d):
    f = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return f(a, b, c) * f(a, b, d) < -1 and f(c, d, a) * f(c, d, b) < -1


ed = sorted({tuple(sorted((a, b))) for L in T['lines'].values() for seq in [L['main']] + L['branches'] for a, b in zip(seq, seq[1:])})
got = {frozenset((a, b)) for i, a in enumerate(ed) for b in ed[i + 1:] if not set(a) & set(b) and cr(P[a[0]], P[a[1]], P[b[0]], P[b[1]])}
want = {frozenset(tuple(sorted(c[z]['between'])) for z in 'ab') for c in T['crossings']}
print(f'{len(S)} 站，{W}×{H}；站间交叉 {len(got)} 处（真实 {len(want)} 处）')
for tag, cs in (('多出', got - want), ('缺少', want - got)):
    for c in cs: print(f'  {tag}:', ' × '.join('–'.join(e) for e in c))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'topology')); import riverbase
RV = [[XY((x * K, y * K)) for x, y in ln] for ln in (D.SEINE, D.MARNE)]
for a, b in ed:
    hit = sum(cr(P[a], P[b], p, q) for ln in RV for p, q in zip(ln, ln[1:])); w = riverbase.crossing(a, b)
    if w != 'island' and (hit % 2 == 1) != (w is not None): print('  河不对:', a, '–', b, '图上穿过', hit, '次，实际', w)
