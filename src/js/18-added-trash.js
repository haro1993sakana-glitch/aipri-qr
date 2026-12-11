// ==== src/js/18-added-trash.js：絵をかえる・ごみ箱（入れる・もどす・すてる）・QR クリーニング・ページぜんたいの2本指の拡大止め（gesturestart・touchmove）・えらぶバーのボタン ====
// コーデの絵（一覧とコーデ画面）をあとからかえる。QRとは別の行（part＝絵）でドライブの表に保存する
async function changePic(c,f){
  const old=(S.added||[]).find(a=>a.part==='絵'&&a.link===c.key);
  const go=async()=>{
    try{toast('絵を保存しています…');const im=await readImage(f),th=smallPic(im);if(!th){toast('この画像は使えませんでした');return}
      const pay={series:'',name:nameOf(c)||c.name||'',coord:c.name||'',part:'絵',chara:'',link:c.key,qr:'',photo:'',thumb:th,group:'',ch:false};
      if(old)pay.id=old.id;
      const id=await gs('addQr',pay);
      if(old)Object.assign(old,pay);else S.added=[...(S.added||[]),{...pay,id,created:Date.now()}];
      cacheAdded();closeSheet();build();refresh();toast('絵をかえました')}
    catch(err){logErr('pic',err&&err.message||err,'絵をかえる');toast('かえられませんでした。電波を確認して、もう一度ためしてください')}};
  sheet(`<h3>この絵にかえますか？</h3><div class="addbox"><img id="pcv" alt="えらんだ絵" style="image-rendering:auto;object-fit:contain;max-height:240px"></div>
    <p class="hint">一覧とコーデ画面の絵がこれになります。QRはそのままです。</p>
    <div class="row">${old?'<button id="pcr">もとの絵にもどす</button>':'<button id="pcn">やめる</button>'}<button class="ok" id="pcy">かえる</button></div>`,()=>{
    const u=URL.createObjectURL(f);$('pcv').src=u;
    if($('pcn'))$('pcn').onclick=closeSheet;
    $('pcy').onclick=go;
    if($('pcr'))$('pcr').onclick=async()=>{try{await gs('deleteQr',old.id);S.added=S.added.filter(x=>x.id!==old.id);cacheAdded();closeSheet();build();refresh();toast('もとの絵にもどしました')}catch(e){toast('もどせませんでした')}};
  });
}
// ⑫㉔ 追加したQRをまとめて消す：画面からはすぐ消し、サーバーへは4つずつならべて送る
function minePool(){const at={};(S.added||[]).forEach(a=>at[a.id]=a.created||0);const nw=c=>Math.max(0,...addedIdsOf([c]).map(id=>at[id]||0));
  return COORDS.filter(c=>c.series!=='マイキャラ'&&addedIdsOf([c]).length).map(c=>[c,nw(c)]).sort((x,y)=>y[1]-x[1]).map(x=>x[0])}
const isMineCard=c=>!!c&&(!!c.addCard||/^MC:/.test(c.key||''))&&addedIdsOf([c]).length>0;
const addedIdsOf=l=>[...new Set(l.flatMap(c=>qrs(c).filter(x=>x.addId).map(x=>x.addId).concat(c.addCard?[c.addCard]:[])))];
// 12b ごみ箱：消したQR・カードはすぐには消さない。S.trash＝{id:入れた時刻}。
// 13b：v2 は4シートの deleted_at（trashV2）。v1 は前のとおり見えない記録 sys:trash（saveTrashV1）。完全に消す＝deleteQr（v2 は deleteQrV2）
const trashMap=()=>S.trash||(S.trash={});
function splitTrash(){const m=trashMap(),seen=new Set(),all=[...(S.added||[]),...(S.trashRows||[])].filter(a=>a&&a.id&&!seen.has(a.id)&&seen.add(a.id));
  S.added=all.filter(a=>!(a.id in m));S.trashRows=all.filter(a=>a.id in m).sort((a,b)=>(m[b.id]||0)-(m[a.id]||0))}
function setTrash(add,remove){const now=Date.now(),m=trashMap();remove.forEach(id=>delete m[id]);add.forEach(id=>m[id]=now);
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
  const back=(S.trashRows||[]).filter(x=>ids.includes(x.id));S.trashRows=(S.trashRows||[]).filter(x=>!ids.includes(x.id));cacheAdded();
  toast(ids.length>1?ids.length+'こ完全に消しています…':'完全に消しています…');let ng=[];
  for(let i=0;i<ids.length;i+=4){const part=ids.slice(i,i+4);const r=await Promise.allSettled(part.map(id=>gs('deleteQr',id)));r.forEach((x,j)=>{if(x.status!=='fulfilled')ng.push(part[j])})}
  const ok=ids.filter(id=>!ng.includes(id));
  if(ok.length){const m=trashMap();ok.forEach(id=>delete m[id]);if(DB.v!==2)saveTrashV1();cacheAdded()}
  if(ng.length){S.trashRows=[...S.trashRows,...back.filter(x=>ng.includes(x.id))];cacheAdded();toast(ng.length+'こ消せませんでした。電波を確認して、もう一度ためしてください',3600)}
  else toast('完全に消しました');
  if($('trashbox'))openTrash();else refresh()}
const rowPic=a=>a.thumb||(isPhotoQr(a.qr)?a.qr.slice(4):(a.qr?qrDataUrl(a.qr):''));
const rowLabel=a=>[a.coord||a.name,a.part&&a.part!=='絵'?partLabel(a.part):(a.part==='絵'?'絵':''),a.series].filter(Boolean).join('・')||'QR';
function openTrash(){const rows=S.trashRows||[],m=trashMap(),sel=new Set();
  const day=t=>{if(!t)return'';const d=new Date(t);return (d.getMonth()+1)+'/'+d.getDate()};
  sheet(`<h3>ごみ箱 <small style="color:var(--mute);font-size:13px">${rows.length}こ</small></h3>
    ${rows.length?`<p class="hint" style="margin:0 0 8px">消したQR・カードです。えらんで「もとにもどす」か「完全に消す」。</p>
    <div class="trashbox" id="trashbox">${rows.map(a=>`<button class="trow" data-id="${esc(a.id)}" aria-pressed="false"><span class="tchk">${ic('check')}</span>${rowPic(a)?`<img src="${esc(rowPic(a))}" alt="">`:'<i></i>'}<span class="tl">${esc(rowLabel(a))}</span><small>${day(m[a.id])}</small></button>`).join('')}</div>
    <div class="row"><button id="tall">ぜんぶえらぶ</button><button id="tback" disabled>もとにもどす</button></div>
    <div class="row"><button id="tc">とじる</button><button class="ok danger" id="tpurge" disabled>完全に消す</button></div>`
    :`<div class="empty" style="padding:20px 0"><b>ごみ箱はからっぽです</b></div><div class="row"><button id="tc">とじる</button></div>`}`,()=>{
    $('tc').onclick=closeSheet;if(!rows.length)return;
    const sync=()=>{$('tback').disabled=$('tpurge').disabled=!sel.size;$('tback').textContent=sel.size?'もとにもどす（'+sel.size+'）':'もとにもどす';
      $('trashbox').querySelectorAll('.trow').forEach(b=>b.setAttribute('aria-pressed',sel.has(b.dataset.id)))};
    $('trashbox').onclick=e=>{const b=e.target.closest('.trow');if(!b)return;const id=b.dataset.id;sel.has(id)?sel.delete(id):sel.add(id);sync()};
    $('tall').onclick=()=>{if(sel.size===rows.length)sel.clear();else rows.forEach(a=>sel.add(a.id));sync()};
    $('tback').onclick=()=>{const ids=[...sel];closeSheet();restoreTrash(ids)};
    $('tpurge').onclick=()=>{const ids=[...sel];sheet(`<h3>${ids.length}こを完全に消しますか？</h3><p class="hint">完全に消すと、もとにもどせません。</p><div class="row"><button id="dn">やめる</button><button class="ok danger" id="dy">完全に消す</button></div>`,()=>{$('dn').onclick=openTrash;$('dy').onclick=()=>purgeAdded(ids)})}})}
// 12b QRクリーニング：写真のままのQRを白黒にして読みなおす。読めたら きれいなQR に、読めなければ白黒の絵におきかえる
function imgFromSrc(src){return new Promise((res,rej)=>{const im=new Image();im.onload=()=>res(im);im.onerror=rej;im.src=src})}
function smallBW(im,max){const sc=Math.min(1,max/Math.max(im.naturalWidth,im.naturalHeight)),w=Math.round(im.naturalWidth*sc),h=Math.round(im.naturalHeight*sc);
  const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(im,0,0,w,h);return cv.toDataURL('image/png')}
async function cleanQr(c,it){const row=(S.added||[]).find(a=>a.id===it.addId);if(!row||!it.qp){toast('このQRは、もうきれいです');return}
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
