# 地图数据格式

一张图就是一个 JSON 对象。坐标单位是像素，原点在左上角。

```jsonc
{
  "meta":   { "name": "…", "width": 3635, "height": 4525, "background": "#ffffff" },
  "theme":  "nanjing",            // 或者写一个对象，只覆盖想改的主题项，例如 {"lineWidth": 12, "label": {"size": 19}}
  "terrain":   [ … ],             // 地形，按数组顺序从下往上画
  "lines":     [ … ],             // 线路
  "stations":  { "<id>": { … } }, // 车站
  "transfers": [ … ],             // 出站换乘
  "furniture": { "title": {…}, "legend": {…}, "compass": {…}, "notes": [ … ] }
}
```

绘制顺序固定：地形 → 线路 → 出站换乘 → 车站 → 线路号徽标 → 图标与站名 → 图廓。

## lines

```jsonc
{
  "id": "S1", "name": "S1",        // name 是徽标 / 图例里显示的编号
  "color": "#45bcb6",
  "style": "suburban",             // urban（默认，实心）| suburban（五道条纹）| planned（空心）
  "pale": "#b4dcdb",               // 市域线的浅色条，省略时由 color 自动调淡
  "textColor": "#231815",          // 徽标文字色，省略时按底色明暗自动选黑 / 白
  "width": 14, "radius": 30,       // 线宽、默认圆角半径（省略用主题值）
  "z": 3,                          // 叠放层级，大的在上；省略时按数组顺序
  "path": [ … ],                   // 见下
  "branches": [ [ … ], { "path": [ … ], "badges": [ {"at": "end"} ] } ],   // 支线 / 环线回接
  "badges": [ {"at": "start"}, {"at": "end", "dx": 0, "dy": 0}, {"x": 1212, "y": 3830, "text": "宁马线"} ],
  "alias": "宁马线",               // 图例里第二行别名
  "legend": "号线",                // 图例里编号后面的文字
  "legendBreak": true,             // 横排图例里从这条线起另起一行
  "legendOwn": true,               // 横排图例里不与“号线”对齐，文字紧跟自己的号牌（“昌平 线”）
  "hideInLegend": false
}
```

`path` 的每一项是三种之一：

| 写法 | 含义 |
| --- | --- |
| `"站ID"` | 线路经过该站。该站若没有坐标，会在前后两个**定位点**之间自动等距 |
| `[x, y]` 或 `[x, y, r]` | 折点（不是车站）；`r` 是这个拐角的圆角半径 |
| `{"s": "站ID", "dx": 7, "dy": 0}` | 经过该站，但本线相对站心平移 (dx, dy)——两条线并行共用车站时用 |

`badges` 省略时在两端终点外侧各放一个线路号；写 `[]` 则不放。每个徽标的写法：

- `{"at": "start"}` / `{"at": "end"}`：贴在线路端点。默认沿线路延长方向；那里压到别的线、车站或徽标时，
  渲染器依次改试两侧、紧贴末段线路的两侧和四个斜向，取最干净的位置
- 再加 `dx` / `dy`：在默认位置上手工微调（此时不再自动避让）
- `{"x": …, "y": …}`：写死左上角；加 `"center": true` 表示给的是中心点，加 `"halo": true` 画一圈白边——
  环线没有端点，线号就这样压在线上
- `text`（默认是线路的 `name`）、`h`（高度）、`color`、`textColor`

形如 `3bis`、`7bis` 的名字，数字全高、后缀小字。线路还可以写 `z`（压盖顺序，大的在上）、`legendDy`（图例里这一行的上下微调）。

## stations

```jsonc
"鼓楼": {
  "name": "鼓楼",                  // 主名；省略时用 ID
  "en": "GULOU",                   // 副名（小字），可用 \n 分行
  "note": "| NANJING SOUTH RAILWAY STATION |",   // 更小的第三行
  "x": 1563, "y": 1853,            // 省略则自动等距
  "kind": "interchange",           // stop | terminal | interchange | hub | none；省略时自动判断（多线=换乘，线路端点=终点）
  "w": 38, "h": 16, "angle": 0,    // 换乘胶囊的内尺寸与旋转角；angle 省略时按经过线路的走向自动定
  "r": 15.5,                       // 枢纽圆的半径
  "icons": ["rail", "coach"],      // rail | coach | airport | port | tram | rocket | dome
  "iconAt": {"dx": -40, "dy": 24}, // 图标位置（相对站心的左上角）；省略时贴在站名靠站一侧
  "label": { … }                   // 见下；整个省略 = 自动摆放
}
```

`label` 三种写法：

- 省略：自动摆放（会避让其他站名、线路、站点、徽标）
- `{"pos": "NE"}`：指定方位（N S E W NE NW SE SW），位置由主题间距决定
- `{"prefer": "NE"}`：首选方位——优先放这里，压到东西时仍会自动换别处（照搬参考图的标签方位时用）
- `{"dx": 16, "dy": -12, "anchor": "start"}`：写死。(dx, dy) 是文字块**顶边**上的锚点相对站心的偏移，
  `anchor` 为 start / middle / end（左对齐 / 居中 / 右对齐）

另外可加：`sx`（主名横向压缩比，如 0.7）、`subSx`（副名压缩比）、`size` / `subSize`（字号）、`color`、`hidden: true`。

长站名的处理由主题控制：`theme.label.wrap = {"from": 7.4}` 表示主名超过 7.4 个全角字宽时在连字符 / 间隔号处折成两行
（副名跟着折）；`theme.label.condense = {"from": 9.6, "min": 0.82}` 表示再长就横向压扁，最多压到 82%。主名里也可以直接写 `\n`。
`theme.icon.before = true` 时图标总是排在站名前面（左侧）。

## terrain

每一项都有 `type`，形状用下面五选一：`points`（多边形，可配 `r` 圆角、`closed: false`）、`rect: [x, y, w, h]`、
`ellipse: [cx, cy, rx, ry]`、`polygons`（多个多边形合成一个带镂空的面，例如带岛的河道）、`d`（原始 SVG 路径）。

| type | 默认外观 | 备注 |
| --- | --- | --- |
| `water` | 浅蓝 | 江河湖海的面 |
| `river` | 浅蓝粗线 | `points` 是河道中心线，`width` 是河宽，`r` 是弯道半径；加 `dash` 可画成虚线（如推测的界线） |
| `island` | 更浅的蓝 | |
| `lake` | 浅蓝 + 波纹 | |
| `green` | 浅绿 | 公园、森林 |
| `hill` | 渐隐的远山剪影（一大一小两个圆丘） | 只认 `rect`；`humps: 1` 只画一个圆丘；`fill` 换颜色 |
| `area` | 自定义 | 任意区域 |

通用可选项：`fill`、`opacity`、`stroke` / `strokeWidth` / `dash`、`pattern`（waves | dots | hatch | contours）与 `patternColor`、`patternOpacity`、
`label: {"text": "长江", "x": …, "y": …, "size": 38, "spacing": 24, "vertical": false, "rotate": 0, "color": "#fff"}`。
有纹理的面会在地名处自动留空（`"knockout": false` 关闭）。

## transfers

```jsonc
{ "type": "walk", "from": "竹山路", "to": "竹山路@5", "via": [[2020, 3195]], "iconAt": [1984, 3148],
  "colors": ["#30a7dc", "#a9d7c0", "#eef0a8"], "width": 5.5 }   // colors / width 可省，默认是主题里的黄绿渐变；应当写成所连两条线的颜色
```

写了 `"joint": true` 的一条画成连体换乘符号（白心短杆，和两头的换乘符号融为一体），用于站名不同但互相换乘的两站：`a` / `b` 是两头的坐标（不写就用站点本身），`via` 是中间折点，建议只走横、竖、45°，不要压在不停站的线上。单线站做一头时给车站加 `"ring": true`，画成小圆圈。

几个站合成一个换乘点时，主站画符号，其余写 `"kind": "none"`；车站的 `tags`（线路 id 数组）在站名旁画小线号牌，`"tagTop": true` 把号牌放到站名上方。

全部 `transfers` 都写了 `"under": true` 时，步行线垫在线路下面（默认压在上面）。

写 `"dots": true` 画成一排深蓝圆点（要出站走一段的换乘，除南京外都用它）：`via` 是折点，两端自动离站留空，压到别的线路自动断开；`"over": true` 改为从别的线路上跨过去，点加白边；`dotR` / `dotGap` 是半径和间距（默认 2.9 / 11.5），`iconAt` 放一个灰色小人（可省）。两站太近时会一个点也画不出来，出图后要看一眼。

步行线和圆点也可以写 `a` / `b` 指定两头坐标，`iconScale` 改小人大小；`under: true` 的步行线和连体通道可以混用，前者垫在线路下面。

`joint` 可带 `width`（外宽，默认 11；旁边有紧贴的并行线时用 9）。收头要以 45° 或正对圆心进符号，贴着边拐进去会露缺口。

写 `"link": true` 是旧的站内通道画法（细管压在符号下面，接口处有一道边线），现有的图都改用 `joint` 了；写 `"walk": true` 是旧的细点线，也已改用 `dots`；两种都用 `via` 定折点。

## arrows / oneway / mapIcons

- `arrows`：线路画到图边截断时的箭头，`{x, y, dx, dy, w, color}`，`dx`、`dy` 是朝外的单位方向，`w` 是线宽；`hw` 可另定箭头半宽（两条线并排断开时用）
- `oneway`：单向区间里画在线身上的白色箭头，`{x, y, dx, dy}`
- `mapIcons`：不属于任何车站的图标，`{kind, x, y}`

## furniture

- `title`：`text`、`x`（中心）、`y`（基线）、`size`、`spacing`，副标题 `sub`、`subSize`、`subY`、`subX`、`subSpacing`
- `compass`：`x`、`y`（圆环中心）、`size`（圆环直径，官方图是 102）；或写 `{"onLegend": 46}` 让它居中立在图例栏上方 46px 处
- `legend`：图例栏，见下表
- `notes`：任意位置的文字 `{x, y, text, size, color, anchor}`

### legend

位置与外框（各种排法通用）

| 字段 | 作用 |
| --- | --- |
| `x`、`y` 或 `bottom` | 左边、顶边；写 `bottom` 就按底边对齐（官方图是底对齐的） |
| `w`、`h`、`headH`、`rowH` | 宽、高（省略自动）、栏头高、行高 |
| `scale` | 整栏缩放 |
| `logo` | 一段 SVG。`clip-path`、`mask`、`url()` 会被去掉（`render.mjs` 会提醒），形状要直接画出来 |
| `brand` / `brandSub`、`title` / `titleSub`、`titleDy` | 运营方名、栏标题和它们的外文，标题上下微调 |
| `linesTitle`、`keyTitle` | “线路”“图例”两个小标题 |
| `suffixX` | “号线”二字的统一起点 |
| `key` | 图例项数组，见下 |

`layout` 省略是官方图那种竖栏；另有两种：

- `"row"`：横排，线路号一行一行排，左边标识、下面图例符号，适合塞进角落
- `"groups"`：线路多而杂时按类别分行，`groups: [{"text": "地铁", "ids": [...]}]`。`wide: true` 每条线都占三格，好写线名；`rowKey: true` 下面的符号改用横排那一套（京都）

| 横排字段 | 作用 |
| --- | --- |
| `cols` | 每行几条线（`groups` 也用） |
| `blocks` | 按运营方分块（东京），代替 `logo`、`brand`：每块 `{x, row, left, cols, colW, ids, logo, brand, brandSub, head, rule}`；`x` 是离栏左边的距离，`left` 是标志占的宽，`row` 是从第几行排起（可以是小数），`head` 是没有标志时写在线路上方的公司名，`rule: true` 在块左边画一道竖线 |
| `col1` | 第一列额外加宽，给长线名腾地方 |
| `badgeLeft: true` | 线路号靠左对齐，不在列里居中 |
| `tightBadges: true` | 每行按自己的号牌宽度排，不迁就同列最宽的 |
| `keyCols`、`keyTextDx` | 图例符号每行几个、符号文字左右微调 |
| `sampleW` | 市区线 / 市域线样例的长度，默认 72 |
| `hubColor`、`hubLines` | “换乘枢纽”样例的横线颜色；或画成三条线 `[横, 竖, 斜]` |
| `crossColor` | “换乘站”“换乘枢纽”样例的竖线颜色 |
| `keyStripes: true` | 换乘、枢纽、步行线样例里第一条线以外的都画成条纹线 |

线路上还可以写 `legendText`（只写线名、不画线路号）、`legendNote`（`groups` 里号牌后的说明）、`legendBreak`、`legendOwn`、`hideInLegend`。

`key` 每项是 `{"kind": …, "text": …}`。**同名的 `kind` 在不同排法里画法可能不同**，加新样例前先查这张表，不要重名：

| `kind` | 画的是 | 竖栏 | `row` | `groups` |
| --- | --- | :---: | :---: | :---: |
| `stop`、`interchange`、`hub` | 车站、换乘站、枢纽 | ✓ | ✓ | ✓ |
| `icons` | 一组图标，`icons: ["rail", …]`；`row` 里可加 `"center": true` 居中。除 `rail`、`airport` 等外还有 `walk`（出站换乘的小人）；主题写 `walk.bare: true` 时小人不带深蓝方块（北京） | ✓ | ✓ | ✓ |
| `urban`、`suburban` | 市区线、市域线 | ✓ | ✓ | |
| `walk` | 步行换乘线；写 `dots: true` 画圆点，`row` 里也可带 `color`，或用 `colors` 写渐变 | ✓ | ✓ | |
| `terminal` | 终点站；`"left": true` 让圆圈在左 | | ✓ | |
| `joint` | 连体换乘符号：东京的异名换乘、巴黎全图的站内通道 | | ✓ | ✓ |
| `tag` | 站名加小线号牌（东京） | | ✓ | |
| `link` | `row`：两条线上的站用渐变步行线相连（已无图使用）；`groups`：旧的站内通道 | | ✓ | ✓ |
| `cut`、`oneway` | 断头箭头、单向箭头；`row` 里可带 `color` | | ✓ | ✓ |
| `walkline` | 步行点线，写 `dots: true` 画圆点（巴黎全图） | | | ✓ |
| `icon` | 单个图标，`icon: "rail"` | ✓ | | |
| `swatch` | 色块，可带 `pattern` / `patternColor` / `stroke` | ✓ | | |
| `dash` | 一段虚线 | ✓ | | |

`row` 里任何一项都可带 `textDx`，单独左右微调文字。

## 主题

`src/metromap.js` 顶部的 `NANJING` 对象就是全部可调项（线宽、圆角、站点尺寸、字号字体、配色、徽标尺寸……）。
`"theme"` 写对象时与它深度合并，例如把线画细、字放大。
`stop.subRing: 2` 给条纹线上的站点加一圈线色细边（公共主题 `theme.json` 里已开，南京不用这个主题）；`stop.outlined: true` 让细线（宽度小于 14）和条纹线上的站点带线色圈，图上有细线时用；`joinBranches: true` 让条纹线的主线和支线在分岔处条纹连通（渲染器里都默认关）：

```json
"theme": { "lineWidth": 10, "label": { "size": 24, "condense": { "from": 7, "min": 0.8 } } }
```

## 在代码里用

```js
const MetroMap = require('./src/metromap.js');       // 浏览器里是全局 MetroMap
const svg = MetroMap.render(map);                     // → SVG 字符串
const { svg, model } = MetroMap.render(map, { withModel: true });
model.warnings;                                       // 自动标签里仍有冲突的站
```
