// c2viz/js/vocab.js: every word of the engine the renderer knows, in one place: which tool a technique is worked with, which fittings show a fire, what water names a river, which covers stop a river, crop and stage colours by the engine's crop families and stages, what height each road terrain stands at, which events are not marked. When the engine adds or renames one of these, this is the file to change.
(function (X) {
  "use strict";
  const TECH_TOOL = { fell: "fell", reap: "reap", forage: "forage", hay: "reap", hunt: "hunt", mine: "mine", quarry: "mine", milk: "milk",
    ditch: "dig", bury: "dig", fence: "make", wall: "make", herd: "herd", sow: "sow", dibble: "sow", plough: "dig", hoe: "dig", weed: "dig",
    dung: "carry", smelt: "make", charcoal: "make", coin: "make",
    angle: "fish", "fish by hand": "forage", "salt pan": "dig", "salt fish": "make", "fishing rod": "make",                    // the water pack (D4-103)
    "hunt the wild": "hunt", "stalk deer": "hunt", "boar hunt": "hunt", "snare hares": "dig", fowling: "forage",          // the wild pack (D2-192, D2-199)
    "watch the field (fire)": "herd", "watch the field (clapper)": "herd", "watch the field (horn)": "herd", "watch the field (dog)": "herd",
    stalk: "hunt", drive: "hunt", snare: "dig", net: "forage", "trap in water": "fish", "den work": "dig", "gather young": "forage",   // D2-204
    "pest work": "dig", "break a dam": "dig", "guard the field": "herd", shut: "carry",
    "dress millstones": "make", "reline oven": "make", "clear the leat": "dig", "dry fodder": "carry",
    "gather wild food": "forage", "cut withies": "reap", "twist cord": "make", "wicker trap": "make", "gill net": "fish", "set line": "fish",   // the wave's making and water (W-97 to W-107)
    weir: "make", "smoke fish": "carry", "tend the smoke": "make", "boil salt": "make", repair: "make" };                     // mending (D4-103), drying (D4-106)
  const toolFor = (a) => !a ? null : TECH_TOOL[a.tech] || (a.verb === "make" || a.verb === "build" ? "make" : a.verb === "gather" ? "forage" : a.verb === "work" ? "dig" : a.verb === "give" || a.verb === "take" || a.verb === "move" ? "carry" : a.verb === "tend" ? "make" : a.verb === "set" ? "fish" : null);
  const RIVER = /river|brook|stream|leat|beck|burn|creek|race/i;
  const LOTS = { built: 6 }, STOPS = new Set(["built", "field", "rock"]);
  const FIRES = ["hearth", "oven", "anvil", "fire ring", "smoke racks", "brine pan"];
  const CROP_PAL = {
    grain: { new: ["#9a7a50", "#86b44a"], green: ["#a8d050", "#8cb83e"], high: ["#c0d050", "#a8b838"], ripe: ["#e8c840", "#d4ac30"] },
    "winter grain": { new: ["#9a7a50", "#7aa848"], green: ["#98c858", "#80b048"], high: ["#b8c460", "#a0ac48"], ripe: ["#d8b850", "#c4a03c"] },
    legumes: { new: ["#9a7a50", "#6aa040"], green: ["#5f9a3a", "#4e8a30"], high: ["#5f9a3a", "#4e8a30"], ripe: ["#8a8a3a", "#7a6e30"] },
  };
  const STAGE_PAL = { rotting: ["#a88a30", "#8a7028"], blighted: ["#a89c84", "#8f846e"], killed: ["#9aa0a0", "#868c8c"] };
  const TERRAIN_LAND = { plain: [0.3, 0, 0.1], farmland: [0.3, 0.1, 0.1], woodland: [0.38, 1, 0.2], marsh: [0.1, 0.25, 1], "river valley": [0.15, 0.2, 0.5],
    hills: [0.62, 0.2, 0.1], mountain: [0.88, 0.05, 0] };
  // the landscape generator's terrains (landgen.physical.TERRAIN_NAMES): how the wild land looks (0 open, 1 hill, 2 mountain or bare rock,
  // 3 wet, 4 heath); a terrain not listed is open land
  const TERRAIN_KIND = { "sandy heath": 4, moor: 4, hills: 1, "upland pasture": 1, rock: 2, fen: 3, saltmarsh: 3 };
  // the generator's ecosystems (landgen/ecology.py ECOSYSTEMS, D2-191): how the wild land looks (as TERRAIN_KIND) and which trees
  // stand in a wood; an ecosystem not listed is open land with its terrain's colour
  const ECO_KIND = { "lowland heath": 4, moor: 4, "blanket bog": 3, fen: 3, reedbed: 3, saltmarsh: 3, "bare rock": 2, "hill pasture": 1 };
  const ECO_TREE = { "oak-ash wood": ["oak", "oak", "birch"], "beech wood": ["oak"], "alder carr": ["willow"], "birch and pine wood": ["pine", "birch"],
    "upland oak wood": ["oak", "birch"] };
  const TREES = ["", "oak", "pine", "birch", "willow"];
  const QUIET_EVENTS = ["speech", "work", "store", "make", "build", "give", "take", "trade"];   // events not marked on the map
  Object.assign(X, { TECH_TOOL, toolFor, RIVER, LOTS, STOPS, FIRES, CROP_PAL, STAGE_PAL, TERRAIN_LAND, TERRAIN_KIND, ECO_KIND, ECO_TREE, TREES, QUIET_EVENTS });
})(C2X);
