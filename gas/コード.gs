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
  importLooks: () => importLooks(), autoUpdate: () => autoUpdate(), ocrImages: l => ocrImages(l),
  // 13a v2（4シート）
  getStateV2: o => getStateV2(o), getThumbs: ids => getThumbs(ids), addQrsV2: l => addQrsV2(l), saveCardV2: (id, it) => saveCardV2(id, it), addQrV2: o => addQrV2(o), trashV2: (ids, on) => trashV2(ids, on),
  deleteQrV2: id => deleteQrV2(id), saveCountsV2: m => saveCountsV2(m), exportAll: () => exportAll()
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
  return Object.assign({ items: items, added: readAdded_() }, readListsCounts_());
}
/** リスト・もってる数・メモ（getState と getStateV2 で同じ） */
function readListsCounts_() {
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
  return { lists: lists, counts: counts, memos: memos };
}
function readAdded_() {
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
  return added;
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

/* ---------- v2：4シートに分けた記録（13a、2026-12-11） ----------
 * 前のシート（コレクション・ついかしたQR）は消さない・書きかえない。migrateToV2() で新しい4シートに写す（何回実行しても重ならない）。
 * 写したあとは、アプリは getStateV2 / saveCardV2 / addQrV2 / trashV2 / deleteQrV2 を使う。
 * 列は決めたとおり。決めた列に入らないもの（シリーズ・写真のID など）は、いちばん右の extra_json に入れる（データを落とさないため）。
 *  - characters：セーブデータ（マイキャラ）1つに1行
 *  - user_cards：カード・コーデ・アイテム（ID）ごとの記録。お気に入り・ならび・タグ・イベント・曲。name/done はもとの記録（なまえ・よんだ）
 *  - user_qrs：自分で入れた QR・カード・絵。使えない（商標）・読めなかった は status（公式の QR は status だけの行）
 *  - my_coords：Webフレンドコード（web_friend）と、コーデを作る でまとめたもの（mix：中の QR の id を item_ids_json に）
 */
const V2_HEAD = {
  characters: ['id', 'name', 'icon_url', 'save_qr_data', 'sort_order', 'deleted_at', 'updated_at', 'extra_json'],
  user_cards: ['card_id', 'owned', 'favorite', 'fav_order', 'custom_image_url', 'tags_json', 'event_name', 'song_name', 'deleted_at', 'updated_at', 'custom_name', 'done', 'extra_json'],
  user_qrs: ['id', 'card_id', 'part_type', 'custom_label', 'qr_data', 'image_url', 'status', 'deleted_at', 'updated_at', 'extra_json'],
  my_coords: ['id', 'character_id', 'title', 'coord_type', 'image_url', 'qr_data', 'item_ids_json', 'sort_order', 'deleted_at', 'updated_at', 'extra_json']
};
const V2_TABLES = ['characters', 'user_qrs', 'my_coords'];   // 自分で入れた行（id でさがす）
const NG_STATUS = { '商標': 'ng_trademark', '読めない': 'unreadable' };
const NG_KIND = { ng_trademark: '商標', unreadable: '読めない' };
const CHARA_SERS_ = ['マイキャラ', 'セーブカード'];
const ms_ = v => v instanceof Date ? v.getTime() : (Number(v) || Date.parse(v) || 0);
const json_ = (s, d) => { try { const v = JSON.parse(s); return v == null ? d : v; } catch (e) { return d; } };
const v2Done_ = () => !!PropertiesService.getScriptProperties().getProperty('V2_MIGRATED');

/** シートをまるごと読んで、メモリの上でなおして、最後に1回で書く */
function tbl_(name) {
  const head = V2_HEAD[name];
  const sh = sheet_(name, head);
  if (sh.getLastColumn() < head.length) sh.getRange(1, 1, 1, head.length).setValues([head]).setFontWeight('bold').setBackground('#F3ECF8');
  const n0 = Math.max(0, sh.getLastRow() - 1);
  const rows = (n0 ? sh.getRange(2, 1, n0, head.length).getValues() : [])
    .map(r => { const o = {}; head.forEach((h, i) => { o[h] = r[i]; }); return o; })
    .filter(o => String(o[head[0]]) !== '');
  const t = {
    name, head, rows, dirty: false, full: rows.length !== n0, touched: {},   // touched＝かえた行の id。full＝ぜんぶ書きなおす（行を消した・空の行があった）
    idx() { const m = {}; this.rows.forEach((r, i) => { m[String(r[head[0]])] = i; }); return m; },
    get(id) { const i = this.idx()[String(id)]; return i == null ? null : this.rows[i]; },
    put(o) {
      const id = String(o[head[0]]); const cur = this.get(id);
      const row = Object.assign({}, cur || {}, o, { updated_at: new Date() });
      head.forEach(h => { if (row[h] === undefined || row[h] === null) row[h] = ''; });
      if (cur) this.rows[this.idx()[id]] = row; else this.rows.push(row);
      this.dirty = true; this.touched[id] = true; return row;
    },
    del(id) { const i = this.idx()[String(id)]; if (i == null) return null; const r = this.rows.splice(i, 1)[0]; this.dirty = this.full = true; return r; },
    flush() {
      if (!this.dirty) return;
      const n = this.rows.length;
      const max = sh.getMaxRows(); if (max < n + 1) sh.insertRowsAfter(max, n + 1 - max);
      const put = (from, l) => sh.getRange(from + 2, 1, l.length, head.length).setValues(l.map(r => head.map(h => r[h])));
      if (this.full) {
        if (n) put(0, this.rows);
        const last = sh.getLastRow() - 1;
        if (last > n) sh.deleteRows(n + 2, last - n);
      } else {
        // 37a かえた行だけ書く（画像が何百まいもあると、毎回ぜんぶ書くのは重い）。つづいている行は1回で
        for (let i = 0; i < n; i++) {
          if (!this.touched[String(this.rows[i][head[0]])]) continue;
          let j = i; while (j + 1 < n && this.touched[String(this.rows[j + 1][head[0]])]) j++;
          put(i, this.rows.slice(i, j + 1)); i = j;
        }
      }
      this.dirty = this.full = false; this.touched = {};
    }
  };
  return t;
}
function v2All_() { const T = {}; Object.keys(V2_HEAD).forEach(k => { T[k] = tbl_(k); }); T.flush = () => Object.keys(V2_HEAD).forEach(k => T[k].flush()); return T; }

/** 前のしくみの「見えないタグ」を、ふつうの項目にわける（移すときだけ使う） */
function decodeLegacyItem_(o) {
  const it = { name: o.name || '', fav: !!o.fav, done: !!o.done, tags: [], ord: {}, ev: '', songs: [], ng: {}, ch: false, chara: '' };
  (o.tags || []).forEach(t => {
    let m;
    if ((m = t.match(/^順:([^:]+):(.+)$/))) { const v = parseFloat(m[2]); if (isFinite(v)) it.ord[m[1]] = v; }
    else if (t.indexOf('イベント:') === 0) it.ev = t.slice(5);
    else if (t.indexOf('曲:') === 0) it.songs.push(t.slice(2));
    else if ((m = t.match(/^NG(商標|読めない):(.+)$/))) it.ng[m[2]] = m[1];
    else if (t === 'チャンス') it.ch = true;
    else if (t.indexOf('キャラ:') === 0) it.chara = t.slice(4);
    else if (/^ごみ:/.test(t)) { /* sys:trash の行。ごみ箱は deleted_at に移す */ }
    else it.tags.push(t);
  });
  return it;
}
function itemToCardRow_(id, it, cur) {
  const ord = Object.assign({}, it.ord || {}); const fo = ord.fav; delete ord.fav;
  const ex = {}; if (Object.keys(ord).length) ex.ord = ord; if (it.ch) ex.ch = true; if (it.chara) ex.chara = it.chara;
  if ((it.rel || []).length) ex.rel = it.rel;   // 37a 手でつないだ関連カード（カードのキーの配列）
  return {
    card_id: id, owned: cur ? cur.owned : '', favorite: !!it.fav, fav_order: fo == null ? '' : fo,
    custom_image_url: cur ? cur.custom_image_url : '', tags_json: JSON.stringify(it.tags || []), event_name: it.ev || '',
    song_name: (it.songs || []).join('、'), deleted_at: '', custom_name: it.name || '', done: !!it.done, extra_json: Object.keys(ex).length ? JSON.stringify(ex) : ''
  };
}
function cardRowToItem_(r) {
  const ex = json_(r.extra_json, {});
  const it = { name: String(r.custom_name || ''), fav: truthy_(r.favorite), done: truthy_(r.done), tags: json_(r.tags_json, []),
    ord: Object.assign({}, ex.ord || {}), ev: String(r.event_name || ''), songs: splitTags_(r.song_name), ng: {}, ch: !!ex.ch, chara: ex.chara || '', rel: ex.rel || [] };
  if (r.fav_order !== '' && isFinite(Number(r.fav_order))) it.ord.fav = Number(r.fav_order);
  return it;
}
const itemEmpty_ = it => !it.name && !it.fav && !it.done && !(it.tags || []).length && !Object.keys(it.ord || {}).length && !it.ev &&
  !(it.songs || []).length && !it.ch && !it.chara && !(it.rel || []).length;

/** 「ついかしたQR」の1行（アプリの中の形）→ どのシートのどの行か */
function rowToV2_(a, T, deletedAt) {
  const ex = { series: a.series || '', name: a.name || '', coord: a.coord || '', part: a.part || '', chara: a.chara || '', link: a.link || '',
    group: a.group || '', photo: a.photo || '', created: a.created || Date.now(), ch: !!a.ch };
  const del = deletedAt ? new Date(deletedAt) : '';
  const charaId = name => { const n = String(name || '').trim(); if (!n) return ''; const h = T.characters.rows.find(r => String(r.name).trim() === n); return h ? String(h.id) : ''; };
  const exs = o => { let s = JSON.stringify(o); if (s.length > 49000) { delete o.thumb; s = JSON.stringify(o); } return s; };
  if (CHARA_SERS_.indexOf(a.series) >= 0 && a.part === 'フレコ') {
    return { table: 'my_coords', row: { id: a.id, character_id: charaId(a.chara || a.name), title: a.coord || '', coord_type: 'web_friend', image_url: a.thumb || '',
      qr_data: a.qr || '', item_ids_json: '[]', sort_order: '', deleted_at: del, extra_json: exs(ex) } };
  }
  if (CHARA_SERS_.indexOf(a.series) >= 0) {
    return { table: 'characters', row: { id: a.id, name: a.name || '', icon_url: a.thumb || '', save_qr_data: a.qr || '', sort_order: '', deleted_at: del, extra_json: exs(ex) } };
  }
  const photo = String(a.qr || '').indexOf('IMG:') === 0;
  if (photo) { ex.photoqr = true; if (a.thumb) ex.thumb = a.thumb; }
  return { table: 'user_qrs', row: { id: a.id, card_id: a.series === 'マイコーデ' ? 'mix:' + (a.coord || '') : (a.link || ''), part_type: a.part || '',
    custom_label: a.name || '', qr_data: photo ? '' : (a.qr || ''), image_url: photo ? String(a.qr).slice(4) : (a.thumb || ''), status: 'active', deleted_at: del, extra_json: exs(ex) } };
}
/** 1行を書く（ほかのシートに同じ id があれば消す）。マイコーデは my_coords の mix 行の中身もなおす */
function putRow_(a, T, deletedAt) {
  const w = rowToV2_(a, T, deletedAt);
  V2_TABLES.forEach(k => { if (k !== w.table) T[k].del(a.id); });
  const cur = T[w.table].get(a.id);
  if (cur && w.table === 'user_qrs' && cur.status && cur.status !== 'active') w.row.status = cur.status;
  if (cur && !deletedAt) w.row.deleted_at = cur.deleted_at;
  T[w.table].put(w.row);
  syncMixes_(T);
  return w;
}
function syncMixes_(T) {
  const by = {};
  T.user_qrs.rows.forEach(r => { const c = String(r.card_id); if (c.indexOf('mix:') === 0) (by[c] = by[c] || []).push(r); });
  T.my_coords.rows.filter(r => r.coord_type === 'mix' && !by[r.id]).map(r => r.id).forEach(id => T.my_coords.del(id));
  Object.keys(by).forEach(id => {
    const l = by[id], cur = T.my_coords.get(id), ex = json_(l[0].extra_json, {});
    const ids = l.map(r => String(r.id)), alive = l.filter(r => !r.deleted_at);
    const row = { id, character_id: '', title: id.slice(4), coord_type: 'mix', image_url: '', qr_data: '', item_ids_json: JSON.stringify(ids),
      sort_order: cur ? cur.sort_order : '', deleted_at: alive.length ? '' : (l[0].deleted_at || new Date()), extra_json: JSON.stringify({ chara: ex.chara || '' }) };
    const n = String(ex.chara || '').trim(); const h = n && T.characters.rows.find(r => String(r.name).trim() === n); row.character_id = h ? String(h.id) : '';
    if (!cur || ['character_id', 'item_ids_json', 'deleted_at', 'title', 'extra_json'].some(k => String(cur[k]) !== String(row[k]))) T.my_coords.put(row);
  });
}
/** 4シートの行 → アプリの中の「ついかしたQR」の形 */
function v2ToRow_(table, r) {
  const ex = json_(r.extra_json, {});
  const base = { id: String(r.id), series: ex.series || '', name: ex.name || '', coord: ex.coord || '', part: ex.part || '', chara: ex.chara || '', link: ex.link || '',
    qr: '', photo: ex.photo || '', created: Number(ex.created) || 0, thumb: '', group: ex.group || '', ch: !!ex.ch };
  if (table === 'characters') return Object.assign(base, { series: ex.series || 'マイキャラ', name: String(r.name || ''), part: ex.part || 'セーブ', qr: String(r.save_qr_data || ''), thumb: String(r.icon_url || '') });
  if (table === 'my_coords') return Object.assign(base, { series: ex.series || 'マイキャラ', coord: String(r.title || ''), part: ex.part || 'フレコ', qr: String(r.qr_data || ''), thumb: String(r.image_url || '') });
  return Object.assign(base, { name: String(r.custom_label || ''), part: String(r.part_type || ''), link: String(r.card_id || '').indexOf('mix:') === 0 ? (ex.link || '') : String(r.card_id || ''),
    qr: ex.photoqr ? 'IMG:' + String(r.image_url || '') : String(r.qr_data || ''), thumb: ex.photoqr ? (ex.thumb || '') : String(r.image_url || '') });
}
const ngOnly_ = r => { const ex = json_(r.extra_json, {}); return !!ex.ngonly; };

/** はじめに1回エディタで実行：前のシートから4シートへ写す。何回実行しても同じ行は1つだけ（前のシートは消さない・書きかえない） */
function migrateToV2() {
  const lock = LockService.getScriptLock(); lock.waitLock(30000);
  const out = { user_cards: 0, user_qrs: 0, characters: 0, my_coords: 0, ng: 0, skipped: 0 };
  try {
    const old = getState(), T = v2All_();
    const trash = {};
    ((old.items['sys:trash'] || {}).tags || []).forEach(t => { const p = t.split(':'); if (p[0] === 'ごみ' && p[1]) trash[p[1]] = Number(p[2]) || Date.now(); });
    // セーブデータを先に（Webフレンドコード・マイコーデの character_id をつなぐため）
    const added = (old.added || []).slice().sort((a, b) => (CHARA_SERS_.indexOf(b.series) >= 0 && b.part !== 'フレコ') - (CHARA_SERS_.indexOf(a.series) >= 0 && a.part !== 'フレコ'));
    added.forEach(a => {
      if (V2_TABLES.some(k => T[k].get(a.id))) { out.skipped++; return; }
      const w = putRow_(a, T, trash[a.id]); out[w.table]++;
    });
    Object.keys(old.items).forEach(id => {
      if (id === 'sys:trash') return;
      const it = decodeLegacyItem_(old.items[id]);
      Object.keys(it.ng).forEach(q => {
        const own = T.user_qrs.get(q);
        if (own && !ngOnly_(own)) { if (own.status === 'active' || !own.status) { const ex = json_(own.extra_json, {}); ex.ng_on = id; T.user_qrs.put({ id: q, status: NG_STATUS[it.ng[q]], extra_json: JSON.stringify(ex) }); out.ng++; } return; }
        if (!own) { T.user_qrs.put({ id: q, card_id: id, part_type: '', custom_label: '', qr_data: '', image_url: '', status: NG_STATUS[it.ng[q]], deleted_at: '', extra_json: JSON.stringify({ ngonly: true }) }); out.ng++; }
      });
      if (T.user_cards.get(id) || itemEmpty_(it)) return;
      T.user_cards.put(itemToCardRow_(id, it, null)); out.user_cards++;
    });
    Object.keys(old.counts || {}).forEach(id => {
      const cur = T.user_cards.get(id);
      if (cur) { if (cur.owned === '') T.user_cards.put({ card_id: id, owned: old.counts[id] }); }
      else { T.user_cards.put(Object.assign(itemToCardRow_(id, decodeLegacyItem_({}), null), { owned: old.counts[id] })); out.user_cards++; }
    });
    syncMixes_(T);
    T.flush();
    PropertiesService.getScriptProperties().setProperty('V2_MIGRATED', new Date().toISOString());
  } finally { lock.releaseLock(); }
  Logger.log(JSON.stringify(out));
  return out;
}

/** アプリ：4シートから読む。まだ写していなければ { v: 0 }（アプリは前の getState を使う） */
/** 画像の「版」：長さと中身から作る短い文字。アプリの thVer（src/js/03-state.js）と同じ計算にすること */
function thVer_(t) { t = String(t || ''); if (!t) return ''; let h = 0; for (let i = 0; i < t.length; i++) h = (Math.imul(h, 31) + t.charCodeAt(i)) | 0; return t.length.toString(36) + '-' + (h >>> 0).toString(36); }
/** 記録をぜんぶ返す。o.slim のとき、画像（thumb）は中身のかわりに版（th）だけ（37a。中身は getThumbs で足りない分だけ）。前のアプリは o なし＝前のまま */
function getStateV2(o) {
  const slim = !!(o && o.slim);
  if (!v2Done_()) return { v: 0 };
  const T = v2All_(), items = {}, added = [], trash = {};
  T.user_cards.rows.forEach(r => { if (r.deleted_at) return; const it = cardRowToItem_(r); if (!itemEmpty_(it)) items[String(r.card_id)] = it; });
  T.user_qrs.rows.forEach(r => {
    if (r.status && r.status !== 'active') {
      const ex = json_(r.extra_json, {}), on = ex.ng_on || String(r.card_id);
      if (NG_KIND[r.status]) { const it = items[on] || (items[on] = cardRowToItem_({ tags_json: '[]' })); it.ng[String(r.id)] = NG_KIND[r.status]; }
    }
  });
  [['characters', T.characters], ['my_coords', T.my_coords], ['user_qrs', T.user_qrs]].forEach(([k, t]) => t.rows.forEach(r => {
    if (k === 'my_coords' && r.coord_type === 'mix') return;
    if (k === 'user_qrs' && ngOnly_(r)) return;
    const a = v2ToRow_(k, r); if (!a.qr && !a.thumb) return;
    if (r.deleted_at) trash[a.id] = ms_(r.deleted_at);
    if (slim) { a.th = thVer_(a.thumb); a.thumb = ''; }
    added.push(a);
  }));
  return Object.assign({ v: 2, slim, items, added, trash }, readListsCounts_());
}
/** アプリ：画像の中身を { id: 画像 } で（1回 60 まで。37a） */
function getThumbs(ids) {
  const want = {}, out = {}; (ids || []).slice(0, 60).forEach(id => { want[String(id)] = true; });
  V2_TABLES.forEach(k => tbl_(k).rows.forEach(r => { if (want[String(r.id)]) { const t = v2ToRow_(k, r).thumb; if (t) out[String(r.id)] = t; } }));
  return out;
}
/** アプリ：カード1つの記録（お気に入り・ならび・タグ・イベント・曲・使えない）を保存 */
function saveCardV2(id, it) {
  const lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    const T = { user_cards: tbl_('user_cards'), user_qrs: tbl_('user_qrs') };
    it = Object.assign(decodeLegacyItem_({}), it || {});
    const cur = T.user_cards.get(id);
    if (cur || !itemEmpty_(it)) T.user_cards.put(itemToCardRow_(id, it, cur));
    // 使えない・読めなかった：このカードについているものを、そろえる
    T.user_qrs.rows.filter(r => r.status && r.status !== 'active' && (json_(r.extra_json, {}).ng_on || String(r.card_id)) === id && !(String(r.id) in it.ng))
      .map(r => r).forEach(r => { if (ngOnly_(r)) T.user_qrs.del(r.id); else T.user_qrs.put({ id: r.id, status: 'active' }); });
    Object.keys(it.ng || {}).forEach(q => {
      const st = NG_STATUS[it.ng[q]]; if (!st) return; const own = T.user_qrs.get(q);
      if (own && !ngOnly_(own)) { const ex = json_(own.extra_json, {}); ex.ng_on = id; T.user_qrs.put({ id: q, status: st, extra_json: JSON.stringify(ex) }); }
      else T.user_qrs.put({ id: q, card_id: id, part_type: '', custom_label: '', qr_data: '', image_url: '', status: st, deleted_at: '', extra_json: JSON.stringify({ ngonly: true }) });
    });
    T.user_cards.flush(); T.user_qrs.flush();
    // Webフレンドコード（アプリのキーは 'FC:'+行の id）のならびは my_coords.sort_order にも入れる
    if (String(id).indexOf('FC:') === 0) {
      const mc = tbl_('my_coords'), r = mc.get(String(id).slice(3)), o = (it.ord || {});
      const v = o.mc != null ? o.mc : (o.fc != null ? o.fc : '');
      if (r && String(r.sort_order) !== String(v)) { mc.put({ id: r.id, sort_order: v }); mc.flush(); }
    }
  } finally { lock.releaseLock(); }
  return true;
}
/** 1行を T に入れる（まだシートには書かない）。返すのは id */
function addOne_(o, T) {
  let id = String(o.id || '');
  while (!id) { const x = 'u' + new Date().getTime().toString(36) + Math.floor(Math.random() * 1e6).toString(36); if (!V2_TABLES.some(k => T[k].get(x))) id = x; }
  let photoId = '';
  const m = o.photo && String(o.photo).match(/^data:([^;]+);base64,(.*)$/);
  if (m) photoId = subFolder_(PHOTO_FOLDER).createFile(Utilities.newBlob(Utilities.base64Decode(m[2]), m[1], (o.name || 'QR') + '.jpg')).getId();
  const old = V2_TABLES.map(k => T[k].get(id) && v2ToRow_(k, T[k].get(id))).filter(Boolean)[0] || {};
  const thumb = String(o.thumb || '').length < 45000 ? String(o.thumb || '') : '';
  const a = Object.assign({}, o, { id, photo: photoId || old.photo || '', thumb: thumb || old.thumb || '', created: old.created || Date.now() });
  putRow_(a, T, null);
  return id;
}
/** アプリ：自分で入れた QR・カード・セーブデータ・Webフレンドコードを保存（写真はドライブ）。返すのは id */
function addQrV2(o) {
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try { const T = v2All_(), id = addOne_(o, T); T.flush(); return id; } finally { lock.releaseLock(); }
}
/**
 * アプリ：まとめて保存（1回 50 まで。37a）。返すのは同じ順の [{ id } か { e: わけ }]。だめな行があっても、ほかの行は保存する。
 * id はアプリでつけて送る（返事がとどかず送りなおしても、同じ id なので2重にならない）
 */
function addQrsV2(list) {
  list = list || [];
  if (list.length > 50) throw new Error('1回に保存できるのは 50 までです');
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const T = v2All_();
    const out = list.map(o => { try {
      if (!o || (!o.qr && !o.thumb)) throw new Error('QR も画像もありません');
      if (String(o.qr || '').length > 49000 || String(o.thumb || '').length >= 45000) throw new Error('画像が大きすぎます');
      return { id: addOne_(o, T) };
    } catch (e) { return { e: String((e && e.message) || e) }; } });
    T.flush();
    return out;
  } finally { lock.releaseLock(); }
}
/** アプリ：ごみ箱へ入れる（on=true）／もとにもどす（on=false） */
function trashV2(ids, on) {
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const T = v2All_(), now = new Date();
    (ids || []).forEach(id => V2_TABLES.forEach(k => { if (T[k].get(id)) T[k].put({ [V2_HEAD[k][0]]: id, deleted_at: on ? now : '' }); }));
    syncMixes_(T); T.flush();
  } finally { lock.releaseLock(); }
  return true;
}
/** アプリ：完全に消す（写真はドライブのゴミ箱へ。30日間は戻せます） */
function deleteQrV2(id) {
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const T = v2All_();
    V2_TABLES.forEach(k => {
      const r = T[k].get(id); if (!r) return;
      const ph = json_(r.extra_json, {}).photo;
      if (ph) { try { DriveApp.getFileById(String(ph)).setTrashed(true); } catch (e) {} }
      T[k].del(id);
    });
    syncMixes_(T); T.flush();
  } finally { lock.releaseLock(); }
  return true;
}
/** アプリ：もってる数を保存（カードのシートと user_cards.owned の両方） */
function saveCountsV2(map) {
  saveCounts(map);
  if (!v2Done_()) return true;
  const lock = LockService.getScriptLock(); lock.waitLock(15000);
  try {
    const t = tbl_('user_cards');
    Object.keys(map || {}).forEach(id => { const n = Math.max(0, Math.min(99, Number(map[id].n) || 0)); const cur = t.get(id);
      if (cur) t.put({ card_id: id, owned: n }); else t.put(Object.assign(itemToCardRow_(id, decodeLegacyItem_({}), null), { owned: n })); });
    t.flush();
  } finally { lock.releaseLock(); }
  return true;
}
/** アプリ：ぜんぶの記録を JSON で（バックアップ用） */
function exportAll() {
  const out = { exported: new Date().toISOString(), v2: v2Done_(), legacy: getState() };
  if (out.v2) { out.tables = {}; Object.keys(V2_HEAD).forEach(k => { out.tables[k] = tbl_(k).rows; }); }
  return out;
}
