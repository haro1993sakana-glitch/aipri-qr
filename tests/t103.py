import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 34a（2026-12-24a）：マイキャラの画面は［マイキャラ｜おねがい｜ひみつ｜その他］の タブ ＋ キャラ名だけの チップ ＋ カードの一覧
#  （前の［すべて］・キャラのタイル・顔のアイコンは なくした）。前の版の おぼえ（__all・off・c:いのり）からの うつりかわりも見る。390×844・タッチあり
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
NMS="[...document.querySelectorAll('#mcbox .card')].map(c=>shown[+c.dataset.i].name)"
SETUP="""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),
  {id:'t100s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-100'),created:1},
  {id:'t100f0',series:'マイキャラ',name:'テストA',coord:'',part:'フレコ',chara:'',link:'',qr:btoa('FC-OWN'),created:3},
  {id:'t100f1',series:'マイキャラ',name:'テストA',coord:'グミの服',part:'フレコ',chara:'いのり',link:'',qr:btoa('FC-I1'),thumb:qrDataUrl('P100'),created:2},
  {id:'t100f2',series:'マイキャラ',name:'テストA',coord:'レモンの服',part:'フレコ',chara:'いのり',link:'',qr:btoa('FC-I2'),created:4},
  {id:'t100f3',series:'マイキャラ',name:'テストA',coord:'じぶんの服',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-A1'),created:5},
  {id:'t100m1',series:'マイコーデ',name:'いのりのコーデ トップス',coord:'いのりのコーデ',part:'トップス',chara:'いのり',link:'',qr:btoa('MY-I'),created:6,group:'マイコーデ'},
  {id:'t100m2',series:'マイコーデ',name:'みつきのコーデ トップス',coord:'みつきのコーデ',part:'トップス',chara:'みつき',link:'',qr:btoa('MY-M'),created:7,group:'マイコーデ'},
  {id:'t100m3',series:'マイコーデ',name:'Aのコーデ トップス',coord:'Aのコーデ',part:'トップス',chara:'テストA',link:'',qr:btoa('MY-A'),created:8,group:'マイコーデ'},
  {id:'t100m4',series:'マイコーデ',name:'なしのコーデ トップス',coord:'なしのコーデ',part:'トップス',chara:'',link:'',qr:btoa('MY-N'),created:9,group:'マイコーデ'},
  {id:'t100f5',series:'マイキャラ',name:'テストA',coord:'プリマジの服',part:'フレコ',chara:'まつり',link:'',qr:btoa('FC-P1'),created:10}];
  cacheAdded();build();U.tab='coords';U.ser='マイキャラ';U.mcGrp='mine';U.mcSel='';ls.set('aipri5-mcsel','');refresh()})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")   # 行をモックに通さず入れるので、45秒ごとの読みなおしで消えないように
        cdp=await ctx.new_cdp_session(pg)
        async def pinch(cx,cy,a,b2,steps=8):
            pts=lambda d:[{'x':cx-d/2,'y':cy,'id':1},{'x':cx+d/2,'y':cy,'id':2}]
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(a)})
            for i in range(1,steps+1):
                d=a+(b2-a)*i/steps
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(d)});await asyncio.sleep(0.016)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await asyncio.sleep(0.3)
        CH="[...document.querySelectorAll('#mcchips .chchip')].map(b=>[b.dataset.k,(b.querySelector('small')||{}).textContent||'',b.getAttribute('aria-pressed')])"
        SEG="[...document.querySelectorAll('#mcseg button')].map(b=>[b.dataset.g,b.firstChild.textContent,(b.querySelector('small')||{}).textContent||'',b.getAttribute('aria-selected')])"
        ST="[U.mcGrp,U.mcSel,ls.get('aipri5-mcgrp',null),ls.get('aipri5-mcsel',null)]"
        async def tab(t):
            await pg.tap(f'#mcseg [data-g="{t}"]');await pg.wait_for_timeout(250)
        async def chip(k):
            await pg.tap(f'#mcchips [data-k="{k}"]');await pg.wait_for_timeout(250)
        # ---- 1. 前の版の おぼえ（localStorage）から
        await E(SETUP);await pg.wait_for_timeout(300)
        async def old(g,k):
            await E("([g,k])=>{ls.set('aipri5-mcgrp',g);ls.set('aipri5-mcsel',k);U.mcGrp=undefined;U.mcSel=k;renderMain()}",[g,k]);return await E(ST)
        r=await old('mine','__all');ck('前の［すべて］→ マイキャラの ぜんぶ',r==['mine','','mine',''],r)
        r=await old('off','');g=await E("document.querySelector('#mcseg [aria-selected=\"true\"]').dataset.g");ck('前の［公式キャラ］→ おねがい',g=='onegai',[r,g])
        r=await old('off','o:みつき');ck('前に えらんでいた 公式キャラ みつき → ひみつの みつき',r==['himitsu','o:みつき','himitsu','o:みつき'],r)
        r=await old('mine','c:いのり');ck('前の c:いのり → おねがいの いのり',r[:2]==['onegai','o:いのり'],r)
        r=await old('mine','c:まつり');ck('前の c:まつり（プリマジ）→ その他の まつり',r[:2]==['etc','e:まつり'],r)
        r=await old('mine','c:いないキャラ');r2=await E("shown.length");ck('いないキャラは えらんでいないことに',r[1]=='' and r[3]=='',[r,r2])
        # ---- 2. タブ
        await tab('mine')
        r=await E(SEG);ck('タブは マイキャラ・おねがい・ひみつ・その他（すべて・公式キャラ は ない）',[x[1] for x in r]==['マイキャラ','おねがい','ひみつ','その他'] and r[0][3]=='true',r)
        r=await E("[...document.querySelectorAll('#mcseg button')].map(b=>{const x=b.getBoundingClientRect();return [Math.round(x.height),b.scrollWidth<=b.clientWidth+1,x.right<=390]})")
        ck('タブは 44px 以上・見切れない',all(x[0]>=44 and x[1] and x[2] for x in r),r)
        seen=[]
        want={'mine':['なまえなし','じぶんの服','Aのコーデ'],'onegai':['グミの服','レモンの服','いのりのコーデ'],'himitsu':['みつきのコーデ'],'etc':['なしのコーデ','プリマジの服']}
        for t,w in want.items():
            await tab(t);x=await E(NMS);seen+=x;ck(f'{t}：えらんでいないときは その タブの ぜんぶ',sorted(x)==sorted(w),x)
            await pg.screenshot(path=_os.path.join(TMP,f't103_{t}.png'))
        ck('どの コード・コーデも どれか 1つの タブに 1回だけ',len(seen)==len(set(seen))==await E("(S.added||[]).filter(a=>isCharaRow(a)&&kindOf(a)==='fc').length+poolOf('マイコーデ').length"),len(seen))
        ck('顔のアイコン・タイルは ない・よこに はみ出ない',await E("!document.querySelector('#list .svic,.mctiles')&&document.documentElement.scrollWidth<=innerWidth"))
        r=await E(CH);ck('その他の チップ：まつり・キャラなし',sorted(x[0] for x in r)==['e:','e:まつり'],r)
        await chip('e:');ck('キャラなしで しぼれる',await E(NMS)==['なしのコーデ'] and await E("U.mcSel")=='e:')
        # ---- 3. チップ
        await tab('himitsu');r=await E(CH);nH=await E("offCharas().filter(o=>o.ser==='ひみつのアイプリ').length")
        ck('ひみつの チップ：公式の順のまま・みつき(1)・0件も ぜんぶ（数なし）',r[:3]==[['o:ひまり','','false'],['o:みつき','1','false'],['o:つむぎ','','false']] and len(r)==nH and all(x[1]=='' for x in r if x[0]!='o:みつき'),r)
        r=await E("""(()=>{const b=[...document.querySelectorAll('#mcchips .chchip')],R=b.map(x=>x.getBoundingClientRect());
          return {ok:R.every(x=>x.left>=0&&x.right<=390),nocut:b.every(x=>x.scrollWidth<=x.clientWidth+1),
          hit:b.every((x,i)=>{const r=R[i],cx=r.left+r.width/2;return r.width>=44&&document.elementFromPoint(cx,r.top-3)===x&&document.elementFromPoint(cx,r.bottom+3)===x}),
          h:Math.round($('mcchips').getBoundingClientRect().height)}})()""")
        ck('チップは 画面に入る・切れない・さわれる所 たて44px・よこ44px 以上',r['ok'] and r['nocut'] and r['hit'],r)
        await tab('onegai');await chip('o:いのり')
        r=await E("[document.querySelector('.mchead b').textContent,document.querySelector('.mchead small').textContent,$('fab').getAttribute('aria-label'),!!$('mcdex'),!$('mcsv'),!$('mced'),document.querySelector('#mcchips [aria-pressed=\"true\"]').dataset.k]")
        ck('いのり：3コーデ・いのりに追加・図鑑・セーブデータや えんぴつは ない',r==['いのり','3コーデ','いのりに追加',True,True,True,'o:いのり'],r)
        await pg.screenshot(path=_os.path.join(TMP,'t103_inori.png'))
        await chip('o:いのり');ck('もう一度おすと 外れて おねがいの ぜんぶ',await E(ST)==['onegai','','onegai',''] and await E("$('fab').getAttribute('aria-label')")=='マイキャラに追加')
        z=(await E(CH))[-1];await chip(z[0])
        r=await E("[(document.querySelector('#list p.mcnone')||{}).textContent,!document.querySelector('.mchead small'),!!$('mcdex'),!$('mcbox')]")
        ck('0件の公式キャラ：案内1行だけ',z[1]=='' and r==['まだ登録がありません。右下の＋から追加できます',True,True,True],[z,r])
        await pg.tap('#fab');await pg.wait_for_timeout(300);await pg.tap('#fcadd');await pg.wait_for_timeout(300)
        ck('0件のキャラにも そこから追加できる',await E("(document.querySelector('#sheet .fclock b')||{}).textContent")==z[0][2:]);await E("closeSheet()");await pg.wait_for_timeout(300)
        # ---- 4. マイキャラの 見出し
        await tab('mine');await chip('c:テストA')
        r=await E("['mcsv','mced'].map(id=>{const b=$(id).getBoundingClientRect(),cy=b.top+b.height/2,cx=b.left+b.width/2;return [b.height,document.elementFromPoint(b.left-3,cy)===$(id),document.elementFromPoint(cx,b.top-3)===$(id),document.elementFromPoint(cx,b.bottom+3)===$(id)]})")
        ck('セーブデータの QR・えんぴつ（さわれる所 44px）',all(x[0]>=36 and all(x[1:]) for x in r),r)
        r=await E("(()=>{const q=s=>document.querySelector(s).getBoundingClientRect(),t=q('#mcseg'),c=q('#mcchips'),h=q('.mchead'),g=q('#mcbox .card'),b=document.querySelector('.mchead b');return [t.bottom<=c.top,c.bottom<=h.top,h.bottom<=g.top,q('.mcact').right<=390,b.scrollWidth<=b.clientWidth+1]})()")
        ck('タブ・チップ・見出し・1まいめが 重ならない・見切れない',all(r),r)
        await pg.screenshot(path=_os.path.join(TMP,'t103_testA.png'))
        await pg.tap('#mcsv');await pg.wait_for_timeout(300);ck('セーブデータの QR が出る',await E("$('zoom').classList.contains('open')&&$('zoom').classList.contains('svsave')"));await E("closeZoom()");await pg.wait_for_timeout(200)
        # ---- 5. 検索：タブに 見つかった数
        await tab('mine');await pg.fill('#q2','レモン');await pg.wait_for_timeout(300)
        r=await E(SEG);ck('検索 レモン：おねがいの タブに 1（いまの タブは 見つかりませんでした）',[x[2] for x in r]==['','1','',''] and await E("!!document.querySelector('#list .empty')"),r)
        await tab('onegai');ck('おねがいへ：レモンの服 だけ・チップは いのり(1)',await E(NMS)==['レモンの服'] and (await E(CH))==[['o:いのり','1','false']],await E(CH))
        await pg.fill('#q2','');await pg.wait_for_timeout(300)
        # ---- 6. ピンチは カードの よこの数・直後の タップは とらない
        c0=await E("curCols()");await pinch(195,600,260,120);ck('ピンチで カードの よこの数',await E("curCols()")==c0+1);await pinch(195,600,120,260);await pg.wait_for_timeout(500)
        # ---- 7. ならべかえ中は チップ・図鑑を出さない
        await chip('o:いのり');await pg.tap('.mchead .rbtn');await pg.wait_for_timeout(200)
        ck('ならべかえ中は チップ・図鑑を出さない',await E("U.reorder==='mc'&&!$('mcchips')&&!$('mcdex')"));await pg.tap('.mchead .rbtn');await pg.wait_for_timeout(200)
        # ---- 8. ちがう タブの ものを入れたら その タブへ
        await tab('mine');await E("mcShow({series:'マイコーデ',chara:'みつき'});renderMain()");ck('みつきの コーデを入れたら ひみつの タブへ',(await E(ST))[:2]==['himitsu',''])
        await tab('mine');await chip('c:テストA');await E("mcShow({series:'マイコーデ',chara:'テストA'});renderMain()");ck('見えているものなら うごかない',(await E(ST))[:2]==['mine','c:テストA'])
        # ---- 9. 下のメニュー・図鑑で見る・よみこみなおし
        await tab('himitsu');await chip('o:みつき');await pg.tap('#mcdex');await pg.wait_for_timeout(400)
        r=await E("[U.tab,U.ser,U.f.chara]");ck('［図鑑］で 図鑑の みつき',r==['coords','ひみつのアイプリ',['みつき']],r)
        await pg.tap('#tabs [data-t="chara"]');await pg.wait_for_timeout(400)
        ck('下のメニュー → さいごの タブの ぜんぶ・いちばん上',(await E(ST))[:2]==['himitsu',''] and await E("scrollY")==0)
        # ---- 10. その他が なくなったら タブも出さない・マイキャラ0人
        await E("S.added=S.added.filter(a=>!['t100m4','t100f5'].includes(a.id));build();U.mcGrp='etc';U.mcSel='';renderMain()");await pg.wait_for_timeout(200)
        r=await E(SEG);ck('その他が 0件なら タブは 3つ・マイキャラへ',[x[0] for x in r]==['mine','onegai','himitsu'] and r[0][3]=='true',r)
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
