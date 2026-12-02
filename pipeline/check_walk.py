"""Which moves keep the result, move by move, along a line written by hand for an ending taught a step at a time.

    python3 pipeline/check_walk.py <goal> '<fen>' '<moves>'

goal: win or hold for king and pawn (by its exact table), ewin or ehold for anything else (by Stockfish, depth 18).
For every move of the side to move first it prints the move, whether it keeps the result, and every move that does:
a reason in content/endings.py may say "the only move" only where that list has one move. Not part of the build
(make_walk checks the line again there); needs STOCKFISH for ewin and ehold."""
import sys
import paths  # noqa: F401
import chess, chess.engine
import endtb

goal, fen, moves = sys.argv[1], sys.argv[2], sys.argv[3].split()
b = chess.Board(fen); assert b.is_valid(), fen
me = b.turn; eng = None


def ev(bb, d=18):
    global eng
    if bb.is_game_over(): return 0 if bb.result() == '1/2-1/2' else (100000 if bb.turn != me else -100000)
    if eng is None: eng = chess.engine.SimpleEngine.popen_uci(paths.STOCKFISH)
    return eng.analyse(bb, chess.engine.Limit(depth=d))['score'].pov(me).score(mate_score=100000)


def keeps(bb, m):
    if goal in ('win', 'hold'):
        r = endtb.after(bb, m)
        if r is None:      # the pawn queens: the queen's table answers
            bb.push(m); r2 = endtb.probe(bb); st = bb.is_stalemate(); bb.pop()
            return goal == 'win' and not st and r2 is not None and r2[0] == -1
        return r[0] == (1 if goal == 'win' else 0)
    bb.push(m); v = ev(bb); bb.pop()
    return v >= 300 if goal == 'ewin' else v >= -80


for k, u in enumerate(moves):
    m = chess.Move.from_uci(u); assert m in b.legal_moves, (k + 1, u, b.fen())
    if b.turn == me:
        good = [x.uci() for x in b.legal_moves if keeps(b, x)]
        print(f"{k + 1:2} {b.san(m):7} {'keeps it' if u in good else 'THROWS IT AWAY'}   every move that keeps it: {' '.join(good)}")
    else:
        print(f"{k + 1:2}    ...{b.san(m)}")
    b.push(m)
print(b.fen(), '| mate' if b.is_checkmate() else '| stalemate' if b.is_stalemate() else '')
if goal.startswith('e') and not b.is_game_over(): print('the end, for the side that moved first:', ev(b, 22))
if eng: eng.quit()
