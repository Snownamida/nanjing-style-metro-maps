#!/usr/bin/env node
// 换乘站自检：每条经过换乘站的线，在该站的通过点都必须落在胶囊（或枢纽圆）里面，线的两侧边缘也要被罩住；不停的线不能碰到换乘符号。
// 用法: node tools/check-capsules.mjs maps/paris.json
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const MetroMap = require(path.join(path.dirname(fileURLToPath(import.meta.url)), '../src/metromap.js'));
for (const file of process.argv.slice(2)) {
  const map = JSON.parse(readFileSync(file, 'utf8'));
  const { model } = MetroMap.render(map, { withModel: true });
  const th = model.theme; let bad = 0, n = 0;
  for (const s of Object.values(model.stations)) {
    if (s.kind !== 'interchange' && s.kind !== 'hub') continue;
    n++;
    const pts = [];
    for (const L of model.lines) for (const p of L.pts) if (p.s === s.id) pts.push({ x: p.x, y: p.y, line: L.id, hw: L.width / 2 });
    let ang = s.angle;
    if (ang == null) ang = s._angle == null ? 0 : s._angle;
    const a = ang * Math.PI / 180, ux = Math.cos(a), uy = Math.sin(a);
    const w = s.w || th.interchange.w, h = s.h || th.interchange.h, sw = th.interchange.stroke;
    for (const p of pts) {
      const dx = p.x - s.x, dy = p.y - s.y;
      let slack;
      if (s.kind === 'hub') slack = (s.r || th.hub.r) + th.hub.stroke - Math.hypot(dx, dy) - p.hw;
      else {
        const along = Math.abs(dx * ux + dy * uy), across = Math.abs(-dx * uy + dy * ux);
        // 线若与胶囊长轴垂直穿过：沿轴方向要留出半个线宽；若平行穿过：横向要留出
        slack = Math.min(w / 2 + sw - along - p.hw * 0.999, h / 2 + sw + p.hw - across);
      }
      if (slack < -0.6) { bad++; console.log(`  ⚠ ${s.name} (${s.id})：${p.line} 号线露出胶囊 ${(-slack).toFixed(1)} px`); }
    }
  }
  // 反过来：不停这一站的线压到、或几乎碰到换乘符号，会被读成停站
  const seg = (p, a, b) => { const vx = b.x - a.x, vy = b.y - a.y, l = vx * vx + vy * vy, k = l ? Math.max(0, Math.min(1, ((p[0] - a.x) * vx + (p[1] - a.y) * vy) / l)) : 0; return Math.hypot(p[0] - a.x - vx * k, p[1] - a.y - vy * k); };
  const joined = (id, L) => (map.transfers || []).some((t) => (t.joint || t.dots) && ((t.from === id && L.pts.some((p) => p.s === t.to)) || (t.to === id && L.pts.some((p) => p.s === t.from))));
  for (const s of Object.values(model.stations)) {
    if (s.kind !== 'interchange' && s.kind !== 'hub') continue;
    const a = (s.angle ?? s._angle ?? 0) * Math.PI / 180, w = (s.w || th.interchange.w) / 2, h = (s.h || th.interchange.h) / 2, spine = s.kind === 'hub' ? [0] : [-1, -0.5, 0, 0.5, 1].map((k) => k * (w - h)), r = s.kind === 'hub' ? (s.r || th.hub.r) + th.hub.stroke : h + th.interchange.stroke;
    const same = Object.values(model.stations).filter((q) => q !== s && Math.hypot(q.x - s.x, q.y - s.y) < r + 4).map((q) => q.id);      // 几个站合成一个换乘点的
    for (const L of model.lines) {
      if (L.pts.some((p) => p.s === s.id || same.includes(p.s)) || joined(s.id, L)) continue;
      let g = 1e9; for (let i = 1; i < L.pts.length; i++) for (const k of spine) g = Math.min(g, seg([s.x + k * Math.cos(a), s.y + k * Math.sin(a)], L.pts[i - 1], L.pts[i]) - r - L.width / 2);
      if (g < 5) console.log(`  ⚠ ${s.name.replace(/\n/g, '')}：不停的 ${L.id} 线离换乘符号只有 ${g.toFixed(1)} px`);
    }
  }
  console.log(`${path.basename(file)}: 换乘站 ${n} 个，线路露出胶囊 ${bad} 处`);
}
