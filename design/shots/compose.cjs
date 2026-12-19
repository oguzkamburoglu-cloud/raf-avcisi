// node compose.cjs <lang> <dev>  -> out/<lang>/<dev>/<n>-<state>.png
const {chromium}=require("playwright");const fs=require("fs");
const [lang,dev]=[process.argv[2],process.argv[3]];
const OUT={ios:[1320,2868],android:[1080,1920]}[dev];
const ST=["play","belt","cook","market","map","menu"];
const C=JSON.parse(fs.readFileSync("/tmp/shots/caps.json"))[lang];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:OUT[0],height:OUT[1]}});
 const d=`/tmp/shots/out/${lang}/${dev}`;fs.mkdirSync(d,{recursive:true});
 for(let k=0;k<ST.length;k++){const [t,s]=C[k];
  await p.goto(`http://127.0.0.1:8811/frame.html?img=${encodeURIComponent(`/raw/${lang}/${dev}/${ST[k]}.png`)}&t=${encodeURIComponent(t)}&s=${encodeURIComponent(s)}&w=${OUT[0]}&h=${OUT[1]}`);
  await p.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>{const im=document.querySelector("img");im.complete?r():im.onload=r})});await p.waitForTimeout(400);
  await p.screenshot({path:`${d}/${k+1}-${ST[k]}.png`});}
 await b.close();console.log(lang,dev,"composed")})();
