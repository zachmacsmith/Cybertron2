// c2viz/js/land.js: painting the land from a day's record: ground by level and character, terraces, each parcel by its cover and stocks, fields by crop stage and shares, fences, weather, trees.
(function (X) {
  "use strict";
  const { BIOMES, CROP_PAL, D, PAL, STAGE_PAL, STOPS, TREES, fieldAngle, hstr, model, noise, rng, tree } = X;
  // snow lying on the wild land by its year's mean temperature (a generated world's, °C) and the season: on cold high ground in
  // winter, only the coldest tops in spring and autumn, none in summer short of permanent snow (a presentation rule, ENGINE.md §12)
  const snowLies = (t, season) => season === "winter" ? t < 6 : season === "summer" ? t < -4 : t < 2;
  // paint the land from the day's record (c2viz/model.py): each parcel by its cover that day and its stocks (S/K), crops by the
  // engine's stage and their sown and reaped shares, works, fences, clearing; snow when it lies. `cellNode` and `cellPar` give, per
  // pixel, the place (an index into nids) and the parcel (an index into that place's parcels, -1 the wild); `sc` is pixels per
  // close-up pixel (1 close up, smaller on the region's map)
  function paintLand(P, V, day, W, H, nids, cellNode, cellPar, sc, R, occ, opts) {
    const M = model(V), d = D(V, day), season = (d.calendar || {}).season || "summer", snow = d.places ? nids.some((n) => (d.places[n] || {}).snow) : !!d.snow, sdays = V.meta.season_days || 6;
    const n2 = noise(M.seed ^ 2), n3 = noise(M.seed ^ 3), small = sc < 0.5, RL = opts.relief || null, cday = (d.calendar || {}).day || 1;
    const flowering = (season === "summer" && cday > sdays / 2) || (season === "autumn" && cday <= sdays / 2);   // heather: late summer
    const snowAt = opts.snowAt || (() => snow);                                            // where snow lies (the region: by place, D4-111)
    const LV = new Int8Array(W * H), at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H) ? -1 : (y | 0) * W + (x | 0);
    const parcelOf = (i) => { const n = cellNode[i]; if (n < 0 || cellPar[i] < 0) return null; return M.nodes[nids[n]].pids[cellPar[i]]; };
    const cov = (pid) => (d.parcels[pid] || {}).cover || V.static.parcels[pid].cover;
    const area = {}; for (let i = 0; i < W * H; i++) { const p = parcelOf(i); if (p) (area[p] = area[p] || []).push([i % W, (i / W) | 0]); }
    // rivers: water along each course, in its own chain, other water, and the wild; reeds on the banks
    const wet = new Uint8Array(W * H);
    for (const c of opts.courses || []) {
      const reed = small ? 0.6 : 1.8, rr = c.half + reed, e = Math.ceil(rr);
      for (const [lx, ly] of c.line) for (let dy = -e; dy <= e; dy++) for (let dx = -e; dx <= e; dx++) {
        const x = Math.round(lx + dx), y = Math.round(ly + dy), i = at(x, y); if (i < 0 || (c.n != null && cellNode[i] !== c.n)) continue;
        const p = parcelOf(i); if (!c.real && p && !(c.pids || [c.pid]).includes(p) && STOPS.has(cov(p))) continue;   // a generated world's river runs on: the parcels end at its banks
        const dd = Math.hypot(x - lx, y - ly); if (dd <= c.half) wet[i] = 1; else if (dd <= rr && !wet[i]) wet[i] = 2;
      }
    }
    for (let i = 0; i < W * H; i++) {
      const p = parcelOf(i);
      if (!p) { LV[i] = wet[i] === 1 ? 0 : RL ? RL.level[i] : 1; continue; }
      const P0 = V.static.parcels[p], N = M.nodes[P0.node];
      LV[i] = cov(p) === "water" ? (N.river[N.pids.indexOf(p)] ? (wet[i] === 1 ? 0 : RL ? RL.level[i] : 1) : 0) : wet[i] === 1 ? 0 : RL ? RL.level[i] : Math.max(1, Math.min(3, P0.height ?? 1));
    }
    const lv = (x, y) => { const i = at(x, y); return i < 0 ? -1 : LV[i]; };
    const dk = RL && RL.gwords ? RL.gwords.map(X.DETAIL_OF) : [];
    const LZ = !small && RL && RL.ground ? X.LAND_ZOOM : 1;                                        // a generated world close up: its marks keep their size on screen
    const grassOf = (n, l, v) => { const B = BIOMES[n >= 0 ? M.nodes[nids[n]].biome : "meadow"]; return B.grass[Math.max(0, Math.min(2, l - 1))][v > 0.62 ? 1 : v < 0.36 ? 2 : 0]; };
    // ground
    for (let i = 0; i < W * H; i++) {
      const x = i % W, y = (i / W) | 0, gx = x / LZ, gy = y / LZ, p = parcelOf(i), c = p ? cov(p) : "wild", v = n3(gx / 3, gy / 3, 2), l = LV[i], n = cellNode[i];
      let col;
      if (l === 0) { let shore = false; for (const [a, b] of [[2, 0], [-2, 0], [0, 2], [0, -2], [1, 1], [-1, -1]]) if (lv(x + a, y + b) > 0) shore = true;
        col = shore ? (n3(x / 2, y / 2, 1) > 0.6 ? PAL.water.foam : PAL.water.shore) : (n3(x / 6, y / 3, 2) > 0.6 ? PAL.water.deep2 : PAL.water.deep); }
      else if (c === "rock") col = PAL.rock[v > 0.7 ? 1 : v < 0.3 ? 2 : 0];
      else col = grassOf(n, l, v);
      if (wet[i] === 2 && l > 0) col = n3(x * 1.5, y * 1.5, 1) > 0.45 ? PAL.reed : col;
      P.put(x, y, col);
      if (!p && l > 0 && RL) {                                                                       // the region's wild land by its kind
        const k = RL.kind[i], moor = n >= 0 && M.nodes[nids[n]].biome === "moor";
        if (k === 2) { P.put(x, y, v > 0.66 ? "#aaa59a" : v < 0.33 ? "#8a857a" : "#9a958a"); if (n3(gx * 1.7, gy * 1.7, 1) > 0.82) P.put(x, y, "#c4c0b4"); }
        else if (k === 1) { if (RL.ground) P.put(x, y, RL.tint[i]); else P.mix(x, y, moor ? "#8a7068" : "#8e9a58", moor ? 0.45 : 0.4); if (n3(gx * 1.5, gy * 1.5, 1) > 0.9) P.put(x, y, "#b8b4aa"); }
        else if (k === 4) { P.put(x, y, RL.tint[i]); if (v > 0.62) P.light(x, y, .07); else if (v < 0.36) P.dark(x, y, .08);   // heath and moor
          const hv = n3(gx * 1.3 + 4, gy * 1.3, 1); if (hv > 0.78) P.put(x, y, flowering ? "#8a5a7a" : "#6e5a48"); else if (hv < 0.12) P.put(x, y, "#6e7a3a"); }
        else if (k === 3) { P.put(x, y, RL.tint[i]); if (!RL.ground) P.mix(x, y, "#6a8a5a", 0.45); const pv = n3(gx / 12 + 3, gy / 12, 2); if (pv > 0.7) P.put(x, y, pv > 0.76 ? "#4e7e94" : "#5a8aa0"); else if (pv > 0.64 && n3(gx * 2, gy * 2, 1) > 0.5) P.put(x, y, PAL.reed); }
        else if (RL.ground) { P.put(x, y, RL.tint[i]); if (v > 0.62) P.light(x, y, .07); else if (v < 0.36) P.dark(x, y, .07);   // its own colour
          if (n3(gx * 1.6 + 2, gy * 1.6, 1) > 0.8) P.dark(x, y, 0.1); else if (n3(gx * 1.6, gy * 1.6 + 2, 1) > 0.82) P.light(x, y, 0.08);   // a grain of tussock
}
        else { P.put(x, y, RL.tint[i]); if (v > 0.62) P.light(x, y, .06); else if (v < 0.36) P.dark(x, y, .06);
          const tg = [null, ["#8cc04c", "#9cd05a", "#7cb042"], ["#7cb444", "#8cc452", "#6ca43a"], ["#6ca63c", "#7cb64a", "#5c9632"], ["#8a9a52", "#9aaa5e", "#7a8a48"]][Math.min(4, l)];
          if (tg) { P.put(x, y, tg[v > 0.62 ? 1 : v < 0.36 ? 2 : 0]); P.mix(x, y, RL.tint[i], RL.tintW ?? 0.3); } if (moor && !RL.ground) P.mix(x, y, flowering ? "#8a6a7a" : "#7e6e52", 0.3);
          if (n3(gx / 5 + 1, gy / 5, 2) > 0.7) P.dark(x, y, 0.06); }
      }
      if (!p && l > 0 && RL && RL.ground && RL.gw && dk[RL.gw[i]] !== "wet") groundDetail(P, x, y, dk[RL.gw[i]], small, n3, season, LZ);   // its own detail
      if (!p && l > 0 && !RL) { P.dark(x, y, 0.13 + 0.06 * (n2(x / 20, y / 20) > .5)); if (!small && n3(x * 1.9, y * 1.9, 1) > 0.8) P.dark(x, y, .16); }
      else if (p && l > 0) { if (RL && RL.ground && RL.light && c !== "built") P.mix(x, y, RL.tint[i], 0.4);   // a generated world: in its cell's own colour
        if (c === "meadow") P.light(x, y, .07); else if (c === "pasture") P.light(x, y, .03);
        else if (c === "built") { P.mix(x, y, PAL.ground[0], 0.16); if (n2(x / 6 + 3, y / 6, 2) > 0.62) P.mix(x, y, PAL.ground[(x + y) & 1], 0.55); } }
    }
    if (RL) for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {                              // the relief's light from the north-west
      const i = y * W + x; if (LV[i] <= 0) continue;
      if (!RL.light) { const s = (RL.E[i - W - 1] - RL.E[i + W + 1]) * 3; if (s > 0) P.light(x, y, Math.min(0.2, s)); else P.dark(x, y, Math.min(0.32, -s)); }
      const sn = RL.snowy ? RL.snowy(i, season) : RL.kind[i] === 2 && (season === "winter" || (season !== "summer" && RL.E[i] > 0.93));
      if (sn && cellPar[i] < 0) P.mix(x, y, PAL.snow[0], RL.snowy ? 0.7 : RL.E[i] > 0.93 ? 0.85 : 0.6);
    }
    // terraces from height (a word in the engine; drawn as a step down to the south)
    const face = new Uint8Array(W * H), fh = RL ? 4 : 3;
    if (!small) for (let y = 0; y < H - 1; y++) for (let x = 0; x < W; x++) {
      const l = LV[y * W + x]; if (l <= 1) continue;
      if (lv(x, y + 1) < l && lv(x, y + 1) > 0) { P.put(x, y, snowAt(y * W + x) ? PAL.snow[0] : PAL.rim); for (let k = 1; k <= fh; k++) { if (lv(x, y + k) >= l || y + k >= H) break; P.put(x, y + k, PAL.face[Math.min(3, k - 1 + (x % 3 === 0 ? 1 : 0))]); face[(y + k) * W + x] = 1; } }
      else if (RL && ((lv(x + 1, y) < l && lv(x + 1, y) > 0) || (lv(x - 1, y) < l && lv(x - 1, y) > 0))) P.put(x, y, "#5a9030");
    }
    const trees = [], marks = [];
    const border = (x, y, p) => { for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const j = at(x + a, y + b); if (j < 0 || parcelOf(j) !== p) return true; } return false; };
    const wildNext = (x, y) => { for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const j = at(x + a, y + b); if (j >= 0 && cellPar[j] < 0 && LV[j] > 0) return true; } return false; };
    for (const [pid, pts] of Object.entries(area)) {
      const dp = d.parcels[pid] || {}, res = dp.res || {}, c = cov(pid), P0 = V.static.parcels[pid], N = M.nodes[P0.node], B = BIOMES[N.biome], pR = rng(hstr(pid + "|" + (opts.scale || "")));
      const land = pts.filter(([x, y]) => LV[y * W + x] > 0);
      if (!small && ["meadow", "pasture", "built"].includes(c)) for (const [x, y] of land) if (wildNext(x, y)) P.dark(x, y, .14);
      if (c === "field") paintField(P, V, d, pid, dp, land, sc, small, border, n3, pR, trees, marks, sdays, day);
      else if (c === "pasture" || c === "meadow") {
        const g = res.grass ?? 1, flowers = c === "meadow" && (season === "summer" || season === "spring") && g > 0.5;
        for (const [x, y] of land) { const v = n3(x * 1.3, y * 1.3, 1);
          if (flowers && v > 0.84 && !small) P.put(x, y, PAL.flowers[(hstr(x + "," + y) >>> 3) % 4]);
          else if (v > 0.8 && !small) P.dark(x, y, .12);
          if (g < 0.6 && n3(x / 3 + 5, y / 3) < 0.75 - g) P.mix(x, y, "#b8a868", 0.6 * (0.6 - g) / 0.6 + 0.15); }
        if (!small && dp.dung > 5) for (const [x, y] of land) if (pR() < Math.min(0.02, dp.dung / 4000)) { P.put(x, y, "#6b4a2a"); P.put(x + 1, y, "#5a3a20"); }
      } else if (c === "forest" || c === "scrub") {
        // standing trees in proportion to the wood's stock (S/K); where it was felled, stumps; fallen wood by the dead stock;
        // scrub's bushes by its young growth
        const wood = res.wood ?? (c === "forest" ? 0.8 : 0), was = dp.was === "forest" || c === "forest", step = small ? 2 : 3, nz = small ? 3 : 7;
        for (const [x, y] of land) if (x % step === 0 && y % step === 0) { const tx = x + pR() * (step - 1), ty = y + pR() * (step - 1), v = n2(tx / nz, ty / nz);
          if (v < wood) trees.push([tx, ty, small ? 1 : (pR() < 0.6 ? 2 : 3), B.trees[(pR() * B.trees.length) | 0]]);
          else if (!small && was && v < Math.max(wood, 0.85) && pR() < 0.5) { P.put(tx, ty, "#8a6a42"); P.put(tx + 1, ty, "#6b4423"); P.dark(tx, ty + 1, .25); } }
        if (!small) { const dead = res.dead ?? 0, young = res.young ?? (c === "scrub" ? 0.5 : 0);
          for (const [x, y] of land) { const r = pR();
            if (r < 0.006 * dead) { P.put(x, y, "#7a5a3a"); P.put(x + 1, y, "#6b4a2a"); P.put(x + 2, y, "#7a5a3a"); }
            else if (r < 0.006 * dead + (c === "scrub" ? 0.05 : 0.01) * (0.2 + young) && n2(x / 9 + 3, y / 9, 2) > 0.4) {
              for (const [a, b] of [[0, 0], [1, 0], [-1, 0], [0, -1], [1, -1]]) P.put(x + a, y + b, (a + b) < 0 ? "#6c8a40" : PAL.bush[(a + 1) & 1]); P.dark(x + 2, y, .3); P.dark(x, y + 1, .3); } } }
        else if (c === "scrub") for (const [x, y] of land) if (pR() < 0.1) P.put(x, y, PAL.bush[0]);
        for (const [x, y] of land) if (!small && c === "forest" && n3(x * 1.1, y * 1.1, 1) > 0.8) P.dark(x, y, .15);
      } else if (c === "rock") {
        const st = small ? 3 : 6;
        for (const [x, y] of land) { if (x % st || y % st || pR() > 0.45) continue; const bx = x + (pR() * 3 | 0), by = y + (pR() * 3 | 0);
          if (small) { P.put(bx, by, "#e8e8e0"); P.dark(bx + 1, by, .3); continue; }
          const bw = 3 + (pR() * 3 | 0), bh = 2 + (pR() * 2 | 0);
          for (let yy = 0; yy < bh; yy++) for (let xx = 0; xx < bw; xx++) P.put(bx + xx, by + yy, yy === 0 ? "#e8e8e0" : xx === bw - 1 || yy === bh - 1 ? "#9a9a92" : "#c8c8c0");
          for (let xx = 1; xx <= bw; xx++) P.dark(bx + xx, by + bh, .3); }
        if (res.seam != null) for (const [x, y] of land) if (n2(x / 3, y / 3) > 0.92 - 0.25 * res.seam) P.put(x, y, PAL.copper);
      } else if (c === "fen" || c === "saltmarsh" || c === "heath" || c === "moor") {
        // the engine's wet and rough covers (data.COVERS): fen with pools by its shallows and willow by its stock, reeds between; a
        // saltmarsh's creeks and, by its salt, white crusts in summer; heath and moor in heather, purple only in flower
        const base = { fen: "#6e9a78", saltmarsh: "#8aa080", heath: "#9a8a5e", moor: "#7e6e56" }[c], wetc = c === "fen" || c === "saltmarsh";
        const pool = res.shallows ?? (wetc ? 0.5 : 0), wil = res.willow ?? 0, salt = res.salt ?? res.brine ?? 0;
        for (const [x, y] of land) { const v = n3(x * 1.3, y * 1.3, 1), pv = n3(x / 9 + 17, y / 9, 2); P.mix(x, y, base, 0.6);
          if (wetc && pv > 0.78 - 0.12 * pool) P.put(x, y, pv > 0.84 - 0.1 * pool ? "#4e7e94" : "#5a8aa0");
          else if (wetc && v > 0.72) P.put(x, y, PAL.reed);
          else if (c === "saltmarsh" && n3(x / 4, y / 14 + 5, 2) > 0.8) P.put(x, y, "#4e7e94");
          else if (!wetc && v > 0.76) P.put(x, y, flowering ? "#8a5a7a" : "#6e5a48");
          else if (v < 0.2) P.dark(x, y, .08);
          if (salt > 0 && season === "summer" && c === "saltmarsh" && n3(x / 3 + 9, y / 3, 1) > 1 - 0.18 * salt) P.put(x, y, "#ecece4"); }
        if (c === "fen" && salt > 0 && !small) { const [sx, sy] = land[(hstr(pid + "spring") % Math.max(1, land.length))] || [0, 0];   // the brine spring
          for (let a = -2; a <= 2; a++) for (let b = -1; b <= 1; b++) P.put(sx + a, sy + b, Math.abs(a) + Math.abs(b) > 2 ? "#d8d8cc" : "#8ab4c0"); }
        if (wil > 0) for (const [x, y] of land) if (x % 5 === 0 && y % 5 === 0 && pR() < 0.25 * wil) trees.push([x + pR() * 3, y + pR() * 3, small ? 1 : 2, "willow"]);
      } else if (c === "water" && !N.river[N.pids.indexOf(pid)]) {
        for (const [x, y] of pts) if (n3(x / 2 + 3, y, 1) > 0.97) P.put(x, y, PAL.water.foam);
      }
      if (dp.clearing && !small) for (const [x, y] of land) if (n2(x / 5 + 11, y / 5) < dp.clearing) { P.mix(x, y, PAL.soil[(x + y) & 1], 0.6); if (pR() < 0.01) { P.put(x, y, "#8a6a42"); P.put(x + 1, y, "#6b4423"); } }
      if (dp.fence && dp.fence.built && !small && dp.fence.level > 0) {                              // a fence or a wall round it, by its level
        const col = dp.fence.kind === "stone" ? PAL.fenceStone : PAL.fenceWood; let k = 0, gate = null;
        for (const [x, y] of pts) if (border(x, y, pid)) { k++; if (!gate) gate = [x, y]; if (dp.fence.level === 1 && k % 4 === 0) continue;
          if (gate && Math.abs(x - gate[0]) + Math.abs(y - gate[1]) < 3) { if (dp.fence.gate === "open") continue; P.put(x, y, "#a0703a"); continue; }
          P.put(x, y, col[(x + y) & 1]); }
      }
      if (snow) for (const [x, y] of land) if (snowAt(y * W + x)) P.mix(x, y, PAL.snow[(x + y) % 3 === 0 ? 1 : 0], n3(x / 4 + 7, y / 4) > 0.3 ? 0.82 : 0.55);
    }
    if (snow) for (let i = 0; i < W * H; i++) if (cellPar[i] < 0 && LV[i] > 0 && snowAt(i)) { const x = i % W, y = (i / W) | 0; P.mix(x, y, PAL.snow[(x + y) % 3 === 0 ? 1 : 0], n3(x / 4 + 7, y / 4) > 0.3 ? 0.8 : 0.5); }
    // a generated world: its cells' own light over everything on the ground, its parcels too (landgen/picture.py's shading)
    // a generated world: each pixel lit by its own slope (relief.js), over everything on the ground, parcels too; lit and shaded
    // alike so it reads as slopes, not shadows
    if (RL && RL.light) for (let i = 0; i < W * H; i++) if (LV[i] > 0) { const k = RL.light[i];
      if (k > 0) P.light(i % W, (i / W) | 0, k * 0.8); else if (k < 0) P.dark(i % W, (i / W) | 0, -k * 0.75); }
    // the wild country's trees, by each place's character
    const wildStep = small ? 2 : 4;
    for (let gy = 0; gy < H; gy += wildStep) for (let gx = 0; gx < W; gx += wildStep) {
      const x = gx + R() * (wildStep - 1), y = gy + R() * (wildStep - 1), i = at(x, y); if (i < 0 || cellPar[i] >= 0 || LV[i] <= 0 || wet[i]) continue;
      const n = cellNode[i], B = BIOMES[n >= 0 ? M.nodes[nids[n]].biome : "meadow"], z = 26 * Math.max(0.4, Math.min(1, sc * 2)), wild = small || B === BIOMES.woodland ? B.wild : B.wild * 0.6;
      if (RL) { const k = RL.kind[i], fo = RL.F[i];
        if (k === 2 || (k === 3 && R() > 0.08)) continue;
        if (!RL.wood[i] && R() > 0.0015) continue;
        trees.push([x, y, R() < 0.6 ? 2 : 3, RL.tree && RL.tree[i] ? TREES[RL.tree[i]] : LV[i] >= 4 || k === 1 ? "pine" : k === 3 ? "willow" : B.trees[(R() * B.trees.length) | 0] || "oak"]); continue; }
      if (n2(x / z, y / z, 3) < 1 - wild) { if (!small && B === BIOMES.moor && flowering && R() < 0.15) { P.put(x, y, "#8a5a7a"); P.put(x + 1, y, "#9a6a8a"); } continue; }
      trees.push([x, y, small ? 1 : (R() < 0.6 ? 2 : 3), B.trees[(R() * B.trees.length) | 0] || "oak"]);
    }
    return { LV, area, trees, marks, season, snow, lv, at, parcelOf, wet, face, light: RL && RL.light };
  }
  // a field: strips along its length; the sown share in the crop's colours by stage, the reaped share as stubble with stooks, the
  // rest dug or lying fallow; ditches or terraces for the works done; hoof-marks where a herd trampled it lately
  function paintField(P, V, d, pid, dp, land, sc, small, border, n3, pR, trees, marks, sdays, day) {
    const ang = fieldAngle(pid), ux = Math.cos(ang), uy = Math.sin(ang), sw = small ? Math.max(1.5, 7 * sc) : 7 + (hstr(pid) >>> 9) % 3;
    let u0 = 1e9, u1 = -1e9; for (const [x, y] of land) { const u = x * ux + y * uy; u0 = Math.min(u0, u); u1 = Math.max(u1, u); }
    const n = Math.max(1, Math.ceil((u1 - u0) / sw)), crop = dp.crop, sownN = crop ? Math.round((crop.sown ?? 1) * n) : 0, reapN = crop ? Math.round((crop.reaped || 0) * sownN) : 0;
    const brokenN = Math.round((dp.broken || 0) * n), stubble = !crop && dp.last_crop && dp.last_crop !== "fallow" && dp.fallow_since != null && day - dp.fallow_since <= sdays;
    const pal = crop ? (STAGE_PAL[crop.stage] || (CROP_PAL[crop.family] || CROP_PAL.grain)[crop.stage] || CROP_PAL.grain.green) : null;
    for (const [x, y] of land) {
      if (border(x, y, pid)) { if (n3(x / 2 + 9, y / 2) < 0.75) P.put(x, y, PAL.hedge); if (!small && pR() < 0.02) trees.push([x, y, 1.5, "oak"]); continue; }
      const u = x * ux + y * uy - u0, s = Math.min(n - 1, Math.floor(u / sw)), v = -x * uy + y * ux;
      if (!small && u - s * sw < 1) { P.put(x, y, PAL.balk); continue; }                                     // the balk between strips
      let c;
      if (crop && s < reapN) { c = PAL.stubble[Math.floor(v / 2) & 1]; if (!small && (Math.floor(v) % 6 === 0) && Math.floor(u - s * sw) === 3) marks.push(["stook", x, y]); }
      else if (crop && s < sownN) { c = pal[Math.floor(v / (small ? 1 : 2)) & 1];
        if (!small && crop.stage === "new" && (x * 7 + y * 3) % 5) c = PAL.soil[Math.floor(v / 2) & 1];
        if (!small && (crop.stage === "high" || crop.stage === "ripe") && Math.floor(v) % 3 === 0 && (x + y) % 2 === 0) c = null, P.put(x, y, pal[0]), P.dark(x, y, .14);
        if (!small && crop.weeds && n3(x * 2.1, y * 2.1, 1) > 0.88) c = "#6a9a3a"; }
      else if (s < (crop ? sownN : 0) + brokenN) c = PAL.soil[Math.floor(v / 2) & 1];
      else if (stubble) c = PAL.stubble[Math.floor(v / 2) & 1];
      else { c = n3(x / 2 + 5, y / 2, 1) > 0.5 ? "#9cb860" : "#a8a070"; }                                     // lying fallow: rough grass
      if (c) P.put(x, y, c);
      const sh = ((hstr(pid + s) % 5) - 2) * 0.03; if (sh > 0) P.dark(x, y, sh); else if (sh < 0) P.light(x, y, -sh);
    }
    if (crop && crop.trampled != null && crop.trampled <= 3 && !small) for (const [x, y] of land) if (pR() < 0.01) { P.dark(x, y, .35); P.dark(x + 1, y + 1, .3); }
    const wk = dp.works;
    if (wk && wk.done > 0 && !small) {                                                                      // ditches on wet ground, terraces on hill ground
      const k = Math.round(wk.done * n);
      for (const [x, y] of land) { const u = x * ux + y * uy - u0, s = Math.floor(u / sw);
        if (s >= k) continue;
        if (wk.ground === "wet" && Math.abs(u - s * sw - sw / 2) < 0.6) P.put(x, y, "#5a8aa0");
        if (wk.ground === "hill" && u - s * sw < 1.2) P.put(x, y, "#b8b0a0"); }
    }
  }
  // the day's weather over everything drawn (environment.weather): a place's own close up; on the region's map, the commonest
  // weather over what is drawn: per pixel, `at(x, y)` gives {kind, rain, wind, frost, storm, fog} (the engine's label, environment.
  // weather, and with the weather scheduler its values, climate.env: rain in mm, wind in m/s); one place close up gives the same
  // everywhere, the region's map a field blended between its places. Rain falls as dense as it is and slanted by the wind, snow
  // drifts, a gale streaks, fog lies, rime on a frost morning, a passing storm darkens. How it is drawn is a presentation choice
  // (ENGINE.md §12)
  const RAINY = new Set(["rain", "heavy rain"]);
  function weatherField(P, W, H, at, R, small, seed = 0) {
    const nz = noise(77 + seed);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const v = at(x, y); if (!v) continue;
      if (v.storm > 0.05) P.mix(x, y, "#2a3048", 0.15 * Math.min(1, Math.max(0, (v.storm - 0.05) / 0.6)));   // a storm passing: a little dim
      if (v.frost > 0 && v.kind !== "snow" && nz(x / 4 + 3, y / 4, 2) > 1 - 0.45 * v.frost) P.mix(x, y, "#e8eef4", 0.28);   // rime, as thick as the frost's share
      if (v.fog > 0) P.mix(x, y, "#e8ecf0", 0.1 * Math.min(1, v.fog));                                // a fog's haze; its banks are drawn
      const wet = v.rain != null ? Math.min(0.16, 0.13 * v.rain / 7) : RAINY.has(v.kind) ? Math.min(0.16, 0.04 + 0.05 * heavyOf(v)) : 0;   // by the mm where given:
      if (wet > 0.005) P.dark(x, y, wet);                                                                  // no edge where the label flips
    }
    const n = (W * H) / 25;                                                                      // candidates, kept by each spot's own density
    for (let k = 0; k < n; k++) { const x = (R() * W) | 0, y = (R() * H) | 0, v = at(x, y); if (!v || !v.kind || v.kind === "clear" || v.kind === "fog") continue;
      const wind = v.wind ?? (v.kind === "gale" ? 18 : 4), dens = v.kind === "snow" ? 25 / 40 * Math.min(1.5, heavyOf(v)) : v.kind === "gale" ? 25 / 90 * Math.max(1, wind / 17) : 25 / 70 * heavyOf(v);
      if (R() > dens) continue;
      const slant = Math.max(0, Math.min(3, Math.round(wind / 6)));                                   // the wind leans the rain
      if (v.kind === "snow") { P.put(x, y, "#ffffff"); if (slant > 1) P.mix(x + 1, y, "#ffffff", 0.4); continue; }
      if (v.kind === "gale") { for (let j = 0; j < 4; j++) P.mix(x + j, y, "#ffffff", 0.35); continue; }
      const L_ = small ? 2 : 3; for (let j = 0; j < L_; j++) P.mix(x - j * (1 + slant) / 2, y + j, "#c8dcf0", 0.4); }
  }
  // ---------------------------------------------------------------------------------------------------- clouds
  // The weather drawn as things in the sky (a presentation choice, ENGINE.md §14): fair-weather puffs on a clear day, grey clouds
  // for rain and snow (darker for heavy rain), towering dark storm clouds with rain shafts and now and then lightning where a storm
  // passes, low flat fog banks in the low ground, torn scraps in a gale. Each cloud casts its shadow on the land below.
  const CLOUD = { fair: ["#f4f6fa", "#ffffff", "#c8d0dc"], rain: ["#a8b0bc", "#c4cad4", "#848c9a"], heavy: ["#8a92a0", "#a4acb8", "#6a7282"],
    storm: ["#4c5266", "#6e7488", "#2e3244"], snow: ["#d4d8e0", "#eef0f4", "#aeb4c0"] };
  function cloud(P, cx, cy, w, h, style, R, alpha) {
    const C = CLOUD[style], n = Math.max(3, Math.ceil(w * 0.75 / (h * 0.55)) + 1 + ((R() * 2) | 0)), puffs = [];   // enough puffs to touch
    for (let k = 0; k < n; k++) puffs.push([cx + (k / (n - 1) - 0.5) * w * 0.75 + (R() - 0.5) * w * 0.1, cy - R() * h * 0.25, h * (0.45 + 0.35 * R()) * (k === 0 || k === n - 1 ? 0.75 : 1)]);
    if (style === "storm") {                                                                        // a storm cloud towers, to a flat anvil
      for (let k = 0; k < 3; k++) puffs.push([cx + (R() - 0.5) * w * 0.25, cy - h * (0.55 + 0.35 * k), h * (0.5 - 0.06 * k)]);
    }
    const lean = (R() - 0.3) * 0.3, anvil = style === "storm" ? [cx + w * lean, cy - h * (1.4 + R() * 0.25), w * (0.5 + R() * 0.2), h * (0.22 + R() * 0.12)] : null;   // a flat top, spread downwind
    const ns = noise((R() * 1e6) | 0), base0 = cy + h * 0.32, base = (x) => base0 + (ns(x / 7, 3) - 0.5) * h * 0.3;   // an underside, not ruled
    for (let y = Math.floor(cy - h * 2.2); y <= base0 + h * 0.2; y++) for (let x = Math.floor(cx - w * 0.8); x <= cx + w * 0.8; x++) {
      if (y > base(x)) continue;
      const jr = 0.88 + 0.24 * ns(x / 5, y / 5);                                                     // ragged edges
      let inside = false, top = 1e9; for (const [px, py, r0] of puffs) { const r = r0 * jr, dd = (x - px) ** 2 + (y - py) ** 2; if (dd <= r * r) { inside = true; top = Math.min(top, py - Math.sqrt(Math.max(0, r * r - (x - px) ** 2))); } }
      if (anvil) { const e = ((x - anvil[0]) / anvil[2]) ** 2 + ((y - anvil[1]) / anvil[3]) ** 2; if (e <= 1) { inside = true; top = Math.min(top, anvil[1] - anvil[3] * Math.sqrt(Math.max(0, 1 - ((x - anvil[0]) / anvil[2]) ** 2))); } }
      if (!inside) continue;
      const c = y >= base(x) - 1 ? C[2] : y - top < 2 ? C[1] : C[0];
      P.mix(x, y, c, alpha);
    }
  }
  function shadow(P, cx, cy, w, h, t) { for (let y = Math.floor(cy - h * 0.4); y <= cy + h * 0.4; y++) for (let x = Math.floor(cx - w * 0.55); x <= cx + w * 0.55; x++)
    if (((x - cx) / (w * 0.55)) ** 2 + ((y - cy) / (h * 0.4)) ** 2 <= 1) P.dark(x, y, t); }
  function fogBank(P, cx, cy, w, h, R, nz) { for (let y = Math.floor(cy - h); y <= cy + h; y++) for (let x = Math.floor(cx - w); x <= cx + w; x++) {
    const e = ((x - cx) / w) ** 2 + ((y - cy) / h) ** 2; if (e > 1) continue; P.mix(x, y, "#eef1f4", (1 - e) * (0.45 + 0.35 * nz(x / 9, y / 5, 2))); } }
  function bolt(P, x, y, L, R) { for (let k = 0; k < L; k++) { P.put(x, y, k % 3 ? "#fff8c0" : "#ffffff"); y++; if (R() < 0.4) x += R() < 0.5 ? -1 : 1; } }
  // the sky over the land, as clouds really look from above: a field of layered noise, warped and stretched along the wind so it
  // streams, thickened where the weather there (`at`) is wetter. Thin wisps on a clear day, broken cloud for rain, heavier for heavy
  // rain, long torn streaks in a gale, dense dark cores where a storm passes (lightning in the thickest), white where thin and grey
  // where thick, each casting its shadow on the land; fog lies soft in the low ground. `opts.avoid(x, y)` thins it over what must
  // stay seen (the region's villages), `opts.low(x, y)` is how low the ground lies. A presentation choice (ENGINE.md §14)
  const COVER = { clear: 0.07, rain: 0.42, "heavy rain": 0.62, snow: 0.5, gale: 0.24, fog: 0.05 };
  const GREY = { clear: "#c8d0da", rain: "#8a929e", "heavy rain": "#6e7684", snow: "#b8bec8", gale: "#a8b0bc", fog: "#c8d0da", storm: "#3c4254" };
  const sstep = (a, b, t) => { const u = Math.max(0, Math.min(1, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
  function skyOver(P, W, H, at, R, small, opts = {}) {
    const seed = opts.seed || 0, n1 = noise(301 + seed), n2 = noise(307 + seed), n3 = noise(311 + seed), nB = noise(313 + seed);
    const L = small ? 170 : 120, C = 2, cw = Math.ceil(W / C), ch = Math.ceil(H / C);                  // the field on a 2 px grid
    const dv = new Float32Array(cw * ch), cov = new Float32Array(cw * ch), dens = new Float32Array(cw * ch), tone = new Float32Array(cw * ch), stormA = new Float32Array(cw * ch), fogA = new Float32Array(cw * ch);
    for (let gy = 0; gy < ch; gy++) for (let gx = 0; gx < cw; gx++) {
      const x = gx * C, y = gy * C, v = at(Math.min(W - 1, x), Math.min(H - 1, y)); if (!v) continue;
      const storm = Math.max(0, Math.min(1, ((v.storm || 0) - 0.1) / 0.7)), kind = v.kind || "clear", wind = v.wind ?? 4, str = 1.6 + Math.min(2.4, wind / 7);   // stretched along the wind
      const wx = x + 40 * (n2(x / 90, y / 90, 2) - 0.5) * 2, wy = y + 25 * (n3(x / 90, y / 90, 2) - 0.5) * 2;           // warped, so it streams
      let d = n1(wx / (L * str), wy / L, 5);
      // how much sky is cloud: from the values (rain's mm, a storm's nearness), never a label, so nothing steps between places
      const wet = v.rain != null ? Math.min(1, v.rain / 9) : kind === "heavy rain" ? 0.9 : kind === "rain" || kind === "snow" ? 0.45 : 0;
      const cover = Math.min(0.3, 0.03 + 0.04 * Math.min(1, Math.max(0, (wind - 9) / 9)) + 0.15 * wet + 0.12 * storm);   // the share of sky that is cloud
      d += 0.12 * storm * (nB(x / (L * 0.6), y / (L * 0.6), 2) - 0.35);                                // a storm's cores
      dv[gy * cw + gx] = d; cov[gy * cw + gx] = cover;
      tone[gy * cw + gx] = Math.min(1, 0.25 + 0.6 * wet + 0.9 * storm);                               // greyer as it is wetter, dark in a storm
      if (v.fog > 0) fogA[gy * cw + gx] = v.fog * sstep(0.35, 0.75, n3(x / (L * 1.8), y / (L * 0.7), 3) * (opts.low ? Math.min(1.3, opts.low(x, y)) : 1));
      stormA[gy * cw + gx] = storm;
    }
    // the noise's own spread, measured: each value becomes its rank (0 to 1), so a cover of 0.2 is a fifth of the sky, whatever the noise
    const smp = []; for (let k = 0; k < 4000; k++) smp.push(dv[(R() * dv.length) | 0]); smp.sort((a, b) => a - b);
    const rank = (v) => { let lo = 0, hi = smp.length; while (lo < hi) { const m = (lo + hi) >> 1; if (smp[m] < v) lo = m + 1; else hi = m; } return lo / smp.length; };
    for (let i = 0; i < dv.length; i++) { const c = cov[i]; dens[i] = c > 0 ? sstep(1 - c - 0.04, 1 - c + 0.1, rank(dv[i])) : 0; }
    const D = (x, y) => { const gx = Math.floor(x / C), gy = Math.floor(y / C); return gx < 0 || gy < 0 || gx >= cw || gy >= ch ? 0 : dens[gy * cw + gx]; };
    const sx = small ? 10 : 8, sy = small ? 14 : 11;                                                      // the sun from the north-west
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const sh = D(x - sx, y - sy); if (sh > 0.05) P.dark(x, y, 0.28 * sh); }   // shadows
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = Math.floor(y / C) * cw + Math.floor(x / C);
      if (fogA[i] > 0.02) P.mix(x, y, "#eef1f4", 0.6 * fogA[i]);
      const c = dens[i]; if (c < 0.03) continue;
      const t = tone[i], g = Math.round(236 - 150 * t), col = (g << 16) | ((g + 6) << 8) | Math.min(255, g + 18);   // white thin, grey wet, dark storm
      P.mix(x, y, col, Math.min(0.62, c * (0.5 + 0.15 * t)));                                        // the land still shows under thick cloud
      if (c > 0.3 && D(x + 3, y + 3) < c - 0.1) P.light(x, y, 0.1); }                                  // lit on its upwind edge
    for (let k = 0; k < (W * H) / 9000; k++) { const x = (R() * W) | 0, y = (R() * H) | 0, i = Math.floor(y / C) * cw + Math.floor(x / C);   // lightning
      if (stormA[i] > 0.5 && dens[i] > 0.85 && R() < 0.35) bolt(P, x, y, (small ? 14 : 18) + ((R() * 8) | 0), R); }
  }
  // how much falls: the rain's mm (12 a heavy day) where the scheduler gives it, else the label's
  const heavyOf = (v) => v.rain != null ? Math.max(0.15, Math.min(1.8, v.rain / 7)) : v.kind === "heavy rain" ? 1.6 : 1;
  // one place's weather everywhere (close up)
  function weatherOver(P, W, H, kind, R, small, o = {}) {
    const v = { kind, rain: o.rain, wind: o.wind, frost: o.frost ? 1 : 0, storm: o.storm || 0, fog: kind === "fog" ? 1 : 0 };
    weatherField(P, W, H, o.mask ? (x, y) => (o.mask(x, y) ? v : null) : () => v, R, small, o.seed || 0);
  }

  // the wild ground's own detail by its ecosystem (relief.js DETAIL_OF), a presentation choice: the cells hold nothing finer than
  // 150 m. Close up, each kind's marks; on the region's map only what shows at 37 m a pixel (bracken, gorse and scrub as patches)
  const BRACKEN = { spring: "#7a9a3e", summer: "#5e7e2e", autumn: "#a8602a", winter: "#7a5a3c" };
  function groundDetail(P, x, y, kind, small, n3, season, lz = 1) {
    const gx = x / lz, gy = y / lz;                                                              // the marks' grain: their size on screen, whatever the land's scale
    const sward = small ? 0 : n3(gx / 16 + 11, gy / 16, 3);                                      // swards: broad lighter and darker grass
    if (!small) { if (sward > 0.6) P.dark(x, y, (sward - 0.6) * 0.3); else if (sward < 0.35) P.light(x, y, (0.35 - sward) * 0.25); }
    const z = small ? 0.35 : 1;                                                                  // marks' size: smaller on the region's map
    const stone = (th) => { const s0 = n3(gx / (2.3 * z) + 31, gy / (2.3 * z) + 17, 1), s1 = n3(gx / (2.3 * z) + 31, (gy - 1) / (2.3 * z) + 17, 1);
      if (s0 > th) P.put(x, y, s0 > th + 0.04 ? "#b4b0a6" : "#9a968c"); else if (s1 > th && !small) P.mix(x, y, "#4a4640", 0.5); };   // a stone, its shadow below
    const tuft = (th, col, k) => { if (!small && n3(gx / 1.7 + 3, gy / 1.7, 1) > th) P.mix(x, y, col, k); };
    if (kind === "hill") { const b = n3(gx / (22 * z) + 5, gy / (22 * z) + 9, 3);
      const bw = Math.max(0, Math.min(1, (b - 0.56) / 0.12));                                   // bracken: patches with soft edges, in fronds
      if (bw > 0) { const fr = small ? 0.5 : n3(gx / 1.3 + 13, gy / 2.1, 1);
        if (small || fr > 0.38) P.mix(x, y, BRACKEN[season] || BRACKEN.summer, bw * (small ? 0.35 : 0.55) * (0.6 + fr * 0.6));
        if (!small && fr > 0.72) P.dark(x, y, 0.1 * bw); }
      if (bw < 0.5) tuft(0.84, "#5a6a34", 0.4);
      stone(0.9); return; }
    if (kind === "rock") { stone(0.78); if (!small && n3(gx / 5 + 7, gy / 5, 2) > 0.7) P.mix(x, y, "#8a867c", 0.5); return; }
    if (kind === "heath") { const g = n3(gx / (3.5 * z) + 51, gy / (3.5 * z), 2);
      if (g > 0.76) { P.put(x, y, g > 0.8 ? "#3e5a28" : "#4e6a30"); if ((season === "spring" || season === "summer") && n3(gx * 1.1, gy * 1.1 + 9, 1) > 0.72) P.put(x, y, "#e0c040"); }
      else if (n3(gx / (9 * z) + 61, gy / (9 * z), 2) < 0.22) P.mix(x, y, "#d4c08a", 0.5);      // gorse, and bare sand between
      return; }
    if (kind === "moor") { if (!small && n3(gx / 7 + 81, gy / 4, 2) > 0.84) P.mix(x, y, "#4a3a30", 0.5);   // peat hags
      stone(0.94); return; }
    if (kind === "scrub") { const b = n3(gx / (4 * z) + 23, gy / (4 * z) + 7, 2); if (b > 0.7) P.mix(x, y, b > 0.76 ? "#4e6a34" : "#66803e", 0.75); return; }
    if (kind === "rush") { if (!small && n3(gx / 2 + 91, gy / 2, 1) > 0.82) P.mix(x, y, "#3e5e30", 0.6); return; }   // rush clumps
    if (kind === "dune") { tuft(0.86, "#8a9a5a", 0.5); return; }
    tuft(0.83, "#4e6a2a", 0.45);                                                                 // grass: tussocks
    if (!small && kind === "chalk" && n3(gx / 6 + 41, gy / 3, 2) > 0.86) P.mix(x, y, "#e8e4d8", 0.6);
    if (!small && kind === "meadow" && (season === "spring" || season === "summer")) { const f = n3(gx / 1.2 + 71, gy / 1.2, 1);
      if (f > 0.92) P.put(x, y, ["#f4f0e0", "#e8d050", "#b070c0"][(x * 7 + y * 13) % 3]); }      // flowers in the hay
  }
  function drawTrees(P, trees, ctx, occ, W, H, R) {
    trees.sort((a, b) => a[1] - b[1]);
    for (const [x, y, r, kind] of trees) {
      const i = ctx.at(x, y); if (i < 0 || occ[i] || ctx.LV[i] <= 0) continue;
      let ok = true; for (let k = -1; k <= 1; k++) { const j = ctx.at(x + k, y + 2); if (j >= 0 && (occ[j] >= 3 || ctx.LV[j] <= 0)) ok = false; }
      if (!ok) continue;
      const kt = ctx.light ? 1 + ctx.light[i] * 0.4 : 1;                                           // trees keep their own leaves, lightly in the slope's light
      tree(kt === 1 ? P : Object.assign({}, P, { put: (a, b, c) => { P.put(a, b, c); P.scale(a, b, kt); } }), x, y, r, R, kind, ctx.season);
    }
  }
  Object.assign(X, { snowLies, paintLand, paintField, weatherField, weatherOver, skyOver, cloud, drawTrees });
})(C2X);
