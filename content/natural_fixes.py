"""Written moves a player would not find, and the move to play instead. Applied by both book builds before the lines
are played on (pipeline/natural_fix.py): every written line that reaches the position plays the move here, is cut
there, and the build plays it on with the move a player would find at every turn (pipeline/natural.py).

Found by `python3 pipeline/natural.py audit white|black` (a report of the written moves where the pick differs) and
chosen by hand: a recapture the line skipped, a capture or a fork it walked past, a move almost no player makes
(Maia at 1500 and 1900) where a common one does as well. The moves of a system stay as they are (the English's e-pawn
push, the f-pawn in the Open Sicilian, the London's queen at b7, the knight that jumps into the hole on d5 when
Black declines the Italian's pawn, the English's king's knight at the e-pawn before Black's d-pawn comes; for Black the King's Indian's e-pawn push, declining
the King's Gambit with the bishop, the c-pawn push against the a-pawn in the Advance French, the c-pawn against the bishop on g5 on move two (the
queen goes to b6 next), the knight back to d7
that opens the King's Indian bishop), and so do traps and mates (the lines of the Italian's rook offer, the Slav's knight jump before the queen check, the
counter-gambit against the Blackmar-Diemer), a move that guards what is hanging (the d-pawn behind the knight on c4
in the Italian's fork trick), a plan the lessons teach by name (the knight that jumps at the Italian bishop, the edge
pawn of the slow Italian's setup, the queen at b6 against the Jobava London, the bishop back to b6 in the Scotch), and the declined pawn offers that turn the game into a line the book already has (the
Smith-Morra and the offer in the Open Sicilian both become the small c-pawn lesson).

Each entry: the moves that reach the position, then (the move the line had, the move it has now), and why. A fix
replaces that move only: another system that answers the same position with another move of its own (the Slav's
knight jump against the bishop on g5, where the Queen's Gambit Declined now brings the e-pawn) keeps it, since a
player never holds the two together. SAN is internal."""

W = {
  # caroadv
  'e4 c6 d4 d5 e5 Bf5 Nf3 e6 Be2 Bb4+': ('Nc3', 'c3'),  # 85% of players, not 4%: the c-pawn the setup brings to c3 anyway
  'e4 c6 d4 d5 e5 c5 Nf3 cxd4': ('Qxd4', 'Nxd4'),  # no c-pawn on c3 to take back with, so the knight does: 68% of players, not 23%
  'e4 c6 d4 d5 e5 Bf5 Nf3 e6 Be2 Nd7 O-O c5 c3 cxd4': ('Nxd4', 'cxd4'),  # the c-pawn takes back and the chain stands: 92% of players, not 6%
  'e4 c6 d4 d5 e5 Bf5 Nf3 e6 Be2 c5 O-O Nc6 c3 cxd4': ('Nxd4', 'cxd4'),  # the c-pawn takes back and the chain stands: 94% of players, not 5%
  # e5x
  'e4 e5 Nf3 Qe7 Bc4 h6 d4 d6': ('c3', 'dxe5'),  # 51% of players, not 4%
  'e4 e5 Nf3 Qe7 Bc4 d6 d4 exd4': ('O-O', 'Qxd4'),  # take back
  'e4 e5 Nf3 Bd6 Bc4 h6 d4 exd4': ('O-O', 'Qxd4'),  # take back
  'e4 e5 Nf3 g6 d4 exd4 Qxd4 Qf6': ('Qc4', 'e5'),  # 53% of players, not 1%
  'e4 e5 Nf3 g6 d4 Bg7 dxe5 Nc6 Bg5 f6 exf6 Bxf6': ('Qd2', 'Bxf6'),  # take back
  'e4 e5 Nf3 h6 Nxe5 Qe7 d4 d6 Nf3 Qxe4+ Be3 Bg4': ('c4', 'Bd3'),  # 28% of players, not 0%
  'e4 e5 Nf3 h6 Nxe5 Nf6 Bc4 d5 exd5 Nxd5 Nc3 Be6': ('Nxf7', 'Qf3'),  # 26% of players, not 1%
  'e4 e5 Nf3 Bb4 c3 Ba5 Nxe5 d6 Nxf7 Kxf7 Qh5+ g6 Qxa5 Nc6': ('Qb5', 'Qd5+'),  # 85% of players, not 4%
  # english
  'c4 e5 Nc3 Nf6 g3 Nc6 Bg2 Bb4 e4 Bxc3 bxc3 O-O d3 d6': ('h3', 'Ne2'),  # 46% of players, not 10%: the knight comes out and the king castles; with the h-pawn first, Black's queen and bishop line up on it and the king is stuck
  'c4 e5 Nc3 c6 Nf3 d6 d4 exd4 Nxd4 Nf6 g3 Be7 Bg2 O-O': ('e4', 'O-O'),  # 91% of players, not 2%
  # engrare
  'c4 e6 Nc3 c6 g3 d5 cxd5 cxd5': ('Nf3', 'Bg2'),  # 60% of players, not 5%
  'c4 d5 cxd5 Qxd5 Nc3 Qd8 Nf3 Nc6 d4 e6': ('a3', 'e4'),  # 41% of players, not 4%
  'c4 d5 cxd5 Qxd5 Nc3 Qd8 Nf3 Nf6 d4 Bg4': ('Qb3', 'e4'),  # 26% of players, not 3%
  'c4 b6 Nc3 Bb7 d4 e6 f3 Bb4 e4 Bxc3+ bxc3 Nf6': ('Nh3', 'Bd3'),  # 46% of players, not 3%
  'c4 c6 Nc3 Nf6 g3 d5 cxd5 cxd5 d4 Nc6 Nf3 Bg4': ('Ne5', 'Bg2'),  # 87% of players, not 5%
  # engsym
  'c4 c5 Nc3 Nc6 g3 e6 Bg2 d5 cxd5 exd5': ('Bxd5', 'Nxd5'),  # take back
  'c4 Nf6 Nc3 e6 Nf3 d5 cxd5 exd5 d4 Bb4 Bg5 O-O': ('Qb3', 'e3'),  # 74% of players, not 3%
  'c4 Nf6 Nc3 e6 Nf3 Bb4 g3 O-O Bg2 d5 cxd5 exd5 a3 Bxc3 dxc3 c6': ('Qc2', 'O-O'),  # 66% of players, not 2%
  # french
  'e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Nge7 Bd3 Nf5': ('dxc5', 'O-O'),  # 26% of players, not 2%
  # frenchx
  'e4 e6 d4 c6 Nf3 d5 e5 c5': ('Bd3', 'c3'),  # 73% of players, not 2%
  'e4 e6 d4 d5 exd5 Qxd5 Nc3 Qa5 Nf3 Bb4': ('Bd3', 'Bd2'),  # 94% of players, not 1%
  'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Bb4 Nf3 Bg4': ('Bd3', 'Be2'),  # 55% of players, not 4%
  # italian
  'e4 e5 Nf3 Nc6 Bc4 Bd6 d4 Nf6': ('c3', 'dxe5'),  # 35% of players, not 2%
  'e4 e5 Nf3 Nc6 Bc4 a6 d4 exd4': ('c3', 'Nxd4'),  # take back
  'e4 e5 Nf3 Nc6 Bc4 g6 d4 exd4': ('c3', 'Nxd4'),  # take back
  'e4 e5 Nf3 Nc6 Bc4 h6 d4 exd4': ('O-O', 'Nxd4'),  # take back
  'e4 e5 Nf3 Nc6 Bc4 Qe7 c3 d6 d4 exd4': ('O-O', 'cxd4'),  # take back
  'e4 e5 Nf3 Nc6 Bc4 Bb4 c3 Ba5 d4 d6': ('a4', 'dxe5'),  # 28% of players, not 0%
  'e4 e5 Nf3 Nc6 Bc4 Be7 d4 d6 d5 Nb4': ('Nc3', 'a3'),  # 34% of players, not 4%
  'e4 e5 Nf3 Nc6 Bc4 Bb4 c3 Bc5 d4 exd4': ('O-O', 'cxd4'),  # take back
  'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 Na5 Bxf7+ Ke7': ('Bd5', 'Bb3'),  # 54% of players, not 2%
  'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 d6 d4 exd4 cxd4 Bb6': ('h3', 'O-O'),  # 42% of players, not 4%
  'e4 e5 Nf3 Nc6 Bc4 Na5 Nxe5 Nxc4 Nxc4 Nf6 O-O Nxe4': ('Nc3', 'Re1'),  # 83% of players, not 1%
  'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb6 e5 Ng4': ('Nc3', 'h3'),  # 32% of players, not 4%
  'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Nc3 O-O e5 d5 Be2 Ne4 Qb3 Bxc3+ bxc3 Na5': ('Qb2', 'Qc2'),  # 45% of players, not 4%
  'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Nc3 Nxe4 O-O Bxc3 d5 Bf6 Re1 Ne7 Rxe4 d6 Bg5 Bxg5 Nxg5 h6': ('Qa4+', 'Qe2'),  # the only good move
  # italians
  'e4 e5 Nf3 Nc6 Bc4 d6 d3 Be6': ('O-O', 'Bxe6'),  # 41% of players, not 4%
  'e4 e5 Nf3 Nc6 Bc4 Bc5 d3 h6 c3 d6 O-O Bg4': ('Re1', 'h3'),  # 40% of players, not 3%
  'e4 e5 Nf3 Nc6 Bc4 Bc5 d3 Nf6 c3 d6 O-O Bg4': ('Re1', 'h3'),  # 40% of players, not 4%
  'e4 e5 Nf3 Nc6 Bc4 Bc5 d3 d6 c3 Bg4 O-O Nf6': ('Re1', 'h3'),  # 28% of players, not 4%
  'e4 e5 Nf3 Nc6 Bc4 Bc5 d3 d6 c3 Bg4 O-O Qf6': ('Re1', 'Nbd2'),  # 60% of players, not 0%
  'e4 e5 Nf3 Nc6 Bc4 Nf6 d3 d5 exd5 Nxd5 O-O Be6': ('c3', 'Re1'),  # 48% of players, not 3%
  'e4 e5 Nf3 Nc6 Bc4 Nf6 d3 d5 exd5 Nxd5 O-O Be7': ('c3', 'Re1'),  # 58% of players, not 4%
  # london
  'd4 d5 Bf4 c5 e3 Nc6 Nf3 Qb6 Nc3 Qxb2 Nxd5 e6': ('Rb1', 'Nc7+'),  # 98% of players, not 1%
  # lrare
  'd4 c5 d5 e5': ('Nc3', 'e4'),  # 28% of players, not 5%
  'd4 e5 dxe5 d6': ('Bf4', 'exd6'),  # 74% of players, not 3%
  'd4 c5 d5 e6 Nc3 exd5 Nxd5 Nf6': ('Bf4', 'Bg5'),  # 36% of players, not 5%
  'd4 e5 dxe5 Nc6 Nf3 d6 Bf4 dxe5': ('Nxe5', 'Qxd8+'),  # the only good move
  'd4 Nc6 Bf4 e5 dxe5 d6 exd6 Bxd6': ('Bg3', 'Bxd6'),  # the only good move
  'd4 d6 Bf4 e5 dxe5 Nc6 exd6 Bxd6': ('Bg3', 'Bxd6'),  # the only good move
  'd4 e5 dxe5 f6 Nf3 fxe5 Nxe5 Nc6': ('Bf4', 'Nxc6'),  # 69% of players, not 3%
  # rare
  'e4 h5 d4 h4 Nf3 h3': ('Nc3', 'g3'),  # 62% of players, not 4%
  'e4 f6 d4 e5 Nf3 exd4': ('Bc4', 'Nxd4'),  # take back
  'e4 g5 d4 h6 Nc3 Bg7 h4 gxh4': ('Nf3', 'Rxh4'),  # take back
  'e4 Na6 d4 e6 Nf3 d5 Nc3 Bb4': ('Bb5+', 'e5'),  # 27% of players, not 1%
  'e4 f6 d4 d6 Nf3 e5 Nc3 c6 Bc4 b5': ('Nxb5', 'Bb3'),  # 82% of players, not 1%
  'e4 h5 d4 g6 Nf3 Bg7 Nc3 d6 Bc4 Bg4': ('Bg5', 'h3'),  # 47% of players, not 2%
  'e4 Nh6 d4 g6 Nc3 Bg7 Nf3 O-O h4 d6 h5 Bg4 hxg6 fxg6 Bxh6 Bxf3': ('Qd2', 'gxf3'),  # take what is there
  # ruy
  'e4 e5 Nf3 Nc6 Bb5 d6 d4 Bg4': ('c3', 'd5'),  # 55% of players, not 1%
  'e4 e5 Nf3 Nc6 Bb5 Bc5 O-O d6': ('Re1', 'c3'),  # 50% of players, not 4%
  'e4 e5 Nf3 Nc6 Bb5 d6 d4 Bd7 O-O exd4': ('Re1', 'Nxd4'),  # take back
  'e4 e5 Nf3 Nc6 Bb5 Nd4 Nxd4 exd4 O-O Bc5': ('Re1', 'd3'),  # 55% of players, not 3%
  'e4 e5 Nf3 Nc6 Bb5 Qf6 O-O Nd4 Nxd4 exd4': ('Re1', 'd3'),  # 55% of players, not 5%
  'e4 e5 Nf3 Nc6 Bb5 Nf6 O-O Nxe4 Re1 Nf6 d4 d6': ('Nc3', 'dxe5'),  # 88% of players, not 1%
  'e4 e5 Nf3 Nc6 Bb5 Nge7 O-O g6 Re1 Bg7 c3 O-O': ('h3', 'd4'),  # 77% of players, not 3%
  'e4 e5 Nf3 Nc6 Bb5 d6 d4 Bd7 O-O a6 Bxc6 Bxc6 dxe5 Bxe4 Re1 Bxf3': ('exd6+', 'Qxf3'),  # take what is there
  'e4 e5 Nf3 Nc6 Bb5 d6 d4 a6 Bxc6+ bxc6 dxe5 Bg4 O-O Bxf3 Qxf3 dxe5': ('Re1', 'Rd1'),  # 40% of players, not 0%
  # scandi
  'e4 d5 exd5 Qxd5 Nc3 Qd6 d4 Nf6 Nf3 g6': ('Nb5', 'Bc4'),  # 31% of players, not 4%
  # sico
  'e4 c5 Nf3 e6 d4 cxd4 Nxd4 Nc6 Nc3 Bc5': ('Ndb5', 'Be3'),  # 55% of players, not 5%
  'e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 e5 Nb5 Qa5+': ('Qd2', 'N1c3'),  # 66% of players, not 1%
  'e4 c5 Nf3 d6 d4 cxd4 Nxd4 e5 Bb5+ Bd7 Bxd7+ Qxd7': ('Ne2', 'Nf5'),  # 54% of players, not 3%
}

B = {
  # attacks
  'e4 e5 Bd3 Nf6 Nf3 d5 Nxe5': ('Qe7', 'dxe4'),  # 82% of players, not 3%
  'e4 e5 Ke2 Nf6 d3 Bc5 Nf3 d5 exd5': ('O-O', 'Qxd5'),  # take back
  'e4 e5 Qe2 Nf6 d3 Nc6 c3 Bc5 h3 d5 exd5 Qxd5 Nf3': ('Bb6', 'Bf5'),  # 27% of players, not 0%
  'e4 e5 a3 Nf6 Nc3 Nc6 Nf3 d5 exd5 Nxd5 Nxd5 Qxd5 d3': ('b6', 'Bg4'),  # 50% of players, not 0%
  # dragon
  'e4 c5 e5 d6 Nf3': ('g6', 'Nc6'),  # 53% of players, not 4%
  'e4 c5 e5 d6 f4': ('g6', 'dxe5'),  # 44% of players, not 3%
  'e4 c5 Nf3 d6 Bc4 Nf6 Ng5 e6 d3': ('g6', 'Be7'),  # 50% of players, not 1%
  'e4 c5 d4 cxd4 Qxd4 Nc6 Qa4 d6 Bb5': ('Nf6', 'Bd7'),  # 95% of players, not 1%
  'e4 c5 Nf3 d6 Bc4 Nf6 Nc3 Nc6 Ng5 e6 d3': ('g6', 'Be7'),  # 55% of players, not 1%
  'e4 c5 Nf3 d6 Bc4 Nf6 d3 Nc6 Ng5 e6 O-O': ('g6', 'Be7'),  # 61% of players, not 1%
  'e4 c5 Nf3 d6 Bc4 Nf6 e5 dxe5 Nxe5 e6 O-O': ('Bd7', 'Bd6'),  # 46% of players, not 1%
  # french
  'e4 e6 Bc4 d5 exd5 exd5 Bb5+': ('Nc6', 'c6'),  # 86% of players, not 2%
  'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3': ('Bd6', 'Bb4'),  # 39% of players, not 3%
  'e4 e6 d4 d5 exd5 exd5 c4 Nf6 cxd5': ('Bb4+', 'Nxd5'),  # take back
  'e4 e6 Nf3 d5 e5 c5 Bb5+ Bd7 Bxd7+ Nxd7 O-O': ('Qb6', 'Ne7'),  # 36% of players, not 5%
  'e4 e6 d4 d5 Nc3 Nf6 e5 Nfd7 Nf3 c5 dxc5': ('Nc6', 'Bxc5'),  # take back
  'e4 e6 d4 d5 e5 c5 Nf3 cxd4 Qxd4 Nc6 Qa4': ('Qb6', 'Bd7'),  # 74% of players, not 3%
  'e4 e6 d4 d5 exd5 exd5 Nf3 Nf6 c4 Bb4+ Bd2': ('c5', 'Bxd2+'),  # 54% of players, not 0%
  'e4 e6 d4 d5 exd5 exd5 Nc3 Nf6 Bg5 Be7 Nf3 O-O Bd3': ('c5', 'Bg4'),  # 26% of players, not 5%
  'e4 e6 d4 d5 Nc3 Nf6 Bg5 dxe4 Nxe4 Be7 Nxf6+ Bxf6 Bxf6 Qxf6 Nf3': ('c5', 'O-O'),  # 54% of players, not 3%
  'e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 b3 cxd4 cxd4 Bb4+ Bd2': ('Bd7', 'Nxd4'),  # the only good move
  # kidx
  'd4 Nf6 Nf3 g6 Bg5 Bg7 Bxf6': ('exf6', 'Bxf6'),  # take what is there
  'd4 Nf6 Nc3 d5 Bg5 Bf5 Bxf6 exf6 f3': ('g6', 'Bb4'),  # 38% of players, not 1%
  'd4 Nf6 Nc3 d5 Bg5 Bf5 Bxf6 exf6 Nf3 c6 e3': ('g6', 'Bd6'),  # 42% of players, not 0%
  # london
  'd4 d5 Nc3 Nf6 Bf4 Bf5 f3 e6 e4 dxe4 fxe4': ('Bg6', 'Nxe4'),  # the only good move
  # other
  'Na3 e5 e4 d5 exd5': ('Nf6', 'Qxd5'),  # take back
  'Nh3 e5 d4 exd4 Qxd4': ('d5', 'Nc6'),  # the only good move
  'f3 e5 e4 d5 exd5': ('Nf6', 'Qxd5'),  # take back
  'a4 e5 e4 Nf6 Nc3 d5 exd5': ('Bc5', 'Nxd5'),  # take back
  'f3 e5 e4 d5 d3 Nf6 Bg5': ('Nc6', 'Be7'),  # 49% of players, not 3%
  'a4 e5 b3 d5 Bb2 Nc6 e3 Nf6 Bb5 Bd6 Bxc6+ bxc6 Nf3': ('Nd7', 'Bg4'),  # 31% of players, not 1%
  # qgdx
  'd4 d5 Bg5 Nf6 Nf3': ('c5', 'e6'),  # 32% of players, not 4%
  'd4 d5 Bf4 Nf6 Nf3 Bf5 e3 e6 c4': ('Be7', 'c6'),  # 40% of players, not 4%
  'd4 d5 Bf4 Nf6 e3 e6 Nf3 c5 c4': ('Be7', 'Nc6'),  # 43% of players, not 2%
  'd4 d5 Bf4 Nf6 e3 e6 Nf3 c5 dxc5': ('Nc6', 'Bxc5'),  # take back
  'd4 d5 Nf3 Nf6 g3 e6 Bg2 c5 dxc5': ('Nc6', 'Bxc5'),  # take back
  'd4 d5 Bf4 Nf6 e3 e6 Bd3 c5 c3 Nc6 Nf3': ('Nh5', 'Bd6'),  # 27% of players, not 2%
  'd4 d5 Bf4 Nf6 Nf3 Bf5 e3 e6 Bd3 Bxd3 Qxd3 Bd6 Bg3': ('c5', 'O-O'),  # 39% of players, not 3%
  # ruy
  'e4 e5 Nf3 Nc6 Bb5 Nf6 Bxc6 dxc6 O-O Bd6 Re1': ('Be6', 'O-O'),  # 50% of players, not 4%
  'e4 e5 Nf3 Nc6 Bb5 Nf6 Bxc6 dxc6 d3 Bd6 O-O': ('Qe7', 'O-O'),  # 47% of players, not 1%
  # scandi
  'e4 d5 d3 dxe4 Nc3 Nf6 Bg5': ('h6', 'exd3'),  # 65% of players, not 4%
  'e4 d5 d3 dxe4 d4 Nf6 Nc3': ('c6', 'Bf5'),  # 32% of players, not 4%
  'e4 d5 exd5 Qxd5 Nf3 Nf6 Be2': ('c6', 'Bg4'),  # 34% of players, not 5%
  'e4 d5 d3 dxe4 dxe4 Qxd1+ Kxd1 Nf6 Bd3': ('c6', 'e5'),  # 40% of players, not 2%
  'e4 d5 e5 Bf5 d4 e6 Nc3 c5 dxc5': ('Nc6', 'Bxc5'),  # the only good move
  'e4 d5 exd5 Qxd5 d4 e5 Nc3 Bb4 Nf3': ('Nf6', 'Bg4'),  # 27% of players, not 3%
  'e4 d5 exd5 Qxd5 d4 e5 Nf3 exd4 Qxd4': ('Nf6', 'Qxd4'),  # take back
  'e4 d5 e5 Bf5 d4 e6 Bd3 Bxd3 Qxd3 c5 dxc5': ('Nc6', 'Bxc5'),  # take back
  'e4 d5 e5 Bf5 d4 e6 Nf3 c5 Bb5+ Nc6 O-O': ('Bg4', 'Qb6'),  # 41% of players, not 2%
  'e4 d5 e5 Bf5 d4 e6 Nf3 c5 c3 Nc6 Bb5': ('Rc8', 'Qb6'),  # 51% of players, not 3%
  'e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 c6 Bd3': ('Bf5', 'Bg4'),  # 77% of players, not 4%
  'e4 d5 exd5 Qxd5 d4 e5 dxe5 Qxd1+ Kxd1 Nc6 Nf3': ('Bf5', 'Bg4'),  # 80% of players, not 4%
  'e4 d5 e5 Bf5 d4 e6 Nf3 c5 c3 Nc6 Bd3 Bxd3 Qxd3': ('Rc8', 'Qb6'),  # 35% of players, not 3%
  'e4 d5 exd5 Qxd5 Nc3 Qa5 Nf3 Nf6 Bc4 c6 Ng5 Qxg5 d4 Qxg2 Rf1': ('Bf5', 'Bg4'),  # 31% of players, not 3%
  'e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Bd2 c6 Ne4 Qd8 Nxf6+ exf6 Nf3': ('Bf5', 'Bd6'),  # 49% of players, not 2%
  # scotch
  'e4 e5 Nf3 Nc6 d4 exd4 c3 d5 e5 dxc3 Nxc3': ('Bc5', 'd4'),  # the only good move
  'e4 e5 Nf3 Nc6 d4 exd4 Bc4 Bc5 Ng5 Nh6 Nxf7 Nxf7 Bxf7+ Kxf7 Qh5+ g6 Qxc5': ('d5', 'd6'),  # 51% of players, not 1%
  # slav
  'd4 d5 c4 c6 Nf3 Nf6 Bf4 dxc4 e3 b5 a4': ('Qb6', 'e6'),  # the only good move
  'd4 d5 c4 c6 Nc3 Nf6 Nf3 dxc4 e3 b5 a4 b4 Na2 e6 Bxc4': ('Bb7', 'a5'),  # 27% of players, not 3%
}
