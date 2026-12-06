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

  // the light of a W × H drawing whose pixel (x, y) stands at cell (ax·x + bx, ay·y + by) (cell centres on whole numbers, rows
  // north-up): signed, 0 flat, + lit, − shaded; `strength` scales it (close up 0.65: a hillside spans hundreds of pixels there)
  function groundLight(V, W, H, ax, bx, ay, by, strength = 1) {
    const Lg = X.groundLayers(V), nx = Lg.nx, ny = Lg.ny, cellM = Lg.km * 1000, step = cellM * ax;
    const words = Lg.eco ? Lg.ecos : Lg.terrains, wl = Lg.eco || Lg.terrain, amp = words.map((w) => ROUGH[w] ?? 2.5);
    const Ac = new Float32Array(nx * ny); for (let k = 0; k < nx * ny; k++) Ac[k] = (Lg.water[k] & 3) ? 0 : amp[wl[k]];
    const hc = (r, c) => Lg.h[(r < 0 ? 0 : r >= ny ? ny - 1 : r) * nx + (c < 0 ? 0 : c >= nx ? nx - 1 : c)] / 10;
    const cr = (p0, p1, p2, p3, t) => p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)));
    const pn = perlin(X.model(V).seed ^ 0x5eed), oct = WAVES.filter((l) => l >= 2.5 * step).map((l, k) => [l, Math.pow(l / 600, 1.3), k * 37.1]);
    const W2 = W + 2, Hh = new Float32Array(W2 * (H + 2));
    for (let y = -1; y <= H; y++) {
      const fy = ay * y + by, r1 = Math.floor(fy), ty = fy - r1, r0 = Math.max(0, Math.min(ny - 2, r1)), uy = Math.max(0, Math.min(1, fy - r0)), ym = fy * cellM;
      for (let x = -1; x <= W; x++) {
        const fx = ax * x + bx, c1 = Math.floor(fx), tx = fx - c1;
        const row = (r) => cr(hc(r, c1 - 1), hc(r, c1), hc(r, c1 + 1), hc(r, c1 + 2), tx);
        let h = cr(row(r1 - 1), row(r1), row(r1 + 1), row(r1 + 2), ty);
        const c0 = Math.max(0, Math.min(nx - 2, c1)), ux = Math.max(0, Math.min(1, fx - c0)), k = r0 * nx + c0;
        const A = Ac[k] * (1 - ux) * (1 - uy) + Ac[k + 1] * ux * (1 - uy) + Ac[k + nx] * (1 - ux) * uy + Ac[k + nx + 1] * ux * uy;
        if (A > 0) { const xm = fx * cellM; for (const [l, a, o] of oct) h += A * a * 1.4 * pn(xm / l + o, ym / l + o); }
        Hh[(y + 1) * W2 + x + 1] = h;
      }
    }
    const L = new Float32Array(W * H);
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
  Object.assign(X, { groundLight, DETAIL_OF, perlin });
})(C2X);
