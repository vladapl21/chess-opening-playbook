"""Quizzes (app/quizzes.js): the book as a catalogue of tests.

The tab, its address and its place in the history; the catalogue's arithmetic for both colours (every line that can be
drilled in exactly one quiz of its variation, the quizzes of a variation even in size and near ten lines, the exams
where there is more than one quiz); the three pages (pick a side: the two halves, each with its own board playing; a
colour: its openings, each with its quizzes as pips, and its final; an opening: its variations, their quizzes, and
Final exam at the foot), with the best mark beside every quiz and exam; a sitting (the tab lit, the address, the first
line from move one and the others from where they leave the lines already played, no engine, the coach quiet, a wrong
move explained and counted, the next line by itself, a line an earlier one covered passed over); the marking (a clean
line, what a slip costs by how much it gave away and how long the line is, a move missed twice, the letters, the total
weighted by the moves asked); the report card (its rows, the count, the grade as a red stamp with a dark outline, New
best, the tile under it waiting for the stamp, the way on by itself, a tap that keeps it, Continue, Escape, the
browser's Back, Sit it again); what is kept (the best of the sittings, how many, the last) and what it earns (points,
badges); an exam's paper (a share of every group, another draw each sitting, the pass mark); leaving (the bar, a tab,
a reload: nothing kept); two copies merged; less motion; a phone; a new visitor. Over local HTTP with the places as
paths."""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e2e_white import launch, out  # noqa: E402
from serve import Site  # noqa: E402
errors = []; out = Path(out)
site = Site(docs=True); URL = site.start()
PATHS = "window.__paths = true"
def seeded(n): return "Qz.rand = (() => { let x = SEED; return () => (x = (x * 16807) % 2147483647) / 2147483647; })()".replace('SEED', str(n))


def hook(pg, name=''):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)


def play_line(pg, slips=0, twice=False):
    """the line on the board to its end, from memory; `slips` wrong moves first (twice: two at the same move)"""
    again = False
    for _ in range(500):
        st = pg.evaluate("(() => { const D = S.drill; return !D || !D.qz ? 'gone' : D.qzEnd ? 'end' : (D.busy || D.intro || D.pv !== undefined) ? 'wait' : 'go'; })()")
        if st in ('gone', 'end'): return st
        if st == 'wait': pg.wait_for_timeout(50); continue
        if slips or again:
            bad = pg.evaluate("(() => { const ex = expectedMove()[0]; return legalFor().find(u => u !== ex && u.slice(0, 2) !== ex.slice(0, 2)); })()")
            if bad:
                pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_timeout(320)
                if again: again = False
                else:
                    slips -= 1; again = twice
                continue
        u = pg.evaluate("expectedMove()[0]"); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(100)
    raise AssertionError('a line did not end')


def sit(pg, plan=None, shot=None):
    """a whole sitting: plan[k] = (slips, twice) for line k; returns the lines' results as the page kept them"""
    plan = plan or {}; k = 0; res = None
    while pg.evaluate("!!S.qzs"):
        s = plan.get(k, (0, False)); play_line(pg, s[0], s[1])
        if shot and k == shot[0]: pg.screenshot(path=str(out / shot[1]))
        res = pg.evaluate("S.qzs ? JSON.parse(JSON.stringify(S.qzs.res)) : null") or res; k += 1
        pg.wait_for_function("!S.qzs || (S.drill && S.drill.qz && !S.drill.qzEnd)", timeout=8000)
        assert k < 80
    return res


def side_xy(pg, s):
    """a point inside a colour's half (the halves are cut on a slant, so the middle of the box is on the cut)"""
    return pg.evaluate("""s => { const d = document.querySelector('.qzduel').getBoundingClientRect(), tall = matchMedia('(max-width:640px)').matches;
      return tall ? [d.left + d.width / 2, d.top + d.height * (s === 'w' ? .2 : .8)] : [d.left + d.width * (s === 'w' ? .2 : .8), d.top + d.height / 2]; }""", s)


CAT = """s => { const c = Qz.cat(s), B = BOOKS[s], all = new Set(B.drillAll), seen = new Map(); const bad = [];
  for (const o of c.ops){ for (const v of o.vars){ const n = v.ids.length, q = v.quizzes.length, want = Math.max(1, Math.round(n / 10)), sz = v.quizzes.map(x => x.ids.length);
      if (q !== want) bad.push(['count', v.id, n, q]); if (Math.max(...sz) - Math.min(...sz) > 1) bad.push(['uneven', v.id, sz]); if (sz.reduce((a, b) => a + b, 0) !== n) bad.push(['sum', v.id]);
      if (!!v.exam !== (q >= 2)) bad.push(['vexam', v.id]); if (v.exam && !(v.exam.n >= 8 && v.exam.n <= 20 && v.exam.n <= n)) bad.push(['vexam n', v.id, v.exam.n, n]);
      for (const x of v.quizzes) for (const id of x.ids){ if (seen.has(id)) bad.push(['twice', id]); seen.set(id, x.key); if (!all.has(id)) bad.push(['not drillable', id]);
        const L = B.lessons.find(l => l.id === B.lines.find(y => y.id === id).lesson); if (L.part !== v.id && !v.also.includes(L.part)) bad.push(['part', id]); }
      // a variation of one line is folded into the one beside it: none is left alone where there is another, and what was folded in was one line each
      if (n === 1 && o.vars.length > 1) bad.push(['one line', v.id]);
      for (const pid of v.also){ const m = v.ids.filter(id => B.lessons.find(l => l.id === B.lines.find(y => y.id === id).lesson).part === pid).length; if (m !== 1) bad.push(['folded', pid, m]); } }
    if (!!o.exam !== (o.nq >= 2)) bad.push(['oexam', o.id]); }
  for (const id of all) if (!seen.has(id)) bad.push(['left out', id]);
  const sizes = c.ops.flatMap(o => o.vars.flatMap(v => v.quizzes.map(x => x.ids.length)));
  return {bad, ops: c.ops.length, chapters: B.chapters.length, nq: c.nq, lines: all.size, folded: c.ops.flatMap(o => o.vars).reduce((a, v) => a + v.also.length, 0), min: Math.min(...sizes), max: Math.max(...sizes), mean: sizes.reduce((a, b) => a + b, 0) / sizes.length, exam: c.exam && c.exam.n,
    big: c.ops.flatMap(o => o.vars).filter(v => v.ids.length >= 5).every(v => v.quizzes.every(x => x.ids.length >= 5 && x.ids.length <= 14))}; }"""

try:
    with sync_playwright() as p:
        b = launch(p)
        c = b.new_context(viewport={'width': 1280, 'height': 800}); c.add_init_script(PATHS)
        pg = c.new_page(); hook(pg, 'desk'); pg.goto(URL + 'home'); pg.wait_for_function("typeof go === 'function'")

        # ---- the tab
        tabs = pg.locator('.tabs [role=tab]').all_inner_texts(); print('tabs:', tabs)
        assert len(tabs) == 10 and tabs[4] == 'Quizzes' and tabs[3].startswith('Train') and tabs[5] == 'Mini games', tabs
        pg.click('.tabs [data-view=quizzes]'); pg.wait_for_selector('.qzduel')
        st = pg.evaluate("({path: location.pathname, sel: document.querySelector('.tabs [aria-selected=true]').dataset.view, d: Nav.depth(), h2: document.querySelector('.qztop h2').textContent, tip: (document.querySelector('.coach .cbub') || {}).innerText || ''})")
        print('the tab:', st); assert st['path'] == '/quizzes' and st['sel'] == 'quizzes' and st['d'] == 1 and st['h2'] == 'Pick a side'
        assert not st['tip'], ('the two colours are the whole page: the coach waits for the next one', st['tip'])

        # ---- the catalogue adds up, for both colours
        for s in ('w', 'b'):
            m = pg.evaluate(CAT, s); print(' catalogue', s, {k: v for k, v in m.items() if k != 'bad'})
            assert not m['bad'], m['bad'][:6]
            assert m['ops'] == m['chapters'] and m['big'] and 7 <= m['mean'] <= 12 and m['max'] <= 14, ('quizzes of about ten lines', m)
            assert 16 <= m['exam'] <= 30
        # the tree's order: a quiz's lines are neighbours (each shares its first moves with the one before it more than with a line of another quiz, on the whole)
        nb = pg.evaluate("""(() => { const sh = (a, b) => { let c = 0; while (c < a.length && c < b.length && a[c] === b[c]) c++; return c; }; let inq = 0, n1 = 0, out = 0, n2 = 0;
          for (const s of ['w', 'b']) for (const o of Qz.cat(s).ops) for (const v of o.vars){ const L = id => BOOKS[s].lines.find(l => l.id === id).n;
            v.quizzes.forEach((q, k) => { for (let i = 1; i < q.ids.length; i++){ inq += sh(L(q.ids[i - 1]), L(q.ids[i])); n1++; } if (k){ out += sh(L(v.quizzes[k - 1].ids[0]), L(q.ids[q.ids.length - 1])); n2++; } }); }
          return [inq / n1, out / Math.max(1, n2)]; })()""")
        print(' moves shared by neighbours in a quiz:', round(nb[0], 1), '· by the ends of two quizzes:', round(nb[1], 1)); assert nb[0] > nb[1] + 2

        # ---- pick a side
        d = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), d = document.querySelector('.qzduel'), at = (x, y) => (document.elementFromPoint(x, y).closest('.qzside') || {className: ''}).className, r = R(d);
          return {sides: [...document.querySelectorAll('.qzside')].map(e => e.getAttribute('aria-label')), left: at(r.left + r.width * .2, r.top + r.height / 2), right: at(r.left + r.width * .8, r.top + r.height / 2),
            boards: document.querySelectorAll('.qzstage .qzfilm svg').length, words: [...document.querySelectorAll('.qzsidetx')].map(e => e.innerText.replace(/\s+/g, ' ').trim()), names: Qz.cat('w').ops.concat(Qz.cat('b').ops).map(o => o.name), stats: [...document.querySelectorAll('.qztop .qzstats i')].map(e => e.textContent), or: document.querySelector('.qzor').textContent,
            h: r.height, onScreen: r.bottom <= innerHeight + 1}; })()""")
        print('pick a side:', d)
        assert 'qzside w' in d['left'] and 'qzside b' in d['right'] and d['boards'] == 2 and d['onScreen']
        assert d['sides'][0].startswith('White: ') and 'openings' in d['sides'][0] and 'quizzes' in d['sides'][0] and d['sides'][1].startswith('Black: ')
        assert d['stats'] == ['quizzes passed', 'grade average', 'exams passed'], d['stats']
        # a colour is every opening of it: no opening is named over it, however its board is playing
        assert all(w.upper().startswith(c) for w, c in zip(d['words'], ('WHITE', 'BLACK'))) and not any(n in w for w in d['words'] for n in d['names']), d['words']
        # the boards play: the position changes
        f0 = pg.evaluate("[...document.querySelectorAll('.qzstage .qzfilm')].map(e => e.innerHTML)"); pg.wait_for_timeout(3600)      # (an opening's last position is held a moment before the next one starts)
        f1 = pg.evaluate("[...document.querySelectorAll('.qzstage .qzfilm')].map(e => e.innerHTML)"); assert f0[0] != f1[0] and f0[1] != f1[1], 'both boards are alive'
        w0 = pg.evaluate("[...document.querySelectorAll('.qzsidetx')].map(e => e.innerText)"); pg.wait_for_timeout(2400)
        assert pg.evaluate("[...document.querySelectorAll('.qzsidetx')].map(e => e.innerText)") == w0, 'and no word of a colour changes while they do'
        pg.screenshot(path=str(out / 'quiz_duel.png'))
        x, y = side_xy(pg, 'w'); pg.mouse.move(x, y); pg.wait_for_timeout(600)
        cut = pg.evaluate("getComputedStyle(document.querySelector('.qzduel')).getPropertyValue('--cut').trim()"); assert cut == '57%', ('the half under the pointer takes more of the board', cut)
        pg.mouse.click(x, y); pg.wait_for_selector('.qzgrid'); pg.wait_for_timeout(500)

        # ---- a colour's page
        sp = pg.evaluate("""(() => { const c = Qz.cat('w'); return {path: location.pathname, d: Nav.depth(), up: document.querySelector('.crumbs .btn.up').innerText.trim(), h2: document.querySelector('.qzband h2').textContent, cards: [...document.querySelectorAll('.qzop')].map(e => e.dataset.qzop),
          want: c.ops.map(o => o.id), pips: [...document.querySelectorAll('.qzop')].map(e => e.querySelectorAll('.qzpips i').length), nq: c.ops.map(o => o.nq), last: document.querySelector('.qzpage').lastElementChild.className, fin: document.querySelector('.qzfinal h3').textContent,
          exam: document.querySelector('.qzfinal .qzq.exam b').textContent, none: document.querySelectorAll('.qzop .qzg.none').length, side: SIDE, wide: document.documentElement.scrollWidth <= innerWidth}; })()""")
        print('a colour:', {k: v for k, v in sp.items() if k not in ('cards', 'want', 'pips', 'nq')})
        tip = pg.evaluate("(document.querySelector('.coach .cbub') || {}).innerText || ''"); assert 'tests' in tip and len([x for x in tip.split('\n') if x.strip()]) <= 4, ('the coach says what the tab is, on a colour\'s page, once', tip)
        pg.evaluate("Coach.hush()")
        assert sp['path'] == '/quizzes/w' and sp['d'] == 2 and sp['up'] == 'Quizzes' and sp['h2'] == 'White' and sp['cards'] == sp['want'] and sp['pips'] == sp['nq'] and sp['side'] == 'w' and sp['wide']
        assert sp['last'] == 'qzfinal' and sp['fin'] == 'Final exam' and sp['exam'] == 'The White final', 'the colour\'s final is the last thing on its page'
        band = lambda: pg.evaluate("(() => { const b = document.querySelector('.qzband'); return [b.innerHTML, b.querySelector('.kicker').textContent, b.querySelector('.qzsub').textContent, [...b.querySelectorAll('.qzstats i')].map(e => e.textContent)]; })()")
        b0 = band(); pg.wait_for_timeout(2200); b1 = band()
        assert b0 == b1, 'nothing in the colour\'s top box changes by itself'
        assert 'every opening' in b0[1] and 'openings' in b0[2] and b0[3] == ['quizzes passed', 'grade average', 'exams passed'] and not any(n in b0[1] for n in d['names']), ('the box is about the whole colour, and says so', b0[1:])
        pg.screenshot(path=str(out / 'quiz_side.png'), full_page=True)
        # an opening's tile plays its own first moves under the pointer
        pg.hover('.qzop'); t0 = pg.evaluate("document.querySelector('.qzop .qzthumb').innerHTML"); pg.wait_for_timeout(1500)
        assert pg.evaluate("document.querySelector('.qzop .qzthumb').innerHTML") != t0, 'the tile under the pointer plays'
        op = sp['want'][0]; pg.click(f'.qzop[data-qzop="{op}"]'); pg.wait_for_selector('.qztiles'); pg.wait_for_timeout(400)

        # ---- an opening's page
        o = pg.evaluate("""(() => { const q = S.qz, c = Qz.cat(q.s), o = c.ops.find(x => x.id === q.ch), kids = [...document.querySelector('.qzpage').children].map(e => e.className.split(' ')[0]);
          return {path: location.pathname, d: Nav.depth(), up: document.querySelector('.crumbs .btn.up').innerText.trim(), h2: document.querySelector('.qzband h2').textContent, name: o.name, vars: [...document.querySelectorAll('.qzvar h3')].map(e => e.textContent), want: o.vars.map(v => v.name),
            tiles: [...document.querySelectorAll('.qzvar')].map(e => e.querySelectorAll('.qzq').length), nq: o.vars.map(v => v.quizzes.length), kids, fin: document.querySelector('.qzfinal h3').textContent,
            exams: [...document.querySelectorAll('.qzfinal .qzq.exam')].map(e => e.dataset.qzkey), wantEx: o.vars.filter(v => v.exam).map(v => v.exam.key).concat(o.exam ? [o.exam.key] : []), grades: document.querySelectorAll('.qzq .qzg').length, all: document.querySelectorAll('.qzq').length,
            keys: [...document.querySelectorAll('.qzvar .qzq')].map(e => e.dataset.qzkey), lines: [...document.querySelectorAll('.qzvar .qzq .qzqn .qzsub')].map(e => e.textContent)}; })()""")
        print('an opening:', {k: v for k, v in o.items() if k not in ('keys', 'lines', 'kids')})
        assert o['path'] == f'/quizzes/w/{op}' and o['d'] == 3 and o['up'] == 'White' and o['h2'] == o['name'] and o['vars'] == o['want'] and o['tiles'] == o['nq']
        assert o['kids'][0] == 'qzband' and o['kids'][-1] == 'qzfinal' and set(o['kids'][1:-1]) == {'qzvar'} and o['fin'] == 'Final exam', 'the variations, then Final exam at the foot'
        assert o['exams'] == o['wantEx'] and o['grades'] == o['all'], 'a best mark (or its place) beside every quiz and exam'
        assert all(' line' in x for x in o['lines'])
        pg.screenshot(path=str(out / 'quiz_opening.png'), full_page=True)
        # the browser's Back: the opening, the colour, the first page, Home
        pg.go_back(); pg.wait_for_timeout(350); assert pg.evaluate("location.pathname") == '/quizzes/w'
        pg.go_back(); pg.wait_for_timeout(350); assert pg.evaluate("location.pathname") == '/quizzes'
        pg.go_back(); pg.wait_for_timeout(350); assert pg.evaluate("location.pathname") == '/home'
        pg.goto(URL + f'quizzes/w/{op}'); pg.wait_for_selector('.qztiles'); assert pg.evaluate("S.qz.ch") == op, 'a link straight to an opening\'s quizzes'

        # ---- the marking
        mk = pg.evaluate("""(() => { const m = (n, c, t) => Qz.mark(n, c, t); return {clean: m(8, [], false), one: m(8, [1], false), sound: m(8, [.3], false), blunder: m(8, [1.6], false), short: m(2, [1], false), long: m(14, [1], false), two: m(8, [1, 1], false),
          twice: m(8, [1.4], true), floor: m(1, [1.6, 1.6], true), L: [100, 97, 96, 93, 90, 87, 83, 80, 77, 73, 70, 69, 60, 59, 0].map(p => Qz.letter(p))}; })()""")
        print('marks:', mk)
        assert mk['clean'] == 1 and mk['one'] == 0.74 and mk['sound'] > mk['one'] > mk['blunder'] and mk['short'] < mk['one'] < mk['long'] and mk['two'] < mk['one'] and mk['twice'] < mk['blunder'] and mk['floor'] == 0
        assert mk['L'] == ['A+', 'A+', 'A', 'A', 'A−', 'B+', 'B', 'B−', 'C+', 'C', 'C−', 'D', 'D', 'F', 'F'], mk['L']

        # ---- a sitting: the first quiz, with a slip in its second line and a move missed twice in its fourth
        big = [k for k, t_ in zip(o['keys'], o['lines']) if int(t_.split()[0]) >= 6]; key = big[0]; pg.evaluate(seeded(7))      # (the opening's first variation may be a line or two)
        lv0 = pg.evaluate("Level.of().xp"); pg.click(f'.qzq[data-qzkey="{key}"]'); pg.wait_for_function("S.qzs && S.drill && S.drill.qz")
        t = pg.evaluate("""({path: location.pathname, sel: document.querySelector('.tabs [aria-selected=true]').dataset.view, d: Nav.depth(), up: document.querySelector('.upbar .btn.up').innerText.replace(/\\n/g, ' | '), n: S.qzs.ids.length, want: Qz.find(S.qzs.key).ids.length,
          same: [...S.qzs.ids].sort().join() === [...Qz.find(S.qzs.key).ids].sort().join(), order: S.qzs.ids.join() !== Qz.find(S.qzs.key).ids.join(), s0: S.drill.s0, head: document.querySelector('.qzpanel h3').innerText, pips: document.querySelectorAll('.qzpanel .qzpips i').length,
          eng: !!document.getElementById('deng') || !document.getElementById('deval').hidden, coach: !!document.querySelector('.coach .cbub'), name: document.querySelector('.qzpanel .kicker').textContent})""")
        print('a sitting:', t)
        assert t['path'] == f'/quizzes/w/{op}/play' and t['sel'] == 'quizzes' and t['d'] == 4 and t['up'].startswith('Leave the quiz') and t['n'] == t['want'] and t['same'] and t['order'] and t['s0'] == 0
        assert t['head'].startswith('Line 1') and f"of {t['n']}" in t['head'] and t['pips'] == t['n'] and not t['eng'] and not t['coach']
        # the first line: a slip is explained and counted, the move goes back
        pg.wait_for_function("S.drill && !S.drill.busy && !S.drill.intro && S.drill.pv === undefined")
        spots = []; res = None; k = 0; plan = {1: (1, False), 3: (1, True)}
        while pg.evaluate("!!S.qzs"):
            spots.append(pg.evaluate("[S.drill.s0, Qz.spot(S.qzs, S.qzs.k), S.qzs.k]"))
            if k == 1:
                pg.wait_for_function("S.drill && !S.drill.busy && !S.drill.intro && S.drill.pv === undefined && isMine(N[LINES[S.drill.id].n[S.drill.i + 1]])")
                bad = pg.evaluate("(() => { const ex = expectedMove()[0]; return legalFor().find(u => u !== ex && u.slice(0, 2) !== ex.slice(0, 2)); })()"); i0 = pg.evaluate("S.drill.i")
                pg.evaluate(f"tryMove('{bad[:2]}', '{bad[2:4]}')"); pg.wait_for_selector('.wycard')
                w = pg.evaluate("({i: S.drill.i, m: S.drill.mistakes, hint: !!S.drill.hint, card: document.querySelector('.wycard').innerText.length, go: !!document.querySelector('.wygo')})")
                assert w['i'] == i0 and w['m'] == 1 and w['hint'] and w['card'] > 60 and w['go'], ('a wrong move goes back, is counted and is explained', w)
                pg.screenshot(path=str(out / 'quiz_slip.png'))
                play_line(pg, 0)
            else:
                s = plan.get(k, (0, False)); play_line(pg, s[0], s[1])
            if k == 1:
                e = pg.evaluate("({res: document.querySelector('.qzres').textContent, btn: document.querySelectorAll('.qzpanel button').length, eng: !!document.getElementById('deng') || !document.getElementById('deval').hidden, st: S.drill.state, pip: document.querySelectorAll('.qzpanel .qzpips i.slip').length})")
                assert e['res'] == '1 slip' and e['btn'] == 0 and not e['eng'] and e['st'] == 'play' and e['pip'] == 1, ('a line\'s end: its result, no button, no engine', e)
                pg.screenshot(path=str(out / 'quiz_line_end.png'))
            res = pg.evaluate("S.qzs ? JSON.parse(JSON.stringify(S.qzs.res)) : null") or res; k += 1
            pg.wait_for_function("!S.qzs || (S.drill && S.drill.qz && !S.drill.qzEnd)", timeout=8000)
        print('  each line started at', [x[0] for x in spots])
        assert all(a == bq for a, bq, _ in spots) and spots[0][0] == 0 and any(a > 0 for a, _, _ in spots[1:]), 'the first line from move one, the others from where they leave the lines already played'
        played = [r for r in res if r and not r.get('skip')]
        assert len(res) == t['n'] and played[1]['slips'] == 1 and not played[1]['twice'] and played[3]['slips'] == 1 and played[3]['twice'], [(r['slips'], r['twice']) for r in played]
        assert all(r['mark'] == 1 for i, r in enumerate(played) if i not in (1, 3)) and played[3]['mark'] < played[1]['mark'] < 1
        for r in played:      # the page's own arithmetic, line by line
            want = 1 if not r['slips'] else max(0, round((1 - (.25 if r['twice'] else .1) - 1.6 * r['c'] / (max(1, r['n']) + 2)) * 100) / 100)
            assert abs(r['mark'] - want) < 0.011, (r, want)
        tot = sum(max(1, r['n']) for r in played); pct = round(100 * sum(max(1, r['n']) * r['mark'] for r in played) / tot)

        # ---- the report card
        pg.wait_for_selector('#qzcard.shown')
        c0 = pg.evaluate("""({on: Qz.cardOn, view: S.view, path: location.pathname, d: Nav.depth(), role: document.getElementById('qzcard').getAttribute('role'), label: document.getElementById('qzcard').getAttribute('aria-label'),
          rows: document.querySelectorAll('#qzRows li').length, pending: !!document.querySelector('.qzq.pending'), hid: getComputedStyle(document.querySelector('.qzq.pending .qzg')).visibility, coach: !!document.querySelector('.coach .cbub'), lvup: !!document.getElementById('lvup')})""")
        print('the report card:', c0)
        assert c0['on'] and c0['view'] == 'quizzes' and c0['path'] == f'/quizzes/w/{op}' and c0['d'] == 4 and c0['role'] == 'dialog' and c0['rows'] == len(played) and c0['pending'] and c0['hid'] == 'hidden' and not c0['coach'] and not c0['lvup']
        pg.wait_for_function("document.getElementById('qzcard').classList.contains('graded')", timeout=6000)
        pg.evaluate("document.getElementById('qzPaper').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true}))"); pg.wait_for_timeout(900)      # a tap on the card keeps it
        cd = pg.evaluate("""(() => { const cs = (s, p) => getComputedStyle(document.querySelector(s))[p], root = getComputedStyle(document.documentElement), hex = v => { const e = document.createElement('i'); e.style.color = v; document.body.appendChild(e); const o = getComputedStyle(e).color; e.remove(); return o; };
          const st = document.querySelector('#qzStamp'), r = st.getBoundingClientRect(), pr = document.getElementById('qzPaper').getBoundingClientRect();
          return {pct: document.getElementById('qzPct').textContent, letter: document.querySelector('#qzStamp text').textContent, fill: cs('#qzStamp .qs2', 'fill'), red: hex(root.getPropertyValue('--qz-red').trim()), stroke: cs('#qzStamp .qs2', 'stroke'), outline: hex(root.getPropertyValue('--qz-outline').trim()),
            sw: parseFloat(cs('#qzStamp .qs2', 'strokeWidth')), order: cs('#qzStamp .qs2', 'paintOrder'), ring: cs('#qzStamp .qs1', 'stroke'), op: cs('#qzStamp', 'opacity'), inPaper: r.right <= pr.right + 30 && r.left >= pr.left, cls: document.getElementById('qzcard').className,
            rows: [...document.querySelectorAll('#qzRows li')].map(li => [li.className.trim(), li.querySelector('em').textContent, +li.querySelector('b').textContent]), sum: document.querySelector('.qzsumtx').innerText.replace(/\\n/g, ' | '), verdict: document.getElementById('qzVerdict').innerText.trim(),
            title: document.querySelector('#qzPaper h3').textContent, ph: document.querySelector('.qzph').textContent, btns: [...document.querySelectorAll('.qzacts .btn')].map(e => e.innerText.trim()), onScreen: pr.top >= 0 && pr.bottom <= innerHeight}; })()""")
        print('  ', {k: v for k, v in cd.items() if k != 'rows'})
        assert cd['pct'] == f'{pct}%' and cd['letter'] == pg.evaluate(f"Qz.letter({pct})"), (cd['pct'], pct)
        assert cd['fill'] == cd['red'] and cd['stroke'] == cd['outline'] and cd['sw'] >= 10 and 'stroke' in cd['order'] and cd['ring'] == cd['red'] and cd['op'] == '1', 'the grade is red, with a thick dark outline'
        assert cd['rows'][1][0] == 'slip' and cd['rows'][1][1] == '1 slip' and cd['rows'][3][0] == 'bad' and 'a move shown' in cd['rows'][3][1] and all(r[0] == 'ok' and r[1] == 'Clean' and r[2] == 100 for i, r in enumerate(cd['rows']) if i not in (1, 3))
        assert cd['ph'] == 'Report card' and cd['btns'] == ['Continue', 'Sit it again'] and cd['onScreen'] and 'stay' in cd['cls'] and '2 slips in 2 lines' in cd['sum'] and f"{len(played)} lines" in cd['sum']
        pg.screenshot(path=str(out / 'quiz_card.png'))
        pg.wait_for_timeout(3400); assert pg.evaluate("Qz.cardOn"), 'a card that was tapped stays until it is closed'
        rec = pg.evaluate(f"Prog.d.qz[{json.dumps(key)}]"); assert rec[0] == pct and rec[1] == 1 and rec[3] == pct, rec
        # the lines played count as lines played from memory do
        ln = pg.evaluate("(() => { const ids = Qz.find(%s).ids; return [ids.filter(id => Prog.rec(id)).length, ids.filter(id => (Prog.rec(id) || {}).clean).length]; })()" % json.dumps(key)); print('  lines recorded:', ln)
        assert ln[0] == len(played) and ln[1] == len(played) - 2
        pg.click('#qzGo'); pg.wait_for_timeout(250)
        fly = pg.evaluate("({fly: !!document.querySelector('.qzstamp.qzfly'), out: document.getElementById('qzcard') ? document.getElementById('qzcard').className : ''})"); assert fly['fly'] and 'out' in fly['out'], ('the grade flies to its tile', fly)
        pg.wait_for_function("!document.getElementById('qzcard') && !document.querySelector('.qzfly')", timeout=4000)
        a = pg.evaluate(f"""(() => {{ const t = document.querySelector('.qzq[data-qzkey="{key}"]'); return {{path: location.pathname, d: Nav.depth(), fresh: t.classList.contains('fresh'), pending: t.classList.contains('pending'), g: t.querySelector('.qzg').innerText.replace(/\\n/g, ' '), label: t.querySelector('.qzg').getAttribute('aria-label'),
          stats: [...document.querySelectorAll('.qzband .qzstats b')].map(e => e.textContent), xp: Level.of().xp, badge: !!(Prog.d.badges || {{}}).qz1}}; }})()""")
        print('back in the catalogue:', a)
        assert a['path'] == f'/quizzes/w/{op}' and a['d'] == 3 and a['fresh'] and not a['pending'] and a['g'] == f"{cd['letter']} {pct}%" and f'{pct} percent' in a['label']
        passed = pct >= 70; assert a['stats'][0].startswith('1/' if passed else '0/') and a['badge'] == passed and a['xp'] > lv0
        pg.screenshot(path=str(out / 'quiz_after.png'))

        # ---- a clean sitting: New best, full marks, the card going on by itself
        pg.evaluate(seeded(11)); xp0 = pg.evaluate("Level.of().xp")
        pg.click(f'.qzq[data-qzkey="{key}"]'); pg.wait_for_function("S.qzs && S.drill && S.drill.qz"); order2 = pg.evaluate("S.qzs.ids.join()")
        sit(pg); pg.wait_for_function("document.getElementById('qzcard') && document.getElementById('qzcard').classList.contains('graded')", timeout=8000)
        n2 = pg.evaluate("({pct: document.getElementById('qzPct').textContent, letter: document.querySelector('#qzStamp text').textContent, verdict: document.getElementById('qzVerdict').innerText.replace(/\\s+/g, ' ').trim(), burst: !!document.querySelector('#qzStamp .burst'), sum: document.querySelector('.qzsumtx').innerText})")
        print('a clean sitting:', n2); assert n2['letter'] == 'A+' and 'new best' in n2['verdict'].lower() and cd['letter'] in n2['verdict'] and 'Not one slip' in n2['sum'] and n2['burst']
        pg.wait_for_timeout(700); assert pg.evaluate("document.getElementById('qzPct').textContent") == '100%'
        pg.wait_for_function("document.getElementById('qzcard') && document.getElementById('qzcard').classList.contains('going')", timeout=4000)
        pg.wait_for_function("!document.getElementById('qzcard')", timeout=6000)      # nothing tapped: it goes on by itself
        r2 = pg.evaluate(f"({{rec: Prog.d.qz[{json.dumps(key)}], g: document.querySelector('.qzq[data-qzkey=\"{key}\"] .qzg').innerText.replace(/\\n/g, ' '), badges: ['qz1', 'qza'].map(k => !!(Prog.d.badges || {{}})[k]), xp: Level.of().xp, sub: document.querySelector('.qzq[data-qzkey=\"{key}\"] .qzqn .qzsub').textContent}})")
        print('  ', r2); assert r2['rec'][0] == 100 and r2['rec'][1] == 2 and r2['rec'][3] == 100 and r2['g'] == 'A+ 100%' and r2['badges'] == [True, True] and 'sat 2 times' in r2['sub']
        assert r2['xp'] >= xp0 + (0 if passed else 6), 'a quiz passed is worth its points once'
        # a worse sitting leaves the best where it is
        pg.evaluate(seeded(23)); pg.click(f'.qzq[data-qzkey="{key}"]'); pg.wait_for_function("S.qzs && S.drill && S.drill.qz"); assert pg.evaluate("S.qzs.ids.join()") != order2, 'a new order each sitting'
        sit(pg, {0: (1, False), 2: (1, False)}); pg.wait_for_function("document.getElementById('qzcard') && document.getElementById('qzcard').classList.contains('graded')", timeout=8000)
        v3 = pg.evaluate("document.getElementById('qzVerdict').innerText.replace(/\\s+/g, ' ').trim()"); r3 = pg.evaluate(f"Prog.d.qz[{json.dumps(key)}]"); print('a worse sitting:', v3, r3)
        assert 'still A+' in v3 and 'new best' not in v3.lower() and r3[0] == 100 and r3[1] == 3 and r3[3] < 100
        # Escape closes it; the browser's Back closes it first too
        pg.keyboard.press('Escape'); pg.wait_for_function("!document.getElementById('qzcard')", timeout=4000); assert pg.evaluate("location.pathname") == f'/quizzes/w/{op}'
        assert pg.evaluate(f"document.querySelector('.qzq[data-qzkey=\"{key}\"] .qzg').innerText.replace(/\\n/g, ' ')") == 'A+ 100%', 'the catalogue shows the best'

        # ---- a line an earlier one already played to its end is passed over
        pair = pg.evaluate("""(() => { const ls = BOOKS.w.drillAll.map(id => LINES[id]).filter(Boolean); for (const a of ls) for (const b of ls) if (a !== b && b.n.length > a.n.length && a.n.every((x, i) => b.n[i] === x)) return [b.id, a.id]; return null; })()""")
        if pair:
            pg.evaluate(f"Qz.begin({{key: 'q:w:test:1', s: 'w', ch: '{op}', kind: 'quiz', name: 'A test', sub: '', ids: {json.dumps(pair)}}})"); pg.wait_for_function("S.qzs && S.drill && S.drill.qz")
            sit(pg); pg.wait_for_selector('#qzcard'); rs = pg.evaluate("JSON.parse(JSON.stringify(Qz.cardT.res))"); print('a line inside another:', [(r['n'], bool(r.get('skip'))) for r in rs])
            assert rs[1].get('skip') and pg.evaluate("document.querySelectorAll('#qzRows li').length") == 1
            hb = pg.evaluate("Nav.depth()"); pg.go_back(); pg.wait_for_function("!document.getElementById('qzcard')", timeout=4000); assert pg.evaluate("[location.pathname, Nav.depth()]") == [f'/quizzes/w/{op}', hb - 1], 'Back closes the card and stays on the page under it'
            pg.evaluate("delete Prog.d.qz['q:w:test:1']; Prog.save()")

        # ---- an exam: a share of every variation, another paper each time, the pass mark
        ex = pg.evaluate("""(() => { const o = Qz.cat('w').ops.find(x => x.exam && x.vars.length >= 2), f = Qz.find(o.exam.key), sets = [1, 2, 3].map(() => Qz.draw('w', f.pool, f.it.n));
          return {key: o.exam.key, op: o.id, n: f.it.n, sizes: sets.map(s => s.length), uniq: sets.map(s => new Set(s).size), per: sets[0].length && f.pool.map(g => sets[0].filter(id => g.includes(id)).length), groups: f.pool.map(g => g.length), differ: sets[0].join() !== sets[1].join() || sets[1].join() !== sets[2].join(),
            inside: sets.every(s => s.every(id => f.pool.some(g => g.includes(id))))}; })()""")
        print('an exam\'s paper:', ex)
        assert ex['sizes'] == [ex['n']] * 3 and ex['uniq'] == [ex['n']] * 3 and ex['inside'] and ex['differ'] and all(x >= 1 for x in ex['per']) and all(abs(x / ex['n'] - g / sum(ex['groups'])) < 0.2 for x, g in zip(ex['per'], ex['groups']))
        # a short one sat for real (four lines of it), with a slip in each of two: not passed at under B-
        pg.goto(URL + f"quizzes/w/{ex['op']}"); pg.wait_for_selector('.qzfinal'); pg.evaluate("setSetting('anim', false)")      # (no lead-in, and a card that shows at once)
        pg.evaluate(f"(() => {{ const f = Qz.find('{ex['key']}'); Qz.begin({{key: '{ex['key']}', s: 'w', ch: '{ex['op']}', kind: 'open', name: f.name, sub: f.sub, ids: Qz.draw('w', f.pool, f.it.n).slice(0, 4)}}); }})()"); pg.wait_for_function("S.qzs && S.drill && S.drill.qz")
        sit(pg, {0: (1, True), 1: (1, True), 2: (1, False)}); pg.wait_for_selector('#qzcard')
        e1 = pg.evaluate("({cls: document.getElementById('qzcard').className, pct: parseInt(document.getElementById('qzPct').textContent), verdict: document.getElementById('qzVerdict').innerText.replace(/\\s+/g, ' ').trim(), op: getComputedStyle(document.getElementById('qzStamp')).opacity})")
        print('an exam sat:', e1); assert 'still' in e1['cls'] and e1['op'] == '1' and e1['pct'] < 80 and 'not passed' in e1['verdict'].lower() and 'B−' in e1['verdict'], 'with animations off the card is whole at once'
        pg.wait_for_timeout(3600); assert pg.evaluate("Qz.cardOn"), 'and it waits to be closed'
        pg.click('#qzGo'); pg.wait_for_function("!document.getElementById('qzcard')")
        e2 = pg.evaluate(f"(() => {{ const t = document.querySelector('.qzq[data-qzkey=\"{ex['key']}\"]'); return {{g: t.querySelector('.qzg').className, label: t.querySelector('.qzg').getAttribute('aria-label'), stats: [...document.querySelectorAll('.qzband .qzstats')].map(e => e.innerText.replace(/\\n/g, ' '))[0]}}; }})()")
        print('  ', e2); assert 'seal' not in e2['g'] and 'not passed' in e2['label'] and 'exams passed' in e2['stats']
        pg.evaluate(f"(() => {{ const f = Qz.find('{ex['key']}'); Qz.begin({{key: '{ex['key']}', s: 'w', ch: '{ex['op']}', kind: 'open', name: f.name, sub: f.sub, ids: Qz.draw('w', f.pool, f.it.n).slice(0, 3)}}); }})()"); pg.wait_for_function("S.qzs && S.drill && S.drill.qz")
        xq = pg.evaluate("Level.of().xp"); sit(pg); pg.wait_for_selector('#qzcard'); v = pg.evaluate("document.getElementById('qzVerdict').innerText.replace(/\\s+/g, ' ').trim()"); assert v.lower().startswith('passed'), v
        pg.click('#qzGo'); pg.wait_for_function("!document.getElementById('qzcard')")
        e3 = pg.evaluate(f"({{g: document.querySelector('.qzq[data-qzkey=\"{ex['key']}\"] .qzg').className, badge: !!(Prog.d.badges || {{}}).qzx, xp: Level.of().xp}})"); print('  passed:', e3); assert 'seal' in e3['g'] and e3['badge'] and e3['xp'] >= xq + 20
        # the colour's page: the opening's pips and its final's mark
        pg.click('[data-qzup]'); pg.wait_for_selector('.qzgrid')
        sc = pg.evaluate(f"({{op: [...document.querySelectorAll('.qzop[data-qzop=\"{op}\"] .qzpips i')].map(e => e.className), ex: document.querySelector('.qzop[data-qzop=\"{ex['op']}\"] .qzg').className}})"); print('the colour\'s page after:', sc)
        assert sc['op'].count('tone-a') == 1 and sum(1 for x in sc['op'] if x) == 1 and 'seal' in sc['ex'], 'the quiz sat is a pip in its grade\'s colour, and the final passed has its seal'

        # ---- leaving: the bar, a tab, a reload. Nothing of the sitting is kept
        pg.goto(URL + f'quizzes/w/{op}'); pg.wait_for_selector('.qztiles'); k2 = big[1]; had = pg.evaluate(f"JSON.stringify(Prog.d.qz[{json.dumps(k2)}] || null)")
        pg.click(f'.qzq[data-qzkey="{k2}"]'); pg.wait_for_function("S.qzs && S.drill && S.drill.qz"); play_line(pg); pg.wait_for_function("S.qzs && S.qzs.k === 1 && !S.drill.qzEnd")
        pg.click('#qzLeave'); pg.wait_for_selector('.qztiles'); lv = pg.evaluate(f"({{path: location.pathname, on: !!S.qzs, drill: !!S.drillState, rec: JSON.stringify(Prog.d.qz[{json.dumps(k2)}] || null)}})"); print('left by the bar:', lv)
        assert lv['path'] == f'/quizzes/w/{op}' and not lv['on'] and not lv['drill'] and lv['rec'] == had
        pg.click(f'.qzq[data-qzkey="{k2}"]'); pg.wait_for_function("S.qzs && S.drill && S.drill.qz"); pg.click('.tabs [data-view=drill]'); pg.wait_for_timeout(400)
        tv = pg.evaluate("({on: !!S.qzs, train: !!document.querySelector('.trnpage, .today, #trUp') || S.view === 'drill', drill: !!S.drill, sel: document.querySelector('.tabs [aria-selected=true]').dataset.view})"); print('left by a tab:', tv); assert not tv['on'] and not tv['drill'] and tv['sel'] == 'drill'
        pg.goto(URL + f'quizzes/w/{op}'); pg.wait_for_selector('.qztiles'); pg.click(f'.qzq[data-qzkey="{k2}"]'); pg.wait_for_function("S.qzs && S.drill && S.drill.qz"); assert pg.evaluate("location.pathname").endswith('/play')
        pg.reload(); pg.wait_for_function("typeof go === 'function' && document.querySelector('.qztiles')"); assert pg.evaluate("[location.pathname, !!S.qzs]") == [f'/quizzes/w/{op}', False], 'a reload lands on the page the quiz was started from'
        pg.go_back(); pg.wait_for_timeout(300)

        # ---- two copies merged; the points and the badges are counted, never kept
        mg = pg.evaluate("""(() => { const a = {qz: {x: [80, 2, 100, 80], y: [60, 1, 50, 60]}}, b = {qz: {x: [90, 1, 200, 70], z: [100, 1, 10, 100]}}; qzMerge(a, b);
          return {m: a.qz, xp: qzXP({qz: {'q:w:a:1': [70, 1, 1, 70], 'q:w:a:2': [69, 1, 1, 69], 'o:w:a': [80, 1, 1, 80], 's:w': [79, 1, 1, 79]}}), known: KNOWN.has('qz'), XP: [XP.quiz, XP.exam]}; })()""")
        print('merged:', mg); assert mg['m'] == {'x': [90, 2, 200, 70], 'y': [60, 1, 50, 60], 'z': [100, 1, 10, 100]} and mg['xp'] == mg['XP'][0] + mg['XP'][1] and mg['known']

        # ---- Help
        pg.evaluate("Help.open()"); pg.wait_for_selector('#helpPanel'); hq = pg.evaluate("(t => ['What is a quiz?', 'How is a quiz marked?', 'What is a final exam?', 'What if I leave in the middle?'].filter(q => t.includes(q)))(document.getElementById('helpPanel').textContent)"); print('Help:', hq); assert len(hq) == 4
        pg.evaluate("Help.close()")
        c.close()

        # ---- less motion: nothing plays, and the card is whole at once
        c = b.new_context(viewport={'width': 1280, 'height': 800}, reduced_motion='reduce'); c.add_init_script(PATHS); pg = c.new_page(); hook(pg, 'still'); pg.goto(URL + 'quizzes'); pg.wait_for_selector('.qzduel')
        f0 = pg.evaluate("document.querySelector('.qzstage .qzfilm').innerHTML"); pg.wait_for_timeout(1700); assert pg.evaluate("document.querySelector('.qzstage .qzfilm').innerHTML") == f0 and pg.evaluate("!Qz.Live.t"), 'with less motion asked for the boards stand still'
        assert pg.evaluate("document.querySelector('.qzstage .qzfilm svg') !== null")
        x, y = side_xy(pg, 'b'); pg.mouse.click(x, y); pg.wait_for_selector('.qzgrid'); assert pg.evaluate("[location.pathname, SIDE]") == ['/quizzes/b', 'b']
        c.close()

        # ---- a phone
        for w, h in ((390, 844), (320, 568)):
            c = b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True, device_scale_factor=2); c.add_init_script(PATHS); pg = c.new_page(); hook(pg, f'phone{w}'); pg.goto(URL + 'home'); pg.wait_for_function("typeof go === 'function'")
            assert pg.evaluate("!document.querySelector('.tabs [data-view=quizzes]').classList.contains('pri')"); pg.tap('#moreBtn'); pg.wait_for_timeout(250); pg.tap('.tabs [data-view=quizzes]'); pg.wait_for_selector('.qzduel'); pg.wait_for_timeout(700)
            ph = pg.evaluate("""(() => { const d = document.querySelector('.qzduel').getBoundingClientRect(), at = (x, y) => (document.elementFromPoint(x, y).closest('.qzside') || {className: ''}).className, R = e => e.getBoundingClientRect();
              const tx = [...document.querySelectorAll('.qzsidetx > b')].map(R), st = [...document.querySelectorAll('.qzstage')].map(R), hit = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
              return {top: at(d.left + d.width / 2, d.top + d.height * .2), bottom: at(d.left + d.width / 2, d.top + d.height * .8), wide: pager().scrollWidth <= innerWidth + 1, more: document.getElementById('moreBtn').classList.contains('cur'), words: tx.every(r => r.left >= d.left && r.right <= d.right), stats: R(document.querySelector('.qzstats')).right <= innerWidth}; })()""")
            print(f'a phone, {w}:', ph); assert 'qzside w' in ph['top'] and 'qzside b' in ph['bottom'] and ph['wide'] and ph['more'] and ph['words'] and ph['stats'], (w, 'White over Black, nothing wider than the screen')
            if w == 390: pg.screenshot(path=str(out / 'quiz_phone_duel.png'))
            x, y = side_xy(pg, 'w'); pg.touchscreen.tap(x, y); pg.wait_for_selector('.qzgrid'); pg.wait_for_timeout(500)
            sm = pg.evaluate("({wide: pager().scrollWidth <= innerWidth + 1, small: [...document.querySelectorAll('.qzop, .qzq, .btn.up')].filter(e => e.getBoundingClientRect().height < 40).length, cols: new Set([...document.querySelectorAll('.qzop')].map(e => Math.round(e.getBoundingClientRect().left))).size})")
            assert sm['wide'] and not sm['small'] and sm['cols'] == 1, (w, sm)
            if w == 390: pg.screenshot(path=str(out / 'quiz_phone_side.png'))
            pg.tap('.qzop'); pg.wait_for_selector('.qztiles'); pg.wait_for_timeout(300)
            om = pg.evaluate("({wide: pager().scrollWidth <= innerWidth + 1, small: [...document.querySelectorAll('.qzq, .btn.up')].filter(e => e.getBoundingClientRect().height < 40 || e.getBoundingClientRect().right > innerWidth).length, key: document.querySelector('.qzvar .qzq').dataset.qzkey})"); assert om['wide'] and not om['small'], (w, om)
            if w == 390: pg.screenshot(path=str(out / 'quiz_phone_opening.png'))
            pg.evaluate("Qz.begin({key: %s, s: 'w', ch: S.qz.ch, kind: 'quiz', name: Qz.find(%s).name, sub: Qz.find(%s).sub, ids: Qz.find(%s).ids.slice(0, 3)})" % ((json.dumps(om['key']),) * 4)); pg.wait_for_function("S.qzs && S.drill && S.drill.qz"); pg.wait_for_timeout(500)
            pl = pg.evaluate("({inplay: document.documentElement.classList.contains('inplay'), hdr: getComputedStyle(document.querySelector('header.top')).display, bar: !!document.querySelector('.upbar #qzLeave'), wide: pager().scrollWidth <= innerWidth + 1, y: pageY()})"); assert pl['inplay'] and pl['hdr'] == 'none' and pl['bar'] and pl['wide'] and pl['y'] == 0, (w, pl)
            sit(pg, {1: (1, False)}, shot=(1, 'quiz_phone_play.png') if w == 390 else None); pg.wait_for_function("document.getElementById('qzcard') && document.getElementById('qzcard').classList.contains('graded')", timeout=8000)
            pg.evaluate("document.getElementById('qzPaper').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true}))"); pg.wait_for_timeout(1700)      # (the confetti of a top grade is gone by then)
            pc = pg.evaluate("""(() => { const R = e => e.getBoundingClientRect(), p = R(document.getElementById('qzPaper')), bs = [...document.querySelectorAll('.qzacts .btn')].map(R), st = R(document.getElementById('qzStamp'));
              return {paper: [Math.round(p.left), Math.round(p.right), Math.round(p.top), Math.round(p.bottom)], fits: p.left >= 0 && p.right <= innerWidth + 12 && p.top >= 0 && p.bottom <= innerHeight, btn: Math.min(...bs.map(r => r.height)), btnIn: bs.every(r => r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight), stamp: st.right <= innerWidth + 14 && st.width >= 90,
                wide: document.getElementById('qzcard').scrollWidth <= innerWidth + 1, letter: document.querySelector('#qzStamp text').textContent}; })()""")
            print('   the card:', pc); assert pc['fits'] and pc['btn'] >= 44 and pc['btnIn'] and pc['stamp'] and pc['wide'], (w, pc)
            if w == 390: pg.screenshot(path=str(out / 'quiz_phone_card.png'))
            pg.tap('#qzGo'); pg.wait_for_function("!document.getElementById('qzcard') && !document.querySelector('.qzfly')", timeout=4000)
            assert pg.evaluate("[location.pathname.split('/').length, !!document.querySelector('.qzq.fresh')]") == [4, True]
            c.close()

        # ---- a new visitor: the tab is there, and locked until there is a book
        b.close()
        b = launch(p, house=False); c = b.new_context(viewport={'width': 1280, 'height': 800}); c.add_init_script(PATHS); pg = c.new_page(); hook(pg, 'new'); pg.goto(URL + 'home'); pg.wait_for_function("typeof go === 'function'"); pg.wait_for_timeout(500)
        pg.click('.tabs [data-view=quizzes]'); pg.wait_for_timeout(400)
        nv = pg.evaluate("({lock: document.querySelector('.tabs [data-view=quizzes]').classList.contains('lock'), locked: !!document.querySelector('.plocked'), h: (document.querySelector('.plocked h3') || {}).textContent, duel: !!document.querySelector('.qzduel')})"); print('a new visitor:', nv); assert nv['lock'] and nv['locked'] and nv['h'] == 'Quizzes' and not nv['duel']
        c.close(); b.close()
finally:
    site.stop() if hasattr(site, 'stop') else None
real = [e for e in errors if 'supabase' not in e.lower() and 'fonts.g' not in e and 'Failed to load resource' not in e]
print('console errors:', real[:6]); assert not real, real[:6]
print('QUIZ OK')
