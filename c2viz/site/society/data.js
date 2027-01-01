// What the site reads, all of it from the Hub (docs/cybertron2/spec: how runs are published). Nothing here is particular to a run.
//   charts/catalog.json        a line a run                              read once, by every page
//   charts/experiments.json    experiments, setups, sets, ceilings       read once, by every page
//   charts/<run>.json          one run in numbers a day                  read by the pages that draw it
//   charts/all.json            all of those in one file                  read in their place by a page that draws many
//   runs/<run>/site/...        one run in full, in tables by day         read by the run's own page, a part when it is needed (tables.js)
// `?hub=<address>` reads another copy laid out the same way (a local build, for looking at one before it goes up).
export { tables as run } from "./tables.js";
const Q = new URLSearchParams(location.search).get("hub");
export const REPO = "https://huggingface.co/datasets/zachmacsmith/cybertron2-runs";
export const HUB = (Q || `${REPO}/resolve/main`).replace(/\/$/, "") + "/";
const enc = (p) => p.split("/").map(encodeURIComponent).join("/");
const sleep = (ms) => new Promise((f) => setTimeout(f, ms));

// The Hub turns a visitor away for a while when too many files are asked for (429), and says how long; that and a dropped line are tried again
export async function ask(path, init) {
  for (let left = 3; ; left--) {
    let r; try { r = await fetch(HUB + enc(path), init); } catch (e) { if (!left) throw e; }
    if (r?.ok) return r;
    if (r && (r.status === 404 || !left)) throw Object.assign(new Error(`${r.status} ${path}`), { status: r.status });
    if (r && r.status !== 429 && r.status < 500) throw Object.assign(new Error(`${r.status} ${path}`), { status: r.status });
    const wait = +(/t=(\d+)/.exec(r?.headers.get("ratelimit") || "")?.[1] || 0);
    await sleep(Math.min(20, r?.status === 429 ? wait || 5 : 1) * 1000 * (4 - left) / 2);
  }
}
export const json = (path) => ask(path).then((r) => r.json());

// the published tables call three worlds by the names they were built under; the site calls them World 1, 2 and 3
const NAMES = [["Wealdmarch, Ashfolk", "World 2a"], ["Wealdmarch, Reedfolk", "World 2b"], ["Wealdmarch", "World 2"], ["The Scattering", "World 1"], ["Fallowmere", "World 3"]];
const named = (t) => NAMES.reduce((s, [a, b]) => s.replaceAll(a, b), t);
let ALL = null;                                                                           // the one file of every run's chart numbers, once asked for

export async function tables() {
  const [T, C] = await Promise.all([ask("charts/experiments.json").then((r) => r.text()).then((t) => JSON.parse(named(t))), json("charts/catalog.json")]);
  for (const x of T.experiments) for (const q of x.runs) if (/^wealdmarch_/.test(q.run)) q.arm = (q.arm || "").replaceAll("Ashfolk", "2a").replaceAll("Reedfolk", "2b");   // the two peoples of World 2
  const used = {}; for (const x of T.experiments) for (const r of x.runs) (used[r.run] ||= []).push(x.id);
  const world = (r) => Object.keys(T.worlds).find((w) => T.worlds[w].some((p) => (r.world || "").startsWith(p))) || named(r.place || "");
  const cast = (r) => world(r) === "World 2" ? (r.cast || "").replaceAll("Ashfolk", "2a").replaceAll("Reedfolk", "2b") : r.cast;
  const RUNS = C.runs.map((r) => ({ run: r.name, version: (r.engine || {}).version || null, world: world(r), cast: cast(r), days: r.days, first: r.people_first, last: r.alive_last, births: r.births, deaths: r.deaths, hunger: r.hunger_deaths, pdays: r.person_days,
    missed: r.missed_per_10, cost: r.cost_usd, used: used[r.name] || [], seed: r.seed, at: r.started, peoples: r.peoples || [], swap: r.swaps?.[0], version: r.engine?.version }));
  return { T, RUNS };
}

// the chart numbers of these runs, put into `into`; a run with no chart file is left out. Many at once are read from the one file, where there is one
export async function charts(list, into) {
  const want = list.filter((n) => !(n in into)); if (!want.length) return;
  if (want.length > 3) { ALL ||= json("charts/all.json").catch(() => null); const A = await ALL; if (A) for (const n of want) if (A[n]) into[n] = A[n]; }
  await Promise.all(want.filter((n) => !(n in into)).map((n) => json(`charts/${n}.json`).then((c) => { into[n] = c; }, (e) => { if (e.status !== 404) throw e; into[n] = undefined; })));
}
