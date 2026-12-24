import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 26a（2026-12-12j）：「コーデを作る」を 全身たて並びボードに
#  上＝ボード（スクロールしない。［×］キャラ［リセット］［保存］・アクセ → トップス／ボトムス（ワンピは 大きい1つ）→ シューズ、アウター左・アクセ2右）
#  下＝パーツ棚（部位チップ・さがす・［QRありだけ］・絵の一覧・ピンチで列）。1タップで ボードへ・もう一度で 外す。ワンピ ⇔ トップス・ボトムス
#  保存 → そのマイコーデの コーデ画面（キャラ名・パーツごとの QR を 全身の順で）。［きせかえで組み直す］で 上書き／別名で保存
#  390×844・タッチあり
import asyncio,json,re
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
SETUP="""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
  {id:'t105s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-105'),created:1}];
  S.trash={};S.trashRows=[];cacheAdded();build();refresh()})()"""
BOX="(e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"
SLOTS="[...document.querySelectorAll('#mxcv .mixs')].map(b=>b.dataset.p+(b.classList.contains('has')?'+':'')+(b.classList.contains('on')?'*':''))"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'chara',at:Date.now()}));localStorage.setItem('aipri5-mcsel','c:テストA');localStorage.removeItem('aipri5-mixcols')")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")
        # テストの モックの addQr は 'u'+時刻（同じ ミリ秒だと 同じ ID）。本物の GAS は 時刻＋乱数なので、ここでも ID を ちがうものに
        await E("""(()=>{const R=google.script.run;let n=0;
          const wrap=(ok,ng)=>new Proxy({},{get:(t,k)=>k==='withSuccessHandler'?f=>wrap(f,ng):k==='withFailureHandler'?f=>wrap(ok,f):(...a)=>{let r=R;
            if(k==='addQr'&&window.__failAt&&++window.__addN===window.__failAt){window.__failAt=0;setTimeout(()=>ng&&ng(new Error('テストの失敗')),30);return}
            if(ok)r=r.withSuccessHandler(k==='addQr'&&!(a[0]&&a[0].id)?v=>ok(v+'x'+(++n)):ok);if(ng)r=r.withFailureHandler(ng);return r[k](...a)}});
          google.script.run=wrap(null,null)})()""")
        await E(SETUP);await pg.wait_for_timeout(300)
        await pg.tap('#tabs [data-t="chara"]');await pg.wait_for_timeout(400)
        await E("U.mcGrp='mine';ls.set('aipri5-mcgrp','mine');U.mcSel='';ls.set('aipri5-mcsel','');renderMain()");await pg.wait_for_timeout(250)   # 31a ［マイキャラ］のタブ
        await pg.tap('.chchip[data-k="c:テストA"]');await pg.wait_for_timeout(400)
        async def pinch(cx,cy,a,c,steps=8):
            pts=lambda d:[{'x':cx-d/2,'y':cy,'id':1},{'x':cx+d/2,'y':cy,'id':2}]
            cdp=await ctx.new_cdp_session(pg)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(a)})
            for k in range(1,steps+1):
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(a+(c-a)*k/steps)});await pg.wait_for_timeout(16)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_timeout(450)
        # ---- 1. 入口：マイキャラ（テストA）の ＋ → コーデを作る → テストA が はじめから
        ck('マイキャラ テストA の画面',await E("U.mcSel")=='c:テストA')
        await pg.tap('#tabs [data-t="mix"]');await pg.wait_for_timeout(300);await E("MIX_WHO='テストA'")   # 40a 入口は コーデのタブの ＋（チップで えらんだ キャラ）
        await pg.tap('#fab');await pg.wait_for_timeout(300)
        await pg.tap('#mixb');await pg.wait_for_timeout(500)
        r=await E("[!!document.querySelector('#sheet>.mxb'),$('mxch').querySelector('b').textContent,$('mxok').disabled,$('mxrs').disabled]")
        ck('ボードが開く・キャラは テストA・保存／リセットは まだ押せない',r==[True,'テストA',True,True],r)
        r=await E(SLOTS)
        ck('スロット：アクセ・アクセ2・トップス（えらび中）・ボトムス・シューズ（ワンピは まだ出ない・アウターは 図鑑に ないので 出さない）',r==['アクセ','アクセ2','トップス*','ボトムス','シューズ'],r)
        lay=await E("""(()=>{const B="""+BOX+""";const s=$('sheet'),cv=$('mxcv'),sh=document.querySelector('.mxshelf'),l=$('mplist');
          const pos=p=>B(document.querySelector('#mxcv .mixs[data-p="'+p+'"]'));
          return {sheet:B(s),cv:B(cv),shelf:B(sh),list:B(l),scroll:s.scrollHeight<=s.clientHeight+1,over:document.documentElement.scrollWidth<=innerWidth&&s.scrollWidth<=s.clientWidth+1,
          acc:pos('アクセ'),top:pos('トップス'),bot:pos('ボトムス'),sho:pos('シューズ'),out:pos('アウター'),acc2:pos('アクセ2'),
          btn:['mxc','mxch','mxrs','mxok','mxqr','mpq'].map(i=>Math.round($(i).getBoundingClientRect().height)).concat([...document.querySelectorAll('.mxt')].map(b=>Math.round(b.getBoundingClientRect().height))),noout:$('mxcv').classList.contains('noout')&&!document.querySelector('.mxt[data-p=\"アウター\"]'),tabs:[...document.querySelectorAll('.mxt')].map(b=>b.textContent),
          cols:getComputedStyle(l).gridTemplateColumns.split(' ').length,n:l.querySelectorAll('.mpi').length,qrb:[...l.querySelectorAll('.mpi')].every(b=>b.querySelector('.qrb')),ph:$('mpq').placeholder}})()""")
        ck('ほぼ全画面（上から 20px 以内）',lay['sheet'][1]<=20 and lay['sheet'][3]>=843,lay['sheet'])
        ck('シートは スクロールしない・よこに はみ出さない',lay['scroll'] and lay['over'])
        ck('上＝ボード・下＝パーツ棚（かさならない）',lay['cv'][3]<=lay['shelf'][1],[lay['cv'],lay['shelf']])
        ck('全身の順：アクセ → トップス → ボトムス → シューズ（たて）',lay['acc'][3]<=lay['top'][1] and lay['top'][3]<=lay['bot'][1] and lay['bot'][3]<=lay['sho'][1],[lay['acc'],lay['top'],lay['bot'],lay['sho']])
        ck('アウターの アイテムが ない → アウターの枠・チップは 出さない',lay['noout'] and lay['out'] is None)
        ck('アクセ2は アクセの右に 小さく・トップスは はばいっぱい',lay['acc2'][0]>=lay['acc'][2] and (lay['acc2'][2]-lay['acc2'][0])<(lay['acc'][2]-lay['acc'][0]) and (lay['top'][2]-lay['top'][0])>=(lay['cv'][2]-lay['cv'][0])*.95,[lay['acc'],lay['acc2'],lay['top'],lay['cv']])
        ck('ヘッダー・部位チップ・さがす・QRありだけ は 44px 以上',all(h>=44 for h in lay['btn']),lay['btn'])
        ck('部位チップ 6つ（全身の上から）',lay['tabs']==['アクセ','ワンピ','トップス','ボトムス','シューズ','アクセ2'],lay['tabs'])
        ck('パーツ棚：トップス・3列・はじめは 60こ・QRの印',lay['cols']==3 and lay['n']==60 and lay['qrb'] and lay['ph'].startswith('トップスを さがす'),[lay['cols'],lay['n'],lay['ph']])
        ck('パーツ棚の一覧は 200px 以上',lay['list'][3]-lay['list'][1]>=200,round(lay['list'][3]-lay['list'][1]))
        await pg.screenshot(path=_os.path.join(TMP,'t105_board0.png'))
        # ---- 2. 1タップで ボードへ・もう一度で 外す
        t0=await E("document.querySelector('#mplist .mpi').getAttribute('aria-label')")
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(250)
        r=await E("[document.querySelector('#mxcv .mixs[data-p=\"トップス\"]').classList.contains('has'),!!document.querySelector('#mxcv .mixs[data-p=\"トップス\"] .mixa img'),document.querySelector('#mplist .mpi').classList.contains('on'),$('mxok').disabled,document.querySelector('.mxt[data-p=\"トップス\"]').classList.contains('has')]")
        ck('タップで すぐ トップスに入る（絵・えらんだ印・保存できる・チップに印）',r==[True,True,True,False,True],r)
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(250)
        ck('もう一度 タップで 外す',await E("[document.querySelector('#mxcv .mixs[data-p=\"トップス\"]').classList.contains('has'),$('mxok').disabled]")==[False,True])
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(200)
        # スロットを タップ → 下の棚が その部位に
        await pg.tap('#mxcv .mixs[data-p="ボトムス"]');await pg.wait_for_timeout(350)
        r=await E("["+SLOTS+",document.querySelector('.mxt.on').textContent,$('mpq').placeholder,$('mplist').scrollTop]")
        ck('スロットを タップ → ボトムスの棚（チップも そろう）',r[0][3]=='ボトムス*' and r[1]=='ボトムス' and r[2].startswith('ボトムスを さがす'),r)
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(200)
        # ---- 3. ワンピ ⇔ トップス・ボトムス
        await pg.tap('.mxt[data-p="ワンピ"]');await pg.wait_for_timeout(350)
        r=await E("["+SLOTS+",(document.querySelector('#mxcv .mixs[data-p=\"ワンピ\"] em')||{}).textContent||'']")
        ck('ワンピを えらぶと 大きい ワンピ枠が1つ（トップス・ボトムスの かわり）',r[0]==['アクセ','アクセ2','ワンピ*','シューズ'] and '入れかわります' in r[1],r)
        g=await E("(()=>{const w=document.querySelector('#mxcv .mixs[data-p=\"ワンピ\"]').getBoundingClientRect(),a=document.querySelector('#mxcv .mixs[data-p=\"アクセ\"]').getBoundingClientRect();return [w.height,a.height]})()")
        ck('ワンピ枠は 大きい（トップス＋ボトムスの高さ）',g[0]>g[1]*2,g)
        await pg.screenshot(path=_os.path.join(TMP,'t105_onepiece.png'))
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('.mxt[data-p=\"トップス\"]').classList.contains('has'),document.querySelector('.mxt[data-p=\"ボトムス\"]').classList.contains('has'),document.querySelector('.mxt[data-p=\"ワンピ\"]').classList.contains('has'),$('toast').textContent]")
        ck('ワンピを入れると トップス・ボトムスは はずれる（知らせる）',r[:3]==[False,False,True] and 'トップス・ボトムスを はずしました' in r[3],r)
        await pg.tap('#toast .tact');await pg.wait_for_timeout(250)
        r=await E("['トップス','ボトムス','ワンピ'].map(p=>document.querySelector('.mxt[data-p=\"'+p+'\"]').classList.contains('has'))")
        ck('知らせの［もとにもどす］で トップス・ボトムスが もどり ワンピは はずれる',r==[True,True,False],r)
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(300)
        await pg.tap('.mxt[data-p="トップス"]');await pg.wait_for_timeout(300)
        r=await E(SLOTS)
        ck('トップスに もどすと トップス・ボトムスの枠（ワンピは 下がる）',r==['アクセ','アクセ2','トップス*','ボトムス','シューズ'],r)
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(250)
        ck('トップスを入れると ワンピは はずれる',await E("[document.querySelector('.mxt[data-p=\"ワンピ\"]').classList.contains('has'),$('toast').textContent.includes('ワンピを はずしました')]")==[False,True])
        await pg.tap('.mxt[data-p="ボトムス"]');await pg.wait_for_timeout(300);await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(200)
        await pg.tap('.mxt[data-p="シューズ"]');await pg.wait_for_timeout(300);await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(200)
        await pg.tap('.mxt[data-p="アクセ"]');await pg.wait_for_timeout(300);await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(200)
        r=await E(SLOTS)
        ck('4つ えらんだ（アクセ・トップス・ボトムス・シューズ）',r==['アクセ+*','アクセ2','トップス+','ボトムス+','シューズ+'],r)
        # ---- 4. さがす・QRありだけ・ピンチ
        await pg.tap('.mxt[data-p="トップス"]');await pg.wait_for_timeout(300)
        nm=await E("document.querySelectorAll('#mplist .mpi b')[7].textContent")
        await pg.fill('#mpq',nm);await pg.wait_for_timeout(300)
        r=await E("[...document.querySelectorAll('#mplist .mpi b')].map(b=>b.textContent)")
        ck('さがす：名前で しぼる',len(r)>=1 and nm in r and len(r)<60,(nm,len(r)))
        ck('しぼっても えらんだ トップスは ボードに のこる',await E("document.querySelector('#mxcv .mixs[data-p=\"トップス\"]').classList.contains('has')"))
        await pg.fill('#mpq','');await pg.wait_for_timeout(300)
        n1=int(re.search(r'（(\d+)こ）',await E("$('mpq').placeholder")).group(1))
        await pg.tap('#mxqr');await pg.wait_for_timeout(400)
        n2=int(re.search(r'（(\d+)こ）',await E("$('mpq').placeholder")).group(1))
        ck('［QRありだけ］を はずすと QRのないものも出る（ふえる）',await E("$('mxqr').getAttribute('aria-pressed')")=='false' and n2>n1,(n1,n2))
        await pg.tap('#mxqr');await pg.wait_for_timeout(400)
        ck('もどすと QRありだけ',await E("[$('mxqr').getAttribute('aria-pressed'),[...document.querySelectorAll('#mplist .mpi')].every(b=>b.querySelector('.qrb'))]")==['true',True])
        mp="getComputedStyle($('mplist')).gridTemplateColumns.split(' ').length"
        await pinch(195,700,220,90)
        ck('パーツ棚で ピンチ → 4列',await E(mp)==4,await E(mp))
        r=await E(SLOTS)
        ck('ピンチしても ボードは そのまま・えらんだものも そのまま',r==['アクセ+','アクセ2','トップス+*','ボトムス+','シューズ+'],r)
        await pinch(195,700,90,220);ck('ひろげると 3列',await E(mp)==3)
        await E("(()=>{const l=$('mplist');l.scrollTop=l.scrollHeight})()");await pg.wait_for_timeout(500)
        ck('下まで スクロールすると つづきが出る',await E("document.querySelectorAll('#mplist .mpi').length")>60)
        ck('棚を スクロールしても ボードは うごかない',await E("Math.round($('mxcv').getBoundingClientRect().top)")==round(lay['cv'][1]))
        # ---- 5. キャラの切りかえ
        await pg.tap('#mxch');await pg.wait_for_timeout(250)
        r=await E("[...document.querySelectorAll('#mxchars [data-ch]')].map(b=>b.dataset.ch)")
        ck('キャラをえらぶ：キャラなし（先頭）・マイキャラ・公式キャラ',r[0]=='' and 'テストA' in r and 'いのり' in r and r.index('テストA')<r.index('いのり'),r[:6])
        await pg.tap('#mxcv .mixs[data-p="トップス"]');await pg.wait_for_timeout(250)
        ck('キャラの欄は 外を押すと とじる',await E("!$('mxchars')&&$('mxch').getAttribute('aria-expanded')==='false'"))
        await pg.tap('#mxch');await pg.wait_for_timeout(250)
        await pg.tap('#mxchars [data-ch="いのり"]');await pg.wait_for_timeout(250)
        ck('いのりに かわる（えらぶ欄は とじる）',await E("[$('mxch').querySelector('b').textContent,!$('mxchars')]")==['いのり',True])
        await pg.tap('#mxch');await pg.wait_for_timeout(200);await pg.tap('#mxchars [data-ch="テストA"]');await pg.wait_for_timeout(200)
        # ---- 6. リセット → もとにもどす
        await pg.tap('#mxrs');await pg.wait_for_timeout(250)
        ck('リセットで ぜんぶ外れる',await E("[document.querySelectorAll('#mxcv .mixs.has').length,$('mxok').disabled]")==[0,True])
        await pg.tap('#toast .tact');await pg.wait_for_timeout(250)
        ck('［もとにもどす］で もどる',await E("document.querySelectorAll('#mxcv .mixs.has').length")==4)
        await pg.screenshot(path=_os.path.join(TMP,'t105_board4.png'))
        # ---- 7. 保存 → コーデ画面
        await pg.tap('#mxok');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,$('mxn').value,document.querySelector('#sheet .fclock').textContent,[...document.querySelectorAll('#sheet .mxsi small')].map(x=>x.textContent)]")
        ck('保存のシート：名前（はじめは マイコーデN）・キャラ・パーツ（全身の順）',r[0]=='コーデを保存' and re.fullmatch(r'マイコーデ\d+',r[1]) and 'テストA' in r[2] and r[3]==['アクセ','トップス','ボトムス','シューズ'],r)
        await pg.screenshot(path=_os.path.join(TMP,'t105_save.png'))
        await pg.tap('#mxbk');await pg.wait_for_timeout(300)
        ck('［もどる］で ボードに もどる（えらんだまま）',await E("document.querySelectorAll('#mxcv .mixs.has').length")==4)
        await pg.tap('#mxok');await pg.wait_for_timeout(250)
        await pg.fill('#mxn','ボードテスト');await pg.tap('#mxsave')
        await pg.wait_for_function("$('view').classList.contains('open')&&!$('scrim').classList.contains('open')",timeout=30000);await pg.wait_for_timeout(500)
        rows=await E("S.added.filter(a=>a.series==='マイコーデ'&&a.coord==='ボードテスト').map(a=>[a.part,a.chara,!!a.qr])")
        ck('マイコーデの行（パーツごと・キャラ テストA・QRあり）',sorted(x[0] for x in rows)==sorted(['アクセ','トップス','ボトムス','シューズ']) and all(x[1]=='テストA' and x[2] for x in rows),rows)
        v=await E("""(()=>{const B="""+BOX+""";const q=[...document.querySelectorAll('#view .qbox')];return {t:document.querySelector('#view .ctitle span').textContent,ch:($('vmych')||{}).textContent||'',
          lb:q.map(x=>x.querySelector('.lb span').textContent),z:q.every(x=>x.dataset.z!=null),last:q.length?B(q[q.length-1])[3]:9999,chb:B($('vmych')),remix:!!$('vremix'),hint:$('view').innerText.includes('画像の左上から順')}})()""")
        ck('コーデ画面：名前・キャラ（テストA）',v['t']=='ボードテスト' and 'テストA' in v['ch'],(v['t'],v['ch']))
        ck('QR は パーツごと・全身の順（ラベルつき）',v['lb']==['アクセ','トップス','ボトムス','シューズ'],v['lb'])
        ck('キャラと QR が 1画面に 入る（844px）',v['last']<=844 and v['chb'][3]<=844,(v['last'],v['chb']))
        ck('「画像の左上から順」は 出さない（写真がないので）・［きせかえで組み直す］がある',not v['hint'] and v['remix'])
        await pg.screenshot(path=_os.path.join(TMP,'t105_view.png'))
        await pg.tap('#view .qbox >> nth=1');await pg.wait_for_timeout(300)
        ck('QR を タップ → QRだけ 大きく',await E("$('zoom').classList.contains('open')"))
        await E("closeZoom()");await pg.wait_for_timeout(200)
        # ---- 8. 組み直し → 上書き（シューズを外して アクセ2を足す・名前も かえる。♥は のこる）
        k0=await E("U.vkey");await E("setC(COORD_BY[U.vkey],{fav:true})");await pg.wait_for_timeout(200)
        await pg.tap('#vremix');await pg.wait_for_timeout(500)
        r=await E("[$('mxch').querySelector('b').textContent,"+SLOTS+"]")
        ck('組み直し：キャラと パーツが ボードに のる',r[0]=='テストA' and r[1]==['アクセ+','アクセ2','トップス+*','ボトムス+','シューズ+'],r)
        await pg.tap('#mxcv .mixs[data-p="シューズ"]');await pg.wait_for_timeout(300)
        ck('えらんでいた シューズは 棚で えらんだ印',await E("document.querySelector('#mplist .mpi').classList.contains('on')"))
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(200)
        await pg.tap('#mxcv .mixs[data-p="アクセ2"]');await pg.wait_for_timeout(300);await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(250)
        ck('アクセと 同じものは アクセ2に 入れない（知らせる）',await E("[document.querySelector('#mxcv .mixs[data-p=\"アクセ2\"]').classList.contains('has'),$('toast').textContent.includes('もう アクセ に 入っています')]")==[False,True])
        await pg.tap('#mplist .mpi >> nth=1');await pg.wait_for_timeout(200)
        await pg.tap('#mxok');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,$('mxn').value,$('mxsave').textContent,!!$('mxas')]")
        ck('組み直しの保存：名前は そのまま・［上書き保存］［別名で保存］',r==['組み直したコーデを保存','ボードテスト','上書き保存',True],r)
        tr0=await E("(S.trashRows||[]).length")
        await pg.fill('#mxn','ボードテスト2');await pg.wait_for_timeout(100)
        ck('名前を かえると「上書きで 名前が かわる」と出る',await E("$('mxrn').textContent.includes('「ボードテスト」の 名前が かわります')"))
        await pg.tap('#mxsave')
        await pg.wait_for_function("!$('scrim').classList.contains('open')",timeout=30000);await pg.wait_for_timeout(500)
        r=await E("[U.vkey,cstate(COORD_BY[U.vkey]).fav,nameOf(COORD_BY[U.vkey])]")
        ck('名前を かえて 上書き：同じコーデ（キー）のまま・♥は のこる・名前は ボードテスト2',r==[k0,True,'ボードテスト2'],[r,k0])
        ck('外した シューズ（図鑑の QR の コピー）は ごみ箱に 入れない',await E("(S.trashRows||[]).length")==tr0,[tr0,await E("(S.trashRows||[]).length")])
        rows=await E("S.added.filter(a=>a.series==='マイコーデ'&&a.coord==='ボードテスト').map(a=>a.part)")
        ck('上書き：シューズの行は 消え、アクセ2が ふえる（同じ名前のまま）',sorted(rows)==sorted(['アクセ','トップス','ボトムス','アクセ2']),rows)
        v=await E("[document.querySelector('#view .ctitle span').textContent,[...document.querySelectorAll('#view .qbox .lb span')].map(x=>x.textContent)]")
        ck('上書きした コーデ画面（名前・アクセ2は アクセの つぎ＝全身の順）',v[0]=='ボードテスト2' and [x.replace('（2こめ）','2') for x in v[1]][:2]==['アクセ','アクセ2'] and len(v[1])==4,v)
        # ---- 9. 別名で保存（同じ名前は だめ）・公式キャラ（いのり）
        await pg.tap('#vremix');await pg.wait_for_timeout(500)
        await pg.tap('#mxch');await pg.wait_for_timeout(200);await pg.tap('#mxchars [data-ch="いのり"]');await pg.wait_for_timeout(200)
        await pg.tap('#mxok');await pg.wait_for_timeout(300)
        await pg.tap('#mxas');await pg.wait_for_timeout(300)
        ck('別名で保存：同じ名前は「べつの名前に」',await E("$('toast').textContent.includes('べつの名前')&&!!$('mxn')"))
        await pg.fill('#mxn','ボードテスト いのり');await pg.tap('#mxas')
        await pg.wait_for_function("!$('scrim').classList.contains('open')",timeout=30000);await pg.wait_for_timeout(500)
        r=await E("[S.added.filter(a=>a.series==='マイコーデ'&&a.coord==='ボードテスト').length,S.added.filter(a=>a.series==='マイコーデ'&&a.coord==='ボードテスト いのり').map(a=>a.chara),document.querySelector('#view .ctitle span').textContent,$('vmych').textContent.trim(),$('vmych').getAttribute('aria-pressed')]")
        ck('別名：もとは そのまま・新しいほうは いのり',r[0]==4 and len(r[1])==4 and all(x=='いのり' for x in r[1]) and r[2]=='ボードテスト いのり',r)
        ck('公式キャラの マイコーデも キャラ名が出る（マイキャラをえらぶ にならない）',r[3]=='いのり' and r[4]=='true',r[3:])
        await E("closeView()");await pg.wait_for_timeout(300)
        ck('40a いのりで 別名保存 → コーデのタブで 見える',await E("[U.tab,U.mixSel,shown.some(x=>nameOf(x)==='ボードテスト いのり')]")==['mix','',True])
        await E("U.mcSel='c:テストA';renderMain()");await pg.wait_for_timeout(200)
        # 27a マイキャラの コーデの タイルは ⚙️ で 名前を かくしていても 名前を出す
        r=await E("[document.body.classList.contains('notitle'),U.mcSel,[...document.querySelectorAll('#mcbox .card>.nm')].filter(x=>getComputedStyle(x).display!=='none'&&x.getBoundingClientRect().height>8).map(x=>x.textContent)]")
        ck('マイキャラの コーデの タイルに 名前（⚙️ は かくす のまま）',r[0] and r[1]=='c:テストA' and 'ボードテスト2' in r[2],r)
        await pg.screenshot(path=_os.path.join(TMP,'t105_mcnames.png'))
        # ---- 9b. 保存が とちゅうで 失敗 → もう一度 で つづきから（同じ行が 2つに ならない）
        await E("openMix({chara:'テストA'})");await pg.wait_for_timeout(400)
        for p in ['トップス','ボトムス','シューズ']:
            await pg.tap('.mxt[data-p="'+p+'"]');await pg.wait_for_timeout(300);await pg.tap('#mplist .mpi >> nth=2');await pg.wait_for_timeout(200)
        await pg.tap('#mxok');await pg.wait_for_timeout(300);await pg.fill('#mxn','しっぱいテスト')
        await E("window.__addN=0;window.__failAt=2");await pg.tap('#mxsave')
        await pg.wait_for_function("$('toast').textContent.includes('保存できませんでした')&&!!$('mxsave')&&!$('mxsave').disabled",timeout=30000)
        r=await E("[S.added.filter(a=>a.coord==='しっぱいテスト').length,$('mxsave').textContent,!!$('mxas'),$('mxn').value]")
        ck('2こめで 失敗：1行だけ 保存・シートは のこる（保存のまま・別名なし・名前 そのまま）',r==[1,'保存',False,'しっぱいテスト'],r)
        await pg.tap('#mxsave')
        await pg.wait_for_function("$('view').classList.contains('open')&&!$('scrim').classList.contains('open')",timeout=30000);await pg.wait_for_timeout(400)
        r=await E("S.added.filter(a=>a.coord==='しっぱいテスト').map(a=>a.part).sort()")
        ck('もう一度で つづきから：3行（同じ行が 2つに ならない）',r==sorted(['トップス','ボトムス','シューズ']),r)
        await E("closeView()");await pg.wait_for_timeout(300)
        await E("S.added.push({id:'tphoto1',series:'マイコーデ',name:'しゃしんコーデ トップス',coord:'しゃしんコーデ',part:'トップス',chara:'',link:'',qr:'IMG:data:image/png;base64,AAAA',photo:'',thumb:'data:image/png;base64,AAAA',group:'マイコーデ'});build();openRelKey(COORDS.find(c=>c.name==='しゃしんコーデ').key)");await pg.wait_for_timeout(400)
        ck('写真から入れた マイコーデには［組み直す］を 出さない',await E("$('view').classList.contains('open')&&!$('vremix')"))
        await E("closeView()");await pg.wait_for_timeout(300)
        # ---- 10. 作りかけで とじる → 確認
        await E("openMix({chara:''})");await pg.wait_for_timeout(400)
        ck('キャラなしで 開くと「キャラなし」',await E("$('mxch').querySelector('b').textContent")=='キャラなし')
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(200)
        await pg.tap('#mxc');await pg.wait_for_timeout(250)
        ck('作りかけで ×：「すてますか？」',(await E("document.querySelector('#sheet h3').textContent")).startswith('作りかけのコーデを すてますか'))
        await pg.tap('#dn');await pg.wait_for_timeout(300)
        ck('もどる → ボード（えらんだまま）',await E("document.querySelectorAll('#mxcv .mixs.has').length")==1)
        await pg.tap('#mxc');await pg.wait_for_timeout(250);await pg.tap('#dy');await pg.wait_for_timeout(300)
        ck('すてる → とじる（保存しない）',await E("!$('scrim').classList.contains('open')&&!S.added.some(a=>a.series==='マイコーデ'&&/^マイコーデ\\d+$/.test(a.coord))"))
        await E("openMix()");await pg.wait_for_timeout(300);await pg.tap('#mxc');await pg.wait_for_timeout(250)
        ck('なにも えらんでいなければ × で すぐ とじる',await E("!$('scrim').classList.contains('open')"))
        # ---- 11. 小さい iPhone（375×667）
        await pg.set_viewport_size({'width':375,'height':667});await pg.wait_for_timeout(300)
        await E("openMix({chara:'テストA'})");await pg.wait_for_timeout(400)
        r=await E("(()=>{const s=$('sheet'),l=$('mplist').getBoundingClientRect(),k=$('mxok').getBoundingClientRect();return [s.scrollHeight<=s.clientHeight+1,Math.round(l.height),k.top>=0,l.bottom<=innerHeight+1,document.documentElement.scrollWidth<=innerWidth]})()")
        ck('375×667：保存が見える・棚は 120px 以上・はみ出さない',r[0] and r[1]>=120 and r[2] and r[3] and r[4],r)
        await pg.screenshot(path=_os.path.join(TMP,'t105_se.png'))
        await E("closeSheet()")
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
