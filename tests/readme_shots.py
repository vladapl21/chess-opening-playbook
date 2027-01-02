"""Regenerate the README images in docs/img/ from docs/index.html.

    python3 tests/readme_shots.py

Needs Playwright and Pillow. The page loads its fonts from Google Fonts; on a machine without internet
access, point FONTS_DIR at the `ofl` folder of a google/fonts checkout (barlow and barlowcondensed are
enough) and the fonts are served from disk instead.
"""
import json, io, os, sys
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import ROOT, URL, launch  # noqa: E402
from serve import Site  # noqa: E402

IMG = ROOT / 'docs' / 'img'; IMG.mkdir(exist_ok=True)
FONTS_DIR = os.environ.get('FONTS_DIR')
FONT_FILES = {'Barlow-Regular.ttf': ('barlow', 'Barlow-Regular.ttf'), 'Barlow-Medium.ttf': ('barlow', 'Barlow-Medium.ttf'), 'Barlow-SemiBold.ttf': ('barlow', 'Barlow-SemiBold.ttf'), 'Barlow-Bold.ttf': ('barlow', 'Barlow-Bold.ttf'), 'Barlow-Italic.ttf': ('barlow', 'Barlow-Italic.ttf'), 'BarlowCondensed-Medium.ttf': ('barlowcondensed', 'BarlowCondensed-Medium.ttf'), 'BarlowCondensed-SemiBold.ttf': ('barlowcondensed', 'BarlowCondensed-SemiBold.ttf'), 'BarlowCondensed-Bold.ttf': ('barlowcondensed', 'BarlowCondensed-Bold.ttf'), 'BarlowCondensed-SemiBoldItalic.ttf': ('barlowcondensed', 'BarlowCondensed-SemiBoldItalic.ttf'), 'BarlowCondensed-BoldItalic.ttf': ('barlowcondensed', 'BarlowCondensed-BoldItalic.ttf')}
FONT_CSS = '''@font-face{font-family:"Barlow";font-style:normal;font-weight:400;src:url(https://fonts.gstatic.com/local/Barlow-Regular.ttf) format("truetype")}
@font-face{font-family:"Barlow";font-style:normal;font-weight:500;src:url(https://fonts.gstatic.com/local/Barlow-Medium.ttf) format("truetype")}
@font-face{font-family:"Barlow";font-style:normal;font-weight:600;src:url(https://fonts.gstatic.com/local/Barlow-SemiBold.ttf) format("truetype")}
@font-face{font-family:"Barlow";font-style:normal;font-weight:700;src:url(https://fonts.gstatic.com/local/Barlow-Bold.ttf) format("truetype")}
@font-face{font-family:"Barlow";font-style:italic;font-weight:400;src:url(https://fonts.gstatic.com/local/Barlow-Italic.ttf) format("truetype")}
@font-face{font-family:"Barlow Condensed";font-style:normal;font-weight:500;src:url(https://fonts.gstatic.com/local/BarlowCondensed-Medium.ttf) format("truetype")}
@font-face{font-family:"Barlow Condensed";font-style:normal;font-weight:600;src:url(https://fonts.gstatic.com/local/BarlowCondensed-SemiBold.ttf) format("truetype")}
@font-face{font-family:"Barlow Condensed";font-style:normal;font-weight:700;src:url(https://fonts.gstatic.com/local/BarlowCondensed-Bold.ttf) format("truetype")}
@font-face{font-family:"Barlow Condensed";font-style:italic;font-weight:600;src:url(https://fonts.gstatic.com/local/BarlowCondensed-SemiBoldItalic.ttf) format("truetype")}
@font-face{font-family:"Barlow Condensed";font-style:italic;font-weight:700;src:url(https://fonts.gstatic.com/local/BarlowCondensed-BoldItalic.ttf) format("truetype")}'''


def local_fonts(ctx):
    if not FONTS_DIR: return
    def font(route):
        folder, name = FONT_FILES[route.request.url.rsplit('/', 1)[1]]
        route.fulfill(status=200, content_type='font/ttf', body=(Path(FONTS_DIR) / folder / name).read_bytes())
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=FONT_CSS))
    ctx.route('https://fonts.gstatic.com/local/*', font)


# Train's page with something to suggest: a slip in three Two Knights lines (the move after the knight comes out),
# some of White's lines due (as tests/e2e_train.py seeds it)
TRAIN_SEED = """(() => { const now = Date.now(), D = 864e5;
  const two = withBook('w', () => Object.values(LINES).filter(l => /knight/i.test(l.lesson) && DRILLABLE.includes(l.id)).slice(0, 3).map(l => l.id));
  withBook('w', () => { for (const id of two){ const l = LINES[id], i = l.n.findIndex((x, k) => k > 6 && N[x].w === 1); Prog.d.lines[id] = {box: 0, seen: 3, clean: 1, last: now - D, sl: {[i]: 2}, due: now - 1, v: VER[id] || 1}; } });
  BOOKS.w.drillable.slice(52, 58).forEach(id => Prog.d.lines[id] = Object.assign({}, Prog.d.lines[id] || {box: 1, seen: 1, clean: 1, v: VER[id] || 1}, {last: now - 2 * D, due: now - 1}));
  Prog.save(); Badges.queue = []; return two; })()"""

ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))     # ONLY=endings.png,endings-show.png writes just those


def save(png, name, width=1600, crop=None):
    if ONLY and name not in ONLY: return
    im = Image.open(io.BytesIO(png)).convert('RGB')
    if crop: im = im.crop((max(0, crop[0]), max(0, crop[1]), min(im.width, crop[2]), min(im.height, crop[3])))      # (never past the picture: a panel that scrolls inside itself is taller than the page)
    if width and im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(IMG / name, optimize=True)
    print(f'{name:16s} {im.size[0]}x{im.size[1]}  {os.path.getsize(IMG / name) // 1024} KB')


def settle(pg, ms=300):
    pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(ms)
    pg.evaluate('document.activeElement && document.activeElement.blur()')
    vp = pg.viewport_size; pg.mouse.move(vp['width'] - 1, vp['height'] - 1); pg.wait_for_timeout(150)


def xy(pg, sq):
    box = pg.locator('#db svg').bounding_box(); f = 'abcdefgh'.index(sq[0]); r = int(sq[1]) - 1
    if pg.evaluate('FLIP'): f, r = 7 - f, 7 - r
    return box['x'] + (f + .5) * box['width'] / 8, box['y'] + (7 - r + .5) * box['height'] / 8


def tap(pg, uci):
    x, y = xy(pg, uci[:2]); pg.mouse.click(x, y); pg.wait_for_timeout(100)
    x, y = xy(pg, uci[2:4]); pg.mouse.click(x, y)


def months_of_games():
    """The house account's games (data/games) re-dated into this month and the two before, as chess.com serves them."""
    import re, random, datetime
    G = ['[Event ' + g for g in (ROOT / 'data/games/aqua_alpaca.pgn').read_text().split('[Event ')[1:]]
    t = datetime.datetime.now(datetime.timezone.utc); rnd = random.Random(4)
    ym = [((t.year * 12 + t.month - 1 - n) // 12, (t.year * 12 + t.month - 1 - n) % 12 + 1) for n in range(3)]
    def redate(g, y, m, d, elo):
        side = 'White' if '[White "aqua_alpaca"]' in g else 'Black'
        return re.sub(rf'\[{side}Elo "\d+"\]', f'[{side}Elo "{elo}"]', re.sub(r'\[Date "[^"]*"\]', f'[Date "{y}.{m:02d}.{d:02d}"]', g))
    days = max(1, t.day - 1)
    return {f'{ym[2][0]}/{ym[2][1]:02d}': [redate(g, *ym[2], 1 + i % 28, 900 + i * 2 + rnd.randint(-6, 6)) for i, g in enumerate(G[:30])],
            f'{ym[1][0]}/{ym[1][1]:02d}': [redate(g, *ym[1], 1 + i % 28, 935 + i * 2 + rnd.randint(-8, 8)) for i, g in enumerate(G[5:50])],
            f'{ym[0][0]}/{ym[0][1]:02d}': [redate(g, *ym[0], 1 + i % days, 1010 + i * 2 + rnd.randint(-5, 5)) for i, g in enumerate(G[10:40])]}


def chesscom(months):
    import json
    def route(r):
        k = '/'.join(r.request.url.split('/')[-2:])
        if '/player/aqua_alpaca/games/' in r.request.url and k in months:
            return r.fulfill(status=200, content_type='application/json', body=json.dumps({'games': [{'rules': 'chess', 'time_class': 'blitz', 'pgn': g} for g in months[k]]}))
        r.fulfill(status=404, content_type='application/json', body='{}')
    return route


def play_drill(pg, bad=None):
    """Play the drill line to its end; at index bad[0] play the move bad[1] once instead of the book's."""
    for _ in range(200):
        st = pg.evaluate('({state: S.drill.state, busy: S.drill.busy, i: S.drill.i})')
        if st['state'] == 'done': return
        if st['busy']: pg.wait_for_timeout(120); continue
        u = pg.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u')
        if bad and st['i'] + 1 == bad[0]: u, bad = bad[1], None
        pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(650)


def review_seed():
    """The last three games' reviews as e2e_review.py leaves them: the moves of each game and what the engine found."""
    import chess
    def ucis(sans):
        b = chess.Board(); out = []
        for s in sans.split(): m = b.parse_san(s); out.append(m.uci()); b.push(m)
        return out
    return [{'id': 'r1', 'src': 'acct', 'me': 'b', 'opp': 'rook_lover', 'oe': 1010, 'r': 0.5, 'url': '', 'u': ucis('e4 e5 h3 Nf6 d3 d5 exd5 Nxd5 Nf3 Nc6 Be2 Be7 O-O O-O Re1 Bf5'),
             'at': 2, 'by': 'opp', 'w': 0, 'ln': ['g8f6', 'b1c3', 'd7d5', 'e4d5', 'f6d5'], 'mk': 0},
            {'id': 'r2', 'src': 'acct', 'me': 'w', 'opp': 'knightmare', 'oe': 1004, 'r': 0, 'url': '', 'u': ucis('e4 e5 Nf3 Nc6 Bc4 Nf6 Nxe5 Nxe5 d4 Nxc4 Qe2 d5 exd5 Qe7 Qxe7 Bxe7'),
             'at': 6, 'by': 'me', 'w': 0, 'mk': 0},
            {'id': 'r3', 'src': 'acct', 'me': 'w', 'opp': 'queenside', 'oe': 1004, 'r': 0, 'url': '', 'u': ucis('e4 e5 Nf3 Nc6 Bc4 a5 d3 Nf6 O-O Bc5 Qe2 d6 Qe3 Bxe3 Bxe3 O-O Nc3 Bg4 h3 Bh5'),
             'at': 5, 'by': 'opp', 'w': 0, 'ln': ['e1g1', 'd7d6', 'd2d4', 'f8e7', 'd4e5'], 'mk': {'k': 12, 'best': 'a2a4', 'loss': 703, 'mate': 0, 'ln': ['a2a4']}}]


def idle(pg):
    for _ in range(40):
        if not pg.evaluate('S.drill && S.drill.busy'): return
        pg.wait_for_timeout(200)


with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 860}, device_scale_factor=2); local_fonts(ctx); ctx.route('https://api.chess.com/**', chesscom(months_of_games()))
    pg = ctx.new_page(); errors = []; pg.on('pageerror', lambda e: errors.append(str(e)))

    # Course: unit 1 passed, unit 2 under way
    pg.goto(URL + '#course'); pg.wait_for_timeout(900)
    pg.evaluate("""(() => { const now = Date.now(), W = UNIT['w-italian'], B = UNIT['b-slav'];
      Prog.d.course = {u: {'w-italian': {pass: now, cp: 6, spar: 3, sparGames: 4}, 'b-slav': {w0: now, d0: now, w1: now, d1: now, w2: now}}, seen: {}};
      W.walk.forEach((x, k) => { Prog.d.course.u['w-italian']['w' + k] = Prog.d.course.u['w-italian']['d' + k] = now; });
      W.lessons.concat(B.lessons.slice(0, 1)).forEach(l => Prog.d.course.seen[l] = now);
      W.lines.forEach(id => Prog.d.lines[id] = {box: 2, seen: 2, clean: 2, last: now, due: now + 2 * DAY});
      render(); })()"""); pg.wait_for_timeout(400); settle(pg)
    pg.evaluate("Coach.hush(); document.querySelectorAll('.xpf').forEach(e => e.remove())"); pg.wait_for_timeout(200); save(pg.screenshot(), 'course.png')
    # A step of a unit: the Italian's second step a move in, the arrow on the d-pawn and the reason for it, the rule under it
    pg.evaluate("startWalk(UNIT['w-italian'], 1, 'watch')"); pg.wait_for_timeout(900)
    for _ in range(40):
        if pg.evaluate('!!S.drill.hint && !S.drill.busy'): break
        pg.wait_for_timeout(150)
    tap(pg, pg.evaluate('S.drill.hint')); pg.wait_for_timeout(1600)
    for _ in range(40):
        if pg.evaluate('!!S.drill.hint && !S.drill.busy'): break
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(300); pg.evaluate("Coach.hush(); window.scrollTo(0, 0)"); settle(pg)
    pg.evaluate("Coach.hush(); document.querySelectorAll('.xpf').forEach(e => e.remove())"); pg.wait_for_timeout(200); save(pg.screenshot(), 'play.png'); pg.evaluate("S.drill = S.drillState = null")
    pg.evaluate("localStorage.clear()"); pg.goto(URL + '#learn'); pg.reload(); pg.wait_for_timeout(900); pg.evaluate("Coach.hush()"); settle(pg)
    save(pg.screenshot(), 'learn-white.png')
    pg.evaluate("useSide('b'); go('learn')"); pg.wait_for_timeout(700); pg.evaluate("Coach.hush()"); settle(pg)
    save(pg.screenshot(), 'learn-black.png')

    # Study: the Scotch lesson at the first move past the opening moves where the board adds something to the book's words
    pg.evaluate("openLine('bs-classical')"); pg.wait_for_timeout(400)
    k = pg.evaluate("(() => { const n = LINES['bs-classical'].n; for (let i = S.i + 4; i < n.length; i++) if (ideasBeyond(n[i]).some(x => IDEA_TACT.test(x))) return i; return S.i + 9; })()")
    pg.evaluate(f"openLine('bs-classical', {k})"); pg.wait_for_timeout(500); pg.evaluate("Coach.hush()")
    settle(pg, 500); save(pg.screenshot(), 'study.png')

    # Key moves: the Damiano Defense at Black's mistake (the badge on the board, the chip on the card, the icons in the
    # list of moves), with the strip of your moves in order under the board
    AT = "(us => { let i = 0; for (const u of us.split(' ')){ i = (N[i].k || []).find(c => N[c].u === u); if (i === undefined) return null; } return i; })"
    lid, k = pg.evaluate(f"(i => {{ const id = (linesByNode.get(i) || []).find(x => LESSONS[LINES[x].lesson] && LINES[x].main) || linesByNode.get(i)[0]; return [id, LINES[id].n.indexOf(i)]; }})((useSide('w'), {AT}('e2e4 e7e5 g1f3 f7f6')))")
    pg.evaluate(f"openLine('{lid}', {k})"); pg.wait_for_timeout(500)
    pg.evaluate("Coach.hush(); document.getElementById('coach').style.visibility = 'hidden'; window.scrollTo(0, 0)"); settle(pg, 400)
    bottom = pg.evaluate("Math.max(document.querySelector('.engrow').getBoundingClientRect().bottom, document.querySelector('.mklegend').getBoundingClientRect().bottom) + scrollY + 24")
    full = pg.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
    save(full, 'marks.png', crop=(0, 0, w, min(h, round(bottom * 2))))
    # The order on the board: a line of the Slav setup that brings the queen's knight out one move later than the main
    # line. Every piece carries the number of the move that put it there, and that one is purple.
    swap = pg.evaluate("(useSide('b'), DATA.lines.find(l => LESSONS[l.lesson] && chapterOf(LESSONS[l.lesson]).id === 'slav' && orderOf(l).diff.length === 1 && orderOf(l).diff[0].odd === 'swap').id)")
    pg.evaluate(f"openLine('{swap}', LINES['{swap}'].n.length - 1)"); pg.wait_for_timeout(500); pg.evaluate("Coach.hush()"); settle(pg, 300)
    pg.evaluate("document.querySelector('.board-wrap').scrollIntoView({block: 'start'}); window.scrollBy(0, -12)"); pg.wait_for_timeout(200)
    box = pg.evaluate("(() => { const a = document.querySelector('.board-wrap').getBoundingClientRect(), b = (document.querySelector('.onote') || document.querySelector('.engrow')).getBoundingClientRect(); return [a.left - 10, a.top - 10, a.right + 10, b.bottom + 10]; })()")
    save(pg.screenshot(), 'order.png', width=1100, crop=tuple(round(v * 2) for v in box))
    pg.evaluate("document.getElementById('coach').style.visibility = ''")

    # level 5: the chip in the corner and the card that opens the shop (a few lines known, a week of days)
    pg.evaluate("""(() => { const now = Date.now(), D = Prog.d.days = Prog.d.days || {}; for (let k = 1; k <= 8; k++) D[dayKey(-k)] = ['a','b','c','d','e'];
      for (const id of BOOKS.b.drillable){ if (Level.n() >= 5) break; Prog.d.lines[id] = {box: 2, seen: 2, clean: 2, last: now, due: now + 2 * DAY, v: VER[id] || 1}; }
      S.drill = S.drillState = S.sbState = null; Prog.d.lvl = 4; Badges.queue = []; Coach.hush(); go('course'); Prog.save(); Badges.queue = []; Coach.hush(); })()""")
    pg.wait_for_timeout(1400); pg.evaluate("Coach.hush()"); settle(pg, 200)
    # (on a wide screen the level is at the sidebar's foot and its card comes up beside it)
    box = pg.evaluate("(() => { const c = document.getElementById('lvup').getBoundingClientRect(), b = document.getElementById('lvBtn').getBoundingClientRect(); return sideNav() ? [0, Math.min(c.top, b.top) - 150, c.right + 28, innerHeight] : [Math.min(c.left, b.left) - 24, 0, innerWidth, c.bottom + 24]; })()")
    save(pg.screenshot(), 'levels.png', crop=tuple(round(v * 2) for v in box))
    pg.evaluate("const el = document.getElementById('lvup'); if (el) el.remove()")
    # some of every opening's lines known, a different share in each (Your games is drawn further down, with a history)
    pg.evaluate("""(() => { const now = Date.now(), share = [.6, .35, .5, .25, .45, .15, .3, .55];
      useSide('w'); DATA.chapters.forEach((C, k) => { const ls = chLines('w', C); ls.slice(0, Math.round(ls.length * share[k % share.length])).forEach(id => Prog.d.lines[id] = {box: 1, seen: 1, clean: 1, last: now, due: now + DAY, v: VER[id] || 1}); });
      Prog.d.lvl = Level.n(); Prog.save(); Badges.queue = []; Coach.hush(); })()"""); pg.wait_for_timeout(300); pg.evaluate("useSide('b')")
    # Today's five, three lines in, on a four-day streak; then the profile with a few badges
    pg.evaluate("""(() => { const D = Prog.d.days = {}; for (let k = 1; k <= 3; k++) D[dayKey(-k)] = ['a','b','c','d','e']; D[dayKey(-5)] = ['a','b','c','d','e'];
      D[dayKey()] = ['setup', 'center', 'grab']; S.drill = S.drillState = null; Coach.hush(); Badges.queue = []; Prog.save(); Badges.queue = []; go('drill'); })()"""); pg.wait_for_timeout(500); settle(pg)
    pg.evaluate("Coach.hush()"); pg.wait_for_timeout(200)
    # Train: today's five, the spots picked for you (a slip in three Two Knights lines, some lines due), and your
    # openings with how well each is known; then the Today card by itself
    pg.evaluate(TRAIN_SEED); pg.evaluate("S.tr = S.trs = null; render(); Coach.hush()"); pg.wait_for_timeout(500); settle(pg)
    pg.evaluate("Coach.hush(); document.querySelectorAll('.xpf').forEach(e => e.remove())"); pg.wait_for_timeout(200); shot = pg.screenshot(); save(shot, 'train.png')
    box = pg.evaluate("(() => { const r = document.querySelector('.today').getBoundingClientRect(); return [r.left - 16, r.top - 16, r.right + 16, r.bottom + 16]; })()")
    save(shot, 'today.png', width=1100, crop=tuple(round(v * 2) for v in box))
    # the opening rating on top of Train, with a month of daily snapshots behind it, rising
    pg.evaluate("""(() => { Rating.FROM = dayKey(-40);      // (as if the rating as it is worked out now were forty days old)
      const now = Rating.now().o, rt = Prog.d.rt = Prog.d.rt || {}; rt.o = {};
      for (let k = 30; k >= 1; k--) rt.o[dayKey(-k)] = [Math.round(now - 9 - (k - 1) * 3.2 + Math.sin(k * 1.7) * 5), Date.now() - k * DAY];
      Prog.save(); render(); Coach.hush(); })()"""); pg.wait_for_timeout(500); pg.evaluate("pageTo(0, 'auto')"); settle(pg)
    box = pg.evaluate("(() => { const r = document.querySelector('.trnside > .rcard').getBoundingClientRect(); return [r.left - 16, r.top - 16, r.right + 16, r.bottom + 16]; })()")
    save(pg.screenshot(), 'rating.png', width=1100, crop=tuple(round(v * 2) for v in box))
    # Your openings, the two that need it most marked Train this
    top = pg.evaluate("(() => { const s = document.querySelector('.trnbooks').closest('.trnsec'); return s.getBoundingClientRect().top + pageY(); })()")
    pg.evaluate(f"pageTo({top} - 16, 'auto')"); settle(pg, 300)
    box = pg.evaluate("(() => { const s = document.querySelector('.trnbooks').closest('.trnsec').getBoundingClientRect(); return [s.left - 16, s.top - 16, s.right + 16, Math.min(innerHeight, s.bottom + 16)]; })()")
    save(pg.screenshot(), 'train-this.png', width=1300, crop=tuple(round(v * 2) for v in box))
    # the Social tab: the leaderboard of opening ratings, you among the bots and the coaches
    pg.evaluate("Lead.board = 'o'; go('social')"); pg.wait_for_timeout(500); pg.evaluate("Coach.hush(); pageTo(0, 'auto')"); settle(pg)
    save(pg.screenshot(), 'social.png')
    # drawing on a lesson's board with the right button: an orange arrow, a green one with Shift, a red square, a blue one with Alt
    lid = pg.evaluate("(useSide('w'), LESSONS[UNIT['w-italian'].lessons[0]].lines[0])")
    pg.evaluate(f"openLine('{lid}', 7)"); pg.wait_for_timeout(600); pg.evaluate("Coach.hush(); pageTo(0, 'auto')"); settle(pg)
    bx = pg.locator('#sb svg').bounding_box(); fl = pg.evaluate("document.querySelector('#sb svg').dataset.flip") == '1'
    def sqxy(sq):
        f = 'abcdefgh'.index(sq[0]); r = int(sq[1]) - 1
        if fl: f, r = 7 - f, 7 - r
        return bx['x'] + (f + .5) * bx['width'] / 8, bx['y'] + (7 - r + .5) * bx['height'] / 8
    def rdraw(a, b2=None, mod=None):
        if mod: pg.keyboard.down(mod)
        x, y = sqxy(a); pg.mouse.move(x, y); pg.mouse.down(button='right')
        if b2: x2, y2 = sqxy(b2); pg.mouse.move(x2, y2, steps=6)
        pg.mouse.up(button='right')
        if mod: pg.keyboard.up(mod)
        pg.wait_for_timeout(150)
    rdraw('f3', 'g5'); rdraw('c4', 'f7', 'Shift'); rdraw('f7'); rdraw('d4', mod='Alt')
    pg.mouse.move(2, 2); settle(pg, 400)
    assert pg.locator('#sb svg g.udraw .uarr').count() == 2 and pg.locator('#sb svg g.udraw .usq').count() == 2, 'the drawing is on the board'
    save(pg.screenshot(), 'draw.png', width=1000, crop=tuple(round(v * 2) for v in (bx['x'] - 2, bx['y'] - 2, bx['x'] + bx['width'] + 6, bx['y'] + bx['height'] + 8)))
    pg.evaluate("go('drill')"); pg.wait_for_timeout(300)
    # an opening opened in Train, a reply down: the Italian after the bishop's answer, your book's move as the arrow
    pg.evaluate("Train.openChapter('w', 'italian')"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('.trnrep').click()"); pg.wait_for_timeout(500); pg.evaluate("Coach.hush(); pageTo(0, 'auto')"); settle(pg)
    save(pg.screenshot(), 'train-tree.png')
    # Train from that spot: from memory, until a move new to you is shown first, the arrow and its reason
    pg.click('#trTest'); pg.wait_for_timeout(900)
    for _ in range(40):
        idle(pg)
        if pg.evaluate("!!(S.drill && S.drill.taught !== null && S.drill.taught !== undefined)"): break
        if pg.evaluate("S.drill.state === 'done'"): pg.evaluate("document.getElementById('trNext').click()"); pg.wait_for_timeout(900); continue
        u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(700)
    assert pg.evaluate("S.drill.taught !== null && S.drill.taught !== undefined"), 'a move shown first'
    pg.evaluate("Coach.hush(); pageTo(0, 'auto')"); settle(pg)
    save(pg.screenshot(), 'train-teach.png')
    pg.evaluate("Train.leave(); S.tr = null; useSide('b')"); pg.wait_for_timeout(300)
    pg.evaluate("Acct.open('me')"); pg.wait_for_timeout(400); settle(pg)
    box = pg.evaluate("(() => { const r = document.getElementById('acctPanel').getBoundingClientRect(); return [r.left, r.top, r.right, Math.min(r.bottom, innerHeight)]; })()")
    save(pg.screenshot(), 'badges.png', crop=tuple(round(v * 2) for v in box)); pg.evaluate("Acct.close()")
    # the shop: a top hat and the midnight colour on the coach
    pg.evaluate("""(() => { const el = document.getElementById('lvup'); if (el) el.remove(); const D = Prog.d.days; for (let k = 1; k <= 8; k++) D[dayKey(-k)] = ['a','b','c','d','e'];
      Prog.d.lvl = Level.n(); Prog.d.shop = {own: {'h-tophat': 1, 'c-midnight': 1}, wear: {head: ['h-tophat', 2], skin: ['c-midnight', 2]}}; Prog.save(); Badges.queue = []; Coach.hush(); go('shop'); })()""")
    pg.wait_for_timeout(500); pg.evaluate("Coach.hush(); const el = document.getElementById('lvup'); if (el) el.remove()"); settle(pg)
    save(pg.screenshot(), 'shop.png', crop=(0, 0, 2560, 1700))
    # a crate opened on its legendary aura: the piece in its rarity's colour, ready to wear
    pg.evaluate("""(() => { const D = Prog.d.days; for (let k = 1; k <= 40; k++) D[dayKey(-k)] = ['a','b','c','d','e']; Prog.save(); Badges.queue = []; Coach.hush();
      Shop.crateRoll = () => SHOP.find(x => x.id === 'a-nova'); S.shopTab = 'crate'; render(); crateOpen(); })()"""); pg.wait_for_timeout(500)
    pg.click('[data-cratetap]', force=True); pg.wait_for_selector('[data-crateskip]', timeout=4000)   # the crate waits for a tap; then the reel
    pg.click('[data-crateskip]')
    pg.wait_for_timeout(1500); pg.evaluate("Coach.hush()"); settle(pg, 300)
    box = pg.evaluate("(() => { const r = document.querySelector('#crateSheet .sheet, #crateSheet > div').getBoundingClientRect(); return [r.left - 16, r.top - 16, r.right + 16, Math.min(r.bottom + 16, innerHeight)]; })()")
    save(pg.screenshot(), 'crate.png', width=1100, crop=tuple(round(v * 2) for v in box))
    pg.evaluate("const cs = document.getElementById('crateSheet'); if (cs) cs.remove(); Prog.d.shop = {own: {'h-tophat': 1, 'c-midnight': 1}, wear: {head: ['h-tophat', 2], skin: ['c-midnight', 2]}}; Prog.save(); S.shopTab = 'shop'")
    # Settings: how pieces slide, with its preview board, and the sounds
    pg.evaluate("Settings.open()"); pg.wait_for_timeout(500); settle(pg, 200)
    box = pg.evaluate("(() => { const r = document.querySelector('#setSheet .sheet, #setSheet > div').getBoundingClientRect(); return [r.left - 12, Math.max(0, r.top - 12), r.right + 12, Math.min(r.bottom + 12, innerHeight)]; })()")
    save(pg.screenshot(), 'settings.png', width=1100, crop=tuple(round(v * 2) for v in box)); pg.evaluate("Settings.close()")
    # the monthly recap: the month that has just ended, beside the one before it, with the lines drilled
    pg.evaluate("""(() => { const ids = BOOKS.w.drillable.slice(0, 60).concat(BOOKS.b.drillable.slice(0, 60)), D = Prog.d.days;
      for (let k = 18; k <= 46; k++) if (!D[dayKey(-k)]) D[dayKey(-k)] = ids.slice((k * 7) % 110, (k * 7) % 110 + 5); Prog.save(); Badges.queue = []; })()"""); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelectorAll('#lvup').forEach(e => e.remove()); Coach.hush(); S.gseg = 'recap'; Recap.sel = null; go('games')"); pg.wait_for_function('!Recap.busy && !!(Prog.d.recap || {}).chk', timeout=60000)
    pg.evaluate("Coach.hush(); renderGames(); window.scrollTo(0, document.querySelector('.gseg').getBoundingClientRect().top + scrollY - 16)"); settle(pg)
    bottom = pg.evaluate("document.querySelector('.rcprac').getBoundingClientRect().bottom + 24")
    save(pg.screenshot(full_page=False), 'recap.png', crop=(0, 0, 2560, min(1720, round(bottom * 2))))
    # the coach after a slip in a drill: the same move has caught you twice, what the book says about it, and why
    for k in range(2):
        pg.evaluate("useSide('w'); startDrillLine('traxler', '', null, {from0: true})"); pg.wait_for_timeout(600); play_drill(pg, (9, 'g5f7')); pg.wait_for_timeout(500)
    pg.evaluate("Coach.hush(); window.scrollTo(0, 0)"); settle(pg)
    box = pg.evaluate("(() => { const b = document.querySelector('#db').getBoundingClientRect(), d = document.querySelector('.donebox').getBoundingClientRect(); return [b.left - 16, b.top - 16, d.right + 16, Math.max(b.bottom, d.bottom) + 16]; })()")
    save(pg.screenshot(), 'slip.png', crop=tuple(round(v * 2) for v in box))
    # the last three games: two reviews, with what the engine worked out already in them (e2e_review.py works it out for real)
    pg.evaluate(f"(() => {{ const now = Date.now(); Prog.d.rg = {{g: {json.dumps(review_seed())}.map((R, k) => Object.assign(R, {{t: now - (k + 1) * 36e5, added: now - k}})), chk: now, seen: now}}; Prog.saveLocal(); }})()")
    pg.evaluate("useSide('w'); Coach.hush(); S.drill = S.drillState = null; S.gseg = 'games'; go('games')"); pg.wait_for_timeout(700)
    pg.evaluate("Coach.hush(); document.getElementById('coach').style.visibility = 'hidden'; window.scrollTo(0, document.querySelector('.rvcard').getBoundingClientRect().top + scrollY - 16)"); settle(pg)
    box = pg.evaluate("(() => { const a = document.querySelector('.rvcard').getBoundingClientRect(), z = document.querySelectorAll('.rvcard')[1].getBoundingClientRect(); return [a.left - 12, a.top - 12, a.right + 12, z.bottom + 12]; })()")
    save(pg.screenshot(), 'review.png', crop=tuple(round(v * 2) for v in box)); pg.evaluate("document.getElementById('coach').style.visibility = ''")
    # the course finished: the big moment, then the library (a few slips on the Vienna unit's lines)
    pg.evaluate("""(() => { const t = Date.now() - 24 * DAY, c = Prog.d.course || (Prog.d.course = {u: {}, seen: {}}); c.u = c.u || {};
      for (const U of COURSE.filter(U => !U.soon)) c.u[U.id] = Object.assign({idea: t, spar: 3, sparGames: 3 + U.k % 3}, c.u[U.id] || {}, {pass: t + DAY * U.k, cp: U.id === 'w-sicilian' ? 5 : 6});
      for (const id of unitAllLines(UNIT['b-vienna']).slice(0, 10)) Prog.d.lines[id] = {box: 0, seen: 3, clean: 1, last: t, due: Date.now() + DAY, v: VER[id] || 1};
      stampGrad(); Prog.save(); Badges.queue = []; Coach.hush(); go('grad'); })()""")
    pg.wait_for_timeout(1300); settle(pg, 200)
    bottom = pg.evaluate("document.querySelector('.gradv').getBoundingClientRect().bottom + scrollY + 24")
    full = pg.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
    save(full, 'grad.png', crop=(0, 0, w, min(h, round(bottom * 2))))
    pg.evaluate("openLibrary()"); pg.wait_for_timeout(500); settle(pg)
    bottom = pg.evaluate("document.querySelector('.libshelf').getBoundingClientRect().bottom + scrollY + 24")
    full = pg.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
    save(full, 'library.png', crop=(0, 0, w, min(h, round(bottom * 2))))
    pg.evaluate("useSide('w'); S.chapter = 'italian'; S.lview = 'glance'; go('learn')"); pg.wait_for_timeout(500)
    pg.evaluate("window.scrollTo(0, document.querySelector('#chapter > .gseg').getBoundingClientRect().top + scrollY - 16)"); settle(pg)
    save(pg.screenshot(), 'glance.png'); pg.evaluate("S.lview = 'lessons'; useSide('b')")
    pg.evaluate("go('drill')"); pg.wait_for_timeout(300)
    pg.evaluate("startPuzzle(DATA.puzzles.findIndex(p => p.id === 'gb-charizard-47'))"); pg.wait_for_timeout(500); pg.wait_for_function("S.drill && !S.drill.intro && !S.drill.busy", timeout=6000); settle(pg)
    save(pg.screenshot(), 'puzzle.png')
    ctx.close()

    # The tour on a first visit: the Play along step, the board lit with the arrow on it and the coach's card beside it
    c = b.new_context(viewport={'width': 1280, 'height': 860}, device_scale_factor=2); local_fonts(c)
    q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(URL + '#course'); q.wait_for_timeout(900)
    q.evaluate("Tour.start(false)"); q.wait_for_timeout(500)
    q.evaluate("Tour.k = Tour.steps.findIndex(st => st.h === 'Your first move'); Tour.show()"); q.wait_for_timeout(2200)
    settle(q, 400); q.evaluate("Tour.place()"); q.wait_for_timeout(200)
    save(q.screenshot(), 'tour.png'); c.close()

    # The README's opening picture, once for each theme (GitHub shows the one that fits the reader's): the Fried Liver at
    # the knight sacrifice, with its mark, the move numbers on the pieces and the opening's name. And the brand mark.
    for scheme in ('light', 'dark'):
        c = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=2, color_scheme=scheme); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(URL + '#course'); q.wait_for_timeout(900)
        q.evaluate("useSide('w'); openLine('fried-liver', 11)"); q.wait_for_timeout(600)
        q.evaluate("Coach.hush(); document.getElementById('coach').style.visibility = 'hidden'; window.scrollTo(0, 0)"); settle(q, 400)
        save(q.screenshot(), f'hero-{scheme}.png')
        if scheme == 'light': q.locator('.brand .mark').screenshot(path=str(IMG / 'mark.png'))
        c.close()

    # Three phones: Train with a streak on hold and the coach saying so (light, the tabs along the bottom), a lesson
    # (dark: a board page has no header and no tabs on a phone), the openings in Your games (light)
    phones = []
    for scheme, hash_ in [('light', '#drill'), ('dark', '#b.line.bsl-slow'), ('light', '#b.games')]:
        c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, color_scheme=scheme, is_mobile=True, has_touch=True)
        local_fonts(c); q = c.new_page(); q.goto(URL + hash_); q.wait_for_timeout(900); settle(q)
        if hash_ == '#drill':       # twelve days in a row, then yesterday missed
            q.evaluate("""(() => { const D = Prog.d.days = {}; for (let k = 2; k < 14; k++) D[dayKey(-k)] = ['a', 'b', 'c', 'd', 'e'];
                Prog.d.lvl = Level.of().n; Prog.save(); Coach.hush(); Coach.lastView = null; render(); })()"""); q.wait_for_timeout(1200)
        if '.line.' in hash_:
            for _ in range(12): q.keyboard.press('ArrowRight'); q.wait_for_timeout(90)
            q.evaluate("pageTo(0, 'auto'); Coach.hush()")      # a lesson on a phone has the screen to itself: the way back, its name, the board
        if hash_.endswith('games'):
            q.evaluate("S.gseg = 'open'; renderGames(); pageBy(document.querySelector('header.top').getBoundingClientRect().bottom); Coach.hush()")
        q.wait_for_timeout(300); phones.append(Image.open(io.BytesIO(q.screenshot())).convert('RGB')); c.close()
    pw, ph = phones[0].size; pad, gap = 60, 56
    canvas = Image.new('RGB', (pad * 2 + pw * 3 + gap * 2, pad * 2 + ph), (206, 217, 208))
    for i, s in enumerate(phones):
        x = pad + i * (pw + gap)
        mask = Image.new('L', s.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=56, fill=255)
        canvas.paste(Image.new('RGB', s.size, (178, 192, 181)), (x + 8, pad + 12), mask); canvas.paste(s, (x, pad), mask)
    buf = io.BytesIO(); canvas.save(buf, 'PNG'); save(buf.getvalue(), 'phones.png')

    # Your games as a dashboard, with a history behind it (tests/history.py: eighteen months, the French far under the
    # rest): the Overview, the openings with the lines to work on, and the Exchange's own page once it is switched to
    import history
    c = b.new_context(viewport={'width': 1280, 'height': 860}, device_scale_factor=2); local_fonts(c); history.route(c, history.make(18, vary=.5))
    q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(URL + '#course'); q.wait_for_timeout(900)
    q.evaluate("""(() => { const now = Date.now(), share = [.6, .35, .5, .25, .45, .15, .3, .55]; Review.tried = now + 864e5;
      for (const s of ['w', 'b']) BOOKS[s].chapters.forEach((C, k) => { const ls = chLines(s, C); ls.slice(0, Math.round(ls.length * share[(k + (s === 'b' ? 3 : 0)) % share.length])).forEach(id => Prog.d.lines[id] = {box: 1, seen: 1, clean: 1, last: now, due: now + DAY, v: VER[id] || 1}); });
      Prog.d.lvl = Level.n(); Prog.save(); Badges.queue = []; Coach.hush(); S.gseg = 'over'; go('games'); })()""")
    q.wait_for_function("Dash.full() && !Dash.filling && !Recap.busy", timeout=180000); q.wait_for_timeout(400)
    q.evaluate("document.querySelectorAll('#lvup').forEach(e => e.remove()); Coach.hush(); document.getElementById('coach').style.visibility = 'hidden'; renderGames(); window.scrollTo(0, 0)"); settle(q)
    full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
    bottom = q.evaluate("document.querySelector('.dgrid').getBoundingClientRect().bottom + scrollY + 24"); save(full, 'games.png', crop=(0, 0, w, min(h, round(bottom * 2))))
    # the parts under the coach's read, on a screen wide enough for two columns of them: Results and Your style down the left, The clock and Material down the right
    q.set_viewport_size({'width': 1760, 'height': 860}); q.wait_for_timeout(300); settle(q)
    full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
    top, left, right = q.evaluate("(() => { const r = document.querySelector('.xsecs').getBoundingClientRect(); return [r.top + scrollY, r.left, r.right]; })()")
    save(full, 'parts.png', crop=(round((left - 24) * 2), round((top - 12) * 2), min(w, round((right + 24) * 2)), min(h, round((top + 1330) * 2))))
    q.set_viewport_size({'width': 1280, 'height': 860}); q.wait_for_timeout(300)
    q.evaluate("S.gseg = 'open'; renderGames(); document.querySelector('.gside[data-bk=\"b\"]').style.display = 'none'; window.scrollTo(0, 0)"); settle(q)
    full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
    bottom = q.evaluate("(document.querySelector('.dlns') || document.querySelector('.dops')).getBoundingClientRect().bottom + scrollY + 24"); save(full, 'openings.png', crop=(0, 0, w, min(h, round(bottom * 2))))
    for attempt in range(3):      # (a file: page can lose its storage across the reload a switch makes: switch again)
        q.evaluate("window.__before = 1; setPack('whiteFrench', 'exchange')"); q.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined' && typeof PERSONA !== 'undefined'", timeout=30000); q.wait_for_timeout(900)
        q.evaluate("Review.tried = Date.now() + 864e5; useSide('w'); if (CHAPTERS.frenchx) setChapter('frenchx', true)")
        try: q.wait_for_selector('.part .cards', timeout=10000); break
        except Exception: print('  the Exchange page did not come up:', q.evaluate("[JSON.stringify(PICKS), !!CHAPTERS.frenchx, S.view]"))
    q.wait_for_timeout(600)
    q.evaluate("document.querySelectorAll('#lvup').forEach(e => e.remove()); Coach.hush(); document.getElementById('coach').style.visibility = 'hidden'; window.scrollTo(0, 0)"); settle(q)
    full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
    bottom = q.evaluate("document.querySelector('.part .cards').getBoundingClientRect().bottom + scrollY + 28"); save(full, 'frenchx.png', crop=(0, 0, w, min(h, round(bottom * 2)))); c.close()

    # Animated walk through one lesson
    c = b.new_context(viewport={'width': 1280, 'height': 760}); local_fonts(c)
    q = c.new_page(); q.goto(URL + '#b.line.bs-classical'); q.wait_for_timeout(900); settle(q)
    q.evaluate("openLine('bs-classical', 0)"); q.wait_for_timeout(300)
    frames = []
    for _ in range(q.evaluate("LINES['bs-classical'].n.length")):
        q.wait_for_timeout(350)
        shot = q.screenshot(clip={'x': 0, 'y': 90, 'width': 1280, 'height': 640})
        frames.append(Image.open(io.BytesIO(shot)).convert('RGB').resize((960, 480), Image.LANCZOS).convert('P', palette=Image.ADAPTIVE, colors=128))
        q.keyboard.press('ArrowRight')
    c.close()
    frames[0].save(IMG / 'demo.gif', save_all=True, append_images=frames[1:], duration=[1200] + [1300] * (len(frames) - 2) + [3000], loop=0, optimize=True)
    print(f"{'demo.gif':16s} {len(frames)} frames  {os.path.getsize(IMG / 'demo.gif') // 1024} KB")

    # The engine and the explore board: the end of a Black lesson, played on. The engine runs in a web worker, which
    # needs the page served over HTTP.
    site = Site(); app = site.start()
    try:
        c = b.new_context(viewport={'width': 1280, 'height': 1120}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e)))
        q.goto(app + '#b.line.bs-classical'); q.wait_for_timeout(900)
        q.keyboard.press('End'); q.wait_for_timeout(300)
        q.click('#exHere'); q.wait_for_timeout(400)
        for _ in range(100):
            if q.evaluate('!!(EngineUI.r && EngineUI.r.done)'): break
            q.wait_for_timeout(250)
        settle(q, 400); save(q.screenshot(), 'engine.png')
        c.close()
        c = b.new_context(viewport={'width': 1280, 'height': 860}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#sandbox'); q.wait_for_timeout(900)
        # Sandbox: play until a game of 11+ plies with one slip, then shoot the report with the engine on the finished game
        q.evaluate("go('sandbox')"); q.wait_for_timeout(300)
        q.evaluate("SB_STATE.w.scope = SB_STATE.b.scope = 'all'; SB_STATE.w.odds = SB_STATE.b.odds = 'real'; sbStart()"); q.wait_for_timeout(600)
        for game in range(20):
            slips = 0
            for _ in range(150):
                st = q.evaluate("({state: S.drill.state, busy: S.drill.busy, mine: myTurnAt(S.drill.node)})")
                if st['state'] == 'done': break
                if st['busy'] or not st['mine']: q.wait_for_timeout(250); continue
                exp = q.evaluate("sbMyKids(sbAt(S.drill)).map(c => N[c].u)")
                if not slips and q.evaluate('S.drill.hist.length') > 4:
                    wrong = [m for m in q.evaluate("DATA.legal[String(S.drill.node)] || []") if m not in exp and len(m) == 4]
                    if wrong: tap(q, wrong[0]); slips += 1; q.wait_for_timeout(800); continue
                tap(q, exp[0]); q.wait_for_timeout(700)
            if q.evaluate('S.drill.hist.length') >= 11 and slips: break
            q.evaluate('sbStart()'); q.wait_for_timeout(700)
        for _ in range(120):
            if q.evaluate('!!(EngineUI.r && EngineUI.r.done)'): break
            q.wait_for_timeout(250)
        q.evaluate('window.scrollTo(0, 0); Coach.hush()'); settle(q, 500)
        bottom = q.evaluate("Math.max(document.getElementById('sbfeed').getBoundingClientRect().bottom, document.getElementById('db').parentElement.getBoundingClientRect().bottom) + scrollY + 28")
        full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
        save(full, 'sandbox.png', crop=(0, 0, w, min(h, round(bottom * 2))))
        # a wrong move, explained: in the Two Knights the knight takes the e-pawn instead of jumping in. The coach's word
        # (with the engine's, so over HTTP): why not, and why the book's move; then a quiet move on move three
        q.evaluate("S.sbState = S.drill = null; useSide('w'); startDrillLine('fried-liver', '', null, {from0: true})"); q.wait_for_timeout(700)
        def to_move(k):
            for _ in range(120):
                st = q.evaluate("(() => { const D = S.drill, n = LINES[D.id].n; let c = 0; for (let j = 1; j <= D.i; j++) if (isMine(N[n[j]])) c++; return {busy: D.busy, c}; })()")
                if st['busy']: q.wait_for_timeout(120); continue
                if st['c'] >= k - 1: return
                u = q.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u'); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(400)
        def card(name, u):
            q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_selector('.wycard')
            q.wait_for_function('S.drill.why && S.drill.why.eng !== undefined', timeout=30000); q.wait_for_timeout(900)
            q.evaluate("Coach.hush(); document.getElementById('coach').style.visibility = 'hidden'; window.scrollTo(0, 0)"); settle(q, 400)
            box = q.evaluate("(() => { const b = document.querySelector('#db').getBoundingClientRect(), d = document.getElementById('dpanel').getBoundingClientRect(); return [b.left - 16, Math.min(b.top, d.top) - 16, d.right + 16, Math.max(b.bottom, d.bottom) + 16]; })()")
            full = q.screenshot(full_page=True); save(full, name, crop=tuple(round(v * 2) for v in box))
        to_move(3); card('why.png', 'd2d3')
        u = q.evaluate('expectedMove()[0]'); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(500)
        to_move(4); card('ideas.png', 'f3e5')
        q.evaluate("S.drill = S.drillState = null; document.getElementById('coach').style.visibility = ''")
        c.close()

        # Endings: the tab with the next ending (a pawn ending from a real game, near the house player's level), the
        # kinds folded by group and the level they are picked at; Show me how at the opposition; a unit's manual
        c = b.new_context(viewport={'width': 1280, 'height': 860}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#endings'); q.wait_for_timeout(900)
        # the tab opens on Learn: the unit up next, its steps and its button, then the course
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500)
        save(q.screenshot(), 'endings-learn.png')
        q.evaluate("S.egTab = 'prac'; EG.pick = ['pzz']; EG.peek = null; S.egOpen = new Set(['Pawn endings']); EG.render()"); q.wait_for_timeout(300)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500)
        bottom = q.evaluate("Math.max(document.getElementById('egside').getBoundingClientRect().bottom, document.getElementById('db').parentElement.getBoundingClientRect().bottom) + scrollY + 28")
        full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
        save(full, 'endings.png', crop=(0, 0, w, min(h, round(bottom * 2))))
        q.evaluate("EG.pick = null; EG.savePick(); EG.show('opp-1')"); q.wait_for_timeout(700)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500)
        bottom = q.evaluate("Math.max(document.getElementById('dpanel').getBoundingClientRect().bottom, document.getElementById('db').parentElement.getBoundingClientRect().bottom) + scrollY + 28")
        full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
        save(full, 'endings-show.png', crop=(0, 0, w, min(h, round(bottom * 2))))
        q.evaluate("S.drill = S.egState = null; EG.openUnit('eg-kp'); S.egSlide = 2; EG.renderUnit()"); q.wait_for_timeout(500)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 400)
        bottom = q.evaluate("Math.max(document.querySelector('.ideacap').getBoundingClientRect().bottom, document.querySelector('ol.steps').getBoundingClientRect().bottom) + scrollY + 28")
        full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
        save(full, 'endings-course.png', crop=(0, 0, w, min(h, round(bottom * 2))))
        # a mate taught a step at a time: step 2 of two bishops, a few moves in, with the cage on the board
        q.evaluate("S.drill = S.egState = null; EG.along('eg-2b', 1)"); q.wait_for_timeout(700)
        for _ in range(2):
            q.wait_for_function("S.drill && !S.drill.busy && S.drill.hint", timeout=15000)
            q.evaluate("EG.tryMove(S.drill.hint, S.drill.hint.slice(2, 4))"); q.wait_for_timeout(300)
        q.wait_for_function("S.drill && !S.drill.busy && S.drill.hint", timeout=15000)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500)
        bottom = q.evaluate("Math.max(document.getElementById('dpanel').getBoundingClientRect().bottom, document.getElementById('db').parentElement.getBoundingClientRect().bottom) + scrollY + 28")
        full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
        save(full, 'endings-steps.png', crop=(0, 0, w, min(h, round(bottom * 2))))
        # a draw held a step at a time: king and pawn from the lone king's side, the last row, one move in
        q.evaluate("S.drill = S.egState = null; EG.along('eg-opp', 2)"); q.wait_for_timeout(700)
        q.wait_for_function("S.drill && !S.drill.busy && S.drill.hint", timeout=15000)
        q.evaluate("EG.tryMove(S.drill.hint, S.drill.hint.slice(2, 4))"); q.wait_for_timeout(300)
        q.wait_for_function("S.drill && !S.drill.busy && S.drill.hint", timeout=15000)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500)
        bottom = q.evaluate("Math.max(document.getElementById('dpanel').getBoundingClientRect().bottom, document.getElementById('db').parentElement.getBoundingClientRect().bottom) + scrollY + 28")
        full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
        save(full, 'endings-hold.png', crop=(0, 0, w, min(h, round(bottom * 2))))
        # bishop and knight as a method: the wall, the last move of the first step (the rule as the move's headline, why
        # their king went where it went, the wall's four squares ringed, the squares it can step to tinted)
        q.evaluate("S.drill = S.egState = null; EG.along('eg-bnm', 0)"); q.wait_for_timeout(700)
        for _ in range(4):
            q.wait_for_function("S.drill && !S.drill.busy && S.drill.hint", timeout=15000)
            q.evaluate("EG.tryMove(S.drill.hint, S.drill.hint.slice(2, 4))"); q.wait_for_timeout(300)
        q.wait_for_function("S.drill && !S.drill.busy && S.drill.hint", timeout=15000)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500)
        bottom = q.evaluate("Math.max(document.getElementById('dpanel').getBoundingClientRect().bottom, document.getElementById('db').parentElement.getBoundingClientRect().bottom) + scrollY + 28")
        full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
        save(full, 'endings-bn.png', crop=(0, 0, w, min(h, round(bottom * 2))))
        # a step played alone: bishop and knight when their king runs for the middle, two moves in, with the first hint
        q.evaluate("S.drill = S.egState = null; EG.practice('eg-bnm', 3)"); q.wait_for_timeout(700)
        for _ in range(2):
            q.wait_for_function("S.drill && !S.drill.busy", timeout=15000)
            q.evaluate("(() => { const u = S.drill.line[S.drill.moves.length]; EG.tryMove(u, u.slice(2, 4)); })()"); q.wait_for_timeout(300)
        q.wait_for_function("S.drill && !S.drill.busy", timeout=15000); q.wait_for_timeout(500)
        q.evaluate("document.getElementById('egHint').click()"); q.wait_for_timeout(300)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500)
        save(q.screenshot(), 'endings-alone.png')
        c.close()

        # A piece under a finger, on a phone: held, it grows on its square; on its way, it rides above the finger with
        # a soft disc on the square the finger is over. (Touch events through the browser's own protocol.)
        c = b.new_context(viewport={'width': 390, 'height': 700}, device_scale_factor=2, is_mobile=True, has_touch=True); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#sandbox'); q.wait_for_timeout(900)
        q.evaluate("Coach.hush(); SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; sbStart()"); q.wait_for_timeout(2600); q.evaluate("Coach.hush(); pageTo(document.querySelector('.plyr.top').getBoundingClientRect().top + pageY() - 70, 'auto')"); settle(q, 300)
        cdp = c.new_cdp_session(q); touch = lambda kind, pt=None: cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': pt[0], 'y': pt[1]}] if pt else []})
        u = q.evaluate("N[sbMyKids(sbAt(S.drill))[0]].u"); a, z = xy(q, u[:2]), xy(q, u[2:4]); two = []
        touch('touchStart', a); q.wait_for_timeout(200); two.append(Image.open(io.BytesIO(q.screenshot())).convert('RGB'))
        for k in range(1, 6): touch('touchMove', [a[0] + (z[0] - a[0]) * k / 5, a[1] + (z[1] - a[1]) * k / 5]); q.wait_for_timeout(50)
        q.wait_for_timeout(150); two.append(Image.open(io.BytesIO(q.screenshot())).convert('RGB')); touch('touchEnd'); q.wait_for_timeout(300)
        pw, ph = two[0].size; pad, gap = 60, 56
        canvas = Image.new('RGB', (pad * 2 + pw * 2 + gap, pad * 2 + ph), (206, 217, 208))
        for i, im in enumerate(two):
            x = pad + i * (pw + gap)
            mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=56, fill=255)
            canvas.paste(Image.new('RGB', im.size, (178, 192, 181)), (x + 8, pad + 12), mask); canvas.paste(im, (x, pad), mask)
        buf = io.BytesIO(); canvas.save(buf, 'PNG'); save(buf.getvalue(), 'touch.png', width=1200)
        c.close()

        # A phone with a board in play: no header and no tabs, and the page never moves by itself. Three screens of one
        # practice game: a wrong move (the verdict under the board with Why beside it), the end of the game (the steps,
        # the result and Next game in the row under the board), and the slip stepped back to (both moves as arrows and
        # the coach's word again). Then the Sandbox's menu on a phone: three rows, and the openings laid open.
        def phones_png(shots, name, width):
            pw, ph = shots[0].size; pad, gap = 60, 56
            canvas = Image.new('RGB', (pad * 2 + pw * len(shots) + gap * (len(shots) - 1), pad * 2 + ph), (206, 217, 208))
            for i, im in enumerate(shots):
                x = pad + i * (pw + gap)
                mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=56, fill=255)
                canvas.paste(Image.new('RGB', im.size, (178, 192, 181)), (x + 8, pad + 12), mask); canvas.paste(im, (x, pad), mask)
            buf = io.BytesIO(); canvas.save(buf, 'PNG'); save(buf.getvalue(), name, width=width)
        snap = lambda q: Image.open(io.BytesIO(q.screenshot())).convert('RGB')
        c = b.new_context(viewport={'width': 390, 'height': 664}, device_scale_factor=2, is_mobile=True, has_touch=True); local_fonts(c)      # a phone's screen with the browser's bars showing
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#sandbox'); q.wait_for_timeout(900); q.evaluate("Coach.hush(); render(); SbLive.stop()")      # (the band's board plays: the picture is of its first position)
        menu = [snap(q)]; q.tap('[data-sbsec="open"]'); q.evaluate("SbLive.stop()"); q.wait_for_timeout(300); menu.append(snap(q)); q.tap('[data-sbsec="open"]'); q.wait_for_timeout(200)
        phones_png(menu, 'phone-menu.png', 1200)
        three = []
        for game in range(12):
            q.evaluate("S.drill = S.sbState = null; SB_STATE.w.scope = SB_STATE.b.scope = 'all'; SB_STATE.w.odds = SB_STATE.b.odds = 'real'; go('sandbox'); sbStart()"); q.wait_for_timeout(2400); q.evaluate("Coach.hush()")
            slip = None
            for _ in range(200):
                st = q.evaluate("({state: S.drill.state, busy: S.drill.busy, mine: myTurnAt(S.drill.node), n: S.drill.hist.length, why: !!S.drill.why})")
                if st['state'] == 'done': break
                if st['busy'] or not st['mine']: q.wait_for_timeout(200); continue
                exp = q.evaluate("sbMyKids(sbAt(S.drill)).map(c => N[c].u)")
                if slip is None and st['n'] > 5:
                    wrong = [m for m in q.evaluate("DATA.legal[String(S.drill.node)] || []") if m not in exp and len(m) == 4]
                    if wrong:
                        q.evaluate(f"tryMove('{wrong[0][:2]}', '{wrong[0][2:4]}')"); q.wait_for_function("S.drill.why && S.drill.why.eng !== undefined", timeout=20000); q.wait_for_timeout(500)
                        slip = snap(q); continue
                q.evaluate(f"tryMove('{exp[0][:2]}', '{exp[0][2:4]}')"); q.wait_for_timeout(300)
            if slip is not None and q.evaluate("S.drill.hist.length") >= 11 and q.evaluate("pageY()") == 0: break
        for _ in range(120):
            if q.evaluate('!!(EngineUI.r && EngineUI.r.done)'): break
            q.wait_for_timeout(250)
        q.evaluate("Coach.hush(); document.querySelectorAll('#lvup,.lvfloat').forEach(e => e.remove())"); settle(q, 400); three = [slip, snap(q)]
        q.evaluate("document.querySelector('.donebox [data-sbslip]').click()"); q.wait_for_timeout(900); q.evaluate("pageTo(0, 'auto')"); settle(q, 300); three.append(snap(q))
        phones_png(three, 'phone-board.png', 1600)
        c.close()

        # The set-up board (Flip the board under it, the way back over the panel), and a finished game stepped back to the
        # move that slipped: both moves on the board and the coach's word over the report
        c = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#sandbox'); q.wait_for_timeout(900); q.evaluate("Coach.hush(); useSide('w'); sbSetupStart()"); q.wait_for_timeout(400)
        for u in ('e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4'):
            q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(250)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 400)
        box = q.evaluate("(() => { const a = document.querySelector('#sbg .bcol').getBoundingClientRect(), z = document.querySelector('#sbg .ccol').getBoundingClientRect(), u = document.querySelector('#sbg .upbar').getBoundingClientRect(); return [a.left - 24, Math.max(0, Math.min(a.top, u.top) - 20), z.right + 24, Math.min(innerHeight, Math.max(a.bottom, z.bottom) + 24)]; })()")
        save(q.screenshot(), 'setup.png', width=1300, crop=tuple(round(v * 2) for v in box))
        for game in range(12):
            q.evaluate("S.drill = S.sbState = null; sbSetFrom(null); SB_STATE.w.scope = SB_STATE.b.scope = 'all'; go('sandbox'); sbStart()"); q.wait_for_timeout(900); slipped = False
            for _ in range(200):
                st = q.evaluate("({state: S.drill.state, busy: S.drill.busy, mine: myTurnAt(S.drill.node), n: S.drill.hist.length})")
                if st['state'] == 'done': break
                if st['busy'] or not st['mine']: q.wait_for_timeout(200); continue
                exp = q.evaluate("sbMyKids(sbAt(S.drill)).map(c => N[c].u)")
                if not slipped and st['n'] > 6:
                    wrong = [m for m in q.evaluate("DATA.legal[String(S.drill.node)] || []") if m not in exp and len(m) == 4]
                    if wrong: q.evaluate(f"tryMove('{wrong[0][:2]}', '{wrong[0][2:4]}')"); q.wait_for_function("S.drill.why && S.drill.why.eng !== undefined", timeout=20000); q.wait_for_timeout(300); slipped = True; continue
                q.evaluate(f"tryMove('{exp[0][:2]}', '{exp[0][2:4]}')"); q.wait_for_timeout(300)
            if slipped and q.evaluate("S.drill.hist.length") >= 11: break
        q.evaluate("document.querySelector('.donebox [data-sbslip]').click()"); q.wait_for_timeout(900)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500); save(q.screenshot(), 'slip-back.png')
        c.close()

        # The way back over the panel: the board with the engine, opened from a finished practice game
        c = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#sandbox'); q.wait_for_timeout(900)
        q.evaluate("Coach.hush(); SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; SB_STATE.w.odds = SB_STATE.b.odds = 'real'; sbStart()"); q.wait_for_timeout(900)
        for _ in range(200):
            st = q.evaluate("({state: S.drill.state, busy: S.drill.busy, mine: myTurnAt(S.drill.node)})")
            if st['state'] == 'done': break
            if st['busy'] or not st['mine']: q.wait_for_timeout(200); continue
            u = q.evaluate("N[sbMyKids(sbAt(S.drill))[0]].u"); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(300)
        for _ in range(120):
            if q.evaluate('!!(EngineUI.r && EngineUI.r.done)'): break
            q.wait_for_timeout(250)
        q.evaluate("(() => { let m = legalFor(); if (!m.length){ sbView(-1); m = legalFor(); } const u = m[0]; sbEndTry(u.slice(0, 2), u.slice(2, 4)); })()"); q.wait_for_timeout(600)      # (a line that ends in mate: a move back first)
        for _ in range(120):
            if q.evaluate('!!(EngineUI.r && EngineUI.r.done)'): break
            q.wait_for_timeout(250)
        q.evaluate("window.scrollTo(0, 0); Coach.hush()"); settle(q, 500); save(q.screenshot(), 'wayback.png')
        c.close()
        # A unit's last step: the Italian's steps done and two of its five lines won, each line ticked as it is won
        c = b.new_context(viewport={'width': 1280, 'height': 860}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#course'); q.wait_for_timeout(900)
        q.evaluate("""(() => { const U = UNIT['w-italian'], now = Date.now(); Prog.d.course = {u: {}, seen: {}}; const p = upW(U.id);
          U.walk.forEach((w, k) => { p['w' + k] = p['d' + k] = now; }); U.lessons.forEach(l => Prog.d.course.seen[l] = now);
          U.lines.slice(0, 2).forEach(id => { p['g:' + id] = now; }); p.spar = 2; p.sparGames = 3; Prog.d.lvl = Level.n(); Prog.save(); Coach.hush(); openUnit(U.id); })()""")
        q.wait_for_timeout(600); q.evaluate("Coach.hush(); document.querySelectorAll('#lvup, .xpf').forEach(e => e.remove()); pageTo(0, 'auto')"); settle(q, 400)
        bottom = q.evaluate("(() => { const s = document.querySelector('.step.next') || document.querySelector('ol.steps'); return s.getBoundingClientRect().bottom + pageY() + 28; })()")
        full = q.screenshot(full_page=True); w, h = Image.open(io.BytesIO(full)).size
        save(full, 'unit-games.png', crop=(0, 0, w, min(h, round(bottom * 2))))
        c.close()
        # A checkmate on the board with the engine: the bar filled with White, the words under the board, and the label
        # over Flip the board with its key
        c = b.new_context(viewport={'width': 1280, 'height': 860}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#course'); q.wait_for_timeout(900); q.evaluate("Coach.hush()")
        q.evaluate("exploreFrom(START_FEN, {pre: ['e2e4', 'e7e5', 'f1c4', 'b8c6', 'd1h5', 'g8f6', 'h5f7'], title: 'Mate'})")
        q.wait_for_function("document.getElementById('xeval').innerText.includes('Checkmate')", timeout=30000); q.evaluate("Coach.hush()"); settle(q, 500)
        q.hover('#xFlip'); q.wait_for_timeout(900)
        box = q.evaluate("""(() => { const r = ['#xbar', '#xb', '.controls', '#xeval', '#tipbox'].map(s => document.querySelector('#view ' + s) || document.querySelector(s)).filter(Boolean).map(e => e.getBoundingClientRect());
          return [Math.min(...r.map(x => x.left)) - 20, Math.min(...r.map(x => x.top)) - 20, Math.max(...r.map(x => x.right)) + 20, Math.max(...r.map(x => x.bottom)) + 20]; })()""")
        save(q.screenshot(), 'board-mate.png', width=1100, crop=tuple(round(v * 2) for v in box))
        # Help: the sheet with one question opened, the arrows with a swatch of each colour
        q.mouse.move(1279, 859); q.evaluate("Help.open()"); q.wait_for_timeout(300)
        q.evaluate("[...document.querySelectorAll('#helpPanel .hq')].find(d => d.querySelector('summary').innerText.includes('arrows')).open = true; document.activeElement.blur()"); q.wait_for_timeout(300)
        box = q.evaluate("(() => { const r = document.getElementById('helpPanel').getBoundingClientRect(); return [r.left, r.top, r.right, Math.min(r.bottom, innerHeight)]; })()")
        save(q.screenshot(), 'help.png', width=1100, crop=tuple(round(v * 2) for v in box))
        c.close()
        # Your book: the Queen's Gambit added beside the e-pawn, the e-pawn's openings switched off while it is learnt,
        # the Slav unfolded to its lessons and one lesson to its lines, a few of them played
        c = b.new_context(viewport={'width': 1280, 'height': 1000}, device_scale_factor=2); local_fonts(c)
        c.add_init_script("localStorage.setItem('playbook-packs', JSON.stringify({whiteQG: 'qg'}))")
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#book'); q.wait_for_function("typeof Lines !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(900)
        q.evaluate("""(() => { const now = Date.now(), D = 864e5; Prog.d.packs = {whiteQG: 'qg', updated: now};
          const T = Lines.tree('w').T, slav = T.find(x => x.C.id === 'qgslav'), ids = Lines.linesOf(slav).map(l => l.id);
          ids.slice(0, 9).forEach((id, k) => Prog.d.lines[id] = {box: k < 4 ? 3 : 1, seen: 3, clean: k < 4 ? 3 : 1, last: now - D, due: now + 3 * D, v: VER[id] || 1});
          Prog.d.lines[ids[9]] = {box: 0, seen: 2, clean: 0, last: now - D, due: now - 1, sl: {9: 1}, v: VER[ids[9]] || 1};
          Lines.set(T.filter(x => !/^qg/.test(x.C.id)).map(x => [x.key, false]));
          S.bkOpen = {[slav.key]: true, [slav.les.find(y => y.lines.length > 1).L.id]: true}; Prog.d.lvl = Level.n(); Prog.save(); Badges.queue = []; go('course'); go('book'); Coach.hush(); })()"""); q.wait_for_timeout(500)
        q.evaluate("Coach.hush(); document.querySelectorAll('#lvup, .xpf').forEach(e => e.remove()); document.querySelector('#toast').hidden = true; document.querySelector('[data-bkopen=\"c:w:qgslav\"]').scrollIntoView({block: 'start'}); pageBy(-284)"); q.wait_for_timeout(300); q.mouse.move(1279, 999)
        save(q.screenshot(), 'book.png')
        c.close()
        # Mini games: the three games (mini.png), Light or dark? in play on its blank board (mini-colours.png) and a miss
        # in it as it lands on the clock (mini-miss.png), Find the square from Black's side after a miss (mini-find.png),
        # Follow the piece in the dark (mini-follow.png), the end of a run (mini-end.png), a miss with Colour flash on and
        # the dock of settings at the foot of the panel (mini-settings.png), and the settings as a phone's sheet
        # (mini-phone-settings.png); Find the square in Practice, its letters and numbers on (mini-practice.png); Follow the
        # piece with the knight picked (mini-knight.png); the board's trainer: its page with a square's card
        # (mini-learn.png), a step's picture (mini-learn-step.png), a miss with its reason (mini-learn-miss.png) and a round
        # by heart on a phone (mini-learn-phone.png). What is dealt comes from a seeded generator, and a miss is held still at one moment
        # of it, so the pictures stay the same.
        c = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#mini'); q.wait_for_function("typeof Mini !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(900)
        q.evaluate("""(() => { const now = Date.now() - 864e5;
          Prog.d.mg = {colours: {n: 6, ok: 4, best: 14, row: 11, at: now, r: Array(64).fill(2), w: Array(64).fill(0)}, find: {n: 4, ok: 2, best: 13, row: 7, at: now, r: Array(64).fill(1), w: Array(64).fill(0)},
            follow: {n: 3, ok: 1, best: 11, row: 6, at: now, r: [9, 7, 4, 6], w: [1, 3, 5, 2]},
            learn: {s: {files: 1, ranks: 1, centre: 1, white: 1, black: 1, turned: 1, corner: 1}, ok: 7, at: now, nm: Array.from({length: 64}, (_, i) => i < 32 ? 3 : i < 46 ? 2 : i < 54 ? 1 : 0),
              cl: Array.from({length: 64}, (_, i) => [27, 28, 35, 36, 0, 7, 56, 63, 9, 18, 45, 54, 14, 21, 42, 49].includes(i) ? 3 : (i * 5) % 7 < 2 ? 1 : 0)}};
          for (const [i, n] of [[9, 3], [50, 2], [38, 2], [14, 1], [57, 1]]) Prog.d.mg.colours.w[i] = n;
          for (const [i, n] of [[6, 3], [62, 2], [15, 2], [49, 1], [1, 1], [57, 2]]) Prog.d.mg.find.w[i] = n;
          Prog.d.lvl = Level.n(); Prog.save(); Badges.queue = []; ['', '-colours', '-find', '-follow', '-learn'].forEach(k => Coach.mark('tab-mini' + k));
          let a = 20261227; Mini.rand = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
          setSetting('mv', 'x'); Mini.flipNext = false; go('mini'); Coach.hush(); })()""")

        def clean():
            q.evaluate("Coach.hush(); Badges.queue = []; document.querySelectorAll('#lvup, .xpf, .burst').forEach(e => e.remove()); document.querySelector('#toast').hidden = true"); q.mouse.move(1279, 799)

        def at(i):
            return q.evaluate("(i) => { const r = document.getElementById('mnb').getBoundingClientRect(), [x, y] = Mini.sq(i, S.mg.flip); return [r.left + (x + 50) / 800 * r.width, r.top + (y + 50) / 800 * r.height]; }", i)

        def ans(ok=True):
            q.wait_for_function("!S.mg.hold && performance.now() >= S.mg.lock && performance.now() - S.mg.asked >= Mini.GAP", timeout=6000)      # a question takes no answer in its first moments
            g = q.evaluate("S.mg.id")
            if g == 'colours': q.click('.mnans.' + q.evaluate("(ok) => (Mini.dark(S.mg.sq) === ok ? 'd' : 'l')", ok))
            elif g == 'follow': q.click('.mnans.' + q.evaluate("(ok) => (Mini.reach(S.mg.pc, S.mg.at).includes(S.mg.tg) === ok ? 'y' : 'n')", ok))
            else: q.mouse.click(*at(q.evaluate("(ok) => ok ? S.mg.sq : (S.mg.sq + 9) % 64", ok)))
            q.wait_for_timeout(90)

        def free():
            q.wait_for_function("performance.now() >= S.mg.lock", timeout=6000); q.wait_for_timeout(80)

        def miss(at):
            # a wrong answer, held still `at` milliseconds after it lands on the clock: the timers that would clear it
            # away are kept back, and everything that moves is set to that moment
            q.evaluate("(() => { const st = window.setTimeout; window.__st = st; window.setTimeout = (f, ms, ...a) => st(f, ms > 300 ? 6e5 : ms, ...a); })()")
            ans(False); q.wait_for_selector('#mnfx .mntag', state='attached', timeout=3000)
            q.evaluate("""(t) => { for (const a of document.getAnimations()){ const el = a.effect && a.effect.target; if (!el) continue;
              if (el.closest('#mnfx') || el.closest('#mnb') || el.id === 'mnClock' || el.id === 'mnRow' || el.closest('.mnact')){ a.pause(); a.currentTime = el.closest('.mnfl') ? t : (a.effect.getTiming().delay || 0) + t; } }      // (a flash's delay is how long it stays whole: it is held there, not past it)
              window.setTimeout = window.__st; clearInterval(Mini.T); Mini.T = 0; }""", at)

        def play(g):
            q.evaluate("(g) => { Mini.open(g); Coach.hush(); }", g); q.wait_for_function("S.mg && S.mg.state === 'armed'"); q.wait_for_timeout(300)
        q.evaluate("Mini.Demo.stop(); render(); Mini.Demo.stop()")      # (the cards' boards play; the picture is of each game's own still)
        clean(); settle(q, 300); save(q.screenshot(), 'mini.png')
        play('colours')
        for _ in range(5): ans()
        q.evaluate("S.mg.end = performance.now() + 21400"); clean(); settle(q, 300); save(q.screenshot(), 'mini-colours.png')
        q.evaluate("S.mg.end = performance.now() + 21400"); miss(150); clean(); save(q.screenshot(), 'mini-miss.png')
        q.evaluate("Mini.leave()"); q.wait_for_timeout(300)
        play('find')                               # Both started from White's side just now, so this run starts from Black's
        for _ in range(4): ans()
        q.evaluate("S.mg.end = performance.now() + 22800"); miss(170); clean(); save(q.screenshot(), 'mini-find.png')
        q.evaluate("Mini.leave()"); q.wait_for_timeout(300)
        play('follow')
        for _ in range(5): ans(); free()
        q.wait_for_function("S.mg.hid", timeout=4000); q.evaluate("S.mg.end = performance.now() + 31200"); clean(); settle(q, 500); save(q.screenshot(), 'mini-follow.png')
        for k in range(7):
            ans(k != 3); free()
        q.evaluate("S.mg.end = performance.now() + 50"); q.wait_for_function("S.mg && S.mg.state === 'done'", timeout=4000); q.wait_for_timeout(1900)
        clean(); settle(q, 400); save(q.screenshot(), 'mini-end.png')
        q.evaluate("Mini.leave(); setSetting('mv', 'w'); setSetting('mf', true)"); q.wait_for_timeout(300)
        play('find'); q.wait_for_timeout(900)              # (Colour flash is on: the board is ready, with nothing flashing)
        for _ in range(6): ans()
        q.wait_for_timeout(800)                            # (the right answers' flashes have gone: the miss's two squares stand alone)
        q.evaluate("S.mg.end = performance.now() + 19600"); miss(170); clean(); save(q.screenshot(), 'mini-settings.png')
        q.evaluate("Mini.fxClear(); Mini.leave(); setSetting('mf', false); setSetting('mp', 'find')"); q.wait_for_timeout(300)
        play('find')
        for _ in range(5): ans()
        q.evaluate("S.mg.end = performance.now() + 20500"); clean(); settle(q, 500); save(q.screenshot(), 'mini-practice.png')
        q.evaluate("Mini.leave(); setSetting('mp', ''); setSetting('fp', 'n'); Prog.d.mg['follow-n'] = {n: 4, ok: 2, best: 14, row: 8, at: Date.now() - 864e5, r: [19, 14], w: [2, 6]}; Prog.save(); Badges.queue = []"); q.wait_for_timeout(300)
        play('follow')
        for _ in range(2): ans(); free()
        q.evaluate("S.mg.end = performance.now() + 38000"); clean(); settle(q, 500); save(q.screenshot(), 'mini-knight.png')
        q.evaluate("Mini.leave(); setSetting('fp', 'a'); Mini.open('learn'); Squares.look.sq = 38; render()"); q.wait_for_timeout(400)
        clean(); settle(q, 400); save(q.screenshot(), 'mini-learn.png')
        q.evaluate("Squares.begin('files')"); q.wait_for_timeout(350); clean(); settle(q, 300); save(q.screenshot(), 'mini-learn-step.png')
        q.evaluate("Squares.begin('count'); Squares.start()"); q.wait_for_timeout(300)

        def lans(pg, ok=True, tap=False):
            pg.wait_for_function("S.ml && S.ml.ph === 'ask' && !S.ml.shown && performance.now() >= S.ml.lock && performance.now() - S.ml.asked >= Mini.GAP", timeout=6000)
            sel = '.mnans.' + pg.evaluate("(ok) => (Mini.dark(S.ml.q.sq) === ok ? 'd' : 'l')", ok); (pg.tap if tap else pg.click)(sel); pg.wait_for_timeout(90)
        for _ in range(4): lans(q)
        lans(q, False); q.wait_for_function("S.ml.ph === 'miss'"); clean(); settle(q, 400); save(q.screenshot(), 'mini-learn-miss.png')
        c.close()
        c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#mini'); q.wait_for_function("typeof Mini !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(900)
        q.evaluate("""(() => { ['', '-colours', '-find', '-follow', '-learn'].forEach(k => Coach.mark('tab-mini' + k)); let a = 20261228; Mini.rand = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
          setSetting('mv', 'x'); setSetting('mf', true); Mini.flipNext = false; Mini.open('colours'); Coach.hush(); })()"""); q.wait_for_function("S.mg && S.mg.state === 'armed'"); q.wait_for_timeout(400)
        q.tap('#mnSet'); q.wait_for_timeout(400)
        q.evaluate("Coach.hush(); document.querySelector('#toast').hidden = true; for (const a of document.getAnimations()){ const el = a.effect && a.effect.target; if (el && el.closest('.mnric')){ a.pause(); a.currentTime = 560; } }")
        q.evaluate('document.fonts.ready'); q.wait_for_timeout(300); save(q.screenshot(), 'mini-phone-settings.png', width=780)
        q.evaluate("""(() => { Mini.sheetClose(); setSetting('mf', false); const R = Squares.recW(); R.s = {files: 1, ranks: 1, centre: 1, white: 1, black: 1, turned: 1, corner: 1, count: 1, home: 1, near: 1, middle: 1, names: 1}; R.ok = 12; R.nm = Array(64).fill(3);
          R.cl = Array.from({length: 64}, (_, i) => (i * 5) % 9 < 5 ? 3 : (i * 5) % 9 < 7 ? 2 : 1); R.at = Date.now(); Prog.save(); Badges.queue = []; Mini.open('learn'); Squares.begin('colours'); Squares.start(); Coach.hush(); })()"""); q.wait_for_timeout(400)
        for _ in range(6): lans(q, True, True)
        q.wait_for_timeout(500); q.evaluate("Coach.hush(); document.querySelectorAll('#lvup, .xpf, .burst').forEach(e => e.remove()); document.querySelector('#toast').hidden = true"); q.evaluate('document.fonts.ready'); q.wait_for_timeout(300); save(q.screenshot(), 'mini-learn-phone.png', width=780)
        c.close()
        # A mini game on a phone is the screen (mini-phone.png): Find the square under way, a miss as it lands, and the
        # end of a run, none with a header or a bar. Then the bar of four tabs and More, shut and open (phone-more.png).
        c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#mini'); q.wait_for_function("typeof Mini !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(900)
        q.evaluate("""(() => { ['', '-colours', '-find', '-follow', '-learn'].forEach(k => Coach.mark('tab-mini' + k)); let a = 20261229; Mini.rand = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
          Prog.d.mg = {find: {n: 4, ok: 2, best: 13, row: 7, at: Date.now() - 864e5, r: Array(64).fill(1), w: Array(64).fill(0)}}; Prog.d.lvl = Level.n(); Prog.save(); Badges.queue = [];
          setSetting('mv', 'w'); setSetting('mf', false); setSetting('hv', false); Mini.flipNext = false; Coach.hush(); })()""")
        pclean = lambda: (q.evaluate("Coach.hush(); Badges.queue = []; document.querySelectorAll('#lvup, .xpf, .burst').forEach(e => e.remove()); document.querySelector('#toast').hidden = true"), q.evaluate('document.fonts.ready'), q.wait_for_timeout(250))
        three = []
        play('find')
        for _ in range(6): ans()
        q.evaluate("S.mg.end = performance.now() + 19300"); q.wait_for_timeout(700); pclean(); three.append(snap(q))
        q.evaluate("S.mg.end = performance.now() + 19300"); miss(170); pclean(); three.append(snap(q))
        q.evaluate("Mini.fxClear(); Mini.leave()"); q.wait_for_timeout(300)
        play('find')
        for k in range(15): ans(k not in (6, 11))
        q.evaluate("S.mg.end = performance.now() + 50"); q.wait_for_function("S.mg && S.mg.state === 'done'", timeout=4000); q.wait_for_timeout(1900); pclean(); three.append(snap(q))
        phones_png(three, 'mini-phone.png', 1600)
        q.evaluate("Mini.leave(); Coach.mark('tab-course'); go('course'); Coach.hush()"); q.wait_for_timeout(500); pclean()
        two = [snap(q)]; q.tap('#moreBtn'); q.wait_for_timeout(450); two.append(snap(q)); phones_png(two, 'phone-more.png', 1200)
        c.close()
        # The Analysis tab (analysis.png): the Englund Gambit as the Queen's Gambit holds it, after the knight that shuts
        # the queen in: what Black plays there, likeliest first, as rows and as blue arrows, and the lines from the position
        c = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#course'); q.wait_for_function("typeof Lab !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(700)
        q.evaluate("setPack('whiteQG', 'qg')"); q.wait_for_timeout(1200); q.wait_for_function("typeof Lab !== 'undefined' && typeof COURSE !== 'undefined' && typeof go === 'function'"); q.wait_for_timeout(700)
        q.evaluate("Coach.mark('tab-analysis'); Coach.mark('tab-course'); go('analysis')"); q.wait_for_timeout(500)
        for u in 'd2d4 e7e5 d4e5 b8c6 g1f3 d8e7 c1f4 e7b4 f4d2 b4b2 b1c3'.split(): q.evaluate(f"exPush('{u}', true)"); q.wait_for_timeout(110)
        q.wait_for_timeout(500); clean(); settle(q, 400); save(q.screenshot(), 'analysis.png')
        c.close()
        # Quizzes (quizzes.png: pick a side; quiz-opening.png: an opening's variations, their quizzes with the best marks,
        # and Final exam at the foot; quiz-card.png: the report card of a sitting with two slips; quiz-phone.png: the two
        # colours, a line being played and the card on a phone)
        MARKS = """(() => { const now = Date.now(), put = (k, p, n) => { Prog.d.qz[k] = [p, n || 1, now, p]; }; Prog.d.qz = {};
          const W = Qz.cat('w'), it = W.ops[0], ks = it.vars.flatMap(v => v.quizzes.map(q => q.key)), ps = [100, 96, 91, 88, 84, 93, 78, 97, 71, 86, 90, 64];
          ks.slice(0, 12).forEach((k, i) => put(k, ps[i % ps.length], 1 + i % 3)); it.vars.filter(v => v.exam).slice(0, 2).forEach((v, i) => put(v.exam.key, [92, 76][i], 2)); put(it.exam.key, 88, 1);
          W.ops.slice(1, 4).forEach((o, j) => o.vars.flatMap(v => v.quizzes).slice(0, 3 - j).forEach((x, i) => put(x.key, [94, 85, 73][(i + j) % 3])));
          Qz.cat('b').ops.slice(0, 2).forEach((o, j) => o.vars.flatMap(v => v.quizzes).slice(0, 4 - 2 * j).forEach((x, i) => put(x.key, [89, 100, 81, 95][i])));
          Prog.d.lvl = Level.n(); Prog.save(); Badges.queue = []; ['quizzes', 'course', 'drill'].forEach(k => Coach.mark('tab-' + k)); Coach.hush(); })()"""
        CARD = """(() => { const k = Qz.cat('w').ops[0].vars.find(v => v.quizzes.length > 1).quizzes[1].key, f = Qz.find(k), ids = f.ids.slice(), res = ids.map((id, i) => ({id, n: 4 + (i * 3) % 5, slips: i === 2 || i === 6 ? 1 : 0, c: i === 2 ? .9 : i === 6 ? 1.6 : 0, twice: i === 6, mark: i === 2 ? .7 : i === 6 ? .33 : 1}));
          const T = {key: k, s: 'w', ch: f.ch, kind: 'quiz', name: f.name, sub: f.sub, ids, k: ids.length, res}, sc = Qz.score(T), old = Prog.d.qz[k] ? Prog.d.qz[k][0] : null;
          T.done = Object.assign(sc, {g: Qz.letter(sc.pct), old: 84, first: false, best: sc.pct > 84, exam: false, pass: true}); Prog.d.qz[k] = [Math.max(sc.pct, 84), 2, Date.now(), sc.pct]; Prog.save(); Badges.queue = [];
          S.qz = {s: 'w', ch: f.ch}; S.view = 'quizzes'; Qz.cardOn = true; Qz.fresh = k; render(); Qz.card(T); })()"""
        c = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#course'); q.wait_for_function("typeof Qz !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(700)
        q.evaluate(MARKS); q.evaluate("go('quizzes')"); q.wait_for_selector('.qzduel'); q.wait_for_timeout(5200); clean(); settle(q, 300); save(q.screenshot(), 'quizzes.png')
        q.evaluate("Qz.go('w', Qz.cat('w').ops[0].id)"); q.wait_for_selector('.qztiles'); q.wait_for_timeout(700); clean(); settle(q, 300); save(q.screenshot(full_page=True), 'quiz-opening.png')
        q.evaluate(CARD); q.wait_for_function("document.getElementById('qzcard').classList.contains('graded')", timeout=8000)
        q.evaluate("document.getElementById('qzPaper').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true}))"); q.wait_for_timeout(1900); q.evaluate('document.fonts.ready'); save(q.screenshot(), 'quiz-card.png')
        c.close()
        c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#course'); q.wait_for_function("typeof Qz !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(700)
        pclean = lambda: (q.evaluate("Coach.hush(); Badges.queue = []; document.querySelectorAll('#lvup, .xpf').forEach(e => e.remove()); document.querySelector('#toast').hidden = true"), q.evaluate('document.fonts.ready'), q.wait_for_timeout(250))
        q.evaluate(MARKS); q.evaluate("go('quizzes')"); q.wait_for_selector('.qzduel'); q.wait_for_timeout(5200); pclean(); three = [snap(q)]
        q.evaluate("(() => { let x = 7; Qz.rand = () => (x = (x * 16807) % 2147483647) / 2147483647; const k = Qz.cat('w').ops[0].vars.find(v => v.quizzes.length > 1).quizzes[1].key; Qz.open(k); })()"); q.wait_for_function("S.qzs && S.drill && S.drill.qz")
        for line in range(3):
            for _ in range(400):
                st = q.evaluate("(() => { const D = S.drill; return !D || !D.qz ? 'gone' : D.qzEnd ? 'end' : (D.busy || D.intro || D.pv !== undefined) ? 'wait' : 'go'; })()")
                if st in ('gone', 'end'): break
                if st == 'wait': q.wait_for_timeout(60); continue
                if line == 2 and q.evaluate("S.drill.i - S.drill.s0") >= 2: break
                u = q.evaluate("expectedMove()[0]"); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(130)
            if line < 2: q.wait_for_function("S.qzs && S.drill && S.drill.qz && !S.drill.qzEnd && !S.drill.busy && !S.drill.intro", timeout=9000)
        q.wait_for_timeout(700); pclean(); three.append(snap(q))
        q.evaluate("Qz.drop()"); q.evaluate(CARD); q.wait_for_function("document.getElementById('qzcard').classList.contains('graded')", timeout=8000)
        q.evaluate("document.getElementById('qzPaper').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true}))"); q.wait_for_timeout(1900); q.evaluate('document.fonts.ready'); three.append(snap(q))
        phones_png(three, 'quiz-phone.png', 1600)
        c.close()
        # Train's game (train-game.png: the end of a session over four known lines, one slip)
        c = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#course'); q.wait_for_function("typeof Train !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(700)
        q.evaluate("""(() => { const now = Date.now(), D = 864e5; if (packOf('whiteQG') !== 'qg') setPack('whiteQG', 'qg');
          const ch = BOOKS.w.chapters[0].id; bookLines('w').filter(x => x.ch === ch).forEach((x, k) => Prog.d.lines[x.id] = {box: 1 + (k % 2), seen: 3, clean: 3, last: now - 2 * D, due: now - 1, g: [100, 100, 100], v: VER[x.id] || 1});
          delete Prog.d.tg; Prog.d.lvl = 99; Prog.save(); Badges.queue = []; ['course', 'drill'].forEach(k => Coach.mark('tab-' + k)); Coach.mark('train'); Coach.mark('train-tree'); Coach.hush(); })()""")
        q.reload(); q.wait_for_function("typeof Train !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(700)
        free = "S.drill && !S.drill.busy && !S.drill.intro && S.drill.state === 'play'"
        q.evaluate("""(() => { useSide('w'); const ch = BOOKS.w.chapters[0].id, ids = bookLines('w').filter(x => x.ch === ch).map(x => x.id).sort((a, b) => LINES[b].n.length - LINES[a].n.length || (a < b ? -1 : 1)).slice(0, 4);
          Train.start({s: 'w', spot: Train.meet(ids), ids, from: 'home', title: 'The Italian'}); })()""")
        k = 0
        for _ in range(4000):
            st = q.evaluate("(() => { const D = S.drill, T = S.trs; if (!T) return 'none'; if (Train.done()) return 'end'; if (!D) return 'wait'; if (D.state === 'done') return 'branch'; return D.busy || D.intro || D.pv !== undefined ? 'wait' : 'move'; })()")
            if st in ('none', 'end'): break
            if st == 'wait': q.wait_for_timeout(40); continue
            if st == 'branch': q.evaluate("document.getElementById('trNext').click()"); q.wait_for_timeout(80); continue
            if k == 3:
                bad = q.evaluate("(() => { const ex = expectedMove()[0]; return legalFor().find(u => u !== ex && u.slice(0, 2) !== ex.slice(0, 2)); })()"); q.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); q.wait_for_timeout(500)
            u = q.evaluate("expectedMove()[0]"); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(60); k += 1
        q.wait_for_timeout(1600); q.evaluate("Coach.hush(); document.querySelectorAll('.xpf, .burst').forEach(e => e.remove())"); settle(q, 300); save(q.screenshot(), 'train-game.png')
        c.close()
        # Tactics (tactics.png: the page; tactics-item.png: a shot found, with what it was; tactics-gift.png: the Greek
        # gift's page; tactics-blitz.png: the blitz under way) and the new Train session (train-new.png: a branch that opens
        # on the other side's new answer; train-gift.png: a gift caught in the middle of a branch)
        c = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#course'); q.wait_for_function("typeof Tac !== 'undefined' && typeof COURSE !== 'undefined' && !!N"); q.wait_for_timeout(700)
        SEEDR = "(() => { let a = 424242; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; Tac.rand = r; Train.rand = r; })()"
        q.evaluate("""(() => { const now = Date.now(), D = 864e5; ['course', 'drill', 'train', 'train-tree', 'tactics', 'tactics-gift'].forEach(k => Coach.mark('tab-' + k));
          const P = Tac.pool().sort((a, b) => Tac.weight(b) - Tac.weight(a)); P.slice(0, 140).forEach((x, k) => { if (k % 9 === 4) Prog.d.tac = Prog.d.tac || {p: {}}; (Prog.d.tac = Prog.d.tac || {p: {}}).p[x.i] = k % 9 === 4 ? [2, 0, now - D, 0, now] : [2, 2, now - 2 * D, 2, now + (k % 4 ? 2 : -1) * D]; });
          Tac.gifts('back').slice(0, 3).concat(Tac.gifts('side').slice(0, 1)).forEach(x => Prog.d.tac.p[x.i] = [1, 1, now - D, 1, now + D]); Prog.d.tac.bz = [14, 6, now - D];
          const ch = BOOKS.w.chapters[0].id; useSide('w'); bookLines('w').filter(x => x.ch === ch).forEach((x, k) => Prog.d.lines[x.id] = {box: 1 + (k % 2), seen: 3, clean: 3, last: now - 2 * D, due: now - 1, g: [100, 100, 100], v: VER[x.id] || 1});
          Prog.d.lvl = 99; Prog.save(); Badges.queue = []; Coach.hush(); })()""")
        q.evaluate(SEEDR); q.evaluate("S.tr = null; S.tac = {pg: 'home'}; go('drill')"); settle(q, 500); q.evaluate("Coach.hush(); document.querySelectorAll('.xpf').forEach(e => e.remove())"); save(q.screenshot(), 'tactics.png')
        free = "S.drill && !S.drill.busy && !S.drill.intro && S.drill.state === 'play'"
        q.evaluate("(() => { const x = Tac.pool(x => x.k === 's' && !x.bk && x.t === 'fork' && x.l.split(' ').length === 3 && x.s === 'w').sort((a, b) => Tac.weight(b) - Tac.weight(a))[0], more = Tac.pick(Tac.pool()).filter(i => i !== x.i).slice(0, 7); Tac.start({mode: 'set', title: 'Tactics', ids: [x.i].concat(more)}); })()")
        for _ in range(12):
            q.wait_for_function("S.drill && (S.drill.state === 'done' || (" + free + "))", timeout=9000)
            if q.evaluate("S.drill.state") == 'done': break
            u = q.evaluate("expectedMove()[0]"); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(250)
        q.wait_for_function("!!EngineUI.host", timeout=9000); q.wait_for_timeout(2500); q.evaluate("Coach.hush(); document.querySelectorAll('.xpf').forEach(e => e.remove())"); settle(q, 300); save(q.screenshot(), 'tactics-item.png')
        q.evaluate("Tac.leave(); S.tac = {pg: 'gift'}; render()"); settle(q, 500); q.evaluate("Coach.hush()"); save(q.screenshot(), 'tactics-gift.png')
        q.evaluate(SEEDR); q.evaluate("Tac.blitz()")
        for k in range(7):
            k0 = q.evaluate("S.tcs.k")
            while q.evaluate("S.tcs.k") == k0:
                q.wait_for_function(free, timeout=9000); u = q.evaluate("expectedMove()[0]"); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(220)
        q.wait_for_function(free, timeout=9000); q.evaluate("S.tcs.left = 131000; Tac.paintBar(); Coach.hush(); document.querySelectorAll('.xpf').forEach(e => e.remove())"); settle(q, 200); save(q.screenshot(), 'tactics-blitz.png')
        # a session in Train: the branch that opens on a new answer, and a gift caught
        q.evaluate("Tac.leave(); S.tac = null; Tac.CV_ODDS = 1; Tac.CV_MAX = 1; delete Prog.d.tg;" + SEEDR)
        q.evaluate("""(() => { useSide('w'); const ch = BOOKS.w.chapters[0].id, root = CHAPTERS[ch].roots[0], xs = Tac.all('w').filter(x => x.k === 's' && !x.bk && x.ch === ch && x.t !== 'loose' && x.t !== 'mate' && Train.through(x.n).length >= 3).sort((a, b) => b.p - a.p), x = xs.find(x => ['fork', 'pin', 'disc'].includes(x.t)) || xs[0];
          const ids = Train.through(x.n).slice(0, 4); window.__steady = true; Train.start({s: 'w', spot: root, ids, from: 'home', title: 'The Italian'}); window.__steady = false; })()""")
        got_new = got_gift = False
        for _ in range(4000):
            st = q.evaluate("(() => { const D = S.drill, T = S.trs; if (!T) return 'none'; if (Train.done()) return 'end'; if (!D) return 'wait'; if (D.state === 'done') return 'branch'; if (D.cv && D.cv.over) return 'cvover'; return D.busy || D.intro || D.pv !== undefined ? 'wait' : 'move'; })()")
            if st in ('none', 'end') or (got_new and got_gift): break
            if st == 'wait': q.wait_for_timeout(40); continue
            if st == 'branch': q.evaluate("document.getElementById('trNext').click()"); q.wait_for_timeout(80); continue
            if st == 'cvover':
                if not got_gift: q.evaluate("Coach.hush(); document.querySelectorAll('.xpf').forEach(e => e.remove())"); settle(q, 250); save(q.screenshot(), 'train-gift.png'); got_gift = True
                q.evaluate("Tac.cvBack()"); q.wait_for_timeout(200); continue
            if not got_new and q.evaluate("!!(S.drill.dev && S.drill.dev.now === LINES[S.drill.id].n[S.drill.i]) && S.trs.k >= 1"):
                q.evaluate("Coach.hush(); document.querySelectorAll('.xpf').forEach(e => e.remove())"); settle(q, 250); save(q.screenshot(), 'train-new.png'); got_new = True
            u = q.evaluate("expectedMove()[0]"); q.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); q.wait_for_timeout(120)
        assert got_new and got_gift, ('the session had no new answer or no gift', got_new, got_gift)
        c.close()
        # The first pages as stages: a medal struck in a mini game (mini-medal.png), the Sandbox's stage (sandbox-stage.png)
        # and a clean game's stamp (sandbox-stamp.png). What moves is held at one moment: timers longer than a third of a
        # second wait, so the medal and the stamp stand where they were struck.
        c = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=2); local_fonts(c)
        q = c.new_page(); q.on('pageerror', lambda e: errors.append(str(e))); q.goto(app + '#course'); q.wait_for_function("typeof Mini !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(700)
        q.evaluate("""(() => { const now = Date.now(); Prog.d.mg = {find: {n: 6, ok: 3, best: 10, row: 8, at: now, r: Array(64).fill(1), w: Array(64).fill(0)}, colours: {n: 4, ok: 3, best: 27, row: 14, at: now, r: Array(64).fill(1), w: Array(64).fill(0)}};
          Prog.d.sb = {games: 2, clean: 2, slips: 0, seen: {}, run: [2, now], best: 2}; Prog.d.lvl = 99; Prog.save(); Badges.queue = []; ['', '-colours', '-find', '-follow', '-learn'].forEach(k => Coach.mark('tab-mini' + k)); Coach.mark('tab-sandbox'); Coach.mark('tab-course');
          let a = 20261231; Mini.rand = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
          setSetting('mv', 'w'); Coach.hush(); })()""")
        # (the moment is held: the one timer that would send the medal or the stamp on its way never fires)
        q.evaluate("""(() => { const held = f => function(...a){ const st = window.setTimeout; window.setTimeout = (fn, ms, ...r) => st(fn, ms > 300 ? 6e5 : ms, ...r); try { return f.apply(this, a); } finally { window.setTimeout = st; } };
          Mini.strike = held(Mini.strike); sbStamp = held(sbStamp); })()""")
        tidy = "Coach.hush(); Badges.queue = []; document.querySelectorAll('#lvup, .xpf, .burst').forEach(e => e.remove()); document.querySelector('#toast').hidden = true"
        q.evaluate("Mini.open('find')"); q.wait_for_function("S.mg && S.mg.state === 'armed'"); q.wait_for_timeout(300)
        for _ in range(12):
            q.wait_for_function("!S.mg.hold && performance.now() >= S.mg.lock && performance.now() - S.mg.asked >= Mini.GAP", timeout=6000); q.wait_for_timeout(40); q.evaluate("Mini.answer(S.mg.sq)")
        q.wait_for_function("!S.mg.hold && performance.now() >= S.mg.lock", timeout=6000); q.evaluate("S.mg.end = performance.now() + 50"); q.wait_for_function("S.mg && S.mg.state === 'done'", timeout=4000)
        q.wait_for_selector('#mnfx .mnstrike', state='attached', timeout=3000); q.wait_for_timeout(1200); q.evaluate(tidy); q.mouse.move(1279, 799); settle(q, 200); save(q.screenshot(), 'mini-medal.png')
        q.evaluate("document.querySelectorAll('.mnstrike').forEach(e => e.remove()); Mini.leave(); S.mini = null; SB_STATE.w.scope = SB_STATE.b.scope = 'all'; SB_STATE.w.odds = SB_STATE.b.odds = 'real'; go('sandbox')"); q.wait_for_timeout(500)
        q.evaluate("(() => { SbLive.stop(); const r = SbLive.build(), el = document.querySelector('.sbboard .sbfilm'); el.innerHTML = SbLive.pic(r[9]); })()"); q.evaluate(tidy); settle(q, 300); save(q.screenshot(), 'sandbox-stage.png')
        q.evaluate("SB_LAST = 'b'; sbStart()"); q.wait_for_timeout(500)
        for _ in range(900):
            st = q.evaluate("(() => { const D = S.drill; if (D.state === 'done') return 'done'; if (D.busy || D.intro || D.pv !== undefined || !myTurnAt(D.node)) return 'wait'; return 'go'; })()")
            if st == 'done': break
            if st == 'wait': q.wait_for_timeout(50); continue
            q.evaluate("(() => { const u = N[sbMyKids(sbAt(S.drill))[0]].u; tryMove(u.slice(0, 2), u.slice(2, 4)); })()"); q.wait_for_timeout(60)
        q.wait_for_selector('.sbstamp', state='attached', timeout=3000); q.wait_for_timeout(1000); q.evaluate(tidy); settle(q, 200); save(q.screenshot(), 'sandbox-stamp.png')
        c.close()
    finally:
        site.stop()
    b.close()
    if errors: sys.exit('page errors: ' + '; '.join(errors))
