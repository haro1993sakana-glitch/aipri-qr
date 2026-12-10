// ==== src/js/15-edit-lists.js：イベント・タグ・名前・リストの編集・ならびかえ・しぼりこみの画面 ====
function pickEvent(l){
  const evs=[...new Set(['クリスマス','ハロウィン','バレンタイン','おしょうがつ','なつ',...Object.values(S.items).map(v=>v.ev).filter(Boolean)])];
  sheet(`<h3>イベントでまとめる<br><span class="hint" style="font-weight:700">えらんだ ${l.length}こ</span></h3><div class="opts" id="evo">${evs.map(e=>`<button class="opt" data-v="${esc(e)}">${esc(e)}</button>`).join('')}<button class="opt" data-v="">イベントを外す</button></div>
    <input class="field" type="text" id="evn" placeholder="ほかのイベント名" style="margin-top:8px"><div class="row"><button id="evc">とじる</button><button class="ok" id="evok">この名前にする</button></div>`,()=>{
    const set=e=>{l.forEach(c=>setState(c.key,{...st(c.key),ev:e||undefined},true));closeSheet();refresh();toast(e?`${l.length}こを「${e}」にまとめました`:'イベントを外しました')};
    $('evo').onclick=e=>{const b=e.target.closest('.opt');if(b)set(b.dataset.v)};$('evc').onclick=closeSheet;$('evok').onclick=()=>{const v=$('evn').value.trim().replace(/[:：]/g,'');if(v)set(v)}});
}
function pickListsMany(l){
  const rows=Object.entries(S.lists).sort((a,b)=>(a[1].created||0)-(b[1].created||0));
  sheet(`<h3>リストに入れる・外す<br><span class="hint" style="font-weight:700">えらんだ ${l.length}こ</span></h3>${rows.map(([id,ls])=>{const n=l.filter(c=>inList(ls,c)).length,on=n===l.length;
      return `<button class="chk" data-id="${esc(id)}" aria-pressed="${on}"><span class="bx">${on?ic('check'):n?'<i class="part"></i>':''}</span>${esc(ls.name)}<small>${on?'ぜんぶ入っています':n?n+'こ入っています':listCoords(ls).length+'こ'}</small></button>`}).join('')}
    <button class="ghost" id="pln">${ic('plus')}新しいリストをつくって入れる</button>
    <p class="hint" style="margin:8px 2px 0">おすと、えらんだものをまとめて入れます。ぜんぶ入っているリストをおすと、まとめて外します。</p>
    <div class="row"><button class="ok" id="plc">とじる</button></div>`,()=>{
    $('sheet').querySelectorAll('.chk').forEach(b=>b.onclick=()=>{const id=b.dataset.id,ls=S.lists[id],items=ls.items||[],al=l.every(c=>inList(ls,c));
      setList(id,{...ls,items:al?items.filter(x=>!l.includes(coordOf(x))):[...items,...l.filter(c=>!inList(ls,c)).map(c=>c.key)]});
      toast(al?`「${ls.name}」から外しました`:`「${ls.name}」に入れました`);pickListsMany(l)});
    $('pln').onclick=()=>newList(l);$('plc').onclick=closeSheet;
  });
}
function editTagsMany(l){
  let sel=[];
  const draw=()=>{const all=[...new Set([...allTags(),...sel])].filter(t=>!sysTag(t));
    sheet(`<h3>タグをつける・外す<br><span class="hint" style="font-weight:700">えらんだ ${l.length}こ</span></h3>${all.length?`<div class="opts" id="tgo">${all.map(t=>{const n=l.filter(c=>cstate(c).tags.includes(t)).length;
        return `<button class="opt" data-t="${esc(t)}" aria-pressed="${sel.includes(t)}">#${esc(t)}${n?`<small class="tgn">${n===l.length?'ぜんぶ':n+'こ'}</small>`:''}</button>`}).join('')}</div>`:'<p class="hint">まだタグがありません。下で作ってください。</p>'}
      <h4>新しいタグ</h4><div class="inline"><input class="field" type="text" id="tgi" placeholder="例：ゆずのお気に入り" aria-label="新しいタグ"><button id="tga">追加</button></div>
      <p class="hint" style="margin:10px 2px 0">タグをえらんでから、「つける」か「外す」をおしてください。</p>
      <div class="row"><button class="danger" id="tgr" ${sel.length?'':'disabled'}>外す</button><button class="ok" id="tgs" ${sel.length?'':'disabled'}>つける</button></div>`,()=>{
      if($('tgo'))$('tgo').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;const t=b.dataset.t;sel=sel.includes(t)?sel.filter(x=>x!==t):[...sel,t];draw()};
      const add=()=>{const v=$('tgi').value.trim().replace(/^#/,'');if(v&&!sel.includes(v))sel.push(v);draw()};
      $('tga').onclick=add;$('tgi').onkeydown=e=>{if(e.key==='Enter')add()};
      const apply=on=>{l.forEach(c=>{const cur=cstate(c).tags,nx=on?[...new Set([...cur,...sel])]:cur.filter(t=>!sel.includes(t));
          const mem=qrs(c).some(x=>x.id!==c.key&&(st(x.id).tags||[]).length);if(!mem&&JSON.stringify(nx)===JSON.stringify(st(c.key).tags||[]))return;
          setState(c.key,{...st(c.key),tags:nx},true);qrs(c).forEach(x=>{if(x.id!==c.key&&(st(x.id).tags||[]).length)setState(x.id,{tags:[]},true)})});
        closeSheet();refresh();toast(on?`${l.length}こに #${sel.join(' #')} をつけました`:`${l.length}こから #${sel.join(' #')} を外しました`)};
      $('tgs').onclick=()=>apply(true);$('tgr').onclick=()=>apply(false);
    })};
  draw();
}
$('scrim').onclick=e=>{if(e.target===$('scrim'))closeSheet()};

function editName(c){
  const orig=c.chara0!==undefined?c.chara0:(c.chara||'');let ch=c.chara||'';
  const mine=c.series==='マイコーデ'?myCharaNames():[];
  const list=[...new Set([...mine,...CHARAS,...(ch&&!CHARAS.includes(baseChara(ch))?[ch]:[])])];
  const draw=()=>sheet(`<h3>名前・キャラをなおす</h3><input class="field" type="text" id="nmi" value="${esc(nameOf(c))}" aria-label="名前">
    ${c.name?`<p class="hint">もとの名前：${esc(c.name)}</p>`:''}
    <h4>キャラ</h4><div class="opts" id="nch">${list.map(x=>`<button class="opt" data-v="${esc(x)}" aria-pressed="${baseChara(ch)===baseChara(x)}">${mine.includes(x)?ic('me'):`<span class="dot" style="${cvar(x)}"></span>`}${esc(x)}</button>`).join('')}
      <button class="opt" data-v="" aria-pressed="${!ch}">キャラなし</button></div>
    ${orig?`<p class="hint">もとのキャラ：${esc(orig)}</p>`:''}
    <div class="row">${(st(c.key).name||charaTagOf(c))?'<button id="nmr">ぜんぶもとにもどす</button>':'<button id="nmc">やめる</button>'}<button class="ok" id="nms">保存する</button></div>`,()=>{
    $('nch').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;const v=$('nmi').value;ch=b.dataset.v;draw();$('nmi').value=v};
    if($('nmc'))$('nmc').onclick=closeSheet;
    const charaOv=cv=>cv===orig?undefined:cv;
    $('nms').onclick=()=>{const v=$('nmi').value.trim();setC(c,{name:v&&v!==c.name?v:undefined,chara:charaOv(ch)});closeSheet();toast('保存しました')};
    if($('nmr'))$('nmr').onclick=()=>{setC(c,{name:undefined,chara:undefined});closeSheet();toast('もとにもどしました')};
  });
  draw();
}
function editTags(c){
  const keepSys=cstate(c).tags.filter(sysTag);let sel=cstate(c).tags.filter(t=>!sysTag(t));
  const draw=()=>{const all=[...new Set([...allTags(),...sel])].filter(t=>!sysTag(t));
    sheet(`<h3>タグをつける</h3>${all.length?`<div class="opts" id="tgo">${all.map(t=>`<button class="opt" data-t="${esc(t)}" aria-pressed="${sel.includes(t)}">#${esc(t)}</button>`).join('')}</div>`:'<p class="hint">まだタグがありません。下で作ってください。</p>'}
      <h4>新しいタグ</h4><div class="inline"><input class="field" type="text" id="tgi" placeholder="例：ゆずのお気に入り" aria-label="新しいタグ"><button id="tga">追加</button></div>
      <div class="row"><button id="tgc">やめる</button><button class="ok" id="tgs">保存する</button></div>`,()=>{
      if($('tgo'))$('tgo').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;const t=b.dataset.t;sel=sel.includes(t)?sel.filter(x=>x!==t):[...sel,t];draw()};
      const add=()=>{const v=$('tgi').value.trim().replace(/^#/,'');if(v&&!sel.includes(v))sel.push(v);draw()};
      $('tga').onclick=add;$('tgi').onkeydown=e=>{if(e.key==='Enter')add()};
      $('tgc').onclick=closeSheet;
      $('tgs').onclick=()=>{setC(c,{tags:[...sel.filter(t=>!sysTag(t)),...keepSys]});closeSheet();toast('タグを保存しました')};
    })};
  draw();
}
const newId=()=>'l'+Date.now().toString(36)+Math.random().toString(36).slice(2,6);
function newList(addC){
  sheet(`<h3>新しいリスト</h3><input class="field" type="text" id="lni" placeholder="例：今日やる" aria-label="リストの名前">
    <div class="row"><button id="lnc">やめる</button><button class="ok" id="lns">つくる</button></div>`,()=>{
    $('lni').focus();$('lnc').onclick=closeSheet;
    const keys=Array.isArray(addC)?addC.map(c=>c.key):addC?[addC.key]:[];
    const go=()=>{const v=$('lni').value.trim();if(!v)return;setList(newId(),{name:v,items:keys,created:Date.now()});closeSheet();toast(keys.length?`「${v}」に${keys.length>1?keys.length+'こ':''}入れました`:`「${v}」をつくりました`)};
    $('lns').onclick=go;$('lni').onkeydown=e=>{if(e.key==='Enter')go()};
  });
}
const inList=(l,c)=>(l.items||[]).some(id=>coordOf(id)===c);
function pickLists(c){
  const rows=Object.entries(S.lists).sort((a,b)=>(a[1].created||0)-(b[1].created||0));
  sheet(`<h3>リストに入れる</h3>${rows.map(([id,l])=>{const on=inList(l,c);
      return `<button class="chk" data-id="${esc(id)}" aria-pressed="${on}"><span class="bx">${on?ic('check'):''}</span>${esc(l.name)}<small>${listCoords(l).length}こ</small></button>`}).join('')}
    <button class="ghost" id="pln">${ic('plus')}新しいリストに入れる</button>
    <div class="row"><button class="ok" id="plc">とじる</button></div>`,()=>{
    $('sheet').querySelectorAll('.chk').forEach(b=>b.onclick=()=>{const id=b.dataset.id,l=S.lists[id],items=l.items||[];
      setList(id,{...l,items:inList(l,c)?items.filter(x=>coordOf(x)!==c):[...items,c.key]});pickLists(c)});
    $('pln').onclick=()=>newList(c);$('plc').onclick=closeSheet;
  });
}
function editList(id){
  const l=S.lists[id];
  sheet(`<h3>リストを編集</h3><input class="field" type="text" id="eli" value="${esc(l.name)}" aria-label="リストの名前">
    <p class="hint">中身を外すときは、コーデの画面で「リスト」を押してチェックを外してください。</p>
    <div class="row"><button class="danger" id="eld">リストを消す</button><button class="ok" id="els">保存する</button></div>`,()=>{
    $('els').onclick=()=>{const v=$('eli').value.trim();if(v)setList(id,{...l,name:v});closeSheet()};
    $('eld').onclick=()=>sheet(`<h3>「${esc(l.name)}」を消しますか？</h3><p class="hint">リストだけが消えます。中のコーデや記録はそのまま残ります。</p>
      <div class="row"><button id="eln">やめる</button><button class="ok danger" id="ely">消す</button></div>`,()=>{
      $('eln').onclick=closeSheet;$('ely').onclick=()=>{U.openList=null;setList(id,null);closeSheet();toast('リストを消しました')}});
  });
}
function openSort(){
  sheet(`<h3>ならべかえ</h3><div class="opts" id="so">${SORTS.map(([v,l])=>`<button class="opt" data-v="${v}" aria-pressed="${U.sort===v}">${l}</button>`).join('')}</div>
    <p class="hint">だんごとのまとまりはそのままで、その中を並べかえます。</p>`,()=>{
    $('so').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;U.sort=b.dataset.v;ls.set('aipri4-sort',U.sort);closeSheet();scrollTo(0,0);refresh()}});
}
function openFilter(){
  const f=JSON.parse(JSON.stringify(U.f)),pool=poolOf(U.ser);f.rare=f.rare||[];
  const draw=()=>{const tags=allTags().filter(t=>!sysTag(t));
    const rs=RARE_ORDER.filter(r=>pool.some(c=>rareLabel(c)===r));
    const chs=[...new Set(pool.map(c=>charaKey(c.chara)))];const ch=[...CHARAS.filter(x=>chs.includes(x)),...(chs.includes('そのほか')?['そのほか']:[])];
    const at=ATTR_ORDER.filter(a=>pool.some(c=>c.attr===a));
    const grp=(k,vals,lab=v=>v)=>`<div class="opts" data-k="${k}">${vals.map(v=>`<button class="opt" data-v="${esc(v)}" aria-pressed="${f[k].includes(v)}">${k==='chara'?`<span class="dot" style="${cvar(v)}"></span>`:''}${esc(lab(v))}</button>`).join('')}</div>`;
    const one=(id,vals,cur)=>`<div class="opts" id="${id}">${vals.map(([v,l])=>`<button class="opt" data-v="${v}" aria-pressed="${cur===v}">${l}</button>`).join('')}</div>`;
    sheet(`<h3>しぼりこみ</h3>
      ${pool.some(c=>c.ownIds.length)?`<h4>もってる？</h4>${one('fo',[['','ぜんぶ'],['own','もってる'],['not','もってない']],f.own)}`:''}
      ${ch.length?`<h4>キャラ</h4>${grp('chara',ch)}`:''}
      ${at.length?`<h4>属性</h4>${grp('attr',at)}`:''}
      ${rs.length?`<h4>レアリティ</h4>${grp('rare',rs)}`:''}
      ${pool.some(c=>isCh(c)||canCh(c))?`<h4>チャンス</h4><div class="opts"><button class="opt" id="fch" aria-pressed="${f.chance}">チャンスのコーデだけ</button></div>`:''}
      <h4>QR</h4>${one('fqr',[['','ぜんぶ'],['has','QRあり'],['no','QRまだ']],f.qr)}
      <h4>タグ</h4>${tags.length?grp('tag',tags,v=>'#'+v):'<p class="hint">コーデの画面で「タグ」をつけると、ここで選べるようになります。</p>'}
      ${allSongs().length?`<h4>曲から探す</h4><div class="opts" data-k="tag">${allSongs().map(v=>`<button class="opt" data-v="${esc('曲:'+v)}" aria-pressed="${f.tag.includes('曲:'+v)}">♪${esc(v)}</button>`).join('')}</div>`:''}
      ${pool.some(c=>evOf(c))?`<h4>イベント</h4><div class="opts" data-k="tag">${[...new Set(pool.map(evOf).filter(Boolean))].map(v=>`<button class="opt" data-v="${esc('イベント:'+v)}" aria-pressed="${f.tag.includes('イベント:'+v)}">${esc(v)}</button>`).join('')}</div>`:''}

      <div class="row"><button id="fcl">クリア</button><button class="ok" id="fok">この条件で見る</button></div>`,()=>{
      $('sheet').querySelectorAll('.opts[data-k]').forEach(g=>g.onclick=e=>{const b=e.target.closest('.opt');if(!b)return;const k=g.dataset.k,v=b.dataset.v;
        f[k]=f[k].includes(v)?f[k].filter(x=>x!==v):[...f[k],v];draw()});
      const pick=(id,k)=>{if($(id))$(id).onclick=e=>{const b=e.target.closest('.opt');if(!b)return;f[k]=b.dataset.v;draw()}};
      pick('fo','own');pick('fqr','qr');
      if($('fch'))$('fch').onclick=()=>{f.chance=!f.chance;draw()};
      $('fcl').onclick=()=>{Object.assign(f,{chara:[],attr:[],tag:[],rare:[],state:'',chance:false,qr:'',own:''});draw()};
      $('fok').onclick=()=>{const was=U.f.chance;U.f=f;if(was&&!f.chance){U.f.chance=true;chanceOff()}closeSheet();scrollTo(0,0);refresh()};
    })};
  draw();
}

