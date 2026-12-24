import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# UI再設計 11e（2026-12-11a）：お気に入り・マイキャラのならべかえ（ドラッグ、見えないタグ 順:）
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
SHOT=_os.path.join(tempfile.gettempdir(),'t82')
async def drag(pg,sel,a,b):
    A=await pg.locator(sel+' >> nth=%d'%a).bounding_box();B=await pg.locator(sel+' >> nth=%d'%b).bounding_box()
    x0,y0=A['x']+A['width']/2,A['y']+A['height']/2;x1,y1=B['x']+B['width']/2,B['y']+B['height']/2
    await pg.mouse.move(x0,y0);await pg.mouse.down()
    for i in range(1,11): await pg.mouse.move(x0+(x1-x0)*i/10,y0+(y1-y0)*i/10);await pg.wait_for_timeout(16)
    await pg.mouse.up();await pg.wait_for_timeout(300)
# 13b：並び順は記録の ord（{場所:数}）。前のシート（v1）に送るときだけ「順:」の見えないタグになる
TAGS="(scope)=>Object.fromEntries(Object.entries(S.items).map(([k,v])=>[k,String((v.ord||{})[scope]??'')]).filter(x=>x[1]))"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        await E("ls.set('aipri5-title',true);applyView()")
        await E("COORDS.filter(c=>c.series==='おねがいアイプリ').slice(0,60).forEach(c=>setState(c.key,{fav:true}));refresh()")
        await pg.click('#tabs [data-t="fav"]');await pg.wait_for_timeout(300)
        n0=await E("document.querySelectorAll('#favbox .card').length")
        before=await E("shown.map(c=>c.key)")
        await pg.click('[data-reorder="fav"]');await pg.wait_for_timeout(300)
        ck('ならべかえモード',await E("$('favbox').classList.contains('reorder')&&U.reorder==='fav'"))
        ck('モード中は全部出す',await E("document.querySelectorAll('#favbox .card').length")==60,(n0,await E("document.querySelectorAll('#favbox .card').length")))
        await pg.click('#favbox .card >> nth=1');await pg.wait_for_timeout(200)
        ck('モード中はタップで開かない',await E("!$('view').classList.contains('open')"))
        await drag(pg,'#favbox .card',2,0)
        after=await E("shown.map(c=>c.key)")
        ck('ドラッグで入れかわる',after[:3]==[before[2],before[0],before[1]],(before[:3],after[:3]))
        t1=await E('('+TAGS+")('fav')")
        ck('見えないタグで保存（はじめは全部に番号）',len(t1)==60,len(t1))
        await E("ls.set('aipri5-favord',[])")
        ck('ほかの端末でも同じ順（タグから）',await E("favOrdered(COORDS.filter(c=>cstate(c).fav)).map(c=>c.key)")==after)
        await drag(pg,'#favbox .card',0,3)
        after2=await E("shown.map(c=>c.key)")
        t2=await E('('+TAGS+")('fav')")
        ch=[k for k in t2 if t2[k]!=t1.get(k)]
        ck('2回目は動かした1つだけ送る',ch==[after[0]] and after2[3]==after[0],(ch,after2[:4]))
        await pg.screenshot(path=SHOT+'_fav.png')
        await pg.click('[data-reorder="fav"]');await pg.wait_for_timeout(200)
        ck('おわり',await E("U.reorder===''&&!$('favbox').classList.contains('reorder')"))
        await E("openView(0)");await pg.wait_for_timeout(300)
        ck('順のタグは見えない',await E("!/順:/.test($('view').innerText)"))
        ck('順のタグで検索にかからない',await E("!hay(shown[0]).includes('順:')"))
        await E("closeView()");await pg.wait_for_timeout(300)
        # 長おしで入る
        await E("""(()=>{const c=document.querySelector('#favbox .card');const r=c.getBoundingClientRect();const t=new Touch({identifier:1,target:c,clientX:r.left+20,clientY:r.top+20});c.dispatchEvent(new TouchEvent('touchstart',{touches:[t],changedTouches:[t],bubbles:true}))})()""")
        await pg.wait_for_timeout(800)
        ck('長おしでならべかえモード',await E("U.reorder")=='fav')
        await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        ck('画面をかえるとおわり',await E("U.reorder")=='')
        await pg.click('#tabs [data-t="fav"]');await pg.fill('#q2',await E("nameOf(COORD_BY[shown[0]?shown[0].key:''])||'あ'"));await pg.wait_for_timeout(300)
        ck('さがし中はならべかえボタンなし',await E("!document.querySelector('[data-reorder]')"))
        await pg.fill('#q2','')
        # マイキャラ：Webフレンドコード・マイコーデ
        await E("""S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
          ...['あ','い','う'].map((x,i)=>({id:'t82f'+i,series:'マイキャラ',name:'テストA',coord:x+'のふく',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC'+i),created:i+1})),
          ...['か','き','く'].map((x,i)=>({id:'t82m'+i,series:'マイコーデ',name:x+'コーデ トップス',coord:x+'コーデ',part:'トップス',chara:'テストA',link:'',qr:btoa('MY'+i),created:10+i,group:'マイコーデ'}))];build();refresh()""")
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(300)
        await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(200)
        K="[...document.querySelectorAll('#mcbox .card')].map(c=>shown[+c.dataset.i].key)"
        mb=await E(K)
        await pg.click('[data-reorder="mc"]');await pg.wait_for_timeout(200)
        ck('マイキャラのならべかえ',await E("$('mcbox').classList.contains('reorder')&&!$('fcadd')"))
        await E("$('mcbox').scrollIntoView({block:'center'})");await pg.wait_for_timeout(200)
        await drag(pg,'#mcbox .card',4,0)
        ma=await E(K)
        ck('マイコーデを Webフレンドコードの前へ',ma[0]==mb[4] and ma[1:]==mb[:4]+mb[5:],(mb,ma))
        ck('順の記録（mc）・v1 では見えないタグで送る',await E("typeof (st('"+mb[4]+"').ord||{}).mc==='number'&&legacyEncode(st('"+mb[4]+"')).tags.some(t=>t.startsWith('順:mc:'))&&!(st('"+mb[4]+"').tags||[]).length"))
        await pg.screenshot(path=SHOT+'_chara.png')
        await pg.click('[data-reorder="mc"]');await pg.wait_for_timeout(200)
        await E("U.ser='すべて';U.tab='coords';refresh()");await pg.wait_for_timeout(300)
        await E("U.ser='マイキャラ';refresh()");await pg.wait_for_timeout(300)
        ck('もどってきても同じ順',await E(K)==ma)
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
