// Offline release QA, no network requests or persistent browser profile.
const {chromium}=require('playwright-core');
const path=require('node:path'),url=require('node:url'),fs=require('node:fs');
(async()=>{
 const out=process.argv[2],cache=process.argv[3],test=process.argv.includes('--short');
 fs.mkdirSync(cache,{recursive:true});
 const b=await chromium.launch({executablePath:process.env.RHINE_BROWSER || undefined,headless:true,args:['--disable-gpu','--disable-background-networking','--no-first-run']});
 try{
  const pg=await b.newPage({offline:true,viewport:{width:1440,height:916}});
  const issues=[];
  pg.on('pageerror',e=>issues.push(String(e)));
  pg.on('requestfailed',r=>{if(!r.url().includes('.mp4'))issues.push(r.url())});
  await pg.goto(url.pathToFileURL(path.join(out,'双庭环线放映页.html')).href);
  await pg.waitForFunction(()=>document.querySelector('video').readyState>=1,null,{timeout:14000});
  const a=await pg.evaluate(()=>({ready:film.readyState,width:film.videoWidth,height:film.videoHeight,dur:film.duration,buttons:buttons.length,atZero:active,mp4:film.currentSrc,data:points.length}));
  console.log(a);
  if(!test&&(a.width!==1920||a.height!==1080||a.dur!==240||a.buttons!==18||a.data!==3601))throw Error('bad movie');
  await pg.screenshot({path:path.join(cache,'page.jpg'),quality:90,fullPage:true});
  const sel=test?[1,0]:[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,0];
  for(const i of sel){
   await pg.locator('[data-n="'+i+'"]').click();
   await pg.waitForFunction(k=>!film.seeking&&Math.abs(film.currentTime-route[k][1])<.03&&active===k&&film.readyState>=2,i,{timeout:15000});
  }
  await pg.evaluate(async()=>{film.muted=true;await film.play()});
  await pg.waitForFunction(()=>film.currentTime>.35);
  await pg.evaluate(()=>film.pause());
  await pg.keyboard.press('ArrowRight');
  await pg.waitForFunction(()=>active===1&&!film.seeking);
  const dynamics=await pg.evaluate(()=>({chapter:getComputedStyle(byId('name')).display,label:byId('name').textContent,after:film.currentTime,pin:byId('pin').getAttribute('transform'),heightText:byId('height').textContent}));
  await pg.setViewportSize({width:390,height:844});
  const mobile=await pg.evaluate(()=>({width:document.documentElement.scrollWidth,touch:buttons.length}));
  await pg.screenshot({path:path.join(cache,'mobile.jpg'),quality:85});
  if(mobile.width>390||issues.length)throw Error(JSON.stringify({mobile,issues}));
  console.log('PASSED',dynamics,mobile);
  if(!test)fs.writeFileSync(path.resolve(cache,'cinema.json'),JSON.stringify({passed:true,meta:a,chapter_seeks:sel,keyboard:dynamics,mobile,issues},null,2));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
