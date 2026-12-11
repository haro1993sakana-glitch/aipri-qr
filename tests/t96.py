import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 17b（2026-12-12a）：番号の表（meta_fix.json の hNo）で、番号なしの QR を公式のカードにつなぐ
#  表は scripts/make_meta_fix.py で作る（名前で1まいに決まるもの 150）・アプリは表を読んで公式カードに入れる・前の HX: の記録をうつす
import subprocess,sys,json
MF=_os.path.join(TMP,'t96_meta_fix.json')
if _os.path.exists(MF):_os.remove(MF)
subprocess.run([sys.executable,_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','scripts','make_meta_fix.py'),FIX+'/data',FIX+'/gasmock_real.js',MF],check=True)
TBL=json.load(open(MF,encoding='utf-8'))
# 手で書いた行（文字列の値）も読めるか：1行を文字列にしておく
_k0=sorted(TBL['hNo'])[-1];TBL['hNo'][_k0]=TBL['hNo'][_k0]['no'];json.dump(TBL,open(MF,'w',encoding='utf-8'),ensure_ascii=False)
# モックの一覧に meta_fix を足す（fixtures はさわらない）
WRAP="""(()=>{const R=window.google.script.run;
 const mk=(ok,ng)=>new Proxy({},{get:(t,k)=>k==='withSuccessHandler'?f=>mk(f,ng):k==='withFailureHandler'?f=>mk(ok,f):(...a)=>{let o=ok;
   if(k==='getManifest2'&&ok)o=x=>{x.files=x.files.concat([{id:'meta_fix',name:'meta_fix.json',v:1}]);ok(x)};let r=R;if(o)r=r.withSuccessHandler(o);if(ng)r=r.withFailureHandler(ng);r[k](...a)}});
 window.google={script:{run:mk(null,null)}}})()"""
import asyncio
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
async def route(r):
    u=r.request.url
    if u.endswith('/data/meta_fix.json'): return await r.fulfill(path=MF,content_type='application/json')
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
        await pg.add_init_script(WRAP)
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=180000)
        E=pg.evaluate
        hn={k:(v if isinstance(v,dict) else {'no':v}) for k,v in TBL['hNo'].items()};ck('表：自動で当てた行が 150 前後（規則B・D）・文字列の行も',140<=len(hn)<=160,len(hn))
        r=await E("""(()=>{const fx=ITEMS.filter(x=>x.fixNo);return {fx:fx.length,hx:COORDS.filter(c=>c.key.startsWith('HX:')).length,
          inOff:fx.filter(x=>{const c=COORD_BY[COORD_OF_ITEM[x.id]];return c&&!c.loose&&c.key===x.cardId}).length,
          g1:(()=>{const c=COORD_BY['G1-001'];return c?[qrCount(c),looseTwins(c).length]:null})()}})()""")
        ck('表の QR はぜんぶ公式のカードに入る',r['fx']==len(hn) and r['inOff']==r['fx'],r)
        ck('番号なしは 416 − 表の数',r['hx']==416-len(hn),r['hx'])
        ck('G1-001：公式のカードに QR・番号なしへの案内は出ない',r['g1']==[1,0],r['g1'])
        r=await E("(()=>{const c=COORD_BY['G2-005'];return c?[c.chara,c.note,qrCount(c)]:null})()")
        ck('規則D（ファン資料のカード）もキャラ・メモがのこる',r and r[0]=='チィ' and r[1] and r[2]==1,r)
        await E("(()=>{U.ser='すべて';U.grp='__all';U.q='ポッピンハートバズリウムミント';refresh()})()");await pg.wait_for_timeout(300)
        r=await E("[shown.length,shown.map(c=>[c.key,qrCount(c)])]")
        ck('検索：同じカードが2まい ならばない（QR つきの公式だけ）',any(k=='G1-001' and n==1 for k,n in r[1]) and not any(k.startswith('HX:') for k,n in r[1]),r)
        await E("U.q='';refresh()")
        # 前の HX: の記録をうつす（もってる・お気に入り・タグ・名前・画像変更）
        id0=sorted(hn)[0];no0=hn[id0]['no']
        r=await E(f"""(async()=>{{const o='HX:{id0}',k=ITEM_BY['{id0}'].cardId;setState(k,{{tags:['公式']}});
          S.items[o]={{fav:true,tags:['t96'],name:'つけた名前'}};S.counts[o]=2;
          S.added=[...S.added,{{id:'t96p',series:'',name:'',coord:'',part:'絵',chara:'',link:o,qr:'',photo:'',thumb:qrDataUrl('T96PIC'),group:'',ch:false,created:Date.now()}},
            {{id:'t96c',series:'ひみつのアイプリ',name:'',coord:'',part:'カード',chara:'',link:o,qr:'',photo:'',thumb:qrDataUrl('T96CARD'),group:'',ch:false,created:Date.now()}}];cacheAdded();
          build();const pic1=!!COORD_BY[k].myPic,mc=COORDS.some(x=>/^MC:/.test(x.key)&&x.addCard==='t96c'),still=!!S.items[o];
          moveLoose();await new Promise(r=>setTimeout(r,800));const s=st(k);
          return [k,!!s.fav,s.tags,s.name,cnt(k),!!S.items[o],!!S.counts[o],pic1,picIdOf(COORD_BY[k]),mc,still]}})()""")
        ck('記録が公式のカードへ（お気に入り・タグはあわせる・名前・もってる）',r[1] and sorted(r[2])==['t96','公式'] and r[3]=='つけた名前' and r[4]==2,r)
        ck('前の HX: の記録は消える',not r[5] and not r[6],r)
        ck('画像変更も公式のカードに出る（最初の build で）',r[7] and r[8]=='t96p',r)
        ck('HX: につないだカードの写真が「じぶんで追加」にならない',not r[9],r[9])
        ck('build だけでは うつさない（pull のあとだけ）',r[10],r)
        r=await E("(()=>{build();moveLoose();return [S.counts[ITEM_BY['"+id0+"'].cardId],st(ITEM_BY['"+id0+"'].cardId).tags.length]})()")
        ck('もう一度 build しても二重にならない',r==[2,2],r)
        await pg.screenshot(path=_os.path.join(TMP,'t96.png'))
        bad=[n for n,o in OK if not o]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
