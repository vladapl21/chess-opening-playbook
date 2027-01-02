PY ?= python3

.PHONY: build test check shots tables4 tactics

# Rebuild both books and the page (needs only python-chess while data/cache covers every position and every line end)
build:
	$(PY) pipeline/build_white.py
	$(PY) pipeline/build_black.py
	$(PY) pipeline/build_course.py
	$(PY) pipeline/plan_lines.py
	$(PY) pipeline/build_endings.py
	$(PY) pipeline/whynot.py
	$(PY) pipeline/assemble.py

# The tactics in the lines (data/tactics.json): the common mistakes on the way down them and what wins. Run it after a
# change to the lines, then build again. Both engines where data/cache has nothing yet; about four minutes from the cache.
tactics:
	$(PY) pipeline/tactics.py

# The exact tables for two pieces against a lone king (33 MB each, not committed). Only a changed step-by-step mate in
# content/endings.py needs them: what the build works out with them is kept in data/cache/end_build_cache.json.
tables4:
	node --max-old-space-size=4096 pipeline/endtables4.mjs

# Browser tests against docs/index.html (needs Playwright + Chromium; the engine test serves the page over local HTTP)
test: build
	$(PY) tests/e2e_white.py
	$(PY) tests/e2e_black.py
	$(PY) tests/e2e_sandbox_switch.py
	$(PY) tests/e2e_course.py
	$(PY) tests/e2e_accounts.py
	$(PY) tests/e2e_engine.py
	$(PY) tests/e2e_versions.py
	$(PY) tests/e2e_shell.py
	$(PY) tests/e2e_onboarding.py
	$(PY) tests/e2e_skills.py
	$(PY) tests/e2e_packs.py
	$(PY) tests/e2e_daily.py
	$(PY) tests/e2e_shop.py
	$(PY) tests/e2e_recap.py
	$(PY) tests/e2e_dash.py
	$(PY) tests/e2e_artifact_sync.py
	$(PY) tests/e2e_library.py
	$(PY) tests/e2e_tour.py
	$(PY) tests/e2e_review.py
	$(PY) tests/e2e_marks.py
	$(PY) tests/e2e_endings.py
	$(PY) tests/e2e_nav.py
	$(PY) tests/e2e_why.py
	$(PY) tests/e2e_pwa.py
	$(PY) tests/e2e_still.py
	$(PY) tests/e2e_train.py
	$(PY) tests/e2e_traingame.py
	$(PY) tests/e2e_tactics.py
	$(PY) tests/e2e_entry.py
	$(PY) tests/e2e_help.py
	$(PY) tests/e2e_board.py
	$(PY) tests/e2e_fit.py
	$(PY) tests/e2e_social.py
	$(PY) tests/e2e_past.py
	$(PY) tests/e2e_lines.py
	node tests/analyze_check.js
	node tests/insight_check.js
	node tests/nudge_check.mjs
	node tests/ideas_check.js
	node tests/cage_check.mjs

# Engine and wording checks: the Black book, and the White book's packs after the first (the London and the English),
# and the counts the README quotes against the built books (lint_counts.py --write puts them right)
check:
	$(PY) pipeline/check_black.py 14
	$(PY) pipeline/check_white.py 14
	$(PY) pipeline/lint_notes.py
	$(PY) pipeline/lint_claims.py
	$(PY) pipeline/lint_counts.py

# Regenerate the README images in docs/img
shots: build
	$(PY) tests/readme_shots.py
