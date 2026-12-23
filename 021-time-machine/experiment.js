// node experiment.js -> results.json. Random entries on random days, traded by coin flippers and by a trader with real skill.
// Uses the app's own engine. Prices come from Binance's public API.
const E=require("./app/engine.js"),fs=require("fs");const API="https://data-api.binance.vision/api/v3/klines",M=9e5;
const COINS={BTCUSDT:"2017-09-01",ETHUSDT:"2017-09-01",BNBUSDT:"2018-01-01",XRPUSDT:"2018-06-01",ADAUSDT:"2018-06-01",DOGEUSDT:"2019-08-01",SOLUSDT:"2020-09-01"};
const get=async(s,t,n)=>{const r=await fetch(`${API}?symbol=${s}&interval=15m&startTime=${t}&limit=${n}`);if(!r.ok)throw Error(r.status);const b=(await r.json()).map(k=>({t:k[0],o:+k[1],h:+k[2],l:+k[3],c:+k[4]}));return b.length===n&&b.every((x,i)=>!i||x.t-b[i-1].t===M)?b:null;};
const f=E.rng(2026),END=Date.parse("2026-12-01"),fee=.0005,ks=Object.keys(COINS);
(async()=>{
 const days=[];while(days.length<420){const s=ks[Math.floor(f()*ks.length)],a=Date.parse(COINS[s]);days.push([s,Math.floor((a+f()*(END-a))/864e5)*864e5]);}
 const pool=[];let ok=0;for(let k=0;k<days.length;k+=12){const R=await Promise.all(days.slice(k,k+12).map(([s,t])=>get(s,t-20*M,500).catch(()=>null)));
  for(const b of R){if(!b)continue;ok++;for(let q=0;q<20;q++){const i=20+Math.floor(f()*440),d=E.atr(b,i,14)*1.5;if(!(d>0))continue;pool.push([1,-1].map(sd=>E.outcome(b,i,sd,d,2,499,fee)));}}}
 const S=pool.flat(),mean=S.reduce((a,x)=>a+x,0)/S.length,out={days:ok,entries:pool.length,averageR:+mean.toFixed(4),winRate:+(S.filter(x=>x>0).length/S.length*100).toFixed(1)};
 const pick=()=>pool[Math.floor(f()*pool.length)],N=20000;out.coinFlippersInProfit={};for(const n of[5,10,20,50,100,200,500]){let w=0;for(let k=0;k<N;k++){let r=0;for(let j=0;j<n;j++)r+=pick()[f()<.5?0:1];w+=r>0;}out.coinFlippersInProfit[n]=+(w/N*100).toFixed(1);}
 // skill: picks the better side with probability p. Does the trader beat at least 950 of 1,000 coin flippers on the same entries?
 out.skilledBeats950={};for(const p of[.5,.55,.6,.7]){out.skilledBeats950[p]={};for(const n of[10,20,50,100,200,500]){let w=0,avg=0;const K=600;for(let k=0;k<K;k++){const pr=Array.from({length:n},pick);let r=0;for(const q of pr){const hi=Math.max(q[0],q[1]),lo=Math.min(q[0],q[1]);r+=f()<p?hi:lo;}avg+=r/n;const c=E.coinflip(pr,1000,k+1);w+=c.filter(x=>x<r-1e-9).length>=950;}out.skilledBeats950[p][n]=[+(w/K*100).toFixed(1),+(avg/K).toFixed(3)];}}
 fs.writeFileSync("results.json",JSON.stringify(out,null,1));console.log(JSON.stringify(out));
})();
