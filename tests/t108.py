import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 32a（2026-12-19a）：セーブデータの QR が 大きくて ゲーム機で 読めない → セーブデータの QR だけ ふつうの 半分の大きさ
#  32b（2026-12-19b）：半分でも まだ大きい → その 7割（ふつうの 35%）
#  （Webフレンドコード・コーデの QR は そのまま）。小さくしても QR として 読めること。390×844・タッチあり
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
SETUP="""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)),
  {id:'t108s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-108-ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'),created:1},
  {id:'t108f',series:'マイキャラ',name:'テストA',coord:'じぶんの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-108'),created:2}];
  cacheAdded();build();U.tab='coords';U.ser='マイキャラ';U.mcSel='c:テストA';refresh()})()"""
IN="(()=>{const r=document.querySelector('#zoom.open .holo .in').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),Math.round(r.top),Math.round(r.bottom)]})()"
READ="""(async()=>{const im=document.querySelector('#zoom.open .holo img');await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d');g.drawImage(im,0,0);
  const q=jsQR(g.getImageData(0,0,c.width,c.height).data,c.width,c.height);return !!q&&btoa(String.fromCharCode(...q.binaryData))===S.added.find(a=>a.id==='t108s').qr})()"""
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
        await E(SETUP);await pg.wait_for_timeout(400)
        # Webフレンドコードの QR（くらべる もと）
        i=await E("shown.findIndex(x=>x.name==='じぶんの服')")
        await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_timeout(400)
        fc=await E(IN)
        ck('Webフレンドコードの QR は そのまま（板 340px くらい）',fc[0]>=330,fc)
        await E("closeZoom()");await pg.wait_for_timeout(200)
        # セーブデータ：キャラの画面の 右上の QR
        await pg.tap('#mcsv');await pg.wait_for_timeout(400)
        sv=await E(IN)
        ck('32b セーブデータの QR は ふつうの 35%（板 121px くらい）',115<=sv[0]<=128 and sv[0]==sv[1] and abs(sv[0]-fc[0]*0.35)<=6,[sv,fc])
        ck('セーブデータの QR も 画面に入る',sv[2]>=0 and sv[3]<=844,sv)
        ck('小さくしても QR として 読める（入れたものと 同じ）',await E(READ))
        await pg.screenshot(path=_os.path.join(TMP,'t108_save.png'))
        await E("closeZoom()");await pg.wait_for_timeout(200)
        # ヘッダー右上の セーブデータ（#svtop）も 同じ
        await pg.tap('#svtop');await pg.wait_for_timeout(400)
        r=await E(IN);ck('右上の セーブデータ（#svtop）も 同じ 小ささ',r[0]==sv[0],r)
        await E("closeZoom()");await pg.wait_for_timeout(200)
        # セーブデータのあとに Webフレンドコード・コーデの QR を出しても 大きさが もどる
        await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_timeout(400)
        r=await E(IN);ck('そのあとの Webフレンドコードは もとの大きさ',r[0]==fc[0],[r,fc])
        await E("closeZoom()");await pg.wait_for_timeout(200)
        await E("(()=>{const c=COORDS.find(x=>qrs(x).some(hasQr));openZoom(c,qrs(c).findIndex(hasQr),false)})()");await pg.wait_for_timeout(400)
        ck('コーデの QR の 拡大に セーブの 小ささが のこらない',await E("!$('zoom').classList.contains('svsave')&&document.querySelector('#zoom.open .holo .in').getBoundingClientRect().width>250"))
        await E("closeZoom()")
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
