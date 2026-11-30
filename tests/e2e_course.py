"""End-to-end checks for the course: the path, unit pages, unit drills, practice games, checkpoints and the threat sets."""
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
        play(pg, pg.evaluate("sbMyKids(S.drill.node).map(c => N[c].u)[0]")); pg.wait_for_timeout(600)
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

    # ---- unit 1: idea, a lesson played along with the arrows, the same line from memory, the checkpoint
    pg.click('#cGo'); pg.wait_for_timeout(500)
    assert pg.evaluate('[S.view, S.unit, SIDE]') == ['unit', 'w-italian', 'w']
    for _ in range(3): pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(120)
    assert pg.evaluate("!!up('w-italian').idea")
    assert pg.inner_text('#uGo').startswith('Play along: '), pg.inner_text('#uGo')
    print('learn step:', pg.locator('.step').nth(1).inner_text().replace('\n', ' | '))
    pg.click('[data-ulesson="center"]'); pg.wait_for_timeout(500)
    g = pg.evaluate("({view: S.view, guided: !!S.drill.guided, unit: S.drill.unit, tab: document.querySelector('.tabs [aria-selected=\"true\"]').dataset.view})")
    assert g == {'view': 'drill', 'guided': True, 'unit': 'w-italian', 'tab': 'course'}, g
    assert pg.locator('.crumbs [data-unit="w-italian"]').count() == 1, 'a way back to the unit above the board'
    # the arrow shows the move on every one of the player's turns; a wrong move doesn't go and isn't counted
    lid = pg.evaluate('S.drill.id'); u = my_turn(pg)
    assert pg.evaluate('S.drill.hint') == u and pg.locator('#db .arr.hint').count() == 1
    assert pg.inner_text('.gcoach .gmove').strip() == pg.evaluate("N[LINES[S.drill.id].n[S.drill.i + 1]].l"), pg.inner_text('.gcoach')
    i0 = pg.evaluate('S.drill.i'); play(pg, wrong_move(pg, u)); pg.wait_for_timeout(250)
    assert pg.evaluate('[S.drill.i, S.drill.mistakes, (S.drill.slipAt || []).length]') == [i0, 0, 0]
    assert pg.is_visible('.gcoach .gwarn'), pg.inner_text('.gcoach')
    pg.screenshot(path=out + 'c_guided.png')
    play(pg, u); pg.wait_for_timeout(300); my_turn(pg)
    print('guided card:', pg.inner_text('.gcoach').replace('\n', ' | ')[:240])
    assert pg.evaluate('S.drill.hint') and pg.inner_text('.gcoach .gsaid').strip(), 'the reply named, the next arrow up'
    assert drill_unit_line(pg) == 'done'
    assert pg.evaluate(f"lessonSeen('w', 'center') && !Prog.rec('{lid}')"), 'played along: the lesson counts as studied, the line is not graded'
    assert pg.locator('#gMem').count() == 1 and pg.locator('.crumbs [data-unit="w-italian"]').count() == 1
    assert pg.locator('#coach .cbub').count() == 0, 'no Drill-tab tip in a course line: ' + (pg.inner_text('#coach .cbub') if pg.locator('#coach .cbub').count() else '')
    print('guided done:', pg.inner_text('.dpanel').replace('\n', ' | ')[:240])
    pg.screenshot(path=out + 'c_guided_done.png')
    # the notes from there keep the way back to the unit, and Play along on that page carries the unit along
    pg.click('.dpanel .lesson-actions [data-line]'); pg.wait_for_timeout(400)
    assert pg.evaluate('[S.view, S.studyFrom, S.unit, S.line]') == ['study', 'unit', 'w-italian', lid] and pg.locator('.crumbs [data-unit="w-italian"]').count() == 1
    pg.click('#playAlong'); pg.wait_for_timeout(500)
    assert pg.evaluate('[S.view, !!S.drill.guided, S.drill.unit, S.drill.id]') == ['drill', True, 'w-italian', lid]
    assert drill_unit_line(pg) == 'done' and pg.locator('#gMem').count() == 1
    # from memory: a slip keeps the same line in front (Again leads), clean leads on to the unit's next thing
    pg.click('#gMem'); pg.wait_for_timeout(300)
    assert pg.evaluate('[S.drill.id, !!S.drill.guided, S.drill.unit, S.drill.hint]') == [lid, False, 'w-italian', None]
    u = my_turn(pg); assert pg.locator('#db .arr.hint').count() == 0, 'no arrow from memory'
    play(pg, wrong_move(pg, u)); pg.wait_for_timeout(700)
    assert drill_unit_line(pg) == 'done' and pg.evaluate('S.drill.mistakes') == 1
    acts = pg.evaluate("[...document.querySelectorAll('.donebox .lesson-actions .btn')].map(b => [b.id || ('unit:' + (b.dataset.unit || '')), b.classList.contains('primary')])")
    print('slip done box:', pg.inner_text('.donebox').replace('\n', ' | ')[:200], '|', acts)
    assert acts[0] == ['dAgain', True] and not any(p for _, p in acts[1:]) and pg.locator('#dUnitNext').count() == 0, acts
    pg.click('#dAgain'); pg.wait_for_timeout(300)
    assert drill_unit_line(pg) == 'done' and pg.evaluate('S.drill.mistakes') == 0
    nx = pg.inner_text('#dUnitNext'); print('clean done box:', pg.inner_text('.donebox').replace('\n', ' | ')[:200])
    assert nx.startswith('Next: play along · ') and 'primary' in pg.get_attribute('#dUnitNext', 'class'), nx
    pg.click('.donebox [data-unit="w-italian"]'); pg.wait_for_timeout(400)
    print('drill step:', pg.locator('.step').nth(2).locator('.cnt').inner_text())
    pg.click('[data-ustep="cp"]'); pg.wait_for_timeout(500)
    pg.screenshot(path=out + 'c_checkpoint.png')
    r = quiz(pg, wrong_first=(2,)); print('checkpoint 1:', r)
    assert r['state'] == 'done' and r['res'].count(True) == 5
    pg.screenshot(path=out + 'c_checkpoint_done.png')
    assert pg.evaluate("unitPassed(UNIT['w-italian']) && unitOpen(UNIT['b-slav'])")
    pg.click('.donebox [data-unit="b-slav"]'); pg.wait_for_timeout(500)
    assert pg.evaluate('[S.view, S.unit, SIDE, FLIP]') == ['unit', 'b-slav', 'b', True]
    pg.screenshot(path=out + 'c_unit_slav.png', full_page=True)

    # ---- unit 2: a practice game against the unit's lines, then the checkpoint
    pg.click('[data-ustep="spar"]'); pg.wait_for_timeout(600)
    assert pg.evaluate("S.drill.scope") == 'u:b-slav'
    random.seed(3)
    for g in range(2):
        r = spar_clean(pg); assert r['state'] == 'done' and r['slips'] == 0, r
        first = pg.evaluate("N[S.drill.hist[1]].u"); assert first == 'd2d4', first
        if g == 0: pg.click('#sbAgain'); pg.wait_for_timeout(500)
    print('practice games:', pg.evaluate("up('b-slav')"))
    assert pg.evaluate("up('b-slav').spar") == 2
    top = pg.inner_text('.sbcourse'); print('course strip:', top.replace('\n', ' | '))
    assert '2 of 3 clean' in top and pg.locator('.sbcourse .pdots i.on').count() == 2 and pg.locator('.cban').count() == 0
    assert pg.is_visible('#sbFree') and pg.locator('#sbside [data-sbf]').count() == 0, 'no opening picker during a course game; free play sits under the board'
    bx, fx = pg.locator('#db').bounding_box(), pg.locator('#sbFree').bounding_box(); assert fx['y'] > bx['y'] + bx['height'] and abs(fx['width'] - bx['width']) < 4
    pg.screenshot(path=out + 'c_spar_report.png', full_page=True)
    pg.click('.donebox [data-unit="b-slav"]'); pg.wait_for_timeout(400)
    pg.click('[data-ustep="cp"]'); pg.wait_for_timeout(500)
    r = quiz(pg); print('checkpoint 2:', r); assert r['res'].count(True) == 6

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

    # ---- links and reloads keep the course place; the Course tab goes back to the path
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
        n2.screenshot(path=out + f'c_unit_{uid}.png', full_page=True)
        n2.evaluate(f"startQuiz('{uid}', 'cp')"); n2.wait_for_timeout(400)
        r = quiz(n2); print(uid, 'checkpoint:', r); assert r['res'].count(True) == 6
    for uid, word in (('finish', 'winning'), ('endings', 'ending')):
        n2.evaluate(f"openUnit('{uid}')"); n2.wait_for_timeout(400)
        assert n2.evaluate(f"UNIT['{uid}'].skill") == uid and n2.locator('.step').count() == 4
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
        for what, js in [('course', None), ('unit', "openUnit('w-italian')"), ('quiz', "startQuiz('w-italian', 'cp')"), ('threat', "startQuiz('threats', 's2')"), ('ending', "startQuiz('endings', 'cp')")]:
            if js: q.evaluate(js); q.wait_for_timeout(500)
            ow = q.evaluate('document.documentElement.scrollWidth'); assert ow <= 390, (scheme, what, ow)
            q.screenshot(path=out + f'c_phone_{what}_{scheme}.png', full_page=what in ('course', 'unit'))
        ph.close()
    print('ERRORS:', errors[:10])
    assert not errors
    b.close()
site.stop()
