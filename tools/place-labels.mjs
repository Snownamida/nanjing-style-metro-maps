#!/usr/bin/env node
// 站名摆放后处理：渲染器的自动摆放只有“八个方位 × 三档距离”，斜线密集处常常没有合适的位置。
// 这里对每个真正压到东西的站名，在站点周围细密地试位置（6px 一格），用真实的线段、站点符号、徽标、其他站名做碰撞检测，
// 取离站点最近的无碰撞位置，写回 JSON（label: {dx, dy, anchor}）。
// 用法: node tools/place-labels.mjs maps/paris.json [--dry]
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const MetroMap = require(path.join(path.dirname(fileURLToPath(import.meta.url)), '../src/metromap.js'));
const file = process.argv[2], dry = process.argv.includes('--dry');
const map = JSON.parse(readFileSync(file, 'utf8'));
const PAD = 3, STEP = 6, REACH = 170, MAXGAP = +(process.argv.find((a) => a.startsWith('--gap=')) || '--gap=95').slice(6);   // 站名离站点最远多少

function build() {
  const { model } = MetroMap.render(JSON.parse(JSON.stringify(map)), { withModel: true });
  const th = model.theme, segs = [];
  for (const L of model.lines) for (let i = 0; i + 1 < L.pts.length; i++) segs.push([L.pts[i].x, L.pts[i].y, L.pts[i + 1].x, L.pts[i + 1].y, (L.width || th.lineWidth) / 2]);
  const st = Object.values(model.stations).filter((s) => s.x != null).map((s) => {
    let rx = 7.5, ry = 7.5;
    if (s.kind === 'hub') rx = ry = (s.r || th.hub.r) + th.hub.stroke + 1;
    else if (s.kind === 'interchange') {
      const a = (s.w || th.interchange.w) / 2 + 3, b = (s.h || th.interchange.h) / 2 + 3, t = ((s._angle != null ? s._angle : s.angle || 0) * Math.PI) / 180;
      rx = Math.abs(a * Math.cos(t)) + Math.abs(b * Math.sin(t)); ry = Math.abs(a * Math.sin(t)) + Math.abs(b * Math.cos(t));
    } else if (s.kind === 'terminal') rx = ry = 10;
    return { id: s.id, x: s.x, y: s.y, rx, ry, lab: s._label ? { x0: s._label.x0, y0: s._label.y0, x1: s._label.x1, y1: s._label.y1, w: s._label.m.w, h: s._label.m.h } : null, icons: !!(s.icons && s.icons.length), fixed: !!(s.label && s.label.dx != null) };
  });
  const badges = (model.badges || []).filter((b) => b && b.x0 != null).map((b) => ({ x0: b.x0, y0: b.y0, x1: b.x1, y1: b.y1 }));
  for (const t of map.terrain || []) {                 // 河名、森林名也算障碍，站名不要压上去
    const lb = t.label; if (!lb || lb.x == null) continue;
    const size = lb.size || 28, sp = lb.spacing == null ? size * 0.35 : lb.spacing, n = [...String(lb.text)].length, len = n * size + (n - 1) * sp;
    if (lb.vertical) badges.push({ x0: lb.x - size / 2, y0: lb.y, x1: lb.x + size / 2, y1: lb.y + len });
    else if (lb.rotate) { const h = len / 2 * 0.71 + size / 2; badges.push({ x0: lb.x - h, y0: lb.y - h, x1: lb.x + h, y1: lb.y + h }); }
    else badges.push({ x0: lb.x - len / 2, y0: lb.y - size / 2, x1: lb.x + len / 2, y1: lb.y + size / 2 });
  }
  const lb = model.legendBox ? { x0: model.legendBox.x - 10, y0: model.legendBox.y - 160, x1: model.legendBox.x + model.legendBox.w + 10, y1: model.legendBox.y + model.legendBox.h + 10 } : null;
  return { model, segs, st, badges, lb };
}
const rectHit = (a, b, g = 0) => a.x0 < b.x1 + g && a.x1 > b.x0 - g && a.y0 < b.y1 + g && a.y1 > b.y0 - g;
function segRect(s, r, pad) {                       // 线段（半宽 s[4]）是否碰到矩形（外扩 pad）
  const e = s[4] + pad, x0 = r.x0 - e, x1 = r.x1 + e, y0 = r.y0 - e, y1 = r.y1 + e;
  if (Math.max(s[0], s[2]) < x0 || Math.min(s[0], s[2]) > x1 || Math.max(s[1], s[3]) < y0 || Math.min(s[1], s[3]) > y1) return false;
  let t0 = 0, t1 = 1; const dx = s[2] - s[0], dy = s[3] - s[1];
  for (const [p, q] of [[-dx, s[0] - x0], [dx, x1 - s[0]], [-dy, s[1] - y0], [dy, y1 - s[1]]]) {
    if (Math.abs(p) < 1e-9) { if (q < 0) return false; continue; }
    const r_ = q / p; if (p < 0) { if (r_ > t1) return false; if (r_ > t0) t0 = r_; } else { if (r_ < t0) return false; if (r_ < t1) t1 = r_; }
  }
  return true;
}
function collide(D, self, r) {
  if (r.x0 < 6 || r.y0 < 6 || r.x1 > D.model.width - 6 || r.y1 > D.model.height - 6) return 'edge';
  if (D.lb && rectHit(r, D.lb)) return 'legend';
  for (const s of D.segs) if (segRect(s, r, PAD)) return 'line';
  for (const o of D.st) {
    if (rectHit(r, { x0: o.x - o.rx, y0: o.y - o.ry, x1: o.x + o.rx, y1: o.y + o.ry }, o === self ? 1 : PAD)) return 'station';
    if (o !== self && o.lab && rectHit(r, o.lab, PAD + 1)) return 'label';
  }
  for (const b of D.badges) if (rectHit(r, b, PAD)) return 'badge';
  return null;
}
let D = build();
if (process.argv.includes('--rewrap')) {          // 还压线的折行站名：改成不折行（矮而宽）再试一次
  for (const s of D.st.filter((s) => s.lab && !s.icons && collide(D, s, s.lab))) {
    const st = map.stations[s.id]; if (!/[-–·]/.test(st.name || '') || (st.label && st.label.wrap === false)) continue;
    st.label = { wrap: false };
  }
  D = build();
}
const before = D.st.filter((s) => s.lab && !s.icons && collide(D, s, s.lab));
let fixedN = 0; const failed = [];
for (const s0 of before.sort((a, b) => a.y - b.y || a.x - b.x)) {
  const s = D.st.find((o) => o.id === s0.id); if (!collide(D, s, s.lab)) continue;
  const w = s.lab.w, h = s.lab.h; let best = null;
  for (let x0 = s.x - REACH - w; x0 <= s.x + REACH; x0 += STEP) {
    for (let y0 = s.y - REACH - h; y0 <= s.y + REACH; y0 += STEP) {
      const r = { x0, y0, x1: x0 + w, y1: y0 + h };
      const cx = Math.max(r.x0, Math.min(s.x, r.x1)), cy = Math.max(r.y0, Math.min(s.y, r.y1));     // 矩形上离站点最近的点
      const gap = Math.hypot(cx - s.x, cy - s.y); if (gap < Math.min(s.rx, s.ry) + 3) continue;
      // 代价：离站点近优先；主名那一行尽量和站点齐平或正上/正下，避免斜着悬在远处
      const cost = gap + 0.25 * Math.min(Math.abs((r.y0 + 10) - s.y), Math.abs((r.x0 + r.x1) / 2 - s.x));
      if (best && cost >= best.cost) continue;
      if (collide(D, s, r)) continue;
      best = { cost, r, gap };
    }
  }
  if (!best || best.gap > MAXGAP) { failed.push(s.id); continue; }
  s.lab = Object.assign(s.lab, best.r); fixedN++;
  map.stations[s.id].label = Object.assign(map.stations[s.id].label && map.stations[s.id].label.wrap === false ? { wrap: false } : {}, { dx: +(best.r.x0 - s.x).toFixed(1), dy: +(best.r.y0 - s.y).toFixed(1), anchor: 'start' });
}
D = build(); let after = D.st.filter((s) => s.lab && !s.icons && collide(D, s, s.lab));
if (process.argv.includes('--halo')) {            // 剩下躲不开线的：垫白边，保证读得清
  for (const s of after) if (collide(D, s, s.lab) === 'line') map.stations[s.id].label = Object.assign({}, map.stations[s.id].label, { halo: true });
}
if (!dry) writeFileSync(file, JSON.stringify(map, null, 1));
console.log(`站名碰撞 ${before.length} 处 → 重新摆放 ${fixedN} 处，仍碰撞 ${after.length} 处：${after.map((s) => D.model.stations[s.id].name.replace(/\n/g, '') + '(' + collide(D, s, s.lab) + ')').join('  ')}`);
