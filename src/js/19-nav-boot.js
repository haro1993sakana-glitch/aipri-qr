// ==== src/js/19-nav-boot.js：下のメニュー・右下の＋・スワイプ・版の確認・起動 ====
// 下のメニュー：「マイキャラ」は内部では U.ser='マイキャラ' の画面（上のタブには出さない）。「図鑑」は、マイキャラの前に見ていたシリーズへもどる
$('tabs').onclick=e=>{const b=e.target.closest('button');if(!b)return;const t=b.dataset.t;
  U.editing=false;U.picking=false;U.reorder='';
  if(t==='chara'){U.tab='coords';rememberSer();U.ser='マイキャラ';ls.set('aipri4-ser',U.ser);U.mcSel='';ls.set('aipri5-mcsel','')}
  else if(t==='mix'){U.tab='mix';U.mixSel=''}   // 34a さいごに見ていた タブの ぜんぶ
  else{U.tab=t;if(t==='coords'&&!topSer(U.ser)){U.ser=topSer(U.prevSer)?U.prevSer:'すべて';ls.set('aipri4-ser',U.ser)}}
  scrollTo(0,0);refresh()};
// 19a 起動したときは お気に入り（いちばん上に「きょう使う」）。1時間以内に開きなおしたとき（新しい版への入れかえ・iPhone がアプリを とじた）だけ、前の画面にもどす
const TAB_KEEP=60*60*1000,BOOT_TABS=['coords','chara','mix','fav','tags'];   // 20a 前の「friend」（フレンドカードのタブ）は ここにないので お気に入りで開く
function bootTab(){const v=ls.get('aipri5-tab',null),ok=!!v&&typeof v==='object'&&BOOT_TABS.includes(v.t)&&Date.now()-(+v.at||0)<TAB_KEEP,t=ok?v.t:'fav';
  if(t==='chara'){U.tab='coords';U.ser='マイキャラ';return}
  U.tab=t}   // 図鑑は おぼえている シリーズのまま（前と同じ。U.ser がマイキャラなら マイキャラ）
function syncNav(){const cur=U.tab==='coords'&&U.ser==='マイキャラ'?'chara':U.tab;if(BOOT_TABS.includes(cur))ls.set('aipri5-tab',{t:cur,at:Date.now()});
  $('tabs').querySelectorAll('button').forEach(x=>{if(x.dataset.t===cur)x.setAttribute('aria-current','page');else x.removeAttribute('aria-current')});syncFab()}
// 14a 右下の＋（FAB）：図鑑・お気に入り＝カード追加、マイキャラ＝えらんでいるキャラに追加（メニュー）。20a 図鑑を「フレンドカードだけ」でしぼっているときは フレンドカード追加（前のフレンドカードのタブと同じ）
// ならべかえ中・マイリスト・こまったときの記録では出さない（シート・コーデ画面・QR・えらぶ中は CSS でかくす）
function fabAct(){if(U.reorder||$('list').querySelector('.loading,.setup'))return '';if(U.tab==='coords')return U.ser==='マイキャラ'?'chara':U.f.fc?'friend':'card';return U.tab==='fav'?'card':U.tab==='mix'?'mix':''}
const FAB_LABEL={card:'カード追加',chara:'Webに追加',mix:'コーデを追加',friend:'フレンドカード追加'};
function syncFab(){const b=$('fab'),a=fabAct();b.hidden=!a;b.dataset.a=a;b.setAttribute('aria-label',a==='chara'&&MC_ADD&&MC_ADD.who?MC_ADD.who+'に追加':FAB_LABEL[a]||'ついか');document.body.classList.toggle('hasfab',!!a)}   // 21a マイキャラは えらんだキャラ（公式キャラも）の名前
$('fab').onclick=()=>{const a=fabAct();
  if(a==='card')openAdd({series:U.tab==='coords'&&SER_OF[U.ser]?U.ser:'おねがいアイプリ'});
  else if(a==='friend')openAdd({part:'カード',title:'フレンドカード追加'});
  else if(a==='chara')openMcAdd();
  else if(a==='mix')openMixAdd()};
$('list').onclick=e=>{const pb=e.target.closest('.gh .pall');if(pb){pickGroup(pb);return}const ab=e.target.closest('.gh .all');if(ab){groupAll(ab);return}const t=e.target.closest('.card');if(!t)return;const c=shown[+t.dataset.i];if(!c)return;
  if(U.reorder||Date.now()-(U._noClick||0)<400)return;
  if(c._fc||U.tab==='mix'||(U.tab==='coords'&&U.ser==='マイキャラ'&&!U.picking)){openScan(c);return}   // 36a マイキャラは コーデ画面を はさまず すぐ QR
  if(U.picking&&U.tab==='coords'){
    if(U.pick.has(c.key))U.pick.delete(c.key);else U.pick.add(c.key);const on=U.pick.has(c.key);t.classList.toggle('picked',on);t.setAttribute('aria-pressed',on);syncPick();return}
  if(U.editing&&U.tab==='coords'){if(!c.ownIds.length){toast('このコーデには「もってる」がありません');return}setOwned(c,!owned(c));return}
  openView(+t.dataset.i)};
// 一覧を左右にスワイプ：となりの「だん」へ。はしまで行ったら、となりのシリーズへ
function swipeSteps(){
  const out=[];SERIES_TOP.forEach(sr=>{const k=sr.key;
    const pool=poolOf(k);if(!pool.length&&k!==U.ser)return;const groups=[...new Set(pool.map(c=>c.group))];
    const chips=pool.length&&k!=='すべて'&&k!=='ついか'&&(groups.length>1||!MINE_SERS.includes(k));   // 16a ついか は1つとして移る（チップはスワイプでは かえない）
    out.push([k,'__all',sr.label+(chips?' ぜんぶ':'')+(k==='ついか'&&U.mineKind?'・'+(U.mineKind==='new'?'新規':'編集した公式'):'')]);if(chips)groups.forEach(g=>out.push([k,g,sr.label+' '+g]))});
  return out}
function swipeGo(dir){
  const steps=swipeSteps(),searching=!!(U.q.trim()||nFilters());
  let i=steps.findIndex(([k,g])=>k===U.ser&&g===(searching?'__all':U.grp));if(i<0)i=steps.findIndex(([k])=>k===U.ser);
  if(searching){// さがしているときは、シリーズごと移る
    let j=i;do{j+=dir}while(steps[j]&&steps[j][0]===U.ser);if(dir<0&&steps[j]){const k=steps[j][0];while(steps[j-1]&&steps[j-1][0]===k)j--}i=j}
  else i+=dir;
  const nx=steps[i];if(!nx)return null;
  const [k,g,lb]=nx;
  if(k!==U.ser){rememberSer();U.ser=k;ls.set('aipri4-ser',k);serChanged();U.f.attr=[];U.f.chara=[];U.q=''}
  U.grp=g;scrollTo(0,0);return lb}
// 38b 一覧は 横に うごかさない（うすくするだけ）。前は 指に あわせて 一覧ごと 横へ ずらしていて、はしに すきまが できた
(()=>{const L=$('list');let x0=null,y0=0,dx=0,mode='',busy=false;
  const tag=document.createElement('div');tag.className='swtag';document.body.appendChild(tag);let tagT=0;
  const show=t=>{tag.textContent=t;tag.classList.add('show');clearTimeout(tagT);tagT=setTimeout(()=>tag.classList.remove('show'),650)};
  const ok=()=>U.tab==='coords'&&topSer(U.ser)&&!busy&&!document.querySelector('.scrim.open')&&!$('view').classList.contains('open');
  L.addEventListener('touchstart',e=>{if(!ok()||e.touches.length>1){x0=null;return}x0=e.touches[0].clientX;y0=e.touches[0].clientY;dx=0;mode=''},{passive:true});
  L.addEventListener('touchmove',e=>{if(x0==null)return;
    if(e.touches.length>1||U._mt){x0=null;mode='';L.classList.remove('swiping');L.style.opacity='';return}
    const t=e.touches[0];dx=t.clientX-x0;const dy=t.clientY-y0;
    if(!mode){if(Math.abs(dx)<10&&Math.abs(dy)<10)return;mode=Math.abs(dx)>Math.abs(dy)*1.4?'x':'y';if(mode==='x')L.classList.add('swiping')}
    if(mode!=='x')return;L.style.opacity=String(1-Math.min(.5,Math.abs(dx)/600))},{passive:true});
  const end=()=>{if(x0==null)return;x0=null;L.classList.remove('swiping');if(mode!=='x')return;
    const dir=dx<0?1:-1;
    if(Math.abs(dx)<70){L.classList.add('swin');L.style.opacity='';setTimeout(()=>L.classList.remove('swin'),170);return}
    busy=true;L.classList.add('swout');L.style.opacity='0';
    setTimeout(()=>{const lb=swipeGo(dir);L.classList.remove('swout');
      if(lb){refresh();show(lb);if(navigator.vibrate)try{navigator.vibrate(8)}catch(e){}}else show(dir>0?'ここがさいごです':'ここがさいしょです');
      L.getBoundingClientRect();
      L.classList.add('swin');L.style.opacity='';setTimeout(()=>{L.classList.remove('swin');busy=false},170)},150)};
  L.addEventListener('touchend',end);L.addEventListener('touchcancel',end)})();
// 下にスクロールしたら、上の部分を小さくする（タブだけのこす）。もどったら元にもどす
(()=>{let mini=false,tick=false;const hd=document.querySelector('header');
  addEventListener('scroll',()=>{if(tick)return;tick=true;requestAnimationFrame(()=>{tick=false;const y=scrollY;
    if(!mini&&y>260&&U.tab==='coords'){const h0=hd.offsetHeight;mini=true;document.body.classList.add('mini');const d=h0-hd.offsetHeight;if(d>0)scrollBy(0,-d)}
    else if(mini&&(y<30||U.tab!=='coords')){mini=false;const h0=hd.offsetHeight;document.body.classList.remove('mini');const d=hd.offsetHeight-h0;if(d>0&&y>=30)scrollBy(0,d)}})},{passive:true})})();
// 新しい版が出ていたら、自動で入れかえる（ホーム画面のアプリは開きなおしても読みこみなおさないため）
const APP_VER='2026-12-25c';
let APP_SWREG=null,verBusy=false;
async function checkVersion(){
  if(IS_GAS||verBusy)return;verBusy=true;
  try{
    const r=await fetch('version.txt?t='+Date.now(),{cache:'no-store'});if(!r.ok)return;
    const v=(await r.text()).trim();if(!v||v===APP_VER)return;
    if(ls.get('aipri5-verjump','')===v)return;
    if($('scrim').classList.contains('open')||busyAny())return;
    ls.set('aipri5-verjump',v);
    try{if(APP_SWREG)await APP_SWREG.update()}catch(e){}
    try{const ks=await caches.keys();await Promise.all(ks.filter(k=>k.startsWith('aipri-shell')).map(k=>caches.delete(k)))}catch(e){}
    toast('アプリを新しくしています…',3000);setTimeout(()=>location.reload(),600);
  }catch(e){}finally{verBusy=false}
}
const busyAny=()=>Object.keys(queue).length>0||Object.keys(pendingCounts).length>0||!!BULK;   // 38a まとめて入れている とちゅうは 新しくしない（えらんだ スクショが 消える）
// はじめの設定（アプリとして開いたときだけ）：GAS の API の URL と合言葉
function setupScreen(msg){
  const share=CFG.api&&CFG.key?location.origin+location.pathname+'?s='+cfgCode():'';
  $('hd').innerHTML='';$('prog').innerHTML='';
  $('list').innerHTML=`<div class="setup"><h2>はじめの設定</h2>
    ${msg?`<p class="ocrnote">${esc(msg)}</p>`:''}
    <p class="hint">送ってもらった「アイプリQRのリンク」があれば、下の1つめの欄にそのまま貼って「つないでみる」をおしてください。はじめて設定するときは、2つとも入れます。</p>
    <h4>API の URL（または、送ってもらったリンク）</h4><input class="field" id="cfa" type="url" placeholder="https://script.google.com/macros/s/…/exec" value="${esc(CFG.api)}">
    <h4>合言葉（setupApi を実行したときに出たもの）</h4><input class="field" id="cfk" type="text" autocomplete="off" value="${esc(CFG.key)}">
    <button class="wide pink" id="cfok" style="margin-top:14px">つないでみる</button>
    ${share?`<h4>家族に送るリンク</h4><input class="field" readonly value="${esc(share)}" id="cfs"><button class="wide" id="cfc" style="margin-top:8px">リンクをコピー</button>
      <p class="hint">家族のiPhoneでこのリンクを Safari で開き、共有ボタン →「ホーム画面に追加」をおすと、アプリになります。</p>`:''}</div>`;
  $('cfok').onclick=async()=>{const g=readCfgCode($('cfa').value);if(g){CFG.api=g.a;CFG.key=g.k}else{CFG.api=$('cfa').value.trim();CFG.key=$('cfk').value.trim()}
    $('cfok').textContent='たしかめ中…';
    try{await gs('getManifest2');ls.set('aipri5-api',CFG.api);ls.set('aipri5-key',CFG.key);location.replace(location.pathname+'?s='+cfgCode())}
    catch(e){setupScreen('つながりませんでした：'+(e.message||e)+'。URLと合言葉、デプロイのアクセスが「全員」になっているかをたしかめてください。')}};
  if($('cfc'))$('cfc').onclick=()=>{const t=$('cfs').value;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(()=>toast('コピーしました')).catch(()=>{$('cfs').select();toast('長おしでコピーしてください')})};
}
(async()=>{
  bootTab();
  if(!IS_GAS){
    const got=readCfgCode(location.search||location.hash);
    if(got){CFG.api=got.a;CFG.key=got.k;ls.set('aipri5-api',CFG.api);ls.set('aipri5-key',CFG.key)}
    if(!CFG.api||!CFG.key||/[?&]setup\b/.test(location.search)){setupScreen('');return}
    // ホーム画面に追加したときも設定がのこるように、URL に設定を入れておく
    if(!got)try{history.replaceState(null,'',location.pathname+'?s='+cfgCode())}catch(e){}
    if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost'))navigator.serviceWorker.register('sw.js').then(r=>{APP_SWREG=r}).catch(()=>{});
    checkVersion();document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')checkVersion()});
    const cs0=ls.get('aipri5-state',null);
    if(cs0){const cs=cs0.fmt===2?cs0:fromV1(cs0);
      // 37a 控えの画像はスマホの中（IndexedDB）から。おそいとき（iPhone でたまに返事がない）は待たずに出して、読めたら出しなおす
      const th=idb.open().then(()=>localThumbs(cs.added)).catch(()=>0);let late=true;
      await Promise.race([th.then(()=>{late=false}),new Promise(r=>setTimeout(r,1200))]);applyState(cs);
      if(late)th.then(n=>{if(n&&cs.added.some(a=>S.added.includes(a)))refresh()})}
    if(U.tab==='coords'&&U.ser==='マイキャラ')refresh();
  }
  const cp=loadCards();
  let man=[];
  try{man=await loadData()}catch(e){if(U.tab==='coords'&&U.ser==='マイキャラ')return;$('list').innerHTML='<div class="empty"><b>読みこめませんでした</b>電波のよい場所で、ページを開きなおしてください。</div>'+(myCharas().length?`<button class="wide pink" id="svfb">${ic('me')}マイキャラのQRを出す</button>`:'');
    if($('svfb'))$('svfb').onclick=()=>$('tabs').querySelector('[data-t="chara"]').click();return}
  build();refresh();
  connect();
  ensureLooks(man).then(()=>checkNew());
  if(IS_GAS&&/\bLine\//i.test(navigator.userAgent)&&!ls.get('aipri4-linetip',0)){ls.set('aipri4-linetip',1);setTimeout(()=>toast('LINEの中で開いています。Safariで開くと、次からすぐ開けます',6000),1500)}
})();
