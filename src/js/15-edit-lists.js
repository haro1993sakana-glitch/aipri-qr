// ==== src/js/15-edit-lists.js：イベント・タグ・名前の編集・タグの一覧（renderTags）・ならびかえ・しぼりこみの画面 ====
function pickEvent(l){
  const evs=[...new Set(['クリスマス','ハロウィン','バレンタイン','おしょうがつ','なつ',...Object.values(S.items).map(v=>v.ev).filter(Boolean)])];
  sheet(`<h3>イベントでまとめる<br><span class="hint" style="font-weight:700">えらんだ ${l.length}こ</span></h3><div class="opts" id="evo">${evs.map(e=>`<button class="opt" data-v="${esc(e)}">${esc(e)}</button>`).join('')}<button class="opt" data-v="">イベントを外す</button></div>
    <input autocomplete="off" class="field" type="text" id="evn" placeholder="ほかのイベント名" style="margin-top:8px"><div class="row"><button id="evc">とじる</button><button class="ok" id="evok">この名前にする</button></div>`,()=>{
    const set=e=>{l.forEach(c=>setState(c.key,{...st(c.key),ev:e||undefined},true));closeSheet();refresh();toast(e?`${l.length}こを「${e}」にまとめました`:'イベントを外しました')};
    $('evo').onclick=e=>{const b=e.target.closest('.opt');if(b)set(b.dataset.v)};$('evc').onclick=closeSheet;$('evok').onclick=()=>{const v=$('evn').value.trim().replace(/[:：]/g,'');if(v)set(v)}});
}
function editTagsMany(l){
  let sel=[];
  const draw=()=>{const all=[...new Set([...allTags(),...sel])].filter(t=>!sysTag(t));
    sheet(`<h3>タグをつける・外す<br><span class="hint" style="font-weight:700">えらんだ ${l.length}こ</span></h3>${all.length?`<div class="opts" id="tgo">${all.map(t=>{const n=l.filter(c=>cstate(c).tags.includes(t)).length;
        return `<button class="opt" data-t="${esc(t)}" aria-pressed="${sel.includes(t)}">#${esc(t)}${n?`<small class="tgn">${n===l.length?'ぜんぶ':n+'こ'}</small>`:''}</button>`}).join('')}</div>`:'<p class="hint">まだタグがありません。下で作ってください。</p>'}
      <h4>新しいタグ</h4><div class="inline"><input autocomplete="off" class="field" type="text" id="tgi" placeholder="例：ゆずのお気に入り" aria-label="新しいタグ"><button id="tga">追加</button></div>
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
  const draw=()=>sheet(`<h3>名前・キャラをなおす</h3><input autocomplete="off" class="field" type="text" id="nmi" value="${esc(nameOf(c))}" aria-label="名前">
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
      <h4>新しいタグ</h4><div class="inline"><input autocomplete="off" class="field" type="text" id="tgi" placeholder="例：ゆずのお気に入り" aria-label="新しいタグ"><button id="tga">追加</button></div>
      <div class="row"><button id="tgc">やめる</button><button class="ok" id="tgs">保存する</button></div>`,()=>{
      if($('tgo'))$('tgo').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;const t=b.dataset.t;sel=sel.includes(t)?sel.filter(x=>x!==t):[...sel,t];draw()};
      const add=()=>{const v=$('tgi').value.trim().replace(/^#/,'');if(v&&!sel.includes(v))sel.push(v);draw()};
      $('tga').onclick=add;$('tgi').onkeydown=e=>{if(e.key==='Enter')add()};
      $('tgc').onclick=closeSheet;
      $('tgs').onclick=()=>{setC(c,{tags:[...sel.filter(t=>!sysTag(t)),...keepSys]});closeSheet();toast('タグを保存しました')};
    })};
  draw();
}
// 18a 下のメニューの「タグ」：つけたタグの一覧。おすと、そのタグのカードの一覧へ（図鑑・すべて）
function goTag(t){U.tab='coords';U.ser='すべて';ls.set('aipri4-ser',U.ser);serChanged();U.grp='__all';U.q='';clearF(U.f);U.f.tag=[t];scrollTo(0,0);refresh()}
function renderTags(el){const n={};COORDS.forEach(c=>cstate(c).tags.filter(t=>!sysTag(t)).forEach(t=>n[t]=(n[t]||0)+1));
  const l=Object.keys(n).sort((a,b)=>n[b]-n[a]||a.localeCompare(b,'ja'));
  el.innerHTML=l.length?`<div class="tagtab"><p class="hint">おすと、そのタグのカードを出します</p><div class="tagl">${l.map(t=>`<button class="tagt" data-tt="${esc(t)}">#${esc(t)}<small>${n[t]}</small></button>`).join('')}</div></div>`
    :`<div class="empty"><b>タグはまだありません</b>コーデの画面の「＋タグ」でつけられます。</div>`;
  el.querySelectorAll('[data-tt]').forEach(b=>b.onclick=()=>goTag(b.dataset.tt))}
function openSort(){
  sheet(`<h3>ならべかえ</h3><div class="opts" id="so">${SORTS.map(([v,l])=>`<button class="opt" data-v="${v}" aria-pressed="${U.sort===v}">${l}</button>`).join('')}</div>
    <p class="hint">だんごとのまとまりはそのままで、その中を並べかえます。</p>`,()=>{
    $('so').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;U.sort=b.dataset.v;ls.set('aipri4-sort',U.sort);closeSheet();scrollTo(0,0);refresh()}});
}
function openFilter(){
  const f=JSON.parse(JSON.stringify(U.f)),pool=poolOf(U.ser);f.rare=f.rare||[];f.fc=!!f.fc;
  const draw=()=>{const tags=allTags().filter(t=>!sysTag(t));
    const rs=RARE_ORDER.filter(r=>pool.some(c=>rareLabel(c)===r));
    const chs=[...new Set(pool.map(c=>charaKey(c.chara)))];const ch=[...CHARAS.filter(x=>chs.includes(x)),...(chs.includes('そのほか')?['そのほか']:[])];
    const at=ATTR_ORDER.filter(a=>pool.some(c=>c.attr===a));
    const grp=(k,vals,lab=v=>v)=>`<div class="opts" data-k="${k}">${vals.map(v=>`<button class="opt" data-v="${esc(v)}" aria-pressed="${f[k].includes(v)}">${k==='chara'?`<span class="dot" style="${cvar(v)}"></span>`:''}${esc(lab(v))}</button>`).join('')}</div>`;
    const one=(id,vals,cur)=>`<div class="opts" id="${id}">${vals.map(([v,l])=>`<button class="opt" data-v="${v}" aria-pressed="${cur===v}">${l}</button>`).join('')}</div>`;
    sheet(`<h3>しぼりこみ</h3>
      ${f.fc||pool.some(isFriendCard)?`<h4>カードのしゅるい</h4><div class="opts"><button class="opt" id="ffc" aria-pressed="${f.fc}">${ic('idcard')}フレンドカードだけ</button></div>`:''}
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
      if($('ffc'))$('ffc').onclick=()=>{f.fc=!f.fc;draw()};   // 20a 前の下のメニュー「フレンドカード」は ここへ
      $('fcl').onclick=()=>{clearF(f);draw()};
      $('fok').onclick=()=>{const was=U.f.chance;U.f=f;if(was&&!f.chance){U.f.chance=true;chanceOff()}closeSheet();scrollTo(0,0);refresh()};
    })};
  draw();
}

