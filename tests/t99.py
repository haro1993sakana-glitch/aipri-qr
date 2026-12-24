import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 20a（2026-12-12d）：下のメニューを4つ（お気に入り・図鑑・マイキャラ・タグ）に。フレンドカードは 図鑑の しぼる「フレンドカードだけ」へ
#  390×844・タッチあり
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
# 2つの箱が重なっていないか（[l,t,r,b]）
def apart(a,b):return a[2]<=b[0]+0.5 or b[2]<=a[0]+0.5 or a[3]<=b[1]+0.5 or b[3]<=a[1]+0.5
BOX="(e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        # 前の版で フレンドカードのタブを開いていた端末（1時間以内）
        await ctx.add_init_script("if(!sessionStorage.getItem('t99'))localStorage.setItem('aipri5-tab',JSON.stringify({t:'friend',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("sessionStorage.setItem('t99','1')")
        r=await E("[U.tab,(document.querySelector('#tabs [aria-current=\"page\"]')||{}).dataset?.t]")
        ck('前に フレンドカードのタブを開いていても エラーなく お気に入りで開く',r==['fav','fav'],r)
        # ---- 1. 下のメニューは4つ・左から お気に入り・図鑑・マイキャラ・タグ・4つ同じはば・44px 以上
        r=await E("[...document.querySelectorAll('#tabs button')].map(b=>{const x=b.getBoundingClientRect();return [b.dataset.t,b.textContent.trim(),Math.round(x.width),Math.round(x.height),b.scrollWidth<=b.clientWidth+1]})")
        ck('下のメニューは5つ：お気に入り｜図鑑｜Web｜コーデ｜タグ',[x[0] for x in r]==['fav','coords','chara','mix','tags'] and [x[1] for x in r]==['お気に入り','図鑑','Web','コーデ','タグ'],r)
        ws=[x[2] for x in r]
        ck('5つ同じはば・66px 以上・高さ 44px 以上・文字が切れない',max(ws)-min(ws)<=1 and min(ws)>=66 and all(x[3]>=44 and x[4] for x in r),r)
        ck('フレンドカードのタブ・その検索はない',await E("!document.querySelector('#tabs [data-t=\"friend\"]')&&!('friend' in U.qs)"))
        await pg.screenshot(path=_os.path.join(TMP,'t99_nav.png'))
        # ---- 2. 図鑑の しぼる → フレンドカードだけ
        await pg.tap('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        await E("U.ser='すべて';U.grp='__all';clearF(U.f);refresh()");await pg.wait_for_timeout(300)
        r=await E("[U.tab,fabAct()]");ck('ふつうの図鑑の＋は カード追加',r==['coords','card'],r)
        await pg.tap('#fbtn');await pg.wait_for_timeout(300)
        r=await E("(()=>{const b=$('ffc');if(!b)return null;const x=b.getBoundingClientRect();return [b.textContent.trim(),b.getAttribute('aria-pressed'),Math.round(x.height)]})()")
        ck('しぼる に「フレンドカードだけ」（44px 以上）',r and r[0]=='フレンドカードだけ' and r[1]=='false' and r[2]>=44,r)
        r=await E("(()=>{const b=$('ffc').getBoundingClientRect(),o=[...document.querySelectorAll('#sheet .opt')].filter(x=>x.id!=='ffc').map(x=>x.getBoundingClientRect().top);return [b.bottom<=innerHeight,o.every(t=>t>=b.bottom)]})()")
        ck('「フレンドカードだけ」は シートのいちばん上（開いてすぐ見える）',r==[True,True],r)
        await E("$('ffc').scrollIntoView({block:'center'})");await pg.tap('#ffc');await pg.wait_for_timeout(200)
        ck('おすと えらばれる',await E("$('ffc').getAttribute('aria-pressed')")=='true')
        await pg.screenshot(path=_os.path.join(TMP,'t99_filter.png'))
        await pg.tap('#fok');await pg.wait_for_timeout(400)
        n=await E("poolOf('すべて').filter(isFriendCard).length")
        r=await E("[U.f.fc,shown.length,shown.every(isFriendCard),nFilters(),($('fbtn').querySelector('.n')||{}).textContent]")
        ck('フレンドカードだけになる（前のフレンドカードのタブと同じ数）',r[0] is True and r[1]==n and r[2] and r[3]==1 and r[4]=='1',(r,n))
        r=await E("""(()=>{const a=document.querySelector('#hd .af[data-k="fc"]');if(!a)return null;const x=a.getBoundingClientRect(),q=document.querySelector('#hd .qrow').getBoundingClientRect(),c=document.querySelector('#list .card').getBoundingClientRect();
          return [a.textContent.trim(),x.top>=q.bottom-0.5,x.right<=innerWidth,Math.round(x.height),c.top>=document.querySelector('header').getBoundingClientRect().bottom-0.5]})()""")
        ck('検索バーの下に［フレンドカード ×］・かさならない',r and r[0]=='フレンドカード' and r[1] and r[2] and r[4],r)
        # ＋ は フレンドカード追加
        r=await E("[fabAct(),$('fab').getAttribute('aria-label'),!$('fab').hidden]")
        ck('しぼり中の＋は フレンドカード追加',r==['friend','フレンドカード追加',True],r)
        await pg.tap('#fab');await pg.wait_for_timeout(400)
        ck('＋ → 「フレンドカード追加」のシート',await E("$('scrim').classList.contains('open')&&document.querySelector('#sheet h3').textContent")=='フレンドカード追加')
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T99-FC'),x:.3,y:.3,w:.3,h:.3}]")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length===1",timeout=20000)
        ck('QRが1つなら フレンドカードに えらばれている',await E("document.querySelector('#sheet .qpick .opts[data-i=\"0\"] .opt[aria-pressed=\"true\"]')?.dataset.v")=='カード')
        await E("closeSheet()");await pg.wait_for_timeout(200)
        # シリーズをかえても しぼりは のこる（ひみつ）
        await pg.tap('#seg [data-k="ひみつのアイプリ"]');await pg.wait_for_timeout(300)
        r=await E("[U.f.fc,shown.every(isFriendCard),!!document.querySelector('#hd .af[data-k=\"fc\"]')]")
        ck('シリーズをかえても フレンドカードだけ のまま',r==[True,True,True],r)
        # チップの × で 外れる → ＋ は カード追加にもどる
        await pg.tap('#hd .af[data-k="fc"]');await pg.wait_for_timeout(300)
        r=await E("[U.f.fc,nFilters(),!document.querySelector('#hd .af[data-k=\"fc\"]'),fabAct()]")
        ck('［フレンドカード ×］で外れる・＋は カード追加',r==[False,0,True,'card'],r)
        # クリア でも外れる
        await E("U.f.fc=true;refresh()");await pg.tap('#fbtn');await pg.wait_for_timeout(300);await pg.tap('#fcl');await pg.wait_for_timeout(200);await pg.tap('#fok');await pg.wait_for_timeout(300)
        ck('しぼる の クリア でも外れる',await E("U.f.fc")==False)
        # お気に入り・マイキャラの＋は これまでどおり
        await pg.tap('#tabs [data-t="fav"]');await pg.wait_for_timeout(300);ck('お気に入りの＋は カード追加',await E("fabAct()")=='card')
        await pg.tap('#tabs [data-t="chara"]');await pg.wait_for_timeout(300);ck('マイキャラの＋は マイキャラに追加',await E("fabAct()")=='chara')
        await pg.tap('#tabs [data-t="tags"]');await pg.wait_for_timeout(300);ck('タグの画面は＋なし',await E("fabAct()")=='' and await E("$('fab').hidden"))
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
