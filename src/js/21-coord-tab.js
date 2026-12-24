// ==== src/js/21-coord-tab.js：コーデのタブ（マイコーデだけ）・つづけて スキャン・検索の × ====
// ---------- 40a コーデのタブ（U.tab='mix'）。マイコーデ（series:'マイコーデ'）だけ。キャラの名前の チップ（1人だけなら 出さない）→ 一覧 → 1タップで つづけて スキャン ----------
// U.mixSel＝えらんでいる チップ（mcCx().keyOf の キー。''＝ぜんぶ）。ならべかえの 順は 前と同じ 'mc'（Web の 行と まざっていた ときの 順も そのまま 使える）
let MIX_WHO='';
function renderMixTab(el){
  const cx=mcCx(),all=mcOrdered(poolOf('マイコーデ')),kOf=new Map(all.map(x=>[x,cx.keyOf(x)])),q=qWords(U.qs.mix).length,hits=q?all.filter(x=>qHit(x,U.qs.mix)):all;
  const cnt=l=>{const m=new Map();l.forEach(x=>{const k=kOf.get(x);m.set(k,(m.get(k)||0)+1)});return m},n0=cnt(all),n1=cnt(hits);
  if(U.mixSel&&!n0.has(U.mixSel)&&all.length)U.mixSel='';
  const sel=n0.has(U.mixSel)?U.mixSel:'',chips=[...n0.keys()].sort((a,b)=>(a==='e:')-(b==='e:')||n0.get(b)-n0.get(a)).filter(k=>!q||n1.get(k)||k===sel);
  if(q)U.reorder='';const ro=U.reorder==='mc',rows=sel?hits.filter(x=>kOf.get(x)===sel):hits;MIX_WHO=sel.slice(2);
  el.innerHTML=`${!ro&&n0.size>1&&chips.length?`<div class="chchips" id="mcchips" role="group" aria-label="キャラをえらぶ">${chips.map(k=>`<button class="chchip" data-k="${esc(k)}" aria-pressed="${k===sel}">${esc(k.slice(2)||'キャラなし')}<small>${(q?n1:n0).get(k)||0}</small>${k===sel?ic('x'):''}</button>`).join('')}</div>`:''}
    ${rows.length?`<div class="mchead"><small>${ro?'ドラッグでならべかえ':rows.length+'コーデ'}</small><span class="mcact">${q?'':reorderBar('mc',rows.length)}</span></div><div class="rbox ${ro?'reorder':''}" id="mcbox">${grid(rows,'')}</div>`
      :all.length?noHit:'<p class="mcnone">マイコーデはまだありません。右下の＋から作れます</p>'}`;
  if(!rows.length)shown=[];
  if($('mcchips'))$('mcchips').onclick=e=>{const b=e.target.closest('[data-k]');if(!b||Date.now()-(U._noClick||0)<400)return;U.mixSel=b.dataset.k===sel?'':b.dataset.k;U.reorder='';renderMain();scrollTo(0,0)};
  bindReorderBtns(el);
  if(ro)bindReorder($('mcbox'),'.card',n=>shown[+n.dataset.i].key,(keys,moved)=>{saveMove('mc',all.map(x=>x.key),keys,moved);renderMain()});
  else if(!q)bindLongReorder($('mcbox'),'mc')}
function openMixAdd(){const who=MIX_WHO;
  sheet(`<h3>${who?esc(who)+'の コーデを追加':'コーデを追加'}</h3><div class="bacts">
    <button class="bact" id="mixb">${ic('hanger')}<span>コーデを作る<small>パーツを えらんで 組み合わせる</small></span></button>
    <button class="bact" id="addqr">${ic('camera')}<span>画像から追加<small>QR が うつった 画像から</small></span></button></div>
    <div class="row"><button id="mac">とじる</button></div>`,()=>{$('mac').onclick=closeSheet;
    $('mixb').onclick=()=>{closeSheet();openMix({chara:who})};$('addqr').onclick=()=>{closeSheet();openAdd({series:'マイコーデ',chara:who})}})}
// ---------- 40a つづけて スキャン（openScan の 中。QR が 2つ以上の コーデ） ----------
// 大きい QR は いつも 1つだけ（となりの QR を 読ませない）。読ませる順＝全身の順（BODY_ORDER）、カードの QR は さいご。下に T字の ボタン（いまの場所・すんだもの・とぶ）と 大きい［つぎへ］。左右スワイプも同じ
const runRoot=it=>pRoot(partBase(it.part||''));
function runOrder(x,l){const card=new Set(x.cardQrs),o=it=>{if(card.has(it))return 100;const i=BODY_ORDER.indexOf(runRoot(it));return i<0?99:i};return l.map((it,i)=>[it,i]).sort((a,b)=>o(a[0])-o(b[0])||a[1]-b[1]).map(a=>a[0])}
const runRows=l=>{const low=['ボトムス','シューズ'],r=[l.map((q,i)=>i).filter(i=>!low.includes(l[i].root)),...low.map(s=>l.map((q,i)=>i).filter(i=>l[i].root===s))].filter(a=>a.length);return r.flatMap(a=>{const o=[];for(let i=0;i<a.length;i+=3)o.push(a.slice(i,i+3));return o})};
let RUN=null;
const runHtml=(l,pic)=>{const rows=runRows(l);$('zoom').style.setProperty('--rr',rows.length);return `<div class="runrow">${pic?`<button class="scpic" id="scpic" aria-label="画像を大きく・もどす">${pic}</button>`:''}
    <div class="scparts runmap" id="scparts" role="group" aria-label="出す QR">${rows.map(r=>`<div>${r.map(i=>`<button data-q="${i}">${esc(l[i].lbl)}</button>`).join('')}</div>`).join('')}</div></div>
    <button class="runn" id="runn"></button>`};
function bindRun(l,show){const seen=new Set();let at=0;
  const go=n=>{at=n;show(n);$('runc').innerHTML=`<b>${n+1}</b> / ${l.length}　${esc(l[n].lbl)}`;$('scparts').querySelectorAll('button').forEach(b=>b.classList.toggle('done',seen.has(+b.dataset.q)&&+b.dataset.q!==n));
    const end=n===l.length-1;$('runn').innerHTML=end?`${ic('undo')}さいしょから`:`つぎへ<small>${esc(l[n+1].lbl)}</small>${ic('next')}`;$('runn').classList.toggle('end',end)};
  const buzz=()=>{try{navigator.vibrate&&navigator.vibrate(8)}catch(_){}};
  RUN=d=>{if(d>0&&at<l.length-1){seen.add(at);go(at+1);buzz()}else if(d<0&&at>0){go(at-1);seen.delete(at);go(at);buzz()}else{const c=$('runc');c.classList.remove('shake');void c.offsetWidth;c.classList.add('shake')}};
  $('runn').onclick=()=>{if(at<l.length-1)RUN(1);else{seen.clear();go(0);buzz()}};
  $('scparts').onclick=e=>{const b=e.target.closest('[data-q]');if(b){seen.add(at);go(+b.dataset.q)}};
  go(0)}
const runOn=()=>!!RUN&&!!$('runn')&&$('zoom').classList.contains('open');
// ---------- 40a 検索の ×：1文字でも あるときだけ 右はしに。おすと ぜんぶ消えて 一覧も もどる（しぼりこみは のこす）。キーボードは とじない ----------
function bindClear(inp){if(!inp)return;let box=inp.parentNode;
  if(!box.classList.contains('search')){const w=document.createElement('span');w.className='sxw';inp.replaceWith(w);w.appendChild(inp);box=w}
  const b=document.createElement('button');b.type='button';b.className='sx';b.setAttribute('aria-label','検索の文字を消す');b.innerHTML=ic('x');box.appendChild(b);
  const sync=()=>{b.hidden=!inp.value};sync();inp.addEventListener('input',sync);
  b.addEventListener('mousedown',e=>e.preventDefault());   // 入力欄から はなれない（キーボードが とじない）
  b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();inp.value='';inp.dispatchEvent(new Event('input',{bubbles:true}));inp.focus()})}
