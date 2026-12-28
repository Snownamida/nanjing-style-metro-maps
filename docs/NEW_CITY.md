# 画一座新城市：从零到第一张草图

原则和评审流程在 [METHOD.md](METHOD.md)，这里只讲具体动手的步骤。用首尔 2、3、4、5、9 号线从头试过，一刻钟左右能出草图。

## 0. 先问图主

范围（哪些运营方、画到哪里、快车画不画、在建画不画）、中文站名用哪套、标题。标志等有了草图再给方案。

## 1. 登记取数参数

在 `reference/sources.json` 里加一段：

```json
"seoul": {
  "origin": [126.75, 37.70],
  "lat": 37.55,
  "find": {"bbox": [37.42, 126.75, 37.70, 127.20], "route": "subway"},
  "relations": {},
  "rivers": {"kind": "river", "names": "^한강$", "bbox": [37.42, 126.75, 37.70, 127.20]}
}
```

`origin` 是图幅西北角附近的 [经度, 纬度]，`lat` 取城市中部，`bbox` 是 [南, 西, 北, 东]。各字段的意思写在文件开头的“说明”里。

## 2. 挑线路关系

```bash
python3 tools/sources/osm.py find seoul
```

同一条线常有几十个关系：双向、快车、区间车。挑法：

- 要站站停的，不要快车；要全程的，不要区间车，通常就是站数最多、名字里没有“急行 / 급행 / express”的那条
- 两个方向任选一个
- 支线、环线外的尾巴单独起一个键（东京丸之内线支线是 `Mb`，首尔 2 号线可以写 `2`、`2s`、`2n`）
- 站数对照运营方官网的站表数一遍

把编号填进 `relations`，然后：

```bash
python3 tools/sources/osm.py fetch seoul reference/seoul
```

得到站序、轨道几何和河道。如果同一个换乘站在两条线上名字不同（例如“교대”和“교대(법원·검찰청)”），在 `sources.json` 里写 `"rename": {"교대(법원·검찰청)": "교대"}`，再取一次；反过来，两个不同的站同名，也要改成不同的键。

## 3. 起骨架，出地理草图

```bash
python3 tools/new-city.py seoul 首尔地铁线路图
python3 maps/build/seoul.py
node tools/render.mjs maps/seoul.json --png
```

生成的文件：

| 文件 | 你要做什么 |
| --- | --- |
| `maps/build/seoul_design.py` | **主要工作都在这里。** 每个变量的意思写在注释里 |
| `maps/build/seoul_names.py` | 填中文名和外文名 |
| `maps/build/seoul_draw.py` | 一般不用动；这座城市特有的画法加在这里 |
| `maps/build/seoul_check.py` | 填 `RIVER`（哪条河对哪段折线）和 `KNOWN`（查清的误报） |
| `maps/build/seoul.py` | 依次运行上面几步，不用动 |

草图是真实地理位置缩小来的，会报很多“不是横竖斜”，挤的地方还会报“站名放不下”。那就是设计的待办清单，不是环境有问题。

## 4. 设计

照 [METHOD.md](METHOD.md) 第 3 节改 `FIX` 里的坐标，改到没有警告为止。几个容易困惑的地方：

- **定点**（`FIX`）是写死坐标的站：线的两端、拐点、换乘站。两个定点之间的站自动等分。
- **并排段**（`PAIRS`）：两条线走同一条轴线时，写明某线离开轴线多少。两线中心距一般是 `F = 17.6`，各让一半。
- **站名**：不写的由 `assign-labels.mjs` 自动摆。写在 `PINS` 里的是写死的。数据里的 `pin` 是设计者的要求，`label` 是最后结果，由 `assign-labels.mjs` 照 `pin` 生成；渲染器只认 `label`。
- **环线**：站序首尾是同一站，这一站（接缝）要放在直线段上，不要落在拐角。
- **主题**：各城市共用 `maps/build/theme.json`，在 `layout.py` 里读成 `U.THEME`。要改样式就在自己的 `_draw.py` 里另写一份覆盖，不要改共用的。

查中文名和换乘：

```bash
python3 tools/sources/wiki.py names ko 条目名.txt 输出.json
python3 tools/sources/wiki.py transfers ko 종로3가역 환승
```

想看成熟的写法，读 `osaka_design.py`（注释最清楚），有特殊换乘的读 `tokyo_design.py`，线多又挤的读 `beijing_design.py`。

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
