"""巴黎图的手工走线：每个换乘站、每个拐点站的位置都是逐个定的，不是搜索出来的。
只写“定点”；两个定点之间的站在直线上匀开。坐标单位是像素，最后统一乘 SCALE、平移。
骨干：
  · 9 号线 米罗梅尼尔—共和 一条横线；8 号线从歌剧院斜着并进来，同行到共和才分开
  · 1 号线 香榭丽舍—圣保罗 一条横线；2 号线 维利耶—拉沙佩勒 一条横线
  · 4 号线 马尔卡代—列奥米尔 一条竖线，沙特莱—蒙帕纳斯 一条斜线；7 号线 沙特莱—伊夫里 一条竖线
  · 13 号线 米罗梅尼尔—蒙帕纳斯、12 号线 圣拉扎尔—田野圣母院 各一条竖线；14 号线 金字塔—贝尔西 一条斜线
  · 11 号线 朗布托—美丽城 一条斜线
"""
SCALE = 0.95
FIX = {
    # 圣拉扎尔—歌剧院—马德莱娜：歌剧院正上方是绍塞当坦，左上右上是阿弗尔、黎塞留，三条线从三个方向汇到一点
    'Saint-Lazare': (1400, 1580), 'Havre–Caumartin': (1520, 1700), "Chaussée d'Antin–La Fayette": (1650, 1700), 'Richelieu–Drouot': (1780, 1700), 'Opéra': (1650, 1830),
    'Miromesnil': (1280, 1700), 'Saint-Augustin': (1345, 1700), 'Madeleine': (1400, 2080), 'Pyramides': (1650, 2080),
    'Strasbourg–Saint-Denis': (2110, 1700), 'République': (2320, 1700), 'Réaumur–Sébastopol': (2110, 1830), 'Arts et Métiers': (2190, 1830),
    # 1 号线横轴
    'Champs-Élysées–Clemenceau': (1280, 2330), 'Concorde': (1400, 2330), 'Palais Royal–Musée du Louvre': (1650, 2330), 'Châtelet': (1900, 2330), 'Hôtel de Ville': (2040, 2330),
    'Saint-Paul': (2180, 2330), 'Bastille': (2320, 2470), 'Gare de Lyon': (2320, 2750), 'Reuilly–Diderot': (2460, 2610), 'Nation': (2845, 2225), 'Château de Vincennes': (3185, 2225),
    'Franklin D. Roosevelt': (965, 2015), 'Charles de Gaulle–Étoile': (655, 1705), 'La Défense': (343, 1393),
    # 2 号线
    'Porte Dauphine': (545, 1815), 'Villiers': (1090, 1270), 'Rome': (1550, 1270), 'Place de Clichy': (1710, 1270), 'Pigalle': (1910, 1270), 'Barbès–Rochechouart': (2110, 1270), 'La Chapelle': (2270, 1270),
    'Stalingrad': (2370, 1370), 'Jaurès': (2490, 1370), 'Belleville': (2490, 1530), 'Père Lachaise': (2660, 1700), 'Alexandre Dumas': (2845, 1885),
    # 3、3bis、11
    'Pont de Levallois–Bécon': (726, 906), 'Gambetta': (2830, 1700), 'Gallieni': (3000, 1700), 'Porte des Lilas': (3000, 1530), 'Place des Fêtes': (2830, 1530),
    'Rambuteau': (2040, 1980), 'Rosny-Bois-Perrier': (3364, 1166),
    # 4 号线
    'Porte de Clignancourt': (2110, 910), 'Marcadet–Poissonniers': (2110, 1070), 'Gare du Nord': (2110, 1370), "Gare de l'Est": (2110, 1490), 'Les Halles': (1900, 2040), 'Odéon': (1650, 2580),
    'Montparnasse–Bienvenüe': (1280, 2950), 'Raspail': (1390, 3060), 'Denfert-Rochereau': (1460, 3130), 'Bagneux–Lucie Aubrac': (1460, 3510),
    # 5 号线
    'Bobigny–Pablo Picasso': (2861, 999), 'Oberkampf': (2440, 1820), 'Bréguet–Sabin': (2440, 2350), 'Quai de la Rapée': (2020, 2770), "Gare d'Austerlitz": (2020, 2950), 'Saint-Marcel': (2020, 3010),
    "Place d'Italie": (1900, 3130),
    # 6 号线
    'Trocadéro': (655, 2325), 'La Motte-Picquet–Grenelle': (1030, 2700), 'Pasteur': (1155, 2825), 'Falguière': (1225, 2895), 'Chevaleret': (2060, 3130), 'Bercy': (2380, 2810), 'Daumesnil': (2660, 2810), 'Bel-Air': (2845, 2625),
    # 7、7bis
    'La Courneuve–8 Mai 1945': (2741, 999), 'Louis Blanc': (2370, 1490), 'Le Peletier': (1860, 1490), 'Jussieu': (1900, 2830), 'Maison Blanche': (1900, 3350), "Porte d'Italie": (1900, 3465), "Mairie d'Ivry": (1900, 3710), 'Villejuif–Louis Aragon': (2108, 3558),
    'Buttes Chaumont': (2670, 1370), 'Botzaris': (2750, 1450), 'Pré-Saint-Gervais': (2910, 1450),
    # 8、9、10
    'Pointe du Lac': (3270, 3420), 'Invalides': (1280, 2450), 'Balard': (770, 2960),
    'La Muette': (515, 2325), 'Michel-Ange–Auteuil': (365, 2475), 'Michel-Ange–Molitor': (365, 2700), 'Pont de Sèvres': (105, 2960), 'Mairie de Montreuil': (3157, 1913),
    'Boulogne–Pont de Saint-Cloud': (60, 2700), 'Boulogne–Jean Jaurès': (140, 2700), 'Javel–André Citroën': (590, 2700), 'Duroc': (1280, 2700), 'Sèvres–Babylone': (1400, 2580), 'Assemblée Nationale': (1400, 2431), 'Cité': (1827, 2403), 'Mirabeau': (490, 2700),
    # 12、13、14
    "Mairie d'Aubervilliers": (2370, 810), 'Notre-Dame-de-Lorette': (1600, 1580), 'Notre-Dame-des-Champs': (1400, 2950), 'Rennes': (1400, 2700), "Mairie d'Issy": (843, 3137),
    'Saint-Denis–Université': (1710, 580), 'Mairie de Saint-Ouen': (1710, 840), 'La Fourche': (1710, 1190), 'Porte de Clichy': (1535, 1015), 'Les Courtilles': (1315, 795), 'Châtillon–Montrouge': (916, 3314),
    'Saint-Denis–Pleyel': (1775, 775), 'Pont Cardinet': (1400, 1150), 'Cour Saint-Émilion': (2380, 2870), "Aéroport d'Orly": (1588, 3662),
}


def positions(T):
    miss = [k for k in FIX if k not in T['stations']]
    assert not miss, miss
    P = {}
    for L in T['lines'].values():
        for seq in [L['main']] + L['branches']:
            last = None
            for i, k in enumerate(seq):
                if k not in FIX: continue
                if last is not None:
                    (x0, y0), (x1, y1) = FIX[seq[last]], FIX[k]; dx, dy = x1 - x0, y1 - y0
                    assert dx == 0 or dy == 0 or abs(dx) == abs(dy), f'{seq[last]} → {k} 不是横竖斜：{dx},{dy}'
                    for j in range(last, i + 1): P[seq[j]] = ((x0 + dx * (j - last) / (i - last)) * SCALE, (y0 + dy * (j - last) / (i - last)) * SCALE)
                last = i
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
    (['Pasteur', 'Montparnasse–Bienvenüe'], {'6': 'NE', '12': 'SW'}),
    (['Montparnasse–Bienvenüe', 'Denfert-Rochereau'], {'6': 'NE', '4': 'SW'}),                  # 6 往东、4 往南
]
PAIRED_MID = {'Grands Boulevards': 'N', 'Bonne Nouvelle': 'N', 'Raspail': 'NE'}                 # 并排段中间的换乘站，胶囊横跨两条线
HUBS = ['Saint-Lazare', 'Opéra', 'Madeleine', 'Concorde', 'Châtelet', 'République', 'Strasbourg–Saint-Denis', "Gare de l'Est", 'Montparnasse–Bienvenüe',
        'Stalingrad', 'Jaurès', 'Bastille', 'Nation', 'Charles de Gaulle–Étoile', "Place d'Italie"]
WOODS = {'布洛涅森林': (400, 2090, 105, 300), '万塞讷森林': (3090, 2590, 230, 260)}                # 中心 x、y，宽、高

# 河也是手工画的：只要求每个站在对的一岸、河从对的两站之间穿过。塞纳河从右下（上游）画到左上，马恩河从汇流处往东。
SEINE = [(2600, 4400), (2600, 3180), (2285, 2865), (2025, 2865), (1860, 2700), (1860, 2430), (1825, 2395), (840, 2395), (195, 3040), (40, 3040), (-60, 2940), (-60, 1952),
         (500, 1392), (500, 900), (620, 780), (810, 780), (1030, 1000), (1384, 1000), (1500, 884), (1500, 710), (1430, 640), (-900, 640)]
MARNE = [(2600, 3250), (2780, 3250), (2980, 3050), (4600, 3050)]
ISLES = [((1790, 2395), (1, 0), 120), ((1860, 2560), (0, 1), 100)]                                 # 西岱岛、圣路易岛：中心、走向、长
WATER_NAMES = [('塞纳河', 1120, 2395, False), ('塞纳河', 2600, 3420, True), ('马恩河', 3180, 3050, False)]
WRAP = {'Saint-Augustin': '圣奥古\n斯丁', 'Jacques Bonsergent': '雅克·\n邦塞尔让', 'Saint-Placide': '圣普拉\n西德', 'Campo-Formio': '坎波福\n尔米奥'}                # 夹在两条线之间的站名，手工断行
BADGES = {'6': [dict(at='start', dx=0, dy=-18), dict(at='end', dx=46, dy=152)],                         # 星形广场放正上方的空档，民族站排在 2 的下面
          '3bis': [dict(at='end', dx=17, dy=-122)], '11': [dict(at='start', dx=136, dy=-105), dict(at='end')]}       # 3bis 全线 4 站标一处就够；11 号线起点的线号上移，把圆边让给“沙特莱”
# 逐个手工定的站名：相对站点的位置（dx 是锚点，dy 是文字顶边）；其余的由 tools/assign-labels.mjs 围着它们摆
PINS = {
    'Notre-Dame-de-Lorette': dict(dx=8, dy=14, anchor='middle'), "Trinité–d'Estienne d'Orves": dict(dx=44, dy=-76, anchor='middle'),
    "Chaussée d'Antin–La Fayette": dict(dx=6, dy=-69, anchor='end', wrap=False), 'Jacques Bonsergent': dict(dx=14, dy=24, anchor='end'),
    'Saint-Placide': dict(dx=-16, dy=-42, anchor='end'), 'Montparnasse–Bienvenüe': dict(dx=-65, dy=-14, anchor='end'), 'Falguière': dict(dx=-22, dy=-6, anchor='end'),
    'Michel-Ange–Molitor': dict(dx=-20, dy=-70, anchor='end'),
    'Père Lachaise': dict(dx=26, dy=-44, anchor='start'),
    'Campo-Formio': dict(dx=24, dy=-8, anchor='start'), 'Strasbourg–Saint-Denis': dict(dx=-14, dy=-67, anchor='end', wrap=False), 'Bonne Nouvelle': dict(dx=0, dy=33, anchor='middle'),
    "Aéroport d'Orly": dict(dx=-17, dy=-14, anchor='end'),
    'Buzenval': dict(dx=17, dy=6, anchor='start'),
}
