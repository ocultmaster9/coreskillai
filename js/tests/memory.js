/* CoreSkillAI — Working Memory Test (Digit Span) */
(function(){
function _t(k,fb){return window.I18n?.t(k)||fb||k;}
// TWO TRIALS PER SPAN LENGTH, like the Wechsler digit span this is modelled on.
// The previous version ended the entire test on the first wrong answer, so a
// single lapse at seven digits recorded a span of six for someone who could
// reliably do nine. `wrong` was declared and never used. Standard practice is
// two sequences at each length, discontinuing only when BOTH fail; the span is
// the longest length with at least one correct recall.
let level=3, correct=0, attempt=0, maxSpan=0, seq=[], phase='idle', mode='fwd';

// No percentile: WAIS norms are not public and our presentation (all digits
// shown for 3 s) differs from the clinical one (read aloud at 1/s). Bands are
// approximate typical ranges from published research (see /digit-span-norms/):
// forward about 6-7 (most 5-9), backward about 4-5.
function label(span){
  if(mode==='bwd'){
    if(span>=8) return{text:_t('rt_r_exceptional','Exceptional')+' 🧠',color:'#6366f1'};
    if(span>=7) return{text:_t('rt_r_superior','Superior'),color:'#8b5cf6'};
    if(span>=6) return{text:_t('rt_r_above','Above Average'),color:'#10b981'};
    if(span>=4) return{text:_t('rt_r_average','Average'),color:'#06b6d4'};
    if(span>=3) return{text:_t('rt_r_below','Below Average'),color:'#f59e0b'};
    return{text:_t('rt_r_practice','Keep Practicing'),color:'#ef4444'};
  }
  if(span>=10) return{text:_t('rt_r_exceptional','Exceptional')+' 🧠',color:'#6366f1'};
  if(span>=9)  return{text:_t('rt_r_superior','Superior'),color:'#8b5cf6'};
  if(span>=8)  return{text:_t('rt_r_above','Above Average'),color:'#10b981'};
  if(span>=7)  return{text:_t('rt_r_average','Average'),color:'#06b6d4'};
  if(span>=6)  return{text:_t('rt_r_below','Below Average'),color:'#f59e0b'};
  return{text:_t('rt_r_practice','Keep Practicing'),color:'#ef4444'};
}
function randSeq(len){return Array.from({length:len},()=>Math.floor(Math.random()*9)+1);}

function render(){
  document.getElementById('test-root').innerHTML=`
  <div class="instruction-card">
    <h3>${_t('mem_how_title','How It Works')}</h3>
    <ul>
      <li>${_t('mem_how1','A sequence of digits will flash on screen.')}</li>
      <li>${_t('mem_how2','When it disappears, type the sequence exactly as shown.')}</li>
      <li>${_t('mem_how3','Each correct answer adds one more digit. You get two tries at each length; the test ends when you miss both.')}</li>
    </ul>
  </div>
  <div class="test-card-ui">
    <div class="test-ui-header">
      <span class="test-ui-title">💭 ${_t('mem_title','Working Memory')}</span>
      <span id="mem-level-badge" class="badge badge-primary">${_t('mem_level',"Level {l} — {n} digits").replace('{l}',1).replace('{n}',3)}</span>
    </div>
    <div class="test-ui-body" id="mem-body">
      <p style="color:var(--text-2);text-align:center">${_t('mem_start_desc','How many digits can you hold in working memory?')}</p>
      <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center">
        <button class="btn btn-primary" id="mem-start" onclick="MemTest.start('fwd')">${_t('mem_mode_fwd','Forward: repeat in the same order')}</button>
        <button class="btn btn-secondary" id="mem-start-bwd" onclick="MemTest.start('bwd')">${_t('mem_mode_bwd','Backward: repeat in reverse order')}</button>
      </div>
    </div>
  </div>
  <div class="results-panel" id="mem-results"></div>`;
}

function showSequence(){
  const body=document.getElementById('mem-body');
  body.innerHTML=`<p style="font-size:.85rem;color:var(--text-2);margin-bottom:12px">${_t('mem_ready','Memorize this sequence:')}</p>
  <div class="memory-display" id="mem-display">${seq.join(' ')}</div>
  <p style="font-size:.78rem;color:var(--text-3);margin-top:8px">${_t('mem_disappears','Disappears in 3 seconds…')}</p>`;
  setTimeout(()=>showInput(),3000);
}

function showInput(){
  const body=document.getElementById('mem-body');
  body.innerHTML=`<p style="font-size:.85rem;color:var(--text-2);margin-bottom:12px">${mode==='bwd'?_t('mem_type_bwd','Type the sequence in reverse order:'):_t('mem_type','Type the sequence:')}</p>
  <input class="memory-input" id="mem-input" type="text" inputmode="numeric" maxlength="${seq.length+2}" placeholder="${'_'.repeat(seq.length)}" autofocus>
  <button class="btn btn-primary" style="margin-top:16px" onclick="MemTest.submit()">${_t('mem_confirm','Confirm')}</button>`;
  setTimeout(()=>document.getElementById('mem-input')?.focus(),50);
  document.getElementById('mem-input')?.addEventListener('keydown',e=>{
    if(e.key==='Enter') MemTest.submit();
  });
}

function showResults(maxSpan){
  const {text,color}=label(maxSpan);
  const bwd=mode==='bwd';
  const p=bwd?Math.min(100,Math.round(maxSpan/8*100)):Math.min(100,Math.round(maxSpan/10*100)); // ring fill only
  const desc = bwd ? (maxSpan>=6 ? _t('mem_res_b_high',"A backward span of {n} digits is well above the typical adult range of about 4 to 5.")
    : maxSpan>=4 ? _t('mem_res_b_mid',"A backward span of {n} digits is within the typical adult range of about 4 to 5.")
    : _t('mem_res_b_low',"A backward span of {n} is below the typical adult range of about 4 to 5. Reversing digits is harder when you are tired or distracted, so try again when rested.")).replace('{n}', maxSpan)
  : (maxSpan>=8
    ? _t('mem_res_high',"A span of {n} digits is impressive. Most adults peak around 7, so you are outperforming the majority.")
    : maxSpan>=6
    ? _t('mem_res_mid',"A span of {n} digits falls in the normal range. Working memory is trainable — daily practice can push it higher.")
    : _t('mem_res_low',"A span of {n} is below the typical range. Working memory varies with fatigue, stress and age. Try again when rested.")
  ).replace('{n}', maxSpan);

  const R=55,circ=2*Math.PI*R;
  document.getElementById('mem-results').innerHTML=`
  <div class="result-score-wrap">
    <div class="score-ring-wrap" style="position:relative">
      <svg class="score-ring-svg" viewBox="0 0 130 130" style="width:130px;height:130px;transform:rotate(-90deg)">
        <circle class="score-ring-bg" cx="65" cy="65" r="55"/>
        <circle class="score-ring-fill" id="mem-ring" cx="65" cy="65" r="55"/>
      </svg>
      <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center">
        <div class="score-ring-num">${maxSpan}</div>
        <div class="score-ring-unit">${_t('mem_digits',"digits")}</div>
      </div>
    </div>
    <div class="result-info">
      <h2>${text}</h2>
      <p class="result-desc">${desc}</p>
      <p style="font-size:.78rem;color:var(--text-3);margin-top:8px">${_t('mem_band_note','These bands are approximate ranges from published research, not norms collected from this test.')}</p>
    </div>
  </div>
  <div class="result-breakdown">
    <div class="breakdown-item"><div class="b-label">${_t('mem_result_label',"Memory Span")}</div><div class="b-val" style="color:var(--primary)">${maxSpan}</div><div class="b-sub">${_t('mem_digits',"digits")}</div></div>
    <div class="breakdown-item"><div class="b-label">${_t('mem_typical',"Typical adult range")}</div><div class="b-val">${bwd?'4–5':'6–7'}</div><div class="b-sub">${bwd?_t('mem_mode_bwd','Backward: repeat in reverse order'):_t('mem_mode_fwd','Forward: repeat in the same order')}</div></div>
    ${bwd?'':`<div class="breakdown-item"><div class="b-label">${_t('mem_normal',"Normal Range")}</div><div class="b-val">5–9</div><div class="b-sub">${_t('mem_millers',"Miller's Law")}</div></div>`}
  </div>
  <div class="share-row">
    <button class="share-btn" id="share-copy" onclick="MemTest.copy()">📋 ${_t('share_copy',"Copy Result")}</button>
    <button class="share-btn" onclick="MemTest.tweet()">𝕏 ${_t('share_tweet',"Share on X")}</button>
  </div>
  <div style="text-align:center;margin-top:20px"><button class="btn btn-secondary" onclick="MemTest.reset()">↺ ${_t('btn_try_again',"Try Again")}</button></div>`;
  document.getElementById('mem-results').classList.add('show');
  window._memResult={span:maxSpan,pct:null,text};

  const ring=document.getElementById('mem-ring');
  ring.style.stroke=color;
  ring.setAttribute('stroke-dasharray',circ);
  ring.setAttribute('stroke-dashoffset',circ);
  setTimeout(()=>{ring.style.transition='stroke-dashoffset 1.2s cubic-bezier(.4,0,.2,1)';ring.setAttribute('stroke-dashoffset',circ*(1-p/100));},100);
}

window.MemTest={
  start(m){
    mode=(m==='bwd')?'bwd':'fwd';
    level=mode==='bwd'?2:3;correct=0;attempt=0;maxSpan=0;phase='show';
    document.getElementById('mem-results')?.classList.remove('show');
    seq=randSeq(level);
    document.getElementById('mem-level-badge').textContent=_t('mem_level',"Level {l} — {n} digits").replace('{l}',correct+1).replace('{n}',level);
    showSequence();
  },
  submit(){
    const val=(document.getElementById('mem-input')?.value||'').replace(/\s/g,'');
    const ans=(mode==='bwd'?seq.slice().reverse():seq).join('');
    const body=document.getElementById('mem-body');
    const badge=document.getElementById('mem-level-badge');
    if(val===ans){
      correct++; maxSpan=Math.max(maxSpan,level); level++; attempt=0;
      body.innerHTML=`<div class="memory-display" style="color:var(--success);font-size:1.5rem">${_t('mem_correct_msg','✓ Correct!')}</div>`;
      badge.textContent=_t('mem_level',"Level {l} — {n} digits").replace('{l}',correct+1).replace('{n}',level);
      setTimeout(()=>{seq=randSeq(level);showSequence();},900);
    } else if(attempt===0){
      // First miss at this length: offer the second sequence before giving up.
      attempt=1;
      body.innerHTML=`<div class="memory-display" style="color:var(--danger);font-size:1.2rem">✗ ${_t('mem_wrong_msg','That was:')} ${ans}</div>
        <p style="font-size:.85rem;color:var(--text-2);margin-top:10px">${_t('mem_second_try','One more sequence of the same length.')}</p>`;
      setTimeout(()=>{seq=randSeq(level);showSequence();},1400);
    } else {
      // Both sequences at this length failed - this is the discontinue rule.
      body.innerHTML=`<div class="memory-display" style="color:var(--danger);font-size:1.2rem">✗ ${_t('mem_wrong_msg','That was:')} ${ans}</div>`;
      setTimeout(()=>showResults(Math.max(mode==='bwd'?1:2,maxSpan)),900);
    }
  },
  reset(){level=3;correct=0;attempt=0;maxSpan=0;mode='fwd';render();},
  copy(){const r=window._memResult;if(!r)return;const t=window.shareText('mem_result_label', r.span+' '+_t('mem_digits','digits'), r.text, r.pct);navigator.clipboard?.writeText(t).then(()=>{const b=document.getElementById('share-copy');b.textContent='✓ '+_t('lbl_copied','Copied!');setTimeout(()=>b.textContent='📋 '+_t('share_copy','Copy Result'),2000);});},
  tweet(){const r=window._memResult;if(!r)return;const t=window.shareText('mem_result_label', r.span+' '+_t('mem_digits','digits'), r.text, r.pct);window.open(`https://twitter.com/intent/tweet?text=${encodeURIComponent(t)}&url=${encodeURIComponent(location.href)}`,'_blank','noopener');}
};

document.addEventListener('DOMContentLoaded',render);
})();
