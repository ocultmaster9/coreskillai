/* CoreSkillAI - Depression Test (PHQ-9).
 *
 * INSTRUMENT
 *  - PHQ-9 (Kroenke, Spitzer & Williams 2001, J Gen Intern Med 16:606-613).
 *    Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and
 *    colleagues, with an educational grant from Pfizer Inc. No permission required
 *    to reproduce, translate, display or distribute (phqscreeners.com).
 *  - Item wording per language: official phqscreeners.com translation where one
 *    exists, otherwise our own translation, labelled on the page (phq_trans).
 *  - Scoring as published: 0-3 per item, total 0-27; bands 0-4 minimal, 5-9 mild,
 *    10-14 moderate, 15-19 moderately severe, 20-27 severe; 10 = cut point for
 *    further evaluation.
 *
 * SAFETY / LEGAL
 *  - Educational information only; never states that the user has a disorder.
 *  - Item 9 (thoughts of death or self-harm): any answer above 0 shows a crisis
 *    box FIRST on the results, whatever the total score.
 *  - Help line always visible. Answers processed in the browser only.
 */
(function(){
function _t(k,fb){return window.I18n?.t(k)||fb||k;}
const $=id=>document.getElementById(id);
const Q=['Little interest or pleasure in doing things','Feeling down, depressed, or hopeless','Trouble falling or staying asleep, or sleeping too much','Feeling tired or having little energy','Poor appetite or overeating','Feeling bad about yourself — or that you are a failure or have let yourself or your family down','Trouble concentrating on things, such as reading the newspaper or watching television','Moving or speaking so slowly that other people could have noticed? Or the opposite — being so fidgety or restless that you have been moving around a lot more than usual','Thoughts that you would be better off dead or of hurting yourself in some way'];
const OPT=['Not at all','Several days','More than half the days','Nearly every day'];
const BAND=['Minimal','Mild','Moderate','Moderately severe','Severe'];
const RANGE=['0–4','5–9','10–14','15–19','20–27'];
const EDGE=[[0,5],[5,10],[10,15],[15,20],[20,28]];
const BCOL=['#22c55e','#eab308','#f97316','#ef4444','#b91c1c'];
const R=[
 'Your score is in the 0–4 range. In the PHQ-9 research this range is described as minimal depressive symptoms.',
 'Your score is in the 5–9 range. In the PHQ-9 research this range is described as mild depressive symptoms. If the feelings continue or get stronger, it is worth talking to a health professional.',
 'Your score is in the 10–14 range. In the PHQ-9 research this range is described as moderate depressive symptoms. A score of 10 is the point at which a further check by a health professional is advised.',
 'Your score is in the 15–19 range. In the PHQ-9 research this range is described as moderately severe depressive symptoms. Please talk to a doctor or a mental health professional soon.',
 'Your score is in the 20–27 range. In the PHQ-9 research this range is described as severe depressive symptoms. Please contact a doctor or a mental health professional as soon as possible.'
];
const IASP='https://www.iasp.info/crisis-centres/';
const band=s=>s>=20?4:s>=15?3:s>=10?2:s>=5?1:0;
let cur=0, ans=[];
const help=()=>`<p style="margin-top:14px;padding:10px 14px;border-left:3px solid #ef4444;background:var(--bg-alt);border-radius:8px;font-size:.9rem">🆘 ${_t('phq_help','If you feel unsafe or are thinking about harming yourself, call your local emergency number now (112 in Europe, 911 in the US and Canada, 999 in the UK) or go to the nearest emergency department.')} <a href="${IASP}" target="_blank" rel="noopener">${_t('phq_crisis_link','Crisis lines by country (IASP)')}</a></p>`;
const notes=()=>`<p style="font-size:.8rem;color:var(--text-2);margin-top:14px">🔒 ${_t('phq_private','Your answers are processed only in your browser. Nothing is sent to us or stored.')}</p>
  <p style="font-size:.8rem;color:var(--text-2);margin-top:6px">${_t('phq_notdiag','This questionnaire is for information and education. It is not a diagnosis and does not replace a consultation with a doctor or psychologist.')}</p>
  <p style="font-size:.75rem;color:var(--text-2);margin-top:6px">${_t('phq_attr','PHQ-9: developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute.')} ${_t('phq_trans','Questions: official English version published on phqscreeners.com.')}</p>`;
function shell(){
  $('test-root').innerHTML=`
  <div class="instruction-card">
    <h3>${_t('phq_how_title','How It Works')}</h3>
    <ul>
      <li>${_t('phq_how1','9 questions about how often common symptoms of depression have bothered you over the last 2 weeks.')}</li>
      <li>${_t('phq_how2','You get a score from 0 to 27 and what that score means in the published research. Takes about 3 minutes.')}</li>
      <li>${_t('phq_how3','For adults (18+). One question asks about thoughts of death or self-harm. This is information, not a diagnosis.')}</li>
    </ul>
  </div>
  <div class="test-card-ui">
    <div class="test-ui-header"><span class="test-ui-title">${_t('phq_title','Depression Test (PHQ-9)')}</span><span id="phq-counter" class="q-counter"></span></div>
    <div class="test-ui-body" id="phq-body">
      <p style="color:var(--text-2)">${_t('phq_start_desc','Answer honestly about the last 2 weeks. There are no right or wrong answers.')}</p>
      <button class="btn btn-primary" onclick="DepressionTest.start()">${_t('btn_start_test','Start Test')}</button>
      ${help()}${notes()}
    </div>
    <div style="padding:12px 24px;border-top:1px solid var(--border)"><div class="q-progress-bar"><div class="q-progress-fill" id="phq-prog" style="width:0%"></div></div></div>
  </div>
  <div class="results-panel" id="phq-results"></div>`;
}
function renderQ(){
  $('phq-counter').textContent=`${cur+1} / 9`;
  $('phq-prog').style.width=`${cur/9*100}%`;
  const btns=[0,1,2,3].map(n=>`<button class="btn ${ans[cur]===n?'btn-primary':'btn-secondary'}" style="display:block;width:100%;margin:8px 0;text-align:start" onclick="DepressionTest.answer(${n})">${_t('phq_o'+n,OPT[n])}</button>`).join('');
  $('phq-body').innerHTML=`
    <p style="color:var(--text-2);font-size:.9rem;margin:0 0 6px">${_t('phq_stem','Over the last 2 weeks, how often have you been bothered by any of the following problems?')}</p>
    <p class="question-text">${cur+1}. ${_t('phq_q'+(cur+1),Q[cur])}</p>
    <div>${btns}</div>
    ${cur>0?`<div style="text-align:center;margin-top:10px"><button class="btn btn-secondary" style="padding:6px 14px;font-size:.85rem" onclick="DepressionTest.back()">← ${_t('phq_back','Back')}</button></div>`:''}`;
}
function results(){
  const s=ans.reduce((a,b)=>a+b,0), b=band(s), risk=ans[8]>0;
  $('phq-counter').textContent=''; $('phq-prog').style.width='100%';
  $('phq-body').innerHTML=`<p>${_t('phq_done','Done. Your results are below.')}</p>`;
  const crisis=risk?`<div style="margin-bottom:16px;padding:14px 16px;border:2px solid #ef4444;border-radius:10px;background:var(--bg-alt)">
      <p style="font-weight:800;margin:0 0 6px">❤️ ${_t('phq_crisis_title','You said you have had thoughts of death or of hurting yourself')}</p>
      <p style="margin:0">${_t('phq_crisis','Thank you for answering honestly. These thoughts are a reason to talk to someone today, whatever your total score. If you might act on them, call your local emergency number now. Otherwise, contact a crisis line (988 in the US and Canada, Samaritans 116 123 in the UK and Ireland), your doctor or someone you trust and tell them how you feel. You do not have to deal with this alone.')} <a href="${IASP}" target="_blank" rel="noopener">${_t('phq_crisis_link','Crisis lines by country (IASP)')}</a></p>
    </div>`:'';
  const seg=EDGE.map(([a,z],i)=>`<div style="flex:${z-a};background:${BCOL[i]}${i===b?'':'55'};padding:6px 2px;text-align:center;font-size:.68rem;font-weight:${i===b?800:500};color:#111">${_t('phq_b'+i,BAND[i])}<br>${RANGE[i]}</div>`).join('');
  $('phq-results').innerHTML=`${crisis}
    <div style="text-align:center">
      <p style="color:var(--text-2);margin:0">${_t('phq_score','Your PHQ-9 score')}</p>
      <div style="font-size:2.2rem;font-weight:800;line-height:1.3;color:${BCOL[b]}">${s} / 27</div>
      <div style="font-weight:700;color:${BCOL[b]}">${_t('phq_b'+b,BAND[b])}</div>
    </div>
    <div style="position:relative;margin:16px 0 4px;direction:ltr">
      <div style="display:flex;border-radius:8px;overflow:hidden">${seg}</div>
      <div style="position:absolute;top:-8px;left:calc(${(s+0.5)/28*100}% - 7px);width:0;height:0;border-left:7px solid transparent;border-right:7px solid transparent;border-top:9px solid var(--text)"></div>
    </div>
    <p style="margin-top:12px">${_t('phq_r'+b,R[b])}</p>
    <p style="font-size:.9rem;color:var(--text-2)">${_t('phq_acc','No questionnaire can confirm or rule out depression on its own. In a large 2019 analysis of 58 studies, a score of 10 or more picked up about 9 in 10 people who had major depression, and gave a score below 10 to about 85 in 100 people who did not.')}</p>
    <h3 style="margin-top:16px">${_t('phq_next_title','What you can do next')}</h3>
    <ul>
      <li>${_t('phq_next1','Talk to your family doctor or a mental health professional, especially if your score is 10 or more, or if these problems make work, studies, family life or daily tasks harder.')}</li>
      <li>${_t('phq_next2','Only a professional assessment can tell whether you have depression or whether something else, such as a thyroid problem, anaemia, a medicine or a recent loss, explains how you feel.')}</li>
      <li>${_t('phq_next3','Depression is treatable. Talking therapies, regular activity and, when needed, medication help most people feel better.')}</li>
    </ul>
    ${help()}${notes()}
    <div style="text-align:center;margin-top:20px"><button class="btn btn-secondary" onclick="DepressionTest.reset()">↺ ${_t('btn_try_again','Try Again')}</button></div>`;
  $('phq-results').classList.add('show');
  setTimeout(()=>$('phq-results').scrollIntoView({behavior:'smooth',block:'start'}),60);
}
window.DepressionTest={
  start(){ cur=0; ans=[]; $('phq-results').classList.remove('show'); $('phq-results').innerHTML=''; renderQ(); },
  answer(v){ ans[cur]=v; cur++; if(cur>=9) return results(); renderQ(); },
  back(){ if(cur>0){ cur--; renderQ(); } },
  reset(){ shell(); },
  _band:band
};
document.addEventListener('keydown',e=>{ const b=$('phq-body'); if(!b||!b.querySelector('.question-text')) return; if(e.key>='0'&&e.key<='3'){ e.preventDefault(); DepressionTest.answer(+e.key); } });
document.addEventListener('DOMContentLoaded',shell);
})();
