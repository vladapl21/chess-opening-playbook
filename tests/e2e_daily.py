"""The daily habit and what comes with it: today's five in Drill, the streak, the mark on the Drill tab, badges with the
coach's medal, the profile, settings that arrive from another device, the footer, and the engine board that steps back
to move one."""
from playwright.sync_api import sync_playwright
from e2e_white import launch, URL, out, click_move
errors = []


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def play_line(pg, slip=False):
    """Play the drill line on the board to its end; one wrong move first if asked."""
    for _ in range(160):
        st = pg.evaluate('({state: S.drill.state, busy: S.drill.busy})')
        if st['state'] == 'done': return
        if st['busy']: pg.wait_for_timeout(150); continue
        u = pg.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u')
        if slip:
            wrong = pg.evaluate(f"(DATA.legal[String(dNode())] || []).find(m => m !== '{u}' && m.length === 4)")
            pg.evaluate(f"tryMove('{wrong[:2]}', '{wrong[2:4]}')"); pg.wait_for_timeout(700); slip = False
            continue
        pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(720)
    raise AssertionError('line did not finish')


with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL); pg.wait_for_timeout(900)

    # ---- no colour switch in the header and no count on Train; a mark on Train until today's five are done
    assert pg.locator('.top .sidesw, .tabs .badge').count() == 0
    assert pg.is_visible('#drillDot') and pg.inner_text('#drillDot') == '!'
    assert pg.is_visible('#meBtn') and pg.inner_text('#meN').strip() == '0' and pg.inner_text('#meBtn').split() == ['Day', 'streak', '0']      # (in the sidebar the streak is a row: its picture, its name, its number)
    foot = pg.inner_text('#foot'); print('footer:', foot.replace('\n', ' | ')); assert '© ' in foot and 'coach' not in foot and 'Stockfish' not in foot   # the copyright only: where a playbook came from isn't the same for everyone

    # ---- today's five: the oldest slip first, from either book, from move one
    pg.evaluate("""(() => { const t = Date.now();
        Prog.d.lines['bi-main'] = {box: 0, seen: 2, clean: 1, last: t - 5 * DAY, due: t - 5 * DAY};       // a Black line slipped on five days ago
        Prog.d.lines['center'] = {box: 0, seen: 1, clean: 0, last: t - 2 * DAY, due: t - 2 * DAY};        // a White line slipped on two days ago
        Prog.d.lines['grab'] = {box: 2, seen: 3, clean: 2, last: t - 3 * DAY, due: t - DAY};              // due, no slip
        Prog.saveLocal(); })()""")
    nxt = pg.evaluate('dailyNext()'); print('first of today:', nxt); assert nxt == {'s': 'b', 'id': 'bi-main', 'why': 'You slipped here last time'}
    pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(400)
    t0 = pg.inner_text('.today'); assert 'Start today' in t0 and '0' in t0
    assert pg.locator('.dmore, .mch, [data-drill]').count() == 0 and pg.locator('.trnbook').count() == 2, 'Train: today, the spots for you and your openings; no list of lines to pick from'
    pg.screenshot(path=out + 'd_today.png')
    pg.click('#dailyGo'); pg.wait_for_timeout(600)
    d = pg.evaluate('[SIDE, S.drill.id, S.drill.s0, S.drill.daily, S.drill.msgWhy]'); print('drill:', d)
    assert d == ['b', 'bi-main', 0, True, 'You slipped here last time'], 'the Black slip, played from move one'
    assert pg.evaluate("document.getElementById('coach').querySelector('.cbub')") is None, 'the coach is quiet while a line is played'
    play_line(pg, slip=True)
    assert pg.evaluate('[Daily.count(), Prog.rec("bi-main").box]') == [1, 0]
    order = [pg.evaluate('S.drill.id')]
    for k in range(4):
        pg.click('#dDaily'); pg.wait_for_timeout(500)
        order.append(pg.evaluate('S.drill.id'))
        if k == 0: assert pg.evaluate('[SIDE, S.drill.id]') == ['w', 'center'], 'then the White slip'
        if k == 1: assert pg.evaluate('S.drill.id') == 'grab', 'then what is due'
        play_line(pg)
    print('today:', order); assert len(set(order)) == 5
    st = pg.evaluate('({n: Daily.count(), streak: Daily.streak(), dot: document.getElementById("drillDot").hidden, chip: document.getElementById("meN").textContent})')
    print('after five:', st); assert st == {'n': 5, 'streak': 1, 'dot': True, 'chip': '1'}
    bub = pg.inner_text('#coach .cbub'); print('coach:', bub.replace('\n', ' | ')); assert "today's five" in bub.lower() or 'New badge' in bub
    assert 'Keep going' in pg.inner_text('.donebox') and 'Done for today' in pg.inner_text('.donebox')
    pg.screenshot(path=out + 'd_five.png')
    pg.click('#dToday'); pg.wait_for_timeout(300); assert pg.evaluate('S.drill') is None and pg.locator('.today.done').count() == 1 and '5' in pg.inner_text('.today .tring')

    # ---- the streak: days in a row, today counted once it is done; two devices' days add up
    pg.evaluate("""(() => { const D = Prog.d.days; D[dayKey(-1)] = ['a','b','c','d','e']; D[dayKey(-2)] = ['a','b','c','d','e','f']; D[dayKey(-7)] = 9; Prog.save(); })()""")
    pg.wait_for_timeout(300)
    assert pg.evaluate('[Daily.streak(), Daily.best()]') == [3, 3]
    bub = pg.inner_text('#coach .cbub'); print('streak medal:', bub.replace('\n', ' | ')); assert 'New badge: Three in a row' in bub
    m = pg.evaluate("""(() => { const k = dayKey(); const x = mergeProg({days: {[k]: ['a', 'b', 'c']}}, {days: {[k]: ['c', 'd', 'e'], '2026-01-01': 7}}); return [x.days[k].length, x.days['2026-01-01']]; })()""")
    assert m == [5, 7], m
    y = pg.evaluate("(() => { const keep = Prog.d.days; Prog.d.days = {[dayKey(-1)]: ['a','b','c','d','e'], [dayKey(-2)]: ['a','b','c','d','e']}; const r = [Daily.streak(), Daily.done(0)]; Prog.d.days = keep; return r; })()")
    assert y == [2, False], 'an open today keeps yesterday\'s streak alive'
    # the flame takes a new colour as the streak grows: at 5, 10, 20, 30, 50 and 100 days
    fl = pg.evaluate("""(() => { const keep = Prog.d.days, got = [];
        for (const n of [1, 4, 5, 9, 10, 20, 30, 50, 100]){ Prog.d.days = {}; for (let i = 0; i < n; i++) Prog.d.days[dayKey(-i)] = ['a','b','c','d','e']; render();
          got.push([Daily.streak(), +document.documentElement.dataset.flame, getComputedStyle(document.querySelector('#meBtn .flame')).fill]); }
        Prog.d.days = keep; render(); return got; })()""")
    print('flame by streak:', [(x[0], x[1]) for x in fl])
    assert [x[0] for x in fl] == [1, 4, 5, 9, 10, 20, 30, 50, 100] and [x[1] for x in fl] == [0, 0, 1, 1, 2, 3, 4, 5, 6], fl
    assert len({x[2] for x in fl}) == 7, 'a colour of its own for every step'

    # ---- a streak on hold, and won back. A missed day doesn't end a streak at once: for three days it is on hold, and
    # today's five bring it back with the missed days bridged (not counted). A fourth missed day ends it. All of it is
    # read from the days, so two devices agree. (x: five lines that day; the last one is today.)
    PAT = """(pat) => { const keep = Prog.d.days, D = Prog.d.days = {}; [...pat].forEach((c, i) => { if (c === 'x') D[dayKey(-(pat.length - 1 - i))] = ['a', 'b', 'c', 'd', 'e']; });
      const h = Daily.hold(), r = [Daily.streak(), h ? [h.missed, h.left] : null, Daily.best(), Daily.back(), [-6, -5, -4, -3, -2, -1, 0].map(o => (Daily.state(o) || '.')[0]).join(''), Shop.earned().streak];
      Prog.d.days = keep; return r; }"""
    want = {'xxxxx.': [5, None, 5, False, '.ooooo.', 1],          # yesterday done, today open: nothing on hold
            'xxxxx..': [5, [1, 3], 5, False, 'ooooog.', 1],        # one day missed: on hold, three days to win it back
            'xxxxx...': [5, [2, 2], 5, False, 'oooogg.', 1],
            'xxxxx....': [5, [3, 1], 5, False, 'oooggg.', 1],      # three missed: today is the last day
            'xxxxx.....': [0, None, 5, False, 'oo.....', 1],       # four missed: gone
            'xxxxx..x': [6, None, 6, True, 'ooookko', 2],          # won back: the missed days are bridged, not counted
            'xxx....x': [1, None, 3, False, 'oo....o', 1],         # four missed days are not bridged
            'xxx..xx': [5, None, 5, False, 'oookkoo', 1]}
    for pat, w in want.items():
        got = pg.evaluate(PAT, pat); assert got == w, (pat, got, w)
    print('streak on hold and won back:', len(want), 'patterns')
    m = pg.evaluate("""(() => { const day = ['a', 'b', 'c', 'd', 'e'], a = {days: {[dayKey(-3)]: day, [dayKey(-4)]: day}}, b = {days: {[dayKey(0)]: day}}, keep = Prog.d.days;
      Prog.d.days = mergeProg(a, b).days; const r = [Daily.streak(), Daily.back()]; Prog.d.days = keep; return r; })()""")
    assert m == [3, True], ('five lines on another device win the streak back on this one', m)
    # on the page: the flame goes grey with its number standing, the Today card offers to recover it and says how long
    # there is, the week shows the missed days, and the coach says it once on each of those days, with the button
    keep = pg.evaluate("""(() => { const keep = JSON.stringify(Prog.d.days), D = Prog.d.days = {}; for (let k = 2; k < 9; k++) D[dayKey(-k)] = ['a', 'b', 'c', 'd', 'e'];
      Badges.queue = []; Coach.hush(); Coach.seen = {}; Coach.lastView = null; S.drill = S.drillState = null; go('sandbox'); return keep; })()""")
    pg.wait_for_timeout(400)
    bub = ' '.join(pg.inner_text('#coach .cbub').split()); print('on hold, the coach:', bub)
    assert 'Your streak is on hold' in bub and "Today's five bring it back" in bub and '3 days left' in bub and '7' in bub and pg.locator('#coach [data-cgo="daily"]').count() == 1
    chip = pg.evaluate("[document.getElementById('meBtn').className.includes('hold'), document.getElementById('meN').textContent, document.documentElement.dataset.flame, document.getElementById('meBtn').getAttribute('aria-label')]")
    assert chip[:3] == [True, '7', '0'] and 'on hold' in chip[3], chip
    pg.screenshot(path=out + 'd_hold.png')
    pg.evaluate("Coach.hush(); go('course')"); pg.wait_for_timeout(300)
    assert pg.locator('#coach .cbub').count() == 0 or 'on hold' not in pg.inner_text('#coach .cbub'), 'said once that day'
    pg.evaluate("Coach.hush(); go('drill')"); pg.wait_for_timeout(300)
    card = ' '.join(pg.inner_text('.today').split()); print('  the Today card:', card)
    assert 'Recover your streak' in card and 'streak on hold' in card and '3 days left' in card and pg.locator('.today .week li.gap').count() == 1 and pg.locator('.today .streak.hold').count() == 1
    pg.screenshot(path=out + 'd_hold_card.png')
    pg.click('#meBtn'); pg.wait_for_timeout(300); assert 'day streak on hold · 3 days left' in ' '.join(pg.inner_text('#acctPanel .pstreak').split()); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # the coach's button starts today's five; the fifth line wins the streak back, and the coach says so
    pg.evaluate("Coach.seen = {}; Coach.lastView = null; go('sandbox')"); pg.wait_for_timeout(300); pg.click('#coach [data-cgo="daily"]'); pg.wait_for_timeout(600)
    assert pg.evaluate("[S.view, S.drill.daily, S.drill.state]") == ['drill', True, 'play'] and pg.locator('#coach .cbub').count() == 0
    pg.evaluate("(() => { const k = dayKey(); Prog.d.days[k] = ['q1', 'q2', 'q3', 'q4']; })()")
    play_line(pg); pg.wait_for_timeout(500)
    back = pg.evaluate("[Daily.streak(), Daily.hold(), Daily.back(), document.getElementById('meBtn').className.includes('hold'), document.getElementById('meN').textContent]")
    bub = ' '.join(pg.inner_text('#coach .cbub').split()); print('  won back:', back, '|', bub)
    assert back == [8, None, True, False, '8'] and ('Streak recovered' in bub or 'New badge' in bub), (back, bub)
    pg.evaluate("S.drill = S.drillState = null; Coach.hush(); go('drill')"); pg.wait_for_timeout(300)
    assert pg.locator('.today .week li.kept').count() == 1 and 'days in a row' in pg.inner_text('.today')
    pg.screenshot(path=out + 'd_back.png')
    pg.evaluate("(k) => { Prog.d.days = JSON.parse(k); Prog.save(); Badges.queue = []; Coach.hush(); render(); renderChrome(); }", keep); pg.wait_for_timeout(300)

    # ---- badges: earned quietly the first time, then the coach brings a medal; the profile shows them all
    got = pg.evaluate('Object.keys(Prog.d.badges || {})'); print('badges so far:', got); assert 'l1' in got and 's3' in got
    assert 'l10' not in got
    pg.evaluate("Badges.queue = []; Coach.hush()")
    pg.evaluate("for (let k = 0; k < 10; k++) Prog.d.lines['x' + k] = {box: 1, seen: 1, clean: 1, last: Date.now(), due: Date.now() + DAY}; useSide('w'); startDrillLine('setup')"); pg.wait_for_timeout(400)
    pg.evaluate('Prog.save()'); pg.wait_for_timeout(200)
    assert pg.evaluate('Badges.queue.map(B => B.id)') == ['l10'] and pg.evaluate("document.querySelector('#coach .cbub')") is None, 'held back while a line is played'
    play_line(pg); pg.wait_for_timeout(400)
    bub = pg.inner_text('#coach .cbub'); print('medal:', bub.replace('\n', ' | ')); assert 'New badge: Ten lines' in bub and pg.locator('#coach .cmedal svg').count() == 1
    pg.screenshot(path=out + 'd_medal.png')
    pg.click('#coach [data-cgo="me"]'); pg.wait_for_timeout(300)
    assert pg.evaluate('Acct.mode') == 'me'
    n_got, n_lock = pg.locator('#acctPanel .bdg.got').count(), pg.locator('#acctPanel .bdg.lock').count(); print('profile badges:', n_got, 'earned,', n_lock, 'locked')
    assert n_got >= 3 and n_lock >= 8 and n_got + n_lock == pg.evaluate('BADGES.length')
    assert pg.locator('#acctPanel .bdg.lock .bprog').count() == n_lock and 'days in a row' in pg.inner_text('#acctPanel .pstreak')
    pg.screenshot(path=out + 'd_profile.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); assert pg.evaluate('Acct.mode') is None
    assert pg.evaluate("mergeProg({badges: {l1: 5}}, {badges: {l1: 3, l10: 9}}).badges") == {'l1': 3, 'l10': 9}

    # ---- the coach's note when a drill line ends, one line: the move that caught you and the line's move there, the same
    # move counted when it catches you again, and a word when it holds; a checkpoint names the lesson
    def play_slip(at=None, bad=None):
        for _ in range(200):
            st = pg.evaluate('({state: S.drill.state, busy: S.drill.busy, i: S.drill.i})')
            if st['state'] == 'done': return
            if st['busy']: pg.wait_for_timeout(120); continue
            u = pg.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u')
            if at is not None and st['i'] + 1 == at: u, at = bad, None
            pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(650)
    pick = pg.evaluate("""(() => { useSide('w'); for (const id of DRILLABLE){ const n = LINES[id].n; for (let i = 1; i < n.length; i++){ if (!isMine(N[n[i]])) continue;
        const w = (N[n[i - 1]].k || []).map(c => N[c]).find(x => (x.g || []).includes('warn') && x.t && x.u.length === 4); if (w) return [id, i, w.u]; } } return null; })()""")
    print('a line with a known mistake beside it:', pick); lid, at, bad = pick
    notes = []
    for k, slip in enumerate((True, True, False)):
        pg.evaluate(f"Coach.hush(); startDrillLine('{lid}', '', null, {{from0: true}})"); pg.wait_for_timeout(500)
        assert pg.locator('.coachnote').count() == 0, 'nothing while the line is played'
        play_slip(at if slip else None, bad); pg.wait_for_timeout(400)
        notes.append(pg.inner_text('.coachnote') if pg.locator('.coachnote').count() else ''); print(f'note {k}:', notes[-1].replace('\n', ' | '))
    mv = (at + 1) // 2
    want = pg.evaluate(f"N[LINES['{lid}'].n[{at}]].l")
    assert f'Move {mv} caught you' in notes[0] and want in notes[0] and len([x for x in notes[0].split('\n') if x.strip()]) <= 3 and pg.evaluate(f"Prog.rec('{lid}').sl[{at}]") == 2, notes[0]
    assert f'Move {mv} has caught you twice' in notes[1] and f'Study move {mv}' in notes[1]
    assert f'Move {mv} held this time' in notes[2]
    assert not any(__import__('re').search(r'\b[KQRBN]?[a-h]x?[a-h]?[1-8]\b', __import__('re').sub(r'\b(f7|f2)\b', '', t)) for t in notes), 'no notation in the notes'
    pg.screenshot(path=out + 'd_note.png')
    uid = pg.evaluate("COURSE.find(U => !U.soon && U.lessons && U.side === 'w').id"); pg.evaluate(f"startQuiz('{uid}', 'cp')"); pg.wait_for_timeout(600)
    for _ in range(80):
        q = pg.evaluate("({state: S.quizState.state, busy: S.quizState.busy})")
        if q['state'] == 'done': break
        if q['busy']: pg.wait_for_timeout(150); continue
        if q['state'] == 'shown': pg.click('#qNext'); pg.wait_for_timeout(250); continue
        mv2 = pg.evaluate("(() => { const Q = S.quizState, it = Q.items[Q.k], L = DATA.legal[String(it.node)] || []; return Q.tries ? it.ans : (L.find(m => !it.ok.includes(m) && m.length === 4) || it.ans); })()")
        pg.evaluate(f"quizTry('{mv2}', '{mv2[2:4]}')"); pg.wait_for_timeout(400)
    qn = pg.inner_text('.coachnote'); print('checkpoint note:', qn.replace('\n', ' | '))
    assert ('misses: ' in qn or 'Your miss: ' in qn) and 'Play it along' in qn and pg.locator('.coachnote [data-guided]').count() == 1
    pg.click('.coachnote [data-guided]'); pg.wait_for_timeout(500)
    assert pg.evaluate('[S.view, !!(S.drill && S.drill.guided), S.drill && S.drill.unit]') == ['drill', True, uid], 'the note leads into a play-along of that lesson'
    pg.evaluate("S.drill = S.drillState = S.quizState = null; go('course')"); pg.wait_for_timeout(300)

    # ---- settings from another device: the newer copy wins, the coach changes face
    pg.evaluate("Prog.d.prefs = Object.assign({}, Prog.d.prefs, {board: ['plum', Date.now() + 1000], who: ['rook', Date.now() + 1000]}); refresh()"); pg.wait_for_timeout(300)
    assert pg.evaluate("[SET.who, SET.board, document.documentElement.dataset.board, coachName()]") == ['rook', 'plum', 'plum', 'Rocco']
    pg.evaluate("Prog.d.prefs = Object.assign({}, Prog.d.prefs, {who: ['pawn', 1]}); refresh()"); pg.wait_for_timeout(200)
    assert pg.evaluate("[SET.who, Prog.d.prefs.who[0], Prog.d.set.who]") == ['rook', 'rook', 'rook'], 'an older copy gives way to this device'
    # a choice made before times were kept beats a device that never chose; the older all-in-one form still reads
    assert pg.evaluate("mergeProg({prefs: {who: ['knight', 0]}}, {set: {who: 'rook', t: 1}}).prefs.who[0]") == 'rook'
    # (staying put across a reload is checked in e2e_shell.py; a file:// page here can lose its storage on a scripted reload)

    # ---- the engine board steps back to move one from where you came in
    pg.evaluate("useSide('w'); openLine('fried-liver')"); pg.wait_for_timeout(400); pg.keyboard.press('End'); pg.wait_for_timeout(300)
    n = pg.evaluate('LINES["fried-liver"].n.length - 1')
    pg.click('#exHere'); pg.wait_for_timeout(500)
    X = pg.evaluate('({start: S.ex.start, base: S.ex.base, i: S.ex.i, n: S.ex.moves.length})'); print('explore:', X)
    assert X['start'] == pg.evaluate('START_FEN') and X['base'] == n and X['i'] == n and X['n'] == n
    assert pg.locator('.timeline .trow').count() == n and pg.locator('.timeline .chip.came').count() == 1
    assert pg.evaluate("exChess().fen()") == pg.evaluate("nodeFen(LINES['fried-liver'].n[LINES['fried-liver'].n.length - 1])")
    pg.screenshot(path=out + 'd_explore.png')
    pg.click('#xFirst'); pg.wait_for_timeout(300); assert pg.evaluate('S.ex.i') == 0 and pg.evaluate('exChess().fen()') == pg.evaluate('START_FEN')
    pg.click('#xCame'); pg.wait_for_timeout(300); assert pg.evaluate('S.ex.i') == n
    pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(300)
    u = pg.evaluate("exChess().moves({verbose: true}).map(m => m.from + m.to).find(x => x !== S.ex.moves[S.ex.i])")
    pg.evaluate(f"exTry('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(300)
    assert pg.evaluate('[S.ex.base, S.ex.moves.length]') == [0, n - 1] and pg.locator('#xCame').count() == 0, 'a new move before the entry point clears the mark'
    pg.wait_for_timeout(1000); pg.reload(); pg.wait_for_timeout(800); assert pg.evaluate('S.view') == 'explore' and pg.evaluate('S.ex.start') == pg.evaluate('START_FEN')

    # ---- phone: Train and the profile fit
    ph = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, color_scheme='dark'); q = ph.new_page(); hook(q)
    q.goto(URL + '#drill'); q.wait_for_timeout(900)
    w = q.evaluate('document.documentElement.scrollWidth'); print('phone train', w); assert w <= 390
    q.screenshot(path=out + 'd_phone_today.png', full_page=True)
    q.click('#meBtn'); q.wait_for_timeout(300); assert q.evaluate('Acct.mode') == 'me'
    assert q.evaluate('document.documentElement.scrollWidth') <= 390 and q.evaluate('document.getElementById("acctPanel").scrollWidth <= document.getElementById("acctPanel").clientWidth + 1')
    q.screenshot(path=out + 'd_phone_profile.png')
    b.close()

print('ERRORS:', errors); assert not errors
print('daily checks passed')
