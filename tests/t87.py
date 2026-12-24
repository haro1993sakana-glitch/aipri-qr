import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 12b（2026-12-11f）：ついか・ごみ箱・QRクリーニング・消す・絵をかえる・シリーズタブ固定・下のメニュー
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
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        TMP=__import__('tempfile').gettempdir()
        # シリーズタブ：6つ・横にスクロールしない
        r=await E("(()=>{const e=$('seg'),l=[...e.querySelectorAll('button')];return [l.map(b=>b.textContent.trim()),e.scrollWidth<=e.clientWidth+1,getComputedStyle(e).overflowX,l.every(b=>b.getBoundingClientRect().right<=innerWidth&&b.scrollWidth<=b.clientWidth+1)]})()")
        ck('シリーズタブは6つでついかが右はし',r[0][-1]=='ついか' and len(r[0])==6,r[0])
        ck('横にスクロールしない',r[1] and r[2]=='hidden' and r[3],r[1:])
        # 下のメニュー
        r=await E("(()=>{const l=[...document.querySelectorAll('#tabs button')];return [l.length,l.map(b=>{const u=b.querySelector('use');return u?u.getAttribute('href'):''}),l.every(b=>b.scrollWidth<=b.clientWidth+1),Math.round($('tabs').getBoundingClientRect().height)]})()")
        ck('下のメニューは5つ（40a Web と コーデ）',r[0]==5,r)
        ck('左から お気に入り・図鑑・Web・コーデ・タグ',r[1]==['#i-heart','#i-book','#i-web','#i-hanger','#i-tag'],r[1])
        ck('ラベルは1行',r[2])
        ck('下のメニューは細い（64px以下）',r[3]<=64,r[3])
        # 自分で入れたもの（写真のままのQR・カードの絵）
        await E("""(async()=>{const im=qrDataUrl('T87HELLO');
          S.added=[...S.added,{id:'t87a',series:'おねがいアイプリ',name:'テストQR',coord:'テストコーデ87',part:'トップス',chara:'',link:'',qr:'IMG:'+im,created:Date.now()},
            {id:'t87b',series:'おねがいアイプリ',name:'テストカード',coord:'テストカード87',part:'カード',chara:'',link:'',qr:btoa('T87CARD'),created:Date.now()-5}];
          window.__toasts=[];const ot=window.toast;window.toast=(m,...a)=>{window.__toasts.push(m);return ot(m,...a)};
          cacheAdded();build();refresh()})()""");await pg.wait_for_timeout(300)
        await pg.click('#seg [data-k="ついか"]');await pg.wait_for_timeout(400)
        r=await E("[shown.map(c=>nameOf(c)),!!$('totrash'),document.querySelectorAll('#list .gh').length]")
        ck('ついかに自分で入れたものが出る',any('テストコーデ87' in x for x in r[0]) and any('テストカード87' in x for x in r[0]),r[0][:6])
        ck('ごみ箱ボタン・見出しなし',r[1] and r[2]==0,r[1:])
        await pg.screenshot(path=_os.path.join(TMP,'t87_mine.png'))
        # QRの大きい画面：クリーニング
        i=await E("shown.findIndex(c=>nameOf(c).includes('テストコーデ87'))")
        await E(f"openView({i})");await pg.wait_for_timeout(300)
        await E("(()=>{const c=shown[cur];openZoom(c,qrs(c).findIndex(x=>x.addId==='t87a'))})()");await pg.wait_for_timeout(300)
        ck('クリーニングと消すがある',await E("!!$('zclean')&&!!$('zdel')"))
        await pg.screenshot(path=_os.path.join(TMP,'t87_zoom.png'))
        await pg.click('#zclean');await pg.wait_for_timeout(4000)
        q=await E("(S.added.find(a=>a.id==='t87a')||{}).qr||''")
        ck('クリーニングで きれいなQRになる',q and not q.startswith('IMG:'),q[:40])
        # 消す → ごみ箱
        await E("(()=>{const c=COORDS.find(c=>qrs(c).some(x=>x.addId==='t87a'));openZoom(c,qrs(c).findIndex(x=>x.addId==='t87a'))})()");await pg.wait_for_timeout(300)
        await pg.click('#zdel');await pg.click('#dy');await pg.wait_for_timeout(400)
        r=await E("[!S.added.some(a=>a.id==='t87a'),S.trashRows.some(a=>a.id==='t87a'),S.trash.t87a>0]")
        ck('消すとごみ箱へ（まだ消さない）',r==[True,True,True],r)
        # カードをごみ箱へ（詳細）
        await E("closeZoom();closeView()")
        await E("U.ser='ついか';refresh()");await pg.wait_for_timeout(300)
        i=await E("shown.findIndex(c=>nameOf(c).includes('テストカード87'))")
        await E(f"openView({i})");await pg.wait_for_timeout(300)
        ck('自分のカードは ごみ箱へ ボタン',await E("!!$('vtrash')"))
        ck('画像の ✎ がある',await E("!!$('vpen')"))
        await pg.screenshot(path=_os.path.join(TMP,'t87_view.png'))
        await pg.click('#vtrash');await pg.click('#dy');await pg.wait_for_timeout(400)
        ck('カードがごみ箱へ',await E("S.trashRows.some(a=>a.id==='t87b')&&!COORDS.some(c=>addedIdsOf([c]).includes('t87b'))"))
        # 公式の絵があるコーデは、絵のすぐ下に
        i=await E("(()=>{U.ser='おねがいアイプリ';refresh();return shown.findIndex(c=>c.img||c.cardImg||c.cardArt)})()")
        await E(f"openView({i})");await pg.wait_for_timeout(300)
        ck('絵の右上に ✎',await E("!!document.querySelector('.cimgw .cimg + #vpen')"))
        await E("closeView()")
        # ごみ箱：もとにもどす・完全に消す
        await E("U.ser='ついか';refresh()");await pg.wait_for_timeout(200)
        await pg.click('#totrash');await pg.wait_for_timeout(300)
        ck('ごみ箱に2こ',await E("document.querySelectorAll('#trashbox .trow').length")==2)
        await pg.screenshot(path=_os.path.join(TMP,'t87_trash.png'))
        await pg.click('#trashbox .trow[data-id="t87b"] .tchk');await pg.click('#tback');await pg.wait_for_timeout(400)
        ck('もとにもどす',await E("S.added.some(a=>a.id==='t87b')&&!S.trashRows.some(a=>a.id==='t87b')&&!('t87b' in S.trash)&&COORDS.some(c=>addedIdsOf([c]).includes('t87b'))"))
        await pg.click('#totrash');await pg.wait_for_timeout(300)
        await pg.click('#trashbox .trow[data-id="t87a"] .tchk');await pg.click('#tpurge');await pg.wait_for_timeout(200);await pg.click('#dy');await pg.wait_for_timeout(1500)
        ck('完全に消す',await E("__toasts.includes('完全に消しました')&&!S.trashRows.some(a=>a.id==='t87a')&&!Object.keys(S.trash).length"),await E("[__toasts,S.trash]"))
        ck('ごみタグは一覧のタグに出ない',await E("!allTags().filter(t=>!sysTag(t)).some(t=>t.startsWith('ごみ:'))"))
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
