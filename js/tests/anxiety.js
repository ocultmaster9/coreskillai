/* CoreSkillAI - Anxiety Test (GAD-7).
 *
 * INSTRUMENT
 *  - GAD-7 (Spitzer, Kroenke, Williams & Löwe 2006, Arch Intern Med 166:1092-1097).
 *    Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and
 *    colleagues, with an educational grant from Pfizer Inc. No permission required
 *    to reproduce, translate, display or distribute (phqscreeners.com).
 *  - Item wording and answer options per language come from the official
 *    translations on phqscreeners.com where one exists; otherwise our own
 *    translation, labelled as such on the page (gad_trans).
 *  - Scoring exactly as published: 0-3 per item, total 0-21; bands 0-4 minimal,
 *    5-9 mild, 10-14 moderate, 15-21 severe; 10 = point at which the authors
 *    advise further evaluation.
 *
 * SAFETY / LEGAL
 *  - Educational information only: the page reports the score and how the
 *    published research describes that range. It never states that the user has
 *    or does not have a disorder.
 *  - Answers are processed in the browser only. Nothing is sent or stored.
 *  - Help line (gad_help) is always visible on the start screen and results.
 */
(function(){
function _t(k,fb){return window.I18n?.t(k)||fb||k;}
const $=id=>document.getElementById(id);
const Q=['Feeling nervous, anxious or on edge','Not being able to stop or control worrying','Worrying too much about different things','Trouble relaxing','Being so restless that it is hard to sit still','Becoming easily annoyed or irritable','Feeling afraid as if something awful might happen'];
const OPT=['Not at all','Several days','More than half the days','Nearly every day'];
const BAND=['Minimal','Mild','Moderate','Severe'];
const RANGE=['0–4','5–9','10–14','15–21'];
const BCOL=['#22c55e','#eab308','#f97316','#ef4444'];
const R=[
 'Your score is in the 0–4 range. In the GAD-7 research this range is described as minimal anxiety symptoms.',
 'Your score is in the 5–9 range. In the GAD-7 research this range is described as mild anxiety symptoms. If the feelings continue or get stronger, it is worth talking to a health professional.',
 'Your score is in the 10–14 range. In the GAD-7 research this range is described as moderate anxiety symptoms. The authors of the GAD-7 use a score of 10 as the point at which a further check by a health professional is advised.',
 'Your score is in the 15–21 range. In the GAD-7 research this range is described as severe anxiety symptoms. Please talk to a doctor or a mental health professional soon.'
];
const band=s=>s>=15?3:s>=10?2:s>=5?1:0;
let cur=0, ans=[];
const help=()=>`<p class="gad-help" style="margin-top:14px;padding:10px 14px;border-left:3px solid #ef4444;background:var(--bg-alt);border-radius:8px;font-size:.9rem">🆘 ${_t('gad_help','If you feel unsafe or are thinking about harming yourself, call your local emergency number now (112 in Europe, 911 in the US and Canada, 999 in the UK) or go to the nearest emergency department.')}</p>`;
const notes=()=>`<p style="font-size:.8rem;color:var(--text-2);margin-top:14px">🔒 ${_t('gad_private','Your answers are processed only in your browser. Nothing is sent to us or stored.')}</p>
  <p style="font-size:.8rem;color:var(--text-2);margin-top:6px">${_t('gad_notdiag','This questionnaire is for information and education. It is not a diagnosis and does not replace a consultation with a doctor or psychologist.')}</p>
  <p style="font-size:.75rem;color:var(--text-2);margin-top:6px">${_t('gad_attr','GAD-7: developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute.')} ${_t('gad_trans','Questions: official English version published on phqscreeners.com.')}</p>`;
function shell(){
  $('test-root').innerHTML=`
  <div class="instruction-card">
    <h3>${_t('gad_how_title','How It Works')}</h3>
    <ul>
      <li>${_t('gad_how1','7 questions about how often common anxiety symptoms have bothered you over the last 2 weeks.')}</li>
      <li>${_t('gad_how2','You get a score from 0 to 21 and what that score means in the published research. Takes about 2 minutes.')}</li>
      <li>${_t('gad_how3','For adults (18+). This is information, not a diagnosis.')}</li>
    </ul>
  </div>
  <div class="test-card-ui">
    <div class="test-ui-header"><span class="test-ui-title">${_t('gad_title','Anxiety Test (GAD-7)')}</span><span id="gad-counter" class="q-counter"></span></div>
    <div class="test-ui-body" id="gad-body">
      <p style="color:var(--text-2)">${_t('gad_start_desc','Answer honestly about the last 2 weeks. There are no right or wrong answers.')}</p>
      <button class="btn btn-primary" onclick="AnxietyTest.start()">${_t('btn_start_test','Start Test')}</button>
      ${help()}${notes()}
    </div>
    <div style="padding:12px 24px;border-top:1px solid var(--border)"><div class="q-progress-bar"><div class="q-progress-fill" id="gad-prog" style="width:0%"></div></div></div>
  </div>
  <div class="results-panel" id="gad-results"></div>`;
}
function renderQ(){
  $('gad-counter').textContent=`${cur+1} / 7`;
  $('gad-prog').style.width=`${cur/7*100}%`;
  const btns=[0,1,2,3].map(n=>`<button class="btn ${ans[cur]===n?'btn-primary':'btn-secondary'}" style="display:block;width:100%;margin:8px 0;text-align:start" onclick="AnxietyTest.answer(${n})">${_t('gad_o'+n,OPT[n])}</button>`).join('');
  $('gad-body').innerHTML=`
    <p style="color:var(--text-2);font-size:.9rem;margin:0 0 6px">${_t('gad_stem','Over the last 2 weeks, how often have you been bothered by the following problems?')}</p>
    <p class="question-text">${cur+1}. ${_t('gad_q'+(cur+1),Q[cur])}</p>
    <div>${btns}</div>
    ${cur>0?`<div style="text-align:center;margin-top:10px"><button class="btn btn-secondary" style="padding:6px 14px;font-size:.85rem" onclick="AnxietyTest.back()">← ${_t('gad_back','Back')}</button></div>`:''}`;
}
function results(){
  const s=ans.reduce((a,b)=>a+b,0), b=band(s);
  $('gad-counter').textContent=''; $('gad-prog').style.width='100%';
  $('gad-body').innerHTML=`<p>${_t('gad_done','Done. Your results are below.')}</p>`;
  const seg=[[0,5],[5,10],[10,15],[15,22]].map(([a,z],i)=>`<div style="flex:${z-a};background:${BCOL[i]}${i===b?'':'55'};padding:6px 2px;text-align:center;font-size:.72rem;font-weight:${i===b?800:500};color:#111">${_t('gad_b'+i,BAND[i])}<br>${RANGE[i]}</div>`).join('');
  $('gad-results').innerHTML=`
    <div style="text-align:center">
      <p style="color:var(--text-2);margin:0">${_t('gad_score','Your GAD-7 score')}</p>
      <div style="font-size:2.2rem;font-weight:800;line-height:1.3;color:${BCOL[b]}">${s} / 21</div>
      <div style="font-weight:700;color:${BCOL[b]}">${_t('gad_b'+b,BAND[b])}</div>
    </div>
    <div style="position:relative;margin:16px 0 4px;direction:ltr">
      <div style="display:flex;border-radius:8px;overflow:hidden">${seg}</div>
      <div style="position:absolute;top:-8px;left:calc(${(s+0.5)/22*100}% - 7px);width:0;height:0;border-left:7px solid transparent;border-right:7px solid transparent;border-top:9px solid var(--text)"></div>
    </div>
    <p style="margin-top:12px">${_t('gad_r'+b,R[b])}</p>
    <p style="font-size:.9rem;color:var(--text-2)">${_t('gad_acc','No questionnaire can confirm or rule out an anxiety disorder on its own. In a 2025 Cochrane review, a score of 10 or more picked up about 2 in 3 people who had generalised anxiety disorder, and gave a score below 10 to about 9 in 10 people who did not.')}</p>
    <h3 style="margin-top:16px">${_t('gad_next_title','What you can do next')}</h3>
    <ul>
      <li>${_t('gad_next1','Talk to your family doctor or a mental health professional, especially if your score is 10 or more, or if anxiety gets in the way of work, studies, family life or sleep.')}</li>
      <li>${_t('gad_next2','Only a professional assessment can tell whether you have an anxiety disorder or whether something else, such as a thyroid problem, a medicine or too much caffeine, explains how you feel.')}</li>
      <li>${_t('gad_next3','Anxiety is very treatable. Talking therapies such as cognitive behavioural therapy (CBT) and, when needed, medication help most people.')}</li>
    </ul>
    ${help()}${notes()}
    <div style="text-align:center;margin-top:20px"><button class="btn btn-secondary" onclick="AnxietyTest.reset()">↺ ${_t('btn_try_again','Try Again')}</button></div>`;
  $('gad-results').classList.add('show');
  setTimeout(()=>$('gad-results').scrollIntoView({behavior:'smooth',block:'start'}),60);
}
window.AnxietyTest={
  start(){ cur=0; ans=[]; $('gad-results').classList.remove('show'); $('gad-results').innerHTML=''; renderQ(); },
  answer(v){ ans[cur]=v; cur++; if(cur>=7) return results(); renderQ(); },
  back(){ if(cur>0){ cur--; renderQ(); } },
  reset(){ shell(); },
  _band:band
};
document.addEventListener('keydown',e=>{ const b=$('gad-body'); if(!b||!b.querySelector('.question-text')) return; const n=+e.key; if(e.key>='0'&&e.key<='3'){ e.preventDefault(); AnxietyTest.answer(n); } });
document.addEventListener('DOMContentLoaded',shell);
})();
