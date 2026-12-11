import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
SW="""(async(dx,dy)=>{const L=$('list');const r=L.getBoundingClientRect();const x=200,y=Math.max(r.top+40,300);
 const mk=(t,cx,cy)=>{const tc=new Touch({identifier:1,target:L,clientX:cx,clientY:cy});L.dispatchEvent(new TouchEvent(t,{touches:t==='touchend'?[]:[tc],changedTouches:[tc],bubbles:true}))};
 mk('touchstart',x,y);for(let i=1;i<=6;i++){mk('touchmove',x+dx*i/6,y+dy*i/6);await new Promise(r=>setTimeout(r,16))}mk('touchend',x+dx,y+dy);
 await new Promise(r=>setTimeout(r,450));return [U.ser,U.grp,(document.querySelector('.swtag')||{}).textContent,(document.querySelector('#grpbtn b')||{}).textContent||'']})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        await pg.evaluate("U.ser='ひみつのアイプリ';U.grp='__all';refresh()")
        for _ in range(3): print('左へ',await pg.evaluate(SW+"(-150,5)"))
        await pg.screenshot(path='/tmp/t75a.png')
        print('右へ',await pg.evaluate(SW+"(150,5)"))
        print('たて（変わらない）',await pg.evaluate(SW+"(20,-200)"))
        print('みじかい（変わらない）',await pg.evaluate(SW+"(-40,0)"))
        await pg.evaluate("U.grp=[...new Set(poolOf('ひみつのアイプリ').map(c=>c.group))].pop();refresh()")
        print('さいごのだん→',await pg.evaluate(SW+"(-150,0)"))
        print('もどる→',await pg.evaluate(SW+"(150,0)"))
        await pg.evaluate("U.q='マリン';refresh()")
        print('さがし中→',await pg.evaluate(SW+"(-150,0)"))
        await pg.evaluate("U.ser='マイキャラ';U.grp='__all';refresh()")
        print('マイキャラ→',await pg.evaluate(SW+"(-150,0)"))
        print('ひだりはし',await pg.evaluate("U.ser='ひみつのアイプリ';U.grp='__all';U.q='';refresh()"),await pg.evaluate(SW+"(150,0)"))
        print('errors',errs);await b.close()
asyncio.run(main())
