import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 12c（2026-12-11g）：長おしでえらぶ・検索バー1行固定・マイリスト・ミックスの絵の一覧・セーブデータ表示・キャラアイコン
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
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True)
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        TMP=__import__('tempfile').gettempdir()
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        # 検索バー1行：しぼる・ならべかえは文字なしの丸ボタン、えらぶボタンはない
        r=await E("(()=>{const q=$('q').getBoundingClientRect(),f=$('fbtn').getBoundingClientRect(),s=$('sbtn').getBoundingClientRect();return [!$('pickbtn'),Math.abs(q.top+q.height/2-(f.top+f.height/2))<4&&Math.abs(f.top-s.top)<2,$('fbtn').innerText.trim()==''&&$('sbtn').innerText.trim()=='',Math.round(f.width),Math.round(f.height),s.right<=innerWidth]})()")
        ck('えらぶボタンはない',r[0]);ck('検索・しぼる・ならべかえが1行',r[1],r);ck('しぼる・ならべかえは文字なし',r[2]);ck('丸ボタン・はみ出さない',r[3]==r[4] and r[5],r)
        await E("scrollTo(0,3000)");await pg.wait_for_timeout(600)
        r=await E("(()=>{const q=$('q').getBoundingClientRect();return [Math.round(q.top),q.height>0,getComputedStyle(document.querySelector('header')).position]})()")
        ck('スクロールしても検索バーが上に見える',r[1] and 0<=r[0]<200 and r[2]=='sticky',r)
        await pg.screenshot(path=_os.path.join(TMP,'t88_sticky.png'))
        await E("scrollTo(0,0)");await pg.wait_for_timeout(500)
        # 長おしでえらぶ
        box=await pg.locator('#list .card[data-i="2"]').bounding_box()
        await pg.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);await pg.mouse.down();await pg.wait_for_timeout(700);await pg.mouse.up();await pg.wait_for_timeout(300)
        r=await E("[U.picking,U.pick.has(shown[2].key),U.pick.size,document.body.classList.contains('picking'),$('view').classList.contains('open')]")
        ck('長おしで えらぶ になり、そのカードがえらばれる',r[0] and r[1] and r[2]==1 and r[3] and not r[4],r)
        await pg.click('#list .card[data-i="3"]');await pg.wait_for_timeout(200)
        ck('タップで追加',await E("U.pick.size")==2)
        await pg.click('#pkend');await pg.wait_for_timeout(200)
        ck('やめる',await E("[U.picking,U.pick.size]")==[False,0])
        # みじかいタップでは えらぶ にならない
        await pg.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);await pg.mouse.down();await pg.wait_for_timeout(120);await pg.mouse.up();await pg.wait_for_timeout(300)
        ck('みじかいタップはコーデを開く',await E("!U.picking&&$('view').classList.contains('open')"))
        await E("closeView&&closeView()");await pg.wait_for_timeout(300)
        # お気に入りでは長おし＝ならべかえ（えらぶにならない）
        await E("(()=>{shown.slice(0,3).forEach(c=>setC(c,{fav:true}));U.tab='fav';refresh()})()");await pg.wait_for_timeout(400)
        ck('お気に入りの長おしは えらぶ にしない',await E("(()=>{return !document.querySelector('#favbox')._lp})()"))
        # マイリスト
        ck('お気に入りにマイリストボタン',await E("!!$('tolists')"))
        await E("setList('t88',{name:'テストリスト88',items:[COORDS[5].key,COORDS[6].key],created:1})");await pg.wait_for_timeout(200)
        await pg.click('#tolists');await pg.wait_for_timeout(300)
        r=await E("[U.tab,document.querySelector('.lhead h2').textContent,[...document.querySelectorAll('.lrow .t')].map(x=>x.textContent)]")
        ck('マイリストの一覧',r[0]=='list' and r[1]=='マイリスト' and 'テストリスト88' in r[2],r)
        await pg.click('.lrow[data-id="t88"] .t');await pg.wait_for_timeout(300)
        ck('リストを開く',await E("U.openList==='t88'&&document.querySelectorAll('#list .card').length==2"))
        await pg.click('#lback');await pg.wait_for_timeout(200)
        await pg.click('.lrow[data-id="t88"] .ldel');await pg.wait_for_timeout(200)
        ck('…でへんしゅう（消す）',await E("!!$('eld')"))
        await pg.click('#eld');await pg.wait_for_timeout(200);await pg.click('#ely');await pg.wait_for_timeout(300)
        ck('リストを消せる',await E("!S.lists.t88"))
        await pg.click('#lfav');await pg.wait_for_timeout(200)
        ck('お気に入りにもどる',await E("U.tab")=='fav')
        # ミックスコーデ：パーツは絵の一覧
        await E("(()=>{U.tab='coords';U.ser='マイキャラ';refresh()})()");await pg.wait_for_timeout(300)
        await E("openMix()");await pg.wait_for_timeout(200)
        await pg.click('#sheet .mixs[data-p="トップス"]');await pg.wait_for_timeout(500)
        r=await E("(()=>{const l=[...document.querySelectorAll('#sheet .mpi')];const g=getComputedStyle(document.querySelector('#sheet .mplist'));return [l.length,g.display,g.gridTemplateColumns.split(' ').length,l.every(b=>b.querySelector('.qrb')&&b.querySelector('img')),l.filter(b=>b.querySelector('img:not(.ph)[src]')).length]})()")
        ck('パーツは3列の絵の一覧・QRバッジ',r[0]>3 and r[1]=='grid' and r[2]==3 and r[3],r)
        await pg.screenshot(path=_os.path.join(TMP,'t88_mix.png'))
        await pg.click('#sheet .mpi >> nth=0');await pg.wait_for_timeout(200)
        ck('えらぶとミックスにもどる',await E("!!document.querySelector('#sheet .mixs .mixa img')"))
        await E("closeSheet()")
        # セーブデータ：ゲーム機でログイン の文字なし・キャラアイコン
        await E("""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)),{id:'t88s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-A'),created:1},
          {id:'t88t',series:'マイキャラ',name:'テストB',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-B'),created:2}];build();refresh()})()""");await pg.wait_for_timeout(300)
        await pg.click('#svtop');await pg.wait_for_timeout(300)
        ck('どのセーブデータ？に「ゲーム機でログイン」がない',await E("!!document.querySelector('#sheet .mcpi')&&!$('sheet').innerText.includes('ゲーム機でログイン')"))
        await E("closeSheet()")
        await E("(()=>{U.mcSel='c:テストA';refresh()})()");await pg.wait_for_timeout(300)
        r=await E("[!!document.querySelector('.mchead .mcic .svic'),!!$('mcicb')]")
        ck('キャラのアイコンに画像バッジ',r[0] and r[1],r)
        # マイコーデの1まいめの絵がアイコンに出る
        await E("""(()=>{const c=COORDS.find(c=>c.series!=='マイコーデ'&&coordImg(c));const pay={id:'t88m',series:'マイコーデ',name:'M88 トップス',coord:'M88',part:'トップス',chara:'テストB',link:'',qr:btoa('T88MIX'),photo:'',thumb:'',group:'マイコーデ',created:3};
          S.added=[...S.added,pay];build();const m=COORDS.find(x=>x.name==='M88');window.__img=coordImg(m);U.mcSel='c:テストB';refresh()})()""");await pg.wait_for_timeout(300)
        r=await E("[window.__img||'',(document.querySelector('.mctabs button[data-k=\"c:テストB\"] .svic img')||{}).src||'',(document.querySelector('.mctabs button[data-k=\"c:テストA\"] .svic')||{}).textContent]")
        ck('アイコン未設定・絵なしは文字',r[2]=='テ',r[2])
        if r[0]: ck('アイコン未設定はマイコーデの絵',r[1]!='',r[:2])
        await pg.screenshot(path=_os.path.join(TMP,'t88_chara.png'))
        # 画像：外の絵が読めない（テストでは止めている）ときは、つぎの候補→名前に切りかわる
        await E("(()=>{U.tab='coords';U.ser='ひみつのアイプリ';U.grp='__all';U.q='';U.mcSel='';scrollTo(0,0);refresh()})()");await pg.wait_for_timeout(4000)
        r=await E("""(()=>{const l=[...document.querySelectorAll('#list .card .sleeve')].slice(0,40);
          const bad=l.filter(s=>{const im=s.querySelector('img');const okImg=im&&im.style.display!=='none'&&im.complete&&im.naturalWidth>0;
            const wait=im&&(!im.complete||im.dataset.ai||im.dataset.alt);return !okImg&&!wait&&!s.querySelector('.ph')});return [l.length,bad.length]})()""")
        ck('こわれた絵のままのカードがない',r[0]>0 and r[1]==0,r)
        # よこ10まいでも下までスクロールすると つづきが出る
        await E("ls.set('aipri5-cols',10);applyView();U.ser='すべて';scrollTo(0,0);refresh()");await pg.wait_for_timeout(500)
        n0=await E("document.querySelectorAll('#list .card').length")
        for _ in range(6):
            await E("scrollTo(0,document.body.scrollHeight)");await pg.wait_for_timeout(500)
        n1=await E("document.querySelectorAll('#list .card').length")
        ck('10まいでもつづきを読む',n1>n0+200,[n0,n1])
        await E("ls.set('aipri5-cols',4);applyView()")
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
asyncio.run(main())
