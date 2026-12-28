#!/usr/bin/env node
// 站名全局摆放：所有站一起选位置，而不是一个个贪心地挪。
// 首要条件是“归属”——站名挨着自己的站，中间不隔别的线，也不比离自己的站更靠近别的站；其次才是不压线、不压河。
// 用法: node tools/assign-labels.mjs maps/paris.json [--dry]
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const MetroMap = createRequire(import.meta.url)('../src/metromap.js');
const file = process.argv[2], map = JSON.parse(readFileSync(file, 'utf8'));
for (const s of Object.values(map.stations)) { delete s.label; if (s.pin && s.pin.sx) s.label = { sx: s.pin.sx }; }
const render = (wrap) => { const m = JSON.parse(JSON.stringify(map)); if (!wrap) for (const s of Object.values(m.stations)) s.label = { ...s.label, wrap: false }; return MetroMap.render(m, { withModel: true }).model; };
const A = render(true), B = render(false), th = A.theme;
const segs = A.lines.flatMap((L) => L.pts.slice(1).map((p, i) => [L.pts[i].x, L.pts[i].y, p.x, p.y, (L.width || th.lineWidth) / 2]));
const st = Object.values(A.stations).filter((s) => s.x != null && s._label);
const water = (map.terrain || []).filter((t) => t.type === 'water' && t.polygons).flatMap((t) => t.polygons);
const badges = (A.badges || []).filter((b) => b && b.x0 != null).map((b) => ({ x0: b.x0, y0: b.y0, x1: b.x1, y1: b.y1 }));
for (const t of map.terrain || []) {
  const lb = t.label; if (!lb || lb.x == null) continue;
  const n = [...lb.text].length, z = lb.size || 28, len = n * z + (n - 1) * (lb.spacing ?? z * 0.35), h = len / 2;
  if (lb.vertical) badges.push({ x0: lb.x - z / 2, y0: lb.y, x1: lb.x + z / 2, y1: lb.y + len });
  else { const k = lb.rotate ? h * 0.71 + z / 2 : z / 2, kx = lb.rotate ? k : h; badges.push({ x0: lb.x - kx, y0: lb.y - k, x1: lb.x + kx, y1: lb.y + k }); }
}
for (const s of st) if (s.icons && s.iconAt) badges.push({ x0: s.x + s.iconAt.dx, y0: s.y + s.iconAt.dy, x1: s.x + s.iconAt.dx + th.icon.size, y1: s.y + s.iconAt.dy + th.icon.size });
if (A.legendBox) { const l = A.legendBox; badges.push({ x0: l.x - 10, y0: l.y - 160, x1: l.x + l.w + 10, y1: l.y + l.h + 10 }); }
const ext = new Map(st.map((s) => {
  if (s.kind === 'hub') { const r = (s.r || th.hub.r) + th.hub.stroke; return [s, [r, r, r]]; }
  if (s.kind === 'interchange') { const a = (s.w || th.interchange.w) / 2 + 2, b = (s.h || th.interchange.h) / 2 + 2, t = ((s._angle ?? s.angle ?? 0) * Math.PI) / 180, c = Math.abs(Math.cos(t)), d = Math.abs(Math.sin(t)); return [s, [a * c + b * d, a * d + b * c, Math.max(a, b)]]; }
  const r = s.kind === 'terminal' ? 11 : 8; return [s, [r, r, r]];
}));
const hit = (a, b, g) => a.x0 < b.x1 + g && a.x1 > b.x0 - g && a.y0 < b.y1 + g && a.y1 > b.y0 - g;
function segRect(s, r, pad) {
  const e = s[4] + pad, dx = s[2] - s[0], dy = s[3] - s[1]; let t0 = 0, t1 = 1;
  for (const [p, q] of [[-dx, s[0] - r.x0 + e], [dx, r.x1 + e - s[0]], [-dy, s[1] - r.y0 + e], [dy, r.y1 + e - s[1]]]) {
    if (Math.abs(p) < 1e-9) { if (q < 0) return false; } else if (p < 0) t0 = Math.max(t0, q / p); else t1 = Math.min(t1, q / p);
  }
  return t0 <= t1;
}
const near = (r, p) => [Math.max(r.x0, Math.min(p.x, r.x1)), Math.max(r.y0, Math.min(p.y, r.y1))];
const boxGap = (r, s) => { const e = ext.get(s); return Math.hypot(Math.max(r.x0 - s.x - e[0], s.x - e[0] - r.x1, 0), Math.max(r.y0 - s.y - e[1], s.y - e[1] - r.y1, 0)); };
const o = (ax, ay, bx, by, cx, cy) => (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
const inPoly = (pg, x, y) => { let c = false; for (let i = 0, j = pg.length - 1; i < pg.length; j = i++) { const a = pg[i], b = pg[j]; if ((a[1] > y) !== (b[1] > y) && x < ((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
function crossesLine(s, r) {                     // 从站点符号边上到站名之间有没有隔着线
  const q = near(r, s), L = Math.hypot(q[0] - s.x, q[1] - s.y) || 1, k = Math.min(1, (ext.get(s)[2] + 3) / L), ax = s.x + (q[0] - s.x) * k, ay = s.y + (q[1] - s.y) * k;
  return segs.some((g) => o(ax, ay, q[0], q[1], g[0], g[1]) * o(ax, ay, q[0], q[1], g[2], g[3]) < 0 && o(g[0], g[1], g[2], g[3], ax, ay) * o(g[0], g[1], g[2], g[3], q[0], q[1]) < 0);
}
function candidates(s) {
  const pin = map.stations[s.id].pin;              // 手工定死的站名：只有这一个位置
  if (pin) {
    const vi = pin.wrap === false ? 1 : 0, m = [A, B][vi].stations[s.id]._label.m, iw = s.icons && s.icons.length && !s.iconAt ? s.icons.length * (th.icon.size + th.icon.gap) : 0;
    const x = s.x + pin.dx - (pin.anchor === 'end' ? m.w : pin.anchor === 'middle' ? m.w / 2 : 0), y0 = s.y + pin.dy;
    return [{ x0: x - iw, y0, x1: x + m.w, y1: y0 + m.h, c: 0, vi, iw, side: pin.anchor }];
  }
  const out = [], [rx, ry] = ext.get(s), R = 75;
  const segN = segs.filter((g) => segRect(g, { x0: s.x - 260, x1: s.x + 260, y0: s.y - 160, y1: s.y + 160 }, 0)), stN = st.filter((t) => t !== s && Math.abs(t.x - s.x) < 380 && Math.abs(t.y - s.y) < 260);
  for (const [vi, M] of [A, B].entries()) {
    const m = M.stations[s.id]._label.m; if (vi && !A.stations[s.id]._nameLines) continue;
    const iw = s.icons && s.icons.length && !s.iconAt ? s.icons.length * (th.icon.size + th.icon.gap) : 0, w = m.w + iw, h = m.h;
    const xs = new Set([s.x - w / 2, s.x + rx + 4, s.x - rx - 4 - w]), ys = new Set([s.y - h / 2, s.y + ry + 2, s.y - ry - 2 - h]);
    for (let x = s.x - R - w; x <= s.x + R; x += 5) xs.add(x); for (let y = s.y - R - h; y <= s.y + R; y += 5) ys.add(y);
    for (const x0 of xs) for (const y0 of ys) {
      const r = { x0, y0, x1: x0 + w, y1: y0 + h }, g = boxGap(r, s); if (g < 1 || g > 58) continue;
      if (r.x0 < 6 || r.y0 < 6 || r.x1 > A.width - 6 || r.y1 > A.height - 6 || badges.some((b) => hit(r, b, 3))) continue;
      let c = g + 0.02 * g * g + 0.2 * Math.min(Math.abs(y0 + h / 2 - s.y), Math.abs(x0 + w / 2 - s.x)) + vi * 22, bad = 0;
      for (const t of stN) { const d = boxGap(r, t); if (d < 2) { bad = 1; break; } if (d <= g) c += 60 + 2 * (g - d); else if (d < g + 10) c += 1.5 * (g + 10 - d); }
      if (bad) continue;
      for (const q of segN) if (segRect(q, r, 1)) c += 150; else if (segRect(q, r, 4)) c += 4;
      if (c < 400 && crossesLine(s, r)) c += 260;
      if (c < 400) { let k = 0; for (let i = 0; i < 5; i++) for (const y of [y0, y0 + h / 2, y0 + h]) if (water.some((pg) => inPoly(pg, x0 + (w * i) / 4, y))) k++; c += k; }
      const side = x0 >= s.x - 2 ? 'start' : r.x1 <= s.x + 2 ? 'end' : Math.abs(x0 + w / 2 - s.x) < 12 ? 'middle' : x0 + w / 2 > s.x ? 'start' : 'end';
      out.push({ ...r, c, vi, iw, side });
    }
  }
  return out.sort((a, b) => a.c - b.c).slice(0, 500);
}
const C = st.map(candidates), K = 700;
for (let i = st.length - 1; i >= 0; i--) if (!C[i].length) { console.log('  站名放不下，先用默认位置，要拉开站距：', st[i].name); st.splice(i, 1); C.splice(i, 1); }
const N = st.length;
const nb = st.map((s, i) => st.map((_, j) => j).filter((j) => j !== i && Math.abs(st[j].x - s.x) < 560 && Math.abs(st[j].y - s.y) < 340));
const pick = C.map(() => 0);
const single = (s) => s.lines.length === 1 && s.kind !== 'hub' && s.kind !== 'interchange', mate = st.map(() => []), at = new Map(st.map((s, i) => [s.id, i]));
for (const L of A.lines) for (let k = 0, p = null; k < L.pts.length; k++) {
  const i = at.get(L.pts[k].s); if (i == null) continue;
  if (p != null && p !== i && single(st[p]) && single(st[i])) {
    const dx = st[i].x - st[p].x, dy = st[i].y - st[p].y;
    if (Math.abs(dy) > 0.4 * Math.abs(dx)) { mate[p].push([i, dx, dy]); mate[i].push([p, dx, dy]); }
  }
  p = i;
}
const sideOf = (i, c, dx, dy) => Math.sign(dx * ((c.y0 + c.y1) / 2 - st[i].y) - dy * ((c.x0 + c.x1) / 2 - st[i].x));
const flip = (i, a, j, b) => { for (const [k, dx, dy] of mate[i]) if (k === j) return sideOf(i, a, dx, dy) === sideOf(j, b, dx, dy) ? 0 : 60; return 0; };
const conf = (a, b) => (hit(a, b, 3) ? K : hit(a, b, 7) ? 6 : 0);
const local = (i, k) => { let v = C[i][k].c; for (const j of nb[i]) v += conf(C[i][k], C[j][pick[j]]) + flip(i, C[i][k], j, C[j][pick[j]]); return v; };
const total = () => { let v = 0; for (let i = 0; i < N; i++) { v += C[i][pick[i]].c; for (const j of nb[i]) if (j > i) v += conf(C[i][pick[i]], C[j][pick[j]]) + flip(i, C[i][pick[i]], j, C[j][pick[j]]); } return v; };
let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
function descend(q) {
  while (q.length) {
    const i = q.pop(); let bk = pick[i], bv = local(i, bk) - 1e-6;
    for (let k = 0; k < C[i].length && C[i][k].c < bv; k++) { const v = local(i, k); if (v < bv) { bv = v; bk = k; } }
    if (bk !== pick[i]) { pick[i] = bk; q.push(...nb[i].filter((j) => hit(C[i][bk], C[j][pick[j]], 60))); }
  }
}
descend(st.map((_, i) => i)); let best = total(), keep = pick.slice();
for (let it = 0; it < 15000; it++) {               // 挑一处不理想的站名，强行换个位置，让邻居重新安排；更好就留下
  const w = st.map((_, i) => i).filter((i) => local(i, pick[i]) > 40), i = w.length && rnd() < 0.8 ? w[Math.floor(rnd() * w.length)] : Math.floor(rnd() * N);
  pick[i] = Math.floor(rnd() * rnd() * C[i].length);
  const q = nb[i].filter((j) => hit(C[i][pick[i]], C[j][pick[j]], 4)); descend(q); descend([i, ...nb[i]]);
  const v = total(); if (v < best - 1e-6) { best = v; keep = pick.slice(); } else keep.forEach((k, j) => { pick[j] = k; });
}
let over = 0, line = 0, sep = 0; const lineNames = [];
st.forEach((s, i) => {
  const c = C[i][keep[i]], pin = map.stations[s.id].pin, hl = !pin && segs.some((g) => segRect(g, c, 1)); if (hl) { line++; lineNames.push(s.name.replace(/\n/g, '')); } if (crossesLine(s, c)) sep++;
  for (const j of nb[i]) if (j > i && hit(c, C[j][keep[j]], 0)) over++;
  const tx0 = c.x0 + c.iw, ax = c.side === 'start' ? tx0 : c.side === 'end' ? c.x1 : (tx0 + c.x1) / 2;
  map.stations[s.id].label = { ...(c.vi ? { wrap: false } : {}), dx: +(ax - s.x).toFixed(1), dy: +(c.y0 - s.y).toFixed(1), anchor: c.side, ...(pin && pin.sx ? { sx: pin.sx } : {}), ...(hl ? { halo: true } : {}) };
});
if (!process.argv.includes('--dry')) writeFileSync(file, JSON.stringify(map, null, 1));
console.log(`站名摆放：总代价 ${best.toFixed(0)}；站名互相重叠 ${over} 处，压线 ${line} 处（${lineNames.join(' ')}），与自己的站隔着线 ${sep} 处`);
