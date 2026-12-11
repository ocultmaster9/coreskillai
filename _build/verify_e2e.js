// E2E for all 21 tests: start -> answer -> result, per language. Usage: NODE_PATH=<jsdom>/node_modules node _build/verify_e2e.js en ro ar ja
// Known benign flags: proper nouns (Pfizer Inc, O*NET, 5 Love Languages, MBTI, Bluetooth), Dutch/Afrikaans false "EN sentence".
// E2E: start -> answer -> result for every test, per language.
const fs=require('fs'),path=require('path');const {JSDOM,VirtualConsole}=require('jsdom');
const ROOT=process.env.ROOT||path.resolve(__dirname,'..');
const SKIP=/adsbygoogle|googletagmanager|googlesyndication|fundingchoices|cloudflareinsights/i;
const NONLAT={ar:1,fa:1,he:1,ja:1,zh:1,ko:1,ru:1,uk:1,bg:1,sr:1,mk:1,el:1,hi:1,th:1};
const LATIN_OK=/^(CoreSkillAI|Google|IQ|EQ|WPM|CPM|CPS|MBTI|AI|SD|Stroop|Raven|Miller|Goldberg|IPIP|MSCEIT|WAIS|Binet|Ishihara|Farnsworth|Munsell|OCEAN|Mayer|Salovey|Caruso|QWERTY|ms|min|Hz|kHz|dB|logMAR|GAD|PHQ|ASRS|Snellen|ECR|RIASEC|IASP|NYU|Harvard|Pfizer|Spitzer|Williams|Kroenke|Kessler|Cochrane|Holland|Chapman|Fraley|Brennan|Shaver|Jung|Myers|Briggs|cm|mm|px|Hz|Bay|Area|Scale|O\*NET|ONET|LogMAR|Sloan|ETDRS|CBT|Samaritans|Open|Source|Psychometrics|Project)$/i;
function load(lang,test){
  const rel=(lang==='en'?'':lang+'/')+test+'/index.html';
  let html=fs.readFileSync(path.join(ROOT,rel),'utf8');
  html=html.replace(/<script[^>]*src="[^"]*"[^>]*>\s*<\/script>/g,t=>SKIP.test(t)?'':t);
  const vc=new VirtualConsole(),errors=[];
  vc.on('jsdomError',e=>{ if(!/Not implemented|getContext|navigation/i.test(e.message)) errors.push(e.message+(e.detail&&e.detail.stack?(' @'+String(e.detail.stack).split('\n')[1]):'')); });
  vc.on('error',(...a)=>errors.push(a.join(' ')));
  const dom=new JSDOM(html,{url:'https://coreskillai.com/'+rel.replace('index.html',''),runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:vc});
  const w=dom.window; let clock=1e6; const q=[];
  w.setTimeout=(fn,ms)=>{q.push(fn);return q.length;}; w.clearTimeout=()=>{};
  w.setInterval=(fn)=>{w.__iv=fn;return 99;}; w.clearInterval=()=>{w.__iv=null;};
  w.requestAnimationFrame=fn=>{q.push(()=>fn(clock));return 1;}; w.cancelAnimationFrame=()=>{};
  Object.defineProperty(w.performance,'now',{value:()=>clock,configurable:true}); w.Date.now=()=>clock;
  w.matchMedia=qq=>({matches:false,media:qq,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}});
  w.Element.prototype.animate=()=>({finished:Promise.resolve(),cancel(){},play(){}});
  w.Element.prototype.scrollIntoView=()=>{}; w.scrollTo=()=>{};
  w.IntersectionObserver=class{constructor(cb){this.cb=cb}observe(el){this.cb([{target:el,isIntersecting:true}],this)}unobserve(){}disconnect(){}};
  w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};
  w.fetch=(u)=>{ if(!/^\/api\//.test(u)) errors.push('FETCH '+u); else (w.__api=(w.__api||[])).push(u);return Promise.reject(new Error('blocked'));};
  w.AudioContext=class{constructor(){this.currentTime=0;this.destination={};this.state='running'}resume(){return Promise.resolve()}
    createOscillator(){return {frequency:{value:0,setValueAtTime(){}},type:'',connect(){return this},start(){},stop(){},disconnect(){},onended:null}}
    createGain(){return {gain:{value:0,setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){},setTargetAtTime(){}},connect(){return this},disconnect(){}}}
    createStereoPanner(){return {pan:{value:0,setValueAtTime(){}},connect(){return this},disconnect(){}}}
    createChannelMerger(){return {connect(){return this},disconnect(){}}} createBufferSource(){return {connect(){return this},start(){},stop(){}}} createBuffer(){return {getChannelData(){return new Float32Array(10)}}}};
  const ctx2d=new Proxy({},{get:(t,k)=>k in t?t[k]:(k==='measureText'?()=>({width:10}):(k==='canvas'?{width:300,height:150}:(k==='createLinearGradient'||k==='createRadialGradient'?()=>({addColorStop(){}}):(k==='getImageData'?()=>({data:new Uint8ClampedArray(4)}):()=>{})))),set:(t,k,v)=>{t[k]=v;return true}});
  w.HTMLCanvasElement.prototype.getContext=()=>ctx2d;
  w.navigator.clipboard={writeText:()=>Promise.resolve()};
  const doc=w.document;
  for(const s of [...doc.querySelectorAll('script[src]')]){const src=s.getAttribute('src');if(SKIP.test(src))continue;
    const p=path.join(ROOT,src.replace(/^\//,'').split('?')[0]); if(!fs.existsSync(p)){errors.push('404 script '+src);continue;}
    try{w.eval(fs.readFileSync(p,'utf8'));}catch(e){errors.push(src+' threw '+e.message);} }
  for(const s of [...doc.querySelectorAll('script:not([src])')]){ if(s.type&&!/javascript/.test(s.type)) continue; if(SKIP.test(s.textContent)) continue; }
  doc.dispatchEvent(new w.Event('DOMContentLoaded',{bubbles:true}));
  const flush=(n=200)=>{let k=0;while(q.length&&k<n){const f=q.shift();k++;try{f()}catch(e){errors.push('timer threw '+e.message)}}};
  const tick=ms=>{clock+=ms;};
  return {dom,w,doc,errors,flush,tick,get clock(){return clock}};
}
const SKIPBTN=/\.(back|reset|copy|tweet|tweetResult|copyResult|zone|replay|volTone|size|dur|inp|unsure)\(/;
const ORDER=/\.(start|calib|sideAgain|volTone|answer|pick|ans|side|same|diff|look|mode|go|dist|distance|calDone|volDone|submit)\(/;
function clickables(doc){return [...doc.querySelectorAll('#test-root [onclick], #test-root .likert-btn, #test-root .option-btn')].filter(b=>{const oc=b.getAttribute('onclick')||'';return !SKIPBTN.test(oc)&&(ORDER.test(oc)||!oc);});}
function resultsPanel(doc){return doc.querySelector('#test-root .results-panel.show')||[...doc.querySelectorAll('#test-root .results-panel')].find(p=>p.textContent.trim().length>40);}
function generic(r,rng){
  for(let i=0;i<600;i++){
    const rp=resultsPanel(r.doc); if(rp) return {steps:i};
    const cs=clickables(r.doc); if(!cs.length){ r.tick(1000); if(r.w.__iv) {for(let k=0;k<40;k++){r.tick(50);try{r.w.__iv()}catch(e){r.errors.push('iv '+e.message)}}} r.flush(); if(!clickables(r.doc).length&&!resultsPanel(r.doc)) return {stuck:i}; continue; }
    if(i===0){const st=cs.find(b=>/\.(start|calib)\(/.test(b.getAttribute('onclick')||'')); if(st){st.click();r.flush();continue;}}
    const answerish=cs.filter(b=>/answer|pick|ans\(|side\(|same|diff/.test(b.getAttribute('onclick')||''));
    const pool=answerish.length?answerish:cs;
    const b=pool[Math.floor(rng()*pool.length)];
    if(r.__lk){const root=r.doc.getElementById('test-root').cloneNode(true); root.querySelectorAll('.results-panel,script,style').forEach(n=>n.remove()); leaks(root.textContent).forEach(x=>r.__lk.add(x));}
    r.tick(700); b.dispatchEvent(new r.w.MouseEvent('click',{bubbles:true})); r.flush();
  }
  return {stuck:'max'};
}
function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
const special={
 'tests/memory':r=>{r.w.MemTest.start(); for(let i=0;i<40;i++){const d=r.doc.getElementById('mem-display'); if(resultsPanel(r.doc)) return {steps:i}; if(!d){r.flush(1);continue;}
   const seq=d.textContent.replace(/\s/g,''); r.flush(1); r.flush(1); const inp=r.doc.getElementById('mem-input'); if(!inp) return {stuck:'noinput'}; inp.value= seq.length<6?seq:'0'; r.w.MemTest.submit(); r.flush(1); } return {stuck:'mem'};},
 'tests/reaction-time':r=>{r.w.RTTest.start(); for(let i=0;i<30;i++){ if(resultsPanel(r.doc)) return {steps:i}; r.flush(); r.tick(260); r.w.RTTest.click(); r.flush(); } return resultsPanel(r.doc)?{steps:30}:{stuck:'rt'};},
 'tests/typing':r=>{const inp=r.doc.getElementById('typ-input'); const fire=()=>inp.dispatchEvent(new r.w.Event('input',{bubbles:true})); inp.value='x'; fire(); const p=(r.doc.getElementById('typ-display').textContent||'').replace(/ /g,' ');
   r.w.__iv&&r.w.__iv(); r.tick(p.length*200); inp.value=p; fire(); r.flush(); return resultsPanel(r.doc)?{steps:1}:{stuck:'typ'};},
 'tests/color-vision':r=>{ r.w.CVTest.submit(); r.flush(); return resultsPanel(r.doc)?{steps:1}:{stuck:'cv'};},
 'adult-adhd-test':r=>{ const f=r.doc.getElementById('asrs-form'); for(let i=0;i<6;i++){ const ins=f.querySelectorAll('input[name="q'+i+'"]'); ins[(i*3)%5].checked=true; } r.doc.getElementById('asrs-go').click(); const o=r.doc.getElementById('asrs-out'); return o.textContent.length>40?{steps:1,txt:o.textContent.slice(0,60)}:{stuck:'adhd'}; },
 'tests/cps':r=>({skip:'needs trusted pointer events'}),
};
function textOf(el){const c=el.cloneNode(true);c.querySelectorAll('script,style').forEach(n=>n.remove());return c.textContent.replace(/\s+/g,' ').trim();}
function leaks(t){return [...new Set((t.match(/[A-Za-z][A-Za-z'’]{2,}/g)||[]))].filter(w=>!LATIN_OK.test(w));}
const TESTS=process.env.TESTS?process.env.TESTS.split(','):fs.readdirSync(path.join(ROOT,'tests')).filter(d=>fs.existsSync(path.join(ROOT,'tests',d,'index.html'))).map(d=>'tests/'+d).concat(['adult-adhd-test']);
const langs=process.argv.slice(2);
let bad=0;
for(const lang of langs){ for(const t of TESTS){
  if(lang!=='en'&&!fs.existsSync(path.join(ROOT,lang,t,'index.html'))){ console.log(`${lang} ${t}: (no page)`); continue; }
  let r; try{r=load(lang,t);}catch(e){console.log(`${lang} ${t}: LOAD ${e.message}`);bad++;continue;}
  if(NONLAT[lang]) r.__lk=new Set(); let out; try{ out=(special[t]||(rr=>generic(rr,mulberry(lang.charCodeAt(0)*31+t.length))))(r);}catch(e){out={stuck:'threw '+e.message+' '+String(e.stack).split('\n').slice(1,3).join(' ')};}
  const rp=t==='adult-adhd-test'?(r.doc.getElementById('asrs-out').textContent.length>40?r.doc.getElementById('asrs-out'):null):resultsPanel(r.doc); const issues=[];
  if(out.skip){ console.log(`${lang} ${t}: SKIP ${out.skip}`); continue; }
  if(!rp) issues.push('no result ('+JSON.stringify(out)+')');
  else { const tx=textOf(rp);
    if(/undefined|NaN|\[object|null\b|\{[a-z]+\}/.test(tx)) issues.push('bad token: '+(tx.match(/.{0,30}(undefined|NaN|\[object|null\b|\{[a-z]+\}).{0,30}/)||[''])[0]);
    const keyish=tx.match(/\b[a-z0-9]{2,5}_[a-z0-9_]{2,}\b/g); if(keyish) issues.push('raw keys: '+[...new Set(keyish)].slice(0,5).join(','));
    if(!NONLAT[lang]&&lang!=='en'){const m=tx.match(/[^.!?]*\b(the|your|you|and|with|this|that|are|is|of)\b [a-z]+ [^.!?]*/gi)||[]; const eng=m.filter(x=>(x.match(/\b(the|your|you|and|with|this|that|are|is|of|to|in|for|it|be)\b/gi)||[]).length>=3); if(eng.length) issues.push('EN sentence: '+eng.slice(0,2).map(x=>x.trim().slice(0,90)).join(' || '));}
    if(NONLAT[lang]){const L=leaks(tx); if(L.length) issues.push('EN in result: '+L.slice(0,12).join(' '));}
    if(process.env.SHOW) console.log('   >> '+tx.slice(0,+process.env.SHOW));
  }
  if(r.__lk&&r.__lk.size) issues.push('EN during test: '+[...r.__lk].slice(0,15).join(' '));
  if(r.errors.length) issues.push('errors: '+[...new Set(r.errors)].slice(0,3).join(' | '));
  if(issues.length){bad++;console.log(`FAIL ${lang} ${t}: ${issues.join(' ;; ')}`);} else console.log(`ok   ${lang} ${t} ${JSON.stringify(out)}`);
}}
console.log('problems:',bad);
