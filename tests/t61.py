import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);await pg.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        await pg.route('**/*',lambda r: r.abort() if ('aipri.jp' in r.request.url or 'jsdelivr' in r.request.url) else r.continue_())
        await pg.add_init_script(path=FIX+'/gasmock8.js')
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        await pg.evaluate("setTimeout(()=>{null.x},0);setTimeout(()=>{Promise.reject(new Error('テストのエラー'))},0);1");await pg.wait_for_timeout(300)
        await pg.click('#tabs [data-t="fav"]');await pg.wait_for_timeout(200);await pg.click('#tohelp');await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('.errlog').open=true;document.querySelector('.errlog').scrollIntoView()");await pg.wait_for_timeout(200)
        print(await pg.evaluate("document.querySelector('.errlog').innerText"))
        await pg.screenshot(path='/tmp/t61.png')
        await b.close()
asyncio.run(main())
