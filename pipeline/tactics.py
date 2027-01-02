"""Tactics in your openings: the common mistakes on the way down your lines, and what wins against them.

A line drill asks for the book's move against the book's replies. A game is lost to the other thing: a natural move
that walks into a fork, or a gift from the other side that goes unnoticed because the hand is already playing the next
book move. This reads both out of the books, once, with the two engines:

  shot   the other side leaves your book with a move players really make (the Maia odds), and it loses to a tactic
  trap   a move of yours that players really make instead of the book's, and it loses to a tactic of theirs
  gift   the bishop's sacrifice on the h-pawn wherever a line of the book plays it, with every answer of their king
         (back, forward, to the side, into the corner, not taking) played out
  nogift a position of the book where that sacrifice can be played and does not work, with the defence that shows why

Every item is a position and a forced line: the first move is the only one that wins by a clear margin (or every move
as good takes on the same square), the line goes on while that stays so, three moves of the winning side at most, and
it wins two pawns' worth or more or mates. What it is called (fork, pin, loose piece, ...) is read off the board.

    path   the moves that reach the position, from move one (uci): how the page finds its node again after a build
    m      the mistake that is played from there (uci); the tactic starts after it
    p      how many players in a hundred make that move there; r: the share of your games that reach the position
    sol    the line: the winning side's moves with the other side's best answers between them (uci)
    alt    {index in sol: [moves as good]}
    t      its kind; g: what it wins (pawns' worth; 99 a mate); bk: 1 when the mistake is a move the book itself has

Stockfish, one thread: a shallow look at every candidate (depth 10), then depth 16 with three lines where that found
something. Kept in data/cache/tactics_cache.json by the position, so a rebuild asks only about positions it has not
seen. data/tactics.json is committed; pipeline/assemble.py puts each item on its node and drops, with a note, one whose
moves the book no longer has.

    python3 pipeline/tactics.py            make data/tactics.json
    python3 pipeline/tactics.py show [kind] [n]
"""
import json, sys, os, time, collections
import chess, chess.engine, chess.polyglot
import paths
import natural as NAT
import expand as X

D1, D2, N2 = 10, 14, 2
PT, PM = 0.05, 0.06          # a mistake counts from this share of players: theirs, yours
SWING, WIN = 200, 250        # what the mistake gives away, and what the winning side stands at after it (centipawns)
GAP = 12                     # the first move is the only one: this many points of win chance clear of the next
MAXH = 3
MAXPLY = 30
CACHE = paths.CACHE / 'tactics_cache.json'
OUT = paths.DATA / 'tactics.json'
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}

_eng = None
C = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
_new = 0


def engine():
    global _eng
    if _eng is None:
        _eng = chess.engine.SimpleEngine.popen_uci(paths.STOCKFISH); _eng.configure({'Threads': 1, 'Hash': 128})
    return _eng


def save():
    global _new
    if _new: paths.dump(C, CACHE, sort_keys=True, separators=(',', ':')); _new = 0


def cp_of(score, turn):
    s = score.pov(turn)
    return (10000 - abs(s.mate()) * 10) * (1 if s.mate() > 0 else -1) if s.is_mate() else s.score()


def sf(b, depth, n=1):
    """[[centipawns for the side to move, its line (uci)]] for the engine's n best moves."""
    global _new
    k = f'{chess.polyglot.zobrist_hash(b):016x}|{depth}|{n}'
    if k not in C:
        if b.is_game_over(): C[k] = []
        else:
            inf = engine().analyse(b, chess.engine.Limit(depth=depth), multipv=n)
            C[k] = [[cp_of(i['score'], b.turn), [m.uci() for m in i.get('pv', [])[:(1 if depth == D1 else 8)]]] for i in inf if i.get('pv')]
        _new += 1
        if _new % 1500 == 0: save(); NAT.save(); X.save()
    return C[k]


def ev(x):
    """A node's stored engine number as centipawns from White's side (a mate is kept as M3, M-2, #W, #B)."""
    e = x.get('e')
    if e is None or isinstance(e, (int, float)): return e
    if e.startswith('#'): return 10000 if e[1] == 'W' else -10000
    try: k = int(e[1:])
    except ValueError: return None
    return (10000 - abs(k) * 10) * (1 if k > 0 else -1)


def material(b, c): return sum(VAL[p.piece_type] for p in b.piece_map().values() if p.color == c)
def balance(b, hero): return material(b, hero) - material(b, not hero)


# ------------------------------------------------------------------------------------------------ the books
def books():
    return {s: json.load(open(paths.BUILD / f'data_{n}.json')) for s, n in (('w', 'white'), ('b', 'black'))}


def positions(D, s):
    """Every position on a line of the book, once (the likeliest way there), nearest first:
    (node, board with its moves, whose move it is: yours?, the share of your games that reach it)."""
    N = D['nodes']; on = set()
    for l in D['lines']: on.update(l['n'])
    me = chess.WHITE if s == 'w' else chess.BLACK
    out = []; seen = set()
    stack = [(0, chess.Board(), 1.0)]
    while stack:
        i, b, r = stack.pop()
        x = N[i]
        for c in (x.get('k') or []):
            if c not in on: continue
            y = N[c]; nb = b.copy(); nb.push(chess.Move.from_uci(y['u'])); rr = r * (y.get('q', 1.0) if (nb.turn == me) else 1.0)
            stack.append((c, nb, rr))
        out.append((i, b, b.turn == me, r))
    out.sort(key=lambda t: (-t[3], len(t[1].move_stack), t[0]))
    res = []
    for i, b, mine, r in out:
        if len(b.move_stack) > MAXPLY or b.is_game_over(): continue
        k = b.board_fen() + (' w' if b.turn else ' b') + b.castling_xfen()
        if k in seen: continue
        seen.add(k); res.append((i, b, mine, r))
    return res, N, on


def san_path(b):
    t = chess.Board(); out = []
    for m in b.move_stack: out.append(t.san(m)); t.push(m)
    return ' '.join(out)


def theirs(b):
    try: return {s: p for s, p in X.human(san_path(b))}
    except Exception: return {}


def yours(b):
    try: return NAT.human(b, san_path(b))
    except Exception: return {}


# ------------------------------------------------------------------------------------------------ a forced line
def solve(b, maxh=MAXH, need_unique=True):
    """The winning line from b (the winning side to move): (moves, alts, what it wins, the engine's number) or None."""
    hero = b.turn; b = b.copy(stack=False); line = []; alt = {}; bal0 = balance(b, hero); val = None
    for k in range(maxh):
        inf = sf(b, D2, N2)
        if not inf: break
        best = inf[0]; near = [x for x in inf[1:] if NAT.wp(best[0]) - NAT.wp(x[0]) < GAP and not (best[0] >= 9000 > x[0])]
        if best[0] < WIN: break
        mv = chess.Move.from_uci(best[1][0]); last = False
        if near:
            same = all(chess.Move.from_uci(x[1][0]).to_square == mv.to_square for x in near) and b.is_capture(mv)
            cash = k > 0 and (b.is_capture(mv) or best[0] >= 9000)
            if not (same or cash):
                if k == 0 and need_unique: return None
                break
            alt[len(line)] = [x[1][0] for x in near if b.is_capture(chess.Move.from_uci(x[1][0])) or x[0] >= 9000]
            if not alt[len(line)]: del alt[len(line)]
            last = not same
        if val is None: val = best[0]
        took = b.is_capture(mv); line.append(mv.uci()); b.push(mv)
        if b.is_game_over() or last: break
        rep = best[1][1] if len(best[1]) > 1 else (sf(b, D2, 1) or [[0, [None]]])[0][1][0]
        if not rep: break
        c = b.copy(stack=False); c.push(chess.Move.from_uci(rep))
        if took and balance(c, hero) - bal0 >= 2: break                 # (it is in hand: the line is over)
        line.append(rep); b.push(chess.Move.from_uci(rep))
    if not line: return None
    if len(line) % 2 == 0:
        b.pop(); line.pop()
    mate = b.is_checkmate()
    # what it wins: the count after the last move, and after the other side's best answer to it
    g = balance(b, hero) - bal0
    if not mate and not b.is_game_over():
        r = sf(b, D2, 1)
        if r and r[0][1]:
            c = b.copy(stack=False); c.push(chess.Move.from_uci(r[0][1][0])); g = min(g, balance(c, hero) - bal0)
            if r[0][0] > -WIN: return None              # (the other side is not lost after all)
    return line, alt, (99 if mate else g), val


# ------------------------------------------------------------------------------------------------ what it is called
def kind_of(b0, line):
    b = b0.copy(stack=False); hero = b.turn; vil = not hero
    ms = [chess.Move.from_uci(u) for u in line]
    m1 = ms[0]; pc = b.piece_at(m1.from_square); cap1 = b.piece_at(m1.to_square)
    e = b.copy(stack=False)
    for m in ms: e.push(m)
    if e.is_checkmate(): return 'mate'
    ksq = b.king(vil)
    home = chess.square_rank(m1.to_square) in (1, 6)
    if pc.piece_type == chess.BISHOP and cap1 and cap1.piece_type == chess.PAWN and chess.square_file(m1.to_square) == 7 and home \
            and b.gives_check(m1) and ksq is not None and chess.square_distance(ksq, m1.to_square) == 1: return 'gift'
    a = b.copy(stack=False); a.push(m1)
    m2 = ms[2] if len(ms) >= 3 else None
    see1 = NAT.see(b, m1) if b.is_capture(m1) else 0

    def pinned_help(bd, sq):
        """a piece of theirs on sq that is pinned, or guarded only by pinned pieces"""
        if bd.is_pinned(vil, sq): return True
        gs = list(bd.attackers(vil, sq))
        return bool(gs) and all(bd.is_pinned(vil, g) and bd.piece_at(g).piece_type != chess.KING for g in gs)

    if see1 >= 2:
        return 'pin' if cap1 and pinned_help(b, m1.to_square) else 'loose'
    # a fork: the piece that moved hits two things and takes one
    hit = [q for q in a.attacks(m1.to_square) if a.piece_at(q) and a.piece_at(q).color == vil and
           (a.piece_at(q).piece_type == chess.KING or VAL[a.piece_at(q).piece_type] > VAL[pc.piece_type] or not a.attackers(vil, q))]
    if len(hit) >= 2 and m2 and m2.from_square == m1.to_square and m2.to_square in hit: return 'fork'
    # a line opened by the move
    opened = []
    for q, p in a.piece_map().items():
        if p.color != hero or p.piece_type not in (chess.BISHOP, chess.ROOK, chess.QUEEN) or q == m1.to_square: continue
        for t in a.attacks(q):
            x = a.piece_at(t)
            if x and x.color == vil and m1.from_square in chess.SquareSet(chess.between(q, t)): opened.append((q, t))
    if opened:
        if any(t == a.king(vil) for _, t in opened): return 'disc'
        if m2 and any(m2.from_square == q and m2.to_square == t for q, t in opened): return 'disc'
        if m2 and m2.from_square == m1.to_square and a.piece_at(m2.to_square) and any(VAL[a.piece_at(t).piece_type] >= 5 for _, t in opened): return 'disc'
    # a pin: something taken later stood pinned, or could not be taken back because its guard was
    t = b.copy(stack=False)
    for i, m in enumerate(ms):
        if i % 2 == 0 and t.is_capture(m) and t.piece_at(m.to_square) and pinned_help(t, m.to_square): return 'pin'
        t.push(m)
    # a skewer: the first thing hit steps away and the one behind it falls
    if m2 and m2.from_square == m1.to_square and pc.piece_type in (chess.BISHOP, chess.ROOK, chess.QUEEN):
        mid = [q for q in chess.SquareSet(chess.between(m1.to_square, m2.to_square)) if a.piece_at(q) and a.piece_at(q).color == vil]
        if len(mid) == 1 and a.piece_at(mid[0]).piece_type in (chess.KING, chess.QUEEN, chess.ROOK): return 'skewer'
    # the guard taken away
    if cap1 and m2 and m2.to_square != m1.to_square and m1.to_square in b.attackers(vil, m2.to_square) and b.piece_at(m2.to_square): return 'guard'
    # a piece with nowhere to go
    if m2 and not cap1 and not a.is_check() and a.piece_at(m2.to_square) and a.piece_at(m2.to_square).color == vil \
            and VAL[a.piece_at(m2.to_square).piece_type] >= 3 and m2.to_square in a.attacks(m1.to_square): return 'trapped'
    if len(hit) >= 2: return 'fork'
    if cap1 and cap1.piece_type == chess.PAWN and chess.square_file(m1.to_square) == 5 and home and pc.piece_type in (chess.BISHOP, chess.KNIGHT) \
            and ksq is not None and chess.square_distance(ksq, m1.to_square) == 1: return 'f7'
    if a.is_check(): return 'check'
    return 'win'


# ------------------------------------------------------------------------------------------------ shots and traps
def scan(B):
    items = []; stat = collections.Counter(); t0 = time.time()
    for s in ('w', 'b'):
        P, N, on = positions(B[s], s); me = chess.WHITE if s == 'w' else chess.BLACK
        for n, (i, b, mine, r) in enumerate(P):
            if n % 500 == 0: print(f'  {s} {n}/{len(P)}  {len(items)} items  {int(time.time() - t0)}s  {dict(stat)}', flush=True)
            kids = {N[c]['u']: c for c in (N[i].get('k') or []) if c in on}
            e0 = ev(N[i])
            if e0 is None: continue
            v0 = e0 if b.turn == chess.WHITE else -e0                       # for the side to move
            odds = yours(b) if mine else theirs(b)
            for san, p in odds.items():
                try: mv = b.parse_san(san)
                except Exception: continue
                u = mv.uci(); inbook = u in kids
                if p < (PM if mine else PT): continue
                if mine and inbook: continue
                a = b.copy(stack=False); a.push(mv)
                if a.is_game_over(): continue
                if inbook:
                    e1 = ev(N[kids[u]])
                    if e1 is None: continue
                    v1 = e1 if a.turn == chess.WHITE else -e1
                else:
                    stat['looked'] += 1
                    q = sf(a, D1, 1)
                    if not q: continue
                    v1 = q[0][0]
                if v1 < WIN or v1 + v0 < SWING: continue                  # (v0 is the mover's: what they had, they gave away)
                stat['deep'] += 1
                S = solve(a)
                if not S: stat['not one move'] += 1; continue
                line, alt, g, val = S
                if g < 2: stat['too little'] += 1; continue
                k = kind_of(a, line)
                it = dict(s=s, k='trap' if mine else 'shot', path=' '.join(m.uci() for m in b.move_stack), m=u, p=round(p * 100), r=round(r, 5),
                          sol=line, t=k, g=g, v=val)
                if alt: it['alt'] = {str(j): v for j, v in alt.items()}
                if inbook: it['bk'] = 1
                items.append(it); stat[it['k']] += 1
        save(); NAT.save(); X.save()
    print('  ', dict(stat))
    return items


# ------------------------------------------------------------------------------------------------ the Greek gift
def follow(b, maxh=4):
    """From b, the sacrificing side to move: its best moves with their best answers, until mate, the material back
    with interest, or maxh moves. (moves, alts, the engine's number at the end)."""
    hero = b.turn; b = b.copy(stack=False); line = []; alt = {}; val = 0
    for k in range(maxh):
        inf = sf(b, D2, N2)
        if not inf: break
        best = inf[0]; val = best[0]
        near = [x[1][0] for x in inf[1:] if NAT.wp(best[0]) - NAT.wp(x[0]) < 6 or (best[0] >= 9000 and x[0] >= 9000)]
        if near: alt[len(line)] = near
        mv = chess.Move.from_uci(best[1][0]); line.append(mv.uci()); b.push(mv)
        if b.is_game_over(): break
        rep = best[1][1] if len(best[1]) > 1 else None
        if not rep:
            r = sf(b, D2, 1)
            if not r: break
            rep = r[0][1][0]
        line.append(rep); b.push(chess.Move.from_uci(rep))
    if len(line) % 2 == 0 and line: line.pop()
    return line, alt, val


def is_gift(b, mv):
    pc = b.piece_at(mv.from_square); cap = b.piece_at(mv.to_square); ksq = b.king(not b.turn)
    return bool(pc and pc.piece_type == chess.BISHOP and cap and cap.piece_type == chess.PAWN and chess.square_file(mv.to_square) == 7
                and chess.square_rank(mv.to_square) in (1, 6) and ksq is not None and chess.square_distance(ksq, mv.to_square) == 1 and b.gives_check(mv)
                and set(b.attackers(not b.turn, mv.to_square)) == {ksq})        # (only their king can take it: no knight in front of it)


def king_way(b, mv, sac_to):
    """How their king answered: the name of the branch."""
    pc = b.piece_at(mv.from_square)
    if pc.piece_type != chess.KING: return 'takes' if b.is_capture(mv) else 'other'
    home = 7 if b.turn == chess.BLACK else 0; rk = chess.square_rank(mv.to_square); fl = chess.square_file(mv.to_square)
    d = abs(rk - home)
    if d == 0: return 'corner' if fl == 7 else 'back'
    if d == 1: return 'corner' if fl == 7 and mv.to_square != sac_to else 'stay'
    return 'side' if fl == 7 else 'fwd'


def gifts(B):
    out = []; no = []; stat = collections.Counter()
    for s in ('w', 'b'):
        P, N, on = positions(B[s], s)
        for i, b, mine, r in P:
            if not mine: continue
            kids = {N[c]['u'] for c in (N[i].get('k') or []) if c in on}
            sacs = [m for m in b.legal_moves if is_gift(b, m)]
            for sac in sacs:
                path = ' '.join(m.uci() for m in b.move_stack)
                a = b.copy(stack=False); a.push(sac)
                if sac.uci() in kids:
                    got = []; real = False                      # (kept only when the knight's check follows the king taking)
                    for r1 in list(a.legal_moves):
                        c = a.copy(stack=False); c.push(r1)
                        if r1.to_square != sac.to_square:
                            line, alt, val = follow(c, 2)
                            got.append(dict(s=s, k='gift', br='no', path=path, m='', r=round(r, 5), sol=[sac.uci(), r1.uci()] + line, v=val,
                                            alt={str(int(j) + 2): v for j, v in alt.items()}))
                            continue
                        i2 = sf(c, D2, N2)
                        if not i2: continue
                        h2 = chess.Move.from_uci(i2[0][1][0]); d = c.copy(stack=False); d.push(h2)
                        if d.is_game_over(): continue
                        if not (d.is_check() and c.piece_at(h2.from_square).piece_type == chess.KNIGHT): stat['not the gift'] += 1; got = []; break
                        real = True
                        for r2 in list(d.legal_moves):
                            e = d.copy(stack=False); e.push(r2)
                            line, alt, val = follow(e, 2)
                            got.append(dict(s=s, k='gift', br=king_way(d, r2, sac.to_square), path=path, m='', r=round(r, 5),
                                            sol=[sac.uci(), r1.uci(), h2.uci(), r2.uci()] + line, v=val, alt={str(int(j) + 4): v for j, v in alt.items()}))
                    if real: out.extend(got); stat['gift'] += 1
                else:
                    # it can be played here and the book does not: does it lose? (only where the knight's check would follow)
                    c = a.copy(stack=False)
                    kx = [m for m in c.legal_moves if m.to_square == sac.to_square]
                    if not kx: continue
                    c.push(kx[0])
                    nch = [m for m in c.legal_moves if c.piece_at(m.from_square).piece_type == chess.KNIGHT and c.gives_check(m)]
                    if not nch: continue
                    q = sf(a, D1, 1)
                    if not q: continue
                    e0 = ev(N[i])
                    if e0 is None: continue
                    v0 = e0 if b.turn == chess.WHITE else -e0
                    if -q[0][0] > v0 - 150: stat['gift fine'] += 1; continue
                    # the defence: take, then the knight's check, then their best
                    d = c.copy(stack=False); d.push(nch[0]); rr = sf(d, D2, 1)
                    if not rr: continue
                    r2 = chess.Move.from_uci(rr[0][1][0]); way = king_way(d, r2, sac.to_square)
                    pcs = d.piece_at(r2.from_square).piece_type
                    e = d.copy(stack=False); e.push(r2); line, alt, val = follow(e, 2)
                    # can the queen follow at all? (to the h-file, on a square nothing of theirs takes her on)
                    qs = [m for m in e.legal_moves if e.piece_at(m.from_square).piece_type == chess.QUEEN and chess.square_file(m.to_square) == 7 and not e.attackers(not e.turn, m.to_square)]
                    no.append(dict(s=s, k='nogift', br=way, pc=chess.piece_symbol(pcs), q=(1 if qs else 0), path=path, m='', r=round(r, 5),
                                   sol=[sac.uci(), kx[0].uci(), nch[0].uci(), r2.uci()] + line, v=val))
                    stat['nogift'] += 1
        save()
    print('  ', dict(stat))
    return out + no


def book_hash(B):
    import hashlib
    h = hashlib.sha256()
    for s in ('w', 'b'):
        N = B[s]['nodes']
        for l in sorted(B[s]['lines'], key=lambda l: l['id']): h.update((s + l['id'] + ':' + ' '.join(N[i].get('u') or '' for i in l['n']) + '\n').encode())
    return h.hexdigest()[:16]


def run():
    B = books()
    print('the gift'); G = gifts(B)
    print('shots and traps'); I = scan(B)
    I.sort(key=lambda x: (x['s'], x['k'], -x['r'] * x['p'], x['path'], x['m']))
    G.sort(key=lambda x: (x['s'], x['k'], -x['r'], x['path'], x['sol']))
    paths.dump(dict(of=book_hash(B), items=I, gifts=G), OUT, separators=(',', ':'))
    save(); NAT.save(); X.save()
    if _eng is not None: _eng.quit()
    c = collections.Counter((x['s'], x['k'], x['t']) for x in I)
    for k in sorted(c): print('  ', *k, c[k])
    c = collections.Counter((x['s'], x['k'], x['br']) for x in G)
    for k in sorted(c): print('  ', *k, c[k])
    print(f'data/tactics.json: {len(I)} items, {len(G)} of the gift')


def show(kind=None, n=30):
    T = json.load(open(OUT)); rows = T['items'] + T['gifts']
    if kind: rows = [x for x in rows if kind in (x['k'], x.get('t'), x.get('br'))]
    for x in rows[:n]:
        b = chess.Board()
        for u in x['path'].split(): b.push(chess.Move.from_uci(u))
        pre = san_path(b).split()[-6:]
        t = b.copy(); out = []
        for u in ([x['m']] if x['m'] else []) + x['sol']: m = chess.Move.from_uci(u); out.append(t.san(m)); t.push(m)
        print(x['s'], x['k'], x.get('t') or x.get('br'), f"p{x.get('p', '')} r{x['r']}", f"g{x.get('g', '')} v{x.get('v')}", '|', ' '.join(pre), '||', ' '.join(out), x.get('alt') or '')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'show': show(a[1] if len(a) > 1 and not a[1].isdigit() else None, int(a[-1]) if a[-1].isdigit() else 30)
    else: run()
