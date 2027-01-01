// can a page read part of a table on the real Hub, and how long does each kind of read take
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({proxy:{server:process.env.HTTPS_PROXY,bypass:'localhost'}}),p=await b.newPage();await p.goto('http://localhost:8921/favicon.svg');
const pf=[];p.on('request',q=>{if(q.method()==='OPTIONS')pf.push(q.url().slice(0,80));});
await p.goto('http://localhost:8921/data/wiki/index.json');
await p.route(/^https:\/\/huggingface\.co\//,x=>x.continue({headers:{...x.request().headers(),authorization:'Bearer '+process.env.HF_TOKEN}}));
console.log(JSON.stringify(await p.evaluate(async()=>{const B='https://huggingface.co/datasets/zachmacsmith/cybertron2-runs/resolve/main/',o=[];
const one=async(n,u,r)=>{const a=performance.now();try{const q=await fetch(B+u,r?{headers:{Range:r},cache:'no-store'}:{cache:'no-store'});const l=(await q.arrayBuffer()).byteLength;o.push([n,q.status,l,Math.round(performance.now()-a),new URL(q.url).host,q.headers.get('content-range')]);}catch(e){o.push([n,String(e)]);}};
for(let i=0;i<4;i++){await one('table part','runs/m5_opus56/tables/diaries.parquet',`bytes=${i*400000}-${i*400000+199999}`);await one('small table part','runs/m5_opus56/tables/acts.parquet',`bytes=${i*1000}-${i*1000+999}`);await one('json file',`runs/m5_opus56/viewer/day/${20+i}.json`);await one('json part',`runs/m5_opus56/viewer/day/${30+i}.json`,'bytes=0-9999');}
await one('end of a table','runs/m5_opus56/tables/diaries.parquet','bytes=-5000');
const t=performance.now();await Promise.all([0,1,2,3,4,5].map(i=>fetch(B+'runs/m5_opus56/views/messages.parquet',{headers:{Range:`bytes=${i*200000}-${i*200000+99999}`},cache:'no-store'}).then(r=>r.arrayBuffer())));o.push(['six parts at once',Math.round(performance.now()-t)]);return o;}),null,0).replace(/\],\[/g,'],\n['));console.log('preflights',pf);await b.close();})();
