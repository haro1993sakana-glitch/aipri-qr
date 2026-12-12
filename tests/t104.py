import os as _os
FIX=_os.path.abspath(_os.environ.get('AIPRI_FIX',_os.path.join(_os.path.dirname(__file__),'fixtures')))
LIB=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'lib')
TMP=_os.environ.get('TMPDIR') or _os.environ.get('TEMP') or '/tmp'
CHROME={'executable_path':'/usr/bin/google-chrome'} if _os.path.exists('/usr/bin/google-chrome') else {}
# 25a（2026-12-12i）：ごみ箱で「本当に消してよいか」が わかるように
#  一覧の行＝［○ えらぶ（44px）］［サムネ 52px・名前・種類（色チップ）・消した日時・所属（シリーズ・パーツ・キャラ）］。マイコーデは「組み合わせのみ（元パーツは残ります）」
#  行をタップ → なかみ（大きい絵・QR・種類・所属・消した日・説明）→［もとにもどす］［完全に消す］。完全に消す前に 1回 確認（サムネ・名前・もとに戻せません）
#  ごみ箱に入れる前の説明（askTrash）は 種類で かえる：マイコーデ「もとのカードやパーツのQRは消えません」など
#  390×844・タッチあり
import asyncio,json,re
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
# 6つの種類の行：マイコーデ（QR は 公式アイテムの QR の コピー）・Webフレンドコード・セーブデータ・変更した画像・公式カードに追加したQR・新規カード
SETUP="""(()=>{const it=ITEMS.find(x=>x.src!=='mine'&&x.qa&&x.ht&&COORD_OF_ITEM[x.id]);
  const oc=COORDS.find(c=>c.series==='おねがいアイプリ'&&!c.loose&&!isNewCard(c)&&(c.img||c.cardArt)&&c.chara);
  const cv=document.createElement('canvas');cv.width=cv.height=40;const g=cv.getContext('2d');g.fillStyle='#E8338B';g.fillRect(0,0,40,40);const px=cv.toDataURL('image/png');
  window.T104={it:it.id,itName:it.name,oc:oc.key,ocName:nameOf(oc)||oc.name,ocChara:oc.chara,px};
  S.added=[...S.added.filter(a=>!isCharaRow(a)&&!String(a.id).startsWith('t104')),
  {id:'t104s',series:'マイキャラ',name:'テストA',coord:'',part:'セーブ',chara:'',link:'',qr:btoa('SAVE-104'),created:1},
  {id:'t104m',series:'マイコーデ',name:'ごみテストのコーデ トップス',coord:'ごみテストのコーデ',part:'トップス',chara:'あいら',link:'',qr:it.qa,created:2,group:'マイコーデ'},
  {id:'t104m2',series:'マイコーデ',name:'ごみテストのコーデ ボトムス',coord:'ごみテストのコーデ',part:'ボトムス',chara:'あいら',link:'',qr:btoa('T104-MB'),created:3,group:'マイコーデ'},
  {id:'t104f',series:'マイキャラ',name:'テストA',coord:'いのりにグミの服',part:'フレコ',chara:'いのり',link:'',qr:btoa('T104-FC'),thumb:px,created:4},
  {id:'t104p',series:'',name:oc.name,coord:oc.name,part:'絵',link:oc.key,qr:'',thumb:px,created:5},
  {id:'t104q',series:oc.series,name:oc.name,coord:oc.name,part:'トップス',chara:'',link:oc.key,qr:btoa('T104-Q'),created:6},
  {id:'t104n',series:'おねがいアイプリ',name:'じぶんのカード104',coord:'じぶんのカード104',part:'',chara:'',link:'',qr:btoa('T104-N'),created:7}];
  S.trash={};S.trashRows=[];cacheAdded();build();refresh()})()"""
NOTE="(document.querySelector('#sheet .trnote')||{}).textContent||''"
H3="(document.querySelector('#sheet h3')||{}).textContent||''"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        await ctx.add_init_script("localStorage.setItem('aipri5-tab',JSON.stringify({t:'fav',at:Date.now()}))")
        pg=await ctx.new_page();await pg.route('**/*',route)
        await pg.add_init_script('window.__REAL='+REAL);await pg.add_init_script(path=FIX+'/gasmock_real.js')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        E=pg.evaluate
        await pg.goto('http://localhost:8767/index.html')
        await pg.wait_for_function("COORDS.length>0&&!document.querySelector('#list .loading')",timeout=180000);await pg.wait_for_timeout(300)
        await E("window.pull=async()=>{}")   # 行をモックに通さず入れるので、45秒ごとの読みなおしで消えないように
        await E(SETUP);await pg.wait_for_timeout(300)
        T=await E("T104")
        # ---- 1. ごみ箱に入れる前の説明（種類ごと）
        kinds=await E("['t104m','t104m2','t104f','t104s','t104p','t104q','t104n'].map(id=>trKind(trRow(id)))")
        ck('行の種類：マイコーデ・Webフレンドコード・セーブ・変更した画像・追加したQR・新規カード',kinds==['my','my','fc','save','pic','qr','new'],kinds)
        mk=await E("(COORDS.find(c=>c.series==='マイコーデ'&&c.name==='ごみテストのコーデ')||{}).key||''")
        await E(f"(()=>{{closeView();openRelKey({mk!r})}})()");await pg.wait_for_timeout(500)
        await pg.click('#vtrash');await pg.wait_for_timeout(300)
        h3,note=await E(f"[{H3},{NOTE}]")
        ck('マイコーデの［ごみ箱へ］：見出し「このマイコーデを」',h3.startswith('このマイコーデを'),h3)
        ck('説明「このコーデの組み合わせだけ…もとのカードやパーツのQRは消えません」','このコーデの組み合わせだけを ごみ箱に入れます' in note and 'もとのカードやパーツのQRは消えません' in note,note)
        ck('説明の「消えません」は 太字',await E("!!document.querySelector('#sheet .trnote b')&&document.querySelector('#sheet .trnote b').textContent.includes('消えません')"))
        await pg.screenshot(path=_os.path.join(TMP,'t104_ask_my.png'))
        await pg.click('#dn');await pg.wait_for_timeout(300);await E("closeView()")
        n=await E("[trashNote(['t104m']),trashNote(['t104f']),trashNote(['t104p']),trashNote(['t104q']),trashNote(['t104n']),trashNote(['t104q','t104m'])]")
        ck('マイコーデの パーツ1つ：「マイコーデから はずして」＋消えません','マイコーデから はずして' in n[0] and 'もとのカードやパーツのQRは消えません' in n[0],n[0])
        ck('Webフレンドコード：「（セーブデータは消えません）」',n[1]=='このWebフレンドコードを ごみ箱に入れます。（セーブデータは消えません）',n[1])
        ck('変更した画像：「自分で変えた画像だけ…（公式の画像にもどります／カードやQRは消えません）」',n[2]=='自分で変えた画像だけを ごみ箱に入れます。（公式の画像にもどります／カードやQRは消えません）',n[2])
        ck('追加したQR：「自分で追加したこのQRだけ…（公式のカード情報は消えません）」',n[3]=='自分で追加したこのQRだけを ごみ箱に入れます。（公式のカード情報は消えません）',n[3])
        ck('新規カード：「自分で追加したこのカードを…（ごみ箱から もどせます）」',n[4]=='自分で追加したこのカードを ごみ箱に入れます。（ごみ箱から もどせます）',n[4])
        ck('まぜて入れる：まとめた言い方','えらんだもの' in n[5] and '消えません' in n[5],n[5])
        # Webフレンドコードの［消す］も 確認を はさむ（前は すぐ消えていた）
        await E("editFc(null,trRow('t104f'),'',false)");await pg.wait_for_timeout(300)
        await pg.click('#fcdel');await pg.wait_for_timeout(300)
        h3,note=await E(f"[{H3},{NOTE}]")
        fc_in=await E("S.added.some(a=>a.id==='t104f')")
        ck('Webフレンドコードの［消す］→ 確認（セーブデータは消えません）・まだ消えない',h3.startswith('このWebフレンドコードを') and 'セーブデータは消えません' in note and fc_in,(h3,note,fc_in))
        await pg.click('#dn');await pg.wait_for_timeout(300)
        ck('やめる → Webフレンドコードの シートに もどる・消えていない',await E("!!$('fcok')&&S.added.some(a=>a.id==='t104f')"))
        await E("closeSheet()");await pg.wait_for_timeout(200)
        # 新規カードの［ごみ箱へ］は「もどせます」が説明にあるので、下の「右上の ごみ箱から もどせます」は出さない（2回 言わない）
        await E("askTrash('このカードを ごみ箱に入れる？','',['t104n'])");await pg.wait_for_timeout(250)
        ck('「もどせます」は 1回だけ',await E("($('sheet').innerText.match(/もどせます/g)||[]).length")==1,await E("$('sheet').innerText"))
        await E("closeSheet()");await pg.wait_for_timeout(200)
        await E("askTrash('このQRを ごみ箱に入れる？','',['t104q'])");await pg.wait_for_timeout(250)
        ck('ほかは「右上の ごみ箱から もどせます」',await E("$('sheet').innerText.includes('右上の ごみ箱から もどせます')"))
        await E("closeSheet()");await pg.wait_for_timeout(200)

        # ---- 2. ごみ箱の一覧
        await E("deleteAdded(['t104n']);deleteAdded(['t104q']);deleteAdded(['t104p']);deleteAdded(['t104f']);deleteAdded(['t104m','t104m2'])");await pg.wait_for_timeout(300)
        await pg.tap('#trtop');await pg.wait_for_timeout(400)
        rows=await E("""[...document.querySelectorAll('#trashbox .trow')].map(r=>({id:r.dataset.id,name:r.querySelector('.tb b').textContent,kind:r.querySelector('.tkind').textContent,
          when:r.querySelector('.tm small').textContent,sub:(r.querySelector('.tsub')||{}).textContent||'',my:(r.querySelector('.tmy')||{}).textContent||'',
          img:!!r.querySelector('.tth img:not(.tq)[src]'),qr:!!r.querySelector('.tth img.tq'),h:r.getBoundingClientRect().height}))""")
        by={r['id']:r for r in rows}
        ck('6この行',len(rows)==6,[r['id'] for r in rows])
        ck('種類のチップ',[by[i]['kind'] for i in ['t104m','t104m2','t104f','t104p','t104q','t104n']]==['マイコーデ','マイコーデ','Webフレンドコード','変更した画像','追加したQR','新規カード'],[(r['id'],r['kind']) for r in rows])
        ck('消した日時（12/12 10:30 の形）',all(re.fullmatch(r'\d{1,2}/\d{1,2} \d{2}:\d{2}',r['when']) for r in rows),[r['when'] for r in rows])
        ck('マイコーデの行：「組み合わせのみ（元パーツは残ります）」',by['t104m']['my']=='組み合わせのみ（元パーツは残ります）' and by['t104f']['my']=='',by['t104m']['my'])
        ck('マイコーデの行の所属：シリーズ・パーツ・キャラ','マイコーデ' in by['t104m']['sub'] and 'トップス' in by['t104m']['sub'] and 'あいら' in by['t104m']['sub'],by['t104m']['sub'])
        ck('Webフレンドコードの行：名前＝コーデ名・所属に キャラ',by['t104f']['name']=='いのりにグミの服' and 'いのり' in by['t104f']['sub'] and 'マイキャラ' in by['t104f']['sub'],(by['t104f']['name'],by['t104f']['sub']))
        ck('変更した画像・追加したQR の名前は つないだ公式カードの名前',by['t104p']['name']==T['ocName'] and by['t104q']['name']==T['ocName'],(by['t104p']['name'],by['t104q']['name'],T['ocName']))
        ck('追加したQR の所属に パーツ・キャラ','トップス' in by['t104q']['sub'] and T['ocChara'] in by['t104q']['sub'],by['t104q']['sub'])
        ck('サムネ：写真のある行は その絵（Webフレンドコード・変更した画像）',by['t104f']['img'] and by['t104p']['img'])
        ck('サムネ：追加したQR は つないだ公式カードの絵（テストでは 公式の絵を読まないので 下の QR が見える）',await E("(()=>{const t=document.querySelector('#trashbox .trow[data-id=t104q] .tth');return !!t.querySelector('img.tq')&&!t.querySelector('img:not(.tq)')})()"))
        ck('サムネ：絵のない 新規カードは QR',by['t104n']['qr'] and not by['t104n']['img'])
        # マイコーデは もとのパーツの絵（アイテムの絵は あとから 読みこむ）
        await pg.wait_for_function("!!document.querySelector('#trashbox .trow[data-id=t104m] .tth img[data-ai]')?.getAttribute('src')||!!document.querySelector('#trashbox .trow[data-id=t104m] .tth>img:not(.tq)[src]')",timeout=30000)
        ck('サムネ：マイコーデは もとのパーツ（アイテム）の絵',await E("(()=>{const r=document.querySelector('#trashbox .trow[data-id=t104m] .tth');const im=r.querySelector('img:not(.tq)');return !!(im&&im.getAttribute('src')&&getComputedStyle(im).display!=='none'&&!r.querySelector('.ph'))})()"))
        ck('サムネは 48〜56px の角丸',await E("(()=>{const t=document.querySelector('#trashbox .tth'),r=t.getBoundingClientRect();return r.width>=48&&r.width<=56&&r.height===r.width&&parseFloat(getComputedStyle(t).borderRadius)>=6})()"))
        lay=await E("""(()=>{const bx=$('trashbox'),out=[];bx.querySelectorAll('.trow').forEach(r=>{const R=r.getBoundingClientRect(),c=r.querySelector('.tchk').getBoundingClientRect(),
          k=r.querySelector('.tkind').getBoundingClientRect(),b=r.querySelector('.tb b');out.push([R.right<=bx.getBoundingClientRect().right+0.5,c.width>=44&&c.height>=44,k.right<=R.right,b.getBoundingClientRect().right<=R.right])});
          return {rows:out,sx:bx.scrollWidth<=bx.clientWidth+1,page:document.documentElement.scrollWidth<=innerWidth}})()""")
        ck('390はば：はみ出し・よこスクロールなし（名前は …）',all(all(x) for x in lay['rows']) and lay['sx'] and lay['page'],lay)
        await pg.screenshot(path=_os.path.join(TMP,'t104_list.png'))
        # ○ で えらぶ（なかみは 開かない）
        await pg.tap('#trashbox .trow[data-id="t104q"] .tchk');await pg.wait_for_timeout(200)
        r=await E("[document.querySelector('#trashbox .trow[data-id=t104q]').classList.contains('on'),document.querySelector('#trashbox .trow[data-id=t104q] .tchk').getAttribute('aria-pressed'),$('tback').textContent,$('tpurge').disabled,!!$('trashbox')]")
        ck('○ をタップ：えらぶだけ（なかみは 開かない）・［もとにもどす（1）］',r==[True,'true','もとにもどす（1）',False,True],r)
        await pg.tap('#trashbox .trow[data-id="t104q"] .tchk');await pg.wait_for_timeout(150)
        ck('もう一度で はずれる',await E("[$('tback').disabled,$('tpurge').disabled]")==[True,True])

        # ---- 3. なかみ（プレビュー）
        await pg.tap('#trashbox .trow[data-id="t104m"] .tpv');await pg.wait_for_timeout(400)
        pv=await E("""(()=>{const dl=[...document.querySelectorAll('#sheet .tinfo dt')].map(d=>[d.textContent,d.nextElementSibling.textContent]);
          return {h3:document.querySelector('#sheet h3').textContent,dl,qr:!!document.querySelector('#sheet .tvq[src]'),big:!!document.querySelector('#sheet .tth.big'),note:document.querySelector('#sheet .trnote')?.textContent||'',
          btn:['tvb','tvr','tvp'].map(i=>{const r=$(i)&&$(i).getBoundingClientRect();return r?Math.round(r.height):0})}})()""")
        d=dict(pv['dl'])
        ck('なかみ：見出しは コーデ名',pv['h3']=='ごみテストのコーデ',pv['h3'])
        ck('なかみ：種類・シリーズ・コーデ・キャラ・パーツ・消した日',d.get('種類')=='マイコーデ' and d.get('シリーズ')=='マイコーデ' and d.get('パーツ')=='トップス' and d.get('キャラ')=='あいら' and re.fullmatch(r'\d{1,2}/\d{1,2} \d{2}:\d{2}',d.get('消した日','')),d)
        ck('なかみ：大きい絵と QR',pv['big'] and pv['qr'],pv)
        ck('なかみ：マイコーデは「組み合わせだけ…もとのカードやパーツのQRは消えません」','組み合わせだけ' in pv['note'] and 'もとのカードやパーツのQRは消えません' in pv['note'],pv['note'])
        ck('なかみの ボタンは 44px 以上',all(h>=44 for h in pv['btn']),pv['btn'])
        await pg.screenshot(path=_os.path.join(TMP,'t104_preview.png'))
        await pg.tap('#tvb');await pg.wait_for_timeout(300)
        ck('［‹ ごみ箱］で 一覧に もどる',await E("document.querySelectorAll('#trashbox .trow').length")==6)
        # Webフレンドコード・変更した画像 の なかみ
        await pg.tap('#trashbox .trow[data-id="t104f"] .tpv');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,Object.fromEntries([...document.querySelectorAll('#sheet .tinfo dt')].map(d=>[d.textContent,d.nextElementSibling.textContent])),"+NOTE+",!!document.querySelector('#sheet .tth.big img[src]'),!!document.querySelector('#sheet .tvq')]")
        ck('Webフレンドコードの なかみ：キャラ・セーブデータは そのまま・写真と QR',r[0]=='いのりにグミの服' and r[1].get('種類')=='Webフレンドコード' and r[1].get('キャラ')=='いのり' and 'セーブデータは そのまま' in r[2] and r[3] and r[4],r)
        await pg.tap('#tvb');await pg.wait_for_timeout(250)
        await pg.tap('#trashbox .trow[data-id="t104p"] .tpv');await pg.wait_for_timeout(300)
        r=await E("[!!document.querySelector('#sheet .tth.big img[src]'),!document.querySelector('#sheet .tvq'),"+NOTE+"]")
        ck('変更した画像の なかみ：絵だけ（QR なし）・公式の画像に もどっている',r[0] and r[1] and '公式の画像' in r[2],r)
        # なかみから もどす
        await pg.tap('#tvr');await pg.wait_for_timeout(500)
        r=await E("[S.added.some(a=>a.id==='t104p'),!(S.trashRows||[]).some(a=>a.id==='t104p'),document.querySelectorAll('#trashbox .trow').length,$('trtop').dataset.n]")
        ck('なかみの［もとにもどす］：もどって 一覧（5こ）・ヘッダーの数も 5',r==[True,True,5,'5'],r)

        # ---- 4. 完全に消す前の確認
        await pg.tap('#trashbox .trow[data-id="t104m"] .tpv');await pg.wait_for_timeout(300)
        await pg.tap('#tvp');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,[...document.querySelectorAll('#sheet .tpi')].map(x=>[!!x.querySelector('.tth'),x.querySelector('b').textContent,x.querySelector('.tkind').textContent]),(document.querySelector('#sheet .tgone')||{}).textContent||'',"+NOTE+"]")
        ck('完全に消す → 確認：サムネ・名前・種類',r[0]=='完全に消しますか？' and r[1]==[[True,'ごみテストのコーデ','マイコーデ']],r[:2])
        ck('確認：「もとに戻せません」',  'もとに戻せません' in r[2],r[2])
        ck('確認：マイコーデは「もとのカード・パーツは残ります」','もとのカード・パーツは残ります' in r[3],r[3])
        ck('まだ消えていない',await E("(S.trashRows||[]).some(a=>a.id==='t104m')"))
        await pg.screenshot(path=_os.path.join(TMP,'t104_purge.png'))
        await pg.tap('#dn');await pg.wait_for_timeout(300)
        ck('やめる → なかみに もどる',await E(H3)=='ごみテストのコーデ' and await E("!!$('tvp')"))
        await pg.tap('#tvp');await pg.wait_for_timeout(250);await pg.tap('#dy')
        await pg.wait_for_function("!!$('trashbox')||!!document.querySelector('#sheet .empty')",timeout=30000);await pg.wait_for_timeout(300)
        r=await E("[!(S.trashRows||[]).some(a=>a.id==='t104m'),!S.added.some(a=>a.id==='t104m'),document.querySelectorAll('#trashbox .trow').length,$('trtop').dataset.n]")
        ck('完全に消す：消えて ごみ箱の一覧（4こ）',r==[True,True,4,'4'],r)
        ck('もとの公式アイテムは のこる',await E(f"!!ITEM_BY[{T['it']!r}]"))
        # 一覧で2こ えらんで 完全に消す → 2こ分の確認（やめる → 一覧）
        await pg.tap('#trashbox .trow[data-id="t104q"] .tchk');await pg.tap('#trashbox .trow[data-id="t104n"] .tchk');await pg.tap('#tpurge');await pg.wait_for_timeout(300)
        r=await E("[document.querySelector('#sheet h3').textContent,document.querySelectorAll('#sheet .tpi').length,!document.querySelector('#sheet .trnote')]")
        ck('2こ えらんで 完全に消す → 「2こを 完全に消しますか？」・2こ並ぶ・マイコーデがなければ 残ります は出ない',r==['2こを 完全に消しますか？',2,True],r)
        await pg.tap('#dn');await pg.wait_for_timeout(300)
        ck('やめる → 一覧に もどる（消えていない）',await E("document.querySelectorAll('#trashbox .trow').length")==4)
        await E("closeSheet()")
        bad=[n for n,c in OK if not c]
        print('errors',errs if not bad else errs+['ng:'+'・'.join(bad)])
        await b.close()
asyncio.run(main())
