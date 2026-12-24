import os as _os,json
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 13b（2026-12-11h）：アプリ ↔ 本物の GAS（gas/コード.gs）の v2 を、メモリのにせシートでつないで確かめる
#   移す（migrateToV2）→ 読む・お気に入り・ならび・NG・タグ・イベント・曲・QRをたす・ごみ箱・もとにもどす・完全に消す・関連カード・読みなおし・JSONバックアップ
import asyncio
from playwright.async_api import async_playwright
REAL=open(FIX+'/realrows.json').read()
GAS=open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','gas','コード.gs'),encoding='utf-8').read()
async def route(r):
    u=r.request.url
    if 'qrcode-generator' in u: return await r.fulfill(path=LIB+'/qrcode.js',content_type='application/javascript')
    if 'jsqr' in u.lower(): return await r.fulfill(path=LIB+'/jsQR.js',content_type='application/javascript')
    if 'aipri.jp' in u or 'akamaized' in u or 'jsdelivr' in u: return await r.abort()
    await r.continue_()
OK=[]
def ck(name,cond,info=''):
    OK.append((name,bool(cond)));print(('○ ' if cond else '× ')+name,info)
# にせの GAS を作って、前のシートにデータを入れ、migrateToV2 してから、google.script.run を本物の GAS の関数につなぐ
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
        b=await p.chromium.launch(**CHROME);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True,accept_downloads=True);await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'coords',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        await pg.add_init_script(path=LIB+'/gasfake.js');await pg.add_init_script('window.__GAS_CODE='+json.dumps(GAS));await pg.add_init_script(BRIDGE)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html');await pg.wait_for_selector('.card',timeout=120000);await pg.wait_for_timeout(3000)
        E=pg.evaluate
        mig=await E("window.__mig")
        ck('はじめに移した',mig['user_qrs']+mig['characters']+mig['my_coords']>0 and mig['user_cards']>=2,mig)
        ck('アプリは v2 で読む',await E("DB.v")==2,await E("[DB.v,__v2calls.slice(0,3)]"))
        n=await E("[S.added.length+(S.trashRows||[]).length,(window.__REAL||[]).filter(a=>a.qr||a.thumb).length]")
        ck('自分で入れたものが全部ある',n[0]==n[1],n)
        legacy=await E("[__snap('コレクション'),__snap('ついかしたQR')]")
        r=await E("(()=>{const c=COORD_BY['OA1-001'],s=cstate(c);return [s.fav,s.tags,s.ev,s.songs,s.ch,(st('OA1-001').ord||{}).fav,evOf(c)]})()")
        ck('見えないタグだったものが項目で読める',r[0] and r[1]==['すき'] and r[2]=='クリスマス' and r[3]==['ソングA'] and r[4] and r[5]==1 and r[6]=='クリスマス',r)
        ck('お気に入りの順',await E("favOrdered(COORDS.filter(c=>cstate(c).fav)).slice(0,2).map(c=>c.key)")==['OA1-001','OA1-002'])
        # お気に入り・ならび・タグ・イベント・NG を書く
        await E("(()=>{const c=COORD_BY['OA1-003'];setC(c,{fav:true,tags:['あお']});setRank('fav','OA1-003',0.5);setC(c,{ev:'なつ',songs:['ソングB']});const it=qrs(c).find(hasQr);if(it){window.__ngid=it.id;setNg(c,it,'商標')}})()");await pg.wait_for_timeout(800)
        r=await E("__row('user_cards','OA1-003')")
        ck('user_cards に保存（お気に入り・ならび・タグ・イベント・曲）',r and r['favorite']==True and r['fav_order']==0.5 and r['tags_json']=='["あお"]' and r['event_name']=='なつ' and r['song_name']=='ソングB',r)
        ngid=await E("window.__ngid||''")
        if ngid:
            r=await E("__row('user_qrs',window.__ngid)")
            ck('使えない（商標）は user_qrs.status',r and r['status']=='ng_trademark',r)
        ck('saveItem（前のしくみ）は使わない','saveItem' not in await E("__v2calls"))
        # QR をたす → ごみ箱 → もとにもどす → ごみ箱 → 完全に消す
        await E("""(async()=>{const id=await gs('addQr',{series:'おねがいアイプリ',name:'T90QR',coord:'T90コーデ',part:'トップス',chara:'',link:'',qr:btoa('T90'),photo:'',thumb:'',group:''});
          S.added=[...S.added,{id,series:'おねがいアイプリ',name:'T90QR',coord:'T90コーデ',part:'トップス',chara:'',link:'',qr:btoa('T90'),created:Date.now()}];window.__nid=id;cacheAdded();build();refresh()})()""");await pg.wait_for_timeout(500)
        nid=await E("window.__nid")
        r=await E("__row('user_qrs',window.__nid)")
        ck('addQr は addQrV2 で user_qrs へ',r and r['custom_label']=='T90QR' and 'addQrV2' in await E("__v2calls"),r)
        await E("deleteAdded([window.__nid])");await pg.wait_for_timeout(500)
        r=await E("[__row('user_qrs',window.__nid).deleted_at,S.trashRows.some(a=>a.id===window.__nid),S.added.some(a=>a.id===window.__nid)]")
        ck('ごみ箱＝deleted_at',str(r[0]).startswith('D:') and r[1] and not r[2],r)
        await E("restoreTrash([window.__nid])");await pg.wait_for_timeout(500)
        r=await E("[__row('user_qrs',window.__nid).deleted_at,S.added.some(a=>a.id===window.__nid)]")
        ck('もとにもどす＝deleted_at を消す',r[0]=='' and r[1],r)
        await E("deleteAdded([window.__nid])");await pg.wait_for_timeout(400)
        await E("purgeAdded([window.__nid])");await pg.wait_for_timeout(800)
        ck('完全に消す＝deleteQrV2',await E("!__row('user_qrs',window.__nid)&&!S.trashRows.some(a=>a.id===window.__nid)&&__v2calls.includes('deleteQrV2')"))
        # マイコーデ（関連カード）
        r=await E("""(async()=>{const c=COORDS.find(c=>c.series!=='マイコーデ'&&c.series!=='マイキャラ'&&c.parts.some(x=>x.qa));const x=c.parts.find(x=>x.qa);
          const pay={series:'マイコーデ',name:'T90MIX トップス',coord:'T90MIX',part:x.part||'トップス',chara:'',link:'',qr:mixQr(x),photo:'',thumb:'',group:'マイコーデ',ch:false};
          const id=await gs('addQr',pay);S.added=[...S.added,{id,...pay,created:Date.now()}];build();
          const m=COORDS.find(z=>z.series==='マイコーデ'&&z.name==='T90MIX');return [!!m,relatedOf(c).some(z=>z===m||z.key===(m&&m.key)),__row('my_coords','mix:T90MIX')]})()""")
        ck('マイコーデは my_coords（mix）にも',r[2] and r[2]['coord_type']=='mix',r[2])
        ck('関連カード（公式×マイコーデ）',r[0] and r[1],r[:2])
        # 読みなおしても同じ
        before=await E("JSON.stringify([Object.keys(S.items).sort(),S.added.map(a=>a.id).sort(),S.items['OA1-003']])")
        await E("pull()");await pg.wait_for_timeout(800)
        after=await E("JSON.stringify([Object.keys(S.items).sort(),S.added.map(a=>a.id).sort(),S.items['OA1-003']])")
        ck('読みなおしても同じ（サーバーの4シートから）',before==after,(len(before),len(after)))
        ck('前のシートは さわらない',await E("[__snap('コレクション'),__snap('ついかしたQR')]")==legacy)
        # バックアップ
        await pg.click('#gear');await pg.wait_for_timeout(200)
        async with pg.expect_download() as dl:
            await pg.click('#setexp')
        d=await dl.value
        r=await E("[!!window.__lastExport,window.__lastExport&&window.__lastExport.store,!!(window.__lastExport&&window.__lastExport.server&&window.__lastExport.server.tables&&window.__lastExport.server.tables.user_cards.length)]")
        ck('JSON バックアップ（4シートも）',r==[True,'v2',True] and d.suggested_filename.endswith('.json'),(r,d.suggested_filename))
        await E("closeSheet()")
        bad=[n for n,o in OK if not o]
        print('ng',bad)
        print('errors',errs if not bad else errs+['ng:'+','.join(bad)])
        await b.close()
asyncio.run(main())
