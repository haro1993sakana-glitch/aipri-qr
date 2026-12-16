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
  if(!b64)return '';   // 30a 画像だけの Webフレンドコード（QR なし）
  const k='mc:'+b64;if(QR_CACHE[k])return QR_CACHE[k];
  const kept=ls.get('aipri5-svqr',{});
  try{QR_CACHE[k]=makeQr(b64,10,20);   // 15c：白は2マス（10px×2）
    if(kept[b64]!==QR_CACHE[k]){const n={};(S.added||[]).filter(isCharaRow).forEach(a=>{if(kept[a.qr])n[a.qr]=kept[a.qr]});n[b64]=QR_CACHE[k];ls.set('aipri5-svqr',n)}
  }catch(e){QR_CACHE[k]=kept[b64]||''}
  return QR_CACHE[k];
}
const fcWho=a=>String((a&&(a.chara||a.name))||'').trim();
// 12c：アイコン未設定なら、そのキャラの マイコーデ・Webフレンドコードの1まいめの絵（auto）を出す。なければ文字
// 24a pic＝公式キャラの 図鑑のコーデ（offPicCoord）：カードの絵（picTag・imgNext で つぎの候補）。読めなければ うしろの 1文字が見える
function charaChipIcon(name,accMap,auto,pic){const hit=accMap.get(name);if(hit&&hit.ch.thumb)return svIcon(hit.ch,hit.i);
  if(pic)return `<span class="svic auto off" style="${cvar(name)};background:var(--c,#C9AEFF)"><i>${esc([...(name||'？')][0])}</i>${picTag(pic,'',true)}</span>`;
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
// 24a マイキャラの画面は2だん：第1階層＝キャラのタイル（マイキャラ・公式キャラ）→ タップで 第2階層＝そのキャラの Webフレンドコード・マイコーデ（図鑑と同じ .grid）
// U.mcSel：''＝第1階層、'__all'＝ぜんぶ、'c:名前'＝マイキャラ、'o:名前'＝公式キャラ（この端末の aipri5-mcsel。下のメニューの「マイキャラ」をおすと 第1階層）
// 公式キャラ（おねがい・ひみつ）は 登録のあるキャラを先に（多い順）、0件のキャラは その下に「未登録の公式キャラ」の見出しで いつも出す（30c：前は たたんでいたが、ひらく1タップが おしい）
const OFF_SERS=['おねがいアイプリ','ひみつのアイプリ'];
// 公式キャラの一覧（同じ名前は1つ。図鑑で見るときのシリーズは さきに出てきたほう）
function offCharas(){const seen=new Set(),l=[];
  OFF_SERS.forEach(ser=>(CHARA_BY[ser]||[]).forEach(nm=>{const k=norm(nm);if(k&&!seen.has(k)){seen.add(k);l.push({ser,name:nm})}}));return l}
// 24a 公式キャラのアイコンの絵：図鑑（おねがい・ひみつ）の そのキャラの はじめの カードの絵（COORDS の ならび。名前が同じものを先に、なければ ダーク など もとの名前）
// もう手もとにある絵だけを見る（cardPic は アイテムの絵を読みにいくので つかわない＝見ていないカードの絵を読まない）。build() で作りなおす（OFF_PIC=null）
let OFF_PIC=null;
const hasPicNow=c=>!!(picUrl(c.myPic)||c.img||picUrl(c.cardImg)||(c.cardArt&&THUMB[c.cardArt.id]));
function offPicCoord(name){
  if(!OFF_PIC){OFF_PIC=new Map();const base=new Map();
    COORDS.forEach(c=>{if(!OFF_SERS.includes(c.series)||c.loose||String(c.key).includes(':'))return;
      const k=norm(c.chara),b=norm(baseChara(c.chara));if((!k||OFF_PIC.has(k))&&(!b||base.has(b)))return;if(!hasPicNow(c))return;
      if(k&&!OFF_PIC.has(k))OFF_PIC.set(k,c);if(b&&!base.has(b))base.set(b,c)});
    base.forEach((c,b)=>{if(!OFF_PIC.has(b))OFF_PIC.set(b,c)})}
  return OFF_PIC.get(norm(name))||null}
// 21a キャラが自動で決まるときの1行（Webフレンドコード・コーデを作る・画像から追加 の シートで同じ形）
const charaLock=nm=>`<div class="fclock"><span>キャラ：<b>${esc(nm)}</b></span><small>自動で紐づきます</small></div>`;
function goOffChara(ser,nm){U.tab='coords';U.ser=ser;ls.set('aipri4-ser',ser);serChanged();U.grp='__all';U.q='';clearF(U.f);U.f.chara=[charaKey(nm)];scrollTo(0,0);refresh()}
function renderCharas(el){
  const accs=myCharas();accs.forEach(ch=>ch.rows.forEach(a=>charaQrUrl(a.qr)));
  const accMap=new Map(accs.map((ch,i)=>[ch.name,{ch,i}])),noAcc=new Map();
  const fcs=(S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc').map(a=>{const who=fcWho(a);
    const ch=accs.find(x=>x.rows.includes(a))||accs[0]||{name:a.name||who||'マイキャラ',thumb:a.thumb||'',rows:[a]};return {a,ch,who}});
  const mys=poolOf('マイコーデ');
  // 21a 公式キャラ（おねがい・ひみつ）の名前の Webフレンドコード・マイコーデは、マイキャラではなく 公式キャラに入れる
  // （同じ名前のセーブデータがあるときは マイキャラのほう）
  const offL=offCharas(),offBy=new Map(offL.map(o=>[norm(o.name),o])),saveNames=new Set(accs.filter(ch=>ch.save).map(ch=>norm(ch.name)));
  const offOf=n=>{const o=offBy.get(norm(baseChara(n)));return o&&!saveNames.has(norm(n))?o:null};
  const names=new Set(myCharaNames().filter(n=>!offOf(n)).map(norm));
  const rawWho=x=>String((x._fc?fcWho(x._fc):x.chara)||'').trim();
  const whoOf=x=>{const w=rawWho(x);return !w||offOf(w)?'':x._fc||names.has(norm(w))?w:''};
  const offWho=x=>{const o=offOf(rawWho(x));return o?o.name:''};
  const all=mcOrdered([...fcs.map(x=>fcPseudo(x.a,x.ch)),...mys]);
  const fq=qWords(U.qs.chara);
  const hit=x=>x._fc?(!fq.length||fq.every(w=>[x._fc.coord,x._fc.chara,x._fc.name,whoOf(x)].join(' ').includes(w))):qHit(x,U.qs.chara);
  const cntMap=new Map(),autoIc=new Map(),offCnt=new Map();
  all.forEach(x=>{const w=whoOf(x),ow=offWho(x);if(w)cntMap.set(w,(cntMap.get(w)||0)+1);if(ow)offCnt.set(ow,(offCnt.get(ow)||0)+1);
    if(w&&!autoIc.has(w)){let u='';try{u=(x._fc&&x._fc.thumb)||coordImg(x)}catch(e){}if(u)autoIc.set(w,u)}});
  MC_AUTO=autoIc;
  // セーブデータだけのマイキャラ（コード0件）もタイルに出す（名前の変更・削除の入口をなくさない）
  accs.forEach(ch=>{const n=String(ch.name||'').trim();if(n&&!cntMap.has(n)&&!offOf(n))cntMap.set(n,0)});
  const charaList=[...cntMap.entries()].map(([name,count])=>({name,count,k:'c:'+name,acc:accMap.get(name)||null}))
    .sort((a,b)=>(b.count-a.count)||((a.acc?0:1)-(b.acc?0:1))||a.name.localeCompare(b.name,'ja'));
  let sel=U.mcSel||'';
  // 21a 前は マイキャラのほうだった 公式キャラ（Webフレンドコードのキャラ）を えらんでいたら、公式キャラへ
  if(sel.startsWith('c:')&&!charaList.some(x=>x.k===sel)&&offOf(sel.slice(2))){sel='o:'+offOf(sel.slice(2)).name;U.mcSel=sel;ls.set('aipri5-mcsel',sel)}
  const active=charaList.find(x=>x.k===sel)||null;
  const offAct=!active&&sel.startsWith('o:')?offL.find(o=>'o:'+o.name===sel)||null:null,offN=offAct?offCnt.get(offAct.name)||0:0;
  // 24a えらんでいたキャラが なくなった（名前をかえた・消した）ら キャラの一覧（第1階層）へ
  // （GAS で 起動してすぐ＝まだ行を読んでいないときは おぼえているキャラを けさない）
  if(sel&&sel!=='__all'&&!active&&!offAct){sel='';if((S.added||[]).length){U.mcSel='';ls.set('aipri5-mcsel','')}}
  // 24a タイル → そのキャラ → ［‹ キャラ一覧へ］で、タイルの スクロールの位置に もどる（下のメニューから来たときは いちばん上）
  // 上の部分が小さくなっていた（body.mini）ときは 小さくしてから もどす（19 の スクロールで 小さくする しくみが 位置を ずらさないように）
  const setSel=k=>{if(!U.mcSel)U.mcY=[scrollY,document.body.classList.contains('mini')];U.mcSel=k;ls.set('aipri5-mcsel',k);U.reorder='';renderMain();
    if(k||!U.mcY){scrollTo(0,0);return}if(U.mcY[1])document.body.classList.add('mini');scrollTo(0,U.mcY[0])};
  // セーブデータ・マイキャラをたすのは、右下の＋（FAB）のメニューから。なおす・消すは キャラをえらんで えんぴつ
  const openAccAdd=()=>sheet(`<h3>マイキャラ・セーブデータ追加</h3><div class="mcplist">
    <button class="mcpi" id="mapnew">${ic('plus')}<span>新しいマイキャラ・セーブデータ</span></button>
    ${accs.map((ch,i)=>ch.save?'':`<button class="mcpi" data-sva="${i}">${svIcon(ch,i)}<span>${esc(ch.name||'マイキャラ')}にセーブデータを入れる</span></button>`).join('')}</div>
    <div class="row"><button id="mapc">とじる</button></div>`,()=>{
    $('mapnew').onclick=()=>{closeSheet();openCharaEdit(null)};$('mapc').onclick=closeSheet;
    $('sheet').querySelectorAll('[data-sva]').forEach(b=>b.onclick=()=>{const ch=accs[+b.dataset.sva];closeSheet();if(ch){openCharaEdit(ch);const f=$('mf_save');if(f)f.click()}})});
  const offIc=o=>charaChipIcon(o.name,noAcc,'',offPicCoord(o.name));
  // 31a いちばん上に［すべて｜マイキャラ｜公式キャラ］（使う人の要望：ふだんは すべて で 画像を見わたし、キャラごとに 見たいときだけ タブ）。
  // すべて＝U.mcSel '__all'（下のメニューから来たときも ここ）、マイキャラ・公式キャラ＝U.mcSel '' と U.mcGrp（aipri5-mcgrp）の キャラのタイル
  const grpOf=k=>String(k).startsWith('o:')?'off':'mine';
  let grp=U.mcGrp||ls.get('aipri5-mcgrp','');if(grp!=='mine'&&grp!=='off')grp=charaList.length?'mine':'off';
  const segH=cur=>`<div class="mcseg" id="mcseg" role="tablist" aria-label="マイキャラの 見かた">${[['all','すべて'],['mine','マイキャラ'],['off','公式キャラ']].map(([k,l])=>`<button role="tab" data-g="${k}" aria-selected="${k===cur}">${l}</button>`).join('')}</div>`;
  const bindSeg=()=>{const sg=$('mcseg');if(!sg)return;sg.onclick=e=>{const b=e.target.closest('[data-g]');if(!b||b.getAttribute('aria-selected')==='true')return;const g=b.dataset.g;
    if(g!=='all'){U.mcGrp=g;ls.set('aipri5-mcgrp',g)}U.mcY=null;U.mcSel=g==='all'?'__all':'';ls.set('aipri5-mcsel',U.mcSel);U.reorder='';renderMain();scrollTo(0,0)}};
  // ---------- 第1階層：キャラのタイル（マイキャラ か 公式キャラ） ----------
  if(!sel){
    shown=[];U.reorder='';
    const tc=mcTileCols(),grid2=h=>`<div class="mctiles" data-c="${tc}" style="--tc:${tc}">${h}</div>`;
    // さがしているときは、名前が合う か ヒットした コード・コーデ のある キャラだけ。数は ヒットした数
    const hitN=new Map(),offHit=new Map(),hits=fq.length?all.filter(hit):all;
    if(fq.length)hits.forEach(x=>{const w=whoOf(x),ow=offWho(x);if(w)hitN.set(w,(hitN.get(w)||0)+1);if(ow)offHit.set(ow,(offHit.get(ow)||0)+1)});
    const nameHit=n=>fq.every(w=>String(n).includes(w));
    const mineL=fq.length?charaList.filter(x=>nameHit(x.name)||hitN.get(x.name)):charaList;
    const nOf=o=>fq.length?offHit.get(o.name)||0:offCnt.get(o.name)||0;
    const offShow=fq.length?offL.filter(o=>nameHit(o.name)||offHit.get(o.name)):offL;
    const offHas=offShow.filter(o=>offCnt.get(o.name)).sort((a,b)=>nOf(b)-nOf(a)),offRest=offShow.filter(o=>!offCnt.get(o.name));
    const tile=(k,name,icon,n)=>`<button class="mct" data-k="${esc(k)}" aria-label="${esc(name)}${n===null?'':'（'+n+'）'}">${icon}<b>${esc(name)}</b>${n===null?'':`<small class="tbadge${n?'':' zero'}">${n}</small>`}</button>`;
    const body=grp==='mine'
      ?(mineL.length?grid2(mineL.map(x=>tile(x.k,x.name,charaChipIcon(x.name,accMap,autoIc.get(x.name)),fq.length?hitN.get(x.name)||0:x.count)).join(''))
        :fq.length?noHit:'<p class="mcnone">マイキャラはまだいません。右下の＋から入れられます</p>')
      :!offShow.length?noHit
      :`${offHas.length?`<h4 class="mcsh">登録のある公式キャラ<small>${offHas.length}人</small></h4>`+grid2(offHas.map(o=>tile('o:'+o.name,o.name,offIc(o),nOf(o))).join('')):''}
      ${offRest.length?`<h4 class="mcsh mcsh-un">未登録の公式キャラ<small>${offRest.length}人</small></h4>`+grid2(offRest.map(o=>tile('o:'+o.name,o.name,offIc(o),null)).join('')):''}`;
    el.innerHTML=`${segH(grp)}<div class="mcl">${body}</div>`;
    bindSeg();
    el.querySelectorAll('.mcl [data-k]').forEach(b=>b.onclick=()=>{if(Date.now()-(U._noClick||0)<400)return;setSel(b.dataset.k)});   // ピンチの直後の タップは とらない
    MC_ADD={who:'',off:false,top:true,fc:()=>editFc(accs[0]||null,null,'',false),mix:()=>openMix({chara:''}),img:()=>openAdd({series:'マイコーデ',chara:''}),acc:openAccAdd};
    syncFab();return}
  const isAll=!active&&!offAct;
  // ---------- 第2階層：えらんだキャラ（または ぜんぶ）の Webフレンドコード・マイコーデ ----------
  const rows=(active?all.filter(x=>norm(whoOf(x))===norm(active.name)):offAct?all.filter(x=>offWho(x)===offAct.name):all).filter(hit);
  if(fq.length&&U.reorder)U.reorder='';const ro=U.reorder==='mc';
  const acc=active&&active.acc?active.acc:null;
  // 上の行：［‹ キャラ一覧へ］と、右に マイキャラは セーブデータの QR・えんぴつ、公式キャラは［図鑑で見る ›］（セーブデータ・📷 はない）
  // （ならべかえの あいだは 図鑑へ行かない＝［図鑑で見る］を出さない）
  const icon=active?`<span class="mcic">${charaChipIcon(active.name,accMap,autoIc.get(active.name))}${acc?`<button class="icbadge" id="mcicb" aria-label="アイコンの画像をえらぶ">${ic('camera')}</button>`:''}</span>`
    :offAct?`<span class="mcic">${offIc(offAct)}</span>`:'';
  // 30a 第2階層の上に キャラのタブ（30c：1行6つで 折り返して ぜんぶ見える）：一覧へ もどらずに となりのキャラへ（使う人の要望「タブがないと選びづらい」）
  // 出すのは ぜんぶ・マイキャラ・登録のある公式キャラだけ（未登録の公式キャラまで ならべると 長すぎる＝24a の理由）。ならべかえ中・さがし中は出さない
  const offTabs=offL.filter(o=>offCnt.get(o.name)).sort((a,b)=>offCnt.get(b.name)-offCnt.get(a.name));
  // 31a キャラのタブは 同じ なかま（マイキャラ／公式キャラ）だけ。すべて は いちばん上の タブ（すべての 画面では キャラのタブを出さない）
  const tabL=active?charaList.map(x=>({k:x.k,name:x.name,icon:charaChipIcon(x.name,accMap,autoIc.get(x.name))}))
    :offAct?[...offTabs.map(o=>({k:'o:'+o.name,name:o.name,icon:offIc(o)})),...(!offCnt.get(offAct.name)?[{k:'o:'+offAct.name,name:offAct.name,icon:offIc(offAct)}]:[])]:[];
  const tabsH=!ro&&!fq.length&&tabL.length>1?`<div class="chtabs" id="mctabs" role="tablist" aria-label="キャラをえらぶ">${tabL.map(t=>`<button class="chtab" role="tab" data-k="${esc(t.k)}" aria-selected="${t.k===sel}">${t.icon}<span>${esc(t.name)}</span></button>`).join('')}</div>`:'';
  el.innerHTML=isAll?`${segH('all')}<div class="mchead"><b>すべて</b><small>${ro?'ドラッグでならべかえ':rows.length+'コーデ'}</small>${fq.length?'':reorderBar('mc',rows.length)}</div>
    ${rows.length?`<div class="rbox ${ro?'reorder':''}" id="mcbox">${grid(rows,'')}</div>`:fq.length?noHit:'<p class="mcnone">右下の＋から入れられます</p>'}`
  :`<div class="mcnav"><button class="mcback" id="mcback">${ic('back')}${active?'マイキャラ':'公式キャラ'}の一覧へ</button>
      ${acc&&acc.ch.save?`<button class="mcsv" id="mcsv" aria-label="セーブデータのQR">${ic('qr')}</button>`:''}${acc?`<button class="sved" id="mced" aria-label="へんしゅう">${ic('pen')}</button>`:''}${offAct&&!ro?`<button class="mcdex" id="mcdex">${ic('book')}図鑑で見る${ic('next')}</button>`:''}</div>
    ${tabsH}<div class="mchead">${icon}<b>${esc(active?active.name:offAct?offAct.name:'ぜんぶ')}</b>${offAct&&!offN?'':`<small>${ro?'ドラッグでならべかえ':rows.length+'コーデ'}</small>`}${fq.length?'':reorderBar('mc',rows.length)}</div>
    ${rows.length?`<div class="rbox ${ro?'reorder':''}" id="mcbox">${grid(rows,'')}</div>`:offAct&&!offN?'<p class="mcnone">まだ登録がありません。右下の＋から追加できます</p>':fq.length?noHit:'<p class="mcnone">右下の＋から入れられます</p>'}
`;
  if(!rows.length)shown=[];
  bindSeg();
  if($('mcback'))$('mcback').onclick=()=>{const g=grpOf(sel);if(g!==grp){U.mcY=null}U.mcGrp=g;ls.set('aipri5-mcgrp',g);setSel('')};
  if($('mctabs')){const tb=$('mctabs');   // 30c 1行6つで 折り返す（よこスクロールしない）
    tb.onclick=e=>{const b=e.target.closest('.chtab');if(!b||b.dataset.k===sel)return;setSel(b.dataset.k)}}
  if($('mcsv'))$('mcsv').onclick=()=>openOneQr(acc.ch,acc.i,acc.ch.save);
  if($('mcdex'))$('mcdex').onclick=()=>goOffChara(offAct.ser,offAct.name);
  if($('mced'))$('mced').onclick=()=>openCharaEdit(acc.ch);
  if($('mcicb'))$('mcicb').onclick=()=>{openCharaEdit(acc.ch);const f=$('svicon');if(f)f.click()};
  bindReorderBtns(el);
  if(ro)bindReorder($('mcbox'),'.card',n=>shown[+n.dataset.i].key,(keys,moved)=>{saveMove('mc',all.map(x=>x.key),keys,moved);renderMain()});
  // 長おし：Webフレンドコードは「なおす」、マイコーデは「ならべかえ」
  else if(!fq.length)bindLongReorder($('mcbox'),'mc',card=>{const x=shown[+card.dataset.i];if(!x||!x._fc)return false;const r=fcs.find(y=>y.a===x._fc);if(r)editFc(r.ch,r.a);return true});
  // 14a ついかは右下の＋（FAB）から。えらんでいるキャラにつける（21a 公式キャラも同じ）
  const pick=active?active.name:offAct?offAct.name:'';
  MC_ADD={who:pick,off:!!offAct,top:isAll,fc:()=>active?editFc(acc?acc.ch:accs[0]||null,null,active.name,true):editFc(accs[0]||null,null,pick,!!pick),
    mix:()=>openMix({chara:pick}),img:()=>openAdd({series:'マイコーデ',chara:pick}),acc:openAccAdd};
  syncFab();   // ＋の よみあげ名（「いのりに追加」）を えらんだキャラに
}
// 14a マイキャラの＋：えらんでいるキャラに Webフレンドコード／コーデを作る／画像から追加、と マイキャラ・セーブデータ追加
// 21a 公式キャラを えらんでいるときは、マイキャラ・セーブデータは「じぶんのマイキャラ」として うすく（いのりの ものではないので）
// 24a 第1階層（キャラの一覧）では マイキャラ・セーブデータを いちばん上に
let MC_ADD=null;
function openMcAdd(){const m=MC_ADD;if(!m)return;
  const accB=`<button class="bact${m.off?' dim':''}" data-k="acc" id="mcacc">${ic('me')}<span>マイキャラ・セーブデータ</span></button>`;
  sheet(`<h3>${m.who?esc(m.who)+'に追加':'マイキャラに追加'}</h3><div class="bacts">
    ${m.top?accB+'<h4 class="bacth">Webフレンドコード・マイコーデ</h4>':''}
    <button class="bact" data-k="fc" id="fcadd">${ic('qr')}<span>Webフレンドコード<small>画像のまま入れる・QRも読む</small></span></button>
    <button class="bact" data-k="mix" id="mixb">${ic('cards')}<span>コーデを作る（パーツをえらぶ）</span></button>
    <button class="bact" data-k="img" id="addqr">${ic('camera')}<span>画像から追加（マイコーデ）</span></button>
    ${m.top?'':`<h4 class="bacth">${m.off?'じぶんのマイキャラ':'マイキャラ'}</h4>${accB}`}</div>
    <div class="row"><button id="mac">とじる</button></div>`,()=>{
    $('sheet').querySelectorAll('.bact[data-k]').forEach(b=>b.onclick=()=>{const k=b.dataset.k;closeSheet();m[k]()});$('mac').onclick=closeSheet})}
