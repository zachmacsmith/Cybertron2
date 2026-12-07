// c2viz/js/relief.js: the light on a generated world's land, from its heights at each pixel's own grain (ENGINE.md §12).
// The cells' heights (150 m apart) are joined smoothly (Catmull-Rom), not blended flat between cells, and a roughness is added from
// noise: more on rock, hills and moor, less on wet flats, by each cell's ecosystem (its terrain in older cells). That roughness is a
// presentation choice: the cells hold nothing finer than 150 m. Each pixel is lit by its own slope from the north-west, as the
// generator's picture lights a cell (landgen/picture.py), so the light follows the lie of the land instead of blurring across it.
// One rule for both scales: a pixel's step in metres decides which roughness it can show (none finer than 2.5 pixels).
(function (X) {
  "use strict";
  // gradient noise (smooth slopes: value noise's slopes show its lattice once lit)
  function perlin(seed) {
    const a = Array.from({ length: 256 }, (_, i) => i), p = new Uint16Array(512); let s = (seed >>> 0) || 1;
    for (let i = 255; i > 0; i--) { s = (Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9) >>> 0; const j = s % (i + 1); const t = a[i]; a[i] = a[j]; a[j] = t; }
    for (let i = 0; i < 512; i++) p[i] = a[i & 255];
    const GX = [1, -1, 0, 0, 0.7071, -0.7071, 0.7071, -0.7071], GY = [0, 0, 1, -1, 0.7071, 0.7071, -0.7071, -0.7071];
    const fade = (t) => t * t * t * (t * (t * 6 - 15) + 10);
    return (x, y) => {
      const x0 = Math.floor(x), y0 = Math.floor(y), xf = x - x0, yf = y - y0, xi = x0 & 255, yi = y0 & 255;
      const g = (ix, iy, dx, dy) => { const q = p[p[ix] + iy] & 7; return GX[q] * dx + GY[q] * dy; };
      const u = fade(xf), v = fade(yf), n00 = g(xi, yi, xf, yf), n10 = g(xi + 1, yi, xf - 1, yf), n01 = g(xi, yi + 1, xf, yf - 1), n11 = g(xi + 1, yi + 1, xf - 1, yf - 1);
      const a0 = n00 + (n10 - n00) * u, a1 = n01 + (n11 - n01) * u; return a0 + (a1 - a0) * v;
    };
  }
  // how rough each ground is, in metres at a 600 m wavelength (finer wavelengths smaller, as (λ/600)^1.3); a presentation choice
  const ROUGH = { "bare rock": 9, rock: 9, "hill pasture": 6, "upland pasture": 6, hills: 6, moor: 2.5, "blanket bog": 1.5, "lowland heath": 3.5,
    "sandy heath": 3.5, "sandy ground": 3, "upland oak wood": 5, "birch and pine wood": 4, "oak-ash wood": 3, "beech wood": 3, "alder carr": 1,
    woodland: 3, "deep forest": 3, "chalk grassland": 3.5, "chalk down": 3.5, scrub: 3, grassland: 2.5, "lowland loam": 2.5, "clay vale": 2,
    "hay meadow": 1.5, "river terrace": 1.5, "wet grassland": 1, "river floodplain": 0.8, fen: 0.5, reedbed: 0.5, saltmarsh: 0.4,
    "dune grassland": 4, coast: 2, water: 0 };
  const WAVES = [600, 200, 70, 24, 8];
  const K = 6, CAP = 0.22;                       // the light: 6 × the slope (the generator's 12, at half strength), within ±0.22

  // the ground's height in metres over a W × H grid whose point (x, y) stands at cell (ax·x + bx, ay·y + by) (cell centres on whole
  // numbers, rows north-up), with `pad` points more on every side: the cells' heights joined smoothly and the roughness this grid's
  // step can show (none shorter than `minWave` m: a road's way follows the land's broader lie, not each knoll). Returns { h, step } (h row by row over (W + 2·pad) × (H + 2·pad); step: metres between points)
  function groundHeights(V, W, H, ax, bx, ay, by, pad = 0, minWave = 0) {
    const Lg = X.groundLayers(V), nx = Lg.nx, ny = Lg.ny, cellM = Lg.km * 1000, step = cellM * ax;
    const words = Lg.eco ? Lg.ecos : Lg.terrains, wl = Lg.eco || Lg.terrain, amp = words.map((w) => ROUGH[w] ?? 2.5);
    const Ac = new Float32Array(nx * ny); for (let k = 0; k < nx * ny; k++) Ac[k] = (Lg.water[k] & 3) ? 0 : amp[wl[k]];
    const hc = (r, c) => Lg.h[(r < 0 ? 0 : r >= ny ? ny - 1 : r) * nx + (c < 0 ? 0 : c >= nx ? nx - 1 : c)] / 10;
    const cr = (p0, p1, p2, p3, t) => p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)));
    const pn = perlin(X.model(V).seed ^ 0x5eed), oct = WAVES.filter((l) => l >= 2.5 * step && l >= minWave).map((l, k) => [l, Math.pow(l / 600, 1.3), k * 37.1]);
    const W2 = W + 2 * pad, Hh = new Float32Array(W2 * (H + 2 * pad));
    for (let y = -pad; y < H + pad; y++) {
      const fy = ay * y + by, r1 = Math.floor(fy), ty = fy - r1, r0 = Math.max(0, Math.min(ny - 2, r1)), uy = Math.max(0, Math.min(1, fy - r0)), ym = fy * cellM;
      for (let x = -pad; x < W + pad; x++) {
        const fx = ax * x + bx, c1 = Math.floor(fx), tx = fx - c1;
        const row = (r) => cr(hc(r, c1 - 1), hc(r, c1), hc(r, c1 + 1), hc(r, c1 + 2), tx);
        let h = cr(row(r1 - 1), row(r1), row(r1 + 1), row(r1 + 2), ty);
        const c0 = Math.max(0, Math.min(nx - 2, c1)), ux = Math.max(0, Math.min(1, fx - c0)), k = r0 * nx + c0;
        const A = Ac[k] * (1 - ux) * (1 - uy) + Ac[k + 1] * ux * (1 - uy) + Ac[k + nx] * (1 - ux) * uy + Ac[k + nx + 1] * ux * uy;
        if (A > 0) { const xm = fx * cellM; for (const [l, a, o] of oct) h += A * a * 1.4 * pn(xm / l + o, ym / l + o); }
        Hh[(y + pad) * W2 + x + pad] = h;
      }
    }
    return { h: Hh, step };
  }
  // the light of a W × H drawing whose pixel (x, y) stands at cell (ax·x + bx, ay·y + by): signed, 0 flat, + lit, − shaded;
  // `strength` scales it (close up 0.65: a hillside spans hundreds of pixels there)
  function groundLight(V, W, H, ax, bx, ay, by, strength = 1) {
    return lightFrom(groundHeights(V, W, H, ax, bx, ay, by, 1), W, H, strength);
  }
  // the same from heights already found, with a pad of 1
  function lightFrom({ h: Hh, step }, W, H, strength = 1) {
    const W2 = W + 2, L = new Float32Array(W * H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const j = (y + 1) * W2 + x + 1, sx = (Hh[j + 1] - Hh[j - 1]) / (2 * step), sy = (Hh[j + W2] - Hh[j - W2]) / (2 * step);
      const v = (sx + sy) * K * strength, c = CAP * strength; L[y * W + x] = v > c ? c : v < -c ? -c : v;
    }
    return L;
  }
  // what the ground's own detail is, by its ecosystem or terrain (land.js draws it close up): a presentation choice
  const DETAIL_OF = (w) => /rock/.test(w) ? "rock" : /hill pasture|upland pasture|^hills$/.test(w) ? "hill" : /heath|sandy/.test(w) ? "heath"
    : /^moor$|bog/.test(w) ? "moor" : w === "scrub" ? "scrub" : /wet grassland|floodplain/.test(w) ? "rush" : /meadow/.test(w) ? "meadow"
    : /chalk/.test(w) ? "chalk" : /dune|coast/.test(w) ? "dune" : /fen|reed|salt|water/.test(w) ? "wet" : "grass";
  // the hour in a day close up, by the light's character, not its direction (kept from the north-west, so hills read as hills):
  // the engine holds no time within a day (a day is one step; its acts have an order, not a clock), so the hour is day.js's
  // presentation, and so is this. The sun's height runs from dawn (t = -0.15) through noon to sunset (t = 1), its noon height by the
  // season (summer 1, spring and autumn 0.65, winter 0.35: a northern sun); low sun lights the slopes more and warmer, with cool
  // shade, high sun flatter and whiter; under cloud, rain, snow or fog the sun counts for little. On the bare ground only (the
  // slope part): buildings, trees and people take only the colour of the light (dayGrade).
  const NOON = { summer: 1, spring: 0.65, autumn: 0.65, winter: 0.35 };
  const SUNNY = { clear: 1, gale: 0.6, rain: 0.3, "heavy rain": 0.15, snow: 0.2, fog: 0.1 };
  function sunAt(t, season, weather, storm) {
    const u = Math.max(0, Math.min(1, (t + 0.15) / 1.15)), h = (NOON[season] ?? 0.8) * Math.pow(Math.sin(Math.PI * u), 1.6);   // slow to rise and set
    const s = t >= 1 ? 0 : (SUNNY[weather] ?? 0.8) * (storm ? 0.3 : 1);
    return { h, s, low: Math.max(0, 1 - h / 0.6), eve: t > 0.45 };
  }
  // each pixel's channels go v → v·(1 − a) + b (a light, a shade and a tint at once), straight on the painter's buffer: a frame of
  // the day is drawn many times a second, so no call per pixel
  const rgb = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const WARM_AM = rgb("#ffcc80"), WARM_PM = rgb("#ffa050"), COOL = rgb("#3c4a78"), GOLD_AM = rgb("#ffd090"), GOLD_PM = rgb("#ff9850"), NOONW = rgb("#fffaf0");
  const ch = (c, s, a, b) => { const v = ((c >> s) & 255) * a + b; return (v < 0 ? 0 : v > 255 ? 255 : v | 0) << s; };
  function dayLight(P, sun, t, season) {
    const S = sunAt(t, season, sun && sun.weather, sun && sun.storm);
    if (!sun || !sun.light || S.s <= 0) return S;
    const L = sun.light, G = sun.ground, B = P.buf, n = L.length;
    const c = S.s * (0.7 - 1.1 * S.h), warm = S.s * S.low, wc = S.eve ? WARM_PM : WARM_AM;          // c: the slope light's change
    for (let i = 0; i < n; i++) { const k = L[i]; if (!G[i] || !k) continue;
      const d = c * k, r = k / 0.143; let up, m, col;                                                // up: + lighten, − darken; m: the tint
      if (k > 0) { up = d * 0.8; m = warm > 0 ? Math.min(0.3, 0.25 * warm * r) : 0; col = wc; }
      else { up = d * 0.75; m = warm > 0 ? Math.min(0.2, -0.15 * warm * r) : 0; col = COOL; }
      const a = up > 0 ? up : -up, lift = up > 0 ? 255 * up : 0, keep = (1 - a) * (1 - m), q = 1 - m;
      const x = B[i]; B[i] = ch(x, 16, keep, lift * q + col[0] * m) | ch(x, 8, keep, lift * q + col[1] * m) | ch(x, 0, keep, lift * q + col[2] * m); }
    return S;
  }
  // the colour of the light over everything drawn: golden when the sun is low (redder in the evening), whiter at noon
  function dayGrade(P, S) {
    const g = 0.16 * S.s * S.low, w = 0.05 * S.s * S.h; if (g <= 0.005 && w <= 0.005) return;
    const gc = S.eve ? GOLD_PM : GOLD_AM, B = P.buf, keep = (1 - g) * (1 - w), b = [0, 1, 2].map((j) => (gc[j] * g) * (1 - w) + NOONW[j] * w);
    for (let i = 0; i < B.length; i++) { const x = B[i]; B[i] = ch(x, 16, keep, b[0]) | ch(x, 8, keep, b[1]) | ch(x, 0, keep, b[2]); }
  }
  Object.assign(X, { groundHeights, groundLight, lightFrom, DETAIL_OF, perlin, sunAt, dayLight, dayGrade });
})(C2X);
