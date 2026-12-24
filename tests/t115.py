# 40a（2026-12-25c）：下のメニュー5つ（Web・コーデ）・検索の ×・マイコーデを つづけて スキャン
import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 36a（2026-12-24c）：マイキャラの一覧は 1タップで 画像＋大きい QR（openScan）・下スワイプで 関連・おすと とじずに 入れかわる。390×844 ほか・タッチあり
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
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")
        await E("""(()=>{const W=(id,coord,chara)=>({id,series:'マイキャラ',name:'テストA',coord,part:'フレコ',chara,link:'',qr:btoa('FC-'+id),created:2});
          const M=(id,coord,part,chara,qr)=>({id,series:'マイコーデ',name:coord+' '+part,coord,part,chara,link:'',qr:btoa(qr),created:4,group:'マイコーデ'});
          S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),W('w1','グミの服','テストA'),W('w2','レモンの服','いのり'),
          M('m4','グミの服','シューズ','テストA','MY-S'),M('m3','グミの服','ボトムス','テストA','MY-B'),M('m2','グミの服','トップス','テストA','MY-T'),M('m1','グミの服','アクセ','テストA','MY-A'),M('n1','ミントの服','トップス','いのり','MY-N')];
          cacheAdded();build();refresh()})()""")
        READ="""(async()=>{const im=$('scq');await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(im,0,0);const q=jsQR(g.getImageData(0,0,c.width,c.height).data,c.width,c.height);return q?String.fromCharCode(...q.binaryData):''})()"""
        NM="shown.map(x=>x.name).sort()"
        B="(s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)})"
        async def go(t):
            await pg.tap(f'#tabs [data-t="{t}"]');await pg.wait_for_timeout(250)
        # ---- 1. タブごとの 中身・検索・＋
        for w in (390,375,320):
            await pg.set_viewport_size({'width':w,'height':780});r=await E("[...document.querySelectorAll('#tabs button')].map(b=>{const x=b.getBoundingClientRect();return [b.textContent.trim(),x.width>=44&&x.height>=44&&b.scrollWidth<=b.clientWidth+1&&x.right<=innerWidth]})")
            ck(f'{w}px：下のメニュー5つ・44px・切れない',[x[0] for x in r]==['お気に入り','図鑑','Web','コーデ','タグ'] and all(x[1] for x in r),r)
        await pg.set_viewport_size({'width':390,'height':844})
        await go('chara');await E("mcGo('mine','');renderMain()");a=await E(NM);await E("mcGo('onegai','');renderMain()");c=await E(NM);ck('Web：Webフレンドコードだけ',a==['グミの服'] and c==['レモンの服'] and await E("shown.every(x=>x._fc)"),[a,c])
        await go('mix');r=await E(NM);ck('コーデ：マイコーデだけ・上の切りかえは ない',r==['グミの服','ミントの服'] and await E("shown.every(x=>x.series==='マイコーデ')&&!$('mcseg')&&!$('seg')"),r)
        await pg.screenshot(path=_os.path.join(TMP,'t115_mix.png'))
        await pg.tap('.chchip[data-k="o:いのり"]');await pg.wait_for_timeout(200);r=[await E(NM),await E("$('fab').getAttribute('aria-label')")];ck('チップで しぼる',r[0]==['ミントの服'],r)
        await pg.tap('#fab');await pg.wait_for_timeout(250);r=await E("[$('sheet').querySelector('h3').textContent,[...document.querySelectorAll('#sheet .bact')].map(b=>b.id)]");ck('＋：えらんだキャラに コーデを作る・画像から',r==['いのりの コーデを追加',['mixb','addqr']],r)
        await E("closeSheet()");await pg.wait_for_timeout(250);await pg.tap('.chchip[data-k="o:いのり"]');await pg.wait_for_timeout(200);ck('もう一度で ぜんぶ',len(await E(NM))==2)
        await pg.fill('#q2','グミ');await pg.wait_for_timeout(200);r=await E(NM);ck('検索は マイコーデだけ',r==['グミの服'] and await E("shown[0].series")=='マイコーデ',r)
        await go('chara');ck('Web の検索は べつ（文字は うつらない）',await E("$('q2').value")=='')
        ck('画面の文字に「フレカ」は ない',await E("!document.body.innerText.includes('フレカ')&&!MANUAL.includes('フレカ')"))
        # ---- 2. 検索の ×（4か所）
        async def clear(name,inp,after):
            box=await E("s=>{const i=document.querySelector(s),b=i.parentNode.querySelector('.sx');return b.hidden}",inp);await pg.tap(inp);await pg.keyboard.type('zzzz');await pg.wait_for_timeout(250);mid=await E(after)
            r=await E("s=>{const i=document.querySelector(s),b=i.parentNode.querySelector('.sx'),r=b.getBoundingClientRect(),q=i.getBoundingClientRect();return [b.hidden,r.width,r.height,r.right<=innerWidth,document.elementFromPoint(r.left+r.width/2,r.top+r.height/2).closest('.sx')===b,document.elementFromPoint(r.left+4,r.top+4).closest('.sx')===b]}",inp)
            h=await pg.query_selector(inp);x=await E("s=>{const r=document.querySelector(s).parentNode.querySelector('.sx').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}",inp);await pg.touchscreen.tap(*x);await pg.wait_for_timeout(250)
            z=await E("s=>{const i=document.querySelector(s);return [i.value,document.activeElement===i,i.parentNode.querySelector('.sx').hidden]}",inp);end=await E(after)
            ck(name+'：空なら出ない・打つと出る（44px）・1タップで 消えて 一覧も もどる・キーボードは そのまま',box and r[0]==False and r[1]>=44 and r[2]>=44 and all(r[3:]) and mid==0 and end>0 and z==['',True,True],[box,r,mid,end,z])
        N="document.querySelectorAll('#list .card').length"
        await E("mcGo('mine','');renderMain()");await clear('Web','#q2',N)
        await go('mix');await pg.fill('#q2','');await clear('コーデ','#q2',N)
        await E("(()=>{const c=COORDS.find(c=>c.series==='おねがいアイプリ');S.items[c.key]={...(S.items[c.key]||{}),fav:true}})()");await go('fav');await clear('お気に入り','#q2',"document.querySelectorAll('#favbox .card').length")
        await go('coords');await E("U.ser='おねがいアイプリ';U.grp='__all';U.f.chara=['いのり'];refresh()");await clear('図鑑','#q',N);ck('× は しぼりこみを のこす',await E("U.f.chara.join()")=='いのり')
        await pg.screenshot(path=_os.path.join(TMP,'t115_dex.png'));await E("clearF(U.f);refresh()")
        await E("openMix({chara:'テストA'})");await pg.wait_for_timeout(500);await clear('コーデを作る','#mpq',"document.querySelectorAll('#mplist .mpi').length")
        await pg.keyboard.type('a');await pg.screenshot(path=_os.path.join(TMP,'t115_board.png'));await E("closeSheet()");await pg.wait_for_timeout(300)
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T115'),x:.5,y:.5,w:.3,h:.3}];openAdd()");await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_selector('#acq',timeout=20000)
        await E("$('acq').scrollIntoView({block:'center'})");await pg.tap('#acq');await pg.keyboard.type('グミ');await pg.wait_for_timeout(250);r=await E("[$('acands').children.length,$('acq').parentNode.querySelector('.sx').hidden]")
        await pg.tap('.sxw:has(#acq) .sx');await pg.wait_for_timeout(200);r2=await E("[$('acq').value,document.activeElement===$('acq'),$('acq').parentNode.querySelector('.sx').hidden]");ck('QR追加の「どのコーデのQR？」にも ×',r[1]==False and r2==['',True,True],[r,r2]);await E("closeSheet()");await pg.wait_for_timeout(300)
        # ---- 3. つづけて スキャン
        await go('mix');i=await E("shown.findIndex(x=>x.name==='グミの服')");await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_timeout(400)
        C="$('runc').textContent.replace(/\\s+/g,' ')"
        r=[await E(C),await E(READ),await E("$('runn').textContent"),await E("document.querySelectorAll('#zoom .holo img').length")];ck('アクセから：1 / 4・QR は 1つだけ・つぎへ トップス',r[0]=='1 / 4 アクセ' and r[1]=='MY-A' and r[2]=='つぎへトップス' and r[3]==1,r)
        for w,h in ((390,844),(375,667),(430,932)):
            await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(200);o,m,n=[await E(B+"('%s')"%s) for s in ('#zoom .holo','#scparts','#runn')]
            bt=await E("[...document.querySelectorAll('#scparts button')].map(b=>{const r=b.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),b.scrollWidth<=b.clientWidth+1]})")
            ck(f'{w}×{h}：QR → パーツ → つぎへ が 1画面・重ならない・44px',o[3]<=m[1] and m[3]<=n[1] and n[3]<=h and n[3]-n[1]>=56 and n[2]-n[0]>=w-60 and o[2]-o[0]>=280 and all(x[0]>=44 and x[1]>=44 and x[2] for x in bt),[o,m,n,bt])
            await pg.screenshot(path=_os.path.join(TMP,f't115_run_{w}.png'))
        await pg.set_viewport_size({'width':390,'height':844});await pg.wait_for_timeout(200)
        got=[]
        for _ in range(3):
            await pg.tap('#runn');await pg.wait_for_timeout(120);got.append(await E(READ))
        r=[await E(C),await E("$('runn').textContent"),await E("document.querySelectorAll('#scparts .done').length")];ck('つぎへ：トップス → ボトムス → シューズ・さいごは さいしょから',got==['MY-T','MY-B','MY-S'] and r==['4 / 4 シューズ','さいしょから',3],[got,r])
        await pg.tap('#runn');await pg.wait_for_timeout(120);ck('さいしょから：1つめ・印も 消える',await E(READ)=='MY-A' and await E("document.querySelectorAll('#scparts .done').length")==0)
        cdp=await ctx.new_cdp_session(pg)
        async def swipe(x0,x1):
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':330,'id':1}]})
            for k in range(1,9): await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+(x1-x0)*k/8,'y':330,'id':1}]});await asyncio.sleep(.016)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_timeout(200)
        await swipe(300,90);x=await E(READ);await swipe(90,300);y=await E(READ);await swipe(90,300);z=await E(READ);ck('左右スワイプで つぎ・まえ・はしでは とまる',[x,y,z]==['MY-T','MY-A','MY-A'],[x,y,z])
        await pg.tap('#scparts [data-q="2"]');await pg.wait_for_timeout(120);ck('パーツを おすと そこへ',await E(READ)=='MY-B' and await E(C)=='3 / 4 ボトムス')
        await pg.tap('#zx');await pg.wait_for_timeout(200);ck('とじると コーデのタブのまま・きれい',await E("U.tab==='mix'&&!$('zoom').classList.contains('open')&&!$('zoom').classList.contains('run')&&!runOn()"))
        i=await E("shown.findIndex(x=>x.name==='ミントの服')");await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_timeout(300);ck('QR が 1つの コーデは QR だけ',await E("!$('runn')&&!!$('scq')") and await E(READ)=='MY-N');await E("closeZoom()")
        await pg.set_viewport_size({'width':844,'height':390});await E("openScan(shown.find(x=>x.name==='グミの服'))");await pg.wait_for_timeout(250);o,n=[await E(B+"('%s')"%s) for s in ('#zoom .holo','#runn')];ck('よこ向きも 1画面',o[3]<=390 and n[3]<=390 and n[2]<=o[0],[o,n]);await pg.screenshot(path=_os.path.join(TMP,'t115_land.png'));await E("closeZoom()")
        # いちばん こむとき：パーツ7つ＋写真・小さい画面
        await E("""(()=>{const k=document.createElement('canvas');k.width=360;k.height=540;const g=k.getContext('2d');g.fillStyle='#9cf';g.fillRect(0,0,360,540);const t=k.toDataURL('image/jpeg');
          S.added=[...S.added,...['アウター','アクセ','アクセ2','ワンピ','トップス','ボトムス','シューズ'].map((p,i)=>({id:'t115z'+i,series:'マイコーデ',name:'ぜんぶ '+p,coord:'ぜんぶ',part:p,chara:'テストA',link:'',qr:btoa('Z'+i),thumb:i?'':t,created:9,group:'マイコーデ'}))];cacheAdded();build();refresh()})()""")
        for w,h in ((375,667),(360,640),(390,844)):
            await pg.set_viewport_size({'width':w,'height':h});await E("openScan(COORDS.find(x=>x.name==='ぜんぶ'))");await pg.wait_for_timeout(250);o,m,n=[await E(B+"('%s')"%s) for s in ('#zoom .holo','#scparts','#runn')]
            bt=await E("[...document.querySelectorAll('#scparts button')].map(b=>{const r=b.getBoundingClientRect();return [b.textContent,Math.round(r.width),Math.round(r.height),b.scrollWidth<=b.clientWidth+1]})")
            ck(f'パーツ7つ {w}×{h}：1画面・重ならない・切れない',len(bt)==7 and o[3]<=m[1] and m[3]<=n[1] and n[3]<=h and o[2]-o[0]>=230 and all(x[1]>=44 and x[2]>=44 and x[3] for x in bt),[o,m,n,bt])
            await pg.screenshot(path=_os.path.join(TMP,f't115_all_{w}.png'))
        await E("closeZoom()")
        # ---- 4. ひらきなおし：コーデで とじたら コーデ／前の版の 'chara' は Web
        await pg.set_viewport_size({'width':390,'height':844})
        ck('さいごの タブを おぼえる',await E("JSON.parse(localStorage.getItem('aipri5-tab')).t")=='mix')
        for t,w in (('mix',['mix','mix']),('chara',['coords','chara'])):
            await E("t=>{ls.set('aipri5-tab',{t,at:Date.now()});bootTab();refresh()}",t);r=await E("[U.tab,document.querySelector('#tabs [aria-current]').dataset.t]");ck(f'前に {t} → {w[1]}',r==w,r)
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
