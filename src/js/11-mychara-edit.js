// ==== src/js/11-mychara-edit.js：QR を1つ大きく出す・Webフレンドコード・マイキャラの編集（スクショ読みとり・切りぬき） ====
// ⑭ QRは1つだけ大きく出す（となりのQRをまちがえて読ませないよう、ほかは出さない）
// Webフレンドコードは 36a から openScan（画像＋QR）。ここは セーブデータと「きょう使う」の中（TZ：上に何まいめか・下に［前へ］［とじる］［つぎへ］・QR だけ）
function openOneQr(ch,i,a){
  const kind=kindOf(a),tz=!!TZ&&kind==='fc',z=$('zoom');
  if(kind==='fc'&&!tz){openScan(fcPseudo(a,ch));return}
  dropUndo();z.classList.remove('scan','pic');z.classList.add('svmode');z.classList.toggle('svsave',kind==='save');   // 32a セーブデータの QR は 小さく（大きいと ゲーム機で 読めない）
  const who=kind==='fc'?fcWho(a):(ch&&ch.name||'');
  const icon=kind==='fc'?charaChipIcon(who,new Map(myCharas().map((x,j)=>[x.name,{ch:x,i:j}]))):svIcon(ch,i);
  z.innerHTML=`${tz?tzCount():''}<div class="svzh">${icon}<div><b>${esc(kind==='fc'?(a.coord||who||''):(ch.name||'マイキャラ'))}</b><small>${kind==='fc'?'Webフレンドコード'+(who?'・'+esc(who):''):'セーブデータ'}</small></div></div>
    ${a.qr?`<div class="holo"><div class="in"><img src="${charaQrUrl(a.qr)}" alt="QR"></div></div>`:''}
    ${tz?tzNav():`<div class="zs"><button id="zx">${ic('x')}とじる</button></div>`}`;
  z.classList.add('open');z.scrollTop=0;z.dataset.fc='';keepAwake(true);
  if(tz){bindTzNav();return}
  $('zx').onclick=closeZoom;
}
// ---------- 36a スキャン用の画面（マイキャラの一覧・関連から 1タップ）----------
// 上から：× 名前 ⋮ → カードの画像 → 大きい QR（ここまで スクロールなし）→ 下に 関連（おすと とじずに その場で 入れかわる）。
// x＝Webフレンドコード（fcPseudo）か コーデ（COORDS）。QR が いくつもある マイコーデは 1つだけ 大きく出し、下の チップで かえる（⑭ となりの QR を 読ませない）
let SCAN=null;
function scanQrs(x){return x._fc?(x._fc.qr?[{src:charaQrUrl(x._fc.qr),ph:x._fc.qr.startsWith('IMG:'),lbl:'',ng:''}]:[])
  :qrs(x).filter(hasQr).map(it=>({src:qrSrc(it),ph:!!it.qp,lbl:x.cardQrs.includes(it)?cardLabel(it):(it.part?partLabel(it.part):(it.name||'QR')),ng:ngOf(x,it)}))}
function openScan(x){
  dropUndo();const fc=x._fc||null,z=$('zoom'),l=scanQrs(x),pic=picTag(x,'カードの画像'),who=String((fc?fcWho(fc):x.chara)||'').trim();
  const nm=fc?String(fc.coord||'').trim():nameOf(x),look=!!fc&&!fc.qr&&!!fc.thumb&&!FC_TRIED.has(fcTryKey(fc));
  SCAN=x;z.classList.remove('svsave','tz','pic');z.classList.add('svmode','scan');z.classList.toggle('noqr',!l.length);z.classList.toggle('many',l.length>1);
  z.innerHTML=`<div class="scfv"><div class="schd"><button id="zx" aria-label="とじる">${ic('x')}</button>
      <div class="scnm"><b>${esc(nm||who||'なまえなし')}</b>${who&&nm?`<small><i class="dot" style="${cvar(who)}"></i>${esc(who)}</small>`:''}</div>
      <button id="zmore" aria-label="なおす・お気に入り などのメニュー">${ic('more')}</button></div>
    ${pic?`<button class="scpic" id="scpic" aria-label="画像を大きく・もどす">${pic}</button>`:''}
    ${l.length?`<div class="holo"><div class="in"><img id="scq" alt="QR"><span class="ngmark big" id="scng" hidden></span></div></div>`
      :`<p class="fcqrst" id="fczst">${look?FCZ_READ:FCZ_NG}</p>`}
    ${l.length>1?`<div class="scparts" id="scparts" role="group" aria-label="出す QR">${l.map((q,i)=>`<button data-q="${i}">${esc(q.lbl)}</button>`).join('')}</div>`:''}</div>
    <div id="screl"></div>`;
  const show=n=>{const q=l[n],im=$('scq');im.src=q.src;im.className=q.ph?'ph':'';z.querySelector('.holo').classList.toggle('ng',!!q.ng);
    const m=$('scng');m.hidden=!q.ng;m.className='ngmark big'+(q.ng&&q.ng!=='商標'?' rd':'');m.textContent=q.ng==='商標'?'使用不可':q.ng?'読めなかった':'';
    if($('scparts'))$('scparts').querySelectorAll('button').forEach((b,i)=>{b.setAttribute('aria-pressed',i===n);if(i===n){const p=b.parentNode;p.scrollLeft=b.offsetLeft-p.offsetLeft-(p.clientWidth-b.offsetWidth)/2}})};
  z.classList.add('open');z.scrollTop=0;z.dataset.fc=fc?fc.id:'';if(l.length)show(0);keepAwake(true);
  $('zx').onclick=closeZoom;$('zmore').onclick=()=>scanMenu(x);
  if($('scpic')&&l.length)$('scpic').onclick=()=>z.classList.toggle('pic');
  if($('scparts'))$('scparts').onclick=e=>{const b=e.target.closest('[data-q]');if(b)show(+b.dataset.q)};
  if(look)fcReadThumb(x._ch,0,fc);
  // 関連は QR を出したあとで（さがす時間のぶん QR が おくれないように）
  setTimeout(()=>{if(SCAN!==x||!$('screl'))return;$('screl').innerHTML=fc&&!nm?'':relSectionHtml(x);
    $('screl').querySelectorAll('[data-rel]').forEach(b=>b.onclick=()=>{const y=scanOf(b.dataset.rel);if(y)openScan(y)})},0);
}
const scanOf=k=>String(k).startsWith('FC:')?fcCoords().find(x=>x.key===k):COORD_BY[k];
// ⋮：QR を見せるのに いらないものは ぜんぶ ここ
function scanMenu(x){const fc=x._fc||null,my=!fc&&x.series==='マイコーデ',ids=fc?[fc.id]:my?addedIdsOf([x]):[],b=(id,icon,t,more)=>`<button class="bact" id="${id}" ${more||''}>${ic(icon)}<span>${t}</span></button>`;
  const favIn=on=>`${ic('heart')}<span>${on?'お気に入りから外す':'お気に入りに入れる'}</span>`,pinIn=on=>`${ic(on?'check':'pin')}<span>${on?'「きょう使う」から外す':'「きょう使う」に入れる'}</span>`;
  sheet(`<h3>${esc(fc?(fc.coord||fcWho(fc)||'Webフレンドコード'):(nameOf(x)||'名前なし'))}</h3><div class="bacts">
    ${fc?b('zed','pen','なおす'):b('zview','cards','くわしい画面（QR追加・名前・タグ）')}
    ${fc?'':`<button class="bact" id="zfav" aria-pressed="${!!cstate(x).fav}">${favIn(cstate(x).fav)}</button>`}
    <button class="bact" id="zpin" aria-pressed="${isToday(x.key)}">${pinIn(isToday(x.key))}</button>
    ${ids.length?b('ztrash','trash','ごみ箱へ'):''}</div>`,()=>{
    if($('zed'))$('zed').onclick=()=>{closeZoom();editFc(x._ch,(S.added||[]).find(a=>a.id===fc.id)||fc)};
    if($('zview'))$('zview').onclick=()=>{closeSheet();closeZoom();if(!$('view').classList.contains('open'))shown=shown.filter(y=>!y._fc);openRelKey(x.key)};
    if($('zfav'))$('zfav').onclick=()=>{const on=!cstate(x).fav;setC(x,{fav:on});$('zfav').setAttribute('aria-pressed',on);$('zfav').innerHTML=favIn(on)};
    bindTodayBtn($('zpin'),x.key,pinIn);
    if($('ztrash'))$('ztrash').onclick=()=>askTrash(fc?'このWebフレンドコードを ごみ箱に入れる？':'このマイコーデを ごみ箱に入れる？',coordImg(x)||(fc&&fc.qr?qrDataUrl(fc.qr):''),ids,null,closeZoom)})}
// 35a 画像から読んだ QR のうち、フレンドコードかもしれないもの。
// 公式アイテムの QR は 40バイトの バイナリ・フレンドコードは 文字だけ。登録ずみの セーブデータの QR も 入れない（まちがえて 人に見せないよう）
const isTextQr=q=>{try{return /^[\x20-\x7e]+$/.test(atob(q))}catch(e){return false}};
const isSaveQr=q=>(S.added||[]).some(a=>isCharaRow(a)&&kindOf(a)==='save'&&a.qr===q);
const fcQrsOf=got=>got.filter(g=>isTextQr(g.qr)&&!isSaveQr(g.qr));
// 35a 前に 画像だけで入れた行：おしたとき 保存してある画像から QR を読む。1つに きまったときだけ 出して、その行に おぼえる。読めなければ 画像のまま（この起動中は もう読まない）
const FC_TRIED=new Set(),fcTryKey=a=>a.id+':'+String(a.thumb||'').length;
const FCZ_READ=`${ic('qr')}画像の QR を しらべています…`,FCZ_NG='QR は まだありません（右上の メニューから 入れられます）';
async function fcReadThumb(ch,i,a){
  const k=fcTryKey(a);FC_TRIED.add(k);let got=[];
  try{const im=new Image();im.src=a.thumb;await im.decode();got=fcQrsOf(await decodeShot(im))}catch(e){got=[]}
  if(typeof jsQR!=='function')FC_TRIED.delete(k);   // 読む部品が まだない（電波なし）→ つぎに おしたとき もう一度
  const z=$('zoom'),here=()=>z.classList.contains('open')&&z.classList.contains('svmode')&&z.dataset.fc===a.id;
  if(got.length!==1){if(here()&&$('fczst'))$('fczst').textContent=FCZ_NG;return}
  const qr=got[0].qr,row=()=>(S.added||[]).find(x=>x.id===a.id),r=row();
  if(!r||r.qr||r.thumb!==a.thumb)return;   // 読んでいるあいだに 消した・なおした
  r.qr=qr;if(here())openOneQr(ch,i,r);
  try{await gs('addQr',{id:r.id,series:r.series,name:r.name||'',coord:r.coord||'',part:r.part,chara:r.chara||'',link:r.link||'',qr,photo:'',thumb:r.thumb,group:r.group||'',ch:!!r.ch});
    const w=row();if(w){w.qr=qr;cacheAdded();build();if(U.tab==='coords'&&U.ser==='マイキャラ'&&!U.reorder)refresh()}
  }catch(e){FC_TRIED.delete(k)}   // 保存できなくても QR は 出ている（つぎの同期で 消えたら、おしたとき もう一度 読む）
}
// Webフレンドコードをたす・なおす：名前（コーデ）と、キャラ（選択中のキャラがあれば自動紐づけ）
// 30a 画像1まいで入れる（使う人の要望）：Webフレンドコードの画像をえらぶ → 切りぬく → その画像のまま保存。
// QR は 同じ画像から うらで自動で読む（読めたら いっしょに保存・読めなくても 画像だけで保存できる）。前の「写真」と「QRのスクショ」を べつべつに えらぶ形は やめた
function fcCrop(im,q){const S0=280,R=4/3,Sh=S0*R,W=im.naturalWidth,H=im.naturalHeight,base=Math.max(S0/W,Sh/H);
  if(!q)return {im,S:S0,R,base,z:1,x:0,y:0};
  // 38a 公式の画面の スクショなら カードだけに ぴったり
  const b=fcCardBox(im,q);if(b&&b.sure)return fcBoxCrop(im,b);
  // フレコのカードは QR の上に キャラの絵。QR の 2.6こ分 上から QR の下までが 入るように
  const cy=(q.y-q.h*0.95)*H,z=Math.min(4,Math.max(1,Sh/(q.h*H*3.4*base))),s=base*z;
  return {im,S:S0,R,base,z,x:(W/2-q.x*W)*s,y:(H/2-cy)*s}}
function fcNameCands(v,chara){const w=norm(v);if(!w)return '';const seen=new Set([w]),who=charaKey(chara||'');   // もう同じ名前なら 出さない
  const l=COORDS.filter(x=>!x.loose&&x.series!==CHARA_SER).concat(fcCoords()).filter(x=>norm(x.name).includes(w))
    .map((x,i)=>[x,(who&&charaKey(x.chara)===who?0:2)+(norm(x.name).startsWith(w)?0:1),i]).sort((a,b)=>a[1]-b[1]||a[2]-b[2]).map(a=>a[0])
    .filter(x=>{const k=norm(x.name);if(seen.has(k))return false;seen.add(k);return true}).slice(0,8);
  return l.length?`<div class="clist">${l.map(x=>`<button class="citem" data-n="${esc(x.name)}">${picTag(x,'')||'<span></span>'}<span>${esc(x.name)}</span></button>`).join('')}</div>`:''}
// 行の name（どの マイキャラの ものか）：キャラが マイキャラなら その名前、公式キャラなら はじめの マイキャラ
const fcSaveName=(accs,who,row)=>accs.some(x=>x.name===who)?who:row&&row.name?row.name:(accs[0]&&accs[0].name)||who||'マイキャラ';
function editFc(ch,row,preChara,lockChara){
  const accs=myCharas();
  const fcRows=(S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc').map(fcWho).filter(Boolean);
  const o={qr:row?row.qr:'',coord:row?(row.coord||''):'',chara:row?(fcWho(row)):(preChara||''),thumb:row?(row.thumb||''):'',
    crop:null,pick:null,src:null,qrSt:'',pickQ:null,got:[],ask:false,old:false,back:null,wait:null,done:null};let busy=false,reading=false;
  const whoL=[...new Set([...accs.map(x=>x.name).filter(Boolean),...fcRows,...CHARAS.map(baseChara),...MOB_CHARAS,...userCharas(),...(o.chara?[o.chara]:[])])];
  const mine=()=>$('scrim').classList.contains('open')&&!!$('sheet').querySelector('[data-fcedit]');
  // 35a QR が1つなら 画像と いっしょに入れる（聞かない）。2つ以上 うつっているときだけ、このあと「どれ？」と きく
  const qrLine=()=>o.qrSt==='reading'?`${ic('qr')}QRをしらべています…（このまま切りぬいて だいじょうぶ）`
    :o.qrSt==='ok'&&o.got.length>1?`${ic('qr')}QRが ${o.got.length}こ あります（このあと きくね）`
    :o.got.length===1?`${ic('check')}画像と QR を入れます`
    :o.qrSt?`${ic('check')}画像のまま入れます`:'';
  // 画像をえらんだら：切りぬきへ。QR は うらで読む（読みおわったとき まだ 切りぬき中で 指でうごかしていなければ、QR のまわりに 合わせなおす）
  // 35a 画像をかえたら QR も その画像のものに（前の画像の QR を のこすと、ちがう衣装の QR を 見せてしまう）。読めなかったら 前の QR を のこすか きく
  const applyQr=()=>{if(!o.src||o.qrSt==='reading'||o.done===o.src)return;o.done=o.src;
    if(o.got.length>1)o.ask=true;else if(o.got.length===1)o.qr=o.got[0].qr;else if(o.qr)o.old=true};
  const pickImg=async f=>{keep();let im;try{im=await readImage(f)}catch(e){toast('画像を開けませんでした');return}
    o.back={src:o.src,got:o.got,pickQ:o.pickQ,qrSt:o.qrSt};
    o.pick=im;o.src=im;o.pickQ=null;o.got=[];o.ask=false;o.old=false;o.qrSt='reading';o.crop=fcCrop(im,null);draw();
    o.wait=(async()=>{let got=[];try{got=await decodeShot(im)}catch(e){got=[]}
      if(o.src!==im||!mine())return;   // やめた・べつの画像にした
      keep();o.got=fcQrsOf(got).sort((p,r)=>(p.y-r.y)||(p.x-r.x));o.qrSt=o.got.length?'ok':'ng';
      const q=o.got.length===1?o.got[0]:null;o.pickQ=q;   // QR が1つなら そのまわり（フレコの カード）に 合わせて 切りぬきを はじめる
      if(o.crop){if(q&&o.pick===im&&!o.crop.moved){o.crop=fcCrop(im,q);draw()}else{const el=$('fcqrst');if(el)el.innerHTML=qrLine()}}
      else{applyQr();draw()}})()};
  const keep=()=>{if(!$('fcn'))return;o.coord=$('fcn').value.trim();if($('fcwx')){const xv=$('fcwx').value.trim();if(xv)o.chara=xv}};
  const draw=()=>{const keepY=$('scrim').classList.contains('open')?$('sheet').scrollTop:0;
    if(o.crop){sheet(`<h3 data-fcedit>画像を切りぬく</h3><div class="svform"><div class="crop fcrop" id="fccrop" style="aspect-ratio:1/${o.crop.R}"><img alt=""></div>
        <input type="range" id="fczoom" min="1" max="4" step="0.01" value="${o.crop.z}" aria-label="画像の大きさ">
        <p class="hint" style="margin:0;text-align:center">ドラッグで位置、バー（2本指）で大きさを合わせてね</p>
        <p class="fcqrst" id="fcqrst">${qrLine()}</p></div>
      <div class="row"><button id="fccc">やめる</button><button class="ok" id="fccok">この画像にする</button></div>`,()=>{
      const cr=o.crop,box=$('fccrop'),zoomTo=bindCrop(box,cr);
      box.addEventListener('pointerdown',()=>{cr.moved=true});
      $('fczoom').oninput=e=>{cr.moved=true;zoomTo(+e.target.value)};
      $('fccc').onclick=()=>{o.crop=null;o.pick=null;if(o.back)Object.assign(o,o.back);o.back=null;draw()};
      $('fccok').onclick=()=>{let u='';try{u=cropOut(cr,{w:cr.R<1?520:420,max:42000})}catch(e){u=''}
        if(!u){toast('この画像は入れられませんでした');return}
        o.thumb=u;o.crop=null;o.back=null;applyQr();if(o.qrSt==='ok'&&o.got.length>1)o.ask=true;draw()}});return}
    if(o.old){sheet(`<h3 data-fcedit>この画像から QR を読めませんでした</h3>
        <p class="hint" style="margin:0 0 10px">前に入れた QR が あります。この画像の QR と おなじ？</p>
        <button class="wide" id="fcokeep">${ic('check')}おなじ（前の QR を のこす）</button>
        <button class="wide" id="fcodrop" style="margin-top:8px">${ic('cards')}ちがう（画像だけにする）</button>`,()=>{
      $('fcokeep').onclick=()=>{o.old=false;draw()};$('fcodrop').onclick=()=>{o.old=false;o.qr='';draw()}});return}
    // 30b QR が いくつも うつっている画像（ゆずり など）：フレンドコードの QR だけ すぐ出せるようにするか きく。
    // 「いいえ」＝画像だけ。「はい」＝その場で どれかを えらぶ（1タップ）。えらんだ QR は 画像の［フレンドコードのQR］ボタンで 出る
    if(o.ask){sheet(`<h3 data-fcedit>QRが ${o.got.length}こ うつっています</h3>
        <p class="hint" style="margin:0 0 10px">フレンドコードの QR だけ、すぐ出せるようにする？</p>
        <button class="wide" id="fcano">${ic('cards')}いいえ（画像だけで入れる）</button>
        <h4>はい → どれが フレンドコードの QR？</h4>
        <div class="fcqpick">${o.got.map((q,i)=>`<button class="fcqp" data-q="${i}" aria-label="${i+1}ばんめの QR（${posWord(q)}）"><img src="${locThumb(o.src,q)}" alt=""><span>${posWord(q)}</span></button>`).join('')}</div>`,()=>{
      $('fcano').onclick=()=>{o.ask=false;o.qr='';draw()};
      $('sheet').querySelectorAll('.fcqp').forEach(b=>b.onclick=()=>{const q=o.got[+b.dataset.q];if(!q)return;o.qr=q.qr;o.ask=false;draw();toast('フレンドコードの QR を おぼえました')})});return}
    const locked=!!(lockChara&&o.chara&&!row);
    sheet(`<h3 data-fcedit>${row?'Webフレンドコードをなおす':'Webフレンドコード追加'}</h3>
      <div class="fcedit"><label class="fcph big">${o.thumb?`<img src="${esc(o.thumb)}" alt="Webフレンドコードの画像">`:`<span class="ph">${ic('camera')}<br>画像</span>`}<input type="file" accept="image/&#42;" id="fcp" hidden></label>
        <div class="fcqr">${o.qr?`<img src="${charaQrUrl(o.qr)}" alt="QR">`:`<span class="ph">${reading||o.qrSt==='reading'?'QRを読みとり中…':o.thumb?'QRなし<br><small>画像だけで使えます</small>':'QRまだ'}</span>`}</div></div>
      ${o.thumb?`<div class="fcbtns">${o.src?`<button class="slbtn" id="fcre">${ic('cards')}切りぬきなおす</button>`:''}
          <label class="slbtn">${ic('camera')}画像をかえる<input type="file" accept="image/&#42;" id="fcp2"></label>
          <label class="slbtn">${ic('qr')}${reading?'読みとり中…':o.qr?'QRをかえる':'QRだけ べつの画像から'}<input type="file" accept="image/&#42;" id="fcf" ${reading?'disabled':''}></label></div>`
        :`<button class="wide pick pink">${ic('camera')}Webフレンドコードの画像をえらぶ<input type="file" accept="image/&#42;" id="fcp3"></button>
          <p class="hint" style="margin:6px 2px 0">画像のまま入れられます（切りぬきできます）。QR も 同じ画像から 自動で読みます</p>`}
      <h4>コーデのなまえ <small>じゆうに書けます</small></h4><input autocomplete="off" class="field" id="fcn" type="text" value="${esc(o.coord)}" placeholder="例：フレッシュレモンピンク（なくてもOK）"><div id="fcnc"></div>
      ${locked?charaLock(o.chara)
        :`<h4>キャラ</h4><div class="opts" id="fcw">${whoL.map(x=>`<button class="opt sm" data-v="${esc(x)}" aria-pressed="${o.chara===x}">${esc(x)}</button>`).join('')}</div>
          <input autocomplete="off" class="field sm" type="text" id="fcwx" value="${esc(o.chara&&!whoL.includes(o.chara)?o.chara:'')}" placeholder="ほかのキャラ名を入れる" style="margin-top:6px">`}
      <div class="row">${row?`<button class="danger" id="fcdel">消す</button>`:`<button id="fcc">やめる</button>`}<button class="ok" id="fcok" ${(o.qr||o.thumb)&&!busy?'':'disabled style="opacity:.4"'}>${busy?'保存中…':'保存'}</button></div>`,()=>{
      if(keepY)$('sheet').scrollTop=keepY;
      ['fcp','fcp2','fcp3'].forEach(id=>{if($(id))$(id).onchange=e=>{const f=e.target.files[0];if(f)pickImg(f)}});
      // 35a 名前の候補（図鑑・マイコーデ・ほかの フレンドコード）。候補の所だけ 入れかえる（30a：入力欄を 作りなおすと 変換中の文字が こわれる）
      $('fcn').oninput=()=>{$('fcnc').innerHTML=fcNameCands($('fcn').value,o.chara)};
      $('fcnc').onclick=e=>{const b=e.target.closest('.citem');if(!b)return;$('fcn').value=b.dataset.n;$('fcnc').innerHTML='';keep()};
      if($('fcre'))$('fcre').onclick=()=>{keep();o.back=null;o.crop=fcCrop(o.src,o.pickQ);o.pick=o.src;draw()};
      if($('fcf'))$('fcf').onchange=async e=>{const f=e.target.files[0];if(!f)return;keep();reading=true;draw();
        try{const im=await readImage(f);const got=await decodeShot(im);
          reading=false;if(!mine())return;const g=fcQrsOf(got)[0];if(g){o.qr=g.qr;toast('読みとりました')}else toast('QRを読みとれませんでした');draw()}catch(err){reading=false;if(mine())draw();toast('画像を開けませんでした')}};
      if($('fcw'))$('fcw').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;keep();o.chara=o.chara===b.dataset.v?'':b.dataset.v;draw()};
      if($('fcwx'))$('fcwx').oninput=e=>{const v=e.target.value.trim();o.chara=v;$('sheet').querySelectorAll('#fcw .opt').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.v===v)))};
      if($('fcc'))$('fcc').onclick=closeSheet;
      if($('fcdel'))$('fcdel').onclick=()=>{keep();askTrash('このWebフレンドコードを ごみ箱に入れる？',row.thumb||(row.qr?qrDataUrl(row.qr):''),[row.id],()=>editFc(ch,row,preChara,lockChara))};   // 25a 消す前に 確認（セーブデータは消えない）
      $('fcok').onclick=async()=>{if(!(o.qr||o.thumb)||busy)return;keep();busy=true;draw();
        if(o.qrSt==='reading'&&o.wait){await o.wait;if(!mine())return;if(o.ask||o.old){busy=false;draw();return}}   // QR を 読みおわってから 保存
        const pay={series:CHARA_SER,name:fcSaveName(accs,o.chara,row),coord:o.coord,part:'フレコ',chara:o.chara,link:'',qr:o.qr,photo:'',thumb:o.thumb,group:'',ch:false};
        let saved=row;try{if(row){pay.id=row.id;await gs('addQr',pay);Object.assign(row,pay)}else{const id=await gs('addQr',pay);saved={...pay,id,created:Date.now()};S.added=[...(S.added||[]),saved]}
          cacheAdded();build();mcShow(fcPseudo(saved,null));closeSheet();refresh();toast('保存しました')}catch(err){busy=false;if(mine())draw();toast('保存できませんでした。電波を確認して、もう一度ためしてください')}};
    })};
  draw();
}
// QRを出しているあいだは、画面が暗くならないようにする（できる機種だけ）
let wakeLock=null;
async function keepAwake(on){try{if(on){if(!wakeLock&&navigator.wakeLock)wakeLock=await navigator.wakeLock.request('screen')}else if(wakeLock){const w=wakeLock;wakeLock=null;await w.release()}}catch(e){wakeLock=null}}
function closeZoom(){TZ=null;SCAN=null;$('zoom').classList.remove('open','svmode','svsave','tz','scan','pic','noqr','many');keepAwake(false)}
function openCharaQr(i,kind){
  const l=myCharas(),ch=l[i];if(!ch)return;if(!ch[kind])kind=ch.save?'save':'fc';const a=ch[kind];if(!a)return;
  dropUndo();const z=$('zoom');z.classList.remove('scan','pic');z.classList.add('svmode');z.classList.toggle('svsave',kind==='save');
  z.innerHTML=`<div class="svzh">${svIcon(ch,i)}<div><b>${esc(ch.name||'マイキャラ')}</b><small>${kind==='fc'?'Webフレンドコード':'セーブカード'}</small></div></div>
    ${ch.save&&ch.fc?`<div class="zseg" role="group" aria-label="出すQR">${['save','fc'].map(k=>`<button data-k="${k}" aria-pressed="${k===kind}">${KIND[k].label}</button>`).join('')}</div>`:''}
    <div class="holo"><div class="in"><img src="${charaQrUrl(a.qr)}" alt="${esc(ch.name||'')}の${KIND[kind].label}のQR"></div></div>
    ${l.length>1?`<div class="svpick">${l.map((x,j)=>`<button data-j="${j}" aria-pressed="${j===i}">${svIcon(x,j)}<span>${esc(x.name||'マイキャラ')}</span></button>`).join('')}</div>`:''}
    <div class="zs"><button id="zx">${ic('x')}とじる</button></div>`;
  z.classList.add('open');keepAwake(true);
  $('zx').onclick=closeZoom;
  z.querySelectorAll('.zseg button').forEach(b=>b.onclick=()=>openCharaQr(i,b.dataset.k));
  z.querySelectorAll('.svpick button').forEach(b=>b.onclick=()=>openCharaQr(+b.dataset.j,kind));
}
// アイコンを丸く切りぬく（ドラッグで位置、2本指かバーで大きさ）
function bindCrop(box,cr){
  // 30a たて長の わく（Webフレンドコードの 切りぬき .fcrop）でも使う：高さは box の高さ（丸い アイコンは 同じ＝R 1）
  const im=cr.im,W=im.naturalWidth,H=im.naturalHeight,S0=box.clientWidth||240,Sh=box.clientHeight||S0,base=Math.max(S0/W,Sh/H);
  if(cr.S&&cr.S!==S0){const r=S0/cr.S;cr.x*=r;cr.y*=r}cr.S=S0;cr.R=Sh/S0;cr.base=base;
  const img=box.querySelector('img');img.src=im.src;
  const fit=()=>{const s=base*cr.z,hw=W*s/2,hh=H*s/2;cr.x=Math.min(hw-S0/2,Math.max(S0/2-hw,cr.x));cr.y=Math.min(hh-Sh/2,Math.max(Sh/2-hh,cr.y));
    img.style.width=W*s+'px';img.style.height=H*s+'px';img.style.transform=`translate(${cr.x-W*s/2}px,${cr.y-H*s/2}px)`};
  const zoomTo=z=>{z=Math.min(4,Math.max(1,z));cr.x*=z/cr.z;cr.y*=z/cr.z;cr.z=z;fit();const r=$('svzoom');if(r)r.value=z};
  const pts=new Map();let last=0;
  box.onpointerdown=e=>{e.preventDefault();try{box.setPointerCapture(e.pointerId)}catch(_){}pts.set(e.pointerId,{x:e.clientX,y:e.clientY});last=0};
  box.onpointermove=e=>{const p=pts.get(e.pointerId);if(!p)return;
    if(pts.size===1){cr.x+=e.clientX-p.x;cr.y+=e.clientY-p.y}
    pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pts.size===2){const [a,b]=[...pts.values()],d=Math.hypot(a.x-b.x,a.y-b.y);if(last)zoomTo(cr.z*d/last);last=d}
    fit()};
  box.onpointerup=box.onpointercancel=e=>{pts.delete(e.pointerId);last=0};
  fit();return zoomTo;
}
// opt：w＝出す絵の よこ（たては わくと 同じ比）、max＝文字数の上限（サーバーは 45000 未満しか のこさない）。入らなければ 小さくして もう一度
function cropOut(cr,opt){opt=opt||{};
  const O=opt.w||240,Oh=Math.round(O*(cr.R||1)),max=opt.max||30000,k=O/cr.S,s=cr.base*cr.z*k,W=cr.im.naturalWidth,H=cr.im.naturalHeight;
  const cv=document.createElement('canvas');cv.width=O;cv.height=Oh;const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,O,Oh);g.imageSmoothingQuality='high';
  g.drawImage(cr.im,O/2+cr.x*k-W*s/2,Oh/2+cr.y*k-H*s/2,W*s,H*s);
  let q=0.86,u=cv.toDataURL('image/jpeg',q);while(u.length>max&&q>0.4){q-=0.1;u=cv.toDataURL('image/jpeg',q)}
  if(u.length>max&&opt.w&&O>200)return cropOut(cr,{w:Math.round(O*0.8),max});
  return u;
}
// フレコのカードは、QRの上にキャラの絵がある。その絵のあたりを、アイコンの切りぬきの始めの位置にする
function artCrop(im,q){
  const S0=240,W=im.naturalWidth,H=im.naturalHeight,base=Math.max(S0/W,S0/H);
  const cy=q.y-q.h*2.05;if(cy<0.03)return null;
  const d=Math.max(8,q.h*H*1.05),z=Math.min(4,Math.max(1,S0/d/base)),s=base*z;
  return {im,S:S0,base,z,x:(W/2-q.x*W)*s,y:(H/2-cy*H)*s};
}
function openCharaEdit(ch,first){
  const all=myCharas(),idx=ch?all.findIndex(x=>x.key===ch.key):all.length;
  // 21a 着せ替えの Webフレンドコード（コーデ名がある・ほかのキャラ＝公式キャラなどに着せた行）は、このキャラの「Webフレンドコード」のわくに入れない。
  // 保存で名前・アイコンを そろえるときも、コーデ名・キャラ・コーデの写真は のこす（前は空にしていて、公式キャラに着せた記録が「なまえなし」で マイキャラへ うつった）
  const dressed=a=>kindOf(a)==='fc'&&(!!String(a.coord||'').trim()||(!!a.chara&&norm(a.chara)!==norm(ch&&ch.name)));
  const keepDressed=(a,nm)=>dressed(a)?{coord:a.coord||'',chara:norm(a.chara)===norm(ch&&ch.name)?nm:(a.chara||''),thumb:a.thumb||''}:{};
  const mineRow=k=>!ch?null:k==='fc'?ch.rows.find(a=>kindOf(a)==='fc'&&!dressed(a))||null:ch[k];
  const slot=k=>{const r=mineRow(k);return {qr:r?r.qr:'',row:r,im:null,q:null}};
  const st={name:ch?ch.name:'',thumb:ch?ch.thumb:'',slots:{save:slot('save'),fc:slot('fc')},reading:'',msg:'',crop:null,busy:false,ask:false};
  const tok='m'+Date.now().toString(36)+Math.random().toString(36).slice(2,6);
  const mine=()=>$('scrim').classList.contains('open')&&!!document.querySelector('#sheet [data-sv="'+tok+'"]');
  const keep=()=>{if(!mine())return;const f=$('svname');if(f)st.name=f.value};
  const slotBox=k=>{const s=st.slots[k],K=KIND[k];
    return `<div class="slot ${s.qr?'ok':''}"><div class="slh"><b>${k==='fc'?'Webフレンドコード':'セーブカード'}</b>${useTag(K.use)}</div>
      ${s.qr?`<div class="slok">${ic('check')}<span>${s.row&&s.row.qr===s.qr?'入っています':'QRを読みとりました'}</span>
          <label class="slbtn">とりかえる<input type="file" accept="image/&#42;" id="mf_${k}"></label><button class="slbtn" data-rm="${k}">外す</button></div>`
        :`<button class="wide pick slpick">${ic('camera')}${st.reading===k?'読みとり中…':K.label+'のスクショをえらぶ'}<input type="file" accept="image/&#42;" id="mf_${k}" ${st.reading?'disabled':''}></button>
          <p class="hint" style="margin:6px 2px 0">${K.how}</p>`}</div>`};
  const draw=()=>{
    const head=`<h3 data-sv="${tok}">${ch?`${esc(ch.name||'マイキャラ')}をへんしゅう`:'マイキャラをついか'}</h3>`;
    if(st.ask){sheet(`${head}<p style="margin:0 0 4px;line-height:1.7">「${esc(ch.name||'マイキャラ')}」をこのアプリから消しますか？<br><span class="hint">セーブカードとWebフレンドコードが消えます。ゲームのデータは消えません。あとでスクショからもう一度入れられます。</span></p>
      <div class="row"><button id="svn">やめる</button><button class="ok" id="svy" style="background:#C9264C">消す</button></div>`,()=>{
      $('svn').onclick=()=>{st.ask=false;draw()};
      $('svy').onclick=async()=>{let n=0;try{for(const a of ch.rows){await gs('deleteQr',a.id);S.added=S.added.filter(x=>x!==a);n++}cacheAdded();closeSheet();refresh();toast('消しました')}
        catch(e){if(n){cacheAdded();refresh()}toast('消せませんでした。電波を確認して、もう一度ためしてください')}}});return}
    if(st.crop){sheet(`${head}<div class="svform"><div class="crop" id="svcrop"><img alt=""></div>
        <input type="range" id="svzoom" min="1" max="4" step="0.01" value="${st.crop.z}" aria-label="アイコンの大きさ">
        <p class="hint" style="margin:0;text-align:center">ドラッグで位置、バー（2本指）で大きさを合わせてね</p></div>
      <div class="row"><button id="svcc">やめる</button><button class="ok" id="svcok">このアイコンにする</button></div>`,()=>{
      const zoomTo=bindCrop($('svcrop'),st.crop);
      $('svzoom').oninput=e=>zoomTo(+e.target.value);
      $('svcc').onclick=()=>{st.crop=null;draw()};
      $('svcok').onclick=()=>{st.thumb=cropOut(st.crop);st.crop=null;draw()}});return}
    const fcArt=st.slots.fc.im&&st.slots.fc.q&&artCrop(st.slots.fc.im,st.slots.fc.q);
    sheet(`${head}
      <div class="svform">${svIcon({name:st.name,thumb:st.thumb},idx)}
        <div class="icbtns"><label class="slbtn">${ic('camera')}${st.thumb?'アイコンをかえる':'アイコンの画像をえらぶ'}<input type="file" accept="image/&#42;" id="svicon"></label>
          ${fcArt?`<button class="slbtn" id="svart">${ic('cards')}カードの絵から</button>`:''}</div></div>
      <h4>キャラの名前</h4><input autocomplete="off" class="field" type="text" id="svname" maxlength="16" value="${esc(st.name)}" placeholder="例：ゆーたん" aria-label="キャラの名前">
      ${slotBox('save')}${slotBox('fc')}
      ${st.msg?`<p class="svmsg">${esc(st.msg)}</p>`:''}
      <div class="row"><button id="svx">やめる</button><button class="ok" id="svsave" ${st.busy||st.reading?'disabled style="opacity:.4"':''}>${st.busy?'保存中…':'保存する'}</button></div>
      ${ch?`<button class="svdel" id="svdel">${ic('x')}このマイキャラを消す</button>`:''}`,bindForm);
  };
  const readSlot=async(k,f)=>{keep();st.reading=k;st.msg='';draw();
    let im=null,got=[];
    const text=g=>{try{return ALNUM.test(atob(g.qr))}catch(_){return false}};
    try{im=await readImage(f);got=await decodeShot(im)}catch(err){got=[]}
    st.reading='';if(!mine())return;
    if(!got.length){st.msg='QRが読みとれませんでした。QRが大きくうつったスクショでためしてね。';draw();return}
    const pick=(got.filter(text).length?got.filter(text):got).sort((p,q)=>q.w*q.h-p.w*p.h)[0];
    const o2=k==='save'?'fc':'save';
    if(st.slots[o2].qr===pick.qr){st.msg=`このQRは、${KIND[o2].label}に入れたものと同じです。`;draw();return}
    const dup=(S.added||[]).filter(isCharaRow).find(a=>a.qr===pick.qr&&!(ch&&ch.rows.includes(a)));
    if(dup){st.msg=`このQRは「${dup.name}」の${KIND[kindOf(dup)].label}として、もう入っています。`;draw();return}
    st.slots[k]={...st.slots[k],qr:pick.qr,im:k==='fc'?im:null,q:k==='fc'?pick:null};
    // フレコのカードの絵から、アイコンを自動でつくる（アイコンがまだないとき）
    if(k==='fc'&&!st.thumb){const cr=artCrop(im,pick);if(cr)try{st.thumb=cropOut(cr)}catch(e){}}
    draw();toast(`${KIND[k].label}のQRを読みとりました`);
  };
  const bindForm=()=>{
    $('svx').onclick=closeSheet;
    ['save','fc'].forEach(k=>{const f=$('mf_'+k);if(f)f.onchange=e=>{const x=e.target.files[0];if(x)readSlot(k,x)}});
    $('sheet').querySelectorAll('[data-rm]').forEach(b=>b.onclick=()=>{keep();const k=b.dataset.rm;st.slots[k]={...st.slots[k],qr:'',im:null,q:null};st.msg='';draw()});
    $('svicon').onchange=async e=>{const f=e.target.files[0];if(!f)return;keep();
      try{const im=await readImage(f);st.crop={im,x:0,y:0,z:1};draw()}catch(err){toast('画像を開けませんでした')}};
    if($('svart'))$('svart').onclick=()=>{keep();const cr=artCrop(st.slots.fc.im,st.slots.fc.q);if(cr){st.crop=cr;draw()}};
    if($('svdel'))$('svdel').onclick=()=>{keep();st.ask=true;draw()};
    $('svsave').onclick=async()=>{if(st.busy||st.reading)return;keep();
      if(!st.slots.save.qr&&!st.slots.fc.qr){st.msg='セーブカードかWebフレンドコードの、どちらかを入れてね。';draw();return}
      st.busy=true;st.msg='';draw();
      try{
        const nm=st.name.trim()||('マイキャラ'+(idx+1));
        const clash=myCharas().find(x=>x.key===norm(nm)&&!(ch&&x.key===ch.key));
        if(clash){st.busy=false;st.msg=`「${clash.name}」はもういます。べつの名前にするか、「${clash.name}」の「スクショから入れる」から入れてね。`;draw();return}
        for(const k of ['save','fc']){const s=st.slots[k];
          if(s.qr){const pay={series:CHARA_SER,name:nm,coord:'',part:KIND[k].part,chara:'',link:'',qr:s.qr,photo:'',thumb:st.thumb,group:'',ch:false};
            if(s.row)pay.id=s.row.id;
            const id=await gs('addQr',pay);
            if(s.row)Object.assign(s.row,pay);else{const r={...pay,id,created:Date.now()};S.added=[...(S.added||[]),r];s.row=r}}
          else if(s.row){await gs('deleteQr',s.row.id);S.added=S.added.filter(x=>x!==s.row);s.row=null}}
        // 前に入れた重なりの行も、名前とアイコンをそろえる
        if(ch)for(const a of ch.rows){if(a===st.slots.save.row||a===st.slots.fc.row||!S.added.includes(a))continue;
          const pay={series:CHARA_SER,name:nm,coord:'',part:a.part,chara:'',link:'',qr:a.qr,photo:'',thumb:st.thumb,group:'',ch:false,id:a.id,...keepDressed(a,nm)};await gs('addQr',pay);Object.assign(a,pay)}
        if(ch&&U.mcSel==='c:'+String(ch.name||'').trim()){U.mcSel='c:'+nm.trim();ls.set('aipri5-mcsel',U.mcSel)}   // 24a 名前をかえても そのキャラの画面のまま
        if(!ch&&U.tab==='coords'&&U.ser==='マイキャラ')mcGo('mine','');   // 34a 新しいマイキャラは［マイキャラ］のタブで見せる
        cacheAdded();if(mine())closeSheet();refresh();toast(ch?'保存しました':`「${nm}」を入れました`);
      }catch(err){console.error(err);logErr('save',err&&err.message||err,'マイキャラの保存');st.busy=false;cacheAdded();st.msg='保存できませんでした。電波を確認して、もう一度ためしてください。';if(mine())draw();else toast('保存できませんでした')}};
  };
  draw();
}
