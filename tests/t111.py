import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 37a（2026-12-24d）：画像は版だけ同期して中身は IndexedDB。画像 150 まい（1まい 40KB）で
#   はじめて：足りない画像だけ 30 ずつ／2回目の同期：画像は 0／localStorage の控えに画像がない／電波なしで開いても絵が出る／
#   1まいかわったら1まいだけ／消えた画像はスマホからも消える／とちゅうで切れたら つづきから／同期のとちゅうで入れた行が消えない／
#   前の GAS（画像ごと返す）でも同じように使える・控えは小さい／前の控え（画像入り）から入れかわる
import asyncio,json
from playwright.async_api import async_playwright
D=FIX+'/data'
FILES=sorted(f[:-5] for f in _os.listdir(D) if f.endswith('.json') and (f.startswith(('aipri','primagi','verse','meta','core_testsig'))))
API='https://script.google.com/macros/s/TEST/exec'
OK=[]
def ck(name,cond,info=''):
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info)
N=150
SV={'rows':[],'old':False,'off':False,'failThumbs':False,'hold':None,'calls':[]}
def ver(t):
    if not t:return ''
    h=0
    for c in t:h=(h*31+ord(c))&0xffffffff
    d='0123456789abcdefghijklmnopqrstuvwxyz'
    def b36(x):
        s=''
        while True:
            s=d[x%36]+s;x//=36
            if not x:return s
    return b36(len(t))+'-'+b36(h)
async def handle(route):
    if SV['off']: return await route.abort()
    req=json.loads(route.request.post_data or '{}');fn=req.get('fn');a=req.get('args',[])
    if fn=='getManifest2': r={'files':[{'id':f,'name':f+'.json','v':1} for f in FILES],'sig':'testsig'}
    elif fn=='getPart': r=open(f'{D}/{a[0]}.json',encoding='utf-8').read()
    elif fn=='getStateV2':
        slim=bool(a and a[0] and a[0].get('slim')) and not SV['old']
        r={'v':2,'items':{},'lists':{},'counts':{},'memos':{},'trash':{},'added':[dict(x) for x in SV['rows']]}
        if slim:
            r['slim']=True
            for x in r['added']:x['th']=ver(x['thumb']);x['thumb']=''
        if SV['hold']: await SV['hold'].wait()
    elif fn=='getThumbs':
        if SV['old'] or (SV['failThumbs'] and sum(1 for c in SV['calls'] if c[0]=='getThumbs')>=2):
            SV['calls'].append((fn,-1));return await route.fulfill(status=200,headers={'access-control-allow-origin':'*'},body=json.dumps({'ok':False,'e':'だめ'}))
        r={x['id']:x['thumb'] for x in SV['rows'] if x['id'] in a[0]}
    elif fn=='getCards': r=[]
    elif fn=='addQrV2':
        o=a[0];i=o.get('id') or 'unew';SV['rows']=[x for x in SV['rows'] if x['id']!=i]+[{**o,'id':i,'created':1}];r=i
    else: r=True
    body=json.dumps({'ok':True,'r':r});SV['calls'].append((fn,len(a[0]) if fn=='getThumbs' else len(body)))
    await route.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=body)
async def cdn(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u or 'fonts.g' in u: return await r.abort()
    await r.fallback()
got=lambda f:[c[1] for c in SV['calls'] if c[0]==f]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);errs=[]
        async def ctx_():
            c=await b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
            await c.add_init_script("localStorage.setItem('aipri5-api',%s);localStorage.setItem('aipri5-key','\"K\"');localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))"%json.dumps(json.dumps(API)))
            await c.route('**/*',cdn);await c.route(API,handle);return c
        async def open_(c):
            pg=await c.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto('http://localhost:8769/index.html');return pg
        READY="()=>S.added.length&&S.added.every(a=>a.thumb)"
        # 本物の JPEG（色ちがい）を作り、1まい 40KB くらいになるように うしろに つめものをする
        c=await ctx_();tmp=await c.new_page();await tmp.goto('http://localhost:8769/version.txt')
        pics=await tmp.evaluate("""n=>Array.from({length:n},(_,i)=>{const c=document.createElement('canvas');c.width=60;c.height=90;const g=c.getContext('2d');g.fillStyle=`hsl(${i*7%360},80%,${40+i%30}%)`;g.fillRect(0,0,60,90);return c.toDataURL('image/jpeg',.8).replace(/=+$/,'')})""",N+2);await tmp.close()
        def pad(u):
            h,x=u.split(',');x=x[:len(x)//4*4];return h+','+x+'A'*(40000-len(x)//4*4)
        pics=[pad(u) for u in pics]
        base=[{'id':'uz%d'%i,'series':'マイキャラ','name':'テストA','coord':'コーデ%d'%i,'part':'フレコ','chara':'テストA','link':'','qr':'','photo':'','created':i+1,'thumb':pics[i],'group':'','ch':False} for i in range(N)]
        SV['rows']=[dict(x) for x in base]
        # 1 はじめて
        pg=await open_(c);await pg.wait_for_function(READY,timeout=90000)
        ck('はじめて：画像は 30 ずつ 5回',got('getThumbs')==[30]*5,got('getThumbs'))
        ck('版の計算が サーバーと同じ',await pg.evaluate("S.added.every(a=>a.th===thVer(a.thumb))"))
        same=await pg.evaluate("S.added.map(a=>a.thumb)");ck('画像の中身が そのまま',same==[x['thumb'] for x in base])
        await pg.wait_for_function("async()=>(await idb.keys()).filter(k=>k.startsWith('th:')).length===%d"%N,timeout=20000)
        size=await pg.evaluate("localStorage.getItem('aipri5-state').length");ck('控え（localStorage）に 画像がない',0<size<100000,size)
        # 2 つぎの同期
        await pg.wait_for_function("ITEMS.length>0&&COORDS.length>0",timeout=60000)
        SV['calls'].clear();await pg.evaluate("pull()");st=got('getStateV2')
        ck('2回目の同期：画像の通信は 0・返事は 100KB より小さい',got('getThumbs')==[] and st and st[-1]<100000,st)
        ck('画像は のこっている',await pg.evaluate("S.added.length===%d&&S.added.every(a=>a.thumb)"%N))
        # 3 ファイルの古いキャッシュを消す しごと（8秒後）が、画像を消さない
        await pg.wait_for_timeout(8500);ck('古いキャッシュの そうじで 画像を消さない',await pg.evaluate("idb.keys().then(k=>k.filter(x=>x.startsWith('th:')).length)")==N)
        # 4 1まいだけ かわる・1つ消える
        SV['rows'][3]['thumb']=pics[N];SV['rows'].pop(5);SV['calls'].clear();await pg.evaluate("pull()")
        ck('1まい かわったら 1まいだけ取る',got('getThumbs')==[1] and await pg.evaluate("S.added.find(a=>a.id==='uz3').thumb")==pics[N],got('getThumbs'))
        await pg.wait_for_function("async()=>(await idb.keys()).filter(k=>k.startsWith('th:')).length===%d"%(N-1),timeout=10000);ck('使わない画像は スマホからも消える',True)
        # 5 同期のとちゅうで 入れた行が 消えない
        SV['hold']=asyncio.Event();SV['calls'].clear()
        await pg.evaluate("window.__p=pull();0");await pg.wait_for_timeout(300)
        await pg.evaluate("p=>(async()=>{const o={series:'マイキャラ',name:'テストA',coord:'あたらしい',part:'フレコ',chara:'テストA',link:'',qr:'',photo:'',thumb:p,group:'',ch:false};const id=await gs('addQr',o);S.added=[...S.added,{...o,id,created:9}];cacheAdded()})()",pics[N+1])
        old=[dict(x) for x in SV['rows'] if x['id']!='unew'];SV['hold'].set();SV['hold']=None;await pg.evaluate("window.__p")
        ck('同期のとちゅうで 入れた行が のこる',await pg.evaluate("S.added.some(a=>a.id==='unew'&&a.thumb)"))
        await pg.wait_for_function("async()=>(await idb.keys()).includes(thKey('unew',thVer(S.added.find(a=>a.id==='unew').thumb)))",timeout=10000)
        # 6 電波なしで 開きなおす
        SV['off']=True;await pg.reload();await pg.wait_for_function("()=>S.added.length===%d"%N,timeout=20000);await pg.wait_for_timeout(300)
        ck('電波なし：画像が ぜんぶある（入れたばかりのも）',await pg.evaluate("S.added.every(a=>a.thumb)&&S.added.some(a=>a.id==='unew')"))
        await pg.wait_for_function("COORDS.length>0",timeout=60000)
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_selector('#mcbox .card img',timeout=20000)
        ck('電波なし：一覧に 絵が出る',await pg.evaluate("(async()=>{const im=[...document.querySelectorAll('#mcbox .card img')].slice(0,3);await Promise.all(im.map(x=>x.decode().catch(()=>0)));return im.length===3&&im.every(x=>x.naturalWidth===60)})()"))
        SV['off']=False;await c.close()
        # 7 とちゅうで切れたら つづきから
        c=await ctx_();SV['calls'].clear();SV['rows']=[dict(x) for x in base];SV['failThumbs']=True
        pg=await open_(c);await pg.wait_for_function("()=>document.getElementById('note').textContent!==''",timeout=60000)
        n1=[x for x in got('getThumbs') if x>0];SV['failThumbs']=False;SV['calls'].clear();await pg.evaluate("pull()")
        ck('とちゅうで切れたら つづきから',n1==[30,30] and got('getThumbs')==[30]*3 and await pg.evaluate("S.added.length===%d&&S.added.every(a=>a.thumb)"%N) and await pg.evaluate("document.getElementById('note').textContent")=='',[n1,got('getThumbs')])
        await c.close()
        # 8 前の GAS（画像ごと返す・getThumbs なし）。前の控え（画像入り）から
        c=await ctx_();SV['old']=True;SV['calls'].clear();SV['rows']=[dict(x) for x in base[:40]]
        await c.add_init_script("if(!localStorage.getItem('aipri5-state'))localStorage.setItem('aipri5-state',%s)"%json.dumps(json.dumps({'items':{},'lists':{},'counts':{},'memos':{},'trash':{},'fmt':2,'added':base[:40]})))
        pg=await open_(c);await pg.wait_for_function(READY,timeout=60000);ck('前の控え（画像入り）で すぐ開く',await pg.evaluate("S.added.length")==40)
        await pg.wait_for_function("()=>localStorage.getItem('aipri5-state').length<100000",timeout=60000)
        ck('前の GAS：getThumbs を よばない・画像は出る・控えは小さい',got('getThumbs')==[] and await pg.evaluate("S.added.every(a=>a.thumb)"),await pg.evaluate("localStorage.getItem('aipri5-state').length"))
        await pg.wait_for_function("async()=>(await idb.keys()).filter(k=>k.startsWith('th:')).length===40",timeout=20000)
        SV['off']=True;await pg.reload();await pg.wait_for_function(READY,timeout=20000);ck('前の GAS：電波なしでも 画像がある',True);SV['off']=False
        # 前の GAS → 新しい GAS にかえたら 画像は取りなおさない
        SV['old']=False;SV['calls'].clear();await pg.reload();await pg.wait_for_function("()=>DB.v===2&&S.added.length===40&&S.added.every(a=>a.thumb)",timeout=60000)
        ck('GAS を 新しくしても 画像は 取りなおさない',got('getThumbs')==[],got('getThumbs'));await c.close()
        # 9 IndexedDB が 使えない スマホ
        c=await ctx_();await c.add_init_script("IDBFactory.prototype.open=()=>{throw new Error('x')}");SV['calls'].clear()
        pg=await open_(c);await pg.wait_for_function(READY,timeout=60000);ck('IndexedDB が なくても 画像が出る・控えは 画像ごと',await pg.evaluate("JSON.parse(localStorage.getItem('aipri5-state')).added.every(a=>a.thumb)"));await c.close()
        # 10 IndexedDB の 返事が ないとき（iPhone で たまに）：待ちつづけない
        c=await ctx_();await c.add_init_script("IDBFactory.prototype.open=()=>({});localStorage.setItem('aipri5-state',%s)"%json.dumps(json.dumps({'items':{},'lists':{},'counts':{},'memos':{},'trash':{},'fmt':2,'added':[{**base[0],'thumb':'','th':'x'}]})))
        pg=await open_(c);await pg.wait_for_function("()=>S.added.length===1",timeout=5000);ck('IndexedDB の 返事が なくても 記録は出る',True)
        await pg.wait_for_function("()=>COORDS.length>0&&S.added.length===40&&S.added.every(a=>a.thumb)",timeout=60000);ck('そのあと 図鑑と 同期も すすむ',True);await c.close()
        bad=[n for n,o in OK if not o];print('ng',bad);print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
