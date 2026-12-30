"""White with the d-pawn and the c-pawn: the Queen's Gambit, an opening that sits beside the e-pawn (the slot 'whiteQG'
in PACKS, content2_meta.py: a player holds it with the e-pawn repertoire, and switches on whichever is being drilled).

One setup in one order: d-pawn, c-pawn, queen's knight, e-pawn one square, king's knight, bishop in front of the queen,
castle, then the e-pawn again. Against an early light bishop: trade the c-pawn for the d-pawn and bring the queen out at
the b-pawn. Five lines were given move for move by a coach and are kept as given. Everywhere else the lines were drafted
with pipeline/draft.py: Black's moves by the Maia 1300/1500 odds, yours a move a player can play (pipeline/playable.py):
the setup's next move, castling as soon as it is a good move, a piece coming out or a centre pawn while the king is in
the middle, and otherwise the move players make most among the good ones (Stockfish 17.1 says which are good), with a
trap set where a natural move sets one. SAN is internal; notes are plain English."""
from content import n, J, L, PARTS

PARTS.extend([
  dict(id='gs-bf5', ch='qgslav', title='The bishop comes out', kicker='Slav Defense',
       blurb="Black's light bishop leaves home and leaves the b-pawn behind. Trade the c-pawn for the d-pawn and bring the queen out: she hits two pawns at once."),
  dict(id='gs-semi', ch='qgslav', title='The wall of pawns', kicker='Semi-Slav Defense',
       blurb="The bishop stays inside the pawns. Your setup comes out in full, and the e-pawn's second step opens the game for your bishops."),
  dict(id='gs-side', ch='qgslav', title='Other Slav lines', kicker='Black takes the c-pawn; other move orders',
       blurb='The c-pawn taken and held with the b-pawn, and the roads that lead back to the lines above.'),
  dict(id='ga-hold', ch='qgacc', title='Black holds on to the pawn', kicker="Queen's Gambit Accepted",
       blurb='The a-pawn breaks the guard, and the queen finds the long diagonal with a rook at the end of it.'),
  dict(id='ga-back', ch='qgacc', title='Black gives the pawn back', kicker="Queen's Gambit Accepted",
       blurb="The bishop takes it, and your setup is a move ahead of Black's."),
  dict(id='gd-main', ch='qgdecl', title='The classical defense', kicker="Queen's Gambit Declined",
       blurb='Black holds the d-pawn with the e-pawn. The setup in its usual order, with the bishop pin to know.'),
  dict(id='gd-side', ch='qgdecl', title='Black hits back', kicker='Tarrasch Defense, the triangle, the late capture',
       blurb='The c-pawn two squares, the c-pawn one square, or the pawn taken after all.'),
  dict(id='gd-e6', ch='qgdecl', title='The e-pawn on move one', kicker='Horwitz Defense, Franco-Benoni',
       blurb="The same first three moves, and a push past when Black's c-pawn hits your d-pawn."),
  dict(id='gx-marshall', ch='qgside', title='The knight guards the d-pawn', kicker='Marshall Defense',
       blurb="A natural move that club players love and theory doesn't. Take the d-pawn and chase whatever takes back."),
  dict(id='gx-gambit', ch='qgside', title='Gambits and odd second moves', kicker='Albin, Chigorin, Baltic, Austrian',
       blurb='A pawn offered, a knight in front of the c-pawn, a bishop out at once, a copied c-pawn.'),
  dict(id='gi-fian', ch='qgind', title='The fianchetto', kicker="King's Indian Defense, Grünfeld Defense",
       blurb='Black gives you the middle and aims a bishop at it. Take it all.'),
  dict(id='gi-e6', ch='qgind', title='The e-pawn one square', kicker='Nimzo-Indian Defense',
       blurb="The bishop pins your knight, or the d-pawn comes and you are back in the Queen's Gambit."),
  dict(id='gi-c5', ch='qgind', title='Black strikes from the side', kicker='Benoni, Benko Gambit, Budapest Gambit',
       blurb='The c-pawn or the e-pawn at your d-pawn on move two.'),
  dict(id='gr-setup', ch='qgrare', title='Quiet first moves', kicker='Modern, Old Indian, Old Benoni, Owen',
       blurb='Black waits. The middle is yours for the taking.'),
  dict(id='gr-gambit', ch='qgrare', title='Sharp first moves', kicker='Englund Gambit, Dutch Defense, Mikenas',
       blurb='A pawn for a trap, a pawn in front of the king, a knight to chase.'),
])

L('gs-qb6', 'gs-bf5', 'Slav Defense: queen meets queen', 'Take the d-pawn, trade queens, take the knight with check', 'core',
  'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Qxb3 Nxf6+ exf6 axb3 Bb4+ Bd2 Bxd2+ Kxd2 O-O Bd3 Be6 Bc4 Bf5 Ne2',
  alts=[('gs-qb6-nxd5', 'Knight takes back', 'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Nxd5 Qxd5 e6 Qb5+ Qxb5 Bxb5+')],
  why='Black\'s bishop left the b-pawn behind, and your queen hits it and the d-pawn at once. When Black\'s queen comes out to guard, the knight takes the d-pawn anyway.', outcome='A pawn up with the queens off')
L('gs-qd7', 'gs-bf5', 'Slav Defense: the queen guards from behind', 'King\'s knight out, then into the middle', 'core',
  'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Nxe5 dxe5 Ne4 Bb5',
  why='The queen guards both pawns from one square. Your king\'s knight comes out and jumps in at her, and if Black trades it off the bishop pins the queen to her king.', outcome='The queen is won')
L('gs-qc7', 'gs-bf5', 'Slav Defense: the queen steps aside', 'The knight takes the d-pawn; your king walks out and is safe', 'core',
  'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5 Rab8 b3 Rfd8 Bc4 e5 f4 exd4 Qxf5 dxe3+ Kxe3 Qb6+ Kf3',
  why='Black keeps the knights on. Then the d-pawn has one guard too few, and you take it. The line runs long, and your king ends up in front of its pawns with a piece more.', outcome='A piece up')
L('gs-b6', 'gs-bf5', 'Slav Defense: the b-pawn guards itself', 'Bishop check first, then the d-pawn falls', 'common',
  'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 b6 Bb5+ Nbd7 Nxd5 Nxd5 Qxd5 e6 Bxd7+',
  alts=[('gs-b6-e6', 'Small e-pawn move', 'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 e6 Nf3 b6 Bb5+ Nbd7 e4'),
        ('gs-b6-qc7', 'Queen comes out', 'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5+ Nc6 Nf3'),
        ('gs-b6-bd7', 'Bishop blocks the check', 'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 b6 Bb5+ Bd7 Nxd5 Nxd5 Qxd5 Bxb5 Qxb5+')],
  why='The b-pawn steps up, or the queen guards from the side. A bishop check pulls a guard away from the d-pawn.', outcome='A pawn up')
L('gs-nxd5', 'gs-bf5', 'Slav Defense: the knight takes back', 'King\'s knight out, then the queen at the b-pawn', 'common',
  'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 Nxd5 Nf3 Nxc3 bxc3 e6 Qb3',
  alts=[('gs-nxd5-e6', 'Small e-pawn move', 'd4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 Nxd5 Nf3 e6 Qb3 Qc7 e4')],
  why='One in four takes back with the knight to keep the pawns tidy. The queen still comes out at the b-pawn the bishop left.', outcome='Better for you')
L('gs-bg4', 'gs-bf5', 'Slav Defense: the bishop goes the other way', 'The queen comes out at once', 'common',
  'd4 d5 c4 c6 Nc3 Nf6 e3 Bg4 Qb3 e6 Qxb7 Nbd7 Qxc6 Rc8 Qa4',
  alts=[('gs-bg4-qc7', 'Queen comes out', 'd4 d5 c4 c6 Nc3 Nf6 e3 Bg4 Qb3 Qc7 cxd5 cxd5 Nxd5 Nxd5 Qxd5 e6 Qb5+ Nc6 Bd2'),
        ('gs-bg4-b6', 'Small b-pawn move', 'd4 d5 c4 c6 Nc3 Nf6 e3 Bg4 Qb3 b6 cxd5 cxd5 Bb5+ Nbd7 Nxd5 Nxd5 Qxd5 e6 Bxd7+')],
  why='The bishop comes at your queen\'s diagonal instead. It left the b-pawn all the same, and the queen goes straight at it.', outcome='A pawn up, often two')
L('gs-bf53', 'gs-bf5', 'Slav Defense: the bishop a move early', 'The queen comes out before the e-pawn moves', 'common',
  'd4 d5 c4 c6 Nc3 Bf5 Qb3 b6 cxd5 cxd5 Nf3 e6 e4 dxe4 Bb5+ Nd7 Ne5',
  alts=[('gs-bf53-qc7', 'Queen comes out', 'd4 d5 c4 c6 Nc3 Bf5 Qb3 Qc7 cxd5 cxd5 Nxd5 Qa5+ Bd2'),
        ('gs-bf53-e6', 'Small e-pawn move', 'd4 d5 c4 c6 Nc3 Bf5 Qb3 e6 Qxb7 Nd7 Qxc6 Rc8 Qa6 Rxc4 e4'),
        ('gs-bf53-qb6', 'Queen comes out on move 4', 'd4 d5 c4 c6 Nc3 Bf5 Qb3 Qb6 cxd5 Qxb3 axb3 cxd5 Nxd5 Na6 Rxa6 bxa6 Nc7+ Kd7 Nxa8')],
  why='The bishop comes out before the knight. The same queen move works a move sooner.', outcome='A pawn up')
L('gs-semi', 'gs-semi', 'Semi-Slav Defense: the setup, then the e-pawn', 'Knight, bishop, castle, then the e-pawn again: the attack plays itself', 'core',
  'd4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4 c5 Qd3 cxd4 Ng4 Rd8 Nxf6+ gxf6 Qh7+ Kf8 Bxh6+ Ke7 Bg6',
  alts=[('gs-semi-bb4', 'Bishop pins the knight', 'd4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Bb4 Bd3 O-O O-O Nbd7 Bd2'),
        ('gs-semi-bb4bxc3', 'Bishop pins the knight, then bishop takes the knight with check', 'd4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Bb4 Bd3 Bxc3+ bxc3 O-O O-O'),
        ('gs-semi-be7', 'Bishop to the quiet square', 'd4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Be7 Bd3 O-O O-O Nbd7 e4'),
        ('gs-semi-bd6', 'Bishop to the middle', 'd4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Bd6 Bd3 O-O O-O Nbd7 e4'),
        ('gs-semi-bb4v2', 'Romih Variation', 'd4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bb4 O-O O-O Bd2')],
  why='Black builds a wall of pawns and keeps the bishop inside it. Your whole setup comes out, and then the e-pawn goes forward a second time and opens the game for your bishops.', outcome='An attack on the king')
L('gs-4th', 'gs-semi', 'Slav Defense: the fianchetto', 'The setup, move for move', 'rare',
  'd4 d5 c4 c6 Nc3 Nf6 e3 g6 Nf3 Bg7 Bd3 O-O O-O Bg4 h3',
  why='Black fianchettoes behind the c-pawn. Nothing changes for you.', outcome='A little better for you')
L('gs-dxc4', 'gs-side', 'Slav Defense: Black takes the c-pawn', 'E-pawn one square, and the a-pawn when the b-pawn guards', 'common',
  'd4 d5 c4 c6 Nc3 dxc4 e3 b5 a4 a6 axb5 cxb5 Nxb5 Bb7 Nc3',
  alts=[('gs-dxc4-b4', 'Small b-pawn move', 'd4 d5 c4 c6 Nc3 dxc4 e3 b5 a4 b4 Ne4 c3 bxc3 bxc3 Ba3'),
        ('gs-dxc4-nf6', 'King\'s knight out', 'd4 d5 c4 c6 Nc3 dxc4 e3 Nf6 Bxc4 e6 Nf3 Bb4 O-O O-O a3')],
  why='Black takes and means to hold on with the b-pawn. The e-pawn opens your bishop\'s way to it, and the a-pawn breaks the guard.', outcome='The pawn back, and more')
L('gs-rest', 'gs-side', 'Slav Defense: other move orders', 'The c-pawn on move one; the e-pawn behind it', 'common',
  'd4 c6 c4 d5 Nc3',
  alts=[('gs-rest-d5', 'D-pawn two squares', 'd4 d5 c4 c6 Nc3 e6 e4'),
        ('gs-rest-d6', 'Anglo-Slav Opening', 'd4 c6 c4 d6 Nc3'),
        ('gs-rest-e6', 'Small e-pawn move', 'd4 c6 c4 e6 Nc3'),
        ('gs-rest-nf6', 'Slav Indian', 'd4 c6 c4 Nf6 Nc3 d5 e3')],
  why='The same Slav by another road. Your first three moves don\'t change.', outcome='Back in the lines you know')
L('ga-b5', 'ga-hold', 'Queen\'s Gambit Accepted: the queen trick', 'A-pawn at the b-pawn, trade, then the queen on the long diagonal', 'core',
  'd4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Nc6 Qxc6+ Bd7 Qa6',
  alts=[('ga-b5-bb7', 'Fianchetto', 'd4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Bb7 Qxb7 Nd7 Qxb5 Rb8 Qa4'),
        ('ga-b5-qc7', 'Queen comes out', 'd4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Qc7 Qxa8 Bb7 Rxa7 Bxa8 Rxc7 e6 Rc8+'),
        ('ga-b5-nf6', 'King\'s knight out', 'd4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Nf6 Qxa8 Qc7 Qxa7 Qxa7 Rxa7 Nc6 Rc7')],
  why='One in three who take the pawn try to keep it with the b-pawn. Two pawn moves open the long diagonal, and your queen lands on it with the rook in her sights.', outcome='A piece up')
L('ga-b5x', 'ga-hold', 'Queen\'s Gambit Accepted: other ways to hold the pawn', 'The a-pawn first, every time', 'common',
  'd4 d5 c4 dxc4 e3 b5 a4 Bd7 axb5 Bxb5 Nc3 c6 b3 cxb3 Nxb5 cxb5 Bxb5+ Nd7 Qxb3',
  alts=[('ga-b5x-ba6', 'Bishop out', 'd4 d5 c4 dxc4 e3 b5 a4 Ba6 axb5 Bxb5 Nc3'),
        ('ga-b5x-ba6v2', 'Bishop steps back', 'd4 d5 c4 dxc4 e3 b5 a4 Bd7 axb5 Bxb5 Nc3 Ba6 Qf3'),
        ('ga-b5x-qd7', 'Queen comes out', 'd4 d5 c4 dxc4 e3 b5 a4 Bd7 axb5 Bxb5 Nc3 Qd7 Nf3'),
        ('ga-b5x-a6', 'Small a-pawn move', 'd4 d5 c4 dxc4 e3 b5 a4 Bd7 axb5 Bxb5 Nc3 a6 Nxb5 axb5 Rxa8 e6 Nf3'),
        ('ga-b5x-a6v2', 'Small a-pawn move on move 4', 'd4 d5 c4 dxc4 e3 b5 a4 a6 axb5 Bb7 Nc3 axb5 Rxa8 Bxa8 Nxb5 c6 Nc3'),
        ('ga-b5x-bxa4', 'Pawn takes the pawn', 'd4 d5 c4 dxc4 e3 b5 a4 bxa4 Bxc4 Bd7 Nf3 e6 O-O Nf6 Nc3')],
  why='The bishop or the a-pawn backs the b-pawn up instead. The a-pawn still breaks the chain, and the pawn comes back with interest.', outcome='The pawn back, and more')
L('ga-be6', 'ga-hold', 'Queen\'s Gambit Accepted: the bishop guards the pawn', 'Knight out, then a center pawn goes at the bishop', 'common',
  'd4 d5 c4 dxc4 e3 Be6 Nc3 Nc6 d5 Bxd5 Qxd5 Qxd5 Nxd5 O-O-O Nc3',
  alts=[('ga-be6-nf6', 'King\'s knight out', 'd4 d5 c4 dxc4 e3 Be6 Nc3 Nf6 e4 Bg4 f3 Bh5 Bxc4 e6 Nge2'),
        ('ga-be6-nf6c6', 'King\'s knight out, then small c-pawn move', 'd4 d5 c4 dxc4 e3 Be6 Nc3 Nf6 e4 c6 a4 Qa5 Bd2 Qb6 Nf3'),
        ('ga-be6-a6', 'Small a-pawn move', 'd4 d5 c4 dxc4 e3 Be6 Nc3 a6 Nf3 b5 Be2 c6 O-O Nf6 e4'),
        ('ga-be6-c6', 'Small c-pawn move', 'd4 d5 c4 dxc4 e3 Be6 Nc3 c6 Nf3 b5 Be2 Nf6 O-O g6 b3')],
  why='The bishop guards the pawn from in front of its own e-pawn. It is in the way there, and your center pawns go at it: the d-pawn forks it with a knight that comes out to the usual square.', outcome='A big center, or a piece')
L('ga-nf6', 'ga-back', 'Queen\'s Gambit Accepted: the knight comes out', 'Bishop takes the pawn back; then the setup', 'core',
  'd4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 Bb4 Nf3 Bxc3+ bxc3 O-O O-O',
  alts=[('ga-nf6-ne4', 'Knight jumps forward', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 Bb4 Nf3 Ne4 O-O Nxc3 bxc3 Bxc3 Rb1'),
        ('ga-nf6-nc6', 'Queen\'s knight out', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 Nc6 Nf3 e6 O-O Bd6 Nbd2 O-O e4'),
        ('ga-nf6-nc6v2', 'Queen\'s knight out on move 5', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 Nc6 Nf3 Bb4 O-O O-O Qc2'),
        ('ga-nf6-bg4', 'Bishop out to the side', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 Bg4 Ne2 e6 O-O Bd6 f3 Bh5 e4'),
        ('ga-nf6-bf5', 'Light bishop out', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 Bf5 Qb3 e6 Nc3 b6 Nf3 Nc6 Bb5'),
        ('ga-nf6-a6', 'Small a-pawn move', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 a6 Nf3 b5 Bd3 Bb7 O-O'),
        ('ga-nf6-be7', 'Bishop to the quiet square', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 Be7 Nf3 O-O O-O a6 e4'),
        ('ga-nf6-nc6bg4', 'Queen\'s knight out, then bishop pins the knight', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 Nc6 Nf3 Bg4 Qb3 e6 Qxb7 Na5 Bb5+ Nd7 Bxd7+ Kxd7 Qb5+'),
        ('ga-nf6-oo', 'Castles', 'd4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 Bb4 Nf3 O-O O-O Bxc3 bxc3 Ne4 Qc2')],
  why='Four in ten give the pawn back and develop. The bishop takes it, and your setup comes out a move ahead of Black\'s.', outcome='A free game for your pieces')
L('ga-e6', 'ga-back', 'Queen\'s Gambit Accepted: the e-pawn one square', 'Knight out, bishop takes back', 'common',
  'd4 d5 c4 dxc4 e3 e6 Nf3 Bb4+ Bd2 Bxd2+ Nbxd2 b5 a4 c6 axb5 cxb5 b3',
  alts=[('ga-e6-nf6', 'Traditional System', 'd4 d5 c4 dxc4 e3 e6 Nf3 Nf6 Bxc4 Bb4+ Nc3'),
        ('ga-e6-nf6nc6', 'Traditional System, then queen\'s knight out', 'd4 d5 c4 dxc4 e3 e6 Nf3 Nf6 Bxc4 Nc6 O-O'),
        ('ga-e6-nc6', 'Queen\'s knight out', 'd4 d5 c4 dxc4 e3 e6 Nf3 Nc6 Bxc4 Nf6 O-O'),
        ('ga-e6-nf6be7', 'Traditional System, then bishop to the quiet square', 'd4 d5 c4 dxc4 e3 e6 Nf3 Nf6 Bxc4 Be7 O-O O-O Nc3'),
        ('ga-e6-b5', 'B-pawn two squares', 'd4 d5 c4 dxc4 e3 e6 Nf3 b5 a4 Bd7 axb5 Bxb5 Nc3 c6 Nxb5 cxb5 Bd2'),
        ('ga-e6-b5c6', 'B-pawn two squares, then small c-pawn move', 'd4 d5 c4 dxc4 e3 e6 Nf3 b5 a4 c6 Nc3 Bb4 Bd2 Bxc3 Bxc3 Nf6 axb5 cxb5 b3')],
  why='Black lets the bishop out before anything else. The king\'s knight comes out first here, so a bishop check can be blocked.', outcome='Equal, with more room')
L('ga-e5', 'ga-back', 'Queen\'s Gambit Accepted: the e-pawn strikes back', 'Bishop takes the c-pawn; if Black grabs, the bishop takes f7', 'common',
  'd4 d5 c4 dxc4 e3 e5 Bxc4 exd4 Nf3 dxe3 Bxf7+ Ke7 Qb3',
  alts=[('ga-e5-kxf7', 'King takes back', 'd4 d5 c4 dxc4 e3 e5 Bxc4 exd4 Nf3 dxe3 Bxf7+ Kxf7 Qxd8 exf2+ Kxf2 Bc5+ Kf1'),
        ('ga-e5-bb4', 'Bishop gives check', 'd4 d5 c4 dxc4 e3 e5 Bxc4 exd4 Nf3 Bb4+ Bd2 Bxd2+ Qxd2 dxe3 Bxf7+ Kxf7 Qxd8 exf2+ Kxf2')],
  why='Black hits your d-pawn at once. Take the c-pawn back and let Black take: one pawn too many, and the bishop takes on f7 with the queen behind it.', outcome='Winning if Black grabs')
L('ga-nc6', 'ga-back', 'Queen\'s Gambit Accepted: the queen\'s knight', 'Knight out; the d-pawn pushes when a piece stands in front of it', 'common',
  'd4 d5 c4 dxc4 e3 Nc6 Nc3 Bf5 e4 Bg6 d5 Ne5 f4',
  alts=[('ga-nc6-be6', 'Bishop behind the center pawns', 'd4 d5 c4 dxc4 e3 Nc6 Nc3 Be6 d5'),
        ('ga-nc6-nf6', 'King\'s knight out', 'd4 d5 c4 dxc4 e3 Nc6 Nc3 Nf6 Nf3 Bg4 Bxc4 e6 O-O Bb4 Bd3'),
        ('ga-nc6-e6', 'Small e-pawn move', 'd4 d5 c4 dxc4 e3 Nc6 Nc3 e6 Nf3 Bb4 Bxc4 Nf6 O-O'),
        ('ga-nc6-e5', 'E-pawn two squares', 'd4 d5 c4 dxc4 e3 Nc6 Nc3 e5 d5 Nb4 Bxc4 Bf5 e4 Bg6 a3'),
        ('ga-nc6-e5nce7', 'E-pawn two squares, then knight steps back', 'd4 d5 c4 dxc4 e3 Nc6 Nc3 e5 d5 Nce7 Nf3 Bg4 Bxc4 Bxf3 Qxf3 Nf6 O-O')],
  why='The knight eyes your d-pawn. Whenever a piece lands in front of that pawn, it goes forward and hits it.', outcome='Better for you')
L('ga-bf5', 'ga-back', 'Queen\'s Gambit Accepted: the bishop comes out', 'Bishop takes the pawn back, then the queen at the b-pawn', 'rare',
  'd4 d5 c4 dxc4 e3 Bf5 Bxc4 Nc6 Nc3 Nb4 e4',
  alts=[('ga-bf5-nf6', 'King\'s knight out', 'd4 d5 c4 dxc4 e3 Bf5 Bxc4 Nf6 Qb3'),
        ('ga-bf5-e6', 'Small e-pawn move', 'd4 d5 c4 dxc4 e3 Bf5 Bxc4 e6 Qb3 b6 Nc3 Nf6 Nf3'),
        ('ga-bf5-bxb1', 'Bishop takes the knight', 'd4 d5 c4 dxc4 e3 Bf5 Bxc4 Bxb1 Rxb1 e6 Qb3 b6 Nf3 Nf6 O-O')],
  why='The bishop comes out and leaves the b-pawn behind, as in the Slav. Take the c-pawn back first, and then the queen comes out at the pawn the bishop left.', outcome='A lead in development')
L('gd-main', 'gd-main', 'Queen\'s Gambit Declined: the setup', 'E-pawn, knight, bishop, castle: the same order as against the Slav', 'core',
  'd4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O cxd4 exd4 Nc6 a3',
  alts=[('gd-main-nc6', 'Queen\'s knight out', 'd4 d5 c4 e6 Nc3 Nf6 e3 Nc6 Nf3'),
        ('gd-main-c5', 'C-pawn two squares', 'd4 d5 c4 e6 Nc3 Nf6 e3 c5 Nf3 Nc6 Bd3 cxd4 exd4 Bb4 O-O'),
        ('gd-main-c5cxd4', 'C-pawn two squares, then pawn takes the pawn', 'd4 d5 c4 e6 Nc3 Nf6 e3 c5 Nf3 cxd4 exd4 Bb4 Bd3 O-O O-O'),
        ('gd-main-nc6v2', 'Queen\'s knight out on move 6', 'd4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3 O-O Bd3 Nc6 O-O Nb4 Be2')],
  why='The most common answer of all: Black holds the d-pawn with the e-pawn. Your setup comes out in its usual order.', outcome='A small edge and an easy game')
L('gd-pin', 'gd-main', 'Queen\'s Gambit Declined: the bishop pins your knight', 'The setup goes on around the pin, and you castle', 'core',
  'd4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 O-O Bd3 c5 O-O cxd4 exd4 Nc6 c5',
  alts=[('gd-pin-nc6', 'Queen\'s knight out', 'd4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Nc6 Bd3'),
        ('gd-pin-nc6v2', 'Queen\'s knight out on move 6', 'd4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 O-O Bd3 Nc6 O-O'),
        ('gd-pin-ne4', 'Knight jumps forward', 'd4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Ne4 Bd2 Nxd2 Qxd2 O-O a3'),
        ('gd-pin-bxc3', 'Bishop takes the knight with check', 'd4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2'),
        ('gd-pin-bxc3oo', 'Bishop takes the knight with check, then castles', 'd4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 O-O Bd3 Nc6 O-O'),
        ('gd-pin-ne4bxc3', 'Knight jumps forward, then bishop takes the knight', 'd4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Ne4 Bd2 Bxc3 Bxc3 Nxc3 bxc3 O-O Bd3'),
        ('gd-pin-ne4nxc3', 'Knight jumps forward, then knight takes the knight', 'd4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Ne4 Bd2 Nxc3 bxc3 Ba5 Bd3')],
  why='One in three brings the bishop out to your knight. Carry on: king\'s knight, bishop, castle. If Black\'s knight jumps into the middle first, your bishop steps up beside the pinned knight.', outcome='Your setup in full, and the bishop pair if Black trades')
L('gd-bb4', 'gd-main', 'Queen\'s Gambit Declined: the bishop first', 'E-pawn one square; if it takes, the bishop gets a long diagonal', 'common',
  'd4 d5 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 Nf6 Ba3 Ne4 Bd3 Nxc3 Qg4',
  alts=[('gd-bb4-nf6', 'King\'s knight out', 'd4 d5 c4 e6 Nc3 Bb4 e3 Nf6 Nf3'),
        ('gd-bb4-nc6', 'Queen\'s knight out', 'd4 d5 c4 e6 Nc3 Bb4 e3 Nc6 Nf3'),
        ('gd-bb4-c5', 'C-pawn two squares', 'd4 d5 c4 e6 Nc3 Bb4 e3 c5 Nf3 cxd4 exd4 Nf6 Bd3')],
  why='The bishop comes out before the knight. If it takes your knight, your dark bishop gets the diagonal Black\'s king wants to castle across.', outcome='The bishop pair')
L('gd-c5', 'gd-side', 'Tarrasch Defense: take the d-pawn', 'Trade in the middle, then play at the pawn left alone', 'common',
  'd4 d5 c4 e6 Nc3 c5 cxd5 exd5 Nf3 Nf6 Bg5 Be7 e3 O-O dxc5 Bxc5 Bd3',
  alts=[('gd-c5-nc6', 'Queen\'s knight out', 'd4 d5 c4 e6 Nc3 c5 cxd5 exd5 Nf3 Nc6 dxc5 Bxc5 Qxd5 Qxd5 Nxd5 Bb6 Bd2'),
        ('gd-c5-cxd4', 'Schara Gambit', 'd4 d5 c4 e6 Nc3 c5 cxd5 cxd4 Qxd4 exd5 Qxd5 Qxd5 Nxd5 Bd6 Nf3')],
  why='Black hits back with the c-pawn. Take the d-pawn: Black is left with a pawn that has no neighbour, and it often falls.', outcome='A pawn up or a target')
L('gd-c6', 'gd-side', 'Semi-Slav Defense: the e-pawn gambit', 'The e-pawn two squares at once', 'common',
  'd4 d5 c4 e6 Nc3 c6 e4 dxe4 Nxe4 Nf6 Nxf6+ Qxf6 Nf3 Bb4+ Bd2',
  alts=[('gd-c6-bb4', 'Bishop pins the knight', 'd4 d5 c4 e6 Nc3 c6 e4 Bb4 cxd5 cxd5 e5 Ne7 Nf3 O-O Bd3'),
        ('gd-c6-nf6', 'King\'s knight out', 'd4 d5 c4 e6 Nc3 c6 e4 Nf6 e5 Nfd7 Nf3 Bb4 Bd3 O-O Bxh7+ Kxh7 Ng5+ Kg8 Qh5')],
  why='Black builds the triangle of pawns before the knight is out. That gives you time for the e-pawn to go two squares: a pawn for open lines if Black takes, a huge center if not.', outcome='An attack, or the center')
L('gd-dxc4', 'gd-side', 'Queen\'s Gambit Declined: Black takes late', 'The e-pawn two squares, then the bishop takes back', 'rare',
  'd4 d5 c4 e6 Nc3 dxc4 e4 Bb4 Bxc4 Bxc3+ bxc3 Nf6 e5 Nd5 Qg4',
  alts=[('gd-dxc4-nc6', 'Queen\'s knight out', 'd4 d5 c4 e6 Nc3 dxc4 e4 Nc6 Nf3 Bb4 Bxc4 Bxc3+ bxc3 Nf6 Bd3'),
        ('gd-dxc4-nf6', 'King\'s knight out', 'd4 d5 c4 e6 Nc3 dxc4 e4 Nf6 Bxc4 Bb4 e5 Ne4 Ne2 O-O O-O')],
  why='Black takes the c-pawn after all. With the knight already out, your e-pawn goes two squares at once.', outcome='A big center')
L('gd-e6', 'gd-e6', 'The e-pawn on move one', 'C-pawn, knight: back to the Queen\'s Gambit', 'core',
  'd4 e6 c4 d5 Nc3',
  alts=[('gd-e6-nf6', 'King\'s knight out', 'd4 e6 c4 Nf6 Nc3'),
        ('gd-e6-c6', 'Small c-pawn move', 'd4 e6 c4 c6 Nc3 d5 e4'),
        ('gd-e6-bb4', 'Kangaroo Defense', 'd4 e6 c4 Bb4+ Nc3 Nf6 e3'),
        ('gd-e6-d6', 'Small d-pawn move', 'd4 e6 c4 d6 Nc3 Be7 Nf3 Nf6 e4'),
        ('gd-e6-b6', 'English Defense', 'd4 e6 c4 b6 Nc3 Bb7 e4 Bb4 Bd3 Bxc3+ bxc3 Nf6 f3 O-O Ne2'),
        ('gd-e6-bb4bxc3', 'Kangaroo Defense, then bishop takes the knight with check', 'd4 e6 c4 Bb4+ Nc3 Bxc3+ bxc3 Nf6 Bg5 h6 Bh4 g5 Bg3 Ne4 e3'),
        ('gd-e6-c6nf6', 'Small c-pawn move, then king\'s knight out', 'd4 e6 c4 c6 Nc3 Nf6 e4 Bb4 e5 Ne4 Qg4 Nxc3 a3 Ba5 b4'),
        ('gd-e6-c6bb4', 'Small c-pawn move, then bishop pins the knight', 'd4 e6 c4 c6 Nc3 Bb4 e3 Bxc3+ bxc3 Nf6 Bd3 O-O Ne2 d5 O-O'),
        ('gd-e6-d6nf6', 'Small d-pawn move, then king\'s knight out', 'd4 e6 c4 d6 Nc3 Nf6 e4 Be7 Nf3 O-O Bd3 Nbd7 O-O e5 h3'),
        ('gd-e6-d6c6', 'Small d-pawn move, then small c-pawn move', 'd4 e6 c4 d6 Nc3 c6 e4 h6 Nf3 a6 Bd3 Nd7 O-O Ne7 Be3')],
  why='One in seven starts with the e-pawn and shows the d-pawn a move later. Your first three moves are the same.', outcome='Back in the lines you know')
L('gd-e6c5', 'gd-e6', 'Franco-Benoni: push past', 'The d-pawn goes forward; knight and e-pawn follow', 'common',
  'd4 e6 c4 c5 d5 e5 Nc3 d6 e4 Nf6 Nf3 Bg4 Be2 Be7 O-O',
  alts=[('gd-e6c5-exd5', 'Pawn takes the pawn', 'd4 e6 c4 c5 d5 exd5 cxd5 Nf6 Nc3'),
        ('gd-e6c5-exd5d6', 'Pawn takes the pawn, then small d-pawn move', 'd4 e6 c4 c5 d5 exd5 cxd5 d6 Nc3 Nf6 e4'),
        ('gd-e6c5-nf6', 'King\'s knight out', 'd4 e6 c4 c5 d5 Nf6 Nc3'),
        ('gd-e6c5-d6', 'Small d-pawn move', 'd4 e6 c4 c5 d5 d6 Nc3 Nf6 e4')],
  why='Black hits your d-pawn from the side. Push past: you get the room, and the knight and the e-pawn back the pawn up.', outcome='More room')
L('gx-nf6', 'gx-marshall', 'Marshall Defense: take, then the big center', 'Take the d-pawn, knight out, e-pawn two squares at the knight', 'core',
  'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5',
  alts=[('gx-nf6-nc6', 'Queen\'s knight out', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Nc6 e4 Nf6 Nc3 Bg4 d5 Ne5 Nxe5 Bxd1 Bb5+ c6 dxc6 bxc6 Bxc6+'),
        ('gx-nf6-g6', 'Small g-pawn move', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 g6 e4 Nf6 Nc3 Bg7 Bc4'),
        ('gx-nf6-nc6ndb4', 'Queen\'s knight out, then knight jumps forward', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Nc6 e4 Ndb4 a3 Na6 Bxa6 bxa6 O-O'),
        ('gx-nf6-nc6nb6', 'Queen\'s knight out, then knight steps back', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Nc6 e4 Nb6 Nc3 Bg4 d5 Ne5 Nxe5 Bxd1 Bb5+ c6 dxc6 bxc6 Bxc6+'),
        ('gx-nf6-nc6nf6e6', 'Queen\'s knight out, then knight steps back, then small e-pawn move', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Nc6 e4 Nf6 Nc3 e6 Bd3 Bb4 O-O O-O e5'),
        ('gx-nf6-nc6nf6bg4', 'Queen\'s knight out, then knight steps back, then bishop pins the knight', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Nc6 e4 Nf6 Nc3 Bg4 d5 Bxf3 gxf3 Ne5 f4'),
        ('gx-nf6-nc6nb6e6', 'Queen\'s knight out, then knight steps back, then small e-pawn move on move 4', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Nc6 e4 Nb6 Nc3 e6 Bd3 Bb4 O-O'),
        ('gx-nf6-nb6', 'Knight steps back', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nb6 Nc3 Bb4 Bd3 O-O O-O'),
        ('gx-nf6-g6nb6', 'Small g-pawn move, then knight steps back', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 g6 e4 Nb6 Nc3 Bg7 Be3 O-O Qd2'),
        ('gx-nf6-bxc3', 'Bishop takes the knight with check', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 Bxc3+ bxc3 O-O O-O'),
        ('gx-nf6-nb4', 'Knight jumps forward', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nb4 Nc3 N8c6 a3 Na6 Bb5'),
        ('gx-nf6-bb4', 'Bishop gives check', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Bb4+ Nbd2 Nf4 a3 Ba5 b4'),
        ('gx-nf6-nc6nf6e5', 'Queen\'s knight out, then knight steps back, then e-pawn two squares', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Nc6 e4 Nf6 Nc3 e5 d5 Nd4 Nxd4 exd4 Qxd4 Bd6 e5')],
  why='One in six club players guards the d-pawn with the knight. Take it: whichever piece takes back gets chased, and your pawns take the whole middle.', outcome='A big center, often an attack')
L('gx-bish', 'gx-marshall', 'Marshall Defense: the bishop comes out', 'Knight to cover the check, then the e-pawn forks', 'common',
  'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bf5 Nbd2 e6 e4',
  alts=[('gx-bish-nc6', 'Queen\'s knight out', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bf5 Nbd2 Nc6 e4'),
        ('gx-bish-bg4', 'Bishop comes at the knight', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bg4 e4 Nf6 Nc3 e6 Be3 Bb4 Qa4+ Nc6 Ne5'),
        ('gx-bish-bg4bxf3', 'Bishop comes at the knight, then bishop takes the knight', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bg4 e4 Bxf3 Qxf3 Nf6 Qb3 b6 e5'),
        ('gx-bish-bg4nb4', 'Bishop comes at the knight, then knight jumps forward', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bg4 e4 Nb4 Qa4+ N4c6 d5'),
        ('gx-bish-bg4nb6', 'Bishop comes at the knight, then knight steps back', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bg4 e4 Nb6 Nc3 e6 Be3 Bb4 a3'),
        ('gx-bish-bg4bxf3nb4', 'Bishop comes at the knight, then bishop takes the knight, then knight jumps forward', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bg4 e4 Bxf3 Qxf3 Nb4 Qb3 Qxd4 Nc3'),
        ('gx-bish-nb4', 'Knight jumps forward', 'd4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bf5 Nbd2 Nb4 e4 Bg6 Qa4+ N4c6 d5')],
  why='Black brings the bishop out before your e-pawn moves. One quiet knight move, and the e-pawn hits knight and bishop together.', outcome='A piece up')
L('gx-qxd5', 'gx-marshall', 'Marshall Defense: the queen takes back', 'Knight out at the queen, then the e-pawn', 'common',
  'd4 d5 c4 Nf6 cxd5 Qxd5 Nc3 Qa5 Bd2 Qb6 e3 Qxb2 Rb1',
  alts=[('gx-qxd5-qd8', 'Queen steps back', 'd4 d5 c4 Nf6 cxd5 Qxd5 Nc3 Qd8 Nf3 e6 e4'),
        ('gx-qxd5-qd8nc6', 'Queen steps back, then queen\'s knight out', 'd4 d5 c4 Nf6 cxd5 Qxd5 Nc3 Qd8 Nf3 Nc6 e4'),
        ('gx-qxd5-nc6', 'Queen\'s knight out', 'd4 d5 c4 Nf6 cxd5 Qxd5 Nc3 Qa5 Bd2 Nc6 e4 Nxd4 Nd5'),
        ('gx-qxd5-c6', 'Small c-pawn move', 'd4 d5 c4 Nf6 cxd5 Qxd5 Nc3 Qa5 Bd2 c6 e4 Qc7 Nf3 Bg4 Bc4'),
        ('gx-qxd5-qd8bg4', 'Queen steps back, then bishop comes at the knight', 'd4 d5 c4 Nf6 cxd5 Qxd5 Nc3 Qd8 Nf3 Bg4 Qb3 b6 e4 Bxf3 gxf3 Qxd4 Be3'),
        ('gx-qxd5-qd6', 'Queen steps back on move 4', 'd4 d5 c4 Nf6 cxd5 Qxd5 Nc3 Qd6 Nf3 Bg4 e4 Bxf3 Qxf3 Qxd4 Be3'),
        ('gx-qxd5-qd8bf5', 'Queen steps back, then light bishop out', 'd4 d5 c4 Nf6 cxd5 Qxd5 Nc3 Qd8 Nf3 Bf5 Qb3 b6 e4 Nxe4 Bb5+ c6 Ne5')],
  why='The queen takes back and your knight hits her at once. Wherever she goes, you gain another move on her.', outcome='A lead in development')
L('gx-e5', 'gx-gambit', 'Albin Countergambit', 'Take the pawn, king\'s knight out, then the fianchetto and castle', 'common',
  'd4 d5 c4 e5 dxe5 d4 Nf3 Nc6 g3 Bg4 Bg2 Bxf3 Bxf3 Nxe5 Bxb7 Rb8 Qa4+ Nd7 Bc6',
  alts=[('gx-e5-bb4', 'Bishop gives check', 'd4 d5 c4 e5 dxe5 d4 Nf3 Bb4+ Nbd2 Nc6 a3 Ba5 b4'),
        ('gx-e5-bc5', 'Bishop aims at f2', 'd4 d5 c4 e5 dxe5 d4 Nf3 Nc6 g3 Bc5 Bg2 Nge7 O-O O-O a3'),
        ('gx-e5-c5', 'Tartakower Defense', 'd4 d5 c4 e5 dxe5 d4 Nf3 c5 e3 Nc6 Bd3 Bg4 O-O Nxe5 exd4 Nxf3+ gxf3 Bh3 Re1+'),
        ('gx-e5-bc5v2', 'Bishop aims at f2 on move 4', 'd4 d5 c4 e5 dxe5 d4 Nf3 Bc5 Nbd2 Nc6 Nb3 Bb6 c5 Ba5+ Nxa5 Nxa5 Qxd4 Qxd4 Nxd4'),
        ('gx-e5-bb4v2', 'Bishop gives check on move 5', 'd4 d5 c4 e5 dxe5 d4 Nf3 Nc6 g3 Bb4+ Nbd2 Bg4 Bg2 Bxf3 Bxf3 Nxe5 Qa4+ Nc6 Bxc6+'),
        ('gx-e5-nc6', 'Queen\'s knight out', 'd4 d5 c4 e5 dxe5 Nc6 cxd5 Nxe5 Nc3 Nf6 e4 Bb4 Qa4+ Bd7 Qxb4 b6 Nf3'),
        ('gx-e5-dxc4', 'Pawn takes the pawn', 'd4 d5 c4 e5 dxe5 dxc4 Qxd8+ Kxd8 Nc3 Nc6 f4 Bb4 e4 Bxc3+ bxc3 Be6 Nf3')],
  why='Black gives a pawn to plant one in your half. Take it and bring the king\'s knight out first: the e-pawn one square on move four walks into a famous trap. The bishop then comes out on the long diagonal, and the king castles behind it.', outcome='A sound extra pawn')
L('gx-nc6', 'gx-gambit', 'Chigorin Defense', 'Queen\'s knight out; if Black takes, the d-pawn goes at the knight', 'common',
  'd4 d5 c4 Nc6 Nc3 dxc4 d5 Ne5 f4 Ng6 e4 e6 Bxc4 exd5 Bxd5 c6 Bxf7+ Kxf7 Qxd8',
  alts=[('gx-nc6-e6', 'Small e-pawn move', 'd4 d5 c4 Nc6 Nc3 e6 e3 Nf6 Nf3'),
        ('gx-nc6-e6bb4', 'Small e-pawn move, then bishop pins the knight', 'd4 d5 c4 Nc6 Nc3 e6 e3 Bb4 Nf3 Nf6 Bd3'),
        ('gx-nc6-nf6', 'King\'s knight out', 'd4 d5 c4 Nc6 Nc3 Nf6 e3 Bf5 Nf3 e6 Bd3 Bxd3 Qxd3 Bb4 O-O'),
        ('gx-nc6-nf6e6', 'King\'s knight out, then small e-pawn move', 'd4 d5 c4 Nc6 Nc3 Nf6 e3 e6 Nf3 Bb4 Bd3 O-O O-O Re8 Qc2'),
        ('gx-nc6-nb4', 'Knight jumps forward', 'd4 d5 c4 Nc6 Nc3 dxc4 d5 Nb4 Qa4+ Bd7 Qxb4 e6 Qxc4 exd5 Qxd5 Nf6 Qb3'),
        ('gx-nc6-nf6e5', 'King\'s knight out, then e-pawn two squares', 'd4 d5 c4 Nc6 Nc3 Nf6 e3 e5 dxe5 Nxe5 cxd5 Bb4 Qa4+ Bd7 Qxb4 b6 Nf3')],
  why='Black develops a knight in front of the c-pawn. Your setup carries on, and if the c-pawn is taken your center pawns chase the knight across the board.', outcome='A big center')
L('gx-bf5', 'gx-gambit', 'Baltic Defense', 'Take the d-pawn; the knight hits the queen', 'rare',
  'd4 d5 c4 Bf5 cxd5 Qxd5 Nc3 Qa5 Bd2 Qb6 e4 Bg6 Nd5',
  alts=[('gx-bf5-e6', 'Small e-pawn move', 'd4 d5 c4 Bf5 cxd5 Qxd5 Nc3 Qa5 Bd2 e6 e4'),
        ('gx-bf5-qd8', 'Queen steps back', 'd4 d5 c4 Bf5 cxd5 Qxd5 Nc3 Qd8 e4 Bg6 Qb3 b6 d5 Nf6 Nf3'),
        ('gx-bf5-qc6', 'Queen steps back on move 4', 'd4 d5 c4 Bf5 cxd5 Qxd5 Nc3 Qc6 Nf3 e6 e4'),
        ('gx-bf5-qd7', 'Queen steps back on move 4 (2)', 'd4 d5 c4 Bf5 cxd5 Qxd5 Nc3 Qd7 e4 Bg6 Nf3 e6 Ne5 Qe7 h4'),
        ('gx-bf5-bxb1', 'Bishop takes the knight', 'd4 d5 c4 Bf5 cxd5 Bxb1 Rxb1 Qxd5 e3 Qxa2 Bd2 e6 Nf3 Nf6 Bd3')],
  why='The bishop comes out on move two. Take the d-pawn: the queen has to take back, and your knight gains a move on her.', outcome='A lead in development')
L('gx-c5', 'gx-gambit', 'Austrian Defense', 'Take the d-pawn, knight out at the queen', 'rare',
  'd4 d5 c4 c5 cxd5 Qxd5 Nf3 Nc6 Nc3 Qd8 d5 Nb4 e4',
  alts=[('gx-c5-cxd4', 'Pawn takes the pawn', 'd4 d5 c4 c5 cxd5 Qxd5 Nf3 cxd4 Nc3 Qd8 Qxd4 Qxd4 Nxd4 e5 Ndb5'),
        ('gx-c5-cxd4v2', 'Pawn takes the pawn on move 3', 'd4 d5 c4 c5 cxd5 cxd4 Qxd4 Nf6 Nc3 e6 e4 exd5 exd5 Bd6 Nf3'),
        ('gx-c5-bg4', 'Bishop comes at the knight', 'd4 d5 c4 c5 cxd5 Qxd5 Nf3 Bg4 Nc3 Qd8 d5 Nf6 Qb3 b6 e4'),
        ('gx-c5-nf6', 'King\'s knight out', 'd4 d5 c4 c5 cxd5 Qxd5 Nf3 Nf6 Nc3 Qd8 d5 e6 e4 exd5 exd5 Bd6 Qe2+ Qe7 Nb5')],
  why='Black copies you. Take first: the queen comes out and gets chased.', outcome='A lead in development')
L('gi-kid', 'gi-fian', 'King\'s Indian Defense', 'E-pawn two squares, knight, bishop, castle', 'core',
  'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O e5 Be3',
  alts=[('gi-kid-oo', 'Castles', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 O-O Nf3 d6 Be2'),
        ('gi-kid-d6', 'Small d-pawn move', 'd4 Nf6 c4 g6 Nc3 d6 e4 Bg7 Nf3'),
        ('gi-kid-bg4', 'Bishop pins the knight', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 Bg4 Be2 O-O O-O'),
        ('gi-kid-c5', 'C-pawn two squares', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O c5 d5'),
        ('gi-kid-re8', 'Rook to a new file', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Re8 O-O e5 d5'),
        ('gi-kid-nc6', 'Queen\'s knight out', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Nc6 O-O e5 d5'),
        ('gi-kid-c5v2', 'C-pawn two squares on move 6', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 c5 O-O cxd4 Nxd4 Nc6 Be3'),
        ('gi-kid-bg4v2', 'Bishop comes at the knight', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Bg4 O-O Nbd7 Qb3'),
        ('gi-kid-bg4bxf3', 'Bishop pins the knight, then bishop takes the knight', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 Bg4 Be2 Bxf3 Bxf3 O-O e5'),
        ('gi-kid-nbd7', 'Queen\'s knight tucked in', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 Nbd7 Bd3 O-O O-O e5 d5'),
        ('gi-kid-e5', 'E-pawn two squares', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 e5 O-O exd4 Nxd4 c5 Ndb5')],
  why='Black lets you have the middle and fianchettoes. Take it all: three pawns abreast, the knights behind them, the bishop one square, and castle before anything else.', outcome='More room, and a safe king')
L('gi-gru', 'gi-fian', 'Grünfeld Defense', 'King\'s knight, then the bishop at the knight that holds the d-pawn', 'common',
  'd4 Nf6 c4 g6 Nc3 d5 Nf3 Bg7 Bg5 O-O e3 c6 Bd3 Bg4 O-O',
  alts=[('gi-gru-dxc4', 'Pawn takes the pawn', 'd4 Nf6 c4 g6 Nc3 d5 Nf3 dxc4 e4 Bg7 Bxc4 O-O O-O Bg4 Be3'),
        ('gi-gru-dxc4v2', 'Pawn takes the pawn on move 5', 'd4 Nf6 c4 g6 Nc3 d5 Nf3 Bg7 Bg5 dxc4 e4 O-O Bxc4 Bg4 O-O')],
  why='Black fianchettoes and hits the middle at once. Knight out, and your bishop comes out at the knight that holds the d-pawn.', outcome='Pressure on the d-pawn')
L('gi-nimzo', 'gi-e6', 'Nimzo-Indian Defense', 'E-pawn one square; the setup goes on around the pin', 'core',
  'd4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5 Nxd5 e4',
  alts=[('gi-nimzo-d5', 'D-pawn two squares', 'd4 Nf6 c4 e6 Nc3 Bb4 e3 d5 Nf3'),
        ('gi-nimzo-oo', 'Castles', 'd4 Nf6 c4 e6 Nc3 Bb4 e3 O-O Nf3 d5 Bd3'),
        ('gi-nimzo-d5v2', 'D-pawn two squares on move 5', 'd4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 d5 Ba3'),
        ('gi-nimzo-oone4', 'Castles, then knight jumps forward', 'd4 Nf6 c4 e6 Nc3 Bb4 e3 O-O Nf3 Ne4 Qc2 Nxc3 bxc3 Be7 Bd3'),
        ('gi-nimzo-ne4', 'Knight jumps forward', 'd4 Nf6 c4 e6 Nc3 Bb4 e3 Ne4 Qc2 Nxc3 bxc3 Be7 Bd3 g6 Nf3'),
        ('gi-nimzo-c5', 'C-pawn two squares', 'd4 Nf6 c4 e6 Nc3 Bb4 e3 c5 Nf3 cxd4 exd4 Ne4 Qc2 Nxc3 bxc3 Be7 Bd3')],
  why='The bishop pins your knight before the d-pawn shows itself. The e-pawn goes one square as always, and the setup carries on.', outcome='The bishop pair')
L('gi-e6', 'gi-e6', 'Indian Defense: back to the Queen\'s Gambit', 'Knight out; most games join the lines you know', 'core',
  'd4 Nf6 c4 e6 Nc3 d5 e3',
  alts=[('gi-e6-c5', 'C-pawn two squares', 'd4 Nf6 c4 e6 Nc3 c5 d5 exd5 cxd5 d6 e4 Be7 Nf3 O-O Bd3')],
  why='Knight, then the e-pawn: Black can still go three ways. Your knight comes out, and the d-pawn usually follows.', outcome='Back in the lines you know')
L('gi-c5', 'gi-c5', 'Benoni Defense and the Benko Gambit', 'Push past; take the b-pawn when it is offered', 'common',
  'd4 Nf6 c4 c5 d5 b5 cxb5 a6 Nc3 axb5 Nxb5 Qa5+ Nc3 Ne4 Qc2',
  alts=[('gi-c5-e6', 'Small e-pawn move', 'd4 Nf6 c4 c5 d5 e6 Nc3'),
        ('gi-c5-qa5', 'Queen gives check', 'd4 Nf6 c4 c5 d5 b5 cxb5 Qa5+ Nc3 Ne4 Qc2 Nxc3 Qxc3 Qxb5 e4'),
        ('gi-c5-bb7', 'Fianchetto', 'd4 Nf6 c4 c5 d5 b5 cxb5 Bb7 Nc3 e6 e4 exd5 exd5 Qe7+ Be2'),
        ('gi-c5-d6', 'Small d-pawn move', 'd4 Nf6 c4 c5 d5 b5 cxb5 d6 Nc3 a6 e4 axb5 Bxb5+ Bd7 Bd3'),
        ('gi-c5-d6v2', 'Hromádka System', 'd4 Nf6 c4 c5 d5 d6 Nc3 e6 e4 exd5 exd5 Be7 Nf3 O-O Bd3'),
        ('gi-c5-qa5bb7', 'Queen gives check, then fianchetto', 'd4 Nf6 c4 c5 d5 b5 cxb5 Qa5+ Nc3 Bb7 Bd2 Nxd5 Nxd5 Qxb5 Nc7+ Kd8 Nxb5 Nc6 Nc3')],
  why='Black hits the d-pawn from the side. Push past it. If the b-pawn is then offered, take it.', outcome='More room, or an extra pawn')
L('gi-e5', 'gi-c5', 'Budapest Gambit', 'Take the pawn, then both knights out', 'common',
  'd4 Nf6 c4 e5 dxe5 Ng4 Nf3 Nc6 Nc3 Ngxe5 Nxe5 Nxe5 e3 Bb4 Bd2',
  alts=[('gi-e5-d6', 'Small d-pawn move', 'd4 Nf6 c4 e5 dxe5 Ng4 Nf3 d6 Bf4 Nc6 exd6 Bxd6 Bxd6 cxd6 e3'),
        ('gi-e5-bc5', 'Bishop aims at f2', 'd4 Nf6 c4 e5 dxe5 Ng4 Nf3 Bc5 e3 O-O h3 Nh6 Bd3 d6 O-O'),
        ('gi-e5-ne4', 'Fajarowicz Defense', 'd4 Nf6 c4 e5 dxe5 Ne4 Nf3 Bc5 e3 O-O Bd3 Ng5 O-O Nxf3+ Qxf3 Nc6 Nc3'),
        ('gi-e5-ng8', 'Knight steps back', 'd4 Nf6 c4 e5 dxe5 Ng8 Nc3 Nc6 Nf3 Bb4 Bd2 Bxc3 Bxc3 Nge7 e3')],
  why='Black gives the e-pawn to get the knight to your side of the board. Take it and bring your knights out: Black spends three moves winning the pawn back, and your pieces are out first.', outcome='An easy game with more room')
L('gi-rest', 'gi-c5', 'Indian Defense: other second moves', 'The d-pawn two squares, or one', 'common',
  'd4 Nf6 c4 d5 cxd5',
  alts=[('gi-rest-d6', 'Old Indian Defense', 'd4 Nf6 c4 d6 Nc3 g6 e4'),
        ('gi-rest-d6e5', 'Old Indian Defense, then Ukrainian Variation', 'd4 Nf6 c4 d6 Nc3 e5 e3 exd4 exd4 Be7 Nf3 O-O Bd3 Bg4 O-O')],
  why='The d-pawn two squares is the Marshall Defense by another road; one square leads to the King\'s Indian setups.', outcome='Back in the lines you know')
L('gr-g6', 'gr-setup', 'Modern Defense', 'C-pawn, knight, e-pawn: the middle is yours', 'common',
  'd4 g6 c4 Bg7 Nc3 b6 e4 Bb7 Nf3 e6 Bd3 Ne7 O-O O-O Be3',
  alts=[('gr-g6-nf6', 'King\'s knight out', 'd4 g6 c4 Bg7 Nc3 Nf6 e4'),
        ('gr-g6-d6', 'Small d-pawn move', 'd4 g6 c4 Bg7 Nc3 d6 e4 Nf6 Nf3'),
        ('gr-g6-nf6v2', 'West Indian Defense', 'd4 g6 c4 Nf6 Nc3'),
        ('gr-g6-e6', 'Small e-pawn move', 'd4 g6 c4 Bg7 Nc3 e6 e4 Ne7 Nf3 O-O Bd3 c6 O-O d5 e5'),
        ('gr-g6-d6nc6', 'Small d-pawn move, then Kotov Variation', 'd4 g6 c4 Bg7 Nc3 d6 e4 Nc6 d5 Ne5 f4 Nd7 Nf3 Ngf6 Bd3'),
        ('gr-g6-d6e5', 'Small d-pawn move, then e-pawn two squares', 'd4 g6 c4 Bg7 Nc3 d6 e4 e5 Nf3 exd4 Nxd4 Nf6 Be2 O-O O-O'),
        ('gr-g6-c6', 'Small c-pawn move', 'd4 g6 c4 Bg7 Nc3 c6 e4 d6 Nf3 Bg4 Be3 Nd7 Be2 Ngf6 O-O')],
  why='Black fianchettoes first. Take the middle with three pawns.', outcome='More room')
L('gr-d6', 'gr-setup', 'Old Indian setups', 'C-pawn and knight; the e-pawn two squares when you can', 'common',
  'd4 d6 c4 e5 Nc3 exd4 Qxd4 Nc6 Qd1 Nf6 Bg5 Be7 e3 O-O Nf3',
  alts=[('gr-d6-nf6', 'King\'s knight out', 'd4 d6 c4 Nf6 Nc3'),
        ('gr-d6-e6', 'Small e-pawn move', 'd4 d6 c4 e6 Nc3'),
        ('gr-d6-g6', 'Small g-pawn move', 'd4 d6 c4 g6 Nc3 Bg7 e4'),
        ('gr-d6-c5', 'C-pawn two squares', 'd4 d6 c4 c5 d5'),
        ('gr-d6-c6', 'Anglo-Slav Opening', 'd4 d6 c4 c6 Nc3 Nf6 e4 g6 Nf3 Bg7 Bd3 O-O O-O Bg4 h3'),
        ('gr-d6-nc6', 'Queen\'s knight out', 'd4 d6 c4 Nc6 Nc3 e5 d5 Nd4 e3 Nf5 Nf3 Nf6 Bd3 Be7 O-O'),
        ('gr-d6-nd7', 'Queen\'s knight tucked in', 'd4 d6 c4 Nd7 Nc3 e5 Nf3 exd4 Nxd4 Ngf6 e4 Be7 Be2 O-O O-O'),
        ('gr-d6-bf5', 'Light bishop out', 'd4 d6 c4 Bf5 Nc3 Nf6 Qb3 b6 Nf3 e6 Bg5 Be7 e3 O-O Be2')],
  why='The small d-pawn move keeps every plan open. Yours stays the same.', outcome='More room')
L('gr-c5', 'gr-setup', 'Old Benoni Defense', 'Push past, back the pawn up, and castle early', 'common',
  'd4 c5 d5 e5 e4 d6 Bb5+ Bd7 Bxd7+ Nxd7 Nf3 Ngf6 Nc3 Be7 O-O',
  alts=[('gr-c5-e6', 'Small e-pawn move', 'd4 c5 d5 e6 c4'),
        ('gr-c5-nf6', 'Benoni-Indian Defense', 'd4 c5 d5 Nf6 c4'),
        ('gr-c5-d6', 'Small d-pawn move', 'd4 c5 d5 d6 c4 Nf6 Nc3'),
        ('gr-c5-d6e6', 'Small d-pawn move, then small e-pawn move', 'd4 c5 d5 d6 c4 e6 Nc3'),
        ('gr-c5-d6g6', 'Small d-pawn move, then small g-pawn move', 'd4 c5 d5 d6 c4 g6 e4 Bg7 Nc3 Nf6 Nf3 O-O Be2 Nbd7 O-O'),
        ('gr-c5-g6', 'Small g-pawn move', 'd4 c5 d5 g6 c4 Bg7 Nc3 Nf6 e4 O-O Nf3 d6 Be2'),
        ('gr-c5-d6e5', 'Small d-pawn move, then e-pawn two squares', 'd4 c5 d5 d6 c4 e5 Nc3 Nf6 e4 Be7 Nf3 O-O Bd3 Bg4 O-O'),
        ('gr-c5-c4', 'Small c-pawn move', 'd4 c5 d5 c4 Nc3 Nf6 e4 e6 Bxc4 exd5 exd5 Bb4 Ne2 O-O O-O')],
  why='Black hits the d-pawn on move one. Push past and back the pawn up. The middle is closed, so nothing hurries: the pieces come out and the king castles before any pawn goes forward on the wings.', outcome='More room, and a safe king')
L('gr-b6', 'gr-setup', 'Owen Defense', 'E-pawn two squares, bishop in front of the queen', 'rare',
  'd4 b6 e4 Bb7 Bd3 g6 Nf3 Bg7 O-O e6 c3 Ne7 Bg5 O-O Nbd2',
  alts=[('gr-b6-nf6', 'King\'s knight out', 'd4 b6 e4 Bb7 Bd3 Nf6 Qe2 e6 Nf3'),
        ('gr-b6-e6', 'Small e-pawn move', 'd4 b6 e4 Bb7 Bd3 e6 Nf3 Nf6 Qe2 Bb4+ c3 Be7 e5 Nd5 c4'),
        ('gr-b6-e6bb4', 'Small e-pawn move, then bishop gives check', 'd4 b6 e4 Bb7 Bd3 e6 Nf3 Bb4+ c3 Be7 O-O Nf6 Re1 O-O Nbd2'),
        ('gr-b6-d5', 'D-pawn two squares', 'd4 b6 e4 Bb7 Bd3 d5 e5 e6 c3 c5 Nf3 c4 Bc2 b5 O-O'),
        ('gr-b6-d6', 'Small d-pawn move', 'd4 b6 e4 Bb7 Bd3 d6 c4 Nd7 Nc3 e6 Nf3 Be7 O-O Ngf6 Re1')],
  why='Black aims a bishop at your e-pawn\'s square. Take the middle with both pawns and guard the e-pawn with the bishop.', outcome='A big center')
L('gr-e5', 'gr-gambit', 'Englund Gambit', 'Guard the pawn twice; when the queen grabs, the knight comes out, never the bishop', 'common',
  'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+ Ke7 Nxa2',
  alts=[('gr-e5-ke8', 'King steps out of check', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6 fxe6 Nxe6+ Ke8 Ndxc7+'),
        ('gr-e5-qa5', 'Queen steps back', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Qa5 Qxa5'),
        ('gr-e5-nge7', 'King\'s knight tucked in', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Nge7 Nxc7+'),
        ('gr-e5-qa5v2', 'Queen steps back on move 9', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qa5 Qxa5 Nxa5 Nxc7+'),
        ('gr-e5-f6v6', 'Small f-pawn move', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6 f6 exd7'),
        ('gr-e5-d6', 'Hartlaub-Charlick Gambit', 'd4 e5 dxe5 d6 Nf3 Nc6 Bg5'),
        ('gr-e5-bxc3', 'Bishop takes the knight', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Bxc3 Rxb2 Bxb2 Qb1'),
        ('gr-e5-ke8v2', 'King steps aside', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Ke8 Nxc7+'),
        ('gr-e5-qb6', 'Queen steps back on move 6', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Qb6 Nd5'),
        ('gr-e5-f6v7', 'Small f-pawn move on move 11', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 f6 Nf7+'),
        ('gr-e5-nge7v2', 'King\'s knight tucked in on move 9', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Nge7 Nxc7+'),
        ('gr-e5-kd8', 'King steps aside on move 9', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Kd8 Qg5+ f6 Qxg7'),
        ('gr-e5-bc3', 'Bishop slides over', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Bxb4 Nxb4'),
        ('gr-e5-bc3qd2', 'Bishop slides over, then queen comes out', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Qd2 Bxc3 Qxc3 Qc1#'),
        ('gr-e5-f6', 'Soller Gambit', 'd4 e5 dxe5 f6 e4 fxe5 Qh5+ g6 Qxe5+ Qe7 Qxh8 Qxe4+ Ne2'),
        ('gr-e5-d6v2', 'Small d-pawn move', 'd4 e5 dxe5 Nc6 Nf3 d6 Bg5 Be7 Bxe7 Qxe7 exd6 cxd6 Nc3 Nf6 e3'),
        ('gr-e5-f6v4', 'Small f-pawn move on move 4', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 f6 exf6 Nxf6 e3 d6 Bb5 Bd7 O-O'),
        ('gr-e5-f6v2', 'Soller Gambit Deferred', 'd4 e5 dxe5 Nc6 Nf3 f6 Bf4 fxe5 Nxe5 Nxe5 Bxe5 d6 Bg3 Nf6 e3'),
        ('gr-e5-d5', 'D-pawn two squares', 'd4 e5 dxe5 d5 e4 d4 Nf3 Nc6 Bb5 Bd7 O-O a6 Bxc6 Bxc6 Re1'),
        ('gr-e5-bc5', 'Felbecker Gambit', 'd4 e5 dxe5 Nc6 Nf3 Bc5 Nc3 d6 Bf4 Bg4 e3 Bxf3 Qxf3 dxe5 Bb5'),
        ('gr-e5-qe7', 'Queen comes out', 'd4 e5 dxe5 Qe7 Nc3 Qxe5 Nf3 Qf6 Bg5 Qg6 e4 h6 Bh4 Bb4 Bd3'),
        ('gr-e5-bc5v2', 'Bishop aims at f2', 'd4 e5 dxe5 Bc5 Nc3 Nc6 Bf4 Nge7 e3 Ng6 Bg3 Ngxe5 f4 Ng6 Nf3'),
        ('gr-e5-bd7', 'Bishop beside the queen', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+ Bd7 Qxd7#')],
  why='A pawn for a trap: the queen checks, takes your b-pawn and hits the rook. The bishop that hits her back walks into a pin. The knight guards the rook instead, and then your rook and both knights go after her and the king.', outcome='The queen is won')
L('gr-e5m', 'gr-gambit', 'Englund Gambit: the knight takes your pawn', 'Queen at the knight, then two knight sacrifices open the rook\'s file', 'common',
  'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 f6 Ne6+ dxe6 Qxc7+ Ke8 Nxf6+ Nxf6 Rd8#',
  alts=[('gr-e5m-ke8', 'King steps out of check', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 f6 Ne6+ Ke8 Nexc7+'),
        ('gr-e5m-d6', 'Small d-pawn move', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 d6 Qxc7+'),
        ('gr-e5m-c6', 'Small c-pawn move', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 c6 Qxe5'),
        ('gr-e5m-nc6', 'Knight steps back', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 Nc6 Nxf7+')],
  why='Black wins the pawn back and guards f7 with one move. The knight is tied to that job, so the queen hits it, and when a pawn comes to help, two knight checks clear the file to the king.', outcome='Mate on the back row')
L('gr-e5n', 'gr-gambit', 'Englund Gambit: the knight raid', 'Knight guards the c-pawn; the rook hits the queen before you take anything', 'common',
  'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 a6 axb4 cxb4 Ra1 Qb6 Nd5',
  alts=[('gr-e5n-bc5', 'Bishop aims at f2', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 Bc5 Rb1'),
        ('gr-e5n-axb5', 'Pawn takes the knight', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 a6 axb4 axb5 bxa5'),
        ('gr-e5n-d6', 'Small d-pawn move', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 d6 Rb1'),
        ('gr-e5n-qd8', 'Queen steps back', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 a6 axb4 cxb4 Ra1 Qd8 Nd5'),
        ('gr-e5n-nxc2', 'Knight takes the pawn with check', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 Nxc2+ Nxc2 Bb4 Nxb4 Qxb4 e3'),
        ('gr-e5n-qb6', 'Queen steps back on move 11', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 a6 axb4 Qb6 bxc5'),
        ('gr-e5n-nxc2v2', 'Knight takes the pawn with check on move 10', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 Nxc2+ Qxc2'),
        ('gr-e5n-nxc2v3', 'Knight takes the pawn with check on move 8', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Nxc2+ Nxc2 Qxb1 Qxb1'),
        ('gr-e5n-nc6', 'Knight steps back', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 Nc6 Nd5'),
        ('gr-e5n-na6', 'Knight steps back on move 10', 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 Na6 Nd5')],
  why='Black\'s knight jumps in beside the queen and threatens a check that wins your rook. Guard the pawn, then use the same in-between rook move twice: each time it sends the queen away first.', outcome='A piece up')
L('gr-f5', 'gr-gambit', 'Dutch Defense: the bishop comes out', 'The bishop goes at the knight\'s square; two mates wait on the diagonal', 'common',
  'd4 f5 Bg5 h6 Bh4 g5 e3 gxh4 Qh5#',
  alts=[('gr-f5-nf6', 'King\'s knight out', 'd4 f5 Bg5 Nf6 Bxf6 gxf6 e4 fxe4 Qh5#'),
        ('gr-f5-nf6exf6', 'King\'s knight out, then pawn takes back', 'd4 f5 Bg5 Nf6 Bxf6 exf6 c4 Bb4+ Nc3 O-O e3 d5 Qb3 Bxc3+ bxc3 dxc4 Bxc4+ Kh8 Ne2'),
        ('gr-f5-nf6exf6d5', 'King\'s knight out, then pawn takes back, then d-pawn two squares', 'd4 f5 Bg5 Nf6 Bxf6 exf6 c4 d5 Nc3 dxc4 e3 Be6 d5 Bf7 Bxc4 Bb4 Qa4+ c6 Qxb4'),
        ('gr-f5-d5', 'D-pawn two squares', 'd4 f5 Bg5 d5 c4 c6 Nc3 h6 Bf4 g5 Be5 Nf6 e3 Bg7 Bd3')],
  why='The f-pawn opens the diagonal to Black\'s king. Your bishop comes out at once, and the two most natural ways to chase it lose to a queen check.', outcome='Often a mate in nine moves')
L('gr-nc6', 'gr-gambit', 'Mikenas Defense', 'Push the d-pawn at the knight', 'rare',
  'd4 Nc6 d5 Ne5 e4 Nf6 f4 Ng6 e5 Ne4 Qe2 Nc5 f5 Nh4 Qg4',
  alts=[('gr-nc6-d6', 'Small d-pawn move', 'd4 Nc6 d5 Ne5 e4 d6 c4 Nf6 Nc3 g6 f4 Ned7 Bd3 Bg7 Nf3'),
        ('gr-nc6-c6', 'Small c-pawn move', 'd4 Nc6 d5 Ne5 e4 c6 f4 Ng6 Nc3 cxd5 f5 Ne5 Bf4 Nc6 exd5 Nb4 a3'),
        ('gr-nc6-e6', 'Small e-pawn move', 'd4 Nc6 d5 Ne5 e4 e6 Nc3 Bb4 Qd4 Bxc3+ Qxc3 d6 f4 Ng6 dxe6 Bxe6 f5'),
        ('gr-nc6-nb8', 'Montevideo Defense', 'd4 Nc6 d5 Nb8 e4 d6 c4 Nf6 Nc3 g6 Nf3 Bg7 Bd3 O-O O-O'),
        ('gr-nc6-nb4', 'Knight jumps forward', 'd4 Nc6 d5 Nb4 c4 e6 Nc3 exd5 cxd5 Nf6 e4 d6 Qa4+ Bd7 Qxb4 b6 Nf3')],
  why='The knight comes out in front of the c-pawn. Push at it, and your pawns keep chasing.', outcome='More room')

# ============================================================== notes
n('d4 d5 c4', 'C-pawn two squares', 'The Queen\'s Gambit. The c-pawn offers itself to pull Black\'s d-pawn out of the middle. If Black takes it, you get it back.', ['key'], arrows=['c4d5g'])
n('d4 d5 c4 c6', 'Slav Defense', 'Black backs the d-pawn up with the c-pawn and keeps the light bishop free to come out.')
n('d4 d5 c4 c6 Nc3', 'Queen\'s knight out', 'The setup\'s third move, against almost everything. A second piece on the d-pawn.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3', 'E-pawn one square', 'It guards the c-pawn with the bishop behind it. Your dark bishop waits at home: the e-pawn moves again later and lets it out.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3', 'King\'s knight out', 'Knights before bishops. This one watches the square in front of Black\'s e-pawn.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3', 'Bishop in front of the queen', 'It looks down the diagonal at the pawn in front of where Black castles.', ['key'], arrows=['d3h7g'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O', 'Castle', 'King safe, rook toward the middle. One move of the setup is left.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4', 'E-pawn again', 'The setup\'s last move. The e-pawn takes its second step, the middle opens and your dark bishop can come out at last.', ['key'], arrows=['c1g5g'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4', 'Knight takes back', 'Every recapture brings a piece forward.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4', 'Bishop takes back', 'It stands in the middle and still looks at the h-pawn.', arrows=['e4h7g'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2', 'Bishop steps back', 'Out of the knight\'s reach and still on the diagonal to the king. The queen will come in front of it.', ['key'], arrows=['c2h7g'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5', 'Knight into the middle', 'It takes the square in front of Black\'s e-pawn and points at the king\'s side.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4', 'Bishop out', 'A second guard for the knight, and your last minor piece is out.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4 c5 Qd3', 'Queen in front of the bishop', 'Queen and bishop line up on the diagonal to the king. Black\'s knight is all that stops the queen from landing beside it.', ['key'], arrows=['d3h7r'], circles=['f6r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4 c5 Qd3 cxd4 Ng4', 'Knight goes at the guard', 'It hits the knight that holds the mate off. If that knight takes yours, the queen gives mate next to the king.', ['key'], arrows=['g4f6r', 'd3h7r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4 c5 Qd3 cxd4 Ng4 Rd8 Nxf6+', 'Take the guard with check', 'The pawn has to take back, and the king\'s cover is torn open.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4 c5 Qd3 cxd4 Ng4 Rd8 Nxf6+ gxf6 Qh7+', 'Queen comes in', 'The king has one square.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4 c5 Qd3 cxd4 Ng4 Rd8 Nxf6+ gxf6 Qh7+ Kf8 Bxh6+', 'Bishop takes with check', 'The dark bishop joins in, and the king is driven into the middle.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4 c5 Qd3 cxd4 Ng4 Rd8 Nxf6+ gxf6 Qh7+ Kf8 Bxh6+ Ke7 Bg6', 'Bishop hits f7', 'Queen and bishop both hit f7, and only the king guards it.', ['key'], arrows=['g6f7r', 'h7f7r'], circles=['f7r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5', 'Bishop comes out', 'Black\'s light bishop gets outside the pawns before the e-pawn shuts it in. It no longer guards the b-pawn.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5', 'Take the d-pawn', 'The bishop has left the queenside. Trade pawns first, and your queen will have two targets.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3', 'Queen hits two pawns', 'The b-pawn the bishop used to guard, and the d-pawn. One move, two threats.', ['key'], arrows=['b3b7r', 'b3d5r'], circles=['b7r', 'd5r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6', 'Queen meets queen', 'Black guards the b-pawn and offers a trade. The d-pawn is left with one guard.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5', 'Knight takes the d-pawn', 'A pawn for nothing. If the knight takes back, your queen takes it. If the queens come off first, your knight takes Black\'s knight with check before you take back.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Qxb3 Nxf6+', 'Knight takes with check first', 'Don\'t take the queen yet. The check comes first, and the queen is still there to be taken next move.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Qxb3 Nxf6+ exf6 axb3', 'Take the queen', 'A pawn up. Your rook looks down its file at Black\'s a-pawn, and Black\'s f-pawns are doubled.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Qxb3 Nxf6+ exf6 axb3 Bb4+ Bd2', 'Block with the bishop', 'Offer the trade. Every piece that comes off makes the extra pawn count for more.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Qxb3 Nxf6+ exf6 axb3 Bb4+ Bd2 Bxd2+ Kxd2', 'King takes back', 'With the queens gone the king is safe in the middle, and it is already where it wants to be for the ending.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Qxb3 Nxf6+ exf6 axb3 Bb4+ Bd2 Bxd2+ Kxd2 O-O Bd3', 'Bishop offers a trade', 'Black\'s bishop is the better of the two. Offer to trade it.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Qxb3 Nxf6+ exf6 axb3 Bb4+ Bd2 Bxd2+ Kxd2 O-O Bd3 Be6 Bc4', 'Bishop offers again', 'The same offer on the other diagonal.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qb6 Nxd5 Qxb3 Nxf6+ exf6 axb3 Bb4+ Bd2 Bxd2+ Kxd2 O-O Bd3 Be6 Bc4 Bf5 Ne2', 'Knight out', 'It heads for the square your first knight left, to hold the middle.', arrows=['e2c3g'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7', 'Queen guards both', 'One square guards the b-pawn and the d-pawn.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3', 'King\'s knight out', 'The setup\'s next move, and the knight is headed for the middle.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5', 'Knight jumps at the queen', 'It hits the queen and the knight beside her.', ['key'], arrows=['e5d7r', 'e5c6r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Nxe5 dxe5', 'Pawn takes back', 'It hits the knight, and your light bishop has a clear road out.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Nxe5 dxe5 Ne4 Bb5', 'Bishop pins the queen', 'The queen is pinned to her king. Whatever she does, you win her for the bishop.', ['key'], arrows=['b5e8r'], circles=['d7r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7', 'Queen steps aside', 'She leaves the knight\'s reach, and leaves the d-pawn with one guard.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5', 'Take the d-pawn', 'Two of your pieces hit the pawn and only the knight guards it.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5', 'Queen takes back', 'A pawn up.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5', 'Queen pins the knight', 'She steps off the e-pawn\'s line and pins the knight to the king. Two pieces hit it now.', ['key'], arrows=['b5e8r'], circles=['c6r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2', 'Block with the bishop', 'Trades are welcome: you are a pawn up.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2', 'King takes back', 'The king stays in the middle. Your pieces are all aimed at the pinned knight.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6', 'Take the knight', 'Black takes back with the pawn, and that pawn is stuck on your queen\'s file.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5', 'Queen in front of the pawn', 'While she stands there the c-pawn can\'t move, and it is the next target.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5 Rab8 b3', 'Small b-pawn move', 'The rook was hitting it. Now a pawn guards it.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5 Rab8 b3 Rfd8 Bc4', 'Bishop out', 'The last minor piece comes out and your rooks are joined.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5 Rab8 b3 Rfd8 Bc4 e5 f4', 'F-pawn hits the e-pawn', 'If that pawn takes in the middle, the rank opens and your queen takes the bishop at the other end of it.', ['key'], arrows=['c5f5r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5 Rab8 b3 Rfd8 Bc4 e5 f4 exd4 Qxf5', 'Queen takes the bishop', 'A piece up. Black has a few checks and nothing more.', ['key'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5 Rab8 b3 Rfd8 Bc4 e5 f4 exd4 Qxf5 dxe3+ Kxe3', 'King takes the pawn', 'One more check is coming.')
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3 Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5 Rab8 b3 Rfd8 Bc4 e5 f4 exd4 Qxf5 dxe3+ Kxe3 Qb6+ Kf3', 'King steps aside', 'Out of the checks, and a piece up.')
n('d4 d5 c4 dxc4 e3', 'E-pawn one square', 'It opens the bishop\'s road to the pawn Black took. You get it back.', ['key'], arrows=['f1c4g'])
n('d4 d5 c4 dxc4 e3 b5', 'B-pawn guards the pawn', 'Black tries to keep it. One in three club players does.')
n('d4 d5 c4 dxc4 e3 b5 a4', 'A-pawn hits the guard', 'It hits the pawn that guards the pawn.', ['key'], arrows=['a4b5r'])
n('d4 d5 c4 dxc4 e3 b5 a4 c6', 'C-pawn guards the guard', 'The natural move, and the mistake: the long diagonal behind it is open all the way to the rook.')
n('d4 d5 c4 dxc4 e3 b5 a4 c6 axb5', 'Take', 'The c-pawn takes back, and the diagonal stays open.')
n('d4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3', 'Queen to the long diagonal', 'She hits the rook in the corner, and whatever steps in between is taken.', ['key'], arrows=['f3a8r'], circles=['a8r'])
n('d4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Nc6 Qxc6+', 'Take the knight with check', 'A piece for nothing.', ['key'])
n('d4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Nc6 Qxc6+ Bd7 Qa6', 'Queen steps away', 'You have won a knight. She stays beside the pawns Black pushed.')
n('d4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Nc6 Qxc6+ Bd7 Qa6 e6 Nc3', 'Queen\'s knight out', 'A knight ahead: now develop. This one also hits the b-pawn.')
n('d4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Nc6 Qxc6+ Bd7 Qa6 e6 Nc3 Bb4 Bd2', 'Bishop behind the knight', 'The knight was pinned to your king. With the bishop behind it, it is free to move again.')
n('d4 d5 c4 dxc4 e3 Nf6 Bxc4', 'Bishop takes the pawn back', 'The pawn is back, and the bishop is out in the same move. It looks at f7.', ['key'], arrows=['c4f7g'])
n('d4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3', 'Queen\'s knight out', 'The setup goes on: both knights, then castle.')
n('d4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 Bb4 Nf3', 'King\'s knight out', 'Let the bishop take if it wants to: the b-pawn takes back toward the middle.')
n('d4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 Bb4 Nf3 Bxc3+ bxc3', 'B-pawn takes back', 'Both bishops are yours, and your d-pawn has a pawn behind it now.')
n('d4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 Bb4 Nf3 Bxc3+ bxc3 O-O O-O', 'Castle', 'King safe first. You have both bishops, and the dark one has a diagonal waiting for it.', ['key'])
n('d4 d5 c4 dxc4 e3 e5 Bxc4', 'Bishop takes the pawn back', 'Leave Black\'s e-pawn alone. The bishop is out, and it looks at f7.', ['key'], arrows=['c4f7g'])
n('d4 d5 c4 dxc4 e3 e5 Bxc4 exd4 Nf3', 'Knight out, not the recapture', 'You leave the pawn for a move. If Black takes a second one, your bishop takes on f7 with check: if the king takes the bishop, your queen takes Black\'s queen.', ['key'], arrows=['c4f7r', 'd1d8r'])
n('d4 d5 c4 dxc4 e3 e5 Bxc4 exd4 Nf3 dxe3 Bxf7+', 'Bishop takes f7 with check', 'If the king takes, your queen takes Black\'s queen. If it steps aside, it can never castle.', ['key'])
n('d4 d5 c4 dxc4 e3 e5 Bxc4 exd4 Nf3 dxe3 Bxf7+ Ke7 Qb3', 'Queen guards the bishop', 'Black\'s king is stuck in the middle of the board, and it can\'t castle.')
n('d4 d5 c4 dxc4 e3 Bf5 Bxc4', 'Bishop takes the pawn back', 'The pawn first. The queen comes out at the b-pawn the bishop left as soon as Black makes another move.', ['key'])
n('d4 d5 c4 dxc4 e3 Bf5 Bxc4 e6 Qb3', 'Queen at the b-pawn', 'The bishop left it behind, and nothing guards it.', ['key'], arrows=['b3b7r'])
n('d4 d5 c4 c6 Nc3 Bf5 Qb3', 'Queen at the b-pawn', 'The same idea a move sooner: the bishop left the b-pawn behind.', ['key'], arrows=['b3b7r'])
n('d4 d5 c4 c6 Nc3 Nf6 e3 Bg4 Qb3', 'Queen at the b-pawn', 'The bishop went the other way, and the b-pawn is just as alone.', ['key'], arrows=['b3b7r'])
n('d4 d5 c4 e6', 'Queen\'s Gambit Declined', 'Black holds the d-pawn with the e-pawn. The light bishop is shut in behind it.')
n('d4 d5 c4 e6 Nc3', 'Queen\'s knight out', 'The same third move as against the Slav.', ['key'])
n('d4 d5 c4 e6 Nc3 Nf6 e3', 'E-pawn one square', 'It guards the c-pawn and opens the bishop\'s way. The same setup as against the Slav, in the same order.', ['key'])
n('d4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3', 'King\'s knight out', 'Knights, then the bishop.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3 O-O Bd3', 'Bishop in front of the queen', 'On its diagonal toward Black\'s king.', arrows=['d3h7g'])
n('d4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O', 'Castle', 'The setup is done but for the e-pawn\'s second step.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O cxd4 exd4', 'E-pawn takes back', 'Toward the middle, and the dark bishop\'s road is open.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O cxd4 exd4 Nc6 a3', 'Small a-pawn move', 'It keeps Black\'s knight off the square from which it would hit your bishop.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O cxd4 exd4 Nc6 a3 a6 c5', 'C-pawn pushes past', 'It takes room on the queen\'s side, and your b-pawn can follow it.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3', 'King\'s knight out', 'Carry on with the setup. If the bishop takes your knight, the b-pawn takes back toward the middle.', ['key'])
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3', 'B-pawn takes back', 'Both bishops are yours, and your d-pawn has a pawn behind it now.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3', 'Bishop hits the knight', 'Leave the c-pawn. If the knight takes it, your queen chases it and you win the pawn back with more.', ['key'])
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2', 'Queen hits the knight', 'It has one way back.', ['key'])
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5', 'Take the d-pawn', 'When the e-pawn takes back, the file in front of Black\'s king is open. Your queen will take on it with check.', ['key'])
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5 exd5 Bxe4', 'Bishop takes the knight', 'The pawn takes back, and your queen takes that pawn with check.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5 exd5 Bxe4 dxe4 Qxe4+', 'Queen takes with check', 'The pawn is back, and the check gains a move for the next one.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5 exd5 Bxe4 dxe4 Qxe4+ Be6 Qxb7', 'Queen takes the b-pawn', 'A pawn up. Nothing guarded it once the bishop moved.')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5 exd5 Bxe4 dxe4 Qxe4+ Be6 Qxb7 Nd7 Ba3', 'Bishop to the long diagonal', 'It stops Black from castling: the king would have to cross a square the bishop hits.', arrows=['a3f8r'])
n('d4 d5 c4 e6 Nc3 c6 e4', 'E-pawn two squares', 'A gambit of your own. If Black takes, you have open lines for every piece; if not, you have the whole middle.', ['key'])
n('d4 d5 c4 Nf6 cxd5', 'Take the d-pawn', 'The knight is its only guard. Whatever takes back will be chased, and your center pawns come forward with every chase.', ['key'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3', 'King\'s knight out', 'It watches the square Black\'s e-pawn would like to strike from. Then your e-pawn goes two squares at the knight.', ['key'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4', 'E-pawn hits the knight', 'Two pawns side by side in the middle, and the knight has to move again.', ['key'], arrows=['e4d5r'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3', 'Knight guards the e-pawn', 'And the setup\'s knight is out.')
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3', 'Bishop in front of the queen', 'A second guard for the e-pawn, and the bishop points at the h-pawn.', arrows=['d3h7g'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5', 'E-pawn pushes at the knight', 'The knight is the king\'s only guard. Once it leaves, the bishop\'s diagonal to the h-pawn is yours.', ['key'], arrows=['d3h7r'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5 Nd5 Bxh7+', 'Bishop takes the h-pawn with check', 'The classic sacrifice. If the king takes, knight and queen come in with checks.', ['key'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5 Nd5 Bxh7+ Kxh7 Ng5+', 'Knight check', 'The queen\'s road to the h-file opens behind it.', ['key'], arrows=['d1h5g'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5 Nd5 Bxh7+ Kxh7 Ng5+ Kg8 Qh5', 'Queen to the h-file', 'She threatens mate on the square next to the king.', ['key'], arrows=['h5h7r'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bf5 Nbd2', 'Queen\'s knight beside the queen', 'It guards the square your e-pawn is going to. On its usual square the knight could be traded off; from here it can\'t.', ['key'])
n('d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 Bf5 Nbd2 e6 e4', 'E-pawn forks knight and bishop', 'It hits both at once. If the bishop takes the pawn, your knight takes the bishop.', ['key'], arrows=['e4d5r', 'e4f5r'])
n('d4 d5 c4 Nf6 cxd5 Qxd5 Nc3', 'Knight hits the queen', 'She has to move again, and you are a move ahead.', ['key'], arrows=['c3d5r'])
n('d4 d5 c4 e5 dxe5', 'Take the pawn', 'The Albin Countergambit. Take it: the pawn Black pushes next is a nuisance, not worth a pawn.', ['key'])
n('d4 d5 c4 e5 dxe5 d4 Nf3', 'King\'s knight out', 'The knight first, and it hits the pawn. The e-pawn one square instead walks into a famous trap.', ['key'])
n('d4 d5 c4 Nc6 Nc3', 'Queen\'s knight out', 'The setup carries on. If Black takes the c-pawn now, your d-pawn pushes at the knight.', ['key'])
n('d4 d5 c4 Bf5 cxd5', 'Take the d-pawn', 'The queen has to take back, and your knight will hit her.', ['key'])
n('d4 Nf6 c4', 'C-pawn two squares', 'The same second move against the knight.', ['key'])
n('d4 Nf6 c4 g6 Nc3', 'Queen\'s knight out', 'It gets the e-pawn ready to go two squares.')
n('d4 Nf6 c4 g6 Nc3 Bg7 e4', 'E-pawn two squares', 'Black let you have the middle, so take all of it: three pawns abreast. Against the fianchetto the e-pawn does not stop at one square.', ['key'], circles=['c4g', 'd4g', 'e4g'])
n('d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3', 'King\'s knight out', 'Behind the pawns, guarding the d-pawn.')
n('d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2', 'Bishop one square', 'It clears the way to castle. Nothing more is asked of it yet.', ['key'])
n('d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O', 'Castle', 'Your king is safe before the middle is touched.', ['key'])
n('d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O e5 Be3', 'Bishop out', 'Your last piece comes out, and it backs up the d-pawn Black just hit.')
n('d4 Nf6 c4 e6 Nc3', 'Queen\'s knight out', 'The setup\'s third move, here too.', ['key'])
n('d4 Nf6 c4 e6 Nc3 Bb4 e3', 'E-pawn one square', 'The setup goes on around the pin. If the bishop takes your knight, the b-pawn takes back toward the middle.', ['key'])
n('d4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3', 'B-pawn takes back', 'Both bishops are yours, and your d-pawn has a pawn behind it now.')
n('d4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3', 'Bishop in front of the queen', 'On its diagonal toward the king.', arrows=['d3h7g'])
n('d4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5', 'Take the d-pawn', 'If the knight takes back, your e-pawn goes two squares at it.')
n('d4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5 Nxd5 e4', 'E-pawn hits the knight', 'Two pawns in the middle. If the knight takes your c-pawn, it doesn\'t get out again.', ['key'], arrows=['e4d5r'])
n('d4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5 Nxd5 e4 Nxc3 Qc2', 'Queen hits the knight', 'The knight has no safe square.', ['key'])
n('d4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5 Nxd5 e4 Nxc3 Qc2 Qxd4 Be3', 'Bishop hits the queen', 'The queen is the knight\'s only guard, and now she is hit too.', ['key'])
n('d4 f5 Bg5', 'Bishop comes out at once', 'It stands where Black\'s knight wants to go and dares the pawns to chase it. The setup waits: against the f-pawn the bishop goes first.', ['key'])
n('d4 f5 Bg5 h6 Bh4', 'Bishop steps back', 'It stays on the diagonal and invites the g-pawn forward.')
n('d4 f5 Bg5 h6 Bh4 g5 e3', 'E-pawn one square', 'It opens the queen\'s diagonal to the king. If the pawn takes your bishop, the queen gives mate.', ['key'], arrows=['d1h5r'])
n('d4 f5 Bg5 h6 Bh4 g5 e3 gxh4 Qh5#', 'Mate', 'The f-pawn and the g-pawn both left the king\'s diagonal.', ['key'])
n('d4 f5 Bg5 Nf6 Bxf6', 'Take the knight', 'Whichever pawn takes back, the pawns in front of Black\'s king are loosened.')
n('d4 f5 Bg5 Nf6 Bxf6 gxf6 e4', 'E-pawn two squares', 'It offers a pawn. If the f-pawn takes it, the queen gives mate on the diagonal it opened.', ['key'], arrows=['d1h5r'])
n('d4 f5 Bg5 Nf6 Bxf6 gxf6 e4 fxe4 Qh5#', 'Mate', 'The king has no square, and nothing can block.', ['key'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5', 'Knight into the middle', 'It hits the bishop, and it threatens to take the c-pawn with a check that also hits the rook.', ['key'], arrows=['d5b4r', 'd5c7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2', 'Queen takes back', 'The knight\'s threat is still there.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2', 'Queen takes the a-pawn', 'The last grab. She hits your rook once more.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1', 'Rook to the middle file', 'Out of the queen\'s reach, and behind your queen on the file Black\'s king is about to step onto. The knight\'s check is still coming.', ['key'], arrows=['d5c7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8', 'King guards the c-pawn', 'It stops the knight\'s check, and it stands on the file of your queen and rook.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5', 'Second knight, second fork', 'This one aims at f7, where it would hit king and rook again. Black can\'t cover everything.', ['key'], arrows=['g5f7r'], circles=['f7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6', 'Knight guards f7', 'From the edge of the board. The file in front of the king is still shut by Black\'s own pawn.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6', 'E-pawn offers itself', 'It hits two pawns at once to pull one of them off its file. Whichever takes, a knight sacrifice opens the file to the king.', ['key'], arrows=['e6d7r', 'e6f7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6 fxe6 Nxe6+', 'Knight takes with check', 'A knight for the open file. The pawn in front of the king has to take it.', ['key'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+', 'Knight drops back with check', 'It steps off the file, so your queen gives check, and it lands on Black\'s queen. The king has to move and the queen is yours.', ['key'], arrows=['d2d8r', 'c3a2r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+ Ke7 Nxa2', 'Take the queen', 'A queen for a knight and a pawn.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+ Bd7 Qxd7#', 'Mate', 'The bishop blocked the check. The queen takes it with the rook behind her.', ['key'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5', 'Knight takes the pawn', 'It wins the pawn back and guards f7 from there.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3', 'Queen hits the knight', 'The knight can\'t leave: it is all that guards f7. And the queen threatens to take the c-pawn with check.', ['key'], arrows=['c3e5r', 'c3c7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 f6', 'F-pawn guards the knight', 'It also hits your knight. Don\'t move it away.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 f6 Ne6+', 'Knight check', 'A sacrifice to open the file your rook stands on. The pawn has to take.', ['key'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 f6 Ne6+ dxe6 Qxc7+', 'Queen takes with check', 'The king has one square.', ['key'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 f6 Ne6+ dxe6 Qxc7+ Ke8 Nxf6+', 'Knight takes with check', 'Your own knight stood in the rook\'s way. It leaves with a check, so Black has no time to cover the back row.', ['key'], arrows=['d1d8r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5 Nxe5 Qc3 f6 Ne6+ dxe6 Qxc7+ Ke8 Nxf6+ Nxf6 Rd8#', 'Mate', 'The rook lands beside the king with the queen guarding it.', ['key'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4', 'Knight raids', 'It threatens to take your c-pawn with a check that hits the rook.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4', 'Knight guards the c-pawn', 'The fork is covered. From here the knight can jump at the queen.', ['key'], arrows=['d4c2g'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5', 'C-pawn hits your knight', 'If the knight leaves, the fork on your c-pawn is back.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1', 'Rook hits the queen first', 'An in-between move. The queen has to go, and then your rook is no longer hanging when the knight moves.', ['key'], arrows=['b1b2r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5', 'Knight hits the queen', 'Out of the pawn\'s reach and onto the queen. Now it is your knight that threatens the check on the c-pawn, king and rook at once.', ['key'], arrows=['b5a3r', 'b5c7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3', 'A-pawn hits the knight', 'It has no good way back: if it retreats, your other knight jumps into the middle and uncovers the bishop on the queen.', ['key'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 Na6 Nd5', 'Knight into the middle', 'It uncovers your bishop on the queen, and two knights now aim at the same check.', ['key'], arrows=['d2a5r', 'd5c7r', 'b5c7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 Nc6 Nd5', 'Knight into the middle', 'It uncovers your bishop on the queen, and two knights now aim at the same check.', ['key'], arrows=['d2a5r', 'd5c7r', 'b5c7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 a6', 'A-pawn hits your knight', 'The last trick: after the trade on the b-file both your knights will be attacked.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 a6 axb4', 'Take the knight', 'A piece up. Black takes back and hits your second knight as well.')
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 a6 axb4 cxb4 Ra1', 'Rook hits the queen again', 'The same in-between move. She has to leave, and then the a-pawn can\'t take your knight: your rook would take the rook behind it.', ['key'], arrows=['a1a5r', 'a1a8g'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3 Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3 a6 axb4 cxb4 Ra1 Qb6 Nd5', 'Knight hits the queen', 'It gets away from the pawn with a threat, and both knights aim at the check on the c-pawn.', ['key'], arrows=['d5b6r', 'd5c7r', 'b5c7r'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Bxb4', 'Bishop takes?', 'It gets out of the pin. Black\'s knight takes back with a new threat.', ['warn'])
n('d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Bxb4 Nxb4', 'Knight takes back', 'The rook in the corner still hangs, and the knight threatens a check on the c-pawn that hits king and rook. The game is lost in seven moves.')
# the other side's moves that start a named line
n('d4 Nc6', 'Mikenas Defense')
n('d4 b6', 'English Defense')
n('d4 Nc6 d5 Nb8', 'Montevideo Defense')
n('d4 Nf6 c4 c5', 'Benoni Defense')
n('d4 Nf6 c4 d5', 'Marshall Defense')
n('d4 Nf6 c4 d6', 'Old Indian Defense')
n('d4 Nf6 c4 e5', 'Budapest Gambit')
n('d4 Nf6 c4 g6', 'West Indian Defense')
n('d4 c5 d5 Nf6', 'Benoni-Indian Defense')
n('d4 c6 c4 Nf6', 'Slav Indian')
n('d4 c6 c4 d5', 'Slav Defense')
n('d4 c6 c4 d6', 'Anglo-Slav Opening')
n('d4 d5 c4 Bf5', 'Baltic Defense')
n('d4 d5 c4 Nc6', 'Chigorin Defense')
n('d4 d5 c4 Nf6', 'Marshall Defense')
n('d4 d5 c4 c5', 'Austrian Defense')
n('d4 d5 c4 dxc4', 'Queen\'s Gambit Accepted')
n('d4 d5 c4 e5', 'Albin Countergambit')
n('d4 d6 c4 c6', 'Anglo-Slav Opening')
n('d4 d6 c4 e5', 'English Rat')
n('d4 e5 dxe5 d6', 'Hartlaub-Charlick Gambit')
n('d4 e5 dxe5 f6', 'Soller Gambit')
n('d4 e6 c4 Bb4+', 'Kangaroo Defense')
n('d4 e6 c4 b6', 'English Defense')
n('d4 e6 c4 d5', 'Queen\'s Gambit Declined')
n('d4 g6 c4 Nf6', 'West Indian Defense')
n('d4 Nf6 c4 c5 d5 b5', 'Benko Gambit')
n('d4 Nf6 c4 c5 d5 d6', 'Hromádka System')
n('d4 Nf6 c4 d6 Nc3 e5', 'Ukrainian Variation')
n('d4 Nf6 c4 e5 dxe5 Ne4', 'Fajarowicz Defense')
n('d4 Nf6 c4 e6 Nc3 Bb4', 'Nimzo-Indian Defense')
n('d4 Nf6 c4 g6 Nc3 d5', 'Grünfeld Defense')
n('d4 c5 d5 d6 c4 Nf6', 'Hromádka System')
n('d4 c5 d5 e5 e4 d6', 'Semi-Benoni')
n('d4 d5 c4 c6 Nc3 e6', 'Accelerated Move Order')
n('d4 d5 c4 e6 Nc3 c5', 'Tarrasch Defense')
n('d4 d5 c4 e6 Nc3 c6', 'Accelerated Move Order')
n('d4 d6 c4 Bf5 Nc3 Nf6', 'Janowski Variation')
n('d4 e5 dxe5 Nc6 Nf3 Bc5', 'Felbecker Gambit')
n('d4 e5 dxe5 Nc6 Nf3 f6', 'Soller Gambit Deferred')
n('d4 e6 c4 Bb4+ Nc3 Nf6', 'Nimzo-Indian Defense')
n('d4 e6 c4 c6 Nc3 d5', 'Accelerated Move Order')
n('d4 Nf6 c4 c5 d5 b5 cxb5 a6', 'Benko Gambit Accepted')
n('d4 d5 c4 dxc4 e3 e6 Nf3 Nf6', 'Traditional System')
n('d4 d5 c4 e5 dxe5 d4 Nf3 c5', 'Tartakower Defense')
n('d4 d5 c4 e6 Nc3 c5 cxd5 cxd4', 'Schara Gambit')
n('d4 d5 c4 e6 Nc3 c5 cxd5 exd5', 'Tarrasch Defense')
n('d4 g6 c4 Bg7 Nc3 d6 e4 Nc6', 'Kotov Variation')
n('d4 Nf6 c4 e6 Nc3 Bb4 e3 O-O Nf3 d5', 'Ragozin Variation')
n('d4 d5 c4 e5 dxe5 d4 Nf3 Nc6 g3 Bg4', 'Bg4 Line')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 O-O', 'Ragozin Variation')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Be7 Nf3 O-O', 'Three Knights Variation')
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bb4', 'Romih Variation')
n('d4 d5 c4 c6 Nc3 Nf6 e3 e6 Nf3 Nbd7 Bd3 Bd6', 'Chigorin Defense')
n('d4 d5 c4 dxc4 e3 Nf6 Bxc4 e6 Nc3 a6 Nf3 b5', '.. a6 Sideline')
n('d4 d5 c4 dxc4 e3 e6 Nf3 Nf6 Bxc4 Be7 O-O O-O', 'Traditional System')
n('d4 d5 c4 e6 Nc3 Nf6 e3 Bb4 Nf3 O-O Bd3 c5', 'Gligoric System')
n('d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O e5', 'Positional Defense')
n('d4 Nf6 c4 g6 Nc3 Bg7 e4 d6 Nf3 O-O Be2 Nc6 O-O e5', 'Aronin-Taimanov Defense')
n('d4 d5 c4 c6 Nc3 Nf6 e3 g6 Nf3 Bg7 Bd3 O-O O-O Bg4', 'Smyslov Defense')
