import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 21a（2026-12-12e）：マイキャラの「公式キャラ」チップは 図鑑へ行かず、マイキャラの画面のまま その公式キャラに着せた
#  Webフレンドコード・マイコーデで しぼる。見出しの［図鑑で見る ›］だけ 図鑑へ。＋は えらんだ公式キャラに自動でつける
#  390×844・タッチあり
# 24a（2026-12-12h）：マイキャラの画面が2だんに（キャラのタイル → そのキャラ）。チップの所は タイル・上の行（.mcnav）に合わせた（タイルそのものは t103）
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
def apart(a,b):return a[2]<=b[0]+0.5 or b[2]<=a[0]+0.5 or a[3]<=b[1]+0.5 or b[3]<=a[1]+0.5
BOX="(e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"
NMS="[...document.querySelectorAll('#mcbox .card')].map(c=>shown[+c.dataset.i].name)"
CHIPS="[...document.querySelectorAll('#mcchips .chchip')].map(b=>[b.dataset.k,(b.querySelector('small')||{}).textContent||''])"
SETUP="""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
  {id:'t100s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-100'),created:1},
  {id:'t100f0',series:'マイキャラ',name:'テストA',coord:'',part:'フレコ',chara:'',link:'',qr:btoa('FC-OWN'),created:3},
  {id:'t100f1',series:'マイキャラ',name:'テストA',coord:'グミの服',part:'フレコ',chara:'いのり',link:'',qr:btoa('FC-I1'),thumb:qrDataUrl('P100'),created:2},
  {id:'t100f2',series:'マイキャラ',name:'テストA',coord:'レモンの服',part:'フレコ',chara:'いのり',link:'',qr:btoa('FC-I2'),created:4},
  {id:'t100f3',series:'マイキャラ',name:'テストA',coord:'じぶんの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-A1'),created:5},
  {id:'t100m1',series:'マイキャラ',name:'テストA',coord:'いのりのコーデ',part:'フレコ',chara:'いのり',link:'',qr:btoa('MY-I'),created:6},
  {id:'t100m2',series:'マイキャラ',name:'テストA',coord:'みつきのコーデ',part:'フレコ',chara:'みつき',link:'',qr:btoa('MY-M'),created:7},
  {id:'t100m3',series:'マイキャラ',name:'テストA',coord:'Aのコーデ',part:'フレコ',chara:'テストA',link:'',qr:btoa('MY-A'),created:8},
  {id:'t100x1',series:'マイコーデ',name:'いのりのマイ トップス',coord:'いのりのマイ',part:'トップス',chara:'いのり',link:'',qr:btoa('MY-X'),created:9,group:'マイコーデ'}];
  cacheAdded();build();U.tab='coords';U.ser='マイキャラ';U.mcGrp='mine';U.mcSel='';refresh()})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")   # 行をモックに通さず入れるので、45秒ごとの読みなおしで消えないように
        cdp=await ctx.new_cdp_session(pg)
        await E(SETUP);await pg.wait_for_timeout(300)
        # ---- 1. チップ：マイキャラは テストA だけ（いのり・みつき は 公式キャラのほう）
        tl={}
        for t in ('mine','onegai','himitsu'):
            await E("U.mcGrp='"+t+"';U.mcSel='';renderMain()");await pg.wait_for_timeout(200);tl[t]=await E(CHIPS)
        ck('マイキャラは テストA(3) だけ・いのり(3) は おねがい・みつき(1) は ひみつ',tl['mine']==[['c:テストA','3']] and tl['onegai'][0]==['o:いのり','3'] and ['o:みつき','1'] in tl['himitsu'] and all(x[1]=='' for x in tl['onegai'][1:]+tl['himitsu'] if x[0]!='o:みつき'),tl)
        await E("U.mcGrp='onegai';renderMain()");await pg.wait_for_timeout(200)
        # ---- 3. いのり をおす → マイキャラの画面のまま しぼる
        await pg.tap('.chchip[data-k="o:いのり"]');await pg.wait_for_timeout(300)
        r=await E("[U.tab,U.ser,U.mcSel,JSON.parse(localStorage.getItem('aipri5-mcsel')),document.querySelector('#tabs [aria-current]').dataset.t]")
        ck('いのり → 図鑑へ行かず マイキャラのまま（えらんだキャラをおぼえる）',r==['coords','マイキャラ','o:いのり','o:いのり','chara'],r)
        n=await E(NMS)
        ck('いのりに着せた Webフレンドコード3（40a マイコーデは 出ない）',sorted(n)==sorted(['グミの服','レモンの服','いのりのコーデ']),n)
        ck('チップは のこって いのりが えらばれている',await E("document.querySelector('#mcchips [aria-pressed=\"true\"]').dataset.k")=='o:いのり')
        ck('図鑑と同じ一覧（.grid）',await E("!!document.querySelector('#mcbox .grid')"))
        # 見出し：📷・えんぴつ なし、上の行の右はしに［図鑑で見る ›］・44px・はみ出さない・重ならない
        h=await E("(()=>{const h=document.querySelector('.mchead');const k=[...h.children].map(e=>{const r=e.getBoundingClientRect();return [e.tagName+(e.id?'#'+e.id:'')+(e.className&&typeof e.className==='string'?'.'+e.className.split(' ')[0]:''),r.left,r.top,r.right,r.bottom]});return {b:h.querySelector('b').textContent,s:(h.querySelector('small')||{}).textContent,cam:!!$('mcicb'),pen:!!$('mced'),dex:$('mcdex')&&$('mcdex').textContent,k,trunc:h.querySelector('b').scrollWidth>h.querySelector('b').clientWidth+1}})()")
        ck('見出し：いのり・3コーデ',h['b']=='いのり' and h['s']=='3コーデ',[h['b'],h['s']])
        ck('見出しに アイコン変更📷・えんぴつ は出さない',not h['cam'] and not h['pen'],h)
        ck('見出しの右に［図鑑］（よみあげは 図鑑で見る）',h['dex']=='図鑑' and await E("$('mcdex').getAttribute('aria-label')")=='図鑑で見る')
        dx=['dex']+await E(BOX+"($('mcdex'))")
        ck('［図鑑で見る］は 44px・画面に入る',dx[4]-dx[2]>=44 and dx[3]<=390 and dx[1]>=0,dx)
        ck('見出しの中が重ならない・名前が切れない',all(apart(a[1:],c[1:]) for i,a in enumerate(h['k']) for c in h['k'][i+1:]) and not h['trunc'],h['k'])
        r=[await E(BOX+"(document.querySelector('.mchead'))"),await E(BOX+"(document.querySelector('#mcbox .card'))"),await E(BOX+"($('mcchips'))")]
        ck('見出しと1まいめ・チップが重ならない',apart(r[0],r[1]) and apart(r[0],r[2]),r)
        await pg.screenshot(path=_os.path.join(TMP,'t100_inori.png'))
        # ---- 4. 検索（#q2）はえらんだ公式キャラの中で
        await pg.fill('#q2','グミ');await pg.wait_for_timeout(300)
        n=await E(NMS);ck('検索：いのりの中で グミ',n==['グミの服'] and await E("U.mcSel")=='o:いのり',n)
        await pg.fill('#q2','みつき');await pg.wait_for_timeout(300)
        ck('検索：ほかのキャラのものは出ない（見つかりませんでした）',await E("!document.querySelector('#mcbox')&&document.querySelector('#list .empty b').textContent")=='見つかりませんでした')
        await pg.fill('#q2','');await pg.wait_for_timeout(300)
        # ---- 5. ならべかえ（mcOrdered）：ボタン → ドラッグ → 順がのこる
        await pg.click('.mchead .rbtn');await pg.wait_for_timeout(200)
        ck('ならべかえに入る',await E("U.reorder==='mc'&&!!document.querySelector('#mcbox.reorder')"))
        before=await E(NMS)
        A=await pg.locator('#mcbox .card >> nth=0').bounding_box();B=await pg.locator('#mcbox .card >> nth=2').bounding_box()
        x0,y0=A['x']+A['width']/2,A['y']+A['height']/2;x1,y1=B['x']+B['width']/2,B['y']+B['height']/2
        ck('ならべかえ中は［図鑑で見る］を出さない',await E("!$('mcdex')"))
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y0,'id':1}]})
        for i in range(1,13): await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+(x1-x0)*i/12,'y':y0+(y1-y0)*i/12,'id':1}]});await asyncio.sleep(0.02)
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_timeout(400)
        after=await E(NMS)
        ck('ドラッグで ならびが かわる',after!=before and sorted(after)==sorted(before) and after[-1]==before[0],[before,after])
        await pg.click('.mchead .rbtn');await pg.wait_for_timeout(200)
        ck('おわると［図鑑で見る］が もどる',await E("!!$('mcdex')&&!U.reorder"))
        await E("renderMain()");n=await E(NMS)
        ck('ならびが のこる（いのりを えらんだまま）',n==after and await E("U.mcSel")=='o:いのり',n)
        await E("U.mcSel='';renderMain()");allN=await E(NMS)
        ck('おねがいの ぜんぶ でも 同じ順（ほかの行は そのまま）',[x for x in allN if x in after]==after,allN)
        await E("U.mcSel='o:いのり';renderMain()")
        # ---- 6. 2本指ピンチで よこの数（公式キャラを えらんだまま）
        await E("ls.set('aipri5-cols',4);applyView()");await pg.wait_for_timeout(100)
        cols="getComputedStyle(document.querySelector('#mcbox .grid')).gridTemplateColumns.split(' ').length"
        c0=await E(cols)
        pts=lambda d:[{'x':195-d/2,'y':640,'id':1},{'x':195+d/2,'y':640,'id':2}]
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(220)})
        for i in range(1,9): await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(220-140*i/8)});await asyncio.sleep(0.016)
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await asyncio.sleep(0.4)
        c1=await E(cols)
        ck('ピンチ（せばめる）で よこが ふえる・いのりのまま',c0==4 and c1==5 and await E("U.mcSel")=='o:いのり',[c0,c1])
        await E("ls.set('aipri5-cols',0);applyView()")
        # ---- 7. 長おし：Webフレンドコードは なおす
        bx=await E("(()=>{const c=[...document.querySelectorAll('#mcbox .card')].find(c=>shown[+c.dataset.i].name==='グミの服');c.scrollIntoView({block:'center'});const r=c.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
        await pg.wait_for_timeout(200)
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':bx[0],'y':bx[1],'id':1}]});await asyncio.sleep(0.8)
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_timeout(400)
        r=await E("[$('scrim').classList.contains('open')&&document.querySelector('#sheet h3').textContent,$('fcn')&&$('fcn').value]")
        ck('長おしで Webフレンドコードを なおす',r==['Webフレンドコードをなおす','グミの服'],r)
        await E("closeSheet()");await pg.wait_for_timeout(700)   # 長おしのあとの クリックよけ（U._noClick）が切れるまで
        # ---- 8. きょう使う：Webフレンドコードの QR 拡大の［きょう使う］・マイコーデの コーデ画面の［きょう使う］
        await E("localStorage.removeItem('aipri5-today')")
        await E("(()=>{const c=[...document.querySelectorAll('#mcbox .card')].find(c=>shown[+c.dataset.i].name==='グミの服');c.click()})()");await pg.wait_for_timeout(300)
        ck('Webフレンドコードは QR を大きく',await E("$('zoom').classList.contains('scan')&&!!$('zmore')"));await pg.click('#zmore');await pg.wait_for_timeout(200)
        await pg.click('#zpin');await pg.wait_for_timeout(200)
        ck('きょう使うに入る（Webフレンドコード）',await E("isToday('FC:t100f1')"))
        await E("closeSheet();closeZoom()");await pg.wait_for_timeout(200)
        await E("U.tab='mix';refresh()");await pg.wait_for_timeout(200)
        await E("(()=>{const c=[...document.querySelectorAll('#mcbox .card')].find(c=>shown[+c.dataset.i].name==='いのりのマイ');c.click()})()");await pg.wait_for_timeout(400)
        await pg.click('#zmore');await pg.click('#zview');await pg.wait_for_timeout(400)   # 36a ⋮ → くわしい画面
        ck('マイコーデは コーデ画面・［きょう使う］がある',await E("$('view').classList.contains('open')&&!!$('vtoday')&&shown.every(x=>!x._fc)"))
        await E("$('vtoday').scrollIntoView({block:'center'})");await pg.click('#vtoday');await pg.wait_for_timeout(200)
        ck('きょう使うに入る（マイコーデ）',await E("JSON.parse(localStorage.getItem('aipri5-today')).length")==2)
        await E("closeView();U.tab='coords';refresh()");await pg.wait_for_timeout(300)
        ck('コーデ画面を とじても いのりのまま',await E("U.mcSel")=='o:いのり' and sorted(await E(NMS))==sorted(['グミの服','レモンの服','いのりのコーデ']))
        # ---- 9. 右下の＋：えらんだ公式キャラに自動でつける
        ck('＋の よみあげ名は「いのりに追加」',await E("$('fab').getAttribute('aria-label')")=='いのりに追加')
        await pg.click('#fab');await pg.wait_for_timeout(250)
        r=await E("(()=>{const s=$('sheet'),bs=[...s.querySelectorAll('.bact')];return [s.querySelector('h3').textContent,bs.map(b=>b.id),bs[bs.length-1].classList.contains('dim'),s.querySelector('.bacth').textContent,Math.round(bs[bs.length-1].getBoundingClientRect().height)]})()")
        ck('メニュー：いのりに追加・マイキャラ・セーブデータは さいごで うすく',r[0]=='いのりに追加' and r[1]==['fcadd','','mcacc'] and r[2] and r[3]=='じぶんのマイキャラ' and r[4]>=44,r)
        await pg.click('#fcadd');await pg.wait_for_timeout(250)
        r=await E("[document.querySelector('#sheet .fclock')&&document.querySelector('#sheet .fclock').textContent,!!$('fcw')]")
        ck('Webフレンドコード：キャラは いのり（自動で紐づく）',r[0] and 'いのり' in r[0] and '自動で紐づきます' in r[0] and not r[1],r)
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T100-FC'),x:.5,y:.5,w:.3,h:.3},{qr:btoa('T100-X'),x:.5,y:.9,w:.1,h:.1}]")
        await pg.set_input_files('#fcp3',FIX+'/mycoord.jpg');await pg.wait_for_function("!!$('fcqrst')&&$('fcqrst').textContent.includes('2こ')",timeout=20000)   # 30a 画像1まい → 切りぬき（QR は うらで読む）
        await pg.click('#fccok');await pg.wait_for_selector('#sheet .fcqp');await pg.click('#sheet .fcqp');   # 30b QR が 2つ → フレンドコードの QR を えらぶ
        await pg.wait_for_function("!!document.querySelector('#sheet .fcqr img')",timeout=20000)
        await pg.fill('#fcn','ミントの服');await pg.click('#fcok')
        await pg.wait_for_function("S.added.some(a=>a.qr===btoa('T100-FC'))&&!$('scrim').classList.contains('open')",timeout=20000);await pg.wait_for_timeout(300)
        r=await E("S.added.filter(a=>a.qr===btoa('T100-FC')).map(a=>[a.part,a.coord,a.chara])")
        ck('保存：Webフレンドコード・ミントの服・いのり',r==[['フレコ','ミントの服','いのり']],r)
        ck('いのりの一覧に入る・数が 4',('ミントの服' in await E(NMS)) and await E("document.querySelector('.mchead small').textContent")=='4コーデ' and await E("U.mcSel")=='o:いのり')
        await E("U.tab='mix';U.mixSel='o:いのり';refresh()");await pg.wait_for_timeout(200)
        await pg.click('#fab');await pg.click('#mixb');await pg.wait_for_timeout(250)
        r=await E("[!!document.querySelector('#sheet>.mxb'),($('mxch')&&$('mxch').querySelector('b').textContent)||'']")
        ck('コーデを作る（26a 全身ボード）：キャラは いのり',r==[True,'いのり'],r)
        await pg.click('#mxc');await pg.wait_for_timeout(250)
        await pg.click('#fab');await pg.click('#addqr');await pg.wait_for_timeout(250)
        r=await E("(document.querySelector('#sheet .fclock')||{}).textContent||''")
        ck('画像から追加：キャラは いのり',('いのり' in r) and '自動で紐づきます' in r,r)
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T100-IMG'),x:.5,y:.5,w:.3,h:.3}]")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length===1",timeout=20000)
        await pg.click('#aok');await pg.wait_for_function("S.added.some(a=>a.qr===btoa('T100-IMG'))",timeout=20000);await pg.wait_for_timeout(500)
        r=await E("S.added.filter(a=>a.qr===btoa('T100-IMG')).map(a=>[a.series,a.chara])")
        ck('保存：マイコーデ・いのり',r==[['マイコーデ','いのり']],r)
        await E("closeView()");await pg.wait_for_timeout(400)
        ck('コーデの いのりの数が 2',await E("document.querySelector('.mchead small').textContent")=='2コーデ')
        await E("U.tab='coords';refresh()");await pg.wait_for_timeout(200);ck('Web の いのりは 4 のまま',await E("document.querySelector('.mchead small').textContent")=='4コーデ' and await E("U.mcSel")=='o:いのり')
        # ---- 10. 0件の公式キャラ：1行の案内だけ・チップが見える所に
        last=await E("offCharas().map(o=>o.name).pop()")
        await pg.click('#mcseg [data-g="himitsu"]');await pg.wait_for_timeout(300)
        await pg.tap(f'.chchip[data-k="o:{last}"]');await pg.wait_for_timeout(400)
        r=await E("(()=>{const p=[...document.querySelectorAll('#list .mcnone')].map(x=>x.textContent);return [U.mcSel,p,!!$('mcbox'),!!document.querySelector('.mchead small'),!!$('mcdex'),!!$('mcicb'),!!$('mced')]})()")
        ck('0件：案内1行だけ（一覧・数なし）・［図鑑で見る］あり',r[0]=='o:'+last and r[1]==['まだ登録がありません。右下の＋から追加できます'] and not r[2] and not r[3] and r[4] and not r[5] and not r[6],r)
        r=await E("[scrollY,Math.round($('mcchips').getBoundingClientRect().top)]")
        ck('いちばん上から（チップが見える）',r[0]==0 and 0<r[1]<300,r)
        ck('＋の よみあげ名も そのキャラ',await E("$('fab').getAttribute('aria-label')")==last+'に追加')
        await pg.screenshot(path=_os.path.join(TMP,'t100_empty.png'))
        lg=await E("offCharas().map(o=>o.name).sort((a,b)=>[...b].length-[...a].length)[0]")
        await E("(n=>{S.added=[...S.added,{id:'t100L1',series:'マイキャラ',name:'テストA',coord:'ながい1',part:'フレコ',chara:n,link:'',qr:btoa('MY-L1'),created:20},{id:'t100L2',series:'マイキャラ',name:'テストA',coord:'ながい2',part:'フレコ',chara:n,link:'',qr:btoa('MY-L2'),created:21}];build();U.mcSel='o:'+n;renderMain()})('"+lg+"')");await pg.wait_for_timeout(300)
        h=await E("(()=>{const h=document.querySelector('.mchead'),b=h.querySelector('b');const k=[...h.children].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]});return [b.textContent,b.scrollWidth<=b.clientWidth+1,k.every(x=>x[2]<=390),!!h.querySelector('.rbtn'),!!$('mcdex'),k.every((a,i)=>k.slice(i+1).every(c=>a[2]<=c[0]+0.5))]})()")
        ck('いちばん長い名前（'+lg+'）でも 名前・数・図鑑・ならべかえ が1行に（切れない・重ならない）',h[0]==lg and h[1] and h[2] and h[3] and h[4] and h[5],h)
        await pg.screenshot(path=_os.path.join(TMP,'t100_long.png'))
        # ---- 11. ［図鑑で見る ›］→ 図鑑の そのシリーズを そのキャラで しぼる（前の goOffChara）
        await E("U.mcSel='o:いのり';renderMain()");await pg.wait_for_timeout(300)
        await pg.click('#mcdex');await pg.wait_for_timeout(500)
        r=await E("[U.tab,U.ser,U.f.chara,shown.length,shown.every(c=>charaKey(c.chara)==='いのり')]")
        ck('図鑑で見る → おねがい を いのり で しぼる',r[0]=='coords' and r[1]=='おねがいアイプリ' and r[2]==['いのり'] and r[3]>0 and r[4],r)
        await E("clearF(U.f)")
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(300)
        ck('34a 下のメニューで もどると さいごの タブの ぜんぶ',await E("[U.mcSel,U.mcGrp,!!$('mcseg')]")==['','onegai',True],await E("[U.mcSel,U.mcGrp]"))
        # ---- 12. 前に 上のチップ（c:いのり）を えらんでいた端末は 公式キャラのチップへ
        await E("U.mcSel='c:いのり';ls.set('aipri5-mcsel','c:いのり');renderMain()")
        ck('前の c:いのり → o:いのり',await E("[U.mcSel,JSON.parse(localStorage.getItem('aipri5-mcsel'))]")==['o:いのり','o:いのり'])
        # ---- 13. マイキャラ（テストA）は 今までどおり
        await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(200);await pg.tap('.chchip[data-k="c:テストA"]');await pg.wait_for_timeout(300)
        n=await E(NMS)
        ck('テストA：自分の Webフレンドコード・じぶんの服・Aのコーデ（いのりのものは入らない）',sorted(n)==sorted(['なまえなし','じぶんの服','Aのコーデ']),n)
        ck('テストA：えんぴつ・セーブデータのQR あり・図鑑で見る なし',await E("!!$('mced')&&!$('mcdex')&&!!$('mcsv')"))
        await pg.click('#fab');await pg.wait_for_timeout(200)
        r=await E("[document.querySelector('#sheet h3').textContent,document.querySelector('#sheet .bacth').textContent,$('mcacc').classList.contains('dim')]")
        ck('テストAの＋：マイキャラ・セーブデータは ふつう',r==['テストAに追加','マイキャラ',False],r)
        await E("closeSheet()");await pg.wait_for_timeout(250)
        # ---- 14. マイキャラを なおしても（アイコン・名前）、着せ替えの Webフレンドコードの コーデ名・キャラ・写真は のこる
        th=await E("S.added.find(a=>a.id==='t100f1').thumb")
        await E("openCharaEdit(myCharas().find(x=>x.name==='テストA'))");await pg.wait_for_timeout(250)
        r=await E("[...document.querySelectorAll('#sheet .slot')].map(s=>s.textContent.includes('入っています'))")
        ck('マイキャラの編集：セーブカード・Webフレンドコードの わく',r==[True,True],r)
        await pg.click('#sheet [data-rm="fc"]');await pg.wait_for_timeout(150)
        await pg.fill('#svname','テストB');await pg.click('#svsave')
        await pg.wait_for_function("!$('scrim').classList.contains('open')",timeout=20000);await pg.wait_for_timeout(300)
        r=await E("['t100f0','t100f1','t100f2','t100f3'].map(id=>{const a=S.added.find(x=>x.id===id);return a?[a.name,a.coord,a.chara]:null})")
        ck('［外す］で消えるのは 自分の Webフレンドコードだけ（着せ替えのものは わくに入れない）',r[0] is None and r[1] is not None,r)
        ck('名前をかえても 着せ替えの記録は のこる（キャラが テストA のものは テストB へ）',r[1:]==[['テストB','グミの服','いのり'],['テストB','レモンの服','いのり'],['テストB','じぶんの服','テストB']],r)
        ck('コーデの写真も のこる',await E("S.added.find(a=>a.id==='t100f1').thumb")==th)
        ck('名前をかえても テストB の画面のまま',await E("[U.mcSel,document.querySelector('.mchead b').textContent]")==['c:テストB','テストB'])
        await E("U.mcGrp='onegai';U.mcSel='';renderMain()");await pg.wait_for_timeout(200)   # 31a ［おねがい］のタブ
        ck('チップの いのりは そのまま 4',await E("document.querySelector('.chchip[data-k=\"o:いのり\"] small').textContent")=='4')
        await pg.tap('.chchip[data-k="o:いのり"]');await pg.wait_for_timeout(300)
        # ---- 15. よみこみなおしても いのりのまま
        await pg.reload();await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")
        await E("U.tab='coords';U.ser='マイキャラ';refresh()");await pg.wait_for_timeout(300)
        ck('よみこみなおしても 公式キャラを えらんだまま',await E("U.mcSel")=='o:いのり' and await E("document.querySelector('.mchead b').textContent")=='いのり')
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
