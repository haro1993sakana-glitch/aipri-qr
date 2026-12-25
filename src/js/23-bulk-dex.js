// ==== src/js/23-bulk-dex.js：図鑑に まとめて入れる（画像から QR・パーツ・アイテムの絵を わける zbAnalyze・カードを えらぶ・公式のカードに 足す／新しいカードを 作る openZb） ====
// ---------- 43a 画像の中の QR の 場所を さきに さがす（3つの すみの 四角い目じるし）。場所が わかれば そこだけ 読むので はやい・読めなかった数も わかる ----------
function zbFind(im){const out=[];   // 大きさ・白黒の わけかたを かえて 3回
  for(const [mx,dv,c] of [[1300,28,6],[900,12,4],[1700,45,8]])zbSpots(im,mx,dv,c).forEach(p=>{if(!out.some(o=>Math.abs(o.x-p.x)<Math.max(o.w,p.w)*.6&&Math.abs(o.y-p.y)<Math.max(o.h,p.h)*.6))out.push(p)});
  return qrSort(out)}
function zbSpots(im,mx,dv,cc){
  const W=im.naturalWidth,H=im.naturalHeight,k=Math.min(2,mx/Math.max(W,H)),w=Math.round(W*k),h=Math.round(H*k),cv=document.createElement('canvas');cv.width=w;cv.height=h;
  const g=cv.getContext('2d',{willReadFrequently:true});g.fillStyle='#fff';g.fillRect(0,0,w,h);g.imageSmoothingQuality='high';g.drawImage(im,0,0,w,h);
  const px=qrAdaptive(qrGray(g.getImageData(0,0,w,h).data),w,h,Math.round(Math.max(w,h)/dv),cc),dark=(x,y)=>x>=0&&y>=0&&x<w&&y<h&&px[(y*w+x)*4]===0;
  const ok=r=>{const s=r[0]+r[1]+r[2]+r[3]+r[4],m=s/7;return m>=1.2&&[0,1,3,4].every(i=>Math.abs(r[i]-m)<=m*.55+.6)&&Math.abs(r[2]-3*m)<=m*.9+.6?s:0};
  // (x,y) を まんなかに、たて（または よこ）に 黒白黒白黒 が 1:1:3:1:1 か
  const cross=(x,y,dx,dy,lim)=>{const run=(sx,sy,d,on)=>{let n=0;while(n<=lim&&dark(sx+dx*d*n,sy+dy*d*n)===on)n++;return n};
    const a=run(x,y,-1,true),b=run(x+dx,y+dy,1,true),a2=run(x-dx*a,y-dy*a,-1,false),b2=run(x+dx*(b+1),y+dy*(b+1),1,false),a3=run(x-dx*(a+a2),y-dy*(a+a2),-1,true),b3=run(x+dx*(b+1+b2),y+dy*(b+1+b2),1,true);
    const s=ok([a3,a2,a+b,b2,b3]);return s?{s,c:(b-a+1)/2}:null};
  const F=[];
  for(let y=0;y<h;y+=2){let r=[0,0,0,0,0],on=false,x0=0;
    for(let x=0;x<=w;x++){const d=x<w&&dark(x,y);if(d===on&&x<w)continue;r=[r[1],r[2],r[3],r[4],x-x0];x0=x;
      if(on&&ok(r)){const s=r[0]+r[1]+r[2]+r[3]+r[4],cx=Math.round(x-r[4]-r[3]-r[2]/2),v=cross(cx,y,0,1,s);
        if(v&&Math.abs(v.s-s)<s*.5){const cy=Math.round(y+v.c),hh=cross(cx,cy,1,0,s);if(hh){const fx=cx+hh.c,sz=(hh.s+v.s)/2,o=F.find(f=>Math.hypot(f.x-fx,f.y-cy)<sz*.4);
          if(o){o.x=(o.x*o.n+fx)/(o.n+1);o.y=(o.y*o.n+cy)/(o.n+1);o.s=(o.s*o.n+sz)/(o.n+1);o.n++}else F.push({x:fx,y:cy,s:sz,n:1})}}}
      on=d}}
  const T=[];F.forEach((a,i)=>F.forEach((b,j)=>{if(j===i)return;F.forEach((c,m)=>{if(m<=j||m===i)return;const s=(a.s+b.s+c.s)/3;if([a,b,c].some(f=>Math.abs(f.s-s)>s*.3))return;
    const u=[b.x-a.x,b.y-a.y],v=[c.x-a.x,c.y-a.y],p=Math.hypot(...u),q=Math.hypot(...v),r=(p+q)/2/s;if(r<1.9||r>5.5)return;const e=Math.abs(p-q)/Math.max(p,q)+Math.abs((u[0]*v[0]+u[1]*v[1])/(p*q));if(e>.3)return;
    T.push({e,f:[a,b,c],x:(b.x+c.x)/2,y:(b.y+c.y)/2,d:(p+q)/2+s})})}));
  const used=new Set(),out=[];T.sort((a,b)=>a.e+a.d/w*.2-b.e-b.d/w*.2).forEach(t=>{if(t.f.some(f=>used.has(f)))return;t.f.forEach(f=>used.add(f));out.push({x:t.x/w,y:t.y/h,w:t.d/w,h:t.d/h})});
  cv.width=0;return out}
// 場所の わかった QR を 1つずつ 読む。miss＝読めなかった 場所。1つも 見つからなければ いつもの つよい読みとり
async function zbRead(im){await ensureJsQR();const spots=zbFind(im),qs=[],miss=[];
  for(const p of spots){let f=[];const m=.64;await new Promise(r=>setTimeout(r,0));
    for(const t of [300,420,560,220]){qrScanRegion(im,[Math.max(0,p.x-p.w*m),Math.max(0,p.y-p.h*m),Math.min(1,p.x+p.w*m),Math.min(1,p.y+p.h*m)],[t],f,1);if(f.length)break}
    if(!f.length){const q=await decodeAt(im,p.x,p.y);if(q&&Math.abs(q.x-p.x)<p.w*.6&&Math.abs(q.y-p.y)<p.h*.6)f=[q]}
    if(!f.length)miss.push(p);else qs.push({...p,qr:f[0].qr,same:qs.some(q=>q.qr===f[0].qr)})}   // same＝この画像の中で 2つめの 同じ QR
  if(!qs.length)return {qs:await decodeAllPlus(im,()=>{}),miss};
  return {qs,miss}}
// ---------- 1まいの 画像を わける ----------
// 画像に 書いてある「ワンピ」「アクセ」「シューズ」の 文字の 形（inkSig）。保存したときに 新しい 形も おぼえる（aipri5-parts）
const ZB_PARTS=[{n:'ワンピ',a:3.67,s:'0025202553057202200000002200000000000000000000000000000000022252002755799857975772000000255522000000000000000025520000000223225222278999999999999720000027997500000000000000005995000000025522753689999866668999962000002899983000000022000002699830000235886565259985520000279997200000257998720000257852000599997555579999955557996000000005999720000000257652000257999500059999999999999995223556400000000599950000000000220000168899620005999999998689955300220000000000059997200000000000000059997620000599999757822552000000000000000027999950000000000000028999520000059999950252000000000000000000026999962000000000002358999961000005999962000000000000000000000257999972000000255555799997772000000599995000000000000000000002569999872000000039999999996552000000025799500000000000000000135899988952000000003999999986222000000000269986666666642000000025799997552000000000255798575220000000000027789999999999500000002577567520000000000025227602200000000000000256579999999620000000279502200000000000002520230000000000000000002327999999720000'},{n:'アクセ',a:3.8,s:'7999999999997799752000000027999922552252000000005999960000000000999999999999999997200000003999997799769720000000599998555555555277999999999999999500000002599999999999995000000079999999999999952255799999999999950000000589999779999999500002559999999999999997000003555200599997200002799997520257999950000027999999999999999900000699972279999500000279999500000599995000002799999975558999990000069999579999720000005987720000279999500000259999982002899777000006999955797720000000278750000059999950000022799996000289975200005999995202520000000002300000059999950000000059999600003555200000599997200220000000000230000027999972000000005999960000322200000258999500000000000000000000027999985000000000599996000032000000057899950000000000000000025557999996200000000059999600000000000025797772000000000000000025799999775000000000002799985799855200022598552000000000000000225999999722200000000000057799999999720002555552000000000000000022599999950000000000000002579999999720000022022000000000000000000025799752000000000000000025799999820000'},{n:'シューズ',a:4.81,s:'2225200000000000000000000000000000000000000000000000000000026762557950000000000000000000000000000000000000000000000222532557999578997200000000000000000000000000000000000000000000022598799999856899610000000000000000000000000000000000000000000000389999999962035520000035200000023555520000000000000000000000000025557999973003530000028962000002699996200000000000000000000000000000269995002797310016998200000059999720000000000000232000000000000004998300069600003997500000003569960000000025555579753000000000002899820006950000599520000000002796000000003999999999852000000002799960000231001589731000000000038600000002389999999998200000002599995000000000599982000000000002882000000025555555555520000002569999600000000389998200000000000599500000000000000000000000002578999960002466689878300000002123489983000000000000000000000014889987998652599999653200000000226999999500000000000000000000003999982267898526999952200000000000358999720000000000000000000000289873002555322355783000000000000000599652000000000000000000000005532000022220'}];
// kind：set＝すみに QR・まんなかに キャラ（「ワンピ」などの 文字つき）／strip＝QR が たてに ならぶ写真（QR の 左に アイテムの絵）／card＝QR 1つ／other
const zbQrPic=(im,q)=>{const c=document.createElement('canvas');c.width=c.height=120;const g=c.getContext('2d'),W=im.naturalWidth,H=im.naturalHeight,z=Math.max(q.w*W,q.h*H)*1.2;g.fillStyle='#fff';g.fillRect(0,0,120,120);g.drawImage(im,q.x*W-z/2,q.y*H-z/2,z,z,0,0,120,120);return c.toDataURL('image/jpeg',.8)};
const zbLabel=(im,q)=>{const W=im.naturalWidth,H=im.naturalHeight,w=Math.round(q.w*W*1.5),x=Math.round(Math.max(0,Math.min(W-w,q.x*W-w/2))),ink=(R,G,B)=>R>170&&G<130&&B>60&&B<215&&R-G>85;
  for(const y of [q.y*H+q.h*H*.53,q.y*H-q.h*H*.9]){const h=Math.round(q.h*H*.37);if(y<0||y+h>H)continue;const g=inkSig(im,x,Math.round(y),w,h,40,ink);if(g)return g}return null};
function zbKind(qs){const n=qs.length,ed=v=>v<.3||v>.7;if(n===1)return 'card';
  if(n>=2&&qs.every(q=>ed(q.x)&&ed(q.y)))return 'set';
  const mx=qs.reduce((a,q)=>a+q.x,0)/n,w=qs.reduce((a,q)=>a+q.w,0)/n;
  return n>=2&&qs.every(q=>Math.abs(q.x-mx)<w*.4)&&mx-w*1.4>0?'strip':'other'}
// 絵を まわす（90度ずつ・時計まわり）。場所（b）は 0〜1 で、まわした あとの 絵の 上の 場所
const zbTurn=b=>({x:1-b.y-b.h,y:b.x,w:b.h,h:b.w});
const zbImg=async cv=>{const i=new Image();i.src=cv.toDataURL('image/jpeg',.92);await i.decode();cv.width=0;return i};
async function zbRotIm(im,rot){const W=im.naturalWidth,H=im.naturalHeight,k=Math.min(1,1600/Math.max(W,H)),w=Math.round(W*k),h=Math.round(H*k),c=document.createElement('canvas'),t=rot%180!==0;c.width=t?h:w;c.height=t?w:h;
  const g=c.getContext('2d');g.imageSmoothingQuality='high';g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.translate(c.width/2,c.height/2);g.rotate(rot*Math.PI/180);g.drawImage(im,-w/2,-h/2,w,h);return zbImg(c)}
const zbCr=(im,b)=>{const W=im.naturalWidth,H=im.naturalHeight,w=Math.max(20,Math.min(W,b.w*W)),h=Math.max(20,Math.min(H,b.h*H));return fcBoxCrop(im,{x:Math.max(0,Math.min(W-w,b.x*W)),y:Math.max(0,Math.min(H-h,b.y*H)),w,h})};
const zbItemPic=cr=>cropOut(cr,{w:220,max:18000});
// アイテムの絵の だいたいの 場所：QR の 左。1つめは まっすぐ、2つめ からは 横むきに うつっている（もらった写真の 形）。ちがうときは 自分で なおす
function zbItemBox(q,i){return i?{x:q.x-q.w*2.02,y:q.y-q.h*.72,w:q.w*1.03,h:q.h*1.06,rot:90}:{x:q.x-q.w*2.17,y:q.y-q.h*1.13,w:q.w*1.31,h:q.h*1.2,rot:0}}
const zbFit=b=>{const x=Math.max(0,b.x),y=Math.max(0,b.y);return {...b,x,y,w:Math.max(.04,Math.min(1,b.x+b.w)-x),h:Math.max(.04,Math.min(1,b.y+b.h)-y)}};
async function zbCutItem(im,q,i){const b=zbFit(zbItemBox(q,i));q.rot=b.rot;q.box=b.rot?zbTurn(b):b;q.pic=zbItemPic(zbCr(b.rot?await zbRotIm(im,b.rot):im,q.box))}
// QR と 文字を 白で けした 絵（まわりが 白い 画像だけ）
async function zbMask(im,qs){const W=im.naturalWidth,H=im.naturalHeight,k=Math.min(1,1200/Math.max(W,H)),c=document.createElement('canvas');c.width=Math.round(W*k);c.height=Math.round(H*k);const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingQuality='high';g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(im,0,0,c.width,c.height);
  qs.forEach(q=>{const x0=q.x<.5?0:q.x-q.w*.58,x1=q.x<.5?q.x+q.w*.58:1,y0=q.y<.5?0:q.y-q.h*.86,y1=q.y<.5?q.y+q.h*.86:1;g.fillRect(x0*c.width,y0*c.height,(x1-x0)*c.width+1,(y1-y0)*c.height+1)});
  const w=c.width,h=c.height,d=g.getImageData(0,0,w,h).data,X=new Uint32Array(w),Y=new Uint32Array(h);let n=0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const p=(y*w+x)*4;if(d[p]<236||d[p+1]<236||d[p+2]<236){X[x]++;Y[y]++;n++}}
  const lo=a=>{let i=0;while(i<a.length-1&&a[i]<3)i++;return i},hi=a=>{let i=a.length-1;while(i>0&&a[i]<3)i--;return i},x0=lo(X),x1=hi(X),y0=lo(Y),y1=hi(Y),m=.012;
  const box=n>200&&x1-x0>w*.1&&y1-y0>h*.1?zbFit({x:x0/w-m,y:y0/h-m,w:(x1-x0)/w+m*2,h:(y1-y0)/h+m*2}):{x:0,y:0,w:1,h:1};
  return {im:await zbImg(c),box}}
async function zbAnalyze(im,it){
  const {qs,miss}=await zbRead(im),W=im.naturalWidth,H=im.naturalHeight,all=qrSort([...qs,...miss]);it.pic=smallPic(im);it.kind=all.length?zbKind(all):'none';
  const seen=new Map();let cn=0;
  it.qs=all.map((q,i)=>{const o={id:it.id+'q'+i,x:q.x,y:q.y,w:q.w,h:q.h,qr:q.qr||'',part:'',pic:'',off:false,miss:!q.qr,loc:zbQrPic(im,q)};
    if(!q.qr){o.qr='IMG:'+photoQrCrop(im,q.x,q.y,Math.min(.95,q.w*W*1.35/Math.min(W,H)));o.off=true}
    // QR の 中身では パーツは わからない（パーツにも 文字だけの QR が ある）ので、画像の 形で きめる
    if(it.kind==='card'){o.part='カード';o.guess=true}
    else if(it.kind==='set'){o.sig=zbLabel(im,q);o.part=sigName(o.sig,'aipri5-parts',ZB_PARTS,.7);if(!o.part){o.part=q.y<.5&&q.x<.5?'ワンピ':q.x>.5&&q.y>.5?'シューズ':'アクセ';o.guess=true}}
    if(q.qr){if(seen.has(q.qr)){o.off=true;o.same=seen.get(q.qr)}else seen.set(q.qr,o)}
    return o});
  if(it.kind==='strip')for(const [i,q] of it.qs.entries())await zbCutItem(im,q,i);
  if(it.kind==='set'){const m=await zbMask(im,all);it.lbox=m.box;it.look=fcPicOut(zbCr(m.im,m.box))}
  it.st=it.qs.length?'ok':'noqr'}
// ---------- まとめて入れる 画面 ----------
// ZB＝{items, news, busy, msg}。シートを とじても のこる（＋の［つづき］）。items＝{id,file,st,kind,pic,look,lbox,qs,to,auto}
//   to＝'' まだ／COORD の キー（もう ある カードに 足す）／'NEW:…'（news の 新しいカード {k,name,chara,series,save}）。qs＝{id,qr,part,pic,box,rot,off,same,miss,guess,err}
let ZB=null,ZB_AT=null,ZB_AT_OF=null;
const ZB_MAX=60,ZB_OPT=['ワンピ','トップス','ボトムス','シューズ','アクセ','アウター','フルコーデ','カード'];
const zbMine=()=>$('scrim').classList.contains('open')&&!!$('zbl');
function zbEntry(){return `<label class="wide pick ghostpick" id="zbent">${ic('cards')}まとめて入れる（画像を なんまいでも）<input type="file" accept="image/&#42;" id="zbfile" multiple></label>${ZB&&ZB.items.length?`<button class="wide pick ghostpick" id="zbcont">${ic('undo')}まとめて入れるの つづき（${ZB.items.length}まい）</button>`:''}`}
function zbBindEntry(){if($('zbfile'))$('zbfile').onchange=e=>openZb(e.target.files);if($('zbcont'))$('zbcont').onclick=()=>{drawZb();zbReadAll(ZB)}}
function openZb(files){const l=[...(files||[])].filter(f=>/^image\//.test(f.type||'image/'));if(!l.length)return;
  const B=ZB&&!ZB.busy&&ZB.items.length?ZB:(ZB={items:[],news:[],busy:false,msg:''}),room=ZB_MAX-B.items.length;if(l.length>room)toast('いちどに入れられるのは '+ZB_MAX+'まいまで です（のこりは あとで 入れてね）',4000);
  l.slice(0,Math.max(0,room)).forEach((file,i)=>B.items.push({id:'z'+Date.now().toString(36)+i.toString(36)+Math.random().toString(36).slice(2,7),file,st:'wait',kind:'',pic:'',look:'',qs:[],to:'',auto:false}));
  drawZb();zbReadAll(B)}
async function zbReadAll(B){if(B.reading)return;B.reading=true;
  try{if(!await ensureJsQR()){toast('いまはQRを読めません（電波を確認してください）',4000);return}
    for(let it;ZB===B&&(it=B.items.find(x=>x.st==='wait'));){let im=null;try{im=await readImage(it.file);await zbAnalyze(im,it);zbAuto(it)}catch(e){it.st='bad'}freeImg(im);if(zbMine())drawZb();await new Promise(r=>setTimeout(r,0))}}
  finally{B.reading=false}}
// その QR が もう 入っている カード（マイコーデは のぞく）
function zbAt(qr){if(ZB_AT_OF!==COORDS){ZB_AT_OF=COORDS;ZB_AT=new Map();zbPool().forEach(c=>qrs(c).forEach(x=>{const k=mixQr(x);if(!k)return;if(!ZB_AT.has(k))ZB_AT.set(k,[]);ZB_AT.get(k).push(c.key)}))}return ZB_AT.get(qr)||[]}
const zbPool=()=>COORDS.filter(c=>c.series!=='マイコーデ'&&c.series!==CHARA_SER);
// 読んだ QR が もう 1つの カードに 入っているなら、その カードに 決める（じぶんで かえられる）
function zbAuto(it){if(it.to)return;const ks=[...new Set(it.qs.flatMap(q=>zbAt(q.qr)))].filter(k=>COORD_BY[k]&&!COORD_BY[k].loose);if(ks.length===1){it.to=ks[0];it.auto=true}}
const zbNew=k=>ZB.news.find(n=>n.k===k),zbCard=k=>COORD_BY[k]||null;
const zbLook=k=>(ZB.items.find(x=>x.to===k&&x.look)||{}).look||ZB.items.filter(x=>x.to===k).flatMap(x=>x.qs).map(q=>q.pic).find(Boolean)||'';
// 入れない わけ（'' なら 入れる）
function zbWhy(B,it,q){if(q.sent)return '';   // QR は 入ったが アイテムの絵が まだ
  if(q.qr&&isSaveQr(q.qr))return 'セーブデータの QR';if(it.to&&zbAt(q.qr).includes(it.to))return 'もう入っています';
  if(q.same&&q.off)return partLabel(q.same.part||'')+'と 同じQR';if(q.off)return q.miss?'読めません':'入れない';
  for(const x of B.items){if(x.to!==it.to)continue;for(const y of x.qs){if(y===q)return '';if(!y.off&&y.qr===q.qr&&it.to)return '同じQRが 上に あります'}}return ''}
const zbOn=(B,it)=>it.qs.filter(q=>!zbWhy(B,it,q));
const zbOk=B=>B.items.filter(x=>x.st==='ok');
function zbTile(B,it,q){const why=zbWhy(B,it,q),need=!why&&!q.part;return `<button class="zbq${why?' off':''}${need?' need':''}" data-q="${q.id}"><span class="zbqi">${q.pic?`<img src="${esc(q.pic)}" alt="">`:''}<img src="${esc(q.loc||'')}" alt="QR"></span><b>${need?'どのパーツ？':esc(partLabel(q.part)||'QR')}</b>${why?`<small>${esc(why)}</small>`:q.guess?'<small>たしかめてね</small>':''}</button>`}
function drawZb(){const B=ZB;if(!B)return;const y=$('zbl')?$('zbl').scrollTop:B.y||0,ok=zbOk(B);
  const row=it=>`<div class="zbi" data-z="${it.id}"><div class="zbr"><span class="zbp">${it.pic?`<img src="${esc(it.pic)}" alt="えらんだ画像">`:ic('camera')}</span><div class="zbqs">${it.st==='wait'?`<p class="hint">${B.reading?'よみとり中…':'まっています'}</p>`:it.st==='bad'?'<p class="zbng">画像を 開けませんでした</p>':it.st==='noqr'?'<p class="zbng">QRが 見つかりません（1つずつ 入れるほうで ためしてね）</p>':it.qs.map(q=>zbTile(B,it,q)).join('')}</div><button class="blx" aria-label="この画像を はずす">${ic('x')}</button></div>
      ${it.st==='ok'?`<button class="blwho${it.to?'':' no'}" data-to="1">${ic('cards')}<b>${it.to?'カードを かえる':'どの カード？'}</b>${ic('pen')}</button>`:''}${it.err?`<p class="zbng">${esc(it.err)}</p>`:''}</div>`;
  const keys=[...new Set(ok.map(x=>x.to).filter(Boolean))],of=k=>ok.filter(x=>x.to===k),dex=keys.filter(zbCard),neu=keys.filter(k=>!zbCard(k)),rest=B.items.filter(x=>!(x.st==='ok'&&x.to));
  const grp=k=>{const c=zbCard(k),n=zbNew(k),l=of(k),cnt=l.reduce((a,x)=>a+zbOn(B,x).length,0),lk=c?'':zbLook(k),nm=c?nameOf(c)||c.name||'名前なし':n.name||'名前なし',sub=c?[serLabel(c.series),c.chara].filter(Boolean).join('・'):n.chara||'キャラなし';
    return `<section class="zbg" data-k="${esc(k)}"><div class="zbh"><span class="zbt">${c?picTag(c,''):lk?`<img src="${esc(picUrl(lk))}" alt="">`:ic('cards')}</span><div><b>${esc(nm)}</b><small>${esc(sub)}</small><em>${cnt?`QRを ${cnt}こ ${c?'足す':'入れる'}`:'入れるQRは ありません'}${l.some(x=>x.auto)?'・同じQRの カード':''}</em></div>${c?'':`<button class="slbtn" data-ed="1" aria-label="新しいカードの 名前と 絵を なおす">${ic('pen')}</button>`}</div>${l.map(row).join('')}</section>`};
  sheet(`<div class="blk zbk"><div class="blhd"><h3>図鑑に まとめて入れる</h3></div><p class="blst" id="zbst" aria-live="polite"></p><div class="blbar"><i id="zbbar"></i></div>
    <div class="bll" id="zbl">${rest.length?`<h4>${keys.length?'まだ 決めていない 画像':'えらんだ 画像'}</h4>${rest.map(row).join('')}`:''}${dex.length?`<h4>もう ある カードに QRを 足す（カードは ふえません）</h4>${dex.map(grp).join('')}`:''}${neu.length?`<h4>新しいカードを 作る</h4>${neu.map(grp).join('')}`:''}</div>
    <div class="row"><button id="zbno">やめる</button><button class="ok" id="zbok"></button></div></div>`,()=>{
    const box=$('zbl'),keep=()=>{B.y=box.scrollTop};box.scrollTop=y;B.y=y;zbFoot(B);
    box.onclick=e=>{if(B.busy)return;const r=e.target.closest('.zbi'),it=r&&B.items.find(x=>x.id===r.dataset.z);keep();
      if(e.target.closest('[data-ed]')){zbForm(B,e.target.closest('.zbg').dataset.k,drawZb);return}
      if(!it)return;if(e.target.closest('.blx')){B.items=B.items.filter(x=>x!==it);if(!B.items.length){ZB=null;closeSheet()}else drawZb();return}
      if(e.target.closest('[data-to]')){zbPick(B,[it]);return}
      const t=e.target.closest('.zbq');if(t)zbPart(B,it,it.qs.find(q=>q.id===t.dataset.q))};
    $('zbno').onclick=()=>{if(B.busy){closeSheet();return}ZB=null;closeSheet();toast('やめました',6000,{fn:()=>{ZB=B;drawZb();zbReadAll(B)}})};
    $('zbok').onclick=()=>{keep();const l=zbOk(B).filter(x=>!x.to);if(l.length){zbPick(B,l);return}
      for(const it of zbOk(B)){const q=zbOn(B,it).find(q=>!q.part);if(q){zbPart(B,it,q,true);return}}zbSave(B)}})}
function zbFoot(B){if(!zbMine())return;const n=B.items.length,wait=B.items.filter(x=>x.st==='wait').length,ok=zbOk(B),lack=ok.filter(x=>!x.to).length,on=ok.flatMap(x=>zbOn(B,x)),np=on.filter(q=>!q.part).length;
  $('zbst').textContent=B.busy?B.msg:wait?`よみとり中… ${n-wait} / ${n}`:B.msg||(lack?`${n}まい よみました。どの カードの QRか えらんでね`:np?'つぎに パーツを えらんでね':'この 分けかたで いい？');
  $('zbbar').style.width=(B.busy?(B.done||0)/(B.total||1):(n-wait)/n)*100+'%';
  const b=$('zbok');b.disabled=B.busy||!!wait||!ok.length||(!lack&&!on.length);b.textContent=B.busy?'入れています…':wait?'よみとり中…':lack?`どの カード？（${lack}まい）`:np?`パーツを えらぶ（${np}こ）`:`QRを ${on.length}こ 入れる`}
// どの カード？：1まいずつ。名前・キャラで さがして 絵を おす。なければ 新しいカード
function zbPick(B,its){let i=0,q='',who='',io=null,l=[];const stop=()=>{if(io){io.stop&&io.stop();io=null}},whos=[...new Set([...CHARA_BY['おねがいアイプリ'],...CHARA_BY['ひみつのアイプリ'],...MOB_CHARAS,...CHARA_BY['ワッチャプリマジ']])],pool=zbPool().filter(c=>!c.loose);
  const next=()=>{stop();i++;q='';if(i>=its.length)drawZb();else draw()};
  const cell=(x,k)=>{const nw=x.k,nm=nw?x.name||'さっきの 新しいカード':nameOf(x)||x.name||'名前なし',lk=nw?zbLook(x.k):'';return `<button class="mpi rpi" data-i="${k}">${nw?`<span class="sleeve">${lk?`<img src="${esc(picUrl(lk))}" alt="">`:''}</span>`:relPic(x)}<b>${esc(nm)}</b><small>${esc(nw?'新しいカード':x.chara||grpTag(x))}</small></button>`};
  const fill=()=>{stop();const w=charaKey(who),used=q||who?[]:[...new Set(B.items.map(x=>x.to).filter(Boolean))].map(k=>zbCard(k)||zbNew(k)).filter(Boolean);
    l=[...used,...pool.filter(c=>!used.includes(c)&&(!who||charaKey(baseChara(c.chara))===w)&&qHit(c,q))];io=pickFill($('zbpl'),l,cell);
    $('zbwho').querySelectorAll('[data-w]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.w===who))};
  const draw=()=>{const it=its[i];sheet(`<div class="blk rpk zbpk"><div class="blph"><img src="${esc(it.pic)}" alt="えらんだ画像"><div><h3>どの カード？</h3><small>${its.length>1?`${i+1} / ${its.length}まい`:'おすと きまります'}</small></div><button class="blpx" id="zbpx" aria-label="もどる">${ic('x')}</button></div>
      <div class="zbwho" id="zbwho">${whos.map(n=>`<button class="opt" data-w="${esc(n)}" aria-pressed="false">${esc(n)}</button>`).join('')}</div>
      <div><input class="field" type="search" id="zbq" placeholder="なまえを 2〜3文字" autocomplete="off" aria-label="カードをさがす"></div><div class="mplist" id="zbpl"></div>
      <div class="row"><button class="ok" id="zbneu">${ic('plus')}ここに ない → 新しいカード</button></div></div>`,()=>{fill();
      $('zbq').oninput=e=>{q=e.target.value;fill()};bindClear($('zbq'));$('zbpx').onclick=()=>{stop();drawZb()};
      $('zbwho').onclick=e=>{const b=e.target.closest('[data-w]');if(b){who=who===b.dataset.w?'':b.dataset.w;fill()}};
      $('zbpl').onclick=e=>{const b=e.target.closest('.rpi');if(!b)return;const x=l[+b.dataset.i];it.to=x.k||x.key;it.auto=false;next()};
      $('zbneu').onclick=()=>{stop();const k='NEW:'+it.id,c=CHARAS.find(n=>n===who)||'';if(!zbNew(k))B.news.push({k,name:'',chara:c,series:zbSer(c)});it.to=k;it.auto=false;zbForm(B,k,next)}})};
  draw()}
const zbSer=n=>['おねがいアイプリ','ひみつのアイプリ','ワッチャプリマジ'].find(s=>CHARA_BY[s].includes(n))||'おねがいアイプリ';
// 新しいカードの 名前・キャラ・絵（どれも あとで なおせる）
function zbForm(B,k,done){const n=zbNew(k),it=B.items.find(x=>x.to===k&&x.look)||null;if(!n)return done();
  const keep=()=>{n.name=$('zbn').value.trim();const x=$('zbcx').value.trim();if(x)n.chara=x};
  const draw=()=>{const lk=zbLook(k);sheet(`<h3>新しいカード</h3><div class="zbf"><span class="zbfp">${lk?`<img src="${esc(picUrl(lk))}" alt="カードの絵">`:ic('cards')}</span><div>${it?`<button class="slbtn" id="zbcut">${ic('pen')}絵を なおす</button>`:''}<input class="field" id="zbn" type="text" autocomplete="off" value="${esc(n.name)}" placeholder="なまえ（なくてもOK）" aria-label="カードの なまえ"></div></div>
      <h4>シリーズ</h4><div class="opts" id="zbs">${ADD_SERIES.map(s=>`<button class="opt" data-v="${s}" aria-pressed="${n.series===s}">${esc(serLabel(s))}</button>`).join('')}</div>
      <h4>キャラ</h4><div class="opts" id="zbc">${[...new Set([...(CHARA_BY[n.series]||CHARAS),...(n.chara?[n.chara]:[])])].map(c=>`<button class="opt" data-v="${esc(c)}" aria-pressed="${n.chara===c}">${esc(c)}</button>`).join('')}</div>
      <input class="field sm" id="zbcx" style="min-height:44px;margin-top:6px" type="text" autocomplete="off" placeholder="ほかのキャラ（なまえを入れる）" aria-label="ほかのキャラ">
      <div class="row"><button class="ok" id="zbfo">これでOK</button></div>`,()=>{
      $('zbs').onclick=e=>{const b=e.target.closest('.opt');if(b){keep();n.series=b.dataset.v;draw()}};$('zbc').onclick=e=>{const b=e.target.closest('.opt');if(b){keep();n.chara=n.chara===b.dataset.v?'':b.dataset.v;draw()}};
      $('zbfo').onclick=()=>{keep();done()};
      if($('zbcut'))$('zbcut').onclick=async()=>{keep();const im=await zbOpen(it);if(!im)return;const m=await zbMask(im,it.qs);freeImg(im);zbCut('カードの絵を なおす',m.im,it.lbox,null,(b,cr)=>{it.lbox=b;it.look=fcPicOut(cr);draw()},draw)}})};
  draw()}
async function zbOpen(it){try{return await readImage(it.file)}catch(e){toast('画像を開けませんでした');return null}}
// 切りぬき（動かす・大きさ・まわす）。b＝0〜1。turn が あれば 90度ずつ まわせる
function zbCut(ttl,im,b,turn,ok,back){let cr=zbCr(im,b);
  const now=()=>{const s=cr.base*cr.z,W=im.naturalWidth,H=im.naturalHeight;return zbFit({x:.5-(cr.x+cr.S/2)/s/W,y:.5-(cr.y+cr.S*cr.R/2)/s/H,w:cr.S/s/W,h:cr.S*cr.R/s/H})};
  sheet(`<h3>${ttl}</h3><div class="svform"><div class="crop fcrop" id="zbcrop" style="aspect-ratio:1/${cr.R}"><img alt=""></div><input type="range" id="fczoom" min="1" max="${Math.max(4,cr.z*2).toFixed(1)}" step="0.01" value="${cr.z}" aria-label="画像の大きさ">
      <div class="fcbtns">${turn?`<button class="slbtn" id="zbrot">${ic('undo')}まわす</button>`:''}<button class="slbtn" data-w="1.25">ひろく</button><button class="slbtn" data-w=".8">せまく</button></div></div><div class="row"><button id="zbcb">もどる</button><button class="ok" id="zbco">この 絵にする</button></div>`,()=>{
    const z=bindCrop($('zbcrop'),cr);$('fczoom').oninput=e=>z(+e.target.value);
    $('sheet').querySelectorAll('[data-w]').forEach(x=>x.onclick=()=>{const n=now(),k=+x.dataset.w,w=Math.min(1,n.w*k),h=Math.min(1,n.h*k);zbCut(ttl,im,zbFit({x:Math.max(0,Math.min(1-w,n.x+(n.w-w)/2)),y:Math.max(0,Math.min(1-h,n.y+(n.h-h)/2)),w,h}),turn,ok,back)});
    if(turn)$('zbrot').onclick=async()=>{const n=zbTurn(now());zbCut(ttl,await turn(),n,turn,ok,back)};
    $('zbcb').onclick=back;$('zbco').onclick=()=>ok(now(),cr)})}
// QR 1こ：どのパーツ？・アイテムの絵・入れない。all＝つぎの まだの ものへ つづける
function zbPart(B,it,q,all){if(!q)return;const why=zbWhy(B,it,q),locked=/^(もう入って|セーブ)/.test(why);
  const next=()=>{if(all)for(const x of zbOk(B)){const y=zbOn(B,x).find(y=>!y.part);if(y){zbPart(B,x,y,true);return}}drawZb()};
  sheet(`<h3>どの パーツの QR？</h3><div class="zbqb">${q.pic?`<img src="${esc(q.pic)}" alt="アイテムの絵">`:''}<img src="${esc(q.loc||'')}" alt="画像の QR">${q.pic?'':`<img src="${esc(it.pic)}" alt="えらんだ画像">`}</div>
    ${why?`<p class="zbng">${esc(why)}${q.miss?'（パーツを えらぶと 写真のまま 入れます）':''}</p>`:''}
    <div class="opts" id="zbpo">${ZB_OPT.map(p=>`<button class="opt" data-v="${p}" aria-pressed="${q.part===p}">${partLabel(p)}</button>`).join('')}</div>
    <div class="fcbtns"><button class="slbtn" id="zbpc">${ic('pen')}${q.pic?'絵を なおす':'アイテムの絵を つける'}</button>${q.pic?`<button class="slbtn" id="zbpd">${ic('x')}絵を つけない</button>`:''}</div>
    <div class="row"><button id="zbpb">もどる</button>${locked||q.off&&q.miss?'':`<button id="zbpx2">${q.off?'この QRも 入れる':'この QRは 入れない'}</button>`}</div>`,()=>{
    $('zbpo').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;q.part=b.dataset.v;q.guess=false;if(q.miss)q.off=false;next()};
    $('zbpb').onclick=()=>drawZb();if($('zbpx2'))$('zbpx2').onclick=()=>{q.off=!q.off;next()};if($('zbpd'))$('zbpd').onclick=()=>{q.pic='';zbPart(B,it,q,all)};
    $('zbpc').onclick=async()=>{const im=await zbOpen(it);if(!im)return;if(!q.box){q.rot=0;q.box=zbFit(q.x>.5?zbItemBox(q,0):{x:q.x+q.w*.8,y:q.y-q.h*1.1,w:q.w*1.3,h:q.h*1.2})}
      let rot=q.rot||0;const back=()=>{freeImg(im);zbPart(B,it,q,all)};
      zbCut('アイテムの絵を なおす',await zbRotIm(im,rot),q.box,()=>{rot=(rot+90)%360;return zbRotIm(im,rot)},(b,cr)=>{q.box=b;q.rot=rot;q.pic=zbItemPic(cr);back()},back)}})}
// 保存：QR 1こ＝1行（link＝もう ある カード）＋ アイテムの絵 1行。id は 同じなので やり直しても 2重に ならない
async function zbSave(B){if(B.busy)return;const used=new Set(),rows=[];
  zbOk(B).forEach(it=>{it.err='';const c=zbCard(it.to),n=zbNew(it.to);if(!c&&!n)return;if(n&&!n.save)n.save=zbName(B,n);
    zbOn(B,it).forEach(q=>{if(q.saved)return;const base={series:c?SER_OF[c.series]||'そのほか':n.series,coord:c?c.name||'':n.save,chara:c?baseChara(c.chara):n.chara,photo:'',group:'',ch:false};
      const p={...base,id:q.id,name:(c?nameOf(c)||c.name||'':n.save)+' '+partLabel(q.part),part:q.part,link:c&&!q.sent?linkFor(c,q.part,used):'',qr:q.qr,thumb:''};
      if(q.sent);else if(n&&!n.done&&!rows.some(r=>r.n===n)){p.thumb=zbLook(it.to);rows.push({it,q,p,n})}else rows.push({it,q,p});
      if(q.pic&&q.part!=='カード')rows.push({it,q,p:{...base,id:q.id+'p',name:p.name,part:'絵',link:'mine:'+q.id,qr:'',thumb:q.pic},pic:true})})});
  if(!rows.length)return;B.busy=true;B.total=rows.length;B.done=0;const say=()=>{B.msg=`入れています… ${B.done} / ${B.total}`;zbFoot(B)};say();const hit=new Set();
  let ng=0;try{await addRows(rows.map(r=>r.p),(k,id,e)=>{const r=rows[k];B.done++;if(!id){ng++;r.it.err=e;return}
      hit.add(r.it.to);if(!r.pic){r.q.sent=true;if(r.n)r.n.done=true}else r.q.sentPic=true;S.added=[...(S.added||[]).filter(a=>a.id!==r.p.id),{...r.p,created:Date.now()}]},()=>{cacheAdded();say()});B.msg=''}
  catch(e){ng++;B.msg='電波を たしかめて、もう一度 おしてください'}
  const okQ=[...new Set(rows.map(r=>r.q))].filter(q=>q.sent&&(!q.pic||q.part==='カード'||q.sentPic));okQ.forEach(q=>{q.saved=true;q.off=true;if(!q.guess&&q.sig&&q.part)sigLearn(q.sig,q.part,'aipri5-parts')});
  B.items=B.items.filter(it=>!(it.st==='ok'&&it.to&&it.qs.every(q=>q.saved||zbWhy(B,it,q))));B.items.forEach(it=>{it.qs=it.qs.filter(q=>!q.saved)});
  const names=B.news.filter(n=>n.done);B.busy=false;if(hit.size)build();
  // 途中まで 入った 新しいカードは、つぎから「もう ある カード」
  names.forEach(n=>{const c=COORDS.find(x=>isNewCard(x)&&x.series===serKey(n.series)&&norm(x.name)===norm(n.save));if(c)B.items.forEach(it=>{if(it.to===n.k)it.to=c.key})});
  const left=B.items.filter(x=>x.st==='ok').length,open=zbMine();if(!left){if(ZB===B)ZB=null;if(open)closeSheet()}else if(open)drawZb();
  if(hit.size)refresh();const one=[...hit].map(k=>zbCard(k)||COORDS.find(x=>names.some(n=>n.k===k&&isNewCard(x)&&norm(x.name)===norm(n.save))));
  if(!left&&open&&one.length===1&&one[0]){shown=[one[0]];openView(0);U.revealKey=one[0].key}
  toast(ng?'入れられなかった ものが あります。もう一度 おしてください':`${hit.size}まいの カードに QRを ${okQ.length}こ 入れました`,3600)}
// 新しいカードの 名前：前からの カード・いっしょに 作る カードと かさならないように
function zbName(B,n){const base=n.name||'名前なし',t=new Set(B.news.filter(x=>x!==n&&x.save&&x.series===n.series).map(x=>norm(x.save)));let nm=uniqueMineName(base,n.series),i=2;while(t.has(norm(nm)))nm=uniqueMineName(base+' '+(i++),n.series);return nm}
