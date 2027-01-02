"""End-to-end checks for accounts and synced progress on the site build.

The page is served from https://app.test/ with a fake Supabase (tests/fake_supabase.js) whose server lives in this
script, so two browser contexts act like two devices sharing one account."""
import json, secrets, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline'))
from assemble import site_html, SUPABASE_JS  # noqa: E402
from e2e_white import launch, out  # noqa: E402
from serve import STATIC  # noqa: E402

APP = 'https://app.test/'
SITE = {'supabaseUrl': 'https://app.test/sb', 'supabaseKey': 'sb_publishable_test', 'home': APP}
BODY = (ROOT / 'data' / 'build' / 'playbook.html').read_text()
PAGE, PLAIN = site_html(BODY, SITE), site_html(BODY, None)
FAKE_JS = (ROOT / 'tests' / 'fake_supabase.js').read_text()
errors = []


class Server:
    """Just enough of Supabase: users, sessions, email links, and one progress row per user behind row-level security."""
    def __init__(self):
        self.users, self.tokens, self.codes, self.rows, self.board = {}, {}, {}, {}, {}
        self.confirm = False; self.down = False; self.mail = []

    def session(self, u):
        t = secrets.token_hex(8); self.tokens[t] = u['id']
        return {'access_token': t, 'user': self.public(u)}

    def public(self, u):
        return {'id': u['id'], 'email': u['email'], 'user_metadata': u.get('meta', {}), 'app_metadata': u.get('app', {})}

    def handle(self, path, b):
        uid = self.tokens.get(b.get('token'))
        if path == 'signup':
            if b['email'] in self.users: return {'error': {'message': 'User already registered'}}
            u = self.users[b['email']] = {'id': 'u-' + secrets.token_hex(4), 'email': b['email'], 'password': b['password'], 'confirmed': not self.confirm, 'meta': b.get('data') or {}}
            if self.confirm:
                c = secrets.token_hex(6); self.codes[c] = u['email']; self.mail.append(('confirm', u['email'], c))
                return {'user': {'id': u['id'], 'email': u['email']}, 'session': None}
            return {'user': {'id': u['id'], 'email': u['email']}, 'session': self.session(u)}
        if path == 'signin':
            u = self.users.get(b['email'])
            if not u or u['password'] != b['password']: return {'error': {'message': 'Invalid login credentials'}}
            if not u['confirmed']: return {'error': {'message': 'Email not confirmed'}}
            return {'session': self.session(u)}
        if path == 'exchange':
            email = self.codes.pop(b['code'], None)
            if not email: return {'error': {'message': 'invalid flow state'}}
            u = self.users[email]; u['confirmed'] = True
            return {'session': self.session(u)}
        if path == 'reset':
            if b['email'] in self.users: c = secrets.token_hex(6); self.codes[c] = b['email']; self.mail.append(('reset', b['email'], c))
            return {}
        if path == 'update':
            if not uid: return {'error': {'message': 'Auth session missing!'}}
            next(u for u in self.users.values() if u['id'] == uid)['password'] = b['password']
            return {}
        if path == 'user':
            if not uid: return {'error': {'message': 'Auth session missing!'}}
            return {'user': self.public(next(u for u in self.users.values() if u['id'] == uid))}
        if self.down: return {'error': {'message': 'Failed to fetch'}}
        if path == 'select':
            if not uid or b['filters'].get('user_id') != uid: return {'row': None}
            row = self.rows.get(uid)
            return {'row': {'data': row['data']} if row else None}
        if b.get('table') == 'leaderboard':      # (supabase/leaderboard.sql) every signed-in player reads it, each writes their own row
            if not uid: return {'error': {'message': 'permission denied for table leaderboard'}}
            if path == 'list':
                col, asc = (b.get('order') or ['opening', False])
                rows = sorted(self.board.values(), key=lambda r: r.get(col, 0), reverse=not asc)
                return {'rows': rows[:b.get('limit') or 100]}
            if path == 'upsert':
                if b['row'].get('user_id') != uid: return {'error': {'message': 'new row violates row-level security policy for table "leaderboard"'}}
                self.board[uid] = dict(b['row']); return {}
            if path == 'delete':
                if b['filters'].get('user_id') == uid: self.board.pop(uid, None)
                return {}
        if path == 'upsert':
            if not uid or b['row'].get('user_id') != uid: return {'error': {'message': 'new row violates row-level security policy for table "progress"'}}
            self.rows[uid] = b['row']
            return {}
        return {'error': {'message': 'unknown call ' + path}}


S = Server()


def wire(ctx, page=PAGE):
    def app(route):
        url = route.request.url
        if '/sb/__fake/' in url:
            route.fulfill(status=200, content_type='application/json', body=json.dumps(S.handle(url.rsplit('/', 1)[1], json.loads(route.request.post_data or '{}'))))
        elif url.rsplit('/', 1)[1].split('?')[0] in STATIC:
            route.fulfill(path=str(ROOT / 'docs' / url.rsplit('/', 1)[1].split('?')[0]))
        else:
            route.fulfill(status=200, content_type='text/html', body=page)
    ctx.route('https://app.test/**', app)
    ctx.route(SUPABASE_JS, lambda r: r.fulfill(status=200, content_type='application/javascript', body=FAKE_JS))
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.abort())


def hook(pg, name):
    pg.on('pageerror', lambda e: errors.append(f'{name} pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'{name} console: {m.text}') if m.type == 'error' and 'ERR_' not in m.text and 'net::' not in m.text else None)


def sheet(pg, mode, email=None, password=None):
    """Fill and submit the account sheet in the given mode."""
    if pg.locator('#acctSheet').is_hidden(): pg.click('#acctBtn'); pg.wait_for_timeout(150)
    if mode == 'forgot' and pg.evaluate('Acct.mode') == 'signup': pg.click('#acctPanel [data-mode="signin"]'); pg.wait_for_timeout(100)
    if mode != pg.evaluate('Acct.mode'): pg.click(f'#acctPanel [data-mode="{mode}"]'); pg.wait_for_timeout(100)
    if email is not None: pg.fill('#acctPanel input[name=email]', email)
    if password is not None: pg.fill('#acctPanel input[name=password]', password)
    pg.click('#acctPanel button[type=submit]'); pg.wait_for_timeout(500)


def synced(pg):
    for _ in range(60):
        try:
            if pg.evaluate("!!Cloud.user && Cloud.state === 'ok' && !Cloud.writing && !Cloud.pulling"): return True
        except Exception as e:                      # the page is loading again (a new account opens on its own playbook)
            if 'navigation' not in str(e) and 'context' not in str(e) and 'is not defined' not in str(e): raise
        pg.wait_for_timeout(150)
    return False



def watch_step(pg, uid, k):
    """Watch a step of a unit (the arrow's moves, played for the player) to its end."""
    pg.evaluate(f"startWalk(UNIT['{uid}'], {k}, 'watch')"); pg.wait_for_timeout(400)
    for _ in range(80):
        d = pg.evaluate("({state: S.drill.state, busy: S.drill.busy, hint: S.drill.hint})")
        if d['state'] == 'done': return
        if d['busy'] or not d['hint']: pg.wait_for_timeout(150); continue
        pg.evaluate(f"tryMove('{d['hint'][:2]}', '{d['hint'][2:4]}')"); pg.wait_for_timeout(250)
    raise AssertionError('the step did not end')

with sync_playwright() as p:
    b = launch(p)
    A = b.new_context(viewport={'width': 1280, 'height': 860}); wire(A)
    a = A.new_page(); hook(a, 'A')
    a.goto(APP + '#course'); a.wait_for_timeout(900)
    assert a.locator('#acctBtn').is_visible() and a.inner_text('#acctBtn') == 'Sign in'
    assert a.locator('#nudge').is_visible(), 'nudge'

    # ---- progress made before there is an account comes along into the new account
    watch_step(a, 'w-italian', 0)
    assert a.evaluate("!!up('w-italian').w0")
    a.click('.tabs button[data-view="course"]'); a.wait_for_timeout(300)
    assert a.locator('#nudge [data-nudge="signin"]').is_visible(), 'a new device can also sign in from the banner'
    a.click('#nudge [data-nudge="signup"]'); a.wait_for_timeout(200)
    assert a.evaluate('Acct.mode') == 'signup'
    a.screenshot(path=out + 'acct_signup.png')
    sheet(a, 'signup', 'vlad@example.com', 'short')
    assert a.evaluate('Acct.mode') == 'signup', 'browser should refuse a short password'
    sheet(a, 'signup', 'vlad@example.com', 'correct horse')
    assert synced(a), a.evaluate('[Cloud.state, Cloud.err]')
    uid = a.evaluate('Cloud.user.id'); row = S.rows[uid]['data']
    print('signed up:', uid, '| button:', a.inner_text('#acctBtn').replace('\n', ' '), '| toast:', a.inner_text('#toast'))
    assert row['course']['u']['w-italian']['w0'] and row['owner'] == uid
    assert a.locator('#nudge').is_hidden()

    # ---- a second device signs in and gets it; its own progress flows back
    B = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); wire(B)
    bp = B.new_page(); hook(bp, 'B')
    bp.goto(APP); bp.wait_for_timeout(900)
    assert not bp.evaluate("!!up('w-italian').w0")
    assert bp.evaluate('document.documentElement.scrollWidth') <= 390
    bp.screenshot(path=out + 'acct_phone_nudge_new.png')
    # the sign-in sheet on a phone: everything in it that is tapped is big enough for a thumb, fields at 16px
    bp.evaluate("Acct.open('signin')"); bp.wait_for_timeout(400)
    small = bp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), P = document.getElementById('acctPanel');
      return {small: [...P.querySelectorAll('button, a[href], input')].filter(e => R(e).width > 0 && (R(e).height < 39.5 || R(e).width < 40)).map(e => (e.textContent || e.type).trim().slice(0, 20) + ' ' + Math.round(R(e).width) + 'x' + Math.round(R(e).height)),
        tiny: [...P.querySelectorAll('input')].filter(e => parseFloat(getComputedStyle(e).fontSize) < 16).length, n: P.querySelectorAll('button, input').length, wide: document.documentElement.scrollWidth}; })()""")
    assert not small['small'] and not small['tiny'] and small['n'] >= 5 and small['wide'] <= 390, small
    bp.screenshot(path=out + 'acct_phone_signin.png'); bp.evaluate('Acct.close()')
    sheet(bp, 'signin', 'vlad@example.com', 'wrong password')
    print('wrong password ->', bp.inner_text('#acctPanel .formmsg'))
    assert 'Invalid login' in bp.inner_text('#acctPanel .formmsg')
    sheet(bp, 'signin', 'vlad@example.com', 'correct horse')
    assert synced(bp) and bp.evaluate("!!up('w-italian').w0"), 'pulled progress on device B'
    bp.evaluate("markSeen('center')"); bp.wait_for_timeout(1800)
    assert S.rows[uid]['data']['course']['seen'].get('center'), 'device B pushed'
    bp.evaluate("upW('w-italian').d1 = 1790000000000; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(800)
    assert a.evaluate("lessonSeen('w', 'center')"), 'device A picked up device B progress on return'
    assert a.evaluate("up('w-italian').d1") == 1790000000000, 'a step played from memory on B reaches A'
    a.evaluate("upW('w-italian').d1 = 1780000000000; Prog.save()"); a.wait_for_timeout(1800)
    assert S.rows[uid]['data']['course']['u']['w-italian']['d1'] == 1790000000000, 'the latest time stands'
    bp.click('#acctBtn'); bp.wait_for_timeout(200)
    bp.screenshot(path=out + 'acct_phone_account.png')
    assert bp.locator('#acctPanel .bdg').count() > 10 and bp.locator('#acctPanel [data-mail]').count() == 1, 'the profile: badges and the reminder switch'
    assert bp.evaluate('document.getElementById("acctPanel").scrollWidth <= document.getElementById("acctPanel").clientWidth + 1')
    # a signed-in phone: the account's picture stands in for the gear (three things in the corner, not four), sits in
    # the middle of its round target, and its sheet has Settings; a wide screen keeps the gear and has no such button
    hd = bp.evaluate("""(() => { const R = e => e.getBoundingClientRect(), a = document.getElementById('acctBtn'), v = a.querySelector('.av'), g = document.getElementById('setBtn');
      return {gear: getComputedStyle(g).display, off: [Math.round((R(v).left + R(v).right - R(a).left - R(a).right) * 5) / 10, Math.round((R(v).top + R(v).bottom - R(a).top - R(a).bottom) * 5) / 10], box: [Math.round(R(a).width), Math.round(R(a).height)],
        set: !!document.querySelector('#acctPanel [data-acctset]') && R(document.querySelector('#acctPanel [data-acctset]')).height}; })()""")
    print('the corner on a signed-in phone:', hd)
    assert hd['gear'] == 'none' and hd['off'] == [0, 0] and hd['box'][0] == hd['box'][1] >= 40 and hd['set'] >= 40, hd
    bp.click('#acctPanel [data-acctset]'); bp.wait_for_timeout(300)
    assert bp.locator('#acctSheet').is_hidden() and bp.locator('#setSheet').is_visible() and bp.locator('#setPanel .setrow').count() > 3, 'Settings opens from the account sheet'
    bp.evaluate('Settings.close()'); bp.wait_for_timeout(150)
    a.click('#acctBtn'); a.wait_for_timeout(200)
    assert a.locator('#setBtn').is_visible() and a.locator('#acctPanel [data-acctset]').count() == 1 and not a.locator('#acctPanel [data-acctset]').is_visible(), 'a wide screen keeps the gear'
    a.click('#acctPanel [data-act="close"]')

    # ---- the coach, the look and the reminder choice follow the account to the other device
    a.evaluate("setSetting('who', 'rook'); setSetting('board', 'wood'); setSetting('nums', false); setSetting('animk', 'arcade'); setSetting('snd', false); setSetting('egl', -1)"); a.click('#acctBtn'); a.wait_for_timeout(200)
    assert a.get_attribute('#acctPanel [data-mail]', 'aria-checked') == 'false'
    a.click('#acctPanel [data-mail]'); a.wait_for_timeout(200); assert a.get_attribute('#acctPanel [data-mail]', 'aria-checked') == 'true'
    a.click('#acctPanel [data-act="close"]'); a.wait_for_timeout(1800)
    row = S.rows[uid]['data']; assert row['set']['who'] == 'rook' and row['set']['board'] == 'wood' and row['mail']['on'] is True, (row.get('set'), row.get('mail'))
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("[SET.who, SET.board, document.documentElement.dataset.board, coachName(), !!(Prog.d.mail && Prog.d.mail.on), SET.nums, SET.animk, SET.snd, SET.egl]"); print('device B after a pull:', got)
    assert got == ['rook', 'wood', 'wood', 'Rocco', True, False, 'arcade', False, -1], (got, 'the move numbers, the animation, the sounds and the endings level are settings like the others')
    bp.evaluate("setSetting('who', 'pawn')"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("[SET.who, SET.board]") == ['pawn', 'wood'], 'the newer change wins, the rest stays'
    assert a.evaluate("mergeProg({set: {who: 'rook', t: 5}}, {set: {who: 'pawn', t: 3}}).set.who") == 'rook'
    # the Sandbox's run of clean games: the newest copy stands whichever way the two are merged, the best run is the higher
    mr = a.evaluate("(() => { const x = {sb: {games: 3, clean: 3, slips: 0, seen: {}, run: [3, 10], best: 3}}, y = {sb: {games: 5, clean: 4, slips: 1, seen: {}, run: [0, 20], best: 5}}; return [mergeProg(x, y).sb, mergeProg(y, x).sb].map(s => [s.run, s.best, s.games]); })()")
    assert mr == [[[0, 20], 5, 5], [[0, 20], 5, 5]], mr

    # ---- setting by setting: a board changed on B never undoes a coach picked on A, even with both pages open
    # (the two saves can cross on the way to the account; the next pull on each side puts both changes together)
    a.evaluate("setSetting('who', 'rook')"); bp.evaluate("setSetting('board', 'plum')"); a.wait_for_timeout(1800)
    for pg in (a, bp): pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(300)
    for pg in (a, bp):
        pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        pg.wait_for_function("SET.who === 'rook' && SET.board === 'plum'", timeout=8000)
    # the streak, badges, worn coach items and the level last celebrated travel too
    bp.evaluate("Prog.d.days = Object.assign(Prog.d.days || {}, {[dayKey(-1)]: ['a', 'b', 'c', 'd', 'e']}); Prog.d.shop = {own: {cap: Date.now()}, wear: {head: ['cap', Date.now()]}}; Prog.d.lvl = 7; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("[Daily.n(dayKey(-1)), Prog.d.shop.wear.head[0], !!Prog.d.shop.own.cap, Prog.d.lvl]") == [5, 'cap', True, 7]
    a.evaluate("Prog.d.lvl = 3; Prog.save()"); a.wait_for_timeout(1800)
    assert S.rows[uid]['data']['lvl'] == 7 and a.evaluate('Prog.d.lvl') == 7, 'the highest level celebrated wins'
    # monthly recaps: each month's newest summary, the last check and the last month opened
    bp.evaluate("Prog.d.recap = {m: {'2026-10': {a: 'chess.com:aqua_alpaca', at: 5, fin: true, all: [40, 24, 15, 1]}, '2026-09': {a: 'chess.com:aqua_alpaca', at: 9, fin: true, all: [30, 17, 13, 0]}}, chk: 9, seen: '2026-09'}; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("[Prog.d.recap.m['2026-10'].all[0], Prog.d.recap.chk, Prog.d.recap.seen]") == [40, 9, '2026-09']
    a.evaluate("Prog.d.recap.m['2026-10'] = {a: 'chess.com:aqua_alpaca', at: 7, fin: true, all: [41, 25, 15, 1]}; Prog.d.recap.m['2026-09'].at = 1; Prog.d.recap.m['2026-09'].all = [1, 0, 1, 0]; Prog.d.recap.seen = '2026-10'; Prog.save()"); a.wait_for_timeout(1800)
    r = S.rows[uid]['data']['recap']; print('recap after both:', {k: v['all'][0] for k, v in r['m'].items()}, r['seen'])
    assert r['m']['2026-10']['all'][0] == 41 and r['m']['2026-09']['all'][0] == 30 and r['seen'] == '2026-10' and r['chk'] == 9, 'the newer copy of each month wins'
    # finishing the course is stamped once (the earliest stamp wins); deep dive parts travel like any unit
    bp.evaluate("const c = Prog.d.course || (Prog.d.course = {u: {}, seen: {}}); c.u = c.u || {}; c.grad = 1700000000000; c.u['x-w-italian-1'] = {o: Date.now(), cp: 4}; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("[Prog.d.course.grad, Prog.d.course.u['x-w-italian-1'].cp]") == [1700000000000, 4]
    a.evaluate("Prog.d.course.grad = 1800000000000; Prog.save()"); a.wait_for_timeout(1800)
    assert S.rows[uid]['data']['course']['grad'] == 1700000000000 and a.evaluate("Prog.d.course.grad") == 1700000000000
    # the tour, taken on one device, is taken on every device (the earliest time wins)
    bp.evaluate("Prog.d.tour = {done: 1750000000000}; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("Prog.d.tour && Prog.d.tour.done") == 1750000000000
    a.evaluate("Prog.d.tour = {done: 1760000000000}; Prog.save()"); a.wait_for_timeout(1800)
    assert S.rows[uid]['data']['tour']['done'] == 1750000000000 and a.evaluate("Prog.d.tour.done") == 1750000000000
    # the dashboard: the mark that the whole history was read (the newest copy), a month's lines and kinds of game with it,
    # and when each slot's system was last switched (the latest for each slot)
    bp.evaluate("Prog.d.recap.full = {a: 'chess.com:aqua_alpaca', at: 20, v: 2}; Prog.d.recap.old = {v: 2, a: 'chess.com:aqua_alpaca', at: 20, from: '2024-01', to: '2024-06', all: [7, 4, 3, 0]}; Prog.d.recap.m['2026-08'] = {v: 2, a: 'chess.com:aqua_alpaca', at: 20, fin: true, all: [9, 5, 4, 0], ls: {'w:fr-qb6': [4, 1, 3, 0]}, bk: {centre: {open: [5, 4, 1, 0]}}, lks: [['w', 'e2e4 e7e6', 'd2d3', 2, 0, 2, 0]]}; Prog.d.sw = {whiteFrench: 100, whiteCaro: 50}; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("[Prog.d.recap.full.at, Prog.d.recap.old.all[0], Prog.d.recap.m['2026-08'].ls['w:fr-qb6'][0], Prog.d.recap.m['2026-08'].lks[0][2], Prog.d.sw.whiteFrench, Prog.d.sw.whiteCaro]") == [20, 7, 4, 'd2d3', 100, 50]
    a.evaluate("Prog.d.recap.full = {a: 'chess.com:aqua_alpaca', at: 3, v: 2}; Prog.d.recap.old = {v: 2, a: 'chess.com:aqua_alpaca', at: 2, from: '2024-01', to: '2024-03', all: [1, 1, 0, 0]}; Prog.d.sw = {whiteFrench: 40, whiteCaro: 70, whiteSic: 5}; Prog.save()"); a.wait_for_timeout(1800)
    d = S.rows[uid]['data']; print('dashboard keys after both:', d['recap']['full'], d['sw'])
    assert d['recap']['full']['at'] == 20 and d['recap']['old']['all'][0] == 7 and d['sw'] == {'whiteFrench': 100, 'whiteCaro': 70, 'whiteSic': 5} and d['recap']['m']['2026-08']['bk']['centre']['open'][0] == 5
    # the last three games' reviews: per game, the newest three kept, what each device worked out and drilled kept too
    bp.evaluate("Prog.d.rg = {g: [{id: 'g1', t: 1700000001000, added: 1700000001000, src: 'acct', me: 'w', opp: 'one', oe: 900, r: 0, url: '', u: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'f3e5'], at: 6, by: 'me', w: 0}, {id: 'g2', t: 1700000002000, added: 1700000002000, src: 'acct', me: 'w', opp: 'two', oe: 900, r: 0, url: '', u: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'f3e5'], at: 6, by: 'me', w: 0}], chk: 5}; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("Review.list().map(R => R.opp)") == ['two', 'one']
    a.evaluate("Review.get('g1').mk = 0; Review.get('g2').d = {o: [1, 1, 9]}; Prog.d.rg.g.push({id: 'g3', t: 1700000003000, added: 1700000003000, src: 'acct', me: 'w', opp: 'three', oe: 900, r: 0, url: '', u: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'f3e5'], at: 6, by: 'me', w: 0}, {id: 'g4', t: 1700000004000, added: 1700000004000, src: 'acct', me: 'w', opp: 'four', oe: 900, r: 0, url: '', u: ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4', 'g8f6', 'f3e5'], at: 6, by: 'me', w: 0}); Prog.save()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("Review.list().map(R => [R.opp, R.mk, R.d ? R.d.o : null])"); print('reviews on the other device:', got)
    assert got == [['four', None, None], ['three', None, None], ['two', None, [1, 1, 9]]] and len(S.rows[uid]['data']['rg']['g']) == 3, got
    # the endings: each position's runs, clean runs and best stars, and each unit's steps, merged from both devices
    bp.evaluate("Prog.d.end = {p: {'r-1': [2, 1, 1700000001000, 2]}, u: {'eg-r': {l: 1700000000500, a: {'eg-r-a1': 1700000000600}}}, n: [2, 1]}; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("Prog.d.end.p['r-1']") == [2, 1, 1700000001000, 2]
    a.evaluate("Prog.d.end.p['r-1'] = [3, 1, 1700000002000, 3]; Prog.d.end.p['q-1'] = [1, 1, 1700000002500, 3]; Prog.d.end.u['eg-r'].q = [4, 5, 1700000003000]; Prog.save()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("[Prog.d.end.p['r-1'], Prog.d.end.p['q-1'], Prog.d.end.u['eg-r'].q, Prog.d.end.u['eg-r'].a['eg-r-a1']]"); print('endings on the other device:', got)
    assert got == [[3, 1, 1700000002000, 3], [1, 1, 1700000002500, 3], [4, 5, 1700000003000], 1700000000600], got
    assert S.rows[uid]['data']['end']['p']['q-1'][1] == 1
    # what the last runs were worth for the ratings: a position's from the copy played last, a line's with its record
    # (the newer one, whole); the ratings by time control a month at a time, the copy that holds more of its games
    bp.evaluate("Prog.d.end.p['r-1'] = [4, 1, 1700000004000, 3, [100, 60, 40]]; Prog.record(DRILLABLE[5], false, null, {g: .52}); Prog.d.recap.rh = {a: 'chess.com:aqua_alpaca', at: 30, full: 0, m: {'2026-10': {bullet: [1040, 1060, 12], blitz: [1180, 1190, 30]}, '2026-09': {blitz: [1150, 1160, 9]}}}; Prog.save()"); bp.wait_for_timeout(1800); a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    got = a.evaluate("[Prog.d.end.p['r-1'], Prog.d.lines[DRILLABLE[5]].g, Prog.d.recap.rh.m['2026-10'].bullet]"); assert got == [[4, 1, 1700000004000, 3, [100, 60, 40]], [52], [1040, 1060, 12]], got
    a.evaluate("(() => { const id = DRILLABLE[5]; Prog.d.lines[id].due = Date.now() - 1; Prog.record(id, true, null, {g: 1, game: true}); Prog.d.end.p['r-1'] = [4, 1, 1700000003000, 3, [0]]; Prog.d.recap.rh = {a: 'chess.com:aqua_alpaca', at: 40, full: 77, m: {'2026-10': {blitz: [1170, 1175, 20]}, '2026-09': {blitz: [1155, 1165, 14], rapid: [1300, 1310, 3]}, '2026-08': {rapid: [1290, 1295, 5]}}}; Prog.save(); })()"); a.wait_for_timeout(1800); bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("(() => { const h = Prog.d.recap.rh; return [Prog.d.end.p['r-1'][4], Prog.d.lines[DRILLABLE[5]].g, h.m['2026-10'], h.m['2026-09'], h.m['2026-08'], h.full]; })()"); print('graded runs and the ratings by time control on the other device:', got)
    assert got == [[100, 60, 40], [52, 1100], {'bullet': [1040, 1060, 12], 'blitz': [1180, 1190, 30]}, {'blitz': [1155, 1165, 14], 'rapid': [1300, 1310, 3]}, {'rapid': [1290, 1295, 5]}, 77], got
    assert S.rows[uid]['data']['recap']['rh']['m']['2026-10']['bullet'] == [1040, 1060, 12] and S.rows[uid]['data']['end']['p']['r-1'][4] == [100, 60, 40]
    # the ratings' snapshot of each day (the newer copy of a day) and the points for the last games' moves drilled (the higher)
    bp.evaluate("Prog.d.rt = {o: {'2026-12-01': [1100, 1700000001000]}, e: {}}; Prog.d.rvx = [3, 2]; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("[Prog.d.rt.o['2026-12-01'], Prog.d.rvx]") == [[1100, 1700000001000], [3, 2]]
    a.evaluate("Prog.d.rt.o['2026-12-01'] = [1180, 1700000002000]; Prog.d.rvx = [2, 2]; Prog.save()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("[Prog.d.rt.o['2026-12-01'], Prog.d.rvx]"); print('ratings and review points on the other device:', got)
    assert got == [[1180, 1700000002000], [3, 2]], got
    # a Train session left half-way waits on the other device too, at the branch it was left at; finished, it goes from both
    a.evaluate("(() => { const id = DRILLABLE[0]; (Prog.d.trs = Prog.d.trs || {})['w:twodev'] = {s: SIDE, path: '', ids: [id, DRILLABLE[1]], k: 1, res: {}, out: [true], back: {}, from: 'home', title: 'Two devices', t0: Date.now(), t: Date.now(), done: 0}; Prog.save(); })()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("(() => { const e = (Prog.d.trs || {})['w:twodev']; return e ? [e.title, e.k, !!e.done] : null; })()"); print('a session left half-way, on the other device:', got)
    assert got == ['Two devices', 1, False], got
    bp.evaluate("Prog.d.trs['w:twodev'].done = Date.now(); Prog.d.trs['w:twodev'].t = Date.now(); Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate("!!(Prog.d.trs['w:twodev'] || {}).done"), 'finished on one device: finished on the other'
    # ---- the mini games' record (app/mini.js) follows the account: a best made on one device is the best on the other,
    # a lower one made there never takes it back, and the squares missed are the higher count of each
    a.evaluate("(() => { const R = Mini.st('colours'); R.n = 3; R.ok = 2; R.best = 21; R.row = 12; R.at = 1700000005000; R.r = Array(64).fill(0); R.w = Array(64).fill(0); R.r[5] = 4; R.w[9] = 2; Prog.save(); })()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("(() => { const R = Mini.rd('colours'); return [R.n, R.ok, R.best, R.row, R.r[5], R.w[9], mgXP(Prog.d)]; })()"); print('a mini game\'s record on the other device:', got)
    assert got == [3, 2, 21, 12, 4, 2, 2 * bp.evaluate('XP.mini')], got
    bp.evaluate("(() => { const R = Mini.st('colours'); R.n = 4; R.best = 14; R.w[9] = 1; R.w[10] = 3; Prog.save(); })()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    got = a.evaluate("(() => { const R = Mini.rd('colours'); return [R.n, R.best, R.w[9], R.w[10]]; })()")
    assert got == [4, 21, 2, 3] and S.rows[uid]['data']['mg']['colours']['best'] == 21, ('the higher count of each stands', got)
    # the other two games keep theirs the same way (Follow the piece counts its four pieces, not squares), and the side
    # the boards are seen from (Play as) is a setting like any other, and so are a game's other two (Colour flash, Miss effects)
    a.evaluate("(() => { const F = Mini.st('find'); F.n = 2; F.ok = 1; F.best = 13; F.row = 7; F.at = 1700000006000; F.r = Array(64).fill(0); F.w = Array(64).fill(0); F.w[63] = 2; const P = Mini.st('follow'); P.n = 5; P.ok = 3; P.best = 17; P.row = 9; P.at = 1700000007000; P.r = [6, 4, 2, 5]; P.w = [1, 0, 3, 0]; Prog.save(); setSetting('mv', 'b'); setSetting('mf', true); setSetting('mx', false); setSetting('hv', false); })()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("(() => { const F = Mini.rd('find'), P = Mini.rd('follow'); return [F.best, F.w[63], P.best, P.r, P.w, SET.mv, Mini.view(), mgXP(Prog.d), SET.mf, SET.mx, Mini.calm(), SET.hv]; })()"); print('the other mini games and their settings on the other device:', got)
    assert got == [13, 2, 17, [6, 4, 2, 5], [1, 0, 3, 0], 'b', 'b', 6 * bp.evaluate('XP.mini'), True, False, True, False], ('the records, Play as, Colour flash on, Miss effects off and Vibration off', got)
    bp.evaluate("(() => { const P = Mini.st('follow'); P.best = 12; P.w[2] = 1; P.w[3] = 2; Prog.save(); setSetting('mv', 'x'); setSetting('mf', false); })()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    got = a.evaluate("(() => { const P = Mini.rd('follow'); return [P.best, P.w, SET.mv, SET.mf, SET.mx, SET.hv]; })()")
    assert got == [17, [1, 0, 3, 2], 'x', False, False, False] and S.rows[uid]['data']['mg']['follow']['best'] == 17 and S.rows[uid]['data']['prefs']['mv'][0] == 'x', ('the higher count of each piece, the newer setting', got, S.rows[uid]['data'].get('prefs', {}).get('mv'))
    # ---- Follow the piece's piece with a record of its own, Practice, and the board's trainer (app/squares.js): the piece
    # and Practice are settings; a step of the trainer passed on one device is passed on both, and its squares' levels
    # are the copy's that was played last, lower or not
    a.evaluate("(() => { setSetting('fp', 'n'); setSetting('mp', 'find,follow'); const K = Mini.st('follow'); K.n = 2; K.ok = 1; K.best = 13; K.row = 6; K.at = 1700000008000; K.r = [7, 5]; K.w = [1, 2]; const R = Squares.recW(); R.s = {files: 1, ranks: 1}; R.ok = 2; R.nm = Array(64).fill(2); R.cl = Array(64).fill(0); R.cl[3] = 3; R.at = Date.now() - 5000; Prog.save(); })()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("(() => { const K = Mini.rd('follow'); return [SET.fp, Mini.key('follow'), K.best, K.r, Prog.d.mg.follow.best, SET.mp, Mini.prac('find'), Mini.prac('colours'), Mini.prac('follow'), Object.keys(Squares.rec().s).sort().join(), Squares.rec().nm[0], Squares.solid('cl'), Squares.rec().ok]; })()"); print('the piece, Practice and the trainer on the other device:', got)
    assert got == ['n', 'follow-n', 13, [7, 5], 17, 'find,follow', True, False, True, 'files,ranks', 2, 1, 2], got
    bp.evaluate("(() => { setSetting('fp', 'a'); setSetting('mp', ''); const R = Squares.recW(); R.s.centre = 1; R.ok = 3; R.nm = Array(64).fill(1); R.at = Date.now(); Prog.save(); })()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    got = a.evaluate("[SET.fp, Mini.rd('follow').best, SET.mp, Object.keys(Squares.rec().s).sort().join(), Squares.rec().ok, Squares.rec().nm[0], Squares.solid('cl'), Prog.d.mg['follow-n'].best]")
    assert got == ['a', 17, '', 'centre,files,ranks', 3, 1, 1, 13], ('the newer settings; a step passed on either device; the levels of the copy played last', got)
    # ---- the quizzes' marks (app/quizzes.js): a quiz sat on one device has its best mark on the other; the better of the
    # two stands, the sittings are the higher count and the last sitting is the newer copy's
    a.evaluate("Prog.d.qz = {'q:w:x:1': [80, 2, 1700000009000, 80], 'o:w:x': [85, 1, 1700000009000, 85]}; Prog.save()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("[Prog.d.qz['q:w:x:1'], Prog.d.qz['o:w:x'], qzXP(Prog.d)]"); print('quiz marks on the other device:', got); assert got == [[80, 2, 1700000009000, 80], [85, 1, 1700000009000, 85], 26], got
    bp.evaluate("Prog.d.qz['q:w:x:1'] = [92, 1, 1700000010000, 92]; Prog.d.qz['q:w:y:1'] = [60, 1, 1700000010000, 60]; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    got = a.evaluate("[Prog.d.qz['q:w:x:1'], Prog.d.qz['q:w:y:1'], Object.keys(Prog.d.qz).length]"); assert got == [[92, 2, 1700000010000, 92], [60, 1, 1700000010000, 60], 3] and S.rows[uid]['data']['qz']['q:w:x:1'][0] == 92, ('the better mark, the higher count, the newer sitting', got)
    # ---- Train's own records (app/train.js): the longest run, the sessions and the perfect ones are the higher of each
    a.evaluate("Prog.d.tg = {c: 14, n: 3, p: 1, at: 1700000012000}; Prog.save()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("[Prog.d.tg, tgXP(Prog.d)]"); print('Train records on the other device:', got); assert got == [{'c': 14, 'n': 3, 'p': 1, 'at': 1700000012000}, 10], got
    bp.evaluate("Prog.d.tg = {c: 9, n: 5, p: 2, at: 1700000013000}; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    got = a.evaluate("Prog.d.tg"); assert got == {'c': 14, 'n': 5, 'p': 2, 'at': 1700000013000} and S.rows[uid]['data']['tg']['c'] == 14, ('the higher of each record', got)
    # the tactics found (app/tactics.js): a position as the copy played last, the bests as the higher
    a.evaluate("Prog.d.tac = {p: {t1: [1, 1, 1700000020000, 1, 1700090000000], t2: [1, 0, 1700000020500, 0, 1700000020500]}, bz: [7, 1, 1700000021000]}; Prog.save()"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("[Prog.d.tac.p.t1, Prog.d.tac.bz, tacXP(Prog.d), XP.pos]"); print('tactics on the other device:', got); assert got[0] == [1, 1, 1700000020000, 1, 1700090000000] and got[1] == [7, 1, 1700000021000] and got[2] == got[3], got
    bp.evaluate("Prog.d.tac.p.t2 = [2, 1, 1700000030000, 1, 1700090000000]; Prog.d.tac.bz = [4, 3, 1700000031000]; Prog.d.tac.dw = [6, 1, 1700000032000]; Prog.save()"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    got = a.evaluate("[Prog.d.tac.p.t2, Prog.d.tac.bz, Prog.d.tac.dw]"); assert got == [[2, 1, 1700000030000, 1, 1700090000000], [7, 3, 1700000031000], [6, 1, 1700000032000]] and S.rows[uid]['data']['tac']['bz'][0] == 7, ('a position as played last, the bests the higher', got)
    # ---- what is switched on (Your book: app/lines.js) follows the account: an opening switched off on one device is
    # off on the other, a line switched back on there afterwards stays on here, and an older word never undoes a newer one
    key = a.evaluate("Lines.tree('w').T[0].key"); ln = a.evaluate("Lines.linesOf(Lines.tree('w').T[0])[1].id"); n0 = a.evaluate("Lines.count('w')[1]"); nk = a.evaluate("Lines.linesOf(Lines.tree('w').T[0]).length")
    a.evaluate(f"Lines.set([[{key!r}, false]])"); a.wait_for_timeout(1800)
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    got = bp.evaluate("(() => { render(); return [Lines.count('w')[0], BOOKS.w.drillable.length, DRILLABLE.length]; })()"); print('an opening switched off, on the other device:', got, n0, nk)
    assert got[0] == n0 - nk and got[1] == n0 - nk, got
    bp.evaluate(f"Lines.set([[{ln!r}, true]])"); bp.wait_for_timeout(1800)
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    assert a.evaluate(f"(() => {{ render(); return [Lines.count('w')[0], BOOKS.w.drillable.includes({ln!r})]; }})()") == [n0 - nk + 1, True], 'a line switched back on there is on here'
    a.evaluate(f"Prog.d.on[{key!r}] = [1, 5]; Prog.save()"); a.wait_for_timeout(1800)      # an old word for the opening: the newer one stands
    bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    assert bp.evaluate("(() => { render(); return Lines.count('w')[0]; })()") == n0 - nk + 1 and S.rows[uid]['data']['on'][key][0] == 0, 'the newest word for a switch wins'
    a.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); a.wait_for_timeout(900)
    a.evaluate("Lines.side('w', true)"); a.wait_for_timeout(1800); bp.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); bp.wait_for_timeout(900)
    assert bp.evaluate("(() => { render(); return Lines.count('w')[0]; })()") == n0, 'all on again, on both'
    # ---- the leaderboard (supabase/leaderboard.sql): this player's row written as them, the other players read and shown
    # unmarked beside the bots, and the row taken off when the switch in Settings goes off (a setting: it follows the account)
    S.board['u-other'] = {'user_id': 'u-other', 'name': 'someone_else', 'opening': 1234, 'ending': 1111}
    a.evaluate("Lead.push(true)"); a.wait_for_timeout(600)
    assert S.board.get(uid, {}).get('opening') == a.evaluate("Rating.rated('o') ? Rating.now().o : 1000") and S.board[uid]['name'], S.board.get(uid)      # (rated after ten lines: 1000 till then)
    a.evaluate("go('social')"); a.wait_for_timeout(900)
    other = a.evaluate("[...document.querySelectorAll('.socrow')].filter(r => r.querySelector('.sname b').innerText === 'someone_else').map(r => [r.querySelector('.srat').innerText, !!r.querySelector('.sname .chip')])")
    print('another player on the board:', other); assert other == [['1,234', False]], other
    a.evaluate("setSetting('lb', false); Lead.push(true)"); a.wait_for_timeout(1800)
    assert uid not in S.board and bp.evaluate("document.dispatchEvent(new Event('visibilitychange')), 0") == 0
    bp.wait_for_timeout(900); assert bp.evaluate("SET.lb") is False, 'the switch follows the account'
    a.evaluate("setSetting('lb', true); go('course')"); a.wait_for_timeout(600)
    # a page from an older version writes a smaller copy: the next save on any device writes everything back
    row = S.rows[uid]['data']; S.rows[uid]['data'] = {k: v for k, v in row.items() if k not in ('days', 'prefs', 'set', 'shop', 'badges', 'lvl', 'recap', 'tour', 'rg', 'end')}
    a.evaluate("Prog.save()"); a.wait_for_timeout(1800)
    row = S.rows[uid]['data']; print('after an older copy and one save:', sorted(row.keys()))
    assert all(k in row for k in ('days', 'prefs', 'shop', 'badges', 'lvl', 'recap', 'tour', 'rg', 'end')) and row['prefs']['who'][0] == 'rook' and row['prefs']['board'][0] == 'plum'

    # ---- the account copy can't be reached: the app says so, keeps working, and catches up later
    S.down = True
    a.evaluate("markSeen('grab')"); a.wait_for_timeout(1800)
    assert a.evaluate('Cloud.state') == 'err' and 'Not saved' in a.inner_text('#acctBtn')
    a.click('#acctBtn'); a.wait_for_timeout(200)
    print('offline line:', a.inner_text('#acctPanel .syncline'))
    S.down = False
    a.click('#acctPanel [data-act="sync"]'); a.wait_for_timeout(700)
    assert a.evaluate('Cloud.state') == 'ok' and S.rows[uid]['data']['course']['seen'].get('grab')

    # ---- signing out keeps the device's progress; another account on the same device starts from its own
    a.click('#acctPanel [data-act="signout"]'); a.wait_for_timeout(300)
    assert a.inner_text('#acctBtn') == 'Sign in' and a.evaluate("lessonSeen('w', 'grab')")
    # the first-try bug: after signing out, the button opened "make an account" and signing in was hard to find
    assert a.locator('#nudge').is_visible() and 'signed out' in a.inner_text('#nudge'), a.inner_text('#nudge')
    assert a.locator('#nudge [data-nudge="signup"]').count() == 0
    a.screenshot(path=out + 'acct_nudge_signed_out.png')
    a.click('#nudge [data-nudge="signin"]'); a.wait_for_timeout(200)
    assert a.evaluate('Acct.mode') == 'signin'
    a.click('#acctPanel [data-act="close"]'); a.wait_for_timeout(100)
    a.click('#acctBtn'); a.wait_for_timeout(200)
    assert a.evaluate('Acct.mode') == 'signin', a.evaluate('Acct.mode')
    assert a.input_value('#acctPanel input[name=email]') == 'vlad@example.com', 'last email remembered'
    assert a.evaluate('document.activeElement.name') == 'password', 'cursor waits in the password box'
    assert a.locator('#acctPanel .atabs button').count() == 2
    a.screenshot(path=out + 'acct_signin_after_signout.png')
    a.click('#acctPanel .atabs [data-mode="signup"]'); a.wait_for_timeout(100)
    assert a.evaluate('Acct.mode') == 'signup' and a.evaluate("document.activeElement.dataset.mode") == 'signup'
    a.click('#acctPanel [data-act="close"]'); a.wait_for_timeout(100)
    sheet(a, 'signup', 'friend@example.com', 'another one')
    assert synced(a)
    assert not a.evaluate("lessonSeen('w', 'grab') || !!up('w-italian').w0"), "someone else's progress leaked into a new account"
    fid = a.evaluate('Cloud.user.id'); assert 'course' not in S.rows[fid]['data'] or not S.rows[fid]['data']['course'].get('seen', {}).get('grab')
    a.click('#acctBtn'); a.click('#acctPanel [data-act="signout"]'); a.wait_for_timeout(200)
    sheet(a, 'signin', 'vlad@example.com', 'correct horse')
    assert synced(a) and a.evaluate("lessonSeen('w', 'grab')"), 'back to the first account'

    # ---- email confirmation and password reset links
    S.confirm = True
    C = b.new_context(viewport={'width': 1280, 'height': 860}, color_scheme='dark'); wire(C)
    c = C.new_page(); hook(c, 'C')
    c.goto(APP); c.wait_for_timeout(800)
    sheet(c, 'signup', 'new@example.com', 'brand new pass')
    assert c.evaluate('Acct.mode') == 'check', c.evaluate('Acct.mode')
    c.screenshot(path=out + 'acct_check_dark.png')
    kind, email, code = S.mail[-1]; assert kind == 'confirm'
    c.goto(f'{APP}?code={code}'); c.wait_for_timeout(1000)
    print('after confirm link:', c.evaluate('[location.search, Cloud.user && Cloud.user.email]'), '| toast:', c.inner_text('#toast'))
    assert c.evaluate("location.search === '' && Cloud.user.email === 'new@example.com'")
    c.click('#acctBtn'); c.click('#acctPanel [data-act="signout"]'); c.wait_for_timeout(200)
    sheet(c, 'forgot', 'new@example.com')
    print('reset request:', c.inner_text('#acctPanel .formmsg'))
    kind, email, code = S.mail[-1]; assert kind == 'reset'
    c.goto(f'{APP}?reset=1&code={code}'); c.wait_for_timeout(1000)
    assert c.evaluate('Acct.mode') == 'newpass', c.evaluate('Acct.mode')
    c.fill('#acctPanel input[name=password]', 'changed it now'); c.click('#acctPanel button[type=submit]'); c.wait_for_timeout(400)
    assert c.evaluate('Acct.mode') is None and S.users['new@example.com']['password'] == 'changed it now'
    c.goto(f'{APP}?error=access_denied&error_code=otp_expired&error_description=Email+link+is+invalid+or+has+expired'); c.wait_for_timeout(900)
    print('expired link:', c.inner_text('#acctPanel .formmsg'))
    assert c.evaluate('Acct.mode') == 'signin' and c.evaluate('location.search') == ''
    c.screenshot(path=out + 'acct_expired_dark.png')
    # (clicked straight from the email, the same news comes after the #: the real service's own answer, word for word)
    c.goto(f'{APP}#error=access_denied&error_code=otp_expired&error_description=Email+link+is+invalid+or+has+expired&sb='); c.reload(); c.wait_for_timeout(900)
    assert c.evaluate('Acct.mode') == 'signin' and 'expired' in c.inner_text('#acctPanel .formmsg') and c.evaluate('location.hash') == '', (c.evaluate('Acct.mode'), c.evaluate('location.hash'))
    # phone, light: the sheet sits at the bottom and nothing scrolls sideways
    bp.click('#acctBtn'); bp.click('#acctPanel [data-act="signout"]'); bp.wait_for_timeout(200)
    bp.click('#acctBtn'); bp.wait_for_timeout(200)
    assert bp.evaluate('Acct.mode') == 'signin'
    assert bp.evaluate('document.documentElement.scrollWidth') <= 390
    bp.screenshot(path=out + 'acct_phone_signin.png')

    # ---- a switch only the server can hand out (app_metadata, which no page can write): anyone else sees nothing,
    # metadata a user can set does not count, and the switched-on page works on a copy that never reaches the account
    S.confirm = False
    O = b.new_context(viewport={'width': 1280, 'height': 860}); wire(O); o = O.new_page(); hook(o, 'O')
    o.goto(APP + '#course'); o.wait_for_timeout(900)
    sheet(o, 'signup', 'someone@example.com', 'just a player'); assert synced(o)
    oid = o.evaluate('Cloud.user.id'); S.users['someone@example.com']['meta']['playbook_owner'] = True   # set by the user: worth nothing
    o.reload(); o.wait_for_timeout(1200); assert synced(o)
    o.click('h1'); o.keyboard.type('admin'); o.wait_for_timeout(300)
    o.click('#setBtn'); o.wait_for_timeout(200)
    assert not o.evaluate('Owner.can || Owner.on') and o.locator('[data-own], #opill').count() == 0 and 'admin' not in o.inner_text('body').lower()
    o.keyboard.press('Escape'); o.wait_for_timeout(100)
    o.evaluate("markSeen('setup')"); o.wait_for_timeout(1500); assert S.rows[oid]['data']['course']['seen'].get('setup')
    S.users['someone@example.com']['app'] = {'playbook_owner': True}                                    # set on the server
    o.reload(); o.wait_for_timeout(1200); assert synced(o)
    o.wait_for_function('Owner.can === true', timeout=5000)
    o.click('#setBtn'); o.wait_for_timeout(200); assert o.locator('#setPanel [data-own]').count() == 1
    o.keyboard.press('Escape'); o.wait_for_timeout(100)
    before = json.dumps(S.rows[oid]['data'], sort_keys=True)
    o.click('h1'); o.keyboard.type('admin'); o.wait_for_timeout(300)
    assert o.evaluate('Owner.on') and o.locator('#opill').is_visible() and o.evaluate('Shop.balance()') == float('inf')
    o.evaluate("OwnerUI.act('course')"); o.wait_for_timeout(500)
    assert o.evaluate('!!gradAt()') and o.evaluate("COURSE.filter(U => !U.soon).every(unitPassed)")
    o.evaluate("Prog.record('center', true)"); o.wait_for_timeout(1800)
    assert json.dumps(S.rows[oid]['data'], sort_keys=True) == before, 'nothing done in admin mode reaches the account'
    o.reload(); o.wait_for_timeout(1500); o.wait_for_function('Owner.on === true', timeout=5000)   # the switch stays on across a reload
    assert o.evaluate('!!gradAt()'), 'the copy is kept on this device'
    o.click('h1'); o.keyboard.type('admin'); o.wait_for_timeout(800)
    assert not o.evaluate('Owner.on') and not o.evaluate('gradAt()') and o.evaluate("lessonSeen('w', 'setup')") and not o.evaluate("Prog.rec('center')"), 'back to the real progress'
    o.evaluate("markSeen('grab')"); o.wait_for_timeout(1500); assert S.rows[oid]['data']['course']['seen'].get('grab') and not S.rows[oid]['data']['course'].get('grad')
    o.click('h1'); o.keyboard.type('admin'); o.wait_for_timeout(300); assert o.evaluate('Owner.on')
    o.click('#acctBtn'); o.click('#acctPanel [data-act="signout"]'); o.wait_for_timeout(400)
    assert not o.evaluate('Owner.on || Owner.can') and o.locator('#opill').count() == 0, 'signing out ends it'
    print('owner switch: server-marked account only, never written to the account')

    # ---- the claude.ai build and an unconfigured site have no account features at all
    D = b.new_context(viewport={'width': 1280, 'height': 860}); wire(D, PLAIN)
    d = D.new_page(); hook(d, 'D'); d.goto(APP); d.wait_for_timeout(800)
    assert d.locator('#acctBtn').is_hidden() and d.locator('#nudge').is_hidden() and not d.evaluate('Cloud.on()')
    print('unconfigured build: no account button, no nudge')
    # ---- a visitor without games: the account comes first, then the games. An account that already holds the hand-built
    # playbook keeps it when it is opened on a new device.
    nb = launch(p, house=False); S.confirm = False
    N1 = nb.new_context(viewport={'width': 1280, 'height': 860}); wire(N1); n1 = N1.new_page(); hook(n1, 'N1')
    ROOTP = Path(__file__).resolve().parents[1]
    games = lambda f: ['[Event ' + g for g in (ROOTP / 'data' / 'games' / f).read_text().split('[Event ')[1:]]
    arch = {'09': games('vladapl_1.pgn'), '10': games('vladapl_2.pgn')}
    def chesscom(route):
        u = route.request.url
        if u.endswith('/player/vladapl/games/archives'): route.fulfill(status=200, content_type='application/json', body=json.dumps({'archives': [f'https://api.chess.com/pub/player/vladapl/games/2026/{m}' for m in arch]}))
        elif u[-2:] in arch: route.fulfill(status=200, content_type='application/json', body=json.dumps({'games': [{'rules': 'chess', 'time_class': 'blitz', 'pgn': g} for g in arch[u[-2:]]]}))
        elif '/player/vladapl/games/' in u: route.fulfill(status=200, content_type='application/json', body='{"games": []}')   # (a month with nothing in it: the playbook's own checks once it is open)
        else: route.fulfill(status=404, content_type='application/json', body='{}')
    N1.route('https://api.chess.com/**', chesscom)
    n1.goto(APP); n1.wait_for_timeout(900)
    assert n1.evaluate('[PERSONA, S.view]') == ['new', 'start'] and n1.locator('.whero [data-acct="signup"]').count() == 1 and n1.locator('[data-pgo="setup"]').count() == 0
    n1.evaluate("go('setup')"); n1.wait_for_timeout(200); assert n1.locator('#uform').count() == 0 and 'Start with an account' in n1.inner_text('#view')
    n1.evaluate("go('start')"); n1.wait_for_timeout(200)
    n1.click('.whero [data-acct="signup"]'); n1.wait_for_timeout(200); assert n1.evaluate('Acct.mode') == 'signup'
    assert n1.locator('#acctPanel input[name=chess]').count() == 1 and n1.is_checked('#acctPanel input[name=mail]'), 'the chess account and reminders are part of the sign-up'
    n1.click('#acctPanel [data-csite="lichess"]'); n1.wait_for_timeout(100); assert 'Lichess' in n1.get_attribute('#acctPanel input[name=chess]', 'placeholder')
    n1.click('#acctPanel [data-csite="chess.com"]'); n1.wait_for_timeout(100)
    n1.fill('#acctPanel input[name=chess]', 'VladAPL'); n1.screenshot(path=out + 'acct_signup_connect.png')
    sheet(n1, 'signup', 'player@example.com', 'a long password'); assert synced(n1), n1.evaluate('[!!Cloud.user, Cloud.state, Cloud.err, Cloud.writing, Cloud.pulling, Acct.mode, Acct.msg]')
    if n1.evaluate('!!Acct.mode'): n1.evaluate('Acct.close()')
    # straight to the games. This made-up player has a hundred of them: a bar of two hundred once turned such an account
    # away and left everything locked, so the games are read whatever their number.
    n1.wait_for_function("S.view === 'findings'", timeout=60000); n1.wait_for_timeout(1800)
    assert S.users['player@example.com']['meta'] == {'chess_site': 'chess.com', 'chess_user': 'VladAPL'}
    row = S.rows[S.users['player@example.com']['id']]['data']; print('after sign-up:', {k: row['me'].get(k) for k in ('state', 'src', 'short', 'auto')}, 'games', row['me']['P']['n'], '| reminders', row.get('mail'))
    assert row['me']['state'] == 'new' and row['me']['P']['n'] == 100 and row['me']['src'] == {'site': 'chess.com', 'user': 'vladapl'} and 'short' not in row['me'] and row['mail']['on'] is True, row.get('me')
    n1.reload(); n1.wait_for_timeout(1200); assert n1.evaluate('[S.view, Product.busy]') == ['findings', False], 'a visit that left with the games read comes back to them'
    n1.click('.tabs [data-view="drill"]'); n1.wait_for_timeout(300); assert 'Pick your lines' in n1.inner_text('.plocked'), n1.inner_text('.plocked')
    n1.click('.plocked [data-pgo]'); n1.wait_for_timeout(300); n1.click('[data-pgo="choices"]'); n1.wait_for_timeout(500)
    for _ in range(12):
        if n1.evaluate('S.view') != 'choices': break
        n1.click('.duo .wopt >> nth=0'); n1.wait_for_timeout(450)
    assert n1.evaluate('S.view') == 'built'; n1.click('[data-open]')
    n1.wait_for_function("typeof PERSONA !== 'undefined' && PERSONA === 'ready' && typeof Cloud !== 'undefined'", timeout=20000); n1.wait_for_timeout(1500)
    assert n1.locator('.tabs button.lock').count() == 0 and synced(n1)
    assert S.rows[S.users['player@example.com']['id']]['data']['me']['state'] == 'ready'
    print('new player: account, games, lines, and nothing locked:', n1.evaluate('[PERSONA, S.view]'))
    # an account that bar turned away (kept as `short`): its games are read by themselves on its next visit
    S.users['waited@example.com'] = {'id': 'u-waited', 'email': 'waited@example.com', 'password': 'a long password', 'confirmed': True, 'meta': {'chess_site': 'chess.com', 'chess_user': 'VladAPL'}}
    S.rows['u-waited'] = {'data': {'lines': {}, 'puz': {}, 'updated': 5, 'owner': 'u-waited', 'me': {'state': 'new', 'since': 5, 'auto': 1, 'short': {'site': 'chess.com', 'user': 'vladapl', 'n': 99, 'at': 5}}}}
    N3 = nb.new_context(viewport={'width': 1280, 'height': 860}); wire(N3); N3.route('https://api.chess.com/**', chesscom); n3 = N3.new_page(); hook(n3, 'N3')
    n3.goto(APP); n3.wait_for_timeout(900); n3.click('.whero [data-acct="signin"]'); n3.wait_for_timeout(200)
    sheet(n3, 'signin', 'waited@example.com', 'a long password')
    n3.wait_for_function("S.view === 'findings'", timeout=60000); n3.wait_for_timeout(1800)
    row = S.rows['u-waited']['data']['me']; print('an account once turned away:', row['state'], row['P']['n'], 'games,', 'short' in row)
    assert row['P']['n'] == 100 and 'short' not in row
    N3.close()
    N2 = nb.new_context(viewport={'width': 1280, 'height': 860}); wire(N2); n2 = N2.new_page(); hook(n2, 'N2')
    n2.goto(APP); n2.wait_for_timeout(900); assert n2.evaluate('PERSONA') == 'new'
    n2.click('.whero [data-acct="signin"]'); n2.wait_for_timeout(200)
    sheet(n2, 'signin', 'vlad@example.com', 'correct horse'); n2.wait_for_timeout(1500)
    assert n2.evaluate('PERSONA') == 'house' and n2.locator('.tabs button.lock').count() == 0, n2.evaluate('[PERSONA, JSON.stringify(Prog.d.me)]')
    print('the hand-built playbook follows its account to a new device:', n2.evaluate('[PERSONA, S.view]'))
    m = n2.evaluate("""[mergeProg({lines: {}, me: {state: 'new'}}, {lines: {x: {box: 1}}}).me.state, mergeProg({lines: {}, me: {state: 'new', updated: 9}}, {lines: {}, me: {state: 'ready', updated: 1}}).me.state,
        mergeProg({lines: {}}, {lines: {}}).me === undefined]""")
    assert m == ['house', 'ready', True], m
    # ---- Reset account, in Advanced settings. The username confirms it; everything earned goes, on this device and in
    #      the account; the page opens on the welcome screen with the same chess account or another to choose from.
    vid = S.users['vlad@example.com']['id']
    n2.evaluate("Prog.record('setup', true); setSetting('board', 'blue'); Prog.save()"); n2.wait_for_timeout(1900)
    assert S.rows[vid]['data']['lines'].get('setup'), 'progress in the account before the reset'
    n2.click('#setBtn'); n2.wait_for_timeout(300); assert 'Advanced settings' in n2.inner_text('#setPanel .repdet > summary')
    n2.click('#setPanel .repdet > summary'); n2.wait_for_timeout(200); n2.click('#setPanel [data-resetask]'); n2.wait_for_timeout(200)
    sub = n2.locator('#setPanel .resetask [type=submit]'); assert sub.is_disabled()
    n2.fill('#resetName', 'somebody'); assert sub.is_disabled(), 'another name does not confirm it'
    n2.screenshot(path=out + 'acct_reset_ask.png')
    n2.fill('#resetName', 'Aqua_Alpaca'); assert not sub.is_disabled(); sub.click()
    n2.wait_for_function("typeof PERSONA !== 'undefined' && PERSONA === 'new' && S.view === 'start' && !!document.querySelector('.whero [data-again]')", timeout=20000); n2.wait_for_timeout(600)
    row = S.rows[vid]['data']; print('after the reset:', {k: row.get(k) for k in ('me', 'lines')}, '| board kept:', row['set']['board'])
    assert row['me']['state'] == 'new' and row['me']['was'] == {'site': 'chess.com', 'user': 'aqua_alpaca', 'house': True} and row['lines'] == {} and row['reset'] and row['set']['board'] == 'blue'
    left = n2.evaluate("[Object.keys(Prog.d.lines).length, !!Prog.d.badges, !!Prog.d.days, !!Prog.d.tour, SET.board]"); print('on this device:', left)
    assert left == [0, False, False, False, 'blue'], left
    btns = n2.locator('.whero .cta button').all_inner_texts(); print('the welcome screen after it:', btns); assert btns[:2] == ['Use aqua_alpaca again', 'Link another account'], btns
    n2.screenshot(path=out + 'acct_reset_welcome.png')
    # an older copy on another device can't bring the progress back, whichever way the two meet
    mr = n2.evaluate("""(() => { const oldc = {lines: {x: {box: 3, seen: 4}}, days: {a: [1]}, badges: {s3: 1}, updated: 5}, fresh = {lines: {}, puz: {}, reset: 9, me: {state: 'new'}};
        return [mergeProg(oldc, fresh), mergeProg(fresh, oldc)].map(m => [Object.keys(m.lines).length, !!m.days, !!m.badges, m.me.state, m.reset]); })()""")
    assert mr == [[0, False, False, 'new', 9]] * 2, mr
    # the same account again: the hand-built playbook, from nothing
    n2.click('.whero [data-again]'); n2.wait_for_function("typeof PERSONA !== 'undefined' && PERSONA === 'house' && S.view !== 'start'", timeout=20000); n2.wait_for_timeout(1500)
    back = n2.evaluate("[PERSONA, Object.keys(Prog.d.lines).length, document.querySelectorAll('.tabs button.lock').length]"); print('the same account again:', back, S.rows[vid]['data']['me']['state'])
    assert back == ['house', 0, 0] and S.rows[vid]['data']['me']['state'] == 'house'
    nb.close()
    print('ERRORS:', errors[:8])
    assert not errors
    b.close()
