// ==== src/js/04-data.js：データの読みこみ（スマホの中・ファイル）・カードを組みたてる（build）・キャラ・グループ ====
// 前回のファイル一覧がスマホに全部そろっていれば、それですぐ開く（電波がなくても開ける）。新しい一覧はうしろで確認する
async function cachedManReady(m){if(!m||!m.files||!m.files.length)return false;const ks=new Set(await idb.keys());
  const cores=m.sig?CORE_SRC.map(x=>m.files.find(f=>f.name==='core_'+m.sig+'_'+x+'.json')):[];if(!cores.length||!cores.every(Boolean))return false;
  return m.files.filter(f=>f.name.startsWith('meta')).concat(cores).every(f=>ks.has(f.id+':'+f.v))}
let MAN_SIG='';
async function loadData(given){
  await idb.open();
  try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist()}catch(e){}
  let m=given||null;
  if(!m){const cm=ls.get('aipri5-man',null);
    if(cm&&await cachedManReady(cm)){m=cm;
      setTimeout(()=>{gs('getManifest2').then(async x=>{if(!x||!x.files)return;ls.set('aipri5-man',x);
        if(JSON.stringify(x.files.map(f=>f.id+f.v))!==JSON.stringify(cm.files.map(f=>f.id+f.v))){await loadData(x);build();refresh()}}).catch(()=>{})},1500)}
    else{try{m=await gs('getManifest2');ls.set('aipri5-man',m)}catch(e){if(cm)m=cm;else m={files:await gs('getManifest'),sig:''}}}}
  const all=m.files||[];MAN=all;MAN_SIG=m.sig||'';
  const cores=m.sig?CORE_SRC.map(x=>all.find(f=>f.name==='core_'+m.sig+'_'+x+'.json')):[];
  const useCore=cores.length>0&&cores.every(Boolean);
  const files=all.filter(f=>{const x=srcOfFile(f.name);if(!x)return false;if(x==='meta')return true;if(x==='core')return useCore&&cores.includes(f);return !useCore});
  let n=0;
  const prog=()=>{n++;if(!ITEMS.length)$('list').innerHTML=`<div class="loading"><img src="icon-180.png" alt="" onerror="this.remove()"><span class="dots3"><i></i><i></i><i></i></span><div>よみこみ中… ${n} / ${files.length}<br><small style="font-weight:500">${useCore?'':'はじめての時は少し時間がかかります'}</small></div></div>`;syncFab()};
  if(!ITEMS.length){$('list').innerHTML=`<div class="loading"><img src="icon-180.png" alt="" onerror="this.remove()"><span class="dots3"><i></i><i></i><i></i></span><div>よみこみ中…<br><small style="font-weight:500">${useCore?'':'はじめての時は少し時間がかかります'}</small></div></div>`;syncFab()}
  const parts=await Promise.all(files.map(f=>loadPart(f,prog)));
  META.fix={};
  parts.forEach(p=>{if(!p.meta)return;
    if(p.meta.startsWith('meta_fix'))META.fix=p.d||{};
    if(p.meta.startsWith('meta_himitsu')){META.h=p.d.cards||{};META.hImg=p.d.img||{};META.extra=p.d.extra||[];(p.d.chanceCoords||[]).forEach(c=>META.chance.add(norm(c)))}
    if(p.meta.startsWith('meta_onegai')){META.o=p.d.cards||{};META.oPar=p.d.parallel||[];META.oExtra=p.d.extra||[];META.oImg=p.d.img||{}}
    if(p.meta.startsWith('meta_look'))META.look=p.d});
  ITEMS=parts.filter(p=>p.items).flatMap(p=>p.items);
  // 17b 番号のない QR は、番号の表（meta_fix.json の hNo）にあれば その番号に（公式のカードに入る）。fixNo＝表で当てた印
  const hNo=META.fix.hNo||{};
  ITEMS.forEach(it=>{ITEM_BY[it.id]=it;if(it.src!=='himitsu')return;const f=!it.no&&hNo[it.id],no=f&&(typeof f==='string'?f:f.no);if(no){it.no=no;it.fixNo=true}it.cardId=himitsuBase(it.no)});
  // かるいデータがまだない（データが新しくなった）ときは、うしろで作っておく。次に開いたときから速くなる
  if(!useCore&&m.sig)setTimeout(()=>{gs('buildCore').catch(()=>{})},4000);
  // もう使わない古いキャッシュをけす
  setTimeout(async()=>{const keep=new Set(all.map(f=>f.id+':'+f.v));(await idb.keys()).forEach(k=>{if(!keep.has(k)&&!String(k).startsWith('th:'))idb.del(k)})},8000);
  return all;
}
async function loadCards(){
  const cached=ls.get('aipri4-cards',null);
  if(cached&&cached.length)CARD_ROWS=cached;
  try{const rows=await gs('getCards');ls.set('aipri4-cards',rows);CARD_ROWS=rows;if(ITEMS.length){build();refresh()}}catch(e){}
}

// じぶんで追加したカードのシリーズ（ADD_SERIES のうち SERIES にないもの＝そのほか などは ついか）。build と uniqueMineName で使う
const serKey=s=>SERIES.some(x=>x.key===s)?s:'ついか';
// 17a：番号なしの QR・名前なしのパーツのだん（シリーズの さいごに まとめる。groupRank の 950 台）
function looseGroup(sec){let m;sec=String(sec||'');
  if((m=sec.match(/リング編\s*R(\d+)だん/)))return 'リング'+m[1]+'だん・番号なし';
  for(const k of ['スペシャル','グミ','ミルフィー'])if(sec.includes(k))return k+'・番号なし';
  return (sec||'そのほか')+'・番号なし'}
const verseLooseGroup=sec=>(sec||'そのほか')+'・名前なし';
// 名前のないコーデの絵のかわりの文字（番号なし・名前なしは だん名）
const phName=c=>c.name||(c.loose?c.group:'');
// 26a QR → 図鑑のアイテム（じぶんで入れたものは のぞく・絵のあるものを先に）。ITEMS を 読みなおしたら 作りなおす（build・ごみ箱で 共用）
let QR_ITEM=null,QR_ITEM_OF=null;
function itemByQr(q){if(!q)return null;if(QR_ITEM_OF!==ITEMS){QR_ITEM=new Map();QR_ITEM_OF=ITEMS;
    ITEMS.forEach(x=>{if(x.src==='mine')return;const k=mixQr(x);if(!k)return;const o=QR_ITEM.get(k);if(!o||(!hasArt(o)&&hasArt(x)))QR_ITEM.set(k,x)})}
  return QR_ITEM.get(q)||null}
function build(){
  MC_AUTO=null;OFF_PIC=null;   // マイキャラのアイコンの自動の絵・24a 公式キャラのアイコンの絵は作りなおす
  COORDS=[];Object.keys(COORD_BY).forEach(k=>delete COORD_BY[k]);Object.keys(COORD_OF_ITEM).forEach(k=>delete COORD_OF_ITEM[k]);FAM=null;FAM_N=-1;
  ITEMS.forEach(it=>{delete it.qa;delete it.qp;delete it.addId;delete it.look;delete it.ch;delete it.pic});
  // 追加したQRをコーデに入れる。同じQRを2回入れたときは1つだけ見せる
  const mergeAdded=(c,ad)=>{const seen=new Set([...c.cardQrs,...c.parts].map(x=>x.q||x.qa).filter(Boolean));
    ad.forEach(x=>{const k=x.qa||x.qp;if(k&&seen.has(k))return;if(k)seen.add(k);(x.isCard?c.cardQrs:c.parts).push(x)})};
  const add=c=>{const ad=addedFor[c.key]||[];delete addedFor[c.key];
    if(ad.length){c.cardQrs=c.cardQrs.slice();c.parts=c.parts.slice();mergeAdded(c,ad)}
    c.n=COORDS.length;COORDS.push(c);COORD_BY[c.key]=c;return c};
  // 17b 番号の表で公式のカードに入った QR の、前の「番号なし」のキー → カード番号（じぶんの行の link をたどる linkKey）
  LOOSE_TO={};ITEMS.forEach(it=>{if(it.fixNo&&it.cardId)LOOSE_TO['HX:'+it.id]=it.cardId});
  // 追加したQR
  const addedFor={},addedFree=[];
  const cardOnly=[],picFor=itemPics();   // 43a アイテムの絵（part＝絵・link＝mine:行の id）
  (S.added||[]).forEach(a=>{
    if(isCharaRow(a)||a.part==='絵')return;
    if(!a.qr){if(a.thumb)cardOnly.push(a);return}
    const tgt=a.link&&ITEM_BY[a.link];
    const ph=isPhotoQr(a.qr);
    if(tgt&&!tgt.q&&!tgt.qa&&!tgt.qp){if(ph)tgt.qp=a.qr.slice(4);else tgt.qa=a.qr;tgt.addId=a.id;tgt.pic=picFor[a.id];if(a.thumb)tgt.look=a.thumb;if(a.ch)tgt.ch=true;return}
    const isC=partBase(a.part)==='カード';
    const it={id:'mine:'+a.id,addId:a.id,src:'mine',sec:a.series||'そのほか',name:a.name,coord:a.coord,part:isC?'':a.part,who:isC?partWho(a.part):'',chara:a.chara,qa:ph?'':a.qr,qp:ph?a.qr.slice(4):'',isCard:isC,
      look:a.thumb||'',ch:!!a.ch,grp:a.group||'',pic:picFor[a.id]};
    ITEM_BY[it.id]=it;
    if(a.link){const lk=linkKey(a.link);(addedFor[lk]=addedFor[lk]||[]).push(it)}else addedFree.push(it);
  });
  const leftover=()=>{Object.values(addedFor).forEach(l=>addedFree.push(...l));Object.keys(addedFor).forEach(k=>delete addedFor[k])};
  // ひみつのアイプリのカードのうらQR（ファン資料）
  // 17a：番号（no）のない QR は key '' の1つにまとめない（まとめると名前も空で一覧から消えていた＝416件）。あとで1まいずつ HX: のコーデに
  const himByCard={},himLoose=[];ITEMS.filter(x=>x.src==='himitsu').forEach(x=>{if(!x.cardId){himLoose.push(x);return}(himByCard[x.cardId]=himByCard[x.cardId]||[]).push(x)});
  // アイプリバースのパーツ（コーデ名＋キャラでさがす）
  const verseBy={};ITEMS.filter(x=>x.src==='verse').forEach(x=>{const k=norm(x.coord);(verseBy[k]=verseBy[k]||[]).push(x)});
  const usedVerse=new Set();
  const versePartsFor=(name,chara)=>{if(!norm(name))return [];const l=verseBy[norm(name)]||[];if(!l.length)return [];
    const bc=baseChara(chara);let m=l.filter(x=>!x.chara||!bc||baseChara(x.chara)===bc);if(!m.length)m=l;
    // 同じパーツが何弾かに出ている時は、最初のものだけ
    const seen={};return m.filter(x=>{const k=x.part||x.id;if(seen[k])return false;seen[k]=1;return true})};
  // 公式のカード
  const officialIds=new Set();
  CARD_ROWS.forEach(r=>{
    const [id,series,group,rare,chara,name,img]=r;if(series==='プリマジ')return;
    officialIds.add(id);
    const mh=series==='ひみつのアイプリ'?META.h[id]:null,mo=series==='おねがいアイプリ'?META.o[id]:null;
    const cq=(himByCard[id]||[]).slice().sort((a,b)=>a.no<b.no?-1:1);
    const parts=series==='ひみつのアイプリ'?versePartsFor(name,chara):[];
    parts.forEach(p=>usedVerse.add(p.id));
    add({key:id,series,group,name,chara,img,rare,attr:mh?mh.a:(mo?mo.o:''),chance:mh?!!mh.c:false,brand:mh?mh.b:'',
      ownIds:[id],cardQrs:cq,parts,cardArt:cq[0]&&!img&&hasArt(cq[0])?cq[0]:null});
  });
  // 公式の一覧にないひみつのカード（サイン入りなど）
  // 17b 番号の表でつないだ ファン資料（META.extra）のカードは、キャラ・属性・メモを extra から
  Object.entries(himByCard).forEach(([cid,l])=>{if(officialIds.has(cid))return;const x=l[0];const m=META.h[cid]||{},ex=META.extra.find(e=>e.id===cid)||{};
    const parts=versePartsFor(x.coord||x.name,x.chara||ex.chara);parts.forEach(p=>usedVerse.add(p.id));
    add({key:cid,series:'ひみつのアイプリ',group:x.sec,name:x.name||ex.name,chara:x.chara||ex.chara||'',note:ex.note||'',img:'',cardArt:hasArt(x)?x:null,rare:'',attr:m.a||ex.a||'',chance:!!(m.c||ex.c),brand:m.b||x.brand||'',
      ownIds:[cid],cardQrs:l.slice().sort((a,b)=>a.no<b.no?-1:1),parts})});
  // 公式の一覧にないプロモ・限定カード（ファンwikiより）
  const offByName={};COORDS.filter(c=>c.series==='ひみつのアイプリ').forEach(c=>{const k=norm(c.name)+'|'+baseChara(c.chara);(offByName[k]=offByName[k]||[]).push(c)});
  const exSeen={};
  META.extra.forEach(x=>{
    if(x.id&&COORD_BY[x.id])return;
    const k=norm(x.name)+'|'+baseChara(x.chara);
    if(!x.id){const hit=(offByName[k]||[]).filter(c=>/^(P-|TOY-|SP)/.test(c.key)&&!c.note);
      if(hit.length){hit[0].note=x.note;return}}
    const key=x.id||('WP:'+k+'|'+(exSeen[k]=(exSeen[k]||0)+1));
    const parts=versePartsFor(x.name,x.chara);
    add({key,series:'ひみつのアイプリ',group:x.group||'プロモ・限定',name:x.name,chara:x.chara,img:'',rare:'',attr:x.a,chance:!!x.c,brand:'',note:x.note,
      ownIds:[key],cardQrs:[],parts});
  });
  // 各だんのシークレット（サイン入り・ID の最後が P）：公式の一覧にはないので、もとのカードから作る
  Object.keys(META.h).filter(id=>/P$/.test(id)&&!COORD_BY[id]).forEach(id=>{
    const base=COORD_BY[id.replace(/P$/,'')];if(!base)return;const m=META.h[id];
    add({key:id,series:'ひみつのアイプリ',group:base.group,name:base.name+'（サイン）',chara:base.chara,img:'',rare:base.rare,attr:m.a||base.attr,chance:!!m.c,brand:m.b||base.brand,
      note:'シークレット（サイン入り）',ownIds:[id],cardQrs:(himByCard[id]||[]),parts:base.parts.slice()});
  });
  // 17a：番号がまだ分からないカードうら QR（リング編・スペシャル・グミ・ミルフィー）は、1まい＝1コーデ。だんは公式のだんのすぐうしろの「○○・番号なし」
  //   （公式の同じカードが QR なしで並んでいるので まぜない。番号の表（meta_fix）でつないだら、公式のカードに入る）
  himLoose.forEach(x=>{const key='HX:'+x.id;
    add({key,series:'ひみつのアイプリ',group:looseGroup(x.sec),name:x.name||x.coord||'',chara:x.chara,img:'',cardArt:hasArt(x)?x:null,rare:'',attr:'',chance:false,brand:x.brand||'',
      ownIds:[key],cardQrs:[x],parts:[],loose:true})});
  // おねがいアイプリのパラレル（ID の最後が P）とグミのシークレット：公式の一覧にないので、中古カード店の一覧と画像で足す
  META.oPar.filter(id=>!COORD_BY[id]).forEach(id=>{const base=COORD_BY[id.replace(/P$/,'')];if(!base)return;
    add({key:id,series:'おねがいアイプリ',group:base.group,name:base.name+'（パラレル）',chara:base.chara,img:META.oImg[id]||base.img,rare:base.rare,attr:base.attr,chance:false,brand:'',
      note:'パラレル',ownIds:[id],cardQrs:[],parts:[]})});
  META.oExtra.filter(x=>!COORD_BY[x.id]).forEach(x=>add({key:x.id,series:'おねがいアイプリ',group:x.group||'シークレット',name:x.name,chara:x.chara,img:META.oImg[x.id]||x.img||'',rare:x.rare||'★★★★',attr:'',chance:false,brand:'',
    note:x.note||'',ownIds:[x.id],cardQrs:[],parts:[]}));
  // 「もってる」にしたときにできた行（パラレル・グミのシークレット）は、キャラやレアが入っていないので、もとのカードと店の一覧からおぎなう
  COORDS.forEach(c=>{if(c.series!=='おねがいアイプリ'||c.chara)return;
    const x=META.oExtra.find(e=>e.id===c.key),base=/P$/.test(c.key)?COORD_BY[c.key.replace(/P$/,'')]:null;
    if(x){c.chara=x.chara||'';c.rare=c.rare||x.rare||'★★★★';if(!c.note)c.note=x.note||'';return}
    if(base&&base!==c){c.chara=base.chara;c.rare=c.rare||base.rare;c.attr=c.attr||base.attr;c.group=base.group;if(!c.note)c.note='パラレル'}});
  // ワッチャプリマジ：同じコーデのアイテムをまとめる
  // 公式のアイテム一覧があれば、それでコーデにまとめる（名前がパーツごとにちがうコーデも1つに）
  const PMOF={};((META.look&&META.look.pc)||[]).forEach(o=>(o.ids||[]).forEach(id=>{const k=String(id).toUpperCase();if(!PMOF[k])PMOF[k]=o}));
  const pmOf=x=>PMOF[String(x.id).split('#')[0].toUpperCase().replace(/^PM:/,'')];
  const pm={};ITEMS.filter(x=>x.src==='primagi').forEach(x=>{const o=pmOf(x);const k=o?'OF|'+o.c+'|'+o.d:x.sec+'|'+norm(x.coord);(pm[k]=pm[k]||[]).push(x)});
  Object.entries(pm).forEach(([k,l])=>{l.sort((a,b)=>PART_ORDER(a.part)-PART_ORDER(b.part));const x=l[0];const o=pmOf(x);
    add({key:'PMC:'+k,series:'ワッチャプリマジ',group:x.sec,name:o&&o.n?o.n:x.coord,ofLook:o?o.i:'',chara:x.chara,img:'',itemArt:l.find(hasArt)||null,rare:x.rare,attr:'',chance:false,brand:x.brand,
      ownIds:l.map(y=>y.id),cardQrs:[],parts:l,colors:[...new Set(l.map(y=>y.color))].join(' '),tastes:[...new Set(l.map(y=>y.taste))].join(' ')})});
  // アイプリバースだけのコーデ（カードとつながらなかったもの）
  // 17a：名前（コーデ名）のないパーツは まとめる手がかりがないので、1こ＝1コーデ（VX:）。だんは「○○・名前なし」
  const vc={};ITEMS.filter(x=>x.src==='verse'&&!usedVerse.has(x.id)).forEach(x=>{if(!norm(x.coord)){vc['VX:'+x.id]=[x];return}const k=x.sec+'|'+norm(x.coord)+'|'+baseChara(x.chara);(vc['VC:'+k]=vc['VC:'+k]||[]).push(x)});
  Object.entries(vc).forEach(([key,l])=>{l.sort((a,b)=>PART_ORDER(a.part)-PART_ORDER(b.part));const x=l[0],lz=key.startsWith('VX:');
    add({key,series:'アイプリバース',group:lz?verseLooseGroup(x.sec):x.sec,name:lz?'':x.coord||x.name,chara:x.chara,img:'',itemArt:l.find(hasArt)||null,rare:'',attr:'',
      chance:!lz&&META.chance.has(norm(x.coord)),brand:x.brand,ownIds:[],cardQrs:[],parts:l,loose:lz})});
  // つなげた先がアイテム（もうQRがあるもの）のときは、そのアイテムが入っているコーデに入れる
  if(Object.keys(addedFor).length){const ofItem={};COORDS.forEach(c=>[...c.cardQrs,...c.parts].forEach(it=>{if(!ofItem[it.id])ofItem[it.id]=c}));
    Object.keys(addedFor).forEach(k=>{const c=ofItem[k];if(!c)return;mergeAdded(c,addedFor[k]);delete addedFor[k]})}
  leftover();
  // じぶんで追加したカード・QR（つなげる先がないもの）は、そのシリーズの「じぶんで追加」に
  const mc={};
  cardOnly.forEach(a=>{if(a.link&&COORD_BY[linkKey(a.link)]){const c=COORD_BY[linkKey(a.link)];if(!c.img&&!c.cardImg)c.cardImg=a.thumb;return}
    const k=serKey(a.series)+'|'+norm(a.coord||a.name||a.id);(mc[k]=mc[k]||{l:[],cards:[]}).cards.push(a)});
  addedFree.forEach(x=>{const k=serKey(x.sec)+'|'+norm(x.coord||x.name||x.id);(mc[k]=mc[k]||{l:[],cards:[]}).l.push(x)});
  Object.entries(mc).forEach(([k,g])=>{const a=g.cards[0],x=g.l[0]||{};const ser=k.split('|')[0];
    // 26a 「コーデを作る」の マイコーデ（写真なし）は QR を 全身の順に（アウター・アクセ・ワンピ・トップス・ボトムス・シューズ）。写真から入れたものは 写真の順のまま
    //  絵は 図鑑の アイテム（QR が同じ）の絵：ワンピ → トップス → … の 1つめ（コーデ画面・一覧で からっぽに ならないように）
    let ia=null;if(ser==='マイコーデ'&&!g.l.some(y=>y.look)){const o=y=>{const i=BODY_ORDER.indexOf(pRoot(partBase(y.part||'')));return i<0?99:i};g.l.sort((p,q)=>o(p)-o(q));
      for(const p of ['ワンピ','トップス','アウター','ボトムス','シューズ','アクセ','アクセ2']){const y=g.l.find(z=>pRoot(partBase(z.part||''))===p),q=y&&mixQr(y);if(!q)continue;const it=itemByQr(q);ia=it&&hasArt(it)?it:null;if(ia)break}}
    const key='MC:'+(a?a.id:k);
    const grpName=(a&&a.group)||(g.l.find(y=>y.grp)||{}).grp||'じぶんで追加';
    add({key,series:ser,group:grpName,name:(a&&(a.coord||a.name))||x.coord||x.name||'名前なし',chara:(a&&a.chara)||x.chara,img:'',cardImg:a?a.thumb:'',itemImg:'',itemArt:ia,rare:'',attr:'',chance:false,brand:'',
      ownIds:a?[key]:[],cardQrs:g.l.filter(y=>y.isCard),parts:g.l.filter(y=>!y.isCard),addCard:a?a.id:''})});
  COORDS.forEach(c=>{[...c.cardQrs,...c.parts].forEach(it=>{if(!COORD_OF_ITEM[it.id])COORD_OF_ITEM[it.id]=c.key})});
  // じぶんで追加した絵・チャンスマーク
  COORDS.forEach(c=>{qrs(c).forEach(it=>{if(it.look&&!c.mylook)c.mylook=it.look;if(it.ch)c.chance=true})});
  (S.added||[]).forEach(a=>{if(!a.ch||!a.link)return;const c=COORD_BY[a.link]||COORD_BY[COORD_OF_ITEM[a.link]];if(c)c.chance=true});
  // 公式サイトに絵がないカード（シークレット・パラレル・グミなど）は、中古カード店の画像で
  COORDS.forEach(c=>{if(c.img||c.cardImg)return;const u=META.hImg[c.key]||META.oImg[c.key];if(u)c.img=u});
  // コーデ画面で「画像変更」でえらんだ絵（いちばん優先）
  (S.added||[]).forEach(a=>{if(a.part!=='絵'||!a.thumb||!a.link)return;const c=COORD_BY[linkKey(a.link)];if(c)c.myPic=a.thumb});
  applyLooks();
  officialGroups();
  inferCharas();
  learnCharas();
}
// 17b 番号の表で公式のカードにつないだ QR：前の「番号なし」のコーデ（HX:アイテムID）につけた記録を、公式のカードへうつす
//   （もってる・お気に入り・タグ・名前など。公式のほうにもう書いてあるものは公式のほうをのこす。タグ・曲はあわせる）。画像変更は LOOSE_TO でたどる
//   pull()（サーバーから記録を読んだあと）だけで呼ぶ（古いキャッシュでうわ書きしない）。公式のほうの保存がおわってから HX: のほうを消す
let LOOSE_TO={};
const linkKey=k=>LOOSE_TO[k]||k;
function moveLoose(){let mv=false;
  Object.entries(LOOSE_TO).forEach(([o,k])=>{if(!COORD_BY[k])return;
    const a=S.items[o];if(a){const b=st(k),m={...a,...b};['tags','songs','rel'].forEach(f=>{if(a[f]||b[f])m[f]=[...new Set([...(b[f]||[]),...(a[f]||[])])]});
      S.items[k]=m;write('i'+k,...(DB.v===2?['saveCardV2',k,m]:['saveItem',k,legacyEncode(m)])).then(()=>setState(o,Object.fromEntries(Object.keys(a).map(f=>[f,undefined])))).catch(()=>{});mv=true}
    if(S.counts[o]){const n=Math.max(cnt(k),S.counts[o]),i=ownInfo(COORD_BY[k])[k]||{};S.counts[k]=n;delete S.counts[o];
      pendingCounts[k]={n,series:i.series||'',name:i.name||'',group:i.group||''};pendingCounts[o]={n:0,series:'',name:'',group:''};mv=true}});
  if(Object.keys(pendingCounts).length){clearTimeout(countTimer);countTimer=setTimeout(flushCounts,700)}
  if(mv)refresh()}

// ㉛ キャラのないコーデに、キャラをつなぐ：①（サイン）（パラレル）は元のコーデと同じ ②名前にキャラの名前が1人だけ入っていればそのキャラ ③色ちがいのなかまが全部同じキャラならそのキャラ
function inferCharas(){
  const empty=c=>!c.chara;
  const byName=new Map();COORDS.forEach(c=>{if(c.chara)byName.set(c.series+'|'+famName(c),c.chara)});
  COORDS.forEach(c=>{if(!empty(c)||MINE_SERS.includes(c.series))return;
    const base=String(c.name||'').replace(/（(サイン|パラレル)）$/,'').trim();
    const a=byName.get(c.series+'|'+base);if(a&&base!==c.name){c.chara=a;return}
    const list=(CHARA_BY[c.series]||[]).filter(x=>String(c.name).includes(x));if(list.length===1){c.chara=list[0];return}});
  COORDS.forEach(c=>{if(!empty(c)||MINE_SERS.includes(c.series))return;const b=famBase(c);if(!b)return;
    const ch=[...new Set(COORDS.filter(x=>x!==c&&x.series===c.series&&x.chara&&famBase(x)===b).map(x=>baseChara(x.chara)))];if(ch.length===1)c.chara=ch[0]});
}
// 公式サイトと同じ名前・同じ順番にそろえる（グミ・ミルフィーは vol ごと、プリマジは章ごと）
const PM_CH={P01:'第1章',P02:'第2章',P03:'第3章',P04:'第4章',P05:'第5章',P06:'第6章',
  '2P01':'スタジオ第1章','2P02':'スタジオ第2章','2P03':'スタジオ第3章','2P04':'スタジオ第4章','2P05':'スタジオ第5章','2P06':'スタジオ第6章','2P07':'スタジオ第7章','2P08':'スタジオ第8章',
  '3P01':'スタジオ第9章','3P02':'スタジオ第10章'};
const TOY_VOL=[[14,21,'ミルフィー vol.1'],[31,38,'ミルフィー vol.2'],[42,49,'ミルフィー vol.3'],[68,75,'ミルフィーR vol.1'],[82,89,'ミルフィーR vol.2'],[92,99,'ミルフィーR vol.3']];
const OTOY_VOL=[[6,13,'ミルフィー vol.1'],[20,27,'ミルフィー vol.2']];
function officialGroup(c){
  const id=String(c.ownIds&&c.ownIds[0]||(c.cardQrs[0]&&c.cardQrs[0].id)||c.key||'').toUpperCase();let m;
  if(c.series==='ワッチャプリマジ'){
    if(c.key.startsWith('PMC:OF|')&&/^第\d+章$|^スタジオ/.test(c.group)){const ch=c.key.split('|')[1];if(PM_CH[ch])return PM_CH[ch]}
    if((m=c.group.match(/^スタジオ(\d+)・(\d+)$/)))return 'スタジオ第'+m[1]+'・'+m[2]+'章';
    return null}
  if(/グミ/.test(c.group)){if((m=id.match(/^O?G(\d+)-/)))return 'グミ vol.'+m[1];return null}
  if(/ミルフィー/.test(c.group)&&c.series!=='アイプリバース'){
    const tbl=/^OTOY-/.test(id)?OTOY_VOL:/^TOY-/.test(id)?TOY_VOL:null;
    if(tbl&&(m=id.match(/-(\d+)/))){const n=+m[1];const hit=tbl.find(([a,b])=>n>=a&&n<=b);if(hit)return hit[2]}}
  return null;
}
function groupRank(g){let m;g=String(g||'');
  if((m=g.match(/^(.*)・(番号|名前)なし$/)))return 950+groupRank(m[1])/1000;   // 17a 番号なし・名前なしは さいごに（中は もとのだんの順）
  if((m=g.match(/^(\d+)だん$/)))return 100+ +m[1];
  if((m=g.match(/^第(\d+)章$/)))return 100+ +m[1];
  if((m=g.match(/^リング(\d+)だん$/)))return 200+ +m[1];
  if((m=g.match(/^スタジオ第(\d+)(?:・(\d+))?章$/)))return 200+(m[2]?+m[2]+0.5:+m[1]);
  if((m=g.match(/^おねがい(?:アイプリ)?\s*(\d+)だん$/)))return 300+ +m[1];
  if((m=g.match(/^グミ vol\.(\d+)/)))return 400+ +m[1];
  if(/グミ/.test(g))return 450;
  if((m=g.match(/^ミルフィーR vol\.(\d+)/)))return 520+ +m[1];
  if((m=g.match(/^ミルフィー vol\.(\d+)/)))return 500+ +m[1];
  if(/ミルフィー/.test(g))return 550;
  if(/メモリアル/.test(g))return 600;
  if(/カードパック/.test(g))return 610;
  if(/スペシャル/.test(g))return 650;
  if(/プロモ/.test(g))return 700;
  if(/Tシャツ/.test(g))return 710;
  if(/シークレット/.test(g))return 750;
  if(/ミラクル|イベント/.test(g))return 760;
  return 900;
}
function officialGroups(){
  COORDS=COORDS.filter(c=>c.key||c.name);
  COORDS.forEach((c,i)=>{c._i=i;const g=officialGroup(c);if(g)c.group=g});
  const serAt={};COORDS.forEach(c=>{if(!(c.series in serAt))serAt[c.series]=c._i});
  COORDS.sort((a,b)=>(serAt[a.series]-serAt[b.series])||(groupRank(a.group)-groupRank(b.group))||(a._i-b._i));
}
// 公式の着画：アイプリバースはアイテム番号、プリマジはコーデ名でつなぐ
function applyLooks(){
  const L=META.look;if(!L)return;
  const first={},any={},byName={},pm={};
  (L.v||[]).forEach(x=>{(x.ids||[]).forEach((id,i)=>{if(i===0&&!first[id])first[id]=x.i;if(!any[id])any[id]=x.i});const k=norm(x.n);if(k&&!byName[k])byName[k]=x.i});
  (L.p||[]).forEach(x=>{const k=norm(x.n);if(k&&!pm[k])pm[k]=x.i});
  COORDS.forEach(c=>{c.look='';
    if(c.series==='ワッチャプリマジ'){c.look=c.ofLook||pm[norm(c.name)]||'';return}
    const ids=c.parts.map(p=>p.id);
    for(const id of ids)if(first[id]){c.look=first[id];break}
    if(!c.look)for(const id of ids)if(any[id]){c.look=any[id];break}
    if(!c.look&&c.key.indexOf(':')<0)c.look=byName[norm(c.name)]||'';
    if(!c.look&&c.series==='アイプリバース')c.look=byName[norm(c.name)]||'';
  });
}
const lookOf=c=>c.mylook||c.look||'';
// 絵の決め方：カードの絵 → 着画 → アイテムの絵。アイテムの絵（data の t）は出すときに読みこむ
const cardPic=c=>picUrl(c.myPic)||c.img||picUrl(c.cardImg)||(c.cardArt?art(c.cardArt):'');
const coordImg=c=>cardPic(c)||lookPic(c)||(c.itemArt?art(c.itemArt):'')||'';
const lookPic=c=>picUrl(lookOf(c));
const isLookImg=c=>!cardPic(c)&&!!lookOf(c);
const isItemImg=c=>!cardPic(c)&&!lookOf(c);
// まだ読みこんでいない絵のアイテム（あとで img に入れる）
const pendingArt=c=>{if(coordImg(c))return null;const it=c.cardArt||c.itemArt;return it&&it.ht?it:null};
// 12c：外の絵が読めないときは、つぎの候補（店の絵・着画・アイテムの絵）→ さいごは名前、の順に切りかえる（imgNext）
// 24a nofa＝さいごに アイテムの絵を読みにいかない（公式キャラのアイコン：読めなければ うしろの1文字）
function picAlts(c,u,nofa){const it=c.cardArt||c.itemArt;
  const l=[picUrl(c.myPic),c.img,picUrl(c.cardImg),META.hImg[c.key],META.oImg[c.key],c.cardArt&&THUMB[c.cardArt.id],lookPic(c),c.itemArt&&THUMB[c.itemArt.id]].filter(x=>x&&x!==u&&!/\s/.test(x));
  const fa=!nofa&&it&&it.ht&&it.ht!==1&&!THUMB[it.id]?` data-fa="${esc(it.id)}" data-fh="${esc(it.ht)}"`:'';
  return ` data-alt="${esc([...new Set(l)].join(' '))}"${fa} data-nm="${esc(phName(c))}" onerror="imgNext(this)"`}
function imgNext(im){const l=(im.dataset.alt||'').split(' ').filter(Boolean),n=l.shift();im.dataset.alt=l.join(' ');
  if(n){im.src=n;return}
  im.onerror=null;im.removeAttribute('onerror');im.removeAttribute('src');im.style.display='none';
  if(im.dataset.fa){im.dataset.ai=im.dataset.fa;needThumbs(im.dataset.fh);return}
  const p=im.parentNode;if(p&&!p.querySelector(':scope>.ph'))p.insertAdjacentHTML('beforeend',`<span class="ph" style="font-size:11px;padding:8px;text-align:center;line-height:1.4">${esc(im.dataset.nm||'')}</span>`)}
function picTag(c,alt,nofa){const u=coordImg(c);if(u)return `<img src="${esc(u)}" alt="${esc(alt||'')}" loading="lazy" decoding="async" referrerpolicy="no-referrer"${picAlts(c,u,nofa)}>`;
  const p=pendingArt(c);return p?`<img data-ai="${esc(p.id)}" alt="${esc(alt||'')}" style="display:none" decoding="async">`:''}
const qrs=c=>[...c.cardQrs,...c.parts];
const qrCount=c=>qrs(c).filter(hasQr).length;
const ownN=c=>c.ownIds.length===1?cnt(c.ownIds[0]):c.ownIds.filter(id=>cnt(id)).length;
const owned=c=>c.ownIds.length?c.ownIds.some(id=>cnt(id)):false;
function ownInfo(c){const o={};c.ownIds.forEach(id=>{const it=ITEM_BY[id];o[id]={series:c.series==='ワッチャプリマジ'?'プリマジ':c.series,name:it?it.name:c.name,group:c.group}});return o}
function setOwned(c,on){if(!c.ownIds.length)return;const m={};c.ownIds.forEach(id=>m[id]=on?Math.max(1,cnt(id)):0);setCounts(m,ownInfo(c))}
function cstate(c){
  const own=st(c.key),mem=qrs(c).map(x=>st(x.id)),all=[own,...mem];
  return {name:own.name,fav:all.some(m=>m.fav),done:all.some(m=>m.done),tags:[...new Set(all.flatMap(m=>m.tags||[]))],
    ev:own.ev||(mem.find(m=>m.ev)||{}).ev||'',songs:[...new Set(all.flatMap(m=>m.songs||[]))],ng:Object.assign({},...mem.map(m=>m.ng||{}),own.ng||{}),
    ch:all.some(m=>m.ch),chara:own.chara||''};
}
function setC(c,patch){
  setState(c.key,{...st(c.key),...patch});
  ['fav','done'].forEach(k=>{if(patch[k]===false)qrs(c).forEach(x=>{if(st(x.id)[k])setState(x.id,{[k]:false})})});
  // QR（アイテム）のほうについていた記録は、カードのほうにまとめる
  ['tags','songs','ev','ng','ch'].forEach(k=>{if(k in patch)qrs(c).forEach(x=>{const v=st(x.id)[k];if(x.id!==c.key&&v!==undefined)setState(x.id,{[k]:undefined})})});
  refresh();
}
const nameOf=c=>st(c.key).name||c.name||'';

