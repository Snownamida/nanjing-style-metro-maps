"""@NAME@：手工走线。原点随便定，x 向东，y 向南，单位像素。这个文件只有设计，连线由 lib/engine.py 做，核对由 lib/netcheck.py 做。

下面的初值是真实地理位置缩小来的，跑出来会报一大堆“不是横竖斜”，那就是待办清单：
逐条线、逐个枢纽想清楚从哪来到哪去，把坐标改成整齐的数（最好写成几条共用的行、列变量），直到不再报。
没写的项都有默认值，全部可用的项列在 lib/engine.py 的 DEFAULTS。
"""
from lib import engine as E
TITLE = '@NAME@'
F = 17.6; H = 8.8                                 # 并排两线的中心距和它的一半
ORDER = @ORDER@                                   # 画的次序，也是图例的次序
COLOR = @COLOR@
ALIAS = {}                                        # {'10b': '10'}：支线用主线的颜色和号牌，不单独进图例，也不让分岔站变成换乘站
SECTION = {}                                      # {'12e': ('12', '甲站', '乙站')}：只画数据里 12 号线的这一段（中段没开通、分成两截运营时用），配合 ALIAS
NAME = {}                                         # {线: 号牌上的字}，不写就是线的键
LEGEND = {}                                       # {线: 图例里号牌后面的字}；不写是“号线”
STYLE = {}                                        # {线: 'suburban'} 画条纹
DARK = ()                                         # 浅底色、号牌要用深字的线
START = {}                                        # {环线: 从哪站起笔}：接缝放在直线段上的站，不要落在拐角

# 定点：每条线的两端必须有，拐点必须有；两个定点之间的站自动等分
FIX = {
@FIX@}
BENDS = {}                                        # 不落在站上的折点：{'_名字': (线, 相邻的甲站, 乙站)}，并排的几条线共用就写 (('3', '4'), 甲, 乙)；坐标也写在 FIX 里，名字以 _ 开头
PAIRS = []                                        # 并排段：[((起站, 止站), {线: (dx, dy)})]，某线在这一段离开公共轴线多少
SPLIT = {}                                        # {(线, 站): ((进站 dx, dy), (出站 dx, dy))}：在换乘符号里换轨
HUBS = (); NOHUB = ()                             # 三条线以上自动画大圆；多加的、不要的写在这里
HUB_R = {}; NODE = {}; ANGLES = {}; W = {}        # 大圆半径；符号离开站点多少；胶囊角度；胶囊长度
MERGE = {}                                        # {主站: [副站]}：站名不同、挤在一起的几个站合成一个换乘点
JOINTS = []; WALKS = []                           # [(甲, 乙, [折点])]：站内相通的白色通道；要出站走的圆点
R = {}; Z = {}                                    # {站: 圆角半径}；{线: 叠放层级}
CUT = []                                          # [(线, 端点站, (dx, dy))]：画到图边为止、线路还往外走，画箭头

# 站名。不写的横线上下交错、竖线放右边。大写 U D L R 上下左右，UR UL DR DL 横竖交叉的四个象限；小写 ur dl dr ul 斜线两侧；后面可跟 dx,dy
SIDE = {}
def side(code, names): SIDE.update({n: code for n in names.split()})
PINS = {}                                         # 方位简写不够用时写死：{站: dict(dx=, dy=, anchor='start|middle|end')}
WRAP = {}; EN_WRAP = {}; EN = {}; SX = {}         # 折行的站名；折行的外文名；改外文名；横向压窄
RAIL = (); AIR = (); ICONS = {}; OUT = {}         # 火车站；机场；写死图标位置 {站: (dx, dy)}；出站换乘小人 {站: (dx, dy)}
MARKS = []                                        # [('walk', 站, dx, dy)]：单独摆的图标，(dx, dy) 是图标左上角；站本身已有火车图标、又要标出站换乘时用
BADGES = {}                                       # {线: [('站', dx, dy), (x, y)]}：站心旁边；压在线上

WATER = []                                        # 湖海 [(多边形, 圆角)]
RIVERS = []                                       # [(河名, 宽, 圆角, [中心线折点])]，河名和 rivers.json 里相同才会核对过河
ISLANDS = []; LAKES = []                          # [(多边形, 圆角)]；LAKES 带波纹
PARKS = []                                        # [(名字, 多边形, 圆角, 字 x, 字 y, 字号)]
WATER_NAMES = []                                  # [(名字, x, y, 字号[, 竖排])]
MARGIN = (220, 260, 220, 420)                     # 画幅四边留白：左、上、右、下
NOTES = ('非官方地图 · 南京地铁风格 · 线路走向为手工设计，不按比例', '车站位置 © OpenStreetMap 贡献者', '制图：两杯抹茶牛奶')
KNOWN = {}                                        # 核对时查清楚的误报：{输出里的一段文字: 原因}


def furniture(XY, W, H):
    """标题、图例、指北针。XY 把设计坐标换成画幅坐标"""
    sc = .8; w = 1545; f = E.title(TITLE, '@CITY@ System Map', 60, 130, 90, NOTES)
    f['legend'] = E.legend('', '@SHORT@', '@CITY@', W - 55 - w * sc, H - 45, w, 6, [dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='hub', text='换乘枢纽')], sc)
    f['compass'] = dict(x=W - 130, y=130, size=98); return f
