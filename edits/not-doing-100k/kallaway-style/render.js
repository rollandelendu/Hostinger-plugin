const {chromium}=require('playwright');
(async()=>{const [,,page_,out,list]=process.argv;const fr=require('fs').readFileSync(list,'utf8').trim().split(/\s+/).map(Number);
const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+page_);await p.waitForTimeout(500);
for(const f of fr){await p.evaluate(t=>seek(t),f/30);await p.screenshot({path:`${out}/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await br.close();})();
