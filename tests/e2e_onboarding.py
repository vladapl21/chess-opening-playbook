"""A new visitor, start to finish: the welcome screen, locked sections, the sandbox, games in (by username against a
stubbed chess.com, and by PGN file), the reading screen, findings, the would-you-rather cards and the personal playbook.
The games are the ones in data/games, read as if they belonged to a new player. Then every way an account once stayed
locked after its chess account was named: a few games, none, only bullet, a site that can't be reached, games that
can't be read, a visit left half-way. Each one ends in a playbook with nothing locked."""
import json, re
from pathlib import Path
from playwright.sync_api import sync_playwright
from e2e_white import launch, out
from serve import Site
# the website's own page, over local HTTP: headless Chromium sometimes drops a file:// page's storage across a scripted reload
site = Site(docs=True); URL = site.start()
ROOT = Path(__file__).resolve().parents[1]
errors = []


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text and '404' not in m.text and '503' not in m.text and 'reading the games failed' not in m.text else None)


def games_of(name):
    """The PGN file split into games, as chess.com's API would return them."""
    text = (ROOT / 'data' / 'games' / name).read_text()
    return ['[Event ' + g for g in text.split('[Event ')[1:]]


with sync_playwright() as p:
    b = launch(p, house=False)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); hook(pg)
    # a stand-in for chess.com's public API: two monthly archives for one player, 404 for anyone else
    v1, v2 = games_of('vladapl_1.pgn'), games_of('vladapl_2.pgn')
    as_json = lambda gs: json.dumps({'games': [{'rules': 'chess', 'time_class': 'blitz', 'pgn': g} for g in gs]})
    def api(route):
        u = route.request.url
        if '/player/vladapl/games/archives' in u: route.fulfill(status=200, content_type='application/json', body=json.dumps({'archives': ['https://api.chess.com/pub/player/vladapl/games/2026/09', 'https://api.chess.com/pub/player/vladapl/games/2026/10']}))
        elif u.endswith('/2026/09'): route.fulfill(status=200, content_type='application/json', body=as_json(v1))
        elif u.endswith('/2026/10'): route.fulfill(status=200, content_type='application/json', body=as_json(v2))
        else: route.fulfill(status=404, content_type='application/json', body='{}')
    ctx.route('https://api.chess.com/**', api)

    pg.goto(URL); pg.wait_for_timeout(1000)
    assert pg.evaluate('[PERSONA, S.view]') == ['new', 'start']
    assert pg.locator('.tabs button.lock').count() == 7 and 'lock' not in (pg.get_attribute('.tabs [data-view="sandbox"]', 'class') or '')
    w0 = pg.inner_text('.whero'); assert 'built from your own games' in w0 and not any(x in w0 for x in ('150', '200', '50 games', 'Get your playbook', "Hi, I'm")), w0
    assert pg.locator('.wbub, .lockcard').count() == 0 and pg.locator('.wcard .oname').count() == 1 and pg.locator('.steps3 li').count() == 3, 'the welcome shows the product, not a motto'
    assert pg.is_hidden('#meBtn') and pg.is_hidden('#drillDot'), 'no streak or drill mark before there is anything to drill'
    pg.screenshot(path=out + 'o_start.png', full_page=True)
    for v in ('course', 'drill', 'quizzes', 'games', 'social', 'shop'):
        pg.click(f'.tabs [data-view="{v}"]'); pg.wait_for_timeout(250)
        assert pg.locator('.plocked').count() == 1 and pg.locator('#view .urow, #view .rtile, #view .mrow').count() == 0, v
    pg.screenshot(path=out + 'o_locked.png')
    assert pg.evaluate("(location.hash = '#line.setup', 1)") and True
    pg.reload(); pg.wait_for_timeout(800)
    assert pg.evaluate('S.view') == 'start' and pg.locator('#view .movecard, #view .lhead').count() == 0, 'a deep link into a lesson lands on the welcome screen'
    # the sandbox works without games
    pg.click('.tabs [data-view="sandbox"]'); pg.wait_for_timeout(500)
    assert pg.evaluate('S.view') == 'sandbox' and pg.locator('#sbpanel').count() == 1
    print('coach in the sandbox:', pg.inner_text('#coach .cbub').replace('\n', ' | ')[:120])
    pg.screenshot(path=out + 'o_sandbox.png')
    pg.click('.brand'); pg.wait_for_timeout(300); assert pg.evaluate('S.view') == 'start'

    # games in by username: unknown name, then a real one
    pg.click('[data-pgo="setup"]'); pg.wait_for_timeout(300)
    pg.screenshot(path=out + 'o_setup.png', full_page=True)
    pg.fill('#uname', 'nobody_here'); pg.click('#uform button[type=submit]'); pg.wait_for_timeout(600)
    print('unknown player:', pg.inner_text('.pmsg')); assert 'no player called' in pg.inner_text('.pmsg')
    assert not any(x in pg.inner_text('#view') for x in ('150', '200')), 'no game counts on the connect screen'
    # this player has a hundred games. A bar of two hundred once turned them away ("Not enough games yet") and left every
    # section locked: the games are read whatever their number, and nothing on the way says a count
    pg.fill('#uname', 'VladAPL'); pg.click('#uform button[type=submit]'); pg.wait_for_timeout(900)
    assert pg.evaluate('S.view') == 'reading', pg.evaluate('S.view')
    pg.wait_for_timeout(1500); pg.screenshot(path=out + 'o_reading.png')
    pg.wait_for_function("S.view === 'findings'", timeout=60000); pg.wait_for_timeout(400)
    me = pg.evaluate("({state: Prog.d.me.state, n: Prog.d.me.P.n, user: Prog.d.me.P.user, src: Prog.d.me.src, rating: Prog.d.me.P.rating, leaks: Prog.d.me.P.leaks.length})")
    print('profile:', me); assert me['state'] == 'new' and me['n'] == 100 and me['user'] == 'vladapl' and me['src']['site'] == 'chess.com' and me['rating'] > 800   # the one bullet game fills up a small set
    assert pg.evaluate("Prog.d.me.short") is None
    pg.screenshot(path=out + 'o_findings.png', full_page=True)
    assert pg.locator('.tiles .tile').count() == 4 and pg.locator('.brow').count() >= 3 and pg.locator('.leak').count() >= 1
    pg.reload(); pg.wait_for_timeout(800)   # the profile is kept, and the visit comes back to where it was
    assert pg.evaluate('S.view') == 'findings'
    # a tab still locked says which step is left, and its button goes there (it once said Connect your account again)
    pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(300)
    lk = pg.inner_text('.plocked'); print('locked with the games read:', lk.replace('\n', ' | ')); assert 'Pick your lines' in lk and 'Connect your account' not in lk
    pg.click('.plocked [data-pgo]'); pg.wait_for_timeout(300); assert pg.evaluate('S.view') == 'findings'
    pg.evaluate("go('start')"); pg.wait_for_timeout(300); assert pg.locator('.whero [data-pgo="findings"]').count() == 1; pg.click('.whero [data-pgo="findings"]'); pg.wait_for_timeout(300)

    # would you rather
    pg.click('[data-pgo="choices"]'); pg.wait_for_timeout(500)
    n = pg.evaluate('Product.shown().length'); kinds = pg.evaluate('Product.shown().map(c => c.id)'); print('cards:', kinds)
    assert 'blackSic' not in kinds and 'blackSic' in pg.evaluate('Product.cards.map(c => c.id)'), 'which Sicilian? is asked only once the Sicilian is picked'
    assert 'blackD4' in kinds and kinds[-2:] == ['order', 'depth'], kinds   # this player met the d-pawn with something the library lacks
    assert kinds[:2] == ['white', 'blackE4'], kinds                          # the library has two first moves for White and two answers to the e-pawn, so both are asked too
    txt = pg.inner_text('.wyr'); assert 'You play this' in txt and 'Being written' not in txt and pg.locator('.wyr .pdots i').count() == n, txt[:300]
    for k in range(n):
        q = pg.evaluate('Product.shown()[Product.ci]')
        if q['id'] == 'blackE4':   # the second step: pick the Sicilian and the next card asks which one; Back, and another pick, take it away again
            sic = next(i for i, o in enumerate(q['opts']) if o['id'] == 'sicilian'); pg.click(f'.duo .wopt >> nth={sic}'); pg.wait_for_timeout(900)
            q2 = pg.evaluate('Product.shown()[Product.ci]'); txt = pg.inner_text('.wyr')
            assert q2['id'] == 'blackSic' and [o['id'] for o in q2['opts']] == ['kan', 'dragon'] and all(o['ready'] for o in q2['opts']), q2
            assert 'Which Sicilian' in txt and 'Dragon' in txt and 'Kan' in txt and pg.locator('.wyr .pdots i').count() == n + 1, txt[:200]
            pg.screenshot(path=out + 'o_choice_second.png', full_page=True)
            pg.click('[data-cback]'); pg.wait_for_timeout(500); assert pg.evaluate('Product.shown()[Product.ci].id') == 'blackE4'
        if q['id'] == 'blackE4':   # five systems on one card: a grid on a wide screen, none cut off or over another, and stacked on a phone
            assert [o['id'] for o in q['opts']] == ['e5', 'sicilian', 'caro', 'scandi', 'french'] and all(o['ready'] for o in q['opts']), q['opts']
            pg.wait_for_timeout(900)   # the cards pop in
            bx = [b_.bounding_box() for b_ in pg.locator('.duo .wopt').all()]; pg.screenshot(path=out + 'o_choice_four.png', full_page=True)
            assert len(bx) == 5 and max(b_['y'] for b_ in bx) - min(b_['y'] for b_ in bx) < 4 and all(bx[i]['x'] + bx[i]['width'] <= bx[i + 1]['x'] for i in range(4)) and bx[4]['x'] + bx[4]['width'] <= 1280, bx
            assert pg.locator('.duo.many .or').count() and not pg.locator('.duo.many .or').first.is_visible(), 'no "or" between five'
            pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(400)
            xs = [b_.bounding_box()['x'] for b_ in pg.locator('.duo .wopt').all()]
            assert pg.evaluate('document.documentElement.scrollWidth') <= 390 and max(xs) - min(xs) < 4, xs
            pg.screenshot(path=out + 'o_choice_four_phone.png', full_page=True); pg.set_viewport_size({'width': 1280, 'height': 900}); pg.wait_for_timeout(300)
        if q['id'] == 'blackD4':
            pg.screenshot(path=out + 'o_choice_system.png', full_page=True)
            txt = pg.inner_text('.wyr'); assert 'Being written' not in txt and 'You play this' in txt   # every system on the cards is written
            assert [o['id'] for o in q['opts']][0] == 'qgd' and len(q['opts']) == 3 and all(o['ready'] for o in q['opts']), q['opts']
        # take the system the books were first written for; first option for the style cards
        pick = next(i for i, o in enumerate(q['opts']) if o['id'] in ('e4', 'e5', 'slav')) if q['kind'] == 'system' else 0
        pg.click(f'.duo .wopt >> nth={pick}'); pg.wait_for_timeout(350)
        if k == n - 2: pg.screenshot(path=out + 'o_choice_style.png')
    assert pg.evaluate('[S.view, Prog.d.me.state, Prog.d.me.picks.white, Prog.d.me.picks.blackD4, Prog.d.me.picks.order, Prog.d.me.picks.depth]') == ['built', 'ready', 'e4', 'slav', 'leaks', 'core']
    pg.screenshot(path=out + 'o_built.png')
    pg.click('[data-open]'); pg.wait_for_timeout(1500)

    # the personal playbook
    st = pg.evaluate("({persona: PERSONA, view: S.view, units: COURSE.map(U => U.id), locks: document.querySelectorAll('.tabs button.lock').length, why: COURSE.find(U => U.kind !== 'skill').why, kick: COURSE[0].kicker})")
    print('course order:', st['units'][:6], '|', st['kick'], '|', st['why'][:90])
    assert st['persona'] == 'ready' and st['view'] == 'course' and st['locks'] == 0 and 'You met this in' in st['why'] and len(st['units']) == 17
    assert st['units'].index('threats') == 2 and st['units'] != ['w-italian', 'b-slav'] + st['units'][2:], 'the order comes from the games'
    pg.screenshot(path=out + 'o_course.png', full_page=True)
    foot = pg.inner_text('#foot'); print('footer:', foot.replace('\n', ' | '))
    assert '©' in foot and 'playbook,' not in foot and 'study' not in foot and 'Stockfish' not in foot   # the copyright only
    assert pg.is_visible('#meBtn') and pg.is_visible('#drillDot'), 'the streak chip and the drill mark come with a playbook'
    pg.evaluate("go('learn')"); pg.wait_for_timeout(400)
    assert pg.locator('.chnav [data-ch]').count() >= 5 and pg.locator('.changes').count() == 0 and pg.evaluate('tabOf(S.view)') == 'games'
    # Your games is a dashboard. Its numbers are the games the playbook was made from (the history of the account is read
    # on top of them later: held back here, so the page is the profile's); then the openings, every one in the playbook
    # for both colours, with where the book is left; then the games; then the recap
    pg.evaluate("Dash.held = true"); pg.click('.tabs [data-view="games"]'); pg.wait_for_timeout(500)
    n_open = pg.evaluate('BOOKS.w.chapters.length + BOOKS.b.chapters.length'); P = pg.evaluate("({n: Product.me().P.n, w: Product.me().P.all.w})")
    assert pg.evaluate("[S.gseg, Dash.fold().src, Dash.fold().n, Dash.fold().all[1]]") == ['over', 'profile', P['n'], P['w']]
    assert [x.get_attribute('data-gseg') for x in pg.locator('[data-gseg]').all()] == ['over', 'open', 'games', 'recap']
    assert pg.locator('.dtiles li').count() >= 3 and pg.locator('.dcoach .adv, .dcoach .rcnone').count() >= 1 and pg.locator('.xsec').count() >= 5 and pg.locator('.drange').count() == 0, 'the tiles, the coach, the parts read from the games; no range without the months'
    assert pg.inner_text('.dtiles li >> nth=0').split()[1] == str(P['n'])
    assert pg.locator('[data-gseg="recap"]').count() == 1 and pg.evaluate('Recap.aid()') == 'chess.com:vladapl', 'the monthly recap reads the account the playbook was built from'
    pg.screenshot(path=out + 'o_games_over.png', full_page=True)
    pg.click('[data-gseg="open"]'); pg.wait_for_timeout(300)
    assert pg.locator('button.dop').count() == n_open and pg.locator('.gtable').count() == 0
    assert pg.locator('.dop.unmet').count() == n_open - pg.evaluate("Object.keys(Product.me().P.white.systems).filter(id => BOOKS.w.chapters.some(c => c.id === id)).length + Object.keys(Product.me().P.black.systems).filter(id => BOOKS.b.chapters.some(c => c.id === id)).length")
    pg.screenshot(path=out + 'o_games.png', full_page=True)
    assert pg.locator('.dashb .leaks .leak').count() >= 2
    print('first leak:', pg.inner_text('.leaks .leak >> nth=0').replace('\n', ' | ')[:170])
    pg.click('.leaks [data-leak] >> nth=0'); pg.wait_for_timeout(500)
    assert pg.evaluate('S.view') == 'study', 'a leak opens its lesson'
    pg.click('.tabs [data-view="games"]'); pg.wait_for_timeout(300); pg.click('[data-gseg="games"]'); pg.wait_for_timeout(300)
    assert pg.locator('#rvList').count() == 1 and pg.locator('.grow:visible').count() == 0
    pg.click('[data-gfold="recent"] > summary'); pg.wait_for_timeout(300); assert pg.locator('.grow:visible').count() == 40
    pg.screenshot(path=out + 'o_games_recent.png', full_page=True)
    # no text about the house player's games is left anywhere in either book
    left = pg.evaluate("['w','b'].flatMap(s => BOOKS[s].nodes.filter(n => n.t && PERS.test(n.t)).map(n => n.t).concat(BOOKS[s].lessons.filter(l => PERS.test(l.why || '')).map(l => l.why)))")
    print('personal sentences left:', len(left), left[:2]); assert not left
    notation = pg.evaluate("(() => { let t = ''; for (const g of ['over', 'open', 'games']){ S.gseg = g; go('games'); t += document.getElementById('view').innerText; } return (t.match(/\\b[KQRBN]?x?[a-h][1-8]\\b/g) || []).filter(x => x !== 'f7' && x !== 'f2'); })()")
    print('notation on the games page:', notation); assert not notation
    pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(300); assert pg.evaluate("S.dfilter.pri") == 'core'

    # phone: every step, no sideways scroll; and a PGN file instead of a username
    c2 = b.new_context(viewport={'width': 390, 'height': 844}); ph = c2.new_page(); hook(ph); ph.goto(URL); ph.wait_for_timeout(900)
    wide = lambda tag: (lambda w: (print('  phone', tag, w), w)[1])(ph.evaluate('document.documentElement.scrollWidth'))
    assert wide('start') <= 390; ph.screenshot(path=out + 'o_phone_start.png', full_page=True)
    ph.click('.tabs [data-view="drill"]'); ph.wait_for_timeout(300); assert wide('locked') <= 390
    ph.evaluate("go('setup')"); ph.wait_for_timeout(300); assert wide('setup') <= 390
    assert ph.evaluate("Math.round(document.querySelector('[data-nogames]').getBoundingClientRect().height)") >= 40, 'the way in without games is a target on a phone'
    ph.set_input_files('#pgnFile', str(ROOT / 'data' / 'games' / 'aqua_alpaca.pgn')); ph.wait_for_timeout(600)
    assert ph.evaluate('S.view') == 'reading', ph.inner_text('#view')[:200]
    assert wide('reading') <= 390; ph.screenshot(path=out + 'o_phone_reading.png')
    ph.wait_for_function("S.view === 'findings'", timeout=60000); ph.wait_for_timeout(300)
    assert ph.evaluate("[Prog.d.me.P.user, Prog.d.me.P.n, Prog.d.me.src.site]") == ['aqua_alpaca', 50, 'pgn']   # the seven bullet games fill up a small set
    assert wide('findings') <= 390; ph.screenshot(path=out + 'o_phone_findings.png', full_page=True)
    ph.click('[data-pgo="choices"]'); ph.wait_for_timeout(400); assert wide('choices') <= 390; ph.screenshot(path=out + 'o_phone_choice.png', full_page=True)
    # twenty games in a file are read like any others
    c3 = b.new_context(viewport={'width': 1280, 'height': 900}); q = c3.new_page(); hook(q); q.goto(URL + '#setup'); q.wait_for_timeout(800)
    small = ROOT / 'tests' / 'out' / 'few.pgn'; small.write_text(''.join(games_of('aqua_alpaca.pgn')[:20]))
    q.set_input_files('#pgnFile', str(small)); q.wait_for_function("S.view === 'findings'", timeout=60000)
    print('twenty games in a file:', q.evaluate('Prog.d.me.P.n')); assert q.evaluate('Prog.d.me.P.n') == 20 and q.locator('.pshort').count() == 0
    c3.close()

    # ---- nobody with an account and a chess account named stays locked
    def of(name, who, tc=None):
        gs = ['[Event ' + g for g in (ROOT / 'data' / 'games' / name).read_text().replace('vladapl', who).split('[Event ')[1:]]
        return [re.sub(r'\[TimeControl "[^"]*"\]', f'[TimeControl "{tc}"]', g) for g in gs] if tc else gs
    players = {'fewgames': ('blitz', of('vladapl_1.pgn', 'fewgames')[:12]), 'nogames': ('blitz', []), 'bulletonly': ('bullet', of('vladapl_2.pgn', 'bulletonly', '60')[:30]), 'onegame': ('blitz', of('vladapl_1.pgn', 'onegame')[:1])}
    net = {'down': False, 'flaky': 0, 'hits': 0}
    def api2(route):
        u = route.request.url; net['hits'] += 1
        if net['down']: return route.abort()
        if net['flaky'] > 0: net['flaky'] -= 1; return route.fulfill(status=503, content_type='application/json', body='{}')
        for who, (tc, gs) in players.items():
            if f'/player/{who}/games/archives' in u: return route.fulfill(status=200, content_type='application/json', body=json.dumps({'archives': [f'https://api.chess.com/pub/player/{who}/games/2026/10'] if gs else []}))
            if f'/player/{who}/games/2026/10' in u: return route.fulfill(status=200, content_type='application/json', body=json.dumps({'games': [{'rules': 'chess', 'time_class': tc, 'pgn': g} for g in gs]}))
        route.fulfill(status=404, content_type='application/json', body='{}')
    def fresh():
        c = b.new_context(viewport={'width': 1280, 'height': 900}); c.route('https://api.chess.com/**', api2); x = c.new_page(); hook(x)
        x.goto(URL); x.wait_for_timeout(900); x.evaluate('Importer.wait = 30'); return c, x
    def connect(x, name): x.evaluate("go('setup')"); x.wait_for_timeout(300); x.fill('#uname', name); x.click('#uform button[type=submit]')
    def pick_all(x):
        x.wait_for_function("S.view === 'choices'", timeout=60000); x.wait_for_timeout(300); ids = x.evaluate('Product.shown().map(c => c.id)')
        for _ in range(12):
            if x.evaluate('S.view') != 'choices': break
            x.click('.duo .wopt >> nth=0'); x.wait_for_timeout(450)
        assert x.evaluate('S.view') == 'built', x.evaluate('S.view'); return ids
    def open_all(x, tag):
        """The playbook opens, and no tab of it is locked or empty."""
        x.click('[data-open]'); x.wait_for_timeout(1500)
        assert x.evaluate('PERSONA') == 'ready' and x.evaluate("[...document.querySelectorAll('.tabs button.lock')].length") == 0, tag
        for v in ('course', 'sandbox', 'endings', 'drill', 'mini', 'games', 'social', 'shop'):
            x.evaluate(f"go('{v}')"); x.wait_for_timeout(450)
            assert x.locator('.plocked').count() == 0 and len(x.inner_text('#view')) > 40, (tag, v, x.inner_text('#view')[:200])
        for part in ('open', 'games'): x.evaluate(f"S.gseg = '{part}'; go('games')"); x.wait_for_timeout(250)
        x.evaluate("go('course')"); x.wait_for_timeout(300); u = x.locator('#view [data-unit]').first
        if u.count(): u.click(); x.wait_for_timeout(400); assert x.locator('.plocked').count() == 0, tag
        print(f'  {tag}: a playbook, and every tab opens')
    # a dozen games, the name pasted as the profile's address
    c, x = fresh(); connect(x, 'https://www.chess.com/member/FewGames'); x.wait_for_function("S.view === 'findings'", timeout=60000); x.wait_for_timeout(300)
    assert x.evaluate("[Prog.d.me.P.n, Prog.d.me.P.user, Prog.d.me.state]") == [12, 'fewgames', 'new']
    assert not any(w in x.inner_text('#view') for w in ('Not enough', 'Play some more')); x.screenshot(path=out + 'o_few_findings.png', full_page=True)
    x.click('[data-pgo="choices"]'); ids = pick_all(x); assert ids[:3] == ['white', 'blackE4', 'blackD4'], ids   # the three first choices are asked of everyone
    open_all(x, 'a dozen games'); c.close()
    # an account with no games yet: straight to the picks, and its games are read as they are played
    c, x = fresh(); connect(x, 'nogames'); x.wait_for_function("S.view === 'choices'", timeout=20000); x.wait_for_timeout(300)
    note = x.inner_text('.wyr .pmsg'); print('no games:', note); assert 'No games to read for nogames yet' in note
    x.screenshot(path=out + 'o_none_choices.png', full_page=True)
    ids = pick_all(x); assert ids[:3] == ['white', 'blackE4', 'blackD4'], ids; open_all(x, 'no games')
    x.evaluate("S.gseg = 'over'; go('games')"); x.wait_for_timeout(400); g = x.inner_text('#view'); assert 'No games yet' in g and x.locator('[data-dact="connect"]').count() == 0 and x.evaluate('Recap.aid()') == 'chess.com:nogames', g[:200]
    c.close()
    # only bullet: read from the bullet games. One game is enough to start.
    c, x = fresh(); connect(x, 'bulletonly'); x.wait_for_function("S.view === 'findings'", timeout=60000); assert x.evaluate('Prog.d.me.P.n') == 30; c.close()
    c, x = fresh(); connect(x, 'onegame'); x.wait_for_function("S.view === 'findings'", timeout=60000); x.wait_for_timeout(300); assert x.evaluate('Prog.d.me.P.n') == 1
    x.screenshot(path=out + 'o_one_findings.png', full_page=True); x.click('[data-pgo="choices"]'); pick_all(x); open_all(x, 'one game'); c.close()
    # the site answers badly twice and then well: asked again without a word
    c, x = fresh(); net['flaky'] = 2; h0 = net['hits']; connect(x, 'fewgames'); x.wait_for_function("S.view === 'findings'", timeout=60000); print('a busy site: read after', net['hits'] - h0, 'requests'); c.close()
    # the site can't be reached at all: said so, with a way in all the same; the account is connected later from Your games
    c, x = fresh(); net['down'] = True; connect(x, 'fewgames'); x.wait_for_function("!Product.busy", timeout=20000); x.wait_for_timeout(200)
    msg = x.inner_text('.pmsg'); print('site down:', msg); assert "Couldn't reach chess.com" in msg and 'start without your games' in msg
    x.screenshot(path=out + 'o_down.png', full_page=True)
    x.click('[data-nogames]'); x.wait_for_function("S.view === 'choices'", timeout=20000); x.wait_for_timeout(300); assert x.locator('.wyr .pmsg').count() == 0
    pick_all(x); open_all(x, 'without games'); net['down'] = False
    x.evaluate("S.gseg = 'over'; go('games')"); x.wait_for_timeout(400); assert x.locator('[data-dact="connect"]').count() == 1, x.inner_text('#view')[:200]
    x.screenshot(path=out + 'o_starter_games.png')
    x.click('[data-dact="connect"]'); x.wait_for_timeout(400); v = x.inner_text('#view'); assert 'Step 2 of 3' not in v and 'Pick your coach' not in v and x.locator('[data-nogames]').count() == 0, v[:200]
    x.evaluate('Importer.wait = 30'); x.fill('#uname', 'fewgames'); x.click('#uform button[type=submit]'); x.wait_for_function("S.view === 'findings'", timeout=60000); x.wait_for_timeout(300)
    me = x.evaluate("({n: Prog.d.me.P.n, state: Prog.d.me.state, picks: !!Prog.d.me.picks, site: Prog.d.me.src.site})"); print('connected later:', me)
    assert me == {'n': 12, 'state': 'ready', 'picks': True, 'site': 'chess.com'}, 'the playbook stays a playbook while its games are read'
    x.goto(URL); x.wait_for_timeout(1200); assert x.evaluate('PERSONA') == 'ready' and x.locator('.tabs button.lock').count() == 0; c.close()
    # games that can't be read still end in a playbook
    c, x = fresh(); x.evaluate("(() => { const run = Analyze.run; let n = 0; Analyze.run = function(){ if (!n++) return Promise.reject(new Error('boom')); return run.apply(this, arguments); }; })()")
    connect(x, 'fewgames'); x.wait_for_function("S.view === 'choices'", timeout=20000); x.wait_for_timeout(300)
    note = x.inner_text('.wyr .pmsg'); print('unreadable games:', note); assert "couldn't be read" in note; pick_all(x); open_all(x, 'unreadable games'); c.close()
    b.close()
site.stop()
print('ERRORS:', errors); assert not errors
print('onboarding checks passed')
