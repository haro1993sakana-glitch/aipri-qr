# アイプリQR — AI（Claude Code・Antigravity など）用メモ

このリポジトリだけで、だれが・どの AI でも続きができるようにしてある。チャットの履歴にたよらない。

## いちばん大事なルール
- **返答は必ず日本語。** 英語で返さない。
- コードの修正をユーザーに渡すときは全文差し替え（部分差し替えにしない）。
- 利用者はアプリを毎日使う家族。**テストを流してから**反映する。
- 公開リポジトリ。合言葉・API の URL・デプロイ ID・家族の名前・写真・ゲームの QR（とくにセーブカード）は**ここに書かない・コミットしない**。

## 作業の始め方（毎回）
1. このファイルと `docs/` を読む（`app_status.md`＝しくみ、`decisions.md`＝決めたことと理由）。
2. 要望を回収する：`docs/requests.md` の手順で、ドライブ「98_アイプリ / 要望」の新しいメモを読む。
3. 1回の作業は1テーマ。直したら `bash tests/run_all.sh` → 公開（下の「公開のしかた」）→ 要望メモに「なおしました」を書いて「済み」へ。
4. 大事な判断をしたら `docs/decisions.md` に1行足す。画面やデータのしくみを変えたら `docs/app_status.md` も直す。

## 全体のしくみ
- 画面：このリポジトリの `index.html`（GitHub Pages で公開）。PWA（`manifest.webmanifest`・`sw.js`・アイコン）。
  - 同じ `index.html` を GAS の HtmlService でも動かせる（`IS_GAS` で切りかえ）。
- サーバー：Google Apps Script（`gas/` フォルダ、clasp で同期）。
  - アプリからは `doPost` に `{fn, args, key}` を POST。合言葉（スクリプトプロパティ `API_KEY`）で守る。
  - データ（QR・カードの JSON）は Google ドライブ「98_アイプリ / アプリ用データ（さわらないでね）」。`getManifest2` / `getPart` / `buildCore` で配る。
- 合言葉・API の URL・デプロイ ID は、ユーザーのドライブ「98_アイプリ / アイプリQR_接続情報（合言葉・URL）」にある。

## 公開のしかた
1. `index.html` の `APP_VER` と `version.txt` を同じ新しい値にする（例 `2026-12-07b` → 次は `2026-12-08a`）。アプリは `version.txt` を見て自動で読みこみなおす。
2. `cp index.html gas/index.html`（GAS 側も同じ画面にしておく）。
3. `bash tests/run_all.sh` がぜんぶ ○。
4. コミットして `git push`（GitHub Pages に出る。1〜2分）。
5. GAS（`gas/コード.gs`）を変えたときだけ：`clasp push` → `clasp deploy -i <アプリ用デプロイID> -d "説明"`。**デプロイはユーザーが行う**（ID は接続情報ファイル）。

## GAS（clasp）の使い方
- はじめて：`npm i -g @google/clasp` → `clasp login` → https://script.google.com/home/usersettings で「Google Apps Script API」をオン → `clasp pull`
- GAS 側のファイル名は `コード.gs` と `index.html`（`Code.gs` という別ファイルを作らないこと。関数が二重になる）。
- `clasp push` だけでは公開中のアプリは変わらない。デプロイの更新が必要。
  - 注意：`appsscript.json` の `webapp` 設定がデプロイに使われる。アプリ用は executeAs=USER_DEPLOYING / access=ANYONE_ANONYMOUS。
    以前からある「Google アカウントを持つ全員」のデプロイを clasp で更新すると公開範囲が変わるので、そちらはさわらない。

## 守ること（過去にハマったところ）
- HtmlService は `/*` 〜 `*/` を文字列の中でも消す。`<script>` の中に `/*` を書かない（`accept="image/&#42;"` のように書く）。
  - 確認：`awk '/^<script>$/{f=1} f' index.html | grep -c '/\*'` が 0。
- キャッシュのしくみを変えたら `sw.js` の `SHELL` のバージョン名も上げる。
- 一覧は 48 こずつ表示（`grid` / `armMore`）。アイテムの絵（t）は `core_*.json` からぬいてあり、表示するときに元のファイルから読む（`art` / `needThumbs`）。
- ひみつのアイプリは「フレカのアイテム ID ＝ コーデのキー」（例 `AP5-021`）。コーデとアイテムを ID で区別するコードは、この重なりに注意（`docs/decisions.md`）。
- 記録（お気に入り・タグなど）は、アプリの中では項目（`S.items[id]` の name・fav・done・tags・ord・ev・songs・ng・ch・chara）。保存先は2つ：v2＝4シート（`saveCardV2` など、`gas/コード.gs` の「v2」）、v1＝前のシート（`saveItem` は name・tags・fav・done だけなので、見えないタグに変える `legacyEncode`）。新しい項目は両方（`legacyEncode`/`legacyDecode` と GAS の `itemToCardRow_`/`cardRowToItem_`、列がなければ extra_json）に足す（`docs/decisions.md` 2026-12-11）。

## テスト
- `bash tests/run_all.sh`（ぜんぶ）／`bash tests/run_all.sh t73`（1つ）。くわしくは `tests/README.md`。
- 素材（家族の写真・データ）は公開しないので、ドライブ「98_アイプリ / 開発」から `tests/fixtures/` に展開して使う。
- QR 読みとりは jsQR（CDN）、QR を作るのは qrcode-generator（CDN）。テストでは `tests/lib/` の同じものを使う。
- ラベル文字は GAS の `ocrImages`（ドライブの文字認識）。
