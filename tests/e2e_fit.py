"""A page with a board is the screen on a wide one (981px and up): the page itself never scrolls, the board's column stands
whole on the screen and never moves, whatever is scrolled or wheeled, and the column beside it (the pane) scrolls by
itself. Every page with a board, in play and finished, at ten desktop sizes from an iPad on its side to a big monitor;
then what the pane does: it keeps its place when it is drawn again, comes back to it on the way back, starts at its top
on a new place, draws the bar's line and its fading foot, makes room for the coach, keeps the Sandbox's Play on the
screen and brings the next game's button up at the end of a game. A window too short for the smallest board scrolls
(html.nostage), with the board whole where the page starts; in one column (a tablet standing up) the board is whole
where the page starts.

A board that moved with a scroll of a few pixels, its last rank on the foot of the screen, was sent back: this suite is
what keeps it from coming back. Over local HTTP with the engine beside the page."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []
site = Site(); URL = site.start()

STAGE = [(1024, 768), (1180, 820), (1280, 720), (1366, 657), (1440, 789), (1512, 860), (1536, 730), (1728, 1000), (1920, 1080), (2560, 1440)]
SHORT = [(1093, 614)]
TALL1 = [(820, 1180), (900, 1000)]

# the pages: what puts each on the screen (a finished game or line is played out by `finish`)
PAGES = [
    ('a lesson', "useSide('w'); openLine('setup', 6)"),
    ('a lesson, the engine on', "useSide('w'); openLine('setup', 6); setTimeout(() => { const e = document.getElementById('cEng'); if (e && e.getAttribute('aria-pressed') !== 'true') e.click(); }, 50)"),
    ('a line drill', "useSide('w'); startDrillLine('setup', '')"),
    ('a line drill, over', "useSide('w'); startDrillLine('setup', '', null, {from0: true})", 'line'),
    ('a step watched', "startWalk(UNIT['w-italian'], 1, 'watch')"),
    ('a step from memory', "startWalk(UNIT['w-italian'], 0, 'try')"),
    ('an opening in Train', "S.drill = S.drillState = null; S.trs = null; Train.openChapter('w', 'italian')"),
    ('a Train session', "S.drill = S.drillState = null; S.trs = null; Train.openChapter('w', 'italian'); setTimeout(() => document.getElementById('trTest').click(), 80)"),
    ('the Sandbox menu', "S.drill = S.sbState = null; go('sandbox')"),
    ('a Sandbox game', "S.drill = S.sbState = null; go('sandbox'); SB_STATE.w.scope = 'italian'; SB_STATE.b.scope = 'none'; sbStart()"),
    ('a Sandbox game, over', "S.drill = S.sbState = null; go('sandbox'); SB_STATE.w.scope = 'italian'; SB_STATE.b.scope = 'none'; sbStart()", 'game'),
    ('the set-up board', "S.drill = S.sbState = null; go('sandbox'); sbSetupStart()"),
    ('the board with the engine', "exploreFrom(START_FEN, {pre: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6'], title: 'Test'})"),
    ('the Endings tab', "S.drill = S.egState = null; S.egTab = 'prac'; go('endings')"),
    ('an ending step watched', "EG.along('eg-bnm', 1)"),
    ('an ending step alone', "EG.practice('eg-bnm', 1)"),
    ('an ending, the whole line', "EG.start(EG.whole(EG.unit('eg-bnm')).id, {unit: 'eg-bnm'})"),
    ('Show me how', "EG.show(EG.whole(EG.unit('eg-bnm')).id, {unit: 'eg-bnm'})"),
    ('a practice set', "startQuiz('threats', 's1')"),
    ('an opening unit', "S.drill = null; openUnit('w-italian')"),
    ('a Black opening unit', "S.drill = null; openUnit(Object.keys(UNIT).find(k => UNIT[k].side === 'b' && !UNIT[k].deep && UNIT[k].kind !== 'skill'))"),
    ('a skill unit', "S.drill = null; openUnit('threats')"),
    ('a deep dive part', "S.drill = null; openUnit(Object.keys(UNIT).find(k => UNIT[k].deep))"),
    ('an endings unit', "S.drill = S.egState = null; EG.openUnit('eg-bnm')"),
    ('another endings unit', "S.drill = S.egState = null; EG.openUnit('eg-q')"),
]

M = """(() => { const R = e => e.getBoundingClientRect(), c = document.querySelector('#view > :is(.sgrid,.ugrid) > .bcol'); if (!c) return null;
  const b = c.querySelector('.board'), rc = R(c), rb = R(b), se = document.scrollingElement, p = document.querySelector('#view > :is(.sgrid,.ugrid) > :is(.ccol,.ucol)'), f = document.getElementById('foot');
  return {ct: rc.top, cb: rc.bottom, bt: rb.top, bb: rb.bottom, bl: rb.left, bw: rb.width, vh: innerHeight, over: se.scrollHeight - se.clientHeight, y: pageY(),
    stage: Stage.on(), nostage: document.documentElement.classList.contains('nostage'), foot: getComputedStyle(f).display,
    pane: p ? {sh: p.scrollHeight, ch: p.clientHeight, top: p.scrollTop, oy: getComputedStyle(p).overflowY, r: [R(p).left, R(p).top, R(p).right, R(p).bottom]} : null}; })()"""


def hook(pg, tag=''):
    pg.on('pageerror', lambda e: errors.append(f'{tag} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{tag} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def finish_line(pg):
    for _ in range(240):
        st = pg.evaluate("({s: S.drill && S.drill.state, b: S.drill && S.drill.busy, mine: S.drill && isMine(N[LINES[S.drill.id].n[S.drill.i + 1]] || {})})")
        if st['s'] == 'done': return
        if st['b'] or not st['mine']: pg.wait_for_timeout(100); continue
        u = pg.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(120)
    raise AssertionError('the line did not end')


def finish_game(pg):
    for _ in range(300):
        st = pg.evaluate("({s: S.drill.state, b: S.drill.busy, over: sbOver(S.drill)})")
        if st['over']: return
        if st['b'] or st['s'] != 'play': pg.wait_for_timeout(100); continue
        kids = pg.evaluate("sbMyKids(sbAt(S.drill)).map(i => N[i].u)")
        if not kids: pg.wait_for_timeout(120); continue
        pg.evaluate(f"tryMove('{kids[0][:2]}', '{kids[0][2:4]}')"); pg.wait_for_timeout(150)
    raise AssertionError('the game did not end')


def put(pg, page):
    name, js = page[0], page[1]
    pg.evaluate("Coach.hush && Coach.hush(); S.drill = S.drillState = S.sbState = S.egState = null")
    pg.evaluate(js); pg.wait_for_timeout(700)
    if len(page) > 2: (finish_line if page[2] == 'line' else finish_game)(pg); pg.wait_for_timeout(700)
    pg.evaluate("Coach.hush && Coach.hush()"); pg.wait_for_timeout(250)


def still(pg, m0, label):
    """Every way of scrolling there is, over the board, beside it and the page's own: the board stays where it is."""
    x, y = m0['bl'] + m0['bw'] / 2, (m0['bt'] + m0['bb']) / 2
    pg.mouse.move(x, y); pg.mouse.wheel(0, 500); pg.wait_for_timeout(120); pg.mouse.wheel(0, -300); pg.wait_for_timeout(120)
    pg.mouse.move(x, min(m0['vh'] - 3, m0['cb'] + 2)); pg.mouse.wheel(0, 600); pg.wait_for_timeout(120)
    pg.evaluate("pageTo(1e6, 'auto')"); pg.keyboard.press('PageDown'); pg.wait_for_timeout(150)
    m1 = pg.evaluate(M)
    assert abs(m1['bt'] - m0['bt']) < .5 and abs(m1['bl'] - m0['bl']) < .5, (label, 'the board moved with a scroll', m0, m1)
    return m1


try:
  with sync_playwright() as p:
    b = launch(p)
    # ---- every page with a board, at every desktop size: no scroll, the column whole, the board still
    for w, h in STAGE:
        c = b.new_context(viewport={'width': w, 'height': h}); pg = c.new_page(); hook(pg, f'{w}x{h}')
        pg.goto(URL + '#course'); pg.wait_for_timeout(1200)
        worst = []
        for page in PAGES:
            put(pg, page); label = f'{w}x{h} {page[0]}'
            m0 = pg.evaluate(M); assert m0, (label, 'no board column')
            assert m0['stage'] and not m0['nostage'], (label, 'the page is the screen', m0)
            assert m0['over'] <= 0 and m0['foot'] == 'none', (label, 'nothing to scroll the page by, and no footer', m0)
            assert m0['ct'] >= 0 and m0['cb'] <= h - 2 and m0['bt'] >= 0 and m0['bb'] <= h - 2, (label, 'the board and everything in its column on the screen', m0)
            assert m0['pane'] and m0['pane']['oy'] == 'auto', (label, 'the pane scrolls by itself', m0)
            still(pg, m0, label)
            P = m0['pane']
            if P['sh'] > P['ch'] + 8:
                # (a wheel turned a few notches, as a hand does: headless Chrome lets the first notch of a gesture go now and then)
                pg.mouse.move((P['r'][0] + P['r'][2]) / 2, (P['r'][1] + P['r'][3]) / 2)
                for _ in range(3): pg.mouse.wheel(0, 100); pg.wait_for_timeout(90)
                pg.wait_for_timeout(200)
                m2 = pg.evaluate(M)
                assert m2['pane']['top'] > P['top'] and abs(m2['bt'] - m0['bt']) < .5, (label, 'a wheel over the pane scrolls the pane and leaves the board', P, m2['pane'], m0['bt'], m2['bt'])
            worst.append(h - m0['cb'])
        print(f'{w}x{h}: {len(PAGES)} pages, the column\'s foot {min(worst):.0f}px above the screen\'s at the least', flush=True)
        if (w, h) == (1280, 720):
            put(pg, PAGES[2]); pg.screenshot(path=out + 'f_drill_1280x720.png')
            put(pg, PAGES[-2]); pg.screenshot(path=out + 'f_endings_unit_1280x720.png')
        c.close()

    # ---- a window too short for the smallest board and its rows: the page scrolls, the board whole where it starts
    for w, h in SHORT:
        c = b.new_context(viewport={'width': w, 'height': h}); pg = c.new_page(); hook(pg, f'{w}x{h}')
        pg.goto(URL + '#course'); pg.wait_for_timeout(1200); n = 0
        for page in PAGES:
            put(pg, page); pg.evaluate("pageTo(0)"); pg.wait_for_timeout(150); m0 = pg.evaluate(M); label = f'{w}x{h} {page[0]}'
            if m0['stage']: assert m0['over'] <= 0 and m0['cb'] <= h - 2, (label, m0); still(pg, m0, label)
            else: n += 1; assert m0['nostage'] and m0['bt'] >= 0 and m0['bb'] <= h, (label, 'too short: the page scrolls, the board whole where it starts', m0)
        print(f'{w}x{h}: {len(PAGES) - n} pages are the screen, {n} scroll with the board whole at the top')
        c.close()

    # ---- one column (a tablet standing up): the board whole where the page starts
    for w, h in TALL1:
        c = b.new_context(viewport={'width': w, 'height': h}); pg = c.new_page(); hook(pg, f'{w}x{h}')
        pg.goto(URL + '#course'); pg.wait_for_timeout(1200)
        for page in PAGES:
            put(pg, page); pg.evaluate("pageTo(0)"); pg.wait_for_timeout(150); m0 = pg.evaluate(M); label = f'{w}x{h} {page[0]}'
            assert not m0['stage'] and m0['bt'] >= 0 and m0['bb'] <= h, (label, 'one column: the board whole where the page starts', m0)
        print(f'{w}x{h}: one column, the board whole at the top of every page')
        c.close()

    # ---- what the pane does (1280x720)
    c = b.new_context(viewport={'width': 1280, 'height': 720}); pg = c.new_page(); hook(pg, 'pane')
    pg.goto(URL + '#course'); pg.wait_for_timeout(1200)
    PANE = "(() => { const p = Stage.pane(); return p ? {top: Math.round(p.scrollTop), sh: p.scrollHeight, ch: p.clientHeight, more: p.classList.contains('more'), stuck: !!(Nav.bar() && Nav.bar().classList.contains('stuck'))} : null; })()"
    # drawn again on the same place: the same place in the pane
    put(pg, PAGES[12]); a = pg.evaluate(PANE); assert a['sh'] > a['ch'] + 150, a
    assert a['more'] and not a['stuck'], ('more below: the foot fades; at its top: no line under the bar', a)
    pg.evaluate("Stage.pane().scrollTop = 140"); pg.wait_for_timeout(200)
    bt = pg.evaluate(M)['bt']; pg.evaluate("renderExplore()"); pg.wait_for_timeout(300); a2 = pg.evaluate(PANE)
    assert abs(a2['top'] - 140) <= 1 and a2['stuck'] and abs(pg.evaluate(M)['bt'] - bt) < .5, ('drawn again: where it was, with the line under the bar; the board where it was', a2)
    pg.evaluate("Stage.pane().scrollTop = 1e6"); pg.wait_for_timeout(200); a3 = pg.evaluate(PANE); assert not a3['more'], ('at its foot: nothing fades', a3)
    # the way back: where the pane was left
    put(pg, PAGES[19]); pg.evaluate("Stage.pane().scrollTop = 300"); pg.wait_for_timeout(200); y0 = pg.evaluate(PANE)['top']; assert y0 >= 250, y0
    pg.evaluate("(() => { const b = document.querySelector('[data-uwalk=\"1\"]'); if (b) b.click(); else startWalk(UNIT['w-italian'], 1, 'watch'); })()"); pg.wait_for_timeout(700)      # (a click of the page's own: Playwright's would scroll the pane to the button first)
    assert pg.evaluate("S.view") == 'drill' and pg.evaluate(PANE)['top'] == 0, ('a new place: the pane at its top', pg.evaluate(PANE))
    pg.click('#view .upbar > button'); pg.wait_for_timeout(700)
    y1 = pg.evaluate(PANE)['top']; assert pg.evaluate("S.view") == 'unit' and abs(y1 - y0) <= 2, ('the way back: where the pane was left', y0, y1)
    pg.evaluate("openUnit(Object.keys(UNIT).find(k => UNIT[k].side === 'b' && !UNIT[k].deep && UNIT[k].kind !== 'skill'))"); pg.wait_for_timeout(500)
    assert pg.evaluate("S.unit") != 'w-italian' and pg.evaluate(PANE)['top'] == 0, 'another unit opens at its top'
    print('the pane: kept when drawn again, back where it was left, a new place at its top, the line and the fading foot')
    # the coach keeps the corner under the pane
    cr = pg.evaluate("(() => { const a = document.querySelector('#coach .cav'), p = Stage.pane(); return a && !document.getElementById('coach').hidden ? [p.getBoundingClientRect().bottom, a.getBoundingClientRect().top] : null; })()")
    assert cr is None or cr[0] <= cr[1] + 2, ('the pane ends over the coach', cr)
    # the Sandbox's menu: Play on the screen, however long the menu
    put(pg, PAGES[8]); g = pg.evaluate("(() => { const R = e => e.getBoundingClientRect(), b = document.getElementById('sbGo'), p = Stage.pane(); return [R(b).top, R(b).bottom, R(p).top, R(p).bottom, p.scrollHeight > p.clientHeight]; })()")
    assert g[0] >= g[2] and g[1] <= g[3] + 1 and g[4], ('Play at the foot of a pane that scrolls', g)
    pg.evaluate("Stage.pane().scrollTop = 1e6"); pg.wait_for_timeout(150)
    g2 = pg.evaluate("(() => { const R = e => e.getBoundingClientRect(); return [R(document.getElementById('sbGo')).bottom, R(Stage.pane()).bottom]; })()"); assert g2[0] <= g2[1] + 1, g2
    # the end of a game: the next game's button comes up in the pane, the board where it was
    put(pg, PAGES[9]); bt = pg.evaluate(M)['bt']; finish_game(pg); pg.wait_for_timeout(1200)
    e = pg.evaluate("(() => { const R = e => e.getBoundingClientRect(), b = document.getElementById('sbAgain'), p = Stage.pane(); return b ? [R(b).top, R(b).bottom, R(p).top, R(p).bottom] : null; })()")
    assert e and e[0] >= e[2] - 1 and e[1] <= e[3] + 1 and abs(pg.evaluate(M)['bt'] - bt) < .5, ('the next game\'s button in view in the pane; the board still', e)
    print('the coach\'s corner, Play at the foot of the menu, the next game\'s button at the end of one')
    # a resize: short enough to scroll, then back to the screen
    pg.set_viewport_size({'width': 1100, 'height': 340}); pg.wait_for_timeout(500); s1 = pg.evaluate(M)      # (a game hides the header on a short window, so 420 still holds a board of 250)
    pg.set_viewport_size({'width': 1280, 'height': 720}); pg.wait_for_timeout(500); s2 = pg.evaluate(M)
    assert s1['nostage'] and s2['stage'] and not s2['nostage'] and s2['over'] <= 0, ('a window too short scrolls; back to its size, the screen again', s1, s2)
    print('a resize: too short scrolls, and the screen again after')
    c.close()
finally:
  site.stop()

errs = [e for e in errors if 'ERR_TUNNEL' not in e]
assert not errs, errs[:6]
print('OK: e2e_fit')
