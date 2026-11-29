# アイプリQR — Claude Code 用メモ

## いちばん大事なルール
- **返答は必ず日本語。** 英語で返さない。
- コードの修正をユーザーに渡すときは全文差し替え（部分差し替えにしない）。
- 利用者はアプリを毎日使う家族。動作確認してから反映する。

## 全体のしくみ
- 画面：このリポジトリの `index.html`（GitHub Pages で公開）。PWA（`manifest.webmanifest`・`sw.js`・アイコン）。
  - 同じ `index.html` を GAS の HtmlService でも動かせる（`IS_GAS` で切りかえ）。
- サーバー：Google Apps Script（`gas/` フォルダ、clasp で同期）。
  - アプリからは `doPost` に `{fn, args, key}` を POST。合言葉（スクリプトプロパティ `API_KEY`）で守る。
  - データ（QR・カードの JSON）は Google ドライブ。`getManifest2` / `getPart` / `buildCore` で配る。
- 合言葉・API の URL・デプロイ ID は **このリポジトリに書かない**（公開リポジトリのため）。
  - ユーザーのドライブ「98_アイプリ / アイプリQR_接続情報（合言葉・URL）」にある。

## GAS（clasp）の使い方
- はじめて：`npm i -g @google/clasp` → `clasp login` → https://script.google.com/home/usersettings で「Google Apps Script API」をオン → `clasp pull`
- `gas/index.html` は自動では作られない。GAS に反映するときは、ルートの `index.html` を `gas/index.html` にコピーしてから `clasp push`。
  - GAS 側のファイル名は `コード.gs` と `index.html`（`Code.gs` という別ファイルを作らないこと。関数が二重になる）。
- `clasp push` だけでは公開中のアプリは変わらない。デプロイの更新が必要：
  - アプリ用（アクセス「全員」）のデプロイ ID を接続情報ファイルで確認し、`clasp deploy -i <ID> -d "説明"`。
  - 注意：`appsscript.json` の `webapp` 設定がデプロイに使われる。アプリ用は executeAs=USER_DEPLOYING / access=ANYONE_ANONYMOUS。
    以前からある「Google アカウントを持つ全員」のデプロイを clasp で更新すると公開範囲が変わるので、そちらはさわらない。

## 守ること（過去にハマったところ）
- HtmlService は `/*` 〜 `*/` を文字列の中でも消す。`<script>` の中に `/*` を書かない（`accept="image/&#42;"` のように書く）。
  - 確認：`awk '/^<script>$/{f=1} f' index.html | grep -c '/\*'` が 0。
- 画面の更新は、Service Worker が古い画面をすぐ出してうしろで入れかえる。反映は「2回目に開いたとき」。
  - 画面やキャッシュのしくみを大きく変えたら `sw.js` の `SHELL` のバージョン名を上げる。
- 一覧は 48 こずつ表示（`grid` / `armMore`）。アイテムの絵（t）は `core_*.json` からぬいてあり、表示するときに元のファイルから読む（`art` / `needThumbs`）。

## 動作確認
- `node --check` で構文、playwright（chromium）でモックを使って画面を確認。
- QR 読みとりは jsQR（CDN）。ラベル文字は GAS の `ocrImages`（ドライブの文字認識）。
