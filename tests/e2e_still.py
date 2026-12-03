"""The board stays still (Still in the template): nothing moves the big board on the screen but the player's own
scrolling and a new place. Over local HTTP with the real engine, at three desktop sizes and two phones, with the page at
its top, a third of the way down and at its foot:
  - a line that is over, with a slip in it, stepped back and forward (the coach's word on the slip comes and goes, the
    engine reads every position);
  - a practice game that is over, with a slip in it, the same;
  - a lesson with the engine on, stepped through;
  - the board with the engine, stepped through.
The board's top is read every 40 ms through each step and the searches after it; wherever the board is on the screen
it must not move at all. (Off the screen, on a phone scrolled down to the panel, the browser keeps what is read still.)
Also: the engine's card keeps its shape while a search starts (no "Thinking" card a third of its height), a step to a
position read before has its answer at once, and on a phone the big board runs from one edge of the screen to the
other with nothing wider than the screen."""
import json
from playwright.sync_api import sync_playwright
from e2e_white import launch
from serve import Site
errors = []
DESK = [(1100, 760), (1280, 800), (1440, 900)]
PHONES = [(390, 844), (360, 640)]
SAMPLE = """async (n) => { const out = []; for (let k = 0; k < n; k++) { const b = document.querySelector('#view .bcol .board'), r = b.getBoundingClientRect();
  const vh = (PHONE.matches ? document.getElementById('app').clientHeight : innerHeight);
  out.push([Math.round(r.top * 10) / 10, Math.round(r.left * 10) / 10, r.bottom > 0 && r.top < vh]); await new Promise(r => setTimeout(r, 40)); } return out; }"""


def hook(pg, tag=''):
    pg.on('pageerror', lambda e: errors.append(f'{tag} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{tag} console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def uci(pg, san):
    return pg.evaluate(f"(() => {{ const ch = new Chess(nodeFen(dNode())); const m = ch.move('{san}'); return m ? m.from + m.to : null; }})()")


def steps(pg, label, calls, n=14):
    """The calls made one by one at each of three scrolls; the board's largest move while it is on the screen."""
    worst = (0, None)
    for at in ('top', 'third', 'foot'):
        pg.evaluate({'top': 'pageTo(0)', 'third': 'pageTo(pager().scrollHeight / 3)', 'foot': 'pageTo(1e7)'}[at]); pg.wait_for_timeout(500)
        base = pg.evaluate(SAMPLE, 3)[-1]
        for c in calls:
            pg.evaluate(c)
            for t, l, seen in pg.evaluate(SAMPLE, n):
                if not (seen and base[2]): continue
                d = max(abs(t - base[0]), abs(l - base[1]))
                if d > worst[0]: worst = (d, (at, c, t, l, base))
    print(f'  {label}: the board moved {worst[0]}px at most', worst[1] or '', flush=True)
    assert worst[0] < 0.6, (label, 'the board moved on its own', worst)


def finish_line(pg):
    pg.evaluate("useSide('w'); startDrillLine('fried-liver', '', null, {from0: true})"); pg.wait_for_timeout(400)
    k = 0
    for _ in range(200):
        st = pg.evaluate('({state: S.drill.state, busy: S.drill.busy, mine: isMine(N[LINES[S.drill.id].n[S.drill.i + 1]] || {})})')
        if st['state'] == 'done': break
        if st['busy']: pg.wait_for_timeout(120); continue
        if st['mine']:
            k += 1
            if k == 3:
                u = uci(pg, 'd3'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(2000); continue
        u = pg.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(250)
    assert pg.evaluate("[S.drill.state, Object.keys(S.drill.whys || {}).length]") == ['done', 1]
    pg.wait_for_timeout(1200)


def finish_game(pg):
    pg.evaluate("(() => { SB_STATE.w.scope = 'italian'; SB_STATE.b.scope = 'none'; S.sbState = S.drill = null; go('sandbox'); sbStart(); })()"); pg.wait_for_timeout(900)
    slipped = False
    for _ in range(300):
        st = pg.evaluate("({s: S.drill.state, b: S.drill.busy, over: sbOver(S.drill)})")
        if st['over']: break
        if st['b'] or st['s'] != 'play': pg.wait_for_timeout(120); continue
        kids = pg.evaluate("sbMyKids(sbAt(S.drill)).map(i => N[i].u)")
        if not kids: pg.wait_for_timeout(150); continue
        if not slipped and pg.evaluate("ply(S.drill.node)") >= 6:
            u = uci(pg, 'h3') or uci(pg, 'a3'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(2000); slipped = True; continue
        u = kids[0]; pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(300)
    assert pg.evaluate("sbOver(S.drill)") and slipped
    pg.wait_for_timeout(1200)


site = Site(docs=True); APP = site.start()
try:
    with sync_playwright() as p:
        b = launch(p)
        for w, h in DESK + PHONES:
            phone = w < 500; tag = f'{w}x{h}'
            ctx = b.new_context(viewport={'width': w, 'height': h}, is_mobile=phone, has_touch=phone); pg = ctx.new_page(); hook(pg, tag)
            print(tag, flush=True)
            pg.goto(APP + '#drill'); pg.wait_for_timeout(1000)
            finish_line(pg)
            if phone:
                edge = pg.evaluate("(() => { const r = document.querySelector('#db').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.width), innerWidth, document.documentElement.scrollWidth, document.getElementById('app').scrollWidth, getComputedStyle(document.querySelector('#db')).borderRadius]; })()")
                assert edge[0] == 0 and edge[1] == edge[2] and edge[3] <= edge[2] and edge[4] <= edge[2] and edge[5] == '0px', ('the board runs from edge to edge, and nothing is wider than the screen', edge)
            # the card keeps its shape through a step: a search that has just started has the rows of one that is done
            pg.evaluate("drillView(-999)"); pg.wait_for_timeout(1500)
            full = pg.evaluate("document.getElementById('deng').getBoundingClientRect().height")
            pg.evaluate("Ana.cache.clear(); drillView(1)")
            fresh = pg.evaluate("[document.getElementById('deng').getBoundingClientRect().height, EngineUI.ready(), document.querySelectorAll('#deng .erow').length]")
            assert fresh[2] == 3 and fresh[0] >= full * 0.8, ('the card keeps its rows while the search starts', full, fresh)
            # a step back to a position read before has its answer at once: no thinking, the arrows on the board
            pg.wait_for_timeout(2600); pg.evaluate("drillView(-1)"); pg.wait_for_timeout(2600)
            back = pg.evaluate("(() => { drillView(1); return [EngineUI.ready(), document.querySelectorAll('#db svg g.eng > *').length > 0, document.getElementById('deval').textContent]; })()")
            assert back[0] and back[1] and back[2].startswith('Engine, depth'), ('a position read before: at once', back)
            pg.evaluate("drillView(999)"); pg.wait_for_timeout(800)
            steps(pg, 'a line that is over', ['drillView(-1)'] * 9 + ['drillView(1)'] * 9 + ['drillView(-999)', 'drillView(999)'])
            finish_game(pg)
            steps(pg, 'a practice game that is over', ['sbView(-1)'] * 8 + ['sbView(1)'] * 8 + ['sbView(-999)', 'sbView(999)'])
            # a lesson with the engine on
            pg.evaluate("EngineUI.set(true); openLine('fried-liver', 4)"); pg.wait_for_timeout(1500)
            steps(pg, 'a lesson with the engine on', ['step(1)'] * 8 + ['step(-1)'] * 4, n=12)
            # the board with the engine
            pg.evaluate("exploreNode(LINES['fried-liver'].n[10])"); pg.wait_for_timeout(1500)
            steps(pg, 'the board with the engine', ['exStep(-1)'] * 6 + ['exStep(1)'] * 6, n=12)
            pg.evaluate("EngineUI.set(false)")
            ctx.close()
finally:
    site.stop()
print('ERRORS:', errors)
assert not errors, errors
print('still checks passed')
