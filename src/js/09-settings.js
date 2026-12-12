// ==== src/js/09-settings.js：ひょうじの設定（よこの数・名前）・書き出し ====
// 11c ひょうじの設定（この端末だけ）：よこの数 3・4・5（きめていないときは 4、広い画面は 5）、カードの名前（さいしょは かくす）
const COLS_ALL=[3,4,5,6,7,8,9,10];
function viewCols(){const c=+ls.get('aipri5-cols',0);return COLS_ALL.includes(c)?c:0}
const curCols=()=>viewCols()||(innerWidth>=640?5:4);
function applyView(){const b=document.body,c=viewCols();COLS_ALL.forEach(n=>b.classList.remove('cols-'+n));if(c)b.classList.add('cols-'+c);b.classList.toggle('dense',curCols()>=6);b.classList.toggle('notitle',!ls.get('aipri5-title',false))}
function openSettings(){
  const draw=()=>{const c=curCols(),t=!!ls.get('aipri5-title',false);
    sheet(`<h3>ひょうじの設定</h3>
      <div class="setrow wrap"><div><b>よこにならべる数</b><small>一覧・お気に入り・マイコーデ</small></div><div class="segs" id="setcols">${COLS_ALL.map(n=>`<button data-n="${n}" aria-pressed="${n===c}">${n}</button>`).join('')}</div></div>
      <div class="setrow"><div><b>カードの名前</b><small>絵の下にコーデ名を出す（マイキャラの コーデは いつも出す）</small></div><div class="segs" id="settitle"><button data-v="0" aria-pressed="${!t}">かくす</button><button data-v="1" aria-pressed="${t}">出す</button></div></div>
      <p class="hint" style="margin:10px 2px">この端末だけの設定です。</p>
      <div class="setrow"><div><b>記録のバックアップ</b><small>お気に入り・タグ・自分で入れたQR・ごみ箱などを JSON でほぞん${DB.v===2?'（4シート）':''}</small></div><button class="fbtn" id="setexp">${ic('down')}ほぞん</button></div>
      <div class="row"><button id="setc">とじる</button></div>`,()=>{
      $('setexp').onclick=exportJson;
      $('setcols').onclick=e=>{const b=e.target.closest('button');if(!b)return;ls.set('aipri5-cols',+b.dataset.n);applyView();draw()};
      $('settitle').onclick=e=>{const b=e.target.closest('button');if(!b)return;ls.set('aipri5-title',b.dataset.v==='1');applyView();draw()};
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
