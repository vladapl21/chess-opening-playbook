"""End-to-end checks for the Endings tab and the endings course (app/endings.js), over local HTTP with the real engine.

The house player sees the tab, which opens on its Learn part (the unit up next and the course; a unit opened there goes
back to it and stays under the tab), with Practise beside it; a new visitor doesn't see the tab. The kinds fold by group; the card above them names the next
ending and opens its idea picture by picture; a named mate takes back a move that lets the mate go. A rook mate is won with the exact table's moves (stars, the
record, the points, the engine on the board afterwards); a queen move that throws the win away is taken back with the
answer that punishes it, and the second miss shows the arrow; a king and pawn draw is held against the table's trickiest
tries; a Lucena position is won and a Philidor position held against the engine; a bishop left to be taken is a slip;
one of the house player's own endings is won and says what happened in the game. The level: the house player's
rating on the puzzle scale picks the positions (Everything leaves out the kinds too easy for it), Easier and Harder
move it; a unit's endings to win are near it, of its own kinds; a position from a real game is solved by
playing its solution through, with the game's own replies. Show me how plays a line with why each move is played,
to par, and Try it yourself starts the game; with no line it plays the engine's moves. Every way back works (a unit's
← Home, the units either side, a unit game's crumb, ← Endings), and a player with a playbook of their own gets the
basics at their level and none of the house player's own. The course: no switch on the Home tab, a unit's pictures
(not a step), its steps (each watched, then played alone with no arrow: a slip answered and taken back, the second one
showing the arrow, a move as good as the step's replaced by the step's own, a hint that keeps it from counting), and
then the endings to win alone: its whole line from the start with no arrow, then new positions of its kinds, until the
unit is passed; a game won with a hint doesn't count. There is no checkpoint. Then
the phone at 390px in the dark, the deep links, the merge of two copies of the record, and no notation anywhere the
player reads."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []


def hook(pg, name=''):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def notation(text):
    bad = [m for m in re.findall(r'\b[a-h][1-8]\b', text) if m not in ('f7', 'f2')]
    bad += re.findall(r'\b[KQRBN]x?[a-h][1-8]\b|\bO-O\b', text)
    return bad


def clean(pg, where):
    t = pg.inner_text('#app'); bad = notation(t)
    assert not bad, f'{where}: notation {bad}'


def idle(pg, secs=20):
    for _ in range(int(secs * 10)):
        if not pg.evaluate('S.drill && S.drill.busy'): return True
        pg.wait_for_timeout(100)
    return False


def play(pg, best, limit=40, secs=60):
    """Play `best` (a JS expression giving the player's move) until the ending is over."""
    for _ in range(limit):
        if pg.evaluate("S.drill.state") == 'done': break
        assert idle(pg, secs), 'the other side never answered'
        if pg.evaluate("S.drill.state") == 'done': break
        u = pg.evaluate(best)
        assert u, 'no move to play'
        pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(250)
    idle(pg, secs)
    return pg.evaluate("[S.drill.state, S.drill.res, S.drill.mine, S.drill.slips, S.drill.stars]")


ENGINE_BEST = "new Promise(r => egSearch(EG.fen(S.drill), x => r(x && x.pv[0]), 16, 900))"

site = Site(); APP = site.start()
try:
    with sync_playwright() as p:
        b = launch(p)
        ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); hook(pg, 'desktop')

        # ---- the tab: the house player's. It opens on Learn while the course isn't passed: the unit up next (its steps,
        # its button), then the course. A unit opened there goes back to it, and stays under the tab.
        pg.goto(APP + '#endings'); pg.wait_for_timeout(1200)
        assert pg.evaluate('S.view') == 'endings' and pg.locator('.tabs [data-view="endings"]').is_visible()
        learn = pg.evaluate("""[EG.tab(), document.querySelector('[data-egtab="eglearn"]').getAttribute('aria-selected'), document.querySelectorAll('ol.egpath .urow').length,
          document.querySelector('.eghero h3').innerText, document.getElementById('egLGo').innerText, document.querySelectorAll('.eghero .ministeps li').length]""")
        print('Learn:', learn)
        assert learn[:4] == ['learn', 'true', 8, 'The queen mate'] and learn[4] == "Step 1: a knight's jump away" and learn[5] == 4, learn
        pg.screenshot(path=out + 'eg_learn.png'); clean(pg, 'learn')
        # the tab's header is one row and all of it is used: the switch as wide as its two buttons (it stood alone on a
        # bar as wide as the page, most of it empty), then the course's progress and the ending rating out to the edge;
        # the same row, in the same place, on Practise
        HEAD = """(() => { const R = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)]; }, q = s => document.querySelector(s);
          const v = R(q('#view')), sw = R(q('.eghd .gseg')), bs = [...document.querySelectorAll('.eghd .gseg button')].map(R), st = R(q('.eghd .egstat')), bar = R(q('.eghd .cmeter .bar')), rt = R(q('.eghd .rstat'));
          return {sw, slack: (sw[1] - sw[0]) - bs.reduce((a, b) => a + b[1] - b[0], 0), fill: v[1] - rt[1], row: Math.max(sw[3], st[3]) - Math.min(sw[2], st[2]), bar: bar[1] - bar[0], pips: document.querySelectorAll('.eghd .cmeter .bar i').length,
            words: q('.eghd .egstat').innerText.replace(/\\s+/g, ' ').trim(), twice: document.querySelectorAll('.cmeter:not(.eghd .cmeter)').length && getComputedStyle(q('.egph')).display, wide: document.documentElement.scrollWidth - innerWidth}; })()"""
        h1 = pg.evaluate(HEAD); print('header on Learn:', h1)
        assert h1['slack'] <= 16 and abs(h1['fill']) <= 2 and h1['row'] <= 52 and h1['bar'] >= 200 and h1['pips'] == 8, h1
        assert h1['words'].startswith('0 of 8 passed') and 'ENDING RATING' in h1['words'].upper() and h1['twice'] in (0, 'none') and h1['wide'] <= 0, h1
        pg.click('ol.egpath [data-egunit="eg-rook"]'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.view, S.egFrom, document.querySelector('#egBack b').innerText, document.querySelector('.tabs [aria-selected=\"true\"]').dataset.view]") == ['egunit', 'tab', 'Endings', 'endings']
        pg.click('#egBack'); pg.wait_for_timeout(400)
        assert pg.evaluate("[S.view, EG.tab(), !!document.querySelector('ol.egpath')]") == ['endings', 'learn', True]
        pg.click('[data-egtab="egprac"]'); pg.wait_for_timeout(400)
        assert pg.evaluate('EG.tab()') == 'prac' and pg.locator('[data-egk]').count() > 0
        assert pg.locator('[data-egk="all"][aria-pressed="true"]').count() == 1 and pg.locator('[data-egk]').count() >= 45
        # the kinds fold by group: only the group names show until one is opened
        assert pg.locator('details.egg').count() == 7 and pg.locator('details.egg[open]').count() == 0 and not pg.locator('[data-egk="r"]').is_visible()
        pg.screenshot(path=out + 'eg_home.png'); clean(pg, 'home')
        pg.click('details.egg[data-eggrp="Mates"] summary'); pg.wait_for_timeout(150)
        pg.click('[data-egk="r"]'); pg.wait_for_timeout(200)
        assert pg.evaluate('EG.pick') == ['r'] and pg.evaluate('EG.peek.k') == 'r'
        assert pg.locator('details.egg[open]').count() == 1, 'a group stays open after a pick'
        assert '1 of 5' in pg.inner_text('details.egg[data-eggrp="Mates"] summary')
        pg.click('[data-egk="all"]'); pg.wait_for_timeout(200)
        assert pg.evaluate('EG.pick') is None

        # ---- the card above the kinds: the next ending's kind and goal, and its idea picture by picture
        pg.click('details.egg[data-eggrp="Mating patterns"] summary'); pg.wait_for_timeout(150)
        pg.click('[data-egk="bod"]'); pg.wait_for_timeout(300)
        top = pg.inner_text('.egtop'); print('next ending:', ' '.join(top.split()))
        assert pg.evaluate('EG.peek.k') == 'bod' and "boden's mate" in top.lower() and re.search(r'Mate in \d', top)
        n_idea = pg.evaluate("EG.kind('bod').idea.length")
        pg.click('#egIdea'); pg.wait_for_timeout(200)
        assert 'the idea' in pg.inner_text('.egtop').lower() and pg.locator('#db svg g.arr.g').count() >= 1, 'the idea on the board, with its green arrow'
        assert pg.evaluate("S.egIdea.i") == 0 and pg.locator('#eiNext').count() == (1 if n_idea > 1 else 0)
        pg.screenshot(path=out + 'eg_idea.png'); clean(pg, 'idea')
        if n_idea > 1:
            pg.click('#eiNext'); pg.wait_for_timeout(150); assert pg.evaluate("S.egIdea.i") == 1
        pg.click('#eiBack'); pg.wait_for_timeout(150)
        assert pg.evaluate('S.egIdea') is None and pg.locator('#egIdea').count() == 1

        # ---- a named mate: a move that lets the mate go is taken back with their answer; then the mate wins it
        pid = pg.evaluate('EG.peek.id'); par = pg.evaluate('EG.peek.par')
        pg.click('#egStart'); pg.wait_for_timeout(500)
        assert pg.evaluate('S.drill.id') == pid and pg.evaluate('S.drill.k.how') == 'mate' and f'Mate in {par}' in pg.inner_text('#dpanel')
        best = pg.evaluate(ENGINE_BEST)
        wrong = pg.evaluate(f"""(() => {{ const f = EG.fen(S.drill); return new Chess(f).moves({{verbose: true}}).map(m => m.from + m.to).filter(u => u !== '{best}' && !new Chess(f).move(uciObj(u)).san.includes('#')).pop(); }})()""")
        pg.evaluate(f"tryMove('{wrong[:2]}', '{wrong[2:4]}')"); pg.wait_for_timeout(300); idle(pg)
        msg = pg.evaluate('S.drill.msg'); print('a named mate let go:', msg)
        assert pg.evaluate('S.drill.slips') == 1 and pg.evaluate('S.drill.moves.length') == 0 and 'mate' in msg.lower() and not notation(msg)
        st = play(pg, ENGINE_BEST, 10); print("Boden's mate:", st)
        assert st[1] == 'won' and st[2] == par and st[4] == 2, st
        pg.screenshot(path=out + 'eg_pattern.png'); clean(pg, 'pattern')
        pg.evaluate("S.drill = S.egState = null; EG.pick = null; EG.peek = null; EG.render()"); pg.wait_for_timeout(200)

        # ---- a rook mate, won with the table's moves: stars, the record, points, and the engine on the board after
        xp0 = pg.evaluate('Level.xp()')
        pg.evaluate("EG.start('r-1')"); pg.wait_for_timeout(500)
        assert pg.evaluate('EGTB.t !== null') and pg.locator('#egside .dpanel').count() == 0, 'while it is played the page is the board and its panel'
        st = play(pg, 'EGTB.best(EG.fen(S.drill))')
        print('rook mate:', st)
        assert st[0] == 'done' and st[1] == 'won' and st[3] == 0 and st[4] == 3
        assert pg.evaluate("EG.rd().p['r-1'][0]") == 1 and pg.evaluate("EG.rd().p['r-1'][1]") == 1 and pg.evaluate('Level.xp()') > xp0
        assert pg.evaluate("EG.rd().p['r-1'][4]") == [100] and 'Worth' not in pg.inner_text('#dpanel .donebox'), 'a clean one is a whole win for the rating, and nothing says what it was worth'
        pg.wait_for_timeout(1200)
        assert pg.evaluate("EngineUI.host && EngineUI.host.board") == 'db' and pg.locator('#deng').count() == 1
        assert 'Mate in' in pg.inner_text('#dpanel')
        pg.screenshot(path=out + 'eg_mate.png'); clean(pg, 'mate')

        # ---- a slip: the move is taken back with the answer that punishes it; the second miss shows the arrow
        pg.evaluate("EG.start('q-1')"); pg.wait_for_timeout(500)
        fen = pg.evaluate('EG.fen(S.drill)')
        bad = pg.evaluate("(() => { const f = EG.fen(S.drill); for (const m of new Chess(f).moves({verbose: true})){ const u = m.from + m.to, r = EGTB.after(f, u); if (r && r.w !== 1) return u; } })()")
        pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(300)
        msg = pg.evaluate('S.drill.msg'); print('a slip:', msg)
        assert pg.evaluate('EG.fen(S.drill)') == fen and pg.evaluate('S.drill.slips') == 1 and not pg.evaluate('S.drill.hint')
        assert ('draw' in msg.lower() or 'win go' in msg) and not notation(msg)
        pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(300)
        assert pg.evaluate('S.drill.slips') == 1 and pg.evaluate('S.drill.hint') and "arrow" in pg.evaluate('S.drill.msg')
        pg.screenshot(path=out + 'eg_slip.png'); clean(pg, 'slip')
        st = play(pg, 'S.drill.hint || EGTB.best(EG.fen(S.drill))')
        assert st[1] == 'won' and st[3] == 1 and st[4] == 2, st
        assert pg.evaluate("EG.rd().p['q-1']")[:2] == [1, 0], 'a slip: played, not clean'
        gq = pg.evaluate("[EG.rd().p['q-1'][4], S.drill.grade, S.drill.costs, (document.querySelector('#dpanel .donebox .rworth') || {}).innerText || '']"); print('  what it was worth:', gq)
        assert len(gq[0]) == 1 and 0 < gq[0][0] <= 40 and gq[0][0] == round(gq[1]['g'] * 100) and len(gq[2]) == 1 and gq[2][0] > 1, ('the win let go, missed twice and the move shown: two fifths of a win at most', gq)
        assert gq[3] == f'Worth {gq[0][0]}% of a clean one for your rating', gq
        # the ending is over: stepped back to the move that slipped, what was said about it is said again over the box,
        # the move tried is a red arrow, and the engine's arrows step aside; a step on and it is gone
        pg.wait_for_timeout(600); pg.keyboard.press('Home'); pg.wait_for_timeout(300)
        back = pg.evaluate("[drillAt(S.drill).i, (document.querySelector('#pastwhy .pastsaid') || {}).innerText || '', document.querySelectorAll('#db .arr.r').length, document.querySelectorAll('#db svg g.eng > *').length]")
        print('the slip, stepped back to:', back); assert back[0] == 0 and ' '.join(re.sub('<[^>]+>', '', msg).split())[:30] in ' '.join(back[1].split()) and back[2] == 1 and back[3] == 0, back
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(300); assert pg.locator('#pastwhy .pastsaid').count() == 0 and pg.locator('#db .arr.r:not(.threat)').count() == 0
        pg.keyboard.press('End'); pg.wait_for_timeout(200)

        # ---- a hint in a game: first which piece, then the arrow (the position's line while it is followed, else the
        # table's move); won with it, it is played but not clean
        pg.evaluate("EG.start('r-2')"); pg.wait_for_timeout(500)
        assert pg.inner_text('#egHint') == 'Hint'
        pg.click('#egHint'); pg.wait_for_timeout(300)
        h = pg.evaluate("[S.drill.htext, S.drill.hinted, !!S.drill.hint, document.querySelector('#dpanel .eghtext').innerText]"); print('a hint in a game:', h)
        assert re.match(r'Move your (rook|king)\.', h[0]) and h[1:3] == [True, False] and h[3] == h[0], h
        pg.click('#egHint'); pg.wait_for_timeout(300)
        assert pg.evaluate("S.drill.hint === (S.drill.it.sol ? S.drill.it.sol[0] : EGTB.best(EG.fen(S.drill)))") and pg.locator('#egHint').count() == 0
        pg.screenshot(path=out + 'eg_hint.png'); clean(pg, 'a hint')
        st = play(pg, 'S.drill.hint || EGTB.best(EG.fen(S.drill))'); print('won with a hint:', st)
        assert st[1] == 'won' and st[3] == 0 and st[4] == 0 and pg.evaluate("EG.rd().p['r-2']")[:2] == [1, 0] and 'With a hint' in pg.inner_text('#dpanel .donebox'), st
        gh = pg.evaluate("[EG.rd().p['r-2'][4], S.drill.shown, Rating.ofEnding({slips: 0, costs: [], hinted: true}, true).g, Rating.ofEnding({slips: 0, costs: [], hinted: true, shown: true}, true).g, Rating.ofEnding({slips: 1, costs: [.5], mine: 8}, true).g, Rating.ofEnding({slips: 1, costs: [1.4], mine: 8}, true).g, Rating.ofEnding({slips: 0, costs: [], mine: 8}, false).g]")
        print('  with a hint, for the rating:', gh)
        assert gh[0] == [40] and gh[1] and gh[2] == .6 and gh[3] == .4, ('the piece named: three fifths; the move shown: two fifths', gh)
        assert .4 < gh[4] <= .75 and gh[5] < gh[4] and gh[6] == 0, ('a slower win costs less than the win let go, and an ending not won is a loss', gh)

        # ---- hold a king and pawn draw against the table's trickiest tries
        pg.evaluate("EG.start('kpd-1')"); pg.wait_for_timeout(500)
        assert 'Hold the draw' in pg.inner_text('#dpanel')
        st = play(pg, 'EGTB.best(EG.fen(S.drill))')
        print('king and pawn held:', st)
        assert st[1] == 'held' and st[3] == 0

        # ---- the engine's endings: a Lucena won, a Philidor held
        pg.evaluate("EG.start('luc-1')"); pg.wait_for_timeout(800)
        st = play(pg, ENGINE_BEST, 30); print('Lucena:', st)
        assert st[1] == 'won' and 'Queened' in pg.inner_text('#dpanel')
        # a move on the finished board plays on from there on the explore board, material counted as an ending
        u = pg.evaluate('legalFor()[0]'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(500)
        assert pg.evaluate('S.view') == 'explore' and pg.evaluate('S.ex.rel') is True
        pg.click('#exBack'); pg.wait_for_timeout(400)
        assert pg.evaluate('S.view') == 'endings' and pg.evaluate('S.drill.state') == 'done'
        pg.evaluate("EG.start('phi-1')"); pg.wait_for_timeout(800)
        st = play(pg, ENGINE_BEST, 14); print('Philidor:', st)
        assert st[1] == 'held'
        pg.screenshot(path=out + 'eg_held.png'); clean(pg, 'held')

        # ---- a lone king against two bishops: a bishop left to be taken is a slip
        pg.evaluate("EG.start('bb-1')"); pg.wait_for_timeout(500)
        drop = pg.evaluate("""(() => { const f = EG.fen(S.drill);
          for (const m of new Chess(f).moves({verbose: true})){ const c = new Chess(f); c.move(m); if (c.moves({verbose: true}).some(x => x.captured) && !c.in_stalemate()) return m.from + m.to; } })()""")
        if drop:
            pg.evaluate(f"tryMove('{drop[:2]}', '{drop[2:4]}')"); pg.wait_for_timeout(1500); idle(pg)
            print('a bishop dropped:', pg.evaluate('S.drill.msg'))
            assert pg.evaluate('S.drill.slips') == 1 and 'throws the win away' in pg.evaluate('S.drill.msg')

        # ---- one of the house player's own endings, won: whose game, and what happened in it
        mine = pg.evaluate("EGD.items.find(i => i.k === 'mine' && i.src.includes('gfrasti')).id")
        pg.evaluate(f"EG.start('{mine}')"); pg.wait_for_timeout(500)
        assert 'vs gfrasti' in pg.inner_text('#dpanel').lower() or 'VS GFRASTI' in pg.inner_text('#dpanel')
        pg.evaluate("tryMove('d4', 'e4')"); pg.wait_for_timeout(600)
        assert pg.evaluate('[S.drill.state, S.drill.res]') == ['done', 'won']
        assert 'In the game: the other rook gave check and the king took the rook that had the mate.' in pg.inner_text('#dpanel')
        pg.screenshot(path=out + 'eg_mine.png'); clean(pg, 'mine')

        # ---- the level: the house player's rating on the puzzle scale; Everything leaves out the kinds too easy for it,
        # every position offered is in the window or the nearest its kind has; Easier and Harder move it (a setting)
        pg.evaluate("S.drill = S.egState = null; EG.pick = null; EG.peek = null; EG.render()"); pg.wait_for_timeout(200)
        lv = pg.evaluate('EG.level()'); ks = pg.evaluate("[...new Set(EG.pool().map(i => i.k))]"); print('level', lv, 'kinds offered', ks)
        assert lv == 1510 and 'Positions near 1510' in pg.inner_text('.eglv')
        h2 = pg.evaluate(HEAD); print('header on Practise:', h2)
        assert h2['sw'] == h1['sw'] and h2['slack'] <= 16 and abs(h2['fill']) <= 2 and h2['bar'] >= 200, 'the switch stands where it stood on Learn, and the row is used to its end'
        assert pg.locator('.eghd .rstat').count() == 1 and not pg.locator('#egside .rcard').is_visible(), 'the ending rating is in the header, once'
        for w in (660, 800, 1000, 1920):       # down to the narrowest screen that isn't a phone, nothing spills or wraps
            pg.set_viewport_size({'width': w, 'height': 800}); pg.wait_for_timeout(250); hw = pg.evaluate(HEAD)
            assert hw['slack'] <= 16 and abs(hw['fill']) <= 2 and hw['row'] <= 52 and hw['bar'] >= 60 and hw['wide'] <= 0, (w, hw)
        pg.set_viewport_size({'width': 1280, 'height': 900}); pg.wait_for_timeout(250)
        assert 'q' not in ks and 'kp' not in ks and 'pzz' in ks and 'luc' in ks, ks
        assert pg.evaluate("(() => { const P = EG.pool(); return [...new Set(P.map(i => i.k))].every(k => P.some(i => i.k === k && EG.dist(i) === 0)); })()"), 'Everything: only kinds with positions at the level'
        pg.evaluate("Coach.hush && Coach.hush()")      # (a badge for the ending rating may be on the coach's bubble by now)
        for _ in range(3):
            pg.click('[data-eglv="-1"]'); pg.wait_for_timeout(150)
        ks = pg.evaluate("[...new Set(EG.pool().map(i => i.k))]")
        assert pg.evaluate('[SET.egl, EG.level()]') == [-3, 1060] and pg.locator('[data-eglv="-1"]').is_disabled() and 'kp' in ks and 'luc' not in ks, ks
        pg.click('[data-egk="all"]'); pg.wait_for_timeout(100)
        pg.evaluate("setSetting('egl', 0); EG.render()"); pg.wait_for_timeout(150)
        # a kind picked by hand keeps its positions, nearest the level first
        assert pg.evaluate("EG.pick = ['q']; EG.pool().length") == pg.evaluate("EGD.items.filter(i => i.k === 'q' && !i.whole).length")      # (a unit's whole line is its own: not in the tab's pool)
        pg.evaluate("EG.pick = null")

        # ---- a unit's endings to win: of its own kinds (king and pawn alone, no pawn endings of a real game), near the level
        pool = pg.evaluate("EG.pool('eg-kp').map(i => [i.k, i.r, !!i.whole])"); print('endings to win in the unit:', pool)
        assert len(pool) >= 3 and all(k in ('kp', 'opp') and not w for k, r, w in pool), pool

        # ---- a position from a real game: its solution played through, the game's own replies, solved
        pid = pg.evaluate("EG.pool().find(i => i.k === 'pzz' && EG.dist(i) === 0).id")
        pg.evaluate(f"EG.start('{pid}')"); pg.wait_for_timeout(500)
        assert 'Win it' in pg.inner_text('#dpanel') and pg.evaluate('S.drill.it.pz') == 1
        st = play(pg, 'S.drill.it.sol[S.drill.moves.length]', 12); print('a pawn ending from a real game:', st)
        assert st[1] == 'won' and st[3] == 0 and st[2] == pg.evaluate('S.drill.it.par') and pg.evaluate("S.drill.moves.join(' ') === S.drill.it.sol.join(' ')")
        assert pg.evaluate('S.drill.it.pt') in pg.inner_text('#dpanel'), 'what the position was about'
        pg.screenshot(path=out + 'eg_real.png'); clean(pg, 'real game')
        # the finished ending steps back and forward under its board, from where it started
        at = pg.evaluate("[drillAt(S.drill).i, drillAt(S.drill).n, S.drill.hist.length - 1]"); assert at[0] == at[1] == at[2] and pg.locator('#dctl .ctl').count() == 4, at
        pg.keyboard.press('Home'); pg.wait_for_timeout(300)
        assert pg.evaluate("[drillAt(S.drill).i, drillAt(S.drill).fen === S.drill.it.fen]") == [0, True]
        pg.click('#dctl [data-dv="999"]'); pg.wait_for_timeout(300); assert pg.evaluate("drillAt(S.drill).end")

        # ---- Show me how: the method's line, why each move is played, Play it; par; then Try it yourself
        pg.evaluate("EG.show('q-2')"); pg.wait_for_timeout(500)
        assert pg.evaluate('[S.drill.show, S.drill.guided, !!S.drill.hint]') == [True, True, True]
        why0 = pg.evaluate('EGD.why[S.drill.ex[0]]'); assert why0 and why0 in pg.inner_text('#dpanel'), why0
        pg.screenshot(path=out + 'eg_show.png'); clean(pg, 'show me how')
        for _ in range(40):
            if pg.evaluate('S.drill.state') == 'done': break
            idle(pg); pg.click('#egPlayIt'); pg.wait_for_timeout(560)
        idle(pg)
        assert pg.evaluate('S.drill.state') == 'done' and "That's par" in pg.inner_text('#dpanel') and pg.evaluate("S.drill.mine === EG.item('q-2').par")
        assert pg.evaluate("(EG.rd().p['q-2'] || [0])[0]") == 0, 'Show me how records nothing'
        pg.click('#egTry'); pg.wait_for_timeout(400)
        assert pg.evaluate('[S.drill.id, !!S.drill.show, S.drill.state]') == ['q-2', False, 'play']
        # with no line worked out, the engine's move each turn, and what the board shows it does
        pg.evaluate("EG.show('race-1')"); pg.wait_for_timeout(300); assert idle(pg) and pg.evaluate('!!S.drill.hint && S.drill.live')
        pg.click('#egPlayIt'); pg.wait_for_timeout(400); assert idle(pg) and pg.evaluate('S.drill.moves.length') == 2 and pg.evaluate('!!S.drill.hint')
        clean(pg, 'show me how, the engine')
        # the card before a game offers it too
        pg.evaluate("S.drill = S.egState = null; EG.peek = null; EG.render()"); pg.wait_for_timeout(200)
        assert pg.locator('#egShowTop').count() == 1

        # ---- every way back: a unit's ← Home (the player's own and the basics), the units either side, a unit game's
        # crumb, the tab's ← Endings
        for uid in ('eg-kp', 'eg-opp'):
            pg.evaluate(f"EG.openUnit('{uid}', 'home')"); pg.wait_for_timeout(300)
            pg.click('#egBack'); pg.wait_for_timeout(700)
            # back on the one Course page, at the endings (they are under the openings: no second page, no switch)
            assert pg.evaluate("[S.view, document.querySelectorAll('[data-cseg]').length]") == ['course', 0] and pg.locator('#egsec .path .urow').count() > 7, uid
            assert abs(pg.evaluate("document.getElementById('egsec').getBoundingClientRect().top")) < 60, (uid, 'the page opens at the endings')
        pg.evaluate("EG.openUnit('eg-rook')"); pg.wait_for_timeout(300)
        pg.click('[aria-label="Next unit"]'); pg.wait_for_timeout(300); nxt = pg.evaluate('S.egUnit'); assert nxt == 'eg-phi'
        pg.click('[aria-label="Previous unit"]'); pg.wait_for_timeout(300); assert pg.evaluate('S.egUnit') == 'eg-rook'
        pg.evaluate("EG.start('luc-1', {unit: 'eg-rook'})"); pg.wait_for_timeout(400)
        pg.click('.upbar [data-egunit]'); pg.wait_for_timeout(300)
        assert pg.evaluate('[S.view, S.egUnit, S.drill]') == ['egunit', 'eg-rook', None]
        pg.evaluate("EG.start('race-1')"); pg.wait_for_timeout(400)
        pg.click('#egHome'); pg.wait_for_timeout(300)
        assert pg.evaluate('[S.view, S.drill]') == ['endings', None]

        # ---- a player with a playbook of their own: the same eight units at their level, with nothing of the house
        # player's own games in them (the line under a title, a picture, a question)
        got = pg.evaluate("""(() => { const keep = [PERSONA, Prog.d.me]; PERSONA = 'ready'; Prog.d.me = {state: 'ready', P: {rating: 900, tc: 'blitz'}, src: {site: 'chess.com', user: 'someone'}};
          const r = [egOn(), EG.level(), EG.mineU().length, EG.kindsOn().some(k => k.id === 'mine'), EG.cur().lib === true];
          S.drill = S.egState = null; S.view = 'course'; render();
          r.push(document.querySelectorAll('#egsec .path .urow').length, !!document.querySelector('#egsec .egk'), !document.querySelector('.tabs [data-view="endings"]').hidden);
          EG.openUnit('eg-r'); r.push(S.view);
          const tries = U => U.along.flatMap(l => l.tries || []);
          const U = EG.unit('eg-r'); r.push(U.why.includes('You had'), U.slides.some(s => /Your game/.test(s.h)), tries(U).some(c => /Your game/.test(c.ask || '')), document.querySelector('.uhead .egwhy').innerText === U.why);
          [PERSONA, Prog.d.me] = keep; const H = EG.unit('eg-r'); r.push(H.why.includes('You had'), H.slides.filter(s => /Your game/.test(s.h)).length, tries(H).filter(c => /Your game/.test(c.ask || '')).length, tries(H).length - tries(U).length); return r; })()""")
        print('another player:', got)
        assert got == [True, 1250, 0, False, True, 8, False, True, 'egunit', False, False, False, True, True, 1, 1, 1], got
        pg.evaluate("S.view = 'endings'; render()"); pg.wait_for_timeout(300)

        # ---- the course: one page. The openings' path, and under it the endings: the units from the games, then the
        # basics. No switch between two courses, on any screen.
        pg.evaluate("S.drill = S.egState = null; S.coursePath = true"); pg.click('.tabs [data-view="course"]'); pg.wait_for_timeout(500)
        assert pg.locator('[data-cseg]').count() == 0 and pg.locator('#egsec').count() == 1, 'no Openings | Endings switch'
        nlib = pg.evaluate('EG.libU().length')
        order = pg.evaluate("(() => { const p = document.querySelector('#view > ol.path'), e = document.getElementById('egsec'); return !!(p && e && (p.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_FOLLOWING)); })()")
        assert order, 'the endings come after the openings'
        assert pg.locator('#egsec .path').count() == 1 and pg.locator('#egsec .path .urow').count() == nlib == 8 and pg.locator('#egsec .egk').count() == 0 and pg.url.endswith('#home')
        assert pg.inner_text('#egsec .eglib h3').lower() == 'endings'
        # eight endings, every one taught a step at a time: steps with a rule, a reason for every move of yours and a
        # practice of their own (at least two moves of yours); then the endings to win alone, the first the whole line
        walks = pg.evaluate("EG.units().map(U => [U.id, EG.walk(U), U.along.length, U.along.every(l => l.step && l.rule && l.prac && l.prac.asks.length >= 2 && l.prac.say.length === l.prac.asks.length && l.say.length === Math.ceil(l.moves.length / 2)), EG.finalName(U, EG.whole(U)), EG.steps(U).map(s => s.key).join()])")
        print('the course:', walks)
        assert [w[0] for w in walks] == ['eg-q', 'eg-r', 'eg-kp', 'eg-opp', 'eg-rook', 'eg-phi', 'eg-2b', 'eg-bnm'] and all(w[1] and w[2] >= 2 and w[3] and w[5] == 'along,prac' for w in walks), walks
        assert [w[4] for w in walks] == ['The whole mate, alone', 'The whole mate, alone', 'The whole win, alone', 'The whole draw, alone', 'The whole win, alone', 'The whole draw, alone', 'The whole mate, alone', 'The whole mate, alone']
        # the course's generated rook endings start with nothing to take (a Lucena whose rook could take the other rook was sent back)
        caps = pg.evaluate("EGD.items.filter(i => ['luc', 'cut', 'phi', 'kpd', 'rpk'].includes(i.k)).filter(i => new Chess(i.fen).moves({verbose: true}).some(m => m.captured)).map(i => i.id)")
        assert caps == [], caps
        # after the course the tab is the library: the endings are under it too, and one or two of them are among the
        # picks, chosen by what got away (a unit from the games first; then where the tries slipped)
        lib = pg.evaluate("""(() => { const keep = JSON.stringify(Prog.d.course || null), keepEnd = JSON.stringify(Prog.d.end || null);
          Prog.d.course = Object.assign({u: {}, seen: {}}, Prog.d.course || {}, {grad: Date.now() - 864e5}); S.coursePath = false; S.deep = null; S.view = 'course'; render();
          const cards = [...document.querySelectorAll('.libpicks .dcard button')], eg = cards.filter(b => b.dataset.egunit).map(b => [b.dataset.egunit, b.querySelector('.dmeta').innerText.trim(), b.querySelector('.chip').innerText]);
          const r = {head: document.querySelector('.libpicks .kicker').innerText, deep: cards.filter(b => b.dataset.deep).length, eg, sec: !!document.getElementById('egsec'), seg: document.querySelectorAll('[data-cseg]').length, first: EG.picks(2).map(o => o.U.id)};
          // slips in the two bishops' mate: that unit moves up among the picks, with the reason
          const d = Prog.d.end = Prog.d.end || {p: {}, u: {}, n: [0, 0]}; d.p = d.p || {}; for (const it of EGD.items.filter(x => EG.unit('eg-2b').kinds.includes(x.k)).slice(0, 4)) d.p[it.id] = [2, 0, Date.now(), 0];
          r.after = EG.picks(2).map(o => [o.U.id, o.why]);
          Prog.d.course = JSON.parse(keep); Prog.d.end = JSON.parse(keepEnd); if (!Prog.d.course) delete Prog.d.course; if (!Prog.d.end) delete Prog.d.end; S.coursePath = true; render(); return r; })()""")
        print('the library:', lib)
        assert lib['head'].lower() == 'also for you' and lib['sec'] and lib['seg'] == 0 and 1 <= len(lib['eg']) <= 2 and all(c[2] == 'Endings' for c in lib['eg']), lib
        assert [c[0] for c in lib['eg']] == lib['first'] and all(pg.evaluate(f"!!EG.unit('{u}').mine") for u in lib['first']) and all(c[1] == 'From your games' for c in lib['eg']), ('the house player: the endings their own games came down to first', lib)
        assert any(u == 'eg-2b' and 'had a slip' in why for u, why in lib['after']), ('a unit whose endings slipped is picked, and says so', lib['after'])
        pg.screenshot(path=out + 'eg_course.png', full_page=True); clean(pg, 'course')
        pg.click('[data-egunit="eg-r"]'); pg.wait_for_timeout(400)
        assert pg.evaluate('S.view') == 'egunit' and pg.evaluate("EG.steps(EG.unit('eg-r')).map(s => s.done)") == [False, False]
        for _ in range(12):
            if pg.locator('#iNext').is_disabled(): break
            pg.click('#iNext'); pg.wait_for_timeout(120)
        assert pg.evaluate("!!EG.rd().u['eg-r'].l") and pg.evaluate("EG.steps(EG.unit('eg-r')).map(s => s.done)") == [False, False], 'the pictures are seen (their points), and they are not a step'
        pg.screenshot(path=out + 'eg_unit.png', full_page=True); clean(pg, 'unit')
        # ---- a mate taught a step at a time: the unit lists its steps by name; a step is its line to play along (its
        # name, its rule, a reason written for every move, the squares their king can reach drawn on the board and
        # counted), and then the same step played alone with no arrow: a slip is answered and taken back, the second one
        # on a move shows the arrow; a move as good as the step's is no slip, and the step's own is played in its place;
        # a hint (which piece, then the arrow) keeps the step from counting; played without one, the step is done. The
        # engine stays off between a step's line and its practice.
        U = pg.evaluate("""(() => { const U = EG.unit('eg-r'), rows = [...document.querySelectorAll('[data-egalong]')].map(b => b.querySelector('b').innerText);
          return {walk: EG.walk(U), n: U.along.length, rows, title: document.querySelector('[data-skey="eg-r:along"] h3').innerText, cta: document.getElementById('uGo').innerText, turns: document.querySelectorAll('[data-egprac]').length,
            lines: U.along.map(l => [l.name, l.moves.length, l.say.length, l.prac.asks.length, !!l.step]), plain: U.along.every(l => l.say.every(t => !/\\b[KQRBN]?[a-h][1-8]\\b|[+#]/.test(t.replace(/f[27]/g, ''))))}; })()""")
        print('the rook mate, step by step:', U)
        assert U['walk'] and U['n'] == 3 and U['rows'] == ['1. The box', '2. Rook and king take turns', '3. Mate on the edge'] and 'Step by step' in U['title'] and U['cta'] == 'Step 1: the box' and U['turns'] == 3, U
        assert all(n and say == (n + 1) // 2 for _, n, say, _, _ in U['lines']) and all(a >= 2 and st for _, _, _, a, st in U['lines']) and U['plain'], ('a reason for every move, a practice after every step, no notation', U)
        for k in range(3):
            pg.click(f'[data-egalong="{k}"]'); pg.wait_for_timeout(500)
            assert pg.evaluate('S.drill.guided') and pg.evaluate('S.drill.hint')
            if k == 0:
                u = pg.evaluate('S.drill.hint'); wrong = pg.evaluate(f"legalFor().find(x => x !== '{u}')")
                pg.evaluate(f"tryMove('{wrong[:2]}', '{wrong[2:4]}')"); pg.wait_for_timeout(200)
                assert pg.evaluate('S.drill.moves.length') == 0 and 'green arrow' in pg.evaluate('S.drill.msg'), 'Play along: only the arrow\'s move goes'
                pg.wait_for_timeout(800)
            L = pg.evaluate("""(() => { const p = document.getElementById('dpanel'), D = S.drill, t = s => (p.querySelector(s) || {}).innerText || '';
              return {kick: t('.kicker'), h: t('h3'), rule: t('.grule'), why: t('.gwhy'), say: D.L.say[0], n: +t('.gcage b'), drawn: document.querySelectorAll('#db .cagesq').length, cg: D.L.cg[0], name: D.L.name, r: D.L.rule}; })()""")
            print('  step', k + 1, L)
            assert L['kick'].lower() == f'step {k + 1} of 3' and L['h'] == L['name'] and L['rule'].endswith(L['r']) and L['why'] == L['say'], ('the step\'s name, its rule and the move\'s own reason', L)
            assert L['n'] == L['drawn'] == L['cg'] > 0, ('the cage is drawn, counted, and the build\'s', L)
            if k == 0: pg.screenshot(path=out + 'eg_along.png'); clean(pg, 'along')
            st = play(pg, 'S.drill.hint', 60)
            assert st[1] == 'along' and not pg.evaluate(f"!!(EG.rd().u['eg-r'].a || {{}})[EG.unit('eg-r').along[{k}].id]"), 'a step does not count when it is watched'
            now = pg.evaluate("[document.querySelector('#dpanel .donebox h4').innerText, !!document.getElementById('egPrac'), drillOver(S.drill), !!(EngineUI.host && EngineUI.host.board === 'db'), document.querySelectorAll('#db .cagesq').length, EG.unitNext(EG.unit('eg-r')).cta]")
            # (a step that is over is stepped through like any line; the engine comes on by itself only at the last one)
            assert now[:5] == ['Now you', True, True, k == 2, 0] and now[5].startswith('Your turn: '), ('the line is over: the step alone next, and the engine only where the unit\'s line ends', now)
            assert pg.evaluate("[stepQuiet(S.drill), document.getElementById('deval').hidden, !!document.getElementById('deng'), document.querySelectorAll('#dctl [data-dv]').length]") == [k < 2, k < 2, k == 2, 4]
            pg.click('#egPrac'); pg.wait_for_timeout(400)
            n = pg.evaluate('S.drill.P.asks.length')
            assert pg.evaluate("[S.drill.prac, S.drill.guided, S.drill.hint, document.querySelectorAll('#db .cagesq').length]") == [True, None, None, 0] and n >= 2, 'alone: no arrow, and the cage only when asked for'
            assert pg.evaluate("document.querySelector('#dpanel .kicker').innerText").lower() == f'step {k + 1} of 3 · your turn'
            if k == 0:
                # a slip: what it runs into, taken back; the second one on the move shows the arrow, and the step played with
                # it doesn't count
                bad = pg.evaluate("(() => { const a = S.drill.P.asks[0], k = u => ({draw: 0, stale: 1, out: 2, slower: 3})[a[u][1]]; return Object.keys(a).filter(u => k(u) !== undefined).sort((x, y) => k(x) - k(y))[0]; })()")
                pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(250)
                w = pg.evaluate("[S.drill.moves.length, S.drill.slips, !!S.drill.hint, document.querySelector('#dpanel .gwarn').innerText]"); print('  a slip alone:', w)
                assert w[:3] == [0, 1, False] and len(w[3]) > 8 and not notation(w[3]), w
                pg.screenshot(path=out + 'eg_step_wrong.png'); clean(pg, 'a slip alone')
                pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(250)
                assert pg.evaluate("[S.drill.slips, S.drill.hint === S.drill.line[0], S.drill.hinted]") == [1, True, True], 'the second miss shows the arrow'
                play(pg, 'S.drill.line[S.drill.moves.length]', 20)
                d = pg.evaluate(f"[document.querySelector('#dpanel .donebox h4').innerText, !!(EG.rd().u['eg-r'].a || {{}})['eg-r-s1'], !!document.getElementById('egPracAgain')]")
                assert d == ['Played with a hint', False, True], ('with the arrow shown it doesn\'t count', d)
                pg.click('#egPracAgain'); pg.wait_for_timeout(400)
                # a move as good as the step's: no slip, and the step's own is played in its place
                less = pg.evaluate("(() => { const a = S.drill.P.asks[0]; return Object.keys(a).find(u => a[u][1] === 'less'); })()")
                pg.evaluate(f"tryMove('{less[:2]}', '{less[2:4]}')"); pg.wait_for_timeout(300)
                w = pg.evaluate("[S.drill.slips, S.drill.moves[0] === S.drill.line[0], S.drill.msg, document.querySelector('#dpanel .gnote').innerText]"); print('  as good:', w)
                assert w[0] == 0 and w[1] and w[2].startswith('That works too.') and w[3] == w[2], w
                idle(pg)
            if k == 1:
                # a hint: which piece and the step's rule; a second one is the arrow. Played with it, the step doesn't count.
                pg.click('#egHint'); pg.wait_for_timeout(200)
                h = pg.evaluate("[S.drill.htext, S.drill.hinted, !!S.drill.hint, document.getElementById('egHint').innerText, document.querySelector('#dpanel .eghtext').innerText]"); print('  a hint:', h)
                assert h[0].startswith('Move your ') and pg.evaluate('S.drill.L.rule') in h[0] and h[1:4] == [True, False, 'Show the move'] and h[4] == h[0], h
                pg.click('#egHint'); pg.wait_for_timeout(200)
                assert pg.evaluate("[S.drill.hint === S.drill.line[S.drill.moves.length], !document.getElementById('egHint')]") == [True, True]
                pg.screenshot(path=out + 'eg_step_hint.png'); clean(pg, 'a hint')
                play(pg, 'S.drill.line[S.drill.moves.length]', 20)
                assert pg.evaluate("[document.querySelector('#dpanel .donebox h4').innerText, !!(EG.rd().u['eg-r'].a || {})['eg-r-s2']]") == ['Played with a hint', False]
                pg.click('#egPracAgain'); pg.wait_for_timeout(400)
            st = play(pg, 'S.drill.line[S.drill.moves.length]', 20)
            d = pg.evaluate(f"[document.querySelector('#dpanel .donebox h4').innerText, !!(EG.rd().u['eg-r'].a || {{}})[EG.unit('eg-r').along[{k}].id], (document.getElementById('egUnitNext') || {{}}).innerText, S.drill.mine]")
            print('   done:', d)
            assert d[0] == 'Step done' and d[1] and d[2] == ('Step 2: rook and king take turns', 'Step 3: mate on the edge', 'The whole mate, alone')[k] and d[3] == n, d
            if k == 0: pg.screenshot(path=out + 'eg_step_done.png'); clean(pg, 'a step done')
            if k == 0:
                # the step is over in the middle of its unit and it is your move: no engine, your pieces stay put, and their
                # king goes where it could have gone instead of its last move, on the board with the engine
                alt = pg.evaluate("stepInstead(S.drill)"); last = pg.evaluate("drillSeq(S.drill).us[drillAt(S.drill).i - 1]")
                assert alt and pg.evaluate('legalFor()') == [a[0] for a in alt] and all(a[0][:2] == last[2:4] and a[1][:2] == last[:2] and a[1] != last for a in alt), (last, alt)
                assert pg.evaluate("[stepQuiet(S.drill), EngineUI.host, fenArr(drillAt(S.drill).fen.split(' ')[0]).filter(x => pickable(x)).length]") == [True, None, 1]
                a = alt[0]; pg.evaluate(f"tryMove('{a[0][:2]}', '{a[0][2:4]}')"); pg.wait_for_timeout(600)
                ex = pg.evaluate("[S.view, S.ex.moves, document.getElementById('exBack').innerText.split('\\n')[0], !!EngineUI.host]"); print('   their king instead:', last, '->', ex)
                assert ex == ['explore', [a[1]], 'Back to the step', True], ex
                pg.click('#exBack'); pg.wait_for_timeout(400)
                assert pg.evaluate("[S.view, S.drill.prac, S.drill.state]") == ['endings', True, 'done']
            if k == 2:
                e = pg.evaluate("[stepQuiet(S.drill), EngineUI.host && EngineUI.host.board, !!document.getElementById('deng'), document.getElementById('deval').hidden]")
                assert e == [False, 'db', True, False], ('the last step done: the engine is on', e)
            pg.evaluate("EG.openUnit('eg-r')"); pg.wait_for_timeout(300)
        # the rook mate won from the tab earlier counts here too (each position won alone, wherever it was played); a
        # player new to the unit's endings from here on
        n0 = pg.evaluate("EG.steps(EG.unit('eg-r'))[1].n"); print('rook mates already won alone:', n0)
        assert pg.evaluate("EG.steps(EG.unit('eg-r'))[0].done") and n0 >= 1, n0
        pg.evaluate("(() => { const U = EG.unit('eg-r'), p = EG.rd().p; for (const it of EGD.items) if (U.kinds.includes(it.k) || it.whole === U.id) delete p[it.id]; Prog.save(); EG.openUnit('eg-r'); })()"); pg.wait_for_timeout(300)
        assert pg.evaluate("EG.steps(EG.unit('eg-r'))[1].n") == 0
        # the endings to win alone: the whole mate from its start with no arrow, then rook mates new to you, near the level
        assert pg.inner_text('#uGo') == 'The whole mate, alone' and pg.locator('[data-skey="eg-r:prac"] .wonrow').count() == 3
        pg.click('#uGo'); pg.wait_for_timeout(500)
        assert pg.evaluate("[S.drill.id, !!S.drill.guided, S.drill.hint, S.drill.unit]") == ['eg-r-whole', False, None, 'eg-r'], 'alone: no arrow'
        st = play(pg, 'EGTB.best(EG.fen(S.drill))'); print('the whole mate, alone:', st)
        assert st[1] == 'won' and st[3] == 0 and pg.evaluate("EG.steps(EG.unit('eg-r'))[1].n") == 1
        assert pg.inner_text('#egUnitNext') == 'Win the next one · 1 of 3'
        pg.screenshot(path=out + 'eg_whole_alone.png'); clean(pg, 'the whole mate alone')
        # Show me how on it plays the line the steps taught, with the reasons written for them
        pg.evaluate("EG.show('eg-r-whole', {unit: 'eg-r'})"); pg.wait_for_timeout(500); idle(pg)
        assert pg.inner_text('#dpanel .gwhy') == pg.evaluate("S.drill.it.say[0]")
        pg.evaluate("EG.openUnit('eg-r')"); pg.wait_for_timeout(300)
        for g in range(2):
            pg.click('#uGo'); pg.wait_for_timeout(500)
            it = pg.evaluate("[S.drill.id, S.drill.it.k, EG.dist(S.drill.it)]"); assert it[1] == 'r' and it[0] != 'eg-r-whole', it
            st = play(pg, 'EGTB.best(EG.fen(S.drill))'); assert st[1] == 'won' and st[3] == 0, st
            pg.evaluate("EG.openUnit('eg-r')"); pg.wait_for_timeout(300)
        assert pg.evaluate("EG.steps(EG.unit('eg-r'))[1].done && EG.passed(EG.unit('eg-r'))"), 'the whole mate and two more, won alone: passed'
        assert pg.evaluate('setTab(S.view) || document.querySelector(\'.tabs [aria-selected="true"]\').dataset.view') == 'course', 'a course game stays under Course'
        assert 'Passed' in pg.inner_text('.uhead')
        pg.screenshot(path=out + 'eg_unit_passed.png', full_page=True)

        # ---- a draw to hold, a step at a time: you play the lone king; a step's line, the step alone (where every other
        # move loses; and in the Philidor position a move that also holds is no slip), and the whole draw alone
        pg.evaluate("EG.openUnit('eg-opp')"); pg.wait_for_timeout(400)
        assert 'Unit 4 of 8' in pg.inner_text('.crumbs') and 'The basics' not in pg.inner_text('.crumbs') and pg.evaluate("EG.unit('eg-opp').slides.length") >= 5
        pg.screenshot(path=out + 'eg_lib_unit.png', full_page=True); clean(pg, 'library unit')
        pg.click('[data-egalong="2"]'); pg.wait_for_timeout(500)
        assert pg.evaluate("[S.drill.me, S.drill.L.goal, S.drill.cage]") == ['b', 'hold', False] and 'STEP 3 OF 3' in pg.inner_text('#dpanel').upper() and pg.locator('#dpanel .gcage').count() == 0
        st = play(pg, 'S.drill.hint', 10); print('the last row, played along:', st)
        assert st[1] == 'along' and pg.evaluate("new Chess(EG.fen(S.drill)).in_stalemate()") and 'Now you' in pg.inner_text('#dpanel')
        pg.click('#egPrac'); pg.wait_for_timeout(400)
        t = pg.evaluate("[S.drill.me, S.drill.P.asks.length, S.drill.P.asks.every(a => Object.values(a).every(r => r[1] === 'lose'))]"); assert t == ['b', 3, True], t
        play(pg, 'S.drill.line[S.drill.moves.length]', 10)
        assert pg.evaluate("[S.drill.res, new Chess(EG.fen(S.drill)).in_stalemate(), !!EG.rd().u['eg-opp'].a['eg-opp-s3']]") == ['done', True, True]
        # the Philidor position alone: a rook move that also holds is no slip, and the step's own is played in its place
        pg.evaluate("EG.practice('eg-phi', 1)"); pg.wait_for_timeout(400)
        less = pg.evaluate("""(async () => { const D = S.drill, j = D.P.asks.findIndex(a => Object.values(a).some(r => r[1] === 'less'));
          for (let i = 0; i < 2 * j; i += 2){ tryMove(D.line[i].slice(0, 2), D.line[i].slice(2, 4)); await new Promise(r => setTimeout(r, 700)); }
          const a = D.P.asks[j], u = Object.keys(a).find(m => a[m][1] === 'less'); tryMove(u.slice(0, 2), u.slice(2, 4));
          return [u, D.msg, D.slips, D.moves[2 * j], D.line[2 * j], j]; })()"""); print('a move that also holds:', less)
        assert less[1].startswith('That works too.') and less[2] == 0 and less[3] == less[4] != less[0]
        pg.evaluate("EG.start('eg-kp-whole', {unit: 'eg-kp'})"); pg.wait_for_timeout(500)
        assert 'Queen the pawn' in pg.inner_text('#dpanel')
        st = play(pg, 'EGTB.best(EG.fen(S.drill))', 20); print('king and pawn, the whole win alone:', st)
        assert st[1] == 'won' and st[3] == 0 and pg.evaluate("/q/i.test(EG.fen(S.drill).split(' ')[0])")
        pg.evaluate("EG.start('eg-opp-whole', {unit: 'eg-opp'})"); pg.wait_for_timeout(500)
        assert 'Hold the draw' in pg.inner_text('#dpanel') and pg.evaluate("S.drill.me") == 'b'
        st = play(pg, 'EGTB.best(EG.fen(S.drill))', 20); print('king and pawn, the whole draw alone:', st)
        assert st[1] == 'held' and st[3] == 0
        # a checkpoint passed in a unit the course no longer has keeps its points
        xp = pg.evaluate("(() => { const d = {end: {p: {}, u: {'eg-knm': {l: 1, a: {'eg-knm-a1': 1}, q: [5, 5, 9]}}}}, e = {end: {p: {}, u: {'eg-knm': {l: 1, a: {'eg-knm-a1': 1}, q: [1, 5, 9]}}}}; return [EG.xp(d) - EG.xp(e), XP.pass, !!EG.unit('eg-knm'), EGD.gone['eg-knm']]; })()")
        assert xp[0] == xp[1] and not xp[2] and xp[3] == 5, xp

        # ---- bishop and knight, taught as a method. Their king defends the longest at every move (the build stops on a
        # move that doesn't), and the page says what every move is: the rule your move follows as its headline, why
        # their king went where it went, the squares a move is about ringed on the board, and the squares their king
        # can step to drawn and counted. One step is a side line: what else their king can do at that point.
        bn = pg.evaluate("""(() => { const U = EG.unit('eg-bnm'), W = EG.whole(U);
          return [U.along.map(l => [l.id.split('-').pop(), !!l.side, l.moves.length, l.tag.length, l.opp.length, l.show.length, l.ns.length, l.prac.say.join(' '), l.say.join(' ')]), W.id, W.sol.length, W.par, W.ns.length]; })()""")
        print('bishop and knight:', [x[:7] for x in bn[0]], bn[1:])
        assert [x[0] for x in bn[0]] == ['w1', 'p1', 'c1', 'r1', 'r2', 't1', 'w2', 'm1'] and [x[1] for x in bn[0]] == [False] * 5 + [True, False, False]
        for sid, side, n, tag, opp, show, ns, alone, watched in bn[0]:
            mine = (n + 1) // 2
            assert tag == show == mine and opp == n // 2 and ns == mine + 1 and mine >= 4, (sid, n, tag, opp, show, ns)
            assert 'ringed' not in alone and 'arrow' not in alone, ('a step played alone names no picture', sid, alone)
        assert any('ringed' in x[8] for x in bn[0]) and bn[1:] == ['eg-bnm-whole3', 61, 31, 32], bn[1:]
        pg.evaluate("EG.along('eg-bnm', 0)"); pg.wait_for_timeout(500)
        w0 = pg.evaluate("[S.drill.near, document.querySelector('#dpanel .gmove').innerText, document.querySelectorAll('#db .cagesq').length, S.drill.L.ns[0], document.querySelector('#dpanel .gcage').innerText, document.querySelectorAll('#dpanel .gopp').length]")
        print('  the first move:', w0)
        assert w0[0] is True and w0[1].startswith('King first') and w0[2] == w0[3] == 8 and 'step to' in w0[4] and w0[5] == 0, w0
        seen = []
        for k in range(1, 5):
            u = pg.evaluate('S.drill.hint'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(200); assert idle(pg); pg.wait_for_timeout(250)
            seen.append(pg.evaluate("""[document.querySelector('#dpanel .gmove').innerText.split(':')[0].trim(), document.querySelector('#dpanel .gopp').innerText, document.querySelectorAll('#db .cagesq').length, +document.querySelector('#dpanel .gcage b').innerText,
              document.querySelectorAll('#db .ring').length, ((S.drill.L.show[S.drill.mine] || {}).circles || []).length, EGC.next(EG.fen(S.drill), 'w').length]"""))
        print('  then:', seen)
        assert [x[0] for x in seen] == ['Knight beside it', 'King first', 'The wall', 'The wall'], seen
        assert all('THEIR KING' in x[1].upper() and len(x[1]) > 25 and x[2] == x[3] == x[6] and x[4] == x[5] for x in seen), seen      # (the squares drawn are their king's now; ns, their count after each move of yours, is held to the page by cage_check.mjs)
        assert 'meet you' in seen[0][1] and seen[0][4] == 2 and seen[3][4] == 4, seen
        pg.screenshot(path=out + 'eg_bn_step.png'); clean(pg, 'bishop and knight, a step watched')
        st = play(pg, 'S.drill.hint', 10); assert st[1] == 'along' and 'Now you' in pg.inner_text('#dpanel'), st
        # alone: nothing is drawn; after a move its rule and its reason, then why their king went where it went; a slip
        # names the rule the move should have followed, a hint the rule and the piece
        pg.evaluate("EG.practice('eg-bnm', 2)"); pg.wait_for_timeout(500)
        u = pg.evaluate('S.drill.line[0]'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(200); assert idle(pg); pg.wait_for_timeout(250)
        a1 = pg.evaluate("[document.querySelector('#dpanel .gok').innerText, document.querySelector('#dpanel .gopp').innerText, document.querySelectorAll('#db .ring, #db .cagesq').length, S.drill.slips]"); print('  alone, a move:', a1)
        assert 'KNIGHT OVER' in a1[0].upper() and 'arrow' not in a1[0] and 'dark corner' in a1[1] and 'five moves sooner' in a1[1] and a1[2:] == [0, 0], a1
        pg.evaluate("tryMove('f6', 'g6')"); pg.wait_for_timeout(300)
        a2 = pg.evaluate("[S.drill.slips, S.drill.msg, S.drill.moves.length]"); print('  alone, a slip:', a2)
        assert a2[0] == 1 and a2[1].endswith('The rule here: check.') and a2[2] == 2, a2
        pg.click('#egHint'); pg.wait_for_timeout(200)
        a3 = pg.evaluate("[S.drill.htext, S.drill.hinted, !!S.drill.hint]"); print('  alone, a hint:', a3)
        assert a3[0].startswith('Check: move your knight.') and a3[1:] == [True, False], a3
        pg.click('#egCage'); pg.wait_for_timeout(200)
        assert pg.evaluate("[document.querySelectorAll('#db .cagesq').length, document.getElementById('egCage').innerText]") == [1, 'Their king can step to 1']
        pg.click('#egCage'); clean(pg, 'bishop and knight, alone')
        # the side line starts from its own position, is played alone like the others and counts as a step
        pg.evaluate("EG.practice('eg-bnm', 5)"); pg.wait_for_timeout(500)
        assert pg.evaluate("[EG.fen(S.drill).split(' ')[0], S.drill.P.asks.length]") == ['4k3/5N1B/5K2/8/8/8/8/8', 6]
        st = play(pg, 'S.drill.line[S.drill.moves.length]', 10); print('  the side line alone:', st)
        assert st[1] == 'done' and st[3] == 0 and pg.evaluate("[!!EG.rd().u['eg-bnm'].a['eg-bnm-t1'], EG.fen(S.drill).split(' ')[0]]") == [True, '2k5/3N1B2/3K4/8/8/8/8/8']
        # the whole line alone, its own moves: won in its 31, and their king answers as the line has it
        pg.evaluate("EG.start(EG.whole(EG.unit('eg-bnm')).id, {unit: 'eg-bnm'})"); pg.wait_for_timeout(500)
        st = play(pg, 'S.drill.it.sol[S.drill.moves.length]', 40); print('  the whole mate alone:', st)
        assert st[1:4] == ['won', 31, 0] and pg.evaluate("S.drill.moves.join(' ') === S.drill.it.sol.join(' ')"), st
        # Show me how of it: the same notes as the steps
        pg.evaluate("EG.show(EG.whole(EG.unit('eg-bnm')).id, {unit: 'eg-bnm'})"); pg.wait_for_timeout(500)
        pg.click('#egPlayIt'); pg.wait_for_timeout(300); assert idle(pg); pg.wait_for_timeout(300)
        sh = pg.evaluate("[document.querySelector('#dpanel .gmove').innerText.split(':')[0].trim(), !!document.querySelector('#dpanel .gopp'), document.querySelectorAll('#db .ring').length, document.querySelectorAll('#db .cagesq').length]")
        assert sh == ['Knight beside it', True, 2, 4], sh
        # the unit was written again: a player who had done the steps and the whole line it had keeps it passed
        was = pg.evaluate("""(() => { const U = EG.unit('eg-bnm'), a = {}; U.was.a.forEach(id => a[id] = 1); const other = EGD.items.find(it => it.k === 'bn' && !it.whole).id;
          const e = {p: {[U.was.w]: [1, 1, 1, 3], [other]: [1, 1, 1, 3]}, u: {'eg-bnm': {a}}}, f = JSON.parse(JSON.stringify(e)); delete f.u['eg-bnm'].a[U.was.a[0]];
          return [EG.passed(U, e), EG.passed(U, f), EG.steps(U, e).map(s => s.n + '/' + s.of).join(' '), U.was.a.length, U.was.w]; })()""")
        assert was == [True, False, '8/8 2/2', 6, 'eg-bnm-whole2'], was

        # ---- the deep links come back to the same place
        for h, view in (('#egcourse', 'course'), ('#egunit.eg-kp', 'egunit'), ('#endings', 'endings')):
            pg.goto(APP + h); pg.reload(); pg.wait_for_timeout(900)
            assert pg.evaluate('S.view') == view, (h, pg.evaluate('S.view'))
        assert pg.evaluate('S.egUnit') == 'eg-kp' or h != '#egunit.eg-kp'

        # ---- two copies of the record: every position's best, every unit's steps
        got = pg.evaluate("""(() => { const a = {end: {p: {'r-1': [2, 1, 5, 2]}, u: {'eg-r': {l: 9, q: [3, 5, 8]}}, n: [2, 1]}}, b = {end: {p: {'r-1': [1, 1, 7, 3], 'q-1': [1, 0, 6, 0]}, u: {'eg-r': {l: 4, a: {'eg-r-a1': 3}, q: [4, 5, 9]}}, n: [1, 1]}};
          const o = mergeProg(a, b); return [o.end.p['r-1'], o.end.p['q-1'], o.end.u['eg-r'].l, o.end.u['eg-r'].a, o.end.u['eg-r'].q, o.end.n]; })()""")
        assert got == [[2, 1, 7, 3], [1, 0, 6, 0], 4, {'eg-r-a1': 3}, [4, 5, 9], [2, 1]], got

        # ---- a phone, in the dark: nothing scrolls sideways
        ph = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, color_scheme='dark'); q = ph.new_page(); hook(q, 'phone')
        for h, shot in (('#endings', 'eg_phone_home'), ('#egcourse', 'eg_phone_course'), ('#egunit.eg-rook', 'eg_phone_unit')):
            q.goto(APP + h); q.reload(); q.wait_for_timeout(900)
            if h == '#endings':
                assert q.evaluate('document.documentElement.scrollWidth') <= 390 and q.evaluate('EG.tab()') == 'learn'
                q.screenshot(path=out + 'eg_phone_learn.png', full_page=True)
                q.click('[data-egtab="egprac"]'); q.wait_for_timeout(300)
                q.click('details.egg[data-eggrp="Mating patterns"] summary'); q.wait_for_timeout(200)
            assert q.evaluate('document.documentElement.scrollWidth') <= 390, h
            q.screenshot(path=out + shot + '.png', full_page=True)
        q.evaluate("EG.start('race-1')"); q.wait_for_timeout(600)
        assert q.evaluate('document.documentElement.scrollWidth') <= 390
        q.screenshot(path=out + 'eg_phone_game.png', full_page=True)
        ph.close()

        # ---- a new visitor on the website: no Endings tab, and the address of one goes elsewhere
        web = Site(docs=True); WEB = web.start()
        try:
            n2 = launch(p, house=False).new_context(viewport={'width': 1280, 'height': 900}).new_page(); hook(n2, 'new')
            n2.goto(WEB + '#endings'); n2.wait_for_timeout(1500)
            assert n2.evaluate('PERSONA') == 'new' and not n2.locator('.tabs [data-view="endings"]').is_visible() and n2.evaluate('S.view') != 'endings'
        finally:
            web.stop()
finally:
    site.stop()

errs = [e for e in errors if 'ERR_TUNNEL' not in e]
print('ERRORS:', errs)
assert not errs
print('endings checks passed')
