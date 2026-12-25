import os as _os,json,re
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
HERE=_os.path.dirname(_os.path.abspath(__file__));LIB=_os.path.join(HERE,'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 38a（2026-12-24e）：スクショを まとめて入れる（本物の GAS の コードに つなぐ）・カードと QR の 自動の切りぬき（実物 9まい）・一覧の わくを そろえる。390×844・タッチあり
import asyncio
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
GAS=open(_os.path.join(HERE,'..','gas','コード.gs'),encoding='utf-8').read()
BRIDGE=re.search(r'BRIDGE="""(.*?)"""',open(_os.path.join(HERE,'t90.py'),encoding='utf-8').read(),re.S).group(1)
# 実物の カードの場所（目で たしかめた：x,y,w,h）
TRUE={'d_tate1.jpg':(138,273,593,803),'d_tate2.jpg':(138,273,593,814),'d_tate3.jpg':(138,273,593,836),'d_yoko1.jpg':(105,559,658,423),'d_yoko2.jpg':(105,559,658,423),
  'w_tate1.jpg':(317,472,235,364),'w_yoko1.jpg':(152,472,565,364),'yu.png':(261,172,305,473),'yz.png':(273,126,314,489)}
FC=FIX+'/fc/'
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
        # ---- 1. 切りぬきの 正しさ（実物。3だんかいの 大きさで）
        r=await E("""async T=>{const out={};await ensureJsQR();for(const f in T)for(const k of [1,.75,1.387]){const a=new Image();a.src='/__fc/'+f;await a.decode();
            let im=a;if(k!==1){const c=document.createElement('canvas');c.width=Math.round(a.naturalWidth*k);c.height=Math.round(a.naturalHeight*k);const g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(a,0,0,c.width,c.height);im=new Image();im.src=c.toDataURL('image/jpeg',.92);await im.decode()}
            const r=await fcAnalyze(im),b=r.box;out[f+'@'+k]=[r.st,!!r.qr,b&&b.kind,b&&b.cut,b&&[b.x-T[f][0]*k,b.y-T[f][1]*k,b.x+b.w-(T[f][0]+T[f][2])*k,b.y+b.h-(T[f][1]+T[f][3])*k].map(v=>+(v/k).toFixed(1))]}return out}""",TRUE)
        bad={k:v for k,v in r.items() if v[0]!='ok' or not v[1] or max(abs(x) for x in v[4])>6};ck('実物 9まい × 大きさ3つ：カードだけ・ずれ 6px まで・QR も読める',not bad,bad or max(max(abs(x) for x in v[4]) for v in r.values()))
        ck('画面の しゅるい と「上が切れている」を 見わける',all((v[2][0]==k[0] or k[0]=='y') and ('yoko' in v[2])==('yoko' in k) and v[3]==k.startswith('d_tate') for k,v in r.items()),[(k,v[2],v[3]) for k,v in r.items() if '@1' in k and '@1.' not in k][:3])
        # ---- 2. ＋ → まとめて入れる
        await E("(()=>{S.added=S.added.filter(a=>kindOf(a)!=='fc'||!isCharaRow(a));build();U.tab='coords';U.ser='マイキャラ';mcGo('mine','');refresh()})()");await pg.wait_for_timeout(300)
        who=await E("myCharas()[0].name");await pg.click('#fab');await pg.wait_for_timeout(250)
        ck('＋のメニューに「スクショを まとめて入れる」（44px 以上・なんまいでも）',await E("(()=>{const i=$('fcbulk');return i&&i.multiple&&i.parentNode.getBoundingClientRect().height>=44})()"));await pg.screenshot(path=_os.path.join(TMP,'t112_menu.png'))
        # QR が 読めない 画像・画面の形が ちがう 画像・こわれた 画像
        await E("""async()=>{const mk=async(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,w,h);await f(g);return c.toDataURL('image/png').split(',')[1]};
          const qr=async t=>{const i=new Image();i.src=makeQr(btoa(t),6,12);await i.decode();return i};
          window.__odd=await mk(700,900,async g=>{g.fillStyle='#8cf';g.fillRect(100,40,400,380);g.drawImage(await qr('FRIEND-ODD'),420,600,200,200)});
          window.__blur=await mk(600,1000,async g=>{g.fillStyle='#fc8';g.fillRect(150,100,300,440);const q=await qr('FRIEND-BLUR-'+'X'.repeat(60));g.filter='blur(7px)';g.drawImage(q,200,650,200,200)})}""")
        import base64
        P=lambda n,t:{'name':n,'mimeType':'image/png','buffer':t}
        odd=base64.b64decode(await E("__odd"));blur=base64.b64decode(await E("__blur"));rd=lambda f:{'name':f,'mimeType':'image/jpeg','buffer':open(FC+f,'rb').read()}
        files=['d_tate1.jpg','d_yoko1.jpg','d_yoko2.jpg','d_tate2.jpg','d_tate3.jpg','w_tate1.jpg','w_yoko1.jpg']
        await pg.set_input_files('#fcbulk',[rd(f) for f in files]+[P('odd.png',odd),P('blur.png',blur),P('bad.png',b'xx'),rd('w_tate1.jpg')])
        await pg.wait_for_selector('.blk');ck('えらんだら すぐ 一覧（11まい）・よみとり中は 入れられない',await E("[document.querySelectorAll('.bli').length,$('blok').disabled]")==[11,True])
        await pg.fill('.bli >> nth=3 >> .field','よみとり中に かく');await pg.wait_for_function("!BULK.items.some(x=>x.st==='wait')",timeout=120000)
        ck('よみとり中に 書いた 名前は きえない',await E("[...document.querySelectorAll('.bli .field')].some(f=>f.value==='よみとり中に かく')&&BULK.items[3].name==='よみとり中に かく'"))
        r=await E("BULK.items.map(x=>x.st)");ck('実物 7まいは そのまま OK・形が ちがう＝見てね・読めない・開けない',r==['ok']*7+['check','noqr','bad','ok'],r)
        await E("document.activeElement.blur();drawBulk()");await pg.wait_for_timeout(200)
        ck('見てほしいものが 上',await E("[...document.querySelectorAll('.bli')].slice(0,2).map(x=>x.dataset.st).sort()")==['check','noqr'])
        ck('同じ スクショが 2まい → 知らせる',await E("bulkDup(BULK,BULK.items[10])")=='同じのが 2まい')
        ck('キャラが まだ：ボタンが「えらぶ」に なる',await E("[$('blok').disabled,$('blok').textContent]")==[False,'だれの カードか えらぶ（10まい）'],await E("$('blok').textContent"))
        await pg.tap('#blall');await pg.wait_for_selector('.blpk');await pg.wait_for_timeout(350);await pg.screenshot(path=_os.path.join(TMP,'t112_pick.png'));await pg.tap(f'.blpg [data-w="{who}"]');ck('1回 えらぶと ぜんぶに つく → 入れられる',await E("[$('blok').disabled,$('blok').textContent]")==[False,'10まい 入れる'],await E("$('blok').textContent"))
        r=await E("""(()=>{const s=$('sheet').getBoundingClientRect(),o=$('blok').getBoundingClientRect(),bad=[...document.querySelectorAll('.blk button,.blk .field')].filter(e=>{const r=e.getBoundingClientRect();return r.height<43.5||r.width<43.5||r.left<0||r.right>390.5}).map(e=>e.className+e.id);return [bad,o.bottom<=844,s.top>=0,document.querySelector('.bll').clientHeight]})()""")
        ck('ボタンは 44px 以上・［入れる］は いつも 見えている・一覧は 300px 以上',r[0]==[] and r[1] and r[2] and r[3]>=300,r);await pg.screenshot(path=_os.path.join(TMP,'t112_bulk.png'))
        # ---- 3. 名前の候補・1まいだけ べつのキャラ・はずす
        row=lambda i:'.bli[data-b="%s"]'%i
        ids=await E("BULK.items.map(x=>x.id)")
        nm=await E("COORDS.find(c=>c.series==='おねがいアイプリ'&&c.name.length>4).name");await pg.fill(row(ids[0])+' .field',nm[:4]);await pg.wait_for_timeout(200)
        await pg.tap(row(ids[0])+' .citem >> nth=0');r=await E("BULK.items[0].name");ck('コーデ名の 候補から 1タップ',len(r)>=4 and await E("i=>document.querySelector(`.bli[data-b=\"${i}\"] .field`).value===BULK.items[0].name",ids[0]),r)
        await pg.fill(row(ids[2])+' .field','おそろい');await pg.fill(row(ids[1])+' .field','おそろい')
        await pg.tap(row(ids[1])+' .blwho');await pg.wait_for_selector('.blpk')
        r=await E("(()=>{const s=$('sheet').getBoundingClientRect(),b=[...document.querySelectorAll('.blpg .opt')].map(e=>e.getBoundingClientRect());return [b.length,Math.min(...b.map(x=>x.height)),Math.round(s.top),Math.round(Math.max(...b.map(x=>x.bottom))),$('sheet').scrollHeight-$('sheet').clientHeight]})()")
        ck('キャラえらび：ぜんぶの 名前が スクロールなしで 1画面・44px',r[0]>=34 and r[1]>=43.5 and r[2]>=0 and r[3]<=844 and r[4]<=0,r);await pg.tap('.blpg [data-w="いのり"]');await pg.tap(row(ids[10])+' .blx');await pg.tap(row(ids[9])+' .blx');ck('はずせる',await E("BULK.items.length")==9)
        # ---- 4. 切りぬきを なおす・QR を おしえる
        await pg.tap(row(ids[7])+' .blp');await pg.wait_for_selector('#fccrop');await pg.tap('[data-r="0.643"]');await pg.wait_for_timeout(150)
        ck('切りぬき：よこ長に できる',await E("(()=>{const r=$('fccrop').getBoundingClientRect();return r.width/r.height>1.4})()"));await pg.screenshot(path=_os.path.join(TMP,'t112_crop.png'));await pg.tap('#blco');await pg.wait_for_selector('.blk')
        ck('なおしたら「見てね」が きえる・ほかの 入力は のこる',await E("BULK.items[7].st==='ok'&&BULK.items[1].who==='いのり'&&BULK.items[2].name==='おそろい'"))
        await pg.tap(row(ids[8])+' .blp');await pg.wait_for_selector('#bltap img');await pg.wait_for_timeout(200);bx=await pg.locator('#bltap img').bounding_box()
        await pg.touchscreen.tap(bx['x']+bx['width']*.5,bx['y']+bx['height']*.75);await pg.wait_for_function("!!$('bltap2')||!!document.querySelector('.blk')",timeout=60000);await pg.screenshot(path=_os.path.join(TMP,'t112_qr.png'))
        if await E("!!$('bltap2')"): await pg.tap('#blco');await pg.wait_for_selector('.blk')
        r=await E("[BULK.items[8].qr.slice(0,14),BULK.items[8].st,BULK.items[8].qr.length<49000]");ck('読めない QR は 写真のまま もてる',r[0]=='IMG:data:image' and r[2],r)
        # ---- 5. とじても のこる
        await E("closeSheet()");await pg.click('#fab');await pg.wait_for_timeout(200);ck('とじても ［つづき］から',await E("$('fcgo').textContent.includes('9まい')&&busyAny()"));await pg.tap('#fcgo');await pg.wait_for_selector('.blk')
        # ---- 6. 保存：はじめは 電波なし → もう一度（返事だけ とどかなかった ときも 2重に ならない）
        n0=await E("__F.sheets.my_coords._d.length");await E("window.__sv=__G.addQrsV2;__G.addQrsV2=l=>{__sv(l);throw new Error('とちゅうで 切れた')};0")
        await pg.tap('#blok');await pg.wait_for_function("BULK&&!BULK.busy",timeout=20000);ck('保存に しっぱい：ぜんぶ のこる・もう一度 おせる',await E("[BULK.items.length,$('blok').disabled,$('blst').textContent.includes('もう一度')]")==[9,False,True])
        await E("__G.addQrsV2=__sv;__v2calls.length=0");await pg.tap('#blok');await pg.wait_for_function("!BULK",timeout=20000);await pg.wait_for_timeout(500)
        r=await E("[__F.sheets.my_coords._d.filter(r=>String(r[0]).startsWith('u')).length,__v2calls.filter(x=>x==='addQrsV2').length,__v2calls.filter(x=>x==='addQrV2').length]")
        ck('まとめて 1回で 保存・2重に ならない',await E("__F.sheets.my_coords._d.length")==n0+9 and r[1]==1 and r[2]==0,[n0,r])
        r=await E("""ids=>ids.slice(0,9).map(i=>{const r=__row('my_coords',i),a=S.added.find(x=>x.id===i);return [r.title,JSON.parse(r.extra_json).chara,r.image_url.length<45000&&r.image_url===a.thumb,!!r.qr_data]})""",ids)
        ck('シートの中身：名前・キャラ・画像・QR',all(x[2] and x[3] for x in r) and r[1][:2]==['おそろい','いのり'] and r[2][:2]==['おそろい',who] and r[4][0]=='',r)
        ck('シートが とじて 一覧に 出る',await E("!$('scrim').classList.contains('open')&&document.querySelectorAll('#mcbox .card .fcs').length>=8"))
        # ---- 7. 一覧：わくが そろう・よこ長は 切らない・QR の印なし
        await E("window.pull=async()=>{}");await pg.wait_for_function("[...document.querySelectorAll('#mcbox .card img')].slice(0,8).every(i=>i.complete&&i.naturalWidth)",timeout=20000);await pg.wait_for_timeout(200)
        r=await E("""[...document.querySelectorAll('#mcbox .card')].map(c=>{const s=c.querySelector('.sleeve'),r=s.getBoundingClientRect(),im=s.querySelector('img');return {k:shown[+c.dataset.i].key,r:+(r.height/r.width).toFixed(2),w:s.classList.contains('fcland'),land:!!im&&im.naturalWidth>im.naturalHeight,fit:im&&getComputedStyle(im).objectFit,bg:s.style.getPropertyValue('--fcbg').length>50,mark:!!s.querySelector('.fcb')}})""")
        fc=[x for x in r if x['k'].startswith('FC:')];ck('わくは ぜんぶ 2:3',all(abs(x['r']-1.5)<.03 for x in r),[x['r'] for x in r]);ck('よこ長だけ 全体＋ぼかし',any(x['w'] for x in fc) and all(x['w']==x['land'] and (x['fit']=='contain')==x['w'] and x['bg']==x['w'] for x in fc),fc[:3]);r2=await E("""(()=>{const c=[...document.querySelectorAll('#mcbox .card')].filter(c=>c.querySelector('img')).slice(0,4).map(c=>{const s=c.querySelector('.sleeve').getBoundingClientRect(),i=c.querySelector('img').getBoundingClientRect(),b=c.getBoundingClientRect();return [s.top-b.top,s.width,i.width]});return [Math.max(...c.map(x=>Math.abs(x[0]-c[0][0])),...c.map(x=>Math.abs(x[1]-c[0][1]))),Math.max(...c.map(x=>x[1]-x[2]))]})()""")
        ck('わくの 上と はばが そろう・よこ長も わくの はば いっぱい',max(r2)<1.5,r2);ck('QR が あるカードに 印は 出ない',not any(x['mark'] for x in fc))
        await E("scrollTo(0,0)");await pg.screenshot(path=_os.path.join(TMP,'t112_list.png'))
        # ---- 8. タップ → 画像＋QR（もとの スクショと 同じ QR）・同じ名前の 関連
        await E("i=>openScan(fcCoords().find(x=>x.key==='FC:'+i))",ids[2]);await pg.wait_for_timeout(500)
        r=await E("""async()=>{const rd=async src=>{const i=new Image();i.src=src;await i.decode();return (await decodeShot(i)).map(x=>x.qr)};return [(await rd($('scq').src))[0],(await rd('/__fc/d_yoko2.jpg'))[0],$('screl').textContent.includes('関連キャラ')]}""");ck('出した QR が もとの スクショと 同じ',r[0] and r[0]==r[1]);ck('同じ コーデ名は 関連キャラに 出る',r[2]);await pg.screenshot(path=_os.path.join(TMP,'t112_scan.png'))
        await E("i=>openScan(fcPseudo(S.added.find(x=>x.id===i),null))",ids[8]);await pg.wait_for_timeout(300);ck('写真のままの QR も 出る',await E("$('scq').src.startsWith('data:image')&&$('scq').naturalWidth>50"));await E("closeZoom()")
        # ---- 9. 前の GAS（addQrsV2 が ない）→ 1まいずつ
        await E("""()=>{__G.addQrsV2=()=>{throw new Error('その機能はありません: addQrsV2')};__v2calls.length=0;fetch('/__fc/w_yoko1.jpg').then(r=>r.blob()).then(x=>openBulk([new File([x],'a.jpg',{type:'image/jpeg'})],'いのり'))}""")
        await pg.wait_for_function("BULK&&BULK.items.length&&BULK.items[0].st==='ok'",timeout=30000);ck('もう入っている QR は 知らせる・えらんでいた キャラが はいっている',await E("[bulkDup(BULK,BULK.items[0]),BULK.who]")==['もう入っています','いのり'])
        ck('前に えらんだ 名前を おぼえていて、じどうで 入る',await E("[BULK.items[0].who,BULK.items[0].auto]")==[who,True],await E('BULK.items[0].who'))
        await pg.tap('#blok');await pg.wait_for_function("!BULK",timeout=20000);ck('前の GAS でも 1まいずつ 入る',await E("__v2calls.filter(x=>x==='addQrV2').length")==1)
        # ---- 10. やめる → もとにもどす
        await E("fetch('/__fc/yu.png').then(r=>r.blob()).then(x=>openBulk([new File([x],'a.png',{type:'image/png'})],''))");await pg.wait_for_function("BULK&&BULK.items[0].st==='ok'",timeout=30000);await pg.tap('#blno');await pg.wait_for_timeout(200)
        ck('やめる',await E("!BULK&&!$('scrim').classList.contains('open')"));await pg.tap('#toast .tact');await pg.wait_for_selector('.blk');ck('まちがえて やめても もとにもどせる',await E("BULK.items.length===1"))
        bad=[n for n,o in OK if not o];print('ng',bad);print('errors',errs if not bad else errs+['ng:'+','.join(bad)]);await b.close()
asyncio.run(main())
