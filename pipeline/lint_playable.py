"""Every line of both books read against pipeline/playable.py: your king gets castled, and nothing odd is played in
front of it before that. assemble.py runs it and stops on a finding, so fix the line (a move in content/deepen_fixes.py
or content/natural_fixes.py, or the draft), never the check. A line that keeps a finding on purpose is listed with its
reason in content/playable_ok.py, by its id or, for a plan a whole lesson teaches, as `lesson:<the lesson's id>`.

    python3 pipeline/lint_playable.py            both books; exit code 1 on a finding
    python3 pipeline/lint_playable.py -v         every finding with its line's moves, the allowed ones too
"""
import json, sys
import chess
import paths
import playable as PL

try:
    import playable_ok as OKS
except ImportError:
    class OKS: W, B = {}, {}


def lines_of(side):
    """(line, its moves in SAN, the engine's number for you at its end or None, whether other lines go on from its end)"""
    D = json.load(open(paths.BUILD / f'data_{side}.json')); N = D['nodes']; me = chess.WHITE if side == 'white' else chess.BLACK
    games = {g['id'] for g in D['games']}                       # the house player's own games: as they were played
    for l in D['lines']:
        if l['lesson'] in games: continue
        b = chess.Board(); sans = []
        for i in l['n'][1:]:
            m = chess.Move.from_uci(N[i]['u']); sans.append(b.san(m)); b.push(m)
        e = N[l['n'][-1]].get('e')
        if isinstance(e, str): e = (-1 if ('-' in e or e == '#B') else 1) * 10000
        cp = None if e is None else (e if me == chess.WHITE else -e)
        yield l, sans, cp, bool(N[l['n'][-1]].get('k'))


def check(side):
    """[(line id, findings, moves)] for the lines with something to say, and the ones allowed among them."""
    me = chess.WHITE if side == 'white' else chess.BLACK; ok = OKS.W if side == 'white' else OKS.B; bad, allowed, seen = [], [], set()
    for l, sans, cp, stem in lines_of(side):
        f = PL.review(sans, me, cp, stem)
        if not f: continue
        key = l['id'] if l['id'] in ok else 'lesson:' + l['lesson']      # one line, or every line of a lesson (its plan)
        if key in ok: seen.add(key)
        (allowed if key in ok else bad).append((l['id'], f, sans))
    stale = sorted(set(ok) - seen)                              # an allowance no line needs any more: take it out
    return bad, allowed, stale


def numbered(sans):
    return ' '.join((f'{i // 2 + 1}.' if i % 2 == 0 else '') + s for i, s in enumerate(sans))


def main(verbose=False):
    n = 0
    for side in ('white', 'black'):
        bad, allowed, stale = check(side)
        for lid, f, sans in bad:
            n += 1; print(f'{side} {lid}: ' + ', '.join(f'{k} at move {mv} ({s})' for k, mv, s in f))
            if verbose: print('    ' + numbered(sans))
        if verbose:
            for lid, f, sans in allowed: print(f'{side} {lid} (allowed): ' + ', '.join(f'{k} at move {mv} ({s})' for k, mv, s in f))
        for lid in stale: n += 1; print(f'{side} {lid}: listed in content/playable_ok.py, and nothing is wrong with it any more')
        print(f'{side}: {len(bad)} lines a player would not play as they stand, {len(allowed)} allowed')
    return n


if __name__ == '__main__':
    sys.exit(1 if main('-v' in sys.argv) else 0)
