// ==== src/js/10-gestures-pinch.js：2本指のピンチ（よこの数・bindPinch）・2本指のしるし（U._mt）・右上のセーブデータのボタン（renderSvTop） ====
// 11f 一覧を2本指でピンチ：ひろげる＝大きく（5→4→3）、せばめる＝小さく（3→4→5）。1回のピンチで1だんかいだけ。ブラウザの拡大は止めたまま
function setCols(n){const c=curCols();n=Math.max(3,Math.min(10,n));if(n===c)return false;
  const L=$('list'),mid=[...L.querySelectorAll('.grid .card')].find(x=>{const r=x.getBoundingClientRect();return r.bottom>innerHeight*0.4});
  ls.set('aipri5-cols',n);applyView();if(mid&&mid.scrollIntoView)mid.scrollIntoView({block:'center'});return true}
// 24a マイキャラの 第1階層（キャラのタイル）の よこの数：この端末の aipri5-characols（2〜6、さいしょは 3）。カードの一覧（aipri5-cols）とは別
function mcTileCols(){const n=+ls.get('aipri5-characols',3);return n>=2&&n<=6?n:3}
function setMcTileCols(n){n=Math.max(2,Math.min(6,n));if(n===mcTileCols())return false;ls.set('aipri5-characols',n);
  document.querySelectorAll('.mctiles').forEach(g=>{g.style.setProperty('--tc',n);g.dataset.c=n});return true}
const mcTiles=()=>!!$('list').querySelector('.mctiles');
// 15c ピンチで よこの数がかわった・はしだった、を指の少し上に一瞬だけ出す（toast とは別。手でかくれない所）
// y＝2本の指のまん中。よこは画面のまん中、たては指の 96px 上を 画面の高さの 22〜60% におさめる。edge＝はし（いちばん大きい・小さい）
function colPill(html,y,edge){const e=$('colpill');if(!e)return;const h=innerHeight;
  e.innerHTML=html;e.style.top=Math.round(Math.max(h*.22,Math.min(h*.6,(y||h/2)-96)))+'px';
  e.classList.remove('shake');if(edge){void e.offsetWidth;e.classList.add('shake')}
  e.classList.add('show');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('show','shake'),edge?1400:900)}
// 14a 2本指ピンチのしくみは、これ1つ（一覧・ミックスのパーツえらび・24a マイキャラのタイル）。ひろげる（1.25倍）＝列をへらす、せばめる（0.8倍）＝ふやす。1回のピンチで1だんかいだけ
// o.min・o.max＝いちばん大きい・小さい よこの数（数か、その場で きめる関数。なければ 3・10）
// 2本指のあいだは touchmove を止める（passive:false）ので、縦スクロール・ブラウザの拡大と取りあわない
function bindPinch(el,o){let d0=0,done=false;const lim=(k,d)=>{const v=typeof o[k]==='function'?o[k]():o[k];return v==null?d:v};
  const dist=t=>Math.hypot(t[0].clientX-t[1].clientX,t[0].clientY-t[1].clientY);
  el.addEventListener('touchstart',e=>{if(e.touches.length===2&&o.ok(e)){d0=dist(e.touches);done=false}else if(e.touches.length!==2)d0=0},{passive:true});
  el.addEventListener('touchmove',e=>{if(!d0||e.touches.length!==2)return;if(e.cancelable)e.preventDefault();if(done)return;
    const r=dist(e.touches)/d0,c=o.get(),n=r>1.25?c-1:r<0.8?c+1:c;if(n===c)return;
    done=true;U._noClick=Date.now();const lo=lim('min',3),hi=lim('max',10),m=Math.max(lo,Math.min(hi,n)),y=(e.touches[0].clientY+e.touches[1].clientY)/2;
    if(m===c){colPill(m===lo?'よこ'+lo+'まいが いちばん大きいよ':'よこ'+hi+'まいが いちばん小さいよ',y,true);return}
    if(o.set(m)!==false){colPill('よこ <b>'+m+'</b> まい',y);try{navigator.vibrate&&navigator.vibrate(8)}catch(_){}}},{passive:false});
  // 24a 指を ゆっくり はなしても、はなした すぐあと（250ms）の タップは とらない（ふつうは ピンチを みとめてから 400ms）
  const up=e=>{if(e.touches.length<2){if(done)U._noClick=Math.max(U._noClick||0,Date.now()-150);d0=0;done=false}};
  el.addEventListener('touchend',up,{passive:true});el.addEventListener('touchcancel',up,{passive:true})}
// 一覧のピンチは、ヘッダーと下のメニューのあいだ ぜんたいで受ける（マイキャラなど一覧が短いと、指が #list の外＝下の空白にあることが多い）
// 24a マイキャラの 第1階層（タイル）では タイルの よこの数（2〜6）、それ以外は カードの一覧の よこの数（3〜10）
bindPinch(document,{get:()=>mcTiles()?mcTileCols():curCols(),set:n=>mcTiles()?setMcTileCols(n):setCols(n),min:()=>mcTiles()?2:3,max:()=>mcTiles()?6:10,
  ok:e=>![...e.touches].some(t=>t.target.closest&&t.target.closest('header,nav.bottom,#fab,#pickbar,.crop'))&&!U.reorder&&!document.querySelector('.scrim.open')&&!$('view').classList.contains('open')&&!$('zoom').classList.contains('open')&&(!!$('list').querySelector('.grid')||mcTiles())});
// 「この動きで指が2本以上になった」（U._mt）。2本目の指が一覧の外でも、長おし（bindLongPick・bindLongReorder）とスワイプを止める
// 1本指でさわりはじめたら 0 にもどす（さわった所が作りなおされて touchend が document にとどかないことがあるので、touchstart で決める）
document.addEventListener('touchstart',e=>{U._mt=e.touches.length>1?1:0},{passive:true,capture:true});
['touchend','touchcancel'].forEach(ev=>document.addEventListener(ev,e=>{if(!e.touches.length)U._mt=0},{passive:true,capture:true}));
// 右上のセーブデータ：1つならすぐ大きく、2つ以上なら小さなリストから1つえらぶ（となりの QR をまちがえて読ませない）
function renderSvTop(){
  const b=$('svtop');if(!b)return;const l=myCharas().map((ch,i)=>({ch,i})).filter(x=>x.ch.save);
  b.hidden=!l.length;
  b.onclick=()=>{if(l.length===1){openOneQr(l[0].ch,l[0].i,l[0].ch.save);return}
    const accMap=new Map(myCharas().map((ch,i)=>[ch.name,{ch,i}])),auto=mcAutoIcons();   // 18a マイキャラの画面と同じアイコン（設定した絵 → マイコーデの1まいめ → 文字）
    sheet(`<h3>どのセーブデータ？</h3><div class="mcplist">${l.map(x=>`<button class="mcpi" data-i="${x.i}">${charaChipIcon(x.ch.name,accMap,auto.get(String(x.ch.name||'').trim()))}<span>${esc(x.ch.name||'マイキャラ')}</span></button>`).join('')}</div>
      <div class="row"><button id="svtc">とじる</button></div>`,()=>{
      $('sheet').querySelectorAll('.mcpi[data-i]').forEach(x=>x.onclick=()=>{const it=l.find(y=>y.i===+x.dataset.i);closeSheet();if(it)openOneQr(it.ch,it.i,it.ch.save)});
      $('svtc').onclick=closeSheet})};
}
