"""Build the endings data for the page: python3 pipeline/build_endings.py  ->  data/build/data_endings.json

From content/endings.py:
  - the positions of every kind of ending the Endings tab plays: made at random for the generated kinds (a fixed seed,
    so the same positions every time) and kept only when the exact tables (pipeline/endtb.py) or Stockfish agree they
    are what the kind says (won, drawn, a forced mate); the positions given by hand and the house player's own are
    checked the same way;
  - the course: each unit's slides (checked to be legal positions), its lines to play along (worked out from the
    tables with the human method, or Stockfish's line, or moves given by hand and checked), the questions of its steps
    (every legal move judged: the moves that answer the question, and for each other move the reply that punishes it),
    and the start of its whole line as the first ending to win alone.
Stockfish's results are kept in data/cache/end_build_cache.json, so a second run needs no engine (STOCKFISH otherwise).
"""
import hashlib
import json, math, os, random, re, sys
import paths
import chess, chess.engine
import endtb
import method
import endings as E

CACHE = paths.CACHE / 'end_build_cache.json'
OUT = paths.BUILD / 'data_endings.json'
_c = json.load(open(CACHE)) if CACHE.exists() else {}
_used = set()      # the keys this run read: a full build writes back only those
_eng = None
MATE = 100000
WIN = 300          # a position counts as won from +3 for the player
DRAWN = 80         # and as a draw within 0.8 of level


def engine():
    global _eng
    if _eng is None:
        _eng = chess.engine.SimpleEngine.popen_uci(paths.STOCKFISH)
        for opt in ({'Threads': 2}, {'Hash': 256}):
            try: _eng.configure(opt)
            except chess.engine.EngineError: pass      # a build with one thread (Stockfish.js under Node) has no such setting
    return _eng


def num(s):
    """A python-chess score as one number from White's side: a mate in n is +-(100000 - 100 n)."""
    s = s.white()
    if s.is_mate(): return (MATE - 100 * abs(s.mate())) * (1 if s.mate() > 0 else -1)
    return s.score()


def sf(b, depth=20, multipv=1):
    """Stockfish's lines for the position: [[score from White's side, [moves]], ...], best first (cached)."""
    key = f'{b.epd()}|{depth}|{multipv}'
    _used.add(key)
    if key not in _c:
        if b.is_game_over():
            v = (-MATE if b.turn == chess.WHITE else MATE) if b.is_checkmate() else 0
            _c[key] = [[v, []]]
        else:
            infos = engine().analyse(b, chess.engine.Limit(depth=depth), multipv=multipv)
            _c[key] = [[num(i['score']), [m.uci() for m in i.get('pv', [])[:24]]] for i in infos]
            if len(_c) % 50 == 0: save()
    return _c[key]


def sfall(b, depth=18):
    """Every legal move scored: {move: score for the side to move} (cached; a mate as +-(100000 - 100 n))."""
    key = f'{b.epd()}|{depth}|all'
    _used.add(key)
    if key not in _c:
        n = b.legal_moves.count()
        if not n: return {}
        infos = engine().analyse(b, chess.engine.Limit(depth=depth), multipv=n)
        _c[key] = {i['pv'][0].uci(): pov(num(i['score']), b.turn) for i in infos if i.get('pv')}
        if len(_c) % 50 == 0: save()
    return _c[key]


def save(full=False):
    """Write the cache (to a new file first, so an interrupted write never empties it); after a whole build, only
    the entries it used, so the file holds what the build needs."""
    tmp = CACHE.with_suffix('.tmp')
    json.dump({k: v for k, v in _c.items() if k in _used} if full else _c, open(tmp, 'w'))
    os.replace(tmp, CACHE)


def tb(key, fn):
    """What the exact tables for two pieces answer (pipeline/method.py; their files are not committed), kept in the
    same cache, so a rebuild needs neither them nor the script that makes them."""
    key = 'tb|' + key; _used.add(key)
    if key not in _c: _c[key] = fn()
    return _c[key]


def pov(v, color): return v if color == chess.WHITE else -v
def dist(a, b): return chess.square_distance(a, b)
def edge(s): return chess.square_file(s) in (0, 7) or chess.square_rank(s) in (0, 7)
def sq(f, r): return chess.square(f, r)


def board(pieces, turn):
    b = chess.Board(None)
    for s, p in pieces: b.set_piece_at(s, chess.Piece.from_symbol(p))
    b.turn = turn
    return b if b.is_valid() else None


# ---------------------------------------------------------------- the human method, driven by the tables
def other_sq(b, strong):
    return next(s for s, p in b.piece_map().items() if p.color == strong and p.piece_type != chess.KING)


def box(b, strong):
    """How many squares the rectangle holds that the strong piece's row and file keep the lone king in."""
    x, k = other_sq(b, strong), b.king(not strong)
    xf, xr, kf, kr = chess.square_file(x), chess.square_rank(x), chess.square_file(k), chess.square_rank(k)
    if xf == kf or xr == kr: return 64
    return (xf if kf < xf else 7 - xf) * (xr if kr < xr else 7 - xr)


def method_move(b, strong, seen):
    """The move a person plays, as quick as the table's: mate when there is one; else among the moves that mate
    soonest, one that shrinks the box, else a king move, else the rest (the smallest box, then the kings closest);
    never back to a position the line has had. Following it gives the quickest mate, so its length is par."""
    a0 = box(b, strong); best = None
    for m in b.legal_moves:
        r = endtb.after(b, m)
        if not r or r[0] != 1: continue
        if r[1] == 0: return m
        b.push(m); k = b.board_fen() + str(b.turn); a = box(b, strong); d = dist(b.king(strong), b.king(not strong)); b.pop()
        if k in seen: continue
        king = b.piece_type_at(m.from_square) == chess.KING
        key = (r[1], 0 if a < a0 else 1 if king else 2, a, d)
        if best is None or key < best[0]: best = (key, m)
    if best: return best[1]
    return min((m for m in b.legal_moves if (endtb.after(b, m) or (0,))[0] == 1), key=lambda m: endtb.after(b, m)[1])


def defend_move(b):
    """The longest defence by the table; among equals, the move toward the middle."""
    best = None
    for m in b.legal_moves:
        r = endtb.after(b, m)            # from the defender's side: (-1, plies) lost, (0, None) a draw
        d = 999 if not r or r[0] != -1 else r[1]
        f, rk = chess.square_file(m.to_square), chess.square_rank(m.to_square)
        key = (d, -max(abs(3.5 - f), abs(3.5 - rk)))
        if best is None or key > best[0]: best = (key, m)
    return best[1]


def table_line(fen, plies=120):
    """A line to play along: the human method for the player, the longest defence for the other side; a king and pawn
    line plays the quickest win and stops when the pawn has queened."""
    b = chess.Board(fen); strong = b.turn; out = []; seen = {b.board_fen() + str(b.turn)}
    kpk = endtb.which(b)[0] == 'kpk'
    for _ in range(plies):
        if b.is_game_over(): break
        if b.turn == strong:
            if kpk:
                win = [(m, endtb.after(b, m)) for m in b.legal_moves if m.promotion in (None, chess.QUEEN)]
                m = min(((m, r) for m, r in win if r and r[0] == 1), key=lambda x: (0 if x[0].promotion else 1, x[1][1]))[0]
            else: m = method_move(b, strong, seen)
        else: m = defend_move(b)
        out.append(m.uci()); b.push(m); seen.add(b.board_fen() + str(b.turn))
        if kpk and m.promotion: break
    assert b.is_checkmate() or kpk, ('the line did not mate', fen)
    return out


# ---------------------------------------------------------------- the kinds of ending
def gen_kxk(kind, piece, lo, hi, n, seed):
    rnd = random.Random(seed); out = []; tries = 0
    while len(out) < n and tries < 200000:
        tries += 1
        wk, x, bk = rnd.sample(range(64), 3)
        if dist(wk, bk) < 3 or edge(bk) or dist(x, bk) < 2: continue
        b = board([(wk, 'K'), (x, piece), (bk, 'k')], chess.WHITE)
        if not b: continue
        r = endtb.probe(b)
        if not r or r[0] != 1 or not lo <= r[1] <= hi: continue
        out.append(b.mirror() if len(out) % 3 == 2 else b)
    return out


def gen_kpk(n, seed, hold=False):
    rnd = random.Random(seed); out = []; tries = 0
    while len(out) < n and tries < 400000:
        tries += 1
        wk, bk = rnd.sample(range(64), 2)
        p = sq(rnd.randrange(1, 7), rnd.randrange(1, 5) if not hold else rnd.randrange(2, 6))
        if p in (wk, bk): continue
        b = board([(wk, 'K'), (p, 'P'), (bk, 'k')], chess.BLACK if hold else chess.WHITE)
        if not b: continue
        r = endtb.probe(b)
        if not r: continue
        res = [endtb.after(b, m) for m in b.legal_moves]
        if hold:
            keep = [x for x in res if x and x[0] == 0]
            if r[0] != 0 or not 1 <= len(keep) <= 2 or len(res) < 4: continue
            if any(b.is_capture(m) for m in b.legal_moves): continue      # taking the pawn at once is no draw to hold
        else:
            keep = [x for x in res if x and x[0] == 1]
            if r[0] != 1 or r[1] < 9 or not 1 <= len(keep) <= 2: continue
        out.append(b.mirror() if len(out) % 3 == 2 else b)
    return out


def gen_engine(kind, n, seed, make, ok, depth=20, plain=False, tries_max=400):
    """Positions from `make(rnd)` that Stockfish agrees with (`ok(score for the side to move, lines)`). plain: the
    ending is a technique, so nothing is there to take: no capture to start with and no piece left loose (calm), and
    Stockfish's line takes nothing in its first eight moves (a Lucena whose rook could take the other rook was won by
    taking it, which taught nothing about the Lucena)."""
    rnd = random.Random(seed); out = []; tries = 0
    while len(out) < n and tries < tries_max:
        tries += 1
        b = make(rnd)
        if not b or b.is_game_over() or any(x.epd() == b.epd() for x in out): continue
        if plain and not calm(b, loose=True): continue
        L = sf(b, depth)
        if plain and grabs(b, L[0][1][:8]): continue
        if ok(pov(L[0][0], b.turn), L): out.append(b.mirror() if len(out) % 3 == 2 else b)
    if len(out) < n: print(f'  {kind}: only {len(out)} of {n} after {tries} tries')
    return out


def gen_bare(n, seed, make):
    """Bare-king mates with two minor pieces: always a win, as long as no piece hangs and it isn't stalemate."""
    rnd = random.Random(seed); out = []
    while len(out) < n:
        b = make(rnd)
        if not b or b.is_game_over(): continue
        k = b.king(chess.BLACK)
        if any(b.is_attacked_by(chess.BLACK, s) and not b.is_attacked_by(chess.WHITE, s) for s in b.pieces(chess.BISHOP, chess.WHITE) | b.pieces(chess.KNIGHT, chess.WHITE)): continue
        out.append(b.mirror() if len(out) % 3 == 2 else b)
    return out


def make_outside(rnd):
    """An outside passed pawn: your edge pawn and three on the other wing against their two or three."""
    left = rnd.random() < .5
    a = 0 if left else 7
    mine = [sq(a, rnd.randrange(2, 4))] + [sq(f, 1 + rnd.randrange(0, 2)) for f in ([5, 6, 7] if left else [0, 1, 2])]
    theirs = [sq(f, 6 - rnd.randrange(0, 2)) for f in ([5, 6, 7] if left else [0, 1, 2])][:rnd.choice([2, 3])]
    wk = sq(rnd.randrange(2, 6), rnd.randrange(1, 4)); bk = sq(rnd.randrange(2, 6), rnd.randrange(4, 7))
    pcs = [(wk, 'K'), (bk, 'k')] + [(s, 'P') for s in mine] + [(s, 'p') for s in theirs]
    if len({s for s, _ in pcs}) < len(pcs): return None
    return board(pcs, chess.WHITE)


def make_rr(rnd):
    wk, r1, r2, bk = rnd.sample(range(64), 4)
    if edge(bk) or dist(wk, bk) < 3 or min(dist(r1, bk), dist(r2, bk)) < 2: return None
    return board([(wk, 'K'), (r1, 'R'), (r2, 'R'), (bk, 'k')], chess.WHITE)


def make_bb(rnd):
    wk, b1, b2, bk = rnd.sample(range(64), 4)
    light = lambda s: (chess.square_file(s) + chess.square_rank(s)) % 2
    if light(b1) == light(b2) or edge(bk) or dist(wk, bk) < 3 or min(dist(b1, bk), dist(b2, bk)) < 2: return None
    return board([(wk, 'K'), (b1, 'B'), (b2, 'B'), (bk, 'k')], chess.WHITE)


def make_bn(rnd):
    wk, bs, ns, bk = rnd.sample(range(64), 4)
    if edge(bk) or dist(wk, bk) < 3 or min(dist(bs, bk), dist(ns, bk)) < 2: return None
    return board([(wk, 'K'), (bs, 'B'), (ns, 'N'), (bk, 'k')], chess.WHITE)


def make_luc(rnd):
    f = rnd.randrange(1, 7)
    side = rnd.choice([-1, 1]) if 2 <= f <= 5 else (1 if f < 3 else -1)
    fk, fr = f + side * rnd.choice([2, 3]), f + side
    if not 0 <= fk <= 7: return None
    long = 0 if side > 0 else 7                     # their rook checks from the long side
    if abs(long - f) < 3: return None
    return board([(sq(f, 7), 'K'), (sq(f, 6), 'P'), (sq(fr, rnd.randrange(0, 2)), 'R'), (sq(fk, rnd.randrange(5, 7)), 'k'),
                  (sq(long, rnd.randrange(1, 3)), 'r')], chess.WHITE)


def make_phi(rnd):
    f = rnd.randrange(1, 7)
    wk = sq(min(7, max(0, f + rnd.choice([-1, 0, 1]))), 3)
    wr = sq(rnd.choice([x for x in range(8) if abs(x - f) >= 3]), 6)
    br = sq(rnd.choice([x for x in range(8) if abs(x - f) >= 3]), 5)
    if len({wk, wr, br, sq(f, 4), sq(f, 7)}) < 5: return None
    return board([(sq(f, 7), 'k'), (sq(f, 4), 'P'), (wk, 'K'), (wr, 'R'), (br, 'r')], chess.BLACK)


def make_cut(rnd):
    f = rnd.randrange(2, 6); pr = rnd.randrange(3, 5); side = rnd.choice([-1, 1])
    fk = f + side * rnd.choice([2, 3])
    if not 0 <= fk <= 7: return None
    wk = sq(f + rnd.choice([-1, 0]) * side, pr - 1)
    wr = sq(f + side, rnd.choice([0, 7]))
    bk = sq(fk, rnd.randrange(3, 7))
    br = sq(rnd.choice([x for x in range(8) if x not in (f, f + side, fk)]), rnd.choice([0, 1, 7]))
    if len({wk, wr, bk, br, sq(f, pr)}) < 5: return None
    return board([(wk, 'K'), (sq(f, pr), 'P'), (wr, 'R'), (bk, 'k'), (br, 'r')], chess.WHITE)


def make_qp(rnd):
    f = rnd.choice([1, 3, 4, 6])
    bk = sq(min(7, max(0, f + rnd.choice([-1, 1]))), rnd.randrange(0, 3))
    wq = rnd.randrange(64); wk = rnd.randrange(64)
    if dist(wk, sq(f, 0)) < 5 or len({bk, wq, wk, sq(f, 1)}) < 4: return None
    return board([(sq(f, 1), 'p'), (bk, 'k'), (wq, 'Q'), (wk, 'K')], chess.WHITE)


# ---------------------------------------------------------------- named mating patterns
def mate_n(v): return (MATE - v) // 100 if v > MATE - 5000 else None


def solve(b, depth=18):
    """(n, the moves that mate in n) for the quickest mate Stockfish finds, or (None, []): the best move, then a
    second search without it (a second move that mates as quickly is all that matters, not which)."""
    key = f'{b.epd()}|{depth}|solve'
    _used.add(key)
    if key not in _c:
        i1 = engine().analyse(b, chess.engine.Limit(depth=depth))
        n = mate_n(pov(num(i1['score']), b.turn)); sols = []
        if n:
            first = i1['pv'][0]; sols = [first.uci()]
            rest = [m for m in b.legal_moves if m != first]
            if rest:
                i2 = engine().analyse(b, chess.engine.Limit(depth=depth), root_moves=rest)
                if mate_n(pov(num(i2['score']), b.turn)) == n: sols.append(i2['pv'][0].uci())
        _c[key] = [n, sorted(sols)]
        if len(_c) % 50 == 0: save()
    return tuple(_c[key])


def turned(b):
    """The position, mirrored left to right, with the colours swapped, and both."""
    h = b.transform(chess.flip_horizontal)
    return [b.copy(), h, b.mirror(), h.mirror()]


def noise(b, rnd):
    """One to three pawns for each side on the ranks pawns stand on, three files or more from the king being mated."""
    k = b.king(not b.turn); kf = chess.square_file(k); bb = b.copy()
    for color in (chess.WHITE, chess.BLACK):
        ranks = (1, 2) if color == chess.WHITE else (6, 5)
        want = rnd.randint(1, 3)
        for _ in range(40):
            if not want: break
            f = rnd.randrange(8)
            if abs(f - kf) < 3: continue
            s = sq(f, rnd.choice(ranks))
            if bb.piece_at(s) or any(bb.piece_at(sq(f, r)) == chess.Piece(chess.PAWN, color) for r in range(8)): continue
            bb.set_piece_at(s, chess.Piece(chess.PAWN, color)); want -= 1
    return bb if bb.is_valid() and not bb.is_check() else None


def gen_pattern(kind, bases, n, seed):
    """From each base (a mate in one to three with one quickest first move): the base turned four ways, and two of each
    with pawns added, kept while Stockfish finds the same mate with the same one first move; then taken in turn, so
    the first n mix the bases and the turns."""
    rnd = random.Random(seed); lanes = []
    for fen in bases:
        b0 = chess.Board(fen); n0, s0 = solve(b0)
        assert b0.is_valid() and n0 and len(s0) == 1, (kind, fen, n0, s0)
        for b in turned(b0):
            lane = []
            for x in [b] + [noise(b, rnd) for _ in range(2)]:
                if x is None or any(o.epd() == x.epd() for l in lanes for o in l) or any(o.epd() == x.epd() for o in lane): continue
                nn, ss = solve(x)
                if nn == n0 and len(ss) == 1: lane.append(x)
            lanes.append(lane)
    out = []
    for k in range(max(len(l) for l in lanes)):
        out += [l[k] for l in lanes if k < len(l)]
    if len(out) < n: print(f'  {kind}: only {len(out)} of {n}')
    return out[:n]


# ---------------------------------------------------------------- the other new endings, checked move by move
def meaningful(b, goal, lo, hi, depth=18, shallow=None):
    """The best move's value is in [lo, hi] (for the player), some moves throw it away and some don't; for an ending to
    hold, a shallow search (what the page runs) agrees with the deep one about every move."""
    v0 = pov(sf(b, 12)[0][0], b.turn)
    if not lo - 150 <= v0 <= hi + 150: return False
    a = sfall(b, depth)
    if not a or not lo <= max(a.values()) <= hi: return False
    good = lambda v: v > -200 if goal == 'hold' else v >= 200
    ok = {u: good(v) for u, v in a.items()}
    if all(ok.values()) or not any(ok.values()): return False
    if shallow:
        a2 = sfall(b, shallow)
        if any(good(a2.get(u, -MATE)) != ok[u] for u in ok): return False
    return True


VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 100}


def calm(b, pawns=True, loose=False):
    """No check, and nothing of theirs to take for free or for less (a loose pawn too, unless pawns=False, where
    taking pawns is what the ending is about): the exercise is the ending, not a piece left hanging. loose: nothing to
    take at all, and no piece of the side to move left for the other side to take (a rook to save is a first move
    that teaches nothing)."""
    if b.is_check(): return False
    if loose and any(b.is_capture(m) for m in b.legal_moves): return False
    for m in b.legal_moves:
        v = b.piece_at(m.to_square)
        if v is None or (v.piece_type == chess.PAWN and not pawns): continue
        if not b.is_attacked_by(not b.turn, m.to_square) or VAL[v.piece_type] > VAL[b.piece_type_at(m.from_square)]: return False
    if loose:
        for s, p in b.piece_map().items():
            if p.color != b.turn or p.piece_type == chess.KING: continue
            att = [a for a in b.attackers(not p.color, s) if b.piece_type_at(a) != chess.KING or not b.is_attacked_by(p.color, s)]
            if att and (not b.is_attacked_by(p.color, s) or min(VAL[b.piece_type_at(a)] for a in att) < VAL[p.piece_type]): return False
    return True


def grabs(b, line):
    """Does this line take anything? (from the position b, both sides' moves)"""
    bb = b.copy()
    for u in line:
        m = chess.Move.from_uci(u)
        if m not in bb.legal_moves: return False
        if bb.is_capture(m): return True
        bb.push(m)
    return False


def gen_moves(kind, n, seed, make, goal, lo, hi, shallow=None, tries=1500, pawns=True, loose=False):
    rnd = random.Random(seed); out = []; t = 0
    while len(out) < n and t < tries:
        t += 1
        b = make(rnd)
        if not b or b.is_game_over() or not calm(b, pawns, loose) or any(x.epd() == b.epd() for x in out): continue
        if meaningful(b, goal, lo, hi, shallow=shallow): out.append(b.mirror() if len(out) % 3 == 2 else b)
    if len(out) < n: print(f'  {kind}: only {len(out)} of {n} after {t} tries')
    return out


def make_van(rnd):
    # your rook to place: theirs in front of its edge pawn on the sixth, their king near; yours on the far side
    wk = sq(rnd.randrange(1, 4), rnd.randrange(2, 6)); bk = sq(rnd.randrange(5, 8), rnd.randrange(5, 8))
    return board([(sq(0, 5), 'P'), (sq(0, 7), 'R'), (wk, 'K'), (bk, 'k'), (sq(rnd.randrange(2, 8), rnd.randrange(0, 8)), 'r')], chess.BLACK)


def make_ssd(rnd):
    # their pawn on the fifth or sixth with its king beside it; your king near the corner on the short side
    f = rnd.randrange(2, 6); r = rnd.choice([4, 5]); short = 1 if f >= 4 else -1
    wk = sq(f + rnd.choice([-1, 0, 1]), min(7, r + 1))
    bk = sq(min(7, max(0, f + short * rnd.choice([1, 2]))), rnd.choice([6, 7])); br = sq(0 if short > 0 else 7, rnd.randrange(0, 8))
    return board([(sq(f, r), 'P'), (wk, 'K'), (rnd.randrange(64), 'R'), (bk, 'k'), (br, 'r')], chess.BLACK)


def make_rp(rnd):
    f = rnd.randrange(1, 7); pr = rnd.randrange(1, 4)
    bk = sq(min(7, max(0, f + rnd.choice([-1, 0, 1]))), min(7, pr + rnd.choice([0, 1])))
    return board([(sq(f, pr), 'p'), (bk, 'k'), (rnd.randrange(64), 'R'), (rnd.randrange(64), 'K')], chess.WHITE)


def make_r7(rnd):
    wr = sq(rnd.randrange(0, 5), 6); br = sq(rnd.randrange(0, 8), rnd.choice([0, 1, 2, 7]))
    mine = [sq(f, rnd.choice([1, 2])) for f in (5, 6, 7)] + ([sq(0, rnd.choice([1, 2, 3]))] if rnd.random() < .5 else [])
    theirs = [sq(f, rnd.choice([5, 6])) for f in (5, 6, 7)] + ([sq(0, rnd.choice([5, 6]))] if rnd.random() < .5 else [])
    wk = sq(rnd.randrange(4, 8), rnd.randrange(0, 2)); bk = sq(rnd.randrange(4, 8), 7)
    return board([(wk, 'K'), (bk, 'k'), (wr, 'R'), (br, 'r')] + [(x, 'P') for x in mine] + [(x, 'p') for x in theirs], chess.WHITE)


def make_wb(rnd):
    # an edge pawn and the bishop that doesn't cover its corner; you to move with the lone king
    a = rnd.choice([0, 7]); p = sq(a, rnd.randrange(3, 6)); corner = sq(a, 7)
    light = lambda x: (chess.square_file(x) + chess.square_rank(x)) % 2 == 1
    bs = rnd.choice([x for x in range(64) if light(x) != light(corner) and x != p])
    return board([(p, 'P'), (bs, 'B'), (rnd.randrange(64), 'K'), (sq(rnd.randrange(8), rnd.randrange(4, 8)), 'k')], chess.BLACK)


def make_np(rnd):
    f = rnd.randrange(1, 7); pr = rnd.randrange(1, 3)
    bk = sq(min(7, max(0, f + rnd.choice([-1, 0, 1]))), pr + rnd.choice([0, 1, 2]))
    return board([(sq(f, pr), 'p'), (bk, 'k'), (rnd.randrange(64), 'N'), (rnd.randrange(64), 'K')], chess.WHITE)


def make_qpd(rnd):
    f = rnd.choice([0, 2, 5, 7]); bk = sq(min(7, max(0, f + rnd.choice([-1, 0, 1]))), rnd.randrange(0, 3))
    return board([(sq(f, 1), 'p'), (bk, 'k'), (rnd.randrange(64), 'Q'), (rnd.randrange(64), 'K')], chess.BLACK)


def make_qr(rnd):
    wk, wq, bk, br = rnd.sample(range(64), 4)
    if dist(wk, bk) > 3 or dist(br, bk) > 2: return None
    return board([(wk, 'K'), (wq, 'Q'), (bk, 'k'), (br, 'r')], chess.WHITE)


def make_con(rnd):
    f = rnd.randrange(1, 6); r = rnd.choice([4, 5])
    return board([(sq(f, r), 'P'), (sq(f + 1, r), 'P'), (rnd.randrange(64), 'K'), (rnd.randrange(64), 'k'), (rnd.randrange(64), 'r')], chess.WHITE)


def make_stm(rnd):
    a = rnd.choice([0, 7]); pr = rnd.randrange(1, 4)
    bk = sq(a + (1 if a == 0 else -1) * rnd.choice([0, 1]), rnd.randrange(0, pr + 1))
    return board([(sq(a, pr), 'p'), (bk, 'k'), (rnd.randrange(64), 'K'), (rnd.randrange(64), 'N')], chess.WHITE)


def make_pro(rnd):
    # your protected passed pawn on one wing; their extra pawn on the other
    f = rnd.choice([1, 2]); r = rnd.choice([3, 4]); pf = f + rnd.choice([-1, 1])
    mine = [sq(f, r), sq(pf, r - 1)] + [sq(x, rnd.choice([1, 2])) for x in rnd.sample([5, 6, 7], 2)]
    theirs = [sq(x, rnd.choice([5, 6])) for x in (5, 6, 7)]
    wk = sq(rnd.randrange(3, 8), rnd.randrange(0, 4)); bk = sq(rnd.randrange(0, 5), rnd.randrange(4, 8))
    return board([(wk, 'K'), (bk, 'k')] + [(x, 'P') for x in mine] + [(x, 'p') for x in theirs], chess.WHITE)


def make_tar(rnd):
    # your rook behind your passed edge pawn, theirs in front of it or on its back row; three pawns each on the other wing
    pr = rnd.choice([3, 4, 5]); wr = sq(0, rnd.randrange(0, pr)); br = sq(0, rnd.randrange(pr + 1, 8)) if rnd.random() < .7 else sq(rnd.randrange(1, 8), 7)
    mine = [sq(0, pr)] + [sq(f, rnd.choice([1, 2])) for f in (5, 6, 7)]
    theirs = [sq(f, rnd.choice([5, 6])) for f in (5, 6, 7)]
    wk = sq(rnd.randrange(4, 8), rnd.randrange(0, 3)); bk = sq(rnd.randrange(3, 8), rnd.randrange(5, 8))
    return board([(wk, 'K'), (bk, 'k'), (wr, 'R'), (br, 'r')] + [(x, 'P') for x in mine] + [(x, 'p') for x in theirs], chess.WHITE)


def gen_won(kind, n, seed, make, lo):
    """Positions Stockfish calls won (from lo, short of a mate it already sees), with no check on single moves."""
    rnd = random.Random(seed); out = []; t = 0
    while len(out) < n and t < 600:
        t += 1
        b = make(rnd)
        if not b or b.is_game_over() or not calm(b, pawns=False) or any(x.epd() == b.epd() for x in out): continue
        v = pov(sf(b, 12)[0][0], b.turn)
        if not lo - 150 <= v < 2000: continue
        v = pov(sf(b, 20)[0][0], b.turn)
        if lo <= v < MATE - 3000: out.append(b.mirror() if len(out) % 3 == 2 else b)
    if len(out) < n: print(f'  {kind}: only {len(out)} of {n}')
    return out


def gen_classic(kind, fens, n, goal, lo, hi, shift=0):
    """A few classic positions, turned four ways (and moved up to `shift` files along the board), kept while Stockfish
    agrees: the result in [lo, hi] for the player and some moves that throw it away."""
    out = []
    for fen in fens:
        b0 = chess.Board(fen)
        for d in range(shift + 1):
            pm = b0.piece_map()
            if any(chess.square_file(x) + d > 7 for x in pm): continue
            b = chess.Board(None)
            for x, p in pm.items(): b.set_piece_at(sq(chess.square_file(x) + d, chess.square_rank(x)), p)
            b.turn = b0.turn
            for x in turned(b):
                if x.is_valid() and not any(o.epd() == x.epd() for o in out) and meaningful(x, goal, lo, hi): out.append(x)
    if len(out) < n: print(f'  {kind}: only {len(out)} of {n}')
    return out[:n]


def gen_kpk_opp(n, seed):
    """King and pawn: the one winning move is a king move that takes the opposition, face to face or from afar."""
    rnd = random.Random(seed); out = []; t = 0
    while len(out) < n and t < 600000:
        t += 1
        wk, bk = rnd.sample(range(64), 2); p = sq(rnd.randrange(1, 7), rnd.randrange(1, 5))
        if p in (wk, bk): continue
        b = board([(wk, 'K'), (p, 'P'), (bk, 'k')], chess.WHITE)
        if not b: continue
        r = endtb.probe(b)
        if not r or r[0] != 1 or r[1] < 9 or b.legal_moves.count() < 5: continue
        wins = [m for m in b.legal_moves if (endtb.after(b, m) or (0,))[0] == 1]
        if len(wins) != 1 or b.piece_type_at(wins[0].from_square) != chess.KING: continue
        b.push(wins[0]); k1, k2 = b.king(chess.WHITE), b.king(chess.BLACK); b.pop()
        df, dr = abs(chess.square_file(k1) - chess.square_file(k2)), abs(chess.square_rank(k1) - chess.square_rank(k2))
        if not ((df == 0 and dr % 2 == 0) or (dr == 0 and df % 2 == 0)) or any(o.epd() == b.epd() for o in out): continue
        out.append(b.mirror() if len(out) % 3 == 2 else b)
    assert len(out) == n, ('opp', len(out))
    return out


def gen_kpk_edge(n, seed, one=False):
    """An edge pawn, you to move with the lone king: the draw is there, with one or two moves that keep it."""
    rnd = random.Random(seed); out = []; t = 0
    while len(out) < n and t < 600000:
        t += 1
        wk, bk = rnd.sample(range(64), 2); p = sq(rnd.choice([0, 7]), rnd.randrange(1, 6))
        if p in (wk, bk): continue
        b = board([(wk, 'K'), (p, 'P'), (bk, 'k')], chess.BLACK)
        if not b: continue
        r = endtb.probe(b)
        if not r or r[0] != 0 or b.legal_moves.count() < 5: continue
        keep = [m for m in b.legal_moves if (endtb.after(b, m) or (None,))[0] == 0]
        if not 1 <= len(keep) <= (1 if one else 2) or any(o.epd() == b.epd() for o in out): continue
        if any(b.is_capture(m) for m in b.legal_moves): continue      # taking the pawn at once is no draw to hold
        out.append(b.mirror() if len(out) % 3 == 2 else b)
    assert len(out) == n, ('edge', len(out))
    return out


def item(kind, i, b, **x):
    return dict(id=f'{kind}-{i + 1}', k=kind, fen=b.fen(), me='w' if b.turn == chess.WHITE else 'b', **x)


def kinds():
    K = {k['id']: k for k in E.KINDS}
    items = []; count = {}
    def add(kind, boards, v=False, **x):
        start = v
        for b in boards:
            i = count[kind] = count.get(kind, 0) + 1
            it = item(kind, i - 1, b, **x)
            if start: it['v'] = pov(sf(b)[0][0], b.turn)      # the value it starts from: the page lets a move drop to half of it
            if K[kind]['how'] in ('kqk', 'krk'):
                it['par'] = (endtb.probe(b)[1] + 1) // 2
            elif K[kind]['goal'] == 'mate':
                v = pov(sf(b)[0][0], b.turn)
                if v > MATE - 10000: it['par'] = (MATE - v) // 100
            items.append(it)
    add('q', gen_kxk('q', 'Q', 13, 19, 12, 11))
    add('r', gen_kxk('r', 'R', 21, 31, 12, 12))
    add('rr', gen_engine('rr', K['rr']['n'], 13, make_rr, lambda v, L: v > MATE - 2000))
    add('bb', gen_bare(K['bb']['n'], 14, make_bb))
    add('bn', gen_bare(K['bn']['n'], 15, make_bn))
    add('race', gen_engine('race', 4, 22, make_outside, lambda v, L: 400 <= v < MATE - 3000))
    add('kp', gen_kpk(12, 16))
    add('kpd', gen_kpk(10, 17, hold=True))
    add('luc', gen_engine('luc', 6, 18, make_luc, lambda v, L: v >= 500, plain=True, tries_max=1500))
    add('phi', gen_moves('phi', 6, 19, make_phi, 'hold', -60, 60, shallow=12, loose=True, tries=3000))
    add('cut', gen_engine('cut', 6, 20, make_cut, lambda v, L: v >= 400, plain=True, tries_max=1500))
    add('qp', gen_engine('qp', 6, 21, make_qp, lambda v, L: 500 <= v < MATE - 3000))
    # the kinds added later: named mates, then endings checked move by move (a later kind never shifts an earlier one)
    for kind, bases in E.PATTERNS.items():
        add(kind, gen_pattern(kind, bases, K[kind]['n'], 100 + sum(map(ord, kind))))
    add('opp', gen_kpk_opp(K['opp']['n'], 41))
    add('rpk', gen_kpk_edge(K['rpk']['n'], 42))
    add('tri', gen_classic('tri', E.VARIANTS['tri'], K['tri']['n'], 'win', 400, MATE, shift=4), v=True)
    add('reti', gen_classic('reti', E.VARIANTS['reti'], K['reti']['n'], 'hold', -60, 60))
    add('out', gen_won('out', K['out']['n'], 31, make_outside, 400), v=True)
    add('pro', gen_moves('pro', K['pro']['n'], 32, make_pro, 'win', 350, 2000, pawns=False), v=True)
    add('con', gen_moves('con', K['con']['n'], 33, make_con, 'queen', 400, MATE), v=True)
    add('tar', gen_moves('tar', K['tar']['n'], 34, make_tar, 'win', 250, 2000, pawns=False), v=True)
    add('van', gen_moves('van', K['van']['n'], 35, make_van, 'hold', -60, 60, shallow=12))
    add('ssd', gen_moves('ssd', K['ssd']['n'], 36, make_ssd, 'hold', -60, 60, shallow=12))
    add('rp', gen_moves('rp', K['rp']['n'], 37, make_rp, 'win', 400, 2000, tries=3000), v=True)
    add('r7', gen_moves('r7', K['r7']['n'], 38, make_r7, 'win', 250, 2000, pawns=False), v=True)
    add('wb', gen_moves('wb', K['wb']['n'], 39, make_wb, 'hold', -60, 60, shallow=12))
    add('np', gen_moves('np', K['np']['n'], 40, make_np, 'hold', -60, 60, shallow=12))
    add('stm', gen_moves('stm', K['stm']['n'], 43, make_stm, 'win', MATE - 900, MATE, tries=3000))
    add('qpd', gen_moves('qpd', K['qpd']['n'], 44, make_qpd, 'hold', -60, 60, shallow=12))
    add('qr', gen_moves('qr', K['qr']['n'], 45, make_qr, 'win', 400, MATE), v=True)
    for kind, fens in E.FIXED.items():
        keep = []
        for fen in fens:
            b = chess.Board(fen); assert b.is_valid(), fen
            v = pov(sf(b)[0][0], b.turn)
            if v >= WIN: keep.append(b)
            else: print(f'  {kind}: left out {fen} ({v})')
        add(kind, keep)
    for i, g in enumerate(E.MINE):
        b = chess.Board(g['fen']); assert b.is_valid(), g['fen']
        it = item('mine', i, b, src=g['key'], why=g['why'])
        it['v'] = pov(sf(b)[0][0], b.turn)
        items.append(it)
    items += gen_puzzles()
    for it in items:
        k = K[it['k']]
        if k.get('hold') and it.get('goal', k['goal']) == 'hold': it['hold'] = k['hold']
        add_line(it, k)
        # how hard it is, on the lichess puzzle scale: a position from the database has its own rating; the others take
        # their kind's, and a mate takes more for every move it needs
        if 'r' not in it: it['r'] = k.get('r', 1200) + (250 * (it['par'] - 1) if k['how'] == 'mate' and it.get('par') else 0)
    return items


# ---------------------------------------------------------------- positions from the lichess puzzle database
PUZ = paths.ROOT / 'data' / 'endings' / 'puzzles.json'
KEEP = {'pzz': 6, 'pzr': 6, 'pzk': 5, 'pzm': 4, 'pzq': 4}      # in each band of ratings, after the checks; a mate kind: 3
BANDS = [(400, 900), (900, 1200), (1200, 1500), (1500, 1800), (1800, 2100), (2100, 2500)]


def gen_puzzles():
    """The positions pipeline/lichess_endings.py picked, kept when Stockfish agrees: a mate in exactly the moves of the
    solution with one first move; a win where the solution's first move keeps it; a hold (the ones the database calls
    equal) where it keeps the draw, some moves throw it away, and a shallow search judges every move as a deep one
    does. A game from one ends when the solution has been played through (pz), its replies the game's own while the
    player follows it; pt is what the position is about, from its themes."""
    out = []; per = {}
    for x in json.load(open(PUZ)):
        k, band = x['k'], x['band']
        if per.get((k, band), 0) >= KEEP.get(k, 3): continue
        b = chess.Board(x['fen']); b.push_uci(x['moves'][0]); sol = x['moves'][1:]
        if not b.is_valid() or b.is_game_over(): continue
        mine = (len(sol) + 1) // 2
        if k in KEEP:
            goal = 'hold' if 'equality' in x['themes'] else 'win'
            if goal == 'hold':
                if not meaningful(b, goal, -60, 60, shallow=12) or not sfall(b, 18).get(sol[0], -MATE) >= -199: continue
                it = dict(goal='hold', hold=8)
            else:
                v0 = pov(sf(b, 20)[0][0], b.turn); bb = b.copy(); bb.push_uci(sol[0]); v1 = pov(sf(bb, 18)[0][0], b.turn)
                if v0 < 250 or v1 < max(200, min(v0, 2000) / 2): continue
                it = dict(v=v0)
        else:
            n, sols = solve(b)
            if n != mine or sols != [sol[0]]: continue
            it = dict(goal='mate', how='mate')
        per[(k, band)] = per.get((k, band), 0) + 1
        it.update(id=f"{k}-l{x['id']}", k=k, fen=b.fen(), me='w' if b.turn == chess.WHITE else 'b', r=x['r'], par=mine, sol=sol, pz=1)
        pt = point(x['themes'], k)
        if pt: it['pt'] = pt
        out.append(it)
    short = sorted((k, i) for k in sorted({x['k'] for x in json.load(open(PUZ))}) for i in range(len(BANDS)) if per.get((k, i), 0) < KEEP.get(k, 3))
    if short: print('  puzzles short of their count in', short)
    return out


def add_line(it, K):
    """The line Show me how plays, where the build can work it out, and the par it sets: the method a person uses for
    the queen and rook mates (so par is reachable by following it), the quickest promotion for king and pawn, the
    holding moves for a draw, Stockfish's line to the mate against a lone king and for a named mate. A position from
    the database has its solution. ex: why each move of yours in the line is played, a letter each (E.WHY)."""
    if 'sol' in it: return
    how, goal = it.get('how', K['how']), it.get('goal', K['goal'])
    b = chess.Board(it['fen'])
    if how in ('kqk', 'krk') or (how == 'kpk' and goal == 'queen'):
        line = table_line(it['fen']); it['sol'] = line; it['par'] = (len(line) + 1) // 2
    elif how == 'kpk' and goal == 'hold':
        it['sol'] = hold_line(it['fen'], it.get('hold') or K.get('hold') or 8)
    elif how == 'bare':
        try: line = sf_line(it['fen'])
        except AssertionError: return
        it['sol'] = line; it['par'] = max(it.get('par') or 0, (len(line) + 1) // 2)
    elif how == 'mate' and it.get('par'):
        line = sf(b)[0][1][:2 * it['par'] - 1]; bb = b.copy()
        for u in line: bb.push_uci(u)
        if bb.is_checkmate(): it['sol'] = line
    if 'sol' in it and how in ('kqk', 'krk', 'kpk', 'bare'): it['ex'] = why_codes(it['fen'], it['sol'], how)


# ---------------------------------------------------------------- why each move of a line is played
def key_squares(p, color):
    """The squares that win for the stronger king, whoever is to move: two rows in front of a pawn on its own half,
    the two rows in front from the fifth row on; for an edge pawn, the two squares beside its last two."""
    f, r = chess.square_file(p), chess.square_rank(p)
    if color == chess.BLACK: r = 7 - r
    if f in (0, 7): rows, files = (6, 7), [1 if f == 0 else 6]
    else: rows, files = ((r + 2,) if r <= 3 else (r + 1, r + 2)), [f - 1, f, f + 1]
    out = set()
    for rr in rows:
        if rr > 7: continue
        for ff in files: out.add(sq(ff, rr if color == chess.WHITE else 7 - rr))
    return out


def opposed(b):
    """Do the kings face each other on a file or a row, an odd number of squares between them, with the side to move to
    give way?"""
    a, c = b.king(chess.WHITE), b.king(chess.BLACK)
    fa, ra, fc, rc = chess.square_file(a), chess.square_rank(a), chess.square_file(c), chess.square_rank(c)
    return (fa == fc and abs(ra - rc) in (2, 4, 6)) or (ra == rc and abs(fa - fc) in (2, 4, 6))


def why_one(b, m, how, me):
    b.push(m); mate, check = b.is_checkmate(), b.is_check(); after = b.copy(); b.pop()
    if mate: return 'm'
    king = b.piece_type_at(m.from_square) == chess.KING
    if how in ('kqk', 'krk'):
        a0, a1 = box(b, me), box(after, me)
        if king:
            t = b.copy(); t.turn = not me; t.ep_square = None
            return 'z' if t.legal_moves.count() <= 1 and edge(b.king(not me)) else 'k'
        return 'c' if check else 'b' if a1 < a0 else 'w'
    if how == 'bare':
        return 'c' if check else 'k' if king else 'B'
    # king and pawn
    pawns = list(b.pieces(chess.PAWN, me))
    if pawns:                                                      # the side with the pawn
        p = pawns[0]
        if m.promotion: return 'Q'
        if not king:
            q = m.to_square; mk, tk = after.king(me), after.king(not me)
            last = sq(chess.square_file(q), 7 if me == chess.WHITE else 0)
            if chess.square_distance(tk, last) > abs(chess.square_rank(last) - chess.square_rank(q)): return 'r'   # outside the square
            if chess.square_distance(mk, q) == 1: return 'g'
            ahead = (chess.square_rank(mk) - chess.square_rank(q)) * (1 if me == chess.WHITE else -1) >= 1 and abs(chess.square_file(mk) - chess.square_file(q)) <= 1
            return 'p' if ahead else 'P'
        if m.to_square in key_squares(p, me): return 'y'
        if opposed(after): return 'o'
        if (chess.square_rank(m.to_square) - chess.square_rank(p)) * (1 if me == chess.WHITE else -1) >= 1: return 'f'
        return 'k'
    if b.is_capture(m): return 'X'                                  # the defender
    p = next(iter(b.pieces(chess.PAWN, not me)), None)
    if p is None: return 'K'
    if opposed(after): return 'O'
    if chess.square_file(m.to_square) == chess.square_file(p) and (chess.square_rank(m.to_square) - chess.square_rank(p)) * (1 if me == chess.BLACK else -1) > 0: return 'F'
    if chess.square_file(p) in (0, 7):
        corner = sq(chess.square_file(p), 7 if me == chess.BLACK else 0)
        if chess.square_distance(m.to_square, corner) < chess.square_distance(m.from_square, corner): return 'C'
    return 'K'


def why_codes(fen, line, how):
    """One letter for each move of yours in the line (the side to move at the start): why it is played."""
    b = chess.Board(fen); me = b.turn; out = []
    for u in line:
        m = chess.Move.from_uci(u)
        if b.turn == me: out.append(why_one(b, m, how, me))
        b.push(m)
    return ''.join(out)


def point(themes, k):
    """What a position from the database is about: the first of its themes E.THEMES has words for, else the kind's."""
    for t, words in E.THEMES:
        if t in themes: return words
    return E.POINT.get(k)


def hold_line(fen, n):
    """Holding a king and pawn draw for n moves: the drawing move that keeps the king nearest the square in front of
    the pawn (then the corner it runs to); for the other side, the move that leaves the fewest drawing answers."""
    b = chess.Board(fen); me = b.turn; out = []
    while not b.is_game_over() and len(out) < 2 * n:
        ms = list(b.legal_moves)
        if b.turn == me:
            p = next(iter(b.pieces(chess.PAWN, not me)), None)
            front = None if p is None else chess.square(chess.square_file(p), min(7, max(0, chess.square_rank(p) + (1 if not me else -1))))
            draws = [m for m in ms if (endtb.after(b, m) or (None,))[0] == 0]
            if not draws: break
            m = min(draws, key=lambda m: (dist(m.to_square, front) if front is not None else 0, m.uci()))
        else:
            def left(m):
                b.push(m); k = sum(1 for x in b.legal_moves if (endtb.after(b, x) or (None,))[0] == 0); b.pop(); return k
            m = min(ms, key=lambda m: (left(m), m.uci()))
        out.append(m.uci()); b.push(m)
    return out


# ---------------------------------------------------------------- the checkpoint: every legal move judged
def outcome(b, m, me):
    """What a move that isn't the answer does: [their reply, what follows]. stale: stalemate; mated: their reply mates;
    lose, draw: where it leaves you; less: still good, but not what was asked."""
    b.push(m)
    try:
        if b.is_stalemate(): return [None, 'stale']
        if b.is_insufficient_material(): return [None, 'draw']
        r = endtb.probe(b)
        if r is not None:
            reply = defend_move(b) if r[0] == -1 else best_table(b)
            v = -r[0]
        else:
            L = sf(b, 18)
            reply = chess.Move.from_uci(L[0][1][0]) if L[0][1] else None
            s = pov(L[0][0], me)
            v = 1 if s >= WIN else -1 if s <= -WIN else 0
            if reply is not None:
                b.push(reply); mated = b.is_checkmate(); b.pop()
                if mated: return [reply.uci(), 'mated']
        return [reply.uci() if reply else None, 'less' if v == 1 else 'lose' if v == -1 else 'draw']
    finally:
        b.pop()


def best_table(b):
    """The table's best move for the side to move: the quickest win, else a move that keeps the draw."""
    best = None
    for m in b.legal_moves:
        r = endtb.after(b, m)
        key = (0 if r and r[0] == 1 else 1 if r and r[0] == 0 else 2, (r[1] or 0) if r and r[0] == 1 else 0, 0 if b.is_capture(m) else 1)
        if best is None or key < best[0]: best = (key, m)
    return best[1]


def judge(fen, ask, hold=False, only=None, keep=False):
    """The moves that answer the question, and what every other legal move runs into. only: the answers narrowed by
    hand to the move the question is about (the others that still win count as 'less'). keep: by Stockfish any move
    that keeps the win answers (within 2 of the best, or +5 at least: good_move's rule), for a question whose answer is
    given by hand."""
    b = chess.Board(fen); me = b.turn; ok = []; vals = {}
    mn = re.search(r'mate in (two|three|four)', ask)
    mateN = {'two': 2, 'three': 3, 'four': 4}[mn.group(1)] if mn else None
    mate1 = 'Find the mate' in ask and not mateN
    first = 'first move of the mate' in ask
    r0 = endtb.probe(b)
    for m in b.legal_moves:
        b.push(m); mate = b.is_checkmate(); b.pop()
        if mate1: vals[m] = MATE if mate else 0; continue
        if r0 is not None:
            r = endtb.after(b, m)
            vals[m] = (1 if r and r[0] == 1 else 0 if r and r[0] == 0 else -1) * (1000 - (r[1] or 0) if r and r[0] == 1 else 1000)
        else:
            b.push(m); L = sf(b, 18); b.pop()
            vals[m] = pov(L[0][0], me)
    top = max(vals.values())
    if mate1: ok = [m for m, v in vals.items() if v == MATE]
    elif mateN: ok = [m for m, v in vals.items() if v >= MATE - 100 * (mateN - 1)]
    elif first: ok = [m for m, v in vals.items() if v >= top > MATE - 5000]
    elif hold: ok = [m for m, v in vals.items() if v >= -DRAWN]
    elif r0 is not None: ok = [m for m, v in vals.items() if v > 0]
    elif keep: ok = [m for m, v in vals.items() if v >= WIN and (v >= top - 200 or v >= 500)]
    else: ok = [m for m, v in vals.items() if v >= WIN and v >= top - (150 if top < MATE - 10000 else 10 ** 9)]
    if only: ok = [m for m in ok if m.uci() in only]
    assert ok, ('no answer', fen)
    bad = {m.uci(): outcome(b, m, me) for m in b.legal_moves if m not in ok}
    return dict(fen=fen, me='w' if me == chess.WHITE else 'b', ask=ask, ok=sorted(m.uci() for m in ok), bad=bad)


WHOLE = {'mate': 'The whole mate', 'win': 'The whole win', 'hold': 'The whole draw'}


def walk_keeps(b, m, goal):
    """Does this move of yours keep what the line is about? A mate: by the exact tables, with no piece left to be taken.
    A win or a draw: by the king and pawn table (a pawn that queens: by the queen's), or by Stockfish where no table
    reaches."""
    if goal == 'mate': return method.after(b, m) is not None and method.step(b, m)[0] != 'x'
    if endtb.which(b):
        r = endtb.after(b, m)
        if r is None:      # the pawn queens
            b.push(m); r2 = endtb.probe(b); st = b.is_stalemate(); b.pop()
            return goal == 'win' and not st and r2 is not None and r2[0] == -1
        return r[0] == (1 if goal == 'win' else 0)
    return good_move(b, m)


def walk_ends(b, me, goal):
    """A line taught a step at a time ends where its name says: in mate, with the pawn queened or the position won, or
    in a draw (stalemate, nothing left to win with, or level by Stockfish)."""
    if goal == 'mate': return b.is_checkmate()
    if goal == 'hold': return b.is_stalemate() or b.is_insufficient_material() or (not b.is_game_over() and not endtb.which(b) and abs(sf(b)[0][0]) <= DRAWN)
    w = endtb.which(b)
    return bool(w and w[0] in ('kqk', 'krk') and endtb.probe(b)[0] == -1) or (not w and not b.is_game_over() and pov(sf(b)[0][0], me) >= WIN)


MINP = 3      # a step's practice: at least this many of your moves (a shorter step starts its practice earlier in the line)


def prac_bad(b, u, goal, caged):
    """What every other legal move of yours runs into at one point of a step's practice, where u is the line's move:
    {move: [their reply, why]}. less: as good as the line's move, so not a slip (the step plays another one); mate or
    held: it ends the ending as well as the line's move; slower: still a mate, but two moves slower or more, or the
    mate in one let go; out: the same, and the box opens; stale; draw: the mate or the win let go (the reply shows how);
    lose; mated. A mate by the exact tables (two pieces too), king and pawn by its table, the rest by Stockfish."""
    me = b.turn; line = chess.Move.from_uci(u); assert line in b.legal_moves, (b.fen(), u); out = {}
    hold = goal == 'hold'
    if goal == 'mate':
        ref = method.after(b, line); assert ref is not None, ('the line\'s move throws the mate away', b.fen(), u)
        for m in b.legal_moves:
            if m == line: continue
            v = method.after(b, m); lt = method.step(b, m)[0] if caged and v else None
            b.push(m)
            try:
                if b.is_checkmate(): r = [None, 'mate']
                elif b.is_stalemate(): r = [None, 'stale']
                elif v is None:
                    cap = next((x for x in b.legal_moves if b.is_capture(x)), None)
                    r = [(cap or method.defend(b)).uci(), 'draw']
                elif ref and v - ref <= 2: r = [None, 'less']
                else: r = [method.defend(b).uci(), 'out' if lt == 'g' else 'slower']
            finally: b.pop()
            out[m.uci()] = r
        return out
    if endtb.which(b):        # king and pawn, by its table (after a promotion, the queen's or rook's)
        for m in b.legal_moves:
            if m == line: continue
            b.push(m)
            try:
                if b.is_checkmate(): out[m.uci()] = [None, 'mate']; continue
                if b.is_stalemate() or b.is_insufficient_material(): out[m.uci()] = [None, 'held' if hold else 'stale' if b.is_stalemate() else 'draw']; continue
                r = endtb.probe(b); v = -r[0] if r else 0                 # for you, once their king is to move
                if v == (0 if hold else 1) or (hold and v > 0): out[m.uci()] = [None, 'less']; continue
                reply = defend_move(b) if r and r[0] == -1 else best_table(b)
                out[m.uci()] = [reply.uci(), 'lose' if v < 0 else 'draw']
            finally: b.pop()
        return out
    for m in b.legal_moves:      # a rook ending: Stockfish's judgment of every move (good_move's rule), and its answer
        if m == line: continue
        good = good_move(b, m)
        b.push(m)
        try:
            if b.is_checkmate(): out[m.uci()] = [None, 'mate']; continue
            if b.is_stalemate() or b.is_insufficient_material(): out[m.uci()] = [None, 'held'] if hold else [None, 'stale' if b.is_stalemate() else 'draw']; continue
            if good: out[m.uci()] = [None, 'less']; continue
            L = sf(b, 14); reply = L[0][1][0] if L[0][1] else None; v = pov(L[0][0], me)
            mated = False
            if reply:
                b.push(chess.Move.from_uci(reply)); mated = b.is_checkmate(); b.pop()
            out[m.uci()] = [reply, 'mated' if mated else 'lose' if hold or v <= -WIN else 'draw']
        finally: b.pop()
    return out


NOTATION = re.compile(r'\b[a-h][1-8]\b|\b[KQRBN]x?[a-h][1-8]\b|O-O')      # (no square names in what a player reads)
NUMW = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8}
SQ = set(chess.SQUARE_NAMES)


def next_squares(b, me):
    """How many squares the lone king could step to if it were its move (the first ring of its cage; the page draws them)."""
    k = b.king(not me); t = b.copy(stack=False); t.remove_piece_at(k)
    return sum(1 for d in chess.SquareSet(chess.BB_KING_ATTACKS[k]) if not t.is_attacked_by(me, d) and not t.piece_at(d))


def their_replies(b):
    """Every reply of the lone king with the moves to the mate after it (by the exact tables), the longest first."""
    out = []
    for m in b.legal_moves:
        b.push(m); r = method.probe(b); v = r[0] if r else None; b.pop()
        assert v is not None, ('a reply the tables call a draw', b.fen(), m.uci())
        out.append(((v + 1) // 2, m))
    return sorted(out, key=lambda x: -x[0])


def walk_note(b, r, note, where):
    """What a note on their king's move claims is on the board: "its only square" (and a king with one square is said
    to have one), and "N moves sooner" (some other square of it is mated exactly that much sooner, by the tables)."""
    n = b.legal_moves.count()
    assert ('only square' in note) == (n == 1), ('the note and the squares their king had', where, r, n, note)
    mt = re.search(r'\b(' + '|'.join(NUMW) + r') moves? sooner', note)
    if mt:
        rep = their_replies(b); mine = next(v for v, m in rep if m.uci() == r)
        assert any(mine - v == NUMW[mt.group(1)] for v, m in rep), ('no square of theirs is mated that much sooner', where, r, [(m.uci(), v) for v, m in rep], note)
    assert not NOTATION.search(note), ('notation in a note', where, note)


def walk_show(sh, where):
    """The squares a move's picture rings and the arrows it draws: every one a square of the board and a colour the board has."""
    if sh is None: return None
    for c in sh.get('circles', []): assert c[:2] in SQ and c[2:] in ('g', 'r', 'y', 'b'), (where, c)
    for a in sh.get('arrows', []): assert a[:2] in SQ and a[2:4] in SQ and a[4:] in ('g', 'r', 'y', 'b'), (where, a)
    assert set(sh) <= {'circles', 'arrows'}, (where, sh)
    return sh


def said(t, alone=False):
    """A reason as it is read: {braces} hold what belongs to a step being watched ({watched|alone}: the words for the
    step played alone in its place), where the picture's rings and arrows are on the board."""
    out = re.sub(r'\{([^{}|]*)(?:\|([^{}]*))?\}', lambda m: (m.group(2) or '') if alone else m.group(1), t)
    assert '{' not in out and '}' not in out and '|' not in out, t
    return re.sub(r'  +', ' ', out).strip()


def make_walk(U):
    """An ending taught a step at a time (a unit's `walk`): the whole of it is one line written by hand, cut into its
    steps. goal: a mate (the default), a win or a draw to hold. Every move of yours is checked (walk_keeps), the line
    has to end where its goal says (walk_ends), and each move has its reason, written for it. Out come the lines to
    play along, one for each step, each with its practice (`prac`: the step played alone from where it starts, or
    earlier in the line when it has fewer than MINP moves of yours, with every other move judged at each of them,
    prac_bad), and then the whole line with every move under the name of its step. A step's id is its own (`id`, else
    its number), so a record of it stays with it. cg, for a mate: the squares their king can reach, before the line and
    after each move of yours (the page draws the same cage itself: tests/cage_check.mjs holds the two to each other).

    What a step may add (bishop and knight does): `tag`, the rule of the method each move of yours follows; `opp`, why
    their king went where it went, a note for each of its moves (walk_note checks what it claims); `show`, the squares
    and arrows drawn with a move of yours. The walk's cage='step' writes `ns` in place of cg: how many squares their
    king can step to (the page draws those). defence='longest': every move of their king is a longest defence by the
    tables, and the build stops on one that isn't. A step with its own `fen` is a side line (what else their king can
    do at some point): it is no part of the whole line, has to end in a position the whole line has, and from its
    second move on their king defends the longest there too."""
    W = U['walk']; b = chess.Board(W['fen']); assert b.is_valid(), W['fen']
    goal = W.get('goal', 'mate')
    me = b.turn; side = 'w' if me == chess.WHITE else 'b'; out = []; n = len(W['steps'])
    caged = goal == 'mate' and W.get('cage', True) is True      # False where the cage says nothing; 'step': their king's next squares in its place
    stepsq = W.get('cage') == 'step'; longest = W.get('defence') == 'longest'
    assert not (stepsq or longest) or goal == 'mate', U['id']
    allm = []; alls = []; at = []; allc = [len(method.cage(b, me)[0])] if caged else []; alln = [next_squares(b, me)] if stepsq else []
    allt = []; allo = []; allw = []
    fens = [b.fen()]; bounds = []
    extra = {} if goal == 'mate' else {'goal': goal}
    ids = [S.get('id', f's{k + 1}') for k, S in enumerate(W['steps'])]
    assert len(set(ids)) == n, ('a step id used twice', U['id'])
    has = lambda key: any(key in S for S in W['steps'])
    for key in ('tag', 'opp', 'show'): assert all(key in S for S in W['steps']) or not has(key), ('every step has it or none', U['id'], key)

    def play(bb, S, k, side_line):
        """A step's moves on its board, each checked: (fen before, moves, cage sizes, next-square counts, every fen)."""
        fen0 = bb.fen(); moves = S['moves'].split(); cg = [len(method.cage(bb, me)[0])] if caged else []; ns = [next_squares(bb, me)] if stepsq else []; fs = [fen0]
        mine = (len(moves) + 1) // 2; where = (U['id'], S['h'])
        assert len(S['say']) == mine, ('a reason for every move of yours', *where)
        assert len(moves) % 2 == 0 or (k == n - 1 and not side_line), ('a step ends on their move', *where)
        if 'tag' in S: assert len(S['tag']) == mine, ('a rule for every move of yours', *where)
        if 'show' in S: assert len(S['show']) == mine, ('a picture, or None, for every move of yours', *where); [walk_show(x, where) for x in S['show']]
        if 'opp' in S: assert len(S['opp']) == len(moves) // 2, ('a note for every move of theirs', *where)
        for t in S['say'] + S.get('tag', []) + [S['h'], S['rule']]: assert not NOTATION.search(t), ('notation in a step', *where, t)
        for t in S['say']: assert not re.search(r'ringed|arrow', said(t, True)), ('a reason for the step played alone names a picture', *where, t)
        for j, u in enumerate(moves):
            m = chess.Move.from_uci(u); assert m in bb.legal_moves, (*where, u)
            if bb.turn == me:
                assert walk_keeps(bb, m, goal), ('the move throws it away', *where, u)
                if caged: cg.append(method.step(bb, m)[2])
            else:
                if longest and not (side_line and j == 1):
                    rep = their_replies(bb); assert next(v for v, x in rep if x == m) == rep[0][0], ('their king has a longer defence', *where, u, [(x.uci(), v) for v, x in rep])
                if 'opp' in S: walk_note(bb, u, S['opp'][j // 2], where)
            bb.push(m); fs.append(bb.fen())
            if stepsq and bb.turn != me: ns.append(next_squares(bb, me))
        return fen0, moves, cg, ns, fs

    def line_of(k, S, fen0, moves, cg, ns):
        return dict(id=f"{U['id']}-{ids[k]}", name=S['h'], rule=S['rule'], step=[k + 1, n], fen=fen0, me=side, moves=moves, say=[said(t) for t in S['say']], **extra,
                    **({'cg': cg} if caged else {}), **({'ns': ns} if stepsq else {}), **({key: S[key] for key in ('tag', 'opp', 'show') if key in S}), **({'side': 1} if 'fen' in S else {}))

    sides = []
    for k, S in enumerate(W['steps']):
        if 'fen' in S: out.append(None); bounds.append(None); sides.append(k); continue
        fen0, moves, cg, ns, fs = play(b, S, k, False); fens += fs[1:]
        out.append(line_of(k, S, fen0, moves, cg, ns))
        bounds.append((len(allm), len(allm) + len(moves)))
        mine = len(S['say'])
        allm += moves; alls += S['say']; at += [k] * mine; allc += cg[1:]; alln += ns[1:]      # (alls: the reasons as written, braces and all)
        allt += S.get('tag', [''] * mine); allo += S.get('opp', []) + [''] * (mine - len(S.get('opp', []))); allw += S.get('show', [None] * mine)
    assert walk_ends(b, me, goal), ('the line does not end where its goal says', U['id'], goal)

    def practice(fen, moves, says, opps, tags):
        """A step played alone from `fen`: its moves, the reason for each of yours, and every other move of yours judged."""
        bb = chess.Board(fen); asks = []; fs = [fen]
        for j, u in enumerate(moves):
            if j % 2 == 0: asks.append(prac_bad(bb.copy(), u, goal, caged))
            bb.push(chess.Move.from_uci(u)); fs.append(bb.fen())
        P = dict(fen=fen, moves=moves, say=[said(t, True) for t in says], asks=asks, **({'opp': opps} if opps is not None else {}), **({'tag': tags} if tags is not None else {}))
        if goal == 'mate':      # sl: the most plies the line's own moves here give away against the quickest mate (once a move leaves the line, the page allows that and two more)
            P['sl'] = max(method.after(x, chess.Move.from_uci(moves[j])) - min(v for v in (method.after(x, m) for m in x.legal_moves) if v is not None)
                          for j in range(0, len(moves), 2) for x in [chess.Board(fs[j])])
        return P

    for k, bd in enumerate(bounds):
        if bd is None: continue
        f, t = bd; s0 = f
        while (t - s0 + 1) // 2 < MINP and s0 > 0: s0 -= 2      # (the line starts with your move, and every step with one)
        nmine = (t - s0 + 1) // 2
        out[k]['prac'] = practice(fens[s0], allm[s0:t], alls[s0 // 2:s0 // 2 + nmine], allo[s0 // 2:s0 // 2 + nmine] if has('opp') else None, allt[s0 // 2:s0 // 2 + nmine] if has('tag') else None)
    main = {chess.Board(f).board_fen() + (' w' if chess.Board(f).turn else ' b') for f in fens}
    for k in sides:      # a side line: its own start, on the whole line's road again at its end
        S = W['steps'][k]; bb = chess.Board(S['fen']); assert bb.is_valid() and bb.turn == me, (U['id'], S['h'])
        assert bb.board_fen() + (' w' if bb.turn else ' b') in main, ('a side line starts from a position of the whole line', U['id'], S['h'])
        fen0, moves, cg, ns, fs = play(bb, S, k, True)
        assert bb.board_fen() + (' w' if bb.turn else ' b') in main, ('a side line ends in a position of the whole line', U['id'], S['h'], bb.fen())
        assert (len(moves) + 1) // 2 >= MINP, ('a side line is long enough to play alone', U['id'], S['h'])
        out[k] = line_of(k, S, fen0, moves, cg, ns)
        out[k]['prac'] = practice(fen0, moves, S['say'], S.get('opp') if has('opp') else None, S.get('tag') if has('tag') else None)
    out.append(dict(id=f"{U['id']}-all", name=WHOLE[goal], fen=W['fen'], me=side, moves=allm, say=[said(t) for t in alls], at=at,
                    steps=[S['h'] for S in W['steps']], rules=[S['rule'] for S in W['steps']], **extra, **({'cg': allc} if caged else {}), **({'ns': alln} if stepsq else {}),
                    **({'opp': allo} if has('opp') else {}), **({'tag': allt} if has('tag') else {}), **({'show': allw} if has('show') else {})))
    return out


def unit_lines(U):
    if 'walk' in U:
        key = hashlib.sha1(json.dumps(U['walk'], sort_keys=True).encode()).hexdigest()[:16]
        return tb(f"walk4|{U['id']}|{key}", lambda: make_walk(U))
    out = []
    for k, a in enumerate(U['along']):
        fen = a.get('fen')
        if a.get('gen') == 'kpk-demo': fen = '8/8/8/4k3/8/3K4/4P3/8 w - - 0 1'
        b = chess.Board(fen); assert b.is_valid(), fen
        how = None
        if a.get('method'): moves = table_line(fen); how = (endtb.which(b) or ('',))[0]
        elif a.get('sfline'): moves = sf_line(fen); how = 'bare' if len(b.piece_map()) <= 4 else None
        elif a.get('pv'): moves = sf(b, 24)[0][1][:a['pv']]
        else:
            moves = a['moves'].split()
            bb = b.copy()
            for u in moves: m = chess.Move.from_uci(u); assert m in bb.legal_moves, (fen, u); bb.push(m)
            v = pov(sf(bb)[0][0], b.turn)
            assert v >= WIN, ('the line given by hand is not won at its end', fen, v)
        out.append(dict(id=f"{U['id']}-a{k + 1}", fen=b.fen(), me='w' if b.turn == chess.WHITE else 'b', moves=moves))
        if how in ('kqk', 'krk', 'kpk', 'bare'): out[-1]['ex'] = why_codes(b.fen(), moves, how)
    return out


def sf_line(fen, plies=140):
    """Stockfish's line for both sides to the mate (the tables once only three pieces are left). The side that mates
    never goes back to a position the line has had: of Stockfish's four best moves, the first that doesn't."""
    b = chess.Board(fen); out = []; me = b.turn; seen = {b.board_fen() + str(b.turn)}
    while not b.is_game_over() and len(out) < plies:
        r = endtb.probe(b)
        if r is not None: m = best_table(b) if r[0] >= 0 else defend_move(b)
        elif b.turn == me:
            for _, pv in sf(b, 20, 4):
                m = chess.Move.from_uci(pv[0]); b.push(m); k = b.board_fen() + str(b.turn); b.pop()
                if k not in seen: break
        else: m = chess.Move.from_uci(sf(b, 20)[0][1][0])
        out.append(m.uci()); b.push(m); seen.add(b.board_fen() + str(b.turn))
    assert b.is_checkmate(), ('the line did not mate', fen, len(out))
    return out


def good_move(b, m):
    """Is m as good as the position allows: the same result by the tables, or by Stockfish (a mate kept, a win kept
    within 2 or at +5 and more, a draw kept)?"""
    if endtb.which(b):
        res = lambda x: (endtb.after(b, x) or (0,))[0]
        return res(m) == max(res(x) for x in b.legal_moves)
    k = method.kind_of(b)
    if k and k[0] in ('kbbk', 'kbnk', 'krrk') and f'{b.epd()}|18|all' not in _c:      # a mate with two pieces: the move keeps the mate
        return tb(f'good|{b.epd()}|{m.uci()}', lambda: method.after(b, m) is not None)
    a = sfall(b, 18); v = a[m.uci()]; top = max(a.values())
    if top > MATE - 5000: return v > MATE - 5000
    if top >= WIN: return v >= WIN and (v >= top - 200 or v >= 500)       # a win kept: within 2 of the best, or +5 at least
    if top >= -DRAWN: return v >= -DRAWN
    return v >= top - 100


def slide(s):
    """A picture to learn from, checked: a legal position, squares and colours, and the first green arrow, when it is a
    move for the side to move, one that keeps what the position has."""
    b = chess.Board(s['fen']); assert b.is_valid(), s['fen']
    for a in s.get('arrows', []) + s.get('circles', []):
        chess.parse_square(a[:2]); assert a[-1] in 'grby', a
    g = [a for a in s.get('arrows', []) if a[-1] == 'g']
    if g:
        m = chess.Move.from_uci(g[0][:4])
        if m in b.legal_moves: assert good_move(b, m), ('a green arrow that throws something away', s['fen'], g[0])
    return dict(fen=s['fen'], me=s.get('me', 'w'), arrows=s.get('arrows', []), circles=s.get('circles', []), h=s['h'], t=s['t'])


def unit_slides(U, ideas=None):
    """A unit's pictures: its own, or a kind's idea pictures where it names a kind."""
    out = []
    for s in U['slides']:
        out += ideas[s] if isinstance(s, str) else [slide(s)]
    return out


def whole_item(U, L):
    """The whole line of a unit taught a step at a time, as the first ending to win alone: its start, judged like any
    position of the unit's first kind, with the line as its solution (Show me how plays it with the steps' reasons, and
    a hint names the step a move of it belongs to: at). Its id carries the walk's `v` once the line has changed."""
    K = {k['id']: k for k in E.KINDS}[U['kinds'][0]]
    mine = sum(1 for k in range(len(L['moves'])) if k % 2 == 0)
    it = dict(id=f"{U['id']}-whole{U['walk'].get('v', '')}", k=K['id'], fen=L['fen'], me=L['me'], whole=U['id'], sol=L['moves'], say=L['say'], at=L['at'], par=mine, r=K.get('r', 1200))
    for key in ('opp', 'tag', 'show', 'ns'):      # what a step may add: a note on each of their moves, the rule each of yours follows, what is ringed
        if key in L: it[key] = L[key]
    if U['walk'].get('defence') == 'longest': it['def'] = 1      # their king's moves in the line are its best: the page answers with them while the line is followed
    if K.get('hold'): it['hold'] = max(K['hold'], mine)
    return it


def main():
    items = kinds()
    ideas = {K['id']: [slide(x) for x in K.get('idea', [])] for K in E.KINDS}
    units = []
    for U in E.UNITS + E.LIB:
        M = U.get('mine') or {}
        along = unit_lines(U)
        if 'walk' in U:      # the whole line is not played along: its start is the first ending to win alone
            items.append(whole_item(U, along[-1])); along = along[:-1]
        u = dict(id=U['id'], title=U['title'], why=U['why'], kinds=U['kinds'], need=U['need'], slides=unit_slides(U, ideas),
                 along=along, **({'lib': True} if U in E.LIB else {}))
        if U.get('was'):      # a unit written again: the steps and the whole line it had (done, they keep it passed)
            u['was'] = dict(a=[f"{U['id']}-{x}" for x in U['was']['steps']], w=f"{U['id']}-whole{U['was']['whole']}")
            assert not set(u['was']['a']) & {l['id'] for l in along} and u['was']['w'] != f"{U['id']}-whole{U['walk'].get('v', '')}", ('an old id used again', U['id'])
        if M:      # the house player's own: a line under the title, pictures after the unit's, a question after its last step's practice
            u['mine'] = dict(why=M.get('why', U['why']), slides=[slide(x) for x in M.get('slides', [])])
            mt = [judge(t['fen'], t['ask'], only=t.get('ok')) for t in M.get('tries', [])]
            for j, t in enumerate(mt): t['id'] = f"{U['id']}-m{j + 1}"
            if mt: u['mine']['tries'] = mt
        units.append(u)
    assert not set(E.GONE) & {u['id'] for u in units}, 'a unit that was taken out keeps its id to itself'
    kinds_out = []
    for K in E.KINDS:
        k = {x: v for x, v in K.items() if x not in ('n', 'idea')}
        if ideas[K['id']]: k['idea'] = ideas[K['id']]
        kinds_out.append(k)
    data = dict(kinds=kinds_out, items=items, units=units, why=E.WHY, gone=E.GONE)
    OUT.write_text(json.dumps(data, separators=(',', ':')))
    global FULL
    FULL = True
    from collections import Counter
    print('items', dict(Counter(i['k'] for i in items)), '| units', len(units),
          '| lines', sum(len(u['along']) for u in units), '|', len(OUT.read_text()), 'bytes')


FULL = False

if __name__ == '__main__':
    code = 0
    try: main()
    except BaseException:
        import traceback; traceback.print_exc(); code = 1     # os._exit below would swallow it otherwise
    finally:
        save(full=FULL)
        if _eng: _eng.quit()
        os._exit(code)
