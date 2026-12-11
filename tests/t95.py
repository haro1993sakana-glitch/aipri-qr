import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 17a（2026-12-11n）：図鑑に出ていなかった公式データ（番号なしのひみつの QR 416・名前なしのバースのパーツ 196）を出す
#  key '' のコーデがない・ひみつ/バースの QR がぜんぶ どれかのコーデに入る・だんは「○○・番号なし」でシリーズのさいご・検索でヒット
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
        r=await E("""(()=>{const H=ITEMS.filter(x=>x.src==='himitsu'),V=ITEMS.filter(x=>x.src==='verse');
          const inC=new Set(COORDS.flatMap(c=>qrs(c).map(x=>x.id)));
          return {empty:COORDS.filter(c=>!c.key).length+(COORD_BY['']?1:0),h:[H.length,H.filter(x=>inC.has(x.id)).length],v:[V.length,V.filter(x=>inC.has(x.id)).length],
            hx:COORDS.filter(c=>c.key.startsWith('HX:')).length,vx:COORDS.filter(c=>c.key.startsWith('VX:')).length,
            hg:[...new Set(COORDS.filter(c=>c.key.startsWith('HX:')).map(c=>c.group))],vg:[...new Set(COORDS.filter(c=>c.key.startsWith('VX:')).map(c=>c.group))]}})()""")
        print(r)
        ck("key '' のコーデがない",r['empty']==0,r['empty'])
        ck('ひみつの QR がぜんぶ どれかのコーデに',r['h'][0]>700 and r['h'][0]==r['h'][1],r['h'])
        ck('バースのパーツがぜんぶ どれかのコーデに',r['v'][0]>900 and r['v'][0]==r['v'][1],r['v'])
        ck('番号なし 416・名前なし 196 が1まいずつ',r['hx']==416 and r['vx']==196,(r['hx'],r['vx']))
        ck('ひみつのだんは7つ（リング1〜4・スペシャル・グミ・ミルフィー の 番号なし）',sorted(r['hg'])==sorted(['リング1だん・番号なし','リング2だん・番号なし','リング3だん・番号なし','リング4だん・番号なし','スペシャル・番号なし','グミ・番号なし','ミルフィー・番号なし']),r['hg'])
        ck('バースのだんは「○○・名前なし」',all(g.endswith('・名前なし') for g in r['vg']),r['vg'])
        # 並び：シリーズのさいご（公式のだんのあいだに入らない）
        r=await E("""(()=>{const out={};['ひみつのアイプリ','アイプリバース'].forEach(s=>{const g=[...new Set(COORDS.filter(c=>c.series===s).map(c=>c.group))];const i=g.findIndex(x=>/・(番号|名前)なし$/.test(x));out[s]=[i,g.length,g.slice(i).every(x=>/・(番号|名前)なし$/.test(x)),g.slice(i,i+3)]});return out})()""")
        ck('番号なし・名前なしのだんは シリーズのさいごに まとまる',all(v[0]>0 and v[2] for v in r.values()),r)
        # 一覧：ひみつ → リング1だん・番号なし
        await E("(()=>{U.tab='coords';U.ser='ひみつのアイプリ';serChanged();U.grp='リング1だん・番号なし';refresh()})()");await pg.wait_for_timeout(600)
        r=await E("[shown.length,[...document.querySelectorAll('#list .card')].slice(0,3).map(t=>t.querySelector('.nm').textContent),shown.filter(c=>c.cardArt).length,shown.every(c=>qrCount(c)===1)]")
        ck('リング1だん・番号なし：45まい・名前なし・カードの絵・QR 1',r[0]==45 and r[1][0]=='名前なし' and r[2]>=44 and r[3],r)
        await pg.screenshot(path=_os.path.join(TMP,'t95_ring.png'))
        await pg.click('#list .card[data-i="0"]');await pg.wait_for_timeout(500)
        r=await E("[!!$('view').querySelector('.loosehint'),($('view').querySelector('.loosehint')||{}).textContent,$('view').querySelectorAll('.qbox, .qr canvas, .qr img').length]")
        ck('コーデ画面：「番号はまだ調べています」',r[0] and r[1]=='番号はまだ調べています',r)
        await pg.screenshot(path=_os.path.join(TMP,'t95_view.png'))
        await E("closeView()")
        # 検索
        for q,lo in [('わんわんロリータ',1),('番号なし',400),('V1-169',1)]:
            n=await E(f"(()=>{{U.ser='すべて';U.grp='__all';U.q={q!r};refresh();return shown.length}})()")
            ck(f'検索「{q}」でヒット',n>=lo,n)
        await E("U.q='';refresh()")
        # バース：名前なし（ID はコーデ画面に）
        await E("(()=>{U.ser='アイプリバース';serChanged();U.grp='スペシャル・名前なし';refresh()})()");await pg.wait_for_timeout(400)
        r=await E("[shown.length,shown.every(c=>c.parts.length===1)]")
        ck('バース スペシャル・名前なし：109こ 1こずつ',r[0]==109 and r[1],r)
        await pg.click('#list .card[data-i="0"]');await pg.wait_for_timeout(500)
        r=await E("[($('view').querySelector('.loosehint')||{}).textContent,[...$('view').querySelectorAll('.meta span')].map(x=>x.textContent)]")
        ck('バースのコーデ画面：「名前はまだ調べています」・中の ID は出さない',r[0]=='名前はまだ調べています' and not any(x.startswith('SP-') for x in r[1]),r)
        await E("closeView()")
        # 公式のカード（QR なし）から、同じ名前の番号なし（QR あり）へ1タップ
        await E("(()=>{const c=COORDS.find(c=>c.series==='ひみつのアイプリ'&&!c.loose&&looseTwins(c).length>1);U.ser='すべて';U.grp='__all';U.q='';refresh();shown=[c];openView(0)})()");await pg.wait_for_timeout(400)
        r=await E("[document.querySelectorAll('#view [data-tw]').length,Math.round(document.querySelector('#view [data-tw]').getBoundingClientRect().bottom),Math.round(document.querySelector('#view [data-tw]').getBoundingClientRect().height)]")
        ck('公式のコーデ画面に「番号なし」のカード（スクロールなしで見える・44px以上）',r[0]>1 and r[1]<844 and r[2]>=44,r)
        await pg.screenshot(path=_os.path.join(TMP,'t95_twins.png'))
        await pg.click('#view [data-tw="1"]');await pg.wait_for_timeout(400)
        r=await E("[U.vkey.startsWith('HX:'),qrCount(COORD_BY[U.vkey]),!!$('view').querySelector('.loosehint')]")
        ck('タップで番号なしのカードが開く（QR あり）',r==[True,1,True],r)
        await E("closeView()")
        # もってる・名前をつけられる
        r=await E("(()=>{const c=COORDS.find(c=>c.key.startsWith('HX:'));setC(c,{name:'テスト95'});build();return [nameOf(COORD_BY[c.key]),COORD_BY[c.key].ownIds[0]===c.key]})()")
        ck('番号なしに名前をつけられる・もってるのキー',r==['テスト95',True],r)
        # ＋で QR を足すと、HX: ではなく中のアイテムにつながる（番号の表で公式につないでも ついてくる）
        r=await E("""(()=>{const c=COORDS.find(c=>c.key.startsWith('HX:')&&!st(c.key).name);const it=qrs(c)[0];
          S.added=[...S.added,{id:'t95a',series:'ひみつのアイプリ',name:'Q',coord:'',part:'トップス',chara:'',link:it.id,qr:btoa('T95A'),photo:'',thumb:'',group:'',ch:false,created:Date.now()}];cacheAdded();build();
          const n=COORD_BY[c.key];return [qrs(n).some(x=>x.addId==='t95a'),!COORDS.some(x=>/^MC:/.test(x.key)&&qrs(x).some(y=>y.addId==='t95a'))]})()""")
        ck('アイテムにつないだ QR は番号なしのコーデに入る（新規にならない）',r==[True,True],r)
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
