import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 16b（㉚ QR が読めないのに追加されない）：フレンドカード・QR の取りこみで、何も入らない・まちがった所に入る条件をなおしたかを確かめる
#  A QR を読む部品（jsQR）が読みこめない → シートの中で知らせる（［もう一度］）・タップで止まらず、写真のまま入れられる
#  B おねがいのカードのうら → 画像のまま入れる → えらばずに保存してもフレンドカード（うらに出る）
#  C フレンドカードの＋で QR が2つの画像 → 2つともフレンドカード
#  D 名前なしのフレンドカードを2回 → 別々のカード（「フレンドカード」「フレンドカード 2」）
#  E 絵だけのフレンドカード → フレンドカード
#  F セーブカードと同じ QR だけ → シートの中にわけ＋［マイキャラで見る］（タップで読む画面へは行かない）
#  G Webフレンドコードと同じ QR → フレンドカードの画面ではフレンドカード
#  H 透過 PNG → クリーニングで黒くならない
#  I 読みとり中にシートを閉じる → 読みおわっても開きなおさない
#  J 図鑑で だん をえらんでいるとき＋で入れる → ［もどる］で閉じたら、入れたカードのだんへ移って光る
# 画像はページの中で作る（家族の写真は使わない）
import asyncio,base64,json
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
def mkroute(block_jsqr=False):
    async def route(r):
        u=r.request.url
        if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
        if 'jsqr' in u.lower():
            if block_jsqr: return await r.abort()
            return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
        if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
        await r.continue_()
    return route
OK=[]
def ck(name,cond,info=''):
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info,flush=True)
MK="""([texts,opt])=>{opt=opt||{};const s=opt.s||8,W=opt.W||(texts.length*360+40),H=opt.H||480,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
  if(!opt.transparent){g.fillStyle=opt.bg||'#FDE7F1';g.fillRect(0,0,W,H)}
  texts.forEach((t,i)=>{const q=qrcode(0,'M');q.addData(t);q.make();const n=q.getModuleCount(),qs=(n+8)*s,x0=20+i*360,y0=60;
    if(!opt.transparent){g.fillStyle='#fff';g.fillRect(x0,y0,qs,qs)}g.fillStyle='#000';for(let r=0;r<n;r++)for(let k=0;k<n;k++)if(q.isDark(r,k))g.fillRect(x0+(k+4)*s,y0+(r+4)*s,s,s)});
  if(opt.noise){const d=g.getImageData(0,0,W,H);for(let i=0;i<d.data.length;i+=4){const v=(i*7919)%255;d.data[i]=d.data[i+1]=d.data[i+2]=v}g.putImageData(d,0,0)}
  return c.toDataURL('image/png')}"""
async def img(pg,texts,opt=None,name='x.png'):
    d=await pg.evaluate(MK,[texts,opt or {}])
    return {'name':name,'mimeType':'image/png','buffer':base64.b64decode(d.split(',')[1])}
async def boot(b,block=False):
    ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
    pg=await ctx.new_page();await pg.route('**/*',mkroute(block))
    await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=180000)
    # 知らせ（toast）をためる・45秒ごとの読みなおしを止める（行をモックを通さずに入れるので）
    await pg.evaluate("(()=>{window.pull=async()=>{};const o=toast;window.__T=[];window.toast=function(t,ms,a){window.__T.push(t);return o(t,ms,a)}})()")
    return ctx,pg,errs
async def T(pg):return await pg.evaluate("window.__T.splice(0)")
async def wait_read(pg,t=90000):
    await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length>0||!!document.querySelector('#sheet .tapbox')",timeout=t)
async def save(pg):
    await pg.click('#aok');await pg.wait_for_function("!$('scrim').classList.contains('open')",timeout=20000)
async def friend_add(pg):
    await pg.evaluate("(()=>{closeView();U.tab='coords';if(U.ser==='マイキャラ')U.ser='すべて';U.f.fc=true;refresh()})()")   # 20a 図鑑の「フレンドカードだけ」の＋
    await pg.click('#fab');await pg.wait_for_function("!!$('afile')",timeout=10000)
FN="COORDS.filter(isFriendCard).length"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        # ---------- A. jsQR が読みこめないとき ----------
        ctx,pg,errs=await boot(b,block=True)
        n0=await pg.evaluate(FN)
        await friend_add(pg)
        try:await pg.wait_for_function("(()=>{const n=document.querySelector('#sheet .ocrnote');return !!n&&n.innerText.includes('いまはQRを読めません')&&!!$('anretry')})()",timeout=30000)
        except Exception:pass
        ck('A 画像をえらぶ前に、シートの中で知らせる（もう一度 つき）',await pg.evaluate("$('sheet').querySelector('.ocrnote').innerText.includes('いまはQRを読めません')&&!!$('anretry')&&$('anretry').getBoundingClientRect().height>=43.5"),await pg.evaluate("(document.querySelector('#sheet .ocrnote')||{}).innerText||''"))
        await pg.set_input_files('#afile',await img(pg,['AIPRITEST-A1'],{},'a.png'));await pg.wait_for_function("!!document.querySelector('#sheet .tapbox')",timeout=30000)
        r=await pg.evaluate("[document.querySelector('.tapttl').textContent,!!$('atclean'),!!$('anretry')]")
        ck('A 部品がないとき：タップ → 写真のまま（クリーニングは出さない）',r==['QRのところをタップ → 写真のまま入れる',False,True],r)
        await pg.click('#anretry');await pg.wait_for_timeout(600)
        ck('A もう一度 → まだ読めない（知らせはのこる）',await pg.evaluate("!!$('anretry')&&!!document.querySelector('#sheet .tapbox')"))
        box=await pg.evaluate("(()=>{const r=$('atapimg').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
        await pg.mouse.click(box[0]+box[2]*0.3,box[1]+box[3]*0.5)
        await pg.wait_for_function("!!$('atphoto')",timeout=30000)
        ck('A タップで止まらない（読めませんでした → 写真のまま入れる）',await pg.evaluate("document.querySelector('.tapttl').textContent")=='読めませんでした')
        await pg.click('#atphoto');await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length===1",timeout=10000)
        ck('A 写真のまま → フレンドカードがえらばれている',await pg.evaluate("[...document.querySelectorAll('#sheet .qpick .opts[data-i] .opt[aria-pressed=true]')].map(b=>b.textContent.trim())")==['フレンドカード'])
        await save(pg)
        ck('A 保存するとフレンドカードがふえる',await pg.evaluate(FN)==n0+1,[n0,await pg.evaluate(FN)])
        ck('A エラーなし',not errs,errs)
        await ctx.close()
        # ---------- 以下 jsQR あり ----------
        ctx,pg,errs=await boot(b)
        # B. おねがいのカードのうら（QR まだ）→ 画像のまま入れる → えらばずに保存
        key=await pg.evaluate("(COORDS.find(c=>c.series==='おねがいアイプリ'&&backOf(c)&&!backQrOf(c))||{}).key")
        await pg.evaluate("k=>{U.tab='coords';U.ser='おねがいアイプリ';refresh();const c=COORD_BY[k];shown=[c];openView(0)}",key)
        await pg.evaluate("$('vback').click()");await pg.wait_for_function("!!$('afileimg')",timeout=10000)   # テストでは公式のうらの絵が読めず かくれるので、JS でおす
        await pg.set_input_files('#afileimg',await img(pg,['x'],{'noise':True,'W':400,'H':400},'n.png'));await pg.wait_for_function("document.querySelectorAll('#sheet .qpick').length>0",timeout=20000)
        part=await pg.evaluate("[...document.querySelectorAll('#sheet .qpick .opts[data-i] .opt[aria-pressed=true]')].map(b=>b.textContent.trim())")
        await save(pg)
        r=await pg.evaluate("k=>{const a=S.added.slice(-1)[0],c=COORD_BY[k];return {part:a.part,back:!!backQrOf(c),friend:isFriendCard(c)}}",key)
        ck('B うらから画像のまま → フレンドカード（うら・フレンドカード一覧に出る）',part==['フレンドカード'] and r['part']=='カード' and r['back'] and r['friend'],[part,r])
        await pg.evaluate("closeView()");await T(pg)
        # C. フレンドカードの＋：QR が2つ写った画像
        n0=await pg.evaluate(FN)
        await friend_add(pg)
        await pg.set_input_files('#afile',await img(pg,['AIPRITEST-C1','AIPRITEST-C2'],{},'c.png'));await wait_read(pg)
        nq=await pg.evaluate("document.querySelectorAll('#sheet .qpick').length")
        pr=await pg.evaluate("[...document.querySelectorAll('#sheet .qpick')].map(q=>[...q.querySelectorAll('.opts[data-i] .opt[aria-pressed=true]')].map(b=>b.textContent.trim()).join())")
        await save(pg)
        r=await pg.evaluate("({parts:S.added.slice(-2).map(a=>a.part),friendN:"+FN+"})")
        ck('C QR 2つ → 2つともフレンドカード',nq==2 and pr==['フレンドカード','フレンドカード'] and r['parts']==['カード','カード'] and r['friendN']==n0+1,[nq,pr,n0,r])
        await T(pg)
        # D. 名前なしのフレンドカードを2回 → 別々のカード
        n0=await pg.evaluate(FN)
        for i,tx in enumerate(['AIPRITEST-D1','AIPRITEST-D2']):
            await friend_add(pg)
            await pg.set_input_files('#afile',await img(pg,[tx],{},'d%d.png'%i));await wait_read(pg)
            await save(pg)
        r=await pg.evaluate("(()=>{const ids=S.added.slice(-2).map(a=>a.id);const cs=ids.map(id=>COORD_OF_ITEM['mine:'+id]);return {coords:cs,names:cs.map(k=>(COORD_BY[k]||{}).name),friendN:"+FN+"}})()")
        ck('D 名前なしを2回 → 別々のカードになり、2つふえる',len(set(r['coords']))==2 and r['friendN']==n0+2,r)
        ck('D 名前は かさならない',len(set(r['names']))==2 and all(n and n.startswith('フレンドカード') for n in r['names']),r['names'])
        # E. 絵だけ（QR なし）
        n0=r['friendN']
        await friend_add(pg)
        await pg.set_input_files('#afile2',await img(pg,['x'],{'noise':True,'W':300,'H':400},'e.png'));await pg.wait_for_function("!$('aok').disabled",timeout=10000)
        await save(pg)
        r=await pg.evaluate("(()=>{const a=S.added.slice(-1)[0];const c=COORDS.find(c=>c.addCard===a.id);return {part:a.part,friend:c?isFriendCard(c):null,friendN:"+FN+"}})()")
        ck('E 絵だけ → フレンドカード',r['friend'] and r['friendN']==n0+1,r)
        await T(pg)
        # F. セーブカードと同じ QR だけの画像
        await pg.evaluate("S.added.push({id:'svtest',series:'マイキャラ',name:'テスト',part:'セーブ',qr:btoa('AIPRITEST-F1'),created:1});build()")
        await friend_add(pg)
        await pg.set_input_files('#afile',await img(pg,['AIPRITEST-F1'],{},'f.png'))
        await pg.wait_for_function("!!document.querySelector('#sheet .ocrnote')",timeout=90000)
        r=await pg.evaluate("({qpick:document.querySelectorAll('#sheet .qpick').length,tap:!!document.querySelector('#sheet .tapbox'),note:document.querySelector('#sheet .ocrnote').innerText,btn:!!$('anchara')})")
        ck('F セーブカードのQRだけ → シートの中にわけ（タップの画面へは行かない）',r['qpick']==0 and not r['tap'] and 'セーブカードのQRです' in r['note'] and 'テスト' in r['note'] and r['btn'],r)
        await pg.click('#anchara');await pg.wait_for_timeout(400)
        ck('F マイキャラで見る → セーブカードのQRが大きく出る',await pg.evaluate("!$('scrim').classList.contains('open')&&$('zoom').classList.contains('open')"))
        await pg.evaluate("closeZoom();closeSheet()");await T(pg)
        # G. Webフレンドコードと同じ QR → フレンドカード
        await pg.evaluate("S.added.push({id:'fctest',series:'マイキャラ',name:'テスト',coord:'',part:'フレコ',chara:'テスト',qr:btoa('AIPRITEST-G1'),created:2});build()")
        n0=await pg.evaluate(FN)
        await friend_add(pg)
        await pg.set_input_files('#afile',await img(pg,['AIPRITEST-G1'],{},'g.png'));await wait_read(pg)
        hint=await pg.evaluate("$('sheet').innerText.includes('Webフレンドコードと同じQR')")
        await save(pg)
        r=await pg.evaluate("({part:S.added.slice(-1)[0].part,friendN:"+FN+"})")
        ck('G Webフレンドコードと同じQR → フレンドカード（同じQRと出る）',hint and r['part'].startswith('カード') and r['friendN']==n0+1,[hint,n0,r])
        # H. 透過 PNG
        r=await pg.evaluate("""async (d)=>{const im=await imgFromSrc(d);const cl=await cleanImage(im,0);const b=cl?await decodeAllPlus(cl,()=>{}):[];
          const c=document.createElement('canvas');c.width=cl.naturalWidth;c.height=cl.naturalHeight;const g=c.getContext('2d');g.drawImage(cl,0,0);const px=g.getImageData(2,2,1,1).data;
          return {afterClean:b.length,corner:[...px].slice(0,3)}}""",await pg.evaluate(MK,[['AIPRITEST-H1'],{'transparent':True}]))
        ck('H 透過PNG：クリーニングで白いまま・読める',r['afterClean']>=1 and r['corner']==[255,255,255],r)
        # I. 読みとり中にシートを閉じる
        await pg.evaluate("(()=>{window.__dec=0;const o=decodeAllPlus;window.decodeAllPlus=async(...a)=>{const r=await o(...a);window.__dec++;return r}})()")
        await friend_add(pg)
        await pg.set_input_files('#afile',await img(pg,['AIPRITEST-I1'],{},'i.png'));await pg.evaluate("closeSheet()")
        await pg.wait_for_function("window.__dec>0",timeout=30000);await pg.wait_for_timeout(300)
        ck('I 読みとり中に閉じたら、開きなおさない',not await pg.evaluate("$('scrim').classList.contains('open')"))
        # J. 図鑑で だん をえらんでいるとき＋で入れる
        await pg.evaluate("(()=>{closeSheet();closeView();U.tab='coords';U.ser='ひみつのアイプリ';U.q='';clearF(U.f);U.grp=COORDS.find(c=>c.series==='ひみつのアイプリ').group;refresh()})()")
        await pg.click('#fab');await pg.wait_for_function("!!$('afile')",timeout=10000)
        await pg.set_input_files('#afile',await img(pg,['AIPRITEST-J1'],{},'j.png'));await wait_read(pg)
        await save(pg)
        v=await pg.evaluate("$('view').classList.contains('open')");await pg.click('#vclose');await pg.wait_for_timeout(300)
        r=await pg.evaluate("(()=>{const a=S.added.slice(-1)[0];const k=COORD_OF_ITEM['mine:'+a.id],c=COORD_BY[k];const t=[...document.querySelectorAll('#list .card')].find(t=>shown[+t.dataset.i]&&shown[+t.dataset.i].key===k);const rc=t?t.getBoundingClientRect():null;return {ser:U.ser,grp:U.grp,cg:c&&c.group,inList:shown.some(x=>x.key===k),tile:!!t,flash:!!t&&t.classList.contains('flash'),seen:!!rc&&rc.top>=0&&rc.bottom<=innerHeight}})()")
        t=await T(pg)
        ck('J だんをえらんでいても、保存したら開き、もどるで そのカードのだんへ移って光る',v and r['inList'] and r['tile'] and r['flash'] and r['seen'] and r['grp']==r['cg'] and any('に入れました' in x for x in t),[r,t])
        # 自分で開いたコーデを閉じても移らない
        await pg.evaluate("(()=>{U.grp='__all';refresh();openView(0)})()");await pg.click('#vclose');await pg.wait_for_timeout(200)
        ck('J 自分で開いたコーデは、閉じても移らない',await pg.evaluate("U.grp")=='__all')
        ck('エラーなし',not errs,errs)
        await b.close()
    bad=[n for n,o in OK if not o]
    print('ぜんぶ ○' if not bad else 'だめ：'+'・'.join(bad))
    print('errors',[] if not bad else ['ng:'+'・'.join(bad)])
    if bad: raise SystemExit(1)
asyncio.run(main())
