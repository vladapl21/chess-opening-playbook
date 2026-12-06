"""The ratings and the Social tab (app/rating.js).

Both ratings are performance ratings that start from a few draws against 1000. The opening rating counts every line
played from memory as up to three games against that line's own rating (clean wins, a slip loses, a line past its
review fades): a new player is rated after ten lines, the first games move it a long way and later ones less. The
ending rating is a performance over the endings played. Each is on its own page (Train, Endings) with the change since
yesterday and the best so far, and a snapshot a day goes with the progress (the opening rating's from RT_O_FROM on).
The Social tab is the board and, beside it, you: everyone best first with no tags but You, the coaches with their
pictures in their rows, your place, the next badge every hundred points, the players either side; one click on the
switch changes the board, and a table that can't be read is not read again and again. The rating badges, the merge of
two copies' snapshots, and a phone."""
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

    # ---- the opening rating: rated after ten lines
    r0 = pg.evaluate("[Rating.now(), Rating.rated('o'), Rating.rated('e')]"); assert r0 == [{'o': 1000, 'e': 1000, 'n': 0}, False, True], r0
    card = pg.inner_text('.trnpage > .rcard'); print('before ten lines:', card.replace('\n', ' | ')); assert 'Rated after 10 lines' in card and '0 of 10' in card
    nine = pg.evaluate("(() => { for (const id of DRILLABLE.slice(0, 9)) Prog.record(id, true); Prog.save(); return [Rating.now().n, Rating.rated('o')]; })()"); assert nine == [9, False], nine
    ten = pg.evaluate("(() => { Prog.record(DRILLABLE[9], true); Prog.save(); return [Rating.now().n, Rating.rated('o'), Rating.now().o]; })()")
    print('after ten clean lines:', ten); assert ten[0] == 10 and ten[1] and ten[2] > 1100, ten
    # a slip early moves it a long way; the same slip after many more lines moves it less
    d1 = pg.evaluate("(() => { const a = Rating.now().o; Prog.record(DRILLABLE[10], false); Prog.save(); return a - Rating.now().o; })()")
    d2 = pg.evaluate("(() => { for (const id of DRILLABLE.slice(11, 81)) Prog.record(id, Math.random() < .85); Prog.save(); const a = Rating.now().o; Prog.record(DRILLABLE[81], false); Prog.save(); return a - Rating.now().o; })()")
    print('a slip at eleven lines and at eighty:', d1, d2); assert d1 > 0 and d2 >= 0 and d1 > 2 * d2, (d1, d2)
    twice = pg.evaluate("(() => { const id = DRILLABLE[0], a = Rating.now().o, r = Prog.rec(id); r.due = Date.now() - 1; Prog.record(id, true); Prog.save(); return [a, Rating.now().o]; })()")
    assert twice[1] >= twice[0], ('a line clean again: a game more won', twice)
    late = pg.evaluate("(() => { const now = Date.now(); return [Rating.opening(now), Rating.opening(now + 40 * 864e5)]; })()")
    assert late[1] < late[0], ('lines left past their review fade', late)
    hard = pg.evaluate("(() => { const ids = BOOKS.w.drillable.map(id => [Rating.diff('w', id), id]).sort((a, b) => a[0] - b[0]); return [ids[0][0], ids[ids.length - 1][0]]; })()")
    print("the lines' own ratings, easiest and hardest:", hard); assert 800 <= hard[0] < hard[1] <= 2200, hard
    # the snapshot of today goes with the progress, a moment after the record changes; snapshots of the old kind don't count
    pg.wait_for_timeout(1700)
    snap = pg.evaluate("[Prog.d.rt && Prog.d.rt.o && Prog.d.rt.o[dayKey(0)] && Prog.d.rt.o[dayKey(0)][0], Rating.now().o]"); assert snap[0] == snap[1], snap
    old = pg.evaluate("(() => { Prog.d.rt.o['2026-11-20'] = [2900, Date.now() - 20 * 864e5]; Prog.save(); return Rating.best('o'); })()")
    assert old < 2900, ('a snapshot from before the opening rating was a rating of games is not read', old)
    pg.evaluate("(() => { Rating.FROM = dayKey(-3); Prog.d.rt.o[dayKey(-1)] = [1000, Date.now() - 864e5]; Prog.save(); })()"); pg.wait_for_timeout(300)      # (as if the rating of games began three days ago)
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

    # ---- the Social tab: the board and, beside it, you
    pg.click('.tabs [data-view="social"]'); pg.wait_for_timeout(600)
    assert pg.evaluate("[S.view, location.hash]") == ['social', '#social']
    rows = pg.evaluate("[...document.querySelectorAll('.socrow')].map(r => [r.querySelector('.sname b').innerText, +r.querySelector('.srat').innerText.replace(/,/g, ''), (r.querySelector('.sname .chip') || {}).innerText || '', r.classList.contains('me')])")
    print('the board:', rows[:4], '…', len(rows))
    assert len(rows) == 1 + pg.evaluate('LEAD_BOTS.length') and all(rows[i][1] >= rows[i + 1][1] for i in range(len(rows) - 1)), 'best first'
    me = [r for r in rows if r[3]]; assert len(me) == 1 and me[0][1] == pg.evaluate('Rating.now().o') and me[0][2] == 'You', me
    assert all(r[2] == '' for r in rows if not r[3]), 'no tags but You'
    # the coaches: their names and their pictures in their own rows (a class of the floating coach's once threw them out)
    co = pg.evaluate("""[...document.querySelectorAll('.socrow')].filter(r => r.querySelector('.sav.cch')).map(r => { const a = r.querySelector('.sav').getBoundingClientRect(), rr = r.getBoundingClientRect(), n = r.querySelector('.sname b');
      return [n.innerText, n.getBoundingClientRect().width > 40, a.left >= rr.left && a.right <= rr.right && a.top >= rr.top - 1 && a.bottom <= rr.bottom + 1, getComputedStyle(r.querySelector('.sav')).position]; })""")
    print('the coaches:', co); assert sorted(c[0] for c in co) == ['Dot the pawn', 'Pip the knight', 'Rocco the rook'] and all(c[1] and c[2] and c[3] == 'static' for c in co), co
    side = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), m = R(document.querySelector('.socmain')), s = R(document.querySelector('.socside'));
      return {beside: s.left >= m.right, pos: document.querySelector('.socpos').innerText.replace(/\\s+/g, ' '), next: (document.querySelector('.socnext') || {}).innerText, near: [...document.querySelectorAll('.socnear li')].map(l => l.innerText.replace(/\\s+/g, ' ')), climb: !!document.querySelector('.socclimb .btn')}; })()""")
    print('beside the board:', side)
    you = [r[3] for r in rows].index(True)
    assert side['beside'] and f'#{you + 1}' in side['pos'] and f'of {len(rows)}' in side['pos'] and side['next'] and 'to go' in side['next'] and side['near'] and side['climb'], side
    assert all(('ahead' in x or 'behind' in x) for x in side['near']), side['near']
    pg.screenshot(path=out + 's_social.png', full_page=True)
    # one click changes the board
    pg.click('[data-socb="lbe"]'); pg.wait_for_timeout(300)
    assert 'ending rating' in pg.inner_text('.socme').lower() and pg.evaluate("Lead.board") == 'e'
    pg.click('[data-socb="lbo"]'); pg.wait_for_timeout(300); assert pg.evaluate("Lead.board") == 'o'
    # a leaderboard table that can't be read (not made yet): read once, not again and again, and the board drawn once
    n = pg.evaluate("""(async () => { const sb = Cloud.sb, user = Cloud.user, draw = window.renderSocial; let reads = 0, draws = 0;
      Cloud.sb = {from: () => ({select: () => ({order: () => ({limit: async () => { reads++; return {error: {message: 'relation "leaderboard" does not exist'}}; }})})})}; Cloud.user = {id: 'u-test'};
      window.renderSocial = function(){ draws++; return draw.apply(this, arguments); }; Lead.rows = null; Lead.at = 0; Lead.err = '';
      renderSocial(); await new Promise(r => setTimeout(r, 2500)); const out = [reads, draws];
      window.renderSocial = draw; Cloud.sb = sb; Cloud.user = user; Lead.rows = null; Lead.at = 0; Lead.err = ''; return out; })()""")
    print('a table that cannot be read: reads, draws', n); assert n[0] == 1 and n[1] <= 2, n
    # the rivals: a small step a day, the same on every device, never under 100
    walk = pg.evaluate("(() => { const b = LEAD_BOTS.find(x => x[0] === 'blunder'), d = Lead.day(); const xs = []; for (let k = 0; k <= d + 400; k++) xs.push(Lead.bot(b, 'o', k)); return [Lead.bot(b, 'o', d) === Lead.bot(b, 'o', d), Math.min(...xs), Math.max(...xs.slice(1).map((x, i) => Math.abs(x - xs[i])))]; })()")
    print('a rival over four hundred days:', walk); assert walk[0] and walk[1] >= 100 and walk[2] <= 20, walk
    # one column under 981px: you first
    pg.set_viewport_size({'width': 900, 'height': 860}); pg.wait_for_timeout(300)
    one = pg.evaluate("(() => { const R = e => e.getBoundingClientRect(); return R(document.querySelector('.socme')).bottom <= R(document.querySelector('.soclist')).top; })()"); assert one, 'one column: you over the board'
    pg.set_viewport_size({'width': 1280, 'height': 860}); pg.wait_for_timeout(300)

    # ---- the rating badges: one every hundred from 1,100, earned from the best rating, kept once earned; a long ladder folds
    ids = pg.evaluate("BADGES.filter(B => /^r[oe]\\d+$/.test(B.id)).map(B => B.id)"); assert len(ids) == 30 and ids[0] == 'ro11' and ids[14] == 'ro25' and ids[15] == 're11', ids
    pg.evaluate(f"(() => {{ Prog.d.rt.o[dayKey(-2)] = [Math.max(1450, Rating.now().o), Date.now() - 2 * 864e5]; Prog.save(); }})()"); pg.wait_for_timeout(400)
    got = pg.evaluate("[!!Prog.d.badges.ro11, !!Prog.d.badges.ro12, !!Prog.d.badges.ro13, !!Prog.d.badges.ro14]"); assert all(got), (got, pg.evaluate("Object.keys(Prog.d.badges)"))
    prof = pg.evaluate("(() => { const d = document.createElement('div'); d.innerHTML = profileHTML(); const g = [...d.querySelectorAll('.bdgs > div:not(.bhd)')].find(x => x.querySelector('.bgh').innerText === 'Opening rating'); return [g.querySelectorAll(':scope > .bgrid > li').length, (g.querySelector('.bmore summary') || {}).innerText]; })()")
    print('the opening ladder in the profile:', prof); assert prof[0] < 15 and prof[1] and 'more' in prof[1], prof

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
    assert 'Rated after 10 lines' in q.inner_text('.socme'), 'a new player: how many lines to go, first'
    q.screenshot(path=out + 's_social_phone.png', full_page=True)
    ph.close()
    print('errors', errors); assert not errors, errors
    b.close()
finally:
    site.stop()
print('social checks passed')
