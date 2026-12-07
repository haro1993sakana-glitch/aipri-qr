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
        async def view(k):
            await pg.evaluate("""(k=>{const c=COORD_BY[k];U.ser=c.series;refresh();shown=[c];openView(0)})(%s)"""%J(k));await pg.wait_for_timeout(300)
        async def info():
            return await pg.evaluate("""(()=>{const a=document.querySelector('#vmeru'),b=document.querySelector('#vsell');return {href:a?decodeURIComponent(a.getAttribute('href')):null,sell:b?b.textContent:null}})()""")
        # 1) もってないカード：さがすだけ
        await view('OA5-017');print('OA5-017 0まい',await info())
        # 2) 2まい（ダブり）→ ダブりを出品
        await pg.evaluate("""(()=>{const c=COORD_BY['OA5-017'];setCounts({[c.ownIds[0]]:2},ownInfo(c))})()""");await pg.wait_for_timeout(5200)
        await view('OA5-017');print('OA5-017 2まい',await info())
        await pg.screenshot(path='/tmp/t68_view.png')
        await pg.click('#vsell');await pg.wait_for_timeout(400)
        r=await pg.evaluate("""({t:$('mt').value,tn:$('mtn').textContent,d:$('md').value,sold:decodeURIComponent(document.querySelector('.row a.mbtn').getAttribute('href')),sell:document.querySelector('.row a.ok').getAttribute('href')})""")
        print('title',r['t'],r['tn']);print('desc----\n'+r['d']+'\n----');print('sold',r['sold']);print('sell',r['sell'])
        await pg.screenshot(path='/tmp/t68_sheet.png')
        await pg.click('.mcopy[data-k="mt"]');await pg.wait_for_timeout(300)
        print('clip title ->',await pg.evaluate("navigator.clipboard.readText()"),'| btn',await pg.evaluate("document.querySelector('.mcopy[data-k=\"mt\"]').textContent"))
        await pg.fill('#md',r['d']+'\n値下げ不可です');await pg.click('.mcopy[data-k="md"]');await pg.wait_for_timeout(300)
        print('clip desc 末尾 ->',repr((await pg.evaluate("navigator.clipboard.readText()"))[-12:]))
        await pg.evaluate("closeSheet()")
        # 3) パラレル・グミのシークレット・ひみつ
        for k in ['OA5-017P','OG3-004','OG1-004','OA1-020P']:
            if await pg.evaluate("!!COORD_BY[%s]"%J(k)):
                l=await pg.evaluate("""(k=>{const c=COORD_BY[k];const o=meruListing(c);return [meruWords(c),o.title,o.title.length]})(%s)"""%J(k));print(k,l)
        hk=await pg.evaluate("""(()=>{const c=COORDS.find(c=>c.series==='ひみつのアイプリ'&&/^AP\\d-\\d+$/.test(c.key));const p=COORDS.find(c=>c.series==='ひみつのアイプリ'&&/P$/.test(c.key));return [c.key,meruWords(c),meruListing(c).title,p?p.key:'',p?meruWords(p):'']})()""");print('ひみつ',hk)
        pm=await pg.evaluate("""(()=>{const c=COORDS.find(c=>c.series==='ワッチャプリマジ'&&c.ownIds.length);return c?[c.key,meruOk(c),meruWords(c)]:null})()""");print('プリマジ',pm)
        mine=await pg.evaluate("""COORDS.filter(c=>MINE_SERS.includes(c.series)||c.series==='アイプリバース').some(meruOk)""");print('マイコーデ・バースに出る？',mine)
        # 4) まとめ売り：ダブりを40こ作る（多いときは「ほか◯枚」）
        await pg.evaluate("""(()=>{const l=poolOf('おねがいアイプリ').filter(c=>c.ownIds.length===1).slice(0,40);const m={},info={};l.forEach((c,i)=>{m[c.ownIds[0]]=i%3?2:4;Object.assign(info,ownInfo(c))});setCounts(m,info)})()""");await pg.wait_for_timeout(5500)
        await pg.evaluate("""(()=>{closeView();U.ser='おねがいアイプリ';U.grp='__all';U.f.own='dup';U.tab='coords';refresh()})()""");await pg.wait_for_timeout(400)
        print('bar',await pg.evaluate("document.querySelector('.merubar')?document.querySelector('.merubar').textContent:null"),'shown',await pg.evaluate("shown.length"))
        await pg.screenshot(path='/tmp/t68_list.png')
        await pg.click('#merubulk');await pg.wait_for_timeout(400)
        r=await pg.evaluate("""({h:document.querySelector('#sheet h3').textContent,t:$('mt').value,d:$('md').value,n:$('mdn').textContent})""")
        print('bulk',r['h'],'|',r['t'],'|',r['n']);print(r['d'][:260]+'\n...\n'+r['d'][-200:])
        await pg.screenshot(path='/tmp/t68_bulk.png')
        print('errors',errs, await pg.evaluate("ls.get('aipri5-errlog',[]).slice(-3)"))
        await b.close()
asyncio.run(main())
