"""共用引擎把海和陆地画在山的上面，山只好摆完站名之后补。位置在 design.py 的 FUJI、RANGES。"""
import os
from japan import design as D
from lib.paths import MAPS, load, save

if __name__ == '__main__':
    f = os.path.join(MAPS, 'japan.json'); M = load(f); s = M['stations']['丰桥']; dx, dy = s['x'] - D.FIX['丰桥'][0], s['y'] - D.FIX['丰桥'][1]
    x, y, k = D.FUJI; x += dx; y += dy; g = lambda t: ' '.join(f'{(v * k + (x, y)[i % 2]):.1f}' for i, v in enumerate(t))
    p = lambda c, *t: c + g(t)
    body = p('M', -150, 0) + p('C', -95, -22, -48, -66, -22, -112) + p('L', 22, -112) + p('C', 48, -66, 95, -22, 150, 0) + 'Z'
    snow = p('M', -22, -112) + p('L', 22, -112) + p('C', 30, -98, 37, -87, 45, -77) + p('L', 29, -84, 16, -68, 0, -83, -16, -68, -29, -84, -45, -77) + p('C', -37, -87, -30, -98, -22, -112) + 'Z'
    text = lambda t, yy, z: dict(type='area', rect=[0, 0, 0, 0], fill='none', label=dict(text=t, x=round(x, 1), y=round(y + yy, 1), size=z, spacing=z * .3, color='#ffffff', knockout=False))
    M['terrain'] = [t for t in M['terrain'] if not t.get('fuji')] + [dict(type='area', d=body, fill='#8fb3d4', fuji=True), dict(type='area', d=snow, fill='#ffffff', stroke='#86abce', strokeWidth=2.4, fuji=True), dict(text('富士山', -16 * k, 20), fuji=True)]
    for t, x, y, ps in D.RANGES:                                   # 每座山脉的山脊各画各的
        x += dx; y += dy; q = 'M' + 'L'.join(f'{x + u:.1f} {y + v:.1f}' for u, v in ps) + 'Z'
        M['terrain'] += [dict(type='area', d=q, fill='#c8dae8', fuji=True), dict(text(t, 24, 17), fuji=True)]; M['terrain'][-1]['label']['color'] = '#6d92ad'
    save(f, M)
