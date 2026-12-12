// ==== src/js/11-mychara-edit.js：QR を1つ大きく出す・Webフレンドコード・マイキャラの編集（スクショ読みとり・切りぬき） ====
// ⑭ QRは1つだけ大きく出す（となりのQRをまちがえて読ませないよう、ほかは出さない）
function openOneQr(ch,i,a){
  dropUndo();const kind=kindOf(a),z=$('zoom');z.classList.add('svmode');
  const who=kind==='fc'?fcWho(a):(ch&&ch.name||'');
  const accs=myCharas(),accMap=new Map(accs.map((x,j)=>[x.name,{ch:x,i:j}]));
  const icon=kind==='fc'?charaChipIcon(who,accMap):svIcon(ch,i);
  const fcObj=kind==='fc'?fcCoords().find(x=>x.key==='FC:'+a.id):null;
  // 19a「きょう使う」の中（TZ）：上に何まいめか・下に［前へ］［とじる］［つぎへ］。QR だけ（関連・なおす は出さない）
  const tz=!!TZ&&kind==='fc',pin=kind==='fc'&&!tz?'FC:'+a.id:'';
  z.innerHTML=`${tz?tzCount():''}<div class="svzh">${icon}<div><b>${esc(kind==='fc'?(a.coord||who||''):(ch.name||'マイキャラ'))}</b><small>${kind==='fc'?'Webフレンドコード'+(who?'・'+esc(who):''):'セーブデータ'}</small></div></div>
    <div class="holo"><div class="in"><img src="${charaQrUrl(a.qr)}" alt="QR"></div></div>
    ${tz?tzNav():`<div class="zs">${kind==='fc'?`<button id="zed">${ic('pen')}なおす</button>`:''}${pin?`<button class="zpin" id="zpin" aria-pressed="${isToday(pin)}">${todayBtnIn(isToday(pin))}</button>`:''}<button id="zx">${ic('x')}とじる</button></div>
    ${fcObj?relSectionHtml(fcObj):''}`}`;
  z.classList.add('open');z.scrollTop=0;keepAwake(true);
  if(tz){bindTzNav();return}
  $('zx').onclick=closeZoom;if($('zed'))$('zed').onclick=()=>{closeZoom();editFc(ch,a)};bindTodayBtn($('zpin'),pin);
  z.querySelectorAll('.rel [data-rel]').forEach(b=>b.onclick=()=>openRelKey(b.dataset.rel));
}
// Webフレンドコードをたす・なおす：名前（コーデ）と、キャラ（選択中のキャラがあれば自動紐づけ）
function editFc(ch,row,preChara,lockChara){
  const accs=myCharas();
  const fcRows=(S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc').map(fcWho).filter(Boolean);
  const o={qr:row?row.qr:'',coord:row?(row.coord||''):'',chara:row?(fcWho(row)):(preChara||''),thumb:row?(row.thumb||''):''};let busy=false,reading=false;
  const whoL=[...new Set([...accs.map(x=>x.name).filter(Boolean),...fcRows,...CHARAS.map(baseChara),...userCharas(),...(o.chara?[o.chara]:[])])];
  const draw=()=>{const keepY=$('scrim').classList.contains('open')?$('sheet').scrollTop:0;
    const locked=!!(lockChara&&o.chara&&!row);
    sheet(`<h3>${row?'コーデをなおす':'コーデ追加'}</h3>
      <div class="fcedit"><label class="fcph big">${o.thumb?`<img src="${esc(o.thumb)}" alt="">`:`<span class="ph">${ic('camera')}<br>コーデの写真</span>`}<input type="file" accept="image/&#42;" id="fcp" hidden></label>
        <div class="fcqr">${o.qr?`<img src="${charaQrUrl(o.qr)}" alt="QR">`:'<span class="ph">QRまだ</span>'}</div></div>
      <button class="wide pick ${o.qr?'ghostpick':'pink'}">${ic('qr')}${reading?'読みとり中…':o.qr?'Webフレンドコードをえらびなおす':'Webフレンドコードのスクショを読む'}<input type="file" accept="image/&#42;" id="fcf" ${reading?'disabled':''}></button>
      <h4>コーデのなまえ</h4><input class="field" id="fcn" type="text" value="${esc(o.coord)}" placeholder="例：フレッシュレモンピンク">
      ${locked?charaLock(o.chara)
        :`<h4>キャラ</h4><div class="opts" id="fcw">${whoL.map(x=>`<button class="opt sm" data-v="${esc(x)}" aria-pressed="${o.chara===x}">${esc(x)}</button>`).join('')}</div>
          <input class="field sm" type="text" id="fcwx" value="${esc(o.chara&&!whoL.includes(o.chara)?o.chara:'')}" placeholder="ほかのキャラ名を入れる" style="margin-top:6px">`}
      <div class="row">${row?`<button class="danger" id="fcdel">消す</button>`:`<button id="fcc">やめる</button>`}<button class="ok" id="fcok" ${o.qr&&!busy?'':'disabled style="opacity:.4"'}>${busy?'保存中…':'保存'}</button></div>`,()=>{
      if(keepY)$('sheet').scrollTop=keepY;
      const keep=()=>{o.coord=$('fcn').value.trim();if($('fcwx')){const xv=$('fcwx').value.trim();if(xv)o.chara=xv}};
      $('fcp').onchange=async e=>{const f=e.target.files[0];if(!f)return;keep();try{const im=await readImage(f),u=smallPic(im);if(u){o.thumb=u;draw()}else toast('この写真は大きすぎました')}catch(err){toast('写真を開けませんでした')}};
      $('fcf').onchange=async e=>{const f=e.target.files[0];if(!f)return;keep();reading=true;draw();
        try{const im=await readImage(f);const got=await decodeShot(im);
          reading=false;if(got.length){o.qr=got[0].qr;toast('読みとりました')}else toast('QRを読みとれませんでした');draw()}catch(err){reading=false;draw();toast('画像を開けませんでした')}};
      if($('fcw'))$('fcw').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;keep();o.chara=o.chara===b.dataset.v?'':b.dataset.v;draw()};
      if($('fcwx'))$('fcwx').oninput=e=>{const v=e.target.value.trim();o.chara=v;$('sheet').querySelectorAll('#fcw .opt').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.v===v)))};
      if($('fcc'))$('fcc').onclick=closeSheet;
      if($('fcdel'))$('fcdel').onclick=()=>{keep();askTrash('このWebフレンドコードを ごみ箱に入れる？',row.thumb||qrDataUrl(row.qr),[row.id],()=>editFc(ch,row,preChara,lockChara))};   // 25a 消す前に 確認（セーブデータは消えない）
      $('fcok').onclick=async()=>{if(!o.qr||busy)return;keep();busy=true;draw();
        const accMatch=accs.find(x=>x.name===o.chara);
        const saveName=accMatch?accMatch.name:(row&&row.name?row.name:(accs[0]&&accs[0].name)||o.chara||'マイキャラ');
        const pay={series:CHARA_SER,name:saveName,coord:o.coord,part:'フレコ',chara:o.chara,link:'',qr:o.qr,photo:'',thumb:o.thumb,group:'',ch:false};
        try{if(row){pay.id=row.id;await gs('addQr',pay);Object.assign(row,pay)}else{const id=await gs('addQr',pay);S.added=[...(S.added||[]),{...pay,id,created:Date.now()}]}
          cacheAdded();build();closeSheet();refresh();toast('保存しました')}catch(err){busy=false;draw();toast('保存できませんでした。電波を確認して、もう一度ためしてください')}};
    })};
  draw();
}
// QRを出しているあいだは、画面が暗くならないようにする（できる機種だけ）
let wakeLock=null;
async function keepAwake(on){try{if(on){if(!wakeLock&&navigator.wakeLock)wakeLock=await navigator.wakeLock.request('screen')}else if(wakeLock){const w=wakeLock;wakeLock=null;await w.release()}}catch(e){wakeLock=null}}
function closeZoom(){TZ=null;$('zoom').classList.remove('open','svmode','tz');keepAwake(false)}
function openCharaQr(i,kind){
  const l=myCharas(),ch=l[i];if(!ch)return;if(!ch[kind])kind=ch.save?'save':'fc';const a=ch[kind];if(!a)return;
  dropUndo();const z=$('zoom');z.classList.add('svmode');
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
  const im=cr.im,W=im.naturalWidth,H=im.naturalHeight,S0=box.clientWidth||240,base=Math.max(S0/W,S0/H);
  if(cr.S&&cr.S!==S0){const r=S0/cr.S;cr.x*=r;cr.y*=r}cr.S=S0;cr.base=base;
  const img=box.querySelector('img');img.src=im.src;
  const fit=()=>{const s=base*cr.z,hw=W*s/2,hh=H*s/2;cr.x=Math.min(hw-S0/2,Math.max(S0/2-hw,cr.x));cr.y=Math.min(hh-S0/2,Math.max(S0/2-hh,cr.y));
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
function cropOut(cr){
  const O=240,k=O/cr.S,s=cr.base*cr.z*k,W=cr.im.naturalWidth,H=cr.im.naturalHeight;
  const cv=document.createElement('canvas');cv.width=cv.height=O;const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,O,O);g.imageSmoothingQuality='high';
  g.drawImage(cr.im,O/2+cr.x*k-W*s/2,O/2+cr.y*k-H*s/2,W*s,H*s);
  let q=0.86,u=cv.toDataURL('image/jpeg',q);while(u.length>30000&&q>0.4){q-=0.1;u=cv.toDataURL('image/jpeg',q)}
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
      <h4>キャラの名前</h4><input class="field" type="text" id="svname" maxlength="16" value="${esc(st.name)}" placeholder="例：ゆーたん" aria-label="キャラの名前">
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
        cacheAdded();if(mine())closeSheet();refresh();toast(ch?'保存しました':`「${nm}」を入れました`);
      }catch(err){console.error(err);logErr('save',err&&err.message||err,'マイキャラの保存');st.busy=false;cacheAdded();st.msg='保存できませんでした。電波を確認して、もう一度ためしてください。';if(mine())draw();else toast('保存できませんでした')}};
  };
  draw();
}
