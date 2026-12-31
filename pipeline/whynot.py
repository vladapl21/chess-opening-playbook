"""Why not the obvious move: the page's answer to "why the knight, and not the pawn?".

Wherever a line of either book makes a move while a capture that wins something stands on the board (the exchanges on
its square played out: natural.see), or leaves a piece that was just taken untaken, a player asks why. This works the
answer out once, from the engine and from the book itself, and the page says it in a line or two (whyNot in
app/template.html) wherever the move is met: in a lesson, in Train, in a course's step, and after the move in a drill.

For every such move of yours, on a line of any system in the library:

  t   the capture left alone (uci)        k   'take', or 'back' (taking back on the square the other side just took on)
  c   what it would take (p n b r q)
  g   what it gives up against the book's move, in hundredths of the game's point (the page's own measure: shareOf);
      under 5 it is as good a move, and below nought the engine likes it better
  m   the book's move mates in this many, when it does
  r   the other side's best answer to the capture, and what they play after your best reply to that (uci): what goes
      wrong, when something does
  l   [lines of the book through here, lines in which you take it later all the same, how many of your moves later
      (the middle one of them)]
  d   when the other side can guard it and the book has that line: [the label of their move, the label of your answer]

Keyed by the position and the book's move there (the board, whose move, the move: what a node and its parent say), so
one entry serves every order of moves that reaches it and a build that renumbers the nodes changes nothing. Stockfish at depth 14 on both moves, kept in data/cache/whynot_cache.json, so a rebuild needs the
engine only for a position it has not seen. data/whynot.json is committed; pipeline/assemble.py puts each entry on its
node (wn) and stops when the books have moved on from the file (its 'of': a hash of every line's moves).

    python3 pipeline/whynot.py            make data/whynot.json (the engine only where the cache has nothing)
    python3 pipeline/whynot.py show [n]   print n entries in words, for a look
"""
import json, sys, hashlib, statistics
import chess, chess.engine
import paths
import natural as NAT

DEPTH = 14
CACHE = paths.CACHE / 'whynot_cache.json'
OUT = paths.DATA / 'whynot.json'
PC = {chess.PAWN: 'p', chess.KNIGHT: 'n', chess.BISHOP: 'b', chess.ROOK: 'r', chess.QUEEN: 'q'}


def books():
    return {s: json.load(open(paths.BUILD / f'data_{n}.json')) for s, n in (('w', 'white'), ('b', 'black'))}


def book_hash(B):
    """What the entries were made for: every line's moves, in both books."""
    h = hashlib.sha256()
    for s in ('w', 'b'):
        N = B[s]['nodes']
        for l in sorted(B[s]['lines'], key=lambda l: l['id']):
            h.update((s + l['id'] + ':' + ' '.join(N[i].get('u') or '' for i in l['n']) + '\n').encode())
    return h.hexdigest()[:16]


_eng = None


def engine():
    """One thread: the answers are kept (the cache), so a rebuild never asks twice."""
    global _eng
    if _eng is None:
        _eng = chess.engine.SimpleEngine.popen_uci(paths.STOCKFISH); _eng.configure({'Threads': 1, 'Hash': 64})
    return _eng


def share(cp):
    """The mover's share of the point for centipawns from the mover's side (the page's shareOf)."""
    return 1 / (1 + 10 ** (-max(-1500, min(1500, cp)) / 400))


def cp_of(score, turn):
    s = score.pov(turn)
    return (10000 - abs(s.mate()) * 10) * (1 if s.mate() > 0 else -1) if s.is_mate() else s.score()


def after(cache, b, mv):
    """[centipawns for the mover after mv, the other side's line from there (uci)], the engine's at DEPTH."""
    k = f'{b.fen()}|{mv.uci()}|{DEPTH}'
    if k not in cache:
        a = b.copy(stack=False); a.push(mv)
        if a.is_checkmate(): cache[k] = [10000, []]
        elif a.is_game_over(): cache[k] = [0, []]
        else:
            inf = engine().analyse(a, chess.engine.Limit(depth=DEPTH))
            cache[k] = [-cp_of(inf['score'], a.turn), [m.uci() for m in inf.get('pv', [])[:6]]]
        cache['_new'] = cache.get('_new', 0) + 1
    return cache[k]


def tempting(b, mv, back=False):
    """The capture a player would ask about: the one that wins most by the exchanges (at least a pawn, and more than
    the book's own move wins), else taking back on the square just taken on. (move, 'take' | 'back') or None."""
    mine = NAT.see(b, mv) if b.is_capture(mv) else 0
    caps = [(NAT.see(b, m), -NAT.VAL[b.piece_at(m.from_square).piece_type], m) for m in b.legal_moves if b.is_capture(m) and m != mv]
    last = b.peek() if b.move_stack else None; back = bool(back and last is not None)      # (the other side has just taken something)
    best = max(caps, key=lambda x: (x[0], x[1]), default=None)
    if best and best[0] >= 1 and best[0] > mine:
        return best[2], ('back' if back and best[2].to_square == last.to_square else 'take')
    if back and not (b.is_capture(mv) and mv.to_square == last.to_square):
        tb = [x for x in caps if x[2].to_square == last.to_square and x[0] >= 0]
        if tb and mine < 1: return max(tb, key=lambda x: (x[0], x[1]))[2], 'back'
    return None


def collect(D, me):
    """Every position of the book where your move leaves such a capture alone, by position and move:
    {key: [nodes that are that move from that position, the board before it, the book's move, the capture, its kind]}.
    The key is the board, whose move it is and the book's move, as a node says them (its parent's f, its w, its u)."""
    N = D['nodes']; on = set(i for l in D['lines'] for i in l['n']); out = {}; none = set()
    b = chess.Board(); caps = [False]

    def walk(i):
        nd = N[i]; u = nd.get('u')
        if u:
            mv = chess.Move.from_uci(u)
            if nd['w'] == me and i in on:
                pk = f"{b.board_fen()} {'w' if b.turn else 'b'} {u}"
                if pk in out: out[pk][0].append(i)
                elif pk not in none:
                    t = tempting(b, mv, caps[-1])
                    if t: out[pk] = [[i], b.copy(stack=False), mv, t[0], t[1]]
                    else: none.add(pk)
            caps.append(b.is_capture(mv)); b.push(mv)
        for k in nd.get('k', []): walk(k)
        if u: b.pop(); caps.pop()
    sys.setrecursionlimit(100000); walk(0)
    return out


def later(D, me, nodes, b0, mv, t, byn):
    """Of the book's lines through these nodes: how many, in how many you take the same thing later, and after how
    many of your own moves (the middle one)."""
    N = D['nodes']; sq = t.to_square; dist = []; n = 0
    for i in nodes:
      for l in byn.get(i, []):
        n += 1; b = b0.copy(stack=False); b.push(mv); k = 0
        if b.piece_at(sq) is None: continue
        for j in l['n'][l['n'].index(i) + 1:]:
            m = chess.Move.from_uci(N[j]['u']); mine = N[j]['w'] == me
            if mine: k += 1
            if m.to_square == sq and b.is_capture(m):
                if mine: dist.append(k)
                break
            if m.from_square == sq: break            # (it moved away)
            b.push(m)
    return [n, len(dist), int(statistics.median(dist)) if dist else 0]


def guard(D, me, nodes, b0, mv, t, kind):
    """The other side's likeliest move in the book that guards the thing left alone (one more of its pieces on that
    square, and the capture no longer winning), with the book's answer. Only for a thing that could be won: after a
    plain taking back, nothing is being kept."""
    if kind != 'take': return None
    N = D['nodes']; sq = t.to_square; best = None
    b = b0.copy(stack=False); b.push(mv); them = b.turn; held = len(b.attackers(them, sq))
    for r in [r for i in nodes for r in N[i].get('k', [])]:
        nr = N[r]
        if nr['w'] == me or not nr.get('u'): continue
        m = chess.Move.from_uci(nr['u'])
        if m.from_square == sq or m.to_square == sq: continue
        a = b.copy(stack=False); a.push(m)
        if a.piece_at(sq) is None or len(a.attackers(them, sq)) <= held: continue
        win = max((NAT.see(a, x) for x in a.legal_moves if a.is_capture(x) and x.to_square == sq), default=-9)
        if win >= 1: continue
        ans = next((N[c] for c in nr.get('k', []) if N[c]['w'] == me and N[c].get('l')), None)
        if ans and nr.get('l') and (best is None or (nr.get('q') or 0) > best[0]): best = ((nr.get('q') or 0), [nr['l'], ans['l']])
    return best[1] if best else None


def run():
    B = books(); cache = json.load(open(CACHE)) if CACHE.exists() else {}; cache.pop('_new', None)
    out = {'of': book_hash(B), 'w': {}, 'b': {}}
    for s in ('w', 'b'):
        D = B[s]; me = 1 if s == 'w' else 0; jobs = collect(D, me); byn = {}
        for l in D['lines']:
            for i in l['n']: byn.setdefault(i, []).append(l)
        print(f'{s}: {len(jobs)} moves that leave a capture alone', flush=True)
        for n, (key, (nodes, b, mv, t, kind)) in enumerate(jobs.items()):
            cb, _ = after(cache, b, mv); ct, pv = after(cache, b, t)
            e = dict(t=t.uci(), k=kind, c='p' if b.is_en_passant(t) else PC[b.piece_at(t.to_square).piece_type], g=round((share(cb) - share(ct)) * 100))
            if cb >= 9000: e['m'] = (10000 - cb) // 10      # (0: the book's move is mate)
            if pv: e['r'] = pv[0]
            if len(pv) > 2: e['x'] = pv[2]
            l = later(D, me, nodes, b, mv, t, byn)
            if l[0]: e['l'] = l
            d = guard(D, me, nodes, b, mv, t, kind)
            if d: e['d'] = d
            out[s][key] = e
            if cache.get('_new', 0) and n % 40 == 0:
                new = cache.pop('_new'); paths.dump(cache, CACHE, sort_keys=True); cache['_new'] = 0; print('  ', n, flush=True)
    new = cache.pop('_new', 0)
    paths.dump(cache, CACHE, sort_keys=True)
    text = json.dumps(out, sort_keys=True, separators=(',', ':')).replace('},"', '},\n"') + '\n'
    if not OUT.exists() or OUT.read_text() != text: OUT.write_text(text)
    global _eng
    if _eng is not None: _eng.quit(); _eng = None
    kinds = {}
    for s in ('w', 'b'):
        for e in out[s].values():
            k = 'mate' if e.get('m') else 'worse' if e['g'] >= 9 else 'as good' if e['g'] > -9 else 'better'
            kinds[k] = kinds.get(k, 0) + 1
    print('whynot:', {s: len(out[s]) for s in 'wb'}, kinds, f'(engine asked {new} times)')
    return out


def show(n=40):
    W = json.load(open(OUT))
    for s in ('w', 'b'):
        for key, e in list(W[s].items())[:n]:
            f, turn, u = key.split(' '); b = chess.Board(f + ' ' + turn + ' KQkq - 0 1')
            try: b.clean_castling_rights()
            except Exception: pass
            mv, t = chess.Move.from_uci(u), chess.Move.from_uci(e['t'])
            print(s, f, '| book:', b.san(mv), '| left alone:', b.san(t), {k: v for k, v in e.items() if k != 't'})


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'show': show(int(sys.argv[2]) if len(sys.argv) > 2 else 40)
    else: run()
