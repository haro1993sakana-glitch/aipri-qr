# 41a（2026-12-25d）：手でつなぐ 関連カード（＋関連カードを追加）。本物の GAS の関数（にせのシート）に つないで、保存 → 読みなおしまで。390×844・タッチあり
import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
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
GAS=open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','gas','コード.gs'),encoding='utf-8').read()
BRIDGE="""(()=>{const {g,fake}=loadGas(window.__GAS_CODE);window.__G=g;window.__F=fake;
  (window.__REAL||[]).forEach(a=>g.addQr(Object.assign({},a,{photo:''})));
  g.saveItem('OA1-001',{fav:true,tags:['すき','順:fav:1','イベント:クリスマス','曲:ソングA','チャンス']});
  g.saveItem('OA1-002',{fav:true,tags:['順:fav:2']});
  g.saveItem('sys:trash',{tags:[]});
  window.__mig=g.migrateToV2();
  const V2=['getState','getStateV2','getThumbs','addQrsV2','saveItem','saveCardV2','saveList','saveCounts','saveCountsV2','addQr','addQrV2','deleteQr','deleteQrV2','trashV2','exportAll'];
  const old=window.google.script.run;window.__v2calls=[];
  const mk=(ok,ng)=>new Proxy({},{get:(t,k)=>k==='withSuccessHandler'?f=>mk(f,ng):k==='withFailureHandler'?f=>mk(ok,f):(...a)=>{
    if(!V2.includes(k)){old.withSuccessHandler(r=>ok&&ok(r)).withFailureHandler(e=>ng&&ng(e))[k](...a);return}
    window.__v2calls.push(k);setTimeout(()=>{try{const r=g[k](...JSON.parse(JSON.stringify(a)));ok&&ok(JSON.parse(JSON.stringify(r===undefined?null:r)))}catch(e){ng&&ng(e)}},5)}});
  window.google.script.run=mk(null,null);
  window.__row=(t,id)=>{const d=fake.sheets[t]._d,h=d[0],r=d.find(x=>String(x[0])===String(id));return r?Object.fromEntries(h.map((c,i)=>[c,r[i] instanceof Date?'D:'+r[i].getTime():r[i]])):null};
  window.__snap=t=>JSON.stringify(fake.sheets[t]._d);
})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        await pg.add_init_script(path=LIB+'/gasfake.js');await pg.add_init_script('window.__GAS_CODE='+json.dumps(GAS));await pg.add_init_script(BRIDGE)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("DB.v===2&&COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        # w1 グミ・w2 レモン・w3 名前なし・w4 名前なし・w5 グミ（自動で出る）・マイコーデ1つ
        await E("""(async()=>{const W=(id,coord,chara)=>({id,series:'マイキャラ',name:'テストA',coord,part:'フレコ',chara,link:'',qr:btoa('FC-'+id),photo:'',thumb:''});
          for(const o of [W('w1','グミの服','テストA'),W('w2','レモンの服','いのり'),W('w3','','みつき'),W('w4','','テストA'),W('w5','グミの服コーデ','いのり'),
            {id:'m1',series:'マイコーデ',name:'ミント トップス',coord:'ミント',part:'トップス',chara:'テストA',link:'',qr:btoa('MY-1'),photo:'',thumb:'',group:'マイコーデ'},
            {id:'m2',series:'マイコーデ',name:'ミント シューズ',coord:'ミント',part:'シューズ',chara:'テストA',link:'',qr:btoa('MY-2'),photo:'',thumb:'',group:'マイコーデ'}])await gs('addQr',o);
          await pull()})()""")
        idle="()=>!Object.keys(queue).length"
        SEC="(s=>[...document.querySelectorAll(s+' .rel')].map(x=>[x.querySelector('b').textContent,[...x.querySelectorAll('.relc')].map(b=>b.dataset.rel)]))"
        man=lambda l:next((x[1] for x in l if x[0]=='つないだカード'),[])
        async def scan(k):
            await E("k=>openScan(scanOf(k))",k);await pg.wait_for_timeout(200);return await E(SEC+"('#zoom')")
        async def pick(k):
            i=await E("k=>{const b=[...document.querySelectorAll('#rplist .rpi')].find(b=>b.getAttribute('aria-label').startsWith(k));b.scrollIntoView({block:'center'});return b.dataset.i}",k)
            await pg.wait_for_timeout(120);await pg.tap(f'#rplist [data-i="{i}"]');await pg.wait_for_timeout(120)
        # ---- 1. 名前なしどうしは 自動で つながらない・ボタンは いつもある
        r=await scan('FC:w3');bx=await E("(()=>{const r=document.querySelector('#zoom [data-reladd]').getBoundingClientRect();return [r.width,r.height]})()")
        ck('コーデ名なし：自動の関連は 出ない・［関連カードを追加］は ある（44px）',r==[] and bx[1]>=44,[r,bx])
        # ---- 2. えらぶ シート
        await E("document.querySelector('#zoom [data-reladd]').scrollIntoView({block:'center'})");await pg.wait_for_timeout(100);await pg.tap('#zoom [data-reladd]');await pg.wait_for_timeout(300)
        r=await E("[[...document.querySelectorAll('#rplist .rpi')].slice(0,1).map(b=>b.getAttribute('aria-label'))[0],$('rpok').disabled,[...$('rpseg').children].map(b=>b.textContent),[...document.querySelectorAll('#rplist .rpi')].some(b=>b.getAttribute('aria-label')==='なまえなし・みつき')]")
        ck('シート：Web が 先・まだ おせない・じぶんは 出ない',r[1] and r[2]==['ぜんぶ','Web','コーデ','図鑑'] and not r[3],r)
        for w,h in ((390,844),(375,667),(320,640)):
            await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(150)
            r=await E("(()=>{const R=s=>document.querySelector(s).getBoundingClientRect(),o=R('#rpok'),l=R('#rplist'),q=R('#rpseg');return [o.bottom<=innerHeight,o.height>=44,l.bottom<=o.top,q.bottom<=l.top,l.height,[...document.querySelectorAll('#rpseg button')].every(b=>{const r=b.getBoundingClientRect();return r.height>=44&&r.width>=44&&b.scrollWidth<=b.clientWidth+1}),$('sheet').scrollWidth<=$('sheet').clientWidth]})()")
            ck(f'{w}×{h}：さがす・一覧・ボタンが 1画面・重ならない',all(r[:4]) and r[4]>=220 and r[5] and r[6],r)
        await pg.set_viewport_size({'width':390,'height':844})
        await pg.fill('#rpq','レモンの服');await pg.wait_for_timeout(200);await pick('レモンの服');await pg.tap('.sxw:has(#rpq) .sx');await pg.wait_for_timeout(200)
        await pick('グミの服・テストA');await pg.screenshot(path=_os.path.join(TMP,'t116_pick.png'))
        await pg.tap('#rpseg [data-k="mix"]');await pg.wait_for_timeout(150);await pick('ミント・')
        await pg.tap('#rpseg [data-k="dex"]');await pg.wait_for_timeout(150);await pg.fill('#rpq','OA1-003');await pg.wait_for_timeout(200);nm=await E("COORD_BY['OA1-003'].name");await pick(nm)
        await pg.fill('#rpq','');await pg.tap('#rpseg [data-k=""]');await pg.wait_for_timeout(150)
        ck('さがしても・切りかえても えらんだ印は のこる',await E("[document.querySelectorAll('#rplist .rpi.on').length>=3,$('rpok').textContent]")==[True,'4まい つなぐ'],await E("$('rpok').textContent"))
        await pg.tap('#rpok');await pg.wait_for_timeout(300)
        mk=await E("COORDS.find(c=>c.series==='マイコーデ'&&c.name==='ミント').key");want=sorted(['FC:w2','FC:w1',mk,'OA1-003'])
        r=await E(SEC+"('#zoom')");ck('その場で「つないだカード」に 出る',sorted(man(r))==want and await E("SCAN.key")=='FC:w3',r)
        await E("document.querySelector('#zoom .relman').scrollIntoView({block:'center'})");await pg.screenshot(path=_os.path.join(TMP,'t116_rel.png'))
        # ---- 3. 記録は 片方だけ・シートに 保存・読みなおしても のこる・両方から 出る
        await pg.wait_for_function(idle);r=await E("[Object.keys(S.items).filter(k=>S.items[k].rel),JSON.parse(__row('user_cards','FC:w3').extra_json).rel]");ck('記録は 片方の行だけ・user_cards に 保存',r[0]==['FC:w3'] and sorted(r[1])==want,r)
        await E("closeZoom()");await E("pull()");await pg.wait_for_timeout(200)
        for k in ('FC:w1','FC:w2',mk):
            r=await scan(k);ck('読みなおしたあと、あいてからも 出る '+k,man(r)==['FC:w3'],r)
        await E("closeZoom();shown=[COORD_BY['OA1-003']];openView(0)");r=await E(SEC+"('#view')");ck('図鑑の コーデ画面にも',man(r)==['FC:w3'],r)
        await E("document.querySelector('#view .relman').scrollIntoView({block:'center'})");await pg.tap('#view .relman .relc');await pg.wait_for_timeout(300);ck('おすと そのカードの QR',await E("$('zoom').classList.contains('open')&&$('zoom').dataset.fc")=='w3');await E("closeZoom()")
        # ---- 4. 自動で 出ているもの・つづけて スキャンの とちゅう
        await scan('FC:w1');await E("openRelPick(SCAN)");await pg.wait_for_timeout(200)
        r=await E("[document.querySelector('#rplist .rpi').getAttribute('aria-pressed'),[...document.querySelectorAll('#rplist .auto')].map(b=>b.getAttribute('aria-label')).slice(0,3)]");ck('つないであるものが 先頭・自動のものは「もう出ています」',r[0]=='true' and 'グミの服コーデ・もう出ています' in r[1],r)
        await pick('グミの服コーデ');ck('自動のものは おしても かわらない',await E("$('rpok').disabled"));await pg.screenshot(path=_os.path.join(TMP,'t116_auto.png'));await pg.tap('#rpc');await pg.wait_for_timeout(200)
        await E("closeZoom()");await scan(mk);await pg.tap('#runn');await pg.wait_for_timeout(100);await E("openRelPick(SCAN)");await pg.wait_for_timeout(200);await pick('レモンの服');await pg.tap('#rpok');await pg.wait_for_timeout(300)
        r=[await E("$('runc').textContent.replace(/\\s+/g,' ')"),man(await E(SEC+"('#zoom')"))];ck('つづけて スキャンの とちゅうで つないでも、QR の 場所は そのまま',r[0].startswith('2 / 2') and sorted(r[1])==['FC:w2','FC:w3'],r);await E("closeZoom()")
        # ---- 5. 外す：記録を もっていない ほうから 外しても 両方から 消える・ほかは のこる
        await pg.wait_for_function(idle);await scan('FC:w2');await E("openRelPick(SCAN)");await pg.wait_for_timeout(200);await pick('なまえなし・みつき');ck('ボタンは「1まい 外す」',await E("$('rpok').textContent")=='1まい 外す');await pg.tap('#rpok');await pg.wait_for_timeout(300)
        r=man(await E(SEC+"('#zoom')"));await pg.wait_for_function(idle);await E("closeZoom()");await E("pull()");r2=man(await scan('FC:w3'));ck('あいてからも 消える・ほかは のこる',r==[mk] and sorted(r2)==sorted(['FC:w1',mk,'OA1-003']),[r,r2]);await E("closeZoom()")
        # ---- 6. ごみ箱：出ないだけ。もどすと また 出る
        await E("deleteAdded(['w1'])");await pg.wait_for_timeout(300);a=man(await scan('FC:w3'));await E("closeZoom();restoreTrash(['w1'])");await pg.wait_for_timeout(500);c=man(await scan('FC:w3'));ck('ごみ箱に入れると 出ない・もどすと 出る','FC:w1' not in a and 'FC:w1' in c,[a,c]);await E("closeZoom()")
        # ---- 7. お気に入りなど ほかの記録を かえても のこる・前のしくみ（v1）でも もどせる
        await E("setC(COORD_BY['OA1-003'],{fav:true});setRank('mc','FC:w3',5)");await pg.wait_for_function(idle);await E("pull()");ck('ならべかえても つながりは のこる',len(await E("[...relLinks('FC:w3')]"))==3)
        r=await E("(()=>{const o={rel:['MC:マイコーデ|あ、い','FC:x'],tags:['すき']};const d=legacyDecode(legacyEncode(o));return [d,legacyEncode(o).tags.some(t=>/[、,]/.test(t))]})()");ck('v1 の形でも おなじに もどる',r[0]=={'rel':['MC:マイコーデ|あ、い','FC:x'],'tags':['すき']} and not r[1],r)
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
