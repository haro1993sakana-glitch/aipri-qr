import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 18a（2026-12-12b）：画像・じぶんの QR の ✎ メニュー（大きい絵からは カードごと ごみ箱へ しない）・セーブデータのシートのアイコン
#  マイキャラの見出しの重なり・リストをやめて 下のメニューに「タグ」・マイキャラの上に公式キャラのチップ
# 29a（2026-12-13c）：✎ の きまりを そろえた。絵・QR が ある タイルには いつも 右上に ✎、ない タイルは「＋」。
#  左上の カードの絵の わくは いつも 出す（絵が なければ「＋ 画像」）。まんなかの 着画には ✎ なし。公式の QR の ✎ は「使えない・読めなかった」の 印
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
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info,flush=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=180000)
        E=pg.evaluate
        # ---- リストはもうない・下のメニューは5つ（タグ）
        r=await E("[document.querySelectorAll('nav.bottom button').length,!!document.querySelector('nav.bottom [data-t=\"tags\"]'),!document.querySelector('#pickbar [data-a=\"list\"]'),typeof renderLists,typeof pickLists]")
        ck('下のメニューに「タグ」・リストの処理はない',r[0]==4 and r[1] and r[2] and r[3]=='undefined' and r[4]=='undefined',r)
        r=await E("[...document.querySelectorAll('nav.bottom button')].map(b=>{const x=b.getBoundingClientRect();return [Math.round(x.width),Math.round(x.height),b.scrollWidth<=b.clientWidth+1]})")
        ck('下のメニュー：5つとも 44px 以上・文字が切れない',all(w>=44 and h>=44 and fit for w,h,fit in r),r)
        # ---- タグの一覧 → そのタグのカード
        await E("(()=>{const l=COORDS.filter(c=>c.series==='おねがいアイプリ').slice(0,3);l.forEach(c=>setC(c,{tags:['t97たぐ']}));setC(COORDS.find(c=>c.series==='ひみつのアイプリ'),{tags:['t97たぐ','べつ97']})})()")
        await pg.click('nav.bottom [data-t="tags"]');await pg.wait_for_timeout(300)
        r=await E("[U.tab,[...document.querySelectorAll('#list .tagt')].map(b=>b.textContent),Math.min(...[...document.querySelectorAll('#list .tagt')].map(b=>b.getBoundingClientRect().height))]")
        ck('タグのタブ：つけたタグと数（多い順）・44px',r[0]=='tags' and r[1][:2]==['#t97たぐ4','#べつ971'] and r[2]>=44,r)
        await pg.screenshot(path=_os.path.join(TMP,'t97_tags.png'))
        await pg.click('#list .tagt[data-tt="t97たぐ"]');await pg.wait_for_timeout(400)
        r=await E("[U.tab,U.ser,U.f.tag,shown.length,shown.every(c=>cstate(c).tags.includes('t97たぐ'))]")
        ck('タグをおす → 図鑑の すべて を そのタグでしぼる',r[0]=='coords' and r[1]=='すべて' and r[2]==['t97たぐ'] and r[3]==4 and r[4],r)
        # コーデ画面のタグをおしても同じ
        await E("clearF(U.f);refresh();shown=[COORDS.find(c=>c.series==='ひみつのアイプリ')];openView(0)");await pg.wait_for_timeout(300)
        ck('コーデ画面に「＋リスト」はない',await E("!$('vlist')&&!!$('vfav')"))
        await pg.click('#view [data-gotag="べつ97"]');await pg.wait_for_timeout(400)
        r=await E("[$('view').classList.contains('open'),U.f.tag,shown.length]")
        ck('コーデ画面のタグ → そのタグの一覧',r==[False,['べつ97'],1],r)
        await E("clearF(U.f);refresh()")
        # ---- 画像の ✎：画像変更・画像だけ消す（カードは のこる）
        await E("""(()=>{const c=COORDS.find(c=>c.series==='おねがいアイプリ'&&!picIdOf(c));shown=[c];openView(0);
          S.added=[...S.added,{id:'t97p',series:'',name:nameOf(c),coord:c.name,part:'絵',chara:'',link:c.key,qr:'',photo:'',thumb:qrDataUrl('T97PIC'),group:'',ch:false,created:Date.now()}];cacheAdded();build();refresh()})()""");await pg.wait_for_timeout(400)
        k=await E("shown[cur].key")
        r=await E("(()=>{const p=$('vpen'),w=document.querySelector('#view .cimgw');if(!p||!w)return null;const a=p.getBoundingClientRect(),b=w.getBoundingClientRect();return [Math.round(a.width),Math.round(a.right-b.right),Math.round(a.top-b.top),!document.querySelector('#view .vpicb'),!$('vpicf')]})()")
        ck('画像の右上に ✎（下の「画像変更」ボタンはなし）',r and r[0]>=24 and abs(r[1])<=8 and 0<=r[2]<=8 and r[3] and r[4],r)
        await pg.click('#vpen');await pg.wait_for_timeout(300)
        r=await E("[!!$('pmf'),!!$('pmfx'),($('pmfx')||{}).textContent||'',$('view').classList.contains('open')]")
        ck('✎ → 「画像変更」「画像だけ消す」',r[0] and r[1] and '画像だけ消す' in r[2] and r[3],r)
        await pg.screenshot(path=_os.path.join(TMP,'t97_picmenu.png'))
        await pg.click('#pmfx');await pg.wait_for_timeout(300);await pg.click('#dy');await pg.wait_for_timeout(500)
        r=await E(f"[(S.trashRows||[]).some(a=>a.id==='t97p'),!!COORD_BY['{k}'],!picIdOf(COORD_BY['{k}'])]")
        ck('画像だけ ごみ箱へ・カードはのこる',r==[True,True,True],r)
        # 大きい絵のシート：じぶんのカード（画像だけのカード）でも カードごと ごみ箱へ は出さない
        r=await E("""(()=>{S.added=[...S.added,{id:'t97c',series:'おねがい',name:'カード97',coord:'カード97',part:'カード',chara:'',link:'',qr:'',photo:'',thumb:qrDataUrl('C97'),group:'',ch:false,created:Date.now()}];cacheAdded();build();
          const c=COORDS.find(c=>c.addCard==='t97c');if(!c)return 'none';openBigPic(c,qrDataUrl('X'),true);const t=$('sheet').textContent;
          const r=[!!$('bpf'),!$('bpfx'),!/カードごと|このカードを/.test(t)];closeSheet();return r})()""")
        ck('大きい絵：画像だけのカードでも カードごと消す ボタンはない',r==[True,True,True],r)
        await E("closeView()")
        # ---- じぶんの QR の ✎：QR変更・撮り直し／パーツ名・ラベル編集／このQRを削除（QR をおすと大きく）
        await E("""(()=>{const c=COORDS.find(c=>c.series==='ひみつのアイプリ'&&c.key.indexOf(':')<0&&qrs(c).some(x=>!x.addId&&hasQr(x)));
          S.added=[...S.added,{id:'t97q',series:'ひみつのアイプリ',name:nameOf(c),coord:c.name,part:'トップス',chara:'',link:c.key,qr:btoa('T97QR'),photo:'',thumb:'',group:'',ch:false,created:Date.now()}];cacheAdded();build();refresh();
          shown=[COORD_BY[c.key]];openView(0)})()""");await pg.wait_for_timeout(400)
        r=await E("(()=>{const ps=[...document.querySelectorAll('#view .qpen')],bx=[...document.querySelectorAll('#view .qbox:not(.miss)')];const it=qrs(shown[cur]).filter(hasQr);return [ps.length,bx.length,it.length,ps.every(p=>p.closest('.qbox')),qrs(shown[cur]).some(x=>!x.addId&&hasQr(x))]})()")
        ck('29a：QR が ある タイルには ぜんぶ ✎（公式の QR にも）',r[0]>=2 and r[0]==r[1]==r[2] and r[3] and r[4],r)
        qi=await E("qrs(shown[cur]).findIndex(x=>x.addId==='t97q')")
        await pg.click(f'#view .qbox[data-z="{qi}"] .in');await pg.wait_for_timeout(300)
        ck('QR をおす → 大きく（いつもどおり）',await E("$('zoom').classList.contains('open')&&!$('scrim').classList.contains('open')"))
        await E("closeZoom()");await pg.wait_for_timeout(200)
        await pg.click(f'#view .qpen[data-qe="{qi}"]');await pg.wait_for_timeout(300)
        r=await E("[$('zoom').classList.contains('open'),!!$('qmre'),!!$('qmlb'),!!$('qmdel'),Math.min(...['qmre','qmlb','qmdel','qmc'].map(i=>$(i).getBoundingClientRect().height))]")
        ck('✎ → 3つのメニュー（大きくはならない）・44px 以上',r[0]==False and r[1] and r[2] and r[3] and r[4]>=44,r)
        await pg.screenshot(path=_os.path.join(TMP,'t97_qrmenu.png'))
        await pg.click('#qmlb');await pg.wait_for_timeout(300)
        await pg.click('#qlo .opt[data-v="アクセ"]');await pg.wait_for_timeout(150)
        await pg.fill('#qls','くろ');await pg.click('#qlok');await pg.wait_for_timeout(600)
        r=await E("(S.added.find(a=>a.id==='t97q')||{}).part")
        ck('パーツ名・ラベル編集：ぜんぶのパーツ＋よび名',r=='アクセ（くろ）',r)
        await pg.click(f'#view .qpen[data-qe="{qi}"]');await pg.wait_for_timeout(300)
        await pg.click('#qmre');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3')?.textContent||'',$('scrim').classList.contains('open')]")
        ck('QR変更・撮り直し → QR を入れるシート',r[1] and 'QR変更' in r[0],r)
        await E("closeSheet()");await pg.wait_for_timeout(200)
        await pg.click(f'#view .qpen[data-qe="{qi}"]');await pg.wait_for_timeout(300)
        await pg.click('#qmdel');await pg.wait_for_timeout(300)
        ck('このQRを削除 → 確認',await E("document.querySelector('#sheet h3').textContent.includes('このQRを')"))
        await pg.click('#dy');await pg.wait_for_timeout(500)
        ck('QR がごみ箱へ',await E("(S.trashRows||[]).some(a=>a.id==='t97q')&&!S.added.some(a=>a.id==='t97q')"))
        # 29a 公式の QR の ✎ → 「使えない（商標）」「読めなかった」の 印だけ（消す・かえるは ない）
        qo=await E("qrs(shown[cur]).findIndex(x=>!x.addId&&hasQr(x))")
        await pg.click(f'#view .qpen[data-qe="{qo}"]');await pg.wait_for_timeout(300)
        r=await E("[$('zoom').classList.contains('open'),!!$('qmng'),!$('qmre')&&!$('qmlb')&&!$('qmdel'),($('sheet').querySelector('.qmoff')||{}).textContent||'',Math.min(...[...$('qmng').querySelectorAll('button'),$('qmc')].map(b=>b.getBoundingClientRect().height))]")
        ck('29a：公式の QR の ✎ → 印だけ（消す・かえる・ラベルは ない）・44px 以上',r[0]==False and r[1] and r[2] and '公式' in r[3] and r[4]>=44,r)
        await pg.screenshot(path=_os.path.join(TMP,'t97_offqr.png'))
        await pg.click('#qmng [data-ng="商標"]');await pg.wait_for_timeout(400)
        r=await E(f"[ngOf(shown[cur],qrs(shown[cur])[{qo}]),$('qmng').querySelector('[data-ng=\"商標\"]').getAttribute('aria-pressed'),!!document.querySelector('#view .qbox[data-z=\"{qo}\"].ng-tm')]")
        ck('29a：公式の QR に「使えない（商標）」→ コーデ画面の QR も グレー',r==['商標','true',True],r)
        await pg.click('#qmng [data-ng="商標"]');await pg.wait_for_timeout(300)
        ck('29a：もう一度で 印が はずれる',await E(f"!ngOf(shown[cur],qrs(shown[cur])[{qo}])"))
        await E("closeSheet()");await pg.wait_for_timeout(200)
        await E("closeView()")
        # 29a カードの絵が ない（着画だけ）コーデ：左上に「＋ 画像」・まんなかの 着画に ✎ は ない
        r=await E("""(()=>{const c=COORDS.find(c=>lookPic(c)&&qrs(c).length&&!(c.myPic||c.img||c.cardImg||c.cardArt));if(!c)return 'none';shown=[c];openView(0);
          const a=$('vpen'),b=document.querySelector('#view .bimg');
          return [a&&a.classList.contains('picadd'),!!a&&!!a.closest('.chead .cimgw'),!!b&&!b.querySelector('.pen'),!!b&&!!b.querySelector('img'),Math.round(a.getBoundingClientRect().height)]})()""")
        ck('29a：絵が ない コーデは 左上に「＋ 画像」・まんなかの 着画に ✎ は ない',r!='none' and r[0] and r[1] and r[2] and r[3] and r[4]>=44,r)
        await pg.screenshot(path=_os.path.join(TMP,'t97_nopic.png'))
        await pg.click('#vpen');await pg.wait_for_timeout(300)
        ck('29a：「＋ 画像」→ 画像の メニュー',await E("!!$('pmf')&&$('view').classList.contains('open')"))
        await E("closeSheet()");await pg.wait_for_timeout(200)
        # 29a カードの絵が ある コーデ：✎ は 左上の 絵の 右上だけ（まんなかの 着画には ない）
        r=await E("""(()=>{const c=COORDS.find(c=>lookPic(c)&&qrs(c).length&&(c.img||c.cardImg||c.cardArt));if(!c)return 'none';shown=[c];openView(0);
          const b=document.querySelector('#view .bimg');return [!!document.querySelector('.cimgw .cimg + #vpen'),!!b&&!b.querySelector('.pen'),document.querySelectorAll('#view #vpen').length]})()""")
        ck('29a：絵が ある コーデは 左上の 絵に ✎・まんなかの 着画には ない',r!='none' and r==[True,True,1],r)
        await E("closeView()")
        # ---- マイキャラ：見出しと1まいめが重ならない・公式キャラのチップ・セーブデータのシートのアイコン
        await E("""(()=>{S.added=[...S.added,{id:'t97s',series:'マイキャラ',name:'テスト97',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-97'),created:1},
          {id:'t97m',series:'マイコーデ',name:'コーデ97',coord:'コーデ97',part:'フルコーデ',chara:'テスト97',link:'',qr:btoa('MY97'),photo:'',thumb:qrDataUrl('MY97PIC'),group:'',ch:false,created:2}];cacheAdded();build();
          U.tab='coords';U.ser='マイキャラ';U.mcSel='c:テスト97';refresh()})()""");await pg.wait_for_timeout(500)
        r=await E("(()=>{const h=document.querySelector('.mchead'),c=document.querySelector('#list .grid .card');if(!h||!c)return null;return [Math.round(h.getBoundingClientRect().bottom),Math.round(c.getBoundingClientRect().top)]})()")
        ck('マイキャラの見出しと1まいめが重ならない',r and r[0]<=r[1],r)
        await pg.screenshot(path=_os.path.join(TMP,'t97_mychara.png'))
        # 24a 公式キャラは キャラの一覧（第1階層）の タイル。0件のキャラは「未登録の公式キャラを見る」の中
        await pg.click('#mcback');await pg.wait_for_timeout(300);await E("U.mcFold=true;renderMain()");await pg.wait_for_timeout(300)
        r=await E("[...document.querySelectorAll('.mct[data-k^=\"o:\"]')].map(b=>[b.dataset.k.slice(2),Math.round(b.getBoundingClientRect().height)])")
        nofc=await E("offCharas().length")   # 21a 同じ名前は1つ
        ck('公式キャラのタイル（おねがい・ひみつの ぜんぶ）・44px',len(r)==nofc and len(r)>=15 and all(h>=44 for t,h in r) and r[0][0]=='いのり',[len(r)]+[t for t,h in r])
        ck('マイキャラのタイルのあとに 公式キャラ',await E("(()=>{const a=document.querySelector('.mct[data-k^=\"c:\"]'),o=document.querySelector('.mct[data-k^=\"o:\"]');return !!a&&!!o&&!!(a.compareDocumentPosition(o)&Node.DOCUMENT_POSITION_FOLLOWING)})()"))
        # 21a 公式キャラは マイキャラの画面のまま そのキャラを えらぶ。図鑑へは 上の行の［図鑑で見る ›］
        await E("document.querySelector('.mct[data-k=\"o:ひまり\"]').scrollIntoView({block:'center'})");await pg.wait_for_timeout(200)
        await pg.click('.mct[data-k="o:ひまり"]');await pg.wait_for_timeout(400)
        r=await E("[U.tab,U.ser,U.mcSel,!!$('mcdex')]")
        ck('公式キャラ → マイキャラのまま そのキャラを えらぶ（21a）',r==['coords','マイキャラ','o:ひまり',True],r)
        await pg.click('#mcdex');await pg.wait_for_timeout(400)
        r=await E("[U.tab,U.ser,U.f.chara,shown.length,shown.every(c=>charaKey(c.chara)==='ひまり')]")
        ck('［図鑑で見る］→ そのシリーズを そのキャラでしぼる',r[0]=='coords' and r[1]=='ひみつのアイプリ' and r[2]==['ひまり'] and r[3]>0 and r[4],r)
        await E("clearF(U.f);refresh()")
        # セーブデータのシート：アイコンはマイキャラの画面と同じ（自動の絵）
        await E("S.added=[...S.added,{id:'t97s2',series:'マイキャラ',name:'テスト97B',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-97B'),created:3}];cacheAdded();build();U.ser='すべて';refresh();renderSvTop()");await pg.wait_for_timeout(300)
        await pg.click('#svtop');await pg.wait_for_timeout(300)
        r=await E("(()=>{const b=[...document.querySelectorAll('#sheet .mcpi')].find(x=>x.textContent.includes('テスト97')&&!x.textContent.includes('97B'));return b?[!!b.querySelector('.svic img'),b.querySelector('.svic').textContent]:null})()")
        ck('セーブデータのシート：文字ではなく マイコーデの1まいめの絵',r and r[0],r)
        await pg.screenshot(path=_os.path.join(TMP,'t97_svsheet.png'))
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
