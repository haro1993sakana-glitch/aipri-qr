import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio,json,os,base64,time
from playwright.async_api import async_playwright
D=FIX+'/data'
FILES=sorted(f[:-5] for f in os.listdir(D) if f.endswith('.json') and (f.startswith(('aipri','primagi','verse','meta','core_testsig'))))
API='https://script.google.com/macros/s/TEST/exec'
import base64 as _b
OLDQR=_b.b64encode(b'TEST+SAVE:CODE.0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:').decode()
STATE={'items':{},'lists':{},'counts':{},'memos':{},'added':[{'id':'uold1','series':'セーブカード','name':'ももたん','coord':'','part':'セーブ','chara':'','link':'','qr':OLDQR,'photo':'','created':1,'thumb':'','group':'','ch':False}]}
OFF={'v':False}
async def handle(route):
    if OFF['v']: return await route.abort()
    req=json.loads(route.request.post_data or '{}');fn=req.get('fn');a=req.get('args',[])
    if fn=='getManifest2': r={'files':[{'id':f,'name':f+'.json','v':1} for f in FILES],'sig':'testsig'}
    elif fn=='getPart': r=open(f'{D}/{a[0]}.json').read()
    elif fn=='getState': r=STATE
    elif fn=='getCards': r=[]
    elif fn=='ocrImages': r=['ILE\nWEBセーブカード\nももたん']
    elif fn=='addQr':
        o=a[0];i=o.get('id') or 'u%d'%int(time.time()*1000);STATE['added']=[x for x in STATE['added'] if x['id']!=i]+[{**o,'id':i,'created':int(time.time()*1000)}];r=i
    else: r=True
    await route.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=json.dumps({'ok':True,'r':r}))
async def cdn(r):
    u=r.request.url
    if OFF['v'] and not u.startswith('http://localhost'): return await r.abort()
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u or 'fonts.g' in u: return await r.abort()
    await r.fallback()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        await ctx.route('**/*',cdn);await ctx.route(API,handle)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8769/index.html');await pg.wait_for_timeout(800)
        await pg.fill('#cfa',API);await pg.fill('#cfk','KEY123');await pg.click('#cfok');await pg.wait_for_selector('.card',timeout=60000)
        print('IS_GAS',await pg.evaluate("IS_GAS"))
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(400)
        await pg.evaluate("U.mcGrp='mine';ls.set('aipri5-mcgrp','mine');U.mcSel='';ls.set('aipri5-mcsel','');renderMain()");await pg.wait_for_timeout(250)   # 31a ［マイキャラ］のタブ
        print('old save card shown as chara',await pg.evaluate("myCharas().map(c=>[c.name,!!c.save,!!c.fc])"))
        await pg.click('.chchip[data-k^="c:"] >> nth=0');await pg.wait_for_timeout(300)   # 24a キャラのタイル → そのキャラ
        await pg.click('#mced');await pg.set_input_files('#mf_fc',FIX+'/fc/yu.png');await pg.wait_for_timeout(1500)
        print('name kept',await pg.input_value('#svname'))
        await pg.click('#svsave');await pg.wait_for_timeout(1500)
        print('server rows',[(x['series'],x['name'],x['part']) for x in STATE['added']])
        print('cache',await pg.evaluate("[(ls.get('aipri5-state',{}).added||[]).filter(isCharaRow).map(a=>a.name+':'+a.part),Object.keys(ls.get('aipri5-svqr',{})).length]"))
        await pg.wait_for_timeout(4000)
        # 電波なしで開きなおす
        OFF['v']=True;await ctx.set_offline(True)
        await pg.reload();await pg.wait_for_timeout(800)
        await pg.click('#tabs [data-t="chara"]');await pg.wait_for_timeout(500)
        await pg.evaluate("U.mcGrp='mine';ls.set('aipri5-mcgrp','mine');U.mcSel='';ls.set('aipri5-mcsel','');renderMain()");await pg.wait_for_timeout(250)   # 31a ［マイキャラ］のタブ
        print('offline charas',await pg.evaluate("[...document.querySelectorAll('.chchip[data-k^=\"c:\"]')].map(b=>b.dataset.k.slice(2))"));await pg.click('.chchip[data-k^="c:"] >> nth=0');await pg.wait_for_timeout(300)   # 24a キャラのタイル → そのキャラ
        print('offline cards',await pg.evaluate("document.querySelectorAll('#mcbox .card:has(.fcs),#svtop:not([hidden])').length"))
        await pg.click('#svtop');await pg.wait_for_timeout(500)
        print('offline QR same',await pg.evaluate("""(async()=>{const im=document.querySelector('#zoom.open .holo img');await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d');g.drawImage(im,0,0);
          const q=jsQR(g.getImageData(0,0,c.width,c.height).data,c.width,c.height);return !!q&&btoa(String.fromCharCode(...q.binaryData))==='%s'})()"""%OLDQR))
        src=await pg.evaluate("document.querySelector('#zoom.open .holo img').src")
        open('/tmp/sv_off.gif','wb').write(base64.b64decode(src.split(',')[1]))
        await pg.screenshot(path='/tmp/sv_off.png')
        print('errs',errs)
        await b.close()
asyncio.run(main())
