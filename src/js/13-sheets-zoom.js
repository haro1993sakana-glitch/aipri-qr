// ==== src/js/13-sheets-zoom.js：ごみ箱の確認（askTrash）・絵を大きく・QR 拡大（#zoom）・シート・まとめて（doBulk）・曲（editSongs） ====
// 14a ごみ箱に入れる前の確認（1回だけ）。コーデ画面の QR・絵・カード・Webフレンドコードで共通。やめる＝onNo、入れた＝onDone のあと deleteAdded
// 25a 説明は 入れる行の種類で かえる（trashNote：マイコーデは「もとのカードやパーツのQRは消えません」など）
function askTrash(ttl,pic,ids,onNo,onDone){if(!ids.length)return;const note=trashNote(ids);
  sheet(`<h3>${esc(ttl)}</h3>${pic?`<div class="trpic"><img src="${esc(pic)}" alt="" referrerpolicy="no-referrer"></div>`:''}${note?`<p class="trnote">${note}</p>`:''}${/もどせます/.test(note)?'':'<p class="hint" style="text-align:center">右上の ごみ箱から もどせます。</p>'}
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
  if($(id+'x'))$(id+'x').onclick=()=>askTrash('この画像を ごみ箱に入れる？',src||coordImg(c),[ownPicId(c)],back)}
function openBigPic(c,src,own){
  sheet(`<div class="bigpic"><img src="${esc(src)}" alt=""></div>
    <div class="picbtns">${picBtns(c,'bpf',own)}<button id="bpc">とじる</button></div>`,()=>{
    $('bpc').onclick=closeSheet;bindPicBtns(c,'bpf',src,()=>openBigPic(c,src,own))})}
// 18a 画像の ✎ のメニュー
function picMenu(c){const src=coordImg(c);
  sheet(`<h3>画像</h3>${src?`<div class="bigpic sm"><img src="${esc(src)}" alt=""></div>`:''}<div class="picbtns">${picBtns(c,'pmf')}<button id="pmc">とじる</button></div>`,()=>{
    $('pmc').onclick=closeSheet;bindPicBtns(c,'pmf',src,()=>picMenu(c))})}
// 18a じぶんで入れた QR の ✎ のメニュー。29a 公式の QR は「使えない（商標）」「読めなかった」の 印だけ（消す・かえるは できない）
function qrMenu(c,it){if(!it)return;const row=it.addId&&(S.added||[]).find(a=>a.id===it.addId);
  const isC=c.cardQrs.includes(it),lbl=isC?cardLabel(it):(it.part?partLabel(it.part):(it.name||'QR'));
  if(!row){const ng=ngOf(c,it);
    sheet(`<h3>${esc(lbl)}</h3><div class="qmimg"><img src="${qrSrc(it)}" alt=""></div><p class="hint qmoff">公式の QR です。消したり かえたりは できません。</p>
      <div class="zng" id="qmng"><button data-ng="商標" aria-pressed="${ng==='商標'}">使えない（商標）</button><button data-ng="読めない" aria-pressed="${ng==='読めない'}">読めなかった</button></div>
      <div class="picbtns"><button id="qmc">とじる</button></div>`,()=>{
      $('qmc').onclick=closeSheet;
      $('qmng').querySelectorAll('[data-ng]').forEach(b=>b.onclick=()=>{setNg(c,it,b.dataset.ng);qrMenu(c,it)})});
    return}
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
    ${['カード','フレコ'].includes(p)?'':`<div class="subnm"><small>よび名</small><input autocomplete="off" class="field sm" type="text" id="qls" value="${esc(sub)}" placeholder="例：黒・金"></div>`}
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
// 左右スワイプ（コーデ画面の まえ／つぎ・19a きょう使う の QR 拡大）。1本指だけ：2本目の指が来たら（U._mt）やめる。横にスクロールするもの（inHScroll）の上では しない
// go(1)＝つぎ・go(-1)＝まえ。縦スクロールは ブラウザのまま。よこと きまった動きだけ touchmove を止める（passive:false）：
// ブラウザが よこの動きを スクロール（はじく）として あつかうと、スワイプの すぐあとの 1回目のタップ（とじる・つぎへ）が すてられるため
function bindHSwipe(el,ok,go){let x0=null,y0=0,hz=false;
  el.addEventListener('touchstart',e=>{hz=false;if(!ok()||!e.touches||e.touches.length!==1||U._mt||inHScroll(e.target,el)){x0=null;return}x0=e.touches[0].clientX;y0=e.touches[0].clientY},{passive:true});
  el.addEventListener('touchmove',e=>{if(x0==null)return;if(e.touches.length>1){x0=null;return}
    const dx=e.touches[0].clientX-x0,dy=e.touches[0].clientY-y0;if(!hz&&Math.abs(dx)>10&&Math.abs(dx)>Math.abs(dy)*1.6)hz=true;if(hz&&e.cancelable)e.preventDefault()},{passive:false});
  el.addEventListener('touchcancel',()=>{x0=null},{passive:true});
  el.addEventListener('touchend',e=>{if(x0==null)return;const t=e.changedTouches[0],dx=t.clientX-x0,dy=t.clientY-y0;x0=null;
    if(ok()&&Math.abs(dx)>70&&Math.abs(dx)>Math.abs(dy)*1.6)go(dx<0?1:-1)},{passive:true})}
bindHSwipe($('view'),()=>true,d=>{const b=$(d>0?'vnext':'vprev');if(b&&!b.disabled)b.click()});
let zc=null,zi=0;
function openZoom(c,i,asCard){dropUndo();zc=c;zi=i;if(asCard!==undefined)zCard=!!asCard;$('zoom').classList.remove('svmode','svsave','scan','run','pic');renderZoom();$('zoom').classList.add('open');keepAwake(true)}
let zCard=false;
// 19a「きょう使う」の順に QR を出す（TZ）。コーデは QR のあるものを上から ぜんぶ、Webフレンドコードは1つ。
// 拡大を とじずに［前へ］［つぎへ］か 左右スワイプで つぎの QR へ。上に「きょう使う 2 / 5」。QR だけ・白い板（padding 9%）は ふだんと同じ
let TZ=null;
function todaySeq(){const out=[];todayItems().forEach(c=>{
  if(c._fc){if(c._fc.qr)out.push({key:c.key,fc:c._fc,ch:c._ch});return}
  qrs(c).forEach((it,i)=>{if(hasQr(it))out.push({key:c.key,c,i})})});return out}
function openToday(k){const seq=todaySeq();let n=seq.findIndex(s=>s.key===k);
  if(n<0){const c=todayEntry(k);if(c&&c._fc){openRelKey(c.key);return}   // 30a 画像だけの Webフレンドコード（QR なし）は 画像を出す
    if(c&&!c._fc){toast('このコーデには QR がまだありません');shown=[c];openView(0)}return}   // QR がなければ コーデ画面（QR追加 できる）
  TZ={seq,at:n};showToday()}
// QR を出すときは 前のお知らせを けす（ボタンに かさならないように）。はしでは お知らせを出さず 数を ふるわせる（ボタンも おせなくなる）
function showToday(){const s=TZ.seq[TZ.at];if(!$('toast')._act)$('toast').classList.remove('show');if(s.fc){const l=myCharas();openOneQr(s.ch,Math.max(0,l.indexOf(s.ch)),s.fc)}else openZoom(s.c,s.i,false);$('zoom').classList.add('tz');$('zoom').scrollTop=0}
function todayGo(d){if(!TZ)return false;const n=TZ.at+d;if(n<0||n>=TZ.seq.length){const c=$('zoom').querySelector('.tzc');if(c){c.classList.remove('shake');void c.offsetWidth;c.classList.add('shake')}return false}
  TZ.at=n;showToday();try{navigator.vibrate&&navigator.vibrate(8)}catch(_){}return true}
const tzCount=()=>`<div class="tzc" aria-live="polite">${ic('pin')}きょう使う <b>${TZ.at+1}</b> / ${TZ.seq.length}</div>`;
const tzNav=()=>`<div class="zs tzs"><button id="zp" ${TZ.at<=0?'disabled':''}>${ic('back')}前へ</button><button id="zx">${ic('x')}とじる</button><button id="zn" ${TZ.at>=TZ.seq.length-1?'disabled':''}>つぎへ${ic('next')}</button></div>`;
function bindTzNav(){$('zx').onclick=closeZoom;$('zp').onclick=()=>todayGo(-1);$('zn').onclick=()=>todayGo(1)}
bindHSwipe($('zoom'),()=>!!TZ||runOn(),d=>TZ?todayGo(d):RUN(d));
function renderZoom(){
  const l=qrs(zc).filter(hasQr),all=qrs(zc);const it=all[zi];const k=l.indexOf(it);
  const isC=zc.cardQrs.includes(it),lbl=isC?cardLabel(it):(it.part?partLabel(it.part):(it.name||'QR'));
  const tz=!!TZ,canCard=isC&&!!backOf(zc)&&!tz,asCard=canCard&&zCard;   // 19a きょう使う では いつも QR だけ
  $('zoom').innerHTML=`${tz?tzCount():''}<div class="zl">${esc(nameOf(zc))}<br><span style="font-size:13px;color:var(--mute)">${esc(lbl)}${tz?'':`　${k+1} / ${l.length}`}</span></div>
    ${canCard?`<div class="zseg" role="group" aria-label="出しかた"><button data-c="0" aria-pressed="${!asCard}">QRだけ</button><button data-c="1" aria-pressed="${asCard}">カードで見る</button></div>`:''}
    ${asCard?backCard(zc,it,true):(()=>{const ng=ngOf(zc,it),ai=!isC&&hasArt(it)?art(it):'',showArt=!isC&&hasArt(it);
      return `${showArt?`<div class="zitem"><img ${ai?`src="${ai}" `:''}data-ai="${esc(it.id)}" alt=""${ai?'':' style="display:none"'}><b>${esc(it.name||lbl)}</b></div>`:''}
      <div class="holo ${showArt?'sm':''} ${ng?'ng':''}"><div class="in"><img ${it.qp?'class="ph" ':''}src="${qrSrc(it)}" alt="QRコード">${ng==='商標'?'<span class="ngmark big">使用不可</span>':ng?'<span class="ngmark rd big">読めなかった</span>':''}</div></div>`})()}
    <div class="zng"><button data-ng="商標" aria-pressed="${ngOf(zc,it)==='商標'}">使えない（商標）</button><button data-ng="読めない" aria-pressed="${ngOf(zc,it)==='読めない'}">読めなかった</button>${it.addId&&it.qp?`<button id="zclean">✨ QRクリーニング</button>`:''}</div>
    ${it.addId&&!tz?`<button class="trashbtn zdel" id="zdel">${ic('trash')}ごみ箱へ</button>`:''}
    ${tz?tzNav():`<div class="zs"><button id="zp" ${k<=0?'disabled':''}>${ic('back')}まえ</button><button id="zx">${ic('x')}とじる</button><button id="zn" ${k>=l.length-1?'disabled':''}>つぎ${ic('next')}</button></div>`}`;
  $('zx').onclick=closeZoom;
  $('zoom').querySelectorAll('.zseg [data-c]').forEach(b=>b.onclick=()=>{zCard=b.dataset.c==='1';renderZoom()});
  $('zoom').querySelectorAll('[data-ng]').forEach(b=>b.onclick=()=>{setNg(zc,it,b.dataset.ng);renderZoom()});
  if($('zclean'))$('zclean').onclick=()=>cleanQr(zc,it);
  if($('zdel'))$('zdel').onclick=()=>askTrash(zc.key.indexOf(':')>=0&&all.length===1?'さいごのQRです。コーデごと ごみ箱に入れる？':'このQRを ごみ箱に入れる？',qrSrc(it),[it.addId],null,closeZoom);
  if(!isC&&hasArt(it)&&!art(it))setTimeout(()=>{const im=$('zoom').querySelector('img[data-ai]');const u=im&&THUMB[im.dataset.ai];if(u){im.src=u;im.style.display=''}},800);
  if(tz){bindTzNav();return}
  $('zp').onclick=()=>{if(k>0){zi=all.indexOf(l[k-1]);renderZoom()}};
  $('zn').onclick=()=>{if(k<l.length-1){zi=all.indexOf(l[k+1]);renderZoom()}};
}
document.addEventListener('keydown',e=>{
  if($('zoom').classList.contains('open')){if(e.key==='Escape')closeZoom();else if(TZ&&(e.key==='ArrowRight'||e.key==='ArrowLeft'))todayGo(e.key==='ArrowRight'?1:-1);else if(runOn()&&(e.key==='ArrowRight'||e.key==='ArrowLeft'))RUN(e.key==='ArrowRight'?1:-1);return}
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
      <input autocomplete="off" class="field" type="text" id="sgn" placeholder="曲の名前を入れる" style="margin-top:8px"><div class="row"><button id="sgc">やめる</button><button class="ok" id="sgok">保存</button></div>`,()=>{
      $('sgo')&&($('sgo').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;const v=b.dataset.v;sel=sel.includes(v)?sel.filter(x=>x!==v):[...sel,v];draw()});
      $('sgn').onkeydown=e=>{if(e.key!=='Enter')return;const v=e.target.value.trim().replace(/[:：]/g,'');if(v&&!sel.includes(v)){sel=[...sel,v];draw()}};
      $('sgc').onclick=closeSheet;
      $('sgok').onclick=()=>{const v=$('sgn').value.trim().replace(/[:：]/g,'');if(v&&!sel.includes(v))sel=[...sel,v];
        setC(c,{songs:sel});closeSheet();toast('曲を保存しました')}})};
  draw();
}
