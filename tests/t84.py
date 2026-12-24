import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# UI再設計 11g（2026-12-11c）：マイキャラの一覧に Webフレンドコードとマイコーデをまとめる・関連に同じアイテム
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
FC="#mcbox .card:has(.fcs)";MY="#mcbox .card:not(:has(.fcs))"
NMS="(sel)=>[...document.querySelectorAll(sel+' .nm')].map(x=>x.textContent)"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        off=await E("(()=>{const c=COORDS.find(c=>c.series==='おねがいアイプリ'&&c.parts.some(x=>x.qa))||COORDS.find(c=>c.series!=='マイコーデ'&&qrs(c).some(x=>x.qa));const it=qrs(c).find(x=>x.qa);return [c.key,it.qa]})()")
        await E("""(q=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
          {id:'t84s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-A'),created:1},
          {id:'t84f1',series:'マイキャラ',name:'テストA',coord:'レモンの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-1'),created:2},
          {id:'t84f2',series:'マイキャラ',name:'テストA',coord:'ミントの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-2'),created:3},
          {id:'t84m1',series:'マイコーデ',name:'Aのコーデ トップス',coord:'Aのコーデ',part:'トップス',chara:'テストA',link:'',qr:q,created:4,group:'マイコーデ'},
          {id:'t84m2',series:'マイコーデ',name:'なしのコーデ トップス',coord:'なしのコーデ',part:'トップス',chara:'',link:'',qr:btoa('MY-2'),created:5,group:'マイコーデ'},
          {id:'t84m3',series:'マイコーデ',name:'公式キャラのコーデ トップス',coord:'公式キャラのコーデ',part:'トップス',chara:'みつき',link:'',qr:btoa('MY-3'),created:6,group:'マイコーデ'}];build();refresh()})"""+"('"+off[1]+"')")
        await pg.click('#tabs [data-t="chara"]');await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(300)
        ck('［マイキャラ］のタブ：テストAの Webフレンドコード2（40a マイコーデは コーデのタブ）',await E("document.querySelectorAll('"+FC+"').length")==2 and await E("document.querySelectorAll('"+MY+"').length")==0)
        ck('下のマイコーデ欄はない',await E("!document.querySelector('.mycsec')"))
        ck('図鑑と同じ一覧',await E("!!document.querySelector('#mcbox .grid')&&!document.querySelector('.fcgrid')"))
        ck('大きい＋のわくはない',await E("!document.querySelector('.fcc.add')&&!document.querySelector('.mcadds')&&$('fab').dataset.a==='chara'"))
        await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(200)   # 24a キャラのタイル（第1階層）
        chip=await E("(b=>b&&b.querySelector('small').textContent)(document.querySelector('.chchip[data-k=\"c:テストA\"]'))")
        ck('キャラの数は Webフレンドコードだけ',chip=='2',chip)
        await E("U.tab='mix';U.mixSel='';refresh()");r=[await E("shown.map(x=>x.name)"),await E("[...document.querySelectorAll('#mcchips [data-k]')].map(b=>b.dataset.k)")]
        ck('40a コーデのタブ：マイコーデ 3つ・チップは キャラ3しゅるい（キャラなしは さいご）',sorted(r[0])==sorted(['Aのコーデ','なしのコーデ','公式キャラのコーデ']) and sorted(r[1])==['c:テストA','e:','o:みつき'] and r[1][-1]=='e:',r)
        await E("U.tab='coords';U.ser='マイキャラ';U.mcGrp='mine';U.mcSel='';refresh()")
        await pg.click('.chchip[data-k="c:テストA"]');await pg.wait_for_timeout(300)
        n=await E("("+NMS+")('#mcbox .card')")
        ck('テストA：Webフレンドコードだけ',sorted(n)==sorted(['レモンの服','ミントの服']),n)
        # ⚙️ の列数がきく
        await E("ls.set('aipri5-cols',5);applyView()")
        ck('⚙️ の列数（5）',await E("getComputedStyle(document.querySelector('#mcbox .grid')).gridTemplateColumns.split(' ').length")==5)
        await E("ls.set('aipri5-cols',0);applyView()")
        # えらんでいるキャラにつけて作る
        await E("window.__o=[];window.openMix=o=>window.__o.push(['mix',o&&o.chara]);window.openAdd=o=>{window.__o.push(['add',o&&o.chara,o&&o.series]);if(!o)window.__st=new Error().stack};0")
        await E("U.tab='mix';refresh()");await pg.click('.chchip[data-k="c:テストA"]')
        await pg.click('#fab');await pg.click('#mixb');await pg.click('#fab');await pg.click('#addqr')
        ck('コーデを作る・画像からたすはテストAに',await E("window.__o")==[['mix','テストA'],['add','テストA','マイコーデ']],[await E("window.__o"),await E("window.__st")])
        await pg.reload();await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=120000);await pg.wait_for_timeout(1500)   # 24a マイキャラは キャラのタイルで ひらくことがある（.card を待たない）
        await E("""(q=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
          {id:'t84s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-A'),created:1},
          {id:'t84f1',series:'マイキャラ',name:'テストA',coord:'レモンの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-1'),created:2},
          {id:'t84m1',series:'マイコーデ',name:'Aのコーデ トップス',coord:'Aのコーデ',part:'トップス',chara:'テストA',link:'',qr:q,created:4,group:'マイコーデ'},
          {id:'t84m2',series:'マイコーデ',name:'なしのコーデ トップス',coord:'なしのコーデ',part:'トップス',chara:'',link:'',qr:btoa('MY-2'),created:5,group:'マイコーデ'}];build();refresh()})"""+"('"+off[1]+"')")
        await pg.click('#tabs [data-t="chara"]');await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(300)
        # Webフレンドコードをおす → QR が大きく
        await pg.click(FC+' >> nth=0');await pg.wait_for_timeout(300)
        ck('Webフレンドコードは QR を大きく',await E("$('zoom').classList.contains('open')&&!$('view').classList.contains('open')"))
        await E("closeZoom()");await pg.wait_for_timeout(200)
        # キャラなしのマイコーデ → くわしい画面から マイキャラをえらぶ
        await E("U.tab='mix';U.mixSel='';refresh()");await pg.wait_for_timeout(200)
        await E("(()=>{const i=[...document.querySelectorAll('#mcbox .card')].findIndex(c=>shown[+c.dataset.i].name==='なしのコーデ');document.querySelectorAll('#mcbox .card')[i].click()})()");await pg.wait_for_timeout(400)
        await pg.click('#zmore');await pg.click('#zview');await pg.wait_for_timeout(400)   # 36a すぐ QR → ⋮ → くわしい画面
        ck('くわしい画面はマイコーデだけで左右',await E("$('view').classList.contains('open')&&!shown.some(x=>x._fc)"))
        ck('マイキャラをえらぶボタン',await E("!!$('vmych')&&$('vmych').textContent.includes('マイキャラをえらぶ')"))
        await pg.click('#vmych');await pg.wait_for_timeout(300)
        ck('マイキャラが先頭',await E("document.querySelector('#nch .opt').textContent.trim()")=='テストA')
        await pg.click('#nch .opt >> nth=0');await pg.click('#nms');await pg.wait_for_timeout(300)
        ck('テストAになった',await E("COORDS.find(c=>c.name==='なしのコーデ').chara")=='テストA')
        await E("closeView()");await pg.wait_for_timeout(300)
        ck('キャラが 1人だけなら チップは 出さない',await E("!$('mcchips')"))
        ck('テストAの中に出る','なしのコーデ' in await E("("+NMS+")('#mcbox .card')"))
        # 関連：同じアイテム
        await E("(()=>{const c=COORDS.find(c=>c.name==='Aのコーデ');shown=[c];openView(0)})()");await pg.wait_for_timeout(500)
        rk=await E("[...document.querySelectorAll('#view .relc')].map(b=>b.dataset.rel)")
        ck('マイコーデの関連に公式カード',off[0] in rk,(off[0],rk[:6]))
        await E("closeView()");await E("(()=>{const c=COORD_BY['"+off[0]+"'];shown=[c];openView(0)})()");await pg.wait_for_timeout(500)
        rk2=await E("[...document.querySelectorAll('#view .relc')].map(b=>b.dataset.rel)")
        mk=await E("COORDS.find(c=>c.name==='Aのコーデ').key")
        ck('公式カードの関連にマイコーデ',mk in rk2,(mk,rk2[:6]))
        await E("closeView()")
        await pg.screenshot(path=_os.path.join(__import__('tempfile').gettempdir(),'t84.png'))
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
