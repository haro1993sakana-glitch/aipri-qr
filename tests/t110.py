import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 36a（2026-12-24c）：マイキャラの一覧は 1タップで 画像＋大きい QR（openScan）・下スワイプで 関連・おすと とじずに 入れかわる。390×844 ほか・タッチあり
import asyncio,json
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
OK=[]
def ck(name,cond,info=''):
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info,flush=True)
def apart(a,b):return a[2]<=b[0]+0.5 or b[2]<=a[0]+0.5 or a[3]<=b[1]+0.5 or b[3]<=a[1]+0.5
BOX="(e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")
        Z="(s=>{const e=document.querySelector(s);if(!e||!e.offsetParent&&getComputedStyle(e).position!=='fixed')return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)})"
        await E("""(()=>{const cv=(w,h,c)=>{const k=document.createElement('canvas');k.width=w;k.height=h;const g=k.getContext('2d');g.fillStyle=c;g.fillRect(0,0,w,h);return k.toDataURL('image/jpeg')};
          const W=(id,coord,chara,o)=>({id,series:'マイキャラ',name:'テストA',coord,part:'フレコ',chara,link:'',qr:btoa('FC-'+id),thumb:cv(420,560,'#f9c'),created:2,...o});
          const M=(id,part,qr)=>({id,series:'マイコーデ',name:'グミの服 '+part,coord:'グミの服',part,chara:'テストA',link:'',qr:btoa(qr),created:4,group:'マイコーデ'});
          S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
          {id:'t110s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-110'),created:1},
          W('a','グミの服','テストA'),W('b','グミの服コーデ','いのり',{thumb:cv(420,560,'#9cf')}),W('c','グミの服','みつき',{thumb:''}),W('d','','テストA'),W('e','なし服','テストA',{qr:'',thumb:''}),
          M('m1','トップス','MY-T'),M('m2','ボトムス','MY-B'),M('m3','シューズ','MY-S')];
          cacheAdded();build();U.tab='coords';U.ser='マイキャラ';mcGo('mine','');refresh()})()""");await pg.wait_for_timeout(400)
        idx=lambda k:E("k=>shown.findIndex(x=>x.key===k||(k==='MC'&&x.series==='マイコーデ'))",k)
        async def tap(k):
            await E("k=>{if(k==='MC')U.tab='mix';else{U.tab='coords';U.ser='マイキャラ'}refresh()}",k);i=await idx(k);await E("i=>document.querySelector(`#mcbox .card[data-i='${i}']`).scrollIntoView({block:'center'})",i);await pg.tap(f'#mcbox .card[data-i="{i}"]')
        READ="""(async()=>{const im=$('scq');await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(im,0,0);const q=jsQR(g.getImageData(0,0,c.width,c.height).data,c.width,c.height);return q?String.fromCharCode(...q.binaryData):''})()"""
        async def fits(name,vh,minqr):
            r=[await E(Z+"('%s')"%s) for s in ('.schd','#scpic','#zoom .holo','#scparts','#screl')]
            hd,pc,ho,pt,rl=r;last=pt or ho
            ck(name+'：× 名前 ⋮ → 画像 → 大きい QR が 1画面に（重ならない・スクロールなし）',hd[1]>=0 and hd[3]<=pc[1] and pc[3]<=ho[1] and ho[3]<=(pt[1] if pt else 9999) and last[3]<=vh and pc[3]-pc[1]>=110 and ho[2]-ho[0]>=minqr and await E("$('zoom').scrollTop")==0,r)
            ck(name+'：下に 関連の 見出しが 見えている',rl[1]<vh-40 and last[3]<=rl[1],[rl,vh])
        # ---- 1. Webフレンドコード：1タップ
        t=await E("(i=>{const t0=performance.now();document.querySelector(`#mcbox .card[data-i='${i}']`).click();const ok=!!$('scq')&&!!$('scq').src;return [ok,Math.round(performance.now()-t0),$('screl').innerHTML]})",await idx('FC:a'))
        ck('おした その場で QR が出る（関連は あとから）',t[0] and t[2]=='',t);await E("closeZoom()")
        await tap('FC:a');await pg.wait_for_timeout(400)
        await fits('Webフレンドコード',844,330)
        ck('QR が 読める（入れたものと同じ）',await E(READ)=='FC-a')
        r=await E("(()=>{const x=$('scq').getBoundingClientRect(),bad=[];for(let i=1;i<10;i++)for(let j=1;j<10;j++){const e=document.elementFromPoint(x.left+x.width*i/10,x.top+x.height*j/10);if(e!==$('scq'))bad.push(e&&e.id)}return [bad.length,getComputedStyle($('scng')).display]})()");ck('QR の上に なにも かぶらない',r==[0,'none'],r)
        r=await E("[...document.querySelectorAll('.schd button')].map(b=>{const x=b.getBoundingClientRect();return Math.min(x.width,x.height)})");ck('× ⋮ は 44px・ほかの ボタンは 出さない',r==[44,44] and await E("!document.querySelector('#zoom .zs')"),r)
        await pg.screenshot(path=_os.path.join(TMP,'t110_fc.png'))
        # ---- 2. 下へ スワイプ → 関連キャラ → その場で 入れかわる
        cdp=await ctx.new_cdp_session(pg)
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':195,'y':650}]})
        for y in range(630,330,-20):
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':195,'y':y}]});await pg.wait_for_timeout(16)
        for _ in range(8):   # 指を とめてから はなす（いきおいが のこると、つぎの タップは スクロールを とめるだけに なる＝ブラウザの ふつうの 動き）
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':195,'y':350}]});await pg.wait_for_timeout(30)
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_timeout(400)
        r=[await E("$('zoom').scrollTop"),await E(Z+"('.relfc .relc')")];ck('1回の スワイプで 関連キャラの 絵が ぜんぶ見える（うしろの一覧は うごかない）',r[0]>0 and await E('scrollY')==0 and r[1] and r[1][3]<=844,r)
        await pg.screenshot(path=_os.path.join(TMP,'t110_rel.png'))
        await E("window.__c=0;new MutationObserver(()=>{if(!$('zoom').classList.contains('open'))window.__c++}).observe($('zoom'),{attributes:true})")
        await pg.tap('.relfc [data-rel="FC:b"]');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('.scnm small').textContent,$('zoom').scrollTop,$('zoom').classList.contains('open'),window.__c]");ck('関連キャラを おすと とじずに いのりの QR・いちばん上',r==['いのり',0,True,0] and await E(READ)=='FC-b',r)
        await pg.tap('.relfc [data-rel="FC:c"]');await pg.wait_for_timeout(300)
        ck('画像のない キャラへ：QR は 出る・画面の中',await E(READ)=='FC-c' and (await E(Z+"('#zoom .holo')"))[3]<=844)
        # ---- 3. マイコーデ：すぐ QR・チップで かえる
        await E("closeZoom()");await tap('MC');await pg.wait_for_timeout(400)
        ck('マイコーデも コーデ画面を はさまない',await E("$('zoom').classList.contains('scan')&&!$('view').classList.contains('open')"))
        r=await E("[...document.querySelectorAll('#scparts button')].map(b=>[b.textContent,b.getAttribute('aria-pressed'),Math.round(b.getBoundingClientRect().height)])")
        ck('QR は 1つだけ・下に パーツの チップ 3つ（44px）',len(r)==3 and all(x[2]>=44 for x in r) and [x[1] for x in r]==['true','false','false'] and await E("document.querySelectorAll('#zoom .holo img').length")==1,r)
        got=[await E(READ)]
        for q in (1,2):
            await pg.tap(f'#scparts [data-q="{q}"]');await pg.wait_for_timeout(150);got.append(await E(READ))
        ck('チップで QR が かわる',sorted(got)==['MY-B','MY-S','MY-T'],got)
        cb=await E(Z+"('#scparts')");ck('チップも 1画面に',cb[3]<=844-40 and cb[0]>=0 and cb[2]<=390,cb)
        await pg.screenshot(path=_os.path.join(TMP,'t110_my.png'))
        await E("(()=>{const x=SCAN,it=qrs(x).filter(hasQr)[1];setNg(x,it,'商標');openScan(COORD_BY[x.key])})()");await pg.wait_for_timeout(200);await pg.tap('#scparts [data-q="1"]')
        ck('「使用不可」の印が ある QR だけ 印が出る',await E("$('scng').textContent==='使用不可'&&getComputedStyle($('scng')).display!=='none'"));await pg.tap('#scparts [data-q="0"]');ck('ほかの QR には 出ない',await E("getComputedStyle($('scng')).display==='none'"))
        # ---- 4. ⋮
        await pg.tap('#zmore');await pg.wait_for_timeout(250)
        r=await E("[...document.querySelectorAll('#sheet .bact')].map(b=>[b.id,Math.round(b.getBoundingClientRect().height)])");ck('⋮：くわしい画面・お気に入り・きょう使う・ごみ箱',[x[0] for x in r]==['zview','zfav','zpin','ztrash'] and all(x[1]>=44 for x in r),r)
        await pg.screenshot(path=_os.path.join(TMP,'t110_menu.png'))
        await pg.tap('#zfav');await pg.wait_for_timeout(200);ck('お気に入り：入る・QR は 出たまま',await E("cstate(SCAN).fav&&$('zfav').getAttribute('aria-pressed')==='true'&&$('zoom').classList.contains('open')"));await pg.tap('#zfav')
        await pg.tap('#zview');await pg.wait_for_timeout(300);ck('くわしい画面へ',await E("$('view').classList.contains('open')&&!$('zoom').classList.contains('open')"));await E("closeView()");await pg.wait_for_timeout(200)
        await tap('FC:a');await pg.tap('#zmore');await pg.wait_for_timeout(200)
        r=await E("[...document.querySelectorAll('#sheet .bact')].map(b=>b.id)");ck('⋮：Webフレンドコードは なおす・きょう使う・ごみ箱',r==['zed','zpin','ztrash'],r)
        await pg.tap('#ztrash');await pg.wait_for_timeout(200);await pg.tap('#dn');await pg.wait_for_timeout(200);ck('ごみ箱：やめる → QR のまま',await E("$('zoom').classList.contains('open')&&S.added.some(a=>a.id==='a')"))
        await pg.tap('#zmore');await pg.tap('#zed');await pg.wait_for_timeout(300);ck('なおす',await E("!!$('fcok')&&!$('zoom').classList.contains('open')"));await E("closeSheet()");await pg.wait_for_timeout(200)
        # ---- 5. 画像を おすと 大きく・もどる／名前なし・QR なし
        await tap('FC:a');await pg.wait_for_timeout(200);h0=await E(Z+"('#scpic')");await pg.tap('#scpic');await pg.wait_for_timeout(200);h1=await E(Z+"('#scpic')")
        ck('画像を おすと 大きく（もう一度で QR）',h1[3]-h1[1]>h0[3]-h0[1]+200 and await E(Z+"('#zoom .holo')") is None,[h0,h1]);await pg.tap('#scpic');ck('もどる',await E(Z+"('#zoom .holo')") is not None);await E("closeZoom()")
        await tap('FC:d');await pg.wait_for_timeout(200);ck('コーデ名なし：キャラ名だけ・関連は 出さない（41a ＋ボタンだけ）',await E("[document.querySelector('.scnm b').textContent,!document.querySelector('.scnm small'),$('screl').children.length,!!$('screl').querySelector('[data-reladd]')]")==['テストA',True,1,True]);await E("closeZoom()")
        await tap('FC:e');await pg.wait_for_timeout(200);ck('QR も 画像も ない行でも こわれない',await E("$('fczst').textContent.includes('まだありません')"));await E("closeZoom()")
        # ---- 6. ほかの 画面サイズ
        for w,h,q in ((375,667,280),(360,740,300),(430,932,370)):
            await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(200)
            await tap('FC:a');await pg.wait_for_timeout(250);await fits(f'{w}×{h}',h,q);await pg.screenshot(path=_os.path.join(TMP,f't110_{w}.png'))
            ck(f'{w}×{h}：よこに はみ出ない',await E("$('zoom').scrollWidth<=innerWidth"));await E("closeZoom()")
            await tap('MC');await pg.wait_for_timeout(250);r=[await E(Z+"('#zoom .holo')"),await E(Z+"('#scparts')")];ck(f'{w}×{h}：マイコーデの QR と チップも 1画面',r[1][3]<=h-40 and r[0][2]-r[0][0]>=230,r);await E("closeZoom()")
        await pg.set_viewport_size({'width':844,'height':390});await pg.wait_for_timeout(200);await E("openScan(fcCoords().find(x=>x.key==='FC:a'))");await pg.wait_for_timeout(250)
        r=[await E(Z+"('#scpic')"),await E(Z+"('#zoom .holo')")];ck('よこ向き：画像と QR が ならんで 画面に入る',r[0][2]<=r[1][0] and r[1][3]<=390 and r[1][3]-r[1][1]>=230,r);await pg.screenshot(path=_os.path.join(TMP,'t110_land.png'))
        # ---- 7. セーブデータ・図鑑の QR に 残らない
        await pg.set_viewport_size({'width':390,'height':844});await E("closeZoom()");await pg.tap('#svtop');await pg.wait_for_timeout(300)
        ck('セーブデータは 前のまま（小さい QR・とじる）',await E("$('zoom').classList.contains('svsave')&&!$('zoom').classList.contains('scan')&&!!document.querySelector('#zoom .zs #zx')"));await E("closeZoom()")
        await E("openScan(fcCoords()[0]);(()=>{const c=COORDS.find(x=>qrs(x).some(hasQr));openZoom(c,qrs(c).findIndex(hasQr),false)})()");await pg.wait_for_timeout(300)
        ck('図鑑の QR 拡大は 前のまま',await E("!$('zoom').classList.contains('scan')&&!!document.querySelector('#zoom .zng')&&!$('screl')"));await E("closeZoom()")
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
