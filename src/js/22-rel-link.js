// ==== src/js/22-rel-link.js：手でつなぐ 関連カード（relLinks・saveRel・えらぶシート openRelPick） ====
// ---------- 41a 記録は 片方のカードの S.items[キー].rel（あいての キーの 配列）だけ。出すときは 両方から さがす（片方だけ つながった 形に ならない） ----------
// キー：図鑑・マイコーデは c.key、Webフレンドコードは 'FC:'＋行の id。ごみ箱に ある あいては 出ないだけで、もどすと また 出る
function relLinks(k){const out=new Set(),put=x=>{x=linkKey(x);if(x&&x!==k)out.add(x)};
  Object.entries(S.items).forEach(([o,it])=>{if(!it.rel)return;if(linkKey(o)===k)it.rel.forEach(put);else if(it.rel.some(x=>linkKey(x)===k))put(o)});return out}
function saveRel(k,add,del){const gone=new Set(del);
  Object.entries(S.items).forEach(([o,it])=>{if(!it.rel)return;const me=linkKey(o)===k,l=it.rel.filter(x=>me?!gone.has(linkKey(x)):!(gone.has(linkKey(o))&&linkKey(x)===k));if(l.length!==it.rel.length)setState(o,{rel:l})});
  const now=relLinks(k),nw=add.filter(x=>!now.has(x));if(nw.length)setState(k,{rel:[...(st(k).rel||[]),...nw]})}
// カードの 絵の 一覧（すこしずつ 足す）。返すのは 見はり（stop する）
function pickFill(box,l,cell){const k=mixCols();let n=Math.min(Math.max(48,k*12),l.length),io=null;
  box.style.setProperty('--mc',k);box.classList.toggle('dense',k>=6);box.scrollTop=0;box.innerHTML=l.slice(0,n).map(cell).join('')||'<p class="hint mpnone">見つかりませんでした</p>';
  if(n<l.length){box.insertAdjacentHTML('beforeend','<i class="mpmore"></i>');const mk=box.querySelector('.mpmore');
    io=lazyMore(mk,box,'600px 0px',()=>{const to=Math.min(n+60,l.length);mk.insertAdjacentHTML('beforebegin',l.slice(n,to).map((x,i)=>cell(x,n+i)).join(''));n=to;return n<l.length})}
  return io}
const REL_KINDS=[['','ぜんぶ'],['web','Web'],['mix','コーデ'],['dex','図鑑']];
// えらぶシート：つないであるもの → Web → コーデ → 図鑑 の順。おすと 印（もう一度で 外れる）、［つなぐ］で まとめて 保存。自動で 出ているカードは うすく（えらばなくて よい）
function openRelPick(c){
  const was=relLinks(c.key),want=new Set(was),auto=new Set(relatedOf(c).map(x=>x.key).filter(k=>!was.has(k))),kind=x=>x._fc?'web':x.series==='マイコーデ'?'mix':'dex';
  const src=allRelPool(true).filter(x=>x.key!==c.key&&(!x.loose||was.has(x.key))),of=k=>src.filter(x=>kind(x)===k&&!was.has(x.key));
  const pool=[...src.filter(x=>was.has(x.key)),...mcOrdered(of('web')),...mcOrdered(of('mix')),...of('dex')],kinds=REL_KINDS.filter(([k])=>!k||pool.some(x=>kind(x)===k));
  let q='',seg='',l=[],io=null;const stop=()=>{if(io){io.stop();io=null}};
  const cell=(x,i)=>{const on=want.has(x.key),au=auto.has(x.key),nm=nameOf(x)||x.name||'名前なし',sub=au?'もう出ています':x._fc?(x.chara||'Web'):x.chara||grpTag(x);
    return `<button class="mpi rpi${on?' on':''}${au?' auto':''}" data-i="${i}" aria-pressed="${on}" aria-label="${esc(nm+'・'+sub)}" style="${cvar(x.chara)}"><i class="rpck">${ic('check')}</i>${relPic(x)}<b>${esc(nm)}</b><small>${esc(sub)}</small></button>`};
  const fill=()=>{stop();l=pool.filter(x=>(!seg||kind(x)===seg)&&fcHit(x,q));io=pickFill($('rplist'),l,cell)};
  const diff=()=>[[...want].filter(k=>!was.has(k)),[...was].filter(k=>!want.has(k))];
  const btn=()=>{const [a,d]=diff(),b=$('rpok');b.disabled=!a.length&&!d.length;b.textContent=a.length&&d.length?'保存':d.length?d.length+'まい 外す':a.length?a.length+'まい つなぐ':'つなぐ'};
  sheet(`<div class="blk rpk"><h3>つなぐカードをえらぶ</h3><p class="hint">「${esc(c._fc&&!String(c._fc.coord||'').trim()&&c.chara||nameOf(c)||'名前なし')}」の下に出すカード。もう一度おすと外れます。</p>
    <div><input class="field" type="search" id="rpq" placeholder="名前・キャラでさがす" autocomplete="off" aria-label="つなぐカードをさがす"></div>
    <div class="opts" id="rpseg" role="group" aria-label="出すもの">${kinds.map(([k,t])=>`<button class="opt" data-k="${k}" aria-pressed="${!k}">${t}</button>`).join('')}</div>
    <div class="mplist" id="rplist"></div>
    <div class="row"><button id="rpc">やめる</button><button class="ok" id="rpok"></button></div></div>`,()=>{
    fill();btn();
    $('rpq').oninput=e=>{q=e.target.value;fill()};bindClear($('rpq'));
    $('rpseg').onclick=e=>{const b=e.target.closest('[data-k]');if(!b)return;seg=b.dataset.k;$('rpseg').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));fill()};
    $('rplist').onclick=e=>{const b=e.target.closest('.rpi');if(!b||Date.now()-(U._noClick||0)<400)return;const k=l[+b.dataset.i].key;
      if(auto.has(k)){toast('つながなくても、もう関連に出ています');return}
      const on=!want.has(k);if(on)want.add(k);else want.delete(k);b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);btn()};
    $('rpc').onclick=()=>{stop();closeSheet()};
    $('rpok').onclick=()=>{const [a,d]=diff();stop();closeSheet();saveRel(c.key,a,d);refresh();if(SCAN&&SCAN.key===c.key)drawScanRel(SCAN);
      toast(a.length&&d.length?'関連カードを変えました':a.length?a.length+'まい つなぎました':d.length+'まい 外しました')}})}
