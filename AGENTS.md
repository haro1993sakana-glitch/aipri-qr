# AGENTS.md

このリポジトリで作業する AI（Antigravity / Gemini、Codex など）へ。

ルールと手順はすべて **`CLAUDE.md`** にまとめてある。最初に `CLAUDE.md` と `docs/` を読み、そのとおりに進めること。

- 返答・コミットメッセージ・コメントは日本語。
- 要望の回収は `docs/requests.md`。音声の感想・ステータス表（ドライブ「98_アイプリ / 要望」の「アイプリQR 要望・改善ステータス表」）の取りこみは `.claude/skills/feedback-triage/SKILL.md` の手順で。
- 機能を足す・変えるときは、`CLAUDE.md` の「品質サイクル（4役）」を回す（ふだんは4つの見かたで自分で点検する。サブエージェントは大きな改修と、指示があったときだけ）。
- 画面は `src/` を直して `python scripts/build.py`（`index.html`・`gas/index.html` を直接直さない）。
- 公開前に `bash tests/run_all.sh` を流す。
- 合言葉・URL・家族の名前や写真はコミットしない（公開リポジトリ）。
