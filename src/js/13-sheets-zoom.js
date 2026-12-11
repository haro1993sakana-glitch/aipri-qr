// ==== src/js/13-sheets-zoom.js：ごみ箱の確認（askTrash）・絵を大きく・QR 拡大（#zoom）・シート・まとめて（doBulk）・曲（editSongs） ====
// 14a ごみ箱に入れる前の確認（1回だけ）。コーデ画面の QR・絵・カードで共通。やめる＝onNo、入れた＝onDone のあと deleteAdded
function askTrash(ttl,pic,ids,onNo,onDone){if(!ids.length)return;
  sheet(`<h3>${esc(ttl)}</h3>${pic?`<div class="trpic"><img src="${esc(pic)}" alt="" referrerpolicy="no-referrer"></div>`:''}<p class="hint" style="text-align:center">図鑑の「ついか」→ ごみ箱 から もどせます。</p>
    <div class="row"><button id="dn">やめる</button><button class="ok danger" id="dy">${ic('trash')}ごみ箱へ</button></div>`,()=>{
    $('dn').onclick=()=>{closeSheet();if(onNo)onNo()};
    $('dy').onclick=()=>{const back=$('view').classList.contains('open')?U.vkey:'';closeSheet();if(onDone)onDone();deleteAdded(ids,back)}})}
// 大きい絵のシート：画像変更・画像だけ消す（公式の画像にもどす）・とじる。18a カードごと ごみ箱へ は ここでは しない（コーデ画面の［このカードをごみ箱へ］だけ）
// own＝カードの絵（.cimg）から開いた。着画（.bimg）から開いたときは「画像だけ消す」を出さない（消えるのはカードの絵のほうなので）
const ownPicId=c=>{const pid=picIdOf(c);return pid&&pid!==c.addCard?pid:''};   // 画像変更で入れた絵の行（画像だけのカードの絵は カードそのものなので のぞく）
function picBtns(c,id,del=true){const pid=del?ownPicId(c):'';
  return `<label class="ok picbtn" style="display:flex;align-items:center;justify-content:center;gap:6px">${ic('camera')}画像変更<input type="file" accept="image/&#42;" id="${id}" hidden></label>
    ${pid?`<button class="picbtn" id="${id}x">${ic('undo')}画像だけ消す（${c.img||c.cardArt?'公式の画像にもどす':'画像なしにもどす'}）</button>`:''}`}
function bindPicBtns(c,id,src,back){$(id).onchange=e=>{const f=e.target.files[0];closeSheet();if(f)changePic(c,f)};
  if($(id+'x'))$(id+'x').onclick=()=>askTrash('この画像を ごみ箱に入れる？'+(c.img||c.cardArt?'（公式の画像にもどります）':''),src||coordImg(c),[ownPicId(c)],back)}
function openBigPic(c,src,own){
  sheet(`<div class="bigpic"><img src="${esc(src)}" alt=""></div>
    <div class="picbtns">${picBtns(c,'bpf',own)}<button id="bpc">とじる</button></div>`,()=>{
    $('bpc').onclick=closeSheet;bindPicBtns(c,'bpf',src,()=>openBigPic(c,src,own))})}
// 18a 画像の ✎ のメニュー
function picMenu(c){const src=coordImg(c);
  sheet(`<h3>画像</h3>${src?`<div class="bigpic sm"><img src="${esc(src)}" alt=""></div>`:''}<div class="picbtns">${picBtns(c,'pmf')}<button id="pmc">とじる</button></div>`,()=>{
    $('pmc').onclick=closeSheet;bindPicBtns(c,'pmf',src,()=>picMenu(c))})}
// 18a じぶんで入れた QR の ✎ のメニュー
function qrMenu(c,it){const row=it&&(S.added||[]).find(a=>a.id===it.addId);if(!row)return;
  const isC=c.cardQrs.includes(it),lbl=isC?cardLabel(it):(it.part?partLabel(it.part):(it.name||'QR'));
  sheet(`<h3>${esc(lbl)}</h3><div class="qmimg"><img src="${qrSrc(it)}" alt=""></div><div class="picbtns">
    <button class="ok picbtn" id="qmre">${ic('camera')}QR変更・撮り直し</button>
    <button class="picbtn" id="qmlb">${ic('pen')}パーツ名・ラベル編集</button>
    <button class="picbtn danger" id="qmdel">${ic('trash')}このQRを削除</button>
    <button id="qmc">とじる</button></div>`,()=>{
    $('qmc').onclick=closeSheet;
    $('qmre').onclick=()=>{closeSheet();openAdd({coord:c,part:row.part,replaceId:row.id,title:'QR変更・撮り直し'})};
    $('qmlb').onclick=()=>editQrLabel(c,row);
    $('qmdel').onclick=()=>askTrash('このQRを ごみ箱に入れる？',qrSrc(it),[row.id],()=>qrMenu(c,it))})}
// パーツ名（ぜんぶのパーツ）と よび名（自由な名前。例：黒・金）。行の part を「パーツ（よび名）」に書きかえる（addQr は同じ id で上書き）
function editQrLabel(c,row){let p=pRoot(partBase(row.part)),w=partWho(row.part),sub=(String(partBase(row.part)).match(/[（(](.*)[）)]$/)||[])[1]||'';
  const opts=[...ALL_QP,'アイテム'];
  const draw=()=>sheet(`<h3>パーツ名・ラベル</h3><div class="opts" id="qlo">${opts.map(x=>`<button class="opt" data-v="${x}" aria-pressed="${p===x}">${partLabel(x)}</button>`).join('')}</div>
    ${['カード','フレコ'].includes(p)?'':`<div class="subnm"><small>よび名</small><input class="field sm" type="text" id="qls" value="${esc(sub)}" placeholder="例：黒・金"></div>`}
    <div class="row"><button id="qlc">やめる</button><button class="ok" id="qlok">保存</button></div>`,()=>{
    $('qlo').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;if($('qls'))sub=$('qls').value;p=b.dataset.v;draw()};
    $('qlc').onclick=closeSheet;
    $('qlok').onclick=async()=>{if($('qls'))sub=$('qls').value.trim().replace(/[（）()]/g,'');
      const part=p+(sub&&!['カード','フレコ'].includes(p)?'（'+sub+'）':'')+(w?':'+w:'');if(part===row.part){closeSheet();return}
      $('qlok').disabled=true;
      try{await gs('addQr',{id:row.id,series:row.series,name:row.name,coord:row.coord,part,chara:row.chara,link:row.link,qr:row.qr,photo:'',thumb:row.thumb||'',group:row.group,ch:!!row.ch});
        row.part=part;cacheAdded();build();closeSheet();refresh();toast('ラベルを変えました')}
      catch(e){$('qlok').disabled=false;toast('保存できませんでした。電波を確認して、もう一度ためしてください',3600)}}});
  draw()}
let sx=null,sy=null;
function inHScroll(target,root){
  let el=target&&target.nodeType===1?target:target&&target.parentElement;
  if(!el)return false;
  if(el.closest&&el.closest('.rel,.relrow,.sibs'))return true;
  while(el&&el!==root){
    if(el.scrollWidth>el.clientWidth+1){
      const ox=getComputedStyle(el).overflowX;
      if(ox==='auto'||ox==='scroll')return true;
    }
    el=el.parentElement;
  }
  return false;
}
$('view').addEventListener('touchstart',e=>{
  if(!e.touches||e.touches.length!==1||inHScroll(e.target,$('view'))){sx=null;return}
  sx=e.touches[0].clientX;sy=e.touches[0].clientY;
},{passive:true});
$('view').addEventListener('touchcancel',()=>{sx=null},{passive:true});
$('view').addEventListener('touchend',e=>{if(sx==null)return;const dx=e.changedTouches[0].clientX-sx,dy=e.changedTouches[0].clientY-sy;sx=null;
  if(Math.abs(dx)>70&&Math.abs(dx)>Math.abs(dy)*1.6){const b=$(dx<0?'vnext':'vprev');if(b&&!b.disabled)b.click()}});
let zc=null,zi=0;
function openZoom(c,i,asCard){dropUndo();zc=c;zi=i;if(asCard!==undefined)zCard=!!asCard;$('zoom').classList.remove('svmode');renderZoom();$('zoom').classList.add('open');keepAwake(true)}
let zCard=false;
function renderZoom(){
  const l=qrs(zc).filter(hasQr),all=qrs(zc);const it=all[zi];const k=l.indexOf(it);
  const isC=zc.cardQrs.includes(it),lbl=isC?cardLabel(it):(it.part?partLabel(it.part):(it.name||'QR'));
  const canCard=isC&&!!backOf(zc),asCard=canCard&&zCard;
  $('zoom').innerHTML=`<div class="zl">${esc(nameOf(zc))}<br><span style="font-size:13px;color:var(--mute)">${esc(lbl)}　${k+1} / ${l.length}</span></div>
    ${canCard?`<div class="zseg" role="group" aria-label="出しかた"><button data-c="0" aria-pressed="${!asCard}">QRだけ</button><button data-c="1" aria-pressed="${asCard}">カードで見る</button></div>`:''}
    ${asCard?backCard(zc,it,true):(()=>{const ng=ngOf(zc,it),ai=!isC&&hasArt(it)?art(it):'',showArt=!isC&&hasArt(it);
      return `${showArt?`<div class="zitem"><img ${ai?`src="${ai}" `:''}data-ai="${esc(it.id)}" alt=""${ai?'':' style="display:none"'}><b>${esc(it.name||lbl)}</b></div>`:''}
      <div class="holo ${showArt?'sm':''} ${ng?'ng':''}"><div class="in"><img ${it.qp?'class="ph" ':''}src="${qrSrc(it)}" alt="QRコード">${ng==='商標'?'<span class="ngmark big">使用不可</span>':ng?'<span class="ngmark rd big">読めなかった</span>':''}</div></div>`})()}
    <div class="zng"><button data-ng="商標" aria-pressed="${ngOf(zc,it)==='商標'}">使えない（商標）</button><button data-ng="読めない" aria-pressed="${ngOf(zc,it)==='読めない'}">読めなかった</button>${it.addId&&it.qp?`<button id="zclean">✨ QRクリーニング</button>`:''}</div>
    ${it.addId?`<button class="trashbtn zdel" id="zdel">${ic('trash')}ごみ箱へ</button>`:''}
    <div class="zs"><button id="zp" ${k<=0?'disabled':''}>${ic('back')}まえ</button><button id="zx">${ic('x')}とじる</button><button id="zn" ${k>=l.length-1?'disabled':''}>つぎ${ic('next')}</button></div>`;
  $('zx').onclick=closeZoom;
  $('zoom').querySelectorAll('.zseg [data-c]').forEach(b=>b.onclick=()=>{zCard=b.dataset.c==='1';renderZoom()});
  $('zoom').querySelectorAll('[data-ng]').forEach(b=>b.onclick=()=>{setNg(zc,it,b.dataset.ng);renderZoom()});
  if($('zclean'))$('zclean').onclick=()=>cleanQr(zc,it);
  if($('zdel'))$('zdel').onclick=()=>askTrash(zc.key.indexOf(':')>=0&&all.length===1?'さいごのQRです。コーデごと ごみ箱に入れる？':'このQRを ごみ箱に入れる？',qrSrc(it),[it.addId],null,closeZoom);
  if(!isC&&hasArt(it)&&!art(it))setTimeout(()=>{const im=$('zoom').querySelector('img[data-ai]');const u=im&&THUMB[im.dataset.ai];if(u){im.src=u;im.style.display=''}},800);
  $('zp').onclick=()=>{if(k>0){zi=all.indexOf(l[k-1]);renderZoom()}};
  $('zn').onclick=()=>{if(k<l.length-1){zi=all.indexOf(l[k+1]);renderZoom()}};
}
document.addEventListener('keydown',e=>{
  if($('zoom').classList.contains('open')){if(e.key==='Escape')closeZoom();return}
  if(!$('view').classList.contains('open')||$('scrim').classList.contains('open'))return;
  if(e.key==='ArrowRight')$('vnext').click();else if(e.key==='ArrowLeft')$('vprev').click();else if(e.key==='Escape')closeView()});

function sheet(html,bind){dropUndo();$('sheet').innerHTML='<div class="grab"></div>'+html;$('scrim').classList.add('open');$('sheet').scrollTop=0;bind&&bind()}
function closeSheet(){$('scrim').classList.remove('open')}
const pickedList=()=>{const idx=new Map(COORDS.map((c,i)=>[c.key,i]));return [...U.pick].map(k=>COORD_BY[k]).filter(Boolean).sort((a,b)=>idx.get(a.key)-idx.get(b.key))};
// えらんだものを、まとめて。お気に入り・もってるは押したらすぐ（もう一度おすと元にもどる）
function doBulk(a){
  const l=pickedList();if(!l.length){toast('えらんでください');return}
  if(a==='fav'){const on=!l.every(c=>cstate(c)[a]);
    l.forEach(c=>{if(!!cstate(c)[a]===on&&!!st(c.key)[a]===on)return;setState(c.key,{...st(c.key),[a]:on},true);if(!on)qrs(c).forEach(x=>{if(st(x.id)[a])setState(x.id,{[a]:false},true)})});
    closeSheet();refresh();toast(on?`${l.length}こをお気に入りにしました`:`${l.length}こをお気に入りから外しました`);return}
  if(a==='own'){const own=l.filter(c=>c.ownIds.length);if(!own.length){toast('カードのあるものをえらんでください');return}
    const on=!own.every(owned),m={},info={};own.forEach(c=>{c.ownIds.forEach(id=>m[id]=on?Math.max(1,cnt(id)):0);Object.assign(info,ownInfo(c))});
    setCounts(m,info);toast(on?`${own.length}こを「もってる」にしました`:`${own.length}こを「もってない」にしました`);return}
  if(a==='tag'){editTagsMany(l);return}
  if(a==='more'){
    sheet(`<h3>えらんだ ${l.length}こを、まとめて</h3><div class="bacts">
      <button class="bact" data-a="tag">${ic('pen')}<span>タグをつける・外す</span></button>
      ${l.some(canCh)?`<button class="bact" data-a="chance">${ic('check')}<span>${l.filter(canCh).every(myCh)?'チャンスを外す':'チャンスにする'}</span></button>`:''}
      <button class="bact" data-a="event">${ic('cards')}<span>イベントでまとめる（クリスマスなど）</span></button>
      ${(()=>{const ids=trashIdsOf(l);return ids.length?`<button class="bact" data-a="delq">${ic('trash')}<span>追加したQR・カードをごみ箱へ（${ids.length}こ）</span></button>`:''})()}
      <button class="bact" data-a="clear">${ic('x')}<span>えらんだのを、ぜんぶ外す</span></button></div>
      <div class="row"><button id="bkc">とじる</button></div>`,()=>{
      $('bkc').onclick=closeSheet;
      $('sheet').querySelectorAll('.bact').forEach(b=>b.onclick=()=>{const k=b.dataset.a;if(k==='clear'){U.pick.clear();closeSheet();refresh();return}
        if(k==='chance'){const t=l.filter(canCh),on=!t.every(myCh);t.forEach(c=>setState(c.key,{...st(c.key),ch:on},true));closeSheet();refresh();toast(on?`${t.length}こをチャンスにしました`:`${t.length}このチャンスを外しました`);return}
        if(k==='event'){pickEvent(l);return}
        if(k==='delq'){const ids=trashIdsOf(l);askTrash(`追加したQR・カードを${ids.length}こ ごみ箱に入れる？`,'',ids,null,()=>U.pick.clear());return}
        doBulk(k)})});
  }
}
function editSongs(c){
  let sel=songsOf(c);const draw=()=>{const all=[...new Set([...allSongs(),...sel])];
    sheet(`<h3>このコーデの曲</h3>${all.length?`<div class="opts" id="sgo">${all.map(x=>`<button class="opt" data-v="${esc(x)}" aria-pressed="${sel.includes(x)}">♪${esc(x)}</button>`).join('')}</div>`:''}
      <input class="field" type="text" id="sgn" placeholder="曲の名前を入れる" style="margin-top:8px"><div class="row"><button id="sgc">やめる</button><button class="ok" id="sgok">保存</button></div>`,()=>{
      $('sgo')&&($('sgo').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;const v=b.dataset.v;sel=sel.includes(v)?sel.filter(x=>x!==v):[...sel,v];draw()});
      $('sgn').onkeydown=e=>{if(e.key!=='Enter')return;const v=e.target.value.trim().replace(/[:：]/g,'');if(v&&!sel.includes(v)){sel=[...sel,v];draw()}};
      $('sgc').onclick=closeSheet;
      $('sgok').onclick=()=>{const v=$('sgn').value.trim().replace(/[:：]/g,'');if(v&&!sel.includes(v))sel=[...sel,v];
        setC(c,{songs:sel});closeSheet();toast('曲を保存しました')}})};
  draw();
}
