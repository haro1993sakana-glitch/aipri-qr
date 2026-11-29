/**
 * アイプリQR（Google版）
 * - QR・絵のデータ：ドライブの「アプリ用データ（さわらないでね）」「アプリ用データ（準備中・さわらないでね）」フォルダの JSON
 * - 記録：スプレッドシート「アイプリQR 記録」
 *     コレクション … なまえ・タグ・お気に入り・よんだ
 *     リスト       … じぶんで作ったリスト
 *     カード       … 公式サイトのカード一覧と、もってる枚数・メモ
 *     取りこみ元   … カード一覧を取りこむ公式ページ（新しい弾が出たら1行足す）
 *     ついかしたQR … 真衣ちゃんが追加したQR（写真は「ついかしたQRの写真」フォルダ）
 *
 * はじめに：エディタで setup を1回実行 → importCards を1回実行 → デプロイを「新しいバージョン」で更新
 */
const ROOT_FOLDER_ID = '1eA_ys9L52zyCLuCC5q8E8db_IWfsxypJ';           // 98_アイプリ
const DATA_FOLDER_IDS = ['1x2k-GA4x4PgLNCMZw1hu6sgKEQiyeSi1',          // アプリ用データ
                         '1BOWK4ZftJ7n5MfFiyOYcyrTMcIhVNRqe'];         // アプリ用データ（準備中）
const SHEET_ID = '16shEAcNXC-mFlocAK7tND0_JNChVoMdgnhXY7-3h0As';      // アイプリQR 記録

const ITEM_SHEET = 'コレクション';
const LIST_SHEET = 'リスト';
const CARD_SHEET = 'カード';
const SRC_SHEET = '取りこみ元';
const ADD_SHEET = 'ついかしたQR';
const PHOTO_FOLDER = 'ついかしたQRの写真';
const BACKUP_FOLDER = 'バックアップ';

const ITEM_HEAD = ['ID', '場所', 'もとの名前', 'なまえ（書きかえOK）', 'タグ（、で区切る）', 'お気に入り', 'よんだ'];
const LIST_HEAD = ['ID', 'リスト名', '中身（IDを、で区切る）', '作った日'];
const CARD_HEAD = ['ID', 'シリーズ', 'だん', 'レア', 'キャラ', 'カード名', '画像URL', '並び', 'まい数', 'メモ'];
const SRC_HEAD = ['シリーズ', 'だん', 'URL', '使う'];
const ADD_HEAD = ['ID', 'シリーズ', 'なまえ', 'コーデ', 'パーツ', 'キャラ', 'つなげた先のID', 'QRの中身（さわらないでね）', '写真', '追加した日', 'カードの絵（さわらないでね）', 'グループ', 'チャンス'];
const C = { id: 0, series: 1, group: 2, rare: 3, chara: 4, name: 5, img: 6, ord: 7, count: 8, memo: 9 };

const DEFAULT_SOURCES = [
  ['おねがいアイプリ', '1だん', 'https://aipri.jp/card/oa1.html'],
  ['おねがいアイプリ', '2だん', 'https://aipri.jp/card/oa2.html'],
  ['おねがいアイプリ', '3だん', 'https://aipri.jp/card/oa3.html'],
  ['おねがいアイプリ', '4だん', 'https://aipri.jp/card/oa4.html'],
  ['おねがいアイプリ', 'グミ', 'https://aipri.jp/card/gumi.html'],
  ['おねがいアイプリ', 'カードパック', 'https://aipri.jp/card/spcardpack.html'],
  ['おねがいアイプリ', 'スペシャル', 'https://aipri.jp/card/special.html'],
  ['おねがいアイプリ', 'ミルフィー', 'https://aipri.jp/card/millefeui.html'],
  ['ひみつのアイプリ', '1だん', 'https://aipri.jp/himitsu/card/1.html'],
  ['ひみつのアイプリ', '2だん', 'https://aipri.jp/himitsu/card/2.html'],
  ['ひみつのアイプリ', '3だん', 'https://aipri.jp/himitsu/card/3.html'],
  ['ひみつのアイプリ', '4だん', 'https://aipri.jp/himitsu/card/4.html'],
  ['ひみつのアイプリ', '5だん', 'https://aipri.jp/himitsu/card/5.html'],
  ['ひみつのアイプリ', '6だん', 'https://aipri.jp/himitsu/card/6.html'],
  ['ひみつのアイプリ', 'リング1だん', 'https://aipri.jp/himitsu/card/ring1.html'],
  ['ひみつのアイプリ', 'リング2だん', 'https://aipri.jp/himitsu/card/ring2.html'],
  ['ひみつのアイプリ', 'リング3だん', 'https://aipri.jp/himitsu/card/ring3.html'],
  ['ひみつのアイプリ', 'リング4だん', 'https://aipri.jp/himitsu/card/ring4.html'],
  ['ひみつのアイプリ', 'リング5だん', 'https://aipri.jp/himitsu/card/ring5.html'],
  ['ひみつのアイプリ', 'リング6だん', 'https://aipri.jp/himitsu/card/ring6.html'],
  ['ひみつのアイプリ', 'グミ', 'https://aipri.jp/himitsu/card/gumi.html'],
  ['ひみつのアイプリ', 'メモリアルパック', 'https://aipri.jp/himitsu/card/memorial.html'],
  ['ひみつのアイプリ', 'スペシャル', 'https://aipri.jp/himitsu/card/special.html'],
  ['ひみつのアイプリ', 'ミルフィー', 'https://aipri.jp/himitsu/card/millefeui.html']
];

function doGet() {
  return HtmlService.createHtmlOutputFromFile('index')
    .setTitle('アイプリQR')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, viewport-fit=cover')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

/* ---------- アプリ（GitHub Pages）からのよびだし口 ---------- */
// 合言葉を知っているアプリだけが、下の関数をよべる
const API_FNS = {
  getManifest: () => getManifest(), getManifest2: () => getManifest2(), getPart: id => getPart(id), buildCore: () => buildCore(),
  getState: () => getState(), getCards: () => getCards(), saveItem: (id, st) => saveItem(id, st), saveList: (id, b) => saveList(id, b),
  saveCounts: m => saveCounts(m), saveMemo: (id, m, info) => saveMemo(id, m, info), addQr: o => addQr(o), deleteQr: id => deleteQr(id),
  importLooks: () => importLooks(), autoUpdate: () => autoUpdate(), ocrImages: l => ocrImages(l)
};
function apiKey_() { return PropertiesService.getScriptProperties().getProperty('API_KEY') || ''; }
function doPost(e) {
  let out;
  try {
    const req = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    const key = apiKey_();
    if (!key || req.key !== key) throw new Error('合言葉がちがいます');
    const fn = API_FNS[req.fn];
    if (!fn) throw new Error('その機能はありません: ' + req.fn);
    out = { ok: true, r: fn.apply(null, req.args || []) };
  } catch (err) {
    out = { ok: false, e: String((err && err.message) || err) };
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}
/** はじめに1回だけ実行：アプリ用の合言葉を作ってログに出す（もう一度実行すると、同じ合言葉をもう一度出す） */
function setupApi() {
  const p = PropertiesService.getScriptProperties();
  let key = p.getProperty('API_KEY');
  if (!key) {
    key = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '').slice(0, 8);
    p.setProperty('API_KEY', key);
  }
  Logger.log('合言葉：' + key);
  return key;
}
/** 合言葉を作りなおす（リンクがもれたかも、というとき。古いリンクは使えなくなる） */
function resetApiKey() {
  PropertiesService.getScriptProperties().deleteProperty('API_KEY');
  return setupApi();
}

/* ---------- data files ---------- */
function getManifest() {
  const out = [];
  DATA_FOLDER_IDS.forEach(fid => {
    let it;
    try { it = DriveApp.getFolderById(fid).getFiles(); } catch (e) { return; }
    while (it.hasNext()) {
      const f = it.next();
      const name = f.getName();
      if (!/\.json$/.test(name)) continue;
      out.push({ id: f.getId(), name: name, v: f.getLastUpdated().getTime() });
    }
  });
  out.sort((a, b) => a.name < b.name ? -1 : 1);
  return out;
}
// フォルダを毎回しらべると遅いので、読めるファイルの一覧を10分だけ覚えておく
function allowedIds_() {
  const cache = CacheService.getScriptCache();
  const hit = cache.get('manifestIds');
  if (hit) return hit.split(',');
  const ids = getManifest().map(f => f.id);
  try { cache.put('manifestIds', ids.join(','), 600); } catch (e) {}
  return ids;
}
function getPart(id) {
  // データ用フォルダの中のファイルだけ読めるようにする
  let ok = allowedIds_().indexOf(id) >= 0;
  if (!ok) { CacheService.getScriptCache().remove('manifestIds'); ok = allowedIds_().indexOf(id) >= 0; }
  if (!ok) throw new Error('このファイルは読めません');
  try {
    return DriveApp.getFileById(id).getBlob().getDataAsString('UTF-8');
  } catch (e) {
    const res = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + id + '?alt=media', {
      headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() },
      muteHttpExceptions: true
    });
    if (res.getResponseCode() !== 200) throw new Error('データを読めませんでした（' + res.getResponseCode() + '）: ' + res.getContentText().slice(0, 200));
    return res.getContentText('UTF-8');
  }
}

/* ---------- かるいデータ（絵をぬいたもの）：はじめの読みこみを速くする ---------- */
const CORE_SRC = ['aipri', 'primagi', 'verse'];
const srcOf_ = name => { const m = String(name).match(/^(aipri|primagi|verse)_/); return m ? m[1] : ''; };
function coreSig_(man) {
  const s = man.filter(f => srcOf_(f.name)).map(f => f.id + ':' + f.v).join('|');
  return Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, s).map(b => ((b + 256) % 256).toString(16).padStart(2, '0')).join('').slice(0, 12);
}
/** ファイル一覧と、いまのデータに合う「かるいデータ」の目じるし */
function getManifest2() {
  const files = getManifest();
  const sig = coreSig_(files);
  try { CacheService.getScriptCache().put('manifestIds', files.map(f => f.id).join(','), 600); } catch (e) {}
  return { files: files, sig: sig };
}
/** QR・絵のデータから絵（t）をぬいた「core_〇〇.json」を作る（データが変わったときだけ） */
function buildCore() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return { busy: true };
  try {
    const man = getManifest();
    const sig = coreSig_(man);
    const want = CORE_SRC.map(s => 'core_' + sig + '_' + s + '.json');
    if (want.every(n => man.some(f => f.name === n))) return { sig: sig, built: false };
    const folder = DriveApp.getFolderById(DATA_FOLDER_IDS[DATA_FOLDER_IDS.length - 1]);
    CORE_SRC.forEach((src, k) => {
      const out = [];
      man.filter(f => srcOf_(f.name) === src).forEach(f => {
        const d = JSON.parse(DriveApp.getFileById(f.id).getBlob().getDataAsString('UTF-8'));
        d.forEach(it => {
          const o = {};
          Object.keys(it).forEach(key => { if (key !== 't') o[key] = it[key]; });
          if (it.t) o.ht = f.name;
          out.push(o);
        });
      });
      folder.createFile(want[k], JSON.stringify(out), 'application/json');
    });
    // 古い core はゴミ箱へ
    man.filter(f => /^core_/.test(f.name) && want.indexOf(f.name) < 0).forEach(f => { try { DriveApp.getFileById(f.id).setTrashed(true); } catch (e) {} });
    CacheService.getScriptCache().remove('manifestIds');
    return { sig: sig, built: true };
  } finally { lock.releaseLock(); }
}

/* ---------- 文字の読みとり（QRの横の「アクセ」「トップス」やコーデ名） ---------- */
/** 画像（JPEG の base64）をいくつか受けとり、それぞれに書いてある文字を返す。Googleドライブの文字認識を使う */
function ocrImages(list) {
  list = (list || []).slice(0, 13);
  if (!list.length) return [];
  const token = ScriptApp.getOAuthToken();
  const parent = DATA_FOLDER_IDS[DATA_FOLDER_IDS.length - 1];
  const stamp = new Date().getTime();
  const reqs = list.map((b64, i) => {
    const boundary = 'aipriocr' + stamp + i;
    const meta = JSON.stringify({ name: 'ocr_tmp_' + stamp + '_' + i, mimeType: 'application/vnd.google-apps.document', parents: [parent] });
    const head = Utilities.newBlob('--' + boundary + '\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n' + meta + '\r\n--' + boundary + '\r\nContent-Type: image/jpeg\r\n\r\n').getBytes();
    const tail = Utilities.newBlob('\r\n--' + boundary + '--').getBytes();
    const body = head.concat(Utilities.base64Decode(String(b64).replace(/^data:[^,]+,/, ''))).concat(tail);
    return {
      url: 'https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&ocrLanguage=ja&fields=id',
      method: 'post', contentType: 'multipart/related; boundary=' + boundary, payload: body,
      headers: { Authorization: 'Bearer ' + token }, muteHttpExceptions: true
    };
  });
  const ids = UrlFetchApp.fetchAll(reqs).map(r => { try { return r.getResponseCode() === 200 ? JSON.parse(r.getContentText()).id : ''; } catch (e) { return ''; } });
  const ok = ids.filter(Boolean);
  const texts = {};
  if (ok.length) {
    UrlFetchApp.fetchAll(ok.map(id => ({
      url: 'https://www.googleapis.com/drive/v3/files/' + id + '/export?mimeType=text/plain',
      headers: { Authorization: 'Bearer ' + token }, muteHttpExceptions: true
    }))).forEach((r, i) => { texts[ok[i]] = r.getResponseCode() === 200 ? r.getContentText('UTF-8') : ''; });
    UrlFetchApp.fetchAll(ok.map(id => ({
      url: 'https://www.googleapis.com/drive/v3/files/' + id, method: 'delete',
      headers: { Authorization: 'Bearer ' + token }, muteHttpExceptions: true
    })));
  }
  return ids.map(id => id ? String(texts[id] || '').replace(/^﻿/, '').replace(/^_+\s*/, '').trim() : '');
}

/* ---------- sheet helpers ---------- */
function ss_() { return SpreadsheetApp.openById(SHEET_ID); }
function sheet_(name, head) {
  const ss = ss_();
  let sh = ss.getSheetByName(name);
  if (!sh) sh = ss.insertSheet(name);
  if (sh.getLastRow() === 0) {
    sh.appendRow(head);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, head.length).setFontWeight('bold').setBackground('#F3ECF8');
  }
  return sh;
}
function subFolder_(name) {
  const root = DriveApp.getFolderById(ROOT_FOLDER_ID);
  const it = root.getFoldersByName(name);
  return it.hasNext() ? it.next() : root.createFolder(name);
}
const splitTags_ = s => String(s || '').split(/[、,，]/).map(t => t.trim()).filter(Boolean);
const truthy_ = v => v === true || v === 'TRUE' || v === 1 || v === '1' || v === '○';
/** 「ついかしたQR」シートに、あとから増えた列の見出しを足す */
function addSheet_() {
  const sh = sheet_(ADD_SHEET, ADD_HEAD);
  if (sh.getLastColumn() < ADD_HEAD.length) {
    sh.getRange(1, 1, 1, ADD_HEAD.length).setValues([ADD_HEAD]).setFontWeight('bold').setBackground('#F3ECF8');
  }
  return sh;
}
function findRow_(sh, id) {
  if (sh.getLastRow() < 2) return 0;
  const hit = sh.getRange(2, 1, sh.getLastRow() - 1, 1).createTextFinder(String(id)).matchEntireCell(true).findNext();
  return hit ? hit.getRow() : 0;
}

/** 最初に1回だけエディタで実行：シート・フォルダ・週1回のバックアップを用意します（何度実行しても大丈夫） */
function setup() {
  sheet_(ITEM_SHEET, ITEM_HEAD);
  sheet_(LIST_SHEET, LIST_HEAD);
  sheet_(CARD_SHEET, CARD_HEAD);
  addSheet_();
  const src = sheet_(SRC_SHEET, SRC_HEAD);
  if (src.getLastRow() < 2) {
    src.getRange(2, 1, DEFAULT_SOURCES.length, 4).setValues(DEFAULT_SOURCES.map(r => r.concat([true])));
    src.getRange(2, 4, DEFAULT_SOURCES.length, 1).insertCheckboxes();
    src.setColumnWidth(3, 340);
  }
  subFolder_(PHOTO_FOLDER);
  subFolder_(BACKUP_FOLDER);
  installBackup();
  const def = ss_().getSheetByName('シート1') || ss_().getSheetByName('Sheet1');
  if (def && ss_().getSheets().length > 1 && def.getLastRow() === 0) ss_().deleteSheet(def);
  Logger.log('準備できました');
  return true;
}

/* ---------- backup ---------- */
/** 週1回、記録のスプレッドシートをまるごとコピーして「バックアップ」フォルダに残します（新しい8こまで） */
function backup() {
  const folder = subFolder_(BACKUP_FOLDER);
  const stamp = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd');
  DriveApp.getFileById(SHEET_ID).makeCopy('アイプリQR 記録（バックアップ ' + stamp + '）', folder);
  const files = [];
  const it = folder.getFiles();
  while (it.hasNext()) files.push(it.next());
  files.sort((a, b) => b.getDateCreated() - a.getDateCreated());
  files.slice(8).forEach(f => f.setTrashed(true));
}
function installBackup() {
  const has = ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'backup');
  if (!has) ScriptApp.newTrigger('backup').timeBased().everyWeeks(1).onWeekDay(ScriptApp.WeekDay.SUNDAY).atHour(4).create();
}

/* ---------- 公式カードリストの取りこみ ---------- */
function abs_(base, u) {
  if (/^https?:\/\//.test(u)) return u;
  if (u.indexOf('//') === 0) return 'https:' + u;
  const m = base.match(/^(https?:\/\/[^/]+)(\/.*\/)?/);
  if (u.charAt(0) === '/') return m[1] + u;
  const parts = [];
  ((m[2] || '/') + u).split('/').forEach(s => { if (s === '..') parts.pop(); else if (s !== '.') parts.push(s); });
  return m[1] + parts.join('/');
}
function unesc_(s) {
  return String(s || '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'")
    .replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/<[^>]*>[\s\S]*$/, '').trim();
}
function attr_(tag, name) {
  const m = tag.match(new RegExp('\\s' + name + '\\s*=\\s*("([^"]*)"|\'([^\']*)\')', 'i'));
  return m ? (m[2] != null ? m[2] : m[3]) : '';
}
/** 1ページ分のHTMLからカードを取り出す（見出しの☆と、カードのリンクの data-… を順番に読む） */
function parseCards_(html, url) {
  const out = [];
  const re = /<h2\b[\s\S]*?<\/h2>|<a\b(?:[^>"']|"[^"]*"|'[^']*')*>/gi;
  let m, rare = '';
  while ((m = re.exec(html))) {
    const t = m[0];
    if (/^<h2/i.test(t)) {
      const alt = (t.match(/alt\s*=\s*"([^"]*)"/i) || [])[1] || '';
      rare = alt.replace(/☆/g, '★');
      continue;
    }
    const img = attr_(t, 'data-img1');
    if (!img) continue;
    const cm = img.match(/([A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)_O\.(?:webp|png|jpe?g)/i);
    if (!cm) continue;
    out.push({ no: cm[1].toUpperCase(), rare: rare, chara: unesc_(attr_(t, 'data-term')), name: unesc_(attr_(t, 'data-name')), img: abs_(url, img) });
  }
  return out;
}
// 公式サイトの「着画」（キャラがコーデを着た絵）の場所
const LOOK_VERSE_PAGES = ['1', '2', '3', '4', '5', '6', 'ring1', 'ring2', 'ring3', 'ring4', 'ring5', 'ring6', 'oa1', 'oa2', 'oa3', 'oa4', 'oa5', 'oa6', 'oa7', 'oa8'];
const LOOK_PM_PAGES = ['P01', 'P02', 'P03', 'P04', 'P05', 'P06', '2P01', '2P03', '2P05', '2P07', '3P01', '3P02'];
const LOOK_FILE = 'meta_look.json';
/** 属性のあいだに空白がないタグにも対応した attr_ */
function lattr_(tag, name) {
  const m = tag.match(new RegExp('(?:\\s|["\'])' + name + '\\s*=\\s*("([^"]*)"|\'([^\']*)\')', 'i'));
  return m ? (m[2] != null ? m[2] : m[3]) : '';
}
/** 公式サイトから着画を取りこみます（アプリが初めて開いたときに自動で動きます。新しい弾が出たらエディタで実行してもOK） */
function importLooks() {
  const lock = LockService.getScriptLock(); lock.waitLock(30000);
  try {
    const vReq = LOOK_VERSE_PAGES.map(p => ({ url: 'https://aipri.jp/verse/item/' + p + '.html', muteHttpExceptions: true, followRedirects: true }));
    const pReq = LOOK_PM_PAGES.map(p => ({ url: 'https://www.takaratomy-arts.co.jp/specials/primagi/item/' + p + '/', muteHttpExceptions: true, followRedirects: true }));
    const jReq = { url: 'https://www.takaratomy-arts.co.jp/specials/primagi/assets/data/item.json', muteHttpExceptions: true, followRedirects: true };
    const res = UrlFetchApp.fetchAll(vReq.concat(pReq, [jReq]));
    const v = [], p = [], seen = {};
    LOOK_VERSE_PAGES.forEach((pg, i) => {
      const r = res[i];
      if (r.getResponseCode() !== 200) return;
      const html = r.getContentText('UTF-8');
      const re = /<a\b(?:[^>"']|"[^"]*"|'[^']*')*>/gi;
      let m;
      while ((m = re.exec(html))) {
        const t = m[0];
        if (lattr_(t, 'data-modal') !== 'item') continue;
        const img = lattr_(t, 'data-img');
        if (!img) continue;
        const url = abs_(vReq[i].url, img);
        const ids = [], terms = [];
        for (let k = 1; k < 10; k++) {
          const id = lattr_(t, 'data-id' + k);
          if (!id) break;
          ids.push(String(id).trim()); terms.push(unesc_(lattr_(t, 'data-term' + k)));
        }
        const name = unesc_(lattr_(t, 'data-name').replace(/&lt;br\s*\/?&gt;|<br\s*\/?>/gi, '')).trim();
        if (seen[url + name]) continue;
        seen[url + name] = true;
        v.push({ n: name, i: url, ids: ids, t: terms, s: pg });
      }
    });
    LOOK_PM_PAGES.forEach((pg, j) => {
      const r = res[LOOK_VERSE_PAGES.length + j];
      if (r.getResponseCode() !== 200) return;
      const html = r.getContentText('UTF-8');
      const re = /<img[^>]+src="([^"]*img_codination_\d+_thumb\.[a-z]+)[^"]*"[\s\S]*?class="coordinations_name">([\s\S]*?)<\/h4>/gi;
      let m;
      while ((m = re.exec(html))) {
        const url = abs_(pReq[j].url, m[1].replace('_thumb.', '_main.'));
        const name = unesc_(m[2]).replace(/<[^>]*>/g, '').trim();
        if (!name || seen[url]) continue;
        seen[url] = true;
        p.push({ n: name, i: url, s: pg });
      }
    });
    // プリマジ：公式のアイテム一覧（カード番号 → どのコーデか）で、パーツをコーデにまとめる
    const pc = [];
    try {
      const jr = res[res.length - 1];
      if (jr.getResponseCode() === 200) {
        const by = {};
        JSON.parse(jr.getContentText('UTF-8')).forEach(it => {
          const ch = it.chapter || it.chapterName, d = it.directoryNumber, sid = String(it.sealId || '').trim();
          if (!ch || d == null || !sid) return;
          const k = ch + '|' + d;
          if (!by[k]) {
            by[k] = { n: String(it.coordinationName || '').trim(), c: ch, d: d, ids: [],
              i: it.hasMainImage === false ? '' : 'https://www.takaratomy-arts.co.jp/specials/primagi/assets/images/item/' + ch + '/img_codination_' + d + '_main.jpg' };
            pc.push(by[k]);
          }
          by[k].ids.push(sid);
        });
      }
    } catch (e) {}
    if (!v.length && !p.length) throw new Error('着画を読みこめませんでした');
    const folder = DriveApp.getFolderById(DATA_FOLDER_IDS[DATA_FOLDER_IDS.length - 1]);
    const old = folder.getFilesByName(LOOK_FILE);
    while (old.hasNext()) old.next().setTrashed(true);
    folder.createFile(LOOK_FILE, JSON.stringify({ v: v, p: p, pc: pc, ver: 2, at: new Date().getTime() }), MimeType.PLAIN_TEXT);
    return { verse: v.length, primagi: p.length, primagiCoords: pc.length };
  } finally { lock.releaseLock(); }
}
/** 公式サイトから全カードを取りこみます（まい数・メモは消えません）。新しい弾が出たら「取りこみ元」に1行足してから実行 */
function importCards() {
  const lock = LockService.getScriptLock(); lock.waitLock(30000);
  try {
    const sh = sheet_(CARD_SHEET, CARD_HEAD);
    const src = sheet_(SRC_SHEET, SRC_HEAD);
    if (src.getLastRow() < 2) { setup(); }
    const sources = src.getRange(2, 1, src.getLastRow() - 1, 4).getValues()
      .filter(r => r[2] && r[3] !== false && r[3] !== 'FALSE');
    const reqs = sources.map(r => ({ url: String(r[2]).trim(), muteHttpExceptions: true, followRedirects: true }));
    const res = UrlFetchApp.fetchAll(reqs);

    const n = sh.getLastRow() - 1;
    const old = n > 0 ? sh.getRange(2, 1, n, CARD_HEAD.length).getValues() : [];
    const byId = {};
    old.forEach(r => { if (r[C.id]) byId[r[C.id]] = r; });

    const rows = [], seen = {}, report = [], failed = {};
    let ord = 0;
    sources.forEach((s, si) => {
      const r = res[si];
      if (r.getResponseCode() !== 200) { failed[s[0] + '|' + s[1]] = true; report.push(s[0] + ' ' + s[1] + '：よめませんでした（' + r.getResponseCode() + '）'); return; }
      const cards = parseCards_(r.getContentText('UTF-8'), reqs[si].url);
      report.push(s[0] + ' ' + s[1] + '：' + cards.length + 'まい');
      cards.forEach(c => {
        let id = c.no;
        if (seen[id]) id = c.no + '@' + s[1];
        if (seen[id]) return;
        seen[id] = true;
        const prev = byId[id];
        rows.push([id, s[0], s[1], c.rare, c.chara, c.name, c.img, ++ord,
          prev ? (Number(prev[C.count]) || 0) : 0, prev ? prev[C.memo] : '']);
      });
    });
    // 公式の一覧にないカード（プリマジなど）も、記録があれば残す
    // 読めなかったページのカードは、前のまま残す（一時的なエラーでカードが消えないように）
    old.forEach(r => { if (r[C.id] && !seen[r[C.id]] && (failed[r[C.series] + '|' + r[C.group]] || (Number(r[C.count]) || 0) > 0 || r[C.memo])) { seen[r[C.id]] = true; r[C.ord] = ++ord; rows.push(r); } });

    if (n > 0) sh.getRange(2, 1, n, CARD_HEAD.length).clearContent();
    if (rows.length) sh.getRange(2, 1, rows.length, CARD_HEAD.length).setValues(rows);
    Logger.log(report.join('\n'));
    return { total: rows.length, report: report };
  } finally { lock.releaseLock(); }
}

/* ---------- 公式サイトの新しいだんを自動でとりこむ ---------- */
// アプリを開いたとき（1日1回まで）に呼ばれます。エディタで実行してもOK。
// 1) おねがいアイプリの「つぎのだん」（oa5, oa6 …）のページができていたら、取りこみ元に足す
// 2) 公式の一覧をとりこみなおす（同じだんに追加されたカードもここで入る）
// 3) 新しいだんが足されたら、着画もとりこみなおす
function autoUpdate() {
  const props = PropertiesService.getScriptProperties();
  const last = Number(props.getProperty('autoUpdateAt') || 0);
  if (Date.now() - last < 20 * 3600 * 1000) return { skipped: true };
  props.setProperty('autoUpdateAt', String(Date.now()));
  const src = sheet_(SRC_SHEET, SRC_HEAD);
  if (src.getLastRow() < 2) setup();
  const have = {};
  src.getRange(2, 1, src.getLastRow() - 1, 4).getValues().forEach(r => { if (r[2]) have[String(r[2]).trim()] = true; });
  const added = [];
  const series = [
    { name: 'おねがいアイプリ', url: n => 'https://aipri.jp/card/oa' + n + '.html' }
  ];
  series.forEach(se => {
    let n = 1;
    while (have[se.url(n)] && n < 50) n++;
    for (let k = 0; k < 3; k++) {
      const url = se.url(n + k);
      if (have[url]) continue;
      const r = UrlFetchApp.fetch(url, { muteHttpExceptions: true, followRedirects: true });
      if (r.getResponseCode() !== 200) break;
      const cards = parseCards_(r.getContentText('UTF-8'), url);
      if (!cards.length) break;
      src.appendRow([se.name, (n + k) + 'だん', url, true]);
      added.push(se.name + ' ' + (n + k) + 'だん（' + cards.length + 'まい）');
    }
  });
  const before = Math.max(0, sheet_(CARD_SHEET, CARD_HEAD).getLastRow() - 1);
  const imp = importCards();
  let looks = null;
  if (added.length) { try { looks = importLooks(); } catch (e) {} }
  return { added: added, before: before, after: imp.total, looks: looks };
}

/* ---------- アプリから呼ぶ：読みこみ ---------- */
function getCards() {
  const sh = sheet_(CARD_SHEET, CARD_HEAD);
  const n = sh.getLastRow() - 1;
  if (n < 1) return [];
  return sh.getRange(2, 1, n, 7).getValues().filter(r => r[C.id] && r[C.series] && r[C.series] !== 'プリマジ')
    .map(r => [r[C.id], r[C.series], r[C.group], r[C.rare], r[C.chara], r[C.name], r[C.img]]);
}
function getState() {
  const items = {};
  const sh = sheet_(ITEM_SHEET, ITEM_HEAD);
  const n = sh.getLastRow() - 1;
  if (n > 0) {
    sh.getRange(2, 1, n, ITEM_HEAD.length).getValues().forEach(r => {
      const o = {};
      if (r[3] !== '' && r[3] !== r[2]) o.name = String(r[3]);
      const tags = splitTags_(r[4]); if (tags.length) o.tags = tags;
      if (truthy_(r[5])) o.fav = true;
      if (truthy_(r[6])) o.done = true;
      if (Object.keys(o).length) items[r[0]] = o;
    });
  }
  const lists = {};
  const ls = sheet_(LIST_SHEET, LIST_HEAD);
  if (ls.getLastRow() > 1) {
    ls.getRange(2, 1, ls.getLastRow() - 1, LIST_HEAD.length).getValues().forEach(r => {
      if (!r[0]) return;
      lists[r[0]] = { name: String(r[1]), items: String(r[2] || '').split(/[、,]/).map(s => s.trim()).filter(Boolean),
        created: r[3] instanceof Date ? r[3].getTime() : Number(r[3]) || 0 };
    });
  }
  const counts = {}, memos = {};
  const cs = sheet_(CARD_SHEET, CARD_HEAD);
  if (cs.getLastRow() > 1) {
    cs.getRange(2, 1, cs.getLastRow() - 1, CARD_HEAD.length).getValues().forEach(r => {
      if (!r[C.id]) return;
      const c = Number(r[C.count]) || 0;
      if (c) counts[r[C.id]] = c;
      if (r[C.memo]) memos[r[C.id]] = String(r[C.memo]);
    });
  }
  const added = [];
  const as = addSheet_();
  if (as.getLastRow() > 1) {
    as.getRange(2, 1, as.getLastRow() - 1, ADD_HEAD.length).getValues().forEach(r => {
      if (!r[0] || (!r[7] && !r[10])) return;
      added.push({ id: String(r[0]), series: String(r[1]), name: String(r[2]), coord: String(r[3]), part: String(r[4]),
        chara: String(r[5]), link: String(r[6]), qr: String(r[7] || ''), photo: String(r[8] || ''),
        created: r[9] instanceof Date ? r[9].getTime() : 0, thumb: String(r[10] || ''),
        group: String(r[11] || ''), ch: truthy_(r[12]) });
    });
  }
  return { items: items, lists: lists, counts: counts, memos: memos, added: added };
}

/* ---------- アプリから呼ぶ：保存 ---------- */
function saveItem(id, st) {
  const lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    const sh = sheet_(ITEM_SHEET, ITEM_HEAD);
    let row = findRow_(sh, id);
    if (!row) { sh.appendRow([id, '', '', '', '', false, false]); row = sh.getLastRow(); sh.getRange(row, 6, 1, 2).insertCheckboxes(); }
    st = st || {};
    sh.getRange(row, 4, 1, 4).setValues([[st.name || '', (st.tags || []).join('、'), !!st.fav, !!st.done]]);
  } finally { lock.releaseLock(); }
  return true;
}
function saveList(id, body) {
  const lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    const sh = sheet_(LIST_SHEET, LIST_HEAD);
    const row = findRow_(sh, id);
    if (!body) { if (row) sh.deleteRow(row); return true; }
    const vals = [[id, body.name, (body.items || []).join('、'), new Date(body.created || Date.now())]];
    if (row) sh.getRange(row, 1, 1, 4).setValues(vals); else sh.appendRow(vals[0]);
  } finally { lock.releaseLock(); }
  return true;
}
/** もってる枚数をまとめて保存：{ID: {n: まい数, series, name}, ...}（一覧にないID＝プリマジなどは行を足す） */
function saveCounts(map) {
  const lock = LockService.getScriptLock(); lock.waitLock(15000);
  try {
    const sh = sheet_(CARD_SHEET, CARD_HEAD);
    const n = sh.getLastRow() - 1;
    const left = Object.assign({}, map);
    if (n > 0) {
      const ids = sh.getRange(2, 1, n, 1).getValues();
      const rng = sh.getRange(2, C.count + 1, n, 1);
      const vals = rng.getValues();
      ids.forEach((r, i) => {
        if (Object.prototype.hasOwnProperty.call(left, r[0])) {
          vals[i][0] = Math.max(0, Math.min(99, Number(left[r[0]].n) || 0));
          delete left[r[0]];
        }
      });
      rng.setValues(vals);
    }
    const add = Object.keys(left).map(id => {
      const v = left[id];
      return [id, v.series || 'プリマジ', v.group || '', '', '', v.name || '', '', 99999, Math.max(0, Math.min(99, Number(v.n) || 0)), ''];
    });
    if (add.length) sh.getRange(sh.getLastRow() + 1, 1, add.length, CARD_HEAD.length).setValues(add);
  } finally { lock.releaseLock(); }
  return true;
}
function saveMemo(id, memo, info) {
  const lock = LockService.getScriptLock(); lock.waitLock(15000);
  try {
    const sh = sheet_(CARD_SHEET, CARD_HEAD);
    let row = findRow_(sh, id);
    if (!row) {
      info = info || {};
      sh.appendRow([id, info.series || 'プリマジ', info.group || '', '', '', info.name || '', '', 99999, 0, '']);
      row = sh.getLastRow();
    }
    sh.getRange(row, C.memo + 1).setValue(String(memo || ''));
  } finally { lock.releaseLock(); }
  return true;
}
/** 追加したQR・カードを保存：写真はドライブのフォルダ、QRの中身とカードの小さい絵はシートに */
function addQr(o) {
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const sh = addSheet_();
    let photoId = '';
    if (o.photo) {
      const m = String(o.photo).match(/^data:([^;]+);base64,(.*)$/);
      if (m) {
        const blob = Utilities.newBlob(Utilities.base64Decode(m[2]), m[1], (o.name || 'QR') + '.jpg');
        photoId = subFolder_(PHOTO_FOLDER).createFile(blob).getId();
      }
    }
    const id = o.id || ('u' + new Date().getTime().toString(36) + Math.floor(Math.random() * 1e4).toString(36));
    const row = findRow_(sh, id);
    const thumb = String(o.thumb || '').length < 45000 ? String(o.thumb || '') : '';
    const vals = [[id, o.series || '', o.name || '', o.coord || '', o.part || '', o.chara || '', o.link || '', o.qr || '', photoId, new Date(), thumb,
      o.group || '', o.ch ? '○' : '']];
    if (row) {
      const old = sh.getRange(row, 1, 1, ADD_HEAD.length).getValues()[0];
      if (!photoId) vals[0][8] = old[8];
      if (!thumb) vals[0][10] = old[10];
      vals[0][9] = old[9] || new Date();
      sh.getRange(row, 1, 1, ADD_HEAD.length).setValues(vals);
    } else {
      sh.appendRow(vals[0]);
    }
    return id;
  } finally { lock.releaseLock(); }
}
/** 追加したQRを消す（写真はドライブのゴミ箱へ。30日間は戻せます） */
function deleteQr(id) {
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const sh = addSheet_();
    const row = findRow_(sh, id);
    if (!row) return true;
    const photo = sh.getRange(row, 9).getValue();
    if (photo) { try { DriveApp.getFileById(String(photo)).setTrashed(true); } catch (e) {} }
    sh.deleteRow(row);
  } finally { lock.releaseLock(); }
  return true;
}
