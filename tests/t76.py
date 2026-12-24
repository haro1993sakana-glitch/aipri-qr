import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 2026-12-10 の要望（docs/roadmap_2026-12-10.md）の確認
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
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(4000)  # はじめの読みこみ（pull）が終わるのを待つ
        E=pg.evaluate
        # ⑬⑱ 拡大しない
        ck('viewport 固定',await E("document.querySelector('meta[name=viewport]').content.includes('user-scalable=no')"))
        # ②㉓ 4列
        ck('一覧は4列',await E("getComputedStyle(document.querySelector('#list .grid')).gridTemplateColumns.split(' ').length")==4)
        # ⑭ 下のメニュー
        nav=await E("[...document.querySelectorAll('#tabs button')].map(b=>b.textContent.trim())")
        ck('下のメニュー（14a：＋は右下）',nav==['お気に入り','図鑑','マイキャラ','タグ'],nav)
        ck('わたしのQRタブはない',await E("!SERIES.some(x=>x.key==='ついか')"))
        ck('えらぶのメルカリ・リストは出ない',await E("[...document.querySelectorAll('#pickbar .pacts button')].filter(b=>!b.hidden).map(b=>b.dataset.a).join(',')")=='fav,own,more')
        # ③ すべて
        await E("U.ser='すべて';U.grp='__all';U.q='';refresh()");await pg.wait_for_timeout(300)
        n_all=await E("shown.length");n_sum=await E("COORDS.filter(c=>c.series!=='マイキャラ').length")
        ck('すべてタブ',n_all==n_sum and n_all>100,(n_all,n_sum))
        await E("U.q='マリン';refresh()");sers=await E("[...new Set(shown.map(c=>c.series))]")
        ck('すべてで検索（複数シリーズ）',len(sers)>=1 and await E("shown.length")>0,sers)
        await E("U.q='';U.ser='おねがいアイプリ';refresh()")
        # ⑲㉒ もってる：グレー・枚数なし
        ck('もってないはグレー',await E("!!document.querySelector('#list .card.off')"))
        ck('枚数が出ない',await E("![...document.querySelectorAll('#list .own')].some(x=>/まい/.test(x.textContent))"))
        ck('ならべかえ もってないが先',await E("SORTS.some(x=>x[0]==='notown')"))
        await E("U.sort='notown';refresh()");first=await E("shown.slice(0,3).map(c=>owned(c))");await E("U.sort='';refresh()")
        ck('もってないが先にならぶ',first==[False,False,False],first)
        # ㉑ タグ → 一覧
        await E("(()=>{const c=COORD_BY['OA1-001'];shown=[c];openView(0);setC(c,{tags:[...cstate(c).tags,'テストタグ']})})()");await pg.wait_for_timeout(200)
        await pg.click('#view [data-gotag="テストタグ"]');await pg.wait_for_timeout(400)
        ck('タグから一覧へ',await E("U.ser==='すべて'&&U.f.tag.includes('テストタグ')&&shown.length>=1&&!$('view').classList.contains('open')"))
        await E("U.f.tag=[];refresh()")
        # コーデ画面
        await E("(()=>{const i=shown.findIndex(c=>qrs(c).some(hasQr));openView(i)})()");await pg.wait_for_timeout(500)
        ck('使ったボタンなし',await E("!document.querySelector('#vmark')"))
        rel=await E("(()=>{const c=COORDS.find(c=>c.name==='フレッシュレモンピンク');if(!c)return null;shown=[c];openView(0);return {names:[...document.querySelectorAll('#view .relc span')].map(x=>x.textContent),metas:[...document.querySelectorAll('#view .relc .relm')].map(x=>x.textContent)}})()")
        ck('関連＝色ちがい',rel is not None and len(rel['names'])>0 and all(x.startswith('フレッシュレモン') for x in rel['names']),rel)
        ck('関連にキャラ名などの表示',rel is not None and len(rel['metas'])>0,rel)
        await E("document.querySelector('#view .rel').scrollIntoView()");await pg.screenshot(path='/tmp/t76_rel.png')
        pop=await E("(()=>{const c=COORDS.find(c=>c.name==='ポッピンハートバズリウム');if(!c)return null;const r=relatedOf(c);return {self:r.some(x=>x.key===c.key),names:r.map(x=>x.name)}})()")
        ck('同名・サインが関連に出て自分自身(key)は除外',pop is None or (not pop['self'] and any('ポッピンハートバズリウム' in n for n in pop['names'])),pop)
        same_diff=await E("(()=>{const c=COORDS.find(c=>!MINE_SERS.includes(c.series)&&COORDS.some(x=>x.key!==c.key&&!MINE_SERS.includes(x.series)&&relName(x)===relName(c)&&baseChara(x.chara)!==baseChara(c.chara)));if(!c)return null;shown=[c];openView(0);const r=relatedOf(c);return {ok:r.some(x=>x.key!==c.key&&relName(x)===relName(c)&&baseChara(x.chara)!==baseChara(c.chara)),metas:[...document.querySelectorAll('#view .relc .relm')].map(x=>x.textContent),charas:r.map(x=>x.chara).filter(Boolean)}})()")
        ck('同名・別キャラが関連に出てキャラ名を表示',same_diff is None or (same_diff['ok'] and all(any(ch in m for m in same_diff['metas']) for ch in same_diff['charas'][:1])),same_diff)
        rel2=await E("(()=>{const c=COORDS.find(c=>!MINE_SERS.includes(c.series)&&!famBase(c)&&!COORDS.some(x=>x.key!==c.key&&!MINE_SERS.includes(x.series)&&relName(x)===relName(c)));return c?relatedOf(c).map(x=>x.name):null})()")
        ck('関連のないコーデは関連なし',rel2==[] ,rel2)
        k0=await E("shown[cur].key");await pg.click('#view .relc >> nth=0');await pg.wait_for_timeout(300)
        ck('関連をおすと開く',await E("shown[cur].key")!=k0)
        await E("(()=>{closeView();U.ser='おねがいアイプリ';U.grp='__all';refresh();const i=shown.findIndex(c=>qrs(c).some(hasQr));openView(i)})()");await pg.wait_for_timeout(300)
        await E("(()=>{const i=shown.findIndex(c=>qrs(c).some(hasQr));openView(i)})()");await pg.wait_for_timeout(300)
        # ⑪ 使えない
        await pg.click('#view .qbox[data-z] >> nth=0');await pg.wait_for_timeout(300)
        await pg.click('#zoom [data-ng="商標"]');await pg.wait_for_timeout(200)
        ck('使用不可の透かし（大）',await E("!!document.querySelector('#zoom .ngmark.big')"))
        ck('使えない の記録（ng）',await E("Object.values(cstate(zc).ng).includes('商標')&&!cstate(zc).tags.length"))
        await pg.click('#zx');await pg.wait_for_timeout(200)
        ck('コーデ画面にも透かし',await E("!!document.querySelector('#view .qbox.ng .ngmark')"))
        ck('タグ一覧に NG は出ない',await E("!allTags().filter(t=>!sysTag(t)).some(t=>t.startsWith('NG'))"))
        await E("setNg(shown[cur],qrs(shown[cur]).filter(hasQr)[0],'')");await pg.wait_for_timeout(200)
        ck('使えないを外す',await E("!cstate(shown[cur]).tags.some(t=>t.startsWith('NG'))"))
        # ⑩ アイテムのQR：絵と名前
        it=await E("(()=>{const c=COORDS.find(c=>c.parts.some(x=>hasQr(x)&&hasArt(x)));if(!c)return null;shown=[c];openView(0);const i=qrs(c).findIndex(x=>hasQr(x)&&hasArt(x)&&!c.cardQrs.includes(x));openZoom(c,i);return c.key})()")
        await pg.wait_for_timeout(1500)
        if it: ck('アイテムの絵と名前',await E("!!document.querySelector('#zoom .zitem b')&&!!document.querySelector('#zoom .holo.sm')"),it)
        await E("closeZoom()")
        # ㉕ お気に入り：ジャンルなし・ならべかえ
        await E("closeView()");await E("COORDS.filter(c=>c.series==='おねがいアイプリ').slice(0,3).forEach(c=>setC(c,{fav:true}))");await pg.click('#tabs [data-t="fav"]');await pg.wait_for_timeout(300)
        ck('お気に入りに見出しなし',await E("document.querySelectorAll('#list .gh').length")==0)
        before=await E("shown.map(c=>c.key)")
        await pg.click('[data-reorder="fav"]');await pg.wait_for_timeout(200)
        b2=await pg.locator('#list .card >> nth=2').bounding_box();b0=await pg.locator('#list .card >> nth=0').bounding_box()
        await pg.mouse.move(b2['x']+b2['width']/2,b2['y']+b2['height']/2);await pg.mouse.down()
        for i in range(1,9): await pg.mouse.move(b2['x']+b2['width']/2+(b0['x']-b2['x'])*i/8,b2['y']+b2['height']/2+(b0['y']-b2['y'])*i/8);await pg.wait_for_timeout(20)
        await pg.mouse.up();await pg.wait_for_timeout(300)
        after=await E("shown.map(c=>c.key)")
        ck('お気に入りのならべかえ',after[0]==before[2],(before[:3],after[:3]))
        ck('こまったときの記録へ行ける',await E("!!$('tohelp')"))
        # ⑭ フレンドカード
        await E("U.tab='coords';U.ser='すべて';clearF(U.f);U.f.fc=true;refresh()");await pg.wait_for_timeout(300)   # 20a 図鑑の しぼる「フレンドカードだけ」
        ck('フレンドカードの画面',await E("U.tab==='coords'&&shown.every(isFriendCard)&&(document.querySelectorAll('#list .card').length>0||!!document.querySelector('#list .empty'))"))
        await E("clearF(U.f);refresh()")
        # ⑧⑨ QRをたす：文字読み取りなし・全部の選択肢・えらばなくても保存
        await pg.click('#tabs [data-t="coords"]');await E("window.__calls=[]");await pg.click('#fab');await pg.wait_for_timeout(300)
        ck('＋でQRをたす',await E("!!$('afile')&&$('scrim').classList.contains('open')"))
        ck('画像のまま入れる',await E("!!$('afileimg')"))
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T76-A'),x:.2,y:.3,w:.2,h:.2},{qr:btoa('T76-B'),x:.6,y:.3,w:.2,h:.2}]")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length===2",timeout=20000)
        ck('文字読み取りを呼ばない',await E("!(window.__calls||[]).some(x=>String(x).startsWith('ocr'))"),await E("window.__calls"))
        opts=await E("[...document.querySelectorAll('#sheet .qpick .opts[data-i=\"0\"] .opt')].map(b=>b.dataset.v)")
        ck('パーツは全部の選択肢',all(x in opts for x in ['フルコーデ','アウター','ワンピ','トップス','ボトムス','シューズ','アクセ']),opts)
        ck('えらばなくても保存できる',await E("!$('aok').disabled"))
        await pg.click('#sheet .qpick .opts[data-i="0"] .opt[data-v="アクセ"]');await pg.fill('#sheet [data-sub="0"]','黒');await E("document.querySelector('#sheet [data-sub=\"0\"]').dispatchEvent(new Event('change'))")
        await E("(()=>{const n=Date.now.bind(Date);let k=0;Date.now=()=>n()+(k++)})()")  # テスト用の GAS のまねは Date.now で id を作るので、同じ ms にならないように
        n0=await E("S.added.length");await pg.click('#aok');await pg.wait_for_timeout(1500)
        rows=await E(f"S.added.slice({n0}).map(a=>a.part)")
        ck('アクセ（黒）で保存',rows[:1]==['アクセ（黒）'] and len(rows)==2,rows)
        # ⑫㉔ まとめて消す
        await pg.wait_for_function("(()=>{const a=S.added[S.added.length-1];return !!a&&COORDS.some(c=>qrs(c).some(x=>x.addId===a.id))})()",timeout=60000)
        c=await E("(()=>{const a=S.added[S.added.length-1];const c=COORDS.find(c=>qrs(c).some(x=>x.addId===a.id));shown=[c];cur=0;openView(0);return c&&c.key})()");await pg.wait_for_timeout(300)
        await pg.wait_for_timeout(2500)
        # 14a：えらんで消す はやめた。QR をタップ → ごみ箱へ → 確認 で1つずつ
        ck('えらんで消すはない',await E("!$('vsel')"))
        for k in range(2):
            await E("(()=>{const c=shown[cur];openZoom(c,qrs(c).findIndex(x=>x.addId))})()");await pg.wait_for_timeout(300)
            await pg.click('#zdel');await pg.click('#dy');await pg.wait_for_timeout(800)
        ck('QRをタップして消す（2こ）',await E(f"S.added.length")==n0,await E("S.added.length"))
        await E("closeView()")
        # ⑯ クリーニング
        await E("openAdd({series:'おねがいアイプリ'});window.decodeAllPlus=async im=>[]");await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_selector('#atclean',timeout=20000)
        ck('クリーニングのボタン',True)
        await pg.click('#atclean');await pg.wait_for_timeout(2500);ck('クリーニングしても落ちない',await E("!!$('atclean')||document.querySelectorAll('#sheet .qpick').length>0"))
        await E("closeSheet()")
        # ① マイキャラ：タブ・Webフレンドコード
        await E("window.pull=async()=>{}")   # 行をモックに通さず入れるので、45秒ごとの読みなおしで消えないように（t103 と同じ）
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(300)
        await E("U.mcGrp='mine';ls.set('aipri5-mcgrp','mine');U.mcSel='';ls.set('aipri5-mcsel','');renderMain()");await pg.wait_for_timeout(250)   # 31a ［マイキャラ］のタブ
        if await E("!document.querySelector('.chchip[data-k^=\"c:\"]')"):
            await E("S.added=[...S.added,{id:'t76s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-A'),created:1},{id:'t76t',series:'マイキャラ',name:'テストB',coord:'',part:'フレコ',chara:'',link:'',qr:btoa('FC-B'),created:2}];build();refresh()")
        await pg.wait_for_timeout(300)
        ck('マイキャラのタイル（24a）',await E("document.querySelectorAll('.chchip[data-k^=\"c:\"]').length")>=1)
        await pg.click('#fab');await pg.click('#fcadd');await pg.wait_for_timeout(200)
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T76-FC'),x:.5,y:.5,w:.3,h:.3},{qr:btoa('T76-X'),x:.5,y:.9,w:.1,h:.1}]")
        await pg.set_input_files('#fcp3',FIX+'/mycoord.jpg');await pg.wait_for_function("!!$('fcqrst')&&$('fcqrst').textContent.includes('2こ')",timeout=30000)   # 30a 画像1まい → 切りぬき（QR は うらで読む）
        await pg.click('#fccok');await pg.wait_for_selector('#sheet .fcqp');await pg.click('#sheet .fcqp');   # 30b QR が 2つ → フレンドコードの QR を えらぶ
        await pg.wait_for_function("!!document.querySelector('#sheet .fcqr img')",timeout=30000)   # 読みおわるまで（4つ同時だと おそい）
        await pg.fill('#fcn','グミの服');await pg.click('#fcw .opt >> text=いのり');await pg.click('#fcok')
        try:await pg.wait_for_function("S.added.some(a=>a.qr===btoa('T76-FC'))&&!$('scrim').classList.contains('open')",timeout=30000)
        except Exception as e:print('DEBUG',await E("[$('scrim').classList.contains('open'),(document.querySelector('#sheet h3')||{}).textContent,($('fcok')||{}).textContent,($('fcok')||{}).disabled,(document.querySelector('#toast')||{}).textContent,S.added.filter(a=>a.part==='フレコ').map(a=>[a.coord,a.qr])]"));raise
        await pg.wait_for_timeout(300)   # 4つ同時だと 保存が おそい
        fc=await E("S.added.filter(a=>a.qr===btoa('T76-FC')).map(a=>[a.part,a.coord,a.chara])")
        ck('Webフレンドコードをたす（公式キャラ）',fc==[['フレコ','グミの服','いのり']],fc)
        # 21a 公式キャラ（いのり）に着せたものは、マイキャラではなく 公式キャラ（数つき）。24a タイルに
        await E("U.mcGrp='off';ls.set('aipri5-mcgrp','off');U.mcSel='';ls.set('aipri5-mcsel','');renderMain()");await pg.wait_for_timeout(250)   # 31a ［公式キャラ］のタブ
        oc=await E("(b=>b&&(b.querySelector('small')||{}).textContent)(document.querySelector('.chchip[data-k=\"o:いのり\"]'))")
        ck('公式キャラのタイル（いのり・1）',oc=='1' and await E("!document.querySelector('.chchip[data-k=\"c:いのり\"]')"),oc)
        await pg.click('.chchip[data-k="o:いのり"]');await pg.wait_for_timeout(200)
        ck('いのりのタブにコーデ',await E("[...document.querySelectorAll('#mcbox .card:has(.fcb) .nm')].map(x=>x.textContent)")==['グミの服'])
        await pg.screenshot(path='/tmp/t76_mc.png')
        await pg.click('#mcbox .card:has(.fcb) >> nth=-1');await pg.wait_for_timeout(300)
        ck('30b 画像のある Webフレンドコードは まず 画像だけ',await E("!!document.querySelector('#zoom.open .fczimg.only')&&!document.querySelector('#zoom .holo')"))
        await pg.click('#fczsw');await pg.wait_for_timeout(300)
        ck('QRは1つだけ',await E("document.querySelectorAll('#zoom.open img[alt=QR]').length")==1)
        ck('Webフレンドコードの名前',await E("document.querySelector('#zoom .svzh small').textContent.startsWith('Webフレンドコード')"))
        await pg.screenshot(path='/tmp/t76_chara.png');await E("closeZoom()")
        await pg.click('#tabs [data-t="coords"]');await E("U.ser='おねがいアイプリ';refresh()");await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/t76_list.png')
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
