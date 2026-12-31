"""Learn the board (app/squares.js): the mini games' trainer.

Its card on the tab's page; its own page (a tap on a square shows how to remember it, F flips the board); every
square's lines against a plain reckoning of the board; a step from its picture to its drill: a right answer goes on, a
miss stops with the reason and Next, so many in a row pass it; what is kept and the points; a step left half-way
dropped; the way back, the browser's Back and a link straight to a step; the colour steps and their keys, a key held
down answering once; what each step's drill deals; the drills by heart (a round, the squares known least first, a
square's level up and down, all 64 solid, the badges, a round from each side); two copies of the record merged; four
window sizes, a phone (what is tapped is big enough, nothing swipes sideways, the page still at a miss), a dark
screen; a new visitor. Over local HTTP, the website's own page with the places as paths."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []; out = Path(out)
site = Site(docs=True); URL = site.start()
PATHS = "window.__paths = true"
F = 'abcdefgh'
nm = lambda i: F[i % 8] + str(i // 8 + 1)      # noqa: E731
dark = lambda i: (i % 8 + i // 8) % 2 == 0      # noqa: E731


def hook(pg, name=''):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def hush(pg, ms=300):
    pg.wait_for_timeout(ms); pg.evaluate("Coach.hush && Coach.hush()")


# where a square is on the screen, as the board is drawn now
XY = "(i) => { const r = document.getElementById('mnb').getBoundingClientRect(), fl = S.ml ? !!S.ml.flip : !!Squares.look.flip, [x, y] = Mini.sq(i, fl); return [r.left + (x + 50) / 800 * r.width, r.top + (y + 50) / 800 * r.height]; }"
FREE = "S.ml && S.ml.ph === 'ask' && !S.ml.shown && performance.now() >= S.ml.lock && performance.now() - S.ml.asked >= Mini.GAP"
Q = "(() => { const Q = S.ml.q; if (Q.t === 'tap'){ let x = 0; while (Q.ok.has(x)) x += 9; return ['tap', [...Q.ok][0], x]; } return ['col', Mini.dark(Q.sq) ? 'd' : 'l', Mini.dark(Q.sq) ? 'l' : 'd']; })()"
ST = """(() => { const L = S.ml, a = document.getElementById('mnAsk'); return L ? {step: L.step, ph: L.ph, row: L.row, n: L.n, k: L.k, wrong: L.wrong, flip: L.flip, plate: a.innerText.replace(/\\s+/g, ' ').trim(),
  pts: document.querySelector('.mnpts').innerText.replace(/\\s+/g, ' ').trim(), bar: +(/scaleX\\(([\\d.]+)\\)/.exec(document.querySelector('#mnClock i').style.transform) || [0, -1])[1],
  act: [...document.querySelectorAll('#mnAct button, #mnAct .mncap')].map(b => b.innerText.trim().split('\\n')[0]), path: location.pathname, depth: Nav.depth(), st: document.querySelector('.mngame').dataset.st} : null; })()"""
MARKS = "[...document.querySelectorAll('#mnb .mnm')].map(m => m.getAttribute('class').replace('mnm ', '') + ':' + m.querySelector('text').textContent)"


def free(pg):
    pg.wait_for_function(FREE, timeout=6000); pg.wait_for_timeout(40)


def right(pg, n=1, key=False, touch=False):
    for _ in range(n):
        free(pg); t, ok, _bad = pg.evaluate(Q)
        if t == 'tap':
            x, y = pg.evaluate(XY, ok); (pg.touchscreen.tap if touch else pg.mouse.click)(x, y)
        elif key: pg.keyboard.press('ArrowRight' if ok == 'd' else 'ArrowLeft')
        else: (pg.tap if touch else pg.click)(f'.mnans.{ok}')
        pg.wait_for_timeout(40)


def wrong(pg, touch=False):
    free(pg); t, _ok, bad = pg.evaluate(Q)
    if t == 'tap':
        x, y = pg.evaluate(XY, bad); (pg.touchscreen.tap if touch else pg.mouse.click)(x, y)
    else: (pg.tap if touch else pg.click)(f'.mnans.{bad}')
    pg.wait_for_function("S.ml.ph === 'miss'", timeout=3000); pg.wait_for_timeout(60); return bad


def done(pg):
    pg.wait_for_function("S.ml && S.ml.ph === 'done'", timeout=5000); pg.wait_for_timeout(250)


try:
    with sync_playwright() as p:
        b = launch(p)
        c = b.new_context(viewport={'width': 1280, 'height': 800}); c.add_init_script(PATHS)
        pg = c.new_page(); hook(pg, 'desk'); pg.goto(URL + 'mini'); pg.wait_for_timeout(1200); hush(pg, 0)

        # ---- its card on the tab's page: over the games, as wide as the page, and the coach on none of it
        hub = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), c = document.querySelector('.mnlearn'), g = document.querySelector('.mngrid'), k = document.querySelector('.coach');
          return {name: c.querySelector('.mnname').innerText, tag: c.querySelector('.mnlv').innerText, go: c.querySelector('.mngo').innerText, meters: [...c.querySelectorAll('.lrnm')].map(m => m.innerText.replace(/\\s+/g, ' ').trim()),
            over: R(c).bottom <= R(g).top, wide: Math.round(R(c).width) === Math.round(R(g).width), h: Math.round(R(c).height), pic: c.querySelectorAll('.mnpic .q').length, games: g.children.length,
            foot: Math.max(...[...g.children].map(x => R(x).bottom)) <= innerHeight, clear: !k || k.hidden || R(c).right <= R(k).left, sx: document.documentElement.scrollWidth <= innerWidth}; })()""")
        print('the trainer\'s card:', hub)
        assert hub['name'] == 'Learn the board' and hub['tag'].lower() == 'training' and hub['go'] == 'Start' and hub['meters'] == ['Steps 0 of 11', 'Where 0 of 64', 'Colours 0 of 64'], hub
        assert hub['over'] and hub['wide'] and hub['h'] <= 150 and hub['pic'] == 64 and hub['games'] == 3 and hub['foot'] and hub['clear'] and hub['sx'], ('a slim row over the three games, all of it on one screen', hub)

        # ---- its own page: the board with its letters and numbers, the steps in three parts, the two maps
        pg.click('.mnlearn'); pg.wait_for_timeout(600)
        tip = pg.evaluate("(document.querySelector('.coach .cbub') || {}).innerText || ''"); print('the coach, first visit:', tip.replace('\n', ' | '))
        assert tip and len(tip) < 110, tip
        hush(pg, 0)
        home = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), b = document.getElementById('mnb');
          return {view: S.view, mini: S.mini, ml: S.ml, mg: S.mg, path: location.pathname, depth: Nav.depth(), up: document.getElementById('mnUp').innerText.replace(/\\s+/g, ' ').trim(), st: document.querySelector('.mngame').dataset.st,
            co: [...b.querySelectorAll('.mnco')].map(t => t.textContent).join(''), tap: b.classList.contains('tap'), plate: document.getElementById('mnAsk').innerText.trim(), act: document.querySelector('#mnAct button').innerText,
            parts: [...document.querySelectorAll('.lrnpart')].map(x => x.innerText), steps: [...document.querySelectorAll('.lrnstep b')].map(x => x.innerText), subs: [...document.querySelectorAll('.lrnstep span')].map(x => x.innerText),
            maps: [...document.querySelectorAll('.lrnmap p')].map(x => x.innerText.replace(/\\s+/g, ' ').trim()), hint: (document.querySelector('.lrnhint') || {}).innerText, tools: document.querySelectorAll('#mnRe, #mnSet, .mndock').length,
            fit: R(document.getElementById('mnAct')).bottom <= innerHeight, inplay: typeof inPlay === 'function' && inPlay()}; })()""")
        print('the trainer\'s page:', home)
        assert home['view'] == 'mini' and home['mini'] == 'learn' and home['ml'] is None and home['mg'] is None and home['path'] == '/mini/learn' and home['depth'] == 2 and home['up'] == 'Mini games Learn the board' and home['st'] == 'look', home
        assert home['co'] == '8a7b6c5d4e3f2g1h' and home['tap'] and home['plate'] == '?' and home['act'] == 'Start: The letters' and home['hint'] and home['tools'] == 0 and home['fit'] and home['inplay'], home
        assert home['parts'] == ['WHERE', 'COLOURS', 'BY HEART'] or [x.lower() for x in home['parts']] == ['where', 'colours', 'by heart'], home
        assert home['steps'] == ['The letters', 'The numbers', 'The middle four', "White's half", "Black's half", "From Black's side", 'Light on the right', 'Count the letter', 'The pieces at home', 'One step away', 'The middle sixteen', 'Every square', 'Every colour'], home
        assert home['subs'][0] == '8 in a row' and home['subs'][11:] == ['0 of 64', '0 of 64'] and home['maps'] == ['Where 0 of 64 solid', 'Colour 0 of 64 solid'], home
        pg.screenshot(path=str(out / 'squares_home.png'))

        # ---- a tap on a square: how to remember it. F flips the board, and a square is where it then stands
        x, y = pg.evaluate(XY, 28); pg.mouse.click(x, y); pg.wait_for_timeout(200)
        card = pg.evaluate("({plate: document.getElementById('mnAsk').innerText.trim(), hd: document.querySelector('.lrncard .lrnhd').innerText.replace(/\\s+/g, ' ').trim(), lines: [...document.querySelectorAll('.lrncard li')].map(l => l.innerText), marks: " + MARKS + ", hint: !!document.querySelector('.lrnhint')})")
        print('e4:', card)
        assert card['plate'] == 'e4' and card['hd'].startswith('e4') and 'A light square' in card['hd'] and card['marks'] == ['ok:e4'] and not card['hint'], card
        assert card['lines'] == ["e is the king's file. 4 is White's side of the middle", 'e is 5. 5 and 4 make 9: odd, so light', 'One of the middle four'], card
        pg.keyboard.press('f'); pg.wait_for_timeout(200)
        assert pg.evaluate("[Squares.look.flip, document.getElementById('mnSide').innerText.trim(), document.querySelector('.mngame').dataset.side, [...document.querySelectorAll('#mnb .mnco')].map(t => t.textContent).join('')]") == [True, 'Black', 'b', '1h2g3f4e5d6c7b8a']
        pg.mouse.click(x, y); pg.wait_for_timeout(200)      # the same place on the screen is now d5
        assert pg.evaluate("[Squares.look.sq, document.getElementById('mnAsk').innerText.trim()]") == [35, 'd5'], 'from Black\'s side the same spot is another square'
        pg.click('#lrnFlip'); pg.wait_for_timeout(200); assert pg.evaluate("Squares.look.flip") is False

        # ---- every square has its lines, and each says what is so: its file and row, its colour by the count, and what
        # stands there or how far it is from the middle four
        cards = pg.evaluate("Array.from({length: 64}, (_, i) => [Squares.where(i), Squares.count(i), Squares.quick(i), Squares.land(i)])")
        HOME = 'rnbqkbnr'; PW = {'r': 'rook', 'n': 'knight', 'b': 'bishop', 'q': 'queen', 'k': 'king'}; mids = {27, 28, 35, 36}
        for i, (wh, cnt, quick, land) in enumerate(cards):
            f, r = i % 8, i // 8
            assert wh.startswith(F[f] + ' is ') and f'. {r + 1} is ' in wh, (nm(i), wh)
            assert cnt == f"{F[f]} is {f + 1}. {f + 1} and {r + 1} make {f + r + 2}: {'even, so dark' if dark(i) else 'odd, so light'}", (nm(i), cnt)
            assert quick == (('a, c, e and g are dark on odd rows') if f % 2 == 0 else 'b, d, f and h are dark on even rows') and (dark(i) == ((r + 1) % 2 == 1) if f % 2 == 0 else dark(i) == ((r + 1) % 2 == 0)), (nm(i), quick)
            if r in (0, 7): assert land.startswith(f"{'White' if r == 0 else 'Black'}'s {PW[HOME[f]]}") and 'starts here' in land, (nm(i), land)
            elif nm(i) in ('f2', 'f7'): assert 'only the king guards' in land and nm(i) in land, land
            elif r in (1, 6): assert land == f"{'White' if r == 1 else 'Black'}'s {F[f]}-pawn starts here", (nm(i), land)
            elif i in mids: assert land == 'One of the middle four', land
            elif nm(i) in ('c3', 'f3', 'c6', 'f6'): assert 'knight usually comes out' in land and ('White' if r == 2 else 'Black') in land, land
            else:
                # counted from the nearest of the middle four: follow the words and land on the square
                src, rest = land.split(': ')[0].replace('From ', ''), land.split(': ')[1].replace(", seen from White's side", '')
                at = F.index(src[0]) + (int(src[1]) - 1) * 8; assert at in mids, land
                N = {'one': 1, 'two': 2, 'three': 3}; ff, rr = at % 8, at // 8
                for part in rest.split(' and '):
                    n, way = part.split(' '); ff += N[n] * {'left': -1, 'right': 1}.get(way, 0); rr += N[n] * {'down': -1, 'up': 1}.get(way, 0)
                assert (ff, rr) == (f, r), (nm(i), land)
        print('64 squares, each with its lines:', cards[37][3], '|', cards[0][3], '|', cards[59][3])
        assert 'light corner' in cards[7][3] and 'dark corner' in cards[0][3] and 'her own colour' in cards[3][3] and 'her own colour' in cards[59][3]

        # ---- a step: its picture and its lines, then its drill. It is a place of its own under the trainer's page
        xp0 = pg.evaluate("Level.xp()")
        pg.keyboard.press('Enter'); pg.wait_for_timeout(400); hush(pg, 0)
        s = pg.evaluate(ST); idea = pg.evaluate("({pieces: document.querySelectorAll('#mnb .mnp2').length, labs: [...document.querySelectorAll('#mnb .mnm.lab text')].map(t => t.textContent).join(''), aid: document.querySelectorAll('.lrnpanel > .bul li').length, need: document.querySelector('.lrnneed').innerText, kick: document.querySelector('.lrnpanel .kicker').innerText, up: document.getElementById('mnUp').innerText.replace(/\\s+/g, ' ').trim(), cur: (document.querySelector('.lrnstep.cur b') || {}).innerText})")
        print('step 1:', s, idea)
        assert s['step'] == 'files' and s['ph'] == 'idea' and s['plate'] == 'a–h' and s['pts'] == '1 of 13' and s['act'] == ['Start the drill'] and s['path'] == '/mini/learn/files' and s['depth'] == 3 and s['bar'] == 0, s
        assert idea['pieces'] == 8 and idea['labs'] == 'abcdefgh' and idea['aid'] == 3 and idea['need'] == '8 right in a row passes it' and idea['kick'].lower() == 'step 1 of 13 · where' and idea['up'] == 'Learn the board The letters' and idea['cur'] == 'The letters', idea
        assert pg.evaluate("[Squares.busy(), Mini.playing()]") == [False, False]
        pg.screenshot(path=str(out / 'squares_idea.png'))
        pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
        s = pg.evaluate(ST); ask = pg.evaluate("({q: [S.ml.q.t, S.ml.q.ask.join(' '), [...S.ml.q.ok].length], co: document.querySelectorAll('#mnb .mnco').length, pieces: document.querySelectorAll('#mnb .mnp2').length, tap: document.getElementById('mnb').classList.contains('tap'), say: document.getElementById('mnSay').innerText})")
        print('its drill:', s, ask)
        assert s['ph'] == 'ask' and s['st'] == 'ask' and s['pts'] == '0 of 8' and ask['q'][0] == 'tap' and ask['q'][2] == 8 and s['plate'] == ask['q'][1] and s['plate'].endswith(' file') and ask['co'] == 0 and ask['pieces'] == 0 and ask['tap'], (s, ask)
        assert s['act'] == [f"Tap any square on the {s['plate'][0]}-file"] and ask['say'] == f"Tap any square on the {s['plate'][0]}-file." and pg.evaluate("[Squares.busy(), Mini.playing()]") == [True, True], s
        # a right answer: any square of the file; the count goes up, the rail fills, and the next question comes by itself
        fl = pg.evaluate("S.ml.q.ask[0]"); x, y = pg.evaluate(XY, F.index(fl) + 40); pg.mouse.click(x, y); pg.wait_for_timeout(120)
        r1 = pg.evaluate("[S.ml.row, S.ml.ph, document.getElementById('mnScore').innerText, document.querySelectorAll('#mnb .mnti.g').length, " + MARKS + ", document.querySelectorAll('#mnTape i').length]"); print('a right answer:', r1)
        assert r1[:4] == [1, 'ask', '1', 8] and r1[4] == ['ok:' + fl + '6'] and r1[5] == 1, r1
        pg.wait_for_timeout(450); s = pg.evaluate(ST)
        assert s['row'] == 1 and s['plate'].endswith(' file') and s['plate'][0] != fl and abs(s['bar'] - 1 / 8) < .01 and pg.evaluate("document.querySelectorAll('#mnb .mnti').length") == 0, ('the next file, never the same twice', s)
        # a question takes no answer in its first moments
        right(pg); pg.wait_for_function("S.ml.row === 2 && !S.ml.shown"); t0 = pg.evaluate("performance.now() - S.ml.asked")
        if t0 < 120:
            pg.evaluate("Squares.take([...S.ml.q.ok][0])"); assert pg.evaluate("S.ml.row") == 2, 'an answer in the first moments of a question is dropped'
        # an answer that lands between a right answer's lock running out and the next question being dealt is dropped: it
        # would have counted for the question just answered a second time
        free(pg); dbl = pg.evaluate("(() => { const L = S.ml, x = [...L.q.ok][0], n0 = L.n; Squares.answer(x); const n1 = L.n; L.lock = 0; Squares.answer(x); Squares.take(x); return [n1 - n0, L.n - n1, L.row]; })()")
        assert dbl == [1, 0, 3], ('one question, one answer', dbl)
        pg.wait_for_timeout(450)
        # a miss: it stops. The file is shown, the reason is beside the board, and Next goes on
        y0 = pg.evaluate("pageY()"); bad = wrong(pg); m = pg.evaluate(ST)
        miss = pg.evaluate("({why: document.querySelector('.lrnwhy .lrnwh').innerText, lines: [...document.querySelectorAll('.lrnwhy li')].map(l => l.innerText), tints: document.querySelectorAll('#mnb .mnti.g').length, marks: " + MARKS + ", coach: !!document.querySelector('.coach .cbub'), busy: Squares.busy(), tape: [...document.querySelectorAll('#mnTape i')].map(i => i.className).join()})")
        print('a miss:', m, miss)
        assert m['ph'] == 'miss' and m['st'] == 'miss' and m['row'] == 0 and m['wrong'] == 1 and m['pts'] == '0 of 8' and m['act'] == ['Next'] and m['bar'] == 0, m
        assert miss['why'] == 'You tapped ' + nm(bad) and len(miss['lines']) == 1 and miss['lines'][0].startswith(m['plate'][0] + ' is ') and miss['tints'] == 8 and miss['marks'] == ['bad:' + nm(bad)] and not miss['coach'] and miss['busy'] and miss['tape'] == 'ok,ok,ok,bad', miss
        x, y = pg.evaluate(XY, 0); pg.mouse.click(x, y); pg.wait_for_timeout(150); assert pg.evaluate("[S.ml.ph, S.ml.n]") == ['miss', 4], 'the board takes no answer while a miss is up'
        pg.screenshot(path=str(out / 'squares_miss.png'))
        pg.keyboard.press('Enter'); pg.wait_for_timeout(250); assert pg.evaluate("[S.ml.ph, S.ml.row, !!document.querySelector('.lrnwhy')]") == ['ask', 0, False], 'Enter is Next'
        right(pg, 7); pg.wait_for_timeout(60); got = pg.evaluate("[S.ml.ph, S.ml.row, Squares.passed('files')]"); assert got == ['ask', 7, False], ('seven in a row: not yet', got, pg.evaluate('[S.ml.n, S.ml.wrong, S.ml.tape.join()]'))
        right(pg); done(pg); s = pg.evaluate(ST)
        end = pg.evaluate("({h: document.querySelector('.lrnpanel .donebox h4').innerText, tiles: [...document.querySelectorAll('.lrnpanel .donebox .mnt')].map(t => t.innerText.replace(/\\s+/g, ' ').trim()), rec: JSON.stringify(Squares.rec().s), ok: Squares.rec().ok, xp: Level.xp(), pieces: document.querySelectorAll('#mnb .mnp2').length, busy: Squares.busy(), doneRow: document.querySelector('.lrnstep.done b').innerText})")
        print('step passed:', s, end)
        assert s['ph'] == 'done' and s['st'] == 'over' and s['plate'] == '✓' and s['pts'] == 'Passed' and s['act'] == ['Next: The numbers'] and s['bar'] == 1, s
        assert end['h'] == 'Step passed' and end['tiles'] == ['12 Asked', '1 Missed'] and end['rec'] == '{"files":1}' and end['ok'] == 1 and end['xp'] == xp0 + pg.evaluate("XP.mini") and end['pieces'] == 8 and not end['busy'] and end['doneRow'] == 'The letters', end

        # ---- on to the next step; a drill left half-way is dropped; the bar and the browser's Back lead back a place at a time
        pg.keyboard.press('Enter'); pg.wait_for_timeout(350); s = pg.evaluate(ST)
        assert s['step'] == 'ranks' and s['ph'] == 'idea' and s['path'] == '/mini/learn/ranks' and s['depth'] == 3 and pg.evaluate("[...document.querySelectorAll('#mnb .mnm.lab text')].map(t => t.textContent).join('')") == '12345678', s
        pg.keyboard.press('Enter'); pg.wait_for_timeout(250); right(pg, 3)
        assert pg.evaluate(ST)['plate'].endswith(' row') and pg.evaluate("S.ml.row") == 3
        pg.click('#mnUp'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.mini, S.ml, location.pathname, Nav.depth(), JSON.stringify(Squares.rec().s), document.querySelector('#mnAct button').innerText, Squares.busy()]") == ['learn', None, '/mini/learn', 2, '{"files":1}', 'Carry on: The numbers', False], 'left half-way: dropped, and the next step is still the numbers'
        pg.click('[data-lrn="centre"]'); pg.wait_for_timeout(350); assert pg.evaluate(ST)['path'] == '/mini/learn/centre' and pg.evaluate(MARKS) == ['ok:d4', 'ok:e4', 'ok:d5', 'ok:e5'], 'any step can be opened'
        pg.go_back(); pg.wait_for_timeout(500); assert pg.evaluate("[S.mini, S.ml, location.pathname]") == ['learn', None, '/mini/learn'], 'Back from a step: the trainer\'s page'
        pg.go_back(); pg.wait_for_timeout(500); assert pg.evaluate("[S.view, S.mini || null, location.pathname, document.querySelectorAll('.mngrid .mncard').length]") == ['mini', None, '/mini', 3], 'Back again: the games'
        assert pg.evaluate("document.querySelector('.mnlearn .mngo').innerText + '|' + document.querySelector('.mnlearn .lrnm').innerText.replace(/\\s+/g, ' ').trim()") == 'Carry on|Steps 1 of 11'

        # ---- a link straight to a step; a colour step: the board blank, the two answers, the keys; a key held down
        # answers once
        pg.goto(URL + 'mini/learn/count'); pg.wait_for_timeout(1100); hush(pg, 0); s = pg.evaluate(ST)
        assert s['step'] == 'count' and s['ph'] == 'idea' and s['plate'] == '5+4' and s['pts'] == '8 of 13' and s['depth'] == 3 and pg.evaluate("document.querySelectorAll('.lrnpanel > .bul li').length") == 4, s
        pg.click('#lrnStart'); pg.wait_for_timeout(300)
        col = pg.evaluate("({blank: document.getElementById('mnb').classList.contains('blank'), kinds: new Set([...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill)).size, co: document.querySelectorAll('#mnb .mnco').length, ans: [...document.querySelectorAll('.mnans')].map(a => a.innerText.trim().split('\\n')[0]), two: document.getElementById('mnAct').classList.contains('two'), name: Mini.name(S.ml.q.sq), plate: document.getElementById('mnAsk').innerText.trim()})")
        print('a colour step:', col)
        assert col['blank'] and col['kinds'] == 1 and col['co'] == 16 and col['ans'] == ['Light', 'Dark'] and col['two'] and col['plate'] == col['name'], col
        right(pg, 2, key=True); free(pg)
        assert pg.evaluate("S.ml.row") == 2 and pg.evaluate("document.querySelectorAll('#mnb .q.on').length") == 1, 'the square answered shows its colour'
        k = pg.evaluate(Q)[1]; key = 'ArrowRight' if k == 'd' else 'ArrowLeft'
        pg.keyboard.down(key); pg.wait_for_timeout(700); n1 = pg.evaluate("S.ml.n"); pg.keyboard.up(key); pg.wait_for_timeout(400)
        assert n1 == 3 and pg.evaluate("[S.ml.n, S.ml.row]") == [3, 3], 'a key held down is one answer'
        bad = wrong(pg); miss = pg.evaluate("({why: document.querySelector('.lrnwhy .lrnwh').innerText, lines: [...document.querySelectorAll('.lrnwhy li')].map(l => l.innerText), sq: S.ml.last.q.sq, marks: " + MARKS + "})"); print('a colour missed:', miss)
        i = miss['sq']; assert miss['why'] == f"{nm(i)} is {'dark' if dark(i) else 'light'}" and miss['lines'][0] == cards[i][1] and miss['lines'][1] == cards[i][2] and miss['marks'] == ['bad:' + nm(i)], miss
        pg.click('#lrnNext'); pg.wait_for_timeout(200); assert pg.evaluate("S.ml.ph") == 'ask'
        # one step away: a square whose colour shows, and one a step from it
        pg.evaluate("Squares.begin('near'); Squares.start()"); pg.wait_for_timeout(300)
        for _ in range(6):
            free(pg); nr = pg.evaluate("({from: S.ml.q.from, sq: S.ml.q.sq, plate: document.getElementById('mnAsk').innerText.replace(/\\s+/g, ' ').trim(), on: [...document.querySelectorAll('#mnb .q.on')].map(e => +e.dataset.q), marks: " + MARKS + ", why: S.ml.q.why[0]})")
            a, t = nr['from'], nr['sq']; df, dr = abs(a % 8 - t % 8), abs(a // 8 - t // 8)
            kind = 'diagonal' if (df, dr) == (1, 1) else 'knight' if sorted((df, dr)) == [1, 2] else 'sideways' if dr == 0 else 'straight on'
            assert nr['plate'] == f'{nm(a)} {nm(t)}' and nr['on'] == [a] and nr['marks'] == ['no:' + nm(a), 'ask:?'] and kind in nr['why'] and (('stays' in nr['why']) == (dark(a) == dark(t))), nr
            right(pg, key=True)
        print('one step away:', nr)

        # ---- what each step's drill deals: its own squares and no others, never the same twice running
        deals = pg.evaluate("""(() => { const out = {}; for (const st of Squares.STEPS.filter(s => !s.heart)){ const L = {seen: []}, got = new Set(); let same = 0, last = null, t = null;
          for (let k = 0; k < 1500; k++){ const q = st.deal(L), key = q.line ? q.ask.join('') : q.sq; if (key === last) same++; last = key; t = q.t; (q.line || [q.sq]).forEach(i => got.add(i)); }
          out[st.id] = [t, [...got].sort((a, b) => a - b), same, st.need, !!st.blank, !!st.flip]; } return out; })()""")
        every, mid4, mid16 = list(range(64)), [27, 28, 35, 36], [i for i in range(64) if 2 <= i % 8 <= 5 and 2 <= i // 8 <= 5]
        diag = sorted({i for i in range(64) if i % 8 == i // 8 or i % 8 + i // 8 == 7})
        want = {'files': ['tap', every, 8, False, False], 'ranks': ['tap', every, 8, False, False], 'centre': ['tap', mid4, 6, False, False], 'white': ['tap', every[:32], 10, False, False], 'black': ['tap', every[32:], 10, False, False],
                'turned': ['tap', every, 10, False, True], 'corner': ['col', diag, 8, True, False], 'count': ['col', every, 10, True, False], 'home': ['col', every[:8] + every[56:], 8, True, False], 'near': ['col', every, 8, True, False], 'middle': ['col', mid16, 10, True, False]}
        for sid, (t, sqs, same, need, blank, flip) in deals.items():
            assert [t, sqs, need, blank, flip] == want[sid] and same == 0, (sid, t, len(sqs), same, need, blank, flip)
        print('eleven steps deal their own squares:', {k: len(v[1]) for k, v in deals.items()})
        assert pg.evaluate("[Squares.TEACH.length, Squares.STEPS.length]") == [11, 13]

        # ---- from Black's side: the step that turns the board
        pg.evaluate("Squares.begin('turned')"); pg.wait_for_timeout(300)
        assert pg.evaluate("[S.ml.flip, document.getElementById('mnSide').innerText.trim(), document.querySelectorAll('#mnb .mnp2').length]") == [True, 'Black', 1]
        pg.click('#lrnStart'); pg.wait_for_timeout(250); right(pg, 2); free(pg)
        x, y = pg.evaluate(XY, pg.evaluate("[...S.ml.q.ok][0]")); r = pg.evaluate("document.getElementById('mnb').getBoundingClientRect().toJSON()"); i = pg.evaluate("[...S.ml.q.ok][0]")
        assert abs((x - r['left']) / r['width'] * 8 - (7 - i % 8 + .5)) < .01 and abs((y - r['top']) / r['height'] * 8 - (i // 8 + .5)) < .01, 'a square is where it stands from Black\'s side'
        pg.evaluate("Squares.home()"); pg.wait_for_timeout(250)

        # ---- by heart: Every square. A round is sixteen squares, the ones known least first; a right answer is a level
        # more, a miss starts the square again; the round's end is kept
        weak = [3, 12, 22, 33, 41, 46, 52, 55, 60, 63]
        pg.evaluate("(w => { const R = Squares.recW(); R.nm = Array.from({length: 64}, (_, i) => w.includes(i) ? 0 : 3); R.cl = Array(64).fill(3); R.at = Date.now(); Prog.save(); Mini.setView('w'); Squares.begin('names'); })", weak); pg.wait_for_timeout(350); hush(pg, 0)
        s = pg.evaluate(ST); hi = pg.evaluate("({map: document.querySelector('.lrnmap p').innerText.replace(/\\s+/g, ' ').trim(), v3: document.querySelectorAll('.lrnmap .v3').length, v0: document.querySelectorAll('.lrnmap .v0').length, need: document.querySelector('.lrnneed').innerText, aid: [...document.querySelectorAll('.lrnpanel > .bul li')].map(l => l.innerText)})")
        print('Every square:', s, hi)
        assert s['plate'] == '64' and s['act'] == ['Start a round'] and s['pts'] == '12 of 13' and hi['map'] == 'Where 54 of 64 solid' and hi['v3'] == 54 and hi['v0'] == 10 and hi['need'] == 'A round is 16 squares' and 'Three right in a row makes a square solid' in hi['aid'], (s, hi)
        pg.click('#lrnStart'); pg.wait_for_timeout(250); asked = []
        for k in range(16):
            free(pg); i = pg.evaluate("S.ml.q.sq"); asked.append(i)
            if k == 5:
                wrong(pg); assert pg.evaluate("[S.ml.lv[S.ml.last.q.sq], " + MARKS + ".join()]") == [0, f"bad:{nm(pg.evaluate('S.ml.last.x'))},want:{nm(i)}"], 'a miss: the square starts again, and it is ringed'
                assert pg.evaluate("[...document.querySelectorAll('.lrnwhy li')].map(l => l.innerText)") == [cards[i][0], cards[i][3]]
                pg.click('#lrnNext'); pg.wait_for_timeout(120)
            else: right(pg)
            if k < 15: assert pg.evaluate("S.ml.k") == k + 1 and pg.evaluate("document.querySelector('.mnpts').innerText.replace(/\\s+/g, ' ').trim()") in (f'{k + 1} of 16', f'{k + 2} of 16', f'{k} of 16')
        done(pg); s = pg.evaluate(ST); rd = pg.evaluate("({h: document.querySelector('.lrnpanel .donebox h4').innerText, tiles: [...document.querySelectorAll('.lrnpanel .donebox .mnt')].map(t => t.innerText.replace(/\\s+/g, ' ').trim()), nm: Squares.rec().nm, passed: Squares.passed('names'), missed: [...document.querySelectorAll('.lrnpanel .mnweak .mnsq')].map(x => x.innerText.trim().split(/\\s+/)[0]), marks: " + MARKS + "})")
        print('a round:', [nm(i) for i in asked], s, {k: v for k, v in rd.items() if k != 'nm'})
        assert len(set(asked)) == 16 and set(asked[:10]) == set(weak), ('sixteen different squares, the ten not known first', asked)
        lv = rd['nm']; missed = asked[5]
        assert lv[missed] == 0 and all(lv[i] == (1 if i in weak else 3) for i in asked if i != missed) and all(lv[i] == 3 for i in range(64) if i not in asked), 'each square answered right is a level up, and never past solid'
        assert s['ph'] == 'done' and s['act'] == ['Another round'] and rd['h'] == 'Round over' and rd['tiles'][0] == '15 Right' and rd['tiles'][1] == '1 Missed' and not rd['passed'] and rd['missed'] == [nm(missed)] and rd['marks'] == ['bad:' + nm(missed)], (s, rd)
        want_solid = sum(1 for v in lv if v == 3); assert s['plate'] == f'{want_solid} of 64' and rd['tiles'][2] == f'{want_solid} Solid of 64', (s, rd, want_solid)
        pg.screenshot(path=str(out / 'squares_round.png'))
        # with Both, a round from each side in turn
        pg.evaluate("Mini.setView('x'); Squares.hf = undefined"); sides = []
        for _ in range(3):
            pg.evaluate("Squares.start()"); pg.wait_for_timeout(200); sides.append(pg.evaluate("S.ml.flip")); pg.evaluate("Squares.finish(S.ml)"); pg.wait_for_timeout(150)
        assert sides == [False, True, False], sides
        pg.evaluate("Mini.setView('w')")
        # all 64 solid: the drill is done, and its badge
        pg.evaluate("(() => { const R = Squares.recW(); R.nm = Array(64).fill(3); R.nm[10] = 2; Prog.save(); Squares.begin('names'); Squares.start(); })()"); pg.wait_for_timeout(250)
        assert pg.evaluate("S.ml.q.sq") != -1
        right(pg, 16); done(pg); s = pg.evaluate(ST)
        fin = pg.evaluate("({h: document.querySelector('.lrnpanel .donebox h4').innerText, passed: Squares.passed('names'), solid: Squares.solid('nm'), badge: [!!(Prog.d.badges || {}).mln, !!(Prog.d.badges || {}).mlc, !!(Prog.d.badges || {}).mla, !!(Prog.d.badges || {}).ml1], two: document.getElementById('mnAct').classList.contains('two')})")
        print('all 64 by heart:', s, fin)
        assert s['plate'] == '64 of 64' and s['pts'] == 'By heart' and s['act'] == ['Another round', 'Next: Every colour'] and fin['h'] == 'All 64 by heart' and fin['passed'] and fin['solid'] == 64 and fin['badge'] == [True, False, False, False] and fin['two'], (s, fin)
        # Every colour: the board blank, a round, and with it both drills: the last badge
        pg.click('#lrnOn'); pg.wait_for_timeout(300); pg.click('#lrnStart'); pg.wait_for_timeout(250)
        assert pg.evaluate("[S.ml.step, S.ml.q.t, document.getElementById('mnb').classList.contains('blank'), document.querySelectorAll('#mnb .mnco').length]") == ['colours', 'col', True, 0]
        right(pg, 16, key=True); done(pg)
        assert pg.evaluate("[Squares.passed('colours'), !!(Prog.d.badges || {}).mlc, !!(Prog.d.badges || {}).mla, document.querySelector('#mnAct .btn.primary').innerText, document.querySelectorAll('#mnAct button').length]") == [True, True, True, 'Another round', 1], 'both drills by heart: The board by heart'
        # every step passed: Board school
        pg.evaluate("(() => { const R = Squares.recW(); Squares.TEACH.forEach(id => R.s[id] = 1); R.ok = Object.keys(R.s).length; Prog.save(); })()")
        assert pg.evaluate("[!!(Prog.d.badges || {}).ml1, mgXP(Prog.d) >= 13 * XP.mini, Squares.upNext()]") == [True, True, None]
        pg.evaluate("Squares.home()"); pg.wait_for_timeout(300)
        assert pg.evaluate("[document.querySelector('#mnAct button').innerText, document.querySelectorAll('.lrnstep.done').length]") == ['Another round: Every square', 13]

        # ---- two copies of the record: a step passed on either is passed; the squares' levels are the copy's played last
        mg = pg.evaluate("""(() => { const a = {mg: {learn: {s: {files: 1, ranks: 1}, ok: 2, at: 100, nm: Array(64).fill(3), cl: [1, 2]}}}, b = {mg: {learn: {s: {ranks: 1, centre: 1}, ok: 2, at: 200, nm: Array(64).fill(1), cl: []}}};
          const x = JSON.parse(JSON.stringify(a)), y = JSON.parse(JSON.stringify(b)); mgMerge(x, b); mgMerge(y, a);
          return [Object.keys(x.mg.learn.s).sort().join(), x.mg.learn.ok, x.mg.learn.at, x.mg.learn.nm[0], x.mg.learn.cl.join(), JSON.stringify(x.mg.learn) === JSON.stringify(Object.assign({}, y.mg.learn, {s: x.mg.learn.s})), Object.keys(y.mg.learn.s).sort().join()]; })()""")
        print('merged:', mg); assert mg == ['centre,files,ranks', 3, 200, 1, '1,2', True, 'centre,files,ranks'], mg

        # ---- kept across a reload; other window sizes: the board's column whole on the screen, nothing sideways
        pg.reload(); pg.wait_for_timeout(1200); hush(pg, 0)
        assert pg.evaluate("[S.mini, S.ml, Squares.solid('nm'), Squares.solid('cl'), Object.keys(Squares.rec().s).length]") == ['learn', None, 64, 64, 13]
        for w, h in ((1024, 768), (1440, 900), (1280, 600), (900, 760)):
            pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(350)
            for step, go in (('count', True), ('files', False)):
                pg.evaluate(f"Squares.begin('{step}')"); pg.wait_for_timeout(300)
                if go: pg.evaluate("Squares.start()"); pg.wait_for_timeout(250); wrong(pg)
                fit = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), b = R(document.getElementById('mnb')), a = R(document.getElementById('mnAct')), h = R(document.querySelector('.mnhud'));
                  return {sq: Math.abs(b.width - b.height) < 1, bw: Math.round(b.width), act: Math.round(a.bottom), ih: innerHeight, sx: document.documentElement.scrollWidth <= innerWidth, hud: h.right <= b.right + 1 && h.left >= b.left - 1,
                    over: [...document.querySelectorAll('.mnhud > *')].map(R).some((x, i, all) => all.some((y, j) => j > i && x.right > y.left + 1 && y.right > x.left + 1))}; })()""")
                assert fit['sq'] and fit['bw'] >= 300 and fit['sx'] and fit['hud'] and not fit['over'] and (fit['act'] <= fit['ih'] or w < 981), (w, h, step, fit)
        pg.set_viewport_size({'width': 1280, 'height': 800}); pg.evaluate("Squares.home()"); pg.wait_for_timeout(250)

        # ---- Colour flash, where it is on: the square answered fills green, a miss keeps its red and green until Next
        pg.evaluate("setSetting('mf', true); Squares.begin('centre'); Squares.start()"); pg.wait_for_timeout(250); free(pg); i = pg.evaluate("S.ml.q.sq")
        right(pg); fl = pg.evaluate("[...document.querySelectorAll('#mnb .mnfl .mnf')].map(g => g.getAttribute('class').slice(4) + ':' + g.querySelector('text').textContent)"); assert fl == ['g:' + nm(i)], fl
        free(pg); i = pg.evaluate("S.ml.q.sq"); bad = wrong(pg); pg.wait_for_timeout(900)
        assert pg.evaluate("[...document.querySelectorAll('#mnb .mnfl .mnf')].map(g => g.getAttribute('class').slice(4) + ':' + g.querySelector('text').textContent)") == ['r:' + nm(bad), 'g:' + nm(i)], 'a miss keeps its colours for as long as it is up'
        pg.evaluate("setSetting('mf', false); Squares.home()"); pg.wait_for_timeout(250)

        # ---- a dark screen: every colour is a token
        dk = b.new_context(viewport={'width': 1280, 'height': 800}, color_scheme='dark'); dk.add_init_script(PATHS); d = dk.new_page(); hook(d, 'dark'); d.goto(URL + 'mini/learn/count'); d.wait_for_timeout(1100); hush(d, 0)
        d.click('#lrnStart'); d.wait_for_timeout(250); wrong(d)
        lum = d.evaluate("""(() => { const L = c => { const m = c.match(/[\\d.]+/g).map(Number); return (.2126 * m[0] + .7152 * m[1] + .0722 * m[2]) / 255; }, cs = (s, p) => getComputedStyle(document.querySelector(s))[p];
          return [L(cs('.lrnwhy', 'backgroundColor')), L(cs('.lrnwh', 'color')), L(cs('.lrnpanel', 'backgroundColor')), L(cs('.lrnpanel h3', 'color'))]; })()""")
        print('dark:', [round(x, 2) for x in lum]); assert lum[0] < .35 and lum[1] > .7 and lum[2] < .25 and lum[3] > .7, lum
        d.screenshot(path=str(out / 'squares_dark.png')); dk.close()

        # ---- a phone: the card is a row; the header and the tabs step aside; what is tapped is big enough; nothing
        # swipes sideways; a miss does not move the page, and its reason is on the screen
        for w, h in ((390, 760), (320, 568)):
            m = b.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, device_scale_factor=2); m.add_init_script(PATHS); ph = m.new_page(); hook(ph, f'phone{w}'); ph.goto(URL + 'mini'); ph.wait_for_timeout(1200); hush(ph, 0)
            row = ph.evaluate("(() => { const R = e => e.getBoundingClientRect(), c = document.querySelector('.mnlearn'); return [Math.round(R(c).width) >= innerWidth - 34, R(c.querySelector('.mnpic')).width < 110, getComputedStyle(c.querySelector('.mngo')).display, document.documentElement.scrollWidth <= innerWidth, R(c).top >= R(document.querySelector('.mngrid')).bottom - 1]; })()")      # (on a phone the games' stage leads and the trainer's row comes after it)
            assert row == [True, True, 'none', True, True], (w, row)
            ph.tap('.mnlearn'); ph.wait_for_timeout(500); hush(ph, 0)
            SMALL = "[...document.querySelectorAll('#view button')].filter(e => e.offsetParent && (e.getBoundingClientRect().width < 40 || e.getBoundingClientRect().height < 40)).map(e => e.id || e.className)"
            assert ph.evaluate("[getComputedStyle(document.querySelector('header.top')).display, document.documentElement.classList.contains('inplay'), document.documentElement.scrollWidth <= innerWidth, Math.round(document.getElementById('mnb').getBoundingClientRect().width)]") == ['none', True, True, min(w - 32, h - 268) // 8 * 8], w      # (the board is measured: a gutter each side, whole pixels a square)
            assert ph.evaluate(SMALL) == [], (w, ph.evaluate(SMALL))
            x, y = ph.evaluate(XY, 9); ph.touchscreen.tap(x, y); ph.wait_for_timeout(250); assert ph.evaluate("[Squares.look.sq, !!document.querySelector('.lrncard')]") == [9, True], 'a tap shows a square\'s card'
            ph.tap('#lrnGo'); ph.wait_for_timeout(350); assert ph.evaluate(ST)['ph'] == 'idea' and ph.evaluate(SMALL) == []
            ph.tap('#lrnStart'); ph.wait_for_timeout(300); right(ph, 2, touch=True); free(ph)
            y0 = ph.evaluate("pageY()"); wrong(ph, touch=True)
            pm = ph.evaluate("(() => { const R = e => e.getBoundingClientRect(), y = R(document.querySelector('.lrnwhy')), sh = document.querySelector('.lrnshort'); return {y: pageY(), whyTop: Math.round(y.top), ih: innerHeight, next: Math.round(R(document.getElementById('lrnNext')).bottom), sx: document.documentElement.scrollWidth <= innerWidth, short: getComputedStyle(sh).display !== 'none' ? [sh.innerText, Math.round(R(sh).bottom), Math.round(R(sh).width)] : null, head: getComputedStyle(document.querySelector('.lrnpanel h3')).display, small: " + SMALL + "}; })()")
            print(f'a miss on a {w} phone:', pm)
            assert pm['y'] == y0 and pm['next'] <= pm['ih'] and pm['sx'] and pm['small'] == [] and pm['head'] == 'none', (w, pm)
            # the reason is on the screen with no scrolling: its box under Next, or on a short phone its first line beside Next
            if h >= 700: assert pm['short'] is None and pm['whyTop'] <= pm['ih'] - 110, (w, pm)
            else: assert pm['short'] and pm['short'][0] and pm['short'][1] <= pm['ih'] and pm['short'][2] >= 150, (w, pm)
            if w == 390: ph.screenshot(path=str(out / 'squares_phone.png'))
            ph.tap('#lrnNext'); ph.wait_for_timeout(200)
            ph.evaluate("Squares.begin('count'); Squares.start()"); ph.wait_for_timeout(300); right(ph, 2, touch=True); free(ph)
            assert ph.evaluate("[S.ml.row, " + SMALL + ".length, document.documentElement.scrollWidth <= innerWidth, Math.round(document.querySelector('.mnans').getBoundingClientRect().height) >= 56]") == [2, 0, True, True], w
            ph.go_back(); ph.wait_for_timeout(450); assert ph.evaluate("[S.mini, S.ml, location.pathname]") == ['learn', None, '/mini/learn'], 'Back from a drill: the trainer\'s page, the drill dropped'
            m.close()

        # ---- a new visitor: the trainer is open (it needs no playbook), a link to a step opens it, and a step passed is kept
        nb = launch(p, house=False)
        n = nb.new_context(viewport={'width': 1280, 'height': 800}); n.add_init_script(PATHS)
        v = n.new_page(); hook(v, 'new'); v.goto(URL + 'mini/learn/centre'); v.wait_for_timeout(1200); hush(v, 0)
        assert v.evaluate("[PERSONA, S.view, S.mini, S.ml && S.ml.step, document.querySelectorAll('.plocked').length]") == ['new', 'mini', 'learn', 'centre', 0]
        v.click('#lrnStart'); v.wait_for_timeout(250); right(v, 6); done(v)
        assert v.evaluate("[Squares.passed('centre'), Squares.rec().ok]") == [True, 1]
        v.reload(); v.wait_for_timeout(1200)
        assert v.evaluate("[PERSONA, Squares.passed('centre'), S.ml && S.ml.step, S.ml && S.ml.ph]") == ['new', True, 'centre', 'idea'], 'kept for a visitor without a playbook too'
        nb.close()
finally:
    site.stop()
print('ERRORS:', errors[:8])
assert not errors
print('trainer checks passed')
