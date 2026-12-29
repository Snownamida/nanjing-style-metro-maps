"""里昂（地铁 A–D、缆车、电车 T1–T7、机场快线）的手工走线。每个换乘站、拐点站逐个定；两个定点之间的站匀开。
骨干：
  · D → T2/T5 → T5：里昂老城—白谷仓—信风—欧洲展览中心 一条横线
  · T2：佩拉什—维永 一条横线；T6：德布尔—梅尔莫兹 一条横线，拉埃内克—拉杜瓦 一条竖线
  · T1 自由—帕尔迪厄、T3/机场快线 维莱特—梅济约 同一高度的两条横线
  · A 屈伊尔—汇流博物馆（C、A、T1/T2 相接）、B 布罗托—热尔兰、T4 第一大学—卢米埃尔 三条竖线；D 白谷仓—韦尼雪 一条竖线
"""
XA, XG, XB = 0, 250, 570                 # 半岛竖轴（C/A/T1T2）；吉约蒂埃；B 线
DX = 180; XT4 = XB + DX                  # T4 竖轴；B、T1 斜着并过去的距离
YA, YV = 0, 360                          # A 线横轴；帕尔迪厄横轴
YD = YV + 210                            # D 线横轴
YP = YD + 345                            # 佩拉什—维永横轴（T2）
XVI = XT4 + 85; XD = XVI + YP - YD       # 维永；白谷仓、D 南段
YL = YP + 90; K = 130; YG = YL + K      # 卢米埃尔；德布尔—梅尔莫兹横轴（T6）
XC = XT4 + K                             # 博维萨日
YVE = YG + XD - XC                       # 韦尼雪站：T4 斜线正好落到 D 线
X6 = XD + 150                            # T6 竖轴
YU = YA - 195                            # 拉杜瓦横轴
XF = X6 + 170; YBN = 180; XS = XF + YBN    # A 线斜到博纳韦（YBN）就拐直，竖着进拉苏瓦； 弗拉谢；拉苏瓦
XAZ = X6 + 369                           # 信风
E = 88                                   # 东段站距
VL = (-297, YD)
XDR, XDC, XDG = XS + 87, XS + 191, XS + 283                       # 代西讷-罗斯福、中心、大湖
XZI = XS + 672; XAP = XZI + 170          # 梅济约-工业区；机场
FIX = {
 'Cuire': (XA, -248), 'Hôtel de Ville - Louis Pradel': (XA, YA), 'Bellecour': (XA, YD), 'Cordeliers': (XA, YD * .5), 'Perrache': (XA, YP), 'Ampère - Victor Hugo': (XA, YD + (YP - YD) * .5),
 'Foch': (XA + 260, YA), 'Charpennes - Charles Hernu': (XT4, YA), 'République - Villeurbanne': (XT4 + (X6 - XT4) / 2, YA), 'Gratte-Ciel': (X6, YA), 'Flachet - Alain Gilles': (XF, YA), 'Vaulx-en-Velin - La Soie': (XS, YV),
 'Brotteaux': (XB, YA + DX), 'Gare Part-Dieu - Vivier Merle': (XB, YV), 'Saxe - Gambetta': (XB, YD), 'Jean Macé': (XB, YP), 'Debourg': (XB, YG), 'Stade de Gerland—Le LOU': (XB, YG + 95), "Gare d'Oullins": (XB - 368, YG + 463), 'Saint-Genis-Laval Hôpital Lyon Sud': (XB - 368 - 240, YG + 463),
 'Vieux Lyon - Cathédrale Saint-Jean': VL, 'Gorge de Loup': (VL[0] - 115, YD - 115), 'Valmy': (VL[0] - 115, YD - 190), 'Gare de Vaise - Gérard Collomb': (VL[0] - 115, YD - 265),
 'Guillotière - Gabriel Péri': (XG, YD), 'Garibaldi': (XB + 115, YD), 'Grange Blanche': (XD, YD), 'Mermoz - Pinel': (XD, YG), 'Gare de Vénissieux': (XD, YVE),
 'Fourvière': (VL[0], YD - 105), 'Minimes - Théâtres romains': (VL[0] - 65, YD + 65), 'Saint-Just': (VL[0] - 110, YD + 110),
 'Hôtel de Région Montrochet': (XA, YP + 3 * (YG - YP) / 4), 'Musée des Confluences': (XA, YG), 'Halle Tony Garnier': (XA + 224, YG),
 'Quai Claude Bernard': (XA + 193, YP - 193), "Rue de l'Université": (XG, YP - XG), 'Saint-André': (XG, YP - XG - 48), 'Laurent Bonnevay - Astroballe': (XS, YBN), 'Cusset': (XF + YBN / 2, YBN / 2), 'Liberté': (XG, YV), 'Collège Bellecombe': (XT4, YA + 98), 'Thiers - Lafayette': (XT4, YV - DX), 'Université Lyon 1': (XT4, YU), 'La Doua - Gaston Berger': (X6, YU), 'INSA - Einstein': (X6 + 97, YU), 'Croix-Luizet': (X6 + 200, YU), 'IUT - Feyssine': (X6 + 302, YU),
 'Centre Berthelot - Sciences Po Lyon': (XA + 300, YP), "Jet d'eau - Mendès France": (XT4, YP), 'Villon': (XVI, YP), 'Desgenettes': (X6, YD), 'Essarts-Iris': (X6 + 102, YD), 'Les Alizés': (XAZ, YD), 'Saint-Priest - Bel Air': (XAZ, YD + 13 * 64),
 'Eurexpo': (XAZ + 4 * 104, YD),
 'Gare Part-Dieu - Villette': (XT4, YV), 'Dauphiné - Lacassagne': (XT4 + 181, YV), 'Reconnaissance - Balzac': (XT4 + 348, YV), 'Bel Air - Les Brosses': (X6 + 206, YV), 'Gare de Villeurbanne': (X6, YV), 'Décines Roosevelt': (XDR, YV), 'Décines Centre': (XDC, YV), 'Décines Grand Large': (XDG, YV),
 'Meyzieu Gare': (XDG + 165, YV), 'Meyzieu Lycée Beltrame': (XDG + 283, YV), 'Meyzieu - Z.I.': (XZI, YV), 'Meyzieu les Panettes': (XZI + 64, YV), 'Aéroport Lyon Saint-Éxupéry': (XAP, YV + 265),      # 莱帕内特离工业区只有三百米；机场快线从它北面绕过去再往南，两线不交叉，机场比欧洲展览中心还靠南
 'Décines - OL Vallée': (XDG, YV + 103),
 'Saxe-Préfecture': (XG + 75, YV), 'Palais de Justice - Mairie du 3e': (XG + 144, YV), 'Part-Dieu - Auditorium': (XG + 230, YV),    # 音乐厅往左让，帕尔迪厄的站名下面只剩空线
 'Archives - Parc Mandela': (XT4, YV + 82), 'Manufacture Montluc': (XT4, YV + 155), 'Lycée Colbert': (XT4, YD + 150),          # D 线在蒙吕克和柯尔贝尔之间穿过
 'Sans Souci': (XB + 266, YD), 'Monplaisir - Lumière': (XB + 418, YD), 'Garibaldi Berthelot': (XB + 64, YP), 'Route de Vienne': (XB + 122, YP),
 'Kimmerling - Genêts': (X6, YV + 55), 'Hôpitaux Est - Pinel': (X6, YV + 107), 'Vinatier': (X6, YV + 157), 'Bachut - Mairie du 8e': (XVI + 107, YP - 107), 'Jean XXIII - Maryse Bastié': (XVI + 209, YP - 209),
 'Challemel Lacour - Artillerie': (XB + 74, YG), 'Moulin à Vent': (XB + 131, YG), 'Petite Guille': (XB + 188, YG), 'Beauvisage - Pressensé': (XB + 243, YG),
 'Lycée Lumière': (XT4, YL), 'États-Unis - Tony Garnier': (XT4 + 48, YL + 48), 'Beauvisage - C.I.S.L.': (XC, YG), 'Grange Rouge - Santy': (XC + 112, YG), 'Mermoz - Californie': (XC + 172, YG), 'Mermoz - Moselle': (XC + 232, YG), 'Marcel Houël - Hôtel de Ville': (XD, YVE + 120), 'Hôpital Feyzin Vénissieux': (XD - 8 * 72, YVE + 120),
 'Essarts - Laënnec': (X6, YG - 150),
}
BENDS = {'RX': ('Aéroport Lyon Saint-Éxupéry', (XAP, YV))}      # 不在站上的折点：{线: (折点后面的站, 坐标)}，在图上叫 _线名
WT = 10                                  # 电车线宽；地铁和机场快线 15.4，缆车 12
H = 6; F = 12; RX, TD = 24, 3    # 电车线细，并排两条中心距 12。 机场快线在上、T3 在下，从维莱特到梅济约各是一条不跳级的直线；中间的缝让 T3 的胶囊碰不到快线。 并排两线各让 H；机场快线多让一点，不停的站胶囊碰不到它（拉苏瓦以西、以东）
# (区间两端, {线: 偏移})
PAIRS = [
 (('Perrache', 'Hôtel de Région Montrochet'), {'T1': (-H, 0), 'T2': (H, 0)}),                          # T1 往下还要往西岸的线上走，T2 到此为止
 (('Thiers - Lafayette', 'Charpennes - Charles Hernu'), {'T1': (-H, 0), 'T4': (H, 0)}),
 (('Charpennes - Charles Hernu', 'Université Lyon 1'), {'T1': (-H, 0), 'T4': (H, 0)}),
 (('Université Lyon 1', 'IUT - Feyssine'), {'T1': (0, -H), 'T4': (0, H)}),
 (('Grange Blanche', 'Les Alizés'), {'T5': (0, -H), 'T2': (0, H)}),
 (('Gare Part-Dieu - Villette', 'Vaulx-en-Velin - La Soie'), {'RX': (0, -RX), 'T3': (0, TD)}),
 (('Vaulx-en-Velin - La Soie', '_RX'), {'RX': (0, -RX)}),
 (('Meyzieu - Z.I.', 'Meyzieu les Panettes'), {'T3': (0, TD)}),
 (('Vaulx-en-Velin - La Soie', 'Meyzieu - Z.I.'), {'RX': (0, -RX), 'T3': (0, TD), 'T7': (0, F + TD)}),
]
HUBS = ['Perrache', 'Charpennes - Charles Hernu', 'Vieux Lyon - Cathédrale Saint-Jean', 'Gare Part-Dieu - Villette', 'Grange Blanche', 'Desgenettes', 'Debourg', 'La Doua - Gaston Berger', 'Vaulx-en-Velin - La Soie']
HUB_R = {'Vaulx-en-Velin - La Soie': 30, 'Gare Part-Dieu - Villette': 24}                                         # 三条并排线，圆要罩住
NODE = {'Université Lyon 1': (7, 7, 43.4, 45), 'Gare Part-Dieu - Villette': (0, (TD - RX) / 2, None, 0), 'Gare de Villeurbanne': (0, TD, None, 0), 'Décines Roosevelt': (0, H + TD, 38.4, 90), 'Décines Centre': (0, H + TD, 38.4, 90), 'Décines Grand Large': (0, H + TD, 38.4, 90), 'Meyzieu - Z.I.': (1.5, (TD - RX) / 2, 53.4, 90), 'Vaulx-en-Velin - La Soie': (0, -5.9, None, 0)}
Z = {'A': 20}                             # A 线压在最上面：斜着进拉苏瓦时不被机场快线切掉一角      # 手工定的胶囊：中心偏移、长、角度；只套停站的线
RHONE = [(4000, -318), (335, -318), (130, -113), (130, YG + 285), (2500, YG + 285 + 2370)]
SAONE = [(-1500, -1395), (-180, -75), (-180, YG - 25), (430, YG + 585)]          # 汇流后顺着罗讷河多画一段，接缝处没有缺口
CANAL = [(XF + 275, -318), (XF + 275 + 478, 160), (4000, 160)]
RAIL = ['Perrache', 'Gare Part-Dieu - Vivier Merle', 'Gare Part-Dieu - Villette', 'Gare de Vaise - Gérard Collomb', 'Gare de Vénissieux', "Gare d'Oullins", 'Jean Macé', 'Gorge de Loup']
ANGLES = {'Gare Part-Dieu - Vivier Merle': 0, 'Mermoz - Pinel': 0, 'Hôtel de Ville - Louis Pradel': 90, 'Thiers - Lafayette': 0}
L_ = lambda dy, x=-13, **k: dict(dx=x, dy=dy, anchor='end', **k)
R_ = lambda dy, x=13, **k: dict(dx=x, dy=dy, anchor='start', **k)
MID = lambda dy, x=0, **k: dict(dx=x, dy=dy, anchor='middle', **k)
PINS = {
 'Brotteaux': R_(9, 17), 'Saint-André': R_(-15),
 # 半岛
 'Cuire': L_(-15, -17), 'Hénon': L_(-15), 'Croix-Rousse': L_(-15), 'Croix-Paquet': L_(-15), 'Hôtel de Ville - Louis Pradel': L_(-24, -16, sx=.9), 'Gare de Vaise - Gérard Collomb': R_(-24, 17), 'Saint-Just': L_(-15, -20), "Gare d'Oullins": R_(21, -13), 'Oullins Centre': MID(21), 'Cordeliers': L_(-15), 'Ampère - Victor Hugo': L_(-31),
 'Place des Archives': L_(-15, -31), 'Sainte-Blandine': L_(-15, -31), 'Hôtel de Région Montrochet': L_(-27, -31), 'Musée des Confluences': MID(21),
 'Vieux Lyon - Cathédrale Saint-Jean': L_(-37, -56), 'Minimes - Théâtres romains': R_(-2), 'Fourvière': R_(-15, 17), 'Gorge de Loup': L_(-15, -15), 'Saint-Genis-Laval Hôpital Lyon Sud': R_(-83, -14),
 # T1
 'Guillotière - Gabriel Péri': R_(-79, 24), 'INSA - Einstein': MID(26), 'IUT - Feyssine': MID(26), 'Perrache': L_(-15, -31), 'Liberté': L_(-20, -23), 'Saxe-Préfecture': MID(13, 6), 'Palais de Justice - Mairie du 3e': MID(-77, -4), 'Part-Dieu - Auditorium': MID(13), 'Gare Part-Dieu - Vivier Merle': L_(-106, -16, sx=.88), 'Gare Part-Dieu - Villette': R_(-97, 18), 'Route de Vienne': MID(13, -5),
 'Jean Macé': L_(20, -20), 'Place Jean Jaurès': L_(-15), "Jet d'eau - Mendès France": R_(24, 14, wrap=False), 'Lycée Lumière': L_(-9, -14), 'États-Unis - Tony Garnier': R_(-44, 17, wrap=False, sx=.9), 'Place Guichard - Bourse du Travail': R_(-33), 'Marcel Houël - Hôtel de Ville': R_(9, 26), 'Lycée Colbert': L_(-15),
 'Condorcet': R_(-15, 31), 'Le Tonkin': R_(-15, 31), 'Collège Bellecombe': R_(-13, 31), 'Thiers - Lafayette': R_(-31, 31),
 # T4、D
 'Archives - Parc Mandela': R_(-31, 16), 'Manufacture Montluc': R_(-15, 16), 'Monplaisir - Lumière': MID(-77), 'Grange Blanche': L_(-52, -28), 'Maurice Thorez': MID(13), 'Garibaldi Berthelot': MID(-68, 6), 'Gare de Vénissieux': L_(9, -15),
 # T6
 'Challemel Lacour - Artillerie': MID(-77, 5, sx=.88), 'Moulin à Vent': MID(13), 'Petite Guille': MID(-45), 'Beauvisage - Pressensé': MID(13), 'Beauvisage - C.I.S.L.': R_(-80, 2, sx=.9),
 'Grange Rouge - Santy': MID(13, 12), 'Stade de Gerland—Le LOU': R_(-4), 'Hôpital Feyzin Vénissieux': MID(-84), 'Mermoz - Californie': MID(-77, 1, sx=.9), 'Mermoz - Moselle': MID(13, 2), 'Kimmerling - Genêts': L_(-15), 'Hôpitaux Est - Pinel': L_(-15, wrap=False), 'Vinatier': L_(-15),
 'Hôtel de Ville - TNP': L_(-15, wrap=False), 'Verlaine - Tolstoï': L_(-15, wrap=False), 'Saint-Exupéry - Jaurès': L_(-15, wrap=False), 'Grandclément': L_(-15),
 # T2 南段
 'Rebufer': L_(-15), 'Parilly - Université - Hippodrome': L_(-29), 'Europe Université': L_(-15), 'Porte des Alpes': L_(-15), 'Parc Technologique': L_(-15), 'Hauts de Feuilly': L_(-15), 'Salvador Allende': L_(-15, wrap=False),
 'Alfred de Vigny': L_(-15, wrap=False), 'Saint-Priest - Hôtel de Ville': L_(-15, wrap=False), 'Esplanade des Arts': L_(-15), 'Saint-Priest - Jules Ferry': L_(-15, wrap=False), 'Cordière': L_(-15), 'Saint-Priest - Bel Air': L_(-15, -17, wrap=False),
 # T2/T5、T5
 'Ambroise Paré': MID(28, sx=.94), 'Desgenettes': R_(27, 16, sx=.85), 'Essarts-Iris': MID(-61), 'Boutasse - Camille Rousset': MID(28, -6, sx=.86), 'Hôtel de Ville - Bron': MID(-61, -4), 'Les Alizés': MID(-61, 8),
 'De Tassigny - Curial': MID(13), 'Lycée Jean-Paul Sartre': MID(-45, 0, wrap=False), 'Parc du Chêne': MID(13), 'Eurexpo': R_(-15, 19),
 # T3 / T7 / 机场快线
 'Dauphiné - Lacassagne': MID(13), 'Reconnaissance - Balzac': MID(13),
 'Vaulx-en-Velin - La Soie': L_(-75, -19, wrap=False), 'Décines Roosevelt': MID(27), 'Décines Centre': MID(27), 'Décines Grand Large': R_(14, 17), 'Meyzieu Gare': MID(13, -4), 'Meyzieu Lycée Beltrame': MID(13, 5, sx=.88), 'Meyzieu - Z.I.': MID(-99, -5), 'Meyzieu les Panettes': MID(27, 4),
 'Aéroport Lyon Saint-Éxupéry': L_(-39, -17), 'Laurent Bonnevay - Astroballe': R_(-31, 14), 'Décines - OL Vallée': R_(-15, 18, wrap=False),
}
ICONS = {'Aéroport Lyon Saint-Éxupéry': dict(dx=-96, dy=-81), 'Gare Part-Dieu - Vivier Merle': dict(dx=-54, dy=-147), 'Gare Part-Dieu - Villette': dict(dx=143, dy=-87), 'Gorge de Loup': dict(dx=-129, dy=-19), 'Gare de Vaise - Gérard Collomb': dict(dx=140, dy=-19), 'Gare de Vénissieux': dict(dx=-149, dy=6)}
WRAP = {'Reconnaissance - Balzac': '感恩-\n巴尔扎克', 'Marcel Houël - Hôtel de Ville': '马塞尔·乌埃尔-\n市政厅', 'Cuire': '屈尔', 'Vaulx-en-Velin - La Soie': '沃昂沃兰-拉苏瓦', 'Stade de Gerland—Le LOU': '热尔兰球场', 'Croix-Paquet': '克鲁瓦‐帕凯', 'Croix-Luizet': '克鲁瓦‐吕泽', 'Décines Centre': '代西讷-\n中心', 'Décines Grand Large': '代西讷-\n大湖', 'ENS Lyon': '里昂高师', 'INSA - Einstein': '应用科学学院-\n爱因斯坦', 'Challemel Lacour - Artillerie': '沙勒梅尔‐\n拉库尔-炮兵', 'Palais de Justice - Mairie du 3e': '法院-\n三区政府', 'Gare de Vaise - Gérard Collomb': '韦斯站-\n热拉尔·科隆', 'Hôtel de Région Montrochet': '大区政府-\n蒙罗谢', 'Aéroport Lyon Saint-Éxupéry': '里昂-\n圣埃克苏佩里机场', 'Guillotière - Gabriel Péri': '吉约蒂埃尔-\n加布里埃尔·佩里', 'Kimmerling - Genêts': '基默林-金雀花', 'Laurent Bonnevay - Astroballe': '洛朗·博纳韦-\n星球体育馆', 'Grange Blanche': '白谷仓', 'Valmy': '瓦尔密', 'Hôtel de Ville - Louis Pradel': '市政厅-\n路易·普拉德尔', 'Gare Part-Dieu - Vivier Merle': '帕尔迪厄站-\n维维耶‐\n梅尔勒', 'Grange Rouge - Santy': '红谷仓-\n桑蒂', 'Place Guichard - Bourse du Travail': '吉夏尔广场-\n工会大厦',
        "Jet d'eau - Mendès France": '喷泉-孟戴斯‐弗朗斯', 'Saint-Priest - Hôtel de Ville': '圣普列斯特市政厅', 'Cordière': '科尔迪埃尔', 'Lénine - Corsière': '列宁-科尔西埃尔', 'Décines Roosevelt': '代西讷-\n罗斯福', 'Saxe-Préfecture': '萨克斯-\n省政府', 'Meyzieu - Z.I.': '梅济约-\n工业区', 'Meyzieu les Panettes': '梅济约-\n莱帕内特'}
EN_WRAP = {'Reconnaissance - Balzac': 'Reconnaissance–\nBalzac', 'Gare Part-Dieu - Vivier Merle': 'Gare Part-Dieu–\nVivier Merle', 'Grange Rouge - Santy': 'Grange Rouge–\nSanty', 'Challemel Lacour - Artillerie': 'Challemel Lacour–\nArtillerie', 'Saxe-Préfecture': 'Saxe–\nPréfecture', 'Décines Roosevelt': 'Décines\nRoosevelt', 'Décines Centre': 'Décines\nCentre', 'Palais de Justice - Mairie du 3e': 'Palais de Justice–\nMairie du 3e', 'Hôtel de Ville - Louis Pradel': 'Hôtel de Ville–\nLouis Pradel', 'Place Guichard - Bourse du Travail': 'Place Guichard–\nBourse du Travail', 'Hôtel de Région Montrochet': 'Hôtel de Région\nMontrochet', 'États-Unis Viviani': 'États-Unis\nViviani', 'Gare de Vaise - Gérard Collomb': 'Gare de Vaise–\nGérard Collomb'}
BA, BZ = dict(at='start'), dict(at='end')
BADGES = {
 'A': [dict(at='start', cx=-44, cy=-44), dict(at='end', cx=36, cy=-65)], 'B': [dict(at='start', cx=-104, cy=50), BZ], 'C': [BZ], 'F1': [dict(at='end', cx=0, cy=48)], 'F2': [BZ], 'T7': [dict(at='end', cx=-45, cy=7)],      # 这几条很短，只在外端标，免得两块相同的号牌挨着
 'T1': [dict(at='start', cx=-52, cy=46), dict(at='end', cx=50, cy=0)], 'T4': [dict(at='start', cx=103, cy=0), BZ], 'T2': [dict(at='start', cx=0, cy=50), dict(at='end', cx=62, cy=0)],
 'T3': [dict(at='start', cx=-61, cy=25), dict(at='end', cx=42, cy=0)], 'RX': [dict(at='start', cx=-61, cy=-25), BZ], 'T6': [dict(at='start', cx=54, cy=46), BZ], 'T5': [dict(at='start', cx=0, cy=46)],
}
WATER_NAMES = [('索恩河', -180, YD + 150, True, 22), ('罗讷河', 130, YA + 130, True, 22), ('罗讷河', 1050, -318, False, 22), ('若纳日运河', XF + 900, 160, False, 16)]
PARK = ([(942, 110), (1222, 110), (1254, 142), (1254, 298), (1222, 330), (810, 330), (778, 298), (778, 274)], 1040, 226, 30)      # 金头公园：顺着罗讷河岸，占满河与 T1 之间的空处（成图像素；地名中心 x、y、字号）
NOTES = ('非官方地图 · 南京地铁风格 · 线路走向为手工设计，不按比例', '含地铁、缆车、电车与机场快线，只标同站换乘', '2026 年 12 月 · 法文站名与站序 © OpenStreetMap 贡献者 · 中文站名多为自译', '制图：两杯抹茶牛奶')
LEGEND = (0, YG + 463 + 14, 880, 4, .88)
TITLE = (None, YG - 104, 78)             # 横向和图例对齐
COMPASS = (XZI + 149, -110)
MARGIN = (170, 60, 88, 105)
