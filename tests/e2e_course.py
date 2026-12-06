"""End-to-end checks for the course: the path, unit pages, the steps, the games that end a unit, and the threat sets."""
import random
from playwright.sync_api import sync_playwright
from e2e_white import drag, click_move, launch, out
from serve import Site
# over local HTTP: headless Chromium sometimes drops a file:// page's storage across a scripted reload
site = Site(); URL = site.start()
errors = []


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def play(pg, u):
    """Play a move on the drill board (drag for castling, tap-tap otherwise)."""
    k = '1' if pg.evaluate('ME') == 1 else '8'
    if u in (f'e{k}g{k}', f'e{k}c{k}'): drag(pg, f'e{k}', f'h{k}' if u[2] == 'g' else f'a{k}')
    else: click_move(pg, u[:2], u[2:4])


def drill_unit_line(pg):
    """Finish the running drill line without a slip."""
    for _ in range(150):
        st = pg.evaluate("({state: S.drill.state, busy: S.drill.busy})")
        if st['state'] == 'done': break
        if st['busy']: pg.wait_for_timeout(200); continue
        play(pg, pg.evaluate("N[LINES[S.drill.id].n[S.drill.i + 1]].u")); pg.wait_for_timeout(800)
    return pg.evaluate("S.drill.state")


def my_turn(pg):
    """Wait until the running line drill asks for the player's move; returns that move."""
    for _ in range(60):
        st = pg.evaluate("({busy: S.drill.busy, state: S.drill.state, mine: S.drill.i < LINES[S.drill.id].n.length - 1 && isMine(N[LINES[S.drill.id].n[S.drill.i + 1]])})")
        if st['state'] == 'play' and not st['busy'] and st['mine']: break
        pg.wait_for_timeout(150)
    return pg.evaluate("N[LINES[S.drill.id].n[S.drill.i + 1]].u")


def wrong_move(pg, good):
    """A legal move on the drill board that isn't the line's move."""
    return [m for m in pg.evaluate('legalFor()') if m != good and len(m) == 4 and m[:2] != good[:2]][0]


def spar_clean(pg):
    """Play the running sandbox game to the end with the prep moves."""
    for _ in range(200):
        st = pg.evaluate("({state: S.drill.state, busy: S.drill.busy, mine: myTurnAt(S.drill.node)})")
        if st['state'] == 'done': break
        if st['busy'] or not st['mine']: pg.wait_for_timeout(220); continue
        play(pg, pg.evaluate("sbMyKids(sbAt(S.drill)).map(c => N[c].u)[0]")); pg.wait_for_timeout(600)
    return pg.evaluate("({state: S.drill.state, slips: S.drill.slips.length})")


def quiz(pg, wrong_first=()):
    """Answer every position of the running quiz; items whose index is in wrong_first get one wrong move first."""
    n = pg.evaluate('S.quizState.items.length')
    for k in range(n):
        pg.wait_for_timeout(250)
        it = pg.evaluate('S.quizState.items[S.quizState.k]')
        good = (it.get('ok') or it.get('safe'))
        if k in wrong_first:
            bad = [m for m in (it.get('legal') or pg.evaluate('legalFor()')) if m not in good and len(m) == 4]
            play(pg, bad[0]); pg.wait_for_timeout(1300)
            if pg.evaluate('S.quizState.state') == 'refuted':
                assert pg.inner_text('#qpanel').count('answers') >= 1, pg.inner_text('#qpanel')
                pg.click('#qRetry'); pg.wait_for_timeout(250)
        play(pg, good[0]); pg.wait_for_timeout(450)
        assert pg.evaluate('S.quizState.state') == 'shown', pg.evaluate('S.quizState.state')
        pg.click('#qNext'); pg.wait_for_timeout(350)
    return pg.evaluate("({state: S.quizState.state, res: S.quizState.res})")


with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900})
    pg = ctx.new_page(); hook(pg)
    pg.goto(URL); pg.wait_for_timeout(1200)
    assert pg.evaluate('S.view') == 'course', pg.evaluate('S.view')
    # (the openings' path is the page's own list; the endings' units are in their section under it)
    rows = pg.locator('#view > ol.path .urow').count(); print('units', rows, '| locked', pg.locator('.ucard.locked').count(), '| soon', pg.locator('.ucard.soon').count())
    assert rows == 17 and pg.locator('#view > ol.path button.ucard').count() == 1
    assert pg.locator('#egsec .urow').count() == pg.evaluate('EGD.units.length') and pg.locator('[data-cseg]').count() == 0, 'the endings are under the openings, with no switch'
    pg.screenshot(path=out + 'c_course.png', full_page=True)

    # ---- unit 1, a step at a time. Home's button starts step 1. Watch: the arrow and a reason with every move of yours (a
    # wrong move doesn't go and isn't counted); Now you: the same moves from memory; the next step starts where it ended
    pg.click('#cGo'); pg.wait_for_timeout(500)
    w = pg.evaluate("({view: S.view, walk: S.drill.walk, guided: !!S.drill.guided, unit: S.drill.unit, side: SIDE, tab: document.querySelector('.tabs [aria-selected=\"true\"]').dataset.view})")
    assert w == {'view': 'drill', 'walk': {'u': 'w-italian', 'k': 0, 'mode': 'watch'}, 'guided': True, 'unit': 'w-italian', 'side': 'w', 'tab': 'course'}, w
    assert pg.locator('.upbar [data-unit="w-italian"]').count() == 1, 'a way back to the unit over the panel'
    W0 = pg.evaluate("UNIT['w-italian'].walk[0]")
    assert pg.text_content('.wpanel .kicker').startswith('Step 1 of ') and pg.text_content('.wpanel h3') == W0['h'] and W0['rule'] in pg.text_content('.wpanel .grule'), pg.text_content('.wpanel')
    u = my_turn(pg)
    assert pg.evaluate('S.drill.hint') == u and pg.locator('#db .arr.hint').count() == 1
    assert pg.inner_text('.wpanel .gwhy').strip() == W0['say'][0], pg.inner_text('.wpanel')
    i0 = pg.evaluate('S.drill.i'); play(pg, wrong_move(pg, u)); pg.wait_for_timeout(250)
    assert pg.evaluate('[S.drill.i, S.drill.mistakes]') == [i0, 0] and pg.is_visible('.wpanel .gwarn'), pg.inner_text('.wpanel')
    pg.screenshot(path=out + 'c_walk.png')
    play(pg, u); pg.wait_for_timeout(300); my_turn(pg)
    print('walk card:', pg.inner_text('.wpanel .gcoach').replace('\n', ' | ')[:240])
    assert pg.inner_text('.wpanel .gsaid').strip() and pg.inner_text('.wpanel .gwhy').strip() == W0['say'][1], 'the reply named, the next reason up'
    assert drill_unit_line(pg) == 'done'
    assert pg.evaluate("[!!up('w-italian').w0, !up('w-italian').d0, lessonSeen('w', 'setup'), !Prog.rec(S.drill.id)]") == [True, True, True, True], 'watched: the lesson counts as studied, nothing is graded'
    assert pg.locator('#wTry').count() == 1 and 'primary' in pg.get_attribute('#wTry', 'class')
    pg.screenshot(path=out + 'c_walk_watched.png')
    # Now you: no arrow, the line drill's words on a slip. A slip leads with Again and the step doesn't count; clean, it
    # counts and the next step leads
    pg.click('#wTry'); pg.wait_for_timeout(300)
    assert pg.evaluate('[S.drill.walk.mode, S.drill.guided, S.drill.hint]') == ['try', False, None]
    u = my_turn(pg); assert pg.locator('#db .arr.hint').count() == 0, 'no arrow from memory'
    play(pg, wrong_move(pg, u)); pg.wait_for_timeout(700)
    assert pg.evaluate('S.drill.mistakes') == 1 and pg.locator('.wpanel .wycard').count() == 1, "the coach's word on the slip"
    assert drill_unit_line(pg) == 'done'
    acts = pg.evaluate("[...document.querySelectorAll('.wpanel .donebox .lesson-actions .btn')].map(b => [b.id || ('unit:' + (b.dataset.unit || '')), b.classList.contains('primary')])")
    print('walk slip box:', pg.inner_text('.wpanel .donebox').replace('\n', ' | '), acts)
    assert acts[0] == ['wAgain', True] and not any(p for _, p in acts[1:]) and pg.locator('#wNext').count() == 0 and not pg.evaluate("up('w-italian').d0"), acts
    pg.click('#wAgain'); pg.wait_for_timeout(300)
    assert drill_unit_line(pg) == 'done' and pg.evaluate('S.drill.mistakes') == 0 and pg.evaluate("!!up('w-italian').d0")
    nx = pg.inner_text('#wNext'); print('walk clean box:', pg.inner_text('.wpanel .donebox').replace('\n', ' | '))
    W1 = pg.evaluate("UNIT['w-italian'].walk[1]")
    assert nx == 'Step 2: ' + W1['h'] and 'primary' in pg.get_attribute('#wNext', 'class'), nx
    pg.screenshot(path=out + 'c_walk_done.png')
    pg.click('#wNext'); pg.wait_for_timeout(400)
    assert pg.evaluate('[S.drill.walk, S.drill.i]') == [{'u': 'w-italian', 'k': 1, 'mode': 'watch'}, W1['f']]
    # the unit: the steps with the first one done, the same next step on its button; the step's picture is where it ends
    pg.click('.upbar [data-unit="w-italian"]'); pg.wait_for_timeout(400)
    assert pg.evaluate("[S.view, unitSteps(UNIT['w-italian']).map(s => s.key)]") == ['unit', ['walk', 'games']], 'the steps, then the games: no drill, no practice games, no checkpoint'
    rows = pg.evaluate("[...document.querySelectorAll('[data-uwalk]')].map(b => b.innerText.replace(/\\n/g, ' | '))")
    print('step rows:', rows[:3], '…', len(rows))
    assert len(rows) == pg.evaluate("UNIT['w-italian'].walk.length") and 'Done' in rows[0] and 'Done' not in rows[1]
    assert pg.inner_text('#uGo') == 'Step 2: ' + W1['h'] and pg.inner_text('.step.next h3').startswith('Step by step'), pg.inner_text('#uGo')
    pg.click('#iNext'); pg.wait_for_timeout(200)
    assert pg.text_content('.ideacap h3') == W1['h'] and W1['rule'].split('. ')[0] in pg.text_content('.ideacap'), pg.text_content('.ideacap')
    pg.screenshot(path=out + 'c_unit_walk.png', full_page=True)
    # ---- the last step: a game won without a slip down each of the unit's lines, the other side choosing the line
    pg.evaluate("(() => { const U = UNIT['w-italian'], p = upW(U.id); U.walk.forEach((w, k) => { p['w' + k] = p['w' + k] || Date.now(); p['d' + k] = p['d' + k] || Date.now(); }); Prog.save(); render(); })()"); pg.wait_for_timeout(300)
    n_lines = pg.evaluate("UNIT['w-italian'].lines.length")
    assert pg.inner_text('#uGo') == 'Win your first game' and pg.locator('.step.next .wonrow').count() == n_lines, pg.inner_text('#uGo')
    pg.click('[data-ustep="games"]'); pg.wait_for_timeout(600)
    assert pg.evaluate("[S.view, S.drill.scope, S.drill.odds]") == ['sandbox', 'u:w-italian', 'real']
    # a game with a slip wins nothing
    for _ in range(80):
        st = pg.evaluate("({busy: S.drill.busy, mine: myTurnAt(S.drill.node), state: S.drill.state})")
        if st['state'] == 'done' or (st['mine'] and not st['busy']): break
        pg.wait_for_timeout(150)
    good = pg.evaluate("sbMyKids(sbAt(S.drill)).map(c => N[c].u)[0]")
    play(pg, [m for m in pg.evaluate('legalFor()') if m != good and len(m) == 4][0]); pg.wait_for_timeout(700)
    r = spar_clean(pg); assert r['slips'] == 1 and pg.evaluate("gamesWon(UNIT['w-italian'])") == 0, r
    assert 'Not won' in pg.inner_text('.sbcmsg'), pg.inner_text('.sbcmsg')
    won, lines_seen = 0, set()
    for g in range(n_lines + 3):
        pg.click('#sbAgain'); pg.wait_for_timeout(500)
        r = spar_clean(pg); assert r['state'] == 'done' and r['slips'] == 0, r
        line = pg.evaluate('S.drill.line'); lines_seen.add(line); won = pg.evaluate("gamesWon(UNIT['w-italian'])")
        msg = pg.inner_text('.sbcmsg'); print('game', g + 1, line, '->', msg)
        if won < n_lines: assert msg == f'Line won: {won} of {n_lines}' and f'{won} of {n_lines} lines won' in pg.inner_text('.sbcourse'), msg
        else: break
    assert won == n_lines and len(lines_seen) == n_lines, 'each game a line not won yet'
    assert pg.inner_text('.sbcmsg') == 'Unit passed. Unit 2 is open.' and pg.evaluate("unitPassed(UNIT['w-italian']) && unitOpen(UNIT['b-slav']) && !!up('w-italian').pass")
    assert 'primary' in pg.get_attribute('.donebox [data-unit="b-slav"]', 'class'), 'the next unit leads'
    pg.screenshot(path=out + 'c_games_passed.png', full_page=True)
    pg.click('.donebox [data-unit="b-slav"]'); pg.wait_for_timeout(500)
    assert pg.evaluate('[S.view, S.unit, SIDE, FLIP]') == ['unit', 'b-slav', 'b', True]
    pg.screenshot(path=out + 'c_unit_slav.png', full_page=True)

    # ---- unit 2: its games, the first move White's own
    pg.evaluate("(() => { const U = UNIT['b-slav'], p = upW(U.id); U.walk.forEach((w, k) => { p['w' + k] = Date.now(); p['d' + k] = Date.now(); }); Prog.save(); render(); })()"); pg.wait_for_timeout(300)
    pg.click('[data-ustep="games"]'); pg.wait_for_timeout(600)
    assert pg.evaluate("S.drill.scope") == 'u:b-slav'
    for g in range(12):
        r = spar_clean(pg); assert r['state'] == 'done' and r['slips'] == 0, r
        first = pg.evaluate("N[S.drill.hist[1]].u"); assert first == 'd2d4', first
        if pg.evaluate("unitPassed(UNIT['b-slav'])"): break
        pg.click('#sbAgain'); pg.wait_for_timeout(500)
    print('unit 2 games:', pg.evaluate("up('b-slav')"))
    assert pg.evaluate("unitPassed(UNIT['b-slav'])") and pg.evaluate("gamesWon(UNIT['b-slav'])") == pg.evaluate("UNIT['b-slav'].lines.length")
    assert pg.locator('.sbcourse .pdots i.on').count() == pg.evaluate("UNIT['b-slav'].lines.length") and pg.locator('.cban').count() == 0
    assert pg.is_visible('#sbFree') and pg.locator('#sbside [data-sbf]').count() == 0, 'no opening picker during a course game; free play sits under the board'
    pg.screenshot(path=out + 'c_spar_report.png', full_page=True)

    # ---- unit 3: the threat sets face whichever colour you had in that game
    pg.evaluate("openUnit('threats')"); pg.wait_for_timeout(400)
    assert pg.evaluate("unitOpen(UNIT['threats'])")
    pg.screenshot(path=out + 'c_unit_threats.png', full_page=True)
    pg.click('[data-ustep="s1"]'); pg.wait_for_timeout(500)
    sides = pg.evaluate("S.quizState.items.map(i => i.me)")
    pg.screenshot(path=out + 'c_threat_q1.png')
    # first position: a wrong move gets played out and punished, then the retry counts as a miss
    r = quiz(pg, wrong_first=(0, 3)); print('set 1:', r, '| colours', ''.join(sides))
    assert r['res'] == [False, True, True, False] + [True] * (len(r['res']) - 4)
    assert pg.evaluate("up('threats').s1") == len(r['res']) - 2
    pg.screenshot(path=out + 'c_threat_done.png')
    # the board turned for each position: after the set, the loaded book's colour is back
    pg.click('.donebox [data-unit="threats"]'); pg.wait_for_timeout(400)
    assert pg.evaluate('[ME, FLIP]') == [0, True], pg.evaluate('[ME, FLIP, SIDE]')

    # ---- the path now: two passed, unit 3 current, review chips appear once lines are due
    pg.click('.tabs button[data-view="course"]'); pg.wait_for_timeout(400)
    print('meter:', pg.inner_text('.cmeter'), '| current:', pg.inner_text('#view > ol.path .ucard.cur b'))
    assert pg.locator('.ubub.pass').count() == 2
    pg.screenshot(path=out + 'c_course_after.png', full_page=True)

    # ---- links and reloads keep the course place; the Home tab goes back to the path
    pg.goto(URL + '#unit.b-italian'); pg.reload(); pg.wait_for_timeout(900)
    print('deep link b-italian ->', pg.evaluate('[S.view, S.unit, SIDE]'))
    assert pg.evaluate('[S.view, S.unit, SIDE]') == ['unit', 'b-italian', 'b']
    assert 'Pass unit' in pg.inner_text('.lockednote') and 'to open this' in pg.inner_text('.lockednote')
    pg.click('.tabs [data-view="course"]'); pg.wait_for_timeout(400)
    assert pg.evaluate('S.view') == 'course' and pg.locator('.top .sidesw').count() == 0, 'the path, and no colour switch above it'
    print('stored keys:', pg.evaluate("[PERSONA, Object.keys(JSON.parse(localStorage.getItem('italian-playbook-progress-v1'))), Object.keys(Prog.d), JSON.stringify(Prog.d.me)]"))
    stored = pg.evaluate("JSON.parse(localStorage.getItem('italian-playbook-progress-v1')).course")
    print('stored course progress:', {k: v for k, v in stored['u'].items()}, '| lessons seen', list(stored['seen']))
    ctx.close()

    # ---- the rebuilt Black units and the two newer skill units (a fresh browser, nothing passed yet)
    ctx2 = b.new_context(viewport={'width': 1280, 'height': 900}); n2 = ctx2.new_page(); hook(n2)
    n2.goto(URL + '#course'); n2.wait_for_timeout(900)
    assert n2.locator('.ucard.soon').count() == 0 and 'coming soon' not in n2.inner_text('.cmeter')
    for uid, ideas in (('b-scotch', 4), ('b-vienna', 5)):
        n2.evaluate(f"openUnit('{uid}')"); n2.wait_for_timeout(400)
        assert n2.evaluate('[S.view, SIDE, FLIP]') == ['unit', 'b', True] and n2.locator('#ideaBoard').count() == 1
        assert n2.evaluate(f"UNIT['{uid}'].idea.length") == ideas
        assert n2.evaluate(f"unitSteps(UNIT['{uid}']).map(s => s.key + ':' + s.of)") == ['walk:' + str(n2.evaluate(f"UNIT['{uid}'].walk.length")), 'games:' + str(n2.evaluate(f"UNIT['{uid}'].lessons.length"))]
        n2.screenshot(path=out + f'c_unit_{uid}.png', full_page=True)
    for uid, word in (('finish', 'winning'), ('endings', 'ending')):
        n2.evaluate(f"openUnit('{uid}')"); n2.wait_for_timeout(400)
        assert n2.evaluate(f"UNIT['{uid}'].skill") == uid and n2.locator('.step').count() == 3, 'the habit and two sets: no checkpoint'
        n2.screenshot(path=out + f'c_unit_{uid}.png', full_page=True)
        n2.evaluate(f"startQuiz('{uid}', 's1')"); n2.wait_for_timeout(400)
        ask = n2.inner_text('#qpanel .ask'); print(uid, 'asks:', ask)
        assert word in ask.lower()
        n2.screenshot(path=out + f'c_{uid}_q1.png')
        r = quiz(n2, wrong_first=(0,)); print(uid, 'set 1:', r)
        assert r['state'] == 'done' and r['res'][0] is False and all(r['res'][1:])
        # a missed position can be played on with the engine (the board opens on that position)
        n2.click('#qpanel [data-miss="0"]'); n2.wait_for_timeout(500)
        assert n2.evaluate('S.view') == 'explore' and n2.evaluate('S.ex.start') == n2.evaluate('S.quizState.items[0].ff')
        n2.click('#exBack'); n2.wait_for_timeout(400)
        assert n2.evaluate('S.view') == 'quiz'
    ctx2.close()

    # ---- phone, light and dark: no sideways scroll on the path, a unit page or a quiz
    for scheme in ['light', 'dark']:
        ph = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, color_scheme=scheme, is_mobile=True, has_touch=True)
        q = ph.new_page(); hook(q)
        q.goto(URL + '#course'); q.wait_for_timeout(900)
        for what, js in [('course', None), ('unit', "openUnit('w-italian')"), ('games', "doStep(UNIT['w-italian'], 'games')"), ('threat', "startQuiz('threats', 's2')"), ('ending', "startQuiz('endings', 's1')")]:
            if js: q.evaluate(js); q.wait_for_timeout(500)
            ow = q.evaluate('document.documentElement.scrollWidth'); assert ow <= 390, (scheme, what, ow)
            q.screenshot(path=out + f'c_phone_{what}_{scheme}.png', full_page=what in ('course', 'unit'))
        if scheme == 'light':
            # a step on a phone: its end is in the row under the board, Now you and the button that a tap presses
            q.evaluate("startWalk(UNIT['w-italian'], 0, 'watch')"); q.wait_for_timeout(500)
            for _ in range(60):
                d = q.evaluate("({state: S.drill.state, busy: S.drill.busy, hint: S.drill.hint})")
                if d['state'] == 'done': break
                if d['busy'] or not d['hint']: q.wait_for_timeout(150); continue
                q.evaluate(f"tryMove('{d['hint'][:2]}', '{d['hint'][2:4]}')"); q.wait_for_timeout(300)
            q.wait_for_timeout(400)
            bar = q.inner_text('.sbtool .dbar'); print('phone step end:', bar.replace('\n', ' | '))
            assert 'Now you' in bar and q.locator('.dbar [data-donego]').count() == 1, bar
            ow = q.evaluate('document.documentElement.scrollWidth'); assert ow <= 390, ('walk', ow)
            q.screenshot(path=out + 'c_phone_walk_done.png')
            q.click('.dbar [data-donego]'); q.wait_for_timeout(400)
            assert q.evaluate('[S.drill.walk.mode, S.drill.hint]') == ['try', None]
        ph.close()
    print('ERRORS:', errors[:10])
    assert not errors
    b.close()
site.stop()
