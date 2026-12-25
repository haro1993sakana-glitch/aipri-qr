// ==== src/js/06-view-grid.js：一覧（タイル・グループの見出し・少しずつ出す lazyMore）・すすみぐあい ====
// プリマジ・バースは「QRがそろっているか」がいちばん大事なので、右下にQRの数を出す（カードの「もってる」はコーデ画面と「もってる」モードで）
const qrMode=c=>c.series==='ワッチャプリマジ'||c.series==='アイプリバース';
function qrBadge(c){const q=qrCount(c),t=qrs(c).length;
  return `<span class="own ${q&&q===t?'':q?'part':'none'}">${q&&q===t?ic('check'):''}QR ${q}/${t}</span>`}
// カード：1まいのカードは「もってる」の印、パーツが分かれるものは「もってる数/ぜんぶ」
function ownBadge(c,n){
  if(!c.ownIds.length||c.series!=='おねがいアイプリ')return '';
  if(c.ownIds.length===1)return n?`<span class="own">${ic('check')}</span>`:'';
  const o=ownN(c),t=c.ownIds.length;return `<span class="own ${o===t?'':o?'part':'none'}">${o===t?ic('check'):''}${o}/${t}</span>`}
// 38a Webフレンドコードの 印：QR が ない ときだけ（あるのが ふつうなので。35a は 逆に あるときに 出していた）
const fcMark=c=>c._fc.qr?'':'<span class="qrn fcb none">QRなし</span>';
function tile(c,i){
  const s=cstate(c),nm=nameOf(c),img=coordImg(c),pend=!img&&pendingArt(c),n=c.ownIds.length===1?cnt(c.ownIds[0]):0,qn=qrCount(c);
  const off=c.series==='おねがいアイプリ'&&c.ownIds.length&&!owned(c)&&!qrMode(c);
  const pk=U.picking&&U.tab==='coords',pok=pk,pon=pok&&U.pick.has(c.key);
  return `<button class="card ${off?'off':''} ${pk?(pok?(pon?'picked':''):'nopick'):''}" data-i="${i}" style="${cvar(c.chara)}" aria-label="${esc(nm||'名前なし')}"${pok?` aria-pressed="${pon}"`:''}>
    <div class="sleeve ${c._fc?'card59 fcs':isLookImg(c)?'look':isItemImg(c)&&(img||pend)?'':'card59'}">${pok?`<span class="pk">${ic('check')}</span>`:''}${img||pend?picTag(c,''):''}${img?'':`<span class="ph" style="font-size:11px;padding:8px;text-align:center;line-height:1.4">${esc(phName(c))}</span>`}
      ${s.fav?`<span class="heart"><svg><use href="#i-heart"/></svg></span>`:''}
      ${c._fc?fcMark(c):qrMode(c)&&!U.editing?qrBadge(c):`<span class="qrn ${qn?'':'none'}">QR ${qn}/${qrs(c).length}</span>${U.editing&&U.tab==='coords'||c.ownIds.length>1?ownBadge(c,n):''}`}${badges(c,true)}</div>
    <div class="nm ${nm?'':'none'}">${nm?esc(nm):'名前なし'}</div>${chgPill(c)}</button>`;
}
// 16a「ついか」の中だけ：名前の下に、なにをしたか（新規・QR追加(n)・画像変更…）。1こ＋のこりの数。CHG は renderMain が ついか のときだけ作る
let CHG=null;
function chgPill(c){const l=CHG&&CHG.get(c.key);if(!l||!l.length)return '';
  return `<div class="chg"><span class="cp${l[0]==='新規'?' new':''}">${esc(l[0])}</span>${l.length>1?`<span class="cpn">+${l.length-1}</span>`:''}</div>`}
function chgMap(pool){const pics=picRowsBy(),m=new Map();pool.forEach(c=>m.set(c.key,isNewCard(c)?['新規']:editLabels(editsOf(c,pics))));return m}
// 一覧は、はじめに少しだけ作って、下までスクロールしたら続きを足す（iPhone で重くならないように）
const CHUNK=48;
const GV={key:'',n:CHUNK,list:[],group:'',io:null};
const chunkN=()=>Math.max(CHUNK,(typeof curCols==='function'?curCols():4)*12);
function viewKey(){return [U.tab,U.ser,U.grp,U.q,JSON.stringify(U.f),U.sort,U.editing,U.picking,U.ser==='ついか'?U.mineKind:''].join('|')}
function gName(c,group){if(group==='ev')return evOf(c)||'イベントなし';const e=evOf(c);return (group==='series'?c.series+' '+c.group:c.group)+(e?'・'+e:'')}
function gHead(list,group,g){const l=list.filter(x=>gName(x,group)===g);const o=l.filter(owned).length,ow=l.filter(x=>x.ownIds.length).length;
  const pg=prog(l);return `<div class="gh">${esc(g)}<small>${pg.t?pg.o+' / '+pg.t+' '+pg.lab:l.length}</small>${U.editing&&U.tab==='coords'&&ow?`<button class="all ${o===ow?'off':''}" data-g="${esc(g)}">${o===ow?'ぜんぶ外す':'ぜんぶもってる'}</button>`:''}${U.picking&&U.tab==='coords'&&l.length?(()=>{const al=l.every(x=>U.pick.has(x.key));return `<button class="all pall ${al?'off':''}" data-g="${esc(g)}">${al?'ぜんぶ外す':'ぜんぶえらぶ'}</button>`})():''}</div>`}
function gridPart(from,to){
  const {list,group}=GV;let h='',last=from>0?gName(list[from-1],group):null;
  for(let i=from;i<to&&i<list.length;i++){const c=list[i];const g=gName(c,group);if(group&&g!==last){last=g;h+=gHead(list,group,g)}h+=tile(c,i)}
  return h;
}
function grid(list,group){
  if(group){const ord=new Map();list.forEach(c=>{const g=gName(c,group);if(!ord.has(g))ord.set(g,ord.size)});const ix=new Map(list.map((c,i)=>[c,i]));
    list=list.slice().sort((a,b)=>(ord.get(gName(a,group))-ord.get(gName(b,group)))||ix.get(a)-ix.get(b))}
  shown=list;const k=viewKey();if(k!==GV.key){GV.key=k;GV.n=chunkN()}
  if(U.reorder)GV.n=Math.max(GV.n,list.length);
  GV.list=list;GV.group=group;const n=Math.min(GV.n,list.length);
  return `<div class="grid">${gridPart(0,n)}</div>${n<list.length?'<div id="gmore" class="gmore" aria-hidden="true"></div>':''}`;
}
// 目印（m）が見えたら step() で つづきを足す（一覧・パーツえらび で共通）。step() が false をかえしたら おわり。.stop() で止める
// 12c：よこ6〜10まいだと、足したあとも目印が見えたままで、つぎの知らせが来ない。いったん外してつけなおす
function lazyMore(m,root,margin,step){let io=null,off=false;const stop=()=>{off=true;if(io)io.disconnect()};
  if(!('IntersectionObserver' in window)){while(step()!==false);m.remove();return {stop}}
  io=new IntersectionObserver(es=>{if(off||!m.isConnected||!es.some(e=>e.isIntersecting))return;
    if(step()===false){stop();m.remove();return}
    requestAnimationFrame(()=>{if(!off&&m.isConnected){io.unobserve(m);io.observe(m)}})},{root:root||null,rootMargin:margin});
  io.observe(m);return {stop}}
function armMore(){
  if(GV.io){GV.io.stop();GV.io=null}
  const m=$('gmore');if(!m)return;
  GV.io=lazyMore(m,null,'2000px 0px',()=>{const g=document.querySelector('#list .grid');if(!g)return false;const from=Math.min(GV.n,GV.list.length),to=Math.min(from+chunkN()*2,GV.list.length);
    g.insertAdjacentHTML('beforeend',gridPart(from,to));GV.n=to;return to<GV.list.length})
}
// 進みぐあい：カードは「もってる」、カードのないバースは「QRあり」で数える
function prog(list){
  if(list.length&&list.every(qrMode))return {o:list.filter(c=>qrCount(c)).length,t:list.length,lab:'QRあり'};
  const own=list.filter(c=>c.ownIds.length);
  if(own.length)return {o:own.filter(owned).length,t:own.length,lab:'もってる'};
  return {o:list.filter(c=>qrCount(c)).length,t:list.length,lab:'QRあり'}}
function renderProgress(){
  if(MINE_SERS.includes(U.ser)){$('prog').innerHTML='';return}
  const p=prog(poolOf(U.ser));
  $('prog').innerHTML=p.t?`<b><em>${p.o}</em> / ${p.t} ${p.lab}</b><div class="bar"><i style="width:${p.o/p.t*100}%"></i></div>`:'';
}
function btabHtml(x){const p=prog(x.list);
  return `<button class="btab" data-s="${esc(x.key)}" aria-pressed="${x.on}"><span>${esc(x.label)}</span><small>${p.t?p.o+' / '+p.t:x.list.length+'こ'}</small><div class="mini"><i style="width:${p.t?p.o/p.t*100:0}%"></i></div></button>`}
// 11b だんえらび：ボタン1つ（だん：ぜんぶ ▼）から、3列のボトムシートで一望してえらぶ
function grpInner(items){const searching=!!(U.q.trim()||nFilters());const on=(!searching&&items.find(x=>x.key===U.grp))||items[0];const p=prog(on.list);
  return `<span class="gl">だん：</span><b>${esc(on.label)}</b><small>${p.t?p.o+' / '+p.t+' '+p.lab:on.list.length+'こ'}</small><span class="gv">▼</span>`}
function grpBtn(items){return `<button class="grpbtn" id="grpbtn" aria-haspopup="dialog">${grpInner(items)}</button>`}
function openGrp(items){
  sheet(`<h3>だんをえらぶ</h3><div class="grpgrid" id="grpgrid">${items.map(btabHtml).join('')}</div><div class="row"><button id="grpc">とじる</button></div>`,()=>{
    $('grpgrid').onclick=e=>{const b=e.target.closest('.btab');if(!b)return;U.grp=b.dataset.s;U.q='';closeSheet();scrollTo(0,0);refresh()};
    $('grpc').onclick=closeSheet;
    const on=$('grpgrid').querySelector('[aria-pressed="true"]');if(on&&on.scrollIntoView)on.scrollIntoView({block:'nearest'})})}
function renderHeader(){
  renderProgress();
  const hd=$('hd');document.body.classList.toggle('editing',U.editing&&U.tab==='coords');
  const qk=U.tab==='coords'&&U.ser==='マイキャラ'?'chara':U.tab;
  if(U.qs&&qk in U.qs){
    const ph={fav:'お気に入りをさがす',chara:'Webフレンドコードをさがす',mix:'マイコーデをさがす'}[qk];
    if(!$('q2')||$('q2').dataset.k!==qk){
      hd.innerHTML=`<label class="search wide-s">${ic('search')}<input id="q2" data-k="${qk}" type="search" placeholder="${ph}" value="${esc(U.qs[qk])}" autocomplete="off" aria-label="${ph}"></label>`;
      $('q2').oninput=e=>{U.qs[qk]=e.target.value;renderMain()};bindClear($('q2'))}
    return}
  if(U.tab!=='coords'){hd.innerHTML='';return}
  const segHtml=`<div class="seg" id="seg">${SERIES_TOP.map(s=>`<button data-k="${s.key}" aria-pressed="${s.key===U.ser}">${s.label}</button>`).join('')}</div>`;
  const bindSeg=()=>{const el=$('seg');const on=el.querySelector('[aria-pressed="true"]');if(on&&on.scrollIntoView&&(on.offsetLeft+on.offsetWidth>el.scrollLeft+el.clientWidth||on.offsetLeft<el.scrollLeft))el.scrollLeft=on.offsetLeft-16;
    el.onclick=e=>{const b=e.target.closest('button');if(!b)return;rememberSer();U.ser=b.dataset.k;ls.set('aipri4-ser',U.ser);serChanged();U.grp='__all';U.f.attr=[];U.f.chara=[];scrollTo(0,0);refresh()}};
  const pool=poolOf(U.ser),groups=[...new Set(pool.map(c=>c.group))];
  if(U.grp!=='__all'&&!groups.includes(U.grp))U.grp='__all';
  const searching=!!(U.q.trim()||nFilters());
  const chips=[{key:'__all',label:'ぜんぶ',list:pool,on:!searching&&U.grp==='__all'},...groups.map(g=>({key:g,label:g,list:pool.filter(c=>c.group===g),on:!searching&&U.grp===g}))];
  const af=[...U.f.chara.map(v=>['chara',v,v]),...U.f.attr.map(v=>['attr',v,v]),...U.f.tag.map(v=>['tag',v,'#'+v]),...U.f.rare.map(v=>['rare',v,v]),
    ...(U.f.fc?[['fc','1','フレンドカード']]:[]),...(U.f.chance?[['chance','1','チャンス']]:[]),...(U.f.qr?[['qr',U.f.qr,U.f.qr==='has'?'QRあり':'QRまだ']]:[]),
    ...(U.f.own?[['own',U.f.own,{own:'もってる',not:'もってない'}[U.f.own]]]:[])];
  const canPick=pool.length>0,hasOwn=U.ser==='おねがいアイプリ'&&pool.some(c=>c.ownIds.length);
  hd.innerHTML=`${segHtml}
    ${pool.length&&U.ser!=='すべて'&&U.ser!=='ついか'&&(groups.length>1||!MINE_SERS.includes(U.ser))?grpBtn(chips):''}
    <div class="qrow"><label class="search wide-s">${ic('search')}<input id="q" type="search" placeholder="さがす" value="${esc(U.q)}" autocomplete="off" aria-label="さがす"></label>
      <button class="fbtn ib" id="fbtn" aria-label="しぼる" title="しぼる" aria-pressed="${!!nFilters()}">${ic('filter')}${nFilters()?`<span class="n">${nFilters()}</span>`:''}</button>
      <button class="fbtn ib" id="sbtn" aria-label="ならべかえ" title="ならべかえ" aria-pressed="${!!U.sort}">${ic('sort')}</button>
      ${hasOwn?`<button class="fbtn ib ownbtn" id="ownbtn" aria-label="${U.editing?'編集おわり':'もってる'}" title="もってる" aria-pressed="${U.editing}">${ic(U.editing?'check':'own')}</button>`:''}
      <button class="fbtn ib chbtn" id="chbtn" aria-pressed="${!!U.f.chance}" aria-label="チャンスだけ" title="チャンスだけ">${ic('chance')}</button></div>
    ${U.picking?`<div class="pickhint"><span>えらんでいます。タップで追加・外す。</span>${canPick?'<button id="pkall">表示中をぜんぶ</button>':''}<button id="pkend" class="off">やめる</button></div>`:''}
    ${U.editing?'<div class="editbar">タップで「もってる・もってない」を切りかえ中です。だんごとに「ぜんぶもってる」も使えます。終わったら「編集おわり」をおしてください。</div>':''}
    ${af.length?`<div class="afs">${af.map(([k,v,l])=>`<button class="af" data-k="${k}" data-v="${esc(v)}">${k==='chara'?`<span class="dot" style="${cvar(v)}"></span>`:''}${esc(l)}${ic('x').replace('class="i"','class="i" style="width:14px;height:14px"')}</button>`).join('')}</div>`:''}`;
  if($('grpbtn'))$('grpbtn').onclick=()=>openGrp(chips);
  bindSeg();
  $('q').oninput=e=>{U.q=e.target.value;renderMain();if($('grpbtn'))$('grpbtn').innerHTML=grpInner(chips)};bindClear($('q'));
  $('fbtn').onclick=openFilter;
  $('sbtn').onclick=openSort;
  $('chbtn').onclick=toggleChance;
  if($('ownbtn'))$('ownbtn').onclick=()=>{U.editing=!U.editing;if(U.editing)U.picking=false;refresh()};
  if($('pkend'))$('pkend').onclick=endPick;
  if($('pkall'))$('pkall').onclick=()=>{const l=shown;const al=l.length&&l.every(c=>U.pick.has(c.key));l.forEach(c=>al?U.pick.delete(c.key):U.pick.add(c.key));refresh()};
  hd.querySelectorAll('.af').forEach(b=>b.onclick=()=>{const k=b.dataset.k,v=b.dataset.v;
    if(['qr','own'].includes(k))U.f[k]='';else if(k==='fc')U.f.fc=false;else if(k==='chance')chanceOff();else U.f[k]=U.f[k].filter(x=>x!==v);refresh()});
}
// 14a チャンスをワンタップで（もう一度おすと もどる）。チャンスがあるのは ひみつ・おねがい（とそれをふくむ すべて）。
// プリマジ・バース・ついか で おしたら すべて のチャンスへ行き、外したら もとのシリーズ（U.chanceFrom）にもどる
const CH_SERS=['すべて','ひみつのアイプリ','おねがいアイプリ'],NOCH_SERS=['ワッチャプリマジ','アイプリバース'];
function toggleChance(){
  if(U.f.chance){chanceOff();scrollTo(0,0);refresh();return}
  U.f.chance=true;U.chanceFrom='';
  if(!CH_SERS.includes(U.ser)){U.chanceFrom=U.ser;rememberSer();U.ser='すべて';ls.set('aipri4-ser',U.ser)}
  U.grp='__all';scrollTo(0,0);refresh();toast(U.chanceFrom?'すべての チャンス':'チャンス',1100)}
function chanceOff(){U.f.chance=false;const back=U.chanceFrom;U.chanceFrom='';if(back&&U.ser==='すべて'&&topSer(back)){U.ser=back;ls.set('aipri4-ser',back)}}
// 自分でシリーズをかえたら もどり先はすてる。チャンスのないシリーズ（プリマジ・バース）では チャンスを外す
function serChanged(){U.chanceFrom='';if(NOCH_SERS.includes(U.ser))U.f.chance=false}
// 19a「きょう使う」：お気に入りのいちばん上に、今日 筐体に読ませる順で ピン留め（コーデのキー・Webフレンドコードは 'FC:'+行の id）。
// この端末だけ（localStorage aipri5-today＝キーの配列）。GAS・見えないタグには入れない。QR を出すのは openToday（13）
const todayKeys=()=>{const v=ls.get('aipri5-today',[]);return Array.isArray(v)?v.filter(k=>typeof k==='string'&&k):[]};
function todaySet(keys){ls.set('aipri5-today',[...new Set(keys)])}
const isToday=k=>todayKeys().includes(k);
function todayToggle(k){const l=todayKeys(),on=!l.includes(k);todaySet(on?[...l,k]:l.filter(x=>x!==k));toast(on?'「きょう使う」に入れました':'「きょう使う」から外しました');return on}
// ピンのボタン（コーデ画面・Webフレンドコードの QR）。おしたら そのボタンだけ 書きかえる
const todayBtnIn=on=>`${ic(on?'check':'pin')}きょう使う`;
function bindTodayBtn(b,k,inner){if(!b)return;b.onclick=()=>{const on=todayToggle(k);b.setAttribute('aria-pressed',on);b.innerHTML=(inner||todayBtnIn)(on)}}   // inner＝中身（23a コーデ画面は 絵だけ）
function todayEntry(k){
  if(String(k).startsWith('FC:')){const a=(S.added||[]).find(x=>isCharaRow(x)&&kindOf(x)==='fc'&&'FC:'+x.id===k);if(!a)return null;
    const l=myCharas();return fcPseudo(a,l.find(x=>x.rows.includes(a))||l[0]||null)}
  return COORD_BY[k]||null}
const todayItems=()=>todayKeys().map(todayEntry).filter(Boolean);   // 消えたコーデのキーは出さない（データを読む前に消してしまわないよう、ここでは けさない）
function todayRow(){const l=todayItems(),ro=U.reorder==='today';
  if(!l.length)return `<p class="tdnone">${ic('pin')}コーデやWebフレンドコードをピン留めできます</p>`;
  return `<section class="today" aria-label="きょう使う"><div class="tdh"><b>${ic('pin')}きょう使う</b><small>${ro?'ドラッグでならべかえ':l.length+'こ'}</small>${ro?`<button class="fbtn" id="tdclr">${ic('x')}ぜんぶ外す</button>`:''}${reorderBar('today',l.length)}</div>
    <div class="tdrow ${ro?'reorder':''}" id="tdbox">${l.map((c,i)=>`<button class="card tdc" data-k="${esc(c.key)}" style="${cvar(c.chara)}" aria-label="${i+1}ばんめ ${esc(nameOf(c)||c.name)}"><span class="tdp">${picTag(c,'')||`<span class="ph">${esc(nameOf(c)||c.name)}</span>`}<span class="tdn">${i+1}</span>${c._fc?`<span class="tdk">${ic('me')}</span>`:''}</span><span class="tdl">${esc(nameOf(c)||c.name)}</span></button>`).join('')}</div></section>`}
function bindTodayRow(){const tb=$('tdbox');
  if($('tdclr'))$('tdclr').onclick=()=>{const old=todayKeys();todaySet([]);U.reorder='';renderMain();toast('「きょう使う」をぜんぶ外しました',6000,{fn:()=>{todaySet(old);renderMain()}})};
  if(!tb)return;
  tb.addEventListener('click',e=>{const b=e.target.closest('.tdc');if(!b)return;e.stopPropagation();if(U.reorder||Date.now()-(U._noClick||0)<400)return;openToday(b.dataset.k)});
  if(U.reorder==='today')bindReorder(tb,'.tdc',n=>n.dataset.k,keys=>{const rest=todayKeys().filter(k=>!keys.includes(k));todaySet([...keys,...rest]);renderMain()});
  else bindLongReorder(tb,'today')}
function renderMain(){
  // 一覧が空のときは grid を通らないので、ここで shown を空にする（消えたコーデを開きつづけないように）
  applyNm();const el=$('list');el.className='';shown=[];CHG=null;   // 16a 内訳のピルは ついか の中だけ（下で作る）
  if(U.tab==='coords'&&U.ser==='マイキャラ'){
    renderCharas(el);
  }else if(U.tab==='coords'){
    const searching=!!(U.q.trim()||nFilters());
    const list=filteredSorted();
    const nt=(S.trashRows||[]).length,mp=U.ser==='ついか'?poolOf('ついか'):[];
    CHG=U.ser==='ついか'?chgMap(mp):null;
    const nNew=mp.filter(isNewCard).length,mk=U.mineKind,mkN={'':mp.length,new:nNew,edit:mp.length-nNew}[mk]||0;
    const mineBar=()=>`<div class="favbar minebar"><div class="mctabs mk" id="mktabs">${[['','すべて',mp.length],['new','新規',nNew],['edit','編集した公式',mp.length-nNew]].map(([k,l,n])=>`<button data-mk="${k}" aria-pressed="${mk===k}"><span>${l}</span><small>${n}</small></button>`).join('')}</div>
      <button class="fbtn ib" id="totrash" aria-label="ごみ箱${nt?'（'+nt+'こ）':''}" title="ごみ箱">${ic('trash')}${nt?`<span class="n">${nt}</span>`:''}</button></div>`+
      (mkN?'':`<div class="empty">${mk==='new'?'<b>新規のカードはまだありません</b>右下の＋から入れられます。':mk==='edit'?'<b>編集した公式カードはまだありません</b>公式カードのコーデ画面の「QR追加」「画像変更」から入れられます。':'<b>まだありません</b>右下の＋か、公式カードのコーデ画面の「QR追加」から入れられます。'}</div>`);
    const addBtn=U.ser==='ついか'?mineBar():U.ser==='マイコーデ'?`<div class="mybtns"><button class="wide pink" id="mixb">${ic('cards')}コーデを作る</button><button class="wide ghostpick pick" id="addqr">${ic('camera')}画像から追加</button></div>`:'';
    if(!poolOf(U.ser).length&&U.ser!=='ついか'&&U.ser!=='マイコーデ'){el.innerHTML=`<div class="empty"><b>まだありません</b>${U.ser==='おねがいアイプリ'||U.ser==='ひみつのアイプリ'?'Apps Script のエディタで importCards を1回実行すると、公式サイトのカードが入ります。':''}</div>`;syncFab();return}
    el.innerHTML=addBtn+(list.length?grid(list,U.q.trim()||U.f.tag.length||U.ser==='ついか'?'':U.ser==='すべて'?'series':searching||U.grp==='__all'?'group':(list.some(evOf)?'ev':'')):(U.ser==='ついか'&&!mkN||U.ser==='マイコーデ'&&!poolOf(U.ser).length?'':U.f.chance&&!U.q.trim()&&nFilters()===1?'<div class="empty"><b>チャンスのカードはありません</b>★をもう一度おすと もどります。</div>':U.f.fc&&!U.q.trim()&&nFilters()===1?'<div class="empty"><b>フレンドカードはまだありません</b>右下の＋か、カードのうらのQRを入れると、ここに出ます。</div>':'<div class="empty"><b>見つかりませんでした</b>ことばを短くするか、しぼりこみを外してみてください。</div>'));
    if($('mixb'))$('mixb').onclick=()=>openMix();
    if($('totrash'))$('totrash').onclick=openTrash;
    if($('mktabs'))$('mktabs').onclick=e=>{const b=e.target.closest('[data-mk]');if(!b||U.mineKind===b.dataset.mk)return;U.mineKind=b.dataset.mk;scrollTo(0,0);renderMain()};
    if(U.ser!=='マイコーデ')bindLongPick(el);
    if($('addqr'))$('addqr').onclick=()=>openAdd(U.ser==='マイコーデ'?{series:'マイコーデ'}:undefined);
  }else if(U.tab==='help'){
    const el2=ls.get('aipri5-errlog',[]);
    el.innerHTML=MANUAL+`<details class="manual errlog"><summary>こまったときの記録（${el2.length?el2.length+'けん':'なし'}）</summary><div class="body">
      ${el2.length?`<p class="hint" style="margin:0 0 8px">アプリがおかしいときは、ここのスクショを送ってください。</p><ol class="errs">${el2.slice().reverse().map(x=>`<li><b>${esc(x.t)}</b> <small>${esc(x.v)}</small><br>${esc(x.m)}${x.w?`<br><small>${esc(x.w)}</small>`:''}</li>`).join('')}</ol>
        <button class="ghost" id="errclr">記録を消す</button>`:'<p class="hint" style="margin:0">エラーの記録はありません。</p>'}
      <p class="hint" style="margin:10px 0 0">アプリのバージョン：${esc(typeof APP_VER!=='undefined'?APP_VER:'')}</p></div></details>`;
    if($('errclr'))$('errclr').onclick=()=>{ls.set('aipri5-errlog',[]);refresh()};
  }else if(U.tab==='fav'){
    const all=favOrdered(COORDS.filter(c=>cstate(c).fav)),q=qWords(U.qs.fav).length,list=all.filter(c=>qHit(c,U.qs.fav));
    if(q&&(U.reorder==='fav'||U.reorder==='today'))U.reorder='';
    const ro=U.reorder==='fav';
    const mlb='';   // 18a マイリストはやめた（タグは下のメニューの「タグ」）
    el.innerHTML=(q?'':todayRow())+(all.length&&!list.length?`<div class="favbar"><span></span>${mlb}</div>`+noHit:list.length?`<div class="favbar"><span>${ro?'ドラッグでならべかえ':list.length+'こ'}</span>${mlb}${q?'':reorderBar('fav',list.length)}</div><div class="rbox ${ro?'reorder':''}" id="favbox">${grid(list,'')}</div>`:`<div class="favbar"><span></span>${mlb}</div><div class="empty"><b>お気に入りはまだありません</b>コーデを開いて ♡ を押すと、ここに集まります。</div>`);
    el.insertAdjacentHTML('beforeend',`<button class="linkbtn" id="tohelp">こまったときの記録・バージョン</button>`);
    bindReorderBtns(el);bindTodayRow();
    if(ro)bindReorder($('favbox'),'.card',n=>shown[+n.dataset.i].key,(keys,moved)=>{saveMove('fav',all.map(c=>c.key),keys,moved);renderMain()});
    else if(!q)bindLongReorder($('favbox'),'fav');
    $('tohelp').onclick=()=>{U.tab='help';scrollTo(0,0);refresh()};
  }else if(U.tab==='mix')renderMixTab(el);
  else if(U.tab==='tags')renderTags(el);
  armMore();syncFab();
}
