"""White against the French, a second variation: the Exchange with the c-pawn (the Monte Carlo), a pack for the slot
'whiteFrench' beside the Advance (see PACKS in content2_meta.py). For a player who wants open positions: the pawns
are traded on move three and the middle never locks.

One setup: trade in the middle, the c-pawn two squares, then both knights, the bishop (it takes back on the c-file
when Black takes there) and castle. The lines were drafted with pipeline/draft.py: Black's moves by the Maia
1300/1500 odds, yours from the setup's order wherever Stockfish 17.1 accepts it and the engine's move elsewhere. SAN
is internal; notes are plain English."""
from content import n, J, L, PARTS

PARTS.extend([
  dict(id='fx-open', ch='frenchx', title='Trade, then the c-pawn', kicker='Exchange Variation, Monte Carlo',
       blurb="Black's d-pawn comes to meet yours and you take it. The middle is open from move three, and the c-pawn hits what is left of it. Then the pieces come out with nothing in their way: both knights, the bishop, castle."),
  dict(id='fx-other', ch='frenchx', title='No d-pawn to trade', kicker='Other second moves',
       blurb='Black holds the d-pawn back. Take the middle with both pawns and develop the same way.'),
])

L('fx-main', 'fx-open', 'Both knights, the bishop, castle', 'Every piece comes out on an open line', 'core',
  'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Be7 Nf3 O-O Bd3',
  alts=[('fx-main-dxc4', 'Pawn takes the pawn', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 dxc4 Bxc4 Bb4 Nf3 O-O O-O'),
        ('fx-main-be6', 'Bishop guards the d-pawn', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Be6 cxd5 Bxd5 Nf3'),
        ('fx-main-dxc4nc6', 'Pawn takes the pawn, then queen\'s knight out', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 dxc4 Bxc4 Nc6 Nf3'),
        ('fx-main-c6', 'Small c-pawn move', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 c6 Nf3 Bg4 Bd3'),
        ('fx-main-c6bb4', 'Small c-pawn move, then bishop pins the knight', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 c6 Nf3 Bb4 Bd3 O-O O-O'),
        ('fx-main-be6nxd5', 'Bishop guards the d-pawn, then knight takes back', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Be6 cxd5 Nxd5 Nf3 Bb4 Bd2'),
        ('fx-main-c6bd6', 'Small c-pawn move, then bishop to the middle', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 c6 Nf3 Bd6 Bd3'),
        ('fx-main-nc6', 'Queen\'s knight out', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Nc6 Nf3 Bb4 Bd3'),
        ('fx-main-be6nxd5nxc3', 'Bishop guards the d-pawn, then the knights are traded', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Be6 cxd5 Nxd5 Nf3 Nxc3 bxc3'),
        ('fx-main-c6be7', 'Small c-pawn move, then bishop to the quiet square', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 c6 Nf3 Be7 Bd3 O-O O-O')],
  why='Four in ten bring the knight out. You have traded in the middle and hit the last pawn there, so the game is open from move four and nothing stands in your pieces\' way.', outcome='Open lines and active pieces')
L('fx-pin', 'fx-open', 'The bishop pins your knight', 'Keep developing: the other knight, the bishop, castle', 'core',
  'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Bb4 Nf3 O-O Bd3 Re8+ Be3 Bg4 O-O',
  alts=[('fx-pin-ne4', 'Knight jumps forward', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Bb4 Nf3 Ne4 Qb3'),
        ('fx-pin-bg4', 'Both your knights pinned', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Bb4 Nf3 Bg4 Bd3'),
        ('fx-pin-bxc3', 'Bishop takes the knight with check', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Bb4 Nf3 Bxc3+ bxc3 O-O Bd3'),
        ('fx-pin-bg4v2', 'Bishop pins the knight on move 7', 'e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Bb4 Nf3 O-O Bd3 Bg4 O-O')],
  why='The move you will meet most once both knights are out. The pin changes nothing: the same pieces go to the same squares, and you castle out of it.', outcome='Castled, with the freer game')
L('fx-c6', 'fx-open', 'The c-pawn holds the middle', 'The same pieces to the same squares', 'common',
  'e4 e6 d4 d5 exd5 exd5 c4 c6 Nc3 dxc4 Bxc4',
  alts=[('fx-c6-nf6', 'King\'s knight out', 'e4 e6 d4 d5 exd5 exd5 c4 c6 Nc3 Nf6 Nf3'),
        ('fx-c6-be6', 'Bishop guards the d-pawn', 'e4 e6 d4 d5 exd5 exd5 c4 c6 Nc3 Be6 cxd5 cxd5 Nf3'),
        ('fx-c6-bb4', 'Bishop pins the knight', 'e4 e6 d4 d5 exd5 exd5 c4 c6 Nc3 Bb4 Nf3 Nf6 Bd3'),
        ('fx-c6-be6bxd5', 'Bishop guards the d-pawn, then bishop takes back', 'e4 e6 d4 d5 exd5 exd5 c4 c6 Nc3 Be6 cxd5 Bxd5 Nf3'),
        ('fx-c6-bb4bxc3', 'Bishop pins the knight, then bishop takes the knight with check', 'e4 e6 d4 d5 exd5 exd5 c4 c6 Nc3 Bb4 Nf3 Bxc3+ bxc3')],
  why='Two in ten guard the d-pawn with the c-pawn before anything else. Nothing changes for you: knights, bishop, castle.', outcome='Easy development')
L('fx-takes', 'fx-open', 'Black takes the c-pawn', 'The bishop takes back and is out in one move', 'common',
  'e4 e6 d4 d5 exd5 exd5 c4 dxc4 Bxc4 Bb4+ Nc3',
  alts=[('fx-takes-nf6', 'King\'s knight out', 'e4 e6 d4 d5 exd5 exd5 c4 dxc4 Bxc4 Nf6 Nc3'),
        ('fx-takes-be6', 'Bishop offers a trade', 'e4 e6 d4 d5 exd5 exd5 c4 dxc4 Bxc4 Be6 Bxe6 fxe6 Nc3'),
        ('fx-takes-nc6', 'Queen\'s knight out', 'e4 e6 d4 d5 exd5 exd5 c4 dxc4 Bxc4 Nc6 Nf3 Bg4 O-O'),
        ('fx-takes-nc6nf6', 'Queen\'s knight out, then king\'s knight out', 'e4 e6 d4 d5 exd5 exd5 c4 dxc4 Bxc4 Nc6 Nf3 Nf6 Nc3')],
  why='Two in ten take. Your bishop takes back and already looks at f7, and your d-pawn has the middle to itself.', outcome='A lead in development')
L('fx-fourth', 'fx-open', 'The bishop guards the pawn', 'Trade on that square and bring the knight out', 'rare',
  'e4 e6 d4 d5 exd5 exd5 c4 Be6 cxd5 Qxd5 Nc3',
  alts=[('fx-fourth-bxd5', 'Bishop takes back', 'e4 e6 d4 d5 exd5 exd5 c4 Be6 cxd5 Bxd5 Nc3 Nf6 Nf3'),
        ('fx-fourth-bxd5bb4', 'Bishop takes back, then bishop pins the knight', 'e4 e6 d4 d5 exd5 exd5 c4 Be6 cxd5 Bxd5 Nc3 Bb4 Nf3')],
  why='One rule whenever this bishop comes out to guard the d-pawn: take the pawn. Whatever takes back stands in the open.', outcome='Better for you')
L('fx-queen', 'fx-open', 'The queen takes back', 'Bring the knight out with a hit on the queen', 'rare',
  'e4 e6 d4 d5 exd5 Qxd5 Nc3 Qd8 Nf3 Bb4 Bd3',
  alts=[('fx-queen-bb4', 'Bishop pins the knight', 'e4 e6 d4 d5 exd5 Qxd5 Nc3 Bb4 Nf3 Bxc3+ bxc3 Nf6 Bd3'),
        ('fx-queen-nc6', 'Queen\'s knight out', 'e4 e6 d4 d5 exd5 Qxd5 Nc3 Qd8 Nf3 Nc6 Bd3'),
        ('fx-queen-bb4nf6', 'Bishop pins the knight, then king\'s knight out', 'e4 e6 d4 d5 exd5 Qxd5 Nc3 Bb4 Nf3 Nf6 Bd3'),
        ('fx-queen-qa5', 'Queen to the side', 'e4 e6 d4 d5 exd5 Qxd5 Nc3 Qa5 Nf3 Bb4 Bd3 Bxc3+ bxc3 Qxc3+ Bd2'),
        ('fx-queen-nf6', 'King\'s knight out', 'e4 e6 d4 d5 exd5 Qxd5 Nc3 Qd8 Nf3 Nf6 Bd3 Bb4 O-O'),
        ('fx-queen-qa5nf6', 'Queen to the side, then king\'s knight out', 'e4 e6 d4 d5 exd5 Qxd5 Nc3 Qa5 Nf3 Nf6 Bd3')],
  why='Nearly two in ten take back with the queen. It is out too early, and the knight comes out with a hit on it.', outcome='Moves in hand')
L('fx-c5', 'fx-other', 'Franco-Sicilian Defense', 'The c-pawn instead: knight out, and take back in the middle with it', 'common',
  'e4 e6 d4 c5 Nf3 cxd4 Nxd4 Nc6 Nc3',
  alts=[('fx-c5-d5', 'Marshall Counterattack', 'e4 e6 d4 c5 Nf3 d5 Nc3'),
        ('fx-c5-a6', 'Drazic Variation', 'e4 e6 d4 c5 Nf3 a6 d5'),
        ('fx-c5-bc5', 'Paulsen-Basman Defense', 'e4 e6 d4 c5 Nf3 cxd4 Nxd4 Bc5 Nc3'),
        ('fx-c5-a6v2', 'Kan Variation', 'e4 e6 d4 c5 Nf3 cxd4 Nxd4 a6 Nc3'),
        ('fx-c5-nf6', 'King\'s knight out', 'e4 e6 d4 c5 Nf3 cxd4 Nxd4 Nf6 Nc3'),
        ('fx-c5-nc6', 'Franco-Sicilian Variation', 'e4 e6 d4 c5 Nf3 Nc6 d5 exd5 exd5 Nce7 d6'),
        ('fx-c5-nf6v2', 'King\'s knight out before the trade', 'e4 e6 d4 c5 Nf3 Nf6 e5 Nd5 c4')],
  why='The likeliest second move after the main one. Let Black trade: your knight takes back and the game is as open as you like it.', outcome='An open game with more space')
L('fx-d6', 'fx-other', 'Small Center Defense', 'Two small pawn moves: both knights out behind your two pawns', 'rare',
  'e4 e6 d4 d6 Nf3 Be7 Nc3',
  alts=[('fx-d6-nf6', 'King\'s knight out', 'e4 e6 d4 d6 Nf3 Nf6 Nc3'),
        ('fx-d6-c6', 'Small c-pawn move', 'e4 e6 d4 d6 Nf3 c6 Nc3'),
        ('fx-d6-a6', 'Small a-pawn move', 'e4 e6 d4 d6 Nf3 a6 Nc3'),
        ('fx-d6-nd7', 'Queen\'s knight tucked in', 'e4 e6 d4 d6 Nf3 Nd7 Nc3'),
        ('fx-d6-h6', 'Small h-pawn move', 'e4 e6 d4 d6 Nf3 h6 Nc3 a6 Bd3'),
        ('fx-d6-bd7', 'Bishop beside the queen', 'e4 e6 d4 d6 Nf3 Bd7 Nc3')],
  why='Black gives you the middle. Take it, and develop as always.', outcome='A big center')
L('fx-second', 'fx-other', 'Other second moves', 'The knight, the fianchetto, the early queen', 'rare',
  'e4 e6 d4 Nf6 e5 Nd5 c4 Nb6 Nf3',
  alts=[('fx-second-b6', 'Small b-pawn move', 'e4 e6 d4 b6 Nc3 Bb7 Nf3 Bb4 Bd3 Bxc3+ bxc3'),
        ('fx-second-c6', 'Small c-pawn move', 'e4 e6 d4 c6 Nf3 h6 Nc3'),
        ('fx-second-b6bb4', 'Small b-pawn move, then bishop pins the knight', 'e4 e6 d4 b6 Nc3 Bb7 Nf3 Bb4 Bd3 Nf6 Qe2'),
        ('fx-second-b6nf6', 'Small b-pawn move, then king\'s knight out', 'e4 e6 d4 b6 Nc3 Bb7 Nf3 Nf6 Bd3'),
        ('fx-second-c6nf6', 'Small c-pawn move, then king\'s knight out', 'e4 e6 d4 c6 Nf3 Nf6 Nc3'),
        ('fx-second-ne7', 'Knight steps back', 'e4 e6 d4 Nf6 e5 Nd5 c4 Ne7 Nc3'),
        ('fx-second-qh4', 'Queen comes out', 'e4 e6 d4 Qh4 Nc3 Bb4 Bd3 Nc6 Nf3'),
        ('fx-second-c6d5', 'Small c-pawn move, then d-pawn two squares', 'e4 e6 d4 c6 Nf3 d5 e5 c5 Bd3 Nc6 O-O'),
        ('fx-second-c6b5', 'Small c-pawn move, then b-pawn two squares', 'e4 e6 d4 c6 Nf3 b5 Nc3'),
        ('fx-second-qh4nf6', 'Queen comes out, then king\'s knight out', 'e4 e6 d4 Qh4 Nc3 Bb4 Bd3 Nf6 Nf3 Qg4 O-O'),
        ('fx-second-ne4', 'Vavra Defense', 'e4 e6 d4 Nf6 e5 Ne4 Bd3'),
        ('fx-second-c6d5f6', 'Small c-pawn move, then d-pawn two squares, then small f-pawn move', 'e4 e6 d4 c6 Nf3 d5 e5 f6 Nc3'),
        ('fx-second-qh4bxc3', 'Queen comes out, then bishop takes the knight with check', 'e4 e6 d4 Qh4 Nc3 Bb4 Bd3 Bxc3+ bxc3 Nf6 Nf3 Qg4 O-O')],
  why='Without Black\'s d-pawn in the middle there is nothing to trade. Two pawns side by side and the usual pieces.', outcome='A big center')

# ============================================================== notes
n('e4 e6 d4 d5 exd5', 'Take the pawn', 'You trade instead of pushing past. Black takes back, and the middle is open for the rest of the game: no locked pawns to play around.', ['key'], arrows=['e4d5g'])
n('e4 e6 d4 d5 exd5 exd5 c4', 'C-pawn two squares', 'It hits the one pawn Black has left in the middle. If Black takes, your bishop takes back and is developed. If not, your pieces come out behind it.', ['key'], arrows=['c4d5g'])
n('e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3', 'Knight out', 'A second piece on the d-pawn. Both knights first, then the bishop.', ['key'])
n('e4 e6 d4 d5 exd5 exd5 c4 dxc4 Bxc4', 'Bishop takes back', 'Developed in one move, and it looks straight at f7.', ['key'], arrows=['c4f7r'])
n('e4 e6 d4 d5 exd5 exd5 c4 c6 Nc3', 'Knight out', 'The same square whatever Black plays. It adds to the pressure on the d-pawn.')
n('e4 e6 d4 d5 exd5 Qxd5 Nc3', 'Knight out', 'It comes out with a hit on the queen, so Black has to move it again.', ['key'], arrows=['c3d5r'])
n('e4 e6 d4 d5 exd5 exd5 c4 Be6 cxd5', 'Take the pawn', 'The bishop came out to guard this pawn, so trade it. Whatever takes back stands in the open, and your knight comes out next.', ['key'])
n('e4 e6 d4 d5 exd5 exd5 c4 Nf6 Nc3 Be6 cxd5', 'Take the pawn', 'The same answer whenever the bishop comes out to guard the pawn: trade there.', ['key'])
n('e4 e6 d4 d5 exd5 exd5 c4 c6 Nc3 Be6 cxd5', 'Take the pawn', 'The same answer whenever the bishop comes out to guard the pawn: trade there.', ['key'])
n('e4 e6 d4 d5 exd5 exd5 c4 dxc4 Bxc4 Nc6 Nf3', 'King\'s knight first', 'The knight and the queen both look at your d-pawn. This knight guards it, and the other one comes out next.', ['key'])
n('e4 e6 d4 b6 Nc3 Bb7 Nf3 Bb4 Bd3 Nf6 Qe2', 'Queen guards the pawn', 'Two pieces hit your e-pawn and your knight is pinned. The queen holds the pawn.', ['key'])
n('e4 e6 d4 c5 Nf3', 'Knight out', 'Let Black trade the c-pawn for your d-pawn: the knight takes back in the middle and the game is open.', ['key'])
# the other side's moves that start a named line
n('e4 e6 d4 Nf6', 'Mediterranean Defense')
n('e4 e6 d4 d6', 'Small Center Defense')
n('e4 e6 d4 Nf6 e5 Ne4', 'Vavra Defense')
n('e4 e6 d4 c5 Nf3 Nc6', 'Franco-Sicilian Variation')
n('e4 e6 d4 c5 Nf3 a6', 'Drazic Variation')
n('e4 e6 d4 c5 Nf3 d5', 'Marshall Counterattack')
n('e4 e6 d4 c5 Nf3 cxd4 Nxd4 Bc5', 'Paulsen-Basman Defense')
n('e4 e6 d4 c5 Nf3 cxd4 Nxd4 Nc6', 'Taimanov Variation')
n('e4 e6 d4 c5 Nf3 cxd4 Nxd4 a6', 'Kan Variation')
