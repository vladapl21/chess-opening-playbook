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
            assert menu['on'] and menu['d'] == 1 and [t[0] for t in menu['tabs']] == ['course', 'sandbox', 'endings', 'drill', 'mini', 'games', 'analysis', 'social', 'shop'], (w, 'More opens every tab', menu)
            assert all(r[2] - r[0] >= 80 and r[3] - r[1] >= 64 for _, r, _ in menu['tabs']) and inside(menu['nav'], w, h) and 'Mini games' in [t[2] for t in menu['tabs']] and 'Your games' in [t[2] for t in menu['tabs']], (w, 'each tab a big target with its whole name', menu)
            pg.go_back(); pg.wait_for_timeout(400); assert pg.evaluate("[More.on, S.view]") == [False, 'course'], (w, 'Back closes the menu')
            pg.tap('#moreBtn'); pg.wait_for_timeout(300); pg.tap('nav.tabs [data-view="games"]'); pg.wait_for_timeout(500)
            assert pg.evaluate("[More.on, S.view, document.getElementById('moreBtn').classList.contains('cur'), document.getElementById('moreBtn').innerText.trim()]") == [False, 'games', True, 'More'], (w, 'a tap goes there, closes the menu and lights More')
            pg.tap('#moreBtn'); pg.wait_for_timeout(300); pg.tap('#navScrim', position={'x': w / 2, 'y': 40}); pg.wait_for_timeout(300); assert not pg.evaluate("More.on"), (w, 'a tap beside the menu closes it')
            pg.tap('nav.tabs [data-view="mini"]'); pg.wait_for_timeout(400); assert pg.evaluate("[S.view, document.getElementById('moreBtn').classList.contains('cur')]") == ['mini', False]
            c.close()
        print('   Home, Sandbox, Train, Minis, More; nine tabs in the menu')

        # ------------------------------------------------------------------ 4. every page with a board
        print('4. every board whole on the screen')
        PLACES = [("useSide('w'); openLine('fried-liver', 4)", 'a lesson'), ("openUnit(COURSE[0].id)", 'a unit'), ("go('sandbox')", 'the sandbox'), ("go('sandbox'); document.getElementById('sbGo').click()", 'a practice game'),
                  ("go('endings')", 'the endings'), ("exploreFrom(START_FEN, {})", 'the board with the engine'), ("go('analysis')", 'the Analysis tab'), ("S.drill = S.drillState = null; S.tr = null; go('drill')", 'Train'),
                  ("Mini.open('learn')", 'the board\'s trainer'), ("Mini.open('learn'); Squares.begin('count'); Squares.start()", 'a drill of the trainer'), ("go('mini')", 'the mini games'), ("S.gseg = 'open'; go('games')", 'your openings')]
        BOARDS = "(() => { " + R + " const a = pager(); return {boards: [...document.querySelectorAll('#view .board')].filter(e => e.offsetParent && e.getBoundingClientRect().width >= 200).map(R), wide: Math.max(document.documentElement.scrollWidth, a.scrollWidth), small: " + SMALL + "}; })()"
        for w, h in [(320, 568), (360, 640), (390, 664), (430, 932)]:
            c, pg = phone(b, w, h, 'home')
            for js, name in PLACES:
                pg.keyboard.press('Escape'); pg.evaluate(f"(() => {{ Mini.drop(); {js} }})()"); pg.wait_for_timeout(450); pg.evaluate("Coach.hush(); document.querySelectorAll('#lvup,.lvfloat').forEach(e => e.remove())")
                r = pg.evaluate(BOARDS)
                assert r['wide'] <= w and not r['small'], (w, name, 'nothing wider than the screen, every target a thumb', r['wide'], r['small'])
                for bd in r['boards']: assert bd[0] >= -0.6 and bd[2] <= w + 0.6 and abs((bd[2] - bd[0]) - (bd[3] - bd[1])) <= 1, (w, name, 'the board whole on the screen, and square', bd)
                assert r['boards'] or name in ('the sandbox', 'Train', 'the mini games', 'your openings', 'the endings'), (w, name, 'a board')
            c.close()
        print('   twelve places on four phones')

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
        b.close()
    assert not errors, errors
    print('OK: the phone audit')
except Exception as e:
    print('FAILED', repr(e)[:1800]); sys.exit(1)
finally:
    site.stop()
