"""The moves that led here (Past, in the template). A drill seldom starts at move one, so the board plays the moves that
led there first, quickly, and while the drill is on the arrow keys and the steps under the board go back through every
move so far. A board looked back on takes no move.

Checked here: a line that starts part-way in (the moves played in, in order, a move at a time; the drill's own first
move waiting for them; no sound meanwhile; the board not moving on the screen), the keys and the steps, a move refused
and a tap that goes back to the position to play, the moves played since counted too, the same start not played in
twice, a Train session (the first branch only), a unit's step, a practice game from a position set up, a missed shot,
a practice set's question (looked back on for the asking, never played in), animations off, the tour's line, a phone
(played in, no steps under the board, a tap skips it), and a finished line, whose own steps are as they were.

Over local HTTP with the engine beside the page."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []
site = Site(docs=True); URL = site.start()


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text and 'Failed to load resource' not in m.text else None)


ST = "(() => { const D = S.drill, b = document.getElementById('db'); return {pv: D.pv === undefined ? -1 : D.pv, intro: !!D.intro, busy: !!D.busy, i: D.i === undefined ? -1 : D.i, snd: Sound.n || 0, top: Math.round(b.getBoundingClientRect().top * 10) / 10, pos: b.querySelector('svg').dataset.pos || '', past: b.classList.contains('past')}; })()"
MINE = "S.drill && (S.drill.state === 'done' || (!S.drill.busy && !S.drill.intro && S.drill.pv === undefined && (S.drill.kind !== 'line' || isMine(N[LINES[S.drill.id].n[S.drill.i + 1]]))))"


def watch(pg, ms=2600, every=40):
    """The board every few milliseconds while the moves are played in."""
    seen = []
    for _ in range(ms // every):
        seen.append(pg.evaluate(ST)); pg.wait_for_timeout(every)
        if len(seen) > 6 and not seen[-1]['intro'] and seen[-1]['pv'] == -1 and not seen[-2]['intro']: break
    return seen


def played_in(seen, lead, what):
    """The moves were played in one at a time, from the first position to the one to play."""
    pvs = [x['pv'] for x in seen if x['intro']]
    assert pvs and pvs[0] == 0, (what, 'starts at the first position', pvs[:5])
    assert all(b - a in (0, 1) for a, b in zip(pvs, pvs[1:])), (what, 'a move at a time', pvs)
    assert pvs[-1] >= lead - 2, (what, 'as far as the move before the position to play', pvs[-1], lead)
    assert seen[-1]['pv'] == -1 and not seen[-1]['intro'] and not seen[-1]['past'], (what, 'ends at the position to play', seen[-1])
    assert len({x['top'] for x in seen}) == 1, (what, 'the board stays where it is', sorted({x['top'] for x in seen}))
    return len(pvs)


try:
  with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL + '#train'); pg.wait_for_timeout(1300); pg.evaluate("Coach.hush && Coach.hush()")

    # ---- a line that starts part-way in
    pick = pg.evaluate("""(() => { const mine = id => { const n = LINES[id].n; let m = 0; for (let i = lineStart(id) + 1; i < n.length; i++) if (isMine(N[n[i]])) m++; return m; };
      const ids = DRILLABLE.filter(id => lineStart(id) >= 6 && mine(id) >= 4); return [ids[0], lineStart(ids[0]), ids.find(x => lineStart(x) >= 4 && N[LINES[x].n[lineStart(x)]].f !== N[LINES[ids[0]].n[lineStart(ids[0])]].f && mine(x) >= 2)]; })()""")
    lid, lead, other = pick; print('a line that starts', lead, 'moves in:', lid, '· another start:', other)
    pg.evaluate("window.__adv = []; const a0 = drillAdvance; drillAdvance = function(){ window.__adv.push([S.drill && S.drill.intro ? 1 : 0, S.drill ? S.drill.i : -1]); return a0.apply(this, arguments); };")
    pg.evaluate(f"startDrillLine('{lid}')")
    seen = watch(pg); n = played_in(seen, lead, 'a line'); print('  played in over', n * 40, 'ms:', [x['pv'] for x in seen if x['intro']][::3])
    assert n * 40 <= 2400, ('quickly', n * 40)
    during = [x for x in seen if x['intro']]
    assert len({x['i'] for x in during}) == 1 and during[0]['i'] == lead, ("the drill's own first move waits", {x['i'] for x in during})
    assert len({x['snd'] for x in during}) == 1, ('the moves played in make no sound', {x['snd'] for x in during})
    assert all(x['busy'] for x in during), 'the drill is busy while its moves are played in: nothing is asked of the player yet'
    assert len({x['pos'] for x in during}) >= min(lead, 4), ('the board showed the positions on the way', len({x['pos'] for x in during}))
    pg.wait_for_function(MINE, timeout=8000)
    row = pg.evaluate("[...document.querySelectorAll('#dctl .pastctl [data-pv]')].map(b => [b.getAttribute('aria-label'), b.dataset.key, b.disabled])")
    print('  the steps under the board:', row)
    assert [r[0] for r in row] == ['First move', 'Back one move', 'Forward one move', 'Back to your move'] and [r[1] for r in row] == ['Home', '←', '→', 'End'] and [r[2] for r in row] == [False, False, True, True], row

    # ---- back through the moves: the keys, the steps, no move taken, a tap that goes back
    live = pg.evaluate("[S.drill.i, document.querySelector('#db svg').dataset.pos]")
    pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(250)
    s1 = pg.evaluate(ST); print('  two steps back:', s1['pv'], 'of', live[0])
    assert s1['pv'] == live[0] - 2 and s1['past'] and s1['pos'] != live[1] and s1['i'] == live[0], s1
    assert pg.evaluate("[document.querySelector('#dctl .pastctl').classList.contains('back'), document.querySelectorAll('#db .hint, #db .arrow').length]") == [True, 0], 'the way back is marked, and nothing is drawn on a board looked back on'
    u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(250)
    assert pg.evaluate("[S.drill.i, S.drill.pv, S.drill.mistakes]") == [live[0], live[0] - 2, 0], 'a board looked back on takes no move'
    pg.keyboard.press('Home'); pg.wait_for_timeout(150); assert pg.evaluate("[S.drill.pv, new Chess().fen().split(' ')[0] === document.querySelector('#db svg').dataset.pos]") == [0, True], 'Home: the first position'
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(150); assert pg.evaluate('S.drill.pv') == 1
    pg.click('#dctl [data-pv="1"]'); pg.wait_for_timeout(150); assert pg.evaluate('S.drill.pv') == 2
    bb = pg.locator('#db svg').bounding_box(); pg.mouse.click(bb['x'] + bb['width'] * .56, bb['y'] + bb['height'] * .81); pg.wait_for_timeout(250)
    s2 = pg.evaluate(ST); assert s2['pv'] == -1 and not s2['past'] and s2['pos'] == live[1] and pg.evaluate("[S.drill.i, S.drill.sel, S.drill.mistakes]") == [live[0], None, 0], ('a tap goes back to the position to play, and makes no move', s2)
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(120); pg.keyboard.press('End'); pg.wait_for_timeout(200)
    assert pg.evaluate(ST)['pv'] == -1, 'End: the position to play'
    pg.screenshot(path=out + 'past_line.png')
    # a move of yours and the reply: they are among the moves to look back on
    pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_function(MINE, timeout=8000)
    i2 = pg.evaluate('S.drill.i'); assert i2 == live[0] + 2, (i2, live)
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(200); assert pg.evaluate('S.drill.pv') == i2 - 1, 'back from a move played since'
    pg.evaluate("document.querySelector('#dctl [data-pv=\"999\"]').click()"); pg.wait_for_timeout(200); assert pg.evaluate(ST)['pv'] == -1
    # ---- the line over: its own steps, as they were
    for _ in range(40):
        pg.wait_for_function(MINE, timeout=8000)
        if pg.evaluate("S.drill.state") == 'done': break
        u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(120)
    pg.wait_for_timeout(300)
    fin = pg.evaluate("[S.drill.state, document.querySelectorAll('#dctl [data-dv]').length, document.querySelectorAll('#dctl [data-pv]').length, S.drill.pv === undefined]"); assert fin == ['done', 4, 0, True], fin
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(250); assert pg.evaluate("drillAt(S.drill).i === drillAt(S.drill).n - 1"), 'a finished line steps back as before'

    # ---- the same start again is not played in twice; another start is
    pg.evaluate(f"startDrillLine('{lid}')"); pg.wait_for_timeout(120)
    assert pg.evaluate("[!!S.drill.intro, S.drill.pv === undefined]") == [False, True], 'the same line again: no lead-in'
    pg.wait_for_function(MINE, timeout=8000); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(150); assert pg.evaluate('S.drill.pv') == pg.evaluate('S.drill.i') - 1, 'but the keys still go back'
    pg.evaluate(f"startDrillLine('{other}')"); pg.wait_for_timeout(120); assert pg.evaluate("!!S.drill.intro"), 'another start: played in'
    seen = watch(pg); played_in(seen, pg.evaluate(f"lineStart('{other}')"), 'another line')
    pg.wait_for_function(MINE, timeout=8000)      # (the drill's first move, held back meanwhile, comes after)
    adv = pg.evaluate("window.__adv"); assert any(a[0] for a in adv), ("the drill's first move was asked for while the moves were played in, and waited", adv[-4:])

    # ---- a line from move one: nothing to play in, and the steps are there from the first drawing (greyed), so the
    # board is the same size before the first move and after it
    RECT = "(() => { const r = document.querySelector('#db').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; })()"
    pg.evaluate(f"startDrillLine('{lid}', '', null, {{from0: true}})"); pg.wait_for_timeout(150)
    z = pg.evaluate("[!!S.drill.intro, S.drill.i, [...document.querySelectorAll('#dctl .pastctl [data-pv]')].map(b => b.disabled)]"); r0 = pg.evaluate(RECT)
    assert z == [False, 0, [True, True, True, True]], ('from move one: no lead-in, the four steps greyed', z)
    for _ in range(2):
        pg.wait_for_function(MINE, timeout=8000); u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(150)
    pg.wait_for_function(MINE, timeout=8000); r1 = pg.evaluate(RECT)
    assert r1 == r0 and pg.evaluate("[...document.querySelectorAll('#dctl .pastctl [data-pv]')].map(b => b.disabled)") == [False, False, True, True], ('the board is where it was and as large, and the steps are lit', r0, r1)
    pg.evaluate("S.drill = S.drillState = null; go('sandbox'); SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; sbStart()"); pg.wait_for_timeout(60)
    g0 = pg.evaluate("[S.drill.kind, document.querySelectorAll('#sbctl .pastctl [data-pv]').length]"); r0 = pg.evaluate(RECT)
    assert g0 == ['sb', 4], ('a practice game: the steps are under its board from the first drawing', g0)
    SBMINE = "S.drill && S.drill.kind === 'sb' && !S.drill.busy && !S.drill.intro && S.drill.pv === undefined && myTurnAt(S.drill.node)"
    pg.wait_for_function(SBMINE, timeout=8000); n0 = pg.evaluate('S.drill.hist.length')
    u = pg.evaluate("N[sbMyKids(sbAt(S.drill))[0]].u"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_function(f"S.drill.hist.length >= {n0} + 2 && !S.drill.busy", timeout=8000)
    assert pg.evaluate(RECT) == r0 and pg.locator('#sbctl .pastctl [data-pv]:not([disabled])').count() == 2, 'and its board is as large after the first moves'
    pg.evaluate("S.drill = S.drillState = S.sbState = null; SB_STATE.b.scope = 'all'; go('drill')"); pg.wait_for_timeout(200)

    # ---- a line left while its moves are being played in, and come back to: the other side's first move still comes
    lv = pg.evaluate("DRILLABLE.find(id => { const s0 = lineStart(id), n = LINES[id].n; return s0 >= 6 && n.length > s0 + 3 && !isMine(N[n[s0 + 1]]); })")
    assert lv, 'a line that starts on the other side\'s move'
    if lv:
        pg.evaluate(f"Past.last = ''; startDrillLine('{lv}')"); pg.wait_for_timeout(450)
        s0 = pg.evaluate(f"lineStart('{lv}')"); assert pg.evaluate("[!!S.drill.intro, S.drill.busy, S.drill.i]") == [True, True, s0]
        pg.click('.tabs [data-view="course"]'); pg.wait_for_timeout(500)
        gone = pg.evaluate("[S.view, !!S.drillState.intro, S.drillState.pv === undefined, S.drillState.busy, S.drillState.i]"); assert gone == ['course', False, True, True, s0], ('left: the lead-in is over and its first move is still owed', gone)
        pg.click('.tabs [data-view="drill"]'); pg.wait_for_function(MINE, timeout=8000)
        assert pg.evaluate("[S.view, S.drill.id, S.drill.i, !!S.drill.intro]") == ['drill', lv, s0 + 1, False], 'come back to: the other side has moved, and nothing is played in again'
        print('a line left during its lead-in and come back to:', lv, gone)
        pg.evaluate("S.drill = S.drillState = null")

    # ---- a Train session: the first branch is played in, the next from the same spot is not
    tr = pg.evaluate("""(() => { for (const id of DRILLABLE){ const n = LINES[id].n; for (let k = 7; k < n.length - 3; k++){ if (isMine(N[n[k]])) continue; const ids = DRILLABLE.filter(x => LINES[x].n[k] === n[k] && LINES[x].n.length > k + 2);
        if (ids.length >= 2 && ids.length <= 6) return [n[k], ids.slice(0, 3), k]; } } return null; })()""")
    spot, ids, depth = tr; print('a Train session from', depth, 'moves in:', ids)
    pg.evaluate(f"Train.start({{s: SIDE, spot: {spot}, ids: {ids!r}, from: 'home', title: 'Test'}})")
    seen = watch(pg); played_in(seen, depth, 'the first branch')
    for _ in range(40):
        pg.wait_for_function(MINE, timeout=8000)
        if pg.evaluate("S.drill.state") == 'done': break
        if pg.evaluate("S.drill.hint"): u = pg.evaluate("S.drill.hint")
        else: u = pg.evaluate("expectedMove()[0]")
        pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(120)
    pg.click('#trNext'); pg.wait_for_timeout(150)
    assert pg.evaluate("[S.drill.tr, !!S.drill.intro, S.drill.pv === undefined, S.drill.state]") == [True, False, True, 'play'], 'the next branch from the same spot: no lead-in'
    pg.wait_for_function(MINE, timeout=8000); assert pg.locator('#dctl .pastctl').count() == 1, 'and its steps are there'

    # ---- a unit's step that starts where the one before ended
    ws = pg.evaluate("""(() => { for (const U of COURSE){ if (!hasWalk(U)) continue; const k = U.walk.findIndex((w, j) => j > 0 && w.f >= 4); if (k > 0) return [U.id, k, U.walk[k].f]; } return null; })()""")
    print("a unit's step:", ws)
    pg.evaluate(f"startWalk(UNIT['{ws[0]}'], {ws[1]}, 'watch')")
    seen = watch(pg); played_in(seen, ws[2], "a unit's step")
    pg.wait_for_function("S.drill && !S.drill.busy && S.drill.hint", timeout=8000)
    assert pg.evaluate("[!!document.querySelector('#db .hint, #db [class*=hint]'), S.drill.pv === undefined]")[1], 'the arrow comes once the moves are in'
    pg.evaluate(f"startWalk(UNIT['{ws[0]}'], {ws[1]}, 'try')"); pg.wait_for_timeout(120)
    assert not pg.evaluate("!!S.drill.intro"), 'the same step from memory straight after: no lead-in'

    # ---- a practice game from a position set up
    sb = pg.evaluate("""(() => { const id = DRILLABLE.find(x => LINES[x].n.length > 12), n = LINES[id].n; let k = 8; while (!isMine(N[n[k + 1]])) k++; return [n[k], k]; })()""")
    pg.evaluate(f"go('sandbox'); sbSetFrom(SIDE, {sb[0]}); sbStart()")
    seen = watch(pg); played_in(seen, sb[1], 'a practice game from a position')
    pg.wait_for_function("S.drill && S.drill.kind === 'sb' && !S.drill.busy && S.drill.pv === undefined", timeout=8000)
    assert pg.evaluate(f"[S.drill.node, document.querySelectorAll('#sbctl .pastctl [data-pv]').length]") == [sb[0], 4], 'the game starts from the position, with the steps under the board'
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(200); st = pg.evaluate(ST); assert st['pv'] == sb[1] - 1 and st['past'], st
    u = pg.evaluate("N[sbMyKids(sbAt(S.drill))[0]].u"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(200)
    assert pg.evaluate("[S.drill.node, S.drill.slips.length]") == [sb[0], 0], 'no move, and no slip, on a board looked back on'
    pg.keyboard.press('End'); pg.wait_for_timeout(200); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(500)
    assert pg.evaluate("S.drill.hist.length") > sb[1] + 1, 'and the move goes once it is back'
    pg.screenshot(path=out + 'past_sandbox.png')
    # a game left the moment its moves are in: its own first move, held back meanwhile, is not made on whatever came next
    pg.evaluate(f"S.drill = S.drillState = S.sbState = null; Past.last = ''; go('sandbox'); sbSetFrom(SIDE, {sb[0]}); sbStart()")
    pg.wait_for_function("S.drill && S.drill.intro", timeout=4000); pg.wait_for_function("S.drill && !S.drill.intro", timeout=6000)
    pg.evaluate("S.drill = S.drillState = S.sbState = null; go('course')"); pg.wait_for_timeout(400)
    assert pg.evaluate("[S.view, S.drill]") == ['course', None]
    pg.evaluate("sbSetFrom(SIDE, null)")

    # ---- a missed shot is played in; a practice set's question is not, but can be looked back on
    pz = pg.evaluate("DATA.puzzles.findIndex(P => pathTo(P.node).length > 6)")
    if pz >= 0:
        pg.evaluate(f"startPuzzle({pz})"); seen = watch(pg); played_in(seen, pg.evaluate(f"pathTo(DATA.puzzles[{pz}].node).length - 1"), 'a missed shot')
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(150); assert pg.evaluate(ST)['past']; pg.keyboard.press('End'); pg.wait_for_timeout(150)
    sk = pg.evaluate("(COURSE.find(U => U.kind === 'skill') || {}).id")
    if sk:
        pg.evaluate(f"startQuiz('{sk}', 's1')"); pg.wait_for_timeout(400)
        q = pg.evaluate("[S.drill.kind, !!S.drill.intro, Past.has(S.drill)]"); print('a practice set:', q); assert q[0] == 'q' and not q[1]

    # ---- animations off: nothing is played in, the keys still go back. The tour's line: neither
    pg.evaluate("setSetting('anim', false)"); pg.evaluate(f"startDrillLine('{lid}')"); pg.wait_for_timeout(150)
    assert pg.evaluate("[!!S.drill.intro, S.drill.pv === undefined]") == [False, True], 'animations off: no lead-in'
    pg.wait_for_function(MINE, timeout=8000); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(150); assert pg.evaluate(ST)['past']
    pg.evaluate("setSetting('anim', true)")
    pg.evaluate(f"startDrillLine('{other}', '', null, {{tour: true}})"); pg.wait_for_timeout(150)
    assert pg.evaluate("[!!S.drill.intro, document.querySelectorAll('#dctl .pastctl').length]") == [False, 0], "the tour's line: no lead-in and no steps"
    ctx.close()

    # ---- a phone: played in, no steps under the board, and a tap skips it
    ph = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); q = ph.new_page(); hook(q)
    q.goto(URL + '#train'); q.wait_for_timeout(1300); q.evaluate("Coach.hush && Coach.hush()")
    q.evaluate(f"startDrillLine('{lid}')"); q.wait_for_timeout(420)
    mid = q.evaluate(ST); assert mid['intro'] and mid['pv'] >= 0, mid
    assert q.evaluate("(() => { const c = document.querySelector('#dctl .pastctl'); return !c || getComputedStyle(c).display === 'none'; })()"), 'a phone has no steps under the board in play'
    bb = q.locator('#db svg').bounding_box(); q.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); q.wait_for_timeout(250)
    aft = q.evaluate(ST); assert not aft['intro'] and aft['pv'] == -1 and aft['top'] == mid['top'], ('a tap skips to the position to play, and the page stays where it is', mid, aft)
    q.wait_for_function(MINE, timeout=8000); assert q.evaluate("document.documentElement.scrollWidth") <= 390
    q.screenshot(path=out + 'past_phone.png'); ph.close(); b.close()
finally:
    site.stop()
print('ERRORS:', errors)
assert not errors, errors
print('lead-in checks passed')
