// the same pieces the page asks for, made from tables arranged by day (mode t) or cut from one packed file (mode p)
import { parquetMetadata, parquetReadObjects } from 'hyparquet'; import { decompress } from 'fzstd';
const ZSTD = (b, n) => decompress(b, new Uint8Array(n)), P = JSON.parse, un = (r) => new Response(r.stream().pipeThrough(new DecompressionStream("gzip"))).json();
export function store(mode, ask, path) {
  const part = (f, a, b) => ask(path(f), { headers: { Range: `bytes=${a}-${b - 1}` } }).then((r) => { if (r.status !== 206) throw new Error("not a part"); return r; });
  if (mode === "p") { const ix = ask(path("../pack.json")).then((r) => r.json()); ix.catch(() => 0);
    const cut = async (k) => { const e = (await ix)[k]; if (!e) throw Object.assign(new Error("404 " + k), { status: 404 }); return un(await (await part("../site.pack", e[0], e[0] + e[1])).blob()); };
    return { get: (k) => cut(k + ".json"), piece: (n, q) => cut(`mind/${n}/${q}`).catch((e) => { if (e.status === 404) return {}; throw e; }) }; }
  const D = "../byday10/", ix = ask(path(D + "index.json")).then((r) => r.json()), feet = mode === "f" ? ask(path(D + "feet.bin")).then((r) => r.arrayBuffer()) : null, M = {}; ix.catch(() => 0);
  const meta = (t) => M[t] ||= ix.then(async (I) => { const e = I[t]; return parquetMetadata(feet ? (await feet).slice(e.at0, e.at0 + e.foot) : await (await part(D + t + ".parquet", e.size - e.foot, e.size)).arrayBuffer()); });
  const read = async (t, g, columns) => { const I = await ix, e = I[t].at.find((q) => q[0] === g); if (!e) return []; const metadata = await meta(t);
    return parquetReadObjects({ file: { byteLength: I[t].size, slice: (a, b) => part(D + t + ".parquet", a, b ?? I[t].size).then((r) => r.arrayBuffer()) }, metadata, rowStart: e[1], rowEnd: e[2], columns, compressors: { ZSTD } }); };
  const put = (o, k, v) => { if (v != null) o[k] = v; };
  const make = { async words(k) { const [R, L] = await Promise.all([read("replies", k), read("messages", k)]), r = {};
      for (const q of R) { const o = (r[q.name] ||= {})[q.day] = {}; put(o, "w", q.why); if (q.acts) o.a = P(q.acts); if (q.thought) o.th = 1; if (q.talk) o.tk = P(q.talk); put(o, "ev", q.evening); if (q.did) o.did = P(q.did); put(o, "he", q.heard); put(o, "mem", q.memory); }
      return { at: L[0]?.n ?? 0, m: L.map((q) => [q.day, q.time, q.from, q.to, q.text, q.kind, q.where]), r }; },
    async thinking(k) { const o = {}; for (const q of await read("thinking", k)) (o[q.name] ||= {})[q.day] = q.text; return o; },
    async sense(k, n) { const t = [], at = new Map(), d = Array.from({ length: n }, () => ({})); for (const q of await read("senses", k)) { const w = q.words.map((x) => { let i = at.get(x); if (i == null) at.set(x, i = t.push(x) - 1); return i; }); (d[q.day - k * 10][q.name] ||= []).push(q.of == null ? [q.kind, w] : [q.kind, w, q.of]); } return { t, d }; },
    async hold(k, n) { const o = Array.from({ length: n }, () => ({ p: {}, b: [], a: [], l: [], s: [], x: [] })); for (const q of await read("holdings", k)) { const v = P(q.what), x = o[q.day - k * 10]; if (q.kind === "p") x.p[q.name] = v; else x[q.kind].push([q.name, ...v]); } return o; },
    async day(k) { return P((await read("map", k))[0].what); } };
  return { get: async (k) => { const m = /^(words|thinking|sense|hold|day)\/(\d+)$/.exec(k); return m ? make[m[1]](+m[2], 10) : ask(path(k + ".json")).then((r) => r.json()); },
    piece: async (n, q) => { const all = M["m/" + n] ||= read("minds", n); const x = (await all).find((z) => z.part === q); return x ? P(x.what) : {}; } };
}
