/*
 * metromap.js —— 数据驱动的地铁线路图渲染器（南京地铁官方图风格为默认主题）
 *
 * 输入：一份 JSON（线路 / 车站 / 地形 / 图廓元素），输出：SVG 字符串。
 * 无依赖；浏览器里是全局 MetroMap，Node 里是 module.exports。
 *
 * 数据格式见 docs/FORMAT.md。
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MetroMap = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  // ───────────────────────────── 主题 ─────────────────────────────
  // 数值全部量自南京地铁官网 2026-09 版运营线路图（3635×4525）。
  const NANJING = {
    background: '#ffffff',
    lineWidth: 15.4, // 官方图市区线实测 15.3–15.8
    cornerRadius: 30,
    suburban: { width: 15.3, paleWidth: 9.9, coreWidth: 1.4, paleMix: 0.62 }, // 市域线与市区线等宽，内部是 色-浅-色-浅-色 五道
    stop: { r: 5.5, fill: '#f6f6f8' },
    terminal: { r: 9, ring: 3.5, fill: '#f6f6f8' },
    interchange: { w: 37.7, h: 17.7, stroke: 2.4, color: '#142f5c', fill: '#ffffff' },
    hub: { r: 15.5, stroke: 2 },
    label: {
      color: '#707070',
      size: 21, // 主名字号
      weight: 300,
      subSize: 8.3, // 副名（拉丁字母）字号
      subGap: 0,
      noteSize: 6.5,
      offset: 9, // 自动摆放时文字离线路边缘的距离
      font: '"PingFang SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei","Heiti SC",sans-serif',
      subFont: 'Arial,"Helvetica Neue",Helvetica,sans-serif',
      subUpper: true,
      condense: { from: 9.6, min: 0.82 }, // 主名超过 from 个全角字宽时横向压缩，最小压到 min；sub: true 时副名也压
      wrap: null, // { from: N }：主名超过 N 个全角字宽时在连字符 / 间隔号处折成两行
      avoidNeighbors: false, // true：自动摆放时计入“离别的站太近”的代价，并允许两侧的站名沿线上下错开半块（新规则，默认关）
    },
    badge: { h: 46, w1: 24.5, w2: 49, pad: 1.6, font: 'Arial,"Helvetica Neue",Helvetica,sans-serif', gap: 8, textColor: '#ffffff' },
    icon: { size: 37, r: 5, fill: '#142f5c', gap: 5, before: false }, // before: 图标总是排在站名前面（左侧）
    water: { fill: '#c7e0f6', label: '#ffffff' },
    island: { fill: '#e1eef6' },
    lake: { fill: '#e4eef7', wave: '#9cc6e0', label: '#a6cbe4', waveW: 19, waveH: 7.4, waveStroke: 1.4 },
    green: { fill: '#e3f3e6', label: '#9ccfae' },
    hill: { fill: '#d3e9e0', label: '#ffffff' },
    walk: { from: '#b9d54f', to: '#fbe718', width: 7, icon: '#9a9a9a' },
    title: { color: '#231815', font: '"PingFang SC","Heiti SC","Noto Sans SC","Microsoft YaHei",sans-serif', subFont: 'Arial,"Helvetica Neue",Helvetica,sans-serif' },
    legend: { navy: '#142f5c', panel: '#f3fbfe', text: '#231815' },
  };
  const THEMES = { nanjing: NANJING };

  // ───────────────────────────── 小工具 ─────────────────────────────
  const f = (n) => (Math.round(n * 100) / 100).toString();
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const isObj = (o) => o && typeof o === 'object' && !Array.isArray(o);
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, a);
    for (const k of Object.keys(b)) o[k] = isObj(b[k]) && isObj(a && a[k]) ? merge(a[k], b[k]) : b[k];
    return o;
  }
  function hexToRgb(h) {
    h = h.replace('#', '');
    if (h.length === 3) h = h.split('').map((c) => c + c).join('');
    return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16));
  }
  function mix(c1, c2, t) {
    const a = hexToRgb(c1), b = hexToRgb(c2);
    return '#' + a.map((v, i) => Math.round(v + (b[i] - v) * t).toString(16).padStart(2, '0')).join('');
  }
  function luminance(c) {
    const [r, g, b] = hexToRgb(c).map((v) => v / 255);
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  }
  const isWide = (ch) => /[\u1100-\u11ff\u2e80-\u9fff\uac00-\ud7af\uf900-\ufaff\uff00-\uffef\u3000-\u303f]/.test(ch);
  // 估算文字宽度（用于自动避让和徽标压缩；不追求排版级精度）
  function textWidth(s, size, upper) {
    let w = 0;
    const cjk = [...String(s)].some(isWide);
    for (const ch of String(s)) {
      if (isWide(ch)) w += 1;
      else if (ch === '·' || ch === '•') w += 0.42;
      else if (cjk && /[-–—]/.test(ch)) w += 0.62; // 中文字体里的连字符比西文宽
      else if (ch === ' ') w += 0.28;
      else if (/[A-Z]/.test(ch) || (upper && /[a-z]/.test(ch))) w += /[IJ]/i.test(ch) ? 0.36 : /[MW]/i.test(ch) ? 0.86 : 0.68;
      else if (/[a-z]/.test(ch)) w += /[ijlt]/.test(ch) ? 0.28 : /[mw]/.test(ch) ? 0.8 : 0.54;
      else if (/[0-9]/.test(ch)) w += 0.556;
      else w += 0.33;
    }
    return w * size;
  }

  // ───────────────────────────── 输入净化 ─────────────────────────────
  // 地图 JSON 可能来自别人：凡是会被原样拼进 SVG 属性的字段都先过一遍，文字类字段则在输出时统一转义。
  // path / branches 里的字符串是车站 ID（只用来查表，输出时一律转义），不能改动，否则带撇号的站名会对不上
  const TEXT_KEYS = new Set(['name', 'en', 'note', 'text', 'sub', 'title', 'titleSub', 'brand', 'brandSub', 'linesTitle', 'keyTitle', 'legend', 'legendText', 'legendNote', 'alias', 'source', 'id', 's', 'from', 'to', 'path', 'branches']);
  const COLOR_KEYS = new Set(['color', 'fill', 'stroke', 'pale', 'textColor', 'patternColor', 'background', 'navy', 'panel', 'wave', 'label', 'icon']);
  const COLOR_RE = /^(#[0-9a-fA-F]{3,8}|rgba?\([\d\s.,%]+\)|[a-zA-Z]{1,24})$/;
  const SVG_TAGS = new Set(['g', 'path', 'circle', 'rect', 'ellipse', 'line', 'polygon', 'polyline', 'text', 'tspan']);
  const SVG_ATTRS = new Set(['d', 'cx', 'cy', 'r', 'rx', 'ry', 'x', 'y', 'x1', 'y1', 'x2', 'y2', 'width', 'height', 'points', 'fill', 'stroke', 'stroke-width',
    'stroke-linecap', 'stroke-linejoin', 'transform', 'opacity', 'fill-opacity', 'fill-rule', 'font-size', 'font-weight', 'text-anchor']);
  // 徽标只允许一小组纯图形标签和属性，其余（脚本、事件、外链、foreignObject…）一律丢弃
  function sanitizeSvg(src) {
    let out = '';
    const re = /<(\/?)([a-zA-Z][\w-]*)((?:[^>"']|"[^"]*"|'[^']*')*)>|([^<]+)/g;
    let m;
    while ((m = re.exec(String(src)))) {
      if (m[4] != null) { out += esc(m[4].replace(/&(?!amp;|lt;|gt;|quot;)/g, '&amp;').replace(/&amp;/g, '&')); continue; }
      const tag = m[2].toLowerCase();
      if (!SVG_TAGS.has(tag)) continue;
      if (m[1]) { out += `</${tag}>`; continue; }
      let attrs = '';
      const ar = /([a-zA-Z][\w:-]*)\s*=\s*(?:"([^"]*)"|'([^']*)')/g;
      let a;
      while ((a = ar.exec(m[3]))) {
        const k = a[1].toLowerCase(), v = a[2] != null ? a[2] : a[3];
        if (!SVG_ATTRS.has(k) || /[<>]|url\(|javascript:/i.test(v)) continue;
        attrs += ` ${k}="${esc(v)}"`;
      }
      out += `<${tag}${attrs}${/\/\s*$/.test(m[3]) ? '/' : ''}>`;
    }
    return out;
  }
  // inTheme：主题里的字符串只可能是字体或颜色，不享受“文字字段”的豁免
  function sanitize(v, key, inTheme) {
    if (Array.isArray(v)) return v.map((x) => sanitize(x, key, inTheme));
    if (isObj(v)) { const o = {}; for (const k of Object.keys(v)) o[k] = sanitize(v[k], k, inTheme || k === 'theme'); return o; }
    if (typeof v !== 'string') return v;
    if (key === 'font' || key === 'subFont') return v.replace(/[<>'&]/g, '');
    if (inTheme) return key === 'theme' ? v.replace(/[^\w-]/g, '') : COLOR_RE.test(v) ? v : '#000000';
    if (key === 'logo') return sanitizeSvg(v);
    if (TEXT_KEYS.has(key)) return v;
    if (key === 'd') return v.replace(/[^MmLlHhVvCcSsQqTtAaZz0-9eE\s,.+-]/g, '');
    if (key === 'dash') return /^[\d\s.,]+$/.test(v) ? v : '';
    if (COLOR_KEYS.has(key)) return COLOR_RE.test(v) ? v : '#000000';
    return v.replace(/[<>"'&]/g, '');
  }

  // ───────────────────────────── 几何 ─────────────────────────────
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
  const len = (v) => Math.hypot(v[0], v[1]);
  const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];

  // 折线 → 圆角路径。pts: [{x,y,r}]；返回 SVG d。
  function roundedPath(pts, defR, closed) {
    const n = pts.length;
    if (n < 2) return '';
    const P = pts.map((p) => [p.x, p.y]);
    let d = '';
    const isCorner = (i) => {
      if (!closed && (i <= 0 || i >= n - 1)) return false;
      const a = P[(i - 1 + n) % n], b = P[i], c = P[(i + 1) % n];
      const v1 = sub(b, a), v2 = sub(c, b), l1 = len(v1), l2 = len(v2);
      if (l1 < 1e-6 || l2 < 1e-6) return false;
      if ((pts[i].r == null ? defR : pts[i].r) <= 0) return false;
      return Math.abs(v1[0] * v2[1] - v1[1] * v2[0]) / (l1 * l2) > 0.0175; // 偏转超过 1°
    };
    const corner = (i) => {
      const p0 = P[(i - 1 + n) % n], p1 = P[i], p2 = P[(i + 1) % n];
      const v1 = sub(p0, p1), v2 = sub(p2, p1);
      const l1 = len(v1), l2 = len(v2);
      if (l1 < 1e-6 || l2 < 1e-6) return null;
      const cos = (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2);
      const ang = Math.acos(Math.max(-1, Math.min(1, cos))); // 夹角
      if (Math.abs(Math.PI - ang) < 0.01) return null; // 共线
      let r = pts[i].r == null ? defR : pts[i].r;
      if (r <= 0) return null;
      let t = r / Math.tan(ang / 2);
      // 相邻顶点也是拐角时，两个圆角平分这条边；否则（直线上的站点、端点）整条边都可以用
      const lim1 = isCorner((i - 1 + n) % n) ? l1 * 0.5 : l1, lim2 = isCorner((i + 1) % n) ? l2 * 0.5 : l2;
      const tl = Math.min(t, lim1, lim2);
      if (tl < t) { r = tl * Math.tan(ang / 2); t = tl; }
      const a = [p1[0] + (v1[0] / l1) * t, p1[1] + (v1[1] / l1) * t];
      const b = [p1[0] + (v2[0] / l2) * t, p1[1] + (v2[1] / l2) * t];
      const cross = v1[0] * v2[1] - v1[1] * v2[0];
      return { a, b, r, sweep: cross < 0 ? 1 : 0 };
    };
    if (closed) {
      const cs = P.map((_, i) => corner(i));
      const start = cs[0] ? cs[0].b : P[0];
      d = `M${f(start[0])} ${f(start[1])}`;
      for (let k = 1; k <= n; k++) {
        const i = k % n, c = cs[i];
        if (c) d += `L${f(c.a[0])} ${f(c.a[1])}A${f(c.r)} ${f(c.r)} 0 0 ${c.sweep} ${f(c.b[0])} ${f(c.b[1])}`;
        else d += `L${f(P[i][0])} ${f(P[i][1])}`;
      }
      return d + 'Z';
    }
    d = `M${f(P[0][0])} ${f(P[0][1])}`;
    for (let i = 1; i < n - 1; i++) {
      const c = corner(i);
      if (c) d += `L${f(c.a[0])} ${f(c.a[1])}A${f(c.r)} ${f(c.r)} 0 0 ${c.sweep} ${f(c.b[0])} ${f(c.b[1])}`;
      else d += `L${f(P[i][0])} ${f(P[i][1])}`;
    }
    return d + `L${f(P[n - 1][0])} ${f(P[n - 1][1])}`;
  }

  // ───────────────────────────── 解析 ─────────────────────────────
  // 把原始 JSON 解析成带坐标的模型：车站坐标（含自动等距插值）、线路折线、车站类型。
  function resolve(map) {
    const theme = merge(THEMES[typeof map.theme === 'string' ? map.theme : 'nanjing'] || NANJING, isObj(map.theme) ? map.theme : {});
    const stations = {};
    for (const [id, s] of Object.entries(map.stations || {})) stations[id] = Object.assign({ id, name: id }, s, { lines: [] });
    const lines = [];
    for (const L of map.lines || []) {
      const items = (L.path || []).map((it) => {
        if (typeof it === 'string') return { s: it };
        if (Array.isArray(it)) return { x: it[0], y: it[1], r: it[2] };
        return Object.assign({}, it);
      });
      // 路径里出现但未在 stations 中声明的站，自动登记
      for (const it of items) if (it.s && !stations[it.s]) stations[it.s] = { id: it.s, name: it.s, lines: [] };
      lines.push(Object.assign({}, L, { items }));
      // 支线 / 环线回接：branches 里每条都是一段独立折线，共用线路的颜色与编号
      (L.branches || []).forEach((bp, bi) => {
        const bpath = Array.isArray(bp) ? bp : bp.path;
        const bitems = bpath.map((it) => (typeof it === 'string' ? { s: it } : Array.isArray(it) ? { x: it[0], y: it[1], r: it[2] } : Object.assign({}, it)));
        for (const it of bitems) if (it.s && !stations[it.s]) stations[it.s] = { id: it.s, name: it.s, lines: [] };
        lines.push(Object.assign({}, L, { items: bitems, branchOf: L.id, branchIndex: bi, hideInLegend: true, alias: undefined, badges: Array.isArray(bp) ? [] : bp.badges || [] }));
      });
    }
    // 自动等距：没有坐标的站，在前后两个定位点之间沿折线均分
    for (let pass = 0; pass < 3; pass++) {
      for (const L of lines) {
        const it = L.items;
        const fixed = (o) => (o.s ? stations[o.s].x != null && stations[o.s].y != null : true);
        const pos = (o) => (o.s ? [stations[o.s].x + (o.dx || 0), stations[o.s].y + (o.dy || 0)] : [o.x, o.y]);
        let i = 0;
        while (i < it.length) {
          if (fixed(it[i])) { i++; continue; }
          let a = i - 1, b = i;
          while (b < it.length && !fixed(it[b])) b++;
          if (a < 0 || b >= it.length) { i = b + 1; continue; } // 端头没有锚点，等下一轮
          // a..b 之间的折线（只含定位点；中间不可能有，因为未定位的都是车站）
          const A = pos(it[a]), B = pos(it[b]);
          const k = b - a;
          for (let j = a + 1; j < b; j++) {
            const p = lerp(A, B, (j - a) / k);
            stations[it[j].s].x = Math.round(p[0] * 10) / 10 - (it[j].dx || 0);
            stations[it[j].s].y = Math.round(p[1] * 10) / 10 - (it[j].dy || 0);
            stations[it[j].s].auto = true;
          }
          i = b + 1;
        }
      }
    }
    // 线路折线点
    for (const L of lines) {
      L.pts = [];
      L.stationIdx = [];
      for (const it of L.items) {
        if (it.s) {
          const s = stations[it.s];
          if (s.x == null) continue;
          if (!s.lines.includes(L.id)) s.lines.push(L.id);
          L.stationIdx.push({ id: it.s, i: L.pts.length });
          L.pts.push({ x: s.x + (it.dx || 0), y: s.y + (it.dy || 0), r: it.r, s: it.s });
        } else L.pts.push({ x: it.x, y: it.y, r: it.r });
      }
      L.width = L.width || theme.lineWidth;
    }
    // 车站类型
    for (const s of Object.values(stations)) {
      if (s.kind) continue;
      if (s.lines.length >= 2) s.kind = 'interchange';
      else {
        let term = false, mid = false;
        for (const L of lines) {
          if (L.id !== s.lines[0]) continue;
          const k = L.stationIdx.findIndex((o) => o.id === s.id);
          if (k < 0) continue;
          if ((k === 0 || k === L.stationIdx.length - 1) && L.stationIdx.filter((o) => o.id === s.id).length === 1) term = true; else mid = true;
        }
        s.kind = term && !mid ? 'terminal' : 'stop';
      }
    }
    return { theme, stations, lines, width: map.meta.width, height: map.meta.height };
  }

  // 站点处线路走向（单位向量），用于自动摆标签 / 胶囊朝向
  function dirsAt(model, s) {
    const out = [];
    for (const L of model.lines) if (s.lines.includes(L.id)) { const d = dirAt(L, s.id); if (d) out.push(d); }
    return out;
  }
  function dirAt(L, sid) {
    if (!L) return null;
    const k = L.pts.findIndex((p) => p.s === sid);
    if (k < 0) return null;
    const a = L.pts[Math.max(0, k - 1)], b = L.pts[Math.min(L.pts.length - 1, k + 1)];
    const v = [b.x - a.x, b.y - a.y], l = len(v) || 1;
    return [v[0] / l, v[1] / l];
  }

  // ───────────────────────────── 标签 ─────────────────────────────
  const POS = {
    E: [1, 0], W: [-1, 0], N: [0, -1], S: [0, 1], NE: [1, -1], NW: [-1, -1], SE: [1, 1], SW: [-1, 1],
  };
  function labelMetrics(s, th) {
    const lab = s.label || {};
    const size = lab.size || th.label.size, subSize = lab.subSize || th.label.subSize;
    const subs = s.en ? String(s.en).split('\n') : [];
    const names = s._nameLines || String(s.name).split('\n');
    const w1 = Math.max(...names.map((t) => textWidth(t, size))) * (lab.sx || 1);
    const w2 = Math.max(0, ...subs.map((t) => textWidth(t, subSize, th.label.subUpper))) * (lab.subSx || 1);
    const notes = s.note ? String(s.note).split('\n') : [];
    const w3 = Math.max(0, ...notes.map((t) => textWidth(t, th.label.noteSize, true)));
    const nameH = size * (1 + (names.length - 1) * 1.1);
    const h = nameH + (subs.length ? th.label.subGap + subs.length * subSize * 1.12 : 0) + notes.length * th.label.noteSize * 1.25;
    return { size, subSize, subs, notes, names, nameH, w: Math.max(w1, w2, w3), h };
  }
  function stationExtent(s, th) {
    if (s.kind === 'interchange') {
      // 胶囊竖放 / 斜放时，占位也跟着转
      const a = (s.w || th.interchange.w) / 2 + th.interchange.stroke, b = (s.h || th.interchange.h) / 2 + th.interchange.stroke;
      const ang = Math.abs(((s.angle || 0) % 180 + 180) % 180), t = ang > 90 ? 180 - ang : ang;
      if (t > 67) return { rx: b, ry: a };
      if (t > 22) { const d = (a + b) * 0.62; return { rx: d, ry: d }; }
      return { rx: a, ry: b };
    }
    if (s.kind === 'hub') { const r = (s.r || th.hub.r) + th.hub.stroke; return { rx: r, ry: r }; }
    if (s.kind === 'terminal') { const r = th.terminal.r + th.terminal.ring; return { rx: r, ry: r }; }
    return { rx: th.lineWidth / 2, ry: th.lineWidth / 2 };
  }
  // 由方位求标签盒（左上角 + 对齐方式）
  function labelBox(s, pos, m, th, iconW) {
    const e = stationExtent(s, th), off = th.label.offset;
    const [ux, uy] = POS[pos];
    let anchor = ux > 0 ? 'start' : ux < 0 ? 'end' : 'middle';
    const before = th.icon.before, gapI = ux < 0 && before ? 0 : iconW; // before 模式下，文字在站点左侧时图标排到文字最左边
    let ax = s.x + ux * (e.rx + off + (ux !== 0 ? gapI : 0));
    let top;
    // 左右两侧：单行站名按官方做法让主名对准站点（副名挂在下面）；折成多行的站名把整块的中心对准站点，免得往下一站偏
    if (uy === 0) top = m.names.length > 1 ? s.y - m.h / 2 : s.y - (m.nameH - m.size) / 2 - m.size * 0.55;
    else if (uy < 0) top = s.y - e.ry - off * 0.6 - m.h;
    else top = s.y + e.ry + off * 0.6;
    if (ux !== 0 && uy !== 0) { ax = s.x + ux * (Math.min(e.rx, th.lineWidth / 2) + off * 0.75 + gapI); }
    const x0 = anchor === 'start' ? ax : anchor === 'end' ? ax - m.w : ax - m.w / 2;
    // 图标占位也算进避让盒（图标画在文字靠站一侧）
    const ix0 = anchor === 'end' && !before ? x0 : x0 - iconW, ix1 = anchor === 'end' && !before ? x0 + m.w + iconW : x0 + m.w;
    const icy = top + (m.nameH + (m.subs.length ? m.subSize : 0)) / 2;
    return { ax, top, anchor, tx0: x0, tx1: x0 + m.w, x0: ix0, y0: iconW ? Math.min(top, icy - th.icon.size / 2) : top, x1: ix1, y1: iconW ? Math.max(top + m.h, icy + th.icon.size / 2) : top + m.h };
  }
  function segBoxHit(a, b, box, pad) {
    // 线段与矩形（外扩 pad）是否相交：沿线段采样
    const n = Math.max(2, Math.ceil(len(sub(b, a)) / 5));
    for (let i = 0; i <= n; i++) {
      const p = lerp(a, b, i / n);
      if (p[0] > box.x0 - pad && p[0] < box.x1 + pad && p[1] > box.y0 - pad && p[1] < box.y1 + pad) return true;
    }
    return false;
  }
  // 自动摆放：每个站 8 个方位 × 2 档距离，按“压到别的站名 / 压线 / 压站点 / 出界”计分取最优，
  // 先贪心一遍，再整体迭代两遍。写死了 label.dx/dy 或 label.pos 的站不参与挪动，只当障碍物。
  function placeLabels(model) {
    const th = model.theme;
    const segs = [];
    for (const L of model.lines) for (let i = 0; i + 1 < L.pts.length; i++) segs.push([[L.pts[i].x, L.pts[i].y], [L.pts[i + 1].x, L.pts[i + 1].y]]);
    const list = Object.values(model.stations).filter((s) => s.x != null && s.lines.length);
    const iconW = (s) => (s.icons && s.icons.length && !s.iconAt ? s.icons.length * (th.icon.size + th.icon.gap) : 0);
    const cd = th.label.condense;
    for (const s of list) {
      // 长站名先折成两行（在连字符 / 间隔号处断开，断点尽量居中），仍然太长再压扁
      const wr = th.label.wrap;
      if (wr && !(s.label && s.label.wrap === false) && !String(s.name).includes('\n') && textWidth(s.name, 1) > wr.from) {
        const chars = [...String(s.name)]; let best = null;
        chars.forEach((ch, i) => {
          if (!/[-–—·\s]/.test(ch) || i < 2 || i > chars.length - 3) return;
          const a = textWidth(chars.slice(0, i + 1).join(''), 1), b = textWidth(chars.slice(i + 1).join(''), 1);
          if (!best || Math.max(a, b) < best.m) best = { i, m: Math.max(a, b) };
        });
        if (best) s._nameLines = [chars.slice(0, best.i + 1).join('').trimEnd(), chars.slice(best.i + 1).join('').trimStart()];
      }
      // 过长的（单行）站名横向压扁（南京官方图的做法）
      if (cd && !(s.label && s.label.sx)) {
        const n = Math.max(...(s._nameLines || String(s.name).split('\n')).map((t) => textWidth(t, 1)));
        if (n > cd.from) { s.label = Object.assign({}, s.label, { sx: Math.max(cd.min, cd.from / n) }); }
      }
      if (s._nameLines && s.en && !String(s.en).includes('\n')) {
        const e = [...String(s.en)]; let bb = null;
        e.forEach((ch, i) => { if (!/[–—]/.test(ch) && !(ch === '-' && !/[–—]/.test(s.en))) return; const d = Math.abs(i - e.length / 2); if (!bb || d < bb.d) bb = { i, d }; });
        if (bb) s.en = e.slice(0, bb.i + 1).join('').trimEnd() + '\n' + e.slice(bb.i + 1).join('').trimStart();
      }
      if (cd && cd.sub && s.en && !(s.label && s.label.subSx)) {
        const m0 = labelMetrics(Object.assign({}, s, { en: null }), th);
        const w2 = Math.max(...String(s.en).split('\n').map((t) => textWidth(t, th.label.subSize, th.label.subUpper)));
        const lim = Math.max(m0.w * 1.25, th.label.size * 3.2);
        if (w2 > lim) s.label = Object.assign({}, s.label, { subSx: Math.max(0.62, lim / w2) });
      }
    }
    const fixed = [], auto = [];
    for (const s of list) {
      const lab = s.label || {};
      const m = labelMetrics(s, th);
      if (lab.hidden) { s._label = null; continue; }
      if (lab.dx != null && lab.dy != null) {
        const anchor = lab.anchor || 'start';
        const ax = s.x + lab.dx, top = s.y + lab.dy;
        const x0 = anchor === 'start' ? ax : anchor === 'end' ? ax - m.w : ax - m.w / 2;
        s._label = { ax, top, anchor, tx0: x0, tx1: x0 + m.w, x0, y0: top, x1: x0 + m.w, y1: top + m.h, m };
        fixed.push(s);
      } else if (lab.pos && POS[lab.pos] && !lab.prefer) {
        s._label = Object.assign(labelBox(s, lab.pos, m, th, iconW(s)), { m, pos: lab.pos });
        fixed.push(s);
      } else auto.push(s);
    }
    auto.sort((a, b) => (b.lines.length - a.lines.length) || (a.y - b.y) || (a.x - b.x));
    const stationBoxes = list.map((s) => { const e = stationExtent(s, th); return { id: s.id, x0: s.x - e.rx - 2, x1: s.x + e.rx + 2, y0: s.y - e.ry - 2, y1: s.y + e.ry + 2 }; });
    const iconBoxes = [];
    const candidates = (s) => {
      const m = labelMetrics(s, th);
      const dirs = dirsAt(model, s);
      const horiz = dirs.some((d) => Math.abs(d[1]) < 0.35), vert = dirs.some((d) => Math.abs(d[0]) < 0.35);
      let order;
      if (horiz && !vert) order = ['N', 'S', 'NE', 'SE', 'NW', 'SW', 'E', 'W'];
      else if (vert && !horiz) order = ['E', 'W', 'NE', 'SE', 'NW', 'SW', 'N', 'S'];
      else if (horiz && vert) order = ['NE', 'SE', 'SW', 'NW', 'E', 'W', 'N', 'S'];
      else {
        const d = dirs[0] || [1, 0];
        order = d[0] * d[1] > 0 ? ['E', 'W', 'NE', 'SW', 'N', 'S', 'SE', 'NW'] : ['E', 'W', 'SE', 'NW', 'N', 'S', 'NE', 'SW'];
      }
      const pf = s.label && s.label.prefer;
      if (pf && POS[pf]) {
        // 首选方位压到东西时，先试同一侧的相邻方位（比如 W 不行就 SW / NW），尽量留在参考图的那一侧
        const fam = { N: ['N', 'NE', 'NW'], S: ['S', 'SE', 'SW'], E: ['E', 'NE', 'SE'], W: ['W', 'SW', 'NW'], NE: ['NE', 'E', 'N'], NW: ['NW', 'W', 'N'], SE: ['SE', 'E', 'S'], SW: ['SW', 'W', 'S'] }[pf];
        order = fam.concat(order.filter((p) => !fam.includes(p)));
      }
      const out = [];
      order.forEach((pos, rank) => {
        // 左右两侧的站名还可以沿线路上、下错开半块（slide），往空的一侧让开挤着的邻站
        const [pux, puy] = POS[pos], slides = th.label.avoidNeighbors && puy === 0 && pux !== 0 ? [0, -1, 1] : [0];
        for (const far of [0, 1, 2]) for (const slide of slides) {
          if (slide && far) continue;
          const b = labelBox(s, pos, m, th, iconW(s));
          if (slide) { const k = slide * Math.max(0, m.h / 2 - m.size * 0.5); b.top += k; b.y0 += k; b.y1 += k; }
          if (far) {
            const [ux, uy] = POS[pos], k = th.label.size * 0.7 * far;
            b.ax += ux * k; b.x0 += ux * k; b.x1 += ux * k; b.tx0 += ux * k; b.tx1 += ux * k; b.top += uy * k; b.y0 += uy * k; b.y1 += uy * k;
          }
          let base = rank * 1.5 + far * 6 + (far > 1 ? 6 : 0) + (slide ? 1 : 0);
          for (const sb of stationBoxes) {
            if (sb.id === s.id) continue;
            const gx = Math.max(b.x0, sb.x0) - Math.min(b.x1, sb.x1), gy = Math.max(b.y0, sb.y0) - Math.min(b.y1, sb.y1);
            if (gx < 0 && gy < 0) base += 90;
            else if (th.label.avoidNeighbors && gx < 22 && gy < 22) base += 12 * (1 - Math.max(gx, gy, 0) / 22); // 贴着别的站：越近越不好，免得读成隔壁站的名字
          }
          for (const bb of model.badges || []) if (Math.min(b.x1, bb.x1) - Math.max(b.x0, bb.x0) > 0 && Math.min(b.y1, bb.y1) - Math.max(b.y0, bb.y0) > 0) base += 220;
          let hits = 0;
          let near = 0;
          for (const sg of segs) { if (segBoxHit(sg[0], sg[1], b, th.lineWidth / 2)) hits++; else if (segBoxHit(sg[0], sg[1], b, th.lineWidth / 2 + 4)) near++; }
          base += Math.min(hits, 4) * 45 + Math.min(near, 3) * 7;
          if (b.x0 < 4 || b.y0 < 4 || b.x1 > model.width - 4 || b.y1 > model.height - 4) base += 200;
          out.push(Object.assign(b, { m, pos, base }));
        }
      });
      return out;
    };
    const overlapCost = (b, s) => {
      let c = 0;
      for (const o of list) {
        if (o === s || !o._label) continue;
        const p = o._label;
        const ox = Math.min(b.x1, p.x1) - Math.max(b.x0, p.x0), oy = Math.min(b.y1, p.y1) - Math.max(b.y0, p.y0);
        if (ox > -10 && oy > -3) c += (ox > -3 && oy > -1 ? 260 : 60) + Math.max(0, ox) * Math.max(0, oy) * 0.2; // 挨得太近（左右不足 10px）也算，只是罚得轻
      }
      return c;
    };
    const cands = new Map();
    for (const s of auto) cands.set(s, candidates(s));
    for (let pass = 0; pass < 3; pass++) {
      let moved = 0;
      for (const s of auto) {
        let best = null;
        for (const b of cands.get(s)) {
          const cost = b.base + overlapCost(b, s) + (s._label && s._label.pos === b.pos && s._label.ax === b.ax ? -1 : 0);
          if (!best || cost < best.cost) best = Object.assign({}, b, { cost });
        }
        if (!s._label || s._label.ax !== best.ax || s._label.top !== best.top) moved++;
        s._label = best;
      }
      if (!moved) break;
    }
    // 质检：仍然压到东西的自动标签记下来，交给人工用 label.pos / dx,dy 处理
    model.warnings = auto.filter((s) => s._label && s._label.cost >= 44).map((s) => ({ id: s.id, name: s.name, pos: s._label.pos, cost: Math.round(s._label.cost) }));
  }

  // ───────────────────────────── 图标 ─────────────────────────────
  // 在 0..100 的画板上画的白色象形图，外面是深蓝圆角方块。
  const ICONS = {
    rail: // 高铁车头正面 + 轨道
      '<path d="M26 22C26 12 37 9 50 9s24 3 24 13l2 40c0 6-4 10-10 10H34c-6 0-10-4-10-10z" fill="#fff"/>' +
      '<path d="M30 26H48.5V41H29zM51.5 26H70L71 41H51.5z" fill="currentColor"/><circle cx="50" cy="17" r="2.3" fill="currentColor"/>' +
      '<circle cx="35" cy="56" r="4" fill="currentColor"/><circle cx="65" cy="56" r="4" fill="currentColor"/>' +
      '<path d="M35 76H65L82 97H18z" fill="#fff"/><path d="M30.5 82.5H69.5M24.5 89.5H75.5" stroke="currentColor" stroke-width="2.6"/>',
    coach: // 长途客车（带行李舱）
      '<path d="M12 33H88c2.4 0 4 1.6 4 4V65H8V39c0-3.6 1.6-6 4-6z" fill="#fff"/>' +
      '<rect x="13" y="38.5" width="15.5" height="12.5" rx="1.5" fill="currentColor"/><rect x="32.5" y="38.5" width="15.5" height="12.5" rx="1.5" fill="currentColor"/>' +
      '<rect x="52" y="38.5" width="15.5" height="12.5" rx="1.5" fill="currentColor"/><rect x="71.5" y="38.5" width="15.5" height="12.5" rx="1.5" fill="currentColor"/>' +
      '<circle cx="26" cy="66" r="12" fill="currentColor"/><circle cx="26" cy="67" r="8.6" fill="#fff"/><circle cx="74" cy="66" r="12" fill="currentColor"/><circle cx="74" cy="67" r="8.6" fill="#fff"/>' +
      '<rect x="44" y="55.5" width="12" height="9" rx="1.5" fill="currentColor"/><path d="M47 55.5v-2.6h6v2.6" fill="none" stroke="currentColor" stroke-width="1.6"/>',
    airport:
      '<path d="M50 12c3 0 5 3 5 8v18l30 18v8l-30-9v15l8 6v6l-13-4-13 4v-6l8-6V55l-30 9v-8l30-18V20c0-5 2-8 5-8z" fill="#fff"/>',
    port:
      '<path d="M50 14v18M38 22h24" stroke="#fff" stroke-width="6" stroke-linecap="round"/><path d="M22 52l28-14 28 14-8 26H30z" fill="#fff"/><path d="M14 86c8 0 8-5 18-5s10 5 18 5 8-5 18-5 10 5 18 5" stroke="#fff" stroke-width="5" fill="none"/>',
    rocket:
      '<path d="M50 8c12 10 18 26 18 44v14H32V52c0-18 6-34 18-44z" fill="#fff"/><circle cx="50" cy="40" r="8" fill="currentColor"/>' +
      '<path d="M32 56L18 74v10l14-8zM68 56l14 18v10l-14-8z" fill="#fff"/><path d="M42 70h16l-4 20h-8z" fill="#fff"/>',
    dome:
      '<path d="M14 72a36 36 0 0 1 72 0z" fill="#fff"/><path d="M8 78h84v8H8z" fill="#fff"/><path d="M50 36v36M30 46c6 8 8 16 8 26M70 46c-6 8-8 16-8 26" stroke="currentColor" stroke-width="3" fill="none"/>',
    tram:
      '<path d="M26 26h48c5 0 8 3 8 8v36c0 5-3 8-8 8H26c-5 0-8-3-8-8V34c0-5 3-8 8-8z" fill="#fff"/><rect x="26" y="34" width="48" height="20" rx="3" fill="currentColor"/>' +
      '<circle cx="34" cy="66" r="4" fill="currentColor"/><circle cx="66" cy="66" r="4" fill="currentColor"/><path d="M36 12h28M50 12v14" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M30 80l-6 10M70 80l6 10" stroke="#fff" stroke-width="5" stroke-linecap="round"/>',
  };
  function iconSvg(type, x, y, th) {
    if (type === 'walk' && th.walk.bare) return `<g transform="translate(${f(x + th.icon.size / 2 - 10)} ${f(y + th.icon.size / 2 - 15)}) scale(0.95)" fill="${th.walk.icon}" color="${th.walk.icon}">${WALKER}</g>`;      // 主题 walk.bare：灰色小人，不加方块
    const s = th.icon.size, body = type === 'walk' ? `<g transform="translate(28 14) scale(2.1)" fill="#fff" color="#fff">${WALKER}</g>` : ICONS[type] || ICONS.rail;
    return `<g transform="translate(${f(x)} ${f(y)})" color="${th.icon.fill}"><rect width="${s}" height="${s}" rx="${th.icon.r}" fill="${th.icon.fill}"/><g transform="scale(${f(s / 100)})">${body}</g></g>`;
  }
  const WALKER =
    '<circle cx="13.5" cy="4.6" r="4.6"/><path d="M12.5 12.5L10 21l-2.6 5.2L4 31M10 21l5.4 4.4L16.5 31M12.5 13l-4.6 3.2-1 4.6M12.6 13l4.6 3.6 3 1" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>';

  // ───────────────────────────── 绘制 ─────────────────────────────
  function shapePath(t) {
    if (t.d) return t.d;
    if (t.polygons) return t.polygons.map((pg) => roundedPath(pg.map((p) => ({ x: p[0], y: p[1], r: p[2] })), t.r || 0, true)).join('');
    if (t.rect) {
      const [x, y, w, h] = t.rect, r = Math.min(t.r || 0, w / 2, h / 2);
      return roundedPath([{ x, y }, { x: x + w, y }, { x: x + w, y: y + h }, { x, y: y + h }], r, true);
    }
    if (t.ellipse) {
      const [cx, cy, rx, ry] = t.ellipse;
      return `M${f(cx - rx)} ${f(cy)}A${f(rx)} ${f(ry)} 0 1 0 ${f(cx + rx)} ${f(cy)}A${f(rx)} ${f(ry)} 0 1 0 ${f(cx - rx)} ${f(cy)}Z`;
    }
    if (t.points) return roundedPath(t.points.map((p) => ({ x: p[0], y: p[1], r: p[2] })), t.r || 0, t.closed !== false);
    return '';
  }
  function terrainLabel(lb, color) {
    if (!lb) return '';
    const size = lb.size || 28, fill = lb.color || color;
    const chars = [...String(lb.text)];
    const sp = lb.spacing == null ? size * 0.35 : lb.spacing;
    let out = '';
    if (lb.vertical) {
      chars.forEach((ch, i) => {
        out += `<text x="${f(lb.x)}" y="${f(lb.y + i * (size + sp) + size * 0.86)}" text-anchor="middle" font-size="${size}" fill="${fill}">${esc(ch)}</text>`;
      });
    } else {
      const total = chars.reduce((a, ch) => a + textWidth(ch, size), 0) + sp * (chars.length - 1);
      let x = lb.x - total / 2;
      for (const ch of chars) {
        const w = textWidth(ch, size);
        out += `<text x="${f(x + w / 2)}" y="${f(lb.y + size * 0.36)}" text-anchor="middle" font-size="${size}" fill="${fill}"${lb.rotate ? ` transform="rotate(${lb.rotate} ${f(lb.x)} ${f(lb.y)})"` : ''}>${esc(ch)}</text>`;
        x += w + sp;
      }
    }
    return out;
  }
  function drawTerrain(map, th, defs) {
    let out = '';
    (map.terrain || []).forEach((t, i) => {
      const type = t.type || 'area';
      if (type === 'hill') {
        // 远山剪影：三层渐隐的山形
        const [x, y, w, h] = t.rect;
        const id = `hill${i}`, col = t.fill || th.hill.fill;
        defs.push(`<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${col}"/><stop offset="1" stop-color="${col}" stop-opacity="0"/></linearGradient>`);
        const P = (a, b) => `${f(x + w * a)} ${f(y + h * b)}`;
        // 官方图的山是一大一小两个圆丘连成的淡色剪影；humps: 1 时只画一个
        out += t.humps === 1
          ? `<path d="M${P(0, 1)}C${P(0.2, 1)} ${P(0.3, 0)} ${P(0.5, 0)}S${P(0.8, 1)} ${P(1, 1)}Z" fill="url(#${id})"/>`
          : `<path d="M${P(0, 1)}C${P(0.14, 1)} ${P(0.2, 0)} ${P(0.33, 0)}C${P(0.45, 0)} ${P(0.5, 0.56)} ${P(0.59, 0.56)}C${P(0.66, 0.56)} ${P(0.7, 0.36)} ${P(0.78, 0.36)}C${P(0.88, 0.36)} ${P(0.92, 1)} ${P(1, 1)}Z" fill="url(#${id})"/>`;
        out += terrainLabel(t.label, th.hill.label);
        return;
      }
      if (type === 'river') {
        const col = t.fill || th.water.fill;
        out += `<path d="${roundedPath(t.points.map((p) => ({ x: p[0], y: p[1], r: p[2] })), t.r == null ? 60 : t.r, false)}" fill="none" stroke="${col}" stroke-width="${t.width || 80}" stroke-linejoin="round" stroke-linecap="${t.cap || 'butt'}"${t.dash ? ` stroke-dasharray="${t.dash}"` : ''}${t.opacity != null ? ` opacity="${t.opacity}"` : ''}/>`;
        out += terrainLabel(t.label, th.water.label);
        return;
      }
      const preset = th[type] || {};
      const fill = t.fill || preset.fill || '#eeeeee';
      const d = shapePath(t);
      const attrs = `fill="${fill}"${t.polygons || t.fillRule ? ` fill-rule="${t.fillRule || 'evenodd'}"` : ''}${t.opacity != null ? ` opacity="${t.opacity}"` : ''}${t.stroke ? ` stroke="${t.stroke}" stroke-width="${t.strokeWidth || 1}"${t.dash ? ` stroke-dasharray="${t.dash}"` : ''}` : ''}`;
      out += `<path d="${d}" ${attrs}/>`;
      const pattern = t.pattern || (type === 'lake' ? 'waves' : null);
      if (pattern) {
        const id = `pat${i}`, pc = t.patternColor || preset.wave || mix(fill, '#000000', 0.12);
        const ww = +preset.waveW || 20, wh = +preset.waveH || 8, po = t.patternOpacity != null ? ` opacity="${+t.patternOpacity}"` : '';
        if (pattern === 'waves') defs.push(`<pattern id="${id}" width="${ww}" height="${wh}" patternUnits="userSpaceOnUse"><path d="M0 ${f(wh / 2)}q${f(ww / 4)}-4.4 ${f(ww / 2)} 0t${f(ww / 2)} 0" fill="none" stroke="${pc}" stroke-width="${+preset.waveStroke || 1.2}"/></pattern>`);
        else if (pattern === 'dots') defs.push(`<pattern id="${id}" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.4" fill="${pc}"/><circle cx="10" cy="10" r="1.4" fill="${pc}"/></pattern>`);
        else if (pattern === 'hatch') defs.push(`<pattern id="${id}" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v10" stroke="${pc}" stroke-width="1.4"/></pattern>`);
        else if (pattern === 'contours') defs.push(`<pattern id="${id}" width="60" height="34" patternUnits="userSpaceOnUse"><path d="M0 8q15-8 30 0t30 0M0 25q15 8 30 0t30 0" fill="none" stroke="${pc}" stroke-width="1"/></pattern>`);
        out += `<path d="${d}" fill="url(#${id})"${po}/>`;
        // 纹理在地名处留空
        if (t.label && !t.label.vertical && t.label.knockout !== false) {
          const lb = t.label, sz = lb.size || 28, n = [...String(lb.text)].length, tw = n * sz + (n - 1) * (lb.spacing == null ? sz * 0.35 : lb.spacing);
          out += `<rect x="${f(lb.x - tw / 2 - 4)}" y="${f(lb.y - sz * 0.62)}" width="${f(tw + 8)}" height="${f(sz * 1.24)}" fill="${fill}"/>`;
        }
      }
      out += terrainLabel(t.label, preset.label || '#ffffff');
    });
    return out;
  }

  function drawLine(L, th) {
    const d = roundedPath(L.pts, L.radius == null ? th.cornerRadius : L.radius, false);
    const w = L.style === 'suburban' && th.suburban.width ? L.width * th.suburban.width / th.lineWidth : L.width;
    const dash = L.dash ? ` stroke-dasharray="${L.dash}"` : '';
    let out = `<path d="${d}" fill="none" stroke="${L.color}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="${L.cap || 'butt'}"${dash}/>`;
    if (L.style === 'suburban') {
      const pale = L.pale || mix(L.color, '#ffffff', th.suburban.paleMix);
      out += `<path d="${d}" fill="none" stroke="${pale}" stroke-width="${f(th.suburban.paleWidth * L.width / th.lineWidth)}" stroke-linejoin="round"${L.cap === 'round' ? ' stroke-linecap="round"' : ''}/>`;
      out += `<path d="${d}" fill="none" stroke="${L.color}" stroke-width="${f(th.suburban.coreWidth * L.width / th.lineWidth)}" stroke-linejoin="round"/>`;
    } else if (L.style === 'planned') {
      out += `<path d="${d}" fill="none" stroke="#ffffff" stroke-width="${w * 0.5}" stroke-linejoin="round"/>`;
    }
    return out;
  }

  // 断头箭头：线路画到图边截断，尖端朝外
  function drawArrows(map) {
    return (map.arrows || []).map((a) => { const w = a.hw || a.w * 0.95 + 4, n = a.w * 0.9 + 7, px = -a.dy, py = a.dx, b = -0.6; const q = (t, h) => `${f(a.x + a.dx * t + px * h)} ${f(a.y + a.dy * t + py * h)}`;
      return `<path d="M${q(b, w)}L${q(n, 0)}L${q(b, -w)}Z" fill="${a.color}"/>`; }).join('');
  }

  // 单向区间：线身上的白色箭头
  const chevron = (x, y, dx, dy, c = '#ffffff') => { const q = (a, h) => `${f(x + dx * a - dy * h)} ${f(y + dy * a + dx * h)}`; return `<path d="M${q(-4, 5)}L${q(3, 0)}L${q(-4, -5)}" fill="none" stroke="${c}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`; };
  const drawOneway = (map) => (map.oneway || []).map((a) => chevron(a.x, a.y, a.dx, a.dy)).join('');

  function drawStation(s, model) {
    const th = model.theme;
    if (s.kind === 'none') return '';
    if (s.kind === 'interchange') {
      const w = s.w || th.interchange.w, h = s.h || th.interchange.h, sw = th.interchange.stroke;
      let ang = s.angle;
      if (ang == null) {
        const dirs = dirsAt(model, s);
        const hz = dirs.some((d) => Math.abs(d[1]) < 0.2), vt = dirs.every((d) => Math.abs(d[0]) < 0.2);
        ang = hz || dirs.length >= 5 ? 0 : vt && dirs.length ? 90 : dirs.length ? Math.atan2(dirs[0][1], dirs[0][0]) * 180 / Math.PI : 0;
        ang = Math.round(ang / 45) * 45; // 自动朝向只取 45° 的倍数
      }
      s._angle = ang;
      return `<rect x="${f(s.x - w / 2 - sw / 2)}" y="${f(s.y - h / 2 - sw / 2)}" width="${f(w + sw)}" height="${f(h + sw)}" rx="${f((h + sw) / 2)}" fill="${th.interchange.fill}" stroke="${th.interchange.color}" stroke-width="${sw}"${ang ? ` transform="rotate(${f(ang)} ${f(s.x)} ${f(s.y)})"` : ''}/>`;
    }
    if (s.kind === 'hub') {
      const r = s.r || th.hub.r;
      return `<circle cx="${f(s.x)}" cy="${f(s.y)}" r="${f(r + th.hub.stroke / 2)}" fill="${th.interchange.fill}" stroke="${th.interchange.color}" stroke-width="${th.hub.stroke}"/>`;
    }
    if (s.kind === 'terminal') {
      const L = model.lines.find((l) => l.id === s.lines[0]);
      return `<circle cx="${f(s.x)}" cy="${f(s.y)}" r="${f(th.terminal.r + th.terminal.ring / 2)}" fill="${th.terminal.fill}" stroke="${L ? L.color : '#888'}" stroke-width="${th.terminal.ring}"/>`;
    }
    // subRing：市域线（条纹线）上的站点加一圈线色细边，免得白点淹没在浅色条纹里
    if (s.ring) return `<circle cx="${f(s.x)}" cy="${f(s.y)}" r="7.6" fill="${th.interchange.fill}" stroke="${th.interchange.color}" stroke-width="${th.hub.stroke}"/>`;   // 连体换乘符号的单线端
    const TL = model.lines.find((l) => l.id === s.lines[0]);
    // 主题开关 stop.outlined：细线和条纹线上的白点带线色圈，底色浅也看得清
    if (TL && th.stop.outlined && TL.width < 14) { const thin = TL.width < 10; return `<circle cx="${f(s.x)}" cy="${f(s.y)}" r="${thin ? 4.9 : 5.2}" fill="#ffffff" stroke="${TL.color}" stroke-width="${thin ? 2.6 : 2.2}"/>`; } // 细线：白点带线色圈
    if (TL && th.stop.outlined && TL.style === 'suburban') return `<circle cx="${f(s.x)}" cy="${f(s.y)}" r="5.6" fill="#ffffff" stroke="${TL.color}" stroke-width="2.4"/>`; // 条纹线底色浅，白点要描边才看得清
    const SL = th.stop.subRing ? model.lines.find((l) => l.id === s.lines[0]) : null;
    return `<circle cx="${f(s.x)}" cy="${f(s.y)}" r="${th.stop.r}" fill="${th.stop.fill}"${SL && SL.style === 'suburban' ? ` stroke="${SL.color}" stroke-width="${+th.stop.subRing}"` : ''}/>`;
  }

  function badgeSvg(text, x, y, color, textColor, th, hOverride, halo) {
    const h = hOverride || th.badge.h, wide = [...text].some(isWide);
    const fs = wide ? h * 0.64 : h * 0.98;
    const ring = halo ? `<rect x="${f(x - 3)}" y="${f(y - 3)}" width="WW" height="${f(h + 6)}" fill="#ffffff"/>` : '';
    // “3bis / 7bis” 这类：数字全高，后缀小字
    const sm = !wide && /^(\d+)([a-z]{2,4})$/.exec(text);
    if (sm) {
      const k = h / th.badge.h, w1 = textWidth(sm[1], fs) * 0.92, fs2 = fs * 0.5, w2 = textWidth(sm[2], fs2) * 0.95;
      const w = w1 + w2 + th.badge.pad * 2.4 * k, by = y + h / 2 + fs * 0.355, x1 = x + th.badge.pad * 1.1 * k;
      return {
        w, h,
        svg: ring.replace('WW', f(w + 6)) + `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${color}"/>` +
          `<text x="${f(x1)}" y="${f(by)}" font-size="${f(fs)}" font-family='${th.badge.font}' fill="${textColor}" textLength="${f(w1)}" lengthAdjust="spacingAndGlyphs">${esc(sm[1])}</text>` +
          `<text x="${f(x1 + w1 + 1)}" y="${f(by)}" font-size="${f(fs2)}" font-family='${th.badge.font}' fill="${textColor}" textLength="${f(w2)}" lengthAdjust="spacingAndGlyphs">${esc(sm[2])}</text>`,
      };
    }
    const nat = textWidth(text, fs) * (wide ? 1 : 0.92);
    const w = wide ? nat + h * (/^JR/.test(text) ? 0.5 : 0.28) :      // “JR”按估算偏窄，两边多留一点
      text.length === 1 ? th.badge.w1 * h / th.badge.h : th.badge.w2 * h / th.badge.h + (text.length > 2 ? (text.length - 2) * h * 0.3 : 0);
    const sx = wide ? 1 : Math.min(1, (w - (/[VWXY]$/.test(text) ? th.badge.pad * 2.2 : th.badge.pad) * 2 * h / th.badge.h) / nat);
    const cx = x + w / 2, by = y + h / 2 + fs * (wide ? 0.36 : 0.355);
    return {
      w, h,
      svg: ring.replace('WW', f(w + 6)) + `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${color}"/>` +
        `<text transform="translate(${f(cx)} ${f(by)}) scale(${f(sx)} 1)" text-anchor="middle" font-size="${f(fs)}" font-family='${wide ? th.label.font : th.badge.font}' fill="${textColor}">${esc(text)}</text>`,
    };
  }
  function lineTextColor(L, th) {
    return L.textColor || (luminance(L.color) > 0.78 ? '#231815' : th.badge.textColor);
  }
  // 线路号徽标：默认贴在两端终点外侧（沿线路延长方向）；延长方向上压到别的线 / 车站 / 徽标时，
  // 依次改试两侧和斜向，取最干净的位置。也可以写死 x,y，或用 dx,dy 在默认位置上微调（此时不再自动避让）。
  function computeBadges(model) {
    const th = model.theme, out = [];
    const segs = [];
    for (const L of model.lines) for (let i = 0; i + 1 < L.pts.length; i++) segs.push([[L.pts[i].x, L.pts[i].y], [L.pts[i + 1].x, L.pts[i + 1].y]]);
    const stBoxes = Object.values(model.stations).filter((s) => s.x != null && s.lines.length).map((s) => { const e = stationExtent(s, th), r = Math.max(e.rx, e.ry); return { id: s.id, x0: s.x - r, x1: s.x + r, y0: s.y - r, y1: s.y + r }; });
    const hit = (a, b) => Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0) > 0 && Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0) > 0;
    for (const L of model.lines) {
      const list = L.badges === undefined ? [{ at: 'start' }, { at: 'end' }] : L.badges || [];
      for (const b of list) {
        const text = b.text || L.name || L.id;
        const tc = lineTextColor(L, th);
        const probe = badgeSvg(text, 0, 0, L.color, tc, th, b.h);
        let x, y;
        if (b.x != null) { x = b.x; y = b.y; }
        else {
          const n = L.pts.length;
          if (n < 2) continue;
          const p = b.at === 'end' ? L.pts[n - 1] : L.pts[0], q = b.at === 'end' ? L.pts[n - 2] : L.pts[1];
          const v = [p.x - q.x, p.y - q.y], l = len(v) || 1, u = [v[0] / l, v[1] / l];
          const st = p.s && model.stations[p.s];
          const e = st ? stationExtent(st, th) : { rx: 0, ry: 0 };
          const reach = Math.max(e.rx, e.ry, th.terminal.r + th.terminal.ring) + th.badge.gap;
          const place = (d) => {
            const half = probe.w / 2 * Math.abs(d[0]) + probe.h / 2 * Math.abs(d[1]);
            return [p.x + d[0] * (reach + half) - probe.w / 2, p.y + d[1] * (reach + half) - probe.h / 2];
          };
          [x, y] = place(u);
          if (b.dx != null || b.dy != null || b.auto === false) { x += b.dx || 0; y += b.dy || 0; }
          else {
            const rot = (a) => { const c = Math.cos(a), sn = Math.sin(a), d = [u[0] * c - u[1] * sn, u[0] * sn + u[1] * c], m = Math.max(Math.abs(d[0]), Math.abs(d[1])); return Math.abs(d[0]) > 0.3 && Math.abs(d[1]) > 0.3 ? [d[0] / m * 0.8, d[1] / m * 0.8] : d; };
            let best = null;
            // 候选：延长方向、两侧、紧贴末段线路的两侧（往回退一点）、四个斜向
            const nrm = [-u[1], u[0]], back = reach + probe.h / 2, sideOff = L.width / 2 + th.badge.gap + (probe.w / 2 * Math.abs(nrm[0]) + probe.h / 2 * Math.abs(nrm[1]));
            const along = (sg) => [p.x - u[0] * back + nrm[0] * sg * sideOff - probe.w / 2, p.y - u[1] * back + nrm[1] * sg * sideOff - probe.h / 2];
            [0, Math.PI / 2, -Math.PI / 2, 'L', 'R', Math.PI / 4, -Math.PI / 4, 3 * Math.PI / 4, -3 * Math.PI / 4].forEach((a, rank) => {
              const [cx, cy] = a === 'L' ? along(1) : a === 'R' ? along(-1) : place(rot(a));
              const box = { x0: cx - 4, y0: cy - 4, x1: cx + probe.w + 4, y1: cy + probe.h + 4 };
              let cost = rank * 0.5;
              for (const sg of segs) if (segBoxHit(sg[0], sg[1], box, th.lineWidth / 2 + 1)) cost += 30;
              for (const sb of stBoxes) if ((!st || sb.id !== st.id) && hit(box, sb)) cost += 30;
              for (const o of out) if (hit(box, o)) cost += 60;
              if (box.x0 < 4 || box.y0 < 4 || box.x1 > model.width - 4 || box.y1 > model.height - 4) cost += 100;
              if (!best || cost < best.cost) best = { cost, x: cx, y: cy };
            });
            x = best.x; y = best.y;
          }
        }
        if (b.center) { x -= probe.w / 2; y -= probe.h / 2; } // center: x,y 给的是徽标中心（比如压在环线上）
        const r = badgeSvg(text, x, y, b.color || L.color, b.textColor || tc, th, b.h, b.halo);
        out.push({ x0: x - 3, y0: y - 3, x1: x + r.w + 3, y1: y + r.h + 3, svg: r.svg });
      }
    }
    return out;
  }

  function drawLabels(model) {
    const th = model.theme;
    let out = '', icons = '';
    for (const s of Object.values(model.stations)) {
      if (s.x == null || !s.lines.length) continue;
      const lb = s._label;
      // 图标
      if (s.icons && s.icons.length) {
        const sz = th.icon.size, gap = th.icon.gap;
        let ix, iy;
        if (s.iconAt) { ix = s.x + s.iconAt.dx; iy = s.y + s.iconAt.dy; }
        else if (lb) {
          const total = s.icons.length * (sz + gap);
          if (lb.anchor === 'end' && !th.icon.before) ix = lb.tx1 + gap;
          else ix = lb.tx0 - total;
          iy = lb.top + (lb.m.nameH + (lb.m.subs.length ? lb.m.subSize : 0)) / 2 - sz / 2;
        } else { ix = s.x + 30; iy = s.y - sz / 2; }
        s.icons.forEach((t, k) => { icons += iconSvg(t, ix + k * (sz + gap), iy, th); });
      }
      if (!lb) continue;
      const m = lb.m, col = (s.label && s.label.color) || th.label.color;
      // halo：实在躲不开线路的站名，垫一圈白边保证可读
      const halo = s.label && s.label.halo ? ' stroke="#ffffff" stroke-width="5" stroke-linejoin="round" paint-order="stroke"' : '';
      let y = lb.top + m.size * 0.84;
      const sx = s.label && s.label.sx;
      m.names.forEach((line, li) => {
        const yy = y + li * m.size * 1.1;
        out += sx && sx !== 1
          ? `<text transform="translate(${f(lb.ax)} ${f(yy)}) scale(${f(sx)} 1)" text-anchor="${lb.anchor}" font-size="${m.size}" font-weight="${th.label.weight}" fill="${col}"${halo}>${esc(line)}</text>`
          : `<text x="${f(lb.ax)}" y="${f(yy)}" text-anchor="${lb.anchor}" font-size="${m.size}" font-weight="${th.label.weight}" fill="${col}"${halo}>${esc(line)}</text>`;
      });
      if (s.tags) {                                             // 合并的换乘点：站名旁边标出它是哪条线的站
        let w = 0; const h = m.size * 0.86, bs = s.tags.map((t) => { const L = model.lines.find((l) => l.id === t && !l.hideInLegend), b = badgeSvg(L.name || L.id, 0, 0, L.color, lineTextColor(L, th), th, h); w += b.w + 2; return [L, b.w]; });
        let bx = lb.anchor === 'end' ? lb.ax - textWidth(m.names[0], m.size) - 3 - w : lb.ax + textWidth(m.names[0], m.size) + 5, by = lb.top + m.size * 0.06;
        if (s.tagTop) { bx = lb.anchor === 'end' ? lb.ax - w + 2 : lb.ax + textWidth(m.names[0], m.size) - w + 2; by = lb.top - h - 1; }
        for (const [L, bw] of bs) { out += badgeSvg(L.name || L.id, bx, by, L.color, lineTextColor(L, th), th, h).svg; bx += bw + 2; }
      }
      y = lb.top + m.nameH + th.label.subGap;
      const ssx = s.label && s.label.subSx;
      for (const t of m.subs) {
        y += m.subSize * 0.86;
        const txt = esc(th.label.subUpper ? t.toUpperCase() : t);
        out += ssx && ssx !== 1
          ? `<text transform="translate(${f(lb.ax)} ${f(y)}) scale(${f(ssx)} 1)" text-anchor="${lb.anchor}" font-size="${m.subSize}" font-family='${th.label.subFont}' fill="${col}"${halo}>${txt}</text>`
          : `<text x="${f(lb.ax)}" y="${f(y)}" text-anchor="${lb.anchor}" font-size="${m.subSize}" font-family='${th.label.subFont}' fill="${col}"${halo}>${txt}</text>`;
        y += m.subSize * 0.26;
      }
      for (const t of m.notes) {
        y += th.label.noteSize * 1.05;
        out += `<text x="${f(lb.ax)}" y="${f(y)}" text-anchor="${lb.anchor}" font-size="${th.label.noteSize}" font-family='${th.label.subFont}' fill="${col}" letter-spacing="0.6">${esc(t.toUpperCase())}</text>`;
        y += th.label.noteSize * 0.2;
      }
    }
    return { icons, text: out };
  }

  // 圆点步行线：两端离换乘符号和线路留空，拐角处必有一点，每段各自匀开；太短就少画几个，不硬挤；压到别的线路就断开，over 则从别的线路上跨过去（点加白边）
  function walkDots(t, a, b, model) {
    const th = model.theme, r = +t.dotR || th.walk.dotR || 2.9, gap = +t.dotGap || th.walk.dotGap || 11.5, clear = 4 + r, col = th.interchange.color;
    const P = [[a.x, a.y], ...(t.via || []), [b.x, b.y]], segs = [], hubs = [];
    const segDist = (p, q) => { const v = sub(q[1], q[0]), l2 = v[0] * v[0] + v[1] * v[1], k = l2 ? Math.max(0, Math.min(1, ((p[0] - q[0][0]) * v[0] + (p[1] - q[0][1]) * v[1]) / l2)) : 0; return len(sub(p, lerp(q[0], q[1], k))); };
    const cross = [];
    for (const L of model.lines) for (let i = 0; i + 1 < L.pts.length; i++) (t.over && !L.stationIdx.some((o) => o.id === t.from || o.id === t.to) ? cross : segs).push([[L.pts[i].x, L.pts[i].y], [L.pts[i + 1].x, L.pts[i + 1].y], L.width / 2]);
    for (const id of [t.from, t.to]) hubs.push(model.stations[id]);
    const blocked = (p) => hubs.some((s) => {
      const d = [p[0] - s.x, p[1] - s.y];
      if (s.kind === 'hub') return len(d) < (s.r || th.hub.r) + th.hub.stroke + clear;
      if (s.kind === 'interchange') { const g = (s._angle == null ? s.angle || 0 : s._angle) * Math.PI / 180, w = (s.w || th.interchange.w) / 2, h = (s.h || th.interchange.h) / 2, x = Math.abs(d[0] * Math.cos(g) + d[1] * Math.sin(g)), y = Math.abs(d[1] * Math.cos(g) - d[0] * Math.sin(g)); return Math.hypot(Math.max(0, x - (w - h)), y) < h + th.interchange.stroke + clear; }
      return len(d) < (s.kind === 'terminal' ? th.terminal.r + th.terminal.ring : 6) + clear;
    }) || segs.some((q) => segDist(p, q) < q[2] + clear - 1);
    const at = [0]; for (let i = 1; i < P.length; i++) at.push(at[i - 1] + len(sub(P[i], P[i - 1])));
    const pos = (s) => { let i = 1; while (i < P.length - 1 && s > at[i]) i++; return lerp(P[i - 1], P[i], (s - at[i - 1]) / (at[i] - at[i - 1] || 1)); };
    const total = at[at.length - 1], runs = []; let start = null;                     // 空出来的几段
    for (let s = 0; s <= total + 0.25; s += 0.5) { const ok = s <= total && !blocked(pos(s)); if (ok && start == null) start = s; if (!ok && start != null) { runs.push([start, s - 0.5]); start = null; } }
    if (start != null) runs.push([start, total]);      // 指定了终点坐标时，末端可以不挨着站
    let out = '';
    for (const [s0, s1] of runs) {
      const g = gap, marks = [s0, ...at.slice(1, -1).filter((s) => s > s0 + g * 0.6 && s < s1 - g * 0.6), s1];
      const dots = []; marks.forEach((m, i) => { if (!i) return; const d = m - marks[i - 1], n = Math.max(marks.length === 2 && d >= 4 * r + 4 ? 2 : 1, Math.round(d / g)); for (let k = i > 1 ? 1 : 0; k <= n; k++) dots.push(marks[i - 1] + (m - marks[i - 1]) * k / n); });
      for (const s of dots) { const p = pos(s); if (cross.some((q) => segDist(p, q) < q[2] + r)) out += `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${f(r + 1.6)}" fill="#ffffff"/>`; out += `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${f(r)}" fill="${col}"/>`; }
    }
    return out;
  }
  const walker = (x, y, k, th) => `<g transform="translate(${f(x)} ${f(y)}) scale(${f(k)})" fill="${th.walk.icon}" color="${th.walk.icon}">${WALKER}</g>`;

  // pick(t) 为假的跳过：一部分步行线垫在线路下面、连体通道画在上面时分两次画
  function drawTransfers(map, model, defs, pick) {
    const th = model.theme;
    let out = '';
    (map.transfers || []).forEach((t, i) => {
      if (pick && !pick(t)) return;
      let a = model.stations[t.from], b = model.stations[t.to];
      if (!a || !b || a.x == null || b.x == null) return;
      if (!t.joint && t.a) a = { x: t.a[0], y: t.a[1] };      // 步行线也可以指定两头的坐标
      if (!t.joint && t.b) b = { x: t.b[0], y: t.b[1] };
      if (t.joint) {                                            // 连体换乘符号：站名不同但互相换乘的两站，用白心短杆连成一个符号（白心画在站点之上，和两头融为一体）
        const p = [t.a ? { x: t.a[0], y: t.a[1] } : { x: a.x, y: a.y }, ...(t.via || []).map((v) => ({ x: v[0], y: v[1] })), t.b ? { x: t.b[0], y: t.b[1] } : { x: b.x, y: b.y }];
        for (let j = 1; j < p.length; j++) { if (Math.abs(p[j].y - p[j - 1].y) < 4) p[j].y = p[j - 1].y; if (Math.abs(p[j].x - p[j - 1].x) < 4) p[j].x = p[j - 1].x; }   // 站点落在弯道上会偏一两个像素，这里拉正
        const d = roundedPath(p, t.r == null ? 10 : t.r, false), w = +t.width || 11, k = th.hub.stroke;
        out += `<path d="${d}" fill="none" stroke="${th.interchange.color}" stroke-width="${f(w)}" stroke-linecap="round"/>`;
        model._joints = (model._joints || '') + `<path d="${d}" fill="none" stroke="${th.interchange.fill}" stroke-width="${f(w - 2 * k)}" stroke-linecap="round"/>`;
        return;
      }
      if (t.dots) { out += walkDots(t, a, b, model); if (t.iconAt) out += walker(t.iconAt[0], t.iconAt[1], t.iconScale || 0.86, th); return; }      // 要出站走一段：深蓝圆点
      if (t.link || t.walk) { // link：站内通道，白心深蓝边的细管；walk：站外步行换乘，点线
        const pd = roundedPath([{ x: a.x, y: a.y }, ...(t.via || []).map((p) => ({ x: p[0], y: p[1] })), { x: b.x, y: b.y }], 10, false), nv = th.interchange.color;
        out += t.link ? `<path d="${pd}" fill="none" stroke="${nv}" stroke-width="9"/><path d="${pd}" fill="none" stroke="#ffffff" stroke-width="4.6"/>` : `<path d="${pd}" fill="none" stroke="${nv}" stroke-width="2.4" stroke-dasharray="1 5.5" stroke-linecap="round"/>`;
        return;
      }
      const id = `walk${i}`;
      const cols = Array.isArray(t.colors) && t.colors.length >= 2 ? t.colors.map((c) => (COLOR_RE.test(c) ? c : '#000000')) : [th.walk.from, th.walk.to];
      defs.push(`<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${f(a.x)}" y1="${f(a.y)}" x2="${f(b.x)}" y2="${f(b.y)}">${cols.map((c, k) => `<stop offset="${f(k / (cols.length - 1))}" stop-color="${esc(c)}"/>`).join('')}</linearGradient>`);
      const via = t.via ? t.via.map((p) => ({ x: p[0], y: p[1] })) : [{ x: a.x, y: b.y }];
      out += `<path d="${roundedPath([{ x: a.x, y: a.y }, ...via, { x: b.x, y: b.y }], t.r == null ? 12 : t.r, false)}" fill="none" stroke="url(#${id})" stroke-width="${+t.width || th.walk.width}" stroke-linecap="round"/>`;
      if (t.icon !== false) {
        const ix = t.iconAt ? t.iconAt[0] : Math.min(a.x, b.x) - 34, iy = t.iconAt ? t.iconAt[1] : (a.y + b.y) / 2 - 18;
        out += `<g transform="translate(${f(ix)} ${f(iy)}) scale(${f(t.iconScale || 1.15)})" fill="${th.walk.icon}" color="${th.walk.icon}">${WALKER}</g>`;
      }
    });
    return out;
  }

  function drawCompass(c, th) {
    const s = (c.size || 102) / 102, col = c.color || th.legend.navy;
    return `<g transform="translate(${f(c.x)} ${f(c.y)}) scale(${f(s)})"><circle r="49.5" fill="none" stroke="${col}" stroke-width="4"/><path d="M0 -47.5L40 72.5 0 50 -40 72.5Z" fill="${col}"/><text y="31" text-anchor="middle" font-size="35" font-weight="300" font-family='"Helvetica Neue",${th.label.subFont}' fill="#fff">N</text></g>`;
  }

  // bottom: 图例栏底边的 y（官方图是底对齐）；不给就用 y 作顶边
  function drawLegend(lg, map, model, defs) {
    const k = lg.scale || 1;                         // scale: 图例栏整体缩放（以左上角为准），给地图腾地方
    if (lg.bottom != null) lg = Object.assign({}, lg, { y: lg.bottom - k * legendBody(Object.assign({}, lg, { y: 0 }), map, model, []).h });
    const r = legendBody(lg, map, model, defs);
    model.legendBox = { x: lg.x, y: lg.y, w: (lg.w || 330) * k, h: r.h * k };
    return k === 1 ? r.svg : `<g transform="translate(${f(lg.x * (1 - k))} ${f(lg.y * (1 - k))}) scale(${f(k)})">${r.svg}</g>`;
  }
  // 图例符号：横排用；分组排法写了 rowKey 也用这一套。x0、split 是左上角，x1 是分隔线右端，每行 kc 个，每个宽 kw
  function legendKey(lg, model, defs, lines, x0, split, x1, kc, kw) {
    const th = model.theme, navy = lg.navy || th.legend.navy, ink = esc(th.legend.text), key = lg.key || []; let out = '';
    const txt = (t, tx, ty, z) => `<text x="${f(tx)}" y="${f(ty)}" font-size="${z}" fill="${ink}">${esc(t)}</text>`;
    const c1 = lines[0].color, c2 = lg.crossColor || (lines[2] || lines[0]).color, c3 = lg.hubColor || (lines[5] || lines[0]).color, nav = th.interchange.color;
    out += `<path d="M${x0} ${f(split)}H${x1}" stroke="${navy}" stroke-opacity="0.25" stroke-width="1.5"/>`;
    // keyStripes：样例里第一条线以外的都画成条纹线
    const strip = (a, b, c) => drawLine({ pts: [{ x: a[0], y: a[1] }, { x: b[0], y: b[1] }], color: c, style: lg.keyStripes && c !== c1 ? 'suburban' : 'urban', width: 15.4 }, th);
    key.forEach((k, i) => {
      const kx = x0 + (i % kc) * kw + (i % kc ? lg.col1 || 0 : 0), ky = split + 6 + 58 * (Math.floor(i / kc) + 0.5);
      if (k.kind === 'icons') { const z = merge(th, { icon: { size: 34, r: 4.5, gap: 3 } }); k.icons.forEach((t, n) => { out += iconSvg(t, kx + (k.center ? 55 - k.icons.length * 38 / 2 - 17 : 0) + n * 38, ky - 17, z); }); }
      else if (k.kind === 'walk' && k.dots) out += [0, 1, 2, 3, 4, 5].map((n) => `<circle cx="${f(kx + 8 + n * 11.5)}" cy="${f(ky)}" r="2.9" fill="${nav}"/>`).join('');
      else if (k.kind === 'walk' && Array.isArray(k.colors) && k.colors.length > 1) {      // 步行线两头是所连两条线的颜色
        defs.push(`<linearGradient id="walkKey">${k.colors.map((c, n) => `<stop offset="${f(n / (k.colors.length - 1))}" stop-color="${COLOR_RE.test(c) ? c : '#000000'}"/>`).join('')}</linearGradient>`);
        out += `<g transform="translate(${f(kx - 2)} ${f(ky - 17)}) scale(1.05)" fill="${th.walk.icon}" color="${th.walk.icon}">${WALKER}</g><rect x="${f(kx + 26)}" y="${f(ky - 4)}" width="46" height="8" rx="4" fill="url(#walkKey)"/>`;
      }
      else if (k.kind === 'walk') out += `<g transform="translate(${f(kx - 2)} ${f(ky - 17)}) scale(1.05)" fill="${th.walk.icon}" color="${th.walk.icon}">${WALKER}</g><rect x="${f(kx + 26)}" y="${f(ky - 4)}" width="46" height="8" rx="4" fill="${k.color || '#c3cf2f'}"/>`;
      else if (k.kind === 'link') {                                  // 两条线上的站用一段渐变步行线相连
        defs.push(`<linearGradient id="linkKey"><stop offset="0" stop-color="${c1}"/><stop offset="0.5" stop-color="${mix(mix(c1, c2, 0.5), '#ffffff', 0.55)}"/><stop offset="1" stop-color="${c2}"/></linearGradient>`);
        out += `<rect x="${f(kx + 8)}" y="${f(ky - 3)}" width="56" height="6" rx="3" fill="url(#linkKey)"/>`;
        for (const [q, c] of [[8, c1], [64, c2]]) out += strip([kx + q, ky - 19], [kx + q, ky + 19], c) + `<circle cx="${f(kx + q)}" cy="${f(ky)}" r="5.2" fill="${th.stop.fill}"/>`;
      }
      else if (k.kind === 'terminal' && k.left) out += `<rect x="${f(kx + 14)}" y="${f(ky - 7.7)}" width="58" height="15.4" fill="${c1}"/><circle cx="${f(kx + 14)}" cy="${f(ky)}" r="${th.terminal.r}" fill="${th.terminal.fill}" stroke="${c1}" stroke-width="${th.terminal.ring}"/>`;
      else if (k.kind === 'terminal') out += `<rect x="${f(kx)}" y="${f(ky - 7.7)}" width="52" height="15.4" fill="${c1}"/><circle cx="${f(kx + 54)}" cy="${f(ky)}" r="${th.terminal.r}" fill="${th.terminal.fill}" stroke="${c1}" stroke-width="${th.terminal.ring}"/>`;
      else if (k.kind === 'urban') out += `<rect x="${f(kx)}" y="${f(ky - 7.7)}" width="${lg.sampleW || 72}" height="15.4" rx="7.7" fill="${c1}"/>`;
      else if (k.kind === 'tag') { const L = lines[1] || lines[0], b = badgeSvg(L.name || L.id, 0, 0, L.color, '#fff', th, 22); out += txt('站名', kx - 1, ky + 7.5, 21) + badgeSvg(L.name || L.id, kx + 45, ky - 11, L.color, lineTextColor(L, th), th, 22).svg; }
      else if (k.kind === 'joint') out += [[nav, 22, 11], ['#fff', 17.6, 6.6]].map(([c, d, w]) => `<path d="M${f(kx + 14)} ${f(ky)}h44" stroke="${c}" stroke-width="${w}"/><path d="M${f(kx + 14)} ${f(ky)}h0M${f(kx + 58)} ${f(ky)}h0" stroke="${c}" stroke-width="${d}" stroke-linecap="round"/>`).join('');
      else if (k.kind === 'cut') { const c = k.color || c1; out += strip([kx, ky], [kx + 48, ky], c) + drawArrows({ arrows: [{ x: kx + 48, y: ky, dx: 1, dy: 0, w: 15.4, color: c }] }); }      // 线路继续，未画出
      else if (k.kind === 'oneway') out += `<rect x="${f(kx)}" y="${f(ky - 7.7)}" width="72" height="15.4" fill="${k.color || c1}"/>${chevron(kx + 22, ky, 1, 0)}${chevron(kx + 50, ky, 1, 0)}`;
      else if (k.kind === 'suburban') out += drawLine({ pts: [{ x: kx + 7.7, y: ky }, { x: kx + (lg.sampleW || 72) - 7.7, y: ky }], color: k.color || (lines.find((L) => L.style === 'suburban') || lines[0]).color, style: 'suburban', width: 15.4, cap: 'round' }, th);
      else {
        const hl = k.kind === 'hub' && lg.hubLines;               // 枢纽样例可指定三条线的颜色：横、竖、斜
        if (lg.keyStripes && k.kind !== 'stop') {
          if (hl) out += strip([kx + 15, ky - 21], [kx + 57, ky + 21], hl[2]);
          out += strip([kx, ky], [kx + 72, ky], hl ? hl[0] : c1) + strip([kx + 36, ky - 25], [kx + 36, ky + 25], hl ? c1 : c2);
        } else {
          if (hl) out += `<path d="M${f(kx + 15)} ${f(ky - 21)}L${f(kx + 57)} ${f(ky + 21)}" stroke="${hl[2]}" stroke-width="15.4"/>`;
          out += `<rect x="${f(kx)}" y="${f(ky - 7.7)}" width="72" height="15.4" fill="${hl ? hl[0] : k.kind === 'hub' ? c3 : c1}"/>`;
          if (hl) out += `<rect x="${f(kx + 28.3)}" y="${f(ky - 26)}" width="15.4" height="52" fill="${hl[1]}"/>`;
          else if (k.kind !== 'stop') out += `<rect x="${f(kx + 28.3)}" y="${f(ky - 24)}" width="15.4" height="48" fill="${c2}"/>`;
        }
        out += k.kind === 'stop' ? `<circle cx="${f(kx + 36)}" cy="${f(ky)}" r="5.2" fill="${th.stop.fill}"/>` : k.kind === 'hub' ? `<circle cx="${f(kx + 36)}" cy="${f(ky)}" r="18" fill="#fff" stroke="${nav}" stroke-width="2.2"/>` : `<rect x="${f(kx + 26.5)}" y="${f(ky - 18)}" width="19" height="36" rx="9.5" fill="#fff" stroke="${nav}" stroke-width="2.2"/>`;
      }
      out += txt(k.text, kx + 86 + (+lg.keyTextDx || 0) + (+k.textDx || 0), ky + 7.5, 21);
    });
    return out;
  }
  // layout: 'row'：线路号一行一行横着排（cols 定每行几条），上下对齐成列；左边标识，下面是图例符号，每个占两列
  function legendRow(lg, model, defs) {
    const th = model.theme, navy = lg.navy || th.legend.navy, ink = esc(th.legend.text), x = lg.x, y = lg.y, w = lg.w || 880, left = 196, rh = 54;
    const lines = model.lines.filter((L) => !L.hideInLegend), cols = lg.cols || 4, slot = [], rows = lines.reduce((n, L, i) => { n = i ? n + 1 : 0; if (L.legendBreak) n = Math.ceil(n / cols) * cols; slot[i] = n; return n; }, 0) / cols + 1 | 0, cw = (w - left - 8) / cols;
    // blocks：按运营方分块，每块自带标志，线路排在标志右边；key 从栏的最左边排起
    const blk = {}, nrow = lg.blocks ? Math.max(...lg.blocks.map((B) => (+B.row || 0) + Math.ceil(B.ids.length / B.cols))) : rows, kl = lg.blocks ? 34 : left;
    for (const B of lg.blocks || []) B.ids.forEach((id, n) => { blk[id] = [x + +B.x + (+B.left || 0) + (n % B.cols) * +B.colW, y + 24 + rh * ((+B.row || 0) + Math.floor(n / B.cols) + 0.5)]; });
    const key = lg.key || [], kc = lg.keyCols || Math.max(1, Math.floor(cols / 2)), kw = lg.keyCols ? (w - kl - 8) / kc : cw * 2, krows = Math.ceil(key.length / kc), split = y + 24 + nrow * rh + 6, h = 24 + nrow * rh + 12 + krows * 58 + 14;
    const txt = (t, tx, ty, z) => `<text x="${f(tx)}" y="${f(ty)}" font-size="${z}" fill="${ink}">${esc(t)}</text>`;
    let out = `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${lg.panel || th.legend.panel}"/><rect x="${x}" y="${y}" width="10" height="${h}" fill="${navy}"/>`;
    const bx = x + 10 + (left - 24) / 2, by = y + h / 2 - 34;
    for (const B of lg.blocks || []) if (B.logo) {
      const cx = x + +B.x + 72, cy = y + 24 + nrow * rh / 2;
      out += `<g transform="translate(${f(cx)} ${f(cy - 22)})">${B.logo}</g><text x="${f(cx)}" y="${f(cy + 62)}" text-anchor="middle" font-size="25" fill="${navy}">${esc(B.brand)}</text><text x="${f(cx)}" y="${f(cy + 79)}" text-anchor="middle" font-size="12.5" font-family='${th.label.subFont}' fill="${navy}">${esc(B.brandSub || '')}</text>`;
    }
    for (const B of lg.blocks || []) {
      if (B.rule) out += `<path d="M${f(x + +B.x)} ${f(y + 30)}V${f(split - 12)}" stroke="${navy}" stroke-opacity="0.25" stroke-width="1.5"/>`;      // rule：左边一道竖线，和前一块隔开
      if (B.head) out += txt(B.head, x + +B.x + (+B.left || 0), y + 24 + rh * ((+B.row || 0) - 0.5) + 7.5, 21);      // head：没有标志的块，在线路上方写公司名
    }
    if (lg.logo) out += `<g transform="translate(${f(bx)} ${f(by)}) scale(1.15)">${lg.logo}</g>`;
    if (lg.brand) out += `<text x="${f(bx)}" y="${f(by + 92)}" text-anchor="middle" font-size="31" fill="${navy}">${esc(lg.brand)}</text>`;
    if (lg.brandSub) out += `<text x="${f(bx)}" y="${f(by + 113)}" text-anchor="middle" font-size="14" font-family='${th.label.subFont}' fill="${navy}">${esc(lg.brandSub)}</text>`;
    const bw = Array(cols).fill(0); lines.forEach((L, k) => { const i = slot[k]; if (L.legendText == null && !L.legendOwn) bw[i % cols] = Math.max(bw[i % cols], badgeSvg(L.name || L.id, 0, 0, L.color, '#000', th, 30).w); });   // 每列的“号线”左对齐
    lines.forEach((L, k) => {                                  // legendBreak：这条线另起一行
      const i = slot[k], [lx, ly] = blk[L.id] || [x + left + (i % cols) * cw + (i % cols ? lg.col1 || 0 : 0), y + 24 + rh * (Math.floor(i / cols) + 0.5)], name = L.name || L.id;
      const lw = 12 * Math.min(1, (L.width || th.lineWidth) / th.lineWidth);              // 细线（缆车）在图例里也画细
      out += L.style === 'suburban' ? drawLine({ pts: [{ x: lx + 6, y: ly }, { x: lx + 44, y: ly }], color: L.color, style: 'suburban', pale: L.pale, width: lw, cap: 'round' }, th)
        : `<rect x="${f(lx)}" y="${f(ly - lw / 2)}" width="50" height="${f(lw)}" rx="${f(lw / 2)}" fill="${L.color}"/>`;
      if ((th.stop.outlined && L.width < 14) || (L.style === 'suburban' && (th.stop.outlined || th.stop.subRing) && L.legendText == null) || (L.style === 'suburban' && th.stop.subRing && lw === 12)) out += `<circle cx="${f(lx + 25)}" cy="${f(ly)}" r="4.2" fill="#fff" stroke="${L.color}" stroke-width="2.2"/>`;      // 细线的站点带线色圈，和图上一致
      else if (L.legendText == null || lw === 12) out += `<circle cx="${f(lx + 25)}" cy="${f(ly)}" r="3.8" fill="#fff"/>`;
      if (L.legendText != null) { out += txt(L.legendText, lx + 60, ly + 7.5, 21); return; }      // 只写线名，不画线路号
      const ow = badgeSvg(name, 0, 0, L.color, '#000', th, 30).w, cw0 = lg.tightBadges ? ow : bw[i % cols];   // tightBadges：各行按自己的号牌宽度排，不迁就同列最宽的
      const b = badgeSvg(name, lx + 60 + (lg.badgeLeft || L.legendOwn ? 0 : (cw0 - ow) / 2), ly - 15, L.color, lineTextColor(L, th), th, 30);
      out += b.svg + txt(L.legend != null ? L.legend : '号线', L.legendOwn ? lx + 66 + b.w : lx + 60 + cw0 + 7, ly + 7.5, 21);
    });
    out += legendKey(lg, model, defs, lines, x + kl, split, x + w - 16, kc, kw);
    return { h, svg: out };
  }
  // layout: 'groups'：线路多而杂时按类别分行，每条线只留线样和线号，类别名写在行首
  function legendGroups(lg, model, defs) {
    const th = model.theme, navy = lg.navy || th.legend.navy, ink = esc(th.legend.text), x = lg.x, y = lg.y, w = lg.w;
    const left = 190, gl = 116, rh = 48, cols = lg.cols || 9, cw = (w - left - gl - 10) / cols, nav = th.interchange.color;
    const by = Object.fromEntries(model.lines.filter((L) => !L.hideInLegend).map((L) => [L.id, L]));
    const txt = (t, tx, ty, z) => `<text x="${f(tx)}" y="${f(ty)}" font-size="${z}" fill="${ink}">${esc(t)}</text>`;
    let body = '', r = 0;
    lg.groups.forEach((g, gi) => {
      if (gi) body += `<path d="M${x + left} ${f(y + 18 + r * rh)}H${x + w - 16}" stroke="${navy}" stroke-opacity="0.16" stroke-width="1.2"/>`;
      body += txt(g.text, x + left, y + 18 + rh * (r + 0.5) + 7.5, 22);
      let c = 0;
      g.ids.forEach((id) => {
        const L = by[id]; if (!L) return;
        const long = lg.wide || L.legendText ? 3 : 1;
        if (c + long > cols) { c = 0; r++; }
        const lx = x + left + gl + c * cw, ly = y + 18 + rh * (r + 0.5), lw = Math.max(5, L.width * 0.72);
        body += L.style === 'suburban'
          ? drawLine({ pts: [{ x: lx + 5, y: ly }, { x: lx + 37, y: ly }], color: L.color, style: 'suburban', width: lw * 1.15, cap: 'round' }, th)
          : drawLine({ pts: [{ x: lx, y: ly }, { x: lx + 42, y: ly }], color: L.color, style: L.style, width: lw }, th);
        body += L.legendText ? txt(L.legendText, lx + 52, ly + 7.5, 20) : badgeSvg(L.name || L.id, lx + 50, ly - 15, L.color, lineTextColor(L, th), th, 30).svg;
        if (L.legendNote) { body += lg.wide ? txt(L.legendNote, lx + 82, ly + 7.5, 20) : txt(L.legendNote, lx + 90, ly + 7, 18); if (!lg.wide) c++; }
        c += long;
      });
      r++;
    });
    const split = y + 18 + r * rh + 4, key = lg.key || [], kc = lg.keyCols || 4, kw = (w - left - 8) / kc, h = split - y + 58 * Math.ceil(key.length / kc) + 12;
    const a = by['12'] || model.lines[0], b = by['1'] || model.lines[1], c2 = by['2'] || a;
    if (lg.rowKey) body += legendKey(lg, model, defs, Object.values(by), x + left, split, x + w - 16, kc, kw);
    else {
    body += `<path d="M${x + left} ${f(split)}H${x + w - 16}" stroke="${navy}" stroke-opacity="0.35" stroke-width="1.6"/>`;
    const ring = (cx, cy, rr) => `<circle cx="${f(cx)}" cy="${f(cy)}" r="${rr}" fill="#fff" stroke="${nav}" stroke-width="2.2"/>`;
    key.forEach((k, i) => {
      const kx = x + left + (i % 4) * kw, ky = split + 6 + 58 * (Math.floor(i / 4) + 0.5), mx = kx + 36;
      if (k.kind === 'joint') body += [[nav, 20.2, 9], ['#fff', 15.8, 4.6]].map(([c, d, wd]) => `<path d="M${f(kx + 10)} ${f(ky)}h52" stroke="${c}" stroke-width="${wd}"/><path d="M${f(kx + 10)} ${f(ky)}h0M${f(kx + 62)} ${f(ky)}h0" stroke="${c}" stroke-width="${d}" stroke-linecap="round"/>`).join('');      // 和图上一样：通道和气泡连成一体
      else if (k.kind === 'link') body += `<path d="M${f(kx + 8)} ${f(ky)}h56" stroke="${nav}" stroke-width="9"/><path d="M${f(kx + 8)} ${f(ky)}h56" stroke="#fff" stroke-width="4.6"/>${ring(kx + 8, ky, 9)}${ring(kx + 64, ky, 9)}`;
      else if (k.kind === 'oneway') body += `<rect x="${f(kx)}" y="${f(ky - 7.7)}" width="72" height="15.4" fill="${(by['10'] || b).color}"/>${chevron(kx + 22, ky, 1, 0)}${chevron(kx + 50, ky, 1, 0)}`;
      else if (k.kind === 'icons') { const z = merge(th, { icon: { size: 34, r: 4.5, gap: 3 } }); k.icons.forEach((t, n) => { body += iconSvg(t, kx + n * 38, ky - 17, z); }); }
      else if (k.kind === 'walkline' && k.dots) body += [0, 1, 2, 3, 4, 5].map((n) => `<circle cx="${f(kx + 10 + n * 10)}" cy="${f(ky)}" r="2.5" fill="${nav}"/>`).join('');
      else if (k.kind === 'walkline') body += `<path d="M${f(kx + 2)} ${f(ky)}h68" fill="none" stroke="${nav}" stroke-width="2.4" stroke-dasharray="1 5.5" stroke-linecap="round"/>`;
      else if (k.kind === 'cut') body += `<rect x="${f(kx)}" y="${f(ky - 5)}" width="52" height="10" fill="${a.color}"/><path d="M${f(kx + 50)} ${f(ky - 13)}L${f(kx + 72)} ${f(ky)}L${f(kx + 50)} ${f(ky + 13)}Z" fill="${a.color}"/>`;
      else {
        body += `<rect x="${f(kx)}" y="${f(ky - 7.7)}" width="72" height="15.4" fill="${b.color}"/>`;
        if (k.kind === 'hub') body += `<path d="M${f(kx + 15)} ${f(ky - 21)}l42 42" stroke="${c2.color}" stroke-width="15.4"/>`;
        if (k.kind !== 'stop') body += `<rect x="${f(mx - 7.7)}" y="${f(ky - 24)}" width="15.4" height="48" fill="${a.color}"/>`;
        body += k.kind === 'stop' ? `<circle cx="${f(mx)}" cy="${f(ky)}" r="5.2" fill="${th.stop.fill}"/>`
          : k.kind === 'hub' ? ring(mx, ky, 17)
          : `<rect x="${f(mx - 9.5)}" y="${f(ky - 18)}" width="19" height="36" rx="9.5" fill="#fff" stroke="${nav}" stroke-width="2.2"/>`;
      }
      body += txt(k.text, kx + 88, ky + 7.5, 21);
    });
    }
    const bx = x + 10 + (left - 24) / 2, my = y + h / 2 + (lg.logo ? 62 : 0);
    const head = `<rect x="${x}" y="${f(y)}" width="${w}" height="${f(h)}" fill="${lg.panel || th.legend.panel}"/><rect x="${x}" y="${f(y)}" width="10" height="${f(h)}" fill="${navy}"/>`
      + (lg.logo ? `<g transform="translate(${f(bx)} ${f(my - 92)}) scale(1.05)">${lg.logo}</g>` : '') + `<text x="${f(bx)}" y="${f(my)}" text-anchor="middle" font-size="31" fill="${navy}">${esc(lg.brand || '')}</text><text x="${f(bx)}" y="${f(my + 21)}" text-anchor="middle" font-size="13" font-family='${th.label.subFont}' fill="${navy}">${esc(lg.brandSub || '')}</text>`;
    return { h, svg: head + body };
  }
  function legendBody(lg, map, model, defs) {
    if (lg.layout === 'groups') return legendGroups(lg, model, defs);
    if (lg.layout === 'row') return legendRow(lg, model, defs);
    const th = model.theme, navy = lg.navy || th.legend.navy;
    const x = lg.x, y = lg.y, w = lg.w || 330;
    const lines = model.lines.filter((L) => !L.hideInLegend);
    const rowH = lg.rowH || 40;
    let cy = y, body = '';
    const head = lg.headH == null ? 116 : lg.headH;
    body += `<rect x="${x}" y="${cy}" width="${w}" height="${head}" fill="${navy}"/>`;
    cy += head;
    // 标识
    if (lg.logo) {
      body += `<g transform="translate(${f(x + w / 2)} ${f(cy + 54)})">${lg.logo}</g>`;
      cy += 110;
    } else cy += 20;
    if (lg.brand) {
      body += `<text x="${f(x + w / 2)}" y="${f(cy + 34)}" text-anchor="middle" font-size="31" fill="${navy}">${esc(lg.brand)}</text>`;
      if (lg.brandSub) body += `<text x="${f(x + w / 2)}" y="${f(cy + 52)}" text-anchor="middle" font-size="13.5" font-family='${th.label.subFont}' fill="${navy}" letter-spacing="0.3">${esc(lg.brandSub)}</text>`;
      cy += 110;
    }
    // “Map 运营线路图” 竖排标题
    if (lg.title) {
      const cxm = x + w / 2;
      body += `<circle cx="${f(cxm)}" cy="${f(cy + 46)}" r="47.5" fill="none" stroke="${navy}" stroke-width="4"/><text x="${f(cxm)}" y="${f(cy + 58)}" text-anchor="middle" font-size="37" font-family='${th.label.subFont}' fill="${navy}" letter-spacing="1.5">Map</text>`;
      cy += 106 + (+lg.titleDy || 0);
      const chars = [...lg.title], cs = lg.titleSize || 46;
      chars.forEach((ch, i) => { body += `<text x="${f(cxm + 18)}" y="${f(cy + i * (cs + 1) + cs * 0.86)}" text-anchor="middle" font-size="${cs}" fill="${navy}">${esc(ch)}</text>`; });
      if (lg.titleSub) body += `<text transform="translate(${f(cxm - 32)} ${f(cy + 4)}) rotate(90)" font-size="24" font-family='${th.label.subFont}' fill="${navy}">${esc(lg.titleSub)}</text>`;
      cy += chars.length * (cs + 1) + 31 - (+lg.titleDy || 0);
    }
    const bar = (label) => {
      const bw = w - 92, bx = x + 46;
      const ch = [...label], step = ch.length <= 2 ? 101 : 25;
      const s = `<path d="M${bx} ${cy}h${bw}v${34}l-14 14H${bx}z" fill="${navy}"/>` + ch.map((c, i) => `<text x="${f(bx + bw / 2 + (i - (ch.length - 1) / 2) * step)}" y="${f(cy + 33)}" text-anchor="middle" font-size="22" fill="#fff">${esc(c)}</text>`).join('');
      cy += 83;
      return s;
    };
    body += bar(lg.linesTitle || '地铁线路号');
    for (const L of lines) {
      const lx = x + 56, lw = 106, ly = cy + (+L.legendDy || 0), sy = ly + (L.alias ? 17 : 0); // 有别名的线，线样居中于两行之间
      const seg = { pts: [{ x: lx + 7, y: sy }, { x: lx + lw - 7, y: sy }], color: L.color, style: L.style, pale: L.pale, width: 10, cap: 'round', dash: L.dash };
      body += drawLine(seg, merge(th, { suburban: {} }));
      body += `<circle cx="${f(lx + lw / 2)}" cy="${f(sy)}" r="3.4" fill="#fff"/>`;
      const name = L.name || L.id;
      // badgeRight：徽标统一右对齐到这一列（线号长短不一时用），“号线”紧跟其后
      const bw0 = lg.badgeRight != null ? badgeSvg(name, 0, 0, L.color, '#000', th, 24).w : 0;
      const b = badgeSvg(name, lg.badgeRight != null ? x + lg.badgeRight - bw0 : x + (name.length > 1 ? 203 : 211), ly - 12, L.color, lineTextColor(L, th), th, 24);
      body += b.svg;
      const suffix = L.legend != null ? L.legend : lg.suffix == null ? '号线' : lg.suffix;
      body += `<text x="${f(lg.badgeRight != null ? x + lg.badgeRight + 8 : lg.suffixX != null ? x + lg.suffixX : Math.max(x + 233, x + 203 + b.w + 6))}" y="${f(ly + 6.5)}" font-size="18" fill="${esc(th.legend.text)}">${esc(suffix)}</text>`;
      cy += rowH;
      if (L.alias) {
        const a = badgeSvg(L.alias, x + 203, ly + 19, L.color, lineTextColor(L, th), th, 30);
        body += a.svg;
        cy += 37;
      }
    }
    cy += 1;
    body += bar(lg.keyTitle || '图标');
    const key = lg.key || [
      { kind: 'stop', text: '车站' }, { kind: 'interchange', text: '换乘站' }, { kind: 'hub', text: '换乘枢纽' },
      { kind: 'urban', text: '市区线路' }, { kind: 'suburban', text: '市域线路' }, { kind: 'icons', icons: ['airport', 'rail', 'coach'], text: '机场/火车站/\n长途汽车站' }, { kind: 'walk', text: '出站换乘' },
    ];
    const urb = lines.filter((L) => L.style !== 'suburban');
    const c1 = urb[0] || lines[0], c2 = lines.find((L) => L.style === 'suburban') || lines[lines.length - 1];
    const cv = urb[2] || urb[1] || c1, ch = urb[5] || urb[1] || c1; // 竖线 / 枢纽横带的示例颜色
    const kx = x + 110, tx = x + 185, ks = 19;
    const lab = (k, yy) => String(k.text).split('\n').map((t, i, arr) => `<text x="${tx}" y="${f(yy + 7 + (i - (arr.length - 1) / 2) * 25)}" font-size="${ks}" fill="${esc(th.legend.text)}">${esc(t)}</text>`).join('');
    let vbar = '', late = ''; // late：要压在竖条之上的站点圆点
    const stationKinds = key.filter((k) => ['stop', 'interchange', 'hub'].includes(k.kind));
    if (stationKinds.length) {
      const hgt = { stop: 43, interchange: 53, hub: 52 };
      const total = stationKinds.reduce((a, k) => a + hgt[k.kind], 0);
      vbar = `<rect x="${kx - 16.5}" y="${cy - 13}" width="33" height="${total}" fill="${cv.color}"/>`;
    }
    cy += 2;
    for (const k of key) {
      if (k.kind === 'stop') { if (!key.some((q) => q.kind === 'interchange')) body += vbar; late += `<circle cx="${kx}" cy="${cy}" r="4.5" fill="${th.stop.fill}"/>`; body += lab(k, cy); cy += 43; }
      else if (k.kind === 'interchange') { body += `<rect x="${kx - 53}" y="${cy - 16.5}" width="106" height="33" fill="${c1.color}"/>${vbar}<rect x="${kx - 8}" y="${cy - 16}" width="16" height="32" rx="8" fill="#fff" stroke="${th.interchange.color}" stroke-width="2.5"/>` + lab(k, cy); cy += 53; }
      else if (k.kind === 'hub') { body += `<rect x="${kx - 53}" y="${cy - 16.5}" width="106" height="33" fill="${ch.color}"/><rect x="${kx - 16.5}" y="${cy - 16.5}" width="33" height="33" fill="${cv.color}"/><circle cx="${kx}" cy="${cy}" r="13" fill="#fff" stroke="${th.interchange.color}" stroke-width="2.5"/>` + lab(k, cy); cy += 70; }
      else if (k.kind === 'urban') { body += `<rect x="${kx - 53}" y="${cy - 5}" width="106" height="10" rx="5" fill="${c1.color}"/>` + lab(k, cy); cy += 55; }
      else if (k.kind === 'suburban') { body += drawLine({ pts: [{ x: kx - 48, y: cy }, { x: kx + 48, y: cy }], color: c2.color, style: 'suburban', pale: c2.pale, width: 10, cap: 'round' }, th) + lab(k, cy); cy += 59; }
      else if (k.kind === 'icons') { const th2 = merge(th, { icon: { size: 28, r: 4, gap: 3 } }); k.icons.forEach((t, i) => { body += iconSvg(t, kx - 47 + i * 32, cy - 14, th2); }); body += lab(k, cy); cy += 68; }
      else if (k.kind === 'walk') { defs.push(`<linearGradient id="lgwalk"><stop offset="0" stop-color="${esc(th.walk.from)}"/><stop offset="1" stop-color="${esc(th.walk.to)}"/></linearGradient>`); body += `<g transform="translate(${kx - 50} ${cy - 15}) scale(0.95)" fill="${th.walk.icon}" color="${th.walk.icon}">${WALKER}</g><rect x="${kx - 20}" y="${cy - 4.5}" width="72" height="9" fill="url(#lgwalk)"/>` + lab(k, cy); cy += 50; }
      else if (k.kind === 'swatch') {
        const sw = `x="${kx - 53}" y="${cy - 12}" width="106" height="24" rx="${k.r == null ? 5 : k.r}"`;
        body += `<rect ${sw} fill="${k.fill}"${k.stroke ? ` stroke="${k.stroke}"` : ''}/>`;
        if (k.pattern) {
          const pid = `kpat${cy | 0}`, pc = k.patternColor || '#999999';
          if (k.pattern === 'hatch') defs.push(`<pattern id="${pid}" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v10" stroke="${pc}" stroke-width="1.4"/></pattern>`);
          else if (k.pattern === 'dots') defs.push(`<pattern id="${pid}" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.4" fill="${pc}"/><circle cx="10" cy="10" r="1.4" fill="${pc}"/></pattern>`);
          else defs.push(`<pattern id="${pid}" width="20" height="8" patternUnits="userSpaceOnUse"><path d="M0 4q5-4.4 10 0t10 0" fill="none" stroke="${pc}" stroke-width="1.2"/></pattern>`);
          body += `<rect ${sw} fill="url(#${pid})"/>`;
        }
        body += lab(k, cy); cy += 50;
      }
      else if (k.kind === 'dash') { body += `<path d="M${kx - 53} ${cy}h106" stroke="${k.stroke || '#999999'}" stroke-width="${+k.width || 4}"${k.dash ? ` stroke-dasharray="${k.dash}"` : ''} fill="none"/>` + lab(k, cy); cy += 50; }
      else if (k.kind === 'icon') { const th2 = merge(th, { icon: { size: 28, r: 4, gap: 3 } }); body += iconSvg(k.icon, kx - 14, cy - 14, th2) + lab(k, cy); cy += 50; }
    }
    body += late;
    const h = lg.h || cy - y - 7;
    return { h, svg: `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${lg.panel || th.legend.panel}"/>` + body };
  }

  function drawTitle(t, th) {
    if (!t) return '';
    let out = '';
    const col = t.color || th.title.color;
    if (t.text) {
      const size = t.size || 200, chars = [...t.text];
      const sp = t.spacing == null ? size * 0.1 : t.spacing;
      const total = chars.reduce((a, ch) => a + textWidth(ch, size), 0) + sp * (chars.length - 1);
      let x = t.x - total / 2;
      for (const ch of chars) {
        const w = textWidth(ch, size);
        out += `<text x="${f(x + w / 2)}" y="${f(t.y)}" text-anchor="middle" font-size="${size}" font-weight="${t.weight || 500}" font-family='${th.title.font}' fill="${col}">${esc(ch)}</text>`;
        x += w + sp;
      }
    }
    if (t.sub) out += `<text x="${f(t.subX == null ? t.x : t.subX)}" y="${f(t.subY || t.y + (t.subSize || 100) * 1.25)}" text-anchor="${t.subAnchor === 'start' ? 'start' : 'middle'}" font-size="${t.subSize || 100}" font-family='${th.title.subFont}' fill="${col}" letter-spacing="${t.subSpacing == null ? 2 : t.subSpacing}">${esc(t.sub)}</text>`;
    return out;
  }

  // ───────────────────────────── 主入口 ─────────────────────────────
  function render(map, opts) {
    opts = opts || {};
    map = sanitize(map);
    const model = resolve(map);
    const th = model.theme;
    model.badges = computeBadges(model);
    placeLabels(model);
    const W = map.meta.width, H = map.meta.height;
    const defs = [];
    const terrain = drawTerrain(map, th, defs);
    // 线路绘制顺序：数组靠后的压在上面；可用 z 覆盖
    const ordered = model.lines.map((L, i) => ({ L, z: L.z == null ? i : L.z })).sort((a, b) => a.z - b.z).map((o) => o.L);
    // 主题开关 joinBranches：条纹线的主线和支线分三遍画（外边、浅芯、中线），分叉处条纹连通，不会像胶带贴上去
    const linesSvg = ordered.map((L, i) => {
      if (!th.joinBranches || L.style !== 'suburban') return drawLine(L, th);
      const grp = ordered.filter((M) => M.id === L.id);
      if (grp.length === 1) return drawLine(L, th);
      if (ordered.findIndex((M) => M.id === L.id) !== i) return '';
      const parts = grp.map((M) => drawLine(M, th).match(/<path[^>]*\/>/g));
      return [0, 1, 2].map((n) => parts.map((p) => p[n] || '').join('')).join('');
    }).join('');
    const tl = map.transfers || [], mixed = tl.some((t) => t.under) && !tl.every((t) => t.under);
    const walks = mixed ? drawTransfers(map, model, defs, (t) => t.under) : '', transfers = drawTransfers(map, model, defs, mixed ? (t) => !t.under : null);
    const order = { stop: 0, terminal: 1, interchange: 2, hub: 3 };
    const st = Object.values(model.stations).filter((s) => s.x != null && s.lines.length).sort((a, b) => (order[a.kind] || 0) - (order[b.kind] || 0));
    const stationsSvg = drawArrows(map) + drawOneway(map) + (map.mapIcons || []).map((i) => iconSvg(i.kind, i.x, i.y, th)).join('') + st.map((s) => drawStation(s, model)).join('') + (model._joints || '');
    const badges = model.badges.map((b) => b.svg).join('');
    const labels = drawLabels(model);
    const fu = map.furniture || {};
    let furniture = drawTitle(fu.title, th);
    if (fu.legend) furniture += drawLegend(fu.legend, map, model, defs);
    if (fu.compass) {
      let c = fu.compass;
      // onLegend: 指北针居中压在图例栏顶上方（间隔 onLegend 像素）
      if (c.onLegend != null && model.legendBox) { const k = (c.size || 102) / 102; c = Object.assign({}, c, { x: model.legendBox.x + model.legendBox.w / 2, y: model.legendBox.y - c.onLegend - 72.5 * k }); }
      furniture += drawCompass(c, th);
    }
    for (const n of fu.notes || []) furniture += `<text x="${n.x}" y="${n.y}" text-anchor="${n.anchor || 'start'}" font-size="${n.size || 16}" fill="${n.color || th.label.color}"${n.font ? ` font-family='${n.font}'` : ''}>${esc(n.text)}</text>`;
    const extra = opts.overlay || '';
    const svg =
      `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family='${th.label.font}'>` +
      (defs.length ? `<defs>${defs.join('')}</defs>` : '') +
      `<rect width="${W}" height="${H}" fill="${opts.background || map.meta.background || th.background}"/>` +
      // opts.layers：只画指定的图层（自检工具用它把“站名”和“其余内容”分开渲染）
      // transfers 全部写了 under: true 时，步行线垫在线路下面
      [['terrain', terrain], ...((map.transfers || []).length && map.transfers.every((t) => t.under) ? [['transfers', transfers], ['lines', linesSvg]] : [...(mixed ? [['walks', walks]] : []), ['lines', linesSvg], ['transfers', transfers]]), ['stations', stationsSvg], ['badges', badges], ['icons', labels.icons], ['labels', labels.text], ['furniture', furniture]]
        .filter(([id]) => !opts.layers || opts.layers.includes(id)).map(([id, body]) => `<g id="${id}">${body}</g>`).join('') + `${extra}</svg>`;
    if (opts.withModel) return { svg, model };
    return svg;
  }

  return { render, resolve, placeLabels, roundedPath, textWidth, sanitize, sanitizeSvg, THEMES, ICONS, version: '1.1.0' };
});
