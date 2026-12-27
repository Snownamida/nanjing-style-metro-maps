# 南京风地铁图（nanjing-style-metro-maps）

一套**数据驱动的地铁线路图生成框架 + 可视化编辑器**，默认主题按南京地铁官方《运营线路图》逐项量取。
线路、站名、位置、地形（山川河流、湖泊、森林、陨石坑……）全部写在一份 JSON 里，改数据就出新图。

| 南京（官方图复刻） | 巴黎 |
| :---: | :---: |
| [![南京地铁运营线路图](out/preview/nanjing.jpg)](out/nanjing.png) | [![巴黎地铁运营线路图](out/preview/paris.jpg)](out/paris.png) |
| **里昂** | **火星「祝融市」（虚构）** |
| [![里昂地铁运营线路图](out/preview/lyon.jpg)](out/lyon.png) | [![祝融市地铁运营线路图](out/preview/mars.jpg)](out/mars.png) |

点图看原尺寸 PNG；矢量版在 `out/*.svg`。

## 成品

| 地图 | 版面来源 | 数据 | 成图 |
| --- | --- | --- | --- |
| 南京地铁运营线路图 | 复刻南京地铁官网 2026-09 版 | `maps/nanjing.json` | `out/nanjing.svg` / `.png` |
| 南京风格 · 巴黎地铁（1–14 号线 + 3bis / 7bis，321 站） | 由 OpenStreetMap 的站序与换乘关系（拓扑）自动排版 | `maps/paris.json` | `out/paris.svg` / `.png` |
| 南京风格 · 里昂地铁（A/B/C/D + 缆车 F1/F2） | TCL 官方 Plan des lignes fortes 2022-09 版 | `maps/lyon.json` | `out/lyon.svg` / `.png` |
| 南京风格 · 火星「祝融市」地铁（虚构，10 条线 69 站） | 先推演城市（[docs/zhurong-city.md](docs/zhurong-city.md)）再排线网，全部横 / 竖 / 45° | `maps/mars.json` | `out/mars.svg` / `.png` |

参考资料都在 `reference/`：

- `nanjing-official-2026-09.jpg`：南京地铁官网线路图（3635×4525，需自行下载）
- `paris/ratp-plan-metro-2026-01.pdf`：RATP 官方矢量示意图；`paris/ratp_layout.json` 是从中提取的走线、站位、换乘胶囊、河道与市区轮廓
- `paris/osm_lines.json`、`lyon/osm_lines.json`：OpenStreetMap 线路关系里的站序与经纬度
- `lyon/tcl-plan-lignes-fortes-2022-09.pdf`：TCL 官方矢量图；`lyon/tcl_layout.json` 是提取结果
- `lyon/commons-carte-metro-lyon-2024.svg`：维基共享资源上的里昂地铁地理图（CC BY-SA，仅作对照）

巴黎和里昂的做法：版面（线路走向、并行线的排法、换乘胶囊的位置和朝向、河道与岛）直接取自官方矢量图，
站名与站序用 OpenStreetMap 逐线核对（官方图上每条线识别出的站数与 OSM 完全一致才算通过），
再套上南京地铁的画法。官方图没画的部分单独补：巴黎 11 号线东段（官方图画成箭头省略的 4 站）、
里昂 B 线 2023 年延伸的 2 站，都是沿原方向补画的。

## 用法

```bash
# 渲染（SVG；加 --png 用无头 Chrome 出同尺寸 PNG；加 --check 报告自动标签冲突）
node tools/render.mjs maps/nanjing.json maps/paris.json --png --check

# 像素级标签自检：逐站量站名墨迹是否压到线路 / 车站 / 徽标，是否互相重叠
node tools/check-labels.mjs maps/paris.json /tmp/chk && python3 tools/check_labels.py /tmp/chk

# 与参考图逐像素比对（差异热力图 + 参考|渲染|叠加 三联裁剪）
python3 tools/compare.py reference/nanjing-official-2026-09.jpg out/nanjing.png out/cmp 1250,1450,620,560

# 由脚本重新生成巴黎 / 里昂 / 火星的数据
python3 maps/build/paris.py && python3 maps/build/lyon.py && python3 maps/build/mars.py

# 从官方矢量 PDF 重新提取版面（先 pdftocairo -svg 转成 SVG）
python3 tools/trace/ratp_extract.py ratp.svg reference/paris/osm_lines.json reference/paris/ratp_layout.json
python3 tools/trace/tcl_extract.py tcl.svg reference/lyon/osm_lines.json reference/lyon/tcl_layout.json

# 换乘胶囊自检：每条线在换乘站的停靠点都必须落在胶囊 / 枢纽圆内
node tools/check-capsules.mjs maps/*.json

# 把参考图和成图的同一区域并排放大（x y w h 倍数）
python3 tools/cmp-crop.py reference/nanjing-official-2026-09.jpg out/nanjing.png /tmp/a.png 1560 1680 160 170 4

# 一轮评审材料：重建 → 渲染 → 全部自检 → 全图切成互相重叠的 1:1 分块（连同官方参考图的对应分块）
tools/review-kit.sh /tmp/review ratp-300dpi.png tcl-150dpi.png

# 改过 maps/ 或 src/ 之后，刷新编辑器内置示例与单文件版
node tools/build-editor-data.mjs
```

编辑器：直接双击 `editor/index.html`（或单文件版 `editor/standalone.html`，可以拷到任何地方）。

- 红圈 = 车站，黄方块 = 当前线路的折点，蓝菱形 = 标签；拖动即改数据，实时重绘
- 「参考底图」叠一张官方图当描图底板（可调透明度 / 置顶）
- 右侧可改站名、类型、标签方位、图标、线路颜色与样式；可加站、加折点、加线路；⌘Z 撤销
- 「保存 JSON / 导出 SVG / 导出 PNG」

## 结构

```
src/metromap.js        渲染器（无依赖，浏览器与 Node 通用）：JSON → SVG
editor/                可视化编辑器（index.html + 打包好的 maps.js / standalone.html）
maps/*.json            地图数据
maps/build/*.py        用「网格坐标 + 站序」生成数据的脚本（巴黎 / 里昂 / 火星）
tools/render.mjs       命令行渲染
tools/compare.py       像素比对；cmp-crop.py 并排对照；check-labels / check-capsules 自检；tiles.py、review-kit.sh 出评审分块
tools/ocr.swift        用 macOS Vision 识别参考图上的文字
tools/trace/           从官方图里提取几何的脚本：位图（南京：圆点 / 胶囊检测、线段拟合、站名匹配）与矢量 PDF（巴黎、里昂：按颜色取线路、识别站点与换乘胶囊、按 OSM 站序命名）
docs/FORMAT.md         数据格式说明
docs/zhurong-city.md   祝融市的城市设定（选址、结构、水与能源、人口、布局、线网，以及哪些是事实、哪些是推演）
```

## 框架做了什么

- **线路**：任意角度折线 + 圆角；市区线（实心）/ 市域线（五道条纹）/ 规划线；支线、环线、并行区段偏移
- **车站**：普通站圆点、终点站圆环、换乘站胶囊（朝向可自动判断）、枢纽大圆；铁路 / 长途 / 机场等图标
- **自动等距**：路径里不给坐标的站，自动在前后定位点之间均分——画一条新线只需几个锚点
- **自动标签**：8 方位 × 2 档距离，避让站名、线路、站点、徽标、图标并整体迭代；长站名可在连字符处折两行，再长才横向压缩；
  `--check` 会列出仍有冲突的站，手工用 `label.pos` 或 `label.dx/dy` 定死
- **地形**：水系多边形、河道（中心线 + 宽度）、岛、湖（波纹）、绿地、远山剪影，以及任意填充 / 描边 / 图案的多边形、矩形、椭圆
- **图廓**：标题、指北针、底对齐的侧栏图例（由线路数据自动生成）、出站换乘；线路号徽标自动避开线路、车站和别的徽标

## 复刻精度（南京图）

- 整图与官方图逐像素比对：平均每通道差 3.89（满分 255），墨迹重合度（IoU）0.812；剩余差异几乎全部来自字体
- 线宽 15.4 px、换乘胶囊 42.5×22.5 px、描边 2.4 px 都是在官方图上量出来的（最初误量成 14 px，第 3 轮评审时纠正）
- 线路几何：非换乘交叉处的压盖顺序逐个核对过；车站圆点质心与官方相差 1.5 px 以内
- 车站：264 站全部来自官方图检测结果，并按 15 条线的实际站序逐一核对数量一致
- 长江岸线、江心洲、玄武湖、紫金山、标题、图例栏各行、指北针都按官方图上量到的位置和尺寸画
- **做不到逐像素相同的部分**：官方图是 JPEG（有压缩噪声），字体是官方的商业字体（这里用系统自带的苹方 / Arial），
  图标和南京地铁徽标是照着重画的近似版本

## 制作过程里的检查

每出一版都做三件事：脚本自检（胶囊罩线、站名压线与重叠）；把全图切成互相重叠的 1:1 分块逐块看；
再把分块连同官方参考块交给五位互不通气的评审（巴黎北半、巴黎南半、里昂与南京、祝融市设定与地图、四张图的整体一致性），
采纳意见后出下一版，直到评审不再提出值得改的问题。一共做了四轮：前三轮各有几十条意见，第四轮五位评审都认为可以定稿。有意没有采纳的意见：

- 巴黎、里昂的走线照官方示意图，不强行改成全 0/45/90°
- 巴黎的线宽、站点、胶囊、徽标、字号与南京完全相同（15.4 px 线宽），画幅也收紧到 3668 px 宽，
  线宽占画幅宽 0.42%，与南京一致。代价是并行线之间只剩约 2 px 白缝；阿弗尔–科马丹一个站名四周都是线，垫了白边压在 3 号线上；
  7 号线南端终点按站距顺延了一点（官方图最后两站挨得太近，站名摆不下）
- 巴黎只标同站换乘，不画站间通道，也不给单向环加方向箭头（南京风格里没有这两种符号）
- 里昂官方图的换乘胶囊还罩着有轨电车，本图的站位以地铁线上的位置为准；河道保留官方的曲线画法

## 需要知道的事

- 中文站名：RATP、TCL 都没有发布中文站名。巴黎 321 站全部采用中文维基百科各站条目名（`reference/paris/names_zh.json` 记了出处和维基数据编号，原先自译的名字留在 `alt` 里）；里昂的地铁站几乎没有中文条目，仍是自译
- 巴黎图只画了地铁 1–14 号线（含 3bis、7bis），没有 RER、有轨电车和 15–18 号线；站名已用像素级自检（`tools/check-labels.mjs` + `tools/check_labels.py`）逐站核对，无压线、无互压
- 巴黎图的线路版面完全由拓扑排出，不依据 RATP 示意图：`tools/topology/extract.py` 从 OpenStreetMap 抽出站序、各换乘站处线路的环绕次序、连续两站同行的线对和站间交叉；`tools/topology/layout.py` 据此排版——先用混合整数规划给每条边在八个方向里选一个（保持环绕次序、拐弯最少），再用线性规划求最紧凑的位置并做局部搜索，结果缓存在 `reference/paris/topology_start.json`，重建时得到完全相同的图。每一段都是横、竖或正 45°，拐点全部落在车站上；换乘站里各方向至多一条线时汇到一点（圆），同向并排的才撑开。站名由 `tools/place-labels.mjs` 逐个做碰撞检测后摆放。河道也不照搬官方图的形状：`tools/topology/riverbase.py` 只从官方图读出“每个站在哪一岸、河依次从哪些相邻两站之间穿过”，`tools/topology/river.py` 据此在新版面上找一条最短、拐弯最少的八方向折线河（等宽，远离车站和终点线号牌，只在该穿的站间横穿），西岱站落在河中的岛上；跨河的站间在排版时多留 0.6 个站距。森林是固定大小的圆角块，摆在离原位置最近的空处。站名实在摆不下的站记在 `reference/paris/label_room.json`（站 → 轮数），排版时与它相邻的站间各多留一点；这份名单是“建图 → `place-labels.mjs --dry` 看还剩哪些 → 记下 → 重建”迭代三轮得到的，严格碰撞检测下剩 5 处站名贴线（已垫白边）。上一版手工逐个拐点重排的结果留在 `maps/build/paris_relayout.py`（不再参与建图）
- 巴黎的布洛涅森林、万塞讷森林是 RATP 示意图上没有的：按地理关系补在市界外的空处，范围是示意的，相当于南京图上的玄武湖、紫金山；和南京一样，图上标了名字的地形（河、岛、森林）不进图例，图例只留没标名字的虚线市界
- 里昂的官方底图是 2022 年版，之后的变化只补了 B 线延伸；金头公园的范围是按官方图上公园图标的位置画的示意；河带比官方图画得窄一些，给半岛上的站名留地方
- 祝融市是虚构的：设定文档里标【实】的是现实资料，标【设】的是推演，最后一节列出了没有核实的数字
- 提交历史里 `8166eaa`、`76bf9ac` 两个中间版本有个缺陷：输入净化把带撇号的车站 ID 改坏了（巴黎几十个站丢线），`c9338d1` 起已修复
- 南京图的英文站名已用放大后的文字识别逐站对照官方图，改正了 8 处拼音生成的错误
- 三份官方原图版权归各运营方所有，不随仓库分发，获取方式见 `reference/README.md`；没有它们也能渲染四张图，只是不能重新提取版面或做南京图的像素比对
