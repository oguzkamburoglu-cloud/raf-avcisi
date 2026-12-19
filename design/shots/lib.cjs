const { chromium } = require("playwright");
const fs=require("fs");
const URL="http://127.0.0.1:8811/game.html";
const TIPS=["tip_wob","tip_shelf","tip_sale2","tip_rush3","tip_look","tip_jokers2","tip_idle","tip_hop","tip_gold","tip_frz","tip_cut","tip_bplus","tip_box","tip_basket","jkTip","notifAsked","rushSeen","ckSeen"];
async function open(opts={}){
  const b=await chromium.launch({args:["--autoplay-policy=no-user-gesture-required"]});
  const ctx=await b.newContext({viewport:{width:443,height:960},deviceScaleFactor:opts.dpr||1,isMobile:true,hasTouch:true,locale:opts.locale||"tr-TR",userAgent:"Mozilla/5.0 (Linux; Android 15) RafAvcisiScreens"});
  const pg=await ctx.newPage();
  pg.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text())});
  pg.on('pageerror',e=>console.log('PAGEERR',e.message));
  const lang=opts.lang||"tr";
  await pg.goto(URL+"?lang="+lang);
  await pg.evaluate(({st,TIPS})=>{localStorage.clear();const s=(k,v)=>localStorage.setItem("raf_"+k,JSON.stringify(v));
    s("tutDone",true);s("wheel",{day:__g.dayKey()});s("evt",{wk:__g.wkKey(),n:0,got:0,seen:true});
    TIPS.forEach(k=>s(k,true));for(const k in st)s(k,st[k]);},{st:opts.store||{},TIPS});
  if(opts.init) await pg.addInitScript(opts.init);
  if(opts.css) await pg.addInitScript(c=>{document.addEventListener("DOMContentLoaded",()=>{const st=document.createElement("style");st.textContent=c;document.head.appendChild(st)})},opts.css);
  const reload=()=>pg.goto(URL+"?lang="+lang);
  if(!opts.noReload) await reload();
  return {b,ctx,pg,reload};
}
async function tap(pg,sel,opt={}){
  const el=typeof sel==="string"?await pg.$(sel):sel;
  if(!el) throw new Error("no el "+sel);
  const bb=await el.boundingBox();
  const x=bb.x+bb.width*(opt.fx??.5),y=bb.y+bb.height*(opt.fy??.5);
  await tapXY(pg,x,y);
}
async function tapXY(pg,x,y){
  await pg.evaluate(([x,y])=>{const d=document.createElement("div");d.style.cssText=`position:fixed;left:${x-22}px;top:${y-22}px;width:44px;height:44px;border-radius:50%;background:rgba(255,255,255,.55);border:3px solid rgba(255,255,255,.9);box-shadow:0 0 0 2px rgba(0,0,0,.12);pointer-events:none;z-index:2147483647;transform:scale(.6);opacity:1;transition:transform .35s ease-out,opacity .35s ease-out`;document.body.appendChild(d);requestAnimationFrame(()=>requestAnimationFrame(()=>{d.style.transform="scale(1.25)";d.style.opacity="0"}));setTimeout(()=>d.remove(),450)},[x,y]);
  await pg.mouse.click(x,y);
}
module.exports={open,tap,tapXY};
async function startRec(ctx,pg,dir){
  fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
  const cdp=await ctx.newCDPSession(pg);const frames=[];let busy=Promise.resolve();
  cdp.on('Page.screencastFrame',f=>{const i=frames.length;const name=`${dir}/f${String(i).padStart(6,"0")}.jpg`;frames.push({ts:f.metadata.timestamp,name});fs.writeFile(name,Buffer.from(f.data,"base64"),()=>{});cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{})});
  await cdp.send('Page.startScreencast',{format:'jpeg',quality:95,everyNthFrame:1});
  const marks=[];
  return {mark:(n)=>{marks.push({n,ts:Date.now()/1000});},
    stop:async()=>{await cdp.send('Page.stopScreencast');await new Promise(r=>setTimeout(r,500));
      let audio=null;try{audio=await pg.evaluate(()=>window.__getAudio?__getAudio():null)}catch(e){}
      if(audio){fs.writeFileSync(dir+"/audio.webm",Buffer.from(audio.b64,"base64"));}
      fs.writeFileSync(dir+"/meta.json",JSON.stringify({frames,marks,audioT0:audio?audio.t0/1000:null},null,0));}};
}
// play one move chosen by the game's own hint logic
async function playMove(pg,gap=380){
  const m=await pg.evaluate(()=>{const g=__g,S=g.S;if(S.over)return null;const m=g.hintMove()||g.findMove();if(!m)return null;
    const b=document.getElementById("board");const it=b.children[m.from[0]]?.querySelectorAll(".slot")[m.from[1]];
    const r=e=>{const q=e.getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2]};
    let to;if(m.to==="b"){to=r(document.getElementById("bslots"))}else{const sh=b.children[m.to];const sl=[...sh.querySelectorAll(".slot")];const f=g.front(m.to);const k=f.indexOf(null);to=r(k>=0&&sl[k]?sl[k]:sh)}
    return {from:it?r(it):null,to}});
  if(!m||!m.from)return false;
  await tapXY(pg,m.from[0],m.from[1]);await pg.waitForTimeout(gap);
  await tapXY(pg,m.to[0],m.to[1]);await pg.waitForTimeout(gap);
  return true;
}
module.exports.startRec=startRec;module.exports.playMove=playMove;
async function ckMove(pg,gap=330){
  const m=await pg.evaluate(()=>{const g=__g,CK=g.CK;if(!CK||CK.over||!CK.started)return {done:true};if(CK.busy)return {wait:true};const z=g.ckStep();if(!z)return {done:true};
    const r=e=>{const q=e.getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2]};
    if(z.t==="ing"){const i=CK.shelf.findIndex(x=>x&&x.k===z.g.k);const el=document.querySelector(`#ckShelves .ckit[data-s="${i}"]`);return el?{xy:r(el),t:z.t}:{wait:true}}
    if(z.t==="fire"){const el=document.querySelector(".ckstove")||g.ckStEl(z.at);return {xy:r(el),t:z.t}}
    const el=g.ckStEl(z.at);return el?{xy:r(el),t:z.t}:{wait:true}});
  if(m.done)return false;if(m.wait){await pg.waitForTimeout(120);return true}
  await tapXY(pg,m.xy[0],m.xy[1]);await pg.waitForTimeout(m.t==="stir"?200:gap);return true;
}
module.exports.ckMove=ckMove;
