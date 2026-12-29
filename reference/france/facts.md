# 法国高铁：资料与依据

截止 2026-12-29。非官方整理。

## 数据

- 车次、停站、坐标：SNCF 公开时刻表（GTFS，2026-12-28 版），[下载](https://eu.ftp.opendatasoft.com/sncf/plandata/Export_OpenData_SNCF_GTFS_NewTripId.zip)，说明见 [data.gouv.fr](https://www.data.gouv.fr/datasets/horaires-sncf)
- `net.json`：站序（来自 `maps/build/france/lines.py`）、坐标（相对巴黎市中心的米数，x 向东、y 向南）、法文站名
- `services.json`：2026-12-28 起 182 天里，TGV INOUI、OUIGO、Lyria、ICE 的每一种走法和趟数，往返合计；两个车次重联只算一趟。607 种走法、116786 趟
- 重新生成：`PYTHONPATH=maps/build python3 -m france.fetch <解压目录> 20261228 182`

时刻表里含 TER 的站两千多个，含高速列车的约两百个，这是选“高铁”不选“铁路”的依据。

## 线路分组和名称

- 编号：时刻表 `routes.txt` 的 `route_short_name`，例如 `401A Paris - Brest TGV`、`631C Paris - Languedoc Roussillon TGV`、`081A Bretagne - Sud Est TGV`
- SNCF 准点率数据按 Atlantique、Est、Nord、Sud-Est 四个“轴”分：[Régularité mensuelle TGV par axe](https://www.data.gouv.fr/datasets/regularite-mensuelle-tgv-par-axe)
- 监管机构 ART 的过路费分段（2026 年研究，转述 SNCF Réseau）：[报告](https://www.autorite-transports.fr/wp-content/uploads/2026/06/ec2026-cahier-thematique-1-amenagement-du-territoire.pdf)
- 中文叫法：中文维基“北部高速铁路”“东部高速铁路”；新华社“大西洋、北部和东部三个干线方向”（[2024 年](http://www.news.cn/world/20240726/364bfc2fe6f1474792ae39b89b8df0ef/c.html)）。intersecteurs 没查到通行中文译名，“跨区”是自译

## 高速新线

据法文维基各条目：[Sud-Est](https://fr.wikipedia.org/wiki/LGV_Sud-Est)、[Atlantique](https://fr.wikipedia.org/wiki/LGV_Atlantique)、[Nord](https://fr.wikipedia.org/wiki/LGV_Nord)、[Interconnexion Est](https://fr.wikipedia.org/wiki/LGV_Interconnexion_Est)、[Rhône-Alpes](https://fr.wikipedia.org/wiki/LGV_Rhône-Alpes)、[Méditerranée](https://fr.wikipedia.org/wiki/LGV_Méditerranée)、[Est](https://fr.wikipedia.org/wiki/LGV_Est_européenne)、[Perpignan–Figueras](https://fr.wikipedia.org/wiki/Ligne_de_Perpignan_à_Figueras)、[Rhin-Rhône](https://fr.wikipedia.org/wiki/LGV_Rhin-Rhône)、[Bretagne–Pays de la Loire](https://fr.wikipedia.org/wiki/LGV_Bretagne-Pays_de_la_Loire)、[尼姆—蒙彼利埃绕行线](https://fr.wikipedia.org/wiki/Contournement_ferroviaire_de_Nîmes_et_de_Montpellier)。

官方路网图：[SNCF Réseau《Carte du réseau ferré national》](https://www.sncf-reseau.com/fr/cartes/carte-du-reseau-ferre-national)，2026 年 4 月版 PDF（网站有人机验证，脚本取不到，要用浏览器下载）。高速新线是青色，既有线是紫色，画在真实地形上，附巴黎、里昂、里尔、洛林等放大图，查分岔在哪一侧、从哪里接轨最方便。它画的是轨道，不含停站和车次。

同源的公开数据：[线路最高时速](https://ressources.data.sncf.com/explore/dataset/vitesse-maximale-nominale-sur-ligne/)、[高速线分类](https://ressources.data.sncf.com/explore/dataset/lignes-lgv-et-par-ecartement/)，用来逐段算高速新线占比。

没有开通、不画：波尔多—图卢兹、蒙彼利埃—佩皮尼昂、里昂—都灵、鲁瓦西—皮卡第连接线（推迟到 2028 年 12 月，检索摘要）。

## 变化

- 2026-12-13 换图后新增 OUIGO 斯特拉斯堡—马赛每日一对，巴黎—柏林 ICE 恢复；2027 年夏天才开的里昂—波尔多 OUIGO、布鲁塞尔—斯特拉斯堡—巴塞尔不画（[escapadeur](https://escapadeur.eu/france-en-train/nouveautes-tgv-en-2027/)）
- 欧洲之星 2020 年起不停加来-弗雷坦（[国民议会质询](https://questions.assemblee-nationale.fr/q17/17-12526QE.htm)，检索摘要）

## 站名

中文名按 UIC 编号从维基数据取中文维基条目名，转简体，去掉“站”“城站”。车站没有条目的约二十站（弗拉讷、瓦洛布、奥尔泰兹、圣阿夫尔等）用城镇的条目名，评审逐条对过。
