// node raw.cjs <lang> <dev> [states] -> raw/<lang>/<dev>/<state>.png
const {open,tap,tapXY,playMove,ckMove}=require("./lib.cjs");
const fs=require("fs");
const [lang,dev,only]=[process.argv[2]||"tr",process.argv[3]||"ios",process.argv[4]];
const VP={ios:{width:440,height:956},android:{width:412,height:846}}[dev];
const CSS="#toast,#coach{display:none!important}";
const stars={};for(let i=1;i<40;i++)stars[i]=3;
const base={score:12840,coins:340,music:false,sound:false};
const out=`/tmp/shots/raw/${lang}/${dev}`;fs.mkdirSync(out,{recursive:true});
async function O(store,css=CSS){const r=await open({lang,locale:lang,dpr:3,css,store:{...base,...store}});await r.pg.setViewportSize(VP);await r.pg.reload();await r.pg.waitForTimeout(4500);return r;}
const S={
 async menu(){const {b,pg}=await O({level:14,stars});await pg.screenshot({path:out+"/menu.png"});await b.close();},
 async play(){const {b,pg}=await O({level:6,stars});await tap(pg,'#play');await pg.waitForTimeout(2200);
   for(let i=0;i<+(process.env.PM||0);i++){if(!await playMove(pg,320))break;}
   await pg.evaluate(()=>{const g=__g,S=g.S;const m=g.hintMove()||g.findMove();if(m){g.tapItem?0:0;}});
   // select one item for a lively frame
   const m=await pg.evaluate(()=>{const g=__g,m=g.hintMove()||g.findMove();if(!m)return null;const b=document.getElementById("board");const it=b.children[m.from[0]]?.querySelectorAll(".slot")[m.from[1]];const q=it.getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2]});
   if(m)await tapXY(pg,m[0],m[1]);await pg.waitForTimeout(900);
   await pg.screenshot({path:out+"/play.png"});await b.close();},
 async belt(){const {b,pg}=await O({level:32,stars,score:38420});await tap(pg,'#play');await pg.waitForTimeout(1600);await tapXY(pg,VP.width/2,150);await pg.waitForTimeout(900);
   for(let i=0;i<6;i++){if(!await playMove(pg,320))break;}await pg.waitForTimeout(700);
   await pg.screenshot({path:out+"/belt.png"});await b.close();},
 async cook(){const {b,pg}=await O({level:12});await pg.evaluate(()=>__g.ckStart(4));await pg.waitForTimeout(4300);
   await tap(pg,'#ckGo');const t0=Date.now();let n=0;while(Date.now()-t0<9000&&n<+(process.env.CM||6)){if(!await ckMove(pg,330))break;n++;}await pg.waitForTimeout(500);
   await pg.screenshot({path:out+"/cook.png"});await b.close();},
 async market(){const {b,pg}=await O({level:30,coins:940,stars,mkt:{door:4},starSpent:14},"#coach,#toast{display:none!important}");
   await tap(pg,'#mktBtn');await pg.waitForTimeout(1200);await tap(pg,'#mktBuild');await pg.waitForTimeout(2200);
   await pg.evaluate(()=>{document.querySelector("#mktCard .mapscroll").scrollBy({top:330})});await pg.waitForTimeout(500);
   await tap(pg,'#mktBuild');await pg.waitForTimeout(1300);await tap(pg,'#mktBuild');await pg.waitForTimeout(1800);
   await pg.screenshot({path:out+"/market.png"});await b.close();},
 async map(){const {b,pg}=await O({level:14,stars});await tap(pg,'#mapBtn');await pg.waitForTimeout(1500);await pg.screenshot({path:out+"/map.png"});await b.close();}
};
(async()=>{for(const s of (only||"menu,play,belt,cook,market,map").split(",")){try{await S[s]();console.log(lang,dev,s,"ok")}catch(e){console.log(lang,dev,s,"FAIL",e.message)}}})();
