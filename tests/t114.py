import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 39a（2026-12-25b）：コーデ画面も 横に うごかない・公式キャラの順・脇役は その他・1まいずつ キャラえらび（430×932・タッチあり）
import asyncio,json
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if '/__fc/' in u: return await r.fulfill(path=FIX+'/fc/'+u.split('/')[-1])
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
OK=[]
def ck(name,cond,info=''):
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info,flush=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':430,'height':932},device_scale_factor=1,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await E("window.pull=async()=>{}")
        cdp=await ctx.new_cdp_session(pg)
        async def drag(x0,y0,x1,y1,pos):
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y0}]});w=[]
            for i in range(1,13):
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+(x1-x0)*i/12,'y':y0+(y1-y0)*i/12}]});await pg.wait_for_timeout(16);w.append(await E(pos))
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_timeout(300);w.append(await E(pos));return w
        # ---- 1. コーデ画面・拡大・シート：はみ出すものを 入れても 横に うごかない
        WIDE="(()=>{const d=document.createElement('div');d.className='wide';d.style.cssText='width:800px;height:40px;flex:none';$('%s').append(d)})()"
        await E("(()=>{U.tab='coords';U.ser='おねがいアイプリ';serChanged();refresh()})()");await pg.wait_for_timeout(300);await pg.tap('.card >> nth=2');await pg.wait_for_timeout(500);await E(WIDE%'view')
        P=lambda i:"$('%s').scrollLeft"%i
        w=await drag(200,500,150,480,P('view'));ck('コーデ画面：ななめに なぞっても 横に うごかない',await E("$('view').classList.contains('open')") and not any(w),w)
        r=await E("(()=>{const e=[...$('view').querySelectorAll('*')].find(x=>/auto|scroll/.test(getComputedStyle(x).overflowX)&&x.scrollWidth>x.clientWidth+40);if(!e)return null;e.id=e.id||'hsc';e.scrollIntoView({block:'center'});const b=e.getBoundingClientRect();return [e.id,b.top+b.height/2]})()")
        if r: w=await drag(330,r[1],130,r[1],P(r[0]));ck('中の 横に送る らん（関連カードなど）は うごく',w[-1]>50 and await E(P('view'))==0,w[-1])
        else: ck('横に送る らんが ある',False)
        await E("closeView()");await pg.wait_for_timeout(300)
        r=await E("['view','zoom','sheet'].map(i=>{const s=getComputedStyle($(i));return [s.overflowX,s.touchAction]})");ck('拡大・シートも 同じ きまり',all(x==['hidden','pan-y'] for x in r),r)
        # ---- 2. 公式の順・脇役
        await E("""(()=>{const mk=(i,c)=>({id:i,series:'マイキャラ',name:myCharas()[0]?myCharas()[0].name:'テスト',coord:'x',part:'フレコ',chara:c,qr:btoa(i),thumb:'',created:1});S.added=[...S.added,mk('p1','フォーチュ'),mk('p2','フォーチュ'),mk('p3','いのり'),mk('p4','アイナ'),mk('p5','モモカ')];
          COORDS.push(...['アイナ','アイナ','モモカ','モモカ'].map((c,i)=>({...COORDS.find(x=>x.series==='おねがいアイプリ'),key:'T:'+i,chara:c})));learnCharas();U.tab='coords';U.ser='マイキャラ';mcGo('onegai','');refresh()})()""");await pg.wait_for_timeout(300)
        CH="[...document.querySelectorAll('#mcchips [data-k]')].map(b=>b.dataset.k.slice(2))"
        r=await E(CH);ck('おねがい：いつも 公式の順（エマ の つぎ が フォーチュ）・脇役は いない',r==['いのり','あおい','ぐみ','おりびあ','ナナ','エマ','フォーチュ'],r)
        await pg.tap('.mchead small');await pg.wait_for_timeout(100)   # CDP の 指の動きの あとの 1タップめは ブラウザが すてることがある（アプリの touch 処理を ぜんぶ外しても おきる）。なにもない所を 1回
        await pg.tap('#mcseg [data-g="etc"]')
        try: await pg.wait_for_function("document.querySelector('#mcseg [data-g=etc]').getAttribute('aria-selected')==='true'",timeout=10000)   # こんでいると おそいので 時間で またない
        except Exception: pass
        r=await E(CH);ck('その他に アイナ・モモカ',set(r)>={'アイナ','モモカ'},r)
        ck('図鑑の しぼりこみは「そのほか」',await E("[charaKey('アイナ'),charaKey('モモカ')]")==['そのほか']*2)
        # ---- 3. 1まいずつ えらぶ・同じ名前は まとめて
        await E("""async()=>{localStorage.removeItem('aipri5-fcnames');const l=[];for(const f of ['w_tate1.jpg','d_yoko1.jpg','w_yoko1.jpg','d_tate2.jpg'])l.push(new File([await (await fetch('/__fc/'+f)).blob()],f,{type:'image/jpeg'}));openBulk(l,'')}""")
        await pg.wait_for_function("BULK&&BULK.items.length===4&&!BULK.items.some(x=>x.st==='wait')",timeout=90000);ck('まだの 数が ボタンに 出る',await E("$('blok').textContent")=='だれの カードか えらぶ（4まい）')
        await pg.tap('#blok');await pg.wait_for_selector('.blpk');await pg.tap('.blpg [data-w="フォーチュ"]');await pg.wait_for_timeout(100)
        ck('1タップで つぎの カードへ',await E("!!document.querySelector('.blpk')&&BULK.items[0].who==='フォーチュ'&&!BULK.items[1].who"));ck('同じ 名前が 書いてある カードにも つく',await E("[BULK.items[2].who,BULK.items[2].auto]")==['フォーチュ',True])
        await pg.tap('.blpg [data-w="いのり"]');await pg.wait_for_timeout(100);await pg.tap('.blpg [data-w="エマ"]');await pg.wait_for_selector('.blk')
        ck('4まいが 3タップで おわる',await E("[BULK.items.map(x=>x.who).join(),$('blok').textContent]")==['フォーチュ,いのり,フォーチュ,エマ','4まい 入れる'],await E("BULK.items.map(x=>x.who)"))
        await pg.tap('.bli >> nth=1 >> .blwho');await pg.wait_for_selector('.blpk');await pg.tap('#blpn');await pg.fill('#blpi','あたらしい子');await pg.tap('#blpo');await pg.wait_for_selector('.blk');ck('ない 名前は 書ける',await E("BULK.items[1].who")=='あたらしい子')
        r=await E("(()=>{sigLearn(BULK.items[0].sig,'フォーチュ');return [sigName(BULK.items[2].sig),ls.get('aipri5-fcnames',[]).length,sigName(null)]})()");ck('おぼえた 名前を 思い出す',r==['フォーチュ',1,''],r)
        bad=[n for n,o in OK if not o];print('ng',bad);print('errors',errs if not bad else errs+['ng:'+','.join(bad)]);await b.close()
asyncio.run(main())
