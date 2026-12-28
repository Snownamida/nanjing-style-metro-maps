"""@NAME@：手工走线。原点随便定，x 向东，y 向南，单位像素。这个文件只有设计，连线由 @CITY@_draw.py 做。

下面的初值是真实地理位置缩小来的，跑出来会报一大堆“不是横竖斜”，那就是待办清单：
逐条线、逐个枢纽想清楚从哪来到哪去，把坐标改成整齐的数（最好写成几条共用的行、列变量），直到不再报。
"""
F = 17.6                                          # 并排两线的中心距
ORDER = @ORDER@                                   # 画的次序，也是图例的次序
COLOR = @COLOR@
LEGEND = {}                                       # {线: 图例里的线名}；不写就是“N 号线”
SUBURBAN = []                                     # 画成条纹的线

# 定点：每条线的两端必须有，拐点必须有；两个定点之间的站自动等分
FIX = {
@FIX@}
PAIRS = []                                        # 并排段：[((起站, 止站), {线: (dx, dy)})]，某线在这一段离开公共轴线多少
HUBS = [@HUBS@]                                   # 三条线以上画大圆；两条线自动画胶囊
HUB_R = {}                                        # {站: 半径}，不写是 20.5；有并排线时加大到罩得住
NODE = {}                                         # {站: (dx, dy)} 换乘符号离开站点多少，用来对准交汇的重心
ANGLES = {}                                       # {站: 胶囊角度}，只在自动判断不对时写
Z = {}                                            # {线: 叠放层级}

# 站名位置。不写的由 assign-labels 自动摆；摆不好的在这里写死
L_ = lambda dy, dx=-15, **k: dict(dx=dx, dy=dy, anchor='end', **k)        # 放站的左边：dy 是文字顶边离站点多高
R_ = lambda dy, dx=15, **k: dict(dx=dx, dy=dy, anchor='start', **k)       # 右边
MID = lambda dy, dx=0, **k: dict(dx=dx, dy=dy, anchor='middle', **k)      # 居中：-46 是上方，13 是下方
PINS = {}                                         # 例：'本町': R_(-17)，'今福鹤见': MID(13)；加 sx=.8 横向压窄
WRAP = {}; EN_WRAP = {}                           # {站: 用 \n 折好行的名字}
RAIL = []; AIR = []; ICONS = {}                   # 铁路站、机场站；ICONS 写死图标位置 {站: dict(dx=, dy=)}
BADGES = {}                                       # 线号牌，见 docs/FORMAT.md；不写就两端各一块

RIVERS = []                                       # [(中心线折点, 宽, 圆角)]
WATER_NAMES = []                                  # [(名字, x, y, 是否竖排, 字号)]；字是白的，要落在水面上
PARKS = []                                        # [(名字, 多边形, 字 x, 字 y, 字号)]

MARGIN = (220, 260, 220, 420)                     # 画幅四边留白：左、上、右、下
LOGO = None                                       # 一段 SVG，约 100×100，中心在原点
NOTES = ['非官方地图 · 南京地铁风格 · 走线为手工设计，不按比例', '车站数据 © OpenStreetMap 贡献者', '制图：两杯抹茶牛奶']


def furniture(W, H):
    """标题、图例、指北针，直接用画幅坐标；先放角落，定稿前再细调。brand 四五个字以内，太长会伸出图例栏"""
    return dict(title=dict(text='@NAME@', x=W / 2, y=110, size=72, spacing=8, sub='@CITY@ System Map', subSize=34, subY=165, subSpacing=2),
                notes=[dict(x=W / 2, y=205 + 28 * i, size=17, anchor='middle', text=t) for i, t in enumerate(NOTES)],
                legend=dict(x=60, bottom=H - 50, w=900, layout='row', cols=4, brand='@SHORT@', title='线路图', titleSub='System Map', linesTitle='线路号', keyTitle='图标',
                            key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='hub', text='换乘枢纽')], **({'logo': LOGO} if LOGO else {})),
                compass=dict(x=W - 130, y=130, size=98))
