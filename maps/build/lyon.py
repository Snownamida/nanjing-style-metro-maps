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
S = 0.88; OX, OY = -180, 525
LW = 15.4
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

def project(p, poly):
    """把站点吸到（去掉圆弧后的）折线上，保证同一段上的站严格共线"""
    best = None
    for a, b in zip(poly[:-1], poly[1:]):
        vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
        t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2)); q = (a[0] + vx * t, a[1] + vy * t)
        d = math.dist(p, q)
        if best is None or d < best[0]: best = (d, q)
    return best[1]
POLY = {lid: corners(D['lines'][lid]['poly']) for lid in 'ABCD'}
stations = {}; pts = {}
for lid in 'ABCD':
    for s in D['lines'][lid]['stops']:
        s['x'], s['y'] = project((s['x'], s['y']), POLY[lid])
        pts.setdefault(s['name'], {})[lid] = (s['x'], s['y'])
# 缆车：官方图上两条缆车从里昂老城的竖胶囊上、下两端接出（F2 向上到富维耶，F1 向左下到圣茹斯特）
VL = 'Vieux Lyon - Cathédrale Saint-Jean'
# 里昂老城：D 线在这里由斜转横，把停靠点放到拐点旁，让拐角整个藏进胶囊
for s in D['lines']['D']['stops']:
    if s['name'] == VL: s['x'], s['y'] = POLY['D'][2][0] + 2, POLY['D'][2][1]; pts[VL]['D'] = (s['x'], s['y'])
vx, vy = pts[VL]['D']
F2 = [(vx, vy - 30), (vx, vy - 171)]; F1 = [(vx, vy + 14), (vx - 150, vy + 164)]
pts[VL]['F2'] = F2[0]; pts[VL]['F1'] = F1[0]
pts['Fourvière'] = {'F2': F2[1]}; pts['Saint-Just'] = {'F1': F1[1]}
pts['Minimes - Théâtres romains'] = {'F1': ((F1[0][0] + F1[1][0]) / 2, (F1[0][1] + F1[1][1]) / 2)}
for name, per in pts.items():
    P = list(per.values())
    far = max(((math.dist(a, b), a, b) for a in P for b in P), key=lambda z: z[0])
    cx, cy = (far[1][0] + far[2][0]) / 2, (far[1][1] + far[2][1]) / 2
    x, y = X((cx, cy))
    stations[name] = dict(x=x, y=y, name=ZK.get(norm(name), name), en=name.replace(' - ', '–').replace('—', '–'))
    if len(P) >= 2:
        stations[name]['kind'] = 'interchange'
        if far[0] * S > 6:      # 各线停靠点不重合：胶囊沿连线方向（吸附到 45° 的倍数）拉长，把每条线都罩住
            a, b = sorted([far[1], far[2]])
            ang = round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) / 45) * 45
            stations[name]['w'] = round(far[0] * S + LW + 12, 1); stations[name]['angle'] = 90 if abs(ang) == 90 else ang

def path(lid):
    L = D['lines'][lid]; poly = POLY[lid]; out = []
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
lines[1]['badges'] = [dict(at='end')]      # B、C 北端都接在换乘站上，只在南 / 北外端标线号
lines[2]['badges'] = [dict(at='end')]
FUN = dict(color='#7fb93c', style='suburban', legend='缆车', textColor='#ffffff')
def fitem(n, k):
    st = stations[n]; p = X(pts[n][k]); return {'s': n, 'dx': round(p[0] - st['x'], 1), 'dy': round(p[1] - st['y'], 1)}
lines.append(dict(id='F1', name='F1', path=[fitem(VL, 'F1'), 'Minimes - Théâtres romains', 'Saint-Just'], badges=[dict(at='end')], **FUN))
lines.append(dict(id='F2', name='F2', path=[fitem(VL, 'F2'), 'Fourvière'], badges=[dict(at='end')], **FUN))
for n in ['Perrache', 'Gare Part-Dieu - Vivier Merle', 'Gare de Vaise - Gérard Collomb', 'Gare de Vénissieux', "Gare d'Oullins", 'Jean Macé']:
    stations[n]['icons'] = ['rail']
stations["Gare d'Oullins"]['label'] = dict(pos='NW')         # 右侧是罗讷河，线路向左下斜
stations['Ampère - Victor Hugo']['label'] = dict(pos='W')
for n in ['Croix-Paquet', 'Croix-Rousse', 'Hénon', 'Cuire', 'Cordeliers', 'Fourvière']: stations[n]['label'] = dict(prefer='W')    # 右侧是罗讷河 / 索恩河
stations['Laurent Bonnevay - Astroballe']['label'] = dict(prefer='SW')
stations['Gorge de Loup']['icons'] = ['rail']; stations['Gorge de Loup'].update(label=dict(dx=-16, dy=8, anchor='end'), iconAt=dict(dx=-130, dy=4))    # 图标放在副名左端之外
stations['Laennec']['en'] = 'Laënnec'
# B 线中段：吉夏尔广场离下面的萨克斯–甘必大只有 58px，上面却空着，两行站名整体往上放；帕尔迪厄站同理
stations['Place Guichard - Bourse du Travail']['label'] = dict(dx=-16, dy=-58, anchor='end')
stations['Gare Part-Dieu - Vivier Merle'].update(label=dict(dx=58, dy=-58, anchor='start'), iconAt=dict(dx=16, dy=-46))
stations['Saxe - Gambetta']['label'] = dict(prefer='NE')
stations['Bellecour']['name'] = '白莱果\n广场'                      # 折两行，放进 A 线与罗讷河之间
stations['Guillotière - Gabriel Péri']['label'] = dict(dx=-50, dy=14, anchor='start')
stations['République - Villeurbanne']['label'] = dict(prefer='S')
stations['Saint-Genis-Laval Hôpital Lyon Sud']['en'] = 'Saint-Genis-Laval–\nHôpital Lyon Sud'
stations[VL]['label'] = dict(dx=-54, dy=-14, anchor='end')     # 放进 D 线与 F1 之间向西张开的空当

# ── 地形：官方图上的河道中心线（平滑后画成等宽色带，延到画布边）；金头公园在罗讷河弯内侧 ──
W, H = int(OX + 2683 * S + 330) + 334 + 44, int(OY + 2732 * S + 300)   # 下方多留一截，让图例栏和指北针整体落在若纳日运河以下
LX = W - 334 - 44
rivers = sorted(D['rivers'], key=lambda r: -len(r['pts']))
saone = [r for r in D['rivers'] if len(r['pts']) == 51][0]; rhone = [r for r in D['rivers'] if r['pts'][0][0] > 3000 and r['width'] > 50][0]
canal = [r for r in D['rivers'] if r['width'] < 50][0]
# 索恩河上游：官方图向东北斜出图框，会横穿标题；这里从最西的河湾起改向西北，从左边缘出画布
SP = saone['pts']       # 自下游向上游
k = next(i for i in range(len(SP) - 1) if SP[i][1] < 700 and SP[i + 1][0] < SP[i][0] and abs((SP[i + 1][1] - SP[i][1]) / (SP[i + 1][0] - SP[i][0]) - 1) < 0.25)   # 河道正朝西北的那一点，顺着切线延出去
saone_pts = SP[:k + 1] + [[SP[k][0] - 900, SP[k][1] - 900]]
RW = 0.74     # 河带比官方图略窄，给半岛上 A 线两侧的站名留地方
terrain = [dict(type='river', points=[X(p) for p in pts_], width=round(w_ * S * RW, 1), r=260)
           for pts_, w_ in ((rhone['pts'], rhone['width']), (saone_pts, saone['width']), (canal['pts'], canal['width']))]
def lab(text, x, y, **kw): return dict(type='water', rect=[0, 0, 0, 0], label=dict(text=text, x=X((x, y))[0], y=X((x, y))[1], **kw))
PARK = [(1325, 452), (1470, 418), (1528, 470), (1535, 575), (1470, 640), (1345, 628), (1292, 560), (1288, 500)]
terrain += [
    dict(type='green', fill='#d3ecd8', points=[X(p) for p in PARK], r=44, label=dict(text='金头公园', x=X((1412, 532))[0], y=X((1412, 532))[1], size=20, spacing=3, color='#ffffff')),
    lab('索恩河', 932, 1690, size=24, spacing=18, vertical=True), lab('罗讷河', 1170, 1840, size=24, spacing=18, vertical=True),
    lab('罗讷河', 2150, 334, size=24, spacing=22), lab('若纳日运河', 2562, 590, size=18, spacing=7, vertical=True),
]
LOGO = '<circle r="44" fill="#d7392b"/><path d="M-22 22V-22h10L0 0l12-22h10V22H12V-4L3 12h-6L-12-4V22z" fill="#fff"/>'
furniture = dict(
    title=dict(text='里昂地铁运营线路图', x=W / 2, y=284, size=217, spacing=22, sub='Lyon Métro System Map', subSize=119, subY=417, subSpacing=3),
    compass=dict(onLegend=32, size=102),
    legend=dict(x=LX, bottom=H - int(H * 0.045), w=334, headH=117, logo=LOGO, brand='里昂地铁', brandSub='MÉTRO DE LYON', title='运营线路图', titleSub='System Map',
                linesTitle='地铁线路号', keyTitle='图标', titleSize=45,
                key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='urban', text='地铁线路'), dict(kind='suburban', text='缆车线路'),
                     dict(kind='icons', icons=['rail'], text='火车站'), dict(kind='swatch', fill='#c7e0f6', text='河流/运河'), dict(kind='swatch', fill='#d3ecd8', text='公园')]),
    # 脚注分两行，放在罗讷河下游河带的左侧，不被河带穿过
    notes=[dict(x=61, y=H - 75, size=20, text='南京地铁风格 · 版面依据 TCL 官方 Plan des lignes fortes（2022-09） · 站名站序依据 OpenStreetMap'),
           dict(x=61, y=H - 45, size=20, text='中文站名为常见译法（非官方） · 仅地铁与缆车')])
m = dict(meta=dict(name='里昂地铁运营线路图', width=W, height=H, source='版面: TCL Plan des lignes fortes 2022-09；站序: OpenStreetMap'), theme=dict(label=dict(wrap={'from': 7.4}), icon=dict(before=True)),
         terrain=terrain, lines=lines, stations=stations, furniture=furniture)
json.dump(m, open(os.path.join(HERE, '..', 'lyon.json'), 'w'), ensure_ascii=False, indent=1)
print(len(stations), '站', W, 'x', H, '缺译名', [k for k, v in stations.items() if v['name'] == k])
