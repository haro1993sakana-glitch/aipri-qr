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
        async def st():return await pg.evaluate("""(()=>({qrs:[...document.querySelectorAll('#sheet .qpick')].map(x=>x.querySelector('.qpos').textContent.trim()),tap:!!document.querySelector('.tapbox'),ttl:(document.querySelector('.tapttl')||{}).textContent||'',again:!!$('atagain'),look:$('alook')?$('alook').checked:null}))()""")
        # 1) カードのQRの写真（ふつうの読みとりでは読めなかったもの）
        await pg.evaluate("openAdd({series:'ひみつのアイプリ'})");await pg.wait_for_timeout(300)
        await pg.set_input_files('#afile','qrimg/card.jpg')
        await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length>0||document.querySelector('.tapbox')",timeout=60000)
        print('card:',await st())
        await pg.evaluate("closeSheet()");await pg.wait_for_timeout(300)
        # 2) ぼやけた画像 → タップ
        await pg.evaluate("openAdd({series:'アイプリバース'})");await pg.wait_for_timeout(300)
        await pg.set_input_files('#afile','qrimg/bear.jpg')
        await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length>0||document.querySelector('.tapbox')",timeout=90000)
        print('bear:',await st())
        await pg.screenshot(path='/tmp/t73_tap.png')
        box=await pg.evaluate("(()=>{const r=$('atapimg').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
        await pg.mouse.click(box[0]+box[2]*0.73,box[1]+box[3]*0.515)
        await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length>0||(document.querySelector('.tapttl')||{}).textContent==='読めませんでした'",timeout=60000)
        print('bear まんなかをタップ:',await st())
        # 3) 読めなかったQRがある → 上のQRをタップ → 写真のまま
        await pg.click('#atagain');await pg.wait_for_timeout(300)
        box=await pg.evaluate("(()=>{const r=$('atapimg').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
        await pg.mouse.click(box[0]+box[2]*0.73,box[1]+box[3]*0.37)
        await pg.wait_for_function("(document.querySelector('.tapttl')||{}).textContent==='読めませんでした'||document.querySelectorAll('#sheet .qpick').length>1",timeout=60000)
        print('bear 上をタップ:',await st())
        await pg.screenshot(path='/tmp/t73_crop.png')
        if await pg.evaluate("!!$('atphoto')"):
            await pg.click('#atlg');await pg.wait_for_timeout(200)
            await pg.click('#atphoto');await pg.wait_for_timeout(300)
        print('写真のまま入れた:',await st(),await pg.evaluate("document.querySelectorAll('#sheet .qpick')[1]?document.querySelectorAll('#sheet .qpick')[1].querySelector('.qloc img').src.slice(0,30):''"))
        # どのQRかをえらんで、名前を入れて保存
        await pg.evaluate("""(()=>{document.querySelectorAll('#sheet .qpick').forEach((q,i)=>{const b=[...q.querySelectorAll('.opt')].find(b=>b.textContent.trim()===(i?'アクセ':'ワンピ'));b&&b.click()})})()""");await pg.wait_for_timeout(200)
        await pg.fill('#aco','ミラクルベアブライトネス');await pg.wait_for_timeout(100)
        await pg.click('#aok');await pg.wait_for_timeout(1500)
        r=await pg.evaluate("""(()=>{const a=(S.added||[]).slice(-2);const c=COORDS.find(c=>c.name==='ミラクルベアブライトネス');return {rows:a.map(x=>[x.part,String(x.qr).slice(0,14),String(x.qr).length]),coord:c?[c.key,qrs(c).map(x=>(x.part||'')+(x.qp?'(写真)':x.qa?'(QR)':''))]:null}})()""")
        print('保存:',r)
        print('同じ名前のコーデ:',await pg.evaluate("""COORDS.filter(c=>c.name==='ミラクルベアブライトネス').map(c=>[c.key,qrs(c).map(x=>(x.part||'')+(x.qp?'(写真)':x.qa?'(QR)':x.q?'(資料)':''))])"""))
        k=await pg.evaluate("""(()=>{const a=(S.added||[]).slice(-1)[0];return [a.link, COORD_OF_ITEM['mine:'+a.id]||'']})()""");print('link',k)
        await pg.evaluate("""(k=>{const c=COORD_BY[k]||COORDS.find(c=>qrs(c).some(x=>x.qp));U.ser=c.series;refresh();shown=[c];openView(0)})(%s)"""%json.dumps(k[1]));await pg.wait_for_timeout(400)
        print('view imgs:',await pg.evaluate("[...document.querySelectorAll('#view img')].filter(i=>/^data:image\\/jpeg/.test(i.src)).map(i=>i.className)"),await pg.evaluate("[...document.querySelectorAll('#view .qbox')].length"))
        await pg.screenshot(path='/tmp/t73_view.png')
        ok=await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#view .qbox')].find(b=>b.querySelector('img.ph'));if(!b)return false;b.click();return true})()");await pg.wait_for_timeout(300)
        if ok:
            print('zoom:',await pg.evaluate("[document.querySelector('#zoom .holo img').className,(document.querySelector('#zoom .hint')||{}).textContent]"))
            await pg.screenshot(path='/tmp/t73_zoom.png')
            await pg.evaluate("closeZoom()")
        await pg.evaluate("closeView()")
        # 4) ふつうのスクショ（4つ）＋「この画像を絵にする」はオフ
        await pg.evaluate("openAdd({series:'ワッチャプリマジ'})");await pg.wait_for_timeout(300)
        await pg.set_input_files('#afile','qrimg/purple.jpg')
        await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length>0||document.querySelector('.tapbox')",timeout=90000)
        await pg.wait_for_timeout(500)
        print('purple:',await st(),'thumb',await pg.evaluate("document.querySelector('#sheet details.more')?1:0"))
        print('errors',errs, await pg.evaluate("ls.get('aipri5-errlog',[]).slice(-3)"))
        await b.close()
asyncio.run(main())
