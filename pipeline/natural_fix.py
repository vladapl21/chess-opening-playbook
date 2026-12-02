"""The written lines' moves that a player would not find, put right. Part of both book builds, before the lines are
played on (pipeline/deepen.py).

content/natural_fixes.py lists them (W for White's book, B for Black's): the moves that reach a position, the move the
lines played there and the move they play now. A fix holds for the position, whatever order of moves reaches it (one
position, one move): every written line that gets there and plays the old move is cut at that move, the new one goes
in its place, and the build plays the line on from there with the move a player would find at every turn
(pipeline/natural.py). A line of another system that answers the position with a move of its own keeps it: a player
never holds the two systems together. A move tagged `warn` (a
line that shows a mistake on purpose) is left as it is. The house player's own games are not lessons and are not
touched: they stay as they were played.

Side lines of a lesson that are the same line once cut, or a part of another one of its lines, go. Notes on the moves
no line plays any more go with them. A lesson whose main line was cut loses its written plan (it was written for the
old end), and so does a side line (marked `cut` in the build's data; pipeline/plan_lines.py and assemble.py read it).

    apply(lessons, notes, me)   ->  (cut line ids, cut lessons, points: [(the moves before, the move that was there)])
"""
import chess

try:
    import natural_fixes as NF
except ImportError:
    class NF: W, B = {}, {}


def _board(path):
    b = chess.Board()
    for s in path.split(): b.push_san(s)
    return b


def apply(lessons, notes, me):
    side = chess.WHITE if me == 'w' else chess.BLACK
    fixes = NF.W if me == 'w' else NF.B
    at, where = {}, {}
    for p, (old, new) in fixes.items():
        b = _board(p); assert b.turn == side, ('a fix is for a position where you move', p)
        legal = {b.san(m) for m in b.legal_moves}
        assert old in legal and new in legal and old != new, ('not two legal moves', p, old, new)
        at[b.epd()] = (old, new); where[b.epd()] = p
    points, met = set(), set()

    def cut(path, lid):
        b = chess.Board(); toks = path.split()
        for k, s in enumerate(toks):
            if b.turn == side:
                old, new = at.get(b.epd(), (None, None))
                note = notes.get(' '.join(toks[:k + 1])) or {}
                if s == old and 'warn' not in (note.get('tags') or []):
                    met.add(b.epd()); points.add((' '.join(toks[:k]), s))
                    return ' '.join(toks[:k] + [new])
            b.push_san(s)
        return path

    cut_lines, cut_lessons = set(), set()
    for L in lessons:
        new = cut(L['path'], L['id'])
        if new != L['path']:
            L['path'] = new; cut_lines.add(L['id']); cut_lessons.add(L['id'])
            if L.get('start') and L['start'] >= len(new.split()): L['start'] = None
        keep, have = [], [new]
        for aid, title, p in L['alts']:
            q = cut(p, aid)
            if q != p: cut_lines.add(aid)
            # the same line as one before it, or a part of one: nothing of its own any more
            if any(h == q or (h + ' ').startswith(q + ' ') for h in have): continue
            keep.append((aid, title, q)); have.append(q)
        L['alts'] = keep
    for e in sorted(set(at) - met):                                   # a fix no written line needs any more
        print('natural_fixes: no line plays', at[e][0], 'after', where[e], flush=True)
    return cut_lines, cut_lessons, sorted(points)


def orphans(notes, points, tree_get):
    """The notes on moves that only the lines cut here played (their paths are no longer in the tree)."""
    out = []
    for p in notes:
        if tree_get(p.split()) is not None: continue
        if any((p + ' ').startswith(((pre + ' ') if pre else '') + old + ' ') for pre, old in points): out.append(p)
    return out
