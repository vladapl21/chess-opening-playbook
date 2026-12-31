"""Why not the obvious move, and Train as a game.

The ideas (app/whynot.js, pipeline/whynot.py): every move of either book that leaves a capture alone has its question
and its answer in a line or two, in plain words; the Queen's Gambit Accepted's knight that comes out while the pawn can
be taken says the pawn can wait; the card shows in a lesson, on Train's tree, with a move shown first, and in a drill
only after the move is played; a move played from memory at the first try finds its idea once (the count, the points,
the badge), a move slipped on or shown does not; the word on a right move is its name and its reason; the capture
itself, tried in a drill, gets the same reason in the coach's word.

Train's game (app/train.js): the run of right moves through a session and what ends it, a branch's stars, the end of a
session with what it was worth, the records kept (the longest run, the sessions, the perfect ones) and their points,
an opening's crest, the shelf over the openings and the badges. Then two copies merged, a phone, and Help. Over local
HTTP, the website's own page."""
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
  Prog.d.lvl = 99; Prog.d.wn = {}; delete Prog.d.tg; Prog.save(); Badges.queue = []; return [ch, ids.length]; })()"""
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

    # ---- every idea of both books has its words: a question, one to three lines, plain, the same for every node of a position
    R = pg.evaluate("""(() => { const out = {}; for (const s of ['w', 'b']){ useSide(s); const rows = [], by = {};
      for (let i = 0; i < N.length; i++){ const nd = N[i]; if (!nd.wn || nd.w !== ME || nd.p == null) continue; const w = whyNot(i), k = Wn.key(i);
        const t = w ? w.q + ' | ' + w.lines.join(' | ') : null; if (by[k] === undefined){ by[k] = t; rows.push([k, t, nd.wn.g, nd.wn.k, w ? w.lines.length : 0]); } else if (by[k] !== t) rows.push([k, 'DIFFERS', 0, '', 0]); }
      out[s] = rows; } useSide('w'); return out; })()""")
    for s in 'wb':
        rows = R[s]; assert len(rows) > 250, (s, len(rows))
        assert all(r[1] and r[1] != 'DIFFERS' and 1 <= r[4] <= 3 for r in rows), [r for r in rows if not r[1] or r[1] == 'DIFFERS' or not 1 <= r[4] <= 3][:3]
        bad = [r for r in rows if notation(r[1]) or re.search(r'engine|tempo|\bcp\b|centipawn|undefined|null|NaN', r[1])]; assert not bad, bad[:3]
        assert all(re.match(r'Why not take (back|the (other )?(pawn|knight|bishop|rook|queen)( instead)?|with the (pawn|knight|bishop|rook|queen|king))\?', r[1]) for r in rows), [r[1] for r in rows if not r[1].startswith('Why not take')][:3]
        worse = [r for r in rows if r[2] >= 9 and 'mate' not in r[1]]; good = [r for r in rows if r[2] < 9 and 'mate' not in r[1]]
        assert all(re.search(r'costs|blunder|mistake|a little worse|has mate|mate', r[1]) for r in worse), [r[1] for r in worse if not re.search(r'costs|blunder|mistake|a little worse|mate', r[1])][:3]
        assert all(re.search(r'fine too|at least as good', r[1]) for r in good), [r[1] for r in good][:3]
        print(s, len(rows), 'ideas:', len(worse), 'where taking is worse,', len(good), 'where it is as good')
    # the build's own keys and the page's are the same thing: a node's entry is found by its position and its move
    assert pg.evaluate("(() => { const i = N.findIndex(x => x.wn); return Wn.key(i) === Wn.hash(N[N[i].p].f + ' ' + (N[i].w ? 'w' : 'b') + ' ' + N[i].u); })()")

    # ---- the knight that comes out while the pawn can be taken (the Queen's Gambit Accepted): it can wait
    qi = pg.evaluate(QGA); assert qi > 0, 'the Queen\'s Gambit Accepted has the knight before the pawn'
    w = pg.evaluate(f"whyNot({qi})"); print('the knight before the pawn:', w['q'], w['lines'])
    assert w['q'] == 'Why not take the pawn?' and 'fine too' in w['lines'][0] and w['lines'][1].startswith('It can wait') and 'next move' in w['lines'][1], w
    # in the lesson, on the move's card: the card, not yet found
    lid = pg.evaluate(f"(linesByNode.get({qi}) || []).find(id => DATA.drillAllSet.has(id))"); pg.evaluate(f"openLine('{lid}', LINES['{lid}'].n.indexOf({qi}))"); pg.wait_for_timeout(500)
    card = pg.inner_text('.mcard .wn'); assert 'Why not take the pawn?' in card and 'It can wait' in card and 'Play it from memory to find it' in card and pg.locator('.mcard .wn.got').count() == 0, card
    pg.screenshot(path=out + 'i_lesson.png')
    # on the move before it (the other side's) and on a move with no idea there is none
    pg.evaluate(f"openLine('{lid}', LINES['{lid}'].n.indexOf({qi}) - 1)"); pg.wait_for_timeout(300); assert pg.locator('.mcard .wn').count() == 0
    # on Train's tree, with the book's move
    pg.evaluate(f"Train.openAt('w', N[{qi}].p)"); pg.wait_for_timeout(500)
    assert 'Why not take the pawn?' in pg.inner_text('.trnmine .wn') and re.search(r'\d+\s*/\s*\d+', pg.inner_text('.trnfh .wnmeter')), pg.inner_text('.trnmine')
    pg.screenshot(path=out + 'i_tree.png')

    # ---- a drill from memory: nothing of the idea before the move; after it, the card, found once, with the count and the points
    n_all = pg.evaluate("Wn.count()[1]"); xp0 = pg.evaluate("Level.xp()"); assert pg.evaluate("Wn.count()[0]") == 0 and n_all > 300, n_all
    pg.evaluate(f"startDrillLine('{lid}')"); pg.wait_for_function(FREE, timeout=9000)
    while pg.evaluate("LINES[S.drill.id].n[S.drill.i + 1]") != qi:
        assert pg.locator('.dpanel .wn').count() == 0 or pg.evaluate("S.drill.wn && S.drill.wn.i") != qi; move(pg)
        pg.wait_for_function(FREE, timeout=9000)
    assert pg.locator('.dpanel .wn').count() == 0 or 'Why not take the pawn' not in pg.inner_text('.dpanel'), 'nothing of the idea before the move is played'
    move(pg); pg.wait_for_timeout(150)
    card = pg.inner_text('.dpanel .wn'); print('in the drill:', card.replace('\n', ' | '))
    assert pg.locator('.dpanel .wn.fresh.got').count() == 1 and 'Idea found' in card and f'1 of {n_all}' in card and 'It can wait' in card, card
    assert pg.evaluate("Object.keys(Prog.d.wn).length") == 1 and pg.evaluate("Level.xp()") - xp0 == pg.evaluate("XP.idea") == 3, 'kept, and worth its points'
    assert pg.evaluate("Sound.last") == 'tick' or pg.evaluate("Sound.n") > 0
    pg.screenshot(path=out + 'i_found.png')
    pg.wait_for_function(FREE, timeout=9000); assert pg.locator('.dpanel .wn').count() == 1, 'it stays through the reply'
    move(pg); pg.wait_for_timeout(150); assert pg.locator('.dpanel .wn.fresh').count() == 0, 'and goes with the next move of yours'
    # the word on a right move: its name and, where there is one, its reason
    fb = pg.evaluate("(() => { const f = document.querySelector('.feedback .mfeed'); return [f.querySelector('b').innerText, (f.querySelector('.mwhy') || {}).innerText || '']; })()"); print('the word on a right move:', fb)
    assert fb[0] and not notation(' '.join(fb))
    # again: the same move is no new idea; the lesson's card says Found
    pg.evaluate(f"startDrillLine('{lid}')"); pg.wait_for_function(FREE, timeout=9000)
    while pg.evaluate("LINES[S.drill.id].n[S.drill.i + 1]") != qi: move(pg); pg.wait_for_function(FREE, timeout=9000)
    move(pg); pg.wait_for_timeout(150)
    assert pg.locator('.dpanel .wn.got').count() == 1 and pg.locator('.dpanel .wn.fresh').count() == 0 and 'Idea found' not in pg.inner_text('.dpanel .wn') and pg.evaluate("Object.keys(Prog.d.wn).length") == 1
    pg.evaluate(f"openLine('{lid}', LINES['{lid}'].n.indexOf({qi}))"); pg.wait_for_timeout(400); assert 'Found' in pg.inner_text('.mcard .wn') and pg.locator('.mcard .wn.got').count() == 1
    # a move slipped on first is not found: the capture itself is tried, and the coach's word gives the same reason
    pg.evaluate("Prog.d.wn = {}; Prog.save()")
    pg.evaluate(f"startDrillLine('{lid}')"); pg.wait_for_function(FREE, timeout=9000)
    while pg.evaluate("LINES[S.drill.id].n[S.drill.i + 1]") != qi: move(pg); pg.wait_for_function(FREE, timeout=9000)
    pg.evaluate("tryMove('f1', 'c4')")
    try: pg.wait_for_function("document.querySelector('.wycard') && /It can wait/.test(document.querySelector('.wycard').innerText)", timeout=9000); word = True
    except Exception: word = False
    wy = pg.inner_text('.wycard'); print('the capture tried:', wy.replace('\n', ' | ')[:260]); assert word, ('the coach says why the capture can wait', wy)
    assert pg.locator('.dpanel .wn').count() == 0, 'the coach is speaking: no second card'
    move(pg); pg.wait_for_timeout(150)
    assert pg.locator('.dpanel .wn').count() == 1 and pg.locator('.dpanel .wn.fresh').count() == 0 and pg.evaluate("Object.keys(Prog.d.wn).length") == 0, 'the card, but not found: it was not played at the first try'
    # played along, the idea comes with the move (the arrow is showing it anyway), and finds nothing
    pg.evaluate(f"startGuided('{lid}')"); pg.wait_for_timeout(900)
    for _ in range(40):
        if pg.evaluate("LINES[S.drill.id].n[S.drill.i + 1]") == qi and pg.evaluate("!S.drill.busy"): break
        if pg.evaluate("!S.drill.busy && S.drill.state === 'play'"): move(pg)
        pg.wait_for_timeout(120)
    assert 'Why not take the pawn?' in pg.inner_text('.gcoach .wn'), pg.inner_text('.gcoach')
    move(pg); pg.wait_for_timeout(200); assert pg.evaluate("Object.keys(Prog.d.wn).length") == 0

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
    T = pg.evaluate("({best: S.trs.best, st: S.trs.st, perfect: !!S.trs.perfect, found: S.trs.found, tg: Prog.d.tg, ids: [...new Set(S.trs.ids)].length})"); print('the session:', T)
    assert T['tg']['n'] == 1 and T['tg']['c'] == T['best'] >= 10 and not T['tg'].get('p') and not T['perfect'], T
    end = pg.inner_text('.trnsum'); print('its end:', end.replace('\n', ' | ')[:300])
    stars = sum(T['st'].values()); assert f"{stars}" in pg.inner_text('.trnstats') and f"/ {T['ids'] * 3}" in pg.inner_text('.trnstats') and 'stars' in end and 'in a row' in end and f"{T['best']}" in end, end
    assert pg.locator('.trnlist .trnstars').count() == T['ids'] and pg.evaluate("document.querySelector('.trnlist li.bad .trnstars').querySelectorAll('i.on').length") == first[2]
    assert ('idea' in end) == bool(T['found']), (T['found'], end)
    pg.screenshot(path=out + 'i_end.png')
    # the end looked at again is the same end: nothing is counted twice
    pg.evaluate("render()"); pg.wait_for_timeout(200); assert pg.evaluate("Prog.d.tg.n") == 1
    # a perfect session: every branch clean at the first go; counted, worth its points, said so
    xp1 = pg.evaluate("Level.xp()"); w0 = pg.evaluate("Object.keys(Prog.d.wn || {}).length")
    pg.click('#trDone'); pg.wait_for_timeout(400); pg.evaluate(START); pg.wait_for_function(FREE, timeout=9000)
    k, seen = session(pg); T = pg.evaluate("({perfect: !!S.trs.perfect, tg: Prog.d.tg, best: S.trs.best})"); print('a clean session:', T, 'moves', k)
    assert T['perfect'] and T['tg']['p'] == 1 and T['tg']['n'] == 2 and T['tg']['c'] >= T['best'] and all(x[2] == 3 for x in seen), (T, seen)
    assert 'Perfect session' in pg.inner_text('.trnsum h4') and pg.locator('.trnsum.perfect').count() == 1
    gain = pg.evaluate("Level.xp()") - xp1; print('points for it:', gain); assert gain >= pg.evaluate("XP.perfect") == 10
    # a move shown first is no part of the run, earns no stars and finds no idea
    pg.evaluate("(() => { const id = bookLines('w').find(x => x.ch === 'qgacc').id; delete Prog.d.lines[id]; })()")
    pg.evaluate(f"Train.openAt('w', N[{qi}].p)"); pg.wait_for_timeout(400); pg.click('#trTest'); pg.wait_for_function(FREE, timeout=9000)
    assert pg.evaluate("[...S.drill.teach].length") > 0 and pg.evaluate("S.drill.taught !== null && S.drill.taught !== undefined"), 'new lines: the first move is shown'
    assert 'Why not take the pawn?' in pg.inner_text('.trnteach .wn'), ('a move shown comes with its idea', pg.inner_text('.trnteach'))
    w1 = pg.evaluate("Object.keys(Prog.d.wn || {}).length"); move(pg); pg.wait_for_timeout(150)
    assert pg.evaluate("S.trs.combo || 0") == 0 and pg.evaluate("Object.keys(Prog.d.wn || {}).length") == w1, 'shown: not found, not counted'
    pg.evaluate("Train.leave()"); pg.wait_for_timeout(300)

    # ---- an opening's crest: by the share of its lines that are solid
    tiers = pg.evaluate("[[0, 8], [1, 8], [2, 8], [4, 8], [6, 8], [7, 8], [8, 8], [0, 0]].map(([s, n]) => { const t = {n, solid: s}, T = Train.tier(t), x = Train.toNext(t); return [T ? T[1] : '', x ? x[0] + ' ' + x[1] : '']; })")
    print('crests:', tiers); assert tiers == [['', '2 Bronze'], ['', '1 Bronze'], ['bronze', '2 Silver'], ['silver', '3 Gold'], ['silver', '1 Gold'], ['gold', '1 Mastered'], ['master', ''], ['', '']], tiers
    # Train's page: the shelf over the openings counts what there is; every opening has its crest and its ideas
    pg.evaluate("S.tr = null; go('drill')"); pg.wait_for_timeout(600)
    shelf = pg.evaluate("[...document.querySelectorAll('.trnshelf .trnsh')].map(e => e.innerText.replace(/\\s+/g, ' ').trim())"); print('the shelf:', shelf)
    f, n = pg.evaluate("Wn.count()"); tg = pg.evaluate("Prog.d.tg")
    assert len(shelf) == 4 and shelf[0].startswith(f'{f}/ {n}') and 'ideas found' in shelf[0] and shelf[1].startswith(str(tg['c'])) and shelf[2].startswith(str(tg['p'])) and 'crest' in shelf[3], shelf
    rows = pg.evaluate("[...document.querySelectorAll('.trnrow')].map(r => [!!r.querySelector('.trncrest'), (r.querySelector('.trntier') || {}).innerText || '', (r.querySelector('.wnmeter') || {}).innerText || '', r.querySelector('.trnsay').innerText])")
    assert len(rows) >= 10 and all(r[0] and r[3] for r in rows) and any('ideas' in r[2] for r in rows), rows[:3]
    assert all((r[1] in ('', 'Bronze', 'Silver', 'Gold', 'Mastered')) for r in rows)
    # a crest is what the row's own numbers say
    assert pg.evaluate("[...document.querySelectorAll('.trnrow')].every(r => { const m = r.querySelector('.trnsay').innerText, s = +((m.match(/(\\d+) solid/) || [])[1] || 0), n = (m.match(/\\d+/g) || []).reduce((a, x) => a + +x, 0), T = Train.tier({n, solid: s}); return ((r.querySelector('.trntier') || {}).innerText || '') === (T ? T[2] : ''); })"), 'the crest and the row agree'
    pg.screenshot(path=out + 'i_train.png', full_page=True)
    # the badges: the first idea, the run
    st = pg.evaluate("(() => { const x = badgeStats(); return [x.ideas, x.tcombo, x.tperf, x.tgold, x.tmast]; })()"); print('badge counts [ideas, run, perfect, gold, mastered]:', st)
    assert st[0] == pg.evaluate("Object.keys(Prog.d.wn || {}).length") and st[1] == tg['c'] and st[2] == tg['p']
    pg.evaluate("Badges.check && Badges.check()"); have = pg.evaluate("Object.keys(Prog.d.badges || {})"); assert ('tc10' in have) == (tg['c'] >= 10) and 'tp1' in have and (('id1' in have) == (st[0] >= 1)), have
    assert pg.evaluate("BADGES.filter(B => B.group === 'Train').length") == 10 and pg.evaluate("new Set(BADGES.map(B => B.id)).size === BADGES.length")

    # ---- two copies merged: an idea found on either is found, at the earlier time; the higher of each record
    m = pg.evaluate("mergeProg({lines: {}, puz: {}, updated: 2, wn: {a: 5, b: 9}, tg: {c: 4, n: 9, p: 0, at: 7}}, {lines: {}, puz: {}, updated: 1, wn: {a: 3, c: 8}, tg: {c: 12, n: 2, p: 3, at: 5}})")
    assert m['wn'] == {'a': 3, 'b': 9, 'c': 8} and m['tg'] == {'c': 12, 'n': 9, 'p': 3, 'at': 7}, m
    assert pg.evaluate("[wnXP({wn: {a: 1, b: 2}}), tgXP({tg: {p: 2}}), wnXP({}), tgXP({})]") == [6, 20, 0, 0]

    # ---- Help has both questions
    pg.evaluate("Help.open()"); pg.wait_for_timeout(300); help_ = pg.inner_text('#helpPanel'); assert 'What is an idea?' in help_ and 'the flame, the stars and the crest' in help_; pg.evaluate("Help.close()")
    ctx.close()

    # ---- a phone: the idea in a drill is under the board and the page has not moved; Train's page has no sideways scroll
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2); ctx.add_init_script('window.__paths = true'); pg = ctx.new_page(); hook(pg)
    pg.goto(URL); pg.wait_for_function("typeof S !== 'undefined' && document.getElementById('view').children.length > 0"); pg.wait_for_timeout(500)
    pg.evaluate(SEED); pg.reload(); pg.wait_for_function("typeof S !== 'undefined' && document.getElementById('view').children.length > 0"); pg.wait_for_timeout(500); pg.evaluate("Coach.hush && Coach.hush()")
    qi = pg.evaluate(QGA); lid = pg.evaluate(f"(linesByNode.get({qi}) || []).find(id => DATA.drillAllSet.has(id))")
    pg.evaluate(f"startDrillLine('{lid}')"); pg.wait_for_function(FREE, timeout=9000)
    while pg.evaluate("LINES[S.drill.id].n[S.drill.i + 1]") != qi: move(pg); pg.wait_for_function(FREE, timeout=9000)
    y0 = pg.evaluate("[pageY(), document.getElementById('db').getBoundingClientRect().top]"); move(pg); pg.wait_for_timeout(500)
    y1 = pg.evaluate("[pageY(), document.getElementById('db').getBoundingClientRect().top]"); assert y0 == y1, ('the page stays where it is', y0, y1)
    box = pg.evaluate("(() => { const r = document.querySelector('.dpanel .wn').getBoundingClientRect(), b = document.getElementById('db').getBoundingClientRect(); return [r.top >= b.bottom, r.left >= 0, r.right <= innerWidth, Math.round(r.top), innerHeight]; })()")
    assert box[0] and box[1] and box[2] and box[3] < box[4], ('under the board, inside the screen, its top in sight', box)
    pg.screenshot(path=out + 'i_phone.png')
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
print('IDEAS OK')
