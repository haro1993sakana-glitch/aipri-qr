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
        pg=await ctx.new_page()
        await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL)
        await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
        pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type=='error' and 'Failed to load' not in m.text and 'ERR_' not in m.text else None)
        step=['start']
        async def mark(s):
            step[0]=s
            if errs:print('!!',s,errs[-3:]);errs.clear()
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await mark('load')
        print('added',await pg.evaluate("S.added.length"),'coords',await pg.evaluate("COORDS.length"))
        for k in ['ひみつのアイプリ','おねがいアイプリ','ワッチャプリマジ','アイプリバース','すべて']:
            await pg.click(f'#seg [data-k="{k}"]');await pg.wait_for_timeout(250);await mark('tab '+k)
            await pg.evaluate("scrollTo(0,document.body.scrollHeight)");await pg.wait_for_timeout(250);await mark('scroll '+k)
        # プリマジ：じぶんで追加したコーデを全部開く
        await pg.click('#seg [data-k="ワッチャプリマジ"]');await pg.wait_for_timeout(300)
        names=await pg.evaluate("[...new Set(S.added.filter(a=>a.series==='ワッチャプリマジ').map(a=>a.coord))]")
        print('primagi coords',len(names))
        bad=[]
        for nm in names:
            r=await pg.evaluate("""(nm=>{const c=COORDS.find(c=>c.series==='ワッチャプリマジ'&&qrs(c).some(x=>x.addId&&S.added.find(a=>a.id===x.addId&&a.coord===nm)));
              if(!c)return 'NOTFOUND';shown=[c];openView(0);return c.name+' '+qrs(c).filter(hasQr).length+'/'+qrs(c).length})(%s)"""%json.dumps(nm,ensure_ascii=False))
            if r=='NOTFOUND':bad.append(nm);continue
            await pg.wait_for_timeout(150);await mark('view '+nm)
            n=await pg.evaluate("document.querySelectorAll('#view .qbox[data-z]').length")
            if n:
                await pg.click('#view .qbox[data-z] >> nth=0');await pg.wait_for_timeout(120)
                for _ in range(n):
                    if await pg.evaluate("!!document.getElementById('zn')&&!document.getElementById('zn').disabled"):await pg.click('#zn');await pg.wait_for_timeout(60)
                await pg.click('#zx');await mark('zoom '+nm)
            await pg.evaluate("document.getElementById('vclose')&&document.getElementById('vclose').click()");await pg.wait_for_timeout(80)
        print('not found coords',bad)
        # 検索・しぼりこみ
        await pg.fill('#q','マーチング');await pg.wait_for_timeout(500);await mark('search');print('search hits',await pg.evaluate("shown.length"))
        await pg.fill('#q','');await pg.wait_for_timeout(300)
        await pg.evaluate("U.f.chara=['あまね'];refresh()");await pg.wait_for_timeout(300);await mark('filter chara');print('filter',await pg.evaluate("shown.length"))
        await pg.evaluate("U.f.chara=[];U.f.qr='yes';refresh()");await pg.wait_for_timeout(300);await mark('filter qr')
        await pg.evaluate("U.f.qr='';refresh()")
        for t in ['fav','tags','chara','coords']:   # 20a フレンドカードのタブはなくした
            await pg.click(f'#tabs [data-t="{t}"]');await pg.wait_for_timeout(250);await mark('nav '+t)
        print('after nav coords',await pg.evaluate("U.ser"))
        # マイキャラのまま開きなおしてから「コーデ」
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(200)
        await pg.reload();await pg.wait_for_selector('.mctiles, .mcnav, .mcseg, #list .empty',timeout=60000);await pg.wait_for_timeout(1500);await mark('reload on chara')
        await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(400);await mark('coords after reload')
        print('after reload, press コーデ ->',await pg.evaluate("U.ser"),await pg.evaluate("document.querySelectorAll('#list .card').length"))
        # QRを追加して保存（プリマジのコーデ）
        await pg.click('#seg [data-k="ワッチャプリマジ"]');await pg.wait_for_timeout(300)
        await pg.evaluate("(()=>{const c=COORDS.find(c=>c.series==='ワッチャプリマジ'&&c.parts.length>=3&&!qrs(c).some(hasQr));shown=[c];openView(0)})()");await pg.wait_for_timeout(300)
        await pg.click('#vadd');await pg.wait_for_timeout(300)
        await pg.evaluate("window.decodeAll=im=>[0,1,2].map(i=>({qr:btoa('pm'+i+Date.now()),x:.2+.3*i,y:.5,w:.2,h:.2}))");await pg.evaluate("window.decodeAllPlus=async im=>window.decodeAll(im)")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_timeout(1500);await mark('add read')
        opts=await pg.evaluate("[...document.querySelectorAll('.qpick')].map(q=>[...q.querySelectorAll('.opts[data-i] .opt')].map(b=>b.dataset.v))")
        print('opts',opts[0] if opts else None)
        for i in range(3):
            v=opts[i][i] if opts and len(opts[i])>i else None
            if v:await pg.click(f'.qpick >> nth={i} >> .opts[data-i] .opt[data-v="{v}"]')
        await pg.click('#aok');await pg.wait_for_timeout(1500);await mark('add save')
        print('saved',await pg.evaluate("[document.getElementById('scrim').classList.contains('open'),S.added.length]"))
        print('errs left',errs)
        await b.close()
asyncio.run(main())
