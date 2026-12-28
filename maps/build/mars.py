#!/usr/bin/env python3
"""南京地铁风格的火星城市地铁图 —— 乌托邦平原南部「祝融市」（虚构，设定见 docs/zhurong-city.md）。
城市以天问一号着陆平台为原点：南北轴（天问大道）与东西轴（乌托邦大道）在市民广场相交，方形环线串起四角片区和四座闸口。
所有线段只有横、竖、45° 三种走向（脚本自检）。主城 1 格 ≈ 0.5 公里；市域线不按比例。
运行: python3 maps/build/mars.py  →  maps/mars.json
"""
import os
from common import Builder

U = 84
B = Builder(U, 260, 700)
N = {
 # 1 号线（东西轴 · 乌托邦大道）
 'XJ': ('西郊', 'West End'), 'CN': ('储能中心', 'Energy Storage'), 'SJ': ('烧结路', 'Sinter Road'), 'XH': ('西闸口', 'West Lock'),
 'LD': ('劳动公园', 'Labour Park'), 'SM': ('市民广场', 'Civic Square'), 'YY': ('中央医院', 'Central Hospital'), 'DH': ('东闸口', 'East Lock'),
 'WL': ('物流港', 'Logistics Port'), 'DG': ('东港', 'East Port'), 'TJ': ('推进剂厂', 'Propellant Works'), 'QZ': ('入境检疫', 'Quarantine'), 'HT': ('航天港', 'Spaceport'),
 # 2 号线（南北轴 · 天问大道）
 'BZ': ('祝融北站', 'Zhurong North'), 'BJ': ('冰窖路', 'Ice Cellar Road'), 'JS': ('净水厂', 'Waterworks'), 'BH': ('北闸口', 'North Lock'),
 'ZL': ('着陆平台', 'Landing Platform'), 'TW': ('天问大道', 'Tianwen Avenue'), 'NH': ('南闸口', 'South Lock'), 'ZR': ('垦区口', 'Farm Gate'),
 'NC': ('一号农场', 'Farm One'), 'ZA': ('藻类厂', 'Algae Works'), 'GF': ('光伏场', 'Solar Field'), 'GH': ('古海滩', 'Palaeo-Beach'),
 # 3 号线（环线）
 'BL': ('北岭', 'North Ridge'), 'YL': ('冶炼厂', 'Smelter'), 'KX': ('种子库', 'Seed Vault'), 'DX': ('大学城', 'University Town'),
 'TS': ('图书馆', 'Library'), 'TY': ('体育中心', 'Sports Centre'), 'HA': ('白沙新城', 'White Sands'), 'SJI': ('穹庭市集', 'Atrium Market'),
 'SP': ('水培一场', 'Hydroponics One'), 'ZQ': ('锥丘新城', 'Cone Hills'), 'XX': ('锥前坊', 'Conefront'), 'YZ': ('构件厂', 'Component Works'),
 # 4 号线（西北—东南）
 'DC': ('北地槽', 'North Trough'), 'BD': ('步道西', 'Trail West'), 'YJ': ('轧材厂', 'Rolling Mill'), 'YQ': ('氧气厂', 'Oxygen Plant'), 'GR': ('工人新村', 'Workers Village'),
 'ZW': ('植物园', 'Botanic Garden'), 'SL': ('沙垄路', 'Dune Road'), 'GHA': ('归航广场', 'Homecoming Square'), 'BS': ('白沙垄', 'White Dunes'), 'BSD': ('白沙垄东', 'White Dunes East'),
 # 5 号线（东北—西南，经着陆平台与劳动公园，不进市民广场）
 'GX': ('观象台', 'Observatory'), 'SK': ('深空学院', 'Deep Space College'), 'XK': ('行星科学院', 'Planetary Institute'), 'JN': ('天问纪念馆', 'Tianwen Museum'),
 'ZX': ('拱廊里', 'Arcade Lane'), 'YH': ('一号锥', 'Cone One'), 'NHS': ('泥火山公园', 'Mud Volcano Park'), 'ZQX': ('锥丘西', 'Cone Hills West'),
 # 6 号线（东部南北向）
 'DGB': ('东港北', 'East Port North'), 'CW': ('船坞', 'Shipyard'), 'BSC': ('储备库', 'Reserve Depot'), 'GL': ('归航路', 'Homecoming Road'),
 # 市域线
 'FS': ('发射场', 'Launch Complex'), 'ZLC': ('回收场', 'Recovery Field'),
 'SK1': ('一号水库', 'Reservoir One'), 'BX': ('冰楔田', 'Ice Wedge Field'), 'BK': ('冰矿镇', 'Ice Mine Town'),
 'CK': ('深空测控站', 'Tracking Station'), 'SR': ('散热场', 'Radiator Field'), 'HD': ('核电站', 'Reactor Park'),
 'TJI': ('滩脊', 'Beach Ridge'), 'NZ': ('祝融南站', 'Zhurong South'),
}
DARK = '#231815'
C = 0.3      # 环线四角切成 45° 短边，角上的换乘站落在短边中点，对角线正好垂直穿过
BL, DX, HA, ZQ = (9 + C, 8 + C), (21 - C, 8 + C), (21 - C, 20 - C), (9 + C, 20 - C)
px = B.px
B.line('1', '#d6452b', [('XJ', 2, 14), 'CN', 'SJ', ('XH', 9, 14), ('LD', 12, 14), ('SM', 15, 14), ('YY', 18, 14), ('DH', 21, 14), 'WL', ('DG', 26, 14), 'TJ', 'QZ', ('HT', 32, 14)])
L2 = B.line('2', '#1f78c8', [('BZ', 15, 2), 'BJ', 'JS', ('BH', 15, 8), ('ZL', 15, 11), ('SM', 15, 14), ('TW', 15, 17), ('NH', 15, 20), ('ZR', 15, 22.2), 'NC', 'ZA', 'GF', ('GH', 15, 29.4)])
B.line('3', '#f2a900', [('BH', 15, 8), ('KX', 18, 8), (21 - 2 * C, 8), ('DX', *DX), (21, 8 + 2 * C), ('TS', 21, 11), ('DH', 21, 14), ('TY', 21, 17), (21, 20 - 2 * C), ('HA', *HA), (21 - 2 * C, 20),
                         ('SJI', 18, 20), ('NH', 15, 20), ('SP', 12, 20), (9 + 2 * C, 20), ('ZQ', *ZQ), (9, 20 - 2 * C), ('XX', 9, 17), ('XH', 9, 14), ('YZ', 9, 11), (9, 8 + 2 * C), ('BL', *BL), (9 + 2 * C, 8),
                         ('YL', 12, 8), ('BH', 15, 8)],
       textColor=DARK, radius=40,
       # 环线没有端点：线号压在北边和南边的线上
       badges=[dict(x=px(13.5, 8)[0], y=px(13.5, 8)[1], center=True, halo=True), dict(x=px(16.5, 20)[0], y=px(16.5, 20)[1], center=True, halo=True)])
B.line('4', '#2e9d5b', [('DC', 4.3, 3.3), 'YJ', 'YQ', ('BL', *BL), ('GR', 12, 11), ('BD', 13.5, 12.5), ('SM', 15, 14), ('ZW', 18, 17), ('HA', *HA), 'SL', '~DH', ('GHA', 26, 23), ('BS', 28.2, 23), ('BSD', 30.4, 23)])
B.line('5', '#7d5fb2', [('GX', 28, 1), ('SK', 26, 3), ('XK', 23.5, 5.5), ('DX', *DX), (18, 11), ('JN', 16.8, 11), ('ZL', 15, 11), ('BD', 13.5, 12.5), ('LD', 12, 14), ('ZX', 12, 16.3), (12, 17), ('ZQ', *ZQ), ('YH', 7, 22), ('NHS', 5, 24), ('ZQX', 3, 26)])
B.line('6', '#18b7b0', [('SK', 26, 3), 'DGB', 'CW', ('DG', 26, 14), ('BSC', 26, 17), ('GL', 26, 20), ('GHA', 26, 23)], textColor='#ffffff')
B.line('S1', '#e98a9a', [('HT', 32, 14), ('FS', 33.6, 12.4), ('ZLC', 35.2, 10.8)], style='suburban', legend='航天港线',
       badges=[dict(x=px(32, 14)[0] + 18, y=px(32, 14)[1] + 29), dict(at='end')])   # 航天港一端：徽标放在胶囊下方，与“1”并排
B.line('S2', '#6fb3e0', [('BZ', 15, 2), ('SK1', 12, 2), ('BX', 9.2, 2), ('BK', 6.4, 2)], style='suburban', legend='冰矿线', badges=[dict(at='end')])
B.line('S3', '#9a8fbf', [('XJ', 2, 14), ('CK', 2, 16.8), ('SR', 2, 19.6), ('HD', 2, 22.4)], style='suburban', legend='能源线')
L4 = B.line('S4', '#b98a5a', [('GH', 15, 29.4), '~VH', ('TJI', 19, 32.4), ('NZ', 23, 32.4)], style='suburban', legend='南线')
B.check()
# 古海滩：2 号线终点与 S4 起点的徽标错开放，各贴各的线
gx_, gy_ = px(15, 29.4)
L2['badges'] = [dict(at='start'), dict(x=gx_ - 44, y=gy_ - 74)]
L4['badges'] = [dict(x=gx_ + 22, y=gy_ + 30), dict(at='end')]

B.set('SM', kind='hub', r=17, label=dict(dx=24, dy=-56, anchor='start'))
B.set('ZL', label=dict(dx=-28, dy=-54, anchor='end')); B.set('GH', label=dict(dx=-26, dy=18, anchor='end'))
B.set('HT', icons=['rocket']); B.set('BZ', icons=['rail']); B.set('NZ', icons=['rail'])
for n, a in {'BL': -45, 'DX': 45, 'HA': -45, 'ZQ': 45, 'SK': 45, 'BD': 45}.items(): B.set(n, angle=a, w=44)   # 胶囊垂直于穿过它的对角线
for n, pos in {'BL': 'W', 'DX': 'E', 'ZQ': 'W', 'HA': 'E',                       # 环角：站名放环外
               'KX': 'N', 'YL': 'N', 'SJI': 'S', 'SP': 'S', 'TS': 'E', 'TY': 'E', 'XX': 'W', 'YZ': 'W',
               'BH': 'NE', 'XH': 'NW', 'DH': 'NE', 'NH': 'SE', 'GR': 'NE', 'JN': 'N', 'ZX': 'E', 'ZW': 'NE', 'LD': 'NW', 'YY': 'N', 'BD': 'W', 'TW': 'W',
               'DG': 'NE', 'TJ': 'N', 'QZ': 'S', 'HT': 'SE', 'GHA': 'SW', 'BZ': 'E', 'XJ': 'SW', 'GH': 'W', 'SK': 'E', 'GX': 'E', 'XK': 'E',
               'SK1': 'N', 'BX': 'N', 'BK': 'N', 'CK': 'W', 'SR': 'W', 'HD': 'W', 'BS': 'N', 'BSD': 'N', 'FS': 'E', 'ZLC': 'E'}.items():
    B.set(n, label=dict(prefer=pos))      # 首选方位；压到线路 / 徽标时由渲染器在同侧另找位置

def E(gx, gy, rx, ry): return px(gx, gy) + [rx * U, ry * U]
def P(*pts): return [px(*p) for p in pts]
OCHRE, OCHRE_T, SAND, ICE, FARM, PV, CRATER = '#ecd3c0', '#c9a187', '#fbeede', '#e9f4fa', '#eef6e4', '#e8eef5', '#f7e9df'
def hill(gx, gy, gw, gh, humps=1):
    """锥丘 / 垄岗：和官方图画紫金山一样的无描边渐变剪影，换成赭色"""
    return dict(type='hill', rect=px(gx - gw / 2, gy - gh) + [gw * U, gh * U], fill=OCHRE, humps=humps)
def tlabel(text, gx, gy, color, size=19, **kw): return dict(type='water', rect=[0, 0, 0, 0], label=dict(text=text, x=px(gx, gy)[0], y=px(gx, gy)[1], size=size, spacing=kw.pop('spacing', 8), color=color, **kw))
W, H = 3818, 3670
terrain = [
    # 北：埋藏多边形地（冰矿镇、冰楔田一带）
    dict(type='area', points=P((4.6, -0.2), (8.2, -0.55), (12.6, -0.3), (13.5, 0.5), (12.9, 1.25), (9.0, 1.4), (5.6, 1.3), (4.1, 0.7)), r=50, fill=ICE, pattern='hatch', patternColor='#cfe6f4', patternOpacity=0.55),
    tlabel('埋藏多边形地', 8.9, 0.45, '#8fbde0'),
    # 东南：横向沙垄（保护区 / 郊野公园）
    dict(type='area', points=P((27.95, 21.4), (30.2, 20.5), (33.4, 20.9), (34.6, 22.6), (34.2, 25.4), (31.4, 26.6), (28.3, 26.2), (27.0, 24.6)), r=90, fill=SAND, pattern='waves', patternColor='#e6c9a8', patternOpacity=0.45),
    tlabel('白沙垄保护区', 31.0, 25.2, '#d2a57c', knockout=False),
    # 南：农垦带与光伏场
    dict(type='area', points=P((13.2, 22.9), (16.9, 22.7), (17.4, 24.6), (16.6, 26.0), (13.0, 26.0), (12.6, 24.4)), r=60, fill=FARM),
    tlabel('农垦带', 13.75, 23.5, '#a9c98f'),
    dict(type='area', points=P((12.9, 26.5), (17.6, 26.5), (18.6, 27.5), (17.8, 28.35), (12.6, 28.35), (12.2, 27.5)), r=50, fill=PV, pattern='hatch', patternColor='#cfd9e6', patternOpacity=0.6),
    # 南：古海滩地层保护带（埋藏，虚线示意），两端出画布
    dict(type='river', points=[[-20, px(0, 31.0)[1]], px(11.5, 31.0), px(13.0, 30.6), px(17.0, 30.6), px(18.5, 31.3), [W - 334 - 44 - 60, px(0, 31.3)[1]]], width=4, r=80, fill='#b9c9d8', dash='14 8'),
    tlabel('古海滩保护带', 6.6, 30.62, '#9fb6c9'),
    tlabel('磁浮南线 → 二分边界科考站（约 280 公里）', 27.6, 32.4, '#c2a995', size=17, spacing=3),
    # 西：遮挡核电站的西垄（在 S3 与主城之间）
    hill(4.3, 17.9, 3.0, 1.15, humps=2), hill(4.5, 20.1, 3.3, 1.3, humps=2), hill(4.2, 22.3, 3.0, 1.15, humps=2), tlabel('西垄', 4.4, 20.75, OCHRE_T, spacing=10),
    # 着陆平台旁的天问穹庭（冰穹庭公园）
    dict(type='green', ellipse=E(16.25, 9.55, 0.95, 0.5), fill='#d9eedd', label=dict(text='天问穹庭', x=px(16.25, 9.55)[0], y=px(16.25, 9.55)[1], size=16, spacing=1, color='#5fae7c')),
    # 西南：锥丘群（锥丘新城嵌在其间）
    hill(10.6, 21.9, 1.3, 0.8), hill(8.1, 23.9, 1.7, 1.05), hill(6.3, 26.0, 1.9, 1.15), hill(9.7, 25.9, 1.4, 0.85), hill(4.4, 27.9, 1.5, 0.9),
    tlabel('锥丘群', 8.3, 26.9, OCHRE_T, spacing=12),
    # 东北：幽灵坑（被掩埋、只剩轮廓的撞击坑），观象台在坑缘
    dict(type='area', ellipse=E(31.0, 1.9, 1.95, 1.75), fill=CRATER), tlabel('幽灵坑', 31.2, 2.0, '#d3a98f', spacing=6),
]
LOGO = '<circle r="46" fill="#d6452b"/><circle cx="-13" cy="-10" r="9" fill="#b9361f"/><circle cx="16" cy="12" r="13" fill="#b9361f"/><circle cx="12" cy="-22" r="5" fill="#b9361f"/><path d="M-46 4q46 22 92 0" stroke="#fff" stroke-width="5" fill="none"/>'
LX = W - 334 - 44
furniture = dict(
    title=dict(text='祝融市地铁运营线路图', x=W / 2, y=326, size=260, spacing=24, sub='Zhurong City Metro System Map', subSize=143, subY=486, subSpacing=4),
    compass=dict(onLegend=32, size=102),
    legend=dict(x=LX, bottom=H - int(H * 0.045), w=334, headH=117, logo=LOGO, brand='祝融地铁', brandSub='ZHURONG METRO', title='运营线路图', titleSub='System Map',
                linesTitle='地铁线路号', keyTitle='图标', titleSize=45,
                key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='hub', text='换乘枢纽'), dict(kind='urban', text='市区线路'),
                     dict(kind='suburban', text='市域线路'), dict(kind='icons', icons=['rocket', 'rail'], text='航天港/\n磁浮车站'),
                     dict(kind='swatch', fill=OCHRE, text='锥丘/垄岗'), dict(kind='swatch', fill=CRATER, text='幽灵坑'),
                     dict(kind='swatch', fill=ICE, pattern='hatch', patternColor='#cfe6f4', text='埋藏多边形地'),
                     dict(kind='swatch', fill=SAND, pattern='waves', patternColor='#e6c9a8', text='沙垄'),
                     dict(kind='swatch', fill='#d9eedd', text='冰穹庭公园'), dict(kind='swatch', fill=FARM, text='农垦带'),
                     dict(kind='swatch', fill=PV, pattern='hatch', patternColor='#cfd9e6', text='光伏场'), dict(kind='dash', stroke='#b9c9d8', dash='14 8', text='古海滩保护带')]),
    notes=[dict(x=61, y=H - 75, size=20, text='制图：两杯抹茶牛奶'), dict(x=61, y=H - 45, size=20, text='虚构地图 · 火星乌托邦平原南部（天问一号着陆区） · 设定年份 2186 · 环线边长约 6 公里，市域线未按比例')])
B.dump(os.path.join(os.path.dirname(__file__), '..', 'mars.json'), dict(name='祝融市地铁运营线路图', width=W, height=H), terrain, furniture, N, theme=dict(icon=dict(before=True), stop=dict(subRing=1.6)))
