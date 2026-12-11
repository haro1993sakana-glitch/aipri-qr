import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# UI再設計 11f（2026-12-11b）：一覧のバッジをへらす・ピンチで よこの数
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
COLS="getComputedStyle(document.querySelector('#list .grid')).gridTemplateColumns.split(' ').length"
PINCH="""(async(a,b)=>{const L=$('list');const g=L.querySelector('.grid').getBoundingClientRect();const cx=200,cy=Math.max(g.top+80,350);
 const T=(id,x)=>new Touch({identifier:id,target:L.querySelector('.card'),clientX:x,clientY:cy});
 const ev=(t,l)=>L.querySelector('.card').dispatchEvent(new TouchEvent(t,{touches:l,changedTouches:l,bubbles:true,cancelable:true}));
 ev('touchstart',[T(1,cx-a/2),T(2,cx+a/2)]);
 for(let i=1;i<=8;i++){const d=a+(b-a)*i/8;ev('touchmove',[T(1,cx-d/2),T(2,cx+d/2)]);await new Promise(r=>setTimeout(r,16))}
 ev('touchend',[]);await new Promise(r=>setTimeout(r,200));return getComputedStyle(L.querySelector('.grid')).gridTemplateColumns.split(' ').length})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        # もってるにする・チャンスをつける
        await E("(()=>{const l=shown.slice(0,3);setOwned(l[0],true);setOwned(l[1],true);window.__k=l.map(c=>c.key)})()");await pg.wait_for_timeout(300)
        ck('一覧に属性バッジなし',await E("![...document.querySelectorAll('#list .grid .bd')].some(b=>!b.classList.contains('ch'))"))
        ck('属性のあるカードはある',await E("shown.some(c=>c.attr)"))
        ck('一覧にもってる✓なし',await E("!document.querySelector('#list .grid .card[data-i=\"0\"] .own')"))
        ck('もってないはうすい',await E("!document.querySelector('#list .card[data-i=\"0\"]').classList.contains('off')&&document.querySelector('#list .card[data-i=\"2\"]').classList.contains('off')"))
        await pg.click('#ownbtn');await pg.wait_for_timeout(300)
        ck('もってる編集のときは✓が出る',await E("!!document.querySelector('#list .grid .card[data-i=\"0\"] .own')"))
        await pg.click('#ownbtn');await pg.wait_for_timeout(300)
        await E("openView(0)");await pg.wait_for_timeout(300)
        ck('くわしい画面には属性',await E("(()=>{const c=shown[cur];return !c.attr||$('view').innerText.includes(c.attr)})()"))
        ck('くわしい画面の もってる',await E("!!$('otog')"))
        await E("closeView()");await pg.wait_for_timeout(300)
        # チャンスは出る
        await E("(()=>{const c=COORDS.find(c=>c.series==='おねがいアイプリ'&&isCh(c));window.__ch=!!c})()")
        # ピンチ
        await E("ls.set('aipri5-cols',0);applyView()")
        ck('はじめ4列',await E(COLS)==4)
        ck('ひろげる→3列',await E(PINCH+"(100,200)")==3)
        ck('もっとひろげても3列のまま',await E(PINCH+"(100,220)")==3)
        ck('せばめる→4列',await E(PINCH+"(200,100)")==4)
        ck('1回で1だんかいだけ',await E(PINCH+"(240,60)")==5)
        ck('設定とつながる',await E("viewCols()")==5)
        await pg.click('#gear');await pg.wait_for_timeout(200)
        ck('⚙️ の印も5',await E("$('setcols').querySelector('[aria-pressed=true]').dataset.n")=='5')
        await E("closeSheet()");await pg.wait_for_timeout(300)
        ck('少しだけなら変わらない',await E(PINCH+"(200,180)")==5)
        await E("openView(0)");await pg.wait_for_timeout(300)
        await E(PINCH+"(200,100)")
        ck('くわしい画面のときは変わらない',await E("viewCols()")==5)
        await E("closeView()");await pg.wait_for_timeout(300)
        await E("ls.set('aipri5-title',true);applyView()")
        await pg.screenshot(path=_os.path.join(__import__('tempfile').gettempdir(),'t83.png'))
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
