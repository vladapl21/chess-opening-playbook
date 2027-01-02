"""Train as a game, and what is no longer on the page.

Train's game (app/train.js): the run of right moves through a session and what ends it, a branch's stars, the end of a
session with what it was worth, the records kept (the longest run, the sessions, the perfect ones) and their points,
an opening's crest, the shelf over the openings and the badges. Then two copies merged, a phone, and Help.

The ideas are gone (a count of moves that leave a capture alone, with a card beside each, was sent back as off the point
for training): no card in a lesson, on Train's tree, with a move shown or in a drill, no count, no points, no badge.
Two things stay: the word on a right move is its name and its reason, and the capture itself, tried in a drill, gets
its reason in the coach's word. Over local HTTP, the website's own page."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []
site = Site(docs=True); URL = site.start()


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def notation(text):
    bad = [m for m in re.findall(r'\b[a-h][1-8]\b', text) if m not in ('f7', 'f2')]
    return bad + re.findall(r'\b[KQRBN]x?[a-h][1-8]\b|\bO-O\b', text)


FREE = "S.drill && !S.drill.busy && !S.drill.intro && S.drill.state === 'play'"
# the Queen's Gambit added beside the e-pawn, and lines known in the Italian so a session there is played from memory
SEED = """(() => { const now = Date.now(), D = 864e5;
  if (packOf('whiteQG') !== 'qg') setPack('whiteQG', 'qg');
  const ch = BOOKS.w.chapters[0].id, ids = bookLines('w').filter(x => x.ch === ch).map(x => x.id);
  ids.forEach((id, k) => Prog.d.lines[id] = {box: 1 + (k % 2), seen: 3, clean: 3, last: now - 2 * D, due: now - 1, g: [100, 100, 100], v: VER[id] || 1});
  Prog.d.lvl = 99; delete Prog.d.tg; Prog.save(); Badges.queue = []; return [ch, ids.length]; })()"""
QGA = "N.findIndex(x => x.u === 'g1f3' && x.wn && x.wn.t === 'f1c4' && x.wn.g < 9 && N[x.p].u === 'e7e6')"


def move(pg, wrong=False):
    pg.wait_for_function(FREE, timeout=9000)
    if wrong:
        bad = pg.evaluate("(() => { const ex = expectedMove()[0]; return legalFor().find(u => u !== ex && u.slice(0, 2) !== ex.slice(0, 2)); })()")
        pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(600); return bad
    u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(60); return u


def session(pg, slips=(), cap=3000):
    """Play Train's session to its end from memory; slips: the counts of own moves at which a wrong move is tried first."""
    k = 0; seen = []
    for _ in range(cap):
        st = pg.evaluate("(() => { const D = S.drill, T = S.trs; if (!T) return 'none'; if (Train.done()) return 'end'; if (!D) return 'wait'; if (D.state === 'done') return 'branch'; return D.busy || D.intro ? 'wait' : 'move'; })()")
        if st in ('none', 'end'): return k, seen
        if st == 'wait': pg.wait_for_timeout(40); continue
        if st == 'branch':
            seen.append(pg.evaluate("[S.drill.mistakes, S.drill.tn, S.drill.stars, document.querySelectorAll('.donebox .trnstars i.on').length, document.querySelectorAll('.donebox .trnstars').length]"))
            pg.evaluate("document.getElementById('trNext').click()"); pg.wait_for_timeout(80); continue
        if k in slips: move(pg, True)
        move(pg); k += 1
    raise AssertionError('the session did not end')


try:
  with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); ctx.add_init_script('window.__paths = true'); pg = ctx.new_page(); hook(pg)
    pg.goto(URL); pg.wait_for_function("typeof S !== 'undefined' && document.getElementById('view').children.length > 0"); pg.wait_for_timeout(600)
    ch0, n0 = pg.evaluate(SEED); pg.reload(); pg.wait_for_function("typeof S !== 'undefined' && document.getElementById('view').children.length > 0"); pg.wait_for_timeout(500); pg.evaluate("Coach.hush && Coach.hush()")

    # ---- the ideas are gone: no card, no count, no points, no badge, nothing in Help
    qi = pg.evaluate(QGA); assert qi > 0, 'the Queen\'s Gambit Accepted has the knight before the pawn'
    lid = pg.evaluate(f"(linesByNode.get({qi}) || []).find(id => DATA.drillAllSet.has(id))"); pg.evaluate(f"openLine('{lid}', LINES['{lid}'].n.indexOf({qi}))"); pg.wait_for_timeout(500)
    gone = "[document.querySelectorAll('.wn, .wnmeter, .wnq').length, /Why not take|Idea found|ideas? found/i.test(document.getElementById('view').innerText)]"
    assert pg.evaluate(gone) == [0, False], 'a lesson\'s move card'
    pg.evaluate(f"Train.openAt('w', N[{qi}].p)"); pg.wait_for_timeout(500); assert pg.evaluate(gone) == [0, False], 'Train\'s tree'
    assert pg.evaluate("[typeof Wn, typeof wnXP, 'idea' in XP, BADGES.some(B => /^id\\d/.test(B.id)), KNOWN.has('wn')]") == ['undefined', 'undefined', False, False, False]
    # a record made while ideas were counted is kept as it is and counts for nothing
    assert pg.evaluate("(() => { const a = Level.xp(); Prog.d.wn = {x: 1, y: 2}; const b = Level.xp(); delete Prog.d.wn; return a === b; })()"), 'no points for an old record of ideas'
    assert pg.evaluate("mergeProg({lines: {}, puz: {}, updated: 2, wn: {a: 5}}, {lines: {}, puz: {}, updated: 1}).wn").get('a') == 5, 'and it is not thrown away'
    # ---- a drill from memory: the word on a right move is its name and, where there is one, its reason
    pg.evaluate(f"startDrillLine('{lid}')"); pg.wait_for_function(FREE, timeout=9000)
    while pg.evaluate("LINES[S.drill.id].n[S.drill.i + 1]") != qi: move(pg); pg.wait_for_function(FREE, timeout=9000)
    move(pg); pg.wait_for_timeout(150); assert pg.evaluate(gone) == [0, False], 'a drill, after the move'
    pg.wait_for_function(FREE, timeout=9000); move(pg); pg.wait_for_timeout(150)
    fb = pg.evaluate("(() => { const f = document.querySelector('.feedback .mfeed'); return [f.querySelector('b').innerText, (f.querySelector('.mwhy') || {}).innerText || '']; })()"); print('the word on a right move:', fb)
    assert fb[0] and not notation(' '.join(fb))
    # the capture itself is tried: the coach's word says why it can wait
    pg.evaluate(f"startDrillLine('{lid}')"); pg.wait_for_function(FREE, timeout=9000)
    while pg.evaluate("LINES[S.drill.id].n[S.drill.i + 1]") != qi: move(pg); pg.wait_for_function(FREE, timeout=9000)
    pg.evaluate("tryMove('f1', 'c4')")
    try: pg.wait_for_function("document.querySelector('.wycard') && /It can wait/.test(document.querySelector('.wycard').innerText)", timeout=9000); word = True
    except Exception: word = False
    wy = pg.inner_text('.wycard'); print('the capture tried:', wy.replace('\n', ' | ')[:260]); assert word, ('the coach says why the capture can wait', wy)
    move(pg); pg.wait_for_timeout(150); assert pg.evaluate(gone) == [0, False]
    pg.evaluate("S.drill = S.drillState = null; go('drill')"); pg.wait_for_timeout(300)

    # ---- Train's game. A session in the Italian, from memory: the run shows from three and counts on through the branches
    START = f"""(() => {{ useSide('w'); const ids = bookLines('w').filter(x => x.ch === '{ch0}').map(x => x.id).sort((a, b) => LINES[b].n.length - LINES[a].n.length || (a < b ? -1 : 1)).slice(0, 4);
      Train.start({{s: 'w', spot: Train.meet(ids), ids, from: 'home', title: 'The four longest'}}); return ids; }})()"""
    ids4 = pg.evaluate(START); print('a session over:', ids4); pg.wait_for_function(FREE, timeout=9000)
    assert pg.evaluate("[...S.drill.teach].length") == 0, 'nothing to show: the lines are known'
    assert pg.locator('.trncombo').count() == 0
    move(pg); move(pg); assert pg.locator('.trncombo').count() == 0, 'not yet at two'
    move(pg); pg.wait_for_timeout(120); assert pg.inner_text('.trnhead .trncombo').strip() == '3' and pg.evaluate("S.trs.combo") == 3
    # a slip puts it out (the chip falls away), and it starts again from nought
    move(pg, True); assert pg.evaluate("[S.trs.combo, S.trs.best]") == [0, 3] and pg.locator('.trnhead .trncombo:not(.lost)').count() == 0
    pg.screenshot(path=out + 'i_slip.png')
    k, seen = session(pg); print('branches as they ended [slips, shown, stars, stars lit, star rows]:', seen)
    first = seen[0]; assert first[0] == 1 and first[2] in (1, 2) and first[3] == first[2] and first[4] == 1, ('a branch with a slip: one or two stars', first)
    assert all(x[2] == 3 and x[3] == 3 for x in seen[1:]), ('the clean ones: three', seen)
    T = pg.evaluate("({best: S.trs.best, st: S.trs.st, perfect: !!S.trs.perfect, tg: Prog.d.tg, ids: [...new Set(S.trs.ids)].length})"); print('the session:', T)
    assert T['tg']['n'] == 1 and T['tg']['c'] == T['best'] >= 10 and not T['tg'].get('p') and not T['perfect'], T
    end = pg.inner_text('.trnsum'); print('its end:', end.replace('\n', ' | ')[:300])
    stars = sum(T['st'].values()); assert f"{stars}" in pg.inner_text('.trnstats') and f"/ {T['ids'] * 3}" in pg.inner_text('.trnstats') and 'stars' in end and 'in a row' in end and f"{T['best']}" in end, end
    assert pg.locator('.trnlist .trnstars').count() == T['ids'] and pg.evaluate("document.querySelector('.trnlist li.bad .trnstars').querySelectorAll('i.on').length") == first[2]
    assert 'idea' not in end.lower(), end
    pg.screenshot(path=out + 'i_end.png')
    # the end looked at again is the same end: nothing is counted twice
    pg.evaluate("render()"); pg.wait_for_timeout(200); assert pg.evaluate("Prog.d.tg.n") == 1
    # a perfect session: every branch clean at the first go; counted, worth its points, said so
    xp1 = pg.evaluate("Level.xp()")
    pg.click('#trDone'); pg.wait_for_timeout(400); pg.evaluate(START); pg.wait_for_function(FREE, timeout=9000)
    k, seen = session(pg); T = pg.evaluate("({perfect: !!S.trs.perfect, tg: Prog.d.tg, best: S.trs.best})"); print('a clean session:', T, 'moves', k)
    assert T['perfect'] and T['tg']['p'] == 1 and T['tg']['n'] == 2 and T['tg']['c'] >= T['best'] and all(x[2] == 3 for x in seen), (T, seen)
    assert 'Perfect session' in pg.inner_text('.trnsum h4') and pg.locator('.trnsum.perfect').count() == 1
    gain = pg.evaluate("Level.xp()") - xp1; print('points for it:', gain); assert gain >= pg.evaluate("XP.perfect") == 10
    # a move shown first is no part of the run and earns no stars
    pg.evaluate("(() => { const id = bookLines('w').find(x => x.ch === 'qgacc').id; delete Prog.d.lines[id]; })()")
    pg.evaluate(f"Train.openAt('w', N[{qi}].p)"); pg.wait_for_timeout(400); pg.click('#trTest'); pg.wait_for_function(FREE, timeout=9000)
    assert pg.evaluate("[...S.drill.teach].length") > 0 and pg.evaluate("S.drill.taught !== null && S.drill.taught !== undefined"), 'new lines: the first move is shown'
    assert pg.evaluate(gone) == [0, False], 'a move shown'
    move(pg); pg.wait_for_timeout(150)
    assert pg.evaluate("S.trs.combo || 0") == 0, 'shown: not counted'
    pg.evaluate("Train.leave()"); pg.wait_for_timeout(300)

    # ---- an opening's crest: by the share of its lines that are solid
    tiers = pg.evaluate("[[0, 8], [1, 8], [2, 8], [4, 8], [6, 8], [7, 8], [8, 8], [0, 0]].map(([s, n]) => { const t = {n, solid: s}, T = Train.tier(t), x = Train.toNext(t); return [T ? T[1] : '', x ? x[0] + ' ' + x[1] : '']; })")
    print('crests:', tiers); assert tiers == [['', '2 Bronze'], ['', '1 Bronze'], ['bronze', '2 Silver'], ['silver', '3 Gold'], ['silver', '1 Gold'], ['gold', '1 Mastered'], ['master', ''], ['', '']], tiers
    # Train's page: the shelf over the openings counts what there is; every opening has its crest
    pg.evaluate("S.tr = null; go('drill')"); pg.wait_for_timeout(600)
    shelf = pg.evaluate("[...document.querySelectorAll('.trnshelf .trnsh')].map(e => e.innerText.replace(/\\s+/g, ' ').trim())"); print('the shelf:', shelf)
    tg = pg.evaluate("Prog.d.tg")
    assert len(shelf) == 3 and shelf[0].startswith(str(tg['c'])) and shelf[1].startswith(str(tg['p'])) and 'crest' in shelf[2], shelf
    rows = pg.evaluate("[...document.querySelectorAll('.trnrow')].map(r => [!!r.querySelector('.trncrest'), (r.querySelector('.trntier') || {}).innerText || '', '', r.querySelector('.trnsay').innerText])")
    assert len(rows) >= 10 and all(r[0] and r[3] for r in rows), rows[:3]
    assert all((r[1] in ('', 'Bronze', 'Silver', 'Gold', 'Mastered')) for r in rows)
    # a crest is what the row's own numbers say
    assert pg.evaluate("[...document.querySelectorAll('.trnrow')].every(r => { const m = r.querySelector('.trnsay').innerText, s = +((m.match(/(\\d+) solid/) || [])[1] || 0), n = (m.match(/\\d+/g) || []).reduce((a, x) => a + +x, 0), T = Train.tier({n, solid: s}); return ((r.querySelector('.trntier') || {}).innerText || '') === (T ? T[2] : ''); })"), 'the crest and the row agree'
    pg.screenshot(path=out + 'i_train.png', full_page=True)
    # the badges: the run, the perfect sessions
    st = pg.evaluate("(() => { const x = badgeStats(); return [x.tcombo, x.tperf, x.tgold, x.tmast]; })()"); print('badge counts [run, perfect, gold, mastered]:', st)
    assert st[0] == tg['c'] and st[1] == tg['p']
    pg.evaluate("Badges.check && Badges.check()"); have = pg.evaluate("Object.keys(Prog.d.badges || {})"); assert ('tc10' in have) == (tg['c'] >= 10) and 'tp1' in have, have
    assert pg.evaluate("BADGES.filter(B => B.group === 'Train').length") == 7 and pg.evaluate("new Set(BADGES.map(B => B.id)).size === BADGES.length")

    # ---- two copies merged: the higher of each record
    m = pg.evaluate("mergeProg({lines: {}, puz: {}, updated: 2, tg: {c: 4, n: 9, p: 0, at: 7}}, {lines: {}, puz: {}, updated: 1, tg: {c: 12, n: 2, p: 3, at: 5}})")
    assert m['tg'] == {'c': 12, 'n': 9, 'p': 3, 'at': 7}, m
    assert pg.evaluate("[tgXP({tg: {p: 2}}), tgXP({})]") == [20, 0]

    # ---- Help has Train's question and none about ideas
    pg.evaluate("Help.open()"); pg.wait_for_timeout(300); help_ = pg.inner_text('#helpPanel'); assert 'What is an idea?' not in help_ and 'the flame, the stars and the crest' in help_; pg.evaluate("Help.close()")
    ctx.close()

    # ---- a phone: Train's page has no sideways scroll
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2); ctx.add_init_script('window.__paths = true'); pg = ctx.new_page(); hook(pg)
    pg.goto(URL); pg.wait_for_function("typeof S !== 'undefined' && document.getElementById('view').children.length > 0"); pg.wait_for_timeout(500)
    pg.evaluate(SEED); pg.reload(); pg.wait_for_function("typeof S !== 'undefined' && document.getElementById('view').children.length > 0"); pg.wait_for_timeout(500); pg.evaluate("Coach.hush && Coach.hush()")
    pg.evaluate("Train.leave ? (S.drill = S.drillState = null, go('drill')) : go('drill')"); pg.wait_for_timeout(600)
    wide = pg.evaluate("[...document.querySelectorAll('#view *')].filter(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'visible' && getComputedStyle(e).overflowX !== 'hidden').map(e => e.className).slice(0, 4)")
    assert pg.evaluate("document.querySelector('.app').scrollWidth <= innerWidth") and not wide, wide
    over = pg.evaluate("[...document.querySelectorAll('.trnrow, .trnsh')].filter(e => { const r = e.getBoundingClientRect(); return r.right > innerWidth + .5 || r.left < -.5; }).length"); assert over == 0
    pg.screenshot(path=out + 'i_phone_train.png')
    ctx.close(); b.close()
finally:
    site.stop() if hasattr(site, 'stop') else None

bad = [e for e in errors if 'ERR_' not in e]
print('errors', bad)
assert not bad
print('TRAIN GAME OK')
