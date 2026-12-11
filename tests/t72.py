import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
import asyncio,json
from playwright.async_api import async_playwright
rows=json.load(open(FIX+'/realrows.json'))
Q=["VKMDhng+rYQTuehnuv9MPn3/wK70gkMzjWg=","VKMDqn3rjjnPr6SBY1CQvqzra8kFc2Bclx8=","VKMDIXHs8Sh4nXP2DHCtFzoHjmbz42HqvMU=","VKMDYcx+7kZ7RnkGWo37Yukty2m1CbaKNlM="]
def r(i,name,part,link,qr,chara):return {"id":"t72_%d"%i,"series":"ひみつのアイプリ","name":name+" "+part,"coord":name,"part":part,"chara":chara,"link":link,"qr":qr,"photo":"","created":1,"thumb":"","group":"","ch":False}
add=[r(i,"ハッピーバースデー！タマキ",p,"AP5-021",Q[i],"タマキ") for i,p in enumerate(["アクセ","トップス","ボトムス","シューズ"])]
D=["LlNKLlpFLlNFTlEqNSo5TFQlTUktSVdTMU8lMzZKLVFTRi5GWE0wL1pBUUlaQ1lCTiArKlpOT0RHRzlMSw==","L1NKLjJFLklFTlEqNSo5TFQlTVIlJFRMRzhPNVZFLUNaMlNFMU01LipCL0laIFkrSi5ZVEEtL1I3Qi1GLQ=="]
add+=[r(10+i,"ファンタジースノー",p,"AP5-051",D[i%2],"タマキ") for i,p in enumerate(["トップス","アクセ","トップス","アクセ"])]
REAL=json.dumps(rows+add,ensure_ascii=False)
async def route(rt):
    u=rt.request.url
    if 'qrcode-generator' in u: return await rt.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await rt.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u or 'googleusercontent' in u: return await rt.abort()
    await rt.continue_()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);pg=await b.new_page(viewport={'width':390,'height':844});await pg.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL)
        await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000)
        for k in ['AP5-021','AP5-051']:
            print(k,await pg.evaluate("""(k=>{const c=COORD_BY[k];return [c.name,c.group,c.cardQrs.length,c.parts.map(x=>(x.part||'')+(x.addId?'*':'')).join(','),qrs(c).length]})(%s)"""%json.dumps(k)))
        print('別コーデ（じぶんで追加）にタマキ:',await pg.evaluate("COORDS.filter(c=>/^MC:/.test(c.key)&&/タマキ|ファンタジースノー/.test(c.name)).map(c=>c.key+' '+c.name)"))
        print('MC coords total',await pg.evaluate("COORDS.filter(c=>/^MC:/.test(c.key)).length"))
        print('errors',errs)
        await b.close()
asyncio.run(main())
