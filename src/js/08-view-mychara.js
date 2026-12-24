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
function cacheAdded(){if(IS_GAS)return;const c0=ls.get('aipri5-state',null);const cs=c0&&c0.fmt===2?c0:fromV1(c0||{});cs.added=[...(S.added||[]),...(S.trashRows||[])];cs.trash={...(S.trash||{})};ls.set('aipri5-state',packState(cs));keepThumbs()}
const SV_COL=['#FF9CCB,#E8338B','#C9AEFF,#8B62E6','#9ADBFF,#4A9FE8','#FFD681,#FF8FB1','#A4E8CB,#38B58E'];
function svIcon(a,i){return `<span class="svic" style="background:linear-gradient(135deg,${SV_COL[(i||0)%SV_COL.length]})">${a&&a.thumb?`<img src="${esc(a.thumb)}" alt="">`:esc([...((a&&a.name)||'？').trim()||'？'][0])}</span>`}
// マイキャラのQR：作った絵はスマホにも残して、電波がなくても出せるようにする
function charaQrUrl(b64){
  if(b64&&b64.startsWith('IMG:'))return b64.slice(4);   // 38a 写真のままの QR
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
// 34a いちばん上に［マイキャラ｜おねがい｜ひみつ｜その他］、その下に キャラ名だけの チップ（顔のアイコンなし・折り返し）、すぐ下に カードの一覧（図鑑と同じ .grid）。
// 前の［すべて］と キャラのタイル（第1階層）は なくした。チップを えらんでいないときは そのタブの ぜんぶ。もう一度おすと 外れる
// U.mcGrp（aipri5-mcgrp）＝タブ、U.mcSel（aipri5-mcsel）＝チップ：''＝えらんでいない、'c:名前'＝マイキャラ、'o:名前'＝公式キャラ（おねがい・ひみつ）、'e:名前'＝その他（'e:' だけ＝キャラなし）
const MC_TABS=[['mine','マイキャラ'],['onegai','おねがい'],['himitsu','ひみつ'],['etc','その他']];
const MC_SER_TAB={'おねがいアイプリ':'onegai','ひみつのアイプリ':'himitsu'};
// どの コード・コーデが どのチップ・どのタブか。公式キャラの名前のものは 公式キャラへ（21a 同じ名前のセーブデータがあるときだけ マイキャラ）。
// その他＝プリマジのキャラ・キャラなし・一覧にない名前の マイコーデ（ここに入れないと どこからも 見えなくなる）
function mcCx(){
  const accs=myCharas(),offL=offCharas(),offBy=new Map(offL.map(o=>[norm(o.name),o])),saveNames=new Set(accs.filter(ch=>ch.save).map(ch=>norm(ch.name)));
  const offOf=n=>{const o=offBy.get(norm(baseChara(n)));return o&&!saveNames.has(norm(n))?o:null};
  const isPri=n=>!saveNames.has(norm(n))&&(CHARA_BY['ワッチャプリマジ'].includes(baseChara(n))||MOB_CHARAS.includes(baseChara(n)));   // 39a 脇役も その他
  const names=new Map();myCharaNames().forEach(n=>{const k=norm(n);if(!names.has(k)&&!offOf(n)&&!isPri(n))names.set(k,n)});
  const keyOfName=w=>{const o=offOf(w);return o?'o:'+o.name:isPri(w)?'e:'+baseChara(w):w&&names.has(norm(w))?'c:'+names.get(norm(w)):'e:'+w};
  const keyOf=x=>keyOfName(String((x._fc?fcWho(x._fc):x.chara)||'').trim());
  const tabOf=k=>k.startsWith('c:')?'mine':k.startsWith('o:')?MC_SER_TAB[(offBy.get(norm(k.slice(2)))||{}).ser]||'etc':'etc';
  return {accs,offL,names,keyOf,keyOfName,tabOf}}
function mcGo(tab,sel){U.mcGrp=tab;U.mcSel=sel;ls.set('aipri5-mcgrp',tab);ls.set('aipri5-mcsel',sel)}
// 入れた・なおした コード・コーデが いまの タブ・チップで 見えないときは、見える タブへ うつる（34a：［すべて］がないので）
function mcShow(x){if(!x||U.tab!=='coords'||U.ser!=='マイキャラ')return;const cx=mcCx(),k=cx.keyOf(x),t=cx.tabOf(k);if(U.mcGrp!==t||(U.mcSel&&U.mcSel!==k))mcGo(t,'')}
function renderCharas(el){
  const cx=mcCx(),{accs,offL,names,keyOf,tabOf}=cx;accs.forEach(ch=>ch.rows.forEach(a=>charaQrUrl(a.qr)));
  const fcs=(S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc').map(a=>
    ({a,ch:accs.find(x=>x.rows.includes(a))||accs[0]||{name:a.name||fcWho(a)||'マイキャラ',thumb:a.thumb||'',rows:[a]}}));
  const all=mcOrdered([...fcs.map(x=>fcPseudo(x.a,x.ch)),...poolOf('マイコーデ')]),kOf=new Map(all.map(x=>[x,keyOf(x)]));
  const fq=qWords(U.qs.chara);
  const hit=x=>x._fc?fq.every(w=>[x._fc.coord,x._fc.chara,x._fc.name].join(' ').includes(w)):qHit(x,U.qs.chara);
  const hits=fq.length?all.filter(hit):all,count=l=>{const m=new Map();l.forEach(x=>{const k=kOf.get(x);m.set(k,(m.get(k)||0)+1)});return m};
  const cnt=count(all),hitN=fq.length?count(hits):cnt;
  // 右上のセーブデータのシート・コーデを作る の キャラえらびで使う アイコンの自動の絵
  const autoIc=new Map();all.forEach(x=>{const k=kOf.get(x),w=k.slice(2);if(k.startsWith('c:')&&!autoIc.has(w)){let u='';try{u=(x._fc&&x._fc.thumb)||coordImg(x)}catch(e){}if(u)autoIc.set(w,u)}});MC_AUTO=autoIc;
  // チップ：多い順。マイキャラは セーブデータだけ（0件）の キャラも出す（なおす・消す の入口）。公式キャラの 0件は うすく（そこから 追加できる）
  const byCnt=(a,b)=>b.n-a.n,hasEtc=[...cnt.keys()].some(k=>tabOf(k)==='etc');
  const chipsOf=t=>(t==='mine'?[...names.values()].map(n=>({k:'c:'+n,name:n})).sort((a,b)=>a.name.localeCompare(b.name,'ja'))
    :t==='etc'?[...cnt.keys()].filter(k=>tabOf(k)==='etc').map(k=>({k,name:k.slice(2)||'キャラなし'}))
    :offL.map(o=>({k:'o:'+o.name,name:o.name,ser:o.ser})).filter(o=>tabOf(o.k)===t)).map(o=>({...o,n:cnt.get(o.k)||0})).sort(t==='onegai'||t==='himitsu'?()=>0:byCnt);   // 39a おねがい・ひみつは いつも 公式の順（エマ の つぎ が フォーチュ）。0件は うすいだけ
  // えらんでいる チップ。前の版の おぼえ：'__all'＝なし、マイキャラだった 公式キャラ 'c:いのり' → 'o:いのり'
  let sel=U.mcSel||'';if(sel==='__all')sel='';
  if(sel.startsWith('c:')&&!names.has(norm(sel.slice(2))))sel=cx.keyOfName(sel.slice(2));
  const act=sel?chipsOf(tabOf(sel)).find(x=>x.k===sel||(sel.startsWith('c:')&&x.k.startsWith('c:')&&norm(x.name)===norm(sel.slice(2))))||null:null;
  let grp=act?tabOf(act.k):U.mcGrp||ls.get('aipri5-mcgrp','');if(grp==='off')grp='onegai';   // 前の版の［公式キャラ］
  const tabN=t=>[...hitN].reduce((s,[k,n])=>s+(tabOf(k)===t?n:0),0);
  const tabs=MC_TABS.filter(([t])=>t!=='etc'||hasEtc);
  if(!tabs.some(([t])=>t===grp))grp=names.size?'mine':(tabs.find(([t])=>tabN(t))||tabs[0])[0];
  sel=act?act.k:'';
  // えらんでいたキャラが なくなった（名前をかえた・消した）ら そのタブの ぜんぶへ（起動してすぐ＝まだ行を読んでいないときは おぼえを けさない）
  if((S.added||[]).length&&(sel!==(U.mcSel||'')||(act&&U.mcGrp!==grp)))mcGo(grp,sel);
  const chips=chipsOf(grp).filter(x=>!fq.length||hitN.get(x.k)||x.k===sel||fq.every(w=>x.name.includes(w)));
  const rows=hits.filter(x=>sel?kOf.get(x)===sel:tabOf(kOf.get(x))===grp);
  if(fq.length&&U.reorder)U.reorder='';const ro=U.reorder==='mc';
  const accI=grp==='mine'&&act?accs.findIndex(ch=>ch.key===norm(act.name)):-1,acc=accI<0?null:accs[accI];
  // さがしているときは タブにも 見つかった数（ほかの タブに あることが わかるように）
  const segH=`<div class="mcseg" id="mcseg" role="tablist" aria-label="マイキャラの 見かた">${tabs.map(([t,l])=>`<button role="tab" data-g="${t}" aria-selected="${t===grp}">${l}${fq.length&&tabN(t)?`<small>${tabN(t)}</small>`:''}</button>`).join('')}</div>`;
  const chipH=!ro&&chips.length?`<div class="chchips" id="mcchips" role="group" aria-label="キャラをえらぶ">${chips.map(x=>{const n=fq.length?hitN.get(x.k)||0:x.n;
    return `<button class="chchip${n?'':' zero'}" data-k="${esc(x.k)}" aria-pressed="${x.k===sel}">${esc(x.name)}${n?`<small>${n}</small>`:''}${x.k===sel?ic('x'):''}</button>`}).join('')}</div>`:'';
  // 見出しの右：マイキャラは セーブデータの QR・えんぴつ、公式キャラは［図鑑］（ならべかえの あいだは出さない）
  const btns=ro?'':`${acc&&acc.save?`<button class="mcsv" id="mcsv" aria-label="セーブデータのQR">${ic('qr')}</button>`:''}${acc?`<button class="sved" id="mced" aria-label="へんしゅう">${ic('pen')}</button>`:''}${act&&act.ser?`<button class="mcdex" id="mcdex" aria-label="図鑑で見る">${ic('book')}図鑑</button>`:''}`;
  const rbar=fq.length?'':reorderBar('mc',rows.length);
  const none=fq.length?noHit:`<p class="mcnone">${grp!=='mine'?'まだ登録がありません。右下の＋から追加できます':names.size?'右下の＋から入れられます':'マイキャラはまだいません。右下の＋から入れられます'}</p>`;
  el.innerHTML=`${segH}${chipH}${act||rows.length?`<div class="mchead">${act?`<b>${esc(act.name)}</b>`:''}${rows.length?`<small>${ro?'ドラッグでならべかえ':rows.length+'コーデ'}</small>`:''}<span class="mcact">${btns}${rbar}</span></div>`:''}
    ${rows.length?`<div class="rbox ${ro?'reorder':''}" id="mcbox">${grid(rows,'')}</div>`:none}`;
  if(!rows.length)shown=[];
  const go=(t,k)=>{mcGo(t,k);U.reorder='';renderMain();scrollTo(0,0)},tapOk=()=>Date.now()-(U._noClick||0)>=400;   // ピンチの直後の タップは とらない
  $('mcseg').onclick=e=>{const b=e.target.closest('[data-g]');if(b&&tapOk())go(b.dataset.g,'')};   // 同じタブを もう一度おすと そのタブの ぜんぶ
  if($('mcchips'))$('mcchips').onclick=e=>{const b=e.target.closest('[data-k]');if(b&&tapOk())go(grp,b.dataset.k===sel?'':b.dataset.k)};
  if($('mcsv'))$('mcsv').onclick=()=>openOneQr(acc,accI,acc.save);
  if($('mcdex'))$('mcdex').onclick=()=>goOffChara(act.ser,act.name);
  if($('mced'))$('mced').onclick=()=>openCharaEdit(acc);
  bindReorderBtns(el);
  if(ro)bindReorder($('mcbox'),'.card',n=>shown[+n.dataset.i].key,(keys,moved)=>{saveMove('mc',all.map(x=>x.key),keys,moved);renderMain()});
  // 長おし：Webフレンドコードは「なおす」、マイコーデは「ならべかえ」
  else if(!fq.length)bindLongReorder($('mcbox'),'mc',card=>{const x=shown[+card.dataset.i];if(!x||!x._fc)return false;const r=fcs.find(y=>y.a===x._fc);if(r)editFc(r.ch,r.a);return true});
  // セーブデータ・マイキャラをたすのは、右下の＋（FAB）のメニューから。なおす・消すは キャラをえらんで えんぴつ
  const openAccAdd=()=>sheet(`<h3>マイキャラ・セーブデータ追加</h3><div class="mcplist">
    <button class="mcpi" id="mapnew">${ic('plus')}<span>新しいマイキャラ・セーブデータ</span></button>
    ${accs.map((ch,i)=>ch.save?'':`<button class="mcpi" data-sva="${i}">${svIcon(ch,i)}<span>${esc(ch.name||'マイキャラ')}にセーブデータを入れる</span></button>`).join('')}</div>
    <div class="row"><button id="mapc">とじる</button></div>`,()=>{
    $('mapnew').onclick=()=>{closeSheet();openCharaEdit(null)};$('mapc').onclick=closeSheet;
    $('sheet').querySelectorAll('[data-sva]').forEach(b=>b.onclick=()=>{const ch=accs[+b.dataset.sva];closeSheet();if(ch){openCharaEdit(ch);const f=$('mf_save');if(f)f.click()}})});
  // 14a ついかは右下の＋（FAB）から。えらんでいるキャラにつける（21a 公式キャラも同じ）
  const pick=act?act.k.slice(2):'';
  MC_ADD={who:pick,off:!!pick&&grp!=='mine',top:!pick,fc:()=>editFc(acc||accs[0]||null,null,pick,!!pick),
    mix:()=>openMix({chara:pick}),img:()=>openAdd({series:'マイコーデ',chara:pick}),acc:openAccAdd};
  syncFab();   // ＋の よみあげ名（「いのりに追加」）を えらんだキャラに
}
// 14a マイキャラの＋：えらんでいるキャラに Webフレンドコード／コーデを作る／画像から追加、と マイキャラ・セーブデータ追加
// 21a 公式キャラを えらんでいるときは、マイキャラ・セーブデータは「じぶんのマイキャラ」として うすく（いのりの ものではないので）
// 24a キャラを えらんでいないときは マイキャラ・セーブデータを いちばん上に
let MC_ADD=null;
function openMcAdd(){const m=MC_ADD;if(!m)return;
  const accB=`<button class="bact${m.off?' dim':''}" data-k="acc" id="mcacc">${ic('me')}<span>マイキャラ・セーブデータ</span></button>`;
  sheet(`<h3>${m.who?esc(m.who)+'に追加':'マイキャラに追加'}</h3><div class="bacts">
    ${m.top?accB+'<h4 class="bacth">Webフレンドコード・マイコーデ</h4>':''}
    <button class="bact" data-k="fc" id="fcadd">${ic('qr')}<span>Webフレンドコード<small>画像のまま入れる・QRも読む</small></span></button>
    ${BULK&&BULK.items.length?`<button class="bact" id="fcgo">${ic('undo')}<span>まとめて入れる つづき<small>${BULK.items.length}まい のこっています</small></span></button>`
      :`<label class="bact blpick">${ic('camera')}<span>スクショを まとめて入れる<small>なんまいでも えらべる・カードと QR に 自動で わける</small></span><input type="file" accept="image/&#42;" multiple id="fcbulk"></label>`}
    <button class="bact" data-k="mix" id="mixb">${ic('cards')}<span>コーデを作る（パーツをえらぶ）</span></button>
    <button class="bact" data-k="img" id="addqr">${ic('camera')}<span>画像から追加（マイコーデ）</span></button>
    ${m.top?'':`<h4 class="bacth">${m.off?'じぶんのマイキャラ':'マイキャラ'}</h4>${accB}`}</div>
    <div class="row"><button id="mac">とじる</button></div>`,()=>{
    $('sheet').querySelectorAll('.bact[data-k]').forEach(b=>b.onclick=()=>{const k=b.dataset.k;closeSheet();m[k]()});$('mac').onclick=closeSheet;
    if($('fcgo'))$('fcgo').onclick=()=>{drawBulk();if(BULK)bulkRead(BULK)};if($('fcbulk'))$('fcbulk').onchange=e=>openBulk(e.target.files,m.who)})}
