// the same views with the run's pieces stored four ways. node cmp.js COND m5|w10
const {chromium}=require('playwright');const C={home:[25,40,1],phone:[8,100,4]}[process.argv[2]],w=process.argv[3],m5=w==='m5';
const r=m5?'run-m5-opus56':'run-wealdmarch-10-ash-heads-opus55-reed-heads-opus56',who=m5?'day-40/person/adam':'day-12/person/simon';const d0=m5?40:12;
const bd="!!document.querySelector('#xf .bd')",txt="!/Reading/.test(document.querySelector('main').innerText)";
const J=[['transcript',`${r}/transcript/day-${d0}`,`${bd}&&${txt}`],['profile',`${r}/profile/${who}`,`!!document.querySelector('#xpro')&&${txt}`],['search',`${r}/transcript/day-20/search/copper`,`${bd}&&${txt}`]];
(async()=>{const b=await chromium.launch(),R={};const end=Date.now()+95000;
for(let k=0;k<3&&Date.now()<end;k++)for(const [n,h,done] of J)for(const s of ['','t','f','p']){if(Date.now()>end)break;const c=await b.newContext({viewport:{width:1440,height:900},ignoreHTTPSErrors:true}),p=await c.newPage(),q=await c.newCDPSession(p);let N=0,B=0;await q.send('Network.enable');q.on('Network.requestWillBeSent',e=>/runs\/.*(viewer|byday|pack)/.test(e.request.url)&&!/core\.json/.test(e.request.url)&&!/hubr/.test(e.request.url)&&N++);q.on('Network.loadingFinished',e=>B+=e.encodedDataLength);const err=[];p.on('pageerror',e=>err.push(e.message));await p.route(/fonts\.g/,x=>x.abort());
await q.send('Network.emulateNetworkConditions',{offline:false,downloadThroughput:C[0]*125e3,uploadThroughput:C[0]*4e4,latency:C[1]});await q.send('Emulation.setCPUThrottlingRate',{rate:C[2]});
const t=Date.now();await p.goto(`https://localhost:8922/?hub=/hub${s?'&store='+s:''}#${h}`,{waitUntil:'commit'});let ok=await p.waitForFunction(done,null,{timeout:30000,polling:30}).then(()=>1,()=>0);const o=R[n+' '+(s||'small files')]||=[];o.push([ok?Date.now()-t:NaN,N,B/1e3]);if(err.length)console.log(n,s,err[0]);
await c.close();}
const med=a=>a.sort((x,y)=>x-y)[a.length>>1];for(const k in R){const a=R[k];console.log(process.argv[2],w,k.padEnd(24),(med(a.map(x=>x[0]))/1e3).toFixed(2)+'s',`[${a.map(x=>(x[0]/1e3).toFixed(1))}]`,med(a.map(x=>x[1]))+' req',Math.round(med(a.map(x=>x[2])))+' KB');}await b.close();})();
