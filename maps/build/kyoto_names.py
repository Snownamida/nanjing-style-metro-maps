"""京都各站的中文名和罗马字。"""
# 中文名：简体，依中文维基百科条目名；第三项是图上的罗马字（官方写法，去长音符）
N = {}
for r in '''国際会館|国际会馆|Kokusaikaikan
松ヶ崎|松崎|Matsugasaki
北山|北山|Kitayama
北大路|北大路|Kitaoji
鞍馬口|鞍马口|Kuramaguchi
今出川|今出川|Imadegawa
丸太町|丸太町|Marutamachi
烏丸御池|乌丸御池|Karasuma Oike
四条烏丸|四条/乌丸|Shijo / Karasuma
五条|五条|Gojo
京都|京都|Kyoto
九条|九条|Kujo
K十条|十条|Jujo
くいな橋|水鸡桥|Kuinabashi
竹田|竹田|Takeda
天神川|太秦天神川/岚电天神川|Uzumasa-Tenjingawa / Randen-Tenjingawa
西大路御池|西大路御池|Nishioji Oike
二条|二条|Nijo
二条城前|二条城前|Nijojo-mae
京都市役所前|京都市役所前|Kyoto Shiyakusho-mae
三条|三条京阪/三条|Sanjo Keihan / Sanjo
東山|东山|Higashiyama
蹴上|蹴上|Keage
御陵|御陵|Misasagi
山科|山科/京阪山科|Yamashina / Keihan-Yamashina
東野|东野|Higashino
椥辻|椥辻|Nagitsuji
小野|小野|Ono
醍醐|醍醐|Daigo
石田|石田|Ishida
六地蔵|六地藏|Rokujizo
京阪六地蔵|六地藏|Rokujizo
大山崎|大山崎|Oyamazaki
西山天王山|西山天王山|Nishiyama-Tennozan
長岡天神|长冈天神|Nagaoka-Tenjin
西向日|西向日|Nishi-Muko
東向日|东向日|Higashi-Muko
洛西口|洛西口|Rakusaiguchi
桂|桂|Katsura
西京極|西京极|Nishi-Kyogoku
西院|西院|Saiin / Sai
大宮|大宫/四条大宫|Omiya / Shijo-Omiya
京都河原町|京都河原町|Kyoto-Kawaramachi
上桂|上桂|Kami-Katsura
松尾大社|松尾大社|Matsuo-taisha
阪急嵐山|岚山|Arashiyama
石清水八幡宮|石清水八幡宫|Iwashimizu-hachimangu
淀|淀|Yodo
中書島|中书岛|Chushojima
伏見桃山|伏见桃山|Fushimi-momoyama
丹波橋|丹波桥/近铁丹波桥|Tambabashi / Kintetsu-Tambabashi
墨染|墨染|Sumizome
藤森|藤森|Fujinomori
龍谷大前深草|龙谷大前深草|Ryukokudai-mae-fukakusa
伏見稲荷|伏见稻荷|Fushimi-inari
鳥羽街道|鸟羽街道|Tobakaido
東福寺|东福寺|Tofukuji
七条|七条|Shichijo
清水五条|清水五条|Kiyomizu-gojo
祇園四条|祇园四条|Gion-shijo
神宮丸太町|神宫丸太町|Jingu-marutamachi
出町柳|出町柳|Demachiyanagi
観月橋|观月桥|Kangetsukyo
桃山南口|桃山南口|Momoyama-minamiguchi
京阪木幡|木幡|Kowata
京阪黄檗|黄檗|Obaku
三室戸|三室户|Mimurodo
京阪宇治|宇治|Uji
四宮|四宫|Shinomiya
追分|追分|Oiwake
大谷|大谷|Otani
上栄町|上荣町|Kamisakaemachi
びわ湖浜大津|琵琶湖滨大津|Biwako-hamaotsu
元田中|元田中|Mototanaka
茶山|茶山·京都艺术大学|Chayama-Kyoto Geijutsudaigaku
一乗寺|一乘寺|Ichijoji
修学院|修学院|Shugakuin
宝ヶ池|宝池|Takaragaike
三宅八幡|三宅八幡|Miyake-Hachiman
八瀬比叡山口|八濑比叡山口|Yase-Hieizanguchi
八幡前|八幡前|Hachiman-mae
岩倉|岩仓|Iwakura
木野|木野|Kino
京都精華大前|京都精华大前|Kyoto Seikadai-mae
二軒茶屋|二轩茶屋|Nikenchaya
市原|市原|Ichihara
二ノ瀬|二之濑|Ninose
貴船口|贵船口|Kibuneguchi
鞍馬|鞍马|Kurama
西大路三条|西大路三条|Nishioji-Sanjo
山ノ内|山之内|Yamanouchi
蚕ノ社|蚕之社|Kaikonoyashiro
太秦広隆寺|太秦广隆寺|Uzumasa-Koryuji
帷子ノ辻|帷子之辻|Katabiranotsuji
有栖川|有栖川|Arisugawa
車折神社|车折神社|Kurumazaki-jinja
鹿王院|鹿王院|Rokuoin
嵐電嵯峨|岚电嵯峨|Randen-Saga
嵐電嵐山|岚山|Arashiyama
撮影所前|摄影所前|Satsueisho-mae
常盤|常盘|Tokiwa
鳴滝|鸣泷|Narutaki
宇多野|宇多野|Utano
御室仁和寺|御室仁和寺|Omuro-Ninnaji
妙心寺|妙心寺|Myoshinji
龍安寺|龙安寺|Ryoanji
等持院|等持院·立命馆大学衣笠校区前|Tojiin-Ritsumeikan University
北野白梅町|北野白梅町|Kitano-Hakubaicho
山崎|山崎|Yamazaki
長岡京|长冈京|Nagaokakyo
向日町|向日町|Mukomachi
桂川|桂川|Katsuragawa
西大路|西大路|Nishioji
大津|大津|Otsu
大津京|大津京|Otsukyo
稲荷|稻荷|Inari
JR藤森|JR藤森|JR Fujinomori
桃山|桃山|Momoyama
JR木幡|木幡|Kohata
JR黄檗|黄檗|Obaku
JR宇治|宇治|Uji
梅小路京都西|梅小路京都西|Umekoji-Kyotonishi
丹波口|丹波口|Tambaguchi
円町|圆町|Emmachi
花園|花园|Hanazono
太秦|太秦|Uzumasa
嵯峨嵐山|嵯峨岚山/小火车嵯峨|Saga-Arashiyama / Torokko Saga
保津峡|保津峡|Hozukyo
馬堀|马堀|Umahori
亀岡|龟冈|Kameoka
東寺|东寺|Toji
KT十条|十条|Jujo
上鳥羽口|上鸟羽口|Kamitobaguchi
伏見|伏见|Fushimi
桃山御陵前|桃山御陵前|Momoyamagoryo-mae
向島|向岛|Mukaijima
小倉|小仓|Ogura
伊勢田|伊势田|Iseda
大久保|大久保|Okubo
トロッコ嵐山|小火车岚山|Torokko Arashiyama
トロッコ保津峡|小火车保津峡|Torokko Hozukyo
トロッコ亀岡|小火车龟冈|Torokko Kameoka
ケーブル八瀬|缆车八濑|Cable Yase
ケーブル比叡|缆车比叡|Cable Hiei
山門|山门|Sammon
多宝塔|多宝塔|Tahoto
八幡宮口|缆车八幡宫口|Cable-hachimangu-guchi
八幡宮山上|缆车八幡宫山上|Cable-hachimangu-sanjo'''.split('\n'):
    k, z, e = r.split('|')
    N[k] = (z, e)
