import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 38b（2026-12-25a）：ページが 横に うごかない（iPhone 15 Plus の 430×932・タッチあり）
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
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':430,'height':932},device_scale_factor=1,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await E("window.pull=async()=>{}")
        cdp=await ctx.new_cdp_session(pg)
        async def drag(x0,y0,x1,y1,mid=None):
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y0}]});w=[]
            for i in range(1,13):
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+(x1-x0)*i/12,'y':y0+(y1-y0)*i/12}]});await pg.wait_for_timeout(16);w.append(await E(POS))
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            for _ in range(8): await pg.wait_for_timeout(50);w.append(await E(POS))
            return w
        POS="[scrollX,Math.round($('list').getBoundingClientRect().left),document.documentElement.scrollWidth,visualViewport.offsetLeft]"
        base=await E(POS);await E("(()=>{U.tab='coords';U.ser='おねがいアイプリ';serChanged();refresh()})()");await pg.wait_for_timeout(300)
        for n,a in (('横に すこし',(300,600,250,600)),('ななめ',(300,600,200,560)),('右へ',(120,600,180,600)),('ヘッダーを 横に',(300,60,100,60))):
            w=await drag(*a);ck(n+' なぞっても 横に うごかない',all(x==base for x in w),[x for x in w if x!=base][:2])
        g=await E("U.ser+U.grp");w=await drag(330,600,120,600);await pg.wait_for_timeout(400)
        ck('左へ スワイプ → となりの だん（一覧は 横に ずれない）',await E("U.ser+U.grp")!=g and all(x==base for x in w),[x for x in w if x!=base][:2]);ck('切りかえたあと 一覧は はっきり見える',await E("getComputedStyle($('list')).opacity")=='1')
        # なにかが はみ出しても ページは うごかない
        await E("(()=>{const d=document.createElement('div');d.id='wide';d.style.cssText='width:700px;height:30px';document.querySelector('main').prepend(d);scrollTo(80,0)})()")
        w=await drag(300,600,240,600);w2=await drag(300,60,100,60);ck('はみ出すものが あっても 横に うごかない',all(x[0]==0 and x[3]==0 for x in w+w2),(w+w2)[:2]);await E("$('wide').remove()")
        await E("scrollTo(0,900)");await pg.wait_for_timeout(300);r=await E("[scrollY,Math.round(document.querySelector('header').getBoundingClientRect().top)]");ck('たてには うごく・ヘッダーは 上に のこる',r[0]>500 and r[1]==0,r)
        # 横に送る らんは 今までどおり
        await E("(()=>{scrollTo(0,0);ls.set('aipri5-today',COORDS.slice(0,12).map(c=>c.key));U.tab='fav';refresh()})()");await pg.wait_for_timeout(300)
        r=await E("(()=>{const e=document.querySelector('.tdrow');if(!e)return null;const b=e.getBoundingClientRect();return [e.scrollWidth-e.clientWidth,b.top+b.height/2]})()")
        if r and r[0]>30:
            await drag(330,r[1],130,r[1]);ck('「きょう使う」は 横に 送れる・ページは うごかない',await E("document.querySelector('.tdrow').scrollLeft")>50 and await E('scrollX')==0,await E("document.querySelector('.tdrow').scrollLeft"))
        else: ck('「きょう使う」の らんが ある',False,r)
        await E("(()=>{const c=COORDS[0];S.items[c.key]={...(S.items[c.key]||{}),name:c.name,fav:true,tags:['とてもとてもながい なまえのタグ','ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEFGHIJKLMNOPQRSTUVWXYZ']};U.tab='tags';refresh()})()");await pg.wait_for_timeout(300)
        r=await E("Math.max(...[...document.querySelectorAll('.tagt')].map(e=>e.getBoundingClientRect().right))");ck('長い タグは 折りかえす',r<=430,r)
        bad=[n for n,o in OK if not o];print('ng',bad);print('errors',errs if not bad else errs+['ng:'+','.join(bad)]);await b.close()
asyncio.run(main())
