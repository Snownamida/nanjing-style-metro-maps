"""巴黎全网图的手工走线（地铁、RER、市郊铁路、电车……，范围同 RATP 图）。
坐标沿用地铁版的基准单位，最后乘 K。站序里的数字 = 从这里起这条线离公共轴线让开多少像素：
横线向下为正，竖线向右为正，右下斜向（\\）往右上为正，右上斜向（/）往右下为正。换位只在枢纽里或拐弯处发生。"""
import json, os, sys
K = 1.45
W = {'m': 15.4, 'r': 17, 's': 12, 't': 8}
def kind(l): return 'r' if l in 'ABCDE' else 's' if l in 'HJKLNPRUV' else 'm' if l[0].isdigit() else 't'
RP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', '..', ''); from paris import design as D
T = json.load(open(RP + 'reference/paris/topology.json'))
F = dict(D.FIX); _M = sum(D.FIX['Montparnasse–Bienvenüe']); _C = D.FIX['Porte de Clichy'][1] - D.FIX['Porte de Clichy'][0]; HX = D.HX; X = D.CX; X13 = D.X13
F.update({'Porte Maillot': (663, 1576), 'Pereire': (1031, 1207), 'Porte de Champerret': (948, 1124), 'Pigalle': (1830, D.FIX['Pigalle'][1]), 'Saint-Georges': (1830, 1410), 'Notre-Dame-de-Lorette': (1683, 1576), 'Marcadet–Poissonniers': (2025, 1234), 'Porte de Clignancourt': (1970, 1124), 'Simplon': (2025, 1194), 'Marx Dormoy': (2110, 1149), 'Abbesses': (1830, 1290), 'Lamarck–Caulaincourt': (1830, 1256), 'Jules Joffrin': (1910, 1234), 'Anvers': (1885, D.FIX['Pigalle'][1]), 'Grands Boulevards': (1800, 1700), 'Bonne Nouvelle': (1945, 1700),
 'Porte de la Chapelle': (2135, 1124), "Mairie d'Aubervilliers": (2330, 929), 'Les Halles': (1860, 1951), 'Cité': (1732, 2242), 'Pont Marie': (HX, 2306), 'Sully–Morland': (HX, 2366), 'La Muette': (663, 2167), 'Bir-Hakeim': (865, 2304), 'Assemblée Nationale': (X, 2360), 'Solférino': (X, 2404), 'Rue du Bac': (X, 2446), 'Pont Cardinet': (X, 1290),
 'Porte de la Villette': (2523, 1124), 'La Courneuve–8 Mai 1945': (2747, 900), 'Porte de Pantin': (2602, 1178), 'Bobigny–Pablo Picasso': (3110, 1008), 'Hoche': (2659, 1178), 'Église de Pantin': (2728, 1178), 'Bobigny–Pantin–Raymond Queneau': (2797, 1178), 'Porte de Bagnolet': (2939, 1700), 'Gallieni': (3060, 1700), 'Porte de Montreuil': (2939, 2124), 'Mairie de Montreuil': (D.FIX['Mairie de Montreuil'][0], 5063 - D.FIX['Mairie de Montreuil'][0]), 'Buzenval': (2832, 2231), 'Porte de Vincennes': (2939, 2298), 'Château de Vincennes': (3080, 2439),
 'Porte Dorée': (2650, 2740), 'Porte de Charenton': (2590, 2800), 'Pointe du Lac': (3130, 3340), 'Bibliothèque François Mitterrand': (2032, 2937), "Porte d'Orléans": (1509, 3264), 'Bagneux–Lucie Aubrac': (1509, 3480),
 "Porte d'Italie": (1865.9, 3264), 'Porte de Choisy': (1995, 3264), "Porte d'Ivry": (2126, 3264), "Mairie d'Ivry": (2226, 3364), 'Porte de Vanves': (1200, 3000), 'Gaîté': (1200, 2774), 'Châtillon–Montrouge': (980, 3220),
 'Saint-Denis–Porte de Paris': (1856.5, 646.5), 'Basilique de Saint-Denis': (1933, 570), 'Saint-Denis–Université': (2033, 470), 'Les Courtilles': (924, 570), 'Carrefour Pleyel': (1623, 880), 'Saint-Denis–Pleyel': (1700, 902.5), 'Saint-Ouen': (1565.5, 1037),
 'Le Kremlin-Bicêtre': (HX, 3315), 'Villejuif–Louis Aragon': (HX + 150, 3465), 'Hôpital Bicêtre': (1735, 3358), 'Villejuif–Gustave Roussy': (1735, 3450), "L'Haÿ-les-Roses": (1735, 3557.5), 'Chevilly-Larue': (1735, 3665), 'Thiais–Orly': (1735, 3800), "Aéroport d'Orly": (1735, 3960), 'Stade Charléty': (1658.5, 3264), 'Poterne': (1702, 3264), 'Quai de la Rapée': (1950, 2500), 'Jussieu': (HX, 2690)})
F.pop('Vincennes', None); _y = D.FIX['Porte des Lilas'][1]; F['Porte des Lilas'] = (2939, _y); F['Rosny-Bois-Perrier'] = (3318, _y + 258); F['Gambetta'] = (D.FIX['Gambetta'][0] + 2939 - D.FIX['Porte des Lilas'][0], D.FIX['Gambetta'][1]); F.update({k: (D.FIX[k][0] - 55, D.FIX[k][1]) for k in ('Botzaris', 'Place des Fêtes', 'Pré-Saint-Gervais')}); F['La Défense'] = (470, 1383); F['Esplanade de La Défense'] = (510, 1423); F['Pont de Neuilly'] = (563, 1476); F['Les Sablons'] = (612, 1525)
F.update({'Ledru-Rollin': (2300, 2270), 'Reuilly–Diderot': (2553, 2523.1), 'Daumesnil': (2631, 2601.1), 'Montgallet': (2592, 2562.1), 'Porte Dorée': (2710, 2680), 'Mabillon': (1421, 2505.2), 'Saint-Germain-des-Prés': (1429.7, 2544.3), 'Vincennes': (3290, 2298), 'Nanterre–La Folie': (330, 1243), 'Rosa Parks': (2353.5, 1124), 'Aubervilliers–Pantin–Quatre Chemins': (2663, 984), "Fort d'Aubervilliers": (2708, 939), 'La Chapelle': (2103, D.FIX['La Chapelle'][1]), 'Diane Arbus': (2013, 1124), 'Jacques Bonsergent': (2112, 1632), 'Théâtre Gérard Philipe': (1817, 570), 'Suzanne Lenglen': (833.8, 2783), 'Quai de la Gare': (2110, 2809), "Château d'Eau": (D.FIX["Château d'Eau"][0], D.FIX["Château d'Eau"][1] - 14), 'Bonnemaison': (1456, 400), 'Lacépède': (1511, 400), 'Rose Bertin': (1566, 400), 'Béatus': (1621, 400), 'Mobiles': (1676, 400), 'Blumenthal': (1731, 400), 'Honoré de Balzac': (1544, 1124), 'Épinettes–Pouchet': (1579, 1124), 'Colette Besson': (2212, 1124), "Porte d'Aubervilliers": (2278, 1124), 'Victor Hugo': (736, 2512.9 - 736), 'Ternes': (984, 2512.9 - 984), 'Courcelles': (1049, 2512.9 - 1049), 'Monceau': (1109, 2512.9 - 1109), 'Charles Michels': (D.FIX['Charles Michels'][0] + 20, D.FIX['Charles Michels'][1]), 'Cadet': (1804, D.FIX['Cadet'][1]), 'Poissonnière': (1843, D.FIX['Cadet'][1]), 'Quatre-Septembre': (1668, D.FIX['Bourse'][1]), 'Bourse': (1738, D.FIX['Bourse'][1]), 'Sentier': (1811, D.FIX['Bourse'][1]), "Porte d'Issy": (918, 2783), 'Hôpital Robert Debré': (2791, 1379), 'Château Rouge': (2025, 1291), 'Mairie de Clichy': (1345, 1345 + _C), 'Gabriel Péri': (1165, 1165 + _C), 'Les Agnettes': (1045, 1045 + _C), 'Georges Brassens': (1013, 2813), 'Brancion': (1046, 2846), 'Petit Noisy': (3110, 1348.8), 'Canal Saint-Denis': (2412, 1124), 'Pantin': (2602, 1124), 'Noisy-le-Sec': (3110, 1434), 'Bondy': (3310, 1434), 'Gargan': (3310, 1010), 'Aulnay-sous-Bois': (3000, 700), 'Parc des Expositions': (3090, 610), 'Le Bourget': (2760, 700), 'La Courneuve–Aubervilliers': (2315, 700), 'La Plaine–Stade de France': (2138, 742),
 'Saint-Michel–Notre-Dame': (1704, 2304), 'Luxembourg': (1509, 2645), 'Rosa_': (0, 0), 'Cité Universitaire': (1600, 3264), 'Bourg-la-Reine': (1480, 3620), 'La Croix de Berny': (1380, 3720), 'Antony': (1300, 3800), 'Massy–Palaiseau': (1180, 3920), 'Saint-Denis': (1780, 570), 'Stade de France–Saint-Denis': (1910, 902), 'Les Grésillons': (1400, 660),
 'Créteil–Pompadour': (2850, 3541), 'Le Vert de Maisons': (2850, 3420), 'Maisons-Alfort–Alfortville': (2770, 3173), 'Épinay-sur-Seine': (1400, 400), 'Gennevilliers': (1400, 570), 'Avenue Foch': (663, 1803.6), 'Porte Dauphine': (709.5, 1803.6), "Musée d'Orsay": (1470, 2304), 'Choisy-le-Roi': (2240, 3660), 'Ivry-sur-Seine': (2340, 3245), 'Vitry-sur-Seine': (2340, 3357), 'Les Ardoines': (2340, 3468), 'Les Saules': (2158, 3742), 'Orly Ville': (2010, 3800), 'La Fraternelle': (1640, 3800),
 'Pont du Garigliano': (690, 2700), 'Javel': (722, 2447), 'Javel–André Citroën': (722, D.FIX['Javel–André Citroën'][1]), 'Issy–Val de Seine': (690, 2870), 'Meudon–Val-Fleury': (690, 3165), 'Viroflay-Rive Gauche': (113, 3540), 'Viroflay-Rive Droite': (15, 3350), 'Asnières-sur-Seine': (1121, 880), 'La Garenne-Colombes': (330, 880), 'Jacqueline Auriol': (205, 815), 'Charlebourg': (370, 980), 'Les Fauvelles': (470, 1080), 'Faubourg de l’Arche': (470, 1228), 'Puteaux': (300, 1553),
 'Asnières-Quatre Routes': (810, 570), 'Marché de Saint-Denis': (1885, 570), 'Parc de Saint-Cloud': (60, D.FIX['Boulogne–Jean Jaurès'][1]), 'Musée de Sèvres': (60, D.FIX['Pont de Sèvres'][1]), 'Brimborion': (110, 2950), 'Meudon-sur-Seine': (250, 3020), 'Les Moulineaux': (450, 3020), 'Lartigue': (615, 2945), 'Boulogne–Pont de Saint-Cloud': (205, D.FIX['Boulogne–Jean Jaurès'][1]), 'Épinay-Orgemont': (1249, 400), 'Delaunay-Belleville': (1780, 440), 'Guynemer': (2013, 350), 'Jardin Parisien': (800, 3560), 'Hôpital Béclère': (800, 3640),
 'Orly 1-2-3': (1590, 3960), 'Avenue de France': (2325, 3065), 'Baron Le Roy': (2465, 2925), 'Maryse Bastié': (2222, 3168), 'Rouget de Lisle': (2158, 3630), 'Orly–Gaston Viens': (2010, 3742), 'Dugny': (2760, 600), 'La Belle Épine': (1666, 3734), 'Les Milons': (60, 2360)})
seqs = {l: [list(v['main'])] + [list(b) for b in v['branches']] for l, v in T['lines'].items()}
def ins(l, a, b, *pt):
    for q in seqs[l]:
        for k in range(len(q) - 1):
            if (q[k], q[k + 1]) == (a, b): q[k + 1:k + 1] = pt; return
            if (q[k], q[k + 1]) == (b, a): q[k + 1:k + 1] = pt[::-1]; return
    raise SystemExit((l, a, b))
def lane(l, a, b, off):          # 从 a 到 b 让开 off，过后回到 0（别的段已经写明的不动）
    n = 0
    for q in seqs[l]:
        if a in q and b in q:
            i, j = sorted((q.index(a), q.index(b)))
            if j + 1 < len(q) and not isinstance(q[j + 1], float): q.insert(j + 1, 0.)
            if isinstance(q[i + 1], float): q[i + 1] = float(off)
            else: q.insert(i + 1, float(off))
            n += 1
    if not n: raise SystemExit((l, a, b))
ins('12', 'Jules Joffrin', 'Lamarck–Caulaincourt', (1830, 1234)); ins('5', 'Ourcq', 'Porte de Pantin', (2590, 1178)); ins('1', 'Reuilly–Diderot', 'Gare de Lyon', (2493.09, 2583.09)); ins('6', 'Daumesnil', 'Dugommier', (2571.09, 2661.09)); ins('12', 'Saint-Georges', 'Notre-Dame-de-Lorette', (1830, 1429)); ins('2', 'Stalingrad', 'La Chapelle', tuple(D.FIX['La Chapelle'])); ins('11', 'Romainville–Carnot', 'Montreuil–Hôpital', (3060, D.FIX['Porte des Lilas'][1])); ins('10', 'Javel–André Citroën', "Église d'Auteuil", tuple(D.FIX['Javel–André Citroën'])); ins('5', 'Quai de la Rapée', "Gare d'Austerlitz", (1914, 2536)); ins('5', 'Bobigny–Pantin–Raymond Queneau', 'Bobigny–Pablo Picasso', (2967, 1008)); ins('4', 'Simplon', 'Porte de Clignancourt', (2025, 1179)); ins('4', 'Les Halles', 'Châtelet', (HX, 2026)); ins('14', 'Maison Blanche', 'Hôpital Bicêtre', (1735, sum(D.FIX['Maison Blanche']) - 1735)); ins('14', 'Pont Cardinet', 'Porte de Clichy', (X, 1211))
M = 8.8
for l, a, b, o in [('1', 'La Défense', 'Porte Maillot', 18.4), ('12', 'Saint-Lazare', 'Madeleine', -M), ('14', 'Saint-Lazare', 'Madeleine', M), ('12', 'Madeleine', 'Concorde', -M), ('8', 'Madeleine', 'Concorde', M), ('4', 'Gare du Nord', "Gare de l'Est", -M), ('5', 'Gare du Nord', "Gare de l'Est", M),
  ('1', 'Palais Royal–Musée du Louvre', 'Châtelet', -M), ('7', 'Palais Royal–Musée du Louvre', 'Châtelet', M), ('11', 'Châtelet', 'Hôtel de Ville', M), ('1', 'Châtelet', 'Hôtel de Ville', -M), ('3', 'Arts et Métiers', 'République', -M), ('11', 'Arts et Métiers', 'République', M),
  ('9', 'Richelieu–Drouot', 'République', -M), ('8', 'Richelieu–Drouot', 'République', M), ('9', 'République', 'Oberkampf', M), ('5', 'République', 'Oberkampf', -M), ('5', 'Stalingrad', 'Jaurès', -M), ('2', 'Stalingrad', 'Jaurès', M),
  ('6', 'Pasteur', 'Montparnasse–Bienvenüe', M), ('12', 'Pasteur', 'Montparnasse–Bienvenüe', -M), ('6', 'Montparnasse–Bienvenüe', 'Denfert-Rochereau', M), ('4', 'Montparnasse–Bienvenüe', 'Denfert-Rochereau', -M),
  ('12', 'Saint-Lazare', 'Notre-Dame-de-Lorette', -M), ('14', 'Saint-Lazare', (X, 1211), 16.), ('14', (X, 1211), 'Porte de Clichy', 9.4), ('14', 'Porte de Clichy', 'Saint-Ouen', 9.4), ('5', (1914, 2536), "Gare d'Austerlitz", 9.4),
  ('7', "Porte d'Italie", "Porte d'Ivry", 13.9), ('8', 'Porte Dorée', 'Porte de Charenton', 13.9)]: lane(l, a, b, o)
seqs['4'] = [[(('Saint-Michel–Notre-Dame', 1670, 2304) if x == 'Saint-Michel' else x) for x in q] for q in seqs['4']]
def S(t): return [x.strip() for x in t.split('|')]
N = {
 'A': [[(140, 1053), 0., 'La Défense', -32., 'Charles de Gaulle–Étoile', 18.4, (873, 1786), 0., 'Opéra', (1775, 1951), 'Les Halles', 19.2, (1860, 2263), 40.2, 'Gare de Lyon', -22., (2240, 2583), 'Reuilly–Diderot*', 'Nation', 'Vincennes', (3300, 2298), 0., (3370, 2228)], [(3290, 2298), -22., (3330, 2298), 0., (3370, 2338)]],
 'E': [['Nanterre–La Folie', 19.2, 'La Défense', 0., 'Porte Maillot', 0., 'Saint-Lazare', 9.6, (1864, 1576), -19.2, 'Gare du Nord', 38.4, ('Rosa Parks', 2334.7, 1105.3), (2368, 1072), 0., ('Pantin', 2602, 1072), (2748, 1072), 0., 'Noisy-le-Sec', 'Bondy', (3400, 1434)], ['Noisy-le-Sec', (3318, 1642), 'Rosny-Bois-Perrier', (3318, 1880)]],
 'B': [[(3400, 560), (3140, 560), 'Parc des Expositions', 'Aulnay-sous-Bois', 'Le Bourget', 'La Courneuve–Aubervilliers', (2180, 700), 'La Plaine–Stade de France', (2070, 810), (2070, 1374), ('Gare du Nord', 2027, 1417), (2023, 1417), (1860, 1580), -9.6, 'Les Halles', -19.2, (1860, 2182), 0., ('Saint-Michel–Notre-Dame', 1738, 2304), (1509, 2533), 'Luxembourg', 'Port-Royal', 'Denfert-Rochereau', (1600, 3039), 'Cité Universitaire', 'Gentilly', 'Laplace', (1600, 3500), 'Arcueil–Cachan', 'Bagneux', 'Bourg-la-Reine', 'Parc de Sceaux', 'La Croix de Berny', 'Antony', 'Massy–Palaiseau', (1110, 3990)], ['Aulnay-sous-Bois', (3400, 700)], [(1540, 3560), (1480, 3620), (1330, 3620)]],
 'D': [[(1870, 270), 0., (1780, 360), 'Saint-Denis', (1780, 772), 'Stade de France–Saint-Denis', (2070, 1062), -19.2, (2070, 1374), ('Gare du Nord', 2027, 1417), 0., (2023, 1417), 19.2, (1860, 1580), 9.6, 'Les Halles', 0., (1860, 2263), 21., 'Gare de Lyon', (2850, 3253), 'Maisons*', 'Créteil–Pompadour', (2850, 3800)], [(2850, 3541), 21., (2850, 3560), (2950, 3660), (2950, 3800)]],
 'C': [[(1310, 310), 'Épinay-sur-Seine', 'Gennevilliers', 'Les Grésillons', (1400, 871.5), 'Saint-Ouen', -9.4, 'Porte de Clichy', (1395, 1207), 0., 'Pereire', 'Porte Maillot', 'Avenue Foch', 'Avenue Henri Martin', 'La Muette', 'Avenue du Président Kennedy', (800, 2304), 'Bir-Hakeim', "Pont de l'Alma", 'Invalides', "Musée d'Orsay", 'Saint-Michel–Notre-Dame', (1705, 2304), (1705, 2465), (1914, 2674), -8.6, "Gare d'Austerlitz", 0., 'Bibliothèque François Mitterrand', 'Ivry-sur-Seine', 'Vitry-sur-Seine', 'Les Ardoines', (2340, 3560), 'Choisy-le-Roi', 'Les Saules', (2100, 3800), 'Orly Ville', 'Thiais–Orly', 'La Fraternelle', (1560, 3800), (1440, 3920), 'Massy–Palaiseau'],
       ['Bir-Hakeim', 'Javel', (690, 2479), 'Pont du Garigliano', 'Issy–Val de Seine', 'Issy', 'Meudon–Val-Fleury', (690, _M - 32 - 690), 'Chaville–Vélizy', (_M - 32 - 3540, 3540), 'Viroflay-Rive Gauche', (-40, 3540)], [(2300, 3600), (2240, 3660), (2240, 3960)], [(113, 3540), (60, 3540), (-40, 3640)]],
 'H': [[('Gare du Nord', 2027, 1417), -36., (2070, 1374), (2070, 1062), -16.7, (1780, 772), 'Saint-Denis', (1780, 260)]], 'K': [[('Gare du Nord', 2027, 1417), 16.7, (2070, 1374), (2070, 810), (2180, 700), (3400, 700)]],
 'J': [['Saint-Lazare', -14.2, (X, 1150), -7.1, 'Asnières-sur-Seine', -7.1, (100, 880)], ['Asnières-sur-Seine', 7.1, (931, 690)]], 'L': [['Saint-Lazare', 0., 'Pont Cardinet', (X, 1150), 7.1, 'Asnières-sur-Seine', 7.1, 'La Garenne-Colombes', (100, 880)], [(1121, 880), 7.1, (800, 880), 0., (740, 940), (740, 1113), 'La Défense', 'Puteaux', -14.2, (60, 1793), (60, 3350), 'Viroflay-Rive Droite', (-40, 3350)]],
 'U': [['La Défense', -14.2, 'Puteaux', 0., (60, 1793), (60, 3421), (-40, 3421)]], 'N': [['Montparnasse–Bienvenüe', -15.9, (_M - 3540, 3540), 16.7, 'Viroflay-Rive Gauche', (-40, 3540)]],
 'P': [["Gare de l'Est", 6., (2562, 1008), 0., (2763, 1008)]], 'R': [['Gare de Lyon', 37.7, (2850, 3253), (2850, 3560), (2950, 3660), (2950, 3800)]], 'V': [['Massy–Palaiseau', (1080, 3820), (1010, 3820)]], '18': [['Massy–Palaiseau', (1010, 3920)]],
 'T1': [['Asnières-Quatre Routes', 'Les Courtilles', *S('Le Luth|Le Village|Timbaud|Gennevilliers|Parc des Chanteraines|Chemin des Reniers|La Noue|Mairie de Villeneuve-la-Garenne|L’Île-Saint-Denis|Saint-Denis|Théâtre Gérard Philipe|Marché de Saint-Denis|Basilique de Saint-Denis|Cimetière|Delafontaine|Cosmonautes|6 Routes'), (2417, 570), *S('HdV La Courneuve|Géo André|Danton|La Courneuve–8 Mai 1945'), 'Bobigny*', 'Pont de Bondy', 'Petit Noisy', 'Noisy-le-Sec']],
 'T2': [[(150, 760), 'Jacqueline Auriol', 'Charlebourg', 'Les Fauvelles', 'Faubourg de l’Arche', 'La Défense', 12.4, 'Puteaux', (60, 1793), 'Belvédère', 'Suresnes–Longchamp', 'Les Coteaux', 'Les Milons', 'Parc de Saint-Cloud', 'Musée de Sèvres', (60, 2900), 0., 'Brimborion', (180, 3020), 'Meudon-sur-Seine', 'Les Moulineaux', (540, 3020), 'Lartigue', 'Issy–Val de Seine', 'Henri Farman', (777, 2783), 'Suzanne Lenglen', "Porte d'Issy", 'Porte de Versailles']],
 'T3a': [['Pont du Garigliano', (727, 2737), 'Balard', 'Desnouettes', (937, 2737), 'Porte de Versailles', 'Georges Brassens', 'Brancion', 'Porte de Vanves', 'Didot', 'Jean Moulin', (1464, 3264), "Porte d'Orléans", 'Montsouris', 'Cité Universitaire', 'Stade Charléty', 'Poterne', "Porte d'Italie", 'Porte de Choisy', "Porte d'Ivry", 'Maryse Bastié', 'Avenue de France', 'Baron Le Roy', 'Porte de Charenton', 'Porte Dorée', 'Montempoivre', (2939, 2451), 'Alexandra David-Néel', 'Porte de Vincennes']],
 'T3b': [['Porte Dauphine', (663, 1756.7), 14.5, 'Anna de Noailles', 'Porte Maillot', 0., 'Anny Flore', (663, 1409), 'Thérèse Pierre', 'Porte de Champerret', 'Sainte-Odile', 'Marguerite Long', 'Porte de Clichy', 'Honoré de Balzac', 'Épinettes–Pouchet', 'Porte de Saint-Ouen', 'Angélique Compoint', 'Porte de Clignancourt', 'Diane Arbus', 'Porte de la Chapelle', 'Colette Besson', "Porte d'Aubervilliers", 'Rosa Parks', 'Canal Saint-Denis', 'Porte de la Villette', 'Pantin', 'Delphine Seyrig', 'Porte de Pantin', 'Butte du Chapeau-Rouge', 'Hôpital Robert Debré', 'Porte des Lilas', 'Adrienne Bolland', 'Porte de Bagnolet', 'Séverine', 'Marie de Miribel', 'Porte de Montreuil', 'Porte de Vincennes']],
 'T4': [['Aulnay-sous-Bois', 'Rougemont', 'Freinville', 'L’Abbaye', 'Henri Sellier', 'Gargan', 'Pavillons-sous-Bois', 'Allée de la Tour', 'Coquetiers', 'Jorelle', 'Bondy'], ['Gargan', (3400, 1010)]], 'T5': [['Marché de Saint-Denis', (1885, 478), 'Baudelaire', 'Roger Sémat', 'Guynemer', (2093, 270)]],
 'T6': [['Viroflay-Rive Droite', (15, 3442), 'Viroflay-Rive Gauche', (213, 3640), *S('Robert Wagner|L’Onde|Vélizy|Louvois|Inovel|Dewoitine|Vélizy 2|Meudon-la-Forêt|Millandy|Pompidou|Pavé Blanc|Mail|Hôpital Béclère|Soleil Levant'), (900, 3640), 'Division Leclerc', (980, 3560), *S('Malraux|Centre de Châtillon|Vauban|Châtillon–Montrouge')]],
 'T7': [['Villejuif–Louis Aragon', 'Chevilly-Larue', 'La Belle Épine', (1640, 3760), 'La Fraternelle', (1640, 3865), "Aéroport d'Orly", (1735, 4070)]],
 'T8': [['Épinay-Orgemont', 'Épinay-sur-Seine', *S('Bonnemaison|Lacépède|Rose Bertin|Béatus|Mobiles|Blumenthal'), (1780, 400), 13.9, 'Delaunay-Belleville', 'Éluard', 'Saint-Denis', 0., 'Geyter', 'Saint-Denis–Porte de Paris'], ['Delaunay-Belleville', 13.9, (1780, 260)]],
 'T9': [['Porte de Choisy', (2158, 3427), 'Rouget de Lisle', 'Les Saules', 'Orly–Gaston Viens']], 'T10': [['Jardin Parisien', 'Hôpital Béclère', (800, 3720), 'La Croix de Berny']], 'T11': [['Épinay-sur-Seine', (1490, 310)], ['Le Bourget', 'Dugny', (2660, 500)]], 'T12': [['Massy–Palaiseau', (1180, 4060)]],
 'Orlyval': [['Antony', (1460, 3960), 'Orly 1-2-3', "Aéroport d'Orly"]], 'C1': [['Pointe du Lac', (3230, 3440)]],
}
F['Séverine'] = (2939, 1629); N['T3b'][0].remove('Séverine'); N['T3b'][0].insert(N['T3b'][0].index('Porte de Bagnolet'), 'Séverine'); F.pop('Séverine'); F.pop('Rosa_'); F.pop('Saint-Michel', None)
N['A'][0].remove('Reuilly–Diderot*'); N['A'][0].insert(N['A'][0].index('Nation'), (2493, 2583))
i = N['D'][0].index('Maisons*'); N['D'][0][i - 1:i + 1] = ['Maisons-Alfort–Alfortville', (2850, 3253), 'Le Vert de Maisons']
i = N['T1'][0].index('Bobigny*'); N['T1'][0][i:i + 1] = S('Maurice Lachâtre|Drancy–Avenir|Avicenne|Gaston Roulaud|Normandie-Niémen|La Ferme') + [(3060, 900), 'Libération', (3110, 950), 'HdV Bobigny', 'Bobigny–Pablo Picasso', 'Jean Rostand', 'Auguste Delaune']
N['Fun'] = [['Fun1', 'Fun2']]; F.update({'Fun1': (1885, 1262), 'Fun2': (1885, 1296)})
ORDER = list(seqs) + ['18'] + list('HJKLNPRUV') + list('ABCDE') + [l for l in N if kind(l) == 't']
SEQ = {**seqs, **N}
COLOR = {'1': '#ffcd00', '2': '#0064b0', '3': '#9f9825', '3bis': '#98d4e2', '4': '#c04191', '5': '#f28e42', '6': '#83c491', '7': '#f3a4ba', '7bis': '#83c491', '8': '#ceadd2', '9': '#d5c900', '10': '#e3b32a', '11': '#8d5e2a', '12': '#00814f', '13': '#98d4e2', '14': '#662483', '18': '#00a88f',
 'A': '#e3051c', 'B': '#5291ce', 'C': '#f0b800', 'D': '#00814f', 'E': '#c04191', 'H': '#8d5e2a', 'J': '#b9b800', 'K': '#9f9825', 'L': '#c49ccb', 'N': '#00a092', 'P': '#f28e42', 'R': '#f3a4ba', 'U': '#b6134c', 'V': '#9f9825', 'T1': '#0064b0', 'T2': '#c04191', 'T3a': '#f28e42', 'T3b': '#00814f', 'T4': '#e3b32a', 'T5': '#662483', 'T6': '#e3051c', 'T7': '#8d5e2a', 'T8': '#9f9825', 'T9': '#5291ce', 'T10': '#9f9825', 'T11': '#f28e42', 'T12': '#b90845', 'Orlyval': '#7a8a99', 'C1': '#5291ce', 'Fun': '#662483'}
MARGIN = (190, 170, 200, 170)
TEXT = {k: '#231815' for k in ('1', '3bis', '5', '6', '7', '7bis', '8', '9', '10', '13', 'C', 'J', 'L', 'P', 'R', 'T3a', 'T4', 'T11')}      # 浅底配深字，和地铁图一致；同一底色字色也相同

# ── 断头去向：(线, 箭头尖坐标, 朝向, 文字)
CUT = [('A', (140, 1053), 'NW', '塞尔吉、普瓦西、圣日耳曼昂莱'), ('A', (3370, 2228), 'NE', '马恩河谷-谢西（迪士尼乐园）'), ('A', (3370, 2338), 'SE', '布瓦西圣莱热'),
 ('B', (3400, 560), 'E', '戴高乐机场'), ('BK', (3400, 700), 'E', '米特里-克莱（B）|瓦卢瓦地区克雷皮（K）'), ('B', (1330, 3620), 'W', '罗班松'), ('B', (1110, 3990), 'SW', '圣雷米莱舍夫勒斯'),
 ('C', (1310, 310), 'NW', '蓬图瓦兹'), ('C', (2240, 3960), 'S', '杜尔当、埃唐普圣马丁'), ('CN', (-40, 3540), 'W', '凡尔赛城堡（C）|朗布依埃（N）'), ('C', (-40, 3640), 'SW', '伊夫林地区圣康坦'),
 ('D', (1870, 270), 'NE', '克雷伊'), ('D', (2850, 3800), 'S', '马勒泽布'), ('DR', (2950, 3800), 'S', '默伦（D、R）|蒙塔日（R）'), ('E', (3400, 1434), 'E', '谢勒-古尔奈'), ('E', (3318, 1880), 'S', '图尔南'),
 ('H', (1780, 260), 'N', '蓬图瓦兹、佩尔桑-博蒙、吕扎尔什'), ('T8', (1789.6, 260), 'N', '维勒塔讷斯大学'), ('J', (931, 690), 'NW', '日索尔、蓬图瓦兹'), ('JL', (100, 880), 'W', '芒特拉若利（J）|塞尔吉（L）'), ('U', (-40, 3421), 'W', '拉韦里耶尔'), ('L', (-40, 3350), 'W', '凡尔赛右岸'),
 ('P', (2763, 1008), 'E', '莫城、普罗万'), ('V', (1010, 3820), 'W', '凡尔赛尚捷'), ('18', (1010, 3920), 'W', '萨克莱基督（2027 年开通）'), ('T2', (150, 760), 'NW', '贝松桥'), ('T4', (3400, 1010), 'E', '蒙费梅伊'),
 ('T5', (2093, 270), 'NE', '加尔日-萨塞勒'), ('T7', (1735, 4070), 'S', '阿蒂斯蒙斯'), ('T11', (1490, 310), 'NE', '勒布尔歇'), ('T11', (2660, 500), 'NW', '塞纳河畔埃皮奈'), ('T12', (1180, 4060), 'S', '埃夫里-库尔库罗讷'), ('C1', (3230, 3440), 'SE', '圣乔治新城')]
# ── 端点线号：'s'/'e' = 顺着线头或线尾往外放；(站, dx, dy) = 相对站心的像素
# ── 枢纽：大圆（不写 r 就按线数自动定大小；dx、dy 是圆心挪动的像素）
HUBS = {
    'Saint-Lazare': {'r': 34}, 'Opéra': {}, 'Madeleine': {}, 'Concorde': {}, 'Châtelet': {'r': 27}, 'République': {'r': 26}, 'Strasbourg–Saint-Denis': {}, "Gare de l'Est": {'r': 27},
    'Montparnasse–Bienvenüe': {'r': 26}, 'Stalingrad': {}, 'Jaurès': {}, 'Bastille': {}, 'Nation': {'r': 27, 'dx': 4}, 'Charles de Gaulle–Étoile': {}, "Place d'Italie": {},
    'La Motte-Picquet–Grenelle': {}, 'Gare du Nord': {'r': 50, 'dy': -1}, 'Les Halles': {}, 'Gare de Lyon': {}, 'La Défense': {}, 'Porte Maillot': {'r': 25}, 'Invalides': {},
    "Gare d'Austerlitz": {}, 'Denfert-Rochereau': {}, 'Massy–Palaiseau': {}, 'Saint-Denis': {}, 'Porte de Clichy': {}, 'Asnières-sur-Seine': {}, 'Puteaux': {}, 'Viroflay-Rive Gauche': {},
    'Aulnay-sous-Bois': {'dy': 8, 'r': 24}, 'Saint-Michel–Notre-Dame': {'dx': -1}, 'Porte des Lilas': {}, 'Porte de Versailles': {}, 'Porte de Choisy': {}, "Aéroport d'Orly": {},
    'Épinay-sur-Seine': {},
}
CAP = {'Saint-Michel–Notre-Dame': (142, 0)}      # 枢纽但画成长胶囊：(长, 角度)
NODE = {      # 胶囊微调：(dx, dy, 长, 角度)
    'Bercy': (0, 14, None, 90), 'Pont Cardinet': (7.6, 0, 38, 0), 'Arts et Métiers': (0, -2, None, 0), 'Reuilly–Diderot': (0, 0, None, 135), 'Barbès–Rochechouart': (0, 0, None, 90),
    'Porte de Pantin': (-3, 0, 56, 0), 'Havre–Caumartin': (-2, 2, 37, 135), 'Viroflay-Rive Droite': (0, -6, 42, 90), 'Le Bourget': (0, -3, None, 0), 'Porte de Vincennes': (0, 2, None, 0),
    'Rosny-Bois-Perrier': (0, 0, None, 0),
}
HARD = {'Gare de Lyon', 'Bercy', 'Denfert-Rochereau'}      # 线到这些枢纽要拐弯，不能当成直线穿过
ROUND = set(); Z = {'10': 60}      # 10 号线西端环线的岔口画在 RER C 上面，看得见
BADGE = {
    'N': [('Montparnasse–Bienvenüe', -139, 53)], 'P': [("Gare de l'Est", 157, -98)], 'R': [('Gare de Lyon', 180.5, 61)], 'J': [('Saint-Lazare', -75, -468)],
    'L': [('Saint-Lazare', -45, -468), ('La Défense', -197.5, 47)], 'H': [('Gare du Nord', -113, -574)],
    'B': [("Gare de l'Est", -282, 114), ('Saint-Lazare', 200, 1656), ('Gare du Nord', 113, -284)],
    'D': [("Gare de l'Est", -197, 114), ('Gare du Nord', -82, -574), ('Gare de Lyon', 150, 61)], 'A': [('Saint-Lazare', -459, 346), ('Gare de Lyon', 101, -49)],
    'K': [('Gare du Nord', 143.5, -284)], 'U': [('La Défense', -228, 47)],
    'C': [('Massy–Palaiseau', 121, -44), ('Saint-Lazare', -595, 1094), ('Saint-Lazare', -1089, 478), ('Saint-Lazare', 1333, 2651), ('Saint-Lazare', -980.5, 2196)],
    '1': ['s', ('La Défense', 72, -14)], '2': [('Porte Dauphine', -14, 99), ('Nation', -32, -112)], '3': ['s', 'e'], '3bis': [('Gambetta', -24, -46)],
    '4': [('Porte de Clignancourt', -22, 40), 'e'], '5': ['s', ("Place d'Italie", 32, 45)], '6': [('Charles de Gaulle–Étoile', 31, 125), ('Nation', 34, 64)],
    '7': ['s', 'e', ('Villejuif–Louis Aragon', 36, 62)], '7bis': [('Pré-Saint-Gervais', 36, 46)], '8': [('Balard', 40, 33), ('Pointe du Lac', -36, 34)], '9': ['s', 'e'],
    '10': [('Boulogne–Pont de Saint-Cloud', 0, -46), ("Gare d'Austerlitz", -103, -46)], '11': [('Châtelet', 43, -87), ('Rosny-Bois-Perrier', 50, 0)], '12': ['s', 'e'],
    '13': [('Les Courtilles', 0, 69), 's', 'e'], '14': ['s', ("Aéroport d'Orly", 50, 26)], 'E': [('Nanterre–La Folie', -4, -42), ('Saint-Lazare', 554, 71), ('Gare du Nord', 1345, -254)],
    'T1': ['s', ('Noisy-le-Sec', -10, 56)], 'T2': [('Porte de Versailles', 0, 80), ('La Défense', -154.7, 47)], 'T3a': [('Pont du Garigliano', 50, -22), ('Porte de Vincennes', -44, 52)],
    'T7': [('Villejuif–Louis Aragon', 80, 62)], 'T3b': [('Porte Dauphine', 36, 99), ('Porte de Vincennes', 46, -72)],
    'T6': [('Châtillon–Montrouge', 46, 26), ('Viroflay-Rive Droite', 0, -98)], 'T8': ['s'], 'T9': [('Orly–Gaston Viens', 0, -42)], 'T10': ['s'], 'Orlyval': [], 'T4': [('Bondy', 45, -42)],
}
_h = D.FIX['Havre–Caumartin']; _l = D.FIX['Château-Landon']
LINKS = [('Saint-Augustin', 'Saint-Lazare', [(D.FIX['Saint-Augustin'][0], 1661), (1395, 1661 + D.FIX['Saint-Augustin'][0] - 1395)]), ('Saint-Lazare', 'Havre–Caumartin', [(1402, 1402 + _h[1] - _h[0] + 17), (_h[0] - 8.5, _h[1] + 8.5)]), ('Havre–Caumartin', 'Opéra', [(_h[0] - 8.5, _h[1] + 8.5), (_h[0] + 57.4, _h[1] + 74.4), (_h[0] + 74.6, _h[1] + 74.4)]), ("Gare de l'Est", 'Château-Landon', [(2036, _l[1] - 11), (_l[0] - 11, _l[1] - 11)]), ('Gare du Nord', 'La Chapelle', [(2047, 1393), (2103, 1393)]), ('Châtelet', 'Les Halles', [(1772, 2176), (1772, 1966), (1845, 1966)]), ('Saint-Michel–Notre-Dame', 'Cluny–La Sorbonne', [(1673, 2304), (1673, 2505.3 - 1673 + D.FIX['Cluny–La Sorbonne'][0])])]
# 步行换乘只走横、竖、45°：sd 先横（竖）后斜，ds 先斜后横（竖），hv 先横后竖，('sds', n) 先直走 n 像素、斜走、再直走；直接写折点（成图像素）的是要绕开别的线；None 是本来就正的
WALKS = [('Javel', 'Javel–André Citroën', None), ('La Garenne-Colombes', 'Charlebourg', ('sds', 40)), ('Abbesses', 'Fun1', 'ds'), ('Fun2', 'Anvers', None), ('Avenue Foch', 'Porte Dauphine', None), ('Alma–Marceau', "Pont de l'Alma", 'sd'), ('Solférino', "Musée d'Orsay", 'ds'), ('Pré-Saint-Gervais', 'Hôpital Robert Debré', 'hv'), ("Gare d'Austerlitz", 'Gare de Lyon', [[3031.7, 3880.7], [3364, 3548.4], [3410, 3548.4]]), ('Balard', 'Suzanne Lenglen', None),
 ('Parc de Saint-Cloud', 'Boulogne–Pont de Saint-Cloud', None), ('Musée de Sèvres', 'Pont de Sèvres', None), ('Bibliothèque François Mitterrand', 'Avenue de France', ('sds', 38.6)), ('Saint-Denis–Pleyel', 'Stade de France–Saint-Denis', None), ('Saint-Denis–Pleyel', 'Carrefour Pleyel', 'sd'), ('Guynemer', 'Saint-Denis–Université', 'ds'),
 ('Choisy-le-Roi', 'Rouget de Lisle', 'sd'), ('Orly Ville', 'Orly–Gaston Viens', None)]
# ── 河（基准坐标，半宽像素）
SEINE = [(2520, 4300), (2520, 3160), (1750, 2390), (1750, 2270), (1722, 2242), (848, 2242), (640, 2450), (640, 2810), (515, 2935), (310, 2935), (165, 2790), (165, 1835), (800, 1200), (800, 936), (1254, 936), (1380, 810), (1477, 810), (1717, 570), (1717, 485), (1150, 485), (640, -25)]
MARNE = [(3560, 2950), (2670, 2950), (2490, 3130)]
RIVERS = [(SEINE, 25), (MARNE, 16)]
WATER_NAMES = [('塞纳河', 2520, 3650, True), ('塞纳河', 1100, 2242, False), ('塞纳河', 165, 2100, True), ('马恩河', 3250, 2950, False)]
ISLES = [[(1717, 532), (1726, 541), (1726, 575), (1712, 589), (1705, 582), (1708, 541)], [(1706.9, 2235.86), (1724.62, 2235.86), (1756.21, 2267.45), (1756.21, 2277.93), (1750.0, 2284.14), (1743.79, 2277.93), (1743.79, 2272.55), (1719.52, 2248.28), (1706.9, 2248.28), (1700.69, 2242.07)]]
WOODS = [('布洛涅森林', [(890, 2190), (1000, 2190), (1030, 2220), (1030, 2830), (1000, 2860), (610, 2860), (575, 2825), (575, 2505)], 820, 2560, True), ('万塞讷森林', [(4650, 3470), (5210, 3470), (5250, 3510), (5250, 3950), (5210, 3990), (4500, 3990), (4440, 3930), (4440, 3680)], 4860, 3750, False)]
CUT_SHIFT = {('BK', 'E'): (0, 8), ('CN', 'W'): (0, 8), ('L', 'W'): (0, -14), ('D', 'S'): (21, 0), ('DR', 'S'): (29, 0), ('H', 'N'): (-16, 0), ('T8', 'N'): (16, 0)}; CUT_TEXT = {('E', 'E'): 'dn', ('U', 'W'): 'dn', ('L', 'W'): 'dn', ('H', 'N'): 'l', ('T8', 'N'): 'topS', ('C', 'SW'): 'botS', ('A', 'NE'): 'topE', ('A', 'SE'): 'botE', ('E', 'SE'): 'botE', ('P', 'E'): 'dn', ('T4', 'SE'): 'botE'}

LEGEND_ORDER = list(seqs) + ['18'] + list('ABCDE') + list('HJKLNPRUV') + [l for l in N if l[0] == 'T'] + ['Orlyval', 'C1', 'Fun']
def furniture(fu, XY, W, H):
    fu['title'] = dict(text='巴黎轨道交通全图', x=676, y=240, size=138, spacing=14, sub='Paris Métro · RER · Transilien · Tramway', subSize=63, subY=338, subSpacing=1)
    for i, t in enumerate(('非官方地图 · 南京地铁风格 · 线路走向为手工设计，不按比例', '地铁、RER、市郊铁路、有轨电车、缆车 · 范围同 RATP 官方图', '郊外断开处标明去向，部分中间站从略', '2026 年 12 月 · 站序 © OpenStreetMap 贡献者 · 中文站名参考中文维基百科，部分重译', '制图：两杯抹茶牛奶')): fu['notes'].append(dict(x=676, y=414 + 44 * i, size=29, anchor='middle', text=t))
    fu['notes'] += [dict(x=2392, y=5513, size=20, anchor='start', text='奥利机场内线', color='#231815'), dict(x=2392, y=5523.5, size=8.3, anchor='start', text='ORLYVAL', color='#231815', font='Arial,Helvetica,sans-serif')]
    fu['compass'] = dict(x=W - 150, y=175, size=150)
    g = lambda t, ids: dict(text=t, ids=list(ids))
    fu['legend'] = dict(x=70, bottom=H - 60, w=1400, scale=1.0, layout='groups', cols=9, logo=D.LOGO, brand='巴黎轨交', brandSub='MÉTRO · RER · TRAM',
        groups=[g('地铁', list(seqs) + ['18']), g('RER', 'ABCDE'), g('市郊铁路', 'HJKLNPRUV'), g('有轨电车', [l for l in N if l[0] == 'T']), g('其他', ['Orlyval', 'C1', 'Fun'])],
        key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='hub', text='换乘枢纽'), dict(kind='joint', text='站内通道'), dict(kind='walkline', dots=True, text='出站换乘'), dict(kind='cut', text='线路继续'), dict(kind='oneway', text='单向行驶'), dict(kind='icons', icons=['airport', 'rail'], text='机场/火车站')])
from paris_full.labels import PINS, NUDGE, WRAP, EN_WRAP, DEST_FR, ICON, ICONS, ONEWAY
