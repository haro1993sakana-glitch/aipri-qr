# 42a（2026-12-25e）：カードの名前の 表示・非表示を お気に入り・図鑑・Web で べつべつに
import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 36a（2026-12-24c）：マイキャラの一覧は 1タップで 画像＋大きい QR（openScan）・下スワイプで 関連・おすと とじずに 入れかわる。390×844 ほか・タッチあり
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
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")
        await E("""(()=>{const W=(id,coord,chara)=>({id,series:'マイキャラ',name:'テストA',coord,part:'フレコ',chara,link:'',qr:btoa('FC-'+id),created:2});
          const M=(id,coord,part,chara,qr)=>({id,series:'マイコーデ',name:coord+' '+part,coord,part,chara,link:'',qr:btoa(qr),created:4,group:'マイコーデ'});
          S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),W('w1','グミの服','テストA'),W('w2','レモンの服','いのり'),
          M('m4','グミの服','シューズ','テストA','MY-S'),M('m3','グミの服','ボトムス','テストA','MY-B'),M('m2','グミの服','トップス','テストA','MY-T'),M('m1','グミの服','アクセ','テストA','MY-A'),M('n1','ミントの服','トップス','いのり','MY-N')];
          cacheAdded();build();refresh()})()""")
        READ="""(async()=>{const im=$('scq');await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(im,0,0);const q=jsQR(g.getImageData(0,0,c.width,c.height).data,c.width,c.height);return q?String.fromCharCode(...q.binaryData):''})()"""
        NM="shown.map(x=>x.name).sort()"
        B="(s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)})"
        async def go(t):
            await pg.tap(f'#tabs [data-t="{t}"]');await pg.wait_for_timeout(250)
        VIS="(()=>{const l=[...document.querySelectorAll('#list .card>.nm')];return l.length?l.filter(x=>getComputedStyle(x).display!=='none').length/l.length:-1})()"
        await E("COORDS.filter(c=>c.series==='おねがいアイプリ').slice(0,4).forEach(c=>setState(c.key,{fav:true}));S.added.push({id:'w3',series:'マイキャラ',name:'テストA',coord:'',part:'フレコ',chara:'テストA',link:'',qr:btoa('FC-w3'),created:3});U.mcGrp='mine';build();refresh()")
        async def vis():
            r=[]
            for t in ('fav','coords','chara','mix'):
                await go(t);r.append(await E(VIS))
            return r
        async def tapset(p,v):
            await pg.tap('#gear');await pg.tap(f'#settitle [data-p="{p}"] [data-v="{v}"]');await pg.wait_for_timeout(100)
        r=await vis();ck('さいしょ：3つとも 非表示・コーデは 出る',r==[0,0,0,1],r)
        await E("ls.set('aipri5-title',true)");r=await vis();ck('前の設定が「出す」なら 3つとも 出る',r==[1,1,1,1],r)
        await E("ls.set('aipri5-title',false)")
        for n,(p_,w) in enumerate((('fav',[1,0,0,1]),('dex',[0,1,0,1]),('web',[0,0,1,1]))):
            await tapset(p_,1);await pg.tap('#setc');r=await vis();ck(p_+'だけ 表示',r==w,r)
            if p_=='web':await go('chara');ck('Web の 名前なしの コード',await E("[...document.querySelectorAll('#list .nm')].some(x=>x.textContent==='なまえなし')"));await pg.screenshot(path=_os.path.join(TMP,'t117_on.png'))
            await tapset(p_,0);await pg.tap('#setc')
        await go('chara');await tapset('web',1);ck('ひらいたまま すぐ かわる',await E(VIS)==1);await pg.tap('#settitle [data-p="web"] [data-v="0"]');await pg.wait_for_timeout(100);ck('非表示も すぐ',await E(VIS)==0)
        for w,h in ((390,844),(320,568)):
            await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(200)
            r=await E("[...document.querySelectorAll('#settitle button')].map(b=>{const x=b.getBoundingClientRect();return [Math.round(x.width),Math.round(x.height),x.left>=0&&x.right<=innerWidth&&b.scrollWidth<=b.clientWidth+1]})")
            ck(f'{w}px：6つの ボタン 44px・はみ出さない',len(r)==6 and all(x[0]>=44 and x[1]>=44 and x[2] for x in r),r)
            await pg.screenshot(path=_os.path.join(TMP,f't117_set_{w}.png'))
        await pg.set_viewport_size({'width':390,'height':844});await pg.tap('#settitle [data-p="web"] [data-v="1"]');await pg.tap('#setc')
        await pg.reload();await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000)
        ck('ひらきなおしても おぼえている',await E("NM_PLACES.map(([p])=>nmOn(p))")==[False,False,True])
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
