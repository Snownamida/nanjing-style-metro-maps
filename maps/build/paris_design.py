"""巴黎图的手工走线：每个换乘站、每个拐点站的位置都是逐个定的，不是搜索出来的。
只写“定点”；两个定点之间的站在直线上匀开。坐标单位是像素，最后统一乘 SCALE、平移。
骨干：
  · 9 号线 米罗梅尼尔—共和 一条横线；8 号线从歌剧院斜着并进来，同行到共和才分开
  · 1 号线 香榭丽舍—圣保罗 一条横线，里昂车站—民族 一条斜线；2 号线 维利耶—拉沙佩勒 一条横线
  · 4 号线 马尔卡代—列奥米尔 一条竖线，沙特莱—蒙帕纳斯 一条斜线；7 号线 沙特莱—伊夫里 一条竖线
  · 10 号线 布洛涅—克吕尼 一条横线；11 号线 朗布托—美丽城 一条斜线
  · 13 号线 米罗梅尼尔—蒙帕纳斯、12 号线 圣拉扎尔—田野圣母院 各一条竖线；14 号线 金字塔—贝尔西 一条斜线
"""
SCALE = 1.04
HALF, DIAG = 8.8, 6.2             # 并排时每条线从正中让开的像素；并排的斜线让开后，对相邻横竖线中分位置的影响
E, F = HALF / SCALE, DIAG / SCALE
MPN = 'Montparnasse–Bienvenüe'
# 出线端口：枢纽旁边有并排的线时，单独出去的那条要落在左右两条邻线的正中，而不是死对圆心。(线, 枢纽, 下一站) → 相对圆心的像素
PORTS = {
    ('3', 'Saint-Lazare', 'Europe'): (HALF, 0), ('3', 'Saint-Lazare', 'Havre–Caumartin'): (HALF, 0),        # 南边 14 靠右，斜线跟着右移
    ('8', 'Madeleine', 'Opéra'): (HALF, 0),                                                                  # 14 从上面和右面来，8 号线走两者正中
    ('14', 'Châtelet', 'Pyramides'): (0, -HALF), ('14', 'Châtelet', 'Gare de Lyon'): (0, HALF), ('4', 'Châtelet', 'Cité'): (0, HALF),
    ('7bis', 'Jaurès', 'Louis Blanc'): (0, HALF), ('3', 'République', 'Parmentier'): (0, -DIAG),
    ('13', MPN, 'Duroc'): (DIAG, 0), ('12', MPN, 'Notre-Dame-des-Champs'): (0, -DIAG),
}

# ── 骨架上互相咬合的几个数 ──
CX = 1400 - E                     # 圣拉扎尔、马德莱娜、协和的圆心
R9, R3, R14, R1 = 1700, 1805, 2005, 2210          # 9 号线、3 号线、14 号线、1 号线的横轴
OP = 1600                         # 7 号线北段的竖轴（歌剧院）
X13 = CX - 95                     # 13 号线竖轴
HX = OP + (R1 - E) - R14          # 沙特莱、7 号线南段的竖轴
S4 = HX + R1 + E                  # 4 号线沙特莱—蒙帕纳斯：x+y
MP = (X13 - F, S4 - X13 + F)      # 蒙帕纳斯
D6 = MP[1] - MP[0]                # 6 号线特罗卡德罗—当费尔：y-x
FDR = (X13 - (R1 - R9) / 2, (R1 + R9) / 2)
KT = (D6 - (FDR[1] - FDR[0])) / 2
ET, TR = (FDR[0] - KT, FDR[1] - KT), (FDR[0] - KT, FDR[1] + KT)          # 星形广场、特罗卡德罗
KV = (3005 - sum(ET)) / 2
R2 = 1605 - KV                    # 2 号线横轴
PC = CX + KV                      # 克利希广场
S8 = CX + R1                      # 8 号线协和—巴拉尔：x+y
LM = ((S8 - D6) / 2, (S8 + D6) / 2)                                      # 拉莫特-皮凯
R10 = LM[1]                       # 10 号线横轴
J = 2715                          # 朱西厄
RP = 2175                         # 共和、巴士底、里昂车站
JX = 2245 + 1525 - (1430 + E)     # 饶勒斯
R11 = 3875 - JX                   # 11 号线东段横轴
RE = R9 - F                       # 3 号线共和以东
PLX = RE - (R11 - JX)             # 拉雪兹神父
D14 = R1 + E - HX                 # 14 号线沙特莱—贝尔西：y-x
GL = (RP, RP + D14)               # 里昂车站
RD = ((sum(GL) - 125) / 2, (sum(GL) + 125) / 2)                          # 勒伊-狄德罗
NA = ((sum(GL) + 475) / 2, (sum(GL) - 475) / 2)                          # 民族
BY = (2235, 2235 + D14)           # 贝尔西
SC = sum(BY) + 60                 # 14 号线圣埃米利永—奥利：x+y
RI = 2970                         # 意大利广场横轴
MB = (HX, SC - HX)                # 白楼
AU = 2325                         # 米开朗基罗-欧特伊
TA = R10 - AU
GX = PLX + 195                    # 甘必大、节日广场
CL = (PC - 145, R2 - 220)         # 克利希门
SO = CL[1] - (PC - CL[0])         # 圣旺市政厅的 y

FIX = {
    # 圣拉扎尔—歌剧院—马德莱娜：歌剧院正上方是绍塞当坦，左上右上是阿弗尔、黎塞留，三条线从三个方向汇到一点
    'Saint-Lazare': (CX, 1605), 'Havre–Caumartin': (1495, R9), "Chaussée d'Antin–La Fayette": (OP, R9), 'Richelieu–Drouot': (1705, R9), 'Opéra': (OP, R3),
    'Miromesnil': (X13, R9), 'Madeleine': (CX, R14), 'Pyramides': (OP, R14), 'Saint-Augustin': (X13 + 43, R9),
    'Grands Boulevards': (1800, R9), 'Bonne Nouvelle': (1895, R9), 'Strasbourg–Saint-Denis': (2000, R9), 'République': (RP, R9), 'Réaumur–Sébastopol': (2000, R3), 'Arts et Métiers': (RP - 105, R3),
    # 1 号线
    'Champs-Élysées–Clemenceau': (X13, R1), 'Concorde': (CX, R1), 'Palais Royal–Musée du Louvre': (OP, R1), 'Châtelet': (HX, R1), 'Hôtel de Ville': (RP - 240, R1),
    'Saint-Paul': (RP - 90, R1), 'Bastille': (RP, R1 + 90), 'Gare de Lyon': GL, 'Reuilly–Diderot': RD, 'Nation': NA, 'Château de Vincennes': (NA[0] + 320, NA[1]),
    'Franklin D. Roosevelt': FDR, 'Charles de Gaulle–Étoile': ET, 'La Défense': (ET[0] - 312, ET[1] - 312),
    # 2 号线
    'Porte Dauphine': (ET[0] - 110, ET[1] + 110), 'Villiers': (1400 - KV, R2), 'Rome': (1525, R2), 'Place de Clichy': (PC, R2), 'Pigalle': (1820, R2), 'Barbès–Rochechouart': (2000, R2), 'La Chapelle': (2245 - (1430 - R2), R2),
    'Stalingrad': (2245, 1430), 'Jaurès': (JX, 1430), 'Belleville': (JX, R11), 'Père Lachaise': (PLX, RE), 'Philippe Auguste': (NA[0], NA[0] + R11 - JX),
    # 3、3bis、11
    'Pont de Levallois–Bécon': (1400 - KV - 364, R2 - 364), 'Gambetta': (GX, RE), 'Gallieni': (GX + 160, RE), 'Porte des Lilas': (GX + RE - R11, R11), 'Place des Fêtes': (GX, R11),
    'Rambuteau': (RP - 240, R9 + 240), 'Rosny-Bois-Perrier': (GX + RE - R11 + 364, R11 - 364),
    # 4 号线
    'Porte de Clignancourt': (2000, 1035), 'Marcadet–Poissonniers': (2000, R2 - 180), 'Gare du Nord': (2000, 1430), "Gare de l'Est": (2000, 1525), 'Les Halles': (HX, R3 + 2000 - HX), 'Cité': (1750, S4 - 1750),
    'Odéon': (S4 - R10, R10), 'Saint-Germain-des-Prés': (S4 - R10 - 46, R10 + 46), 'Saint-Sulpice': (S4 - R10 - 80, R10 + 80), 'Saint-Placide': (MP[0] + 84, MP[1] - 84),
    MPN: MP, 'Raspail': (MP[0] + 130, MP[1] + 130), 'Denfert-Rochereau': (RI - D6, RI), 'Bagneux–Lucie Aubrac': (RI - D6, RI + 324),
    # 5 号线
    'Bobigny–Pablo Picasso': (JX + 371, 1059), 'Oberkampf': (RP + 105, R9 + 105), 'Bréguet–Sabin': (RP + 105, R1 - 15), 'Quai de la Rapée': (1900, R1 + 90 + RP - 1900), "Gare d'Austerlitz": (1900, J + 1900 - HX),
    'Saint-Marcel': (1900, RI + HX - 1900), "Place d'Italie": (HX, RI),
    # 6 号线
    'Trocadéro': TR, 'Passy': (TR[0] + 40, TR[1] + 40), 'Bir-Hakeim': (TR[0] + 128, TR[1] + 128), 'La Motte-Picquet–Grenelle': LM, 'Pasteur': (MP[0] - 96, MP[1] - 96), 'Chevaleret': (sum(BY) - RI, RI), 'Bercy': BY,
    'Daumesnil': (BY[1] - 125, BY[1]), 'Bel-Air': (NA[0], BY[1] - NA[0] + BY[1] - 125),
    # 7、7bis
    'La Courneuve–8 Mai 1945': (2616, 1059), 'Louis Blanc': (2245, 1525), 'Le Peletier': (OP + R9 - 1525, 1525), 'Sully–Morland': (HX, 2535), 'Jussieu': (HX, J), 'Maison Blanche': MB,
    "Porte d'Italie": (HX, MB[1] + 115), "Mairie d'Ivry": (HX, MB[1] + 355), 'Villejuif–Louis Aragon': (HX + 208, MB[1] + 208),
    'Botzaris': (GX - R11 + 1430, 1430), 'Pré-Saint-Gervais': (GX + R11 - 1430, 1430),
    # 8、9、10
    'Pointe du Lac': (BY[1] - 125 + 624, BY[1] + 624), 'Invalides': (X13, S8 - X13), 'Balard': (LM[0] - 260, LM[1] + 260),
    'La Muette': (540 + AU - TR[1], TR[1]), 'Michel-Ange–Auteuil': (540, AU), 'Michel-Ange–Molitor': (540, R10), 'Pont de Sèvres': (280, R10 + 260), 'Mairie de Montreuil': (NA[0] + 312, NA[1] - 312),
    'Boulogne–Pont de Saint-Cloud': (540 - TA - 78, R10), 'Boulogne–Jean Jaurès': (540 - TA, R10), 'Mirabeau': (540 + TA - 100, R10), 'Javel–André Citroën': (540 + TA, R10), 'Duroc': (X13, R10), 'Sèvres–Babylone': (CX, R10),
    'Cluny–La Sorbonne': (HX - J + R10, R10),
    # 12、13、14
    "Mairie d'Aubervilliers": (2260, R2 - 440), 'Notre-Dame-de-Lorette': (1820 - KV, 1605), 'Notre-Dame-des-Champs': (CX, MP[1] - F), 'Assemblée Nationale': (CX, R1 + 100), 'Rennes': (CX, R10 + 52), "Mairie d'Issy": (MP[0] - 408, MP[1] + 216),
    'Saint-Denis–Université': (PC, SO - 248), 'Mairie de Saint-Ouen': (PC, SO), 'La Fourche': (PC, R2 - 75), 'Porte de Clichy': CL, 'Les Courtilles': (CL[0] - 220, CL[1] - 220), 'Châtillon–Montrouge': (MP[0] - 364, MP[1] + 364),
    'Pont Cardinet': (CX, CL[1] + CL[0] - CX), 'Saint-Denis–Pleyel': (PC + 65, SO - 65), 'Cour Saint-Émilion': (BY[0], BY[1] + 60), "Aéroport d'Orly": (HX - 312, MB[1] + 312),
}


def port(lid, k, nxt): return PORTS.get((lid, k, nxt), (0, 0))


def positions(T):
    miss = [k for k in FIX if k not in T['stations']]
    assert not miss, miss
    P = {}; bad = []
    for lid, L in T['lines'].items():
        for seq in [L['main']] + L['branches']:
            last = None
            for i, k in enumerate(seq):
                if k not in FIX: continue
                P[k] = (FIX[k][0] * SCALE, FIX[k][1] * SCALE)
                if last is not None:
                    a, b = port(lid, seq[last], seq[last + 1]), port(lid, k, seq[i - 1])
                    x0, y0 = P[seq[last]][0] + a[0], P[seq[last]][1] + a[1]; dx, dy = P[k][0] + b[0] - x0, P[k][1] + b[1] - y0
                    if min(abs(dx), abs(dy), abs(abs(dx) - abs(dy))) > .3: bad.append(f'{lid}: {seq[last]} → {k} 不是横竖斜：{dx:.2f},{dy:.2f}')
                    for j in range(last + 1, i): P[seq[j]] = (x0 + dx * (j - last) / (i - last), y0 + dy * (j - last) / (i - last))
                last = i
    assert not bad, bad
    assert len(P) == len(T['stations']), set(T['stations']) - set(P)
    return P


# 并排段：谁在哪一侧，逐段定。只在这一段里有效；进了枢纽可以换位，单独出来的线一律走正中。
PAIRS = [
    (['Palais Royal–Musée du Louvre', 'Châtelet'], {'1': 'N', '7': 'S'}),                      # 7 号线靠河，新桥在南
    (['Châtelet', 'Hôtel de Ville'], {'11': 'N', '1': 'S'}),                                    # 11 号线接着往北去
    (['Arts et Métiers', 'République'], {'3': 'NW', '11': 'SE'}),
    (['Richelieu–Drouot', 'République'], {'9': 'N', '8': 'S'}),                                 # 8 从西南来、往南去
    (['République', 'Oberkampf'], {'9': 'NE', '5': 'SW'}),                                      # 5 接着往南拐
    (['Gare du Nord', "Gare de l'Est"], {'4': 'W', '5': 'E'}),
    (['Stalingrad', 'Jaurès'], {'5': 'N', '2': 'S'}),                                           # 5 往东北、2 往南
    (['Saint-Lazare', 'Madeleine'], {'12': 'W', '14': 'E'}),                                    # 14 接着往东；圣拉扎尔以北只剩它一条，走正中
    (['Madeleine', 'Concorde'], {'12': 'W', '8': 'E'}),
    (['Pasteur', MPN], {'6': 'NE', '12': 'SW'}),
    ([MPN, 'Denfert-Rochereau'], {'6': 'NE', '4': 'SW'}),                                       # 6 往东、4 往南
]
PAIRED_MID = {'Grands Boulevards': 'N', 'Bonne Nouvelle': 'N', 'Raspail': 'NE'}                 # 并排段中间的换乘站，胶囊横跨两条线
HUBS = ['Saint-Lazare', 'Opéra', 'Madeleine', 'Concorde', 'Châtelet', 'République', 'Strasbourg–Saint-Denis', "Gare de l'Est", MPN,
        'Stalingrad', 'Jaurès', 'Bastille', 'Nation', 'Charles de Gaulle–Étoile', "Place d'Italie"]
WOODS = {'布洛涅森林': (560, 2010, 105, 300), '万塞讷森林': (2880, 2480, 230, 260)}                # 中心 x、y，宽、高

# 河也是手工画的：只要求每个站在对的一岸、河从对的两站之间穿过。塞纳河从右下（上游）画到左上，马恩河从汇流处往东。
SEINE = [(2420, 4400), (2420, 2965), (2155, 2700), (1887, 2700), (1762, 2575), (1762, 2300), (1724, 2262), (918, 2262), (330, 2850), (210, 2850), (161, 2801), (161, 1859),
         (600, 1420), (600, 975), (700, 875), (870, 875), (1080, 1085), (1389, 1085), (1465, 1009), (1465, 850), (1395, 780), (-900, 780)]
MARNE = [(2420, 3060), (2690, 3060), (2883, 2867), (4600, 2867)]
ISLES = [((1700, 2262), (1, 0), 110), ((1762, 2440), (0, 1), 100)]                                 # 西岱岛、圣路易岛：中心、走向、长
WATER_NAMES = [('塞纳河', 1110, 2262, False), ('塞纳河', 2420, 3190, True), ('马恩河', 3030, 2867, False)]
# 夹在两条线之间的站名，手工断行
WRAP = {'Sèvres–Babylone': '塞夫尔-\n巴比伦', 'Jacques Bonsergent': '雅克·\n邦塞尔让', 'Saint-Augustin': '圣奥古\n斯丁', 'Saint-Placide': '圣普拉\n西德', 'Campo-Formio': '坎波福\n尔米奥', 'Havre–Caumartin': '阿弗尔-\n科马丹', 'Saint-François-Xavier': '圣方济各\n沙勿略'}
BADGES = {'6': [dict(at='start', dx=0, dy=-18), dict(at='end', dx=46, dy=152)],                         # 星形广场放正上方的空档，民族站排在 2 的下面
          '7bis': [dict(at='start', dx=35, dy=-7), dict(at='end')],
          '10': [dict(at='start'), dict(at='end', dx=-7, dy=-120)],                                    # 奥斯特利茨：线号、火车图标、站名从上到下排开
          '3bis': [dict(at='end', dx=17, dy=-122)], '11': [dict(at='start', dx=126, dy=-105), dict(at='end')]}       # 3bis 全线 4 站标一处就够；11 号线起点的线号上移，把圆边让给“沙特莱”
# 逐个手工定的站名：相对站点的位置（dx 是锚点，dy 是文字顶边）；其余的由 tools/assign-labels.mjs 围着它们摆
PINS = {
    'Notre-Dame-de-Lorette': dict(dx=8, dy=10, anchor='middle'), "Trinité–d'Estienne d'Orves": dict(dx=37, dy=-76, anchor='middle'),
    "Chaussée d'Antin–La Fayette": dict(dx=12, dy=-54, anchor='end', wrap=False), 'Saint-Augustin': dict(dx=0, dy=14, anchor='middle'),
    'Saint-Placide': dict(dx=-13, dy=-57, anchor='end'), 'Rennes': dict(dx=-12, dy=-15, anchor='end'), 'Vaneau': dict(dx=-17, dy=10, anchor='middle'), MPN: dict(dx=-70, dy=-2, anchor='end'), 'Falguière': dict(dx=-8, dy=6, anchor='end'),
    'Sèvres–Babylone': dict(dx=-11, dy=-72, anchor='end'),
    'Michel-Ange–Molitor': dict(dx=-15, dy=-67, anchor='end'),
    'Père Lachaise': dict(dx=26, dy=-44, anchor='start'),
    'Campo-Formio': dict(dx=22, dy=-13, anchor='start'), 'Strasbourg–Saint-Denis': dict(dx=-14, dy=-67, anchor='end', wrap=False), 'Bonne Nouvelle': dict(dx=0, dy=33, anchor='middle'),
    "Gare d'Austerlitz": dict(dx=15, dy=-6, anchor='start'), "Aéroport d'Orly": dict(dx=-17, dy=-14, anchor='end'),
    'Jacques Bonsergent': dict(dx=34, dy=-33, anchor='start'),
    'Jaurès': dict(dx=18, dy=12, anchor='start'), 'Laumière': dict(dx=20, dy=-19, anchor='start'), 'Colonel Fabien': dict(dx=13, dy=-15, anchor='start'), 'Belleville': dict(dx=20, dy=-41, anchor='start'), 'République': dict(dx=54, dy=-48, anchor='start'), 'Bolivar': dict(dx=-6, dy=-42, anchor='start'),
    'Buttes Chaumont': dict(dx=0, dy=12, anchor='middle'), 'Botzaris': dict(dx=0, dy=-43, anchor='middle'),
    'Commerce': dict(dx=22, dy=0, anchor='start'), 'Cambronne': dict(dx=26, dy=-16, anchor='start'),
    'Buzenval': dict(dx=17, dy=6, anchor='start'),
}
ICONS = {MPN: dict(dx=-18.5, dy=44), "Gare d'Austerlitz": dict(dx=15, dy=-47)}                          # 图标单独放：圆正下方的空档；站名正上方
