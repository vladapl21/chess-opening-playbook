"""The last three games, reviewed and drilled, with chess.com stubbed and the real engine (over local HTTP). The house
account's newest games: one where White leaves the Black book on move two, one where the player leaves the White book
(the knight grabs the e-pawn) and one where the queen is lost on move seven. The first check keeps the newest three,
each review says where the game left the book and what to play there (the book's move, or the engine's answer when the
book has none), the engine finds the first costly move, and Drill it plays each spot on the drill board: a wrong move
is answered with what punishes it, a clean run is kept with the review. Then: the reviews after a reload, a new game
pushing the oldest out, a game pasted in (and the question of which side the player was), the coach's word about a
game that left the book (the drill itself on its button, and the Drill page's pointer until the book's line is drilled
clean), the Sandbox from the position where the player left the book, and a phone in dark mode."""
import json, re, datetime
import chess, chess.pgn  # python-chess: the fixtures are written move by move, so every game is legal
from io import StringIO
from playwright.sync_api import sync_playwright
from e2e_white import launch, out
from serve import Site

site = Site(docs=True); URL = site.start()
errors = []


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


now = datetime.datetime.now(datetime.timezone.utc)
def pgn(sans, white, black, result, ago_h):
    b = chess.Board(); g = chess.pgn.Game()
    t = now - datetime.timedelta(hours=ago_h)
    g.headers.update({'Event': 'Live Chess', 'Site': 'Chess.com', 'White': white, 'Black': black, 'Result': result, 'WhiteElo': '1010', 'BlackElo': '1004',
                      'UTCDate': t.strftime('%Y.%m.%d'), 'UTCTime': t.strftime('%H:%M:%S'), 'Date': t.strftime('%Y.%m.%d'), 'TimeControl': '600',
                      'Link': f'https://www.chess.com/game/live/{abs(hash((white, black, ago_h))) % 10**9}'})
    node = g
    for s in sans.split():
        node = node.add_variation(b.parse_san(s)); b.push(node.move)
    return str(g)


ME = 'aqua_alpaca'
G_OPP = pgn('e4 e5 h3 Nf6 d3 d5 exd5 Nxd5 Nf3 Nc6 Be2 Be7 O-O O-O Re1 Bf5', 'rook_lover', ME, '1/2-1/2', 1)      # White leaves the book on move 2
G_ME = pgn('e4 e5 Nf3 Nc6 Bc4 Nf6 Nxe5 Nxe5 d4 Nxc4 Qe2 d5 exd5 Qe7 Qxe7 Bxe7', ME, 'knightmare', '0-1', 3)      # the player grabs the e-pawn
G_MK = pgn('e4 e5 Nf3 Nc6 Bc4 a5 d3 Nf6 O-O Bc5 Qe2 d6 Qe3 Bxe3 Bxe3 O-O Nc3 Bg4 h3 Bh5', ME, 'queenside', '0-1', 5)  # Black leaves the book on move 3; the queen goes on move 7
G_OLD = [pgn('e4 c5 Nf3 d6 c3 Nf6 Be2 Nc6 O-O e5', ME, 'old_one', '1-0', 30), pgn('d4 d5 c4 c6 Nc3 Nf6 Nf3 dxc4', 'old_two', ME, '0-1', 40)]
G_NEW = pgn('e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Nc3 Nxe4 O-O Bxc3 d5', ME, 'latecomer', '1-0', 0.2)   # comes in later
G_PASTE = pgn('e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7', 'strangerA', 'strangerB', '1-0', 50)                          # nobody we know: which side?
games = {'list': [G_OPP, G_ME, G_MK] + G_OLD}
hits = []


def chesscom(route):
    u = route.request.url; hits.append(u)
    m = re.search(r'/player/([^/]+)/games/(\d{4})/(\d\d)$', u)
    if m and m.group(1) == ME and (int(m.group(2)), int(m.group(3))) == (now.year, now.month):
        return route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=json.dumps({'games': [{'rules': 'chess', 'time_class': 'blitz', 'pgn': g} for g in games['list']]}))
    route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='{"games": []}')


def board_click(pg, a, b):
    box = pg.locator('#db svg').bounding_box(); flip = pg.evaluate('FLIP')
    def xy(sq):
        f, r = 'abcdefgh'.index(sq[0]), int(sq[1]) - 1
        if flip: f, r = 7 - f, 7 - r
        return box['x'] + (f + .5) * box['width'] / 8, box['y'] + (7 - r + .5) * box['height'] / 8
    pg.mouse.click(*xy(a)); pg.wait_for_timeout(120); pg.mouse.click(*xy(b))


def play_line(pg):
    """Play a book line on the drill board to its end, clean."""
    for _ in range(80):
        st = pg.evaluate("({s: S.drill.state, b: S.drill.busy})")
        if st['s'] == 'done': return
        if st['b']: pg.wait_for_timeout(200); continue
        u = pg.evaluate("expectedMove()[0]"); board_click(pg, u[:2], u[2:4]); pg.wait_for_timeout(650)
    raise AssertionError('the line did not end')


def play_rv(pg, slip=False):
    """Play the review drill to its end: the player's moves from the line, one wrong move first if asked."""
    for _ in range(40):
        st = pg.evaluate("({s: S.drill.state, b: S.drill.busy, i: S.drill.i, n: S.drill.moves.length})")
        if st['s'] == 'done': return
        if st['b'] or st['i'] % 2: pg.wait_for_timeout(200); continue
        if slip:
            bad = pg.evaluate("(() => { const D = S.drill, exp = D.moves[D.i]; return Review.legal(D).find(u => u !== exp && !Review.punish(Review.fen(D), u, D.me)) || Review.legal(D).find(u => u !== exp); })()")
            board_click(pg, bad[:2], bad[2:4]); pg.wait_for_timeout(500)
            msg = pg.inner_text('#dpanel .feedback'); print('  a wrong move:', ' '.join(msg.split())[:140]); assert 'Not the move' in msg, msg
            board_click(pg, bad[:2], bad[2:4]); pg.wait_for_timeout(500)
            assert pg.evaluate("S.drill.hint === S.drill.moves[S.drill.i]"), 'two misses: the arrow shows the move'
            msg = pg.inner_text('#dpanel .feedback'); print('  twice:', ' '.join(msg.split())[:160]); assert msg.strip() and 'Not the move' not in msg, msg
            slip = False; continue
        u = pg.evaluate("S.drill.moves[S.drill.i]"); board_click(pg, u[:2], u[2:4]); pg.wait_for_timeout(700)
    raise AssertionError('the drill did not end')


with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}, device_scale_factor=2); ctx.route('https://api.chess.com/**', chesscom)
    pg = ctx.new_page(); hook(pg)
    pg.goto(URL + '#course'); pg.wait_for_timeout(800)
    assert pg.evaluate("[Review.on(), Review.can()]") == [True, True], 'the house playbook reads its own account'

    # ---- the first check: the newest three games, the oldest two left out
    pg.wait_for_function("(Prog.d.rg || {}).chk > 0", timeout=20000)
    ids = pg.evaluate("Review.list().map(R => [R.opp, R.me, R.by, R.at])"); print('kept:', ids)
    assert [x[0] for x in ids] == ['rook_lover', 'knightmare', 'queenside'], ids
    assert ids[0][1:] == ['b', 'opp', 2] and ids[1][1:] == ['w', 'me', 6] and ids[2][1:] == ['w', 'opp', 5], ids
    # the coach: the game that left the book by the player's own move comes first, with the drill on its button
    coach = ' '.join(pg.evaluate("(document.querySelector('#coach .cbub') || {}).innerText || ''").split()); print('coach:', coach[:200])
    assert 'You left your book' in coach and 'Against knightmare, move 4: you played' in coach and 'Your book:' in coach, coach
    assert not re.search(r'\b[a-h][1-8]\b', coach.replace('f7', '').replace('f2', '')), 'no squares in what the coach says'
    kid = pg.evaluate("Review.list()[1].id")
    assert pg.evaluate("[...document.querySelectorAll('#coach [data-cgo]')].map(b => [b.dataset.cgo.split(':')[0], b.innerText.trim()])") == [['rvb', 'Drill the line'], ['last', 'See the game']]
    pg.click('#coach [data-cgo^="rvb:"]'); pg.wait_for_timeout(900)
    st = pg.evaluate("[S.view, S.drill.kind, S.drill.rv, SIDE, S.drill.s0]"); print('the coach starts the line:', st)
    assert st == ['drill', 'line', kid, 'w', 0], st
    assert pg.evaluate("!document.querySelector('#coach .cbub')"), 'and says nothing while it is played'
    # left alone: Train's page has it as its first card, the review's other spots one row under the cards, and the
    # coach doesn't say it again there
    pg.evaluate("S.drill = S.drillState = null; Train.leave(); go('drill')"); pg.wait_for_timeout(700)
    cue = ' '.join(pg.inner_text('.trncard.k-last').split()); print('train page:', cue[:200])
    assert 'your last game' in cue.lower() and 'Against knightmare, move 4' in cue and pg.locator('.trncard').first.get_attribute('class').find('k-last') >= 0, cue
    assert 'Your last games' in pg.inner_text('#trRv'), 'the other spots from the last games: one row, to Your games'
    coach = ' '.join(pg.evaluate("(document.querySelector('#coach .cbub') || {}).innerText || ''").split()); print('coach on the Train page:', coach[:160])
    assert 'left your book' not in coach, 'the card says it: the coach does not'
    pg.evaluate("Coach.hush()")
    pg.click('.trncard.k-last'); pg.wait_for_timeout(900)
    st = pg.evaluate("[S.view, !!S.drill.tr, S.trs.rv, S.trs.mode === undefined, !!S.drill.guided, SIDE]"); print('the card starts a session:', st)
    assert st == ['drill', True, kid, True, False, 'w'], st     # from memory: no Learn, only a move that needs it is shown first
    bk = pg.evaluate("Review.bookLine(Review.get(S.trs.rv)).bk")
    assert pg.evaluate(f"Train.through({bk}).includes(S.trs.ids[0])"), 'it starts with a branch through the move the game missed'
    pg.evaluate("Train.leave()"); pg.wait_for_timeout(300)
    assert pg.evaluate("[S.view, !!S.drill, !!S.tr]") == ['drill', False, False], 'back to the page the card was on'
    pg.evaluate(f"Review.drillBook('{kid}')"); pg.wait_for_timeout(900)
    assert pg.evaluate("[S.view, S.drill.kind, S.drill.rv]") == ['drill', 'line', kid]
    pg.screenshot(path=out + 'rv_bookdrill.png')
    pg.evaluate("S.drill = S.drillState = null; S.gseg = 'games'; go('games')"); pg.wait_for_timeout(600)
    assert pg.evaluate("[S.view, S.gseg]") == ['games', 'games']
    # the engine's part: the answer to the new move, then the first costly move in each game
    pg.wait_for_function("Review.list().every(R => R.mk !== undefined && (R.by !== 'opp' || R.ln))", timeout=240000)
    revs = pg.evaluate("Review.list().map(R => ({opp: R.opp, ln: R.ln, mk: R.mk && [R.mk.k, R.mk.best, R.mk.loss]}))"); print('engine part:', revs)
    assert len(revs[0]['ln']) >= 3 and revs[2]['mk'] and revs[2]['mk'][0] == 12, revs
    pg.screenshot(path=out + 'rv_list.png', full_page=True)

    cards = pg.locator('.rvcard')
    t0 = ' '.join(cards.nth(0).inner_text().split()); print('card 1:', t0[:300])
    assert 'Move 2: White left your book' in t0 and 'Best answer:' in t0, t0
    t1 = ' '.join(cards.nth(1).inner_text().split()); print('card 2:', t1[:300])
    assert 'Move 4: you left your book' in t1 and 'Your book:' in t1 and 'Drill your line' in t1, t1
    t2 = ' '.join(cards.nth(2).inner_text().split()); print('card 3:', t2[:400])
    assert 'Move 7: the first costly move' in t2 and 'Better:' in t2, t2
    assert not re.search(r'\b[a-h][1-8]\b', ' '.join([t0, t1, t2]).replace('f7', '').replace('f2', '')), 'no squares in the words'

    # ---- Drill it: White's new move, the engine's answer from the position in the game
    cards.nth(0).locator('[data-rvd$=":o"]').click(); pg.wait_for_timeout(260)
    # the game's moves up to the spot are played in first, and once they are in the keys go back through them
    lead = pg.evaluate("[!!S.drill.intro, S.drill.pv, Past.seq(S.drill).length - 1, Review.spot(Review.get(S.drill.rid), S.drill.part)]"); print('the moves that led to the spot:', lead)
    assert lead[0] and lead[1] is not None and lead[2] == lead[3] and lead[2] >= 2, lead
    pg.wait_for_function("S.drill && !S.drill.intro && S.drill.pv === undefined", timeout=6000); pg.wait_for_timeout(500)
    assert pg.evaluate("[S.view, S.drill.kind, S.drill.part, SIDE, FLIP]") == ['drill', 'rv', 'o', 'b', True]
    pg.wait_for_function("S.drill && !S.drill.busy", timeout=6000); i0 = pg.evaluate('S.drill.i')
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(200); assert pg.evaluate("[S.drill.pv, document.getElementById('db').classList.contains('past')]") == [pg.evaluate('Past.seq(S.drill).length') - 2, True]
    pg.keyboard.press('End'); pg.wait_for_timeout(200); assert pg.evaluate("[S.drill.pv === undefined, S.drill.i]") == [True, i0]
    assert pg.evaluate("!document.querySelector('.today, .trnpage')"), 'the drill board and its panel, nothing else'
    pg.screenshot(path=out + 'rv_drill.png')
    play_rv(pg, slip=True)
    done = ' '.join(pg.inner_text('#dpanel').split()); print('done:', done[:160]); assert '1 slip' in done
    pg.click('#rvAgain'); pg.wait_for_timeout(700); play_rv(pg)
    assert 'Clean run' in pg.inner_text('#dpanel')
    assert pg.evaluate("Review.list()[0].d.o.slice(0, 2)") == [2, 1], 'the runs are kept with the review'
    # the finished drill steps back through the whole game, from move one, under its board
    at = pg.evaluate("(() => { const R = Review.get(S.drill.rid), a = drillAt(S.drill); return [a.i, a.n, Review.spot(R, S.drill.part) + S.drill.moves.length, document.querySelectorAll('#dctl .ctl').length]; })()")
    print('steps through the finished review drill:', at); assert at[0] == at[1] == at[2] and at[3] == 4, at
    pg.click('#dctl [data-dv="-1"]'); pg.wait_for_timeout(300); pg.keyboard.press('Home'); pg.wait_for_timeout(300)
    assert pg.evaluate("[drillAt(S.drill).i, drillAt(S.drill).fen === START_FEN]") == [0, True]
    pg.keyboard.press('End'); pg.wait_for_timeout(300); assert pg.evaluate("drillAt(S.drill).end")
    pg.click('#rvBack'); pg.wait_for_timeout(600)
    assert pg.evaluate("[S.view, S.gseg]") == ['games', 'games']

    # ---- the player left the book: the book's own line from move one, and the Sandbox from that position
    pg.locator('.rvcard').nth(1).locator('[data-rvb]').click(); pg.wait_for_timeout(900)
    st = pg.evaluate("[S.view, S.drill.kind, SIDE, S.drill.s0, LINES[S.drill.id].n.slice(1, 8).map(i => N[i].u).join(' ')]"); print('book line:', st)
    assert st[:4] == ['drill', 'line', 'w', 0] and st[4].startswith('e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 f3g5'), st
    # played clean: the game's spot is done, the pointer and the reminder are gone
    assert pg.evaluate("Review.left().map(R => R.opp)") == ['knightmare']
    play_line(pg)
    done = ' '.join(pg.inner_text('#dpanel').split()); print('book line done:', done[:140])
    assert pg.evaluate("Review.list()[1].d.o.slice(0, 2)") == [1, 1] and pg.evaluate("Review.left().length") == 0, 'the clean run is kept with the game'
    assert pg.evaluate("[...document.querySelectorAll('#dpanel .lesson-actions .btn')].map(b => b.innerText.trim())")[:2] == ['Back to your games', 'Again']
    pg.click('#dRvBack'); pg.wait_for_timeout(600)
    assert pg.evaluate("[S.view, S.gseg]") == ['games', 'games']
    pg.evaluate("S.drill = S.drillState = null; go('drill')"); pg.wait_for_timeout(500)
    print('train page after:', pg.locator('.trncard').all_inner_texts()[:3])
    assert pg.locator('.trncard.k-last').count() == 0 and pg.locator('#trRv').count() == 1, 'drilled clean: the card is gone, the other spots are still a row'
    pg.evaluate("S.gseg = 'games'; go('games')"); pg.wait_for_timeout(500)
    pg.evaluate("S.drill = S.drillState = null; S.gseg = 'games'; go('games')"); pg.wait_for_timeout(600)
    pg.locator('.rvcard').nth(1).locator('[data-rvs]').click(); pg.wait_for_timeout(1400)
    st = pg.evaluate("[S.view, S.drill.kind, N[S.drill.from].u, ply(S.drill.from)]"); print('sandbox from the position:', st)
    assert st == ['sandbox', 'sb', 'g8f6', 6], st

    # ---- the first costly move: drill the better move
    pg.evaluate("S.drill = S.sbState = null; S.gseg = 'games'; go('games')"); pg.wait_for_timeout(600)
    pg.locator('.rvcard').nth(2).locator('[data-rvd$=":m"]').click(); pg.wait_for_timeout(900)
    assert pg.evaluate("[S.drill.kind, S.drill.part, S.drill.no]") == ['rv', 'm', 7]
    play_rv(pg); assert 'Clean run' in pg.inner_text('#dpanel')

    # ---- after a reload: everything kept, nothing to work out again
    pg.reload(); pg.wait_for_timeout(1200)
    keep = pg.evaluate("Review.list().map(R => [R.opp, !!R.ln, R.mk === undefined ? 'none' : !!R.mk, R.d ? Object.keys(R.d).sort().join() : ''])"); print('after a reload:', keep)
    assert keep == [['rook_lover', True, keep[0][2], 'o'], ['knightmare', False, keep[1][2], 'o'], ['queenside', True, True, 'm']], keep

    # ---- a new game comes in, the oldest goes
    games['list'] = [G_NEW] + games['list']
    pg.evaluate("S.gseg = 'games'; go('games')"); pg.wait_for_timeout(500)
    pg.click('#rvGo'); pg.wait_for_function("Review.list()[0].opp === 'latecomer'", timeout=20000)
    print('after the next check:', pg.evaluate("Review.list().map(R => R.opp)"))
    assert pg.evaluate("Review.list().map(R => R.opp)") == ['latecomer', 'rook_lover', 'knightmare'] and pg.evaluate("Prog.d.rg.g.length") == 3

    # ---- a game pasted in, by someone else: which side?
    pg.click('.rvpaste summary') if not pg.evaluate("document.querySelector('.rvpaste').open") else None
    pg.fill('#rvPgn', G_PASTE); pg.click('#rvAdd'); pg.wait_for_timeout(400)
    assert pg.locator('[data-rvside]').count() == 2, 'neither player is the account: the page asks'
    pg.click('[data-rvside="b"]'); pg.wait_for_timeout(500)
    top = pg.evaluate("[Review.list()[0].opp, Review.list()[0].me, Review.list()[0].src, Review.list().length]"); print('pasted:', top)
    assert top == ['strangerA', 'b', 'paste', 3], top
    pg.evaluate("document.querySelector('.rvpaste').open = true")
    pg.fill('#rvPgn', 'not a game'); pg.click('#rvAdd'); pg.wait_for_timeout(300)
    assert "doesn't look like a game" in pg.inner_text('.rvpaste')

    # ---- a phone in dark mode
    ph = b.new_context(viewport={'width': 390, 'height': 844}, color_scheme='dark'); ph.route('https://api.chess.com/**', chesscom)
    q = ph.new_page(); hook(q); q.goto(URL + '#games'); q.wait_for_timeout(800)
    q.evaluate(f"Prog.d.rg = {json.dumps(pg.evaluate('Prog.d.rg'))}; Prog.d.rg.chk = Date.now(); S.gseg = 'games'; go('games')"); q.wait_for_timeout(700)
    assert q.evaluate('document.documentElement.scrollWidth') <= 390, 'no sideways scroll on a phone'
    # a game read from the site carries its link: a target like every other thing tapped on a phone
    small = q.evaluate("""(() => { Prog.d.rg.g.forEach(R => R.url = 'https://www.chess.com/game/live/1'); renderGames();
      return [...document.querySelectorAll('#view button, #view a, #view summary')].map(e => [e.className || e.textContent.trim().slice(0, 20), e.getBoundingClientRect()]).filter(x => x[1].width && (x[1].height < 40 || x[1].width < 40)).map(x => [x[0], Math.round(x[1].width), Math.round(x[1].height)]); })()""")
    assert q.locator('.rvh a').count() == 3 and not small, ('under 40 on a phone', small)
    q.screenshot(path=out + 'rv_phone.png', full_page=True)
    ph.close()

    # ---- a check that ends on Your games says nothing there (the dot on Games does); the coach says it on the next page
    c2 = b.new_context(viewport={'width': 1280, 'height': 900}); c2.route('https://api.chess.com/**', chesscom)
    q = c2.new_page(); hook(q); q.goto(URL + '#games'); q.wait_for_function("(Prog.d.rg || {}).chk > 0", timeout=20000); q.wait_for_timeout(500)
    assert q.evaluate("[S.view, Review.left().length > 0, !/left your book/i.test((document.querySelector('#coach .cbub') || {}).innerText || '')]") == ['games', True, True], 'the dashboard is not talked over'
    q.evaluate("go('course')"); q.wait_for_timeout(600)
    assert 'You left your book' in q.evaluate("(document.querySelector('#coach .cbub') || {}).innerText || ''"), 'said once the player is somewhere else'
    c2.close()
    b.close()
site.stop()
print('ERRORS:', errors)
assert not errors, errors
print('review checks passed')
