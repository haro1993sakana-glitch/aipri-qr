// ==== src/js/17-add.js：QR をついかする画面（＋） ====
// ㉚ じぶんで入れたカードの名前を、同じシリーズの じぶんで追加 の中で かさならないようにする（ごみ箱の中のものとも）
function uniqueMineName(nm0,series){const k=serKey(series);
  const taken=new Set([...COORDS.filter(x=>isNewCard(x)&&x.series===k).map(x=>norm(x.name)),...(S.trashRows||[]).filter(a=>serKey(a.series)===k).map(a=>norm(a.coord||a.name))]);
  let nm=nm0,n=2;while(taken.has(norm(nm)))nm=nm0+' '+(n++);return nm}
const cardLabel=it=>'フレンドカード'+(it.who?'（'+it.who+'）':'')+(it.no&&/-\d$/.test(it.no)?' '+('①②③④⑤⑥⑦⑧⑨'[+it.no.slice(-1)-1]||it.no.slice(-1)):'');
// カード t の どこに つなぐか：QR の まだない 同じパーツが あれば そこ、なければ カードぜんたい（used＝この回で もう使った所）
function linkFor(t,part,used){const isC=partBase(part)==='カード',hit=(isC?t.cardQrs:t.parts).find(p=>!hasQr(p)&&(isC||p.part===pRoot(part))&&!used.has(p.id));
  if(hit){used.add(hit.id);return hit.id}return t.loose?qrs(t)[0].id:t.key}
function openAdd(ctx){
  ctx=ctx||{};
  const c=ctx.coord||null,item=ctx.item||null;
  const o={series:c?(c.series==='マイコーデ'?'マイコーデ':SER_OF[c.series]||'そのほか'):(ctx.series==='マイコーデ'?'マイコーデ':SER_OF[ctx.series]||'おねがいアイプリ'),name:item?(item.name||''):(c?nameOf(c):''),coord:c?(c.name||''):'',
    chara:c?baseChara(c.chara):String(ctx.chara||''),link:item?item.id:(c?c.key:''),photo:'',thumb:'',thumbFrom:'',group:'',ch:false,qrs:[]};
  // QRをつける先のコーデ（コーデの画面から開いたとき、または「カードとつなげる」でえらんだとき）
  const tgt=()=>c||(o.link&&COORD_BY[linkKey(o.link)])||null;
  // じぶんで組み合わせた「マイコーデ」：どのコーデにもつなげず、QRを何こでも1まいの絵といっしょに保存
  const isMy=()=>o.series==='マイコーデ'&&!item&&(!c||c.series==='マイコーデ');
  // マイコーデの名前：マイコーデ1、2…（いま入っている数の次）
  const nextMyName=()=>{const have=new Set(COORDS.filter(x=>x.series==='マイコーデ').map(x=>x.name));let n=have.size+1;while(have.has('マイコーデ'+n))n++;return 'マイコーデ'+n};
  if(isMy()&&!c&&!o.coord)o.coord=nextMyName();
  const missingOf=()=>{const t=tgt();return t?t.parts.filter(p=>!hasQr(p)).map(p=>p.part):[]};
  // ラベルが読めなかったときの予想：まちがえるより空のほうがよいので、答えが1つに決まるときだけ入れる
  const guessFill=()=>{if(item){o.qrs.forEach(q=>{if(!q.part)q.part=item.part||''});return}
    // ㉚ フレンドカードの＋（20a から 図鑑の しぼる「フレンドカードだけ」の＋）・カードのうらから：えらんでいない QR はぜんぶフレンドカードにしておく（えらびなおせる）。
    // 14a は「1つのときだけ」だったが、空のまま保存すると「そのほか」になり、フレンドカードにも カードのうらにも出なかった
    if(ctx.part){o.qrs.forEach(q=>{if(!q.part)q.part=ctx.part});return}
    const t=tgt(),used=o.qrs.map(q=>q.part).filter(Boolean),left=missingOf().filter(p=>!used.includes(p));
    const empty=o.qrs.filter(q=>!q.part&&(q.auto||q.photo));   // 写真のまま・画像のまま入れたものも、答えが1つなら入れる
    if(empty.length===1&&left.length===1)empty[0].part=left[0];
    else if(empty.length===1&&!left.length&&t&&!t.cardQrs.length&&t.key.indexOf(':')<0&&!used.includes('カード'))empty[0].part='カード'};
  let busy=false,cq='',reading=false,readStep='',qrImg=null;
  // 30a どのコーデのQR？の候補：文字を打つたびに シートぜんたいを作りなおすと、日本語の変換中の文字が こわれていた（「あ」→「なあああ」）。候補のところだけ 入れかえる
  const candHtml=()=>{const w=cq.trim();if(!w)return '';const cands=COORDS.filter(x=>!x.loose&&(x.name+x.chara+(x.key.indexOf(':')<0?x.key:'')).includes(w)).slice(0,30);
    return cands.length?`<div class="clist">${cands.map(x=>`<button class="citem" data-id="${esc(x.key)}" aria-pressed="${o.link===x.key}">${picTag(x,'')||'<span></span>'}<span>${esc(x.name)}<br><small style="color:var(--mute)">${esc(x.series)} ${esc(x.group)}・${esc(x.chara)}</small></span></button>`).join('')}</div>`:''};
  // 16a シートの中の知らせ（.ocrnote）：note＝{t,row}（row＝セーブカードの行 →［マイキャラで見る］）。noJs＝QR を読む部品（jsQR）がない →［もう一度］
  let note=null,noJs=false;
  // 入れかけの名前を o に写す（描きなおす前に。読みとりのあとや 部品の知らせで描きなおすときも、入れた名前を消さない）
  const keep=()=>{if(!alive())return;if($('anm'))o.name=$('anm').value;if($('aco'))o.coord=$('aco').value};
  // どこに追加するか（コーデ画面・アイテムから開いたとき）を見出しの下に
  const tgtBox=()=>{if(item){const a=hasArt(item)?art(item):'';return `<div class="addbox linked tgt"><span class="tgpic">${a?`<img src="${a}" alt="">`:''}</span><div><b>${esc(item.name||partLabel(item.part||''))}</b><p class="hint" style="margin:2px 0 0">${esc(partLabel(item.part||''))}</p></div></div>`}
    if(c)return `<div class="addbox linked tgt"><span class="tgpic">${picTag(c,'')}</span><div><b>${esc(nameOf(c)||c.name)}</b><p class="hint" style="margin:2px 0 0">${esc([c.series+' '+(c.group||''),c.chara].filter(Boolean).join('・'))}</p></div></div>`;
    return ''};
  // ㉚ 読みとり中にシートを閉じたら、読みおわっても開きなおさない（このシートがまだ開いているときだけ draw する）
  const tok='a'+Date.now().toString(36)+Math.random().toString(36).slice(2,6);
  const alive=()=>$('scrim').classList.contains('open')&&!!document.querySelector('#sheet [data-tok="'+tok+'"]');
  // 自動で読めなかったとき：画像のQRのところをタップして読む／写真のまま入れる
  let tap=null;
  const tapRect=()=>{if(!tap||tap.x==null)return null;const W=tap.im.naturalWidth,H=tap.im.naturalHeight,z=Math.min(W,H)*tap.f,x0=Math.max(0,Math.min(W-z,tap.x*W-z/2)),y0=Math.max(0,Math.min(H-z,tap.y*H-z/2));
    return {l:x0/W*100,t:y0/H*100,w:z/W*100,h:z/H*100}};
  const startTap=im=>{const W=im.naturalWidth,H=im.naturalHeight,sc=Math.min(1,900/Math.max(W,H)),cv=document.createElement('canvas');cv.width=Math.round(W*sc);cv.height=Math.round(H*sc);
    const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,cv.width,cv.height);g.drawImage(im,0,0,cv.width,cv.height);tap={im,url:cv.toDataURL('image/jpeg',0.82),x:null,y:null,f:0.4,crop:'',busy:false}};
  const needCh=()=>o.qrs.some(q=>q.part==='カード')||(!o.qrs.length&&!!o.thumb);
  // フレカ・フレコの「だれの？」：フレカはそのシリーズのキャラ、フレコはマイキャラ
  const whoOpts=q=>{const b=partBase(q.part);
    if(b==='フレコ')return {ttl:'だれのWebフレンドコード？',none:'えらばない',l:myCharas().map(x=>x.name).filter(Boolean)};
    if(b==='カード'){const sers=isMy()||!CHARA_BY[o.series]?['おねがいアイプリ','ひみつのアイプリ','アイプリバース']:[o.series];
      return {ttl:'だれのフレンドカード？',none:isMy()?'えらばない':'このカードのキャラ',l:[...new Set([...sers.flatMap(x=>CHARA_BY[x]||[]).map(baseChara),partWho(q.part)])].filter(Boolean)}}
    return null};
  const draw=()=>{
    const chs=CHARA_BY[o.series]||[];
    const linked=!c&&o.link&&COORD_BY[linkKey(o.link)];
    const t=tgt(),opts=isMy()?[...ALL_QP,'アイテム']:ALL_QP;
    const left=o.qrs.filter(q=>!q.part).length;
    const keepY=$('scrim').classList.contains('open')&&$('afile')?$('sheet').scrollTop:0;
    sheet(`<h3 data-tok="${tok}">${esc(ctx.title||'QR追加')}</h3>${tgtBox()}
      ${noJs||note?`<div class="ocrnote" role="status"><span>${esc(noJs?'いまはQRを読めません（電波を確認してください）':note.t)}</span>${noJs?`<button class="nbtn" id="anretry">${ic('undo')}もう一度</button>`:note.row?`<button class="nbtn" id="anchara">${ic('me')}マイキャラで見る</button>`:''}</div>`:''}
      ${tap?`<div class="tapbox">
        <p class="tapttl">${tap.busy?'読みとり中…':tap.crop?'読めませんでした':noJs?'QRのところをタップ → 写真のまま入れる':tap.miss?'自動で読めませんでした。QRのところをタップ':'QRのところをタップ'}</p>
        ${noJs?'':`<button class="wide pink" id="atclean" ${tap.busy?'disabled':''}>${ic('check')}QRをクリーニングして読む</button>`}
        <div class="tapimg"><img id="atapimg" src="${tap.url}" alt="えらんだ画像。QRのところをタップ">${(()=>{const R=tapRect();return R?`<span class="tapsel${tap.busy?' busy':''}" style="left:${R.l}%;top:${R.t}%;width:${R.w}%;height:${R.h}%"></span>`:''})()}</div>
        ${tap.crop?`<div class="tapres"><img src="${tap.crop}" alt="切りぬいた写真"><div><div class="opts"><button class="opt sm" id="atsm">せまく</button><button class="opt sm" id="atlg">ひろく</button></div></div></div>
          <button class="wide pink" id="atphoto">${ic('camera')}写真のまま入れる</button>`:''}
        <button class="x" id="atx" style="margin-top:6px">${o.qrs.length?'タップをやめる':'やめて、ほかの画像をえらぶ'}</button></div>`:''}
      ${o.qrs.length||tap?'':`<button class="wide pink pick">${ic('camera')}${reading?'読みとり中…<span id="areadstep"></span>':'スクショからQRを読む'}<input type="file" accept="image/&#42;" id="afile" ${reading?'disabled':''}></button>
        <button class="wide pick ghostpick">${ic('cards')}画像のまま入れる<input type="file" accept="image/&#42;" id="afileimg"></button>${c||item||isMy()?'':zbEntry()}`}
      ${o.qrs.length&&!item?`<h4>どのQR？</h4>`:''}
      ${o.qrs.map((q,i)=>`<div class="qpick">
        <div class="qloc">${q.loc?`<img src="${q.loc}" alt="画像の${esc(q.pos||'')}のQR">`:''}<span class="qno">${i+1}</span></div>
        <div><b class="qpos">${i+1}. ${esc(q.pos||'')}${q.pos?'の':''}QR</b>
        ${item?`<div style="font-size:13px;margin-top:4px">${esc(partLabel(q.part))}につけます</div>`:`${q.lab&&partBase(q.lab)==='フレコ'?`<div class="hint" style="margin:2px 0 4px">${esc(partWho(q.lab))}のWebフレンドコードと同じQR</div>`:''}<div class="opts" data-i="${i}">${[...opts,...(q.part&&!opts.includes(pRoot(partBase(q.part)))?[pRoot(partBase(q.part))]:[])].map(p=>`<button class="opt" data-v="${p}" aria-pressed="${pRoot(partBase(q.part))===p}">${partLabel(p)}</button>`).join('')}</div>
        ${q.part&&!['カード','フレコ'].includes(partBase(q.part))?`<div class="subnm"><small>よび名</small><input autocomplete="off" class="field sm" type="text" data-sub="${i}" value="${esc((String(q.part).match(/[（(](.*)[）)]$/)||[])[1]||'')}" placeholder="例：黒・金"></div>`:''}
        ${(()=>{const w=whoOpts(q);if(!w||(!w.l.length&&partBase(q.part)==='フレコ'))return '';const cur=partWho(q.part);
          return `<div class="who"><small>${esc(w.ttl)}</small><div class="opts" data-w="${i}">${[['',w.none],...w.l.map(x=>[x,x])].map(([v,l])=>`<button class="opt sm" data-v="${esc(v)}" aria-pressed="${cur===v}">${esc(l)}</button>`).join('')}</div></div>`})()}`}
        <button class="x" data-rm="${i}">このQRは入れない</button></div></div>`).join('')}
      ${o.qrs.length&&!tap?`${qrImg&&!item?`<button class="x" id="atagain" style="display:block;margin:2px auto 4px">読めなかったQRがある（画像をタップしてえらぶ）</button>`:''}<button class="wide pick ghostpick">${ic('camera')}${reading?'読みとり中…<span id="areadstep"></span>':'ほかの画像も読む'}<input type="file" accept="image/&#42;" id="afile" ${reading?'disabled':''}></button>`:''}
      ${needCh()?`<label class="chk"><input type="checkbox" id="ach2" ${o.ch?'checked':''}>フレンドカードに「チャンス」マークがある</label>`:''}
      ${!c&&!item&&!linked?`<div class="mytog"><button class="opt" id="amy" aria-pressed="${isMy()}">${isMy()?ic('check')+'マイコーデとして保存する':'じぶんで組み合わせた「マイコーデ」として保存'}</button></div>`:''}
      ${isMy()&&!c?`<h4>マイコーデの名前</h4><input autocomplete="off" class="field" type="text" id="aco" value="${esc(o.coord)}" placeholder="例：ゆずりの黒ドレス">
${ctx.chara?charaLock(ctx.chara):''}`:''}
      ${isMy()?'':c||item?'':linked?`<h4>つなげるコーデ</h4><div class="addbox linked">${picTag(linked,'')||'<span></span>'}<div><b>${esc(linked.name)}</b><p class="hint" style="margin:2px 0 0">${esc(linked.series)} ${esc(linked.group)}・${esc(linked.chara)}</p></div><button class="x" id="aunlink">かえる</button></div>`
        :`<h4>どのコーデのQR？</h4><input class="field" type="search" id="acq" placeholder="コーデ名・キャラ・番号でさがす" value="${esc(cq)}" autocomplete="off">
        <div id="acands">${candHtml()}</div>
        <h4>コーデの名前</h4><input autocomplete="off" class="field" type="text" id="aco" value="${esc(o.coord)}" placeholder="例：ラブエレメンツみゃむ">
        <h4>シリーズ</h4><div class="opts" id="aser">${ADD_SERIES.map(s=>`<button class="opt" data-v="${s}" aria-pressed="${o.series===s}">${s}</button>`).join('')}</div>
        <h4>キャラ</h4><div class="opts" id="ach">${[...new Set([...chs,...userCharas(),...(o.chara?[o.chara]:[])])].map(x=>`<button class="opt" data-v="${esc(x)}" aria-pressed="${o.chara===x}"><span class="dot" style="${cvar(x)}"></span>${esc(x)}</button>`).join('')}</div>
        <input autocomplete="off" class="field sm" type="text" id="achx" placeholder="ほかのキャラ（なまえを入れる）" style="margin-top:6px">`}
      ${item?'':`<details class="more" ${o.thumbFrom==='card'||(!o.qrs.length&&!c)?'open':''}><summary>くわしく</summary>
        ${qrImg&&o.qrs.length?`<label class="chk" style="background:var(--paper)"><input type="checkbox" id="alook" ${o.thumbFrom==='qr'?'checked':''}>この画像を、一覧とコーデ画面の絵にする</label>`:''}
        ${o.thumb&&o.thumbFrom==='card'?`<div class="addbox" style="margin-top:10px"><img src="${o.thumb}" alt="えらんだ絵" style="image-rendering:auto;object-fit:contain"><div><b>画像を入れました</b></div></div>`:''}
        <button class="wide pick" style="background:var(--paper);color:var(--ink)">${ic('cards')}${o.thumbFrom==='card'?'画像をえらびなおす':'カードの表・着画の写真をえらぶ'}<input type="file" accept="image/&#42;" id="afile2"></button>
        ${c||linked||isMy()?'':`<h4>入れる場所</h4><div class="opts" id="agrp">${ADD_GROUPS.map(g=>`<button class="opt" data-v="${g}" aria-pressed="${(o.group||'じぶんで追加')===g}">${g}</button>`).join('')}</div>`}
        <h4>よび名</h4><input autocomplete="off" class="field" type="text" id="anm" value="${esc(o.name)}" placeholder="空ならコーデの名前になります"></details>`}
      <div class="row"><button id="acc">やめる</button><button class="ok" id="aok" ${(o.qrs.length||o.thumb)&&!busy&&!reading?'':'disabled style="opacity:.4"'}>${busy?'保存中…':o.qrs.length>1?o.qrs.length+'こ保存':'保存'}</button></div>`,()=>{
      const addFound=(im,got,where)=>{
          let dup=0,add=0;const fresh=[];
          let saveHit=0,saveRow=null;
          got.forEach(g=>{if(o.qrs.some(q=>q.qr===g.qr))return;
            const mc=(S.added||[]).find(a=>isCharaRow(a)&&a.qr===g.qr);
            if(mc&&kindOf(mc)==='save'){saveHit++;saveRow=mc;return}
            if(!mc&&(S.added||[]).some(a=>a.qr===g.qr))dup++;
            // ㉚ フレンドカードの＋（図鑑の「フレンドカードだけ」）・カードのうらでは、Webフレンドコードと同じQRもフレンドカードとして入れる（マイキャラのフレカは同じQR）
            const asCard=!!mc&&partBase(ctx.part)==='カード';
            const q={qr:g.qr,part:mc?(asCard?'カード:':'フレコ:')+mc.name:'',auto:!mc,lab:mc?'フレコ:'+mc.name:'',loc:locThumb(im,g),pos:where||posWord(g)};o.qrs.push(q);fresh.push([q,g]);add++});
          if(item)o.qrs=o.qrs.slice(-1);
          // ㉚ 何も入らなかった（セーブカードと同じQRだけ・上と同じQRだけ）：わけをシートの中に出す（タップで読む画面へは行かない）
          if(!add){note=saveHit?{t:'これはセーブカードのQRです（マイキャラ「'+(saveRow.name||'マイキャラ')+'」）',row:saveRow}:{t:'このQRはもう上に入っています'};draw();return 0}
          note=saveHit?{t:(saveHit>1?saveHit+'こ':'1こ')+'はセーブカードなので外しました'}:null;
          if(isMy())fresh.forEach(([q])=>{if(!q.part)q.part='アイテム'});
          else guessFill();
          if(!o.photo)o.photo=photoDataUrl(im);
          // 「この画像を、一覧とコーデ画面の絵にする」は、さいしょはオフ（マイコーデだけは、ほかに絵がないのでオン）
          if(!qrImg)qrImg=im;if(!item&&!o.thumb&&isMy()){o.thumb=smallPic(im);o.thumbFrom=o.thumb?'qr':''}
          draw();toast(add>1?`QRを${add}こ読みとりました`:add?'QRを読みとりました':'同じQRがもう入っています');
          if(dup)setTimeout(()=>toast('前に追加したのと同じQRがまざっています'),1800);return add};
      // 画像を読む。自動で読めなければ タップで読む画面へ（部品がないときは「写真のまま入れる」）。わけはシートの中に
      const readIm=async(im,pre)=>{reading=true;readStep='';tap=null;note=null;if(!pre)draw();
        try{if(!im)im=await readImage(pre);await new Promise(r=>setTimeout(r,30));
          const ok=await ensureJsQR();noJs=!ok;
          let got=ok?await decodeAllPlus(im,(k,n)=>{readStep=k+'/'+n;const t=$('areadstep');if(t)t.textContent='（'+readStep+'）'}):[];
          if(item)got=got.slice(0,1);
          reading=false;readStep='';
          if(!alive())return;keep();
          if(!got.length){startTap(im);tap.miss=ok;draw();return}
          addFound(im,got);
        }catch(err){reading=false;readStep='';if(alive()){draw();toast('画像を開けませんでした')}}};
      if($('afile'))$('afile').onchange=e=>{const f=e.target.files[0];if(!f)return;keep();reading=true;readStep='';tap=null;note=null;draw();readIm(null,f)};
      // ［もう一度］：部品を読みこみなおす。読めたら、タップの画面の画像を もう一度 自動で読む
      if($('anretry'))$('anretry').onclick=async()=>{const b=$('anretry');b.disabled=true;const ok=await ensureJsQR();if(!alive())return;
        if(!ok){b.disabled=false;toast('まだ読めません。電波を確認してください');return}
        noJs=false;if(tap&&tap.im)readIm(tap.im);else draw()};
      if($('anchara'))$('anchara').onclick=()=>{const r=note&&note.row;closeSheet();const l=myCharas(),i=l.findIndex(x=>x.rows.includes(r));if(i>=0)openCharaQr(i,'save')};
      // タップで読む
      if($('atapimg'))$('atapimg').onclick=async e=>{if(!tap||tap.busy)return;const r=e.currentTarget.getBoundingClientRect();
        tap.x=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width));tap.y=Math.max(0,Math.min(1,(e.clientY-r.top)/r.height));tap.busy=true;tap.crop='';draw();
        let hit=null;try{const ok=await ensureJsQR();noJs=!ok;if(ok)hit=await decodeAt(tap.im,tap.x,tap.y)}catch(err){hit=null}   // ㉚ jsQR がなくても止まらず、切りぬきへ
        if(!tap||!alive())return;keep();tap.busy=false;
        if(hit){const im=tap.im;tap=null;if(item)o.qrs=[];const n=addFound(im,[hit],'タップしたところ');if(item)o.qrs=o.qrs.slice(-1);
          if(n)toast('読みとれました。きれいなQRに作りなおして入れます',2600);return}
        tap.crop=photoQrCrop(tap.im,tap.x,tap.y,tap.f);draw()};
      const reCrop=d=>{if(!tap||tap.x==null)return;tap.f=Math.max(0.15,Math.min(0.95,tap.f+d));tap.crop=photoQrCrop(tap.im,tap.x,tap.y,tap.f);draw()};
      if($('atsm'))$('atsm').onclick=()=>reCrop(-0.1);
      if($('atlg'))$('atlg').onclick=()=>reCrop(0.1);
      if($('atphoto'))$('atphoto').onclick=()=>{if(!tap||!tap.crop)return;keep();const im=tap.im;
        if(item)o.qrs=[];o.qrs.push({qr:'IMG:'+tap.crop,part:item?(item.part||''):'',auto:false,lab:'',loc:tap.crop,pos:'写真のまま',photo:true});
        if(!o.photo)o.photo=photoDataUrl(im);if(!qrImg)qrImg=im;tap=null;guessFill();draw();toast('写真のまま入れました'+(item?'':'。どのQRかをえらんでください'),2600)};
      if($('atx'))$('atx').onclick=()=>{tap=null;draw()};
      if($('atclean'))$('atclean').onclick=async()=>{if(!tap||tap.busy)return;const src=tap.im;tap.busy=true;draw();let got=[],used=null;
        if(await ensureJsQR())for(const b of [0,-30,30,-60]){const cl=await cleanImage(src,b);if(!cl)continue;try{got=await decodeAllPlus(cl,()=>{})}catch(e){got=[]}if(got.length){used=cl;break}}
        if(!tap||!alive())return;keep();tap.busy=false;
        if(got.length){tap=null;if(item){o.qrs=[];got=got.slice(0,1)}if(addFound(used,got))toast('クリーニングして読めました',2400);return}
        draw();toast('クリーニングしても読めませんでした。QRのところをタップするか、写真のまま入れてください',3600)};
      zbBindEntry();
      if($('afileimg'))$('afileimg').onchange=async e=>{const f=e.target.files[0];if(!f)return;keep();
        try{const im=await readImage(f),u=smallPic(im);if(!alive())return;if(!u){toast('この画像は大きすぎて入れられませんでした');return}
          if(item)o.qrs=[];o.qrs.push({qr:'IMG:'+u,part:item?(item.part||''):'',auto:false,lab:'',loc:u,pos:'画像のまま',photo:true});
          if(!o.photo)o.photo=photoDataUrl(im);if(!qrImg)qrImg=im;guessFill();draw();toast('画像のまま入れました')}catch(err){toast('画像を開けませんでした')}};
      if($('atagain'))$('atagain').onclick=()=>{if(qrImg){startTap(qrImg);draw();const el=document.querySelector('#sheet .tapbox');if(el)el.scrollIntoView({block:'start'})}};
      if($('afile2'))$('afile2').onchange=async e=>{const f=e.target.files[0];if(!f)return;keep();
        try{const im=await readImage(f);if(!alive())return;o.thumb=smallPic(im);o.thumbFrom=o.thumb?'card':'';if(!o.photo)o.photo=photoDataUrl(im);draw();
        }catch(err){toast('写真を開けませんでした')}};
      if($('alook'))$('alook').onchange=e=>{keep();if(e.target.checked){o.thumb=smallPic(qrImg);o.thumbFrom=o.thumb?'qr':''}else if(o.thumbFrom==='qr'){o.thumb='';o.thumbFrom=''}draw()};
      if($('ach2'))$('ach2').onchange=e=>{o.ch=e.target.checked};
      $('sheet').querySelectorAll('.qpick .opts[data-i]').forEach(g=>g.onclick=e=>{const b=e.target.closest('.opt');if(!b)return;keep();const q=o.qrs[+g.dataset.i];q.part=pRoot(partBase(q.part))===b.dataset.v?'':b.dataset.v;q.auto=false;q.lab='';draw()});
      $('sheet').querySelectorAll('[data-sub]').forEach(el=>el.onchange=()=>{const q=o.qrs[+el.dataset.sub];const v=el.value.trim().replace(/[（）()]/g,'');q.part=pRoot(q.part)+(v?'（'+v+'）':'')});
      $('sheet').querySelectorAll('.qpick .opts[data-w]').forEach(g=>g.onclick=e=>{const b=e.target.closest('.opt');if(!b)return;keep();const q=o.qrs[+g.dataset.w];q.part=partBase(q.part)+(b.dataset.v?':'+b.dataset.v:'');q.auto=false;draw()});
      $('sheet').querySelectorAll('[data-rm]').forEach(b=>b.onclick=()=>{keep();o.qrs.splice(+b.dataset.rm,1);note=null;if(!o.qrs.length&&o.thumbFrom==='qr'){o.thumb='';o.thumbFrom='';qrImg=null}draw()});
      if($('acq')){$('acq').oninput=e=>{cq=e.target.value;$('acands').innerHTML=candHtml()};bindClear($('acq'))}
      if($('acands'))$('acands').onclick=e=>{const b=e.target.closest('.citem');if(!b)return;keep();const x=COORD_BY[b.dataset.id];if(!x)return;
        if(o.link===x.key)o.link='';else{o.link=x.key;o.series=SER_OF[x.series]||'そのほか';if(!o.coord)o.coord=x.name;o.chara=baseChara(x.chara)}cq='';draw()};
      if($('aser'))$('aser').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;keep();o.series=b.dataset.v;draw()};
      if($('agrp'))$('agrp').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;keep();o.group=b.dataset.v==='じぶんで追加'?'':b.dataset.v;draw()};
      if($('achx'))$('achx').oninput=e=>{const v=e.target.value.trim();if(v){o.chara=v;$('sheet').querySelectorAll('#ach .opt').forEach(b=>b.setAttribute('aria-pressed','false'))}};
      if($('ach'))$('ach').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;keep();o.chara=o.chara===b.dataset.v?'':b.dataset.v;draw()};
      if(keepY)$('sheet').scrollTop=keepY;
      if($('amy'))$('amy').onclick=()=>{keep();if(isMy()){o.series=SER_OF[ctx.series]||'おねがいアイプリ';o.qrs.forEach(q=>{if(q.part==='アイテム'){q.part='';q.auto=true}});guessFill()}
        else{o.series='マイコーデ';o.link='';if(!o.coord.trim())o.coord=nextMyName();o.qrs.forEach(q=>{if(!q.part||q.auto)q.part=q.part||'アイテム'});if(qrImg&&o.thumbFrom!=='card'){o.thumb=smallPic(qrImg);o.thumbFrom=o.thumb?'qr':''}}draw()};
      if($('aunlink'))$('aunlink').onclick=()=>{keep();o.link='';cq=norm(o.coord||'');draw()};
      $('acc').onclick=closeSheet;
      $('aok').onclick=async()=>{if((!o.qrs.length&&!o.thumb)||busy||reading)return;keep();busy=true;draw();
        let saved=0;
        try{
        const t=tgt();
        let recs=o.qrs.length?o.qrs.map(q=>({qr:q.qr,part:q.part||ctx.part||'そのほか'})):[{qr:'',part:'カード'}];
        if(isMy()){const tot={},n={};recs.forEach(r=>tot[r.part]=(tot[r.part]||0)+1);recs=recs.map(r=>!['カード','フレコ'].includes(partBase(r.part))&&(tot[r.part]>1||r.part==='アイテム')?{...r,part:r.part+(n[r.part]=(n[r.part]||0)+1)}:r);if(!o.coord.trim())o.coord=nextMyName();o.group='マイコーデ';o.chara=recs.map(r=>partBase(r.part)==='フレコ'?partWho(r.part):'').find(Boolean)||String(ctx.chara||'')}
        // どこにもつなげずに名前もないときは、1回で入れたQRを1つのまとまりにする（2こ以上は日時の名前、1こはパーツの名前）。
        // ㉚ 名前は ほかと かさならないように「フレンドカード 2」のように番号をつける（同じ名前だと前のカードにまざって、ふえないように見えた）
        else if(!item&&!t&&!o.coord.trim()&&!o.name.trim()){const d=new Date();
          o.coord=uniqueMineName(recs.length>1?'ついか '+(d.getMonth()+1)+'/'+d.getDate()+' '+d.getHours()+':'+String(d.getMinutes()).padStart(2,'0'):partLabel(recs[0].part),o.series)}
        const base=(o.name.trim()||o.coord.trim()),coordName=o.coord.trim()||base;
        const usedLinks=new Set();
          for(let k=0;k<recs.length;k++){const r=recs[k];
            let link=o.link;
            if(item)link=item.id;
            else if(t)link=linkFor(t,r.part,usedLinks);   // 17a 番号なしのコーデは、キー（HX:）ではなく中のアイテムにつなぐ（番号の表で公式カードにつないでも、足した QR がついてくる）
            const nm=recs.length>1?(base?base+' ':'')+partLabel(r.part):(base||partLabel(r.part));
            const pay={series:o.series,name:nm,coord:coordName,part:r.part,chara:o.chara,link,qr:r.qr,photo:k===0?o.photo:'',thumb:k===0?o.thumb:'',
              group:c||o.link?'':o.group,ch:o.ch&&r.part==='カード'};
            const id=await gs('addQr',pay);saved++;
            S.added=[...(S.added||[]),{id,...pay,photo:'',created:Date.now()}];
          }
          let toChara=[];
          for(const r of recs){if(partBase(r.part)!=='フレコ'||!partWho(r.part))continue;const who=partWho(r.part);
            const mc=myCharas().find(x=>x.key===norm(who));if(mc&&mc.fc)continue;
            const pay={series:CHARA_SER,name:mc?mc.name:who,coord:'',part:'フレコ',chara:'',link:'',qr:r.qr,photo:'',thumb:mc?mc.thumb:'',group:'',ch:false};
            try{const id=await gs('addQr',pay);S.added=[...(S.added||[]),{...pay,id,created:Date.now()}];toChara.push(pay.name)}catch(e){}}
          if(ctx.replaceId&&saved){const pr=(S.added||[]).find(a=>itemPicOf(a)===ctx.replaceId);   // 43a アイテムの絵は 新しい QR に つけかえる
            if(pr)try{const link='mine:'+S.added[S.added.length-1].id;await gs('addQr',{...pr,link});pr.link=link}catch(e){}}
          if(ctx.replaceId&&saved)setTrash([ctx.replaceId],[]);   // 18a QR変更・撮り直し：前の QR はごみ箱へ（もどせる）
          cacheAdded();build();closeSheet();
          if(!c&&!item){const lastId=S.added[S.added.length-1].id;const at=COORDS.find(x=>qrs(x).some(q=>q.addId===lastId)||x.addCard===lastId);
            if(at){if(at.series==='マイコーデ')mcShow(at);shown=[at];openView(0);U.revealKey=at.key}}
          toast((recs.length>1?`QRを${saved}こ保存しました`:'保存しました')+(toChara.length?`。${toChara.join('・')}のWebフレンドコードはマイキャラにも入れました`:''));refresh();
        }catch(err){console.error(err);logErr('save',err&&err.message||err,'QRの保存 '+saved+'こ目のあと');busy=false;if(saved){build();refresh()}draw();toast(saved?`${saved}こまで保存できました。のこりは電波を確認して、もう一度ためしてください`:'保存できませんでした。電波を確認して、もう一度ためしてください')}};
    })};
  draw();
  // 16a 部品（jsQR）がないことは、画像をえらぶ前に知らせる
  ensureJsQR().then(ok=>{if(!ok&&!noJs&&alive()){keep();noJs=true;draw()}});
}
