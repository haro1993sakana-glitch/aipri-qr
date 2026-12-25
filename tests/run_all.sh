#!/usr/bin/env bash
# アイプリQR の確認テストをまとめて流す。いくつかを同時に流す（15a：ふつうは4つ。1つずつだと25分かかっていた）。
# 使い方：bash tests/run_all.sh                  （ぜんぶ）
#         bash tests/run_all.sh t73 t74          （えらんだものだけ）
#         AIPRI_JOBS=1 bash tests/run_all.sh     （1つずつ。同時に流すと落ちるか、切りわけたいとき）
# 前もって：tests/fixtures/ に、ドライブ「98_アイプリ/開発/aipri-qr-test-fixtures.zip」を展開しておく（README 参照）
# しくみ：サーバー（8767・8769）は1つずつ立てて、みんなで使う（中身は読むだけ・GAS はページの中のモック・
#         ブラウザはテストごとに別なので、同時に流してもまざらない）。出力はテストごとのファイルにためて、さいごに順に見る。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"
FIX="${AIPRI_FIX:-$HERE/fixtures}"; export AIPRI_FIX="$FIX"
export PYTHONUTF8=1   # Windows でも JSON を UTF-8 で読む
command -v python3 >/dev/null 2>&1 && python3 -c "" 2>/dev/null && PY=python3 || PY=python
JOBS="${AIPRI_JOBS:-4}"; case "$JOBS" in ''|*[!0-9]*) JOBS=4;; esac; [ "$JOBS" -lt 1 ] && JOBS=1
export PYTHONUNBUFFERED=1   # 止めたときも、それまでの出力がログにのこる
# Windows（Git Bash）では pkill が無いので、ポートからサーバーを止める
stop_srv(){ if command -v pkill >/dev/null 2>&1; then pkill -f "serve.py 876[79]" 2>/dev/null; pkill -f "http.server 876[79]" 2>/dev/null; else for p in 8767 8769; do powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id \$_.OwningProcess -Force }" >/dev/null 2>&1; done; fi; }
command -v cygpath >/dev/null 2>&1 && export AIPRI_FIX="$(cygpath -w "$FIX")"
# 15b：画面は src/ から作る。index.html・gas/index.html が src/ と同じでなければ止める（直接直した・ビルドわすれ）
$PY "$ROOT/scripts/build.py" --check || exit 1
# 同じパソコンで、ほかの人（ほかの AI）が流しているときは止める（サーバーを止めてしまうので）
LOCK="${TMPDIR:-/tmp}/aipri_run_all.lock"
mkdir "$LOCK" 2>/dev/null || { echo "ほかで run_all.sh を流しています（終わってから、もう一度）。前に止めたままなら $LOCK を消してください"; exit 1; }
OUT=""; trap 'stop_srv; rmdir "$LOCK" 2>/dev/null; [ -n "$KEEP" ] || { [ -n "$OUT" ] && rm -rf "$OUT"; }' EXIT; KEEP=""
[ -f "$FIX/realrows.json" ] || { echo "tests/fixtures がありません。README のとおりドライブから展開してください"; exit 1; }
cp "$ROOT"/index.html "$ROOT"/sw.js "$ROOT"/version.txt "$ROOT"/manifest.webmanifest "$ROOT"/icon-*.png "$FIX"/
stop_srv; sleep .3
# python -m http.server は待ち行列が5つだけで、同時に流すと接続をことわる。待ち行列の大きい tests/lib/serve.py を使う
(cd "$FIX" && $PY "$HERE/lib/serve.py" 8767 . >/dev/null 2>&1 &) ; (cd "$FIX" && $PY "$HERE/lib/serve.py" 8769 . >/dev/null 2>&1 &); sleep 1
LIST="${*:-t51 t52 t60 t61 t63 t66 t67 t69 t71 t72 t73 t74 t75 t76 t77 t78 t79 t80 t81 t82 t83 t84 t85 t86 t87 t88 t89 t90 t91 t92 t93 t94 t95 t96 t97 t98 t99 t100 t101 t102 t103 t104 t105 t106 t107 t108 t109 t110 t111 t112 t113 t114 t115 t116 t117 t118}"
OUT="$(mktemp -d 2>/dev/null || echo "${TMPDIR:-/tmp}/aipri_run_$$")"; mkdir -p "$OUT"   # テストごとの出力
T0=$SECONDS
export HERE FIX PY OUT
printf '%s\n' $LIST | xargs -n1 -P "$JOBS" sh -c 'cd "$FIX" && timeout 300 $PY "$HERE/$1.py" >"$OUT/$1.log" 2>&1 || echo "（終了コード $?。124＝300秒で止めた）" >>"$OUT/$1.log"; true' _
OK=0; NG=""
for t in $LIST; do
  out="$(cat "$OUT/$t.log" 2>/dev/null)"
  if [ "$t" = t61 ]; then echo "$out" | grep -q "記録を消す" && ok=1 || ok=0   # t61 はわざとエラーを出して、記録の画面を確かめる
  elif echo "$out" | grep -q "Traceback\|Error:" || ! echo "$out" | grep -q "^errors\? \[\]\|^errs \[\]\|errors \[\] \[\]\|errs left \[\]"; then ok=0; else ok=1; fi
  if [ "$ok" = 1 ]; then OK=$((OK+1)); echo "=== $t ○"; else NG="$NG $t"; echo "=== $t ×"; echo "$out" | tail -15; fi
done
DT=$((SECONDS-T0))
[ -n "$NG" ] && KEEP=1 && echo "（だめだったテストのログ：$OUT）"
echo; echo "とおった：$OK　だめ：${NG:-なし}　（${JOBS}つ同時・$((DT/60))分$((DT%60))秒）"
[ -z "$NG" ]
