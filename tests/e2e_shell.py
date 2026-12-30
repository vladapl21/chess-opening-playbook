"""The shell of the app: tab order, the White/Black switch keeping the tab, and Settings."""
from playwright.sync_api import sync_playwright
from e2e_white import launch, out
from serve import Site
# the website's own page, over local HTTP: headless Chromium sometimes drops a file:// page's storage across a scripted reload
site = Site(docs=True); URL = site.start()
errors = []


def hook(pg):
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def tab(pg): return pg.inner_text('.tabs button[aria-selected="true"]').split('\n')[0].strip()


with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900})
    pg = ctx.new_page(); hook(pg); pg.goto(URL); pg.wait_for_timeout(1000)
    tabs = [t.split('\n')[0].strip() for t in pg.locator('.tabs button[data-view]').all_inner_texts()]
    # the house player's: nine, Endings beside the Sandbox, the mini games after Train, Analysis after Your games, Social before the Shop
    print('tabs:', tabs); assert tabs[:3] == ['Home', 'Sandbox', 'Endings'] and tabs[3].startswith('Train') and tabs[4:] == ['Quizzes', 'Mini games', 'Your games', 'Analysis', 'Social', 'Shop']      # Home (the course) comes first
    assert not pg.locator('#moreBtn').is_visible(), 'More is a phone\'s'

    # no colour switch: the header is the brand and the player's corner, and every tab holds both books
    assert pg.locator('.top .sidesw, #brandKick, [data-side]').count() == 0, 'no White/Black switch'
    pg.click('.tabs [data-view="sandbox"]'); pg.wait_for_timeout(300)
    assert pg.evaluate("[sbEverything(), document.querySelectorAll('#sbside .sbrow').length]") == [True, 2], 'the Sandbox starts on everything, with a row of openings per colour'
    pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(300)
    cols = pg.evaluate("[...document.querySelectorAll('.trnbook')].map(m => [m.dataset.bk, m.querySelectorAll('.trnrow').length])")
    want = [[s, pg.evaluate(f"BOOKS.{s}.chapters.filter(C => (C.roots || []).length && bookLines('{s}').some(x => x.ch === C.id)).length")] for s in 'wb']
    assert cols == want, ('both books on the Train page, an opening a row, White first', cols, want)
    pg.click('.trnbook[data-bk="b"] .trnrow'); pg.wait_for_timeout(400)
    assert pg.evaluate('[SIDE, FLIP, S.view, S.tr && S.tr.s, !S.drill]') == ['b', True, 'drill', 'b', True], 'a Black opening opens in its own book'
    pg.click('#trTest'); pg.wait_for_timeout(500); lid = pg.evaluate('S.drill.id')
    assert pg.evaluate('[SIDE, FLIP, S.view, S.drill.side, !!S.drill.tr, S.drill.state]') == ['b', True, 'drill', 'b', True, 'play'], 'a Black session loads its own book'
    # a line under way is kept with its colour: leave for the other book's opening page, come back, and the board is Black's again
    pg.click('.tabs [data-view="games"]'); pg.wait_for_timeout(300); pg.click('[data-gseg="open"]'); pg.wait_for_timeout(300)
    cols = pg.evaluate("[...document.querySelectorAll('.gside')].map(g => [g.dataset.bk, g.querySelectorAll('button.dop').length])")
    assert cols == [['w', pg.evaluate('BOOKS.w.chapters.length')], ['b', pg.evaluate('BOOKS.b.chapters.length')]], cols
    pg.click('.gside[data-bk="w"] .dop'); pg.wait_for_timeout(400)
    assert pg.evaluate('[SIDE, S.view]') == ['w', 'learn'] and tab(pg) == 'Your games'
    pg.click('.tabs [data-view="drill"]'); pg.wait_for_timeout(400)
    assert pg.evaluate('[SIDE, FLIP, S.view, S.drill && S.drill.id]') == ['b', True, 'drill', lid], pg.evaluate('[SIDE, S.view, S.drill && S.drill.id]')
    pg.evaluate("S.drill = S.drillState = null"); pg.click('.tabs [data-view="course"]'); pg.wait_for_timeout(300); assert tab(pg) == 'Home'
    # a lesson opened from an opening's page stays under Your games
    pg.evaluate("useSide('w'); openLine('setup', undefined, 'learn')"); pg.wait_for_timeout(300)
    assert tab(pg) == 'Your games' and pg.evaluate('[SIDE, S.view, S.line]') == ['w', 'study', 'setup']
    print('both books under every tab')
    # the cheat sheet lives on each opening's page now: an old link opens that page at a glance, under Your games
    lp = ctx.new_page(); hook(lp); lp.goto(URL + '#cheat'); lp.wait_for_timeout(900)
    assert lp.evaluate('[S.view, S.lview]') == ['learn', 'glance'] and tab(lp) == 'Your games' and lp.locator('#view .ccard').count() > 0
    lp.close()

    # settings
    pg.evaluate("go('learn')"); pg.wait_for_timeout(300)
    pg.click('#setBtn'); pg.wait_for_timeout(300)
    pg.screenshot(path=out + 's_settings.png')
    bg0 = pg.evaluate("getComputedStyle(document.body).backgroundColor")
    pg.click('[data-set="theme:dark"]'); pg.wait_for_timeout(200)
    bg1 = pg.evaluate("getComputedStyle(document.body).backgroundColor"); assert bg0 != bg1 and pg.evaluate("document.documentElement.dataset.theme") == 'dark'
    pg.click('[data-set="board:wood"]'); pg.wait_for_timeout(200)
    sq = pg.evaluate("getComputedStyle(document.querySelector('.sq-d')).fill"); print('dark theme', bg1, '| wood square', sq)
    assert sq == 'rgb(156, 117, 81)', sq
    pg.click('[data-set="size:xl"]'); pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('app').style.zoom") == '1.16'
    n0 = pg.locator('#view .coord').count()
    pg.click('[data-set^="coords:"]'); pg.wait_for_timeout(300)
    n1 = pg.locator('#view .coord').count(); print('coords', n0, '->', n1); assert n0 > 0 and n1 == 0
    # piece animations: on by default (medium), six ways to slide with a little board that shows the one picked; off hides them
    assert pg.evaluate("[SET.anim, SET.animk, SET.snd, SET.sndk]") == [True, 'medium', True, 'soft']
    kinds = pg.locator('#setPanel [data-set^="animk:"]').all_inner_texts(); print('animations:', kinds)
    assert kinds == ['Slow', 'Medium', 'Fast', 'Natural', 'Arcade', 'Dynamic'] and pg.locator('#setPanel .animpv svg use').count() == 1
    durs = pg.evaluate("ANIMS.map(([k]) => [k, animSpec(300, 0, k).opts.duration, animSpec(700, 0, k).opts.duration, animSpec(300, 0, k).frames.length])")
    print('  how long a three-square and a seven-square move take:', durs)
    d = {k: (a, b2, n) for k, a, b2, n in durs}
    assert d['slow'][0] > d['medium'][0] > d['fast'][0] and d['natural'][1] > d['natural'][0] and d['medium'][0] == d['medium'][1] and d['dynamic'][2] >= 5 and d['dynamic'][1] > d['dynamic'][0]
    # the three with flair keep the piece on its way: lifted, tilted or squashed, it never leaves the line between the two
    # squares by more than a square (a piece once grew about the corner of the board and flew off it)
    for kind in ['natural', 'arcade', 'dynamic']:
        pg.evaluate(f"setSetting('animk', '{kind}')"); pg.wait_for_timeout(250)
        off = pg.evaluate("""(() => { const el = document.getElementById('animPc'), svg = el.ownerSVGElement, sb = svg.getBoundingClientRect(), u = sb.width / 300;
          el.setAttribute('x', 0); el.setAttribute('y', 200); el.getAnimations().forEach(a => a.cancel()); const an = slide(el, 200, -200, undefined, false), d = an.effect.getTiming().duration; let worst = 0;
          for (let f = 0; f <= 1.001; f += .05){ an.pause(); an.currentTime = d * f; const r = el.getBoundingClientRect(), x = (r.left + r.width / 2 - sb.left) / u, y = (r.top + r.height / 2 - sb.top) / u;
            worst = Math.max(worst, Math.abs((x - 50) + (y - 250)) / Math.SQRT2); }   // how far from the diagonal it travels along
          an.cancel(); return Math.round(worst); })()""")
        print(f'  {kind}: at most {off} of 100 off its line'); assert off < 70, (kind, off)
    pg.click('#setPanel [data-set="animk:arcade"]'); pg.wait_for_timeout(120)
    ghosts = pg.locator('#setPanel .animpv svg .fx-ghost').count(); pg.wait_for_timeout(180)
    sparks = pg.evaluate("[document.querySelectorAll('#setPanel .animpv svg .fx-ring').length, document.querySelectorAll('#setPanel .animpv svg .fx-spark').length]"); pg.wait_for_timeout(900)
    left = pg.locator('#setPanel .animpv svg .fx-ghost, #setPanel .animpv svg .fx-ring, #setPanel .animpv svg .fx-spark').count()
    print('  arcade: after-images', ghosts, '| ring and sparks where it lands', sparks, '| left on the board afterwards', left)
    assert ghosts == 3 and sparks[0] == 1 and sparks[1] >= 7 and left == 0
    assert pg.evaluate("SET.animk") == 'arcade' and pg.evaluate("document.getElementById('animPc').getAttribute('x')") in ('0', '200'), 'the bishop crossed the little board'
    pg.click('#setPanel [data-set="anim:0"]'); pg.wait_for_timeout(200)
    assert pg.evaluate("SET.anim") is False and pg.locator('#setPanel [data-set^="animk:"]').count() == 0
    pg.click('#setPanel [data-set="anim:1"]'); pg.wait_for_timeout(300)
    # sounds: on by default, three themes and a button to hear them; a move on a board plays one, and off means silence
    themes = pg.locator('#setPanel [data-set^="sndk:"]').all_inner_texts(); assert themes == ['Soft', 'Wood', 'Arcade'], themes
    # every sound of every theme is as loud as the same sound in the others (Soft was the quiet one), none clips, and a move is short
    lv = pg.evaluate("""['move', 'capture', 'castle', 'check', 'wrong', 'done', 'buy', 'tick', 'win'].map(n => [n].concat(['soft', 'wood', 'arcade'].map(t => { const d = SND.render(t, n, 0, 48000, 0); let pk = 0; for (const v of d) pk = Math.max(pk, Math.abs(v));
      return [Math.round(200 * Math.log10(SND.loud(d, 48000))) / 10, Math.round(pk * 100) / 100, Math.round(d.length / 48)]; })))""")
    for n, *t in lv:
        assert max(x[0] for x in t) - min(x[0] for x in t) < 0.6 and all(0.05 < x[1] <= 0.93 for x in t), (n, t)
    mv = next(t for n, *t in lv if n == 'move'); print('  a move, [dB, peak, ms] for soft, wood, arcade:', mv); assert all(x[2] < 600 for x in mv)
    n0s = pg.evaluate("Sound.n"); pg.click('#setPanel [data-sndpv]'); pg.wait_for_timeout(1000)
    heard = pg.evaluate("[Sound.n, Sound.last]"); print('sounds: hear it ->', heard); assert heard[0] - n0s == 3 and heard[1] == 'check'
    snd = pg.evaluate("""(() => { const got = [], say = f => { boardSound('t', f); got.push(Sound.last); };
        boardSound('t', 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR'); Sound.last = '';
        say('rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR'); say('rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR'); say('rnbqkbnr/ppp1pppp/8/3P4/8/8/PPPP1PPP/RNBQKBNR');
        Sound.last = ''; say('r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R'); got.push('|');      // a jump to another position: silent
        say('r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQ1RK1'); say('r1bqkbnr/pppp1Bpp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQ1RK1');
        setSetting('snd', false); Sound.last = ''; say('r1bq1bnr/pppp1kpp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQ1RK1'); setSetting('snd', true); return got; })()""")
    print('  on the board:', snd); assert snd == ['move', 'move', 'capture', '', '|', 'castle', 'check', ''], snd
    pg.evaluate("Settings.render()")
    pg.screenshot(path=out + 's_settings_dark.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('setSheet').hidden")
    pg.reload(); pg.wait_for_timeout(900)
    assert pg.evaluate("[SET.theme, SET.board, SET.size, SET.coords, document.documentElement.dataset.board]") == ['dark', 'wood', 'xl', False, 'wood']
    # a drill still takes moves at the largest size
    pg.evaluate("useSide('w'); startDrillLine('setup')"); pg.wait_for_timeout(1200)
    from e2e_white import click_move
    u = pg.evaluate("N[LINES[S.drill.id].n[S.drill.i + 1]].u"); i0 = pg.evaluate('S.drill.i')
    click_move(pg, u[:2], u[2:4]); pg.wait_for_timeout(900)
    assert pg.evaluate('S.drill.i') > i0 and pg.evaluate('S.drill.mistakes') == 0, 'move not taken at the largest size'
    pg.screenshot(path=out + 's_drill_xl.png')
    pg.evaluate("setSetting('theme', 'system')"); pg.wait_for_timeout(100)
    assert pg.evaluate("document.documentElement.dataset.theme") is None

    # phone: largest text, no sideways scroll on any tab; the settings sheet fits
    c2 = b.new_context(viewport={'width': 390, 'height': 844}); ph = c2.new_page(); hook(ph)
    ph.add_init_script("localStorage.setItem('playbook-settings', JSON.stringify({size: 'xl', board: 'plum'}))")
    ph.goto(URL); ph.wait_for_timeout(900)
    for v in ('sandbox', 'course', 'learn', 'drill', 'games', 'shop'):
        ph.evaluate(f"go('{v}')"); ph.wait_for_timeout(350)
        w = ph.evaluate('document.documentElement.scrollWidth'); print('  phone xl', v, w); assert w <= 390, (v, w)
    ph.click('#setBtn'); ph.wait_for_timeout(300); ph.screenshot(path=out + 's_settings_phone.png')
    assert ph.evaluate("document.getElementById('setPanel').scrollWidth <= document.getElementById('setPanel').clientWidth + 1")

    # ---- the header: brand and the player's things (level, streak, settings, account) on one row, the tabs on a row of
    # their own under it, so nothing ever sits on a tab (on a phone the tabs are a bar at the bottom of the screen; from
    # 1180px it is a sidebar down the left: the brand, the tabs each with its picture, the player's things at the foot).
    # Shown with everything a signed-in player on a streak has, at every width from a small phone to a wide monitor.
    SEED = """(() => { const now = Date.now(); for (const id of DRILLABLE.slice(0, 120)) Prog.d.lines[id] = {box: 3, seen: 3, clean: 3, last: now, due: now + 2 * DAY, v: VER[id] || 1};
      const D = Prog.d.days = Prog.d.days || {}; for (let k = 0; k <= 5; k++) D[dayKey(-k)] = ['a', 'b', 'c', 'd', 'e']; Prog.d.lvl = 99; Prog.save(); Badges.queue = []; Coach.hush();
      const a = document.getElementById('acctBtn'); a.hidden = false; a.className = 'acct in ok'; a.innerHTML = '<span class=av>V</span><span class=acctx>Saved</span>'; renderChrome(); })()"""
    LAYOUT = """(() => { const R = e => e.getBoundingClientRect(), hit = (a, b) => !(a.right <= b.left + 1 || b.right <= a.left + 1 || a.bottom <= b.top + 1 || b.bottom <= a.top + 1);
      const vis = e => e && !e.hidden && R(e).width > 0 && getComputedStyle(e).display !== 'none';
      const mine = [...document.querySelectorAll('.corner > *')].filter(vis), tabs = [...document.querySelectorAll('.tabs button')];
      const parts = [...mine, document.querySelector('.brand')].filter(vis);
      const name = e => e.id || e.dataset.view || e.className.split(' ')[0];
      const over = parts.flatMap((x, i) => [...parts.slice(i + 1), ...tabs].filter(y => hit(R(x), R(y))).map(y => name(x) + ' x ' + name(y)));
      const t = document.querySelector('.tabs'), g = R(document.getElementById('setBtn')), tr = R(t), lv = document.getElementById('lvN');
      return {over, mine: mine.map(name), page: document.documentElement.scrollWidth, tabsFit: t.scrollWidth <= t.clientWidth + 1,
        tabsInView: tabs.every(b => R(b).left >= -1 && R(b).right <= innerWidth + 1), gearAboveTabs: g.bottom <= tr.top + 1, gearInHeader: !!document.querySelector('.top #setBtn'),
        side: (() => { const h = document.querySelector('header.top'), hr = R(h), br = R(document.querySelector('.brand')), cr = R(document.querySelector('.corner')), mr = R(document.getElementById('view')), shown = tabs.filter(vis);
          return {fixed: getComputedStyle(h).position === 'fixed', w: Math.round(hr.width), tall: Math.round(hr.height), order: br.bottom <= tr.top + 1 && tr.bottom <= cr.top + 1, inside: [...mine, ...shown].every(e => R(e).left >= hr.left - 1 && R(e).right <= hr.right + 1 && R(e).bottom <= innerHeight + 1),
            clear: mr.left >= hr.right + 16, noScroll: h.scrollHeight <= h.clientHeight + 1, column: shown.every((b, i) => !i || R(b).top >= R(shown[i - 1]).bottom - 1),
            pics: shown.every(b => { const i = b.querySelector('.ti'), l = b.querySelector('.tl'); return vis(i) && R(i).width >= 28 && vis(l) && R(l).left >= R(i).right; }),
            words: [...document.querySelectorAll('.gearw,.mew')].filter(vis).map(e => e.textContent), pageW: Math.round(mr.width), var: getComputedStyle(document.documentElement).getPropertyValue('--side-w').trim()}; })(),
        topPics: tabs.filter(vis).every(b => vis(b.querySelector('.ti'))),
        ring: getComputedStyle(lv).backgroundImage.includes('conic-gradient'), num: getComputedStyle(lv).color, ink: getComputedStyle(document.body).color}; })()"""
    for w in (320, 360, 390, 430, 480, 521, 600, 641, 700, 761, 861, 1000, 1060, 1179, 1180, 1280, 1536, 1920):   # phone, tablet, desktop
        wide = w >= 1180      # the header is a sidebar
        hc = b.new_context(viewport={'width': w, 'height': 800}); lp = hc.new_page(); hook(lp); lp.goto(URL + '#b.drill'); lp.wait_for_timeout(800)
        lp.evaluate(SEED); lp.wait_for_timeout(400); lp.evaluate("document.querySelectorAll('#lvup,.lvfloat').forEach(e => e.remove())")
        m = lp.evaluate(LAYOUT); print('header at', w, {k: m[k] for k in ('over', 'mine', 'page', 'tabsFit')})
        assert not m['over'] and m['page'] <= w and m['tabsFit'] and m['tabsInView'] and m['gearInHeader'], (w, m)
        sd = m['side']
        if wide:
            # the sidebar: fixed to the left for the height of the screen, the brand over the tabs over the player's
            # things, every tab a picture and then its name, Settings and the streak with their words, nothing to scroll
            # to, and the page beside it, never under it
            print('  sidebar:', sd)
            assert sd['fixed'] and sd['tall'] == 800 and 200 <= sd['w'] <= 260 and sd['var'] == f"{sd['w']}px" and sd['order'] and sd['inside'] and sd['clear'] and sd['noScroll'] and sd['column'] and sd['pics'], (w, sd)
            assert sd['words'] == ['Day streak', 'Settings', 'Help'] and (sd['pageW'] >= w - sd['w'] - 100 or sd['pageW'] >= 1500), (w, 'the page takes the rest of the screen', sd)
            for tall in (900, 768, 700, 620):      # a tall screen, a laptop's, a short one: still nothing to scroll to
                lp.set_viewport_size({'width': w, 'height': tall}); lp.wait_for_timeout(250)
                sh = lp.evaluate(LAYOUT)['side']; assert sh['noScroll'] and sh['inside'] and sh['order'] and not lp.evaluate(LAYOUT)['over'], (w, f'at {tall} tall', sh)
            lp.set_viewport_size({'width': w, 'height': 800}); lp.wait_for_timeout(200)
        else:
            assert m['gearAboveTabs'] and not sd['fixed'] and sd['var'] == '0px' and not sd['words'], (w, m)
            assert m['topPics'] == (w >= 1180 or w <= 640), (w, 'between a phone and the sidebar the tabs are their names alone (ten with a picture each do not fit the header); the sidebar and a phone\'s bar have the pictures')
        # a wide screen has all five of the player's things; a phone that is signed in has four (the account's picture
        # stands in for the gear, and Settings is a button in the sheet it opens), which leaves room for the name. Help
        # stands beside them wherever it fits; where it doesn't, it is a button in Settings
        hoff = lp.evaluate("document.querySelector('header.top').classList.contains('helpoff')")
        want = ['lvBtn', 'meBtn', 'helpBtn', 'acctBtn'] if w <= 640 else ['lvBtn', 'meBtn', 'setBtn', 'helpBtn', 'acctBtn']
        assert m['mine'] == [x for x in want if not (hoff and x == 'helpBtn')], (w, 'the player\'s things', m['mine'], hoff)
        assert not hoff or w <= 360, (w, 'Help leaves the header only on the narrowest phones')
        nm = lp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), h = document.querySelector('.wordmark'), a = document.getElementById('acctBtn'), v = a.querySelector('.av');
          return {shown: getComputedStyle(h).display !== 'none', gap: Math.round(R(document.querySelector('.corner')).left - R(document.querySelector('.brand')).right),
            av: [Math.round((R(v).left + R(v).right - R(a).left - R(a).right) * 5) / 10, Math.round((R(v).top + R(v).bottom - R(a).top - R(a).bottom) * 5) / 10, Math.round(R(a).width), Math.round(R(a).height)]}; })()""")
        print('  the name at', w, nm)
        assert (nm['gap'] >= 8 or wide) and (nm['shown'] if w >= 480 else True) and (not nm['shown'] if w <= 320 else True), (w, 'the name shows where it fits (beside four things in the corner, from about 480), and never meets the corner', nm)
        if w <= 640: assert abs(nm['av'][0]) <= .5 and abs(nm['av'][1]) <= .5 and nm['av'][2] == nm['av'][3] >= 40, (w, 'the account\'s picture sits in the middle of a round target', nm)
        assert m['ring'] and m['num'] == m['ink'], 'the level number is in ink on the page colour, the green is the ring around it'
        if w in (390, 1280): lp.screenshot(path=out + f's_header_{w}.png', clip={'x': 0, 'y': 0, 'width': w, 'height': 200})
        if w == 1280:
            # the wordmark: mychessprep.com in lower case and one colour (the ink), a letter to a span so each can hop by
            # itself under the pointer, its neighbours a little, the rest still; the bishop on the mark leans. Read out
            # as one word.
            wm = lp.evaluate("""(() => { const h = document.querySelector('.wordmark'), sp = [...h.querySelectorAll('span')];
              return {word: sp.map(x => x.textContent).join(''), label: h.getAttribute('aria-label'), hid: sp.every(x => x.getAttribute('aria-hidden') === 'true'),
                cols: [...new Set(sp.map(x => getComputedStyle(x).color))], ink: getComputedStyle(document.body).color, mark: !!document.querySelector('.brand .mark svg path')}; })()""")
            assert wm['word'] == 'mychessprep.com' and wm['label'] == 'mychessprep.com' and wm['hid'] and wm['cols'] == [wm['ink']] and wm['mark'], wm
            bx = lp.locator('.wordmark span').nth(4).bounding_box(); lp.mouse.move(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2); lp.wait_for_timeout(500)
            up = lp.evaluate("[...document.querySelectorAll('.wordmark span')].map(x => Math.round(new DOMMatrix(getComputedStyle(x).transform).m42 * 10) / 10)")
            tilt = lp.evaluate("getComputedStyle(document.querySelector('.brand .mark .mb')).transform")      # the bishop leans on its tile, and the board's squares change places
            sq = lp.evaluate("[...document.querySelectorAll('.brand .mark .mq')].map(e => +getComputedStyle(e).opacity)")
            assert sq == [0, 1], sq
            # the mark is a board with three pieces and two colours: nothing gold, no stars
            assert lp.evaluate("!document.querySelector('.brand .mark .ms') && getComputedStyle(document.documentElement).getPropertyValue('--lg-gold') === '' && document.querySelectorAll('.brand .mark .mq rect').length === 16")
            print('wordmark under the pointer:', up, tilt)
            assert up[4] <= -5 and up[3] < 0 and up[5] < 0 and up[3] > up[4] and all(v == 0 for k, v in enumerate(up) if k not in (3, 4, 5)) and tilt not in ('none', 'matrix(1, 0, 0, 1, 0, 0)'), (up, tilt)
            lp.mouse.move(640, 500); lp.wait_for_timeout(600)
            # on a wide screen a unit shows the arrows to its neighbours and every step laid open, and Home's hero its steps
            un = lp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), laid = () => [...document.querySelectorAll('.step')].filter(x => x.querySelector('.sx') && R(x.querySelector('.sx')).height > 0).map(x => x.dataset.skey.split(':')[1]);
          const out = {}; S.stepOpen = null; S.slide = 0; S.unit = COURSE[1].id; go('unit'); const nav = [...document.querySelectorAll('.crumbs .unav')]; out.nav = [nav.length, nav.filter(x => R(x).width > 0).length];
          S.unit = COURSE[0].id; go('unit'); out.next = ((document.querySelector('.step.next') || {dataset: {skey: ':'}}).dataset.skey || ':').split(':')[1]; out.open = laid();
          const st = [...document.querySelectorAll('.step')].filter(x => x.querySelector('.sx')); st[1].querySelector('h3').click(); out.one = laid(); st[0].querySelector('h3').click(); out.other = laid(); st[0].querySelector('h3').click(); out.shut = laid();
          out.steps = st.map(x => x.dataset.skey.split(':')[1]); go('course'); const mini = document.querySelector('.chero .ministeps'); out.mini = mini ? Math.round(R(mini).height) : -1; out.cta = !!document.getElementById('cGo'); return out; })()""")
            assert un['nav'] == [1, 1] and un['open'] == un['steps'] and un['shut'] == un['steps'] and un['mini'] > 0, ('a unit on a wide screen', un)
            lp.evaluate("go('drill')"); lp.wait_for_timeout(200)
            assert lp.evaluate("[...document.querySelectorAll('.wordmark span')].every(x => Math.abs(new DOMMatrix(getComputedStyle(x).transform).m42) < .2)"), 'the letters settle back'
        # on a phone the sections are a bar along the bottom of the screen: a picture and a name each, big enough for a
        # thumb, no name cut short, the coach and the end of the page clear of it; wider, they are in the header
        lp.evaluate("go('course')"); lp.wait_for_timeout(250)    # a page long enough to scroll (the Drill page with nothing on the board is one screen on a phone)
        bar = lp.evaluate("""(() => { pageTo(0); const R = e => e.getBoundingClientRect(), t = document.querySelector('.tabs'), tr = R(t), hr = R(document.querySelector('.top')), items = [...t.querySelectorAll('button:not([hidden])')].filter(x => R(x).width > 0);
          Coach.say('A word from the coach.'); const co = R(document.getElementById('coach') || document.querySelector('.coach'));
          pageTo(pager().scrollHeight); const foot = R(document.getElementById('foot')), tr2 = R(t);
          return {fixed: getComputedStyle(t).position === 'fixed', atBottom: Math.abs(tr.bottom - innerHeight) <= 1, inHeader: tr.bottom <= hr.bottom + 2 && tr.top >= hr.top,
            // the phone's shell: the document never scrolls (the page scrolls inside .app), so the bar is where it was after a scroll to the end
            still: tr2.top === tr.top && tr2.left === tr.left && tr2.width === tr.width && tr2.height === tr.height, scrolled: pageY() > 0, docFixed: document.documentElement.scrollHeight <= innerHeight + 1 && scrollY === 0,
            barW: tr.width, zoom: document.querySelector('meta[name=viewport]').content, touch: getComputedStyle(document.documentElement).touchAction,
            w: Math.min(...items.map(x => R(x).width)), h: Math.min(...items.map(x => R(x).height)), pics: items.every(x => R(x.querySelector('.ti')).width > 0), n: items.length, more: !!items.find(x => x.id === 'moreBtn'),
            cut: items.filter(x => x.querySelector('.tl').scrollWidth > x.clientWidth + 1).length, sel: items.filter(x => x.getAttribute('aria-selected') === 'true').length,
            dot: (() => { const d = document.getElementById('drillDot'); if (d.hidden) return true; const r = R(d), b = R(d.parentElement); return r.left >= b.left && r.right <= b.right && r.top >= tr.top - 1; })(),
            coachClear: co.bottom <= tr.top + 1, footClear: foot.bottom <= tr.top + 1}; })()""")
        if w <= 640:
            # (four tabs and More: nine names under nine pictures were sent back as too congested; a fifth of the screen each)
            assert bar['fixed'] and bar['atBottom'] and not bar['inHeader'] and bar['n'] == 5 and bar['more'] and bar['w'] >= 56 and bar['h'] >= 44 and bar['pics'] and not bar['cut'] and bar['sel'] == 1 and bar['dot'], (w, bar)
            assert bar['coachClear'] and bar['footClear'], (w, 'the coach and the end of the page stay clear of the bar', bar)
            assert bar['docFixed'] and bar['scrolled'] and bar['still'] and bar['barW'] == w, (w, 'the page scrolls inside the app, the document and the bar stay put, and the bar is as wide as the screen', bar)
            assert 'user-scalable=no' in bar['zoom'] and 'maximum-scale=1' in bar['zoom'] and bar['touch'] == 'pan-x pan-y', (w, 'no zoom on a touch screen', bar)
            if w == 390: lp.screenshot(path=out + 's_bar_390.png')
        else:
            assert not bar['fixed'] and bar['inHeader'] and not bar['more'] and bar['pics'] == (w >= 1180) and bar['sel'] == 1 and bar['dot'], (w, 'wider than a phone the tabs are in the header (a sidebar from 1180px), with their pictures from 1060px', bar)
        hc.close()

    # ---- three coaches: the face and the name change, the words do not
    # ---- a phone is held in one hand: on every tab, in Settings and in the profile, everything that is tapped is big
    # enough for a thumb (40 by 40 at least; the switches between parts 42 tall), no page scrolls sideways, a text
    # field is 16px so a phone never zooms in on it, and the shop's Daily shop | Locker is a full row with room in it
    SMALL = """(() => { const vis = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
      const open = document.querySelector('.scrim:not([hidden])');
      const els = [...(open || document).querySelectorAll('button, a[href], [role=tab], summary, select, textarea, input[type=text], input[type=email], input[type=password]')].filter(vis).filter(e => !e.closest('svg, .board, .brand'));
      const small = els.map(e => [e, e.getBoundingClientRect()]).filter(([e, r]) => r.width < 40 || r.height < 39.5).map(([e, r]) => Math.round(r.width) + 'x' + Math.round(r.height) + ' ' + (e.id || String(e.className).split(' ')[0] || e.tagName) + ' ' + (e.textContent || '').trim().slice(0, 18));
      const tiny = [...(open || document).querySelectorAll('textarea, input[type=text], input[type=email], input[type=password]')].filter(vis).filter(e => parseFloat(getComputedStyle(e).fontSize) < 16).length;
      return {small, tiny, wide: Math.max(document.documentElement.scrollWidth, document.getElementById('app').scrollWidth), n: els.length}; })()"""
    PLACES = [("go('sandbox')", 'sandbox'), ("go('endings')", 'endings'), ("S.coursePath = true; go('course')", 'course'), ("S.drill = S.drillState = null; go('drill')", 'drill'),
              ("S.gseg = 'over'; go('games')", 'overview'), ("S.gseg = 'open'; go('games')", 'openings'), ("S.gseg = 'games'; S.gfold = {shots: true, reviews: true}; go('games')", 'games'), ("S.shopTab = 'shop'; go('shop')", 'shop'), ("S.shopTab = 'locker'; go('shop')", 'locker'),
              ("useSide('w'); openLine('fried-liver', 4)", 'lesson'), ("openUnit(COURSE[0].id)", 'unit'), ("go('course'); document.getElementById('setBtn').click()", 'settings'), ("go('course'); Acct.open('me')", 'profile'),
              ("go('mini')", 'the mini games'), ("Mini.open('colours')", 'a mini game'), ("Mini.open('colours'); Mini.answer(Mini.dark(S.mg.sq) ? 'd' : 'l'); S.mg.end = performance.now() - 1; Mini.tick()", 'a mini game that is over'),
              ("Mini.open('find')", 'Find the square'), ("Mini.open('find'); Mini.answer(S.mg.sq); S.mg.end = performance.now() - 1; Mini.tick()", 'Find the square, over'),
              ("Mini.open('follow')", 'Follow the piece'), ("Mini.open('follow'); Mini.answer(Mini.reach(S.mg.pc, S.mg.at).includes(S.mg.tg) ? 'y' : 'n'); S.mg.end = performance.now() - 1; Mini.tick()", 'Follow the piece, over'),
              ("setSetting('mp', 'find'); Mini.open('find')", 'Find the square in practice'), ("Mini.open('find'); Mini.answer(S.mg.sq); S.mg.end = performance.now() - 1; Mini.tick()", 'a practice run, over'),
              ("setSetting('mp', ''); Mini.open('learn')", 'the board\'s trainer'), ("Mini.open('learn'); Squares.look.sq = 20; render()", 'a square\'s card'), ("Mini.open('learn'); Squares.begin('home')", 'a step of the trainer'),
              ("Mini.open('learn'); Squares.begin('count'); Squares.start()", 'a drill of the trainer'), ("Mini.open('learn'); Squares.begin('white'); Squares.start(); S.ml.asked = 0; Squares.take((S.ml.q.sq + 9) % 32)", 'a miss in it'),
              ("Mini.open('learn'); Squares.begin('colours'); Squares.start(); Squares.finish(S.ml)", 'a round of it, over')]
    for w, h in ((390, 844), (360, 740), (320, 568)):
        hc = b.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True); lp = hc.new_page(); hook(lp); lp.goto(URL + '#course'); lp.wait_for_timeout(800)
        lp.evaluate(SEED); lp.wait_for_timeout(300)
        for js, name in PLACES:
            lp.keyboard.press('Escape'); lp.evaluate("(() => { try { Acct.close(); } catch(e){} })()"); lp.wait_for_timeout(120)
            lp.evaluate(f"(() => {{ {js} }})()"); lp.wait_for_timeout(450); lp.evaluate("Coach.hush(); document.querySelectorAll('#lvup,.lvfloat').forEach(e => e.remove())")
            r = lp.evaluate(SMALL)
            assert not r['small'] and not r['tiny'] and r['wide'] <= w and r['n'] >= 2, (w, name, r)
        lp.keyboard.press('Escape'); lp.evaluate("(() => { try { Acct.close(); } catch(e){} S.shopTab = 'shop'; go('shop'); })()"); lp.wait_for_timeout(400)
        sw = lp.evaluate("""(() => { const g = document.querySelector('.shophd .gseg'), bs = [...g.querySelectorAll('button')], R = e => e.getBoundingClientRect(), col = R(document.querySelector('.shophd'));
          const room = bs.map(x => { const rg = document.createRange(); rg.selectNodeContents(x); return Math.round(R(x).width - rg.getBoundingClientRect().width); });
          return {w: Math.round(R(g).width), col: Math.round(col.width), h: bs.map(x => Math.round(R(x).height)), room, one: new Set(bs.map(x => Math.round(R(x).top))).size === 1, cut: bs.some(x => x.scrollWidth > x.clientWidth + 1)}; })()""")
        # the page's layout on a phone. The end of the page: one small line in the middle, at the bottom of the screen even
        # on a page shorter than the screen (a page cut short here: Train's is longer than a phone), clear of the coach. The
        # buttons that lead on share a card's width. An opening's page has no row of the other openings. A lesson with many
        # lines shows a few and folds the rest. Six buttons under a board are one row.
        lp.evaluate("S.drill = S.drillState = null; S.tr = null; go('drill'); pageTo(0); document.getElementById('view').innerHTML = '<div class=dpanel><p>A short page</p></div>'"); lp.wait_for_timeout(350)
        ft = lp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), f = document.getElementById('foot'), c = f.querySelector('.fcopy'), cr = R(c), t = R(document.querySelector('.tabs')), a = document.getElementById('app');
          const co = document.querySelector('.coach:not([hidden])'), cf = co && [...co.querySelectorAll('button, .cface, svg')].map(R).filter(r => r.width > 30)[0];
          return {text: c.textContent.trim(), mid: Math.round(cr.left + cr.width / 2), gap: Math.round(t.top - cr.bottom), size: parseFloat(getComputedStyle(c).fontSize), line: getComputedStyle(f).borderTopWidth,
            fits: a.scrollHeight <= a.clientHeight + 1, hit: !!cf && !(cr.right < cf.left || cr.left > cf.right || cr.bottom < cf.top || cr.top > cf.bottom)}; })()""")
        print('  the end of the page at', w, ft)
        assert ft['text'].startswith('©') and ft['text'].endswith('mychessprep.com') and abs(ft['mid'] - w / 2) <= 2 and 0 <= ft['gap'] <= 16 and ft['size'] <= 11.5 and ft['line'] == '0px' and not ft['hit'], (w, 'one small line, in the middle, at the bottom of the screen', ft)
        assert ft['fits'], (w, 'a short page is one screen', ft)
        tall = lp.evaluate("(() => { go('course'); pageTo(pager().scrollHeight); const R = e => e.getBoundingClientRect(), last = [...document.querySelectorAll('#view > *')].pop(), c = document.querySelector('.fcopy'); return [Math.round(R(c).top - R(last).bottom), Math.round(R(document.querySelector('.tabs')).top - R(c).bottom)]; })()")
        assert 0 <= tall[0] <= 90 and 0 <= tall[1] <= 16, (w, 'at the end of a long page the line takes no more room than the coach beside it', tall)
        cta = lp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), out = {};
          go('sandbox'); const g = document.getElementById('sbGo'); out.start = [Math.round(R(g).width), Math.round(R(g.closest('.dpanel')).width)];
          useSide('w'); S.chapter = DATA.chapters[2].id; go('learn'); const nv = document.querySelector('.chnav'), bd = document.querySelector('#view .board');
          out.chips = [getComputedStyle(nv).display, Math.round(R(bd).top), document.documentElement.scrollWidth, !!document.querySelector('#view > .crumbs .btn.up')];
          const cs = [...document.querySelectorAll('.cta .btn')].map(R); out.cta = [Math.round(cs[0].left), Math.round(Math.max(...cs.map(r => r.right)))];
          openLine('fried-liver', 4); const li = document.querySelector('.linesin'); out.lines = [li.querySelectorAll(':scope > .seg > button').length, !!li.querySelector('details.linemore:not([open])'), li.querySelectorAll('[data-line]').length, LESSONS[LINES['fried-liver'].lesson].lines.length];
          const la = [...document.querySelectorAll('.lesson-actions > .btn:not(.small)')].map(R); out.acts = la.length ? [Math.round(Math.min(...la.map(r => r.left))), Math.round(Math.max(...la.map(r => r.right)))] : null;
          document.getElementById('exHere').click(); const ct = [...document.querySelectorAll('#view .controls .ctl')]; out.ctl = [ct.length, new Set(ct.map(x => Math.round(R(x).top))).size, Math.round(Math.min(...ct.map(x => R(x).width)))];
          return out; })()""")
        print('  a phone\'s layout at', w, cta)
        assert cta['start'][0] >= cta['start'][1] - 40, (w, 'Start a game is as wide as its card', cta)
        assert cta['chips'][0] == 'none' and cta['chips'][1] < h * .4 and cta['chips'][2] <= w and cta['chips'][3], (w, 'an opening\'s page has no row of the other openings to swipe (Your games, one tap back, lists them), and its board is high on the first screen', cta)
        assert cta['cta'][0] <= 17 and cta['cta'][1] >= w - 17 and cta['acts'][0] <= 17 and cta['acts'][1] >= w - 17, (w, 'the buttons that lead on run the width of the page', cta)
        assert cta['lines'][0] <= 9 and cta['lines'][1] and cta['lines'][2] == cta['lines'][3] > 10, (w, 'a lesson with many lines shows a few, the rest folded, none lost', cta)
        assert cta['ctl'][0] == 6 and cta['ctl'][1] == 1 and cta['ctl'][2] >= 40, (w, 'six buttons under the explore board are one row, each still a target', cta)
        # nothing on a phone swipes sideways: no row, on any of these pages, is wider than its box (a row of openings to
        # swipe through was sent back). The one exception is a table of numbers.
        for js, name in PLACES[:10] + [("useSide('w'); S.chapter = DATA.chapters[2].id; go('learn')", 'an opening'), ("S.drill = S.sbState = null; S.sbSec = 'open'; go('sandbox')", 'the Sandbox with its openings laid open')]:
            lp.keyboard.press('Escape'); lp.evaluate(f"(() => {{ {js} }})()"); lp.wait_for_timeout(350)
            sw2 = lp.evaluate("""[...document.querySelectorAll('#view *')].filter(e => { const cs = getComputedStyle(e); return e.clientWidth > 0 && e.scrollWidth > e.clientWidth + 1 && (cs.overflowX === 'auto' || cs.overflowX === 'scroll') && !e.closest('table, .tblwrap, .board'); }).map(e => (e.id || String(e.className).split(' ')[0] || e.tagName) + ' ' + e.scrollWidth + '>' + e.clientWidth)""")
            assert not sw2, (w, name, 'nothing swipes sideways', sw2)
        lp.evaluate("S.sbSec = null")
        # a board in play. The header and the tabs step aside, so the way back is the first thing on the screen, the board
        # is under it, and the word on a move fits under the board: the page never moves by itself. A wrong move: the
        # verdict with Why beside it, on the screen, the page where it was. A finished game: the steps, the result and Next
        # game in the row under the board. Everything is still big enough for a thumb, and nothing is wider than the screen.
        lp.evaluate("SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; S.drill = S.sbState = null; go('sandbox'); sbStart()"); lp.wait_for_timeout(2300); lp.evaluate("Coach.hush()")
        pl = lp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), b = R(document.getElementById('db')), u = R(document.querySelector('#view .upbar button')), p = R(document.getElementById('sbpanel'));
          return {inplay: document.documentElement.classList.contains('inplay'), header: getComputedStyle(document.querySelector('header.top')).display, navh: getComputedStyle(document.documentElement).getPropertyValue('--nav-h').trim(),
            up: [Math.round(u.top), Math.round(u.height), document.querySelector('#view .upbar button').innerText.trim()], board: [Math.round(b.top), Math.round(b.width), Math.round(b.bottom)], panel: Math.round(p.top), y: pageY(), coach: !!document.querySelector('.coach:not([hidden])') && getComputedStyle(document.querySelector('.coach')).display !== 'none'}; })()""")
        r = lp.evaluate(SMALL); print('  a game at', w, pl)
        assert pl['inplay'] and pl['header'] == 'none' and pl['navh'] == '0px' and 0 <= pl['up'][0] <= 14 and pl['up'][1] >= 40 and pl['up'][2] == 'Leave the game' and pl['board'][0] <= 112 and pl['board'][1] >= w - 34 and pl['y'] == 0 and not pl['coach'], (w, 'a game on a phone', pl)
        assert h - pl['panel'] >= (120 if h >= 700 else 70) and not r['small'] and r['wide'] <= w, (w, 'room under the board for the word on a move', pl, r)
        lp.evaluate("(() => { const D = S.drill, ks = sbMyKids(D.node), bad = legalFor().find(u => !ks.some(c => N[c].u === u)); tryMove(bad.slice(0, 2), bad.slice(2, 4)); })()"); lp.wait_for_timeout(900)
        wr = lp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), c = document.querySelector('.wycard'), y = c.querySelector('.wywhy'), t = R(c.querySelector('.wyt')), cue = document.getElementById('cue');
          return {y: pageY(), board: Math.round(R(document.getElementById('db')).top), title: Math.round(t.bottom), why: [getComputedStyle(y).display, getComputedStyle(y).visibility, Math.round(R(y).height), Math.round(R(y).top)], side: Math.round(R(c.querySelector('.wyside')).top), cue: !!(cue && !cue.hidden), h: innerHeight}; })()""")
        r = lp.evaluate(SMALL); print('  a wrong move at', w, wr)
        assert wr['y'] == 0 and wr['board'] == pl['board'][0], (w, 'a wrong move does not move the page', wr, pl)
        assert wr['why'][0] != 'none' and wr['why'][2] >= 40 and ((wr['why'][1] == 'visible' and wr['why'][3] <= wr['h'] - 26) or wr['cue'] or wr['side'] <= wr['h'] - 64), (w, 'the reasons are on the screen, or Why says they are further down, or the pill does', wr)
        assert wr['title'] <= wr['h'] and not r['small'] and r['wide'] <= w, (w, 'the verdict is on the screen with the board', wr, r)
        lp.evaluate("(() => { const u = S.drill.hint; tryMove(u.slice(0, 2), u.slice(2, 4)); })()"); lp.wait_for_timeout(500)
        assert lp.evaluate("""(async () => { const sleep = ms => new Promise(r => setTimeout(r, ms)); for (let i = 0; i < 60; i++){ let k = 0; while (S.drill && S.drill.state === 'play' && S.drill.busy && k++ < 80) await sleep(50);
          const D = S.drill; if (!D || D.state !== 'play') break; const ks = sbMyKids(D.node); if (!ks.length) break; const u = N[ks[0]].u; tryMove(u.slice(0, 2), u.slice(2, 4)); await sleep(60); } return S.drill.state; })()""") == 'done'
        lp.wait_for_timeout(1100); lp.evaluate("Coach.hush(); document.querySelectorAll('#lvup,.lvfloat').forEach(e => e.remove())")
        dn = lp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), d = document.querySelector('.bcol .sbtool > .dbar'), n = d && d.querySelector('.btn'), vis = x => x && R(x).width > 0;
          return {y: pageY(), bar: d && [d.querySelector('b').innerText.trim(), n.innerText.trim(), Math.round(R(n).bottom)], steps: [...document.querySelectorAll('.sbtool .ctl')].filter(vis).length, own: [vis(document.querySelector('.donebox .sbrest h4')), vis(document.getElementById('sbAgain'))], slip: document.querySelectorAll('.donebox [data-sbslip]').length, h: innerHeight}; })()""")
        r = lp.evaluate(SMALL); print('  a finished game at', w, dn)
        assert dn['y'] == 0 and dn['bar'] and dn['bar'][:2] == ['1 slip', 'Next game'] and dn['bar'][2] <= dn['h'] and dn['steps'] == 2 and dn['own'] == [False, False] and dn['slip'] == 1, (w, 'a finished game: the result and Next game under the board, the page where it was', dn)
        assert not r['small'] and r['wide'] <= w, (w, 'a finished game', r)
        # a tap on the slip in the report puts it on the board, with the coach's word on it
        lp.evaluate("document.querySelector('.donebox [data-sbslip]').click()"); lp.wait_for_timeout(700)
        bk = lp.evaluate("[!!document.querySelector('#pastwhy .wycard'), document.querySelectorAll('#db .arr.r').length, document.querySelectorAll('#db .arr.g').length, document.querySelectorAll('#pastwhy .wygo, #pastwhy #whyShow').length, Math.round(document.getElementById('db').getBoundingClientRect().top) >= 0]")
        assert bk == [True, 1, 1, 0, True], (w, 'the slip on the board again', bk)
        r = lp.evaluate(SMALL); assert not r['small'] and r['wide'] <= w, (w, 'the slip stepped back to', r)
        lp.evaluate("S.drill = S.sbState = null; SB_STATE.w.scope = SB_STATE.b.scope = 'all'; sbSave(); go('course')"); lp.wait_for_timeout(300)
        assert lp.evaluate("[document.documentElement.classList.contains('inplay'), getComputedStyle(document.querySelector('header.top')).display !== 'none', getComputedStyle(document.documentElement).getPropertyValue('--nav-h').trim()]") == [False, True, '55px'], (w, 'away from the board the header and the tabs are back')
        # a unit on a phone has one way on: no arrows to the units either side, and only the step that is next laid open
        # (the first unit's is its steps, a step at a time); a tap opens the other step (the games), and a tap shuts it
        un = lp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), laid = () => [...document.querySelectorAll('.step')].filter(x => x.querySelector('.sx') && R(x.querySelector('.sx')).height > 0).map(x => x.dataset.skey.split(':')[1]);
          const out = {}; S.stepOpen = null; S.slide = 0; S.unit = COURSE[1].id; go('unit'); const nav = [...document.querySelectorAll('.crumbs .unav')]; out.nav = [nav.length, nav.filter(x => R(x).width > 0).length];
          S.unit = COURSE[0].id; go('unit'); out.next = ((document.querySelector('.step.next') || {dataset: {skey: ':'}}).dataset.skey || ':').split(':')[1]; out.open = laid();
          const st = [...document.querySelectorAll('.step')].filter(x => x.querySelector('.sx')); st[1].querySelector('h3').click(); out.one = laid(); st[1].querySelector('h3').click(); out.shut = laid();
          out.steps = st.map(x => x.dataset.skey.split(':')[1]); go('course'); const mini = document.querySelector('.chero .ministeps'); out.mini = mini ? Math.round(R(mini).height) : -1; out.cta = !!document.getElementById('cGo'); return out; })()""")
        print('  a unit at', w, un)
        assert un['nav'] == [1, 0] and un['next'] == 'walk' and un['open'] == ['walk'] and un['one'] == ['walk', un['steps'][1]] and un['steps'] == ['walk', 'games'] and un['shut'] == ['walk'], (w, 'a unit on a phone', un)
        assert un['mini'] == 0 and un['cta'], (w, 'Home\'s hero is the board, the name and the button', un)
        lp.evaluate("go('shop')"); lp.wait_for_timeout(300)
        print('  the shop\'s switch at', w, sw)
        assert sw['w'] >= sw['col'] - 2 and min(sw['h']) >= 44 and min(sw['room']) >= 24 and sw['one'] and not sw['cut'], (w, 'Daily shop | Locker: a full row, each half a target with room around its words', sw)
        if w == 390: lp.screenshot(path=out + 's_phone_shop.png')
        hc.close()

    cp = ctx.new_page(); hook(cp); cp.goto(URL); cp.wait_for_timeout(900)
    cp.evaluate("setSetting('who', 'knight'); setSetting('coach', true); setSetting('size', 'm'); setSetting('theme', 'light'); Coach.say('One tip.')"); cp.wait_for_timeout(300)
    box = cp.evaluate("(() => { const b = document.querySelector('.cbub').getBoundingClientRect(), a = document.querySelector('.cav').getBoundingClientRect(); return [Math.round(b.width), Math.round(a.width), document.querySelector('.cwho').innerText]; })()")
    print('coach bubble, face, name:', box); assert box[0] <= 232 and box[1] >= 76 and box[2].upper() == 'PIP'
    cp.click('#setBtn'); cp.wait_for_timeout(250)
    assert cp.locator('#setPanel [data-coachwho]').count() == 3
    names = []
    for who in ('rook', 'pawn', 'knight'):
        cp.click(f'#setPanel [data-coachwho="{who}"]'); cp.wait_for_timeout(250)
        names.append(cp.evaluate("[SET.who, coachName(), document.querySelector('#setPanel [data-coachwho][aria-pressed=\"true\"]').dataset.coachwho, document.querySelector('.cav svg').innerHTML.length]"))
    print('coaches:', names); assert [n[:3] for n in names] == [['rook', 'Rocco', 'rook'], ['pawn', 'Dot', 'pawn'], ['knight', 'Pip', 'knight']] and len({n[3] for n in names}) == 3
    cp.screenshot(path=out + 's_coaches.png'); cp.keyboard.press('Escape')

    # ---- a lesson opened from a unit: the way forward is at the top, and skipping ahead doesn't count as studying.
    # A lesson counts once its moves are played along with the arrows, or stepped through to the end on its page.
    cp.evaluate("openUnitLesson(UNIT['w-italian'], UNIT['w-italian'].lessons[0])"); cp.wait_for_timeout(500)
    first = cp.evaluate("UNIT['w-italian'].lessons")
    assert cp.inner_text('#topNext').startswith('Next lesson') and cp.evaluate("document.getElementById('topNext').getBoundingClientRect().top") < 260
    assert cp.locator('#playAlong').count() == 1, 'Play along sits beside the drill button'
    assert not cp.evaluate(f"lessonSeen('w', '{first[0]}')")
    cp.keyboard.press('End'); cp.wait_for_timeout(300)
    assert not cp.evaluate(f"lessonSeen('w', '{first[0]}')"), 'jumping to the end is not studying it'
    cp.keyboard.press('Home'); cp.wait_for_timeout(200)
    for _ in range(cp.evaluate('LINES[S.line].n.length')): cp.keyboard.press('ArrowRight'); cp.wait_for_timeout(40)
    cp.wait_for_timeout(300); assert cp.evaluate(f"lessonSeen('w', '{first[0]}')"), 'stepped through to the end: studied'
    cp.click('#topNext'); cp.wait_for_timeout(500)
    assert cp.evaluate(f"[lessonSeen('w', '{first[1]}'), LINES[S.line].lesson, S.studyFrom]") == [False, first[1], 'unit']
    for _ in range(len(first) - 2): cp.click('#topNext'); cp.wait_for_timeout(350)
    assert cp.inner_text('#topNext').startswith('Done'); cp.click('#topNext'); cp.wait_for_timeout(400)
    assert cp.evaluate("[S.view, S.unit]") == ['unit', 'w-italian'] and cp.evaluate("UNIT['w-italian'].lessons.filter(l => lessonSeen('w', l)).length") == 1
    # Play along from the lesson page: the same line on the drill board with the arrow, still under the Home tab
    cp.evaluate("openUnitLesson(UNIT['w-italian'], UNIT['w-italian'].lessons[1])"); cp.wait_for_timeout(500)
    cp.click('#playAlong'); cp.wait_for_timeout(600)
    assert cp.evaluate("[S.view, !!S.drill.guided, S.drill.unit, LINES[S.drill.id].lesson]") == ['drill', True, 'w-italian', first[1]]
    assert tab(cp) == 'Home'

    # ---- a game from the course (its last step), then free play in the Sandbox
    cp.evaluate("doStep(UNIT['w-italian'], 'games')"); cp.wait_for_timeout(700)
    assert cp.evaluate("[S.view, S.drill.scope]") == ['sandbox', 'u:w-italian'] and cp.locator('.sbcourse').count() == 1 and cp.locator('.cban').count() == 0
    cp.evaluate("go('course')"); cp.wait_for_timeout(300); cp.evaluate("go('sandbox')"); cp.wait_for_timeout(400)
    assert cp.locator('.sbcourse').count() == 1, 'the course game is still there when you come back'
    cp.click('#sbFree'); cp.wait_for_timeout(400)
    st = cp.evaluate("[S.view, S.drill, S.sbState, document.querySelectorAll('.sbcourse, #sbFree').length, document.querySelectorAll('[data-sbf^=\"pick:\"]').length > 3, !!document.getElementById('sbGo')]")
    print('free play:', st); assert st == ['sandbox', None, None, 0, True, True]
    cp.click('#sbGo'); cp.wait_for_timeout(600); assert cp.evaluate("S.drill.scope") == 'all' and cp.evaluate("sbEverything()") and cp.locator('.sbcourse, #sbFree').count() == 0
    # a course's game has the same bar over its panel, back to its unit
    cp.evaluate("doStep(UNIT['w-italian'], 'games')"); cp.wait_for_timeout(700)
    assert cp.inner_text('#sbup button').strip() == 'Back to the unit' and cp.locator('.sbcourse .btn').count() == 0
    cp.click('#sbup button'); cp.wait_for_timeout(400); assert cp.evaluate("[S.view, S.unit]") == ['unit', 'w-italian']

    # ---- a piece under a finger (a phone): held, it grows on its square; dragged, it rides above the finger and a soft
    # disc marks the square the finger is over; let go there, the move is made. A mouse carries it as before.
    tp = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2); tq = tp.new_page(); hook(tq)
    tq.goto(URL + '#sandbox'); tq.wait_for_timeout(1200); tq.evaluate("Coach.hush && Coach.hush(); SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; sbStart()"); tq.wait_for_timeout(2400)
    cdp = tp.new_cdp_session(tq)
    at = lambda s: tq.evaluate("s => { const r = document.querySelector('#db svg').getBoundingClientRect(), f = 'abcdefgh'.indexOf(s[0]), k = +s[1] - 1; return [r.left + ((FLIP ? 7 - f : f) + .5) * r.width / 8, r.top + ((FLIP ? k : 7 - k) + .5) * r.height / 8]; }", s)
    touch = lambda kind, pt=None: cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': pt[0], 'y': pt[1]}] if pt else []})
    hand = "(() => { const d = document.getElementById('db'), g = d.querySelector('.ghost'), h = d.querySelector('.hov'), n = e => e && ['x', 'y', 'width', 'cx', 'cy', 'r'].map(k => e.getAttribute(k)).filter(v => v !== null).map(Number); return {g: n(g), up: !!g && g.classList.contains('up'), h: n(h), lift: d.classList.contains('lift'), over: getComputedStyle(d).overflow, fill: h ? getComputedStyle(h).fill : ''}; })()"
    u = tq.evaluate("N[sbMyKids(sbAt(S.drill))[0]].u"); n0 = tq.evaluate("S.drill.hist.length"); a, z = at(u[:2]), at(u[2:4])
    home = tq.evaluate(f"(() => {{ const p = document.querySelector('#db use[data-sq=\"{u[:2]}\"]'); return [+p.getAttribute('x'), +p.getAttribute('y')]; }})()")
    touch('touchStart', a); tq.wait_for_timeout(150); held = tq.evaluate(hand)
    assert held['up'] and held['lift'] and held['over'] == 'visible' and 150 <= held['g'][2] <= 165 and held['h'] is None, ('held: bigger (half again and a little, no more: 185 was sent back), no disc yet', held)
    assert abs(held['g'][0] + held['g'][2] / 2 - (home[0] + 50)) < 1 and abs(held['g'][1] + held['g'][2] - (home[1] + 100)) < 1, ('it stands on its own square', held, home)
    for k in range(1, 6): touch('touchMove', [a[0] + (z[0] - a[0]) * k / 5, a[1] + (z[1] - a[1]) * k / 5]); tq.wait_for_timeout(40)
    over = tq.evaluate(hand); want = tq.evaluate(f"(() => {{ const f = 'abcdefgh'.indexOf('{u[2]}'), k = {u[3]} - 1; return [(FLIP ? 7 - f : f) * 100 + 50, (FLIP ? k : 7 - k) * 100 + 50]; }})()")
    print('a piece under a finger:', held, '->', over)
    assert over['h'][:2] == want and over['h'][2] >= 90 and 'rgba' in over['fill'], ('the disc is on the square under the finger, wider than the square', over, want)
    assert 5 <= want[1] - (over['g'][1] + over['g'][2]) <= 20 and abs(over['g'][0] + over['g'][2] / 2 - want[0]) < 2, ('the piece rides just above the finger (a fifth of a square at most: nearly half a square was too high)', over, want)
    touch('touchEnd'); tq.wait_for_timeout(500)
    done = tq.evaluate("[S.drill.hist.length, N[S.drill.hist[" + str(n0) + "]].u, document.querySelectorAll('#db .ghost, #db .hov').length, document.getElementById('db').classList.contains('lift')]")
    assert done[0] > n0 and done[1] == u and done[2:] == [0, False], ('let go on the square: the move is made and nothing is left behind', done)
    tp.close()
    mq = b.new_page(viewport={'width': 1280, 'height': 900}); hook(mq); mq.goto(URL + '#sandbox'); mq.wait_for_timeout(1200); mq.evaluate("Coach.hush && Coach.hush(); SB_STATE.w.scope = 'all'; SB_STATE.b.scope = 'none'; sbStart()"); mq.wait_for_timeout(2400)
    u = mq.evaluate("N[sbMyKids(sbAt(S.drill))[0]].u"); pt = mq.evaluate("s => { const r = document.querySelector('#db svg').getBoundingClientRect(), f = 'abcdefgh'.indexOf(s[0]), k = +s[1] - 1; return [r.left + (f + .5) * r.width / 8, r.top + (7 - k + .5) * r.height / 8]; }", u[:2])
    mq.mouse.move(pt[0], pt[1]); mq.mouse.down(); mq.mouse.move(pt[0] + 30, pt[1] - 30, steps=3); ms = mq.evaluate(hand); mq.mouse.up()
    assert ms['g'][2] == 100 and not ms['up'] and ms['h'] is None and not ms['lift'], ('under a mouse the piece is its own size at the pointer', ms)
    b.close()
site.stop()
print('ERRORS:', errors); assert not errors
print('shell checks passed')
