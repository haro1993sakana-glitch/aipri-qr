import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 16a（2026-12-11m）：図鑑の「ついか」に まざっていた公式カードを分ける・みじかい文言
#  ついかのチップ［すべて］［新規］［編集した公式］・タイルの内訳のピル・だんのボタンを出さない・ごみ箱はまるいボタン
#  コーデ画面の内訳チップ・［変更をリセット］（確認 → ごみ箱へ・名前はもどる → 6秒の［もとにもどす］）・新規は［このカードをごみ箱へ］
#  ボタンの文言（QR追加・画像変更・＋は「カード追加」）・「使った」のスタンプがない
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
        await E("(()=>{window.pull=async()=>{};const o=toast;window.__T=[];window.toast=function(t,ms,a){window.__T.push(t);return o(t,ms,a)}})()")
        # 公式カード3まいに じぶんの変更（QR追加・画像変更・名前変更）、新規カードを1まい
        n0=await E("(()=>{const m=minePool();return [m.length,m.filter(isNewCard).length]})()")   # テストの記録（realrows）にも じぶんで入れたものがある
        keys=await E("""(()=>{const l=COORDS.filter(c=>c.series==='ひみつのアイプリ'&&c.key.indexOf(':')<0&&!addedIdsOf([c]).length&&!st(c.key).name);const [a,b2,c3]=[l[3],l[8],l[13]];const now=Date.now();
          S.added=[...S.added,
            {id:'t94q1',series:'ひみつのアイプリ',name:'Q1',coord:a.name,part:'トップス',chara:'',link:a.key,qr:btoa('T94Q1'),photo:'',thumb:'',group:'',ch:false,created:now-3000},
            {id:'t94q2',series:'ひみつのアイプリ',name:'Q2',coord:a.name,part:'シューズ',chara:'',link:a.key,qr:btoa('T94Q2'),photo:'',thumb:'',group:'',ch:false,created:now-2000},
            {id:'t94p',series:'',name:'',coord:b2.name,part:'絵',chara:'',link:b2.key,qr:'',photo:'',thumb:qrDataUrl('T94PIC'),group:'',ch:false,created:now-1000},
            {id:'t94n',series:'おねがいアイプリ',name:'テスト新規94',coord:'テスト新規94',part:'カード',chara:'',link:'',qr:btoa('T94N'),photo:'',thumb:'',group:'',ch:false,created:now}];
          cacheAdded();build();setC(COORD_BY[c3.key],{name:'テスト名94'});return [a.key,b2.key,c3.key]})()""")
        kq,kp,kn=keys
        await pg.click('#seg [data-k="ついか"]');await pg.wait_for_timeout(400)
        r=await E("""(()=>{const t=[...document.querySelectorAll('#mktabs [data-mk]')];return {chips:t.map(b=>b.innerText.replace(/\\s+/g,' ').trim()),h:t.map(b=>Math.round(b.getBoundingClientRect().height)),
          grp:!!$('grpbtn'),trash:(()=>{const r=$('totrash').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),Math.round(r.right)]})(),over:document.documentElement.scrollWidth>innerWidth,
          keys:shown.map(c=>c.key)}})()""")
        ck('ついか：チップ［すべて］［新規］［編集した公式］と数',r['chips']==['すべて %d'%(n0[0]+4),'新規 %d'%(n0[1]+1),'編集した公式 %d'%(n0[0]-n0[1]+3)],[r['chips'],n0])
        ck('チップとごみ箱は44px以上・はみ出さない',min(r['h'])>=44 and r['trash'][0]>=44 and r['trash'][1]>=44 and r['trash'][2]<=390 and not r['over'],[r['h'],r['trash'],r['over']])
        ck('ついかでは だんのボタンを出さない',not r['grp'])
        ck('すべて：新規と編集した公式がぜんぶ・新しい順（時刻のない名前変更はうしろ）',r['keys'][:3]==[await E("COORD_OF_ITEM['mine:t94n']"),kp,kq] and kn in r['keys'],r['keys'][:5])
        pills=await E("""(()=>{const o={};document.querySelectorAll('#list .card').forEach(t=>{const c=shown[+t.dataset.i];const p=t.querySelector('.chg');o[c.key]=p?p.innerText.replace(/\\s+/g,' ').trim():''});return o})()""")
        nk=await E("COORD_OF_ITEM['mine:t94n']")
        ck('タイルの内訳：新規・QR追加(2)・画像変更・名前変更',pills.get(nk)=='新規' and pills.get(kq)=='QR追加(2)' and pills.get(kp)=='画像変更' and pills.get(kn)=='名前変更',pills)
        await pg.screenshot(path=_os.path.join(TMP,'t94_mine.png'))
        await pg.click('#mktabs [data-mk="new"]');await pg.wait_for_timeout(250)
        r=await E("[shown.map(c=>c.key),shown.every(isNewCard)]")
        ck('新規だけ',r[1] and nk in r[0] and len(r[0])==n0[1]+1,r)
        await pg.click('#mktabs [data-mk="edit"]');await pg.wait_for_timeout(250)
        r=await E("[shown.map(c=>c.key),shown.some(isNewCard)]")
        ck('編集した公式だけ（公式の名前変更もふくむ）',not r[1] and all(k in r[0] for k in [kq,kp,kn]) and len(r[0])==n0[0]-n0[1]+3,[r[0][:4],len(r[0]),r[1]])
        await pg.screenshot(path=_os.path.join(TMP,'t94_edit.png'))
        # ほかのシリーズでは内訳を出さない
        ck('ほかのシリーズのタイルには内訳が出ない',await E("(()=>{U.ser='ひみつのアイプリ';refresh();const n=document.querySelectorAll('#list .chg').length;U.ser='ついか';refresh();return n})()")==0)
        # コーデ画面：内訳チップ・変更をリセット
        await E(f"(()=>{{const i=shown.findIndex(c=>c.key==='{kq}');openView(i)}})()");await pg.wait_for_timeout(300)
        r=await E("""(()=>{const a=$('vadd'),t=$('vreset');return {chips:[...document.querySelectorAll('#view .vmine')].map(x=>x.textContent),add:a.getAttribute('aria-label'),reset:t?t.textContent.trim():'',h:t?Math.round(t.getBoundingClientRect().height):0,
          after:!!t&&t.parentElement===$('view').lastElementChild&&$('view').lastElementChild.previousElementSibling.classList.contains('steps'),trash:!!$('vtrash'),pen:!!$('vpen')}})()""")
        ck('コーデ画面：内訳（ボタンに見えない1行）「じぶんで：QR追加(2)」',r['chips']==['じぶんで：QR追加(2)'],r['chips'])
        ck('［変更をリセット］は いちばん下（まえ／つぎ の下・44px）・QR の見出しに ＋（QR追加）・公式はごみ箱ボタンなし',r['add']=='QR追加' and r['reset']=='変更をリセット' and r['h']>=44 and r['after'] and not r['trash'],r)
        ck('画像の ✎ がある',r['pen'],r)
        await pg.screenshot(path=_os.path.join(TMP,'t94_view.png'))
        vpos0=await E("$('view').querySelector('.vpos').textContent")
        await pg.click('#vreset');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,[...document.querySelectorAll('#sheet .vmine')].map(x=>x.textContent),$('sheet').innerText.includes('ごみ箱へ')]")
        ck('リセットの確認シート（内訳つき）',r[0]=='このカードの変更をリセットする？' and r[1]==['じぶんで：QR追加(2)'] and r[2],r)
        await pg.click('#rsn');await pg.wait_for_timeout(250)
        ck('やめる → なにもかわらない',await E(f"!$('scrim').classList.contains('open')&&!!editsOf(COORD_BY['{kq}'])"))
        await pg.click('#vreset');await pg.wait_for_timeout(250);await pg.click('#rsy');await pg.wait_for_timeout(400)
        r=await E(f"[editsOf(COORD_BY['{kq}']),'t94q1' in S.trash&&'t94q2' in S.trash,$('view').classList.contains('open'),U.vkey==='{kq}',!$('vreset'),$('toast').classList.contains('act')]")
        ck('リセット → QRはごみ箱へ・コーデ画面は開いたまま・もとにもどす つき',r[0] is None and r[1:]==[True,True,True,True,True],r)
        ck('リセットしても上の番号はとばない（一覧から外れても いまの場所に）',await E("$('view').querySelector('.vpos').textContent")==vpos0,vpos0)
        await pg.click('#toast .tact');await pg.wait_for_timeout(400)
        ck('もとにもどす → QR追加(2) にもどる',await E(f"(editsOf(COORD_BY['{kq}'])||{{}}).qr")==2 and await E("!!$('vreset')"))
        # 名前変更のリセット
        await E(f"openRelKey('{kn}')");await pg.wait_for_timeout(300)
        await pg.click('#vreset');await pg.wait_for_timeout(250);await pg.click('#rsy');await pg.wait_for_timeout(400)
        r=await E(f"[st('{kn}').name||'',nameOf(COORD_BY['{kn}'])===COORD_BY['{kn}'].name]")
        ck('名前変更のリセット → 公式の名前にもどる',r==['',True],r)
        await pg.click('#toast .tact');await pg.wait_for_timeout(300)
        ck('もとにもどす → 名前ももどる',await E(f"st('{kn}').name")=='テスト名94')
        # 新規カード：このカードをごみ箱へ（23a いちばん下）
        await E(f"openRelKey('{nk}')");await pg.wait_for_timeout(300)
        r=await E("[[...document.querySelectorAll('#view .vmine')].map(x=>x.textContent),!!$('vtrash')&&$('vtrash').parentElement===$('view').lastElementChild,!$('vreset')]")
        ck('新規：内訳「じぶんで入れたカード」・いちばん下に［このカードをごみ箱へ］',r==[['じぶんで入れたカード'],True,True],r)
        await E("closeView()")
        # 内訳のピルは ついか の中だけ（お気に入りに移ったら出ない）
        await E(f"setC(COORD_BY['{kq}'],{{fav:true}})");await pg.wait_for_timeout(200)
        r=await E("(()=>{U.ser='ついか';U.tab='coords';refresh();const a=document.querySelectorAll('#list .chg').length;U.tab='fav';refresh();return [a,document.querySelectorAll('#list .chg').length,document.querySelectorAll('#list .card').length]})()")
        ck('お気に入りに移ったら内訳のピルは出ない',r[0]>0 and r[1]==0 and r[2]>0,r)
        # お気に入りで＋ → 保存 → もどる：移らず［見る］→ 図鑑のそのカードへ（マイキャラ画面にいたときも）
        await E(f"(()=>{{U.ser='マイキャラ';U.tab='fav';refresh();const c=COORD_BY['{kp}'];shown=[c];openView(0);U.revealKey=c.key}})()");await pg.wait_for_timeout(300)
        await pg.click('#vclose');await pg.wait_for_timeout(300)
        r=await E("[U.tab,$('toast').classList.contains('act'),($('toast').querySelector('.tact')||{}).textContent||'']")
        ck('お気に入り：もどる → 移らず［見る］つきのお知らせ',r[0]=='fav' and r[1] and '見る' in r[2],r)
        tt=await E("$('toast').querySelector('span').textContent")
        ck('お知らせは入れた場所で言う（「ひみつ・○だん に入れました」）',tt.startswith('ひみつ') and tt.endswith('に入れました'),tt)
        await pg.click('#toast .tact');await pg.wait_for_timeout(500)
        r=await E(f"(()=>{{const t=[...document.querySelectorAll('#list .card')].find(t=>shown[+t.dataset.i]&&shown[+t.dataset.i].key==='{kp}');const rc=t&&t.getBoundingClientRect();return [U.tab,U.ser,!!t,!!t&&t.classList.contains('flash'),!!rc&&rc.top>=0&&rc.bottom<=innerHeight,!!document.querySelector('#hd #seg')]}})()")
        ck('［見る］→ 図鑑のそのカードの場所へ（画面も図鑑に）',r[0]=='coords' and r[1]!='マイキャラ' and r[2] and r[3] and r[4] and r[5],r)
        await E("U.ser='ついか';U.mineKind='';refresh()")
        # 360px のはば：チップがごみ箱に重ならない・よこにはみ出さない
        await pg.set_viewport_size({'width':360,'height':640});await pg.wait_for_timeout(300)
        r=await E("(()=>{const t=[...document.querySelectorAll('#mktabs [data-mk]')].map(b=>b.getBoundingClientRect()),g=$('totrash').getBoundingClientRect();return [Math.round(Math.max(...t.map(x=>x.right))),Math.round(g.left),Math.round(g.right),document.documentElement.scrollWidth>innerWidth,t.every(x=>x.height>=44)]})()")
        ck('360px：チップがごみ箱に重ならない・はみ出さない',r[0]<=r[1] and r[2]<=360 and not r[3] and r[4],r)
        await pg.screenshot(path=_os.path.join(TMP,'t94_360.png'))
        await pg.set_viewport_size({'width':390,'height':844});await pg.wait_for_timeout(200)
        # 文言・使ったのスタンプなし
        r=await E("[$('fab').getAttribute('aria-label'),document.querySelectorAll('.stamp,.card.done').length]")
        ck('＋のなまえは「カード追加」・「使った」のスタンプがない',r==['カード追加',0],r)
        await pg.click('#fab');await pg.wait_for_timeout(300)
        ck('＋のシートの見出しは「QR追加」',await E("document.querySelector('#sheet h3').textContent")=='QR追加')
        await E("closeSheet()")
        ck('エラーなし',not errs,errs)
        await b.close()
    bad=[n for n,o in OK if not o]
    print('ぜんぶ ○' if not bad else 'だめ：'+'・'.join(bad))
    print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
asyncio.run(main())
