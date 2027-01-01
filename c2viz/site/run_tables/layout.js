// The ground of a run's places as the map lays it out, worked out once: node layout.js RENDERER.js < {"head": ..., "day": ...} > {place: [parcel, pixels, parcel, pixels, ...]}
// The same function as the page's own (c2viz/js/geom.js), which takes these when the head has them ("layout") and then draws the same picture sooner.
const fs = require("fs"), vm = require("vm");
vm.runInThisContext(fs.readFileSync(process.argv[2], "utf8"));
const { head, day } = JSON.parse(fs.readFileSync(0, "utf8")), V = { ...head, days: [day] }, out = {};
for (const n of Object.keys(V.static.layout.nodes)) {
  const R = C2X.parcelPlan(V, n).REG, o = out[n] = [];
  for (let i = 0, j; i < R.length; i = j) { for (j = i; j < R.length && R[j] === R[i]; j++); o.push(R[i], j - i); }
}
process.stdout.write(JSON.stringify(out));
