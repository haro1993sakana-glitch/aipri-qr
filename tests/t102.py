import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 23a（2026-12-12g）：コーデ画面（renderView）を 絵のボタン中心に。もってる・♥（お気に入り）・📌（きょう使う）を 名前の下に1行
#  （♥・📌 は 44px の絵だけ・aria-label・aria-pressed・ON は色）。QR・タグ・曲は 見出し／行の右はしの ＋ で足す。
#  情報（絵の ✎・名前・シリーズ・QR・タグ・曲・関連）は のこす。［変更をリセット］［このカードをごみ箱へ］は 文字のまま いちばん下。
#  左右スワイプ（bindHSwipe）は そのまま。390×844・タッチあり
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
# さわれる所（見た目の4px外まで）が そのボタン
HIT="""(id=>{const e=$(id),r=e.getBoundingClientRect(),cx=(r.left+r.right)/2,cy=(r.top+r.bottom)/2;
  const s=Math.max(0,(44-r.width)/2-0.5),t=Math.max(0,(44-r.height)/2-0.5);
  return [[cx,r.top-t],[cx,r.bottom-0.5+t],[r.left-s,cy],[r.right-0.5+s,cy]].every(([x,y])=>{const h=document.elementFromPoint(x,y);return !!(h&&h.closest('#'+id))})})"""
SETUP="""(()=>{const l=COORDS.filter(c=>c.series==='ひみつのアイプリ'&&c.key.indexOf(':')<0&&c.ownIds.length&&qrs(c).length>=4&&!addedIdsOf([c]).length);
  const A=l[0],A2=l[1],E2=COORDS.filter(c=>c.series==='ひみつのアイプリ'&&c.key.indexOf(':')<0&&!addedIdsOf([c]).length&&!st(c.key).name&&c!==A&&c!==A2)[5];const now=Date.now();
  S.added=[...S.added,
    {id:'t102q',series:'ひみつのアイプリ',name:'Q102',coord:E2.name,part:'トップス',chara:'',link:E2.key,qr:btoa('T102Q'),photo:'',thumb:'',group:'',ch:false,created:now-3000},
    {id:'t102n',series:'おねがいアイプリ',name:'テスト新規102',coord:'テスト新規102',part:'カード',chara:'',link:'',qr:btoa('T102N'),photo:'',thumb:'',group:'',ch:false,created:now-2000},
    {id:'t102m',series:'マイコーデ',name:'テスト102のコーデ トップス',coord:'テスト102のコーデ',part:'トップス',chara:'',link:'',qr:btoa('T102M'),created:now-1000,group:'マイコーデ'}];
  cacheAdded();build();setC(COORD_BY[A.key],{tags:['テスト102'],songs:['テストのうた102'],fav:false});localStorage.removeItem('aipri5-today');
  window.__K={A:A.key,A2:A2.key,E:E2.key};return window.__K})()"""
ROWS="""(()=>{const B="""+BOX+""",v=$('view');return {tog:B($('otog')),fav:B($('vfav')),pin:B($('vtoday')),cinfo:B(v.querySelector('.cinfo')),
  favT:$('vfav').textContent.trim(),pinT:$('vtoday').textContent.trim(),favL:$('vfav').getAttribute('aria-label'),pinL:$('vtoday').getAttribute('aria-label'),
  favP:$('vfav').getAttribute('aria-pressed'),pinP:$('vtoday').getAttribute('aria-pressed'),inInfo:!!v.querySelector('.cinfo .vbar #vfav')&&!!v.querySelector('.cinfo .vbar #otog'),
  over:document.documentElement.scrollWidth>innerWidth||v.scrollWidth>v.clientWidth+1}})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        cdp=await ctx.new_cdp_session(pg)
        async def swipe(dx,y=520):
            x0=195-dx/2
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y,'id':1}]})
            for i in range(1,11):
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+dx*i/10,'y':y+i*0.5,'id':1}]});await asyncio.sleep(0.02)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await asyncio.sleep(0.4)
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")   # 行をモックに通さず入れるので、45秒ごとの読みなおしで消えないように
        K=await E(SETUP);await pg.wait_for_timeout(300)
        await E(f"(()=>{{shown=[COORD_BY['{K['A']}'],COORD_BY['{K['A2']}']];openView(0)}})()");await pg.wait_for_timeout(500)
        # ---- 1. もってる・♥・📌 は 名前の下に1行（はじめの画面の中）
        r=await E(ROWS)
        cy=[(x[1]+x[3])/2 for x in (r['tog'],r['fav'],r['pin'])]
        ck('もってる・♥・📌 は 名前の下（.cinfo の中）に1行',r['inInfo'] and max(cy)-min(cy)<=2,[r['inInfo'],cy])
        ck('♥・📌・もってる は 44px 以上・かさならない',all(x[2]-x[0]>=44 and x[3]-x[1]>=44 for x in (r['fav'],r['pin'])) and r['tog'][3]-r['tog'][1]>=44 and apart(r['tog'],r['fav']) and apart(r['fav'],r['pin']),[r['tog'],r['fav'],r['pin']])
        ck('♥・📌 は 右よせで .cinfo から はみ出さない',r['pin'][2]<=r['cinfo'][2]+0.5 and r['pin'][2]>=r['cinfo'][2]-2 and not r['over'],[r['pin'],r['cinfo'],r['over']])
        ck('はじめの画面（スクロールなし）で見える',max(r['tog'][3],r['fav'][3],r['pin'][3])<=844)
        ck('♥・📌 は 絵だけ（文字なし）・aria-label・aria-pressed',[r['favT'],r['pinT'],r['favL'],r['pinL'],r['favP'],r['pinP']]==['','','お気に入り','きょう使う','false','false'],r)
        # ---- 2. ♥：おすと ON（色がかわる）・もう一度で OFF
        c0=await E("getComputedStyle($('vfav')).backgroundColor")
        await pg.tap('#vfav');await pg.wait_for_timeout(300)
        r=await E(f"[$('vfav').getAttribute('aria-pressed'),cstate(COORD_BY['{K['A']}']).fav,getComputedStyle($('vfav')).backgroundColor,$('vfav').textContent.trim(),getComputedStyle($('vfav').querySelector('svg')).fill]")
        ck('♥ をおすと お気に入り（aria-pressed・色・ハートがぬりつぶし）',r[0]=='true' and r[1] is True and r[2]!=c0 and r[3]=='' and r[4] not in ('none',''),[c0]+r)
        await pg.tap('#vfav');await pg.wait_for_timeout(300)
        ck('もう一度で 外れる',await E(f"[$('vfav').getAttribute('aria-pressed'),cstate(COORD_BY['{K['A']}']).fav,getComputedStyle($('vfav')).backgroundColor]")==['false',False,c0])
        # ---- 3. 📌：おすと きょう使う（色がかわる・絵だけのまま）
        p0=await E("getComputedStyle($('vtoday')).backgroundColor")
        await pg.tap('#vtoday');await pg.wait_for_timeout(250)
        r=await E(f"[$('vtoday').getAttribute('aria-pressed'),JSON.parse(localStorage.getItem('aipri5-today')||'[]').includes('{K['A']}'),getComputedStyle($('vtoday')).backgroundColor,$('vtoday').textContent.trim(),!!$('vtoday').querySelector('use[href=\"#i-pin\"]')]")
        ck('📌 をおすと きょう使う（aria-pressed・色）・絵だけのまま',r[0]=='true' and r[1] and r[2]!=p0 and r[3]=='' and r[4],[p0]+r)
        await pg.tap('#vtoday');await pg.wait_for_timeout(250)
        ck('もう一度で 外れる',await E(f"[$('vtoday').getAttribute('aria-pressed'),JSON.parse(localStorage.getItem('aipri5-today')||'[]').includes('{K['A']}')]")==['false',False])
        o0=await E(f"owned(COORD_BY['{K['A']}'])")
        await pg.tap('#otog');await pg.wait_for_timeout(300)
        r=await E(f"[owned(COORD_BY['{K['A']}']),$('otog').getAttribute('aria-pressed'),!!$('view').querySelector('.cinfo .vbar #otog')]")
        ck('もってる は 同じ行で 今までどおり（おすと かわる）',r==[not o0,str(not o0).lower(),True],[o0]+r)
        await pg.tap('#otog');await pg.wait_for_timeout(300)
        ck('もう一度で もとにもどる',await E(f"owned(COORD_BY['{K['A']}'])")==o0)
        # ---- 4. QR の見出し：右はしに ＋（QR追加）。QR は ぜんぶ のこる
        r=await E("(()=>{const B="+BOX+",h=$('vadd').closest('.vsh');return {inH:!!h,next:h&&h.nextElementSibling?h.nextElementSibling.className:'',lab:$('vadd').getAttribute('aria-label'),add:B($('vadd')),hd:h?h.querySelector('b').textContent:'',nq:$('view').querySelectorAll('.qbox').length,n:qrs(shown[cur]).length,vw:B($('view').querySelector('.cinfo'))}})()")
        ck('QR の見出しの右はしに ＋（aria-label「QR追加」）・すぐ下に QR',r['inH'] and r['lab']=='QR追加' and r['next'].split()[0] in ('board','qrgrid') and r['add'][2]>=r['vw'][2]-2,r)
        ck('見出しは「QR」と数・QR は ぜんぶ出る',r['hd']=='QR'+str(r['n']) and r['nq']==r['n'] and r['n']>=4,[r['hd'],r['nq'],r['n']])
        ck('＋（QR追加）の さわれる所は 44px',await E(HIT+"('vadd')"))
        await E("$('vadd').scrollIntoView({block:'center'})");await pg.wait_for_timeout(150)
        await pg.tap('#vadd');await pg.wait_for_timeout(350)
        ck('＋ をおすと QR追加 のシート',await E("(document.querySelector('#sheet h3')||{}).textContent")=='QR追加')
        await E("closeSheet()");await pg.wait_for_timeout(300)
        # ---- 5. タグ・曲：ラベル｜チップ｜右はしに ＋（QR の ＋ と同じ形・同じ たての線）
        r=await E("(()=>{const B="+BOX+";return {tag:B($('vtag')),song:B($('vsong')),add:B($('vadd')),tl:$('vtag').getAttribute('aria-label'),sl:$('vsong').getAttribute('aria-label'),"
                  "tlast:$('vtag').parentElement.lastElementChild===$('vtag')&&$('vtag').parentElement.matches('.tags.vrow'),slast:$('vsong').parentElement.lastElementChild===$('vsong')&&$('vsong').parentElement.matches('.songs.vrow'),"
                  "chip:!!$('view').querySelector('.tags [data-gotag=\"テスト102\"]'),song1:!!$('view').querySelector('.songs [data-song=\"テストのうた102\"]'),same:$('vtag').className===$('vadd').className&&$('vsong').className===$('vadd').className,"
                  "txt:[$('vtag'),$('vsong')].map(e=>e.textContent.trim())}})()")
        ck('タグ・曲の ＋ は 行の右はし（QR の ＋ と同じ形・同じ たての線）',r['tlast'] and r['slast'] and r['same'] and abs(r['tag'][2]-r['add'][2])<=1 and abs(r['song'][2]-r['add'][2])<=1,r)
        ck('タグ・曲の ＋ は 絵だけ・aria-label',r['txt']==['',''] and r['tl']=='タグをつける' and r['sl']=='曲をつける',r)
        ck('タグ・曲の チップは のこる（おすと しぼる）',r['chip'] and r['song1'])
        ck('タグ・曲の ＋ の さわれる所は 44px',await E(HIT+"('vtag')") and await E(HIT+"('vsong')"))
        await E("$('vtag').scrollIntoView({block:'center'})");await pg.wait_for_timeout(150)
        await pg.tap('#vtag');await pg.wait_for_timeout(350)
        ck('タグの ＋ → タグをつける シート',await E("(document.querySelector('#sheet h3')||{}).textContent")=='タグをつける')
        await E("closeSheet()");await pg.wait_for_timeout(300)
        await pg.tap('#vsong');await pg.wait_for_timeout(350)
        ck('曲の ＋ → 曲のシート',await E("(document.querySelector('#sheet h3')||{}).textContent")=='このコーデの曲')
        await E("closeSheet()");await pg.wait_for_timeout(300)
        # ---- 6. 情報は のこる・前の大きいボタンは ない
        r=await E("[!!$('vpen'),!!$('vedit'),!!$('view').querySelector('.meta span'),!!$('view').querySelector('.ctitle'),!$('view').querySelector('.vacts,.ghostadd'),!!$('vprev')&&!!$('vnext')]")
        ck('絵の ✎・名前・シリーズ・まえ／つぎ は のこる・大きい ♥／きょう使う／QR追加 は ない',all(r),r)
        await pg.screenshot(path=TMP+'/t102_view.png')
        await E("$('vpen').scrollIntoView({block:'center'})");await pg.wait_for_timeout(150)
        await pg.tap('#vpen');await pg.wait_for_timeout(350)
        ck('絵の ✎ → 画像変更 のメニュー',await E("($('sheet').innerText||'').includes('画像変更')"))
        await E("closeSheet()");await pg.wait_for_timeout(300)
        # ---- 7. 左右スワイプで つぎ・まえ（bindHSwipe）
        # （♥・もってる をおすと 一覧が作りなおされ、shown は 一覧のならびになる。いまの場所から1つ つぎ／まえ を見る）
        await E("$('view').scrollTop=0");await pg.wait_for_timeout(100)
        c0=await E("[cur,U.vkey,cur<shown.length-1?shown[cur+1].key:'']")
        await swipe(-200);await pg.wait_for_timeout(300)
        r=await E("[cur,U.vkey]")
        ck('左スワイプで つぎのコーデ',c0[0]==r[0]-1 and r[1]==c0[2] and r[1]!=c0[1],[c0,r])
        await swipe(200);await pg.wait_for_timeout(300)
        r=await E("[cur,U.vkey]")
        ck('右スワイプで まえにもどる',r==[c0[0],c0[1]],[c0,r])
        # ---- 8. 編集した公式：［変更をリセット］は 文字のまま いちばん下（まえ／つぎ の下）
        await E(f"openRelKey('{K['E']}')");await pg.wait_for_timeout(400)
        r=await E("(()=>{const t=$('vreset'),v=$('view');return [t?t.textContent.trim():'',!!t&&t.parentElement===v.lastElementChild&&v.lastElementChild.previousElementSibling.classList.contains('steps'),t?Math.round(t.getBoundingClientRect().height):0]})()")
        ck('編集した公式：［変更をリセット］は 文字のまま いちばん下・44px',r[0]=='変更をリセット' and r[1] and r[2]>=44,r)
        await E("$('view').scrollTop=$('view').scrollHeight");await pg.wait_for_timeout(200)
        await pg.screenshot(path=TMP+'/t102_reset.png')
        # ---- 9. 新規カード：［このカードをごみ箱へ］も いちばん下
        await E("openRelKey(COORDS.find(c=>nameOf(c)==='テスト新規102').key)");await pg.wait_for_timeout(400)
        r=await E("(()=>{const t=$('vtrash'),v=$('view');return [t?t.textContent.trim():'',!!t&&t.parentElement===v.lastElementChild,!$('vreset'),!!$('vadd')]})()")
        ck('新規カード：［このカードをごみ箱へ］は 文字のまま いちばん下',r==['このカードをごみ箱へ',True,True,True],r)
        # ---- 10. マイコーデ（もってる なし）：♥・📌 だけ 右よせ
        await E("openRelKey(COORDS.find(c=>c.series==='マイコーデ'&&nameOf(c)==='テスト102のコーデ').key)");await pg.wait_for_timeout(400)
        r=await E("(()=>{const B="+BOX+";return [!$('otog'),B($('vfav')),B($('vtoday')),B($('view').querySelector('.cinfo')),document.documentElement.scrollWidth>innerWidth]})()")
        ck('マイコーデ：もってる なし・♥・📌 は 右よせ・はみ出さない',r[0] and abs(r[2][2]-r[3][2])<=2 and apart(r[1],r[2]) and not r[4],r)
        # ---- 11. プリマジ・バース（カード：もってる・QR n/m）も 1行か2行に はみ出さず入る
        k=await E("(()=>{const c=COORDS.find(c=>qrMode(c)&&c.ownIds.length>1&&qrs(c).length);return c?c.key:''})()")
        if k:
            await E(f"openRelKey('{k}')");await pg.wait_for_timeout(400)
            r=await E("(()=>{const B="+BOX+",ci=B($('view').querySelector('.cinfo'));return [['otog','vfav','vtoday'].every(i=>{const x=B($(i));return x[0]>=ci[0]-0.5&&x[2]<=ci[2]+0.5}),!!$('view').querySelector('.vbar .vqrn'),document.documentElement.scrollWidth>innerWidth]})()")
            ck('カード：もってる n/m・QR n/m があっても ♥・📌 は .cinfo の中',r[0] and r[1] and not r[2],r)
            await pg.screenshot(path=TMP+'/t102_qrmode.png')
        else: ck('プリマジ・バースの もってる つき コーデがある',False,'なし')
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
