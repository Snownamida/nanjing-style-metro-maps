// 车站落在带圆角的拐点上时，把站点挪到圆弧中点（线形不变：路径项用 dx/dy 指回原来的折线顶点）
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const MetroMap = require(path.join(path.dirname(fileURLToPath(import.meta.url)), '../src/metromap.js'));
const file = process.argv[2];
const map = JSON.parse(readFileSync(file, 'utf8'));
const { model } = MetroMap.render(JSON.parse(JSON.stringify(map)), { withModel: true });
const shift = {};
for (const L of model.lines) {
  const P = L.pts;
  for (let i = 1; i + 1 < P.length; i++) {
    const p = P[i]; if (!p.s || !p.r) continue;
    const st = model.stations[p.s]; if (st.lines.length !== 1) continue;
    const u = [P[i - 1].x - p.x, P[i - 1].y - p.y], v = [P[i + 1].x - p.x, P[i + 1].y - p.y];
    const lu = Math.hypot(...u), lv = Math.hypot(...v); if (lu < 1 || lv < 1) continue;
    const a = [u[0] / lu, u[1] / lu], b = [v[0] / lv, v[1] / lv];
    const inner = Math.acos(Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1])));      // 两臂夹角
    if (inner > Math.PI - 0.05) continue;
    const half = inner / 2, r = Math.min(p.r, Math.tan(half) * Math.min(lu, lv) / 2);   // 圆角半径不超过两臂的一半
    const d = r / Math.sin(half) - r;                                                    // 顶点到圆弧中点的距离
    const bis = [a[0] + b[0], a[1] + b[1]], lb = Math.hypot(...bis);
    shift[p.s] = [bis[0] / lb * d, bis[1] / lb * d];
  }
}
const fix = (it) => {
  const id = typeof it === 'string' ? it : it && !Array.isArray(it) ? it.s : null;
  if (!id || !shift[id]) return it;
  const o = typeof it === 'string' ? { s: it } : Object.assign({}, it);
  o.dx = +((o.dx || 0) - shift[id][0]).toFixed(2); o.dy = +((o.dy || 0) - shift[id][1]).toFixed(2); return o;
};
for (const L of map.lines) { L.path = L.path.map(fix); if (L.branches) L.branches = L.branches.map((b) => (Array.isArray(b) ? b.map(fix) : Object.assign(b, { path: b.path.map(fix) }))); }
for (const [id, s] of Object.entries(shift)) { const st = map.stations[id], m = model.stations[id]; st.x = +(m.x + s[0]).toFixed(2); st.y = +(m.y + s[1]).toFixed(2); }
writeFileSync(file, JSON.stringify(map, null, 1));
console.log('挪到圆弧上的车站', Object.keys(shift).length, '个，最大位移', Math.max(0, ...Object.values(shift).map((s) => Math.hypot(...s))).toFixed(1), 'px');
