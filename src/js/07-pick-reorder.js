// ==== src/js/07-pick-reorder.js：えらぶ（まとめて）・長おしで ならべかえ・マイリスト（renderLists） ====
// えらぶ（まとめて出品するカードをえらぶ）
function syncPick(){
  const n=[...U.pick].filter(k=>COORD_BY[k]).length;document.body.classList.toggle('picking',U.picking&&U.tab==='coords');
  $('pkn').textContent=n;
  const l=[...U.pick].map(k=>COORD_BY[k]).filter(Boolean),own=l.filter(c=>c.ownIds.length);
  const B=a=>document.querySelector('#pickbar [data-a="'+a+'"]');
  B('fav').disabled=!n;B('fav').setAttribute('aria-pressed',!!n&&l.every(c=>cstate(c).fav));
  B('own').disabled=!own.length;B('own').setAttribute('aria-pressed',!!own.length&&own.every(owned));
  B('list').disabled=!n;B('more').disabled=!n;
  document.querySelectorAll('#list .gh .pall').forEach(b=>{const l=GV.list.filter(c=>gName(c,GV.group)===b.dataset.g);const al=l.length&&l.every(c=>U.pick.has(c.key));
    b.textContent=al?'ぜんぶ外す':'ぜんぶえらぶ';b.classList.toggle('off',!!al)});
  if($('pkall')){const l=shown;const al=l.length&&l.every(c=>U.pick.has(c.key));$('pkall').textContent=al?'表示中を外す':'表示中をぜんぶ';$('pkall').classList.toggle('off',!!al)}
}
function pickGroup(b){const l=GV.list.filter(c=>gName(c,GV.group)===b.dataset.g);const al=l.every(c=>U.pick.has(c.key));l.forEach(c=>al?U.pick.delete(c.key):U.pick.add(c.key));refresh()}
function endPick(){U.picking=false;U.pick.clear();refresh()}
// 12c：図鑑はカードを長おし（約0.5秒）で「えらぶ」に入る（お気に入り・マイキャラの長おし＝ならべかえ とは別の画面）
function startPick(c){U.picking=true;U.editing=false;if(c)U.pick.add(c.key);refresh()}
function togglePick(){if(U.picking)endPick();else startPick()}
function bindLongPick(box){
  if(!box||box._lp)return;box._lp=1;let tm=0,x0=0,y0=0;
  const stop=()=>{if(tm){clearTimeout(tm);tm=0}};
  const go=card=>{tm=0;if(U._mt||U.picking||U.editing||U.tab!=='coords'||U.ser==='マイキャラ'||U.ser==='マイコーデ')return;const c=shown[+card.dataset.i];if(!c)return;
    box._skip={card,t:Date.now()};try{navigator.vibrate&&navigator.vibrate(12)}catch(_){}startPick(c)};
  // 長おしのあとに来る click（指をはなしたとき）だけを捨てる。つぎのタップはふつうに えらぶ
  box.addEventListener('click',e=>{const k=box._skip;if(!k)return;box._skip=null;if(Date.now()-k.t<1500&&e.target.closest('.card')&&+e.target.closest('.card').dataset.i===+k.card.dataset.i){e.stopPropagation();e.preventDefault()}},true);
  box.addEventListener('touchstart',e=>{const c=e.target.closest('.card');stop();if(e.touches.length>1||!c)return;x0=e.touches[0].clientX;y0=e.touches[0].clientY;tm=setTimeout(()=>go(c),500)},{passive:true});
  box.addEventListener('touchmove',e=>{if(tm&&(e.touches.length>1||Math.hypot(e.touches[0].clientX-x0,e.touches[0].clientY-y0)>8))stop()},{passive:true});
  ['touchend','touchcancel'].forEach(ev=>box.addEventListener(ev,stop,{passive:true}));
  box.addEventListener('mousedown',e=>{const c=e.target.closest('.card');stop();if(!c||e.button)return;x0=e.clientX;y0=e.clientY;tm=setTimeout(()=>go(c),500)});
  box.addEventListener('mousemove',e=>{if(tm&&Math.hypot(e.clientX-x0,e.clientY-y0)>8)stop()});
  box.addEventListener('mouseup',stop);
  box.addEventListener('contextmenu',e=>{if(e.target.closest('.card')&&U.tab==='coords')e.preventDefault()});
}
function groupAll(b){const g=b.dataset.g,l=shown.filter(c=>c.group===g&&c.ownIds.length);const on=!l.every(owned);
  const m={},info={};l.forEach(c=>{c.ownIds.forEach(id=>m[id]=on?Math.max(1,cnt(id)):0);Object.assign(info,ownInfo(c))});setCounts(m,info);toast(on?`${l.length}こを「もってる」にしました`:`${l.length}こを外しました`)}
const coordOf=id=>COORD_BY[linkKey(id)]||COORD_BY[COORD_OF_ITEM[id]];
const listCoords=l=>{const seen=new Set();return (l.items||[]).map(coordOf).filter(c=>c&&!seen.has(c.key)&&seen.add(c.key))};
// フレンドカード（カードのうらのQR＝フレカ）があるコーデ。㉚ 絵だけで入れたカード（QR なし）も、あとから QR を足せるように入れる
const isFriendCard=c=>!!backQrOf(c)||qrs(c).some(q=>hasQr(q)&&partBase(q.part||'')==='カード')||(!!c.addCard&&!qrs(c).length&&c.series!=='マイコーデ');
// お気に入りの並び（この端末に保存）
// 11e ならびかえ：記録の ord（{場所:数}）。v2 では fav は user_cards.fav_order、ほかは extra_json に入る（13b）
// 場所：fav＝お気に入り、my＝マイコーデ、fc＝マイキャラの Webフレンドコード（キーは 'FC:'+行の id）
function rankOf(scope,key){const v=(st(key).ord||{})[scope];return typeof v==='number'&&isFinite(v)?v:null}
function setRank(scope,key,v){setState(key,{ord:{...(st(key).ord||{}),[scope]:+v.toFixed(6)}},true)}
// 順のついたものが先（小さい順）、ついていないものは あとに元の順で
function byRank(scope,l,keyOf,fallback){const ix=new Map(l.map((x,i)=>[x,i]));
  return l.map(x=>[x,rankOf(scope,keyOf(x))]).sort((a,b)=>a[1]!==null&&b[1]!==null?a[1]-b[1]:a[1]!==null?-1:b[1]!==null?1:(fallback?fallback(a[0],b[0]):0)||ix.get(a[0])-ix.get(b[0])).map(x=>x[0])}
// 動かしたあと：となりの2つの間の数を、動かした1つにだけつける（送るのは1つ）。順がまだないもの・すきまがないときは、全部につけなおす
function saveMove(scope,fullKeys,newKeys,moved){
  const need=fullKeys.some(k=>rankOf(scope,k)===null);
  const i=newKeys.indexOf(moved),pk=newKeys[i-1],nk=newKeys[i+1];
  const renumber=()=>{const sub=new Set(newKeys),rest=fullKeys.filter(k=>!sub.has(k));
    // 見えていないもの（しぼりこみ中など）は、元の位置のまま。見えているものの並びだけ入れかえる
    let j=0;const out=fullKeys.map(k=>sub.has(k)?newKeys[j++]:k);out.forEach((k,n)=>{if(rankOf(scope,k)!==n+1)setRank(scope,k,n+1)});return rest};
  if(need){renumber();return}
  const rp=pk!==undefined?rankOf(scope,pk):null,rn=nk!==undefined?rankOf(scope,nk):null;
  let v=rp!==null&&rn!==null?(rp+rn)/2:rp!==null?rp+1:rn!==null?rn-1:1;
  if(rp!==null&&rn!==null&&Math.abs(rn-rp)<1e-5){renumber();return}
  setRank(scope,moved,v)}
function favOrder(){return ls.get('aipri5-favord',[])}
function favOrdered(l){const o=favOrder(),ix=new Map(o.map((k,i)=>[k,i])),f=c=>ix.has(c.key)?ix.get(c.key):1e6;return byRank('fav',l,c=>c.key,(a,b)=>f(a)-f(b))}
// ドラッグで入れかえ（iPhone のホーム画面のように）。並べかえモードのときだけ
function bindReorder(box,sel,keyOf,onDrop){
  if(!box)return;let d=null;
  const items=()=>[...box.querySelectorAll(sel)];
  const end=()=>{document.removeEventListener('pointermove',mv);document.removeEventListener('pointerup',up);document.removeEventListener('pointercancel',up)};
  const mv=e=>{if(!d)return;const dx=e.clientX-d.x,dy=e.clientY-d.y;
    if(!d.on){if(Math.hypot(dx,dy)<6)return;d.on=true;const r=d.el.getBoundingClientRect();d.r=r;
      const g=d.el.cloneNode(true);g.classList.add('rghost');g.style.cssText+=`;position:fixed;left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px;margin:0;z-index:40;pointer-events:none`;
      document.body.appendChild(g);d.g=g;d.el.classList.add('rhole');box.classList.add('dragging')}
    e.preventDefault();d.g.style.transform=`translate(${dx}px,${dy}px) scale(1.08)`;
    if(e.clientY<90)scrollBy(0,-14);else if(e.clientY>innerHeight-130)scrollBy(0,14);
    const o=document.elementFromPoint(e.clientX,e.clientY),t=o&&o.closest(sel);
    if(t&&t!==d.el&&box.contains(t)){const l=items();if(l.indexOf(d.el)<l.indexOf(t))t.after(d.el);else t.before(d.el)}};
  const up=()=>{end();if(!d)return;const x=d;d=null;if(!x.on)return;
    x.g.remove();x.el.classList.remove('rhole');box.classList.remove('dragging');U._noClick=Date.now();
    const keys=items().map(keyOf);if(keys.join('|')!==x.before)onDrop(keys,keyOf(x.el))};
  box.addEventListener('pointerdown',e=>{const el=e.target.closest(sel);if(!el||!box.contains(el)||e.button>0)return;
    d={el,x:e.clientX,y:e.clientY,on:false,before:items().map(keyOf).join('|')};
    document.addEventListener('pointermove',mv,{passive:false});document.addEventListener('pointerup',up);document.addEventListener('pointercancel',up)});
}
// 長おしで並べかえモードに入る（お気に入り・マイコーデ）。マイキャラの Webフレンドコードは長おし＝なおす なので、ボタンだけ
function bindLongReorder(box,scope,alt){
  if(!box)return;let tm=0,x0=0,y0=0;
  const stop=()=>{if(tm){clearTimeout(tm);tm=0}};
  box.addEventListener('touchstart',e=>{const c=e.target.closest('.card');if(e.touches.length>1){stop();return}if(!c||U.reorder)return;x0=e.touches[0].clientX;y0=e.touches[0].clientY;
    stop();tm=setTimeout(()=>{tm=0;if(U._mt)return;U._noClick=Date.now()+600;if(alt&&alt(c))return;U.reorder=scope;try{navigator.vibrate&&navigator.vibrate(12)}catch(_){}renderMain()},550)},{passive:true});
  box.addEventListener('touchmove',e=>{if(tm&&(e.touches.length>1||Math.hypot(e.touches[0].clientX-x0,e.touches[0].clientY-y0)>8))stop()},{passive:true});
  ['touchend','touchcancel'].forEach(ev=>box.addEventListener(ev,stop,{passive:true}));
  box.addEventListener('contextmenu',e=>{if(e.target.closest('.card'))e.preventDefault()});
}
const reorderBar=(scope,n,label)=>n>1?`<button class="fbtn rbtn" data-reorder="${scope}" aria-pressed="${U.reorder===scope}">${ic('sort')}${U.reorder===scope?'おわり':label||'ならべかえ'}</button>`:'';
function bindReorderBtns(el){el.querySelectorAll('[data-reorder]').forEach(b=>b.onclick=()=>{const k=b.dataset.reorder;U.reorder=U.reorder===k?'':k;renderMain()})}
function renderLists(el){
  if(U.openList&&S.lists[U.openList]){
    const l=S.lists[U.openList],cs=listCoords(l);
    el.innerHTML=`<div class="lhead"><button class="icon-btn" id="lback" aria-label="リスト一覧へ">${ic('back')}</button><h2>${esc(l.name)}</h2>
      <button class="icon-btn" id="ledit" aria-label="リストを編集">${ic('more')}</button></div>
      ${cs.length?grid(cs,''):`<div class="empty"><b>まだ何も入っていません</b>コーデの画面で「リスト」を押すと追加できます。</div>`}`;
    $('lback').onclick=()=>{U.openList=null;refresh()};$('ledit').onclick=()=>editList(U.openList);
    return;
  }
  U.openList=null;
  const rows=Object.entries(S.lists).sort((a,b)=>(a[1].created||0)-(b[1].created||0));
  el.innerHTML=`<div class="lhead"><button class="icon-btn" id="lfav" aria-label="お気に入りへ">${ic('back')}</button><h2>マイリスト</h2></div><div class="lists">${rows.map(([id,l])=>{const cs=listCoords(l);
      return `<button class="lrow" data-id="${esc(id)}"><div class="stack">${[0,1,2].map(k=>cs[k]&&(coordImg(cs[k])||pendingArt(cs[k]))?picTag(cs[k],''):'<span></span>').join('')}</div>
        <div><div class="t">${esc(l.name)}</div><div class="c">${cs.length}こ</div></div><span class="ldel" data-del="${esc(id)}" role="button" aria-label="へんしゅう・消す">${ic('more')}</span></button>`}).join('')}
    <button class="ghost" id="newl">${ic('plus')}新しいリストをつくる</button></div>
    ${rows.length?'':'<p class="hint" style="text-align:center;margin-top:16px">「今日やる」「ゆずのお気に入り」のように、<br>好きな名前でいくつでも作れます。</p>'}`;
  el.querySelectorAll('.lrow').forEach(b=>b.onclick=e=>{if(e.target.closest('.ldel')){editList(b.dataset.id);return}U.openList=b.dataset.id;scrollTo(0,0);refresh()});
  $('lfav').onclick=()=>{U.tab='fav';scrollTo(0,0);refresh()};
  $('newl').onclick=()=>newList();
}
