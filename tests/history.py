"""A made-up history for the house account, for the dashboard's test and the README's pictures: the account's own
games (data/games/aqua_alpaca.pgn), re-dated over the months, and games played down the book's own lines with the
results chosen, so an opening can be made to score well or badly. chess.com is stubbed with it (`route`): the list of
months and each month's games."""
import json, re, random, datetime
from pathlib import Path
import chess
ROOT = Path(__file__).resolve().parents[1]
USER = 'aqua_alpaca'
_BOOK = {}


def book(side):
    if side not in _BOOK: _BOOK[side] = json.load(open(ROOT / 'data' / 'build' / f"data_{'white' if side == 'w' else 'black'}.json"))
    return _BOOK[side]


def months(n, today=None):
    """[(year, month)] for this month and the n - 1 before it, the newest first (UTC, as chess.com files games)."""
    t = today or datetime.datetime.now(datetime.timezone.utc)
    return [((t.year * 12 + t.month - 1 - k) // 12, (t.year * 12 + t.month - 1 - k) % 12 + 1) for k in range(n)]


def redate(g, y, m, d, elo):
    g = re.sub(r'\[Date "[^"]*"\]', f'[Date "{y}.{m:02d}.{d:02d}"]', g)
    g = re.sub(r'\[End(Time|Date) "[^"]*"\]\n', '', g)          # the start is set by `clocked`; an end from another day would mislead
    side = 'White' if f'[White "{USER}"]' in g else 'Black'
    return re.sub(rf'\[{side}Elo "\d+"\]', f'[{side}Elo "{elo}"]', g)


def hms(x): return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:04.1f}'


def clocked(g, rng, at, base=180, inc=2, pace=(1, 1), tclass='blitz'):
    """The game as chess.com sends it: blitz, 3 minutes and 2 seconds a move (or rapid, ten minutes: base, inc and
    tclass), the start time, and the clock after every move ([%clk]): quick in the opening, slower after. pace: how
    slow White and Black are (2 runs short of time). A game lost on time ends with the loser's clock at nought."""
    head, _, body = g.partition('\n\n')
    toks = [t for t in re.sub(r'\{[^}]*\}', ' ', body).split() if not re.match(r'^\d+\.+$', t)]
    res = toks.pop() if toks and toks[-1] in ('1-0', '0-1', '1/2-1/2', '*') else '*'
    term = re.search(r'\[Termination "([^"]*)"\]', head); term = term.group(1) if term else ''
    loser = None
    if 'on time' in term and res in ('1-0', '0-1'): loser = 1 if res == '1-0' else 0
    clock, out = [float(base), float(base)], []
    for i, san in enumerate(toks):
        side, k = i % 2, i // 2 + 1
        mean = (1.2 if k <= 8 else 6.5 if k <= 30 else 4.0) * pace[side]
        used = min(clock[side] * (0.6 if loser == side else 0.35), rng.expovariate(1 / mean))
        clock[side] = clock[side] - used + inc
        if loser == side and i >= len(toks) - 2: clock[side] = 0.0
        out.append(f'{k}. ' * (side == 0) + f'{san} {{[%clk {hms(clock[side])}]}}')
    head = re.sub(r'\[TimeControl "[^"]*"\]', f'[TimeControl "{base}+{inc}"]', head)
    head = f'[TimeClass "{tclass}"]\n[UTCTime "{at}"]\n' + head
    return f"{head}\n\n{' '.join(out)} {res}\n"


def own(): return ['[Event ' + g for g in (ROOT / 'data/games' / f'{USER}.pgn').read_text().split('[Event ')[1:]]


def reresult(g, res):
    """The same game with another result for the account (1, 0 or 0.5): the tag and the last word of the moves."""
    white = f'[White "{USER}"]' in g; wr = res if white else 1 - res
    r = '1-0' if wr == 1 else '0-1' if wr == 0 else '1/2-1/2'
    g = re.sub(r'\[Result "[^"]*"\]', f'[Result "{r}"]', g)
    return re.sub(r'(1-0|0-1|1/2-1/2)\s*$', r + '\n', g)


def line_game(side, line_id, res, rng, y, m, d, elo, cut=None, tail=24):
    """A game down one of the book's lines: `res` is 1, 0 or 0.5 for the account. cut: leave the book that many of the
    line's plies in, with a legal move that is not the book's; then `tail` plies of any legal moves."""
    D = book(side); N = D['nodes']; L = next(l for l in D['lines'] if l['id'] == line_id)
    b = chess.Board(); sans = []
    def push(mv): sans.append(b.san(mv)); b.push(mv)
    for k, i in enumerate(L['n'][1:]):
        mv = chess.Move.from_uci(N[i]['u'])
        if cut is not None and k >= cut and b.turn == (side == 'w'):
            other = [x for x in b.legal_moves if x != mv and not b.is_capture(x)]
            if other: push(rng.choice(other)); break
        push(mv)
    for _ in range(tail):
        ms = list(b.legal_moves)
        if not ms or b.is_game_over(): break
        push(rng.choice(ms))
    white_res = res if side == 'w' else 1 - res
    r = '1-0' if white_res == 1 else '0-1' if white_res == 0 else '1/2-1/2'
    opp = f'opp{rng.randint(100, 999)}'; oe = elo + rng.randint(-60, 60)
    w, bl, we, be = (USER, opp, elo, oe) if side == 'w' else (opp, USER, oe, elo)
    text = ' '.join((f'{k // 2 + 1}. ' if k % 2 == 0 else '') + s for k, s in enumerate(sans))
    how = 'on time' if res == 0 and rng.random() < 0.3 else 'by resignation'
    term = 'Game drawn by agreement' if res == 0.5 else f'{w if white_res == 1 else bl} won {how}'
    return (f'[Event "Live Chess"]\n[Site "Chess.com"]\n[Date "{y}.{m:02d}.{d:02d}"]\n[Round "-"]\n[White "{w}"]\n[Black "{bl}"]\n[Result "{r}"]\n'
            f'[WhiteElo "{we}"]\n[BlackElo "{be}"]\n[TimeControl "600"]\n[Termination "{term}"]\n\n{text} {r}\n')


# openings met down the book's lines, beside the account's own games: (side, lines, share of the month's games, score)
PLAN = [('w', ['fr-qb6', 'fr-other5', 'fr-early', 'fr-qb6-bd7', 'fr-other5-cxd4'], 0.10, 0.20),      # the French: far under the rest, under the house's own worst
        ('w', ['ck-march', 'ck-nf6', 'ck-h5'], 0.07, 0.44), ('w', ['sd-qa5', 'sd-qd8', 'sd-qe6'], 0.07, 0.72)]


def make(n=20, seed=7, today=None, vary=0):
    """{(y, m): [pgn]} for n months, the newest first in `months(n)`: more games in some months than others, the rating
    climbing, the French losing more than it wins. vary: the share of the account's own games given a result of their
    own (the fixture is fifty games, so over a long history each comes many times with the one result it had: a line
    met in a single lost game would stand at nought from twenty games; the pictures want something likelier). About a
    quarter of the games are rapid (ten minutes), with a rating of their own 150 over the blitz one; which ones is drawn
    from a generator of its own, so the rest of the history is as it was when every game was blitz."""
    rng = random.Random(seed); G = own(); KS = months(n, today); t = today or datetime.datetime.now(datetime.timezone.utc); out = {}
    W = book('w'); ok = {l['id'] for l in W['lines']}; met = [0] * len(PLAN)
    for k, ym in enumerate(KS):
        cnt = rng.randint(18, 56); base = 1180 - k * 14; days = max(1, t.day - 1) if k == 0 else 28; gs = []
        hour = {dd: rng.choice([7, 9, 13, 17, 19, 20, 21, 22, 23, 1]) for dd in range(1, 29)}
        for i in range(cnt):
            d = 1 + i % days; elo = base + i // 3 + rng.randint(-9, 9); x = rng.random(); acc = 0; made = None
            rapid = random.Random(seed * 100003 + k * 211 + i).random() < 0.25
            if rapid: elo += 150
            mins = hour[(d - 1) % 28 + 1] * 60 + 12 * (i // days); at = f'{mins // 60 % 24:02d}:{mins % 60:02d}:00'     # a day's games twelve minutes apart: a session (the 29th to the 31st of the month under way take an earlier day's hour: no new draw, so the history is as it was)
            pace = (rng.choice([0.8, 1, 1, 1.3, 2.4]), rng.choice([0.8, 1, 1, 1.3, 2.4]))
            for j, (side, lines, share, score) in enumerate(PLAN):
                acc += share
                if lines and x < acc:
                    # the score is kept exactly, a run of ten at a time, so a short history shows it as well as a long one
                    lid = rng.choice([l for l in lines if l in ok]); res = 1 if (met[j] * 7) % 10 < round(score * 10) else 0; met[j] += 1
                    # a game of its own draws from a generator of its own, so the rest of the history does not shift when the
                    # book's lines change
                    sub = random.Random(rng.getrandbits(32))
                    made = line_game(side, lid, res, sub, *ym, d, elo, cut=sub.choice([None, None, 6, 8, 10]), tail=sub.choice([14, 30, 60])); break
            if not made:
                made = redate(rng.choice(G), *ym, d, elo)
                if vary and rng.random() < vary: x = rng.random(); made = reresult(made, 1 if x < .56 else 0.5 if x < .6 else 0)
            gs.append(clocked(made, rng, at, pace=pace, **(dict(base=600, inc=0, tclass='rapid') if rapid else {})))
        out[ym] = gs
    return out


def tag(g, name, d=''):
    m = re.search(rf'\[{name} "([^"]*)"\]', g); return m.group(1) if m else d


def as_json(g):
    """A game as chess.com's month of games gives it: the players with the ratings the game left, its time class, when it ended."""
    y, m, d = (int(x) for x in tag(g, 'Date', '2026.01.01').split('.')); hh, mm, ss = (int(x) for x in tag(g, 'UTCTime', '12:00:00').split(':'))
    end = int(datetime.datetime(y, m, d, hh, mm, ss, tzinfo=datetime.timezone.utc).timestamp()) + 600
    return {'rules': 'chess', 'rated': True, 'time_class': tag(g, 'TimeClass', 'blitz'), 'end_time': end, 'pgn': g,
            'white': {'username': tag(g, 'White'), 'rating': int(tag(g, 'WhiteElo', '0'))}, 'black': {'username': tag(g, 'Black'), 'rating': int(tag(g, 'BlackElo', '0'))}}


def bullets(ym, k, seed=7):
    """The month's bullet games (k: how many months back it is): never read for their moves, only for the rating they
    left. A rating of its own, under the blitz one and less steady; a month in five has none."""
    rng = random.Random(seed * 7919 + ym[0] * 12 + ym[1]); out = []
    if rng.random() < 0.2: return out
    base = 1040 - k * 9
    for i in range(rng.randint(6, 40)):
        r = base + i // 2 + rng.randint(-28, 28); d = 1 + i % 27
        end = int(datetime.datetime(ym[0], ym[1], d, 22, i % 60, tzinfo=datetime.timezone.utc).timestamp())
        me, opp = {'username': USER, 'rating': r}, {'username': f'fast{rng.randint(100, 999)}', 'rating': r + rng.randint(-50, 50)}
        w, b = (me, opp) if i % 2 == 0 else (opp, me)
        out.append({'rules': 'chess', 'rated': True, 'time_class': 'bullet', 'end_time': end, 'white': w, 'black': b,
                    'pgn': f'[Event "Live Chess"]\n[White "{w["username"]}"]\n[Black "{b["username"]}"]\n[Result "1-0"]\n[TimeControl "60"]\n\n1. e4 e5 1-0\n'})
    return out


def ratings(M):
    """What the months as served say of the ratings: {time class: {now, peak, n, pts: [[month, the rating at its end]]}}."""
    KS = sorted(M, reverse=True); out = {}
    for ym in sorted(M):
        mon = {}
        for g in [as_json(x) for x in M[ym]] + bullets(ym, KS.index(ym)):
            me = g['white'] if g['white']['username'].lower() == USER else g['black'] if g['black']['username'].lower() == USER else None
            if not me or not me['rating']: continue
            o = mon.setdefault(g['time_class'], [0, 0, 0, -1])
            if g['end_time'] >= o[3]: o[0], o[3] = me['rating'], g['end_time']
            o[1] = max(o[1], me['rating']); o[2] += 1
        for tc, o in mon.items():
            r = out.setdefault(tc, {'now': 0, 'peak': 0, 'n': 0, 'pts': []})
            r['now'] = o[0]; r['peak'] = max(r['peak'], o[1]); r['n'] += o[2]; r['pts'].append([f'{ym[0]}-{ym[1]:02d}', o[0]])
    return out


def route(ctx, M, hits=None, fail=None):
    """Stub chess.com for a browser context: the list of months and each month's games as chess.com gives them (the
    players and the ratings the games left, the time class), with the month's bullet games among them."""
    KS = sorted(M, reverse=True)
    def handle(r):
        u = r.request.url
        if hits is not None: hits.append(u)
        head = {'Access-Control-Allow-Origin': '*'}
        if fail and fail.get('on'): return r.fulfill(status=503, headers=head, body='busy')
        if u.endswith('/games/archives'):
            return r.fulfill(status=200, content_type='application/json', headers=head, body=json.dumps({'archives': [f'https://api.chess.com/pub/player/{USER}/games/{y}/{m:02d}' for y, m in sorted(M)]}))
        m = re.search(r'/player/([^/]+)/games/(\d{4})/(\d\d)$', u)
        if m and m.group(1) == USER and (int(m.group(2)), int(m.group(3))) in M:
            ym = (int(m.group(2)), int(m.group(3)))
            return r.fulfill(status=200, content_type='application/json', headers=head, body=json.dumps({'games': [as_json(g) for g in M[ym]] + bullets(ym, KS.index(ym))}))
        r.fulfill(status=404, content_type='application/json', headers=head, body='{}')
    ctx.route('https://api.chess.com/**', handle)
