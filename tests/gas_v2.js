// 13a：GAS の v2（4シート）を、にせもののスプレッドシートで確かめる（node tests/gas_v2.js）
const fs = require('fs'), path = require('path');
const { loadGas } = require('./lib/gasfake.js');
const code = fs.readFileSync(path.join(__dirname, '..', 'gas', 'コード.gs'), 'utf8');
const { g, fake } = loadGas(code);
const OK = [];
const ck = (n, c, info) => { OK.push([n, !!c]); console.log((c ? '○ ' : '× ') + n, info === undefined ? '' : JSON.stringify(info)); };
const sh = n => fake.sheets[n];
const snap = n => JSON.stringify(sh(n) ? sh(n)._d : null);

// 前のしくみのデータ（見えないタグ・プレフィックスあり）
const items = sh(g.ITEM_SHEET) || g.sheet_(g.ITEM_SHEET, g.ITEM_HEAD);
const T = Date.now();
[
  ['AP5-021', '', '', 'なまえかえた', 'すき、順:fav:2.5、イベント:クリスマス、曲:ソングA、曲:ソングB、チャンス、キャラ:みつき', true, false],
  ['OA1-001', '', '', '', '順:fav:1、NG商標:it-1、NG読めない:uA1', true, true],
  ['k-mc', '', '', '', '順:mc:3、順:my:4', false, false],
  ['sys:trash', '', '', '', 'ごみ:uT1:' + (T - 1000), false, false]
].forEach(r => items.appendRow(r));
const add = g.sheet_(g.ADD_SHEET, g.ADD_HEAD);
const d = new Date(2026, 10, 1);
[
  ['uS1', 'マイキャラ', 'ゆず', '', 'セーブ', '', '', 'U0FWRQ==', '', d, 'data:image/png;base64,ICON', '', ''],
  ['uF1', 'マイキャラ', 'ゆず', 'ふゆコーデ', 'フレコ', 'ゆず', '', 'RkM=', '', d, 'data:image/png;base64,FC', '', ''],
  ['uM1', 'マイコーデ', 'M1 トップス', 'M1', 'トップス', 'ゆず', '', 'TTE=', '', d, '', 'マイコーデ', ''],
  ['uM2', 'マイコーデ', 'M1 シューズ', 'M1', 'シューズ', 'ゆず', '', 'TTI=', '', d, '', 'マイコーデ', ''],
  ['uA1', 'おねがいアイプリ', 'テストQR', 'テストコーデ', 'トップス', '', 'OA1-001', 'QUE=', 'f9', d, '', '', '○'],
  ['uP1', 'おねがいアイプリ', '写真QR', 'しゃしん', 'アクセ', '', '', 'IMG:data:image/png;base64,PHOTO', '', d, '', '', ''],
  ['uE1', 'おねがいアイプリ', '', '', '絵', '', 'AP5-021', '', '', d, 'data:image/png;base64,PIC', '', ''],
  ['uT1', 'おねがいアイプリ', 'ごみ', 'ごみコーデ', 'トップス', '', '', 'VDE=', '', d, '', '', '']
].forEach(r => add.appendRow(r));
const cards = g.sheet_(g.CARD_SHEET, g.CARD_HEAD);
cards.appendRow(['OA1-001', 'おねがいアイプリ', '1だん', '', '', 'カード', '', 1, 2, 'メモ']);
g.saveList('L1', { name: 'リスト1', items: ['AP5-021'], created: 1 });

const before = { items: snap(g.ITEM_SHEET), add: snap(g.ADD_SHEET), cards: snap(g.CARD_SHEET) };
const legacy = g.getState();
ck('移すまえは getStateV2 が v0', g.getStateV2().v === 0);
const r1 = g.migrateToV2();
ck('移した数', r1.characters === 1 && r1.my_coords === 1 && r1.user_qrs === 6 && r1.user_cards >= 3, r1);
const sizes = () => Object.keys(g.V2_HEAD).map(k => sh(k).getLastRow());
const s1 = sizes();
const r2 = g.migrateToV2();
ck('2回目は何もふえない（冪等）', JSON.stringify(sizes()) === JSON.stringify(s1) && r2.skipped === 8, [s1, sizes(), r2]);
ck('前のシートはかわらない', snap(g.ITEM_SHEET) === before.items && snap(g.ADD_SHEET) === before.add && snap(g.CARD_SHEET) === before.cards);
ck('4シートの見出し', ['characters', 'user_cards', 'user_qrs', 'my_coords'].every(k => JSON.stringify(sh(k)._d[0].slice(0, 7)) === JSON.stringify(g.V2_HEAD[k].slice(0, 7))));
// 中身
const row = (k, id) => { const h = sh(k)._d[0]; const r = sh(k)._d.find(x => String(x[0]) === id); return r && Object.fromEntries(h.map((c, i) => [c, r[i]])); };
const c1 = row('user_cards', 'AP5-021');
ck('user_cards：タグは純粋なユーザータグだけ', c1.tags_json === '["すき"]', c1.tags_json);
ck('user_cards：fav_order・イベント・曲', c1.fav_order === 2.5 && c1.event_name === 'クリスマス' && c1.song_name === 'ソングA、ソングB' && c1.favorite === true, c1);
ck('user_cards：なまえ・チャンス・キャラ', c1.custom_name === 'なまえかえた' && JSON.parse(c1.extra_json).ch === true && JSON.parse(c1.extra_json).chara === 'みつき');
ck('user_cards：owned（もってる数）', row('user_cards', 'OA1-001').owned === 2);
ck('sys:trash は user_cards に入らない', !row('user_cards', 'sys:trash'));
const ch = row('characters', 'uS1');
ck('characters：セーブデータ', ch && ch.name === 'ゆず' && ch.save_qr_data === 'U0FWRQ==' && ch.icon_url === 'data:image/png;base64,ICON');
const fc = row('my_coords', 'uF1');
ck('my_coords：Webフレンドコード（character_id でつなぐ）', fc && fc.coord_type === 'web_friend' && fc.character_id === 'uS1' && fc.qr_data === 'RkM=' && fc.title === 'ふゆコーデ', fc);
const mx = row('my_coords', 'mix:M1');
ck('my_coords：コーデを作る（mix）', mx && mx.coord_type === 'mix' && JSON.stringify(JSON.parse(mx.item_ids_json)) === '["uM1","uM2"]' && mx.character_id === 'uS1', mx);
const p1 = row('user_qrs', 'uP1');
ck('user_qrs：写真のQRは IMG: をとって image_url', p1.qr_data === '' && p1.image_url === 'data:image/png;base64,PHOTO');
const a1 = row('user_qrs', 'uA1');
ck('user_qrs：読めなかった は status', a1.status === 'unreadable' && a1.card_id === 'OA1-001' && JSON.parse(a1.extra_json).photo === 'f9');
const n1 = row('user_qrs', 'it-1');
ck('公式QRの 使えない（商標）は status だけの行', n1 && n1.status === 'ng_trademark' && n1.card_id === 'OA1-001' && n1.qr_data === '');
ck('ごみ箱は deleted_at', row('user_qrs', 'uT1').deleted_at instanceof Date && !row('user_qrs', 'uA1').deleted_at);

// 読みもどし：前と同じ中身になる
const v = g.getStateV2();
const norm = a => JSON.stringify(a.map(x => [x.id, x.series, x.name, x.coord, x.part, x.chara, x.link, x.qr, x.thumb, x.group, !!x.ch]).sort());
ck('getStateV2 の added が前と同じ', norm(v.added) === norm(legacy.added), [norm(v.added).length, norm(legacy.added).length]);
ck('ごみ箱の id と時刻', Object.keys(v.trash).join() === 'uT1' && Math.abs(v.trash.uT1 - Date.now()) < 5000 * 1000);
const dec = id => g.decodeLegacyItem_(legacy.items[id]);
const same = id => { const a = dec(id), b = v.items[id]; return JSON.stringify([a.name, a.fav, a.done, a.tags, a.ord, a.ev, a.songs, a.ch, a.chara]) === JSON.stringify([b.name, b.fav, b.done, b.tags, b.ord, b.ev, b.songs, b.ch, b.chara]); };
ck('getStateV2 の items が前のタグと同じ意味', ['AP5-021', 'OA1-001', 'k-mc'].every(same), v.items['AP5-021']);
const ng1 = v.items['OA1-001'].ng;
ck('NG は items[].ng に', Object.keys(ng1).length === 2 && ng1['it-1'] === '商標' && ng1.uA1 === '読めない', ng1);
ck('リスト・もってる数・メモ', v.lists.L1.name === 'リスト1' && v.counts['OA1-001'] === 2 && v.memos['OA1-001'] === 'メモ');

// CRUD
g.saveCardV2('AP5-021', Object.assign(v.items['AP5-021'], { fav: false, tags: ['すき', 'あお'], ord: { fav: 9, mc: 1 } }));
let c2 = row('user_cards', 'AP5-021');
ck('saveCardV2：へんしゅう', c2.favorite === false && c2.tags_json === '["すき","あお"]' && c2.fav_order === 9 && JSON.parse(c2.extra_json).ord.mc === 1);
g.saveCardV2('OA1-001', Object.assign(v.items['OA1-001'], { ng: { uA1: '商標' } }));
ck('saveCardV2：NG を外す・かえる', !row('user_qrs', 'it-1') && row('user_qrs', 'uA1').status === 'ng_trademark' && JSON.stringify(g.getStateV2().items['OA1-001'].ng) === '{"uA1":"商標"}');
g.saveCardV2('NEW-1', { fav: true, tags: [], ord: { fav: 3 }, ng: { 'it-9': '読めない' } });
ck('saveCardV2：新しいカード', row('user_cards', 'NEW-1').favorite === true && row('user_qrs', 'it-9').status === 'unreadable');
g.saveCardV2('FC:uF1', { ord: { mc: 4 } });
ck('Webフレンドコードのならびは my_coords.sort_order にも', row('my_coords', 'uF1').sort_order === 4 && g.getStateV2().items['FC:uF1'].ord.mc === 4);
const id = g.addQrV2({ series: 'マイコーデ', name: 'M1 アクセ', coord: 'M1', part: 'アクセ', chara: 'ゆず', link: '', qr: 'TTM=', photo: '', thumb: '', group: 'マイコーデ' });
ck('addQrV2：マイコーデにたすと mix の中身もふえる', JSON.parse(row('my_coords', 'mix:M1').item_ids_json).length === 3 && row('user_qrs', id).card_id === 'mix:M1');
const id2 = g.addQrV2({ series: 'おねがいアイプリ', name: 'あたらしい', coord: 'C', part: 'トップス', link: 'OA1-002', qr: 'TkVX', photo: 'data:image/jpeg;base64,AAA', thumb: '' });
ck('addQrV2：写真はドライブ（extra.photo）', JSON.parse(row('user_qrs', id2).extra_json).photo === 'f1');
g.addQrV2({ id: id2, series: 'おねがいアイプリ', name: 'なおした', coord: 'C', part: 'トップス', link: 'OA1-002', qr: 'TkVX', photo: '', thumb: '' });
ck('addQrV2：同じ id はなおす（写真はのこる）', row('user_qrs', id2).custom_label === 'なおした' && JSON.parse(row('user_qrs', id2).extra_json).photo === 'f1' && sh('user_qrs')._d.filter(r => r[0] === id2).length === 1);
g.addQrV2({ id: 'uS2', series: 'マイキャラ', name: 'あまね', part: 'セーブ', qr: 'U0FWRTI=' });
ck('addQrV2：セーブデータは characters', row('characters', 'uS2').name === 'あまね');
g.trashV2([id2, 'uS2'], true);
let v2 = g.getStateV2();
ck('trashV2：ごみ箱へ', v2.trash[id2] > 0 && v2.trash.uS2 > 0 && v2.added.some(a => a.id === id2));
g.trashV2([id2], false);
v2 = g.getStateV2();
ck('trashV2：もとにもどす', !(id2 in v2.trash) && 'uS2' in v2.trash);
g.trashV2(['uM1', 'uM2', id], true);
ck('mix の中がぜんぶごみ箱なら mix もごみ箱', !!row('my_coords', 'mix:M1').deleted_at);
g.trashV2(['uM1'], false);
ck('1つもどすと mix ももどる', !row('my_coords', 'mix:M1').deleted_at);
g.deleteQrV2(id2);
ck('deleteQrV2：完全に消す・写真はゴミ箱', !row('user_qrs', id2) && fake.files.f1.trashed === true);
['uM1', 'uM2', id].forEach(x => g.deleteQrV2(x));
ck('mix の中がなくなれば mix の行も消える', !row('my_coords', 'mix:M1'));
g.saveCountsV2({ 'OA1-001': { n: 5 }, 'PM-1': { n: 1, series: 'プリマジ' } });
ck('saveCountsV2：カードのシートと owned', row('user_cards', 'OA1-001').owned === 5 && row('user_cards', 'PM-1').owned === 1 && g.getStateV2().counts['OA1-001'] === 5);
// 37a：画像は版だけ・足りない画像だけ・まとめて保存
const st0 = g.getStateV2(), sl = g.getStateV2({ slim: 1 });
ck('getStateV2()：前のアプリには画像ごと返す', !st0.slim && st0.added.some(a => a.thumb) && st0.added.every(a => a.th === undefined));
ck('slim：画像のかわりに版。ほかは同じ', sl.slim && sl.added.every(a => a.thumb === '') && JSON.stringify(sl.added.map(a => [a.id, a.th])) === JSON.stringify(st0.added.map(a => [a.id, g.thVer_(a.thumb)])) && norm(sl.added) === norm(st0.added.map(a => Object.assign({}, a, { thumb: '' }))));
const gt = g.getThumbs(['uS1', 'uF1', 'uE1', 'nai']);
ck('getThumbs：頼んだ画像だけ（3つのシートから）', Object.keys(gt).sort().join() === 'uE1,uF1,uS1' && gt.uS1 === 'data:image/png;base64,ICON' && gt.uF1 === 'data:image/png;base64,FC' && gt.uE1 === 'data:image/png;base64,PIC', gt);
const mk = (i, x) => Object.assign({ id: 'ub' + i, series: 'マイキャラ', name: 'ゆず', coord: 'まとめ' + i, part: 'フレコ', chara: 'ゆず', qr: 'Qg' + i, thumb: 'data:image/jpeg;base64,B' + i }, x || {});
const n0 = sh('my_coords').getLastRow(), old0 = JSON.stringify(row('my_coords', 'uF1')), w0 = sh('my_coords')._wrote;
const rb = g.addQrsV2([mk(1), mk(2, { qr: '', thumb: '' }), mk(3, { thumb: 'x'.repeat(46000) }), mk(4, { coord: '' }), mk(5, { id: '' }), mk(6, { id: '' })]);
ck('addQrsV2：だめな行だけ { e }、ほかは保存', rb[0].id === 'ub1' && !!rb[1].e && !!rb[2].e && rb[3].id === 'ub4' && rb[4].id && rb[5].id && rb[4].id !== rb[5].id && sh('my_coords').getLastRow() === n0 + 4, rb);
ck('かえた行だけ書く・ほかの行はそのまま', sh('my_coords')._wrote - w0 === 4 && JSON.stringify(row('my_coords', 'uF1')) === old0, sh('my_coords')._wrote - w0);
g.addQrsV2([mk(1, { coord: 'なおした', thumb: '' })]);
ck('同じ id を送りなおしても2重にならない・画像はのこる', sh('my_coords').getLastRow() === n0 + 4 && row('my_coords', 'ub1').title === 'なおした' && row('my_coords', 'ub1').image_url === 'data:image/jpeg;base64,B1');
let over = ''; try { g.addQrsV2(Array.from({ length: 51 }, (_, i) => mk(i))); } catch (e) { over = e.message; } ck('51 こはことわる', /50/.test(over), over);
g.saveCardV2('FC:ub1', { rel: ['FC:uF1', 'k-x'] });
ck('手でつないだ関連（rel）を持てる', JSON.stringify(g.getStateV2().items['FC:ub1'].rel) === '["FC:uF1","k-x"]');
sh('my_coords')._max = 0; sh('my_coords')._max = sh('my_coords')._d.length;
ck('シートの行が足りなければふやす', g.addQrsV2([mk(7)])[0].id === 'ub7' && row('my_coords', 'ub7').title === 'まとめ7');
g.deleteQrV2('ub4');
ck('まん中の行を消しても ほかの行はそのまま', !row('my_coords', 'ub4') && JSON.stringify(row('my_coords', 'uF1')) === old0 && row('my_coords', 'ub7').title === 'まとめ7' && sh('my_coords')._d.filter(r => r[0] === 'ub7').length === 1);
const ex = g.exportAll();
ck('exportAll：前のシートと4シート', ex.v2 && ex.legacy.added.length === 8 && ex.tables.characters.length === 2 && ex.tables.user_cards.length >= 4);
ck('前のシートは最後までかわらない（ついかしたQR）', snap(g.ADD_SHEET) === before.add);
const bad = OK.filter(x => !x[1]).map(x => x[0]);
console.log('ng', JSON.stringify(bad));
console.log('errors', bad.length ? JSON.stringify(['ng:' + bad.join(',')]) : '[]');
