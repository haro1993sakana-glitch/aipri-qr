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
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL+';window.__extraCards='+json.dumps(extra,ensure_ascii=False))
        await pg.add_init_script(path=FIX+'/gasmock_t65.js')
        errs=[];pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
        pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type=='error' and 'Failed to load' not in m.text and 'ERR_' not in m.text else None)
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        five=await pg.evaluate("""poolOf('おねがいアイプリ').filter(c=>c.group==='5だん').map(c=>[c.key,isSpecial(c)])""")
        print('5だん',five)
        base=[k for k,sp in five if not sp]; sp=[k for k,sp in five if sp]
        cele="(()=>{const e=document.querySelector('.cele');return e?[...e.querySelectorAll('.ct,.cs,.cn')].map(x=>x.textContent).join(' | '):null})()"
        async def own(keys,on=True):
            await pg.evaluate("""([ks,on])=>{const m={},info={};ks.forEach(k=>{const c=COORD_BY[k];c.ownIds.forEach(id=>m[id]=on?Math.max(1,cnt(id)):0);Object.assign(info,ownInfo(c))});setCounts(m,info)}""",[keys,on])
            await pg.wait_for_timeout(500)
        await own(base[:-1]);print('1こ足りない ->',await pg.evaluate(cele))
        await own(base[-1:]);print('さいごの1こ ->',await pg.evaluate(cele))
        await pg.screenshot(path='/tmp/t67_comp.png')
        await pg.wait_for_timeout(4200);print('自動で閉じる ->',await pg.evaluate(cele))
        await own(sp[:-1]);print('パラレル1こ足りない ->',await pg.evaluate(cele))
        await own(sp[-1:]);await pg.wait_for_timeout(700);print('パラレルさいご ->',await pg.evaluate(cele))
        await pg.screenshot(path='/tmp/t67_perfect.png')
        await pg.click('.cele');await pg.wait_for_timeout(400);print('タップで閉じる ->',await pg.evaluate(cele))
        # ダブり（+1）では出ない
        await pg.evaluate("""(()=>{const c=COORD_BY['OA5-001'];setCounts({[c.ownIds[0]]:cnt(c.ownIds[0])+1},ownInfo(c))})()""");await pg.wait_for_timeout(500)
        print('ダブり+1 ->',await pg.evaluate(cele))
        # 1こはずして、つけなおすとまた出る
        await own(base[:1],False);print('はずす ->',await pg.evaluate(cele))
        await own(base[:1]);print('つけなおす ->',await pg.evaluate(cele))
        await pg.wait_for_timeout(5000)
        # 画面のボタン（もってない／もってる）からでも出るか：ひみつのアイプリの小さいグループで
        g=await pg.evaluate("""(()=>{const gs={};poolOf('ひみつのアイプリ').forEach(c=>{if(c.ownIds.length&&!isSpecial(c))(gs[c.group]=gs[c.group]||[]).push(c.key)});const e=Object.entries(gs).sort((a,b)=>a[1].length-b[1].length)[0];return e})()""")
        print('ひみつのグループ',g[0],len(g[1]))
        await own(g[1][:-1])
        await pg.evaluate("""(k=>{U.ser='ひみつのアイプリ';refresh();shown=[COORD_BY[k]];openView(0)})(%s)"""%json.dumps(g[1][-1],ensure_ascii=False));await pg.wait_for_timeout(400)
        btn=await pg.evaluate("""(()=>{const b=document.querySelector('#view #op')||document.querySelector('#view #otog');if(!b)return 'nobtn';b.click();return b.id})()""")
        await pg.wait_for_timeout(500);print('画面のボタン',btn,'->',await pg.evaluate(cele))
        await pg.screenshot(path='/tmp/t67_view.png')
        await pg.wait_for_timeout(4500)
        # 編集モードで一覧のカードをタップしたとき（4だん：のこり1こにしてからタップ）
        await pg.evaluate("""(()=>{closeView();U.ser='おねがいアイプリ';U.grp='4だん';U.editing=true;U.tab='coords';refresh()})()""");await pg.wait_for_timeout(400)
        four=await pg.evaluate("""poolOf('おねがいアイプリ').filter(c=>c.group==='4だん'&&!isSpecial(c)&&c.ownIds.length).map(c=>c.key)""")
        tgt=await pg.evaluate("""(ks=>shown.find(c=>ks.includes(c.key)).key)(%s)"""%json.dumps(four))
        await own([k for k in four if k!=tgt]);await pg.wait_for_timeout(4200)
        i=await pg.evaluate("""(k=>shown.findIndex(c=>c.key===k))(%s)"""%json.dumps(tgt))
        await pg.click('.card[data-i="%d"]'%i);await pg.wait_for_timeout(600)
        print('編集モードでタップ ->',await pg.evaluate(cele),'/ 4だん',len(four),tgt)
        await pg.screenshot(path='/tmp/t67_edit.png')
        print('errors',errs, await pg.evaluate("ls.get('aipri5-errlog',[]).slice(-3)"))
        await b.close()
asyncio.run(main())
