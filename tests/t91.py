import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 14a（2026-12-11i）：マイキャラのピンチ（一覧の下の空白でも・1回で1だんかい）、パーツえらびは絵の一覧＋ピンチ、
# チャンスのワンタップ、コーデ画面で QR・絵をタップして そのまま ごみ箱へ、下のメニュー4つ＋右下の＋（FAB）
# ピンチは本物の指に近い CDP の Input.dispatchTouchEvent で動かす（ブラウザのスクロール・拡大との取りあいも見る）
# Guard・Evaluator の差し戻し：2本目の指が一覧の外でも 長おし・スワイプが動かない、消えたコーデは閉じる、
# 375×667 でもパーツえらびのボタンが見える、同じアイテムは1つ、マイキャラ0人の見出し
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
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        # このテストは行をサーバー（モック）を通さずに S.added へ入れるので、45秒ごとの読みなおし（pull）で消えないように止める
        await E("window.pull=async()=>{}")
        TMP=__import__('tempfile').gettempdir()
        cdp=await ctx.new_cdp_session(pg)
        async def pinch(cx,cy,a,b,steps=8):
            pts=lambda d:[{'x':cx-d/2,'y':cy,'id':1},{'x':cx+d/2,'y':cy,'id':2}]
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(a)})
            for i in range(1,steps+1):
                d=a+(b-a)*i/steps
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(d)});await asyncio.sleep(0.016)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await asyncio.sleep(0.3)
        cols="getComputedStyle(document.querySelector('#list .grid')).gridTemplateColumns.split(' ').length"
        def rect(sel):return f"(()=>{{const e=document.querySelector('{sel}');if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}})()"
        ov=lambda a,b:a and b and a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
        async def touch(pts):
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':i+1} for i,(x,y) in enumerate(pts)]})
        async def lift():
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await asyncio.sleep(0.2)
        # 一覧の外で、ボタン・入力欄のない所（2本目の指をおく場所）
        outside="(()=>{for(let y=4;y<140;y+=4)for(let x=8;x<380;x+=12){const e=document.elementFromPoint(x,y);if(e&&!$('list').contains(e)&&!e.closest('button,input,a,label,select,#fab'))return [x,y]}return null})()"

        # ---- 5. 下のメニューは4つ、右下の＋（FAB）----
        nav=await E("[...document.querySelectorAll('#tabs button')].map(b=>b.textContent.trim())")
        ck('下のメニューは5つ（40a・＋なし）',nav==['お気に入り','図鑑','Web','コーデ','タグ'],nav)
        r=await E("(()=>{const l=[...document.querySelectorAll('#tabs button')];return [l.every(b=>b.scrollWidth<=b.clientWidth+1),Math.round($('tabs').getBoundingClientRect().height),!document.querySelector('#tabs .navadd')]})()")
        ck('ラベル1行・細い',r[0] and r[1]<=64 and r[2],r)
        fab=await E(rect('#fab'));tabs=await E(rect('#tabs'))
        ck('図鑑に右下の＋（56px・右下・メニューの10px以上うえ・画面の下半分）',fab and round(fab[2]-fab[0])==56 and abs(fab[2]-374)<=1 and fab[3]<=tabs[1]-10 and fab[1]>=422,(fab,tabs))
        ck('下のメニューのボタンは高さ44以上',await E("[...document.querySelectorAll('#tabs button')].every(b=>b.getBoundingClientRect().height>=44)"))
        ck('＋のなまえ',await E("$('fab').getAttribute('aria-label')")=='カード追加')
        await pg.screenshot(path=_os.path.join(TMP,'t91_zukan.png'))
        # いちばん下までスクロールしても、さいごのカードは＋にかくれない
        await E("(()=>{GV.n=GV.list.length;renderMain()})()");await pg.wait_for_timeout(300)
        await E("scrollTo(0,document.documentElement.scrollHeight)");await pg.wait_for_timeout(300)
        last=await E("(()=>{const l=[...document.querySelectorAll('#list .card')];const r=l[l.length-1].getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})()")
        fab=await E(rect('#fab'))
        ck('さいごのカードが＋と重ならない',not ov(last,fab),(last,fab))
        await E("scrollTo(0,0)")
        await pg.click('#fab');await pg.wait_for_timeout(300)
        ck('図鑑の＋でカードをたす（画像から読む・画像のまま・コーデをえらぶ）',await E("!!$('afile')&&!!$('afileimg')&&$('scrim').classList.contains('open')"))
        ck('シートのあいだ＋はかくれる',await E("getComputedStyle($('fab')).display")=='none')
        await E("closeSheet()")
        await pg.click('#tabs [data-t="fav"]');await pg.wait_for_timeout(300)
        ck('お気に入りの＋もカードをたす',await E("[!$('fab').hidden,$('fab').dataset.a]")==[True,'card'])
        await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        await E("U.f.fc=true;refresh()");await pg.wait_for_timeout(300)   # 20a 図鑑を「フレンドカードだけ」でしぼると、＋は フレンドカード追加
        await pg.click('#fab');await pg.wait_for_timeout(300)
        ck('フレンドカードの＋はフレンドカードをたす',await E("document.querySelector('#sheet h3').textContent")=='フレンドカード追加')
        # QR が1つなら フレンドカード になる
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T91-FC'),x:.3,y:.3,w:.3,h:.3}]")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length===1",timeout=20000)
        ck('QRが1つならフレンドカードにえらばれている',await E("document.querySelector('#sheet .qpick .opts[data-i=\"0\"] .opt[aria-pressed=\"true\"]')?.dataset.v")=='カード')
        await E("closeSheet();U.f.fc=false;refresh()")
        await pg.click('#tabs [data-t="fav"]');await pg.click('#tohelp');await pg.wait_for_timeout(300)
        ck('こまったときの記録では＋を出さない',await E("$('fab').hidden"))
        await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        await pg.focus('#q');await pg.wait_for_timeout(100)
        ck('検索に入力中は＋を出さない',await E("getComputedStyle($('fab')).display")=='none')
        await E("document.activeElement.blur()")
        await E("toast('保存できませんでした。電波を確認して、もう一度ためしてください',3000)");await pg.wait_for_timeout(300)
        t=await E(rect('#toast'));fab=await E(rect('#fab'))
        ck('長いお知らせが＋と重ならない・画面からはみ出さない',not ov(t,fab) and t[3]<=fab[1]-8 and t[2]-t[0]<=358 and t[0]>=0,(t,fab))
        await E("toast('よこ3まいが いちばん大きいよ',3000)");await pg.wait_for_timeout(300)
        t=await E(rect('#toast'))
        ck('短いお知らせは1行（画面の半分で折りかえさない）',t[3]-t[1]<=44 and t[2]-t[0]>150,t)

        # ---- 1. マイキャラのピンチ（一覧が短くて、指が一覧の下の空白にあっても）----
        await E("""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)),
          {id:'t91s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-A'),created:1},
          {id:'t91f1',series:'マイキャラ',name:'テストA',coord:'レモンの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-A'),created:2},
          {id:'t91f2',series:'マイキャラ',name:'テストA',coord:'ももの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-B'),created:3}];build();refresh()})()""")
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(400)
        await E("U.mcGrp='mine';ls.set('aipri5-mcgrp','mine');U.mcSel='';ls.set('aipri5-mcsel','');renderMain()");await pg.wait_for_timeout(250)   # 31a ［マイキャラ］のタブ
        await pg.click('.chchip[data-k="c:テストA"]');await pg.wait_for_timeout(400)   # 24a キャラのタイル → テストA
        await E("ls.set('aipri5-cols',4);applyView()")
        gb=await E("Math.round(document.querySelector('#list .grid').getBoundingClientRect().bottom)")
        ck('一覧は短い（下に空白がある）',gb<560,gb)
        await pinch(195,640,220,90)
        ck('空白でせばめる → 5まい',await E(cols)==5)
        await pinch(195,640,90,220)
        ck('空白でひろげる → 4まい',await E(cols)==4)
        await pinch(195,int(gb)-40,80,300)
        ck('大きくひろげても1だんかいだけ（3まい）',await E(cols)==3)
        await pinch(195,int(gb)-40,300,60)
        ck('大きくせばめても1だんかいだけ（4まい）',await E(cols)==4)
        ck('ピンチでならべかえ・なおすに入らない',await E("!U.reorder&&!$('scrim').classList.contains('open')"))
        cc=await E("(()=>{const r=document.querySelector('#mcbox .card').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
        await touch([cc]);await asyncio.sleep(0.8);await lift()
        ck('（くらべる）1本指の長おしは なおすがひらく',await E("$('scrim').classList.contains('open')"))
        await E("closeSheet()");await pg.wait_for_timeout(300)
        await touch([cc]);await asyncio.sleep(0.05);await touch([cc,(195,700)]);await asyncio.sleep(0.8);await lift()
        ck('2本目の指が一覧の外でも、長おし（なおす・ならべかえ）は動かない',await E("!U.reorder&&!$('scrim').classList.contains('open')&&!U._mt"))
        await pinch(195,60,90,220)
        ck('ヘッダーの上のピンチでは変わらない',await E(cols)==4)
        await E("ls.set('aipri5-cols',3);applyView()")
        await pinch(195,640,90,220)
        # 15c：よこの数のお知らせは toast ではなく、指の上のピル（#colpill）
        ck('3まいでひろげると「いちばん大きい」',await E(cols)==3 and 'いちばん' in await E("$('colpill').textContent"),await E("$('colpill').textContent"))
        await E("ls.set('aipri5-cols',4);applyView()")
        ck('マイキャラの＋（FAB）',await E("[!$('fab').hidden,$('fab').dataset.a,!document.querySelector('.mcadds')]")==[True,'chara',True])
        await pg.click('#fab');await pg.wait_for_timeout(300)
        m=await E("[...document.querySelectorAll('#sheet .bact')].map(b=>b.textContent.trim())")
        ck('Web の＋のメニュー（3つ・44px以上）',len(m)==3 and m[0].startswith('Webフレンドコード') and 'まとめて' in m[1] and 'セーブデータ' in m[2] and await E("['fcadd','mcacc'].every(id=>$(id)&&$(id).getBoundingClientRect().height>=44)"),m)
        ck('チップの＋・上の3つのボタンはない',await E("!$('mcplus')&&!document.querySelector('.mcadds')"))
        await pg.screenshot(path=_os.path.join(TMP,'t91_chara_menu.png'))
        await E("closeSheet()");await pg.click('#tabs [data-t="mix"]');await pg.wait_for_timeout(200);await pg.click('#fab');await pg.wait_for_timeout(300)
        m=await E("[...document.querySelectorAll('#sheet .bact')].map(b=>b.textContent.trim())")
        ck('40a コーデの＋のメニュー（2つ・44px以上）',len(m)==2 and 'コーデを作る' in m[0] and '画像から' in m[1] and await E("['mixb','addqr'].every(id=>$(id).getBoundingClientRect().height>=44)"),m)
        await pg.click('#mixb');await pg.wait_for_timeout(300)
        ck('コーデを作るがひらく（26a 全身ボード）',await E("!!document.querySelector('#sheet>.mxb')"))

        # ---- 2. パーツえらび：絵の一覧（QRの絵は出さない）・ピンチで列 ----
        await E("localStorage.removeItem('aipri5-mixcols');ls.set('aipri5-cols',6);applyView()")
        await pg.click('#sheet .mixs[data-p="トップス"]');await pg.wait_for_timeout(800)
        r=await E("(()=>{const l=[...document.querySelectorAll('#sheet .mpi')];const g=getComputedStyle(document.querySelector('#sheet .mplist'));return [l.length,g.gridTemplateColumns.split(' ').length,l.every(b=>b.querySelector('.qrb')),l.some(b=>b.querySelector('img.q,img[src*=\"data:image/gif\"]')),l.filter(b=>b.querySelector('img[src]:not([style*=\"none\"])')).length,l.every(b=>!b.querySelector('small'))]})()")
        ck('パーツは3列・QRは小さな印だけ・はじめは60こ',r[0]==60 and r[1]==3 and r[2] and not r[3],r)
        ck('絵が出ている',r[4]>=r[0]*0.5,r)
        ck('名前だけ（キャラ・シリーズの字はない）',r[5])
        ck('名前は2行まで（28px以下・色ちがいの後ろも読める）',await E("[...document.querySelectorAll('#sheet .mpi b')].every(x=>x.getBoundingClientRect().height<=28)"))
        # 小さい iPhone（375×667）でも ボードの［保存］が見え、パーツ棚の一覧だけが ちぢむ（26a）
        await pg.set_viewport_size({'width':375,'height':667});await pg.wait_for_timeout(400)
        r=await E("(()=>{const k=$('mxok').getBoundingClientRect(),l=document.querySelector('#sheet .mplist').getBoundingClientRect();return [k.top>=0,l.bottom<=innerHeight+1,true,Math.round(l.height),$('sheet').scrollHeight<=$('sheet').clientHeight+1]})()")
        ck('375×667 でも ボードの保存が見え・パーツ棚は 120px 以上',r[0] and r[1] and r[2] and r[3]>=120 and r[4],r)
        await pg.screenshot(path=_os.path.join(TMP,'t91_mix_se.png'))
        await pg.set_viewport_size({'width':390,'height':844});await pg.wait_for_timeout(300)
        await E("ls.set('aipri5-cols',4);applyView()")
        await pg.screenshot(path=_os.path.join(TMP,'t91_mix3.png'))
        mp="getComputedStyle(document.querySelector('#sheet .mplist')).gridTemplateColumns.split(' ').length"
        await pinch(195,560,220,90)
        ck('パーツえらびでピンチ → 4列',await E(mp)==4)
        for k in range(4):await pinch(195,560,220,90)
        ck('せばめつづけると 8列（1回1だんかい）',await E(mp)==8,await E(mp))
        await pinch(195,560,220,90);await pinch(195,560,220,90);await pinch(195,560,220,90)
        ck('10列でとまる',await E(mp)==10)
        await pg.screenshot(path=_os.path.join(TMP,'t91_mix10.png'))
        ck('一覧の列は変わらない',await E("curCols()")==4)
        ck('10列は絵だけ（名前・印なし）',await E("getComputedStyle(document.querySelector('#sheet .mpi b')).display==='none'&&getComputedStyle(document.querySelector('#sheet .mpi .qrb')).display==='none'"))
        n0=await E("document.querySelectorAll('#sheet .mpi').length")
        await E("(()=>{const l=document.querySelector('#sheet .mplist');l.scrollTop=l.scrollHeight})()");await pg.wait_for_timeout(600)
        for k in range(8):
            await E("(()=>{const l=document.querySelector('#sheet .mplist');l.scrollTop=l.scrollHeight})()");await pg.wait_for_timeout(250)
        n1=await E("document.querySelectorAll('#sheet .mpi').length");raw,nall=await E("(()=>{const p='トップス',l=COORDS.filter(c=>c.series!=='マイコーデ').flatMap(c=>c.parts.filter(x=>hasQr(x)&&pRoot(partBase(x.part||''))===p));return [l.length,new Set(l.map(x=>x.id||x.q||x.qa||x.qp)).size]})()")
        ck('下までスクロールすると ぜんぶ出る（120で切らない）',n1==nall and nall>120,(n0,n1,nall))
        ck('同じアイテムは1つにまとめる',nall<raw and await E("(()=>{const l=[...document.querySelectorAll('#sheet .mpi')].map(b=>b.getAttribute('aria-label'));return l.length===document.querySelectorAll('#sheet .mpi').length})()"),(raw,nall))
        await pinch(195,560,90,220)
        ck('ひろげると 9列',await E(mp)==9)
        await E("ls.set('aipri5-mixcols',3)")
        await pg.click('#sheet .mpi >> nth=0');await pg.wait_for_timeout(300)
        ck('えらぶとコーデを作るにもどる',await E("!!document.querySelector('#sheet .mixs .mixa img')"))
        await E("closeSheet()")

        # ---- 3. チャンスのワンタップ ----
        await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        # （差し戻し）2本目の指が一覧の外：えらぶ（長おし）・シリーズのスワイプが動かない
        await E("U.ser='ひみつのアイプリ';U.f.chance=false;refresh();scrollTo(0,0)");await pg.wait_for_timeout(300)
        o=await E(outside);cc=await E("(()=>{const r=document.querySelector('#list .card').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
        await touch([cc]);await asyncio.sleep(0.05);await touch([cc,o]);await asyncio.sleep(0.8);await lift()
        ck('2本目の指が一覧の外でも「えらぶ」に入らない',o and await E("!U.picking"),(o,cc))
        await touch([cc]);await asyncio.sleep(0.8);await lift()
        ck('（くらべる）1本指の長おしは えらぶ',await E("U.picking"))
        await E("endPick()");await pg.wait_for_timeout(300)
        async def swipe(two):
            y=560;pts=lambda dx:[{'x':300+dx,'y':y,'id':1}]+([{'x':o[0],'y':o[1],'id':2}] if two else [])
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(0)[:1]})
            if two:
                await asyncio.sleep(0.03);await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(0)})
            for k in range(1,9):
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(-25*k)});await asyncio.sleep(0.016)
            await lift();await asyncio.sleep(0.5)
        # スワイプは となりのグループ（だん）・シリーズへ うつる
        g0=await E("[U.ser,U.grp]")
        await swipe(True)
        ck('2本目の指が一覧の外なら、よこに動かしても うつらない（ずれも残らない）',await E("[U.ser,U.grp]")==g0 and await E("!$('list').style.transform&&!$('list').classList.contains('swiping')"),(g0,await E("[U.ser,U.grp,$('list').style.transform]")))
        await swipe(False)
        ck('（くらべる）1本指のスワイプは うつる',await E("[U.ser,U.grp]")!=g0,(g0,await E("[U.ser,U.grp]")))
        await E("U.ser='ワッチャプリマジ';U.f.chance=false;refresh()");await pg.wait_for_timeout(300)
        for k in ['すべて','ひみつのアイプリ','おねがいアイプリ','ワッチャプリマジ','アイプリバース','ついか']:
            await E(f"U.ser='{k}';refresh()");await pg.wait_for_timeout(150)
            r=await E("(()=>{const q=document.querySelector('.qrow').getBoundingClientRect(),c=$('chbtn').getBoundingClientRect();return [Math.abs(q.right-c.right),Math.round(c.width),Math.round(c.height),$('chbtn').innerText.trim()]})()")
            ck('チャンスは検索の行の右はしの丸（'+k+'）',r[0]<=1 and r[1]==40 and r[2]==40 and r[3]=='',r)
        await E("U.ser='ワッチャプリマジ';refresh()");await pg.wait_for_timeout(200)
        await pg.click('#chbtn');await pg.wait_for_timeout(300)
        r=await E("[U.ser,U.f.chance,shown.length,shown.every(isCh),$('chbtn').getAttribute('aria-pressed'),getComputedStyle($('chbtn')).backgroundColor,!!document.querySelector('.af[data-k=chance]')]")
        ck('1タップでチャンスのカードだけ（プリマジ → すべて・黄色・チップ）',r[0]=='すべて' and r[1] and r[2]>0 and r[3] and r[4]=='true' and r[5]=='rgb(255, 225, 77)' and r[6],r)
        await pg.screenshot(path=_os.path.join(TMP,'t91_chance.png'))
        await pg.click('#chbtn');await pg.wait_for_timeout(300)
        ck('もう一度おすと プリマジにもどる',await E("U.ser==='ワッチャプリマジ'&&!U.f.chance&&shown.length>0"))
        await pg.click('#chbtn');await pg.wait_for_timeout(200);await pg.click('.af[data-k="chance"]');await pg.wait_for_timeout(300)
        ck('チップの×でも プリマジにもどる',await E("U.ser==='ワッチャプリマジ'&&!U.f.chance"))
        await E("U.ser='ひみつのアイプリ';refresh()");await pg.click('#chbtn');await pg.wait_for_timeout(300)
        ck('ひみつでは ひみつのまま',await E("U.ser==='ひみつのアイプリ'&&U.f.chance&&shown.every(c=>isCh(c)&&c.series==='ひみつのアイプリ')"))
        await pg.click('#seg [data-k="アイプリバース"]');await pg.wait_for_timeout(300)
        ck('チャンスのないシリーズへ移ると外れる',await E("U.ser==='アイプリバース'&&!U.f.chance"))
        await E("U.ser='おねがいアイプリ';refresh()");await pg.wait_for_timeout(200)
        await pg.click('#chbtn');await pg.wait_for_timeout(300)
        ck('おねがいでは おねがいのチャンス（0こなら そう出る）',await E("U.ser==='おねがいアイプリ'&&U.f.chance&&filtered().every(c=>isCh(c)&&c.series==='おねがいアイプリ')&&(filtered().length>0||document.querySelector('#list .empty').textContent.includes('チャンスのカードはありません'))"))
        w=await E("Math.round($('q').getBoundingClientRect().width)")
        ck('おねがいでも検索欄がせまくなりすぎない（120px以上）',w>=120,w)
        await pg.click('#chbtn');await pg.wait_for_timeout(200)

        # ---- 4. コーデ画面：QR・絵をタップして そのまま ごみ箱へ ----
        await E("""(()=>{const im=qrDataUrl('T91PIC');
          S.added=[...S.added,{id:'t91a',series:'おねがいアイプリ',name:'テストQR',coord:'テストコーデ91',part:'トップス',chara:'',link:'',qr:btoa('T91-A'),created:Date.now()},
            {id:'t91b',series:'おねがいアイプリ',name:'テストQR2',coord:'テストコーデ91',part:'シューズ',chara:'',link:'',qr:btoa('T91-B'),created:Date.now()}];
          cacheAdded();build();refresh()})()""");await pg.wait_for_timeout(300)
        await pg.click('#seg [data-k="ついか"]');await pg.wait_for_timeout(300)
        i=await E("shown.findIndex(c=>nameOf(c).includes('テストコーデ91'))")
        await E(f"openView({i})");await pg.wait_for_timeout(400)
        ck('「えらんで消す」はない',await E("!$('vsel')&&!document.querySelector('#view .selable')"))
        nq=await E("document.querySelectorAll('#view .qbox[data-z]').length")
        await pg.click('#view .qbox[data-z] >> nth=0');await pg.wait_for_timeout(300)
        r=await E("(()=>{const z=$('zdel');if(!z)return null;const a=z.getBoundingClientRect(),b=document.querySelector('#zoom .zs').getBoundingClientRect(),n=document.querySelector('#zoom .zng').getBoundingClientRect();return [z.textContent.trim(),a.height>=44,a.bottom<=b.top||a.top>=b.bottom,a.top>=n.bottom,a.bottom<=innerHeight]})()")
        ck('QRをタップ → 大きい画面に「ごみ箱へ」（44px・べつの行・画面に入る）',(r and 'ごみ箱' in r[0] and all(r[1:])),r)
        await pg.screenshot(path=_os.path.join(TMP,'t91_zoom.png'))
        zid=await E("qrs(zc)[zi].addId")
        await pg.click('#zdel');await pg.wait_for_timeout(300)
        ck('確認が出る',await E("$('scrim').classList.contains('open')&&document.querySelector('#sheet h3').textContent.includes('このQRを')"))
        await pg.click('#dn');await pg.wait_for_timeout(300)
        ck('やめる → 大きい画面のまま',await E("$('zoom').classList.contains('open')&&!$('scrim').classList.contains('open')")and await E(f"S.added.some(a=>a.id==='{zid}')"))
        await pg.click('#zdel');await pg.wait_for_timeout(300);await pg.click('#dy');await pg.wait_for_timeout(500)
        r=await E(f"[!S.added.some(a=>a.id==='{zid}'),(S.trashRows||[]).some(a=>a.id==='{zid}'),!$('zoom').classList.contains('open'),$('view').classList.contains('open'),document.querySelectorAll('#view .qbox[data-z]').length]")
        ck('その場でごみ箱へ・コーデ画面にもどる',r[:4]==[True,True,True,True] and r[4]==nq-1,(r,nq))
        # 画像変更 → 絵をタップ → この画像を消す
        await E("""(async()=>{const c=shown[cur];const r={id:'t91p',series:'',name:nameOf(c),coord:c.name,part:'絵',chara:'',link:c.key,qr:'',photo:'',thumb:qrDataUrl('T91PIC'),group:'',ch:false,created:Date.now()};
          S.added=[...S.added,r];cacheAdded();build();refresh()})()""");await pg.wait_for_timeout(400)
        await pg.click('#view .cimg');await pg.wait_for_timeout(300)
        ck('絵をタップ → 「画像だけ消す」',await E("!!$('bpfx')&&$('bpfx').textContent.includes('画像だけ消す')"))
        await pg.screenshot(path=_os.path.join(TMP,'t91_pic.png'))
        await pg.click('#bpfx');await pg.wait_for_timeout(300)
        ck('確認「この画像を」（公式の絵がないコーデなので「公式の画像にもどります」は出ない）',await E("document.querySelector('#sheet h3').textContent.includes('この画像を')&&!document.querySelector('#sheet h3').textContent.includes('公式')"))
        await pg.click('#dn');await pg.wait_for_timeout(300)
        ck('やめる → 大きい絵にもどる',await E("!!$('bpfx')"))
        await pg.click('#bpfx');await pg.wait_for_timeout(300);await pg.click('#dy');await pg.wait_for_timeout(500)
        r=await E("[!S.added.some(a=>a.id==='t91p'),(S.trashRows||[]).some(a=>a.id==='t91p'),!picIdOf(shown[cur]||{}),U.vkey,$('view').classList.contains('open'),$('scrim').classList.contains('open'),document.querySelector('#sheet h3')?.textContent]")
        ck('絵がごみ箱へ（もとの絵にもどる）',r[:3]==[True,True,True],r)
        ck('着画（.bimg）から開いたときは「ごみ箱へ」を出さない',await E("(()=>{const c=shown[cur];S.added=[...S.added,{id:'t91p2',series:'',name:nameOf(c),coord:c.name,part:'絵',chara:'',link:c.key,qr:'',photo:'',thumb:qrDataUrl('T91PIC2'),group:'',ch:false,created:Date.now()}];cacheAdded();build();const ok=!!picIdOf(COORD_BY[c.key]);openBigPic(COORD_BY[c.key],qrDataUrl('X'),false);const r=ok&&!$('bpfx');closeSheet();S.added=S.added.filter(a=>a.id!=='t91p2');cacheAdded();build();refresh();return r})()"))
        # さいごの QR：一覧が空になっても（検索で1つだけ）、消えたコーデは開いたままにならない
        await E("U.q='テストコーデ91';refresh()");await pg.wait_for_timeout(300)
        k91=await E("shown[cur]&&shown[cur].key")
        await pg.click('#view .qbox[data-z] >> nth=0');await pg.wait_for_timeout(300)
        await pg.click('#zdel');await pg.wait_for_timeout(300)
        ck('さいごのQRは「コーデごと」と言う',await E("document.querySelector('#sheet h3').textContent.includes('さいごのQR')"),await E("document.querySelector('#sheet h3').textContent"))
        await pg.click('#dy');await pg.wait_for_timeout(600)
        r=await E(f"[!COORD_BY['{k91}'],!$('view').classList.contains('open'),shown.length,!!document.querySelector('#list .empty')]")
        ck('さいごのQRを消すと コーデ画面も閉じる（一覧が空でも古いコーデを出さない）',r==[True,True,0,True],r)
        await E("U.q='';refresh()")
        await E("closeView()")
        # 公式の絵には「消す」を出さない
        # （テストでは外の絵を止めているので、公式のコーデで大きい絵のシートを直接ひらく）
        ck('公式の絵には消すがない',await E("(()=>{const c=COORDS.find(c=>c.series==='おねがいアイプリ'&&c.img&&!picIdOf(c));openBigPic(c,qrDataUrl('X'));return $('scrim').classList.contains('open')&&!$('bpfx')})()"))
        await E("closeSheet();closeView()")
        # ならべかえ中は＋を出さない
        await E("U.tab='fav';COORDS.filter(c=>c.series==='おねがいアイプリ').slice(0,3).forEach(c=>setC(c,{fav:true}));U.reorder='fav';refresh()");await pg.wait_for_timeout(300)
        ck('ならべかえ中は＋を出さない',await E("$('fab').hidden"))
        await E("U.reorder='';refresh()")
        # マイキャラが0人：見出しは1行、案内は べつの行、「0コーデ」は出さない（24a キャラのタイルの画面で）
        await E("S.added=S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ');build();U.tab='coords';U.ser='マイキャラ';refresh()");await pg.wait_for_timeout(400)
        await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(200)
        r=await E("(()=>{const n=document.querySelector('#list p.mcnone');return [!!$('mcseg'),!document.querySelector('.mchead small'),n&&n.textContent]})()")
        ck('31a マイキャラ0人：［マイキャラ］のタブに 案内だけ（0コーデ なし）',r==[True,True,'マイキャラはまだいません。右下の＋から入れられます'],r)
        await pg.screenshot(path=_os.path.join(TMP,'t91_chara0.png'))
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
