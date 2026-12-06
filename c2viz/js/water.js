// c2viz/js/water.js: the water and what people set in it, as one unit (W-113): a weir across its river in its sections, the other
// monuments (a cairn, a standing stone, a carved post), gear set in the land or the water (traps, gill nets, set lines, snares), and
// the water's own life: fish rising by the body's stock (D2-229), a run passing by the river's year (wild.river), ice (wild/water.py).
// Every state drawn is the engine's (viz.json: buildings' monument, sections, level, gap; things' set; days' waters; parcels' ice);
// where on its water a weir or a trap stands is a presentation choice, named in ENGINE.md §16.
(function (X) {
  "use strict";
  const { hstr, rng } = X;
  const MAT = { timber: ["#5a3a22", "#8a6a3a"], wattle: ["#6e4a28", "#a0804a"], stone: ["#7a7a82", "#a4a4ac"] };
  // ---------------------------------------------------------------------------------------------------- where a weir stands
  // across the river where it runs through the weir's parcel, nearest the parcel's middle (a presentation choice: the engine holds the
  // parcel, not the spot); a water parcel with no river: across its narrowest middle, east to west
  function weirPlace(P0, i) {
    const inI = (x, y) => P0.reg(x, y) === i, [cx, cy] = P0.centre[i] || P0.mid;
    let best = null, bd = 1e18;
    for (const c of P0.courses || []) c.line.forEach(([x, y], k) => { const dd = (x - cx) ** 2 + (y - cy) ** 2 + (inI(x, y) ? 0 : 4e4); if (dd < bd) { bd = dd; best = { c, k }; } });
    if (best && bd < 9e4) {
      const L = best.c.line, a = L[Math.max(0, best.k - 4)], b = L[Math.min(L.length - 1, best.k + 4)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      const tx = (b[0] - a[0]) / l, ty = (b[1] - a[1]) / l, [x, y] = L[best.k], half = best.c.half + 3;
      return { x: Math.round(x - half - 2), y: Math.round(y - half - 2), w: Math.round(2 * half + 4), h: Math.round(2 * half + 4), fits: true, weir: { cx: x, cy: y, tx, ty, nx: -ty, ny: tx, half } };
    }
    return { x: Math.round(cx - 8), y: Math.round(cy - 3), w: 16, h: 6, fits: true, weir: { cx, cy, tx: 0, ty: 1, nx: 1, ny: 0, half: 6 } };
  }
  // ---------------------------------------------------------------------------------------------------- a weir, and the other monuments
  // a weir: two rows of stakes and hurdles across the water, section by section in its own material (a stone footing grey beneath),
  // gapped by its level (gappy and worse: lengths missing; ruined: stumps), its gap a break in the middle when open, white water below
  function drawWeir(P, wp, b) {
    const W = wp.weir, secs = (b.sections && b.sections.length) ? b.sections : [{ m: b.structure || "timber", level: b.level ?? 5, foot: false }];
    const span = 2 * W.half + 2, R = rng(hstr(b.name || "weir")), done = new Set();
    const put = (x, y, c, k = 1) => { x = Math.round(x); y = Math.round(y); const key = x + "," + y + "," + k; if (done.has(key)) return; done.add(key);
      if (k < 1) P.mix(x, y, c, k); else P.put(x, y, c); };
    const gone = {}; for (let t = -W.half - 1; t <= W.half + 1; t++) {                              // which lengths are gone, decided per length
      const s = secs[Math.min(secs.length - 1, Math.floor((t + W.half + 1) / span * secs.length))], lv = s.level ?? 5;
      gone[t] = (b.gap === "open" && Math.abs(t) <= 1) || (lv <= 0 && (t & 1)) || (lv <= 2 && R() < (lv <= 1 ? 0.5 : 0.3)); }
    for (let t2 = 2 * (-W.half - 1); t2 <= 2 * (W.half + 1); t2++) {                                // half steps: an unbroken line on a slant
      const t = Math.round(t2 / 2); if (gone[t]) continue;
      const s = secs[Math.min(secs.length - 1, Math.floor((t + W.half + 1) / span * secs.length))], lv = s.level ?? 5, col = MAT[s.m] || MAT.timber;
      const x = W.cx + W.nx * t2 / 2, y = W.cy + W.ny * t2 / 2;
      if (s.foot) put(x + W.tx * 1.5, y + W.ty * 1.5, MAT.stone[0]);
      put(x, y, (t & 1) ? col[1] : col[0]); put(x - W.tx, y - W.ty, (t & 1) ? col[0] : col[1]);   // the hurdles, two courses thick
      if (lv > 0 && !(t % 3) && !(t2 & 1)) { put(x - W.tx * 2, y - W.ty * 2, "#3a2614"); put(x + W.tx, y + W.ty, "#3a2614"); }   // a stake through them
      if (!(t2 & 1) && R() < 0.5) put(x + W.tx * 2, y + W.ty * 2, "#ffffff", 0.6);                // white water below it
    }
  }
  function drawMonument(P, x0, y0, b, k = 1) {
    const m = b.monument, lv = b.level ?? 5;
    if (m === "cairn") { const pts = [[-3, 0], [-2, 0], [-1, 0], [0, 0], [1, 0], [2, 0], [3, 0], [-2, -1], [-1, -1], [0, -1], [1, -1], [2, -1], [-1, -2], [0, -2], [1, -2], [0, -3]];
      pts.forEach(([a, c], j) => { if (lv <= 2 && c < -1) return; P.put(x0 + 4 + a, y0 + 7 + c, j % 3 ? "#a4a4ac" : "#c8c8cc"); }); return; }
    if (m === "standing stone") { for (let y = 0; y < Math.round(12 * k); y++) for (let x = 0; x < 3; x++) P.put(x0 + 1 + x, y0 + y + (y === 0 && x !== 1 ? 1 : 0), x === 0 ? "#c8c8cc" : x === 2 ? "#86868e" : "#a4a4ac");
      for (let x = -1; x <= 4; x++) P.dark(x0 + x, y0 + Math.round(12 * k), 0.3); return; }
    if (m === "carved post") { for (let y = 0; y < Math.round(12 * k); y++) P.put(x0 + 1, y0 + y, y % 3 === 1 ? "#4a2f1c" : "#8a5a2a"); P.put(x0 + 1, y0, "#c9a45a"); P.dark(x0 + 2, y0 + Math.round(12 * k), 0.3); return; }
    P.put(x0, y0, "#8a5a2a");                                                                      // a monument the renderer has no look for
  }
  const MONUMENT_SHAPE = { cairn: [9, 8], "standing stone": [5, 13], "carved post": [3, 13], weir: [6, 6] };
  // ---------------------------------------------------------------------------------------------------- gear set in the land or the water
  function drawSet(P, x, y, t) {
    const s = t.set || {}, m = s.method || "", full = (s.holds || 0) > 0;
    if (m === "trap in water") {                                                                   // a wicker trap, its mouth upstream, a stake to find it by
      P.mix(x - 3, y, "#bfe3ee", 0.5); P.mix(x + 3, y, "#bfe3ee", 0.5);
      for (let a = -2; a <= 2; a++) { P.put(x + a, y, a === -2 ? "#3a2614" : (a & 1) ? "#8a6a3a" : "#a0804a"); if (Math.abs(a) < 2) P.put(x + a, y - 1, (a & 1) ? "#a0804a" : "#7a5a30"); }
      P.put(x + 2, y - 2, "#5a3a22"); P.put(x + 2, y - 3, "#5a3a22");
      if (full) P.put(x, y - 1, "#c8d4dc");
      return; }
    if (m === "gill net") { for (let a = -5; a <= 5; a++) P.put(x + a, y, (a & 1) ? "#e8e0c8" : "#c8553d"); P.put(x - 6, y - 1, "#5a3a22"); P.put(x - 6, y, "#5a3a22"); P.put(x + 6, y - 1, "#5a3a22"); P.put(x + 6, y, "#5a3a22");
      if (full) P.put(x, y + 1, "#c8d4dc"); return; }
    if (m === "set line") { P.put(x, y - 2, "#5a3a22"); P.put(x, y - 1, "#5a3a22"); P.put(x, y, "#4a2f1c"); for (let a = 1; a <= 4; a++) P.mix(x + a, y + (a >> 1), "#2a2a2a", 0.5); if (full) P.put(x + 4, y + 2, "#c8d4dc"); return; }
    if (m === "snare") { P.put(x, y, "#5a3a22"); P.put(x, y - 1, "#5a3a22"); P.mix(x + 1, y - 1, "#d8d2c4", 0.8); P.mix(x + 2, y - 1, "#d8d2c4", 0.8); P.mix(x + 1, y - 2, "#d8d2c4", 0.8); if (full) P.put(x + 2, y, "#8a6a48"); return; }
    P.put(x, y, "#5a3a22");
  }
  function setLabel(t, V) {
    const s = t.set || {}, weir = s.weir ? ` at ${(V.static.buildings_ever || {})[s.weir]?.first?.name || "the weir"}` : "";
    return `${s.method || "gear"} set${weir}${s.by ? ` by ${s.by}` : ""}${s.crew && s.crew.length > 1 ? ` (the crew: ${s.crew.join(", ")})` : ""}${s.day != null ? `, day ${s.day}` : ""}${s.holds ? `; holds ${s.holds}` : ""}`;
  }
  // ---------------------------------------------------------------------------------------------------- the water's own life
  // fish rising on each water parcel by its body's stock (S/K: a few rings when thin, many when full); while a run passes (the river's
  // year, `passed`, `band`) dark backs moving upstream along the course, many in a thick band; ice by each parcel's own (edges: a rim
  // along its banks; over: the whole water); a spate (`flow` high) browns the water
  function waterLife(P, V, d, nid, G, ctx, day) {
    const N = X.model(V).nodes[nid], W = G.W, H = G.H, R = rng(hstr("water|" + nid + "|" + day)), wt = d.waters || {}, rv = (wt.river || {})[nid] || {};
    const water = (x, y) => { const i = ctx.at(x, y); return i >= 0 && ctx.LV[i] === 0; };
    const bodyFish = {}; for (const b of Object.values(wt.bodies || {})) for (const p of b.parcels || []) bodyFish[p] = b.fish;
    const thick = Object.values(rv.band || {}).includes("thick"), passing = Object.values(rv.passed || {}).some((v) => v > 0);
    const near = (i, x, y) => { for (let r = 0; r <= 10; r += 2) for (const [a, b] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]]) if (G.reg(x + a, y + b) === i) return true; return false; };
    N.pids.forEach((pid, i) => {
      const dp = d.parcels[pid] || {}; if ((dp.cover || V.static.parcels[pid].cover) !== "water" && !dp.ice) return;
      const pts = []; for (let y = 1; y < H - 1; y += 2) for (let x = 1; x < W - 1; x += 2) if (water(x, y) && near(i, x, y)) pts.push([x, y]);
      if (!pts.length) return;
      if (dp.ice && dp.ice !== "open") {                                                           // ice: the whole water, or a rim
        for (const [x, y] of pts) for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const xx = x + a, yy = y + b; if (!water(xx, yy)) continue;
          const rim = !water(xx + 2, yy) || !water(xx - 2, yy) || !water(xx, yy + 2) || !water(xx, yy - 2);
          if (dp.ice === "over" || rim) P.put(xx, yy, (xx * 3 + yy * 5) % 7 ? "#dcecf4" : "#c4dae6"); }
        if (dp.ice === "over") return; }
      if (rv.flow === "high" || rv.flow === "spate") for (const [x, y] of pts) if (R() < 0.5) P.mix(x, y, "#8a7a5a", 0.35);
      const share = bodyFish[pid] ?? (dp.res || {}).fish ?? 0, rings = Math.round(share * 5) + (passing ? (thick ? 14 : 6) : 0);
      for (let k = 0; k < rings; k++) { const [x, y] = pts[(R() * pts.length) | 0]; for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) if (water(x + a, y + b)) P.mix(x + a, y + b, "#d8f0f8", 0.7); }
      if (passing) for (let k = 0; k < (thick ? 18 : 7); k++) { const [x, y] = pts[(R() * pts.length) | 0]; P.put(x, y, "#2a3440"); if (water(x + 1, y)) P.put(x + 1, y, "#3a4652"); }
    });
  }
  function waterInfo(d, nid, pid) {
    const wt = d.waters || {}, rv = (wt.river || {})[nid], bits = [];
    for (const [k, b] of Object.entries(wt.bodies || {})) if ((b.parcels || []).includes(pid)) bits.push(`${b.kind || "water"}: resident fish ${Math.round((b.fish ?? 0) * 100)}%`);
    if (rv && (d.parcels[pid] || {}).cover === "water") {
      const run = Object.entries(rv.passed || {}).filter(([, v]) => v > 0).map(([k, v]) => `${k} ${Math.round(v)}${(rv.band || {})[k] ? " (" + rv.band[k] + ")" : ""}`);
      bits.push(`the river ${rv.flow || "?"}${rv.ice && rv.ice !== "open" ? ", ice " + rv.ice : ""}`); if (run.length) bits.push("running: " + run.join(", "));
      const gear = (k) => (d.buildings[k] || {}).name || ((d.things[k] || {}).set ? `a ${d.things[k].set.method}` : /^set:/.test(k) ? "gear since lifted" : k);   // by name, not id
      const took = Object.entries(rv.taken || {}).map(([k, v]) => `${gear(k)}: ${Object.entries(v).map(([f, n]) => n + " " + f).join(", ")}`); if (took.length) bits.push("taken: " + took.join("; ")); }
    const ice = (d.parcels[pid] || {}).ice; if (ice && ice !== "open") bits.push("ice: " + ice);
    return bits.join("; ");
  }
  Object.assign(X, { weirPlace, drawWeir, drawMonument, MONUMENT_SHAPE, drawSet, setLabel, waterLife, waterInfo });
})(C2X);
