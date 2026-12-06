"""Train, the tab that was Drill: its page (today's five, the spots picked for you, your openings with how well each is
known), an opening opened a spot at a time, and a session over the branches from a spot, explained first (Learn) or
from memory, with a slipped branch coming round again and the end saying how each went. Over local HTTP, the website's
own page."""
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


# a slip in three Two Knights lines (the move after the knight comes out), some lines due, some solid, in White's book;
# one slip in Black's
SEED = """(() => { const now = Date.now(), D = 864e5;
  const two = withBook('w', () => Object.values(LINES).filter(l => /knight/i.test(l.lesson) && DRILLABLE.includes(l.id)).slice(0, 3).map(l => l.id));
  withBook('w', () => { for (const id of two){ const l = LINES[id], i = l.n.findIndex((x, k) => k > 6 && N[x].w === 1); Prog.d.lines[id] = {box: 0, seen: 3, clean: 1, last: now - D, sl: {[i]: 2}, due: now - 1, v: VER[id] || 1}; } });
  BOOKS.w.drillable.slice(40, 52).forEach((id, k) => Prog.d.lines[id] = Prog.d.lines[id] || {box: 3 + (k % 3), seen: 4, clean: 4, last: now - 3 * D, due: now + 5 * D, v: VER[id] || 1});
  BOOKS.w.drillable.slice(52, 58).forEach(id => Prog.d.lines[id] = Prog.d.lines[id] || {box: 1, seen: 1, clean: 1, last: now - 2 * D, due: now - 1, v: VER[id] || 1});
  Prog.d.lvl = 99; Prog.save(); Badges.queue = []; return two; })()"""
STATE = "({s: S.drill && S.drill.state, busy: S.drill && S.drill.busy, g: S.drill && S.drill.guided, k: S.trs && S.trs.k, n: S.trs && S.trs.ids.length, done: Train.done(), tr: !!(S.drill && S.drill.tr)})"


def play_session(pg, slip_at=None, cap=600):
    """Play a session to its end: watch and from memory, a wrong move once in the from-memory run of branch slip_at."""
    slipped = False
    for _ in range(cap):
        st = pg.evaluate(STATE)
        if st['done']: return slipped
        assert st['tr'], ('the session holds', st)
        if st['s'] == 'done': pg.evaluate("document.getElementById('trNext').click()"); pg.wait_for_timeout(350); continue
        if st['busy']: pg.wait_for_timeout(120); continue
        if not st['g'] and st['k'] == slip_at and not slipped:
            bad = pg.evaluate("(() => { const ex = expectedMove()[0]; return legalFor().find(u => u !== ex && u.slice(0, 2) !== ex.slice(0, 2)); })()")
            pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(700); slipped = True; continue
        u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(220)
    raise AssertionError('the session did not end')


try:
  with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL + '#course'); pg.wait_for_timeout(1200); pg.evaluate("Coach.hush && Coach.hush()")
    two = pg.evaluate(SEED); print('slipped in:', two)
    pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(700); pg.evaluate("Coach.hush && Coach.hush()")

    # ---- the page: the tab is Train, today's five, the spots for you, your openings; no list of lines to pick from
    assert pg.inner_text('.tabs [aria-selected="true"]').split('\n')[0].strip() == 'Train'
    assert pg.locator('.today').count() == 1 and pg.locator('.dmore, .mch, [data-drill], #smart').count() == 0 and pg.locator('#view .board').count() == 0, 'no board and no line picker'
    cards = pg.evaluate("[...document.querySelectorAll('.trncard')].map(c => [c.className.match(/k-(\\w+)/)[1], c.innerText.replace(/\\s+/g, ' ')])"); print('for you:', cards)
    kinds = [c[0] for c in cards]
    assert 1 <= len(cards) <= 3 and kinds[0] == 'slip' and 'due' in kinds and len(set(c[1] for c in cards)) == len(cards), cards
    assert 'slips on' in cards[0][1] and 'Learn ·' in cards[0][1] and re.search(r'\d+ branch(es)?', cards[0][1]), cards[0]
    due = next(c for c in cards if c[0] == 'due'); assert 'lines due' in due[1] and 'From memory' in due[1], due
    books = pg.evaluate("[...document.querySelectorAll('.trnbook')].map(e => [e.dataset.bk, e.querySelectorAll('.trnrow').length])"); print('your openings:', books)
    assert [x[0] for x in books] == ['w', 'b'] and all(x[1] > 3 for x in books), 'White first, then Black'
    # the numbers in a row are counted and add up to its lines
    row = pg.evaluate("(() => { const r = document.querySelector('.trnrow[data-trch=\"w:italian\"]'), [s, ch] = ['w', 'italian']; return [r.querySelector('.trnsay').innerText, bookLines(s).filter(x => x.ch === ch).length]; })()")
    assert sum(int(n) for n in re.findall(r'(\d+) ', row[0])) == row[1] and 'due' in pg.inner_text('.trnrow[data-trch="w:italian"]'), row
    assert not notation(pg.inner_text('#view')), notation(pg.inner_text('#view'))
    # every card says how long it takes, from its branches' moves and how well they are known
    times = pg.evaluate("[...document.querySelectorAll('.trncard .trntime')].map(e => e.innerText)"); print('times:', times)
    assert len(times) == len(cards) and all(re.match(r'(about \d+ min|under a minute)$', t) for t in times), times
    sec = pg.evaluate("(() => { const c = Train.cards[0]; return [Train.secs(c.ids, 'learn', c.spot), Train.secs(c.ids, 'recall', c.spot)]; })()")
    assert sec[0] > sec[1] > 0, ('learning a branch takes longer than playing it from memory', sec)
    # the openings that need training most are marked, with the reason that weighs most
    hot = pg.evaluate("[...document.querySelectorAll('.trnrow.hot')].map(r => [r.dataset.trch, r.querySelector('.trnhot').innerText])"); print('marked:', hot)
    W = pg.evaluate("Train.weak().all.slice(0, 2).map(o => o.s + ':' + o.ch)")
    assert 1 <= len(hot) <= 2 and [h[0] for h in hot] == [x for x in W if x in [h[0] for h in hot]] and all(h[1].lower().startswith('train this') for h in hot), (hot, W)
    # the opening rating, at the top of the page
    assert pg.locator('.trnpage > .rcard').count() == 1 and 'opening rating' in pg.inner_text('.trnpage > .rcard').lower()
    pg.screenshot(path=out + 't_home.png', full_page=True)

    # ---- a card: the session it names, from Train's page and back to it
    pg.evaluate("Coach.hush && Coach.hush()"); pg.click('.trncard.k-slip'); pg.wait_for_timeout(700)
    c1 = pg.evaluate("[S.trs.from, S.trs.mode, Train.through(S.trs.spot).length >= S.trs.ids.length, S.trs.ids.some(id => " + str(two).replace("'", '"') + ".includes(id))]")
    assert c1 == ['home', 'learn', True, True], ('a slip card: learn the branches the slips are in', c1)
    pg.click('#trLeave'); pg.wait_for_timeout(400); assert pg.locator('.trnpage').count() == 1

    # ---- an opening opened: its first spot, its address, the lines from here, their replies by how often they come
    pg.click('.trnrow[data-trch="w:italian"]'); pg.wait_for_timeout(500)
    st = pg.evaluate("[S.view, !S.drill, S.tr.s, S.tr.ch, S.tr.at === CHAPTERS.italian.roots[0], location.hash]"); print('the tree:', st)
    assert st[:5] == ['drill', True, 'w', 'italian', True] and st[5].startswith('#train.w.e2e4.e7e5'), st
    n = pg.evaluate("Train.through(S.tr.at).length"); assert f'{n} lines from here' in pg.inner_text('.trnfrom'), (n, pg.inner_text('.trnfrom'))
    mine = pg.evaluate("(() => { const m = Train.mine(S.tr.at); return [N[m].l, document.querySelector('.trnmine').innerText, [...document.querySelectorAll('#trb svg .arr.g')].length]; })()")
    assert mine[0] in mine[1] and len(mine[1].split('\n')) >= 2 and mine[2] == 1, ('your book\'s move here, its reason, the green arrow', mine)
    reps = pg.evaluate("[...document.querySelectorAll('.trnrep')].map(r => [+r.dataset.trgo, N[+r.dataset.trgo].q || 0])")
    assert len(reps) >= 3 and all(reps[i][1] >= reps[i + 1][1] for i in range(len(reps) - 1)), ('the likeliest reply first', reps)
    # the pointer on a reply draws it on the board in blue
    pg.hover('.trnrep'); pg.wait_for_timeout(200); assert pg.locator('#trb svg .arr.b').count() == 1; pg.mouse.move(5, 5); pg.wait_for_timeout(200)
    assert pg.locator('#trb svg .arr.b').count() == 0
    # a reply: one spot deeper (your move again), the way it came listed, and back up
    pg.click('.trnrep'); pg.wait_for_timeout(400)
    d1 = pg.evaluate("[S.tr.at, myTurnAt(S.tr.at), document.querySelectorAll('.trnway .trow').length, location.hash]"); print('a spot deeper:', d1)
    assert d1[1] is True and d1[2] == 3 and d1[3].count('.') == st[5].count('.') + 2, d1
    pg.click('.trnrep'); pg.wait_for_timeout(400); deep = pg.evaluate('S.tr.at')
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(300); assert pg.evaluate('S.tr.at') == d1[0], 'the arrow key goes back up the tree'
    pg.click('.trnway .trow.trnroot'); pg.wait_for_timeout(300); assert pg.evaluate('S.tr.at === CHAPTERS.italian.roots[0]'), 'the list goes back to any spot on the way'
    pg.evaluate(f"Train.openAt('w', {deep})"); pg.wait_for_timeout(300); pg.keyboard.press('Home'); pg.wait_for_timeout(300)
    assert pg.evaluate('S.tr.at === CHAPTERS.italian.roots[0]')
    # a reload stays at the spot
    pg.evaluate(f"Train.openAt('w', {d1[0]})"); pg.wait_for_timeout(300); pg.reload(); pg.wait_for_timeout(1200)
    assert pg.evaluate(f"[S.view, !!S.tr, S.tr && S.tr.at]") == ['drill', True, d1[0]], 'a reload stays at the spot in the tree'
    assert not notation(pg.inner_text('#view')), notation(pg.inner_text('#view'))
    pg.screenshot(path=out + 't_tree.png', full_page=True)

    # ---- Learn from here: each branch played along with the reasons, then from memory; a slip comes round again
    spot = pg.evaluate('S.tr.at')
    pg.click('#trLearn'); pg.wait_for_timeout(800)
    s0 = pg.evaluate("[S.trs.mode, S.trs.ids.length, S.trs.ids.every(id => Train.through(S.trs.spot).includes(id)), S.drill.guided, LINES[S.drill.id].n[S.drill.i] === S.trs.spot, document.querySelector('.tabs [aria-selected=\"true\"]').dataset.view]")
    print('a session:', s0); assert s0[0] == 'learn' and 1 <= s0[1] <= 8 and s0[2:] == [True, True, True, 'drill'], s0
    assert pg.locator('#dpanel .gcoach').count() == 1 and pg.locator('.upbar #trLeave').count() == 1, 'the coach\'s card, and the way back to the spot over the panel'
    pg.wait_for_function("!!S.drill.hint && !S.drill.busy", timeout=5000)
    assert pg.evaluate("!!document.querySelector('#db svg .arr.g')"), 'the move to make is the green arrow'
    pg.screenshot(path=out + 't_learn.png')
    k0 = pg.evaluate('S.trs.ids.length')
    slipped = play_session(pg, slip_at=1 if k0 > 1 else 0)
    end = pg.evaluate("[S.trs.ids.length, [...document.querySelectorAll('.trnlist li')].map(l => l.className), document.querySelector('#dpanel .trnsum h4').innerText]"); print('the end:', end)
    assert slipped and end[0] == k0 + 1 and len(end[1]) == k0 and end[1].count('bad') == 1 and end[2] == f'{k0 - 1} of {k0} clean', ('the slipped branch came round again, and the end says so', end)
    assert pg.evaluate("Object.values(S.trs.res).filter(r => r.first === false).length") == 1 and pg.locator('#trRedoL').count() == 1
    pg.screenshot(path=out + 't_end.png')
    # the ones that slipped, learnt again: a new session of just those
    pg.click('#trRedoL'); pg.wait_for_timeout(600); assert pg.evaluate("[S.trs.ids.length, S.trs.mode, S.drill.guided]") == [1, 'learn', True]
    pg.click('#trLeave'); pg.wait_for_timeout(500)
    assert pg.evaluate("[S.view, !S.drill, S.tr && S.tr.at]") == ['drill', True, spot], 'the way back: the spot'

    # ---- From memory: no arrows, and every branch counts as a line played
    seen0 = pg.evaluate("Object.values(Prog.d.lines).reduce((a, r) => a + (r.seen || 0), 0)")
    pg.click('#trTest'); pg.wait_for_timeout(700)
    assert pg.evaluate("[S.trs.mode, S.drill.guided, !!S.drill.hint]") == ['recall', False, False]
    kk = pg.evaluate('S.trs.ids.length')
    # the first branch from memory, played to its end: the engine is on at once, its line under the board and the steps back
    for _ in range(80):
        d = pg.evaluate("({s: S.drill.state, b: S.drill.busy})")
        if d['s'] == 'done': break
        if not d['b']: pg.evaluate("(u => tryMove(u.slice(0, 2), u.slice(2, 4)))(expectedMove()[0])")
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(1500)
    eng = pg.evaluate("[drillOver(S.drill), !!(EngineUI.host && EngineUI.host.board === 'db'), !document.getElementById('deval').hidden, document.querySelectorAll('#dctl .ctl').length, !!document.querySelector('#dpanel #deng')]"); print('a branch over, the engine:', eng)
    assert eng == [True, True, True, 4, True], eng
    pg.screenshot(path=out + 't_branch_engine.png')
    pg.click('#trNext'); pg.wait_for_timeout(500)
    if kk > 1: assert pg.evaluate("!(EngineUI.host && EngineUI.host.board === 'db')") and pg.evaluate("S.drill.state") == 'play', 'the next branch: the engine is off again'
    play_session(pg)
    assert pg.evaluate("Object.values(Prog.d.lines).reduce((a, r) => a + (r.seen || 0), 0)") == seen0 + kk, 'every branch from memory is a line played'
    assert 'opening rating' in pg.inner_text('.trnsum').lower() or pg.evaluate("Rating.now().o === S.trs.r0"), 'the end says what the session did to the opening rating'
    assert pg.locator('#trRedoL').count() == 0 and 'clean' in pg.inner_text('.trnsum h4')
    # the tab opens on its own page, not on a session that is over
    pg.click('.tabs [data-view="games"]'); pg.wait_for_timeout(300); pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(500)
    assert pg.evaluate("[S.view, !S.drill, !S.tr]") == ['drill', True, True] and pg.locator('.trnpage').count() == 1


    # ---- Black's openings open in Black's book, the board turned
    pg.click('.trnbook[data-bk="b"] .trnrow'); pg.wait_for_timeout(500)
    assert pg.evaluate("[SIDE, FLIP, S.tr.s]") == ['b', True, 'b'] and pg.locator('.trnrep, .trnmine').count() > 0
    ctx.close()

    # ---- a phone: the page, a spot, a session's end with its result under the board
    ph = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); q = ph.new_page(); hook(q)
    q.goto(URL + '#train'); q.wait_for_timeout(1200); q.evaluate(SEED); q.evaluate("S.drill = S.drillState = null; render()"); q.wait_for_timeout(500); q.evaluate("Coach.hush && Coach.hush()")
    wide = lambda: q.evaluate("Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth)")
    assert wide() <= 390 and q.locator('.trncard').count() >= 1, 'nothing sideways'
    small = q.evaluate("[...document.querySelectorAll('#view button')].filter(e => e.offsetParent).map(e => e.getBoundingClientRect()).filter(r => r.width < 40 || r.height < 40).length"); assert small == 0, small
    q.screenshot(path=out + 't_phone_home.png', full_page=True)
    q.tap('.trnrow'); q.wait_for_timeout(500); assert wide() <= 390 and q.evaluate("!!S.tr")
    edge = q.evaluate("(() => { const r = document.querySelector('#trb').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; })()"); assert edge == [0, 390], ('the board runs edge to edge', edge)
    q.screenshot(path=out + 't_phone_tree.png', full_page=True)
    q.tap('#trTest'); q.wait_for_timeout(600); assert q.evaluate("document.documentElement.classList.contains('inplay')"), 'a session on a phone: the board and its panel'
    play_session(q); q.wait_for_timeout(300)
    bar = q.evaluate("(() => { const d = document.querySelector('.sbtool > .dbar'); return d && [d.querySelector('b').innerText, d.querySelector('button').innerText]; })()"); print('a phone, the end:', bar)
    assert bar and 'clean' in bar[0], bar
    assert wide() <= 390
    q.screenshot(path=out + 't_phone_end.png')
    ph.close()
    print('errors', errors)
    assert not errors, errors
    b.close()
finally:
    site.stop()
print('train checks passed')
