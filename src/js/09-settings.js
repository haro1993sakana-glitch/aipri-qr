// ==== src/js/09-settings.js：ひょうじの設定（よこの数・名前）・書き出し ====
// 11c ひょうじの設定（この端末だけ）：よこの数 3・4・5（きめていないときは 4、広い画面は 5）、カードの名前（さいしょは 非表示）
// 42a カードの名前は 場所ごと（お気に入り・図鑑・Web）に aipri5-nm-場所。まだ えらんでいない場所は 前の 1つだけの設定（aipri5-title）のまま。コーデのタブは いつも出す（27a）
const COLS_ALL=[3,4,5,6,7,8,9,10];
function viewCols(){const c=+ls.get('aipri5-cols',0);return COLS_ALL.includes(c)?c:0}
const curCols=()=>viewCols()||(innerWidth>=640?5:4);
const NM_PLACES=[['fav','お気に入り'],['dex','図鑑'],['web','Web']];
const nmOn=p=>p==='mix'||!!ls.get('aipri5-nm-'+p,ls.get('aipri5-title',false));
const nmPlace=()=>U.tab==='fav'?'fav':U.tab==='mix'?'mix':U.tab==='coords'&&U.ser==='マイキャラ'?'web':'dex';
function applyNm(){document.body.classList.toggle('notitle',!nmOn(nmPlace()))}   // renderMain からも よぶ（タブを かえたとき）
function applyView(){const b=document.body,c=viewCols();COLS_ALL.forEach(n=>b.classList.remove('cols-'+n));if(c)b.classList.add('cols-'+c);b.classList.toggle('dense',curCols()>=6);applyNm()}
function openSettings(){
  const draw=()=>{const c=curCols();
    sheet(`<h3>ひょうじの設定</h3>
      <div class="setrow wrap"><div><b>よこにならべる数</b><small>一覧・お気に入り・マイコーデ</small></div><div class="segs" id="setcols">${COLS_ALL.map(n=>`<button data-n="${n}" aria-pressed="${n===c}">${n}</button>`).join('')}</div></div>
      <div class="setnm" id="settitle"><div class="setrow"><div><b>カードの名前</b><small>絵の下の名前。コーデのタブは いつも表示</small></div></div>${NM_PLACES.map(([p,l])=>{const t=nmOn(p);return `<div class="setrow"><span>${l}</span><div class="segs" data-p="${p}" role="group" aria-label="${l}の カードの名前"><button data-v="1" aria-pressed="${t}">表示</button><button data-v="0" aria-pressed="${!t}">非表示</button></div></div>`}).join('')}</div>
      <p class="hint" style="margin:10px 2px">この端末だけの設定です。</p>
      <div class="setrow"><div><b>記録のバックアップ</b><small>お気に入り・タグ・自分で入れたQR・ごみ箱などを JSON でほぞん${DB.v===2?'（4シート）':''}</small></div><button class="fbtn" id="setexp">${ic('down')}ほぞん</button></div>
      <div class="row"><button id="setc">とじる</button></div>`,()=>{
      $('setexp').onclick=exportJson;
      $('setcols').onclick=e=>{const b=e.target.closest('button');if(!b)return;ls.set('aipri5-cols',+b.dataset.n);applyView();draw()};
      $('settitle').onclick=e=>{const b=e.target.closest('button');if(!b)return;ls.set('aipri5-nm-'+b.parentNode.dataset.p,b.dataset.v==='1');applyNm();draw()};
      $('setc').onclick=closeSheet})};
  draw()}
// 13a：記録をまるごと JSON でこの端末にほぞん（v2 のときはサーバーの4シートもいっしょに）
async function exportJson(){
  const out={app:'aipri-qr',ver:APP_VER,exported:new Date().toISOString(),store:DB.v===2?'v2':'v1',
    state:{items:S.items,lists:S.lists,counts:S.counts,memos:S.memos,added:S.added,trashRows:S.trashRows||[],trash:S.trash||{}}};
  if(DB.v===2){toast('サーバーの記録を読んでいます…');try{out.server=await gs('exportAll')}catch(e){out.serverError=String(e&&e.message||e)}}
  const name='aipri-qr-backup-'+new Date().toISOString().slice(0,10)+'.json';
  try{const u=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download=name;document.body.appendChild(a);a.click();
    setTimeout(()=>{URL.revokeObjectURL(u);a.remove()},1500);window.__lastExport=out;toast('バックアップをほぞんしました')}
  catch(e){toast('ほぞんできませんでした')}
}
applyView();$('gear').onclick=openSettings;
