import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 2026-12-10 の要望のつづき：キャラの紐づけ・イベント・チャンス・曲・ミックスコーデ・保存後の場所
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
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(4000)
        E=pg.evaluate
        await E("(()=>{const n=Date.now.bind(Date);let k=0;Date.now=()=>n()+(k++)})()")
        # ㉛ キャラの紐づけ
        # 17a：番号なし・名前なし（c.loose）は データにキャラがないので数えない
        ch=await E("['まつりスクール','プリマジユニフォームみゃむ','ポッピンハートバズリウム（サイン）'].map(n=>{const c=COORDS.find(c=>c.name===n);return c?c.chara:null})")
        ck('キャラをつなぐ（名前・サイン）',ch[0]=='まつり' and ch[1]=='みゃむ' and ch[2] not in ('',None),ch)
        before=await E("COORDS.filter(c=>!c.chara&&!c.loose&&!MINE_SERS.includes(c.series)).length")
        ck('キャラのないコーデがへった',before<245,before)
        # ㉚ フレンドカードの番号
        ck('フレンドカードの番号は①',await E("cardLabel({who:'チィ',no:'AP1-001-1'})")=='フレンドカード（チィ） ①')
        # ⑥ グミをイベントで
        ev=await E("(()=>{const c=COORDS.find(c=>/グミ/.test(c.group)&&/クリスマス|サンタ/.test(c.name));return c?[c.name,evOf(c),gName(c,'group')]:null})()")
        ck('グミのクリスマスは自動でまとまる',ev is None or ev[1]=='クリスマス',ev)
        await E("(()=>{U.ser='おねがいアイプリ';U.grp='__all';refresh();const l=COORDS.filter(c=>c.series==='おねがいアイプリ'&&/グミ/.test(c.group)).slice(0,2);l.forEach(c=>U.pick.add(c.key));U.picking=true;refresh();doBulk('more')})()");await pg.wait_for_timeout(300)
        ck('えらぶ：イベントでまとめる',await E("!!document.querySelector('#sheet [data-a=event]')"))
        ck('えらぶ：チャンス',await E("!!document.querySelector('#sheet [data-a=chance]')"))
        await pg.click('#sheet [data-a=event]');await pg.wait_for_timeout(200);await pg.click('#evo [data-v="クリスマス"]');await pg.wait_for_timeout(300)
        evs=await E("[...U.pick].map(k=>evOf(COORD_BY[k]))")
        ck('イベントにまとめた',evs==['クリスマス','クリスマス'],evs)
        await E("(()=>{U.grp=COORD_BY[[...U.pick][0]].group;refresh()})()");await pg.wait_for_timeout(200)
        heads=await E("[...document.querySelectorAll('#list .gh')].map(h=>h.firstChild.textContent)")
        ck('見出しにイベント',any('クリスマス' in h for h in heads),heads)
        await E("doBulk('more')");await pg.click('#sheet [data-a=chance]');await pg.wait_for_timeout(300)
        ck('まとめてチャンス',await E("[...U.pick].every(k=>myCh(COORD_BY[k]))"))
        await E("endPick()")
        # 曲から探す
        await E("(()=>{const c=COORD_BY['OA1-001'];shown=[c];openView(0)})()");await pg.wait_for_timeout(300)
        await pg.click('#vsong');await pg.fill('#sgn','テストのうた');await pg.click('#sgok');await pg.wait_for_timeout(300)
        ck('曲をつける',await E("songsOf(COORD_BY['OA1-001'])")==['テストのうた'])
        ck('曲はふつうのタグに出ない',await E("!allTags().filter(t=>!sysTag(t)).some(t=>t.startsWith('曲:'))"))
        await pg.click('#view [data-song="テストのうた"]');await pg.wait_for_timeout(400)
        ck('曲から逆引き',await E("U.ser==='すべて'&&shown.length===1&&shown[0].key==='OA1-001'"))
        await E("U.f.tag=[];refresh()")
        # ㉘ じぶんで入れたキャラが、追加のキャラにでる
        await E("S.added=[...S.added,{id:'t77j',series:'そのほか',name:'てすと',coord:'てすとコーデ',part:'トップス',chara:'ジャニス',link:'',qr:btoa('T77J'),created:1}];build();refresh()")
        await E("openAdd({series:'ひみつのアイプリ'})");await pg.wait_for_timeout(300)
        await E("window.decodeAllPlus=async im=>[{qr:btoa('T77-Q'),x:.5,y:.5,w:.2,h:.2}]")
        await pg.set_input_files('#afile',FIX+'/mycoord.jpg');await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length===1",timeout=20000)
        chs=await E("[...document.querySelectorAll('#ach .opt')].map(b=>b.dataset.v)")
        ck('じぶんで入れたキャラもえらべる','ジャニス' in chs and 'ひまり' in chs,chs[-4:])
        ck('ほかのキャラを入れられる',await E("!!$('achx')"))
        await pg.fill('#aco','てすとふく');await pg.click('#aok');await pg.wait_for_timeout(1500)
        ck('保存したらそのコーデを開く',await E("$('view').classList.contains('open')&&shown[cur]&&qrs(shown[cur]).some(q=>q.qa===btoa('T77-Q'))"))
        await E("closeView()")
        # ㉙ ミックスコーデ
        await E("U.tab='coords';U.ser='マイコーデ';refresh()");await pg.wait_for_timeout(200)
        await pg.click('#mixb');await pg.wait_for_timeout(200)
        await pg.click('#sheet .mixs[data-p="トップス"]');await pg.wait_for_timeout(300)
        n=await E("document.querySelectorAll('#sheet .mpi').length");ck('トップスの候補',n>0,n)
        await pg.click('#sheet .mpi >> nth=0');await pg.wait_for_timeout(200)
        await pg.click('#sheet .mixs[data-p="シューズ"]');await pg.wait_for_timeout(300);await pg.click('#sheet .mpi >> nth=0');await pg.wait_for_timeout(200)
        await pg.click('#mxok');await pg.wait_for_timeout(300)   # 26a 全身ボードの［保存］→ 名前のシート
        await pg.fill('#mxn','ミックステスト');await pg.click('#mxsave');await pg.wait_for_timeout(1500)
        mc=await E("(()=>{const c=COORDS.find(c=>c.series==='マイコーデ'&&c.name==='ミックステスト');return c?[qrs(c).length,qrs(c).map(x=>x.part),qrs(c).every(hasQr)]:null})()")
        ck('ミックスコーデを作る',mc is not None and mc[0]==2 and mc[2],mc)
        await pg.screenshot(path='/tmp/t77_mix.png')
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
