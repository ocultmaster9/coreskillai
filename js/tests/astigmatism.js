/* CoreSkillAI - Astigmatism Test (astigmatic clock dial, one eye at a time).
 *
 * METHOD
 *  - Clock dial: 6 lines through the centre, 30 degrees apart, numbered 1-12
 *    like a clock face - the astigmatic dial used in subjective refraction.
 *    In an astigmatic eye, lines in one orientation look darker and sharper
 *    than the others; with no astigmatism all lines look alike.
 *  - Per eye: (1) are all lines alike? (2) if not, tap the darkest/sharpest
 *    line; (3) check: two patches of parallel lines, one in the chosen
 *    orientation and one at 90 degrees, placed left/right at random - the
 *    visitor says which looks darker. A match confirms the answer.
 *  - Result per eye: no signs / possible astigmatism (with the clock line and
 *    the clinical "rule of 30": correcting minus-cylinder axis = lower clock
 *    number x 30) / unclear.
 *  - A screening for curiosity only. It cannot measure the amount of
 *    astigmatism; nothing is sent anywhere.
 */
(function(){
function _t(k,fb){return window.I18n?.t(k)||fb||k;}
const $=id=>document.getElementById(id);
const LINES=[1,2,3,4,5,6];               // line n joins n and n+6 o'clock
let eye='R', glasses=false, st=null, res={R:null,L:null};

function eyeName(e){return e==='R'?_t('ast_right','Right eye'):_t('ast_left','Left eye');}
function lineName(n){return n+'–'+(n+6);}
function axis(n){return n*30;}             // 6 -> 180
function ang(n){return 90-n*30;}           // clock n -> degrees from 3 o'clock, counter-clockwise

function dial(size,clickable){
  const c=50, r=40, rl=46;
  let s='';
  LINES.forEach(n=>{
    const a=ang(n)*Math.PI/180, dx=Math.cos(a)*r, dy=-Math.sin(a)*r;
    const seg=`x1="${c-dx}" y1="${c-dy}" x2="${c+dx}" y2="${c+dy}"`;
    s+=`<line ${seg} stroke="#000" stroke-width="1.3" stroke-linecap="butt"/>`;
    if(clickable) s+=`<line ${seg} stroke="transparent" stroke-width="7" style="cursor:pointer" onclick="AstTest.pick(${n})"><title>${lineName(n)}</title></line>`;
  });
  for(let h=1;h<=12;h++){
    const a=(90-h*30)*Math.PI/180;
    s+=`<text x="${c+Math.cos(a)*rl}" y="${c-Math.sin(a)*rl+1.6}" font-size="4.6" text-anchor="middle" fill="#000" font-family="sans-serif">${h}</text>`;
  }
  return `<div style="background:#fff;border-radius:12px;padding:6px;max-width:${size}px;margin:10px auto"><svg viewBox="0 0 100 100" width="100%" style="display:block" shape-rendering="geometricPrecision" aria-label="${_t('ast_dial_label','Astigmatism clock dial')}">${s}</svg></div>`;
}
function patch(n,size){
  // parallel lines in orientation of clock line n, clipped to a square
  const a=ang(n);
  let s='';
  for(let i=-60;i<=60;i+=6) s+=`<line x1="-80" y1="${i}" x2="80" y2="${i}" stroke="#000" stroke-width="1.6"/>`;
  return `<svg viewBox="-40 -40 80 80" width="${size}" height="${size}" shape-rendering="geometricPrecision" style="display:block;background:#fff;border-radius:8px"><defs><clipPath id="cp${n}"><rect x="-38" y="-38" width="76" height="76"/></clipPath></defs><g clip-path="url(#cp${n})"><g transform="rotate(${-a})">${s}</g></g></svg>`;
}
function size(){ return Math.min(($('ast-body')?.clientWidth||460)-16, 460); }
function step(n){ const el=$('ast-step'); if(el) el.textContent=n?`${_t('ast_step','Step')} ${n} / 3`:''; }
function prog(p){ const el=$('ast-prog'); if(el) el.style.width=(p*100)+'%'; }

function shell(){
  $('test-root').innerHTML=`
  <div class="instruction-card">
    <h3>${_t('ast_how_title','How It Works')}</h3>
    <ul>
      <li>${_t('ast_how1','You look at a clock-like dial of lines with one eye at a time and say whether some lines look darker or sharper than others.')}</li>
      <li>${_t('ast_how2','Sit about one metre from a laptop or desktop screen, in a well-lit room, with the screen brightness turned up.')}</li>
      <li>${_t('ast_how3','Takes about 3 minutes. This is a screening for curiosity, not an eye examination, and it cannot measure how strong any astigmatism is.')}</li>
    </ul>
  </div>
  <div class="test-card-ui">
    <div class="test-ui-header"><span class="test-ui-title">${_t('ast_title','Astigmatism Test')}</span><span id="ast-step" class="q-counter"></span></div>
    <div class="test-ui-body" id="ast-body">
      <p style="color:var(--text-2)">${_t('ast_start_desc','Check each eye for signs of astigmatism with the clock dial that eye clinics use.')}</p>
      <button class="btn btn-primary" onclick="AstTest.start()">${_t('btn_start_test','Start Test')}</button>
    </div>
    <div style="padding:12px 24px;border-top:1px solid var(--border)"><div class="q-progress-bar"><div class="q-progress-fill" id="ast-prog" style="width:0%"></div></div></div>
  </div>
  <div class="results-panel" id="ast-results"></div>`;
}
function setup(){
  step(1); prog(0.05);
  $('ast-body').innerHTML=`
    <p class="question-text">${_t('ast_glasses_q','Do you want to test with or without your glasses?')}</p>
    <p>${_t('ast_glasses1','Without glasses or contact lenses shows whether your eyes have astigmatism. With them on shows whether your current correction still works well.')}</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-top:12px">
      <button class="btn btn-primary" onclick="AstTest.mode(false)">${_t('ast_without','Without glasses')}</button>
      <button class="btn btn-secondary" onclick="AstTest.mode(true)">${_t('ast_with','With my glasses or contacts')}</button>
    </div>`;
}
function cover(e){
  eye=e; step(2); st={n:null};
  $('ast-body').innerHTML=`
    <p class="question-text">${e==='R'?_t('ast_cover_r','Cover your left eye'):_t('ast_cover_l','Cover your right eye')}</p>
    <p>${_t('ast_cover1','Cover the other eye with the palm of your hand without pressing on it. Sit about one metre from the screen and look at the centre of the dial.')}</p>
    <button class="btn btn-primary" onclick="AstTest.look()">${_t('ast_ready','Ready')} – ${eyeName(e)}</button>`;
}
function look(){
  $('ast-body').innerHTML=`
    ${dial(size(),false)}
    <p class="question-text" style="text-align:center">${_t('ast_q_same','Do all the lines look equally dark and sharp?')}</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center">
      <button class="btn btn-primary" onclick="AstTest.same()">${_t('ast_a_same','Yes, all the same')}</button>
      <button class="btn btn-secondary" onclick="AstTest.diff()">${_t('ast_a_diff','No, some look darker or sharper')}</button>
      <button class="btn btn-secondary" onclick="AstTest.unsure()">${_t('ast_a_unsure','I cannot tell')}</button>
    </div>
    <p class="q-counter" style="text-align:center;margin-top:10px">${eyeName(eye)}</p>`;
}
function choose(){
  $('ast-body').innerHTML=`
    ${dial(size(),true)}
    <p class="question-text" style="text-align:center">${_t('ast_q_pick','Tap the line that looks darkest and sharpest.')}</p>
    <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">
      ${LINES.map(n=>`<button class="btn btn-secondary" style="padding:6px 12px" onclick="AstTest.pick(${n})">${lineName(n)}</button>`).join('')}
    </div>
    <p class="q-counter" style="text-align:center;margin-top:10px">${eyeName(eye)}</p>`;
}
function check(){
  step(3);
  const flip=Math.random()<0.5, perp=st.n>3?st.n-3:st.n+3;
  st.left=flip?st.n:perp; st.right=flip?perp:st.n;
  const sz=Math.min(Math.floor((size()-30)/2),200);
  $('ast-body').innerHTML=`
    <p class="question-text" style="text-align:center">${_t('ast_q_check','Which patch looks darker and sharper?')}</p>
    <div style="display:flex;gap:20px;justify-content:center;margin:10px 0;direction:ltr">${patch(st.left,sz)}${patch(st.right,sz)}</div>
    <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;direction:ltr">
      <button class="btn btn-secondary" onclick="AstTest.side('L')">${_t('ast_a_left','Left')}</button>
      <button class="btn btn-secondary" onclick="AstTest.side('S')">${_t('ast_a_both','Both the same')}</button>
      <button class="btn btn-secondary" onclick="AstTest.side('R')">${_t('ast_a_right','Right')}</button>
    </div>
    <p class="q-counter" style="text-align:center;margin-top:10px">${eyeName(eye)}</p>`;
}
function done(r){
  res[eye]=r; prog(eye==='R'?0.5:1);
  if(eye==='R') return cover('L');
  results();
}
function verdict(r){
  if(r.k==='none') return {c:'#22c55e', t:_t('ast_v_none','No signs of astigmatism'), d:_t('ast_d_none','All lines looked alike, which is what an eye without noticeable astigmatism sees.')};
  if(r.k==='pos') return {c:'#f59e0b', t:_t('ast_v_pos','Possible astigmatism'), d:_t('ast_d_pos','The lines from {line} o’clock looked darkest, and the check agreed. An eye exam can confirm it. In a clinic this would point to a correcting lens axis of about {axis}°.').replace('{line}',lineName(r.n)).replace('{axis}',axis(r.n))};
  return {c:'#94a3b8', t:_t('ast_v_unclear','Unclear result'), d:_t('ast_d_unclear','Your answers were not consistent, or you could not tell. Try again in better light, or have your eyes checked.')};
}
function results(){
  step(0); $('ast-body').innerHTML=`<p>${_t('ast_done','Done. Your results are below.')}</p>`;
  const row=e=>{ const v=verdict(res[e]); return `<div class="trait-bar-item"><div class="trait-bar-top"><span class="trait-name">${eyeName(e)}</span><span class="trait-pct" style="color:${v.c}">${v.t}</span></div>
      <p style="font-size:.9rem;color:var(--text-2);margin-top:6px">${v.d}</p></div>`; };
  const any=res.R.k==='pos'||res.L.k==='pos';
  const advice= any? (glasses?_t('ast_adv_pos_g','With your correction on, one or both eyes still showed signs of astigmatism. Your prescription may need updating: book an eye exam.')
                              :_t('ast_adv_pos','Astigmatism is very common and easy to correct with glasses or contact lenses. If you notice blurred vision, eye strain or headaches, book an eye exam with an optometrist or ophthalmologist.'))
                  : _t('ast_adv_none','This test only finds noticeable astigmatism. Regular eye exams are still the best way to keep your eyes healthy.');
  $('ast-results').innerHTML=`
    <div style="text-align:center"><p style="color:var(--text-2);margin:0">${_t('ast_your','Your astigmatism screening')}${glasses?' · '+_t('ast_with_short','with correction'):''}</p></div>
    <div class="trait-bars" style="margin-top:14px">${row('R')}${row('L')}</div>
    <p style="margin-top:14px;padding:10px 14px;border-left:3px solid var(--primary);background:var(--bg-alt);border-radius:8px;font-size:.9rem">${advice}</p>
    <p style="font-size:.8rem;color:var(--text-2);margin-top:14px">${_t('ast_disclaimer','This is a screening for curiosity, not a diagnosis. It cannot measure how strong astigmatism is, and screens, distance and lighting affect the result. Only an eye examination gives a prescription. Sudden blurring, double vision or eye pain needs a doctor the same day.')}</p>
    <div class="share-row" style="margin-top:8px"><button class="share-btn" onclick="AstTest.copy()">📋 ${_t('share_copy','Copy Result')}</button></div>
    <div style="text-align:center;margin-top:20px"><button class="btn btn-secondary" onclick="AstTest.reset()">↺ ${_t('btn_try_again','Try Again')}</button></div>`;
  $('ast-results').classList.add('show');
  setTimeout(()=>$('ast-results').scrollIntoView({behavior:'smooth',block:'start'}),60);
}
window.AstTest={
  start(){ res={R:null,L:null}; $('ast-results').classList.remove('show'); $('ast-results').innerHTML=''; setup(); },
  mode(g){ glasses=g; cover('R'); },
  look(){ look(); },
  same(){ done({k:'none'}); },
  unsure(){ done({k:'unclear'}); },
  diff(){ choose(); },
  pick(n){ st.n=n; check(); },
  side(s){ const ok=(s==='L'&&st.left===st.n)||(s==='R'&&st.right===st.n); done(ok?{k:'pos',n:st.n}:{k:'unclear',n:st.n}); },
  reset(){ shell(); },
  copy(){ if(!res.R||!res.L) return; navigator.clipboard?.writeText(_t('ast_title','Astigmatism Test')+': '+eyeName('R')+' – '+verdict(res.R).t+', '+eyeName('L')+' – '+verdict(res.L).t+' | coreskillai.com/tests/astigmatism/'); },
  _verdict:verdict, _axis:axis
};
document.addEventListener('DOMContentLoaded',shell);
})();
