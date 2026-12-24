// GAS（スプレッドシート・ドライブ など）のにせもの。メモリの上だけで動く。node とブラウザの両方で使う（13a）
// loadGas(コード.gs の中身) → { getState, migrateToV2, ... } と、シートの中身を見る fake を返す
(function (root) {
  function makeFake() {
    const sheets = {}, props = {}, files = {}, log = [];
    function Sheet(name) {
      const d = []; // 行の配列（1行目＝見出し）
      const width = () => d.reduce((m, r) => Math.max(m, r.length), 0);
      const sh = {
        _d: d, getName: () => name,
        getLastRow: () => { let n = d.length; while (n && d[n - 1].every(v => v === '' || v == null)) n--; return n; },
        getLastColumn: () => width(), _max: 1000, getMaxRows: () => Math.max(sh._max, d.length), insertRowsAfter: (at, k) => { sh._max = sh.getMaxRows() + k; return sh; }, _wrote: 0,
        appendRow: r => { d.splice(sh.getLastRow(), 0, r.slice()); return sh; },
        setFrozenRows: () => sh, setColumnWidth: () => sh,
        deleteRow: r => { d.splice(r - 1, 1); }, deleteRows: (s, n) => { d.splice(s - 1, n); },
        getRange: (r, c, nr, nc) => Range(r, c, nr || 1, nc || 1)
      };
      function cell(r, c) { while (d.length < r) d.push([]); const row = d[r - 1]; while (row.length < c) row.push(''); return row; }
      function Range(r, c, nr, nc) {
        const rg = {
          getValues: () => { const out = []; for (let i = 0; i < nr; i++) { const row = d[r - 1 + i] || []; const o = []; for (let j = 0; j < nc; j++) { const v = row[c - 1 + j]; o.push(v === undefined || v === null ? '' : v); } out.push(o); } return out; },
          setValues: v => { if (r + nr - 1 > sh.getMaxRows()) throw new Error('範囲の座標がシートの外です'); sh._wrote += nr; for (let i = 0; i < nr; i++) { const row = cell(r + i, c + nc - 1); for (let j = 0; j < nc; j++) row[c - 1 + j] = v[i][j]; } return rg; },
          getValue: () => rg.getValues()[0][0], setValue: x => rg.setValues([[x]]),
          setFontWeight: () => rg, setBackground: () => rg, insertCheckboxes: () => rg,
          clearContent: () => { for (let i = 0; i < nr; i++) { const row = cell(r + i, c + nc - 1); for (let j = 0; j < nc; j++) row[c - 1 + j] = ''; } return rg; },
          createTextFinder: t => ({ matchEntireCell: () => ({ findNext: () => { const v = rg.getValues(); for (let i = 0; i < v.length; i++) for (let j = 0; j < v[i].length; j++) if (String(v[i][j]) === String(t)) return { getRow: () => r + i }; return null; } }) })
        };
        return rg;
      }
      return sh;
    }
    const ss = {
      getSheetByName: n => sheets[n] || null, insertSheet: n => (sheets[n] = Sheet(n)),
      getSheets: () => Object.values(sheets), deleteSheet: s => { delete sheets[s.getName()]; }
    };
    let fid = 0;
    const folder = { getFoldersByName: () => ({ hasNext: () => true, next: () => folder }), createFolder: () => folder,
      createFile: b => { const id = 'f' + (++fid); files[id] = { b, trashed: false }; return { getId: () => id }; } };
    const env = {
      SpreadsheetApp: { openById: () => ss },
      LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
      PropertiesService: { getScriptProperties: () => ({ getProperty: k => (k in props ? props[k] : null), setProperty: (k, v) => { props[k] = String(v); } }) },
      DriveApp: { getFolderById: () => folder, getFileById: id => ({ setTrashed: t => { if (files[id]) files[id].trashed = t; } }) },
      Utilities: { newBlob: (b, t, n) => ({ b, t, n }), base64Decode: s => s, formatDate: () => '2026-12-11' },
      Logger: { log: m => log.push(m) },
      HtmlService: {}, ContentService: {}, ScriptApp: {}, UrlFetchApp: {}, CacheService: {}
    };
    return { env, sheets, props, files, log, ss };
  }
  const FNS = ['getState', 'saveItem', 'saveList', 'saveCounts', 'addQr', 'deleteQr', 'migrateToV2', 'getStateV2', 'getThumbs', 'thVer_', 'addQrsV2', 'saveCardV2', 'addQrV2', 'trashV2', 'deleteQrV2', 'saveCountsV2', 'exportAll',
    'decodeLegacyItem_', 'sheet_', 'ITEM_SHEET', 'ITEM_HEAD', 'ADD_HEAD', 'ADD_SHEET', 'CARD_HEAD', 'CARD_SHEET', 'LIST_HEAD', 'LIST_SHEET', 'V2_HEAD'];
  function loadGas(code) {
    const fake = makeFake(), names = Object.keys(fake.env);
    const f = new Function(...names, code + '\nreturn {' + FNS.join(',') + '};');
    const g = f(...names.map(k => fake.env[k]));
    return { g, fake };
  }
  if (typeof module !== 'undefined') module.exports = { loadGas, makeFake };
  else root.loadGas = loadGas;
})(typeof window !== 'undefined' ? window : globalThis);
