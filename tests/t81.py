import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# UI再設計 11d（2026-12-10l）：所持管理・表記（Webフレンドコード／フレンドカード）・ダブりとマイキャラの文字読みとりをなくす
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
BAD="(()=>{const t=document.body.innerText;return ['フレコ','フレカ','ダブり'].filter(w=>t.includes(w))})()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        # 所持管理：おねがいは全部のだん・パラレルまで
        r=await E("(()=>{const l=COORDS.filter(c=>c.series==='おねがいアイプリ'&&!/^MC:/.test(c.key));return [l.length,l.filter(c=>!c.ownIds.length).map(c=>c.key),new Set(l.map(c=>c.group)).size,l.filter(c=>/P$/.test(c.key)).length]})()")
        ck('おねがいは全部もってるを記録できる',r[0]>0 and not r[1],r[:1]+r[2:]+[r[1][:5]])
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        ck('もってないはうすく',await E("document.querySelectorAll('#list .card.off').length>0"))
        # しぼりこみに ダブり がない
        await pg.click('#fbtn');await pg.wait_for_timeout(300)
        o=await E("[...document.querySelectorAll('#sheet .opts button')].map(b=>b.textContent.trim())")
        ck('しぼりこみに ダブり なし','ダブり' not in o and 'もってない' in o)
        await E("closeSheet()");await pg.wait_for_timeout(200)
        # カードの画面：もってる／もってないの2つだけ
        await E("openView(0)");await pg.wait_for_timeout(400)
        ck('カードはもってる・もってない',await E("!!$('otog')&&/もってる|もってない/.test($('otog').textContent)&&!/[＋−]/.test(document.querySelector('#view .ownrow').textContent)"))
        await pg.click('#otog');await pg.wait_for_timeout(300)
        ck('タップで もってる',await E("owned(shown[cur])"))
        ck('カード画面にフレコ・フレカなし',await E(BAD)==[],await E(BAD))
        await E("closeView()");await pg.wait_for_timeout(300)
        # 表記
        ck('ラベル',await E("[partLabel('カード'),partLabel('フレコ'),partLabel('フレコ:あ'),cardLabel({who:'みつき'})].join('|')")=='フレンドカード|Webフレンドコード|あのWebフレンドコード|フレンドカード（みつき）')
        # マイキャラの編集：文字読みとりをしない
        ck('マイキャラ編集は ocrImages を使わない',await E("!/ocrImages/.test(openCharaEdit.toString())&&typeof nameCrop==='undefined'"))
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(300)
        await E("openCharaEdit(null)");await pg.wait_for_timeout(300)
        t=await E("$('sheet').innerText")
        ck('マイキャラ編集の表記','Webフレンドコード' in t and 'フレコ' not in t,t[:80])
        await E("closeSheet()");await pg.wait_for_timeout(300)
        ck('マイキャラ画面にフレコなし',await E(BAD)==[],await E(BAD))
        # QRをたす：どの QR？ のボタン
        await E("openAdd()");await pg.wait_for_timeout(300)
        ck('QRをたすにフレコなし',await E("!/フレコ|フレカ/.test($('sheet').innerText)"))
        await E("closeSheet()");await pg.wait_for_timeout(300)
        # 使いかた
        await pg.click('#tabs [data-t="fav"]');await pg.click('#tohelp');await pg.wait_for_timeout(300)
        await E("document.querySelectorAll('.manual details').forEach(d=>d.open=true)")
        ck('使いかたにフレコ・フレカ・ダブりなし',await E(BAD)==[],await E(BAD))
        ck('使いかたは正式名',await E("(()=>{const t=document.querySelector('.manual').innerText;return t.includes('Webフレンドコード')&&t.includes('フレンドカード')})()"))
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
