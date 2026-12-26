"""A line a player can play, and not only an engine. Used by pipeline/deepen.py (the moves the build adds), by
pipeline/fill.py and the drafts (a drafted line's moves), and by pipeline/lint_playable.py (the check on every line).

The engine is happy with its king in the middle of a closed position, a pawn storm in front of it and no plan a person
could name: its number says +2 and a club player loses the game. So two things hold for every line of both books:

  1. **Your king gets castled.** While it stands in the middle with the other side's queen on the board, castling is
     played as soon as it is a good move (`CASTLE` points of win chance of the engine's best, no more), and a line is
     not over before it (pipeline/deepen.py plays on). A line may end with the king in the middle only when the game is
     decided (a mate, a piece up, winning outright), when the queens are off, when the king had to move (a check, a
     piece to take back), or when it is a short line that others go on from.
  2. **No engine moves in front of an uncastled king.** Until the king is safe a move of yours is not a king walk, a
     rook move that gives up the last way to castle, or the g- or h-pawn sent up the board (`HARD`), unless nothing
     else will do; nor a flank pawn, a queen move or a second move of a piece that players almost never make there
     (`SOFT`), where a piece coming out or a centre pawn is as good. A capture is never such a move, nor is a pawn that
     hits a piece (a threat to answer). A line that wins by force (a mate, winning outright at its end) is a shot, and
     its moves are what they have to be.

`pick(b, path, setup)` is pipeline/natural.py's pick (what a player would find among the good moves) with those rules
on top, in this order: a mate, a winning capture, a recapture; castling; the engine's one good move, unless it is a
`HARD` move where another keeps the game won, or a move almost nobody makes where most players make another nearly as
good (`calm`); the setup's next move; a move that lets you castle next turn; a piece coming out or a centre pawn.
`review(sans, me, ...)` reads a finished line, and `prime` keeps the shares it needs, so the check runs with no engine.
content/playable_ok.py lists the lines that keep a finding on purpose.
"""
import chess
import natural as NAT

CASTLE = 8.0        # points of win chance castling may give up against the engine's best move (safety first)
SOFT = 0.12         # a flank pawn, a queen move or a piece moved again counts as a player's move from this share on
STORM = 0.25        # the g- or h-pawn two squares up or further, with the king behind it: only if players do it this often
WIDE = 8.0          # how far from the engine's best a plain developing move may be when the natural pick is an odd one
LONG = 0.10         # castling long while the short side is still open: only where this share of players does it
SETUP = 1.5         # points of win chance the setup's next move may give up against the engine's best
PLAIN = 0.08        # a piece coming out or a centre pawn is played before a move that is neither, from this share on
FINE = 250          # centipawns: a move that leaves you this far ahead keeps the game won, whatever the engine's best was worth
HARD = ('king', 'rook', 'storm')      # the moves the check itself finds (review): never played where anything else will do
OUTRIGHT = 500      # centipawns: winning outright, for the build (a line is played on until then, or until you have castled)
AHEAD = 300         # with two points of material more (a piece for a pawn, the exchange): decided from this number on
MARGIN = 100        # the check reads a shallower number than the build: it asks for this much less, so the two never disagree
NEARLY = OUTRIGHT - MARGIN
CROWD, RARE, NEAR = 0.40, 0.10, 6.0    # the move most players make (CROWD) comes before the engine's one good move that
                                    # almost nobody makes (RARE), where it gives up no more than NEAR points of win chance
OFTEN = 0.25        # castling short behind pawns that have gone up the board: only where players do it this often
VERSION = 9         # part of deepen.py's cache key: raise it when the way of picking changes
HOME = {chess.WHITE: {chess.B1, chess.G1, chess.C1, chess.F1}, chess.BLACK: {chess.B8, chess.G8, chess.C8, chess.F8}}
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9}


def story(b, me):
    """(castled, forced): whether you have castled on the way to b, and, if your king moved without castling, whether
    it had to (out of a check, or to take something back)."""
    w = chess.Board(); castled = False; forced = None
    try:
        for m in b.move_stack:
            if w.turn == me and not castled and forced is None:
                if w.is_castling(m): castled = True
                elif w.piece_type_at(m.from_square) == chess.KING: forced = w.is_check() or w.is_capture(m)
            w.push(m)
    except (AssertionError, ValueError):          # a board that did not start from move one: read it as it stands
        castled = False
    return castled, bool(forced)


def in_middle(b, me):
    """Your king can still castle and hasn't, and the other side's queen is on the board."""
    return b.has_castling_rights(me) and bool(b.pieces(chess.QUEEN, not me)) and not story(b, me)[0]


def airy(b, me):
    """The pawns that would stand in front of your king after castling short have gone up the board: no g-pawn on its
    second or third rank, or the h-pawn pushed past its third. Castling behind them is no shelter. (An h-pawn that took
    toward the middle is no storm: the g-pawns still stand.)"""
    mine = chess.Piece(chess.PAWN, me); near = (1, 2) if me == chess.WHITE else (6, 5); far = (3, 4, 5, 6) if me == chess.WHITE else (4, 3, 2, 1)
    g_home = any(b.piece_at(chess.square(6, r)) == mine for r in near)
    h_up = any(b.piece_at(chess.square(7, r)) == mine for r in far)
    return not g_home or h_up


def castles(b, hs, exclude=()):
    """The ways to castle a player would take, the better side first: short, unless the pawns there have gone up the
    board (then only where players castle short all the same); long with no short side left, with the short side
    opened, or where players do castle long."""
    me = b.turn; short = b.has_kingside_castling_rights(me); gone = airy(b, me); out = []
    for m in b.legal_moves:
        if not b.is_castling(m): continue
        s = b.san(m); h = hs.get(s, 0)
        if s in exclude: continue
        if s == 'O-O' and (not gone or h >= OFTEN): out.append(s)
        if s == 'O-O-O' and (not short or gone or h >= LONG): out.append(s)
    return sorted(out, key=lambda s: (s == 'O-O') == gone)


def material(b, me):
    return sum(VAL[p.piece_type] * (1 if p.color == me else -1) for p in b.piece_map().values() if p.piece_type != chess.KING)


def decided(b, me, cp=None, bar=OUTRIGHT, ahead=AHEAD):
    """Nothing left to learn by heart: winning outright by the engine's number (cp, for you), or a piece up for a pawn or
    better with the engine's number to match. The count of the pieces alone decides nothing: a line can stop in the
    middle of a trade, a piece up for one move."""
    mat = material(b, me)
    if cp is None: return False
    return cp >= bar or (mat >= 2 and cp >= ahead)


def plain(b, m):
    """A move every coach would nod at with the king still in the middle: a knight or a bishop coming out, or a centre pawn."""
    pt = b.piece_type_at(m.from_square)
    return (pt in (chess.KNIGHT, chess.BISHOP) and m.from_square in HOME[b.turn]) or (pt == chess.PAWN and chess.square_file(m.from_square) in (2, 3, 4))


def odd(b, m, hs=None):
    """Why a move of the side to move is not one to make with the king still in the middle, or None. hs: {san: the share
    of players who make it} when known (pipeline/natural.py's `human`)."""
    me = b.turn
    if b.is_castling(m) or b.is_check() or not in_middle(b, me): return None
    pt = b.piece_type_at(m.from_square); cap = b.is_capture(m); share = (hs or {}).get(b.san(m), 0.0)
    if cap: return None
    if pt == chess.KING: return 'king'
    if pt == chess.ROOK and (b.castling_rights & chess.BB_SQUARES[m.from_square]) and share < SOFT:
        a = b.copy(stack=False); a.push(m)
        return None if a.has_castling_rights(me) else 'rook'      # the last way to castle given up
    if pt == chess.PAWN:
        # a pawn that hits a piece is a move every player sees (the bishop asked where it is going, the queen sent
        # away): a threat to answer, not a pawn sent up the board
        for sq in chess.SquareSet(chess.BB_PAWN_ATTACKS[me][m.to_square]):
            t = b.piece_at(sq)
            if t and t.color != me and t.piece_type not in (chess.PAWN, chess.KING): return None
        f = chess.square_file(m.to_square); r = chess.square_rank(m.to_square) if me == chess.WHITE else 7 - chess.square_rank(m.to_square)
        if f in (6, 7) and r >= 3 and share < STORM: return 'storm'
        if f in (0, 1, 5, 6, 7) and share < SOFT: return 'flank'
        return None
    if pt == chess.QUEEN and share < SOFT: return 'queen'
    if pt in (chess.KNIGHT, chess.BISHOP) and m.from_square not in HOME[me] and share < SOFT:
        # a piece that is attacked by something smaller has to move: that is no second move by choice
        hit = any(VAL.get(b.piece_type_at(a), 9) < VAL[pt] for a in b.attackers(not me, m.from_square))
        if not hit: return 'again'
    return None


def pick(b, path, setup=(), top=None, exclude=()):
    """(san, why) for your move from b, reached by `path`. why is natural.py's (only, mate, take, back, human), or
    `setup` (the setup's next move), `castle`, `toward` (it lets you castle next turn), `plain` (a piece coming out or
    a centre pawn where the natural pick was neither) or `calm` (a move that keeps the game won, in place of a king
    walk, a rook that gives up castling or a pawn storm that only the engine's number asked for)."""
    import draft
    me = b.turn
    top = [(s, v) for s, v in (top or NAT.candidates(b, path)) if s not in exclude]
    if not top: return None, None
    nat, why = NAT.pick(b, path, top)
    if why in ('mate', 'take', 'back'): return nat, why       # a mate, a piece to win, something to take back
    hs = NAT.human(b, path); val = dict(top); w0 = max(NAT.wp(v) for v in val.values())
    mid = in_middle(b, me) and not b.is_check()
    if not mid and why == 'only': return nat, why
    def value(s):
        if s not in val: val[s] = draft.value(b, s, NAT.DEPTH)
        return val[s]
    if mid:
        # castle as soon as it is a good move: the short side, or the long one where players do castle long. It comes
        # before the engine's one good move too, where castling gives up no more than it may anywhere else
        # (whether or not many players castle here: asking for their habit as well was tried, and the lines that came of
        # it kept the king in the middle behind pawns thrown forward, which is what this module is here to end)
        cs = [s for s in castles(b, hs, exclude) if NAT.wp(value(s)) >= w0 - CASTLE]
        if cs: return cs[0], 'castle'
    hard = mid and odd(b, b.parse_san(nat), hs) in HARD
    def calm():
        """In place of a king walk, a rook that gives up castling or a pawn storm: a move players make that is nothing
        odd and is good enough (near the engine's best, or keeping the game won), one that leads to castling first."""
        cand = []
        for m in b.legal_moves:
            s = b.san(m)
            if s in exclude or s == nat or odd(b, m, hs) or hs.get(s, 0) < 0.05: continue
            if NAT.wp(value(s)) >= w0 - WIDE or val[s] >= FINE: cand.append(s)
        if not cand: return None
        best = lambda xs: max(xs, key=lambda s: (hs.get(s, 0), val[s]))
        on = [s for s in cand if toward(b, path, s)]
        pl = [s for s in cand if plain(b, b.parse_san(s))]
        return best(on or pl or cand)
    if why == 'only':
        # the engine's one good move stands, unless it is a move no player makes in front of an uncastled king and
        # another keeps the game won: +5 with a king walk and +3 with a piece coming out are the same game to a player
        s = calm() if hard else None
        if not s and mid and hs.get(nat, 0) < RARE:
            # ... or a move almost nobody makes, where most players make another that is nearly as good
            crowd = [x for x, h in hs.items() if h >= CROWD and x not in exclude and b.parse_san(x) in b.legal_moves
                     and not odd(b, b.parse_san(x), hs) and NAT.wp(value(x)) >= w0 - NEAR]
            if crowd: s = max(crowd, key=lambda x: hs[x])
        return (s, 'calm') if s else (nat, why)
    legal = {b.san(m) for m in b.legal_moves}
    for s in setup:                                           # one order to remember, where it costs next to nothing
        if s in exclude or s not in legal: continue
        if NAT.wp(value(s)) >= w0 - SETUP and not (mid and odd(b, b.parse_san(s), hs)): return s, 'setup'
    if mid:
        # The king is in the middle and can't castle yet (or castling is no good move yet). Two things come before the
        # natural pick, each only with a good move that players do make (not a rare one beside the natural pick: half as
        # often played, at least; when the natural pick is itself an odd move for a king in the middle, any plain move
        # players make, and a little further from the engine's best):
        #   1. a move after which you can castle next turn, against the reply players make most (`toward`);
        #   2. a piece coming out or a centre pawn, when the natural pick is neither (`plain`).
        strange = odd(b, b.parse_san(nat), hs); least = 0.05 if strange else max(PLAIN, hs.get(nat, 0) / 2); cand = []
        for m in b.legal_moves:
            s = b.san(m); h = hs.get(s, 0)
            if s in exclude or odd(b, m, hs) or (s != nat and (not plain(b, m) or h < least)): continue
            if NAT.wp(value(s)) >= w0 - (WIDE if strange and s != nat else NAT.DELTA): cand.append(s)
        best = lambda xs: max(xs, key=lambda s: (hs.get(s, 0), val[s]))
        on = [s for s in cand if toward(b, path, s)]
        if on: s = best(on); return s, (why if s == nat else 'toward')
        pl = [s for s in cand if plain(b, b.parse_san(s))]
        if pl and not plain(b, b.parse_san(nat)): return best(pl), 'plain'
        if hard:
            s = calm()
            if s: return s, 'calm'
    return nat, why


def toward(b, path, san):
    """After san and the reply players make most, castling is a good move (within CASTLE of the engine's best)."""
    import draft, expand as X
    me = b.turn; a = b.copy(); a.push_san(san)
    if a.is_game_over(): return False
    p2 = (path + ' ' + san).strip(); hs = X.human(p2)
    if not hs: return False
    a.push_san(hs[0][0])
    if a.is_game_over() or a.is_check(): return False
    cs = castles(a, NAT.human(a, p2 + ' ' + hs[0][0]))
    if not cs: return False
    w0 = NAT.wp(draft.best(a, NAT.DEPTH, NAT.PV)[0][1])
    return any(NAT.wp(draft.value(a, s, NAT.DEPTH)) >= w0 - CASTLE for s in cs)


def shares(path):
    """{san: share} of the moves players make after `path`, when pipeline/natural.py has it kept (no engine is asked)."""
    return NAT._h.get(path.strip(), {})


def prime(sans, me):
    """Make sure the shares `review` will ask for are kept (pipeline/natural.py asks Maia once and keeps the answer): the
    book builds call it for every line, so the check itself needs no engine."""
    b = chess.Board()
    for k, s in enumerate(sans):
        m = b.parse_san(s)
        if b.turn == me and not b.is_capture(m) and not b.is_castling(m) and not b.is_check() and in_middle(b, me):
            pt = b.piece_type_at(m.from_square)
            if pt in (chess.KING, chess.ROOK) or (pt == chess.PAWN and chess.square_file(m.to_square) in (6, 7)):
                path = ' '.join(sans[:k])
                if path not in NAT._h: NAT.human(b, path)
        b.push(m)


def review(sans, me, cp=None, stem=False):
    """What is wrong with a finished line (its moves from move one; cp: the engine's number for you at its end, when
    known; stem: other lines go on from its end): [] or a list of findings, each (kind, move number, move).
      king     your king walked without having to, with the other queen on
      rook     a rook left its corner and gave up the last way to castle
      storm    the g- or h-pawn went up the board in front of an uncastled king (not when the king then castles long)
      middle   the line ends with your king in the middle, the queens on and nothing decided"""
    b = chess.Board(); out = []; mine = 0; long_ = False
    for k, s in enumerate(sans):
        m = b.parse_san(s)
        if b.turn == me:
            mine += 1; why = odd(b, m, shares(' '.join(sans[:k])))
            if why in ('king', 'rook', 'storm'): out.append((why, k // 2 + 1, s))
            if b.is_queenside_castling(m): long_ = True
        b.push(m)
    if long_: out = [f for f in out if f[0] != 'storm']       # the king went to the other wing: those pawns were never in front of it
    if b.is_checkmate() or (b.turn != me and decided(b, me, cp, NEARLY, AHEAD - MARGIN)): return []  # a line that wins by force: the shot is the lesson
    if b.turn == me or stem or b.is_game_over(): return out                 # shows a mistake on purpose; goes on elsewhere; over
    castled, forced = story(b, me)
    if castled or forced or not b.pieces(chess.QUEEN, not me) or not b.has_castling_rights(me): return out
    if mine < 8: return out
    if decided(b, me, cp, NEARLY, AHEAD - MARGIN): return out
    return out + [('middle', len(sans) // 2 + (len(sans) % 2), sans[-1])]
