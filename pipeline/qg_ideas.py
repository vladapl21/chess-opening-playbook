"""The bishop that stays: the Queen's Gambit's lines say what to do about it, wherever it happens.

In most of the pack's lines Black's dark bishop comes out to the queen's side at your knight and then takes it. A player
met the other game: the bishop stayed, and nothing in the book said what the idea was. The lines for it are drafted by
pipeline/fill.py (two rounds: the bishop stays, then the pawn asks it and it steps back). This gives their key moves a
note, by rule, so the same thing is said the same way in every line it comes up in:

  the a-pawn asks the bishop (it stands at your knight, and your move is the small a-pawn move);
  the b-pawn follows it when it steps back;
  the e-pawn goes to the centre when it steps back and the knight covers that square again.

The bishop's own step back is named by how far it goes (to the edge, one, two or three squares back, home): its three
ways back come side by side wherever the other side's moves are listed, and "Bishop slides" three times told nothing.

A note written by hand for the same move stands. Called by build_white.py once the lines have been played on, so a move
the build added gets its note too. Plain words, no notation, and nothing the board does not show."""
import chess

LESSON = ('gs-', 'ga-', 'gd-', 'gx-', 'gi-', 'gr-')
HOME = {chess.A5, chess.C5, chess.D6, chess.E7, chess.F8}
BACK = {chess.A5: 'Bishop slides to the edge', chess.C5: 'Bishop steps back one square', chess.D6: 'Bishop drops back two squares',
        chess.E7: 'Bishop drops back three squares', chess.F8: 'Bishop goes home'}


def _note(label, text, tags=None): return dict(label=label, text=text, tags=tags or [], arrows=[], circles=[])


def apply(lessons, notes):
    n = named = 0
    for les in lessons:
        if not les['id'].startswith(LESSON): continue
        for path in [les['path']] + [a[2] for a in les['alts']]:
            t = path.split(); b = chess.Board(); prev = None
            for k, s in enumerate(t):
                mv = b.parse_san(s); key = ' '.join(t[:k + 1])
                if b.turn == chess.WHITE and key not in notes:
                    bb = b.piece_at(chess.B4); kn = b.piece_at(chess.C3)
                    at_knight = bool(bb and kn and bb.piece_type == chess.BISHOP and bb.color == chess.BLACK and kn.piece_type == chess.KNIGHT and kn.color == chess.WHITE)
                    stepped = bool(prev and prev.from_square == chess.B4 and prev.to_square in HOME and b.piece_at(prev.to_square).piece_type == chess.BISHOP)
                    home = (lambda q: bool(q and q.piece_type == chess.BISHOP and q.color == chess.WHITE))(b.piece_at(chess.C1))
                    if at_knight and s == 'a3':
                        notes[key] = _note('A-pawn asks the bishop', 'The bishop has stayed, so your a-pawn asks it where it is going. If it takes the knight, your b-pawn takes back: you have both bishops and a broader centre. If it steps back, you take space: the b-pawn after it, or the e-pawn in the middle.', ['key']); n += 1
                    elif stepped and s == 'b4':
                        chased = prev.to_square in (chess.A5, chess.C5)
                        notes[key] = _note('B-pawn chases the bishop' if chased else 'B-pawn takes space',
                                           ('The pawn comes at the bishop a second time and takes space on the queen\'s side.' if chased else 'The bishop has left the queen\'s side, so your pawn takes the space there.')
                                           + (' Your dark bishop gets the long diagonal behind it.' if home else '')); n += 1
                    elif stepped and s == 'e4' and kn and kn.piece_type == chess.KNIGHT and kn.color == chess.WHITE:
                        notes[key] = _note('E-pawn takes the centre', 'The bishop no longer bears on your knight, so the knight covers the e-pawn\'s square again. Push it: two pawns side by side in the middle is what the gambit was played for.'
                                           if b.piece_at(chess.D4) and b.piece_at(chess.D4).piece_type == chess.PAWN else 'The bishop no longer bears on your knight, so the knight covers the e-pawn\'s square again. Push it and take the middle.'); n += 1
                elif b.turn == chess.BLACK and key not in notes and mv.from_square == chess.B4 and mv.to_square in BACK:
                    bb = b.piece_at(chess.B4); kn = b.piece_at(chess.C3)
                    if bb and bb.piece_type == chess.BISHOP and bb.color == chess.BLACK and kn and kn.piece_type == chess.KNIGHT and kn.color == chess.WHITE:
                        notes[key] = _note(BACK[mv.to_square], None); named += 1
                b.push(mv); prev = mv if b.turn == chess.WHITE else None      # (the other side's last move, read on your turn)
    return n, named
