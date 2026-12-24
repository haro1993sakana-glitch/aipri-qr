// ==== src/js/14-mix.js：コーデを作る（全身たて並びボード・パーツ棚・保存・組み直し） ====
// ㉙ ミックスコーデ：パーツごとに、QRのあるアイテムをえらんで「マイコーデ」として保存する（行は パーツごとに1行。series＝マイコーデ・coord＝コーデ名・part＝スロット）
// 26a 全身たて並びボード：上＝ボード（スクロールしない。ヘッダー［×］キャラ［リセット］［保存］・全身のスロット）、下＝パーツ棚（部位チップ・さがす・［QRありだけ］・絵の一覧）
//  パーツを1タップで すぐボードへ（同じものを もう一度で 外す）。ワンピ ⇔ トップス・ボトムス は どちらか。保存したら そのマイコーデの コーデ画面（renderView）を開く
//  コーデ画面の［きせかえで組み直す］（openMix({edit:c})）で ボードに のせなおして 上書き／別名で保存。おまかせ・つづけて読む画面は 作らない
const MIX_SLOTS=['アウター','ワンピ','トップス','ボトムス','シューズ','アクセ','アクセ2'];   // 保存の part（アクセ2＝2こめのアクセ）
const MIX_TABS=['アクセ','アウター','ワンピ','トップス','ボトムス','シューズ','アクセ2'];    // パーツ棚の 部位チップ（全身の 上から）
const mixPart=s=>s.replace(/2$/,'');
function mixQr(x){return x.qa?x.qa:x.qp?'IMG:'+x.qp:x.q?'IMG:data:image/png;base64,'+x.q:''}
// パーツ棚の中身：部位ごとに 図鑑のアイテムを 1つにまとめる（同じ ID・同じ QR）。さがすときは まとめたコーデぜんぶの名前・キャラで見る
// qrOnly＝QRのあるものだけ。build() で COORDS が作りなおされたら 作りなおす
let MIX_POOL={},MIX_POOL_OF=null;
function mixPool(part,qrOnly){if(MIX_POOL_OF!==COORDS){MIX_POOL={};MIX_POOL_OF=COORDS}const key=part+(qrOnly?'|q':'|a');if(MIX_POOL[key])return MIX_POOL[key];
  const all=[],byK=new Map();
  COORDS.forEach(c=>{if(c.series==='マイコーデ')return;c.parts.forEach(x=>{const q=hasQr(x);if((qrOnly&&!q)||pRoot(partBase(x.part||''))!==part)return;
    const k=x.id||x.q||x.qa||x.qp;if(!k)return;const o=byK.get(k);if(o){o.s+=' '+c.name+c.chara+c.series;return}
    const v={x,c,k,q,s:(x.name||'')+c.name+c.chara+c.series};byK.set(k,v);all.push(v)})});
  return MIX_POOL[key]=all}
// 14a アイテムの絵。QR は出さない。まだ読みこんでいなければ うすい印（.ph）を出しておき、絵が来たら patchThumbs が入れかえる。
// 絵のないアイテムは、そのコーデの絵（c があるとき）
function mixImg(x,c){const u=hasArt(x)&&art(x);if(u)return `<img src="${u}" alt="" loading="lazy" decoding="async">`;
  if(hasArt(x))return `<img data-ai="${esc(x.id)}" alt="" style="display:none"><span class="ph mxph">${ic('cards')}</span>`;
  const cu=c?coordImg(c):'';return cu?`<img class="mxco" src="${esc(cu)}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">`:`<span class="ph mxph">${ic('cards')}</span>`}
// ボードの絵：図鑑の アイテムなら その絵。組み直しで 図鑑に見つからない QR（画像から追加 など）は QR の絵
const mixVImg=v=>v.x?mixImg(v.x,v.c):`<img class="mxq" src="${esc(trQrSrc(v.row))}" alt="QR">`;
const mixVName=v=>v.x?(v.x.name||v.c.name):'QR';
// パーツえらびの列の数（この端末だけ。図鑑の列とは別）。2本指ピンチで 3〜10
const mixCols=()=>{const n=+ls.get('aipri5-mixcols',3);return n>=3&&n<=10?n:3};
function setMixCols(n){ls.set('aipri5-mixcols',n);const g=$('sheet').querySelector('.mplist');if(g){g.style.setProperty('--mc',n);g.classList.toggle('dense',n>=6)}}
bindPinch($('sheet'),{get:mixCols,set:setMixCols,ok:()=>!!$('sheet').querySelector('.mplist')});
const MP_MORE=120;
// キャラの丸いアイコン（マイキャラの画面と同じ：アイコン → 自動の絵 → 公式キャラは 図鑑のカードの絵 → 1文字）
//  cx＝マイキャラの 一覧・自動の絵（ボードを開くとき 1回だけ 作る）
const mixCharaCx=()=>{const accs=myCharas(),names=myCharaNames();return {acc:new Map(accs.map((ch,i)=>[ch.name,{ch,i}])),names,mine:new Set(names.map(norm)),auto:mcAutoIcons()}};
function mixCharaIcon(nm,cx){if(!nm)return `<span class="svic mxnone">${ic('me')}</span>`;
  return charaChipIcon(nm,cx.acc,cx.auto.get(nm),cx.mine.has(norm(nm))?null:offPicCoord(nm))}
// 図鑑の アイテムの QR の コピーの行（写真・絵が なく、同じ QR の アイテムが 図鑑にある。QR が 絵の アイテム＝IMG: も）。消しても もとは のこる
//  サーバーの deleteQr が ドライブの写真を ごみ箱に入れるのは photo が あるときだけ
const mixCopy=r=>!r.photo&&!r.thumb&&!!itemByQr(r.qr);
// 組み直し：マイコーデ c の行を スロットに もどす（同じアクセが2つなら 2こめは アクセ2）。図鑑に QR が同じアイテムがあれば その絵、なければ QR のまま
function mixLoad(m,c){const ids=new Set(addedIdsOf([c])),rows=(S.added||[]).filter(a=>ids.has(a.id));
  //  raw＝行の coord（上書きでも かえない＝♥・タグ・📌 が のこる）。name＝表示の名前（editName で かえた名前）
  m.edit={key:c.key,raw:c.name,name:nameOf(c),rows:{},extra:[],left:[],drop:[]};m.name=nameOf(c);m.chara=String(c.chara||'').trim();
  rows.forEach(a=>{let s=pRoot(partBase(a.part||''));if(s==='アクセ'&&m.edit.rows['アクセ'])s='アクセ2';
    if(!MIX_SLOTS.includes(s)||m.edit.rows[s]){m.edit.extra.push(a);return}
    m.edit.rows[s]=a;const v=mixPool(mixPart(s),true).find(v=>mixQr(v.x)===a.qr);m.pick[s]=v||{x:null,c:null,k:'row:'+a.id,q:true,row:a}})}
function openMix(opts){opts=opts||{};
  const m={name:'',chara:String(opts.chara||'').trim(),pick:{},act:'トップス',q:'',qrOnly:true,edit:null,showCh:false};
  if(opts.edit)mixLoad(m,opts.edit);
  const cx=mixCharaCx();
  //  アウターの アイテムが 図鑑に1つもないときは、アウターの枠・チップを 出さない（押しても 何も出ないため）
  const noOut=!m.pick['アウター']&&!mixPool('アウター',false).length;
  const sig=()=>m.chara+'|'+MIX_SLOTS.map(s=>m.pick[s]?m.pick[s].k:'').join(',');const sig0=sig();
  //  使っている名前：マイコーデの 行の名前・表示の名前・ごみ箱の マイコーデ（もどしたとき まざらないように）
  const usedNames=()=>{const my=COORDS.filter(x=>x.series==='マイコーデ');
    return {n:my.length,set:new Set([...my.flatMap(x=>[norm(x.name),norm(nameOf(x))]),...(S.trashRows||[]).filter(a=>a.series==='マイコーデ').map(a=>norm(a.coord||''))])}};
  const nextName=()=>{const u=usedNames();let n=u.n+1;while(u.set.has(norm('マイコーデ'+n)))n++;return 'マイコーデ'+n};
  if(!m.name)m.name=nextName();
  let io=null,busy=false,all=[],l=[],shown0=0;
  const stopIo=()=>{if(io){io.stop();io=null}};
  const npick=()=>MIX_SLOTS.filter(s=>m.pick[s]).length;
  // ボード：全身の上から アクセ → トップス／ボトムス（または 大きい ワンピ）→ シューズ。アウターは左、アクセ2は右に 小さく
  const onepiece=()=>m.act==='ワンピ'||(!!m.pick['ワンピ']&&m.act!=='トップス'&&m.act!=='ボトムス');
  const slot=s=>{const v=m.pick[s],on=m.act===s;
    const hint=!v&&on&&s==='ワンピ'&&(m.pick['トップス']||m.pick['ボトムス'])?'<em>えらぶと トップス・ボトムスと 入れかわります</em>':!v&&on&&(s==='トップス'||s==='ボトムス')&&m.pick['ワンピ']?'<em>えらぶと ワンピと 入れかわります</em>':'';
    return `<button class="mixs sl-${s}${on?' on':''}${v?' has':''}" data-p="${s}" aria-pressed="${on}" aria-label="${s}${v?'：'+esc(mixVName(v)):'（まだ）'}"><span class="mixa">${v?mixVImg(v):ic('plus')}</span><small>${s}</small>${hint}</button>`};
  const canvas=()=>['アクセ','アクセ2',...(noOut?[]:['アウター']),...(onepiece()?['ワンピ']:['トップス','ボトムス']),'シューズ'].map(slot).join('');
  const head=()=>{const n=npick();return `<button class="mxx" id="mxc" aria-label="とじる">${ic('x')}</button>
    <button class="mxch" id="mxch" aria-expanded="${m.showCh}" aria-label="キャラをえらぶ（いまは ${esc(m.chara||'キャラなし')}）">${mixCharaIcon(m.chara,cx)}<b>${esc(m.chara||'キャラなし')}</b>${ic('next')}</button>
    <button class="mxrs" id="mxrs" ${n?'':'disabled'}>リセット</button><button class="mxsv" id="mxok" ${n?'':'disabled'}>保存</button>`};
  const charaRow=()=>{const mine=cx.names,off=offCharas().map(o=>o.name).filter(nm=>!cx.mine.has(norm(nm)));
    const opt=nm=>`<button class="mxco2${norm(nm)===norm(m.chara)?' on':''}" data-ch="${esc(nm)}" aria-pressed="${norm(nm)===norm(m.chara)}">${mixCharaIcon(nm,cx)}<span>${esc(nm||'キャラなし')}</span></button>`;
    return `<div class="mxchars" id="mxchars">${opt('')}${mine.length?'<small>マイキャラ</small>':''}${mine.map(opt).join('')}<small>公式キャラ</small>${off.map(opt).join('')}</div>`};
  const closeCh=()=>{if(!m.showCh)return;m.showCh=false;const ch=$('mxchars');if(ch)ch.remove();if($('mxch'))$('mxch').setAttribute('aria-expanded','false')};
  const tabs=()=>MIX_TABS.filter(s=>!(noOut&&s==='アウター')).map(s=>`<button class="mxt${m.act===s?' on':''}${m.pick[s]?' has':''}" data-p="${s}" aria-pressed="${m.act===s}">${s}</button>`).join('');
  const cell=v=>{const on=!!(m.pick[m.act]&&m.pick[m.act].k===v.k);
    return `<button class="mpi${on?' on':''}${v.q?'':' noqr'}" data-i="${all.indexOf(v)}" aria-pressed="${on}" aria-label="${esc((v.x.name||v.c.name)+(v.c.chara?'（'+v.c.chara+'）':''))}${v.q?'':'（QRなし）'}"><span class="mixa">${mixImg(v.x,v.c)}${v.q?`<i class="qrb" title="QRあり">${ic('qr')}</i>`:'<i class="nqb">QRなし</i>'}</span><b>${esc(v.x.name||v.c.name)}</b></button>`};
  // 下のパーツ棚の 一覧だけ 作りなおす（さがす・部位・QRありだけ を かえたとき。入力中の 字は そのまま）
  const fillList=()=>{stopIo();const part=mixPart(m.act),w=m.q.trim(),k=mixCols();all=mixPool(part,m.qrOnly);l=w?all.filter(v=>v.s.includes(w)):all;
    //  えらんでいる パーツは 先頭に（もう一度 タップで 外しやすく）
    const pk=m.pick[m.act],pi=pk?l.findIndex(v=>v.k===pk.k):-1;if(pi>0)l=[l[pi],...l.slice(0,pi),...l.slice(pi+1)];
    let n=Math.min(Math.max(60,k*12),l.length);shown0=n;const box=$('mplist');if(!box)return;
    box.style.setProperty('--mc',k);box.classList.toggle('dense',k>=6);box.scrollTop=0;
    box.innerHTML=l.slice(0,n).map(cell).join('')||`<p class="hint mpnone">${m.qrOnly?'QRのある':''}${esc(part)}が見つかりませんでした</p>`;
    if(n<l.length){box.insertAdjacentHTML('beforeend','<i class="mpmore"></i>');const mk=box.querySelector('.mpmore');
      io=lazyMore(mk,box,'600px 0px',()=>{const to=Math.min(n+MP_MORE,l.length);mk.insertAdjacentHTML('beforebegin',l.slice(n,to).map(cell).join(''));n=to;return n<l.length})}
    $('mpq').placeholder=`${part}を さがす（${l.length}こ）`};
  // ボード・ヘッダー・部位チップ・一覧の えらんだ印 だけ かきなおす（一覧の スクロールは そのまま）
  const paint=()=>{if(!$('mxcv'))return;$('mxhd').innerHTML=head();$('mxcv').innerHTML=canvas();$('mxtabs').innerHTML=tabs();bindHead();
    const pk=m.pick[m.act];$('mplist').querySelectorAll('.mpi').forEach(b=>{const on=!!(pk&&all[+b.dataset.i]&&all[+b.dataset.i].k===pk.k);b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
    const ch=$('mxchars');if(ch)ch.remove();if(m.showCh)$('mxtop').insertAdjacentHTML('beforeend',charaRow())};
  const setAct=s=>{if(m.act===s)return;m.act=s;paint();fillList();const t=$('mxtabs').querySelector('.mxt.on');if(t)t.scrollIntoView({inline:'nearest',block:'nearest'})};
  const pickV=v=>{const s=m.act,cur=m.pick[s];if(cur&&cur.k===v.k){delete m.pick[s];paint();return}
    const twin=s==='アクセ'?'アクセ2':s==='アクセ2'?'アクセ':'';if(twin&&m.pick[twin]&&m.pick[twin].k===v.k){toast('もう '+twin+' に 入っています');return}
    m.pick[s]=v;const off=s==='ワンピ'?['トップス','ボトムス'].filter(x=>m.pick[x]):(s==='トップス'||s==='ボトムス')&&m.pick['ワンピ']?['ワンピ']:[],prev={};
    off.forEach(x=>{prev[x]=m.pick[x];delete m.pick[x]});paint();
    if(off.length)toast(off.join('・')+'を はずしました',5000,{label:'もとにもどす',fn:()=>{if(m.pick[s]!==v)return;if(cur)m.pick[s]=cur;else delete m.pick[s];Object.assign(m.pick,prev);paint()}})};
  const bindHead=()=>{
    $('mxc').onclick=()=>{if(sig()===sig0){stopIo();closeSheet();return}askLeave()};
    $('mxch').onclick=()=>{m.showCh=!m.showCh;paint()};
    $('mxrs').onclick=()=>{if(!npick())return;const old={...m.pick};m.pick={};paint();toast('リセットしました',5000,{label:'もとにもどす',fn:()=>{m.pick=old;paint()}})};
    $('mxok').onclick=()=>{if(!npick())return;stopIo();drawSave()}};
  const drawBoard=()=>{busy=false;
    sheet(`<div class="mxb"><div class="mxtop" id="mxtop"><div class="mxhd" id="mxhd">${head()}</div><div class="mxcv${noOut?' noout':''}" id="mxcv">${canvas()}</div>${m.showCh?charaRow():''}</div>
      <div class="mxshelf"><div class="mxtabs" id="mxtabs">${tabs()}</div>
        <div class="mxsr"><input class="field" type="search" id="mpq" value="${esc(m.q)}" autocomplete="off" aria-label="パーツを さがす（名前・キャラ・コーデ名）"><button class="mxqr" id="mxqr" aria-pressed="${m.qrOnly}">${ic('qr')}QRありだけ</button></div>
        <div class="mplist" id="mplist"></div></div></div>`,()=>{
      bindHead();fillList();
      const pinched=()=>Date.now()-(U._noClick||0)<400;   // 2本指のあとの click は 受けない（ボードの上の ピンチでも）
      $('mxcv').onclick=e=>{const b=e.target.closest('.mixs');if(b&&!pinched())setAct(b.dataset.p)};
      $('mxtabs').onclick=e=>{const b=e.target.closest('.mxt');if(b&&!pinched())setAct(b.dataset.p)};
      $('mxtop').addEventListener('click',e=>{const b=e.target.closest('[data-ch]');if(!b)return;m.chara=b.dataset.ch;m.showCh=false;paint()});
      $('sheet').querySelector('.mxb').addEventListener('click',e=>{if(!e.target.closest('#mxchars,#mxch'))closeCh()});   // キャラの欄は 外を押すと とじる
      $('mpq').oninput=e=>{m.q=e.target.value;fillList()};bindClear($('mpq'));
      $('mxqr').onclick=()=>{m.qrOnly=!m.qrOnly;$('mxqr').setAttribute('aria-pressed',m.qrOnly);fillList()};
      $('mplist').onclick=e=>{const b=e.target.closest('.mpi');if(!b||Date.now()-(U._noClick||0)<400)return;const v=all[+b.dataset.i];if(v)pickV(v)}})};
  const askLeave=()=>sheet(`<h3>作りかけのコーデを すてますか？</h3><p class="hint">えらんだパーツは 保存されません。</p>
    <div class="row"><button id="dn">もどる</button><button class="ok danger" id="dy">すてる</button></div>`,()=>{$('dn').onclick=drawBoard;$('dy').onclick=()=>{stopIo();closeSheet()}});
  // 保存：名前（なければ「マイコーデN」）・キャラ・パーツ（全身の順）。組み直しは［別名で保存］［上書き保存］
  const drawSave=()=>{const ps=BODY_ORDER.filter(s=>m.pick[s]),nq=ps.filter(s=>!m.pick[s].q),edit=!!m.edit&&!m.edit.auto;
    const gone=edit?MIX_SLOTS.filter(s=>m.edit.rows[s]&&!(m.pick[s]&&m.pick[s].q)&&!mixCopy(m.edit.rows[s])):[];
    const rn=v=>edit&&norm(v.trim())!==norm(m.edit.name)?`［上書き保存］で「${esc(m.edit.name)}」の 名前が かわります。のこしたいときは［別名で保存］。`:'';
    sheet(`<h3>${edit?'組み直したコーデを保存':'コーデを保存'}</h3><input autocomplete="off" class="field" id="mxn" type="text" value="${esc(m.name)}" placeholder="コーデの名前" aria-label="コーデの名前">
      ${edit?`<p class="hint mxrn" id="mxrn">${rn(m.name)}</p>`:''}
      <div class="fclock"><span>キャラ：<b>${esc(m.chara||'なし')}</b></span></div>
      <div class="mxsum">${ps.map(s=>`<span class="mxsi${m.pick[s].q?'':' noqr'}"><span class="mixa">${mixVImg(m.pick[s])}</span><small>${s}</small></span>`).join('')}</div>
      ${nq.length?`<p class="hint">QRのないパーツ（${nq.join('・')}）は 保存されません。</p>`:''}${gone.length?`<p class="hint">外したパーツ（${gone.join('・')}）の QR は ごみ箱に入ります（もどせます）。</p>`:''}
      <div class="row"><button id="mxbk">${ic('back')}もどる</button>${edit?`<button id="mxas" ${busy?'disabled':''}>別名で保存</button>`:''}<button class="ok" id="mxsave" ${busy||ps.length===nq.length?'disabled style="opacity:.4"':''}>${busy?'保存中…':edit?'上書き保存':'保存'}</button></div>`,()=>{
      const keep=()=>{m.name=$('mxn').value.trim()||m.name};
      if($('mxrn'))$('mxn').oninput=e=>{$('mxrn').textContent=rn(e.target.value)};
      $('mxbk').onclick=()=>{keep();drawBoard()};
      $('mxsave').onclick=()=>{keep();mixSave(m,false,drawSave)};
      if($('mxas'))$('mxas').onclick=()=>{keep();mixSave(m,true,drawSave)}})};
  // 保存：あたらしく（と 別名）は 新しい行。上書きは かわった行だけ。とちゅうで 失敗しても、保存できた行は m.edit に のこして 次は つづきから（同じ行が 2つに ならない）
  async function mixSave(m,asNew,redraw){if(busy)return;const name=m.name.trim(),n=norm(name),over=!!m.edit&&!asNew,src=m.edit;
    const own=new Set(over?[...Object.values(m.edit.rows),...m.edit.extra].map(a=>a.id):[]);
    const clash=c=>c.series==='マイコーデ'&&(norm(c.name)===n||norm(nameOf(c))===n);
    const taken=COORDS.some(c=>clash(c)&&!(over&&addedIdsOf([c]).some(id=>own.has(id))))||(!over&&(S.trashRows||[]).some(a=>a.series==='マイコーデ'&&norm(a.coord||'')===n));
    if(!name||taken){toast(asNew&&src&&(n===norm(src.name)||n===norm(src.raw))?'べつの名前に してください':'その名前のマイコーデは もうあります');$('mxn')&&$('mxn').focus();return}
    if(!over)m.edit={key:'',raw:name,name,rows:{},extra:[],left:src?[...src.extra]:[],drop:[],auto:true};   // あたらしい マイコーデ（別名も）
    const E=m.edit,raw=E.raw;busy=true;redraw();
    const pay=(s,v)=>{const mine=!v.x;return {series:'マイコーデ',name:raw+' '+s,coord:raw,part:s,chara:m.chara,link:'',qr:mine?v.row.qr:mixQr(v.x),photo:'',thumb:mine?(v.row.thumb||''):'',group:'マイコーデ',ch:mine?!!v.row.ch:false}};
    const add=async p=>{const id=await gs('addQr',p),r={id,...p,created:Date.now()};S.added=[...(S.added||[]),r];return r};
    const put=async(a,p)=>{await gs('addQr',{...p,id:a.id});Object.assign(a,p)};
    try{
      for(const s of MIX_SLOTS){const v=m.pick[s],r=E.rows[s];
        if(v&&v.q){const p=pay(s,v);if(!r){E.rows[s]=await add(p);continue}
          if(r.qr===p.qr||mixCopy(r)){if(r.qr!==p.qr||r.coord!==p.coord||String(r.chara||'')!==p.chara){if(r.qr===p.qr){p.ch=!!r.ch;p.thumb=r.thumb||''}await put(r,p)}}
          else{E.rows[s]=await add(p);E.drop.push(r)}}   // 写真・自分で入れた QR を かえたときは 新しい行を足して、もとの行は ごみ箱へ（書きかえると サーバーが 古い絵を のこすため）
        else if(r){if(mixCopy(r)){await gs('deleteQr',r.id);S.added=S.added.filter(x=>x.id!==r.id)}else E.drop.push(r);delete E.rows[s]}}   // 外したパーツ：図鑑の コピーは 消す・ほかは ごみ箱へ
      while(E.left.length){const a=E.left[0];E.extra.push(await add({series:'マイコーデ',name:raw+' '+a.part,coord:raw,part:a.part,chara:m.chara,link:a.link||'',qr:a.qr,photo:'',thumb:a.thumb||'',group:a.group||'マイコーデ',ch:!!a.ch}));E.left.shift()}
      for(const a of E.extra)if(String(a.chara||'')!==m.chara)await put(a,{series:a.series,name:a.name,coord:a.coord,part:a.part,chara:m.chara,link:a.link||'',qr:a.qr,photo:a.photo||'',thumb:a.thumb||'',group:a.group||'マイコーデ',ch:!!a.ch});
      const drop=E.drop.map(a=>a.id);E.drop=[];if(drop.length)setTrash(drop,[]);else{cacheAdded();build()}
      const ids=new Set([...Object.values(E.rows),...E.extra].map(a=>a.id)),c=COORDS.find(x=>x.series==='マイコーデ'&&addedIdsOf([x]).some(id=>ids.has(id)));
      //  名前は 表示の名前（editName と同じ S.items）で かえる。行の キャラに そろえたので、前に えらんだキャラの 上書きは 消す
      if(c){const o=st(c.key),pt={};if(norm(nameOf(c))!==n||(o.name&&name===c.name))pt.name=name===c.name?undefined:name;if('chara' in o)pt.chara=undefined;if(Object.keys(pt).length)setState(c.key,pt)}
      if(c)mcShow(c);refresh();stopIo();closeSheet();toast(`「${name}」を${E.auto?'作りました':'上書きしました'}`);if(c)openRelKey(c.key)}
    catch(e){busy=false;if(E.auto&&!Object.keys(E.rows).length&&!E.extra.length)m.edit=src;cacheAdded();build();refresh();redraw();toast('保存できませんでした。電波を確認して、もう一度ためしてください')}}
  drawBoard();
}
