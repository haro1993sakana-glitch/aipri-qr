// ==== src/js/02-api.js：エラーの記録・toast・GAS とのやりとり・保存データの読みかき ====
// エラーの記録（スクショがなくても、あとで原因を調べられるように）
function logErr(kind,msg,where){let v='';try{v=APP_VER}catch(e){}try{const l=ls.get('aipri5-errlog',[]);const d=new Date();
  l.push({t:(d.getMonth()+1)+'/'+d.getDate()+' '+d.getHours()+':'+String(d.getMinutes()).padStart(2,'0'),v,k:kind,m:String(msg||'').slice(0,300),w:String(where||'').slice(0,200)});
  ls.set('aipri5-errlog',l.slice(-20))}catch(e){}}
addEventListener('error',e=>logErr('error',e.message,(e.filename||'').split('/').pop()+':'+e.lineno+':'+e.colno));
addEventListener('unhandledrejection',e=>{const r=e.reason;logErr('promise',r&&r.message||r,r&&r.stack&&String(r.stack).split('\n').slice(0,2).join(' / '))});
// 15c：act＝{fn,label,icon} を渡すと、右に「もとにもどす」などの丸いボタンがつく（ごみ箱に入れたあと）。
// お知らせは1つだけ（つぎのお知らせが来たら、前のボタンはなくなる）。押せるのはボタンだけ（まわりのカードはさわれるまま）
function toast(t,ms,act){const e=$('toast');clearTimeout(e._t);e._act=act||null;e.classList.toggle('act',!!act);
  if(act){e.innerHTML=`<span>${esc(t)}</span><button class="tact" type="button">${ic(act.icon||'undo')}${esc(act.label||'もとにもどす')}</button>`;
    e.querySelector('.tact').onclick=()=>{const a=e._act;e._act=null;clearTimeout(e._t);e.classList.remove('show');if(a)a.fn()}}
  else e.textContent=t;
  e.classList.add('show');e._t=setTimeout(()=>{e.classList.remove('show');e._act=null},ms||2000)}
// 15c：QR 拡大・シートを開いたら「もとにもどす」のお知らせは消す（拡大の「つぎ」や QR の白にかぶる・ごみ箱のシートの古い一覧から「完全に消す」へ進めてしまうので）
function dropUndo(){const e=$('toast');if(e&&e._act){e._act=null;clearTimeout(e._t);e.classList.remove('show')}}
function showNote(t){const n=$('note');n.textContent=t;n.style.display=t?'block':'none'}

const S={items:{},lists:{},counts:{},memos:{},added:[],trash:{}};
// GAS の中で開いたときは google.script.run、アプリ（GitHub Pages）として開いたときは GAS の API に送る
const IS_GAS=!!(window.google&&google.script&&google.script.run);
const CFG={api:ls.get('aipri5-api',''),key:ls.get('aipri5-key','')};
const cfgCode=()=>btoa(unescape(encodeURIComponent(JSON.stringify({a:CFG.api,k:CFG.key})))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
function readCfgCode(t){try{t=String(t||'').trim();const m=t.match(/[?&#]s=([A-Za-z0-9_-]+)/);if(m)t=m[1];
  const j=JSON.parse(decodeURIComponent(escape(atob(t.replace(/-/g,'+').replace(/_/g,'/')))));return j&&j.a&&j.k?j:null}catch(e){return null}}
async function api(fn,args){
  if(!CFG.api||!CFG.key)throw new Error('せっていがありません');
  const ac=typeof AbortController==='function'?new AbortController():null;const tm=ac?setTimeout(()=>ac.abort(),120000):0;
  try{const r=await fetch(CFG.api,{method:'POST',body:JSON.stringify({fn,args,key:CFG.key}),redirect:'follow',signal:ac?ac.signal:undefined});
    const j=await r.json();if(!j.ok)throw new Error(j.e||'エラー');return j.r}
  finally{clearTimeout(tm)}
}
const gs0=(fn,...a)=>IS_GAS?new Promise((res,rej)=>google.script.run.withSuccessHandler(res).withFailureHandler(rej)[fn](...a)):api(fn,a);
// 13b：記録のしくみ。DB.v＝1：前のシート（見えないタグ）／2：4シート（v2）。サーバーが v2 なら同じ名前の v2 の関数をよぶ
const DB={v:0};
const V2FN={addQr:'addQrV2',deleteQr:'deleteQrV2',saveCounts:'saveCountsV2'};
// 37a WRITES＝自分で入れた行（S.added）をかえる通信の数。同期のとちゅうで かわったら、その回の返事は使わない（入れたばかりの行が消えて見えるので）
let WRITES=0;const ROW_FN=/^(addQr|deleteQr|trashV2)/;
const gs=(fn,...a)=>{const p=gs0(DB.v===2&&V2FN[fn]||fn,...a);if(!ROW_FN.test(fn))return p;WRITES++;const end=()=>{WRITES++};p.then(end,end);return p};
// カードの記録は項目で持つ：name・fav・done・tags（ユーザーのタグだけ）・ord（ならび {場所:数}）・ev（イベント）・songs（曲）・ng（{QRのid:'商標'|'読めない'}）・ch（チャンス）・chara（キャラをなおした）・rel（手でつないだ関連カード＝カードのキーの配列。片方のカードだけに持つ）
// 前のしくみ（v1）とは、読むときに legacyDecode、書くときに legacyEncode で見えないタグに変える。ここ以外では見えないタグを使わない
function legacyDecode(o){const it={};if(!o)return it;if(o.name)it.name=o.name;if(o.fav)it.fav=true;if(o.done)it.done=true;
  const tags=[],ord={},songs=[],ng={},rel=[];
  (o.tags||[]).forEach(t=>{let m;
    if((m=t.match(/^順:([^:]+):(.+)$/))){const v=parseFloat(m[2]);if(isFinite(v))ord[m[1]]=v}
    else if(t.startsWith('イベント:'))it.ev=t.slice(5);
    else if(t.startsWith('曲:'))songs.push(t.slice(2));
    else if((m=t.match(/^NG(商標|読めない):(.+)$/)))ng[m[2]]=m[1];
    else if(t==='チャンス')it.ch=true;
    else if(t.startsWith('キャラ:'))it.chara=t.slice(4);
    else if((m=t.match(/^関連カード:(.+)$/)))rel.push(decodeURIComponent(m[1]));
    else if(!/^ごみ:/.test(t))tags.push(t)});
  if(tags.length)it.tags=tags;if(Object.keys(ord).length)it.ord=ord;if(songs.length)it.songs=songs;if(Object.keys(ng).length)it.ng=ng;if(rel.length)it.rel=rel;return it}
function legacyEncode(it){const tags=[...(it.tags||[]),...Object.entries(it.ord||{}).map(([k,v])=>'順:'+k+':'+v),...(it.ev?['イベント:'+it.ev]:[]),
    ...(it.songs||[]).map(x=>'曲:'+x),...Object.entries(it.ng||{}).map(([q,k])=>'NG'+k+':'+q),...(it.ch?['チャンス']:[]),...(it.chara?['キャラ:'+it.chara]:[]),...(it.rel||[]).map(k=>'関連カード:'+encodeURIComponent(k))];
  const o={};if(it.name)o.name=it.name;if(tags.length)o.tags=tags;if(it.fav)o.fav=true;if(it.done)o.done=true;return o}
const TRASH_KEY='sys:trash';
// サーバーの返事 → アプリの中の形 { items, lists, counts, memos, added, trash, fmt:2 }
function fromV1(s){const items={};Object.entries(s.items||{}).forEach(([k,o])=>{if(k===TRASH_KEY)return;const it=legacyDecode(o);if(Object.keys(it).length)items[k]=it});
  const trash={};((s.items&&s.items[TRASH_KEY]||{}).tags||[]).forEach(t=>{const a=t.split(':');if(a[0]==='ごみ'&&a[1])trash[a[1]]=+a[2]||0});
  return {items,lists:s.lists||{},counts:s.counts||{},memos:s.memos||{},added:s.added||[],trash,fmt:2}}
// v2 のサーバーは項目をぜんぶ返すので、からのものは落とす（アプリの中は setState と同じ形）
function pruneItem(o){const it={};Object.entries(o||{}).forEach(([k,v])=>{if(v===undefined||v===null||v===''||v===false||(Array.isArray(v)&&!v.length)||(v&&typeof v==='object'&&!Array.isArray(v)&&!Object.keys(v).length))return;it[k]=v});return it}
function fromV2(s){const items={};Object.entries(s.items||{}).forEach(([k,o])=>{const it=pruneItem(o);if(Object.keys(it).length)items[k]=it});return {items,lists:s.lists||{},counts:s.counts||{},memos:s.memos||{},added:s.added||[],trash:s.trash||{},fmt:2}}
async function loadState(){
  // 37a {slim:1}＝画像は版（th）だけもらい、足りない画像だけ取る（fillThumbs）。前の GAS は {slim:1} を見ないで画像ごと返す（そのまま使える）
  // サーバーに v2 の関数がないときだけ、この回はもう聞かない。まだ移していない（{v:0}）ときは、つぎの読みこみでまた聞く（移したらすぐ v2 に）
  if(DB.v!==1){try{const s=await gs0('getStateV2',{slim:1});if(s&&s.v===2){DB.v=2;if(s.slim)await fillThumbs(s.added);return fromV2(s)}DB.v=0}
    catch(e){if(/その機能はありません|is not a function|getStateV2/.test(String(e&&e.message||e)))DB.v=1;else throw e}}
  return fromV1(await gs0('getState'))}
function applyState(x){S.items=x.items||{};S.lists=x.lists||{};S.counts=x.counts||{};S.memos=x.memos||{};S.added=[...(x.added||[])];S.trash={...(x.trash||{})};S.trashRows=[];splitTrash()}
// v1 のときだけ：ごみ箱を見えない記録（sys:trash）に書く
const saveTrashV1=()=>write('i'+TRASH_KEY,'saveItem',TRASH_KEY,Object.keys(S.trash).length?{tags:Object.entries(S.trash).map(([id,t])=>'ごみ:'+id+':'+t)}:{}).catch(()=>{});
const queue={};
function write(key,fn,...args){
  const prev=queue[key]||Promise.resolve();
  const p=prev.catch(()=>{}).then(()=>gs(fn,...args)).catch(e=>{toast('保存できませんでした。電波を確認して、もう一度ためしてください');throw e})
    .finally(()=>{if(queue[key]===p)delete queue[key]});
  queue[key]=p;return p;
}
const st=id=>S.items[id]||{};
function setState(id,patch,soon){
  const cur={...st(id),...patch};
  Object.keys(cur).forEach(k=>{const v=cur[k];if(v===undefined||v===null||v===''||v===false||(Array.isArray(v)&&!v.length)||(v&&typeof v==='object'&&!Array.isArray(v)&&!Object.keys(v).length))delete cur[k]});
  if(Object.keys(cur).length)S.items[id]=cur;else delete S.items[id];
  const w=DB.v===2?['saveCardV2',id,cur]:['saveItem',id,legacyEncode(cur)];
  if(soon)writeSoon('i'+id,...w);else write('i'+id,...w).catch(()=>{});
}
// まとめて変えたときは、サーバーに一度にたくさん送らないよう、3つずつ順番に送る
const bulkQ=[];let bulkRun=0;
function writeSoon(key,fn,...args){const i=bulkQ.findIndex(x=>x[0]===key);if(i>=0)bulkQ[i]=[key,fn,args];else bulkQ.push([key,fn,args]);pumpBulk()}
function pumpBulk(){while(bulkRun<3&&bulkQ.length){const [k,fn,a]=bulkQ.shift();bulkRun++;write(k,fn,...a).catch(()=>{}).finally(()=>{bulkRun--;pumpBulk()})}}

let pendingCounts={},countTimer=null,countSaving=false;
const cnt=id=>S.counts[id]||0;
