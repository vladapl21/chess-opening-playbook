"""Mini games (app/mini.js): the tab and its page of games; Light or dark? from its card to a run and its end (the
board blank until a square is answered, the clock that waits for the first answer, a miss and what it costs, the keys,
no engine and no coach meanwhile, the board back at the end with the misses ringed); what is kept and the points and
badges it earns; a run left is a run dropped; the squares dealt (never the same twice running, the missed ones more
often); two copies of the record merged; the way back and the browser's Back; a phone, a short phone and a dark one;
a new visitor, for whom the tab is open; Help. Over local HTTP, the website's own page with the places as paths.
Two devices: tests/e2e_accounts.py and tests/e2e_artifact_sync.py."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []; out = Path(out)
site = Site(docs=True); URL = site.start()
PATHS = "window.__paths = true"


def hook(pg, name=''):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def hush(pg, ms=300):
    pg.wait_for_timeout(ms); pg.evaluate("Coach.hush && Coach.hush()")


RIGHT = "(Mini.dark(S.mg.sq) ? 'd' : 'l')"
WRONG = "(Mini.dark(S.mg.sq) ? 'l' : 'd')"
# the colour each square of the board is drawn in, and how many different ones there are
FILLS = "(() => { const q = [...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill); return {n: q.length, kinds: new Set(q).size, of: i => q[i]}; })()"
STATE = "(() => { const G = S.mg; return {st: G.state, score: G.score, row: G.row, best: G.best, miss: G.miss.length, sq: G.sq, ask: document.getElementById('mnAsk').innerText.trim(), left: Math.round(Mini.left()), t: !!Mini.T}; })()"


def right(pg, n=1, key=False):
    for _ in range(n):
        c = pg.evaluate(RIGHT)
        if key: pg.keyboard.press('ArrowRight' if c == 'd' else 'ArrowLeft')
        else: pg.click(f'.mnans.{c}')
        pg.wait_for_timeout(40)


def end_run(pg):
    """let the clock run out now"""
    pg.evaluate("S.mg.end = performance.now() + 60"); pg.wait_for_function("S.mg && S.mg.state === 'done'", timeout=4000); pg.wait_for_timeout(450)      # (the board's colours fade back in)


try:
    with sync_playwright() as p:
        b = launch(p)
        c = b.new_context(viewport={'width': 1280, 'height': 800}); c.add_init_script(PATHS)
        pg = c.new_page(); hook(pg, 'desk'); pg.goto(URL); pg.wait_for_timeout(1200)

        # ---- the tab: the fifth, after Train; its page is the games, one so far, and a card alone fills the page's width
        tabs = [t.split('\n')[0].strip() for t in pg.locator('.tabs button').all_inner_texts()]
        assert tabs[4] == 'Mini games' and len(tabs) == 8, tabs
        pg.click('.tabs [data-view="mini"]'); pg.wait_for_timeout(500)
        tip = pg.evaluate("(document.querySelector('.coach .cbub') || {}).innerText || ''"); print('the coach on the tab, first visit:', tip.replace('\n', ' | '))
        assert tip and len(tip) < 90, tip
        hub = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), c = document.querySelector('.mncard'), v = R(document.getElementById('view')), p = R(c.querySelector('.mnpic'));
          return {view: S.view, path: location.pathname, tab: document.querySelector('.tabs [aria-selected=true]').dataset.view, cards: document.querySelectorAll('.mncard').length, games: MINI.length,
            wide: R(c).width / v.width, pic: [Math.round(p.width), Math.round(p.height)], name: c.querySelector('.mnname').innerText, tiles: c.querySelectorAll('.mnt').length, go: c.querySelector('.mngo').innerText,
            fills: new Set([...c.querySelectorAll('.q')].map(e => getComputedStyle(e).fill)).size, depth: Nav.depth(), foot: R(c).bottom <= innerHeight}; })()""")
        print('the tab\'s page:', hub)
        assert hub['view'] == 'mini' and hub['path'] == '/mini' and hub['tab'] == 'mini' and hub['cards'] == hub['games'] == 1 and hub['depth'] == 1, hub
        assert hub['wide'] > .95 and hub['pic'][0] == hub['pic'][1] >= 380 and hub['name'] == 'Light or dark?' and hub['tiles'] == 0 and hub['go'] == 'Play' and hub['fills'] == 3 and hub['foot'], ('a card alone is the page: a big picture, its name, Play', hub)
        hush(pg); pg.screenshot(path=str(out / 'mini_hub.png'))
        pg.click('.tabs [data-view="sandbox"]'); pg.wait_for_timeout(300); pg.click('.tabs [data-view="mini"]'); pg.wait_for_timeout(400)
        assert pg.locator('.coach .cbub').count() == 0 or pg.evaluate("document.querySelector('.coach .cbub').innerText") != tip, 'the tab\'s first word is said once'
        hush(pg)

        # ---- every square's colour, against the chess library
        assert pg.evaluate("[...Array(64).keys()].every(i => (new Chess().square_color(Mini.name(i)) === 'dark') === Mini.dark(i))"), 'the colours'
        assert pg.evaluate("[Mini.name(0), Mini.name(7), Mini.name(63), Mini.dark(0), Mini.dark(7)]") == ['a1', 'h1', 'h8', True, False]

        # ---- the game: one tap from the card to the first square. The board is blank, and the clock waits
        pg.click('[data-mini="colours"]'); pg.wait_for_timeout(500)
        tip2 = pg.evaluate("(document.querySelector('.coach .cbub') || {}).innerText || ''"); print('the coach in the game, first visit:', tip2.replace('\n', ' | '))
        assert 'a1' in tip2, tip2
        g = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), G = S.mg, q = [...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill), cs = getComputedStyle(document.documentElement);
          return {path: location.pathname, st: G.state, ask: document.getElementById('mnAsk').innerText.trim(), name: Mini.name(G.sq), squares: q.length, kinds: new Set(q).size, end: G.end, t: !!Mini.T,
            up: document.getElementById('mnUp').innerText.replace(/\\n/g, ' | '), depth: Nav.depth(), ans: [...document.querySelectorAll('.mnans')].map(a => a.innerText.trim().split('\\n')[0]), keys: [...document.querySelectorAll('.mnans kbd')].map(k => k.innerText),
            act: Math.round(R(document.getElementById('mnAct')).bottom), ih: innerHeight, page: document.documentElement.scrollHeight, board: Math.round(R(document.getElementById('mnb')).width),
            score: document.getElementById('mnScore').innerText, clock: document.querySelector('#mnClock i').style.transform, eng: !!EngineUI.host, rules: [...document.querySelectorAll('.mnpanel > .bul li')].map(l => l.innerText)}; })()""")
        print('a game opened:', g)
        assert g['path'] == '/mini/colours' and g['st'] == 'armed' and re.fullmatch(r'[a-h][1-8]', g['ask']) and g['ask'] == g['name'] and g['depth'] == 2, g
        assert g['squares'] == 64 and g['kinds'] == 1 and g['end'] == 0 and not g['t'] and g['score'] == '0' and not g['eng'], ('the board is blank and the clock waits', g)
        assert g['up'] == 'Mini games | Light or dark?' and g['ans'] == ['Light', 'Dark'] and g['keys'] == ['←', '→'], g
        assert g['act'] <= g['ih'] and g['page'] <= g['ih'] + 1 and g['board'] >= 420, ('the board, the square asked and the answers are one screen', g)
        assert g['rules'] == ['30 seconds, from your first answer', 'A miss costs 3 seconds'], g['rules']
        assert pg.inner_text('.mnnext > span:last-child').strip() == 'Quick eye at 15 in one run', 'the next badge and what it asks'
        pg.wait_for_timeout(700); assert pg.evaluate("[S.mg.state, S.mg.end]") == ['armed', 0], 'still waiting for the first answer'
        hush(pg, 0); pg.screenshot(path=str(out / 'mini_armed.png'))

        # ---- a right answer: the clock starts, the square shows in its own colour where it stands, the next is asked
        s0 = pg.evaluate(STATE); c0 = pg.evaluate(RIGHT); pg.click(f'.mnans.{c0}'); pg.wait_for_timeout(60)
        s1 = pg.evaluate(STATE)
        shown = pg.evaluate(f"""(() => {{ const q = document.querySelector('#mnb .q[data-q="{s0['sq']}"]'), cs = getComputedStyle(document.documentElement), fill = getComputedStyle(q).fill, m = document.querySelector('#mnb .mnm');
          const want = getComputedStyle(Object.assign(document.body.appendChild(document.createElement('i')), {{style: 'color:var(--sq-' + (Mini.dark({s0['sq']}) ? 'dark' : 'light') + ')'}})).color;
          return {{on: q.classList.contains('on'), n: document.querySelectorAll('#mnb .q.on').length, mark: m && m.getAttribute('class'), label: m && m.querySelector('text').textContent, snd: Sound.last, hit: [...document.querySelectorAll('.mnans.hit')].map(a => a.dataset.ans), want}}; }})()""")
        print('a right answer:', s1, shown)
        assert s1['st'] == 'run' and s1['score'] == 1 and s1['row'] == 1 and s1['t'] and 29000 < s1['left'] <= 30000 and s1['sq'] != s0['sq'] and s1['ask'] == pg.evaluate("Mini.name(S.mg.sq)"), s1
        assert shown['on'] and shown['n'] == 1 and shown['mark'] == 'mnm ok' and shown['label'] == s0['ask'] and shown['snd'] == 'move' and shown['hit'] == [c0], shown
        pg.wait_for_timeout(400)      # (the colour fades in)
        assert pg.evaluate(f"getComputedStyle(document.querySelector('#mnb .q[data-q=\"{s0['sq']}\"]')).fill") == shown['want'], 'in its own colour'
        assert pg.locator('.coach .cbub').count() == 0 and pg.evaluate('EngineUI.host') is None, 'no coach and no engine during a run'
        # the keys: the arrows, and L and D
        right(pg, 3, key=True)
        k = pg.evaluate(RIGHT); pg.keyboard.press('d' if k == 'd' else 'l'); pg.wait_for_timeout(60)
        s2 = pg.evaluate(STATE); assert s2['score'] == 5 and s2['row'] == 5, s2
        assert pg.inner_text('#mnRow') == '5 in a row' and pg.inner_text('#mnScore') == '5'
        pg.screenshot(path=str(out / 'mini_run.png'))

        # ---- a miss: three seconds off the clock, the right colour shown for a moment (the square asked stays up, and no
        # answer is taken meanwhile), then the next square
        s3 = pg.evaluate(STATE); w = pg.evaluate(WRONG); pg.click(f'.mnans.{w}'); pg.wait_for_timeout(80)
        s4 = pg.evaluate(STATE)
        miss = pg.evaluate("""({mark: document.querySelector('#mnb .mnm').getAttribute('class'), label: document.querySelector('#mnb .mnm text').textContent, hit: [...document.querySelectorAll('.mnans.hit')].map(a => a.dataset.ans), no: [...document.querySelectorAll('.mnans.no')].map(a => a.dataset.ans),
          say: document.getElementById('mnSay').innerText, snd: Sound.last, pen: (document.querySelector('.mnpen') || {}).innerText, low: document.getElementById('mnClock').classList.contains('hit')})""")
        print('a miss:', s4, miss)
        assert s4['score'] == 5 and s4['row'] == 0 and s4['miss'] == 1 and s4['ask'] == s3['ask'] and 2800 <= s3['left'] - s4['left'] <= 3400, ('three seconds, and the square stays up', s3, s4)
        other = 'd' if w == 'l' else 'l'
        assert miss['mark'] == 'mnm bad' and miss['label'] == s3['ask'] and miss['hit'] == [other] and miss['no'] == [w] and miss['snd'] == 'wrong' and miss['pen'] == '−3' and miss['low'], miss
        assert miss['say'] == f"{s3['ask']} is {'dark' if other == 'd' else 'light'}.", miss['say']
        pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(40)
        assert pg.evaluate("[S.mg.score, S.mg.miss.length, S.mg.log.length]") == [5, 1, 6], 'no answer is taken while the miss is shown'
        pg.screenshot(path=str(out / 'mini_miss.png'))
        pg.wait_for_timeout(750)
        s5 = pg.evaluate(STATE); assert s5['ask'] != s3['ask'] and s5['st'] == 'run' and pg.locator('.mnans.no, .mnans.hit').count() == 0, s5
        assert pg.evaluate("document.querySelector('#mnb .mnm').getAttribute('class')") == 'mnm bad', 'the missed square stays on the board until the next answer'
        right(pg, 3)

        # ---- the end: the board is back, the miss ringed; the result, and what is kept
        xp0 = pg.evaluate('Level.xp()')
        end_run(pg)
        d = pg.evaluate("""(() => { const G = S.mg, R = Mini.rd('colours'), q = [...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill);
          return {st: G.state, t: !!Mini.T, head: document.getElementById('mnAsk').innerText.replace(/\\s+/g, ' ').trim(), show: document.getElementById('mnb').classList.contains('show'), kinds: new Set(q).size,
            rings: [...document.querySelectorAll('#mnb .mnm')].map(m => m.getAttribute('class') + ':' + m.querySelector('text').textContent), box: document.querySelector('.mnpanel .donebox h4').innerText,
            tiles: [...document.querySelectorAll('.mnpanel .donebox .mnt')].map(t => t.innerText.replace(/\\n/g, ' ')), missed: [...document.querySelectorAll('.mnpanel .mnsq')].map(x => x.innerText.trim().split(/\\s/)[0]),
            again: (document.getElementById('mnAgain') || {}).innerText, ans: document.querySelectorAll('.mnans').length, rec: [R.n, R.ok, R.best, R.row, R.r.reduce((a, x) => a + x, 0), R.w.reduce((a, x) => a + x, 0)], snd: Sound.last, eng: !!EngineUI.host}; })()""")
        print('the end of a run:', d)
        assert d['st'] == 'done' and not d['t'] and d['head'] == '8 squares' and d['show'] and d['kinds'] == 2 and d['rings'] == ['mnm bad:' + s3['ask']], d
        assert d['box'] == 'New best' and d['tiles'] == ['8 Right', '1 Missed', '5 In a row'] and d['missed'] == [s3['ask']] and d['again'] == 'Play again' and d['ans'] == 0 and d['snd'] == 'win' and not d['eng'], d
        assert d['rec'] == [1, 0, 8, 5, 8, 1], ('one run, its best, its longest run, every answer by its square', d['rec'])
        assert pg.evaluate('Level.xp()') == xp0 and pg.evaluate('mgXP(Prog.d)') == 0, 'a run short of ten earns no points'
        hush(pg); pg.screenshot(path=str(out / 'mini_done.png'))

        # ---- again (Enter): a new run, the board blank; ten right or more earns its points, and fifteen the first badge
        pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
        a = pg.evaluate("(() => { const q = [...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill); return [S.mg.state, S.mg.score, new Set(q).size, document.querySelectorAll('#mnb .mnm').length, Mini.rd('colours').n]; })()")
        assert a == ['armed', 0, 1, 0, 1], a
        right(pg, 15); pg.wait_for_timeout(100)
        assert pg.evaluate("[S.mg.score, S.mg.best, !!(Prog.d.badges || {}).mc15]") == [15, 15, False], 'nothing is kept before a run is over'
        end_run(pg)
        r = pg.evaluate("(() => { const R = Mini.rd('colours'); return {rec: [R.n, R.ok, R.best, R.row], xp: mgXP(Prog.d), gain: Level.xp(), badge: !!(Prog.d.badges || {}).mc15, b25: !!(Prog.d.badges || {}).mc25, box: document.querySelector('.mnpanel .donebox h4').innerText, say: (document.querySelector('.coach .cbub') || {}).innerText || ''}; })()")
        print('a run of fifteen:', r)
        assert r['rec'] == [2, 1, 15, 15] and r['xp'] == pg.evaluate('XP.mini') and r['gain'] >= xp0 + r['xp'] and r['badge'] and not r['b25'] and r['box'] == 'New best' and 'Quick eye' in r['say'], r
        assert pg.inner_text('.mnnext > span:last-child').strip() == 'Sharp eye at 25 in one run', 'and the one after it'
        hush(pg)
        # a run that is no best says so, with the best
        pg.click('#mnAgain'); pg.wait_for_timeout(250); right(pg, 2); end_run(pg)
        assert pg.evaluate("[document.querySelector('.mnpanel .donebox h4').innerText, document.querySelector('.mnbest').innerText, Mini.rd('colours').best, Mini.rd('colours').n]") == ["Time's up", 'Your best is 15', 15, 3]

        # ---- a run that is left is dropped: the bar goes back to the games, nothing is kept, and the clock is stopped
        pg.click('#mnAgain'); pg.wait_for_timeout(250); right(pg, 4)
        pg.click('#mnUp'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.view, S.mini || null, S.mg || null, Mini.T, location.pathname, Mini.rd('colours').n]") == ['mini', None, None, 0, '/mini', 3], 'left: dropped'
        card = pg.evaluate("[...document.querySelectorAll('.mncard .mnt')].map(t => t.innerText.replace(/\\n/g, ' '))"); print('the card after three runs:', card)
        assert card == ['15 Best', '15 In a row', '3 Runs'], card
        hush(pg); pg.screenshot(path=str(out / 'mini_hub_played.png'))
        # another tab drops it too, and so does the browser's Back, which leads to the games
        pg.click('[data-mini="colours"]'); pg.wait_for_timeout(300); right(pg, 2)
        pg.click('.tabs [data-view="social"]'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.view, S.mini || null, S.mg || null, Mini.T]") == ['social', None, None, 0]
        pg.click('.tabs [data-view="mini"]'); pg.wait_for_timeout(300); pg.click('[data-mini="colours"]'); pg.wait_for_timeout(300); right(pg, 1)
        pg.go_back(); pg.wait_for_timeout(500)
        assert pg.evaluate("[S.view, S.mini || null, location.pathname, Mini.T, Mini.rd('colours').n]") == ['mini', None, '/mini', 0, 3], 'Back from a game: the games'
        # the tab itself, from inside a game, is the list of games
        pg.click('[data-mini="colours"]'); pg.wait_for_timeout(300); pg.click('.tabs [data-view="mini"]'); pg.wait_for_timeout(300)
        assert pg.evaluate("[S.view, S.mini || null, document.querySelectorAll('.mncard').length]") == ['mini', None, 1]

        # ---- the squares dealt: never the same twice running, and the ones missed before more often
        deal = pg.evaluate("""(() => { Mini.open('colours'); const R = Mini.st('colours'); R.r = Array(64).fill(6); R.w = Array(64).fill(0); R.w[20] = 6; R.r[20] = 0;
          const n = Array(64).fill(0); let same = 0, prev = S.mg.sq;
          for (let k = 0; k < 6000; k++){ const i = Mini.pick(); if (i === prev) same++; n[i]++; S.mg.log.push([i, 1]); S.mg.sq = i; prev = i; }
          const rest = n.filter((_, i) => i !== 20), dark = n.reduce((a, x, i) => a + (Mini.dark(i) ? x : 0), 0);
          return {same, weak: n[20], mean: Math.round(rest.reduce((a, x) => a + x, 0) / 63), least: Math.min(...rest), dark: dark / 6000, list: Mini.weak('colours')}; })()""")
        print('six thousand squares dealt:', deal)
        assert deal['same'] == 0 and deal['weak'] > 2 * deal['mean'] and deal['least'] > 40 and .44 < deal['dark'] < .56 and deal['list'] == [20], deal
        pg.evaluate("Mini.leave()"); pg.wait_for_timeout(300)
        pg.click('[data-mini="colours"]'); pg.wait_for_timeout(300)
        assert pg.evaluate("[...document.querySelectorAll('.mnpanel .mnweak .mnsq')].map(x => x.innerText.trim().split(/\\s/)[0])") == ['e3'], 'the panel names the squares missed most'
        assert pg.inner_text('.mnpanel .mnweak').startswith('You miss these most')

        # ---- two copies of the record: the higher of every count, whichever way round
        m = pg.evaluate("""(() => { const A = {mg: {colours: {n: 3, ok: 1, best: 12, row: 7, at: 5, r: [1, 0, 4], w: [0, 2]}}}, B = {mg: {colours: {n: 2, ok: 2, best: 19, row: 5, at: 9, r: [0, 3], w: [1, 1, 1]}, other: {n: 1, best: 4}}};
          const x = mergeProg(A, B).mg, y = mergeProg(B, A).mg, c = mergeProg(A, {}).mg, e = mergeProg({}, {}).mg;
          return {x: x.colours, same: JSON.stringify(x) === JSON.stringify(y) || JSON.stringify(x.colours) === JSON.stringify(y.colours), other: x.other.best, alone: c.colours.best, none: e === undefined, known: KNOWN.has('mg')}; })()""")
        print('two copies merged:', m)
        assert m['x'] == {'n': 3, 'ok': 2, 'best': 19, 'row': 7, 'at': 9, 'r': [1, 3, 4], 'w': [1, 2, 1]} and m['same'] and m['other'] == 4 and m['alone'] == 12 and m['none'] and m['known'], m

        # ---- kept across a reload; a link straight to the game opens it ready, and its way back is the games
        pg.goto(URL + 'mini/colours'); pg.wait_for_timeout(1200)
        assert pg.evaluate("[S.view, S.mini, S.mg.state, Mini.rd('colours').best, location.pathname, !!document.getElementById('mnUp')]") == ['mini', 'colours', 'armed', 15, '/mini/colours', True]
        hush(pg); pg.click('#mnUp'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.view, S.mini || null, location.pathname]") == ['mini', None, '/mini']

        # ---- Help: its questions, found by a word, and the keys
        pg.keyboard.press('?'); pg.wait_for_timeout(300)
        hp = pg.evaluate("(() => { const s = document.querySelector('#helpPanel [data-hsec=\"mini\"]'); return s ? [s.querySelector('.kicker').innerText, s.querySelectorAll('details, .hq').length] : null; })()"); print('Help:', hp)
        assert hp and hp[0].lower() == 'mini games' and hp[1] >= 2, hp
        assert any('Light (Light or dark?)' in x for x in pg.evaluate("Help.KEYS.map(k => k.join(' '))"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

        # ---- a dark screen: the blank board is still between its two colours, and the page reads
        dk = b.new_context(viewport={'width': 1280, 'height': 800}, color_scheme='dark'); dk.add_init_script(PATHS)
        q = dk.new_page(); hook(q, 'dark'); q.goto(URL + 'mini/colours'); q.wait_for_timeout(1200); hush(q)
        right(q, 2)
        cols = q.evaluate("""(() => { const lum = c => { const m = c.match(/[\\d.]+/g).map(Number), k = c.startsWith('color(') ? 255 : 1; return k * (m[0] * 299 + m[1] * 587 + m[2] * 114) / 1000; }      /* (a mix of two colours is given as color(srgb r g b), each from 0 to 1) */, f = e => getComputedStyle(e).fill;
          const tok = v => getComputedStyle(Object.assign(document.body.appendChild(document.createElement('i')), {style: 'color:var(' + v + ')'})).color;
          const blank = [...document.querySelectorAll('#mnb .q:not(.on)')][0]; return {blank: lum(f(blank)), light: lum(tok('--sq-light')), dark: lum(tok('--sq-dark')), bg: lum(getComputedStyle(document.body).backgroundColor), ink: lum(getComputedStyle(document.querySelector('.mnask b')).color)}; })()""")
        print('dark:', cols)
        assert cols['dark'] < cols['blank'] < cols['light'] and cols['bg'] < 60 and cols['ink'] > 180, cols
        q.screenshot(path=str(out / 'mini_dark.png')); dk.close()

        # ---- a phone, and a short one: the header and the tabs step aside for the game, the way back is first on the
        # screen, nothing scrolls sideways, and the square asked, the board and both answers are on the screen at once
        for w, h in ((390, 844), (360, 560), (320, 568)):
            ph = b.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True); ph.add_init_script(PATHS)
            m = ph.new_page(); hook(m, f'phone {w}'); m.goto(URL + 'mini'); m.wait_for_timeout(1200); hush(m)
            bar = m.evaluate("(() => { const t = [...document.querySelectorAll('.tabs button:not([hidden])')]; return [t.length, t[4].innerText.trim(), getComputedStyle(document.querySelector('.tabs')).position, document.documentElement.scrollWidth, Math.round(Math.min(...t.map(x => x.getBoundingClientRect().width)))]; })()")
            assert bar[:4] == [8, 'Minis', 'fixed', w] and bar[4] >= 40, (w, bar)
            if w == 390: m.screenshot(path=str(out / 'mini_phone_hub.png'))
            m.tap('[data-mini="colours"]'); m.wait_for_timeout(500); hush(m, 100)
            L = m.evaluate("""(() => { const R = e => e.getBoundingClientRect(), bd = R(document.getElementById('mnb')), act = R(document.getElementById('mnAct')), ask = R(document.getElementById('mnAsk')), up = R(document.getElementById('mnUp'));
              return {inplay: document.documentElement.classList.contains('inplay'), header: getComputedStyle(document.querySelector('header.top')).display, tabs: Math.round(R(document.querySelector('.tabs')).height), nav: getComputedStyle(document.documentElement).getPropertyValue('--nav-h').trim(),
                wide: Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth), board: [Math.round(bd.left), Math.round(bd.width), Math.round(bd.height)], upTop: Math.round(up.top), askTop: Math.round(ask.top), actBottom: Math.round(act.bottom), ih: innerHeight,
                ans: [...document.querySelectorAll('.mnans')].map(a => [Math.round(R(a).width), Math.round(R(a).height)]), kbd: [...document.querySelectorAll('.mnans kbd')].filter(k => getComputedStyle(k).display !== 'none').length}; })()""")
            print(f'  a phone {w}x{h}:', L)
            assert L['inplay'] and L['header'] == 'none' and L['tabs'] == 0 and L['nav'] == '0px' and L['wide'] <= w, (w, L)
            assert L['board'][1] == L['board'][2] <= w and abs(L['board'][0] * 2 + L['board'][1] - w) <= 1 and L['board'][1] >= 220, (w, 'the board is square, in the middle and no wider than the screen', L)
            assert L['upTop'] < L['askTop'] < L['actBottom'] <= L['ih'] and all(a[0] >= 130 and a[1] >= 56 for a in L['ans']) and L['kbd'] == 0, (w, 'everything a run needs is on the screen, the answers a thumb wide', L)
            c1 = m.evaluate(RIGHT); m.tap(f'.mnans.{c1}'); m.wait_for_timeout(80)
            c2 = m.evaluate(WRONG); m.tap(f'.mnans.{c2}'); m.wait_for_timeout(120)
            assert m.evaluate("[S.mg.state, S.mg.score, S.mg.miss.length]") == ['run', 1, 1], w
            assert m.evaluate("pageY()") == 0, (w, 'the page stays where it is')
            if w == 390: m.screenshot(path=str(out / 'mini_phone_miss.png'))
            m.wait_for_timeout(700); end_run(m); hush(m, 100)
            E = m.evaluate("""(() => { const R = e => e.getBoundingClientRect(), a = R(document.getElementById('mnAgain')); return {again: [Math.round(a.top), Math.round(a.bottom), Math.round(a.height)], ih: innerHeight, wide: document.documentElement.scrollWidth, y: pageY(), n: Mini.rd('colours').n,
              small: [...document.querySelectorAll('#view button, #view summary')].filter(e => { const r = R(e); return r.width > 0 && (r.width < 40 || r.height < 39.5); }).map(e => e.id || e.className)}; })()""")
            assert E['again'][1] <= E['ih'] and E['again'][2] >= 56 and E['wide'] <= w and E['y'] == 0 and E['n'] == 1 and not E['small'], (w, 'Play again is on the screen with the board', E)
            if w == 390: m.screenshot(path=str(out / 'mini_phone_done.png'))
            m.tap('#mnUp'); m.wait_for_timeout(400)
            assert m.evaluate("[S.view, S.mini || null, document.documentElement.classList.contains('inplay'), document.querySelector('.tabs').getBoundingClientRect().height > 40]") == ['mini', None, False, True], (w, 'back to the games: the tabs are back')
            ph.close()
        b.close()

        # ---- a new visitor: the tab is open (it needs no playbook) while the others stay locked, and a run is kept
        nb = launch(p, house=False)
        n = nb.new_context(viewport={'width': 1280, 'height': 800}); n.add_init_script(PATHS)
        v = n.new_page(); hook(v, 'new'); v.goto(URL); v.wait_for_timeout(1200)
        lk = v.evaluate("[PERSONA, document.querySelectorAll('.tabs button.lock').length, document.querySelector('.tabs [data-view=\"mini\"]').classList.contains('lock'), [...document.querySelectorAll('.tabs button:not([hidden])')].length]"); print('a new visitor:', lk)
        assert lk == ['new', 5, False, 7], lk
        v.click('.tabs [data-view="mini"]'); v.wait_for_timeout(400)
        assert v.evaluate("[S.view, document.querySelectorAll('.plocked').length, document.querySelectorAll('.mncard').length]") == ['mini', 0, 1]
        v.click('[data-mini="colours"]'); v.wait_for_timeout(400); right(v, 3); end_run(v)
        assert v.evaluate("[S.mg.state, Mini.rd('colours').best, PERSONA]") == ['done', 3, 'new']
        v.reload(); v.wait_for_timeout(1200)
        assert v.evaluate("[PERSONA, Mini.rd('colours').best, Mini.rd('colours').n]") == ['new', 3, 1], 'kept for a visitor without a playbook too'
        v.goto(URL + 'mini/colours'); v.wait_for_timeout(1000)
        assert v.evaluate("[S.view, S.mini, S.mg && S.mg.state]") == ['mini', 'colours', 'armed'], 'and a link to a game opens it'
        nb.close()
finally:
    site.stop()
print('ERRORS:', errors[:8])
assert not errors
print('mini game checks passed')
