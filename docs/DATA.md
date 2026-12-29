# 数据从哪来，怎么重新取

所有取数时间都是 2026 年 12 月 27–29 日。每张图没核实的地方写在 [MAPS.md](MAPS.md)，官方原图的下载位置写在 [reference/README.md](../reference/README.md)。

## 线网变了没有

```bash
python3 tools/sources/osm.py check tokyo      # 巴黎地铁 paris、里昂 lyon、大阪 osaka、东京 tokyo
```

重新抓一遍站序，和 `reference/` 里存的比，列出哪条线多了、少了哪些站。线路关系编号、坐标原点、河名都登记在 `reference/sources.json`。
编号失效或要加新线时，用 `osm.py find <城市>` 列出范围内的线路关系，再改 `sources.json`。
要更新数据，用 `osm.py fetch <城市> <目录>` 取到临时目录。文件名和格式与 `reference/<城市>/` 里的相同，看过可以直接拷进去。大阪的北大阪急行会照抄现有数据。

OpenStreetMap 上有的线不一定已经开通，以运营方公告为准。

## 各城市

坐标都换成平面米数：x 向东、y 向南，原点见 `sources.json`。

| 城市 | 站序和位置 | 改站序改哪里 | 站名和换乘 | 注意 |
| --- | --- | --- | --- | --- |
| 南京 | 官网线路图（2026-09 版）逐像素提取 | `maps/nanjing.json` | 图上识别，再逐站对照 | `maps/nanjing.json` 就是源头，直接改它；没有生成脚本 |
| 北京 | 站序、换乘、英文、线色按 2026-12 官方线网图；经纬度按 OpenStreetMap 的车站，存在 `beijing/stations.json` | `reference/beijing/stations.json` | 官方线网图 | 官方图来自 2026-12-24 前后的开通报道（[北京日报](https://news.bjd.com.cn/2026/12/24/12080344.shtml)、[腾讯新闻](https://news.qq.com/rain/a/20261224A0HX6600)）。`stations.json` 没有自动更新脚本，改线时手工对着官方图改 |
| 巴黎地铁 | OpenStreetMap，`paris/osm_lines.json` | 站序在底稿 `paris/base.json`，由 `paris/base.py` 从 `reference/paris/ratp_layout.json` 生成，加站从那里加起；`osm_lines.json` 供核对 | 中文维基条目名，`paris/names_zh.json` | 站序、交叉由 `tools/topology/extract.py` 整理成 `topology.json` |
| 巴黎全图 | 范围按 RATP 的 Plan Métro（2026-01 版），站序对过 OpenStreetMap | 地铁沿用上一行；其余线在 `paris_full/design.py` | 中文维基，其次自译 | 查漏换乘用 `osm.py raw paris` 加 `shared_stops.py` |
| 里昂 | OpenStreetMap | `reference/lyon/osm_stops_xy.json` | 中文维基，其次自译 | |
| 大阪 | OpenStreetMap；和中文维基 9 条线的站表逐站比过 | `reference/osaka/osm_stops_xy.json` | 中文维基条目名；英文对过 [Osaka Metro](https://subway.osakametro.co.jp/en/)、[近铁](https://www.kintetsu.co.jp/station/en_index.html)官网 | 北大阪急行（`Q`）没有合适的线路关系，六站是按站名单独取的 |
| 京都 | 站序手工列出，位置按站名和运营方在 OpenStreetMap 里配；同名站很多 | `kyoto/design.py` 的 `SEQ` | 换乘查运营方官网（[京阪](https://www.keihan.co.jp/traffic/station/interchange/kyoto.html)、JR 西日本 `eki.jr-odekake.net`、近铁、[叡电](https://eizandensha.co.jp/)、[岚电](https://www.keifuku.co.jp/cms/randen_howto/)），路线色和改名查日文维基 | 站序在 `kyoto/design.py` 的 `SEQ`；用 `osm.py find kyoto` 找线路关系核对 |
| 东京 | OpenStreetMap，带轨道几何 | `reference/tokyo/osm_stops_xy.json` | 中文维基条目名转简体；换乘查日文维基各站条目的“乗換”栏 | 东京地下铁官网拒绝脚本访问（403） |
| 上海 | OpenStreetMap，带轨道几何；站名和中文维基各线站表比过 | `sources.json` 的 `shanghai` 段（改名、拆分、插站），取到 `reference/shanghai/net.json` | 出站换乘按中文维基站表的附注 | 英文站名、线色出处见 `reference/shanghai/facts.md`；申通地铁官网打不开 |
| 广州 | OpenStreetMap，带轨道几何；重新取数后先跑 `reference/guangzhou/patch.py`，补 2026-12-30 开通的 12、13 号线新段和官桥站 | `sources.json` 的 `guangzhou` 段 | 官方线网图，出处见 `reference/guangzhou/facts.md` | OpenStreetMap 补上之前，`osm.py check` 会一直报 4、12、13 号线不同 |
| 深圳 | OpenStreetMap，带轨道几何；站序、站名、英文名、线色按市政府英文网登的官方线网图 | `sources.json` 的 `shenzhen` 段 | 官方线网图 | 出处见 `reference/shenzhen/facts.md` |
| 杭州 | OpenStreetMap，带轨道几何；站序逐站对过官网时刻表接口 | `sources.json` 的 `hangzhou` 段 | 官方线网图，出处见 `reference/hangzhou/facts.md` | 10 号线北段新站的英文名没有官方来源 |
| 成都 | OpenStreetMap，带轨道几何；重新取数后先跑 `reference/chengdu/fix.py` 补上漏掉的七站 | `sources.json` 的 `chengdu` 段 | 2025 年 12 月官方线网图，出处见 `reference/chengdu/facts.md` | 官方图只有小图，英文站名和线色用的是第三方资料 |
| 重庆 | OpenStreetMap，带轨道几何 | `sources.json` 的 `chongqing` 段 | 出处见 `reference/chongqing/facts.md` | 江跳线和 5 号线贯通，6 号线重庆东站段单列 |
| 日本新干线 | OpenStreetMap 的轨道和海岸线，站序逐站对过日文维基 | `maps/build/japan/fetch.py` | 中文维基条目名转简体 | 停站是各车次的合集；出处见 `reference/japan/facts.md` |
| 法国高铁 | SNCF 公开时刻表（GTFS），停站、班次、坐标都从里面算 | `france/lines.py`，改完重跑 `france/fetch.py` | 中文维基条目名，其次自译 | 每次换图（七月、十二月）重新下载；`france/check.py` 会列出停站和图不一致的地方 |
| 中国高铁 | 新华社调图和通车报道、中文维基《中华人民共和国高铁线路列表》、OpenStreetMap 三方拼合 | `hsr/design.py` 的 `M`（通道）和 `R`（区域线） | 中文站名 | 见下 |
| 火星 | 虚构，[zhurong-city.md](zhurong-city.md) | `mars/draw.py` | | |

### 换乘、译名的查法

```bash
python3 tools/sources/wiki.py transfers ja 岩本町駅 秋葉原     # 日文车站条目里提到换乘的句子
python3 tools/sources/wiki.py names ja 条目名.txt 输出.json  # 每行一个条目名 → 中文条目名和中英文标签
python3 tools/sources/wiki.py text zh.wikipedia.org 御堂筋線 # 条目源码，自己读站表
```

### 中国高铁

台湾高铁：站序和英文名按[台湾高铁官网](https://en.thsrc.com.tw/)和[英文维基站表](https://en.wikipedia.org/wiki/Taiwan_High_Speed_Rail)，车站位置按 OpenStreetMap。

收录规则先看 [MAPS.md](MAPS.md)。线网依据：

- 通道划分：[国家《中长期铁路网规划》](https://www.ndrc.gov.cn/xxgk/zcfb/ghwb/201607/t20160720_962188.html)（2016）
- 已开通的线：新华社 [2026-12-28 调图](https://www.news.cn/politics/20261228/2518541012f74f568dd6ececd63acb2a/c.html)、[2026-12-17 八纵八横进度](https://www.news.cn/politics/20261217/b7e625dea44144bfb3b2ad040ab55bf5/c.html)，中文维基线路列表
- 相邻关系：沿 OpenStreetMap 轨道逐对核对

```bash
python3 tools/sources/hsr_tracks.py fetch /tmp/hsr      # 约 30 MB，几分钟
python3 tools/sources/hsr_tracks.py verify /tmp/hsr     # 核对 hsr/design.py 里的每一对相邻城市
```

每年一月、七月、十二月前后调图，更新时先查新华社当次的调图稿。

## 地形

- 河道按 OpenStreetMap 的位置定从哪两站之间穿过，形状是手画的
- 绿地、森林按真实范围或示意，各图说明里写明
- 皇居范围：OpenStreetMap 上名为“皇居”“皇居東御苑”“北の丸公園”“皇居外苑”的面
