// ==== src/js/12-view-detail.js：画面ぜんたいを作りなおす（refresh）・コーデ画面（QR・カードのうら・同じアイテム・openRelKey） ====
function refresh(){
  applyCharaFix();
  syncNav();renderSvTop();renderTrTop();
  if(!COORDS.length&&!ITEMS.length&&!(U.tab==='coords'&&U.ser==='マイキャラ'))return;
  renderHeader();renderMain();syncPick();
  if($('view').classList.contains('open'))renderView();
}

function openView(i){cur=i;U.vkey=shown[i]?shown[i].key:'';renderView();$('view').classList.add('open');$('view').scrollTop=0;document.body.style.overflow='hidden'}
// rev＝［もどる］でとじた。＋で入れて自動で開いたコーデなら、一覧のそのカードの場所へ（revealCoord）
function closeView(rev){const rk=rev===true&&U.revealKey&&U.revealKey===U.vkey?U.revealKey:'';U.revealKey='';U.vkey='';$('view').classList.remove('open');document.body.style.overflow='';refresh();if(rk)revealCoord(rk)}
// ㉚ J：入れたカードを一覧で見せる。シリーズがちがえばシリーズを、だんはそのカードのだんへ。さがす・しぼりこみは見えないときだけ外す。
// お気に入りのタブでは移らず、［見る］つきのお知らせ。スクロールして一瞬光らせる
function revealCoord(k){const c=COORD_BY[k];if(!c)return;const where=serLabel(c.series)+(c.group?'・'+c.group:'');
  if(U.tab==='fav'){toast(where+' に入れました',6000,{fn:()=>{U.tab='coords';if(U.ser==='マイキャラ'){U.ser='すべて';ls.set('aipri4-ser',U.ser)}scrollTo(0,0);refresh();revealCoord(k)},label:'見る',icon:'next'});return}
  if(U.tab==='coords'&&U.ser!=='マイキャラ'){let moved=false;
    if(U.ser==='ついか'){if(U.mineKind&&!filtered().some(x=>x.key===k)){U.mineKind='';moved=true}}
    else if(U.ser!=='すべて'&&!poolOf(U.ser).some(x=>x.key===k)){rememberSer();U.ser=topSer(c.series)?c.series:'すべて';ls.set('aipri4-ser',U.ser);serChanged();U.grp='__all';moved=true}
    if(U.ser!=='すべて'&&U.ser!=='ついか'&&U.grp!=='__all'&&U.grp!==c.group){U.grp=c.group;moved=true}
    if(!filtered().some(x=>x.key===k)){U.q='';U.grp='__all';clearF(U.f);U.chanceFrom='';moved=true}
    if(moved){scrollTo(0,0);refresh()}
    if(U.ser!=='ついか')toast(where+' に入れました',2400)}
  const i=shown.findIndex(x=>x.key===k);if(i<0)return;
  if(i>=GV.n&&GV.list===shown){GV.n=i+chunkN();renderMain()}
  const t=document.querySelector('#list .card[data-i="'+i+'"]');if(!t)return;
  t.scrollIntoView({block:'center'});t.classList.add('flash');setTimeout(()=>t.classList.remove('flash'),1700)}
function qbox(it,i,isCard){
  const lbl=isCard?cardLabel(it):(it.part?partLabel(it.part):(it.name||'QR'));
  const ai=hasArt(it)?art(it):'',aiTag=st=>{if(!hasArt(it))return '';const css=(ai?'':'display:none;')+st;return `<img ${ai?`src="${ai}" `:''}data-ai="${esc(it.id)}" alt=""${css?` style="${css}"`:''}>`};
  if(!hasQr(it))return `<button class="qbox miss" data-add="${esc(it.id)}"><div class="in">${aiTag('width:46%')}${esc(lbl)}<br>QRはまだありません<br><span style="color:var(--accent)">＋ QR追加</span></div></button>`;
  const ng=typeof cur==='number'&&shown[cur]?ngOf(shown[cur],it):'';
  // 18a じぶんで入れた QR は、右上の ✎ で「QR変更・撮り直し」「パーツ名・ラベル編集」「このQRを削除」（QR をおすと いつもどおり大きく）
  // 29a QR が ある タイルには いつも ✎（公式の QR は「使えない（商標）」「読めなかった」の 印。ない タイルは「＋ QR追加」）
  const pen=`<span class="pen qpen" role="button" tabindex="0" data-qe="${i}" aria-label="${it.addId?'このQRを編集':'このQRの印（使えない・読めなかった）'}">${ic('pen')}</span>`;
  return `<button class="qbox ${isCard?'cardq':''} ${ng?'ng ng-'+(ng==='商標'?'tm':'rd'):''}" data-z="${i}">${pen}<div class="in"><img class="q${it.qp?' ph':''}" src="${qrSrc(it)}" alt="${esc(lbl)}のQR">${ng==='商標'?'<span class="ngmark">使用不可</span>':ng?'<span class="ngmark rd">読めなかった</span>':''}
    <div class="lb">${!isCard?aiTag(''):''}<span>${esc(lbl)}</span></div></div></button>`;
}
// ---------- カードのうら：公式サイトのうらの画像に、本物のQR（フレカ）を重ねる ----------
// 公式のうらの画像は、おもて「〇〇_O.webp」の「_O」を「_U」にしたもの。QR のところはダミー（読めない）なので、
// 使う人が読ませた本物のQRを、ダミーの位置にぴったり重ねる。位置は画像に対する割合（おねがいアイプリは全カード同じ）
// ダミーをきれいにかくすため、まわりの白を3.5画素ずつ広げる（QR そのものはダミーと同じ大きさ）。公式の画像で、どの大きさでもはみ出さないことを確認ずみ
const BACK_QR={onegai:{x:596.5/814,y:887.5/1186,w:165/814,h:165/1186,p:3.5/814}};
function backOf(c){
  if(!c||c.series!=='おねがいアイプリ')return null;
  const m=String(c.img||'').match(/^(https:\/\/aipri\.jp\/card\/img\/.+)_O\.(webp|png|jpg)$/);
  return m?{url:m[1]+'_U.'+m[2],box:BACK_QR.onegai}:null;
}
// うらに重ねるQR：じぶんで入れたフレカを優先（あとから入れたものほど優先）
const backQrOf=c=>{const l=(c.cardQrs||[]).filter(hasQr);return l.filter(x=>x.addId).pop()||l[0]||null};
// QRをすきまなしで作る（カードの白いわくが、まわりの余白になる）
function qrTight(it){if(it.q)return 'data:image/png;base64,'+it.q;if(it.qp)return it.qp;const k='t:'+it.qa;if(QR_CACHE[k]!==undefined)return QR_CACHE[k];try{QR_CACHE[k]=makeQr(it.qa,6,0)}catch(e){QR_CACHE[k]=''}return QR_CACHE[k]}
function backCard(c,it,big){
  const b=backOf(c);if(!b)return '';const q=it?qrTight(it):'';const B=b.box;
  return `<div class="cback ${big?'big':''}"><img class="cbimg" src="${esc(b.url)}" alt="${esc(c.name)}のカードのうら" referrerpolicy="no-referrer" onerror="this.closest('.cbsec,.cback').classList.add('nobk')">
    <div class="cbq ${q?'':'none'}" style="left:${(B.x*100).toFixed(3)}%;top:${(B.y*100).toFixed(3)}%;width:${(B.w*100).toFixed(3)}%;height:${(B.h*100).toFixed(3)}%;padding:${q?(B.p*100).toFixed(3)+'%':'0'}">${q?`<img src="${q}" alt="フレンドカードのQR">`:`<span>${ic('plus')}<small>QR<br>追加</small></span>`}</div></div>`;
}
// ⑦ 関連＝正規化カード名が完全一致（キャラ違い・別弾・パラレル等）＋色ちがい等でベース名が一致（自分自身は key で除外）
const FAM_COL=/(ピンク|ブルー|イエロー|グリーン|パープル|オレンジ|レッド|ホワイト|ブラック|ネイビー|ゴールド|シルバー|ミント|ラベンダー|アクア|スカイ|ベージュ|ブラウン|グレー|レインボー|ローズ|ライム|ターコイズ|クリーム|チェリー|サックス|ルビー|サファイア|エメラルド|アメジスト|ワイン|ボルドー|コーラル|ピーチ|スノー|ノワール|ブラン|ルージュ|シアン|マゼンタ|モノクロ)$/;
const famName=c=>String(c&&c.name||'').replace(/\s*[（(](パラレル|サイン)[）)]$/,'').trim();
const relName=c=>c&&c._fc&&!String(c._fc.coord||'').trim()?'':norm(famName(c));   // コーデ名のない Webフレンドコード（「なまえなし」）どうしは 同じコーデに しない

let FAM=null,FAM_N=-1;
function famIndex(){if(FAM&&FAM_N===COORDS.length)return FAM;const byBase=new Map();
  COORDS.forEach(c=>{if(!c||MINE_SERS.includes(c.series))return;const n=relName(c),b=n.replace(FAM_COL,'');
    if(b!==n&&b.length>=3){let s=byBase.get(b);if(!s){s=new Set();byBase.set(b,s)}s.add(n)}});
  FAM=[...byBase].filter(([b,s])=>s.size>=2).map(([b])=>b).sort((x,y)=>y.length-x.length);FAM_N=COORDS.length;return FAM}
function famBase(c){const n=relName(c);if(!n)return '';
  return famIndex().find(b=>{if(!n.startsWith(b))return false;const t=n.slice(b.length);return !t||(FAM_COL.test(t)&&t.replace(FAM_COL,'')==='')||t.length<=5})||''}
// 真ん中の絵のうち、じぶんで入れたもの（画像変更・カードの写真）の行
// 17a 公式のカード（カードうらの QR なし）と同じ名前の「番号なし」のカード（QR あり）。公式のコーデ画面から1タップで開く
const looseTwins=c=>{if(c.loose||c.series!=='ひみつのアイプリ'||c.cardQrs.some(hasQr))return [];const k=norm(c.name);return k?COORDS.filter(x=>x.loose&&x.series===c.series&&norm(x.name)===k):[]};
const picIdOf=c=>{const r=(S.added||[]).find(a=>a.part==='絵'&&linkKey(a.link)===c.key);return r?r.id:(c.addCard||'')};
// all＝コーデ名の ないものも（手で つなぐ 関連カードは 名前が なくても よい）
function fcCoords(all){
  const l=myCharas();
  return (S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc'&&(all||String(a.coord||'').trim())).map(a=>{
    const who=fcWho(a);
    const ch=l.find(x=>x.rows.includes(a))||l[0]||{name:a.name||who||'マイキャラ',thumb:a.thumb||'',rows:[a]};
    return {key:'FC:'+a.id,series:CHARA_SER,group:'マイキャラ',name:String(a.coord||'').trim()||'なまえなし',chara:who,img:'',cardImg:a.thumb||'',myPic:'',look:'',mylook:'',cardArt:null,itemArt:null,ownIds:[],cardQrs:[],parts:[],_fc:a,_ch:ch};
  });
}
const allRelPool=all=>COORDS.filter(x=>x&&x.key&&x.series!==CHARA_SER).concat(fcCoords(all));
// 11g：同じアイテム（同じ QR）を使っているカード。マイコーデ（コーデを作る・画像から追加）は公式のアイテムと同じ QR になる
const itemKeyOf=it=>{const v=it&&(it.qa||(it.q?'Q:'+it.q:'')||(it.qp?'P:'+it.qp:''));return v?String(v).replace(/^IMG:/,''):''};
let ITX=null,ITX_N='';
function itemIndex(){const n=COORDS.length+'|'+((S.added||[]).length);if(ITX&&ITX_N===n)return ITX;const m=new Map();
  COORDS.forEach(c=>{if(!c||c.series===CHARA_SER)return;qrs(c).forEach(it=>{const k=itemKeyOf(it);if(!k)return;let s=m.get(k);if(!s){s=new Set();m.set(k,s)}s.add(c.key)})});
  ITX=m;ITX_N=n;return m}
function sameItemKeys(c){const m=itemIndex(),out=new Set();qrs(c).forEach(it=>{const s=m.get(itemKeyOf(it));if(s)s.forEach(k=>{if(k!==c.key)out.add(k)})});return out}
// 35a→36a 同じコーデの 関連キャラ（Webフレンドコード・マイコーデ）＝コーデ名の一致（空白・全角半角・さいごの「コーデ」は 見ない）。ID は キャラ・弾ごとに ちがい、ミックスコーデには ない
const sameFc=(c,x)=>(!!x._fc||x.series==='マイコーデ')&&!!relName(c)&&relName(x)===relName(c);
function relatedOf(c){if(!c)return [];const n=relName(c),b=famBase(c),same=c._fc?new Set():sameItemKeys(c);if(!n&&!b&&!same.size)return [];
  const seen=new Set([c.key]);
  const nm=x=>!!n&&relName(x)===n,fam=x=>!!b&&famBase(x)===b,it=x=>same.has(x.key);
  return allRelPool().filter(x=>{if(!x||!x.key||seen.has(x.key))return false;
    const hit=nm(x)||fam(x)||it(x);
    if(hit)seen.add(x.key);return hit})
    .sort((x,y)=>{const f=(sameFc(c,x)?0:1)-(sameFc(c,y)?0:1);if(f)return f;if(sameFc(c,x)&&!x._fc!==!y._fc)return x._fc?-1:1;const ex=(nm(x)?0:it(x)?1:2)-(nm(y)?0:it(y)?1:2);if(ex)return ex;
      return (x.series===c.series?0:1)-(y.series===c.series?0:1)}).slice(0,same.size?80:36)}
const serLabel=s=>{const o=SERIES.find(y=>y.key===s);return o?o.label:s};
const grpTag=x=>{const sl=serLabel(x.series),g=String(x.group||'').trim();if(!g)return sl;return g.startsWith(sl)?g:(sl+' '+g)};
function relMeta(c,x){
  const parts=[];
  if(x.chara)parts.push(x.chara);
  if(x._fc||x.series===CHARA_SER)parts.push('マイキャラ');
  else if(x.series==='マイコーデ')parts.push('マイコーデ');
  else parts.push(grpTag(x));
  return parts.join('・');
}
const relPic=x=>`<div class="sleeve ${x._fc?'card59 fcs':isLookImg(x)?'look':isItemImg(x)&&coordImg(x)?'':'card59'}">${picTag(x,'')||`<span class="ph">${esc(x.name)}</span>`}${x._fc?fcMark(x):''}</div>`;
// 上から：手でつないだカード（22-rel-link.js）→ 同じコーデの 関連キャラ → 色ちがい など → ［＋関連カードを追加］
function relSectionHtml(c){
  const links=relLinks(c.key),man=links.size?allRelPool(true).filter(x=>links.has(x.key)):[],r=relatedOf(c).filter(x=>!links.has(x.key));
  const one=(x,fc)=>{const m=fc?(x.chara||''):relMeta(c,x);return `<button class="relc" data-rel="${esc(x.key)}" style="${cvar(x.chara)}">${relPic(x)}<span>${esc(nameOf(x)||x.name)}</span>${m?`<small class="relm">${x.chara?`<i class="dot" style="${cvar(x.chara)}"></i>`:''}<em>${esc(m)}</em></small>`:''}</button>`};
  const fc=r.filter(x=>sameFc(c,x)),rest=r.filter(x=>!sameFc(c,x)),sec=(t,l,k)=>l.length?`<div class="rel ${k}"><b>${t}</b><div class="relrow">${l.map(x=>one(x,k==='relfc')).join('')}</div></div>`:'';
  return sec('つないだカード',man,'relman')+sec('関連キャラ（同じコーデ）',fc,'relfc')+sec('関連',rest,'')+`<button class="ghost reladd" data-reladd>${ic('plus')}関連カードを追加</button>`;
}
function bindRel(root,c,open){root.querySelectorAll('.rel [data-rel]').forEach(b=>b.onclick=()=>open(b.dataset.rel));
  const a=root.querySelector('[data-reladd]');if(a)a.onclick=()=>openRelPick(c)}
function openRelKey(k){
  if(String(k).startsWith('FC:')){
    const a=(S.added||[]).find(x=>isCharaRow(x)&&kindOf(x)==='fc'&&('FC:'+x.id)===k);if(!a)return;
    const l=myCharas(),who=fcWho(a);
    const ch=l.find(x=>x.rows.includes(a))||l[0]||{name:a.name||who||'マイキャラ',thumb:a.thumb||'',rows:[a]};
    openOneQr(ch,Math.max(0,l.indexOf(ch)),a);return;
  }
  if($('zoom').classList.contains('open'))closeZoom();
  const c=COORD_BY[k];if(!c)return;
  if($('view').classList.contains('open')){U.vkey=k;renderView();$('view').scrollTop=0}
  else{let i=shown.findIndex(x=>x.key===k);if(i<0){shown=[...shown,c];i=shown.length-1}openView(i)}
}
function renderView(){
  // 一覧が作りなおされても（保存・同期のあと）、開いているコーデはかえない
  // 消えたら閉じる。のこっていれば、作りなおしたあとの新しいコーデに入れかえる（ごみ箱へ のあと 古い QR を出さない）
  if(U.vkey){const nw=COORD_BY[U.vkey];if(!nw){closeView();return}let i=shown.findIndex(x=>x.key===U.vkey);if(i<0){i=Math.min(Math.max(cur,0),shown.length);shown=[...shown.slice(0,i),nw,...shown.slice(i)]}else shown[i]=nw;cur=i}
  const c=shown[cur];if(!c){closeView();return}U.vkey=c.key;
  const s=cstate(c),nm=nameOf(c),img=coordImg(c),list=qrs(c);
  const n1=c.ownIds.length===1?cnt(c.ownIds[0]):null;
  const meta=[[c.series+' '+c.group],c.chara?[c.chara,true]:null,c.brand?[c.brand]:null,c.key.indexOf(':')<0?[c.key]:null].filter(Boolean);   // 17a 番号なし・名前なしの中の ID（h-… など）は家族の手がかりにならないので出さない
  const twins=looseTwins(c);
  const qcards=c.cardQrs,qparts=c.parts,look=lookPic(c),hasPic=!!(c.myPic||c.img||c.cardImg||c.cardArt);
  const ordered=[...qcards.map(it=>[it,true]),...qparts.map(it=>[it,false])];
  const board=()=>{const side=ordered.slice(0,8),rest=ordered.slice(8);const L=[],Rr=[];side.forEach((x,k)=>(k%2?Rr:L).push(x));
    const col=a=>`<div class="bcol">${a.map(([it,isC])=>qbox(it,list.indexOf(it),isC)).join('')}</div>`;
    return `<div class="board">${col(L)}<div class="bimg"><img src="${esc(look)}" alt="${esc(c.name)}の着画" referrerpolicy="no-referrer"></div>${col(Rr)}</div>`+
      (rest.length?`<div class="qrgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">${rest.map(([it,isC])=>qbox(it,list.indexOf(it),isC)).join('')}</div>`:'')};
  const plain=()=>`<div class="qrgrid" style="grid-template-columns:repeat(${Math.min(3,list.length)},minmax(0,1fr))">${qcards.map(it=>qbox(it,list.indexOf(it),true)).join('')}${qparts.map(it=>qbox(it,list.indexOf(it),false)).join('')}</div>`;
  const useBoard=!!look&&list.length>0;
  // 18a 画像の ✎（画像変更・画像だけ消す）。画像の下の「画像変更」ボタンはやめた
  // 29a 左上の カードの絵の わくは いつも 出す。絵が あれば 右上に ✎、なければ わくが「＋画像」。まんなかの 着画（公式の 絵）は 見るだけ（✎ なし）
  const picPen=`<button class="pen picpen" id="vpen" aria-label="画像を編集">${ic('pen')}</button>`;
  const showPic=useBoard?hasPic:(hasPic||!!lookOf(c)||!!c.itemArt);
  const picBox=showPic?`<div class="cimgw"><div class="cimg ${isItemImg(c)?'item':''}" style="${cvar(c.chara)}">${picTag(c,'')}</div>${picPen}</div>`
    :`<div class="cimgw"><button class="picadd" id="vpen" aria-label="画像を入れる">${ic('camera')}<span>＋ 画像</span></button></div>`;
  $('view').innerHTML=`<div class="vtop"><button class="back" id="vclose">${ic('back')}もどる</button><div class="vpos">${cur+1} / ${shown.length}</div></div>
    <div class="chead">${picBox}
      <div class="cinfo"><div class="ctitle"><span>${nm?esc(nm):'名前なし'}</span><button class="edit" id="vedit" aria-label="名前とキャラをなおす">${ic('pen')}</button></div>
        <div class="meta">${meta.map(([v,ch])=>`<span>${ch?`<span class="dot" style="${cvar(v)}"></span>`:''}${esc(v)}</span>`).join('')}</div>${c.loose?`<p class="hint loosehint">${c.series==='アイプリバース'?'名前':'番号'}はまだ調べています</p>`:''}${twins.length?`<div class="twins"><p class="hint">QRは「番号なし」のほうにあります</p><div class="twl">${twins.map((x,k)=>`<button class="twin" data-tw="${k}" aria-label="${esc(nameOf(x)||'名前なし')}のQR">${picTag(x,'')}<span class="twq">${ic('qr')}</span></button>`).join('')}</div></div>`:''}
        <div class="vchips">${mineChips(c)}${c.series==='マイコーデ'?(()=>{const k=norm(c.chara||''),on=!!k&&(myCharaNames().some(n=>norm(n)===k)||offCharas().some(o=>norm(o.name)===k));return `<button class="vchip vmych" id="vmych" aria-pressed="${on}">${ic('me')}${on?esc(c.chara):'マイキャラをえらぶ'}</button>`+(addedIdsOf([c]).length&&!c.parts.some(y=>y.look)?`<button class="vchip vremix" id="vremix">${ic('cards')}きせかえで組み直す</button>`:'')})():''}${canCh(c)&&!c.chance?`<button class="vchip chq" id="vch" aria-pressed="${myCh(c)}">${myCh(c)?ic('check')+'チャンス':'＋チャンス'}</button>`:isCh(c)?'<span class="vchip ch">チャンス</span>':''}${rareLabel(c)?`<span class="vchip">${esc(rareLabel(c))}</span>`:''}${c.attr?`<span class="vchip">${esc(c.attr)}</span>`:''}</div>
        ${c.note?`<div class="vnote" style="margin-top:6px">${esc(c.note)}</div>`:''}
        <div class="vbar">${c.ownIds.length?(n1!==null?`<button class="tog" id="otog" aria-pressed="${!!n1}">${n1?ic('check')+'もってる':'もってない'}</button>`
          :`<button class="tog" id="otog" aria-pressed="${owned(c)}">${qrMode(c)?'カード：':''}${owned(c)?'もってる '+ownN(c)+'/'+c.ownIds.length:'もってない'}</button>${qrMode(c)?`<span class="hint vqrn">QR ${qrCount(c)}/${qrs(c).length}</span>`:''}`):''}
          <span class="vibs"><button class="vib fav" id="vfav" aria-label="お気に入り" aria-pressed="${s.fav}">${ic('heart')}</button><button class="vib pin" id="vtoday" aria-label="きょう使う" aria-pressed="${isToday(c.key)}">${ic('pin')}</button></span></div>
      </div></div>
    <div class="vsh"><b>${ic('qr')}QR${list.length?`<small>${list.length}</small>`:''}</b><button class="vshb" id="vadd" aria-label="QR追加">${ic('plus')}</button></div>
    ${list.length?`${useBoard?board():plain()}
      ${c.series==='マイコーデ'&&c.parts.some(y=>y.look)?'<p class="hint" style="margin:6px 2px 0">QRの番号は、画像の左上から順です。</p>':''}`:''}
    ${!list.length&&!backOf(c)?`<div class="empty" style="padding:28px 10px"><b>このコーデのQRはまだありません</b></div>`:''}
    ${backOf(c)?(()=>{const bq=backQrOf(c);return `<div class="cbsec"><div class="cbh"><b>カードのうら</b></div>
      <button class="cbbtn" id="vback" aria-label="${bq?'うらのQRを大きくする':'うらのQRを追加'}">${backCard(c,bq)}</button></div>`})():''}
    <div class="tags vrow"><b class="vlab">${ic('tag')}タグ</b><div class="vrowc">${s.tags.filter(t=>!sysTag(t)).map(t=>`<button class="tag" data-gotag="${esc(t)}">#${esc(t)}</button>`).join('')}</div><button class="vshb" id="vtag" aria-label="タグをつける">${ic('plus')}</button></div>
    <div class="songs vrow"><b class="vlab">${ic('list')}曲</b><div class="vrowc">${songsOf(c).map(x=>`<button class="tag" data-song="${esc(x)}">♪${esc(x)}</button>`).join('')}</div><button class="vshb" id="vsong" aria-label="曲をつける">${ic('plus')}</button></div>
    ${relSectionHtml(c)}
    <div class="steps"><button id="vprev" ${cur<=0?'disabled':''}>${ic('back')}まえ</button><button id="vnext" ${cur>=shown.length-1?'disabled':''}>つぎ${ic('next')}</button></div>
    ${isNewCard(c)&&isMineCard(c)?`<div class="vdanger"><button class="trashbtn" id="vtrash">${ic('trash')}このカードをごみ箱へ</button></div>`:editsOf(c)?`<div class="vdanger"><button class="trashbtn" id="vreset">${ic('undo')}変更をリセット</button></div>`:''}`;   // 23a 取り消し・ごみ箱は 文字のまま いちばん下（まえ／つぎ の下）
  $('vclose').onclick=()=>closeView(true);
  $('vedit').onclick=()=>editName(c);
  if($('vmych'))$('vmych').onclick=()=>editName(c);
  if($('vremix'))$('vremix').onclick=()=>openMix({edit:c});   // 26a マイコーデを 全身ボードで 組み直す（上書き／別名で保存）
  $('vtag').onclick=()=>editTags(c);
  $('view').querySelectorAll('[data-gotag]').forEach(b=>b.onclick=()=>{const t=b.dataset.gotag;closeView();goTag(t)});
  // ㉗ カードをおすと大きく。真ん中の絵は「画像変更」でかえられる。14a：自分で入れた絵は、ここから そのまま ごみ箱へ
  $('view').querySelectorAll('.cimg,.bimg').forEach(b=>b.onclick=()=>{const im=b.querySelector('img[src]');if(im)openBigPic(c,im.src,b.classList.contains('cimg'))});
  // ⑦ 関連のコーデ（公式×マイキャラ、同名・色ちがい）を横スワイプで
  bindRel($('view'),c,openRelKey);
  if($('vpen'))$('vpen').onclick=e=>{e.stopPropagation();picMenu(c)};
  $('view').querySelectorAll('[data-qe]').forEach(b=>b.onclick=e=>{e.stopPropagation();qrMenu(c,qrs(c)[+b.dataset.qe])});
  $('vadd').onclick=()=>openAdd({coord:c});
  if($('vback'))$('vback').onclick=()=>{const bq=backQrOf(c);if(bq)openZoom(c,list.indexOf(bq),true);else openAdd({coord:c,part:'カード'})};   // ㉚ うらから入れた QR はフレンドカード
  if($('vch'))$('vch').onclick=()=>{const on=!cstate(c).ch;setC(c,{ch:on});toast(on?'チャンスのカードにしました':'チャンスを外しました')};
  if($('om'))$('om').onclick=()=>{setCounts({[c.ownIds[0]]:cnt(c.ownIds[0])-1},ownInfo(c))};
  if($('op'))$('op').onclick=()=>{setCounts({[c.ownIds[0]]:cnt(c.ownIds[0])+1},ownInfo(c))};
  if($('otog'))$('otog').onclick=()=>setOwned(c,!owned(c));
  $('view').querySelectorAll('[data-z]').forEach(b=>b.onclick=()=>openZoom(c,+b.dataset.z,false));   // 15c：QR はいつも「QRだけ」で（読ませやすい）
  $('view').querySelectorAll('[data-song]').forEach(b=>b.onclick=()=>{U.tab='coords';U.ser='すべて';serChanged();U.grp='__all';U.q='';U.f.tag=['曲:'+b.dataset.song];closeView();scrollTo(0,0)});
  $('vsong').onclick=()=>editSongs(c);
  if($('vreset'))$('vreset').onclick=()=>askReset(c);
  $('view').querySelectorAll('[data-tw]').forEach(b=>b.onclick=()=>{shown=twins.slice();openView(+b.dataset.tw)});
  if($('vtrash'))$('vtrash').onclick=()=>askTrash(c.series==='マイコーデ'?'このマイコーデを ごみ箱に入れる？':'このカードを ごみ箱に入れる？',coordImg(c),addedIdsOf([c]),null,closeView);
  $('view').querySelectorAll('[data-add]').forEach(b=>b.onclick=()=>openAdd({coord:c,item:ITEM_BY[b.dataset.add]}));
  bindTodayBtn($('vtoday'),c.key,()=>ic('pin'));   // 19a きょう使う（この端末だけ）。23a 絵だけのボタン（ON は色で）
  $('vfav').onclick=()=>{const v=!cstate(c).fav;setC(c,{fav:v});toast(v?'お気に入りに入れました':'お気に入りから外しました')};
  $('vprev').onclick=()=>{if(cur>0){U.vkey=shown[cur-1].key;renderView();$('view').scrollTop=0}};
  $('vnext').onclick=()=>{if(cur<shown.length-1){U.vkey=shown[cur+1].key;renderView();$('view').scrollTop=0}};
}
