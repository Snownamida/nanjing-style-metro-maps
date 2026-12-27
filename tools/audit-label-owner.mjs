#!/usr/bin/env node
// 站名归属自检：站名和自己的站之间隔着一条线，或离别的站比离自己的站还近，读者就会认错站。
// 用法: node tools/audit-label-owner.mjs maps/paris.json
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const MetroMap = createRequire(import.meta.url)('../src/metromap.js');
const { model } = MetroMap.render(JSON.parse(readFileSync(process.argv[2], 'utf8')), { withModel: true });
const st = Object.values(model.stations).filter((s) => s.x != null && s._label);
const near = (r, p) => [Math.max(r.x0, Math.min(p.x, r.x1)), Math.max(r.y0, Math.min(p.y, r.y1))];
const gap = (r, p) => { const q = near(r, p); return Math.hypot(q[0] - p.x, q[1] - p.y); };
const o = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
const cross = (a, b, c, d) => o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0;
const behind = [], closer = [], far = [];
for (const s of st) {
  const r = s._label, g = gap(r, s), q = near(r, s), nm = s.name.replace(/\n/g, '');
  const L = Math.hypot(q[0] - s.x, q[1] - s.y) || 1, R = Math.min(L, s.kind === 'interchange' ? Math.max(s.w || 0, s.h || 0, 24) / 2 + 5 : s.kind === 'hub' ? (s.r || 20) + 6 : 12), a = [s.x + ((q[0] - s.x) / L) * R, s.y + ((q[1] - s.y) / L) * R];   // 从站点符号边上出发，不算自己站上的线
  if (model.lines.some((l) => l.pts.some((p, i) => i && cross(a, q, [l.pts[i - 1].x, l.pts[i - 1].y], [p.x, p.y])))) behind.push(nm);
  const c = st.filter((t) => t !== s).map((t) => [gap(r, t), t]).sort((x, y) => x[0] - y[0])[0];
  if (c[0] < g) closer.push(`${nm}→${c[1].name.replace(/\n/g, '')}`);
  if (g > 60) far.push(nm);
}
console.log(`隔着线 ${behind.length}：${behind.join(' ')}\n离别的站更近 ${closer.length}：${closer.join(' ')}\n离自己的站超过 60px ${far.length}：${far.join(' ')}`);
