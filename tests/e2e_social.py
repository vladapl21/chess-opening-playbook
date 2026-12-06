"""The ratings and the Social tab (app/rating.js).

The opening rating starts at 1000 and is worked out from the line records: clean lines move it up, a slip (a line back
to its first box) and lines left past their review move it down. The ending rating is a performance over the endings
played. Each is on its own page (Train, Endings) with the change since yesterday and the best so far, and a snapshot a
day goes with the progress. The Social tab is a leaderboard of both: you, the bots (marked; a small step a day, the
same on every device, never under 100) and, on the website, the players signed in (tests/e2e_accounts.py has those).
The rating badges, the merge of two copies' snapshots, and a phone."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []
site = Site(); URL = site.start()


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


try:
  with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 860}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL + '#train'); pg.wait_for_timeout(1400); pg.evaluate("Coach.hush && Coach.hush()")

    # ---- the opening rating: 1000 to start, up with clean lines, down with a slip and with lines left past their review
    r0 = pg.evaluate("Rating.now()"); assert r0 == {'o': 1000, 'e': 1000}, r0
    up = pg.evaluate("(() => { const ids = DRILLABLE.slice(0, 10); for (const id of ids) Prog.record(id, true); Prog.save(); return [Rating.now().o, ids]; })()")
    assert up[0] > 1000, up
    twice = pg.evaluate("(() => { const id = DRILLABLE[0], r = Prog.rec(id); r.due = Date.now() - 1; Prog.record(id, true); Prog.save(); return Rating.now().o; })()")
    assert twice > up[0], ('a line clean twice running is known better than once', twice, up[0])
    slip = pg.evaluate("(() => { const id = DRILLABLE[1]; Prog.record(id, false); Prog.save(); return Rating.now().o; })()")
    assert slip < twice, ('a slip sends the line back and the rating down', slip, twice)
    late = pg.evaluate("(() => { const now = Date.now(); return [Rating.opening(now), Rating.opening(now + 40 * 864e5)]; })()")
    assert late[1] < late[0], ('lines left past their review fade', late)
    # the snapshot of today goes with the progress, a moment after the record changes
    pg.wait_for_timeout(1700)
    snap = pg.evaluate("[Prog.d.rt && Prog.d.rt.o && Prog.d.rt.o[dayKey(0)] && Prog.d.rt.o[dayKey(0)][0], Rating.now().o]"); assert snap[0] == snap[1], snap
    # the change since yesterday: a snapshot from the day before
    pg.evaluate("(() => { Prog.d.rt.o[dayKey(-1)] = [1000, Date.now() - 864e5]; Prog.save(); })()"); pg.wait_for_timeout(300)
    pg.evaluate("Train.render()"); pg.wait_for_timeout(200)
    card = pg.inner_text('.trnpage > .rcard'); print('the card on Train:', card.replace('\n', ' | '))
    assert f"{pg.evaluate('Rating.fmt(Rating.now().o)')}" in card and ('▲' in card or '▼' in card) and 'today' in card and 'Best' in card and pg.locator('.trnpage > .rcard .rspark').count() == 1
    pg.screenshot(path=out + 's_train_card.png')

    # ---- the ending rating: a performance over the endings played; up with a hard one won, down with one that got away
    e = pg.evaluate("""(() => { const d = Prog.d.end = Prog.d.end || {}; d.p = d.p || {}; d.u = d.u || {};
      const hard = EGD.items.find(i => i.r >= 1900), easy = EGD.items.find(i => i.r <= 900);
      d.p[hard.id] = [1, 1, Date.now(), 3]; Prog.save(); const a = Rating.now().e;
      d.p[easy.id] = [2, 0, Date.now(), 0]; Prog.save(); return [a, Rating.now().e]; })()""")
    print('ending rating:', e); assert e[0] > 1000 and e[1] < e[0], e

    # ---- the Social tab: everyone on one board, best first; you marked; bots and coaches marked as such
    pg.click('.tabs [data-view="social"]'); pg.wait_for_timeout(600)
    assert pg.evaluate("[S.view, location.hash]") == ['social', '#social']
    rows = pg.evaluate("[...document.querySelectorAll('.socrow')].map(r => [r.querySelector('.sname b').innerText, +r.querySelector('.srat').innerText.replace(/,/g, ''), (r.querySelector('.sname .chip') || {}).innerText || '', r.classList.contains('me')])")
    print('the board:', rows[:4], '…', len(rows))
    assert len(rows) == 1 + pg.evaluate('LEAD_BOTS.length') and all(rows[i][1] >= rows[i + 1][1] for i in range(len(rows) - 1)), 'best first'
    me = [r for r in rows if r[3]]; assert len(me) == 1 and me[0][1] == pg.evaluate('Rating.now().o') and me[0][2] == 'You', me
    assert all(r[2] in ('Bot', 'Coach') for r in rows if not r[3]), 'every one that is not you is marked'
    assert {r[0] for r in rows if r[2] == 'Coach'} == {'Pip the knight', 'Rocco the rook', 'Dot the pawn'}
    pos = pg.inner_text('.socpos'); assert f"#{[r[3] for r in rows].index(True) + 1}" in pos and f'of {len(rows)}' in pos, pos
    pg.screenshot(path=out + 's_social.png', full_page=True)
    pg.click('[data-socb="lbe"]'); pg.wait_for_timeout(300)
    assert 'ending rating' in pg.inner_text('.socme').lower() and pg.evaluate("Lead.board") == 'e'
    # the bots: a small step a day, the same on every device, never under 100
    walk = pg.evaluate("(() => { const b = LEAD_BOTS.find(x => x[0] === 'blunder'), d = Lead.day(); const xs = []; for (let k = 0; k <= d + 400; k++) xs.push(Lead.bot(b, 'o', k)); return [Lead.bot(b, 'o', d) === Lead.bot(b, 'o', d), Math.min(...xs), Math.max(...xs.slice(1).map((x, i) => Math.abs(x - xs[i])))]; })()")
    print('a bot over four hundred days:', walk); assert walk[0] and walk[1] >= 100 and walk[2] <= 20, walk

    # ---- the rating badges: earned from the best rating, kept once earned
    pg.evaluate("(() => { Prog.d.rt.o[dayKey(-2)] = [1450, Date.now() - 2 * 864e5]; Prog.save(); })()"); pg.wait_for_timeout(400)
    assert pg.evaluate("!!Prog.d.badges.ro12 && !!Prog.d.badges.ro14 && !Prog.d.badges.ro16"), pg.evaluate("Object.keys(Prog.d.badges)")

    # ---- two copies of the record: each day's snapshot, the newer copy of it
    got = pg.evaluate("""(() => { const a = {rt: {o: {'2026-12-01': [1100, 5], '2026-12-02': [1150, 9]}, e: {}}}, b = {rt: {o: {'2026-12-02': [1120, 7], '2026-12-03': [1180, 8]}, e: {'2026-12-03': [990, 8]}}};
      const o = mergeProg(a, b); return [o.rt.o, o.rt.e]; })()""")
    assert got == [{'2026-12-01': [1100, 5], '2026-12-02': [1150, 9], '2026-12-03': [1180, 8]}, {'2026-12-03': [990, 8]}], got

    # ---- a phone: the bar of seven tabs, nothing sideways, the names whole
    ph = b.new_context(viewport={'width': 320, 'height': 700}, is_mobile=True, has_touch=True, color_scheme='dark'); q = ph.new_page(); hook(q)
    q.goto(URL + '#social'); q.wait_for_timeout(1200)
    tabs = q.evaluate("[...document.querySelectorAll('.tabs button')].filter(b => b.offsetParent).map(b => [Math.round(b.getBoundingClientRect().width), b.querySelector('.tl').scrollWidth <= b.querySelector('.tl').clientWidth + 1])")
    print('seven tabs at 320:', tabs); assert len(tabs) == 7 and all(w >= 40 and fits for w, fits in tabs), tabs
    assert q.evaluate('document.documentElement.scrollWidth') <= 320
    q.screenshot(path=out + 's_social_phone.png', full_page=True)
    ph.close()
    print('errors', errors); assert not errors, errors
    b.close()
finally:
    site.stop()
print('social checks passed')
