// ==== src/js/01-config.js：シリーズ・パーツなどの決まりごと・キャラの名前 ====
const SERIES=[{key:'すべて',label:'すべて'},{key:'ひみつのアイプリ',label:'ひみつ'},{key:'おねがいアイプリ',label:'おねがい'},{key:'ワッチャプリマジ',label:'プリマジ'},{key:'アイプリバース',label:'バース'},{key:'マイコーデ',label:'マイコーデ'},{key:'マイキャラ',label:'マイキャラ'}];
const MINE_SERS=['マイコーデ','マイキャラ','ついか','すべて'];
// 上のタブ（図鑑のシリーズ）は5つだけ。マイキャラ・マイコーデは下のメニューの「マイキャラ」から（UI再設計 11a）
const SERIES_TOP=[...SERIES.filter(x=>x.key!=='マイコーデ'&&x.key!=='マイキャラ'),{key:'ついか',label:'ついか'}];
const ADD_SERIES=['おねがいアイプリ','ひみつのアイプリ','アイプリバース','ワッチャプリマジ','そのほか'];
const CHARA_BY={
  'ひみつのアイプリ':['ひまり','みつき','つむぎ','サクラ','タマキ','アイリ','リンリン','チィ'],
  'おねがいアイプリ':['いのり','あおい','ぐみ','おりびあ','ナナ','エマ','フォーチュ'],
  'ワッチャプリマジ':['まつり','ひな','れもん','みるき','あうる','あまね','ジェニファー','ひめめ','みゃむ','チムム','きゃろん']};
CHARA_BY['アイプリバース']=CHARA_BY['ひみつのアイプリ'];
// 39a 公式の カードには いるけれど、脇役の キャラ：おねがい・ひみつの 名前には 出さず「その他」に まとめる（使う人の 希望）
const MOB_CHARAS=['アイナ','モモカ'];
const CHARAS=[...new Set(Object.values(CHARA_BY).flat())];
const PARTS=['フルコーデ','アウター','ワンピ','トップス','ボトムス','シューズ','アクセ'];
const PART_ORDER=p=>{const i=PARTS.indexOf(p);return i<0?9:i};
// 26a 全身の順（コーデを作る の 保存の確認・つくったマイコーデの QR のならび）。アクセ2＝2こめのアクセ
const BODY_ORDER=['アウター','アクセ','アクセ2','ワンピ','トップス','ボトムス','シューズ'];
const ATTR_ORDER=['うた','ダンス','ファッション','すき','ゆめ','ゆうじょう','ゆうき','じょうねつ','きぼう','きせき'];
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ic=n=>`<svg class="i"><use href="#i-${n}"/></svg>`;
const baseChara=ch=>String(ch||'').replace(/^ダーク/,'').replace(/（.*$/,'').trim();
const charaKey=ch=>CHARAS.includes(baseChara(ch))?baseChara(ch):'そのほか';
const EXTRA_COLOR={};const EXTRA_PALETTE=['#C77DFF','#00A6A6','#FF5D8F','#7A8B00','#E07A1F','#3A86FF'];
const cvar=ch=>{const k=charaKey(ch);return EXTRA_COLOR[k]?`--c:${EXTRA_COLOR[k]}`:`--c:var(--c-${k},var(--c-そのほか))`};
// 公式の一覧に新しいキャラ（例：5だんのフォーチュ）が出てきたら、しぼりこみ・色わけにも自動で足す
// じぶんで追加したQRにつけたキャラ（公式の一覧にないもの）
const userCharas=()=>[...new Set((S.added||[]).filter(a=>!isCharaRow(a)&&a.chara).map(a=>baseChara(a.chara)))].filter(x=>x&&!Object.values(CHARA_BY).flat().includes(x));
function learnCharas(){
  const n={};
  COORDS.forEach(c=>{const b=baseChara(c.chara);if(!b||CHARAS.includes(b)||MOB_CHARAS.includes(b)||/[＆&・/／、,\s]/.test(b)||b.length>8)return;
    const mine=qrs(c).some(x=>x.addId)||String(c.key).startsWith('mine:');
    const k=c.series+'|'+b;n[k]=(n[k]||0)+(mine?2:1)});
  Object.entries(n).forEach(([k,v])=>{if(v<2)return;const [ser,b]=k.split('|');
    if(!CHARAS.includes(b)){CHARAS.push(b);EXTRA_COLOR[b]=EXTRA_PALETTE[(CHARAS.length)%EXTRA_PALETTE.length]}
    if(CHARA_BY[ser]&&!CHARA_BY[ser].includes(b))CHARA_BY[ser].push(b)});
}
const norm=s=>String(s||'').normalize('NFKC').replace(/\s+/g,'').replace(/コーデ$/,'');
const ls={get(k,d){try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},
          set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
