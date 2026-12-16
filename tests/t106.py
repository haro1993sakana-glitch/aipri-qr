import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 28a（2026-12-12l）：デザインを 案A「ゆめかわミルキーリボン」に
#  ① 文字の コントラスト：主な 画面の 見えている 文字を ぜんぶ しらべて、うしろの 色との 比が 4.5：1 以上（大きい字は 3：1）
#     （うしろの色は 親を たどって 重ねる。グラデーションは どの色でも とおること。押せないボタン・うすくした 所は のぞく）
#  ② かざり：地の 水玉・チェック（html）・ヘッダーの レース・きょう使う の リボン・カードの リボン・＋の きらめき・下のメニューの ハート
#  ③ 形：カードは 角まる 14px・ミルキーピンクの 枠。タブ・下のメニュー・＋ は 44px 以上のまま。QR が そろった は こい ミドリ。＋の きらめきは 3回で 止まる
#  28b・28c：⚙️ の ボタンは ぜんぶ 44px 以上（［ほぞん］・よこの数・カードの名前）・えらんだ カードは 外がわに ピンクの 輪（絵の 上でも 見える）
#  390×844・タッチあり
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
# 見えている 文字の コントラストを しらべる（root の中）。だめなものを かえす
CONTRAST="""(sel=>{const root=document.querySelector(sel)||document.body;
  const P=s=>{const m=String(s).match(/rgba?\\(([^)]+)\\)/);if(!m)return null;const a=m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number);return {r:a[0],g:a[1],b:a[2],a:a.length>3?a[3]:1}};
  const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b)};
  const over=(t,b)=>({r:t.r*t.a+b.r*(1-t.a),g:t.g*t.a+b.g*(1-t.a),b:t.b*t.a+b.b*(1-t.a),a:1});
  const bgs=el=>{const st=[];for(let e=el;e;e=e.parentElement){const cs=getComputedStyle(e);
      const lin=/linear-gradient/.test(cs.backgroundImage)?[...cs.backgroundImage.matchAll(/rgba?\\([^)]+\\)/g)].map(m=>P(m[0])).filter(c=>c&&c.a>0):[];
      const bc=P(cs.backgroundColor),pb=getComputedStyle(e,'::before'),pre=pb.content!=='none'&&pb.position==='absolute'&&+pb.zIndex<0?P(pb.backgroundColor):null;
      st.push({lin,bc,pre});if(lin.some(c=>c.a>=1)||(bc&&bc.a>=1))break}
    let cs=[{r:255,g:255,b:255,a:1}];
    for(let i=st.length-1;i>=0;i--){const {lin,bc,pre}=st[i];if(bc&&bc.a>0)cs=cs.map(c=>over(bc,c));if(lin.length){const n=[];cs.forEach(c=>lin.forEach(g=>n.push(over(g,c))));cs=n}
      if(pre&&pre.a>0)cs=cs.map(c=>over(pre,c))}
    return cs};
  const op=el=>{let o=1;for(let e=el;e;e=e.parentElement)o*=+getComputedStyle(e).opacity;return o};
  const bad=[];let n=0;
  root.querySelectorAll('*').forEach(el=>{if(!el.childNodes.length)return;
    const t=[...el.childNodes].filter(x=>x.nodeType===3).map(x=>x.textContent).join('').trim();if(!t)return;
    const r=el.getBoundingClientRect();if(r.width<2||r.height<2||r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth)return;
    const cs=getComputedStyle(el);if(cs.visibility!=='visible'||/text/.test(cs.backgroundClip+cs.webkitBackgroundClip))return;
    if(el.closest('[disabled],[aria-disabled="true"],[aria-hidden="true"]')||op(el)<.6)return;
    const fc=P(cs.color);if(!fc||fc.a===0)return;
    const fs=parseFloat(cs.fontSize),fw=+cs.fontWeight||400,big=fs>=24||(fs>=18.66&&fw>=700),need=big?3:4.5;
    let worst=99,wb=null;bgs(el).forEach(b=>{const f=fc.a<1?over(fc,b):fc,c=(Math.max(L(f),L(b))+.05)/(Math.min(L(f),L(b))+.05);if(c<worst){worst=c;wb=b}});
    n++;if(worst<need)bad.push([el.tagName.toLowerCase()+(el.id?'#'+el.id:'')+(el.className&&typeof el.className==='string'?'.'+el.className.trim().split(/\\s+/).join('.'):''),t.slice(0,16),+worst.toFixed(2),cs.color,wb&&('rgb('+[wb.r,wb.g,wb.b].map(Math.round)+')')])});
  return {n,bad}})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(400)
        await E("window.pull=async()=>{}")
        await E("""(()=>{S.added=[...S.added.filter(a=>!isCharaRow(a)&&a.series!=='マイコーデ'),{id:'t106s',series:'マイキャラ',name:'ゆめ',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-106'),created:1},
          {id:'t106m',series:'マイコーデ',name:'ゆめコーデ トップス',coord:'ゆめコーデ',part:'トップス',chara:'ゆめ',link:'',qr:btoa('T106-M'),photo:'',thumb:'',group:'マイコーデ'}];
          const fav=COORDS.filter(c=>c.series==='アイプリバース').slice(0,6);fav.forEach(c=>setC(c,{fav:true}));todaySet([fav[0].key,fav[1].key]);
          S.trash={t106x:Date.now()};S.trashRows=[{id:'t106x',series:'マイコーデ',name:'けしたコーデ トップス',coord:'けしたコーデ',part:'トップス',chara:'',link:'',qr:btoa('T106-X'),photo:'',thumb:'',group:'マイコーデ'}];
          cacheAdded();build();refresh()})()""")
        await pg.wait_for_timeout(500)
        async def chk(name,sel='body'):
            r=await E(CONTRAST+"('"+sel+"')")
            ck(name+'：文字の コントラスト 4.5：1 以上（'+str(r['n'])+'こ）',not r['bad'],r['bad'][:8])
        # ---- お気に入り（きょう使う）
        await pg.tap('#tabs [data-t="fav"]');await pg.wait_for_timeout(700)
        await chk('お気に入り・きょう使う')
        d=await E("""(()=>{const h=getComputedStyle(document.documentElement),a=getComputedStyle(document.querySelector('header'),'::after'),t=document.querySelector('.today'),
          ta=t&&getComputedStyle(t,'::after'),f=getComputedStyle($('fab'),'::before'),nv=document.querySelector('nav.bottom [aria-current="page"]'),na=nv&&getComputedStyle(nv,'::after');
          const sl=document.querySelector('#list .grid .sleeve'),ss=sl&&getComputedStyle(sl);
          return {bg:/radial-gradient/.test(h.backgroundImage)&&/repeating-linear-gradient/.test(h.backgroundImage),lace:/radial-gradient/.test(a.backgroundImage),
            bow:!!ta&&/svg/.test(ta.backgroundImage),spark:/svg/.test(f.backgroundImage),heart:!!na&&/svg/.test(na.backgroundImage),
            rad:ss&&ss.borderTopLeftRadius,frame:ss&&ss.boxShadow,it:f.animationIterationCount,
            own:(()=>{const o=document.querySelector('#list .grid .own:not(.part):not(.none)');return o&&[getComputedStyle(o).backgroundColor,getComputedStyle(o).color]})(),fab:[$('fab').offsetWidth,$('fab').offsetHeight],nav:[...document.querySelectorAll('nav.bottom button')].map(b=>b.offsetHeight)}})()""")
        ck('地は 水玉＋チェック（html）・ヘッダーの レース',d['bg'] and d['lace'],d)
        ck('きょう使う に リボン・＋に きらめき・下のメニューの えらんだ所に ハート',d['bow'] and d['spark'] and d['heart'],d)
        ck('カードは 角まる 14px・ミルキーピンクの 枠（#FFE0E8）',d['rad']=='14px' and 'rgb(255, 224, 232)' in d['frame'],(d['rad'],d['frame']))
        ck('＋の きらめきは 3回で 止まる（ずっと うごくと スクロールが 重い）',d['it']=='3',d['it'])
        ck('QR が そろった は こい ミドリに 白い字（ひと目で わかる）',d['own']==['rgb(27, 127, 92)','rgb(255, 255, 255)'],d['own'])
        ck('＋は 56px・下のメニューは 44px 以上のまま',d['fab']==[56,56] and all(h>=44 for h in d['nav']),(d['fab'],d['nav']))
        await pg.screenshot(path=_os.path.join(TMP,'t106_fav.png'))
        # ---- 図鑑（タブ・カード・リボン）
        await pg.tap('#tabs [data-t="coords"]');await pg.wait_for_timeout(700)
        await chk('図鑑')
        r=await E("""(()=>{const s=document.querySelector('#list .grid .sleeve:not(:has(.heart))'),a=s&&getComputedStyle(s,'::after'),q=s&&s.querySelector('.qrn,.own');
          const ab=s&&s.getBoundingClientRect(),qb=q&&q.getBoundingClientRect(),bw=a&&{l:ab.left+parseFloat(a.left),t:ab.top+parseFloat(a.top),w:parseFloat(a.width),h:parseFloat(a.height)};
          const on=document.querySelector('.seg button[aria-pressed="true"]');
          return {bow:!!a&&/svg/.test(a.backgroundImage),hit:!!(bw&&qb&&bw.l+bw.w>qb.left&&bw.t<qb.bottom&&bw.t+bw.h>qb.top),seg:on&&[getComputedStyle(on).color,on.offsetHeight]}})()""")
        ck('カードの リボンは QR の数と かさならない',r['bow'] and not r['hit'],r)
        ck('えらんだ シリーズの タブは 白い字',r['seg'] and r['seg'][0]=='rgb(255, 255, 255)',r['seg'])
        await pg.screenshot(path=_os.path.join(TMP,'t106_zukan.png'))
        # 28b：えらぶ → えらんだ カードは 外がわに 白＋ピンクの 輪（絵の 下に かくれない）
        await E("startPick()");await pg.wait_for_timeout(400)
        await pg.tap('#list .grid .card >> nth=1');await pg.wait_for_timeout(250)
        r=await E("""(()=>{const c=document.querySelector('#list .grid .card.picked'),s=c&&c.querySelector('.sleeve'),cs=s&&getComputedStyle(s);
          const o=document.querySelector('#list .grid .card:not(.picked) .sleeve');
          return c&&{sh:cs.boxShadow,ol:cs.outlineStyle,other:getComputedStyle(o).boxShadow,pressed:c.getAttribute('aria-pressed')}})()""")
        ck('えらんだ カードは 外がわに ピンクの 輪（ほかの カードとは ちがう）',r and r['pressed']=='true' and 'rgb(194, 45, 97) 0px 0px 0px 5.5px' in r['sh'] and r['ol']=='none' and r['sh']!=r['other'],r)
        await pg.screenshot(path=_os.path.join(TMP,'t106_picked.png'))
        await E("U.picking=false;U.pick.clear();refresh()");await pg.wait_for_timeout(300)
        # ---- マイキャラ（タイル → ゆめ）
        await pg.tap('#tabs [data-t="chara"]');await pg.wait_for_timeout(500)
        await E("U.mcGrp='mine';U.mcSel='';ls.set('aipri5-mcsel','');refresh()");await pg.wait_for_timeout(400)
        await chk('マイキャラ（キャラのタイル）')
        ck('マイキャラの アイコンは レース（点々の ふち）',await E("getComputedStyle(document.querySelector('.mct .svic')).outlineStyle")=='dotted')
        await pg.tap('.mct[data-k="c:ゆめ"]');await pg.wait_for_timeout(500)
        await chk('マイキャラ（ゆめ）')
        await pg.tap('#fab');await pg.wait_for_timeout(400)
        await chk('＋の シート','#sheet')
        await E("closeSheet()");await pg.wait_for_timeout(300)
        # ---- コーデの画面・QR 拡大
        k=await E("COORDS.find(c=>c.series==='アイプリバース'&&qrs(c).length>=3).key")
        await E("openRelKey('"+k+"')");await pg.wait_for_timeout(800)
        await chk('コーデの画面','#view')
        ck('コーデの画面：上の まとまりは 白い フリルの カード',await E("(()=>{const c=document.querySelector('#view .chead'),s=getComputedStyle(c);return s.backgroundColor==='rgb(255, 255, 255)'&&/radial-gradient/.test(getComputedStyle(c,'::before').backgroundImage)})()"))
        await pg.tap('#view .qbox >> nth=0');await pg.wait_for_timeout(500)
        await chk('QR の 拡大','#zoom')
        z=await E("(()=>{const i=document.querySelector('#zoom .holo .in img');if(!i)return null;const p=i.parentElement,cs=getComputedStyle(p);return [Math.round(i.getBoundingClientRect().width),cs.backgroundColor,getComputedStyle(i).opacity,getComputedStyle(i).filter]})()")
        ck('QR の 拡大は 白い 地のまま・大きい（読みやすさ そのまま）',z and z[0]>=240 and z[1]=='rgb(255, 255, 255)' and z[2]=='1' and z[3]=='none',z)
        await pg.screenshot(path=_os.path.join(TMP,'t106_zoom.png'))
        await E("closeZoom()");await E("closeView()");await pg.wait_for_timeout(300)
        # ---- コーデを作る・設定・ごみ箱・タグ
        await E("openMix({chara:'ゆめ'})");await pg.wait_for_timeout(600)
        await pg.tap('#mplist .mpi >> nth=0');await pg.wait_for_timeout(300)
        await chk('コーデを作る','#sheet')
        await E("closeSheet()");await pg.wait_for_timeout(300)
        await pg.tap('#gear');await pg.wait_for_timeout(400)
        await chk('設定','#sheet')
        sz=await E("(()=>{const r=$('setexp').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
        ck('⚙️ の［ほぞん］は 高さ 44px（前は 20px）',sz[1]>=44 and sz[0]>=44,sz)
        sm=await E("[...document.querySelectorAll('#sheet button')].map(b=>{const r=b.getBoundingClientRect();return [b.textContent.trim().slice(0,8),Math.round(r.width),Math.round(r.height)]}).filter(x=>x[1]<44||x[2]<44)")
        ck('28c：⚙️ の ボタンは ぜんぶ 44px 以上（よこの数は 4つずつ 2だん・前は 34px）',not sm,sm)
        await E("closeSheet()");await pg.wait_for_timeout(300)
        await pg.tap('#trtop');await pg.wait_for_timeout(500)
        await chk('ごみ箱','#sheet')
        await E("closeSheet()");await pg.wait_for_timeout(300)
        await pg.tap('#tabs [data-t="tags"]');await pg.wait_for_timeout(600)
        await chk('タグ')
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
