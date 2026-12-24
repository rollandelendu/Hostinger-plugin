const {chromium}=require('playwright');
(async()=>{const [,,page_,out,...ts]=process.argv;const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+page_);await p.waitForTimeout(500);
for(const t of ts){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`${out}/s${t}.png`,clip:{x:0,y:0,width:1080,height:1060}});}
if(errs.length)console.log('ERR',errs);await br.close();})();
