"""The Exchange against the French for White (content/white/frenchx.py): the setup's order, the lessons and the notes.
Run it to redraft the pack (python3 pipeline/drafts/french_exchange.py); it overwrites the module, so notes are edited here."""
import sys, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths, chess, draft
def system(b, path):
    # trade in the middle so the lines open, hit what is left with the c-pawn, and bring the pieces out fast: the
    # bishop takes back on the c-file when Black takes there, then both knights, the bishop, and castle
    W, B, P, N, Bi = chess.WHITE, chess.BLACK, chess.PAWN, chess.KNIGHT, chess.BISHOP
    def on(sq, pt, col=W):
        x = b.piece_at(sq)
        return x is not None and x.piece_type == pt and x.color == col
    order = ['d4'] if on(chess.D2, P) else []
    if on(chess.E4, P) and on(chess.D4, P) and on(chess.D5, P, B) and on(chess.E6, P, B): order.append('exd5')
    if on(chess.C2, P) and on(chess.D4, P) and on(chess.D5, P, B) and not on(chess.E4, P) and not on(chess.E6, P, B): order.append('c4')
    if on(chess.F1, Bi) and on(chess.C4, P, B): order.append('Bxc4')
    order += (['Nc3'] if on(chess.B1, N) else []) + (['Nf3'] if on(chess.G1, N) else [])
    if on(chess.F1, Bi): order += ['Bd3', 'Be2']
    return order + ['O-O']
A = 'e4 e6 d4 d5 exd5'
M = A + ' exd5 c4'
fixed = {
  'e4 e6 d4 c5': 'Nf3',          # the open game again: Black's c-pawn is traded for your d-pawn and the knight takes the middle
  # one rule for the bishop that comes out to guard the d-pawn: trade on that square, whatever came before it
  M + ' Be6': 'cxd5', M + ' Nf6 Nc3 Be6': 'cxd5', M + ' c6 Nc3 Be6': 'cxd5',
  M + ' dxc4 Bxc4 Nc6': 'Nf3',    # the knight and the queen both hit the d-pawn: the king's knight guards it before the other one comes out
  'e4 e6 d4 b6 Nc3 Bb7 Nf3 Bb4 Bd3 Nf6': 'Qe2',   # the queen guards the e-pawn; the engine's knight retreat is not a move to remember
}
W = draft.Walk('w', system, fixed, known=draft.known_from('white', skip_chapters=('french', 'frenchx')), tol=45,
               thr=lambda n, r: 0.02 if n <= 6 else 0.05 if n <= 10 else 0.09, min_reach=0.0003,
               depth=lambda r: 18 if r >= 0.005 else 16 if r >= 0.001 else 14)
leaves = W.run([(M + ' Nf6', None), (M, None), (A, None), ('e4 e6', None)])
if '--look' in sys.argv:
    for lf in sorted(leaves, key=lambda x: -x['reach']): print(f"{lf['reach']*100:6.2f} {lf['v']:5d} {'=' if lf.get('meets') else ' '} {lf['path']}")
    print(len(leaves), 'leaves'); print('FLAGS'); [print('  ', f) for f in W.flags]
    draft.done(); sys.exit()
LESSONS = [
  dict(id='fx-main', part='fx-open', root=M + ' Nf6', title='Both knights, the bishop, castle', sub='Every piece comes out on an open line', pri='core',
       why='Four in ten bring the knight out. You have traded in the middle and hit the last pawn there, so the game is open from move four and nothing stands in your pieces\' way.', outcome='Open lines and active pieces'),
  dict(id='fx-pin', part='fx-open', root=M + ' Nf6 Nc3 Bb4', main=M + ' Nf6 Nc3 Bb4 Nf3 O-O Bd3 Re8+', title='The bishop pins your knight', sub='Keep developing: the other knight, the bishop, castle', pri='core',
       why='The move you will meet most once both knights are out. The pin changes nothing: the same pieces go to the same squares, and you castle out of it.', outcome='Castled, with the freer game'),
  dict(id='fx-c6', part='fx-open', root=M + ' c6', title='The c-pawn holds the middle', sub='The same pieces to the same squares', pri='common',
       why='Two in ten guard the d-pawn with the c-pawn before anything else. Nothing changes for you: knights, bishop, castle.', outcome='Easy development'),
  dict(id='fx-takes', part='fx-open', root=M + ' dxc4', title='Black takes the c-pawn', sub='The bishop takes back and is out in one move', pri='common',
       why='Two in ten take. Your bishop takes back and already looks at f7, and your d-pawn has the middle to itself.', outcome='A lead in development'),
  dict(id='fx-fourth', part='fx-open', root=M, title='The bishop guards the pawn', sub='Trade on that square and bring the knight out', pri='rare',
       why='One rule whenever this bishop comes out to guard the d-pawn: take the pawn. Whatever takes back stands in the open.', outcome='Better for you'),
  dict(id='fx-queen', part='fx-open', root=A, title='The queen takes back', sub='Bring the knight out with a hit on the queen', pri='rare',
       why='Nearly two in ten take back with the queen. It is out too early, and the knight comes out with a hit on it.', outcome='Moves in hand'),
  dict(id='fx-c5', part='fx-other', root='e4 e6 d4 c5', title='Franco-Sicilian Defense', sub='The c-pawn instead: knight out, and take back in the middle with it', pri='common',
       why='The likeliest second move after the main one. Let Black trade: your knight takes back and the game is as open as you like it.', outcome='An open game with more space'),
  dict(id='fx-d6', part='fx-other', root='e4 e6 d4 d6', title='Small Center Defense', sub='Two small pawn moves: both knights out behind your two pawns', pri='rare',
       why='Black gives you the middle. Take it, and develop as always.', outcome='A big center'),
  dict(id='fx-second', part='fx-other', root='e4 e6', title='Other second moves', sub='The knight, the fianchetto, the early queen', pri='rare',
       why='Without Black\'s d-pawn in the middle there is nothing to trade. Two pawns side by side and the usual pieces.', outcome='A big center'),
]
text, table = draft.emit(leaves, LESSONS, 'w')
# a title the labeler gets wrong or says twice, by line id
TITLES = {
  'fx-main-be6': 'Bishop guards the d-pawn', 'fx-main-be6nxd5': 'Bishop guards the d-pawn, then knight takes back',
  'fx-main-be6nxd5nxc3': 'Bishop guards the d-pawn, then the knights are traded',
  'fx-pin-bg4': 'Both your knights pinned',
  'fx-c6-be6': 'Bishop guards the d-pawn', 'fx-c6-be6bxd5': 'Bishop guards the d-pawn, then bishop takes back',
  'fx-takes-be6': 'Bishop offers a trade',
  'fx-c5-nf6v2': "King's knight out before the trade",
  'fx-queen-qa5': 'Queen to the side', 'fx-queen-qa5nf6': "Queen to the side, then king's knight out",
}
for lid, t in TITLES.items():
    hit = [x for x in table if x[0] == lid]; assert hit, lid
    q = lambda v: "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"
    old_ = f"({q(lid)}, {q(hit[0][1])},"; assert old_ in text, old_
    text = text.replace(old_, f"({q(lid)}, {q(t)},"); table = [(a_, t if a_ == lid else b_, c_, d_) for a_, b_, c_, d_ in table]
PARTS = [
  dict(id='fx-open', ch='frenchx', title='Trade, then the c-pawn', kicker='Exchange Variation, Monte Carlo',
       blurb='Black\'s d-pawn comes to meet yours and you take it. The middle is open from move three, and the c-pawn hits what is left of it. Then the pieces come out with nothing in their way: both knights, the bishop, castle.'),
  dict(id='fx-other', ch='frenchx', title='No d-pawn to trade', kicker='Other second moves', blurb='Black holds the d-pawn back. Take the middle with both pawns and develop the same way.'),
]
NOTES = {
  'e4 e6 d4': ('D-pawn two squares', 'Two pawns in the middle. Black\'s d-pawn nearly always comes to meet them.'),
  A: ('Take the pawn', 'You trade instead of pushing past. Black takes back, and the middle is open for the rest of the game: no locked pawns to play around.', ['key'], dict(arrows=['e4d5g'])),
  M: ('C-pawn two squares', 'It hits the one pawn Black has left in the middle. If Black takes, your bishop takes back and is developed. If not, your pieces come out behind it.', ['key'], dict(arrows=['c4d5g'])),
  M + ' Nf6 Nc3': ('Knight out', 'A second piece on the d-pawn. Both knights first, then the bishop.', ['key']),
  M + ' dxc4 Bxc4': ('Bishop takes back', 'Developed in one move, and it looks straight at f7.', ['key'], dict(arrows=['c4f7r'])),
  M + ' c6 Nc3': ('Knight out', 'The same square whatever Black plays. It adds to the pressure on the d-pawn.'),
  A + ' Qxd5 Nc3': ('Knight out', 'It comes out with a hit on the queen, so Black has to move it again.', ['key'], dict(arrows=['c3d5r'])),
  M + ' Be6 cxd5': ('Take the pawn', 'The bishop came out to guard this pawn, so trade it. Whatever takes back stands in the open, and your knight comes out next.', ['key']),
  M + ' Nf6 Nc3 Be6 cxd5': ('Take the pawn', 'The same answer whenever the bishop comes out to guard the pawn: trade there.', ['key']),
  M + ' c6 Nc3 Be6 cxd5': ('Take the pawn', 'The same answer whenever the bishop comes out to guard the pawn: trade there.', ['key']),
  M + ' dxc4 Bxc4 Nc6 Nf3': ('King\'s knight first', 'The knight and the queen both look at your d-pawn. This knight guards it, and the other one comes out next.', ['key']),
  'e4 e6 d4 b6 Nc3 Bb7 Nf3 Bb4 Bd3 Nf6 Qe2': ('Queen guards the pawn', 'Two pieces hit your e-pawn and your knight is pinned. The queen holds the pawn.', ['key']),
  'e4 e6 d4 c5 Nf3': ('Knight out', 'Let Black trade the c-pawn for your d-pawn: the knight takes back in the middle and the game is open.', ['key']),
}
allp = set()
for _, _, path, _ in table:
    t = path.split()
    for k in range(1, len(t) + 1): allp.add(' '.join(t[:k]))
drop = [k for k in NOTES if ' '.join(k.split()) not in allp]
print('notes without a node (dropped):', drop)
# a position the rest of the book already has a note for keeps that note (the first moves are shared with the Advance)
import types
for m in ('frenchx', 'wfill'): sys.modules[m] = types.ModuleType(m)
sys.path.insert(0, str(paths.ROOT / 'content/white')); import content, content2  # noqa: F401  (content2 registers the later chapters' notes)
have = set(content.NOTES); shared = [k for k in NOTES if ' '.join(k.split()) in have]
print('notes the book already has (kept as they are):', shared)
NOTES = {k: v for k, v in NOTES.items() if k not in drop and k not in shared}
auto = draft.named_moves([t[2] for t in table], 'w', skip=have)
mod = draft.module_text("""White against the French, a second variation: the Exchange with the c-pawn (the Monte Carlo), a pack for the slot
'whiteFrench' beside the Advance (see PACKS in content2_meta.py). For a player who wants open positions: the pawns
are traded on move three and the middle never locks.

One setup: trade in the middle, the c-pawn two squares, then both knights, the bishop (it takes back on the c-file
when Black takes there) and castle. The lines were drafted with pipeline/draft.py: Black's moves by the Maia
1300/1500 odds, yours from the setup's order wherever Stockfish 17.1 accepts it and the engine's move elsewhere. SAN
is internal; notes are plain English.""",
  'from content import n, J, L, PARTS', [PARTS], text, NOTES, auto, lambda ps: 'PARTS.extend([\n' + ''.join(f"  dict(id={p['id']!r}, ch={p['ch']!r}, title={p['title']!r}, kicker={p['kicker']!r},\n       blurb={p['blurb']!r}),\n" for p in ps) + '])')
open(paths.ROOT / 'content/white/frenchx.py', 'w').write(mod)
for lid, title, path, reach in table: print(f"{reach*100:5.2f} {lid:24s} {title:58s} {path[6:]}")
print(len(leaves), 'leaves')
print('FLAGS'); [print('  ', f) for f in W.flags]
draft.done()
