"""Your book: what is switched on (app/lines.js). The way in from Train, the practice games' menu, Settings and Help;
the page (both colours, every opening, its lessons, their lines, a switch on each); the last word wins between a line,
its lesson and its opening; a change that carries other choices away can be taken back (Undo); a thing switched off is
left out by Train's page and sessions, today's five, Next line and the practice games, while its record waits, the
opening rating reads it as it stood and what is opened by hand still works; with a few lines on today's five can still
be done; everything off leaves no dead end; the switches are kept (a reload); a phone; the keyboard. Over local HTTP,
the website's own page with the places as paths. Two devices: tests/e2e_accounts.py and tests/e2e_artifact_sync.py."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []; out = Path(out)
site = Site(docs=True); URL = site.start()
PATHS = "window.__paths = true"


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def notation(text):
    bad = [m for m in re.findall(r'\b[a-h][1-8]\b', text) if m not in ('f7', 'f2')]
    return bad + re.findall(r'\b[KQRBN]x?[a-h][1-8]\b|\bO-O\b', text)


def settle(pg, ms=350):
    pg.wait_for_timeout(ms); pg.evaluate("Coach.hush && Coach.hush()")


def up(pg): return pg.locator('#view > .crumbs > button').first


COUNT = "(() => { const t = Lines.total(), o = Lines.ops(); return {on: t[0], all: t[1], w: Lines.count('w'), b: Lines.count('b'), ops: o}; })()"
# an opening of White's with several lessons, a lesson of it with several lines and one with a single line
PICK = """(() => { const T = Lines.tree('w').T; const x = T.find(x => x.les.some(y => y.lines.length > 2) && x.les.some(y => y.lines.length === 1)) || T[0];
  const y = x.les.find(y => y.lines.length > 2), z = x.les.find(y => y.lines.length === 1);
  return {key: x.key, ch: x.C.id, name: x.C.name, n: Lines.linesOf(x).length, les: y.L.id, lesN: y.lines.length, line: y.lines[1].id, line0: y.lines[0].id, one: z.L.id, oneLine: z.lines[0].id, ops: T.length, other: T.find(z => z !== x).C.id}; })()"""
SHARE = "((ch) => { const o = Train.weak().all.find(o => o.s === 'w' && o.ch === ch); return o ? Math.round(o.share * 1e4) : null; })"

try:
  with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); ctx.add_init_script(PATHS); pg = ctx.new_page(); hook(pg)
    pg.goto(URL + 'train'); pg.wait_for_timeout(1300); settle(pg)
    pg.evaluate("Prog.d.lvl = 99; Prog.save(); Badges.queue = []")
    c0 = pg.evaluate(COUNT); P = pg.evaluate(PICK); print('book:', c0, P)
    OPS = c0['ops'][1]
    assert c0['on'] == c0['all'] > 500 and c0['w'][1] > 100 and c0['b'][1] > 100 and OPS >= 8, c0
    assert pg.evaluate("Prog.d.on === undefined"), 'nothing is stored until a switch is set'
    sh0 = pg.evaluate(SHARE + f"({P['other']!r})"); assert sh0, sh0

    # ---- the way in: Train's page, one button with the place's name and how much is on, on the first screen
    chip = pg.locator('#view .bkchip'); assert chip.count() == 1, chip.count()
    t = chip.inner_text(); assert 'Your book' in t and f'All {OPS} openings on' in t and 'Change' in t, t
    assert chip.bounding_box()['y'] + 44 < 900, ('on the first screen of Train', chip.bounding_box())
    chip.click(); settle(pg)
    assert pg.evaluate("S.view") == 'book' and pg.evaluate("location.pathname") == '/book', pg.evaluate("location.href")
    assert 'Train' in up(pg).inner_text(), up(pg).inner_text()
    assert pg.evaluate("pageY()") == 0, 'the page opens at its top'

    # ---- the page: both colours, every opening, how much is on; nothing in notation; one name for the place
    txt = pg.locator('#view').inner_text(); assert not notation(txt), notation(txt)
    assert pg.locator('#view h2').inner_text() == 'Your book'
    assert pg.locator('.bkcol').count() == 2
    ops = pg.evaluate("[...document.querySelectorAll('.bkcol')].map(c => c.querySelectorAll('.bkop').length)")
    assert ops == pg.evaluate("['w', 'b'].map(s => Lines.tree(s).T.length)") and sum(ops) == OPS, ops
    assert pg.evaluate("document.querySelectorAll('.bkop > .bkrow > .bksw[aria-checked=true]').length") == OPS, 'every opening starts on'
    assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), 'no sideways scroll'
    sm = pg.locator('.bksum'); assert sm.locator('b').inner_text() == str(OPS) and f"{c0['all']:,} lines" in sm.inner_text() and sm.get_attribute('role') == 'status'
    assert pg.locator('.bkop .trnmeter').count() == OPS, 'each opening shows how well it is known'
    # the coach stands clear of the switches, and says its word on the first visit only
    lane = pg.evaluate("(() => { const c = document.querySelector('.coach').getBoundingClientRect(); return Math.max(...[...document.querySelectorAll('.bksw')].map(s => s.getBoundingClientRect().right)) <= c.left; })()")
    assert lane, 'no switch under the coach'
    assert pg.evaluate("JSON.parse(localStorage.getItem('playbook-coach') || '{}')['tab-book']"), 'the place has its first-visit tip'
    # after that first word the coach is quiet here: news that would cover the switches waits for the next page
    said = pg.evaluate("""(() => { const ra = Review.announce, rc = Recap.announce, hn = Coach.holdNote; let n = 0, m = 0;
      Review.announce = function(){ n++; Coach.say('A game left your book'); return true; }; Recap.announce = function(){ n++; return false; }; Coach.holdNote = function(){ n++; return false; };
      go('course'); n = 0; go('book'); const book = [n, !!document.querySelector('.coach .cbub')]; n = 0;
      go('sandbox'); const other = [n, !!document.querySelector('.coach .cbub')];
      Review.announce = ra; Recap.announce = rc; Coach.holdNote = hn; Coach.hush(); go('book'); return {book, other}; })()""")
    assert said['book'] == [0, False] and said['other'][0] >= 1 and said['other'][1], said
    pg.screenshot(path=str(out / 'lines_page.png'))

    # ---- an opening off: one tap; its lines leave Train and the practice games; nothing is lost
    seen = pg.evaluate(f"(() => {{ const id = {P['line0']!r}; Prog.d.lines[id] = {{box: 3, seen: 4, clean: 4, last: Date.now() - 864e5, due: Date.now() + 5 * 864e5, v: VER[id] || 1}}; Prog.save(); return JSON.stringify(Prog.d.lines[id]); }})()")
    r0 = pg.evaluate("Rating.now().o")
    SW = f'.bksw[data-bksw="c:w:{P["key"]}"]'
    sw = pg.locator(SW); assert sw.get_attribute('role') == 'checkbox' and sw.get_attribute('aria-label') == P['name'] and sw.get_attribute('data-tip') == 'Switch off'
    sw.click(); settle(pg)
    c1 = pg.evaluate(COUNT); assert c1['on'] == c0['on'] - P['n'] and c1['all'] == c0['all'] and c1['ops'][0] == OPS - 1, (c0, c1, P)
    assert pg.locator(SW).get_attribute('aria-checked') == 'false' and pg.locator(SW).get_attribute('data-tip') == 'Switch on'
    assert pg.evaluate("document.activeElement && document.activeElement.dataset.bksw") == f'c:w:{P["key"]}', 'the switch keeps the focus'
    assert pg.evaluate(f"JSON.stringify(Prog.d.lines[{P['line0']!r}])") == seen, 'the record waits'
    assert pg.evaluate(f"Prog.d.on[{P['key']!r}][0]") == 0 and pg.locator('#toast').is_hidden(), 'one switch needs no notice'
    assert 'off' in pg.locator(f'.bkop:has({SW}) .bkname small').first.inner_text()
    off = pg.evaluate(f"(() => {{ const ch = {P['ch']!r}; const ids = new Set(Lines.linesOf(Lines.tree('w').T.find(x => x.C.id === ch)).map(l => l.id));"
                      "return {drillable: BOOKS.w.drillable.filter(id => ids.has(id)).length, all: BOOKS.w.drillAll.filter(id => ids.has(id)).length,"
                      " pool: scopeLines('w', 'all').filter(id => ids.has(id)).length, next: bookLines('w').filter(x => ids.has(x.id)).length}; })()")
    print('off:', off); assert off == {'drillable': 0, 'all': P['n'], 'pool': 0, 'next': 0}, off
    assert pg.evaluate("Rating.now().o") == r0, 'switching off does not move the opening rating'
    sh1 = pg.evaluate(SHARE + f"({P['other']!r})"); assert sh1 == sh0, ('an opening\'s share of the games does not grow when another is off', sh0, sh1)

    # ---- the last word wins: a line of it back on, then its lesson off, then the opening on again
    pg.locator(f'[data-bkopen="{P["key"]}"]').click(); settle(pg, 200)
    assert pg.locator('.bkop.open .bkle').count() >= 2
    one = pg.locator(f'.bkle:has(.bksw[data-bksw="l:w:{P["one"]}"])'); assert one.locator('[data-bkopen]').count() == 0 and one.locator('.bkgo').count() == 1, 'a lesson of one line has nothing to unfold'
    pg.locator(f'[data-bkopen="{P["les"]}"]').click(); settle(pg, 200)
    rows = pg.locator('.bkle.open .bkline'); assert rows.count() == P['lesN'], (rows.count(), P)
    assert rows.first.locator('small').inner_text().startswith('Known'), rows.first.inner_text()      # a line says how well it is known, in words
    LN = f'.bksw[data-bksw="n:w:{P["line"]}"]'; assert pg.locator(LN).get_attribute('role') == 'switch'
    pg.locator(LN).click(); settle(pg, 250)
    c2 = pg.evaluate(COUNT); assert c2['on'] == c1['on'] + 1 and c2['ops'] == [OPS, OPS, P['n'] - 1], (c1, c2)
    assert pg.locator(SW).get_attribute('aria-checked') == 'mixed' and pg.locator(f'.bksw[data-bksw="l:w:{P["les"]}"]').get_attribute('aria-checked') == 'mixed'
    assert pg.evaluate(f"BOOKS.w.drillable.includes({P['line']!r}) && !BOOKS.w.drillable.includes({P['line0']!r})")
    pg.locator(f'.bksw[data-bksw="l:w:{P["les"]}"]').click(); settle(pg, 250)        # mixed: a tap switches it off, and says so with Undo
    c3 = pg.evaluate(COUNT); assert c3['on'] == c1['on'], (c1, c3)
    assert pg.evaluate(f"Prog.d.on[{P['line']!r}] === undefined"), 'a switch under a later one is dropped'
    tt = pg.locator('#toast'); assert tt.is_visible() and 'all off' in tt.inner_text() and tt.locator('button').inner_text() == 'Undo', tt.inner_text()
    tt.locator('button').click(); settle(pg, 300)
    c3b = pg.evaluate(COUNT); assert c3b['on'] == c2['on'] and pg.evaluate(f"BOOKS.w.drillable.includes({P['line']!r}) && !BOOKS.w.drillable.includes({P['line0']!r})"), ('Undo puts the choice back', c2, c3b)
    pg.locator(SW).click(); settle(pg, 250); pg.locator(SW).click(); settle(pg, 250)        # mixed: off, then all of it on
    c4 = pg.evaluate(COUNT); assert c4['on'] == c0['on'], (c0, c4)
    # a lesson's main line shares the lesson's id: its switch is still its own
    pg.locator(f'.bksw[data-bksw="n:w:{P["line0"]}"]').click(); settle(pg, 250)
    assert pg.evaluate(COUNT)['on'] == c0['on'] - 1 and pg.locator(f'.bksw[data-bksw="l:w:{P["les"]}"]').get_attribute('aria-checked') == 'mixed'
    pg.locator(f'.bksw[data-bksw="n:w:{P["line0"]}"]').click(); settle(pg, 250); assert pg.evaluate(COUNT)['on'] == c0['on']
    # one line off under an opening that is on
    pg.locator(LN).click(); settle(pg, 250)
    c5 = pg.evaluate(COUNT); assert c5['on'] == c0['on'] - 1 and c5['ops'] == [OPS, OPS, 1], c5
    assert pg.locator(SW).get_attribute('aria-checked') == 'mixed'
    pg.screenshot(path=str(out / 'lines_open.png'))

    # ---- Open leads to the line's lesson, says the line is off, and both ways back work (the button, the browser's Back)
    pg.locator(f'.bkgo[data-bkline="{P["line"]}"]').click(); settle(pg, 500)
    assert pg.evaluate("S.view") == 'study' and 'Your book' in up(pg).inner_text(), up(pg).inner_text()
    tag = pg.locator('.lhead .offtag'); assert tag.count() == 1 and 'Switched off' in tag.inner_text()
    up(pg).click(); settle(pg, 500); assert pg.evaluate("S.view") == 'book', 'the way back from the lesson'
    assert pg.locator(f'.bkop.open [data-bkopen="{P["les"]}"]').count() == 1, 'the page comes back as it was left'
    pg.locator(f'.bkgo[data-bkline="{P["line0"]}"]').click(); settle(pg, 500); assert pg.locator('.lhead .offtag').count() == 0
    pg.go_back(); settle(pg, 600); assert pg.evaluate("S.view") == 'book', 'the browser\'s Back from the lesson'

    # ---- kept: a reload; Train's button says how much is on
    pg.reload(); pg.wait_for_timeout(1300); settle(pg)
    assert pg.evaluate("S.view") == 'book' and pg.evaluate(COUNT)['on'] == c0['on'] - 1
    up(pg).click(); settle(pg, 500); assert pg.evaluate("S.view") == 'drill'
    t = pg.locator('#view .bkchip').inner_text(); assert f'All {OPS} openings on' in t and '1 line off' in t, t

    # ---- drill only this: the colour's other openings off, the choice inside this one untouched; one tap takes it back
    pg.locator('#view .bkchip').click(); settle(pg)
    pg.locator(f'[data-bkopen="{P["key"]}"]').click(); settle(pg, 200)
    ob = pg.locator(f'[data-bkonly="w:{P["key"]}"]'); assert ob.bounding_box()['y'] < pg.locator('.bkop.open .bkle').first.bounding_box()['y'], 'the first thing in the opened opening'
    ob.click(); settle(pg, 300)
    c6 = pg.evaluate(COUNT); assert c6['w'][0] == P['n'] - 1 and c6['b'] == c0['b'], (c6, P)
    assert not pg.evaluate(f"BOOKS.w.drillable.includes({P['line']!r})"), 'the line switched off stays off'
    assert pg.evaluate("Lines.dark('w').length") == P['ops'] - 1 and 'Only this is on' in pg.locator('.bkop.open .bkonly').inner_text()
    assert pg.evaluate("document.activeElement && document.activeElement.dataset.bkopen") == P['key'], 'the keyboard keeps its place'
    assert pg.locator('#toast button').inner_text() == 'Undo'
    pool = pg.evaluate("(() => { SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; const p = sbPool(), T = Lines.tree('w'); const r = [...new Set(p.map(id => (T.of.get(id) || [])[1]))]; SB_STATE.b.scope = 'all'; return r; })()")
    assert pool == [P['key']], pool
    fy = pg.evaluate("Train.forYou().flatMap(c => (c.ids || []).map(id => [c.s, id]))")
    assert fy and all(pg.evaluate(f"BOOKS[{s!r}].drillSet.has({i!r})") for s, i in fy), fy
    pg.go_back(); settle(pg, 600); assert pg.evaluate("S.view") == 'drill', 'the browser\'s Back leaves the page'
    rowsW = pg.evaluate("[...document.querySelectorAll('#view .trnbook[data-bk=w] [data-trch]')].map(r => r.dataset.trch)")
    assert rowsW == [f'w:{P["ch"]}'], rowsW
    tr = pg.locator('#view .trnbook[data-bk=w] .trnoff'); assert tr.count() == 1 and f'{P["ops"] - 1} openings off' in tr.inner_text(), 'what is off leaves a word under the rows'

    # ---- the practice games' menu: the same button first, and only what is on
    pg.click('.tabs [data-view="sandbox"]'); settle(pg, 600)
    chip = pg.locator('#view .bkchip'); assert chip.count() == 1 and 'Your book' in chip.inner_text()
    assert chip.bounding_box()['y'] < pg.locator('#view [data-sbf="scope:all"]').bounding_box()['y'], 'before the chips'
    chs = pg.evaluate("[...document.querySelectorAll('#view [data-sbf^=\"pick:w:\"]')].map(c => c.dataset.sbf.split(':')[2])")
    assert chs == [P['ch']], ('only the opening that is on has a chip', chs)
    chip.click(); settle(pg); assert 'Sandbox' in up(pg).inner_text() and pg.evaluate("tabOf('book')") == 'sandbox'

    # ---- a colour off, then everything: no dead end anywhere, and nothing said twice
    pg.locator('[data-bkside="w:0"]').click(); settle(pg, 250)
    assert pg.evaluate(COUNT)['w'][0] == 0 and pg.locator('[data-bkside="w:0"]').is_disabled()
    assert pg.evaluate("document.activeElement && document.activeElement.dataset.bkside") == 'w:1', 'the focus moves to the button that takes it back'
    assert pg.evaluate("sbSides().join()") == 'b', pg.evaluate("sbSides().join()")
    pg.locator('[data-bkside="b:0"]').click(); settle(pg, 250)
    z = pg.evaluate(COUNT); assert z['on'] == 0, z
    assert pg.locator('.bksum b').inner_text() == '0'
    assert pg.evaluate("Rating.now().o") == r0, 'the rating reads every line, on or off'
    up(pg).click(); settle(pg, 600)
    assert pg.evaluate("S.view") == 'sandbox' and pg.locator('#sbGo').count() == 0
    go = pg.locator('#sbpanel [data-book]'); assert go.count() == 1 and go.inner_text() == 'Choose what to drill'
    v = pg.locator('#view').inner_text(); assert v.count('Nothing is on') == 1 and 'Everything' not in v, v[:400]
    pg.click('.tabs [data-view="drill"]'); settle(pg, 600)
    v = pg.locator('#view').inner_text(); assert v.count('Nothing is on') == 1 and 'Your openings' not in v, v[:400]
    assert pg.evaluate("dailyNext()") is None
    tb = pg.locator('#dailyGo'); assert tb.inner_text() == 'Choose what to drill', tb.inner_text()
    pg.screenshot(path=str(out / 'lines_none.png'))
    tb.click(); settle(pg); assert pg.evaluate("S.view") == 'book'

    # ---- a unit's games and a lesson's own drill still work with everything off (opened by hand)
    u = pg.evaluate("(() => { const U = COURSE.find(U => U.side === 'w' && U.lines && U.lines.length); useSide('w'); go('sandbox'); sbStart('u:' + U.id, 'real'); return {id: U.id, n: unitSparSet(U.id).size}; })()")
    pg.wait_for_function("S.drill && !S.drill.intro && !S.drill.busy", timeout=8000)
    assert u['n'] > 0 and pg.evaluate("S.drill.state") == 'play' and pg.evaluate("sbMyKids(sbAt(S.drill)).length") > 0, ('a unit\'s game is dealt with its opening off', u, pg.evaluate("S.drill.state"))
    pg.evaluate("S.drill = S.sbState = null")
    pg.evaluate(f"useSide('w'); startDrillLine({P['line0']!r})"); settle(pg, 500)
    assert pg.evaluate("!!S.drill && S.drill.id") == P['line0'], 'Drill this line works for a line that is off'
    pg.evaluate("S.drill = S.drillState = null; go('book')"); settle(pg, 400)

    # ---- a few lines on: today's five can still be done (a line played again counts once nothing fresh is left)
    two = pg.evaluate("(() => { const ids = Lines.linesOf(Lines.tree('b').T[0]).slice(0, 2).map(l => l.id); Lines.set(ids.map(id => [id, true])); return ids; })()")
    assert pg.evaluate(COUNT)['on'] == 2, pg.evaluate(COUNT)
    day = pg.evaluate("""(() => { const out = []; Prog.d.days = {};
      for (let k = 0; k < 6; k++){ const x = dailyNext(); if (!x) { out.push(null); break; } Prog.record(x.id, true, null, {g: 1}); out.push([x.id, !!x.again, Daily.count()]); }
      return out; })()""")
    print('a day with two lines on:', day)
    assert [d[2] for d in day[:5]] == [1, 2, 3, 4, 5] and [d[1] for d in day[:5]] == [False, False, True, True, True] and all(d[0] in two for d in day[:5]), day
    assert pg.evaluate("Daily.done()"), 'the day is done'
    pg.evaluate("Prog.d.days = {}; Prog.save()")

    # ---- all on again, by colour; the keyboard works a switch
    pg.evaluate("go('course'); go('book')"); settle(pg, 300)
    pg.locator('[data-bkside="w:1"]').click(); settle(pg, 250); pg.locator('[data-bkside="b:1"]').click(); settle(pg, 250)
    assert pg.evaluate(COUNT)['on'] == c0['on'] and pg.locator('[data-bkside="w:1"]').is_disabled()
    sw = pg.locator('.bkcol').nth(1).locator('.bkop > .bkrow > .bksw').first; sw.focus(); pg.keyboard.press('Space'); settle(pg, 250)
    assert pg.evaluate(COUNT)['b'][0] < c0['b'][0] and pg.evaluate("document.activeElement.getAttribute('aria-checked')") == 'false'
    pg.keyboard.press('Enter'); settle(pg, 250); assert pg.evaluate(COUNT)['on'] == c0['on']

    # ---- an off line keeps its place in the rating: it does not fade while it is off
    fade = pg.evaluate(f"""(() => {{ const id = {P['line0']!r}, now = Date.now(), D = 864e5;
      Prog.d.lines[id] = {{box: 2, seen: 3, clean: 3, last: now - 90 * D, due: now - 80 * D, g: [100, 100, 100], v: VER[id] || 1}}; Prog.save();
      return [Rating.games(Prog.d.lines[id], now, 'w', id), Rating.games(Prog.d.lines[id], Prog.d.lines[id].due, 'w', id)]; }})()""")
    print('fade:', fade); assert fade[0][1] < fade[1][1], ('a line past its review fades; read at its due date it does not', fade)

    # ---- Settings has the row, Help the questions (found by the words people type) and a button that goes there
    pg.click('#setBtn'); settle(pg, 400)
    row = pg.locator('#setSheet .bkchip'); assert row.count() == 1, 'Settings has the way in'
    row.click(); settle(pg, 400); assert pg.evaluate("S.view") == 'book' and pg.evaluate("document.getElementById('setSheet').hidden")
    pg.evaluate("go('course'); Help.open()"); settle(pg, 300)
    for words in ('turn off', 'hide', 'disable', 'pause', 'filter', 'skip'):
        pg.fill('#helpPanel input', words); pg.wait_for_timeout(150)
        assert 'Your book' in pg.locator('#helpBody').inner_text(), ('Help finds it by', words)
    assert 'admin' not in pg.locator('#helpPanel').inner_text().lower()
    pg.locator('#helpBody [data-book]').first.click(); settle(pg, 400)
    assert pg.evaluate("S.view") == 'book' and not pg.evaluate("Help.isOpen()")

    # ---- both themes: a switch that is off stands out from its card, and its knob from its track
    pg.evaluate("Lines.set([[Lines.tree('w').T[0].key, false]]); go('course'); go('book')"); settle(pg, 400)
    def lum(c):
        r, g, bl = [int(x) / 255 for x in re.findall(r'\d+', c)[:3]]; f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
        return .2126 * f(r) + .7152 * f(g) + .0722 * f(bl)
    cr = lambda x, y: (max(x, y) + .05) / (min(x, y) + .05)
    for theme in ('dark', 'light'):
        pg.evaluate(f"setSetting('theme', '{theme}')"); pg.wait_for_timeout(300)
        card = pg.evaluate("getComputedStyle(document.querySelector('.bkop')).backgroundColor"); track = pg.evaluate("getComputedStyle(document.querySelector('.bksw.off .knob')).backgroundColor")
        knob = pg.evaluate("getComputedStyle(document.querySelector('.bksw.off .knob'), '::after').backgroundColor")
        a, t_, k = lum(card), lum(track), lum(knob)
        print(theme, 'card', card, 'track', track, round(cr(a, t_), 2), 'knob', knob, round(cr(t_, k), 2))
        assert cr(a, t_) >= 3 and cr(t_, k) >= 3, (theme, card, track, knob)
        if theme == 'dark':
            assert a < .05, card
            pg.screenshot(path=str(out / 'lines_dark.png'))
    pg.evaluate("Lines.set([[Lines.tree('w').T[0].key, true]])")
    ctx.close()

    # ---- a phone: the same page in one column, every target big enough, nothing sideways, the way in on the first screen
    for w, h in ((390, 844), (360, 640)):
        ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True); ctx.add_init_script(PATHS); pg = ctx.new_page(); hook(pg)
        pg.goto(URL + 'train'); pg.wait_for_timeout(1300); settle(pg)
        chip = pg.locator('#view .bkchip'); bx = chip.bounding_box(); nav = pg.evaluate("document.querySelector('nav.tabs').getBoundingClientRect().top")
        assert bx['height'] >= 40 and bx['y'] + bx['height'] <= nav, ('the way in is on a phone\'s first screen', w, bx, nav)
        chip.tap(); settle(pg, 500); assert pg.evaluate("S.view") == 'book'
        key = pg.evaluate(PICK)
        pg.locator(f'[data-bkopen="{key["key"]}"]').tap(); settle(pg, 300); pg.locator(f'[data-bkopen="{key["les"]}"]').tap(); settle(pg, 300)
        small = pg.evaluate("""[...document.querySelectorAll('#view button, #view summary')].filter(e => e.offsetParent).map(e => { const r = e.getBoundingClientRect(); return [e.className || e.tagName, Math.round(r.width), Math.round(r.height)]; }).filter(x => x[1] < 40 || x[2] < 40)""")
        assert not small, (w, small[:6])
        wide = pg.evaluate("(() => { const a = document.querySelector('.app'); return [a.scrollWidth, a.clientWidth, [...document.querySelectorAll('#view *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1).length]; })()")
        assert wide[0] <= wide[1] and wide[2] == 0, (w, wide)
        pg.locator(f'.bksw[data-bksw="n:w:{key["line"]}"]').scroll_into_view_if_needed(); pg.wait_for_timeout(150)
        y0 = pg.locator(f'.bksw[data-bksw="n:w:{key["line"]}"]').bounding_box()['y']
        pg.locator(f'.bksw[data-bksw="n:w:{key["line"]}"]').tap(); settle(pg, 300)
        assert pg.evaluate(COUNT)['on'] == c0['on'] - 1
        y1 = pg.locator(f'.bksw[data-bksw="n:w:{key["line"]}"]').bounding_box()['y']
        assert abs(y1 - y0) < 1, ('the row tapped stays where it is', w, y0, y1, pg.evaluate("pageY()"))
        pg.screenshot(path=str(out / f'lines_phone_{w}.png'))
        # everything off on a phone: the practice games' menu says so once and leads to the switches
        pg.evaluate("Lines.side('w', false); Lines.side('b', false); go('sandbox')"); settle(pg, 500)
        go = pg.locator('#sbpanel [data-book]'); assert go.is_visible() and go.bounding_box()['height'] >= 40
        assert 'Nothing is on' in pg.locator('#view .sbsum').first.inner_text(), pg.locator('#view .sbsum').first.inner_text()
        go.tap(); settle(pg, 400); assert pg.evaluate("S.view") == 'book'
        ctx.close()

    # ---- a new visitor has no book yet: no way in, and the address leads to the start
    c2 = launch(p, house=False); ctx = c2.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL + '#book'); pg.wait_for_timeout(1300)
    assert pg.evaluate("S.view") != 'book' and pg.locator('.bkchip').count() == 0, pg.evaluate("S.view")
    c2.close(); b.close()
  assert not errors, errors[:5]
  print('OK')
finally:
  site.stop()
