// ==== src/js/08-view-mychara.js：マイキャラの画面（一覧・アイコン・QR の絵） ====
// ---------- マイキャラ（キャラごとに、セーブカード＝ゲーム機でログイン と フレコ＝アイプリ・バースでよびだす をまとめる） ----------
// 「ついかしたQR」と同じシートに、シリーズ「マイキャラ」、パーツ「セーブ」か「フレコ」の行として保存する（サーバーの変更なし）。
// 同じ名前の行が1人のキャラ。前に「セーブカード」として入れた行も、そのまま同じキャラのセーブカードとして使う。スクショそのものは保存しない
const CHARA_SER='マイキャラ',OLD_SAVE_SER='セーブカード';
const isCharaRow=a=>!!a&&(a.series===CHARA_SER||a.series===OLD_SAVE_SER);
const kindOf=a=>a&&a.part==='フレコ'?'fc':'save';
const KIND={
  save:{part:'セーブ',label:'セーブカード',use:'game',how:'アイプリのサイトのマイキャラルームで「セーブカード」を出して、スクショをとってからえらんでね。'},
  fc:{part:'フレコ',label:'Webフレンドコード',use:'both',how:'マイキャラの「Webフレンドコード」の画像（スクショ）をえらんでね。'}};
// QRの使えるところ（使う人のメモより）：フレコはアイプリでもバースでも、カードのQR（コーデ・フレカ）はバースだけ
const USE={both:'アイプリ・バース どっちでも使える',verse:'バースだけで使える',game:'ゲーム機でログイン'};
const useTag=(k,extra)=>`<span class="use ${k}">${k==='both'?ic('check'):k==='game'?ic('qr'):''}${USE[k]}${extra?'・'+extra:''}</span>`;
function myCharas(){
  const m=new Map();
  (S.added||[]).filter(isCharaRow).slice().sort((a,b)=>(a.created||0)-(b.created||0)).forEach(a=>{
    const k=norm(a.name)||a.id;let ch=m.get(k);
    if(!ch){ch={key:k,name:a.name||'',thumb:'',rows:[],save:null,fc:null};m.set(k,ch)}
    ch.rows.push(a);if(!ch.thumb&&a.thumb)ch.thumb=a.thumb;const kd=kindOf(a);if(!ch[kd])ch[kd]=a;
  });
  return [...m.values()];
}
function cacheAdded(){if(IS_GAS)return;const c0=ls.get('aipri5-state',null);const cs=c0&&c0.fmt===2?c0:fromV1(c0||{});cs.added=[...(S.added||[]),...(S.trashRows||[])];cs.trash={...(S.trash||{})};ls.set('aipri5-state',cs)}
const SV_COL=['#FF9CCB,#E8338B','#C9AEFF,#8B62E6','#9ADBFF,#4A9FE8','#FFD681,#FF8FB1','#A4E8CB,#38B58E'];
function svIcon(a,i){return `<span class="svic" style="background:linear-gradient(135deg,${SV_COL[(i||0)%SV_COL.length]})">${a&&a.thumb?`<img src="${esc(a.thumb)}" alt="">`:esc([...((a&&a.name)||'？').trim()||'？'][0])}</span>`}
// マイキャラのQR：作った絵はスマホにも残して、電波がなくても出せるようにする
function charaQrUrl(b64){
  const k='mc:'+b64;if(QR_CACHE[k])return QR_CACHE[k];
  const kept=ls.get('aipri5-svqr',{});
  try{QR_CACHE[k]=makeQr(b64,10,20);   // 15c：白は2マス（10px×2）
    if(kept[b64]!==QR_CACHE[k]){const n={};(S.added||[]).filter(isCharaRow).forEach(a=>{if(kept[a.qr])n[a.qr]=kept[a.qr]});n[b64]=QR_CACHE[k];ls.set('aipri5-svqr',n)}
  }catch(e){QR_CACHE[k]=kept[b64]||''}
  return QR_CACHE[k];
}
const fcWho=a=>String((a&&(a.chara||a.name))||'').trim();
const MC_TOP=6;
// 12c：アイコン未設定なら、そのキャラの マイコーデ・Webフレンドコードの1まいめの絵（auto）を出す。なければ文字
function charaChipIcon(name,accMap,auto){const hit=accMap.get(name);if(hit&&hit.ch.thumb)return svIcon(hit.ch,hit.i);
  if(auto)return `<span class="svic auto" style="${cvar(name)};background:var(--c,#C9AEFF)"><img src="${esc(auto)}" alt="" onerror="this.remove()"></span>`;
  return hit?svIcon(hit.ch,hit.i):`<span class="svic" style="${cvar(name)};background:var(--c,#C9AEFF)">${esc([...(name||'？')][0])}</span>`}
// マイキャラの画面（11g）：えらんだキャラの Webフレンドコードとマイコーデを、図鑑と同じ一覧（.grid）にまとめて出す
// マイコーデは c.chara がマイキャラの名前と同じなら、そのキャラの中に出る（キャラなし・公式キャラのものは「ぜんぶ」だけ）
function fcPseudo(a,ch){const who=fcWho(a);
  return {key:'FC:'+a.id,series:CHARA_SER,group:'マイキャラ',name:String(a.coord||'').trim()||'なまえなし',chara:who,img:'',cardImg:a.thumb||'',myPic:'',look:'',mylook:'',cardArt:null,itemArt:null,ownIds:[],cardQrs:[],parts:[],_fc:a,_ch:ch}}
function myCharaNames(){const s=new Set();myCharas().forEach(ch=>{const n=String(ch.name||'').trim();if(n)s.add(n)});
  (S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc').forEach(a=>{const w=String(fcWho(a)||'').trim();if(w)s.add(w)});return [...s]}
// 一覧の順：見えないタグ「順:mc:」。まだないときは、Webフレンドコード→マイコーデ、それぞれ 11e の順（順:fc: / 順:my:）
function mcOrdered(l){const old=x=>{const r=rankOf(x._fc?'fc':'my',x.key);return r===null?1e9:r};
  return byRank('mc',l,x=>x.key,(a,b)=>((a._fc?0:1)-(b._fc?0:1))||(old(a)-old(b)))}
// 18a マイキャラのアイコンの自動の絵（マイキャラの画面で作ったもの。まだなら ここで作る）。右上のセーブデータのシートでも同じ絵を出す
let MC_AUTO=null;
function mcAutoIcons(){if(MC_AUTO)return MC_AUTO;const m=new Map(),names=new Set(myCharaNames().map(norm));
  (S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc').forEach(a=>{const w=String(fcWho(a)||'').trim();if(w&&a.thumb&&!m.has(w))m.set(w,a.thumb)});
  poolOf('マイコーデ').forEach(c=>{const w=names.has(norm(c.chara||''))?String(c.chara).trim():'';if(w&&!m.has(w)){let u='';try{u=coordImg(c)}catch(e){}if(u)m.set(w,u)}});
  return m}
// 18a マイキャラの画面の上：区切りのあとに 公式キャラ（おねがい・ひみつ）のチップ。おすと、そのシリーズの図鑑を そのキャラでしぼって出す
const OFF_SERS=['おねがいアイプリ','ひみつのアイプリ'];
function offCharaRow(){return `<div class="mcoff" role="group" aria-label="公式キャラ"><span class="mcsep">公式キャラ</span>${OFF_SERS.map(ser=>(CHARA_BY[ser]||[]).map(nm=>
  `<button class="mcoc" data-oc="${esc(ser+'|'+nm)}"><span class="svic" style="${cvar(nm)};background:var(--c,#C9AEFF)">${esc([...nm][0])}</span><span>${esc(nm)}</span></button>`).join('')).join('<span class="mcsep2"></span>')}</div>`}
function goOffChara(ser,nm){U.tab='coords';U.ser=ser;ls.set('aipri4-ser',ser);serChanged();U.grp='__all';U.q='';clearF(U.f);U.f.chara=[charaKey(nm)];scrollTo(0,0);refresh()}
function renderCharas(el){
  const accs=myCharas();accs.forEach(ch=>ch.rows.forEach(a=>charaQrUrl(a.qr)));
  const accMap=new Map(accs.map((ch,i)=>[ch.name,{ch,i}]));
  const fcs=(S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc').map(a=>{const who=fcWho(a);
    const ch=accs.find(x=>x.rows.includes(a))||accs[0]||{name:a.name||who||'マイキャラ',thumb:a.thumb||'',rows:[a]};return {a,ch,who}});
  const mys=poolOf('マイコーデ');
  const names=new Set(myCharaNames().map(norm));
  const whoOf=x=>x._fc?String(fcWho(x._fc)||'').trim():(names.has(norm(x.chara||''))?String(x.chara).trim():'');
  const all=mcOrdered([...fcs.map(x=>fcPseudo(x.a,x.ch)),...mys]);
  const fq=qWords(U.qs.chara);
  const hit=x=>x._fc?(!fq.length||fq.every(w=>[x._fc.coord,x._fc.chara,x._fc.name,whoOf(x)].join(' ').includes(w))):qHit(x,U.qs.chara);
  const cntMap=new Map(),autoIc=new Map();
  all.forEach(x=>{const w=whoOf(x);if(w)cntMap.set(w,(cntMap.get(w)||0)+1);
    if(w&&!autoIc.has(w)){let u='';try{u=(x._fc&&x._fc.thumb)||coordImg(x)}catch(e){}if(u)autoIc.set(w,u)}});
  MC_AUTO=autoIc;
  // セーブデータだけのマイキャラ（コード0件）もチップに出す（名前の変更・削除の入口をなくさない）
  accs.forEach(ch=>{const n=String(ch.name||'').trim();if(n&&!cntMap.has(n))cntMap.set(n,0)});
  const charaList=[...cntMap.entries()].map(([name,count])=>({name,count,k:'c:'+name,acc:accMap.get(name)||null}))
    .sort((a,b)=>(b.count-a.count)||((a.acc?0:1)-(b.acc?0:1))||a.name.localeCompare(b.name,'ja'));
  // まだ何もえらんでいなくて、一覧が0件（セーブデータだけ）なら、さいしょのマイキャラを開く。あれば ぜんぶ
  const firstAcc=charaList.find(x=>x.acc);
  let sel=U.mcSel||'__all';
  if(!U.mcSel&&!all.length&&firstAcc){sel=firstAcc.k;U.mcSel=sel;ls.set('aipri5-mcsel',sel)}  // 自動でえらんだキャラもおぼえる
  const active=charaList.find(x=>x.k===sel)||null;
  let vis=charaList.slice(0,MC_TOP);
  if(active&&!vis.includes(active))vis=[...charaList.slice(0,Math.max(0,MC_TOP-1)),active];
  const moreN=charaList.length-vis.length;
  const rows=(active?all.filter(x=>norm(whoOf(x))===norm(active.name)):all).filter(hit);
  if(fq.length&&U.reorder)U.reorder='';const ro=U.reorder==='mc';
  const setSel=k=>{U.mcSel=k;ls.set('aipri5-mcsel',k);renderMain()};
  const openMore=()=>sheet(`<h3>キャラをえらぶ（${charaList.length}人）</h3><div class="mcplist">
    <button class="mcpi" data-k="__all" aria-pressed="${!active}"><span>ぜんぶ</span><small>${all.length}コーデ</small></button>
    ${charaList.map(x=>`<button class="mcpi" data-k="${esc(x.k)}" aria-pressed="${active===x}">${charaChipIcon(x.name,accMap,autoIc.get(x.name))}<span>${esc(x.name)}</span><small>${x.count}コーデ</small></button>`).join('')}</div>
    <div class="row"><button id="mcpc">とじる</button></div>`,()=>{
    $('sheet').querySelectorAll('.mcpi').forEach(b=>b.onclick=()=>{closeSheet();setSel(b.dataset.k)});
    $('mcpc').onclick=closeSheet});
  // セーブデータ・マイキャラをたすのは、右下の＋（FAB）のメニューから（14a。12a のチップの右はしの＋はなくした）。なおす・消すは キャラをえらんで えんぴつ
  const openAccAdd=()=>sheet(`<h3>マイキャラ・セーブデータ追加</h3><div class="mcplist">
    <button class="mcpi" id="mapnew">${ic('plus')}<span>新しいマイキャラ・セーブデータ</span></button>
    ${accs.map((ch,i)=>ch.save?'':`<button class="mcpi" data-sva="${i}">${svIcon(ch,i)}<span>${esc(ch.name||'マイキャラ')}にセーブデータを入れる</span></button>`).join('')}</div>
    <div class="row"><button id="mapc">とじる</button></div>`,()=>{
    $('mapnew').onclick=()=>{closeSheet();openCharaEdit(null)};$('mapc').onclick=closeSheet;
    $('sheet').querySelectorAll('[data-sva]').forEach(b=>b.onclick=()=>{const ch=accs[+b.dataset.sva];closeSheet();if(ch){openCharaEdit(ch);const f=$('mf_save');if(f)f.click()}})});
  el.innerHTML=`${`<div class="mctabs">
      <button data-k="__all" aria-pressed="${!active}"><span>ぜんぶ</span><small>${all.length}</small></button>
      ${vis.map(x=>`<button data-k="${esc(x.k)}" aria-pressed="${active===x}">${charaChipIcon(x.name,accMap,autoIc.get(x.name))}<span>${esc(x.name)}</span><small>${x.count}</small></button>`).join('')}
      ${moreN>0?`<button class="mcmore" id="mcmore">ほか${moreN}人</button>`:''}
    </div>`}${offCharaRow()}
    <div class="mchead">${active?`<span class="mcic">${charaChipIcon(active.name,accMap,autoIc.get(active.name))}${active.acc?`<button class="icbadge" id="mcicb" aria-label="アイコンの画像をえらぶ">${ic('camera')}</button>`:''}</span>`:''}<b>${esc(active?active.name:all.length||accs.length?'ぜんぶ':'マイキャラはまだいません')}</b>${active&&active.acc?`<button class="sved" id="mced" aria-label="へんしゅう">${ic('pen')}</button>`:''}${!active&&!all.length&&!accs.length?'':`<small>${ro?'ドラッグでならべかえ':rows.length+'コーデ'}</small>`}${fq.length?'':reorderBar('mc',rows.length)}</div>${!active&&!all.length&&!accs.length?'<p class="mcnone">右下の＋から入れられます</p>':''}
    ${rows.length?`<div class="rbox ${ro?'reorder':''}" id="mcbox">${grid(rows,'')}</div>`:fq.length?noHit:''}
`;
  if(!rows.length)shown=[];
  el.querySelectorAll('.mctabs [data-k]').forEach(b=>b.onclick=()=>setSel(b.dataset.k));
  if($('mcmore'))$('mcmore').onclick=openMore;
  el.querySelectorAll('[data-oc]').forEach(b=>b.onclick=()=>{const [ser,nm]=b.dataset.oc.split('|');goOffChara(ser,nm)});
  if($('mced')&&active&&active.acc)$('mced').onclick=()=>openCharaEdit(active.acc.ch);
  if($('mcicb'))$('mcicb').onclick=()=>{openCharaEdit(active.acc.ch);const f=$('svicon');if(f)f.click()};
  bindReorderBtns(el);
  if(ro)bindReorder($('mcbox'),'.card',n=>shown[+n.dataset.i].key,(keys,moved)=>{saveMove('mc',all.map(x=>x.key),keys,moved);renderMain()});
  // 長おし：Webフレンドコードは「なおす」、マイコーデは「ならべかえ」
  else if(!fq.length)bindLongReorder($('mcbox'),'mc',card=>{const x=shown[+card.dataset.i];if(!x||!x._fc)return false;const r=fcs.find(y=>y.a===x._fc);if(r)editFc(r.ch,r.a);return true});
  // 14a ついかは右下の＋（FAB）から。えらんでいるキャラにつける
  const pick=active?active.name:'';
  MC_ADD={who:pick,fc:()=>active?editFc(active.acc?active.acc.ch:accs[0]||null,null,active.name,true):editFc(accs[0]||null,null,'',false),
    mix:()=>openMix({chara:pick}),img:()=>openAdd({series:'マイコーデ',chara:pick}),acc:openAccAdd};
}
// 14a マイキャラの＋：えらんでいるキャラに Webフレンドコード／コーデを作る／画像から追加、と マイキャラ・セーブデータ追加
let MC_ADD=null;
function openMcAdd(){const m=MC_ADD;if(!m)return;
  sheet(`<h3>${m.who?esc(m.who)+'に追加':'マイキャラに追加'}</h3><div class="bacts">
    <button class="bact" data-k="fc" id="fcadd">${ic('qr')}<span>Webフレンドコード<small>スクショを読む</small></span></button>
    <button class="bact" data-k="mix" id="mixb">${ic('cards')}<span>コーデを作る（パーツをえらぶ）</span></button>
    <button class="bact" data-k="img" id="addqr">${ic('camera')}<span>画像から追加（マイコーデ）</span></button>
    <h4 class="bacth">マイキャラ</h4>
    <button class="bact" data-k="acc" id="mcacc">${ic('me')}<span>マイキャラ・セーブデータ</span></button></div>
    <div class="row"><button id="mac">とじる</button></div>`,()=>{
    $('sheet').querySelectorAll('.bact[data-k]').forEach(b=>b.onclick=()=>{const k=b.dataset.k;closeSheet();m[k]()});$('mac').onclick=closeSheet})}
