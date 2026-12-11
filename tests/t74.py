import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio,json
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        i=await pg.evaluate("(()=>{U.tab='coords';U.ser='ひみつのアイプリ';U.grp='__all';refresh();const k=shown.findIndex(c=>c.key==='AP5-021');openView(k);return [k,shown[k].chara]})()")
        print('chara before',i)
        print('hint:',await pg.evaluate("[...document.querySelectorAll('#view .hint')].map(x=>x.textContent).join('|')"))
        await pg.click('#vedit');await pg.wait_for_timeout(200)
        await pg.click('#nch .opt[data-v="あまね"]');await pg.wait_for_timeout(200)
        print('pressed:',await pg.evaluate("[...document.querySelectorAll('#nch .opt')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.textContent)"))
        print('nms exists',await pg.evaluate("!!$('nms')&&$('nms').textContent"))
        print('manual:',await pg.evaluate("(()=>{const c=shown[cur];setC(c,{tags:['キャラ:x']});return [c.key,JSON.stringify(S.items[c.key]),typeof S.items, Object.isFrozen(S.items)]})()"));print('direct:',await pg.evaluate("(()=>{try{$('nms').onclick();return 'ok'}catch(e){return String(e.stack)}})()"));print('st now',await pg.evaluate("JSON.stringify(S.items['AP5-021'])"));await pg.wait_for_timeout(300)
        print('meta after:',await pg.evaluate("document.querySelector('#view .meta').textContent"),await pg.evaluate("JSON.stringify(st('AP5-021'))"))
        print('tags shown:',await pg.evaluate("[...document.querySelectorAll('#view .tags .tag')].map(x=>x.textContent)"))
        await pg.screenshot(path='/tmp/t74_view.png')
        await pg.click('#vpen');await pg.wait_for_selector('#pmf',state='attached');await pg.set_input_files('#pmf','qrimg/mycoord.jpg');await pg.wait_for_timeout(500)
        await pg.click('#pcy');await pg.wait_for_timeout(1500)
        print('myPic:',await pg.evaluate("(()=>{const c=COORD_BY['AP5-021'];return [!!c.myPic,(document.querySelector('#view .cimg img')||{}).src?.slice(0,20)]})()"))
        await pg.screenshot(path='/tmp/t74_pic.png')
        # chara reset
        await pg.click('#vedit');await pg.wait_for_timeout(200);await pg.click('#nmr');await pg.wait_for_timeout(300)
        print('reset:',await pg.evaluate("COORD_BY['AP5-021'].chara"),await pg.evaluate("JSON.stringify(st('AP5-021').tags)"))
        await pg.evaluate("openAdd({coord:COORD_BY['AP5-021']})");await pg.wait_for_timeout(300)
        print('fullcoord opt:',await pg.evaluate("ALL_QP.join(',')"))
        print('errors',errs)
        await b.close()
asyncio.run(main())
