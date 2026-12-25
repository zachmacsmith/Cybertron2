// The compare page: the choices at the top (kept in the address, so a view can be shared), and the charts under them, drawn from the
// runs' chart files. The arithmetic is compare.js's.
import { HF } from "./common.js";
import * as K from "./compare.js";

const Q = new URLSearchParams(location.search), BASE = (Q.get("data") || HF).replace(/\/$/, "");
const $ = (id) => document.getElementById(id);
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const k in attrs) k === "style" ? e.style.cssText = attrs[k] : e.setAttribute(k, attrs[k]); e.append(...kids.filter((x) => x != null)); return e; };
const NS = "http://www.w3.org/2000/svg";
const s = (tag, attrs, parent, text) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; parent.append(e); return e; };

// a model's colour is its own on every chart: a hue a family, darker for the newer (the Society Eval charts' colours)
const COLOUR = { "Fable 5.2": "#1b1b1b", "Opus 5.6": "#00704a", "Opus 5.5": "#1baf7a", "Opus 5": "#8a9a1c", "Sonnet 5.6": "#8a2f0c", "Sonnet 5.5": "#eb6834", "Sonnet 5": "#e87ba4",
  "Sonnet 4.5": "#d9a441", "Haiku 5.5": "#3a6fb0", "Haiku 4.5": "#7b61c9" };
const ORDER = Object.keys(COLOUR), colour = (m) => COLOUR[m] || "#777";
const byOrder = (a, b) => (ORDER.indexOf(a) + 99) % 99 - (ORDER.indexOf(b) + 99) % 99;
const PARTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"], REST = "#9c9c9c";
const SHAPES = ["circle", "square", "diamond", "triangle", "circle"];

// ---- reading: a few files at a time, trying again when the Hub is busy; each file once
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
let busy = 0; const line = [];
const pump = () => { while (busy < 6 && line.length) { busy++; const [f, ok, ko] = line.shift(); f().then(ok, ko).finally(() => { busy--; pump(); }); } };
const read = (path) => new Promise((ok, ko) => { line.push([async () => {
  for (let i = 0; ; i++) {
    const r = await fetch(`${BASE}/${path}`).catch((e) => ({ ok: false, status: 0, e }));
    if (r.ok) return r.json();
    if (i >= 5 || (r.status && r.status !== 429 && r.status < 500)) throw new Error(`${path}: ${r.status || "no connection"}`);
    await wait(700 * 2 ** i);
  }
}, ok, ko]); pump(); });
const FILES = {}, CH = {}, BAD = {};
const chart = (run) => FILES[run] = FILES[run] || read(`charts/${encodeURIComponent(run)}.json`).then((c) => { CH[run] = c; }, (e) => { BAD[run] = e.message; delete FILES[run]; });

// ---- the choices
let T, VIEW = new Set(), S;
const setups = () => Object.keys(T.setups).filter((x) => S.worlds.includes(x));
const asDefined = (id) => ({ set: id, worlds: [...T.sets[id].setups], models: [...T.sets[id].models], day: T.sets[id].day, repeats: false, measure: S ? S.measure : "alive", score: T.sets[id].score || "share", split: S ? S.split : "gained" });
function fromAddress() {
  const list = (k) => Q.has(k) ? Q.get(k).split(",").filter(Boolean) : null;
  S = asDefined(T.sets[Q.get("set")] ? Q.get("set") : Object.keys(T.sets)[0]);
  const w = (list("worlds") || []).filter((x) => T.setups[x]); if (w.length) S.worlds = w;
  if (list("models")) { const m = list("models").map((x) => x.replace(/_/g, " ")).filter((x) => every().includes(x)); if (m.length) S.models = m; }
  if (+Q.get("day") >= 5) S.day = Math.min(100, Math.round(+Q.get("day")));
  S.repeats = Q.get("repeats") === "1";
  if (K.MEASURES[Q.get("measure")]) S.measure = Q.get("measure");
  if (K.SPLITS[Q.get("split")]) S.split = Q.get("split");
  if (["share", "ratio"].includes(Q.get("score"))) S.score = Q.get("score");
}
const every = () => [...new Set(Object.values(T.setups).flatMap((x) => x.runs.flatMap((r) => r.models)))].sort(byOrder);
const same = (a, b) => a.length === b.length && a.every((x) => b.includes(x));
function toAddress() {
  const D = asDefined(S.set), q = new URLSearchParams();
  if (Q.has("data")) q.set("data", Q.get("data"));
  q.set("set", S.set);
  if (!same(S.worlds, D.worlds)) q.set("worlds", S.worlds.join(","));
  if (!same(S.models, D.models)) q.set("models", S.models.map((m) => m.replace(/ /g, "_")).join(","));
  if (S.day !== D.day) q.set("day", S.day);
  if (S.repeats) q.set("repeats", 1);
  if (S.measure !== "alive") q.set("measure", S.measure);
  if (S.score !== D.score) q.set("score", S.score);
  if (S.split !== "gained") q.set("split", S.split);
  history.replaceState(null, "", "?" + q);
}
const changed = () => { const D = asDefined(S.set); return !same(S.worlds, D.worlds) || !same(S.models, D.models) || S.day !== D.day || S.repeats; };

function controls() {
  $("controls").hidden = false;
  $("set").replaceChildren(...Object.entries(T.sets).map(([id, x]) => h("option", { value: id, ...(id === S.set ? { selected: "" } : {}) }, x.title)));
  $("reset").hidden = !changed();
  const chip = (on, label, f, c) => { const b = h("button", { class: "chip", type: "button", "aria-pressed": on, style: c ? `--c:${c}` : "" }, c ? h("i") : null, label); b.onclick = f; return b; };
  const flip = (k, v) => () => { const on = S[k].includes(v); if (on && S[k].length === 1) return; S[k] = on ? S[k].filter((x) => x !== v) : [...S[k], v]; show(document.activeElement.textContent); };
  $("worlds").replaceChildren($("worlds").firstElementChild, ...Object.keys(T.setups).map((x) => chip(S.worlds.includes(x), K.title(T, x), flip("worlds", x))));
  const here = new Set(setups().flatMap((x) => K.parts(T, x).map((p) => p.model)));
  $("models").replaceChildren($("models").firstElementChild, ...every().filter((m) => here.has(m) || S.models.includes(m)).map((m) => chip(S.models.includes(m), m, flip("models", m), colour(m))));
  $("day").value = S.day; $("dayv").textContent = S.day; $("repeats").setAttribute("aria-pressed", S.repeats);
  $("repeats").hidden = !T.sets[S.set].counts;                               // the set shows every run already
  $("score").value = S.score;
  picker("measure", K.MEASURES); picker("split", K.SPLITS);
}

// the charts to choose from: the usual ones, the one chosen from the rest if it is, and a button that opens the rest
function picker(k, all) {
  const box = $(k), had = box.contains(document.activeElement), usual = Object.keys(all).filter((x) => all[x].pick), rest = Object.keys(all).filter((x) => !all[x].pick);
  const one = (x) => { const b = h("button", { type: "button", "aria-pressed": x === S[k] }, all[x].pick || all[x].name); b.onclick = () => { S[k] = x; show(); }; return b; };
  const menu = h("div", { hidden: "" }, ...rest.map(one)), open = h("button", { type: "button", "aria-expanded": "false" }, "More charts"), more = h("div", { class: "more" }, open, menu);
  const set = (on) => { menu.hidden = !on; open.setAttribute("aria-expanded", on); };
  open.onclick = () => set(menu.hidden);
  more.onkeydown = (e) => { if (e.key === "Escape") { set(false); open.focus(); } };
  more.addEventListener("focusout", (e) => { if (e.relatedTarget && !more.contains(e.relatedTarget)) set(false); });
  box.replaceChildren(...[...usual, ...rest.filter((x) => x === S[k])].map(one), more);
  if (had) box.querySelector("[aria-pressed=true]").focus({ preventScroll: true });
}
addEventListener("pointerdown", (e) => document.querySelectorAll(".more").forEach((m) => { if (!m.contains(e.target)) { m.lastChild.hidden = true; m.firstChild.setAttribute("aria-expanded", "false"); } }));

// ---- the tooltip and the highlight
const tip = $("tip");
function tell(ev, head, rows) {
  tip.replaceChildren(h("div", { class: "h" }, head), ...rows.map((r) => h("div", { class: "r", style: `--c:${r.c || "transparent"}` }, h("i"), h("span", {}, r.name), h("b", {}, r.v))));
  tip.style.display = "block";
  const w = tip.offsetWidth, t = tip.offsetHeight, b = ev.clientX == null ? ev.target.getBoundingClientRect() : null, x = b ? b.right : ev.clientX, y = b ? b.top : ev.clientY;
  tip.style.left = `${Math.max(4, x + 16 + w > innerWidth ? x - w - 16 : x + 16)}px`; tip.style.top = `${Math.max(4, Math.min(innerHeight - t - 4, y + 12))}px`;
}
const hush = () => { tip.style.display = "none"; };
const light = (m) => document.querySelectorAll("[data-m]").forEach((e) => e.classList.toggle("dim", !!m && e.dataset.m !== m));
addEventListener("scroll", hush, { passive: true });
const open = (run) => { location.href = VIEW.has(run) ? `run.html?id=${encodeURIComponent("hub:" + run)}` : `https://huggingface.co/datasets/zachmacsmith/cybertron2-runs/tree/main/runs/${encodeURIComponent(run)}`; };

// ---- numbers and axes
const num = (v, unit) => { if (v == null) return "–"; const a = Math.abs(v), t = a >= 1000 ? Math.round(v).toLocaleString("en") : a >= 100 || Number.isInteger(v) ? String(Math.round(v)) : a >= 10 ? v.toFixed(1) : v.toFixed(2); return unit === "$" ? `$${t}` : unit === "%" ? `${+v.toFixed(1)}%` : t + (unit || ""); };
function ticks(max, n = 4) { if (!(max > 0)) return [0, 1]; const raw = max / n, p = 10 ** Math.floor(Math.log10(raw)), st = [1, 2, 2.5, 5, 10].map((k) => k * p).find((k) => k >= raw * 0.999); return Array.from({ length: Math.ceil(max / st - 1e-9) + 1 }, (_, i) => +(i * st).toPrecision(10)); }

// ---- the score bars: a bar a model, its worlds as marks over it
function shape(g, k, x, y, c) {
  const a = { fill: c, stroke: "#fff", "stroke-width": 1.5 }, r = 4.5;
  if (k === "circle") s("circle", { cx: x, cy: y, r, ...a }, g); else if (k === "square") s("rect", { x: x - 4, y: y - 4, width: 8, height: 8, ...a }, g);
  else s("path", { d: k === "diamond" ? `M${x},${y - 5.5}l5.5,5.5l-5.5,5.5l-5.5,-5.5z` : `M${x},${y - 5}l5.5,9.5h-11z`, ...a }, g);
}
function bars(host, rows, kind, name, sub) {
  const unit = kind === "share" ? "%" : kind === "ratio" ? "×" : "", ws = setups(), many = ws.length > 1;
  const got = rows.filter((r) => ws.some((w) => r.at[w])).sort((a, b) => (b.pooled != null) - (a.pooled != null) || (kind === "missed" ? 1 : -1) * ((a.pooled ?? 0) - (b.pooled ?? 0)));
  const W = Math.max(300, host.clientWidth || 500), L = 84, R = 52, RH = many ? 46 : 34, H = got.length * RH + 26;
  const top = ticks(Math.max(0, ...got.flatMap((r) => [r.pooled || 0, ...ws.map((w) => r.at[w] ? r.at[w].v : 0)])), 4), X = (v) => L + (W - L - R) * v / top[top.length - 1];
  const svg = document.createElementNS(NS, "svg"); svg.setAttribute("class", "chart"); svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("role", "img"); svg.setAttribute("aria-label", name);
  for (const t of top) { s("line", { x1: X(t), x2: X(t), y1: 0, y2: H - 22, class: t ? "g" : "base" }, svg); s("text", { x: X(t), y: H - 6, "text-anchor": "middle" }, svg, num(t, unit)); }
  got.forEach((r, i) => {
    const y = i * RH + (many ? 28 : 17), g = s("g", { class: "hit", tabindex: 0, "data-m": r.model, "aria-label": `${r.model}: ${num(r.pooled, unit)}` }, svg), c = colour(r.model);
    s("rect", { x: 0, y: i * RH, width: W, height: RH, fill: "transparent" }, g);
    s("text", { x: L - 10, y: y + 4, "text-anchor": "end", class: "ink" }, g, r.model);
    if (r.pooled != null) { const w = Math.max(1, X(r.pooled) - L), q = Math.min(4, w / 2); s("path", { d: `M${L},${y - 9}h${w - q}q${q},0 ${q},${q}v${18 - 2 * q}q0,${q} ${-q},${q}h${-(w - q)}z`, fill: c }, g); s("text", { x: X(r.pooled) + 7, y: y + 4, class: "num" }, g, num(r.pooled, unit)); }
    else s("text", { x: L + 6, y: y + 4 }, g, "not pooled");
    if (many) ws.forEach((w, k) => { if (r.at[w]) shape(g, SHAPES[k % SHAPES.length], X(r.at[w].v), y - 17, c); });
    const on = (ev) => { light(r.model); tell(ev, r.model, [...(many ? [{ name: "Pooled", v: num(r.pooled, unit), c }] : []), ...ws.map((w) => ({ name: K.title(T, w) + (r.at[w] && r.at[w].n > 1 ? `, mean of ${num(r.at[w].n)} runs` : ""), v: num(r.at[w] && r.at[w].v, unit) }))]); };
    g.addEventListener("pointermove", on); g.addEventListener("focus", on); g.addEventListener("pointerleave", () => { hush(); light(); }); g.addEventListener("blur", () => { hush(); light(); });
  });
  host.replaceChildren(h("figcaption", {}, name, h("small", {}, sub)), svg);
  if (many) { const key = h("div", { class: "key" }); ws.forEach((w, k) => { const m = document.createElementNS(NS, "svg"); m.setAttribute("width", 13); m.setAttribute("height", 13); shape(m, SHAPES[k % SHAPES.length], 6.5, 6.5, "#777"); key.append(h("span", {}, m, K.title(T, w))); }); host.append(key); }
}

// ---- the lines: a line a run in its model's colour, to its own last day; one x-axis, to the longest run's last
function lines(host, name, sub, runs, unit, days, yTop) {
  const W = Math.max(300, host.clientWidth || 500), H = 270, L = 44, R = 78, B = 24, X = (i) => L + (W - L - R) * i / Math.max(1, days - 1);
  const ty = ticks(yTop, 4), Y = (v) => 8 + (H - B - 8) * (1 - v / ty[ty.length - 1]);
  const svg = document.createElementNS(NS, "svg"); svg.setAttribute("class", "chart"); svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("role", "img"); svg.setAttribute("aria-label", `${name}: ${K.MEASURES[S.measure].name}`);
  for (const t of ty) { s("line", { x1: L, x2: W - R, y1: Y(t), y2: Y(t), class: t ? "g" : "base" }, svg); s("text", { x: L - 7, y: Y(t) + 4, "text-anchor": "end" }, svg, num(t, unit)); }
  const step = days > 60 ? 25 : days > 24 ? 10 : 5;
  for (let d = 1; d <= days; d = d === 1 ? step : d + step) s("text", { x: X(d - 1), y: H - 6, "text-anchor": "middle" }, svg, d === 1 ? "day 1" : d);
  if (S.day < days) s("line", { x1: X(S.day - 1), x2: X(S.day - 1), y1: 8, y2: H - B, class: "dday" }, svg);
  const ends = {};
  for (const r of runs) {
    let d = "", pen = false, end = null;
    r.ys.forEach((v, i) => { if (v == null) { pen = false; return; } d += `${pen ? "L" : "M"}${X(i).toFixed(1)},${Y(v).toFixed(1)}`; pen = true; end = [i, v]; });
    if (!end) continue;
    s("path", { d, class: "l", stroke: colour(r.model), "data-m": r.model }, svg);
    if (end[0] < days - 1 || !r.over) s("circle", { cx: X(end[0]), cy: Y(end[1]), r: 4, fill: r.over ? "#fff" : colour(r.model), stroke: r.over ? colour(r.model) : "#fff", "stroke-width": 1.5, "data-m": r.model }, svg);
    const e = ends[r.label || r.model]; if (!e || end[0] > e.i) ends[r.label || r.model] = { i: end[0], y: Y(end[1]), m: r.model };
  }
  // a name at the end of each model's longest line; close ones moved apart
  const names = Object.entries(ends).map(([t, e]) => ({ t, ...e })).sort((a, b) => a.y - b.y), room = 13;
  names.forEach((n, i) => { n.at = i ? Math.max(n.y, names[i - 1].at + room) : n.y; });
  for (let i = names.length - 1, lim = H - B + 4; i >= 0; i--) { names[i].at = Math.min(names[i].at, lim); lim = names[i].at - room; }
  for (const n of names) { const g = s("g", { "data-m": n.m }, svg); s("rect", { x: W - R + 7, y: n.at - 1.5, width: 9, height: 3, fill: colour(n.m) }, g); s("text", { x: W - R + 20, y: n.at + 4, class: "ink" }, g, n.t); }
  const cross = s("line", { y1: 8, y2: H - B, class: "cross", visibility: "hidden" }, svg), hit = s("rect", { x: L - 6, y: 0, width: W - L - R + 12, height: H - B, fill: "transparent", style: "cursor:pointer", class: "hit", tabindex: 0, "aria-label": `${name}: the values day by day; left and right to move` }, svg);
  let near = null, at = Math.min(S.day, days) - 1;
  const point = (ev, i, y) => {
    at = Math.max(0, Math.min(days - 1, i)); cross.setAttribute("x1", X(at)); cross.setAttribute("x2", X(at)); cross.setAttribute("visibility", "visible");
    const here = runs.filter((r) => r.ys[at] != null).sort((a, b) => b.ys[at] - a.ys[at]);
    near = y == null || !here.length ? null : here.reduce((a, b) => Math.abs(Y(b.ys[at]) - y) < Math.abs(Y(a.ys[at]) - y) ? b : a);
    if (near && Math.abs(Y(near.ys[at]) - y) > 40) near = null;
    light(near && near.model);
    tell(ev, `Day ${at + 1}`, here.slice(0, 16).map((r) => ({ name: (r.label || r.model) + (r.against ? `, facing ${r.against}` : "") + (r === near ? ` (${r.run}, click to open)` : ""), v: num(r.ys[at], unit), c: colour(r.model) })));
  };
  hit.addEventListener("pointermove", (ev) => { const b = svg.getBoundingClientRect(), k = W / b.width; point(ev, Math.round(((ev.clientX - b.left) * k - L) / (W - L - R) * (days - 1)), (ev.clientY - b.top) * k); });
  const off = () => { hush(); light(); cross.setAttribute("visibility", "hidden"); };
  hit.addEventListener("pointerleave", off); hit.addEventListener("blur", off); hit.addEventListener("focus", (ev) => { if (hit.matches(":focus-visible")) point({ target: svg }, at); });
  hit.addEventListener("keydown", (ev) => { const d = { ArrowLeft: -1, ArrowRight: 1 }[ev.key]; if (d) { ev.preventDefault(); point({ target: svg }, at + d); } });
  hit.addEventListener("click", () => near && open(near.run));
  host.replaceChildren(h("figcaption", {}, name, sub ? h("small", {}, sub) : null), svg);
}

// ---- a breakdown: a bar a model (or a run, where the files do not split a world by people), in parts
function stack(host, name, sub, rows, unit, keys, top) {
  const W = Math.max(300, host.clientWidth || 500), L = 128, R = 56, RH = 30, H = rows.length * RH + 24, tx = ticks(top, 3), X = (v) => L + (W - L - R) * v / tx[tx.length - 1];
  const svg = document.createElementNS(NS, "svg"); svg.setAttribute("class", "chart"); svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("role", "img"); svg.setAttribute("aria-label", name);
  for (const t of tx) { s("line", { x1: X(t), x2: X(t), y1: 0, y2: H - 20, class: t ? "g" : "base" }, svg); s("text", { x: X(t), y: H - 5, "text-anchor": "middle" }, svg, num(t)); }
  rows.forEach((r, i) => {
    const y = i * RH + 5, g = s("g", { class: "hit", tabindex: 0, "data-m": r.model, "aria-label": `${r.label}: ${num(r.total)} ${unit}` }, svg); let x = 0;
    s("rect", { x: 0, y: i * RH, width: W, height: RH, fill: "transparent" }, g);
    r.label.split(" / ").forEach((t, k, a) => s("text", { x: L - 10, y: y + 13 + (k - (a.length - 1) / 2) * 13, "text-anchor": "end", class: "ink" }, g, t + (k < a.length - 1 ? " /" : "")));
    for (const [k, c] of keys) { const v = k === "other" ? K.sum(r.parts.filter((p) => !keys.some((q) => q[0] === p.key)).map((p) => p.v)) : (r.parts.find((p) => p.key === k) || { v: 0 }).v; if (v > 0) { const w = X(x + v) - X(x); s("rect", { x: X(x), y, width: Math.max(0.5, w - (w > 4 ? 2 : 0)), height: 18, fill: c }, g); x += v; } }
    s("text", { x: X(x) + 6, y: y + 13, class: "num" }, g, num(r.total));
    const on = (ev) => tell(ev, `${r.label}: ${num(r.total)} ${unit}${r.n > 1 ? `, mean of ${r.n} runs` : ""}`, [...r.parts].sort((a, b) => b.v - a.v).filter((p) => p.v > 0).slice(0, 14).map((p) => ({ name: p.key, v: num(p.v), c: (keys.find((k) => k[0] === p.key) || [0, REST])[1] })));
    g.addEventListener("pointermove", on); g.addEventListener("focus", on); g.addEventListener("pointerleave", hush); g.addEventListener("blur", hush);
  });
  host.replaceChildren(h("figcaption", {}, name, sub ? h("small", {}, sub) : null), svg);
}

// ---- everything under the choices
let turn = 0;
async function show(focus) {
  toAddress(); controls();
  if (focus) [...document.querySelectorAll(".chip")].find((b) => b.textContent === focus)?.focus();
  const my = ++turn, shown = setups().map((x) => ({ setup: x, parts: K.chosen(T, S.set, x, S.repeats) })), need = [...new Set(shown.flatMap((x) => x.parts.filter((p) => S.models.includes(p.model) || p.model === "Haiku 5.5").map((p) => p.run)))];
  if (need.some((r) => !CH[r])) { $("main").classList.add("wait"); $("status").textContent = `Loading ${need.filter((r) => !CH[r]).length} runs.`; }
  await Promise.all(need.map((r) => CH[r] || chart(r)));
  if (my !== turn) return;
  $("main").classList.remove("wait"); $("main").hidden = false; $("status").textContent = "";
  const lost = need.filter((r) => !CH[r]); if (lost.length) $("status").replaceChildren(h("span", { class: "err" }, `Could not load ${lost.length} of ${need.length} runs, so they are missing below: ${lost.join(", ")}. Reload to try again.`));
  draw(shown);
}
function draw(shown) {
  const models = [...S.models].sort(byOrder), set = T.sets[S.set], D = S.day, many = shown.length > 1;
  $("setnote").replaceChildren(set.question, ...(set.note ? [h("small", {}, set.note + ".")] : []), ...(changed() ? [h("small", {}, `You have changed this view from ${set.title} as defined.`)] : []));
  // scores
  const A = K.table(T, shown, models, D, S.score, CH), M = K.table(T, shown, models, D, "missed", CH), pool = many ? "Bar: the worlds pooled. Marks: each world" : "";
  $("scoreh").textContent = `To day ${D}`;
  bars($("bar1"), A, S.score, S.score === "share" ? "Person-days lived, as a share of the most possible" : "Person-days lived, against Haiku 5.5 in the same place", pool || "Longer is better");
  bars($("bar2"), M, "missed", "Missed meals per 10 person-days", many ? "Bar: the worlds' mean. Shorter is better" : "Shorter is better");
  const out = A.filter((r) => r.pooled == null && r.why.length);
  $("left").replaceChildren(...(S.score === "share" ? ["100% would be every founder and child fed and safe, and every couple having children as fast as the engine allows. "] : []),
    ...(out.length ? [many ? "Not pooled: " : "Not scored: ", out.map((r) => `${r.model} (${r.why.join("; ")})`).join(", "), "."] : []));
  const unit = S.score === "share" ? "%" : "×";
  $("tbl").replaceChildren(h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, "Model"), ...(many ? [h("th", {}, "Pooled")] : []), ...shown.flatMap((x) => [h("th", {}, K.title(T, x.setup)), h("th", {}, "Missed meals"), h("th", {}, "Runs")]))),
    h("tbody", {}, ...A.map((r, i) => h("tr", {}, h("td", {}, r.model), ...(many ? [h("td", { class: "n" }, num(r.pooled, unit))] : []), ...shown.flatMap((x) => { const a = r.at[x.setup], m = M[i].at[x.setup];
      return [h("td", { class: "n" }, num(a && a.v, unit)), h("td", { class: "n" }, num(m && m.v)), h("td", {}, ...[...new Set((a || m || { runs: [] }).runs.map((q) => q.run))].flatMap((q, k) => [k ? ", " : null, link(q)]))]; }))))));
  // lines
  const ME = K.MEASURES[S.measure], P = [], gone = []; $("lineh").textContent = ME.name;
  for (const { setup, parts } of shown) {
    const peoples = ME.scope === "people" ? T.setups[setup].peoples || [null] : [null];
    for (const people of peoples) {
      const c = K.ceilingOf(T, setup, people), seen = new Set();
      const runs = parts.filter((p) => S.models.includes(p.model) && CH[p.run] && (ME.scope !== "people" || p.people === people) && (ME.scope === "people" || !seen.has(p.run) && seen.add(p.run)))
        .map((p) => ({ ...p, ys: ME.of(CH[p.run], ME.scope === "people" ? p.people : null, c), over: K.over(CH[p.run], ME.scope === "people" ? p.people : null), label: ME.scope === "run" && T.setups[setup].peoples ? p.key.replace(/(\w)\w* (\S+) \/ (\w)\w* (\S+)/, "$1$2 / $3$4") : null, against: ME.scope === "people" ? p.against : null })).filter((r) => r.ys);
      const name = K.title(T, setup) + (people ? `: ${people}` : "");
      if (!runs.length) { gone.push(name); continue; }
      P.push({ name, runs, sub: ME.scope === "run" && T.setups[setup].peoples ? `both peoples together; lines are named ${T.setups[setup].peoples.join(" / ")}` : "" });
    }
  }
  const days = Math.max(1, ...P.flatMap((p) => p.runs.map((r) => r.ys.length)));
  const figs = P.map(() => h("figure")); $("lines").replaceChildren(...figs);
  P.forEach((p, i) => lines(figs[i], p.name, p.sub, p.runs, ME.unit, days, Math.max(0, ...p.runs.flatMap((r) => r.ys.map((v) => v || 0)))));
  $("linenote").textContent = `One line a run. A filled end is a run that stopped or is still going with people alive; an open end, everyone had died.${S.day < days ? ` The dotted line is day ${S.day}.` : ""}${gone.length ? ` Nothing to draw for ${gone.join(", ")}: ${ME.ceiling ? "no ceiling worked out, or no run of these models" : "no run of these models, or their files do not hold it"}.` : ""}`;
  // breakdown
  const SP = K.SPLITS[S.split], G = []; $("splitname").textContent = SP.name;
  for (const { setup, parts } of shown) for (const people of SP.scope === "people" ? T.setups[setup].peoples || [null] : [null]) {
    const rows = {};
    const seen = new Set();
    for (const p of parts) {
      if (!S.models.includes(p.model) || !CH[p.run] || (SP.scope === "people" && p.people !== people) || (SP.scope === "run" && (seen.has(p.run) || !seen.add(p.run))) || K.personDays(CH[p.run], SP.scope === "people" ? people : null, D) == null) continue;
      (rows[SP.scope === "run" ? p.key : p.model] ||= []).push({ p, x: SP.of(CH[p.run], people, D) });
    }
    const list = Object.entries(rows).map(([label, xs]) => { const keys = [...new Set(xs.flatMap((q) => q.x.map((z) => z.key)))], parts = keys.map((key) => ({ key, v: K.sum(xs.map((q) => (q.x.find((z) => z.key === key) || { v: 0 }).v)) / xs.length })); return { label, model: xs[0].p.model, n: xs.length, parts, total: K.sum(parts.map((z) => z.v)) }; }).sort((a, b) => byOrder(a.model, b.model));
    if (list.length) G.push({ name: K.title(T, setup) + (people ? `: ${people}` : ""), rows: list,
      sub: SP.scope === "run" && T.setups[setup].peoples ? `both peoples together, by the models of ${T.setups[setup].peoples.join(" / ")}` : null });
  }
  const tot = {}; for (const g of G) for (const r of g.rows) for (const p of r.parts) tot[p.key] = (tot[p.key] || 0) + p.v;
  const ks = Object.keys(tot).filter((k) => tot[k] > 0).sort((a, b) => tot[b] - tot[a]), keys = ks.slice(0, PARTS.length).map((k, i) => [k, PARTS[i]]); if (ks.length > PARTS.length) keys.push(["other", REST]);
  $("splith").textContent = `Broken down, to day ${D}`;
  $("splitkey").replaceChildren(...keys.map(([k, c]) => h("span", {}, h("i", { style: `background:${c}` }), k === "work" ? "work (fields and tasks)" : k)));
  const fs = G.map(() => h("figure")); $("splits").replaceChildren(...fs);
  G.forEach((g, i) => stack(fs[i], g.name, g.sub, g.rows, SP.unit, keys, Math.max(...g.rows.map((r) => r.total))));
  $("splitnote").textContent = `Totals in ${SP.unit}, counting only runs that reached day ${D} or had died out.${SP.scope === "run" ? " Food made from other food, such as bread from grain, is left out: it is neither gained nor lost." : ""}${G.length ? "" : " No run shown does."}`;
}
const link = (run) => { const a = h("a", { href: VIEW.has(run) ? `run.html?id=${encodeURIComponent("hub:" + run)}` : `https://huggingface.co/datasets/zachmacsmith/cybertron2-runs/tree/main/runs/${encodeURIComponent(run)}` }, run); return a; };

// ---- start
$("set").onchange = () => { S = asDefined($("set").value); show(); };
$("reset").onclick = () => { S = asDefined(S.set); show(); };
$("day").oninput = () => { S.day = +$("day").value; $("dayv").textContent = S.day; clearTimeout(show.t); show.t = setTimeout(() => show(), 120); };
$("repeats").onclick = () => { S.repeats = !S.repeats; show(); };
$("score").onchange = () => { S.score = $("score").value; show(); };
let w0 = innerWidth; addEventListener("resize", () => { if (innerWidth !== w0) { w0 = innerWidth; clearTimeout(show.t); show.t = setTimeout(() => show(), 150); } });
try {
  const views = read("viewer/catalog.json").then((c) => { VIEW = new Set(c.runs.map((r) => r.name)); }, () => {});
  T = await read("charts/experiments.json");
  if (!T.sets) throw new Error("the published table has no sets yet");
  fromAddress(); await views; await show();
} catch (e) { $("status").replaceChildren(h("span", { class: "err" }, `The comparisons could not be loaded: ${e.message}. Reload to try again.`)); }
