// The compare page's data and arithmetic, with no page in it (compare.html draws it; c2viz/tests/compare_test.mjs tests it).
// It reads three kinds of file from the Hub: charts/experiments.json (setups, sets, ceilings: cybertron2/engine/experiments.py),
// charts/catalog.json (a line a run) and charts/<run>.json (a run in numbers a day: cybertron2/engine/tables.py). Day numbers here
// count from 1, as people read them; the files' lists count from 0.

export const sum = (xs) => xs.reduce((a, b) => a + b, 0);
export const cum = (xs) => { let t = 0; return xs.map((x) => t += x || 0); };
const add = (lists, n) => Array.from({ length: n }, (_, i) => sum(lists.map((l) => (l && l[i]) || 0)));

// ---- which runs
// a run's part in a setup, one for each people in it (or one, people null): {run, setup, people, model, against, key}
export function parts(T, setup) {
  const S = T.setups[setup], P = S.peoples || [null];
  return S.runs.flatMap((r) => P.map((people, i) => ({ run: r.run, setup, people, model: r.models[i], key: r.models.join(" / "),
    against: P.length > 1 ? r.models.filter((_, j) => j !== i).join(", ") : null })));
}
// the runs of a setup that are shown: those the set counts, or (repeats) every run with the same models on both sides as one of those;
// all of them where the set names none
export function chosen(T, set, setup, repeats) {
  const all = parts(T, setup), pin = ((T.sets[set] || {}).counts || {})[setup];
  if (!pin) return all;
  const keys = new Set(all.filter((p) => pin.includes(p.run)).map((p) => p.key));
  return all.filter((p) => pin.includes(p.run) || (repeats && keys.has(p.key)));
}
export const ceilingOf = (T, setup, people) => { const c = T.setups[setup].ceiling, n = people ? (c || {})[people] : c; return n ? T.ceilings[n] : null; };

// ---- a run's days
export const groups = (C, people) => C.groups.filter((g) => people == null || g.people === people);
export const daily = (C, people, key) => add(groups(C, people).map((g) => g[key]), C.days);
export const over = (C, people) => { const a = daily(C, people, "alive"); return a[a.length - 1] === 0; };        // everyone has died
function food(C, people) {
  if (people == null) return C.food;
  const H = Object.values(C.households);
  return H.some((h) => h.people) ? add(H.filter((h) => h.people === people).map((h) => h.food), C.days) : null;     // (a file from before it said)
}
const flows = (C, sign) => add(Object.entries(C.food_flow).filter(([k]) => k[0] === sign && !INSIDE.has(k)).map(([, v]) => v), C.days);
const INSIDE = new Set(["+made", "-used"]);                                  // grain into bread: neither gained nor lost

// what a line can show. `pick`: its short name among the charts always in view (the others are under "More charts"). scope "people" is drawn for each people, "run" once for the whole world (the files do not split it)
export const MEASURES = {
  alive: { name: "People alive", pick: "People alive", scope: "people", of: (C, p) => daily(C, p, "alive") },
  share: { name: "Share of the most possible person-days", scope: "people", unit: "%", ceiling: true,
    of: (C, p, c) => c && cum(daily(C, p, "alive")).map((v, i) => i < c.person_days.length ? 100 * v / c.person_days[i] : null) },
  pdays: { name: "Person-days lived so far", pick: "Person-days lived", scope: "people", of: (C, p) => cum(daily(C, p, "alive")) },
  missed: { name: "Missed meals per 10 person-days, so far", pick: "Missed meals", scope: "people", of: (C, p) => { const a = cum(daily(C, p, "alive")); return cum(daily(C, p, "missed")).map((m, i) => a[i] ? 10 * m / a[i] : null); } },
  births: { name: "Births so far", pick: "Births", scope: "people", of: (C, p) => cum(daily(C, p, "births")) },
  conceived: { name: "Conceptions so far", scope: "people", of: (C, p) => cum(daily(C, p, "conceived")) },
  deaths: { name: "Deaths so far", pick: "Deaths", scope: "people", of: (C, p) => cum(daily(C, p, "deaths")) },
  hunger: { name: "Deaths of hunger so far", scope: "people", of: (C, p) => cum(daily(C, p, "hunger_deaths")) },
  food: { name: "Food in store, in meals", pick: "Food in store", scope: "people", of: food },
  gained: { name: "Food gained so far, in meals", scope: "run", of: (C) => cum(flows(C, "+")) },
  firewood: { name: "Firewood in store", scope: "run", of: (C) => C.firewood },
  cost: { name: "Cost so far, in dollars", pick: "Cost", scope: "run", unit: "$", of: (C) => C.cost_usd },
};

// ---- scores to a day
// person-days to the end of day D. A run counts if it reached D or everyone in it had died: one stopped early with people alive cannot
// say how it would have gone, and is left out (null)
export function personDays(C, people, D) {
  if (C.days < D && !over(C, people)) return null;
  return sum(daily(C, people, "alive").slice(0, D));
}
export function missedRate(C, people, D) { const pd = personDays(C, people, D); return pd ? 10 * sum(daily(C, people, "missed").slice(0, D)) / pd : null; }
const mean = (xs) => sum(xs) / xs.length, geo = (xs) => Math.exp(mean(xs.map(Math.log)));

// one row a model: its value in each world shown, and pooled over them. `kind`:
//   share   person-days as a share of the ceiling (%)      ratio   person-days against Haiku 5.5 in the same place (times)
//   missed  missed meals per 10 person-days
// Repeats are averaged first; then the peoples of a world (geometric mean; missed meals the plain mean); then the worlds the same way.
// Pooled only for a model with a value in every world shown: else a model could do well by sitting out the hard world.
export function table(T, shown, models, D, kind, charts) {
  const worlds = shown.map((x) => x.setup), avg = kind === "missed" ? mean : geo;
  const cell = (ps, people, setup) => {
    const c = kind === "share" ? ceilingOf(T, setup, people) : null;
    if (kind === "share" && (!c || !c.person_days[D - 1])) return null;
    const runs = ps.filter((p) => p.people === people && charts[p.run]).map((p) => ({ ...p, v: kind === "missed" ? missedRate(charts[p.run], people, D) : personDays(charts[p.run], people, D) }));
    const ok = runs.filter((r) => r.v != null).map((r) => ({ ...r, v: c ? 100 * r.v / c.person_days[D - 1] : r.v }));
    return ok.length ? { v: mean(ok.map((r) => r.v)), runs: ok, short: runs.filter((r) => r.v == null) } : { v: null, runs: [], short: runs };
  };
  const BASE = "Haiku 5.5", base = {};
  const row = (model) => {
    const at = {}, why = [];
    for (const { setup, parts: ps } of shown) {
      const mine = ps.filter((p) => p.model === model), P = T.setups[setup].peoples || [null], name = title(T, setup);
      if (!mine.length) { at[setup] = null; why.push(`no run in ${name}`); continue; }
      const cs = P.map((p) => cell(mine, p, setup));
      if (cs.some((c) => !c || c.v == null)) {
        at[setup] = null;
        const s = cs.flatMap((c) => c ? c.short : []);
        why.push(cs.some((c) => !c) ? `no ceiling worked out for ${name}${ceilingOf(T, setup, P[0]) ? ` past day ${ceilingOf(T, setup, P[0]).person_days.length}` : ""}` : s.length ? `at day ${Math.max(...s.map((r) => charts[r.run].days))} in ${name}` : `not run by both peoples in ${name}`);
        continue;
      }
      let vs = cs.map((c) => c.v);
      if (kind === "ratio") { if (model === BASE) base[setup] = vs; if (!base[setup]) { at[setup] = null; why.push(`no Haiku 5.5 to compare with in ${name}`); continue; } vs = vs.map((v, i) => v / base[setup][i]); }
      at[setup] = { v: avg(vs), n: sum(cs.map((c) => c.runs.length)) / cs.length, runs: cs.flatMap((c) => c.runs), short: cs.flatMap((c) => c.short) };
    }
    const vs = worlds.map((w) => at[w]);
    return { model, at, pooled: vs.length && vs.every(Boolean) ? avg(vs.map((x) => x.v)) : null, why };
  };
  if (kind === "ratio") row(BASE);                                           // its own values first: the rest are read against them
  return models.map(row);
}
export const title = (T, setup) => { const S = T.setups[setup]; return S.world + (S.plays === "heads" ? ", heads only" : ""); };

// ---- what adds up: [{key, v}] to day D, largest first
export const SPLITS = {
  gained: { name: "Where food came from", pick: "Where food came from", unit: "meals", scope: "run", of: (C, _, D) => split(C.food_flow, "+", D) },
  lost: { name: "Where food went", pick: "Where food went", unit: "meals", scope: "run", of: (C, _, D) => split(C.food_flow, "-", D) },
  acts: { name: "What people did", pick: "What people did", unit: "acts", scope: "people", of: (C, p, D) => acts(groups(C, p), D) },
  heads: { name: "What household heads did", unit: "acts", scope: "people", of: (C, p, D) => acts(groups(C, p).filter((g) => g.seat === "head"), D) },
  others: { name: "What everyone else did", unit: "acts", scope: "people", of: (C, p, D) => acts(groups(C, p).filter((g) => g.seat !== "head"), D) },
};
const split = (F, sign, D) => Object.entries(F).filter(([k]) => k[0] === sign && !INSIDE.has(k)).map(([k, v]) => ({ key: k.slice(1), v: sum(v.slice(0, D)) }));
const acts = (gs, D) => { const o = {}; for (const g of gs) for (const k in g) if (k.startsWith("act:")) o[k.slice(4)] = (o[k.slice(4)] || 0) + sum(g[k].slice(0, D)); return Object.entries(o).map(([key, v]) => ({ key, v })); };
