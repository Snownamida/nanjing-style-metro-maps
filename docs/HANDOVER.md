# 接手指南

第一次接手先读这一页。文中的“图主”是仓库所有者 Snownamida，有事在 GitHub 上提 issue 联系；其他用语见 [METHOD.md](METHOD.md) 的“用语”。
读完应该能做到：重建任何一张图、改一处、确认没改坏别的、知道哪些事要先问图主。

## 现状

2026 年 12 月 28 日，十张图全部由图主定稿：南京、北京、巴黎地铁、巴黎全图、里昂、大阪、京都、东京、中国高铁、火星。
之后做过一次横向比对，把各图的好办法互相补齐（见 [MAPS.md](MAPS.md) 开头“各图统一的画法”），里昂和火星换了标志。
没有做到一半的工作。图主没有新要求时，不要主动挪站名、改走线。

## 先跑起来

需要 macOS（字体用苹方和 Arial，截图用 Google Chrome）、Node 18 以上、Python 3。

```bash
pip3 install numpy opencv-python scipy     # 重建只要 numpy；切分块和像素自检要 opencv；trace/ 里的提取脚本要 scipy
brew install imagemagick poppler           # 出总览图、检查 PDF；没有官方原图时南京那一步不切参照块，不影响

tools/review-kit.sh /tmp/check             # 全部重建、渲染、自检、切分块，几分钟
git status --short                         # 应该什么都不列出来
```

`git status` 干净，就说明环境和作者的一致。换了系统或字体，PNG 会不同，但 `maps/*.json` 和 `out/*.svg` 仍应逐字节一致。

## 改一处

1. 找到坐标：走线、站名、河道、图例都在 `maps/build/<城市>_design.py`（巴黎全图的站名在 `paris_full_labels.py`，火星全部在 `mars.py`，南京直接改 `maps/nanjing.json`）。`maps/` 里其余的 JSON 是生成的，不要手改。
2. 重建并出图：`tools/review-kit.sh /tmp/r <图名>`。先看终端：它把自检输出和定稿时的基线比，只列出不同的行，新冒出来的都要解释。“和基线一致”只说明没有新警告，不等于图没变，下一步不能省。再看分块。
3. 看影响了谁：`node tools/diff-labels.mjs <图名>` 列出位置和站名变了的站（挪一个站，别处自动摆放的站名可能跟着换边）；走线、号牌、河道的变化用逐像素比对看：`git show HEAD:out/<图名>.png > /tmp/old.png && python3 tools/compare.py /tmp/old.png out/<图名>.png /tmp/cmp`。
4. 出 PDF 并检查：`node tools/render.mjs maps/<图名>.json --png --pdf`，`python3 tools/check-pdf.py <图名>`。
   定稿后 `ACCEPT=1 tools/review-kit.sh /tmp/r <图名>` 更新基线，和改动一起提交。
5. 刷新编辑器：`node tools/build-editor-data.mjs`。
6. 更新 README 里的预览图：`magick out/<图名>.png -resize 1600x out/preview/<图名>.jpg`。

改了渲染器 `src/metromap.js`，十张图的 SVG 都必须逐字节不变，除非就是要改全部。新样式默认关闭，用主题开关打开。

## 线网更新

新线开通时：先查运营方公告；巴黎地铁、里昂、大阪、东京用 `python3 tools/sources/osm.py check <城市>` 看站序变化；改站序（各城市改哪个文件见 [DATA.md](DATA.md) 的表）和 `_design.py`；重建，看核对脚本报什么。
各城市怎么取数见 [DATA.md](DATA.md)。已知快要变的：

- 巴黎 18 号线按 2027 年开通画成空心线，开通后改实线；15–17 号线没有画
- 里昂 T9、T10 还没运营，没有画
- 北京八角游乐园封闭，陶然桥、老观里暂缓开通，没有画；大钟寺、木樨地站内换乘暂缓，标的是出站换乘
- 中国高铁每次调图都可能有新线

## 画新城市、做一轮评审

新城市的具体步骤见 [NEW_CITY.md](NEW_CITY.md)，流程和原则见 [METHOD.md](METHOD.md)。画之前先读 [LESSONS.md](LESSONS.md) 里“反复出现的”那一节，它比原则更省时间。
评审材料由 `review-kit.sh` 直接生成：分块、总览、站序表 `facts-*.md`、说明 `brief-*.md`。

## 图主在意什么

- **设计要讲道理。** 每个拐点、每个枢纽都要说得出为什么；“官方图就是这样画的”不算理由。指出一处问题，意思是全图同类问题都要查一遍。
- **不要用一条规则套所有站。** 见 METHOD 的设计原则。
- **线要粗，标题和图例不占地方**，角落有空就放大标题。
- **标志要认真设计。** 用当地市花或城市象征作外形，参考真标志，给几个方案挑。
- **能自己判断的不要反复问。** 真正要问的是：范围、命名和公开的措辞、标志的选择、定稿、推送。
- **推送前先给图主看过。** 仓库是公开的，提交信息和文档里不加 AI 署名，不写个人信息。
- 成图上的署名是“制图：两杯抹茶牛奶”。

## 没做完、没核实的

没有影响使用的已知错误。没核实的事实逐条写在 [MAPS.md](MAPS.md)，主要是：

- 北大阪急行五站的英文名没对过官网
- 京都的线路颜色没有官方色值；八濑比叡山口到缆车八濑的换乘、鞍马线直通出町柳只有维基依据
- 高铁娄底—邵阳没对过 12306；495 对相邻城市里有 114 对不能单靠轨道数据确认，是用维基和新闻核对的
- 北京 22 号线过北运河的位置是推断的
- 巴黎全图两个去向（佩尔桑-博蒙、吕扎尔什）按常识写的；它没有核对脚本，交叉是制作时另外核对的
- 里昂、巴黎全图有一部分译名是自译

可以继续改进的代码：

- 站名方位简写（`UR`、`dl` 加偏移）只有北京在用，可以推广
- 渲染器的 `link` 连接符号已经没有图在用，可以删
- 给巴黎全图补一个核对脚本
- 自动检查还不会报“同排站名间隔太小”
- `JR` 开头的号牌宽度是特例：`textWidth` 低估了中文字体里的拉丁字母。改估算会影响所有图，要逐张核对

## 南京图是怎么来的

`tools/trace/` 里的 `detect`、`segs`、`refine`、`stations`、`build`、`assemble`、`measure`、`radius` 是当时从官方 JPG 提取用的一次性脚本，中间文件没有保留，只供参考，不能直接跑。
以后改南京图，直接改 `maps/nanjing.json` 或用编辑器。`ratp_extract.py`、`tcl_extract.py` 可以跑，用法见 README。
