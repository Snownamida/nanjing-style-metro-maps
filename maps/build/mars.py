#!/usr/bin/env python3
"""南京地铁风格的未来火星城市地铁图 —— 乌托邦平原「祝融市」（纯属虚构）。
线网按“十字 + 环线 + 两条对角线”设计，所有线段只有横、竖、45° 三种走向（脚本自检）；
地形（陨石坑、峡谷、冰湖、沙丘、穹顶）全部用通用的地形图元表达。
运行: python3 maps/build/mars.py  →  maps/mars.json
"""
import os
from common import Builder

U = 88
B = Builder(U, 250, 640)
N = {
 'WP': ('西港', 'West Port'), 'DUNE': ('沙丘路', 'Dune Road'), 'HEM': ('赤铁矿场', 'Hematite Works'), 'YH': ('萤火广场', 'Yinghuo Plaza'),
 'REG': ('风化层街', 'Regolith Street'), 'CEN': ('中央穹顶', 'Central Dome'), 'TW': ('天问大道', 'Tianwen Avenue'), 'ZR': ('祝融纪念馆', 'Zhurong Memorial'),
 'UP': ('乌托邦公园', 'Utopia Park'), 'ER': ('东环', 'East Ring'), 'ICE': ('冰湖', 'Ice Lake'), 'SP': ('航天港', 'Spaceport'),
 'AUR': ('极光', 'Aurora'), 'GN': ('温室北', 'Greenhouse North'), 'HYD': ('水培农场', 'Hydroponic Farm'), 'ASM': ('议会', 'Assembly'),
 'ARC': ('档案馆', 'Archives'), 'ACA': ('科学院', 'Academy'), 'MU': ('火星大学', 'Mars University'), 'OLY': ('奥林帕斯路', 'Olympus Road'),
 'LAVA': ('熔岩管', 'Lava Tube'), 'SC': ('南崖', 'South Cliff'), 'MN': ('水手谷北', 'Marineris North'),
 'NW': ('西北门', 'Northwest Gate'), 'NE': ('东北门', 'Northeast Gate'), 'SW': ('西南门', 'Southwest Gate'), 'STA': ('体育场', 'Stadium'),
 'MUS': ('殖民博物馆', 'Settlement Museum'), 'HOS': ('第一医院', 'First Hospital'), 'MKT': ('穹顶市集', 'Dome Market'), 'RES': ('水库', 'Reservoir'),
 'SOL': ('太阳能田', 'Solar Fields'), 'OXY': ('制氧厂', 'Oxygen Plant'),
 'OF': ('奥林帕斯山麓', 'Olympus Foothills'), 'BAS': ('玄武岩村', 'Basalt Village'), 'HEL': ('氦三工厂', 'Helium-3 Works'), 'LIB': ('图书馆', 'Library'),
 'BOT': ('植物园', 'Botanic Garden'), 'OBS': ('天文台', 'Observatory'), 'ING': ('机智号机场', 'Ingenuity Airfield'), 'CR': ('陨石坑沿', 'Crater Rim'), 'GALE': ('盖尔新城', 'New Gale'),
 'COM': ('通信塔', 'Comms Tower'), 'ROV': ('火星车基地', 'Rover Depot'), 'PHO': ('福波斯广场', 'Phobos Square'), 'DEI': ('得摩斯广场', 'Deimos Square'),
 'FAC': ('3D打印厂', 'Printworks'), 'RUST': ('锈红镇', 'Rustville'), 'VIK': ('海盗号广场', 'Viking Plaza'),
 'TER': ('地球之窗', 'Earth View'), 'OPP': ('机遇号路', 'Opportunity Road'), 'CUR': ('好奇号路', 'Curiosity Road'), 'PER': ('毅力号路', 'Perseverance Road'), 'SPI': ('勇气号路', 'Spirit Road'),
 'KAR': ('卡门线', 'Kármán Line'), 'SEB': ('轨道电梯', 'Space Elevator'),
 'CAN': ('峡谷观景台', 'Canyon Overlook'), 'VM': ('水手谷', 'Valles Marineris'), 'NOC': ('夜之迷宫', 'Noctis Labyrinthus'),
 'FRO': ('霜原', 'Frostfield'), 'GLA': ('冰川镇', 'Glacier Town'), 'POL': ('极冠水厂', 'Polar Waterworks'),
 'ICEW': ('冰湖西岸', 'Lakeshore West'), 'ELY': ('埃律西昂', 'Elysium'),
}
DARK = '#231815'
# 1 号线：东西向主干（y=14）
B.line('1', '#d6452b', [('WP', 2, 14), 'DUNE', 'HEM', ('YH', 9, 14), ('REG', 12, 14), ('CEN', 15, 14), ('TW', 18, 14), ('ZR', 21, 14), 'UP', ('ER', 26, 14), ('ICE', 29, 14), ('SP', 32, 14)])
# 2 号线：南北向主干（x=15）
B.line('2', '#1f78c8', [('AUR', 15, 2), 'GN', 'HYD', ('ASM', 15, 8), ('ARC', 15, 11), ('CEN', 15, 14), ('ACA', 15, 17), ('MU', 15, 20), 'OLY', 'LAVA', 'SC', ('MN', 15, 29)])
# 3 号线：环线（四个城门在四角）
B.line('3', '#f2a900', [('ASM', 15, 8), ('NE', 21, 8), ('MUS', 21, 11), ('ZR', 21, 14), ('HOS', 21, 17), ('STA', 21, 20), ('MKT', 18, 20), ('MU', 15, 20),
                         ('RES', 12, 20), ('SW', 9, 20), ('SOL', 9, 17), ('YH', 9, 14), ('OXY', 9, 11), ('NW', 9, 8), ('ASM', 15, 8)],
       textColor=DARK, badges=[dict(x=B.px(21.45, 6.55)[0], y=B.px(21.45, 6.55)[1])], radius=40)
# 4 号线：西北—东南对角线
B.line('4', '#2e9d5b', [('OF', 4, 3), 'BAS', 'HEL', ('NW', 9, 8), ('LIB', 12, 11), ('CEN', 15, 14), ('BOT', 18, 17), ('STA', 21, 20), 'OBS', '~DH', ('ING', 26, 23), ('CR', 28, 23), ('GALE', 30, 23)])
# 5 号线：东北—西南对角线
B.line('5', '#7d5fb2', [('COM', 27, 2), ('ROV', 24, 5), ('NE', 21, 8), ('PHO', 18, 11), ('CEN', 15, 14), ('DEI', 12, 17), ('SW', 9, 20), ('FAC', 7, 22), ('RUST', 5, 24), ('VIK', 3, 26)])
# 6 号线：东部南北向（x=26）
B.line('6', '#18b7b0', [('TER', 26, 5), ('OPP', 26, 8), ('CUR', 26, 11), ('ER', 26, 14), ('PER', 26, 17), ('SPI', 26, 20), ('ING', 26, 23)], textColor='#ffffff')
# 市域线
B.line('S1', '#e98a9a', [('SP', 32, 14), ('KAR', 34, 12), ('SEB', 36, 10)], style='suburban', badges=[dict(at='end')], legend='轨道电梯线')
B.line('S2', '#b98a5a', [('MN', 15, 29), ('CAN', 15, 30.6), '~VH', ('VM', 19, 33.6), ('NOC', 23, 33.6)], style='suburban', badges=[dict(at='end')], legend='水手谷线')
B.line('S3', '#6fb3e0', [('AUR', 15, 2), '~DH', ('FRO', 11, 0.6), ('GLA', 8, 0.6), ('POL', 5, 0.6)], style='suburban', badges=[dict(at='end')], legend='极冠线')
B.line('S6', '#9bbf3b', [('ICE', 29, 14), ('ICEW', 29, 17), '~VD', ('ELY', 32, 21.5)], style='suburban', badges=[dict(at='end')], legend='埃律西昂线', textColor=DARK)
B.check()

B.set('CEN', kind='hub', r=22, icons=['dome'], label=dict(dx=108, dy=18, anchor='start'), iconAt=dict(dx=64, dy=12))
B.set('SP', icons=['rocket']); B.set('SEB', icons=['rocket']); B.set('ING', icons=['airport'])
for n, pos in {'NW': 'W', 'NE': 'E', 'SW': 'W', 'STA': 'E', 'ASM': 'NE', 'YH': 'NW', 'ZR': 'NE', 'MU': 'SE', 'LIB': 'E', 'PHO': 'E', 'DEI': 'W', 'BOT': 'E',
               'REG': 'N', 'TW': 'N', 'ARC': 'E', 'ACA': 'W', 'ER': 'NE', 'ICE': 'N', 'ING': 'SW', 'AUR': 'E'}.items():
    B.set(n, label=dict(pos=pos))
for n in ['NW', 'NE', 'SW', 'STA']: B.set(n, angle=0)

px = B.px
def R(gx, gy, gw, gh): return px(gx, gy) + [gw * U, gh * U]
def E(gx, gy, rx, ry): return px(gx, gy) + [rx * U, ry * U]
RUST, RIM, SAND = '#f6e1d3', '#e9bfa5', '#fbeede'
def crater(gx, gy, r, label=None):
    out = [dict(type='area', ellipse=E(gx, gy, r, r * 0.92), fill=RUST, stroke=RIM, strokeWidth=max(6, r * 4)),
           dict(type='area', ellipse=E(gx - r * 0.08, gy - r * 0.06, r * 0.52, r * 0.46), fill='#fbeee4')]
    if label: out[1]['label'] = dict(text=label, x=px(gx, gy)[0], y=px(gx, gy)[1], size=20, spacing=3, color='#cf9c7e')
    return out
CANYON = [px(*p) for p in [(-0.5, 32.6), (5, 32.6), (7, 31.6), (12, 31.6), (13.2, 32.1), (17, 32.1), (18.5, 31.4), (25, 31.4), (27, 32.4), (37.4, 32.4)]]
terrain = [
    # 一号穹顶：把环线整个罩住
    dict(type='area', ellipse=E(15, 14, 10.1, 10.1), fill='#fcfdff', stroke='#d5dbe6', strokeWidth=3, dash='14 10',
         label=dict(text='一号穹顶', x=px(9.6, 5.25)[0], y=px(9.6, 5.25)[1], size=18, spacing=4, color='#aab3c4')),
    # 沙海（西南）
    dict(type='area', rect=R(0.4, 21.4, 7.6, 7.2), r=110, fill=SAND, pattern='dots', patternColor='#eccfb0',
         label=dict(text='大沙海', x=px(3.1, 27.6)[0], y=px(3.1, 27.6)[1], size=28, spacing=12, color='#d6a97f')),
    # 水手谷：外沿 + 谷底
    dict(type='river', points=CANYON, width=128, r=90, fill=RUST),
    dict(type='river', points=CANYON, width=58, r=90, fill=RIM, label=dict(text='水手谷', x=px(31.5, 32.4)[0], y=px(31.5, 32.4)[1], size=28, spacing=30, color='#ffffff')),
    # 冰湖（东）与极冠（西北）
    dict(type='lake', points=[px(*p) for p in [(30.4, 15.3), (34.6, 15.3), (35.4, 17.2), (33.2, 19.4), (30.4, 18.4)]], r=70, fill='#dff0f8',
         label=dict(text='冰湖', x=px(32.7, 17.0)[0], y=px(32.7, 17.0)[1], size=24, spacing=12)),
    dict(type='area', rect=R(2.4, -1.25, 10.4, 1.05), r=44, fill='#e8f4fb', pattern='hatch', patternColor='#cfe6f4',
         label=dict(text='北极冠冰原', x=px(7.6, -0.72)[0], y=px(7.6, -0.72)[1], size=20, spacing=10, color='#8fbde0')),
    dict(type='hill', rect=R(0.0, 4.3, 3.4, 1.5), fill='#eac9b3', label=dict(text='奥林帕斯山', x=px(1.7, 5.5)[0], y=px(1.7, 5.5)[1], size=18, spacing=1, color='#cf9f84')),
] + crater(3.6, 9.6, 1.6) + crater(31.6, 5.2, 1.7, '好望坑') + crater(31.4, 27.2, 2.3, '盖尔坑') + crater(21.6, 26.6, 1.15) + crater(8.6, 26.2, 0.9)
W, H = 4060, 3640
LOGO = '<circle r="46" fill="#d6452b"/><circle cx="-13" cy="-10" r="9" fill="#b9361f"/><circle cx="16" cy="12" r="13" fill="#b9361f"/><circle cx="12" cy="-22" r="5" fill="#b9361f"/><path d="M-46 4q46 22 92 0" stroke="#fff" stroke-width="5" fill="none"/>'
furniture = dict(
    title=dict(text='祝融市地铁运营线路图', x=1740, y=290, size=196, spacing=18, sub='Zhurong City Metro System Map · Mars', subSize=96, subY=408, subSpacing=3),
    compass=dict(x=3807, y=600, size=112),
    legend=dict(x=3640, y=700, w=334, headH=117, logo=LOGO, brand='祝融地铁', brandSub='ZHURONG METRO', title='运营线路图', titleSub='System Map',
                linesTitle='地铁线路号', keyTitle='图标', titleSize=45,
                key=[dict(kind='stop', text='车站'), dict(kind='interchange', text='换乘站'), dict(kind='hub', text='换乘枢纽'), dict(kind='urban', text='市区线路'),
                     dict(kind='suburban', text='市域线路'), dict(kind='icons', icons=['rocket', 'airport', 'dome'], text='航天港/机场/\n穹顶中心'),
                     dict(kind='swatch', fill='#f6e1d3', stroke='#e9bfa5', text='陨石坑/峡谷'), dict(kind='swatch', fill='#dff0f8', text='冰湖/冰原'), dict(kind='swatch', fill='#fbeede', stroke='#eccfb0', text='沙丘')]),
    notes=[dict(x=250, y=3590, size=20, text='虚构地图 · 火星乌托邦平原「祝融市」· 南京地铁风格 · 火星历 M-78 年版')])
B.dump(os.path.join(os.path.dirname(__file__), '..', 'mars.json'), dict(name='祝融市地铁运营线路图（火星）', width=W, height=H), terrain, furniture, N)
