"""A phone's audit: the method every feature is held to on a phone, on a matrix of phones (short and tall, narrow and
wide, a touch screen each), with real taps. It measures; it does not look. `python3 tests/e2e_mobile.py` runs it all and
leaves pictures of every mini game's every state on every phone in tests/out/mobile/ (one sheet a phone) for the eye.

A mini game is the screen (app/mini.js: the stage). On every phone, for every game, through a whole run played by touch:
  - nothing scrolls, and nothing can: the page's scroll is read every 30 ms from the first tap to after the end;
  - every row is on the screen, the board whole, square, a whole number of pixels a square, the same gutter each side,
    and in the same place armed, running, at a miss, after the board turns and when the run is over;
  - the answers are a thumb's size in the lower part of the screen;
  - a thumb still tapping when the run ends starts nothing (Mini.WAIT), and Play again works after it;
  - Stats and tips opens over the stage, is on the screen, and closes by its cross, a tap beside it and the browser's Back.
The question's plate: the ink of every square's name, measured from the pixels, sits on the middle of its plate, across
and up and down (the 64 names in each game on two phones, a sample on the rest), with the Practice tag and without.
The bar: four tabs and More, each a thumb; More opens every tab, a tap goes there, Back closes it; no bar in a game.
Every page with a board: the board whole on the screen, nothing wider than the screen, every target a thumb.
The board's trainer and the Analysis tab: the page stays where it is through an answer, a miss and a move.
The quizzes: both colours on the screen over the bar; a colour's and an opening's page with every target a thumb; a
sitting with the board whole and in one place from its first move to its report card; the card whole on the screen.
The first pages of Mini games and the Sandbox: the three games one under another inside the screen, a game opened
under its curtain, a medal struck on the screen and gone to its place with nothing moving; the Sandbox's band and Play
on the first screen, and a clean game's stamp with the page and the board still.
Over local HTTP, the website's own page with the places as paths."""
import io, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
import webfonts  # noqa: E402
errors = []; OUT = Path(out) / 'mobile'; OUT.mkdir(parents=True, exist_ok=True)
site = Site(docs=True); URL = site.start()
# width, height of the page a browser leaves: small old phones, a phone with the browser's bars showing, tall new ones
PHONES = [(320, 568), (360, 560), (360, 640), (375, 667), (390, 664), (393, 852), (412, 780), (430, 932)]
GAMES = ['find', 'colours', 'follow']
SEED = """(() => { const now = Date.now(); Prog.d.mg = {find: {n: 4, ok: 2, best: 13, row: 7, at: now, r: Array(64).fill(1), w: Array(64).fill(0)}, colours: {n: 2, ok: 1, best: 16, row: 9, at: now, r: Array(64).fill(1), w: Array(64).fill(0)}};
  Prog.save(); Badges.queue = []; ['tab-mini', 'tab-mini-find', 'tab-mini-colours', 'tab-mini-follow', 'tab-mini-learn', 'tab-analysis', 'tab-course'].forEach(k => Coach.mark(k)); Coach.hush(); })()"""
R = "const R = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map(v => Math.round(v * 10) / 10); };"
GEO = "(() => { " + R + """ const q = s => document.querySelector(s), rows = ['#view .upbar', '#view .mnhud', '#mnClock', '#mnb', '#view .mnrail', '#mnAct', '#mnFoot'].map(s => R(q(s))), a = pager();
  return {w: innerWidth, h: innerHeight, y: pageY(), room: a.scrollHeight - a.clientHeight, rows, board: R(q('#mnb')), st: S.mg && S.mg.state, stage: document.documentElement.classList.contains('mnstage'),
    ans: [...document.querySelectorAll('#mnAct .mnans, #mnAct .btn')].map(R), bar: q('nav.tabs').getBoundingClientRect().height > 0 ? 'shown' : 'none', hdr: q('header.top').getBoundingClientRect().height > 0 ? 'shown' : 'none'}; })()"""
SMALL = """(() => { const vis = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && r.bottom > 0 && r.top < innerHeight; };
  const open = document.querySelector('.scrim:not([hidden])');
  const els = [...(open || document).querySelectorAll('button, a[href], [role=tab], summary')].filter(vis).filter(e => !e.closest('svg, .board, .brand') && !e.classList.contains('mninfoback') && !e.classList.contains('navscrim'));
  return els.map(e => [e, e.getBoundingClientRect()]).filter(([e, r]) => r.width < 40 || r.height < 39.5).map(([e, r]) => Math.round(r.width) + 'x' + Math.round(r.height) + ' ' + (e.id || String(e.className).split(' ')[0] || e.tagName)); })()"""
XY = "(i) => { const r = document.getElementById('mnb').getBoundingClientRect(), [x, y] = Mini.sq(i === null ? S.mg.sq : i, S.mg.flip); return [r.left + (x + 50) / 800 * r.width, r.top + (y + 50) / 800 * r.height]; }"
WATCH = "window.__w = []; window.__wi = setInterval(() => { const b = document.getElementById('mnb') || document.querySelector('#view .board'); __w.push([Math.round(pageY() * 10) / 10, b ? Math.round(b.getBoundingClientRect().top * 10) / 10 : -1]); }, 30)"
SEEN = "(() => { clearInterval(window.__wi); const ys = [...new Set(__w.map(x => x[0]))], ts = [...new Set(__w.map(x => x[1]))]; return {ys, ts, n: __w.length}; })()"


def hook(pg, name=''):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def phone(b, w, h, path='mini', fonts=False):
    c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, device_scale_factor=2); c.add_init_script("window.__paths = true")
    if fonts: webfonts.use(c)
    pg = c.new_page(); hook(pg, f'{w}x{h}'); pg.goto(URL + path); pg.wait_for_function("typeof Mini !== 'undefined' && typeof Lab !== 'undefined' && typeof COURSE !== 'undefined'"); pg.wait_for_timeout(500)
    pg.evaluate(SEED); return c, pg


def free(pg):
    pg.wait_for_function("S.mg && !S.mg.hold && performance.now() >= S.mg.lock && performance.now() - S.mg.asked >= Mini.GAP", timeout=6000); pg.wait_for_timeout(40)


def tap(pg, ok=True):
    """answer the question that is up with a finger: right, or wrong"""
    free(pg); g = pg.evaluate('S.mg.id')
    if g == 'find':
        x, y = pg.evaluate(XY, None) if ok else pg.evaluate("(() => { const f = " + XY + "; return f((S.mg.sq + 27) % 64); })()"); pg.touchscreen.tap(x, y)
    else:
        good = pg.evaluate("S.mg.id === 'colours' ? (Mini.dark(S.mg.sq) ? 'd' : 'l') : (Mini.reach(S.mg.pc, S.mg.at).includes(S.mg.tg) ? 'y' : 'n')")
        pg.tap(f".mnans.{good if ok else {'d': 'l', 'l': 'd', 'y': 'n', 'n': 'y'}[good]}")


def inside(r, w, h, eps=0.6): return r is not None and r[0] >= -eps and r[1] >= -eps and r[2] <= w + eps and r[3] <= h + eps


def ink(pg, sel='#mnAsk', part=None, scale=2):
    """where the light ink of a dark plate sits: (its middle's offset from the plate's middle across and down, its width, its height), in CSS pixels"""
    im = Image.open(io.BytesIO(pg.query_selector(sel).screenshot())).convert('L'); w, h = im.size; px = im.load(); xs, ys = [], []
    x0, x1 = (0, w) if part is None else (int(part[0] * scale), int(part[1] * scale)); e = scale       # (not the picture's rim: a plate that starts on half a pixel has a line of the page there)
    for y in range(e, h - e):
        for x in range(max(e, x0), min(w - e, x1)):
            if px[x, y] > 150: xs.append(x); ys.append(y)
    if not xs: return None
    return ((min(xs) + max(xs) + 1) / 2 / scale - w / scale / 2, (min(ys) + max(ys) + 1) / 2 / scale - h / scale / 2, (max(xs) - min(xs) + 1) / scale, (max(ys) - min(ys) + 1) / scale)


def sheet(name, shots):
    ims = [Image.open(p) for p in shots]; w, h = ims[0].size; cols = 6; rows = (len(ims) + cols - 1) // cols
    s = Image.new('RGB', (cols * (w + 12), rows * (h + 12)), 'white')
    for k, im in enumerate(ims): s.paste(im, ((k % cols) * (w + 12), (k // cols) * (h + 12)))
    s.resize((s.width // 2, s.height // 2)).save(OUT / f'{name}.png')


try:
    with sync_playwright() as p:
        b = launch(p)
        # ------------------------------------------------------------------ 1. the stage, every game on every phone
        print('1. a mini game is the screen')
        for w, h in PHONES:
            c, pg = phone(b, w, h); shots = []
            for g in GAMES:
                pg.evaluate(f"Mini.setView('x'); Mini.flipNext = false; Mini.setPiece('a'); Mini.open('{g}')"); pg.wait_for_timeout(450); pg.evaluate("Coach.hush()")
                snap = lambda st: (pg.screenshot(path=str(OUT / f'{w}x{h}_{g}_{st}.png')), shots.append(OUT / f'{w}x{h}_{g}_{st}.png'))
                G0 = pg.evaluate(GEO); snap('armed'); where = f'{w}x{h} {g}'
                assert G0['stage'] and G0['room'] <= 0 and G0['y'] == 0, (where, 'the game is the screen: nothing to scroll', G0['room'], G0['y'])
                assert G0['hdr'] == 'none' and G0['bar'] == 'none', (where, 'no header and no tab bar in a game', G0['hdr'], G0['bar'])
                assert all(inside(r, w, h) for r in G0['rows']), (where, 'every row on the screen', G0['rows'])
                bd = G0['board']; side = bd[2] - bd[0]
                assert abs(side - (bd[3] - bd[1])) <= 0.6 and side % 8 < 0.01 and side >= min(w - 24, 256), (where, 'the board is square, whole pixels a square, and not small', bd)
                assert bd[0] >= 8 and abs(bd[0] - (w - bd[2])) <= 1.01, (where, 'a gutter each side of the board, the same both sides', bd)
                assert side >= w - 28 or h < 600 or (g == 'follow' and h < 700), (where, 'as wide as the screen allows (a gutter each side, whole pixels a square), but for a short phone', bd)
                assert not pg.evaluate(SMALL), (where, 'every target a thumb', pg.evaluate(SMALL))
                for r in G0['ans']: assert r[3] - r[1] >= 52 and r[2] - r[0] >= 120 and r[1] >= h * 0.5, (where, 'answers a thumb high in the lower half', r)
                pg.evaluate(WATCH)
                for _ in range(5): tap(pg)
                pg.wait_for_timeout(250); G1 = pg.evaluate(GEO); snap('run')
                tap(pg, False); pg.wait_for_timeout(260); Gm = pg.evaluate(GEO); snap('miss')
                free(pg); tap(pg); pg.wait_for_timeout(700); Gt = pg.evaluate(GEO); snap('turned')      # (six answered: the board has turned)
                assert g == 'follow' or pg.evaluate("S.mg.flip") is True, (where, 'the board turned after six')
                # the end, with a thumb still tapping where the answers were
                spot = [(Gt['board'][0] + Gt['board'][2]) / 2, (Gt['board'][1] + Gt['board'][3]) / 2] if g == 'find' else [(G0['ans'][1][0] + G0['ans'][1][2]) / 2, (G0['ans'][1][1] + G0['ans'][1][3]) / 2]
                free(pg); pg.evaluate("S.mg.end = performance.now() + 220")
                for _ in range(6): pg.touchscreen.tap(*spot); pg.wait_for_timeout(85)
                st = pg.evaluate("[S.mg.state, S.mg.n > 0, document.getElementById('mnAgain') && document.getElementById('mnAgain').classList.contains('arming')]")
                assert st[0] == 'done' and st[1], (where, 'a thumb tapping on through the end starts nothing', st)
                pg.wait_for_timeout(900); G2 = pg.evaluate(GEO); snap('done'); seen = pg.evaluate(SEEN)
                assert seen['ys'] == [0] and len(seen['ts']) == 1 and seen['n'] > 40, (where, 'the page and the board never moved, from the first tap to after the end', seen)
                assert G0['board'] == G1['board'] == Gm['board'] == Gt['board'] == G2['board'], (where, 'the board in one place: armed, run, miss, turned, done', G0['board'], G1['board'], Gm['board'], Gt['board'], G2['board'])
                assert all(inside(r, w, h) for r in G2['rows']) and G2['room'] <= 0, (where, 'the end is one screen too', G2['rows'])
                assert not pg.evaluate(SMALL), (where, 'the end: every target a thumb', pg.evaluate(SMALL))
                # Stats and tips: opens over the stage, on the screen; its cross, a tap beside it and Back close it
                d0 = pg.evaluate("Nav.depth()"); pg.tap('[data-mninfo]'); pg.wait_for_timeout(420); snap('stats')
                sh = pg.evaluate("(() => { " + R + " const c = document.querySelector('#view .mngame > .ccol'); return {on: Mini.infoOn, r: R(c), d: Nav.depth(), scrolls: c.scrollHeight > c.clientHeight, vis: getComputedStyle(c).visibility, small: " + SMALL + "}; })()")
                assert sh['on'] and sh['vis'] == 'visible' and inside(sh['r'], w, h) and sh['r'][3] >= h - 1 and sh['d'] == d0 + 1 and not sh['small'], (where, 'the sheet is on the screen and a place deeper', sh)
                pg.touchscreen.tap(w / 2, 30); pg.wait_for_timeout(350); assert not pg.evaluate("Mini.infoOn"), (where, 'a tap beside the sheet closes it')
                pg.tap('[data-mninfo]'); pg.wait_for_timeout(350); pg.go_back(); pg.wait_for_timeout(450)
                assert pg.evaluate(f"[Mini.infoOn, S.mini, S.mg.state]") == [False, g, 'done'], (where, 'Back closes the sheet and the game stays')
                pg.tap('[data-mninfo]'); pg.wait_for_timeout(350); pg.tap('.mninfohd .x'); pg.wait_for_timeout(350); assert not pg.evaluate("Mini.infoOn"), (where, 'the cross closes it')
                pg.tap('#mnAgain'); pg.wait_for_timeout(350)
                assert pg.evaluate("S.mg.state") == 'armed' and pg.evaluate(GEO)['board'] == G0['board'], (where, 'Play again: a run ready, the board where it was')
                pg.evaluate("Mini.leave()"); pg.wait_for_timeout(250)
            assert pg.evaluate("document.documentElement.classList.contains('mnstage')") is False and pg.evaluate(GEO)['bar'] != 'none', (w, h, 'the tab\'s page is a page again, with the bar')
            sheet(f'sheet_{w}x{h}', shots); c.close(); print(f'   {w}x{h}: three games, five states each, a board {int(side)} wide')

        # ------------------------------------------------------------------ 2. the plate's ink
        print('2. the question sits on the middle of its plate')
        # (in the font a system falls back on, and again in the app's own when a copy of it is at hand: FONTS_DIR)
        for w, h, web in [(w, h, False) for w, h in PHONES + [(1280, 800)]] + ([(320, 568, True), (390, 664, True), (1280, 800, True)] if webfonts.have() else []):
            if w > 640:
                c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2); c.add_init_script("window.__paths = true"); webfonts.use(c) if web else None; pg = c.new_page(); hook(pg, 'desk'); pg.goto(URL + 'mini'); pg.wait_for_function("typeof Mini !== 'undefined' && typeof COURSE !== 'undefined'"); pg.wait_for_timeout(400); pg.evaluate(SEED)
            else: c, pg = phone(b, w, h, fonts=web)
            if web: pg.wait_for_function("document.fonts.check('700 48px \"Barlow Condensed\"')", timeout=8000); pg.wait_for_timeout(200)
            names = range(64) if (w, h) in ((320, 568), (390, 664), (1280, 800)) else [0, 6, 9, 30, 38, 53, 57, 63]
            for g in GAMES:
                pg.evaluate(f"Mini.setView('w'); Mini.setPiece('a'); Mini.open('{g}')"); pg.wait_for_timeout(350); pg.evaluate("document.fonts.ready")
                pg.add_style_tag(content='.mnask b.pop{animation:none!important} .mnask{box-shadow:none!important;border-radius:0!important} .mnprt,.mnx2{visibility:hidden!important}')
                worst = [0, 0, '']; tops = {}
                for i in names:
                    pg.evaluate(f"S.mg.{'tg' if g == 'follow' else 'sq'} = {i}; document.getElementById('mnAsk').innerHTML = Mini.askHTML(S.mg); Mini.cap()")
                    nm = pg.evaluate(f"Mini.name({i})")
                    br = pg.evaluate("(() => { const a = document.getElementById('mnAsk').getBoundingClientRect(), b = document.querySelector('#mnAsk b').getBoundingClientRect(); return [b.left - a.left - 3, b.right - a.left + 3]; })()")
                    dx, dy, iw, ih = ink(pg, part=br)
                    if g != 'follow':
                        whole = ink(pg); assert abs(whole[0]) <= 1.0, (w, g, nm, 'the name stands in the middle of the plate, across', whole)
                        if abs(whole[0]) > worst[0]: worst = [abs(whole[0]), worst[1], nm]
                    else:
                        grp = ink(pg); assert abs(grp[0]) <= 1.5, (w, g, nm, 'the piece, the arrow and the name are in the middle together', grp)
                    # up and down: the number's band (every name but g's has no ink under the line the letters stand on)
                    if nm[0] != 'g':
                        assert abs(dy) <= 1.0, (w, g, nm, 'the name stands in the middle of the plate, up and down', dy, ih)
                        worst[1] = max(worst[1], abs(dy))
                    tops[nm] = dy - ih / 2
                # (a g hangs under the line the others stand on: its name starts as high as the a's with the same number)
                assert all(abs(v - tops['a' + n[1]]) <= 0.6 for n, v in tops.items() if n[0] == 'g' and 'a' + n[1] in tops), (w, g, 'a name with a tail under the line starts as high as the others', tops)
                pg.evaluate("Mini.leave()"); pg.wait_for_timeout(150)
            c.close(); print(f'   {w}x{h}{" in the app\'s own font" if web else ""}: {len(list(names))} names a game')

        # ------------------------------------------------------------------ 3. the bar and More
        print('3. four tabs and More')
        for w, h in [(320, 568), (390, 664), (430, 932)]:
            c, pg = phone(b, w, h, 'home'); pg.evaluate("Coach.hush()")
            bar = pg.evaluate("(() => { " + R + " return [...document.querySelectorAll('nav.tabs > button')].filter(e => e.offsetParent).map(e => [e.dataset.view || 'more', R(e), e.querySelector('.tl').scrollWidth <= e.querySelector('.tl').clientWidth + 1]); })()")
            assert [x[0] for x in bar] == ['course', 'sandbox', 'drill', 'mini', 'more'], (w, 'the bar: Home, Sandbox, Train, Minis, More', bar)
            assert all(r[2] - r[0] >= 56 and r[3] - r[1] >= 46 and fits for _, r, fits in bar), (w, 'each a thumb, its name whole', bar)
            pg.tap('#moreBtn'); pg.wait_for_timeout(350); pg.screenshot(path=str(OUT / f'{w}x{h}_more.png'))
            menu = pg.evaluate("(() => { " + R + " return {on: More.on, d: Nav.depth(), tabs: [...document.querySelectorAll('nav.tabs.open > button[role=tab]')].filter(e => e.offsetParent).map(e => [e.dataset.view, R(e), e.innerText.trim().replace(/\\s+/g, ' ')]), nav: R(document.querySelector('nav.tabs'))}; })()")
            assert menu['on'] and menu['d'] == 1 and [t[0] for t in menu['tabs']] == ['course', 'sandbox', 'endings', 'drill', 'quizzes', 'mini', 'games', 'analysis', 'social', 'shop'], (w, 'More opens every tab', menu)
            assert all(r[2] - r[0] >= 80 and r[3] - r[1] >= 64 for _, r, _ in menu['tabs']) and inside(menu['nav'], w, h) and 'Mini games' in [t[2] for t in menu['tabs']] and 'Your games' in [t[2] for t in menu['tabs']], (w, 'each tab a big target with its whole name', menu)
            pg.go_back(); pg.wait_for_timeout(400); assert pg.evaluate("[More.on, S.view]") == [False, 'course'], (w, 'Back closes the menu')
            pg.tap('#moreBtn'); pg.wait_for_timeout(300); pg.tap('nav.tabs [data-view="games"]'); pg.wait_for_timeout(500)
            assert pg.evaluate("[More.on, S.view, document.getElementById('moreBtn').classList.contains('cur'), document.getElementById('moreBtn').innerText.trim()]") == [False, 'games', True, 'More'], (w, 'a tap goes there, closes the menu and lights More')
            pg.tap('#moreBtn'); pg.wait_for_timeout(300); pg.tap('#navScrim', position={'x': w / 2, 'y': 40}); pg.wait_for_timeout(300); assert not pg.evaluate("More.on"), (w, 'a tap beside the menu closes it')
            pg.tap('nav.tabs [data-view="mini"]'); pg.wait_for_timeout(400); assert pg.evaluate("[S.view, document.getElementById('moreBtn').classList.contains('cur')]") == ['mini', False]
            c.close()
        print('   Home, Sandbox, Train, Minis, More; ten tabs in the menu')

        # ------------------------------------------------------------------ 4. every page with a board
        print('4. every board whole on the screen')
        PLACES = [("useSide('w'); openLine('fried-liver', 4)", 'a lesson'), ("openUnit(COURSE[0].id)", 'a unit'), ("go('sandbox')", 'the sandbox'), ("go('sandbox'); document.getElementById('sbGo').click()", 'a practice game'),
                  ("go('endings')", 'the endings'), ("exploreFrom(START_FEN, {})", 'the board with the engine'), ("go('analysis')", 'the Analysis tab'), ("S.drill = S.drillState = null; S.tr = null; go('drill')", 'Train'),
                  ("Mini.open('learn')", 'the board\'s trainer'), ("Mini.open('learn'); Squares.begin('count'); Squares.start()", 'a drill of the trainer'), ("go('mini')", 'the mini games'), ("S.gseg = 'open'; go('games')", 'your openings'),
                  ("S.drill = S.drillState = null; S.tac = null; Train.openChapter('w', BOOKS.w.chapters[0].id)", 'an opening\'s tree in Train'), ("S.drill = S.drillState = null; S.tr = null; S.tac = {pg: 'home'}; go('drill')", 'Tactics'), ("S.drill = S.drillState = null; S.tr = null; S.tac = {pg: 'gift'}; go('drill')", 'the Greek gift'),
                  ("S.tac = {pg: 'home'}; go('drill'); Tac.start({mode: 'set', title: 'Tactics', ids: Tac.pick(Tac.pool())})", 'a tactic'), ("S.tac = {pg: 'home'}; go('drill'); Tac.blitz()", 'the blitz')]
        BOARDS = "(() => { " + R + " const a = pager(); return {boards: [...document.querySelectorAll('#view .board')].filter(e => e.offsetParent && e.getBoundingClientRect().width >= 200).map(R), wide: Math.max(document.documentElement.scrollWidth, a.scrollWidth), small: " + SMALL + "}; })()"
        for w, h in [(320, 568), (360, 640), (390, 664), (430, 932)]:
            c, pg = phone(b, w, h, 'home')
            for js, name in PLACES:
                pg.keyboard.press('Escape'); pg.evaluate(f"(() => {{ Mini.drop(); {js} }})()"); pg.wait_for_timeout(450); pg.evaluate("Coach.hush(); document.querySelectorAll('#lvup,.lvfloat').forEach(e => e.remove())")
                r = pg.evaluate(BOARDS)
                assert r['wide'] <= w and not r['small'], (w, name, 'nothing wider than the screen, every target a thumb', r['wide'], r['small'])
                for bd in r['boards']: assert bd[0] >= -0.6 and bd[2] <= w + 0.6 and abs((bd[2] - bd[0]) - (bd[3] - bd[1])) <= 1, (w, name, 'the board whole on the screen, and square', bd)
                assert r['boards'] or name in ('the sandbox', 'Train', 'the mini games', 'your openings', 'the endings', 'Tactics', 'the Greek gift'), (w, name, 'a board')
            c.close()
        print('   seventeen places on four phones')

        # ------------------------------------------------------------------ 5. the trainer and the Analysis tab stay where they are
        print('5. the page stays where it is')
        for w, h in [(360, 640), (390, 664)]:
            c, pg = phone(b, w, h)
            pg.evaluate("Mini.open('learn'); Squares.begin('count'); Squares.start()"); pg.wait_for_timeout(400); pg.evaluate("Coach.hush()")
            bd0 = pg.evaluate("(() => { " + R + " return R(document.getElementById('mnb')); })()"); assert bd0[0] >= 8 and bd0[2] <= w - 8 and inside(bd0, w, h), (w, 'the trainer\'s board: whole, a gutter each side', bd0)
            pg.evaluate(WATCH)
            for ok in (True, True, False):
                pg.wait_for_function("S.ml && S.ml.ph === 'ask' && !S.ml.shown && performance.now() >= S.ml.lock && performance.now() - S.ml.asked >= Mini.GAP", timeout=5000)
                d = pg.evaluate("Mini.dark(S.ml.q.sq)"); pg.tap(f".mnans.{('d' if d else 'l') if ok else ('l' if d else 'd')}"); pg.wait_for_timeout(420)
            assert pg.evaluate("S.ml.ph") == 'miss'; nx = pg.evaluate("(() => { " + R + " return R(document.getElementById('lrnNext')); })()"); assert inside(nx, w, h), (w, 'Next is on the screen at a miss', nx)
            pg.tap('#lrnNext'); pg.wait_for_timeout(300); seen = pg.evaluate(SEEN)
            assert seen['ys'] == [0] and len(seen['ts']) == 1, (w, 'the trainer: answers, a miss and Next, and the page never moved', seen)
            pg.evaluate("Mini.drop(); go('analysis')"); pg.wait_for_timeout(500); pg.evaluate("Coach.hush(); " + WATCH)
            rows = pg.evaluate("(() => { " + R + " return [...document.querySelectorAll('.labrow')].filter(e => e.offsetParent).slice(0, 8).map(R); })()"); assert rows and all(r[3] - r[1] >= 44 and r[2] <= w + 0.6 for r in rows), (w, 'the Analysis tab\'s rows: a thumb high, on the screen', rows)
            pg.evaluate("exPush('e2e4', true)"); pg.wait_for_timeout(250); pg.evaluate("exPush('c7c5', true)"); pg.wait_for_timeout(250); pg.evaluate("exStep(-1)"); pg.wait_for_timeout(250); seen = pg.evaluate(SEEN)
            assert seen['ys'] == [0] and len(seen['ts']) == 1, (w, 'the Analysis tab: moves and a step back, and the board never moved', seen)
            c.close()
        print('   the trainer and the Analysis tab on two phones')

        # ------------------------------------------------------------------ 6. the quizzes: the catalogue, a sitting, the report card
        print('6. the quizzes')
        for w, h in [(320, 568), (360, 640), (390, 664), (430, 932)]:
            c, pg = phone(b, w, h, 'quizzes'); pg.evaluate("Coach.mark('tab-quizzes'); Coach.hush()"); pg.wait_for_timeout(400)
            d = pg.evaluate("(() => { " + R + """ const at = (x, y) => ((document.elementFromPoint(x, y) || document.body).closest('.qzside') || {className: ''}).className.split(' ').pop(), r = R(document.querySelector('.qzduel'));
              return {duel: r, bar: document.querySelector('nav.tabs').getBoundingClientRect().top, top: at((r[0] + r[2]) / 2, r[1] + (r[3] - r[1]) * .2), bottom: at((r[0] + r[2]) / 2, r[1] + (r[3] - r[1]) * .8), wide: pager().scrollWidth <= innerWidth + 1, y: pageY(),
                words: [...document.querySelectorAll('.qzsidetx > b')].map(R), boards: [...document.querySelectorAll('.qzstage')].map(e => e.getBoundingClientRect().width)}; })()""")
            assert d['top'] == 'w' and d['bottom'] == 'b' and d['wide'] and d['y'] == 0, (w, 'pick a side: White over Black, nothing wider than the screen', d)
            assert d['duel'][0] >= 8 and d['duel'][2] <= w - 8 and d['duel'][3] <= d['bar'] + 0.6, (w, 'both colours on the screen, over the bar, with nothing to scroll to', d)
            assert all(r[0] >= d['duel'][0] and r[2] <= d['duel'][2] for r in d['words']) and all(x >= 100 for x in d['boards']), (w, d)
            shots = [pg.screenshot()]
            pg.touchscreen.tap((d['duel'][0] + d['duel'][2]) / 2, d['duel'][1] + (d['duel'][3] - d['duel'][1]) * .2); pg.wait_for_selector('.qzgrid'); pg.wait_for_timeout(500)
            small = pg.evaluate(SMALL); assert not small and pg.evaluate("pager().scrollWidth <= innerWidth + 1 && SIDE === 'w'"), (w, 'a colour\'s page', small); shots.append(pg.screenshot())
            pg.tap('.qzop'); pg.wait_for_selector('.qztiles'); pg.wait_for_timeout(350)
            small = pg.evaluate(SMALL); assert not small and pg.evaluate("pager().scrollWidth <= innerWidth + 1"), (w, 'an opening\'s page', small); shots.append(pg.screenshot())
            # a sitting of three lines, one of them with a slip: the board whole on the screen and in one place from the first move to the card
            pg.evaluate("(() => { const q = Qz.cat('w').ops.find(o => o.id === S.qz.ch).vars.flatMap(v => v.quizzes).find(x => x.ids.length >= 6), f = Qz.find(q.key); Qz.begin({key: q.key, s: 'w', ch: S.qz.ch, kind: 'quiz', name: f.name, sub: f.sub, ids: f.ids.slice(0, 3)}); })()")
            pg.wait_for_function("S.qzs && S.drill && S.drill.qz && !S.drill.busy && !S.drill.intro"); pg.wait_for_timeout(200)
            g = pg.evaluate("(() => { " + R + " return {board: R(document.getElementById('db')), up: R(document.querySelector('.upbar .btn.up')), hdr: getComputedStyle(document.querySelector('header.top')).display, y: pageY(), wide: pager().scrollWidth <= innerWidth + 1}; })()")
            assert inside(g['board'], w, h) and g['hdr'] == 'none' and g['up'][3] - g['up'][1] >= 44 and g['y'] == 0 and g['wide'], (w, 'a sitting: the way out and the whole board on the screen', g)
            pg.evaluate(WATCH); k = 0; slipped = False
            while pg.evaluate("!!S.qzs"):
                st = pg.evaluate("(() => { const D = S.drill; return !D || !D.qz ? 'gone' : D.qzEnd ? 'end' : (D.busy || D.intro || D.pv !== undefined) ? 'wait' : 'go'; })()")
                if st == 'go':
                    if pg.evaluate("S.qzs.k") == 1 and not slipped:
                        bad = pg.evaluate("(() => { const ex = expectedMove()[0]; return legalFor().find(u => u !== ex && u.slice(0, 2) !== ex.slice(0, 2)); })()"); pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); slipped = True; pg.wait_for_timeout(350)
                        if len(shots) == 3: shots.append(pg.screenshot())
                    u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(110)
                else: pg.wait_for_timeout(60)
                k += 1; assert k < 900
            seen = pg.evaluate(SEEN); tops = [t for t in seen['ts'] if t != -1]      # (-1: a sample taken once the sitting was over and the catalogue, which has no board, was back under the card)
            assert seen['ys'] == [0] and len(tops) == 1, (w, 'three lines, a slip and its reasons, and the board never moved', seen)
            pg.wait_for_function("document.getElementById('qzcard') && document.getElementById('qzcard').classList.contains('graded')", timeout=8000)
            pg.evaluate("document.getElementById('qzPaper').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true}))"); pg.wait_for_timeout(1700)
            cd = pg.evaluate("(() => { " + R + " return {paper: R(document.getElementById('qzPaper')), btns: [...document.querySelectorAll('.qzacts .btn')].map(R), stamp: R(document.getElementById('qzStamp')), sum: R(document.querySelector('.qzsum')), acts: R(document.querySelector('.qzacts')), rows: document.querySelectorAll('#qzRows li').length}; })()")
            assert cd['paper'][0] >= 0 and cd['paper'][2] <= w and cd['paper'][1] >= 0 and cd['paper'][3] <= h, (w, 'the report card is on the screen whole', cd)
            assert all(inside(r, w, h) and r[3] - r[1] >= 44 for r in cd['btns']) and cd['rows'] == 3, (w, 'its buttons are a thumb and on the screen', cd)
            assert cd['stamp'][3] <= cd['acts'][1] + 12 and cd['stamp'][2] <= w + 0.6 and cd['stamp'][2] - cd['stamp'][0] >= 90, (w, 'the grade stands clear of the buttons', cd)
            shots.append(pg.screenshot()); pg.tap('#qzGo'); pg.wait_for_function("!document.getElementById('qzcard') && !document.querySelector('.qzfly')", timeout=4000)
            assert pg.evaluate("!!document.querySelector('.qzq.fresh') && pager().scrollWidth <= innerWidth + 1"), (w, 'back in the catalogue with the grade on its tile')
            shots.append(pg.screenshot()); sheet(f'quiz_{w}x{h}', [io.BytesIO(x) for x in shots]); c.close()
        print('   pick a side, a colour, an opening, a sitting and its report card on four phones')

        # ------------------------------------------------------------------ 7. the first pages of Mini games and the Sandbox
        print('7. the first pages of Mini games and the Sandbox')
        SBGO = "(() => { const D = S.drill; if (!D || D.kind !== 'sb') return 'none'; if (D.state === 'done') return 'done'; if (D.busy || D.intro || D.pv !== undefined || !myTurnAt(D.node)) return 'wait'; const u = N[sbMyKids(sbAt(D))[0]].u; tryMove(u.slice(0, 2), u.slice(2, 4)); return 'go'; })()"
        for w, h in [(320, 568), (360, 640), (390, 664), (430, 932)]:
            c, pg = phone(b, w, h, 'mini'); pg.evaluate("Prog.d.mg = {}; Prog.save(); Coach.mark('tab-sandbox'); S.mini = null; go('mini'); Coach.hush()"); pg.wait_for_timeout(500)
            d = pg.evaluate("(() => { " + R + """ const cs = [...document.querySelectorAll('.mnfront .mncard')];
              return {ids: cs.map(c => c.dataset.mini), cards: cs.map(R), names: cs.map(c => R(c.querySelector('.mnname'))), pics: cs.map(c => R(c.querySelector('.mnpic'))),
                learn: R(document.querySelector('.mnlearn')), wide: pager().scrollWidth <= innerWidth + 1, demo: !!Mini.Demo.t, bar: document.querySelector('nav.tabs').getBoundingClientRect().top}; })()""")
            assert d['ids'] == GAMES and d['wide'] and d['demo'], (w, 'the three games, nothing wider than the screen, their boards playing', d)
            assert all(r[0] >= -.6 and r[2] <= w + .6 for r in d['cards'] + d['names'] + d['pics']), (w, 'every game inside the screen from side to side', d)
            assert all(a[3] <= z[1] + 20 for a, z in zip(d['cards'], d['cards'][1:])) and d['learn'][1] >= d['cards'][-1][3] - .6, (w, 'one under another (a slant\'s height shared), the trainer after them', d)
            assert d['cards'][0][3] <= d['bar'] + .6 and all(r[3] - r[1] >= 100 for r in d['cards']), (w, 'the first game whole on the first screen; a band is the button, a thumb and more', d)
            small = pg.evaluate(SMALL); assert not small, (w, 'mini games', small); shots = [pg.screenshot()]
            # a tap on a game: there at once under its curtain; a run to its first medal, struck on the board and gone to its place, nothing moving
            pg.tap('.mnfront .mncard.g-colours'); cur = pg.evaluate("[S.mini, document.documentElement.classList.contains('mnstage'), document.querySelectorAll('.mncurtain.g-colours').length]")
            assert cur == ['colours', True, 1], (w, cur); pg.wait_for_timeout(900); assert pg.evaluate("document.querySelectorAll('.mncurtain').length") == 0, (w, 'the curtain is gone')
            first = pg.evaluate("BADGES.filter(x => x.mini === 'colours').map(x => x.at)")[0]; g0 = pg.evaluate(GEO)
            for _ in range(first): tap(pg)
            free(pg); pg.evaluate("S.mg.end = performance.now() + 60"); pg.wait_for_function("S.mg && S.mg.state === 'done'", timeout=5000); pg.wait_for_timeout(140)
            m = pg.evaluate("(() => { " + R + " const e = document.querySelector('#mnfx .mnstrike'); return {medal: S.mg.medal, strike: R(e), pending: [...document.querySelectorAll('#view .mnmeds i.pending')].map(R)}; })()")
            assert m['medal'] == first and inside(m['strike'], w, h) and any(inside(r, w, h) for r in m['pending']), (w, 'the medal struck on the screen, its place waiting on the screen', m)
            shots.append(pg.screenshot()); pg.wait_for_timeout(2100); g1 = pg.evaluate(GEO)
            fr = pg.evaluate("(() => { " + R + " return [...document.querySelectorAll('#view .mnmeds i.fresh')].map(R); })()")
            assert pg.evaluate("document.querySelectorAll('.mnstrike').length") == 0 and any(inside(r, w, h) for r in fr), (w, 'it went to its place, lit on the screen', fr)
            assert g1['board'] == g0['board'] and g1['y'] == g0['y'] == 0, (w, 'the board never moved', g0['board'], g1['board']); shots.append(pg.screenshot())
            # the Sandbox: the band and Play on the first screen; Play, a clean game and its stamp with the page and the board still
            pg.evaluate("S.mini = null; S.mg = null; go('sandbox'); Coach.hush()"); pg.wait_for_timeout(500)
            s = pg.evaluate("(() => { " + R + """ const bd = document.querySelector('#sbside .sbband'); return {band: R(bd), tx: R(bd && bd.querySelector('.sbftx')), stage: R(bd && bd.querySelector('.sbstage')), go: R(document.getElementById('sbGo')),
              bar: document.querySelector('nav.tabs').getBoundingClientRect().top, wide: pager().scrollWidth <= innerWidth + 1, live: !!SbLive.t, y: pageY()}; })()""")
            assert s['band'] and s['band'][0] >= 0 and s['band'][2] <= w + .6 and s['band'][1] >= 0 and s['band'][3] <= s['bar'] and s['wide'] and s['live'] and s['y'] == 0, (w, 'the band on the first screen', s)
            assert s['tx'][2] <= s['stage'][0] + .6 and s['tx'][0] >= s['band'][0] and s['tx'][1] >= s['band'][1] - .6 and s['tx'][3] <= s['band'][3] + .6, (w, 'its words beside its board, inside the band', s)
            assert s['go'][3] <= s['bar'] + .6 and s['go'][3] - s['go'][1] >= 44, (w, 'Play over the bar', s)
            small = pg.evaluate(SMALL); assert not small, (w, 'the Sandbox', small); shots.append(pg.screenshot())
            pg.tap('#sbGo'); pg.wait_for_function("S.drill && S.drill.kind === 'sb'"); pg.wait_for_timeout(800); assert pg.evaluate("document.querySelectorAll('.sbland').length") == 0, (w, 'the landing is over')
            pg.wait_for_function("S.drill && !S.drill.busy && !S.drill.intro && S.drill.pv === undefined", timeout=9000); pg.evaluate(WATCH); k = 0
            while pg.evaluate(SBGO) != 'done':
                pg.wait_for_timeout(60); k += 1; assert k < 900
            pg.wait_for_timeout(140); st = pg.evaluate("(() => { " + R + " return R(document.querySelector('.sbstamp')); })()"); assert st and st[0] >= -.6 and st[2] <= w + .6 and st[1] >= 0 and st[3] <= h, (w, 'a clean game: its stamp on the screen', st)
            shots.append(pg.screenshot()); pg.wait_for_timeout(2100); seen = pg.evaluate(SEEN)
            assert pg.evaluate("document.querySelectorAll('.sbstamp').length") == 0 and len(seen['ys']) == 1 and len(seen['ts']) == 1, (w, 'the stamp came and went; the page and the board stood still from the first move', seen)
            shots.append(pg.screenshot()); sheet(f'entry_{w}x{h}', [io.BytesIO(x) for x in shots]); c.close()
        print('   the games\' stage, a medal, the Sandbox\'s band, Play and a clean game\'s stamp on four phones')
        b.close()
    assert not errors, errors
    print('OK: the phone audit')
except Exception as e:
    print('FAILED', repr(e)[:1800]); sys.exit(1)
finally:
    site.stop()
