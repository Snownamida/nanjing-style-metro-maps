"""大阪各站：数据里的日文名 → (中文名, 英文名)。中文名取中文维基百科各站条目，转成简体；英文按 Osaka Metro 官网的写法；北大阪急行和近铁各站对过英文维基百科和 OpenStreetMap，学研两站按近铁官网加连字符。"""
_T = '''江坂 江坂 Esaka|東三国 东三国 Higashimikuni|新大阪 新大阪 Shin-Osaka|西中島南方 西中岛南方 Nishinakajima-Minamigata|中津 中津 Nakatsu|梅田 梅田 Umeda|淀屋橋 淀屋桥 Yodoyabashi|本町 本町 Hommachi|心斎橋 心斋桥 Shinsaibashi|なんば 难波 Namba|大国町 大国町 Daikokucho|動物園前 动物园前 Dobutsuen-mae|天王寺 天王寺 Tennoji|昭和町 昭和町 Showacho|西田辺 西田边 Nishitanabe|長居 长居 Nagai|あびこ 我孙子 Abiko|北花田 北花田 Kitahanada|新金岡 新金冈 Shinkanaoka|なかもず 中百舌鸟 Nakamozu
大日 大日 Dainichi|守口 守口 Moriguchi|太子橋今市 太子桥今市 Taishibashi-Imaichi|千林大宮 千林大宫 Sembayashi-Omiya|関目高殿 关目高殿 Sekime-Takadono|野江内代 野江内代 Noe-Uchindai|都島 都岛 Miyakojima|天神橋筋六丁目 天神桥筋六丁目 Tenjimbashisuji 6-chome|中崎町 中崎町 Nakazakicho|東梅田 东梅田 Higashi-Umeda|南森町 南森町 Minamimorimachi|天満橋 天满桥 Temmabashi|谷町四丁目 谷町四丁目 Tanimachi 4-chome|谷町六丁目 谷町六丁目 Tanimachi 6-chome|谷町九丁目 谷町九丁目 Tanimachi 9-chome|四天王寺前夕陽ヶ丘 四天王寺前夕阳丘 Shitennoji-mae Yuhigaoka|阿倍野 阿倍野 Abeno|文の里 文之里 Fuminosato|田辺 田边 Tanabe|駒川中野 驹川中野 Komagawa-Nakano|平野 平野 Hirano|喜連瓜破 喜连瓜破 Kire-Uriwari|出戸 出户 Deto|長原 长原 Nagahara|八尾南 八尾南 Yao-minami
西梅田 西梅田 Nishi-Umeda|肥後橋 肥后桥 Higobashi|四ツ橋 四桥 Yotsubashi|花園町 花园町 Hanazonocho|岸里 岸里 Kishinosato|玉出 玉出 Tamade|北加賀屋 北加贺屋 Kitakagaya|住之江公園 住之江公园 Suminoekoen
夢洲 梦洲 Yumeshima|コスモスクエア 宇宙广场 Cosmosquare|大阪港 大阪港 Osakako|朝潮橋 朝潮桥 Asashiobashi|弁天町 弁天町 Bentencho|九条 九条 Kujo|阿波座 阿波座 Awaza|堺筋本町 堺筋本町 Sakaisuji-Hommachi|森ノ宮 森之宫 Morinomiya|緑橋 绿桥 Midoribashi|深江橋 深江桥 Fukaebashi|高井田 高井田 Takaida|長田 长田 Nagata
野田阪神 野田阪神 Nodahanshin|玉川 玉川 Tamagawa|西長堀 西长堀 Nishinagahori|桜川 樱川 Sakuragawa|日本橋 日本桥 Nippombashi|鶴橋 鹤桥 Tsuruhashi|今里 今里 Imazato|新深江 新深江 Shin-Fukae|小路 小路 Shoji|北巽 北巽 Kita-Tatsumi|南巽 南巽 Minami-Tatsumi
扇町 扇町 Ogimachi|北浜 北滨 Kitahama|長堀橋 长堀桥 Nagahoribashi|恵美須町 惠美须町 Ebisucho|天下茶屋 天下茶屋 Tengachaya
大正 大正 Taisho|ドーム前千代崎 圆顶球场前千代崎 Dome-mae Chiyozaki|西大橋 西大桥 Nishiohashi|松屋町 松屋町 Matsuyamachi|玉造 玉造 Tamatsukuri|大阪ビジネスパーク 大阪商务园区 Osaka Business Park|京橋 京桥 Kyobashi|蒲生四丁目 蒲生四丁目 Gamo 4-chome|今福鶴見 今福鹤见 Imafuku-Tsurumi|横堤 横堤 Yokozutsumi|鶴見緑地 鹤见绿地 Tsurumi-ryokuchi|門真南 门真南 Kadoma-minami
井高野 井高野 Itakano|瑞光四丁目 瑞光四丁目 Zuiko 4-chome|だいどう豊里 大桐丰里 Daido-Toyosato|清水 清水 Shimizu|新森古市 新森古市 Shimmori-Furuichi|関目成育 关目成育 Sekime-Seiiku|鴫野 鴫野 Shigino
トレードセンター前 贸易中心前 Trade Center-mae|中ふ頭 中埠头 Nakafuto|ポートタウン西 港城西 Port Town-nishi|ポートタウン東 港城东 Port Town-higashi|フェリーターミナル 渡船大楼 Ferry Terminal|南港東 南港东 Nanko-higashi|南港口 南港口 Nanko-guchi|平林 平林 Hirabayashi
箕面萱野 箕面萱野 Minoh-Kayano|箕面船場阪大前 箕面船场阪大前 Minoh-Semba Handai-mae|千里中央 千里中央 Senri-Chuo|桃山台 桃山台 Momoyamadai|緑地公園 绿地公园 Ryokuchi-Koen
荒本 荒本 Aramoto|吉田 吉田 Yoshita|新石切 新石切 Shin-Ishikiri|生駒 生驹 Ikoma|白庭台 白庭台 Shiraniwadai|学研北生駒 学研北生驹 Gakken-Kita-Ikoma|学研奈良登美ヶ丘 学研奈良登美丘 Gakken-Nara-Tomigaoka'''
NAMES = {}
for w in _T.replace('\n', '|').split('|'):
    a, b, c = w.split(' ', 2); NAMES[a] = (b, c)
