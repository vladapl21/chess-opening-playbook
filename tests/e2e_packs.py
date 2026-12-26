"""Systems (packs): the library holds four answers to the e-pawn and two to the d-pawn for Black and three first moves for
White, and a player has one of each.

- With nothing chosen, the playbook is what it always was: no Caro-Kann and no London anywhere.
- Choosing the Caro-Kann in Settings swaps the chapters, the course units, the drills, the cards at a glance and the Sandbox.
- Progress in the other system is kept, and switching back brings everything back.
- A new player who already plays the Caro-Kann is offered it, and gets it.
- The same for White: the London swaps the White book, and the Sandbox opens with the d-pawn.
- The Scandinavian, the King's Indian (two chapters in place of the Slav's three) and the English switch the same way:
  chapters, units, a main line drilled clean, the plan at its end, the Sandbox's first move, and back again."""
from playwright.sync_api import sync_playwright
from e2e_white import click_move, drag, launch, out
from serve import Site
# over local HTTP: headless Chromium sometimes drops a file:// page's storage across a scripted reload
site = Site(); URL = site.start()
errors = []
E5 = ['italian', 'ruy', 'scotch', 'vienna', 'attacks']
WE4 = ['italian', 'e5x', 'caro', 'sic', 'scandi', 'pirc', 'french', 'rare']
WE4_UNITS = {'w-italian', 'w-sicilian', 'w-caro', 'w-2knights', 'w-philidor', 'w-defences', 'w-rare'}
LONDON_UNITS = {'w-london', 'w-lindian', 'w-lrare'}
# second steps inside the e-pawn repertoire: slot, variation, the house chapter it replaces, its chapter, its unit, the unit it replaces, a main line
QG = ['qgslav', 'qgacc', 'qgdecl', 'qgside', 'qgind', 'qgrare']      # the Queen's Gambit: an opening beside the e-pawn (slot whiteQG)
QG_UNITS = ['w-qgslav', 'w-qgacc', 'w-qgdecl', 'w-qgside', 'w-qgind', 'w-qgrare']
WVARS = [('whiteSic', 'open', 'sic', 'sico', 'w-sicopen', ('w-sicilian',), 'so-najdorf', 'Against the Sicilian'),
         ('whiteCaro', 'advance', 'caro', 'caroadv', 'w-caroadv', ('w-caro',), 'ca-main', 'Against the Caro-Kann'),
         ('whiteItalian', 'slow', 'italian', 'italians', 'w-italslow', ('w-italian', 'w-2knights'), 'sl-main', 'Your bishop on move three'),
         ('whiteItalian', 'ruy', 'italian', 'ruy', 'w-ruy', ('w-italian', 'w-2knights'), 'rl-main', 'Your bishop on move three'),
         # the French shares its unit with the Scandinavian and the Pirc, so no unit goes: that unit gives the French up (below)
         ('whiteFrench', 'exchange', 'french', 'frenchx', 'w-frenchx', (), 'fx-main', 'Against the French')]


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def shape(pg):
    return pg.evaluate("""({chapters: BOOKS.b.chapters.map(c => c.id), all: BOOKS.b.full.chapters.length, units: COURSE.map(U => U.id),
        lines: BOOKS.b.lines.length, drill: BOOKS.b.drillable.length, cheat: BOOKS.b.cheat.length, white: BOOKS.w.chapters.length,
        first: (() => { useSide('b'); const e4 = N[0].k.find(k => N[k].u === 'e2e4'); return sbMyKids(e4).map(c => N[c].u); })()})""")


def wshape(pg):
    return pg.evaluate("""(() => { useSide('w'); return {chapters: BOOKS.w.chapters.map(c => c.id), all: BOOKS.w.full.chapters.length,
        units: COURSE.map(U => U.id), lines: BOOKS.w.lines.length, cheat: BOOKS.w.cheat.length, black: BOOKS.b.chapters.length,
        first: N[BOOKS.w.e4].u, roots: N[0].k.filter(k => BOOKS.w.lines.some(l => l.n[1] === k)).map(k => N[k].u)}; })()""")


def switch(pg, ask, name='aqua_alpaca'):
    pg.click('#setBtn'); pg.wait_for_timeout(300)
    pg.click('#setPanel .repdet > summary'); pg.wait_for_timeout(200)
    pg.click(f'#setPanel [data-packask="{ask}"]'); pg.wait_for_timeout(200); pg.fill('#repName', name)
    pg.evaluate("window.__before = 1"); pg.click('.repask [type=submit]')
    pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined' && typeof PERSONA !== 'undefined'"); pg.wait_for_timeout(900)


def drill_clean(pg):
    for _ in range(120):
        st = pg.evaluate("({state: S.drill.state, busy: S.drill.busy})")
        if st['state'] == 'done': break
        if st['busy']: pg.wait_for_timeout(200); continue
        u = pg.evaluate("N[LINES[S.drill.id].n[S.drill.i + 1]].u")
        if u in ('e8g8', 'e8c8', 'e1g1', 'e1c1'): drag(pg, u[:2], u[0].replace('e', 'h' if u[2] == 'g' else 'a') + u[1])
        else: click_move(pg, u[:2], u[2:4])
        pg.wait_for_timeout(750)
    return pg.evaluate("S.drill.state")


with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); hook(pg)
    pg.goto(URL); pg.wait_for_timeout(1000)
    a = shape(pg); print('default:', {k: (v if k != 'units' else len(v)) for k, v in a.items()})
    assert 'caro' not in a['chapters'] and a['chapters'][:5] == E5 and a['all'] == len(a['chapters']) + 9
    assert 'b-caro' not in a['units'] and len(a['units']) == 17 and a['first'] == ['e7e5']
    assert pg.evaluate("Object.keys(LIDX.b).some(l => l.startsWith('bck-'))") is False

    # some progress in the first system, then switch
    pg.evaluate("useSide('b'); startDrillLine('bi-main')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done'
    pg.click('#setBtn'); pg.wait_for_timeout(300)
    assert not pg.locator('#setPanel [data-packask="blackE4:caro"]').is_visible(), 'the repertoire is folded away'
    pg.click('#setPanel .repdet > summary'); pg.wait_for_timeout(200)
    rows = pg.locator('#setPanel [data-packask]').all_inner_texts(); print('settings:', rows); assert len(rows) == 11 + 2 * len(set(w[0] for w in WVARS)) + 1 + 2   # White 3, the e-pawn 5, the d-pawn 3, the steps two each, and a third for the bishop on move three
    pg.click('#setPanel [data-packask="blackE4:caro"]'); pg.wait_for_timeout(200)
    assert pg.evaluate("PICKS.blackE4 || null") is None and pg.locator('#repName').count() == 1, 'a tap alone switches nothing'
    pg.fill('#repName', 'somebody'); assert pg.is_disabled('.repask [type=submit]')
    pg.screenshot(path=out + 'p_confirm.png')
    pg.fill('#repName', 'vladapl'); assert pg.is_disabled('.repask [type=submit]'), 'only the house account confirms'
    pg.fill('#repName', 'Aqua_Alpaca'); assert not pg.is_disabled('.repask [type=submit]')
    pg.evaluate("window.__before = 1"); pg.click('.repask [type=submit]')
    pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined' && typeof PERSONA !== 'undefined'"); pg.wait_for_timeout(900)
    print('after the switch:', pg.evaluate("[localStorage.getItem('playbook-packs'), JSON.stringify(Prog.d.packs), JSON.stringify(PICKS), PERSONA, performance.getEntriesByType('navigation')[0].type]"))
    c = shape(pg); print('caro:', {k: (v if k != 'units' else len(v)) for k, v in c.items()})
    assert c['chapters'][0] != 'italian' and 'caro' in c['chapters'] and not set(E5) & set(c['chapters']) and {'slav', 'london', 'd4x', 'other'} <= set(c['chapters'])
    assert 'b-caro' in c['units'] and not {'b-italian', 'b-scotch', 'b-ruy', 'b-vienna'} & set(c['units']) and 'b-slav' in c['units'] and 'w-italian' in c['units']
    assert c['first'] == ['c7c6'] and c['white'] == a['white']
    assert pg.evaluate("Prog.rec('bi-main').clean") == 1, 'progress in the other system is kept'
    assert pg.evaluate("[PICKS.blackE4, Prog.d.packs.blackE4]") == ['caro', 'caro']

    # the Caro-Kann is a full part of the book: chapter page, lesson with a plan, drill, cards at a glance, course unit, Sandbox
    pg.evaluate("useSide('b'); S.chapter = 'caro'; go('learn')"); pg.wait_for_timeout(500)
    txt = pg.inner_text('#view'); assert 'against the e-pawn' in txt and 'The Advance Variation' in txt and 'The Classical: take, then the bishop out' in txt
    pg.screenshot(path=out + 'p_chapter.png', full_page=True)
    # (the plan written for the lesson shows at the move it was written for: the build plays the line on from there, until the king is castled)
    pg.evaluate("openLine('bck-main', LINES['bck-main'].n.length - 1 - (LINES['bck-main'].dp || 0))"); pg.wait_for_timeout(700)
    assert 'Dark bishop, castle, then the c-pawn' in pg.inner_text('#view'); pg.screenshot(path=out + 'p_lesson.png')
    pg.evaluate("startDrillLine('bck-main-bd3')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done'
    assert pg.evaluate("Prog.rec('bck-main-bd3').clean") == 1
    pg.evaluate("S.lview = 'glance'; S.chapter = 'caro'; go('learn')"); pg.wait_for_timeout(400); ch = pg.inner_text('#view')
    assert pg.locator('#view .ccard').count() == pg.evaluate("glanceCards(CHAPTERS.caro).length") > 0 and 'Mirror the bishop' not in ch
    glance = pg.evaluate("DATA.chapters.flatMap(C => glanceCards(C)).map(c => c.rule)"); assert 'Bishop out before the e-pawn' in glance and 'Mirror the bishop' not in glance
    pg.evaluate("S.lview = 'lessons'")
    pg.evaluate("go('course')"); pg.wait_for_timeout(400); pg.evaluate("S.unit = 'b-caro'; S.slide = 0; go('unit')"); pg.wait_for_timeout(500)
    assert 'Two pawn moves in every game' in pg.inner_text('#view'); pg.screenshot(path=out + 'p_unit.png')
    seen = set()
    pg.evaluate("useSide('b'); SB_STATE.b.scope = 'caro'; SB_STATE.w.scope = 'none'; SB_STATE.w.odds = SB_STATE.b.odds = 'even'; go('sandbox')"); pg.wait_for_timeout(300)
    for k in range(4):
        pg.evaluate("sbStart()"); pg.wait_for_timeout(500)
        for _ in range(80):
            st = pg.evaluate("({state: S.drill.state, busy: S.drill.busy})")
            if st['state'] == 'done': break
            if st['busy']: pg.wait_for_timeout(250); continue
            u = pg.evaluate("(() => { const ks = sbMyKids(sbAt(S.drill)); return ks.length ? N[ks[0]].u : null; })()")
            if not u: break
            if u in ('e8g8', 'e8c8'): drag(pg, 'e8', 'h8' if u[2] == 'g' else 'a8')
            else: click_move(pg, u[:2], u[2:4])
            pg.wait_for_timeout(800)
        seen.add(pg.evaluate("chapterOf(lessonOf(S.drill.line || sbLinesThrough(S.drill.node)[0])).id"))
    print('sandbox games stayed in:', seen); assert seen == {'caro'}
    assert pg.evaluate('document.documentElement.scrollWidth') <= 1280

    # and back
    pg.evaluate("go('course')"); pg.click('#setBtn'); pg.wait_for_timeout(300)
    pg.click('#setPanel .repdet > summary'); pg.wait_for_timeout(200)
    assert pg.get_attribute('#setPanel [data-packask="blackE4:caro"]', 'aria-pressed') == 'true'
    pg.click('#setPanel [data-packask="blackE4:e5"]'); pg.wait_for_timeout(200); pg.fill('#repName', 'aqua_alpaca')
    pg.evaluate("window.__before = 1"); pg.click('.repask [type=submit]')
    pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined' && typeof PERSONA !== 'undefined'"); pg.wait_for_timeout(900)
    d = shape(pg); assert d['chapters'] == a['chapters'] and d['units'] == a['units'] and d['first'] == ['e7e5'] and d['lines'] == a['lines']
    kept = pg.evaluate("[Prog.rec('bck-main-bd3'), Prog.rec('bi-main')]"); print('kept through the switch back:', kept)
    assert kept[0]['clean'] >= 1 and kept[1]['clean'] == 1, kept     # a Sandbox game can end on the Caro-Kann line and count for it too
    print('switched back: the same', len(d['chapters']), 'chapters and', len(d['units']), 'units')

    # a new player who already plays the Caro-Kann is offered it first, as ready
    cards = pg.evaluate("""makeChoices({slots: {blackE4: {n: 20, opts: {caro: {n: 15, w: 8, l: 6, d: 1}, e5: {n: 5, w: 2, l: 3, d: 0}}},
        blackD4: {n: 12, opts: {slav: {n: 12, w: 6, l: 5, d: 1}}}}}).map(c => [c.id, (c.opts || []).map(o => [o.id, !!o.ready])])""")
    print('cards for a Caro-Kann player:', cards[:3])
    # (no games with White among those read: the three first choices are asked of everyone, and with no games of a kind the pick is the player's own)
    assert cards[0] == ['white', [['e4', True], ['d4', True], ['flank', True]]], cards[0]
    assert cards[1] == ['blackE4', [['caro', True], ['e5', True], ['sicilian', True], ['scandi', True], ['french', True]]], cards[1]
    # the Sicilian has two variations, so "which Sicilian?" is a card of its own: a second step, shown once the Sicilian is picked
    assert cards[2] == ['blackSic', [['kan', True], ['dragon', True]]], cards[2]
    assert pg.evaluate("makeChoices({slots: {blackE4: {n: 20, opts: {e5: {n: 20, w: 9, l: 9, d: 2}}}}}).find(c => c.id === 'blackSic').within") == ['blackE4', 'sicilian']
    own = pg.evaluate("""makeChoices({slots: {blackE4: {n: 20, opts: {sicilian: {n: 20, w: 9, l: 9, d: 2}}}, blackSic: {n: 20, opts: {dragon: {n: 14, w: 7, l: 6, d: 1}, kan: {n: 6, w: 2, l: 3, d: 1}}}}})
        .find(c => c.id === 'blackSic').opts.map(o => o.id)"""); assert own == ['dragon', 'kan'], own       # a Dragon player sees the Dragon first
    assert cards[3] == ['blackD4', [['slav', True], ['kid', True], ['qgd', True]]] and cards[4][0] == 'order', 'the d-pawn has a second system now, so it gets a card'
    three = pg.evaluate("""makeChoices({slots: {blackE4: {n: 20, opts: {sicilian: {n: 16, w: 8, l: 7, d: 1}, e5: {n: 4, w: 2, l: 2, d: 0}}}}}).find(c => c.id === 'blackE4').opts.map(o => o.id)""")
    assert three == ['sicilian', 'e5', 'caro', 'scandi', 'french'], three

    # the Sicilian is a pack too
    pg.evaluate("Prog.d.packs = {blackE4: 'sicilian', updated: Date.now()}; Prog.save(); window.__before = 1; syncPacks()")
    pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined' && typeof PERSONA !== 'undefined'"); pg.wait_for_timeout(900)
    s3 = shape(pg); print('sicilian:', s3['chapters'], s3['first'])
    assert 'sicilian' in s3['chapters'] and 'caro' not in s3['chapters'] and not set(E5) & set(s3['chapters']) and s3['first'] == ['c7c5'] and 'b-sicilian' in s3['units']
    pg.evaluate("useSide('b'); startDrillLine('bsi-open')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done'
    pg.evaluate("openLine('bsi-open')"); pg.wait_for_timeout(400); pg.keyboard.press('End'); pg.wait_for_timeout(400); pg.screenshot(path=out + 'p_sicilian.png')
    # the Sicilian's second step: the Kan until the Dragon is picked. The row is in Advanced settings only while the Sicilian is in play
    assert 'dragon' not in s3['chapters'] and 'b-dragon' not in s3['units'] and pg.evaluate("slotOn(BOOKS.b, 'blackSic') && packOf(BOOKS.b, 'blackSic')") == 'kan'
    pg.evaluate("go('course')"); switch(pg, 'blackSic:dragon')
    dr = shape(pg); print('dragon:', dr['chapters'], dr['first'])
    assert 'dragon' in dr['chapters'] and 'sicilian' not in dr['chapters'] and not set(E5) & set(dr['chapters']) and dr['first'] == ['c7c5'] and 'b-dragon' in dr['units'] and 'b-sicilian' not in dr['units']
    assert pg.evaluate("(() => { useSide('b'); let i = 0; for (const u of ['e2e4', 'c7c5', 'g1f3']) i = N[i].k.find(k => N[k].u === u); return sbMyKids(i).map(c => N[c].u); })()") == ['d7d6'], 'one position, one move: the Dragon\'s second move, not the Kan\'s'
    for lid in ('bdr-yugo', 'bdr-classical'):
        pg.evaluate(f"useSide('b'); startDrillLine('{lid}')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done', lid
    assert pg.evaluate("!!planOf('bdr-classical')")
    pg.evaluate("useSide('b'); S.chapter = 'dragon'; go('learn')"); pg.wait_for_timeout(500)
    txt = pg.inner_text('#view'); assert 'the long diagonal' in txt and 'The Yugoslav Attack' in txt and 'The Classical Dragon' in txt; pg.screenshot(path=out + 'p_dragon.png')
    pg.click('#setBtn'); pg.wait_for_timeout(300); pg.click('#setPanel .repdet > summary'); pg.wait_for_timeout(200)
    rows = pg.evaluate("[...document.querySelectorAll('#setPanel .repbody .setrow > b')].map(b => b.textContent)"); print('rows with the Sicilian on:', rows)
    assert 'Your Sicilian' in rows and pg.get_attribute('#setPanel [data-packask="blackSic:dragon"]', 'aria-pressed') == 'true'
    pg.evaluate("Rep.open = false; Settings.close()")
    pg.evaluate("Prog.d.packs = Object.assign({}, Prog.d.packs, {blackE4: 'e5', updated: Date.now()}); Prog.save(); window.__before = 1; syncPacks()")
    pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined' && typeof PERSONA !== 'undefined'"); pg.wait_for_timeout(900)
    # back on the e-pawn: no Sicilian chapter of either kind, and no row for its second step, though the Dragon stays picked for next time
    assert shape(pg)['chapters'] == a['chapters'] and pg.evaluate("slotOn(BOOKS.b, 'blackSic')") is False and pg.evaluate("Prog.d.packs.blackSic") == 'dragon'
    pg.click('#setBtn'); pg.wait_for_timeout(300); pg.click('#setPanel .repdet > summary'); pg.wait_for_timeout(200)
    assert 'Your Sicilian' not in pg.evaluate("[...document.querySelectorAll('#setPanel .repbody .setrow > b')].map(b => b.textContent)"); pg.evaluate("Rep.open = false; Settings.close()")
    assert pg.evaluate("Prog.rec('bdr-yugo').clean") == 1, 'the Dragon\'s record is kept'
    pg.evaluate("Prog.d.packs = {blackE4: 'e5', updated: Date.now()}; Prog.save(); window.__before = 1; syncPacks()"); pg.wait_for_timeout(1200)

    # the London is a pack for White, beside the e-pawn
    w0 = wshape(pg); print('white default:', {k: (v if k != 'units' else len(v)) for k, v in w0.items()})
    assert w0['chapters'] == WE4 and w0['all'] == len(WE4) + 6 + len(WVARS) + len(QG) and w0['first'] == 'e2e4' and w0['roots'] == ['e2e4']
    assert not LONDON_UNITS & set(w0['units']) and WE4_UNITS <= set(w0['units'])
    assert pg.evaluate("Object.keys(LIDX.w).some(l => l.startsWith('ld-'))") is False
    pg.evaluate("useSide('w'); startDrillLine('setup')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done'
    pg.evaluate("go('course')"); switch(pg, 'white:d4')
    w1 = wshape(pg); print('london:', {k: (v if k != 'units' else len(v)) for k, v in w1.items()})
    assert w1['chapters'] == ['london', 'lindian', 'lrare'] and w1['first'] == 'd2d4' and w1['roots'] == ['d2d4'] and w1['black'] == len(a['chapters'])
    assert LONDON_UNITS <= set(w1['units']) and not WE4_UNITS & set(w1['units']) and 'b-slav' in w1['units']
    assert pg.evaluate("[PICKS.white, Prog.d.packs.white, Prog.rec('setup').clean]") == ['d4', 'd4', 1]
    pg.evaluate("useSide('w'); S.chapter = 'london'; go('learn')"); pg.wait_for_timeout(500)
    txt = pg.inner_text('#view'); assert 'one order' in txt and 'The setup' in txt, txt[:400]
    pg.screenshot(path=out + 'p_london_chapter.png', full_page=True)
    pg.evaluate("openLine('ld-setup')"); pg.wait_for_timeout(500); pg.keyboard.press('End'); pg.wait_for_timeout(500)
    assert 'Castle, then the knight into the hole' in pg.inner_text('#view'); pg.screenshot(path=out + 'p_london_lesson.png')
    for lid in ('ld-setup', 'ld-trick', 'lr-englund'):
        pg.evaluate(f"useSide('w'); startDrillLine('{lid}')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done', lid
    assert pg.evaluate("Prog.rec('ld-trick').clean") == 1
    assert pg.evaluate("DRILLSET.has('lr-englund-trap')") is False, 'the line that shows the trap is never drilled'
    glance = pg.evaluate("DATA.chapters.flatMap(C => glanceCards(C)).map(c => c.rule)")
    assert 'Bishop out before the e-pawn' in glance and 'Get the bishop out first' not in glance, glance[:6]
    pg.evaluate("go('course')"); pg.wait_for_timeout(400); pg.evaluate("S.unit = 'w-london'; S.slide = 0; go('unit')"); pg.wait_for_timeout(500)
    assert 'Bishop out first' in pg.inner_text('#view'); pg.screenshot(path=out + 'p_london_unit.png')
    seen = set()
    pg.evaluate("useSide('w'); SB_STATE.w.scope = 'london'; SB_STATE.b.scope = 'none'; SB_STATE.w.odds = SB_STATE.b.odds = 'even'; go('sandbox')"); pg.wait_for_timeout(300)
    for k in range(3):
        pg.evaluate("sbStart()"); pg.wait_for_timeout(900)
        assert pg.evaluate("N[S.drill.hist[1]].u") == 'd2d4', 'the Sandbox opens with the d-pawn'
        for _ in range(80):
            st = pg.evaluate("({state: S.drill.state, busy: S.drill.busy})")
            if st['state'] == 'done': break
            if st['busy']: pg.wait_for_timeout(250); continue
            u = pg.evaluate("(() => { const ks = sbMyKids(sbAt(S.drill)); return ks.length ? N[ks[0]].u : null; })()")
            if not u: break
            if u in ('e1g1', 'e1c1'): drag(pg, 'e1', 'h1' if u[2] == 'g' else 'a1')
            else: click_move(pg, u[:2], u[2:4])
            pg.wait_for_timeout(800)
        seen.add(pg.evaluate("chapterOf(lessonOf(S.drill.line || sbLinesThrough(S.drill.node)[0])).id"))
    print('London sandbox games stayed in:', seen); assert seen <= {'london', 'lindian', 'lrare'} and seen
    assert pg.evaluate('document.documentElement.scrollWidth') <= 1280
    # the records as they stand before switching back (a London practice game can end on the same line and add to it)
    kept = pg.evaluate("[Prog.rec('setup').clean, Prog.rec('ld-trick').clean]"); assert kept[0] == 1 and kept[1] >= 1, kept
    pg.evaluate("go('course')"); switch(pg, 'white:e4')
    w2 = wshape(pg); assert w2['chapters'] == WE4 and w2['units'] == w0['units'] and w2['lines'] == w0['lines'] and w2['first'] == 'e2e4'
    assert pg.evaluate("[Prog.rec('setup').clean, Prog.rec('ld-trick').clean]") == kept, 'switching back keeps both systems\' records'
    print('White switched back: the same', len(w2['chapters']), 'chapters and', len(w2['units']), 'units')
    wc = pg.evaluate("""makeChoices({slots: {white: {n: 30, opts: {d4: {n: 24, w: 12, l: 10, d: 2}, e4: {n: 6, w: 3, l: 3, d: 0}}}}}).map(c => [c.id, (c.opts || []).map(o => [o.id, !!o.ready])])""")
    print('cards for a d-pawn player:', wc[:1]); assert wc[0] == ['white', [['d4', True], ['e4', True], ['flank', True]]], wc[0]

    # the three newer systems: each swaps its chapters and units, its main line drills clean and ends with a plan, and it switches back
    base_b, base_w = shape(pg), wshape(pg)
    pg.evaluate("go('course')"); switch(pg, 'blackE4:scandi')
    n1 = shape(pg); print('scandinavian:', n1['chapters'], n1['first'])
    assert n1['chapters'][0] == 'scandi' and not set(E5) & set(n1['chapters']) and n1['first'] == ['d7d5'] and 'b-scandi' in n1['units'] and {'slav', 'other'} <= set(n1['chapters'])
    pg.evaluate("useSide('b'); startDrillLine('bsc-main')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done'
    assert pg.evaluate("!!planOf('bsc-main')") and pg.evaluate("planOf('bsc-main').h") in pg.inner_text('#view'), 'a clean drill ends with the plan'
    pg.evaluate("go('course')"); switch(pg, 'blackD4:kid')
    n2 = shape(pg); print('king\'s indian:', n2['chapters'])
    assert {'kid', 'kidx', 'scandi', 'other'} <= set(n2['chapters']) and not {'slav', 'london', 'd4x'} & set(n2['chapters']) and {'b-kid', 'b-kidx'} <= set(n2['units']) and 'b-slav' not in n2['units']
    assert pg.evaluate("(() => { useSide('b'); const d4 = N[0].k.find(k => N[k].u === 'd2d4'); return sbMyKids(d4).map(c => N[c].u); })()") == ['g8f6']
    for lid in ('bki-main', 'bkx-london'):
        pg.evaluate(f"useSide('b'); startDrillLine('{lid}')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done', lid
    pg.evaluate("useSide('b'); S.chapter = 'kid'; go('learn')"); pg.wait_for_timeout(500)
    txt = pg.inner_text('#view'); assert 'then strike' in txt and 'The Four Pawns Attack' in txt and 'The Classical: castle, then the e-pawn' in txt; pg.screenshot(path=out + 'p_kid.png')
    pg.evaluate("go('course')"); switch(pg, 'white:flank')
    n3 = wshape(pg); print('english:', n3['chapters'], n3['first'])
    assert n3['chapters'] == ['english', 'engsym', 'engrare'] and n3['first'] == 'c2c4' and n3['roots'] == ['c2c4'] and {'w-english', 'w-engsym', 'w-engrare'} <= set(n3['units']) and not WE4_UNITS & set(n3['units'])
    pg.evaluate("useSide('w'); startDrillLine('en-main')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done'
    pg.evaluate("useSide('w'); S.chapter = 'english'; go('learn')"); pg.wait_for_timeout(500)
    txt = pg.inner_text('#view'); assert 'one square' in txt and 'Black opens the middle' in txt; pg.screenshot(path=out + 'p_english.png')
    pg.evaluate("useSide('w'); SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; SB_STATE.w.odds = SB_STATE.b.odds = 'even'; go('sandbox')"); pg.wait_for_timeout(300); pg.evaluate("sbStart()"); pg.wait_for_timeout(1200)
    assert pg.evaluate("N[S.drill.hist[1]].u") == 'c2c4', 'the Sandbox opens with the c-pawn'
    assert pg.evaluate('document.documentElement.scrollWidth') <= 1280
    for ask in ('white:e4', 'blackD4:slav', 'blackE4:e5'):
        pg.evaluate("go('course')"); switch(pg, ask)
    e_b, e_w = shape(pg), wshape(pg)
    assert e_b['chapters'] == base_b['chapters'] and e_b['units'] == base_b['units'] and e_b['lines'] == base_b['lines'] and e_w['chapters'] == base_w['chapters'] and e_w['lines'] == base_w['lines']
    assert pg.evaluate("['bsc-main', 'bki-main', 'bkx-london', 'en-main'].map(l => Prog.rec(l).clean)") == [1, 1, 1, 1], 'records in the other systems are kept'
    print('the Scandinavian, the King\'s Indian and the English switch in and out')

    # variations inside the e-pawn repertoire: each swaps one chapter and one unit and nothing else, drills clean, and has its
    # row in Advanced settings only while the e-pawn is White's first move
    for slot, var, old_ch, new_ch, unit, old_unit, main, label in WVARS:
        pg.evaluate("go('course')"); switch(pg, f'{slot}:{var}')
        v = wshape(pg); print(f'{slot}:{var}:', v['chapters'])
        assert v['chapters'] == [new_ch if c == old_ch else c for c in WE4] or set(v['chapters']) == (set(WE4) - {old_ch}) | {new_ch}, v['chapters']
        assert unit in v['units'] and not set(old_unit) & set(v['units']) and v['first'] == 'e2e4' and (WE4_UNITS - set(old_unit)) <= set(v['units'])
        pg.evaluate(f"useSide('w'); startDrillLine('{main}')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done', main
        assert pg.evaluate(f"!!planOf('{main}')")
        pg.evaluate(f"useSide('w'); S.chapter = '{new_ch}'; go('learn')"); pg.wait_for_timeout(500); pg.screenshot(path=out + f'p_{new_ch}.png')
        assert pg.evaluate('document.documentElement.scrollWidth') <= 1280
        pg.evaluate("go('course')"); switch(pg, 'white:d4')
        assert pg.evaluate(f"slotOn(BOOKS.w, '{slot}')") is False and new_ch not in wshape(pg)['chapters']
        pg.click('#setBtn'); pg.wait_for_timeout(300); pg.click('#setPanel .repdet > summary'); pg.wait_for_timeout(200)
        assert label not in pg.evaluate("[...document.querySelectorAll('#setPanel .repbody .setrow > b')].map(b => b.textContent)"); pg.evaluate("Rep.open = false; Settings.close()")
        pg.evaluate("go('course')"); switch(pg, 'white:e4')
        assert new_ch in wshape(pg)['chapters'], 'the variation is still picked when the e-pawn comes back'
        pg.click('#setBtn'); pg.wait_for_timeout(300); pg.click('#setPanel .repdet > summary'); pg.wait_for_timeout(200)
        assert label in pg.evaluate("[...document.querySelectorAll('#setPanel .repbody .setrow > b')].map(b => b.textContent)"); pg.evaluate("Rep.open = false; Settings.close()")
        pg.evaluate("go('course')"); switch(pg, f"{slot}:{pg.evaluate(f'BOOKS.w.packs.{slot}.default')}")
        e = wshape(pg); assert e['chapters'] == base_w['chapters'] and e['lines'] == base_w['lines'] and e['units'] == base_w['units'], (slot, 'back to the house book')
        assert pg.evaluate(f"Prog.rec('{main}').clean") == 1
    # The French's unit holds two other openings. With the Exchange in play it keeps its id and its place, gives the
    # French's lessons, picture and games up, and the Exchange's own unit comes straight after it. A unit's games are
    # only down the lines of the variation in play, in both units.
    unit = "(() => { const U = UNIT['w-defences'], X = DEEPOF['x-w-defences']; return {t: U.title, les: U.lessons.concat(U.deeper), lines: U.lines, gone: U.lines.filter(l => !LINES[l]).length, idea: U.idea.length, parts: X.units.map(P => P.title), xt: X.title, order: COURSE.map(U => U.id), fx: (UNIT['w-frenchx'] || {lines: []}).lines, dive: !!DEEPOF['x-w-frenchx']}; })()"
    h = pg.evaluate("useSide('w'), " + unit)
    assert h['t'] == 'Scandinavian, Pirc & French' and any(l.startswith('fr-') for l in h['les']) and h['idea'] == 4 and len(h['parts']) == 3 and any(l.startswith('fr-') for l in h['lines']) and not h['fx'] and not h['dive'], h
    pg.evaluate("go('course')"); switch(pg, 'whiteFrench:exchange')
    x = pg.evaluate("useSide('w'), " + unit); print('the French unit with the Exchange in play:', x['t'], x['parts'], x['order'][x['order'].index('w-defences'):][:2])
    assert x['t'] == 'Scandinavian & Pirc' and x['xt'] == 'Scandinavian & Pirc' and not any(l.startswith('fr-') for l in x['les'] + x['lines']) and len(x['les']) == len(h['les']) - 4, x
    assert x['gone'] == 0 and len(x['lines']) == len(h['lines']) - 1 and x['idea'] == 3 and x['parts'] == h['parts'][:2], x
    assert x['order'][x['order'].index('w-defences') + 1] == 'w-frenchx' and len(x['fx']) == 3 and x['dive'], x
    pg.evaluate("useSide('w'); openUnit('w-defences')"); pg.wait_for_timeout(500); t = pg.inner_text('#view')
    assert 'Scandinavian & Pirc' in t and 'French' not in t, 'the unit page names the two openings it still has'
    pg.evaluate("openUnit('w-frenchx')"); pg.wait_for_timeout(500); pg.screenshot(path=out + 'p_frenchx_unit.png'); assert 'The French: trade and open' in pg.inner_text('#view')
    pg.evaluate("go('course')"); switch(pg, 'whiteFrench:advance')
    assert pg.evaluate("useSide('w'), " + unit) == h, 'back on the push past, the unit is whole again'
    print('the unit that holds the French gives it up to the Exchange and takes it back')

    # a card for a second step inside the e-pawn repertoire comes only when the player's own games go the other way
    cs = pg.evaluate("""[makeChoices({slots: {white: {n: 40, opts: {e4: {n: 40, w: 20, l: 18, d: 2}}}, whiteSic: {n: 3, opts: {open: {n: 3, w: 1, l: 2, d: 0}}}}}).map(c => c.id),
        makeChoices({slots: {white: {n: 40, opts: {e4: {n: 40, w: 20, l: 18, d: 2}}}, whiteSic: {n: 8, opts: {open: {n: 6, w: 3, l: 3, d: 0}, alapin: {n: 2, w: 1, l: 1, d: 0}}}}}).filter(c => c.id === 'whiteSic').map(c => [c.within, c.opts.map(o => o.id)])]""")
    assert 'whiteSic' not in cs[0] and cs[1] == [[['white', 'e4'], ['open', 'alapin']]], cs
    assert 'whiteSic' not in pg.evaluate("makeChoices({slots: {white: {n: 40, opts: {e4: {n: 40, w: 20, l: 18, d: 2}}}, whiteSic: {n: 12, opts: {alapin: {n: 10, w: 5, l: 5, d: 0}, open: {n: 2, w: 1, l: 1, d: 0}}}}}).map(c => c.id)"), 'a player who already plays the first variation is not asked'
    print('variations inside the e-pawn repertoire switch in and out:', [w[1] for w in WVARS])

    # ---- the Queen's Gambit sits beside the e-pawn: added from Your book with one tap, nothing put away
    if pg.evaluate("Object.keys(PICKS).length"):
        pg.evaluate("Prog.d.packs = {updated: Date.now()}; Prog.save(); window.__before = 1; syncPacks()"); pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined'"); pg.wait_for_timeout(900)
    g0 = wshape(pg); assert g0['chapters'] == WE4 and not set(QG_UNITS) & set(g0['units']), g0['chapters']
    n0 = pg.evaluate("Lines.count('w')[1]"); u0 = pg.evaluate("COURSE.filter(U => !U.soon).map(U => [U.id, unitOpen(U)])")
    pg.evaluate("go('book')"); pg.wait_for_timeout(500)
    add = pg.locator('.bkadd'); assert add.count() == 1 and 'Queen\'s Gambit' in add.inner_text() and pg.locator('.bkcol').nth(1).locator('.bkadd').count() == 0, 'the add row is at the foot of White\'s column'
    pg.evaluate("window.__before = 1"); add.locator('button').click()
    pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined' && typeof PERSONA !== 'undefined'"); pg.wait_for_timeout(900)
    g1 = wshape(pg); print('with the Queen\'s Gambit:', {k: (v if k != 'units' else len(v)) for k, v in g1.items()})
    assert g1['chapters'] == WE4 + QG and g1['first'] == 'e2e4' and g1['roots'] == ['e2e4', 'd2d4'], (g1['chapters'], g1['roots'])
    assert pg.evaluate("[PICKS.whiteQG, Prog.d.packs.whiteQG, S.view]") == ['qg', 'qg', 'book'] and pg.locator('.bkadd').count() == 0, 'added without a username, and the page is still Your book'
    # with it White's column is in two groups, each with one switch over its openings (the opening being learnt is one tap
    # from being all that is asked for); Black's column has none
    GRP = "[...document.querySelectorAll('.bkcol')].map(c => [...c.querySelectorAll('.bkgrp')].map(g => g.innerText.replace(/\\s+/g, ' ').trim()))"
    WST = "Lines.tree('w').T.map(x => Lines.stateOf(Lines.tally('w', Lines.linesOf(x))))"
    assert pg.evaluate(GRP) == [[f'The e-pawn {len(WE4)} openings', f"The Queen's Gambit {len(QG)} openings"], []], pg.evaluate(GRP)
    assert pg.evaluate("[...document.querySelector('.bkcol').children].map(e => e.classList.contains('bkgrp') ? 'g' : e.classList.contains('bkop') ? 'o' : '').join('')") == 'g' + 'o' * len(WE4) + 'g' + 'o' * len(QG)
    base = pg.locator('[data-bksw="g:w:base"]'); assert base.get_attribute('role') == 'checkbox' and base.get_attribute('aria-checked') == 'true' and base.get_attribute('aria-label') == 'The e-pawn'
    base.click(); pg.wait_for_timeout(300)
    assert pg.evaluate(WST) == ['off'] * len(WE4) + ['on'] * len(QG) and pg.evaluate(GRP)[0][0] == f'The e-pawn {len(WE4)} openings · off'
    assert base.get_attribute('aria-checked') == 'false' and pg.evaluate("document.activeElement.dataset.bksw") == 'g:w:base', 'the switch keeps the focus'
    assert pg.evaluate("Lines.ops().slice(0, 2)") == [len(QG) + pg.evaluate("Lines.tree('b').T.length"), len(WE4) + len(QG) + pg.evaluate("Lines.tree('b').T.length")]
    toast = pg.locator('#toast'); assert 'The e-pawn: all off' in toast.inner_text() and toast.locator('button').inner_text() == 'Undo'
    toast.locator('button').click(); pg.wait_for_timeout(300); assert pg.evaluate(WST) == ['on'] * (len(WE4) + len(QG)), 'Undo puts the group back'
    base.click(); pg.wait_for_timeout(250); pg.locator('.bkcol').first.locator('.bkop > .bkrow > .bksw').first.click(); pg.wait_for_timeout(250)
    assert base.get_attribute('aria-checked') == 'mixed' and pg.evaluate(GRP)[0][0] == f'The e-pawn 1 of {len(WE4)} openings on'
    base.click(); pg.wait_for_timeout(250); assert pg.evaluate(WST) == ['off'] * len(WE4) + ['on'] * len(QG), 'a group with something on goes off'
    qgsw = pg.locator('[data-bksw="g:w:whiteQG"]'); qgsw.click(); pg.wait_for_timeout(250); assert pg.evaluate(WST) == ['off'] * (len(WE4) + len(QG)) and qgsw.get_attribute('aria-checked') == 'false'
    qgsw.click(); pg.wait_for_timeout(250); base.click(); pg.wait_for_timeout(250); assert pg.evaluate(WST) == ['on'] * (len(WE4) + len(QG))
    vp = pg.viewport_size; pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(400)      # a phone: the switch is a target, the row fits
    gb = pg.evaluate("[...document.querySelectorAll('.bkgrp')].map(g => { const r = g.querySelector('.bksw').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), g.scrollWidth <= g.clientWidth, document.documentElement.scrollWidth <= innerWidth]; })")
    assert len(gb) == 2 and all(w >= 40 and h >= 40 and fits and page for w, h, fits, page in gb), gb
    pg.screenshot(path=out + 'p_qg_groups_phone.png'); pg.set_viewport_size(vp); pg.wait_for_timeout(300); pg.evaluate("pageTo(0, 'auto'); Coach.hush()"); pg.screenshot(path=out + 'p_qg_groups.png')
    pg.evaluate("document.querySelector('#toast').hidden = true")
    assert pg.evaluate("Lines.count('w')") == [n0 + pg.evaluate("BOOKS.w.lines.filter(l => /^g[sadxir]-/.test(l.id) && BOOKS.w.drillAllSet.has(l.id)).length")] * 2 and pg.evaluate("Lines.count('w')[1]") > n0 + 200
    # its units lead the course as a course of their own: the first is open, the rest follow it, and the course there was is as open as it was
    cu = pg.evaluate("COURSE.filter(U => !U.soon).map(U => [U.id, unitOpen(U), U.track || ''])")
    assert [u[0] for u in cu[:6]] == QG_UNITS and [u[1] for u in cu[:6]] == [True] + [False] * 5 and [[u[0], u[1]] for u in cu[6:]] == u0, cu[:8]
    assert pg.evaluate("currentUnit().id") == 'w-qgslav' and pg.evaluate("UNIT['w-qgslav'].walk.length") >= 10
    pg.evaluate("COURSE.filter(U => !U.track && !U.soon).forEach(U => { upW(U.id).pass = Date.now(); })"); assert pg.evaluate("baseDone()"), 'the first course is finished without the added opening'
    pg.evaluate("COURSE.forEach(U => { delete upW(U.id).pass; }); Prog.save()")
    # the lines a coach gave are in the book move for move
    for path in ('d2d4 d7d5 c2c4 d5c4 e2e3 b7b5 a2a4 c7c6 a4b5 c6b5 d1f3 b8c6 f3c6 c8d7 c6a6',
                 'd2d4 d7d5 c2c4 c7c6 b1c3 g8f6 e2e3 c8f5 c4d5 c6d5 d1b3 d8d7 g1f3 b8c6 f3e5 c6e5 d4e5 f6e4 f1b5'):
        assert pg.evaluate(f"(() => {{ let i = 0; for (const u of {path.split()!r}){{ i = (N[i].k || []).find(c => N[c].u === u); if (i === undefined) return false; }} return true; }})()"), path
    # practice games as White open with either first move, never the same one three games running
    firsts = pg.evaluate("""(async () => { const out = []; go('sandbox'); SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none';
      for (let k = 0; k < 14; k++){ S.sbState = null; S.drill = null; sbStart(); await new Promise(r => setTimeout(r, 1300)); const D = S.drill; out.push(D && D.hist.length > 1 ? N[D.hist[1]].u : null); }
      S.drill = S.sbState = null; SB_STATE.b.scope = 'all'; return out; })()""")
    print('first moves as White:', firsts); assert set(firsts) == {'e2e4', 'd2d4'} and all(len(set(firsts[k:k + 3])) > 1 for k in range(len(firsts) - 2)), firsts
    # with the e-pawn's openings switched off, every game opens with the d-pawn (Your book decides what is drilled)
    pg.evaluate("Lines.set(Lines.tree('w').T.filter(x => !/^qg/.test(x.C.id)).map(x => [x.key, false]))")
    only = pg.evaluate("""(async () => { const out = []; go('sandbox'); SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none';
      for (let k = 0; k < 4; k++){ S.sbState = null; S.drill = null; sbStart(); await new Promise(r => setTimeout(r, 1300)); out.push(N[S.drill.hist[1]].u); }
      S.drill = S.sbState = null; SB_STATE.b.scope = 'all'; return out; })()""")
    assert only == ['d2d4'] * 4, only
    pg.evaluate("Lines.side('w', true)")
    # a Queen's Gambit line drills, its lesson opens, and its unit's first step can be watched
    pg.evaluate("useSide('w'); startDrillLine('ga-b5')"); pg.wait_for_timeout(600); assert drill_clean(pg) == 'done'
    pg.evaluate("S.drill = S.drillState = null; openLine('gs-semi')"); pg.wait_for_timeout(500); assert 'Semi-Slav' in pg.inner_text('#view') and not errors, errors
    pg.screenshot(path=out + 'p_qg_lesson.png')
    # its row in Advanced settings takes it out again, with the username as for every switch; the London has no place for it
    pg.evaluate("go('course')"); switch(pg, 'whiteQG:none')
    g2 = wshape(pg); assert g2['chapters'] == WE4 and g2['roots'] == ['e2e4'] and pg.evaluate("Prog.rec('ga-b5').clean") == 1, 'taken out, its record kept'
    switch(pg, 'white:d4'); pg.evaluate("go('book')"); pg.wait_for_timeout(500)
    assert pg.locator('.bkadd').count() == 0 and not pg.locator('#setPanel [data-packask^="whiteQG"]').count(), 'only beside the e-pawn'
    pg.evaluate("Prog.d.packs = {updated: Date.now()}; Prog.save(); window.__before = 1; syncPacks()"); pg.wait_for_function("typeof __before === 'undefined' && typeof COURSE !== 'undefined'"); pg.wait_for_timeout(900)
    print('the Queen\'s Gambit beside the e-pawn: added, drilled, taken out')

    # phone width with the Caro-Kann on
    ph = b.new_context(viewport={'width': 390, 'height': 844}); ph.add_init_script("localStorage.setItem('playbook-packs', JSON.stringify({blackE4: 'caro'}))")
    q = ph.new_page(); hook(q); q.goto(URL); q.wait_for_function("typeof Prog !== 'undefined' && typeof COURSE !== 'undefined'"); q.wait_for_timeout(900)
    q.evaluate("Prog.d.packs = {blackE4: 'caro', updated: Date.now()}; Prog.save(); useSide('b'); S.chapter = 'caro'; go('learn')"); q.wait_for_timeout(500)
    w = q.evaluate('document.documentElement.scrollWidth'); print('phone scrollWidth', w); assert w <= 390
    # and with the London on
    ph2 = b.new_context(viewport={'width': 390, 'height': 844}); ph2.add_init_script("localStorage.setItem('playbook-packs', JSON.stringify({white: 'd4'}))")
    q2 = ph2.new_page(); hook(q2); q2.goto(URL); q2.wait_for_function("typeof Prog !== 'undefined' && typeof COURSE !== 'undefined'"); q2.wait_for_timeout(900)
    q2.evaluate("Prog.d.packs = {white: 'd4', updated: Date.now()}; Prog.save(); useSide('w'); S.chapter = 'london'; go('learn')"); q2.wait_for_timeout(500)
    for view in ("go('learn')", "openLine('lr-englund')", "S.unit = 'w-london'; S.slide = 0; go('unit')"):
        q2.evaluate(view); q2.wait_for_timeout(500)
        w = q2.evaluate('document.documentElement.scrollWidth'); assert w <= 390, (view, w)
    q2.screenshot(path=out + 'p_london_phone.png', full_page=True)
    b.close()
site.stop()

print('ERRORS:', errors); assert not errors
print('pack checks passed')
