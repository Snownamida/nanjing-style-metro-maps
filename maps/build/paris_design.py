"""巴黎图的手工走线：每个换乘站、每个拐点站的位置都是逐个定的，不是搜索出来的。
只写“定点”；两个定点之间的站在直线上匀开。坐标单位是像素，最后统一乘 SCALE、平移。
骨干：
  · 9 号线 米罗梅尼尔—共和 一条横线；8 号线从歌剧院斜着并进来，同行到共和才分开
  · 1 号线 香榭丽舍—圣保罗 一条横线，里昂车站—民族 一条斜线；2 号线 维利耶—拉沙佩勒 一条横线
  · 4 号线 马尔卡代—列奥米尔 一条竖线，沙特莱—蒙帕纳斯 一条斜线；7 号线 沙特莱—伊夫里 一条竖线
  · 10 号线 布洛涅—克吕尼 一条横线；11 号线 朗布托—美丽城 一条斜线
  · 13 号线 米罗梅尼尔—蒙帕纳斯、12 号线 圣拉扎尔—田野圣母院 各一条竖线；14 号线 金字塔—贝尔西 一条斜线
"""
SCALE = 1.03
HALF = 8.8             # 并排时每条线从正中让开的像素
E, F = HALF / SCALE, 0
MPN = 'Montparnasse–Bienvenüe'
# 出线端口：枢纽旁边有并排的线时，单独出去的那条要落在左右两条邻线的正中，而不是死对圆心。(线, 枢纽, 下一站) → 相对圆心的像素
PORTS = {
    ('3', 'Saint-Lazare', 'Europe'): (HALF, 0), ('3', 'Saint-Lazare', 'Havre–Caumartin'): (HALF, 0),        # 南边 14 靠右，斜线跟着右移
    ('8', 'Madeleine', 'Opéra'): (HALF, 0),                                                                  # 14 从上面和右面来，8 号线走两者正中
    ('14', 'Châtelet', 'Pyramides'): (0, -HALF), ('14', 'Châtelet', 'Gare de Lyon'): (0, HALF), ('4', 'Châtelet', 'Cité'): (0, HALF),
    ('7bis', 'Jaurès', 'Louis Blanc'): (0, HALF), 
}

# ── 骨架上互相咬合的几个数 ──
CX = 1400 - E                     # 圣拉扎尔、马德莱娜、协和的圆心
GAP13 = 124                       # 12、13 号线竖轴的间距
R9, R1 = 1700, 2180               # 9 号线、1 号线的横轴
RL = R9 - GAP13                   # 圣拉扎尔、12 号线短横的 y
OP = 1610                         # 7 号线北段的竖轴（歌剧院）
R3 = RL + OP - 1400               # 3 号线横轴
R14 = R3 + OP - 1400              # 14 号线横轴
X13 = CX - GAP13                     # 13 号线竖轴
HX = OP + (R1 - E) - R14          # 沙特莱、7 号线南段的竖轴
S4 = HX + R1 + E                  # 4 号线沙特莱—蒙帕纳斯：x+y
MP = (X13 - F, S4 - X13 + F)      # 蒙帕纳斯
D6 = MP[1] - MP[0]                # 6 号线特罗卡德罗—当费尔：y-x
FDR = (X13 - (R1 - R9) / 2, (R1 + R9) / 2)
DP = 36                           # 6 号线过了特罗卡德罗先竖直走到帕西再斜下去，星形广场和特罗卡德罗因此各往里收 DP
KT = (D6 - (FDR[1] - FDR[0])) / 2 - DP
ET, TR = (FDR[0] - KT, FDR[1] - KT), (FDR[0] - KT, FDR[1] + KT)          # 星形广场、特罗卡德罗
KV = (1400 + RL - sum(ET)) / 2
R2 = RL - KV                    # 2 号线横轴
PC = CX + KV                      # 克利希广场
S8 = CX + R1                      # 8 号线协和—巴拉尔：x+y
LM = ((S8 - D6) / 2, (S8 + D6) / 2)                                      # 拉莫特-皮凯
R10 = LM[1]                       # 10 号线横轴
J = 2690                          # 朱西厄
X5 = HX + 129                         # 5 号线南段的竖轴
EST = 1545                        # 东站—勒佩勒捷—路易·布朗的横轴
RS = 1415                         # 北站—斯大林格勒—饶勒斯的横轴
X4 = 2025                         # 4 号线北段的竖轴
LBX = X4 + 207                        # 斯大林格勒—路易·布朗的竖轴
RP = X4 + R9 - EST         # 5 号线从东站斜下来正好进共和；                        # 共和、巴士底、里昂车站
JX = LBX + EST - (RS + E)     # 饶勒斯
R11 = RP + R9 - JX                   # 11 号线东段横轴
RE = R9                       # 3 号线共和以东
PLX = RE - (R11 - JX)             # 拉雪兹神父
D14 = R1 + E - HX                 # 14 号线沙特莱—贝尔西：y-x
GL = (RP, RP + D14)               # 里昂车站
D8, D9 = R1 + 90 - RP, RP - R9      # 8 号线巴士底以南 y-x；9 号线共和以东 x-y
RD = (GL[1] - D8, GL[1])          # 1 号线出里昂车站先横走再斜上，不折尖角
#                         # 勒伊-狄德罗
NA = ((sum(RD) + D9) / 2, (sum(RD) - D9) / 2)                          # 民族
BY = (RP + 78, RP + 78 + D14)           # 贝尔西
SC = sum(BY) + 50                 # 14 号线圣埃米利永—奥利：x+y
RI = J + 2 * (X5 - HX)                         # 意大利广场横轴
MB = (HX, SC - HX)                # 白楼
TA = 205                          # 欧特伊三角的高
AU = R10 - TA                     # 米开朗基罗-欧特伊
SW = sum(TR) + 170                # 塞纳河西南斜段：x+y，从帕西和比尔哈基姆之间过
MX = SW - R10 + 58 - TA           # 9 号线欧特伊—莫利托的竖轴：让河从米拉博和雅韦勒之间过
GX = PLX + 208                    # 甘必大、节日广场
CL = (PC - 145, R2 - 220)         # 克利希门
SO = CL[1] - (PC - CL[0])         # 圣旺市政厅的 y

FIX = {
    'Nationale': (HX + 92, RI), 'Saint-Jacques': (RI - D6 + (HX - RI + D6) * .235, RI), 'Glacière': (RI - D6 + (HX - RI + D6) * .46, RI), 'Corvisart': (RI - D6 + (HX - RI + D6) * .74, RI), 'Louvre–Rivoli': (OP + 72, R1), 'Pont Neuf': (OP + 72, R1), 'Dugommier': (BY[0] + 163, BY[1]),
    'Montgallet': ((RD[0] + BY[1] - D8) / 2, (RD[1] + BY[1]) / 2),
    'Buzenval': (NA[0] + 74, NA[1] - 74),
    'Campo-Formio': (X5 - (X5 - HX) * .615, J + (X5 - HX) * 1.615),
    'Filles du Calvaire': (RP, R9 + 207), 'Quai de la Gare': (BY[0] - 0.613 * (RI - BY[1]), BY[1] + 0.613 * (RI - BY[1])),
    'Ranelagh': (MX + AU - TR[1], TR[1]), 'Jasmin': (MX + (AU - TR[1]) / 2, (AU + TR[1]) / 2),
    'Gaîté': (MP[0] - 76, MP[1] + 76),
    'Edgar Quinet': (MP[0] + 62, MP[1] + 62),
    'Vavin': (MP[0] + 62, MP[1] + 62), 'Villejuif–Gustave Roussy': (HX - 97.5, MB[1] + 97.5), 'Hôpital Bicêtre': (HX - 44, MB[1] + 44), 'Solférino': (CX, R1 + 95 + (R10 - R1 - 95) * .345), 'Rue du Bac': (CX, R1 + 95 + (R10 - R1 - 95) * .57), 'Château-Landon': (X4 + (LBX - X4) * .43, EST),
    'Falguière': (MP[0] - 62, MP[1] - 62),
    
    'Tuileries': (1501, R1),
    'Sentier': (OP + 301, R3),
    'Bourse': (OP + 199, R3),
    'Quatre-Septembre': (OP + 78, R3),
    # 圣拉扎尔—歌剧院—马德莱娜：歌剧院正上方是绍塞当坦，左上右上是阿弗尔、黎塞留，三条线从三个方向汇到一点
    'Saint-Lazare': (CX, RL), 'Havre–Caumartin': (1400 + GAP13, R9), "Chaussée d'Antin–La Fayette": (OP, R9), 'Richelieu–Drouot': (OP + OP - 1400 - GAP13, R9), 'Opéra': (OP, R3),
    'Miromesnil': (X13, R9), 'Madeleine': (CX, R14), 'Pyramides': (OP, R14), 'Saint-Augustin': (X13 + 54, R9),
    'Grands Boulevards': (1780.5, R9), 'Bonne Nouvelle': (1865, R9), 'Strasbourg–Saint-Denis': (X4, R9), 'République': (RP, R9), 'Réaumur–Sébastopol': (X4, R3), 'Arts et Métiers': (RP - R3 + R9, R3),
    # 1 号线
    'Champs-Élysées–Clemenceau': (X13, R1), 'Concorde': (CX, R1), 'Palais Royal–Musée du Louvre': (OP, R1), 'Châtelet': (HX, R1), 'Hôtel de Ville': (RP - 240, R1),
    'Saint-Paul': (RP - 90, R1), 'Bastille': (RP, R1 + 90), 'Gare de Lyon': GL, 'Reuilly–Diderot': RD, 'Nation': NA, 'Château de Vincennes': (NA[0] + 402, NA[1]),
    'Franklin D. Roosevelt': FDR, 'Charles de Gaulle–Étoile': ET, 'La Défense': (ET[0] - 300, ET[1] - 300),
    # 2 号线
    'Porte Dauphine': (ET[0] - 110, ET[1] + 110), 'Villiers': (1400 - KV, R2), 'Rome': (1488, R2), "Château d'Eau": (X4, EST + (R9 - EST) * .5), 'Place de Clichy': (PC, R2), 'Pigalle': (X4 - 180, R2), 'Barbès–Rochechouart': (X4, R2), 'La Chapelle': (LBX - (RS - R2), R2),
    'Stalingrad': (LBX, RS), 'Jaurès': (JX, RS), 'Belleville': (JX, R11), 'Père Lachaise': (PLX, RE), 'Philippe Auguste': ((PLX + NA[0]) / 2, (RE + NA[0] + R11 - JX) / 2), 'Alexandre Dumas': (NA[0], NA[0] + R11 - JX),
    # 3、3bis、11
    'Pont de Levallois–Bécon': (1400 - KV - 306, R2 - 306), 'Gambetta': (GX, RE), 'Gallieni': (GX + 232, RE), 'Porte des Lilas': (GX + RE - R11, R11), 'Place des Fêtes': (GX, R11),
    'Rambuteau': (RP - 240, R9 + 240), 'Rosny-Bois-Perrier': (GX + RE - R11 + 286, R11 - 286),
    # 4 号线
    'Porte de Clignancourt': (X4, R2 - 318), 'Marcadet–Poissonniers': (X4, R2 - 180), 'Charles Michels': (MX + TA + 98, R10), 'Avenue Émile Zola': (MX + TA + 188, R10), 'Gare du Nord': (X4, RS), "Gare de l'Est": (X4, EST), 'Les Halles': (HX, R3 + X4 - HX), 'Cité': ((S4 - 730) / 2, (S4 + 730) / 2),
    'Odéon': (S4 - R10, R10), 'Saint-Germain-des-Prés': (S4 - R10 - 35, R10 + 35), 'Saint-Sulpice': (CX + 16, S4 - CX - 16), 'Saint-Placide': (MP[0] + 88, MP[1] - 88),
    MPN: MP, 'Raspail': (MP[0] + 130, MP[1] + 130), 'Denfert-Rochereau': (RI - D6, RI), 'Bagneux–Lucie Aubrac': (RI - D6, RI + 243),
    # 5 号线
    'Bobigny–Pablo Picasso': (JX + 336, RS - 336), 'Oberkampf': (RP + 130, R9 + 130), 'Bréguet–Sabin': (RP + 130, R1 - 40), 'Quai de la Rapée': (X5, R1 + 90 + RP - X5), "Gare d'Austerlitz": (X5, J + X5 - HX),
    'Saint-Marcel': (X5 - (X5 - HX) * .34, J + (X5 - HX) * 1.34), "Place d'Italie": (HX, RI),
    # 6 号线
    'Trocadéro': TR, 'Passy': (TR[0], TR[1] + 2 * DP), 'Bir-Hakeim': (TR[0] + 80, TR[1] + 2 * DP + 80), 'Dupleix': (TR[0] + 150, TR[1] + 2 * DP + 150), 'La Motte-Picquet–Grenelle': LM, 'Pasteur': (MP[0] - 104, MP[1] - 104), 'Chevaleret': (sum(BY) - RI, RI), 'Bercy': BY,
    'Daumesnil': (BY[1] - D8, BY[1]), 'Bel-Air': (NA[0], BY[1] - NA[0] + BY[1] - D8),
    # 7、7bis
    'La Courneuve–8 Mai 1945': (LBX + 336, RS - 336), 'Louis Blanc': (LBX, EST), 'Le Peletier': (OP + R9 - EST, EST), 'Pont Marie': (HX, R1 + 115), 'Sully–Morland': (HX, R1 + 228), 'Jussieu': (HX, J), 'Place Monge': (HX, J + 57), 'Censier–Daubenton': (HX, J + 113), 'Les Gobelins': (HX, J + 170), 'Maison Blanche': MB,
    "Porte d'Italie": (HX, MB[1] + 122), "Mairie d'Ivry": (HX, MB[1] + 122 + 4 * 51), 'Villejuif–Louis Aragon': (HX + 226, MB[1] + 226),
    'Botzaris': (GX - R11 + RS, RS), 'Pré-Saint-Gervais': (GX + R11 - RS, RS),
    # 8、9、10
    'Pointe du Lac': (BY[1] - D8 + 12 * 42, BY[1] + 12 * 42), 'Invalides': (X13, S8 - X13), 'Balard': (LM[0] - 232, LM[1] + 232),
    'La Muette': (TR[0] - (TR[0] - MX - AU + TR[1]) * 2 / 3, TR[1]), 'Michel-Ange–Auteuil': (MX, AU), 'Michel-Ange–Molitor': (MX, R10), 'Pont de Sèvres': (MX - 232, R10 + 232), 'Mairie de Montreuil': (NA[0] + 282, NA[1] - 282),
    'Boulogne–Pont de Saint-Cloud': (MX - TA - 100, R10), 'Boulogne–Jean Jaurès': (MX - TA, R10), 'Mirabeau': (MX + TA - 103, R10), 'Chardon-Lagache': (MX + 54, R10), 'Javel–André Citroën': (MX + TA, R10), 'Duroc': (X13, R10), 'Vaneau': (X13 + 38, R10), 'Cadet': (OP + R9 - EST + (X4 - OP - R9 + EST) * .284, EST), 'Château Rouge': (X4, R2 - 101), 'Cambronne': (LM[0] + 40, LM[1] + 40), 'Sèvres–Lecourbe': (LM[0] + 68, LM[1] + 68), 'Commerce': (LM[0] - 54, LM[1] + 54), 'Riquet': (LBX + 66, RS - 66), 'Laumière': (JX + 59, RS - 59), 'Couronnes': (JX + (PLX - JX) * .41, R11 + (PLX - JX) * .41), 'Ménilmontant': (JX + (PLX - JX) * .66, R11 + (PLX - JX) * .66), 'Ségur': (LM[0] + (X13 - LM[0]) * .455, R10), 'Varenne': (X13, S8 - X13 + (R10 - S8 + X13) * .33), 'Saint-François-Xavier': (X13, S8 - X13 + (R10 - S8 + X13) * .64), 'Pyrénées': (JX + (GX - JX) * .42, R11), 'Jourdain': (JX + (GX - JX) * .72, R11), 'Sèvres–Babylone': (CX, R10),
    'Cluny–La Sorbonne': (HX - J + R10, R10),
    # 12、13、14
    "Mairie d'Aubervilliers": (X4 + 210, R2 - 390), 'Notre-Dame-de-Lorette': (X4 - 180 - KV, RL), 'Notre-Dame-des-Champs': (CX, MP[1] - F), 'Assemblée Nationale': (CX, R1 + 122), 'Rennes': (CX, R10 + 38), "Mairie d'Issy": (MP[0] - 104 - 270, MP[1] - 104 + 270),
    'Saint-Denis–Université': (PC, SO - 212), 'Mairie de Saint-Ouen': (PC, SO), 'La Fourche': (PC, R2 - 75), 'Porte de Clichy': CL, 'Mairie de Clichy': (CL[0] - 61, CL[1] - 61), 'Jacques Bonsergent': (X4 + (RP - X4) * .7, EST + (R9 - EST) * .7), 'Gabriel Péri': (CL[0] - 137, CL[1] - 137), 'Les Courtilles': (CL[0] - 248, CL[1] - 248), 'Châtillon–Montrouge': (MP[0] - 322, MP[1] + 322),
    'Pont Cardinet': (CX, CL[1] + CL[0] - CX), 'Saint-Denis–Pleyel': (PC + 65, SO - 65), 'Cour Saint-Émilion': (BY[0], BY[1] + 50), "Aéroport d'Orly": (HX - 276, MB[1] + 276),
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
        'Stalingrad', 'Jaurès', 'Bastille', 'Nation', 'Charles de Gaulle–Étoile', "Place d'Italie", 'La Motte-Picquet–Grenelle']
WOODS = {      # 森林按图上的空处手工描边，顺着河岸和线路斜切：轮廓（成图像素），地名中心 x、y、字号
 '布洛涅森林': ([[425, 1120], [525, 1120], [556, 1151], [556, 1463], [470, 1549], [206, 1549], [178, 1521], [178, 1367]], 385, 1345, 34),
 '万塞讷森林': ([[3005, 1840], [3335, 1840], [3365, 1870], [3365, 2200], [3335, 2230], [2970, 2230], [2815, 2075], [2815, 2030]], 3095, 2045, 36)}
WOOD_SPACING = 20

# 河也是手工画的：只要求每个站在对的一岸、河从对的两站之间穿过。塞纳河从右下（上游）画到左上，马恩河从汇流处往东，细一些。
SEINE_HW, MARNE_HW = 28, 17                                                                        # 半宽（像素）
_w = R1 + GAP13 / 2 + 7                                                                            # 荣军院和香榭丽舍正中
_e = (RI + sum(BY) / 2) / 2                                                                        # 车站河边街以东
_x = MX - TA - 100 - 116; _l = (1400 - KV - 306, R2 - 306); _d = sum(ET) - 2 * 225; _c13 = sum(CL) - 186
SEINE = [(2370, 4600), (2370, 2970), (2080, 2680), (1950, 2680), (_w - 730, _w), (SW - _w, _w), (SW - R10 - 328, R10 + 328), (_x + 60, R10 + 328), (_x, R10 + 268), (_x, _d - _x),
         (_l[0] - 212, _d - _l[0] + 212), (_l[0] - 212, _l[1] - 40), (_l[0] - 132, _l[1] - 120), (_l[0] + 70, _l[1] - 120), (_l[0] + 70 + CL[1] - 100 - _l[1] + 120, CL[1] - 100), (_c13 - CL[1] + 100, CL[1] - 100),
         (CL[0] - 58, _c13 - CL[0] + 58), (CL[0] - 58, CL[1] - 310), (CL[0] - 148, CL[1] - 400), (-900, CL[1] - 400)]
_m = sum(FIX['Pointe du Lac']) - 2 * 12 * 42 + 2 * 5.5 * 42                                            # 沙朗通学校和兽医学校之间
_y = BY[1] + 5.5 * 42 - 28
MARNE = [(2370, _m - 2370), (_m - _y, _y), (4600, _y)]
# 西岱岛、圣路易岛：顺着河走，河在这里鼓宽，两侧水道一样宽；4 号线垂直穿过，西岱站在岛心。(中心, 沿河方向的长, 宽)
_c = FIX['Cité']; _p = lambda t: (_c[0] + t / SCALE / 2 ** .5, _c[1] + t / SCALE / 2 ** .5)
ISLES = [(_p(-4), 164, 50), (_p(114), 54, 42)]
BULGE = (3, _c, 52)                                                                             # 放岛的这一段：SEINE 第几个拐点到下一个拐点、过岛心的原点、半宽。两头在拐角处变宽，岸线仍是正 45°
WATER_NAMES = [('塞纳河', (SW - _w + X13) / 2, _w, False), ('塞纳河', 2370, 3375, True), ('塞纳河', _l[0] - 212, CL[1] - 400, False), ('马恩河', 3000, _y, False)]
# 夹在两条线之间的站名，手工断行
EN_WRAP = {'Rosny-Bois-Perrier': 'Rosny–Bois-Perrier', 'Strasbourg–Saint-Denis': 'Strasbourg–Saint-Denis', 'Villejuif–Gustave Roussy': 'Villejuif–Gustave Roussy', 'Réaumur–Sébastopol': 'Réaumur–Sébastopol', 'Charles Michels': 'Charles Michels', 'Jacques Bonsergent': 'Jacques\nBonsergent', 'Michel-Ange–Molitor': 'Michel-Ange–Molitor', 'Richelieu–Drouot': 'Richelieu–\nDrouot', 'Chardon-Lagache': 'Chardon–\nLagache', "Chaussée d'Antin–La Fayette": "Chaussée d'Antin–\nLa Fayette", 'La Motte-Picquet–Grenelle': 'La Motte-Picquet–\nGrenelle', "Trinité–d'Estienne d'Orves": "Trinité–d'Estienne d'Orves", 'Maubert–Mutualité': 'Maubert–Mutualité', 'Grands Boulevards': 'Grands\nBoulevards', 'Bonne Nouvelle': 'Bonne\nNouvelle', 'Palais Royal–Musée du Louvre': 'Palais Royal–\nMusée du Louvre'}
WRAP = {'Strasbourg–Saint-Denis': '斯特拉斯堡-\n圣但尼', 'Villejuif–Gustave Roussy': '维勒瑞夫-\n古斯塔夫·鲁西', 'Charles Michels': '夏尔·\n米歇尔', 'Mairie de Montreuil': '蒙特勒伊市政厅', 'Michel-Ange–Molitor': '米开朗基罗-\n莫利托', "Chaussée d'Antin–La Fayette": '绍塞当坦-\n拉法耶特', 'Louvre–Rivoli': '卢浮-\n里沃利', 'Richelieu–Drouot': '黎塞留-\n德鲁奥', 'Chardon-Lagache': '沙尔东-\n拉加什', 'Maubert–Mutualité': '莫贝尔-\n互助', "Trinité–d'Estienne d'Orves": '圣三一-\n代斯蒂安多尔夫', 'La Motte-Picquet–Grenelle': '拉莫特-皮凯-\n格勒内勒', 'Réaumur–Sébastopol': '列奥米尔-\n塞瓦斯托波尔', 'Jacques Bonsergent': '雅克·\n邦塞尔让', 'Saint-François-Xavier': '圣方济各\n沙勿略', 'Saint-Placide': '圣普拉\n西德', 'Havre–Caumartin': '阿弗尔-\n科马丹', 'Sèvres–Babylone': '塞夫尔-\n巴比伦', 'Palais Royal–Musée du Louvre': '皇宫-卢浮宫\n博物馆'}
# 线号一律放在线路延长线上；到枢纽为止的，贴着自己那条线放
S_, E_ = dict(at='start', auto=False), dict(at='end', auto=False)
BADGES = {k: [S_, E_] for k in ('1', '3', '4', '7', '8', '9', '12', '13', '14')}
BADGES.update({'2': [dict(at='start', auto=False, cx=-33, cy=-100), E_], '5': [S_, dict(at='end', cx=32, cy=45)], '6': [dict(at='start', cx=-28, cy=100), dict(at='end', cx=-34, cy=104)], '7bis': [E_], '3bis': [dict(at='end', cx=-24, cy=-46)],
               '10': [S_, dict(at='end', cx=-68, cy=1)], '11': [dict(at='start', cx=112, cy=-64), E_]})
BADGES['3'] = [S_, dict(at='end', cx=0, cy=44)]
BADGES['1'] = [dict(at='start', cx=0, cy=44), E_]
BRANCH_BADGES = {'13': [S_], '7': [E_]}
# 逐个手工定的站名：相对站点的位置（dx 是锚点，dy 是文字顶边）；其余的由 tools/assign-labels.mjs 围着它们摆
PINS = {
    'République': dict(dx=60, dy=-45, anchor='start'), 'Saint-François-Xavier': dict(dx=-11, dy=-36, anchor='end', sx=0.92), 'Saint-Marcel': dict(dx=14, dy=-3, anchor='start'),
    "Aéroport d'Orly": dict(dx=61, dy=3, anchor='start'), 'Rosny-Bois-Perrier': dict(dx=-18, dy=-25, anchor='end', wrap=False, sx=1), 'Pont de Neuilly': dict(dx=16, dy=-29, anchor='start'), 'Les Sablons': dict(dx=16, dy=-31, anchor='start'), 'Porte Maillot': dict(dx=16, dy=-31, anchor='start'), 'Argentine': dict(dx=16, dy=-31, anchor='start'),
    'Filles du Calvaire': dict(dx=-13, dy=-14, anchor='end'), 'Quatre-Septembre': dict(dx=0, dy=13, anchor='middle'), 'Bourse': dict(dx=0, dy=13, anchor='middle'), 'Sentier': dict(dx=0, dy=13, anchor='middle'),
    'Le Peletier': dict(dx=-20, dy=-45, anchor='middle'), 'Cadet': dict(dx=0, dy=13, anchor='middle'), 'Poissonnière': dict(dx=0, dy=-45, anchor='middle'), 'Jacques Bonsergent': dict(dx=14, dy=-66, anchor='start'),
    'Champs-Élysées–Clemenceau': dict(dx=-25, dy=-6, anchor='end', wrap=False), "Porte d'Auteuil": dict(dx=-15, dy=-28, anchor='end'), 'Quai de la Gare': dict(dx=-19, dy=-27, anchor='end', sx=0.85), 'Saint-Placide': dict(dx=-9, dy=-57, anchor='end'),
    'Cité': dict(dx=31, dy=11, anchor='middle'),
    'Notre-Dame-de-Lorette': dict(dx=8, dy=13, anchor='middle'), "Trinité–d'Estienne d'Orves": dict(dx=22, dy=-70, anchor='middle'),
    "Chaussée d'Antin–La Fayette": dict(dx=4, dy=-77, anchor='end', sx=0.85), 'Saint-Augustin': dict(dx=3, dy=14, anchor='middle', sx=0.82),
    'Palais Royal–Musée du Louvre': dict(dx=-16, dy=-74, anchor='end'), 'Tuileries': dict(dx=0, dy=12, anchor='middle'), 'Concorde': dict(dx=-25, dy=-46, anchor='end'),
    'Strasbourg–Saint-Denis': dict(dx=-19, dy=-76, anchor='end', sx=0.86), 'Réaumur–Sébastopol': dict(dx=-25, dy=-66, anchor='end', sx=0.9), 'Bonne Nouvelle': dict(dx=0, dy=-74, anchor='middle'), 'Grands Boulevards': dict(dx=0, dy=33, anchor='middle'),
    'Jaurès': dict(dx=13, dy=-58, anchor='end'), 'Châtelet': dict(dx=13, dy=-52, anchor='start'),
    MPN: dict(dx=-59, dy=12, anchor='end', wrap=False, sx=0.8), 'Falguière': dict(dx=6, dy=22, anchor='end'), 'Sèvres–Babylone': dict(dx=-12, dy=-72, anchor='end'),
    "Gare d'Austerlitz": dict(dx=59, dy=-55, anchor='start'), "Place d'Italie": dict(dx=-17, dy=28, anchor='end'), 'Campo-Formio': dict(dx=14, dy=-3, anchor='start'),
    'Belleville': dict(dx=58, dy=12, anchor='start'),
    'Saint-Michel': dict(dx=-13, dy=-31, anchor='end'),
    'Maubert–Mutualité': dict(dx=-14, dy=1, anchor='end'),
    'Montgallet': dict(dx=12, dy=-38, anchor='start'),
    'Buzenval': dict(dx=15, dy=-1, anchor='start'),
    'Saint-Fargeau': dict(dx=14, dy=-2, anchor='start'),
    'Pelleport': dict(dx=14, dy=-6, anchor='start'),
    'Gambetta': dict(dx=0, dy=14, anchor='middle'),
    'Nationale': dict(dx=0, dy=13, anchor='middle'),
    'Chevaleret': dict(dx=-29, dy=13, anchor='middle'),
    'Saint-Jacques': dict(dx=0, dy=13, anchor='middle'),
    'Glacière': dict(dx=-3, dy=-45, anchor='middle'),
    'Corvisart': dict(dx=1, dy=-45, anchor='middle'),
    'Brochant': dict(dx=-12, dy=1, anchor='end'),
    'Gabriel Péri': dict(dx=-39, dy=-26, anchor='end', wrap=False),
    'Mairie de Clichy': dict(dx=-16, dy=4, anchor='end'),
    'Esplanade de La Défense': dict(dx=-21, dy=1, anchor='end'),
    'Anatole France': dict(dx=-14, dy=1, anchor='end', wrap=False),
    'Trocadéro': dict(dx=30, dy=-15, anchor='start'),
    'Passy': dict(dx=-15, dy=-14, anchor='end'),
    
    
    
    'Boulogne–Pont de Saint-Cloud': dict(dx=12, dy=-93, anchor='middle'),
    'Boulogne–Jean Jaurès': dict(dx=-30, dy=13, anchor='middle'),
    'Pré-Saint-Gervais': dict(dx=18, dy=-14, anchor='start'),
    'Créteil–Préfecture': dict(dx=14, dy=-27, anchor='start'),
    'Créteil–Université': dict(dx=14, dy=-27, anchor='start'),
    "Créteil–L'Échat": dict(dx=14, dy=-27, anchor='start'),
    'Maisons-Alfort–Les Juilliottes': dict(dx=14, dy=-27, anchor='start', wrap=False, sx=1),
    'Maisons-Alfort–Stade': dict(dx=14, dy=-27, anchor='start'),
    'École Vétérinaire de Maisons-Alfort': dict(dx=14, dy=-27, anchor='start', wrap=False, sx=1),
    'Mairie des Lilas': dict(dx=14, dy=-2, anchor='start'),
    'Serge Gainsbourg': dict(dx=14, dy=-2, anchor='start'),
    'Romainville–Carnot': dict(dx=14, dy=-2, anchor='start'),
    'Montreuil–Hôpital': dict(dx=14, dy=-2, anchor='start'),
    'La Dhuys': dict(dx=14, dy=-2, anchor='start'),
    'Coteaux Beauclair': dict(dx=15, dy=-1, anchor='start'),
    "L'Haÿ-les-Roses": dict(dx=-15, dy=-32, anchor='end'),
    'Chevilly-Larue': dict(dx=-15, dy=-32, anchor='end'),
    'Thiais–Orly': dict(dx=-15, dy=-32, anchor='end'),
    'Gaîté': dict(dx=14, dy=-2, anchor='start'),
    'Pernety': dict(dx=15, dy=-1, anchor='start'),
    'Plaisance': dict(dx=15, dy=-1, anchor='start'),
    'Porte de Vanves': dict(dx=15, dy=-1, anchor='start'),
    'Malakoff–Plateau de Vanves': dict(dx=15, dy=-1, anchor='start', wrap=False, sx=1),
    'Malakoff–Rue Étienne Dolet': dict(dx=14, dy=-2, anchor='start', wrap=False, sx=1),
    'Pont de Levallois–Bécon': dict(dx=-15, dy=1, anchor='end', wrap=False),
    'Pyrénées': dict(dx=4, dy=-45, anchor='middle'),
    'Ségur': dict(dx=-10, dy=-45, anchor='middle', sx=0.93),
    'La Motte-Picquet–Grenelle': dict(dx=-90, dy=-78, anchor='end', sx=0.8),
    'Cambronne': dict(dx=-8, dy=9, anchor='end', sx=0.75),
    'Sèvres–Lecourbe': dict(dx=11, dy=-32, anchor='start', wrap=False, sx=0.79),
    'Pasteur': dict(dx=34, dy=-20, anchor='start', sx=0.93),
    'Reuilly–Diderot': dict(dx=-58, dy=-45, anchor='end'),
    'Porte de Bagnolet': dict(dx=0, dy=13, anchor='middle'),
    'Gallieni': dict(dx=0, dy=-46, anchor='middle'),
    'Duroc': dict(dx=-14, dy=-45, anchor='end', sx=0.93),
    'Colonel Fabien': dict(dx=13, dy=-10, anchor='start'),
    'Avenue Émile Zola': dict(dx=0, dy=13, anchor='middle'),
    'Commerce': dict(dx=-22, dy=-26, anchor='end'),
    'Rennes': dict(dx=-11, dy=-14, anchor='end'),
    'Vaneau': dict(dx=0, dy=10, anchor='middle'),
    'Exelmans': dict(dx=-22, dy=-26, anchor='end'),
    'Chardon-Lagache': dict(dx=-1, dy=13, anchor='middle'),
    'Jasmin': dict(dx=-15, dy=-32, anchor='end'),
    'Ranelagh': dict(dx=-8, dy=-47, anchor='end'),
    'Rue de la Pompe': dict(dx=-7, dy=-45, anchor='middle'),
    'La Chapelle': dict(dx=-2, dy=13, anchor='end'),
    'Vavin': dict(dx=-3, dy=17, anchor='end'),
    'Les Agnettes': dict(dx=-25, dy=-13, anchor='end'),
    'Bolivar': dict(dx=-6, dy=13, anchor='middle'),
    'Buttes Chaumont': dict(dx=7, dy=13, anchor='middle'),
    'Danube': dict(dx=0, dy=13, anchor='middle'),
    'Laumière': dict(dx=17, dy=-5, anchor='start'),
    'Ourcq': dict(dx=15, dy=-1, anchor='start'),
    'Bobigny–Pantin–Raymond Queneau': dict(dx=15, dy=-1, anchor='start', wrap=False, sx=1),
    'Villejuif–Paul Vaillant-Couturier': dict(dx=14, dy=-29, anchor='start', wrap=False, sx=1),
    'Saint-Georges': dict(dx=-15, dy=-41, anchor='end'),
    'Nation': dict(dx=-40, dy=-17, anchor='end'),
    'Les Courtilles': dict(dx=-15, dy=-10, anchor='end'),
    "Église d'Auteuil": dict(dx=15, dy=-41, anchor='start'),
    'Bobigny–Pablo Picasso': dict(dx=16, dy=-1, anchor='start', wrap=False, sx=1),
    'Bagneux–Lucie Aubrac': dict(dx=-18, dy=-14, anchor='end', wrap=False, sx=1),
    'Villejuif–Gustave Roussy': dict(dx=-15, dy=-51, anchor='end'),
    'Villejuif–Louis Aragon': dict(dx=13, dy=-32, anchor='start', wrap=False, sx=1),
    'Barbès–Rochechouart': dict(dx=20, dy=-74, anchor='start'),
    'Église de Pantin': dict(dx=15, dy=-1, anchor='start'),
    'Hoche': dict(dx=15, dy=-1, anchor='start'),
    'Porte de Pantin': dict(dx=15, dy=-1, anchor='start'),
    'Maraîchers': dict(dx=15, dy=-1, anchor='start'),
    'Porte de Montreuil': dict(dx=15, dy=-1, anchor='start'),
    'Robespierre': dict(dx=15, dy=-1, anchor='start'),
    'Croix de Chavaux': dict(dx=15, dy=-1, anchor='start'),
    'Billancourt': dict(dx=-22, dy=-26, anchor='end'),
    'Marcel Sembat': dict(dx=-22, dy=-26, anchor='end'),
    'Porte de Saint-Cloud': dict(dx=-21, dy=-23, anchor='end'),
    'Félix Faure': dict(dx=-26, dy=-21, anchor='end'),
    'Boucicaut': dict(dx=-22, dy=-26, anchor='end'),
    'Lourmel': dict(dx=-22, dy=-26, anchor='end'),
    'Volontaires': dict(dx=-15, dy=-32, anchor='end'),
    'Vaugirard': dict(dx=-15, dy=-32, anchor='end'),
    'Convention': dict(dx=-15, dy=-32, anchor='end'),
    'Porte de Versailles': dict(dx=-15, dy=-32, anchor='end'),
    'Corentin Celton': dict(dx=-18, dy=-27, anchor='end'),
    "Fort d'Aubervilliers": dict(dx=-15, dy=-32, anchor='end'),
    'Porte de la Villette': dict(dx=-15, dy=-32, anchor='end'),
    'Corentin Cariou': dict(dx=-15, dy=-32, anchor='end'),
    'Crimée': dict(dx=-15, dy=-32, anchor='end'),
    'Riquet': dict(dx=-15, dy=-32, anchor='end'),
    'Louise Michel': dict(dx=-14, dy=1, anchor='end'),
    'Porte de Champerret': dict(dx=-14, dy=1, anchor='end'),
    'Pereire': dict(dx=-14, dy=1, anchor='end'),
    'Wagram': dict(dx=-14, dy=1, anchor='end'),
    'Malesherbes': dict(dx=-14, dy=1, anchor='end'),
    'Charenton–Écoles': dict(dx=-14, dy=1, anchor='end'),
    'Liberté': dict(dx=-14, dy=1, anchor='end'),
    'Porte de Charenton': dict(dx=-14, dy=1, anchor='end'),
    'Porte Dorée': dict(dx=-14, dy=1, anchor='end'),
    'Michel Bizot': dict(dx=-14, dy=1, anchor='end'),
    'Aimé Césaire': dict(dx=15, dy=-1, anchor='start'),
    'Front Populaire': dict(dx=15, dy=-1, anchor='start'),
    'Porte de la Chapelle': dict(dx=15, dy=-1, anchor='start'),
    'Monceau': dict(dx=-15, dy=-32, anchor='end'),
    'Courcelles': dict(dx=-15, dy=-32, anchor='end'),
    'Ternes': dict(dx=-15, dy=-32, anchor='end'),
    'Aubervilliers–Pantin–Quatre Chemins': dict(dx=-15, dy=-32, anchor='end', wrap=False, sx=0.87),
    'Richelieu–Drouot': dict(dx=11, dy=-89, anchor='start', sx=0.84),
    'Bir-Hakeim': dict(dx=15, dy=-29, anchor='start'),
    'Dupleix': dict(dx=-21, dy=1, anchor='end'),
    'Temple': dict(dx=-29, dy=-15, anchor='end'),
    'Dugommier': dict(dx=0, dy=-45, anchor='middle'),
    'Michel-Ange–Molitor': dict(dx=-15, dy=-68, anchor='end'),
    'Louvre–Rivoli': dict(dx=-17, dy=-71, anchor='middle'),
    'Mouton-Duvernet': dict(dx=-13, dy=-14, anchor='end'),
    'Alésia': dict(dx=-13, dy=-14, anchor='end'),
    "Porte d'Orléans": dict(dx=-13, dy=-14, anchor='end'),
    'Mairie de Montrouge': dict(dx=-13, dy=-14, anchor='end'),
    'Barbara': dict(dx=-13, dy=-14, anchor='end'),
    'Mairie de Montreuil': dict(dx=17, dy=-9, anchor='start'),
    'Châtillon–Montrouge': dict(dx=17, dy=2, anchor='start'),
    "Gare de l'Est": dict(dx=-20, dy=26, anchor='end'),
    "Château d'Eau": dict(dx=13, dy=-3, anchor='start'),
    "Porte d'Italie": dict(dx=13, dy=-14, anchor='start'),
    'Odéon': dict(dx=49, dy=-40, anchor='start', sx=0.82),
    'Saint-Germain-des-Prés': dict(dx=23, dy=-1, anchor='start', wrap=False, sx=0.84),
    'Saint-Sulpice': dict(dx=17, dy=12, anchor='start'),
    'Charles Michels': dict(dx=0, dy=-69, anchor='middle'),
    'Marx Dormoy': dict(dx=15, dy=-1, anchor='start', wrap=False, sx=1),
    'Opéra': dict(dx=-34, dy=-17, anchor='end'),
    'Château de Vincennes': dict(dx=0, dy=-46, anchor='middle'),
    'Daumesnil': dict(dx=36, dy=-13, anchor='start'),
    'Couronnes': dict(dx=19, dy=-23, anchor='start'),
    'Ménilmontant': dict(dx=16, dy=-27, anchor='start'),
    'George V': dict(dx=-14, dy=1, anchor='end'),
    'Kléber': dict(dx=-13, dy=-14, anchor='end'),
    'Boissière': dict(dx=-13, dy=-14, anchor='end'),
    'Château-Landon': dict(dx=6, dy=12, anchor='middle'),
    'Bercy': dict(dx=-38, dy=-20, anchor='end'),
    'Louis Blanc': dict(dx=-15, dy=-44, anchor='end'),
    'Madeleine': dict(dx=-32, dy=-15, anchor='end'),
    'Cluny–La Sorbonne': dict(dx=15, dy=-45, anchor='start'),
    'Rue du Bac': dict(dx=-12, dy=-15, anchor='end'),
    'Hôpital Bicêtre': dict(dx=-17, dy=-36, anchor='end'),
    'Philippe Auguste': dict(dx=15, dy=-29, anchor='start'),
    'Alexandre Dumas': dict(dx=16, dy=-9, anchor='start'),
    'Mabillon': dict(dx=2, dy=-45, anchor='middle', sx=0.85),
    'Invalides': dict(dx=-25, dy=-20, anchor='end'),
    'Javel–André Citroën': dict(dx=2, dy=13, anchor='middle'),
    'Jussieu': dict(dx=13, dy=-41, anchor='start'),
    'Mirabeau': dict(dx=0, dy=-45, anchor='middle'),
    'Gare du Nord': dict(dx=-41, dy=-15, anchor='end'),
    'Edgar Quinet': dict(dx=16, dy=-30, anchor='start'),
    "Mairie d'Ivry": dict(dx=20, dy=-15, anchor='start'),
}
ANGLES = {'Invalides': 90, 'Louis Blanc': 0}                                                          # 一竖（横）一斜的换乘站，胶囊顺着竖（横）的那条
ICONS = {MPN: dict(dx=-149, dy=47)}                                                                # 图标单独放：圆正下方的空档
NO_ROUND = {'Botzaris'}                                                                            # 分岔口：主线和支线都从站心出，不倒圆角

# 图例标志（地铁图和全图共用）：外形是巴黎市徽上的鸢尾花，对应南京地铁标志的市花梅花；
# 里面取 RATP 标志的结构——环城路的圆环被塞纳河穿过，河道同时是一张仰望的侧脸——改成南京标志那种等粗白线
LOGO = '<path d="M0 -54C6 -45 17 -38 17.5 -25C24 -37 42 -38 50 -24C58 -9 53 14 37 24C39 18 38 13 33.5 11C33 19 29 28 21 33.5C22 37 25 40 30 42C21 46 8 44 0 54C-8 44 -21 46 -30 42C-25 40 -22 37 -21 33.5C-29 28 -33 19 -33.5 11C-38 13 -39 18 -37 24C-53 14 -58 -9 -50 -24C-42 -38 -24 -37 -17.5 -25C-17 -38 -6 -45 0 -54z" fill="#1a9c88"/><g transform="translate(0 3)" fill="none" stroke-linejoin="round"><circle r="23.4" stroke="#fff" stroke-width="8.4"/><path d="M-41 -13C-34 -17 -26 -15 -19 -9.6C-14 -5.8 -9 -8.6 -4.4 -9.6L-3 .2L4.8 2.2L5.4 9L12.6 11C7.8 19 5.8 27 6.2 38" stroke="#1a9c88" stroke-width="15.4"/><path d="M-41 -13C-34 -17 -26 -15 -19 -9.6C-14 -5.8 -9 -8.6 -4.4 -9.6L-3 .2L4.8 2.2L5.4 9L12.6 11C7.8 19 5.8 27 6.2 38" stroke="#fff" stroke-width="7.4"/></g>'
# 单向区间：10 号线西端、7bis 东端的环
ONEWAY = [('10', 'Javel–André Citroën', "Église d'Auteuil"), ('10', "Église d'Auteuil", 'Michel-Ange–Auteuil'), ('10', 'Michel-Ange–Auteuil', "Porte d'Auteuil"), ('10', "Porte d'Auteuil", 'Boulogne–Jean Jaurès'), ('10', 'Boulogne–Jean Jaurès', 'Michel-Ange–Molitor'), ('10', 'Michel-Ange–Molitor', 'Chardon-Lagache'), ('10', 'Mirabeau', 'Javel–André Citroën'), ('7bis', 'Botzaris', 'Place des Fêtes'), ('7bis', 'Place des Fêtes', 'Pré-Saint-Gervais'), ('7bis', 'Danube', 'Botzaris')]
