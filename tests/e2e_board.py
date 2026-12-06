"""The board's own furniture: what a button says when the pointer rests on it, the button that turns the board round, the
eval bar at a checkmate and the engine's line under the board, which stays on the screen on every desktop size; arrows
and squares drawn with the right button; and a drill's board column, which fits the screen whole.

Over local HTTP with the engine beside the page (a web worker can't start from a file:// page)."""
import re, sys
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


TIP = "(() => { const t = document.getElementById('tipbox'); if (!t || !t.classList.contains('on')) return null; const r = t.getBoundingClientRect(); return {text: t.innerText.replace(/\\s+/g, ' ').trim(), key: (t.querySelector('kbd') || {}).innerText || '', below: t.classList.contains('below'), in: r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight}; })()"
FIT = """(() => { const R = e => e.getBoundingClientRect(), c = document.querySelector('#view .bcol'), b = c.querySelector('.board'), v = [...c.querySelectorAll('.evaltext')].filter(e => !e.hidden && getComputedStyle(e).display !== 'none');
  const low = Math.max(...[...c.querySelectorAll('.controls .ctl, .evaltext')].filter(e => e.offsetParent && getComputedStyle(e).visibility !== 'hidden').map(e => R(e).bottom));
  return {board: Math.round(R(b).width), top: Math.round(R(b).top), low: Math.round(low), vh: innerHeight, eval: v.map(e => [e.innerText, Math.round(R(e).bottom), e.scrollWidth <= e.clientWidth + 1])}; })()"""

try:
  with sync_playwright() as p:
    b = launch(p)
    # ---- a tooltip on every button that is a picture: what it does, and its key
    ctx = b.new_context(viewport={'width': 1280, 'height': 860}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL + '#course'); pg.wait_for_timeout(1200); pg.evaluate("Coach.hush && Coach.hush()")
    pg.evaluate("exploreFrom(START_FEN, {pre: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6'], title: 'Test'})"); pg.wait_for_timeout(1200)
    seen = {}
    for sel in ('#xFirst', '#xPrev', '#xFlip', '#setBtn', '#helpBtn'):
        pg.mouse.move(5, 5); pg.wait_for_timeout(700)      # (off any button long enough that the next tip waits its moment)
        pg.hover(sel); pg.wait_for_timeout(120); early = pg.evaluate(TIP)
        pg.wait_for_timeout(600); seen[sel] = pg.evaluate(TIP)
        if sel == '#xFirst': assert early is None, ('a tip waits a moment before it shows', early)
    print('tooltips:', seen)
    assert seen['#xFirst']['text'].startswith('First move') and seen['#xFirst']['key'] == 'Home'
    assert seen['#xPrev']['text'].startswith('Back one move') and seen['#xPrev']['key'] == '←'
    assert seen['#xFlip']['text'].startswith('Flip the board') and seen['#xFlip']['key'] == 'F'
    assert seen['#setBtn'] is None and seen['#helpBtn'] is None, 'the sidebar rows say their names already: no tip says it again'
    assert all(v['in'] for v in seen.values() if v), 'kept inside the screen'
    # along a row of buttons the next tip comes at once; leaving the button takes it away
    pg.hover('#xFirst'); pg.wait_for_timeout(700); pg.hover('#xPrev'); pg.wait_for_timeout(60)
    assert (pg.evaluate(TIP) or {}).get('text', '').startswith('Back one move'), 'the next button along: no wait'
    pg.mouse.move(5, 5); pg.wait_for_timeout(250); assert pg.evaluate(TIP) is None
    # the keyboard reaches a button: its tip shows as well
    pg.evaluate("document.getElementById('xFlip').blur()"); pg.focus('#xPrev'); pg.keyboard.press('Shift+Tab'); pg.keyboard.press('Tab'); pg.wait_for_timeout(200)
    assert (pg.evaluate(TIP) or {}).get('text', '').startswith('Back one move'), pg.evaluate(TIP)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); assert pg.evaluate(TIP) is None, 'a key takes it away'
    assert pg.evaluate("[...document.querySelectorAll('#view .ctl[title], header [title]')].length") == 0, "no native title beside the page's own tips"
    pg.screenshot(path=out + 'b_tip.png')

    # ---- the flip button: a board under the arrows, a little apart from the steps; F turns the board too
    fl = pg.evaluate("(() => { const f = document.getElementById('xFlip'), l = document.getElementById('xLast'); return [f.querySelectorAll('svg rect').length, Math.round(f.getBoundingClientRect().left - l.getBoundingClientRect().right), f.querySelector('svg').getBoundingClientRect().width]; })()")
    print('the flip button:', fl); assert fl[0] == 1 and fl[1] >= 12 and fl[2] >= 21, fl
    f0 = pg.evaluate('S.ex.flip'); pg.mouse.move(5, 5); pg.keyboard.press('f'); pg.wait_for_timeout(300)
    assert pg.evaluate('S.ex.flip') != f0, 'F flips the board with the engine'
    pg.keyboard.press('f'); pg.wait_for_timeout(300); assert pg.evaluate('S.ex.flip') == f0

    # ---- a checkmate fills the bar with the colour that gave it, either way up; a draw stands level
    for name, pre, want in (('White mates', "['e2e4', 'e7e5', 'f1c4', 'b8c6', 'd1h5', 'g8f6', 'h5f7']", ('100%', 'White wins')),
                            ('Black mates', "['f2f3', 'e7e5', 'g2g4', 'd8h4']", ('0%', 'Black wins'))):
        pg.evaluate(f"exploreFrom(START_FEN, {{pre: {pre}, title: '{name}'}})"); pg.wait_for_function("document.getElementById('xeval').innerText.includes('Checkmate')", timeout=20000)
        got = pg.evaluate("[document.querySelector('#xbar .fill').style.height, document.getElementById('xeval').innerText]")
        print(name + ':', got); assert got[0] == want[0] and want[1] in got[1], got
        pg.evaluate("S.ex.flip = !S.ex.flip; renderExplore()"); pg.wait_for_function("document.getElementById('xeval').innerText.includes('Checkmate')", timeout=20000)
        fl = pg.evaluate("[document.querySelector('#xbar .fill').style.height, document.getElementById('xbar').classList.contains('flip')]")
        assert fl == [('0%' if want[0] == '100%' else '100%'), True], ('turned round, the same colour fills it', fl)
        pg.evaluate("S.ex.flip = !S.ex.flip; exSave()")
    # a verdict's number is a pill in the colour that is better
    pg.evaluate("exploreFrom(START_FEN, {pre: ['e2e4', 'e7e5', 'g1f3', 'b8c6'], title: 'n'})"); pg.wait_for_function("!!document.querySelector('#xeval .evn')", timeout=30000)
    ev = pg.evaluate("(() => { const n = document.querySelector('#xeval .evn'); return [n.className, n.dataset.tip, n.innerText]; })()"); print('the number:', ev)
    assert ev[0].split()[1] in ('w', 'b', 'eq') and 'Plus: White is better' in ev[1] and re.match(r'^[+−]?\d\.\d$', ev[2]), ev
    # the bar starts where it was, never in the middle at every step
    h1 = pg.evaluate("document.querySelector('#xbar .fill').style.height"); pg.keyboard.press('ArrowLeft'); h2 = pg.evaluate("document.querySelector('#xbar .fill').style.height")
    assert h2 == h1 or h1 == '50%', ('drawn again: the last height first', h1, h2)
    ctx.close()

    # ---- the engine's line is on the screen with the board and its buttons, on every desktop size
    for w, h in ((1000, 660), (1024, 768), (1100, 720), (1180, 720), (1280, 720), (1366, 768), (1440, 900), (1920, 1080)):
        c = b.new_context(viewport={'width': w, 'height': h}); q = c.new_page(); hook(q)
        q.goto(URL + '#course'); q.wait_for_timeout(1000); q.evaluate("Coach.hush && Coach.hush()")
        res = {}
        q.evaluate("exploreFrom(START_FEN, {pre: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6'], title: 'Test'})"); q.wait_for_function("/depth \\d+/.test(document.getElementById('xeval').innerText)", timeout=30000); q.evaluate("pageTo(0)"); q.wait_for_timeout(150)
        res['explore'] = q.evaluate(FIT)
        q.evaluate("EngineUI.set(true); useSide('w'); openLine('setup', 6)"); q.wait_for_function("/depth \\d+/.test(document.getElementById('stext').innerText)", timeout=30000); q.evaluate("pageTo(0)"); q.wait_for_timeout(150)
        res['lesson'] = q.evaluate(FIT)
        q.evaluate("useSide('w'); startDrillLine('rr-nimzo', '')"); q.wait_for_timeout(500)
        for _ in range(40):
            st = q.evaluate("({s: S.drill.state, busy: S.drill.busy})")
            if st['s'] == 'done': break
            if st['busy']: q.wait_for_timeout(120); continue
            u = q.evaluate("N[LINES[S.drill.id].n[S.drill.i + 1]].u"); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(300)
        q.wait_for_function("/depth \\d+/.test(document.getElementById('deval').innerText)", timeout=30000); q.evaluate("Coach.hush && Coach.hush(); pageTo(0)"); q.wait_for_timeout(150)
        res['line done'] = q.evaluate(FIT)
        print(f'{w}x{h}:', {k: (v['board'], v['low'], v['vh']) for k, v in res.items()})
        for k, v in res.items():
            assert v['low'] <= v['vh'], (f'{w}x{h} {k}: the buttons and the engine\'s line on the screen', v)
            assert v['eval'] and all(e[1] <= v['vh'] and e[2] for e in v['eval']), (f'{w}x{h} {k}: the engine\'s line whole', v)
        if (w, h) == (1024, 768): q.screenshot(path=out + 'b_fit_1024.png')
        c.close()

    # ---- drawing with the right button, as on chess.com: a drag draws an arrow, a click marks a square, the same again
    # takes it off; Shift is green, Alt blue; the squares go under the pieces; a left click or a move clears it all
    ctx = b.new_context(viewport={'width': 1280, 'height': 860}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL + '#course'); pg.wait_for_timeout(1000); pg.evaluate("Coach.hush && Coach.hush()")
    pg.evaluate("useSide('w'); openLine('setup', 0)"); pg.wait_for_timeout(700)
    bx = pg.locator('#sb svg').bounding_box()
    def at(sq):
        f = 'abcdefgh'.index(sq[0]); r = int(sq[1]) - 1
        if pg.evaluate("document.querySelector('#sb svg').dataset.flip") == '1': f, r = 7 - f, 7 - r
        return bx['x'] + (f + .5) * bx['width'] / 8, bx['y'] + (7 - r + .5) * bx['height'] / 8
    def right(a, b2=None, mod=None):
        if mod: pg.keyboard.down(mod)
        x, y = at(a); pg.mouse.move(x, y); pg.mouse.down(button='right')
        if b2: x2, y2 = at(b2); pg.mouse.move(x2, y2, steps=6)
        pg.mouse.up(button='right')
        if mod: pg.keyboard.up(mod)
        pg.wait_for_timeout(120)
    drawn = lambda: pg.evaluate("[[...document.querySelectorAll('#sb svg g.udraw .uarr')].map(g => g.getAttribute('class').split(' ')[1]), [...document.querySelectorAll('#sb svg g.udraw .usq')].map(r => r.getAttribute('class').split(' ')[1]), [...document.querySelector('#sb svg').children].findIndex(c => c.matches('g.udraw')) < [...document.querySelector('#sb svg').children].findIndex(c => c.matches('use'))]")
    right('g1', 'f3'); right('d5'); right('c4', 'f7', 'Shift'); right('e4', mod='Alt')
    d = drawn(); print('drawn:', d)
    assert d == [['do', 'dg'], ['r', 'b'], True], ('an orange arrow, a green one, a red square and a blue one, the squares under the pieces', d)
    assert pg.evaluate("S.ssel") is None, 'the right button picks no piece up'
    # a knight's move is drawn the way the knight goes: two squares straight, then the one to the side (a corner in the path)
    legs = pg.evaluate("[...document.querySelectorAll('#sb svg g.udraw .uarr')].map(g => [g.getAttribute('class').split(' ')[1], (g.querySelector('path').getAttribute('d').match(/L/g) || []).length])")
    assert sorted(legs) == [['dg', 1], ['do', 2]], ('the knight\'s arrow turns a corner, the bishop\'s goes straight', legs)
    corner = pg.evaluate("(() => { const d = document.querySelector('#sb svg g.udraw .uarr.do path').getAttribute('d').match(/-?[\\d.]+/g).map(Number); return [d[0] === d[2], d[3] === d[5]]; })()")
    assert corner == [True, True], ('up the file first, then across the rank', corner)
    pg.screenshot(path=out + 'b_draw.png')
    right('g1', 'f3'); right('d5'); assert drawn()[:2] == [['dg'], ['b']], 'the same again takes it off'
    pg.evaluate("renderStudy()"); pg.wait_for_timeout(150); assert drawn()[:2] == [['dg'], ['b']], 'drawn again with the board: the same position keeps it'
    pg.keyboard.press('f'); pg.wait_for_timeout(200)
    x, y = at('h3'); pg.mouse.click(x, y); pg.wait_for_timeout(150); assert drawn()[:2] == [[], []], 'a left click clears it'
    right('e2', 'e4'); pg.click('#cNext'); pg.wait_for_timeout(500); assert drawn()[:2] == [[], []], 'a move: a new position, nothing drawn on it'
    # the drill board takes it too, and the explore board
    pg.evaluate("startDrillLine(DRILLABLE[0], '', null, {from0: true})"); pg.wait_for_timeout(700)
    dx = pg.locator('#db svg').bounding_box(); pg.mouse.move(dx['x'] + dx['width'] * .3, dx['y'] + dx['height'] * .8); pg.mouse.down(button='right'); pg.mouse.move(dx['x'] + dx['width'] * .3, dx['y'] + dx['height'] * .5, steps=5); pg.mouse.up(button='right'); pg.wait_for_timeout(150)
    assert pg.locator('#db svg g.udraw .uarr').count() == 1 and pg.evaluate("S.drill.sel") is None
    # ---- a drill's board column fits the screen whole, at every desktop size: the way back is over the panel, and only
    # the panel scrolls
    for w, h in ((1024, 768), (1280, 720), (1440, 900), (1920, 1080)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(400)
        pg.evaluate("startDrillLine(DRILLABLE[0], '', null, {from0: true})"); pg.wait_for_timeout(700)
        m = pg.evaluate("(() => { const c = document.querySelector('#view .bcol'), r = c.getBoundingClientRect(), u = document.querySelector('#view .upbar'), mb = c.querySelector('.mat.bot').getBoundingClientRect(); return [Math.round(r.bottom), innerHeight, !!u && u.getBoundingClientRect().left > r.right, Math.round(mb.bottom), !document.querySelector('#view > .crumbs')]; })()")
        print(f'  a drill at {w}x{h}:', m); assert m[0] <= m[1] and m[3] <= m[1] and m[2] and m[4], (w, h, 'the column, its taken pieces included, on the screen; the way back over the panel', m)
    ctx.close()

    # ---- a touch screen: no tips (a finger has no hover)
    ph = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); t = ph.new_page(); hook(t)
    t.goto(URL + '#course'); t.wait_for_timeout(1000)
    t.evaluate("exploreFrom(START_FEN, {pre: ['e2e4', 'e7e5'], title: 'Test'})"); t.wait_for_timeout(800)
    t.tap('#xPrev'); t.wait_for_timeout(600); assert t.evaluate(TIP) is None, 'a tap is not a hover'
    six = t.evaluate("(() => { const ts = [...document.querySelectorAll('.controls .ctl')].map(e => Math.round(e.getBoundingClientRect().top)); return [ts.length, new Set(ts).size]; })()")
    assert six == [6, 1], ('six buttons under the board, one row', six)
    ph.close()
    print('errors', errors)
    assert not errors, errors
    b.close()
finally:
    site.stop()
print('board checks passed')
