import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio,json,base64
from playwright.async_api import async_playwright
# セーブカードのスクショは家族の写真なので使わない（15a）。にせもののセーブカード（QR は DUMMYSAVE…）をその場で作り、
# ファイルには書かずにメモリのまま渡す（fixtures に書きこまない・古い画像がのこらない）
DUMMY={}
async def make_dummy(b):
    pg=await b.new_page();await pg.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
    await pg.set_content('<canvas id="c"></canvas>');await pg.add_script_tag(path=LIB+'/qrcode.js')
    for key,text,label in [('save1','DUMMYSAVE01','ももたん'),('save2','DUMMYSAVE02','あいこ')]:
        d=await pg.evaluate("""([t,l])=>{const q=qrcode(0,'M');q.addData(t);q.make();const n=q.getModuleCount(),s=8,W=640,H=960,c=document.getElementById('c');c.width=W;c.height=H;
          const g=c.getContext('2d');g.fillStyle='#FDE7F1';g.fillRect(0,0,W,H);g.fillStyle='#4A2B45';g.font='bold 40px sans-serif';g.fillText('WEBセーブカード（テスト）',40,110);g.fillText(l,40,170);
          const qs=(n+8)*s,x0=(W-qs)/2,y0=300;g.fillStyle='#fff';g.fillRect(x0,y0,qs,qs);g.fillStyle='#000';
          for(let r=0;r<n;r++)for(let k=0;k<n;k++)if(q.isDark(r,k))g.fillRect(x0+(k+4)*s,y0+(r+4)*s,s,s);
          return c.toDataURL('image/png')}""",[text,label])
        DUMMY[key]={'name':key+'.png','mimeType':'image/png','buffer':base64.b64decode(d.split(',')[1])}
    await pg.close()
FY=FIX+'/fc/yu.png';FZ=FIX+'/fc/yz.png'
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
SHOT=[];OK=[]
def ck(name,cond,info=''):
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info)
async def shot(pg,n):
    await pg.wait_for_timeout(250);await pg.screenshot(path=_os.path.join(__import__('tempfile').gettempdir(),f't52_{n}.png'));SHOT.append(n)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);await make_dummy(b);pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);await pg.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        await pg.route('**/*',route)
        await pg.add_init_script(path=FIX+'/gasmock8.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        E=pg.evaluate
        notreading="!document.querySelector('#sheet').textContent.includes('読みとり中')"
        async def put(sel,f):   # f＝ファイルの場所、またはメモリの画像（DUMMY）
            await pg.set_input_files(sel,f if isinstance(f,str) else [f]);await pg.wait_for_timeout(200);await pg.wait_for_function(notreading,timeout=60000);await pg.wait_for_timeout(300)
        async def saved():   # 保存する → シートが閉じるまで待つ（同時に流すと保存がおそい）
            await pg.click('#svsave');await pg.wait_for_function("!$('scrim').classList.contains('open')",timeout=30000);await pg.wait_for_timeout(200)
        slot_ok="k=>!!document.querySelector('#mf_'+k)&&!!document.querySelector('#mf_'+k).closest('.slot.ok')"
        # ---- マイキャラ（下のメニュー）→ 右下の＋ → セーブデータ ----
        await pg.click('#tabs [data-t="chara"]');await shot(pg,'01empty')
        ck('マイキャラの画面',await E("[U.tab,U.ser,document.querySelector('#tabs [aria-current]').dataset.t]")==['coords','マイキャラ','chara'])
        # ももたん：セーブカード＋Webフレンドコード（スクショから読む）
        await pg.click('#fab');await pg.click('#mcacc');await pg.click('#mapnew')
        await put('#mf_save',DUMMY['save1'])
        ck('セーブカードのスクショから QR を読む（15a で直した decodeShot）',await E(f"({slot_ok})('save')"),await E("(document.querySelector('.svmsg')||{}).textContent"))
        await pg.fill('#svname','ももたん')
        await put('#mf_fc',FY)
        ck('Webフレンドコードのスクショから QR を読む',await E(f"({slot_ok})('fc')"),await E("(document.querySelector('.svmsg')||{}).textContent"))
        ck('名前は入れたまま',await pg.input_value('#svname')=='ももたん')
        await shot(pg,'02form')
        ck('Webフレンドコードのカードの絵から、アイコンを作れる（「カードの絵から」）',await E("!!$('svart')"))
        if await E("!!$('svart')"):
            await pg.click('#svart');await shot(pg,'03crop');await pg.click('#svcok')
        await saved()
        # あいこ：Webフレンドコードだけ → あとからセーブカード
        await pg.click('#fab');await pg.click('#mcacc');await pg.click('#mapnew')
        await put('#mf_fc',FZ);await pg.fill('#svname','あいこ');await saved()
        await shot(pg,'04list')
        await pg.click('#fab');await pg.click('#mcacc')
        ck('セーブデータのないキャラには「セーブデータを入れる」',await E("document.querySelectorAll('#sheet [data-sva]').length")==1)
        await pg.click('#sheet [data-sva] >> nth=0');await pg.wait_for_timeout(200)
        await put('#mf_save',DUMMY['save2']);await saved()
        st=await E("myCharas().map(c=>[c.name,!!c.save,!!c.fc,c.rows.length])")
        ck('2人とも セーブカード＋Webフレンドコード',sorted(st)==[['あいこ',True,True,2],['ももたん',True,True,2]],st)
        # 同じQRをべつのキャラに → だめ
        await pg.click('#fab');await pg.click('#mcacc');await pg.click('#mapnew');await put('#mf_fc',FY)
        m=await E("(document.querySelector('.svmsg')||{}).textContent||''");ck('同じQRはべつのキャラに入れられない','もう入っています' in m,m);await pg.click('#svx')
        # QRを出す（Webフレンドコード）：大きいQRを読むと、入れたものと同じ
        await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(200);await pg.click('#mcbox .card:has(.fcb) >> nth=0');await pg.wait_for_timeout(400);await shot(pg,'05zoomfc')
        if await E("!!$('fczsw')"):await pg.click('#fczsw');await pg.wait_for_timeout(300)   # 30b 画像のある Webフレンドコードは まず 画像 → QR に 切りかえ
        res=await E("""(async()=>{const im=document.querySelector('#zoom.open .holo img');await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d');g.drawImage(im,0,0);
          const q=jsQR(g.getImageData(0,0,c.width,c.height).data,c.width,c.height);return {same:!!q&&myCharas().some(ch=>ch.fc&&btoa(String.fromCharCode(...q.binaryData))===ch.fc.qr),n:document.querySelectorAll('#zoom img[alt=QR]').length}})()""")
        ck('Webフレンドコードの大きいQRは読める・QRは1つだけ',res['same'] and res['n']==1,res)
        await pg.click('#zx')
        # 右上のセーブデータ
        await pg.click('#svtop');await pg.wait_for_timeout(300);await shot(pg,'06zoomsave')
        ck('右上の「セーブ」で セーブデータのQR（2人ならえらぶ）',await E("$('zoom').classList.contains('open')||$('scrim').classList.contains('open')"))
        await E("closeZoom&&closeZoom();closeSheet()")
        # なまえをかえる（ほかの行もそろう）・同じ名前はだめ
        await E("U.mcGrp='mine';U.mcSel='';renderMain()");await pg.wait_for_timeout(200);await pg.click('.chchip[data-k="c:あいこ"]');await pg.wait_for_timeout(200);await pg.click('#mced');await pg.fill('#svname','あい');await saved()
        ck('名前をかえても そのキャラの画面のまま（24a）',await E("[U.mcSel,document.querySelector('.mchead b').textContent]")==['c:あい','あい'])
        ck('名前をかえると ほかの行もそろう',sorted(await E("S.added.filter(isCharaRow).map(a=>a.name)"))==['あい','あい','ももたん','ももたん'])
        await pg.click('#mced');await pg.fill('#svname','ももたん');await pg.click('#svsave')
        try:await pg.wait_for_function("!!(document.querySelector('.svmsg')||{}).textContent",timeout=30000)
        except Exception:pass
        m=await E("(document.querySelector('.svmsg')||{}).textContent||''");ck('同じ名前はだめ','ももたん' in m or '同じ' in m,m)
        await pg.fill('#svname','あいこ');await saved()
        # 上のタブ：マイキャラ ⇄ ほかのシリーズ
        await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        await pg.click('#seg [data-k="おねがいアイプリ"]');await pg.wait_for_timeout(300)
        await pg.click('#tabs [data-t="chara"]');await pg.click('#tabs [data-t="coords"]');await pg.wait_for_timeout(300)
        ck('図鑑にもどると 前のシリーズ',await E("U.ser")=='おねがいアイプリ')
        # マイコーデ：右下の＋ → 画像からたす。Webフレンドコードを自動で見つける
        fz=await E("myCharas().find(c=>c.name==='あいこ').fc.qr")
        await pg.click('#tabs [data-t="chara"]');await E("U.mcGrp='mine';ls.set('aipri5-mcgrp','mine');U.mcSel='';ls.set('aipri5-mcsel','');renderMain()");await pg.wait_for_timeout(250);await pg.click('.chchip[data-k="c:あいこ"]');await pg.wait_for_timeout(200)
        await pg.click('#fab');await pg.click('#addqr');await pg.wait_for_timeout(200)
        await E("(fz=>{window.decodeAll=im=>[{qr:btoa('my1'),x:.7,y:.2,w:.2,h:.2},{qr:btoa('my2'),x:.7,y:.5,w:.2,h:.2},{qr:fz,x:.2,y:.8,w:.25,h:.25}]})('%s')"%fz);await E("window.decodeAllPlus=async im=>window.decodeAll(im)")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_function("document.querySelectorAll('.qpick').length===3",timeout=20000)
        auto=await E("[...document.querySelectorAll('.qpick')].map(q=>(q.querySelector('.opt[aria-pressed=true]')||{}).textContent+'|'+((q.querySelector('.who .opt[aria-pressed=true]')||{}).textContent||''))")
        ck('あいこの Webフレンドコードを自動で見つける',any('あいこ' in x for x in auto),auto)
        await shot(pg,'07myadd')
        for i,v in enumerate(['トップス','アウター']):
            await pg.click(f'.qpick >> nth={i} >> .opts[data-i] .opt[data-v="{v}"]')
        await pg.click('#aok')
        try:await pg.wait_for_function("S.added.filter(a=>a.series==='マイコーデ').length>=3",timeout=30000)   # 同時に流すと保存がおそいので、終わるまで待つ
        except Exception:pass
        rows=await E("S.added.filter(a=>a.series==='マイコーデ').map(a=>[a.part,a.chara])")
        ck('マイコーデに入る（キャラはあいこ）',len(rows)>=2 and all(r[1]=='あいこ' for r in rows if r[0] in ('トップス','アウター')),rows)
        # グミ（おねがい）：アウター・フレカ・ほかのキャラのフレカ
        await E("closeView();closeSheet()");await pg.wait_for_timeout(300)   # 保存のあとは、入れたコーデの画面がひらく
        await pg.click('#tabs [data-t="coords"]');await E("U.ser='おねがいアイプリ';refresh()");await pg.wait_for_timeout(200)
        await E("openAdd({coord:COORD_BY['OG3-004']||COORDS.find(c=>c.series==='おねがいアイプリ'&&/グミ/.test(c.group))})")
        await E("window.decodeAll=im=>[0,1,2,3].map(i=>({qr:btoa('gm'+i+Date.now()),x:.2+.2*i,y:.5,w:.15,h:.15}))");await E("window.decodeAllPlus=async im=>window.decodeAll(im)")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_function("document.querySelectorAll('.qpick').length===4",timeout=20000)
        await pg.click('.qpick >> nth=0 >> .opts[data-i] .opt[data-v="アウター"]')
        await pg.click('.qpick >> nth=1 >> .opts[data-i] .opt[data-v="カード"]')
        await pg.click('.qpick >> nth=2 >> .opts[data-i] .opt[data-v="カード"]')
        whos=await E("[...[...document.querySelectorAll('.qpick')][2].querySelectorAll('.who .opt')].map(b=>b.textContent)")
        ck('フレカは だれのものか えらべる',len(whos)>=2,whos)
        await pg.click('.qpick >> nth=2 >> .who .opt[data-v="あおい"]')
        await pg.click('.qpick >> nth=3 >> .opts[data-i] .opt[data-v="シューズ"]')
        await shot(pg,'09gumi')
        await pg.click('#aok')
        try:await pg.wait_for_function("S.added.filter(a=>/^gm/.test(atob(a.qr||'')||'')).length>=4",timeout=30000)
        except Exception:pass
        gp=await E("S.added.filter(a=>/^gm/.test(atob(a.qr||'')||'')).map(a=>a.part)")
        ck('グミのQRが4つ入る',len(gp)==4,gp)
        for _ in range(30):
            await E("(()=>{const c=COORD_BY['OG3-004']||COORDS.find(c=>c.series==='おねがいアイプリ'&&/グミ/.test(c.group));shown=[c];openView(0)})()");await pg.wait_for_timeout(400)
            lb=await E("[...document.querySelectorAll('#view .qbox .lb span')].map(x=>x.textContent)")
            if any('あおい' in x for x in lb):break
            await E("closeView()");await pg.wait_for_timeout(600)
        await shot(pg,'10gumiview')
        ck('コーデ画面にフレカ（あおい）が出る',any('あおい' in x for x in lb),lb)
        # 絵をかえる（コーデ画面の絵の下）
        await pg.click('#vpen');await pg.wait_for_selector('#pmf',state='attached');await pg.set_input_files('#pmf',FIX+'/mycoord.jpg');await pg.wait_for_selector('#pcy');await pg.click('#pcy')
        try:await pg.wait_for_function("(S.added||[]).some(a=>a.part==='絵'&&a.link===shown[cur].key)",timeout=30000)
        except Exception:pass
        ck('絵をかえる',await E("(S.added||[]).some(a=>a.part==='絵'&&a.link===shown[cur].key)"),await E("document.querySelector('.toast')?.textContent||''"))
        await pg.click('#vclose')
        # 使いかた
        await pg.click('#tabs [data-t="fav"]');await pg.click('#tohelp');await E("document.querySelectorAll('.manual details').forEach(d=>d.open=true)");await shot(pg,'13help')
        # 消す
        await pg.click('#tabs [data-t="chara"]');await E("U.mcGrp='mine';ls.set('aipri5-mcgrp','mine');U.mcSel='';ls.set('aipri5-mcsel','');renderMain()");await pg.wait_for_timeout(250);await pg.click('.chchip[data-k="c:あいこ"]')
        await pg.wait_for_function("U.mcSel==='c:あいこ'&&!!$('mced')",timeout=30000);await pg.click('#mced');await pg.click('#svdel');await pg.click('#svy')
        try:await pg.wait_for_function("myCharas().length===1",timeout=60000)
        except Exception:pass
        ck('マイキャラを消す',await E("myCharas().map(c=>c.name)")==['ももたん'],await E("[U.mcSel,myCharas().map(c=>c.name)]"))
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errs',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
