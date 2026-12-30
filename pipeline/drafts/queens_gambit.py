"""The Queen's Gambit for White (content/white/queensgambit.py): the setup's order, the moves fixed by hand, the
lessons and the notes. Run it to redraft the pack (python3 pipeline/drafts/queens_gambit.py); it overwrites the module,
so notes are edited here.

Your moves: the lines a coach gave are fixed move for move (COACH). Everywhere else the move is one a player can play
(pipeline/playable.py): the setup's next move where it costs next to nothing (d-pawn, c-pawn, queen's knight, e-pawn one
square, king's knight, bishop in front of the queen, castle, e-pawn again), castling as soon as it is a good move, a
piece coming out or a centre pawn before anything else while the king is in the middle, and otherwise the move players
make most among the good ones. Where several moves are as natural, the one whose usual answers go wrong most
(pipeline/tricky.py): a trap is only worth setting with a move a player would make anyway.

The first draft picked by the traps alone, and was sent back: its lines kept the king in the middle of closed positions
behind a pawn storm, which an engine scores at +2 and a club player loses. Its picks are kept where a player would make
them too (`FIRST`)."""
import sys, re, json, os, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths, chess, draft, tricky
import natural as NAT, playable as PL
ORDER = ['c4', 'Nc3', 'e3', 'Nf3', 'Bd3', 'O-O', 'e4']
OUT = os.environ.get('DRAFT_OUT')      # a folder for the walk's own account of itself (every pick and why), when given
def dump(name, obj):
    if OUT: json.dump(obj, open(pathlib.Path(OUT) / name, 'w'))
SL = 'd4 d5 c4 c6 Nc3 Nf6 e3'
BF = SL + ' Bf5 cxd5 cxd5 Qb3'
COACH = [
  BF + ' Qb6 Nxd5 Qxb3 Nxf6+ exf6 axb3 Bb4+ Bd2 Bxd2+ Kxd2 O-O Bd3 Be6 Bc4 Bf5 Ne2',
  BF + ' Qd7 Nf3 Nc6 Ne5 Nxe5 dxe5 Ne4 Bb5',
  BF + ' Qd7 Nf3 Nc6 Ne5 Qc7 Nxd5 Nxd5 Qxd5 e6 Qb5 Bb4+ Bd2 Bxd2+ Kxd2 O-O Nxc6 bxc6 Qc5 Rab8 b3 Rfd8 Bc4 e5 f4 exd4 Qxf5 dxe3+ Kxe3 Qb6+ Kf3',
  'd4 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3 Nc6 Qxc6+ Bd7 Qa6',
  SL + ' e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4 dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2 h6 Ne5 Qc7 Bf4 c5 Qd3 cxd4 Ng4 Rd8 Nxf6+ gxf6 Qh7+ Kf8 Bxh6+ Ke7 Bg6',
]
fixed = {'': 'd4'}
for p in ['d4 d5', 'd4 Nf6', 'd4 e6', 'd4 c6', 'd4 g6', 'd4 d6']: fixed[p] = 'c4'
for ln in COACH:
    t = ln.split()
    for k in range(0, len(t), 2): fixed[' '.join(t[:k])] = t[k]
# a check that repeats the position where another one mates (the engine sees the mate a few plies deeper than the draft looks)
fixed['d4 d5 c4 dxc4 e3 b5 a4 bxa4 Bxc4 Bd7 Qf3 Bc6 Qxf7+ Kd7'] = 'Qf5+'
# castling here leaves the e-pawn to the knight: the bishop guards it first, and castling is the next move
fixed['d4 d5 c4 e6 Nc3 dxc4 e4 Nc6 Nf3 Bb4 Bxc4 Bxc3+ bxc3 Nf6'] = 'Bd3'
# the Albin: the fianchetto is how the king gets castled here (the bishop has no other way out past Black's d-pawn)
fixed['d4 d5 c4 e5 dxe5 d4 Nf3 Nc6'] = 'g3'
# The Englund Gambit, move for move as a grandmaster's video lesson gives it (Remote Chess Academy, "Beat the Englund
# Gambit as White", youtu.be/YF1qv3UYIRQ: the player asked for these lines by name). The knight guards the pawn, the
# bishop guards it again, and when the queen has taken the b-pawn the knight comes out, never the bishop. Then the
# lesson's two defences: the bishop that pins (rook at the queen, knight into the middle, the rook to the middle file,
# the second knight at f7, and the two finishes) and the knight that raids (knight guards the c-pawn, and the rook
# hits the queen before anything is taken, twice). Kept as given, like the coach's lines.
EG = 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3'
EB = EG + ' Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8 Ng5'
EK = EG + ' Nb4 Nd4 c5 Rb1 Qa3 Ndb5 Qa5 a3'
VIDEO = [
  EB + ' Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+ Ke7 Nxa2',
  EB + ' Nxe5 Qc3 f6 Ne6+ dxe6 Qxc7+ Ke8 Nxf6+ Nxf6 Rd8#',
  EK + ' a6 axb4 cxb4 Ra1 Qb6 Nd5',        # the lesson ends on the rook move and asks for the win: the knight is the answer
  EK + ' Na6 Nd5',
  EK + ' Nc6 Nd5',
]
# beside the lesson's lines: what four players in ten do when the knight drops back with check (the bishop blocks, and it is mate)
MORE = [EB + ' Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+ Bd7 Qxd7#']
for ln in VIDEO + MORE:
    t = ln.split()
    for k in range(0, len(t), 2): fixed[' '.join(t[:k])] = t[k]
# the mistake the lesson starts from, shown as a mistake (never drilled): the bishop instead of the knight
ET = 'd4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4'
TRAPS = [ET + ' Bxb4 Nxb4', ET + ' Qd2 Bxc3 Qxc3 Qc1#']
# the Marshall with Black castled behind the pinning bishop: the e-pawn drives the knight off and the bishop goes in
# on h7, the oldest attack there is. Castling first is nearly as good by the numbers and teaches nothing
fixed['d4 d5 c4 Nf6 cxd5 Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O'] = 'e5'
PICKS = {}
TRICK = 3.0          # points of practical win chance by which another natural move has to beat the pick
OFTEN = 0.15         # a move this share of players make is a natural one
FIRST = {}           # what the first draft played from each position (pipeline/drafts/queens_gambit_first.json)
_first = pathlib.Path(__file__).with_name('queens_gambit_first.json')
if _first.exists(): FIRST = json.load(open(_first))
def system(b, path):
    legal = {b.san(m) for m in b.legal_moves}
    nxt = [s for s in ORDER if s in legal][:1]
    # a pawn down with something to take back: the setup waits (the bishop takes the c-pawn back before anything else)
    val = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
    bal = sum(val[x.piece_type] * (1 if x.color == chess.WHITE else -1) for x in b.piece_map().values())
    if bal < 0 and any(b.is_capture(m) for m in b.legal_moves): nxt = []
    s, why = PL.pick(b, path, setup=nxt)
    mid = PL.in_middle(b, b.turn); hs = NAT.human(b, path); top = dict(NAT.candidates(b, path)); w0 = max(NAT.wp(v) for v in top.values())
    def natural(x, often=OFTEN):
        """A good move that players make, and nothing odd for a king in the middle (there only a piece coming out or a centre pawn)."""
        if x not in legal: return False
        if x not in top: top[x] = draft.value(b, x, NAT.DEPTH)
        m = b.parse_san(x)
        return NAT.wp(top[x]) >= w0 - NAT.DELTA and hs.get(x, 0) >= often and not PL.odd(b, m, hs) and (not mid or PL.plain(b, m))
    def val(x):
        if x not in top: top[x] = draft.value(b, x, NAT.DEPTH)
        return NAT.wp(top[x])
    def threat(x, at=None):
        """A queen move that hits a pawn or a piece nobody guards (at: that square, when given), from a square where
        nothing can take her: a threat to answer, and a plan a player can name."""
        m = b.parse_san(x)
        if b.piece_type_at(m.from_square) != chess.QUEEN or b.is_capture(m): return False
        a = b.copy(stack=False); a.push(m)
        if a.attackers(not b.turn, m.to_square): return False
        for sq in a.attacks(m.to_square):
            t = a.piece_at(sq)
            if t and t.color != b.turn and t.piece_type != chess.KING and not a.attackers(not b.turn, sq) and (at is None or sq == at): return True
        return False
    free = why not in ('only', 'mate', 'take', 'back', 'castle')
    # The pack's own plan, and the coach's: Black's light bishop has left home, so the queen comes out at the b-pawn it
    # left behind. It is the setup's move there, on the setup's terms (next to nothing given up).
    home = b.piece_at(chess.C8)
    def wrecks():
        """The queen is what guards a knight a bishop is leaning on: with her gone, only the g-pawn could take back, and
        the pawns in front of the king's side would be doubled. Then the queen stays."""
        for sq in b.pieces(chess.KNIGHT, b.turn):
            hit = [a_ for a_ in b.attackers(not b.turn, sq) if b.piece_type_at(a_) == chess.BISHOP]
            if not hit or b.piece_at(chess.D1) != chess.Piece(chess.QUEEN, b.turn) or chess.D1 not in b.attackers(b.turn, sq): continue
            rest = [a_ for a_ in b.attackers(b.turn, sq) if a_ != chess.D1]
            if all(b.piece_type_at(a_) == chess.PAWN and chess.square_file(a_) == 6 for a_ in rest): return True
        return False
    if free and s != 'Qb3' and 'Qb3' in legal and not (home and home.piece_type == chess.BISHOP) and threat('Qb3', chess.B7) and val('Qb3') >= w0 - PL.SETUP and not wrecks():
        s, why = 'Qb3', 'plan'
    # The first draft's move is a sound one by the engine, and often the one that sets a trap. It stays where a player
    # can play it: a knight or a bishop coming out whatever its share (a trap is set with a move nobody expects), any
    # other plain move from one player in ten, a centre pawn fewer players push where the trap works (the usual
    # answers go wrong), and a queen move that makes a threat and is the better move. Not in place of castling, the
    # setup's move, a shot or an only move.
    old = FIRST.get(b.epd())
    if old and old != s and old in legal and why in ('human', 'back', 'toward', 'plain', 'calm'):
        m = b.parse_san(old); pt = b.piece_type_at(m.from_square); out = pt in (chess.KNIGHT, chess.BISHOP) and m.from_square in PL.HOME[b.turn]
        keep = natural(old, 0.0 if out else 0.10)
        if not keep and pt == chess.PAWN and natural(old, 0.0):
            keep = tricky.practical(b, path, old, 13) - tricky.practical(b, path, s, 13) >= TRICK
        if not keep and pt == chess.QUEEN and threat(old):
            keep = val(old) >= w0 - NAT.DELTA and val(old) >= val(s) + 1.0
        if keep: s, why = old, 'first'
    elif old and old != s and old in legal and why == 'castle':
        # ... and in place of castling only as a shot: a piece coming out or a centre pawn that the engine puts clearly
        # ahead of castling and that the usual answers lose to (the e-pawn that sets up the bishop's sacrifice on h7).
        # Castling is the next move either way
        m = b.parse_san(old)
        if PL.plain(b, m) and not PL.odd(b, m, hs) and val(old) >= val(s) + 3.0 and \
           tricky.practical(b, path, old, 13) - tricky.practical(b, path, s, 13) >= 2 * TRICK: s, why = old, 'first'
    if why == 'human' and not mid:
        # nothing says which move to play but the players' habit: of the moves they often make here that are good
        # moves, the one whose usual answers go wrong most
        cand = [x for x in list(top) if natural(x)]
        if s in cand and len(cand) > 1:
            pr = {x: tricky.practical(b, path, x, 13) for x in cand}; t = max(cand, key=lambda x: pr[x])
            if pr[t] - pr[s] >= TRICK: s, why = t, 'trick'
    PICKS[path] = (s, why, nxt)
    if len(PICKS) % 60 == 0: print(len(PICKS), path, '->', s, why, flush=True); draft.save(); NAT.save()
    return [s]
SKIP = ['london', 'lindian', 'lrare', 'english', 'engsym', 'engrare'] + ['qgslav', 'qgacc', 'qgdecl', 'qgside', 'qgind', 'qgrare']
W = draft.Walk('w', system, fixed, known=draft.known_from('white', skip_chapters=SKIP), tol=140,     # playable.py keeps its own limits
              
               thr=lambda n, r: 0.012 if n <= 2 else 0.03 if n <= 4 else 0.05 if n <= 8 else 0.075, min_reach=0.0008,
               depth=lambda r: 18 if r >= 0.02 else 16 if r >= 0.0015 else 14, follow=True)
# the coach's lines first, then the lines club players seldom play but a book has to hold (a gambit, a named defense),
# then everything from move one by the odds
RARE = ['d4 d5 c4 e5', 'd4 d5 c4 Nc6', 'd4 d5 c4 Bf5', 'd4 d5 c4 c5', 'd4 Nf6 c4 c5 d5 b5', 'd4 Nf6 c4 g6 Nc3 d5', 'd4 Nc6']
# The Englund in full: at every point of the lesson's lines, each reply one player in sixteen makes gets a line of its
# own, as if one game in fifty reached that point (by the real odds the gambit is too rare for any of them to count).
# Deepest first, so a walk from higher up stops where a lower one has been.
E_THR = 0.06; E_REACH = 0.02
EROOTS = []
for ln, back in zip(VIDEO, (4, 4, 2, 2, 2)):          # not the last capture of a line that ends by force
    t = ln.split()
    for k in range(len(t) - back, 6, -2):
        q = ' '.join(t[:k])
        if q not in EROOTS: EROOTS.append(q)
EROOTS.sort(key=lambda q: -len(q.split()))
_rep = W.replies
def _replies(path, reach, n):
    if path in EROOTS: return [(s_, p_) for s_, p_ in draft.X.human(path) if p_ >= E_THR and reach * p_ >= W.min_reach]
    return _rep(path, reach, n)
W.replies = _replies
leaves = W.run([(' '.join(ln.split()[:-1]), None) for ln in COACH + VIDEO + MORE] + [(q, E_REACH) for q in EROOTS] +
               [(r, max(W.reach_of(r), 0.012)) for r in RARE] + [('d4', 1.0)])
_ps = [x['path'] for x in leaves]                      # a line that only leads to another's start is no line of its own
leaves = [x for x in leaves if not any(q != x['path'] and (q + ' ').startswith(x['path'] + ' ') for q in _ps)]
leaves += [dict(path=t, reach=W.reach_of(ET) * 0.3, v=0) for t in TRAPS]
NAT.save(); dump('walk.json', dict(leaves=leaves, picks=PICKS, why=W.why, flags=W.flags))
print(len(leaves), 'leaves;', len(PICKS), 'positions weighed')
if '--walk' in sys.argv: draft.done(); sys.exit(0)

QA = 'd4 d5 c4 dxc4 e3'; QD = 'd4 d5 c4 e6 Nc3'; MD = 'd4 d5 c4 Nf6 cxd5'; KI = 'd4 Nf6 c4 g6 Nc3'
LESSONS = [
  # ---- the Slav
  dict(id='gs-qb6', part='gs-bf5', root=BF + ' Qb6', main=COACH[0], title='Slav Defense: queen meets queen', sub='Take the d-pawn, trade queens, take the knight with check', pri='core',
       why='Black\'s bishop left the b-pawn behind, and your queen hits it and the d-pawn at once. When Black\'s queen comes out to guard, the knight takes the d-pawn anyway.', outcome='A pawn up with the queens off'),
  dict(id='gs-qd7', part='gs-bf5', root=BF + ' Qd7', main=COACH[1], title='Slav Defense: the queen guards from behind', sub='King\'s knight out, then into the middle', pri='core',
       why='The queen guards both pawns from one square. Your king\'s knight comes out and jumps in at her, and if Black trades it off the bishop pins the queen to her king.', outcome='The queen is won'),
  dict(id='gs-qc7', part='gs-bf5', root=BF + ' Qd7 Nf3 Nc6 Ne5 Qc7', main=COACH[2], title='Slav Defense: the queen steps aside', sub='The knight takes the d-pawn; your king walks out and is safe', pri='core',
       why='Black keeps the knights on. Then the d-pawn has one guard too few, and you take it. The line runs long, and your king ends up in front of its pawns with a piece more.', outcome='A piece up'),
  dict(id='gs-b6', part='gs-bf5', root=BF, main=BF + ' b6', title='Slav Defense: the b-pawn guards itself', sub='Bishop check first, then the d-pawn falls', pri='common',
       why='The b-pawn steps up, or the queen guards from the side. A bishop check pulls a guard away from the d-pawn.', outcome='A pawn up'),
  dict(id='gs-nxd5', part='gs-bf5', root=SL + ' Bf5 cxd5 Nxd5', title='Slav Defense: the knight takes back', sub='King\'s knight out, then the queen at the b-pawn', pri='common',
       why='One in four takes back with the knight to keep the pawns tidy. The queen still comes out at the b-pawn the bishop left.', outcome='Better for you'),
  dict(id='gs-bg4', part='gs-bf5', root=SL + ' Bg4', title='Slav Defense: the bishop goes the other way', sub='The queen comes out at once', pri='common',
       why='The bishop comes at your queen\'s diagonal instead. It left the b-pawn all the same, and the queen goes straight at it.', outcome='A pawn up, often two'),
  dict(id='gs-bf53', part='gs-bf5', root='d4 d5 c4 c6 Nc3 Bf5', title='Slav Defense: the bishop a move early', sub='The queen comes out before the e-pawn moves', pri='common',
       why='The bishop comes out before the knight. The same queen move works a move sooner.', outcome='A pawn up'),
  dict(id='gs-semi', part='gs-semi', root=SL + ' e6', main=COACH[4], title='Semi-Slav Defense: the setup, then the e-pawn', sub='Knight, bishop, castle, then the e-pawn again: the attack plays itself', pri='core',
       why='Black builds a wall of pawns and keeps the bishop inside it. Your whole setup comes out, and then the e-pawn goes forward a second time and opens the game for your bishops.', outcome='An attack on the king'),
  dict(id='gs-4th', part='gs-semi', root=SL, title='Slav Defense: the fianchetto', sub='The setup, move for move', pri='rare',
       why='Black fianchettoes behind the c-pawn. Nothing changes for you.', outcome='A little better for you'),
  dict(id='gs-dxc4', part='gs-side', root='d4 d5 c4 c6 Nc3 dxc4', title='Slav Defense: Black takes the c-pawn', sub='E-pawn one square, and the a-pawn when the b-pawn guards', pri='common',
       why='Black takes and means to hold on with the b-pawn. The e-pawn opens your bishop\'s way to it, and the a-pawn breaks the guard.', outcome='The pawn back, and more'),
  dict(id='gs-rest', part='gs-side', roots=['d4 d5 c4 c6', 'd4 c6'], main='d4 c6 c4 d5 Nc3', title='Slav Defense: other move orders', sub='The c-pawn on move one; the e-pawn behind it', pri='common',
       why='The same Slav by another road. Your first three moves don\'t change.', outcome='Back in the lines you know'),
  # ---- the Queen's Gambit Accepted
  dict(id='ga-b5', part='ga-hold', root=QA + ' b5 a4 c6', main=COACH[3], title='Queen\'s Gambit Accepted: the queen trick', sub='A-pawn at the b-pawn, trade, then the queen on the long diagonal', pri='core',
       why='One in three who take the pawn try to keep it with the b-pawn. Two pawn moves open the long diagonal, and your queen lands on it with the rook in her sights.', outcome='A piece up'),
  dict(id='ga-b5x', part='ga-hold', root=QA + ' b5', title='Queen\'s Gambit Accepted: other ways to hold the pawn', sub='The a-pawn first, every time', pri='common',
       why='The bishop or the a-pawn backs the b-pawn up instead. The a-pawn still breaks the chain, and the pawn comes back with interest.', outcome='The pawn back, and more'),
  dict(id='ga-be6', part='ga-hold', root=QA + ' Be6', title='Queen\'s Gambit Accepted: the bishop guards the pawn', sub='Knight out, then a center pawn goes at the bishop', pri='common',
       why='The bishop guards the pawn from in front of its own e-pawn. It is in the way there, and your center pawns go at it: the d-pawn forks it with a knight that comes out to the usual square.', outcome='A big center, or a piece'),
  dict(id='ga-nf6', part='ga-back', root=QA + ' Nf6', main=QA + ' Nf6 Bxc4 e6 Nc3 Bb4 Nf3 Bxc3+ bxc3 O-O O-O', title='Queen\'s Gambit Accepted: the knight comes out', sub='Bishop takes the pawn back; then the setup', pri='core',
       why='Four in ten give the pawn back and develop. The bishop takes it, and your setup comes out a move ahead of Black\'s.', outcome='A free game for your pieces'),
  dict(id='ga-e6', part='ga-back', root=QA + ' e6', title='Queen\'s Gambit Accepted: the e-pawn one square', sub='Knight out, bishop takes back', pri='common',
       why='Black lets the bishop out before anything else. The king\'s knight comes out first here, so a bishop check can be blocked.', outcome='Equal, with more room'),
  dict(id='ga-e5', part='ga-back', root=QA + ' e5', title='Queen\'s Gambit Accepted: the e-pawn strikes back', sub='Bishop takes the c-pawn; if Black grabs, the bishop takes f7', pri='common',
       why='Black hits your d-pawn at once. Take the c-pawn back and let Black take: one pawn too many, and the bishop takes on f7 with the queen behind it.', outcome='Winning if Black grabs'),
  dict(id='ga-nc6', part='ga-back', root=QA + ' Nc6', title='Queen\'s Gambit Accepted: the queen\'s knight', sub='Knight out; the d-pawn pushes when a piece stands in front of it', pri='common',
       why='The knight eyes your d-pawn. Whenever a piece lands in front of that pawn, it goes forward and hits it.', outcome='Better for you'),
  dict(id='ga-bf5', part='ga-back', root=QA + ' Bf5', title='Queen\'s Gambit Accepted: the bishop comes out', sub='Bishop takes the pawn back, then the queen at the b-pawn', pri='rare',
       why='The bishop comes out and leaves the b-pawn behind, as in the Slav. Take the c-pawn back first, and then the queen comes out at the pawn the bishop left.', outcome='A lead in development'),
  # ---- the Queen's Gambit Declined
  dict(id='gd-main', part='gd-main', root=QD + ' Nf6', main=QD + ' Nf6 e3 Be7 Nf3 O-O Bd3 c5', title='Queen\'s Gambit Declined: the setup', sub='E-pawn, knight, bishop, castle: the same order as against the Slav', pri='core',
       why='The most common answer of all: Black holds the d-pawn with the e-pawn. Your setup comes out in its usual order.', outcome='A small edge and an easy game'),
  dict(id='gd-pin', part='gd-main', root=QD + ' Nf6 e3 Bb4', main=QD + ' Nf6 e3 Bb4 Nf3 O-O Bd3', title='Queen\'s Gambit Declined: the bishop pins your knight', sub='The setup goes on around the pin, and you castle', pri='core',
       why='One in three brings the bishop out to your knight. Carry on: king\'s knight, bishop, castle. If Black\'s knight jumps into the middle first, your bishop steps up beside the pinned knight.', outcome='Your setup in full, and the bishop pair if Black trades'),
  dict(id='gd-bb4', part='gd-main', root=QD + ' Bb4', title='Queen\'s Gambit Declined: the bishop first', sub='E-pawn one square; if it takes, the bishop gets a long diagonal', pri='common',
       why='The bishop comes out before the knight. If it takes your knight, your dark bishop gets the diagonal Black\'s king wants to castle across.', outcome='The bishop pair'),
  dict(id='gd-c5', part='gd-side', root=QD + ' c5', title='Tarrasch Defense: take the d-pawn', sub='Trade in the middle, then play at the pawn left alone', pri='common',
       why='Black hits back with the c-pawn. Take the d-pawn: Black is left with a pawn that has no neighbour, and it often falls.', outcome='A pawn up or a target'),
  dict(id='gd-c6', part='gd-side', root=QD + ' c6', title='Semi-Slav Defense: the e-pawn gambit', sub='The e-pawn two squares at once', pri='common',
       why='Black builds the triangle of pawns before the knight is out. That gives you time for the e-pawn to go two squares: a pawn for open lines if Black takes, a huge center if not.', outcome='An attack, or the center'),
  dict(id='gd-dxc4', part='gd-side', root=QD + ' dxc4', title='Queen\'s Gambit Declined: Black takes late', sub='The e-pawn two squares, then the bishop takes back', pri='rare',
       why='Black takes the c-pawn after all. With the knight already out, your e-pawn goes two squares at once.', outcome='A big center'),
  dict(id='gd-e6', part='gd-e6', roots=['d4 e6', 'd4 d5 c4 e6'], main='d4 e6 c4 d5 Nc3', title='The e-pawn on move one', sub='C-pawn, knight: back to the Queen\'s Gambit', pri='core',
       why='One in seven starts with the e-pawn and shows the d-pawn a move later. Your first three moves are the same.', outcome='Back in the lines you know'),
  dict(id='gd-e6c5', part='gd-e6', root='d4 e6 c4 c5', title='Franco-Benoni: push past', sub='The d-pawn goes forward; knight and e-pawn follow', pri='common',
       why='Black hits your d-pawn from the side. Push past: you get the room, and the knight and the e-pawn back the pawn up.', outcome='More room'),
  # ---- gambits and odd second moves
  dict(id='gx-nf6', part='gx-marshall', root=MD + ' Nxd5', main=MD + ' Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5', title='Marshall Defense: take, then the big center', sub='Take the d-pawn, knight out, e-pawn two squares at the knight', pri='core',
       why='One in six club players guards the d-pawn with the knight. Take it: whichever piece takes back gets chased, and your pawns take the whole middle.', outcome='A big center, often an attack'),
  dict(id='gx-bish', part='gx-marshall', roots=[MD + ' Nxd5 Nf3 Bf5', MD + ' Nxd5 Nf3 Bg4'], main=MD + ' Nxd5 Nf3 Bf5 Nbd2 e6 e4', title='Marshall Defense: the bishop comes out', sub='Knight to cover the check, then the e-pawn forks', pri='common',
       why='Black brings the bishop out before your e-pawn moves. One quiet knight move, and the e-pawn hits knight and bishop together.', outcome='A piece up'),
  dict(id='gx-qxd5', part='gx-marshall', root=MD + ' Qxd5', title='Marshall Defense: the queen takes back', sub='Knight out at the queen, then the e-pawn', pri='common',
       why='The queen takes back and your knight hits her at once. Wherever she goes, you gain another move on her.', outcome='A lead in development'),
  dict(id='gx-e5', part='gx-gambit', root='d4 d5 c4 e5', main='d4 d5 c4 e5 dxe5 d4 Nf3 Nc6 g3 Bg4', title='Albin Countergambit', sub='Take the pawn, king\'s knight out, then the fianchetto and castle', pri='common',
       why='Black gives a pawn to plant one in your half. Take it and bring the king\'s knight out first: the e-pawn one square on move four walks into a famous trap. The bishop then comes out on the long diagonal, and the king castles behind it.', outcome='A sound extra pawn'),
  dict(id='gx-nc6', part='gx-gambit', root='d4 d5 c4 Nc6', title='Chigorin Defense', sub='Queen\'s knight out; if Black takes, the d-pawn goes at the knight', pri='common',
       why='Black develops a knight in front of the c-pawn. Your setup carries on, and if the c-pawn is taken your center pawns chase the knight across the board.', outcome='A big center'),
  dict(id='gx-bf5', part='gx-gambit', root='d4 d5 c4 Bf5', title='Baltic Defense', sub='Take the d-pawn; the knight hits the queen', pri='rare',
       why='The bishop comes out on move two. Take the d-pawn: the queen has to take back, and your knight gains a move on her.', outcome='A lead in development'),
  dict(id='gx-c5', part='gx-gambit', root='d4 d5 c4 c5', title='Austrian Defense', sub='Take the d-pawn, knight out at the queen', pri='rare',
       why='Black copies you. Take first: the queen comes out and gets chased.', outcome='A lead in development'),
  # ---- the Indian defenses
  dict(id='gi-kid', part='gi-fian', root='d4 Nf6 c4 g6', main=KI + ' Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O e5', title='King\'s Indian Defense', sub='E-pawn two squares, knight, bishop, castle', pri='core',
       why='Black lets you have the middle and fianchettoes. Take it all: three pawns abreast, the knights behind them, the bishop one square, and castle before anything else.', outcome='More room, and a safe king'),
  dict(id='gi-gru', part='gi-fian', root=KI + ' d5', main=KI + ' d5 Nf3 Bg7 Bg5', title='Grünfeld Defense', sub='King\'s knight, then the bishop at the knight that holds the d-pawn', pri='common',
       why='Black fianchettoes and hits the middle at once. Knight out, and your bishop comes out at the knight that holds the d-pawn.', outcome='Pressure on the d-pawn'),
  dict(id='gi-nimzo', part='gi-e6', root='d4 Nf6 c4 e6 Nc3 Bb4', title='Nimzo-Indian Defense', sub='E-pawn one square; the setup goes on around the pin', pri='core',
       why='The bishop pins your knight before the d-pawn shows itself. The e-pawn goes one square as always, and the setup carries on.', outcome='The bishop pair'),
  dict(id='gi-e6', part='gi-e6', root='d4 Nf6 c4 e6', main='d4 Nf6 c4 e6 Nc3 d5 e3', title='Indian Defense: back to the Queen\'s Gambit', sub='Knight out; most games join the lines you know', pri='core',
       why='Knight, then the e-pawn: Black can still go three ways. Your knight comes out, and the d-pawn usually follows.', outcome='Back in the lines you know'),
  dict(id='gi-c5', part='gi-c5', root='d4 Nf6 c4 c5', main='d4 Nf6 c4 c5 d5 b5 cxb5 a6', title='Benoni Defense and the Benko Gambit', sub='Push past; take the b-pawn when it is offered', pri='common',
       why='Black hits the d-pawn from the side. Push past it. If the b-pawn is then offered, take it.', outcome='More room, or an extra pawn'),
  dict(id='gi-e5', part='gi-c5', root='d4 Nf6 c4 e5', title='Budapest Gambit', sub='Take the pawn, then both knights out', pri='common',
       why='Black gives the e-pawn to get the knight to your side of the board. Take it and bring your knights out: Black spends three moves winning the pawn back, and your pieces are out first.', outcome='An easy game with more room'),
  dict(id='gi-rest', part='gi-c5', root='d4 Nf6', main='d4 Nf6 c4 d5 cxd5', title='Indian Defense: other second moves', sub='The d-pawn two squares, or one', pri='common',
       why='The d-pawn two squares is the Marshall Defense by another road; one square leads to the King\'s Indian setups.', outcome='Back in the lines you know'),
  # ---- other first moves
  dict(id='gr-g6', part='gr-setup', root='d4 g6', title='Modern Defense', sub='C-pawn, knight, e-pawn: the middle is yours', pri='common',
       why='Black fianchettoes first. Take the middle with three pawns.', outcome='More room'),
  dict(id='gr-d6', part='gr-setup', root='d4 d6', title='Old Indian setups', sub='C-pawn and knight; the e-pawn two squares when you can', pri='common',
       why='The small d-pawn move keeps every plan open. Yours stays the same.', outcome='More room'),
  dict(id='gr-c5', part='gr-setup', root='d4 c5', title='Old Benoni Defense', sub='Push past, back the pawn up, and castle early', pri='common',
       why='Black hits the d-pawn on move one. Push past and back the pawn up. The middle is closed, so nothing hurries: the pieces come out and the king castles before any pawn goes forward on the wings.', outcome='More room, and a safe king'),
  dict(id='gr-b6', part='gr-setup', root='d4 b6', title='Owen Defense', sub='E-pawn two squares, bishop in front of the queen', pri='rare',
       why='Black aims a bishop at your e-pawn\'s square. Take the middle with both pawns and guard the e-pawn with the bishop.', outcome='A big center'),
  dict(id='gr-e5', part='gr-gambit', root='d4 e5', main=VIDEO[0], title='Englund Gambit', sub='Guard the pawn twice; when the queen grabs, the knight comes out, never the bishop', pri='common',
       why='A pawn for a trap: the queen checks, takes your b-pawn and hits the rook. The bishop that hits her back walks into a pin. The knight guards the rook instead, and then your rook and both knights go after her and the king.', outcome='The queen is won'),
  dict(id='gr-e5m', part='gr-gambit', root=EB + ' Nxe5', main=VIDEO[1], title='Englund Gambit: the knight takes your pawn', sub='Queen at the knight, then two knight sacrifices open the rook\'s file', pri='common',
       why='Black wins the pawn back and guards f7 with one move. The knight is tied to that job, so the queen hits it, and when a pawn comes to help, two knight checks clear the file to the king.', outcome='Mate on the back row'),
  dict(id='gr-e5n', part='gr-gambit', root=EG + ' Nb4', main=VIDEO[2], title='Englund Gambit: the knight raid', sub='Knight guards the c-pawn; the rook hits the queen before you take anything', pri='common',
       why='Black\'s knight jumps in beside the queen and threatens a check that wins your rook. Guard the pawn, then use the same in-between rook move twice: each time it sends the queen away first.', outcome='A piece up'),
  dict(id='gr-f5', part='gr-gambit', root='d4 f5', title='Dutch Defense: the bishop comes out', sub='The bishop goes at the knight\'s square; two mates wait on the diagonal', pri='common',
       why='The f-pawn opens the diagonal to Black\'s king. Your bishop comes out at once, and the two most natural ways to chase it lose to a queen check.', outcome='Often a mate in nine moves'),
  dict(id='gr-nc6', part='gr-gambit', root='d4 Nc6', title='Mikenas Defense', sub='Push the d-pawn at the knight', pri='rare',
       why='The knight comes out in front of the c-pawn. Push at it, and your pawns keep chasing.', outcome='More room'),
]
text, table = draft.emit(leaves, LESSONS, 'w')
# A side line keeps its id while its moves stay the same (queens_gambit_ids.json: the moves of every side line the pack
# has had, with its id). A player's progress is kept under that id, so a new line beside it must not push it to another.
_idf = pathlib.Path(__file__).with_name('queens_gambit_ids.json'); IDS = json.load(open(_idf)) if _idf.exists() else {}
_mains = {L_['id'] for L_ in LESSONS}; _now = {lid: path for lid, _, path, _ in table}
_ren = {lid: IDS[path] for lid, path in _now.items() if lid not in _mains and path in IDS and IDS[path] != lid and IDS[path] not in _mains}
if _ren:
    _taken = set(_now) | set(IDS.values())
    for lid in list(_now):                               # a line that holds an id another line gets back takes a new one
        if lid in _ren.values() and lid not in _ren:
            base_ = re.sub(r'v\d+$', '', lid); n_ = 2
            while f'{base_}v{n_}' in _taken: n_ += 1
            _ren[lid] = f'{base_}v{n_}'; _taken.add(_ren[lid])
    for a_ in _ren: text = text.replace("('" + a_ + "', ", "('\0" + _ren[a_] + "', ")
    text = text.replace('\0', '')
    table = [(_ren.get(lid, lid), title, path, reach) for lid, title, path, reach in table]
    print('ids kept:', _ren)
assert len({t[0] for t in table}) == len(table), 'two lines with one id'
IDS.update({path: lid for lid, _, path, _ in table if lid not in _mains})
json.dump(dict(sorted(IDS.items())), open(_idf, 'w'), indent=0)
for lid, title, path, reach in table: print(f"{reach*100:5.2f} {lid:28s} {title:60s} {' '.join(path.split()[:14])}")
print(len(leaves), 'leaves')
dump('table.json', table)
if '--table' in sys.argv: draft.done(); sys.exit(0)

PARTS = [
  dict(id='gs-bf5', ch='qgslav', title='The bishop comes out', kicker='Slav Defense',
       blurb='Black\'s light bishop leaves home and leaves the b-pawn behind. Trade the c-pawn for the d-pawn and bring the queen out: she hits two pawns at once.'),
  dict(id='gs-semi', ch='qgslav', title='The wall of pawns', kicker='Semi-Slav Defense',
       blurb='The bishop stays inside the pawns. Your setup comes out in full, and the e-pawn\'s second step opens the game for your bishops.'),
  dict(id='gs-side', ch='qgslav', title='Other Slav lines', kicker='Black takes the c-pawn; other move orders',
       blurb='The c-pawn taken and held with the b-pawn, and the roads that lead back to the lines above.'),
  dict(id='ga-hold', ch='qgacc', title='Black holds on to the pawn', kicker='Queen\'s Gambit Accepted',
       blurb='The a-pawn breaks the guard, and the queen finds the long diagonal with a rook at the end of it.'),
  dict(id='ga-back', ch='qgacc', title='Black gives the pawn back', kicker='Queen\'s Gambit Accepted',
       blurb='The bishop takes it, and your setup is a move ahead of Black\'s.'),
  dict(id='gd-main', ch='qgdecl', title='The classical defense', kicker='Queen\'s Gambit Declined',
       blurb='Black holds the d-pawn with the e-pawn. The setup in its usual order, with the bishop pin to know.'),
  dict(id='gd-side', ch='qgdecl', title='Black hits back', kicker='Tarrasch Defense, the triangle, the late capture',
       blurb='The c-pawn two squares, the c-pawn one square, or the pawn taken after all.'),
  dict(id='gd-e6', ch='qgdecl', title='The e-pawn on move one', kicker='Horwitz Defense, Franco-Benoni',
       blurb='The same first three moves, and a push past when Black\'s c-pawn hits your d-pawn.'),
  dict(id='gx-marshall', ch='qgside', title='The knight guards the d-pawn', kicker='Marshall Defense',
       blurb='A natural move that club players love and theory doesn\'t. Take the d-pawn and chase whatever takes back.'),
  dict(id='gx-gambit', ch='qgside', title='Gambits and odd second moves', kicker='Albin, Chigorin, Baltic, Austrian',
       blurb='A pawn offered, a knight in front of the c-pawn, a bishop out at once, a copied c-pawn.'),
  dict(id='gi-fian', ch='qgind', title='The fianchetto', kicker='King\'s Indian Defense, Grünfeld Defense',
       blurb='Black gives you the middle and aims a bishop at it. Take it all.'),
  dict(id='gi-e6', ch='qgind', title='The e-pawn one square', kicker='Nimzo-Indian Defense',
       blurb='The bishop pins your knight, or the d-pawn comes and you are back in the Queen\'s Gambit.'),
  dict(id='gi-c5', ch='qgind', title='Black strikes from the side', kicker='Benoni, Benko Gambit, Budapest Gambit',
       blurb='The c-pawn or the e-pawn at your d-pawn on move two.'),
  dict(id='gr-setup', ch='qgrare', title='Quiet first moves', kicker='Modern, Old Indian, Old Benoni, Owen',
       blurb='Black waits. The middle is yours for the taking.'),
  dict(id='gr-gambit', ch='qgrare', title='Sharp first moves', kicker='Englund Gambit, Dutch Defense, Mikenas',
       blurb='A pawn for a trap, a pawn in front of the king, a knight to chase.'),
]
QG = 'd4 d5 c4'; SM = SL + ' e6 Nf3 Nbd7 Bd3 Bd6 O-O O-O e4'
C0, C1, C2, C3, C4 = COACH
def pre(line, upto): t = line.split(); return ' '.join(t[:t.index(upto) + 1]) if isinstance(upto, str) else ' '.join(t[:upto])
NOTES = {
  # ---- the setup, in its order
  QG: ('C-pawn two squares', 'The Queen\'s Gambit. The c-pawn offers itself to pull Black\'s d-pawn out of the middle. If Black takes it, you get it back.', ['key'], dict(arrows=['c4d5g'])),
  QG + ' c6': ('Slav Defense', 'Black backs the d-pawn up with the c-pawn and keeps the light bishop free to come out.'),
  QG + ' c6 Nc3': ('Queen\'s knight out', 'The setup\'s third move, against almost everything. A second piece on the d-pawn.', ['key']),
  SL: ('E-pawn one square', 'It guards the c-pawn with the bishop behind it. Your dark bishop waits at home: the e-pawn moves again later and lets it out.', ['key']),
  SL + ' e6 Nf3': ('King\'s knight out', 'Knights before bishops. This one watches the square in front of Black\'s e-pawn.', ['key']),
  SL + ' e6 Nf3 Nbd7 Bd3': ('Bishop in front of the queen', 'It looks down the diagonal at the pawn in front of where Black castles.', ['key'], dict(arrows=['d3h7g'])),
  SL + ' e6 Nf3 Nbd7 Bd3 Bd6 O-O': ('Castle', 'King safe, rook toward the middle. One move of the setup is left.', ['key']),
  SM: ('E-pawn again', 'The setup\'s last move. The e-pawn takes its second step, the middle opens and your dark bishop can come out at last.', ['key'], dict(arrows=['c1g5g'])),
  # ---- the Semi-Slav attack
  SM + ' dxe4 Nxe4': ('Knight takes back', 'Every recapture brings a piece forward.'),
  SM + ' dxe4 Nxe4 Nxe4 Bxe4': ('Bishop takes back', 'It stands in the middle and still looks at the h-pawn.', None, dict(arrows=['e4h7g'])),
  SM + ' dxe4 Nxe4 Nxe4 Bxe4 Nf6 Bc2': ('Bishop steps back', 'Out of the knight\'s reach and still on the diagonal to the king. The queen will come in front of it.', ['key'], dict(arrows=['c2h7g'])),
  pre(C4, 'Ne5'): ('Knight into the middle', 'It takes the square in front of Black\'s e-pawn and points at the king\'s side.', ['key']),
  pre(C4, 'Bf4'): ('Bishop out', 'A second guard for the knight, and your last minor piece is out.'),
  pre(C4, 'Qd3'): ('Queen in front of the bishop', 'Queen and bishop line up on the diagonal to the king. Black\'s knight is all that stops the queen from landing beside it.', ['key'], dict(arrows=['d3h7r'], circles=['f6r'])),
  pre(C4, 'Ng4'): ('Knight goes at the guard', 'It hits the knight that holds the mate off. If that knight takes yours, the queen gives mate next to the king.', ['key'], dict(arrows=['g4f6r', 'd3h7r'])),
  pre(C4, 'Nxf6+'): ('Take the guard with check', 'The pawn has to take back, and the king\'s cover is torn open.', ['key']),
  pre(C4, 'Qh7+'): ('Queen comes in', 'The king has one square.'),
  pre(C4, 'Bxh6+'): ('Bishop takes with check', 'The dark bishop joins in, and the king is driven into the middle.', ['key']),
  C4: ('Bishop hits f7', 'Queen and bishop both hit f7, and only the king guards it.', ['key'], dict(arrows=['g6f7r', 'h7f7r'], circles=['f7r'])),
  # ---- the Slav with the bishop out
  SL + ' Bf5': ('Bishop comes out', 'Black\'s light bishop gets outside the pawns before the e-pawn shuts it in. It no longer guards the b-pawn.'),
  SL + ' Bf5 cxd5': ('Take the d-pawn', 'The bishop has left the queenside. Trade pawns first, and your queen will have two targets.', ['key']),
  BF: ('Queen hits two pawns', 'The b-pawn the bishop used to guard, and the d-pawn. One move, two threats.', ['key'], dict(arrows=['b3b7r', 'b3d5r'], circles=['b7r', 'd5r'])),
  BF + ' Qb6': ('Queen meets queen', 'Black guards the b-pawn and offers a trade. The d-pawn is left with one guard.'),
  BF + ' Qb6 Nxd5': ('Knight takes the d-pawn', 'A pawn for nothing. If the knight takes back, your queen takes it. If the queens come off first, your knight takes Black\'s knight with check before you take back.', ['key']),
  pre(C0, 'Nxf6+'): ('Knight takes with check first', 'Don\'t take the queen yet. The check comes first, and the queen is still there to be taken next move.', ['key']),
  pre(C0, 'axb3'): ('Take the queen', 'A pawn up. Your rook looks down its file at Black\'s a-pawn, and Black\'s f-pawns are doubled.'),
  pre(C0, 'Bd2'): ('Block with the bishop', 'Offer the trade. Every piece that comes off makes the extra pawn count for more.'),
  pre(C0, 'Kxd2'): ('King takes back', 'With the queens gone the king is safe in the middle, and it is already where it wants to be for the ending.'),
  pre(C0, 'Bd3'): ('Bishop offers a trade', 'Black\'s bishop is the better of the two. Offer to trade it.'),
  pre(C0, 'Bc4'): ('Bishop offers again', 'The same offer on the other diagonal.'),
  C0: ('Knight out', 'It heads for the square your first knight left, to hold the middle.', None, dict(arrows=['e2c3g'])),
  BF + ' Qd7': ('Queen guards both', 'One square guards the b-pawn and the d-pawn.'),
  BF + ' Qd7 Nf3': ('King\'s knight out', 'The setup\'s next move, and the knight is headed for the middle.', ['key']),
  pre(C1, 'Ne5'): ('Knight jumps at the queen', 'It hits the queen and the knight beside her.', ['key'], dict(arrows=['e5d7r', 'e5c6r'])),
  pre(C1, 'dxe5'): ('Pawn takes back', 'It hits the knight, and your light bishop has a clear road out.'),
  C1: ('Bishop pins the queen', 'The queen is pinned to her king. Whatever she does, you win her for the bishop.', ['key'], dict(arrows=['b5e8r'], circles=['d7r'])),
  pre(C2, 'Qc7'): ('Queen steps aside', 'She leaves the knight\'s reach, and leaves the d-pawn with one guard.'),
  pre(C2, 'Nxd5'): ('Take the d-pawn', 'Two of your pieces hit the pawn and only the knight guards it.', ['key']),
  pre(C2, 'Qxd5'): ('Queen takes back', 'A pawn up.'),
  pre(C2, 'Qb5'): ('Queen pins the knight', 'She steps off the e-pawn\'s line and pins the knight to the king. Two pieces hit it now.', ['key'], dict(arrows=['b5e8r'], circles=['c6r'])),
  pre(C2, 'Bd2'): ('Block with the bishop', 'Trades are welcome: you are a pawn up.'),
  pre(C2, 'Kxd2'): ('King takes back', 'The king stays in the middle. Your pieces are all aimed at the pinned knight.'),
  pre(C2, 'Nxc6'): ('Take the knight', 'Black takes back with the pawn, and that pawn is stuck on your queen\'s file.'),
  pre(C2, 'Qc5'): ('Queen in front of the pawn', 'While she stands there the c-pawn can\'t move, and it is the next target.', ['key']),
  pre(C2, 'b3'): ('Small b-pawn move', 'The rook was hitting it. Now a pawn guards it.'),
  pre(C2, 'Bc4'): ('Bishop out', 'The last minor piece comes out and your rooks are joined.'),
  pre(C2, 'f4'): ('F-pawn hits the e-pawn', 'If that pawn takes in the middle, the rank opens and your queen takes the bishop at the other end of it.', ['key'], dict(arrows=['c5f5r'])),
  pre(C2, 'Qxf5'): ('Queen takes the bishop', 'A piece up. Black has a few checks and nothing more.', ['key']),
  pre(C2, 'Kxe3'): ('King takes the pawn', 'One more check is coming.'),
  C2: ('King steps aside', 'Out of the checks, and a piece up.'),
  # ---- the Queen's Gambit Accepted
  QA: ('E-pawn one square', 'It opens the bishop\'s road to the pawn Black took. You get it back.', ['key'], dict(arrows=['f1c4g'])),
  QA + ' b5': ('B-pawn guards the pawn', 'Black tries to keep it. One in three club players does.'),
  QA + ' b5 a4': ('A-pawn hits the guard', 'It hits the pawn that guards the pawn.', ['key'], dict(arrows=['a4b5r'])),
  QA + ' b5 a4 c6': ('C-pawn guards the guard', 'The natural move, and the mistake: the long diagonal behind it is open all the way to the rook.'),
  QA + ' b5 a4 c6 axb5': ('Take', 'The c-pawn takes back, and the diagonal stays open.'),
  pre(C3, 'Qf3'): ('Queen to the long diagonal', 'She hits the rook in the corner, and whatever steps in between is taken.', ['key'], dict(arrows=['f3a8r'], circles=['a8r'])),
  pre(C3, 'Qxc6+'): ('Take the knight with check', 'A piece for nothing.', ['key']),
  C3: ('Queen steps away', 'You have won a knight. She stays beside the pawns Black pushed.'),
  C3 + ' e6 Nc3': ('Queen\'s knight out', 'A knight ahead: now develop. This one also hits the b-pawn.'),
  C3 + ' e6 Nc3 Bb4 Bd2': ('Bishop behind the knight', 'The knight was pinned to your king. With the bishop behind it, it is free to move again.'),
  QA + ' Nf6 Bxc4': ('Bishop takes the pawn back', 'The pawn is back, and the bishop is out in the same move. It looks at f7.', ['key'], dict(arrows=['c4f7g'])),
  QA + ' Nf6 Bxc4 e6 Nc3': ('Queen\'s knight out', 'The setup goes on: both knights, then castle.'),
  QA + ' Nf6 Bxc4 e6 Nc3 Bb4 Nf3': ('King\'s knight out', 'Let the bishop take if it wants to: the b-pawn takes back toward the middle.'),
  QA + ' Nf6 Bxc4 e6 Nc3 Bb4 Nf3 Bxc3+ bxc3': ('B-pawn takes back', 'Both bishops are yours, and your d-pawn has a pawn behind it now.'),
  QA + ' Nf6 Bxc4 e6 Nc3 Bb4 Nf3 Bxc3+ bxc3 O-O O-O': ('Castle', 'King safe first. You have both bishops, and the dark one has a diagonal waiting for it.', ['key']),
  QA + ' e5 Bxc4': ('Bishop takes the pawn back', 'Leave Black\'s e-pawn alone. The bishop is out, and it looks at f7.', ['key'], dict(arrows=['c4f7g'])),
  QA + ' e5 Bxc4 exd4 Nf3': ('Knight out, not the recapture', 'You leave the pawn for a move. If Black takes a second one, your bishop takes on f7 with check: if the king takes the bishop, your queen takes Black\'s queen.', ['key'], dict(arrows=['c4f7r', 'd1d8r'])),
  QA + ' e5 Bxc4 exd4 Nf3 dxe3 Bxf7+': ('Bishop takes f7 with check', 'If the king takes, your queen takes Black\'s queen. If it steps aside, it can never castle.', ['key']),
  QA + ' e5 Bxc4 exd4 Nf3 dxe3 Bxf7+ Ke7 Qb3': ('Queen guards the bishop', 'Black\'s king is stuck in the middle of the board, and it can\'t castle.'),
  QA + ' Bf5 Bxc4': ('Bishop takes the pawn back', 'The pawn first. The queen comes out at the b-pawn the bishop left as soon as Black makes another move.', ['key']),
  QA + ' Bf5 Bxc4 e6 Qb3': ('Queen at the b-pawn', 'The bishop left it behind, and nothing guards it.', ['key'], dict(arrows=['b3b7r'])),
  # ---- the Slav, other tries
  'd4 d5 c4 c6 Nc3 Bf5 Qb3': ('Queen at the b-pawn', 'The same idea a move sooner: the bishop left the b-pawn behind.', ['key'], dict(arrows=['b3b7r'])),
  SL + ' Bg4 Qb3': ('Queen at the b-pawn', 'The bishop went the other way, and the b-pawn is just as alone.', ['key'], dict(arrows=['b3b7r'])),
  # ---- the Queen's Gambit Declined
  QG + ' e6': ('Queen\'s Gambit Declined', 'Black holds the d-pawn with the e-pawn. The light bishop is shut in behind it.'),
  QD: ('Queen\'s knight out', 'The same third move as against the Slav.', ['key']),
  QD + ' Nf6 e3': ('E-pawn one square', 'It guards the c-pawn and opens the bishop\'s way. The same setup as against the Slav, in the same order.', ['key']),
  QD + ' Nf6 e3 Be7 Nf3': ('King\'s knight out', 'Knights, then the bishop.'),
  QD + ' Nf6 e3 Be7 Nf3 O-O Bd3': ('Bishop in front of the queen', 'On its diagonal toward Black\'s king.', None, dict(arrows=['d3h7g'])),
  QD + ' Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O': ('Castle', 'The setup is done but for the e-pawn\'s second step.'),
  QD + ' Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O cxd4 exd4': ('E-pawn takes back', 'Toward the middle, and the dark bishop\'s road is open.'),
  QD + ' Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O cxd4 exd4 Nc6 a3': ('Small a-pawn move', 'It keeps Black\'s knight off the square from which it would hit your bishop.'),
  QD + ' Nf6 e3 Be7 Nf3 O-O Bd3 c5 O-O cxd4 exd4 Nc6 a3 a6 c5': ('C-pawn pushes past', 'It takes room on the queen\'s side, and your b-pawn can follow it.'),
  QD + ' Nf6 e3 Bb4 Nf3': ('King\'s knight out', 'Carry on with the setup. If the bishop takes your knight, the b-pawn takes back toward the middle.', ['key']),
  QD + ' Nf6 e3 Bb4 Nf3 Bxc3+ bxc3': ('B-pawn takes back', 'Both bishops are yours, and your d-pawn has a pawn behind it now.'),
  QD + ' Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3': ('Bishop hits the knight', 'Leave the c-pawn. If the knight takes it, your queen chases it and you win the pawn back with more.', ['key']),
  QD + ' Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2': ('Queen hits the knight', 'It has one way back.', ['key']),
  QD + ' Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5': ('Take the d-pawn', 'When the e-pawn takes back, the file in front of Black\'s king is open. Your queen will take on it with check.', ['key']),
  QD + ' Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5 exd5 Bxe4': ('Bishop takes the knight', 'The pawn takes back, and your queen takes that pawn with check.'),
  QD + ' Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5 exd5 Bxe4 dxe4 Qxe4+': ('Queen takes with check', 'The pawn is back, and the check gains a move for the next one.'),
  QD + ' Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5 exd5 Bxe4 dxe4 Qxe4+ Be6 Qxb7': ('Queen takes the b-pawn', 'A pawn up. Nothing guarded it once the bishop moved.'),
  QD + ' Nf6 e3 Bb4 Nf3 Bxc3+ bxc3 Ne4 Bd3 Nxc3 Qc2 Ne4 cxd5 exd5 Bxe4 dxe4 Qxe4+ Be6 Qxb7 Nd7 Ba3': ('Bishop to the long diagonal', 'It stops Black from castling: the king would have to cross a square the bishop hits.', None, dict(arrows=['a3f8r'])),
  QD + ' c6 e4': ('E-pawn two squares', 'A gambit of your own. If Black takes, you have open lines for every piece; if not, you have the whole middle.', ['key']),
  # ---- the Marshall Defense and the gambits
  MD: ('Take the d-pawn', 'The knight is its only guard. Whatever takes back will be chased, and your center pawns come forward with every chase.', ['key']),
  MD + ' Nxd5 Nf3': ('King\'s knight out', 'It watches the square Black\'s e-pawn would like to strike from. Then your e-pawn goes two squares at the knight.', ['key']),
  MD + ' Nxd5 Nf3 e6 e4': ('E-pawn hits the knight', 'Two pawns side by side in the middle, and the knight has to move again.', ['key'], dict(arrows=['e4d5r'])),
  MD + ' Nxd5 Nf3 e6 e4 Nf6 Nc3': ('Knight guards the e-pawn', 'And the setup\'s knight is out.'),
  MD + ' Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3': ('Bishop in front of the queen', 'A second guard for the e-pawn, and the bishop points at the h-pawn.', None, dict(arrows=['d3h7g'])),
  MD + ' Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5': ('E-pawn pushes at the knight', 'The knight is the king\'s only guard. Once it leaves, the bishop\'s diagonal to the h-pawn is yours.', ['key'], dict(arrows=['d3h7r'])),
  MD + ' Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5 Nd5 Bxh7+': ('Bishop takes the h-pawn with check', 'The classic sacrifice. If the king takes, knight and queen come in with checks.', ['key']),
  MD + ' Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5 Nd5 Bxh7+ Kxh7 Ng5+': ('Knight check', 'The queen\'s road to the h-file opens behind it.', ['key'], dict(arrows=['d1h5g'])),
  MD + ' Nxd5 Nf3 e6 e4 Nf6 Nc3 Bb4 Bd3 O-O e5 Nd5 Bxh7+ Kxh7 Ng5+ Kg8 Qh5': ('Queen to the h-file', 'She threatens mate on the square next to the king.', ['key'], dict(arrows=['h5h7r'])),
  MD + ' Nxd5 Nf3 Bf5 Nbd2': ('Queen\'s knight beside the queen', 'It guards the square your e-pawn is going to. On its usual square the knight could be traded off; from here it can\'t.', ['key']),
  MD + ' Nxd5 Nf3 Bf5 Nbd2 e6 e4': ('E-pawn forks knight and bishop', 'It hits both at once. If the bishop takes the pawn, your knight takes the bishop.', ['key'], dict(arrows=['e4d5r', 'e4f5r'])),
  MD + ' Qxd5 Nc3': ('Knight hits the queen', 'She has to move again, and you are a move ahead.', ['key'], dict(arrows=['c3d5r'])),
  'd4 d5 c4 e5 dxe5': ('Take the pawn', 'The Albin Countergambit. Take it: the pawn Black pushes next is a nuisance, not worth a pawn.', ['key']),
  'd4 d5 c4 e5 dxe5 d4 Nf3': ('King\'s knight out', 'The knight first, and it hits the pawn. The e-pawn one square instead walks into a famous trap.', ['key']),
  'd4 d5 c4 Nc6 Nc3': ('Queen\'s knight out', 'The setup carries on. If Black takes the c-pawn now, your d-pawn pushes at the knight.', ['key']),
  'd4 d5 c4 Bf5 cxd5': ('Take the d-pawn', 'The queen has to take back, and your knight will hit her.', ['key']),
  # ---- the Indian defenses
  'd4 Nf6 c4': ('C-pawn two squares', 'The same second move against the knight.', ['key']),
  KI: ('Queen\'s knight out', 'It gets the e-pawn ready to go two squares.'),
  KI + ' Bg7 e4': ('E-pawn two squares', 'Black let you have the middle, so take all of it: three pawns abreast. Against the fianchetto the e-pawn does not stop at one square.', ['key'], dict(circles=['c4g', 'd4g', 'e4g'])),
  KI + ' Bg7 e4 d6 Nf3': ('King\'s knight out', 'Behind the pawns, guarding the d-pawn.'),
  KI + ' Bg7 e4 d6 Nf3 O-O Be2': ('Bishop one square', 'It clears the way to castle. Nothing more is asked of it yet.', ['key']),
  KI + ' Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O': ('Castle', 'Your king is safe before the middle is touched.', ['key']),
  KI + ' Bg7 e4 d6 Nf3 O-O Be2 Nbd7 O-O e5 Be3': ('Bishop out', 'Your last piece comes out, and it backs up the d-pawn Black just hit.'),
  'd4 Nf6 c4 e6 Nc3': ('Queen\'s knight out', 'The setup\'s third move, here too.', ['key']),
  'd4 Nf6 c4 e6 Nc3 Bb4 e3': ('E-pawn one square', 'The setup goes on around the pin. If the bishop takes your knight, the b-pawn takes back toward the middle.', ['key']),
  'd4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3': ('B-pawn takes back', 'Both bishops are yours, and your d-pawn has a pawn behind it now.'),
  'd4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3': ('Bishop in front of the queen', 'On its diagonal toward the king.', None, dict(arrows=['d3h7g'])),
  'd4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5': ('Take the d-pawn', 'If the knight takes back, your e-pawn goes two squares at it.'),
  'd4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5 Nxd5 e4': ('E-pawn hits the knight', 'Two pawns in the middle. If the knight takes your c-pawn, it doesn\'t get out again.', ['key'], dict(arrows=['e4d5r'])),
  'd4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5 Nxd5 e4 Nxc3 Qc2': ('Queen hits the knight', 'The knight has no safe square.', ['key']),
  'd4 Nf6 c4 e6 Nc3 Bb4 e3 Bxc3+ bxc3 O-O Bd3 d5 cxd5 Nxd5 e4 Nxc3 Qc2 Qxd4 Be3': ('Bishop hits the queen', 'The queen is the knight\'s only guard, and now she is hit too.', ['key']),
  # ---- other first moves
  'd4 f5 Bg5': ('Bishop comes out at once', 'It stands where Black\'s knight wants to go and dares the pawns to chase it. The setup waits: against the f-pawn the bishop goes first.', ['key']),
  'd4 f5 Bg5 h6 Bh4': ('Bishop steps back', 'It stays on the diagonal and invites the g-pawn forward.'),
  'd4 f5 Bg5 h6 Bh4 g5 e3': ('E-pawn one square', 'It opens the queen\'s diagonal to the king. If the pawn takes your bishop, the queen gives mate.', ['key'], dict(arrows=['d1h5r'])),
  'd4 f5 Bg5 h6 Bh4 g5 e3 gxh4 Qh5#': ('Mate', 'The f-pawn and the g-pawn both left the king\'s diagonal.', ['key']),
  'd4 f5 Bg5 Nf6 Bxf6': ('Take the knight', 'Whichever pawn takes back, the pawns in front of Black\'s king are loosened.'),
  'd4 f5 Bg5 Nf6 Bxf6 gxf6 e4': ('E-pawn two squares', 'It offers a pawn. If the f-pawn takes it, the queen gives mate on the diagonal it opened.', ['key'], dict(arrows=['d1h5r'])),
  'd4 f5 Bg5 Nf6 Bxf6 gxf6 e4 fxe4 Qh5#': ('Mate', 'The king has no square, and nothing can block.', ['key']),
  # ---- the Englund Gambit (the first six moves have the London's notes: the same moves, the same reasons)
  EG + ' Bb4 Rb1 Qa3 Nd5': ('Knight into the middle', 'It hits the bishop, and it threatens to take the c-pawn with a check that also hits the rook.', ['key'], dict(arrows=['d5b4r', 'd5c7r'])),
  EG + ' Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2': ('Queen takes back', 'The knight\'s threat is still there.'),
  EG + ' Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2': ('Queen takes the a-pawn', 'The last grab. She hits your rook once more.'),
  EG + ' Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1': ('Rook to the middle file', 'Out of the queen\'s reach, and behind your queen on the file Black\'s king is about to step onto. The knight\'s check is still coming.', ['key'], dict(arrows=['d5c7r'])),
  EG + ' Bb4 Rb1 Qa3 Nd5 Bxd2+ Qxd2 Qxa2 Rd1 Kd8': ('King guards the c-pawn', 'It stops the knight\'s check, and it stands on the file of your queen and rook.'),
  EB: ('Second knight, second fork', 'This one aims at f7, where it would hit king and rook again. Black can\'t cover everything.', ['key'], dict(arrows=['g5f7r'], circles=['f7r'])),
  EB + ' Nh6': ('Knight guards f7', 'From the edge of the board. The file in front of the king is still shut by Black\'s own pawn.'),
  EB + ' Nh6 e6': ('E-pawn offers itself', 'It hits two pawns at once to pull one of them off its file. Whichever takes, a knight sacrifice opens the file to the king.', ['key'], dict(arrows=['e6d7r', 'e6f7r'])),
  EB + ' Nh6 e6 fxe6 Nxe6+': ('Knight takes with check', 'A knight for the open file. The pawn in front of the king has to take it.', ['key']),
  EB + ' Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+': ('Knight drops back with check', 'It steps off the file, so your queen gives check, and it lands on Black\'s queen. The king has to move and the queen is yours.', ['key'], dict(arrows=['d2d8r', 'c3a2r'])),
  EB + ' Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+ Ke7 Nxa2': ('Take the queen', 'A queen for a knight and a pawn.'),
  EB + ' Nh6 e6 fxe6 Nxe6+ dxe6 Nc3+ Bd7 Qxd7#': ('Mate', 'The bishop blocked the check. The queen takes it with the rook behind her.', ['key']),
  EB + ' Nxe5': ('Knight takes the pawn', 'It wins the pawn back and guards f7 from there.'),
  EB + ' Nxe5 Qc3': ('Queen hits the knight', 'The knight can\'t leave: it is all that guards f7. And the queen threatens to take the c-pawn with check.', ['key'], dict(arrows=['c3e5r', 'c3c7r'])),
  EB + ' Nxe5 Qc3 f6': ('F-pawn guards the knight', 'It also hits your knight. Don\'t move it away.'),
  EB + ' Nxe5 Qc3 f6 Ne6+': ('Knight check', 'A sacrifice to open the file your rook stands on. The pawn has to take.', ['key']),
  EB + ' Nxe5 Qc3 f6 Ne6+ dxe6 Qxc7+': ('Queen takes with check', 'The king has one square.', ['key']),
  EB + ' Nxe5 Qc3 f6 Ne6+ dxe6 Qxc7+ Ke8 Nxf6+': ('Knight takes with check', 'Your own knight stood in the rook\'s way. It leaves with a check, so Black has no time to cover the back row.', ['key'], dict(arrows=['d1d8r'])),
  EB + ' Nxe5 Qc3 f6 Ne6+ dxe6 Qxc7+ Ke8 Nxf6+ Nxf6 Rd8#': ('Mate', 'The rook lands beside the king with the queen guarding it.', ['key']),
  EG + ' Nb4': ('Knight raids', 'It threatens to take your c-pawn with a check that hits the rook.'),
  EG + ' Nb4 Nd4': ('Knight guards the c-pawn', 'The fork is covered. From here the knight can jump at the queen.', ['key'], dict(arrows=['d4c2g'])),
  EG + ' Nb4 Nd4 c5': ('C-pawn hits your knight', 'If the knight leaves, the fork on your c-pawn is back.'),
  EG + ' Nb4 Nd4 c5 Rb1': ('Rook hits the queen first', 'An in-between move. The queen has to go, and then your rook is no longer hanging when the knight moves.', ['key'], dict(arrows=['b1b2r'])),
  EG + ' Nb4 Nd4 c5 Rb1 Qa3 Ndb5': ('Knight hits the queen', 'Out of the pawn\'s reach and onto the queen. Now it is your knight that threatens the check on the c-pawn, king and rook at once.', ['key'], dict(arrows=['b5a3r', 'b5c7r'])),
  EK: ('A-pawn hits the knight', 'It has no good way back: if it retreats, your other knight jumps into the middle and uncovers the bishop on the queen.', ['key']),
  EK + ' Na6 Nd5': ('Knight into the middle', 'It uncovers your bishop on the queen, and two knights now aim at the same check.', ['key'], dict(arrows=['d2a5r', 'd5c7r', 'b5c7r'])),
  EK + ' Nc6 Nd5': ('Knight into the middle', 'It uncovers your bishop on the queen, and two knights now aim at the same check.', ['key'], dict(arrows=['d2a5r', 'd5c7r', 'b5c7r'])),
  EK + ' a6': ('A-pawn hits your knight', 'The last trick: after the trade on the b-file both your knights will be attacked.'),
  EK + ' a6 axb4': ('Take the knight', 'A piece up. Black takes back and hits your second knight as well.'),
  EK + ' a6 axb4 cxb4 Ra1': ('Rook hits the queen again', 'The same in-between move. She has to leave, and then the a-pawn can\'t take your knight: your rook would take the rook behind it.', ['key'], dict(arrows=['a1a5r', 'a1a8g'])),
  EK + ' a6 axb4 cxb4 Ra1 Qb6 Nd5': ('Knight hits the queen', 'It gets away from the pawn with a threat, and both knights aim at the check on the c-pawn.', ['key'], dict(arrows=['d5b6r', 'd5c7r', 'b5c7r'])),
  ET + ' Bxb4': ('Bishop takes?', 'It gets out of the pin. Black\'s knight takes back with a new threat.', ['warn']),
  ET + ' Bxb4 Nxb4': ('Knight takes back', 'The rook in the corner still hangs, and the knight threatens a check on the c-pawn that hits king and rook. The game is lost in seven moves.'),
}
allp = set()
for _, _, path, _ in table:
    t = path.split()
    for k in range(1, len(t) + 1): allp.add(' '.join(t[:k]))
# (a note may sit on a move the build plays on after the drafted line ends: those are checked by the build itself)
def _legal(path):
    b = chess.Board()
    try:
        for s_ in path.split(): b.push_san(s_)
    except Exception: return False
    return True
drop = [k for k in NOTES if not _legal(k) or not any((' '.join(k.split()) + ' ').startswith(q + ' ') or (q + ' ').startswith(' '.join(k.split()) + ' ') for q in [t[2] for t in table])]
print('notes without a node (dropped):', drop)
# a position the rest of the book already has a note for keeps that note (the first moves are shared with the London)
import types
for m in ('queensgambit', 'wfill'): sys.modules[m] = types.ModuleType(m)
sys.path.insert(0, str(paths.ROOT / 'content/white')); import content, content2  # noqa: F401  (content2 registers the later chapters' notes)
have = set(content.NOTES); shared = [k for k in NOTES if ' '.join(k.split()) in have]
print('notes the book already has (kept as they are):', shared)
NOTES = {k: (v if len(v) < 3 or v[2] is not None else (v[0], v[1], [], v[3])) for k, v in NOTES.items() if k not in drop and k not in shared}
auto = draft.named_moves([t[2] for t in table], 'w', skip=have)
mod = draft.module_text("""White with the d-pawn and the c-pawn: the Queen's Gambit, an opening that sits beside the e-pawn (the slot 'whiteQG'
in PACKS, content2_meta.py: a player holds it with the e-pawn repertoire, and switches on whichever is being drilled).

One setup in one order: d-pawn, c-pawn, queen's knight, e-pawn one square, king's knight, bishop in front of the queen,
castle, then the e-pawn again. Against an early light bishop: trade the c-pawn for the d-pawn and bring the queen out at
the b-pawn. Five lines were given move for move by a coach and are kept as given. Everywhere else the lines were drafted
with pipeline/draft.py: Black's moves by the Maia 1300/1500 odds, yours a move a player can play (pipeline/playable.py):
the setup's next move, castling as soon as it is a good move, a piece coming out or a centre pawn while the king is in
the middle, and otherwise the move players make most among the good ones (Stockfish 17.1 says which are good), with a
trap set where a natural move sets one. SAN is internal; notes are plain English.""",
  'from content import n, J, L, PARTS', [PARTS], text, NOTES, auto, lambda ps: 'PARTS.extend([\n' + ''.join(f"  dict(id={p['id']!r}, ch={p['ch']!r}, title={p['title']!r}, kicker={p['kicker']!r},\n       blurb={p['blurb']!r}),\n" for p in ps) + '])')
open(paths.ROOT / 'content/white/queensgambit.py', 'w').write(mod)
print(len(leaves), 'leaves;', len(NOTES), 'notes;', len(auto), 'named moves')
dump('why.json', dict(why=W.why, flags=W.flags, picks=PICKS))
draft.done()
