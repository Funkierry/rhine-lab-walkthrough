const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const {chromium}=require('playwright-core');
const W=path.resolve(__dirname,'..'),C=path.join(W,'check'),fixture=process.argv.includes('--fixture'),out=fixture?path.join(W,'..','.cache','site_test'):path.join(W,'..','output'),issues=[],log={};
(async()=>{
 const b=await chromium.launch({...(process.env.RHINE_BROWSER ? {executablePath:process.env.RHINE_BROWSER} : {channel:'msedge'}),headless:true,args:['--disable-background-networking','--disable-gpu','--mute-audio','--no-first-run']});
 try{
  const p=await b.newPage({offline:true,viewport:{width:1490,height:1024}});
  p.setDefaultTimeout(10000);p.on('pageerror',e=>issues.push(String(e)));
  await p.goto(pathToFileURL(path.resolve(out,'步行参观.html')).href);
  await p.waitForFunction(()=>v.readyState>=1&&maps.every(m=>m.complete&&m.naturalWidth>100));
  log.length=await p.evaluate(()=>v.duration);assert(Math.abs(log.length-240)<.001);
  log.chapters=await p.locator('#stops button').count();assert.equal(log.chapters,14);
  const shot=async title=>p.screenshot({path:path.join(C,(fixture?'preview_':'')+title+'.jpg'),type:'jpeg',quality:90,fullPage:true});
  await shot('tour');
  log.art=0;log.moments=0;
  for(let i=0;i<14;i++){
   await p.locator('#stops button').nth(i).click();
   await p.waitForFunction(i=>active===i&&v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-items[i].a/120)<.025&&last>=0,i);
   if(!(await p.evaluate(i=>!!items[i].art,i))){assert(await p.locator('#art').isDisabled())}
   else{
    await p.locator('#art').click();
    await p.waitForFunction(()=>box.open&&['cg','still'].every(k=>el(k).complete&&el(k).naturalWidth>0));
    if(i===8)await shot('pair');
    await p.locator('#close').click();log.art++
   }
   const n=await p.locator('#cues button').count();
   for(let j=0;j<n;j++){
    await p.locator('#cues button').nth(j).click();
    await p.waitForFunction(([i,j])=>active===i&&phase===j&&v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-items[i].cues[j][0])<.025,[i,j]);
    log.moments++;
    if(i===8&&j===1){await p.mouse.move(2,2);await shot('inside')}
   }
  }
  await p.locator('#range button').nth(12).click();await p.waitForFunction(()=>active===12&&v.readyState>=2&&!v.seeking);
  await p.locator('#prev').click();await p.waitForFunction(()=>active===11&&!v.seeking);
  await p.locator('#next').click();await p.waitForFunction(()=>active===12&&!v.seeking);
  await p.locator('#loop').click();await p.evaluate(()=>{v.currentTime=items[12].b/120-.55;return v.play()});
  await p.waitForFunction(()=>v.currentTime>212.74&&v.currentTime<214.6&&active===12);
  log.loop=await p.evaluate(()=>{v.pause();return v.currentTime});
  await p.locator('#loop').click();
  for(let w of [375,425,768,820,1024,1190,1270,1440,1760]){
   await p.setViewportSize({width:w,height:945});
   log[w]=await p.evaluate(()=>document.documentElement.scrollWidth);assert.equal(log[w],w)
  }
  assert.equal(issues.length,0);log.issues=issues;
  {
   for(let link of await p.evaluate(()=>[...document.links].map(t=>t.getAttribute('href'))))assert(fs.existsSync(path.resolve(out,link)));
   fs.writeFileSync(path.join(W,fixture?'preview_web.json':'web.json'),JSON.stringify(log,null,2))
  }
  console.log(log);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
