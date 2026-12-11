import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 12a（2026-12-11e）：さがすときは見出しなし・ヘッダーをうすく・よこ10まいまで・マイキャラの＋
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
COLS="getComputedStyle(document.querySelector('#list .grid')).gridTemplateColumns.split(' ').length"
PINCH="""(async(a,b)=>{const L=$('list');const g=L.querySelector('.grid').getBoundingClientRect();const cx=200,cy=Math.max(g.top+80,350);
 const T=(id,x)=>new Touch({identifier:id,target:L.querySelector('.card'),clientX:x,clientY:cy});
 const ev=(t,l)=>L.querySelector('.card').dispatchEvent(new TouchEvent(t,{touches:l,changedTouches:l,bubbles:true,cancelable:true}));
 ev('touchstart',[T(1,cx-a/2),T(2,cx+a/2)]);
 for(let i=1;i<=8;i++){const d=a+(b-a)*i/8;ev('touchmove',[T(1,cx-d/2),T(2,cx+d/2)]);await new Promise(r=>setTimeout(r,16))}
 ev('touchend',[]);await new Promise(r=>setTimeout(r,200));return getComputedStyle(L.querySelector('.grid')).gridTemplateColumns.split(' ').length})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        ck('ふだんはだんの見出し',await E("document.querySelectorAll('#list .gh').length")>1)
        await pg.fill('#q','ハート');await pg.wait_for_timeout(300)
        ck('さがすと見出しなしで1つの一覧',await E("document.querySelectorAll('#list .gh').length==0&&document.querySelectorAll('#list .grid').length==1&&shown.length>1"),await E("shown.length"))
        await pg.fill('#q','');await pg.wait_for_timeout(200)
        await E("(()=>{const t=allTags()[0]||'テスト';if(!allTags().length)setC(shown[0],{tags:['テスト']});U.f.tag=[allTags()[0]];refresh()})()");await pg.wait_for_timeout(300)
        ck('タグでしぼっても見出しなし',await E("document.querySelectorAll('#list .gh').length")==0)
        await E("U.f.tag=[];refresh()");await pg.wait_for_timeout(200)
        # ヘッダー
        ck('ロゴは出ない',await E("document.querySelector('header .logo').offsetHeight")==0)
        await E("S.added=[...S.added.filter(a=>!isCharaRow(a)),{id:'t86s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-A'),created:1}];build();refresh()");await pg.wait_for_timeout(300)
        r=await E("(()=>{const a=$('svtop').getBoundingClientRect(),g=$('gear').getBoundingClientRect();return [Math.round(a.width),Math.round(a.height),Math.round(g.width),Math.round(g.height),$('svtop').innerText.trim()]})()")
        ck('セーブは ⚙️ と同じ大きさで文字なし',r[0]==r[2] and r[1]==r[3] and r[4]=='',r)
        h=await E("document.querySelector('header').getBoundingClientRect().height")
        ck('ヘッダーがうすい（240px未満）',h<240,h)
        # よこ 3〜10
        await pg.click('#gear');await pg.wait_for_timeout(200)
        ck('設定は3〜10',await E("[...$('setcols').querySelectorAll('button')].map(b=>+b.dataset.n)")==[3,4,5,6,7,8,9,10])
        await pg.click('#setcols [data-n="10"]');await E("closeSheet()");await pg.wait_for_timeout(300)
        ck('10列',await E(COLS)==10)
        ck('10列はバッジを出さない',await E("[...document.querySelectorAll('#list .grid .qrn')].every(x=>getComputedStyle(x).display==='none')"))
        await E("U.q='';U.grp='__all';scrollTo(0,0);refresh()");await pg.wait_for_timeout(300)
        ck('10列ははじめにたくさん出す',await E("document.querySelectorAll('#list .card').length")>=120,await E("document.querySelectorAll('#list .card').length"))
        ck('10列でピンチ（せばめる）→10のまま',await E(PINCH+"(200,100)")==10)
        ck('ひろげる→9',await E(PINCH+"(100,200)")==9)
        await E("ls.set('aipri5-cols',8);applyView()")
        ck('せばめる→9（10までいく）',await E(PINCH+"(200,100)")==9)
        await pg.screenshot(path=_os.path.join(__import__('tempfile').gettempdir(),'t86_10.png'))
        await E("ls.set('aipri5-cols',0);applyView()")
        # マイキャラ
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(300)
        ck('下のセーブデータ欄はない',await E("!document.querySelector('.mcsave')"))
        ck('チップの＋はなく、右下の＋（14a）',await E("!$('mcplus')&&$('fab').dataset.a==='chara'&&!$('fab').hidden"))
        await E("S.added=[...S.added,{id:'t86s2',series:'マイキャラ',name:'テストB',coord:'あの服',part:'フレコ',chara:'テストB',link:'',qr:btoa('FC-B'),created:2}];build();refresh()");await pg.wait_for_timeout(300)
        await pg.click('#fab');await pg.click('#mcacc');await pg.wait_for_timeout(300)
        ck('＋でたすシート',await E("!!$('mapnew')&&[...document.querySelectorAll('#sheet [data-sva]')].some(b=>b.textContent.includes('テストB'))"))
        await pg.screenshot(path=_os.path.join(__import__('tempfile').gettempdir(),'t86_chara.png'))
        await pg.click('#mapnew');await pg.wait_for_timeout(300)
        ck('新しいマイキャラの画面',await E("$('sheet').innerText.includes('マイキャラをついか')"))
        await E("closeSheet()")
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
