/* CoreSkillAI — Color Vision Test (Hue Arrangement) */
(function(){
function _t(k,fb){return window.I18n?.t(k)||fb||k;}
// Farnsworth-Munsell style hue arrangement test
// 4 rows, each row has 2 fixed anchors + 8 moveable chips to sort.
// Colours: OKLCH, constant lightness 0.72, hue in 9 equal steps between the anchors
// (red 25, yellow 100, green 150, blue 255, red 385), chroma min(0.16, 95% of sRGB max),
// so each anchor is the true end of its row's gradient and lightness gives no cue.

const ROWS=[
  {from:'red',   to:'yellow', anchors:['#f97770','#baa61d'], hues:['#f87a5f','#f67e4e','#f2823b','#ed8724','#e38f1d','#d9951d','#cf9b1d','#c5a11d']},
  {from:'yellow',to:'green',  anchors:['#baa61d','#4ac06c'], hues:['#b2a91d','#a9ad1e','#9fb01e','#94b32b','#88b63a','#7bb947','#6cbc54','#5cbe60']},
  {from:'green', to:'blue',   anchors:['#4ac06c','#64a7fb'], hues:['#23c186','#23bf9d','#23bdae','#23bbbd','#22b9cb','#22b6da','#22b3ec','#3cadfb']},
  {from:'blue',  to:'red',    anchors:['#64a7fb','#f97770'], hues:['#829ffb','#9a97fb','#b28cfa','#c784eb','#d87dd8','#e678c1','#f075a8','#f7758c']},
];

let rowOrder=[]; // user's current arrangement per row (copy of hues)
let dragSrc=null, dragRow=null, touchStartX=0, touchStartY=0;
let scores=[]; // error score per row

function shuffle(a){const b=[...a];for(let i=b.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[b[i],b[j]]=[b[j],b[i]];}return b;}

function rowErrorScore(arr, correct){
  // Total error = sum of |position difference| for each hue
  let err=0;
  arr.forEach((h,i)=>{
    const ci=correct.indexOf(h);
    err+=Math.abs(i-ci);
  });
  return err;
}

function totalErrorPct(totalErr){
  // 0 error = perfect (100th percentile), max ~112 (all rows wrong)
  // Map error to percentile: 0=100, 8=90, 16=75, 24=60, 32=50, 48=30, 64=15, 80=5, 96+=1
  const pts=[[0,100],[4,96],[8,90],[12,82],[18,72],[24,60],[32,50],[40,38],[50,28],[64,15],[80,5],[96,1]];
  for(let i=0;i<pts.length-1;i++){
    const [e1,p1]=pts[i],[e2,p2]=pts[i+1];
    if(totalErr<=e2){
      const t=(totalErr-e1)/(e2-e1);
      return Math.round(p1+(p2-p1)*t);
    }
  }
  return 1;
}

function label(err){
  if(err===0)  return{text:_t('cv_perfect','Perfect colour vision')+' 🌈',color:'#6366f1'};
  if(err<=8)   return{text:_t('cv_q_excellent','Excellent'),color:'#8b5cf6'};
  if(err<=18)  return{text:_t('cv_q_good','Good'),color:'#10b981'};
  if(err<=32)  return{text:_t('cv_q_average','Average'),color:'#06b6d4'};
  if(err<=50)  return{text:_t('cv_minor','Minor deficiency'),color:'#f59e0b'};
  return{text:_t('cv_significant','Significant deficiency'),color:'#ef4444'};
}

// The four row captions were hardcoded English and showed as "Red → Yellow" on
// every localised page. Build them from the colour words the Stroop test already
// translates into all 43 markets.
function rowLabel(r){ return _t('color_'+r.from, r.from) + ' → ' + _t('color_'+r.to, r.to); }

function buildRow(ri){
  const row=ROWS[ri];
  const chips=rowOrder[ri].map((h,ci)=>`
    <div class="hue-chip" draggable="true"
      data-row="${ri}" data-i="${ci}" data-color="${h}"
      style="background:${h}"
      title="${h}"></div>`).join('');
  return `
  <div style="margin-bottom:20px">
    <p style="font-size:.78rem;color:var(--text-3);margin-bottom:8px">${rowLabel(row)}</p>
    <div class="hue-row">
      <div class="hue-anchor" style="background:${row.anchors[0]}" title="Anchor"></div>
      <div class="hue-chips" id="chips-${ri}">${chips}</div>
      <div class="hue-anchor" style="background:${row.anchors[1]}" title="Anchor"></div>
    </div>
  </div>`;
}

function renderShell(){
  ROWS.forEach((_,ri)=>{ rowOrder[ri]=shuffle(ROWS[ri].hues); });
  document.getElementById('test-root').innerHTML=`
  <div class="instruction-card">
    <h3>${_t('cv_how_title',"How It Works")}</h3>
    <ul>
      <li>${_t('cv_how1',"Each row shows colors between two fixed anchors.")}</li>
      <li>${_t('cv_how_drag',"Drag the coloured chips to arrange them in smooth hue order from left to right.")}</li>
      <li>${_t('cv_how3',"4 rows in total. A perfect arrangement means perfect colour vision.")}</li>
    </ul>
  </div>
  <div class="test-card-ui">
    <div class="test-ui-header">
      <span class="test-ui-title">🌈 ${_t('cv_title',"Color Vision Test")}</span>
      <span class="badge badge-primary">${_t('cv_badge_drag',"Drag to sort")}</span>
    </div>
    <div class="test-ui-body" style="flex-direction:column;align-items:flex-start;gap:8px" id="cv-body">
      <div id="cv-rows">${ROWS.map((_,ri)=>buildRow(ri)).join('')}</div>
      <button class="btn btn-primary" style="margin-top:16px;align-self:center" onclick="CVTest.submit()">${_t('cv_submit',"Check My Results")}</button>
    </div>
  </div>
  <div class="results-panel" id="cv-results"></div>`;
  initDrag();
}

function initDrag(){
  document.querySelectorAll('.hue-chip').forEach(chip=>{
    chip.addEventListener('dragstart',e=>{
      dragSrc=chip;
      dragRow=parseInt(chip.dataset.row);
      e.dataTransfer.effectAllowed='move';
      setTimeout(()=>chip.classList.add('dragging'),0);
    });
    chip.addEventListener('dragend',()=>chip.classList.remove('dragging'));
    chip.addEventListener('dragover',e=>{e.preventDefault();e.dataTransfer.dropEffect='move';});
    chip.addEventListener('drop',e=>{
      e.preventDefault();
      if(!dragSrc||dragSrc===chip) return;
      const ri=parseInt(chip.dataset.row);
      if(ri!==dragRow) return;
      const si=parseInt(dragSrc.dataset.i), di=parseInt(chip.dataset.i);
      const arr=rowOrder[ri];
      [arr[si],arr[di]]=[arr[di],arr[si]];
      const row=document.getElementById(`chips-${ri}`);
      row.innerHTML=rowOrder[ri].map((h,ci)=>`
        <div class="hue-chip" draggable="true" data-row="${ri}" data-i="${ci}" data-color="${h}"
          style="background:${h}" title="${h}"></div>`).join('');
      initDrag();
    });
    // touch
    chip.addEventListener('touchstart',e=>{dragSrc=chip;dragRow=parseInt(chip.dataset.row);touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;},{passive:true});
    chip.addEventListener('touchend',e=>{
      const x=e.changedTouches[0].clientX,y=e.changedTouches[0].clientY;
      const target=document.elementFromPoint(x,y);
      const tc=target?.closest('.hue-chip');
      if(tc&&tc!==dragSrc&&parseInt(tc.dataset.row)===dragRow){
        const ri=dragRow,si=parseInt(dragSrc.dataset.i),di=parseInt(tc.dataset.i);
        const arr=rowOrder[ri];[arr[si],arr[di]]=[arr[di],arr[si]];
        const row=document.getElementById(`chips-${ri}`);
        row.innerHTML=rowOrder[ri].map((h,ci)=>`<div class="hue-chip" draggable="true" data-row="${ri}" data-i="${ci}" data-color="${h}" style="background:${h}"></div>`).join('');
        initDrag();
      }
    },{passive:true});
  });
}

function showResults(){
  const totalErr=scores.reduce((a,b)=>a+b,0);
  const p=totalErrorPct(totalErr);
  const {text,color}=label(totalErr);
  const circ=2*Math.PI*55;
  const breakdown=scores.map((s,i)=>`<div class="breakdown-item"><div class="b-label">${_t('color_'+ROWS[i].from, ROWS[i].from)}</div><div class="b-val" style="color:${s===0?'var(--success)':s<=8?'var(--primary)':'var(--warning)'}">${s===0?_t('cv_perfect','Perfect'):s<=4?_t('cv_q_excellent','Excellent'):s<=12?_t('cv_q_good','Good'):_t('cv_q_weak','Poor')}</div><div class="b-sub">${_t('cv_errors','errors')}: ${s}</div></div>`).join('');
  document.getElementById('cv-results').innerHTML=`
  <div class="result-score-wrap">
    <div class="score-ring-wrap" style="position:relative">
      <svg class="score-ring-svg" viewBox="0 0 130 130" style="width:130px;height:130px;transform:rotate(-90deg)">
        <circle class="score-ring-bg" cx="65" cy="65" r="55"/>
        <circle class="score-ring-fill" id="cv-ring" cx="65" cy="65" r="55"/>
      </svg>
      <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center">
        <div class="score-ring-num">${p}</div><div class="score-ring-unit">${_t('label_percentile',"Percentile")}</div>
      </div>
    </div>
    <div class="result-info">
      <h2>${text}</h2>
      <p class="result-desc">${totalErr===0?_t('cv_res_high',"Perfect score. Your colour discrimination is exceptional — every chip placed in exact order."):totalErr<=18?_t('cv_res_mid',"Your colour vision is well above average. Small errors are common even in people with clinically normal vision."):_t('cv_res_low',"Some difficulty with hue discrimination was detected. About 8% of men and 0.5% of women have some form of colour vision deficiency.")}</p>
      <div class="result-percentile" style="background:${color}22;color:${color}">${_t('percentile_prefix',"Better than")} ${p}% ${_t('percentile_suffix',"of people")}</div>
    </div>
  </div>
  <div class="bell-curve-wrap"><canvas id="cv-bell" style="width:100%;display:block"></canvas></div>
  <div class="result-breakdown">${breakdown}</div>
  <p style="font-size:.75rem;color:var(--text-3);margin-top:8px;text-align:center">${_t('cv_note',"Note: This test is for informational purposes only. For clinical color vision assessment, consult an optometrist.")}</p>
  <div class="share-row">
    <button class="share-btn" id="share-copy" onclick="CVTest.copy()">📋 ${_t('share_copy',"Copy Result")}</button>
    <button class="share-btn" onclick="CVTest.tweet()">𝕏 ${_t('share_tweet',"Share on X")}</button>
  </div>
  <div style="text-align:center;margin-top:20px"><button class="btn btn-secondary" onclick="CVTest.reset()">↺ ${_t('btn_try_again',"Try Again")}</button></div>`;
  document.getElementById('cv-results').classList.add('show');
  window._cvResult={totalErr,pct:p,text};
  const ring=document.getElementById('cv-ring');
  ring.style.stroke=color;ring.setAttribute('stroke-dasharray',circ);ring.setAttribute('stroke-dashoffset',circ);
  setTimeout(()=>{ring.style.transition='stroke-dashoffset 1.2s cubic-bezier(.4,0,.2,1)';ring.setAttribute('stroke-dashoffset',circ*(1-p/100));},100);
  requestAnimationFrame(()=>window.drawBellCurve?.('cv-bell',p,color));
}

window.CVTest={
  submit(){
    scores=ROWS.map((row,ri)=>rowErrorScore(rowOrder[ri],row.hues));
    showResults();
  },
  reset(){dragSrc=null;dragRow=null;scores=[];renderShell();},
  copy(){const r=window._cvResult;if(!r)return;const t=window.shareText('cv_result_label', null, r.text, r.pct);navigator.clipboard?.writeText(t);},
  tweet(){const r=window._cvResult;if(!r)return;const t=window.shareText('cv_result_label', null, r.text, r.pct);window.open(`https://twitter.com/intent/tweet?text=${encodeURIComponent(t)}&url=${encodeURIComponent(location.href)}`,'_blank','noopener');}
};
document.addEventListener('DOMContentLoaded',renderShell);
})();
