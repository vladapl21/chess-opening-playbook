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
    pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(300); assert where() == ['drill', '/drill', 1], where()
    pg.click('.tabs [data-view="games"]'); pg.wait_for_timeout(300); assert where() == ['games', '/games', 1], 'tab to tab stays one deep'
    pg.go_back(); pg.wait_for_timeout(500); assert where() == ['course', '/home', 0], where()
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
    pg.evaluate("pageTo(600, 'auto')"); pg.wait_for_timeout(250); b1 = bar(pg)
    assert b1[0] == 0 and b1[1] is True and b1[2] >= 40, ('scrolled: the bar is at the top, with its line', b1)
    brd = pg.evaluate("(() => { const c = document.querySelector('#view > .crumbs').getBoundingClientRect(), b = document.querySelector('.bcol'); return b ? [getComputedStyle(b).position, Math.round(b.getBoundingClientRect().top - c.bottom)] : null; })()")
    print('the bar:', b0, '->', b1, '| the board column under it:', brd); assert brd is None or brd[0] != 'sticky' or brd[1] >= 0, brd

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
    # the Sandbox: its menu is the page; a finished game keeps the board on the screen and brings Next game into view
    q.evaluate("S.drill = S.sbState = null; go('sandbox')"); q.wait_for_timeout(400)
    m = q.evaluate("""(() => { const R = e => e.getBoundingClientRect(), g = R(document.getElementById('sbGo')), a = document.getElementById('app');
      return {board: getComputedStyle(document.querySelector('.sbg .bcol')).display, page: a.scrollHeight - a.clientHeight, go: [Math.round(g.width), Math.round(g.height), Math.round(innerHeight - g.bottom)], sticky: getComputedStyle(document.getElementById('sbpanel')).position,
        rows: [...document.querySelectorAll('.sbrow')].map(r => [getComputedStyle(r).flexWrap, r.scrollWidth > r.clientWidth]), wide: document.documentElement.scrollWidth}; })()""")
    print('the Sandbox menu on a phone:', m)
    assert m['board'] == 'none' and m['go'][0] >= 340 and m['go'][1] >= 50 and m['go'][2] >= 55 and m['sticky'] == 'sticky' and m['wide'] <= 390 and all(r == ['nowrap', True] for r in m['rows']), m
    q.click('#sbGo'); q.wait_for_timeout(600)
    g = q.evaluate("(() => { const R = e => e.getBoundingClientRect(), b = R(document.getElementById('db')); return [getComputedStyle(document.querySelector('.sbg .bcol')).display, Math.round(b.top) >= 0, Math.round(b.width), document.querySelectorAll('.plyr .pav').length]; })()")
    assert g[0] != 'none' and g[1] and g[2] >= 340 and g[3] == 2, g
    assert q.evaluate(f"({PLAY})()") == 'done'; q.wait_for_timeout(1200)
    e = q.evaluate("(() => { const R = e => e.getBoundingClientRect(), b = R(document.getElementById('db')), a = R(document.getElementById('sbAgain')), t = R(document.querySelector('.sbtool')); return [Math.round(b.top), Math.round(innerHeight - 55 - a.bottom), Math.round(t.top - b.bottom), Math.round(t.height), [...document.querySelectorAll('.sbtool .ctl')].every(x => R(x).height >= 44 && R(x).width >= 44)]; })()")
    print('a finished game on a phone: board top, room under Next game, the row under the board:', e)
    assert e[0] >= 0 and e[1] >= 0 and 0 <= e[2] <= 60 and e[3] <= 60 and e[4], e
    ph.close(); b.close()
finally:
    site.stop()
print('ERRORS:', errors); assert not errors
print('nav checks passed')
