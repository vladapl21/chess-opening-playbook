"""The claude.ai copy on two devices: the page keeps its progress in the artifact's database (window.claude.use('db')).
A stand-in for that database is shared by two browser contexts, so this is two devices on one claude.ai account.
Everything a player sets or earns must arrive on the other device: the coach, the look, the streak, badges, lines,
worn coach items, the level; and a page that writes an older, smaller copy must not wipe what the other device added."""
import json, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from e2e_white import out

ROOT = Path(__file__).resolve().parents[1]
BODY = (ROOT / 'data' / 'build' / 'playbook.html').read_text()
# the skeleton claude.ai wraps the page in, with its small reset (hidden means hidden)
HEAD = ('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;box-sizing:border-box;'
        'padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;'
        'font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>\n')
page_file = Path(tempfile.mkdtemp()) / 'index.html'
page_file.write_text(HEAD + BODY + '\n</body></html>')
URL = page_file.as_uri()

DB = {}          # path -> JSON text: the artifact's database, shared by both devices
writes = []
# the platform's snapshots are frozen: the page must copy what it keeps
FAKE = """
(() => {
  const freeze = o => { if (o && typeof o === 'object'){ Object.freeze(o); for (const k in o) freeze(o[k]); } return o; };
  const snap = v => ({exists: v !== null, data: () => v === null ? undefined : freeze(JSON.parse(v))});
  window.claude = {use: async name => {
    if (name === 'user') return {id: async () => window.__viewer, isOwner: async () => window.__owner};
    if (name !== 'db') return null;
    return {doc: path => ({
      get: async () => snap(await window.__dbGet(path)),
      set: async data => { await window.__dbSet(path, JSON.stringify(data)); },
      onSnapshot: (next) => { let last; const tick = async () => { const v = await window.__dbGet(path); if (v !== last){ last = v; next(snap(v)); } };
        tick(); const h = setInterval(tick, 300); return () => clearInterval(h); }
    })};
  }};
})();
"""
errors = []


def device(b, name, viewer='viewer-1', owner=True):
    """A browser on the claude.ai copy: the artifact's owner by default, or someone it was shared with."""
    ctx = b.new_context(viewport={'width': 1280, 'height': 860})
    ctx.add_init_script(f"window.__viewer = {json.dumps(viewer)}; window.__owner = {'true' if owner else 'false'};")
    ctx.add_init_script("localStorage.setItem('playbook-tour', 'done')")   # the tour has its own suite
    ctx.expose_binding('__dbGet', lambda src, path: DB.get(path))
    ctx.expose_binding('__dbSet', lambda src, path, text: (DB.__setitem__(path, text), writes.append((name, path))))
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(900)
    return pg


def finish_line(pg, lid):
    pg.evaluate(f"useSide('w'); startDrillLine('{lid}', '', null, {{from0: true}})"); pg.wait_for_timeout(300)
    for _ in range(80):
        st = pg.evaluate('({s: S.drill.state, busy: S.drill.busy})')
        if st['s'] == 'done': return
        if st['busy']: pg.wait_for_timeout(120); continue
        u = pg.evaluate('N[LINES[S.drill.id].n[S.drill.i + 1]].u'); pg.evaluate(f"tryMove('{u[:2]}', '{u[2:4]}')"); pg.wait_for_timeout(650)
    raise AssertionError('line did not finish')


def stored():
    return json.loads(DB['data/users/viewer-1/italian-progress'])


with sync_playwright() as p:
    b = p.chromium.launch()
    a = device(b, 'A')
    assert a.evaluate('PERSONA') == 'house' and a.evaluate('!!Prog.ref'), 'the claude.ai copy talks to its database'

    # ---- device A: a coach, a board colour, one line played to its end
    a.evaluate("setSetting('who', 'rook'); setSetting('board', 'wood'); setSetting('nums', false); setSetting('animk', 'arcade'); setSetting('snd', false); setSetting('egl', 1)")
    finish_line(a, 'setup'); a.wait_for_timeout(600)
    d = stored(); print('stored after A:', {k: d.get(k) for k in ('prefs',)}, '| days', d.get('days'))
    assert d['prefs']['who'][0] == 'rook' and d['prefs']['board'][0] == 'wood' and d['lines']['setup']['seen'] == 1 and list(d['days'].values()) == [['setup']]

    # ---- device B opens: everything is there
    bp = device(b, 'B'); bp.wait_for_timeout(500)
    got = bp.evaluate("[SET.who, SET.board, document.documentElement.dataset.board, coachName(), Daily.count(), (Prog.rec('setup') || {}).seen, SET.nums, SET.animk, SET.snd, SET.egl]")
    print('device B on opening:', got); assert got == ['rook', 'wood', 'wood', 'Rocco', 1, 1, False, 'arcade', False, 1], (got, 'the endings level is a setting like the others')

    # ---- B, already open, keeps hearing A; a change on each side never undoes the other
    bp.evaluate("setSetting('theme', 'dark')"); bp.wait_for_timeout(900)
    assert a.evaluate("[SET.theme, SET.who]") == ['dark', 'rook'], a.evaluate("[SET.theme, SET.who, JSON.stringify(Prog.d.prefs)]")
    a.evaluate("setSetting('who', 'pawn')"); bp.evaluate("setSetting('board', 'plum')"); a.wait_for_timeout(1200)
    a.evaluate("Prog.save()"); bp.evaluate("Prog.save()"); a.wait_for_timeout(1200)
    for pg in (a, bp):
        assert pg.evaluate("[SET.who, SET.board, SET.theme]") == ['pawn', 'plum', 'dark'], pg.evaluate("[SET.who, SET.board, SET.theme]")
    print('both devices: coach Dot, plum board, dark theme')

    # ---- B's lines and badges reach A; a frozen snapshot is copied, so B's own records still update
    finish_line(bp, 'center'); bp.wait_for_timeout(900)
    assert bp.evaluate("Prog.rec('center').seen") == 1 and a.evaluate("Daily.count()") == 2 and a.evaluate("(Prog.rec('center') || {}).seen") == 1
    finish_line(bp, 'setup'); bp.wait_for_timeout(900)
    assert bp.evaluate("Prog.rec('setup').seen") == 2 and a.evaluate("Prog.rec('setup').seen") == 2, 'records merged in from the database stay writable'
    assert stored()['badges'].get('l1'), 'badges are stored'
    a.evaluate("Prog.d.shop = {own: {}, wear: {head: ['crown', Date.now()]}}; Prog.save()"); a.wait_for_timeout(1200)
    assert bp.evaluate("Prog.d.shop && Prog.d.shop.wear.head[0]") == 'crown'
    # ---- what is switched on (Your book) travels: an opening off on one device is off on the other; the newest word wins
    key = a.evaluate("Lines.tree('w').T[0].key"); n0 = a.evaluate("Lines.count('w')[1]"); nk = a.evaluate("Lines.linesOf(Lines.tree('w').T[0]).length")
    a.evaluate(f"Lines.set([[{key!r}, false]])"); a.wait_for_timeout(1200)
    assert stored()['on'][key][0] == 0 and bp.evaluate("(() => { render(); return Lines.count('w')[0]; })()") == n0 - nk, 'the opening is off on the other device'
    bp.evaluate(f"Prog.d.on[{key!r}] = [1, 5]; Prog.save()"); bp.wait_for_timeout(1200)
    assert stored()['on'][key][0] == 0, 'an older word does not undo a newer one'
    bp.evaluate(f"Lines.set([[{key!r}, true]])"); bp.wait_for_timeout(1200)
    assert a.evaluate("(() => { render(); return Lines.count('w')[0]; })()") == n0 and stored()['on'][key][0] == 1
    # ---- finishing the course is stamped once (the earliest stamp wins); deep dive parts travel like any unit
    bp.evaluate("const c = Prog.d.course || (Prog.d.course = {u: {}, seen: {}}); c.u = c.u || {}; c.grad = 1700000000000; c.u['x-w-italian-1'] = {o: Date.now(), cp: 4}; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("[Prog.d.course.grad, Prog.d.course.u['x-w-italian-1'].cp]") == [1700000000000, 4]
    a.evaluate("Prog.d.course.grad = 1800000000000; Prog.save()"); a.wait_for_timeout(1200)
    assert stored()['course']['grad'] == 1700000000000 and a.evaluate("Prog.d.course.grad") == 1700000000000 and bp.evaluate("Prog.d.course.grad") == 1700000000000
    # ---- a unit's step played clean from memory travels like the rest of the unit; the latest time stands
    bp.evaluate("upW('w-italian').d2 = 1790000000000; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("up('w-italian').d2") == 1790000000000
    a.evaluate("upW('w-italian').d2 = 1780000000000; Prog.save()"); a.wait_for_timeout(1200)
    assert stored()['course']['u']['w-italian']['d2'] == 1790000000000 and a.evaluate("up('w-italian').d2") == 1790000000000
    # ---- the level last celebrated: the highest wins
    bp.evaluate("Prog.d.lvl = 9; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate('Prog.d.lvl') == 9
    a.evaluate("Prog.d.lvl = 2; Prog.save()"); a.wait_for_timeout(1200)
    assert stored()['lvl'] == 9 and a.evaluate('Prog.d.lvl') == 9
    # ---- monthly recaps (made on the website, kept with the progress): each month's newest summary wins
    bp.evaluate("Prog.d.recap = {m: {'2026-10': {a: 'chess.com:aqua_alpaca', at: 5, fin: true, all: [40, 24, 15, 1]}}, chk: 5, seen: '2026-09'}; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("[Prog.d.recap.m['2026-10'].all[0], Prog.d.recap.seen]") == [40, '2026-09']
    a.evaluate("Prog.d.recap.m['2026-10'] = {a: 'chess.com:aqua_alpaca', at: 2, fin: true, all: [1, 0, 1, 0]}; Prog.d.recap.seen = '2026-10'; Prog.save()"); a.wait_for_timeout(1200)
    assert stored()['recap']['m']['2026-10']['all'][0] == 40 and stored()['recap']['seen'] == '2026-10' and bp.evaluate("Prog.d.recap.seen") == '2026-10'
    # ---- the dashboard's keys: the whole history read (the newest copy) and when each slot's system was switched (the latest)
    bp.evaluate("Prog.d.recap.full = {a: 'chess.com:aqua_alpaca', at: 20, v: 2}; Prog.d.sw = {whiteFrench: 100}; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("[Prog.d.recap.full.at, Prog.d.sw.whiteFrench]") == [20, 100]
    a.evaluate("Prog.d.recap.full = {a: 'chess.com:aqua_alpaca', at: 3, v: 2}; Prog.d.sw = {whiteFrench: 40, whiteCaro: 70}; Prog.save()"); a.wait_for_timeout(1200)
    assert stored()['recap']['full']['at'] == 20 and stored()['sw'] == {'whiteFrench': 100, 'whiteCaro': 70} and bp.evaluate("Prog.d.sw.whiteCaro") == 70
    # ---- the tour, taken on one device, is taken on both (the earliest time wins)
    bp.evaluate("Prog.d.tour = {done: 1750000000000}; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("Prog.d.tour && Prog.d.tour.done") == 1750000000000
    a.evaluate("Prog.d.tour = {done: 1760000000000}; Prog.save()"); a.wait_for_timeout(1200)
    assert stored()['tour']['done'] == 1750000000000 and a.evaluate("Prog.d.tour.done") == 1750000000000
    # ---- the last three games' reviews: per game, three kept, what each device worked out and drilled kept too
    bp.evaluate("Prog.d.rg = {g: [{id: 'g1', t: 1700000001000, added: 1700000001000, src: 'acct', me: 'w', opp: 'one', oe: 900, r: 0, url: '', u: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'f3e5'], at: 6, by: 'me', w: 0}, {id: 'g2', t: 1700000002000, added: 1700000002000, src: 'acct', me: 'w', opp: 'two', oe: 900, r: 0, url: '', u: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'f3e5'], at: 6, by: 'me', w: 0}], chk: 5}; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("Review.list().map(R => R.opp)") == ['two', 'one']
    a.evaluate("Review.get('g1').mk = 0; Review.get('g2').d = {o: [1, 1, 9]}; Prog.d.rg.g.push({id: 'g3', t: 1700000003000, added: 1700000003000, src: 'acct', me: 'w', opp: 'three', oe: 900, r: 0, url: '', u: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'f3e5'], at: 6, by: 'me', w: 0}, {id: 'g4', t: 1700000004000, added: 1700000004000, src: 'acct', me: 'w', opp: 'four', oe: 900, r: 0, url: '', u: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'f3e5'], at: 6, by: 'me', w: 0}); Prog.save()"); a.wait_for_timeout(1200)
    got = bp.evaluate("Review.list().map(R => [R.opp, R.mk, R.d ? R.d.o : null])"); print('reviews on the other device:', got)
    assert got == [['four', None, None], ['three', None, None], ['two', None, [1, 1, 9]]] and len(stored()['rg']['g']) == 3, got
    # ---- the endings: each position's runs, clean runs and best stars, and each unit's steps, merged from both devices
    bp.evaluate("Prog.d.end = {p: {'r-1': [2, 1, 1700000001000, 2]}, u: {'eg-r': {l: 1700000000500, a: {'eg-r-a1': 1700000000600}}}, n: [2, 1]}; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("Prog.d.end.p['r-1']") == [2, 1, 1700000001000, 2]
    a.evaluate("Prog.d.end.p['r-1'] = [3, 1, 1700000002000, 3]; Prog.d.end.p['q-1'] = [1, 1, 1700000002500, 3]; Prog.d.end.u['eg-r'].q = [4, 5, 1700000003000]; Prog.save()"); a.wait_for_timeout(1200)
    got = bp.evaluate("[Prog.d.end.p['r-1'], Prog.d.end.p['q-1'], Prog.d.end.u['eg-r'].q, Prog.d.end.u['eg-r'].a['eg-r-a1']]"); print('endings on the other device:', got)
    assert got == [[3, 1, 1700000002000, 3], [1, 1, 1700000002500, 3], [4, 5, 1700000003000], 1700000000600] and stored()['end']['p']['q-1'][1] == 1, got
    # what the last runs were worth for the ratings: a position's from the copy played last, a line's with its record
    # (the newer one, whole); the ratings by time control a month at a time, the copy that holds more of its games
    bp.evaluate("Prog.d.end.p['r-1'] = [4, 1, 1700000004000, 3, [100, 60, 40]]; Prog.record(DRILLABLE[5], false, null, {g: .52}); Prog.d.recap.rh = {a: 'chess.com:aqua_alpaca', at: 30, full: 0, m: {'2026-10': {bullet: [1040, 1060, 12], blitz: [1180, 1190, 30]}, '2026-09': {blitz: [1150, 1160, 9]}}}; Prog.save()"); bp.wait_for_timeout(1200)
    got = a.evaluate("[Prog.d.end.p['r-1'], Prog.d.lines[DRILLABLE[5]].g, Prog.d.recap.rh.m['2026-10'].bullet]"); assert got == [[4, 1, 1700000004000, 3, [100, 60, 40]], [52], [1040, 1060, 12]], got
    a.evaluate("(() => { const id = DRILLABLE[5]; Prog.d.lines[id].due = Date.now() - 1; Prog.record(id, true, null, {g: 1, game: true}); Prog.d.end.p['r-1'] = [4, 1, 1700000003000, 3, [0]]; Prog.d.recap.rh = {a: 'chess.com:aqua_alpaca', at: 40, full: 77, m: {'2026-10': {blitz: [1170, 1175, 20]}, '2026-09': {blitz: [1155, 1165, 14], rapid: [1300, 1310, 3]}, '2026-08': {rapid: [1290, 1295, 5]}}}; Prog.save(); })()"); a.wait_for_timeout(1200)
    got = bp.evaluate("(() => { const h = Prog.d.recap.rh; return [Prog.d.end.p['r-1'][4], Prog.d.lines[DRILLABLE[5]].g, h.m['2026-10'], h.m['2026-09'], h.m['2026-08'], h.full]; })()"); print('graded runs and the ratings by time control on the other device:', got)
    assert got == [[100, 60, 40], [52, 1100], {'bullet': [1040, 1060, 12], 'blitz': [1180, 1190, 30]}, {'blitz': [1155, 1165, 14], 'rapid': [1300, 1310, 3]}, {'rapid': [1290, 1295, 5]}, 77], got
    assert stored()['recap']['rh']['m']['2026-10']['bullet'] == [1040, 1060, 12] and stored()['end']['p']['r-1'][4] == [100, 60, 40]
    # ---- the ratings' snapshot of each day (the newer copy of a day) and the points for the last games' moves drilled (the higher)
    bp.evaluate("Prog.d.rt = {o: {'2026-12-01': [1100, 1700000001000]}, e: {}}; Prog.d.rvx = [3, 2]; Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("[Prog.d.rt.o['2026-12-01'], Prog.d.rvx]") == [[1100, 1700000001000], [3, 2]]
    a.evaluate("Prog.d.rt.o['2026-12-01'] = [1180, 1700000002000]; Prog.d.rvx = [2, 2]; Prog.save()"); a.wait_for_timeout(1200)
    got = bp.evaluate("[Prog.d.rt.o['2026-12-01'], Prog.d.rvx]"); print('ratings and review points on the other device:', got)
    assert got == [[1180, 1700000002000], [3, 2]] and stored()['rvx'] == [3, 2], got
    # ---- a Train session left half-way waits on the other device too; finished, it goes from both
    a.evaluate("(() => { (Prog.d.trs = Prog.d.trs || {})['w:twodev'] = {s: SIDE, path: '', ids: [DRILLABLE[0], DRILLABLE[1]], k: 1, res: {}, out: [true], back: {}, from: 'home', title: 'Two devices', t0: Date.now(), t: Date.now(), done: 0}; Prog.save(); })()"); a.wait_for_timeout(1200)
    got = bp.evaluate("(() => { const e = (Prog.d.trs || {})['w:twodev']; return e ? [e.title, e.k, !!e.done] : null; })()"); print('a session left half-way, on the other device:', got)
    assert got == ['Two devices', 1, False] and stored()['trs']['w:twodev']['k'] == 1, got
    bp.evaluate("Prog.d.trs['w:twodev'].done = Date.now(); Prog.d.trs['w:twodev'].t = Date.now(); Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("!!(Prog.d.trs['w:twodev'] || {}).done"), 'finished on one device: finished on the other'
    # ---- the mini games' record (app/mini.js): a best made on one device is the best on the other, and a lower one there
    # never takes it back; the squares missed add up as the higher count of each
    a.evaluate("(() => { const R = Mini.st('colours'); R.n = 3; R.ok = 2; R.best = 21; R.row = 12; R.at = 1700000005000; R.r = Array(64).fill(0); R.w = Array(64).fill(0); R.r[5] = 4; R.w[9] = 2; Prog.save(); })()"); a.wait_for_timeout(1200)
    got = bp.evaluate("(() => { const R = Mini.rd('colours'); return [R.n, R.ok, R.best, R.row, R.r[5], R.w[9], mgXP(Prog.d)]; })()"); print('a mini game\'s record on the other device:', got)
    assert got == [3, 2, 21, 12, 4, 2, 2 * bp.evaluate('XP.mini')] and stored()['mg']['colours']['best'] == 21, got
    bp.evaluate("(() => { const R = Mini.st('colours'); R.n = 4; R.best = 14; R.w[9] = 1; R.w[10] = 3; Prog.save(); })()"); bp.wait_for_timeout(1200)
    got = a.evaluate("(() => { const R = Mini.rd('colours'); return [R.n, R.best, R.w[9], R.w[10]]; })()")
    assert got == [4, 21, 2, 3], ('the higher count of each stands', got)
    # the other two games keep theirs the same way (Follow the piece counts its four pieces), and Play as, Colour flash and
    # Miss effects are settings
    a.evaluate("(() => { const F = Mini.st('find'); F.n = 2; F.ok = 1; F.best = 13; F.row = 7; F.at = 1700000006000; F.r = Array(64).fill(0); F.w = Array(64).fill(0); F.w[63] = 2; const P = Mini.st('follow'); P.n = 5; P.ok = 3; P.best = 17; P.row = 9; P.at = 1700000007000; P.r = [6, 4, 2, 5]; P.w = [1, 0, 3, 0]; Prog.save(); setSetting('mv', 'b'); setSetting('mf', true); setSetting('mx', false); setSetting('hv', false); })()"); a.wait_for_timeout(1200)
    got = bp.evaluate("(() => { const F = Mini.rd('find'), P = Mini.rd('follow'); return [F.best, F.w[63], P.best, P.r, P.w, SET.mv, Mini.view(), mgXP(Prog.d), SET.mf, SET.mx, Mini.calm(), SET.hv]; })()"); print('the other mini games and their settings on the other device:', got)
    assert got == [13, 2, 17, [6, 4, 2, 5], [1, 0, 3, 0], 'b', 'b', 6 * bp.evaluate('XP.mini'), True, False, True, False], ('the records, Play as, Colour flash on, Miss effects off and Vibration off', got)
    bp.evaluate("(() => { const P = Mini.st('follow'); P.best = 12; P.w[2] = 1; P.w[3] = 2; Prog.save(); setSetting('mv', 'x'); setSetting('mf', false); })()"); bp.wait_for_timeout(1200)
    got = a.evaluate("(() => { const P = Mini.rd('follow'); return [P.best, P.w, SET.mv, SET.mf, SET.mx, SET.hv]; })()")
    assert got == [17, [1, 0, 3, 2], 'x', False, False, False] and stored()['mg']['follow']['best'] == 17, ('the higher count of each piece, the newer setting', got)
    # ---- Follow the piece's piece with a record of its own, Practice, and the board's trainer (app/squares.js): the piece
    # and Practice are settings; a step of the trainer passed on one device is passed on both, and its squares' levels
    # are the copy's that was played last, lower or not
    a.evaluate("(() => { setSetting('fp', 'n'); setSetting('mp', 'find,follow'); const K = Mini.st('follow'); K.n = 2; K.ok = 1; K.best = 13; K.row = 6; K.at = 1700000008000; K.r = [7, 5]; K.w = [1, 2]; const R = Squares.recW(); R.s = {files: 1, ranks: 1}; R.ok = 2; R.nm = Array(64).fill(2); R.cl = Array(64).fill(0); R.cl[3] = 3; R.at = Date.now() - 5000; Prog.save(); })()"); a.wait_for_timeout(1200)
    got = bp.evaluate("(() => { const K = Mini.rd('follow'); return [SET.fp, Mini.key('follow'), K.best, K.r, Prog.d.mg.follow.best, SET.mp, Mini.prac('find'), Mini.prac('colours'), Mini.prac('follow'), Object.keys(Squares.rec().s).sort().join(), Squares.rec().nm[0], Squares.solid('cl'), Squares.rec().ok]; })()"); print('the piece, Practice and the trainer on the other device:', got)
    assert got == ['n', 'follow-n', 13, [7, 5], 17, 'find,follow', True, False, True, 'files,ranks', 2, 1, 2], got
    bp.evaluate("(() => { setSetting('fp', 'a'); setSetting('mp', ''); const R = Squares.recW(); R.s.centre = 1; R.ok = 3; R.nm = Array(64).fill(1); R.at = Date.now(); Prog.save(); })()"); bp.wait_for_timeout(1200)
    got = a.evaluate("[SET.fp, Mini.rd('follow').best, SET.mp, Object.keys(Squares.rec().s).sort().join(), Squares.rec().ok, Squares.rec().nm[0], Squares.solid('cl'), Prog.d.mg['follow-n'].best]")
    assert got == ['a', 17, '', 'centre,files,ranks', 3, 1, 1, 13], ('the newer settings; a step passed on either device; the levels of the copy played last', got)
    # ---- the quizzes' marks: the better mark of the two copies, the higher count of sittings, the newer sitting
    a.evaluate("Prog.d.qz = {'q:w:x:1': [80, 2, 1700000009000, 80], 'o:w:x': [85, 1, 1700000009000, 85]}; Prog.save()"); a.wait_for_timeout(1200)
    got = bp.evaluate("[Prog.d.qz['q:w:x:1'], Prog.d.qz['o:w:x'], qzXP(Prog.d)]"); print('quiz marks on the other device:', got); assert got == [[80, 2, 1700000009000, 80], [85, 1, 1700000009000, 85], 26], got
    bp.evaluate("Prog.d.qz['q:w:x:1'] = [92, 1, 1700000010000, 92]; Prog.d.qz['q:w:y:1'] = [60, 1, 1700000010000, 60]; Prog.save()"); bp.wait_for_timeout(1200)
    got = a.evaluate("[Prog.d.qz['q:w:x:1'], Prog.d.qz['q:w:y:1'], Object.keys(Prog.d.qz).length]"); assert got == [[92, 2, 1700000010000, 92], [60, 1, 1700000010000, 60], 3] and stored()['qz']['q:w:x:1'][0] == 92, ('the better mark, the higher count, the newer sitting', got)
    # ---- the ideas found and Train's own records: found on either copy is found (the earlier time), the higher of each record
    a.evaluate("Prog.d.tg = {c: 14, n: 3, p: 1, at: 1700000012000}; Prog.save()"); a.wait_for_timeout(1200)
    got = bp.evaluate("[Prog.d.tg, tgXP(Prog.d)]"); print('Train records on the other device:', got); assert got == [{'c': 14, 'n': 3, 'p': 1, 'at': 1700000012000}, 10], got
    bp.evaluate("Prog.d.tg = {c: 9, n: 5, p: 2, at: 1700000013000}; Prog.save()"); bp.wait_for_timeout(1200)
    got = a.evaluate("Prog.d.tg"); assert got == {'c': 14, 'n': 5, 'p': 2, 'at': 1700000013000} and stored()['tg']['c'] == 14, ('the higher of each record', got)
    # the tactics found (app/tactics.js): a position as the copy played last, the bests as the higher
    a.evaluate("Prog.d.tac = {p: {t1: [1, 1, 1700000020000, 1, 1700090000000], t2: [1, 0, 1700000020500, 0, 1700000020500]}, bz: [7, 1, 1700000021000]}; Prog.save()"); a.wait_for_timeout(1200)
    got = bp.evaluate("[Prog.d.tac.p.t1, Prog.d.tac.bz, tacXP(Prog.d), XP.pos]"); print('tactics on the other device:', got); assert got[0] == [1, 1, 1700000020000, 1, 1700090000000] and got[1] == [7, 1, 1700000021000] and got[2] == got[3], got
    bp.evaluate("Prog.d.tac.p.t2 = [2, 1, 1700000030000, 1, 1700090000000]; Prog.d.tac.bz = [4, 3, 1700000031000]; Prog.d.tac.dw = [6, 1, 1700000032000]; Prog.save()"); bp.wait_for_timeout(1200)
    got = a.evaluate("[Prog.d.tac.p.t2, Prog.d.tac.bz, Prog.d.tac.dw]"); assert got == [[2, 1, 1700000030000, 1, 1700090000000], [7, 3, 1700000031000], [6, 1, 1700000032000]] and stored()['tac']['bz'][0] == 7, ('a position as played last, the bests the higher', got)
    # ---- the Sandbox's run of clean games: the newest copy stands on both devices, and the best run is the higher
    bp.evaluate("Prog.d.sb = Object.assign({games: 0, clean: 0, slips: 0, seen: {}}, Prog.d.sb, {run: [4, 1700000004000], best: 4}); Prog.save()"); bp.wait_for_timeout(1200)
    assert a.evaluate("[Prog.d.sb.run, Prog.d.sb.best]") == [[4, 1700000004000], 4]
    a.evaluate("Prog.d.sb.run = [0, 1700000005000]; Prog.d.sb.best = 6; Prog.save()"); a.wait_for_timeout(1200)
    got = bp.evaluate("[Prog.d.sb.run, Prog.d.sb.best]"); print('the Sandbox run on the other device:', got); assert got == [[0, 1700000005000], 6], got

    # ---- the artifact's owner has a switch nobody else has: it works on a copy that is never written to the database,
    # while what other devices write keeps arriving underneath and is there when the switch goes off
    a.wait_for_function('Owner.can === true', timeout=5000)
    n0 = len([w for w in writes if w[0] == 'A']); before = DB['data/users/viewer-1/italian-progress']
    a.click('h1'); a.keyboard.type('admin'); a.wait_for_timeout(300)
    assert a.evaluate('Owner.on') and a.locator('#opill').is_visible()
    a.evaluate("OwnerUI.act('badges'); OwnerUI.act('course'); Prog.record('grab', true)"); a.wait_for_timeout(1200)
    assert len([w for w in writes if w[0] == 'A']) == n0 and DB['data/users/viewer-1/italian-progress'] == before, 'admin mode writes nothing'
    assert not bp.evaluate("Prog.rec('grab')") and bp.evaluate("Object.keys(Prog.d.badges).length") < a.evaluate("Object.keys(Prog.d.badges).length")
    bp.evaluate("Prog.record('moller-bf6', true)"); bp.wait_for_timeout(1200)
    assert not a.evaluate("Prog.rec('moller-bf6')"), 'the copy is not touched by the other device'
    a.click('h1'); a.keyboard.type('admin'); a.wait_for_timeout(600)
    assert not a.evaluate('Owner.on') and a.evaluate("(Prog.rec('moller-bf6') || {}).seen") == 1 and not a.evaluate("Prog.rec('grab')") and a.locator('#opill').count() == 0
    # someone the copy was shared with: no switch, no sign of one
    c = device(b, 'C', viewer='viewer-2', owner=False); c.wait_for_timeout(600)
    c.click('h1'); c.keyboard.type('admin'); c.wait_for_timeout(300); c.click('#setBtn'); c.wait_for_timeout(200)
    assert not c.evaluate('Owner.can || Owner.on') and c.locator('[data-own], #opill').count() == 0 and 'admin' not in c.inner_text('body').lower()
    c.context.close()

    # ---- a page from an older version writes a smaller copy: the next save on either device puts everything back
    d = stored(); old = {k: v for k, v in d.items() if k not in ('days', 'prefs', 'set', 'badges', 'shop', 'lvl', 'recap', 'tour', 'rg', 'end')}; old['someday'] = {'x': 1}
    DB['data/users/viewer-1/italian-progress'] = json.dumps(old); a.wait_for_timeout(700)
    a.evaluate("Prog.save()"); a.wait_for_timeout(900)
    d = stored(); print('after a smaller copy and one save:', sorted(d.keys()))
    assert all(k in d for k in ('days', 'prefs', 'badges', 'shop', 'lvl', 'recap', 'tour', 'rg', 'end', 'someday')) and d['prefs']['who'][0] == 'pawn'
    assert a.evaluate("Prog.d.someday && Prog.d.someday.x") == 1, 'a field this version does not know is kept'

    # ---- the explore screen is not disturbed by another device: no re-render while a line is being played
    a.evaluate("useSide('w'); startDrillLine('grab', '', null, {from0: true})"); a.wait_for_timeout(300)
    i0 = a.evaluate('S.drill.i'); bp.evaluate("setSetting('size', 'l')"); a.wait_for_timeout(900)
    assert a.evaluate('S.drill.state') == 'play' and a.evaluate('S.drill.i') == i0 and a.evaluate('SET.size') == 'l'
    a.screenshot(path=out + 'sync_artifact.png')
    b.close()

print('ERRORS:', errors); assert not errors
print('writes:', len(writes))
print('artifact sync checks passed')
