// ==== src/js/14-mix.js：ミックスコーデ（パーツえらび） ====
// ㉙ ミックスコーデ：パーツごとに、QRのあるアイテムをえらんで「マイコーデ」として保存する
const MIX_SLOTS=['アウター','ワンピ','トップス','ボトムス','シューズ','アクセ','アクセ2'];
function mixQr(x){return x.qa?x.qa:x.qp?'IMG:'+x.qp:x.q?'IMG:data:image/png;base64,'+x.q:''}
function openMix(opts){
  const m={name:'',pick:{}},mc=String(opts&&opts.chara||'').trim();let busy=false;
  const nextName=()=>{const have=new Set(COORDS.filter(x=>x.series==='マイコーデ').map(x=>x.name));let n=have.size+1;while(have.has('マイコーデ'+n))n++;return 'マイコーデ'+n};
  m.name=nextName();
  const draw=()=>{const n=Object.keys(m.pick).length;
    sheet(`<h3>じぶんでコーデを作る</h3><input class="field" id="mxn" type="text" value="${esc(m.name)}" placeholder="コーデの名前">
      ${mc?charaLock(mc):''}
      <div class="mixgrid">${MIX_SLOTS.map(p=>{const v=m.pick[p];return `<button class="mixs" data-p="${p}">${v?`<span class="mixa">${mixImg(v.x,v.c)}</span><b>${esc(v.x.name||v.c.name)}</b>`:`<span class="mixa">${ic('plus')}</span><b>${p.replace(/2$/,'')}</b>`}<small>${p.replace(/2$/,'（2こめ）')}</small></button>`}).join('')}</div>
      <div class="row"><button id="mxc">やめる</button><button class="ok" id="mxok" ${n&&!busy?'':'disabled style="opacity:.4"'}>${busy?'保存中…':n+'こで保存'}</button></div>`,()=>{
      const keep=()=>{m.name=$('mxn').value.trim()||m.name};
      $('sheet').querySelectorAll('.mixs').forEach(b=>b.onclick=()=>{keep();mixPick(b.dataset.p,v=>{if(v)m.pick[b.dataset.p]=v;else if(v===null)delete m.pick[b.dataset.p];draw()})});
      $('mxc').onclick=closeSheet;
      $('mxok').onclick=async()=>{keep();if(busy)return;busy=true;draw();let saved=0;
        try{for(const [p,v] of Object.entries(m.pick)){const part=p;
            const pay={series:'マイコーデ',name:m.name+' '+part,coord:m.name,part,chara:mc||baseChara(v.c.chara)||'',link:'',qr:mixQr(v.x),photo:'',thumb:'',group:'マイコーデ',ch:false};
            const id=await gs('addQr',pay);saved++;S.added=[...(S.added||[]),{id,...pay,created:Date.now()}]}
          cacheAdded();build();closeSheet();U.tab='coords';rememberSer();U.ser='マイキャラ';serChanged();refresh();toast(`「${m.name}」を作りました`)}
        catch(e){busy=false;if(saved){cacheAdded();build();refresh()}draw();toast('保存できませんでした。電波を確認して、もう一度ためしてください')}};
    })};
  draw();
}
// 14a アイテムの絵。QR は出さない。まだ読みこんでいなければ うすい印（.ph）を出しておき、絵が来たら patchThumbs が入れかえる。
// 絵のないアイテムは、そのコーデの絵（c があるとき）
function mixImg(x,c){const u=hasArt(x)&&art(x);if(u)return `<img src="${u}" alt="" loading="lazy" decoding="async">`;
  if(hasArt(x))return `<img data-ai="${esc(x.id)}" alt="" style="display:none"><span class="ph mxph">${ic('cards')}</span>`;
  const cu=c?coordImg(c):'';return cu?`<img class="mxco" src="${esc(cu)}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">`:`<span class="ph mxph">${ic('cards')}</span>`}
// パーツえらびの列の数（この端末だけ。図鑑の列とは別）。2本指ピンチで 3〜10
const mixCols=()=>{const n=+ls.get('aipri5-mixcols',3);return n>=3&&n<=10?n:3};
function setMixCols(n){ls.set('aipri5-mixcols',n);const g=$('sheet').querySelector('.mplist');if(g){g.style.setProperty('--mc',n);g.classList.toggle('dense',n>=6)}}
bindPinch($('sheet'),{get:mixCols,set:setMixCols,ok:()=>!!$('sheet').querySelector('.mplist')});
const MP_MORE=120;
function mixPick(slot,done){
  const part=slot.replace(/2$/,'');let q='',io=null;
  // 同じアイテム（同じ ID・同じ QR）は1つにまとめる。さがすときは、まとめたコーデぜんぶの名前・キャラで見る
  const all=[],byK=new Map();
  COORDS.filter(c=>c.series!=='マイコーデ').forEach(c=>c.parts.forEach(x=>{if(!hasQr(x)||pRoot(partBase(x.part||''))!==part)return;
    const k=x.id||x.q||x.qa||x.qp,o=byK.get(k);if(o){o.s+=' '+c.name+c.chara+c.series;return}
    const v={x,c,s:x.name+c.name+c.chara+c.series};byK.set(k,v);all.push(v)}));
  const cell=v=>`<button class="mpi" data-i="${all.indexOf(v)}" aria-label="${esc((v.x.name||v.c.name)+(v.c.chara?'（'+v.c.chara+'）':''))}"><span class="mixa">${mixImg(v.x,v.c)}<i class="qrb" title="QRあり">${ic('qr')}</i></span><b>${esc(v.x.name||v.c.name)}</b></button>`;
  const draw=()=>{const w=q.trim(),l=w?all.filter(v=>v.s.includes(w)):all,k=mixCols();let n=Math.min(Math.max(60,k*12),l.length);
    if(io){io.stop();io=null}
    sheet(`<h3>${esc(part)}をえらぶ<small class="mph">${l.length}こ・2本指で大きさをかえられます</small></h3><input class="field" type="search" id="mpq" placeholder="名前・キャラでさがす" value="${esc(q)}" autocomplete="off">
      <div class="mplist${k>=6?' dense':''}" style="--mc:${k}">${l.slice(0,n).map(cell).join('')||'<p class="hint">QRのある'+esc(part)+'が見つかりませんでした</p>'}${n<l.length?'<i class="mpmore"></i>':''}</div>
      <div class="row"><button id="mpn">えらばない</button><button class="ok" id="mpb">もどる</button></div>`,()=>{
      $('mpq').oninput=e=>{q=e.target.value;const pos=e.target.selectionStart;draw();const el=$('mpq');el.focus();try{el.setSelectionRange(pos,pos)}catch(x){}};
      const box=$('sheet').querySelector('.mplist');
      box.onclick=e=>{const b=e.target.closest('.mpi');if(!b||Date.now()-(U._noClick||0)<400)return;if(io){io.stop();io=null}done(all[+b.dataset.i])};
      // 下までスクロールしたら つづきを足す（何百こあっても はじめは すぐ出る）
      const m=box.querySelector('.mpmore');
      if(m)io=lazyMore(m,box,'600px 0px',()=>{const to=Math.min(n+MP_MORE,l.length);m.insertAdjacentHTML('beforebegin',l.slice(n,to).map(cell).join(''));n=to;return n<l.length});
      $('mpn').onclick=()=>{if(io){io.stop();io=null}done(null)};$('mpb').onclick=()=>{if(io){io.stop();io=null}done(undefined)}})};
  draw();
}
