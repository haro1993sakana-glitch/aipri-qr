import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio,json
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
names={'001':('いのり','スマイルパレードバズリウム'),'004':('フォーチュ','きせきのプリズムバズリウム'),'005':('フォーチュ','きせきのプリズムバズリウム'),'006':('フォーチュ','きせきのプリズムバズリウム'),
 '007':('フォーチュ','ロイヤルフェザー'),'012':('おりびあ','ハッピーサーカス'),'014':('いのり','ふわもこパンダ'),'017':('いのり','アイプリだいすきナンバーワン！'),'020':('あおい','ミラクルダイヤモンドブルー')}
extra=[['OA5-'+n,'おねがいアイプリ','5だん','★★★★',c,nm,'https://aipri.jp/card/img/oa5/OA5-%s_O.webp'%n] for n,(c,nm) in names.items()]
# 使う人が「もってる」にした時にできる行（絵なし）もためす
extra+= [['OA1-003P','おねがいアイプリ','1だん','','','ゆめゆめスターバズリウム（パラレル）','',1713,1,''],['OG3-004','おねがいアイプリ','グミ','','','ゴーストゴシックホワイト','',1736,1,''],['OA2-022P','おねがいアイプリ','2だん','','','ハッピーバースデー！ピンク（パラレル）','',1751,1,'']]
extra.append(['OA5-020P','おねがいアイプリ','5だん','','','ミラクルダイヤモンドブルー（パラレル）','',99999,1,''])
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
        await pg.add_init_script('window.__REAL='+REAL+';window.__extraCards='+json.dumps(extra,ensure_ascii=False))
        await pg.add_init_script(path=FIX+'/gasmock_t65.js')
        errs=[];pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
        pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type=='error' and 'Failed to load' not in m.text and 'ERR_' not in m.text else None)
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        r=await pg.evaluate("""COORDS.filter(c=>/^(OA5-\\d{3}P|OA1-003P|OA2-022P|OG3-004|OG1-004)$/.test(c.key)).map(c=>[c.key,c.group,c.chara,c.name,c.img.slice(-24),c.note||''])""")
        for x in r: print(x)
        print('count',len(r))
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        await pg.click('#grpbtn');await pg.wait_for_timeout(200)
        chips=await pg.evaluate("[...document.querySelectorAll('#grpgrid button')].map(b=>b.textContent.trim())")
        print('chips',chips)
        ok=await pg.evaluate("""(()=>{const b=[...document.querySelectorAll('#grpgrid button')].find(b=>/5だん/.test(b.textContent));if(!b)return 'nochip';b.click();return 'clicked'})()""")
        print(ok);await pg.wait_for_timeout(400)
        await pg.evaluate("scrollTo(0,document.body.scrollHeight)");await pg.wait_for_timeout(400)
        await pg.evaluate("scrollTo(0,document.body.scrollHeight)");await pg.wait_for_timeout(400)
        shownP=await pg.evaluate("""shown.filter(c=>/^OA5-\\d{3}P$/.test(c.key)).map(c=>c.key)""")
        print('shown P',shownP,'shown total',await pg.evaluate("shown.length"))
        imgs=await pg.evaluate("""[...document.querySelectorAll('.card img')].map(i=>i.getAttribute('src')||'').filter(s=>/0000000433|0000000435/.test(s)).length""")
        print('P images in grid',imgs)
        # パラレルのカードを開いてみる
        await pg.evaluate("""(()=>{const i=shown.findIndex(c=>c.key==='OA5-017P');openView(i)})()""");await pg.wait_for_timeout(300)
        print('view',await pg.evaluate("document.querySelector('#view').innerText.slice(0,120).replace(/\\n/g,' / ')"))
        await pg.screenshot(path='/tmp/t65_view.png')
        print('errors',errs)
        await b.close()
asyncio.run(main())
