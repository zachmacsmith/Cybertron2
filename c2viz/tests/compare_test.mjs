// The compare page's arithmetic (c2viz/site/web/compare.js) on worlds small enough to work out by hand: node c2viz/tests/compare_test.mjs
import assert from "node:assert/strict";
import * as K from "../site/web/compare.js";

const run = (alive, more = {}) => ({ days: alive.length, groups: [{ people: null, seat: "head", alive, ...more }], food: [], food_flow: {}, households: {} });
const T = { ceilings: { V: { person_days: [10, 20, 30, 40] }, A: { person_days: [10, 20, 30, 40] }, B: { person_days: [5, 10, 15, 20] } },
  setups: { v: { world: "V", plays: "everyone", ceiling: "V", runs: [{ run: "o1", models: ["O"] }, { run: "o2", models: ["O"] }, { run: "h1", models: ["Haiku 5.5"] }, { run: "s1", models: ["S"] }] },
    w: { world: "W", plays: "heads", peoples: ["A", "B"], ceiling: { A: "A", B: "B" }, runs: [{ run: "oh", models: ["O", "Haiku 5.5"] }, { run: "ho", models: ["Haiku 5.5", "O"] }, { run: "oh2", models: ["O", "Haiku 5.5"] }, { run: "os", models: ["O", "S"] }] } },
  sets: { s: { setups: ["v", "w"], counts: { v: ["o1", "h1", "s1"], w: ["oh", "ho"] } } } };
const two = (a, b) => ({ days: 4, groups: [{ people: "A", seat: "head", alive: a }, { people: "B", seat: "head", alive: b }], food: [], food_flow: {}, households: { x: { people: "A", alive: a, food: [1, 2, 3, 4] } } });
const C = { o1: run([5, 5, 5, 5], { missed: [0, 1, 0, 1] }), o2: run([9, 9, 9, 9]), h1: run([4, 1, 0]), s1: run([5, 5]), oh: two([4, 4, 4, 4], [1, 1, 1, 1]), ho: two([1, 1, 1, 1], [2, 2, 2, 2]), oh2: two([9, 9, 9, 9], [9, 9, 9, 9]) };
const shown = (rep) => ["v", "w"].map((setup) => ({ setup, parts: K.chosen(T, "s", setup, rep) }));

// which runs: the ones that count; with repeats, also those of the same pairing and no other
assert.deepEqual([...new Set(shown(false)[1].parts.map((p) => p.run))], ["oh", "ho"]);
assert.deepEqual([...new Set(shown(true)[1].parts.map((p) => p.run))], ["oh", "ho", "oh2"]);
assert.equal(K.chosen(T, "s", "w", false)[0].against, "Haiku 5.5");

// a run that died out counts to any day; one that stopped with people alive does not
assert.equal(K.personDays(C.h1, null, 4), 5);
assert.equal(K.personDays(C.s1, null, 4), null);
assert.equal(K.personDays(C.s1, null, 2), 10);

const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} is not ${b}`);
const [O, S, H] = K.table(T, shown(false), ["O", "S", "Haiku 5.5"], 4, "share", C);
near(O.at.v.v, 50); near(O.at.w.v, 40); near(O.pooled, Math.sqrt(50 * 40));                          // A 16 of 40, B 8 of 20: 40% each
near(H.at.v.v, 12.5); near(H.at.w.v, Math.sqrt(10 * 20));
assert.equal(S.pooled, null); assert.deepEqual(S.why, ["at day 2 in V", "no run in W, heads only"]);
near(K.table(T, shown(true), ["O"], 4, "share", C)[0].at.v.v, 70);                                   // repeats averaged first: 50 and 90
near(K.table(T, shown(false), ["O"], 4, "ratio", C)[0].at.v.v, 4);                                   // 20 against 5, though Haiku is not ticked
near(K.table(T, shown(false).slice(0, 1), ["O"], 4, "missed", C)[0].pooled, 1);                      // 2 missed in 20 person-days
assert.equal(K.table(T, shown(false), ["O"], 5, "share", C)[0].pooled, null);                        // past the ceiling's last day: no score

assert.deepEqual(K.MEASURES.food.of(C.oh, "A"), [1, 2, 3, 4]);
assert.deepEqual(K.SPLITS.gained.of({ food_flow: { "+harvest": [1, 2, 9], "+made": [5, 5, 5], "-eaten": [1, 1, 1] } }, null, 2), [{ key: "harvest", v: 3 }]);
