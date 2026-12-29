#!/usr/bin/env python3
"""osm.py fetch 之后补站：python3 reference/chengdu/fix.py [目录，默认本目录]。可以重复跑，已有的站不再加。

OpenStreetMap 的线路关系里有七站取不到：
  · 30 号线（关系 19970754）六站只挂了车站点，没有写 stop，fetch 只认 stop
  · 10 号线（关系 7913594、8298253）漏了高升桥，它只在小交路关系 11807052 里
坐标取自下面列的 OSM 点（2026-12-29），六站是车站点，不是站台点。
"""
import json, math, os, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sources.json')))['chengdu']
(LO, LA), K = C['origin'], math.cos(math.radians(C['lat'])) * 111320
ADD = [      # 线、接在哪站之后、站名、英文、纬度、经度、OSM 点
    ('30', '珠江路', '大同', 'Datong', 30.5752522, 104.0146206, 13380485925),
    ('30', '大同', '石羊东', 'Shiyangdong', 30.586455, 104.0306541, 13380485924),
    ('30', '石羊东', '新园大道', 'Xinyuan Avenue', 30.5904794, 104.0372783, 13380485923),
    ('30', '市一医院', '益州大道', 'Yizhou Avenue', 30.5910484, 104.0579647, 13380485921),
    ('30', '益州大道', '金融城北', 'Financial City North', 30.5910068, 104.0672093, 13380485918),
    ('30', '金融城北', '府城桥', 'Fucheng Bridge', 30.5912769, 104.0731875, 13380485910),
    ('10', '武侯祠', '高升桥', 'Gaoshengqiao', 30.6446246, 104.0394314, 13146678253),
]
p = os.path.join(D, 'net.json'); net = json.load(open(p))
for l, after, q, en, la, lo, _ in ADD:
    s = net['lines'][l]
    if q in s: continue
    s.insert(s.index(after) + 1, q); x, y = round((lo - LO) * K, 1), round((LA - la) * 111320, 1)
    if q in net['pos']: a, b = net['pos'][q]; n = sum(q in v for v in net['lines'].values()) - 1; x, y = round((a * n + x) / (n + 1), 1), round((b * n + y) / (n + 1), 1)      # 换乘站：和别的线的站台平均
    net['pos'][q] = [x, y]; net['en'].setdefault(q, en)
json.dump(net, open(p, 'w'), ensure_ascii=False); print(len(net['lines']), '个键', len(net['pos']), '站')
