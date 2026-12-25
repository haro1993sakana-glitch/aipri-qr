import os as _os,json,re
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
HERE=_os.path.dirname(_os.path.abspath(__file__));LIB=_os.path.join(HERE,'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 43a（2026-12-25f）：図鑑に まとめて入れる（本物の GAS の コードに つなぐ）・画像から QR・パーツ・アイテムの絵を わける（実物 6まい tests/fixtures/dex）。390×844・タッチあり
import asyncio
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
GAS=open(_os.path.join(HERE,'..','gas','コード.gs'),encoding='utf-8').read()
BRIDGE=re.search(r'BRIDGE="""(.*?)"""',open(_os.path.join(HERE,'t90.py'),encoding='utf-8').read(),re.S).group(1)
FC=FIX+'/dex/'
async def route(r):
    u=r.request.url
    if '/__fc/' in u: return await r.fulfill(path=FC+u.split('/')[-1])
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
OK=[]
def ck(name,cond,info=''):
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info,flush=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        await pg.add_init_script(path=LIB+'/gasfake.js');await pg.add_init_script('window.__GAS_CODE='+json.dumps(GAS));await pg.add_init_script(BRIDGE)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_function("COORDS.length>0&&DB.v===2&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(500)
        F=lambda *n:[{'name':f'a{i}.jpg','mimeType':'image/jpeg','buffer':open(FC+f'a{i}.jpg','rb').read()} for i in n]
        shot=lambda n:pg.screenshot(path=_os.path.join(TMP,'t118_'+n+'.png'))
        wait=lambda:pg.wait_for_function("!ZB.items.some(x=>x.st==='wait')&&!ZB.reading",timeout=90000)
        big="(()=>{const b=[...document.querySelectorAll('#sheet button,#sheet input:not([type=range]):not([type=file])')].filter(x=>x.offsetWidth&&x.getBoundingClientRect().height<43.5);return b.map(x=>x.id||x.className)})()"
        over="(()=>{const s=$('sheet');return s.scrollWidth-s.clientWidth})()"
        # ---- 1. ＋ → まとめて入れる
        await E("U.ser='おねがいアイプリ';refresh()");await pg.click('#fab');await pg.wait_for_selector('#zbent')
        ck('＋に「まとめて入れる」（なんまいでも・44px）',await E("$('zbfile').multiple&&$('zbent').offsetHeight>=44"));await shot('1add')
        await pg.set_input_files('#zbfile',F(1,2,4,5,6)+[{'name':'x.png','mimeType':'image/png','buffer':b'xx'}]);await wait()
        r=await E("ZB.items.map(i=>[i.st,i.kind,i.qs.map(q=>q.part)])")
        ck('5まいの 形と パーツ',r==[['ok','set',['ワンピ','アクセ','シューズ']]]*3+[['ok','card',['カード']],['ok','strip',['','','']],['bad','',[]]],r)
        ck('文字で わかった パーツは「たしかめてね」なし',await E("ZB.items[0].qs.every(q=>!q.guess)&&ZB.items[1].qs.every(q=>!q.guess)"))
        ck('同じ画像の中の 同じQRは 1つだけ',await E("ZB.items[2].qs.map(q=>zbWhy(ZB,ZB.items[2],q))")==['','','アクセと 同じQR'])
        ck('3連の写真：アイテムの絵が 3つ・新しいカードの絵',await E("ZB.items[4].qs.every(q=>q.pic.length>2000)&&ZB.items[0].look.length>4000"))
        await shot('2list');ck('一覧：44px 以上・横に はみ出さない',await E(big)==[] and await E(over)<=0,[await E(big),await E(over)])
        # ---- 2. どの カード？（公式に 足す・新しいカード）
        tg=await E("zbPool().find(c=>c.series==='おねがいアイプリ'&&baseChara(c.chara)==='いのり'&&c.name.length>4&&!c.parts.length&&!c.cardQrs.length).key");nm=await E("k=>COORD_BY[k].name",tg);n0=await E("COORDS.length")
        await pg.click('#zbok');await pg.wait_for_selector('#zbneu');await shot('3pick');ck('えらぶ画面：44px・はみ出さない',await E(big)==[] and await E(over)<=0,[await E(big),await E(over)])
        await pg.click('#zbneu');await pg.wait_for_selector('#zbn');await shot('4new');ck('新しいカード：はみ出さない・44px',await E(big)==[] and await E(over)<=0,[await E(big),await E(over)])
        await pg.click('#zbfo');await pg.wait_for_selector('#zbq')
        await pg.click('#zbneu');await pg.fill('#zbn','まっかな コーデ');await pg.click('#zbc [data-v="いのり"]');await pg.click('#zbfo')
        for _ in range(2):
            await pg.wait_for_selector('#zbq');await pg.click('#zbwho [data-w="いのり"]');await pg.fill('#zbq',nm[:4]);await pg.wait_for_timeout(150)
            i=await E("([k])=>[...document.querySelectorAll('#zbpl .rpi')].findIndex(b=>b.querySelector('b').textContent===nameOf(COORD_BY[k]))",[tg]);await pg.click(f'#zbpl .rpi[data-i="{i}"]')
        await pg.wait_for_selector('#zbq');ck('いちど えらんだ カードが はじめに 出る',await E("document.querySelectorAll('#zbpl .rpi').length>=3&&[...document.querySelectorAll('#zbpl .rpi')].slice(0,3).map(b=>b.querySelector('b').textContent)")==['さっきの 新しいカード','まっかな コーデ',nm])
        await pg.click('#zbneu');await pg.fill('#zbn','3れんの カード');await pg.click('#zbfo');await pg.wait_for_selector('#zbl')
        ck('わけかた：公式 1・新しい 3、パーツが まだ',await E("[document.querySelectorAll('.zbg').length,document.querySelectorAll('.zbq.need').length,$('zbok').textContent]")==[4,3,'パーツを えらぶ（3こ）']);await shot('5group')
        ck('わけかた：44px・はみ出さない',await E(big)==[] and await E(over)<=0,[await E(big),await E(over)])
        # ---- 3. パーツと 絵
        await pg.click('#zbok');await pg.wait_for_selector('#zbpo');await shot('6part');await pg.click('#zbpc');await pg.wait_for_selector('#zbrot')
        p0=await E("ZB.items[4].qs[0].pic");await pg.click('#zbrot');await pg.wait_for_timeout(500);await shot('7cut');await pg.click('#zbco');await pg.wait_for_selector('#zbpo')
        ck('絵を まわせる',await E("ZB.items[4].qs[0].pic")!=p0 and await E("ZB.items[4].qs[0].rot")==90)
        for v in ['ワンピ','シューズ','アクセ']:await pg.click(f'#zbpo [data-v="{v}"]');await pg.wait_for_timeout(120)
        await pg.wait_for_selector('#zbl');t=await E("$('zbok').textContent");ck('入れる 数（3+3+2+1+3）',t=='QRを 12こ 入れる',t);await shot('8ready')
        # ---- 4. 保存：1かいめは とちゅうで 電波が 切れる → もう一度で 2重に ならない
        await E("(()=>{const o=__G.addQrsV2;let n=0;__G.addQrsV2=(...a)=>{if(++n===2)throw new Error('でんぱ');return o(...a)}})()");s0=await E("S.added.length")
        await pg.click('#zbok');await pg.wait_for_function("!ZB.busy");ck('電波が 切れたら のこる・わけが 出る',await E("!!ZB&&ZB.items.some(x=>x.st==='ok')&&$('zbst').textContent.includes('電波')"),await E("$('zbst').textContent"));await shot('9ng')
        await pg.click('#zbok');await pg.wait_for_function("!ZB||!ZB.busy&&!ZB.items.some(x=>x.st==='ok')");await pg.wait_for_timeout(300)
        ck('もう一度で ぜんぶ（QR 12＋絵 3）・2重なし',await E("[S.added.length,new Set(S.added.map(a=>a.id)).size]")==[s0+15,s0+15],await E("S.added.length")-s0)
        chk="""k=>{const c=COORD_BY[k],f=n=>COORDS.filter(x=>isNewCard(x)&&x.name===n);return {off:[c.cardQrs.filter(hasQr).length,c.parts.filter(hasQr).map(p=>p.part).sort()],n:COORDS.length,red:f('まっかな コーデ').map(x=>[x.chara,x.parts.length,!!coordImg(x)]),san:f('3れんの カード').map(x=>x.parts.map(p=>[p.part,hasArt(p)&&art(p).length>1000])),none:f('名前なし').map(x=>x.parts.length)}}"""
        W={'off':[1,['アクセ','ワンピ']],'n':n0+3,'red':[['いのり',3,True]],'san':[[['ワンピ',True],['シューズ',True],['アクセ',True]]],'none':[3]}
        r=await E(chk,tg);ck('公式は ふえずに QR 3こ・新しいカード 3まい・アイテムの絵つき',r==W,r)
        await E("(async()=>{closeSheet();await pull()})()");await pg.wait_for_timeout(500);r=await E(chk,tg);ck('サーバーから 読みなおしても 同じ',r==W,r)
        await E("k=>{shown=[COORDS.find(x=>x.name==='3れんの カード')];openView(0)}",tg);await pg.wait_for_timeout(300);await shot('10card')
        ck('コーデ画面の QR の下に アイテムの絵',await E("[...document.querySelectorAll('#view .qbox .lb img')].filter(i=>i.naturalWidth>50).length")==3)
        # ---- 5. ごみ箱：QR と 絵が いっしょに（一覧は 1行）
        await E("(()=>{const c=shown[0];window.__id=c.parts[0].addId;deleteAdded([__id])})()");ck('ごみ箱に QR と 絵（一覧は 1つ）',await E("[S.trashRows.filter(a=>a.id===__id||itemPicOf(a)===__id).length,trashList().filter(a=>itemPicOf(a)).length]")==[2,0])
        await E("restoreTrash([__id])");ck('もどすと 絵も もどる',await E("S.added.filter(a=>a.id===__id||itemPicOf(a)===__id).length")==2)
        # ---- 6. もう いちど 同じ画像 → カードが 自動で きまり、入れる QR は なし
        await E("closeView();ZB=null;openAdd()");await pg.set_input_files('#zbfile',F(4,3));await wait()
        r=await E("[ZB.items[0].to,ZB.items[0].auto,zbOn(ZB,ZB.items[0]).length,ZB.items[1].to]");ck('入っている QR なら カードが 自動で きまる・2重に 入れない',r==[tg,True,0,''],r);await shot('11again')
        await pg.click('#scrim',position={'x':5,'y':5});await E("openAdd()");ck('とじても［つづき］から もどれる',await E("!!$('zbcont')"));await pg.click('#zbcont')
        await pg.set_viewport_size({'width':320,'height':568});await E("drawZb()");ck('320px でも はみ出さない',await E(over)<=0);await shot('12s')
        await pg.click('#zbok');await pg.wait_for_selector('#zbpl');ck('320px えらぶ画面：一覧と ボタンが 見える',await E("$('zbpl').clientHeight>90&&$('zbneu').getBoundingClientRect().bottom<=innerHeight&&$('sheet').scrollWidth<=$('sheet').clientWidth"),await E("$('zbpl').clientHeight"));await shot('13s')
        bad=[n for n,o in OK if not o];print('ng',bad);print('errors',errs if not bad else errs+['ng:'+','.join(bad)]);await b.close()

asyncio.run(main())
