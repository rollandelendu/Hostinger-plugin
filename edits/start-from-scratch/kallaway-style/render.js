const {chromium}=require('playwright');
(async()=>{const [,,page_,out,a,b]=process.argv;const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+page_);await p.waitForTimeout(400);
for(let f=+a;f<+b;f++){await p.evaluate(t=>seek(t),f/30);await p.screenshot({path:`${out}/f${String(f).padStart(5,'0')}.png`,omitBackground:true});}
await br.close();})();
