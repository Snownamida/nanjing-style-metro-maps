"""法国高铁：车站表和线路表（手写）。fetch.py 照它从 SNCF 时刻表整理数据，check.py 再拿时刻表反过来核对它。

一种颜色＝从巴黎某一座车站开往一个方向的列车；不进巴黎的跨区直通车单独一色。
同一种颜色里，实线（键的小写部分以 s 开头）＝这一段大半走高速新线，条纹（以 c 开头）＝大半走既有线。
以 _ 开头的不是车站，是走线的折点和没有站的分岔。
"""

# 中文名 | 法文名 | UIC 编号（境外站照当地写法）
STATIONS = {}
for _r in """巴黎北站|Paris Gare du Nord|87271007
巴黎东站|Paris Gare de l’Est|87113001
巴黎里昂站|Paris Gare de Lyon|87686006
巴黎蒙帕纳斯|Paris Montparnasse|87391003
戴高乐机场|Aéroport CDG 2 TGV|87271494
马恩拉瓦莱|Marne-la-Vallée Chessy|87111849
马西TGV|Massy TGV|87393702
上皮卡第|TGV Haute-Picardie|87313882
阿拉斯|Arras|87342014
里尔佛兰德|Lille Flandres|87286005
里尔欧洲|Lille Europe|87223263
图尔宽|Tourcoing|87286542
布鲁塞尔南站|Bruxelles-Midi|88140010
杜埃|Douai|87345009
瓦朗谢讷|Valenciennes|87343004
朗斯|Lens|87345025
贝蒂讷|Béthune|87342006
阿兹布鲁克|Hazebrouck|87286302
敦刻尔克|Dunkerque|87281006
加来-弗雷坦|Calais-Fréthun|87281071
滨海布洛涅|Boulogne-sur-Mer|87317586
埃塔普勒-勒图凯|Étaples - Le Touquet|87317065
朗迪弗利耶|Rang-du-Fliers|87317057
香槟-阿登TGV|Champagne-Ardenne TGV|87171926
默兹TGV|Meuse TGV|87147322
洛林TGV|Lorraine TGV|87142109
斯特拉斯堡|Strasbourg|87212027
兰斯|Reims|87171009
勒泰勒|Rethel|87172270
沙勒维尔-梅济耶尔|Charleville-Mézières|87172007
色当|Sedan|87172254
香槟沙隆|Châlons-en-Champagne|87174003
维特里勒弗朗索瓦|Vitry-le-François|87174276
巴勒迪克|Bar-le-Duc|87175042
梅斯|Metz|87192039
蒂永维尔|Thionville|87191007
贝唐堡|Bettembourg|82006030
卢森堡|Luxembourg|82001000
南锡|Nancy|87141002
埃皮纳勒|Épinal|87144006
勒米尔蒙|Remiremont|87144451
吕内维尔|Lunéville|87141150
孚日圣迪耶|Saint-Dié-des-Vosges|87144014
萨尔堡|Sarrebourg|87215012
萨韦尔讷|Saverne|87212225
福尔巴克|Forbach|87193003
萨尔布吕肯|Saarbrücken|80253914
卡尔斯鲁厄|Karlsruhe|80142281
奥芬堡|Offenburg|80143099
塞莱斯塔|Sélestat|87214056
科尔马|Colmar|87182014
米卢斯|Mulhouse|87182063
巴塞尔|Basel SBB|85000109
贝尔福-蒙贝利亚尔TGV|Belfort - Montbéliard TGV|87300822
贝桑松TGV|Besançon Franche-Comté TGV|87300863
贝桑松维奥特|Besançon Viotte|87718007
第戎|Dijon|87713040
蒙巴尔|Montbard|87713131
多勒|Dole|87713412
穆沙尔|Mouchard|87718833
弗拉讷|Frasne|87715136
瓦洛布|Vallorbe|85011031
洛桑|Lausanne|85011205
博讷|Beaune|87713545
索恩河畔沙隆|Chalon-sur-Saône|87725002
马孔|Mâcon Ville|87725689
勒克勒佐TGV|Le Creusot TGV|87694109
马孔-洛谢TGV|Mâcon-Loché TGV|87725705
里昂帕尔迪厄|Lyon Part-Dieu|87723197
里昂佩拉什|Lyon Perrache|87722025
里昂圣埃克絮佩里|Lyon Saint-Exupéry TGV|87762906
圣艾蒂安|Saint-Étienne Châteaucreux|87726000
布雷斯地区布尔格|Bourg-en-Bresse|87743005
尼里约|Nurieux|87743351
贝勒加德|Bellegarde|87745000
日内瓦|Genève|85010082
阿讷马斯|Annemasse|87745497
托农莱班|Thonon-les-Bains|87745646
埃维昂莱班|Évian-les-Bains|87745679
克吕斯|Cluses|87746370
萨朗什|Sallanches - Megève|87746438
圣热尔韦莱班|Saint-Gervais-les-Bains|87746479
尚贝里|Chambéry|87741009
艾克斯莱班|Aix-les-Bains|87741132
阿讷西|Annecy|87746008
阿尔贝维尔|Albertville|87741645
穆捷|Moûtiers|87741728
艾姆-拉普拉涅|Aime - La Plagne|87741769
朗德里|Landry|87741777
圣莫里斯堡|Bourg-Saint-Maurice|87741793
圣阿夫尔|Saint-Avre - La Chambre|87741306
圣让德莫里耶讷|Saint-Jean-de-Maurienne|87742320
圣米歇尔-瓦卢瓦尔|Saint-Michel - Valloire|87742361
莫达讷|Modane|87742007
乌尔克斯|Oulx|83002048
格勒诺布尔|Grenoble|87747006
瓦朗斯TGV|Valence TGV|87763029
瓦朗斯|Valence Ville|87761007
蒙特利马尔|Montélimar|87764001
奥朗日|Orange|87765107
阿维尼翁中央|Avignon Centre|87765008
阿维尼翁TGV|Avignon TGV|87318964
阿尔勒|Arles|87753657
米拉马斯|Miramas|87753004
普罗旺斯艾克斯TGV|Aix-en-Provence TGV|87319012
马赛圣夏尔|Marseille Saint-Charles|87751008
土伦|Toulon|87755009
耶尔|Hyères|87755629
莱萨尔克-德拉吉尼昂|Les Arcs - Draguignan|87755447
圣拉斐尔|Saint-Raphaël|87757526
戛纳|Cannes|87757625
昂蒂布|Antibes|87757674
尼斯|Nice Ville|87756056
尼姆|Nîmes Centre|87775007
尼姆加尔桥|Nîmes Pont-du-Gard|87703975
蒙彼利埃圣罗克|Montpellier Saint-Roch|87773002
蒙彼利埃南法|Montpellier Sud de France|87688887
塞特|Sète|87773200
阿格德|Agde|87781278
贝济耶|Béziers|87781005
纳博讷|Narbonne|87781104
佩皮尼昂|Perpignan|87784009
菲格拉斯|Figueres-Vilafant|71043075
卡尔卡松|Carcassonne|87615286
图卢兹|Toulouse Matabiau|87611004
蒙托邦|Montauban|87611244
阿让|Agen|87586008
旺多姆|Vendôme - Villiers-sur-Loir|87571216
圣皮埃尔代科尔|Saint-Pierre-des-Corps|87571240
图尔|Tours|87571000
沙泰勒罗|Châtellerault|87575142
未来影视城|Futuroscope|87324095
普瓦捷|Poitiers|87575001
圣迈克桑|Saint-Maixent|87485490
尼奥尔|Niort|87485300
叙热尔|Surgères|87485227
拉罗谢尔|La Rochelle|87485003
昂古莱姆|Angoulême|87583005
利布尔讷|Libourne|87584052
波尔多|Bordeaux Saint-Jean|87581009
比加诺斯|Biganos-Facture|87582478
拉泰斯特|La Teste|87582643
阿卡雄|Arcachon|87582668
达克斯|Dax|87673202
巴约讷|Bayonne|87673004
比亚里茨|Biarritz|87673400
圣让德吕兹|Saint-Jean-de-Luz|87677120
昂代|Hendaye|87677005
奥尔泰兹|Orthez|87672253
波城|Pau|87672006
卢尔德|Lourdes|87671339
塔布|Tarbes|87671008
勒芒|Le Mans|87396002
拉瓦勒|Laval|87478404
维特雷|Vitré|87471508
雷恩|Rennes|87471003
多勒-布列塔尼|Dol-de-Bretagne|87478073
圣马洛|Saint-Malo|87478107
朗巴勒|Lamballe|87473108
圣布里厄|Saint-Brieuc|87473009
甘冈|Guingamp|87473207
普卢阿雷特|Plouaret-Trégor|87473181
拉尼永|Lannion|87473223
莫尔莱|Morlaix|87474338
朗代诺|Landerneau|87474239
布雷斯特|Brest|87474007
勒东|Redon|87471300
瓦讷|Vannes|87476606
欧赖|Auray|87476200
洛里昂|Lorient|87476002
坎佩莱|Quimperlé|87476317
罗斯波尔当|Rosporden|87474155
坎佩尔|Quimper|87474098
萨布莱|Sablé-sur-Sarthe|87396408
昂热|Angers Saint-Laud|87484006
索米尔|Saumur|87487603
昂斯尼|Ancenis|87481192
南特|Nantes|87481002
圣纳泽尔|Saint-Nazaire|87481705
波尔尼谢|Pornichet|87481747
拉博勒|La Baule-Escoublac|87481754
勒普利冈|Le Pouliguen|87481762
勒克鲁瓦西克|Le Croisic|87481788
永河畔拉罗什|La Roche-sur-Yon|87486019
莱萨布勒多洛讷|Les Sables-d'Olonne|87486449
凡尔赛尚捷|Versailles Chantiers|87393009
芒特拉若利|Mantes-la-Jolie|87381509
鲁昂|Rouen Rive-Droite|87411017
勒阿弗尔|Le Havre|87413013""".splitlines():
    _k, _f, _u = _r.split('|')
    STATIONS[_k] = (_f, _u)

# 勒阿弗尔方向的车停马西-帕莱索站，和马西 TGV 站并排相连，图上合成一点
SAME = {'87393579': '87393702'}

LINES = {k: v.split() for k, v in {
    # 北站：北方
    'NOs': '巴黎北站 阿拉斯 _n1 _n2 里尔欧洲',
    'NOs2': '_n1 里尔佛兰德',
    'NOs3': '里尔欧洲 加来-弗雷坦',
    'NOc1': '阿拉斯 朗斯 贝蒂讷 阿兹布鲁克 敦刻尔克',
    'NOc2': '阿拉斯 杜埃 瓦朗谢讷',
    'NOc3': '加来-弗雷坦 滨海布洛涅 埃塔普勒-勒图凯 朗迪弗利耶',
    'NOc4': '_cs 敦刻尔克',
    # 东站：东方
    'ESs': '巴黎东站 香槟-阿登TGV 默兹TGV 洛林TGV 斯特拉斯堡',
    'ESs2': '香槟-阿登TGV _ch 香槟沙隆',
    'ESs3': '默兹TGV _me 梅斯',
    'ESs4': '默兹TGV 南锡',
    'ESs5': '梅斯 _mf',
    'ESc1': '香槟-阿登TGV 兰斯 勒泰勒 沙勒维尔-梅济耶尔 色当',
    'ESc2': '香槟沙隆 维特里勒弗朗索瓦 巴勒迪克',
    'ESc3': '梅斯 蒂永维尔 贝唐堡 卢森堡',
    'ESc4': '南锡 埃皮纳勒 勒米尔蒙',
    'ESc5': '南锡 吕内维尔 _lu 萨尔堡 萨韦尔讷 斯特拉斯堡',
    'ESc6': '吕内维尔 孚日圣迪耶',
    'ESc7': '_fb 福尔巴克 萨尔布吕肯',
    'ESc8': '斯特拉斯堡 卡尔斯鲁厄',
    'ESc9': '斯特拉斯堡 奥芬堡',
    'ESca': '斯特拉斯堡 塞莱斯塔 科尔马',
    # 里昂站：勃艮第—瑞士
    'RRs': '巴黎里昂站 _b1 _ps 蒙巴尔',
    'RRc1': '蒙巴尔 第戎',
    'RRs2': '第戎 贝桑松TGV 贝尔福-蒙贝利亚尔TGV',
    'RRc2': '贝尔福-蒙贝利亚尔TGV _bf 米卢斯 巴塞尔',
    'RRc3': '第戎 多勒 穆沙尔 弗拉讷 瓦洛布 洛桑',
    'RRc4': '多勒 贝桑松维奥特 贝桑松TGV',
    # 里昂站：里昂
    'LYs': '巴黎里昂站 _b1 勒克勒佐TGV _b2 马孔-洛谢TGV _ly 里昂帕尔迪厄',
    'LYc1': '里昂帕尔迪厄 里昂佩拉什',
    'LYc2': '里昂帕尔迪厄 _se 圣艾蒂安',
    # 里昂站：阿尔卑斯
    'ALs': '巴黎里昂站 _b1 _b2 马孔-洛谢TGV _a1 里昂圣埃克絮佩里',
    'ALc1': '_a2 布雷斯地区布尔格 尼里约 贝勒加德 阿讷马斯 克吕斯 萨朗什 圣热尔韦莱班',
    'ALc2': '贝勒加德 日内瓦 洛桑',
    'ALc3': '阿讷马斯 托农莱班 埃维昂莱班',
    'ALc4': '_gx _gy 尚贝里',
    'ALc9': '尚贝里 艾克斯莱班 阿讷西',
    'ALc5': '尚贝里 _sa 阿尔贝维尔 穆捷 艾姆-拉普拉涅 朗德里 圣莫里斯堡',
    'ALc6': '尚贝里 圣阿夫尔 圣让德莫里耶讷 圣米歇尔-瓦卢瓦尔 莫达讷 乌尔克斯',
    'ALc7': '里昂圣埃克絮佩里 _g1 格勒诺布尔 阿尔贝维尔',
    # 里昂站：地中海
    'MEs': '巴黎里昂站 _b1 _b2 里昂圣埃克絮佩里 瓦朗斯TGV 阿维尼翁TGV _av 普罗旺斯艾克斯TGV 马赛圣夏尔',
    'MEs2': '瓦朗斯TGV _nf _na 尼姆',
    'MEs3': '瓦朗斯TGV _nf 尼姆加尔桥 _nb 蒙彼利埃南法',
    'MEc1': '尼姆 _nc 蒙彼利埃圣罗克 _nd 塞特 阿格德 贝济耶 纳博讷',
    'MEc2': '蒙彼利埃南法 _ne 塞特',
    'MEc3': '纳博讷 佩皮尼昂',
    'MEs4': '佩皮尼昂 菲格拉斯',
    'MEs5': '_v1 瓦朗斯',
    'MEc4': '瓦朗斯 蒙特利马尔 奥朗日 阿维尼翁中央 阿尔勒 米拉马斯',
    'MEc5': '马赛圣夏尔 _to 土伦 莱萨尔克-德拉吉尼昂 圣拉斐尔 _ca 戛纳 昂蒂布 尼斯',
    'MEc6': '土伦 耶尔',
    # 蒙帕纳斯：布列塔尼
    'BZs': '巴黎蒙帕纳斯 马西TGV _w1 勒芒 拉瓦勒 雷恩',
    'BZc1': '拉瓦勒 _vi 维特雷 _vj 雷恩',
    'BZc2': '雷恩 _br 朗巴勒 圣布里厄 甘冈 普卢阿雷特 莫尔莱 朗代诺 布雷斯特',
    'BZc3': '雷恩 _qr 勒东 瓦讷 欧赖 洛里昂 坎佩莱 罗斯波尔当 坎佩尔',
    'BZc4': '雷恩 多勒-布列塔尼 圣马洛',
    'BZc5': '普卢阿雷特 拉尼永',
    # 蒙帕纳斯：卢瓦尔
    'LOs': '巴黎蒙帕纳斯 马西TGV _w1 勒芒',
    'LOc1': '勒芒 萨布莱 昂热 昂斯尼 南特 圣纳泽尔 波尔尼谢 拉博勒 勒普利冈 勒克鲁瓦西克',
    'LOc2': '南特 永河畔拉罗什 莱萨布勒多洛讷',
    # 蒙帕纳斯：西南
    'AQs': '巴黎蒙帕纳斯 马西TGV _aq 旺多姆 圣皮埃尔代科尔 普瓦捷 昂古莱姆 _ax _bx 波尔多',
    'AQc1': '圣皮埃尔代科尔 图尔',
    'AQc2': '圣皮埃尔代科尔 _p1 沙泰勒罗 未来影视城 _p2 普瓦捷',
    'AQc3': '普瓦捷 _ro 圣迈克桑 尼奥尔 叙热尔 拉罗谢尔',
    'AQc4': '昂古莱姆 _l1 利布尔讷 _l2 波尔多',
    'AQc5': '波尔多 比加诺斯 拉泰斯特 阿卡雄',
    'AQc6': '波尔多 _dx 达克斯 巴约讷 比亚里茨 圣让德吕兹 昂代',
    'AQc7': '达克斯 奥尔泰兹 波城 卢尔德 塔布',
    'AQc8': '波尔多 阿让 蒙托邦 图卢兹',
    # 不进巴黎：跨区直通
    'DIs': '布鲁塞尔南站 里尔欧洲 _n2 _n1 阿拉斯 上皮卡第 戴高乐机场 马恩拉瓦莱 _t1 _t2 _b1 _b2 _ly 里昂帕尔迪厄',
    'DIs2': '_n3 里尔佛兰德',
    'DIs3': '马恩拉瓦莱 _t1 马西TGV _w1 勒芒 拉瓦勒 雷恩',
    'DIs4': '马西TGV _t3 _b0',
    'DIs5': '马西TGV _aq 圣皮埃尔代科尔 普瓦捷 昂古莱姆 _ax _bx 波尔多',
    'DIs6': '_cg _ce 香槟-阿登TGV 默兹TGV 洛林TGV 斯特拉斯堡',
    'DIs7': '梅斯 _mz 斯特拉斯堡',
    'DIs8': '第戎 贝桑松TGV 贝尔福-蒙贝利亚尔TGV',
    'DIs9': '_l0 里昂圣埃克絮佩里 瓦朗斯TGV 阿维尼翁TGV _av 普罗旺斯艾克斯TGV 马赛圣夏尔',
    'DIsa': '里昂帕尔迪厄 _pv 瓦朗斯TGV',
    'DIsb': '瓦朗斯TGV _nf _na 尼姆',
    'DIsc': '瓦朗斯TGV _nf 尼姆加尔桥 _nb 蒙彼利埃南法',
    'DIc1': '里尔佛兰德 图尔宽',
    'DIc2': '里尔佛兰德 杜埃 阿拉斯',
    'DIc3': '勒芒 昂热 南特',
    'DIc4': '圣皮埃尔代科尔 索米尔 _an 昂热',
    'DIc5': '圣皮埃尔代科尔 图尔',
    'DIc6': '马西TGV 凡尔赛尚捷 芒特拉若利 鲁昂 勒阿弗尔',
    'DIc7': '卢森堡 蒂永维尔 梅斯',
    'DIc8': '斯特拉斯堡 科尔马 米卢斯 _bf 贝尔福-蒙贝利亚尔TGV',
    'DIc9': '第戎 博讷 索恩河畔沙隆 马孔 _mv 里昂帕尔迪厄',
    'DIca': '里昂帕尔迪厄 里昂佩拉什',
    'DIcb': '尼姆 _nc 蒙彼利埃圣罗克 _nd 塞特 贝济耶 纳博讷 卡尔卡松 _tl 图卢兹',
    'DIcc': '蒙彼利埃南法 _ne 塞特',
    'DIce': '斯特拉斯堡 卡尔斯鲁厄',
    'DIcd': '马赛圣夏尔 _to 土伦 莱萨尔克-德拉吉尼昂 圣拉斐尔 _ca 戛纳 昂蒂布 尼斯',
}.items()}
