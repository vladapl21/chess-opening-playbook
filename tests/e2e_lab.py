"""The Analysis tab (app/lab.js): a free board over your book.

The tab, its address and its place in the history; the book's card at move one (your move with its reason and a green
arrow; with an opening added beside the others, both first moves); a move made on the board and by a row; the other
side's moves, likeliest first, their shares in order, each with its lines; the names a move starts; the named variations
from a position, each reached by the moves it lists; the lines from a position, the longest first, and a line put on the
board; a move the book does not have (Not in your book, how many moves ago, Back to your book); Flip the board and the F
key reading the other colour's book; the engine as a switch (off: no card, no arrows of its own); the Englund Gambit as
the Queen's Gambit holds it (the bishop to f4 after the knight, the queen's raid, the knight and never the bishop, both
defences and the trap shown as a mistake); the position kept through a reload and across tabs; the board another page
opens with the engine still that page's own; a phone; a new visitor, for whom the tab is locked. Over local HTTP, the
website's own page with the places as paths."""
import sys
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


CARD = """(() => { const c = document.querySelector('.labcard'), t = e => e.textContent.replace(/\\s+/g, ' ').trim();
  return {heads: [...c.querySelectorAll('.labh')].map(t), rows: [...c.querySelectorAll(':scope > .labrow')].map(r => [r.dataset.labu || r.dataset.labpath || r.dataset.labline, t(r), r.className.replace('labrow', '').trim()]),
    side: t(c.querySelector('.labside')), off: c.classList.contains('off'), out: c.querySelector('.labout') ? t(c.querySelector('.labout')) : '', arrows: [...document.querySelectorAll('#xb svg g.arr')].map(g => g.className.baseVal.replace('arr', '').trim())}; })()"""
def play(pg, moves):
    for u in moves.split(): pg.evaluate(f"exPush('{u}', true)"); pg.wait_for_timeout(90)
    pg.wait_for_timeout(200)


try:
    with sync_playwright() as p:
        b = launch(p)
        c = b.new_context(viewport={'width': 1280, 'height': 800}); c.add_init_script(PATHS)
        pg = c.new_page(); hook(pg); pg.goto(URL + 'home'); pg.wait_for_function("typeof Lab !== 'undefined' && typeof COURSE !== 'undefined'"); pg.wait_for_timeout(600)
        pg.evaluate("['tab-course'].forEach(k => Coach.mark(k)); Coach.hush()")

        # ---- the tab: after Your games; its own address; a place one deep; its first word from the coach, said once
        pg.click('.tabs [data-view="analysis"]'); pg.wait_for_timeout(500)
        st = pg.evaluate("[S.view, placeToken(), location.pathname, document.querySelector('.tabs [aria-selected=\"true\"]').dataset.view, Nav.depth(), Lab.on(), !!Nav.bar(), document.documentElement.classList.contains('inplay')]")
        assert st == ['explore', 'analysis', '/analysis', 'analysis', 1, True, False, False], st
        tip = pg.evaluate("(() => { const b = document.querySelector('.coach .cbub'); return b ? b.innerText.replace(/\\s+/g, ' ').trim() : ''; })()"); print('the coach:', tip)
        assert 'Your book, move by move' in tip and sum(len(x.split()) for x in ['Your book, move by move', 'Green: your move. Blue: theirs']) <= 14
        pg.evaluate("Coach.hush()")
        pg.go_back(); pg.wait_for_timeout(500); assert pg.evaluate("[Lab.on(), S.view, location.pathname]") == [False, 'course', '/home'], 'the browser\'s Back leaves the tab for Home'
        pg.click('.tabs [data-view="analysis"]'); pg.wait_for_timeout(500); assert pg.evaluate("[Lab.on(), S.ex.i, Nav.depth()]") == [True, 0, 1]

        # ---- move one: your move, its reason, a green arrow; the named variations and nothing of the other side's
        K = pg.evaluate(CARD); print('move one:', K['heads'], K['rows'][0])
        assert K['side'] == 'Your book as White' and K['heads'][0] == 'Your book plays' and K['rows'][0][0] == 'e2e4' and 'me' in K['rows'][0][2] and 'lines' in K['rows'][0][1], K
        assert pg.evaluate("[...document.querySelectorAll('.labwhy li')].length") >= 1 and any(h.startswith('Named variations from here') for h in K['heads']), K
        assert pg.evaluate("[document.getElementById('engcard').hidden, Lab.eng, !!EngineUI.host]") == [True, False, False], 'the engine is a switch, off to start with'
        assert pg.evaluate("document.querySelectorAll('#xb svg g.arr.g').length") == 1, 'the book\'s move is the green arrow'
        pg.screenshot(path=str(out / 'lab_start.png'))

        # ---- a row plays its move; then the other side's moves, likeliest first, each with its share and its lines
        pg.click('.labrow.me'); pg.wait_for_timeout(350)
        K = pg.evaluate(CARD); theirs = [r for r in K['rows'] if not r[2]]
        assert pg.evaluate("[S.ex.moves.join(' '), S.ex.i]") == ['e2e4', 1] and K['heads'][0].startswith('Black plays here') and len(theirs) >= 4, K
        shares = pg.evaluate("[...document.querySelectorAll('.labcard > .labrow:not(.var):not(.line):not(.out) .labq')].map(e => parseFloat(e.innerText))")
        assert shares == sorted(shares, reverse=True) and shares[0] >= 20, ('likeliest first', shares)
        named = pg.evaluate("[...document.querySelectorAll('.labcard > .labrow .ntag, .labcard > .labrow .named')].map(e => e.innerText.trim())"); print('names at move one:', named[:8])
        assert any('Sicilian' in n for n in named) and any('Caro-Kann' in n or 'French' in n for n in named), named
        # (a name's row plays the moves that reach it, and the board's own name says so)
        v = pg.evaluate("(() => { const r = [...document.querySelectorAll('.labrow.var')].find(x => /Italian Game$/.test(x.querySelector('.lbl').innerText.trim())); r.click(); return r.dataset.labpath; })()"); pg.wait_for_timeout(400)
        assert pg.evaluate("[document.querySelector('.oname').innerText.trim(), S.ex.i === S.ex.moves.length]") == ['Italian Game', True] and len(v.split()) == 4, v
        pg.screenshot(path=str(out / 'lab_italian.png'))

        # ---- the lines from a position: the longest first; a line's row puts its moves on the board
        L = pg.evaluate("[...document.querySelectorAll('.labrow.line')].map(r => [r.dataset.labline, parseInt(r.querySelector('.labn').innerText)])")
        assert len(L) >= 3 and [x[1] for x in L] == sorted([x[1] for x in L], reverse=True), ('the longest first', L[:6])
        i0 = pg.evaluate("S.ex.i"); pg.click('.labrow.line'); pg.wait_for_timeout(400)
        on = pg.evaluate(f"[S.ex.i, S.ex.moves.join(' ') === LINES['{L[0][0]}'].n.slice(1).map(i => N[i].u).join(' ')]"); assert on == [i0 + 1, True], ('the line is on the board, a move played', on)
        pg.keyboard.press('End'); pg.wait_for_timeout(300); end = pg.evaluate(CARD); assert 'Your line ends here' in end['out'], end
        pg.keyboard.press('Home'); pg.wait_for_timeout(300); assert pg.evaluate("S.ex.i") == 0

        # ---- a move the book does not have: it says so, and takes the board back
        play(pg, 'e2e4 e7e5 a2a4 a7a5'); off = pg.evaluate(CARD); print('off the book:', off['out'])
        assert off['off'] and 'Not in your book' in off['out'] and not off['rows'] and not off['arrows'], off
        pg.click('#labBack'); pg.wait_for_timeout(300); back = pg.evaluate("[S.ex.i, document.querySelector('.labcard').classList.contains('off'), document.querySelector('.labrow.me').dataset.labu]"); assert back == [2, False, 'g1f3'], back

        # ---- quick on any device: a move never replays a position's whole tree to name it. The name each move starts is on
        #      its node (the build's marks), and what it gives is what replaying the moves gives. (A phone stood still for
        #      seconds at every move; turning the board to Black's book took most of a minute.)
        nm = pg.evaluate("""(() => { const out = {}; for (const s of ['w', 'b']){ useSide(s); let bad = 0, n = 0; for (let i = 1; i < N.length; i += 23){ n++; if (Openings.ofMoves(nodeUcis(i)) !== Openings.ofNode(i)) bad++; } out[s] = [DATA.onames, n, bad, N.filter(x => x.o).length]; } useSide('w'); return out; })()""")
        print('names from the build:', nm); assert all(v[0] == 1 and v[1] > 500 and v[2] == 0 and v[3] > 300 for v in nm.values()), nm
        sp = pg.evaluate("""(() => { const i0 = S.ex.i, m0 = S.ex.moves.slice(); if (S.ex.i) exStep(-999); let calls = 0; const om = Openings.ofMoves; Openings.ofMoves = function(){ calls++; return om.apply(this, arguments); };
          const t = {}; const T = (k, f) => { const t0 = performance.now(); f(); t[k] = Math.round(performance.now() - t0); };
          T('e4', () => exPush('e2e4', true)); T('e5', () => exPush('e7e5', true)); T('back', () => exStep(-999)); T('flip', () => Lab.flip()); T('flip back', () => Lab.flip());
          Openings.ofMoves = om; S.ex.moves = m0; S.ex.i = i0; exSave(); renderExplore(); return {t, calls}; })()""")
        print('a move, a step and a turn of the board (ms), and the games replayed for names:', sp)
        assert sp['calls'] <= 12 and max(sp['t'].values()) < 900, ('five drawings of the card replay the game on the board a handful of times, never the tree under it', sp)
        pg.wait_for_timeout(200)

        # ---- the engine is a switch: on, its card; off, gone
        pg.click('#labEng'); pg.wait_for_timeout(1200)
        assert pg.evaluate("[Lab.eng, document.getElementById('engcard').hidden, !!EngineUI.host, document.getElementById('labEng').getAttribute('aria-pressed')]") == [True, False, True, 'true']
        pg.click('#labEng'); pg.wait_for_timeout(300); assert pg.evaluate("[Lab.eng, document.getElementById('engcard').hidden, !!EngineUI.host]") == [False, True, False]

        # ---- Flip the board reads the other colour's book (the F key too); no White | Black switch
        pg.click('#labNew'); pg.wait_for_timeout(250); pg.click('#xFlip'); pg.wait_for_timeout(450)
        fl = pg.evaluate("[SIDE, S.ex.flip, S.view, document.querySelector('.labside').innerText.trim(), document.querySelectorAll('.sidesw, [data-side]').length]"); assert fl == ['b', True, 'explore', 'Your book as Black', 0], fl
        K = pg.evaluate(CARD); assert K['heads'][0].startswith('White plays here'), K
        play(pg, 'e2e4'); K = pg.evaluate(CARD); assert K['heads'][0] == 'Your book plays' and 'me' in K['rows'][0][2], K
        pg.keyboard.press('f'); pg.wait_for_timeout(450); assert pg.evaluate("[SIDE, S.ex.flip]") == ['w', False]

        # ---- the Englund Gambit, as the Queen's Gambit holds it (the opening added beside the others)
        pg.evaluate("setPack('whiteQG', 'qg')"); pg.wait_for_timeout(900)      # (a switch of what is in the book loads the page again)
        pg.wait_for_function("typeof Lab !== 'undefined' && typeof COURSE !== 'undefined' && typeof go === 'function'"); pg.wait_for_timeout(500)
        pg.evaluate("go('analysis')"); pg.wait_for_timeout(400); pg.evaluate("document.getElementById('labNew') && document.getElementById('labNew').click()"); pg.wait_for_timeout(400)
        K = pg.evaluate(CARD); assert [r[0] for r in K['rows'] if 'me' in r[2]] == ['e2e4', 'd2d4'], ('two first moves in the book', K['rows'][:3])
        play(pg, 'd2d4 e7e5 d4e5 b8c6'); K = pg.evaluate(CARD); assert K['rows'][0][0] == 'g1f3', ('the knight guards the pawn', K['rows'][0])
        play(pg, 'g1f3 d8e7'); K = pg.evaluate(CARD); assert K['rows'][0][0] == 'c1f4', ('then the bishop guards it again', K['rows'][0])
        nm = pg.evaluate("[...document.querySelectorAll('.otrail, .oname')].map(e => e.textContent.trim()).join(' / ')"); print('its name:', nm); assert 'Englund' in nm, nm
        play(pg, 'c1f4'); K = pg.evaluate(CARD); assert K['rows'][0][0] == 'e7b4' and K['heads'][0].startswith('Black plays here'), K
        play(pg, 'e7b4 f4d2 b4b2'); K = pg.evaluate(CARD); mine = [r[0] for r in K['rows'] if 'me' in r[2]]
        assert mine == ['b1c3'], ('the knight, never the bishop (a mistake shown on purpose is not the book\'s move)', K['rows'][:3])
        play(pg, 'b1c3'); K = pg.evaluate(CARD); rep = [r[0] for r in K['rows'] if not r[2]]; print('after the knight:', [r[1][:40] for r in K['rows'][:4]])
        assert rep[:2] == ['f8b4', 'c6b4'], ('the bishop that pins, then the knight that raids', rep)
        play(pg, 'f8b4 a1b1 b2a3 c3d5 b4d2 d1d2 a3a2 b1d1 e8d8'); K = pg.evaluate(CARD); assert K['rows'][0][0] == 'f3g5', K['rows'][0]
        play(pg, 'f3g5 g8h6 e5e6 f7e6 g5e6 d7e6'); K = pg.evaluate(CARD); assert K['rows'][0][0] == 'd5c3', K['rows'][0]
        pg.screenshot(path=str(out / 'lab_englund.png'))

        # ---- kept: through a reload, and when another tab is opened and this one come back to
        n = pg.evaluate("S.ex.moves.length"); pg.reload(); pg.wait_for_function("typeof Lab !== 'undefined' && typeof COURSE !== 'undefined'"); pg.wait_for_timeout(600)
        assert pg.evaluate("[Lab.on(), S.ex.moves.length, S.ex.i, placeToken()]") == [True, n, n, 'analysis']
        pg.click('.tabs [data-view="sandbox"]'); pg.wait_for_timeout(300); pg.click('.tabs [data-view="analysis"]'); pg.wait_for_timeout(400)
        assert pg.evaluate("[Lab.on(), S.ex.moves.length]") == [True, n], 'the tab is where it was left'
        # (the board a lesson opens with the engine is the lesson's own: its way back, no book card; the tab still has its position)
        pg.evaluate("useSide('w'); exploreFrom(START_FEN, {title: 'x', back: {view: 'games'}})"); pg.wait_for_timeout(400)
        assert pg.evaluate("[Lab.on(), !!document.getElementById('exBack'), document.querySelectorAll('.labcard').length, placeToken()]") == [False, True, 0, 'explore']
        pg.click('.tabs [data-view="analysis"]'); pg.wait_for_timeout(400); assert pg.evaluate("[Lab.on(), S.ex.moves.length]") == [True, n]
        c.close()

        # ---- a phone: under More; the board whole on the screen; rows a thumb high; a tap on a row plays it
        m = b.new_context(viewport={'width': 390, 'height': 760}, is_mobile=True, has_touch=True, device_scale_factor=2); m.add_init_script(PATHS)
        ph = m.new_page(); hook(ph, 'phone'); ph.goto(URL + 'home'); ph.wait_for_function("typeof Lab !== 'undefined' && typeof COURSE !== 'undefined'"); ph.wait_for_timeout(600); ph.evaluate("Coach.mark('tab-course'); Coach.mark('tab-analysis'); Coach.hush()")
        ph.tap('#moreBtn'); ph.wait_for_timeout(300); ph.tap('nav.tabs [data-view="analysis"]'); ph.wait_for_timeout(500)
        P = ph.evaluate("""(() => { const R = e => e.getBoundingClientRect(), bd = R(document.getElementById('xb')); return {on: Lab.on(), more: document.getElementById('moreBtn').classList.contains('cur'), bar: R(document.querySelector('nav.tabs')).height > 40,
          board: [Math.round(bd.left), Math.round(bd.right), Math.round(bd.width - bd.height)], wide: Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth),
          rows: [...document.querySelectorAll('.labrow')].filter(e => e.offsetParent).map(e => Math.round(R(e).height)), small: [...document.querySelectorAll('#view button, #view summary')].filter(e => e.offsetParent && !e.closest('.board') && (R(e).width < 40 || R(e).height < 39.5)).map(e => e.id || e.className)}; })()""")
        print('a phone:', {k: v for k, v in P.items() if k != 'rows'})
        assert P['on'] and P['more'] and P['bar'] and P['board'][0] >= 0 and P['board'][1] <= 390 and P['board'][2] == 0 and P['wide'] <= 390 and min(P['rows']) >= 44 and not P['small'], P
        ph.tap('.labrow.me'); ph.wait_for_timeout(350); assert ph.evaluate("S.ex.i") == 1
        ph.screenshot(path=str(out / 'lab_phone.png')); m.close(); b.close()

        # ---- a new visitor: the tab is locked, like the others that need a book
        nb = launch(p, house=False); n = nb.new_context(viewport={'width': 1280, 'height': 800}); n.add_init_script(PATHS)
        v = n.new_page(); hook(v, 'new'); v.goto(URL); v.wait_for_timeout(1200)
        lk = v.evaluate("[PERSONA, document.querySelector('.tabs [data-view=\"analysis\"]').classList.contains('lock'), document.querySelectorAll('.tabs button.lock').length]"); print('a new visitor:', lk); assert lk[:2] == ['new', True], lk
        v.click('.tabs [data-view="analysis"]'); v.wait_for_timeout(400)
        lk = v.evaluate("[S.view, document.querySelectorAll('.plocked').length, (document.querySelector('.plocked h3') || {}).innerText, document.querySelectorAll('.labcard, #xb').length]"); print('  its tab:', lk); assert lk == ['analysis', 1, 'Analysis', 0], lk
        nb.close()
    assert not errors, errors
    print('OK: the Analysis tab')
except Exception as e:
    import traceback; tb = traceback.extract_tb(e.__traceback__)[-1]; print('FAILED', f'line {tb.lineno}:', (tb.line or '')[:160], '|', repr(e)[:1500]); sys.exit(1)
finally:
    site.stop()
