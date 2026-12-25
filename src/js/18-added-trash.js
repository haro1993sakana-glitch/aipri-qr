// ==== src/js/18-added-trash.js：画像変更・「ついか」のなかみ（新規・編集した公式・変更をリセット）・ごみ箱（入れる・もどす・すてる）・QR クリーニング・ページぜんたいの2本指の拡大止め（gesturestart・touchmove）・えらぶバーのボタン ====
// 画像変更：コーデの絵（一覧とコーデ画面）をあとからかえる。QRとは別の行（part＝絵）でドライブの表に保存する
async function changePic(c,f){
  const old=(S.added||[]).find(a=>a.part==='絵'&&linkKey(a.link)===c.key);
  const go=async()=>{
    try{toast('画像を保存しています…');const im=await readImage(f),th=smallPic(im);if(!th){toast('この画像は使えませんでした');return}
      const pay={series:'',name:nameOf(c)||c.name||'',coord:c.name||'',part:'絵',chara:'',link:c.key,qr:'',photo:'',thumb:th,group:'',ch:false};
      if(old)pay.id=old.id;
      const id=await gs('addQr',pay);
      if(old)Object.assign(old,pay);else S.added=[...(S.added||[]),{...pay,id,created:Date.now()}];
      cacheAdded();closeSheet();build();refresh();toast('画像を変更しました')}
    catch(err){logErr('pic',err&&err.message||err,'画像変更');toast('変更できませんでした。電波を確認して、もう一度ためしてください')}};
  sheet(`<h3>この画像にする？</h3><div class="addbox"><img id="pcv" alt="えらんだ画像" style="image-rendering:auto;object-fit:contain;max-height:240px"></div>
    <div class="row">${old?'<button id="pcr">公式の画像にもどす</button>':'<button id="pcn">やめる</button>'}<button class="ok" id="pcy">変更</button></div>`,()=>{
    const u=URL.createObjectURL(f);$('pcv').src=u;
    if($('pcn'))$('pcn').onclick=closeSheet;
    $('pcy').onclick=go;
    if($('pcr'))$('pcr').onclick=async()=>{try{await gs('deleteQr',old.id);S.added=S.added.filter(x=>x.id!==old.id);cacheAdded();closeSheet();build();refresh();toast('公式の画像にもどしました')}catch(e){toast('もどせませんでした')}};
  });
}
// 16a「ついか」のなかみ：新規（key が MC: ＝じぶんで入れたカード・マイコーデ）と、公式カードに じぶんが手を入れたもの（editsOf）。新しい順
// ⑫ も前のとおり、ここから えらんで まとめてごみ箱へ入れられる
const isNewCard=c=>!!c&&/^MC:/.test(c.key||'');
// じぶんで入れた絵の行（「画像変更」の絵・公式カードにつないだカードの写真）を、つないだ先の key ごとに
function picRowsBy(){const m={};(S.added||[]).forEach(a=>{if(!a.link||isCharaRow(a))return;if(a.part==='絵'||(!a.qr&&a.thumb)){const k=linkKey(a.link);(m[k]=m[k]||[]).push(a)}});return m}
// 公式カードへの じぶんの変更：qr＝足したQRの数・pic＝画像変更・name＝名前変更・chara＝キャラ変更。ids＝ごみ箱へ入れる行（QR・絵）。なければ null
function editsOf(c,pics){if(!c||isNewCard(c)||c._fc||c.series===CHARA_SER)return null;
  const q=qrs(c).filter(x=>x.addId),p=(pics||picRowsBy())[c.key]||[],s=st(c.key);
  const e={qr:q.length,pic:p.length>0,name:!!s.name,chara:!!s.chara,ids:[...new Set([...q.map(x=>x.addId),...p.map(a=>a.id)])]};
  return e.qr||e.pic||e.name||e.chara?e:null}
const editLabels=e=>e?[e.qr?'QR追加('+e.qr+')':'',e.pic?'画像変更':'',e.name?'名前変更':'',e.chara?'キャラ変更':''].filter(Boolean):[];
function minePool(){const at={};(S.added||[]).forEach(a=>at[a.id]=a.created||0);const pics=picRowsBy();
  const nw=c=>Math.max(0,...addedIdsOf([c]).map(id=>at[id]||0),...(pics[c.key]||[]).map(a=>a.created||0));
  return COORDS.filter(c=>c.series!=='マイキャラ'&&(isNewCard(c)?addedIdsOf([c]).length>0:!!editsOf(c,pics))).map(c=>[c,nw(c)]).sort((x,y)=>y[1]-x[1]).map(x=>x[0])}
// 16a「変更をリセット」：公式カードへの じぶんの変更をもどす（QR・絵はごみ箱へ、名前・キャラはもとの名前に）。お気に入り・タグ・もってる はそのまま。
// 6秒の「もとにもどす」で ぜんぶもどる（ごみ箱へ と同じ流れ）
function resetEdits(c){c=COORD_BY[c.key]||c;const e=editsOf(c);if(!e)return;const k=c.key,s=st(k),prev={name:s.name,chara:s.chara};
  if(e.name||e.chara)setC(c,{name:undefined,chara:undefined});
  if(e.ids.length)setTrash(e.ids,[]);
  toast('リセットしました',6000,{fn:()=>{if(prev.name||prev.chara)setC(COORD_BY[k]||c,prev);if(e.ids.length)restoreTrash(e.ids);else toast('もとにもどしました')}})}
// コーデ画面の内訳チップ（見るだけ）：新規 か、公式への変更（QR追加(n)・画像変更・名前変更・キャラ変更）
const mineChips=c=>{if(isNewCard(c))return isMineCard(c)?'<span class="vmine new">じぶんで入れたカード</span>':'';const l=editLabels(editsOf(c));return l.length?`<span class="vmine">じぶんで：${esc(l.join('・'))}</span>`:''};
// リセットの確認（askTrash と同じ形）。お気に入り・タグ・曲・リストは そのまま
function askReset(c){const e=editsOf(c);if(!e)return;const pic=coordImg(c);
  sheet(`<h3>このカードの変更をリセットする？</h3>${pic?`<div class="trpic"><img src="${esc(pic)}" alt="" referrerpolicy="no-referrer"></div>`:''}
    <p class="rsch">${mineChips(c)}</p>
    <p class="hint" style="text-align:center">${e.ids.length?'足したQR・画像はごみ箱へ（もどせます）。':''}${e.name||e.chara?'名前・キャラは公式にもどります。':''}<br>お気に入り・タグ・曲・リストはそのままです。</p>
    <div class="row"><button id="rsn">やめる</button><button class="ok danger" id="rsy">${ic('undo')}リセット</button></div>`,()=>{
    $('rsn').onclick=closeSheet;$('rsy').onclick=()=>{closeSheet();resetEdits(c)}})}
// えらんで ごみ箱へ に入れる行：新規は そのカードの行、編集した公式は 足したQR と 画像変更の絵（リセットと同じ）
const trashIdsOf=l=>{const pics=picRowsBy();return [...new Set(l.flatMap(c=>isNewCard(c)?addedIdsOf([c]):((editsOf(c,pics)||{}).ids||addedIdsOf([c]))))]};
const isMineCard=c=>!!c&&(!!c.addCard||/^MC:/.test(c.key||''))&&addedIdsOf([c]).length>0;
const addedIdsOf=l=>[...new Set(l.flatMap(c=>qrs(c).filter(x=>x.addId).map(x=>x.addId).concat(c.addCard?[c.addCard]:[])))];
// 12b ごみ箱：消したQR・カードはすぐには消さない。S.trash＝{id:入れた時刻}。
// 13b：v2 は4シートの deleted_at（trashV2）。v1 は前のとおり見えない記録 sys:trash（saveTrashV1）。完全に消す＝deleteQr（v2 は deleteQrV2）
const trashMap=()=>S.trash||(S.trash={});
function splitTrash(){const m=trashMap(),seen=new Set(),all=[...(S.added||[]),...(S.trashRows||[])].filter(a=>a&&a.id&&!seen.has(a.id)&&seen.add(a.id));
  S.added=all.filter(a=>!(a.id in m));S.trashRows=all.filter(a=>a.id in m).sort((a,b)=>(m[b.id]||0)-(m[a.id]||0))}
// 43a アイテムの絵は QR の行と いつも いっしょに うごく（入れる・もどす・完全に消す）
const withPics=ids=>[...new Set([...ids,...[...(S.added||[]),...(S.trashRows||[])].filter(a=>ids.includes(itemPicOf(a))).map(a=>a.id)])];
const trashList=()=>{const l=S.trashRows||[],has=new Set(l.map(a=>a.id));return l.filter(a=>!has.has(itemPicOf(a)))};
function setTrash(add,remove){add=withPics(add);remove=withPics(remove);const now=Date.now(),m=trashMap();remove.forEach(id=>delete m[id]);add.forEach(id=>m[id]=now);
  if(DB.v===2){if(add.length)write('trash','trashV2',add,true).catch(()=>{});if(remove.length)write('trash','trashV2',remove,false).catch(()=>{})}else saveTrashV1();
  splitTrash();cacheAdded();build();refresh()}
// 15c：入れたあと6秒、「もとにもどす」つきのお知らせ（まちがえて入れても1タップで もどせる）。続けて入れたら、もどせるのは あとのほうだけ
// back＝そのとき開いていたコーデ。さいごのQR・カードを入れてコーデ画面が閉じたときは、もどしたあと開きなおす
function deleteAdded(ids,back){ids=[...new Set(ids)].filter(Boolean);if(!ids.length)return;setTrash(ids,[]);
  const reopen=!!back&&!$('view').classList.contains('open');   // 入れたことでコーデ画面が閉じたときだけ（自分で閉じたあとは開かない）
  toast((ids.length>1?ids.length+'こ ':'')+'ごみ箱に入れました',6000,{fn:()=>{restoreTrash(ids);
    if(reopen&&COORD_BY[back]&&!$('view').classList.contains('open'))openRelKey(back)}})}
function restoreTrash(ids){setTrash([],ids);toast(ids.length>1?ids.length+'こ もとにもどしました':'もとにもどしました')}
async function purgeAdded(ids){
  const n0=ids.length;ids=withPics(ids);
  const back=(S.trashRows||[]).filter(x=>ids.includes(x.id));S.trashRows=(S.trashRows||[]).filter(x=>!ids.includes(x.id));cacheAdded();renderTrTop();
  toast(n0>1?n0+'こ完全に消しています…':'完全に消しています…');let ng=[];
  for(let i=0;i<ids.length;i+=4){const part=ids.slice(i,i+4);const r=await Promise.allSettled(part.map(id=>gs('deleteQr',id)));r.forEach((x,j)=>{if(x.status!=='fulfilled')ng.push(part[j])})}
  const ok=ids.filter(id=>!ng.includes(id));
  if(ok.length){const m=trashMap();ok.forEach(id=>delete m[id]);if(DB.v!==2)saveTrashV1();cacheAdded()}
  if(ng.length){S.trashRows=[...S.trashRows,...back.filter(x=>ng.includes(x.id))];cacheAdded();renderTrTop();toast(ng.length+'こ消せませんでした。電波を確認して、もう一度ためしてください',3600)}
  else toast('完全に消しました');
  refresh();if($('trashbox')||$('dy'))openTrash()}   // 22a「完全に消しますか？」のシートが のこらないように、ごみ箱を開きなおす（とじていたら そのまま）
// 22a 右上のごみ箱：どの画面からでも openTrash。入れる・もどす・完全に消す のたびに数をかきなおす（refresh と purgeAdded から）
function renderTrTop(){const b=$('trtop');if(!b)return;const n=trashList().length;
  if(b.dataset.n===String(n))return;b.dataset.n=n;   // 数がかわったときだけ（おしている さいちゅうに 中身を作りなおさない）
  b.setAttribute('aria-label',n?'ごみ箱（'+n+'こ）':'ごみ箱');
  b.innerHTML=ic('trash')+(n?`<span class="n">${n>99?'99+':n}</span>`:'')}
$('trtop').onclick=openTrash;
// 25a ごみ箱の行の 種類（何のデータか）：行そのもの（S.added・S.trashRows）と COORD_BY だけで決める（新しい記録は ふやさない）
//  my＝マイコーデ（組み合わせ。もとのカード・パーツの QR は のこる）、fc＝Webフレンドコード、save＝セーブデータ、pic＝変更した画像（part＝絵）、
//  qr＝公式カードに 追加した QR、new＝じぶんで追加したカード（の QR・絵）
const TR_KIND={my:'マイコーデ',fc:'Webフレンドコード',save:'セーブデータ',pic:'変更した画像',qr:'追加したQR',new:'新規カード'};
const trRow=id=>(S.added||[]).find(a=>a.id===id)||(S.trashRows||[]).find(a=>a.id===id)||null;
const trCoord=a=>!a||!a.link?null:COORD_BY[linkKey(a.link)]||COORD_BY[COORD_OF_ITEM[a.link]]||null;   // つないだ先のコーデ（公式・じぶんのカード）
const trOfficial=a=>{const c=trCoord(a);return c&&!isNewCard(c)&&c.series!=='マイコーデ'&&c.series!==CHARA_SER?c:null};
function trKind(a){if(isCharaRow(a))return kindOf(a)==='fc'?'fc':'save';
  if(a.series==='マイコーデ')return 'my';
  if(a.part==='絵'||(!a.qr&&a.thumb&&a.link))return 'pic';
  return trOfficial(a)?'qr':'new'}
// マイコーデの行の もとの パーツ（QR が同じ 公式のアイテム。mixQr の ぎゃく）
const trItemOf=a=>itemByQr(String(a.qr||''));
const trQrSrc=a=>isPhotoQr(a.qr)?a.qr.slice(4):(a.qr?qrDataUrl(a.qr):'');
// サムネ：その行の絵 → マイコーデは もとのパーツの絵 → つないだコーデの絵 → QR。アイテムの絵が まだなら あとで入る（img[data-ai]・patchThumbs）
function trPicOf(a){const k=trKind(a);let u=a.thumb||'',wait='';
  if(!u&&k==='my'){const it=trItemOf(a);if(it){u=art(it);if(!u&&it.ht&&it.ht!==1)wait=it.id}}
  if(!u&&k!=='my'){const c=trCoord(a);if(c){try{u=coordImg(c)}catch(e){}}}
  return {u,wait}}
// big＝なかみの大きい絵（QR は となりに 別に出すので、絵がないときは 出さない）
function trThumb(a,big){const {u,wait}=trPicOf(a),qu=big?'':trQrSrc(a);if(big&&!u&&!wait)return '';
  const ph=qu?`<img src="${esc(qu)}" alt="" class="tq">`:ic(big?'cards':'qr');
  return `<span class="tth${big?' big':''}">${u?`${ph}<img src="${esc(u)}" alt="" referrerpolicy="no-referrer" onerror="this.remove()">`:
    wait?`<img data-ai="${esc(wait)}" alt="" style="display:none"><span class="ph">${ph}</span>`:ph}</span>`}
// 名前と 所属（シリーズ・コーデ・キャラ・パーツ）
function trInfo(a){const k=trKind(a),c=trCoord(a);
  const name=k==='fc'?(String(a.coord||'').trim()||'なまえなし'):k==='save'?(a.name||'マイキャラ'):(c&&(nameOf(c)||c.name))||a.coord||a.name||'名前なし';
  const ser=isCharaRow(a)?'マイキャラ':serLabel(a.series||(c&&c.series)||'');
  const chara=k==='fc'?fcWho(a):(a.chara||(c&&c.chara)||'');
  const part=k==='my'||k==='qr'||k==='new'?(a.part&&a.part!=='絵'?partLabel(a.part):''):'';
  return {k,c,name,ser,chara,part}}
function trNote(a,long){const {k,c}=trInfo(a);
  if(k==='my')return long?'このコーデの組み合わせだけです。<b>もとのカードやパーツのQRは消えません。</b>':'組み合わせのみ（元パーツは残ります）';
  if(k==='fc')return 'セーブデータは そのままです。';
  if(k==='pic')return c&&!isNewCard(c)&&(c.img||c.cardArt)?'自分で変えた画像です。いまは 公式の画像に もどっています（カードやQRは そのまま）。':'自分で変えた画像です（カードやQRは そのまま）。';
  if(k==='qr')return `公式のカード${c?'「'+esc(nameOf(c)||c.name)+'」':''}に 自分で追加したQRです。公式のカード情報は 消えません。`;
  if(k==='new')return '自分で追加したカードの なかみです。もどすと 一覧に もどります。';
  return ''}
// 消した日時（12/12 10:30）
const trWhen=t=>{if(!t)return '';const d=new Date(t),p=n=>String(n).padStart(2,'0');return (d.getMonth()+1)+'/'+d.getDate()+' '+p(d.getHours())+':'+p(d.getMinutes())};
const trChip=k=>`<span class="tkind k-${k}">${TR_KIND[k]}</span>`;
// 25a ごみ箱に入れる前の説明（askTrash）：入れる行の種類で かえる。まぜて入れるときは まとめた言い方
function trashNote(ids){const rows=ids.map(trRow).filter(Boolean);if(!rows.length)return '';
  const ks=[...new Set(rows.map(trKind))];
  if(ks.length>1)return 'えらんだものを ごみ箱に入れます。<b>もとの公式カードや パーツのQRは消えません。</b>';
  const k=ks[0];let whole=true;   // マイコーデ・新規カードだけ「カードまるごとか」を見る（COORDS をぜんぶ見るので ほかの種類では しない）
  if(k==='my'||k==='new'){const c=COORDS.find(x=>addedIdsOf([x]).includes(rows[0].id));whole=!c||addedIdsOf([c]).every(id=>ids.includes(id))}
  if(k==='my')return (whole?'このコーデの組み合わせだけを ごみ箱に入れます。':'このパーツを マイコーデから はずして ごみ箱に入れます。')+'<b>もとのカードやパーツのQRは消えません。</b>';
  if(k==='fc')return 'このWebフレンドコードを ごみ箱に入れます。（セーブデータは消えません）';
  if(k==='pic'){const pc=trCoord(rows[0]);return '自分で変えた画像だけを ごみ箱に入れます。'+(pc&&!isNewCard(pc)&&(pc.img||pc.cardArt)?'（公式の画像にもどります／カードやQRは消えません）':'（カードやQRは消えません）')}
  if(k==='qr')return (rows.length>1?'自分で追加したQRだけを':'自分で追加したこのQRだけを')+' ごみ箱に入れます。（公式のカード情報は消えません）';
  if(k==='new')return (whole?'自分で追加したこのカードを':'自分で追加したこのQRを')+' ごみ箱に入れます。（ごみ箱から もどせます）';
  return ''}
// 25a ごみ箱：行は ［○ えらぶ］＋［サムネ・名前・種類・日時・所属 ＝ タップで なかみ（openTrashItem）］。えらんで まとめて もどす・完全に消す
function openTrash(){const rows=trashList(),m=trashMap(),sel=new Set();
  sheet(`<h3>ごみ箱 <small style="color:var(--mute);font-size:13px">${rows.length}こ</small></h3>
    ${rows.length?`<p class="hint" style="margin:0 0 8px">○ で えらんで まとめて もどす・消す。タップで なかみを見る。</p>
    <div class="trashbox" id="trashbox">${rows.map(a=>{const f=trInfo(a),sub=[f.ser,f.part,f.chara].filter(Boolean).join('・');
      return `<div class="trow" data-id="${esc(a.id)}"><button class="tchk" aria-pressed="false" aria-label="${esc(f.name)}を えらぶ">${ic('check')}</button>
      <button class="tpv" aria-label="${esc(f.name)}（${TR_KIND[f.k]}）の なかみを見る">${trThumb(a)}<span class="tb"><b>${esc(f.name)}</b><span class="tm">${trChip(f.k)}<small>${trWhen(m[a.id])}</small></span>${sub?`<small class="tsub">${esc(sub)}</small>`:''}${f.k==='my'?`<small class="tmy">${trNote(a)}</small>`:''}</span>${ic('next')}</button></div>`}).join('')}</div>
    <div class="row"><button id="tall">ぜんぶえらぶ</button><button id="tback" disabled>もとにもどす</button></div>
    <div class="row"><button id="tc">とじる</button><button class="ok danger" id="tpurge" disabled>完全に消す</button></div>`
    :`<div class="empty" style="padding:20px 0"><b>ごみ箱はからっぽです</b></div><div class="row"><button id="tc">とじる</button></div>`}`,()=>{
    $('tc').onclick=closeSheet;if(!rows.length)return;
    const sync=()=>{$('tback').disabled=$('tpurge').disabled=!sel.size;$('tback').textContent=sel.size?'もとにもどす（'+sel.size+'）':'もとにもどす';
      $('trashbox').querySelectorAll('.trow').forEach(r=>{const on=sel.has(r.dataset.id);r.classList.toggle('on',on);r.querySelector('.tchk').setAttribute('aria-pressed',on)})};
    $('trashbox').onclick=e=>{const r=e.target.closest('.trow');if(!r)return;const id=r.dataset.id;
      if(e.target.closest('.tchk')){sel.has(id)?sel.delete(id):sel.add(id);sync();return}
      if(e.target.closest('.tpv'))openTrashItem(id)};
    $('tall').onclick=()=>{if(sel.size===rows.length)sel.clear();else rows.forEach(a=>sel.add(a.id));sync()};
    $('tback').onclick=()=>{const ids=[...sel];closeSheet();restoreTrash(ids)};
    $('tpurge').onclick=()=>askPurge([...sel],openTrash)})}
// 25a なかみ：大きい絵・QR・種類・所属・消した日時・説明。ここから もどす・完全に消す（完全に消すは 下に はなして置く）
function openTrashItem(id){const a=(S.trashRows||[]).find(x=>x.id===id);if(!a){openTrash();return}
  const f=trInfo(a),qu=trQrSrc(a),note=trNote(a,true);
  const dl=[['種類',trChip(f.k)],['シリーズ',esc(f.ser)],['コーデ',f.k==='fc'||f.k==='save'?'':esc(f.name)],['キャラ',esc(f.chara)],['パーツ',esc(f.part)],['消した日',trWhen(trashMap()[id])]].filter(x=>x[1]);
  sheet(`<h3 class="tvh">${esc(f.name)}</h3>
    <div class="tvpics">${trThumb(a,true)}${qu?`<img class="tvq" src="${esc(qu)}" alt="QR">`:''}</div>
    <dl class="tinfo">${dl.map(([k,v])=>`<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>
    ${note?`<p class="trnote">${note}</p>`:''}
    <div class="row"><button id="tvb">${ic('back')}ごみ箱</button><button class="ok" id="tvr">${ic('undo')}もとにもどす</button></div>
    <button class="trashbtn" id="tvp">${ic('trash')}完全に消す</button>`,()=>{
    $('tvb').onclick=openTrash;
    $('tvr').onclick=()=>{restoreTrash([id]);openTrash()};
    $('tvp').onclick=()=>askPurge([id],()=>openTrashItem(id))})}
// 25a 完全に消す前の 確認（1回だけ）：サムネと名前・「もとに戻せません」。マイコーデは「もとのカード・パーツは残ります」も
function askPurge(ids,back){const rows=(S.trashRows||[]).filter(a=>ids.includes(a.id));if(!rows.length)return;
  const my=rows.some(a=>trKind(a)==='my');
  sheet(`<h3>${rows.length>1?rows.length+'こを ':''}完全に消しますか？</h3>
    <div class="tpl">${rows.slice(0,3).map(a=>{const f=trInfo(a);return `<div class="tpi">${trThumb(a)}<span><b>${esc(f.name)}</b>${trChip(f.k)}</span></div>`}).join('')}${rows.length>3?`<p class="hint" style="margin:2px 0 0">ほか ${rows.length-3}こ</p>`:''}</div>
    <p class="tgone">${ic('trash')}完全に消すと、もとに戻せません。</p>${my?'<p class="trnote">マイコーデは 組み合わせだけ 消えます。<b>もとのカード・パーツは残ります。</b></p>':''}
    <div class="row"><button id="dn">やめる</button><button class="ok danger" id="dy">完全に消す</button></div>`,()=>{
    $('dn').onclick=back;$('dy').onclick=()=>{$('dy').disabled=true;purgeAdded(rows.map(a=>a.id))}})}
// 12b QRクリーニング：写真のままのQRを白黒にして読みなおす。読めたら きれいなQR に、読めなければ白黒の絵におきかえる
function imgFromSrc(src){return new Promise((res,rej)=>{const im=new Image();im.onload=()=>res(im);im.onerror=rej;im.src=src})}
function smallBW(im,max){const sc=Math.min(1,max/Math.max(im.naturalWidth,im.naturalHeight)),w=Math.round(im.naturalWidth*sc),h=Math.round(im.naturalHeight*sc);
  const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(im,0,0,w,h);return cv.toDataURL('image/png')}
async function cleanQr(c,it){const row=(S.added||[]).find(a=>a.id===it.addId);if(!row||!it.qp){toast('このQRは、もうきれいです');return}
  if(!await ensureJsQR()){toast('いまはQRを読めません。電波を確認して、もう一度ためしてください',3600);return}
  toast('クリーニングしています…',6000);
  try{const im=await imgFromSrc(it.qp);let qr='',cl0=null;
    for(const b of [0,-30,30,-60]){const cl=await cleanImage(im,b);if(!cl)continue;if(!cl0)cl0=cl;const got=await decodeAllPlus(cl,()=>{});if(got&&got.length){qr=got[0].qr;break}}
    if(!qr&&!cl0){toast('クリーニングできませんでした');return}
    const nq=qr||('IMG:'+smallBW(cl0,420));
    const pay={id:row.id,series:row.series,name:row.name,coord:row.coord,part:row.part,chara:row.chara,link:row.link,qr:nq,photo:'',thumb:'',group:row.group,ch:!!row.ch};
    await gs('addQr',pay);row.qr=nq;cacheAdded();build();
    const nc=COORD_BY[c.key]||c,ni=qrs(nc).findIndex(x=>x.addId===row.id);if(nc!==c||ni>=0){zc=nc;if(ni>=0)zi=ni}
    renderZoom();refresh();toast(qr?'読めました！きれいなQRにしました':'白黒にして、くっきりさせました（読めるかためしてね）',3600)}
  catch(e){toast('クリーニングできませんでした。電波を確認して、もう一度ためしてください',3600)}}
$('pkx').onclick=endPick;
document.addEventListener('gesturestart',e=>e.preventDefault());
document.addEventListener('touchmove',e=>{if(e.touches&&e.touches.length>1&&!(e.target.closest&&e.target.closest('.crop')))e.preventDefault()},{passive:false});
$('pickbar').querySelectorAll('.pacts button').forEach(b=>b.onclick=()=>doBulk(b.dataset.a));
