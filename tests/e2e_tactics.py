"""Tactics in your openings, and a Train session that has to be looked at.

The tactics (app/tactics.js, pipeline/tactics.py): what the build put on the books (every line legal on the page's own
board, a shot the player's to play and a trap the other side's, the gift a bishop on the h-pawn with check), the page
behind Train's switch with its counts, a set from its first position to its result (a miss, the move shown, a move as
good, the explanation, the engine once a position is over), what is kept and what comes back first, the blitz (no
lead-in, the clock from the first move, three strikes, the best kept), the gift's page, a drill of one answer of the
king and "does it work here?", the tactics at a spot of an opening's tree, what a switched-off opening takes with it,
two copies merged, the points and the badges, a phone.

Train (app/train.js): a branch starts where it parts from the ones before it, so a session asks each move once; the
other side's new move is marked; branches that are known come shuffled; and now and then the other side leaves the
book with a move that loses: caught, and played past. Over local HTTP, the website's own page."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []
site = Site(docs=True); URL = site.start()


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def notation(text):
    bad = [m for m in re.findall(r'\b[a-h][1-8]\b', text) if m not in ('f7', 'f2')]
    return bad + re.findall(r'\b[KQRBN]x?[a-h][1-8]\b|\bO-O\b', text)


FREE = "S.drill && !S.drill.busy && !S.drill.intro && S.drill.state === 'play'"
# a generator a test can repeat: the same sets, the same blitz, the same gifts
SEEDED = "(() => { let a = 20270101; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; Tac.rand = r; Train.rand = r; })()"


def ready(pg, w=1280, h=800):
    pg.set_viewport_size({'width': w, 'height': h}); pg.goto(URL)
    pg.wait_for_function("typeof Tac !== 'undefined' && typeof BOOKS !== 'undefined' && typeof N !== 'undefined' && !!N && !!document.querySelector('#view > *')")
    pg.evaluate(SEEDED); pg.evaluate("['tab-drill', 'tab-train', 'tab-tactics', 'tab-tactics-gift', 'tab-train-tree'].forEach(k => Coach.mark(k)); Prog.d.lvl = 99; Badges.queue = []")


def move(pg, wrong=False):
    pg.wait_for_function(FREE, timeout=9000)
    if wrong:
        bad = pg.evaluate("(() => { const ex = expectedMove(), al = (S.drill.tac && S.drill.tac.a) || {}, ok = new Set(ex.concat(...Object.values(al))); return legalFor().find(u => !ok.has(u) && u.slice(0, 2) !== ex[0].slice(0, 2)) || legalFor().find(u => !ok.has(u)); })()")
        pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(120); return bad
    u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(60); return u


def solve(pg, cap=12):
    """Play the position on the board to its end with the right moves."""
    for _ in range(cap):
        pg.wait_for_function("S.drill && (S.drill.state === 'done' || (" + FREE + "))", timeout=9000)
        if pg.evaluate("S.drill.state") == 'done': return
        move(pg)
    raise AssertionError('a position did not end')


with sync_playwright() as p:
    b = launch(p, steady=False)
    pg = b.new_page(); hook(pg); ready(pg)

    # ---- what the build put on the books: every line legal on the page's own board
    facts = pg.evaluate("""(() => { const out = {n: 0, bad: [], kinds: {}, ids: new Set(), dup: 0, inplay: Tac.both().length};
      for (const s of ['w', 'b']) for (const x of BOOKS[s].tac){
        out.n++; if (out.ids.has(x.i)) out.dup++; out.ids.add(x.i); out.kinds[x.k] = (out.kinds[x.k] || 0) + 1;
        const pre = withBook(s, () => N[x.n] ? nodeUcis(x.n) : null); if (!pre){ out.bad.push([x.i, 'node']); continue; }
        const ch = new Chess(); let ok = true; for (const u of pre) if (!ch.move(uciObj(u))){ ok = false; break; }
        const me = s, mover = ch.turn(), lead = x.k === 's' || x.k === 't', us = (lead ? [x.m] : []).concat(x.l.split(' '));
        if (x.k === 's' && mover === me) out.bad.push([x.i, 'a shot after your own move']);
        if (x.k === 't' && mover !== me) out.bad.push([x.i, 'a trap after their move']);
        if ((x.k === 'g' || x.k === 'x') && mover !== me) out.bad.push([x.i, 'a gift on their move']);
        for (const u of us){ const m = ch.move(uciObj(u)); if (!m){ ok = false; break; } if ((x.k === 'g' || x.k === 'x') && u === us[0] && !(m.piece === 'b' && m.captured === 'p' && m.to[0] === 'h' && ch.in_check())) out.bad.push([x.i, 'not the bishop on the h-pawn with check']); }
        if (!ok) out.bad.push([x.i, 'illegal']);
        if (lead && us.length % 2 !== 0) out.bad.push([x.i, 'ends on the wrong side']);
        if (lead && !TAC_KIND[x.t]) out.bad.push([x.i, 'kind ' + x.t]);
        if (!lead && !TAC_BR[x.b]) out.bad.push([x.i, 'answer ' + x.b]);
      }
      out.ids = out.ids.size; return out; })()""")
    assert not facts['bad'], facts['bad'][:6]
    assert facts['dup'] == 0 and facts['n'] > 800 and facts['inplay'] > 300, facts
    assert all(facts['kinds'].get(k, 0) > 10 for k in 'stgx'), facts['kinds']
    print('on the books:', facts['n'], facts['kinds'], '· in play', facts['inplay'])

    # ---- the page behind Train's switch
    pg.evaluate("go('drill')"); pg.wait_for_timeout(300)
    seg = pg.evaluate("[...document.querySelectorAll('.tacseg [data-trseg]')].map(b => [b.textContent.trim(), b.getAttribute('aria-selected')])")
    assert seg == [['Lines', 'true'], ['Tactics', 'false']], seg
    pg.click('[data-trseg="tactics"]'); pg.wait_for_timeout(300)
    page = pg.evaluate("""(() => { const P = Tac.pool(), t = document.getElementById('view').innerText; return {
      token: placeToken(), hero: !!document.querySelector('.tachero .tacboard svg'), h: document.querySelector('.tach').textContent, go: document.getElementById('tacGo').textContent, blitz: !!document.getElementById('tacBlitz'),
      tiles: [...document.querySelectorAll('.tacside')].map(x => x.querySelector('.tacsn').textContent.replace(/\\s+/g, ' ').trim()), shots: P.filter(x => x.k === 's').length, traps: P.filter(x => x.k === 't').length,
      kinds: [...document.querySelectorAll('.tackindb')].map(b => [b.dataset.tack, b.querySelector('span').textContent]), kn: TAC_ORDER.map(k => [k, P.filter(x => x.t === k).length]).filter(x => x[1] >= 3),
      rows: document.querySelectorAll('.tacop').length, gift: !!document.getElementById('tacGift'), text: t, wide: document.documentElement.scrollWidth > innerWidth + 1}; })()""")
    assert page['token'] == 'drill.tactics' and page['hero'] and page['go'] == 'Start' and page['blitz'] and page['gift'] and not page['wide'], page
    assert [t.replace(' ', '') for t in page['tiles']] == [f"0of{page['shots']}", f"0of{page['traps']}"], (page['tiles'], page['shots'], page['traps'])
    assert [k for k, _ in page['kinds']] == [k for k, _ in page['kn']] and all(v == f'0/{n}' for (_, v), (_, n) in zip(page['kinds'], page['kn'])), (page['kinds'], page['kn'])
    assert page['rows'] >= 8 and not notation(page['text']), (page['rows'], notation(page['text']))
    assert re.search(r'It loses\.$', page['h']), page['h']
    pg.screenshot(path=out + 'tac_page.png')
    # a reload lands here
    pg.evaluate("setHash()"); pg.reload(); pg.wait_for_function("typeof Tac !== 'undefined' && !!document.querySelector('.tachero')"); pg.evaluate(SEEDED)
    assert pg.evaluate("[S.view, !!S.tac, document.querySelector('.tacseg [aria-selected=true]').textContent.trim()]") == ['drill', True, 'Tactics']
    pg.evaluate("Prog.d.lvl = 99; Badges.queue = []")

    # ---- a set: a shot with a miss and the move shown, then the rest
    ids = pg.evaluate("(() => { const P = Tac.pool(), s = P.filter(x => x.k === 's' && !x.bk && x.l.split(' ').length >= 3)[0], t = P.filter(x => x.k === 't')[0], a = P.filter(x => x.a && x.a[0] && x.k === 's')[0], m = P.filter(x => x.t === 'mate' && x.k === 's')[1]; return [s.i, t.i, a.i, m.i]; })()")
    pg.evaluate(f"Tac.start({{mode: 'set', title: 'Tactics', ids: {ids}, poolf: () => Tac.pool()}})"); pg.wait_for_timeout(200)
    st = pg.evaluate("(() => { const D = S.drill; return [D.kind, D.tac.k, D.h0, D.i, S.tcs.ids.length, placeToken(), Nav.depth(), !!document.getElementById('tacLeave'), document.querySelectorAll('.tacdots i').length]; })()")
    assert st[0] == 'rv' and st[1] == 's' and st[2] == 1 and st[4] == 4 and st[5] == 'drill.tactics.play' and st[6] == 2 and st[7] and st[8] == 4, st
    # the moves that led there are played in, then the mistake itself as a move
    pg.wait_for_function(FREE, timeout=9000)
    lead = pg.evaluate("(() => { const D = S.drill; return [D.i, Review.lastU(D) === D.tac.m, document.querySelector('.tacplate.shot .tactag').textContent, document.querySelector('.tacask b').textContent, FLIP === (D.tac.s === 'b'), pickable(D.tac.s === 'w' ? 'P' : 'p'), pickable(D.tac.s === 'w' ? 'p' : 'P')]; })()")
    assert lead[0] == 1 and lead[1] and lead[2] == 'Your shot' and 'left your book' in lead[3] and lead[4] and lead[5] and not lead[6], lead
    assert pg.evaluate("typeof EngineUI !== 'undefined' && !EngineUI.host") , 'the engine shows during a position'
    move(pg, True); pg.wait_for_timeout(200)
    miss1 = pg.evaluate("[S.drill.mistakes, S.drill.tries, S.drill.hint, document.querySelector('.feedback').textContent]")
    assert miss1[0] == 1 and miss1[1] == 1 and not miss1[2] and 'wins at once' in miss1[3], miss1
    move(pg, True); pg.wait_for_timeout(200)
    miss2 = pg.evaluate("[S.drill.mistakes, S.drill.tries, S.drill.hint === expectedMove()[0], !!document.querySelector('#db .hint, #db [class*=hint]'), document.querySelector('.feedback').textContent]")
    assert miss2[0] == 1 and miss2[1] == 2 and miss2[2] and 'on the board' in miss2[4], miss2
    solve(pg); pg.wait_for_timeout(300)
    over = pg.evaluate("(() => { const D = S.drill, b = document.querySelector('.tacdone'); return [D.state, b.querySelector('h4').textContent, !!b.querySelector('.tackind b'), (b.querySelector('.tacmeta') || {}).textContent, !!document.getElementById('deng'), S.tcs.out[0], (Prog.d.tac.p[D.tac.i] || []).slice(0, 2).concat([(Prog.d.tac.p[D.tac.i] || [])[3]]), drillOver(D), document.getElementById('tacNext').textContent]; })()")
    assert over[0] == 'done' and over[1] == 'Shown' and over[2] and 'in 100 players' in over[3] and over[4] and over[5] == 'shown' and over[6] == [1, 0, 0] and over[7] and over[8] == 'Next', over
    assert not notation(pg.evaluate("document.querySelector('.tacp').innerText")), notation(pg.evaluate("document.querySelector('.tacp').innerText"))
    pg.wait_for_function("!!EngineUI.host", timeout=9000)      # the engine comes on once the position is over
    pg.screenshot(path=out + 'tac_done.png')
    # a trap: the other side's pieces are the ones to move, and the board stays on your side
    pg.keyboard.press('Enter'); pg.wait_for_function(FREE, timeout=9000)
    trap = pg.evaluate("(() => { const D = S.drill, me = D.tac.s === 'w'; return [D.tac.k, FLIP === (D.tac.s === 'b'), pickable(me ? 'p' : 'P'), pickable(me ? 'P' : 'p'), document.querySelector('.tacplate.trap .tactag').textContent, document.querySelector('.tacask b').textContent, document.querySelector('.status').textContent.trim()]; })()")
    assert trap[0] == 't' and trap[1] and trap[2] and not trap[3] and trap[4] == 'Their shot' and 'natural move' in trap[5] and 'you play it' in trap[6], trap
    solve(pg); pg.wait_for_timeout(200)
    t2 = pg.evaluate("(() => { const D = S.drill, b = document.querySelector('.tacdone'); return [b.querySelector('h4').textContent, b.querySelector('.tacmeta').textContent, S.tcs.out[1], Prog.d.tac.p[D.tac.i][1], Prog.d.tac.p[D.tac.i][3], Prog.d.tac.p[D.tac.i][4] > Date.now() + 8e7]; })()")
    assert t2[0] == 'Found' and 'Your book plays' in t2[1] and t2[2] == 'ok' and t2[3] == 1 and t2[4] == 1 and t2[5], t2
    # a move as good as the line's own is taken, and the line's own is played
    pg.click('#tacNext'); pg.wait_for_function(FREE, timeout=9000)
    alt = pg.evaluate("(() => { const D = S.drill, u = D.tac.a[0][0], ex = expectedMove()[0]; tryMove(u.slice(0, 2), u.slice(2, 4)); return [u !== ex, D.mistakes, D.i, D.moves[D.i - 1] === ex, D.msg]; })()")
    assert alt[0] and alt[1] == 0 and alt[2] == 2 and alt[3] and 'wins too' in alt[4], alt
    solve(pg); pg.click('#tacNext'); pg.wait_for_function(FREE, timeout=9000)
    solve(pg); pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('tacNext').textContent") == 'See the result'
    mate = pg.evaluate("document.querySelector('.tacdone .tackind').textContent")
    assert mate.startswith('Checkmate.'), mate
    pg.click('#tacNext'); pg.wait_for_timeout(300)
    res = pg.evaluate("(() => { const T = S.tcs; return [Tac.done(), T.ok, T.stars, document.querySelector('.tacbig').textContent.replace(/\\s+/g, ' ').trim(), document.querySelectorAll('.tacrow').length, document.querySelectorAll('.tacrow.shown').length, !!document.getElementById('tacRedo'), document.getElementById('tacRedo').textContent, tacXP(Prog.d), XP.pos]; })()")
    assert res[0] and res[1] == 3 and res[2] == 2 and res[3] == '3 of 4 found at the first try' and res[4] == 4 and res[5] == 1 and res[6] and 'the one missed' in res[7] and res[8] == 3 * res[9], res
    pg.screenshot(path=out + 'tac_result.png')
    # the one missed comes first in the next set, and the page counts what was found
    nxt = pg.evaluate(f"(() => {{ const ids = Tac.pick(Tac.pool()); return [ids.length, ids.includes('{ids[0]}'), Tac.state('{ids[0]}'), Tac.state('{ids[1]}')]; }})()")
    assert nxt == [8, True, 'miss', 'ok'], nxt
    pg.click('#tacBack'); pg.wait_for_timeout(300)
    back = pg.evaluate("[placeToken(), S.tcs, S.drill, document.getElementById('tacGo').textContent, [...document.querySelectorAll('.tacside .tacsn b')].map(b => +b.textContent)]")
    assert back[0] == 'drill.tactics' and back[1] is None and back[2] is None and back[3] == 'Next set' and sum(back[4]) == 3, back
    # a session left by a tab is over; what was found stays found
    pg.click('#tacGo'); pg.wait_for_function(FREE, timeout=9000); pg.evaluate("go('course')"); pg.wait_for_timeout(200)
    assert pg.evaluate("[S.tcs, S.drillState]") == [None, None]

    # ---- the blitz: no lead-in, the clock from the first move, three strikes
    pg.evaluate("go('drill'); S.tac = {pg: 'home'}; render()"); pg.wait_for_timeout(200); pg.click('#tacBlitz'); pg.wait_for_function(FREE, timeout=9000)
    bz = pg.evaluate("(() => { const D = S.drill, T = S.tcs; return [T.mode, D.nolead, D.intro || false, D.i, D.h0, T.go, T.left, document.getElementById('tacClock').textContent, document.querySelectorAll('.tacstr i').length, document.getElementById('tacScore').textContent, T.ids.length, new Set(T.ids).size, document.getElementById('tacLeave').textContent.trim(), !!document.querySelector('.tacwhere')]; })()")
    assert bz[:6] == ['blitz', True, False, 0, 0, False] and bz[6] == 180000 and bz[7] == '3:00' and bz[8] == 3 and bz[9] == '0' and bz[10] == bz[11] and bz[10] >= 40 and bz[12] == 'Leave the blitz' and not bz[13], bz
    pg.wait_for_timeout(500); assert pg.evaluate("S.tcs.left") == 180000, 'the clock ran before a move'
    for _ in range(4):
        k0 = pg.evaluate("S.tcs.k"); solve_to = pg.evaluate("S.tcs.score")
        while pg.evaluate("S.tcs.k") == k0 and not pg.evaluate("S.tcs.over"): move(pg); pg.wait_for_timeout(200)
    run = pg.evaluate("[S.tcs.score, S.tcs.go, S.tcs.left < 180000, document.getElementById('tacScore').textContent, S.tcs.k]")
    assert run[0] == 4 and run[1] and run[2] and run[3] == '4' and run[4] == 4, run
    pg.screenshot(path=out + 'tac_blitz.png')
    for k in range(3):
        move(pg, True); pg.wait_for_timeout(300)
        assert pg.evaluate("[S.tcs.strikes, document.querySelectorAll('.tacstr i.x').length, !!S.drill.hint]") == [k + 1, k + 1, True]
        pg.wait_for_timeout(1300)
    end = pg.evaluate("(() => { const T = S.tcs; return [T.over, T.score, Prog.d.tac.bz[0], Prog.d.tac.bz[1], T.newBest, document.querySelector('.tacbig').textContent.replace(/\\s+/g, ' ').trim(), document.querySelector('.tacsub').textContent, document.getElementById('tacMore').textContent, document.getElementById('tacLeave').textContent.trim(), !document.querySelector('.tacbz'), document.querySelectorAll('.tacrow.miss').length]; })()")
    assert end[0] and end[1] == 4 and end[2] == 4 and end[3] == 1 and end[4] and end[5] == '4 found' and 'Three strikes' in end[6] and end[7] == 'Blitz again' and end[8] == 'Tactics' and end[9] and end[10] == 3, end
    # the clock at nought ends it too
    pg.click('#tacMore'); pg.wait_for_function(FREE, timeout=9000); move(pg); pg.wait_for_timeout(250); pg.evaluate("S.tcs.left = 150"); pg.wait_for_timeout(700)
    tm = pg.evaluate("[S.tcs.over, S.tcs.strikes, document.querySelector('.tacsub').textContent, Prog.d.tac.bz[1], Prog.d.tac.bz[0]]")
    assert tm[0] and tm[1] == 0 and 'Time.' in tm[2] and tm[3] == 2 and tm[4] == 4, tm
    pg.click('#tacBack'); pg.wait_for_timeout(200)
    assert 'best 4' in pg.evaluate("document.getElementById('tacBlitz').textContent")

    # ---- the gift: its page, a drill of one answer of the king, and the positions where it only looks the same
    pg.click('#tacGift'); pg.wait_for_timeout(300)
    gp = pg.evaluate("""(() => { const G = Tac.gifts(); return {token: placeToken(), depth: Nav.depth(), up: Nav.crumb().textContent.trim(), board: !!document.querySelector('.tacgboard svg'), arrows: document.querySelectorAll('.tacgboard svg [class*=arr], .tacgboard svg .arrow').length,
      check: document.querySelectorAll('.taccheck li').length, brs: [...document.querySelectorAll('[data-tacbr]')].map(b => b.dataset.tacbr), have: TAC_BRS.filter(b => G.some(x => x.b === b)), works: !!document.getElementById('tacWorks'), text: document.getElementById('view').innerText}; })()""")
    assert gp['token'] == 'drill.tactics.gift' and gp['depth'] == 2 and gp['up'] == 'Tactics' and gp['board'] and gp['check'] == 4 and gp['brs'] == gp['have'] and {'back', 'fwd', 'side'} <= set(gp['brs']) and gp['works'], gp
    assert not notation(gp['text']), notation(gp['text'])
    pg.screenshot(path=out + 'tac_gift.png', full_page=True)
    pg.click('[data-tacbr="fwd"]'); pg.wait_for_function(FREE, timeout=9000)
    gd = pg.evaluate("(() => { const D = S.drill, T = S.tcs; return [T.title, T.back, D.tac.k, D.tac.b, D.h0, D.i, D.moves.length <= 7, document.querySelector('.tacplate.gift .tacask b').textContent, new Set(T.ids.map(id => Tac.byId(id).n)).size === T.ids.length, T.ids.every(id => Tac.byId(id).b === 'fwd')]; })()")
    assert gd[:6] == ['The king comes forward', 'gift', 'g', 'fwd', 0, 0] and gd[6] and gd[7] == 'The king comes forward.' and gd[8] and gd[9], gd
    first = move(pg); solve(pg); pg.wait_for_timeout(200)
    gdone = pg.evaluate("[document.querySelector('.tacdone .tacrule').textContent, document.getElementById('tacLeave').textContent.trim(), document.querySelector('.tacwas .tactag').textContent]")
    assert 'h-pawn' in gdone[0] and gdone[1] == 'The Greek gift' and gdone[2] == 'The Greek gift', gdone
    pg.click('#tacLeave'); pg.wait_for_timeout(250)
    assert pg.evaluate("placeToken()") == 'drill.tactics.gift' and pg.evaluate("document.querySelector('[data-tacbr=fwd]').textContent") == 'Again'
    # does it work here?
    pg.click('#tacWorks'); pg.wait_for_function("S.drill && S.drill.ask", timeout=9000)
    w0 = pg.evaluate("(() => { const D = S.drill, T = S.tcs; return [T.mode, T.ids.length, T.ids.some(id => Tac.byId(id).k === 'x'), T.ids.some(id => Tac.byId(id).k === 'g'), pickable('P'), pickable('p'), (D.arrows || []).length, !!document.getElementById('tacYes'), !!document.getElementById('tacNo'), D.moves.length <= 6]; })()")
    assert w0[0] == 'works' and 4 <= w0[1] <= 8 and w0[2] and w0[3] and not w0[4] and not w0[5] and w0[6] == 1 and w0[7] and w0[8] and w0[9], w0
    right = 0
    for k in range(w0[1]):
        pg.wait_for_function("S.drill && S.drill.ask", timeout=9000)
        yes = pg.evaluate("S.drill.tac.k === 'g'"); ans = yes if k else not yes      # (the first one wrong on purpose)
        pg.keyboard.press('y' if ans else 'n'); pg.wait_for_timeout(150)
        v = pg.evaluate("[document.querySelector('.tacverdict h4').textContent, document.querySelector('.tacverdict').classList.contains('bad'), S.drill.mistakes]")
        assert v[0] == ('It works' if yes else 'Not yet') and v[1] == (k == 0) and v[2] == (1 if k == 0 else 0), (k, v)
        right += 0 if k == 0 else 1
        pg.wait_for_function("S.drill.state === 'done'", timeout=9000)
        assert not notation(pg.evaluate("document.querySelector('.tacp').innerText"))
        pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    wr = pg.evaluate("[Tac.done(), S.tcs.ok, Prog.d.tac.dw, document.querySelector('.tacbig').textContent.replace(/\\s+/g, ' ').trim(), document.getElementById('tacMore').textContent]")
    assert wr[0] and wr[1] == right and wr[2][0] == right and wr[2][1] == 1 and wr[3] == f'{right} of {w0[1]} right' and wr[4] == 'Another round', wr
    pg.click('#tacBack'); pg.wait_for_timeout(200)

    # ---- the tactics at a spot of an opening's tree
    spot = pg.evaluate("(() => { const x = Tac.all('w').filter(x => x.k === 't' && !Tac.found(x.i)).sort((a, b) => b.r * b.p - a.r * a.p)[0]; S.tac = null; Train.openAt('w', x.n, x.ch); return [x.i, x.n]; })()"); pg.wait_for_timeout(300)
    here = pg.evaluate("[...document.querySelectorAll('.tacrep')].map(b => [b.dataset.tachere, b.classList.contains('trap'), b.querySelector('b').textContent, b.querySelector('.trnsub').textContent])")
    assert any(r[0] == spot[0] and r[1] and r[2].startswith("Don't play ") and 'in 100 play it' in r[3] for r in here), here
    assert not notation(' '.join(r[2] + r[3] for r in here))
    pg.click(f'[data-tachere="{spot[0]}"]'); pg.wait_for_function(FREE, timeout=9000)
    assert pg.evaluate("[S.tcs.back, S.tcs.ids.length, document.getElementById('tacLeave').textContent.trim(), document.querySelectorAll('.tacdots i').length]") == ['tree', 1, 'Back to the spot', 1]
    solve(pg); pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('tacNext').textContent") == 'Back to the spot'
    pg.click('#tacNext'); pg.wait_for_timeout(300)
    assert pg.evaluate(f"[!!S.tr, S.tr && S.tr.at, S.tac, !!document.querySelector('.trntree'), !!document.querySelector('.tacrep .trnsub') && /found/.test(document.querySelector('[data-tachere=\"{spot[0]}\"] .trnsub').textContent)]") == [True, spot[1], None, True, True]

    # ---- a switched-off opening takes its tactics with it
    offs = pg.evaluate("""(() => { const ch = Tac.all('w')[0].ch, n0 = Tac.pool().length, mine = Tac.pool(x => x.s === 'w' && x.ch === ch).length; Lines.set([[Lines.ck('w', ch), false]]);
      const n1 = Tac.pool().length, left = Tac.pool(x => x.s === 'w' && x.ch === ch).length; Lines.set([[Lines.ck('w', ch), true]]); return [n0, mine, n1, left, Tac.pool().length]; })()""")
    assert offs[1] > 0 and offs[2] == offs[0] - offs[1] and offs[3] == 0 and offs[4] == offs[0], offs

    # ---- two copies merged, the points, the badges
    mg = pg.evaluate("""(() => { const now = Date.now(), a = {tac: {p: {x1: [2, 1, now - 5000, 1, now + 9e7], x2: [1, 0, now - 100, 0, now]}, bz: [7, 2, now - 50], dw: [5, 1, now - 9]}}, b = {tac: {p: {x1: [3, 1, now - 100, 0, now], x3: [1, 1, now - 7, 1, now + 9e7]}, bz: [4, 5, now - 10]}};
      tacMerge(a, b); const c = {}; tacMerge(c, a); return [a.tac.p.x1, Object.keys(a.tac.p).sort(), a.tac.bz.slice(0, 2), a.tac.dw.slice(0, 2), Object.keys(c.tac.p).length, KNOWN.has('tac'), tacXP(a), XP.pos]; })()""")
    assert mg[0][0] == 3 and mg[0][3] == 0 and mg[1] == ['x1', 'x2', 'x3'] and mg[2] == [7, 5] and mg[3] == [5, 1] and mg[4] == 3 and mg[5] and mg[6] == 2 * mg[7], mg
    bd = pg.evaluate("""(() => { const P = Tac.pool(), now = Date.now(), keep = JSON.stringify(Prog.d.tac); const s0 = badgeStats();
      P.filter(x => x.k === 't').slice(0, 25).forEach(x => Prog.d.tac.p[x.i] = [1, 1, now, 1, now + 9e7]); P.filter(x => x.k === 's').slice(0, 30).forEach(x => Prog.d.tac.p[x.i] = [1, 1, now, 1, now + 9e7]); Prog.d.tac.bz = [12, 3, now];
      const brs = [...new Set(Tac.gifts().map(x => x.b))]; brs.forEach(b => { const x = Tac.gifts(b)[0]; Prog.d.tac.p[x.i] = [1, 1, now, 1, now + 9e7]; });
      const s1 = badgeStats(), got = BADGES.filter(B => B.group === 'Tactics').map(B => [B.id, B.n(s1) >= B.at]); Prog.d.tac = JSON.parse(keep); return [s0.tacg, s1.tact, s1.tacn >= 55, s1.tacz, s1.tacg, got]; })()""")
    assert bd[0] == 0 and bd[1] >= 25 and bd[2] and bd[3] == 12 and bd[4] == 1, bd
    assert dict(bd[5]) == {'tk10': True, 'tk50': True, 'tk150': False, 'tt25': True, 'tz10': True, 'tz20': False, 'tgg': True}, bd[5]

    # ---- Help, and the coach's first word on each of the two pages, once
    hp = pg.evaluate("(() => { Help.open(); const t = document.getElementById('helpPanel').innerText; Help.close(); return ['What is Tactics, in Train?', 'What is the Greek gift?', 'Why did the other side play a move that is not in my book?', 'Why does a branch start in the middle?'].map(q => t.includes(q)); })()")
    assert all(hp), hp
    pg.close()

    # ---- Train: a branch starts where it parts, the new answer is marked, and now and then a gift
    pg = b.new_page(); hook(pg); ready(pg)
    info = pg.evaluate("""(() => { const now = Date.now(); useSide('w'); const ch = BOOKS.w.chapters[0].id, ids = bookLines('w').filter(x => x.ch === ch).map(x => x.id);
      ids.forEach(id => Prog.d.lines[id] = {box: 2, seen: 3, clean: 3, last: now - 2 * 864e5, due: now - 1, g: [100, 100, 100], v: VER[id] || 1}); Prog.save();
      Tac.CV_ODDS = 0; Train.openChapter('w', ch); return [ch, ids.length]; })()"""); pg.wait_for_timeout(300)
    tree_order = pg.evaluate("Train.pick(S.tr.at, TR_MAX)")
    pg.click('#trTest'); pg.wait_for_timeout(300)
    T0 = pg.evaluate("(() => { const T = S.trs; return [T.ids, T.ids.map((id, k) => Train.s0Of(T, k)), LINES[T.ids[0]].n.indexOf(T.spot), T.ids.map(id => LINES[id].n)]; })()")
    assert sorted(T0[0]) == sorted(tree_order) and T0[0] != tree_order, 'known branches come in the tree\'s order'
    assert T0[1][0] == T0[2] and all(s >= T0[2] for s in T0[1]) and any(s > T0[2] for s in T0[1][1:]), T0[1]
    asked = []; devs = []; k = 0
    for _ in range(3000):
        st = pg.evaluate("(() => { const D = S.drill, T = S.trs; if (!T) return 'none'; if (Train.done()) return 'end'; if (!D) return 'wait'; if (D.state === 'done') return 'branch'; return D.busy || D.intro ? 'wait' : 'move'; })()")
        if st in ('none', 'end'): break
        if st == 'wait': pg.wait_for_timeout(40); continue
        if st == 'branch': pg.evaluate("document.getElementById('trNext').click()"); pg.wait_for_timeout(80); continue
        d = pg.evaluate("(() => { const D = S.drill, n = LINES[D.id].n; return [n[D.i + 1], D.dev ? [D.dev.now, n[D.i] === D.dev.now, !!document.querySelector('.trnnew'), document.querySelectorAll('#db svg .arrow, #db svg [class*=arr]').length] : null, S.trs.k, D.s0, D.i]; })()")
        asked.append(d[0])
        if d[1] and d[1][1]: devs.append(d)
        move(pg)
    fin = pg.evaluate("(() => { const T = S.trs, ids = [...new Set(T.ids)]; return [Train.done(), ids.length, ids.every(id => T.res[id] && T.res[id].c), ids.every(id => Prog.rec(id).last > Date.now() - 6e4), T.perfect, T.cvn || 0, new Set(ids.flatMap(id => LINES[id].n.slice(LINES[id].n.indexOf(T.spot) + 1).filter(i => isMine(N[i])))).size]; })()")
    assert fin[0] and fin[2] and fin[3] and fin[4] and fin[5] == 0, fin
    assert len(asked) == len(set(asked)) == fin[6], ('a move asked twice, or one not asked', len(asked), len(set(asked)), fin[6])
    assert devs and all(d[1][2] and d[1][3] >= 1 and d[4] == d[3] + 1 for d in devs), devs[:3]
    print(f'a session of {fin[1]} branches asked {len(asked)} moves, each once; {len(devs)} opened on a new answer')
    pg.screenshot(path=out + 'tac_train_end.png')

    # a gift in a branch: caught
    pg.evaluate("Train.leave(); Tac.CV_ODDS = 1; Tac.CV_MAX = 1;" + SEEDED.replace('20270101', '77'))
    spot2 = pg.evaluate("""(() => { const ch = BOOKS.w.chapters[0].id, root = CHAPTERS[ch].roots[0]; const x = Tac.all('w').filter(x => x.k === 's' && !x.bk && x.ch === ch && !isMine(N[x.n]) === false).sort((a, b) => b.p - a.p)[0];
      const ids = Train.through(x.n).slice(0, 3); Train.start({s: 'w', spot: root, ids, from: 'home', title: 'Gifts'}); return [x.i, x.n, ids.length]; })()"""); pg.wait_for_timeout(200)
    caught = None; past = None; book_after = None
    for _ in range(3000):
        st = pg.evaluate("(() => { const D = S.drill, T = S.trs; if (!T) return 'none'; if (Train.done()) return 'end'; if (!D) return 'wait'; if (D.state === 'done') return 'branch'; if (D.cv && D.cv.over) return 'cvover'; return D.busy || D.intro ? 'wait' : D.cv ? 'cv' : 'move'; })()")
        if st in ('none', 'end'): break
        if st == 'wait': pg.wait_for_timeout(40); continue
        if st == 'branch': pg.evaluate("document.getElementById('trNext').click()"); pg.wait_for_timeout(80); continue
        if st == 'cv':
            c = pg.evaluate("(() => { const D = S.drill, c = D.cv, n = LINES[D.id].n; return [c.i, c.miss, N[n[D.i + 1]].u !== c.x.m, Review.lastU ? true : true, !!document.querySelector('.taccv, .tacplate'), document.querySelector('.status') && document.querySelector('.status').textContent.trim(), !!EngineUI.host]; })()")
            if c[0] == 1: assert c[2] and not c[4] and c[5] == 'Your move' and not c[6], ('a gift announces itself', c)
            move(pg); continue
        if st == 'cvover':
            caught = pg.evaluate("(() => { const D = S.drill, c = D.cv, T = S.trs; return [c.miss, c.caught, document.querySelector('.taccv h4').textContent, document.querySelector('.taccv .tacmeta').textContent, T.cvn, T.cvok, D.mistakes, T.combo >= 1, Tac.state(c.x.i), !!document.querySelector('[data-cvgo]'), D.i]; })()")
            assert not notation(pg.evaluate("document.querySelector('.taccv').innerText"))
            pg.screenshot(path=out + 'tac_gift_caught.png')
            pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
            book_after = pg.evaluate(f"(() => {{ const D = S.drill, n = LINES[D.id].n; return [D.cv, D.i, D.i > {caught[10]} || D.busy, D.state]; }})()"); continue
        move(pg)
    assert caught and caught[:3] == [False, True, 'Gift caught'] and 'not in your book' in caught[3] and caught[4] == 1 and caught[5] == 1 and caught[6] == 0 and caught[7] and caught[8] == 'ok' and caught[9], caught
    assert book_after and book_after[0] is None and book_after[3] in ('play', 'done'), book_after
    endg = pg.evaluate("(() => { const T = S.trs, ids = [...new Set(T.ids)]; return [Train.done(), ids.every(id => T.res[id].c), ids.every(id => (T.st || {})[id] === 3), (document.querySelector('.trnstat.gift') || {}).textContent, T.cvn]; })()")
    assert endg[0] and endg[1] and endg[2] and endg[4] == 1 and re.sub(r'\s+', '', endg[3]) == '1/1giftcaught', endg
    # and played past: no slip of the line, the run ends, the arrow shows it, and the position comes back first
    pg.evaluate("Train.leave(); Tac.CV_ODDS = 1; Tac.CV_MAX = 1; delete Prog.d.tac;" + SEEDED.replace('20270101', '77'))
    pg.evaluate("""(() => { const ch = BOOKS.w.chapters[0].id, root = CHAPTERS[ch].roots[0]; const x = Tac.all('w').filter(x => x.k === 's' && !x.bk && x.ch === ch).sort((a, b) => b.p - a.p)[0];
      Train.start({s: 'w', spot: root, ids: Train.through(x.n).slice(0, 3), from: 'home', title: 'Gifts'}); })()"""); pg.wait_for_timeout(200)
    missed = None
    for _ in range(3000):
        st = pg.evaluate("(() => { const D = S.drill, T = S.trs; if (!T) return 'none'; if (Train.done()) return 'end'; if (!D) return 'wait'; if (D.state === 'done') return 'branch'; if (D.cv && D.cv.over) return 'cvover'; return D.busy || D.intro ? 'wait' : D.cv ? 'cv' : 'move'; })()")
        if st in ('none', 'end'): break
        if st == 'wait': pg.wait_for_timeout(40); continue
        if st == 'branch': pg.evaluate("document.getElementById('trNext').click()"); pg.wait_for_timeout(80); continue
        if st == 'cv' and missed is None:
            run0 = pg.evaluate("S.trs.combo || 0"); move(pg, True); pg.wait_for_timeout(250)
            missed = pg.evaluate("(() => { const D = S.drill, c = D.cv, T = S.trs; return [c.miss, D.mistakes, T.combo || 0, D.hint === c.moves[c.i], document.querySelector('.tacplate.shot .tactag').textContent, document.querySelector('.tacplate .tacask b').textContent]; })()") + [run0]
            pg.screenshot(path=out + 'tac_gift_missed.png'); continue
        if st == 'cvover':
            m2 = pg.evaluate("[document.querySelector('.taccv h4').textContent, S.trs.cvok || 0, Tac.state(S.drill.cv.x.i), document.querySelector('.taccv').classList.contains('bad')]")
            assert m2 == ['A gift, played past', 0, 'miss', True], m2
            pg.click('[data-cvgo]'); pg.wait_for_timeout(300); continue
        move(pg)
    assert missed and missed[0] and missed[1] == 0 and missed[2] == 0 and missed[3] and missed[4] == 'A gift' and 'not in your book' in missed[5], missed
    endm = pg.evaluate("(() => { const T = S.trs, ids = [...new Set(T.ids)]; return [Train.done(), ids.every(id => T.res[id].c), ids.every(id => (T.st || {})[id] === 3), (document.querySelector('.trnstat.gift') || {}).textContent]; })()")
    assert endm[0] and endm[1] and endm[2] and re.sub(r'\s+', '', endm[3]) == '0/1giftcaught', endm
    pg.close()

    # ---- a steady page (the older suites): the tree's order, and no gift
    b2 = launch(p); pg = b2.new_page(); hook(pg); ready(pg)
    sd = pg.evaluate("""(() => { const now = Date.now(); useSide('w'); const ch = BOOKS.w.chapters[0].id, ids = bookLines('w').filter(x => x.ch === ch).map(x => x.id);
      ids.forEach(id => Prog.d.lines[id] = {box: 2, seen: 3, clean: 3, last: now - 2 * 864e5, due: now - 1, g: [100, 100, 100], v: VER[id] || 1});
      Tac.CV_ODDS = 1; Train.openChapter('w', ch); const want = Train.pick(S.tr.at, TR_MAX); document.getElementById('trTest').click(); const D = S.drill; D.cvPlan = undefined; return [JSON.stringify(S.trs.ids) === JSON.stringify(want), Tac.curve(D, LINES[D.id].n[D.i]), window.__steady]; })()""")
    assert sd == [True, False, True], sd
    pg.close(); b2.close()

    # ---- a phone: the page, a position, the blitz's bar
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2); pg = ctx.new_page(); hook(pg)
    pg.goto(URL); pg.wait_for_function("typeof Tac !== 'undefined' && typeof N !== 'undefined' && !!N && !!document.querySelector('#view > *')"); pg.evaluate(SEEDED)
    pg.evaluate("['tab-drill', 'tab-train', 'tab-tactics', 'tab-tactics-gift'].forEach(k => Coach.mark(k)); Prog.d.lvl = 99; Badges.queue = []; go('drill')"); pg.wait_for_timeout(300)
    pg.tap('[data-trseg="tactics"]'); pg.wait_for_timeout(300)
    ph = pg.evaluate("""(() => { const small = [...document.querySelectorAll('#view button')].filter(b => b.offsetParent && (b.getBoundingClientRect().width < 40 || b.getBoundingClientRect().height < 40)).map(b => b.className + ':' + Math.round(b.getBoundingClientRect().width) + 'x' + Math.round(b.getBoundingClientRect().height));
      const wide = [...document.querySelectorAll('#view *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1 || e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'visible' && getComputedStyle(e).overflowX !== 'hidden').map(e => e.className).slice(0, 5);
      const hero = document.querySelector('.tachero').getBoundingClientRect(), go = document.getElementById('tacGo').getBoundingClientRect(); return [small, wide, Math.round(hero.top), go.bottom < innerHeight - 60, document.querySelector('.tacseg .gseg').getBoundingClientRect().width > 300]; })()""")
    assert ph[0] == [] and ph[1] == [] and ph[3] and ph[4], ph
    pg.screenshot(path=out + 'tac_phone_page.png')
    pg.tap('#tacGo'); pg.wait_for_function(FREE, timeout=9000); pg.wait_for_timeout(200)
    y0 = pg.evaluate("[pageY(), Math.round(document.getElementById('db').getBoundingClientRect().top)]")
    pp = pg.evaluate("(() => { const r = document.getElementById('db').getBoundingClientRect(), pl = document.querySelector('.tacplate').getBoundingClientRect(); return [document.documentElement.classList.contains('inplay'), r.left, Math.round(r.width), r.bottom <= innerHeight, pl.top < innerHeight - 40, !!Nav.bar()]; })()")
    assert pp[0] and pp[1] == 0 and pp[2] == 390 and pp[3] and pp[4] and pp[5], pp
    move(pg, True); pg.wait_for_timeout(700); move(pg, True); pg.wait_for_timeout(700)
    assert pg.evaluate("[pageY(), Math.round(document.getElementById('db').getBoundingClientRect().top)]") == y0, 'the page moved at a wrong move'
    solve(pg); pg.wait_for_timeout(400)
    pe = pg.evaluate("(() => { const bar = document.querySelector('.sbtool .dbar, #dctl .dbar, .dbar'), r = document.getElementById('db').getBoundingClientRect(); return [pageY(), Math.round(r.top), !!bar, bar ? bar.getBoundingClientRect().bottom <= innerHeight : false, !!(bar && bar.querySelector('[data-donego]'))]; })()")
    assert pe[:2] == y0 and pe[2] and pe[3] and pe[4], pe
    pg.screenshot(path=out + 'tac_phone_done.png')
    pg.evaluate("Tac.leave(); Tac.blitz()"); pg.wait_for_function(FREE, timeout=9000)
    pb = pg.evaluate("(() => { const u = document.querySelector('.upbar').getBoundingClientRect(), c = document.querySelector('.tacbz').getBoundingClientRect(), l = document.getElementById('tacLeave').getBoundingClientRect(); return [c.right <= innerWidth, c.left >= l.right - 1, Math.round(l.height) >= 40, u.width <= innerWidth + 1, document.getElementById('db').getBoundingClientRect().bottom <= innerHeight]; })()")
    assert all(pb), pb
    pg.screenshot(path=out + 'tac_phone_blitz.png')
    ctx.close(); b.close()

site.stop()
errs = [e for e in errors if 'supabase' not in e.lower() and 'fonts' not in e.lower()]
print('errors', errs[:6])
assert not errs, errs[:6]
print('TACTICS OK')
