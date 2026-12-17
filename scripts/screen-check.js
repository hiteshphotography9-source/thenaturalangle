// Screen check: run before every push.  node scripts/screen-check.js [port]
// Serves nothing itself: start `python3 -m http.server PORT` in the repo root first.
const {chromium}=require('playwright');
const PORT=process.argv[2]||8770, OUT=process.env.OUT||'/tmp/screen-check';
const PAGES=['index.html','Tours.html','DawnFieldWalk.html','About.html','interiors/index.html','interiors/hotel-photographer-delhi-ncr/','interiors/resort-photography/'];
const SIZES=[[1920,1080],[1536,754],[1440,900],[1437,577],[1366,650],[1280,720],[1024,600],[820,1180],[768,1024],[430,932],[390,844],[390,664],[360,640],[320,568]];
(async()=>{require('fs').mkdirSync(OUT,{recursive:true});const b=await chromium.launch();let bad=0;
for(const pg of PAGES)for(const [w,h] of SIZES){const p=await b.newPage({viewport:{width:w,height:h}});const errs=[];
 p.on('pageerror',e=>errs.push(e.message));
 await p.route(/googletagmanager|facebook|ytimg|youtube\.com|google-analytics/,r=>r.abort());
 await p.goto(`http://localhost:${PORT}/${pg}`,{waitUntil:'domcontentloaded'});await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>{const out=[];const d=document.documentElement;
  if(d.scrollWidth>innerWidth+1)out.push('horizontal scroll '+d.scrollWidth+'px');
  const hd=document.querySelector('header');const hb=hd?hd.getBoundingClientRect().bottom:0;
  const hero=document.querySelector('.hero,.phero,section');
  if(hero)hero.querySelectorAll('h1,.kick,.eyebrow,p,.btn').forEach(e=>{const r=e.getBoundingClientRect();if(r.height&&r.top<hb-2&&r.bottom>0&&getComputedStyle(e).visibility!=='hidden')out.push('under header: '+e.tagName+' "'+e.textContent.trim().slice(0,30)+'"')});
  document.querySelectorAll('h1,h2,h3,p,a.btn,button').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>innerWidth+6||r.left<-6)&&getComputedStyle(e).position!=='fixed'&&!e.closest('[class*=tq],.filters,.stories,.vrow,#vrow,.drawer,[aria-hidden=true]'))out.push('off screen: '+e.tagName+' "'+e.textContent.trim().slice(0,30)+'"')});
  return [...new Set(out)].slice(0,4)});
 const issues=r.concat(errs.map(e=>'JS error: '+e.slice(0,80)));
 if(issues.length){bad++;const f=`${OUT}/${pg.replace(/\W+/g,'_')}_${w}x${h}.png`;await p.screenshot({path:f});console.log('FAIL',pg,w+'x'+h,'|',issues.join(' ; '))}
 await p.close()}
console.log(bad?`${bad} problem screens, screenshots in ${OUT}`:'ALL CLEAR: '+PAGES.length*SIZES.length+' screens');await b.close()})();
