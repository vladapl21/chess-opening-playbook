"""Your move, the way a player would find it. Used by pipeline/deepen.py (the moves the build adds to a line),
pipeline/draft.py (a drafted line's moves where the system's order has nothing to say) and pipeline/fill.py.

The engine's first choice is often a move no player would find or remember: a quiet pawn push that wins a little more
than the obvious capture, an in-between move instead of taking back. So the engine only says which moves are good
enough, and the player's eye picks among them:

  1. the moves within DELTA points of win chance of the engine's best (win chance as lichess counts it from the
     centipawns) are good enough; when only one is, it is played; a move that mates is played;
  2. among them, a capture that wins a piece or more outright (the exchanges on that square played out: `see`),
     the biggest first;
  3. then taking back on the square the other side just took on;
  4. then the move players play most often here (the Maia odds at 1500 and 1900, blended: `human`).

`pick(b, path)` gives (move, why). The engine's answers come from pipeline/draft.py's cache, the human odds are kept in
data/cache/human_cache.json by the path that reaches the position (Maia reads the moves before it too).

    python3 pipeline/natural.py audit white|black     the written lines' moves where the pick is a clearly more natural
                                                      move (writes data/natural_<side>.json, a report for a look)
"""
import json, math, sys
import chess
import paths

DELTA = 4.0                   # points of win chance a natural move may give up against the engine's best
LEVELS = (1500, 1900)         # the players whose eye picks the move
DEPTH, PV = 15, 4             # the engine's search: pipeline/deepen.py's own, so its cache serves both
WIDE = 0.08                   # a human move this likely is weighed even when the engine's first few moves leave it out
CACHE = paths.CACHE / 'human_cache.json'
_h = json.load(open(CACHE)) if CACHE.exists() else {}
_dirty = False
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 100}


def wp(cp):
    """Win chance in points (0 to 100) for centipawns from the mover's side; a mate counts as a sure result."""
    if cp >= 9000: return 100.0
    if cp <= -9000: return 0.0
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)


def human(b, path):
    """{san: odds} that a player picks each move here (the blend of LEVELS)."""
    global _dirty
    k = path.strip()
    if k not in _h:
        import maia
        acc = {}
        for lv in LEVELS:
            for san, p, _ in maia.policy(b, lv): acc[san] = acc.get(san, 0.0) + p / len(LEVELS)
        _h[k] = {s: round(p, 4) for s, p in sorted(acc.items(), key=lambda x: -x[1])[:12] if p >= 0.0005}
        _dirty = True
    return _h[k]


def save():
    global _dirty
    if _dirty: paths.dump(_h, CACHE, sort_keys=True, separators=(',', ':')); _dirty = False


def see(b, mv):
    """Material the capture mv wins once the exchanges on its square are played out, least valuable piece first (either
    side may stop taking). 0 for a move that takes nothing."""
    if not b.is_capture(mv): return 0
    first = 1 if b.is_en_passant(mv) else VAL[b.piece_at(mv.to_square).piece_type]
    a = b.copy(stack=False); a.push(mv)
    return first - _swap(a, mv.to_square)


def _mates(b, m):
    b.push(m); r = b.is_checkmate(); b.pop(); return r


def _swap(b, sq):
    caps = [m for m in b.legal_moves if m.to_square == sq]
    if not caps or not b.piece_at(sq): return 0
    m = min(caps, key=lambda m: VAL[b.piece_at(m.from_square).piece_type])
    v = VAL[b.piece_at(sq).piece_type]
    b.push(m); r = v - _swap(b, sq); b.pop()
    return max(0, r)


def candidates(b, path, depth=DEPTH, pv=PV):
    """[(san, centipawns for the mover)]: the engine's best moves, and the moves players often pick here with their own
    numbers when the engine's first few leave them out."""
    import draft
    top = list(draft.best(b, depth, pv)); have = {s for s, _ in top}
    hs = human(b, path)
    for s, p in list(hs.items())[:3]:
        if p >= WIDE and s not in have:
            top.append((s, draft.value(b, s, depth))); have.add(s)
    return top


def pick(b, path, top=None, exclude=()):
    """(san, why) for your move from b, reached by `path` (SAN, space-joined). why: only, take, back or human.
    `exclude`: moves not to play here (they lead back to a position the line has had)."""
    top = [(s, v) for s, v in (top or candidates(b, path)) if s not in exclude]
    if not top: return None, None
    hs = human(b, path)
    w0 = max(wp(v) for _, v in top)
    ok = [(s, v) for s, v in top if wp(v) >= w0 - DELTA]
    if len(ok) == 1: return ok[0][0], 'only'
    mv = {s: b.parse_san(s) for s, _ in ok}
    mate = [s for s, m in mv.items() if b.is_into_check(m) is False and _mates(b, m)]
    if mate: return mate[0], 'mate'
    gain = {s: see(b, m) for s, m in mv.items()}
    big = [s for s, _ in ok if gain[s] >= 3]
    if big: return max(big, key=lambda s: (gain[s], hs.get(s, 0))), 'take'
    if b.move_stack:
        last = b.peek(); a = b.copy(); a.pop()
        if a.is_capture(last):
            back = [s for s, _ in ok if mv[s].to_square == last.to_square]
            if back: return max(back, key=lambda s: hs.get(s, 0)), 'back'
    val = dict(ok)
    return max(val, key=lambda s: (hs.get(s, 0), val[s])), 'human'


def natural_already(b, path, san):
    """A move players pick most often here, or often enough, with no capture on the board that wins a piece outright:
    nothing for the engine to weigh."""
    hs = human(b, path); top = max(hs.values(), default=0)
    if hs.get(san, 0) < min(0.25, top): return False
    return not any(see(b, m) >= 3 for m in b.legal_moves if b.is_capture(m))


def audit(side):
    """The written lines' moves (not the ones the build added) where the pick is a clearly more natural move."""
    D = json.load(open(paths.BUILD / f'data_{side}.json')); N = D['nodes']; me = chess.WHITE if side == 'white' else chess.BLACK
    part_ch = {p['id']: p['ch'] for p in D['parts']}; les = {l['id']: l for l in D['lessons']}
    games = {g['id'] for g in D['games']}                               # the house player's own games: as they were played
    done, out, n = {}, [], 0
    for l in D['lines']:
        if l['lesson'] in games: continue
        ids = l['n'][1:]; written = len(ids) - l.get('dp', 0); b = chess.Board(); toks = []
        for k, i in enumerate(ids[:written]):
            m = chess.Move.from_uci(N[i]['u']); san = b.san(m)
            if b.turn == me and 'warn' not in (N[i].get('g') or []) and k >= 2:
                key = ' '.join(toks)
                if key not in done and natural_already(b, key, san):
                    done[key] = dict(path=key, book=san, pick=san, why='human')
                if key not in done:
                    top = candidates(b, key); got, why = pick(b, key, top); hs = human(b, key); ev = dict(top)
                    if san not in ev:
                        import draft; ev[san] = draft.value(b, san, DEPTH)
                    w0 = max(wp(v) for v in ev.values())
                    done[key] = dict(path=key, book=san, pick=got, why=why, hb=hs.get(san, 0), hp=hs.get(got, 0),
                                     vb=ev[san], vp=ev.get(got), lose=round(w0 - wp(ev[san]), 1),
                                     take=see(b, b.parse_san(got)) if got else 0, tb=see(b, m))
                    n += 1
                    if n % 200 == 0: save(); import draft; draft.save(); print(f'  {side}: {n} positions', flush=True)
                r = done[key]
                if r['pick'] and r['pick'] != san:
                    r.setdefault('lines', []).append(l['id']); r.setdefault('ch', part_ch.get(les.get(l['lesson'], {}).get('part')))
            toks.append(san); b.push(m)
    save(); import draft; draft.save()
    rows = [r for r in done.values() if r.get('lines')]
    json.dump(sorted(rows, key=lambda r: (r['ch'] or '', r['path'])), open(paths.ROOT / f'data/natural_{side}.json', 'w'), indent=1)
    print(f'{side}: {len(done)} written positions, {len(rows)} where the pick differs')
    return rows


if __name__ == '__main__':
    if sys.argv[1:2] == ['audit']: audit(sys.argv[2])
