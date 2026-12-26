"""Hand fixes for the lines the build plays on (pipeline/deepen.py) and the side lines pipeline/fill.py drafts.

FIXED   path (the moves so far, the other side's move last) -> your move, where the pick misses the point. It holds for
        the position, so every order of moves that reaches it gets the same move.
REPLY   path (your move last) -> the other side's move to follow, where the likeliest reply isn't the one worth learning.
KEEP    line ids that stay as written.

The build sees a kept answer that a fix here has overtaken and works that line out again (it needs the engines for
that one line). SAN is internal."""
FIXED = {
    # the Milner-Barry with the bishop behind the pawns: after the knight check the queen takes a second pawn
    'e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 Bd3 cxd4 cxd4 Bd7 Be3 Qxb2 Nbd2 Nb4 Rb1 Nxd3+ Ke2': 'Qxa2',
    # the bishop comes at the knight in front of the castled king's square: the h-pawn asks it first, as everywhere in this book
    'e4 e5 Nf3 Nc6 Nc3 Nf6 Bb5 Bc5 Nxe5 Nxe5 d4 Bd6 dxe5 Bxe5 Bg5': 'h6',
    # the Slav setup against the London: with the knights traded off, the c-pawn hits the middle before the knight blocks it
    'd4 d5 Bf4 Nf6 e3 Bf5 Bd3 Bxd3 cxd3 e6 Nf3 Bd6 Ne5 O-O O-O Nfd7 Nc3 Bxe5 dxe5': 'c5',
    # the Scandinavian: a bishop lined up on the queen from behind its knight, and she steps off the line (the pack's own rule)
    'e4 d5 exd5 Qxd5 Nc3 Qa5 Nf3 Nf6 Bc4 c6 O-O Bf5 Ng5 e6 d3 Be7 Bd2': 'Qc7',
    # Black's own moves below were the pick the engine's check found most costly (make check): each is a capture or a
    # break a player sees as easily, and the engine's choice by half a pawn or more
    # the Italian's pawn offer after castling: the knight takes the e-pawn in the middle, not a second pawn on the side
    'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 O-O': 'Nxe4',
    # White's knight took the e-pawn with the queens off: the knight takes White's e-pawn in return
    'e4 e5 Nf3 Nc6 Bc4 Bc5 O-O Nf6 c3 d6 d4 Bb6 dxe5 dxe5 Qxd8+ Nxd8 Nxe5': 'Nxe4',
    # the bishops traded with check while the queen pins the bishop on e7: the queen takes back and guards it
    'e4 c5 Nf3 e6 Bc4 d5 exd5 exd5 Qe2+ Be7 Bb5+ Bd7 Bxd7+': 'Qxd7',
    # the Panov with the c-pawn pushed past: the b-pawn hits the chain at its base
    'e4 c6 d4 d5 exd5 cxd5 c4 Nf6 Nc3 e6 c5 Be7 Nf3 O-O Bd3': 'b6',
    # the King's Indian with the queens off and the e-pawn gone: the king's knight takes back, and the long bishop sees the
    # knight on c3 again
    'd4 Nf6 c4 g6 Nc3 Bg7 Nf3 d6 e3 O-O Be2 e5 dxe5 dxe5 Qxd8 Rxd8 Nxe5 Nbd7 Nxd7': 'Nxd7',
    # the Queen's Gambit Accepted held with the b-pawn, the pawn won back with check: castle (six players in ten do). The
    # bishop move that stops Black castling scores higher and leaves both kings in the middle
    'd4 d5 c4 dxc4 e3 e6 Nf3 b5 a4 c6 Nc3 Bb4 Bd2 Bxc3 Bxc3 Nf6 axb5 cxb5 b3 cxb3 Qxb3 a6 Bxb5+ Bd7 Bxd7+ Nbxd7': 'O-O',
    # the Slav's knight jump with the bishop back on f4, the c-pawn taken and held: the queen's knight comes out first.
    # With the e-pawn first (what most players do) the queen checks from f3 and the game is a scramble with both kings out
    'd4 d5 c4 c6 Nc3 Nf6 Bg5 Ne4 Bf4 Nxc3 bxc3 dxc4 e3 b5 a4': 'Nd7',
    # the Caro-Kann Advance with the knight behind the bishop: it steps out to the side so the bishop can come out and the
    # king can castle. The small a-pawn move most players make leaves the king in the middle for six more moves
    'e4 c6 d4 d5 e5 Bf5 Nf3 e6 Be2 c5 c3 Nc6 O-O cxd4 cxd4 Nge7 Nc3': 'Ng6',
    # the King's Indian with the middle opened and a knight in it: the f-pawn one square guards the e-pawn and the square
    # beside the bishop. Two squares (what most players do) lets the knight jump there and sends the bishop home
    'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O e5 Be3 exd4 Nxd4 Ne5': 'f3',
}
REPLY = {}
# rr-nimzo reaches the position after both knights by another move order and is held with every variation of White's
# third move (the two Italians and the Ruy Lopez), so it stops where they part: on Black's e-pawn move
KEEP = {'rr-nimzo'}
