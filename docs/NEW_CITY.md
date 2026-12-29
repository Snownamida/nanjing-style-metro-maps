# 画一座新城市：从零到第一张草图

原则和评审流程在 [METHOD.md](METHOD.md)，这里只讲具体动手的步骤。

## 0. 先问图主

范围（哪些运营方、画到哪里、快车画不画、在建画不画）、中文站名用哪套、标题。标志等有了草图再给方案。
选线先上网查清运营方和开通情况，再多问几位没参与的人的意见，见 METHOD 第 1 步。

## 1. 登记取数参数

在 `reference/sources.json` 里加一段：

```json
"seoul": {
  "format": "net",
  "origin": [126.75, 37.70],
  "lat": 37.55,
  "find": {"bbox": [37.42, 126.75, 37.70, 127.20], "route": "subway"},
  "relations": {},
  "rivers": {"kind": "river", "names": "^한강$", "bbox": [37.42, 126.75, 37.70, 127.20]}
}
```

`origin` 是图幅西北角附近的 [经度, 纬度]，`lat` 取城市中部，`bbox` 是 [南, 西, 北, 东]。`"format": "net"` 是共用引擎认的格式，新图都用它。

## 2. 挑线路关系

```bash
python3 tools/sources/osm.py find seoul
```

同一条线常有几十个关系：双向、快车、区间车。挑法：

- 要站站停的，不要快车；要全程的，不要区间车，通常就是站数最多、名字里没有“急行 / 快车 / express”的那条
- 两个方向任选一个
- 支线单独起一个键（`10b`），设计里用 `ALIAS` 归到主线
- 一条线在 OSM 上断成几段的，写成编号列表，取数时接起来
- 站数对照运营方官网的站表数一遍

把编号填进 `relations`，然后：

```bash
python3 tools/sources/osm.py fetch seoul reference/seoul
```

得到三个文件，坐标都是平面米数（x 向东、y 向南）：

| 文件 | 内容 |
| --- | --- |
| `net.json` | `lines` 站序、`pos` 位置、`en` 外文名。外文站名要另对官网，改的写进 `sources.json` 的 `en` |
| `tracks.json` | 轨道几何，核对交叉和过河用 |
| `rivers.json` | 河道 |

`sources.json` 里还可以写：`rename` 把同一站的两种写法并成一个；`split` 把两个同名的站分成两个键；`drop` 去掉没开通的站；`insert` 补上线路关系里漏掉的站；`cut` 只留两站之间的一段，用来从“支线＋主线”的整条关系里截出支线。取数时会报“同名站台相距几百米”，逐个确认是不是同一站。
OpenStreetMap 上有的站不一定开通，没有的也不一定没开：逐线对官方公告。

## 3. 起骨架，出地理草图

```bash
python3 tools/new-city.py seoul 首尔地铁线路图
python3 maps/build/run.py seoul
node tools/render.mjs maps/seoul.json --png
```

只生成一个文件 `maps/build/seoul/design.py`，每个变量的意思写在注释里。连线、摆站名、核对都由 `lib/engine.py` 和 `lib/netcheck.py` 做，不用各写一份。

草图是真实地理位置缩小来的，会报很多“不是横竖斜”。那就是设计的待办清单，不是环境有问题。

## 4. 设计

照 [METHOD.md](METHOD.md) 第 3 节改 `FIX` 里的坐标，改到没有警告为止。几个容易困惑的地方：

- **定点**（`FIX`）是写死坐标的站：线的两端、拐点、换乘站。两个定点之间的站自动等分。
- **折点**（`BENDS`）：拐点实在落不到站上时才用，名字以 `_` 开头，坐标也写在 `FIX` 里。
- **并排段**（`PAIRS`）：两条线走同一条轴线时，写明某线离开轴线多少。两线中心距是 `F = 17.6`，各让一半。
- **站名**：`SIDE` 写方位。大写 `U D L R` 是上下左右，`UR UL DR DL` 是横竖交叉的四个象限，小写 `ur dl dr ul` 是斜线两侧，后面可以跟 `dx,dy` 微调。没写的，横线上下交错，竖线放右边。
- **环线**：站序首尾是同一站，用 `START` 把接缝换到直线段上的站。
- **主题**：各图共用 `lib/theme.json`。要改样式就在设计文件里写 `THEME`，不要改共用的。

查中文名和换乘：

```bash
python3 tools/sources/wiki.py names ko 条目名.txt 输出.json
python3 tools/sources/wiki.py transfers ko 종로3가역 환승
```

想看成熟的写法：上海、广州用共用引擎，读 `shanghai/design.py`；线多又挤的读 `beijing/design.py`；有特殊换乘的读 `tokyo/design.py`。

几张图同时画时，公共文件（`lib/`、`tools/`、`src/`、`docs/`、`maps.json`、`logos.py`）由一个人统一改，其余的人只动自己的目录。

## 5. 核对、评审、定稿

```bash
tools/review-kit.sh /tmp/r1 seoul
```

第一次没有基线，自检输出会全部列出来，逐条解释或改掉。

**第一次发评审之前**，先在 `docs/MAPS.md` 加一节，标题和 `maps.json` 里的 `name` 相同：正文写收录范围、有意不画的、没核实的，每轮之后把试过更差的摆法补进 `### 试过更差的摆法`。
评审说明和站序表会自动取这两部分。评审轮数写在 `### 评审经过`，不会给评审看，免得先入为主。

定稿时：

1. 补全 `docs/MAPS.md` 这一节
2. `ACCEPT=1 tools/review-kit.sh /tmp/final seoul` 记下自检基线
3. `docs/DATA.md` 加一行；README 加预览图和成品表；`reference/README.md` 加数据文件和署名
4. `node tools/render.mjs maps/seoul.json --png --pdf`，`python3 tools/check-pdf.py seoul`
5. `node tools/build-editor-data.mjs`，生成 `out/preview/seoul.jpg`
6. 不写图名跑一遍 `tools/review-kit.sh`，确认别的城市都和基线一致
