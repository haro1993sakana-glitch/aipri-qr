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
extra.append(['OA5-020P','おねがいアイプリ','5だん','','','ミラクルダイヤモンドブルー（パラレル）','',99999,1,''])
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL+';window.__extraCards='+json.dumps(extra,ensure_ascii=False))
        await pg.add_init_script(path=FIX+'/gasmock_t65.js')
        errs=[];pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
        pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type=='error' and 'Failed to load' not in m.text and 'ERR_' not in m.text else None)
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        def J(x):return json.dumps(x,ensure_ascii=False)
        st="""(()=>({picking:U.picking,body:document.body.classList.contains('picking'),n:$('pkn').textContent,go:!document.querySelector('#pickbar [data-a="fav"]').disabled,pk:document.querySelectorAll('#list .card .pk').length,picked:document.querySelectorAll('#list .card.picked').length,hint:!!document.querySelector('.pickhint'),tools:[...document.querySelectorAll('.tools .fbtn')].map(b=>b.textContent.trim())}))()"""
        # ぐみでしぼる
        await pg.evaluate("""(()=>{U.ser='おねがいアイプリ';U.grp='__all';U.f.chara=['ぐみ'];U.tab='coords';refresh()})()""");await pg.wait_for_timeout(300)
        print('しぼった',await pg.evaluate("shown.length"),await pg.evaluate(st))
        await pg.click('#pickbtn');await pg.wait_for_timeout(300);print('えらぶ ON',await pg.evaluate(st))
        for i in [0,1,2]:
            await pg.click('#list .card[data-i="%d"]'%i);await pg.wait_for_timeout(120)
        print('3まいタップ',await pg.evaluate(st))
        await pg.click('#list .card[data-i="1"]');await pg.wait_for_timeout(120);print('1まい外す',await pg.evaluate(st))
        await pg.screenshot(path='/tmp/t69_pick.png')
        # だんごとの「ぜんぶえらぶ」
        g=await pg.evaluate("document.querySelector('#list .gh .pall').dataset.g")
        await pg.click('#list .gh .pall');await pg.wait_for_timeout(300)
        print('ぜんぶえらぶ',g,await pg.evaluate(st),await pg.evaluate("document.querySelector('#list .gh .pall').textContent"))
        await pg.click('#pkall');await pg.wait_for_timeout(300);print('表示中をぜんぶ',await pg.evaluate(st),await pg.evaluate("$('pkall').textContent"))
        await pg.click('#pkall');await pg.wait_for_timeout(300);print('表示中を外す',await pg.evaluate(st))
        # 5まいえらんで、そのうち2まいを「もってる」に
        for i in range(5):
            await pg.click('#list .card[data-i="%d"]'%i);await pg.wait_for_timeout(80)
        await pg.evaluate("""(()=>{shown.slice(0,2).forEach(c=>setOwned(c,true))})()""");await pg.wait_for_timeout(5200)
        print('5まい',await pg.evaluate(st))
        await pg.click('#pickbar [data-a="meru"]');await pg.wait_for_timeout(400)
        r=await pg.evaluate("""({h:document.querySelector('#sheet h3').innerText,w:(document.querySelector('.mwarn')||{}).textContent||'',t:$('mt').value,d:$('md').value})""")
        print('sheet',r['h'].replace('\n',' / '),'|',r['w']);print('title',r['t']);print(r['d'])
        await pg.screenshot(path='/tmp/t69_sheet.png')
        await pg.evaluate("closeSheet()");await pg.wait_for_timeout(200)
        # もってるモードにすると、えらぶは終わる（えらんだものはのこる）
        await pg.evaluate("scrollTo(0,0)");await pg.wait_for_timeout(400)
        await pg.click('#ownbtn');await pg.wait_for_timeout(200);print('もってるモード',await pg.evaluate(st),await pg.evaluate("U.editing"))
        await pg.evaluate("scrollTo(0,0)");await pg.wait_for_timeout(300)
        await pg.click('#ownbtn');await pg.wait_for_timeout(200)
        await pg.click('#pickbtn');await pg.wait_for_timeout(200);print('もどる',await pg.evaluate(st))
        # 下のメニューで別の画面へ → えらぶは終わる、えらんだものはのこる
        print('えらぶ中の下のメニュー',await pg.evaluate("getComputedStyle(document.querySelector('nav.bottom')).display"),'pick',await pg.evaluate("U.pick.size"))
        await pg.evaluate("(()=>{U.tab='coords';refresh()})()");await pg.wait_for_timeout(200)
        # マイコーデでは、えらぶボタンが出ない
        await pg.evaluate("(()=>{U.ser='マイコーデ';U.f.chara=[];refresh()})()");await pg.wait_for_timeout(200);print('マイコーデ tools',await pg.evaluate(st))
        # 1まいだけ（シングル）→ 1まいの出品文
        await pg.evaluate("(()=>{U.ser='おねがいアイプリ';U.f.chara=[];U.picking=true;U.pick.clear();U.pick.add('OA5-017P');refresh()})()");await pg.wait_for_timeout(200)
        await pg.click('#pickbar [data-a="meru"]');await pg.wait_for_timeout(300);print('1まい',await pg.evaluate("$('mt').value"),'|',await pg.evaluate("document.querySelector('#sheet h3').innerText.replace(/\\n/g,' / ')"))
        await pg.evaluate("closeSheet()")
        # ちがうシリーズ・ちがうキャラ
        await pg.evaluate("(()=>{U.pick.clear();['OA5-017','OA5-020','AP1-001','OG3-004'].forEach(k=>COORD_BY[k]&&U.pick.add(k));refresh()})()")
        await pg.click('#pickbar [data-a="meru"]');await pg.wait_for_timeout(300);print('まぜた',await pg.evaluate("$('mt').value"));print(await pg.evaluate("$('md').value"))
        await pg.evaluate("closeSheet()")
        await pg.click('#pkx');await pg.wait_for_timeout(200);print('やめる',await pg.evaluate(st),'pick',await pg.evaluate("U.pick.size"))
        # ダブりのまとめ売りはそのまま
        print('dup',await pg.evaluate("(meruBulk(poolOf('おねがいアイプリ'))||{title:'なし'}).title"))
        print('errors',errs, await pg.evaluate("ls.get('aipri5-errlog',[]).slice(-3)"))
        await b.close()
asyncio.run(main())
