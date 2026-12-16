import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 24a（2026-12-12h）：マイキャラの画面は2だん。第1階層＝キャラのタイル（マイキャラ・公式キャラ。未登録の公式キャラは たたむ・上に［ぜんぶ］）
#  → タップで 第2階層＝そのキャラの Webフレンドコード・マイコーデ（［‹ キャラ一覧へ］）。公式キャラのアイコンは 図鑑のカードの絵（だめなら1文字）
#  第1階層の 2本指ピンチは タイルの よこの数（aipri5-characols・2〜6・さいしょ3）、第2階層は いつもの aipri5-cols（3〜10）。390×844・タッチあり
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
SETUP="""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
  {id:'t100s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-100'),created:1},
  {id:'t100f0',series:'マイキャラ',name:'テストA',coord:'',part:'フレコ',chara:'',link:'',qr:btoa('FC-OWN'),created:3},
  {id:'t100f1',series:'マイキャラ',name:'テストA',coord:'グミの服',part:'フレコ',chara:'いのり',link:'',qr:btoa('FC-I1'),thumb:qrDataUrl('P100'),created:2},
  {id:'t100f2',series:'マイキャラ',name:'テストA',coord:'レモンの服',part:'フレコ',chara:'いのり',link:'',qr:btoa('FC-I2'),created:4},
  {id:'t100f3',series:'マイキャラ',name:'テストA',coord:'じぶんの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-A1'),created:5},
  {id:'t100m1',series:'マイコーデ',name:'いのりのコーデ トップス',coord:'いのりのコーデ',part:'トップス',chara:'いのり',link:'',qr:btoa('MY-I'),created:6,group:'マイコーデ'},
  {id:'t100m2',series:'マイコーデ',name:'みつきのコーデ トップス',coord:'みつきのコーデ',part:'トップス',chara:'みつき',link:'',qr:btoa('MY-M'),created:7,group:'マイコーデ'},
  {id:'t100m3',series:'マイコーデ',name:'Aのコーデ トップス',coord:'Aのコーデ',part:'トップス',chara:'テストA',link:'',qr:btoa('MY-A'),created:8,group:'マイコーデ'}];
  cacheAdded();build();U.tab='coords';U.ser='マイキャラ';U.mcSel='';ls.set('aipri5-mcsel','');refresh()})()"""
TILES="[...document.querySelectorAll('.mctiles')].map(g=>[...g.querySelectorAll('.mct')].map(b=>[b.dataset.k,(b.querySelector('.tbadge')||{}).textContent||'']))"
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
        async def pinch(cx,cy,a,b2,steps=8):
            pts=lambda d:[{'x':cx-d/2,'y':cy,'id':1},{'x':cx+d/2,'y':cy,'id':2}]
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(a)})
            for i in range(1,steps+1):
                d=a+(b2-a)*i/steps
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(d)});await asyncio.sleep(0.016)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await asyncio.sleep(0.3)
        await E("window.__nt=[];const _nt=needThumbs;needThumbs=f=>{window.__nt.push(f);_nt(f)}")   # アイテムの絵のファイルを読みにいったら おぼえる
        await E(SETUP);await pg.wait_for_timeout(300)
        # 下のメニューの「マイキャラ」をおすと いつも 第1階層（前に えらんだ キャラが のこっていても）
        await E("ls.set('aipri5-mcsel','c:テストA');U.mcSel='c:テストA';U.tab='fav';refresh()");await pg.wait_for_timeout(200)
        await pg.tap('#tabs [data-t="chara"]');await pg.wait_for_timeout(400)
        r=await E("[U.mcSel,ls.get('aipri5-mcsel','x'),!!$('mcseg'),document.querySelector('#mcseg [aria-selected=\"true\"]').dataset.g,!!document.querySelector('#list .grid'),!document.querySelector('.mcnav'),(document.querySelector('.mchead small')||{}).textContent]")
        ck('31a 下のメニューの マイキャラ → ［すべて］（カードの一覧・7コーデ）',r==['__all','__all',True,'all',True,True,'7コーデ'],r)
        # ---- 1. 第1階層：マイキャラ と 公式キャラ（登録あり＝多い順・数つき）、未登録は たたむ、上に［ぜんぶ］
        await pg.tap('#mcseg [data-g="mine"]');await pg.wait_for_timeout(300);tl=await E(TILES);await pg.tap('#mcseg [data-g="off"]');await pg.wait_for_timeout(300);tl+=await E(TILES);nOff=await E("offCharas().length")
        ck('マイキャラのタイル：テストA(3)',tl[0]==[['c:テストA','3']],tl[0])
        ck('公式キャラのタイル：いのり(3)・みつき(1)（登録のあるキャラ）',tl[1]==[['o:いのり','3'],['o:みつき','1']],tl[1:2] )
        r=[None,not await E("!!$('mcfold')||!!document.querySelector('.mcall')")]
        ck('31a［ぜんぶ］の ボタンは なし（すべて は 上の タブ）',r[1])
        ck(f'30c 未登録の公式キャラは たたまず さいしょから出す（{nOff-2}人・数なし）',r[1] and len(tl)==3 and len(tl[2])==nOff-2 and all(x[1]=='' for x in tl[2]),[len(tl),r])
        r=await E("[...document.querySelectorAll('.mcl button')].map(b=>Math.round(b.getBoundingClientRect().height))")
        ck('タイル・ぜんぶ は 44px 以上',min(r)>=44,r)
        r=await E("[...document.querySelectorAll('.mcsh')].map(h=>h.firstChild.textContent)")
        ck('見出し：マイキャラ・公式キャラ・未登録の公式キャラ（たての タイル。よこスクロールはない）',r==['登録のある公式キャラ','未登録の公式キャラ'] and await E("!document.querySelector('.mcoff,.mctabs')&&document.documentElement.scrollWidth<=innerWidth"),r)
        r=await E("[getComputedStyle(document.querySelector('.mctiles')).gridTemplateColumns.split(' ').length,ls.get('aipri5-characols',null)]")
        ck('タイルは さいしょ よこ3',r[0]==3,r)
        await pg.screenshot(path=_os.path.join(TMP,'t103_l1.png'))
        # ---- 2. 公式キャラのアイコン：図鑑の カードの絵（顔のあたり）。読めないときは 1文字
        r=await E("(()=>{const c=offPicCoord('いのり');return c?[c.series,baseChara(c.chara),hasPicNow(c)]:null})()")
        ck('いのりの絵は 図鑑（おねがい）の いのりの カード',r and r[0] in ('おねがいアイプリ','ひみつのアイプリ') and r[1]=='いのり' and r[2],r)
        await pg.wait_for_timeout(500)
        r=await E("(()=>{const s=document.querySelector('.mct[data-k=\"o:みつき\"] .svic');const i=s.querySelector('i'),im=s.querySelector('img');return [s.classList.contains('off'),i&&i.textContent,!im||getComputedStyle(im).display==='none',!s.querySelector('.ph')||getComputedStyle(s.querySelector('.ph')).display==='none']})()")
        ck('絵が読めないときは 1文字（み）だけ見える',r==[True,'み',True,True],r)
        await E("""(()=>{const cv=document.createElement('canvas');cv.width=40;cv.height=60;const g=cv.getContext('2d');g.fillStyle='#3a8';g.fillRect(0,0,40,60);
          const c=offPicCoord('いのり');c.myPic='';c.img=cv.toDataURL('image/png');OFF_PIC=null;window.__u=c.img;renderMain()})()""");await pg.wait_for_timeout(400)
        r=await E("(()=>{const im=document.querySelector('.mct[data-k=\"o:いのり\"] .svic.off img');if(!im)return null;const s=getComputedStyle(im);return [im.src===window.__u,im.complete&&im.naturalWidth>0,s.display!=='none',s.objectFit,s.objectPosition]})()")
        ck('絵が読めるときは カードの絵（cover・50% 15%）',r==[True,True,True,'cover','50% 15%'],r)
        await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(200);r=await E("(()=>{const s=document.querySelector('.mct[data-k=\"c:テストA\"] .svic');return [!s.classList.contains('off'),!!s.querySelector('img')]})()")
        ck('マイキャラは いままでどおり（アイコン → 1まいめの絵 → 1文字）',r==[True,True],r);await E("U.mcGrp='off';U.mcSel='';renderMain()");await pg.wait_for_timeout(200)
        await E("window.__nt=[];U.mcFold=true;OFF_PIC=null;renderMain()");await pg.wait_for_timeout(1200)
        r=await E("[window.__nt,document.querySelectorAll('.mct .svic.off').length]")
        ck('公式キャラのアイコンで アイテムの絵のファイルを読みにいかない（見ていないカードの絵も）',r[0]==[] and r[1]>=15,r)
        await E("U.mcFold=false;renderMain()");await pg.wait_for_timeout(200)
        # ---- 4. 第1階層の 検索（キャラの名前・コードの名前）
        await E("U.mcGrp='off';U.mcSel='';renderMain()");await pg.wait_for_timeout(200);await pg.fill('#q2','レモン');await pg.wait_for_timeout(300)
        tl=await E(TILES)
        r=await E("[(document.querySelector('.mcall small')||{}).textContent,(document.querySelector('.mcl .mcnone')||{}).textContent]")
        ck('検索 レモン：［公式キャラ］の いのり(1) だけ',tl==[[['o:いのり','1']]],[tl,r])
        await pg.fill('#q2','みつ');await pg.wait_for_timeout(300)
        tl=await E(TILES);ck('検索 みつ：名前の合う みつき',[x[0] for g in tl for x in g]==['o:みつき'],tl)
        await pg.fill('#q2','テスト');await pg.wait_for_timeout(300);await E("U.mcGrp='off';U.mcSel='';renderMain()");await pg.wait_for_timeout(200)
        ck('検索 テスト：名前の合う マイキャラの テストA（［マイキャラ］のタブ）',(await E("U.mcGrp='mine';renderMain()") or True) and (await E(TILES))==[[['c:テストA','3']]],'mine')
        await pg.fill('#q2','zzzz');await pg.wait_for_timeout(300)
        ck('見つからないときは「見つかりませんでした」',await E("!!document.querySelector('.mcl .empty')&&!document.querySelector('.mctiles')"))
        await pg.fill('#q2','レモン');await pg.wait_for_timeout(300);await E("U.mcGrp='off';renderMain()");await pg.wait_for_timeout(200)
        await pg.tap('.mct[data-k="o:いのり"]');await pg.wait_for_timeout(300)
        r=await E(NMS);ck('検索したまま いのりへ：レモンの服 だけ',r==['レモンの服'],r)
        await pg.fill('#q2','');await pg.wait_for_timeout(300)
        await pg.tap('#mcback');await pg.wait_for_timeout(300)
        # ---- 5. 第1階層の 2本指ピンチ：タイルの よこの数（2〜6）。カードの一覧の よこの数は かわらない
        await E("U.mcFold=false;renderMain();scrollTo(0,0)");await pg.wait_for_timeout(200)
        cols0=await E("ls.get('aipri5-cols',0)")
        TC="[getComputedStyle(document.querySelector('.mctiles')).gridTemplateColumns.split(' ').length,ls.get('aipri5-characols',null)]"
        await pinch(195,500,120,260);r=await E(TC);ck('ひろげる → よこ2',r==[2,2],r)
        await pinch(195,500,120,260);await pg.wait_for_timeout(100)
        r=await E("[$('colpill')&&$('colpill').textContent,"+TC+"]");ck('2より大きくは ならない（よこ2まいが いちばん大きいよ）',r[0] and 'よこ2まい' in r[0] and r[1]==[2,2],r)
        seen=[]
        for i in range(4):
            await pg.wait_for_timeout(250);await pinch(195,500,260,120);seen.append((await E(TC))[0])
        ck('せばめる → 3・4・5・6',seen==[3,4,5,6],seen)
        await pg.wait_for_timeout(250);await pinch(195,500,260,120);await pg.wait_for_timeout(100)
        r=await E("[$('colpill')&&$('colpill').textContent,"+TC+"]");ck('6より小さくは ならない（よこ6まいが いちばん小さいよ）',r[0] and 'よこ6まい' in r[0] and r[1]==[6,6],r)
        ck('カードの一覧の よこの数（aipri5-cols）は そのまま',await E("ls.get('aipri5-cols',0)")==cols0)
        await E("U.mcFold=true;renderMain()");await pg.wait_for_timeout(300)
        r=await E("""(()=>{const t=[...document.querySelectorAll('.mct')];return [t.every(b=>{const r=b.getBoundingClientRect(),n=b.querySelector('b').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+.5&&n.left>=r.left-.5&&n.right<=r.right+.5}),
          [...document.querySelectorAll('.mct .tbadge')].every(x=>getComputedStyle(x).display==='none'),document.documentElement.scrollWidth<=innerWidth,Math.round(t[0].getBoundingClientRect().height)]})()""")
        ck('よこ6：見切れない・数のバッジは出さない・よこにはみ出ない・44px 以上',r[:3]==[True,True,True] and r[3]>=44,r)
        await pg.screenshot(path=_os.path.join(TMP,'t103_l1_6.png'),full_page=True)
        await pinch(195,500,120,260);await pinch(195,500,120,260);await pg.wait_for_timeout(250);await pinch(195,500,120,260)
        r=await E(TC);ck('ひろげて よこ3 にもどす',r==[3,3],r)
        await E("U.mcFold=false;renderMain()");await pg.wait_for_timeout(200)
        # ---- 6. 第2階層（マイキャラ）：［‹ キャラ一覧へ］、セーブデータの QR・えんぴつ・📷、いつもの .grid と ピンチ（3〜10）
        await pg.wait_for_timeout(400);await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(200);await pg.tap('.mct[data-k="c:テストA"]');await pg.wait_for_timeout(300)
        r=await E("[U.mcSel,!!$('mcback'),!!$('mcsv'),!!$('mced'),!!$('mcicb'),!$('mcdex'),!document.querySelector('.mctiles'),(document.querySelector('.mchead b')||{}).textContent,(document.querySelector('.mchead small')||{}).textContent]")
        ck('マイキャラ：キャラ一覧へ・セーブデータのQR・えんぴつ・📷（図鑑で見る はない）',r==['c:テストA',True,True,True,True,True,True,'テストA','3コーデ'],r)
        r=await E(NMS);ck('テストAの コード・マイコーデ',sorted(r)==sorted(['なまえなし','じぶんの服','Aのコーデ']),r)
        r=await E("[...document.querySelectorAll('.mcnav button')].map(b=>{const x=b.getBoundingClientRect();return [b.id,Math.round(x.height),x.right<=innerWidth]})")
        ck('上の行のボタンは 画面の中・36px 以上',all(x[1]>=36 and x[2] for x in r) and [x[0] for x in r]==['mcback','mcsv','mced'],r)
        r=await E("['mcsv','mced'].map(id=>{const b=$(id).getBoundingClientRect(),cy=b.top+b.height/2,cx=b.left+b.width/2;return [document.elementFromPoint(b.left-3,cy)===$(id),document.elementFromPoint(cx,b.top-3)===$(id),document.elementFromPoint(cx,b.bottom+3)===$(id)]})")
        ck('丸ボタンは まわり 4px も さわれる（44px）',all(all(x) for x in r),r)
        r=await E("(()=>{const a=document.querySelector('.mcnav').getBoundingClientRect(),h=document.querySelector('.mchead').getBoundingClientRect(),c=document.querySelector('#mcbox .card').getBoundingClientRect();return [a.bottom<=h.top+.5,h.bottom<=c.top+.5]})()")
        ck('上の行・見出し・1まいめが 重ならない',r==[True,True],r)
        await pg.screenshot(path=_os.path.join(TMP,'t103_l2my.png'))
        await pg.tap('#mcsv');await pg.wait_for_timeout(400)
        ck('セーブデータの QR が出る',await E("$('zoom').classList.contains('open')&&!!$('zoom').querySelector('img')"))
        await E("closeZoom()");await pg.wait_for_timeout(300)
        g0=await E("ls.get('aipri5-cols',0)");c0=await E("curCols()")
        await pinch(195,560,260,120);await pg.wait_for_timeout(200)
        r=await E("[curCols(),ls.get('aipri5-characols',null),getComputedStyle(document.querySelector('#mcbox .grid')).gridTemplateColumns.split(' ').length]")
        ck('第2階層の ピンチは カードの よこの数（タイルの数は そのまま）',r[0]==c0+1 and r[1]==3 and r[2]==c0+1,[c0,r])
        await pg.wait_for_timeout(250);await pinch(195,560,120,260);await pg.wait_for_timeout(200)
        ck('もとにもどす',await E("curCols()")==c0)
        await pg.tap('#svtop');await pg.wait_for_timeout(400)
        ck('右上の セーブデータ（#svtop）も ひらく',await E("!!document.querySelector('.scrim.open')||$('zoom').classList.contains('open')"))
        await E("closeSheet();closeZoom()");await pg.wait_for_timeout(300)
        # ---- 7. 第2階層（公式キャラ）：図鑑で見る だけ（セーブデータ・📷・えんぴつ はない）。＋は いのりに 自動でつける
        await pg.tap('#mcback');await pg.wait_for_timeout(300)
        ck('［‹ マイキャラの一覧へ］で マイキャラの タイル',await E("U.mcSel===''&&U.mcGrp==='mine'&&!!document.querySelector('.mctiles')"))
        await E("U.mcGrp='off';U.mcSel='';renderMain()");await pg.wait_for_timeout(200);await pg.tap('.mct[data-k="o:いのり"]');await pg.wait_for_timeout(300)
        r=await E("[U.mcSel,!!$('mcdex'),!$('mcsv'),!$('mced'),!$('mcicb'),!!document.querySelector('.mchead .svic.off'),(document.querySelector('.mchead b')||{}).textContent,$('fab').getAttribute('aria-label')]")
        ck('公式キャラ：図鑑で見る・カードの絵（セーブデータ・えんぴつ・📷 はない）・＋は いのりに追加',r==['o:いのり',True,True,True,True,True,'いのり','いのりに追加'],r)
        r=await E(NMS);ck('いのりに着せた コード・マイコーデ',sorted(r)==sorted(['グミの服','レモンの服','いのりのコーデ']),r)
        await pg.screenshot(path=_os.path.join(TMP,'t103_l2off.png'))
        await pg.tap('#fab');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,[...document.querySelectorAll('#sheet .bact')].map(b=>b.dataset.k),document.querySelector('#sheet .bact[data-k=acc]').classList.contains('dim')]")
        ck('＋：いのりに追加（マイキャラ・セーブデータ は さいごに うすく）',r==['いのりに追加',['fc','mix','img','acc'],True],r)
        await pg.tap('#fcadd');await pg.wait_for_timeout(400)
        r=await E("(document.querySelector('#sheet .fclock b')||{}).textContent");ck('Webフレンドコード：キャラ いのり が自動で入る',r=='いのり',r)
        await E("closeSheet()");await pg.wait_for_timeout(300)
        # きょう使う：コードの QR から ピン留め（第2階層のまま）
        i=await E("shown.findIndex(x=>x.key==='FC:t100f1')")
        await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_timeout(400)
        await pg.tap('#zpin');await pg.wait_for_timeout(200)
        r=await E("[$('zpin').getAttribute('aria-pressed'),(JSON.parse(localStorage.getItem('aipri5-today'))||[]).includes('FC:t100f1')]")
        ck('公式キャラの コードも［きょう使う］に入る',r==['true',True],r)
        await E("closeZoom()");await pg.wait_for_timeout(300)
        ck('とじても いのりの画面のまま',await E("U.mcSel==='o:いのり'&&!!$('mcdex')"))
        # ならべかえ
        await pg.tap('#mcbox ~ * .rbtn, .mchead .rbtn');await pg.wait_for_timeout(300)
        ck('ならべかえ（公式キャラでも）',await E("U.reorder==='mc'&&$('mcbox').classList.contains('reorder')"))
        await E("U.reorder='';renderMain()");await pg.wait_for_timeout(200)
        r=await E("(()=>{const a=getComputedStyle($('mcback')).color,d=getComputedStyle($('mcdex')).color;return [a,d,a!==d,!!$('mcdex').querySelector('use[href=\"#i-book\"]')]})()")
        ck('［図鑑で見る］は ひかえめ（キャラ一覧へ と ちがう色・本の絵）',r[2] and r[3],r)
        # ---- 8. 0件の公式キャラ：1行の案内だけ
        await pg.tap('#mcback');await pg.wait_for_timeout(300)
        nm=await E("[...document.querySelectorAll('.mctiles')[1].querySelectorAll('.mct')].pop().dataset.k")
        await E(f"document.querySelector('.mct[data-k=\"{nm}\"]').scrollIntoView({{block:'center'}})");await pg.wait_for_timeout(200);y0=await E("scrollY")
        await pg.tap(f'.mct[data-k="{nm}"]');await pg.wait_for_timeout(300)
        r=await E("[(document.querySelector('#list p.mcnone')||{}).textContent,!document.querySelector('.mchead small'),!!$('mcdex'),!$('mcbox')]")
        ck('0件の公式キャラ：「まだ登録がありません。右下の＋から追加できます」だけ',r==['まだ登録がありません。右下の＋から追加できます',True,True,True],[nm,r])
        ck('そのキャラは いちばん上から',await E("scrollY")==0)
        await pg.tap('#mcback');await pg.wait_for_timeout(300)
        r=await E("[scrollY,!!document.querySelector('.mct[data-k=\""+nm+"\"]')]")
        ck('［‹ キャラ一覧へ］で タイルの スクロールの位置に もどる',y0>200 and abs(r[0]-y0)<=2 and r[1],[y0,r])
        await pg.tap(f'.mct[data-k="{nm}"]');await pg.wait_for_timeout(300)
        # ---- 9. 図鑑で見る → 図鑑の そのキャラ
        await pg.tap('#mcdex');await pg.wait_for_timeout(400)
        r=await E("[U.tab,U.ser,JSON.stringify(U.f.chara)]")
        ck('［図鑑で見る ›］で 図鑑の そのキャラ',r[0]=='coords' and r[1] in ('おねがいアイプリ','ひみつのアイプリ') and r[2]=='["'+nm[2:]+'"]',r)
        # ---- 10. 第1階層の ＋ と ぜんぶ
        await pg.tap('#tabs [data-t="chara"]');await pg.wait_for_timeout(400)
        ck('下のメニューから来たときは［すべて］の いちばん上',await E("U.mcSel")=='__all' and await E("scrollY")==0)
        r=await E("$('fab').getAttribute('aria-label')");ck('第1階層の ＋は マイキャラに追加',r=='マイキャラに追加',r)
        await pg.tap('#fab');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,[...document.querySelectorAll('#sheet .bact')].map(b=>b.dataset.k),document.querySelector('#sheet .bact[data-k=acc]').classList.contains('dim')]")
        ck('第1階層の ＋：マイキャラ・セーブデータ が いちばん上',r==['マイキャラに追加',['acc','fc','mix','img'],False],r)
        await E("closeSheet()");await pg.wait_for_timeout(300)
        await pg.wait_for_timeout(100)   # 31a 下のメニューから来たら もう［すべて］
        r=await E("[U.mcSel,(document.querySelector('.mchead b')||{}).textContent,document.querySelectorAll('#mcbox .card').length]")
        ck('31a［すべて］で ぜんぶのコード・マイコーデ',r==['__all','すべて',7],r)
        # ---- 11. えらんでいた キャラが いなくなったら 第1階層
        await E("U.mcSel='c:いないキャラ';renderMain()");await pg.wait_for_timeout(200)
        ck('いないキャラは 第1階層へ',await E("U.mcSel===''&&ls.get('aipri5-mcsel','x')===''&&!!document.querySelector('.mctiles')"))
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
