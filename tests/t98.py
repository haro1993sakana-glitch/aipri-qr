import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 19a（2026-12-12c）：起動はお気に入り・その上に「きょう使う」（ピン留め・順番・QR を続けて出す）
#  390×844・タッチあり。指は CDP の Input.dispatchTouchEvent（本物に近い）で動かす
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
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        cdp=await ctx.new_cdp_session(pg)
        async def touch(pts,typ='touchStart'):
            await cdp.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y,'id':i+1} for i,(x,y) in enumerate(pts)]})
        async def lift():
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await asyncio.sleep(0.25)
        async def swipe(dx,two=False,y=430):
            x0=195-dx/2
            await touch([(x0,y)])
            if two:await asyncio.sleep(0.03);await touch([(x0,y),(60,700)])
            for k in range(1,9):
                pts=[(x0+dx*k/8,y)]+([(60,700)] if two else [])
                await touch(pts,'touchMove');await asyncio.sleep(0.016)
            await lift();await asyncio.sleep(0.2)
        # ---- 1. はじめて開いた（前の画面のきろくなし）→ お気に入り
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        r=await E("[U.tab,(document.querySelector('#tabs [aria-current=\"page\"]')||{}).dataset?.t,!!document.querySelector('#list .tdnone'),(document.querySelector('#list .tdnone')||{}).textContent||'']")
        ck('起動はお気に入り（下のメニューも お気に入り）',r[0]=='fav' and r[1]=='fav',r)
        ck('0件のときは 1行の案内だけ',r[2] and 'コーデやWebフレンドコードをピン留めできます' in r[3],r)
        h=await E("document.querySelector('#list .tdnone').getBoundingClientRect().height")
        ck('案内は場所をとらない（48px 以下）',h<=48,h)
        await pg.screenshot(path=_os.path.join(TMP,'t98_boot.png'))
        # 1時間をすぎた きろく → お気に入り。1時間以内 → 前の画面（タグ）
        await E("localStorage.setItem('aipri5-tab',JSON.stringify({t:'tags',at:Date.now()-2*3600e3}))");await pg.reload()
        await pg.wait_for_function("COORDS.length>0",timeout=180000);await pg.wait_for_timeout(300)
        ck('前の画面のきろくが古い（1時間より前）→ お気に入り',await E("U.tab")=='fav')
        await E("localStorage.setItem('aipri5-tab',JSON.stringify({t:'tags',at:Date.now()-60e3}))");await pg.reload()
        await pg.wait_for_function("COORDS.length>0",timeout=180000);await pg.wait_for_timeout(300)
        ck('1時間以内に開きなおした → 前の画面（タグ）',await E("U.tab")=='tags')
        await E("localStorage.setItem('aipri5-tab',JSON.stringify({t:'chara',at:Date.now()-60e3}))");await pg.reload()
        await pg.wait_for_function("COORDS.length>0",timeout=180000);await pg.wait_for_timeout(300)
        ck('1時間以内・マイキャラ → マイキャラ',await E("[U.tab,U.ser]")==['coords','マイキャラ'])
        await pg.click('#tabs [data-t="fav"]');await pg.wait_for_timeout(200)
        # ---- 2. コーデ画面のピン（1タップで入れる・外す）
        await E("""(()=>{const t=COORDS.filter(c=>c.series==='ひみつのアイプリ'&&qrs(c).filter(hasQr).length>=2)[0],o=COORDS.filter(c=>c.series==='おねがいアイプリ'&&qrs(c).filter(hasQr).length===1)[0];
          window.__A=t.key;window.__B=o.key;window.__NA=qrs(t).filter(hasQr).length;
          S.added=[...S.added,{id:'t98f',series:'マイキャラ',name:'テスト98',coord:'レモン98のふく',part:'フレコ',chara:'テスト98',link:'',qr:btoa('FC-98'),created:1}];cacheAdded();build();refresh();
          shown=[COORD_BY[t.key]];openView(0)})()""");await pg.wait_for_timeout(400)
        A=await E("__A");B=await E("__B");NA=await E("__NA")
        r=await E("(()=>{const b=$('vtoday');if(!b)return null;const x=b.getBoundingClientRect();return [b.getAttribute('aria-pressed'),Math.round(x.height),Math.round(x.width),x.bottom<=innerHeight||true]})()")
        ck('コーデ画面に［きょう使う］（44px 以上）',r and r[0]=='false' and r[1]>=44 and r[2]>=44,r)
        r=await E(BOX+"($('vtoday'))");f=await E(BOX+"($('vfav'))")
        ck('［きょう使う］と［お気に入り］が重ならない',r and f and apart(r,f),(r,f))
        await E("$('vtoday').scrollIntoView({block:'center'})");await pg.wait_for_timeout(200)
        await pg.tap('#vtoday');await pg.wait_for_timeout(200)
        r=await E("[$('vtoday').getAttribute('aria-pressed'),JSON.parse(localStorage.getItem('aipri5-today'))]")
        ck('1タップで入る（この端末の aipri5-today にキー）',r[0]=='true' and r[1]==[A],r)
        await pg.tap('#vtoday');await pg.wait_for_timeout(200)
        ck('もう1タップで外れる',await E("JSON.parse(localStorage.getItem('aipri5-today'))")==[])
        await pg.tap('#vtoday');await pg.wait_for_timeout(200)
        await E(f"closeView();shown=[COORD_BY['{B}']];openView(0)");await pg.wait_for_timeout(300)
        await E("$('vtoday').scrollIntoView({block:'center'})");await pg.tap('#vtoday');await pg.wait_for_timeout(200)
        await E("closeView()");await pg.wait_for_timeout(200)
        ck('見えないタグ・GAS の記録には入れない',await E(f"!JSON.stringify(st('{A}')).includes('today')&&!(st('{A}').tags||[]).some(t=>/きょう|today/.test(t))"))
        # ---- 3. Webフレンドコードの QR（マイキャラ）にもピン
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(300)
        await E("U.mcSel='__all';renderMain()");await pg.wait_for_timeout(200)
        i=await E("shown.findIndex(x=>x.key==='FC:t98f')")
        await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_timeout(300)
        await pg.tap('#zmore');await pg.wait_for_timeout(200)   # 36a ⋮ の中
        r=await E("(()=>{const b=$('zpin');if(!b)return null;const x=b.getBoundingClientRect();return [$('zoom').classList.contains('open'),b.getAttribute('aria-pressed'),Math.round(x.height),x.right<=innerWidth&&x.left>=0]})()")
        ck('Webフレンドコードの QR に［きょう使う］（44px・画面の中）',r and r[0] and r[1]=='false' and r[2]>=44 and r[3],r)
        await pg.screenshot(path=_os.path.join(TMP,'t98_fcpin.png'))
        await pg.tap('#zpin');await pg.wait_for_timeout(200)
        r=await E("[$('zpin').getAttribute('aria-pressed'),JSON.parse(localStorage.getItem('aipri5-today'))]")
        ck('Webフレンドコードも まぜて入る（FC:…）',r[0]=='true' and r[1]==[A,B,'FC:t98f'],r)
        await E("closeSheet();closeZoom()")
        # ---- 4. お気に入りの上の「きょう使う」
        await pg.click('#tabs [data-t="fav"]');await pg.wait_for_timeout(400)
        r=await E("[[...document.querySelectorAll('#tdbox .tdc')].map(b=>b.dataset.k),[...document.querySelectorAll('#tdbox .tdn')].map(x=>x.textContent),!document.querySelector('#list .tdnone')]")
        ck('お気に入りのいちばん上に、入れた順（1・2・3）',r[0]==[A,B,'FC:t98f'] and r[1]==['1','2','3'] and r[2],r)
        r=await E("""(()=>{const t=document.querySelector('#list .today'),l=$('list').firstElementChild,row=$('tdbox'),cs=[...row.querySelectorAll('.tdc')].map(c=>c.getBoundingClientRect()),hd=document.querySelector('header').getBoundingClientRect(),tr=t.getBoundingClientRect();
          return [l===t,getComputedStyle(row).overflowX,Math.min(...cs.map(c=>c.width)),Math.min(...cs.map(c=>c.height)),tr.top>=hd.bottom-1,tr.left>=0&&tr.right<=innerWidth,cs.every((a,i)=>i==0||cs[i-1].right<=a.left+0.5)]})()""")
        ck('よこにスクロールする欄・タイルは 44px 以上・ヘッダーの下・はみ出さない・重ならない',r[0] and r[1]=='auto' and r[2]>=44 and r[3]>=44 and r[4] and r[5] and r[6],r)
        r=await E(BOX+"(document.querySelector('#list .today'))");f=await E(BOX+"(document.querySelector('#list .favbar'))")
        ck('「きょう使う」と お気に入りの見出しが重ならない',apart(r,f),(r,f))
        await pg.screenshot(path=_os.path.join(TMP,'t98_today.png'))
        # ---- 5. タップ → QR だけの拡大・上に「1 / N」・［前へ］［つぎへ］・スワイプ
        N=NA+1+1
        await pg.tap('#tdbox .tdc[data-k="'+A+'"]');await pg.wait_for_timeout(300)
        CNT="(document.querySelector('#zoom .tzc')||{}).textContent||''"
        r=await E(f"[$('zoom').classList.contains('open'),{CNT},!document.querySelector('#zoom .zseg'),!$('zdel'),$('zp').disabled,!!document.querySelector('#zoom .holo .in img')]")
        ck(f'1まいめ：拡大・「1 / {N}」・QRだけ（カードで見る・ごみ箱なし）・［前へ］はおせない',r[0] and f'1 / {N}' in r[1] and r[2] and r[3] and r[4] and r[5],r)
        pad=await E("(()=>{const e=document.querySelector('#zoom .holo .in');const s=getComputedStyle(e);return [parseFloat(s.paddingLeft)/e.getBoundingClientRect().width,e.getBoundingClientRect().width,e.getBoundingClientRect().height]})()")
        ck('白い板の余白は 9%・正方形（ふだんの QR 拡大と同じ）',abs(pad[0]-0.09)<0.005 and abs(pad[1]-pad[2])<1,pad)
        L=await E("""(()=>{const q=s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
          return {c:q('#zoom .tzc'),zl:q('#zoom .zl'),h:q('#zoom .holo'),zng:q('#zoom .zng'),zs:q('#zoom .tzs'),bt:[...document.querySelectorAll('#zoom .tzs button')].map(b=>{const r=b.getBoundingClientRect();return [r.width,r.height,r.left,r.right,r.bottom]})}})()""")
        ok=all(L[k] for k in ['c','zl','h','zs']) and apart(L['c'],L['zl']) and apart(L['zl'],L['h']) and apart(L['h'],L['zs']) and (not L['zng'] or apart(L['zng'],L['zs']))
        ok=ok and all(w>=44 and hh>=44 and l>=0 and rr<=390 and bb<=844 for w,hh,l,rr,bb in L['bt'])
        ck('数・名前・QR・ボタンが重ならず 画面に入る（ボタン 44px 以上）',ok,L)
        r=await E("(()=>{const t=$('toast');if(!t.classList.contains('show'))return 'hidden';const a=t.getBoundingClientRect(),z=document.querySelector('#zoom .tzs').getBoundingClientRect();return a.bottom<=z.top||a.top>=z.bottom})()")
        ck('お知らせが［前へ］［とじる］［つぎへ］に かさならない',r in ('hidden',True),r)
        await pg.screenshot(path=_os.path.join(TMP,'t98_zoom1.png'))
        await pg.tap('#zn');await pg.wait_for_timeout(250)
        ck('［つぎへ］→ 2まいめ',f'2 / {N}' in await E(CNT),await E(CNT))
        await swipe(-160);await pg.wait_for_timeout(250)
        ck('左へスワイプ → 3まいめ',f'3 / {N}' in await E(CNT),await E(CNT))
        await swipe(160);await pg.wait_for_timeout(250)
        ck('右へスワイプ → 2まいめ',f'2 / {N}' in await E(CNT),await E(CNT))
        await swipe(-160,two=True);await pg.wait_for_timeout(250)
        ck('2本指で よこに動かしても うつらない',f'2 / {N}' in await E(CNT),await E(CNT))
        await swipe(-30);await pg.wait_for_timeout(250)
        ck('すこし動かしただけでは うつらない',f'2 / {N}' in await E(CNT),await E(CNT))
        for _ in range(N):
            if await E("$('zn').disabled"):break
            await pg.tap('#zn');await pg.wait_for_timeout(150)
        r=await E(f"[{CNT},$('zoom').classList.contains('svmode'),$('zn').disabled,!document.querySelector('#zoom #zpin'),!document.querySelector('#zoom #zed'),!document.querySelector('#zoom .rel')]")
        ck(f'さいご＝Webフレンドコード（{N} / {N}・QRだけ・つぎへ はおせない）',f'{N} / {N}' in r[0] and r[1] and r[2] and r[3] and r[4] and r[5],r)
        await E("toast('t98てすと',3000)");await swipe(-160);await pg.wait_for_timeout(250)
        r=await E(f"[{CNT},(()=>{{const t=$('toast');if(!t.classList.contains('show'))return true;const a=t.getBoundingClientRect(),z=document.querySelector('#zoom .tzs').getBoundingClientRect();return a.bottom<=z.top||a.top>=z.bottom}})()]")
        ck('さいごで さらに左スワイプ → そのまま（お知らせは ボタンに かさならない）',f'{N} / {N}' in r[0] and r[1],r)
        pad=await E("(()=>{const e=document.querySelector('#zoom .holo .in');return parseFloat(getComputedStyle(e).paddingLeft)/e.getBoundingClientRect().width})()")
        ck('Webフレンドコードの QR も 白 9%',abs(pad-0.09)<0.005,pad)
        L=await E("[...document.querySelectorAll('#zoom .tzs button,#zoom .tzc,#zoom .holo')].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})")
        ck('Webフレンドコードでも 画面に入る・重ならない',all(x[0]>=0 and x[2]<=390 and x[3]<=844 for x in L) and apart(L[-1],L[0]) ,L)
        await pg.screenshot(path=_os.path.join(TMP,'t98_zoomfc.png'))
        await swipe(160);await pg.wait_for_timeout(250)
        ck('Webフレンドコードから 右スワイプで もどる（ふつうの QR に）',f'{N-1} / {N}' in await E(CNT) and not await E("$('zoom').classList.contains('svmode')"),await E(CNT))
        await pg.tap('#zx');await pg.wait_for_timeout(200)
        ck('とじる → おわり（TZ なし・tz の印なし）',await E("!$('zoom').classList.contains('open')&&TZ===null&&!$('zoom').classList.contains('tz')"))
        # ふつうのコーデ画面の QR 拡大は いままでどおり（まえ／つぎ・数は そのコーデの中）
        await E(f"shown=[COORD_BY['{A}']];openView(0)");await pg.wait_for_timeout(300)
        await E("document.querySelector('#view [data-z]').click()");await pg.wait_for_timeout(200)
        r=await E("[!document.querySelector('#zoom .tzc'),($('zn')||{}).textContent,document.querySelector('#zoom .zl').textContent]")
        ck('コーデ画面からの拡大は いままでどおり',r[0] and 'つぎ' in r[1] and f'1 / {NA}' in r[2],r)
        await E("closeZoom();closeView()");await pg.wait_for_timeout(200)
        # ---- 6. 長おし → ならべかえ（ドラッグ）。2本指のときは入らない
        c=await E("(()=>{const r=document.querySelector('#tdbox .tdc').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
        await touch([c]);await asyncio.sleep(0.05);await touch([c,(200,700)]);await asyncio.sleep(0.8);await lift()
        ck('2本指のときは 長おしでも ならべかえに入らない',await E("U.reorder===''||!U.reorder"))
        await touch([c]);await asyncio.sleep(0.8);await lift();await pg.wait_for_timeout(200)
        r=await E("[U.reorder,$('tdbox').classList.contains('reorder'),!!document.querySelector('#list [data-reorder=\"today\"]'),!$('zoom').classList.contains('open')]")
        ck('長おし → ならべかえ（拡大は開かない）',r==['today',True,True,True],r)
        r=await E("(()=>{const h=document.querySelector('#list .tdh'),t=h.querySelector('b').getBoundingClientRect(),bs=[...h.querySelectorAll('button')].map(b=>b.getBoundingClientRect());return [Math.round(t.height),bs.map(b=>Math.round(b.height)),bs.every(b=>b.right<=h.getBoundingClientRect().right+0.5),bs.every(b=>b.left>=t.right)]})()")
        ck('ならべかえ中の見出し：「きょう使う」は1行・ボタン 44px・はみ出さない・かさならない',r[0]<=26 and all(x>=44 for x in r[1]) and r[2] and r[3],r)
        await pg.screenshot(path=_os.path.join(TMP,'t98_reorder.png'))
        p1=await E("(()=>{const l=[...document.querySelectorAll('#tdbox .tdc')].map(c=>c.getBoundingClientRect());return [[l[2].left+l[2].width/2,l[2].top+l[2].height/2],[l[0].left+8,l[0].top+l[0].height/2]]})()")
        await pg.mouse.move(*p1[0]);await pg.mouse.down();
        for k in range(1,11):
            await pg.mouse.move(p1[0][0]+(p1[1][0]-p1[0][0])*k/10,p1[0][1]+(p1[1][1]-p1[0][1])*k/10);await asyncio.sleep(0.02)
        await pg.mouse.up();await pg.wait_for_timeout(300)
        r=await E("JSON.parse(localStorage.getItem('aipri5-today'))")
        ck('ドラッグで 順番を入れかえる（3ばんめ → 1ばんめ）',r==['FC:t98f',A,B],r)
        await E("document.querySelector('#list [data-reorder=\"today\"]').click()");await pg.wait_for_timeout(200)
        await pg.tap('#tdbox .tdc[data-k="FC:t98f"]');await pg.wait_for_timeout(300)
        ck('入れかえた順で 1まいめ＝Webフレンドコード',f'1 / {N}' in await E(CNT) and await E("$('zoom').classList.contains('svmode')"),await E(CNT))
        await E("closeZoom()")
        # ---- 7. ぜんぶ外す → もとにもどす
        await E("U.reorder='today';renderMain()");await pg.wait_for_timeout(200)
        await pg.tap('#tdclr');await pg.wait_for_timeout(200)
        r=await E("[JSON.parse(localStorage.getItem('aipri5-today')),!!document.querySelector('#list .tdnone'),U.reorder]")
        ck('ぜんぶ外す → 1行の案内にもどる',r[0]==[] and r[1] and not r[2],r)
        await E("document.querySelector('#toast .tact').click()");await pg.wait_for_timeout(200)
        ck('もとにもどす',await E("JSON.parse(localStorage.getItem('aipri5-today'))")==['FC:t98f',A,B])
        # さがしているときは 欄を出さない。ピンチは よこの数（お気に入りの一覧）
        await E("U.qs.fav='zzz';renderMain()");ck('さがし中は「きょう使う」を出さない',await E("!document.querySelector('#list .today')"));await E("U.qs.fav='';renderMain()")
        # 消えたコーデのキーは出さない（きろくは のこす）
        await E(f"localStorage.setItem('aipri5-today',JSON.stringify(['NOPE-1','{A}']));renderMain()")
        ck('ないキーは 出さない',await E("[...document.querySelectorAll('#tdbox .tdc')].map(b=>b.dataset.k)")==[A])
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
