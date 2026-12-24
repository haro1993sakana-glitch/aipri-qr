// ==== src/js/20-bulk-fc.js：Webフレンドコードの スクショを まとめて入れる（カードの場所を さがす fcCardBox・まとめての画面 openBulk） ====
// ---------- 38a スクショの中の カードの場所 ----------
// 公式の画面は、QR の まうえの まんなかに カードがある。QR の はば を1としたとき、すきま・はば は 画面ごとに きまっている（実物のスクショで はかった）。
// d＝フレンドカード詳細・w＝Webフレカ。tate＝たて長・yoko＝よこ長。カードの形は 1：1.555
const FC_LAY=[{k:'d-tate',gap:.114,w:2.18,r:1.555},{k:'d-yoko',gap:.114,w:2.42,r:1/1.56},{k:'w-tate',gap:.43,w:1.003,r:1.555},{k:'w-yoko',gap:.43,w:2.418,r:1/1.555}];
// q＝QR の場所（decodeAllPlus の形。0〜1）。返すのは もとの画像の px で {x,y,w,h,kind,score,sure,cut}（cut＝上が 画面の外に かくれている）。見つからなければ null
function fcCardBox(im,q){
  const W=im.naturalWidth,H=im.naturalHeight,cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d',{willReadFrequently:true});
  g.fillStyle='#fff';g.fillRect(0,0,W,H);g.drawImage(im,0,0);const D=g.getImageData(0,0,W,H).data;
  const at=(x,y)=>(Math.max(0,Math.min(H-1,y))*W+Math.max(0,Math.min(W-1,x)))*4,lum=i=>D[i]*.3+D[i+1]*.59+D[i+2]*.11;
  const df=(i,j)=>Math.max(Math.abs(D[i]-D[j]),Math.abs(D[i+1]-D[j+1]),Math.abs(D[i+2]-D[j+2]));
  // QR の はしを 黒い点で きちんと はかる（まわりは 白いので すこし広めに見ても だいじょうぶ）
  const bw=q.w*W,bh=q.h*H,X0=Math.round(q.x*W-bw*.55),X1=Math.round(q.x*W+bw*.55),Y0=Math.round(q.y*H-bh*.55),Y1=Math.round(q.y*H+bh*.55);
  let l=1e9,r=-1,t=1e9;for(let y=Y0;y<=Y1;y++)for(let x=X0;x<=X1;x++)if(x>=0&&y>=0&&x<W&&y<H&&lum(at(x,y))<110){if(x<l)l=x;if(x>r)r=x;if(y<t)t=y}
  const w=r-l+1;if(!(w>20)||t<w*.4)return null;const cx=(l+r)/2,tol=Math.max(3,Math.round(w*.035)),sp=Math.max(1,Math.round(w/230));   // sp＝となりと くらべる はば（大きい・ぼやけた 画像では 線が 何px にも ひろがる）
  // 線の つよさ：[ちがいが ある所の わりあい, ちがいの 平均]。たての線（x、ys〜ye）と よこの線（y、xs〜xe）
  const line=(from,to,f)=>{let n=0,c=0,m=0;const st=Math.max(1,Math.floor((to-from)/160));for(let v=from;v<to;v+=st){n++;const d=f(v);if(d>14)c++;m+=Math.min(d,90)}return n?[c/n,m/n]:[0,0]};
  const vs=(x,ys,ye)=>line(ys,ye,y=>df(at(x-sp,y),at(x,y))),hs=(y,xs,xe)=>line(xs,xe,x=>df(at(x,y-sp),at(x,y)));
  // from〜to の中で いちばん はっきりした線。返すのは [わりあい, 場所]（場所＝線の 右／下の点）
  const best=(from,to,f)=>{let b=[0,-1,Math.round((from+to)/2)];for(let v=Math.round(from);v<=Math.round(to);v++){const s=f(v);if(s[1]>b[1])b=[s[0],s[1],v]}return [b[0],b[2]]};
  // Webフレカは 影がないので、はっきりした線が いくつか あるときは いちばん 外がわ（カードの中の 絵の線を とらない）。d＝外むき（-1／1）
  const outer=(b,mid,d,f)=>{const lim=f(b[1])[1]*.25;for(let v=mid+d*tol;v!==b[1]&&(b[1]-v)*d<0;v-=d){const s=f(v);if(s[0]>=.8&&s[1]>=lim)return [s[0],v]}return b};
  let top=null;
  for(const L of FC_LAY){
    const cw=L.w*w,ch=cw*L.r,eb=t-L.gap*w,el=cx-cw/2,er=cx+cw/2,ys=Math.round(Math.max(0,eb-ch*.6)),ye=Math.round(eb-ch*.05);if(ye-ys<w*.2||el<-tol||er>W+tol)continue;
    const xs=Math.round(el+cw*.05),xe=Math.round(er-cw*.05);
    const A=best(el-tol,el+tol,x=>vs(x,ys,ye)),R=best(er-tol,er+tol,x=>vs(x,ys,ye)),B=best(eb-tol,eb+tol,y=>hs(y,xs,xe));
    const s=Math.min(A[0],R[0])*.5+(A[0]+R[0])*.15+B[0]*.2;if(!top||s>top.s)top={L,s,A,R,B,ch,eb,xs,xe,ys,ye};
  }
  if(!top||top.s<.45)return null;
  if(top.L.k[0]==='w'){const {ys,ye,xs,xe}=top,hw=top.L.w*w/2,V=x=>vs(x,ys,ye);top.A=outer(top.A,Math.round(cx-hw),-1,V);top.R=outer(top.R,Math.round(cx+hw),1,V);top.B=outer(top.B,Math.round(top.eb),1,y=>hs(y,xs,xe))}
  let {L,s:score,ch,eb,xs,xe,ys,ye}=top,x0=top.A[1],x1=top.R[1],y1=top.B[1],y0,cut=false;
  const T=best(eb-ch-tol,eb-ch+tol,y=>y<2?[0,0]:hs(y,xs,xe));
  if(T[0]>=.5)y0=T[1];
  else{   // 上の はしが ない＝スクロールで かくれている：左右の はしの線が つづく所まで
    let miss=0;y0=ye;for(let y=ye;y>0&&y>eb-ch-tol;y--){if([x0-1,x0,x0+1,x1-1,x1,x1+1].some(x=>df(at(x-sp,y),at(x,y))>14)){y0=y;miss=0}else if(++miss>=Math.max(3,w*.012))break}
    y0+=2;cut=y1-y0<ch*.97}
  // 詳細の画面は カードの まわりに 白い ほそい線と 影がある：その内がわまで つめる
  if(L.k[0]==='d'){const lim=Math.max(4,Math.round(w*.022)),white=(horiz,v)=>{let m=0,n=0;const [a,b]=horiz?[x0+8,x1-8]:[y0+8,y1-8],st=Math.max(1,Math.floor((b-a)/60));for(let u=a;u<b;u+=st){m+=lum(horiz?at(u,v):at(v,u));n++}return m/n};
    // lim の中で いちばん 明るい線（白い線）を さがして、その つぎから
    const inner=(horiz,v,d)=>{let bi=0,bv=-1;for(let k=-lim;k<=lim;k++){const m=white(horiz,v+d*k);if(m>bv+.5){bv=m;bi=k}}return bv>225?v+d*(bi+2):v+d*2};
    x0=inner(false,x0,1);x1=inner(false,x1-1,-1)+1;y1=inner(true,y1-1,-1)+1;if(!cut)y0=inner(true,y0,1)}
  cv.width=0;const h=y1-y0,cw=x1-x0;if(cw<w*.8||h<cw*.3)return null;
  return {x:x0,y:y0,w:cw,h,kind:L.k,score:+score.toFixed(2),sure:score>=.72&&top.B[0]>=.5&&h>=ch*.55,cut}}
// 切りぬき（bindCrop・cropOut の形）を カードの場所から 作る。R＝たて÷よこ（なければ 場所の 形のまま）
function fcBoxCrop(im,b,R){const S0=280,W=im.naturalWidth,H=im.naturalHeight,r=R||b.h/b.w,base=Math.max(S0/W,S0*r/H),z=Math.max(1,S0/b.w/base),s=base*z;
  return {im,S:S0,R:r,base,z,x:(W/2-(b.x+b.w/2))*s,y:(H/2-(b.y+b.h/2))*s}}
// 保存する絵：たて長は よこ 360・よこ長は 520（どちらも 4万文字まで）
const fcPicOut=cr=>cropOut(cr,{w:cr.R<1?520:360,max:40000});
// ---------- 38a スクショを まとめて入れる ----------
// B＝{who, items, busy, msg}。シートを とじても のこる（＋のメニューの［つづき］）。items＝{id,file,st,qr,box,thumb,kind,cut,name,who,err}
// st：wait（まだ）・ok（カードも QR も わかった）・check（切りぬきを 見てほしい）・noqr（QR が 読めない）・bad（画像を 開けない）
let BULK=null;
const BULK_MAX=100;
const bulkMine=()=>$('scrim').classList.contains('open')&&!!$('sheet').querySelector('.blk');
// スクショ1まいを しらべる。QR は まず 全体を1回（公式の画面なら これで読める）→ だめなら いつもの つよい読みとり
async function fcAnalyze(im){
  await ensureJsQR();let got=[];
  for(const t of [640,960]){const f=[];qrScanRegion(im,[0,0,1,1],[t],f,3);got=fcQrsOf(f);if(got.length)break;await new Promise(r=>setTimeout(r,0))}
  if(!got.length)got=fcQrsOf(await decodeShot(im));
  const l=got.map(q=>({q,b:fcCardBox(im,q)})),sure=l.filter(x=>x.b&&x.b.sure);
  const one=sure.length===1?sure[0]:l.length===1?l[0]:null;   // QR が いくつも あって きまらないときは えらんでもらう
  if(!one)return {st:'noqr',qr:'',box:null};
  if(one.b&&one.b.sure)return {st:'ok',qr:one.q.qr,box:one.b};
  return {st:'check',qr:one.q.qr,box:fcGuess(im,one.q)}}
// カードの場所が わからないとき：QR の上の たて長の あたり
function fcGuess(im,q){const W=im.naturalWidth,H=im.naturalHeight,qw=q.w*W,b=Math.max(20,(q.y-q.h*.62)*H);let w=Math.min(W,qw*2.1),h=Math.min(b,w*1.5);w=Math.max(20,Math.min(w,h/1.1));
  return {x:Math.max(0,Math.min(W-w,q.x*W-w/2)),y:b-h,w,h,kind:'?',cut:false}}
const freeImg=im=>{if(im&&/^blob:/.test(im.src))URL.revokeObjectURL(im.src)};
function openBulk(files,who){
  const l=[...(files||[])].filter(f=>/^image\//.test(f.type||'image/'));if(!l.length)return;
  const B=BULK&&!BULK.busy&&BULK.items.length?BULK:(BULK={who:who||'',items:[],busy:false,more:false,msg:''});
  if(who&&!B.who)B.who=who;const room=BULK_MAX-B.items.length;if(l.length>room)toast('いちどに入れられるのは '+BULK_MAX+'まいまで です（のこりは あとで 入れてね）',4000);
  l.slice(0,Math.max(0,room)).forEach((file,i)=>B.items.push({id:'u'+Date.now().toString(36)+i.toString(36)+Math.random().toString(36).slice(2,7),file,st:'wait',qr:'',box:null,thumb:'',name:'',who:'',err:''}));
  drawBulk();bulkRead(B)}
async function bulkRead(B){if(B.reading)return;B.reading=true;
  try{for(let it;BULK===B&&(it=B.items.find(x=>x.st==='wait'));){let im=null;
    try{im=await readImage(it.file);const r=await fcAnalyze(im);Object.assign(it,r);it.thumb=r.box?fcPicOut(fcBoxCrop(im,r.box)):smallPic(im);it.cut=!!(r.box&&r.box.cut)}catch(e){it.st='bad'}
    freeImg(im);bulkPaint(it);await new Promise(r=>setTimeout(r,0))}}
  finally{B.reading=false}}
const bulkWho=(B,it)=>(it.who||B.who||'').trim();
// もう入っている QR（ごみ箱は 見ない）・この中で 2まいめ の QR
const bulkDup=(B,it)=>!it.qr||it.qr.startsWith('IMG:')?'':(S.added||[]).some(a=>isCharaRow(a)&&a.qr===it.qr)?'もう入っています':B.items.some(x=>x!==it&&x.qr===it.qr&&B.items.indexOf(x)<B.items.indexOf(it))?'同じのが 2まい':'';
function bulkTags(B,it){const t=(c,s)=>`<span class="blt ${c}">${s}</span>`,l=[];
  if(it.err)l.push(t('ng',esc(it.err)));
  if(it.st==='wait')l.push(t('',B.reading?'よみとり中…':'まっています'));
  else if(it.st==='bad')l.push(t('ng','画像を 開けませんでした'));
  else{if(it.st==='check')l.push(t('ng','切りぬきを 見てね'));
    l.push(it.qr?t('ok',ic('check')+(it.qr.startsWith('IMG:')?'QR（写真）':'QR')):t('ng','QR が 読めません'));
    const d=bulkDup(B,it);if(d)l.push(t('ng',d));if(it.cut)l.push(t('','上が すこし 切れた スクショ'))}
  return l.join('')}
// しらべおわった分だけ 入れかえる（書いている とちゅうの 名前の欄は さわらない）
function bulkPaint(it){const B=BULK;if(!B||!bulkMine()||!$('bll'))return;const el=it&&$('bll').querySelector(`[data-b="${it.id}"]`);
  if(el){el.querySelector('.blp').innerHTML=it.thumb?`<img src="${esc(picUrl(it.thumb))}" alt="">`:ic('camera');el.querySelector('.bltags').innerHTML=bulkTags(B,it);el.dataset.st=it.st;
    const need=/check|noqr/.test(it.st);if(need&&!B.typing){const f=[...$('bll').children].find(x=>!/check|noqr/.test(x.dataset.st));if(f&&f!==el&&(f.compareDocumentPosition(el)&4))$('bll').insertBefore(el,f)}}
  bulkFoot()}
function bulkFoot(){const B=BULK;if(!B||!bulkMine()||!$('blok'))return;const n=B.items.length,wait=B.items.filter(x=>x.st==='wait').length,ok=B.items.filter(x=>x.st!=='wait'&&x.st!=='bad'),lack=ok.some(x=>!bulkWho(B,x)),ck=B.items.filter(x=>/check|noqr/.test(x.st)).length;
  $('blst').textContent=B.busy?B.msg:wait?`よみとり中… ${n-wait} / ${n}`:B.msg||(ck?`${n}まい よみました。${ck}まいは 絵を おして たしかめてね`:`${n}まい よみました。このまま 入れられます`);
  $('blbar').style.width=(n?(B.busy?(B.done||0)/(B.total||1):(n-wait)/n)*100:0)+'%';
  const b=$('blok');b.disabled=B.busy||!!wait||!ok.length||lack;b.textContent=B.busy?'入れています…':wait?'よみとり中…':lack?'だれの カードか えらんでね':ok.length+'まい 入れる'}
function bulkNames(B){const s=new Set(),l=[];[...myCharas().map(x=>x.name),...myCharaNames(),B.who,...B.items.map(x=>x.who)].forEach(n=>{n=String(n||'').trim();if(n&&!s.has(n)){s.add(n);l.push(n)}});return l}
function drawBulk(){const B=BULK;if(!B)return;
  const near=bulkNames(B),far=[...new Set([...CHARAS.map(baseChara),...userCharas()])].filter(n=>n&&!near.includes(n)),l=B.items.map((x,i)=>[x,i]).sort((a,b)=>/check|noqr/.test(b[0].st)-/check|noqr/.test(a[0].st)||a[1]-b[1]).map(a=>a[0]);
  const op=(n,v)=>`<option value="${esc(n)}"${n===v?' selected':''}>${esc(n)}</option>`,chip=n=>`<button class="opt" data-w="${esc(n)}" aria-pressed="${B.who===n}">${esc(n)}</button>`;
  B.typing=false;
  sheet(`<div class="blk"><h3>スクショを まとめて入れる</h3><p class="blst" id="blst" aria-live="polite"></p><div class="blbar"><i id="blbar"></i></div>
    <div class="blw"><b>だれの カード？<small>ぜんぶに つきます</small></b><div class="opts" id="blw">${near.map(chip).join('')}${B.more?far.map(chip).join(''):`<button class="opt" id="blmore">${ic('plus')}ほかのキャラ</button>`}</div></div>
    <div class="bll" id="bll">${l.map(it=>`<div class="bli" data-b="${it.id}" data-st="${it.st}"><button class="blp" aria-label="切りぬきを なおす">${it.thumb?`<img src="${esc(picUrl(it.thumb))}" alt="">`:ic('camera')}</button>
      <div class="blm"><div class="bltags">${bulkTags(B,it)}</div><input class="field" autocomplete="off" type="text" value="${esc(it.name)}" placeholder="コーデのなまえ（なくてもOK）" aria-label="コーデのなまえ"><div class="blc"></div>
        <select class="blsel" aria-label="この1まいの キャラ"><option value="">上と おなじキャラ</option>${[...near,...far].map(n=>op(n,it.who)).join('')}</select></div>
      <button class="blx" aria-label="この1まいを はずす">${ic('x')}</button></div>`).join('')}</div>
    <div class="row"><button id="blno">やめる</button><button class="ok" id="blok"></button></div></div>`,()=>{
    const of=e=>{const r=e.target.closest('.bli');return r&&B.items.find(x=>x.id===r.dataset.b)};
    $('blw').onclick=e=>{const b=e.target.closest('button');if(!b||B.busy)return;if(b.id==='blmore'){B.more=true;const y=$('bll').scrollTop;drawBulk();$('bll').scrollTop=y;return}
      B.who=B.who===b.dataset.w?'':b.dataset.w;$('blw').querySelectorAll('[data-w]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.w===B.who));bulkFoot()};
    const box=$('bll'),cands=(e,it)=>{box.querySelectorAll('.blc').forEach(x=>{x.innerHTML=''});e.target.closest('.bli').querySelector('.blc').innerHTML=fcNameCands(it.name,bulkWho(B,it))};
    box.oninput=e=>{const it=of(e);if(!it||!e.target.classList.contains('field'))return;it.name=e.target.value;cands(e,it)};
    box.addEventListener('focusin',e=>{B.typing=e.target.classList.contains('field')});box.addEventListener('focusout',()=>{B.typing=false});
    box.onchange=e=>{const it=of(e);if(it&&e.target.classList.contains('blsel')){it.who=e.target.value;bulkFoot()}};
    box.onclick=e=>{const it=of(e);if(!it||B.busy)return;const c=e.target.closest('.citem');
      if(c){it.name=c.dataset.n;const r=c.closest('.bli');r.querySelector('.field').value=it.name;r.querySelector('.blc').innerHTML='';return}
      if(e.target.closest('.blx')){B.items=B.items.filter(x=>x!==it);if(!B.items.length){BULK=null;closeSheet();return}e.target.closest('.bli').remove();B.items.forEach(x=>{const r=box.querySelector(`[data-b="${x.id}"] .bltags`);if(r)r.innerHTML=bulkTags(B,x)});bulkFoot();return}
      if(e.target.closest('.blp')&&it.st!=='wait'&&it.st!=='bad'){if(it.st==='noqr'&&!it.qr)bulkTapQr(it);else bulkCrop(it)}};
    $('blno').onclick=()=>{if(B.busy){closeSheet();return}BULK=null;closeSheet();toast('やめました',6000,{fn:()=>{BULK=B;drawBulk();bulkRead(B)}})};
    $('blok').onclick=()=>bulkSave(B);bulkFoot()})}
// もとの スクショを 開きなおして 切りぬく（たて長・よこ長・いまの形）
async function bulkCrop(it){let im;try{im=await readImage(it.file)}catch(e){toast('画像を開けませんでした');return}
  const W=im.naturalWidth,H=im.naturalHeight,b=it.box||{x:0,y:0,w:W,h:Math.min(H,W*1.5)};let cr=fcBoxCrop(im,b);
  const back=()=>{freeImg(im);drawBulk();bulkRead(BULK)};
  const draw=()=>sheet(`<h3>切りぬきを なおす</h3><div class="svform"><div class="crop fcrop" id="fccrop" style="aspect-ratio:1/${cr.R}"><img alt=""></div>
      <input type="range" id="fczoom" min="1" max="4" step="0.01" value="${cr.z}" aria-label="画像の大きさ"><div class="fcbtns"><button class="slbtn" data-r="1.555">たて長</button><button class="slbtn" data-r="0.643">よこ長</button><button class="slbtn" id="blq">${ic('qr')}${it.qr?'QRを えらびなおす':'QRの 場所を おしえる'}</button></div></div>
    <div class="row"><button id="blcb">もどる</button><button class="ok" id="blco">この切りぬきにする</button></div>`,()=>{const z=bindCrop($('fccrop'),cr);$('fczoom').oninput=e=>z(+e.target.value);
      $('sheet').querySelectorAll('[data-r]').forEach(x=>x.onclick=()=>{const s=cr.base*cr.z,w=cr.S/s,cx=W/2-cr.x/s,cy=H/2-cr.y/s,R=+x.dataset.r,a=(R<1)!==(cr.R<1)?(R<1?w*2.4:w/2.4):w,nw=Math.min(W,a);cr=fcBoxCrop(im,{x:cx-nw/2,y:cy-nw*R/2,w:nw,h:nw*R},R);draw()});
      $('blq').onclick=()=>{freeImg(im);bulkTapQr(it)};$('blcb').onclick=back;
      $('blco').onclick=()=>{const u=fcPicOut(cr);if(!u){toast('この画像は入れられませんでした');return}const s=cr.base*cr.z;it.box={x:W/2-(cr.x+cr.S/2)/s,y:H/2-(cr.y+cr.S*cr.R/2)/s,w:cr.S/s,h:cr.S*cr.R/s,kind:'手'};it.thumb=u;it.cut=false;it.st=it.qr?'ok':'noqr';if(!it.qr)it.st='done';back()}});
  draw()}
// QR が 読めなかった スクショ：QR を おしてもらい、そこだけ つよく読む。だめなら QR の まわりを 写真のまま 入れる
async function bulkTapQr(it){let im;try{im=await readImage(it.file)}catch(e){toast('画像を開けませんでした');return}
  let f=.32,pt=null,crop='',busy=false;const mine=()=>$('scrim').classList.contains('open')&&!!$('bltap')||!!$('bltap2'),back=()=>{freeImg(im);drawBulk();bulkRead(BULK)};
  const setQr=async(qr,q)=>{it.qr=qr;let b=null;if(q){b=fcCardBox(im,q);if(!b||!b.sure)b=null}
    if(b||!it.box){it.box=b||(q?fcGuess(im,q):fcGuess(im,{x:pt[0],y:pt[1],w:f*.8*Math.min(im.naturalWidth,im.naturalHeight)/im.naturalWidth,h:f*.8*Math.min(im.naturalWidth,im.naturalHeight)/im.naturalHeight}));it.cut=!!it.box.cut;it.thumb=fcPicOut(fcBoxCrop(im,it.box));it.st=b?'ok':'check'}else it.st='ok';back()};
  const draw=()=>crop?sheet(`<h3>この QR を 写真のまま 入れる？</h3><div class="bltap" id="bltap2"><img class="blqp" src="${crop}" alt="切りぬいた QR"></div><p class="hint" style="text-align:center">文字は 読めませんでした。写真だと ゲーム機で 読めないことが あります</p>
      <div class="fcbtns"><button class="slbtn" data-f="-.06">せまく</button><button class="slbtn" data-f=".06">ひろく</button><button class="slbtn" id="blre">おしなおす</button></div><div class="row"><button id="blcb">もどる</button><button class="ok" id="blco">この QR にする</button></div>`,()=>{
        $('sheet').querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{f=Math.max(.12,Math.min(.9,f+ +b.dataset.f));crop=photoQrCrop(im,pt[0],pt[1],f);draw()});
        $('blre').onclick=()=>{crop='';draw()};$('blcb').onclick=back;$('blco').onclick=()=>setQr('IMG:'+crop,null)})
    :sheet(`<h3>QR の まんなかを おしてね</h3><div class="bltap" id="bltap"><img src="${im.src}" alt="スクショ"></div><p class="hint" id="blts" style="text-align:center">${busy?'しらべています…':'おした所を くわしく 読みます'}</p>
      <div class="fcbtns"><button class="slbtn" id="blcc">${ic('cards')}QRなしで 切りぬく</button></div><div class="row"><button id="blcb">もどる</button></div>`,()=>{$('blcb').onclick=back;$('blcc').onclick=()=>{freeImg(im);bulkCrop(it)};
        $('bltap').querySelector('img').onclick=async e=>{if(busy)return;const r=e.target.getBoundingClientRect();pt=[(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height];busy=true;$('blts').textContent='しらべています…';
          let q=null;try{q=await decodeAt(im,pt[0],pt[1])}catch(x){}busy=false;if(!mine())return;
          if(q&&fcQrsOf([q]).length){toast('読みとりました');setQr(q.qr,q);return}
          if(q){toast('これは フレンドコードの QR では ないみたい');$('blts').textContent='べつの QR を おしてね';return}
          crop=photoQrCrop(im,pt[0],pt[1],f);draw()}});
  draw()}
// 保存：10 まいずつ まとめて（addQrsV2）。前の GAS なら 1まいずつ。だめだった分は のこして もう一度できる（id が 同じなので 2重に ならない）
async function bulkSave(B){
  if(B.busy)return;const accs=myCharas(),todo=B.items.filter(x=>x.st!=='bad'&&x.thumb);if(!todo.length||todo.some(x=>!bulkWho(B,x)))return;
  B.busy=true;B.total=todo.length;B.done=0;let last=null,one=DB.v!==2,ok=0;todo.forEach(x=>{x.err=''});
  const pay=it=>{const who=bulkWho(B,it);return {id:it.id,series:CHARA_SER,name:fcSaveName(accs,who),coord:it.name.trim(),part:'フレコ',chara:who,link:'',qr:it.qr,photo:'',thumb:it.thumb,group:'',ch:false}};
  const done=(it,p)=>{ok++;B.items=B.items.filter(x=>x!==it);last={...p,created:Date.now()};S.added=[...(S.added||[]).filter(a=>a.id!==p.id),last]};
  const say=()=>{B.msg=`入れています… ${B.done} / ${B.total}`;bulkFoot()};say();
  try{for(let i=0;i<todo.length;i+=10){const part=todo.slice(i,i+10),ps=part.map(pay);let r=null;
      if(!one)try{r=await gs('addQrsV2',ps)}catch(e){if(/その機能はありません|is not a function|addQrsV2/.test(String(e&&e.message||e)))one=true;else throw e}
      if(one){r=[];for(const p of ps){try{r.push({id:await gs('addQr',p)})}catch(e){r.push({e:'保存できませんでした'})}B.done++;say()}}else B.done+=part.length;
      part.forEach((it,j)=>{const x=r&&r[j];if(x&&x.id)done(it,ps[j]);else it.err=x&&x.e||'保存できませんでした'});cacheAdded();say()}
    B.msg=''}
  catch(e){B.msg='電波を たしかめて、もう一度 おしてください'}
  B.busy=false;if(ok)build();const left=B.items.length,open=bulkMine();
  if(!left){if(BULK===B)BULK=null;if(open)closeSheet()}else if(open)drawBulk();
  if(last)mcShow(fcPseudo(last,null));if(ok&&!U.reorder)refresh();
  toast(left?`${ok}まい 入れました。のこり ${left}まい`:`${ok}まい 入れました`,3200)}
// ---------- 38a 一覧の 絵を そろえる ----------
// わく（.fcs）は たて長 2:3。よこ長の カード（.fcland）は 切らずに ぜんぶ見せて、すきまは 同じ絵を ぼかして うめる（16×24 に 小さくした絵を 引きのばす。ぼかしの filter は 重いので 使わない）
const FC_BG=new Map();
function fcFit(im){const s=im.parentNode;if(!s||!s.classList||!s.classList.contains('fcs')||!im.naturalWidth)return;
  const r=im.naturalHeight/im.naturalWidth,wide=r<1.3;s.classList.toggle('fcland',wide);if(!wide)return;
  let u=FC_BG.get(im.src);if(!u){try{const c=document.createElement('canvas');c.width=16;c.height=24;const w=im.naturalHeight*16/24;c.getContext('2d').drawImage(im,(im.naturalWidth-w)/2,0,w,im.naturalHeight,0,0,16,24);u=c.toDataURL('image/png')}catch(e){return}FC_BG.set(im.src,u)}
  s.style.setProperty('--fcbg',`url(${u})`)}
document.addEventListener('load',e=>{if(e.target.tagName==='IMG')fcFit(e.target)},true);
