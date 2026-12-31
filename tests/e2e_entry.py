"""The first pages of Mini games and the Sandbox, made to the measure of the Quizzes' first screens, each with what fits it.

Mini games: Pick a game over a stage of the three games side by side, each in its own light, its board playing its own
game in silence (a scripted loop, one board drawn a tick, the hovered one first; nothing with less motion asked for; it
stops when the page is left); the pieces of the loop move only where they can; nothing wider than the page and Play on
the first screen. A game opened from its card: the game is there at once under a curtain that takes no tap and is gone
in under a second. A medal a run is the first to reach is struck over the board and goes to its place among the game's
medals, which lights; the board and the page do not move meanwhile; the same score again strikes nothing.

The Sandbox: with nothing set up the board's place is a stage that covers the board exactly: a tilted board that plays
through lines in play, who plays, how many lines and the other side's way, all counted (never an opening's name); the
stage follows the menu's chips at once; a start position takes it away. Play: the game is on at once, the board where
it always is, the tilted board landing on it over the page. A clean game is stamped, the stamp goes to the run, and a
game with a slip gets none. With less motion there is no reel, no landing and no stamp.

A phone: the three games one under another and the trainer after them; the Sandbox's band on the first screen with
Play over the bar. The matrix of phones is in tests/e2e_mobile.py. Over local HTTP, the website's own page."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
import webfonts  # noqa: E402
errors = []; out = Path(out)
site = Site(docs=True); URL = site.start()
READY = "typeof S !== 'undefined' && document.getElementById('view').children.length > 0"
MARK = "['tab-mini', 'tab-mini-find', 'tab-mini-colours', 'tab-mini-follow', 'tab-mini-learn', 'tab-sandbox', 'tab-course'].forEach(k => Coach.mark(k)); Coach.hush()"
R = "const R = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map(v => Math.round(v * 10) / 10); };"
DEMO = "[...document.querySelectorAll('#view [data-mndemo]')].map(e => e.innerHTML)"
FREE = "S.mg && !S.mg.hold && performance.now() >= S.mg.lock && performance.now() - S.mg.asked >= Mini.GAP"
BOARD = "(() => { " + R + " return [R(document.getElementById('mnb') || document.getElementById('db')), typeof pageY === 'function' ? pageY() : 0]; })()"


# where the stage's big name ends on each of its lines, against the slanted cut at that height: [the ink's right edge, the cut]
# (the cut runs from `top` of the width at the stage's top edge to `bot` at its foot)
def cut_js(sel, top, bot):
    return "(() => { const f = document.querySelector('" + sel + "'), b = f.querySelector('.sbftx b'), F = f.getBoundingClientRect(), r = document.createRange(); r.selectNodeContents(b);" \
           f" const cut = y => F.left + F.width * ({top} - ({top} - {bot}) * (y - F.top) / F.height); return [...r.getClientRects()].filter(x => x.width > 1).map(x => [Math.round(x.right), Math.round(cut(x.bottom))]); }})()"


def hook(pg, name=''):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def page(b, w=1280, h=800, path='mini', touch=False, **kw):
    c = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, **kw); c.add_init_script("window.__paths = true")
    pg = c.new_page(); hook(pg, f'{w}x{h}'); pg.goto(URL + path); pg.wait_for_function(READY); pg.wait_for_timeout(500); pg.evaluate(MARK); return c, pg


def run_to(pg, n):
    """a run of Find the square or Light or dark? with n right answers, then the clock run out; back the moment it is over"""
    for _ in range(n):
        pg.wait_for_function(FREE, timeout=6000); pg.wait_for_timeout(40)
        pg.evaluate("Mini.answer(S.mg.id === 'find' ? S.mg.sq : Mini.dark(S.mg.sq) ? 'd' : 'l')")
    pg.wait_for_function(FREE, timeout=6000); pg.evaluate("S.mg.end = performance.now() + 60"); pg.wait_for_function("S.mg && S.mg.state === 'done'", timeout=5000)


def sb_game(pg, slip=False):
    """a practice game played down the book, with one wrong move first when asked; back the moment it is over"""
    slipped = not slip
    for _ in range(900):
        st = pg.evaluate("(() => { const D = S.drill; if (!D || D.kind !== 'sb') return 'none'; if (D.state === 'done') return 'done'; if (D.busy || D.intro || D.pv !== undefined || !myTurnAt(D.node)) return 'wait'; return 'go'; })()")
        if st == 'done': return
        if st != 'go': pg.wait_for_timeout(50); continue
        if not slipped:
            bad = pg.evaluate("(() => { const ok = sbMyKids(sbAt(S.drill)).map(c => N[c].u); return legalFor().find(u => u.length === 4 && !ok.includes(u) && !ok.some(o => o.slice(0, 2) === u.slice(0, 2))); })()")
            pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); slipped = True; pg.wait_for_timeout(600); continue
        pg.evaluate("(() => { const u = N[sbMyKids(sbAt(S.drill))[0]].u; tryMove(u.slice(0, 2), u.slice(2, 4)); })()"); pg.wait_for_timeout(40)
    raise AssertionError('the game did not end')


try:
    with sync_playwright() as p:
        b = launch(p)
        # ================================================================== Mini games
        c, pg = page(b); pg.evaluate("S.mini = null; go('mini')"); pg.wait_for_timeout(400)
        hub = pg.evaluate("(() => { " + R + """ const cs = [...document.querySelectorAll('.mnfront .mncard')], f = document.querySelector('.mnfront');
          return {h2: document.querySelector('.mntop h2').innerText.trim().toLowerCase(), ids: cs.map(c => c.dataset.mini), cls: cs.map(c => ['find', 'colours', 'follow'].find(k => c.classList.contains('g-' + k))),
            front: R(f), names: cs.map(c => R(c.querySelector('.mnname'))), lines: cs.map(c => R(c.querySelector('.mnline'))), go: cs.map(c => R(c.querySelector('.mngo'))), pics: cs.map(c => R(c.querySelector('.mnpic'))),
            seen: cs.map(c => { const g = c.querySelector('.mngo').getBoundingClientRect(), t = document.elementFromPoint(g.left + g.width / 2, g.top + g.height / 2); return !!t && c.contains(t); }),
            wide: pager().scrollWidth <= innerWidth + 1, view: [...document.querySelectorAll('.mntop [data-mnview]')].length, learn: R(document.querySelector('.mnlearn')), demo: !!Mini.Demo.t, ih: innerHeight, iw: innerWidth}; })()""")
        print('mini games, the first page:', {k: hub[k] for k in ('h2', 'ids', 'front', 'wide', 'demo')})
        assert hub['h2'] == 'pick a game' and hub['ids'] == hub['cls'] == ['find', 'colours', 'follow'] and hub['view'] == 3 and hub['wide'], hub
        f = hub['front']; assert f[2] - f[0] >= 700 and f[3] - f[1] >= 300, ('a stage, not a row of cards', f)
        for k in ('names', 'lines', 'go', 'pics'):
            assert all(r and r[0] >= f[0] - .6 and r[2] <= f[2] + .6 and r[1] >= f[1] - .6 and r[3] <= f[3] + .6 for r in hub[k]), (k, 'inside the stage', hub[k], f)
        assert all(a[2] <= z[0] + .6 for a, z in zip(hub['names'], hub['names'][1:])) and all(a[2] <= z[0] + .6 for a, z in zip(hub['go'], hub['go'][1:])), ('each game\'s words in its own part', hub['names'], hub['go'])
        assert all(hub['seen']) and all(r[3] <= hub['ih'] for r in hub['go']), ('Play, for each game, on the first screen and not under anything', hub['go'], hub['seen'])
        pg.screenshot(path=str(out / 'en_mini.png'))
        # ---- the boards play: one a tick, each its own game, and the pieces only go where they can
        a = pg.evaluate(DEMO); pg.wait_for_timeout(2700); z = pg.evaluate(DEMO)
        assert all(x != y for x, y in zip(a, z)), 'each board has played on within three ticks'
        fr = pg.evaluate("""(() => { const D = Mini.Demo, f = D.frames('follow'); let ok = true, at = null, pc = null;
          for (const x of f){ if (at !== null && x.piece.at !== at) ok = ok && Mini.reach(pc, at).includes(x.piece.at); at = x.piece.at; pc = x.piece.pc; }
          const c = D.frames('colours').every(x => x.blank), n = ['find', 'colours', 'follow'].map(k => D.frames(k).length); return [ok, c, n]; })()""")
        print('the loops [the piece only goes where it can, the colours on a blank board, frames]:', fr); assert fr[0] and fr[1] and min(fr[2]) >= 8, fr
        pg.hover('.mnfront .mncard.g-follow'); pg.wait_for_timeout(200); a = pg.evaluate(DEMO); pg.wait_for_timeout(2500); z = pg.evaluate(DEMO)
        assert a[2] != z[2] and a[0] == z[0] and a[1] == z[1], 'under the pointer a card plays by itself'
        pg.mouse.move(5, 5)
        # nothing of it is the page's business once the page is left
        pg.evaluate("go('course')"); pg.wait_for_timeout(1000); assert pg.evaluate("Mini.Demo.t") == 0, 'the loop stops with the page'
        pg.evaluate("S.mini = null; go('mini')"); pg.wait_for_timeout(300); assert pg.evaluate("!!Mini.Demo.t")
        # ---- into a game: there at once, under a curtain that takes no tap
        pg.click('.mnfront .mncard.g-find')
        cur = pg.evaluate("(() => { const c = document.querySelector('.mncurtain'); return [S.mini, !!document.querySelector('#view .mngame.g-find'), !!c && c.classList.contains('g-find'), c ? getComputedStyle(c).pointerEvents : '', c ? c.innerText.trim().toLowerCase() : '', Mini.Demo.t]; })()")
        print('a game opened from its card:', cur); assert cur == ['find', True, True, 'none', 'find the square', 0], cur
        pg.wait_for_timeout(900); assert pg.evaluate("document.querySelectorAll('.mncurtain').length") == 0, 'the curtain is gone in under a second'
        # ---- a medal: struck over the board, then to its place; nothing moves; not a second time
        at = pg.evaluate("BADGES.filter(x => x.mini === 'find').map(x => [x.at, x.tier])"); first = at[0]
        g0 = pg.evaluate(BOARD); run_to(pg, first[0]); pg.wait_for_timeout(120)
        st = pg.evaluate("(() => { " + R + """ const d = document.querySelector('#mnfx .mnstrike'), sl = [...document.querySelectorAll('#view .mnmeds i.pending')];
          return {medal: S.mg.medal, strike: R(d), tier: d ? d.className : '', word: d ? d.querySelector('.mnsword').innerText.trim().toLowerCase() : '', pending: sl.map(e => e.textContent), pe: d ? getComputedStyle(d.parentNode).pointerEvents : '', board: R(document.getElementById('mnb'))}; })()""")
        print('a medal struck:', st)
        assert st['medal'] == first[0] and st['strike'] and ('t-' + first[1]) in st['tier'] and st['word'] == first[1] + ' medal' and str(first[0]) in st['pending'] and st['pe'] == 'none', st
        assert st['strike'][0] >= st['board'][0] and st['strike'][2] <= st['board'][2] and st['strike'][1] >= st['board'][1] and st['strike'][3] <= st['board'][3], ('on the board', st)
        pg.screenshot(path=str(out / 'en_medal.png')); pg.wait_for_timeout(2100)
        la = pg.evaluate("[document.querySelectorAll('.mnstrike').length, [...document.querySelectorAll('#view .mnmeds i.fresh')].map(e => e.textContent), document.querySelectorAll('#view .mnmeds i.pending').length]")
        assert la[0] == 0 and str(first[0]) in la[1] and la[2] == 0, ('it has gone to its place, which is lit', la)
        assert pg.evaluate(BOARD) == g0, 'the board and the page stood still through it'
        pg.wait_for_timeout(700); pg.evaluate("Mini.again()"); pg.wait_for_function("S.mg && S.mg.state !== 'done'"); run_to(pg, first[0]); pg.wait_for_timeout(150)
        assert pg.evaluate("[S.mg.medal, document.querySelectorAll('.mnstrike').length]") == [0, 0], 'the same score again strikes nothing'
        pg.evaluate("S.mini = null; go('mini')"); pg.wait_for_timeout(300)
        card = pg.evaluate("[...document.querySelectorAll('.mnfront .mncard.g-find .mnmeds i.on')].map(e => e.textContent)"); assert card == [str(first[0])], ('the card shows the medal', card)
        c.close()

        # ================================================================== the Sandbox
        c, pg = page(b, path='sandbox'); pg.evaluate("go('sandbox')"); pg.wait_for_timeout(400)
        SB = "(() => { " + R + """ const g = document.getElementById('sbg'), f = document.querySelector('.sbboard > .sbfront'), db = document.getElementById('db');
          return {front: g.classList.contains('front'), cls: f ? ['x', 'w', 'b'].find(k => f.classList.contains(k)) : null, fr: R(f), db: R(db), op: getComputedStyle(db).opacity,
            who: f ? f.querySelector('.sbftx b').innerText.replace(/\\s+/g, ' ').trim().toLowerCase() : '', sub: f ? f.querySelector('.sbfsub').innerText.trim() : '', vs: f ? f.querySelector('.sbfvs b').innerText.trim().toLowerCase() : '',
            want: [plural(sbPool().length, 'line'), SB_ODDS[SB_STATE.w.odds][0].toLowerCase(), sbSides()], live: !!SbLive.t, reel: SbLive.reel.length, sides: [...new Set(SbLive.reel.map(x => x[0]))].sort(), text: f ? f.innerText.toLowerCase() : ''}; })()"""
        s = pg.evaluate(SB); print('the Sandbox, the first page:', {k: s[k] for k in ('front', 'cls', 'who', 'sub', 'vs', 'live', 'reel', 'sides')})
        assert s['front'] and s['cls'] == 'x' and s['op'] == '0' and s['who'] == 'white & black' and s['sub'] == s['want'][0] and s['vs'] == s['want'][1] and s['want'][2] == ['w', 'b'], s
        assert all(abs(a - z) <= 1 for a, z in zip(s['fr'], s['db'])), ('the stage stands exactly on the board\'s place', s['fr'], s['db'])
        assert s['live'] and s['reel'] > 20 and s['sides'] == ['b', 'w'], s
        names = pg.evaluate("[...BOOKS.w.chapters, ...BOOKS.b.chapters].map(c => String(c.title || c.name || c.t || '').toLowerCase()).filter(x => x.length > 3)")
        assert names and not [n for n in names if n in s['text']], 'the stage names no opening: its numbers count them all'
        a = pg.evaluate("document.querySelector('.sbboard .sbfilm').innerHTML"); pg.wait_for_timeout(1800); z = pg.evaluate("document.querySelector('.sbboard .sbfilm').innerHTML"); assert a != z, 'the board on the stage plays'
        ink = pg.evaluate(cut_js('.sbboard > .sbfront', .70, .58)); assert ink and all(r <= c - 2 for r, c in ink), ('the two colours\' names stand on the first colour\'s part, short of the cut', ink)
        pg.screenshot(path=str(out / 'en_sandbox.png'))
        # ---- it follows the menu
        pg.click('[data-sbf="side:b"]'); pg.wait_for_timeout(200); s = pg.evaluate(SB)
        assert s['front'] and s['cls'] == 'b' and s['who'] == 'black' and s['sub'] == s['want'][0] and s['want'][2] == ['b'] and s['sides'] == ['b'] and s['live'], ('Black alone', s)
        pg.click('[data-sbf^="odds:"]:not([aria-pressed="true"])'); pg.wait_for_timeout(200); s2 = pg.evaluate(SB)
        assert s2['vs'] == s2['want'][1] and s2['vs'] != s['vs'], ('the other side\'s way', s['vs'], s2['vs'])
        pg.click('[data-sbf="scope:all"]'); pg.wait_for_timeout(200); s = pg.evaluate(SB); assert s['cls'] == 'x' and s['who'] == 'white & black' and s['sub'] == s['want'][0], s
        # a start position set: the board shows it, and the stage steps aside
        pg.evaluate("(() => { const l = BOOKS.w.lines.find(x => BOOKS.w.drillSet.has(x.id) && x.n.length > 8); useSide('w'); sbSetFrom('w', l.n[4]); render(); })()"); pg.wait_for_timeout(300); s = pg.evaluate(SB)
        assert not s['front'] and s['fr'] is None and s['op'] == '1' and not s['live'], ('a start position: no stage', s)
        pg.evaluate("sbSetFrom(null); render()"); pg.wait_for_timeout(300); s = pg.evaluate(SB); assert s['front'] and s['cls'] == 'x' and s['live'], s
        pg.evaluate("go('course')"); pg.wait_for_timeout(900); assert pg.evaluate("SbLive.t") == 0, 'the reel stops with the page'
        pg.evaluate("go('sandbox')"); pg.wait_for_timeout(300); s = pg.evaluate(SB)
        # ---- Play: the game at once, the board where it always is, the tilted board landing on it
        pg.click('#sbGo')
        ld = pg.evaluate("(() => { " + R + """ const l = document.querySelector('.sbland'), db = document.getElementById('db'); return {kind: S.drill && S.drill.kind, front: document.getElementById('sbg').classList.contains('front'), stage: document.querySelectorAll('.sbfront').length,
          land: R(l), pe: l ? getComputedStyle(l).pointerEvents : '', db: R(db), op: getComputedStyle(db).opacity, live: SbLive.t}; })()""")
        print('Play:', ld); assert ld['kind'] == 'sb' and not ld['front'] and ld['stage'] == 0 and ld['land'] and ld['pe'] == 'none' and ld['op'] == '1' and ld['live'] == 0, ld
        assert all(abs(a - z) <= 1 for a, z in zip(ld['db'], s['db'])) and all(abs(a - z) <= 1 for a, z in zip(ld['land'], ld['db'])), ('the board is where the stage stood', ld, s['db'])
        pg.wait_for_timeout(750); assert pg.evaluate("document.querySelectorAll('.sbland').length") == 0, 'the landing is over in under a second'
        # ---- a clean game is stamped; the stamp goes to the run
        sb_game(pg); pg.wait_for_timeout(120)
        g0 = pg.evaluate(BOARD)
        sp = pg.evaluate("(() => { " + R + """ const e = document.querySelector('.sbstamp'); return {slips: S.drill.slips.length, run: S.drill.run, stamp: R(e), word: e ? e.querySelector('b').innerText.trim().toLowerCase() : '', more: e && e.querySelector('i') ? e.querySelector('i').innerText.trim() : '',
          pe: e ? getComputedStyle(e).pointerEvents : '', db: R(document.getElementById('db'))}; })()""")
        print('a clean game:', sp); assert sp['slips'] == 0 and sp['run'] == 1 and sp['stamp'] and sp['word'] == 'clean game' and sp['more'] == '' and sp['pe'] == 'none', sp
        assert sp['stamp'][0] >= sp['db'][0] - 1 and sp['stamp'][2] <= sp['db'][2] + 1 and sp['stamp'][1] >= sp['db'][1] and sp['stamp'][3] <= sp['db'][3], ('on the board', sp)
        said = pg.evaluate("[Moment.on(), (document.querySelector('.coach .cbub') || {innerText: ''}).innerText.toLowerCase().includes('badge')]"); assert said == [False, True], ('beside the board the coach speaks at once, as before', said)
        pg.screenshot(path=str(out / 'en_stamp.png')); pg.wait_for_timeout(2100)
        assert pg.evaluate("[document.querySelectorAll('.sbstamp').length, !!document.querySelector('#view .sbrun.tick, #view .dbar b.tick')]") == [0, True], 'the stamp has gone to the run'
        assert pg.evaluate(BOARD) == g0, 'the board and the page stood still through it'
        pg.click('#sbAgain'); pg.wait_for_timeout(300); sb_game(pg); pg.wait_for_timeout(120)
        two = pg.evaluate("(() => { const e = document.querySelector('.sbstamp'); return [S.drill.run, e && e.querySelector('i') ? e.querySelector('i').innerText.trim() : '']; })()")
        print('a second clean game:', two); assert two[0] == 2 and two[1].startswith('2 in a row'), two
        pg.wait_for_timeout(2000); pg.click('#sbAgain'); pg.wait_for_timeout(300); sb_game(pg, slip=True); pg.wait_for_timeout(150)
        assert pg.evaluate("[S.drill.slips.length > 0, document.querySelectorAll('.sbstamp').length]") == [True, 0], 'a game with a slip gets no stamp'
        c.close()

        # ================================================================== less motion asked for: nothing plays, flies or lands
        c, pg = page(b, reduced_motion='reduce'); pg.evaluate("S.mini = null; go('mini')"); pg.wait_for_timeout(300)
        a = pg.evaluate(DEMO); pg.wait_for_timeout(1800); assert pg.evaluate(DEMO) == a and pg.evaluate("Mini.Demo.t") == 0, 'no loop'
        pg.click('.mnfront .mncard.g-find'); assert pg.evaluate("[S.mini, document.querySelectorAll('.mncurtain').length]") == ['find', 0], 'no curtain'
        first = pg.evaluate("BADGES.filter(x => x.mini === 'find').map(x => x.at)")[0]; run_to(pg, first); pg.wait_for_timeout(150)
        assert pg.evaluate(f"[S.mg.medal, document.querySelectorAll('.mnstrike').length, [...document.querySelectorAll('#view .mnmeds i.on')].some(e => +e.textContent === {first})]") == [first, 0, True], 'the medal is simply there'
        pg.evaluate("S.mini = null; go('sandbox')"); pg.wait_for_timeout(300)
        a = pg.evaluate("document.querySelector('.sbboard .sbfilm').innerHTML"); pg.wait_for_timeout(1700)
        assert pg.evaluate("(a) => [document.getElementById('sbg').classList.contains('front'), SbLive.t, document.querySelector('.sbboard .sbfilm').innerHTML === a]", a) == [True, 0, True], 'the stage stands still'
        pg.click('#sbGo'); assert pg.evaluate("[S.drill && S.drill.kind, document.querySelectorAll('.sbland').length]") == ['sb', 0], 'no landing'
        sb_game(pg); pg.wait_for_timeout(150); assert pg.evaluate("[S.drill.slips.length, document.querySelectorAll('.sbstamp').length]") == [0, 0], 'no stamp'
        c.close()

        # ================================================================== a phone
        c, pg = page(b, 390, 844, touch=True); pg.evaluate("S.mini = null; go('mini')"); pg.wait_for_timeout(400)
        ph = pg.evaluate("(() => { " + R + """ const cs = [...document.querySelectorAll('.mnfront .mncard')]; return {cards: cs.map(R), go: cs.map(c => getComputedStyle(c.querySelector('.mngo')).display), learn: R(document.querySelector('.mnlearn')),
          wide: pager().scrollWidth <= innerWidth + 1, demo: !!Mini.Demo.t, bar: document.querySelector('nav.tabs').getBoundingClientRect().top}; })()""")
        print('a phone, mini games:', ph)
        assert ph['wide'] and ph['demo'] and all(r[0] >= 0 and r[2] <= 390.6 for r in ph['cards']) and all(a[3] <= z[1] + 20 for a, z in zip(ph['cards'], ph['cards'][1:])), ('the games one under another (a slant\'s height shared), inside the screen', ph)
        assert ph['learn'][1] >= ph['cards'][-1][3] - .6 and ph['cards'][0][3] <= ph['bar'], ('the first game on the first screen, the trainer after the games', ph)
        assert all(r[3] - r[1] >= 100 for r in ph['cards']) and ph['go'] == ['none'] * 3, ('a band is the button: a thumb and more, with no Play of its own', ph)
        pg.screenshot(path=str(out / 'en_mini_phone.png'))
        pg.tap('.mnfront .mncard.g-colours'); cur = pg.evaluate("[S.mini, document.documentElement.classList.contains('mnstage'), document.querySelectorAll('.mncurtain.g-colours').length]"); assert cur == ['colours', True, 1], cur
        pg.wait_for_timeout(900); assert pg.evaluate("document.querySelectorAll('.mncurtain').length") == 0
        pg.evaluate("S.mini = null; go('sandbox')"); pg.wait_for_timeout(500)
        sp = pg.evaluate("(() => { " + R + """ const bd = document.querySelector('#sbside .sbband'), go = document.getElementById('sbGo'); return {band: R(bd), tx: R(bd && bd.querySelector('.sbftx')), stage: R(bd && bd.querySelector('.sbstage')), go: R(go),
          bar: document.querySelector('nav.tabs').getBoundingClientRect().top, wide: pager().scrollWidth <= innerWidth + 1, live: !!SbLive.t, film: SbLive.film() && !!SbLive.film().closest('.sbband'), y: pageY()}; })()""")
        print('a phone, the Sandbox:', sp)
        assert sp['band'] and sp['band'][0] >= 0 and sp['band'][2] <= 390.6 and sp['band'][1] >= 0 and sp['band'][3] <= sp['bar'] and sp['wide'] and sp['live'] and sp['film'] and sp['y'] == 0, sp
        assert sp['tx'][2] <= sp['stage'][0] + .6 and sp['tx'][0] >= sp['band'][0] and sp['tx'][1] >= sp['band'][1], ('the words beside the board, not under it', sp)
        assert sp['go'][3] <= sp['bar'] + .6 and sp['go'][3] - sp['go'][1] >= 44, ('Play over the bar', sp)
        ink = pg.evaluate(cut_js('#sbside .sbband .sbfront', .64, .50)); assert ink and all(r <= c - 2 for r, c in ink), ('a phone: the names short of the cut', ink)
        pg.screenshot(path=str(out / 'en_sandbox_phone.png'))
        pg.tap('#sbGo'); pg.wait_for_timeout(120); assert pg.evaluate("[S.drill && S.drill.kind, document.documentElement.classList.contains('inplay')]") == ['sb', True]
        pg.wait_for_timeout(700); assert pg.evaluate("document.querySelectorAll('.sbland').length") == 0
        g0 = None; sb_game(pg); pg.wait_for_timeout(150); g0 = pg.evaluate(BOARD)
        st = pg.evaluate("(() => { " + R + " return R(document.querySelector('.sbstamp')); })()"); assert st and st[0] >= 0 and st[2] <= 390.6, ('the stamp inside the screen', st)
        assert pg.evaluate("[Moment.on(), !!document.querySelector('.coach .cbub')]") == [True, False], 'a phone: the coach and a badge wait behind the stamp'
        pg.wait_for_timeout(2100); assert pg.evaluate("document.querySelectorAll('.sbstamp').length") == 0 and pg.evaluate(BOARD) == g0, 'a phone: the stamp came and went and nothing moved'
        said = pg.evaluate("[Moment.on(), (document.querySelector('.coach .cbub') || {innerText: ''}).innerText.toLowerCase().includes('badge')]"); print('a phone, after the stamp:', said); assert said == [False, True], said
        c.close()
        # ---- in the app's own typefaces (FONTS_DIR): a narrower face puts more on a line, and the names must still stop short of the cut
        if webfonts.have():
            for w, h, touch, sel, top, bot in ((1280, 800, False, '.sbboard > .sbfront', .70, .58), (1024, 768, False, '.sbboard > .sbfront', .70, .58), (390, 844, True, '#sbside .sbband .sbfront', .64, .50), (320, 568, True, '#sbside .sbband .sbfront', .64, .50)):
                c = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch); c.add_init_script("window.__paths = true"); webfonts.use(c)
                pg = c.new_page(); hook(pg, f'fonts {w}'); pg.goto(URL + 'sandbox'); pg.wait_for_function(READY); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600); pg.evaluate(MARK); pg.evaluate("go('sandbox')"); pg.wait_for_timeout(300)
                ink = pg.evaluate(cut_js(sel, top, bot)); face = pg.evaluate("document.fonts.check('800 34px \"Barlow Condensed\"')")
                assert face and ink and all(r <= c2 - 2 for r, c2 in ink), (w, 'in the app\'s own face: the names short of the cut', face, ink)
                names = pg.evaluate("(() => { const cs = [...document.querySelectorAll('.sbboard > .sbfront .sbfvs, .sbboard > .sbfront .sbftx')].map(e => e.getBoundingClientRect()); return cs.length < 2 || cs[0].left >= cs[1].right - 1 || cs[1].left >= cs[0].right - 1 || cs[0].top >= cs[1].bottom || cs[1].top >= cs[0].bottom; })()")
                assert names, (w, 'who plays and the other side\'s way do not run into each other')
                c.close()
            print('in the app\'s own typefaces: the names stop short of the cut at four sizes')
        else: print('(FONTS_DIR not set: the names against the cut were measured in the fallback face only)')
        b.close()
    bad = [e for e in errors if 'ERR_' not in e]
    assert not bad, bad
    print('ENTRY OK')
except Exception as e:
    print('FAILED', repr(e)[:1800]); sys.exit(1)
finally:
    site.stop() if hasattr(site, 'stop') else None
