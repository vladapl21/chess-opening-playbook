"""Build the course from content/course.py, both built books and data/course_threats.json.

    python3 pipeline/build_course.py   ->  data/build/data_course.json

Every move path is resolved against the unit's book, so a path that leaves the repertoire fails the build.
"""
import json, re
import paths
import chess
import packs
from course import UNITS, QUIZ, SKILL_IDEAS, DEEP
from walks import W as WALKS

BOOK = {s: json.load(open(paths.BUILD / f'data_{n}.json')) for s, n in (('w', 'white'), ('b', 'black'))}
# skill units: positions from your own games (data/course_<skill>.json, picked by the scripts in the README)
SKILL_SRC = {'threats': 'course_threats.json', 'finish': 'course_finish.json', 'endings': 'course_endings.json'}
ME = {'w': 1, 'b': 0}


def node_at(side, path):
    N = BOOK[side]['nodes']; i = 0; b = chess.Board()
    for san in path.split():
        mv = b.parse_san(san); b.push(mv)
        kids = [c for c in N[i].get('k', []) if N[c].get('u') == mv.uci()]
        assert kids, f'{side}: "{path}" leaves the book at {san}'
        i = kids[0]
    return i


def warn(N, i): return 'warn' in (N[i].get('g') or [])


def drillable(side):
    D = BOOK[side]; N = D['nodes']; les = {l['id'] for l in D['lessons']}
    return {l['id'] for l in D['lines'] if l['lesson'] in les and not any(warn(N, i) and N[i].get('w') == ME[side] for i in l['n'])}


def chapters_of(side):
    """node -> the chapters with a line through it; lesson -> its chapter; chapter -> what has to be picked to hold it."""
    D = BOOK[side]; part_ch = {p['id']: p['ch'] for p in D['parts']}; les_ch = {l['id']: part_ch[l['part']] for l in D['lessons']}
    at = {}
    for l in D['lines']:
        ch = les_ch.get(l['lesson'])
        if ch:
            for i in l['n']: at.setdefault(i, set()).add(ch)
    P = D.get('packs') or {}
    need = {c['id']: packs.need(P, c['slot'], c['pack']) if c.get('slot') else None for c in D['chapters']}
    return at, les_ch, need


CH = {s: chapters_of(s) for s in ('w', 'b')}


def held(side, i, chs):
    """Can a player who holds the chapters `chs` also hold a line through this node? (Two variations of one step
    answer the same position with different moves: a checkpoint takes only the one in play with its unit.)"""
    at, _, need = CH[side]
    return any(all(packs.together(need[c], need[u]) for u in chs) for c in at.get(i, ()))


def my_kids(side, i, chs=None):
    D = BOOK[side]; N = D['nodes']
    return [c for c in N[i].get('k', []) if c < D['repCount'] and N[c].get('w') == ME[side] and not warn(N, c) and (chs is None or held(side, c, chs))]


def slide(side, s):
    out = dict(node=node_at(side, s['path']), h=s['h'], t=s['t'])
    if s.get('arrows'): out['arrows'] = s['arrows']
    if s.get('circles'): out['circles'] = s['circles']
    return out


def quiz_item(side, path, main_lines, chs=None):
    D = BOOK[side]; N = D['nodes']; i = node_at(side, path)
    kids = my_kids(side, i, chs)
    assert kids, f'{side}: no move of yours after "{path}"'
    assert str(i) in D['legal'], f'{side}: no legal moves stored after "{path}"'
    on_line = [c for c in kids if any(c in ln for ln in main_lines)]
    ans = (on_line or kids)[0]
    cheat = next((c for c in D['cheat'] if c['node'] == i and c['mv'] == N[ans]['u']), None)
    return dict(node=i, ok=[N[c]['u'] for c in kids], ans=N[ans]['u'], label=N[ans]['l'],
                rule=cheat['rule'] if cheat else N[ans]['l'], note=N[ans].get('t', ''))


NOTATION = re.compile(r'\b[a-h][1-8]\b|\b[KQRBN]x?[a-h][1-8]\b|O-O')


def line_sans(n, N):
    """The moves of a line as SAN, the k-th being the move from n[k] to n[k + 1]."""
    b = chess.Board(); out = []
    for i in n[1:]:
        mv = chess.Move.from_uci(N[i]['u']); out.append(b.san(mv)); b.push(mv)
    return out


def walk(U, side, lessons, steps):
    """A unit's lessons a step at a time (content/walks.py): each step found on its lesson's main line after the lesson's
    step before it, starting on a position the steps before it have reached, with a reason for each move of yours; and
    together they cover every move of every lesson's main line."""
    D = BOOK[side]; N = D['nodes']; L = {l['id']: l for l in D['lessons']}; LN = {l['id']: l for l in D['lines']}
    out, at, covered = [], {}, {0}
    for k, st in enumerate(steps):
        lid = st['lesson']; where = f'{U["id"]} step {k + 1} ({st["h"]})'
        assert lid in lessons, f'{where}: {lid} is not one of the unit\'s lessons'
        ln = LN[L[lid]['lines'][0]]; n = ln['n']; sans = line_sans(n, N); want = st['moves'].split()
        j = next((j for j in range(at.get(lid, 0), len(sans) - len(want) + 1) if sans[j:j + len(want)] == want), None)
        assert j is not None, f'{where}: "{st["moves"]}" is not on the main line of {lid} after its last step ({" ".join(sans)})'
        assert n[j] in covered, f'{where}: starts on a position no step before it reaches'
        mine = [n[x + 1] for x in range(j, j + len(want)) if N[n[x + 1]]['w'] == ME[side]]
        assert mine, f'{where}: no move of yours'
        say = list(st['say'])
        assert len(say) == len(mine), f'{where}: {len(mine)} moves of yours, {len(say)} reasons'
        for x, t in zip(mine, say): assert t is not None or N[x].get('t'), f'{where}: no reason and no note for {N[x]["l"]}'
        # a move with no reason of its own shows the first two sentences of the book's note: they are held to the same words
        for x, t in zip(mine, say):
            if t is None:
                note = ' '.join(re.split(r'(?<=[.!?])\s+', N[x]['t'].strip())[:2])
                bad = [m for m in NOTATION.findall(note) if m not in ('f7', 'f2')]
                assert not bad, (where, 'the note shown for ' + N[x]['l'], note, bad)
        for t in [st['h'], st['rule']] + [t for t in say if t]:
            bad = [m for m in NOTATION.findall(t) if m not in ('f7', 'f2')]
            assert not bad, (where, t, bad)
        s = dict(lesson=lid, line=ln['id'], f=j, t=j + len(want), h=st['h'], rule=st['rule'], say=say)
        for key in ('arrows', 'circles'):
            if st.get(key): s[key] = st[key]
        out.append(s); covered.update(n[j:j + len(want) + 1]); at[lid] = j + len(want)
    for lid in lessons:
        n = LN[L[lid]['lines'][0]]['n']; miss = [x for x, i in enumerate(n) if i not in covered]
        assert not miss, f'{U["id"]}: {lid} has moves no step teaches, from ply {miss[0]}: {" ".join(line_sans(n, N)[miss[0] - 1:])}'
    return out


def threat_item(t):
    return dict(id=t['id'], fen=t['fen'].split()[0], ff=t['fen'], me=t['me'], last=t['last'], lastLabel=t['lastLabel'], safe=t['safe'], legal=t['legal'],
                played=t['played'], playedLabel=t['playedLabel'], reply=t['reply'], replyLabel=t['replyLabel'],
                threat=t['threat'], threatLabel=t['threatLabel'], refute=t['refute'], fine=t.get('fine', []),
                opp=t['opp'], **({'best': t['best']} if 'best' in t else {}))


units, seen_lessons = [], {}
for U in UNITS:
    u = {k: U[k] for k in ('id', 'title', 'kicker', 'why') if k in U}
    u['kind'] = U.get('kind', 'lessons')
    if U.get('soon'):
        u['soon'] = True
        if U.get('side'): u['side'] = U['side']
        if U.get('chapter'):
            assert any(c['id'] == U['chapter'] for c in BOOK[U['side']]['chapters']), U['chapter']
            u['chapter'] = U['chapter']
        units.append(u); continue
    if u['kind'] == 'skill':
        sk = u['skill'] = U.get('skill', 'threats')
        T = json.load(open(paths.DATA / SKILL_SRC[sk])); ex = T['examples']; cards = SKILL_IDEAS[sk]
        assert len(ex) == len(cards), (sk, len(ex), len(cards))
        def card_arrows(e, c):
            if c.get('show') == 'move': return [e['played'][:4] + 'b', e['reply'][:4] + 'r']
            if c.get('show') == 'keep': return [e['safe'][0][:4] + 'g', e['played'][:4] + 'b']
            return [(e['threat'] or e['reply'])[:4] + 'r']
        u['idea'] = [dict(fen=e['fen'].split()[0], me=e['me'], last=e['last'], h=c['h'], t=c['t'], arrows=card_arrows(e, c),
                          game=f"vs {e['opp']}")
                     for e, c in zip(ex, cards)]
        u['sets'] = [[threat_item(t) for t in s] for s in T['sets']]
        u['check'] = [threat_item(t) for t in T['check']]
        u['passSet'], u['passCheck'] = U['pass_set'], U['pass_check']
        units.append(u); continue
    side = U['side']; D = BOOK[side]; L = {l['id']: l for l in D['lessons']}; LN = {l['id']: l for l in D['lines']}
    ok_lines = drillable(side)
    for lid in U['lessons'] + U['deeper']:
        assert lid in L, f'{U["id"]}: no lesson {lid}'
        assert lid not in seen_lessons, f'{lid} is in {seen_lessons[lid]} and {U["id"]}'
        seen_lessons[lid] = U['id']
    mains = [L[lid]['lines'][0] for lid in U['lessons']]
    for m in mains: assert m in ok_lines, f'{U["id"]}: main line {m} is not drillable'
    u['side'] = side
    u['lessons'], u['deeper'], u['lines'] = U['lessons'], U['deeper'], mains
    u['spar'] = sorted(x for lid in U['lessons'] for x in L[lid]['lines'] if x in ok_lines)
    u['idea'] = [slide(side, s) for s in U['idea']]
    main_nodes = [set(LN[m]['n']) for m in mains]
    les_ch = CH[side][1]; chs = {les_ch[lid] for lid in U['lessons'] + U['deeper']}
    u['quiz'] = [quiz_item(side, p, main_nodes, chs) for p in QUIZ[U['id']]]
    assert len(u['quiz']) == 6, U['id']
    u['pass'] = 5
    if U['id'] in WALKS: u['walk'] = walk(U, side, U['lessons'], WALKS[U['id']])
    # One opening of the unit has a second variation (a pack of its own, with a unit of its own): `opt` names its chapter
    # and what the unit is called without it. The page swaps `to` in when that chapter is not in play, so the unit's
    # other openings stay in the course under the same id.
    if U.get('opt'):
        O = U['opt']; gone = [lid for lid in U['lessons'] + U['deeper'] if les_ch[lid] == O['ch']]
        assert gone and len(gone) < len(U['lessons'] + U['deeper']), U['id']
        keep = [lid for lid in U['lessons'] if lid not in gone]; rest = chs - {O['ch']}
        kmains = [L[lid]['lines'][0] for lid in keep]
        to = dict(title=O['title'], why=O['why'], lessons=keep, deeper=[lid for lid in U['deeper'] if lid not in gone], lines=kmains,
                  spar=sorted(x for lid in keep for x in L[lid]['lines'] if x in ok_lines),
                  idea=[slide(side, s) for s in U['idea'] if s.get('only') != O['ch']],
                  quiz=[quiz_item(side, p, [set(LN[m]['n']) for m in kmains], rest) for p in O['quiz']])
        if O.get('kicker'): to['kicker'] = O['kicker']
        if U['id'] in WALKS: to['walk'] = walk(U, side, keep, [st for st in WALKS[U['id']] if st['lesson'] in keep])
        assert len(to['quiz']) == 6 and to['idea'] and len(to['idea']) < len(u['idea']), U['id']
        u['opt'] = dict(les=gone, to=to)
    units.append(u)

# every lesson of both books shows up somewhere in the course, or is in a unit marked 'soon'
for s in ('w', 'b'):
    soon_ch = {c for U in UNITS if U.get('soon') and U.get('side') == s for c in [U.get('chapter')] + U.get('also', []) if c}
    missing = [l['id'] for l in BOOK[s]['lessons'] if l['id'] not in seen_lessons
               and BOOK[s]['parts'][[p['id'] for p in BOOK[s]['parts']].index(l['part'])]['ch'] not in soon_ch]
    if missing: print(f'note: {s} lessons outside the course: {missing}')

# ---- deep dives (content/course.py DEEP): one opening each, its 'deeper' lessons in parts
def branch_at(side, les):
    """The lesson's main line and the index of its first new move by the other side, with your answer after it."""
    D = BOOK[side]; N = D['nodes']; n = next(l for l in D['lines'] if l['id'] == les['lines'][0])['n']
    for j in range(max(les.get('start', 0), 1), len(n) - 1):
        if N[n[j]].get('w') != ME[side] and N[n[j + 1]].get('w') == ME[side]: return n, j
    raise AssertionError(f'{les["id"]}: no move of yours after a new move')


def decisions(side, n, frm):
    """Positions on a line, from index frm on, where the line's next move is yours (and not a move to avoid)."""
    N = BOOK[side]['nodes']
    return [n[j] for j in range(frm, len(n) - 1) if N[n[j + 1]].get('w') == ME[side] and not warn(N, n[j + 1])]


def deep_quiz(side, lids, br, want=6):
    """Checkpoint positions: each lesson's first answer, then the first answer of each of its other lines, then the
    later moves, taken in turn from the part's lessons."""
    D = BOOK[side]; L = {l['id']: l for l in D['lessons']}; LN = {l['id']: l for l in D['lines']}
    queues = []
    for lid in lids:
        les = L[lid]; n0, j0 = br[lid]; main = decisions(side, n0, j0); alts = []
        for x in les['lines'][1:]:
            n = LN[x]['n']; k = next((k for k in range(len(n)) if k >= len(n0) or n[k] != n0[k]), len(n))
            alts.append(decisions(side, n, max(k - 1, j0)))
        queues.append(main[:1] + [a[0] for a in alts if a] + main[1:] + [y for a in alts for y in a[1:]])
    N = D['nodes']; out, seen, kinds = [], set(), set(); chs = {CH[side][1][lid] for lid in lids}
    kind = lambda i: (N[i].get('l'), N[my_kids(side, i, chs)[0]]['u'])        # the same reply met with the same answer counts once
    for strict in (True, False):                                     # first a different question each time, then repeats
        qs = [q[:] for q in queues]
        while len(out) < want and any(qs):
            for q in qs:
                while q and (q[0] in seen or not my_kids(side, q[0], chs) or str(q[0]) not in D['legal'] or (strict and kind(q[0]) in kinds)): q.pop(0)
                if q: i = q.pop(0); seen.add(i); kinds.add(kind(i)); out.append(i)
                if len(out) >= want: break
    return out


def quiz_at(side, i, prefer, chs=None):
    D = BOOK[side]; N = D['nodes']; kids = my_kids(side, i, chs)
    ans = ([c for c in kids if c in prefer] or kids)[0]
    cheat = next((c for c in D['cheat'] if c['node'] == i and c['mv'] == N[ans]['u']), None)
    return dict(node=i, ok=[N[c]['u'] for c in kids], ans=N[ans]['u'], label=N[ans]['l'],
                rule=cheat['rule'] if cheat else N[ans]['l'], note=N[ans].get('t', ''))


deep, deep_units = [], []
base_of = {U['id']: U for U in UNITS}
for X in DEEP:
    B = base_of[X['base']]; side = B['side']; D = BOOK[side]; N = D['nodes']
    L = {l['id']: l for l in D['lessons']}; LN = {l['id']: l for l in D['lines']}; ok_lines = drillable(side)
    used = [lid for P in X['parts'] for lid in P['lessons']]
    assert sorted(used) == sorted(B['deeper']), f'{X["id"]}: the parts must hold every deeper lesson of {B["id"]} once ({sorted(set(B["deeper"]) ^ set(used))})'
    word = 'White' if side == 'w' else 'Black'; pids = []
    for k, P in enumerate(X['parts']):
        pid = f'{X["id"]}-{k + 1}'; pids.append(pid)
        mains = [m for m in (next((x for x in L[lid]['lines'] if x in ok_lines), None) for lid in P['lessons']) if m]
        spar = sorted(x for lid in P['lessons'] for x in L[lid]['lines'] if x in ok_lines)
        assert mains and spar, f'{pid}: nothing to drill'
        # each lesson's own moment: its first move by the other side that no other lesson of the part shares
        br = {}
        for lid in P['lessons']:
            n, j0 = branch_at(side, L[lid])
            k = max((next((i for i in range(min(len(n), len(m))) if n[i] != m[i]), min(len(n), len(m))) for m in
                     (branch_at(side, L[o])[0] for o in P['lessons'] if o != lid)), default=0)
            br[lid] = (n, next((j for j in range(max(j0, k), len(n) - 1) if N[n[j]].get('w') != ME[side] and N[n[j + 1]].get('w') == ME[side]), j0))
        # the cards: where the part's lessons split (their first moves in blue), then one per lesson with your answer
        first_n, first_j = br[P['lessons'][0]]; at = first_n[first_j - 1]
        tries = []
        for lid in P['lessons']:
            n, j = br[lid]
            if n[j - 1] != at: continue
            for x in L[lid]['lines']:
                ln = LN[x]['n']
                if at in ln:
                    m = ln.index(at)
                    if m + 1 < len(ln) and N[ln[m + 1]].get('w') != ME[side] and ln[m + 1] not in tries: tries.append(ln[m + 1])
        tries = sorted(tries, key=lambda c: -(N[c].get('q') or 0))[:5]       # the most common five, so the board stays readable
        idea = [dict(node=at, h=P['title'], t=P['t'], arrows=[N[c]['u'][:4] + 'b' for c in tries])]
        for lid in P['lessons']:
            n, j = br[lid]; mv = n[j + 1]
            arrows, card = [N[mv]['u'][:4] + ('r' if warn(N, mv) else 'g')], dict(node=n[j], lesson=lid, say=N[mv]['l'])
            if warn(N, mv):                     # a lesson about a move to drop: red for it, green for the move to play
                good = my_kids(side, n[j], {CH[side][1][o] for o in P['lessons']}); card['avoid'] = N[mv]['l']; card['say'] = N[good[0]]['l'] if good else ''
                if good: arrows.append(N[good[0]]['u'][:4] + 'g')
            idea.append(dict(card, arrows=arrows))
        q = deep_quiz(side, P['lessons'], br)
        assert len(q) >= 4, f'{pid}: only {len(q)} checkpoint positions'
        prefer = {i for x in spar for i in LN[x]['n']}
        deep_units.append(dict(id=pid, deep=X['id'], kind='lessons', side=side, title=P['title'], kicker=f'{word} · {P["sub"]}', why=P['why'],
                               lessons=P['lessons'], deeper=[], lines=mains, spar=spar, idea=idea,
                               quiz=[quiz_at(side, i, prefer, {CH[side][1][lid] for lid in P['lessons']}) for i in q], **{'pass': 5 if len(q) >= 6 else len(q) - 1}))
    deep.append(dict(id=X['id'], base=X['base'], side=side, title=X['title'], name=X['name'], tag=X['tag'], why=X['why'], parts=pids,
                     **({'opt': {k: X['opt'][k] for k in ('title', 'name', 'tag', 'why')}} if X.get('opt') else {})))
ids = [u['id'] for u in units] + [u['id'] for u in deep_units]
assert len(ids) == len(set(ids)), 'unit ids collide'

out = dict(units=units, deep=deep, deepUnits=deep_units)
(paths.BUILD / 'data_course.json').write_text(json.dumps(out, separators=(',', ':')))
n_les = sum(len(u.get('lessons', [])) for u in units)
print(f"course: {len(units)} units ({sum(1 for u in units if u.get('soon'))} soon), {n_les} core lessons, "
      f"{sum(len(u.get('deeper', [])) for u in units)} deeper, {sum(len(u.get('quiz', [])) for u in units)} checkpoint positions, "
      f"{sum(len(s) for u in units for s in u.get('sets', []))}+{sum(len(u.get('check', [])) for u in units)} threat positions; "
      f"{len(deep)} deep dives in {len(deep_units)} parts, {sum(len(u['quiz']) for u in deep_units)} checkpoint positions")
