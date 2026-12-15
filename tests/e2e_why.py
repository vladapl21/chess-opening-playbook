"""The coach's word on a wrong move (app/why.js), in a line drill and in a Sandbox game, over local HTTP with the real
engine: why the move played is not the move (what the board shows, what the engine makes of it, the answer that
punishes it), why the book's move is (its note, its place in the order, the habit), both moves as arrows on the board,
and Show me, which plays the answer out and puts the position back. Also: a sound move is called a sound move, an
order slip an order slip, a move the book itself warns about gets the book's own words; the card comes straight
under the board on a phone; and with no engine (the page opened as a file) the board's reasons stand alone."""
import re
from playwright.sync_api import sync_playwright
from e2e_white import launch, URL, out
from serve import Site
errors = []
NOTATION = re.compile(r"\b(?![fF][27]\b)[a-h][1-8]\b|\b[KQRBN][a-h]?x?[a-h][1-8]\b|O-O")


def hook(pg, tag=''):
    pg.on('pageerror', lambda e: errors.append(f'{tag} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{tag} console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def uci(pg, san):
    return pg.evaluate(f"(() => {{ const ch = new Chess(nodeFen(dNode())); const m = ch.move('{san}'); return m ? m.from + m.to + (m.promotion || '') : null; }})()")


def my_turn(pg, k):
    """Play the book's moves until it is the player's k-th move of the line (from move one)."""
    for _ in range(200):
        st = pg.evaluate("(() => { const D = S.drill, n = LINES[D.id].n; let c = 0; for (let j = 1; j <= D.i; j++) if (isMine(N[n[j]])) c++; return {busy: D.busy, state: D.state, done: c}; })()")
        if st['state'] == 'done': raise AssertionError('the line ended first')
        if st['busy']: pg.wait_for_timeout(100); continue
        if st['done'] == k - 1: return
        u = pg.evaluate("N[LINES[S.drill.id].n[S.drill.i + 1]].u"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(250)
    raise AssertionError('never got there')


def wrong(pg, san, sel='#dpanel', wait=True):
    u = uci(pg, san); assert u, san
    pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')")
    pg.wait_for_selector(f'{sel} .wycard', timeout=5000)
    if wait: pg.wait_for_function("S.drill && S.drill.why && S.drill.why.eng !== undefined", timeout=20000); pg.wait_for_timeout(150)
    txt = ' '.join(pg.inner_text(f'{sel} .wycard').split())
    assert not NOTATION.search(txt), ('no notation in the coach\'s word', NOTATION.search(txt).group(0), txt)
    return txt


def pieces(pg):
    return pg.evaluate("[...document.querySelectorAll('#db svg use[data-sq]')].map(u => u.dataset.sq + u.getAttribute('href')).sort().join(' ')")


site = Site(); APP = site.start()
try:
    with sync_playwright() as p:
        b = launch(p)
        ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); hook(pg)
        pg.goto(APP + '#drill'); pg.wait_for_timeout(1000)
        pg.evaluate("useSide('w'); startDrillLine('fried-liver', '', null, {from0: true})"); pg.wait_for_timeout(400)

        # ---- an order slip: the bishop before the knight. Named as that, and nothing held against the move itself
        my_turn(pg, 2)
        t = wrong(pg, 'Bc4'); print('the order:', t[:230])
        assert 'Right move, wrong moment' in t and 'Right idea, too early: your line plays it one move later' in t, t
        assert 'YOUR BOOK PLAYS Knight out, hits the pawn' in t and 'Develop with a threat' in t, ('the book\'s move, with its note', t)

        # ---- a quiet move on move three: a pawn that shuts the bishop's road. What the board shows, the engine's
        # word, the book's move with its note in full, where it comes in the order, and both moves as arrows
        my_turn(pg, 3); before = pieces(pg); m0 = pg.evaluate('S.drill.mistakes')
        t = wrong(pg, 'd3'); print('a quiet move:', t)
        assert 'YOU PLAYED D-pawn one square' in t and 'It blocks your next move: “Bishop aims at f7”' in t, t
        assert "Your book's move brings a new piece out. Yours doesn't" in t, t
        assert 'YOUR BOOK PLAYS Bishop aims at f7' in t and 'It aims at f7, the one pawn that only Black\'s king protects' in t, ('the book\'s note, in full', t)
        assert 'THE ORDER Knight out, hits the pawn → Bishop aims at f7 → Knight jumps at f7' in t and 'Italian Game' in t, ('the order and the name', t)
        assert pg.locator('.wycard .wyord .wyst.now').inner_text() .endswith('Bishop aims at f7'), 'the move to play is the one lit in the order'
        eng = pg.evaluate("(e => e && {dp: e.dp, give: e.give, reply: e.reply})(S.drill.why.eng)"); print('  the engine:', eng)
        assert eng and abs(eng['dp']) < 70 and ('as good as your book' in t or 'Costs about half a pawn' in t) and 'engine' not in t.lower(), ('searched side by side with the book\'s move, and said without its name', eng, t)
        # ---- what to do now is said first: the move went back, the green arrow is the move, and it breathes on the board
        go = pg.evaluate("""(() => { const c = document.querySelector('.wycard'), g = c.querySelector('.wygo'), R = e => e.getBoundingClientRect(); return {txt: g.innerText.replace(/\\s+/g, ' ').trim(), first: R(g).top < R(c.querySelector('.wyside')).top, next: document.getElementById('db').classList.contains('wynext'), anim: getComputedStyle(document.querySelector('#db .arr.hint')).animationName,
          status: [...document.querySelectorAll('#dpanel .dpanel > .status')].filter(e => getComputedStyle(e).display !== 'none').length, coach: [...document.querySelectorAll('#coach')].filter(e => getComputedStyle(e).display !== 'none').length}; })()""")
        print('  what now:', go)
        assert go['txt'] == 'Your turn again. Your move went back: play the green arrow to carry on.' and go['first'] and go['next'] and go['anim'] == 'wynext' and go['status'] == 0 and go['coach'] == 0, go
        st = pg.evaluate("""({red: [...document.querySelectorAll('#db .arr.r')].length, green: document.querySelectorAll('#db .arr.g.hint').length, hint: S.drill.hint, exp: expectedMove()[0], mistakes: S.drill.mistakes,
          fb: document.querySelectorAll('#dpanel .feedback').length, bubble: document.querySelectorAll('#coach .cbub').length, engineUI: !!EngineUI.host, card: !!document.getElementById('engcard'), kids: document.querySelectorAll('.wycard .wyside.you .wyl li').length, good: document.querySelectorAll('.wycard .wyside.bk .wyl li').length})""")
        print('  on the page:', st)
        assert st['red'] == 1 and st['green'] == 1 and st['hint'] == st['exp'], ('the move played in red, the book\'s in green', st)
        assert st['mistakes'] == m0 + 1 and st['fb'] == 0 and st['bubble'] == 0 and not st['engineUI'] and st['kids'] >= 2 and st['good'] >= 3, st
        assert pieces(pg) == before, 'the move played is not left on the board'
        pg.screenshot(path=out + 'why_quiet.png')
        # a second try, another move: its own word, and still one slip
        t2 = wrong(pg, 'h3'); print('  a second try:', t2[:200])
        assert 'YOU PLAYED H-pawn one square' in t2 and 'A pawn move on the edge does nothing for your pieces or the center' in t2 and pg.evaluate('S.drill.mistakes') == m0 + 1, ('a position counts one slip, however many tries', t2)
        # a sound move is called one: another opening has its name, and there is nothing to show
        t3 = wrong(pg, 'Bb5'); print('  a sound move:', t3[:260])
        assert "A fine move, just not your book's" in t3 and 'It loses nothing' in t3 and 'the Ruy Lopez' in t3 and pg.locator('#whyShow').count() == 0, t3
        assert pg.locator('.wycard .wyhd .mki').count() == 0 and pg.get_attribute('.wycard', 'data-why') == 'fine', 'no sign on a move the engine has nothing against'
        # the book's move: the card goes, the arrows go, the line goes on
        u = pg.evaluate('expectedMove()[0]'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(500)
        assert pg.locator('.wycard').count() == 0 and pg.locator('#db .arr.r').count() == 0 and pg.evaluate('S.drill.why') is None and pg.evaluate('S.drill.state') == 'play'
        assert not pg.evaluate("document.getElementById('db').classList.contains('wynext')") and pg.locator('#dpanel .dpanel > .status').count() == 1, 'the right move: the card goes and the line carries on'

        # ---- a move that loses a piece: the sign, the answer that punishes it, the threat it left standing, and Show me
        my_turn(pg, 5); before = pieces(pg)
        t = wrong(pg, 'd3'); print('a blunder:', t)
        assert 'BLUNDER' in t and 'A serious mistake' in t and 'Black answers: pawn takes the bishop' in t, t
        assert "Black's d-pawn was already attacking your bishop. Your book's move takes the attacker" in t and 'You are losing after it' in t and 'engine' not in t.lower(), t
        assert pg.locator('.wycard[data-why="blunder"] .wyhd .mki.mk-blunder').count() == 1 and pg.locator('#whyShow').count() == 1
        pg.screenshot(path=out + 'why_blunder.png')
        pg.click('#whyShow'); pg.wait_for_timeout(1500)
        mid = pg.evaluate("({k: S.drill.demo && S.drill.demo.k, us: S.drill.demo && S.drill.demo.us, busy: S.drill.busy, btn: document.getElementById('whyShow').textContent, off: document.getElementById('whyShow').disabled, arrows: document.querySelectorAll('#db .arr').length})")
        print('  showing:', mid); assert mid['k'] >= 1 and mid['us'][0] == uci(pg, 'd3') and len(mid['us']) >= 2 and mid['busy'] and mid['off'] and mid['arrows'] == 0, mid
        assert pieces(pg) != before, 'the answer is played out on the board'
        pg.screenshot(path=out + 'why_show.png')
        u = pg.evaluate('expectedMove()[0]'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); assert pg.evaluate('S.drill.why') is not None, 'no move is taken while it shows'
        pg.wait_for_function("S.drill && !S.drill.demo", timeout=15000); pg.wait_for_timeout(200)
        assert pieces(pg) == before and not pg.evaluate('S.drill.busy') and pg.locator('#db .arr.g.hint').count() == 1 and pg.inner_text('#whyShow') == 'Show me what happens', 'the position is put back, with its arrows'
        pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(400); assert pg.locator('.wycard').count() == 0

        # ---- a move the book itself shows as one to avoid: the book's own words come first
        case = pg.evaluate("""(() => { for (const l of DATA.lines){ if (!DRILLSET.has(l.id)) continue;
            for (let j = 0; j < l.n.length - 1; j++){ const nx = N[l.n[j + 1]]; if (!isMine(nx)) continue;
              const wk = (N[l.n[j]].k || []).find(c => isWarnNode(c) && N[c].u !== nx.u && N[c].t); if (wk !== undefined) return [l.id, j, N[wk].u, sentences(N[wk].t)[0]]; } }
          return null; })()""")
        print('a move to avoid:', case); assert case
        pg.evaluate(f"startDrillLine('{case[0]}', '', null, {{from0: true}})"); pg.wait_for_timeout(400)
        for _ in range(200):
            st = pg.evaluate("({i: S.drill.i, busy: S.drill.busy})")
            if st['i'] == case[1] and not st['busy']: break
            if st['busy']: pg.wait_for_timeout(100); continue
            u = pg.evaluate("N[LINES[S.drill.id].n[S.drill.i + 1]].u"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(250)
        pg.evaluate(f"tryMove('{case[2][:2]}', '{case[2][2:4]}')"); pg.wait_for_selector('.wycard'); pg.wait_for_function("S.drill.why.eng !== undefined", timeout=20000); pg.wait_for_timeout(150)
        t = ' '.join(pg.inner_text('.wycard').split()); print('  ', t[:260])
        assert 'The move to avoid here' in t and case[3].rstrip('.') in t and 'It loses nothing' not in t, t
        assert pg.locator('#whyShow').count() == 1, 'the book has the line that follows: it can be shown'

        # ---- the book's notes come in the card's plain words, and a queen lost is called a queen
        assert pg.evaluate("[Why.plain('Develop with tempo: hit the queen'), Why.plain('Knight out with tempo, castle'), Why.plain('You are a tempo up')]") == ['Bring a piece out with a threat: hit the queen', 'Knight out with a threat, castle', 'You are a move up']
        # ---- the Sandbox: the same word when a move leaves the book, and the game goes on with the book's move
        pg.evaluate("(() => { SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; S.sbState = S.drill = null; go('sandbox'); sbStart(); })()"); pg.wait_for_timeout(700)
        for _ in range(60):
            if not pg.evaluate('S.drill.busy') and pg.evaluate('myTurnAt(S.drill.node)'): break
            pg.wait_for_timeout(100)
        t = wrong(pg, 'h3', '#sbpanel'); print('in the Sandbox:', t[:300])
        sb = pg.evaluate("({hint: S.drill.hint, book: N[sbMyKids(sbAt(S.drill))[0]].u, slips: S.drill.slips.length, red: document.querySelectorAll('#db .arr.r').length, green: document.querySelectorAll('#db .arr.g.hint').length, fb: document.querySelectorAll('#sbpanel .feedback').length})")
        assert 'YOU PLAYED H-pawn one square' in t and 'YOUR BOOK PLAYS' in t and 'A pawn move on the edge' in t and 'play the green arrow to carry on' in t, t
        assert sb['hint'] == sb['book'] and sb['slips'] == 1 and sb['red'] == 1 and sb['green'] == 1 and sb['fb'] == 0, sb
        pg.evaluate(f"tryMove('{sb['book'][:2]}', '{sb['book'][2:4]}')"); pg.wait_for_timeout(500)
        assert pg.locator('.wycard').count() == 0 and pg.evaluate('S.drill.state') == 'play' and pg.evaluate('S.drill.why') is None
        ctx.close()

        # ---- the card is kept: a line or a game that is over shows it again at the move it was said about. Stepped back
        # to with the arrow keys (or the button in the done box), the board has the move played in red and the book's in
        # green, the engine's arrows step aside, and the card is over the box without its what-to-do-now line and its
        # Show me; a step on and it is gone
        kc = b.new_context(viewport={'width': 1280, 'height': 900}); k = kc.new_page(); hook(k, 'kept')
        k.goto(APP + '#drill'); k.wait_for_timeout(900)
        k.evaluate("useSide('w'); startDrillLine('fried-liver', '', null, {from0: true})"); k.wait_for_timeout(400)
        my_turn(k, 5); t0 = wrong(k, 'd3'); u = k.evaluate('expectedMove()[0]'); k.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); k.wait_for_timeout(400)
        for _ in range(60):
            st = k.evaluate("({s: S.drill.state, b: S.drill.busy})")
            if st['s'] == 'done': break
            if st['b']: k.wait_for_timeout(120); continue
            u = k.evaluate('expectedMove()[0]'); k.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); k.wait_for_timeout(250)
        assert k.evaluate("[S.drill.state, drillOver(S.drill), Object.keys(S.drill.whys).length]") == ['done', True, 1]
        # what the run was worth for the opening rating: part of a clean one, by what the engine made of the slip, said under the result
        gl = k.evaluate("[S.drill.grade, Prog.d.lines[S.drill.id].g, (document.querySelector('.donebox .rworth') || {}).innerText || '', Object.values(S.drill.whys)[0].eng ? Rating.cost(Object.values(S.drill.whys)[0], 1) : null]"); print('  what the line was worth:', gl)
        pc = round(gl[0]['g'] * 100)
        assert gl[0]['slips'] == 1 and 0 < gl[0]['g'] <= .75 and not gl[0]['twice'] and gl[1] == [pc] and gl[3] is not None and abs(gl[0]['worst'] - gl[3]) < 1e-9, gl
        assert gl[2].startswith(f'Worth {pc}% of a clean run: ') and gl[2].endswith(f" in {gl[0]['n']} moves") and any(w in gl[2] for w in ('a small slip', 'an inaccuracy', 'a mistake', 'a blunder')), gl
        assert k.locator('#pastwhy').count() == 1 and k.inner_text('#pastwhy').strip() == '' and k.inner_text('#dSlip').strip() == 'See the slip on the board'
        seen = None
        for _ in range(40):
            k.keyboard.press('ArrowLeft'); k.wait_for_timeout(120)
            if k.locator('#pastwhy .wycard').count(): seen = k.evaluate('drillAt(S.drill).i'); break
        pv = k.evaluate("[document.querySelectorAll('#db .arr.r').length, document.querySelectorAll('#db .arr.g').length, document.querySelectorAll('#db svg g.eng > *').length, document.querySelectorAll('#pastwhy .wygo, #pastwhy #whyShow').length, getComputedStyle(document.querySelector('#pastwhy .wywhy')).display]")
        pt = ' '.join(k.inner_text('#pastwhy').split()); print('a line, stepped back to the slip at', seen, pv, '|', pt[:150])
        assert seen is not None and pv == [1, 1, 0, 0, 'none'] and 'YOU PLAYED D-pawn one square' in pt and 'YOUR BOOK PLAYS' in pt and 'Your turn again' not in pt, (seen, pv, pt)
        k.keyboard.press('ArrowRight'); k.wait_for_timeout(250); assert k.locator('#pastwhy .wycard').count() == 0 and k.locator('#db .arr.r:not(.threat)').count() == 0
        k.keyboard.press('End'); k.wait_for_timeout(200); k.click('#dSlip'); k.wait_for_timeout(500)
        assert k.evaluate('drillAt(S.drill).i') == seen and k.locator('#pastwhy .wycard').count() == 1, 'the button goes to the same move'
        # a Sandbox game: a tap on the slip in the report
        k.evaluate("S.drill = S.drillState = null; SB_STATE.w.scope = 'italian'; SB_STATE.b.scope = 'none'; sbStart()"); k.wait_for_timeout(600)
        k.evaluate("tryMove('h2', 'h3')"); k.wait_for_selector('#sbpanel .wycard', timeout=5000); u = k.evaluate("S.drill.hint"); k.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); k.wait_for_timeout(400)
        for _ in range(80):
            st = k.evaluate("({s: S.drill.state, b: S.drill.busy, m: myTurnAt(S.drill.node)})")
            if st['s'] == 'done': break
            if st['b'] or not st['m']: k.wait_for_timeout(120); continue
            u = k.evaluate("N[sbMyKids(sbAt(S.drill))[0]].u"); k.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); k.wait_for_timeout(250)
        assert k.evaluate("[S.drill.state, S.drill.slips.length]") == ['done', 1] and k.locator('.donebox button.slipc[data-sbslip]').count() == 1
        gg = k.evaluate("[S.drill.grade, S.drill.line ? Prog.d.lines[S.drill.line].g : null, (document.querySelector('.donebox .rworth') || {}).innerText || '']"); print('  what the game was worth:', gg)
        pc = round(gg[0]['g'] * 100)
        assert gg[0]['slips'] == 1 and 0 < gg[0]['g'] <= .75 and gg[2].startswith(f'Worth {pc}% of a clean game: '), gg
        assert gg[1] is None or gg[1][-1] == 1000 + pc, ('kept on the line as a practice game', gg)
        k.click('.donebox [data-sbslip]'); k.wait_for_timeout(500)
        sv = k.evaluate("[S.drill.vi, S.drill.hist.indexOf(S.drill.slips[0].at), !!document.querySelector('#pastwhy .wycard'), document.querySelectorAll('#db .arr.r').length, document.querySelectorAll('#db .arr.g').length]")
        print('a game, the slip tapped in the report:', sv); assert sv[0] == sv[1] and sv[2:] == [True, 1, 1], sv
        assert 'YOU PLAYED H-pawn one square' in ' '.join(k.inner_text('#pastwhy').split())
        k.keyboard.press('ArrowLeft'); k.wait_for_timeout(250); assert k.locator('#pastwhy .wycard').count() == 0
        k.keyboard.press('ArrowRight'); k.wait_for_timeout(250); assert k.locator('#pastwhy .wycard').count() == 1, 'and the arrow keys come back to it'
        kc.close()

        # ---- on a phone the panel is under the board, and the page never moves by itself: the header and the tabs have
        # stepped aside, so the verdict and what to do now are under the board; Why, beside the verdict, says the reasons
        # are further down and a tap goes there; Show me, tapped down the page, brings the board back
        ph = b.new_context(viewport={'width': 390, 'height': 664}, is_mobile=True, has_touch=True, device_scale_factor=2); q = ph.new_page(); hook(q, 'phone')
        q.goto(APP + '#drill'); q.wait_for_timeout(1000)
        q.evaluate("useSide('w'); startDrillLine('fried-liver', '', null, {from0: true})"); q.wait_for_timeout(700)
        my_turn(q, 5); y0 = q.evaluate("pageY()"); b0 = q.evaluate("Math.round(document.getElementById('db').getBoundingClientRect().top)")
        wrong(q, 'd3'); q.wait_for_timeout(900)
        ph1 = q.evaluate("""(() => { const R = e => e.getBoundingClientRect(), b = R(document.getElementById('db')), c = R(document.querySelector('.wycard')), w = document.querySelector('.wycard .wywhy'), cue = document.getElementById('cue');
          return {y: pageY(), board: Math.round(b.top), gap: Math.round(c.top - b.bottom), inplay: document.documentElement.classList.contains('inplay'), header: getComputedStyle(document.querySelector('header.top')).display,
            head: [...document.querySelectorAll('#dpanel .dpanel > .kicker, #dpanel .dpanel > .opn, #dpanel .dpanel > .progressbar, #dpanel .dpanel > .status')].filter(e => getComputedStyle(e).display !== 'none').length,
            wide: document.documentElement.scrollWidth, title: Math.round(R(document.querySelector('.wycard .wyt')).bottom), go: Math.round(R(document.querySelector('.wycard .wygo')).bottom), goText: document.querySelector('.wycard .wygo').innerText.trim(),
            why: [w.innerText.trim(), getComputedStyle(w).visibility, Math.round(R(w).height), Math.round(R(w).bottom)], side: Math.round(R(document.querySelector('.wycard .wyside')).top), cue: !!(cue && !cue.hidden), h: innerHeight}; })()""")
        print('on a phone:', ph1)
        assert ph1['y'] == y0 and ph1['board'] == b0, ('the page did not move', ph1, y0, b0)
        assert ph1['inplay'] and ph1['header'] == 'none' and ph1['head'] == 0 and ph1['gap'] < 60 and ph1['wide'] <= 390, ph1
        assert ph1['title'] < ph1['h'] and ph1['go'] <= ph1['h'] and ph1['goText'] == 'Your turn again. Play the green arrow.', ('the verdict and what to do now are on the screen', ph1)
        assert ph1['why'][0] == 'Why' and ph1['why'][1] == 'visible' and ph1['why'][2] >= 40 and ph1['why'][3] < ph1['h'] and ph1['side'] > ph1['h'] - 64 and not ph1['cue'], ('Why says the reasons are further down', ph1)
        q.screenshot(path=out + 'why_phone.png')
        q.tap('.wycard .wywhy'); q.wait_for_timeout(700)
        ph2 = q.evaluate("(() => { const s = document.querySelector('.wycard .wyside').getBoundingClientRect(); return [pageY() > 0, Math.round(s.top), getComputedStyle(document.querySelector('.wycard .wywhy')).visibility]; })()")
        print('  after Why:', ph2); assert ph2[0] and 0 <= ph2[1] <= 140 and ph2[2] == 'hidden', ph2
        q.evaluate("document.getElementById('whyShow').scrollIntoView({block: 'center'})"); q.wait_for_timeout(200); q.tap('#whyShow'); q.wait_for_timeout(1200)
        sh = q.evaluate("(() => { const r = document.getElementById('db').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight, !!S.drill.demo]; })()")
        print('  Show me, from down the page:', sh); assert 0 <= sh[0] <= 120 and sh[1] <= sh[2] and sh[3], 'the board comes back into view to show it'
        q.wait_for_function("S.drill && !S.drill.demo", timeout=15000)
        # with the reasons off the screen and the verdict too (the page scrolled up past them is not possible here: a
        # short screen), the pill at the bottom says it; the right move takes the card and the pill away
        q.set_viewport_size({'width': 390, 'height': 480}); q.evaluate("pageTo(0, 'auto')"); q.wait_for_timeout(400)
        cue = q.evaluate("(() => { const c = document.getElementById('cue'); return c && [!c.hidden, c.innerText.trim(), Math.round(c.getBoundingClientRect().height), Math.round(innerHeight - c.getBoundingClientRect().bottom)]; })()")
        print('  a short screen:', cue); assert cue and cue[0] and cue[1] == 'See why' and cue[2] >= 44 and 0 < cue[3] < 40, cue
        q.tap('#cue'); q.wait_for_timeout(700); assert q.evaluate("pageY()") > 0 and q.evaluate("document.querySelector('.wycard .wyside').getBoundingClientRect().top") < 200
        u = q.evaluate("expectedMove()[0]"); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(600)
        assert q.locator('.wycard').count() == 0 and q.evaluate("!!(document.getElementById('cue') && !document.getElementById('cue').hidden)") is False
        ph.close()

        # ---- no engine (the page opened as a file): what the board shows is said at once, and nothing is claimed for an engine
        fc = b.new_context(viewport={'width': 1280, 'height': 900}); f = fc.new_page(); hook(f, 'file')
        f.goto(URL + '#drill'); f.wait_for_timeout(900)
        f.evaluate("useSide('w'); startDrillLine('fried-liver', '', null, {from0: true})"); f.wait_for_timeout(400)
        my_turn(f, 5); t = wrong(f, 'd3', wait=False); print('with no engine:', t[:220])
        assert f.evaluate('S.drill.why.eng') is None and 'Black answers: pawn takes the bishop' in t and 'engine' not in t.lower() and 'Looking at it' not in t, t
        assert f.locator('.wycard .wyhd .mki').count() == 1 and f.locator('#whyShow').count() == 1, 'the answer that wins a piece is its own proof'
        my_turn(f, 5); u = f.evaluate('expectedMove()[0]'); f.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); f.wait_for_timeout(400)
        my_turn(f, 6)
        fc.close()
        b.close()
finally:
    site.stop()
print('ERRORS:', errors)
assert not errors
print('why checks passed')
