# 南京风地铁图（nanjing-style-metro-maps）

一套**数据驱动的地铁线路图生成框架 + 可视化编辑器**，默认主题按南京地铁官方《运营线路图》逐项量取。
线路、站名、位置、地形（山川河流、湖泊、森林、陨石坑……）全部写在一份 JSON 里，改数据就出新图。

| 南京（官方图复刻） | 巴黎 |
| :---: | :---: |
| [![南京地铁运营线路图](out/preview/nanjing.jpg)](out/nanjing.png) | [![巴黎地铁运营线路图](out/preview/paris.jpg)](out/paris.png) |
| **里昂** | **大阪** |
| [![里昂轨道交通线路图](out/preview/lyon.jpg)](out/lyon.png) | [![大阪地铁线路图](out/preview/osaka.jpg)](out/osaka.png) |
| **中国高铁** | **火星「祝融市」（虚构）** |
| [![中国高速铁路线路图](out/preview/hsr.jpg)](out/hsr.png) | [![祝融市地铁运营线路图](out/preview/mars.jpg)](out/mars.png) |

点图看原尺寸 PNG；矢量版在 `out/*.svg`。

## 成品

| 地图 | 版面来源 | 数据 | 成图 |
| --- | --- | --- | --- |
| 南京地铁运营线路图 | 复刻南京地铁官网 2026-09 版 | `maps/nanjing.json` | `out/nanjing.svg` / `.png` / `.pdf` |
| 南京风格 · 巴黎地铁（1–14 号线 + 3bis / 7bis，321 站） | 手工设计走线，站序依据 OpenStreetMap | `maps/paris.json` | `out/paris.svg` / `.png` / `.pdf` |
| 南京风格 · 里昂轨道交通（地铁 A–D、缆车 F1/F2、电车 T1–T7、机场快线，147 站） | 手工设计走线，站序依据 OpenStreetMap | `maps/lyon.json` | `out/lyon.svg` / `.png` / `.pdf` |
| 南京风格 · 大阪地铁（Osaka Metro 9 条线，加直通的北大阪急行、近铁京阪奈线，121 站） | 手工设计走线，站序依据 OpenStreetMap | `maps/osaka.json` | `out/osaka.svg` / `.png` / `.pdf` |
| 南京风格 · 中国高速铁路（“八纵八横”16 条通道加区域连接线、城际，388 个站点，截至 2026-12-28 调图） | 手工设计走线，线网由新华社报道、中文维基百科线路列表和 OpenStreetMap 拼合核对 | `maps/hsr.json` | `out/hsr.svg` / `.png` / `.pdf` |
| 南京风格 · 火星「祝融市」地铁（虚构，10 条线 69 站） | 先推演城市（[docs/zhurong-city.md](docs/zhurong-city.md)）再手工设计走线，全部横 / 竖 / 45° | `maps/mars.json` | `out/mars.svg` / `.png` / `.pdf` |

参考资料都在 `reference/`：

- `nanjing-official-2026-09.jpg`：南京地铁官网线路图（3635×4525，需自行下载）
- `paris/ratp-plan-metro-2026-01.pdf`：RATP 官方矢量示意图；`paris/ratp_layout.json` 是从中提取的走线、站位、换乘胶囊、河道与市区轮廓
- `paris/osm_lines.json`、`lyon/osm_lines.json`：OpenStreetMap 线路关系里的站序与经纬度
- `lyon/osm_stops_xy.json`：里昂 14 条线的站序和平面位置（米），`lyon/osm_rivers.json`：河道，都来自 OpenStreetMap，用来核对站序、交叉和过河
- `osaka/osm_stops_xy.json`、`osaka/osm_rivers.json`：大阪 11 段线路的站序、平面位置（米）和河道，同样来自 OpenStreetMap
- `hsr/osm_lines.json`、`hsr/osm_cities.json`：高铁各线的站序和各城市代表站的经纬度，来自 OpenStreetMap，用来核对相邻关系
- `lyon/tcl-plan-lignes-fortes-2022-09.pdf`：TCL 官方矢量图；`lyon/tcl_layout.json` 是提取结果（旧版里昂图用，现在的图不用）
- `lyon/commons-carte-metro-lyon-2024.svg`：维基共享资源上的里昂地铁地理图（CC BY-SA，仅作对照）

巴黎、里昂、大阪的版面都是手工重新设计的（做法见下文“手工设计”一条），不描官方示意图；巴黎的官方矢量图只提供颜色和图廓。
三张图的站序都来自 OpenStreetMap，再套上南京地铁的画法。里昂的电车和机场快线、大阪的两条直通线用南京 S 号线那种条纹画。

## 用法

```bash
# 渲染（SVG；加 --png 用无头 Chrome 出同尺寸 PNG；加 --check 报告自动标签冲突）
node tools/render.mjs maps/nanjing.json maps/paris.json --png --check

# 像素级标签自检：逐站量站名墨迹是否压到线路 / 车站 / 徽标，是否互相重叠
node tools/check-labels.mjs maps/paris.json /tmp/chk && python3 tools/check_labels.py /tmp/chk

# 与参考图逐像素比对（差异热力图 + 参考|渲染|叠加 三联裁剪）
python3 tools/compare.py reference/nanjing-official-2026-09.jpg out/nanjing.png out/cmp 1250,1450,620,560

# 由脚本重新生成巴黎 / 里昂 / 大阪 / 高铁 / 火星的数据
python3 maps/build/paris.py && python3 maps/build/lyon.py && python3 maps/build/osaka.py && python3 maps/build/hsr.py && python3 maps/build/mars.py

# 从官方矢量 PDF 重新提取版面（先 pdftocairo -svg 转成 SVG）
python3 tools/trace/ratp_extract.py ratp.svg reference/paris/osm_lines.json reference/paris/ratp_layout.json
python3 tools/trace/tcl_extract.py tcl.svg reference/lyon/osm_lines.json reference/lyon/tcl_layout.json

# 换乘胶囊自检：每条线在换乘站的停靠点都必须落在胶囊 / 枢纽圆内
node tools/check-capsules.mjs maps/*.json

# 把参考图和成图的同一区域并排放大（x y w h 倍数）
python3 tools/cmp-crop.py reference/nanjing-official-2026-09.jpg out/nanjing.png /tmp/a.png 1560 1680 160 170 4

# 一轮评审材料：重建 → 渲染 → 全部自检 → 全图切成互相重叠的 1:1 分块（连同官方参考图的对应分块）
tools/review-kit.sh /tmp/review ratp-300dpi.png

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
maps/build/*.py        用「网格坐标 + 站序」生成数据的脚本（巴黎 / 里昂 / 大阪 / 高铁 / 火星）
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
采纳意见后出下一版，直到评审不再提出值得改的问题。一共做了四轮：前三轮各有几十条意见，第四轮五位评审都认为可以定稿。
巴黎改成手工走线之后另起了一遍审图，审法也改了：每位评审都看完整张图的全部分块，不再分区，每轮换新人；一共二十轮。最后一轮五位都没有提出必须改的问题；其余意见改完后由其中三位复核，没有剩下必须改或应该改的。有意没有采纳的意见：

- 巴黎、里昂都是手工重排，每一段都是横、竖或正 45°
- 里昂另审了十六轮，审法和巴黎相同；最后一轮五位都认为可以定稿。之后只按图主的意思删掉了 T5 在白谷仓的那块线号牌
- 大阪按同样的审法审了八轮；最后三轮十五位评审都没有提出必须改的问题，之后只把学研两站的英文名改成近铁官网的写法
- 高铁图审了八轮，前几轮还派人上网核对线网事实；第八轮五位和之后两位终审都没有提出必须改的问题，终审后只挪了几个站名、站点，改了一句说明
- 火星按同样的审法审了六轮；第六轮五位都没有提出必须改的问题，之后只挪了 S4 号牌和四个站名
- 火星的主城落在 160 px 的等距格子上，环线是正方形，4、5 号线的斜线接上 6 号线的两端；图上写了名字的地形不进图例
- 巴黎的线宽、站点、胶囊、徽标、字号与南京完全相同（15.4 px 线宽），画幅 3434×3054 px，
  线宽占画幅宽 0.45%（南京 0.42%）。标题、图例、指北针都放在四角的空处，不另占顶条和右列；并行线之间留约 2 px 白缝
- 巴黎只标同站换乘，不画站间通道，也不给单向环加方向箭头（南京风格里没有这两种符号）；3bis、7bis 很短，线号牌只放一端
- 里昂的 C、T5、T7、F1、F2 只在外端放线号牌；机场快线不停的站，换乘胶囊不碰它的线

## 需要知道的事

- 中文站名：RATP、TCL 都没有发布中文站名。巴黎 321 站全部采用中文维基百科各站条目名（`reference/paris/names_zh.json` 记了出处和维基数据编号，原先自译的名字留在 `alt` 里）；里昂没有成套的中文站名：先用中文维基百科里查得到的车站、市镇、人物译名，查不到的自译（见 `maps/build/lyon_names.py`）
- 巴黎图只画了地铁 1–14 号线（含 3bis、7bis），没有 RER、有轨电车和 15–18 号线；站名已用像素级自检（`tools/check-labels.mjs` + `tools/check_labels.py`）逐站核对，无压线、无互压
- 巴黎图的走线是手工设计的，不描 RATP 示意图，也不靠算法出图：每个换乘站、拐点站的位置，并排段里谁在哪一侧，河道、森林和难摆的站名，都逐个写在 `maps/build/paris_design.py`；`maps/build/paris_draw.py` 只照着连线，并核对站间交叉、河从哪两站之间穿过是否与真实线网一致（现有 3 处真实交叉收进了相邻的换乘站里）。做法：骨干线尽量一条直线走到底；八个方向每个方向至多一条线时汇到一点；枢纽两侧线数不同就重新排位，单独一条走正中；旁边有并排线时，单独出去的线落在左右两条邻线的正中，不死对圆心；拐点落在站上；市中心密、郊区疏，两条横轴之间压到站名还放得下为止。站序来自 OpenStreetMap（`tools/topology/extract.py`）。其余站名由 `tools/assign-labels.mjs` 摆放，`tools/audit-label-owner.mjs` 检查站名会不会被认成别的站。`tools/topology/layout.py`、`river.py` 是之前的自动排版实验，只作参考，不参与建图；`maps/build/paris_relayout.py` 是更早的版本
- 巴黎的布洛涅森林、万塞讷森林是 RATP 示意图上没有的：按地理关系补在市界外的空处，范围是示意的，相当于南京图上的玄武湖、紫金山；和南京一样，图上标了名字的地形（河、岛、森林）不进图例
- 里昂图的走线、站名位置逐个写在 `maps/build/lyon_design.py`，`lyon_draw.py` 照着连线，`lyon_check.py` 核对交叉和过河；线网按 2026 年 12 月 28 日的 OpenStreetMap，当时还没运营的 T9、T10 没有画；金头公园的范围是示意
- 大阪图的走线、站名位置逐个写在 `maps/build/osaka_design.py`，`osaka_draw.py` 照着连线，`osaka_check.py` 核对交叉和过河；线网按 2026 年 12 月 28 日的 OpenStreetMap。只画 Osaka Metro 和两条直通线，JR、阪急、阪神都没画。四桥与心斋桥站内相通，画成同一个大圆；梅田、东梅田、西梅田要出站换乘，用金黄色步行线连（南京的黄绿色会和长堀鹤见绿地线混）；谷町线与御堂筋线的交叉收在天王寺里
- 大阪的中文站名取自中文维基百科，转成简体；英文站名对过 Osaka Metro 官网。近铁各站对过近铁官网；北大阪急行五站的官网打不开，只对过英文维基百科和 OpenStreetMap
- `osaka_check.py` 会报一处“木津川 阿波座–玉川”：木津川正好从中之岛西端分出，数据的起点落在两站连线上，不是画错
- 高铁图没有官方公开的最新网图可照，线网是拼合核对出来的，**是非官方示意图**。收录规则：2026 年 12 月 28 日调图时已开行动车组、设计或运营时速 200 公里及以上的线路，少数线路含时速 160 公里的路段（兰渝、成雅等）；在建和规划线不画。实线是国家《中长期铁路网规划》“八纵八横”通道里已开通的部分，灰色条纹是区域连接线和城际。通道在图上断开的地方，是中间那段还没开通
- 高铁图按城市画：同城各站合并为一点；两条线各停各的站、相距较远的单独标（宿州西、许昌北、孝感北、邵阳北、抚州东、苏州南、东莞南、资阳西、霸州北、白洋淀）。县级站只标分岔站、终点站和少数中间站；同一对城市间的平行线合画一条
- 高铁图的线网、走线、站名位置逐个写在 `maps/build/hsr_design.py`，`hsr_draw.py` 照着连线，`hsr_check.py` 查斜率、站距和站外交叉（真实的只有三处：合肥—泗县 × 蚌埠—滁州、金坛—江阴 × 常州—无锡、霸州—白洋淀 × 霸州北—雄安；张家港旁报的一处是两线并入同一段）。长江只画重庆以下，南北岸和过江的位置按真实的铁路桥摆
- 高铁图的 495 对相邻城市用 OpenStreetMap 的线路几何逐对核过：381 对沿轨道直达且中间没有漏站；其余的是 OSM 数据里缺那条线或缺站，改用维基线路列表和新闻核对。娄底—邵阳的动车组只查到第三方时刻表，没有对过 12306
- 高铁图图例里的标志是自己画的，不是国铁路徽：里面借了路徽的结构（顶上的凸起、开口圆环、钢轨截面），外形取法南京地铁标志的五瓣梅花，五处各对一瓣。国铁路徽是注册商标，这张图只是个人作品，与国铁集团无关
- 祝融市是虚构的：设定文档里标【实】的是现实资料，标【设】的是推演，最后一节列出了没有核实的数字
- 提交历史里 `8166eaa`、`76bf9ac` 两个中间版本有个缺陷：输入净化把带撇号的车站 ID 改坏了（巴黎几十个站丢线），`c9338d1` 起已修复
- 南京图的英文站名已用放大后的文字识别逐站对照官方图，改正了 8 处拼音生成的错误
- 三份官方原图版权归各运营方所有，不随仓库分发，获取方式见 `reference/README.md`；没有它们也能渲染六张图，只是不能重新提取版面或做南京图的像素比对
