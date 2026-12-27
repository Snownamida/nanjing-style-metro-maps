# 巴黎图的走线重排（接在 paris.py 之后运行）：RATP 原图只作参考；站序和线路之间的交叉关系不变。
# 原则：去掉没有必要的拐弯和描图残留的小折；八个方向每个方向至多一条线时汇到一点（用圆）；同向并排的线用胶囊横跨
import json, sys
src, out = sys.argv[1], sys.argv[2]
B = json.load(open(src)); ST = B['stations']; R = 17.5
def sid(it): return it if isinstance(it, str) else it.get('s') if isinstance(it, dict) else None
def L(name): return next(l for l in B['lines'] if l['name'] == name)
def seg(name, a, b, new, branch=None):
    """把 name 号线上从车站 a 到车站 b（含两端）的一段换成 new"""
    p = L(name)['path'] if branch is None else L(name)['branches'][branch]['path']
    i = next(i for i, it in enumerate(p) if sid(it) == a); j = next(j for j, it in enumerate(p) if sid(it) == b and j >= i)
    p[i:j + 1] = new
def pos(name, x=None, y=None, **kw):
    s = ST[name]
    if x is None: s.pop('x', None); s.pop('y', None)
    else: s['x'], s['y'] = x, y
    for k, v in kw.items():
        if v is None: s.pop(k, None)
        else: s[k] = v
def at(name, x, y):               # 某条线在车站 name 的停靠点（绝对坐标）
    s = ST[name]; dx, dy = round(x - s['x'], 2), round(y - s['y'], 2)
    return dict(s=name, dx=dx, dy=dy) if abs(dx) > 0.05 or abs(dy) > 0.05 else name
def hub(name, x, y, **kw): pos(name, x, y, kind='hub', r=R, w=None, angle=None, h=None, **kw)
def cap(name, x, y, angle=None, w=None, h=None, **kw): pos(name, x, y, kind='interchange', r=None, w=w, angle=angle, h=h, **kw)
PAIR, TRIPLE = 55.8, 73.4         # 两条 / 三条并排线的胶囊长度（与图上其余并排换乘站一致）

# ── 各换乘站的位置与符号 ───────────────────────────────────────────
cap('Gare du Nord', 2164.45, 1721.2, 0, PAIR)
cap("Gare de l'Est", 2164.45, 1857.8, 0, PAIR)
cap('Gare de Lyon', 2371.3, 2929.95, -45, PAIR, label=dict(dx=42, dy=-92, anchor='start'), iconAt=dict(dx=2, dy=-80))
cap("Gare d'Austerlitz", 2243.8, 3045.4, 0)
cap('Montparnasse–Bienvenüe', 1508.0, 3082.8, 90, TRIPLE, 37)
SLC = (1322.7, 2029.4); SLP = (1310.25, 2016.95); SLM = ((SLC[0] + SLP[0]) / 2, (SLC[1] + SLP[1]) / 2)
hub('Saint-Lazare', round(SLM[0], 2), round(SLM[1], 2), label=dict(dx=100, dy=-50, anchor='start'), iconAt=dict(dx=62, dy=6))
NAT = (2801.8, 2705.2); hub('Nation', *NAT, label=dict(dx=-34, dy=30, anchor='end'))
LMP = (930.8, 2959.2); hub('La Motte-Picquet–Grenelle', *LMP)
ETO = (829.6, 2073.6); hub('Charles de Gaulle–Étoile', *ETO)
REP = (2262.05, 2165.55); cap('République', REP[0] - 6.25, REP[1] - 6.25, -45, TRIPLE, 35)
cap('Concorde', 1162.5, 2406.5, 0, PAIR)
cap('Bastille', 2243.8, 2609.9, -45, PAIR)
cap('Stalingrad', 2362.7, 1667.55, -45, PAIR)
cap('Hôtel de Ville', 1975.0, 2452.6, label=dict(prefer='SE'))
cap('Jussieu', 2098.4, 2975.8, label=dict(prefer='SW'))
cap('Place des Fêtes', 2823.5, 1906.3, 90, PAIR)
cap('Porte des Lilas', 3017.9, 1915.1)
cap('Maison Blanche', 2098.4, 3452.4)
pos('Villiers', 1098.2, 1804.9)

# ── 1 号线：民族站改成横穿；巴士底到市政厅之间两个折去掉；里昂车站保留 V 形、西臂贴着 14 号线 ──
pos('Porte de Vincennes', 2862.0, 2705.2, label=dict(prefer='S')); pos('Saint-Paul', label=dict(prefer='SW'))
seg('1', 'Saint-Mandé', 'Châtelet', ['Saint-Mandé', [2915.0, 2705.2, 21.3], 'Porte de Vincennes', 'Nation', [2669.7, 2705.2, 21.3], 'Reuilly–Diderot',
    [2414.35, 2960.55, 8.8], at('Gare de Lyon', 2377.5, 2923.7), [2340.7, 2886.9, 21.3], [2340.7, 2718.7, 21.3], at('Bastille', 2237.9, 2615.9), 'Saint-Paul',
    [2074.6, 2452.6, 21.3], 'Hôtel de Ville', at('Châtelet', 1829.8, 2452.6)])
seg('1', 'Concorde', 'Concorde', ['Concorde']); seg('1', 'Charles de Gaulle–Étoile', 'Charles de Gaulle–Étoile', ['Charles de Gaulle–Étoile'])

# ── 2 号线：民族站从正北进站，与 6 号线迎头相接；维利耶随 3 号线挪位，沿线几站重新匀开 ──
for n in ['Avron', 'Monceau', 'Courcelles', 'Ternes']: pos(n)
pos('Rome', 1152.0, 1751.2)
seg('2', 'Nation', 'Alexandre Dumas', ['Nation', [2801.8, 2638.8, 21.3], 'Avron', [2713.0, 2550.0, 21.3], 'Alexandre Dumas'])
seg('2', 'Stalingrad', 'Stalingrad', [at('Stalingrad', 2368.9, 1661.3)])
seg('2', 'Charles de Gaulle–Étoile', 'Charles de Gaulle–Étoile', ['Charles de Gaulle–Étoile'])
L('2')['badges'] = [dict(x=2832.0, y=2622.0), dict(at='end')]

# ── 3 号线：维利耶以西整段平移到圣拉扎尔—歌剧院那条斜线上，全线从勒瓦卢瓦到四九月一条直线；共和站停在进站的斜线上 ──
for n in ['Pont de Levallois–Bécon', 'Anatole France', 'Louise Michel', 'Porte de Champerret', 'Pereire', 'Wagram', 'Malesherbes']: ST[n]['x'] = round(ST[n]['x'] - 52.9, 1); ST[n]['y'] = round(ST[n]['y'] + 52.9, 1)
pos('Europe')
seg('3', 'Villiers', 'Havre–Caumartin', ['Villiers', 'Europe', 'Saint-Lazare', 'Havre–Caumartin'])
seg('3', 'Temple', 'République', ['Temple', at('République', REP[0] - 12.5, REP[1] - 12.5), [2269.5, 2133.1, 21.3]])

# ── 4 号线：北站前不再斜拐；东站、蒙帕纳斯、奥尔良门一带的描图小折去掉 ──
seg('4', 'Barbès–Rochechouart', 'Château d\'Eau', [at('Barbès–Rochechouart', 1988.5, 1659.5), [2155.6, 1659.6, 21.3], at('Gare du Nord', 2155.6, 1721.2), at("Gare de l'Est", 2155.6, 1857.8), [2155.6, 1862.2, 8], "Château d'Eau"])
seg('4', 'Montparnasse–Bienvenüe', 'Vavin', [at('Montparnasse–Bienvenüe', 1516.8, 3082.6), 'Vavin'])
pos('Alésia'); pos("Porte d'Orléans", 1650.2, 3497.0); pos('Mairie de Montrouge', 1650.2, 3567.0); pos('Barbara', 1650.2, 3645.3); pos('Bagneux–Lucie Aubrac', 1650.2, 3717.1)
seg('4', 'Alésia', 'Bagneux–Lucie Aubrac', ['Alésia', [1650.2, 3471.3, 21.3], "Porte d'Orléans", 'Mairie de Montrouge', 'Barbara', 'Bagneux–Lucie Aubrac'])

# ── 5 号线：东站以南直着下来再拐向共和（去掉一个 50px 的小错位），雅克·邦塞尔让放在竖段上 ──
pos('Jacques Bonsergent', 2173.3, 1962.0)
seg('5', 'Stalingrad', 'République', [at('Stalingrad', 2356.5, 1673.8), [2342.2, 1659.5, 21.3], [2173.3, 1659.5, 21.3], at('Gare du Nord', 2173.3, 1721.2), at("Gare de l'Est", 2173.3, 1857.8),
    'Jacques Bonsergent', [2173.3, 2051.8, 21.3], at('République', REP[0] + 12.5, REP[1] - 12.5)])
seg('5', 'Bastille', "Gare d'Austerlitz", ['Bastille', 'Quai de la Rapée', "Gare d'Austerlitz"])

# ── 6 号线：帕西到康布罗纳一条直线斜穿拉莫特-皮凯（原来在站前后各拐一次）；东端从正南进民族站 ──
pos('Passy', 636.0, 2664.4); pos('Bir-Hakeim', 723.6, 2752.0); pos('Dupleix', 809.7, 2838.1); pos('Cambronne', 1005.0, 3033.4); pos('Sèvres–Lecourbe', 1185.0, 3100.2); pos('Picpus', 2801.8, 2835.0)
seg('6', 'Charles de Gaulle–Étoile', 'Charles de Gaulle–Étoile', ['Charles de Gaulle–Étoile'])
seg('6', 'Trocadéro', 'Pasteur', [at('Trocadéro', 613.7, 2453.0), [613.7, 2642.1, 21.2], 'Passy', 'Bir-Hakeim', 'Dupleix', 'La Motte-Picquet–Grenelle', 'Cambronne', [1071.8, 3100.2, 21.3], 'Sèvres–Lecourbe', 'Pasteur'])
seg('6', 'Montparnasse–Bienvenüe', 'Montparnasse–Bienvenüe', [at('Montparnasse–Bienvenüe', 1508.0, 3100.2)])
seg('6', 'Bel-Air', 'Nation', ['Bel-Air', [2801.8, 2912.3, 21.3], 'Picpus', 'Nation'])
L('6')['badges'] = [dict(x=838.9, y=2118.0), dict(x=2758.0, y=2800.0)]

# ── 7 号线：叙利-莫尔朗以南一条竖线直下意大利广场（原来为了贴着 10 号线先向西绕 130px 再回来，共三个折）──
for n, y in [('Place Monge', 3055.0), ('Censier–Daubenton', 3135.0), ('Les Gobelins', 3215.0)]: pos(n, 2098.4, y, label=dict(prefer='W'))
seg('7', 'Stalingrad', 'Stalingrad', ['Stalingrad'])
seg('7', 'Sully–Morland', "Place d'Italie", ['Sully–Morland', [2098.4, 2694.4, 21.3], 'Jussieu', 'Place Monge', 'Censier–Daubenton', 'Les Gobelins', at("Place d'Italie", 2098.4, 3311.4)])
seg('7', 'Maison Blanche', "Porte d'Italie", ['Maison Blanche', [2098.4, 3464.6, 21.3], [2147.6, 3513.8, 21.3], "Porte d'Italie"])
L('7')['branches'][0]['path'][0] = 'Maison Blanche'

# ── 7bis：环线画成规整的六边形，博察里和圣热尔韦草地在左右两个顶点 ──
pos('Botzaris', 2716.0, 1813.7); pos('Danube', 2823.5, 1729.9); pos('Pré-Saint-Gervais', 2931.0, 1813.7)
seg('7bis', 'Buttes Chaumont', 'Pré-Saint-Gervais', ['Buttes Chaumont', 'Botzaris', [2799.8, 1897.5, 21.3], at('Place des Fêtes', 2823.5, 1897.5), [2847.2, 1897.5, 21.3], 'Pré-Saint-Gervais'])
L('7bis')['branches'][0]['path'] = ['Botzaris', [2799.8, 1729.9, 21.3], 'Danube', [2847.2, 1729.9, 21.3], 'Pré-Saint-Gervais']

# ── 8 号线：镀金门一带的“之”字改成一段竖线；巴士底、共和、协和的停靠点对齐 ──
pos('Maisons-Alfort–Stade', 3035.3, 3532.0); pos('Liberté', 2834.4, 3262.0); pos('Porte de Charenton', 2834.4, 3192.0)
seg('8', 'Maisons-Alfort–Les Juilliottes', 'Michel Bizot', ['Maisons-Alfort–Les Juilliottes', 'Maisons-Alfort–Stade', [3035.3, 3506.9, 21.3], 'École Vétérinaire de Maisons-Alfort', 'Charenton–Écoles',
    [2834.4, 3306.0, 21.3], 'Liberté', 'Porte de Charenton', 'Porte Dorée', [2834.4, 3096.4, 21.3], 'Michel Bizot'])
seg('8', 'Bastille', 'Bastille', [at('Bastille', 2249.7, 2603.9)])
seg('8', 'République', 'République', [at('République', REP[0] - 12.45, REP[1] + 12.45)])
seg('8', 'Concorde', 'Concorde', [at('Concorde', 1153.8, 2406.5)])
seg('8', 'La Motte-Picquet–Grenelle', 'La Motte-Picquet–Grenelle', ['La Motte-Picquet–Grenelle'])

# ── 9 号线：圣奥古斯丁的拐点向西南让开 12px（不贴圣拉扎尔）；共和、民族的停靠点对齐 ──
seg('9', 'Saint-Augustin', 'Havre–Caumartin', ['Saint-Augustin', [1274.3, 2029.9, 8.8], [1340.1, 2095.7, 21.3], 'Havre–Caumartin'])
seg('9', 'République', 'République', [at('République', *REP)])
seg('9', 'Rue des Boulets', 'Buzenval', ['Rue des Boulets', 'Nation', 'Buzenval'])

# ── 10 号线：拉莫特-皮凯到迪罗克一条横线（原来先向东南掉下去再折回东北，是个 V）；朱西厄改成与 7 号线十字相交 ──
pos('Avenue Émile Zola', 868.0, 2959.2, label=dict(prefer='S')); pos('Ségur', 1100.0, 2959.2); pos('Maubert–Mutualité'); pos('Cardinal Lemoine')
seg('10', 'Charles Michels', 'Duroc', ['Charles Michels', [825.1, 2959.2, 21.3], 'Avenue Émile Zola', 'La Motte-Picquet–Grenelle', 'Ségur', 'Duroc'])
seg('10', 'Cluny–La Sorbonne', "Gare d'Austerlitz", ['Cluny–La Sorbonne', [1816.4, 2769.8, 21.3], 'Maubert–Mutualité', 'Cardinal Lemoine', [2022.4, 2975.8, 21.3], 'Jussieu', [2174.2, 2975.8, 21.3], "Gare d'Austerlitz"])

# ── 11 号线：东段的斜线改成正 45°；丁香门与 3bis 的终点对正；市政厅、共和的停靠点对齐 ──
pos('Mairie des Lilas', 3086.0, 1869.1); pos('Serge Gainsbourg', 3134.0, 1821.1)
seg('11', 'Hôtel de Ville', 'Hôtel de Ville', ['Hôtel de Ville']); seg('11', 'République', 'République', [at('République', *REP)])
seg('11', 'Place des Fêtes', 'Romainville–Carnot', [at('Place des Fêtes', 2823.5, 1915.1), 'Télégraphe', 'Porte des Lilas', [3040.0, 1915.1, 21.3], 'Mairie des Lilas', 'Serge Gainsbourg', [3179.6, 1775.5, 21.3], 'Romainville–Carnot'])
seg('3bis', 'Porte des Lilas', 'Porte des Lilas', ['Porte des Lilas'])
L('3bis')['badges'] = [dict(x=2879.2, y=2211.1)]   # 全线只有 4 站，线号标一处就够

# ── 12 号线：圣拉扎尔不再向正北拐，西南—东北直穿；蒙帕纳斯以北改走 4 号线西侧（原来先越到 4 号线东边再折回来，与 4 号线交叉两次）──
pos("Mairie d'Aubervilliers", 2414.8, 1257.2); pos('Assemblée Nationale', 1190.0, 2593.2); pos('Notre-Dame-des-Champs', 1499.2, 2965.0, label=dict(pos='W')); pos('Falguière', 1440.0, 3065.4, label=dict(pos='N'))
seg('12', "Trinité–d'Estienne d'Orves", 'Solférino', ["Trinité–d'Estienne d'Orves", [round(SLC[0] + SLC[1] - 1897.4, 1), 1897.4, 21.3], at('Saint-Lazare', *SLC), [1171.4, round(SLC[0] + SLC[1] - 1171.4, 1), 21.3],
    at('Madeleine', 1171.3, 2287.4), at('Concorde', 1171.2, 2406.5), [1171.2, 2574.4, 21.3], 'Assemblée Nationale', 'Solférino'])
seg('12', 'Rennes', 'Pasteur', ['Rennes', [1499.2, 2902.4, 21.3], 'Notre-Dame-des-Champs', at('Montparnasse–Bienvenüe', 1499.2, 3065.4), 'Falguière', [1344.6, 3065.4, 21.3], at('Pasteur', 1309.6, 3100.6)])

# ── 13 号线：圣拉扎尔出站贴着 12 号线并排；蒙帕纳斯西来转南，与北来转东的 4 号线在同一点对接 ──
pos('Gaîté', 1516.8, 3172.0); ST['Edgar Quinet']['label'] = dict(dx=-2, dy=22, anchor='start'); pos('Brochant', 1300.0, 1489.8, label=dict(prefer='W'))
seg('13', 'Liège', 'Miromesnil', ['Liège', [1345.0, 1982.2, 14], at('Saint-Lazare', *SLP), at('Miromesnil', 1215.5, 2111.7)])
seg('13', 'Duroc', 'Pernety', ['Duroc', [1389.1, 3082.6, 21.3], at('Montparnasse–Bienvenüe', 1516.8, 3082.6), 'Gaîté', [1516.8, 3228.0, 21.3], 'Pernety'])

# ── 14 号线：克利希门到圣拉扎尔不再向西鼓出去；南段到奥利机场拉成一条竖线；各处描图小折去掉 ──
pos('Saint-Ouen', 1262.0, 1167.2); pos('Pont Cardinet', 1201.4, 1545.0)
for n, y in [('Hôpital Bicêtre', 3640.0), ('Villejuif–Gustave Roussy', 3712.0), ("L'Haÿ-les-Roses", 3784.0), ('Chevilly-Larue', 3856.0), ('Thiais–Orly', 3928.0), ("Aéroport d'Orly", 4000.0)]: pos(n, 1964.9, y)
seg('14', 'Saint-Denis–Pleyel', 'Madeleine', ['Saint-Denis–Pleyel', [1643.2, 1167.2, 21.3], at('Mairie de Saint-Ouen', 1507.6, 1167.2), 'Saint-Ouen', [1201.4, 1167.2, 21.3], at('Porte de Clichy', 1201.4, 1391.2), 'Pont Cardinet',
    [1201.4, 1740.0, 21.3], [round(SLM[0], 2), round(1740.0 + SLM[0] - 1201.4, 1), 21.3], at('Saint-Lazare', *SLM), [round(SLM[0], 2), round(3378.8 - SLM[0], 1), 21.3], [1189.1, 2189.7, 21.3], at('Madeleine', 1189.1, 2288.0)])
seg('14', 'Gare de Lyon', 'Gare de Lyon', [at('Gare de Lyon', 2365.1, 2936.2)]); seg('14', 'Bercy', 'Bercy', ['Bercy'])
seg('14', 'Bibliothèque François Mitterrand', "Aéroport d'Orly", ['Bibliothèque François Mitterrand', [2477.0, 3398.2, 21.3], 'Olympiades', [2152.6, 3398.2, 21.3], 'Maison Blanche', [1964.9, 3585.9, 21.3],
    'Hôpital Bicêtre', 'Villejuif–Gustave Roussy', "L'Haÿ-les-Roses", 'Chevilly-Larue', 'Thiais–Orly', "Aéroport d'Orly"])
pos('Olympiades', 2375.7, 3398.2)


# ════ 第二遍：凡是车站紧挨着拐点（不到 35px）的地方，拐点一律落到站上；多出来的短头去掉 ════
def cs(name, x, y, r=21.3): pos(name, x, y); return dict(s=name, r=r)          # 车站就在拐点上
def atr(name, x, y, r=21.3):
    d = at(name, x, y); d = dict(s=name) if isinstance(d, str) else d; d['r'] = r; return d

# 斯大林格勒—饶勒斯—美丽城—拉雪兹神父：2 号线的三个拐点分别落在美丽城、饶勒斯、斯大林格勒上，5 号线的 V 尖落在饶勒斯里，7 号线挪到两线拐点之间
for n in ['Ménilmontant', 'Couronnes', 'Colonel Fabien', 'Laumière']: pos(n)
pos('Belleville', 2434.35, 1993.25, label=dict(prefer='W'))
cap('Jaurès', 2434.35, 1726.75, -45, TRIPLE); cap('Stalingrad', 2345.85, 1650.7, 90, PAIR); cap('Louis Blanc', 2352.08, 1744.38, 45, PAIR)
seg('2', 'Père Lachaise', 'La Chapelle', [dict(s='Père Lachaise', r=21.3), 'Ménilmontant', 'Couronnes', dict(s='Belleville', r=21.3), 'Colonel Fabien', dict(s='Jaurès', r=21.3), atr('Stalingrad', 2349.5, 1641.9), 'La Chapelle'])
seg('5', 'Ourcq', 'Gare du Nord', ['Ourcq', [2567.6, 1593.5, 21.3], 'Laumière', atr('Jaurès', 2421.9, 1739.2, 8.8), atr('Stalingrad', 2342.2, 1659.5), [2173.3, 1659.5, 21.3], at('Gare du Nord', 2173.3, 1721.2)])
seg('7bis', 'Louis Blanc', 'Jaurès', [at('Louis Blanc', 2358.3, 1750.6), [2420.7, 1688.2, 8.8], at('Jaurès', 2446.85, 1714.25)])
seg('7', 'Riquet', 'Château-Landon', ['Riquet', [2345.85, 1633.95, 21.3], 'Stalingrad', atr('Louis Blanc', 2345.85, 1738.15), 'Château-Landon'])
# 7bis 环线：改成菱形，四个站正好在四个顶点
pos('Botzaris', 2739.7, 1813.7); pos('Danube', 2823.5, 1729.9); pos('Pré-Saint-Gervais', 2907.3, 1813.7)
seg('7bis', 'Bolivar', 'Pré-Saint-Gervais', [cs('Bolivar', 2546.3, 1813.7), 'Buttes Chaumont', dict(s='Botzaris', r=8.8), atr('Place des Fêtes', 2823.5, 1897.5, 8.8), 'Pré-Saint-Gervais'])
L('7bis')['branches'][0]['path'] = ['Botzaris', dict(s='Danube', r=8.8), 'Pré-Saint-Gervais']
# 共和：五条线的停靠点和 8 号线的回头弯全部收进一个圆里；3 号线在圆里转向正东
pos('République', REP[0], REP[1], kind='hub', r=30, w=None, h=None, angle=None, label=dict(dx=70, dy=-28, anchor='start'))
seg('8', 'Filles du Calvaire', 'République', ['Filles du Calvaire', [2226.2, 2226.3, 21.2], atr('République', 2262.1, 2190.4, 8.8)])
seg('3', 'Temple', 'Rue Saint-Maur', ['Temple', atr('République', REP[0] - 12.5, REP[1] - 12.5), [2468.45, 2153.05, 21.3], 'Parmentier', cs('Rue Saint-Maur', 2587.4, 2271.9)])
for n, x, y in [('5', 12.5, -12.5), ('9', 0, 0), ('11', 0, 0)]: seg(n, 'République', 'République', [at('République', REP[0] + x, REP[1] + y)])
# 歌剧院、皇宫、金字塔：7 号线的竖段东移 8px，拐点正好落在歌剧院和皇宫两站里
pos('Pyramides', 1465.0, 2305.0); cap('Palais Royal–Musée du Louvre', 1465.0, 2461.4, 90, PAIR); cap('Opéra', 1459.3, 2166.0, 45, PAIR)
seg('7', "Chaussée d'Antin–La Fayette", 'Pont Neuf', ["Chaussée d'Antin–La Fayette", atr('Opéra', 1465.0, 2171.7), 'Pyramides', atr('Palais Royal–Musée du Louvre', 1465.0, 2470.2, 8.8), 'Pont Neuf'])
seg('1', 'Palais Royal–Musée du Louvre', 'Palais Royal–Musée du Louvre', [at('Palais Royal–Musée du Louvre', 1465.0, 2452.6)])
seg('14', 'Pyramides', 'Pyramides', ['Pyramides']); seg('3', 'Opéra', 'Opéra', ['Opéra']); seg('8', 'Opéra', 'Opéra', [at('Opéra', 1453.65, 2160.35)])
# 马德莱娜：8、12、14 三条竖线并排，8 号线和 14 号线的拐点都收在站里
cap('Madeleine', 1171.45, 2296.15, 0, TRIPLE, 37)
seg('8', 'Madeleine', 'Concorde', [atr('Madeleine', 1153.8, 2287.4, 8.8), at('Concorde', 1153.8, 2406.5)])
seg('14', 'Madeleine', 'Pyramides', [atr('Madeleine', 1189.1, 2304.9, 8.8), 'Pyramides'])
# 星形：6 号线贴着 2 号线并排直接到头，不再往圆心钩一下；胶囊顺着 1 号线横跨这一对
cap('Charles de Gaulle–Étoile', 835.83, 2079.83, 45, PAIR); pos('Kléber')
seg('6', 'Charles de Gaulle–Étoile', 'Bir-Hakeim', [at('Charles de Gaulle–Étoile', 842.05, 2086.05), 'Kléber', cs('Boissière', 613.6, 2314.5), at('Trocadéro', 613.7, 2453.0), cs('Passy', 613.7, 2642.1), 'Bir-Hakeim'])
seg('1', 'Charles de Gaulle–Étoile', 'Charles de Gaulle–Étoile', ['Charles de Gaulle–Étoile'])
seg('2', 'Charles de Gaulle–Étoile', 'Porte Dauphine', [at('Charles de Gaulle–Étoile', 829.6, 2073.6), cs('Victor Hugo', 675.3, 2227.9, 8.8), 'Porte Dauphine'])
# 奥德翁：4 号线的直角拐点落在站里
cap('Odéon', 1728.3, 2761.0, 90, PAIR)
seg('4', 'Saint-Michel', 'Saint-Germain-des-Prés', ['Saint-Michel', atr('Odéon', 1728.3, 2752.2, 8.8), 'Saint-Germain-des-Prés'])
seg('10', 'Odéon', 'Maubert–Mutualité', [at('Odéon', 1728.3, 2769.8), cs('Cluny–La Sorbonne', 1816.4, 2769.8), 'Maubert–Mutualité'])
# 其余单线车站：拐点直接落到站上
seg('4', 'Simplon', 'Marcadet–Poissonniers', ['Simplon', dict(s='Marcadet–Poissonniers', r=21.3)]); pos('Porte de Clignancourt', 1789.6, 1377.2); pos('Simplon', 1840.6, 1428.2)
seg('4', 'Réaumur–Sébastopol', 'Étienne Marcel', [at('Réaumur–Sébastopol', 1953.4, 2307.2), cs('Étienne Marcel', 1829.6, 2307.2, 10)])
seg('4', 'Alésia', "Porte d'Orléans", ['Alésia', cs("Porte d'Orléans", 1650.2, 3471.3)])
seg('5', 'Saint-Marcel', 'Campo-Formio', [cs('Saint-Marcel', 2243.8, 3131.1), 'Campo-Formio'])
seg('6', 'Daumesnil', 'Nation', ['Daumesnil', cs('Bel-Air', 2801.8, 2912.3), 'Picpus', 'Nation'])
seg('7', "Fort d'Aubervilliers", 'Aubervilliers–Pantin–Quatre Chemins', [cs("Fort d'Aubervilliers", 2728.4, 1251.5), 'Aubervilliers–Pantin–Quatre Chemins'])
seg('7', 'Poissonnière', 'Cadet', ['Poissonnière', cs('Cadet', 1772.2, 1857.8)])
seg('7', 'Pont Marie', 'Jussieu', ['Pont Marie', cs('Sully–Morland', 2098.4, 2694.4), 'Jussieu'])
pos("Porte d'Italie", 2215.0, 3513.8)
seg('7', 'Maison Blanche', "Porte d'Italie", [dict(s='Maison Blanche', r=21.3), [2159.8, 3513.8, 21.3], "Porte d'Italie"])
seg('8', 'Maisons-Alfort–Stade', 'Michel Bizot', [cs('Maisons-Alfort–Stade', 3035.3, 3506.9), 'École Vétérinaire de Maisons-Alfort', 'Charenton–Écoles', cs('Liberté', 2834.4, 3306.0), 'Porte de Charenton', cs('Porte Dorée', 2834.4, 3096.4), 'Michel Bizot'])
pos('Porte de Charenton', 2834.4, 3201.2)
seg('8', 'La Tour-Maubourg', 'École Militaire', ['La Tour-Maubourg', cs('École Militaire', 930.8, 2713.0)])
seg('9', 'Marcel Sembat', 'Porte de Saint-Cloud', ['Marcel Sembat', cs('Porte de Saint-Cloud', 437.5, 3302.9)])
seg('9', 'La Muette', 'Rue de la Pompe', ['La Muette', cs('Rue de la Pompe', 437.5, 2452.6, 8.8)])
seg('9', 'Saint-Augustin', 'Havre–Caumartin', [cs('Saint-Augustin', 1274.3, 2029.9, 8.8), [1340.1, 2095.7, 21.3], 'Havre–Caumartin'])
pos('Boulogne–Jean Jaurès', 296.5, 3109.0)
seg('10', 'Boulogne–Jean Jaurès', 'Michel-Ange–Molitor', [dict(s='Boulogne–Jean Jaurès', r=21.3), at('Michel-Ange–Molitor', 437.5, 3109.1)])
L('10')['branches'][0]['path'] = ['Boulogne–Jean Jaurès', "Porte d'Auteuil", [389.0, 3016.5, 21.3], 'Michel-Ange–Auteuil', "Église d'Auteuil", 'Javel–André Citroën']
seg('10', 'Javel–André Citroën', 'La Motte-Picquet–Grenelle', ['Javel–André Citroën', cs('Charles Michels', 767.8, 3016.5), cs('Avenue Émile Zola', 825.1, 2959.2), 'La Motte-Picquet–Grenelle'])
pos('Mairie des Lilas'); pos('Serge Gainsbourg')
seg('11', 'Porte des Lilas', 'Romainville–Carnot', [dict(s='Porte des Lilas', r=21.3), 'Mairie des Lilas', 'Serge Gainsbourg', [3157.5, 1775.5, 21.3], 'Romainville–Carnot'])
pos("Mairie d'Aubervilliers", 2445.0, 1292.4)
seg('12', "Mairie d'Aubervilliers", 'Aimé Césaire', ["Mairie d'Aubervilliers", 'Aimé Césaire'])
seg('12', 'Marx Dormoy', 'Marcadet–Poissonniers', [cs('Marx Dormoy', 2173.3, 1479.0, 10), 'Marcadet–Poissonniers'])
seg('12', 'Jules Joffrin', 'Abbesses', ['Jules Joffrin', cs('Lamarck–Caulaincourt', 1694.5, 1479.0, 10), 'Abbesses'])
seg('12', 'Saint-Georges', "Trinité–d'Estienne d'Orves", ['Saint-Georges', cs('Notre-Dame-de-Lorette', 1694.6, 1897.4, 10), cs("Trinité–d'Estienne d'Orves", round(SLC[0] + SLC[1] - 1897.4, 1), 1897.4)])
p = L('12')['path']; k = next(i for i, it in enumerate(p) if sid(it) == "Trinité–d'Estienne d'Orves"); assert isinstance(p[k + 1], list); del p[k + 1]
seg('12', 'Concorde', 'Solférino', [at('Concorde', 1171.2, 2406.5), cs('Assemblée Nationale', 1171.2, 2574.4), 'Solférino'])
seg('12', 'Rennes', 'Notre-Dame-des-Champs', [cs('Rennes', 1499.2, 2902.4), 'Notre-Dame-des-Champs'])
seg('13', 'Garibaldi', 'Porte de Saint-Ouen', ['Garibaldi', cs('Porte de Saint-Ouen', 1345.0, 1329.1)])
pos('La Fourche', 1345.0, 1534.8)
L('13')['branches'][0]['path'] = ['Les Courtilles', cs('Les Agnettes', 897.4, 1087.2), 'Gabriel Péri', 'Mairie de Clichy', 'Porte de Clichy', 'Brochant', 'La Fourche']
pos('Saint-Denis–Pleyel', 1673.4, 1167.2)
seg('14', 'Saint-Denis–Pleyel', 'Mairie de Saint-Ouen', ['Saint-Denis–Pleyel', at('Mairie de Saint-Ouen', 1507.6, 1167.2)])
pos('Gambetta', 2816.9, 2271.9); pos('Pelleport')
seg('3bis', 'Pelleport', 'Gambetta', ['Pelleport', 'Gambetta']); L('3bis')['badges'] = [dict(x=2905.0, y=2222.0)]


# ════ 第三遍 ════
seg('12', 'Madeleine', 'Madeleine', [at('Madeleine', 1171.3, 2287.4)])
# 斯大林格勒—饶勒斯—路易·布朗：7bis 从路易·布朗一条横线穿过饶勒斯；路易·布朗是 7 号线拐弯、7bis 起点的那一个点；
# 饶勒斯里 2 号线拐向正南、5 号线拐向东北、7bis 横穿，三件事都在站内完成
JP2 = (2434.35, 1726.75); JP5 = (2421.9, 1739.2); JM = ((JP2[0] + JP5[0]) / 2, (JP2[1] + JP5[1]) / 2)
cap('Jaurès', round(JM[0], 2), round(JM[1], 2), -45, PAIR, label=dict(pos='SE'))
cap('Louis Blanc', 2345.85, round(JM[1], 2), label=dict(prefer='W')); pos('Château-Landon')
seg('2', 'Jaurès', 'Jaurès', [atr('Jaurès', *JP2)]); seg('5', 'Jaurès', 'Jaurès', [atr('Jaurès', *JP5, 8.8)])
seg('7', 'Stalingrad', "Gare de l'Est", ['Stalingrad', dict(s='Louis Blanc', r=21.3), 'Château-Landon', [round(2345.85 + JM[1] - 1857.8, 2), 1857.8, 21.3], "Gare de l'Est"])
seg('7bis', 'Louis Blanc', 'Buttes Chaumont', ['Louis Blanc', 'Jaurès', cs('Bolivar', 2512.0, round(JM[1], 2)), cs('Buttes Chaumont', round(2512.0 + 1813.7 - JM[1], 2), 1813.7)])
L('7bis')['badges'] = [dict(x=2362.0, y=round(JM[1] + 22, 1)), dict(at='end')]


# ════ 第四遍：逐个拐点重新设计。每个拐先问有没有必要；留下的尽量落在站上 ════
def X2(k, sm): return ((sm - k) / 2, (sm + k) / 2)            # 西北—东南斜线 y=x+k 与 东北—西南斜线 x+y=sm 的交点
def P(name): return (ST[name]['x'], ST[name]['y'])
def rp(a, n=1): return [round(v, n) for v in a]
def setpath(name, items): L(name)['path'] = items

# ── 1 号线：西段整体平移 23px，让拐点正好落在协和；东端从民族站一条横线到万塞讷城堡；勒伊-狄德罗到民族沿同一条斜线直接进站 ──
K1 = 2452.6 - 1180.0; S2 = 1345.0 + 1641.9; K3 = 706.7; K14 = 2435.0 - 1829.6
for n in ['Argentine', 'Porte Maillot', 'Les Sablons', 'Pont de Neuilly', 'Esplanade de La Défense', 'La Défense', 'George V']: ST[n]['x'] = round(ST[n]['x'] - (K1 - 1244.0) / 2, 1); ST[n]['y'] = round(ST[n]['y'] + (K1 - 1244.0) / 2, 1)
ETO = X2(K1, S2); E6 = (ETO[0] + 12.45, ETO[1] + 12.45)
cap('Charles de Gaulle–Étoile', *rp(((ETO[0] + E6[0]) / 2, (ETO[1] + E6[1]) / 2), 2), 45, PAIR)
FDR = X2(K1, 3304.2); pos('Franklin D. Roosevelt', *rp(FDR)); pos('Champs-Élysées–Clemenceau', 1101.0, round(1101.0 + K1, 1)); pos('Alma–Marceau'); pos('Saint-Philippe du Roule')
cap('Concorde', 1180.0, 2452.6, 0, PAIR); pos('Invalides', 1101.0, round(1189.1 + 2452.6 - 1101.0, 1)); pos('La Tour-Maubourg')
V1 = X2(K14 - 24.9, 5507.0); REU = X2(262.0, 5507.0); pos('Reuilly–Diderot', *rp(REU)); pos('Montgallet')
LY1 = (V1[0] - 68.0, V1[1] - 68.0); LY14 = (LY1[0] - 12.45, LY1[1] + 12.45)
cap('Gare de Lyon', *rp(((LY1[0] + LY14[0]) / 2, (LY1[1] + LY14[1]) / 2), 2), -45, PAIR, label=dict(dx=42, dy=-112, anchor='start'), iconAt=dict(dx=2, dy=-100))
for n, x in [('Porte de Vincennes', 2895.0), ('Saint-Mandé', 2985.0), ('Bérault', 3075.0), ('Château de Vincennes', 3165.0)]: pos(n, x, 2705.2, label=None)
ST['Château de Vincennes']['label'] = dict(prefer='S')
setpath('1', ['Château de Vincennes', 'Bérault', 'Saint-Mandé', 'Porte de Vincennes', dict(s='Nation', r=21.3), 'Reuilly–Diderot', rp(V1) + [8.8], at('Gare de Lyon', *LY1), [2340.7, round(2340.7 + K14 - 24.9, 1), 21.3], [2340.7, 2718.7, 21.3],
    at('Bastille', 2237.9, 2615.9), cs('Saint-Paul', 2074.6, 2452.6), 'Hôtel de Ville', at('Châtelet', 1829.8, 2452.6), 'Louvre–Rivoli', at('Palais Royal–Musée du Louvre', 1465.0, 2452.6), 'Tuileries', dict(s='Concorde', r=21.3),
    'Champs-Élysées–Clemenceau', 'Franklin D. Roosevelt', 'George V', 'Charles de Gaulle–Étoile', 'Argentine', 'Porte Maillot', 'Les Sablons', 'Pont de Neuilly', 'Esplanade de La Défense', 'La Défense'])

# ── 2 号线：民族到拉雪兹神父一条竖线（去掉向西的 89px 错位）；向西南的拐点落在克利希广场；维克多·雨果在回头弯的尖上 ──
for n in ['Avron', 'Alexandre Dumas', 'Philippe Auguste', 'Ménilmontant', 'Couronnes', 'Colonel Fabien', 'Anvers', 'Monceau', 'Courcelles', 'Ternes']: pos(n)
pos('Père Lachaise', 2801.8, 2271.9); BEL = X2(2271.9 - 2801.8, 4427.6); pos('Belleville', *rp(BEL, 2))
JP2 = (BEL[0], BEL[0] - 707.6); JP5 = (JP2[0] - 12.45, JP2[1] + 12.45); JM = ((JP2[0] + JP5[0]) / 2, (JP2[1] + JP5[1]) / 2)
cap('Jaurès', *rp(JM, 2), -45, PAIR, label=dict(pos='SE')); cap('Louis Blanc', 2345.85, round(JM[1], 2), label=dict(prefer='W'))
pos('La Chapelle', 2262.0, 1641.9); VIL = X2(K3, S2); pos('Villiers', *rp(VIL)); pos('Rome', 1290.0, round(S2 - 1290.0, 1))
VH = (ETO[0] - 110.0, ETO[1] + 110.0)
setpath('2', ['Nation', 'Avron', 'Alexandre Dumas', 'Philippe Auguste', dict(s='Père Lachaise', r=21.3), 'Ménilmontant', 'Couronnes', dict(s='Belleville', r=21.3), 'Colonel Fabien', atr('Jaurès', *JP2), atr('Stalingrad', 2349.5, 1641.9),
    'La Chapelle', 'Barbès–Rochechouart', 'Anvers', 'Pigalle', 'Blanche', dict(s='Place de Clichy', r=21.3), 'Rome', 'Villiers', 'Monceau', 'Courcelles', 'Ternes', at('Charles de Gaulle–Étoile', *ETO), cs('Victor Hugo', *rp(VH), 8.8), 'Porte Dauphine'])
pos('Porte Dauphine', round(VH[0] - 95, 1), round(VH[1] - 95, 1)); L('2')['badges'] = [dict(x=2832.0, y=2622.0), dict(at='end')]

# ── 3 号线：五个拐点全部落在站上（证券交易所、工艺美术馆、共和、帕尔芒捷、圣莫尔路）；3bis 直接斜着进甘必大 ──
pos('Bourse', 1582.8, 2289.5); pos('Quatre-Septembre'); pos('Sentier', 1705.0, 2289.5); pos('Temple'); pos('Europe')
cap('Arts et Métiers', 2119.35, 2295.75, 45, PAIR); pos('Gambetta', 2905.0, 2271.9); pos('Saint-Fargeau', 3017.9, 2159.0); pos('Pelleport')
seg('3', 'Villiers', 'Rue Saint-Maur', ['Villiers', 'Europe', 'Saint-Lazare', 'Havre–Caumartin', 'Opéra', 'Quatre-Septembre', dict(s='Bourse', r=21.3), 'Sentier', 'Réaumur–Sébastopol', atr('Arts et Métiers', 2113.1, 2289.5), 'Temple',
    atr('République', REP[0] - 12.5, REP[1] - 12.5), cs('Parmentier', 2468.45, 2153.05), cs('Rue Saint-Maur', 2587.4, 2271.9)])
seg('11', 'Arts et Métiers', 'Arts et Métiers', [at('Arts et Métiers', 2125.6, 2302.0)])
setpath('3bis', ['Porte des Lilas', dict(s='Saint-Fargeau', r=21.3), 'Pelleport', 'Gambetta']); L('3bis')['badges'] = [dict(x=2975.0, y=2238.0)]

# ── 4 号线：克利尼昂库尔门到巴黎东站一条竖线（原来三个拐）；东站到沙特莱一条斜线接一条竖线（原来四个拐）；
#    沙特莱到蒙帕纳斯一条斜线接一条竖线（原来四个拐）；当费尔以南一条竖线到底（原来两个拐）──
for n, y in [('Porte de Clignancourt', 1335.0), ('Simplon', 1407.0), ('Marcadet–Poissonniers', 1479.0), ('Château Rouge', 1560.0)]: ST[n]['x'], ST[n]['y'] = 2155.6, y
cap('Barbès–Rochechouart', 2155.6, 1641.9, label=dict(prefer='NW')); pos("Château d'Eau")
STR = (4017.8 - 2104.5, 2104.5); ST['Strasbourg–Saint-Denis']['x'] = round(STR[0], 1); ST['Bonne Nouvelle']['x'] = 1823.0; ST['Grands Boulevards']['x'] = 1732.0
cap('Réaumur–Sébastopol', 1829.6, 2289.5, label=dict(prefer='NE')); pos('Étienne Marcel', 1829.6, 2340.0)
S4 = 4360.0; pos('Cité', 1787.0, S4 - 1787.0); pos('Saint-Michel', 1702.0, S4 - 1702.0); cap('Odéon', S4 - 2769.8, 2769.8, label=dict(prefer='NE')); pos('Mabillon', 1520.0, 2769.8)
pos('Saint-Sulpice', 1516.8, 2912.0); pos('Saint-Placide', 1516.8, 2995.0)
for n, y in [('Mouton-Duvernet', 3290.0), ('Alésia', 3385.0), ("Porte d'Orléans", 3480.0), ('Mairie de Montrouge', 3560.0), ('Barbara', 3640.0), ('Bagneux–Lucie Aubrac', 3717.0)]: pos(n, 1754.7, y)
setpath('4', ['Porte de Clignancourt', 'Simplon', 'Marcadet–Poissonniers', 'Château Rouge', 'Barbès–Rochechouart', at('Gare du Nord', 2155.6, 1721.2), atr("Gare de l'Est", 2155.6, 1857.8), "Château d'Eau", at('Strasbourg–Saint-Denis', *STR),
    [1829.6, round(4017.8 - 1829.6, 1), 21.3], 'Réaumur–Sébastopol', 'Étienne Marcel', 'Les Halles', at('Châtelet', 1829.6, 2461.4), [1829.6, S4 - 1829.6, 21.3], 'Cité', 'Saint-Michel', 'Odéon', cs('Saint-Germain-des-Prés', 1516.8, S4 - 1516.8),
    'Saint-Sulpice', 'Saint-Placide', at('Montparnasse–Bienvenüe', 1516.8, 3082.6), 'Vavin', [1669.5, 3082.6, 21.3], at('Raspail', 1710.7, 3123.8), [1754.7, 3167.8, 21.3], at('Denfert-Rochereau', 1754.7, 3194.5),
    'Mouton-Duvernet', 'Alésia', "Porte d'Orléans", 'Mairie de Montrouge', 'Barbara', 'Bagneux–Lucie Aubrac'])
seg('2', 'Barbès–Rochechouart', 'Barbès–Rochechouart', ['Barbès–Rochechouart']); seg('3', 'Réaumur–Sébastopol', 'Réaumur–Sébastopol', ['Réaumur–Sébastopol'])
seg('10', 'Mabillon', 'Maubert–Mutualité', ['Mabillon', 'Odéon', cs('Cluny–La Sorbonne', 1816.4, 2769.8), 'Maubert–Mutualité'])

# ── 5 号线：庞坦一带两个拐落在奥什、乌尔克；北站前改成斜着并进 4 号线，拐点落在北站；其余拐点落在邦塞尔让、里夏尔-勒努瓦、坎波福尔米奥 ──
O5 = (JP2[0] + JP2[1] - 1593.5, 1593.5); pos('Porte de Pantin')
seg('5', 'Église de Pantin', 'République', ['Église de Pantin', cs('Hoche', 2904.5, 1593.5), 'Porte de Pantin', cs('Ourcq', *rp(O5)), 'Laumière', atr('Jaurès', *JP5, 8.8), atr('Stalingrad', 2342.2, 1659.5), [2235.0, 1659.5, 21.3],
    atr('Gare du Nord', 2173.3, 1721.2), at("Gare de l'Est", 2173.3, 1857.8), cs('Jacques Bonsergent', 2173.3, 2051.8), at('République', REP[0] + 12.5, REP[1] - 12.5)])
seg('5', 'Oberkampf', 'Bréguet–Sabin', [at('Oberkampf', 2342.4, 2220.9), cs('Richard-Lenoir', 2468.4, 2346.9, 8.8), 'Bréguet–Sabin'])
seg('5', 'Saint-Marcel', "Place d'Italie", [cs('Saint-Marcel', 2243.8, 3131.1), cs('Campo-Formio', 2116.0, 3258.9), at("Place d'Italie", 2116.0, 3307.6)])

# ── 6 号线：拐点落在布瓦西耶尔、帕西、塞夫尔-勒古布、冰库、骑士、贝莱尔；两处与 4 号线并排一起拐的留在站间 ──
pos('Kléber'); pos('Corvisart', 1990.0, 3311.7); pos('Nationale', 2255.0, 3311.7); pos('Quai de la Gare'); pos('Dugommier'); BER = X2(K14, 5714.1); pos('Bercy', *rp(BER))
seg('6', 'Charles de Gaulle–Étoile', 'Trocadéro', [at('Charles de Gaulle–Étoile', *E6), 'Kléber', cs('Boissière', 613.6, round(E6[0] + E6[1] - 613.6, 1)), at('Trocadéro', 613.7, 2453.0)])
seg('6', 'Cambronne', 'Pasteur', ['Cambronne', cs('Sèvres–Lecourbe', 1071.8, 3100.2), 'Pasteur'])
seg('6', 'Saint-Jacques', 'Quai de la Gare', ['Saint-Jacques', cs('Glacière', 1873.7, 3311.7), 'Corvisart', at("Place d'Italie", 2107.6, 3311.7), 'Nationale', cs('Chevaleret', 2402.3, 3311.7), 'Quai de la Gare'])
L('6')['badges'] = [dict(x=round(E6[0] + 6, 1), y=round(E6[1] + 30, 1)), dict(x=2758.0, y=2800.0)]

# ── 7 号线：拐点落在朗东堡、沙特莱、叙利-莫尔朗；白楼以南主线一条斜线到伊夫里市政厅（原来三个拐）──
CL = (2345.85 - (1857.8 - JM[1]), 1857.8); pos('Pont Marie')
seg('7', 'Stalingrad', "Gare de l'Est", ['Stalingrad', dict(s='Louis Blanc', r=21.3), cs('Château-Landon', *rp(CL, 2)), "Gare de l'Est"])
K7 = K14 + 24.9; seg('7', 'Châtelet', 'Jussieu', [atr('Châtelet', round(2470.2 - K7, 1), 2470.2), 'Pont Marie', cs('Sully–Morland', 2098.4, round(2098.4 + K7, 1)), 'Jussieu'])
MB = P('Maison Blanche'); names7 = ["Porte d'Italie", 'Porte de Choisy', "Porte d'Ivry", 'Pierre et Marie Curie', "Mairie d'Ivry"]
for k, n in enumerate(names7): pos(n, round(MB[0] + 50.0 * (k + 1), 1), round(MB[1] + 50.0 * (k + 1), 1))
seg('7', 'Maison Blanche', "Mairie d'Ivry", [dict(s='Maison Blanche', r=21.3)] + names7)
seg('7bis', 'Louis Blanc', 'Buttes Chaumont', ['Louis Blanc', 'Jaurès', cs('Bolivar', 2550.0, round(JM[1], 2)), cs('Buttes Chaumont', round(2550.0 + 1813.7 - JM[1], 2), 1813.7)])
L('7bis')['badges'] = [dict(x=2362.0, y=round(JM[1] + 22, 1)), dict(at='end')]

# ── 8 号线：拐点落在费代尔布-沙利尼、勒杜-罗兰、十字架之女、协和、军校、费利克斯·福尔 ──
EM = (930.8, 1189.1 + 2452.6 - 930.8)
seg('8', 'Daumesnil', 'Filles du Calvaire', ['Daumesnil', 'Montgallet', 'Reuilly–Diderot', cs('Faidherbe–Chaligny', 2448.6, 2710.4), cs('Ledru-Rollin', 2356.1, 2710.4), at('Bastille', 2249.7, 2603.9), [2226.2, 2580.4, 21.3],
    'Chemin Vert', 'Saint-Sébastien–Froissart', cs('Filles du Calvaire', 2226.2, 2226.3)])
seg('8', 'Filles du Calvaire', 'République', [dict(s='Filles du Calvaire', r=21.2), atr('République', 2262.1, 2190.4, 8.8)])
seg('8', 'Strasbourg–Saint-Denis', 'Strasbourg–Saint-Denis', [at('Strasbourg–Saint-Denis', STR[0], 2113.3)]); seg('9', 'Strasbourg–Saint-Denis', 'Strasbourg–Saint-Denis', [at('Strasbourg–Saint-Denis', STR[0], 2095.7)])
seg('8', 'Madeleine', 'Boucicaut', [atr('Madeleine', 1189.1, 2304.9, 8.8), atr('Concorde', 1189.1, 2452.6), 'Invalides', 'La Tour-Maubourg', cs('École Militaire', *rp(EM)), 'La Motte-Picquet–Grenelle', 'Commerce', cs('Félix Faure', 930.8, 3197.2), 'Boucicaut'])
seg('12', 'Concorde', 'Concorde', [at('Concorde', 1171.2, 2452.6)]); seg('13', 'Invalides', 'Invalides', ['Invalides'])

# ── 9 号线：拐点落在耶拿（原来在站间）、圣奥古斯丁 ──
seg('9', 'Trocadéro', 'Miromesnil', ['Trocadéro', cs('Iéna', 851.6, 2452.6), 'Alma–Marceau', 'Franklin D. Roosevelt', 'Saint-Philippe du Roule', at('Miromesnil', 1202.5, 2099.8)])

# ── 10 号线：拐点落在沙尔东-拉加什、雅韦勒（支线也在这里并入）、勒穆瓦纳枢机 ──
pos('Mirabeau'); pos('Maubert–Mutualité')
seg('10', 'Michel-Ange–Molitor', 'Charles Michels', [at('Michel-Ange–Molitor', 437.5, 3109.1), cs('Chardon-Lagache', 551.9, 3109.0), 'Mirabeau', cs('Javel–André Citroën', 644.5, 3016.5), cs('Charles Michels', 767.8, 3016.5)])
L('10')['branches'][0]['path'] = ['Boulogne–Jean Jaurès', "Porte d'Auteuil", [389.0, 3016.5, 21.3], 'Michel-Ange–Auteuil', "Église d'Auteuil", 'Javel–André Citroën']
seg('10', 'Maubert–Mutualité', 'Jussieu', ['Maubert–Mutualité', cs('Cardinal Lemoine', 2022.4, 2975.8), 'Jussieu'])

# ── 11 号线：拐点落在莱利拉门、塞吉·甘斯柏；美丽城之后那个留在站间（比利牛斯离得开一点）──
pos('Pyrénées', 2605.0, 1915.1); pos('Jourdain', 2715.0, 1915.1); pos('Mairie des Lilas')
seg('11', 'Porte des Lilas', 'Romainville–Carnot', [dict(s='Porte des Lilas', r=21.3), 'Mairie des Lilas', cs('Serge Gainsbourg', 3157.5, 1775.5), 'Romainville–Carnot'])

# ── 12 号线：拐点落在人民阵线、马克思·多尔穆瓦、拉马克、洛雷特圣母院、圣三一、国民议会、雷恩、蒙帕纳斯、法尔吉埃 ──
pos("Mairie d'Aubervilliers", 2440.0, 1292.4); pos('Aimé Césaire', 2350.0, 1292.4); pos('Porte de la Chapelle', 2260.0, 1385.0); pos('Jules Joffrin', 1925.0, 1479.0)
seg('12', "Mairie d'Aubervilliers", 'Jules Joffrin', ["Mairie d'Aubervilliers", 'Aimé Césaire', cs('Front Populaire', 2260.0, 1292.4, 10), 'Porte de la Chapelle', cs('Marx Dormoy', 2260.0, 1479.0, 10), 'Marcadet–Poissonniers', 'Jules Joffrin'])
seg('12', 'Montparnasse–Bienvenüe', 'Pasteur', [at('Montparnasse–Bienvenüe', 1499.2, 3065.4), cs('Falguière', 1344.6, 3065.4), at('Pasteur', 1309.6, 3100.6)]); ST['Falguière']['label'] = dict(prefer='NW')

# ── 13 号线：北段从圣但尼大学到圣旺门拉成一条斜线（原来中间横着走 303px，两个拐）；拐点落在瓦雷纳、愉悦 ──
for n, x in [('Garibaldi', 1426.4), ('Mairie de Saint-Ouen', 1506.8), ('Carrefour Pleyel', 1593.7), ('Saint-Denis–Porte de Paris', 1672.0), ('Basilique de Saint-Denis', 1745.0), ('Saint-Denis–Université', 1818.0)]: ST[n]['x'], ST[n]['y'] = x, round(2674.1 - x, 1)
seg('13', 'Saint-Denis–Université', 'Porte de Saint-Ouen', ['Saint-Denis–Université', 'Basilique de Saint-Denis', 'Saint-Denis–Porte de Paris', 'Carrefour Pleyel', 'Mairie de Saint-Ouen', 'Garibaldi', dict(s='Porte de Saint-Ouen', r=21.3)])
seg('13', 'Invalides', 'Saint-François-Xavier', ['Invalides', cs('Varenne', 1101.0, 2794.6), 'Saint-François-Xavier'])
seg('13', 'Montparnasse–Bienvenüe', 'Pernety', [at('Montparnasse–Bienvenüe', 1516.8, 3082.6), cs('Gaîté', 1516.8, 3228.0), 'Pernety'])

# ── 14 号线：金字塔到里昂车站一条斜线直穿沙特莱（原来在沙特莱前后各拐一次）；其余拐点落在圣旺、卡迪内桥、圣埃米利永庭院、密特朗图书馆、奥林匹亚德、比塞特尔医院 ──
CSE = X2(K14, 5875.0)
for n, y in [('Villejuif–Gustave Roussy', 3668.0), ("L'Haÿ-les-Roses", 3751.0), ('Chevilly-Larue', 3834.0), ('Thiais–Orly', 3917.0), ("Aéroport d'Orly", 4000.0)]: pos(n, 1964.9, y)
setpath('14', ['Saint-Denis–Pleyel', at('Mairie de Saint-Ouen', 1506.8, 1167.2), cs('Saint-Ouen', 1201.4, 1167.2, 10), at('Porte de Clichy', 1201.4, 1391.2), cs('Pont Cardinet', 1201.4, 1740.0),
    [round(SLM[0], 2), round(1740.0 + SLM[0] - 1201.4, 1), 21.3], at('Saint-Lazare', *SLM), [round(SLM[0], 2), round(3378.8 - SLM[0], 1), 21.3], [1189.1, 2189.7, 21.3], atr('Madeleine', 1189.1, 2304.9, 8.8), 'Pyramides',
    [round(2305.0 - K14, 1), 2305.0, 21.3], at('Châtelet', 1829.6, 2435.0), at('Gare de Lyon', *LY14), 'Bercy', cs('Cour Saint-Émilion', *rp(CSE), 8.8), cs('Bibliothèque François Mitterrand', 2476.8, 3398.2), cs('Olympiades', 2152.6, 3398.2),
    'Maison Blanche', cs('Hôpital Bicêtre', 1964.9, 3585.9), 'Villejuif–Gustave Roussy', "L'Haÿ-les-Roses", 'Chevilly-Larue', 'Thiais–Orly', "Aéroport d'Orly"])
seg('6', 'Bercy', 'Bercy', ['Bercy'])


# ════ 第五遍：站名收尾 ════
# 7 号线主线在白楼以南保留一段横线：一条斜线到底的话，支线各站的站名就没地方放了；两个拐点落在意大利门、伊夫里门
pos("Porte d'Italie", 2159.8, 3513.8); pos('Porte de Choisy', 2312.0, 3513.8); pos("Porte d'Ivry", 2464.7, 3513.8); pos('Pierre et Marie Curie', 2509.0, 3558.1); pos("Mairie d'Ivry", 2553.4, 3602.5)
seg('7', 'Maison Blanche', "Mairie d'Ivry", [dict(s='Maison Blanche', r=21.3), dict(s="Porte d'Italie", r=21.3), 'Porte de Choisy', dict(s="Porte d'Ivry", r=21.3), 'Pierre et Marie Curie', "Mairie d'Ivry"])
for n, p_ in [('La Chapelle', 'N'), ('Château-Landon', 'S'), ('Saint-Philippe du Roule', 'NW'), ('Filles du Calvaire', 'W'), ('Kléber', 'SE'), ('Montgallet', 'W'), ('Charles Michels', 'NW'), ('Champs-Élysées–Clemenceau', 'SW')]: ST[n]['label'] = dict(prefer=p_)
for n in ['Mouton-Duvernet', 'Alésia', "Porte d'Orléans", 'Mairie de Montrouge', 'Barbara', 'Bagneux–Lucie Aubrac']: ST[n]['label'] = dict(prefer='W')


pos('La Chapelle', 2250.0, 1641.9, label=dict(pos='N')); ST['Stalingrad']['label'] = dict(dx=-14, dy=26, anchor='end')
ST['République']['label'] = dict(dx=66, dy=-58, anchor='start'); ST['Goncourt']['label'] = dict(prefer='NW'); L('11')['badges'] = [dict(x=1832.0, y=2516.0), dict(at='end')]
# 圣奥古斯丁的尖顶再向西南退 12px，离圣拉扎尔的圆远一点（9 号线在这里不停圣拉扎尔）
seg('9', 'Saint-Augustin', 'Havre–Caumartin', [cs('Saint-Augustin', 1262.3, 2041.9, 8.8), [1316.1, 2095.7, 21.3], 'Havre–Caumartin'])


# ════ 第七遍 ════
# ── 马德莱娜：上、下、右各只有两条线，收成两列——8 号线在上面一行、14 号线在下面一行，两条线都在右边那一列拐弯，交叉藏在圆里 ──
pos('Madeleine', 1180.2, 2296.15, kind='hub', r=26, w=None, h=None, angle=None); pos('Pyramides', 1465.0, 2304.9)
seg('12', 'Madeleine', 'Madeleine', [at('Madeleine', 1171.3, 2296.15)]); seg('8', 'Madeleine', 'Madeleine', [atr('Madeleine', 1189.1, 2287.4, 8.8)])
seg('14', 'Madeleine', 'Châtelet', [atr('Madeleine', 1189.1, 2304.9, 8.8), 'Pyramides', [round(2304.9 - K14, 1), 2304.9, 21.3], at('Châtelet', 1829.6, 2435.0)])
# ── 蒙帕纳斯：胶囊加宽，把从北边下来的 12 号线整个罩进去 ──
cap('Montparnasse–Bienvenüe', 1508.0, 3082.8, 90, 80.0, 50)

# ── 共和：9 号线从西边一条横线直接进站再折向东南（不在站前先折）；8 号线贴着 9 号线进站后直着向南；5 号线沿斜线直穿；11 号线斜穿 ──
R = (4427.6 - 2095.7, 2095.7); RC = (2319.5, 2095.7); R9 = (2307.0, 2095.7); K9 = R9[1] - R9[0]; K5 = R[1] - R[0]
pos('République', *RC, kind='hub', r=26, w=None, h=None, angle=None, label=dict(dx=-34, dy=-40, anchor='end'))
NAT = X2(K9, 5507.0); pos('Nation', *rp(NAT, 2), label=dict(dx=-34, dy=30, anchor='end'))
for n in ['Saint-Ambroise', 'Voltaire', 'Charonne', 'Rue des Boulets', 'Buzenval', 'Maraîchers', 'Porte de Montreuil', 'Robespierre', 'Croix de Chavaux', 'Bréguet–Sabin', 'Temple', 'Goncourt', 'Picpus', 'Avron', 'Alexandre Dumas', 'Philippe Auguste',
          'Ménilmontant', 'Couronnes', 'Colonel Fabien', 'Laumière', 'Porte de Pantin', 'Pelleport', 'Mairie des Lilas', 'Télégraphe']: pos(n)
pos('Mairie de Montreuil', 3200.0, 2307.0)
O9 = (2420.0, 2420.0 + K9); O5 = (O9[0] + 12.45, O9[1] - 12.45); cap('Oberkampf', *rp(((O9[0] + O5[0]) / 2, (O9[1] + O5[1]) / 2), 2), -45, PAIR)
seg('9', 'Strasbourg–Saint-Denis', 'Mairie de Montreuil', [at('Strasbourg–Saint-Denis', STR[0], 2095.7), atr('République', *R9), at('Oberkampf', *O9), 'Saint-Ambroise', 'Voltaire', 'Charonne', 'Rue des Boulets',
    dict(s='Nation', r=8.8), 'Buzenval', 'Maraîchers', 'Porte de Montreuil', 'Robespierre', 'Croix de Chavaux', 'Mairie de Montreuil'])
RL = X2(K5, 4815.2)
seg('5', "Gare de l'Est", 'Bastille', [at("Gare de l'Est", 2173.3, 1857.8), cs('Jacques Bonsergent', 2173.3, round(2173.3 + K5, 1)), at('République', *R), at('Oberkampf', *O5), cs('Richard-Lenoir', *rp(RL), 8.8), 'Bréguet–Sabin',
    [2243.8, 2571.4, 21.3], at('Bastille', 2243.8, 2609.9)])
# 3 号线一进站就转正东，从圆心高度直着出去（东边这个方向没有别的线）
P3 = (4402.6 - R[1], R[1])
seg('3', 'Temple', 'Rue Saint-Maur', ['Temple', atr('République', *P3, 8.8), cs('Parmentier', 2493.5, R[1]), cs('Rue Saint-Maur', round(2493.5 + 2271.9 - R[1], 1), 2271.9)])
for n, y in [('Filles du Calvaire', 2200.0), ('Saint-Sébastien–Froissart', 2300.0), ('Chemin Vert', 2400.0)]: pos(n, 2319.5, y, label=dict(prefer='E'))
seg('8', 'Bastille', 'République', [atr('Bastille', 2249.7, 2603.9, 8.8), [2319.5, round(2249.7 + 2603.9 - 2319.5, 1), 21.3], 'Chemin Vert', 'Saint-Sébastien–Froissart', 'Filles du Calvaire', atr('République', 2319.5, 2113.3, 8.8)])
p = L('8')['path']; k = next(i for i, it in enumerate(p) if sid(it) == 'République'); assert isinstance(p[k + 1], list); del p[k + 1]

# ── 由共和东移带出来的一串：民族、2 号线东段、饶勒斯一片、11 号线东段、7bis 环线 ──
NX = NAT[0]; pos('Père Lachaise', round(NX, 2), 2271.9); BEL = X2(2271.9 - NX, 4427.6); Y11 = round(BEL[1], 1); pos('Belleville', *rp(BEL, 2), label=dict(prefer='W'))
# 饶勒斯：2 号线从斯大林格勒先横着向东、再转正南进站，5 号线西北进、东北出，7bis 横穿——六个方向各一条线，汇到一点
JX = BEL[0]; JY = JX - (2345.85 - 1659.5); pos('Jaurès', round(JX, 2), round(JY, 2), kind='hub', r=R, w=None, h=None, angle=None, label=dict(pos='SE'))
cap('Stalingrad', 2345.85, 1650.7, 90, PAIR); cap('Louis Blanc', 2345.85, round(JY, 2), label=dict(prefer='W'))
setpath('2', ['Nation', 'Avron', 'Alexandre Dumas', 'Philippe Auguste', dict(s='Père Lachaise', r=21.3), 'Ménilmontant', 'Couronnes', dict(s='Belleville', r=21.3), 'Colonel Fabien', 'Jaurès', [round(JX, 2), 1641.9, 21.3], at('Stalingrad', 2345.85, 1641.9),
    'La Chapelle', 'Barbès–Rochechouart', 'Anvers', 'Pigalle', 'Blanche', dict(s='Place de Clichy', r=21.3), 'Rome', 'Villiers', 'Monceau', 'Courcelles', 'Ternes', at('Charles de Gaulle–Étoile', *ETO), cs('Victor Hugo', *rp(VH), 8.8), 'Porte Dauphine'])
O5c = (JX + JY - 1593.5, 1593.5)
seg('5', 'Hoche', 'Gare du Nord', [dict(s='Hoche', r=21.3), 'Porte de Pantin', cs('Ourcq', *rp(O5c)), 'Laumière', dict(s='Jaurès', r=8.8), atr('Stalingrad', 2345.85, 1659.5), [2235.0, 1659.5, 21.3], atr('Gare du Nord', 2173.3, 1721.2)])
seg('7', 'Stalingrad', "Gare de l'Est", ['Stalingrad', dict(s='Louis Blanc', r=21.3), cs('Château-Landon', round(2345.85 - (1857.8 - JY), 2), 1857.8), "Gare de l'Est"])
p = L('7')['path']; k = next(i for i, it in enumerate(p) if sid(it) == 'Stalingrad'); assert isinstance(p[k - 1], list); p[k - 1] = [2345.85, 1633.95, 21.3]
HD = (Y11 - 17.6) - JY                                             # 7bis 环线（菱形）的半对角线：下顶点在节日广场，与 11 号线并排
pos('Botzaris', round(2823.5 - HD, 1), round(JY, 2)); pos('Danube', 2823.5, round(JY - HD, 1)); pos('Pré-Saint-Gervais', round(2823.5 + HD, 1), round(JY, 2))
pos('Bolivar', 2600.0, round(JY, 2)); pos('Buttes Chaumont', 2675.0, round(JY, 2)); cap('Place des Fêtes', 2823.5, round(Y11 - 8.8, 1), 90, PAIR)
setpath('7bis', ['Louis Blanc', 'Jaurès', 'Bolivar', 'Buttes Chaumont', dict(s='Botzaris', r=8.8), atr('Place des Fêtes', 2823.5, Y11 - 17.6, 8.8), 'Pré-Saint-Gervais'])
L('7bis')['branches'][0]['path'] = ['Botzaris', dict(s='Danube', r=8.8), 'Pré-Saint-Gervais']; L('7bis')['badges'] = [dict(x=2362.0, y=round(JY + 22, 1)), dict(at='end')]
pos('Pyrénées', 2605.0, Y11); pos('Jourdain', 2715.0, Y11); pos('Porte des Lilas', 3017.9, Y11); SG = (3017.9 + Y11 - 1775.5, 1775.5)
seg('11', 'République', 'Romainville–Carnot', [at('République', *R), 'Goncourt', dict(s='Belleville', r=21.3), 'Pyrénées', 'Jourdain', at('Place des Fêtes', 2823.5, Y11), 'Télégraphe', dict(s='Porte des Lilas', r=21.3), 'Mairie des Lilas',
    cs('Serge Gainsbourg', *rp(SG)), 'Romainville–Carnot'])
pos('Gambetta', 2960.0, 2271.9); pos('Porte de Bagnolet', 3050.0, 2271.9); pos('Gallieni', 3140.0, 2271.9); pos('Saint-Fargeau', 3017.9, round(2960.0 + 2271.9 - 3017.9, 1)); L('3bis')['badges'] = [dict(x=3030.0, y=2238.0)]
# 民族：位置随 9 号线移动，1、2、6 号线跟着对正
for n, x in [('Porte de Vincennes', 2945.0), ('Saint-Mandé', 3025.0), ('Bérault', 3105.0), ('Château de Vincennes', 3185.0)]: pos(n, x, round(NAT[1], 2))
seg('6', 'Daumesnil', 'Nation', ['Daumesnil', cs('Bel-Air', round(NX, 2), round(5714.1 - NX, 1)), 'Picpus', 'Nation'])
L('2')['badges'] = [dict(x=round(NX + 30, 1), y=round(NAT[1] - 84, 1)), dict(at='end')]; L('6')['badges'] = [L('6')['badges'][0], dict(x=round(NX - 44, 1), y=round(NAT[1] + 96, 1))]


# 金字塔以东 14 号线贴着 3 号线的横段走 120px：把两线间距对成标准的一格（17.6px）
Y3 = 2304.9 - 17.6; A3 = (4402.6 - Y3, Y3); A11 = (A3[0] + 12.5, A3[1] + 12.5)
pos('Bourse', round(Y3 - K3, 1), Y3); pos('Sentier', 1705.0, Y3); cap('Réaumur–Sébastopol', 1829.6, Y3, label=dict(prefer='NE')); cap('Arts et Métiers', *rp(((A3[0] + A11[0]) / 2, (A3[1] + A11[1]) / 2), 2), 45, PAIR)
seg('3', 'Quatre-Septembre', 'Temple', ['Quatre-Septembre', dict(s='Bourse', r=21.3), 'Sentier', 'Réaumur–Sébastopol', atr('Arts et Métiers', *A3), 'Temple'])
seg('11', 'Arts et Métiers', 'Arts et Métiers', [at('Arts et Métiers', *A11)])

key = B['furniture']['legend']['key']; i = next(i for i, k in enumerate(key) if k['kind'] == 'interchange'); key.insert(i + 1, dict(kind='hub', text='换乘枢纽'))
json.dump(B, open(out, 'w'), ensure_ascii=False, indent=1)
