"""How fast the page is, measured: the house playbook with the Queen's Gambit added and seven hundred lines played, in
Chromium with the processor slowed four times (about a mid-range phone), on a desktop window and on a phone.

What is held to a number (each budget is about twice what the page takes today on the machine the suites run on, and
well under what it took before the speed pass, so a change that brings a cost back fails here):

- the styles: no :has() anchored on the page's root, its body or #view. One such rule makes every change under it
  restyle the whole page (a board drawn again, a clock's tick, a line of a panel); the root's classes (Shape) say the
  same for nothing. And so: what one small change costs on the longest pages.
- the data: the books come as JSON blocks, not as script, and the boot's longest stretch without a frame.
- small boards: their pieces are pictures (two elements a piece, not a drawing copied in for each).
- every place: how long it takes to draw and show, how many times it is laid out for it, and what it costs while
  nothing happens (script, style and layout work a second; timers).
- single actions: a move in a line, a move in a practice game, a step of a lesson, an answer in a mini game, the sheets.
- the record: what a save costs.
- the network: what a visit asks of chess.com on its own.

Over local HTTP with the places as paths. The numbers are printed, so a run is also the current state of things."""
import sys, json, re, statistics
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []; out = Path(out)
site = Site(docs=True); URL = site.start()
RATE = 4
READY = "typeof S !== 'undefined' && document.getElementById('view').children.length > 0"
MET = ['TaskDuration', 'ScriptDuration', 'LayoutDuration', 'RecalcStyleDuration', 'LayoutCount', 'RecalcStyleCount']

# a record with some weight: the Queen's Gambit added, seven lines in ten played, some of them with slips
SEED = """(() => {
  const now = Date.now(), h = s => { let x = 7; for (const c of s) x = (x * 31 + c.charCodeAt(0)) >>> 0; return x; };
  try { if (typeof setPack === 'function' && packOf(BOOKS.w.full || BOOKS.w, 'whiteQG') !== 'qg') setPack('whiteQG', 'qg'); } catch(e){}
  for (const s of ['w', 'b']) for (const id of BOOKS[s].drillAll){ const k = h(id) % 10; if (k < 7) Prog.d.lines[id] = {box: k % 6, seen: 3 + k, clean: 2 + k % 3, last: now - k * 864e5, due: now + (k - 3) * 864e5, g: [100, 62, 100], v: VER[id] || 1}; if (k === 3) Prog.d.lines[id].sl = {5: 2}; }
  Prog.save(); return [Object.keys(Prog.d.lines).length, JSON.stringify(Prog.d).length];
})()"""

# place, how to get there, what its drawing may take to the next frame (ms), what it may cost a second while left alone
PLACES = [
    ('home', "go('course')", 520, 25),
    ('sandbox menu', "go('sandbox')", 420, 90),      # (its stage plays: one small board a tick, as the Quizzes' do)
    ('your games', "S.gseg = 'over'; go('games')", 420, 25),
    ('games: openings', "S.gseg = 'open'; go('games')", 560, 25),
    ('train', "S.tr = null; S.tac = null; go('drill')", 560, 25),
    ('train: tactics', "S.tr = null; S.tac = {pg: 'home'}; go('drill')", 560, 25),
    ('train: the gift', "S.tr = null; S.tac = {pg: 'gift'}; go('drill')", 420, 25),
    ('your book', "go('book')", 520, 25),
    ('quizzes', "Qz.go()", 420, 90),
    ('quizzes: a colour', "Qz.go('w')", 520, 90),
    ('quizzes: an opening', "Qz.go('w', Qz.cat('w').ops[0].id)", 420, 90),
    ('mini games', "S.mini = null; go('mini')", 420, 90),      # (its three boards play in turn: one a tick)
    ('a mini game', "S.mini = 'find'; go('mini')", 460, 25),
    ('endings', "go('endings')", 520, 25),
    ('analysis', "go('analysis')", 620, 25),
    ('social', "go('social')", 420, 25),
    ('shop', "go('shop')", 420, 25),
    ('a lesson', "openLine(BOOKS[SIDE].drillAll[0])", 460, 25),
    ("an opening's page", "setChapter(Object.keys(CHAPTERS)[0])", 620, 25),
]
MOVE = "(() => { const D = S.drill; if (!D || D.busy || D.intro || D.state !== 'play') return 'wait'; const ex = expectedMove()[0]; tryMove(ex.slice(0, 2), ex.slice(2, 4)); return 'ok'; })()"
SBMOVE = "(() => { const D = S.drill; if (!D || D.busy || D.intro || D.state !== 'play') return 'wait'; const k = sbMyKids(sbAt(D))[0]; if (k === undefined) return 'wait'; const u = N[k].u; tryMove(u.slice(0, 2), u.slice(2, 4)); return 'ok'; })()"
# action, how to get there, the action, how many times, the frame it may take (ms)
ACTS = [
    ('a move in a line', "startDrillLine(BOOKS[SIDE].drillAll[5])", MOVE, 3, 170),
    ('a move in a practice game', "go('sandbox'); sbStart()", SBMOVE, 3, 190),
    ('a step of a lesson', "openLine(BOOKS[SIDE].drillAll[0])", "document.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowRight', bubbles: true})), 'ok'", 3, 150),
    ('an answer in a mini game', "S.mini = 'colours'; go('mini')", "Mini.answer('l'), 'ok'", 3, 120),
    ('a mini game from its card', "S.mini = null; S.mg = null; go('mini')", "Mini.open('find', true), 'ok'", 1, 320),
    ('Help opened', "S.mini = null; go('course')", "Help.open(), 'ok'", 1, 260),
    ('a word typed in Help', "1", "(() => { const i = document.querySelector('#helpPanel input'); i.value = 'quiz'; i.dispatchEvent(new Event('input', {bubbles: true})); return 'ok'; })()", 1, 140),
    ('an opening opened in Train', "Help.close(); S.tr = null; S.tac = null; go('drill')", "Train.openChapter('w', BOOKS.w.chapters[0].id), 'ok'", 1, 280),
    ('a set of tactics started', "S.tr = null; S.tac = {pg: 'home'}; go('drill')", "Tac.start({mode: 'set', title: 'Tactics', ids: Tac.pick(Tac.pool())}), 'ok'", 1, 320),
]


def metrics(cdp):
    m = {x['name']: x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    return {k: m.get(k, 0) for k in MET}


def hook(pg, name):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def one_change(pg, sel):
    """one element's contents written again, and the page's styles and layout brought up to date: the median of twelve"""
    return pg.evaluate("""async (sel) => { const el = document.querySelector(sel); if (!el) return null; const html = el.innerHTML, ts = [];
      for (let i = 0; i < 12; i++){ await new Promise(r => setTimeout(r, 30)); const t = performance.now(); el.innerHTML = html; getComputedStyle(el).color; el.getBoundingClientRect(); ts.push(performance.now() - t); }
      ts.sort((a, b) => a - b); return ts[6]; }""", sel)


def run(p, name, vp, touch):
    b = launch(p)
    ctx = b.new_context(viewport=vp, has_touch=touch, is_mobile=touch)
    ctx.add_init_script("window.__paths = true; window.__lt = []; try { new PerformanceObserver(l => { for (const e of l.getEntries()) window.__lt.push(Math.round(e.duration)); }).observe({type: 'longtask', buffered: true}); } catch(e){}")
    pg = ctx.new_page(); hook(pg, name); asked = []
    pg.on('request', lambda r: asked.append(r.url) if 'chess.com' in r.url or 'lichess' in r.url else None)
    cdp = ctx.new_cdp_session(pg); cdp.send('Performance.enable')
    pg.goto(URL + 'home'); pg.wait_for_function(READY)
    seed = pg.evaluate(SEED); pg.reload(); pg.wait_for_function(READY); pg.wait_for_timeout(600)
    print(f'== {name}: {seed[0]} lines played, a record of {seed[1] // 1024} KB; the processor slowed {RATE} times')

    if not touch:
        # ---- the styles: nothing anchored on the page's root asks :has()
        high = pg.evaluate("""(() => { const bad = [], seen = new Set(); const walk = rs => { for (const r of rs){ if (r.cssRules && !r.selectorText){ walk(r.cssRules); continue; } const t = r.selectorText; if (!t || !t.includes(':has(')) continue;
            // each selector of the list; the compound a :has( belongs to; a compound that is the root, the body, the app, #view or nothing at all (any element) is anchored too high
            let d = 0, cur = '', parts = []; for (const ch of t){ if (ch === '(') d++; if (ch === ')') d--; if (ch === ',' && !d){ parts.push(cur); cur = ''; } else cur += ch; } parts.push(cur);
            for (const part of parts){ let depth = 0, comp = ''; for (let i = 0; i < part.length; i++){ const ch = part[i];
                if (!depth && part.startsWith(':has(', i)){ const c = comp.trim(); if (/^(html|body|:root|#view|#app|\\.app|\\*)?(?![\\w-])/.test(c) && !/^[.#\\[][\\w-]/.test(c.replace(/^(#view|#app|\\.app)/, '')) && (c === '' || /^(html|body|:root|#view|#app|\\.app|\\*)/.test(c))){ const k = part.trim(); if (!seen.has(k)){ seen.add(k); bad.push(k); } } }
                if (ch === '(') depth++; else if (ch === ')') depth--;
                if (!depth && /[\\s>+~]/.test(ch)) comp = ''; else comp += ch; } } } };
          for (const sh of document.styleSheets){ try { walk(sh.cssRules); } catch(e){} } return bad; })()""")
        print(' :has() anchored on the root, the body or #view:', high)
        assert not high, ('a :has() that high restyles the whole page at every change: say it with a class on the root (Shape)', high[:4])
        cls = pg.evaluate("(() => { go('course'); Shape.sync(); const a = [...document.documentElement.classList].filter(c => c.startsWith('is-')).sort(); startDrillLine(BOOKS[SIDE].drillAll[3]); Shape.sync(); const b = [...document.documentElement.classList].filter(c => c.startsWith('is-')).sort(); S.drillState = null; go('course'); return [a, b]; })()")
        print(' the root says what the page is made of:', cls)
        assert 'is-two' in cls[0] and 'is-stage' not in cls[0] and {'is-stage', 'is-board'} <= set(cls[1]) and 'is-two' not in cls[1], cls

        # ---- the data is data, and small boards are pictures
        d = pg.evaluate("""(() => { go('course'); return {blocks: ['d-w', 'd-b', 'd-c', 'd-e', 'd-t'].map(id => { const e = document.getElementById(id); return e ? e.type + ':' + e.textContent.length : null; }),
            books: [BOOKS.w.nodes.length > 1000, BOOKS.b.nodes.length > 1000, !!DATA_C.units.length, !!EGD.items.length],
            drawn: document.querySelectorAll('#view .thumb use[href^="#p-"]').length, pics: document.querySelectorAll('#view .thumb use[href^="#pi-"]').length, big: document.querySelectorAll('#view .chero .board use').length,
            sq: document.querySelectorAll('#view .thumb svg .sq-d').length, boards: document.querySelectorAll('#view .thumb svg').length, defs: document.querySelectorAll('image[id^="pi-"]').length}; })()""")
        print(' data and small boards:', d)
        assert d['blocks'] == ['application/json:0'] * 5 and all(d['books']), ('the books are JSON blocks, read once and let go', d)
        assert d['defs'] == 12 and d['drawn'] == 0 and d['pics'] > 100 and d['sq'] == d['boards'] > 10, ('a small board: one shape for its dark squares, a picture for each piece', d)

    cdp.send('Emulation.setCPUThrottlingRate', {'rate': RATE})
    # ---- the boot, with the record in place
    m0 = metrics(cdp); pg.reload(); pg.wait_for_function(READY)
    nav = pg.evaluate("(() => { const n = performance.getEntriesByType('navigation')[0]; return {dom: Math.round(n.domInteractive), load: Math.round(n.loadEventEnd), lt: window.__lt.slice()}; })()")
    pg.wait_for_timeout(1500); m1 = metrics(cdp)
    print(f" boot: ready after {nav['dom']} ms (loaded {nav['load']}); script {1000 * (m1['ScriptDuration'] - m0['ScriptDuration']):.0f} ms; its longest stretches without a frame: {sorted(nav['lt'], reverse=True)[:5]}")
    assert nav['dom'] < 2700, ('the page is ready in good time', nav)
    assert max(nav['lt'] or [0]) < 900, ('no stretch of the boot holds the page for most of a second (the books read as script took 1.7 s)', nav['lt'])

    # ---- every place: its drawing, and what it costs left alone
    print(f"   {'place':22} {'draw':>5} {'shown':>6} {'laid out':>9} {'styled':>8} | alone, a second: {'script':>6} {'style':>6} {'layout':>6}")
    worst = []
    for nm, js, budget, idle in PLACES:
        a = metrics(cdp)
        r = pg.evaluate("""async (js) => { const t = performance.now(); (0, eval)(js); const s = performance.now() - t;
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return [Math.round(s), Math.round(performance.now() - t)]; }""", js)
        z = metrics(cdp); pg.wait_for_timeout(2600)
        i0 = metrics(cdp); pg.wait_for_timeout(3000); i1 = metrics(cdp)
        per = {k: 1000 * (i1[k] - i0[k]) / 3 for k in MET}; busy = per['ScriptDuration'] + per['RecalcStyleDuration'] + per['LayoutDuration']
        lay = z['LayoutCount'] - a['LayoutCount']
        print(f"   {nm:22} {r[0]:5} {r[1]:6} {1000 * (z['LayoutDuration'] - a['LayoutDuration']):5.0f} x{lay:<2.0f} {1000 * (z['RecalcStyleDuration'] - a['RecalcStyleDuration']):6.0f}   | {per['ScriptDuration']:23.0f} {per['RecalcStyleDuration']:6.0f} {per['LayoutDuration']:6.0f}")
        if r[1] > budget: worst.append((nm, 'shown after', r[1], 'ms, over', budget))
        if busy > idle: worst.append((nm, 'left alone costs', round(busy), 'ms a second, over', idle))
        # (a mini game measures its plate's type and its board: seven small layouts while the plate's typefaces are still
        #  on their way, ten or eleven once they have settled, when the name and the score are also put on the middle
        #  across and the rows are measured a second time. Which of the two a run sees depends on the pages before it:
        #  the Sandbox's stage asks for the same faces, so after it they have settled, as they have on the real site.)
        if lay > (12 if nm == 'a mini game' else 8): worst.append((nm, 'laid out', lay, 'times for one drawing'))
    assert not worst, worst

    # ---- one small change on the longest pages (it was 50 to 60 ms on each)
    for nm, js, sel in [('your book', "go('book')", '#view button'), ('quizzes: a colour', "Qz.go('w'); Qz.Live.stop()", '.qzop .qzthumb'), ('a line on the board', "startDrillLine(BOOKS[SIDE].drillAll[3])", '#db')]:
        pg.evaluate(js); pg.wait_for_timeout(1500); t = one_change(pg, sel)
        print(f'   one change on {nm}: {t:.1f} ms'); assert t is not None and t < 22, (nm, t)
    pg.evaluate("S.drillState = null; go('course')"); pg.wait_for_timeout(300)

    # ---- single actions
    slow = []
    for nm, pre, act, n, budget in ACTS:
        pg.evaluate(pre); pg.wait_for_timeout(2600); got = []
        for k in range(n):
            for _ in range(80):
                r = pg.evaluate("async (js) => { const t = performance.now(); const v = (0, eval)(js); const s = performance.now() - t; await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return [v, Math.round(s), Math.round(performance.now() - t)]; }", act)
                if r[0] != 'wait': break
                pg.wait_for_timeout(120)
            assert r[0] == 'ok', (nm, r)
            got.append(r[2]); pg.wait_for_timeout(1500)
        med = statistics.median(got); print(f'   {nm:28} {got} ms to the next frame')
        if med > budget: slow.append((nm, got, budget))
    assert not slow, slow
    pg.evaluate("typeof Help !== 'undefined' && Help.close(); S.mini = null; S.drillState = null; S.tr = null; go('course')")

    # ---- the record
    sv = pg.evaluate("(() => { const t = performance.now(); for (let i = 0; i < 5; i++) Prog.save(); return (performance.now() - t) / 5; })()")
    print(f'   a save of the record: {sv:.0f} ms'); assert sv < 90, sv
    # ---- the network: a visit asks chess.com a few things and no more, and never the same thing twice in a row
    pg.wait_for_timeout(2500)
    print(f'   asked of chess.com on its own in this visit: {len(asked)}', sorted(set(re.sub(r"^https://", "", u)[:70] for u in asked))[:6])
    assert len(asked) <= 12 and all(asked.count(u) <= 3 for u in set(asked)), asked[:12]
    lt = pg.evaluate("window.__lt"); print(f'   stretches of 50 ms or more without a frame since the boot: {len(lt)}, the longest {sorted(lt, reverse=True)[:6]}')
    b.close()


try:
    with sync_playwright() as p:
        run(p, 'a desktop window, 1280 by 800', {'width': 1280, 'height': 800}, False)
        run(p, 'a phone, 390 by 844', {'width': 390, 'height': 844}, True)
    real = [e for e in errors if 'ERR_' not in e and 'Failed to load resource' not in e]
    print('console errors:', real[:6]); assert not real, real[:6]
    print('PERF OK')
finally:
    site.stop() if hasattr(site, 'stop') else None
