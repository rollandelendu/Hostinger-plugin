const {chromium}=require('playwright'),fs=require('fs');const d='/home/user/Hostinger-plugin/plans/million-plan-2027/dashboard/',o='/tmp/claude-0/s/802303641005/scratchpad/';
(async()=>{const b=await chromium.launch();const plan=JSON.parse(fs.readFileSync(d+'plan.json')),tasks=JSON.parse(fs.readFileSync(d+'tasks.json'));
const mock=({plan,tasks,sales})=>{const st={'plan/main':plan};tasks.forEach((t,i)=>st['tasks/t'+String(i+1).padStart(2,'0')]=t);sales.forEach((t,i)=>st['sales/x'+i]=t);window.__st=st;const L=[];const fire=()=>L.forEach(f=>f());const sn=(p)=>({id:p.split('/').pop(),exists:p in st,data:()=>st[p],metadata:{fromCache:false}});
const db={doc:p=>({onSnapshot(f){const g=()=>f(sn(p));L.push(g);setTimeout(g)},set:async v=>{st[p]=v;fire()},update:async v=>{st[p]={...st[p],...v};fire()},delete:async()=>{delete st[p];fire()}}),collection:c=>({onSnapshot(f){const g=()=>f({docs:Object.keys(st).filter(k=>k.startsWith(c+'/')).map(sn),metadata:{}});L.push(g);setTimeout(g)}})};window.claude={use:async()=>db}};
const errs=[];
const c=await b.newContext({viewport:{width:1180,height:820}}),p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));
await p.addInitScript(mock,{plan,tasks,sales:[{item:'load',qty:1,amount:12900,date:'2027-03-05',note:'',at:1}]});await p.goto('file://'+d+'index.html');let n=0;const sh=async w=>{await p.waitForTimeout(w);await p.screenshot({path:o+'f'+(++n)+'.png'})};
await sh(350);await sh(2600);await p.mouse.move(1010,300,{steps:8});await sh(900);
await p.mouse.wheel(0,700);await sh(450);await sh(1700);await p.mouse.move(640,420,{steps:5});await sh(700);
await p.mouse.wheel(0,900);await p.waitForTimeout(2200);const q=await p.locator('.sr').nth(2).boundingBox();await p.mouse.move(q.x+200,q.y+30,{steps:4});await sh(700);
await p.click('#log');await p.waitForTimeout(700);await p.click('#fs');await sh(600);await p.waitForTimeout(3200);
const hid=await p.evaluate(async()=>{let h=0;for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,300))}await new Promise(r=>setTimeout(r,2600));return document.querySelectorAll('.rv').length});
const fps=await p.evaluate(()=>new Promise(r=>{let k=0,a=performance.now();scrollTo(0,0);const g=()=>{scrollTo(0,(++k)*8);performance.now()-a<1500?requestAnimationFrame(g):r(Math.round(k/1.5))};g()}));
for(const v of ['streams','to-do','what-if','sales']){await p.evaluate(v=>location.hash=v,v);await p.waitForTimeout(900)}await p.evaluate(()=>location.hash='streams');await p.waitForTimeout(500);await p.click('[data-s=ai]');await sh(1700);
console.log('left hidden',hid,'fps',fps,'made',await p.textContent('#made'),'errors',errs);await b.close()})()