"""Lines that stop while the opening is still going on are played on. Part of both book builds.

A line as written often ends when the pieces are out. From there it is continued, two moves at a time:
  the other side plays the reply a player at this level picks most often (the Maia odds of pipeline/expand.py),
  your side plays, in this order,
    1. a move fixed by hand for that exact path (`FIXED` in content/deepen_fixes.py),
    2. the move the book already plays from that position, in any line you can hold together with this one
       (one position, one move),
    3. the move a player would find (pipeline/natural.py): of the moves within a few points of win chance of the
       engine's best, a capture that wins a piece or more, else taking back, else the move players pick most often.
       The engine's own first choice is often a quiet move no one would play or remember, where an obvious move wins
       as well (a pawn push that uncovers an attack on the queen, taking back before the in-between move).
A line never comes back to a position it has had. It goes on until the line is MIN plies long and the next step is not a forced or only move (a capture to take back, or a
position where the second-best move is ONLY centipawns worse), and never past MAX plies. One thing keeps it going past
both: your king still in the middle with the other side's queen on the board and nothing decided. A line is not over
before you have castled (pipeline/playable.py): it goes on for CAPK plies more at most, and never past MAXK. A line
that still has its king in the middle then is one for a hand to look at (pipeline/lint_playable.py lists it). Left alone: a line that
already ends with a won game, a mate, or on the other side's move (a line that shows a mistake on purpose), and a stem,
a line whose last position other lines go on from (a lesson on the first three moves is not played on into one of the
openings that follow it).

The result for every line is kept in data/cache/deepen_cache.json, keyed by the side and the line's written moves, so a
rebuild reads it and needs no engine; a new or changed line needs Stockfish and the Maia weights once (pipeline/draft.py's
engine and cache do the work). `KEEP` in content/deepen_fixes.py lists lines that stay as written.

    apply(lessons, me, parts, packs)      in a build: puts the longer paths in place
    python3 pipeline/deepen.py            a report: how many lines grew and by how much
"""
import json
import chess
import paths
import packs as PK
import expand as X
import natural as NAT
import playable as PL

CACHE = paths.CACHE / 'deepen_cache.json'
MIN, MAX, WIN, ONLY, DEPTH, PV = 18, 26, 350, 70, 15, 4
MAXK, CAPK = 32, 14           # a line whose king is still in the middle goes on (playable.py): CAPK plies past where it
                              # would have ended, and never past MAXK
BEFORE = f'{MIN}.{MAX}.{WIN}.{ONLY}.nat{NAT.DELTA:g}'      # the key from before a line had to see your king castled
RULES = f'{BEFORE}.k{MAXK}.{CAPK}.c{PL.CASTLE:g}.p{PL.VERSION}'   # part of every cache key: other limits or another way to pick, other lines
_c = json.load(open(CACHE)) if CACHE.exists() else {}
_dirty = False

try:
    import deepen_fixes as F
except ImportError:                                    # no hand fixes yet
    class F: FIXED, REPLY, KEEP = {}, {}, set()


def board_of(path):
    b = chess.Board()
    for s in path.split(): b.push_san(s)
    return b


def _best(b):
    import draft
    return draft.best(b, DEPTH, PV)


_fx = None
def _fixed_at():
    """FIXED by position: a move fixed for one path holds for every order of moves that reaches the same position."""
    global _fx
    if _fx is None: _fx = {board_of(p).epd(): san for p, san in F.FIXED.items()}
    return _fx


def choose(b, path, exclude=()):
    """Your move from a position the book has no move for yet (rule 3): what a player would find among the good moves,
    castling as soon as it is one of them and nothing odd in front of an uncastled king (pipeline/playable.py)."""
    return PL.pick(b, path, exclude=exclude)[0]


class Seen:
    """The move the book plays from a position, for the lines a player can hold together: a line of one pack never
    takes its move from another pack of the same slot."""
    def __init__(self): self.d = {}
    def add(self, epd, ctx, san): self.d.setdefault(epd, []).append((ctx, san))
    def drop(self, epd, ctx, san):
        if (ctx, san) in self.d.get(epd, []): self.d[epd].remove((ctx, san))
    def get(self, epd, ctx):
        for c, san in self.d.get(epd, []):
            if PK.together(c, ctx): return san
        return None


def extension(path, me, ctx, seen, seed=()):
    """The moves to add to a line that ends at `path` (your move was the last one). `seed`: moves added to it before
    that stand as they are (a line worked out before a line had to see your king castled is played on from its end:
    what a player has learnt of it does not change)."""
    toks = path.split(); b = board_of(path); out = list(seed)
    if b.turn == me or b.is_game_over(): return out          # ends on the other side's move, or the game is over

    def stand():
        """The board after the line so far, every position it has had, and whether its last move was forcing."""
        w = chess.Board(); had = {w.epd()}
        for s in toks + out: w.push_san(s); had.add(w.epd())
        last = w.pop(); f = w.is_capture(last) or w.gives_check(last); w.push(last)
        return w, had, f
    b, been, forcing = stand()
    def circles(san):
        b.push_san(san); r = b.epd() in been; b.pop(); return r
    made = []                 # your moves added here: (position, move), one for every pair in `out`
    barred = {}               # position -> moves that led back to it: not played there again
    late = 0                  # plies added only because your king was still in the middle
    while True:
        n = len(toks) + len(out); cur = ' '.join(toks + out)
        if b.is_game_over(): break
        mine = -_best(b)[0][1]                                # the position for your side, the other side to move
        # your king still in the middle, their queen on, nothing decided: the line is not over (CAPK plies more at most)
        hold = PL.in_middle(b, me) and not PL.decided(b, me, mine) and late < CAPK and n < MAXK
        won = mine >= WIN and n >= 8 and not forcing          # won already: nothing left to learn by heart
        if (n >= MAX or won) and not hold: break
        over = n >= MAX or won                                # past here only for the king's sake
        if not out and mine <= -200: break                    # a line that shows what goes wrong stays as written
        hs = X.human(cur)
        opp = F.REPLY.get(cur) or (hs[0][0] if hs else None)
        if not opp: break
        mo = b.parse_san(opp); cap = b.is_capture(mo)
        b.push(mo)
        if b.is_game_over(): b.pop(); break
        nxt = cur + ' ' + opp; epd = b.epd(); legal = {b.san(m) for m in b.legal_moves}
        if epd in been:
            # the line has come back to a position it has had. If you chose a move there among the moves added here, that
            # move led nowhere: the line goes back to that turn and another move is tried. One position, one move.
            k = next((i for i, (e, _) in enumerate(made) if e == epd), None)
            if k is None: b.pop(); break                      # a position of the line as written: it ends before that
            barred.setdefault(epd, set()).add(made[k][1])
            for e, s in made[k:]: seen.drop(e, ctx, s)
            del made[k:]; del out[len(seed) + 2 * k:]
            b, been, forcing = stand()
            continue
        bar = barred.get(epd, ())
        known = F.FIXED.get(nxt) or _fixed_at().get(epd) or seen.get(epd, ctx)
        if known in legal and (known in bar or circles(known)): known = None      # the book's move here leads back: play on instead
        if n >= MIN and not forcing and not cap and known is None and not bar:
            top = _best(b)
            if len(top) < 2 or top[0][1] - top[1][1] < ONLY:  # nothing forced comes next: the line can end here
                if not hold: b.pop(); break
                over = True
        san = known if known in legal else choose(b, nxt)
        if san in bar or circles(san):                        # a move that only repeats: the natural one that goes somewhere new
            top = NAT.candidates(b, nxt); bad = {s for s, _ in top if s in bar or circles(s)}
            san = choose(b, nxt, bad); v = dict(top).get(san)
            if san is None or v is None or top[0][1] - v > 150: b.pop(); break      # repeating is all there is: the line ends before it
        m = b.parse_san(san); forcing = b.is_capture(m) or b.gives_check(m)
        been.add(epd); seen.add(epd, ctx, san); made.append((epd, san)); b.push(m); been.add(b.epd()); out += [opp, san]
        if over: late += 2
    return out


def standing(path, ext, me):
    """(the moves of an answer worked out before playable.py that stand, whether the line has to be played on from
    them). They stand up to a move of yours that a player would not make in front of an uncastled king (a king walk, a
    rook leaving its corner, the g- or h-pawn sent up the board); the line is played on when something was cut or when
    it ends with your king in the middle, the other queen on and nothing decided."""
    toks = path.split(); b = board_of(path)
    if b.turn == me or not ext: keep = list(ext)
    else:
        keep = []; w = b.copy()
        for k in range(0, len(ext) - 1, 2):
            w.push_san(ext[k]); m = w.parse_san(ext[k + 1])
            if PL.odd(w, m, PL.shares(' '.join(toks + ext[:k + 1]))) in ('king', 'rook', 'storm'): break
            w.push(m); keep += ext[k:k + 2]
    if len(keep) < len(ext): return keep, True
    b = board_of(' '.join(toks + keep))
    if b.turn == me or b.is_game_over() or not PL.in_middle(b, me): return keep, False
    mine = sum(1 for k in range(len(toks) + len(keep)) if (k % 2 == 0) == (me == chess.WHITE))
    if mine < 8 and not keep: return keep, False               # a short line as written: it was left alone, and still is
    if PL.decided(b, me, -_best(b)[0][1]): return keep, False     # decided: nothing left to learn by heart
    return keep, True


def stale(path, ext):
    """A kept answer that a hand fix has overtaken, or one that walks in a circle: it is worked out again."""
    if F.REPLY.get(path) and not ext: return True
    b = chess.Board(); been = {b.epd()}; toks = path.split(); fx = _fixed_at()
    for s in toks: b.push_san(s); been.add(b.epd())
    for k, s in enumerate(ext):
        cur = ' '.join(toks + ext[:k])
        if k % 2 == 0:
            if F.REPLY.get(cur) not in (None, s): return True               # the other side's move was set by hand since
        else:
            want = F.FIXED.get(cur) or fx.get(b.epd())
            if want and want != s: return True                              # yours was
        b.push_san(s)
        if b.epd() in been: return True
        been.add(b.epd())
    return False


def contexts(lessons, parts, packs):
    """lesson id -> what has to be picked for its pack to be in play ({slot: pack}, see packs.need), or None for a
    lesson outside the slots (it goes with every pack)."""
    part_ch = {p['id']: p['ch'] for p in parts}
    ch_ctx = {ch: PK.need(packs, slot, pk) for slot, P in (packs or {}).items() for pk, chs in P['packs'].items() for ch in chs}
    return {l['id']: ch_ctx.get(part_ch.get(l['part'])) for l in lessons}


def apply(lessons, me, parts, packs, quiet=False):
    """Put the longer paths in place (lessons are changed where they stand). Returns {line id: plies added}."""
    global _dirty
    side = chess.WHITE if me == 'w' else chess.BLACK
    ctx = contexts(lessons, parts, packs); seen = Seen(); todo = []; grew = {}
    lines = [(l['id'], l['id'], l['path'], None) for l in lessons] + [(l['id'], a[0], a[2], k) for l in lessons for k, a in enumerate(l['alts'])]
    lines.sort(key=lambda x: (x[3] is not None,))            # every lesson's main line first, then the side lines
    def register(path, c):
        b = chess.Board()
        for s in path.split():
            if b.turn == side: seen.add(b.epd(), c, s)
            b.push_san(s)
    for les, lid, path, k in lines: register(path, ctx[les])                 # the book as written comes first
    # a stem: other lines go on from its end. The side lines pipeline/fill.py drafts (ids with -f-) don't count: they branch
    # off inside what the build adds, and the line they leave is still played on
    # Nor does a line of an opening that sits beside the others (a slot whose first pack holds nothing: the Queen's Gambit)
    # when a player can't hold the two together: the London's line against the e-pawn's push is still played on, though
    # the Queen's Gambit has a line from the same moves. (Between the older packs the rule stays as it was: their lines
    # were played on under it.)
    addon = lambda c: any(not (packs[s_]['packs'].get(packs[s_]['default']) or []) for s_ in (c or {}))
    cx = sorted({(p, les) for les, lid, p, _ in lines if '-f-' not in lid and '-f2-' not in lid}); paths_ = [p for p, _ in cx]      # (-f2-: a second round, off the first round's lines)
    def goes_on(i):
        p, c = paths_[i], ctx[cx[i][1]]; j = i + 1
        while j < len(paths_) and paths_[j].startswith(p):
            o = ctx[cx[j][1]]
            if paths_[j].startswith(p + ' ') and (PK.together(o, c) or not (addon(o) or addon(c))): return True
            j += 1
        return False
    stems = {paths_[i] for i in range(len(paths_)) if goes_on(i)}
    key_of = lambda path: f'{me}|{RULES}|{path}'
    # what was worked out before a line had to see your king castled: it stands where a player can play it, and the rest
    # is played on from the moves that stand (`seeds`), further down with the lines that are new
    seeds = {}
    for les, lid, path, k in lines:
        was = f'{me}|{BEFORE}|{path}'
        if key_of(path) in _c or was not in _c or lid in F.KEEP or path in stems: continue
        if stale(path, _c[was]): continue                                   # overtaken by a hand fix: worked out from nothing
        keep, more = standing(path, _c[was], side)
        # ... and where the book as written now plays the same move from the same position (a line written since may
        # reach a position of this answer by another order of moves, with another move: one position, one move)
        w = board_of(path)
        for j in range(0, len(keep) - 1, 2):
            w.push_san(keep[j]); known = seen.get(w.epd(), ctx[les])
            if known and known != keep[j + 1]: keep, more = keep[:j], True; break
            w.push_san(keep[j + 1])
        if more: seeds[path] = keep
        else: _c[key_of(path)] = keep; _dirty = True
    old = {path for _, _, path, _ in lines if key_of(path) in _c and stale(path, _c[key_of(path)])}
    for path in old: del _c[key_of(path)]                                    # overtaken by a hand fix: worked out again below
    for les, lid, path, k in lines:                                          # then what earlier builds worked out
        ext = _c.get(key_of(path)) or seeds.get(path)
        if ext and path not in stems: register(path + ' ' + ' '.join(ext), ctx[les])
    new = 0
    # The lines to play on from what stood. Where that does not get the king castled in time the moves that stood were
    # the trouble (a king left in the middle while the pieces went elsewhere): those lines are worked out again from
    # their written end, all of them together, since they often share their moves.
    def unsafe(path, ext):
        w = board_of((path + ' ' + ' '.join(ext)).strip())
        return w.turn != side and not w.is_game_over() and PL.in_middle(w, side) and not PL.decided(w, side, -_best(w)[0][1])
    def forget(path, ext, c):
        w = board_of(path)
        for s_ in ext:
            if w.turn == side: seen.drop(w.epd(), c, s_)
            w.push_san(s_)
    tmp = {}
    for les, lid, path, k in lines:
        if path in seeds and key_of(path) not in _c and path not in tmp:
            tmp[path] = (extension(path, side, ctx[les], seen, seeds[path]), ctx[les]); new += 1
            if new % 25 == 0: save(); print(f'  deepen {me}: {new} lines played on from where they stood', flush=True)
    again = [p_ for p_, (e, c) in tmp.items() if unsafe(p_, e)]
    for p_ in again: forget(p_, tmp[p_][0], tmp[p_][1])
    for p_ in again: tmp[p_] = (extension(p_, side, tmp[p_][1], seen, ()), tmp[p_][1])
    for p_, (e, c) in tmp.items(): _c[key_of(p_)] = e; _dirty = True
    if tmp and not quiet: print(f'deepen {me}: {len(tmp)} lines played on until the king is castled, {len(again)} of them from their written end', flush=True)
    for les, lid, path, k in lines:
        key = key_of(path)
        if lid in F.KEEP or path in stems: ext = []
        elif key in _c: ext = _c[key]
        else:
            ext = _c[key] = extension(path, side, ctx[les], seen); _dirty = True; new += 1
            if new % 25 == 0: save(); print(f'  deepen {me}: {new} new lines', flush=True)
        if ext: grew[lid] = len(ext)
        full = (path + ' ' + ' '.join(ext)).strip()
        PL.prime(full.split(), side)                          # the shares pipeline/lint_playable.py reads, kept with the rest
        L = next(l for l in lessons if l['id'] == les)
        if k is None: L['path'] = full
        else: L['alts'][k] = (L['alts'][k][0], L['alts'][k][1], full)
    for k in [k for k in _c if k.startswith(me + '|') and k.split('|')[1] != RULES]: del _c[k]; _dirty = True     # worked out by an older way of picking
    used = {key_of(path) for _, _, path, _ in lines}
    for k in [k for k in _c if k.startswith(f'{me}|{RULES}|') and k not in used]: del _c[k]; _dirty = True     # a line no lesson has any more
    save(); NAT.save()
    if new:                                                   # the engine was started for the new lines: quit it here, not at exit
        import draft
        if draft._eng is not None: draft._eng.quit(); draft._eng = None
    if not quiet: print(f'deepen {me}: {len(grew)} of {len(lines)} lines played on, {sum(grew.values())} plies added ({new} worked out now)', flush=True)
    return grew


def save():
    global _dirty
    if not _dirty: return
    paths.dump(_c, CACHE, sort_keys=True, indent=0, separators=(',', ':'))
    try:
        import draft; draft.save()
    except Exception: pass
    NAT.save()
    _dirty = False


if __name__ == '__main__':
    import collections
    n = collections.Counter(len(v) for v in _c.values())
    print(len(_c), 'lines in the cache; plies added:', dict(sorted(n.items())))
