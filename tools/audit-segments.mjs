// 每条线的折线：把共线的点合并成段，列出每段的方向、长度和上面的车站；标出非 45° 倍数的段和短段
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const MetroMap = require(path.join(path.dirname(fileURLToPath(import.meta.url)), '../src/metromap.js'));
const map = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const { model } = MetroMap.render(map, { withModel: true });
const DIR = ['E', 'SE', 'S', 'SW', 'W', 'NW', 'N', 'NE'];
for (const L of model.lines) {
  const P = L.pts; let out = [], cur = null;
  for (let i = 0; i + 1 < P.length; i++) {
    const dx = P[i + 1].x - P[i].x, dy = P[i + 1].y - P[i].y, len = Math.hypot(dx, dy);
    if (len < 0.5) continue;
    const a = Math.atan2(dy, dx) * 180 / Math.PI, k = Math.round(a / 45), off = Math.abs(a - k * 45), d = DIR[(k + 8) % 8] + (off > 2 ? `~${off.toFixed(0)}°` : '');
    if (cur && cur.d === d) { cur.len += len; cur.st.push(P[i + 1]); }
    else { cur = { d, len, from: P[i], st: [P[i + 1]] }; out.push(cur); }
  }
  console.log(`\n### ${L.id}${L.branchOf ? ' (支线)' : ''}  起点 ${P[0].s || ''} (${P[0].x.toFixed(0)},${P[0].y.toFixed(0)})`);
  for (const s of out) {
    const names = s.st.filter((p) => p.s).map((p) => p.s.replace(/–.*/, '').slice(0, 9));
    const end = s.st[s.st.length - 1];
    console.log(`  ${s.len < 45 ? '!' : ' '}${s.d.includes('~') ? '?' : ' '} ${s.d.padEnd(7)} ${s.len.toFixed(0).padStart(4)} → (${end.x.toFixed(0)},${end.y.toFixed(0)})  ${names.join(', ')}`);
  }
}
