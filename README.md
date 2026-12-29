# 南京风地铁图（nanjing-style-metro-maps）

一套**数据驱动的地铁线路图生成框架 + 可视化编辑器**，默认主题按南京地铁官方《运营线路图》逐项量取。
线路、站名、位置、地形（山川河流、湖泊、森林、陨石坑……）全部写在一份 JSON 里，改数据就出新图。

| 南京（官方图复刻） | 北京 |
| :---: | :---: |
| [![南京地铁运营线路图](out/preview/nanjing.jpg)](out/nanjing.png) | [![北京轨道交通线路图](out/preview/beijing.jpg)](out/beijing.png) |
| **巴黎** | **里昂** |
| [![巴黎地铁运营线路图](out/preview/paris.jpg)](out/paris.png) | [![里昂轨道交通线路图](out/preview/lyon.jpg)](out/lyon.png) |
| **大阪** | **京都** |
| [![大阪地铁线路图](out/preview/osaka.jpg)](out/osaka.png) | [![京都轨道交通线路图](out/preview/kyoto.jpg)](out/kyoto.png) |
| **中国高铁** | **巴黎轨道交通全图** |
| [![中国高速铁路线路图](out/preview/hsr.jpg)](out/hsr.png) | [![巴黎轨道交通全图](out/preview/paris-full.jpg)](out/paris-full.png) |
| **火星「祝融市」（虚构）** | **东京** |
| [![祝融市地铁运营线路图](out/preview/mars.jpg)](out/mars.png) | [![东京地铁运营线路图](out/preview/tokyo.jpg)](out/tokyo.png) |
| **上海** | **广州** |
| [![上海轨道交通线路图](out/preview/shanghai.jpg)](out/shanghai.png) | [![广州地铁线路图](out/preview/guangzhou.jpg)](out/guangzhou.png) |
| **深圳** | **杭州** |
| [![深圳地铁线路图](out/preview/shenzhen.jpg)](out/shenzhen.png) | [![杭州地铁线路图](out/preview/hangzhou.jpg)](out/hangzhou.png) |
| **成都** | **重庆** |
| [![成都地铁线路图](out/preview/chengdu.jpg)](out/chengdu.png) | [![重庆轨道交通线路图](out/preview/chongqing.jpg)](out/chongqing.png) |
| **日本新干线** | **法国高铁** |
| [![日本新干线线路图](out/preview/japan.jpg)](out/japan.png) | [![法国高铁线路图](out/preview/france.jpg)](out/france.png) |

点图看原尺寸 PNG；矢量版在 `out/*.svg`。

## 成品

| 地图 | 版面来源 | 数据 | 成图 |
| --- | --- | --- | --- |
| 南京地铁运营线路图 | 复刻南京地铁官网 2026-09 版 | `maps/nanjing.json` | `out/nanjing.svg` / `.png` / `.pdf` |
| 南京风格 · 北京轨道交通（1–19、22 号线，昌平、亦庄、房山、燕房、S1、西郊、T1、两条机场线，440 站，截至 2026 年 12 月） | 手工设计走线，站序、换乘对过官方线网图 | `maps/beijing.json` | `out/beijing.svg` / `.png` / `.pdf` |
| 南京风格 · 上海轨道交通（1–18 号线、浦江线、磁浮线、市域机场线，415 站，截至 2026 年 12 月） | 手工设计走线，站序依据 OpenStreetMap，对过中文维基站表 | `maps/shanghai.json` | `out/shanghai.svg` / `.png` / `.pdf` |
| 南京风格 · 广州地铁（1–14、18、21、22 号线、广佛线、APM 线和佛山地铁 2、3 号线，383 站，含 2026 年 12 月 30 日开通的 12、13 号线新段和官桥站） | 手工设计走线，站序、换乘对过官方线网图 | `maps/guangzhou.json` | `out/guangzhou.svg` / `.png` / `.pdf` |
| 南京风格 · 深圳地铁（1–14、16、20 号线和 6 号线支线，351 站，截至 2026 年 12 月） | 手工设计走线，站序、站名、线色对过官方线网图 | `maps/shenzhen.json` | `out/shenzhen.svg` / `.png` / `.pdf` |
| 南京风格 · 杭州地铁（1–10、16、19 号线和杭海城际，绍兴 1 号线画到衙前，281 站，截至 2026 年 12 月 30 日） | 手工设计走线，站序逐站对过官网时刻表 | `maps/hangzhou.json` | `out/hangzhou.svg` / `.png` / `.pdf` |
| 南京风格 · 成都地铁（1–10、13、17–19、27、30 号线和市域铁路资阳线，364 站，截至 2026 年 12 月） | 手工设计走线，过河位置逐处和真实轨道核对，换乘对过 2025 年底官方线网图 | `maps/chengdu.json` | `out/chengdu.svg` / `.png` / `.pdf` |
| 南京风格 · 重庆轨道交通（1–6、9、10、15、18 号线，环线、空港线、国博线，江跳、璧铜两条市郊铁路，282 站，截至 2026 年 12 月） | 手工设计走线，过江位置逐处和真实轨道核对 | `maps/chongqing.json` | `out/chongqing.svg` / `.png` / `.pdf` |
| 南京风格 · 日本新干线（全部新干线、博多南线、Gala 支线，加三条衔接特急，120 站，截至 2026 年 12 月） | 手工设计走线和海岸线，站序对过日文维基 | `maps/japan.json` | `out/japan.svg` / `.png` / `.pdf` |
| 南京风格 · 法国高铁（TGV INOUI、OUIGO 高速车、Lyria、ICE，按巴黎始发站和方向分 9 色，加不进巴黎市区的跨区线，189 站，按 2026-12-28 起半年的时刻表） | 手工设计走线、海岸线和国境，停站和走法逐条对过 SNCF 时刻表 | `maps/france.json` | `out/france.svg` / `.png` / `.pdf` |
| 南京风格 · 巴黎地铁（1–14 号线 + 3bis / 7bis，321 站） | 手工设计走线，站序依据 OpenStreetMap | `maps/paris.json` | `out/paris.svg` / `.png` / `.pdf` |
| 南京风格 · 巴黎轨道交通全图（地铁、RER、市郊铁路、有轨电车、奥利机场内线、C1 缆车、蒙马特缆车，47 条线 501 站） | 手工设计走线，范围同 RATP 官方图，郊外断开并标明去向 | `maps/paris-full.json` | `out/paris-full.svg` / `.png` / `.pdf` |
| 南京风格 · 里昂轨道交通（地铁 A–D、缆车 F1/F2、电车 T1–T7、机场快线，147 站） | 手工设计走线，站序依据 OpenStreetMap | `maps/lyon.json` | `out/lyon.svg` / `.png` / `.pdf` |
| 南京风格 · 大阪地铁（Osaka Metro 9 条线，加直通的北大阪急行、近铁京阪奈线，121 站） | 手工设计走线，站序依据 OpenStreetMap | `maps/osaka.json` | `out/osaka.svg` / `.png` / `.pdf` |
| 南京风格 · 京都轨道交通（地铁、JR、阪急、近铁、京阪、岚电、叡电、嵯峨野观光小火车和三条缆车，19 条线 144 站） | 手工设计走线，站序依据 OpenStreetMap | `maps/kyoto.json` | `out/kyoto.svg` / `.png` / `.pdf` |
| 南京风格 · 东京地铁（东京地下铁 9 条线、都营地铁 4 条线，加 JR 山手线，229 站） | 手工设计走线，站序依据 OpenStreetMap | `maps/tokyo.json` | `out/tokyo.svg` / `.png` / `.pdf` |
| 南京风格 · 中国高速铁路（“八纵八横”16 条通道加区域连接线、城际，400 个站点，含台湾高铁，截至 2026-12-28 调图） | 手工设计走线，线网由新华社报道、中文维基百科线路列表和 OpenStreetMap 拼合核对 | `maps/hsr.json` | `out/hsr.svg` / `.png` / `.pdf` |
| 南京风格 · 火星「祝融市」地铁（虚构，10 条线 69 站） | 先推演城市（[docs/zhurong-city.md](docs/zhurong-city.md)）再手工设计走线，全部横 / 竖 / 45° | `maps/mars.json` | `out/mars.svg` / `.png` / `.pdf` |

除南京图照官方图复刻外，其余各图的版面都是手工重新设计的，不描官方示意图（做法见 [docs/METHOD.md](docs/METHOD.md)），再套上南京地铁的画法。
里昂的机场快线、大阪的两条直通线、京都的 JR 和私铁、东京的山手线等，用南京 S 号线那种条纹画。
核对用的资料在 `reference/`，清单见 [reference/README.md](reference/README.md)。

## 用法

需要 macOS、Node、Python 3（`numpy`、`opencv-python`）、Google Chrome，评审材料另需 `imagemagick`、`poppler`。安装见 [docs/HANDOVER.md](docs/HANDOVER.md)。

```bash
# 渲染：SVG；加 --png、--pdf 另出两种格式；加 --check 报告自动标签冲突
node tools/render.mjs maps/nanjing.json maps/paris.json --png --pdf

# 由脚本重新生成一座城市的数据（南京没有脚本，直接改 maps/nanjing.json）
python3 maps/build/run.py kyoto

# 重建 → 渲染 → 全部自检 → 切成评审分块；不写图名就做全部
tools/review-kit.sh /tmp/review kyoto

# 改过 maps/ 或 src/ 之后，刷新编辑器内置示例与单文件版
node tools/build-editor-data.mjs
```

单项检查：

```bash
# 站名墨迹是否压到线路 / 车站 / 徽标，是否互相重叠（像素级）
node tools/check-labels.mjs maps/paris.json /tmp/chk && python3 tools/check_labels.py /tmp/chk

# 换乘胶囊是否罩住每条线的停靠点
node tools/check-capsules.mjs maps/*.json

# 站名会不会被认成别的站
node tools/audit-label-owner.mjs maps/paris.json

# PDF 和 PNG 画得一样吗；和上次提交比，哪些站名、站位变了
python3 tools/check-pdf.py lyon
node tools/diff-labels.mjs lyon

# 线网变了没有（巴黎地铁 paris、里昂、大阪、东京；其余见 docs/DATA.md）
python3 tools/sources/osm.py check tokyo

# 列出每条线的每一段（方向、长度）和每一个拐点，改走线时用
node tools/audit-segments.mjs maps/paris.json
node tools/list-bends.mjs maps/paris.json

# 与参考图逐像素比对；把同一区域并排放大（x y w h 倍数）
python3 tools/compare.py reference/nanjing-official-2026-09.jpg out/nanjing.png out/cmp 1250,1450,620,560
python3 tools/cmp-crop.py reference/nanjing-official-2026-09.jpg out/nanjing.png /tmp/a.png 1560 1680 160 170 4

# 从官方矢量 PDF 重新提取几何（先 pdftocairo -svg 转成 SVG）
python3 tools/trace/ratp_extract.py ratp.svg reference/paris/osm_lines.json reference/paris/ratp_layout.json
python3 tools/trace/tcl_extract.py tcl.svg reference/lyon/osm_lines.json reference/lyon/tcl_layout.json
```

编辑器：直接双击 `editor/index.html`（或单文件版 `editor/standalone.html`，可以拷到任何地方）。

- 红圈 = 车站，黄方块 = 当前线路的折点，蓝菱形 = 标签；拖动即改数据，实时重绘
- 「参考底图」叠一张官方图当描图底板（可调透明度 / 置顶）
- 右侧可改站名、类型、标签方位、图标、线路颜色与样式；可加站、加折点、加线路；⌘Z 撤销
- 「保存 JSON / 导出 SVG / 导出 PNG」

## 结构

```
src/metromap.js          渲染器（无依赖，浏览器与 Node 通用）：JSON → SVG
editor/                  可视化编辑器（index.html + 打包好的 maps.js / standalone.html）
maps/*.json              地图数据
maps/build/run.py        重新生成一张图：python3 maps/build/run.py <图名>
maps/build/<城市>/       一张图一个目录：design.py 是手写的设计，早先的图另有 draw.py、check.py、names.py
maps/build/lib/engine.py 新图共用的连线；netcheck.py 是共用的核对
maps/build/lib/layout.py 各城市共用的几何：匀开车站、并行偏移、拐点求交、胶囊、河道
maps/build/lib/checks.py 各城市共用的核对：线线交叉、过河、已知误报登记
maps/build/maps.json     城市清单，评审材料和编辑器都读它
tools/                   渲染、自检、评审材料、站名自动摆放
tools/sources/           从 OpenStreetMap、维基取站序、轨道、河道、译名，查线网变化和漏画的换乘
tools/trace/             从官方图提取几何：位图（南京，存档）与矢量 PDF（巴黎、里昂）
tools/topology/          巴黎的站序、交叉和河岸关系，建图时用来核对
reference/               核对用的公开数据；官方原图不随仓库分发
```

## 文档

- [docs/HANDOVER.md](docs/HANDOVER.md)：**接手先读这一页**——跑起来、改一处、更新线网、没核实的事
- [docs/NEW_CITY.md](docs/NEW_CITY.md)：画一座新城市，从取数到第一张草图
- [docs/METHOD.md](docs/METHOD.md)：做法——流程、设计原则、核对、评审、用语
- [docs/DATA.md](docs/DATA.md)：数据从哪来，怎么重新取
- [docs/LESSONS.md](docs/LESSONS.md)：各张图踩过的坑
- [docs/MAPS.md](docs/MAPS.md)：每张图的收录范围、取舍、没核实的地方、评审经过
- [docs/review-brief.md](docs/review-brief.md)：评审说明模板
- [docs/FORMAT.md](docs/FORMAT.md)：数据格式
- [docs/zhurong-city.md](docs/zhurong-city.md)：祝融市的城市设定

## 框架做了什么

- **线路**：任意角度折线 + 圆角；市区线（实心）/ 市域线（五道条纹）/ 规划线；支线、环线、并行区段偏移
- **车站**：普通站圆点、终点站圆环、换乘站胶囊（朝向可自动判断）、枢纽大圆；铁路 / 长途 / 机场等图标
- **自动等距**：路径里不给坐标的站，自动在前后定位点之间均分——画一条新线只需几个锚点
- **自动标签**：8 方位 × 2 档距离，避让站名、线路、站点、徽标、图标并整体迭代；长站名可在连字符处折两行，再长才横向压缩；
  `--check` 会列出仍有冲突的站，手工用 `label.pos` 或 `label.dx/dy` 定死
- **地形**：水系多边形、河道（中心线 + 宽度）、岛、湖（波纹）、绿地、远山剪影，以及任意填充 / 描边 / 图案的多边形、矩形、椭圆
- **图廓**：标题、指北针、底对齐的侧栏图例（由线路数据自动生成）、出站换乘；线路号徽标自动避开线路、车站和别的徽标

## 需要知道的事

- 除南京外都是非官方地图，站序和译名各有取舍，部分内容没有核实，用之前先看 [docs/MAPS.md](docs/MAPS.md)
- 图例里的标志都是给这套图画的，不是运营方的官方标志；这是个人作品，与各运营方无关
- 官方原图版权归各运营方所有，不随仓库分发，获取方式见 [reference/README.md](reference/README.md)；没有它们也能渲染所有图，只是不能重新提取几何或做南京图的像素比对
- 提交历史里 `8166eaa`、`76bf9ac` 两个中间版本的巴黎图有几十个站丢线，`c9338d1` 起已修复
