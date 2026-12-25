// ==== src/js/05-filters.js：つかいかたの説明（MANUAL）・しぼりこみ・ならべかえ・バッジ ====
// 13b：タグはユーザーのタグだけ。イベント・曲はしぼりこみのときだけ「イベント:」「曲:」の形（記録には入らない）
const sysTag=t=>/^(イベント|曲):/.test(t);
// ⑥ イベント（クリスマスなど）：タグ「イベント:○○」。グミは名前から自動でも分ける
const EV_AUTO=[['クリスマス',/クリスマス|サンタ|トナカイ|ホーリーナイト|スノー/],['ハロウィン',/ハロウィン|パンプキン|ゴースト|おばけ/],['バレンタイン',/バレンタイン|ショコラ/],['おしょうがつ',/おしょうがつ|ニューイヤー|ふりそで|しょうがつ/],['なつ',/サマー|なつまつり|ゆかた|マリン|ビーチ/]];
const evOf=c=>{const t=cstate(c).ev;if(t)return t;if(!/グミ/.test(c.group||''))return '';const n=c.name+' '+(c.note||'');const h=EV_AUTO.find(([,r])=>r.test(n));return h?h[0]:''};
const songsOf=c=>cstate(c).songs;
const allSongs=()=>[...new Set(Object.values(S.items).flatMap(v=>v.songs||[]))].sort();
const ngOf=(c,it)=>cstate(c).ng[it.id]||'';
function setNg(c,it,kind){const ng={...cstate(c).ng};if(kind&&ng[it.id]!==kind)ng[it.id]=kind;else delete ng[it.id];setC(c,{ng})}
const charaTagOf=c=>st(c.key).chara||'';
function applyCharaFix(){COORDS.forEach(c=>{if(c.chara0===undefined)c.chara0=c.chara||'';const t=charaTagOf(c);c.chara=t||c.chara0})}
const myCh=c=>cstate(c).ch;
const isCh=c=>c.chance||myCh(c);
const canCh=c=>c.series==='ひみつのアイプリ'||c.series==='おねがいアイプリ';
const PM_RARE=['R','SR','HR','UR','PMR','OPR','OPQR'];
function rareLabel(c){const r=String(c.rare||'').replace(/Ｒ/g,'R').trim();if(!r)return '';
  if(/ミラクル/.test(r))return 'ミラクル';const n=(r.match(/★/g)||[]).length;if(n)return '★'+n;const m=r.match(/^[★☆]?(\d)$/);return m?'★'+m[1]:r}
function rareRank(c){const l=rareLabel(c);if(!l)return 0;if(l==='ミラクル')return 9;if(l[0]==='★')return +l.slice(1);const i=PM_RARE.indexOf(l);return i<0?1:i+1}
const RARE_ORDER=['★1','★2','★3','★4','ミラクル',...PM_RARE];
const MANUAL=`<div class="manual">
<p class="lead">アイプリのQRとカードを、まとめて見られるアプリです。知りたいところをおしてね。</p>
<details open><summary>コーデをさがす</summary><div class="body"><ol>
<li>下の「図鑑」で、上の「すべて・ひみつ・おねがい・プリマジ・バース」をえらびます。</li>
<li>「だん：ぜんぶ ▼」をおすと、だんを一覧でえらべます。</li>
<li>虫めがねの欄に、コーデ名の一部・キャラ・色・タグを入れると探せます。お気に入り・マイキャラにも、それぞれ虫めがねがあります。フレンドカードは「しぼる」の「フレンドカードだけ」で出ます。</li>
<li>「しぼる」でもってる・キャラ・属性などを組み合わせ、「ならべかえ」で順番をかえられます。</li>
<li>一覧を<b>左右にスワイプ</b>すると、となりのだん・シリーズへ進みます。</li>
<li>右上の ⚙️ で、よこにならべる数（3・4・5）をえらべます。カードの名前は、お気に入り・図鑑・Web のそれぞれで 表示・非表示をえらべます。</li>
</ol></div></details>
<details><summary>QRを読ませる</summary><div class="body"><ol>
<li>コーデをおすと、そのコーデのQRがならびます。QRをおすと大きくなり、左右にスワイプでとなりのQRへ。</li>
<li><b>黄色のわく</b>はフレンドカード（カードのうらのハートのQRなど）、虹色のわくはパーツ（アウター・トップスなど）のQRです。</li>
<li>おねがいアイプリのカードは、下に<b>カードのうら</b>が出ます。うらの写真やスクショを読ませると、QRのところが本物になります。</li>
</ol></div></details>
<details><summary>QRの種類と使えるところ</summary><div class="body"><ul>
<li><b>Webフレンドコード</b><span class="use both">アイプリ・バース どっちでも使える</span><br>マイキャラをよびだせます。下の「Web」で カードをおすと、QRが大きく出ます。</li>
<li><b>フレンドカード</b><span class="use verse">バースだけで使える</span><br>カードのうらのハートのQRなど。カードのキャラをバースでよびだせます。チャンスのカードなら、チャンスコードにも使えます。</li>
<li><b>コーデのQR（アクセ・トップスなど）</b><span class="use verse">バースだけで使える</span><br>バースできがえるときに使います。</li>
<li><b>セーブカード</b><span class="use game">ゲーム機でログイン</span><br>マイキャラでゲームをあそぶときに、アイプリのゲーム機に読ませます。</li>
</ul></div></details>
<details><summary>Web（マイキャラ）・コーデ</summary><div class="body"><ol>
<li>下の「Web」で、キャラの名前と、<b>セーブカード</b>・<b>Webフレンドコード</b>のスクショを入れます。どちらか1つだけでもOKです。</li>
<li>Webフレンドコードのカードの絵から、まるいアイコンを自動でつくります。好きな写真にもできます。</li>
<li>セーブカードのQRは、右上の「セーブ」で大きく出ます。2つ以上あるときは、えらんだ1つだけが出ます。</li>
<li>上の「マイキャラ・おねがい・ひみつ」と、その下のキャラの名前で しぼれます。名前をもう一度おすと、ぜんぶにもどります。</li>
<li>マイコーデ（じぶんで組み合わせたコーデ）は、下の「コーデ」にあります。右下の＋の「コーデを作る」「画像から追加」で入れます。</li>
<li>マイコーデをおすと、QRが1つずつ大きく出ます。「つぎへ」か 左右のスワイプで、つぎのパーツに進みます。</li>
<li>コーデ名がちがうカードも、カードを開いて下の「関連カードを追加」で つなげます。つないだカードは、どちらを開いても出ます。もう一度おして えらびを外すと、つながりも外れます。</li>
</ol><div class="note">セーブカードはログインに使う大事なコードです。じぶんのGoogleドライブの中にだけ保存され、スクショそのものは保存しません。</div></div></details>
<details><summary>もってるカードを記録する</summary><div class="body"><ol>
<li>カードを開いて「もってる／もってない」をおします。おねがいアイプリは、パラレル・シークレットまでぜんぶ記録できます。</li>
<li>まとめて入れるときは、上の「もってる」をおして、カードをタップします。だんの見出しの「ぜんぶもってる」でも入れられます。</li>
<li>「えらぶ」で、えらんだものをまとめて、お気に入り・もってるにできます。</li>
<li>だんがそろうと「コンプリート！」のお祝いが出ます。</li>
</ol></div></details>
<details><summary>見つけたQR・カードをついかする</summary><div class="body"><ol>
<li>右下の「＋」か、コーデの画面の「QR追加」をおします。</li>
<li>画像をえらぶと、QRを全部読みとり、画像のどこにあったかを赤いわくで出します。</li>
<li>それぞれのQRが「アクセ」「トップス」「フレンドカード」などのどれかをえらんで保存します。</li>
<li>公式の一覧にないカードは「入れる場所」で「ミラクル・イベント」「グミ」「プロモ・限定」などをえらびます。</li>
<li>図鑑の「ついか」で、じぶんで入れたカード（新規）と、QR・画像・名前を足した公式カード（編集した公式）を見られます。公式カードは、コーデの画面の「変更をリセット」で もとにもどせます。</li>
</ol></div></details>
<details><summary>お気に入り・チャンス・タグ</summary><div class="body"><ul>
<li>ハートでお気に入りに入ります。下の「お気に入り」で見られます。</li>
<li>チャンスのカードには黄色の「チャンス」がつきます。自分でつけることもできます。図鑑の検索の右の ★ をおすと、チャンスのカードだけになります（もう一度おすと もどる）。</li>
<li>自分で入れたQRや絵は、タップして「ごみ箱へ」で消せます。図鑑の「ついか」→ ごみ箱 から もどせます。</li>
<li>「タグ」をつけると、しぼりこみで使えます。</li>
</ul></div></details>
<details><summary>開くのがおそいとき</summary><div class="body"><ul>
<li>LINE などの中ではなく、<b>Safari で開いて</b>「ホーム画面に追加」しておくと、次からすぐ開けます。</li>
</ul></div></details>
<details><summary>データはどこに残るの？</summary><div class="body"><ul>
<li>追加したQR・もってる・お気に入り・タグは、ぜんぶGoogleドライブに保存されます。スマホを変えても消えません。</li>
</ul><p class="note">画面がおかしいときは、いったんページを閉じて開きなおしてください。</p></div></details>
</div>`;
const SORTS=[['','いつもの順'],['id','カード番号 小さい順'],['id-d','カード番号 大きい順'],['rare-d','レア 高い順'],['rare','レア 低い順'],['notown','もってないが先'],['own-d','もってるが先']];
const numKey=c=>c.key.indexOf(':')<0?c.key:'~'+c.key;
function sortList(l){const k=U.sort;if(!k)return l;
  const gi={};l.forEach(c=>{if(!(c.group in gi))gi[c.group]=Object.keys(gi).length});
  const own=c=>c.ownIds.length?(owned(c)?1:0):-1;
  const cmp={id:(a,b)=>numKey(a).localeCompare(numKey(b),'ja',{numeric:true}),'id-d':(a,b)=>numKey(b).localeCompare(numKey(a),'ja',{numeric:true}),
    'rare-d':(a,b)=>rareRank(b)-rareRank(a),rare:(a,b)=>(rareRank(a)||99)-(rareRank(b)||99),'own-d':(a,b)=>own(b)-own(a),own:(a,b)=>own(a)-own(b),notown:(a,b)=>(own(a)<0?2:own(a))-(own(b)<0?2:own(b))}[k]||(()=>0);
  const idx=new Map(l.map((c,i)=>[c,i]));
  return l.slice().sort((a,b)=>(gi[a.group]-gi[b.group])||cmp(a,b)||idx.get(a)-idx.get(b));
}
const allTags=()=>{const t={};Object.values(S.items).forEach(v=>(v.tags||[]).forEach(x=>t[x]=(t[x]||0)+1));return Object.keys(t).sort((a,b)=>t[b]-t[a])};

function hay(c){const s=cstate(c);return [nameOf(c),c.name,c.chara,c.group,c.series,c.key,c.brand,c.attr,c.colors,c.tastes,c.note,isCh(c)?'チャンス':'',rareLabel(c),S.memos[c.key]||'',
  ...qrs(c).flatMap(x=>[x.name,x.no,x.part,x.color,x.taste]),...s.tags,...s.songs,s.ev].join(' ')}
function poolOf(ser){if(ser==='ついか')return minePool();return ser==='すべて'?COORDS.filter(c=>c.series!=='マイキャラ'):COORDS.filter(c=>c.series===ser)}
function filtered(){
  const f=U.f,q=U.q.trim(),searching=!!(q||nFilters());
  let l=poolOf(U.ser);if(!searching&&U.grp!=='__all'&&U.ser!=='ついか')l=l.filter(c=>c.group===U.grp);
  if(U.ser==='ついか'&&U.mineKind)l=l.filter(c=>U.mineKind==='new'?isNewCard(c):!isNewCard(c));
  return l.filter(c=>{const s=cstate(c);
    if(f.chara.length&&!f.chara.includes(charaKey(c.chara)))return false;
    if(f.attr.length&&!f.attr.includes(c.attr))return false;
    if(f.chance&&!isCh(c))return false;
    if(f.fc&&!isFriendCard(c))return false;   // 20a フレンドカードだけ（前の下のメニュー「フレンドカード」）
    if(f.rare.length&&!f.rare.includes(rareLabel(c)))return false;
    if(f.qr==='has'&&!qrCount(c))return false;if(f.qr==='no'&&qrCount(c))return false;
    if(f.own==='own'&&!owned(c))return false;if(f.own==='not'&&(owned(c)||!c.ownIds.length))return false;
    if(f.tag.length&&!f.tag.every(t=>s.tags.includes(t)||t.startsWith('イベント:')&&evOf(c)===t.slice(5)||t.startsWith('曲:')&&s.songs.includes(t.slice(2))))return false;
    if(q&&!q.split(/\s+/).every(w=>hay(c).includes(w)))return false;
    return true});
}
const filteredSorted=()=>sortList(filtered());
const qWords=q=>String(q||'').trim().split(/\s+/).filter(Boolean);
const qHit=(c,q)=>{const w=qWords(q);if(!w.length)return true;const h=hay(c);return w.every(x=>h.includes(x))};
const noHit='<div class="empty"><b>見つかりませんでした</b>ことばを短くしてみてください。</div>';
// しぼりこみを ぜんぶ外す（図鑑の U.f・しぼるシートの f）
const clearF=f=>Object.assign(f,{chara:[],attr:[],tag:[],rare:[],chance:false,qr:'',own:'',fc:false});
const nFilters=()=>U.f.chara.length+U.f.attr.length+U.f.tag.length+U.f.rare.length+(U.f.chance?1:0)+(U.f.qr?1:0)+(U.f.own?1:0)+(U.f.fc?1:0);
let shown=[],cur=-1;
function badges(c,list){const b=[];if(isCh(c))b.push('<span class="bd ch">チャンス</span>');if(c.attr&&!list)b.push(`<span class="bd">${esc(c.attr)}</span>`);return b.length?`<span class="badges">${b.join('')}</span>`:''}
