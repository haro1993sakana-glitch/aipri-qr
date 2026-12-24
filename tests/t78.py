import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# UI再設計 11a（2026-12-10i）：上下メニューの役わけ・検索バー・セーブデータを右上に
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
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(4000)  # はじめの読みこみ（pull）が終わるのを待つ
        E=pg.evaluate
        # 上のタブは6つ（12b でついか）・下のメニュー
        seg=await E("[...document.querySelectorAll('#seg button')].map(b=>b.textContent.trim())")
        ck('上のタブは6つ',seg==['すべて','ひみつ','おねがい','プリマジ','バース','ついか'],seg)
        nav=await E("[...document.querySelectorAll('#tabs button')].map(b=>b.textContent.trim())")
        ck('下のメニュー（14a：＋は右下）',nav==['お気に入り','図鑑','Web','コーデ','タグ'],nav)
        # スワイプの行き先に マイキャラ・マイコーデ が入らない
        ck('スワイプは5シリーズだけ',await E("!swipeSteps().some(s=>s[0]==='マイキャラ'||s[0]==='マイコーデ')"))
        # マイコーデ・マイキャラ・セーブデータを用意
        await E("""S.added=[...S.added.filter(a=>!isCharaRow(a)),
          {id:'t78s1',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-A'),created:1},
          {id:'t78f1',series:'マイキャラ',name:'テストA',coord:'レモンの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-A'),created:2},
          {id:'t78m1',series:'マイコーデ',name:'みどりのコーデ トップス',coord:'みどりのコーデ',part:'トップス',chara:'テストA',link:'',qr:btoa('MY-1'),created:3,group:'マイコーデ'}];build();refresh()""")
        await pg.wait_for_timeout(300)
        # 右上のセーブデータ（1つ）→ すぐ大きく
        ck('右上のセーブボタン',await E("!$('svtop').hidden"))
        await pg.click('#svtop');await pg.wait_for_timeout(300)
        ck('1つならすぐ大きく',await E("$('zoom').classList.contains('open')&&document.querySelectorAll('#zoom img[alt=QR]').length===1"))
        await E("closeZoom()")
        # 2つ以上 → リストから1つ
        await E("S.added=[...S.added,{id:'t78s2',series:'マイキャラ',name:'テストB',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-B'),created:4}];build();refresh()")
        await pg.click('#svtop');await pg.wait_for_timeout(300)
        ck('2つならリスト',await E("document.querySelectorAll('#sheet .mcpi[data-i]').length")==2)
        await pg.click('#sheet .mcpi >> text=テストB');await pg.wait_for_timeout(300)
        ck('えらんだ1つだけ大きく',await E("$('zoom').classList.contains('open')&&document.querySelector('#zoom .svzh b').textContent==='テストB'&&document.querySelectorAll('#zoom img[alt=QR]').length===1"))
        await E("closeZoom()")
        # マイキャラにマイコーデ・検索
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(300)
        ck('マイキャラに上のタブは出ない',await E("!$('seg')"))
        await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(300)   # 34a ［マイキャラ］のタブの ぜんぶ
        ck('40a Web に マイコーデは まざらない',await E("shown.length>0&&shown.every(x=>x._fc)"))
        ck('マイキャラの検索バー',await E("!!$('q2')&&$('q2').dataset.k==='chara'"))
        await pg.fill('#q2','レモン');await pg.wait_for_timeout(300)
        ck('検索：Webフレンドコード',await E("[...document.querySelectorAll('#mcbox .card:has(.fcs) .nm')].map(x=>x.textContent).join()")=='レモンの服')
        ck('検索：マイコーデは0',await E("document.querySelectorAll('#mcbox .card:not(:has(.fcs))').length")==0)
        await pg.fill('#q2','みどり');await pg.wait_for_timeout(300)
        ck('40a Web の検索に マイコーデは 出ない',await E("document.querySelectorAll('#mcbox .card').length")==0);await pg.fill('#q2','')
        await pg.click('#tabs [data-t="mix"]');await pg.wait_for_timeout(300);await pg.fill('#q2','みどり');await pg.wait_for_timeout(300)
        ck('検索：マイコーデ',await E("document.querySelectorAll('#mcbox .card:not(:has(.fcs))').length")==1 and await E("document.querySelectorAll('#mcbox .card:has(.fcs)').length")==0)
        await pg.click('#mcbox .card:not(:has(.fcs))');await pg.wait_for_timeout(300)
        ck('36a マイコーデも すぐ QR',await E("!!document.querySelector('#zoom.open.scan .holo')&&SCAN.series==='マイコーデ'&&!$('view').classList.contains('open')"))
        await E("closeZoom()");await pg.fill('#q2','');await pg.wait_for_timeout(200)
        # すべての検索にマイコーデが入る
        await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(200)
        ck('図鑑にもどる（5シリーズのどれか）',await E("SERIES_TOP.some(x=>x.key===U.ser)"),await E("U.ser"))
        await E("U.ser='すべて';U.grp='__all';refresh()");await pg.fill('#q','みどりのコーデ');await pg.wait_for_timeout(300)
        ck('すべての検索にマイコーデ',await E("shown.some(c=>c.series==='マイコーデ')"))
        await pg.fill('#q','');await pg.wait_for_timeout(200)
        # お気に入りの検索
        await E("(()=>{const l=COORDS.filter(c=>c.series==='おねがいアイプリ').slice(0,3);l.forEach(c=>{S.items[c.key]=Object.assign({},S.items[c.key]||{},{fav:true})});window.__fv=l.map(c=>nameOf(c))})()")
        await pg.click('#tabs [data-t="fav"]');await pg.wait_for_timeout(300)
        n0=await E("document.querySelectorAll('#list .card').length")
        w=await E("window.__fv[1]")
        await pg.fill('#q2',w);await pg.wait_for_timeout(300)
        n1=await E("document.querySelectorAll('#list .card').length")
        ck('お気に入りの検索',n0>=3 and 1<=n1<n0,(n0,n1,w))
        await pg.fill('#q2','ぜったいにないことば');await pg.wait_for_timeout(200)
        ck('お気に入り：見つからない',await E("document.querySelector('#list .empty b').textContent")=='見つかりませんでした')
        # フレンドカードの検索バー
        ck('フレンドカードのタブはない（20a。図鑑の しぼる へ）',await E("!document.querySelector('#tabs [data-t=\"friend\"]')&&!('friend' in U.qs)"))
        # 前のバージョンで「マイコーデ」タブをおぼえていても、すべてで開く
        await E("ls.set('aipri4-ser','マイコーデ')");await pg.reload();await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(500)
        ck('古い マイコーデ はすべてに',await E("U.ser")=='すべて')
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/t78_chara.png')
        await E("document.querySelector('.mcsave')&&document.querySelector('.mcsave').scrollIntoView()");await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/t78_save.png')
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
