# アイプリQR — AI（Claude Code・Antigravity など）用メモ

このリポジトリだけで、だれが・どの AI でも続きができるようにしてある。チャットの履歴にたよらない。

## いちばん大事なルール
- **返答は必ず日本語。** 英語で返さない。
- コードの修正をユーザーに渡すときは全文差し替え（部分差し替えにしない）。
- 利用者はアプリを毎日使う家族。**テストを流してから**反映する。
- 公開リポジトリ。合言葉・API の URL・デプロイ ID・家族の名前・写真・ゲームの QR（とくにセーブカード）は**ここに書かない・コミットしない**。
- 画面は **`src/` を直して `python scripts/build.py`**（`index.html`・`gas/index.html` を直接直さない。下の「全体のしくみ」）。

## 作業の始め方（毎回）
1. このファイルと `docs/` を読む（`app_status.md`＝しくみ、`decisions.md`＝決めたことと理由、`user_journey.md`＝家族がゲーセンでどう使うか）。
2. 要望を回収する：`docs/requests.md` の手順で、ドライブ「98_アイプリ / 要望」の新しいメモを読む。
   - あわせて、同じフォルダの Google ドキュメント「アイプリQR 要望・改善ステータス表」（上のメモ欄と、表の右2列＝使う人のチェック・感想）を読む。手順はスキル `.claude/skills/feedback-triage/SKILL.md`（Claude Code では「感想を取りこんで」「ステータス表を見て」で動く。ほかの AI は SKILL.md を読んでそのとおりに）。表は1つだけ・使う人が書いた文は消さない。公開したら、その行を「完了」にしてバージョンを書く。
3. 1回の作業は1テーマ。機能を足す・変えるときは下の「品質サイクル（4役）」を回す。直したら `bash tests/run_all.sh` → 公開（下の「公開のしかた」）→ 要望メモに「なおしました」を書いて「済み」へ。
4. 大事な判断をしたら `docs/decisions.md` に1行足す。画面やデータのしくみを変えたら `docs/app_status.md` も直す。

## 品質サイクル（4役・機能の追加や改修のたびに必ず）
トークンを節約するため、ふだんはサブエージェントを起動しない（2026-12-12 に決めた）。
- **ふだんのタスク**：メイン担当が、下の4役の見かた（チェックリスト）で順に自分で点検する。
  - サブエージェントもスクショ検証も起動しない。
  - Evaluator の見かたは、`tests/tNN.py`（Playwright）の数値チェックで確かめる。
  - 報告には、4役ごとの点検結果を1行ずつ書く。
- **サブエージェントで4役を回すとき**：次のどちらかだけ。
  - 大きな改修（画面の作りや データのしくみを大きく変える・ファイルをまたいで大きく直す）
  - ユーザーが「4役で」「サブエージェントで」と言ったとき
  - そのときは、1人の AI が「作って・自分でOKを出す」をしない。
1. **UI/UX 監督（Designer）**：作る前に、スマホ片手（390×844）での導線・見やすさ・置き場所（画面ごとの＋ボタン・タップしたときのメニュー）を決め、短い設計メモにする。
   - 親指のとどく画面の下半分を優先。タップする所は 44px 以上。文字だけのボタンを増やさない。今ある画面の作り（シート・丸ボタン・チップ）にそろえる。
2. **実装担当（Implementer）**：設計メモどおりに作る。記録は v2（4シート：characters・user_cards・user_qrs・my_coords）の項目で持つ（`S.items[id]` の項目、上の「守ること」）。
3. **魔改造監視官（Architecture Guard）**：作ったあとに差分を読み、次があれば差し戻す。
   - 見えないタグ・文字列のプレフィックス（`順:`・`NG商標:`・`キャラ:` など）で新しいデータを持とうとしている（v1 との変換 `legacyEncode`/`legacyDecode` の中だけはよい）
   - タッチの取りあい：ピンチ・スワイプ・長おし・縦スクロールが同じ指の動きで二重に動く、`passive` のまちがい、2本指になっても長おしのタイマーが残る、`touch-action` のぬけ
   - 今ある処理と同じことをする関数をもう1つ作っている（ピンチ＝`bindPinch`、長おし＝`bindLongPick`/`bindLongReorder`、ごみ箱＝`deleteAdded` など、今あるものを使う）
   - `<script>` の中の `/*`、`index.html` を直接直している（`python scripts/build.py --check`）、`sw.js` の SHELL のあげわすれ
4. **UX 評価者（Evaluator）**：Playwright（chromium・390×844・タッチあり）で実際に操作してスクショをとり、「直感的か・反応がにぶくないか・見切れ／重なりがないか」を見る。だめなら 2 にもどす。確かめたことは `tests/tNN.py` にのこして `run_all.sh` に入れる。
   - 家族の「ゲーセン1プレイの行動タイムライン」（[`docs/user_journey.md`](docs/user_journey.md)）の場面（片手・うしろに人・数秒）をなぞり、その場面で迷わないか・まにあうかも見る（書かれている分だけ）。
- 合格：Guard と Evaluator の見かたで OK（ふだんは自己点検、大きな改修はサブエージェント）、かつ `bash tests/run_all.sh` がぜんぶ ○。
- 完了の報告には、4役それぞれの結果（差し戻した点と、どう直したか）を1〜2行ずつ書く。

## 全体のしくみ
- 画面：このリポジトリの `index.html`（GitHub Pages で公開）。PWA（`manifest.webmanifest`・`sw.js`・アイコン）。
  - 同じ `index.html` を GAS の HtmlService でも動かせる（`IS_GAS` で切りかえ）。
  - **編集は `src/` に対して行い、`python scripts/build.py` でビルドして `index.html` と `gas/index.html` を更新する**（2つとも同じ中身になる。`index.html` を直接直さない。次のビルドで消える）。
    - `src/template.html`（HTML のわく。`<!--@include ファイル-->` の行に中身が入る）・`src/styles.css`（見た目）・`src/js/01-config.js`〜`19-nav-boot.js`（スクリプト。番号の順に1つの `<script>` にならぶので、上のファイルで作ったものを下で使う）。どのファイルに何があるかは、各ファイルの1行目。
    - ビルドは中身を1文字も変えずにつなぐだけ（`python` がなければ `python3`）。`<script>` の中の `/*`、`APP_VER` と `version.txt` のちがい、include のまちがい・入れわすれ、`index.html` を直接直したあと、のどれかがあると止まる（どこを直せばよいか出る）。
    - 1つの `<script>` にならぶので、名前（`const`・`let`・`function`）は全ファイルで共通。同じ名前を2回作らない（`grep -rn "名前" src/js/` でたしかめる）。
    - `function` はどこからでも呼べるが、`const`/`let` と、トップレベルで動く処理（09 の `applyView()`、10 の `bindPinch(document,…)`、`$('x').onclick=…`、19 の起動）はファイルの順に動く。ファイルの番号は入れかえない。ES モジュールや `<script>` 分けにもしない。
    - 新しい js は、番号をつけて `src/js/` に置き（例 `20-xxx.js`。1行目に `// ==== src/js/20-xxx.js：中身 ====`）、`src/template.html` にも `<!--@include js/20-xxx.js-->` の行を番号の順に足す。
- サーバー：Google Apps Script（`gas/` フォルダ、clasp で同期）。
  - アプリからは `doPost` に `{fn, args, key}` を POST。合言葉（スクリプトプロパティ `API_KEY`）で守る。
  - データ（QR・カードの JSON）は Google ドライブ「98_アイプリ / アプリ用データ（さわらないでね）」。`getManifest2` / `getPart` / `buildCore` で配る。
- 合言葉・API の URL・デプロイ ID は、ユーザーのドライブ「98_アイプリ / アイプリQR_接続情報（合言葉・URL）」にある。

## 公開のしかた
1. `src/js/19-nav-boot.js` の `APP_VER` と `version.txt` を同じ新しい値にする（例 `2026-12-07b` → 次は `2026-12-08a`）。アプリは `version.txt` を見て自動で読みこみなおす。
2. `python scripts/build.py`（`src/` から `index.html` と `gas/index.html` を作る。GAS 側も同じ画面になる）。
3. `bash tests/run_all.sh` がぜんぶ ○（最初に `build.py --check` で、ビルドしたままかを確かめる）。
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
  - 確認：`awk '/^<script>$/{f=1} f' index.html | grep -c '/\*'` が 0（`scripts/build.py` も同じことを確かめて、あれば止まる）。
- キャッシュのしくみを変えたら `sw.js` の `SHELL` のバージョン名も上げる。
- 一覧は 48 こずつ表示（`grid` / `armMore`）。アイテムの絵（t）は `core_*.json` からぬいてあり、表示するときに元のファイルから読む（`art` / `needThumbs`）。
- ひみつのアイプリは「フレカのアイテム ID ＝ コーデのキー」（例 `AP5-021`）。コーデとアイテムを ID で区別するコードは、この重なりに注意（`docs/decisions.md`）。
- 記録（お気に入り・タグなど）は、アプリの中では項目（`S.items[id]` の name・fav・done・tags・ord・ev・songs・ng・ch・chara）。保存先は2つ：v2＝4シート（`saveCardV2` など、`gas/コード.gs` の「v2」）、v1＝前のシート（`saveItem` は name・tags・fav・done だけなので、見えないタグに変える `legacyEncode`）。新しい項目は両方（`legacyEncode`/`legacyDecode` と GAS の `itemToCardRow_`/`cardRowToItem_`、列がなければ extra_json）に足す（`docs/decisions.md` 2026-12-11）。

## テスト
- `bash tests/run_all.sh`（ぜんぶ・4つ同時で4分くらい）／`bash tests/run_all.sh t73`（1つ）／`AIPRI_JOBS=1`（1つずつ）。くわしくは `tests/README.md`。
- 正常なら必ずぜんぶ ○（落ちたままのテストを置いておかない）。テストは時間で待たず、終わるまで待つ（同時に流すとおそくなるため）。
- 素材（家族の写真・データ）は公開しないので、ドライブ「98_アイプリ / 開発」から `tests/fixtures/` に展開して使う。
- QR 読みとりは jsQR（CDN）、QR を作るのは qrcode-generator（CDN）。テストでは `tests/lib/` の同じものを使う。
- ラベルの文字認識（GAS の `ocrImages`）は 16a で画面から外した（どのQRかは自分でえらぶ）。GAS の関数は残してある。
