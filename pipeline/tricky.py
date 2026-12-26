"""The move that does best against what club players answer. An authoring aid for pipeline/draft.py, not part of the
build.

The engine's best move is best against the best reply. A club player's opponent seldom finds that reply, so where
several moves are sound the one to play is the one whose usual answers go wrong most. For a position:
  - the candidates are the engine's best few moves, the setup's own moves and the move players pick most, each kept
    only if it is within `tol` centipawns of the engine's best (sound enough: about half a pawn, no more);
  - a candidate's practical value is the chance of winning after it, averaged over the other side's replies by how
    often players of that level make them (the Maia odds of pipeline/expand.py), each reply answered by the engine's
    best move for you (lichess's win chance from the centipawns);
  - the pick is the best practical value, less a little for what the move gives up against best play, plus a little
    for a move of the setup (one order to remember).
trap(b, path, san) says what a move sets: the replies players make that lose a pawn and a half or more.

Everything asked of the engines is kept in draft.py's cache and expand.py's, so a second run needs neither."""
import math
import chess
import draft
import expand as X


def win(cp):
    """lichess's win chance (0-100) for the side the centipawns are for."""
    cp = max(-1500, min(1500, cp))
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)


def replies(path, pmin=0.04, kmax=6):
    hs = X.human(path)
    out = [(s, p) for s, p in hs if p >= pmin][:kmax] or hs[:1]
    tot = sum(p for _, p in out) or 1
    return [(s, p / tot) for s, p in out]


def after(b, path, san, depth=13):
    """[(reply, its share, centipawns for you after your best answer)] for the replies players make to san."""
    a = b.copy(); a.push_san(san); p2 = (path + ' ' + san).strip(); out = []
    if a.is_game_over(): return out
    for s, p in replies(p2):
        c = a.copy(); c.push_san(s)
        if c.is_checkmate(): v = -10000
        elif c.is_game_over(): v = 0
        else: v = draft.best(c, depth, 1)[0][1]
        out.append((s, p, v))
    return out


def practical(b, path, san, depth=13, deep=False):
    """The chance of winning after san against the replies players make. deep: a move further, so a trap that takes two
    moves to spring counts: after each reply your best answer, then their usual replies to that."""
    a = b.copy(); a.push_san(san)
    if a.is_checkmate(): return 100.0
    if a.is_game_over(): return 50.0
    rs = after(b, path, san, depth)
    if not rs: return 50.0
    if not deep: return sum(p * win(v) for _, p, v in rs)
    tot = 0.0; p1 = (path + ' ' + san).strip()
    for s, p, v in rs:
        c = a.copy(); c.push_san(s)
        if c.is_game_over() or abs(v) >= 500: tot += p * win(v); continue
        m = draft.best(c, depth, 1)[0][0]
        tot += p * practical(c, p1 + ' ' + s, m, depth, False)
    return tot


def trap(b, path, san, depth=13, drop=150, pmin=0.06):
    """The replies players make to san that cost them `drop` centipawns or more against the best reply: [(reply, share, loss)]."""
    rs = after(b, path, san, depth)
    if not rs: return []
    base = min(v for _, _, v in rs)          # what you have against the best of the replies players make
    return [(s, p, v - base) for s, p, v in rs if p >= pmin and v - base >= drop and v >= 120]


def pick(b, path, setup=(), tol=50, n=4, depth=15, rdepth=13, give=0.06, bonus=1.5, margin=1.2, deep=False):
    """(san, why, table) for the side to move: the pick, and every candidate as (san, centipawns, practical, score).
    setup: the setup's next move, if it has one here. why: 'setup', 'engine' (its best move), 'trick' (another move that
    does better against what players answer) or 'human' (already winning: the good move players find)."""
    top = draft.best(b, depth, n); best = top[0][1]
    legal = {b.san(m) for m in b.legal_moves}
    pool = {s: v for s, v in top if best - v <= tol}
    hs = [s for s, _ in X.human(path)[:2] if s in legal]
    for s in [s for s in setup if s in legal] + hs[:1]:
        if s in pool: continue
        v = draft.value(b, s, depth)
        if best - v <= tol: pool[s] = v
    if len(pool) == 1: return top[0][0], 'engine', [(top[0][0], best, None, None)]
    if best >= 9000: return top[0][0], 'engine', [(top[0][0], best, None, None)]      # a mate: the quickest one
    if best >= 300:                             # won already: no trick needed, the good move a player finds
        s = next((h for h in hs if h in pool and best - pool[h] <= 40), top[0][0])
        return s, ('engine' if s == top[0][0] else 'human'), [(s, pool[s], None, None)]
    rows = []
    for s, v in pool.items():
        pr = practical(b, path, s, rdepth, deep)
        rows.append((s, v, pr, pr - give * (best - v) + (bonus if s in setup else 0)))
    rows.sort(key=lambda r: -r[3]); sc = {r[0]: r[3] for r in rows}
    pref = next((s for s in setup if s in pool), top[0][0])    # the move to play unless another does clearly better
    s = rows[0][0] if rows[0][3] - sc[pref] >= margin else pref
    return s, ('setup' if s in setup else 'engine' if s == top[0][0] else 'trick'), rows
