// ==== src/js/16-qr-read.js：画像から QR を読む（jsQR・読みこみなおし ensureJsQR・白黒にしてもう一度・切りぬき）・パーツの名前（ALL_QP・partBase・partLabel） ====
function readImage(file){return new Promise((res,rej)=>{const url=URL.createObjectURL(file);const im=new Image();im.onload=()=>res(im);im.onerror=rej;im.src=url})}
// ㉚ QR を読む部品（jsQR・CDN）が読みこめていないときは、もう一度だけ読みこむ。だめなら false
// （false でも、タップの切りぬき・写真のまま入れる は使える。黙って「読みとり中…」で止めない）
let JSQR_P=null;
// URL はページの <script>（template.html）と同じものを使う（sw.js の SHELL にも同じ URL）。decodeAllPlus・decodeAt はここを待つ
function ensureJsQR(){if(typeof jsQR==='function')return Promise.resolve(true);
  const t0=[...document.scripts].find(x=>/jsqr/i.test(x.src||'')&&!x.dataset.retry);if(!t0)return Promise.resolve(false);
  if(!JSQR_P)JSQR_P=new Promise(res=>{let done=false;const s=document.createElement('script');s.dataset.retry='1';
    const fin=v=>{if(done)return;done=true;clearTimeout(tm);if(!v){JSQR_P=null;s.remove()}res(v)};
    const tm=setTimeout(()=>fin(typeof jsQR==='function'),8000);
    s.onload=()=>fin(typeof jsQR==='function');s.onerror=()=>fin(false);s.src=t0.src;document.head.appendChild(s)});
  return JSQR_P}
// 画像の中のQRをぜんぶ読む。1まい全体・2×2・3×3（大きい画像は4×4）に分けて読み、
// 小さい画像は拡大、うすい画像はコントラストを上げてもう一回読む
function decodeAll(im){
  const found=[];if(typeof jsQR!=='function')return found;
  const W=im.naturalWidth,H=im.naturalHeight;
  const grids=[1,2,3];if(Math.max(W,H)>=1800)grids.push(4);
  for(const filt of ['','grayscale(1) contrast(1.8)']){
    for(const n of grids)for(let i=0;i<n;i++)for(let j=0;j<n;j++){const s=1/n,o=n>1?s*0.25:0;
      const rx0=Math.max(0,j*s-o),ry0=Math.max(0,i*s-o),rx1=Math.min(1,(j+1)*s+o),ry1=Math.min(1,(i+1)*s+o);
      const sw=(rx1-rx0)*W,sh=(ry1-ry0)*H,sc=Math.min(3,1100/Math.max(sw,sh)),w=Math.max(1,Math.round(sw*sc)),h=Math.max(1,Math.round(sh*sc));
      const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d',{willReadFrequently:true});
      g.fillStyle='#fff';g.fillRect(0,0,w,h);g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';if(filt)g.filter=filt;g.drawImage(im,rx0*W,ry0*H,sw,sh,0,0,w,h);g.filter='none';
      // もう読んだQRは白くぬって、ほかのQRを読みやすくする
      for(const f of found){const fx=(f.x-rx0)/(rx1-rx0)*w,fy=(f.y-ry0)/(ry1-ry0)*h,fs=Math.max(f.w/(rx1-rx0)*w,f.h/(ry1-ry0)*h)*0.75;
        if(fx>-fs&&fy>-fs&&fx<w+fs&&fy<h+fs){g.fillStyle='#fff';g.fillRect(fx-fs,fy-fs,fs*2,fs*2)}}
      for(let k=0;k<6;k++){
        const r=jsQR(g.getImageData(0,0,w,h).data,w,h,{inversionAttempts:'attemptBoth'});
        if(!r||!r.location)break;
        const L=r.location,pts=[L.topLeftCorner,L.topRightCorner,L.bottomLeftCorner,L.bottomRightCorner];
        const x0=Math.min(...pts.map(p=>p.x)),x1=Math.max(...pts.map(p=>p.x)),y0=Math.min(...pts.map(p=>p.y)),y1=Math.max(...pts.map(p=>p.y));
        const pad=Math.max(x1-x0,y1-y0)*0.22+4;
        g.fillStyle='#fff';g.fillRect(x0-pad,y0-pad,x1-x0+pad*2,y1-y0+pad*2);
        if(r.binaryData&&r.binaryData.length){const q=btoa(String.fromCharCode(...r.binaryData));
          if(!found.some(f=>f.qr===q))found.push({qr:q,x:rx0+(x0+x1)/2/w*(rx1-rx0),y:ry0+(y0+y1)/2/h*(ry1-ry0),w:(x1-x0)/w*(rx1-rx0),h:(y1-y0)/h*(ry1-ry0)})}
      }
    }
  }
  found.sort((a,b)=>Math.abs(a.y-b.y)>0.12?a.y-b.y:a.x-b.x);
  return found;
}
// うすい写真・ぼやけた画像用の読みとり：小さめに縮めたり、まわりとくらべて白黒をはっきりさせたりして読む
// （ふつうの読みとりより見つけられるQRが多い。重いので、少しずつ休みながら）
function qrGray(d){const n=d.length/4,a=new Float32Array(n);for(let i=0;i<n;i++)a[i]=d[i*4]*0.299+d[i*4+1]*0.587+d[i*4+2]*0.114;return a}
function qrAdaptive(a,w,h,r,c){const W=w+1,S=new Float64Array(W*(h+1));for(let y=0;y<h;y++){let row=0;for(let x=0;x<w;x++){row+=a[y*w+x];S[(y+1)*W+x+1]=S[y*W+x+1]+row}}
  const o=new Uint8ClampedArray(w*h*4);for(let y=0;y<h;y++){const y0=Math.max(0,y-r),y1=Math.min(h,y+r+1);for(let x=0;x<w;x++){const x0=Math.max(0,x-r),x1=Math.min(w,x+r+1);
    const m=(S[y1*W+x1]-S[y0*W+x1]-S[y1*W+x0]+S[y0*W+x0])/((x1-x0)*(y1-y0)),v=a[y*w+x]<m-c?0:255,k=(y*w+x)*4;o[k]=o[k+1]=o[k+2]=v;o[k+3]=255}}return o}
// 画像の一部（rx0..rx1, ry0..ry1 は 0〜1）を、いくつかの大きさ・白黒のしかたで読む。見つけたものを found に足す
function qrScanRegion(im,[rx0,ry0,rx1,ry1],targets,found,maxEach){if(typeof jsQR!=='function')return 0;
  const W=im.naturalWidth,H=im.naturalHeight,sw=(rx1-rx0)*W,sh=(ry1-ry0)*H;let hit=0;
  for(const target of targets){
    const sc=target/Math.max(sw,sh);if(sc>4)continue;const w=Math.max(1,Math.round(sw*sc)),h=Math.max(1,Math.round(sh*sc));
    const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d',{willReadFrequently:true});
    g.fillStyle='#fff';g.fillRect(0,0,w,h);g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(im,rx0*W,ry0*H,sw,sh,0,0,w,h);
    for(const f of found){const fx=(f.x-rx0)/(rx1-rx0)*w,fy=(f.y-ry0)/(ry1-ry0)*h,fs=Math.max(f.w/(rx1-rx0)*w,f.h/(ry1-ry0)*h)*0.75;g.fillStyle='#fff';g.fillRect(fx-fs,fy-fs,fs*2,fs*2)}
    const d=g.getImageData(0,0,w,h).data,a=qrGray(d);
    const modes=[[d,'attemptBoth'],[qrAdaptive(a,w,h,Math.max(4,Math.round(Math.max(w,h)/30)),4),'dontInvert'],[qrAdaptive(a,w,h,Math.max(6,Math.round(Math.max(w,h)/14)),4),'dontInvert']];
    for(const [px0,inv] of modes){let px=px0;
      for(let k=0;k<(maxEach||4);k++){
        const r=jsQR(px,w,h,{inversionAttempts:inv});
        if(!r||!r.location||!r.binaryData||!r.binaryData.length)break;
        const q=btoa(String.fromCharCode(...r.binaryData));
        const L=r.location,xs=[L.topLeftCorner.x,L.topRightCorner.x,L.bottomLeftCorner.x,L.bottomRightCorner.x],ys=[L.topLeftCorner.y,L.topRightCorner.y,L.bottomLeftCorner.y,L.bottomRightCorner.y];
        const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
        if(!found.some(f=>f.qr===q)){found.push({qr:q,x:rx0+(x0+x1)/2/w*(rx1-rx0),y:ry0+(y0+y1)/2/h*(ry1-ry0),w:(x1-x0)/w*(rx1-rx0),h:(y1-y0)/h*(ry1-ry0)});hit++}
        const pad=Math.max(x1-x0,y1-y0)*0.22+4;px=new Uint8ClampedArray(px);
        for(let y=Math.max(0,Math.floor(y0-pad));y<Math.min(h,Math.ceil(y1+pad));y++)for(let x=Math.max(0,Math.floor(x0-pad));x<Math.min(w,Math.ceil(x1+pad));x++){const kk=(y*w+x)*4;px[kk]=px[kk+1]=px[kk+2]=255}
      }
    }
  }
  return hit;
}
const qrSort=l=>l.sort((a,b)=>Math.abs(a.y-b.y)>0.12?a.y-b.y:a.x-b.x);
// 画像の中のQRをぜんぶ読む（ふつうの読みとりで足りないところを、つよい読みとりでおぎなう）
async function decodeAllPlus(im,onStep){await ensureJsQR();
  const found=[];if(typeof jsQR!=='function')return found;
  const tasks=[];for(const n of [1,2,3])for(let i=0;i<n;i++)for(let j=0;j<n;j++){const s=1/n,o=n>1?s*0.3:0;
    tasks.push([Math.max(0,j*s-o),Math.max(0,i*s-o),Math.min(1,(j+1)*s+o),Math.min(1,(i+1)*s+o)])}
  let k=0;for(const t of tasks){if(onStep)onStep(++k,tasks.length+1);await new Promise(r=>setTimeout(r,0));qrScanRegion(im,t,[320,480,640],found)}
  // 大きい画像や、まだ1つも見つからないときは、前からの読みとりでもさがす
  if(!found.length||Math.max(im.naturalWidth,im.naturalHeight)>=1800){if(onStep)onStep(tasks.length+1,tasks.length+1);await new Promise(r=>setTimeout(r,0));
    decodeAll(im).forEach(f=>{if(!found.some(x=>x.qr===f.qr))found.push(f)})}
  return qrSort(found);
}
// スクショの中の QR をつよく読む（Webフレンドコード・セーブカード）。読めなければ白黒にしてもう一度（editFc・readSlot で共通）
// 15a：readSlot は 2026-12-10l に消えた decodeQuick を呼んでいて、いつも「読みとれませんでした」になっていた
async function decodeShot(im){let got=await decodeAllPlus(im,()=>{});
  if(!got.length)for(const bb of [0,-30,30]){const cl=await cleanImage(im,bb);if(cl){got=await decodeAllPlus(cl,()=>{});if(got.length)break}}
  return got}
// タップしたところのまわりを、いろいろな広さで読む（ぼやけたQR用）
async function decodeAt(im,nx,ny){await ensureJsQR();
  const W=im.naturalWidth,H=im.naturalHeight,m=Math.min(W,H);
  for(const f of [0.22,0.3,0.4,0.55,0.75]){await new Promise(r=>setTimeout(r,0));
    const z=m*f,x0=Math.max(0,Math.min(W-z,nx*W-z/2)),y0=Math.max(0,Math.min(H-z,ny*H-z/2));
    const found=[];qrScanRegion(im,[x0/W,y0/H,(x0+z)/W,(y0+z)/H],[240,320,420,560],found,1);
    if(found.length){const c=found.sort((a,b)=>Math.hypot(a.x-nx,a.y-ny)-Math.hypot(b.x-nx,b.y-ny))[0];return c}}
  return null;
}
// 読めないQRを「写真のまま」入れるための切りぬき（シートに入るよう、大きさと画質を調整）
// ⑯ QRのクリーニング：白黒にして、明るさとコントラストをそろえ、文字のにじみをへらした画像を作る
function cleanImage(im,bias){return new Promise(res=>{
  const W=im.naturalWidth,H=im.naturalHeight,sc=Math.min(1,1800/Math.max(W,H)),w=Math.round(W*sc),h=Math.round(H*sc);
  const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,w,h);g.drawImage(im,0,0,w,h);   // ㉚ 透過PNG の透明は白に（黒になって読めなかった）
  const d=g.getImageData(0,0,w,h),a=d.data,hist=new Uint32Array(256),n=w*h,gy=new Uint8ClampedArray(n);
  for(let i=0,j=0;j<n;i+=4,j++){const v=(a[i]*299+a[i+1]*587+a[i+2]*114)/1000|0;gy[j]=v;hist[v]++}
  let lo=0,hi=255,acc=0;for(let v=0;v<256;v++){acc+=hist[v];if(acc>n*0.02){lo=v;break}}acc=0;for(let v=255;v>=0;v--){acc+=hist[v];if(acc>n*0.02){hi=v;break}}
  const sp=Math.max(1,hi-lo),th=128+(bias||0);
  for(let i=0,j=0;j<n;i+=4,j++){let v=(gy[j]-lo)*255/sp;v=v<th?0:255;a[i]=a[i+1]=a[i+2]=v;a[i+3]=255}
  g.putImageData(d,0,0);const out=new Image();out.onload=()=>res(out);out.onerror=()=>res(null);out.src=cv.toDataURL('image/png')})}
function photoQrCrop(im,nx,ny,f){
  const W=im.naturalWidth,H=im.naturalHeight,z=Math.min(W,H)*f,x0=Math.max(0,Math.min(W-z,nx*W-z/2)),y0=Math.max(0,Math.min(H-z,ny*H-z/2));
  for(const [px,qq] of [[640,0.88],[520,0.82],[420,0.78],[340,0.72]]){const s=Math.min(1,px/z),w=Math.round(z*s);
    const cv=document.createElement('canvas');cv.width=w;cv.height=w;const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,w,w);g.imageSmoothingQuality='high';g.drawImage(im,x0,y0,z,z,0,0,w,w);
    const u=cv.toDataURL('image/jpeg',qq);if(u.length<40000)return u}
  return '';
}
// もとの画像を小さくして、そのQRのところを赤いわくでかこむ（ほかはうすくする）
function locThumb(im,q){
  const W=im.naturalWidth,H=im.naturalHeight,tw=150,th=Math.min(230,Math.round(tw*H/W)),sc=Math.min(tw/W,th/H),w=Math.round(W*sc),h=Math.round(H*sc);
  const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,w,h);
  g.drawImage(im,0,0,w,h);g.fillStyle='rgba(255,255,255,.62)';g.fillRect(0,0,w,h);
  const bw=q.w*w*1.18,bh=q.h*h*1.18,bx=q.x*w-bw/2,by=q.y*h-bh/2;
  g.drawImage(im,(bx/w)*W,(by/h)*H,(bw/w)*W,(bh/h)*H,bx,by,bw,bh);
  g.strokeStyle='#E5004F';g.lineWidth=3;g.strokeRect(bx,by,bw,bh);
  return c.toDataURL('image/jpeg',0.85);
}
function posWord(q){const v=q.y<0.36?'上':q.y>0.64?'下':'まんなか',h=q.x<0.36?'左':q.x>0.64?'右':'';
  return v==='まんなか'?(h?h+'のまんなか':'まんなか'):(h?h+v:v+'のまんなか')}
function photoDataUrl(im){const sc=Math.min(1,900/Math.max(im.naturalWidth,im.naturalHeight));const cv=document.createElement('canvas');
  cv.width=Math.round(im.naturalWidth*sc);cv.height=Math.round(im.naturalHeight*sc);const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,cv.width,cv.height);g.drawImage(im,0,0,cv.width,cv.height);return cv.toDataURL('image/jpeg',0.8)}
function smallPic(im){
  let max=420,u='';
  for(let t=0;t<4;t++){
    const sc=Math.min(1,max/Math.max(im.naturalWidth,im.naturalHeight));const cv=document.createElement('canvas');
    cv.width=Math.round(im.naturalWidth*sc);cv.height=Math.round(im.naturalHeight*sc);const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,cv.width,cv.height);g.drawImage(im,0,0,cv.width,cv.height);
    let q=0.8;u=cv.toDataURL('image/jpeg',q);while(u.length>40000&&q>0.35){q-=0.1;u=cv.toDataURL('image/jpeg',q)}
    if(u.length<=40000)return u;max=Math.round(max*0.75);
  }
  return u.length<=44000?u:'';
}
const SER_OF={'ひみつのアイプリ':'ひみつのアイプリ','おねがいアイプリ':'おねがいアイプリ','ワッチャプリマジ':'ワッチャプリマジ','アイプリバース':'アイプリバース'};
const ADD_GROUPS=['じぶんで追加','ミラクル・イベント','グミ','プロモ・限定','シークレット'];
const ALL_QP=['フルコーデ','アウター','ワンピ','トップス','ボトムス','シューズ','アクセ','カード','フレコ'];
// 「アクセ（黒）」のような自分でつけた名前を外した、もとのパーツ
const pRoot=p=>String(p||'').replace(/[（(].*$/,'');
const partBase=p=>String(p||'').split(':')[0];
const partWho=p=>String(p||'').split(':').slice(1).join(':');
const partLabel=p=>{const b=partBase(p),w=partWho(p);return b==='カード'?'フレンドカード'+(w?'（'+w+'）':''):b==='フレコ'?(w?w+'のWebフレンドコード':'Webフレンドコード'):(p||'QR')};
