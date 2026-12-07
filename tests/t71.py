import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio,json
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
names={'001':('いのり','スマイルパレードバズリウム'),'004':('フォーチュ','きせきのプリズムバズリウム'),'005':('フォーチュ','きせきのプリズムバズリウム'),'006':('フォーチュ','きせきのプリズムバズリウム'),
 '007':('フォーチュ','ロイヤルフェザー'),'012':('おりびあ','ハッピーサーカス'),'014':('いのり','ふわもこパンダ'),'017':('いのり','アイプリだいすきナンバーワン！'),'020':('あおい','ミラクルダイヤモンドブルー')}
extra=[['OA5-'+n,'おねがいアイプリ','5だん','★★★★',c,nm,'https://aipri.jp/card/img/oa5/OA5-%s_O.webp'%n] for n,(c,nm) in names.items()]
# 使う人が「もってる」にした時にできる行（絵なし）もためす
extra.append(['OA5-020P','おねがいアイプリ','5だん','','','ミラクルダイヤモンドブルー（パラレル）','',99999,1,''])
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL+';window.__extraCards='+json.dumps(extra,ensure_ascii=False))
        await pg.add_init_script(path=FIX+'/gasmock_t65.js')
        errs=[];pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
        pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type=='error' and 'Failed to load' not in m.text and 'ERR_' not in m.text else None)
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        def J(x):return json.dumps(x,ensure_ascii=False)
        acts="[...document.querySelectorAll('#sheet .bact')].map(b=>b.dataset.a+':'+b.querySelector('span').textContent+(b.querySelector('small')?'('+b.querySelector('small').textContent+')':''))"
        # 保存をおそくして、同時にいくつ送っているかを数える
        await pg.evaluate("""(()=>{const o=google.script.run;window.__mx=0;window.__in=0;window.__n=0;
          const mk=(ok,ng)=>new Proxy({},{get:(t,k)=>k==='withSuccessHandler'?f=>mk(f,ng):k==='withFailureHandler'?f=>mk(ok,f):(...a)=>{
            if(k!=='saveItem'){o.withSuccessHandler(r=>ok&&ok(r)).withFailureHandler(e=>ng&&ng(e))[k](...a);return}
            window.__in++;window.__n++;window.__mx=Math.max(window.__mx,window.__in);
            setTimeout(()=>o.withSuccessHandler(r=>{window.__in--;ok&&ok(r)}).withFailureHandler(e=>{window.__in--;ng&&ng(e)})[k](...a),120)}});
          google.script.run=mk(null,null)})()""")
        await pg.evaluate("""(()=>{U.ser='おねがいアイプリ';U.grp='__all';U.f.chara=['ぐみ'];U.tab='coords';refresh()})()""");await pg.wait_for_timeout(300)
        await pg.click('#pickbtn');await pg.wait_for_timeout(200)
        for i in range(5):
            await pg.click('#list .card[data-i="%d"]'%i);await pg.wait_for_timeout(60)
        print('bar',await pg.evaluate("document.querySelector('#pickbar').innerText.replace(/\\n/g,' ')"))
        bar="[...document.querySelectorAll('#pickbar .pacts button')].map(b=>b.dataset.a+(b.disabled?'(×)':'')+(b.getAttribute('aria-pressed')==='true'?'(●)':''))"
        print('bar',await pg.evaluate(bar),'nav',await pg.evaluate("getComputedStyle(document.querySelector('nav.bottom')).display"))
        await pg.screenshot(path='/tmp/t70_menu.png')
        # お気に入り
        await pg.click('#pickbar [data-a="fav"]');await pg.wait_for_timeout(1500)
        await pg.screenshot(path='/tmp/t71_bar.png')
        print('fav',await pg.evaluate("pickedList().map(c=>cstate(c).fav)"),'saves',await pg.evaluate("window.__n"),'max同時',await pg.evaluate("window.__mx"))
        print('bar2',await pg.evaluate(bar))
        # もってる
        await pg.click('#pickbar [data-a="own"]');await pg.wait_for_timeout(600);print('own',await pg.evaluate("pickedList().map(owned)"))
        # リスト：新しいリストをつくって入れる → 外す → 入れる
        await pg.click('#pickbar [data-a="list"]');await pg.wait_for_timeout(200)
        await pg.click('#pln');await pg.wait_for_timeout(200);await pg.fill('#lni','ぐみセット');await pg.click('#lns');await pg.wait_for_timeout(300)
        lid=await pg.evaluate("Object.entries(S.lists).find(([k,v])=>v.name==='ぐみセット')[0]")
        print('list new',await pg.evaluate("S.lists[%s].items.length"%J(lid)))
        await pg.click('#pickbar [data-a="list"]');await pg.wait_for_timeout(200)
        print('list row',await pg.evaluate("[...document.querySelectorAll('#sheet .chk')].map(b=>b.textContent.trim())"))
        await pg.click('#sheet .chk[data-id=%s]'%J(lid));await pg.wait_for_timeout(200);print('list 外す',await pg.evaluate("S.lists[%s].items.length"%J(lid)))
        await pg.click('#sheet .chk[data-id=%s]'%J(lid));await pg.wait_for_timeout(200);print('list 入れる',await pg.evaluate("S.lists[%s].items.length"%J(lid)))
        await pg.screenshot(path='/tmp/t70_list.png')
        await pg.click('#plc');await pg.wait_for_timeout(200)
        # タグ
        await pg.click('#pickbar [data-a="more"]');await pg.wait_for_timeout(200);await pg.click('.bact[data-a="tag"]');await pg.wait_for_timeout(200)
        await pg.fill('#tgi','交換用');await pg.click('#tga');await pg.wait_for_timeout(200);await pg.click('#tgs');await pg.wait_for_timeout(600)
        print('tag つける',await pg.evaluate("pickedList().map(c=>cstate(c).tags.join(','))"))
        await pg.click('#pickbar [data-a="more"]');await pg.wait_for_timeout(200);await pg.click('.bact[data-a="tag"]');await pg.wait_for_timeout(200)
        print('tag opts',await pg.evaluate("[...document.querySelectorAll('#tgo .opt')].map(b=>b.textContent)"))
        await pg.screenshot(path='/tmp/t70_tag.png')
        await pg.click('#tgo .opt[data-t="交換用"]');await pg.wait_for_timeout(100);await pg.click('#tgr');await pg.wait_for_timeout(600)
        print('tag 外す',await pg.evaluate("pickedList().map(c=>cstate(c).tags.join(','))"))
        # メルカリ
        await pg.click('#pickbar [data-a="meru"]');await pg.wait_for_timeout(300)
        print('meru',await pg.evaluate("$('mt').value"));await pg.evaluate("closeSheet()")
        # 60こえらんで、お気に入り → 同時は3つまで。とちゅうで pull しても消えない
        await pg.evaluate("(()=>{U.f.chara=[];U.pick.clear();poolOf('おねがいアイプリ').slice(0,60).forEach(c=>U.pick.add(c.key));refresh();window.__n=0;window.__mx=0})()");await pg.wait_for_timeout(200)
        await pg.click('#pickbar [data-a="fav"]');await pg.wait_for_timeout(100)
        await pg.evaluate("pull()");await pg.wait_for_timeout(200)
        print('60こ直後 fav',await pg.evaluate("pickedList().filter(c=>cstate(c).fav).length"),'待ち',await pg.evaluate("bulkQ.length"))
        await pg.wait_for_timeout(4500)
        print('60こ後 fav',await pg.evaluate("pickedList().filter(c=>cstate(c).fav).length"),'saves',await pg.evaluate("window.__n"),'max同時',await pg.evaluate("window.__mx"),'のこり',await pg.evaluate("bulkQ.length+bulkRun"))
        await pg.evaluate("pull()");await pg.wait_for_timeout(800)
        print('pullのあと fav',await pg.evaluate("pickedList().filter(c=>cstate(c).fav).length"))
        # カードのないもの（マイコーデ・バース）
        await pg.evaluate("(()=>{U.pick.clear();COORDS.filter(c=>c.series==='アイプリバース').slice(0,3).forEach(c=>U.pick.add(c.key));U.ser='アイプリバース';refresh()})()");await pg.wait_for_timeout(200)
        print('バース tools',await pg.evaluate("[...document.querySelectorAll('.tools .fbtn')].map(b=>b.textContent.trim())"),'t4',await pg.evaluate("document.querySelector('.tools').classList.contains('t4')"))
        print('バース bar',await pg.evaluate(bar))
        await pg.click('#pickbar [data-a="more"]');await pg.wait_for_timeout(200);print('バース ほか',await pg.evaluate(acts));await pg.evaluate("closeSheet()")
        await pg.click('#pickbar [data-a="more"]');await pg.wait_for_timeout(200);await pg.click('.bact[data-a="clear"]');await pg.wait_for_timeout(200);print('ぜんぶ外す',await pg.evaluate("[U.picking,U.pick.size]"),await pg.evaluate(bar))
        await pg.click('#pkx');await pg.wait_for_timeout(200);print('やめる',await pg.evaluate("[U.picking,U.pick.size,document.body.classList.contains('picking')]"))
        print('errors',errs, await pg.evaluate("ls.get('aipri5-errlog',[]).slice(-3)"))
        await b.close()
asyncio.run(main())
