"""The method the mates against a lone king are taught by, and the lines that follow it.

One method for every one of them (queen, rook, two rooks, two bishops, bishop and knight). The cage is the squares the
lone king can still walk to: start from its square and step a king's step at a time onto squares your pieces neither
stand on nor attack. Every turn the player asks the same questions, in this order, and plays the first yes:

  m  Is there a mate? Play it.
  s  Is a piece of mine attacked, with nothing guarding it? Save it: move it far along its line, or guard it.
  b  Can a move make the cage smaller? Play the one that leaves it smallest. (c: with a check.)
  k  Can my king come a step closer, with the cage kept shut? Come closer.
  w  Otherwise wait: a piece move that keeps the cage as it is. Their king has to step, and the cage shrinks next turn.
     (a: the piece that waits is the one that checks next: it gets ready.)

and two things a move must never do: leave a piece where their king can take it, and leave their king no move while
it is not in check (stalemate). A move that lets the cage grow is the last resort (g, "regroup").

The questions alone are a person's rule of thumb, not a proof, so the lines the page shows are checked against exact
tables (pipeline/endtables.mjs for a queen or a rook, pipeline/endtables4.mjs for two pieces): of the moves that still
mate about as fast as the fastest (`SLACK` plies more at the most, and never more than `BUDGET` over a whole line),
the line plays the one the questions pick. So every move shown is one the method gives, and none of them is a slow
or a losing one. The other side defends as long as it can.

app/endings.js has the same cage and the same questions (Cage, in the page): it names the step of every move of a
line and of every move a player makes in guided practice. tests/method_check.mjs holds the two to each other.
"""
import chess
import paths
import endtb

TB4 = paths.DATA / 'endings' / 'tb4'
SLACK = 8           # plies a method move may be slower than the quickest mate
BUDGET = 24         # and over a whole line
_T4 = {}


def kind_of(b):
    """('kqk' | 'krk' | 'kbbk' | 'kbnk' | 'krrk', strong colour, [its pieces' squares in table order]) or None."""
    pm = b.piece_map()
    for strong in (chess.WHITE, chess.BLACK):
        mine = sorted((p.piece_type, s) for s, p in pm.items() if p.color == strong and p.piece_type != chess.KING)
        theirs = [p for p in pm.values() if p.color != strong and p.piece_type != chess.KING]
        if theirs or not mine: continue
        types = [t for t, _ in mine]
        name = {(chess.QUEEN,): 'kqk', (chess.ROOK,): 'krk', (chess.BISHOP, chess.BISHOP): 'kbbk', (chess.KNIGHT, chess.BISHOP): 'kbnk', (chess.ROOK, chess.ROOK): 'krrk'}.get(tuple(types))
        if not name: return None
        sq = [s for _, s in mine]
        if name == 'kbnk': sq = sq[::-1]                       # the bishop, then the knight
        return name, strong, sq
    return None


def _t4(name):
    if name not in _T4:
        f = TB4 / (name + '.bin')
        _T4[name] = f.read_bytes() if f.exists() else None
    return _T4[name]


def have(name):
    return name in ('kqk', 'krk') or _t4(name) is not None


def probe(b):
    """Plies to mate for the side with the pieces: (n, 'win') when it is to move, (n, 'lost') when the lone king is;
    None for a draw (or a rook left to be taken)."""
    k = kind_of(b)
    if not k: return None
    name, strong, sq = k
    if name in ('kqk', 'krk'):
        r = endtb.probe(b)
        return None if not r or not r[0] else (r[1], 'win' if r[0] > 0 else 'lost')
    T = _t4(name); assert T is not None, f'{name}: run node pipeline/endtables4.mjs'
    wk, bk = b.king(strong), b.king(not strong)
    if strong == chess.BLACK: wk, bk, sq = chess.square_mirror(wk), chess.square_mirror(bk), [chess.square_mirror(s) for s in sq]
    stm = 0 if b.turn == strong else 1
    v = T[((((wk * 64 + sq[0]) * 64 + sq[1]) * 64 + bk) * 2) + stm]
    return (v - 1, 'win' if stm == 0 else 'lost') if v else None


def after(b, m):
    """Plies to mate once m is played (the lone king to move), or None when m throws the mate away."""
    b.push(m)
    try:
        if b.is_checkmate(): return 0
        if b.is_stalemate(): return None
        r = probe(b)
        return r[0] if r and r[1] == 'lost' else None
    finally:
        b.pop()


# ---------------------------------------------------------------- the cage
def cage(b, strong):
    """(the squares the lone king can stand on or walk to; a piece of yours it could take on the way, or None).

    Your pieces stand still. A square is shut when one of them stands on it guarded, or attacks it (through the lone
    king itself: stepping back along a line it is checked on is no way out). Its own square counts unless it is in
    check there."""
    lone = not strong; k0 = b.king(lone)
    t = b.copy(stack=False); t.remove_piece_at(k0)
    seen = set() if t.is_attacked_by(strong, k0) else {k0}; todo = [k0]; hang = None
    while todo:
        s = todo.pop()
        for d in chess.SquareSet(chess.BB_KING_ATTACKS[s]):
            if d in seen or d == k0: continue
            if t.is_attacked_by(strong, d): continue          # attacked, or one of your pieces that is guarded
            p = t.piece_at(d)
            if p:                                              # one of yours with nothing guarding it
                if hang is None or (chess.square_distance(d, k0), d) < (chess.square_distance(hang, k0), hang): hang = d
                continue
            seen.add(d); todo.append(d)
    return seen, hang


def loose(b, strong):
    """A piece of yours their king stands next to with nothing guarding it, or None."""
    k = b.king(not strong)
    for d in chess.SquareSet(chess.BB_KING_ATTACKS[k]):
        p = b.piece_at(d)
        if p and p.color == strong and p.piece_type != chess.KING and not b.is_attacked_by(strong, d): return d
    return None


def step(b, m):
    """What a move of the side with the pieces is, by the questions: (letter, cage before, cage after).

    m mate; x a move the method never plays (stalemate, or a piece left to be taken); s a piece saved; c a check that
    leaves the cage no bigger; b the cage smaller; k the king a step closer with the cage no bigger; w any other move
    that keeps the cage; g the cage bigger."""
    strong = b.turn
    c0, _ = cage(b, strong); at = loose(b, strong)
    king = b.piece_type_at(m.from_square) == chess.KING
    d0 = chess.square_distance(b.king(strong), b.king(not strong))
    b.push(m)
    try:
        if b.is_checkmate(): return 'm', len(c0), 0
        c1, _ = cage(b, strong); d1 = chess.square_distance(b.king(strong), b.king(not strong))
        if b.is_stalemate() or loose(b, strong) is not None: return 'x', len(c0), len(c1)
        if at is not None: return 's', len(c0), len(c1)
        if len(c1) > len(c0): return 'g', len(c0), len(c1)
        if b.is_check(): return 'c', len(c0), len(c1)
        if len(c1) < len(c0): return 'b', len(c0), len(c1)
        return ('k' if king and d1 < d0 else 'w'), len(c0), len(c1)
    finally:
        b.pop()


# what a move costs beyond the plies it adds to the mate: a waiting move is worth playing a cage-shrinking move three
# plies slower to avoid, a move that opens the cage seven, a piece put in the king's reach three
COST = {'m': -100, 's': 0, 'b': 0, 'c': 0, 'k': 1, 'w': 2, 'g': 20}
RISK = 6


def risky(b, strong):
    """After your move: can their king step next to a piece of yours that nothing guards? (It would have to be saved
    next turn: a move wasted.)"""
    loose_ = [s for s, p in b.piece_map().items() if p.color == strong and p.piece_type != chess.KING and not b.is_attacked_by(strong, s)]
    if not loose_: return False
    return any(chess.square_distance(m.to_square, s) <= 1 for m in b.legal_moves for s in loose_)


def pick(b, seen, slack):
    """The move the questions give: (move, letter, cage before, cage after, plies it costs over the quickest mate).

    Every move that keeps the mate within `slack` plies of the quickest is weighed: the plies it adds, and what kind
    of move it is (COST). So the quickest mate is played when it is a yes to one of the questions, and a move that
    shrinks the cage or brings the king up is played instead of a quicker one that only waits or opens the cage.
    A slower move never goes back to a position the line has had."""
    strong = b.turn; opt = None; cands = []
    for m in b.legal_moves:
        d = after(b, m)
        if d is None: continue
        st, c0, c1 = step(b, m)
        if st == 'x': continue
        b.push(m); key = b.board_fen() + str(b.turn); rk = risky(b, strong); dk = chess.square_distance(b.king(strong), b.king(not strong)); b.pop()
        opt = d if opt is None else min(opt, d)
        cands.append((m, d, key, st, c0, c1, rk, dk))
    # a quickest move is always allowed (the mate comes closer, so nothing can go round in a circle); a slower one
    # only within the slack and never back to a position the line has had
    ok = [x for x in cands if x[1] == opt or (x[1] - opt <= slack and x[2] not in seen)]
    # the least cost; then the smallest cage, the kings closest, and a fixed order for the rest
    best = min(ok, key=lambda x: (x[1] - opt + COST[x[3]] + (RISK if x[6] else 0), x[5], x[7], x[0].uci()))
    return best[0], best[3], best[4], best[5], best[1] - opt


def defend(b):
    """The longest defence; among equals the move toward the middle, away from the corner the mate is in."""
    best = None
    for m in b.legal_moves:
        b.push(m)
        r = probe(b); d = r[0] if r and r[1] == 'win' else 10 ** 6       # a draw is the best defence of all
        b.pop()
        f, rk = chess.square_file(m.to_square), chess.square_rank(m.to_square)
        key = (d, -max(abs(3.5 - f), abs(3.5 - rk)), -m.to_square)
        if best is None or key > best[0]: best = (key, m)
    return best[1]


def line(fen, plies=160):
    """A line by the method from fen (the side with the pieces to move) to the mate: (moves, a letter for each of your
    moves, the cage before and after each). The other side defends as long as it can."""
    b = chess.Board(fen); strong = b.turn; out = []; ex = ''; cages = []
    seen = {b.board_fen() + str(b.turn)}; spare = BUDGET
    while not b.is_game_over() and len(out) < plies:
        if b.turn == strong:
            m, st, c0, c1, cost = pick(b, seen, min(SLACK, spare)); spare -= cost
            ex += st; cages.append((c0, c1))
        else: m = defend(b)
        out.append(m.uci()); b.push(m); seen.add(b.board_fen() + str(b.turn))
    assert b.is_checkmate(), ('the line did not mate', fen, len(out))
    return out, ready(fen, out, ex), cages


def ready(fen, moves, ex):
    """A waiting move (w) by the piece that gives the next check or the mate, one or two of your moves later, is that
    piece getting ready (a): it steps onto the line it will check from."""
    b = chess.Board(fen); mine = []
    for k, u in enumerate(moves):
        m = chess.Move.from_uci(u)
        if k % 2 == 0: b.push(m); mine.append((m, b.is_check())); continue
        b.push(m)
    out = list(ex)
    for i, c in enumerate(ex):
        if c != 'w': continue
        sq = mine[i][0].to_square
        for j in (i + 1, i + 2):
            if j >= len(mine): break
            if mine[j][0].from_square == sq:
                if mine[j][1]: out[i] = 'a'
                break
    return ''.join(out)
