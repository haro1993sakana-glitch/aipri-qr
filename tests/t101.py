import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 22a（2026-12-12f）：ヘッダーの右上（セーブ・⚙️ の あいだ）に ごみ箱。どの画面からでも openTrash。
#  1こ以上で右上に数（99+ まで）・0こは うすい絵で 場所は のこす。入れる・もどす・完全に消す のたびに すぐ かきなおす
#  390×844・タッチあり。進捗・セーブ・ごみ箱・⚙️ が1行に かさならず入る・さわれる所は 44px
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
def grow(a,d):return [a[0]-d,a[1]-d,a[2]+d,a[3]+d]
BOX="(e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"
BADGE="(()=>{const b=$('trtop'),n=b.querySelector('.n');return [n?n.textContent:'',b.getAttribute('aria-label'),b.dataset.n==='0']})()"
# セーブのある マイキャラ（右上のセーブを出す）と、ごみ箱に入れる 自分のQR を2こ
SETUP="""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&!String(a.id).startsWith('t101')),
  {id:'t101s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-101'),created:1},
  {id:'t101a',series:'マイコーデ',name:'ごみAのコーデ トップス',coord:'ごみAのコーデ',part:'トップス',chara:'',link:'',qr:btoa('TR-A'),created:2,group:'マイコーデ'},
  {id:'t101b',series:'マイコーデ',name:'ごみBのコーデ トップス',coord:'ごみBのコーデ',part:'トップス',chara:'',link:'',qr:btoa('TR-B'),created:3,group:'マイコーデ'}];
  S.trash={};S.trashRows=[];cacheAdded();build();refresh()})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'fav',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")   # 行をモックに通さず入れるので、45秒ごとの読みなおしで消えないように
        await E(SETUP);await pg.wait_for_timeout(300)
        ck('お気に入りの画面から はじまる',await E("U.tab")=='fav')
        # ---- 1. ヘッダー：進捗・セーブ・ごみ箱・⚙️ が1行に、この順で、かさならず入る
        r=await E("(()=>{const B="+BOX+";return {prog:B($('prog')),sv:B($('svtop')),tr:B($('trtop')),gear:B($('gear')),vis:['svtop','trtop','gear'].map(i=>getComputedStyle($(i)).display!=='none'&&!$(i).hidden),"
                  "cut:[...document.querySelectorAll('#prog b')].some(e=>e.scrollWidth>e.clientWidth+1),over:document.documentElement.scrollWidth>innerWidth}})()")
        ck('セーブ・ごみ箱・⚙️ が見えている',all(r['vis']),r['vis'])
        cy=[(x[1]+x[3])/2 for x in (r['sv'],r['tr'],r['gear'])]
        ck('3つは同じ行（たての まん中が そろう）',max(cy)-min(cy)<=2,cy)
        ck('ならび：進捗 → セーブ → ごみ箱 → ⚙️',r['prog'][2]<=r['sv'][0]+0.5 and r['sv'][2]<=r['tr'][0]+0.5 and r['tr'][2]<=r['gear'][0]+0.5,[r['prog'][2],r['sv'],r['tr'],r['gear']])
        ck('右はしが はみ出さない・よこスクロールなし',r['gear'][2]<=390 and not r['over'],[r['gear'][2],r['over']])
        ck('進捗は 120px 以上・文字が切れない',r['prog'][2]-r['prog'][0]>=120 and not r['cut'],[round(r['prog'][2]-r['prog'][0]),r['cut']])
        ck('ごみ箱の見た目は ⚙️ と同じ 36px の四角',[round(r['tr'][2]-r['tr'][0]),round(r['tr'][3]-r['tr'][1])]==[round(r['gear'][2]-r['gear'][0]),round(r['gear'][3]-r['gear'][1])]==[36,36],[r['tr'],r['gear']])
        ck('セーブ（むらさき）と ごみ箱（グレー）は 色がちがう',await E("getComputedStyle($('svtop')).color!==getComputedStyle($('trtop')).color"))
        # ---- 2. さわれる所は 44px・となりと かさならない
        hit=await E("""(()=>{const out={};for(const id of ['svtop','trtop','gear']){const r=$(id).getBoundingClientRect(),cx=(r.left+r.right)/2,cy=(r.top+r.bottom)/2;
          const pts=[[cx,r.top-3.5],[cx,r.bottom+3.5],[r.left-3.5,cy],[r.right-0.5+3,cy]];out[id]=pts.map(([x,y])=>{const e=document.elementFromPoint(x,y);return !!(e&&e.closest('#'+id))})}return out})()""")
        ck('セーブ・ごみ箱・⚙️ の さわれる所は 44px（見た目の4px外まで）',all(all(v) for v in hit.values()),hit)
        ck('さわれる所は となりと かさならない',apart(grow(r['sv'],4),grow(r['tr'],4)) and apart(grow(r['tr'],4),grow(r['gear'],4)))
        # ---- 3. 0こ：数なし・うすい絵・おすと「からっぽ」
        ck('0こ：数なし・うすい絵・ラベル「ごみ箱」',await E(BADGE)==['','ごみ箱',True],await E(BADGE))
        await pg.tap('#trtop');await pg.wait_for_timeout(350)
        r=await E("[$('sheet').classList.contains('open')||!!document.querySelector('#sheet h3'),($('sheet').innerText||'')]")
        ck('0こで おすと「ごみ箱はからっぽです」',r[0] and 'ごみ箱はからっぽです' in r[1],r[1][:60])
        await pg.tap('#tc');await pg.wait_for_timeout(300)
        # ---- 4. 入れる → すぐ数が出る・［もとにもどす］で すぐ消える（お気に入りの画面のまま）
        await E("deleteAdded(['t101a'])");await pg.wait_for_timeout(150)
        ck('ごみ箱に入れると すぐ 1',await E(BADGE)==['1','ごみ箱（1こ）',False],await E(BADGE))
        await pg.tap('#toast .tact');await pg.wait_for_timeout(200)
        ck('［もとにもどす］で すぐ 数が消える',await E(BADGE)==['','ごみ箱',True],await E(BADGE))
        # ---- 5. 2こ入れる → ヘッダーから開く → 1こ もどす → 1こ完全に消す
        await E("deleteAdded(['t101a','t101b'])");await pg.wait_for_timeout(150)
        ck('2こ入れると 2',(await E(BADGE))[0]=='2')
        await pg.tap('#trtop');await pg.wait_for_timeout(350)
        ck('お気に入りの画面から ごみ箱が開く（2こ）',await E("document.querySelectorAll('#trashbox .trow').length")==2)
        await pg.tap('#trashbox .trow[data-id="t101b"] .tchk');await pg.tap('#tback');await pg.wait_for_timeout(250)
        ck('1こ もどすと すぐ 1',(await E(BADGE))[0]=='1' and await E("S.added.some(a=>a.id==='t101b')"))
        await pg.tap('#trtop');await pg.wait_for_timeout(350)
        await pg.tap('#trashbox .trow[data-id="t101a"] .tchk');await pg.tap('#tpurge');await pg.wait_for_timeout(250);await pg.tap('#dy')
        r0=await E(BADGE);dis=await E("!$('dy')||$('dy').disabled")
        ck('完全に消す は 2回おせない（消している あいだ）',dis)
        ck('完全に消す：おした すぐあとに 数が消える（消しおわるのを またない）',r0==['','ごみ箱',True],r0)
        await pg.wait_for_function("($('toast').textContent||'').includes('完全に消しました')",timeout=20000)
        ck('完全に消したあとも 0 のまま',await E(BADGE)==['','ごみ箱',True] and await E("!S.trashRows.length&&!S.added.some(a=>a.id==='t101a')"))
        r=await E("[!$('dy'),!!$('tc'),($('sheet').innerText||'').includes('ごみ箱はからっぽです')]")
        ck('消しおわると「完全に消しますか？」は のこらず、ごみ箱（からっぽ）にもどる',r==[True,True,True],r)
        await pg.tap('#tc');await pg.wait_for_timeout(300)
        # ---- 6. マイキャラの画面・図鑑の「ついか」からも。ついかの中の ごみ箱ボタンも のこる（同じ数）
        await E("deleteAdded(['t101b'])");await pg.wait_for_timeout(150)
        await pg.tap('#tabs [data-t="chara"]');await pg.wait_for_timeout(400)
        ck('マイキャラの画面でも ごみ箱が見えて 数 1',await E("getComputedStyle($('trtop')).display!=='none'") and (await E(BADGE))[0]=='1')
        await pg.tap('#trtop');await pg.wait_for_timeout(350)
        ck('マイキャラの画面から ごみ箱が開く',await E("document.querySelectorAll('#trashbox .trow').length")==1)
        await pg.tap('#tc');await pg.wait_for_timeout(300)
        await E("U.tab='coords';U.ser='ついか';U.mineKind='';refresh()");await pg.wait_for_timeout(400)
        r=await E("[!!$('totrash'),($('totrash')&&$('totrash').querySelector('.n')||{}).textContent||'',($('trtop').querySelector('.n')||{}).textContent||'']")
        ck('ついかの中の ごみ箱ボタンも のこる・ヘッダーと同じ数',r==[True,'1','1'],r)
        await pg.tap('#totrash');await pg.wait_for_timeout(350)
        ck('ついかの ごみ箱ボタンからも 開ける',await E("document.querySelectorAll('#trashbox .trow').length")==1)
        await pg.tap('#trashbox .trow .tchk');await pg.tap('#tback');await pg.wait_for_timeout(250)
        ck('もどすと ついかの ボタンも ヘッダーも 数が消える',await E("[!($('totrash').querySelector('.n')),!$('trtop').querySelector('.n')]")==[True,True])
        # ---- 7. 数が多くても（99+）⚙️ にかぶらない・はみ出さない
        await E("S.trashRows=Array.from({length:120},(_,i)=>({id:'t101x'+i,series:'マイコーデ',name:'x'}));renderTrTop()")
        r=await E("(()=>{const B="+BOX+";return [$('trtop').querySelector('.n').textContent,B($('trtop').querySelector('.n')),B($('gear'))]})()")
        ck('120こは「99+」・⚙️ にかぶらず 画面の中',r[0]=='99+' and apart(r[1],r[2]) and r[1][2]<=390 and r[1][1]>=0,r)
        await E("S.trashRows=[];renderTrTop()")
        await pg.screenshot(path=TMP+'/t101_header.png',clip={'x':0,'y':0,'width':390,'height':120})
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
