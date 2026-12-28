"""巴黎全图：站名摆完之后，按 labels.py 的 NUDGE 再挪几个像素。"""
import os
from lib.paths import MAPS, load, save
from paris_full.labels import NUDGE
M = os.path.join(MAPS, 'paris-full.json'); m = load(M)
for k, (dx, dy) in NUDGE.items():
    for f in ('label', 'pin'):
        s = m['stations'][k].get(f)
        if isinstance(s, dict) and 'dx' in s: s['dx'] = round(s['dx'] + dx, 1); s['dy'] = round(s['dy'] + dy, 1)
save(M, m)
