import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 35a（2026-12-24b）：Webフレンドコードは おすと QR・画像だけの行は 保存画像から QR を読む・画像をかえたら QR も・コーデ名の候補・同じ衣装のフレンドコード。390×844・タッチあり
import base64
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
        FCP="[...document.querySelectorAll('#mcbox .card')].map(c=>[shown[+c.dataset.i].name,!!c.querySelector('.fcb')])"
        # ---- 1. 画像だけの行を おす → 保存画像（よこ420px）から QR を読んで おぼえる（ほんものの 読みとり）
        real=[]
        for f in ('yu.png','yz.png'):
            d='data:image/png;base64,'+base64.b64encode(open(FIX+'/fc/'+f,'rb').read()).decode()
            r=await E("""async d=>{const im=new Image();im.src=d;await im.decode();const got=fcQrsOf(await decodeShot(im));const out=[];
              for(const cr of [fcCrop(im,null),got.length===1?fcCrop(im,got[0]):null]){if(!cr)continue;const bx=document.createElement('div');bx.style.cssText='position:fixed;left:0;top:0;width:280px;height:373px;overflow:hidden';bx.innerHTML='<img>';document.body.appendChild(bx);bindCrop(bx,cr);bx.remove();
                const u=cropOut(cr,{w:420,max:42000});const i2=new Image();i2.src=u;await i2.decode();const g=fcQrsOf(await decodeShot(i2));out.push([g.length,g.length===1&&got.some(x=>x.qr===g[0].qr)]);window.__T=window.__T||{};if(g.length===1&&!window.__T.u){window.__T.u=u;window.__T.qr=g[0].qr}}
              return [im.naturalWidth,im.naturalHeight,got.length,out]}""",d)
            real.append([f,r])
        print('INFO 保存画像からの 読みとり',real)
        ok=await E("!!(window.__T&&window.__T.u)")
        ck('保存する大きさ（420px）の 画像からも QR が読める',ok,real)
        await E("""(()=>{const u=window.__T.u,W=(id,coord,chara,o)=>({id,series:'マイキャラ',name:'テストA',coord,part:'フレコ',chara,link:'',qr:'',thumb:'',created:2,...o});
          S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
          {id:'t9s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-109'),created:1},
          W('t9a','グミの服','いのり',{thumb:u}),W('t9b','グミの服コーデ','テストA',{qr:btoa('FC-B9')}),W('t9c','ぐみの　ふく','みつき',{qr:btoa('FC-C9')}),W('t9d',' グミの 服 ','みつき',{qr:btoa('FC-D9')}),W('t9e','','いのり',{qr:btoa('FC-E9')}),
          {id:'t9m',series:'マイコーデ',name:'グミの服 トップス',coord:'グミの服',part:'トップス',chara:'テストA',link:'',qr:btoa('MY-9'),created:4,group:'マイコーデ'}];
          cacheAdded();build();U.tab='coords';U.ser='マイキャラ';mcGo('onegai','o:いのり');refresh();window.__gs=[];const run0=google.script.run,mk=(r,ng)=>new Proxy({},{get:(_,f)=>f==='withSuccessHandler'?h=>mk(r.withSuccessHandler(h),ng):f==='withFailureHandler'?h=>mk(r.withFailureHandler(h),h):(...x)=>{
            if(/^addQr/.test(f)){window.__gs.push([f,x[0].id,!!x[0].thumb,x[0].coord,x[0].chara]);if(window.__fail){setTimeout(()=>ng&&ng(new Error('x')),0);return}}return r[f](...x)}});google.script.run=mk(run0,null)})()""");await pg.wait_for_timeout(300)
        r=dict(map(tuple,await E(FCP)));ck('「QRなし」の印は QR のない行だけ',r=={'グミの服':True,'なまえなし':False},r)
        rt=await E("(()=>{const x=document.querySelector('#mcbox .card .sleeve').getBoundingClientRect();return x.height/x.width})()");ck('カードは たて長 2:3',abs(rt-1.5)<.03,rt)
        await pg.screenshot(path=_os.path.join(TMP,'t109_list.png'))
        i=await E("shown.findIndex(x=>x._fc&&x._fc.id==='t9a')")
        await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_function("!!document.querySelector('#zoom.open .holo')",timeout=60000);await pg.wait_for_timeout(300)
        r=await E("[S.added.find(a=>a.id==='t9a').qr===window.__T.qr,window.__gs]")
        ck('画像だけの行 → おすと QR が出て その行に 保存（画像も いっしょに送る）',r[0] and len(r[1])==1 and r[1][0][1:]==['t9a',True,'グミの服','いのり'],r)
        ck('一覧の「QRなし」が きえる',not dict(map(tuple,await E(FCP)))['グミの服'])
        # ---- 2. 関連：同じ衣装のフレンドコード が先・コーデ名の一致
        r=await E("[...document.querySelectorAll('#zoom .rel')].map(s=>[s.querySelector('b').textContent,[...s.querySelectorAll('.relc')].map(b=>b.dataset.rel)])")
        ck('先頭に「同じ衣装のフレンドコード」：空白・さいごの「コーデ」の ちがいは 同じ・ひらがなの べつ名は 入らない',r[0][0]=='関連キャラ（同じコーデ）' and sorted(r[0][1][:2])==['FC:t9b','FC:t9d'],r)
        ck('36a 同じコーデの マイコーデも 関連キャラに（フレンドコードの あと）',len(r[0][1])==3 and r[0][1][2].startswith('MC:'),r)
        await E("document.querySelector('#zoom .relfc').scrollIntoView({block:'end'})");await pg.screenshot(path=_os.path.join(TMP,'t109_rel.png'))
        await pg.tap('#zoom .relfc [data-rel="FC:t9b"]');await pg.wait_for_timeout(300)
        ck('おすと そのキャラの QR',await E("$('zoom').dataset.fc==='t9b'&&!!document.querySelector('#zoom .holo')"));await E("closeZoom()")
        # コーデの くわしい画面にも
        await E("(()=>{const c=COORDS.find(c=>c.series==='マイコーデ'&&c.name==='グミの服');shown=[c];openView(0)})()");await pg.wait_for_timeout(300)
        ck('コーデ画面にも「同じ衣装のフレンドコード」3人',await E("document.querySelectorAll('#view .relfc .relc').length")==3);await E("closeView()")
        await E("(()=>{const c=fcCoords().length;window.__n=relSectionHtml(fcPseudo(S.added.find(a=>a.id==='t9e'),null))})()")
        ck('コーデ名が 空なら 同じ衣装は 出さない',await E("!window.__n.includes('同じコーデ')"))
        # ---- 3. まちがった QR を おぼえない（アイテムの QR・セーブデータ・2つ以上・保存に失敗）
        await E("window.__d=window.decodeAllPlus;window.__gs=[]")
        async def tryq(js,fid):
            await E("([id])=>{S.added=[...S.added.filter(a=>a.id!==id),{id,series:'マイキャラ',name:'テストA',coord:id,part:'フレコ',chara:'いのり',link:'',qr:'',thumb:window.__T.u,created:9}];build();refresh()}",[fid])
            await E("window.decodeAllPlus=async()=>"+js);await E(f"openRelKey('FC:{fid}')");await pg.wait_for_timeout(500)
            r=await E(f"[!!document.querySelector('#zoom .holo'),S.added.find(a=>a.id==='{fid}').qr,($('fczst')||{{}}).textContent]");await E("closeZoom()");return r
        Q="{qr:%s,x:.5,y:.5,w:.2,h:.2}"
        r=await tryq('['+Q%"btoa(String.fromCharCode(...Array(40).fill(200)))"+']','t9x1');ck('アイテムの QR（バイナリ）は 使わない',r[0]==False and r[1]=='' and 'まだありません' in r[2],r)
        r=await tryq('['+Q%"btoa('SAVE-109')"+']','t9x2');ck('セーブデータの QR は 使わない',r[0]==False and r[1]=='',r)
        r=await tryq('['+Q%"btoa('AA')"+','+Q%"btoa('BB')"+']','t9x3');ck('2つ以上は きめない',r[0]==False and r[1]=='',r)
        ck('どれも 保存していない',await E("window.__gs.length")==0)
        await E("window.__fail=true");r=await tryq('['+Q%"btoa('OK-9')"+']','t9x4');ck('保存に 失敗しても QR は 出る・つぎに また 読む',r[0]==True and await E("window.__gs.length>0&&!FC_TRIED.has(fcTryKey(S.added.find(a=>a.id==='t9x4')))"),r);await E("window.__fail=false")
        # ---- 4. なおす：画像をかえたら QR も・読めなければ きく・やめたら もとのまま
        async def edit(js):
            await E("closeSheet()");await E("window.decodeAllPlus=async()=>"+js);await E("editFc(null,S.added.find(a=>a.id==='t9b'),'',false)");await pg.wait_for_timeout(200)
            await pg.set_input_files('#fcp3' if await E("!!$('fcp3')") else '#fcp2',FIX+'/mycoord.jpg');await pg.wait_for_function("$('fcqrst')&&!$('fcqrst').textContent.includes('しらべて')",timeout=60000)
        QS="document.querySelector('#sheet .fcqr img')&&document.querySelector('#sheet .fcqr img').src===charaQrUrl(btoa('%s'))"
        await edit('['+Q%"btoa('NEW-9')"+']');await pg.click('#fccc');await pg.wait_for_timeout(200)
        ck('切りぬきを やめたら 前の QR のまま',await E(QS%'FC-B9') and await E("!document.querySelector('#sheet .fcph img')"))
        await edit('['+Q%"btoa('NEW-9')"+']');await pg.click('#fccok');await pg.wait_for_timeout(200);ck('画像をかえたら QR も その画像のもの',await E(QS%'NEW-9'))
        await edit('[]');await pg.click('#fccok');await pg.wait_for_timeout(200)
        r=await E("[!!$('fcokeep'),!!$('fcodrop'),Math.min(...['fcokeep','fcodrop'].map(i=>$(i)?$(i).getBoundingClientRect().height:0))]");ck('読めなければ 前の QR を のこすか きく（44px）',r[0] and r[1] and r[2]>=44,r)
        await pg.screenshot(path=_os.path.join(TMP,'t109_old.png'))
        await pg.click('#fcokeep');await pg.wait_for_timeout(200);ck('のこす',await E(QS%'FC-B9'))
        await pg.click('#fcre');await pg.wait_for_selector('#fccok');await pg.click('#fccok');await pg.wait_for_timeout(200);ck('切りぬきなおしでは もう きかない・QR そのまま',await E("!$('fcokeep')") and await E(QS%'FC-B9'))
        await edit('[]');await pg.click('#fccok');await pg.click('#fcodrop');await pg.wait_for_timeout(200);ck('ちがう → QR なし',await E("!document.querySelector('#sheet .fcqr img')"))
        # 読みおわる前に 保存 → 読みおわってから QR も入る
        await E("closeSheet();window.decodeAllPlus=()=>new Promise(r=>setTimeout(()=>r(["+Q%"btoa('SLOW-9')"+"]),1500));editFc(null,S.added.find(a=>a.id==='t9b'),'',false)");await pg.wait_for_timeout(200)
        await pg.set_input_files('#fcp3',FIX+'/mycoord.jpg');await pg.wait_for_selector('#fccok');await pg.click('#fccok');await pg.click('#fcok')
        await pg.wait_for_function("!$('scrim').classList.contains('open')",timeout=30000);ck('読みとり中に 保存 → QR も いっしょに 保存',await E("S.added.find(a=>a.id==='t9b').qr===btoa('SLOW-9')"))
        # ---- 5. コーデ名の候補・自由入力
        await E("editFc(null,S.added.find(a=>a.id==='t9c'),'',false);window._n=$('fcn')");await pg.wait_for_timeout(200)
        await pg.fill('#fcn','');await pg.tap('#fcn');await pg.keyboard.type('グミ');await pg.wait_for_timeout(300)
        r=await E("[$('fcn')===window._n,document.activeElement===window._n,[...document.querySelectorAll('#fcnc .citem')].map(b=>[b.dataset.n,Math.round(b.getBoundingClientRect().height)])]")
        ck('打つと 候補（入力欄は 作りなおさない・44px 以上・同じ名前は1つ）',r[0] and r[1] and 0<len(r[2])<=8 and all(h>=44 for _,h in r[2]) and len({x for x,_ in r[2]})==len(r[2]),r)
        await pg.screenshot(path=_os.path.join(TMP,'t109_cand.png'))
        nm=r[2][0][0];await pg.tap('#fcnc .citem >> nth=0');ck('おすと 名前が入る・候補は 消える',await E("[$('fcn').value,$('fcnc').innerHTML]")==[nm,''])
        await pg.fill('#fcn','ぜんぶミックスの じゆうな名前');ck('自由な名前は 候補なし',await E("$('fcnc').innerHTML")=='')
        await pg.click('#fcok');await pg.wait_for_function("!$('scrim').classList.contains('open')",timeout=30000)
        ck('自由な名前で 保存・QR は そのまま',await E("(a=>[a.coord,a.qr===btoa('FC-C9')])(S.added.find(a=>a.id==='t9c'))")==['ぜんぶミックスの じゆうな名前',True])
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
