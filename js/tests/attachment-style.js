/* CoreSkillAI - Attachment Style Test.
 *
 * METHOD
 *  - 24 original statements about close relationships, 12 for each of the two
 *    dimensions that underlie adult attachment in self-report research
 *    (Brennan, Clark & Shaver 1998; Fraley, Waller & Brennan 2000):
 *    attachment ANXIETY (fear of rejection and abandonment, need for
 *    reassurance) and attachment AVOIDANCE (discomfort with closeness and
 *    depending on others). Seven items are reverse-keyed (3 anxiety, 4 avoidance).
 *    The items are written for this site; they are NOT the ECR / ECR-R items.
 *  - 5-point agreement scale. Score per dimension = mean (reverse items 6-x)
 *    -> 0-100 %.
 *  - Style = quadrant of Bartholomew & Horowitz (1991), high = above 50 %:
 *    secure (low/low), anxious (high anxiety, low avoidance), avoidant
 *    (low anxiety, high avoidance), fearful-avoidant (high/high).
 *    Because attachment is dimensional (Fraley, Hudson, Heffernan & Segal
 *    2015), both scores are shown and results within 8 points of the split
 *    are flagged as close to another style.
 */
(function(){
function _t(k,fb){return window.I18n?.t(k)||fb||k;}
const $=id=>document.getElementById(id);
// [key, dimension, reverse, English]
const ITEMS=[
 ['att_q1','A',0,'I worry that my partner does not care about me as much as I care about them.'],
 ['att_q2','V',0,'I prefer not to show a partner how I feel deep down.'],
 ['att_q3','A',0,'I often worry that my partner will leave me.'],
 ['att_q4','V',1,'I find it easy to depend on a partner.'],
 ['att_q5','A',0,'When my partner is away, I worry that they might lose interest in me.'],
 ['att_q6','V',0,'I get uncomfortable when a partner wants to be very close.'],
 ['att_q7','A',1,'I rarely worry about being abandoned.'],
 ['att_q8','V',0,'I would rather handle problems on my own than lean on a partner.'],
 ['att_q9','A',0,'I need a lot of reassurance that I am loved.'],
 ['att_q10','V',1,'I feel comfortable sharing my private thoughts and feelings with a partner.'],
 ['att_q11','A',0,'If my partner does not reply to a message quickly, I start to feel anxious.'],
 ['att_q12','V',0,'I pull away when a relationship starts to feel too serious.'],
 ['att_q13','A',0,'I fear that once someone really gets to know me, they will not like who I am.'],
 ['att_q14','V',1,'I turn to my partner for comfort when I am upset.'],
 ['att_q15','A',0,'I get upset when my partner is not there for me when I need them.'],
 ['att_q16','V',0,'I value my independence more than closeness in a relationship.'],
 ['att_q17','A',1,'I feel secure that my partner will stay with me.'],
 ['att_q18','V',0,'It is hard for me to let a partner see that I need them.'],
 ['att_q19','A',0,'I sometimes feel that I have to prove my love to keep my partner interested.'],
 ['att_q20','V',1,'Being emotionally close to a partner feels natural to me.'],
 ['att_q21','A',0,'My mood depends a lot on how my partner is treating me.'],
 ['att_q22','V',0,'When a partner wants to talk about feelings, I tend to change the subject.'],
 ['att_q23','A',1,'I do not often worry that my partner will find someone better.'],
 ['att_q24','V',0,'I keep part of myself private, even from the people I am closest to.'],
];
const STYLES=['S','A','V','F'];
const COL={S:'#22c55e',A:'#f59e0b',V:'#6366f1',F:'#ec4899'};
const NAME={S:'Secure',A:'Anxious',V:'Avoidant',F:'Fearful-avoidant'};
const DESC={
 S:'You are comfortable with closeness and with depending on a partner, and you do not worry much about being rejected. You can ask for support and give it.',
 A:'You want a lot of closeness and can worry about whether your partner really loves you or will stay. You may look for reassurance and react strongly to signs of distance.',
 V:'You value independence and can feel uneasy when a partner wants a lot of closeness. You tend to handle stress on your own and keep some feelings to yourself.',
 F:'You want closeness but also fear getting hurt, so you may move towards a partner and then pull back. Both worry about rejection and discomfort with intimacy are high.'
};
const TIP={
 S:'Keep doing what works: say what you need, listen and repair after arguments. Your steadiness can help a less secure partner feel safe.',
 A:'Try to notice the worry before you act on it. Tell your partner what you need in calm words, and build a life with friends and interests outside the relationship.',
 V:'Practise sharing one small feeling or need at a time. Let your partner know that you need space without it meaning that you care less.',
 F:'Go slowly and choose partners who are consistent. Naming your fears out loud helps, and a therapist can be very useful for this pattern.'
};
const DIMN={A:'Attachment anxiety',V:'Attachment avoidance'};
const DIMD={A:'How much you worry about rejection, abandonment and whether you are loved.',
            V:'How uncomfortable you are with closeness and with depending on a partner.'};

let cur=0, ans=[], last=null;
const LK=['','Strongly\nDisagree','Disagree','Neutral','Agree','Strongly\nAgree'];
const lk=n=>_t('likert_'+n,LK[n]);
function shell(){
  $('test-root').innerHTML=`
  <div class="instruction-card">
    <h3>${_t('att_how_title','How It Works')}</h3>
    <ul>
      <li>${_t('att_how1','24 short statements about how you feel in close relationships. Rate how true each one is for you.')}</li>
      <li>${_t('att_how2','Think about how you usually feel with romantic partners. If you are single, answer for your past relationships in general.')}</li>
      <li>${_t('att_how3','You get a score for attachment anxiety and avoidance, your attachment style and practical tips. Takes about 4 minutes.')}</li>
    </ul>
  </div>
  <div class="test-card-ui">
    <div class="test-ui-header"><span class="test-ui-title">${_t('att_title','Attachment Style Test')}</span><span id="att-counter" class="q-counter"></span></div>
    <div class="test-ui-body" id="att-body">
      <p style="color:var(--text-2)">${_t('att_start_desc','Find out whether your attachment style is secure, anxious, avoidant or fearful-avoidant, with a score for both attachment dimensions.')}</p>
      <button class="btn btn-primary" onclick="AttachmentTest.start()">${_t('btn_start_test','Start Test')}</button>
    </div>
    <div style="padding:12px 24px;border-top:1px solid var(--border)"><div class="q-progress-bar"><div class="q-progress-fill" id="att-prog" style="width:0%"></div></div></div>
  </div>
  <div class="results-panel" id="att-results"></div>`;
}
function renderQ(){
  const it=ITEMS[cur];
  $('att-counter').textContent=`${cur+1} / ${ITEMS.length}`;
  $('att-prog').style.width=`${cur/ITEMS.length*100}%`;
  const btns=[1,2,3,4,5].map(n=>`<button class="likert-btn${ans[cur]===n?' selected':''}" onclick="AttachmentTest.answer(${n})"><span class="likert-num">${n}</span><span class="likert-label">${lk(n).replace('\n','<br>')}</span></button>`).join('');
  $('att-body').innerHTML=`
    <p class="question-text">${_t(it[0],it[3])}</p>
    <div class="likert">${btns}</div>
    <p class="likert-scale-note">1 = ${lk(1).replace('\n',' ')} · 5 = ${lk(5).replace('\n',' ')}</p>
    ${cur>0?`<div style="text-align:center;margin-top:10px"><button class="btn btn-secondary" style="padding:6px 14px;font-size:.85rem" onclick="AttachmentTest.back()">← ${_t('att_back','Back')}</button></div>`:''}`;
}
function score(a){
  const sum={A:0,V:0}, n={A:0,V:0};
  ITEMS.forEach((it,i)=>{ const v=a[i]||3; sum[it[1]]+= it[2]?6-v:v; n[it[1]]++; });
  const anx=Math.round((sum.A/n.A-1)/4*100), avo=Math.round((sum.V/n.V-1)/4*100);
  const style= anx<=50 ? (avo<=50?'S':'V') : (avo<=50?'A':'F');
  const near= Math.abs(anx-50)<=8 || Math.abs(avo-50)<=8;
  return {anx, avo, style, near};
}
const nm=s=>_t('att_n'+s,NAME[s]);
function results(){
  const r=score(ans); last=r;
  $('att-counter').textContent=''; $('att-prog').style.width='100%';
  $('att-body').innerHTML=`<p>${_t('att_done','Done. Your results are below.')}</p>`;
  const bar=(d,v)=>`<div class="trait-bar-item"><div class="trait-bar-top"><span class="trait-name">${_t('att_dim'+d,DIMN[d])}</span><span class="trait-pct">${v}%</span></div>
      <div class="trait-bar-track"><div class="trait-bar-fill" style="width:${v}%;background:${d==='A'?COL.A:COL.V}"></div></div>
      <p style="font-size:.85rem;color:var(--text-2);margin-top:6px">${_t('att_dimd'+d,DIMD[d])}</p></div>`;
  // 2D map: x = avoidance, y = anxiety (high at top)
  const cell=(s,x,y)=>`<div style="position:absolute;left:${x}%;top:${y}%;width:50%;height:50%;display:flex;align-items:center;justify-content:center;font-size:.78rem;font-weight:${s===r.style?800:500};color:${s===r.style?COL[s]:'var(--text-2)'};background:${s===r.style?COL[s]+'22':'transparent'}">${nm(s)}</div>`;
  const map=`<div style="position:relative;max-width:320px;aspect-ratio:1;margin:16px auto 4px;border:1px solid var(--border);border-radius:10px;overflow:hidden">
      ${cell('A',0,0)}${cell('F',50,0)}${cell('S',0,50)}${cell('V',50,50)}
      <div style="position:absolute;left:50%;top:0;bottom:0;border-left:1px dashed var(--border)"></div>
      <div style="position:absolute;top:50%;left:0;right:0;border-top:1px dashed var(--border)"></div>
      <div style="position:absolute;left:calc(${r.avo}% - 8px);top:calc(${100-r.anx}% - 8px);width:16px;height:16px;border-radius:50%;background:${COL[r.style]};border:2px solid #fff;box-shadow:0 0 0 1px ${COL[r.style]}"></div>
    </div>
    <p style="text-align:center;font-size:.75rem;color:var(--text-2);margin:0">${_t('att_map_note','Across: avoidance · Up: anxiety')}</p>`;
  $('att-results').innerHTML=`
    <div style="text-align:center">
      <p style="color:var(--text-2);margin:0">${_t('att_your_style','Your attachment style')}</p>
      <div style="font-size:1.9rem;font-weight:800;line-height:1.35;color:${COL[r.style]}">${nm(r.style)}</div>
    </div>
    <p style="margin-top:10px">${_t('att_d'+r.style,DESC[r.style])}</p>
    ${map}
    <div class="trait-bars" style="margin-top:14px">${bar('A',r.anx)}${bar('V',r.avo)}</div>
    <p style="font-size:.9rem;margin-top:10px">💡 ${_t('att_tip'+r.style,TIP[r.style])}</p>
    ${r.near?`<p style="margin-top:14px;padding:10px 14px;border-left:3px solid var(--primary);background:var(--bg-alt);border-radius:8px;font-size:.9rem">${_t('att_near','At least one of your scores is close to the middle, so you also share features of a neighbouring style. Attachment works more like two sliding scales than four boxes.')}</p>`:''}
    <p style="font-size:.8rem;color:var(--text-2);margin-top:14px">${_t('att_disclaimer','This test is for self-reflection and education. It is not a diagnosis or a clinical assessment. The statements were written for this site and are based on the two-dimension model of adult attachment used in research.')}</p>
    <div class="share-row" style="margin-top:8px"><button class="share-btn" onclick="AttachmentTest.copy()">📋 ${_t('share_copy','Copy Result')}</button></div>
    <div style="text-align:center;margin-top:20px"><button class="btn btn-secondary" onclick="AttachmentTest.reset()">↺ ${_t('btn_try_again','Try Again')}</button></div>`;
  $('att-results').classList.add('show');
  setTimeout(()=>$('att-results').scrollIntoView({behavior:'smooth',block:'start'}),60);
}
window.AttachmentTest={
  start(){ cur=0; ans=[]; $('att-results').classList.remove('show'); $('att-results').innerHTML=''; renderQ(); },
  answer(v){ ans[cur]=v; cur++; if(cur>=ITEMS.length) return results(); renderQ(); },
  back(){ if(cur>0){ cur--; renderQ(); } },
  reset(){ last=null; shell(); },
  copy(){ if(!last) return; navigator.clipboard?.writeText(_t('att_your_style','Your attachment style')+': '+nm(last.style)+' | '+_t('att_dimA',DIMN.A)+' '+last.anx+'%, '+_t('att_dimV',DIMN.V)+' '+last.avo+'% | coreskillai.com/tests/attachment-style/'); },
  _score:score, _items:ITEMS
};
document.addEventListener('keydown',e=>{ const b=$('att-body'); if(!b||!b.querySelector('.likert')) return; const n=+e.key; if(n>=1&&n<=5){ e.preventDefault(); AttachmentTest.answer(n); } });
document.addEventListener('DOMContentLoaded',shell);
})();
