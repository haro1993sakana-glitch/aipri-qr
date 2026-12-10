import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio,json,base64
from playwright.async_api import async_playwright
S1='/mnt/user-data/uploads/5b3c00d2-image.jpg';S2='/mnt/user-data/uploads/71aee6be-image.jpg'
FY=FIX+'/fc/yu.png';FZ=FIX+'/fc/yz.png'
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
SHOT=[]
async def shot(pg,n):
    await pg.wait_for_timeout(250);await pg.screenshot(path=f'/tmp/t52_{n}.png');SHOT.append(n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        await pg.route('**/*',route)
        await pg.add_init_script(path=FIX+'/gasmock8.js')
        # 前に入れたセーブカード（シリーズ「セーブカード」）があるとき
        await pg.add_init_script("""(()=>{const t=setInterval(()=>{if(window.google&&window.google.script){clearInterval(t)}},5)})()""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        # マイキャラ（下のメニュー）
        await pg.click('#tabs [data-t="chara"]');await shot(pg,'01empty')
        print('nav',await pg.evaluate("[U.tab,U.ser,document.querySelector('#tabs [aria-current]').dataset.t,(document.querySelector('#seg [aria-pressed=true]')||{textContent:'(上のタブなし)'}).textContent]"))
        # ももたん：セーブカード＋フレコ
        await pg.click('#fab');await pg.click('#mcacc');await pg.click('#mapnew')
        await pg.evaluate("window.__ocr=['ILE\\nWEBセーブカード\\nももたん']")
        await pg.set_input_files('#mf_save',S1);await pg.wait_for_function("!document.querySelector('#sheet').textContent.includes('読みとり中')",timeout=20000);await pg.wait_for_timeout(700)
        print('name after save',await pg.input_value('#svname'))
        await pg.set_input_files('#mf_fc',FY);await pg.wait_for_timeout(1500)
        print('ocr calls',await pg.evaluate("window.__calls.filter(x=>x.startsWith('ocr')).length"),'thumb auto',await pg.evaluate("!!document.querySelector('#sheet .svform .svic img')"))
        await shot(pg,'02form')
        await pg.click('#svart');await shot(pg,'03crop');await pg.click('#svcok')
        await pg.click('#svsave');await pg.wait_for_timeout(800)
        # あいこ：フレコだけ → あとからセーブカード
        await pg.click('#fab');await pg.click('#mcacc');await pg.click('#mapnew');await pg.evaluate("window.__ocr=['フレンドコード\\nあいこ']")
        await pg.set_input_files('#mf_fc',FZ);await pg.wait_for_timeout(1800)
        print('name fc',await pg.input_value('#svname'))
        await pg.fill('#svname','あいこ');await pg.click('#svsave');await pg.wait_for_timeout(800)
        await shot(pg,'04list')
        await pg.click('.mctabs [data-k] >> nth=1');await pg.wait_for_timeout(200);await pg.click('#fab');await pg.click('#mcacc');await pg.click('#sheet [data-sva] >> nth=0');await pg.wait_for_timeout(200)
        print('quick add opened',await pg.evaluate("!!document.getElementById('mf_save')"))
        await pg.set_input_files('#mf_save',S2);await pg.wait_for_timeout(1500);await pg.click('#svsave');await pg.wait_for_timeout(800)
        st=await pg.evaluate("myCharas().map(c=>[c.name,!!c.save,!!c.fc,!!c.thumb,c.rows.length])");print('charas',st)
        print('rows',await pg.evaluate("S.added.filter(isCharaRow).map(a=>[a.series,a.name,a.part])"))
        # 同じQRをべつのキャラに → だめ
        await pg.click('#fab');await pg.click('#mcacc');await pg.click('#mapnew');await pg.set_input_files('#mf_fc',FY);await pg.wait_for_timeout(1500)
        print('dup',await pg.evaluate("(document.querySelector('.svmsg')||{}).textContent"));await pg.click('#svx')
        # QRを出す
        await pg.click('.mctabs [data-k] >> nth=0');await pg.wait_for_timeout(200);await pg.click('#mcbox .card:has(.fcb) >> nth=0');await shot(pg,'05zoomfc')
        res=await pg.evaluate("""(async()=>{const im=document.querySelector('#zoom.open .holo img');await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d');g.drawImage(im,0,0);
          const q=jsQR(g.getImageData(0,0,c.width,c.height).data,c.width,c.height);return {same:!!q&&btoa(String.fromCharCode(...q.binaryData))===myCharas()[0].fc.qr,ver:q&&q.version,use:document.querySelector('#zoom .use').textContent}})()""")
        print('zoom fc',res)
        print('one qr only',await pg.evaluate("document.querySelectorAll('#zoom img[alt=QR]').length"));await pg.click('#zx');await pg.click('#svtop');await shot(pg,'06zoomsave')
        print('zoom save title',await pg.evaluate("[document.querySelector('#zoom .svzh small').textContent,document.querySelector('#zoom .use').textContent]"))
        await pg.click('#zx')
        # なまえをかえる（ほかの行もそろう）
        await pg.click('.mctabs [data-k] >> nth=1');await pg.wait_for_timeout(200);await pg.click('#mced');await pg.fill('#svname','あい');await pg.click('#svsave');await pg.wait_for_timeout(800)
        print('renamed',await pg.evaluate("S.added.filter(isCharaRow).map(a=>a.name)"))
        # 同じ名前はだめ
        await pg.click('.mctabs [data-k] >> nth=1');await pg.wait_for_timeout(200);await pg.click('#mced');await pg.fill('#svname','ももたん');await pg.click('#svsave');await pg.wait_for_timeout(500)
        print('clash',await pg.evaluate("(document.querySelector('.svmsg')||{}).textContent"));await pg.fill('#svname','あいこ');await pg.click('#svsave');await pg.wait_for_timeout(600)
        # 上のタブ：マイキャラ ⇄ ほかのシリーズ
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        print('nav2',await pg.evaluate("[U.ser,document.querySelector('#tabs [aria-current]').dataset.t]"))
        await pg.click('#tabs [data-t="chara"]');await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        print('back to',await pg.evaluate("U.ser"))
        # マイコーデ：フレコを自動で見つける
        fz=await pg.evaluate("myCharas().find(c=>c.name==='あいこ').fc.qr")
        await pg.evaluate("U.ser='マイコーデ';refresh()");await pg.wait_for_timeout(200)
        await pg.click('#addqr')
        await pg.evaluate("(fz=>{window.decodeAll=im=>[{qr:btoa('my1'),x:.7,y:.2,w:.2,h:.2},{qr:btoa('my2'),x:.7,y:.5,w:.2,h:.2},{qr:fz,x:.2,y:.8,w:.25,h:.25}]})('%s')"%fz);await pg.evaluate("window.decodeAllPlus=async im=>window.decodeAll(im)")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_timeout(1200)
        print('auto fc',await pg.evaluate("[...document.querySelectorAll('.qpick')].map(q=>(q.querySelector('.opt[aria-pressed=true]')||{}).textContent+'|'+((q.querySelector('.who .opt[aria-pressed=true]')||{}).textContent||''))"))
        await shot(pg,'07myadd')
        for i,v in enumerate(['トップス','アウター']):
            await pg.click(f'.qpick >> nth={i} >> .opts[data-i] .opt[data-v="{v}"]')
        await pg.click('#aok');await pg.wait_for_timeout(1200)
        print('my rows',await pg.evaluate("S.added.filter(a=>a.series==='マイコーデ').map(a=>[a.part,a.chara])"))
        await pg.click('.card >> nth=0');await pg.wait_for_timeout(400);await shot(pg,'08myview')
        print('view labels',await pg.evaluate("[...document.querySelectorAll('#view .qbox .lb span')].map(x=>x.textContent)"))
        await pg.click('#view .qbox[data-z]:has-text("あいこのフレコ")');await pg.wait_for_timeout(300)
        print('fc use in coord',await pg.evaluate("[...document.querySelectorAll('#zoom .zl span, #zoom .use')].map(x=>x.textContent)"));await pg.click('#zx');await pg.click('#vclose')
        # グミ（おねがい）：アウター・フレカ・ほかのキャラのフレカ
        await pg.evaluate("U.ser='おねがいアイプリ';refresh()");await pg.wait_for_timeout(200)
        await pg.evaluate("openAdd({coord:COORD_BY['OG3-004']||COORDS.find(c=>c.series==='おねがいアイプリ'&&/グミ/.test(c.group))})")
        await pg.evaluate("window.decodeAll=im=>[0,1,2,3].map(i=>({qr:btoa('gm'+i+Date.now()),x:.2+.2*i,y:.5,w:.15,h:.15}))");await pg.evaluate("window.decodeAllPlus=async im=>window.decodeAll(im)")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_timeout(1200)
        print('gumi opt labels',await pg.evaluate("[...[...document.querySelectorAll('.qpick')][0].querySelectorAll('.opts[data-i] .opt')].map(b=>b.textContent)"))
        await pg.click('.qpick >> nth=0 >> .opts[data-i] .opt[data-v="アウター"]')
        await pg.click('.qpick >> nth=1 >> .opts[data-i] .opt[data-v="カード"]')
        await pg.click('.qpick >> nth=2 >> .opts[data-i] .opt[data-v="カード"]')
        whos=await pg.evaluate("[...[...document.querySelectorAll('.qpick')][2].querySelectorAll('.who .opt')].map(b=>b.textContent)");print('who list',whos)
        await pg.click('.qpick >> nth=2 >> .who .opt[data-v="あおい"]')
        await pg.click('.qpick >> nth=3 >> .opts[data-i] .opt[data-v="シューズ"]')
        await shot(pg,'09gumi')
        await pg.click('#aok');await pg.wait_for_timeout(1500)
        print('gumi rows',await pg.evaluate("S.added.filter(a=>/^gm/.test(atob(a.qr||'')||'')).map(a=>a.part)"))
        c=await pg.evaluate("(()=>{const c=COORD_BY['OG3-004']||COORDS.find(c=>c.series==='おねがいアイプリ'&&/グミ/.test(c.group));return shown.indexOf(c)})()")
        await pg.evaluate("(()=>{const c=COORD_BY['OG3-004']||COORDS.find(c=>c.series==='おねがいアイプリ'&&/グミ/.test(c.group));shown=[c];openView(0)})()");await pg.wait_for_timeout(400)
        await shot(pg,'10gumiview')
        print('gumi labels',await pg.evaluate("[...document.querySelectorAll('#view .qbox .lb span')].map(x=>x.textContent)"),await pg.evaluate("document.querySelector('#view .qrgrid+.hint, #view .board~.hint')?.textContent"))
        await pg.click('#view .qbox.cardq >> nth=0');await pg.wait_for_timeout(300)
        print('gumi card zoom',await pg.evaluate("[...document.querySelectorAll('#zoom .zl span, #zoom .use')].map(x=>x.textContent)"));await pg.click('#zx')
        # 絵をかえる
        await pg.click('#vdel');await pg.wait_for_timeout(200);await shot(pg,'11manage')
        await pg.set_input_files('#mapic',FIX+'/mycoord.jpg');await pg.wait_for_timeout(800)
        print('pic changed',await pg.evaluate("document.querySelector('.toast')?.textContent||''"))
        await pg.click('#vclose')
        # マイコーデのヘッダー：進みぐあい・だんのボタンなし
        await pg.evaluate("U.ser='マイコーデ';refresh()");await shot(pg,'12myhead')
        print('my head',await pg.evaluate("[$('prog').innerHTML.length,!!$('grpbtn')]"))
        # 使いかた
        await pg.click('#tabs [data-t="fav"]');await pg.click('#tohelp');await pg.evaluate("document.querySelectorAll('.manual details').forEach(d=>d.open=true)");await pg.evaluate("[...document.querySelectorAll('.manual summary')].find(s=>s.textContent.includes('種類')).scrollIntoView()");await shot(pg,'13help')
        # 消す
        await pg.click('#tabs [data-t="chara"]');await pg.click('.mctabs [data-k] >> nth=1');await pg.wait_for_timeout(200);await pg.click('#mced');await pg.click('#svdel');await pg.click('#svy');await pg.wait_for_timeout(600)
        print('after delete',await pg.evaluate("myCharas().map(c=>c.name)"),'cache',await pg.evaluate("IS_GAS"))
        print('errs',errs)
        await b.close()
asyncio.run(main())
