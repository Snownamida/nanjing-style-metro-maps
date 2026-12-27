#!/usr/bin/env python3
"""南京地铁风格的里昂地铁图（地铁 A/B/C/D + 缆车 F1/F2）。

版面取自 TCL 官方《Plan des lignes fortes》（2022-09 版矢量 PDF）：走线、站位、罗讷河 / 索恩河 / 若纳日运河的河道
由 tools/trace/tcl_extract.py 提取；站名与站序来自 OpenStreetMap（含 2023 年 B 线延伸到 Saint-Genis-Laval 的两站，
官方 2022 版图上没有，这里沿原方向补画）；中文站名是常见译法（非官方）。
运行: python3 maps/build/lyon.py  →  maps/lyon.json
"""
import json, math, os, re, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', '..', 'reference', 'lyon', 'tcl_layout.json')))
S = 0.98; OX, OY = -330, 420
def X(p): return [round(OX + p[0] * S, 1), round(OY + p[1] * S, 1)]
def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)
ZH = {
 'Perrache': '佩拉什', 'Ampère–Victor Hugo': '安培-维克多·雨果', 'Bellecour': '白莱果广场', 'Cordeliers': '科德利埃',
 'Hôtel de Ville–Louis Pradel': '市政厅-路易·普拉代尔', 'Foch': '福煦', 'Masséna': '马塞纳', 'Charpennes–Charles Hernu': '沙尔佩讷-夏尔·埃尔尼',
 'République–Villeurbanne': '共和国-维勒班', 'Gratte-Ciel': '摩天楼', 'Flachet–Alain Gilles': '弗拉谢-阿兰·吉勒', 'Cusset': '屈塞',
 'Laurent Bonnevay–Astroballe': '洛朗·博纳韦-星球馆', 'Vaulx-en-Velin–La Soie': '沃昂夫兰-拉苏瓦',
 'Brotteaux': '布罗托', 'Gare Part-Dieu–Vivier Merle': '帕尔迪厄站-维维耶·梅尔', 'Place Guichard–Bourse du Travail': '吉夏尔广场-劳工联合会',
 'Saxe–Gambetta': '萨克斯-甘必大', 'Jean Macé': '让·马塞', 'Place Jean Jaurès': '让·饶勒斯广场', 'Debourg': '德布尔',
 'Stade de Gerland–Le LOU': '热尔兰体育场', "Gare d'Oullins": '乌兰站', 'Oullins Centre': '乌兰中心', 'Saint-Genis-Laval–Hôpital Lyon Sud': '圣热尼拉瓦勒-里昂南医院',
 'Croix-Paquet': '克鲁瓦-帕凯', 'Croix-Rousse': '红十字山', 'Hénon': '埃农', 'Cuire': '屈伊尔',
 'Gare de Vaise': '韦斯站', 'Valmy': '瓦尔米', 'Gorge de Loup': '狼谷', 'Vieux Lyon–Cathédrale Saint-Jean': '里昂老城-圣让大教堂',
 'Guillotière–Gabriel Péri': '吉约蒂埃-加布里埃尔·佩里', 'Garibaldi': '加里波第', 'Sans Souci': '无忧', 'Monplaisir–Lumière': '蒙普莱西尔-卢米埃尔',
 'Grange Blanche': '格朗日布朗什', 'Laënnec': '拉埃内克', 'Mermoz–Pinel': '梅尔莫兹-皮内尔', 'Parilly': '帕里伊', 'Gare de Vénissieux': '韦尼雪站',
 'Minimes–Théâtres Romains': '米尼姆-罗马剧场', 'Saint-Just': '圣茹斯特', 'Fourvière': '富维耶',
}
ZH.update({'Gare de Vaise - Gérard Collomb': '韦斯站', 'Saint-Genis-Laval Hôpital Lyon Sud': '圣热尼拉瓦勒-里昂南医院', 'Stade de Gerland—Le LOU': '热尔兰体育场',
           'Laennec': '拉埃内克', 'Minimes - Théâtres romains': '米尼姆-罗马剧场'})
ZK = {norm(k): v for k, v in ZH.items()}
COLORS = {'A': '#e6007e', 'B': '#0d6cc0', 'C': '#f58220', 'D': '#00a94f'}

# B 线 2023 年延伸段：沿原斜线方向补两站
B = D['lines']['B']
gx, gy = B['stops'][-1]['x'], B['stops'][-1]['y']
for i, nm in enumerate(['Oullins Centre', 'Saint-Genis-Laval Hôpital Lyon Sud'], 1):
    B['stops'].append(dict(name=nm, x=gx - 150 * i, y=gy + 150 * i))
B['poly'] = B['poly'] if math.dist(B['poly'][-1], (gx, gy)) < math.dist(B['poly'][0], (gx, gy)) else B['poly'][::-1]
B['poly'].append([gx - 300, gy + 300])

def corners(poly):
    """折线化的圆弧 → 拐点"""
    P = [poly[0]]
    for p in poly[1:]:
        if math.dist(p, P[-1]) > 0.5: P.append(p)
    def turn(a, b, c):
        v1 = (b[0] - a[0], b[1] - a[1]); v2 = (c[0] - b[0], c[1] - b[1])
        return abs(math.degrees(math.atan2(v1[0] * v2[1] - v1[1] * v2[0], v1[0] * v2[0] + v1[1] * v2[1])))
    Q = [P[0]] + [P[i] for i in range(1, len(P) - 1) if turn(P[i - 1], P[i], P[i + 1]) > 0.6] + [P[-1]]
    seg = [math.dist(Q[i], Q[i + 1]) for i in range(len(Q) - 1)]
    out = [Q[0]]; i = 0; n = len(seg)
    while i < n:
        if seg[i] >= 30 or i in (0, n - 1):
            if i > 0 and seg[i - 1] >= 30: out.append(Q[i])
            i += 1; continue
        j = i
        while j < n and seg[j] < 30 and j != n - 1: j += 1
        a1, a2, b1, b2 = Q[i - 1], Q[i], Q[j], Q[j + 1]
        d1 = (a2[0] - a1[0], a2[1] - a1[1]); d2 = (b2[0] - b1[0], b2[1] - b1[1]); cr = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(cr) > 1e-6:
            t = ((b1[0] - a2[0]) * d2[1] - (b1[1] - a2[1]) * d2[0]) / cr
            out.append([a2[0] + d1[0] * t, a2[1] + d1[1] * t])
        i = max(j, i + 1)
    out.append(Q[-1])
    return out

stations = {}; pts = {}
for lid in 'ABCD':
    for s in D['lines'][lid]['stops']:
        pts.setdefault(s['name'], {})[lid] = (s['x'], s['y'])
F = D['lines']['F']
f2 = [f for f in F if abs(f['poly'][0][0] - f['poly'][-1][0]) < 5][0]['poly']; f1 = [f for f in F if f['poly'] is not f2][0]['poly']
VL = 'Vieux Lyon - Cathédrale Saint-Jean'
top = min(f2, key=lambda p: p[1]); far = max(f1, key=lambda p: math.dist(p, pts[VL]['D']))
near = min(f1, key=lambda p: math.dist(p, pts[VL]['D']))
pts['Fourvière'] = {'F2': tuple(top)}; pts['Saint-Just'] = {'F1': tuple(far)}
pts['Minimes - Théâtres romains'] = {'F1': ((far[0] + near[0]) / 2, (far[1] + near[1]) / 2)}
for name, per in pts.items():
    P = list(per.values()); cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    x, y = X((cx, cy))
    stations[name] = dict(x=x, y=y, name=ZK.get(norm(name), name), en=name.replace(' - ', '–').replace('—', '–'))
    if len(P) >= 2: stations[name]['kind'] = 'interchange'

def path(lid):
    L = D['lines'][lid]; poly = corners(L['poly']); out = []
    def arc(p):
        best = (1e9, 0); acc = 0
        for a, b in zip(poly[:-1], poly[1:]):
            vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
            t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2)); q = (a[0] + vx * t, a[1] + vy * t)
            d = math.dist(p, q)
            if d < best[0]: best = (d, acc + math.sqrt(L2) * t)
            acc += math.sqrt(L2)
        return best[1]
    items = [(arc((s['x'], s['y'])), 's', s) for s in L['stops']]
    cum = 0; vs = []
    for a, b in zip(poly[:-1], poly[1:]):
        cum += math.dist(a, b); vs.append((cum, 'v', b))
    lo, hi = min(i[0] for i in items), max(i[0] for i in items)
    items += [v for v in vs[:-1] if lo + 1 < v[0] < hi - 1]
    items.sort(key=lambda z: z[0])
    if items[0][2] is not L['stops'][0] and items[-1][2] is L['stops'][0]: items = items[::-1]
    for _, kind, o in items:
        if kind == 'v': out.append(X(o))
        else:
            st = stations[o['name']]; p = X((o['x'], o['y'])); dx, dy = round(p[0] - st['x'], 1), round(p[1] - st['y'], 1)
            out.append({'s': o['name'], 'dx': dx, 'dy': dy} if abs(dx) > 0.4 or abs(dy) > 0.4 else o['name'])
    return out
lines = [dict(id=l, name=l, color=COLORS[l], path=path(l)) for l in 'ABCD']
lines[1]['badges'] = [dict(at='end')]
lines[2]['badges'] = [dict(at='end')]
lines.append(dict(id='F1', name='F1', color='#7fcd3d', style='suburban', path=[VL, 'Minimes - Théâtres romains', 'Saint-Just'], badges=[dict(at='end')], legend='缆车', textColor='#231815'))
lines.append(dict(id='F2', name='F2', color='#7fcd3d', style='suburban', path=[VL, 'Fourvière'], badges=[dict(at='end')], legend='缆车', textColor='#231815'))
stations[VL]['kind'] = 'interchange'
for n in ['Perrache', 'Gare Part-Dieu - Vivier Merle', 'Gare de Vaise - Gérard Collomb', 'Gare de Vénissieux', "Gare d'Oullins", 'Jean Macé']:
    stations[n]['icons'] = ['rail']

# ── 地形：官方图上的河道中心线；金头公园在罗讷河弯内侧（官方图同一位置标有公园图标） ──
def clip(poly, axis, lim, keep_greater):
    """把折线裁到半平面内，返回若干段"""
    out, cur = [], []
    ok = lambda p: (p[axis] >= lim) if keep_greater else (p[axis] <= lim)
    for a, b in zip(poly[:-1], poly[1:]):
        if ok(a) and not cur: cur.append(a)
        if ok(a) != ok(b):
            t = (lim - a[axis]) / (b[axis] - a[axis]); q = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]
            cur.append(q)
            if ok(a): out.append(cur); cur = []
        elif ok(b): cur.append(b)
        if ok(b) and not ok(a): cur.append(b)
    if len(cur) > 1: out.append(cur)
    return out
terrain = []
LXc = int(OX + 3340 * S + 120) - 400 - 40
for r in D['rivers']:
    for seg in clip([X(p) for p in r['pts']], 1, 470, True):       # 不伸进标题区
        for seg2 in clip(seg, 0, LXc, False):                       # 不伸到图例栏下面
            terrain.append(dict(type='river', points=seg2, width=round(r['width'] * S, 1), r=0))
def lab(text, x, y, **kw): return dict(type='water', rect=[0, 0, 0, 0], label=dict(text=text, x=X((x, y))[0], y=X((x, y))[1], **kw))
terrain += [
    dict(type='green', rect=X((1300, 425)) + [225 * S, 215 * S], r=46, label=dict(text='金头公园', x=X((1412, 532))[0], y=X((1412, 532))[1], size=24, spacing=4)),
    lab('索恩河', 928, 1030, size=26, spacing=20, vertical=True), lab('罗讷河', 1165, 1030, size=26, spacing=20, vertical=True),
    lab('罗讷河', 2100, 334, size=24, spacing=22), lab('若纳日运河', 2700, 978, size=20, spacing=10),
]
W, H = int(OX + 3340 * S + 120), int(OY + 2844 * S + 40)
LOGO = '<circle r="44" fill="#d7392b"/><path d="M-22 22V-22h10L0 0l12-22h10V22H12V-4L3 12h-6L-12-4V22z" fill="#fff"/>'
LX = W - 400
furniture = dict(
    title=dict(text='里昂地铁运营线路图', x=(W - 380) / 2, y=250, size=180, spacing=18, sub='Lyon Métro System Map', subSize=104, subY=362, subSpacing=3),
    compass=dict(x=LX + 167, y=1150, size=112),
    legend=dict(x=LX, y=1250, w=334, headH=117, logo=LOGO, brand='里昂地铁', brandSub='MÉTRO DE LYON', title='运营线路图', titleSub='System Map',
                linesTitle='地铁线路号', keyTitle='图标', titleSize=45,
                key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='urban', text='地铁线路'), dict(kind='suburban', text='缆车线路'),
                     dict(kind='icons', icons=['rail'], text='火车站'), dict(kind='swatch', fill='#c7e0f6', text='河流'), dict(kind='swatch', fill='#e3f3e6', text='公园')]),
    notes=[dict(x=60, y=H - 36, size=20, text='南京地铁风格 · 版面依据 TCL 官方 Plan des lignes fortes（2022-09）· 站名站序依据 OpenStreetMap · 中文站名为常见译法（非官方）· 仅地铁与缆车')])
m = dict(meta=dict(name='里昂地铁运营线路图', width=W, height=H, source='版面: TCL Plan des lignes fortes 2022-09；站序: OpenStreetMap'), theme='nanjing',
         terrain=terrain, lines=lines, stations=stations, furniture=furniture)
json.dump(m, open(os.path.join(HERE, '..', 'lyon.json'), 'w'), ensure_ascii=False, indent=1)
print(len(stations), '站', W, 'x', H, '缺译名', [k for k, v in stations.items() if v['name'] == k])
