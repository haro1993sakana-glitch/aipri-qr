import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# UI再設計 11c（2026-12-10k）：⚙️ で よこの数（3・4・5）とカードの名前の表示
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
SHOT=_os.path.join(tempfile.gettempdir(),'t80')
COLS="getComputedStyle(document.querySelector('#list .grid')).gridTemplateColumns.split(' ').length"
NMV="(()=>{const n=document.querySelector('#list .grid .card>.nm');return n?getComputedStyle(n).display!=='none':null})()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        ck('⚙️ がある',await E("$('gear').offsetHeight>0"))
        ck('さいしょは4列',await E(COLS)==4,await E(COLS))
        ck('さいしょは名前なし',await E(NMV) is False)
        await pg.click('#gear');await pg.wait_for_timeout(300)
        ck('設定シート',await E("!!$('setcols')&&!!$('settitle')"))
        ck('4 に印',await E("$('setcols').querySelector('[aria-pressed=true]').dataset.n")=='4')
        await pg.screenshot(path=SHOT+'_sheet.png')
        await pg.click('#setcols [data-n="5"]');await pg.wait_for_timeout(200)
        await pg.click('#settitle [data-p="dex"] [data-v="1"]');await pg.wait_for_timeout(200)
        ck('シートの印も変わる',await E("$('setcols').querySelector('[aria-pressed=true]').dataset.n+$('settitle').querySelector('[data-p=dex] [aria-pressed=true]').dataset.v")=='51')
        await pg.click('#setc');await pg.wait_for_timeout(300)
        ck('5列',await E(COLS)==5)
        ck('名前が出る',await E(NMV) is True)
        await pg.screenshot(path=SHOT+'_5title.png')
        await pg.click('#gear');await pg.click('#settitle [data-p="dex"] [data-v="0"]');await pg.click('#setc');await pg.wait_for_timeout(300)
        ck('名前をかくす',await E(NMV) is False)
        await pg.screenshot(path=SHOT+'_5.png')
        # 5列でも、下までスクロールすると続きが出る
        n0=await E("document.querySelectorAll('#list .card').length")
        for _ in range(6):
            await E("scrollTo(0,document.body.scrollHeight)");await pg.wait_for_timeout(300)
        n1=await E("document.querySelectorAll('#list .card').length")
        ck('5列でも続きが出る',n1>n0 and n1==await E("shown.length"),(n0,n1))
        ck('バッジがはみ出さない',await E("[...document.querySelectorAll('#list .card')].slice(0,30).every(c=>{const s=c.querySelector('.sleeve').getBoundingClientRect();return [...c.querySelectorAll('.qrn,.own')].every(x=>{const r=x.getBoundingClientRect();return r.right<=s.right+1&&r.left>=s.left-1})})"))
        # よみこみなおしても おぼえている
        await pg.reload();await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(500)
        ck('おぼえている',await E(COLS)==5 and await E(NMV) is False)
        # お気に入りも同じ
        await E("(()=>{const l=COORDS.filter(c=>c.series==='おねがいアイプリ').slice(0,6);l.forEach(c=>{S.items[c.key]=Object.assign({},S.items[c.key]||{},{fav:true})})})()")
        await pg.click('#tabs [data-t="fav"]');await pg.wait_for_timeout(300)
        ck('お気に入りも5列',await E(COLS)==5)
        await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        await pg.click('#gear');await pg.click('#setcols [data-n="3"]');await pg.click('#setc');await pg.wait_for_timeout(300)
        ck('3列',await E(COLS)==3)
        await pg.screenshot(path=SHOT+'_3.png')
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
