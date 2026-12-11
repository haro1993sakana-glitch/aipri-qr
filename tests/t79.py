import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# UI再設計 11b（2026-12-10j）：だんえらびをボトムシートに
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
import tempfile
SHOT=_os.path.join(tempfile.gettempdir(),'t79')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        await pg.click('#seg [data-k="すべて"]');await pg.wait_for_timeout(300)
        ck('すべてにはだんボタンなし',await E("!$('grpbtn')"))
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        ck('横スクロールのだんタブはない',await E("!$('chips')&&!document.querySelector('#hd .btab')"))
        t=await E("$('grpbtn').textContent")
        ck('だん：ぜんぶ ▼',t.startswith('だん：ぜんぶ') and t.endswith('▼'),t)
        await pg.click('#grpbtn');await pg.wait_for_timeout(300)
        ck('シートがひらく',await E("$('scrim').classList.contains('open')&&!!$('grpgrid')"))
        cols=await E("getComputedStyle($('grpgrid')).gridTemplateColumns.split(' ').length")
        ck('3列',cols==3,cols)
        n=await E("$('grpgrid').querySelectorAll('.btab').length")
        ng=await E("new Set(poolOf('おねがいアイプリ').map(c=>c.group)).size")
        ck('ぜんぶ＋だんの数',n==ng+1,(n,ng))
        ck('いまのだんに印',await E("$('grpgrid').querySelector('[aria-pressed=true]').dataset.s")=='__all')
        ck('はみ出さない',await E("(()=>{const g=$('grpgrid').getBoundingClientRect();return [...$('grpgrid').querySelectorAll('.btab')].every(b=>{const r=b.getBoundingClientRect();return r.left>=g.left-1&&r.right<=g.right+1})})()"))
        await pg.screenshot(path=SHOT+'_sheet.png')
        g2=await E("$('grpgrid').querySelectorAll('.btab')[2].dataset.s")
        await pg.click('#grpgrid .btab >> nth=2');await pg.wait_for_timeout(400)
        ck('えらぶと切りかわる',await E("U.grp")==g2 and await E("!$('scrim').classList.contains('open')"),g2)
        ck('ボタンに名前',await E("$('grpbtn').querySelector('b').textContent")==g2)
        ck('一覧もそのだん',await E("shown.length>0&&shown.every(c=>c.group===U.grp)"))
        await pg.screenshot(path=SHOT+'_after.png')
        # もう一度ひらくと、いまのだんに印
        await pg.click('#grpbtn');await pg.wait_for_timeout(300)
        ck('ひらきなおすと印',await E("$('grpgrid').querySelector('[aria-pressed=true]').dataset.s")==g2)
        await pg.click('#grpc');await pg.wait_for_timeout(300)
        ck('とじる',await E("!$('scrim').classList.contains('open')"))
        # スワイプするとボタンの名前も変わる
        lb=await E("swipeGo(-1)");await E("refresh()");await pg.wait_for_timeout(200)
        ck('スワイプでボタンも',await E("$('grpbtn').querySelector('b').textContent")==await E("U.grp"),lb)
        # さがしているときは「ぜんぶ」
        await pg.fill('#q','マリン');await pg.wait_for_timeout(300)
        ck('さがし中はぜんぶ',await E("$('grpbtn').querySelector('b').textContent")=='ぜんぶ')
        await pg.fill('#q','')
        # 小さいヘッダーでもボタンは見える
        await E("document.body.classList.add('mini')")
        ck('小さいヘッダーでも見える',await E("$('grpbtn').offsetHeight>0"))
        await E("document.body.classList.remove('mini')")
        # ひみつ
        await pg.click('#seg [data-k="ひみつのアイプリ"]');await pg.wait_for_timeout(300)
        ck('ひみつもだんボタン',await E("!!$('grpbtn')&&U.grp==='__all'"))
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
