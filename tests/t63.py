import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio,base64
from playwright.async_api import async_playwright
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u and '_U.' in u: return await r.fulfill(path=FIX+'/mycoord.jpg',content_type='image/jpeg')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);await pg.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        await pg.route('**/*',route);await pg.add_init_script(path=FIX+'/gasmock8.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        cid=await pg.evaluate("(()=>{const c=COORDS.find(c=>c.series==='おねがいアイプリ'&&/aipri\\.jp\\/card\\/img/.test(c.img)&&!c.cardQrs.length);shown=[c];openView(0);return c.key+' '+c.img})()")
        print('coord',cid);await pg.wait_for_timeout(600)
        print('back section',await pg.evaluate("[!!document.querySelector('#view .cbsec'),document.querySelector('#view .cbsec')?.classList.contains('nobk'),document.querySelector('#view .cbimg')?.getAttribute('src')]"))
        await pg.evaluate("document.querySelector('#view .cbsec').scrollIntoView()");await pg.screenshot(path='/tmp/t63_1.png')
        await pg.click('#vback');await pg.wait_for_timeout(300)
        await pg.evaluate("window.decodeAll=im=>[{qr:btoa('BACKTEST+QR:0123456789ABCDEFGHIJ'),x:.5,y:.5,w:.3,h:.3}]");await pg.evaluate("window.decodeAllPlus=async im=>window.decodeAll(im)")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_timeout(1500)
        print('part auto',await pg.evaluate("(document.querySelector('.qpick .opts[data-i] .opt[aria-pressed=true]')||{}).textContent"))
        await pg.click('#aok');await pg.wait_for_timeout(1200)
        k=cid.split()[0]
        await pg.evaluate(f"(()=>{{const c=COORD_BY['{k}'];shown=[c];openView(0)}})()");await pg.wait_for_timeout(600)
        print('overlay',await pg.evaluate("[!!document.querySelector('#view .cbq img'),document.querySelector('#view .cbq')?.getAttribute('style')]"))
        await pg.evaluate("document.querySelector('#view .cbsec').scrollIntoView()");await pg.screenshot(path='/tmp/t63_2.png')
        await pg.click('#vback');await pg.wait_for_timeout(400)
        print('zoom card mode',await pg.evaluate("[!!document.querySelector('#zoom .cback.big'),document.querySelector('#zoom .zseg [aria-pressed=true]')?.textContent]"))
        await pg.screenshot(path='/tmp/t63_3.png')
        await pg.click('#zoom .zseg [data-c="0"]');await pg.wait_for_timeout(200)
        print('zoom qr mode',await pg.evaluate("[!!document.querySelector('#zoom .holo img'),!!document.querySelector('#zoom .cback')]"))
        await pg.click('#zx')
        # ひみつ・プリマジには出ない
        print('himitsu back',await pg.evaluate("(()=>{const c=COORDS.find(c=>c.series==='ひみつのアイプリ'&&c.img);return !!backOf(c)})()"))
        print('errs',errs)
        await b.close()
asyncio.run(main())
