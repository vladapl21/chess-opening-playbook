"""Mini games (app/mini.js): the tab and its page of three games under Play as; each game from its card to a run and its
end; whose side the board is seen from (White, Black, or both with the board turning as a run goes).

Light or dark?: the board blank until a square is answered, the two answers the two colours, the clock that waits for
the first answer, a miss and what it costs, the keys, no engine and no coach meanwhile, the board back at the end with
the misses ringed. Find the square: a tap on a board with no letters and no numbers, from either side, a miss naming
the square tapped and ringing the one asked. Follow the piece: where each piece can go (against a plain reckoning of
its own), the piece going where it can, the lights going out after three right in a row and coming back on at a miss,
a new piece every six questions shown once, what the dark is worth.

And for all of them: what is kept, the points and the badges; a run left is a run dropped; the squares and the targets
dealt; two copies of the record merged; the way back and the browser's Back; four desktop sizes, three phones and a
dark screen; a new visitor, for whom the tab is open; Help. Over local HTTP, the website's own page with the places as
paths. Two devices: tests/e2e_accounts.py and tests/e2e_artifact_sync.py."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []; out = Path(out)
site = Site(docs=True); URL = site.start()
PATHS = "window.__paths = true"
NAMES = ['Find the square', 'Light or dark?', 'Follow the piece']      # the easiest first


def hook(pg, name=''):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def hush(pg, ms=300):
    pg.wait_for_timeout(ms); pg.evaluate("Coach.hush && Coach.hush()")


# the right answer to what is asked now, and a wrong one, whichever game is open
RIGHT = "(S.mg.id === 'follow' ? (Mini.reach(S.mg.pc, S.mg.at).includes(S.mg.tg) ? 'y' : 'n') : Mini.dark(S.mg.sq) ? 'd' : 'l')"
WRONG = "(S.mg.id === 'follow' ? (Mini.reach(S.mg.pc, S.mg.at).includes(S.mg.tg) ? 'n' : 'y') : Mini.dark(S.mg.sq) ? 'l' : 'd')"
# where a square is on the screen, as the board is drawn now
XY = "(i) => { const r = document.getElementById('mnb').getBoundingClientRect(), [x, y] = Mini.sq(i === null ? S.mg.sq : i, S.mg.flip); return [r.left + (x + 50) / 800 * r.width, r.top + (y + 50) / 800 * r.height]; }"
STATE = """(() => { const G = S.mg, a = document.querySelector('#mnAsk b'); return {st: G.state, score: G.score, right: G.right, row: G.row, best: G.best, miss: G.miss.length, n: G.n, sq: G.sq, flip: G.flip,
  ask: a ? a.innerText.trim() : '', left: Math.round(Mini.left()), t: !!Mini.T, side: document.getElementById('mnSide').innerText.trim(), ds: document.querySelector('.mngame').dataset.side}; })()"""
MARKS = "[...document.querySelectorAll('#mnb .mnm')].map(m => m.getAttribute('class').replace('mnm ', '') + ':' + m.querySelector('text').textContent)"
TOKEN = "(v) => getComputedStyle(Object.assign(document.body.appendChild(document.createElement('i')), {style: 'color:var(' + v + ')'})).color"


def free(pg):
    """wait until the board takes an answer again (a miss being shown, a turn, the first moments of a new question)"""
    pg.wait_for_function("S.mg && performance.now() >= S.mg.lock && performance.now() - S.mg.asked >= Mini.GAP", timeout=6000); pg.wait_for_timeout(50)


def right(pg, n=1, key=False, touch=False):
    for _ in range(n):
        free(pg); g = pg.evaluate('S.mg.id')
        if g == 'find':
            x, y = pg.evaluate(XY, None)
            if touch: pg.touchscreen.tap(x, y)
            else: pg.mouse.click(x, y)
        else:
            c = pg.evaluate(RIGHT)
            if key: pg.keyboard.press({'d': 'ArrowRight', 'l': 'ArrowLeft', 'y': 'ArrowLeft', 'n': 'ArrowRight'}[c])
            elif touch: pg.tap(f'.mnans.{c}')
            else: pg.click(f'.mnans.{c}')
        pg.wait_for_timeout(45)


def wrong(pg, touch=False):
    """a wrong answer; for Find the square, a tap on the square a knight's jump away. Returns what was pressed."""
    free(pg); g = pg.evaluate('S.mg.id')
    if g == 'find':
        i = pg.evaluate("(S.mg.sq + 17) % 64"); x, y = pg.evaluate(XY, i)
        (pg.touchscreen.tap if touch else pg.mouse.click)(x, y); pg.wait_for_timeout(80); return i
    c = pg.evaluate(WRONG); (pg.tap if touch else pg.click)(f'.mnans.{c}'); pg.wait_for_timeout(80); return c


def end_run(pg):
    """let the clock run out now"""
    pg.evaluate("S.mg.end = performance.now() + 60"); pg.wait_for_function("S.mg && S.mg.state === 'done'", timeout=5000); pg.wait_for_timeout(950)      # (the board's colours come back in a wave)


def reach(pc, s):
    """where a piece can go on an empty board, reckoned plainly"""
    f, r = s % 8, s // 8; got = []
    for t in range(64):
        df, dr = abs(t % 8 - f), abs(t // 8 - r)
        if t == s: continue
        line, diag = df == 0 or dr == 0, df == dr
        if (pc == 'r' and line) or (pc == 'b' and diag) or (pc == 'q' and (line or diag)) or (pc == 'n' and sorted((df, dr)) == [1, 2]): got.append(t)
    return sorted(got)


try:
    with sync_playwright() as p:
        b = launch(p)
        c = b.new_context(viewport={'width': 1280, 'height': 800}); c.add_init_script(PATHS)
        pg = c.new_page(); hook(pg, 'desk'); pg.goto(URL); pg.wait_for_timeout(1200)

        # ---- the tab: the fifth, after Train; its page is Play as and a card a game, each a level harder
        tabs = [t.split('\n')[0].strip() for t in pg.locator('.tabs button').all_inner_texts()]
        assert tabs[4] == 'Mini games' and len(tabs) == 8, tabs
        pg.click('.tabs [data-view="mini"]'); pg.wait_for_timeout(500)
        tip = pg.evaluate("(document.querySelector('.coach .cbub') || {}).innerText || ''"); print('the coach on the tab, first visit:', tip.replace('\n', ' | '))
        assert tip and len(tip) < 90, tip
        hub = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), cs = [...document.querySelectorAll('.mncard')];
          return {view: S.view, path: location.pathname, tab: document.querySelector('.tabs [aria-selected=true]').dataset.view, games: MINI.length, names: cs.map(c => c.querySelector('.mnname').innerText),
            levels: cs.map(c => c.querySelector('.mnpips').getAttribute('aria-label')), pips: cs.map(c => c.querySelectorAll('.mnpips i.on').length), pics: cs.map(c => c.querySelectorAll('.mnpic .q').length),
            pieces: cs.map(c => c.querySelectorAll('.mnpic .mnpc').length), tops: new Set(cs.map(c => Math.round(R(c).top))).size, go: cs.map(c => c.querySelector('.mngo').innerText), best: document.querySelectorAll('.mnbestc').length,
            wide: cs.map(c => Math.round(R(c).width)), foot: Math.max(...cs.map(c => R(c).bottom)) <= innerHeight, depth: Nav.depth(),
            view3: [...document.querySelectorAll('.mnbar [data-mnview]')].map(x => x.innerText.trim() + (x.getAttribute('aria-pressed') === 'true' ? '*' : '')), note: (document.querySelector('.mnbar .mnnote') || {}).innerText, mv: SET.mv}; })()""")
        print('the tab\'s page:', hub)
        assert hub['view'] == 'mini' and hub['path'] == '/mini' and hub['tab'] == 'mini' and hub['games'] == 3 and hub['names'] == NAMES and hub['depth'] == 1, hub
        assert hub['levels'] == ['Level 1 of 3', 'Level 2 of 3', 'Level 3 of 3'] and hub['pips'] == [1, 2, 3] and hub['pics'] == [64, 64, 64] and hub['pieces'] == [0, 0, 1], hub
        assert hub['tops'] == 1 and hub['go'] == ['Play'] * 3 and hub['best'] == 0 and min(hub['wide']) >= 280 and hub['foot'], ('three cards in a row, each a picture, its name and Play', hub)
        assert hub['view3'] == ['White', 'Black', 'Both*'] and hub['note'] == 'The board turns as you play' and hub['mv'] == 'x', ('Play as: both sides to start with', hub)
        hush(pg); pg.screenshot(path=str(out / 'mini_hub.png'))
        pg.click('.tabs [data-view="sandbox"]'); pg.wait_for_timeout(300); pg.click('.tabs [data-view="mini"]'); pg.wait_for_timeout(400)
        assert pg.locator('.coach .cbub').count() == 0 or pg.evaluate("document.querySelector('.coach .cbub').innerText") != tip, 'the tab\'s first word is said once'
        hush(pg)

        # ---- Play as is a setting: it follows the account like the others, and is kept across a reload
        pg.click('.mnbar [data-mnview="w"]'); pg.wait_for_timeout(250)
        v = pg.evaluate("[SET.mv, (Prog.d.prefs.mv || [])[0], Prog.d.set.mv, SET_KEYS.includes('mv'), document.querySelector('.mnbar [aria-pressed=true]').dataset.mnview, !!document.querySelector('.mnbar .mnnote')]")
        assert v == ['w', 'w', 'w', True, 'w', False], ('White: no turning, and nothing said about it', v)
        pg.reload(); pg.wait_for_timeout(1200); hush(pg, 0)
        assert pg.evaluate("[S.view, SET.mv, document.querySelector('.mnbar [aria-pressed=true]').dataset.mnview]") == ['mini', 'w', 'w']

        # ---- the board itself: every square's colour against the chess library, where a square is from either side, and
        # where each piece can go from every square
        assert pg.evaluate("[...Array(64).keys()].every(i => (new Chess().square_color(Mini.name(i)) === 'dark') === Mini.dark(i))"), 'the colours'
        assert pg.evaluate("[Mini.name(0), Mini.name(7), Mini.name(63), Mini.dark(0), Mini.dark(7)]") == ['a1', 'h1', 'h8', True, False]
        assert pg.evaluate("[Mini.sq(0, false), Mini.sq(0, true), Mini.sq(63, false), Mini.sq(63, true), Mini.sq(7, false), Mini.sq(7, true)]") == [[0, 700], [700, 0], [700, 0], [0, 700], [700, 700], [0, 0]], 'a1 is White\'s left corner and Black\'s far right'
        got = pg.evaluate("[...'rbnq'].map(p => [...Array(64).keys()].map(s => Mini.reach(p, s).slice().sort((a, b) => a - b)))")
        for k, pc in enumerate('rbnq'):
            for s in range(64): assert got[k][s] == reach(pc, s), (pc, s, got[k][s], reach(pc, s))
        print('where a piece can go: 256 squares checked; a knight in the corner has', len(got[2][0]), 'and a queen in the middle', len(got[3][27]))

        # ================================================================ Light or dark? (from White's side)
        pg.click('[data-mini="colours"]'); pg.wait_for_timeout(500)
        tip2 = pg.evaluate("(document.querySelector('.coach .cbub') || {}).innerText || ''"); print('the coach in the game, first visit:', tip2.replace('\n', ' | '))
        assert 'a1' in tip2, tip2
        g = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), G = S.mg, q = [...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill), bg = e => getComputedStyle(e).backgroundColor, tok = %s;
          return {path: location.pathname, st: G.state, ask: document.querySelector('#mnAsk b').innerText.trim(), name: Mini.name(G.sq), squares: q.length, kinds: new Set(q).size, blank: document.getElementById('mnb').classList.contains('blank'), end: G.end, t: !!Mini.T,
            up: document.getElementById('mnUp').innerText.replace(/\\n/g, ' | '), depth: Nav.depth(), ans: [...document.querySelectorAll('.mnans')].map(a => a.innerText.trim().split('\\n')[0]), keys: [...document.querySelectorAll('.mnans kbd')].map(k => k.innerText),
            tiles: [bg(document.querySelector('.mnans.l')) === tok('--sq-light'), bg(document.querySelector('.mnans.d')) === tok('--sq-dark')], plate: [bg(document.getElementById('mnAsk')) === tok('--ink'), getComputedStyle(document.querySelector('#mnAsk b')).color === tok('--bg')],
            side: document.getElementById('mnSide').innerText.trim(), ds: document.querySelector('.mngame').dataset.side, rail: bg(document.querySelector('.mnrail')) === tok('--evw'), co: [...document.querySelectorAll('#mnb .mnco')].map(t => t.textContent).join(''),
            act: Math.round(R(document.getElementById('mnAct')).bottom), ih: innerHeight, page: document.documentElement.scrollHeight, board: Math.round(R(document.getElementById('mnb')).width),
            flush: [Math.round(R(document.getElementById('mnClock')).bottom - R(document.getElementById('mnb')).top), Math.round(R(document.querySelector('.mnrail')).top - R(document.getElementById('mnb')).bottom), Math.round(R(document.getElementById('mnClock')).width - R(document.getElementById('mnb')).width)],
            score: document.getElementById('mnScore').innerText, eng: !!EngineUI.host, rules: [...document.querySelectorAll('.mnpanel > .bul li')].map(l => l.innerText), lv: document.querySelector('.mnpanel .mnpips').getAttribute('aria-label'),
            view3: [...document.querySelectorAll('.mnpanel [data-mnview]')].map(x => x.getAttribute('aria-pressed')).join()}; })()""" % TOKEN)
        print('a game opened:', g)
        assert g['path'] == '/mini/colours' and g['st'] == 'armed' and re.fullmatch(r'[a-h][1-8]', g['ask']) and g['ask'] == g['name'] and g['depth'] == 2, g
        assert g['squares'] == 64 and g['kinds'] == 1 and g['blank'] and g['end'] == 0 and not g['t'] and g['score'] == '0' and not g['eng'], ('the board is blank and the clock waits', g)
        assert g['up'] == 'Mini games | Light or dark?' and g['ans'] == ['Light', 'Dark'] and g['keys'] == ['←', '→'] and g['tiles'] == [True, True] and g['plate'] == [True, True], ('the two answers are the two colours, the question on a dark plate', g)
        assert g['side'] == 'White' and g['ds'] == 'w' and g['rail'] and g['co'] == '8a7b6c5d4e3f2g1h' and g['view3'] == 'true,false,false', ('from White\'s side: its strip under the board, its letters and numbers', g)
        assert g['flush'] == [0, 0, 0], ('the clock is the board\'s top edge and the strip its bottom one', g['flush'])
        assert g['act'] <= g['ih'] and g['page'] <= g['ih'] + 1 and g['board'] >= 400, ('the question, the board and the answers are one screen', g)
        assert g['rules'] == ['30 seconds, from your first answer', 'A miss costs 3 seconds'] and g['lv'] == 'Level 2 of 3', g
        assert pg.inner_text('.mnnext > span:last-child').strip() == 'Quick eye at 15 in one run', 'the next badge and what it asks'
        pg.wait_for_timeout(700); assert pg.evaluate("[S.mg.state, S.mg.end]") == ['armed', 0], 'still waiting for the first answer'
        hush(pg, 0); pg.screenshot(path=str(out / 'mini_armed.png'))

        # a right answer: the clock starts, the square shows in its own colour where it stands, the next is asked
        free(pg); s0 = pg.evaluate(STATE); c0 = pg.evaluate(RIGHT); pg.click(f'.mnans.{c0}'); pg.wait_for_timeout(60)
        s1 = pg.evaluate(STATE)
        shown = pg.evaluate(f"""(() => {{ const q = document.querySelector('#mnb .q[data-q="{s0['sq']}"]'), tok = {TOKEN};
          return {{on: q.classList.contains('on'), n: document.querySelectorAll('#mnb .q.on').length, marks: {MARKS}, snd: Sound.last, hit: [...document.querySelectorAll('.mnans.hit')].map(a => a.dataset.ans), want: tok('--sq-' + (Mini.dark({s0['sq']}) ? 'dark' : 'light')),
            tape: [...document.querySelectorAll('#mnTape i')].map(i => i.className), st: document.querySelector('.mngame').dataset.st, view: getComputedStyle(document.querySelector('.mnpanel .mnview')).pointerEvents}}; }})()""")
        print('a right answer:', s1, shown)
        assert s1['st'] == 'run' and s1['score'] == 1 and s1['row'] == 1 and s1['t'] and 29000 < s1['left'] <= 30000 and s1['sq'] != s0['sq'] and s1['ask'] == pg.evaluate("Mini.name(S.mg.sq)"), s1
        assert shown['on'] and shown['n'] == 1 and shown['marks'] == ['ok:' + s0['ask']] and shown['snd'] == 'move' and shown['hit'] == [c0] and shown['tape'] == ['ok'] and shown['st'] == 'run' and shown['view'] == 'none', shown
        pg.wait_for_timeout(400)      # (the colour comes in)
        assert pg.evaluate(f"getComputedStyle(document.querySelector('#mnb .q[data-q=\"{s0['sq']}\"]')).fill") == shown['want'], 'in its own colour'
        assert pg.locator('.coach .cbub').count() == 0 and pg.evaluate('EngineUI.host') is None, 'no coach and no engine during a run'
        pg.evaluate("Mini.setView('b')"); assert pg.evaluate("[SET.mv, S.mg.flip]") == ['w', False], 'Play as is not changed under a run'
        # the keys: the arrows, and L and D
        assert pg.evaluate("document.getElementById('mnRow').hidden"), 'no run to speak of yet'
        right(pg, 3, key=True)
        free(pg); k = pg.evaluate(RIGHT); pg.keyboard.press('d' if k == 'd' else 'l'); pg.wait_for_timeout(60)
        s2 = pg.evaluate(STATE); assert s2['score'] == 5 and s2['row'] == 5, s2
        assert pg.evaluate("[document.getElementById('mnRow').hidden, document.getElementById('mnRow').innerText.trim(), document.getElementById('mnScore').innerText]") == [False, '5', '5'], 'five in a row beside the score'
        pg.screenshot(path=str(out / 'mini_run.png'))

        # a miss: three seconds off the clock, the right colour shown for a moment (the square asked stays up, and no
        # answer is taken meanwhile), then the next square
        free(pg); s3 = pg.evaluate(STATE); w = pg.evaluate(WRONG)
        geo0 = pg.evaluate("(() => { const R = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round); }; return [R(document.getElementById('mnb')), R(document.getElementById('mnClock')), R(document.querySelector('.mnhud')), R(document.getElementById('mnAct'))]; })()")
        pg.click(f'.mnans.{w}'); pg.wait_for_timeout(60)
        s4 = pg.evaluate(STATE)
        miss = pg.evaluate(f"""({{marks: {MARKS}, hit: [...document.querySelectorAll('.mnans.hit')].map(a => a.dataset.ans), no: [...document.querySelectorAll('.mnans.no')].map(a => a.dataset.ans),
          say: document.getElementById('mnSay').innerText, snd: Sound.last, old: document.querySelectorAll('.mnfloat.pen').length,
          row: [document.getElementById('mnRow').hidden, document.getElementById('mnRow').classList.contains('lost'), document.getElementById('mnRow').innerText.trim()],
          fx: [...document.querySelectorAll('#mnfx > i')].map(e => e.className.split(' ')[0]), layer: (() => {{ const f = document.getElementById('mnfx'), c = getComputedStyle(f); return [c.position, c.pointerEvents, f.parentNode === document.body, f.getAttribute('aria-hidden')]; }})()}})""")
        print('a miss:', s4, miss)
        assert s4['score'] == 5 and s4['row'] == 0 and s4['miss'] == 1 and s4['ask'] == s3['ask'] and 2800 <= s3['left'] - s4['left'] <= 3400, ('three seconds, and the square stays up', s3, s4)
        other = 'd' if w == 'l' else 'l'
        assert miss['marks'] == ['bad:' + s3['ask']] and miss['hit'] == [other] and miss['no'] == [w] and miss['snd'] == 'wrong' and miss['old'] == 0, miss
        assert miss['say'] == f"{s3['ask']} is {'dark' if other == 'd' else 'light'}.", miss['say']
        # the miss is seen to take its seconds: a shot is on its way from the wrong answer to the rail, which still looks
        # whole until it lands (the piece it will lose is drawn in the rail's own colour); the run of five goes out
        assert miss['fx'].count('mnshot') == 4 and miss['fx'].count('mnghost') == 1 and 'mntag' not in miss['fx'] and miss['layer'] == ['fixed', 'none', True, 'true'], ('a shot from the answer to the clock, in a layer of its own', miss)
        assert miss['row'] == [False, True, '5'], ('the run that ended is shown going out', miss['row'])
        pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(40)
        assert pg.evaluate("[S.mg.score, S.mg.miss.length, S.mg.log.length]") == [5, 1, 6], 'no answer is taken while the miss is shown'
        # it lands: the piece breaks off in shards, a tag on the rail says what was lost, the board's edge goes red and
        # the board jolts. The tag sits on the rail where the seconds went, and nothing in the stage has changed place
        pg.wait_for_selector('#mnfx .mntag', timeout=1500, state='attached')
        land = pg.evaluate("""(() => { const R = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round); }, c = document.getElementById('mnClock'), cr = c.getBoundingClientRect(), t = document.querySelector('#mnfx .mntag').getBoundingClientRect(),
            fill = c.firstElementChild.getBoundingClientRect(), sh = [...document.querySelectorAll('#mnfx .mnshard')], G = S.mg, tot = Mini.game(G.id).secs * 1000;
          return {tag: document.querySelector('#mnfx .mntag').innerText, shards: sh.length, shot: document.querySelectorAll('#mnfx .mnshot').length, ghost: document.querySelectorAll('#mnfx .mnghost').length, vig: document.querySelectorAll('#mnfx .mnvig').length, boom: document.querySelectorAll('#mnfx .mnboom').length,
            flash: c.classList.contains('hit'), ouch: document.getElementById('mnb').classList.contains('ouch'), onRail: Math.abs((t.top + t.bottom) / 2 - (cr.top + cr.bottom) / 2) < 14, inRail: t.left >= cr.left - 2 && t.right <= cr.right + 2,
            atCut: (t.left + t.right) / 2 - fill.right, lost: cr.width * Mini.MISS * 1000 / tot, tagBg: getComputedStyle(document.querySelector('#mnfx .mntag')).backgroundColor,
            geo: [R(document.getElementById('mnb')), R(c), R(document.querySelector('.mnhud')), R(document.getElementById('mnAct'))], wide: Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth) <= innerWidth}; })()""")
        print('the miss lands on the clock:', land)
        assert land['tag'] == '−3s' and 3 <= land['shards'] <= 7 and land['vig'] == 1 and land['boom'] == 1 and land['ghost'] == 0 and land['flash'] and land['ouch'], land
        assert land['onRail'] and land['inRail'] and -6 <= land['atCut'] <= land['lost'] + 6 and land['tagBg'] == pg.evaluate(TOKEN, '--arr-r'), ('the tag is on the rail, over the seconds that went', land)
        assert land['geo'] == geo0 and land['wide'], ('the stage stands still under it', geo0, land['geo'])
        pg.screenshot(path=str(out / 'mini_miss.png'))
        pg.wait_for_timeout(750)
        s5 = pg.evaluate(STATE); assert s5['ask'] != s3['ask'] and s5['st'] == 'run' and pg.locator('.mnans.no, .mnans.hit').count() == 0, s5
        pg.wait_for_timeout(700)
        assert pg.evaluate("[document.querySelectorAll('#mnfx > i').length, document.getElementById('mnRow').hidden, document.getElementById('mnRow').classList.contains('lost'), document.getElementById('mnb').classList.contains('ouch')]") == [0, True, False, False], 'and then it is gone: nothing is left over the page'
        assert pg.evaluate(MARKS) == ['bad:' + s3['ask']], 'the missed square stays on the board until the next answer'
        right(pg, 3)
        assert pg.evaluate("[S.mg.n, S.mg.flip, document.querySelector('#mnb .mnco').textContent]") == [9, False, '8'], 'Play as White: nine answers and the board has not turned'

        # the end: the board is back, the miss ringed; the result, and what is kept
        xp0 = pg.evaluate('Level.xp()')
        end_run(pg)
        d = pg.evaluate(f"""(() => {{ const G = S.mg, R = Mini.rd('colours'), q = [...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill);
          return {{st: G.state, t: !!Mini.T, head: document.getElementById('mnAsk').innerText.replace(/\\s+/g, ' ').trim(), show: document.getElementById('mnb').classList.contains('show'), kinds: new Set(q).size,
            rings: {MARKS}, box: document.querySelector('.mnpanel .donebox h4').innerText, hud: document.querySelector('.mnpts').innerText.trim(), tape: [document.querySelectorAll('.donebox .mntape i').length, document.querySelectorAll('.donebox .mntape i.bad').length],
            tiles: [...document.querySelectorAll('.mnpanel .donebox .mnt')].map(t => t.innerText.replace(/\\n/g, ' ')), missed: [...document.querySelectorAll('.mnpanel .donebox .mnsq')].map(x => x.innerText.trim().split(/\\s/)[0]),
            again: (document.getElementById('mnAgain') || {{}}).innerText, ans: document.querySelectorAll('.mnans').length, rec: [R.n, R.ok, R.best, R.row, R.r.reduce((a, x) => a + x, 0), R.w.reduce((a, x) => a + x, 0), R.r.length], snd: Sound.last, eng: !!EngineUI.host}}; }})()""")
        print('the end of a run:', d)
        assert d['st'] == 'done' and not d['t'] and d['head'] == '8 squares' and d['show'] and d['kinds'] == 2 and d['rings'] == ['bad:' + s3['ask']], d
        assert d['box'] == 'New best' and d['hud'] == 'New best' and d['tiles'] == ['8 Right', '1 Missed', '5 In a row'] and d['tape'] == [9, 1] and d['missed'] == [s3['ask']] and d['again'] == 'Play again' and d['ans'] == 0 and d['snd'] == 'win' and not d['eng'], d
        assert d['rec'] == [1, 0, 8, 5, 8, 1, 64], ('one run, its best, its longest run, every answer by its square', d['rec'])
        assert pg.evaluate('Level.xp()') == xp0 and pg.evaluate('mgXP(Prog.d)') == 0, 'a run short of ten earns no points'
        hush(pg); pg.screenshot(path=str(out / 'mini_done.png'))

        # again (Enter, held a while: it plays again once, and the new run waits for a press of its own): a new run, the
        # board blank; ten right or more earns its points, and fifteen the first badge
        pg.keyboard.down('Enter'); pg.wait_for_timeout(120)
        for _ in range(6): pg.keyboard.down('Enter'); pg.wait_for_timeout(40)
        pg.keyboard.up('Enter'); pg.wait_for_timeout(200)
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
        assert pg.evaluate("[document.querySelector('.mnpanel .donebox h4').innerText, document.querySelector('.mnwas').innerText.trim(), Mini.rd('colours').best, Mini.rd('colours').n]") == ["Time's up", 'Best 15', 15, 3]

        # ---- a run that is left is dropped: the bar goes back to the games, nothing is kept, and the clock is stopped
        pg.click('#mnAgain'); pg.wait_for_timeout(250); right(pg, 4)
        pg.click('#mnUp'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.view, S.mini || null, S.mg || null, Mini.T, location.pathname, Mini.rd('colours').n]") == ['mini', None, None, 0, '/mini', 3], 'left: dropped'
        card = pg.evaluate("[...document.querySelectorAll('.mncard')].map(c => (c.querySelector('.mnbestc') || {innerText: ''}).innerText.trim())"); print('the cards after three runs:', card)
        assert card == ['', 'Best 15', ''], card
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
        assert pg.evaluate("[S.view, S.mini || null, document.querySelectorAll('.mncard').length]") == ['mini', None, 3]

        # ---- both sides: a run starts from White's, and after six answers the board turns to Black's. The side is named
        # beside the question, the strip under the board is its colour, the letters and numbers are turned, and the square
        # last answered is where that square now is. In this game the turn holds nothing up.
        pg.click('.mnbar [data-mnview="x"]'); pg.wait_for_timeout(250)
        assert pg.evaluate("[SET.mv, (document.querySelector('.mnbar .mnnote') || {}).innerText]") == ['x', 'The board turns as you play']
        pg.click('[data-mini="colours"]'); pg.wait_for_timeout(400); hush(pg, 0)
        assert pg.evaluate("[S.mg.flip, document.querySelector('.mnpanel .mnnote').innerText]") == [False, 'The board turns every 6 squares']
        right(pg, 5); assert pg.evaluate("[S.mg.flip, S.mg.n]") == [False, 5]
        free(pg); sq6 = pg.evaluate('S.mg.sq'); c6 = pg.evaluate(RIGHT); pg.click(f'.mnans.{c6}'); pg.wait_for_timeout(40)
        t = pg.evaluate(f"""(() => {{ const G = S.mg, m = document.querySelector('#mnb .mnm rect'), [x, y] = Mini.sq({sq6}, true), tok = {TOKEN};
          return {{flip: G.flip, n: G.n, side: document.getElementById('mnSide').innerText.trim(), ds: document.querySelector('.mngame').dataset.side, turn: document.getElementById('mnb').classList.contains('turn'),
            co: [...document.querySelectorAll('#mnb .mnco')].map(t => t.textContent).join(''), mark: [+m.getAttribute('x') - 6, +m.getAttribute('y') - 6], at: [x, y], on: document.querySelector('#mnb .q.on').dataset.q,
            open: performance.now() >= G.lock, say: document.getElementById('mnSay').innerText}}; }})()""")
        print('the board turns:', t)
        assert t['flip'] and t['n'] == 6 and t['side'] == 'Black' and t['ds'] == 'b' and t['turn'] and t['co'] == '1h2g3f4e5d6c7b8a' and t['mark'] == t['at'] and t['on'] == str(sq6) and t['open'] and t['say'] == "Black's side.", t
        pg.wait_for_timeout(450); assert pg.evaluate(f"getComputedStyle(document.querySelector('.mnrail')).backgroundColor === ({TOKEN})('--evb')"), 'the strip under the board is Black\'s'
        right(pg, 1); assert pg.evaluate("S.mg.score") == 7, 'an answer straight after the turn counts'
        pg.screenshot(path=str(out / 'mini_black.png'))
        right(pg, 5); assert pg.evaluate("[S.mg.n, S.mg.flip, document.getElementById('mnSide').innerText.trim()]") == [12, False, 'White'], 'and back after six more'
        end_run(pg)
        pg.click('#mnAgain'); pg.wait_for_timeout(300)
        assert pg.evaluate("[S.mg.state, S.mg.flip, document.getElementById('mnSide').innerText.trim(), document.querySelector('.mngame').dataset.side]") == ['armed', True, 'Black', 'b'], 'the next run starts from the other side'
        # Play as Black, picked beside the game while nothing is running: this run is Black's from its first square, and stays
        pg.click('.mnpanel [data-mnview="b"]'); pg.wait_for_timeout(300)
        assert pg.evaluate("[SET.mv, S.mg.state, S.mg.flip, !!document.querySelector('.mnpanel .mnnote')]") == ['b', 'armed', True, False]
        right(pg, 7); assert pg.evaluate("[S.mg.n, S.mg.flip]") == [7, True], 'Black throughout'
        pg.evaluate("Mini.leave()"); pg.wait_for_timeout(300)

        # ================================================================ one press, one answer
        # A key held down is one press, however long it is held: its repeats answer nothing, and the same key answers
        # again only once it has been let go. (A key held a moment too long used to answer the next square as well.)
        pg.click('.mnbar [data-mnview="w"]'); pg.wait_for_timeout(200); pg.click('[data-mini="colours"]'); pg.wait_for_timeout(400); hush(pg)
        key = lambda c: 'ArrowRight' if c == 'd' else 'ArrowLeft'
        N = "[S.mg.n, S.mg.score, S.mg.miss.length]"
        free(pg); k = key(pg.evaluate(RIGHT)); pg.keyboard.down(k); pg.wait_for_timeout(40)
        assert pg.evaluate(N) == [1, 1, 0], 'the press itself answers'
        for _ in range(14): pg.keyboard.down(k); pg.wait_for_timeout(35)        # held: the key repeats (the browser says so)
        assert pg.evaluate(N) == [1, 1, 0], ('a held key answers once: half a second of repeats and the next square is untouched', pg.evaluate(N))
        pg.keyboard.up(k); free(pg)
        k2 = key(pg.evaluate(RIGHT)); pg.keyboard.press(k2); pg.wait_for_timeout(40)
        assert pg.evaluate(N) == [2, 2, 0], 'let go and pressed again: the next answer, the same key or the other'
        # a system that does not mark its repeats: the key goes down again without having come up, or "comes up" and
        # goes down in the same instant. Neither is a press
        free(pg); fire = "(a) => { for (const [t, k] of a) document.dispatchEvent(new KeyboardEvent(t, {key: k, code: k, bubbles: true})); }"
        k3 = key(pg.evaluate(RIGHT)); pg.evaluate(fire, [['keydown', k3]]); pg.wait_for_timeout(200)
        assert pg.evaluate(N) == [3, 3, 0]
        pg.evaluate(fire, [['keydown', k3], ['keydown', k3], ['keyup', k3], ['keydown', k3], ['keyup', k3], ['keydown', k3]]); pg.wait_for_timeout(60)
        assert pg.evaluate(N) == [3, 3, 0], ('still down, or up and down at once: the same press', pg.evaluate(N))
        pg.evaluate(fire, [['keyup', k3]]); pg.wait_for_timeout(60)
        # the other key while the first is still down is a press of its own (two fingers, as fast players use them)
        free(pg); a, b2 = key(pg.evaluate(RIGHT)), None
        pg.keyboard.down(a); pg.wait_for_timeout(40); free(pg); b2 = key(pg.evaluate(RIGHT))
        other = b2 if b2 != a else None
        if other: pg.keyboard.down(other); pg.wait_for_timeout(40); assert pg.evaluate(N) == [5, 5, 0], ('the other key, with the first still held', pg.evaluate(N)); pg.keyboard.up(other)
        pg.keyboard.up(a)
        # ---- and a question takes no answer in its first moments: a second tap that lands at once was meant for the
        # square before. It is dropped, not counted as a miss; a moment later the same key answers
        free(pg); n0 = pg.evaluate(N); gap = pg.evaluate("Mini.GAP"); assert 100 <= gap <= 200, gap
        r1 = pg.evaluate(RIGHT); pg.keyboard.press(key(r1)); pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowRight')
        since = pg.evaluate("performance.now() - S.mg.asked")
        n1 = pg.evaluate(N); assert since < gap and n1 == [n0[0] + 1, n0[1] + 1, 0], ('three presses in a few milliseconds: one answer', since, n0, n1)
        r2 = pg.evaluate(RIGHT); pg.click(f'.mnans.{r2}') if pg.evaluate("performance.now() - S.mg.asked") < gap - 60 else None       # a click in that moment is dropped the same way
        free(pg); pg.keyboard.press(key(pg.evaluate(RIGHT))); pg.wait_for_timeout(40)
        n2 = pg.evaluate(N); assert n2[2] == 0 and n2[0] == n2[1] and n2[0] >= n1[0] + 1, ('and after it, the key answers', n1, n2)
        # a miss is shown for longer than the buffer, and the buffer starts again with the square after it
        free(pg); wr = pg.evaluate(WRONG); pg.keyboard.press(key(wr)); pg.wait_for_timeout(30)
        m0 = pg.evaluate(N); assert m0[2] == 1
        for _ in range(3): pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(120)
        assert pg.evaluate(N) == m0, 'keys hammered while the miss is up answer nothing'
        pg.wait_for_function("performance.now() >= S.mg.lock"); pg.keyboard.press('ArrowLeft'); t = pg.evaluate("performance.now() - S.mg.asked")
        assert t >= gap or pg.evaluate(N) == m0, ('nor does one that lands as the next square comes up', t, pg.evaluate(N), m0)
        # a held Enter on a button that has the focus presses it once, not again and again
        free(pg); c1 = pg.evaluate(RIGHT); pg.focus(f'.mnans.{c1}'); h0 = pg.evaluate(N)
        pg.keyboard.down('Enter'); pg.wait_for_timeout(40)
        for _ in range(8): pg.keyboard.down('Enter'); pg.wait_for_timeout(40)
        pg.keyboard.up('Enter'); h1 = pg.evaluate(N)
        assert h1[0] == h0[0] + 1 and h1[1] == h0[1] + 1, ('Enter held on an answer: one answer', h0, h1)
        n9 = pg.evaluate("Mini.rd('colours').n"); hush(pg); pg.evaluate("Mini.leave()"); pg.wait_for_timeout(300)
        assert pg.evaluate("Mini.rd('colours').n") == n9, 'a run that is left is dropped, as ever'

        # ================================================================ Find the square
        pg.click('.mnbar [data-mnview="w"]'); pg.wait_for_timeout(200)
        pg.click('[data-mini="find"]'); pg.wait_for_timeout(500)
        tipf = pg.evaluate("(document.querySelector('.coach .cbub') || {}).innerText || ''"); print('the coach in Find the square, first visit:', tipf.replace('\n', ' | '))
        assert 'a1' in tipf, tipf
        f = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), G = S.mg, q = [...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill), bd = document.getElementById('mnb');
          return {path: location.pathname, st: G.state, ask: document.querySelector('#mnAsk b').innerText.trim(), name: Mini.name(G.sq), kinds: new Set(q).size, co: document.querySelectorAll('#mnb .mnco').length, coords: SET.coords, text: bd.textContent.trim(),
            tap: bd.classList.contains('tap'), ans: document.querySelectorAll('.mnans').length, cap: document.getElementById('mnCap').innerText, up: document.getElementById('mnUp').innerText.replace(/\\n/g, ' | '),
            rules: [...document.querySelectorAll('.mnpanel > .bul li')].map(l => l.innerText), lv: document.querySelector('.mnpanel .mnpips').getAttribute('aria-label'), next: document.querySelector('.mnnext > span:last-child').innerText.trim(),
            act: Math.round(R(document.getElementById('mnAct')).bottom), ih: innerHeight, page: document.documentElement.scrollHeight, board: Math.round(R(bd).width)}; })()""")
        print('Find the square opened:', f)
        assert f['path'] == '/mini/find' and f['st'] == 'armed' and f['ask'] == f['name'] and f['up'] == 'Mini games | Find the square' and f['lv'] == 'Level 1 of 3', f
        assert f['kinds'] == 2 and f['co'] == 0 and f['coords'] is True and f['text'] == '' and f['tap'] and f['ans'] == 0 and f['cap'] == 'Tap the square', ('the board in its colours, with no letter and no number on it, and nothing to press but the board', f)
        assert f['rules'] == ['30 seconds, from your first tap', 'A miss costs 3 seconds'] and f['next'] == 'Map reader at 12 in one run' and f['act'] <= f['ih'] and f['page'] <= f['ih'] + 1 and f['board'] >= 400, f
        hush(pg, 0); pg.screenshot(path=str(out / 'mini_find_armed.png'))
        # a right tap: the square is ringed with its name, the next is asked
        s0 = pg.evaluate(STATE); right(pg)
        s1 = pg.evaluate(STATE); m1 = pg.evaluate(MARKS)
        assert s1['st'] == 'run' and s1['score'] == 1 and s1['t'] and s1['sq'] != s0['sq'] and m1 == ['ok:' + s0['ask']] and pg.evaluate("[Sound.last, document.getElementById('mnCap').innerText]") == ['move', ''], (s1, m1)
        # a corner tapped by where it is on the screen: the bottom left one is a1 from White's side
        pg.evaluate("Mini._pick = Mini._pick || Mini.pick; Mini.pick = () => 0; S.mg.sq = 0; Mini.ask(S.mg); 0")
        r = pg.evaluate("(() => { const r = document.getElementById('mnb').getBoundingClientRect(); return [r.left + 5, r.bottom - 5, r.right - 5, r.top + 5]; })()")
        free(pg); pg.mouse.click(r[0], r[1]); pg.wait_for_timeout(60)
        assert pg.evaluate("[S.mg.score, S.mg.last.ok, S.mg.last.x]") == [2, True, 0], 'the bottom left corner is a1'
        pg.evaluate("void (Mini.pick = Mini._pick)")
        # a miss: the square tapped is named in red, the one asked is ringed, three seconds go, and no tap is taken meanwhile
        s2 = pg.evaluate(STATE); free(pg); i = pg.evaluate("(S.mg.sq + 17) % 64"); xi, yi = pg.evaluate(XY, i); pg.mouse.click(xi, yi)
        fly = pg.evaluate("(() => { const e = document.querySelector('#mnfx .mnshot'); const k = e.getAnimations()[0].effect.getKeyframes(), n = t => t.match(/-?[\\d.]+/g).slice(0, 2).map(Number), c = document.getElementById('mnClock').getBoundingClientRect(); return {from: n(k[0].transform), to: n(k[k.length - 1].transform), rail: [c.left, c.right, (c.top + c.bottom) / 2]}; })()")
        assert abs(fly['from'][0] - xi) < 2 and abs(fly['from'][1] - yi) < 2 and fly['rail'][0] <= fly['to'][0] <= fly['rail'][1] and abs(fly['to'][1] - fly['rail'][2]) < 2, ('the shot flies from the square that was tapped to the rail', fly, xi, yi)
        pg.wait_for_timeout(60)
        s3 = pg.evaluate(STATE); mm = pg.evaluate(MARKS); nm = pg.evaluate(f"Mini.name({i})")
        print('a miss in Find the square:', s3, mm)
        assert s3['score'] == 2 and s3['row'] == 0 and s3['miss'] == 1 and s3['ask'] == s2['ask'] and 2800 <= s2['left'] - s3['left'] <= 3400 and mm == ['bad:' + nm, 'want:' + s2['ask']], (s2, s3, mm)
        assert pg.evaluate("[document.getElementById('mnCap').innerText, document.getElementById('mnCap').classList.contains('bad'), document.getElementById('mnSay').innerText, document.querySelectorAll('#mnfx .mnshot').length, Sound.last]") == [f'You tapped {nm}', True, f'You tapped {nm}.', 4, 'wrong']
        x, y = pg.evaluate(XY, None); pg.mouse.click(x, y); pg.wait_for_timeout(40)
        assert pg.evaluate("[S.mg.score, S.mg.n]") == [2, 3], 'no tap is taken while the miss is shown'
        pg.screenshot(path=str(out / 'mini_find_miss.png'))
        free(pg); pg.wait_for_timeout(60)
        assert pg.evaluate(MARKS) == ['want:' + s2['ask']] and pg.evaluate("document.getElementById('mnCap').innerText") == '' and pg.evaluate(STATE)['ask'] != s2['ask'], 'then the next square, the one that was asked still ringed'
        right(pg, 4); end_run(pg)
        d = pg.evaluate(f"""(() => {{ const R = Mini.rd('find'); return {{head: document.getElementById('mnAsk').innerText.replace(/\\s+/g, ' ').trim(), rings: {MARKS}, tap: document.getElementById('mnb').classList.contains('tap'), tiles: [...document.querySelectorAll('.donebox .mnt')].map(t => t.innerText.replace(/\\n/g, ' ')),
          rec: [R.n, R.ok, R.best, R.row, R.r.reduce((a, x) => a + x, 0), R.w.reduce((a, x) => a + x, 0), R.w.length], again: !!document.getElementById('mnAgain')}}; }})()""")
        print('the end of a run of Find the square:', d)
        assert d['head'] == '6 squares' and d['rings'] == ['bad:' + s2['ask']] and not d['tap'] and d['tiles'] == ['6 Right', '1 Missed', '4 In a row'] and d['rec'] == [1, 0, 6, 4, 6, 1, 64] and d['again'], d
        x, y = pg.evaluate(XY, 20); pg.mouse.click(x, y); pg.wait_for_timeout(60); assert pg.evaluate("[S.mg.state, S.mg.n]") == ['done', 7], 'a tap on the board after the end is no answer'
        hush(pg); pg.screenshot(path=str(out / 'mini_find_done.png'))

        # from Black's side the board is turned: a1 is the far corner on the right, and h8 the near one on the left
        pg.click('.mnpanel [data-mnview="b"]'); pg.wait_for_timeout(250); pg.click('#mnAgain'); pg.wait_for_timeout(300)
        assert pg.evaluate("[S.mg.flip, document.getElementById('mnSide').innerText.trim(), document.querySelectorAll('#mnb .mnco').length]") == [True, 'Black', 0]
        pg.evaluate("Mini._pick = Mini._pick || Mini.pick; Mini.pick = () => 0; S.mg.sq = 0; Mini.ask(S.mg); 0")
        r = pg.evaluate("(() => { const r = document.getElementById('mnb').getBoundingClientRect(); return [r.left + 5, r.bottom - 5, r.right - 5, r.top + 5]; })()")
        free(pg); pg.mouse.click(r[2], r[3]); pg.wait_for_timeout(60)
        assert pg.evaluate("[S.mg.score, S.mg.last.x]") == [1, 0], 'the top right corner is a1 from Black\'s side'
        pg.evaluate("Mini.pick = () => 63; S.mg.sq = 63; Mini.ask(S.mg); 0"); free(pg); pg.mouse.click(r[0], r[1]); pg.wait_for_timeout(60)
        assert pg.evaluate("[S.mg.score, S.mg.last.x]") == [2, 63], 'and the bottom left one is h8'
        pg.evaluate("Mini.pick = Mini._pick; Mini.leave(); 0"); pg.wait_for_timeout(300)

        # both sides: the board turns after six taps, and while it turns the clock is stopped and no tap is taken
        pg.click('.mnbar [data-mnview="x"]'); pg.wait_for_timeout(200); pg.click('[data-mini="find"]'); pg.wait_for_timeout(400); hush(pg, 0)
        assert pg.evaluate("S.mg.flip") is False
        right(pg, 5); e0 = pg.evaluate("S.mg.end")
        free(pg); x, y = pg.evaluate(XY, None); pg.mouse.click(x, y); pg.wait_for_timeout(40)
        t = pg.evaluate("({flip: S.mg.flip, n: S.mg.n, held: S.mg.lock - performance.now(), more: S.mg.end, turn: document.getElementById('mnb').classList.contains('turn'), side: document.getElementById('mnSide').innerText.trim(), ms: Mini.TURNMS})")
        print('Find the square turns:', t)
        assert t['flip'] and t['n'] == 6 and t['turn'] and t['side'] == 'Black' and 300 < t['held'] <= t['ms'] and abs(t['more'] - e0 - t['ms']) < 2, ('the clock waits for the turn', t, e0)
        x, y = pg.evaluate(XY, None); pg.mouse.click(x, y); pg.wait_for_timeout(40); assert pg.evaluate("S.mg.n") == 6, 'no tap while the board turns'
        pg.screenshot(path=str(out / 'mini_find_turn.png'))
        right(pg, 6); assert pg.evaluate("[S.mg.score, S.mg.n, S.mg.flip]") == [12, 12, False], 'six from Black\'s side, tapped where they are, and the board is White\'s again'
        # the spin's class goes with the spin, and a miss after a turn is named at once (left on, the class made every
        # label on the board fade in late for the rest of the run)
        free(pg); pg.wait_for_timeout(140)
        assert not pg.evaluate("document.getElementById('mnb').classList.contains('turn')"), 'the spin is over: its class is gone'
        wrong(pg); pg.wait_for_timeout(60)
        lab = pg.evaluate("[...document.querySelectorAll('#mnb .mnm text')].map(t => [getComputedStyle(t).animationName, +getComputedStyle(t).opacity])")
        assert len(lab) == 2 and all(a == 'none' and o == 1 for a, o in lab), ('after a turn a miss is named at once', lab)
        free(pg)
        end_run(pg)
        assert pg.evaluate("[Mini.rd('find').best, !!(Prog.d.badges || {}).mf12, !!(Prog.d.badges || {}).mf20, mgXP(Prog.d) === 3 * XP.mini]") == [12, True, False, True], 'twelve found: its first badge, and its points'
        hush(pg); pg.evaluate("Mini.leave()"); pg.wait_for_timeout(300)

        # ================================================================ Follow the piece
        pg.click('.mnbar [data-mnview="w"]'); pg.wait_for_timeout(200)
        pg.click('[data-mini="follow"]'); pg.wait_for_timeout(500)
        tipp = pg.evaluate("(document.querySelector('.coach .cbub') || {}).innerText || ''"); print('the coach in Follow the piece, first visit:', tipp.replace('\n', ' | '))
        assert 'dark' in tipp, tipp
        PC = """(() => { const G = S.mg, p = document.querySelector('#mnb .mnpc'), [x, y] = Mini.sq(G.at, G.flip), bd = document.getElementById('mnb'), a = document.getElementById('mnAsk');
          return {pc: G.pc, at: G.at, tg: G.tg, hid: !!G.hid, life: G.life, pid: G.pid, fresh: !!G.fresh, row: G.row, score: G.score, n: G.n, flip: G.flip, href: p.firstElementChild.getAttribute('href'), where: p.style.transform === `translate(${x}px, ${y}px)` || p.style.transform === `translate(${x}px,${y}px)`,
            off: p.classList.contains('off'), dark: bd.classList.contains('dark'), dots: bd.querySelectorAll('.mndot').length, plate: a.querySelector('b').innerText.trim(), icon: a.querySelector('.pico use').getAttribute('href'), x2: !!a.querySelector('.mnx2'), pdark: a.classList.contains('dark')}; })()"""
        o = pg.evaluate(PC)
        g = pg.evaluate("""({path: location.pathname, st: S.mg.state, ans: [...document.querySelectorAll('.mnans')].map(a => a.innerText.trim().split('\\n')[0]), keys: [...document.querySelectorAll('.mnans kbd')].map(k => k.innerText), kinds: new Set([...document.querySelectorAll('#mnb .q')].map(e => getComputedStyle(e).fill)).size,
          co: document.querySelectorAll('#mnb .mnco').length, rules: [...document.querySelectorAll('.mnpanel > .bul li')].map(l => l.innerText), lv: document.querySelector('.mnpanel .mnpips').getAttribute('aria-label'), sr: document.querySelector('#mnAsk .sr').innerText, next: document.querySelector('.mnnext > span:last-child').innerText.trim(),
          act: Math.round(document.getElementById('mnAct').getBoundingClientRect().bottom), ih: innerHeight, page: document.documentElement.scrollHeight})""")
        print('Follow the piece opened:', g, o)
        assert g['path'] == '/mini/follow' and g['st'] == 'armed' and g['ans'] == ['Yes', 'No'] and g['keys'] == ['←', '→'] and g['kinds'] == 2 and g['co'] == 0 and g['lv'] == 'Level 3 of 3', g
        assert o['pc'] in 'rb' and o['href'] == '#p-w' + o['pc'] and o['icon'] == o['href'] and o['where'] and not o['off'] and not o['dark'] and not o['hid'] and o['fresh'] and o['plate'] == pg.evaluate("Mini.name(S.mg.tg)") and not o['x2'], ('a rook or a bishop to start with, on the board, and a square named', o)
        assert g['sr'] == f"Can the {'rook' if o['pc'] == 'r' else 'bishop'} go to {o['plate']}?" and len(g['rules']) == 3 and 'dark' in g['rules'][2] and g['next'] == 'Night watch at 12 in one run' and g['act'] <= g['ih'] and g['page'] <= g['ih'] + 1, g
        hush(pg, 0); pg.screenshot(path=str(out / 'mini_follow_armed.png'))
        # a square it can go to: Yes is right, and the piece goes there
        tg = pg.evaluate("(() => { const G = S.mg; G.tg = Mini.reach(G.pc, G.at)[2]; Mini.ask(G); return G.tg; })()")
        free(pg); pg.click('.mnans.y'); pg.wait_for_timeout(350)
        o1 = pg.evaluate(PC); print('it can go there:', o1, pg.evaluate(MARKS))
        assert o1['at'] == tg and o1['where'] and o1['score'] == 1 and o1['row'] == 1 and o1['life'] == 1 and not o1['fresh'] and pg.evaluate(MARKS) == ['ok:' + pg.evaluate(f"Mini.name({tg})")] and pg.evaluate("S.mg.state") == 'run', o1
        # a square it can't go to: No is right, and it stays where it is, the square shown all the same
        no = pg.evaluate("(() => { const G = S.mg, r = new Set(Mini.reach(G.pc, G.at)); G.tg = [...Array(64).keys()].find(s => !r.has(s) && s !== G.at); Mini.ask(G); return G.tg; })()")
        free(pg); pg.keyboard.press('n'); pg.wait_for_timeout(120)
        o2 = pg.evaluate(PC)
        assert o2['at'] == tg and o2['score'] == 2 and o2['row'] == 2 and pg.evaluate(MARKS) == ['no:' + pg.evaluate(f"Mini.name({no})")], ('it stays', o2)
        assert not o2['hid'] and not o2['dark'], 'two right: still lit'
        # three right in a row: the lights go out. The piece is on the board no more, and an answer is worth two
        free(pg); pg.keyboard.press('ArrowLeft' if pg.evaluate(RIGHT) == 'y' else 'ArrowRight'); pg.wait_for_timeout(450)
        o3 = pg.evaluate(PC); print('three in a row:', o3)
        assert o3['hid'] and o3['dark'] and o3['off'] and o3['x2'] and o3['pdark'] and o3['score'] == 3 and o3['row'] == 3 and o3['where'], ('dark: the piece is where it went, and not drawn', o3)
        assert pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#mnb .mnpc')).opacity)") == 0 and pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#mnb .night')).fillOpacity)") > .3, 'nothing to see but a darkened board'
        assert pg.evaluate("document.querySelector('#mnAsk .sr').innerText").startswith('In the dark. ')
        pg.screenshot(path=str(out / 'mini_follow_dark.png'))
        # in the dark, a square it can go to: it goes there unseen, nothing is drawn, and two points come
        tg2 = pg.evaluate("(() => { const G = S.mg; G.tg = Mini.reach(G.pc, G.at)[0]; Mini.ask(G); return G.tg; })()")
        free(pg); pg.click('.mnans.y'); pg.wait_for_timeout(300)
        o4 = pg.evaluate(PC)
        assert o4['at'] == tg2 and o4['where'] and o4['score'] == 5 and o4['row'] == 4 and o4['hid'] and o4['dark'] and o4['off'] and pg.evaluate(MARKS) == [] and o4['dots'] == 0, ('followed in the head', o4)
        assert pg.evaluate("[S.mg.last.pts, [...document.querySelectorAll('#mnTape i')].map(i => i.className).join('|')]") == [2, 'ok|ok|ok|ok two']
        # a miss in the dark: the lights come back on. The piece where it stood, the squares it can go to, the square asked;
        # three seconds; then it is where it went (it could go there, so it has gone)
        tg3 = pg.evaluate("(() => { const G = S.mg; G.tg = Mini.reach(G.pc, G.at)[1]; Mini.ask(G); return G.tg; })()"); l0 = pg.evaluate("Mini.left()")
        free(pg); pg.click('.mnans.n'); pg.wait_for_timeout(120)
        o5 = pg.evaluate(PC); up = pg.evaluate(f"""(() => {{ const G = S.mg, p = document.querySelector('#mnb .mnpc'), [x, y] = Mini.sq(G.last.from, G.flip); return {{from: G.last.from, stood: p.style.transform.replace(/ /g, '') === `translate(${{x}}px,${{y}}px)`, marks: {MARKS}, say: document.getElementById('mnSay').innerText,
          hit: [...document.querySelectorAll('.mnans.hit')].map(a => a.dataset.ans), no: [...document.querySelectorAll('.mnans.no')].map(a => a.dataset.ans), left: Mini.left(), reach: Mini.reach(G.last.pc, G.last.from).length, held: G.lock - performance.now()}}; }})()""")
        print('a miss in the dark:', o5, up)
        assert up['from'] == tg2 and up['stood'] and not o5['off'] and not o5['dark'] and o5['dots'] == up['reach'] and up['marks'] == ['bad:' + pg.evaluate(f"Mini.name({tg3})")] and up['hit'] == ['y'] and up['no'] == ['n'], ('the lights are on: where it stood, and its squares', o5, up)
        assert up['say'] == f"The {'rook' if o5['pc'] == 'r' else 'bishop'} can go to {pg.evaluate(f'Mini.name({tg3})')}." and 2800 <= l0 - up['left'] <= 3400 and 900 < up['held'] <= 1300 and o5['row'] == 0 and o5['score'] == 5 and o5['at'] == tg3, (up, o5)
        pg.screenshot(path=str(out / 'mini_follow_miss.png'))
        free(pg); pg.wait_for_timeout(120)
        o6 = pg.evaluate(PC)
        assert o6['where'] and o6['at'] == tg3 and not o6['hid'] and not o6['off'] and not o6['dark'] and not o6['x2'] and o6['dots'] == 0 and pg.evaluate(MARKS) == [] and o6['life'] == 5, ('lit again, and the piece has gone where it could', o6)
        # the sixth question is this piece's last: a new one comes, of another kind, and is seen for its first question
        right(pg); pg.wait_for_timeout(200)
        o7 = pg.evaluate(PC); print('a new piece:', o7)
        assert o7['pid'] == o['pid'] + 1 and o7['pc'] != o['pc'] and o7['life'] == 0 and o7['fresh'] and not o7['hid'] and o7['href'] == '#p-w' + o7['pc'] and o7['where'] and o7['icon'] == o7['href'] and o7['flip'] is False, ('another kind, on the board', o7)
        # ... seen once even when the run of right answers says dark: three right, then a piece's last answer in the dark
        right(pg, 5); pg.wait_for_timeout(150)
        assert pg.evaluate("[S.mg.life, S.mg.row, S.mg.hid]") == [5, 6, True], 'this piece: three lit, then dark'
        right(pg); pg.wait_for_timeout(250)
        o8 = pg.evaluate(PC); print('a new piece in the middle of a run of right answers:', o8)
        assert o8['pid'] == o7['pid'] + 1 and o8['row'] == 7 and o8['fresh'] and not o8['hid'] and not o8['off'] and not o8['dark'] and not o8['x2'], ('it is shown for its first question', o8)
        right(pg); pg.wait_for_timeout(350)
        o9 = pg.evaluate(PC); assert o9['hid'] and o9['off'] and o9['dark'] and o9['row'] == 8, ('and dark again from its second', o9)
        sc = pg.evaluate("S.mg.score"); end_run(pg)
        d = pg.evaluate(f"""(() => {{ const R = Mini.rd('follow'), p = document.querySelector('#mnb .mnpc'); return {{head: document.getElementById('mnAsk').innerText.replace(/\\s+/g, ' ').trim(), shown: !p.classList.contains('off') && !document.getElementById('mnb').classList.contains('dark'),
          tiles: [...document.querySelectorAll('.donebox .mnt')].map(t => t.innerText.replace(/\\n/g, ' ')), two: document.querySelectorAll('.donebox .mntape i.two').length, missed: [...document.querySelectorAll('.donebox .mnsq .sr')].map(x => x.innerText.trim()),
          rec: [R.n, R.best, R.row, R.r.length, R.w.length, R.r.reduce((a, x) => a + x, 0), R.w.reduce((a, x) => a + x, 0)], ans: document.querySelectorAll('.mnans').length}}; }})()""")
        print('the end of a run of Follow the piece:', sc, d)
        assert d['head'] == f'{sc} points' and d['shown'] and d['tiles'][0] == f'{sc} Points' and d['tiles'][1:] == ['1 Missed', '8 In a row'] and d['two'] >= 4 and len(d['missed']) == 1 and d['rec'] == [1, sc, 8, 4, 4, 12, 1] and d['ans'] == 0, d
        assert sc >= 12 and pg.evaluate("[!!(Prog.d.badges || {}).mp12, !!(Prog.d.badges || {}).mp20]") == [True, False], 'twelve points: its first badge'
        hush(pg); pg.screenshot(path=str(out / 'mini_follow_done.png'))

        # both sides: the board turns with each new piece, and the piece is that side's own
        pg.click('.mnpanel [data-mnview="x"]'); pg.wait_for_timeout(250); pg.click('#mnAgain'); pg.wait_for_timeout(300)
        assert pg.evaluate("[S.mg.flip, document.querySelector('.mnpanel .mnnote').innerText, document.querySelector('#mnb .mnpc use').getAttribute('href').slice(0, 4)]") == [False, 'The board turns with each new piece', '#p-w']
        right(pg, 6); pg.wait_for_timeout(120)
        t = pg.evaluate(PC); st = pg.evaluate(STATE)
        assert t['flip'] and t['pid'] == 2 and t['href'] == '#p-b' + t['pc'] and t['icon'] == t['href'] and not t['hid'] and st['side'] == 'Black' and st['ds'] == 'b' and pg.evaluate("document.getElementById('mnb').classList.contains('turn')"), ('a new piece, from Black\'s side, a black one', t, st)
        free(pg); pg.wait_for_timeout(100); assert pg.evaluate(PC)['where'], 'on its square as the turned board has it'
        pg.screenshot(path=str(out / 'mini_follow_black.png'))
        pg.evaluate("Mini.leave()"); pg.wait_for_timeout(300)

        # ---- what is dealt. Squares: never the same twice running, and the ones missed before more often
        deal = pg.evaluate("""(() => { Mini.setView('w'); Mini.open('colours'); const R = Mini.st('colours'); R.r = Array(64).fill(6); R.w = Array(64).fill(0); R.w[20] = 6; R.r[20] = 0;
          const n = Array(64).fill(0); let same = 0, prev = S.mg.sq;
          for (let k = 0; k < 6000; k++){ const i = Mini.pick(); if (i === prev) same++; n[i]++; S.mg.log.push([i, 1]); S.mg.sq = i; prev = i; }
          const rest = n.filter((_, i) => i !== 20), dark = n.reduce((a, x, i) => a + (Mini.dark(i) ? x : 0), 0);
          return {same, weak: n[20], mean: Math.round(rest.reduce((a, x) => a + x, 0) / 63), least: Math.min(...rest), dark: dark / 6000, list: Mini.weak('colours')}; })()""")
        print('six thousand squares dealt:', deal)
        assert deal['same'] == 0 and deal['weak'] > 2 * deal['mean'] and deal['least'] > 40 and .44 < deal['dark'] < .56 and deal['list'] == [20], deal
        pg.evaluate("Mini.leave()"); pg.wait_for_timeout(300)
        pg.click('[data-mini="colours"]'); pg.wait_for_timeout(300)
        st = pg.evaluate("({chips: [...document.querySelectorAll('.mnpanel .mnweak .mnsq')].map(x => x.innerText.trim().split(/\\s/)[0]), head: document.querySelector('.mnpanel .mnsth').innerText, red: document.querySelectorAll('.mnpanel .mnheat .m').length, cells: document.querySelectorAll('.mnpanel .mnheat .k, .mnpanel .mnheat .u').length})")
        assert st == {'chips': ['e3'], 'head': 'Where you miss', 'red': 1, 'cells': 64}, ('the panel shows where the misses are: the board in small, and the squares named', st)
        pg.evaluate("Mini.leave()"); pg.wait_for_timeout(200)
        # Pieces and the squares asked of them: a rook or a bishop to start a run, never the same kind twice running, yes as
        # often as no and never four of a kind in a row, never the square it stands on, and a no that is mostly a near miss
        pcs = pg.evaluate("""(() => { Mini.open('follow'); const first = {}, G = S.mg; for (let k = 0; k < 300; k++){ const X = {id: 'follow', log: [], yn: []}; Mini.piece(X); first[X.pc] = (first[X.pc] || 0) + 1; }
          let same = 0, yes = 0, n = 0, own = 0, four = 0, near = 0, no = 0, run = 0, lastYes = null; const kinds = {};
          for (let k = 0; k < 400; k++){ const was = G.pc; Mini.piece(G); if (G.pc === was) same++; kinds[G.pc] = (kinds[G.pc] || 0) + 1;
            for (let j = 0; j < 12; j++){ Mini.target(G); const R = Mini.reach(G.pc, G.at), y = R.includes(G.tg); n++; if (y) yes++; if (G.tg === G.at) own++; run = y === lastYes ? run + 1 : 1; lastYes = y; if (run >= 4) four++;
              if (!y){ no++; if (R.some(t => Math.max(Math.abs((t & 7) - (G.tg & 7)), Math.abs((t >> 3) - (G.tg >> 3))) === 1)) near++; } if (y) G.at = G.tg; } }
          Mini.leave(); return {first, same, kinds, yes: yes / n, own, four, near: near / no}; })()""")
        print('pieces and targets dealt:', pcs)
        assert set(pcs['first']) == {'r', 'b'} and pcs['same'] == 0 and set(pcs['kinds']) == set('rbnq') and .42 < pcs['yes'] < .58 and pcs['own'] == 0 and pcs['four'] == 0 and pcs['near'] > .7, pcs
        pg.wait_for_timeout(300)
        # the panel of Follow the piece: each piece with the share of its answers that were right
        pg.evaluate("(() => { const R = Mini.st('follow'); R.r = [9, 7, 4, 6]; R.w = [1, 3, 5, 2]; Prog.save(); })()"); pg.click('[data-mini="follow"]'); pg.wait_for_timeout(300)
        assert pg.evaluate("[document.querySelector('.mnpanel .mnsth').innerText, [...document.querySelectorAll('.mnpanel .mnpcs li b')].map(b => b.innerText).join()]") == ['Your pieces', '90%,70%,44%,75%']
        pg.evaluate("Mini.leave()"); pg.wait_for_timeout(200)

        # ---- two copies of the record: the higher of every count, whichever way round, a game at a time
        m = pg.evaluate("""(() => { const A = {mg: {colours: {n: 3, ok: 1, best: 12, row: 7, at: 5, r: [1, 0, 4], w: [0, 2]}, follow: {n: 2, ok: 1, best: 14, row: 6, at: 3, r: [5, 1, 0, 2], w: [0, 2, 1, 0]}}},
            B = {mg: {colours: {n: 2, ok: 2, best: 19, row: 5, at: 9, r: [0, 3], w: [1, 1, 1]}, find: {n: 1, best: 4}, follow: {n: 5, ok: 0, best: 9, row: 9, at: 1, r: [2, 3, 3, 1], w: [1, 0, 0, 4]}}};
          const x = mergeProg(A, B).mg, y = mergeProg(B, A).mg, c = mergeProg(A, {}).mg, e = mergeProg({}, {}).mg;
          return {x: x.colours, f: x.follow, same: JSON.stringify(x.colours) === JSON.stringify(y.colours) && JSON.stringify(x.follow) === JSON.stringify(y.follow), find: x.find.best, alone: c.colours.best, none: e === undefined, known: KNOWN.has('mg')}; })()""")
        print('two copies merged:', m)
        assert m['x'] == {'n': 3, 'ok': 2, 'best': 19, 'row': 7, 'at': 9, 'r': [1, 3, 4], 'w': [1, 2, 1]} and m['f'] == {'n': 5, 'ok': 1, 'best': 14, 'row': 9, 'at': 3, 'r': [5, 3, 3, 2], 'w': [1, 2, 1, 4]}, m
        assert m['same'] and m['find'] == 4 and m['alone'] == 12 and m['none'] and m['known'], m

        # ---- kept across a reload; a link straight to a game opens it ready, and its way back is the games
        for gid, nm in zip(('find', 'colours', 'follow'), NAMES):
            pg.goto(URL + 'mini/' + gid); pg.wait_for_timeout(1200)
            assert pg.evaluate("[S.view, S.mini, S.mg.state, location.pathname, document.getElementById('mnUp').innerText.split('\\n')[1]]") == ['mini', gid, 'armed', '/mini/' + gid, nm], gid
        assert pg.evaluate("[Mini.rd('colours').best, Mini.rd('find').best, Mini.rd('follow').best >= 12, SET.mv]") == [15, 12, True, 'w']
        hush(pg); pg.click('#mnUp'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.view, S.mini || null, location.pathname, [...document.querySelectorAll('.mnbestc')].length]") == ['mini', None, '/mini', 3]
        pg.goto(URL + 'mini/nothing'); pg.wait_for_timeout(1000); assert pg.evaluate("[S.mini || null, document.querySelectorAll('.mncard').length]") == [None, 3], 'a game there is none of: the games'

        # ---- the board and everything round it are one screen at other sizes too, nothing over anything else
        for w, h in ((1024, 768), (1440, 900), (1920, 1080), (900, 700)):
            pg.set_viewport_size({'width': w, 'height': h})
            for gid in ('colours', 'find', 'follow'):
                pg.evaluate(f"Mini.open('{gid}')"); pg.wait_for_timeout(450); hush(pg, 0)
                F = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), bd = R(document.getElementById('mnb')), a = R(document.getElementById('mnAsk')), s = R(document.getElementById('mnSide')), p = R(document.querySelector('.mnpts')), act = R(document.getElementById('mnAct'));
                  return {board: [Math.round(bd.width), Math.round(bd.height)], act: Math.round(act.bottom), ih: innerHeight, apart: s.right <= a.left && a.right <= p.left, wide: document.documentElement.scrollWidth <= innerWidth}; })()""")
                assert F['board'][0] == F['board'][1] >= 200 and F['act'] <= F['ih'] and F['apart'] and F['wide'], (w, h, gid, F)
            pg.evaluate("Mini.leave()"); pg.wait_for_timeout(150)
        pg.set_viewport_size({'width': 1280, 'height': 800})

        # ---- Help: its questions, and the keys
        pg.keyboard.press('?'); pg.wait_for_timeout(300)
        hp = pg.evaluate("(() => { const s = document.querySelector('#helpPanel [data-hsec=\"mini\"]'); return s ? [s.querySelector('.kicker').innerText, s.querySelectorAll('details, .hq').length] : null; })()"); print('Help:', hp)
        assert hp and hp[0].lower() == 'mini games' and hp[1] == 5, hp
        keys = pg.evaluate("Help.KEYS.map(k => k.join(' '))")
        assert all(any(x in k for k in keys) for x in ('Light (Light or dark?)', 'Dark (Light or dark?)', 'Yes (Follow the piece)', 'No (Follow the piece)')), keys
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

        # ---- a dark screen: the blank board is still between its two colours, the lights still go out, and the page reads
        dk = b.new_context(viewport={'width': 1280, 'height': 800}, color_scheme='dark'); dk.add_init_script(PATHS)
        q = dk.new_page(); hook(q, 'dark'); q.goto(URL + 'mini/colours'); q.wait_for_timeout(1200); hush(q)
        right(q, 2)
        cols = q.evaluate("""(() => { const lum = c => { const m = c.match(/[\\d.]+/g).map(Number), k = c.startsWith('color(') ? 255 : 1; return k * (m[0] * 299 + m[1] * 587 + m[2] * 114) / 1000; }      /* (a mix of two colours is given as color(srgb r g b), each from 0 to 1) */, f = e => getComputedStyle(e).fill;
          const tok = v => getComputedStyle(Object.assign(document.body.appendChild(document.createElement('i')), {style: 'color:var(' + v + ')'})).color;
          const blank = [...document.querySelectorAll('#mnb .q:not(.on)')][0]; return {blank: lum(f(blank)), light: lum(tok('--sq-light')), dark: lum(tok('--sq-dark')), bg: lum(getComputedStyle(document.body).backgroundColor), plate: lum(getComputedStyle(document.getElementById('mnAsk')).backgroundColor), ink: lum(getComputedStyle(document.querySelector('.mnask b')).color)}; })()""")
        print('dark:', cols)
        assert cols['dark'] < cols['blank'] < cols['light'] and cols['bg'] < 60 and cols['plate'] > 180 and cols['ink'] < 60, cols
        q.screenshot(path=str(out / 'mini_dark.png'))
        q.evaluate("Mini.setView('w'); Mini.open('follow')"); q.wait_for_timeout(400); hush(q, 0); right(q, 4); q.wait_for_timeout(450)
        assert q.evaluate("[S.mg.hid, document.getElementById('mnb').classList.contains('dark'), parseFloat(getComputedStyle(document.querySelector('#mnb .night')).fillOpacity) > .3]") == [True, True, True]
        q.screenshot(path=str(out / 'mini_dark_follow.png')); dk.close()

        # ---- a reader who asked for less motion, and a player with animations off: nothing flies and nothing shakes. The
        # piece of the rail that went is shown in red and fades, the tag says what was lost, the run of right answers just goes
        for how in ('reduced', 'off'):
            rm = b.new_context(viewport={'width': 1280, 'height': 800}, **({'reduced_motion': 'reduce'} if how == 'reduced' else {})); rm.add_init_script(PATHS)
            q = rm.new_page(); hook(q, 'motion ' + how); q.goto(URL + 'mini/colours'); q.wait_for_timeout(1200); hush(q, 0)
            if how == 'off': q.evaluate("setSetting('anim', false)"); q.wait_for_timeout(200)
            q.evaluate("Mini.setView('w')"); q.wait_for_timeout(200); right(q, 4); wrong(q); q.wait_for_timeout(40)
            st = q.evaluate("""(() => { const fx = [...document.querySelectorAll('#mnfx > i')], row = document.getElementById('mnRow');
              return {fx: fx.map(e => e.className.replace(' tnum', '')), tag: (document.querySelector('#mnfx .mntag') || {}).innerText, ouch: document.getElementById('mnb').classList.contains('ouch'), row: [row.hidden, row.classList.contains('lost')],
                flash: document.getElementById('mnClock').classList.contains('hit'), moves: fx.some(e => e.getAnimations().some(a => a.effect.getKeyframes().some(k => k.transform && k.transform !== 'none')))}; })()""")
            print(f'a miss with motion {how}:', st)
            assert sorted(st['fx']) == ['mnslice', 'mntag still'] and st['tag'] == '−3s' and not st['ouch'] and st['row'] == [True, False] and st['flash'] and not st['moves'], (how, st)
            q.wait_for_timeout(1300); assert q.evaluate("document.querySelectorAll('#mnfx > i').length") == 0, how
            q.close(); rm.close()

        # ---- a phone, and two short ones: the tab's page is a row a game; the header and the tabs step aside for a game,
        # the way back is first on the screen, nothing scrolls sideways, and the question, the board and the answers are on
        # the screen at once. Find the square's board is as wide as the screen lets it be: a square is a thumb wide.
        for w, h in ((390, 844), (360, 560), (320, 568)):
            ph = b.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True); ph.add_init_script(PATHS)
            m = ph.new_page(); hook(m, f'phone {w}'); m.goto(URL + 'mini'); m.wait_for_timeout(1200); hush(m)
            bar = m.evaluate("(() => { const t = [...document.querySelectorAll('.tabs button:not([hidden])')]; return [t.length, t[4].innerText.trim(), getComputedStyle(document.querySelector('.tabs')).position, document.documentElement.scrollWidth, Math.round(Math.min(...t.map(x => x.getBoundingClientRect().width)))]; })()")
            assert bar[:4] == [8, 'Minis', 'fixed', w] and bar[4] >= 40, (w, bar)
            H = m.evaluate("""(() => { const R = e => e.getBoundingClientRect(), cs = [...document.querySelectorAll('.mncard')], seg = [...document.querySelectorAll('.mnbar [data-mnview]')].map(R);
              return {rows: cs.map(c => [Math.round(R(c).left), Math.round(R(c).width), Math.round(R(c).height)]), pic: Math.round(R(cs[0].querySelector('.mnpic')).width), go: getComputedStyle(cs[0].querySelector('.mngo')).display,
                seg: seg.map(r => [Math.round(r.width), Math.round(r.height)]), apart: seg.every((r, k) => !k || r.left >= seg[k - 1].right - .5), wide: Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth)}; })()""")
            assert len(H['rows']) == 3 and all(r[0] == H['rows'][0][0] and r[1] >= w - 40 and r[2] >= 96 for r in H['rows']) and H['pic'] == 96 and H['go'] == 'none', (w, 'a row a game: its picture, its name, its line', H)
            assert all(s[0] >= 56 and s[1] >= 40 for s in H['seg']) and H['apart'] and H['wide'] <= w, (w, 'Play as: three thumbs wide, side by side', H)
            if w == 390: m.screenshot(path=str(out / 'mini_phone_hub.png'))
            for gid in ('colours', 'find', 'follow'):
                m.evaluate("Mini.setView('w')"); m.tap(f'[data-mini="{gid}"]'); m.wait_for_timeout(500); hush(m, 100)
                L = m.evaluate("""(() => { const R = e => e.getBoundingClientRect(), bd = R(document.getElementById('mnb')), act = R(document.getElementById('mnAct')), ask = R(document.getElementById('mnAsk')), up = R(document.getElementById('mnUp')), s = R(document.getElementById('mnSide')), p = R(document.querySelector('.mnpts'));
                  return {inplay: document.documentElement.classList.contains('inplay'), header: getComputedStyle(document.querySelector('header.top')).display, tabs: Math.round(R(document.querySelector('.tabs')).height), nav: getComputedStyle(document.documentElement).getPropertyValue('--nav-h').trim(),
                    wide: Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth), board: [Math.round(bd.left), Math.round(bd.width), Math.round(bd.height), Math.round(bd.bottom)], upTop: Math.round(up.top), askTop: Math.round(ask.top), actBottom: Math.round(act.bottom), actH: Math.round(act.height), ih: innerHeight,
                    apart: s.right <= ask.left && ask.right <= p.left + .5, rails: [Math.round(R(document.getElementById('mnClock')).width - bd.width), Math.round(R(document.querySelector('.mnrail')).width - bd.width)],
                    ans: [...document.querySelectorAll('.mnans')].map(a => [Math.round(R(a).width), Math.round(R(a).height)]), kbd: [...document.querySelectorAll('.mnans kbd')].filter(k => getComputedStyle(k).display !== 'none').length}; })()""")
                print(f'  a phone {w}x{h}, {gid}:', L)
                assert L['inplay'] and L['header'] == 'none' and L['tabs'] == 0 and L['nav'] == '0px' and L['wide'] <= w and L['apart'] and L['rails'] == [0, 0], (w, gid, L)
                word = m.evaluate("(() => { const b = document.querySelector('#mnSide b'); return [b.textContent, getComputedStyle(b).display !== 'none']; })()")
                assert word == ['White', w >= (390 if gid == 'follow' else 360)], (w, gid, 'the side is named on a phone, its king alone only where the question needs the room', word)
                assert L['board'][1] == L['board'][2] <= w and abs(L['board'][0] * 2 + L['board'][1] - w) <= 1 and L['board'][1] >= 220, (w, gid, 'the board is square, in the middle and no wider than the screen', L)
                if gid == 'find':
                    assert L['actH'] == 0 and L['board'][1] == min(w, h - 212) and L['board'][1] / 8 >= 40 and L['board'][3] <= L['ih'], (w, 'Find the square: the board is as wide as the screen lets it be, a square a thumb wide, and nothing under it', L)
                    right(m, 2, touch=True); i = wrong(m, touch=True)
                    assert m.evaluate("[S.mg.state, S.mg.score, S.mg.miss.length, S.mg.last.x]") == ['run', 2, 1, i], (w, 'a finger on the board is the answer')
                else:
                    assert L['upTop'] < L['askTop'] < L['actBottom'] <= L['ih'] and all(a[0] >= 130 and a[1] >= 56 for a in L['ans']) and L['kbd'] == 0, (w, gid, 'everything a run needs is on the screen, the answers a thumb wide', L)
                    right(m, 1, touch=True); wrong(m, touch=True)
                    assert m.evaluate("[S.mg.state, S.mg.right, S.mg.miss.length]") == ['run', 1, 1], (w, gid)
                m.wait_for_selector('#mnfx .mntag', state='attached', timeout=1500)
                fxp = m.evaluate("(() => { const t = document.querySelector('#mnfx .mntag').getBoundingClientRect(), c = document.getElementById('mnClock').getBoundingClientRect(); return [t.left >= 0 && t.right <= innerWidth, Math.abs((t.top + t.bottom) / 2 - (c.top + c.bottom) / 2) < 14, document.querySelectorAll('#mnfx .mnshard').length >= 3, Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth) <= innerWidth]; })()")
                assert fxp == [True, True, True, True], (w, gid, 'the miss lands on the rail, inside the screen', fxp)
                assert m.evaluate("pageY()") == 0, (w, gid, 'the page stays where it is')
                if w == 390: m.screenshot(path=str(out / f'mini_phone_{gid}.png'))
                free(m); end_run(m); hush(m, 100)
                E = m.evaluate(f"""(() => {{ const R = e => e.getBoundingClientRect(), a = R(document.getElementById('mnAgain')); return {{again: [Math.round(a.top), Math.round(a.bottom), Math.round(a.height)], ih: innerHeight, wide: document.documentElement.scrollWidth, y: pageY(), n: Mini.rd('{gid}').n,
                  small: [...document.querySelectorAll('#view button, #view summary')].filter(e => {{ const r = R(e); return r.width > 0 && (r.width < 40 || r.height < 39.5); }}).map(e => e.id || e.className || e.dataset.mnview)}}; }})()""")
                assert E['again'][1] <= E['ih'] and E['again'][2] >= 56 and E['wide'] <= w and E['y'] == 0 and E['n'] == 1 and not E['small'], (w, gid, 'Play again is on the screen with the board', E)
                if w == 390 and gid == 'follow': m.screenshot(path=str(out / 'mini_phone_done.png'))
                m.tap('#mnUp'); m.wait_for_timeout(400)
                assert m.evaluate("[S.view, S.mini || null, document.documentElement.classList.contains('inplay'), document.querySelector('.tabs').getBoundingClientRect().height > 40]") == ['mini', None, False, True], (w, gid, 'back to the games: the tabs are back')
            ph.close()
        b.close()

        # ---- a new visitor: the tab is open (it needs no playbook) while the others stay locked, and a run is kept
        nb = launch(p, house=False)
        n = nb.new_context(viewport={'width': 1280, 'height': 800}); n.add_init_script(PATHS)
        v = n.new_page(); hook(v, 'new'); v.goto(URL); v.wait_for_timeout(1200)
        lk = v.evaluate("[PERSONA, document.querySelectorAll('.tabs button.lock').length, document.querySelector('.tabs [data-view=\"mini\"]').classList.contains('lock'), [...document.querySelectorAll('.tabs button:not([hidden])')].length]"); print('a new visitor:', lk)
        assert lk == ['new', 5, False, 7], lk
        v.click('.tabs [data-view="mini"]'); v.wait_for_timeout(400)
        assert v.evaluate("[S.view, document.querySelectorAll('.plocked').length, document.querySelectorAll('.mncard').length, SET.mv]") == ['mini', 0, 3, 'x']
        for gid in ('colours', 'find', 'follow'):
            v.click(f'[data-mini="{gid}"]'); v.wait_for_timeout(400); hush(v, 0); right(v, 3); end_run(v)
            assert v.evaluate(f"[S.mg.state, Mini.rd('{gid}').best, PERSONA]") == ['done', 3, 'new'], gid
            hush(v, 0); v.click('#mnUp'); v.wait_for_timeout(300)
        v.reload(); v.wait_for_timeout(1200)
        assert v.evaluate("[PERSONA, ['colours', 'find', 'follow'].map(k => Mini.rd(k).best + ':' + Mini.rd(k).n).join()]") == ['new', '3:1,3:1,3:1'], 'kept for a visitor without a playbook too'
        v.goto(URL + 'mini/follow'); v.wait_for_timeout(1000)
        assert v.evaluate("[S.view, S.mini, S.mg && S.mg.state]") == ['mini', 'follow', 'armed'], 'and a link to a game opens it'
        nb.close()
finally:
    site.stop()
print('ERRORS:', errors[:8])
assert not errors
print('mini game checks passed')
