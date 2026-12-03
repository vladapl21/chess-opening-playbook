"""What a course unit's lessons play, move by move, for writing its steps (content/walks.py). Not part of the build.

    python3 pipeline/walk_facts.py w-italian [more units] [--all] [--short]

For each lesson of the unit, in the course's order, its main line from where it leaves the lessons before it: each move
with its label, the book's note, what the board shows (app/ideas.js) and, on the other side's moves, the replies the
book also meets there. --all prints the side lines' first moves too. Read it before writing a step's reasons: a reason
says only what the board or the line shows.
"""
import json, subprocess, sys
from pathlib import Path
import chess
import paths
from course import UNITS

ROOT = Path(__file__).resolve().parents[1]
BOOK = {s: json.load(open(paths.BUILD / f'data_{n}.json')) for s, n in (('w', 'white'), ('b', 'black'))}


class Ideas:
    def __init__(self):
        self.p = subprocess.Popen(['node', str(ROOT / 'pipeline' / 'ideas_cli.js')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def __call__(self, fen, u, me, prev=None):
        self.p.stdin.write(json.dumps([fen, u, me, prev]) + '\n'); self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())


def main(uid, all_lines=False):
    U = next(x for x in UNITS if x['id'] == uid)
    s = U['side']; D = BOOK[s]; N = D['nodes']; me = 1 if s == 'w' else 0
    L = {l['id']: l for l in D['lessons']}; LN = {l['id']: l for l in D['lines']}
    ideas = Ideas(); covered = {0}
    print(f"# {uid}: {U['title']} ({'White' if s == 'w' else 'Black'})  lessons: {' '.join(U['lessons'])}")
    for lid in U['lessons']:
        les = L[lid]; ln = LN[les['lines'][0]]; n = ln['n']; dp = ln.get('dp', 0)
        k0 = next((k for k in range(len(n)) if n[k] not in covered), len(n))
        print(f"\n## {lid}: {les['title']} | {les.get('sub', '')}  (line {ln['id']}, {len(n) - 1} plies, played on {dp})")
        b = chess.Board(); prev = None
        for k in range(1, len(n)):
            i = n[k]; nd = N[i]; mv = chess.Move.from_uci(nd['u']); fen = b.fen(); san = b.san(mv)
            if k >= k0:
                mine = nd['w'] == me
                tag = 'YOU ' if mine else 'them'
                num = f"{(k + 1) // 2}{'.' if k % 2 else '...'}"
                played_on = k > len(n) - 1 - dp
                ide = ideas(fen, nd['u'], 'w' if me else 'b', prev)
                alts = [c for c in N[n[k - 1]].get('k', []) if c != i and N[c].get('w') != me] if not mine else []
                bb = chess.Board(fen)
                also = '; '.join(f"{bb.san(chess.Move.from_uci(N[c]['u']))} {round((N[c].get('q') or 0) * 100)}%" for c in sorted(alts, key=lambda c: -(N[c].get('q') or 0))[:4])
                if SHORT:
                    print(f"{k:3} {num:5} {tag} {san:7}{'+' if played_on else ' '}| {nd['l']} | {(nd.get('t') or '')[:150]} | {' / '.join(ide)[:110]}{(' | also ' + also) if also else ''}")
                else:
                    print(f"{k:3} {num:5} {tag} {san:7} {'+' if played_on else ' '} {nd['l']}")
                    if nd.get('t'): print(f"{'':19}note: {nd['t']}")
                    if ide: print(f"{'':19}board: {' | '.join(ide)}")
                    if also: print(f"{'':19}also: {also}")
            b.push(mv); prev = nd['u']
        covered.update(n)
        if all_lines:
            for x in les['lines'][1:]:
                m = LN[x]['n']; j = next((j for j in range(len(m)) if j >= len(n) or m[j] != n[j]), len(m))
                print(f"     side line {x}: leaves at ply {j}: {LN[x].get('title', '')}")
    print(f"\nend of the unit: the lines above cover {len(covered) - 1} positions")


SHORT = '--short' in sys.argv      # one line a move

if __name__ == '__main__':
    for uid in [a for a in sys.argv[1:] if not a.startswith('--')]: main(uid, '--all' in sys.argv)
