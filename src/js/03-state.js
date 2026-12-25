// ==== src/js/03-state.js：コンプリートのお祝い・数・同期（pull）・パーツの読みこみ・スマホの中の保存（idb）・アイテムの絵（art・needThumbs）・画面の状態（U）・QR の絵（makeQr） ====
// コンプリートのお祝い：「もってる」を付けて、だん（グループ）がそろった瞬間に出す
// 0＝まだ、1＝ふつうのカードが全部（コンプリート）、2＝パラレル・シークレットまで全部（パーフェクト）
const isSpecial=c=>/パラレル|シークレット/.test(c.note||'');
function compLevel(list){
  const own=list.filter(c=>c.ownIds.length&&!qrMode(c));if(own.length<2)return 0;
  const base=own.filter(c=>!isSpecial(c)),sp=own.filter(isSpecial);
  if(base.length<2||!base.every(owned))return 0;
  return sp.length&&sp.every(owned)?2:1;
}
function compSnap(map){
  const hit=COORDS.filter(c=>c.ownIds.some(id=>id in map)&&!qrMode(c)&&!MINE_SERS.includes(c.series));
  const sers=[...new Set(hit.map(c=>c.series))];
  const grps=[...new Set(hit.map(c=>c.series+'\t'+c.group))];
  const lv={};
  sers.forEach(s=>lv['S\t'+s]=compLevel(poolOf(s)));
  grps.forEach(k=>{const [s,g]=k.split('\t');lv['G\t'+k]=compLevel(poolOf(s).filter(c=>c.group===g))});
  return lv;
}
function celebrate(before,after){
  try{
    const up=Object.keys(after).filter(k=>after[k]>(before[k]||0));if(!up.length)return;
    const ser=up.find(k=>k[0]==='S'),grp=up.filter(k=>k[0]==='G');
    const k=ser||grp[0],lv=after[k],parts=k.split('\t');
    const list=ser?poolOf(parts[1]):poolOf(parts[1]).filter(c=>c.group===parts[2]);
    const own=list.filter(c=>c.ownIds.length&&!qrMode(c)),nb=own.filter(c=>!isSpecial(c)).length;
    const where=ser?parts[1]+' ぜんぶ':parts[1]+' '+parts[2]+(grp.length>1?' ほか'+(grp.length-1)+'つ':'');
    const note=lv===2?['パラレル・シークレットまで',own.length+'こ ぜんぶ そろったよ']:[nb+'こ ぜんぶ そろったよ'];
    showCele(lv===2?'パーフェクト！':'コンプリート！',where,note,lv===2);
  }catch(e){logErr('cele',e&&e.message,'celebrate')}
}
function showCele(title,where,note,perfect){
  const old=document.querySelector('.cele');if(old)old.remove();
  const el=document.createElement('div');el.className='cele'+(perfect?' perfect':'');el.setAttribute('role','status');
  const cols=['#ff8fc8','#ffd36e','#8ef0c8','#7fc8ff','#c69bff','#E8338B'];let bits='';
  for(let i=0;i<(perfect?90:64);i++){
    const star=i%5===0,col=cols[i%cols.length];
    const st=`left:${Math.random()*100}vw;--dx:${Math.round(Math.random()*120-60)}px;--rot:${Math.round(Math.random()*720-360)}deg;animation-duration:${(1.9+Math.random()*1.4).toFixed(2)}s;animation-delay:${(Math.random()*.5).toFixed(2)}s;`;
    bits+=star?`<i class="cf st" style="${st}color:${col}">★</i>`:`<i class="cf" style="${st}background:${col}"></i>`;
  }
  el.innerHTML=`${bits}<div class="cring"><div class="cbox"><div class="ct">${esc(title)}</div><div class="cs">${esc(where)}</div><div class="cn">${note.map(t=>`<span>${esc(t)}</span>`).join('')}</div></div></div>`;
  document.body.appendChild(el);
  requestAnimationFrame(()=>el.classList.add('show'));
  const close=()=>{if(!el.isConnected)return;el.classList.remove('show');setTimeout(()=>el.remove(),260)};
  el.onclick=close;setTimeout(close,perfect?4600:3800);
}
function setCounts(map,info){
  let before={};try{before=compSnap(map)}catch(e){}
  Object.entries(map).forEach(([id,v])=>{v=Math.max(0,Math.min(99,v|0));if(v)S.counts[id]=v;else delete S.counts[id];
    const i=(info&&info[id])||{};pendingCounts[id]={n:v,series:i.series||'',name:i.name||'',group:i.group||''}});
  clearTimeout(countTimer);countTimer=setTimeout(flushCounts,700);refresh();
  let after={};try{after=compSnap(map)}catch(e){}
  setTimeout(()=>celebrate(before,after),80);
}
async function flushCounts(){
  if(countSaving||!Object.keys(pendingCounts).length)return;
  countSaving=true;const send=pendingCounts;pendingCounts={};
  try{await gs('saveCounts',send);showNote('')}
  catch(e){pendingCounts={...send,...pendingCounts};showNote('保存できていない記録があります。電波のよい場所で開くと、自動でもう一度保存します。');setTimeout(flushCounts,8000)}
  finally{countSaving=false;if(Object.keys(pendingCounts).length){clearTimeout(countTimer);countTimer=setTimeout(flushCounts,700)}}
}
async function pull(){
  if(Object.keys(queue).length||Object.keys(pendingCounts).length||countSaving||bulkQ.length||bulkRun)return;
  const w0=WRITES;
  try{const s=await loadState();if(w0!==WRITES||Object.keys(queue).length||Object.keys(pendingCounts).length||bulkQ.length||bulkRun)return;
    if(!IS_GAS)ls.set('aipri5-state',packState(s));
    applyState(s);keepThumbs();
    build();moveLoose();showNote('');refresh();
  }catch(e){showNote('記録を読みこめませんでした。電波のよい場所で開きなおしてください。')}
}
// 公式サイトに新しいだん・新しいカードが出ていないか、1日1回たしかめる
async function checkNew(){
  const last=+ls.get('aipri4-autoupd',0)||0;if(Date.now()-last<20*3600*1000)return;
  ls.set('aipri4-autoupd',Date.now());
  try{const r=await gs('autoUpdate');if(!r||r.skipped)return;
    if((r.added&&r.added.length)||r.after!==r.before){
      toast(r.added&&r.added.length?r.added.join('・')+'を追加しました':'公式サイトの新しいカードを取りこみました');
      await loadCards();if(r.looks)await loadData();build();refresh()}
  }catch(e){}
}
async function ensureLooks(man){
  if((man||[]).some(f=>f.name.startsWith('meta_look'))&&META.look&&META.look.ver>=2)return;
  const last=+ls.get('aipri4-lookreq2',0)||0;if(Date.now()-last<6*3600*1000)return;
  ls.set('aipri4-lookreq2',Date.now());
  try{await gs('importLooks');toast('公式の着画を取りこみました');
    const m=await loadData();build();refresh();
  }catch(e){}
}
function connect(){
  pull();
  setInterval(()=>{if(document.visibilityState==='visible')pull()},45000);
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')pull();else flushCounts()});
}

// 4秒 返事がなければ、なしで進む（iPhone でたまに返事がなく、読みこみが止まったままになる）
const idb={db:null,p:null,
  open(){if(this.db)return Promise.resolve(this.db);return this.p=this.p||new Promise(r=>{setTimeout(()=>r(null),4000);try{const q=indexedDB.open('aipriqr',1);q.onupgradeneeded=()=>q.result.createObjectStore('f');q.onsuccess=()=>{this.db=q.result;r(this.db)};q.onerror=()=>{this.p=null;r(null)}}catch(e){this.p=null;r(null)}})},
  get(k){return new Promise(r=>{if(!this.db)return r(null);try{const q=this.db.transaction('f').objectStore('f').get(k);q.onsuccess=()=>r(q.result||null);q.onerror=()=>r(null)}catch(e){r(null)}})},
  put(k,v){try{if(this.db)this.db.transaction('f','readwrite').objectStore('f').put(v,k)}catch(e){}},
  keys(){return new Promise(r=>{if(!this.db)return r([]);try{const q=this.db.transaction('f').objectStore('f').getAllKeys();q.onsuccess=()=>r(q.result||[]);q.onerror=()=>r([])}catch(e){r([])}})},
  del(k){try{if(this.db)this.db.transaction('f','readwrite').objectStore('f').delete(k)}catch(e){}}};
// ---- 37a 自分で入れた行の画像（thumb）：同期では版（th）だけもらい、中身はスマホの中（IndexedDB の「th:<id>:<版>」）に置く。
// アプリの中（S.added・S.trashRows）の行は、いままでどおり thumb に画像が入っている（ほかのコードは かえなくてよい）。
// localStorage の控え（aipri5-state）は packState で画像をぬいておく（上限が 5MB くらいで、画像ごとだと 100 まいほどで書けなくなる）
const thKey=(id,v)=>'th:'+id+':'+v;
// 画像の版。GAS の thVer_ と同じ計算にすること
function thVer(t){t=String(t||'');if(!t)return '';let h=0;for(let i=0;i<t.length;i++)h=(Math.imul(h,31)+t.charCodeAt(i))|0;return t.length.toString(36)+'-'+(h>>>0).toString(36)}
const packState=s=>idb.db?{...s,added:(s.added||[]).map(a=>a.thumb?{...a,th:thVer(a.thumb),thumb:''}:a)}:s;   // スマホの中に置けないとき（idb.db がない）は、前のとおり画像ごと
// スマホの中にある画像を入れる。返すのは入れた数
async function localThumbs(rows){let n=0;await Promise.all((rows||[]).filter(a=>a.th&&!a.thumb).map(async a=>{const t=await idb.get(thKey(a.id,a.th));if(t){a.thumb=t;n++}}));return n}
// 同期でもらった行に画像を入れる：いま出している行 → スマホの中 → サーバー（30 ずつ。とちゅうで切れても、取れた分はのこる）
async function fillThumbs(rows){
  const need=()=>rows.filter(a=>a.th&&!a.thumb);
  const now=new Map([...(S.added||[]),...(S.trashRows||[])].filter(a=>a.thumb).map(a=>[a.id,a.thumb]));
  need().forEach(a=>{const t=now.get(a.id);if(t&&thVer(t)===a.th)a.thumb=t});
  if(need().length){await idb.open();await localThumbs(rows)}
  const l=need();
  for(let i=0;i<l.length;i+=30){const part=l.slice(i,i+30),r=await gs0('getThumbs',part.map(a=>a.id))||{};
    part.forEach(a=>{const t=r[a.id];if(!t)return;a.thumb=t;a.th=thVer(t);idb.put(thKey(a.id,a.th),t)})}
}
// いまの画像をスマホの中に置き、もう使わない画像を消す（同期のあと・自分で入れた／なおしたあと）
async function keepThumbs(){
  if(!idb.db)return;
  const all=[...(S.added||[]),...(S.trashRows||[])],want=new Map();
  all.forEach(a=>{const v=a.thumb?thVer(a.thumb):a.th;if(v)want.set(thKey(a.id,v),a.thumb||'')});
  const have=new Set((await idb.keys()).filter(k=>String(k).startsWith('th:')));
  want.forEach((t,k)=>{if(t&&!have.has(k))idb.put(k,t)});
  have.forEach(k=>{if(!want.has(k))idb.del(k)});
}
const CORE_SRC=['aipri','primagi','verse'];
const SRC_NAME={aipri:'himitsu',primagi:'primagi',verse:'verse'};
const srcOfFile=n=>n.startsWith('core_')?'core':n.startsWith('verse')?'verse':n.startsWith('aipri')?'himitsu':n.startsWith('primagi')?'primagi':n.startsWith('meta')?'meta':null;
async function partText(f){
  const key=f.id+':'+f.v;
  let txt=await idb.get(key);
  if(!txt){txt=await gs('getPart',f.id);idb.put(key,txt)}
  return txt;
}
async function loadPart(f,done){
  const txt=await partText(f);
  done();
  let src=srcOfFile(f.name);const d=JSON.parse(txt);
  if(src==='meta')return {meta:f.name,d};
  if(src==='core'){const m=f.name.match(/_(aipri|primagi|verse)\.json$/);src=SRC_NAME[m?m[1]:'aipri']}
  return {items:d.map(it=>{it.src=src;return it})};
}
// 絵（サムネイル）は、出すときにだけ読みこむ。data: のままだと画面の文字がとても大きくなるので、Blob の URL にする
const THUMB={};
function b64Url(b64,type){try{const bin=atob(b64);const a=new Uint8Array(bin.length);for(let k=0;k<bin.length;k++)a[k]=bin.charCodeAt(k);return URL.createObjectURL(new Blob([a],{type}))}catch(e){return ''}}
const DATA_URL=new Map();
function picUrl(u){if(!u||u.slice(0,5)!=='data:')return u||'';let r=DATA_URL.get(u);if(r)return r;const i=u.indexOf(','),m=u.slice(5,i).split(';')[0];r=b64Url(u.slice(i+1),m)||u;DATA_URL.set(u,r);return r}
const TQ={want:new Set(),done:new Set(),busy:false};
function needThumbs(fname){if(!fname||TQ.done.has(fname)||TQ.want.has(fname))return;TQ.want.add(fname);if(!TQ.busy)setTimeout(pumpThumbs,60)}
async function pumpThumbs(){
  if(TQ.busy)return;TQ.busy=true;
  try{while(TQ.want.size){const fname=TQ.want.values().next().value;TQ.want.delete(fname);TQ.done.add(fname);
    const f=MAN.find(x=>x.name===fname);if(!f)continue;
    try{const d=JSON.parse(await partText(f));d.forEach(it=>{if(it.t&&!THUMB[it.id])THUMB[it.id]=b64Url(it.t,'image/webp')});patchThumbs()}catch(e){TQ.done.delete(fname);TQ.retry=TQ.retry||{};if((TQ.retry[fname]=(TQ.retry[fname]||0)+1)<=3)setTimeout(()=>needThumbs(fname),5000*TQ.retry[fname])}
  }}finally{TQ.busy=false}
}
// 43a 自分で入れた QR の アイテムの絵：part＝絵・link＝'mine:'＋QR の 行の id の 行（サーバーの かたちは「画像変更」の絵と 同じ）。{QR の 行の id: 絵}
const itemPicOf=a=>a&&a.part==='絵'&&/^mine:/.test(a.link||'')?a.link.slice(5):'';
function itemPics(){const m={};(S.added||[]).forEach(a=>{const k=itemPicOf(a);if(k&&a.thumb)m[k]=a.thumb});return m}
function art(it){if(!it)return '';if(it.pic)return it.pic;if(THUMB[it.id])return THUMB[it.id];
  if(it.t){THUMB[it.id]=b64Url(it.t,'image/webp');delete it.t;return THUMB[it.id]}
  if(it.ht&&it.ht!==1)needThumbs(it.ht);return ''}
const hasArt=it=>!!(it&&(it.pic||it.t||it.ht||THUMB[it.id]));
function patchThumbs(){
  document.querySelectorAll('img[data-ai]').forEach(im=>{const u=THUMB[im.dataset.ai];if(!u||im.getAttribute('src'))return;im.src=u;im.style.display='';const ph=im.parentNode&&im.parentNode.querySelector(':scope>.ph');if(ph)ph.remove()});
}
let ITEMS=[];const ITEM_BY={};
let CARD_ROWS=[];
const META={h:{},o:{},chance:new Set(),extra:[],oPar:[],oExtra:[],oImg:{},hImg:{},look:null,fix:{}};   // fix：meta_fix.json（17b。hNo＝番号なしの QR → カード番号）
let COORDS=[];const COORD_BY={},COORD_OF_ITEM={};
const U={mcSel:ls.get('aipri5-mcsel',''),tab:'coords',ser:ls.get('aipri4-ser','ひみつのアイプリ'),grp:'__all',q:'',
  f:{chara:[],attr:[],tag:[],rare:[],chance:false,qr:'',own:'',fc:false},sort:ls.get('aipri4-sort',''),editing:false,picking:false,pick:new Set()};
if(!SERIES.some(x=>x.key===U.ser)||U.ser==='マイコーデ')U.ser='すべて';
U.qs={fav:'',chara:'',mix:''};U.mixSel='';  // お気に入り・マイキャラの検索（図鑑の U.q とは別）
// 16a「ついか」のチップ：''＝すべて・'new'＝新規・'edit'＝編集した公式。revealKey＝＋で入れて自動で開いたコーデ（とじたら一覧のその場所へ）
U.mineKind='';U.revealKey='';
const topSer=k=>SERIES_TOP.some(x=>x.key===k);
U.prevSer=ls.get('aipri4-prev','');if(!topSer(U.prevSer))U.prevSer=topSer(U.ser)?U.ser:'すべて';
function rememberSer(){if(topSer(U.ser)){U.prevSer=U.ser;ls.set('aipri4-prev',U.ser)}}
const himitsuBase=no=>String(no||'').replace(/-\d$/,'');
const QR_CACHE={};
// QRを作りなおす：中身が英数字だけなら、カードと同じ英数字モード（マスが大きくなって読みとりやすい）。それ以外はバイトのまま
const ALNUM=/^[0-9A-Z $%*+\-.\/:]+$/;
function makeQr(b64,cell,margin){const t=atob(b64);const q=qrcode(0,'M');
  if(ALNUM.test(t))q.addData(t,'Alphanumeric');else{qrcode.stringToBytes=x=>Array.from(x).map(c=>c.charCodeAt(0)&255);q.addData(t,'Byte')}
  q.make();return q.createDataURL(cell,margin)}
function qrDataUrl(b64){
  if(QR_CACHE[b64]!==undefined)return QR_CACHE[b64];
  try{QR_CACHE[b64]=makeQr(b64,8,16)}catch(e){QR_CACHE[b64]=''}   // 15c：白は2マス（8px×2）。公式の QR の絵とそろう
  return QR_CACHE[b64];
}
const hasQr=it=>!!(it&&(it.q||it.qa||it.qp));
// QRの絵。qp は「写真のまま入れたQR」（読みとれなかったので、写真をそのまま見せる）
const qrSrc=it=>it.q?'data:image/png;base64,'+it.q:(it.qa?qrDataUrl(it.qa):(it.qp||''));
const isPhotoQr=v=>/^IMG:/.test(String(v||''));

let MAN=[];
