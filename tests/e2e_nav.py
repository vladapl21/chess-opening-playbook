"""Getting around: the bar with the way back stays on the screen, the browser's own Back goes up a level, a page lands
where it should, and hover styles keep to pointers that hover. Over local HTTP, on the website's own page with its
places as paths (window.__paths), which is where Back is taught."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from playwright.sync_api import sync_playwright
from e2e_white import launch
from serve import Site

errors = []
site = Site(docs=True); URL = site.start()
PLAY = """async () => { const sleep = ms => new Promise(r => setTimeout(r, ms));
  for (let i = 0; i < 60; i++){ let k = 0; while (S.drill && S.drill.state === 'play' && S.drill.busy && k++ < 80) await sleep(50);
    const D = S.drill; if (!D || D.state !== 'play') break; const ks = sbMyKids(D.node); if (!ks.length) break;
    const u = N[ks[0]].u; tryMove(u.slice(0, 2), u.slice(2, 4)); await sleep(60); }
  return S.drill ? S.drill.state : 'none'; }"""
try:
  with sync_playwright() as p:
    b = launch(p)
    c = b.new_context(viewport={'width': 1280, 'height': 800}); c.add_init_script("window.__paths = true")
    pg = c.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(URL + 'home'); pg.wait_for_timeout(1200); pg.evaluate("Coach.hush && Coach.hush()")
    where = lambda: pg.evaluate("[S.view, location.pathname, Nav.d]")
    assert pg.evaluate("[Nav.on, Nav.d, Nav.base]") == [True, 0, 0] and where()[:2] == ['course', '/home'], where()

    # ---- the browser's Back goes up one level, as the page's own button does: a lesson, its unit, Home
    U = pg.evaluate("COURSE[1].id")
    pg.evaluate(f"openUnit('{U}')"); pg.wait_for_timeout(300)
    L = pg.evaluate(f"LESSONS[UNIT['{U}'].lessons[0]].lines[0]")                  # a lesson of the unit (its book is on the page now)
    assert where() == ['unit', '/unit/' + U, 2], where()
    n1 = pg.evaluate("history.length")
    pg.evaluate(f"openLine('{L}', undefined, 'unit')"); pg.wait_for_timeout(300)
    st = where(); assert st[0] == 'study' and '/line/' in st[1] and st[2] == 2 and pg.evaluate("history.length") == n1, ('a lesson is as deep as its unit: no new entry', st)
    pg.go_back(); pg.wait_for_timeout(500)
    assert where() == ['unit', '/unit/' + U, 2], ('Back from a lesson: its unit', where())
    pg.go_back(); pg.wait_for_timeout(600)
    assert where() == ['course', '/home', 0], ('Back from a unit: Home', where())
    # another tab's first page: Back goes Home
    pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(300); assert where() == ['drill', '/train', 1], where()      # the Train tab is the view drill
    # an opening's tree in Train: a place with a way back, its address the moves that reach the spot; Back goes up to Train
    pg.click('.trnrow'); pg.wait_for_timeout(400); st = where(); assert st[0] == 'drill' and st[1].startswith('/train/w/') and st[2] == 2, st
    pg.click('.trnrep'); pg.wait_for_timeout(400); st2 = where(); assert st2[1].startswith(st[1] + '/') and st2[2] == 2, ('deeper in the tree: the same depth', st2)
    pg.go_back(); pg.wait_for_timeout(500); assert where() == ['drill', '/train', 1] and pg.evaluate('!S.tr'), ('Back from the tree: Train', where())
    pg.click('.tabs [data-view="games"]'); pg.wait_for_timeout(300); assert where() == ['games', '/games', 1], 'tab to tab stays one deep'
    pg.go_back(); pg.wait_for_timeout(500); assert where() == ['course', '/home', 0], where()
    # an old /drill address opens Train
    od = c.new_page(); od.goto(URL + 'drill'); od.wait_for_timeout(1000); assert od.evaluate("[S.view, location.pathname]") == ['drill', '/train'], od.evaluate("[S.view, location.pathname]"); od.close()
    # Help is a sheet like Settings: Back closes it
    pg.click('#helpBtn'); pg.wait_for_timeout(300); assert pg.evaluate("[!document.getElementById('helpSheet').hidden, Nav.d]") == [True, 1]
    pg.go_back(); pg.wait_for_timeout(500); assert pg.evaluate("[document.getElementById('helpSheet').hidden, S.view, Nav.d]") == [True, 'course', 0], 'Back closes Help'
    # an open sheet: Back closes it and the page stays
    pg.click('#setBtn'); pg.wait_for_timeout(300); assert pg.evaluate("[!document.getElementById('setSheet').hidden, Nav.d]") == [True, 1]
    pg.go_back(); pg.wait_for_timeout(500)
    assert pg.evaluate("[document.getElementById('setSheet').hidden, S.view, Nav.d, location.pathname]") == [True, 'course', 0, '/home'], 'Back closes Settings'
    pg.click('#setBtn'); pg.wait_for_timeout(200); pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    assert pg.evaluate("[document.getElementById('setSheet').hidden, Nav.d]") == [True, 0], 'closed by hand: its entry is given back'
    # the page's own button uses up the same entry: Back after it does not come back to the unit
    pg.evaluate(f"openUnit('{U}')"); pg.wait_for_timeout(300); pg.click('#view > .crumbs > button:first-child'); pg.wait_for_timeout(600)
    assert where() == ['course', '/home', 0], where()
    print('Back: lesson, unit, Home; a tab goes Home; a sheet closes')

    # ---- where a page lands: a new place at its top at once, the way back where the page was left
    pg.evaluate("pageTo(700, 'auto')"); pg.wait_for_timeout(100); y0 = pg.evaluate("pageY()"); assert y0 > 300, y0
    at = pg.evaluate(f"(() => {{ openUnit('{U}'); return pageY(); }})()"); assert at == 0, ('a new place opens at its top in the same breath', at)
    pg.wait_for_timeout(250); pg.click('#view > .crumbs > button:first-child'); pg.wait_for_timeout(500)
    y1 = pg.evaluate("pageY()"); assert abs(y1 - y0) < 4, ('the way back returns to where Home was left', y0, y1)
    pg.evaluate(f"openUnit('{U}')"); pg.wait_for_timeout(250); pg.go_back(); pg.wait_for_timeout(600)
    y2 = pg.evaluate("pageY()"); assert abs(y2 - y0) < 4 and where()[0] == 'course', ('and so does Back', y0, y2)
    at = pg.evaluate("(() => { go('games'); return pageY(); })()"); assert at == 0, 'a tab opens at its top'
    print('landing: top at once', '| back to', y1, 'of', y0)

    # ---- the bar with the way back stays at the top of the screen, with a button big enough to hit
    pg.evaluate(f"openUnit('{U}')"); pg.wait_for_timeout(300)
    bar = lambda q: q.evaluate("(() => { const c = document.querySelector('#view > .crumbs'), b = c.querySelector('button'), r = c.getBoundingClientRect(), rb = b.getBoundingClientRect(); return [Math.round(r.top), c.classList.contains('stuck'), Math.round(rb.height), Math.round(rb.width), getComputedStyle(c).position]; })()")
    b0 = bar(pg); assert b0[1] is False and b0[4] == 'sticky' and b0[2] >= 40, b0
    # (a page with a board is the screen on a wide one: the page does not scroll, the pane beside the board does)
    pg.evaluate("Stage.pane().scrollTop = 600"); pg.wait_for_timeout(250); b1 = bar(pg)
    assert b1[0] == b0[0] and b1[1] is True and b1[2] >= 40 and pg.evaluate("pageY()") == 0, ('the pane scrolled: the bar where it was, with its line', b0, b1)
    brd = pg.evaluate("(() => { const c = document.querySelector('#view > .crumbs').getBoundingClientRect(), b = document.querySelector('.bcol'); return b ? [getComputedStyle(b).position, Math.round(b.getBoundingClientRect().top - c.bottom)] : null; })()")
    print('the bar:', b0, '->', b1, '| the board column under it:', brd); assert brd is None or brd[0] != 'sticky' or brd[1] >= 0, brd

    # ---- a board and its panel: the way back is a bar over the panel, as wide as it, with the name of where it leads.
    # A Sandbox game is a place deeper than the menu, so the browser's Back leaves it; the board with the engine goes
    # back to the game it was opened from.
    pg.evaluate("S.drill = S.sbState = null; go('sandbox')"); pg.wait_for_timeout(300); d0 = pg.evaluate("[Nav.depth(), !!Nav.crumb()]")
    over = """(() => { const R = e => e.getBoundingClientRect(), b = Nav.crumb(), r = R(b), g = b.closest('.sgrid'), cc = g.querySelector('.ccol'), cs = getComputedStyle(cc), p = R(cc), bc = R(g.querySelector('.bcol'));
      const pl = p.left + cc.clientLeft + parseFloat(cs.paddingLeft), pr = p.left + cc.clientLeft + cc.clientWidth - parseFloat(cs.paddingRight);   // (the panel's own width: a pane that scrolls keeps room round it for its cards' shadows, and a gutter for its scrollbar)
      return {text: b.innerText.trim().split('\\n')[0], id: b.id, h: Math.round(r.height), wide: Math.abs(r.left - pl) < 2 && Math.abs(r.right - pr) < 2, beside: r.left > bc.right, top: Math.round(r.top - bc.top), over: r.bottom <= p.top + parseFloat(cs.paddingTop) + 1,
        pic: !!b.querySelector('.upi'), depth: Nav.depth(), d: Nav.d, path: location.pathname, crumbs: document.querySelectorAll('#view > .crumbs').length}; })()"""
    pg.evaluate("sbStart()"); pg.wait_for_timeout(900); g = pg.evaluate(over); print('a game:', g)
    assert d0 == [1, False] and g['text'] == 'Leave the game' and g['id'] == 'sbQuit' and g['h'] >= 48 and g['wide'] and g['beside'] and abs(g['top']) <= 2 and g['over'] and g['pic'] and g['depth'] == 2 and g['d'] == 2 and g['path'] == '/sandbox', g
    pg.go_back(); pg.wait_for_timeout(700); assert pg.evaluate("[S.view, S.drill, Nav.d, !!document.getElementById('sbGo')]") == ['sandbox', None, 1, True], 'Back leaves the game for the menu'
    pg.evaluate("sbStart()"); pg.wait_for_timeout(700); assert pg.evaluate(f"({PLAY})()") == 'done'; pg.wait_for_timeout(700)
    assert pg.inner_text('#sbQuit').strip() == 'Back to the menu'
    pg.evaluate("(() => { const u = legalFor()[0]; sbEndTry(u.slice(0, 2), u.slice(2, 4)); })()"); pg.wait_for_timeout(900)
    x = pg.evaluate(over); print('the board with the engine:', x)
    assert x['text'] == 'Back to your game' and x['id'] == 'exBack' and x['h'] >= 48 and x['wide'] and x['beside'] and abs(x['top']) <= 2 and x['over'] and x['crumbs'] == 0 and x['depth'] == 2, x
    line = pg.evaluate("(() => { const m = document.querySelector('#view .mat.top'); return [getComputedStyle(m).borderBottomWidth, getComputedStyle(document.querySelector('header.top')).position]; })()")
    assert line[0] == '0px', ('no line over the board: the header\'s rules are the header\'s alone', line)
    up0 = pg.evaluate("Math.round(document.querySelector('#view .upbar').getBoundingClientRect().top)")
    pg.evaluate("Stage.pane().scrollTop = 500"); pg.wait_for_timeout(250)
    st = pg.evaluate("(() => { const u = document.querySelector('#view .upbar'), r = u.getBoundingClientRect(); return [Math.round(r.top), u.classList.contains('stuck'), getComputedStyle(u).position]; })()")
    assert st == [up0, True, 'sticky'], ('the panel scrolled: the bar stays over it, with its line', up0, st)
    pg.click('#exBack'); pg.wait_for_timeout(600); assert pg.evaluate("[S.view, !!S.drill, S.drill && S.drill.state]") == ['sandbox', True, 'done'], 'back on the finished game'
    pg.evaluate("S.drill = S.sbState = null; go('course')"); pg.wait_for_timeout(400)

    # ---- a link straight to a lesson: nothing of ours under it, so the page's button goes up without leaving, and Back leaves
    d2 = c.new_page(); d2.goto(URL + 'unit/' + U); d2.wait_for_timeout(1200)
    assert d2.evaluate("[S.view, Nav.d, Nav.base]") == ['unit', 2, 2], d2.evaluate("[S.view, Nav.d, Nav.base]")
    d2.click('#view > .crumbs > button:first-child'); d2.wait_for_timeout(500)
    assert d2.evaluate("[S.view, location.pathname, Nav.d, Nav.base]") == ['course', '/home', 0, 0], d2.evaluate("[S.view, location.pathname, Nav.d, Nav.base]")
    d2.reload(); d2.wait_for_timeout(1000); assert d2.evaluate("[S.view, Nav.d, Nav.base]") == ['course', 0, 0], 'a reload keeps its place in the history'
    d2.close()

    # ---- hover styles only where a pointer hovers; a press gives
    hov = pg.evaluate("""(() => { const bad = []; for (const sh of document.styleSheets){ let rs; try { rs = sh.cssRules; } catch(e){ continue; }
      const walk = (rules, inHover) => { for (const r of rules){ if (r.type === CSSRule.MEDIA_RULE) walk(r.cssRules, inHover || /hover:\\s*hover/.test(r.conditionText)); else if (r.type === CSSRule.SUPPORTS_RULE) walk(r.cssRules, inHover); else if (r.selectorText && r.selectorText.includes(':hover') && !inHover) bad.push(r.selectorText); } };
      walk(rs, false); } return bad; })()""")
    assert not hov, ('every :hover rule sits inside @media (hover:hover)', hov[:6])
    press = pg.evaluate("(() => { const b = document.querySelector('#view .btn'); return getComputedStyle(b).transitionProperty; })()"); assert 'transform' in press, press
    c.close()

    # ---- a phone: the bar spans the screen under the thumb's reach of nothing else, Back works the same, and the Sandbox keeps
    #      the board and the button that leads on in view
    ph = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2); ph.add_init_script("window.__paths = true")
    q = ph.new_page(); q.on('pageerror', lambda e: errors.append(str(e)))
    q.goto(URL + 'home'); q.wait_for_timeout(1200); q.evaluate("Coach.hush && Coach.hush()")
    assert q.evaluate("matchMedia('(hover:hover)').matches") is False
    q.evaluate(f"openUnit('{U}')"); q.wait_for_timeout(300); q.evaluate("pageTo(500, 'auto')"); q.wait_for_timeout(250)
    pb = bar(q); print('a phone, scrolled:', pb); assert pb[0] == 0 and pb[1] is True and pb[2] >= 44 and pb[3] >= 44, pb
    assert q.evaluate("(() => { const r = document.querySelector('#view > .crumbs').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; })()") == [0, 390], 'the bar runs the width of the screen'
    q.go_back(); q.wait_for_timeout(600); assert q.evaluate("[S.view, location.pathname]") == ['course', '/home']
    # a game on a phone: the way out is the first thing on the page, the width of the screen, and stays there
    q.evaluate("S.drill = S.sbState = null; go('sandbox'); sbStart()"); q.wait_for_timeout(900)
    pu = q.evaluate("(() => { const R = e => e.getBoundingClientRect(), u = document.querySelector('#view .upbar'), b = u.querySelector('button'); return [Math.round(R(u).left), Math.round(R(u).right), Math.round(R(b).height), R(u).bottom <= R(document.getElementById('db')).top, b.innerText.trim(), document.documentElement.scrollWidth]; })()")
    print('a game on a phone:', pu); assert pu[:2] == [0, 390] and pu[2] >= 44 and pu[3] and pu[4] == 'Leave the game' and pu[5] <= 390, pu
    q.go_back(); q.wait_for_timeout(700); assert q.evaluate("[S.view, S.drill]") == ['sandbox', None], 'Back leaves the game on a phone too'
    # the Sandbox: its menu is the page, three rows that fold open (nothing swipes sideways) and Play under the thumb
    q.evaluate("S.drill = S.sbState = null; go('sandbox')"); q.wait_for_timeout(400)
    m = q.evaluate("""(() => { const R = e => e.getBoundingClientRect(), g = R(document.getElementById('sbGo')), a = document.getElementById('app');
      return {board: getComputedStyle(document.querySelector('.sbg .bcol')).display, page: a.scrollHeight - a.clientHeight, go: [Math.round(g.width), Math.round(g.height), Math.round(innerHeight - g.bottom)], sticky: getComputedStyle(document.getElementById('sbpanel')).position,
        sums: [...document.querySelectorAll('.sbmenu .sbsum')].map(b => [b.querySelector('.kicker').innerText.trim().toLowerCase(), b.querySelector('b').innerText.trim(), Math.round(R(b).height), b.getAttribute('aria-expanded')]),
        rows: document.querySelectorAll('.sbrow').length, wide: document.documentElement.scrollWidth, inplay: document.documentElement.classList.contains('inplay'), tabs: Math.round(R(document.querySelector('nav.tabs')).height)}; })()""")
    print('the Sandbox menu on a phone:', m)
    assert m['board'] == 'none' and m['go'][0] >= 340 and m['go'][1] >= 50 and m['go'][2] >= 55 and m['sticky'] == 'sticky' and m['wide'] <= 390 and not m['inplay'] and m['tabs'] >= 50, m
    assert m['sums'] == [['openings', 'Everything', m['sums'][0][2], 'false'], ['the other side plays', 'Like real games', m['sums'][1][2], 'false'], ['start from', 'Move one', m['sums'][2][2], 'false']] and all(x[2] >= 44 for x in m['sums']) and m['rows'] == 0, m
    q.click('[data-sbsec="open"]'); q.wait_for_timeout(250)
    op = q.evaluate("""(() => { const rows = [...document.querySelectorAll('.sbrow')]; return {open: document.querySelector('[data-sbsec="open"]').getAttribute('aria-expanded'),
      rows: rows.map(r => [getComputedStyle(r).flexWrap, r.scrollWidth > r.clientWidth + 1, getComputedStyle(r).overflowX]), chips: document.querySelectorAll('.sbrow [data-sbf^="pick:"]').length, wide: document.documentElement.scrollWidth,
      small: [...document.querySelectorAll('.sbmenu button')].filter(b => { const r = b.getBoundingClientRect(); return r.height && (r.height < 40 || r.width < 40); }).length}; })()""")
    print('  Openings laid open:', op); assert op['open'] == 'true' and len(op['rows']) == 2 and all(r[0] == 'wrap' and not r[1] for r in op['rows']) and op['chips'] > 10 and op['wide'] <= 390 and op['small'] == 0, op
    q.click('.sbrow [data-sbf^="pick:w:"]'); q.wait_for_timeout(250)
    assert q.evaluate("[document.querySelector('[data-sbsec=\"open\"] b').innerText.trim(), document.querySelector('[data-sbsec=\"open\"]').getAttribute('aria-expanded'), sbEverything()]") == [q.evaluate("BOOKS.w.chapters[0].name"), 'true', False], 'the row says what is picked, and stays open'
    q.click('[data-sbsec="odds"]'); q.wait_for_timeout(250)
    assert q.evaluate("[...document.querySelectorAll('.sbmenu .sbsum')].map(b => b.getAttribute('aria-expanded'))") == ['false', 'true', 'false'] and q.locator('.sbmodes .sbmode').count() == 3 and q.locator('.sbrow').count() == 0, 'one part open at a time'
    q.click('[data-sbsec="odds"]'); q.wait_for_timeout(200); q.evaluate("SB_STATE.w.scope = SB_STATE.b.scope = 'all'; sbSave(); renderSbSide()")
    # a game: the header and the tabs step aside, the bar that leaves is the first thing on the screen, and the board sits under it
    q.click('#sbGo'); q.wait_for_timeout(2400)
    g = q.evaluate("""(() => { const R = e => e.getBoundingClientRect(), b = R(document.getElementById('db')), u = R(document.querySelector('#view .upbar')), p = R(document.getElementById('sbpanel'));
      return {bcol: getComputedStyle(document.querySelector('.sbg .bcol')).display, board: [Math.round(b.top), Math.round(b.width), Math.round(b.bottom)], pav: document.querySelectorAll('.plyr .pav').length, inplay: document.documentElement.classList.contains('inplay'),
        header: getComputedStyle(document.querySelector('header.top')).display, navh: getComputedStyle(document.documentElement).getPropertyValue('--nav-h').trim(), up: [Math.round(u.top), Math.round(u.bottom)], panel: Math.round(p.top), y: pageY(), opt: getComputedStyle(document.querySelector('.sbopt') || document.body).display}; })()""")
    print('a game on a phone:', g)
    assert g['bcol'] != 'none' and g['board'][1] >= 340 and g['pav'] == 2 and g['inplay'] and g['header'] == 'none' and g['navh'] == '0px' and 0 <= g['up'][0] <= 12 and g['up'][1] <= g['board'][0] and g['board'][0] <= 120 and g['board'][2] < g['panel'] < 844 - 150 and g['y'] == 0, g
    assert q.locator('#sbOpt').count() == 0 or g['opt'] == 'none', 'the next game\'s settings are on the menu'
    # a finished game: the page has not moved, and the row under the board is the steps, the result and Next game
    assert q.evaluate(f"({PLAY})()") == 'done'; q.wait_for_timeout(1200)
    e = q.evaluate("""(() => { const R = e => e.getBoundingClientRect(), b = R(document.getElementById('db')), t = R(document.querySelector('.bcol .sbtool')), d = document.querySelector('.bcol .sbtool > .dbar'), n = d && d.querySelector('.btn'), vis = x => { const r = R(x); return r.width > 0 && r.height > 0; };
      return {y: pageY(), board: Math.round(b.top), gap: Math.round(t.top - b.bottom), bar: d && [d.querySelector('b').innerText.trim(), n.innerText.trim(), Math.round(R(n).height), Math.round(R(n).bottom)], ctl: [...document.querySelectorAll('.sbtool .ctl')].filter(vis).map(x => [Math.round(R(x).width), Math.round(R(x).height)]),
        own: [document.querySelector('.donebox .sbrest h4'), document.getElementById('sbAgain')].map(vis), cue: !!(document.getElementById('cue') && !document.getElementById('cue').hidden), up: document.querySelector('#sbup button').innerText.trim(), wide: document.documentElement.scrollWidth}; })()""")
    print('a finished game on a phone:', e)
    assert e['y'] == 0 and e['board'] == g['board'][0] and 0 <= e['gap'] <= 60 and e['bar'] and e['bar'][0] in ('Clean game', '1 slip') and e['bar'][1] == 'Next game' and e['bar'][2] >= 44 and e['bar'][3] <= 844 and e['ctl'] == [[44, 44], [44, 44]] and e['own'] == [False, False] and not e['cue'] and e['up'] == 'Back to the menu' and e['wide'] <= 390, e
    # scrolled down to the report, the button that leads on is off the screen: the pill has it, and a tap is that button
    q.evaluate("pageBy(900, 'auto')"); q.wait_for_timeout(350)
    cue = q.evaluate("(() => { const c = document.getElementById('cue'); return c && [!c.hidden, c.innerText.trim(), Math.round(c.getBoundingClientRect().height)]; })()"); print('  down the page:', cue); assert cue == [True, 'Next game', cue[2]] and cue[2] >= 44, cue
    h0 = q.evaluate("S.drill.hist.length"); q.click('#cue'); q.wait_for_timeout(2400)
    assert q.evaluate("[S.drill.kind, S.drill.state, S.drill.hist.length < 6, !!(document.getElementById('cue') && !document.getElementById('cue').hidden)]") == ['sb', 'play', True, False], 'the next game is on the board'
    q.click('#sbQuit'); q.wait_for_timeout(500); assert q.evaluate("[S.view, S.drill, document.documentElement.classList.contains('inplay'), getComputedStyle(document.querySelector('header.top')).display !== 'none']") == ['sandbox', None, False, True], 'left: the header and the tabs are back'
    ph.close(); b.close()
finally:
    site.stop()
print('ERRORS:', errors); assert not errors
print('nav checks passed')
