"""Train, the tab that was Drill: its page (today's five, the spots picked for you, your openings with how well each is
known), an opening opened a spot at a time, and a session over the branches from a spot, from memory: a move never
played right or slipped on again and again is shown before it is due (the arrow and its reason), its branch not counted
and played again at the end with no help, as a slipped branch is; the end says how each went. A session left half-way
waits on the page (and on another device: tests/e2e_accounts.py) until it is finished, dropped or a week old. Over local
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


# a slip in three Two Knights lines (the move after the knight comes out), some lines due, some solid, in White's book;
# one slip in Black's
SEED = """(() => { const now = Date.now(), D = 864e5;
  const two = withBook('w', () => Object.values(LINES).filter(l => /knight/i.test(l.lesson) && DRILLABLE.includes(l.id)).slice(0, 3).map(l => l.id));
  withBook('w', () => { for (const id of two){ const l = LINES[id], i = l.n.findIndex((x, k) => k > 6 && N[x].w === 1); Prog.d.lines[id] = {box: 0, seen: 3, clean: 1, last: now - D, sl: {[i]: 2}, due: now - 1, v: VER[id] || 1}; } });
  BOOKS.w.drillable.slice(40, 52).forEach((id, k) => Prog.d.lines[id] = Prog.d.lines[id] || {box: 3 + (k % 3), seen: 4, clean: 4, last: now - 3 * D, due: now + 5 * D, v: VER[id] || 1});
  BOOKS.w.drillable.slice(52, 58).forEach(id => Prog.d.lines[id] = Prog.d.lines[id] || {box: 1, seen: 1, clean: 1, last: now - 2 * D, due: now - 1, v: VER[id] || 1});
  Prog.d.lvl = 99; Prog.save(); Badges.queue = []; return two; })()"""
STATE = "({s: S.drill && S.drill.state, busy: S.drill && S.drill.busy, g: S.drill && (S.drill.taught !== null && S.drill.taught !== undefined), k: S.trs && S.trs.k, n: S.trs && S.trs.ids.length, done: Train.done(), tr: !!(S.drill && S.drill.tr)})"


def play_session(pg, slip_at=None, cap=600):
    """Play a session to its end, a wrong move once in branch slip_at (never at a move that is being shown)."""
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
    assert 'slips on' in cards[0][1] and 'Learn' not in cards[0][1] and re.search(r'\d+ branch(es)?', cards[0][1]), cards[0]
    due = next(c for c in cards if c[0] == 'due'); assert 'lines due' in due[1] and 'From memory' not in due[1], due
    books = pg.evaluate("[...document.querySelectorAll('.trnbook')].map(e => [e.dataset.bk, e.querySelectorAll('.trnrow').length])"); print('your openings:', books)
    assert [x[0] for x in books] == ['w', 'b'] and all(x[1] > 3 for x in books), 'White first, then Black'
    # the numbers in a row are counted and add up to its lines
    row = pg.evaluate("(() => { const r = document.querySelector('.trnrow[data-trch=\"w:italian\"]'), [s, ch] = ['w', 'italian']; return [r.querySelector('.trnsay').innerText, bookLines(s).filter(x => x.ch === ch).length]; })()")
    assert sum(int(n) for n in re.findall(r'(\d+) ', row[0])) == row[1] and 'due' in pg.inner_text('.trnrow[data-trch="w:italian"]'), row
    assert not notation(pg.inner_text('#view')), notation(pg.inner_text('#view'))
    # every card says how long it takes, from its branches' moves and how well they are known
    times = pg.evaluate("[...document.querySelectorAll('.trncard .trntime')].map(e => e.innerText)"); print('times:', times)
    assert len(times) == len(cards) and all(re.match(r'(about \d+ min|under a minute)$', t) for t in times), times
    sec = pg.evaluate("(() => { const c = Train.cards[0], t = withBook(c.s, () => Train.secs(c.ids, c.spot)), f = Train.teach; Train.teach = () => new Map(); const u = withBook(c.s, () => Train.secs(c.ids, c.spot)); Train.teach = f; return [t, u]; })()")
    assert sec[0] > sec[1] > 0, ('a move shown costs its reading and a second round', sec)
    # the openings that need training most are marked, with the reason that weighs most
    hot = pg.evaluate("[...document.querySelectorAll('.trnrow.hot')].map(r => [r.dataset.trch, r.querySelector('.trnhot').innerText])"); print('marked:', hot)
    W = pg.evaluate("Train.weak().all.slice(0, 2).map(o => o.s + ':' + o.ch)")
    assert 1 <= len(hot) <= 2 and [h[0] for h in hot] == [x for x in W if x in [h[0] for h in hot]] and all(h[1].lower().startswith('train this') for h in hot), (hot, W)
    # the opening rating, at the top of the page
    assert pg.locator('.trnside > .rcard').count() == 1 and 'opening rating' in pg.inner_text('.trnside > .rcard').lower()
    pg.screenshot(path=out + 't_home.png', full_page=True)

    # ---- a card: the session it names, from Train's page and back to it
    pg.evaluate("Coach.hush && Coach.hush()"); pg.click('.trncard.k-slip'); pg.wait_for_timeout(700)
    c1 = pg.evaluate("[S.trs.from, Train.through(S.trs.spot).length >= S.trs.ids.length, S.trs.ids.some(id => " + str(two).replace("'", '"') + ".includes(id)), S.drill.guided]")
    assert c1 == ['home', True, True, False], ('a slip card: the branches the slips are in, from memory', c1)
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

    # ---- Train from here: from memory, a move shown only where it is needed
    spot = pg.evaluate('S.tr.at')
    assert pg.locator('#trLearn').count() == 0 and pg.inner_text('#trTest') == 'Train from here', 'one way to train: no Learn'
    seen0 = pg.evaluate("Object.values(Prog.d.lines).reduce((a, r) => a + (r.seen || 0), 0)")
    pg.click('#trTest'); pg.wait_for_timeout(800)
    s0 = pg.evaluate("[S.trs.ids.length, S.trs.ids.every(id => Train.through(S.trs.spot).includes(id)), S.drill.guided, LINES[S.drill.id].n[S.drill.i] === S.trs.spot, document.querySelector('.tabs [aria-selected=\"true\"]').dataset.view]")
    print('a session:', s0); assert 1 <= s0[0] <= 8 and s0[1:] == [True, False, True, 'drill'], s0
    assert pg.locator('.upbar #trLeave').count() == 1, 'the way back to the spot over the panel'
    # what is shown: a move never played right in any line, or one slipped on twice with no line through it solid since
    tc = pg.evaluate("""(() => { const out = []; for (const id of S.trs.ids){ const s0 = Math.max(0, LINES[id].n.indexOf(S.trs.spot)); for (const [m, w] of Train.teach(id, s0)){
      const ls = (linesByNode.get(m) || []).map(L => Prog.rec(L)).filter(r => r && r.seen); out.push([w, ls.length, ls.some(r => (r.box || 0) >= 3)]); } } return out; })()""")
    assert all(w in ('new', 'slip') for w, n, solid in tc), tc
    pg.wait_for_function("!S.drill.busy", timeout=5000)
    # play the first branch: at a move shown, the arrow and the card; a wrong move there is no slip
    shown = 0
    for _ in range(80):
        d = pg.evaluate("({s: S.drill.state, b: S.drill.busy, t: S.drill.taught !== null && S.drill.taught !== undefined, m: S.drill.mistakes})")
        if d['s'] == 'done': break
        if d['b']: pg.wait_for_timeout(120); continue
        if d['t']:
            shown += 1
            assert pg.locator('#dpanel .trnteach').count() == 1 and pg.evaluate("!!document.querySelector('#db svg .arr.g')"), 'a move shown: its card and the green arrow'
            if shown == 1:
                pg.screenshot(path=out + 't_shown.png')
                bad = pg.evaluate("(() => { const ex = expectedMove()[0]; return legalFor().find(u => u !== ex && u.slice(0, 2) !== ex.slice(0, 2)); })()")
                pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(500)
                assert pg.evaluate("S.drill.mistakes") == 0 and 'green arrow' in pg.inner_text('#dpanel .trnteach'), 'a wrong move at a move shown: no slip, the arrow again'
        pg.evaluate("(u => tryMove(u.slice(0, 2), u.slice(2, 4)))(expectedMove()[0])"); pg.wait_for_timeout(220)
    pg.wait_for_timeout(1500)
    eng = pg.evaluate("[drillOver(S.drill), !!(EngineUI.host && EngineUI.host.board === 'db'), !document.getElementById('deval').hidden, document.querySelectorAll('#dctl .ctl').length, !!document.querySelector('#dpanel #deng')]"); print('a branch over, the engine:', eng)
    assert eng == [True, True, True, 4, True], eng
    first = pg.evaluate("[S.trs.ids.length, S.drill.tn, Object.values(Prog.d.lines).reduce((a, r) => a + (r.seen || 0), 0)]"); print('the first branch, moves shown:', first)
    k0 = s0[0]
    if first[1]: assert first[0] == k0 + 1 and first[2] == seen0 and 'comes round again' in pg.inner_text('#dpanel .donebox'), ('a branch with a move shown is not counted, and comes again at the end', first)
    pg.screenshot(path=out + 't_branch_engine.png')
    pg.click('#trNext'); pg.wait_for_timeout(500)
    if pg.evaluate("S.trs.k < S.trs.ids.length"): assert pg.evaluate("!(EngineUI.host && EngineUI.host.board === 'db')") and pg.evaluate("S.drill.state") == 'play', 'the next branch: the engine is off again'
    # ---- left half-way: the card waits on the page, whatever is read meanwhile, until it is finished or dropped
    k1 = pg.evaluate("S.trs.k"); pg.click('#trLeave'); pg.wait_for_timeout(500); pg.click('#trUp'); pg.wait_for_timeout(500)
    cont = pg.evaluate("[...document.querySelectorAll('.trncard')].map(c => [c.className.match(/k-(\\w+)/)[1], c.innerText.replace(/\\s+/g, ' ')])"); print('half-way:', cont[0])
    assert cont[0][0] == 'cont' and f'Branch {k1 + 1} of' in cont[0][1] and 'left earlier today' in cont[0][1], cont
    pg.evaluate("(() => { const g = (Prog.d.rg = Prog.d.rg || {g: []}).g; g.unshift({id: 'new-game', added: Date.now(), u: [], at: 0, by: 'end', me: 'w', opp: 'someone', d: {}}); Prog.save(); render(); })()"); pg.wait_for_timeout(400)
    assert pg.evaluate("document.querySelector('.trncard').classList.contains('k-cont')"), 'a new game read: the session left half-way is still the first card'
    pg.evaluate("(() => { Prog.d.rg.g.shift(); Prog.save(); })()")
    pg.click('.trncard.k-cont'); pg.wait_for_timeout(800)
    assert pg.evaluate("[S.trs.k, S.view, !!S.drill && S.drill.tr]") == [k1, 'drill', True], 'carry on: the branch it was left at'
    slipped = play_session(pg, slip_at=k1 if pg.evaluate("S.trs.ids.length") > k1 else None)
    end = pg.evaluate("[S.trs.ids.length, [...document.querySelectorAll('.trnlist li')].map(l => l.className), document.querySelector('#dpanel .trnsum h4').innerText, !!Prog.d.trs[S.trs.key].done, Train.waiting().some(e => e.key === S.trs.key)]"); print('the end:', end)
    assert end[3] and not end[4], 'a session finished is not waiting any more'
    assert end[1].count('bad') <= (1 if slipped else 0) and end[2] == f'{len(end[1]) - end[1].count("bad")} of {len(end[1])} clean', end      # (a slip in a branch that had a move shown is not counted: that branch comes again)
    assert pg.evaluate("Object.values(Prog.d.lines).reduce((a, r) => a + (r.seen || 0), 0)") > seen0, 'branches from memory are lines played'
    if end[1].count('bad'): assert pg.locator('#trRedo').count() == 1
    assert pg.locator('#trRedoL, #trWatch').count() == 0
    pg.screenshot(path=out + 't_end.png')
    if end[1].count('bad'):
        pg.click('#trRedo'); pg.wait_for_timeout(600); assert pg.evaluate("[S.trs.ids.length, S.drill.guided]") == [1, False]
    pg.click('#trLeave'); pg.wait_for_timeout(500)
    assert pg.evaluate("[S.view, !S.drill, S.tr && S.tr.at]") == ['drill', True, spot], 'the way back: the spot'
    # the × drops a session left half-way, and a week untouched does too
    pg.click('#trTest'); pg.wait_for_timeout(700); pg.click('#trLeave'); pg.wait_for_timeout(400); pg.click('#trUp'); pg.wait_for_timeout(400)
    assert pg.locator('.trncard.k-cont').count() == 1
    key = pg.get_attribute('.trndrop', 'data-trdrop'); pg.click('.trndrop'); pg.wait_for_timeout(400)
    assert pg.evaluate(f"!Train.waiting().some(e => e.key === '{key}') && !document.querySelector('[data-trdrop=\"{key}\"]')"), 'dropped'
    while pg.locator('.trndrop').count(): pg.click('.trndrop'); pg.wait_for_timeout(300)      # (and the one the slip card began earlier)
    assert pg.locator('.trncard.k-cont').count() == 0
    pg.click('.trnrow[data-trch="w:italian"]'); pg.wait_for_timeout(400); pg.click('#trTest'); pg.wait_for_timeout(700); pg.click('#trLeave'); pg.wait_for_timeout(400)
    assert pg.inner_text('#trCont').startswith('Carry on'), 'the spot itself offers to carry on'
    pg.evaluate("(() => { for (const e of Object.values(Prog.d.trs)) e.t = Date.now() - 8 * 864e5; Prog.save(); })()"); pg.click('#trUp'); pg.wait_for_timeout(400)
    assert pg.locator('.trncard.k-cont').count() == 0, 'a week untouched: gone'
    # two copies of the record: per session the newer copy, and a finished one stays finished
    mg = pg.evaluate("""(() => { const now = Date.now(), a = {trs: {x: {k: 1, t: now - 5000, done: 0}, y: {k: 2, t: now - 9000, done: now - 8000}}}, b = {trs: {x: {k: 3, t: now - 1000, done: 0}, y: {k: 2, t: now - 4000, done: 0}, z: {k: 0, t: now - 9 * 864e5}}};
      const o = mergeProg(a, b); return [o.trs.x.k, !!o.trs.y.done, 'z' in o.trs]; })()""")
    assert mg == [3, True, False], mg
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
    hero = q.evaluate("(() => { const h = document.querySelector('.trncard.trnhero'), b = h && h.querySelector('.trnhbtn').getBoundingClientRect(), t = document.querySelector('.trnside > .today'); return h ? [b.bottom <= innerHeight - 56, Math.round(b.height) >= 44, t.getBoundingClientRect().top > h.getBoundingClientRect().bottom - 1, !t.querySelector('.tside').offsetParent] : null; })()")
    assert hero == [True, True, True, True], ('a phone: the spot to train now first, its button on the first screen, today\'s five a row after it', hero)
    small = q.evaluate("[...document.querySelectorAll('#view button')].filter(e => e.offsetParent).map(e => e.getBoundingClientRect()).filter(r => r.width < 40 || r.height < 40).length"); assert small == 0, small
    q.screenshot(path=out + 't_phone_home.png', full_page=True)
    q.tap('.trnrow'); q.wait_for_timeout(500); assert wide() <= 390 and q.evaluate("!!S.tr")
    edge = q.evaluate("(() => { const r = document.querySelector('#trb').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; })()"); assert edge == [0, 390], ('the board runs edge to edge', edge)
    q.screenshot(path=out + 't_phone_tree.png', full_page=True)
    # the tree on a phone is the screen: no header, no tabs, and its one action beside the steps under the board
    tr = q.evaluate("(() => { const g = document.getElementById('trGo2').getBoundingClientRect(), t = document.getElementById('trTest'), h = document.querySelector('header.top'); return [document.documentElement.classList.contains('inplay'), !h || !h.offsetParent, Math.round(g.height) >= 44, g.bottom <= innerHeight, g.top >= document.querySelector('#trb').getBoundingClientRect().bottom, !t.offsetParent, document.getElementById('trGo2').textContent, !!document.querySelector('.trnhere').offsetParent]; })()")
    assert tr[:6] == [True, True, True, True, True, True] and tr[6] == 'Train from here' and tr[7], ('the tree on a phone', tr)
    q.tap('#trGo2'); q.wait_for_timeout(600); assert q.evaluate("document.documentElement.classList.contains('inplay') && !!S.trs"), 'a session on a phone: the board and its panel'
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
