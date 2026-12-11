import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 11h（2026-12-11d）：スマホでアイテムの QR を大きくしたとき、QR が画面からはみ出さない（たて・よこ）
import asyncio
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
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info)
IN="""(()=>{const W=innerWidth,H=innerHeight;const box=s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
 const ok=r=>r&&r[0]>=-0.5&&r[1]>=-0.5&&r[2]<=W+0.5&&r[3]<=H+0.5;
 const q=box('#zoom .holo .in img'),h=box('#zoom .holo'),zs=box('#zoom .zs'),it=box('#zoom .zitem img');
 const inside=q&&h&&q[0]>=h[0]-0.5&&q[2]<=h[2]+0.5&&q[1]>=h[1]-0.5&&q[3]<=h[3]+0.5;
 return {qr:ok(q),holo:ok(h),zs:ok(zs),item:!!it,inside,size:q?Math.round(q[2]-q[0]):0,scroll:$('zoom').scrollHeight-$('zoom').clientHeight}})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        for (w,h) in [(390,844),(375,667),(844,390)]:
            ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
            pg=await ctx.new_page();await pg.route('**/*',route)
            await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
            errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(2000)
            E=pg.evaluate
            tag='%dx%d'%(w,h)
            k=await E("(()=>{const c=COORDS.find(c=>c.parts.some(x=>hasQr(x)&&hasArt(x)));if(!c)return null;shown=[c];openView(0);const i=qrs(c).findIndex(x=>hasQr(x)&&hasArt(x)&&!c.cardQrs.includes(x));openZoom(c,i);return c.key})()")
            await pg.wait_for_timeout(1500)
            r=await E(IN)
            ck(tag+' アイテムのQRが画面に入る',k and r['item'] and r['qr'] and r['holo'] and r['inside'] and r['scroll']<=1,r)
            ck(tag+' ボタンも見える',r['zs'])
            ck(tag+' QRは大きい（160px以上）',r['size']>=160,r['size'])
            await pg.screenshot(path=_os.path.join(__import__('tempfile').gettempdir(),'t85_item_%s.png'%tag))
            await E("closeZoom()");await E("closeView()")
            # 絵のない QR（カードの QR など）
            k2=await E("(()=>{const c=COORDS.find(c=>qrs(c).some(hasQr));shown=[c];openView(0);const i=qrs(c).findIndex(hasQr);openZoom(c,i);return c.key})()")
            await pg.wait_for_timeout(600)
            r2=await E(IN)
            ck(tag+' ふつうのQRも画面に入る',r2['qr'] and r2['holo'] and r2['inside'] and r2['zs'] and r2['scroll']<=1,r2)
            await E("closeZoom()")
            if errs: print('errors',errs)
            await ctx.close()
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',[] if not bad else ['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
