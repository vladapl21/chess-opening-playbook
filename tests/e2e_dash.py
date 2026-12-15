"""Your games as a dashboard, with chess.com stubbed by a made-up history (tests/history.py: the house account's own
games over eight months, and a French that loses more than it wins).

- The first visit reads the newest months, then every month before them once; a second visit reads nothing again.
- The overview counts every game: the tiles, the range, a point of rating and a bar for each month, and a bar opens
  that month's recap.
- The coach's read names the opening that is far under the rest and offers the other line the library has; the
  switch is made in Advanced settings with the username, as every switch is. After it the opening keeps its whole
  record, says since when the line is new, and is not judged until games have been played with it.
- An opening's row opens its page, which shows the same record and each lesson's own; a line to work on starts its drill.
- Games holds the last three and, a fold each, the shots and the reviewed games.
- The keys it keeps merge between two copies; nothing swipes sideways on a phone and everything tapped is big enough;
  no notation; the claude.ai copy shows the book's own games and asks nothing of chess.com."""
import json, re, collections
from playwright.sync_api import sync_playwright
from e2e_white import launch, out, ROOT
from serve import Site
import history
site = Site(docs=True); URL = site.start()
errors = []
ART = (ROOT / 'data' / 'build' / 'playbook.html').as_uri()
QUIET = "Review.tried = Date.now() + 864e5"            # the last three games read the same months: hold them back
M = history.make(8); KS = history.months(8); TOTAL = sum(len(v) for v in M.values())
key = lambda ym: f'{ym[0]}-{ym[1]:02d}'
hits, fail = [], {'on': False}
FOLD = "(() => { const T = Dash.fold(); return {src: T.src, n: T.n, all: T.all, per: T.per.length, pts: T.pts.length, fr: T.ch['w:french'] || T.ch['w:frenchx'] || null, own: T.own['w:french'] || T.own['w:frenchx'] || null, adv: Dash.advice(T).map(a => [a.id, a.h, (a.go || []).map(g => g[0])])}; })()"


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text and '503' not in m.text else None)


def games(pg, seg='over'):
    pg.evaluate(f"Coach.hush(); S.gseg = '{seg}'; go('games')"); pg.wait_for_timeout(350); pg.evaluate('Coach.hush()')


with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); history.route(ctx, M, hits, fail)
    pg = ctx.new_page(); hook(pg); pg.goto(URL); pg.evaluate(QUIET); pg.wait_for_timeout(900)

    # ---- the first visit: the newest months, then the rest of the history, each month once
    pg.click('.tabs [data-view="games"]'); pg.wait_for_timeout(200)
    assert pg.evaluate('S.gseg') == 'over' and pg.locator('#dWhen').count() == 1
    pg.wait_for_function("Dash.full() && !Dash.filling && !Recap.busy", timeout=120000); pg.wait_for_timeout(400)
    T = pg.evaluate(FOLD); print('all time:', T['src'], T['n'], T['all'], '| months', T['per'], '| French', T['fr'])
    assert T['src'] == 'months' and T['n'] == TOTAL and T['per'] == 8 and T['pts'] == 8 and sum(T['all'][1:]) == TOTAL
    seen = collections.Counter(re.search(r'games/(.*)$', u).group(1) for u in hits); print('reads:', dict(seen))
    assert seen == collections.Counter({'archives': 1, **{f'{y}/{m:02d}': 1 for y, m in KS}}), 'the list of months once, and each month once'
    st = pg.evaluate("({full: Prog.d.recap.full, ms: Object.values(Prog.d.recap.m).map(x => [x.v, x.fin, Object.keys(x.ls || {}).length, Object.keys(x.bk || {}).length])})")
    assert st['full']['v'] == 3 and st['full']['a'] == 'chess.com:aqua_alpaca' and len(st['ms']) == 8 and all(v == 3 for v, *_ in st['ms']) and sum(1 for _, fin, *_ in st['ms'] if fin) == 7
    assert all(ls > 0 and bk >= 3 for _, _, ls, bk in st['ms']), 'every month keeps its lines and its kinds of game'
    pg.evaluate("go('course')"); pg.wait_for_timeout(300); hits.clear(); pg.reload(); pg.evaluate(QUIET); pg.wait_for_timeout(900); games(pg); pg.wait_for_timeout(1200)
    assert not hits and pg.evaluate(FOLD)['n'] == TOTAL, ('a second visit reads nothing again', hits)

    # ---- the overview: the tiles, the range, the charts
    tiles = [t.replace('\n', ' | ') for t in pg.locator('.dtiles li').all_inner_texts()]; print('tiles:', tiles)
    assert len(tiles) == 3 and tiles[0].split(' | ')[1] == f'{TOTAL:,}' and f"{T['all'][1]} won" in tiles[0] and tiles[1].split(' | ')[1].endswith('%') and 'MOVES IN THE BOOK' in tiles[2]
    # ---- the ratings: a tile for bullet, blitz and rapid, each with its number, its best and its line; the one played
    # most is drawn under them to start with, and a tap on another draws that one. Bullet is rating only: its games are
    # never read for their moves (the games counted above are the blitz and rapid ones)
    RT = history.ratings(M); assert set(RT) == {'bullet', 'blitz', 'rapid'}, set(RT)
    RTS = "(() => { const c = document.querySelector('.drtc'); return {kick: c.querySelector('.kicker').innerText, tiles: [...c.querySelectorAll('.drt')].map(b => [b.dataset.drt, b.getAttribute('aria-pressed'), +b.querySelector('b').innerText, b.querySelector('.rcsub').innerText, !!b.querySelector('.dspark polyline'), b.querySelector('.drth').innerText.trim(), b.getAttribute('aria-label')]), note: c.querySelector('.drtnote').innerText, pts: c.querySelectorAll('.rcchart .rch').length, label: c.querySelector('.rcchart svg').getAttribute('aria-label'), h: Math.round(c.getBoundingClientRect().height)}; })()"
    rt = pg.evaluate(RTS); print('ratings:', rt['tiles'], '|', rt['note'])
    assert rt['kick'].upper() == 'RATINGS' and [t[0] for t in rt['tiles']] == ['bullet', 'blitz', 'rapid'] and [t[5].upper() for t in rt['tiles']] == ['BULLET', 'BLITZ', 'RAPID'], rt
    for tc, pressed, now, sub, spark, _, label in rt['tiles']:
        E = RT[tc]; assert now == E['now'] and sub == (f"best {E['peak']}" if E['peak'] > E['now'] else 'your best') and spark and label.startswith(f"{tc.capitalize()} rating {E['now']}"), (tc, now, sub, E['now'], E['peak'])
    assert [t[1] for t in rt['tiles']] == ['false', 'true', 'false'] and pg.evaluate('Dash.fold().tc') == 'blitz', 'the time control played most is the one drawn'
    assert rt['pts'] == len(RT['blitz']['pts']) and rt['note'] == f"{RT['blitz']['n']:,} rated games" and rt['label'].startswith(f"Blitz rating from {RT['blitz']['pts'][0][1]} "), rt
    assert sum(RT[tc]['n'] for tc in ('blitz', 'rapid')) == TOTAL and pg.evaluate("Dash.fold().n") == TOTAL, 'blitz and rapid games are the ones read; bullet adds none'
    kept = pg.evaluate("(() => { const h = Prog.d.recap.rh; return [h.a, !!h.full, Object.keys(h.m).length, Object.values(h.m).every(m => Object.values(m).every(v => v.length === 3 && v[0] > 0 && v[1] >= v[0] && v[2] > 0))]; })()")
    assert kept == ['chess.com:aqua_alpaca', True, 8, True], ('kept with the progress, a month at a time', kept)
    pg.click('.drt[data-drt="bullet"]'); pg.wait_for_timeout(250); rb = pg.evaluate(RTS)
    assert [t[1] for t in rb['tiles']] == ['true', 'false', 'false'] and rb['pts'] == len(RT['bullet']['pts']) and rb['label'].startswith('Bullet rating from') and pg.evaluate('S.grt') == 'bullet', rb
    assert rb['note'] == f"{RT['bullet']['n']:,} rated games · not read for openings" and rb['h'] == rt['h'], ('the card keeps its height when another rating is picked', rb['note'], rb['h'], rt['h'])
    assert pg.evaluate("Dash.fold().n") == TOTAL and [t.replace('\n', ' | ') for t in pg.locator('.dtiles li').all_inner_texts()] == tiles, 'picking a rating changes nothing else on the page'
    pg.screenshot(path=out + 'd_ratings_bullet.png')
    pg.click('.drt[data-drt="rapid"]'); pg.wait_for_timeout(250); rr = pg.evaluate(RTS)
    assert [t[1] for t in rr['tiles']] == ['false', 'false', 'true'] and rr['pts'] == len(RT['rapid']['pts']) and rr['note'] == f"{RT['rapid']['n']:,} rated games", rr
    pg.keyboard.press('Tab'); pg.evaluate("document.querySelector('.drt[data-drt=\"blitz\"]').focus()"); pg.keyboard.press('Enter'); pg.wait_for_timeout(250)
    assert pg.evaluate("[S.grt, document.querySelector('.drt[aria-pressed=true]').dataset.drt]") == ['blitz', 'blitz'], 'the tiles are buttons: the keyboard picks one too'
    assert pg.locator('.dtiles .wdl i').count() >= 2 and pg.get_attribute('.dtiles .wdl', 'aria-label').startswith(f"{T['all'][1]} won")
    # ---- the parts under the coach's read: every table adds up to the games, with its columns named once over each part
    secs = pg.evaluate("[...document.querySelectorAll('.xsec')].map(d => [d.dataset.xsec, d.open, d.querySelector('summary').innerText.replace(/\\n+/g, ' | ')])"); print('parts:', secs)
    assert [x[0] for x in secs] == ['results', 'style', 'phases', 'clock', 'material', 'habits', 'moves'] and all(x[1] for x in secs) and pg.locator('.dcols').count() == 0
    assert all(len(x[2].split(' | ')) == 2 for x in secs if x[0] != 'moves'), 'each part has its one sentence'
    tabs = pg.evaluate("""[...document.querySelectorAll('.xsec .xt[role=table]')].map(t => [t.getAttribute('aria-label'), [...t.querySelectorAll('.xn b')].reduce((a, b) => a + +b.textContent.replace(/,/g, ''), 0),
      [...t.querySelectorAll('.xn i')].reduce((a, b) => a + parseInt(b.textContent), 0), t.querySelectorAll('.xr').length])""")
    print('tables:', tabs)
    dec = T['all'][1] + T['all'][2]
    assert len(tabs) >= 18 and all(n == (dec if lab == 'How the games were won and lost' else TOTAL) for lab, n, sh, r in tabs), 'every table adds up to the games'
    assert all(97 <= sh <= 103 for lab, n, sh, r in tabs if lab != 'How the games were won and lost'), 'and its shares to a hundred'
    assert pg.evaluate("[...document.querySelectorAll('.xsec[data-xsec=results] .xt[role=table]')[0].querySelectorAll('.xl')].map(e => e.textContent)") == ['White', 'Black']
    assert pg.evaluate("[...document.querySelectorAll('.xsec .xtop .xhd span')].map(e => e.textContent).slice(0, 4)") == ['', 'Games · share', 'Won · drawn · lost', 'Score']
    X = pg.evaluate("(() => { const X = Dash.fold().x; return {n: X.n, clk: X.tb[0], t: X.t, tt: Insight.rows(X, 'tt'), sk: X.sk}; })()"); print('clock:', X['clk'], 'of', X['n'], '| time', X['t'], '| short of time', X['tt'])
    assert X['n'] == TOTAL and X['clk'] == TOTAL and X['tt'][0][0] > 0 and X['tt'][2][0] == 0 and X['sk']['w'] >= 2
    split = pg.evaluate("[...document.querySelectorAll('.xsec[data-xsec=clock] .xsplit')].map(e => [e.querySelector('.xsl').textContent, e.querySelector('.xsn').textContent])"); print('where the time goes:', split)
    assert [x[0] for x in split] == ['Your moves', 'Your time', 'Their time'] and all(98 <= sum(int(v) for v in x[1].rstrip('%').split(' · ')) <= 102 for x in split)
    assert pg.locator('.xsec[data-xsec=habits] .xtiles li').count() >= 9 and 'streak' in pg.inner_text('.xsec[data-xsec=habits]')
    pg.screenshot(path=out + 'd_parts.png', full_page=True)
    # a month kept in the older shape (no sums of its own): the older kinds, each with a row for the games none of its
    # rows held, so it still adds up; the parts come back once every month has them
    pg.evaluate("(() => { const st = Prog.d.recap, k = Object.keys(st.m)[0]; window.__x = st.m[k].x; delete st.m[k].x; Dash._memo = null; renderGames(); })()"); pg.wait_for_timeout(300)
    old = pg.evaluate("[...document.querySelectorAll('.xsec .xt[role=table]')].map(t => [...t.querySelectorAll('.xn b')].reduce((a, b) => a + +b.textContent.replace(/,/g, ''), 0))"); print('the older kinds:', old)
    assert pg.locator('.xsec').count() == 1 and len(old) >= 5 and all(n == TOTAL for n in old), old
    pg.evaluate("(() => { const st = Prog.d.recap, k = Object.keys(st.m)[0]; st.m[k].x = window.__x; Dash._memo = null; renderGames(); })()"); pg.wait_for_timeout(300)
    assert pg.locator('.xsec').count() == 7
    pg.click('[data-drange="3"]'); pg.wait_for_timeout(300); n3 = sum(len(M[k]) for k in KS[:3])
    assert pg.evaluate(FOLD)['n'] == n3 and pg.inner_text('.dtiles li >> nth=0').split('\n')[1] == f'{n3:,}' and pg.get_attribute('[data-drange="3"]', 'aria-pressed') == 'true'
    pg.click('[data-drange="12"]'); pg.wait_for_timeout(300); assert pg.evaluate(FOLD)['n'] == TOTAL
    pg.click('[data-drange="all"]'); pg.wait_for_timeout(300)
    assert pg.locator('.dashb .rcl').count() == 1 and pg.locator('.dashb .rcchart:not(.mbars) .rch').count() == 8 and pg.locator('.mbar').count() == 8
    pg.locator('.mbars .rch').nth(2).hover(); pg.wait_for_timeout(150); tip = pg.inner_text('.mbars .rctip'); print('a bar says:', tip)
    assert f"{len(M[KS[5]])} games" in tip and '%' in tip
    pg.screenshot(path=out + 'd_over.png', full_page=True)
    pg.locator('.mbars .rch').nth(2).click(); pg.wait_for_timeout(400)
    assert pg.evaluate('[S.gseg, Recap.cur()]') == ['recap', key(KS[5])] and pg.locator('.rcnav').count() == 1, 'a bar opens its month'

    # ---- the coach's read: the French is far under the rest, and the library has another line against it
    games(pg); T = pg.evaluate(FOLD); adv = T['adv']; print('the coach:', [(a[0], a[1]) for a in adv])
    assert adv[0][0] == 'far:w:french' and adv[0][1].startswith('French with White: ') and adv[0][2] == ['switch:whiteFrench:exchange', 'drillch:w:french'] and len(adv) <= 3
    card = pg.inner_text('.dcoach .adv.bad'); print('  ', card.replace('\n', ' | '))
    assert 'trade and open the game (Exchange)' in card and f"{T['fr'][0]} games" in card and 'Try the other line' in card
    assert pg.evaluate("(() => { const T = Dash.blank('months'); T.all = [100, 55, 45, 0]; T.n = 100; T.col = {w: [50, 28, 22, 0], b: [50, 27, 23, 0]}; T.bk = {centre: {open: [40, 27, 13, 0], closed: [30, 12, 18, 0]}}; return Dash.advice(T).map(a => [a.id, a.h, a.go[0][0]]); })()") \
        == [['feel', 'Open games suit you', 'switch:whiteFrench:exchange']], 'a player who scores better in open games is offered the open line'
    assert pg.evaluate("(() => { const T = Dash.blank('months'); T.all = [12, 6, 6, 0]; T.n = 12; return Dash.advice(T).length; })()") == 0, 'too few games for a read'
    pg.click('.dcoach .adv.bad [data-dact^="drillch"]'); pg.wait_for_timeout(700)
    d = pg.evaluate("[S.view, !!S.drill, SIDE, S.tr && S.tr.ch, S.tr && CHAPTERS[S.tr.ch].roots[0] === S.tr.at]"); print('Train this one ->', d); assert d == ['drill', False, 'w', 'french', True], 'the opening opened in Train, at its start'
    pg.evaluate("S.drill = S.drillState = null; S.tr = null")

    # ---- the openings: a row each, the lines to work on, where the book is left
    games(pg, 'open')
    rows = pg.evaluate("[...document.querySelectorAll('.gside')].map(g => [g.dataset.bk, g.querySelectorAll('button.dop').length, g.querySelectorAll('.dop.unmet').length])"); print('rows:', rows)
    assert [r[:2] for r in rows] == [['w', pg.evaluate('BOOKS.w.chapters.length')], ['b', pg.evaluate('BOOKS.b.chapters.length')]]
    fr = pg.inner_text('.gside[data-bk="w"] .dop[data-ch="french"]').replace('\n', ' | '); print('  the French:', fr)
    assert f"{T['fr'][0]} games" in fr and 'osc tnum dn' in pg.inner_html('.dop[data-ch="french"]') and pg.locator('.dop[data-ch="french"] .wdl .l').count() == 1
    first = pg.evaluate("[...document.querySelectorAll('.gside[data-bk=\"w\"] .dop:not(.unmet) .osub')].map(e => parseInt(e.textContent))"); assert first == sorted(first, reverse=True), 'the openings met most come first'
    work = pg.locator('.dln').all_inner_texts(); print('lines to work on:', [w.replace('\n', ' | ') for w in work][:3]); assert 1 <= len(work) <= 5 and all('Drill' in w for w in work)
    assert pg.locator('.dashb .leaks .leak').count() >= 1
    pg.screenshot(path=out + 'd_open.png', full_page=True)
    lid = pg.get_attribute('.dln [data-dact]', 'data-dact').split(':')[2]; pg.click('.dln [data-dact] >> nth=0'); pg.wait_for_timeout(700)
    assert pg.evaluate("[S.view, S.drill && S.drill.id]") == ['drill', lid], 'a line to work on starts its drill'
    pg.evaluate("S.drill = S.drillState = null"); games(pg, 'open')
    pg.click('.gside[data-bk="w"] .dop[data-ch="french"]'); pg.wait_for_timeout(500)
    assert pg.evaluate('[S.view, S.chapter, SIDE]') == ['learn', 'french', 'w']
    hero = pg.inner_text('.hrec').replace('\n', ' '); recs = pg.locator('.lcard .lrec').all_inner_texts(); print('the French page:', hero, '|', recs)
    assert hero.startswith(f"{T['fr'][0]} games") and hero.endswith('%') and len(recs) >= 2 and all(re.match(r'\d+ games? · \d+%$', r) for r in recs)
    pg.screenshot(path=out + 'd_learn.png')

    # ---- Games: the last three, then the shots and the reviewed games, a fold each
    games(pg, 'games')
    assert pg.locator('#rvList').count() == 1 and pg.locator('.gfold').count() == 2 and pg.locator('.mshot:visible, .grev:visible').count() == 0
    pg.click('[data-gfold="shots"] > summary'); pg.wait_for_timeout(250); assert pg.locator('.mshot:visible').count() == 8
    pg.click('[data-gfold="reviews"] > summary'); pg.wait_for_timeout(250); assert pg.locator('.grev:visible').count() == pg.evaluate('BOOKS.w.games.length + BOOKS.b.games.length')
    pg.screenshot(path=out + 'd_games.png', full_page=True)
    # no notation anywhere on it
    notation = pg.evaluate("(() => { let t = ''; for (const g of ['over', 'open', 'games']){ S.gseg = g; renderGames(); t += document.getElementById('view').innerText; } return (t.match(/\\b[KQRBN]?x?[a-h][1-8]\\b/g) || []).filter(x => x !== 'f7' && x !== 'f2'); })()")
    print('notation on the dashboard:', notation); assert not notation

    # ---- the switch, from the coach's card: Advanced settings, the line picked, the username to type
    games(pg); pg.click('.dcoach .adv.bad [data-dact^="switch"]'); pg.wait_for_timeout(400)
    assert pg.is_visible('#setPanel') and pg.evaluate("document.querySelector('#setPanel .repdet').open") and 'Trade and open the game (Exchange)' in pg.inner_text('.repask')
    assert pg.evaluate("document.activeElement.id") == 'repName' and pg.is_disabled('.repask [type=submit]'), 'never one tap'
    before = pg.evaluate("Date.now()"); pg.fill('#repName', 'aqua_alpaca'); pg.evaluate("window.__before = 1"); pg.click('.repask [type=submit]')
    pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined' && typeof PERSONA !== 'undefined'"); pg.wait_for_timeout(900); pg.evaluate(QUIET)
    assert pg.evaluate("[packOf(BOOKS.w, 'whiteFrench'), Prog.d.sw.whiteFrench >= %d, !!UNIT['w-frenchx']]" % before) == ['exchange', True, True]
    games(pg); X = pg.evaluate(FOLD); print('after the switch:', X['fr'], X['own'], [(a[0], a[1]) for a in X['adv']])
    assert X['n'] == TOTAL and X['fr'][:4] == T['fr'][:4] and X['own'] is None, 'the opening keeps its whole record; the new line has none yet'
    assert not any(a[1].startswith('French') for a in X['adv']), 'a line just switched to is not judged on the games played before it'
    games(pg, 'open'); row = pg.inner_text('.dop[data-ch="frenchx"]').replace('\n', ' | '); print('  its row:', row)
    assert 'French: the Exchange' in row and f"{T['fr'][0]} games" in row and 'New line since' in row and pg.locator('.dop[data-ch="french"]').count() == 0
    # the new line's own page says whose games those are: the opening's, from before this line
    pg.click('.dop[data-ch="frenchx"]'); pg.wait_for_timeout(500); hero = pg.inner_text('.hrec').replace('\n', ' '); print('  its page:', hero)
    assert pg.evaluate('[S.view, S.chapter]') == ['learn', 'frenchx'] and hero.startswith(f"{T['fr'][0]} games before this line") and pg.locator('.hrec .osc.dn, .hrec .osc.up').count() == 0, hero
    assert pg.evaluate("(() => { Dash._memo = null; const k = 'w:frenchx', T = Dash.fold('all'); T.own[k] = [4, 3, 1, 0, 0]; const h = Dash.heroHTML('w', BOOKS.w.chapters.find(c => c.id === 'frenchx')); delete T.own[k]; Dash._memo = null; return h.replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ').trim(); })()").startswith('4 games with this line'), 'its own games once it has some'
    games(pg, 'open')
    assert not [u for u in hits if not u.endswith(f'{KS[0][0]}/{KS[0][1]:02d}')], ('a switch reads no month of the history again', hits)   # (the page came back on Your games: the last three games look at this month)

    # ---- two copies: the mark of the whole history (the newest) and the time of each switch (the latest for each slot)
    mg = pg.evaluate("mergeProg({recap: {m: {}, full: {a: 'x', at: 5, v: 2}}, sw: {a: 1, b: 9}}, {recap: {m: {k: {at: 3, v: 2, ls: {'w:x': [1, 1, 0, 0]}}}, full: {a: 'x', at: 9, v: 2}}, sw: {a: 4}})")
    assert mg['recap']['full']['at'] == 9 and mg['sw'] == {'a': 4, 'b': 9} and mg['recap']['m']['k']['ls']['w:x'][0] == 1, mg
    ctx.close()

    # ---- a long history stays small: the newest two years a month each, everything before them as one summary, and a
    # month that comes back from another device is not counted twice
    L = history.make(31, seed=3); LK = history.months(31); LT = sum(len(v) for v in L.values())
    lc = b.new_context(viewport={'width': 1280, 'height': 900}); history.route(lc, L)
    g = lc.new_page(); hook(g); g.goto(URL); g.evaluate(QUIET); g.wait_for_timeout(900); games(g)
    g.wait_for_function("Dash.full() && !Dash.filling && !Recap.busy", timeout=240000); g.wait_for_timeout(400)
    R = g.evaluate("(() => { const r = Prog.d.recap, T = Dash.fold('all'); return {m: Object.keys(r.m).length, old: r.old && [r.old.from, r.old.to, r.old.per.length, r.old.all[0]], n: T.n, per: T.per.length, pts: T.pts.length, size: JSON.stringify(r).length, n12: Dash.fold('12').n}; })()")
    print('thirty-one months:', R, 'of', LT)
    assert R['n'] == LT and R['per'] == 31 and R['pts'] == 31 and R['m'] == 24 and R['old'][:3] == [key(LK[30]), key(LK[24]), 7] and R['old'][3] == sum(len(L[k]) for k in LK[24:])
    assert R['n12'] == sum(len(L[k]) for k in LK[:12]) and R['size'] < 24 * 3200 + 9000, 'the newest months a month each, the rest one summary'
    assert g.locator('.mbar').count() == 24 and g.locator('.dashb .rcchart:not(.mbars) .rch').count() == 31, 'the bars are the last two years, the rating the whole history'
    g.evaluate("(() => { const st = Prog.d.recap, k = st.old.to; st.m[k] = {v: 2, a: Recap.aid(), at: 1, fin: true, all: [50, 50, 0, 0], col: {w: [50, 50, 0, 0], b: [0, 0, 0, 0]}, ch: {}, rs: []}; Dash._memo = null; })()")
    assert g.evaluate("Dash.fold('all').n") == LT, 'a month the summary holds is not counted again'
    g.evaluate("Dash.compact()"); assert g.evaluate("[Object.keys(Prog.d.recap.m).length, Dash.fold('all').n]") == [24, LT], 'and it is dropped'
    lc.close()

    # ---- a phone: nothing swipes sideways, a row is a target, the chips too
    ph = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, color_scheme='dark'); history.route(ph, M)
    q = ph.new_page(); hook(q); q.goto(URL); q.evaluate(QUIET); q.wait_for_timeout(900); games(q)
    q.wait_for_function("Dash.full() && !Dash.filling && !Recap.busy", timeout=120000); q.wait_for_timeout(300)
    for w in (390, 320):
        q.set_viewport_size({'width': w, 'height': 844 if w == 390 else 568})
        for seg in ('over', 'open', 'games', 'recap'):
            games(q, seg); sw = q.evaluate("Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth)")
            small = q.evaluate("[...document.querySelectorAll('#view button, #view summary, #view a[href]')].filter(e => e.offsetParent && !e.closest('svg')).map(e => [e, e.getBoundingClientRect()]).filter(([e, r]) => r.width < 40 || r.height < 39.5).map(([e, r]) => Math.round(r.width) + 'x' + Math.round(r.height) + ' ' + (e.className || e.tagName) + ' ' + e.textContent.trim().slice(0, 16))")
            print(f'phone {w} {seg}: width {sw}, small {small}'); assert sw <= w and not small, (w, seg, sw, small)
            if w == 390: q.screenshot(path=out + f'd_phone_{seg}.png')
    q.set_viewport_size({'width': 390, 'height': 844}); games(q, 'open'); h = q.evaluate("Math.max(...[...document.querySelectorAll('.dop:not(.unmet)')].map(e => e.getBoundingClientRect().height))"); print('a row on a phone is', h, 'tall'); assert h <= 84
    ph.close()

    # ---- a read that fails keeps what there was and says so
    fail['on'] = True; fc = b.new_context(viewport={'width': 1280, 'height': 900}); history.route(fc, M, None, fail)
    f = fc.new_page(); hook(f); f.goto(URL); f.evaluate(QUIET); f.wait_for_timeout(900); games(f); f.wait_for_function('!Recap.busy && !!Recap.err', timeout=30000); f.wait_for_timeout(300)
    assert f.evaluate(FOLD)['src'] == 'book' and "didn't answer" in f.inner_text('#dWhen') and not f.evaluate('!!(Prog.d.recap || {}).chk') and f.locator('.drange').count() == 0
    fail['on'] = False; fc.close()

    # ---- the claude.ai copy: the games the book was built on, and nothing asked of chess.com
    ac = b.new_context(viewport={'width': 1280, 'height': 900}); seen2 = []; history.route(ac, M, seen2)
    a = ac.new_page(); hook(a); a.goto(ART); a.wait_for_timeout(900); games(a); a.wait_for_timeout(500)
    A = a.evaluate(FOLD); print('claude.ai copy:', A['src'], A['n'], '|', a.inner_text('.rcstat').replace('\n', ' | '))
    assert A['src'] == 'book' and A['n'] == a.evaluate("BOOKS.w.stats.total + BOOKS.b.stats.total") and 'website' in a.inner_text('.rcstat') and a.locator('.drange, #dGo').count() == 0 and not seen2
    assert a.locator('.dcols li').count() == 2 and a.locator('.xsec').count() == 0, 'no charts and no parts: the colours stand beside the coach'
    games(a, 'open'); assert a.locator('button.dop').count() == a.evaluate('BOOKS.w.chapters.length + BOOKS.b.chapters.length') and a.locator('.dop:not(.unmet)').count() >= 10
    # ---- Lichess gives its whole rating history in one answer, a point a day played: kept a month at a time, the
    # month's last and best, other kinds of chess left out, and no games counted (the answer doesn't say how many)
    lc = b.new_context(viewport={'width': 1280, 'height': 900}); calls = []
    def lich(r):
        calls.append(r.request.url)
        r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=json.dumps([{'name': 'Bullet', 'points': [[2026, 9, 3, 1500], [2026, 9, 20, 1540], [2026, 9, 28, 1510], [2026, 10, 2, 1520]]},
            {'name': 'Rapid', 'points': [[2026, 10, 5, 1700]]}, {'name': 'Chess960', 'points': [[2026, 10, 5, 2222]]}, {'name': 'Classical', 'points': []}]))
    lc.route('https://lichess.org/**', lich); history.route(lc, M); q = lc.new_page(); hook(q); q.goto(URL); q.evaluate(QUIET + '; Dash.held = true'); q.wait_for_timeout(900)
    got = q.evaluate("(async () => { Recap.st().rh = null; await Recap.lichessRated({site: 'lichess', user: 'Some One'}); const h = Recap.rh(); return [h.m, !!h.full, Dash.ratings('all').map(r => [r.tc, r.now, r.peak, r.pts.length, r.n])]; })()")
    print('Lichess rating history:', got[2])
    assert [u for u in calls if 'rating-history' in u] == ['https://lichess.org/api/user/Some%20One/rating-history'], calls
    assert got[0] == {'2026-10': {'bullet': [1510, 1540, 0]}, '2026-11': {'bullet': [1520, 1520, 0], 'rapid': [1700, 1700, 0]}} and got[1] and got[2] == [['bullet', 1520, 1540, 2, 0], ['rapid', 1700, 1700, 1, 0]], got
    lc.close(); b.close()

site.stop()
print('ERRORS:', errors); assert not errors
print('dashboard checks passed')
