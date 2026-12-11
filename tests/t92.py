import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 15c（2026-12-11l）：QR 拡大の白（クワイエットゾーン 4マス以上）・ごみ箱に入れたあとの「もとにもどす」・ピンチの「よこ N まい」ピル
# QR の白は、拡大画面の白い板（#zoom .holo .in）のスクショから「QR の黒の外わく」と「ファインダー（7マス）の幅」を出してはかる
import asyncio,base64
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
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info)
# スクショ（PNG）を、ページの中で調べる：QR の黒の外わく・1マスの大きさ・まわりの白のはば（マス）・白の帯にまざった色・jsQR で読んだ中身
MEASURE="""async(b64)=>{const im=new Image();im.src='data:image/png;base64,'+b64;await im.decode();
  const W=im.width,H=im.height,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.drawImage(im,0,0);
  const d=g.getImageData(0,0,W,H).data,px=(x,y)=>{const i=(y*W+x)*4;return [d[i],d[i+1],d[i+2]]},dark=(x,y)=>{const p=px(x,y);return p[0]+p[1]+p[2]<384};
  let x0=W,y0=H,x1=-1,y1=-1;for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(dark(x,y)){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}
  if(x1<0)return null;let run=0;while(x0+run<W&&dark(x0+run,y0))run++;const mod=run/7;
  const qz=Math.min(x0,y0,W-1-x1,H-1-y1)/mod;
  // 外わくから 4マスの帯（板のふち 2px と、かどの丸み 12px のにじみはのぞく）に、白くない点がいくつあるか
  const band=Math.round(4*mod),R=12;let bad=0,n=0;
  for(let y=Math.max(0,y0-band);y<=Math.min(H-1,y1+band);y++)for(let x=Math.max(0,x0-band);x<=Math.min(W-1,x1+band);x++){
    if(x>=x0&&x<=x1&&y>=y0&&y<=y1)continue;
    if(x<2||y<2||x>W-3||y>H-3)continue;const cx=x<R?R:x>W-1-R?W-1-R:x,cy=y<R?R:y>H-1-R?H-1-R:y;if((x-cx)**2+(y-cy)**2>(R-2)*(R-2))continue;
    n++;const p=px(x,y);if(Math.min(...p)<245)bad++}
  const r=typeof jsQR==='function'?jsQR(d,W,H):null;
  return {W,H,mod:Math.round(mod*10)/10,qz:Math.round(qz*10)/10,bad,n,text:r?r.data:null}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        await E("window.pull=async()=>{}")   # 行をモックを通さずに入れるので、45秒ごとの読みなおしで消えないように
        TMP=__import__('tempfile').gettempdir()
        cdp=await ctx.new_cdp_session(pg)
        def rect(sel):return f"(()=>{{const e=document.querySelector('{sel}');if(!e||!e.getClientRects().length)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}})()"
        ov=lambda a,b:a and b and a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
        async def measure():
            png=await pg.locator('#zoom .holo .in').screenshot();return await E(MEASURE,base64.b64encode(png).decode())
        async def fits(vw,vh):
            return await E(f"(()=>{{const h=document.querySelector('#zoom .holo');if(!h)return null;const r=h.getBoundingClientRect(),z=$('zoom');return [r.left>=0,r.right<={vw},r.top>=0,r.bottom<={vh},document.documentElement.scrollWidth<={vw},z.scrollWidth<=z.clientWidth+1,z.scrollTop===0]}})()")
        async def open_key(k):
            await E(f"(()=>{{closeZoom();closeView();openRelKey({k!r})}})()");await pg.wait_for_timeout(400)

        # 自分で入れた QR（2つのコーデ：QR が2つ・1つ）
        await E("""(()=>{const t=Date.now();S.added=[...S.added,
          {id:'t92a',series:'おねがいアイプリ',name:'テストQR-A',coord:'テストコーデ92',part:'トップス',chara:'',link:'',qr:btoa('T92-A'),created:t},
          {id:'t92b',series:'おねがいアイプリ',name:'テストQR-B',coord:'テストコーデ92',part:'シューズ',chara:'',link:'',qr:btoa('T92-B'),created:t},
          {id:'t92c',series:'おねがいアイプリ',name:'テストQR-C',coord:'テストコーデ92B',part:'トップス',chara:'',link:'',qr:btoa('T92-C'),created:t}];
          cacheAdded();build();refresh()})()""");await pg.wait_for_timeout(400)
        K2=await E("COORDS.find(c=>nameOf(c).includes('テストコーデ92')&&!nameOf(c).includes('92B')).key")
        K1=await E("COORDS.find(c=>nameOf(c).includes('テストコーデ92B')).key")

        # ---- 1. QR 拡大の白（4マス以上・白の帯に色がまざらない・読める）----
        await open_key(K2);await pg.click('#view .qbox[data-z] >> nth=0');await pg.wait_for_timeout(400)
        m=await measure()
        ck('自分で入れた QR：まわりの白が4マス以上・帯はまっ白・読める',m and m['qz']>=4 and m['bad']==0 and m['text']=='T92-A',m)
        r=await E("(()=>{const i=document.querySelector('#zoom .holo .in'),s=getComputedStyle(i),r=i.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),s.backgroundColor,s.boxShadow,s.backgroundImage]})()")
        ck('白い板は正方形・まっ白・影やグラデーションなし',r[0]==r[1] and r[2]=='rgb(255, 255, 255)' and r[3]=='none' and r[4]=='none',r)
        await pg.screenshot(path=_os.path.join(TMP,'t92_zoom_own.png'))
        # 公式の QR（絵つき .sm のことが多い）
        ok=await E("""(()=>{closeZoom();closeView();const c=COORDS.find(c=>c.series==='ひみつのアイプリ'&&qrs(c).some(x=>x.q&&!c.cardQrs.includes(x)));if(!c)return false;openRelKey(c.key);return true})()""")
        await pg.wait_for_timeout(500)
        if ok:
            await E("(()=>{const c=COORD_BY[U.vkey],l=qrs(c),i=l.findIndex(x=>x.q&&!c.cardQrs.includes(x));openZoom(c,i,false)})()");await pg.wait_for_timeout(400)
            want=await E("""(async()=>{const it=qrs(zc)[zi],im=new Image();im.src=qrSrc(it);await im.decode();const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const g=c.getContext('2d');g.drawImage(im,0,0);const r=jsQR(g.getImageData(0,0,c.width,c.height).data,c.width,c.height);return r?r.data:null})()""")
            m=await measure()
            ck('公式の QR：まわりの白が4マス以上・帯はまっ白・同じ中身で読める',m and m['qz']>=4 and m['bad']==0 and m['text'] and m['text']==want,(m,want))
            ck('公式の QR（絵つき）も 390×844 で画面に入る',all(await fits(390,844) or [False]),await fits(390,844))
            await pg.screenshot(path=_os.path.join(TMP,'t92_zoom_official.png'))
        else:ck('公式の QR のあるコーデがある',False)
        # セーブデータ（openOneQr・svmode）
        await E("closeZoom();closeView();openOneQr({name:'テスト',rows:[]},0,{id:'t92s',series:'マイキャラ',part:'セーブ',name:'テスト',qr:btoa('DUMMYSAVE92')})");await pg.wait_for_timeout(400)
        m=await measure()
        ck('セーブデータの QR：まわりの白が4マス以上・帯はまっ白・読める',m and m['qz']>=4 and m['bad']==0 and m['text']=='DUMMYSAVE92',m)
        for vw,vh in [(390,844),(360,640)]:
            await pg.set_viewport_size({'width':vw,'height':vh});await pg.wait_for_timeout(300)
            f=await fits(vw,vh);ck(f'セーブデータの QR が {vw}×{vh} で画面に入る（よこにはみ出さない）',f and all(f),f)
        await pg.set_viewport_size({'width':390,'height':844});await E("closeZoom()")
        # 画面の大きさ（自分で入れた QR）
        for vw,vh in [(390,844),(390,664),(360,640),(844,390)]:
            await pg.set_viewport_size({'width':vw,'height':vh});await pg.wait_for_timeout(200)
            await open_key(K2);await E("(()=>{const c=COORD_BY[U.vkey];openZoom(c,qrs(c).findIndex(x=>x.addId==='t92a'),false)})()");await pg.wait_for_timeout(400)
            f=await fits(vw,vh);ck(f'QR 拡大が {vw}×{vh} で画面に入る',f and all(f),f)
            if (vw,vh)==(844,390):
                m=await measure();ck('よこ向きでも白が4マス以上',m and m['qz']>=4 and m['bad']==0,m);await pg.screenshot(path=_os.path.join(TMP,'t92_zoom_land.png'))
        await pg.set_viewport_size({'width':390,'height':844});await E("closeZoom();closeView()");await pg.wait_for_timeout(300)
        # 「カードで見る」にしたあとでも、QR をタップしたら「QRだけ」（前の出しかた zCard をおぼえていても）
        await open_key(K2);await E("zCard=true");await pg.click('#view .qbox[data-z] >> nth=0');await pg.wait_for_timeout(300)
        r=await E("""[zCard,!document.querySelector('#zoom .zseg [data-c="1"][aria-pressed="true"]'),!!document.querySelector('#zoom .holo .in img')]""")
        ck('「カードで見る」のあとでも、QR をタップしたら「QRだけ」で開く',r==[False,True,True],r)
        await E("closeZoom();closeView()");await pg.wait_for_timeout(300)

        # ---- 2. ごみ箱に入れたら「もとにもどす」----
        await open_key(K2);await E("(()=>{const c=COORD_BY[U.vkey];openZoom(c,qrs(c).findIndex(x=>x.addId==='t92a'),false)})()");await pg.wait_for_timeout(300)
        await pg.click('#zdel');await pg.wait_for_timeout(300);await pg.click('#dy');await pg.wait_for_timeout(500)
        r=await E("[$('toast').classList.contains('show'),$('toast').classList.contains('act'),$('toast').textContent]")
        ck('入れたら「ごみ箱に入れました［もとにもどす］」',r[0] and r[1] and 'ごみ箱に入れました' in r[2] and 'もとにもどす' in r[2],r)
        t=await E(rect('#toast .tact'));nav=await E(rect('#tabs'));fab=await E(rect('#fab'));pk=await E(rect('#pickbar'))
        ck('もとにもどすボタンは 44×44 以上・画面の中・＋や下のメニューと重ならない',t and t[2]-t[0]>=44 and t[3]-t[1]>=44 and t[0]>=0 and t[2]<=390 and t[3]<=844 and not ov(t,nav) and not ov(t,fab) and not ov(t,pk),(t,nav,fab,pk))
        r=await E("(()=>{const t=$('toast').getBoundingClientRect(),b=$('toast').querySelector('.tact').getBoundingClientRect(),e=document.elementFromPoint(t.left+8,(t.top+t.bottom)/2);return [getComputedStyle($('toast')).pointerEvents,!e||!$('toast').contains(e),document.elementFromPoint((b.left+b.right)/2,(b.top+b.bottom)/2)?.closest('.tact')!=null]})()")
        ck('押せるのはボタンだけ（お知らせの文の所は、うしろの画面にとどく）',r==['none',True,True],r)
        await pg.screenshot(path=_os.path.join(TMP,'t92_undo.png'))
        await pg.click('#toast .tact');await pg.wait_for_timeout(500)
        r=await E("[S.added.some(a=>a.id==='t92a'),!(S.trashRows||[]).some(a=>a.id==='t92a'),$('view').classList.contains('open')&&U.vkey===%r,document.querySelectorAll('#view .qbox[data-z]').length]"%K2)
        ck('押すと もどる（コーデ画面に QR が2つ）',r[:3]==[True,True,True] and r[3]==2,r)
        ck('もどしたら「もとにもどしました」',await E("$('toast').textContent.includes('もとにもどしました')&&!$('toast').classList.contains('act')"))
        # ごみ箱へ → すぐ次の QR を拡大したら、もとにもどすのお知らせは消える（拡大の「つぎ」や QR の白にかぶらない）
        await E("(()=>{const c=COORD_BY[U.vkey];openZoom(c,qrs(c).findIndex(x=>x.addId==='t92a'),false)})()");await pg.wait_for_timeout(300)
        await pg.click('#zdel');await pg.wait_for_timeout(300);await pg.click('#dy');await pg.wait_for_timeout(400)
        a1=await E("$('toast').classList.contains('act')&&$('toast').classList.contains('show')")
        await pg.click('#view .qbox[data-z] >> nth=0');await pg.wait_for_timeout(300)
        r=await E("[$('zoom').classList.contains('open'),!$('toast').classList.contains('show'),!$('toast')._act]")
        ck('ごみ箱へ → すぐ次の QR を拡大すると、もとにもどすは消える',a1 and r==[True,True,True],(a1,r))
        await E("closeZoom();restoreTrash(['t92a'])");await pg.wait_for_timeout(400)
        # さいごの QR：コーデごと消えて画面が閉じる → もどすと開きなおす
        await open_key(K1);await E("(()=>{const c=COORD_BY[U.vkey];openZoom(c,qrs(c).findIndex(x=>x.addId==='t92c'),false)})()");await pg.wait_for_timeout(300)
        await pg.click('#zdel');await pg.wait_for_timeout(300)
        ttl=await E("document.querySelector('#sheet h3').textContent")
        await pg.click('#dy');await pg.wait_for_timeout(500)
        r=await E("[!$('view').classList.contains('open'),!COORD_BY[%r]]"%K1)
        ck('さいごの QR：コーデごと ごみ箱へ・画面が閉じる','さいごのQR' in ttl and r==[True,True],(ttl,r))
        await pg.click('#toast .tact');await pg.wait_for_timeout(600)
        r=await E("[S.added.some(a=>a.id==='t92c'),$('view').classList.contains('open'),U.vkey===%r,document.querySelectorAll('#view .qbox[data-z]').length]"%K1)
        ck('もどすと そのコーデの画面を開きなおす',r==[True,True,True,1],r)
        await E("closeView()");await pg.wait_for_timeout(300)
        # 続けて2つ入れたら、もどせるのは あとのほうだけ
        await E("deleteAdded(['t92a']);deleteAdded(['t92b'])");await pg.wait_for_timeout(300)
        await pg.click('#toast .tact');await pg.wait_for_timeout(500)
        r=await E("[S.added.some(a=>a.id==='t92a'),S.added.some(a=>a.id==='t92b')]")
        ck('続けて入れたら、もどるのは あとのほうだけ',r==[False,True],r)
        await E("restoreTrash(['t92a'])");await pg.wait_for_timeout(300)
        # まとめて（えらぶ）：もどしても一覧のまま
        await E("deleteAdded(['t92a','t92b'])");await pg.wait_for_timeout(300)
        r=await E("$('toast').textContent")
        await pg.click('#toast .tact');await pg.wait_for_timeout(500)
        r2=await E("[S.added.some(a=>a.id==='t92a')&&S.added.some(a=>a.id==='t92b'),!$('view').classList.contains('open')]")
        ck('まとめて入れたら「2こ」・もどしても一覧のまま','2こ' in r and r2==[True,True],(r,r2))
        # 6秒で消える
        await E("deleteAdded(['t92c'])");await pg.wait_for_timeout(300)
        c=await E("(()=>{const b=$('toast').querySelector('.tact').getBoundingClientRect();return [(b.left+b.right)/2,(b.top+b.bottom)/2]})()")
        await pg.wait_for_timeout(4200)
        a1=await E(f"$('toast').classList.contains('show')&&!!document.elementFromPoint({c[0]},{c[1]})?.closest('.tact')")
        try:await pg.wait_for_function("!$('toast').classList.contains('show')",timeout=10000)
        except Exception:pass
        r=await E(f"[!$('toast').classList.contains('show'),!document.elementFromPoint({c[0]},{c[1]})?.closest('.tact')]")
        ck('4.5秒ではまだ押せる・6秒で消え、消えたあとはボタンが押せない',a1 and r==[True,True],(a1,r))
        # シート（ごみ箱など）を開いたら、もとにもどすは消える（古い一覧から「完全に消す」へ進めないように）
        await E("deleteAdded(['t92c'])");await pg.wait_for_timeout(300)
        await E("openTrash()");await pg.wait_for_timeout(400)
        r=await E("[$('scrim').classList.contains('open'),!$('toast').classList.contains('show'),!$('toast')._act]")
        ck('ごみ箱のシートを開くと、もとにもどすは消える',r==[True,True,True],r)
        await E("closeSheet()")
        await E("restoreTrash(['t92c'])");await pg.wait_for_timeout(2500)

        # ---- 3. ピンチで「よこ N まい」のピル ----
        cols="getComputedStyle(document.querySelector('#list .grid')).gridTemplateColumns.split(' ').length"
        async def pinch(cx,cy,a,b,steps=8):
            pts=lambda d:[{'x':cx-d/2,'y':cy,'id':1},{'x':cx+d/2,'y':cy,'id':2}]
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(a)})
            for i in range(1,steps+1):
                d=a+(b-a)*i/steps
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(d)});await asyncio.sleep(0.016)
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        pill="(()=>{const e=$('colpill'),r=e.getBoundingClientRect();return [e.classList.contains('show'),e.textContent.replace(/\\s+/g,''),Math.round((r.top+r.bottom)/2),Math.round(r.height)]})()"
        await E("closeZoom();closeView();closeSheet();U.tab='coords';U.ser='すべて';ls.set('aipri5-cols',4);applyView();refresh();$('toast').classList.remove('show')");await pg.wait_for_timeout(600)
        await pinch(195,520,90,220);await asyncio.sleep(0.1)
        r=await E(pill)
        ck('ひろげると すぐ「よこ3まい」のピル・お知らせ（toast）は出ない',await E(cols)==3 and r[0] and r[1]=='よこ3まい' and not await E("$('toast').classList.contains('show')"),(r,await E(cols)))
        ck('ピルは指のまん中より上・高さ48',r[2]<520 and r[3]==48,r)
        await pg.screenshot(path=_os.path.join(TMP,'t92_pill.png'))
        await pg.wait_for_timeout(1500)
        ck('ピルは すぐ消える（1.5秒後）',not (await E(pill))[0])
        await pinch(195,520,90,220);await asyncio.sleep(0.1)
        r=await E(pill)
        ck('はし（3まい）では「いちばん大きい」・列はかわらない',await E(cols)==3 and r[0] and 'いちばん' in r[1],r)
        await pg.wait_for_timeout(1600)
        await pg.emulate_media(reduced_motion='reduce')
        await pinch(195,520,220,90);await asyncio.sleep(0.05)
        r=await E(pill);ck('動きをへらす設定でも出る（よこ4まい）',await E(cols)==4 and r[0] and r[1]=='よこ4まい',r)
        await pg.wait_for_timeout(1200)
        ck('動きをへらす設定でも消える',not (await E(pill))[0])
        await pg.emulate_media(reduced_motion='no-preference')
        ck('ピルはシートの上に出る（重なり順）',await E("+getComputedStyle($('colpill')).zIndex>+getComputedStyle($('scrim')).zIndex&&getComputedStyle($('colpill')).pointerEvents==='none'"))
        await pg.set_viewport_size({'width':360,'height':640})
        await E("colPill('よこ10まいが いちばん小さいよ',600,true)");await pg.wait_for_timeout(200)
        r=await E(rect('#colpill'));ck('360 はばでも はしの知らせが見切れない',r and r[0]>=0 and r[2]<=360,r)

        bad=[n for n,v in OK if not v]
        print('ng',bad)
        print('errs',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
