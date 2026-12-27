import sys, math, json, collections
sys.path.insert(0, '.')
from svgpaths import load, length
SRC = '/tmp/scratch/refs/ratp.svg'
P = load(SRC)
COL = {'fcc907': ['1'], '196abd': ['2'], '8f9828': ['3'], 'bb2e9e': ['4'], 'f57f3a': ['5'], '75cd89': ['6', '7bis'], 'f688b5': ['7'], 'c797d2': ['8'],
       'c4cc15': ['9'], 'dbac27': ['10'], '835d2e': ['11'], '0d8c5d': ['12'], '8fdade': ['13', '3bis'], '5e2590': ['14']}
hexc = lambda c: '%02x%02x%02x' % c
def bbox(s): xs = [q[0] for q in s]; ys = [q[1] for q in s]; return min(xs), min(ys), max(xs), max(ys)
lines = collections.defaultdict(list)
for p in P:
    if p['stroke'] and hexc(p['stroke']) in COL and 2.5 < p['width'] < 2.8:
        for s in p['subs']:
            if length(s) > 1: lines[hexc(p['stroke'])].append(s)
for c, subs in lines.items():
    print(COL[c], len(subs), 'subpaths', [round(length(s)) for s in subs], 'ends', [(round(s[0][0]), round(s[0][1]), round(s[-1][0]), round(s[-1][1])) for s in subs])
# markers
col_marks = collections.Counter(); white = []
for p in P:
    for s in p['subs']:
        x0, y0, x1, y1 = bbox(s); w, h = x1 - x0, y1 - y0
        if len(s) > 6 and abs(w - h) < 0.4 and 5.0 < w < 6.3 and p['fill'] and not p['stroke']:
            f = hexc(p['fill'])
            if f in COL: col_marks[f] += 1
            elif f == 'ffffff': white.append(((x0 + x1) / 2, (y0 + y1) / 2))
print('colour stop marks', {COL[k][0]: v for k, v in col_marks.items()}, 'white', len(white))
