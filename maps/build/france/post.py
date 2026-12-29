"""共用引擎把海和陆地画在山的上面，山只好摆完站名之后补（design.py 的 RANGES）。另外补三样引擎没有的：国境和国名（BORDERS、COUNTRIES），同色交叉处的白边（OVER），卡尔斯鲁厄两个箭头错开。"""
import math, os
from france import design as D
from lib.paths import MAPS, load, save

if __name__ == '__main__':
    f = os.path.join(MAPS, 'france.json'); M = load(f); s = M['stations']['阿拉斯']; dx, dy = s['x'] - D.FIX['阿拉斯'][0], s['y'] - D.FIX['阿拉斯'][1]
    M['terrain'] = [t for t in M['terrain'] if not t.get('range')]
    for ps in D.BORDERS: M['terrain'].append(dict(type='area', points=[[round(x + dx, 1), round(y + dy, 1)] for x, y in ps], closed=False, r=14, fill='none', stroke='#b9c1ca', strokeWidth=3, dash='14 10', range=True))
    for t, x, y, z in D.COUNTRIES: M['terrain'].append(dict(type='area', rect=[0, 0, 0, 0], fill='none', range=True, label=dict(text=t, x=round(x + dx, 1), y=round(y + dy, 1), size=z, spacing=z * .4, color='#b0b8c1', knockout=False)))
    for t, x, y, ps in D.RANGES:
        x += dx; y += dy
        M['terrain'] += [dict(type='area', d='M' + 'L'.join(f'{x + u:.1f} {y + v:.1f}' for u, v in ps) + 'Z', fill='#d3ecd8', range=True),
                         dict(type='area', rect=[0, 0, 0, 0], fill='none', range=True, label=dict(text=t, x=round(x, 1), y=round(y + 28, 1), size=20, spacing=6, color='#5fae7c', knockout=False))]
    L = {l['id']: l for l in M['lines']}; M['lines'] = [l for l in M['lines'] if not l['id'].startswith('_over')]
    for i, (l, (x, y), (u, v)) in enumerate(D.OVER):
        z = L[l].get('z', 0); q = [[x + dx + 13 * t * u, y + dy + 13 * t * v] for t in (-1, 1)]
        if z == 0: L[l]['z'] = .6                                  # 条纹压条纹：白边在下面那条之上，自己再压住白边
        M['lines'].append(dict(id=f'_over{i}', name='', color='#ffffff', width=24, z=.5, path=[[round(c, 1) for c in p] for p in q], badges=[], hideInLegend=True))
    a = min((a for a in M['arrows'] if a['color'] == L['ESc8']['color'] and a['dx'] > .5 and a['dy'] < -.5), key=lambda a: math.dist((a['x'], a['y']), L['ESc8']['path'][-1])); end = L['ESc8']['path'][-1]
    if not a.get('out'): a.update(x=a['x'] + 24, y=a['y'] - 24, out=True); end[0] += 24; end[1] -= 24
    save(f, M)
