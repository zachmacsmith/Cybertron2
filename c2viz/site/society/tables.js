// One run in full, read from its tables on the Hub (runs/<run>/site/, made by c2viz/site/run_tables). A table is sorted by day, and index.json says
// which bytes hold which days, so the page asks for the part it shows and no more. Every table's footer comes in one file (feet.bin).
//   get("core")       the run as the page opens        get("words/3")   what was said and thought, days 31 to 40     piece("adam", 4)  a person's
//   get("more/held")  one part of more.json            get("day/12")    the map's day 13                            mind, days 31 to 40 (0: the whole run's)
import { ask } from "./data.js";

const P = JSON.parse, put = (o, k, v) => { if (v != null) o[k] = v; };
let lib; const pq = () => lib ||= import("./vendor/parquet.js");

export function tables(run) {
  const at = `runs/${run}/site/`, kept = {};
  const once = (k, f) => kept[k] ||= f().catch((e) => { delete kept[k]; throw e; });
  const file = (k) => once(k, () => ask(`${at}${k}.json`).then((r) => r.json()));
  const index = () => file("index"), feet = () => once("feet", () => ask(at + "feet.bin").then((r) => r.arrayBuffer()));
  const shape = (t) => once("shape/" + t, async () => { const [I, F, L] = await Promise.all([index(), feet(), pq()]), e = I.tables[t]; return L.parquetMetadata(F.slice(e.at0, e.at0 + e.foot)); });
  const bytes = (t, a, b) => ask(`${at}${t}.parquet`, { headers: { Range: `bytes=${a}-${b - 1}` } }).then(async (r) => { const B = await r.arrayBuffer(); return r.status === 206 ? B : B.slice(a, b); });

  // the rows of one group: ten days, a day, or a person
  async function rows(t, g) {
    const [I, L, metadata] = await Promise.all([index(), pq(), shape(t)]), T = I.tables[t], e = T.at.find((q) => q[0] === g); if (!e) return [];
    return L.parquetReadObjects({ metadata, rowStart: e[1], rowEnd: e[2], file: { byteLength: T.size, slice: (a, b = T.size) => bytes(t, a, b) },
      compressors: { ZSTD: (b, n) => L.decompress(b, new Uint8Array(n)) } });
  }

  const made = {
    async words(k) {
      const [R, M] = await Promise.all([rows("replies", k), rows("messages", k)]), r = {};
      for (const q of R) {
        const o = (r[q.name] ||= {})[q.day] = {};
        put(o, "w", q.why); if (q.acts) o.a = P(q.acts); if (q.thought) o.th = 1; if (q.talk) o.tk = P(q.talk); put(o, "ev", q.evening); if (q.did) o.did = P(q.did); put(o, "he", q.heard); put(o, "mem", q.memory);
      }
      return { at: M[0]?.n ?? 0, m: M.map((q) => [q.day, q.time, q.from, q.to, q.text, q.kind, q.where]), r };
    },
    async thinking(k) { const o = {}; for (const q of await rows("thinking", k)) (o[q.name] ||= {})[q.day] = q.text; return o; },
    async sense(k, n) {
      const t = [], ix = new Map(), d = Array.from({ length: n }, () => ({})), no = (x) => { if (!ix.has(x)) ix.set(x, t.push(x) - 1); return ix.get(x); };
      for (const q of await rows("senses", k)) (d[q.day - k * n][q.name] ||= []).push(q.of == null ? [q.kind, q.words.map(no)] : [q.kind, q.words.map(no), q.of]);
      return { t, d };
    },
    async hold(k, n) {
      const d = Array.from({ length: n }, () => ({ p: {}, b: [], a: [], l: [], s: [], x: [] }));
      for (const q of await rows("holdings", k)) { const v = P(q.what), x = d[q.day - k * n]; if (q.kind === "p") x.p[q.name] = v; else x[q.kind].push([q.name, ...v]); }
      return d;
    },
    async day(k) { const [q] = await rows("map", k); if (!q) throw Object.assign(new Error(`no day ${k}`), { status: 404 }); return P(q.what); },
  };
  return {
    async get(k) {
      const [a, b] = k.split("/"); if (a === "more") return (await file("more"))[b];
      return b == null ? file(a) : made[a](+b, (await index()).ten);
    },
    async piece(n, q) { const x = (await once("mind/" + n, () => rows("minds", n))).find((z) => z.part === q); return x ? P(x.what) : {}; },
  };
}
