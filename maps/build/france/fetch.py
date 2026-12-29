"""从 SNCF 公开的时刻表（GTFS）整理法国高铁图的数据，写出 reference/france/net.json 和 services.json。

下载：https://eu.ftp.opendatasoft.com/sncf/plandata/Export_OpenData_SNCF_GTFS_NewTripId.zip
解压到任意目录，再运行：
  PYTHONPATH=maps/build python3 -m france.fetch <解压目录> <起始日 YYYYMMDD> <天数>

只取 TGV INOUI、OUIGO、Lyria、ICE 四种车。两个车次重联、同一时刻同一站的，只算一趟；往返合在一起数。
services.json 是 [[组, [经过的站], 趟数], ...]，组是北部、东部……跨区（怎么分见 group）。
"""
import csv, datetime, math, os, re, sys
from collections import Counter, defaultdict
from france.lines import LINES, SAME, STATIONS
from lib.paths import REF, save

KINDS = ('TGV INOUI', 'OUIGO', 'Lyria', 'ICE')
PARIS = {'87271007': 'NO', '87113001': 'ES', '87391003': 'MP', '87391102': 'MP', '87686006': 'GL'}
UIC = {u: k for k, (_, u) in STATIONS.items()}
LAT0, LON0 = 48.8566, 2.3522


def group(seq):
    """车次归到哪种颜色：先看从巴黎哪座车站出发，再看去向"""
    g = next((PARIS[u] for u in seq if u in PARIS), 'DI')
    at = [UIC.get(SAME.get(u, u), '') for u in seq]
    has = lambda t: any(k in at for k in t.split())
    if g == 'MP':
        if has('雷恩 拉瓦勒 瓦讷 圣布里厄 勒东'): return 'BZ'
        return 'LO' if has('昂热 南特 萨布莱') else 'AQ'
    if g == 'GL':
        if has('第戎 蒙巴尔 贝桑松TGV 贝桑松维奥特 贝尔福-蒙贝利亚尔TGV 米卢斯 多勒'): return 'RR'
        if has('布雷斯地区布尔格 贝勒加德 尚贝里 格勒诺布尔 阿尔贝维尔 阿讷西 莫达讷 日内瓦 圣阿夫尔 阿讷马斯'): return 'AL'
        if has('瓦朗斯TGV 瓦朗斯 阿维尼翁TGV 普罗旺斯艾克斯TGV 马赛圣夏尔 蒙彼利埃圣罗克 蒙彼利埃南法 尼姆 尼姆加尔桥 土伦'): return 'ME'
        return 'LY'
    return g


def main(src, start, days):
    d0 = datetime.date(int(start[:4]), int(start[4:6]), int(start[6:]))
    span = {(d0 + datetime.timedelta(i)).strftime('%Y%m%d'): 1 for i in range(int(days))}
    rows = lambda f: csv.DictReader(open(os.path.join(src, f), encoding='utf-8-sig'))
    run = defaultdict(list)
    for r in rows('calendar_dates.txt'):
        if r['date'] in span: run[r['service_id']].append(r['date'])
    svc = {r['trip_id']: r['service_id'] for r in rows('trips.txt')}
    pos = {}
    for r in rows('stops.txt'):
        u = r['stop_id'].split('-')[-1].replace('StopArea:OCE', '')
        if u in UIC: pos[UIC[u]] = [round((float(r['stop_lon']) - LON0) * 111320 * math.cos(math.radians(46.8))), round((LAT0 - float(r['stop_lat'])) * 111200)]
    trip = defaultdict(list)
    for r in rows('stop_times.txt'):
        m = re.match(r'StopPoint:OCE(.*)-(\d+)$', r['stop_id'])
        if m and m[1] in KINDS: trip[r['trip_id']].append((int(r['stop_sequence']), m[2], r['departure_time']))
    seen, out, other = {}, Counter(), Counter()
    for t, s in trip.items():
        s.sort()
        u = [x[1] for x in s]
        for day in run[svc[t]]:
            key = (day, tuple(u), s[0][2])
            if key in seen: continue
            seen[key] = 1
            v = u if u[0] < u[-1] else u[::-1]
            names = tuple(UIC[SAME.get(x, x)] for x in v if SAME.get(x, x) in UIC)
            out[(group(u), names)] += 1
            for x in v:
                if SAME.get(x, x) not in UIC: other[x] += 1
    miss = [k for k in STATIONS if k not in pos]
    if miss: print('时刻表里没有坐标：', ' '.join(miss))
    print('图上没有的站（趟数）：', ' '.join(f'{u}:{n}' for u, n in other.most_common()))
    save(os.path.join(REF, 'france', 'net.json'), dict(lines=LINES, pos=pos, en={k: f for k, (f, _) in STATIONS.items()}))
    save(os.path.join(REF, 'france', 'services.json'), dict(start=start, days=int(days), runs=[[g, list(s), n] for (g, s), n in sorted(out.items(), key=lambda q: (-q[1], q[0]))]))
    print(len(pos), '站', len(out), '种走法', sum(out.values()), '趟')


if __name__ == '__main__': main(*sys.argv[1:])
