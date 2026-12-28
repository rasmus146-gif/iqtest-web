const {chromium}=require('/DATA/AppData/Kollektivtrafik/.ds-sync/node_modules/playwright-core');
const exe=process.env.HOME+'/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux-arm64/chrome-headless-shell';
// Fotograferar brädet till stillbilderna som syns innan 3D-brädet är hämtat (kör om när vyn, träet eller stenarna ändras):
//   python3 -m http.server 9120 --bind 127.0.0.1   (i repots rot)
//   node tools/brade/stillbild.cjs bred.png 1400 900 1    -> assets/spel/brade.webp
//   node tools/brade/stillbild.cjs smal.png 390 844 2     -> assets/spel/brade-smal.webp   (spara som WebP, kvalitet 80)
const [ut,w,h,k]=process.argv.slice(2);const t0=Date.now();
(async()=>{const b=await chromium.launch({executablePath:exe,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:+k});p.on('pageerror',e=>console.log('FEL',e.message));p.on('console',m=>console.log(m.text().slice(0,600)));
 await p.goto('http://127.0.0.1:9120/tools/brade/still.html',{waitUntil:'commit'});await p.waitForFunction(()=>document.title=='klar',null,{timeout:80000});console.log('klar',Date.now()-t0);
 await p.waitForTimeout(500);await p.screenshot({path:ut,timeout:80000});console.log('tagen',Date.now()-t0);await b.close()})();
