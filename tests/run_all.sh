#!/usr/bin/env bash
# アイプリQR の確認テストをまとめて流す。
# 使い方：bash tests/run_all.sh            （ぜんぶ）
#         bash tests/run_all.sh t73 t74    （えらんだものだけ）
# 前もって：tests/fixtures/ に、ドライブ「98_アイプリ/開発/aipri-qr-test-fixtures.zip」を展開しておく（README 参照）
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"
FIX="${AIPRI_FIX:-$HERE/fixtures}"; export AIPRI_FIX="$FIX"
export PYTHONUTF8=1   # Windows でも JSON を UTF-8 で読む
command -v python3 >/dev/null 2>&1 && python3 -c "" 2>/dev/null && PY=python3 || PY=python
# Windows（Git Bash）では pkill が無いので、ポートからサーバーを止める
stop_srv(){ if command -v pkill >/dev/null 2>&1; then pkill -f "http.server 876[79]" 2>/dev/null; else for p in 8767 8769; do powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id \$_.OwningProcess -Force }" >/dev/null 2>&1; done; fi; }
command -v cygpath >/dev/null 2>&1 && export AIPRI_FIX="$(cygpath -w "$FIX")"
[ -f "$FIX/realrows.json" ] || { echo "tests/fixtures がありません。README のとおりドライブから展開してください"; exit 1; }
cp "$ROOT"/index.html "$ROOT"/sw.js "$ROOT"/version.txt "$ROOT"/manifest.webmanifest "$ROOT"/icon-*.png "$FIX"/
stop_srv; sleep .3
(cd "$FIX" && $PY -m http.server 8767 >/dev/null 2>&1 &) ; (cd "$FIX" && $PY -m http.server 8769 >/dev/null 2>&1 &); sleep 1
LIST="${*:-t51 t52 t60 t61 t63 t66 t67 t69 t71 t72 t73 t74 t75 t76 t77 t78 t79 t80 t81 t82 t83 t84 t85 t86 t87 t88 t89 t90 t91}"
OK=0; NG=""
for t in $LIST; do
  out="$(cd "$FIX" && timeout 300 $PY "$HERE/$t.py" 2>&1)"
  if [ "$t" = t61 ]; then echo "$out" | grep -q "記録を消す" && ok=1 || ok=0   # t61 はわざとエラーを出して、記録の画面を確かめる
  elif echo "$out" | grep -q "Traceback\|Error:" || ! echo "$out" | grep -q "^errors\? \[\]\|^errs \[\]\|errors \[\] \[\]\|errs left \[\]"; then ok=0; else ok=1; fi
  if [ "$ok" = 1 ]; then OK=$((OK+1)); echo "=== $t ○"; else NG="$NG $t"; echo "=== $t ×"; echo "$out" | tail -15; fi
done
stop_srv
echo; echo "とおった：$OK　だめ：${NG:-なし}"
[ -z "$NG" ]
