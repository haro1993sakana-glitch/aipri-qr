import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 30a（2026-12-16a）：使う人の感想 3つ
#  ① 文字を入れる所で iPhone が クレジットカードを すすめる・「あ」と打つと「なあああ」になる
#     → どのコーデのQR？の 検索欄は 候補だけ 入れかえる（入力欄を 作りなおさない）。placeholder に「カード番号」を書かない。文字の欄は ぜんぶ autocomplete="off"
#  ② マイキャラは タブがないと えらびづらい → 第2階層の上に キャラのタブ（30c 1行6つで 折り返す・31a 同じ なかまだけ）
#     31a いちばん上に［すべて｜マイキャラ｜公式キャラ］。下のメニューから来たら すべて
#  ③ Webフレンドコードは 画像1まいで入れたい → 画像をえらぶ → 切りぬき → 画像のまま保存（QR は 同じ画像から うらで読む・読めなくても 保存できる）。
#     おすと 画像＋QR（QR なしなら 画像だけ 大きく）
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
def apart(a,b):return a[2]<=b[0]+0.5 or b[2]<=a[0]+0.5 or a[3]<=b[1]+0.5 or b[3]<=a[1]+0.5
BOX="(e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"
SETUP="""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
  {id:'t107s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-107'),created:1},
  {id:'t107f1',series:'マイキャラ',name:'テストA',coord:'グミの服',part:'フレコ',chara:'いのり',link:'',qr:btoa('FC-I1'),created:2},
  {id:'t107f2',series:'マイキャラ',name:'テストA',coord:'じぶんの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-A1'),created:3},
  {id:'t107f3',series:'マイキャラ',name:'テストA',coord:'Bの服',part:'フレコ',chara:'テストB',link:'',qr:btoa('FC-B1'),created:3},
  {id:'t107m1',series:'マイコーデ',name:'みつきのコーデ トップス',coord:'みつきのコーデ',part:'トップス',chara:'みつき',link:'',qr:btoa('MY-M'),created:4,group:'マイコーデ'}];
  cacheAdded();build();U.tab='coords';U.ser='マイキャラ';U.mcSel='o:いのり';ls.set('aipri5-mcsel','o:いのり');refresh()})()"""
TABS="[...document.querySelectorAll('#mctabs .chtab')].map(b=>[b.dataset.k,b.getAttribute('aria-selected')])"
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
        # ================= ① 入力欄 =================
        await E("openAdd({series:'ひみつのアイプリ'})");await pg.wait_for_timeout(300)
        ck('追加：どのコーデのQR？の 検索欄がある',await E("!!$('acq')"))
        ph=await E("$('acq').placeholder")
        ck('placeholder に「カード番号」を書かない（iPhone がクレジットカードと思う）','カード' not in ph,ph)
        await E("window._acq=$('acq')");await pg.tap('#acq')
        cdp=await ctx.new_cdp_session(pg)
        await cdp.send('Input.imeSetComposition',{'text':'ぐ','selectionStart':1,'selectionEnd':1})
        await pg.wait_for_timeout(150)
        await cdp.send('Input.insertText',{'text':'グミ'})
        await pg.wait_for_timeout(400)
        r=await E("[$('acq')===window._acq,document.activeElement===window._acq,$('acq').value,document.querySelectorAll('#acands .citem').length]")
        ck('日本語で打っても 入力欄は 作りなおさない（変換中の文字が こわれない）・フォーカスのまま',r[0] and r[1],r)
        ck('打った文字は そのまま「グミ」・候補が出る',r[2]=='グミ' and r[3]>0,r)
        await pg.keyboard.type('の');await pg.wait_for_timeout(300)
        ck('つづけて打っても 1文字ずつ ふえるだけ',await E("$('acq').value")=='グミの' and await E("$('acq')===window._acq"))
        await E("$('acq').value='グミ';$('acq').dispatchEvent(new Event('input'))");await pg.wait_for_timeout(200)
        k=await E("document.querySelector('#acands .citem').dataset.id")
        await pg.tap('#acands .citem');await pg.wait_for_timeout(300)
        ck('候補をおすと つながる（前と同じ）',await E("!!$('aunlink')") ,k)
        await E("closeSheet()");await pg.wait_for_timeout(300)
        # 文字の入る欄は ぜんぶ autocomplete="off"（シートを いくつか開いて しらべる）
        bad=[]
        for js in ["openAdd({series:'ひみつのアイプリ'})","openAdd({series:'マイコーデ',chara:''})","editFc(null,null,'',false)","openCharaEdit(null)"]:
            await E(js);await pg.wait_for_timeout(300)
            bad+=await E("[...document.querySelectorAll('#sheet input')].filter(i=>!['file','range','checkbox','url'].includes(i.type)&&!i.readOnly&&i.getAttribute('autocomplete')!=='off').map(i=>i.id||i.className)")
            bad+=await E("[...document.querySelectorAll('#sheet input')].filter(i=>/カード番号|カードの名前/.test(i.placeholder||'')).map(i=>'ph:'+i.id)")
            await E("closeSheet()");await pg.wait_for_timeout(250)
        ck('文字の入る欄は ぜんぶ autocomplete="off"・カードの言葉なし',not bad,bad)
        # ================= ② キャラのタブ =================
        await E(SETUP);await pg.wait_for_timeout(400)
        t=await E(TABS)
        ks=[x[0] for x in t]
        ck('公式キャラの中：タブは 登録のある公式キャラ（いのり・みつき）だけ（未登録・マイキャラ・すべて は出さない）',ks==['o:いのり','o:みつき'],ks)
        ck('えらんでいるのは いのり',[x[0] for x in t if x[1]=='true']==['o:いのり'],t)
        hs=await E("[...document.querySelectorAll('#mctabs .chtab')].map(b=>Math.round(b.getBoundingClientRect().height))")
        ck('タブは 高さ 44px 以上',min(hs)>=44,hs)
        r=[await E(BOX+"($('mctabs'))"),await E(BOX+"(document.querySelector('.mcnav'))"),await E(BOX+"(document.querySelector('.mchead'))")]
        ck('タブは ［‹ キャラ一覧へ］の行と 見出しに 重ならない',apart(r[0],r[1]) and apart(r[0],r[2]),r)
        ck('タブは 画面の よこに おさまる',r[0][0]>=0 and r[0][2]<=390.5,r[0])
        ck('30c よこスクロールしない（ぜんぶ 見える）',await E("$('mctabs').scrollWidth<=$('mctabs').clientWidth+1&&[...document.querySelectorAll('#mctabs .chtab')].every(b=>{const x=b.getBoundingClientRect();return x.left>=0&&x.right<=390.5})"))
        await pg.screenshot(path=_os.path.join(TMP,'t107_tabs.png'))
        await pg.tap('#mctabs .chtab[data-k="o:みつき"]');await pg.wait_for_timeout(400)
        r=await E("[U.mcSel,document.querySelector('.mchead b').textContent]")
        ck('タブをおすと 一覧へ もどらずに みつき へ',r==['o:みつき','みつき'] and not await E("!!document.querySelector('.mctiles')"),r)
        await E("U.mcSel='c:テストA';renderMain()");await pg.wait_for_timeout(300)
        t=await E(TABS);ck('マイキャラの中：タブは マイキャラ（テストA・テストB）だけ',[x[0] for x in t]==['c:テストA','c:テストB'],t)
        await pg.tap('#mctabs .chtab[data-k="c:テストB"]');await pg.wait_for_timeout(300)
        ck('テストB へ',await E("U.mcSel")=='c:テストB')
        sb=await E(BOX+"(document.querySelector('#mctabs [aria-selected=\"true\"]'))")
        ck('えらんだタブは 見えるところに',sb and sb[0]>=0 and sb[2]<=390.5,sb)
        r=await E("$('mcback').textContent.trim()");ck('もどるは［‹ マイキャラの一覧へ］',r=='マイキャラの一覧へ',r)
        # ---- 31a いちばん上の［すべて｜マイキャラ｜公式キャラ］
        await pg.tap('#mcback');await pg.wait_for_timeout(300)
        r=await E("[U.mcSel,[...document.querySelectorAll('#mcseg [role=tab]')].map(b=>[b.textContent,b.getAttribute('aria-selected')]),[...document.querySelectorAll('.mct')].map(b=>b.dataset.k)]")
        ck('もどると マイキャラの タイル（タブは マイキャラ）',r[0]=='' and r[1]==[['すべて','false'],['マイキャラ','true'],['公式キャラ','false']] and r[2]==['c:テストA','c:テストB'],r)
        hs=await E("[...document.querySelectorAll('#mcseg button')].map(b=>{const x=b.getBoundingClientRect();return [Math.round(x.height),x.left>=0&&x.right<=390.5]})")
        ck('3つのタブは 44px 以上・画面に入る',all(h[0]>=44 and h[1] for h in hs),hs)
        await pg.screenshot(path=_os.path.join(TMP,'t107_seg_mine.png'))
        await pg.tap('#mcseg [data-g="off"]');await pg.wait_for_timeout(300)
        r=await E("[U.mcSel,[...document.querySelectorAll('.mcsh')].map(h=>h.firstChild.textContent),document.querySelectorAll('.mctiles').length,!!document.querySelector('.mct[data-k=\"c:テストA\"]')]")
        ck('公式キャラ：登録のある → 未登録 の じゅん（マイキャラは出さない）',r[0]=='' and r[1]==['登録のある公式キャラ','未登録の公式キャラ'] and r[2]==2 and not r[3],r)
        await pg.tap('#mcseg [data-g="all"]');await pg.wait_for_timeout(300)
        r=await E("[U.mcSel,document.querySelector('.mchead b').textContent,!!document.querySelector('#mcbox .grid'),!$('mctabs'),!$('mcback'),shown.length]")
        ck('すべて：Webフレンドコード・マイコーデを 図鑑のように ぜんぶ（キャラのタブ・もどる は出さない）',r[:5]==['__all','すべて',True,True,True] and r[5]==4,r)
        await pg.screenshot(path=_os.path.join(TMP,'t107_seg_all.png'))
        await pg.tap('#mcseg [data-g="off"]');await pg.wait_for_timeout(300)
        await pg.tap('#tabs [data-t="chara"]');await pg.wait_for_timeout(400)
        ck('下のメニューの マイキャラ → すべて',await E("U.mcSel")=='__all' and await E("document.querySelector('#mcseg [aria-selected=\"true\"]').dataset.g")=='all')
        await E("U.mcSel='o:いのり';renderMain()");await pg.wait_for_timeout(300)
        await E("U.reorder='mc';renderMain()");await pg.wait_for_timeout(200)
        ck('ならべかえ中は タブを出さない',await E("!$('mctabs')"))
        await E("U.reorder='';renderMain()");await pg.wait_for_timeout(200)
        await pg.fill('#q2','グミ');await pg.wait_for_timeout(300)
        ck('さがし中は タブを出さない',await E("!$('mctabs')"))
        await pg.fill('#q2','');await pg.wait_for_timeout(300)
        await E("U.mcSel='';U.mcGrp='mine';renderMain()");await pg.wait_for_timeout(200)
        ck('第1階層（タイル）には タブを出さない',await E("!$('mctabs')&&!!document.querySelector('.mctiles')"))
        # ================= ③ Webフレンドコードを 画像1まいで =================
        await pg.tap('.mct[data-k="c:テストA"]');await pg.wait_for_timeout(300)
        await E("window.decodeAllPlus=async im=>[]")   # QR が 読めない 画像
        await pg.click('#fab');await pg.wait_for_timeout(250)
        sm=await E("$('fcadd').textContent")
        ck('＋のメニュー：Webフレンドコードは「画像のまま入れる」','画像' in sm,sm)
        await pg.click('#fcadd');await pg.wait_for_timeout(300)
        r=await E("[!!$('fcp3'),!$('fcf'),$('fcok').disabled,document.querySelector('#sheet h3').textContent]")
        ck('はじめは［Webフレンドコードの画像をえらぶ］1つ（QR のスクショは べつに えらばない）・保存は まだ おせない',r[0] and r[1] and r[2],r)
        bh=await E("Math.round(document.querySelector('#sheet .wide.pick').getBoundingClientRect().height)")
        ck('画像をえらぶボタンは 44px 以上',bh>=44,bh)
        await pg.set_input_files('#fcp3',FIX+'/mycoord.jpg')
        await pg.wait_for_function("!!$('fccrop')",timeout=20000)
        await pg.wait_for_function("$('fcqrst')&&$('fcqrst').textContent.includes('画像のまま')",timeout=30000)
        cb=await E(BOX+"($('fccrop'))")
        ck('切りぬきの わくは たて長（3:4）・画面に入る',cb and abs((cb[3]-cb[1])/(cb[2]-cb[0])-4/3)<0.02 and cb[0]>=0 and cb[2]<=390,cb)
        ck('QR が 読めなくても「画像のまま入れます」',await E("$('fcqrst').textContent.includes('画像のまま')"))
        r=[await E(BOX+"($('fccc'))"),await E(BOX+"($('fccok'))")]
        ck('［やめる］［この画像にする］は 44px 以上・画面に入る',all(x[3]-x[1]>=44 and x[3]<=844 for x in r),r)
        await pg.screenshot(path=_os.path.join(TMP,'t107_crop.png'))
        # ドラッグで うごく（1本指）
        x0=await E("$('fccrop').querySelector('img').style.transform")
        await E("""(()=>{const b=$('fccrop'),r=b.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;
          const ev=(t,x,y)=>b.dispatchEvent(new PointerEvent(t,{pointerId:7,clientX:x,clientY:y,bubbles:true,pointerType:'touch'}));
          ev('pointerdown',cx,cy);ev('pointermove',cx+40,cy+40);ev('pointerup',cx+40,cy+40)})()""")
        x1=await E("$('fccrop').querySelector('img').style.transform")
        ck('切りぬき：ドラッグで 位置が かわる',x0!=x1,[x0,x1])
        await pg.click('#fccok');await pg.wait_for_timeout(300)
        r=await E("[!!document.querySelector('#sheet .fcph img'),$('fcok').disabled,document.querySelector('#sheet .fcqr').textContent,!!$('fcf'),!!$('fcre')]")
        ck('切りぬいた画像が入る・QR なしでも 保存できる',r[0] and not r[1] and 'QRなし' in r[2],r)
        ck('あとから［QRだけ べつの画像から］［切りぬきなおす］も できる',r[3] and r[4],r)
        await pg.fill('#fcn','がぞうの服');await pg.click('#fcok')
        await pg.wait_for_function("S.added.some(a=>a.coord==='がぞうの服')&&!$('scrim').classList.contains('open')",timeout=30000);await pg.wait_for_timeout(300)
        a=await E("(a=>[a.part,a.qr,a.chara,a.thumb.length,a.thumb.slice(0,15)])(S.added.find(a=>a.coord==='がぞうの服'))")
        ck('保存：フレコ・QR は空・キャラ テストA・画像は 45000字 未満',a[0]=='フレコ' and a[1]=='' and a[2]=='テストA' and 1000<a[3]<45000 and a[4]=='data:image/jpeg',a)
        i=await E("shown.findIndex(x=>x.name==='がぞうの服')")
        ck('テストA の 一覧に 画像で出る',i>=0 and await E(f"!!document.querySelector('#mcbox .card[data-i=\"{i}\"] img')"),i)
        await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_timeout(400)
        r=await E("[$('zoom').classList.contains('open'),!!document.querySelector('#zoom .fczimg.only'),!document.querySelector('#zoom .holo'),($('zoom').querySelector('.fcznoqr')||{}).textContent]")
        ck('おすと 画像だけ 大きく出る（QR は べつに 出さない）',r[0] and r[1] and r[2] and not await E("!!$('fczsw')"),r)
        zb=await E(BOX+"(document.querySelector('#zoom .fczimg'))")
        ck('画像は 画面に おさまる',zb and zb[3]<=844 and zb[2]<=390 and zb[3]-zb[1]>200,zb)
        await pg.screenshot(path=_os.path.join(TMP,'t107_imgonly.png'))
        await E("closeZoom()");await pg.wait_for_timeout(200)
        # 30b QR が 1つの画像（フォーチュ など）→ 聞かずに 画像のまま（QR は べつに 保存しない）
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T107-ONE'),x:.5,y:.62,w:.3,h:.18}]")
        await pg.click('#fab');await pg.click('#fcadd');await pg.wait_for_timeout(300)
        await pg.set_input_files('#fcp3',FIX+'/mycoord.jpg')
        await pg.wait_for_function("$('fcqrst')&&$('fcqrst').textContent.includes('画像のまま')",timeout=30000)
        z=await E("$('fczoom').value")
        ck('QR が 1つなら、そのまわり（カード）に 合わせて 切りぬきを はじめる',float(z)>1,z)
        await pg.click('#fccok');await pg.wait_for_timeout(300)
        ck('QR が 1つなら 聞かない・画像だけ',await E("!document.querySelector('#sheet .fcqp')&&!!document.querySelector('#sheet .fcph img')&&document.querySelector('#sheet .fcqr').textContent.includes('QRなし')"))
        await pg.fill('#fcn','ひとつの服');await pg.click('#fcok')
        await pg.wait_for_function("S.added.some(a=>a.coord==='ひとつの服')&&!$('scrim').classList.contains('open')",timeout=30000);await pg.wait_for_timeout(300)
        ck('保存：画像だけ（QR は空）',await E("(a=>a.qr===''&&!!a.thumb)(S.added.find(a=>a.coord==='ひとつの服'))"))
        # 30b QR が いくつも うつった画像（ゆずり など）→「フレンドコードの QR だけ すぐ出せるようにする？」
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T107-A'),x:.3,y:.2,w:.15,h:.12},{qr:btoa('T107-FC'),x:.3,y:.8,w:.2,h:.15},{qr:btoa('T107-C'),x:.7,y:.5,w:.15,h:.12}]")
        await pg.click('#fab');await pg.click('#fcadd');await pg.wait_for_timeout(300)
        await pg.set_input_files('#fcp3',FIX+'/mycoord.jpg')
        await pg.wait_for_function("$('fcqrst')&&$('fcqrst').textContent.includes('3こ')",timeout=30000)
        ck('QR が いくつもあると「このあと きくね」・切りぬきは 動かさない',await E("+$('fczoom').value")==1)
        await pg.click('#fccok');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,!!$('fcano'),document.querySelectorAll('#sheet .fcqp').length,[...document.querySelectorAll('#sheet .fcqp span')].map(s=>s.textContent)]")
        ck('きく：［いいえ（画像だけ）］と、はい → どれ？の 3つ',r[0]=='QRが 3こ うつっています' and r[1] and r[2]==3,r)
        hs=await E("[$('fcano'),...document.querySelectorAll('#sheet .fcqp')].map(b=>{const x=b.getBoundingClientRect();return [Math.round(x.height),x.right<=390.5,x.left>=0]})")
        ck('ボタンは 44px 以上・画面に入る',all(h[0]>=44 and h[1] and h[2] for h in hs),hs)
        await pg.screenshot(path=_os.path.join(TMP,'t107_ask.png'))
        await pg.click('#fcano');await pg.wait_for_timeout(300)
        ck('いいえ → 画像だけ',await E("!document.querySelector('#sheet .fcqp')&&document.querySelector('#sheet .fcqr').textContent.includes('QRなし')"))
        await pg.click('#fcre');await pg.wait_for_selector('#fccok');await pg.click('#fccok');await pg.wait_for_selector('#sheet .fcqp')
        await pg.click('#sheet .fcqp[data-q="2"]');await pg.wait_for_timeout(300)
        ck('切りぬきなおすと また きく → はい：えらんだ QR（いちばん下）',await E("!!document.querySelector('#sheet .fcqr img')"))
        await pg.fill('#fcn','QRつきの服');await pg.click('#fcok')
        await pg.wait_for_function("S.added.some(a=>a.qr===btoa('T107-FC'))&&!$('scrim').classList.contains('open')",timeout=30000);await pg.wait_for_timeout(300)
        a=await E("(a=>[a.coord,!!a.thumb])(S.added.find(a=>a.qr===btoa('T107-FC')))")
        ck('保存：画像＋えらんだ フレンドコードの QR',a==['QRつきの服',True],a)
        i=await E("shown.findIndex(x=>x.name==='QRつきの服')")
        await pg.tap(f'#mcbox .card[data-i="{i}"]');await pg.wait_for_timeout(400)
        r=await E("[!!document.querySelector('#zoom .fczimg.only'),!document.querySelector('#zoom .holo'),($('fczsw')||{}).textContent]")
        ck('おすと まず 画像だけ・下に［フレンドコードの QR だけ出す］',r[0] and r[1] and 'QR' in (r[2] or ''),r)
        sw=await E(BOX+"($('fczsw'))")
        ck('切りかえボタンは 44px 以上・画面に入る（スクロールなし）',sw and sw[3]-sw[1]>=44 and sw[3]<=844,sw)
        await pg.screenshot(path=_os.path.join(TMP,'t107_img.png'))
        await pg.tap('#fczsw');await pg.wait_for_timeout(300)
        r=[await E(BOX+"(document.querySelector('#zoom .holo'))"),await E("!document.querySelector('#zoom .fczimg')"),await E("$('fczsw').textContent")]
        ck('1タップで フレンドコードの QR だけ 大きく',r[0] and r[1] and '画像' in r[2],r)
        ck('QR は スクロールしなくても ぜんぶ見える',r[0] and r[0][3]<=844 and r[0][2]-r[0][0]>=300,r[0])
        await pg.screenshot(path=_os.path.join(TMP,'t107_qr.png'))
        await pg.tap('#fczsw');await pg.wait_for_timeout(300)
        ck('［画像にもどる］',await E("!!document.querySelector('#zoom .fczimg.only')"))
        # なおす：前の 画像の行（QR なし）を ひらくと［QRだけ べつの画像から］
        await E("closeZoom()");await pg.wait_for_timeout(200)
        await E("editFc(null,S.added.find(a=>a.coord==='がぞうの服'),'',false)");await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,!!document.querySelector('#sheet .fcph img'),!!$('fcf'),!$('fcre'),!$('fcok').disabled]")
        ck('なおす：画像が出る・［QRだけ べつの画像から］・保存できる',r[0]=='Webフレンドコードをなおす' and r[1] and r[2] and r[3] and r[4],r)
        await E("closeSheet()")
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
