// ================= board renderer =================
const GRADE_COL = ['#3E9B5B', '#2F7FC9', '#E0B12F', '#E0772F', '#C23A4B'];
const heatCol = g => { // continuous grade -> colour
  const stops = [[-1, '#3E9B5B'], [1, '#2F7FC9'], [2.5, '#E0B12F'], [4, '#E0772F'], [5.5, '#C23A4B'], [7.5, '#6D2A7A']];
  if (g <= stops[0][0]) return stops[0][1];
  for (let k = 0; k < stops.length - 1; k++) if (g <= stops[k + 1][0]) return stops[g - stops[k][0] < stops[k + 1][0] - g ? k : k + 1][1];
  return stops[stops.length - 1][1];
};
const lum = hex => { const n = parseInt(hex.slice(1), 16); return (0.299 * (n >> 16) + 0.587 * (n >> 8 & 255) + 0.114 * (n & 255)) / 255; };
const Board = {
  svg: null, g: {}, vb: null, base: null, onTap: null, holdEls: new Map(), ringFor: new Map(),
  build() {
    const svg = this.svg = $('#board');
    const mk = (tag, attrs, parent) => { const e = document.createElementNS(SVGNS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
    svg.innerHTML = '';
    const gBoard = mk('g', {}, svg);
    mk('rect', { x: 0, y: 0, width: BW, height: BH, rx: 14, fill: 'var(--board)', stroke: 'var(--line)', 'stroke-width': 1, 'vector-effect': 'non-scaling-stroke' }, gBoard);
    // grid labels
    const B = ZK.BOARD;   // columns B-L and rows 1-18 on the 2.44 x 3.66 m board
    for (let c = B.c0; c < B.c0 + B.cols; c++) { const t = mk('text', { class: 'lbl', x: B.x0 + 200 * c, y: BH + 80 }, gBoard); t.textContent = ZK.COLS[c]; }
    for (let r = 1; r <= B.rows; r++) { const t = mk('text', { class: 'lbl', x: -80, y: BH - B.y0 - 200 * (r - 1) }, gBoard); t.textContent = r; }
    // T-nut holes
    let holesSvg = '';
    for (const h of ZK.holes) holesSvg += `<circle class="hole${h.main ? '' : ' sub'}" cx="${h.x}" cy="${BH - h.y}" r="${h.main ? 10 : 7}"/>`;
    mk('g', {}, svg).innerHTML = holesSvg;
    // holds
    const gH = this.g.holds = mk('g', {}, svg);
    let hs = '';
    for (const hole of ZK.placed) {
      const h = hole.hold, P = h.pts;
      const body = 'M' + P.map(p => p[0] + ',' + (-p[1])).join('L') + 'Z';
      let lip = '';
      const n = P.length, on = k => h.lip[(k + n) % n] >= 5;
      let startK = 0; while (startK < n && on(startK)) startK++;
      if (startK < n) {
        for (let k = startK + 1; k <= startK + n; k++) {
          if (on(k) && !on(k - 1)) lip += 'M' + P[(k - 1 + n) % n][0] * 0.8 + ',' + (-P[(k - 1 + n) % n][1] * 0.8);
          if (on(k)) lip += 'L' + P[k % n][0] * 0.8 + ',' + (-P[k % n][1] * 0.8);
        }
      }
      let extra = '';
      if (h.type === 'pocket') extra = `<ellipse class="pocket" cx="0" cy="-29" rx="${(h.fingers || 4) * 7.5 + 2}" ry="9"/>`;
      const F = ZK.FAM[h.fam], dark = lum(F.hex) > 0.55; // pale faces get a dark lip line
      // two-tone like the printed hold: the base colour shows as a rim around the face colour
      hs += `<g class="hold" data-h="${hole.id}" transform="translate(${hole.x},${BH - hole.y}) rotate(${h.rot})"><path class="base" d="${body}" fill="${F.base}" stroke="${F.base}"/><path class="body" d="${body}" fill="${F.hex}" transform="scale(0.88)"/>${lip ? `<path class="lip${dark ? ' dk' : ''}" d="${lip}"/>` : ''}${extra}</g>`;
    }
    gH.innerHTML = hs;
    for (const el of gH.children) this.holdEls.set(+el.dataset.h, el);
    this.g.labels = mk('g', { style: 'display:none' }, svg);
    let ls = '';
    for (const hole of ZK.placed) ls += `<text class="hl" x="${hole.x}" y="${BH - hole.y + Math.max(...hole.hold.dims.slice(0, 2)) / 2 + 40}">${hole.label}</text>`;
    this.g.labels.innerHTML = ls;
    this.g.rings = mk('g', {}, svg);
    this.g.sel = mk('g', {}, svg);
    this.fit();
    this.bindGestures();
    new ResizeObserver(() => this.fit(true)).observe(svg);
  },
  // ---- view box ----
  contentBox() { return { x: -170, y: -50, w: BW + 220, h: BH + 190 }; },
  fit(keep) {
    const r = this.svg.getBoundingClientRect(); if (!r.width || !r.height) return;
    const c = this.contentBox(), ar = r.width / r.height;
    let w = c.w, h = c.h; if (w / h < ar) w = h * ar; else h = w / ar;
    const base = { x: c.x + (c.w - w) / 2, y: c.y + (c.h - h) / 2, w, h };
    if (keep && this.vb && this.base && this.vb.w < this.base.w - 1) {
      const cx = this.vb.x + this.vb.w / 2, cy = this.vb.y + this.vb.h / 2, z = this.vb.w / this.base.w;
      this.base = base; const nw = base.w * z, nh = base.h * z;
      this.vb = this.clamp({ x: cx - nw / 2, y: cy - nh / 2, w: nw, h: nh });
    } else { this.base = base; this.vb = { ...base }; }
    this.apply();
  },
  apply() { const v = this.vb; this.svg.setAttribute('viewBox', `${v.x} ${v.y} ${v.w} ${v.h}`); this.svg.parentNode.classList.toggle('zoomed', !!this.base && v.w < this.base.w - 1); },
  clamp(v) {
    const b = this.base; const w = Math.min(b.w, Math.max(b.w / 5, v.w)), h = w * b.h / b.w;
    const x = Math.min(b.x + b.w - w, Math.max(b.x, v.x)), y = Math.min(b.y + b.h - h, Math.max(b.y, v.y));
    return { x, y, w, h };
  },
  toSvg(cx, cy) { const r = this.svg.getBoundingClientRect(); return { x: this.vb.x + (cx - r.left) / r.width * this.vb.w, y: this.vb.y + (cy - r.top) / r.height * this.vb.h }; },
  zoomAt(f, cx, cy) {
    const r = this.svg.getBoundingClientRect();
    if (cx == null) { cx = r.left + r.width / 2; cy = r.top + r.height / 2; }
    const p = this.toSvg(cx, cy), w = this.vb.w * f, h = this.vb.h * f;
    this.vb = this.clamp({ x: p.x - (cx - r.left) / r.width * w, y: p.y - (cy - r.top) / r.height * h, w, h });
    this.apply();
  },
  bindGestures() {
    const svg = this.svg, pts = new Map(); let pinch = null, pan = null, moved = false, downAt = 0;
    svg.addEventListener('pointerdown', e => {
      svg.setPointerCapture(e.pointerId);
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pts.size === 1) { moved = false; downAt = performance.now(); pan = { x: e.clientX, y: e.clientY, vb: { ...this.vb } }; }
      if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), vb: { ...this.vb }, m: this.toSvg((a.x + b.x) / 2, (a.y + b.y) / 2) };
        moved = true; pan = null;
      }
    });
    svg.addEventListener('pointermove', e => {
      if (!pts.has(e.pointerId)) return;
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      const r = svg.getBoundingClientRect();
      if (pinch && pts.size >= 2) {
        const [a, b] = [...pts.values()], d = Math.hypot(a.x - b.x, a.y - b.y) || 1;
        const w = pinch.vb.w * pinch.d / d, h = w * pinch.vb.h / pinch.vb.w, mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
        this.vb = this.clamp({ x: pinch.m.x - (mx - r.left) / r.width * w, y: pinch.m.y - (my - r.top) / r.height * h, w, h });
        this.apply();
      } else if (pan) {
        const dx = e.clientX - pan.x, dy = e.clientY - pan.y;
        if (Math.hypot(dx, dy) > 7) moved = true;
        if (moved && pan.vb.w < this.base.w - 1) {
          this.vb = this.clamp({ x: pan.vb.x - dx / r.width * pan.vb.w, y: pan.vb.y - dy / r.height * pan.vb.h, w: pan.vb.w, h: pan.vb.h });
          this.apply();
        }
      }
    });
    const up = e => {
      if (!pts.has(e.pointerId)) return;
      pts.delete(e.pointerId);
      if (pts.size < 2) pinch = null;
      if (pts.size === 0) {
        if (!moved && performance.now() - downAt < 600 && e.type === 'pointerup') this.tap(e.clientX, e.clientY);
        pan = null;
      } else if (pts.size === 1) { const [p] = [...pts.values()]; pan = { x: p.x, y: p.y, vb: { ...this.vb } }; }
    };
    svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', up);
    svg.addEventListener('wheel', e => { e.preventDefault(); this.zoomAt(Math.exp(e.deltaY * 0.0015), e.clientX, e.clientY); }, { passive: false });
  },
  tap(cx, cy) {
    const p = this.toSvg(cx, cy), px = this.vb.w / this.svg.getBoundingClientRect().width;
    let best = null, bd = Math.max(115, 26 * px);
    for (const hole of ZK.placed) {
      const d = Math.hypot(hole.x - p.x, (BH - hole.y) - p.y);
      if (d < bd) { bd = d; best = hole; }
    }
    if (best && this.onTap) this.onTap(best);
  },
  // ---- state ----
  paint(mode, deg, heat) { // heat: Map holeId -> 0..1 for the "yours" mode (one hue, stronger = more)
    for (const hole of ZK.placed) {
      const h = hole.hold, el = this.holdEls.get(hole.id).children[1];
      let fill = ZK.FAM[h.fam].hex, op = null;
      if (mode === 'grade') fill = GRADE_COL[h.g];
      else if (mode === 'angle') fill = h.foot ? heatCol(ZK.footGrade(h, deg)) : heatCol(ZK.handGrade(h, deg));
      else if (mode === 'mine') { const v = heat && heat.get(hole.id) || 0; fill = v ? 'var(--chart)' : ZK.FAM[h.fam].hex; op = v ? (0.3 + 0.7 * v).toFixed(2) : null; }
      el.setAttribute('fill', fill);
      if (op) el.setAttribute('fill-opacity', op); else el.removeAttribute('fill-opacity');
    }
  },
  classes(fn) { for (const [id, el] of this.holdEls) el.setAttribute('class', 'hold' + (fn ? fn(id) : '')); },
  labels(on) { this.g.labels.style.display = on ? '' : 'none'; },
  rings(list) {
    let s = '';
    for (const o of list) {
      const hole = o.hole, h = hole.hold, x = hole.x, y = BH - hole.y;
      const r = Math.max(h.dims[0], h.dims[1]) / 2 + 20, role = ZK.ROLE_NAME[o.role], col = `var(--${role})`;
      if (o.role === ZK.ROLE.start) {
        s += `<circle class="ring halo" cx="${x}" cy="${y}" r="${r}"/><circle class="ring halo" cx="${x}" cy="${y}" r="${r + 46}"/>`;
        s += `<circle class="ring c" stroke="${col}" cx="${x}" cy="${y}" r="${r}"/><circle class="ring c" stroke="${col}" cx="${x}" cy="${y}" r="${r + 46}"/>`;
      } else if (o.role === ZK.ROLE.foot) {
        s += `<circle class="ring halo" cx="${x}" cy="${y}" r="${r}"/><circle class="ring c foot" stroke="${col}" cx="${x}" cy="${y}" r="${r}"/>`;
      } else {
        s += `<circle class="ring halo" cx="${x}" cy="${y}" r="${r}"/><circle class="ring c" stroke="${col}" cx="${x}" cy="${y}" r="${r}"/>`;
      }
      if (o.role === ZK.ROLE.start || o.role === ZK.ROLE.finish) {
        const rr = o.role === ZK.ROLE.start ? r + 46 : r, bx = x + rr * 0.72, by = y - rr * 0.72;
        s += `<g class="badge"><circle cx="${bx}" cy="${by}" r="52" fill="${col}" stroke="var(--halo)" stroke-width="2" vector-effect="non-scaling-stroke"/><text x="${bx}" y="${by + 2}">${o.role === ZK.ROLE.start ? t('S') : t('F')}</text></g>`;
      }
    }
    this.g.rings.innerHTML = s;
  },
  select(hole) { // one hole, a list of holes (hold search), or nothing
    const list = !hole ? [] : Array.isArray(hole) ? hole.filter(Boolean) : [hole];
    this.g.sel.innerHTML = list.map(h => `<circle class="sel${list.length > 1 || Array.isArray(hole) ? ' pick' : ''}" cx="${h.x}" cy="${BH - h.y}" r="${(h.hold ? Math.max(h.hold.dims[0], h.hold.dims[1]) / 2 : 20) + 34}"/>`).join('');
  },
  focus(list) { // zoom-free: nothing, kept for future
  },
};
