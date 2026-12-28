"""核对成图：站序、线与线的交叉、过河，是否和 OpenStreetMap 上的位置一致。"""
import json, math, os
from lib import checks; from beijing import design as D
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(H, '..', '..', 'reference', 'beijing')
N = json.load(open(os.path.join(REF, 'stations.json'))); M = json.load(open(os.path.join(H, '..', 'beijing.json')))
# 查过的误报
KNOWN = {'站序不同 首都机场': '两座航站楼之间是单向环，路径写法和站序不同', '新发地': '19 号线和大兴机场线：站点直连造成的假交叉', '北运河东': '河道数据到运河商务区为止，图上接着画的是北运河', '芙蓉西路': '同上'}
report = checks.Report(KNOWN)
S = M['stations']; pos = N['pos']; L = N['lines']


def pairs(v):
    return {frozenset(x) for x in zip(v, v[1:])}


for ln in M['lines']:
    drawn = [q if isinstance(q, str) else q.get('s') for q in ln['path'] if not isinstance(q, list)]
    want = L[ln['id']]
    diff = frozenset(want) ^ frozenset(drawn)
    if diff: report('站不一致', ln['id'], diff)
    d2 = pairs(want) ^ pairs(drawn)
    if d2: report('站序不同', ln['id'], [tuple(x) for x in d2][:6])


ed = {e: l for e, l in checks.owners(L).items() if all(k in pos for k in e)}


def map_xy(k): return S[k]['x'], S[k]['y']


R = json.load(open(os.path.join(REF, 'osm_rivers.json')))
sx = map_xy('西直门')[0] - D.FIX['西直门'][0]; sy = map_xy('西直门')[1] - D.FIX['西直门'][1]
checks.compare(ed, pos.get, map_xy, [(n, R[n], [[(x + sx, y + sy) for x, y in ln]]) for n, _, ln in D.RIVERS], report)
