#!/usr/bin/env python3
"""南京地铁风格的火星城市地铁图 —— 乌托邦平原南部「祝融市」（虚构，设定见 docs/zhurong-city.md）。
走线、站名逐个手工定。原点是市民广场，单位像素：
  · 主城全部落在 G=160 的格子上：环线是边长 4G 的方环，4、5 号线的斜段都过格点，拐点都是车站
  · 4、5 号线在东北、东南两角斜出去，正好接上 6 号线的两端
  · 主城密，环外和市域线疏；市域线不按比例
运行: python3 maps/build/mars.py  →  maps/mars.json
"""
import os, subprocess
from common import Builder

G = 160; R = 2 * G; C = 14               # 环线四角切成 45° 短边，角上的换乘站在短边中点
E6 = 580                                 # 6 号线竖轴；它的两端落在 4、5 号线的斜线上
LEFT, TOP, RIGHT, BOT = 890, 850, 1330, 1078   # 画布从原点往四边伸多远
B = Builder(1, LEFT, TOP); px = B.px
N = {
 # 1 号线（东西轴 · 乌托邦大道）
 'XJ': ('西郊', 'West Suburbs'), 'CN': ('储能中心', 'Energy Storage Centre'), 'SJ': ('烧结路', 'Sinter Road'), 'XH': ('西闸口', 'West Airlock'),
 'LD': ('劳动公园', 'Labour Park'), 'SM': ('市民广场', 'Civic Square'), 'YY': ('中央医院', 'Central Hospital'), 'DH': ('东闸口', 'East Airlock'),
 'WL': ('物流港', 'Logistics Port'), 'DG': ('东港', 'East Port'), 'TJ': ('推进剂厂', 'Propellant Works'), 'QZ': ('入境检疫', 'Entry Quarantine'), 'HT': ('航天港', 'Spaceport'),
 # 2 号线（南北轴 · 天问大道）
 'BZ': ('祝融北站', 'Zhurong North'), 'BJ': ('冰窖路', 'Ice Cellar Road'), 'JS': ('净水厂', 'Waterworks'), 'BH': ('北闸口', 'North Airlock'),
 'ZL': ('着陆平台', 'Landing Platform'), 'TW': ('天问大道', 'Tianwen Avenue'), 'NH': ('南闸口', 'South Airlock'), 'ZR': ('垦区口', 'Farm Gate'),
 'NC': ('一号农场', 'Farm One'), 'ZA': ('藻类厂', 'Algae Works'), 'GF': ('光伏场', 'Solar Field'), 'GH': ('古海滩', 'Palaeo-Beach'),
 # 3 号线（环线）
 'BL': ('北岭', 'North Ridge'), 'YL': ('冶炼厂', 'Smelter'), 'KX': ('种子库', 'Seed Vault'), 'DX': ('大学城', 'University Town'),
 'TS': ('图书馆', 'Library'), 'TY': ('体育中心', 'Sports Centre'), 'HA': ('白沙新城', 'White Sands New Town'), 'SJI': ('穹庭市集', 'Atrium Market'),
 'SP': ('水培一场', 'Hydroponics One'), 'ZQ': ('锥丘新城', 'Cone Hills New Town'), 'XX': ('锥前坊', 'Cone Front'), 'YZ': ('构件厂', 'Component Works'),
 # 4 号线（西北—东南）
 'DC': ('北地槽', 'North Trough'), 'BD': ('步道西', 'Trail West'), 'YJ': ('轧材厂', 'Rolling Mill'), 'YQ': ('氧气厂', 'Oxygen Plant'), 'GR': ('工人新村', 'Workers Village'),
 'ZW': ('植物园', 'Botanic Garden'), 'SL': ('沙垄路', 'Dune Road'), 'GHA': ('归航广场', 'Homecoming Square'), 'BS': ('白沙垄', 'White Dunes'), 'BSD': ('白沙垄东', 'White Dunes East'),
 # 5 号线（东北—西南，经着陆平台与劳动公园，不进市民广场）
 'GX': ('观象台', 'Observatory'), 'SK': ('深空学院', 'Deep Space College'), 'XK': ('行星科学院', 'Planetary Science Institute'), 'JN': ('天问纪念馆', 'Tianwen Memorial'),
 'ZX': ('拱廊里', 'Arcade Lane'), 'YH': ('一号锥', 'Cone One'), 'NHS': ('泥火山公园', 'Mud Volcano Park'), 'ZQX': ('锥丘西', 'Cone Hills West'),
 # 6 号线（东部南北向）
 'DGB': ('东港北', 'East Port North'), 'CW': ('船坞', 'Shipyard'), 'BSC': ('储备库', 'Reserve Depot'), 'GL': ('归航路', 'Homecoming Road'),
 # 市域线
 'FS': ('发射场', 'Launch Complex'), 'ZLC': ('回收场', 'Recovery Field'),
 'SK1': ('一号水库', 'Reservoir One'), 'BX': ('冰楔田', 'Ice Wedge Field'), 'BK': ('冰矿镇', 'Ice Mine Town'),
 'CK': ('深空测控站', 'Deep Space\nTracking Station'), 'SR': ('散热场', 'Radiator Field'), 'HD': ('核电站', 'Nuclear Power Plant'),
 'TJI': ('滩脊', 'Beach Ridge'), 'NZ': ('祝融南站', 'Zhurong South'),
}

DARK = '#231815'
BL, DX, HA, ZQ = (-R + C, -R + C), (R - C, -R + C), (R - C, R - C), (-R + C, R - C)
B.line('1', '#d6452b', [('XJ', -710, 0), 'CN', 'SJ', ('XH', -R, 0), ('LD', -G, 0), ('SM', 0, 0), ('YY', G, 0), ('DH', R, 0), 'WL', ('DG', E6, 0), 'TJ', 'QZ', ('HT', E6 + 390, 0)], badges=[dict(cx=-55, cy=0, of='XJ'), dict(cx=62, cy=0, of='HT')])
B.line('2', '#1f78c8', [('BZ', 0, -R - 375), 'BJ', 'JS', ('BH', 0, -R), ('ZL', 0, -G), ('SM', 0, 0), ('TW', 0, G), ('NH', 0, R), 'ZR', 'NC', 'ZA', 'GF', ('GH', 0, R + 525)], badges=[dict(at='start'), dict(cx=-40, cy=0, of='GH')])
B.line('3', '#f2a900', [('BH', 0, -R), ('KX', G, -R), (R - 2 * C, -R), ('DX', *DX), (R, -R + 2 * C), ('TS', R, -G), ('DH', R, 0), ('TY', R, G), (R, R - 2 * C), ('HA', *HA), (R - 2 * C, R),
                         ('SJI', G, R), ('NH', 0, R), ('SP', -G, R), (-R + 2 * C, R), ('ZQ', *ZQ), (-R, R - 2 * C), ('XX', -R, G), ('XH', -R, 0), ('YZ', -R, -G), (-R, -R + 2 * C), ('BL', *BL), (-R + 2 * C, -R),
                         ('YL', -G, -R), ('BH', 0, -R)], textColor=DARK, radius=26,
       badges=[dict(x=px(-241, -R)[0], y=px(-241, -R)[1], center=True, halo=True), dict(x=px(241, R)[0], y=px(241, R)[1], center=True, halo=True)])      # 环线没有端点，线号压在线上
B.line('4', '#2e9d5b', [('DC', -636, -636), 'YJ', 'YQ', ('BL', *BL), ('GR', -G, -G), ('BD', -G / 2, -G / 2), ('SM', 0, 0), ('ZW', G, G), ('HA', *HA), 'SL', ('GHA', E6, E6), ('BS', E6 + 140, E6), ('BSD', E6 + 280, E6)], badges=[dict(at='start'), dict(cx=62, cy=0, of='BSD')])
B.line('5', '#7d5fb2', [('GX', 690, -690), ('SK', E6, -E6), 'XK', ('DX', *DX), ('JN', G, -G), ('ZL', 0, -G), ('BD', -G / 2, -G / 2), ('LD', -G, 0), ('ZX', -G, G), ('ZQ', *ZQ), 'YH', 'NHS', ('ZQX', -636, 636)])
B.line('6', '#18b7b0', [('SK', E6, -E6), 'DGB', 'CW', ('DG', E6, 0), 'BSC', 'GL', ('GHA', E6, E6)], textColor='#ffffff', badges=[dict(cx=0, cy=-66, of='SK'), dict(cx=0, cy=50, of='GHA')])
# 市域线都很短，线号牌只放外端
B.line('S1', '#e98a9a', [('HT', E6 + 390, 0), 'FS', ('ZLC', E6 + 590, -200)], style='suburban', legend='航天港线', legendBreak=True, badges=[dict(at='end')])
B.line('S2', '#6fb3e0', [('BZ', 0, -R - 375), 'SK1', 'BX', ('BK', -420, -R - 375)], style='suburban', legend='冰矿线', badges=[dict(cx=-67, cy=0, of='BK')])
B.line('S3', '#9a8fbf', [('XJ', -710, 0), 'CK', 'SR', ('HD', -710, 450)], style='suburban', legend='能源线', badges=[dict(cx=0, cy=52, of='HD')])
B.line('S4', '#b98a5a', [('GH', 0, R + 525), ('TJI', 0, R + 640), ('NZ', 165, R + 640)], style='suburban', legend='南线', badges=[dict(cx=74, cy=0, of='NZ')])
B.check()
for L in B.lines: L['path'] = [dict(s=p, r=26) if p in ('JN', 'ZX', 'TJI') and L['id'] in ('5', 'S4') else p for p in L['path']]      # 拐在站上：圆角
for L in B.lines:
    for b in L.get('badges', []):
        if 'of' in b: x, y = px(*B.grid[b.pop('of')]); w = 49 if len(L['name']) > 1 else 24.5; b.update(x=x + b.pop('cx') - w / 2, y=y + b.pop('cy') - 23)

L_ = lambda dy, x=-15, **k: dict(dx=x, dy=dy, anchor='end', **k)
R_ = lambda dy, x=15, **k: dict(dx=x, dy=dy, anchor='start', **k)
MID = lambda dy, x=0, **k: dict(dx=x, dy=dy, anchor='middle', **k)
UP, DN = MID(-48), MID(13)
PINS = dict(
    # 1 号线：上下交错，换乘站都在上方
    XJ=MID(-48), CN=UP, SJ=DN, XH=L_(-48, -14), LD=L_(-48, -14), SM=R_(-58, 20), YY=DN, DH=R_(-48, 14), WL=DN, DG=R_(-48, 14), TJ=DN, QZ=UP, HT=MID(18, -2),
    # 2 号线：一律在线右侧
    BZ=R_(-17, 28), BJ=R_(-17), JS=R_(-17), BH=R_(-48, 14), ZL=L_(-48, -14), TW=R_(-17), NH=R_(14, 14), ZR=R_(-17), NC=R_(-17), ZA=R_(-17), GF=R_(-17), GH=R_(-17, 18),
    # 环线：一律在环外
    YL=UP, KX=UP, SP=DN, SJI=DN, TS=R_(-17), TY=R_(-17), XX=L_(-17), YZ=L_(-17), BL=L_(-10, -28), DX=R_(-10, 28), HA=R_(-26, 28), ZQ=L_(-26, -28),
    # 斜线：站名在空的那一侧
    DC=R_(-32, 20), YJ=R_(-34, 12), YQ=R_(-34, 12), GR=L_(3, -13), BD=L_(-14, -34), ZW=R_(-35, 13), SL=R_(-34, 12), GHA=L_(-5, -27), BS=UP, BSD=MID(-48, -2),
    GX=L_(-38, -21), SK=R_(-6, 26), XK=L_(-33, -15), JN=MID(13), ZX=R_(-17), YH=R_(2, 12), NHS=R_(3, 14), ZQX=R_(2, 19),
    DGB=R_(-17), CW=R_(-17), BSC=R_(-17), GL=R_(-17), FS=R_(2, 12), ZLC=R_(2, 18), SK1=UP, BX=UP, BK=MID(-48, 4), CK=L_(-17), SR=L_(-17), HD=L_(-17, -20), TJI=L_(-17, -24), NZ=MID(29))
for k, v in PINS.items(): B.set(k, pin=v)
miss = [k for k in B.stations if k not in PINS]; assert not miss, miss
B.set('SM', kind='hub', r=20.5)
for n, a in {'BL': -45, 'DX': 45, 'HA': -45, 'ZQ': 45, 'BD': 45, 'SK': 45, 'GHA': 0, 'ZL': 0, 'LD': 0, 'XJ': 0, 'HT': 0, 'BZ': 0, 'GH': 90}.items(): B.set(n, angle=a)
B.set('HT', icons=['rocket'], iconAt=dict(dx=-80, dy=18)); B.set('BZ', icons=['rail'], iconAt=dict(dx=122, dy=-19)); B.set('NZ', icons=['rail'], iconAt=dict(dx=-88, dy=29))

def P(*pts): return [px(*p) for p in pts]
OCHRE, OCHRE_T, SAND, ICE, FARM, PV, CRATER = '#ecd3c0', '#c9a187', '#fbeede', '#e9f4fa', '#eef6e4', '#e8eef5', '#f7e9df'
def hill(x, y, w, h, humps=1): return dict(type='hill', rect=px(x - w / 2, y - h) + [w, h], fill=OCHRE, humps=humps)      # 和官方图画紫金山一样的渐变剪影
def name(text, x, y, color, size=18, sp=6): return dict(type='water', rect=[0, 0, 0, 0], label=dict(text=text, x=px(x, y)[0], y=px(x, y)[1], size=size, spacing=sp, color=color, knockout=False))
W, H = LEFT + RIGHT, TOP + BOT
terrain = [
    dict(type='area', points=P((-515, -785), (-160, -795), (-65, -745), (-80, -655), (-220, -628), (-500, -636), (-568, -708)), r=40, fill=ICE, pattern='hatch', patternColor='#cfe6f4', patternOpacity=0.55), name('埋藏多边形地', -290, -655, '#6fa9d3'),
    dict(type='area', points=P((655, 500), (820, 480), (935, 515), (980, 595), (915, 670), (710, 680), (632, 610)), r=50, fill=SAND, pattern='waves', patternColor='#e6c9a8', patternOpacity=0.45), name('白沙垄保护区', 790, 640, '#d2a57c'),
    dict(type='area', points=P((-120, 480), (125, 480), (150, 580), (120, 685), (-120, 685), (-150, 580)), r=40, fill=FARM), name('农垦带', -72, 583, '#86b36c'),
    dict(type='area', points=P((-88, 700), (88, 700), (112, 740), (88, 785), (-88, 785), (-112, 740)), r=26, fill='#eeeef1', pattern='hatch', patternColor='#d3d3dc', patternOpacity=0.7),
    dict(type='river', points=P((-95, 805), (375, 805)), width=4, r=60, fill='#b9c9d8', dash='14 8'), name('古海滩保护带', 278, 836, '#8ea9bf'),
    hill(-575, 178, 210, 62, 2), hill(-520, 190, 96, 84), hill(-515, 300, 150, 92), hill(-560, 310, 170, 58, 2), hill(-590, 425, 200, 82, 2), hill(-500, 432, 110, 50), name('西垄', -560, 340, OCHRE_T, sp=10),
    dict(type='green', ellipse=px(92, -242) + [62, 34], fill='#d3ecd8', label=dict(text='天问穹庭', x=px(92, -242)[0], y=px(92, -242)[1], size=16, spacing=3, color='#5fae7c')),
    hill(-330, 562, 118, 74), hill(-225, 468, 80, 40), hill(-228, 640, 84, 46), hill(-272, 648, 100, 66), hill(-410, 692, 104, 48), name('锥丘群', -290, 672, OCHRE_T, sp=10),
    dict(type='area', ellipse=px(840, -622) + [118, 102], fill='#f6e6db'), dict(type='area', ellipse=px(844, -617) + [96, 82], fill='#faf0e9'), name('幽灵坑', 847, -616, '#d3a98f'),      # 只剩一圈浅轮廓的坑，观象台在坑缘上
]
# 标志：祝融是火神，外形是朝上的五舌火焰，对应南京标志的五瓣梅花；中间一条铁轨通向火星的地平线，小小的太阳正落在地平线上
LOGO = '<g transform="scale(.94)"><path d="M0 50C-24 50 -42 36 -43 14C-43.5 3 -39 -8 -46 -20C-34 -17 -28 -9 -26 -1C-23 -11 -29 -22 -25 -38C-15 -32 -11 -24 -10 -16C-5 -27 -8 -40 3 -54C6 -41 13 -32 14 -18C18 -23 22 -30 30 -35C29 -22 25 -12 27 -2C31 -8 35 -14 46 -18C40 -7 43.5 3 43 14C42 36 24 50 0 50Z" fill="#d6452b" stroke="#d6452b" stroke-width="2" stroke-linejoin="round"/><path d="M-24 17A24 24 0 0 0 24 17Z" fill="#fff"/><path d="M-3.4 17L-10 42M3.4 17L10 42M-7 27H7M-9 35H9" fill="none" stroke="#d6452b" stroke-width="3.8"/><path d="M-9 11A9 9 0 0 1 9 11Z" fill="#fff"/></g>'

SC = .78; LW = 1070 * SC; LX = W - 62 - LW; TX = px(-507, 0)[0]
furniture = dict(
    title=dict(text='祝融市地铁运营线路图', x=TX, y=px(0, 790)[1], size=61, spacing=6.6, sub='Zhurong City Metro System Map', subSize=38, subY=px(0, 842)[1], subSpacing=1.5),
    compass=dict(x=px(1190, 0)[0], y=px(0, -700)[1], size=98),
    legend=dict(x=LX, bottom=px(0, 990)[1], w=1070, scale=SC, layout='row', cols=4, keyCols=3, hubLines=['#d6452b', '#1f78c8', '#2e9d5b'], headH=117, logo=LOGO, brand='祝融地铁', brandSub='ZHURONG METRO', title='线路图', titleSub='System Map', linesTitle='线路号', keyTitle='图标', titleSize=45,
                key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='hub', text='换乘枢纽'), dict(kind='urban', text='市区线路'), dict(kind='suburban', text='市域线路'), dict(kind='icons', icons=['rocket', 'rail'], text='航天港/磁浮车站')]),
    notes=[dict(x=TX, y=px(0, 915)[1] + 27 * i, size=16, anchor='middle', text=t) for i, t in enumerate(('虚构地图 · 火星乌托邦平原南部（天问一号着陆区） · 设定年份 2186', '环线边长约 6 公里，环外和市域线未按比例', '制图：两杯抹茶牛奶'))])
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); OUT = os.path.join(ROOT, 'maps', 'mars.json')
B.dump(OUT, dict(name='祝融市地铁运营线路图', width=W, height=H), terrain, furniture, N, theme=dict(stop=dict(subRing=2)))
print(W, 'x', H, '线宽占比 %.2f%%' % (1540 / W))
for t in ('fix-corner-stations', 'assign-labels'): subprocess.run(['node', f'tools/{t}.mjs', 'maps/mars.json'], cwd=ROOT, check=True)      # 拐点站挪到圆弧上；落定站名
