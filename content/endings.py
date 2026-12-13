"""Endings: the kinds of ending the Endings tab plays, and the endings course built from the house player's games.

Everything the player reads follows the house rules: plain words from the player's side, no notation. Positions are
FEN strings; arrows and circles are squares with a colour letter (g green, r red, b blue, y amber) and never shown as
text. pipeline/build_endings.py checks every position (legal, and won, drawn or mate as the text says, with the exact
tables or Stockfish), makes the positions of each kind, the lines to play along and the steps' practice, and writes
data/build/data_endings.json.

The house player's games (pipeline/scan_endings.py, data/endings_scan.json): 68 of 150 games reached an ending, 51 of
them with the house player winning, and 41 of those were won. The ten that got away: four on the clock, two with mate
on the back rank let in, a mate in one missed, a check that let a perpetual in, a rook skewer missed, a king that
walked into a knight fork, and two pawn endings (a pawn pushed when the king had to go).
"""

# The kinds, in the order the Endings tab shows them, group by group. goal: mate (play to mate), queen (promote and keep
# the win), hold (keep the draw for `hold` of your moves), win (a mate, a pawn queened, their king left alone, or from a
# start short of +8, the engine at +9). how: the exact table that judges it ('kqk', 'krk', 'kpk'), 'bare' (a lone king against two pieces: only a
# stalemate or a piece left to be taken throws it away), 'mate' (a mate to find: a move counts only while the mate is
# still there within the moves it should take) or 'engine'. idea: the pictures the tab shows before a game (a board,
# a heading, one line), checked by the build: every green arrow that is a move for the side to move must be a good one.
KINDS = [
  # ---- the mates every player needs
  dict(id='q', r=800, group='Mates', name='Queen mate', goal='mate', how='kqk', n=12, idea=[
    dict(fen='8/8/8/3k4/8/2Q5/8/4K3 b - - 0 1', arrows=['c3c8g', 'c3h3g'], h='Box the king in',
         t="Put the queen a knight's jump from the king. It holds a row and a file, and the king can't reach it."),
    dict(fen='7k/8/8/6Q1/8/2K5/8/8 b - - 0 1', circles=['h7y', 'h8y'], h='Stop at two squares',
         t='Once the king is down to two squares on the edge, stop squeezing: one more and it is stalemate.'),
    dict(fen='7k/6Q1/6K1/8/8/8/8/8 b - - 0 1', circles=['g7g'], h='The mate',
         t='The queen checks next to the king with your king guarding it.')]),
  dict(id='r', r=900, group='Mates', name='Rook mate', goal='mate', how='krk', n=12, idea=[
    dict(fen='8/8/3k4/8/7R/8/4K3/8 b - - 0 1', arrows=['h4a4g'], h='Cut the king off',
         t="The rook holds a row. Their king can't cross it."),
    dict(fen='8/8/3k4/8/3K3R/8/8/8 w - - 0 1', arrows=['h4h6g'], h='Check when the kings face each other',
         t='Kings face to face with one square between: a check on the row pushes their king back.'),
    dict(fen='3k4/8/3K4/8/8/8/8/7R w - - 0 1', arrows=['h1h8g'], h='The mate',
         t='On the edge with the kings face to face, the check on the last row mates.')]),
  dict(id='rr', r=700, group='Mates', name='Two rooks', goal='mate', how='bare', n=8, idea=[
    dict(fen='8/8/3k4/R7/8/8/8/1R2K3 w - - 0 1', arrows=['b1b6g'], h='The ladder',
         t='One rook holds a row, the other checks on the next one. The king steps back each time.'),
    dict(fen='3k4/R7/8/8/8/8/8/1R2K3 w - - 0 1', arrows=['b1b8g'], h='Mate on the edge',
         t='When the king reaches the edge, the next check mates. A rook the king comes at moves to the far end of its row.')]),
  dict(id='bb', r=1400, group='Mates', name='Two bishops', goal='mate', how='bare', n=8, idea=[
    dict(fen='8/8/8/3k4/8/2BB4/8/4K3 b - - 0 1', arrows=['c3h8b', 'd3h7b'], h='A wall of bishops',
         t="Side by side, the two bishops cover two diagonals the king can't cross."),
    dict(fen='7k/5B2/6K1/4B3/8/8/8/8 b - - 0 1', arrows=['e5h8g'], h='Mate in the corner',
         t='Your king comes close, one bishop takes the last free square and the other checks.')]),
  dict(id='bn', r=1900, group='Mates', name='Bishop and knight', goal='mate', how='bare', n=8, idea=[
    dict(fen='8/8/8/4k3/8/8/8/2K1NB2 w - - 0 1', circles=['a8g', 'h1g'], h='The right corner',
         t='The mate only works in a corner of your bishop\'s colour. Drive the king to one of those two.'),
    dict(fen='k7/3N4/1K6/3B4/8/8/8/8 b - - 0 1', arrows=['d5a8g'], h='The mate',
         t='Your king in front, the knight on the square next to the corner, the bishop checks along the diagonal.')]),
  # ---- named mating patterns: find the mate
  dict(id='br', r=900, group='Mating patterns', name='Back-rank mate', goal='win', how='engine', idea=[
    dict(fen='6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1', arrows=['a1a8g'], h='The back-rank mate',
         t='A king behind its own pawns has no square. A rook check on the last row mates.'),
    dict(fen='r5k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1', arrows=['h2h3g'], circles=['h2g'], h='Give your king air',
         t='One pawn step gives your king a square. Make it before your rook leaves the back row.')]),
  dict(id='smo', r=1000, group='Mating patterns', name='Smothered mate', goal='mate', how='mate', n=8, idea=[
    dict(fen='6rk/6pp/8/4N3/8/8/6PP/6K1 w - - 0 1', arrows=['e5f7g'], h='Smothered mate',
         t='The king is walled in by its own pieces. A knight check is mate.'),
    dict(fen='5r1k/6pp/7N/3Q4/8/8/6PP/6K1 w - - 0 1', arrows=['d5g8g', 'h6f7g'], h='Give the queen to close the wall',
         t='The queen checks on the corner square. The rook has to take it, and the knight mates.')]),
  dict(id='ana', r=1100, group='Mating patterns', name="Anastasia's mate", goal='mate', how='mate', n=8, idea=[
    dict(fen='5r2/4N1pk/8/8/8/3R4/6PP/6K1 w - - 0 1', arrows=['d3h3g'], circles=['g8b', 'g6b'], h="Anastasia's mate",
         t="The knight takes the squares beside the king, its own pawn the one in front. A rook check down the edge mates."),
    dict(fen='5r1k/4N1pp/8/7Q/8/3R4/6PP/6K1 w - - 0 1', arrows=['h5h7g', 'd3h3g'], h='Clear the edge first',
         t='The queen takes the pawn in front of the king with check. When the king takes back, the rook mates.')]),
  dict(id='ara', r=1000, group='Mating patterns', name='Arabian mate', goal='mate', how='mate', n=8, idea=[
    dict(fen='7k/1R6/5N2/8/8/8/6PP/6K1 w - - 0 1', arrows=['b7h7g'], h='Arabian mate',
         t='The rook checks next to the cornered king. The knight guards it and takes the other square.'),
    dict(fen='7k/1R6/8/p7/6N1/8/6PP/6K1 w - - 0 1', arrows=['g4f6g'], h='Bring the knight first',
         t='With the rook on the seventh row, the knight step leaves the king no square. The rook mates next.')]),
  dict(id='hook', r=1100, group='Mating patterns', name='Hook mate', goal='mate', how='mate', n=8, idea=[
    dict(fen='5k2/4R1pp/3N4/4P3/8/8/6PP/6K1 w - - 0 1', arrows=['e7e8g'], h='Hook mate',
         t='The rook checks beside the king, the knight guards the rook, and the pawn guards the knight.')]),
  dict(id='vuk', r=1200, group='Mating patterns', name="Vuković's mate", goal='mate', how='mate', n=8, idea=[
    dict(fen='4k3/R7/4NK2/8/8/8/8/8 w - - 0 1', arrows=['a7e7g'], circles=['d8b', 'f8b'], h="Vuković's mate",
         t='A rook check next to the king on the edge, guarded by your king. The knight takes the squares on both sides.')]),
  dict(id='bod', r=1200, group='Mating patterns', name="Boden's mate", goal='mate', how='mate', n=8, idea=[
    dict(fen='2kr4/p2n1ppp/8/8/5B2/8/PP2BPPP/6K1 w - - 0 1', arrows=['e2a6g'], circles=['b8b', 'c7b'], h="Boden's mate",
         t="Two bishops on crossing diagonals. The king's own rook and knight block it in."),
    dict(fen='2kr3r/pp1n1ppp/2p5/8/5B2/5Q2/PPP1BPPP/6K1 w - - 0 1', arrows=['f3c6g', 'e2a6g'], h='Open the diagonal',
         t='Give the queen on the pawn in front of the king. When a pawn takes it, the bishop mates.')]),
  dict(id='dbm', r=1100, group='Mating patterns', name='Double bishop mate', goal='mate', how='mate', n=8, idea=[
    dict(fen='r6k/7p/8/8/2B5/8/6PP/2B3K1 w - - 0 1', arrows=['c1b2g'], circles=['g8b'], h='Double bishop mate',
         t='One bishop checks down the long diagonal, the other takes the square next to the king.')]),
  dict(id='blk', r=1200, group='Mating patterns', name="Blackburne's mate", goal='mate', how='mate', n=8, idea=[
    dict(fen='5rk1/5p2/8/6N1/8/3B4/1B4PP/6K1 w - - 0 1', arrows=['d3h7g'], circles=['g7b', 'h8b'], h="Blackburne's mate",
         t='A bishop on the long diagonal holds the corner. The other bishop checks next to the king, guarded by the knight.')]),
  dict(id='mor', r=1100, group='Mating patterns', name="Morphy's mate", goal='mate', how='mate', n=8, idea=[
    dict(fen='7k/7p/8/8/8/4B3/PPP5/2K3R1 w - - 0 1', arrows=['e3d4g'], h="Morphy's mate",
         t='The rook holds the file next to the cornered king, its own pawn blocks the rest, and the bishop checks.'),
    dict(fen='5rk1/5ppp/5B2/8/8/6R1/5PPP/6K1 w - - 0 1', arrows=['g3g7g'], h='Open the long diagonal',
         t='The rook takes next to the king with check. Once the king is in the corner, the rook steps aside and the bishop mates.')]),
  dict(id='gre', r=1100, group='Mating patterns', name="Greco's mate", goal='mate', how='mate', n=8, idea=[
    dict(fen='7k/6p1/8/8/2B5/3R4/6PP/6K1 w - - 0 1', arrows=['d3h3g'], circles=['g8b'], h="Greco's mate",
         t='The bishop takes the square in front of the king, its own pawn blocks the other, and a rook mates on the edge.'),
    dict(fen='5r1k/6pp/8/5P1Q/2B5/3R4/6PP/6K1 w - - 0 1', arrows=['h5h7g', 'd3h3g'], h='Sacrifice on the edge first',
         t='The queen takes the pawn next to the king with check. After the king takes, the rook mates on that file.')]),
  dict(id='ope', r=1200, group='Mating patterns', name='Opera mate', goal='mate', how='mate', n=8, idea=[
    dict(fen='4kb1r/5ppp/8/6B1/8/8/5PPP/3R2K1 w - - 0 1', arrows=['d1d8g'], circles=['e7b'], h='Opera mate',
         t='A rook check on the back row, guarded by a bishop that also takes the square in front of the king.'),
    dict(fen='4kb1r/3n1ppp/4p3/6B1/8/1Q6/5PPP/2KR4 w - - 0 1', arrows=['b3b8g', 'd1d8g'], h='Pull the guard away',
         t='The queen check makes the knight take it, and that opens the file for the rook.')]),
  dict(id='epa', r=1000, group='Mating patterns', name='Epaulette mate', goal='mate', how='mate', n=8, idea=[
    dict(fen='3rkr2/pp4pp/8/8/8/1Q6/6PP/6K1 w - - 0 1', arrows=['b3e6g'], circles=['d7b', 'f7b'], h='Epaulette mate',
         t="The king's own rooks stand on both sides of it. A queen check from two squares in front mates.")]),
  dict(id='dam', r=1000, group='Mating patterns', name="Damiano's mate", goal='mate', how='mate', n=8, idea=[
    dict(fen='5rk1/5p2/6P1/8/8/8/5PP1/6KQ w - - 0 1', arrows=['h1h7g'], circles=['g6g'], h="Damiano's mate",
         t='A pawn guards the square next to the king. The queen goes there and mates.')]),
  dict(id='lol', r=1000, group='Mating patterns', name="Lolli's mate", goal='mate', how='mate', n=8, idea=[
    dict(fen='6k1/5p1p/5PpQ/8/8/8/5PPP/6K1 w - - 0 1', arrows=['h6g7g'], circles=['f6g'], h="Lolli's mate",
         t='A pawn deep in their camp guards the square in front of the king. The queen lands on it with mate.'),
    dict(fen='5rk1/5p1p/5Pp1/8/8/8/3Q1PPP/6K1 w - - 0 1', arrows=['d2h6g'], h='Bring the queen first',
         t='The queen step threatens the mate, and nothing stops it.')]),
  dict(id='kbx', r=1100, group='Mating patterns', name='Kill box mate', goal='mate', how='mate', n=8, idea=[
    dict(fen='1R6/7k/5Q2/8/8/8/6PP/6K1 w - - 0 1', arrows=['b8h8g'], h='Kill box mate',
         t='The rook checks next to the king and the queen guards it from one square away on the diagonal: the king is boxed in.')]),
  dict(id='bsw', r=1300, group='Mating patterns', name='Blind swine mate', goal='mate', how='mate', n=8, idea=[
    dict(fen='5rk1/1RR3pp/8/8/8/8/6PP/6K1 w - - 0 1', arrows=['c7g7g'], h='Two rooks on the seventh',
         t='Doubled on the seventh row, the rooks take the pawns in front of the king with check until it has no square.')]),
  # ---- king and pawn
  dict(id='kp', r=1000, group='Pawn endings', name='King and pawn', goal='queen', how='kpk', n=12, idea=[
    dict(fen='8/4k3/8/8/4P3/8/4K3/8 w - - 0 1', circles=['d6g', 'e6g', 'f6g'], h='The key squares',
         t='Get your king to one of the three squares two rows in front of the pawn, and the pawn queens.'),
    dict(fen='8/8/4k3/8/3K4/4P3/8/8 w - - 0 1', arrows=['d4e4g', 'e3e4r'], h='King first',
         t='Step the king up and take the opposition (green). The pawn push (red) lets their king stand in front of it.')]),
  dict(id='kpd', r=1100, group='Pawn endings', name='Stop the pawn', goal='hold', how='kpk', n=10, hold=10, idea=[
    dict(fen='8/8/8/4k3/P7/8/8/7K b - - 0 1', arrows=['a4a8b', 'a4e8b'], h='The square of the pawn',
         t='Draw the square from the pawn to the last row. A king that can step into it catches the pawn.'),
    dict(fen='4k3/8/8/4K3/4P3/8/8/8 b - - 0 1', arrows=['e8e7g'], h='Keep the opposition',
         t='In front of the pawn, keep your king facing theirs with one square between. Then their king has to give way.')]),
  dict(id='opp', r=1200, group='Pawn endings', name='The opposition', goal='queen', how='kpk', n=10, idea=[
    dict(fen='8/8/4k3/8/4K3/4P3/8/8 b - - 0 1', circles=['e5y'], h='The opposition',
         t='Kings face to face with one square between: the side that has to move gives way.'),
    dict(fen='2k5/8/8/8/8/1K2P3/8/8 w - - 0 1', arrows=['b3c4g'], circles=['c5y', 'c6y', 'c7y'], h='From afar',
         t='Three squares between the kings works the same way. Take it from afar and their king has to give way first.')]),
  dict(id='rpk', r=1100, group='Pawn endings', name='The edge pawn', goal='hold', how='kpk', n=10, hold=8, idea=[
    dict(fen='k7/8/K7/P7/8/8/8/8 w - - 0 1', circles=['a8r'], h='The edge pawn',
         t='With a pawn on the edge, a king that gets to the corner holds the draw.'),
    dict(fen='8/8/8/2k5/7P/5K2/8/8 b - - 0 1', arrows=['c5d6g'], circles=['h8g'], h='Run for the corner',
         t='Head straight for the corner in front of the pawn, or for the squares beside it.')]),
  dict(id='race', r=1300, group='Pawn endings', name='Races', goal='win', how='engine', idea=[
    dict(fen='8/7p/5K2/1p6/8/PPk5/2P5/8 w - - 1 42', arrows=['f6g5g', 'a3a4r'], h='Count the race',
         t='Count the moves each side needs. Here your king had to go and take their last pawn (green).')]),
  dict(id='bt', r=1400, group='Pawn endings', name='Breakthrough', goal='queen', how='engine', idea=[
    dict(fen='7k/ppp5/8/PPP5/8/8/8/7K w - - 0 1', arrows=['b5b6g'], h='The breakthrough',
         t='Three pawns against three: give one, and another of yours runs through.')]),
  dict(id='tri', r=1700, group='Pawn endings', name='Triangulation', goal='win', how='engine', n=8, idea=[
    dict(fen='8/1p1k4/1P6/2PK4/8/8/8/8 w - - 0 1', circles=['d5g', 'e5g', 'd4g'], h='Triangulation',
         t='Your king has three squares where theirs has two. Walk the triangle, and the same position comes back with them to move.'),
    dict(fen='8/1p1k4/1P6/2PK4/8/8/8/8 w - - 0 1', arrows=['c5c6r'], h="Don't push yet",
         t='The pawn push lets their king block it. Win the move first, then walk in.')]),
  dict(id='reti', r=1800, group='Pawn endings', name='The Réti manoeuvre', goal='hold', how='engine', n=4, hold=8, idea=[
    dict(fen='7K/8/k1P5/7p/8/8/8/8 w - - 0 1', arrows=['h8g7g', 'g7f6g'], h='Two jobs at once',
         t='Walk the diagonal: the king closes in on their pawn and on your own at the same time.')]),
  # ---- passed pawns
  dict(id='out', r=1300, group='Passed pawns', name='Outside passed pawn', goal='win', how='engine', n=8, idea=[
    dict(fen='8/5p1p/4k1p1/8/P7/4K1P1/5P1P/8 w - - 0 1', arrows=['a4a5g'], h='The outside passed pawn',
         t='A passed pawn far from the kings pulls their king away. Then yours takes the other pawns.')]),
  dict(id='pro', r=1400, group='Passed pawns', name='Protected passed pawn', goal='win', how='engine', n=8, idea=[
    dict(fen='8/5p1p/6p1/3k4/1P6/2P2K2/5P1P/8 w - - 0 1', arrows=['f3g4g'], circles=['b4g'], h='The protected passed pawn',
         t='A passed pawn guarded by a pawn keeps their king busy for good. Your king walks over and takes the other wing.')]),
  dict(id='con', r=1500, group='Passed pawns', name='Two pawns against a rook', goal='queen', how='engine', n=8, idea=[
    dict(fen='8/2K5/8/3PP3/8/8/1r6/6k1 w - - 0 1', arrows=['e5e6g'], h='Two pawns against a rook',
         t='Two pawns side by side, far from their king, can beat a rook. Push the front one and keep them together.')]),
  dict(id='tar', r=1500, group='Passed pawns', name='Rook behind the passed pawn', goal='win', how='engine', n=8, idea=[
    dict(fen='r2k4/6p1/5p1p/P7/8/4KP2/R5PP/8 w - - 0 1', arrows=['a5a6g'], circles=['a2g', 'a8r'], h='Behind the passed pawn',
         t='Your rook behind your passed pawn gets stronger with every push. Theirs in front of it only gets more stuck.')]),
  # ---- rook endings
  dict(id='luc', r=1400, group='Rook endings', name='Lucena', goal='queen', how='engine', n=6, idea=[
    dict(fen='3K4/3P2k1/8/8/5R2/8/2r5/8 b - - 0 1', arrows=['d8e7g'], circles=['f4g'], h='Build a bridge',
         t='Rook to the fourth row first. Then your king walks out, and when the checks run out the rook blocks them.')]),
  dict(id='phi', r=1500, group='Rook endings', name='Philidor', goal='hold', how='engine', n=6, hold=10, idea=[
    dict(fen='4k3/7R/r7/4P3/4K3/8/8/8 b - - 0 1', me='b', circles=['a6g', 'b6g', 'c6g', 'd6g', 'e6g', 'f6g', 'g6g'], h='Hold the third row',
         t="Defending, keep your rook on your third row so their king can't come up."),
    dict(fen='4k3/7R/r3P3/4K3/8/8/8/8 b - - 0 1', me='b', arrows=['a6a1g'], h='Then check from behind',
         t='Once their pawn steps up, your rook goes to the far end and checks from behind.')]),
  dict(id='cut', r=1300, group='Rook endings', name='King cut off', goal='queen', how='engine', n=6, idea=[
    dict(fen='r7/8/6k1/8/3P4/8/3K4/4R3 b - - 0 1', arrows=['e1e8g'], h='Cut the king off',
         t='Your rook on the file between the kings keeps their king away from your pawn.')]),
  dict(id='van', r=1800, group='Rook endings', name='Vančura', goal='hold', how='engine', n=8, hold=8, idea=[
    dict(fen='R7/2r3k1/P7/8/3K4/8/8/8 b - - 0 1', me='b', arrows=['c7c6g'], h='Hit the pawn from the side',
         t='Against a rook in front of its edge pawn, attack the pawn from the side and keep your king near the other corner.')]),
  dict(id='ssd', r=1800, group='Rook endings', name='Short side defence', goal='hold', how='engine', n=8, hold=8, idea=[
    dict(fen='7k/4K3/r4P2/8/8/8/1R6/8 b - - 0 1', me='b', arrows=['a6a7g'], h='Check from the long side',
         t='Your king on the short side of the pawn, your rook on the long side: from far away its checks never run out.')]),
  dict(id='rp', r=1600, group='Rook endings', name='Rook against pawn', goal='win', how='engine', n=8, idea=[
    dict(fen='8/8/6R1/8/8/kp6/5K2/8 w - - 0 1', arrows=['g6a6g'], h='Push the king off the pawn',
         t='Use the rook to keep their king away from the pawn while yours comes back to take it.')]),
  dict(id='r7', r=1500, group='Rook endings', name='Rook on the seventh', goal='win', how='engine', n=8, idea=[
    dict(fen='3r2k1/1R3ppp/p7/8/8/6P1/5P1P/6K1 w - - 0 1', arrows=['b7a7g'], h='Rook on the seventh',
         t='On the seventh row your rook takes pawns from the side and keeps their king on its back row.')]),
  # ---- minor pieces
  dict(id='wb', r=1500, group='Minor pieces', name='The wrong bishop', goal='hold', how='engine', n=8, hold=8, idea=[
    dict(fen='8/8/4k3/P7/8/2B5/7K/8 b - - 0 1', me='b', arrows=['e6d7g'], circles=['a8g'], h='The wrong bishop',
         t="An edge pawn and a bishop that can't cover the corner: get your king into that corner and it is a draw.")]),
  dict(id='np', r=1700, group='Minor pieces', name='Knight against pawn', goal='hold', how='engine', n=8, hold=8, idea=[
    dict(fen='8/8/8/8/3k4/8/1K1p4/6N1 w - - 0 1', arrows=['g1f3g'], circles=['d1g'], h='Knight against pawn',
         t='The knight stops a pawn by guarding a square in front of it. Check first when the king would cover that square.')]),
  dict(id='stm', r=1800, group='Minor pieces', name="Stamma's mate", goal='mate', how='mate', n=6, idea=[
    dict(fen='8/8/8/N7/8/p7/8/k2K4 w - - 0 1', arrows=['d1c2g'], h="Stamma's mate",
         t='A king stuck in front of its own edge pawn can be mated by a king and knight. Box it in, then the knight checks.')]),
  # ---- queens
  dict(id='qp', r=1500, group='Queen endings', name='Queen against a pawn', goal='win', how='engine', n=6, idea=[
    dict(fen='8/8/8/8/5Q2/6K1/3p4/3k4 w - - 0 1', arrows=['g3f2g'], h='Check it into the way',
         t='Check until their king has to stand in front of its pawn. Then bring your king one step closer.')]),
  dict(id='qpd', r=1800, group='Queen endings', name='Queen against an edge pawn', goal='hold', how='engine', n=8, hold=8, idea=[
    dict(fen='8/2K5/8/8/8/k7/p7/7Q b - - 0 1', me='b', arrows=['a3b2g'], h='The stalemate trick',
         t='With a bishop or rook pawn on the seventh, hide your king beside it: taking the pawn would be stalemate.')]),
  dict(id='qr', r=2000, group='Queen endings', name='Queen against rook', goal='mate', how='engine', n=8, idea=[
    dict(fen='2rk4/6K1/Q7/8/8/8/8/8 w - - 0 1', arrows=['a6d6g'], h='Fork the rook',
         t="Push their king to the edge, then look for the check that also hits the rook. A rook that strays from its king is lost.")]),
  dict(id='mine', r=1200, group='From your games', name='Your endings', goal='win', how='engine'),
]

# Named mating patterns: the positions the build starts from, each a mate in one, two or three for the side to move,
# with one first move that mates in time. The build turns each one around (mirrored, and with the colours swapped),
# adds a few pawns away from the king, and keeps the ones Stockfish says still have that one quickest mate.
PATTERNS = {
  'smo': ['6rk/6pp/8/4N3/8/8/6PP/6K1 w - - 0 1', '5r1k/6pp/7N/3Q4/8/8/6PP/6K1 w - - 0 1', '5rk1/5Npp/8/8/8/1Q6/6PP/6K1 w - - 0 1'],
  'ana': ['5r2/4N1pk/8/8/8/3R4/6PP/6K1 w - - 0 1', '5r1k/4N1pp/8/7Q/8/3R4/6PP/6K1 w - - 0 1'],
  'ara': ['7k/1R6/5N2/8/8/8/6PP/6K1 w - - 0 1', '7k/1R6/8/p7/6N1/8/6PP/6K1 w - - 0 1'],
  'hook': ['5k2/4R1pp/3N4/4P3/8/8/6PP/6K1 w - - 0 1', '5k2/6pp/3N4/2P5/8/8/6PP/4R1K1 w - - 0 1'],
  'vuk': ['4k3/R7/4NK2/8/8/8/8/8 w - - 0 1', '4k3/R7/5K2/8/3N4/8/8/8 w - - 0 1'],
  'bod': ['2kr4/p2n1ppp/8/8/5B2/8/PP2BPPP/6K1 w - - 0 1', '2kr3r/pp1n1ppp/2p5/8/5B2/5Q2/PPP1BPPP/6K1 w - - 0 1'],
  'dbm': ['r6k/7p/8/8/2B5/8/6PP/2B3K1 w - - 0 1'],
  'blk': ['5rk1/5p2/8/6N1/8/3B4/1B4PP/6K1 w - - 0 1'],
  'mor': ['7k/7p/8/8/8/4B3/PPP5/2K3R1 w - - 0 1', '5rk1/5ppp/5B2/8/8/6R1/5PPP/6K1 w - - 0 1'],
  'gre': ['7k/6p1/8/8/2B5/3R4/6PP/6K1 w - - 0 1', '5r1k/6pp/8/5P1Q/2B5/3R4/6PP/6K1 w - - 0 1'],
  'ope': ['4kb1r/5ppp/8/6B1/8/8/5PPP/3R2K1 w - - 0 1', '4kb1r/3n1ppp/4p3/6B1/8/1Q6/5PPP/2KR4 w - - 0 1'],
  'epa': ['3rkr2/pp4pp/8/8/8/1Q6/6PP/6K1 w - - 0 1'],
  'dam': ['5rk1/5p2/6P1/8/8/8/5PP1/6KQ w - - 0 1'],
  'lol': ['6k1/5p1p/5PpQ/8/8/8/5PPP/6K1 w - - 0 1', '5rk1/5p1p/5Pp1/8/8/8/3Q1PPP/6K1 w - - 0 1'],
  'kbx': ['1R6/7k/5Q2/8/8/8/6PP/6K1 w - - 0 1'],
  'bsw': ['5rk1/1RR3pp/8/8/8/8/6PP/6K1 w - - 0 1'],
}

# Endings made from a few classic positions turned around (and, for triangulation, moved along the board), each kept
# only when Stockfish agrees.
VARIANTS = {
  'tri': ['8/1p1k4/1P6/2PK4/8/8/8/8 w - - 0 1'],
  'reti': ['7K/8/k1P5/7p/8/8/8/8 w - - 0 1'],
}

# Positions given by hand, kind by kind. The side to move is the player. Each is checked by the build.
FIXED = {
  'br': [
    '6k1/5ppp/8/8/8/8/r4PPP/1R4K1 w - - 0 1',            # mate on the last row
    '2r3k1/5ppp/8/8/8/8/3R1PPP/3R2K1 w - - 0 1',          # doubled rooks: the first check is taken, the second mates
    'r5k1/5ppp/8/8/8/8/1Q3PPP/1R4K1 w - - 0 1',           # queen and rook: the queen check is taken, the rook mates
    '6k1/1R3ppp/8/8/8/8/r4PPP/6K1 w - - 0 1',             # rook on the seventh
    '3r2k1/1RB2ppp/1p2p3/b2p4/3P4/4P2P/5PPK/r7 b - - 7 29',   # your game: keep your back row covered
    '3r2k1/5p2/R3bBp1/7p/1KP4P/1P4P1/8/1r6 b - - 1 34',       # your game: keep your back row covered
  ],
  'race': [
    '8/7p/5K2/1p6/8/PPk5/2P5/8 w - - 1 42',               # your game: the king has to go and take the last pawn
    '8/2p2p2/8/p1pk3p/5p1P/1PK2P2/P4P2/8 b - - 1 32',     # your game: the king leads, not the pawn
    '8/5p1p/4k1p1/8/P7/4K1P1/5P1P/8 w - - 0 1',           # the outside passed pawn
    '8/5pk1/6p1/7p/7P/6P1/1p3PK1/8 b - - 0 1',
  ],
  'bt': [
    '7k/ppp5/8/PPP5/8/8/8/7K w - - 0 1',
    'k7/5ppp/8/5PPP/8/8/8/K7 w - - 0 1',
    '7k/8/ppp5/8/PPP5/8/8/K7 w - - 0 1',
  ],
}

# Positions from the house player's own games (pipeline/scan_endings.py), the position before the move that let the
# win go, with the house player to move. key: date and opponent. why: one line about what happened.
MINE = [
  dict(key='2026.07.09 gfrasti', fen='8/p2R4/1p3p1p/2p5/1P1R2P1/4kPK1/2r4P/8 w - - 0 40', why='The other rook gave check and the king took the rook that had the mate.'),
  dict(key='2026.07.13 Datmo', fen='3r2k1/1RB2ppp/1p2p3/b2p4/3P4/4P2P/5PPK/r7 b - - 7 29', why='One rook move let a mate in on your back row.'),
  dict(key='2026.07.09 TiepiMT', fen='3r2k1/5p2/R3bBp1/7p/1KP4P/1P4P1/8/1r6 b - - 1 34', why='One rook move let a mate in on your back row.'),
  dict(key='2026.10.14 abood_almuss', fen='Q7/5p1p/4pBpk/1p2Pq2/1P3P2/2p5/5PKP/8 w - - 3 37', why='A queen check let the other queen check forever.'),
  dict(key='2026.07.09 TheLuisGambit25', fen='8/8/4b2R/p1r2k2/K7/1P6/P7/8 w - - 7 78', why='A rook check would have won the rook behind the king.'),
  dict(key='2026.07.11 quzibek', fen='8/p3k1pp/1pN5/8/P7/1b4P1/5K1P/8 b - - 0 34', why='The king stepped into a knight fork.'),
  dict(key='2026.07.12 zz_ny', fen='8/7p/5K2/1p6/8/PPk5/2P5/8 w - - 1 42', why='A pawn push let their king take your pawns. Your king had to come back first.'),
  dict(key='2026.10.14 Eschoir', fen='8/2p2p2/8/p1pk3p/5p1P/1PK2P2/P4P2/8 b - - 1 32', why='A pawn step instead of a king step threw the win away.'),
  dict(key='2026.07.10 steny35', fen='8/p1k3p1/p4p1p/4rp1P/3N4/b1PK4/P1P2PP1/1R6 w - - 6 30', why='The pawn took one step where two would have hit the rook.'),
]

# The course: eight endings, each taught a step at a time (`walk`): one line written by hand and cut into its steps, a rule
# for each step and a reason for every move of yours. Each step is watched first, then played alone from where it starts
# (at least three moves of yours: a shorter step starts its practice earlier in the line), with no arrow; the build
# judges every other move at each of them. A step's `id` stays with it when steps are added, merged or moved (a record
# of a step done is kept by it), and `v` gives a whole line that changed a new id. One question per step after watching
# it was sent back as one move with the arrow just gone. Then the endings to win (or hold) without a slip and without a
# hint, `need` of them: the first is the whole line's start, played alone with no arrow; the others are positions of the
# unit's `kinds`, near the player's level. There is no checkpoint: its questions were the steps' positions again, and a
# game won alone is the test. `slides`: the pictures on the unit's page (a kind's name for its manual). Everything else
# the Endings tab holds (the named mates, pawn races, the other rook, minor-piece and queen endings) is practised there,
# each kind with its pictures: a unit that was pictures and a quiz was sent back as filling space. `mine`: what the
# house player's own games add to a unit (its line under the title, a picture, a question after its last step); nobody
# else sees it.
UNITS = []
LIB = [
  dict(id='eg-q', title='The queen mate', kinds=['q'], need=3,
       why='Queen and king against a lone king: the mate every won game can end in.',
       mine=dict(why='Four won endings ran out of time. A mate you can play without thinking saves the clock.'),
       slides=['q'],
       walk=dict(fen='8/8/8/3k4/8/8/8/Q3K3 w - - 0 1', steps=[
         dict(h="A knight's jump away", rule="Put your queen a knight's jump from their king. Each time it steps, jump again. No checks on the way: a check lets it out of the box.",
              moves='a1f6 d5e4 f6d6 e4f5 d6e7 f5f4',
              say=["A knight's jump from their king. The queen's row and file are two walls: their king is shut in the box below and beside her, and it can never step next to her.",
                   "It stepped, so the queen jumps again: a knight's jump away, and closer. The box is smaller.",
                   "Again a knight's jump. Their king is down to the three files on the right, and it can't come back up the board."]),
         dict(h='Bring your king', rule="The queen holds the box alone, so leave her where she is. Walk your king up to their king. On the edge, leave it two squares: one more taken is stalemate.",
              moves='e1f2 f4f5 f2g3 f5g6 g3g4 g6h6 g4f5 h6h5',
              say=["The queen keeps the box shut by herself. She can't mate alone, so your king starts walking.",
                   "Closer. Your king takes squares away as it comes.",
                   "Next to their king, which has to step to the edge.",
                   "Their king has two squares left, both on the edge. Your king steps up beside them, and it still has a move: no stalemate."]),
         dict(h='Mate', rule='Mate comes with the queen right beside their king, guarded by yours. Or along the edge, with your king taking the squares beside it. Before any queen move, look: is it check, or does their king keep a move? If neither, it is stalemate.',
              moves='e7h7',
              say=["The queen checks along the edge, and your king takes every square beside their king. Mate."]),
       ])),
  dict(id='eg-r', title='The rook mate', kinds=['r'], need=3,
       why='Rook and king against a lone king: the rook builds a box and your king helps it shrink.',
       mine=dict(why='You had mate in one with a rook and played a check that lost it.',
                 slides=[dict(fen='8/p2R4/1p3p1p/2p5/1P1R2P1/4kPK1/2r4P/8 w - - 0 40', arrows=['d4e4g', 'd7e7r'], h='Your game: look for mate first',
                              t='The rook check beside their king was mate (green): your pawn guards the rook, and your other rook takes the squares behind. The check you played (red) let the king take a rook.')],
                 tries=[dict(fen='8/p2R4/1p3p1p/2p5/1P1R2P1/4kPK1/2r4P/8 w - - 0 40', ask='Your game. Find the mate.')]),
       slides=['r'],
       walk=dict(fen='8/8/2k5/8/8/8/8/R3K3 w - - 0 1', steps=[
         dict(h='The box', rule="The rook's row and file are two walls, and their king lives in the box they make. Start by cutting it off.",
              moves='a1d1 c6c5 d1d3 c5c4',
              say=["The rook takes a file. Their king is shut in the three files to the left of it.",
                   "Now a row as well. The box is the corner above and to the left of the rook: 15 squares."]),
         dict(h='Rook and king take turns', rule="Each turn, ask: can the rook make the box smaller on a square where your king guards it, or where their king can't get at it? Then do it. If not, bring your king a step closer. If their king comes at the rook, guard it.",
              moves='e1d2 c4b4 d3c3 b4b5 d2d3 b5b6 c3c4 b6b7 c4c5 b7b6 d3c4 b6a6 c5b5 a6a7',
              say=["Their king has come at the rook. Guard it with your king: the walls stay where they are.",
                   "The rook steps one file in, with your king right behind it. The box loses a file: 10 squares.",
                   "No rook move shrinks the box safely now, so your king comes a step closer.",
                   "Their king stepped back and the rook follows. A row off the box: 8 squares.",
                   "And another row: 6 squares.",
                   "Their king came at the rook again. Your king guards it.",
                   "The rook takes the file next to the edge. Their king has three squares left, all on the edge."]),
         dict(h='Mate on the edge', rule="The mate needs the kings face to face with their king to move. Bring your king opposite. If you are ready and they don't face each other, pass a move with the rook, far along its row.",
              moves='c4c5 a7a6 c5c6 a6a7 c6c7 a7a6 b5c5 a6a7 c5a5',
              say=["Your king comes up beside the rook.",
                   "And on. It wants to stand opposite their king, with one file between them.",
                   "Your king is where it has to be. Their king steps between two squares.",
                   "The kings don't face each other, so pass a move: the rook slides along its row and still shuts the way down. Their king has one square to go to.",
                   "Now they face each other. The rook checks along the edge, and your king takes every square beside it. Mate."]),
       ])),
  dict(id='eg-kp', title='King and pawn: win it', kinds=['kp', 'opp'], need=3,
       why='One pawn left, and their king in its way. Your king goes first.',
       mine=dict(why='Two of your pawn endings got away. Every pawn ending ends up here.'),
       slides=['kp'],
       walk=dict(fen='8/8/8/4k3/8/3K4/4P3/8 w - - 0 1', goal='win', steps=[
         dict(id='s1', h='Your king goes first', rule="The king leads and the pawn waits behind it. Face their king: one square between you, and their move. When it steps aside, yours steps forward on the other side; when it comes back in front, face it again. Each time your king is a row higher.",
              moves='d3e3 e5d5 e3f4 d5e6 f4e4 e6f6 e4d5 f6e7 d5e5 e7f7 e5d6 f7f6',
              say=["In front of the pawn, face to face with their king. It is their move, so their king has to step aside, and yours gets past on the other side. Every other move here is a draw.",
                   "Their king stepped to the left, so yours goes forward on the right.",
                   "It came back in front. Face it again: their move, and it has to give way. This is the only move that wins.",
                   "Round the other side, and a row higher.",
                   "Face to face once more.",
                   "Round again. Your king is on the sixth row, and the pawn has not moved yet."]),
         dict(id='s3', h='Now the pawn', rule="With your king far ahead, the pawn walks up behind it. Stop it one row short of your king.",
              moves='e2e4 f6f7 e4e5 f7e8',
              say=["Your king holds the squares in front, so the pawn can come: two squares at once.",
                   "And one more. It stands right behind your king."]),
         dict(id='s4', h='Guard the last square', rule="Their king stands in front of the pawn one last time. Face it, never push into it. When it steps aside, take the seventh row beside the pawn's path, and the pawn walks through.",
              moves='d6e6 e8f8 e6d7 f8g7 e5e6 g7f6 e6e7 f6e5 e7e8q',
              say=["Their king got in front. Face it and it has to step aside. Pushing the pawn here would only draw.",
                   "Beside the square the pawn queens on. Your king guards the rest of its way.",
                   "Nothing can stop it now.",
                   "One more step.",
                   "A queen. The rest is the queen mate."]),
       ])),
  dict(id='eg-opp', title='King and pawn: hold it', kinds=['kpd', 'rpk'], need=3,
       why='The same ending from the other side: your king alone holds the draw.',
       slides=['kpd', 'rpk'],
       walk=dict(fen='8/8/4k3/8/3KP3/8/8/8 b - - 0 1', goal='hold', steps=[
         dict(h='Face their king', rule="Their king wants to step forward past its pawn. Stand face to face with it, one square between you: it can't come through.",
              moves='e6d6 e4e5 d6e6 d4e4',
              say=["Face their king. Any other move lets it step forward, and then the pawn wins.",
                   "The pawn checks. Step in front of it: that square is yours."]),
         dict(h='Straight back', rule="When you have to give ground, step straight back. From there you can face their king whichever side it comes up.",
              moves='e6e7 e4d5 e7d7 e5e6 d7e7 d5e5',
              say=["You have to step back. Straight back, in front of the pawn: the habit that holds this ending.",
                   "Their king came up on one side. Face it. This is the only move that holds.",
                   "Check. In front of the pawn again."]),
         dict(h='The last row', rule="On the last row it is the same, and now every move is the only one. Straight back, face their king, step in front of the pawn: they must give the pawn up or leave you no move.",
              moves='e7e8 e5d6 e8d8 e6e7 d8e8 d6e6',
              say=["Straight back once more. A step to the side loses: their king would get beside the square the pawn queens on.",
                   "Their king came up. Face it.",
                   "Check. Step in front of the pawn. Their king has to guard it, and that leaves you no move: stalemate, a draw."]),
       ])),
  dict(id='eg-rook', title='The Lucena position', kinds=['luc', 'cut'], need=3,
       why='Your pawn is one step from queening and your king stands in front of it. The bridge gets the king out.',
       mine=dict(why='Every rook ending you win with one pawn left heads for this position.'),
       slides=['cut', 'luc'],
       walk=dict(fen='3K4/3P1k2/8/8/8/8/2r5/4R3 w - - 0 1', goal='win', steps=[
         dict(id='s1', h='Send their king away, ready the rook', rule="Their king stands next to your pawn's file. A rook check sends it one file further off, and it can't come back. Then the rook goes to the fourth row: later it will block a check.",
              moves='e1f1 f7g7 f1f4 c2c1',
              say=["Check. Their king has to step away from the pawn, and your rook holds the file between them.",
                   "The rook steps up to the fourth row. Nothing happens yet: it is getting ready to block the checks your king will run into."]),
         dict(id='s3', h='Walk out and block the check', rule="Your king steps out from in front of the pawn and walks down toward your rook's row, a check at a time. On the fifth row the rook blocks, and the pawn queens.",
              moves='d8e7 c1e1 e7d6 e1d1 d6e6 d1e1 e6d5 e1d1 f4d4',
              say=["Your king steps out, on the side away from their king. The pawn is ready to queen, so their rook has to check.",
                   "Check. Step down a row, back onto the pawn's file.",
                   "Check again. Aside, and still coming down.",
                   "And down once more: on the fifth row your king stands next to the row your rook holds.",
                   "The bridge. The rook steps in front of the check with your king guarding it. No checks are left, and the pawn queens."]),
       ])),
  dict(id='eg-phi', title='The Philidor position', kinds=['phi'], need=2,
       why='A pawn down in a rook ending, with your king in front of the pawn: the third row holds it.',
       slides=['phi'],
       walk=dict(fen='4k3/7R/8/3KP3/8/8/8/r7 b - - 0 1', goal='hold', steps=[
         dict(h='Rook on the third row', rule="Your king stands on the square the pawn wants to queen on. Your rook takes the third row from your side, so their king can't step up to it. Then wait there.",
              moves='a1a6 h7b7 a6g6 e5e6',
              say=["The rook takes the row in front of their king. Their king can't step up beside your king, so it can't threaten mate.",
                   "Nothing to do but wait. Stay on the row, far from their king."]),
         dict(h='The pawn steps up: go to the far end', rule="The pawn stepping onto your rook's row is the signal. Their king has lost its shelter in front of the pawn: go to the far end of the board and check from behind.",
              moves='g6g1 d5d6 g1d1 d6e5 d1e1 e5f6 e1f1 f6e5 f1e1',
              say=["The pawn has stepped up, so their king can no longer hide in front of it. The rook drops to the far end of the board.",
                   "Their king came up to threaten mate. Check from behind: the only move.",
                   "And again. The pawn stands where their king wanted to hide.",
                   "Another check. From this far away their king can never reach the rook.",
                   "The checks never stop. A draw."]),
       ])),
  dict(id='eg-2b', title='Two bishops', kinds=['bb'], need=3,
       why='Side by side, the bishops march their king to the edge, then into a corner.',
       slides=['bb'],
       walk=dict(fen='8/8/8/4k3/8/8/8/2B1KB2 w - - 0 1', steps=[
         dict(h='King and bishops to the middle', rule='Bring your king and both bishops to the middle. End with the bishops side by side and your king next to them.',
              moves='e1e2 e5e4 c1e3 e4e5 e2d3 e5d5 e3d4 d5e6 d3e4 e6d6 f1c4 d6c6',
              say=["Your king first. Nothing in this mate happens without it, so it heads for the middle.",
                   "The first bishop comes out beside your king and takes two squares in front of their king.",
                   "Your king steps up a row. It will guard the squares the bishops step onto.",
                   "The bishop steps up beside your king. Their king has to give ground.",
                   "Your king takes the middle of the board. Their king is on its third row already.",
                   "The second bishop lands next to the first. Side by side their diagonals make a wedge: their king is shut in the 12 squares above it."]),
         dict(h='March up the board', rule='A row at a time: your king steps up first, then each bishop one square diagonally, so they cross over and stand side by side again.',
              moves='e4e5 c6d7 c4d5 d7c7 d4c5 c7d7 c5d6 d7e8 e5e6 e8d8',
              say=["Your king goes up a row first, so it can guard the bishops as they follow. For one move their king has more room. The bishops take it back at once.",
                   "The first bishop steps up, one square diagonally, right beside your king.",
                   "The second one steps up and they are side by side again, a row higher. Their king is down to six squares.",
                   "This bishop steps up once more and takes two squares on their king's row. It has to go to the edge.",
                   "Your king follows. Their king can't leave the edge any more."]),
         dict(h='Hold it there, and walk your king round', rule="With the bishops side by side on the sixth row their king has two squares on the edge. Walk your king behind them to the corner side: a knight's jump from the corner.",
              moves='d5c6 d8c8 e6d5 c8d8 d5c5 d8c8 c5b6 c8d8',
              say=["Side by side again, on the sixth row. Their king has two squares left, both on the edge.",
                   "The bishops hold it there by themselves, so your king is free to go. It walks behind them toward the nearer corner. (One step the other way, in front of their king, would have been stalemate.)",
                   "One more step round.",
                   "Your king is at its post, a knight's jump from the corner. From here it guards the two squares next to the corner."]),
         dict(h='Push it into the corner', rule='The bishops take the edge squares away one at a time, starting from the far side. Their king has to walk into the corner.',
              moves='d6c5 d8c8 c5e7 c8b8 c6d7 b8a8',
              say=["This bishop lets go for one move, to come round to the other side. Their king gets one square back, and that is all.",
                   "Now it takes the far square on the edge. Their king has to step toward the corner.",
                   "The other bishop takes the next square along. Only the corner and the square beside it are left."]),
         dict(h='Wait, check, mate', rule='Their king steps between the corner and the square beside it. Check when it stands beside the corner. If it is in the corner, pass a move first.',
              moves='e7d8 a8b8 d8c7 b8a8 d7c6',
              say=["Their king is in the corner, so it is not time to check. Taking its last square now would be stalemate. Pass a move with a bishop, and keep everything shut.",
                   "Now it stands beside the corner: check. It has to go back into the corner.",
                   "The other bishop checks along the long diagonal, and your king guards the squares beside it. Mate."]),
       ])),
  dict(id='eg-bnm', title='Bishop and knight', kinds=['bn'], need=2,
       why="The hardest of the basic mates, as a method: build a wall, walk your king round it, then the knight's W along the edge.",
       slides=['bn'],
       # the steps and the whole line this unit had before it was written again: a player who had done them keeps the unit passed
       was=dict(steps=['d1', 'd2', 's1', 's2', 's3', 's4'], whole='2'),
       # One line, 31 moves, and at every move of it their king plays a longest defence by the exact table (`defence`:
       # the build checks it): it stays in the middle while it can, goes for the dark corner, runs when the knight
       # drops back. `tag` names the rule of the method each move of yours follows, `opp` says why their king went
       # where it went, `show` rings the squares a move is about. cage='step': the board shows the squares their king
       # can step to. The step with its own `fen` is a side line: the other thing their king can do at that point.
       # In a reason, {braces} hold what is said only while the step is watched, with its picture: {watched|alone} gives
       # the words for the step played alone in its place (nothing is drawn there, and the next move is not named).
       walk=dict(fen='8/8/8/4k3/8/8/8/3KNB2 w - - 0 1', cage='step', defence='longest', v=3, steps=[
         dict(id='w1', h='Build the wall',
              rule="Your king goes to the middle first. The knight comes out beside it, on a square of your bishop's colour. Then the bishop, diagonally in front of the knight. Together they shut four squares in a row: a wall their king can't cross.",
              moves='d1d2 e5d4 e1d3 d4d5 d2e3 d5e6 f1g2 e6f5 g2e4 f5e6',
              tag=['King first', 'Knight beside it', 'King first', 'The wall', 'The wall'],
              say=["Your king leads. Nothing in this mate works until it stands in the middle, beside its pieces.",
                   "Beside your king, which guards it, and on a light square like your bishop: from a light square a knight covers dark ones. It takes {the two ringed|two} squares from their king.",
                   "Up beside the knight. Your king takes the two squares between the kings.",
                   "The bishop goes to the long diagonal.{ Its next move puts it diagonally in front of the knight (blue arrow).}",
                   "Check, and the wall stands. The knight covers two dark squares and the bishop two light ones: four in a row. Your king guards the bishop."],
              show=[None, dict(circles=['c5r', 'e5r']), dict(circles=['d4r', 'e4r']), dict(arrows=['g2e4b']), dict(circles=['c5r', 'd5r', 'e5r', 'f5r'])],
              opp=["It comes to meet you. In the middle it can't be mated, so that is where it wants to stay.",
                   "It sidesteps and stays in the middle.",
                   "Four squares are left to it, three of them backward. It steps back, as near the middle as it can.",
                   "It comes forward again the moment it can.",
                   "It can't cross the wall, so it steps back behind it."]),
         dict(id='p1', h='Walk your king to its post',
              rule="The wall holds the middle without your king now. Walk it to its post: two steps diagonally from the dark corner, where their king is going because your bishop can't check it there. Whenever the kings stand face to face with one square between and it is their move, their king has to give way.",
              moves='e3d4 e6e7 d4e5 e7f7 e5f5 f7f8 f5f6 f8g8',
              tag=['To the post', 'To the post', 'To the post', 'To the post'],
              say=["Your king sets off for its post{, ringed in green}: two steps diagonally from the dark corner{, ringed in red}. It has to go round its own bishop first.",
                   "Face to face with one square between, and it is their move. Your king holds the three squares between you, so theirs has to give way.",
                   "The same again: face to face, their move.",
                   "At its post, face to face with their king on the edge. Yours holds the three squares between you, and one is left each side."],
              show=[dict(circles=['f6g', 'h8r']), dict(circles=['d6r', 'e6r', 'f6r']), dict(circles=['e6r', 'f6r', 'g6r']), dict(circles=['e7r', 'f7r', 'g7r'])],
              opp=["It gives ground a row. Going the other way, toward a light corner, it would be mated four moves sooner.",
                   "It gives way toward the dark corner. Every other square is mated sooner.",
                   "Back to the edge.",
                   "Toward the dark corner. The other way it would be mated five moves sooner."]),
         dict(id='c1', h='Out of the dark corner',
              rule="Their king goes into the corner your bishop can't check. The knight checks it out again from the square in front of your king. After the check, the bishop shuts the square behind their king. If their king hasn't stepped yet, pass a move first.",
              moves='d3e5 g8h8 e5f7 h8g8 e4f5 g8f8 f5h7 f8e8',
              tag=['Knight over', 'Check', 'Pass', 'Shut the door'],
              say=["The wall has done its work. The knight comes over{: its next jump is the check from the square in front of your king (blue arrow)}.",
                   "The knight holds the corner square from now on, and their king has one square.",
                   "Everything stands right, and you only need it to be their move: their king has one square and must use it. The bishop slides one square along its own diagonal{, so it still guards the ringed square|, and guards what it guarded}.",
                   "The bishop takes the square their king just left. The way back to the dark corner is shut for good."],
              show=[dict(arrows=['e5f7b']), None, dict(circles=['h7r']), dict(circles=['g8r'])],
              opp=["Into the dark corner. Stepping the other way it would be mated five moves sooner.",
                   "Its only square.",
                   "Its only square.",
                   "Its only square: along the edge, toward the light corner."]),
         dict(id='r1', h='It runs for the middle',
              rule="The knight drops back, the first stroke of its W, and their king has two squares. If it steps away from the edge, don't chase it. Your king steps across beside the knight, the knight goes up to the next point of the W, and the bishop swings round in front. Three moves, and it is in a net.",
              moves='f7e5 e8d8 f6e6 d8c7 e5d7 c7b7 h7d3 b7c6',
              tag=['Drop back', 'Step across', 'Knight up', 'The net'],
              say=["The knight drops back: the first stroke of its W. Their king has two squares: back the way it came, or on along the edge.",
                   "Don't chase it with the knight. Your king steps across, level with it, and guards the square the knight goes to next.",
                   "The knight goes up: the second stroke of the W, guarded by your king. It takes {the two ringed|two} squares on the far side of their king, so there is no way round you.",
                   "The bishop swings round in front of it. Bishop and knight shut five squares in a chain, and your king holds the rest. It is in a net."],
              show=[dict(circles=['d7r']), dict(circles=['d7g']), dict(circles=['b6r', 'b8r']), dict(circles=['a6r', 'b6r', 'b5r', 'c5r', 'c4r'])],
              opp=["It runs on along the edge, away from the corner. That is its best try: turning back it would be mated three moves sooner.",
                   "Off the edge. Staying on it would be mated three moves sooner.",
                   "Still running, toward the open board.",
                   "It tries the square beside your knight. Every other square is mated sooner."]),
         dict(id='r2', h='Back to the edge',
              rule="Now shrink the net. The bishop goes round to the long diagonal, in two steps, and takes the two squares their king is stepping between. Back to the edge it goes, and your king steps across to face it. When it turns back, the bishop checks it from behind, then passes.",
              moves='d3e2 c6c7 e2f3 c7d8 e6d6 d8e8 f3h5 e8d8 h5f7 d8c8',
              tag=['Bishop round', 'Bishop round', 'Step across', 'Check', 'Pass'],
              say=["The bishop is going to the long diagonal, {two steps (blue arrow)|in two steps}. This first step still guards the {ringed }square beside their king.",
                   "The long diagonal. The bishop takes both squares their king was stepping between.",
                   "Your king steps across and faces it. The three squares between you are yours, and one is left each side.",
                   "It turned back, so the bishop checks it from behind. The knight holds the square beyond, and it has to come back your way.",
                   "One square down the same diagonal. The bishop still shuts the way back, and their king has to step."],
              show=[dict(arrows=['e2f3b'], circles=['b5r']), dict(circles=['b7r', 'c6r']), dict(circles=['c7r', 'e7r']), dict(circles=['f8r']), dict(circles=['e8r'])],
              opp=["Back a step. The other square would be mated three moves sooner.",
                   "Back to the edge.",
                   "It turns back toward the dark corner. On toward the light one it would be mated two moves sooner.",
                   "Its only square.",
                   "Its only square."]),
         dict(id='t1', h='If it turns back instead', fen='4k3/5N1B/5K2/8/8/8/8/8 w - - 0 1',
              rule="When the knight drops back, their king has two squares. You have seen it run. If it turns back instead, the knight checks from the next point of its W, and your king steps across twice as theirs is driven along the edge. When it turns back once more, the bishop checks, then passes. That is the position the last step ended in.",
              moves='f7e5 e8f8 e5d7 f8e8 f6e6 e8d8 e6d6 d8e8 h7g6 e8d8 g6f7 d8c8',
              tag=['Drop back', 'Check', 'Step across', 'Step across', 'Check', 'Pass'],
              say=["The same drop back as before. This time their king turns back.",
                   "From the next point of the W. The bishop holds the square behind their king, so it has to come your way.",
                   "Your king steps across, level with theirs, and guards the knight.",
                   "And again. Face to face on the edge, with one square left each side.",
                   "It turned back, so the bishop checks it from behind.",
                   "One square down the same diagonal. This is where the last step ended."],
              show=[dict(circles=['d7r']), dict(circles=['g8r']), None, dict(circles=['c7r', 'e7r']), None, dict(circles=['e8r'])],
              opp=["Back toward the dark corner, as far as it can get.",
                   "Its only square.",
                   "Its only square.",
                   "It turns back again.",
                   "Its only square.",
                   "Its only square."]),
         dict(id='w2', h='The W again',
              rule="The same again, two squares nearer the light corner. The knight drops back. If their king turns back, the knight checks, and your king steps across twice.",
              moves='d7c5 c8d8 c5b7 d8c8 d6c6 c8b8 c6b6 b8c8',
              tag=['Drop back', 'Check', 'Step across', 'Step across'],
              say=["The knight drops back: the third stroke of its W. Their king has two squares again: back or on.",
                   "The last stroke of the W. The bishop shuts the way back, so it has to come your way.",
                   "Your king steps across and guards the knight.",
                   "And once more. Your king is at its last post, a knight's jump from the light corner. Their king has the corner, and one square beside your knight."],
              show=[dict(circles=['b7r']), dict(circles=['e8r']), None, dict(circles=['a7r', 'c7r'])],
              opp=["It turns back. On toward the corner it would be mated two moves sooner.",
                   "Its only square.",
                   "Its only square.",
                   "It turns back one last time."]),
         dict(id='m1', h='Mate in the light corner',
              rule="A bishop check turns it back for the last time, and it has two squares left: the corner and the one beside it. The knight comes round to check. It must check when their king stands beside the corner, not in it: if it is in the corner, pass a move first. Then the bishop mates.",
              moves='f7e6 c8b8 b7c5 b8a8 e6d7 a8b8 c5a6 b8a8 d7c6',
              tag=['Check', 'Knight round', 'Pass', 'Check', 'Mate'],
              say=["It turned back, so the bishop checks. Their king has two squares left on the whole board: the corner and the one beside it.",
                   "The knight leaves its post and comes round{: its next jump is the check (blue arrow)}. Your king holds the square the knight left.",
                   "It is in the corner, so it is not time to check: the knight's check now would take its last square, and that is stalemate, a draw. Pass a move with the bishop{, which still guards the ringed square}.",
                   "Now it stands beside the corner: check from the knight.",
                   "The bishop checks along the long diagonal."],
              show=[dict(circles=['a8y', 'b8y']), dict(arrows=['c5a6b']), dict(circles=['c8r']), None, None],
              opp=["Its only square.",
                   "Its only square: the corner.",
                   "Its only square.",
                   "Its only square."]),
       ])),
]

# Units the course had and no longer has, with how many questions each one's checkpoint held: a checkpoint passed then
# keeps its points (EG.xp), and no id here is used again for another unit.
GONE = {'eg-back': 4, 'eg-race': 4, 'eg-checks': 3, 'eg-knm': 5, 'eg-bim': 5, 'eg-hvm': 6, 'eg-tri': 2, 'eg-pas': 4, 'eg-rkh': 4, 'eg-min': 4, 'eg-qen': 3}


# ---------------------------------------------------------------- the manual
# Every kind's pictures, written as a manual: the plan, then each step with its board, then what to watch for. A
# picture's lines are short sentences, shown one bullet each. They replace the shorter ideas above (the build checks
# the first green arrow of every picture the same way).
MANUAL = {
  # ---- the basic mates
  'q': [
    dict(fen='8/8/8/3k4/8/8/8/Q3K3 w - - 0 1', h='The plan',
         t="Box the king in with your queen. Squeeze it to the edge. Then bring your king, and mate. The queen can't mate alone: your king has to help."),
    dict(fen='8/8/8/3k4/8/2Q5/8/4K3 b - - 0 1', arrows=['c3c8b', 'c3h3b'], h="1. A knight's jump away",
         t="Put your queen a knight's jump from their king. Its row and its file fence the king into one part of the board. From there the king can never attack the queen."),
    dict(fen='8/8/4k3/8/8/2Q5/8/4K3 w - - 0 1', arrows=['c3d4g'], h='2. Follow the king',
         t="Each time the king steps, put the queen a knight's jump away again. Every such move makes the box smaller. Don't give check: checks let the king out."),
    dict(fen='7k/8/8/6Q1/8/2K5/8/8 b - - 0 1', circles=['h7y', 'h8y'], h='3. Stop at two squares',
         t="Once the king is on the edge with two squares left, stop squeezing. One more square taken is stalemate, and only a draw."),
    dict(fen='7k/8/8/6Q1/3K4/8/8/8 w - - 0 1', arrows=['d4e5g'], circles=['f7y', 'g6y'], h='4. Bring your king',
         t="Walk your king over while theirs steps between its two squares. Head for one of the squares a knight's jump from their corner."),
    dict(fen='7k/6Q1/6K1/8/8/8/8/8 b - - 0 1', circles=['g7g'], h='5. Mate',
         t="Mate comes with the queen next to their king, guarded by yours. Or along the edge, with your king facing theirs."),
    dict(fen='k7/2K5/8/1Q6/8/8/8/8 w - - 0 1', arrows=['b5b7g', 'b5b6r'], h='Watch for stalemate',
         t="Before every queen move, ask: will their king still have a move, or is it check? If neither, it is stalemate."),
  ],
  'r': [
    dict(fen='8/8/2k5/8/8/8/8/R3K3 w - - 0 1', h='The plan',
         t="Your rook cuts the king off along a row. Your king walks up to face theirs. Then a check pushes it back one row. Again and again, until the check on the edge is mate."),
    dict(fen='8/8/3k4/8/7R/8/4K3/8 b - - 0 1', arrows=['h4a4b'], h='1. Cut the king off',
         t="The rook holds a row their king can't cross. Keep the rook far from their king so it can't be attacked."),
    dict(fen='8/8/3k4/8/7R/8/3K4/8 w - - 0 1', arrows=['d2d3g'], h='2. Bring your king up',
         t="Walk your king up the board on your side of the rook's row, straight toward their king."),
    dict(fen='8/8/3k4/8/3K3R/8/8/8 w - - 0 1', arrows=['h4h6g'], h='3. Check when the kings face each other',
         t="Kings face to face with one square between: now check along the row. Their king has to step back."),
    dict(fen='8/4k3/7R/3K4/8/8/8/8 w - - 0 1', arrows=['h6a6g'], h="4. Not facing? Wait",
         t="If the kings aren't facing, don't check. Move the rook along its row, out of their king's reach. Their king has to step, and soon the kings face each other."),
    dict(fen='3k4/8/3K4/8/8/8/8/7R w - - 0 1', arrows=['h1h8g'], h='5. The mate',
         t="On the edge with the kings face to face, the check on the last row is mate."),
  ],
  'rr': [
    dict(fen='8/8/3k4/R7/8/8/8/1R2K3 w - - 0 1', arrows=['b1b6g'], h='The ladder',
         t="One rook holds a row. The other checks on the next row up. The king steps back, and the rooks take turns."),
    dict(fen='8/8/1k6/R7/8/8/6R1/4K3 w - - 0 1', arrows=['a5h5g'], h='Keep away from the king',
         t="When their king comes at a rook, move that rook to the far end of its row and carry on."),
    dict(fen='3k4/R7/8/8/8/8/8/1R2K3 w - - 0 1', arrows=['b1b8g'], h='Mate on the edge',
         t="When the king reaches the edge, the next check mates. Your own king isn't needed."),
  ],
  'bb': [
    dict(fen='8/8/8/4k3/8/8/8/2B1KB2 w - - 0 1', h='The plan',
         t="King and both bishops to the middle. March them up the board together until their king is on the edge. Walk your king round to the corner side. Push it into the corner. Then two checks, and mate."),
    dict(fen='8/8/2k5/8/2BBK3/8/8/8 b - - 0 1', arrows=['c4g8b', 'd4h8b', 'c4a6b', 'd4a7b'], h='1. Side by side',
         t="Side by side, the bishops' four diagonals make a wedge, and their king is shut in above it. Every square in front of the pair is covered, so it can't even come next to them."),
    dict(fen='8/3k4/8/4K3/2BB4/8/8/8 w - - 0 1', arrows=['c4d5g', 'd4c5g'], h='2. March up a row',
         t="Your king steps up first. Then each bishop steps one square diagonally: they cross over and stand side by side again, a row higher. The wedge is smaller."),
    dict(fen='2k5/8/2BBK3/8/8/8/8/8 w - - 0 1', arrows=['e6d5g', 'e6e7r'], circles=['c8y', 'd8y'], h='3. Two squares on the edge',
         t="With the pair on the sixth row their king has two squares left, both on the edge. The bishops hold it there by themselves. Don't step your king in front of it (red): that is stalemate."),
    dict(fen='3k4/8/2BB4/2K5/8/8/8/8 w - - 0 1', arrows=['c5b6g'], circles=['b6g', 'a8y'], h='4. Your king walks round',
         t="Walk your king behind the bishops to the corner side. Its post is a knight's jump from the corner. From there it guards the two squares next to the corner."),
    dict(fen='2k5/8/1KB5/2B5/8/8/8/8 w - - 0 1', arrows=['c5e7g'], h='5. Into the corner',
         t="Now the bishops take the edge squares away one at a time, from the far side. Their king has to walk into the corner."),
    dict(fen='k7/3BB3/1K6/8/8/8/8/8 w - - 0 1', arrows=['e7d8g', 'e7d6r'], h='6. Wait, check, mate',
         t="The first check must come when their king stands beside the corner, not in it. Here it is in the corner: pass a move (green). Taking its last square (red) is stalemate. Then check, check: mate."),
  ],
  'bn': [
    dict(fen='8/8/8/4k3/8/8/8/3KNB2 w - - 0 1', circles=['a8g', 'h1g', 'a1r', 'h8r'], h='The plan',
         t="The mate only works in a corner of your bishop's colour. Their king knows it and runs to one of the other two. So: build a wall, walk your king round it, and drive their king to the edge. Then the knight's W takes it along the edge to the right corner."),
    dict(fen='8/8/4k3/8/8/3NK3/8/5B2 w - - 0 1', circles=['c5r', 'e5r', 'd4r', 'e4r'], h='1. King first, knight beside it',
         t="Your king goes to the middle first. The knight comes out beside it, on a square of your bishop's colour. From there it covers the other colour, the squares the bishop never can."),
    dict(fen='8/8/4k3/8/4B3/3NK3/8/8 w - - 0 1', circles=['c5r', 'd5r', 'e5r', 'f5r'], h='2. The wall',
         t="The bishop stands diagonally in front of the knight. Together they shut four squares in a row. Their king can't cross, so it can't get back to the middle."),
    dict(fen='8/8/4k3/8/4B3/3NK3/8/8 w - - 0 1', arrows=['e3d4g', 'd4e5b', 'e5f5b', 'f5f6b'], circles=['f6g', 'h8r'], h='3. Walk your king to its post',
         t="The post is two steps diagonally from the corner their king runs to. Walk there. Each time the kings stand face to face with one square between and it is their move, their king has to give way."),
    dict(fen='7k/8/5K2/4N3/4B3/8/8/8 w - - 0 1', arrows=['e5f7g'], circles=['h8r'], h='4. Check it out of the corner',
         t="The knight checks from the square in front of your king. Their king has to leave the corner, along the edge. Then the bishop shuts the square behind it: pass a move first if their king hasn't stepped yet."),
    dict(fen='4k3/5N1B/5K2/8/8/8/8/8 w - - 0 1', arrows=['f7e5g', 'e5d7b', 'd7c5b', 'c5b7b'], circles=['a8g'], h="5. The knight's W",
         t="The knight crosses the board in a W: back, up with check, back, up with check. Your king steps across beside it each time the knight is up. When their king turns back, the bishop checks it from behind."),
    dict(fen='3k4/7B/5K2/4N3/8/8/8/8 w - - 0 1', arrows=['f6e6g', 'e5d7b', 'h7d3b'], h='6. If it runs',
         t="When the knight drops back, their king may step away from the edge. Don't chase it. King across, knight up, bishop round in front: three moves and it is in a net. Then the bishop takes its squares and it goes back to the edge."),
    dict(fen='k7/3B4/1K6/2N5/8/8/8/8 w - - 0 1', arrows=['d7e6g', 'c5a6r'], circles=['a8y', 'b8y'], h='7. Two squares in the corner',
         t="At the end their king steps between the corner and the square beside it. The knight checks when it stands beside the corner. Here it is in the corner: pass a move with the bishop (green). The knight's check (red) would be stalemate."),
    dict(fen='k7/3N4/1K6/3B4/8/8/8/8 b - - 0 1', arrows=['d5a8g'], h='The mate',
         t="Your king in front, the knight guarding the square next to the corner, and the bishop checks along the long diagonal."),
  ],
  # ---- king and pawn
  'kp': [
    dict(fen='8/8/4k3/8/8/4P3/4K3/8 w - - 0 1', circles=['d5g', 'e5g', 'f5g'], h='The goal',
         t="King and pawn against a king wins only if your king gets ahead of its pawn. Push too soon and their king stands in front of it: a draw."),
    dict(fen='8/4k3/8/8/4P3/8/4K3/8 w - - 0 1', circles=['d6g', 'e6g', 'f6g'], h='The key squares',
         t="For a pawn on your half of the board, the key squares are the three squares two rows in front of it. Get your king onto one and the pawn queens, whoever is to move."),
    dict(fen='8/8/4k3/8/3K4/4P3/8/8 w - - 0 1', arrows=['d4e4g', 'e3e4r'], h='Take the opposition',
         t="Kings face to face with one square between: the side to move has to give way. Step up so it is their move (green). The pawn push (red) lets their king stand in front of it."),
    dict(fen='8/8/3k4/8/4K3/4P3/8/8 w - - 0 1', arrows=['e4f5g'], h='Then step round',
         t="When their king gives way to one side, step diagonally to the other. Your king lands on a key square."),
    dict(fen='4k3/8/4K3/8/4P3/8/8/8 w - - 0 1', arrows=['e4e5g'], h='Then the pawn',
         t="Push the pawn only once your king stands on a key square. Then they walk up together: the king in front, the pawn behind it."),
  ],
  'opp': [
    dict(fen='8/8/4k3/8/4K3/4P3/8/8 b - - 0 1', circles=['e5y'], h='Face to face',
         t="Kings on the same file with one square between are in opposition. Whoever has to move must give way. When it is their move, you have the opposition."),
    dict(fen='2k5/8/8/8/8/1K2P3/8/8 w - - 0 1', arrows=['b3c4g'], circles=['c5y', 'c6y', 'c7y'], h='From afar',
         t="With three or five squares between the kings, the rule is the same: that is the distant opposition. Take it early and keep it as the kings come closer."),
    dict(fen='8/2k5/8/8/2K5/4P3/8/8 w - - 0 1', arrows=['c4c5g'], h='Keep it as you close in',
         t="When their king steps closer, step closer too and keep the kings facing. Don't push the pawn until your king stands on a key square."),
  ],
  'kpd': [
    dict(fen='8/8/8/4k3/P7/8/8/7K b - - 0 1', me='b', arrows=['a4a8b', 'a4e8b'], h='The square of the pawn',
         t="Picture a square with the pawn in one corner and the last row as its side. If your king can step into it, it catches the pawn. A pawn on its first square counts from the square in front, since it can jump two."),
    dict(fen='4k3/8/8/4K3/4P3/8/8/8 b - - 0 1', me='b', arrows=['e8e7g'], h='Keep the opposition',
         t="In front of the pawn, keep your king facing theirs with one square between. Then their king has to give way."),
    dict(fen='8/4k3/8/4K3/4P3/8/8/8 w - - 0 1', me='b', circles=['e6y'], h='Why it holds',
         t="Here it is their move. Whatever their king does, yours steps to face it again. They never reach a key square."),
    dict(fen='4k3/4P3/4K3/8/8/8/8/8 b - - 0 1', me='b', circles=['e8g'], h='The end',
         t="Stay in front to the last row. With the pawn on the seventh and their king behind it, you are stalemated: a draw."),
  ],
  'rpk': [
    dict(fen='k7/8/K7/P7/8/8/8/8 w - - 0 1', me='b', circles=['a8r'], h='The edge pawn',
         t="A pawn on the edge can't be won if your king reaches the corner in front of it. Their king can't drive it out without stalemate."),
    dict(fen='8/8/8/2k5/7P/5K2/8/8 b - - 0 1', me='b', arrows=['c5d6g'], circles=['h8g'], h='Run for the corner',
         t="Head straight for the corner in front of the pawn, or the squares beside it. Count: you need to get there before their king closes the door."),
    dict(fen='k7/8/1K6/P7/8/8/8/8 b - - 0 1', me='b', arrows=['a8b8g'], h='Then shuffle',
         t="In the corner, step between the corner and the square next to it. If they push the pawn up close, you are stalemated."),
    dict(fen='3k4/1K6/8/8/P7/8/8/8 b - - 0 1', me='b', circles=['c8r', 'b8r'], h="Their only chance",
         t="With an edge pawn the stronger side wins only by shutting your king out of the corner, its king standing in front. Don't let it get there first."),
  ],
  'race': [
    dict(fen='8/8/8/2k5/7P/5K2/8/8 b - - 0 1', arrows=['h4h8b', 'h4d8b'], h='The square of the pawn',
         t="Picture a square with the pawn in one corner and the last row as one side. A king that can step into it catches the pawn. A king outside it can't."),
    dict(fen='8/7p/5K2/1p6/8/PPk5/2P5/8 w - - 1 42', arrows=['f6e5g', 'a3a4r'], h='Your game: count before you push',
         t="Their pawn was slow: your king could catch it later. So the king came back to help your pawns first (green). The push you played (red) let their king take your pawns."),
    dict(fen='8/2p2p2/8/p1pk3p/5p1P/1PK2P2/P4P2/8 b - - 1 32', me='b', arrows=['d5c6g', 'f7f5r'], h='Your game: the king leads',
         t="You had three pawns to two on the queenside. Your king had to walk over there (green) and eat their pawns. The pawn step you played (red) gave the win away."),
  ],
  'bt': [
    dict(fen='7k/ppp5/8/PPP5/8/8/8/7K w - - 0 1', arrows=['b5b6g'], h='The breakthrough',
         t="Three pawns against three, all on the fifth row: push the middle one. Whichever pawn takes, push the other outside pawn. One of yours runs through."),
    dict(fen='7k/ppp5/8/PPP5/8/8/8/7K w - - 0 1', circles=['h8r'], h='When it works',
         t="It works when their king is too far to catch the pawn that gets through. Count before you give the first pawn away."),
  ],
  'tri': [
    dict(fen='8/1p1k4/1P6/2PK4/8/8/8/8 w - - 0 1', circles=['d5g', 'e5g', 'd4g'], h='Triangulation',
         t="Here you want it to be their move: their king would have to give way. Your king has three squares where it is fine, theirs only two."),
    dict(fen='8/1p1k4/1P6/2PK4/8/8/8/8 w - - 0 1', arrows=['d5e5g', 'e5d4b', 'd4d5b'], h='Walk the triangle',
         t="Walk round the three squares and come back. Their king has gone there and back on its two, and now it is their move in the same position."),
    dict(fen='8/1p1k4/1P6/2PK4/8/8/8/8 w - - 0 1', arrows=['c5c6r'], h="Don't push yet",
         t="The pawn push lets their king block it for good. Win the move first, then walk in."),
  ],
  'reti': [
    dict(fen='7K/8/k1P5/7p/8/8/8/8 w - - 0 1', arrows=['h8g7g', 'g7f6g'], h='Two jobs at once',
         t="Your king looks lost: too far from both pawns. Walk the diagonal: each step brings it closer to their pawn and to yours at the same time."),
    dict(fen='7K/8/k1P5/7p/8/8/8/8 w - - 0 1', circles=['d7g', 'g7g'], h='Why the diagonal',
         t="Going diagonally, a king covers as much ground towards two places as going straight. If they chase your pawn, you catch theirs. If they run, your pawn queens with your king beside it."),
  ],
  # ---- passed pawns
  'out': [
    dict(fen='8/5p1p/4k1p1/8/P7/4K1P1/5P1P/8 w - - 0 1', arrows=['a4a5g'], h='The outside passed pawn',
         t="A passed pawn far from the kings pulls their king away. While it chases the pawn, your king walks in and takes the pawns it left behind."),
    dict(fen='8/5p1p/4k1p1/8/P7/4K1P1/5P1P/8 w - - 0 1', circles=['f7r', 'g6r', 'h7r'], h='The plan',
         t="Push it until their king has to go after it. Then your king goes for their pawns on the other side."),
  ],
  'pro': [
    dict(fen='8/5p1p/6p1/3k4/1P6/2P2K2/5P1P/8 w - - 0 1', arrows=['f3g4g'], circles=['b4g'], h='The protected passed pawn',
         t="A passed pawn guarded by a pawn ties their king to it for good. Their king can't take it, and can't leave it."),
    dict(fen='8/5p1p/6p1/3k4/1P6/2P2K2/5P1P/8 w - - 0 1', circles=['f7r', 'g6r', 'h7r'], h='Your king is free',
         t="So your king can walk to the other side and take their pawns there."),
  ],
  'con': [
    dict(fen='8/2K5/8/3PP3/8/8/1r6/6k1 w - - 0 1', arrows=['e5e6g'], h='Two pawns against a rook',
         t="Two pawns side by side, far from their king, can beat a rook. Push the front one first and keep them together so they guard each other."),
    dict(fen='8/2K5/8/3PP3/8/8/1r6/6k1 w - - 0 1', circles=['g1r'], h='When they win',
         t="On the sixth row, two connected pawns beat a lone rook. With their king close, the rook usually wins them."),
  ],
  'tar': [
    dict(fen='r2k4/6p1/5p1p/P7/8/4KP2/R5PP/8 w - - 0 1', arrows=['a5a6g'], circles=['a2g', 'a8r'], h='Behind the passed pawn',
         t="Your rook behind your passed pawn gets stronger with every push. Theirs in front of it only gets more stuck."),
    dict(fen='6k1/8/r7/P7/8/8/6K1/R7 w - - 0 1', circles=['a1g', 'a6r'], h='The rule',
         t="Rooks go behind passed pawns: behind yours to push it, behind theirs to stop it."),
  ],
  # ---- rook endings
  'cut': [
    dict(fen='r7/8/6k1/8/3P4/8/3K4/4R3 b - - 0 1', arrows=['e1e8g'], h='Cut the king off',
         t="Your rook on the file between the kings keeps their king away from your pawn. Then your king and pawn walk up together."),
    dict(fen='r7/8/6k1/8/3P4/8/3K4/4R3 b - - 0 1', circles=['e8g', 'e7g', 'e6g'], h='How far',
         t="Cut off by two files or more, their king is usually too slow. Cut off by one, the defence often holds."),
  ],
  'luc': [
    dict(fen='3K4/3P1k2/8/8/8/8/2r5/4R3 w - - 0 1', arrows=['e1f1g'], h='The Lucena position',
         t="Your king in front of your pawn on the seventh, their king cut off, their rook checking from the side. First push their king one file further with a check."),
    dict(fen='3K4/3P2k1/8/8/8/8/2r5/5R2 w - - 2 2', arrows=['f1f4g'], h='Rook to the fourth row',
         t="Before your king walks out, put the rook on the fourth row. That is where it will block the checks."),
    dict(fen='8/3P2k1/8/3K4/5R2/8/8/3r4 w - - 12 7', arrows=['f4d4g'], h='Build the bridge',
         t="Walk your king out towards their rook. When the checks reach the rook's row, block with the rook: the bridge. The pawn queens."),
  ],
  'phi': [
    dict(fen='4k3/7R/r7/4P3/4K3/8/8/8 b - - 0 1', me='b', circles=['a6g', 'b6g', 'c6g', 'd6g', 'e6g', 'f6g', 'g6g'], h='Hold the third row',
         t="Defending, with your king in front of their pawn, keep your rook on your third row. Their king can't come up without walking into checks."),
    dict(fen='4k3/7R/r3P3/4K3/8/8/8/8 b - - 0 1', me='b', arrows=['a6a1g'], h='Then check from behind',
         t="Once their pawn steps onto your third row, your rook goes to the far end and checks from behind."),
    dict(fen='4k3/7R/4P3/4K3/8/8/8/r7 w - - 0 1', me='b', circles=['e6y'], h='Why it holds',
         t="The pawn no longer shelters their king. From far behind the checks never run out."),
  ],
  'van': [
    dict(fen='R7/2r3k1/P7/8/3K4/8/8/8 b - - 0 1', me='b', arrows=['c7c6g'], h='The Vančura',
         t="Against a rook in front of its edge pawn on the sixth, attack the pawn from the side. Keep your king near the other corner."),
    dict(fen='R7/6k1/P4r2/8/8/8/8/2K5 b - - 0 1', me='b', circles=['f6g'], h='Why it holds',
         t="From the side, your rook guards the pawn's path and checks their king whenever it comes to help."),
  ],
  'ssd': [
    dict(fen='7k/4K3/r4P2/8/8/8/1R6/8 b - - 0 1', me='b', arrows=['a6a7g'], h='Short side, long side',
         t="Your king goes to the short side of the pawn, the side nearer the edge. Your rook goes to the long side, far away."),
    dict(fen='7k/4K3/r4P2/8/8/8/1R6/8 b - - 0 1', me='b', circles=['a6g'], h='Why far away',
         t="From far away the rook checks from the side, and their king can't come close enough to stop the checks."),
  ],
  'rp': [
    dict(fen='8/8/6R1/8/8/kp6/5K2/8 w - - 0 1', arrows=['g6a6g'], h='Rook against pawn',
         t="Use the rook to keep their king away from the pawn while yours comes back to take it."),
    dict(fen='8/8/6R1/8/8/kp6/5K2/8 w - - 0 1', circles=['b2r'], h='Count first',
         t="If their king and pawn are far up the board and yours is far away, it may be a draw. A check that drives their king back gains the move you need."),
  ],
  'r7': [
    dict(fen='3r2k1/1R3ppp/p7/8/8/6P1/5P1P/6K1 w - - 0 1', arrows=['b7a7g'], h='Rook on the seventh',
         t="On the seventh row your rook takes pawns from the side and keeps their king on its back row."),
    dict(fen='3r2k1/1R3ppp/p7/8/8/6P1/5P1P/6K1 w - - 0 1', circles=['b7g', 'd8r'], h='Active against passive',
         t="An active rook, attacking pawns or cutting the king off, is worth more than a pawn. A rook tied to guarding loses."),
  ],
  'pzk': [
    dict(fen='r2k4/6p1/5p1p/P7/8/4KP2/R5PP/8 w - - 0 1', circles=['a2g'], h='Rook endings: four rules',
         t="Rooks behind passed pawns. An active rook beats a passive one. Your king fights too: bring it up. Cut their king off from the pawns."),
    dict(fen='r7/8/6k1/8/3P4/8/3K4/4R3 b - - 0 1', arrows=['e1e8g'], h='Before you move',
         t="Ask: can my rook get behind a passed pawn, cut their king off, or attack a pawn? Can my king come closer? Find the move that does the most."),
  ],
  # ---- minor pieces
  'wb': [
    dict(fen='8/8/4k3/P7/8/2B5/7K/8 b - - 0 1', me='b', arrows=['e6d7g'], circles=['a8g'], h='The wrong bishop',
         t="An edge pawn and a bishop that doesn't cover the queening square: if your king gets into that corner, it is a draw."),
    dict(fen='8/8/4k3/P7/8/2B5/7K/8 b - - 0 1', me='b', circles=['a8g', 'b7g', 'b8g'], h='Get there first',
         t="Count the race to the corner. Once you are in, shuffle in front of the pawn: nothing can drive you out."),
  ],
  'np': [
    dict(fen='8/8/8/8/3k4/8/1K1p4/6N1 w - - 0 1', arrows=['g1f3g'], circles=['d1g'], h='Knight against pawn',
         t="The knight stops a pawn by guarding a square in front of it. Check first when their king would take that square."),
    dict(fen='8/8/8/8/3k4/8/1K1p4/6N1 w - - 0 1', circles=['b2g'], h='Your king helps',
         t="Bring your king towards the pawn: once it guards the queening square, the knight is free."),
  ],
  'stm': [
    dict(fen='8/8/8/N7/8/p7/8/k2K4 w - - 0 1', arrows=['d1c2g'], h="Stamma's mate",
         t="A king stuck in front of its own edge pawn can be mated by a king and a knight. Box it in with your king first."),
    dict(fen='8/8/8/N7/8/p7/8/k2K4 w - - 0 1', circles=['a2r', 'b1r'], h='Then the knight',
         t="With their king trapped, the knight comes round and checks. Leave them a pawn move, or it is stalemate."),
  ],
  'pzm': [
    dict(fen='8/8/4k3/P7/8/2B5/7K/8 b - - 0 1', me='b', circles=['a8g'], h='Bishops and knights: rules',
         t="A bishop is good against pawns on both wings. A knight is good when the pawns are on one side. Put your pawns on the other colour from your bishop."),
    dict(fen='8/8/8/8/3k4/8/1K1p4/6N1 w - - 0 1', circles=['d1g'], h='Before you move',
         t="Ask: can my king go in? Can a pawn run? Is there a square their piece can't guard?"),
  ],
  # ---- queens
  'qp': [
    dict(fen='8/8/8/8/5Q2/6K1/3p4/3k4 w - - 0 1', arrows=['g3f2g'], h='Check it into the way',
         t="Check and pin until their king has to stand in front of its pawn. Then bring your king one step closer."),
    dict(fen='8/8/8/8/5Q2/6K1/3p4/3k4 w - - 0 1', circles=['d1y'], h='Again and again',
         t="Each time their king blocks its own pawn, your king gets a free move. Repeat until your king helps take the pawn."),
  ],
  'qpd': [
    dict(fen='8/2K5/8/8/8/k7/p7/7Q b - - 0 1', me='b', arrows=['a3b2g'], h='The stalemate trick',
         t="With a bishop or rook pawn on the seventh, hide your king beside it. If their queen takes the pawn, it is stalemate."),
    dict(fen='8/2K5/8/8/8/k7/p7/7Q b - - 0 1', me='b', circles=['a1g'], h='Only those pawns',
         t="It works only for the edge pawns and the pawns next to the bishops' files. Against the others, the queen wins."),
  ],
  'qr': [
    dict(fen='2rk4/6K1/Q7/8/8/8/8/8 w - - 0 1', arrows=['a6d6g'], h='Fork the rook',
         t="Push their king to the edge, then look for a check that also hits the rook. A rook that strays from its king is lost."),
    dict(fen='2rk4/6K1/Q7/8/8/8/8/8 w - - 0 1', circles=['c8r'], h='Watch the checks',
         t="Their rook will check and try to pin your king against your queen. Keep your king and queen on different lines."),
  ],
  'pzq': [
    dict(fen='8/8/8/8/5Q2/6K1/3p4/3k4 w - - 0 1', circles=['g3g'], h='Queen endings: rules',
         t="Your king hides from checks near its pawns. A passed pawn is worth more than in any other ending. Check only when it gains something."),
    dict(fen='2rk4/6K1/Q7/8/8/8/8/8 w - - 0 1', arrows=['a6d6g'], h='Before you move',
         t="Look for checks that also attack something. Then look at theirs: can their queen give checks forever?"),
  ],
  # ---- pawn endings from real games
  'pzz': [
    dict(fen='8/8/8/4k1p1/3pP1P1/8/4K3/8 w - - 3 55', arrows=['e2d3g'], h='The right king move',
         t="In pawn endings the king decides. Before you move, ask: which king reaches the pawns first? Can I take the opposition? Is there a waiting move?"),
    dict(fen='8/8/4k3/8/4K3/4P3/8/8 b - - 0 1', circles=['e5y'], h='The opposition',
         t="Kings facing with one square between: whoever must move gives way. Take it to get in; take it to keep them out."),
    dict(fen='8/2K5/p7/1p6/2k5/8/PP6/8 w - - 0 1', arrows=['c7b6g'], h='Go for their pawns',
         t="Count: if your king eats their pawns before theirs eats yours, and your pawn then queens first, go."),
    dict(fen='8/1p1k4/1P6/2PK4/8/8/8/8 w - - 0 1', circles=['d5g', 'e5g', 'd4g'], h='Waste a move',
         t="When the position would win if it were their move, lose a move with your king: walk a triangle, or make a spare pawn move."),
  ],
  'pzr': [
    dict(fen='7k/ppp5/8/PPP5/8/8/8/7K w - - 0 1', arrows=['b5b6g'], h='The right pawn move',
         t="A pawn move can't be taken back. Push when it breaks through, when it drags their king away, or when your pawn queens first."),
    dict(fen='8/5p1p/4k1p1/8/P7/4K1P1/5P1P/8 w - - 0 1', arrows=['a4a5g'], h='Drag their king away',
         t="A passed pawn on the edge pulls their king over. Your king then takes their other pawns."),
    dict(fen='8/8/k2K4/6Pp/1p2P3/8/8/8 w - - 0 1', arrows=['g5g6g'], h='Race and count',
         t="Count the moves to queen for both sides. Then look one move further: does a new queen give check, or attack the other one?"),
  ],
  # ---- named mates: the pattern, then how it is set up
  'dov': [
    dict(fen='3Q4/8/2q1p3/ppk2p2/8/4PPP1/P5K1/8 w - - 5 47', arrows=['d8d4g'], h='Dovetail mate',
         t="The queen checks from a square touching the king's corner, guarded. The king's own pieces fill the squares it would run to."),
  ],
}
for _k in KINDS:
    if _k['id'] in MANUAL: _k['idea'] = MANUAL[_k['id']]

# the kinds from real games (data/endings/puzzles.json, from the lichess puzzle database): their positions come with
# their own ratings, so the page picks the ones near the player's level
KINDS[KINDS.index(next(k for k in KINDS if k['id'] == 'reti')) + 1:KINDS.index(next(k for k in KINDS if k['id'] == 'reti')) + 1] = [
  dict(id='pzz', r=1500, group='Pawn endings', name='The right king move', goal='win', how='engine', idea=MANUAL['pzz']),
  dict(id='pzr', r=1500, group='Pawn endings', name='The right pawn move', goal='win', how='engine', idea=MANUAL['pzr']),
]
KINDS[KINDS.index(next(k for k in KINDS if k['id'] == 'r7')) + 1:KINDS.index(next(k for k in KINDS if k['id'] == 'r7')) + 1] = [
  dict(id='pzk', r=1500, group='Rook endings', name='Rook endings: find the move', goal='win', how='engine', idea=MANUAL['pzk']),
]
KINDS[KINDS.index(next(k for k in KINDS if k['id'] == 'stm')) + 1:KINDS.index(next(k for k in KINDS if k['id'] == 'stm')) + 1] = [
  dict(id='pzm', r=1500, group='Minor pieces', name='Bishops and knights: find the move', goal='win', how='engine', idea=MANUAL['pzm']),
]
KINDS[KINDS.index(next(k for k in KINDS if k['id'] == 'qr')) + 1:KINDS.index(next(k for k in KINDS if k['id'] == 'qr')) + 1] = [
  dict(id='pzq', r=1500, group='Queen endings', name='Queen endings: find the move', goal='win', how='engine', idea=MANUAL['pzq']),
]
KINDS[KINDS.index(next(k for k in KINDS if k['id'] == 'epa')) + 1:KINDS.index(next(k for k in KINDS if k['id'] == 'epa')) + 1] = [
  dict(id='dov', r=1000, group='Mating patterns', name='Dovetail mate', goal='mate', how='mate', idea=MANUAL['dov']),
]

# ---------------------------------------------------------------- why a move is played
# Show me how and Play along say why each of your moves is played. The build tags the moves of the lines it works out
# with one of these letters (the queen and rook mates by the method, king and pawn by the key squares and the
# opposition, a lone king against two pieces by what the move does); the page reads the moves of the other lines.
WHY = {
  'm': 'Mate.',
  'b': 'Shrink the box: their king has fewer squares.',
  'k': 'Bring your king closer.',
  'z': "Their king is down to two squares: bring yours, and don't take the last one.",
  'w': 'Wait: a move that keeps the box. Their king has to step.',
  'c': 'Check: their king has to step back.',
  'B': 'A piece move that keeps their king shut in.',
  'o': 'Take the opposition: now their king has to give way.',
  'y': "Onto a key square: now the pawn can't be stopped.",
  'f': 'Lead with the king: it clears the way for the pawn.',
  'p': 'Push the pawn: your king in front clears its way.',
  'g': 'Push the pawn onto a square your king guards.',
  'r': "Push the pawn: their king can't catch it.",
  'P': 'Push the pawn one step closer to queening.',
  'Q': 'The pawn queens.',
  'O': "Keep the opposition: their king can't get past.",
  'F': 'Stay in front of the pawn.',
  'C': 'Head for the corner in front of the pawn.',
  'K': 'A king move that keeps the draw.',
  'X': 'Take it: nothing is left to win with.',
}

# What a position from the puzzle database is about, read from its themes on lichess: the first one listed here that
# it has. POINT: the kind's own line when none applies.
THEMES = [
  ('zugzwang', 'Zugzwang: they have to move, and every move makes it worse.'),
  ('skewer', 'A skewer: the check moves the king, and what stands behind it falls.'),
  ('deflection', 'Pull a defender away from what it guards.'),
  ('discoveredAttack', 'One piece steps aside and uncovers an attack by another.'),
  ('capturingDefender', 'Take the piece that guards.'),
  ('attraction', 'Draw a piece onto a square where it can be hit.'),
  ('trappedPiece', 'A piece with no square to go to.'),
  ('hangingPiece', 'A piece left unguarded.'),
  ('intermezzo', 'A move in between, before the take back.'),
  ('sacrifice', 'Give something to get more back.'),
  ('exposedKing', 'Their king has no cover: the checks win something.'),
  ('defensiveMove', 'First stop what they threaten. The win is still there after.'),
  ('promotion', 'The pawn gets through and queens.'),
  ('advancedPawn', 'The pawn nearest to queening decides it.'),
  ('quietMove', 'A quiet move: no check and nothing taken, and still the one that wins.'),
]
POINT = {
  'pzz': 'In a pawn ending the king decides: count which king gets where first.',
  'pzr': 'Count the race before you push: a pawn move never goes back.',
  'pzk': 'An active rook and an active king win rook endings.',
  'pzm': 'Kings and pawns decide minor piece endings: the pieces guard and block.',
  'pzq': 'In queen endings, check only when it wins something, and mind their checks.',
}
