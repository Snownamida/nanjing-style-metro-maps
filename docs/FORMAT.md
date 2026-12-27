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
  "hideInLegend": false
}
```

`path` 的每一项是三种之一：

| 写法 | 含义 |
| --- | --- |
| `"站ID"` | 线路经过该站。该站若没有坐标，会在前后两个**定位点**之间自动等距 |
| `[x, y]` 或 `[x, y, r]` | 折点（不是车站）；`r` 是这个拐角的圆角半径 |
| `{"s": "站ID", "dx": 7, "dy": 0}` | 经过该站，但本线相对站心平移 (dx, dy)——两条线并行共用车站时用 |

`badges` 省略时在两端终点外侧各放一个线路号；写 `[]` 则不放。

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

## terrain

每一项都有 `type`，形状用下面五选一：`points`（多边形，可配 `r` 圆角、`closed: false`）、`rect: [x, y, w, h]`、
`ellipse: [cx, cy, rx, ry]`、`polygons`（多个多边形合成一个带镂空的面，例如带岛的河道）、`d`（原始 SVG 路径）。

| type | 默认外观 | 备注 |
| --- | --- | --- |
| `water` | 浅蓝 | 江河湖海的面 |
| `river` | 浅蓝粗线 | `points` 是河道中心线，`width` 是河宽，`r` 是弯道半径 |
| `island` | 更浅的蓝 | |
| `lake` | 浅蓝 + 波纹 | |
| `green` | 浅绿 | 公园、森林 |
| `hill` | 渐隐的远山剪影 | 只认 `rect` |
| `area` | 自定义 | 任意区域 |

通用可选项：`fill`、`opacity`、`stroke` / `strokeWidth` / `dash`、`pattern`（waves | dots | hatch | contours）与 `patternColor`、
`label: {"text": "长江", "x": …, "y": …, "size": 38, "spacing": 24, "vertical": false, "rotate": 0, "color": "#fff"}`。

## transfers

```jsonc
{ "type": "walk", "from": "竹山路", "to": "竹山路@5", "via": [[2020, 3195]], "iconAt": [1984, 3148] }
```

## furniture

- `title`：`text`、`x`（中心）、`y`（基线）、`size`、`spacing`，副标题 `sub`、`subSize`、`subY`
- `compass`：`x`、`y`、`size`
- `legend`：`x`、`y`、`w`、`h`（省略自动）、`headH`、`logo`（一段 SVG）、`brand` / `brandSub`、`title` / `titleSub`、
  `linesTitle`、`keyTitle`、`rowH`、`key`（图例项数组，`kind` 为 stop | interchange | hub | urban | suburban | icons | icon | walk | swatch）
- `notes`：任意位置的文字 `{x, y, text, size, color, anchor}`

## 主题

`src/metromap.js` 顶部的 `NANJING` 对象就是全部可调项（线宽、圆角、站点尺寸、字号字体、配色、徽标尺寸……）。
`"theme"` 写对象时与它深度合并，例如把线画细、字放大：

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
