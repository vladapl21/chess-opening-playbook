"""End-to-end checks for the engine and the explore board.

The page is served over HTTP with engine/ beside it, the way GitHub Pages serves it: a web worker can't start from a
file:// page. The file:// build is checked too, for its fallback note."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out, URL as FILE_URL  # noqa: E402
from serve import Site  # noqa: E402
errors = []


def hook(pg, name=''):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def notation(text):
    """Squares, piece-letter moves or castling symbols in text the user reads (f7 and f2 are allowed)."""
    bad = [m for m in re.findall(r'\b[a-h][1-8]\b', text) if m not in ('f7', 'f2')]
    bad += re.findall(r'\b[KQRBN]x?[a-h][1-8]\b|\bO-O\b', text)
    return bad


def wait_depth(pg, d=12, secs=20):
    for _ in range(int(secs * 5)):
        if (pg.evaluate('EngineUI.r ? EngineUI.r.d : 0') or 0) >= d: return True
        pg.wait_for_timeout(200)
    return False


def ex_xy(pg, sq):
    box = pg.locator('#xb svg').bounding_box()
    f = 'abcdefgh'.index(sq[0]); r = int(sq[1]) - 1
    if pg.evaluate('S.ex.flip'): f, r = 7 - f, 7 - r
    return box['x'] + (f + .5) * box['width'] / 8, box['y'] + (7 - r + .5) * box['height'] / 8


def square(pg, sq):
    """the middle of a square of the drill board, on the screen"""
    box = pg.locator('#db svg').bounding_box()
    f = 'abcdefgh'.index(sq[0]); r = int(sq[1]) - 1
    if pg.evaluate('FLIP'): f, r = 7 - f, 7 - r
    return box['x'] + (f + .5) * box['width'] / 8, box['y'] + (7 - r + .5) * box['height'] / 8


def play_out(pg):
    """play the line on the drill board to its end, its own moves"""
    for _ in range(120):
        st = pg.evaluate('({state: S.drill.state, busy: S.drill.busy})')
        if st['state'] == 'done': return
        if st['busy']: pg.wait_for_timeout(150); continue
        u = pg.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(400)


def ex_move(pg, u, drag=False):
    (x1, y1), (x2, y2) = ex_xy(pg, u[:2]), ex_xy(pg, u[2:4])
    if drag: pg.mouse.move(x1, y1); pg.mouse.down(); pg.mouse.move(x2, y2, steps=6); pg.mouse.up()
    else: pg.mouse.click(x1, y1); pg.wait_for_timeout(80); pg.mouse.click(x2, y2)
    pg.wait_for_timeout(350)


site = Site(); APP = site.start()

try:
    with sync_playwright() as p:
        b = launch(p)
        ctx = b.new_context(viewport={'width': 1280, 'height': 900})
        pg = ctx.new_page(); hook(pg, 'desktop')

        # ---- study: the switch under the board turns the engine on; it remembers
        pg.goto(APP + '#line.fried-liver'); pg.wait_for_timeout(900)
        pg.keyboard.press('End'); pg.wait_for_timeout(200)
        assert pg.locator('#engcard').count() == 0 and pg.evaluate('Engine.state') == 'off', 'engine starts only when asked'
        pg.click('#cEng')
        assert wait_depth(pg, 14), pg.evaluate('[Engine.state, Engine.why]')
        card = pg.inner_text('#engcard')
        rows = pg.locator('#engcard .erow').count()
        print('study card:', card.replace('\n', ' | ')[:260])
        assert rows == 3, rows
        assert pg.locator('#sb svg g.eng .arr.e').count() == 3, 'three engine arrows'
        # three different moves, and no two of them read the same
        assert pg.evaluate('new Set(EngineUI.r.lines.map(l => l.pv[0])).size') == 3, pg.evaluate('EngineUI.r.lines.map(l => l.pv[0])')
        labels = pg.locator('#engcard .erow .el').all_inner_texts()
        assert len(set(labels)) == 3, labels
        # the end of a main line also says what to aim for from here; earlier positions don't
        plan = pg.inner_text('.plan'); print('plan:', plan.replace('\n', ' | ')[:160])
        assert plan.upper().startswith('PLAN FROM HERE') and pg.locator('.plan li').count() >= 2 and not notation(plan), plan
        assert 'depth' in pg.inner_text('#stext') and not notation(card), notation(card)
        pg.screenshot(path=out + 'engine_study.png')
        # hovering a move singles out its arrow
        pg.hover('#engcard [data-ek="1"]'); pg.wait_for_timeout(120)
        assert pg.locator('#sb svg g.eng .arr.e2.on').count() == 1 and pg.locator('#sb svg g.eng .arr.e.dim').count() == 2
        pg.mouse.move(5, 5)
        # stepping back re-analyses; stepping forward again shows what was found at once (kept for the session)
        fen_end, d_end = pg.evaluate('EngineUI.host.fen'), pg.evaluate('EngineUI.r.d')
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(300)
        assert pg.evaluate('EngineUI.host.fen') != fen_end and pg.locator('.plan').count() == 0
        assert wait_depth(pg, 10)
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(60)
        assert pg.evaluate('EngineUI.r.d') >= d_end and pg.locator('#engcard .erow').count() == 3
        # the card says what your book plays: the position after both knights, reached in the Nimzowitsch order, is the
        # Italian's, so the bishop to the Italian square is named, whatever the engine ranks first, from the first card on
        BOOKED = "(() => { const c = bookNodeAt(EngineUI.host.fen), e = document.querySelector('.eng .ebook'); return [c === null ? null : N[c].u, e ? e.innerText.replace(/\\n/g, ' ') : null, c === null ? null : N[c].l]; })()"
        pg.evaluate("exploreFrom('r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3', {title: 'both knights'})"); pg.wait_for_timeout(150)
        early = pg.evaluate(BOOKED)
        assert wait_depth(pg, 14)
        bk = pg.evaluate(BOOKED); print('your book in the engine\'s card:', bk, '| the engine\'s moves:', pg.evaluate('EngineUI.r.lines.map(l => l.pv[0])'))
        assert bk[0] == 'f1c4' and bk[1] and bk[1].startswith('Your book') and bk[2] in bk[1] and early == bk, (early, bk)
        assert pg.locator('.eng .erow .chip').count() == 0, 'said once, on its own line'
        pg.evaluate("exBack()"); pg.wait_for_timeout(400)
        pg.evaluate("exploreFrom('rnbqkbnr/1ppppppp/8/p7/P7/8/1PPPPPPP/RNBQKBNR w KQkq - 0 2', {title: 'edge pawns'})")
        assert wait_depth(pg, 10) and pg.locator('.eng .ebook').count() == 0, 'no line where the book has no move'
        pg.evaluate("exBack()"); pg.wait_for_timeout(400); assert pg.evaluate("S.view") == 'study'
        pg.reload(); pg.wait_for_timeout(900)
        pg.goto(APP + '#line.fried-liver'); pg.wait_for_timeout(600)
        assert pg.locator('#engcard').count() == 1 and pg.get_attribute('#cEng', 'aria-pressed') == 'true', 'switch remembered'

        # ---- a move from the card opens the explore board with that move played
        pg.keyboard.press('End'); pg.wait_for_timeout(200)
        assert wait_depth(pg, 12)
        best = pg.evaluate('EngineUI.r.lines[0].pv[0]')
        pg.click('#engcard [data-ek="0"]'); pg.wait_for_timeout(700)
        X = pg.evaluate('({view: S.view, moves: S.ex.moves, i: S.ex.i, base: S.ex.base, title: S.ex.title})')
        B = X['base']; print('explore:', {k: v for k, v in X.items() if k != 'moves'}, X['moves'][B:])
        assert X['view'] == 'explore' and B > 0 and X['moves'][B:] == [best] and X['i'] == B + 1, 'the moves from the start come along'
        assert pg.evaluate('location.hash') == '#explore'
        assert wait_depth(pg, 12)
        assert not notation(pg.inner_text('#view')), notation(pg.inner_text('#view'))
        pg.screenshot(path=out + 'engine_explore.png')

        # step back, then play other moves for both sides (tap-tap and drag)
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(250)
        assert pg.evaluate('S.ex.i') == B
        legal = pg.evaluate("exChess().moves({verbose: true}).map(m => m.from + m.to)")
        other = next(u for u in legal if u != best[:4])
        ex_move(pg, other)
        assert pg.evaluate('S.ex.moves.slice(S.ex.base)') == [other] and pg.evaluate('S.ex.i') == B + 1, pg.evaluate('S.ex.moves')
        reply = pg.evaluate("exChess().moves({verbose: true}).map(m => m.from + m.to)")[0]
        ex_move(pg, reply, drag=True)
        assert pg.evaluate('S.ex.i') == B + 2, pg.evaluate('[S.ex.moves, S.ex.i]')
        # an illegal try changes nothing
        ex_move(pg, 'a1a8')
        assert pg.evaluate('S.ex.i') == B + 2
        # the board turns around and still takes moves the right way up
        pg.click('#xFlip'); pg.wait_for_timeout(200)
        assert pg.evaluate('S.ex.flip') != pg.evaluate('FLIP')
        u3 = pg.evaluate("exChess().moves({verbose: true}).map(m => m.from + m.to)")[0]
        ex_move(pg, u3)
        assert pg.evaluate('S.ex.i') == B + 3 and pg.evaluate(f'S.ex.moves[{B + 2}]') == u3
        assert pg.locator('.timeline .trow').count() == B + 3

        # the engine answers your moves when asked
        pg.check('#exAns'); pg.wait_for_timeout(200)
        before = pg.evaluate('S.ex.i')
        if pg.evaluate('S.ex.busy'):  # it was the engine's turn: it moves first
            for _ in range(40):
                if not pg.evaluate('S.ex.busy'): break
                pg.wait_for_timeout(150)
            before = pg.evaluate('S.ex.i')
        mine = pg.evaluate("exChess().moves({verbose: true}).map(m => m.from + m.to)")[0]
        ex_move(pg, mine)
        for _ in range(40):
            if pg.evaluate('S.ex.i') == before + 2 and not pg.evaluate('S.ex.busy'): break
            pg.wait_for_timeout(150)
        print('engine answered:', pg.evaluate('S.ex.moves.slice(-2)'))
        assert pg.evaluate('S.ex.i') == before + 2
        pg.uncheck('#exAns')

        # play the engine's line on the board, then stop it
        assert wait_depth(pg, 10)
        i0 = pg.evaluate('S.ex.i')
        pg.click('#eLine'); pg.wait_for_timeout(2600)
        assert pg.evaluate('!!S.ex.auto') and pg.evaluate('S.ex.i') >= i0 + 2, pg.evaluate('[S.ex.i, i0]')
        pg.click('#xPlay'); pg.wait_for_timeout(200)
        assert not pg.evaluate('!!S.ex.auto')

        # a reload keeps the explored position; Back returns to the lesson where you left it
        moves = pg.evaluate('S.ex.moves')
        pg.reload(); pg.wait_for_timeout(900)
        assert pg.evaluate('S.view') == 'explore' and pg.evaluate('S.ex.moves') == moves
        pg.click('#exBack'); pg.wait_for_timeout(400)
        assert pg.evaluate('[S.view, S.line]') == ['study', 'fried-liver'], pg.evaluate('[S.view, S.line]')
        assert pg.evaluate('S.i') == pg.evaluate('LINES[S.line].n.length - 1')

        # ---- drill: the engine stays away while you play, and opens on the final position afterwards
        pg.evaluate("startDrillLine('setup')"); pg.wait_for_timeout(500)
        assert pg.evaluate('EngineUI.host') is None and pg.locator('#engcard').count() == 0
        for _ in range(80):
            st = pg.evaluate('({state: S.drill.state, busy: S.drill.busy})')
            if st['state'] == 'done': break
            if st['busy']: pg.wait_for_timeout(200); continue
            u = pg.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(800)
        assert pg.locator('.plan').count() == 1, 'a finished main line shows its plan'
        # the line over, the engine comes on by itself, as on a finished practice game: the verdict under the board,
        # its arrows on it and its card in the panel, on the line's last position
        last = pg.evaluate("nodeFen(LINES['setup'].n[LINES['setup'].n.length - 1])")
        assert pg.evaluate("EngineUI.host && EngineUI.host.board") == 'db' and pg.evaluate('EngineUI.host.fen') == last
        assert wait_depth(pg, 10), pg.evaluate('[Engine.state, Engine.why]')
        assert pg.locator('#deval').is_visible() and 'Engine, depth' in pg.inner_text('#deval')
        assert pg.locator('#db svg g.eng path, #db svg g.eng line, #db svg g.eng polygon').count() > 0, 'the engine draws its arrows on the drill board'
        assert pg.locator('#deng .ebest li').count() >= 1 and not notation(pg.inner_text('#deng')), pg.inner_text('#deng')
        assert pg.locator('#dExplore').count() == 0, 'no button: the engine is already on'
        pg.screenshot(path=out + 'engine_drill_end.png', full_page=True)
        # a move for either side plays on from there on the explore board, with the plan
        u = pg.evaluate('legalFor()[0]'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(500)
        assert pg.evaluate('S.view') == 'explore' and pg.evaluate('S.ex.start') == pg.evaluate('START_FEN')
        assert pg.evaluate('S.ex.base') > 0 and pg.evaluate('S.ex.moves[S.ex.base]') == u and pg.evaluate('S.ex.i') == pg.evaluate('S.ex.base') + 1
        assert pg.evaluate('exChess(S.ex.base).fen()') == last
        assert 'PLAN FROM THE END' in pg.inner_text('.plan').upper(), 'the plan comes along to the explore board'
        pg.click('#exBack'); pg.wait_for_timeout(400)
        assert pg.evaluate('S.view') == 'drill' and pg.evaluate('S.drill.state') == 'done'
        assert pg.evaluate("EngineUI.host && EngineUI.host.board") == 'db', 'back on the finished drill, the engine is on again'
        # the same with the mouse, the way a player does it: a click on a piece picks it up, a click on a square it can go
        # to plays the move (a finished line once left the board deaf to the pointer: tryMove alone never showed it)
        u = pg.evaluate('legalFor()[0]'); a, t = square(pg, u[:2]), square(pg, u[2:4])
        pg.mouse.click(*a); pg.wait_for_timeout(250)
        assert pg.evaluate('S.drill.sel') == u[:2], ('a click picks the piece up at the end of a line', pg.evaluate('[S.drill.sel, S.drill.busy, S.drill.state]'))
        pg.mouse.click(*t); pg.wait_for_timeout(600)
        assert pg.evaluate('S.view') == 'explore' and pg.evaluate('S.ex.moves[S.ex.base]') == u and pg.evaluate('exChess(S.ex.base).fen()') == last, 'a clicked move plays on from the end'
        pg.click('#exBack'); pg.wait_for_timeout(400)
        assert pg.evaluate('S.view') == 'drill' and pg.evaluate('S.drill.state') == 'done'
        # the arrows under the board step back and forward through the line, as on a finished practice game: the board,
        # the engine and a move made on the board all follow the position the steps are on
        n = pg.evaluate("LINES['setup'].n.length - 1")
        assert pg.evaluate("[drillAt(S.drill).i, drillAt(S.drill).n, drillAt(S.drill).end]") == [n, n, True] and pg.locator('#dctl .ctl').count() == 4
        assert pg.locator('#dctl [data-dv="1"]').is_disabled() and pg.locator('#dctl [data-dv="-1"]').is_enabled()
        gap = pg.evaluate("(() => { const b = document.getElementById('db').getBoundingClientRect(), c = document.getElementById('dctl').getBoundingClientRect(); return c.top - b.bottom; })()")
        assert gap >= 0, 'the arrows sit under the board, not on it'
        pg.click('#dctl [data-dv="-1"]'); pg.wait_for_timeout(500)
        mid = pg.evaluate("nodeFen(LINES['setup'].n[LINES['setup'].n.length - 2])")
        assert pg.evaluate("drillAt(S.drill).i") == n - 1 and pg.evaluate('EngineUI.host.fen') == mid and pg.evaluate("drillAt(S.drill).fen") == mid
        assert pg.locator('#db svg rect.hl').count() == 2, 'the move that reached the position is lit'
        assert wait_depth(pg, 8) and 'Engine, depth' in pg.inner_text('#deval') and pg.locator('#db svg g.eng > *').count() > 0, 'the engine reads the position stepped to'
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(300); assert pg.evaluate("drillAt(S.drill).i") == n - 2
        pg.keyboard.press('Home'); pg.wait_for_timeout(300)
        assert pg.evaluate("[drillAt(S.drill).i, drillAt(S.drill).fen === START_FEN]") == [0, True] and pg.locator('#dctl [data-dv="-1"]').is_disabled()
        pg.keyboard.press('ArrowRight'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(500)
        assert pg.evaluate("drillAt(S.drill).i") == 2 and pg.evaluate("drillAt(S.drill).fen") == pg.evaluate("nodeFen(LINES['setup'].n[2])")
        # a move from a position in the middle plays on from there: the moves up to it, then the move, and no plan (that is the end's).
        # With the mouse, on a piece that stands somewhere else at the end of the line: the board once picked from the
        # line's last position, so a step back left most pieces deaf to a click
        mid2 = pg.evaluate("drillAt(S.drill).fen")
        u = pg.evaluate("legalFor().find(m => fenArr(drillEnd(S.drill).fen.split(' ')[0])[sqi(m.slice(0, 2))] !== fenArr(drillAt(S.drill).fen.split(' ')[0])[sqi(m.slice(0, 2))])")
        assert u, 'a piece that has moved on by the end of the line'
        pg.mouse.click(*square(pg, u[:2])); pg.wait_for_timeout(250)
        assert pg.evaluate('S.drill.sel') == u[:2], ('a click picks the piece up on a step back', pg.evaluate('[S.drill.sel, drillAt(S.drill).i]'))
        pg.mouse.click(*square(pg, u[2:4])); pg.wait_for_timeout(600)
        assert pg.evaluate('S.view') == 'explore' and pg.evaluate('[S.ex.base, S.ex.moves[2]]') == [2, u] and pg.locator('.plan').count() == 0
        assert pg.evaluate('exChess(S.ex.base).fen()') == mid2 and 'end of' not in pg.evaluate('S.ex.title')
        pg.click('#exBack'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.view, drillAt(S.drill).i]") == ['drill', 2], 'back on the drill, at the move stepped to'
        assert pg.evaluate('EngineUI.host && EngineUI.host.fen') == mid2, 'and the engine on that position again'
        pg.keyboard.press('End'); pg.wait_for_timeout(400)
        assert pg.evaluate("drillAt(S.drill).end") and pg.evaluate('EngineUI.host.fen') == last
        # its line: the explore board plays it out
        assert wait_depth(pg, 8); pg.click('#eLine'); pg.wait_for_timeout(400)
        assert pg.evaluate('S.view') == 'explore' and pg.evaluate('S.ex.moves.length') > pg.evaluate('S.ex.base') + 1
        pg.click('#exBack'); pg.wait_for_timeout(400)
        # a line drill under way never has it, nor does the next line
        pg.click('#dAgain'); pg.wait_for_timeout(400)
        assert pg.evaluate('S.drill.state') == 'play' and pg.evaluate('EngineUI.host') is None and pg.locator('#deval').is_hidden()
        assert pg.locator('#dctl [data-dv]').count() == 0 and pg.locator('#dctl .pastctl [data-pv]').count() == 4, "a line being played has the steps back through its own moves, not a finished line's"

        # ---- a missed shot found: the engine on the position after it
        pg.evaluate('startPuzzle(0)'); pg.wait_for_timeout(400)
        assert pg.evaluate('EngineUI.host') is None
        pg.wait_for_function("S.drill && !S.drill.intro && !S.drill.busy", timeout=6000)      # (the moves that led to the shot are played in first)
        u = pg.evaluate('expectedMove()[0]'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(500)
        assert pg.evaluate('S.drill.state') == 'done' and pg.evaluate("EngineUI.host && EngineUI.host.board") == 'db'
        assert pg.evaluate('EngineUI.host.fen') == pg.evaluate('fenAfter(nodeFen(DATA.puzzles[S.drill.k].node), [S.drill.after.u])')
        assert wait_depth(pg, 8) and pg.locator('#deng .eng').count() == 1 and pg.locator('#pExplore').count() == 0
        # the steps go back through the game to the shot
        sh = pg.evaluate("[drillAt(S.drill).i, drillAt(S.drill).n, nodeUcis(DATA.puzzles[S.drill.k].node).length]"); assert sh[0] == sh[1] == sh[2] + 1, sh
        pg.click('#dctl [data-dv="-1"]'); pg.wait_for_timeout(400)
        assert pg.evaluate("drillAt(S.drill).fen") == pg.evaluate("nodeFen(DATA.puzzles[S.drill.k].node)") == pg.evaluate('EngineUI.host.fen')

        # ---- a course unit's steps. In the middle of the unit a step that is over is quiet: the steps back through it
        # and no engine; your own pieces stay put, and one of the other side's moved to a legal square opens the board
        # with the engine on that move. The step that ends the unit's line has the engine on by itself.
        ends = pg.evaluate("UNIT['w-italian'].walk.map((s, k) => stepEndsLine({walk: {u: 'w-italian', k}, id: s.line, stop: s.t}))")
        print('steps that end the unit\'s lines:', [k for k, e in enumerate(ends) if e], 'of', len(ends))
        assert ends[1] is False and ends[-1] is True and 1 <= ends.count(True) < len(ends) / 2, ends
        pg.evaluate("startWalk(UNIT['w-italian'], 1, 'try')"); pg.wait_for_timeout(500)
        pg.wait_for_function("S.drill && !S.drill.intro", timeout=8000)
        play_out(pg); pg.wait_for_timeout(600)
        q = pg.evaluate("[S.drill.state, drillOver(S.drill), stepQuiet(S.drill), EngineUI.host, document.getElementById('deval').hidden, !!document.getElementById('deng'), document.querySelectorAll('#dctl [data-dv]').length, drillAt(S.drill).fen.split(' ')[1]]")
        assert q == ['done', True, True, None, True, False, 4, 'b'], ('a step in the middle of its unit: stepped through, no engine', q)
        own = pg.evaluate("fenArr(drillAt(S.drill).fen.split(' ')[0]).filter(p => p && p === p.toUpperCase() && pickable(p)).length")
        theirs = pg.evaluate("fenArr(drillAt(S.drill).fen.split(' ')[0]).filter(p => p && p === p.toLowerCase() && pickable(p)).length")
        assert own == 0 and theirs == pg.evaluate("fenArr(drillAt(S.drill).fen.split(' ')[0]).filter(p => p && p === p.toLowerCase()).length") >= 12, ('only the other side\'s pieces can be picked up', own, theirs)
        mv = pg.evaluate('legalFor()[0]'); step_fen = pg.evaluate('drillAt(S.drill).fen')
        pg.mouse.move(*square(pg, mv[:2])); pg.mouse.down(); pg.mouse.move(*square(pg, mv[2:4]), steps=6); pg.mouse.up(); pg.wait_for_timeout(700)
        ex = pg.evaluate("[S.view, S.ex.moves[S.ex.moves.length - 1], S.ex.i === S.ex.moves.length, document.getElementById('exBack').innerText.split('\\n')[0], document.querySelector('.tabs [aria-selected=true]').dataset.view]")
        print('one of their pieces moved at the end of a step:', mv, '->', ex)
        assert ex[0] == 'explore' and ex[1][:4] == mv[:4] and ex[2] and ex[3] == 'Back to the step' and ex[4] == 'course', ex
        assert wait_depth(pg, 8) and pg.evaluate("EngineUI.host.board") == 'xb' and pg.locator('#engcard .erow').count() == 3 and not notation(pg.inner_text('#engcard')), 'the engine is on there'
        pg.screenshot(path=out + 'engine_step_their_move.png')
        pg.click('#exBack'); pg.wait_for_timeout(500)
        assert pg.evaluate("[S.view, S.drill.walk.k, S.drill.state, EngineUI.host, drillAt(S.drill).fen]") == ['drill', 1, 'done', None, step_fen], 'back on the step, still quiet'
        # a move back it is your own turn: their pieces go where they could have gone instead of the reply they made
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(300)
        alt = pg.evaluate("(() => { const D = S.drill, at = drillAt(D); return {turn: at.fen.split(' ')[1], i: at.i, n: at.n, last: drillSeq(D).us[at.i - 1], alts: stepInstead(D), legal: legalFor(), eng: EngineUI.host}; })()")
        assert alt['turn'] == 'w' and alt['i'] == alt['n'] - 1 and alt['eng'] is None and len(alt['alts']) > 5 and alt['legal'] == [a[0] for a in alt['alts']], alt
        moved = [a for a in alt['alts'] if a[1][:2] == alt['last'][:2]]      # (the piece that made the reply: picked up where it stands now)
        assert all(a[1][:4] != alt['last'][:4] for a in alt['alts']) and all(a[0][:2] == alt['last'][2:4] and a[0][2:] == a[1][2:] for a in moved), (alt['last'], moved)
        assert all(a[0] == a[1] for a in alt['alts'] if a not in moved), 'the others from where they stand'
        shown, real = (moved or alt['alts'])[0]
        pg.mouse.move(*square(pg, shown[:2])); pg.mouse.down(); pg.wait_for_timeout(120)
        dots = pg.evaluate("S.drill.sel"); assert dots == shown[:2], dots
        pg.mouse.move(*square(pg, shown[2:4]), steps=6); pg.mouse.up(); pg.wait_for_timeout(700)
        ex = pg.evaluate("[S.view, S.ex.moves[S.ex.moves.length - 1], S.ex.moves.length, S.ex.i]"); print('  instead of their reply', alt['last'], ':', shown, '->', ex)
        assert ex[0] == 'explore' and ex[1] == real and ex[2] == ex[3] == alt['i'], ex
        pg.click('#exBack'); pg.wait_for_timeout(500)
        assert pg.evaluate("[S.view, drillAt(S.drill).i]") == ['drill', alt['i']], 'back on the step, at the move stepped to'
        u = pg.evaluate("new Chess(drillAt(S.drill).fen).moves({verbose: true})[0]"); pg.evaluate(f"tryMove('{u['from']}', '{u['to']}')"); pg.wait_for_timeout(300)
        assert pg.evaluate('S.view') == 'drill', 'a move of your own does not play on in the middle of a unit'
        # the step that ends the unit's line: watched, and then from memory, the engine is on as after any line
        kend = ends.index(True)
        for mode, box in (('watch', 'Now you'), ('try', 'Step done')):
            pg.evaluate(f"startWalk(UNIT['w-italian'], {kend}, '{mode}')"); pg.wait_for_timeout(500)
            pg.wait_for_function("S.drill && !S.drill.intro", timeout=8000)
            assert pg.evaluate('EngineUI.host') is None and pg.locator('#deval').is_hidden(), 'no engine while the step is played'
            play_out(pg); pg.wait_for_timeout(600)
            e = pg.evaluate("[S.drill.state, stepQuiet(S.drill), EngineUI.host && EngineUI.host.board, EngineUI.host && EngineUI.host.fen === drillAt(S.drill).fen, document.getElementById('deval').hidden, document.querySelector('#dpanel .donebox h4').innerText]")
            assert e == ['done', False, 'db', True, False, box], (mode, e)
            assert wait_depth(pg, 8) and pg.locator('#deng .eng').count() == 1 and pg.locator('#deng .ebest li').count() >= 1 and not notation(pg.inner_text('#deng')), pg.inner_text('#deng')
            assert re.match(r'Engine, depth \d+: ', pg.inner_text('#deval')) and not notation(pg.inner_text('#deval'))
        pg.screenshot(path=out + 'engine_step_end.png')
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(400)
        assert pg.evaluate("EngineUI.host.fen === drillAt(S.drill).fen && !drillAt(S.drill).end"), 'and on the move stepped back to'
        u = pg.evaluate("new Chess(drillAt(S.drill).fen).moves({verbose: true})[0]"); pg.evaluate(f"tryMove('{u['from']}', '{u['to']}')"); pg.wait_for_timeout(400)
        assert pg.evaluate('S.view') == 'explore', 'with the line over a move for either side plays on'
        pg.click('#exBack'); pg.wait_for_timeout(400)

        # ---- Black book, phone width, dark: the board faces Black and nothing scrolls sideways
        ph = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, color_scheme='dark')
        q = ph.new_page(); hook(q, 'phone')
        q.goto(APP + '#b.line.bsl-slow'); q.wait_for_timeout(900)
        q.keyboard.press('End'); q.wait_for_timeout(200)
        q.click('#cEng'); assert wait_depth(q, 10)
        assert q.evaluate('document.documentElement.scrollWidth') <= 390
        q.screenshot(path=out + 'engine_phone_study_dark.png', full_page=True)
        q.click('#exHere'); q.wait_for_timeout(500)
        assert q.evaluate('S.ex.flip') is True and q.evaluate('ME') == 0
        assert wait_depth(q, 10)
        assert q.evaluate('document.documentElement.scrollWidth') <= 390
        q.screenshot(path=out + 'engine_phone_explore_dark.png', full_page=True)
        # a finished line on a phone: a tap picks a piece up, a tap on a square plays on from the end
        q.evaluate("go('drill'); useSide('w'); startDrillLine('setup')"); q.wait_for_timeout(500); play_out(q); q.wait_for_timeout(600)
        assert q.evaluate('S.drill.state') == 'done' and q.evaluate('drillOver(S.drill)')
        q.evaluate('pageTo(0)'); q.wait_for_timeout(200)
        u = q.evaluate('legalFor()[0]'); a, t = square(q, u[:2]), square(q, u[2:4])
        q.touchscreen.tap(*a); q.wait_for_timeout(300)
        assert q.evaluate('S.drill.sel') == u[:2], ('a tap picks the piece up at the end of a line', q.evaluate('[S.drill.sel, S.drill.busy]'))
        q.touchscreen.tap(*t); q.wait_for_timeout(700)
        assert q.evaluate('S.view') == 'explore' and q.evaluate('S.ex.moves[S.ex.base]') == u, 'a tapped move plays on from the end, on a phone'
        # and from a step back: the piece is picked up where the board shows it, and the way back is to that step
        q.click('#exBack'); q.wait_for_timeout(500)
        for _ in range(3): q.tap('#dctl [data-dv="-1"]'); q.wait_for_timeout(250)
        at = q.evaluate("[drillAt(S.drill).i, drillAt(S.drill).fen]")
        u = q.evaluate("legalFor().find(m => fenArr(drillEnd(S.drill).fen.split(' ')[0])[sqi(m.slice(0, 2))] !== fenArr(drillAt(S.drill).fen.split(' ')[0])[sqi(m.slice(0, 2))])") or q.evaluate('legalFor()[0]')
        q.touchscreen.tap(*square(q, u[:2])); q.wait_for_timeout(300)
        assert q.evaluate('S.drill.sel') == u[:2], ('a tap picks the piece up on a step back, on a phone', q.evaluate('[S.drill.sel, drillAt(S.drill).i]'))
        q.touchscreen.tap(*square(q, u[2:4])); q.wait_for_timeout(700)
        assert q.evaluate('S.view') == 'explore' and q.evaluate('exChess(S.ex.base).fen()') == at[1] and q.evaluate('S.ex.moves[S.ex.base]') == u
        q.click('#exBack'); q.wait_for_timeout(500)
        assert q.evaluate("[S.view, drillAt(S.drill).i]") == ['drill', at[0]], 'back on the drill, at the step it left from, on a phone'

        # ---- a Sandbox game that has ended keeps its board live: the verdict and the arrows under and on the board, steps
        #      back and forward through the game, and a move for either side plays on from there. No button to press.
        g = b.new_context(viewport={'width': 1280, 'height': 900}).new_page(); hook(g, 'sandbox'); g.goto(APP + '#sandbox'); g.wait_for_timeout(900)
        for _ in range(8):      # (a game down a line that ends in mate has no engine to wait for: its verdict is the mate. Another game then.)
            g.evaluate("""async () => { sbStart(); for (let t = 0; t < 600; t++){ await new Promise(r => setTimeout(r, 50)); const D = S.drill; if (D.state === 'done') break;
                if (!D.busy && myTurnAt(D.node)){ const ks = sbMyKids(D.node); if (ks.length) sbGo(ks[0], false); } } }""")
            assert g.evaluate("S.drill.state") == 'done' and g.locator('#sbExplore').count() == 0 and g.locator('#sbAgain').count() == 1
            g.wait_for_timeout(500)
            if 'Checkmate' not in g.inner_text('#sbeval'): break
        for _ in range(60):
            if 'depth' in g.inner_text('#sbeval') and g.locator('#db svg g.eng path, #db svg g.eng line').count(): break
            g.wait_for_timeout(250)
        end = g.evaluate("[document.getElementById('sbeval').innerText, document.querySelectorAll('#db svg g.eng > *').length, !!document.querySelector('#sbeng .ebest'), S.drill.vi, S.drill.hist.length - 1]")
        print('a finished Sandbox game:', end); assert 'depth' in end[0] and end[1] >= 1 and end[2] and end[3] == end[4], end
        fen0 = g.evaluate("dFen()"); g.click('[data-sbv="-1"]'); g.wait_for_timeout(600)
        back = g.evaluate("[S.drill.vi, dFen(), document.querySelector('[data-sbv=\"1\"]').disabled]"); print('  a step back:', back[0], back[2])
        assert back[0] == end[4] - 1 and back[1] != fen0 and back[2] is False
        g.keyboard.press('ArrowRight'); g.wait_for_timeout(500); assert g.evaluate("S.drill.vi") == end[4]
        ov = g.evaluate("(() => { const b = document.getElementById('db').getBoundingClientRect(), c = document.getElementById('sbctl').getBoundingClientRect(); return c.top - b.bottom; })()")
        assert ov >= 0, 'the controls sit under the board, not on it'
        mv = g.evaluate("legalFor()[0]"); g.evaluate(f"tryMove('{mv[:2]}', '{mv[2:4]}')"); g.wait_for_timeout(700)
        on = g.evaluate("[S.view, S.ex.moves[S.ex.moves.length - 1], S.ex.i === S.ex.moves.length]"); print('  a move on that board:', mv, '->', on)
        assert on[0] == 'explore' and on[1][:4] == mv[:4] and on[2], on
        g.evaluate("exBack()"); g.wait_for_timeout(600)
        assert g.evaluate("[S.view, S.drill && S.drill.state]") == ['sandbox', 'done'] and g.locator('#sbeval').count() == 1
        # with the mouse, a few moves back: the piece is picked up where the board shows it, and Back returns to that move
        for _ in range(3): g.click('[data-sbv="-1"]'); g.wait_for_timeout(250)
        vi, f3 = g.evaluate("[S.drill.vi, nodeFen(dNode())]")
        mv = g.evaluate("legalFor()[0]"); g.mouse.click(*square(g, mv[:2])); g.wait_for_timeout(250)
        assert g.evaluate('S.drill.sel') == mv[:2], ('a click picks the piece up a few moves back', g.evaluate('[S.drill.sel, S.drill.vi]'))
        g.mouse.click(*square(g, mv[2:4])); g.wait_for_timeout(700)
        assert g.evaluate('S.view') == 'explore' and g.evaluate('S.ex.moves[S.ex.moves.length - 1]')[:4] == mv[:4]
        g.click('#exBack'); g.wait_for_timeout(600)
        assert g.evaluate("[S.view, S.drill.vi, nodeFen(dNode())]") == ['sandbox', vi, f3], 'back on the game, at the move stepped to'
        g.click('#sbAgain'); g.wait_for_timeout(700)
        assert g.evaluate("[S.drill.state, !!EngineUI.host, document.querySelectorAll('#db svg g.eng').length]") == ['play', False, 0], 'no engine once the next game is on'
        g.screenshot(path=out + 'engine_sandbox_next.png')

        # ---- opened as a file, the engine can't start: the card says so, nothing breaks
        f = b.new_context(viewport={'width': 1280, 'height': 900}).new_page(); hook(f, 'file')
        f.goto(FILE_URL + '#line.fried-liver'); f.wait_for_timeout(900)
        if f.get_attribute('#cEng', 'aria-pressed') != 'true': f.click('#cEng')
        f.wait_for_timeout(300)
        print('file:// note:', f.inner_text('#engcard').replace('\n', ' | '))
        assert f.evaluate('Engine.state') == 'failed' and 'website' in f.inner_text('#engcard')
        b.close()
finally:
    site.stop()
print('ERRORS:', errors[:8])
assert not errors
print('engine checks passed')
