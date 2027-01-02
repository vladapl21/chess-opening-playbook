"""Inject the piece symbols, both books and the course into app/template.html.

Writes data/build/playbook.html (the page body, as published to Claude artifacts; no accounts) and
docs/index.html (a complete standalone page for GitHub Pages; accounts through Supabase when
app/site.json has a project URL and publishable key)."""
import hashlib, json, sys
import paths
from pieces import piece_svg_inner
from mark import logo as mark_logo, tokens as mark_tokens, version as mark_version
try:
    from lint_claims import lint_labels, lint_pins, lint_repeats
except ImportError:     # no python-chess here: only books that already passed the check below can be assembled
    lint_labels = lint_pins = lint_repeats = None

VERSIONS = paths.DATA / 'line_versions.json'


def stamp_versions(books):
    """Give every line a version that goes up whenever its moves change.

    Progress is stored per line id. When a line's moves change, a record made on the old moves says nothing about
    the new ones, so the page treats it as due again. data/line_versions.json remembers {id: [version, hash of moves]}
    between builds; it is committed, and a rebuild that changes no moves leaves it untouched."""
    vers = json.load(open(VERSIONS)) if VERSIONS.exists() else {}
    for D in books:
        for l in D['lines']:
            h = hashlib.sha1(' '.join(D['nodes'][i].get('u', '') for i in l['n']).encode()).hexdigest()[:10]
            v = vers.get(l['id'])
            if v is None: vers[l['id']] = [1, h]
            elif v[1] != h: vers[l['id']] = [v[0] + 1, h]
            if vers[l['id']][0] > 1: l['v'] = vers[l['id']][0]
            else: l.pop('v', None)
    VERSIONS.write_text(json.dumps(vers, sort_keys=True, separators=(',', ':')).replace('],', '],\n') + '\n')
    return sum(1 for D in books for l in D['lines'] if l.get('v'))

SUPABASE_JS = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.105.4'
DESCRIPTION = 'A notation-free chess opening course built from 200 real games: one path through White and Black repertoires, drills, a sparring sandbox, threat-spotting from your own blunders and engine-checked game reviews.'
# The website's document head. The page installs as an app (a phone's Add to Home Screen, a browser's Install): the
# manifest, the icons and the service worker are files beside it in docs/ (manifest.webmanifest, sw.js, the PNGs from
# pipeline/make_icons.py), all under relative addresses, so the site works under any domain and in any folder.
# theme-color is the page's own background (the app keeps it in step with its theme), which is what a phone paints
# its status bar with. With a home address (app/site.json), a shared link shows the title, a line and og.png.
HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,maximum-scale=1,user-scalable=no">'
        f'<meta name="description" content="{DESCRIPTION}">'
        '<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#EDF1EC">'
        '<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">'
        '<link rel="apple-touch-icon" href="apple-touch-icon.png">'
        '<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="mychessprep">'
        '<!--__SHARE__-->'
        '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}'
        'body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style></head><body>')
# a copy of the site kept in a folder of its own (pipeline/freeze.py) is a plain page: nothing to install
HEAD_PLAIN = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
              '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
              f'<meta name="description" content="{DESCRIPTION}">'
              '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}'
              'body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style></head><body>')
# the service worker: registered once the page has loaded, and never in the way if it can't be
# and, once it is in charge of the page, told what to keep that loaded before it was there to see (the first visit): the
# page itself, the engine's two files, the fonts and the accounts library. So the app opens with no connection from
# the first visit on, not the second.
TAIL = ("<script>if ('serviceWorker' in navigator) addEventListener('load', function(){ navigator.serviceWorker.register('sw.js').then(function(){"
        "var sent = false, keep = function(){ var c = navigator.serviceWorker.controller; if (!c || sent) return; sent = true;"
        "var list = [location.pathname, 'engine/stockfish-19-lite-single.js', 'engine/stockfish-19-lite-single.wasm'];"
        "try { performance.getEntriesByType('resource').forEach(function(r){ if (/^https:\\/\\/(fonts\\.googleapis\\.com|fonts\\.gstatic\\.com|cdn\\.jsdelivr\\.net)\\//.test(r.name)) list.push(r.name); }); } catch(e){}"
        "setTimeout(function(){ try { c.postMessage({keep: list}); } catch(e){} }, 2000); };"
        "keep(); navigator.serviceWorker.addEventListener('controllerchange', keep); }).catch(function(){}); });</script>"
        '</body></html>')


def share_tags(home):
    """What a shared link shows, and the address search engines keep: needs the site's own address."""
    if not home: return ''
    home = home if home.endswith('/') else home + '/'
    return (f'<link rel="canonical" href="{home}"><meta property="og:type" content="website"><meta property="og:url" content="{home}">'
            '<meta property="og:title" content="mychessprep.com"><meta property="og:site_name" content="mychessprep.com"><meta property="og:description" content="Chess openings built from your own games. No notation.">'
            f'<meta property="og:image" content="{home}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta name="twitter:card" content="summary_large_image">')


def forward(home):
    """The site lived at a github.io address before it had a domain, and GitHub Pages still serves this same folder
    there: a visit to that address goes on to the site's own, keeping the place in the app (the part after #) and
    whatever a link carried (the part after ?: the code in an account email's link). The same from the domain's www
    name and from plain http, so there is one address, one sign-in and one kept copy, and it is the encrypted one."""
    if not home or 'github.io' in home: return ''
    home = home if home.endswith('/') else home + '/'
    from urllib.parse import urlparse
    host = urlparse(home).hostname or ''; www = 'www.' + host
    return ('<script>(function(){try{var h=location.hostname;if(/\\.github\\.io$/.test(h)||h===' + json.dumps(www) + '||(h===' + json.dumps(host) + '&&location.protocol==="http:"))'
            'location.replace(' + json.dumps(home) + '+location.search+location.hash)}catch(e){}})()</script>')


def site_root(site):
    """The folder the site is served from ('/' on a domain of its own), when its addresses are paths; else nothing."""
    if not site or not site.get('paths') or not site.get('home'): return ''
    from urllib.parse import urlparse
    path = urlparse(site['home']).path or '/'
    return path if path.endswith('/') else path + '/'


def site_html(body, site=None):
    """The standalone page. With a configured site, load supabase-js before the app and hand it the config."""
    home = (site or {}).get('home')
    head, tail = HEAD.replace('<!--__SHARE__-->', share_tags(home) + forward(home)), TAIL
    # With "paths" (a host that answers every address with the page: wrangler.jsonc) a place in the app is a path, which
    # can be deeper than the site's root (/unit/b-caro). The files beside the page are then named from that root, not
    # beside wherever the address happens to be.
    root = site_root(site)
    # the icons carry the drawing's version in their address: a browser keeps a tab's icon under an address it has seen
    # long after the file changed. The manifest's icons carry the same (make_icons.py writes it there).
    v = mark_version()
    assert f'icon-192.png?v={v}"' in (paths.ROOT / 'docs' / 'manifest.webmanifest').read_text(), 'the mark changed: run pipeline/make_icons.py'
    for f in ('manifest.webmanifest', 'favicon.svg', 'favicon-32.png', 'apple-touch-icon.png'):
        assert head.count(f'href="{f}"') == 1; head = head.replace(f'href="{f}"', f'href="{root}{f}{"" if f.endswith("manifest") else "?v=" + v}"')
    if root:
        for a, b in (("register('sw.js')", f"register('{root}sw.js')"), ("[location.pathname, 'engine/stockfish-19-lite-single.js', 'engine/stockfish-19-lite-single.wasm']", f"['{root}', '{root}engine/stockfish-19-lite-single.js', '{root}engine/stockfish-19-lite-single.wasm']")):
            assert tail.count(a) == 1; tail = tail.replace(a, b)
    if site and site.get('supabaseUrl') and site.get('supabaseKey'):
        cfg = {k: site[k] for k in ('supabaseUrl', 'supabaseKey', 'home', 'paths') if k in site}
        assert body.count('/*__SITE__*/null') == 1
        body = body.replace('/*__SITE__*/null', json.dumps(cfg))
        first = body.index('<script>')
        body = body[:first] + f'<script src="{SUPABASE_JS}"></script>\n' + body[first:]
    return head + body + tail


def base36(n):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; out = ''
    while n: n, r = divmod(n, 36); out = d[r] + out
    return out or '0'


def main():

    syms = ''.join(f'<symbol id="p-{c}{k}" viewBox="0 0 45 45">{piece_svg_inner(c, k)}</symbol>' for c in 'wb' for k in 'kqrbnp')
    W = json.load(open(paths.BUILD / 'data_white.json'))
    B = json.load(open(paths.BUILD / 'data_black.json'))
    # the opening name each move starts, on its node (names.marks): worked out here once, so the page never replays a node's moves to name it
    import names as _NM
    for _D in (W, B): _NM.marks(_D)
    # why the book's move and not the capture left alone (pipeline/whynot.py), on its node: by the position and the move
    import whynot as _WN
    _wn = json.load(open(paths.DATA / 'whynot.json'))
    if _wn.get('of') != _WN.book_hash({'w': W, 'b': B}):
        sys.exit('data/whynot.json was made for other lines than these books have: python3 pipeline/whynot.py')
    for _s, _D in (('w', W), ('b', B)):
        _N = _D['nodes']; _me = 1 if _s == 'w' else 0; _n = 0
        for _nd in _N:
            if _nd.get('u') and _nd.get('w') == _me and _nd.get('p') is not None:
                _e = _wn[_s].get(f"{_N[_nd['p']]['f']} {'w' if _nd['w'] else 'b'} {_nd['u']}")
                if _e: _nd['wn'] = dict(_e); _n += 1
        assert _n >= len(_wn[_s]), (_s, _n, len(_wn[_s]))
    # the tactics in the lines (pipeline/tactics.py), each on the node of its position: found again by its moves, since a
    # build renumbers the nodes. One whose moves the book no longer has is left out, with a note.
    _tp = paths.DATA / 'tactics.json'
    _tc = json.load(open(_tp)) if _tp.exists() else {'items': [], 'gifts': []}
    _lost = 0
    for _s, _D in (('w', W), ('b', B)):
        _N = _D['nodes']; _out = []
        for _x in _tc['items'] + _tc['gifts']:
            if _x['s'] != _s: continue
            _j = 0
            for _u in _x['path'].split():
                _j = next((c for c in (_N[_j].get('k') or []) if _N[c]['u'] == _u), None)
                if _j is None: break
            if _j is None: _lost += 1; continue
            _id = base36(int(hashlib.sha256(f"{_s}|{_x['path']}|{_x['m']}|{' '.join(_x['sol'][:4]) if _x['k'] in ('gift', 'nogift') else ''}".encode()).hexdigest()[:11], 16))
            _it = dict(i=_id, n=_j, k={'shot': 's', 'trap': 't', 'gift': 'g', 'nogift': 'x'}[_x['k']], l=' '.join(_x['sol']), r=_x.get('r', 0))
            if _x.get('m'): _it['m'] = _x['m']
            for _a, _b in (('t', 't'), ('g', 'g'), ('p', 'p'), ('br', 'b'), ('pc', 'pc'), ('bk', 'bk'), ('q', 'q')):
                if _x.get(_a) is not None: _it[_b] = _x[_a]
            if _x.get('alt'): _it['a'] = _x['alt']
            _out.append(_it)
        assert len({x['i'] for x in _out}) == len(_out), 'two tactics with one id'
        _D['tac'] = _out
    if _lost: print(f'  tactics: {_lost} left out (the book no longer has their moves): python3 pipeline/tactics.py')
    C = json.load(open(paths.BUILD / 'data_course.json'))
    # White book extras (the White data was built before the Black book existed)
    W['side'] = 'w'; W['oddsRoot'] = W['e4']
    first_puz = lambda gid: next(k for k, p in enumerate(W['puzzles']) if p['game'] == gid)
    W['insights'] = [
      dict(puz=first_puz('g-joedbm'), big='6', unit='times', h='The bishop capture on f7 you missed', p='Four times in one Italian, once more in another Italian, and once in a Philidor. Each time the bishop sacrifice on f7 won material.'),
      dict(puz=first_puz('g-bacha'), big='6', unit='chances', h='Push the d-pawn at the knight', p='In three Sicilians, after the pawn trade Black\'s knight sat where your d-pawn could hit it. Pushing the pawn at it was the best move six times, and it was skipped every time.'),
      dict(puz=first_puz('g-malik'), big='3', unit='in one game', h='The e-pawn push you skipped', p='In the bishop-retreat line of the Italian, kicking the knight with your e-pawn was the best move three turns running.'),
      dict(puz=first_puz('g-gilmar'), big='6', unit='moves', h='Guard the e-pawn first', p='Against the bishop on the long diagonal your e-pawn was attacked twice and guarded once. It fell on move four, and two moves later the same bishop took another pawn with your corner rook next.'),
    ]
    # plans for the end of each lesson's main line (content/plans.py), checked for notation like every other text
    import re
    from plans import W as PLAN_W, B as PLAN_B
    for D, P in ((W, PLAN_W), (B, PLAN_B)):
        ids = {l['id'] for l in D['lessons']}
        assert set(P) <= ids, sorted(set(P) - ids)
        # a main line the build played on ends somewhere else now: its written plan stays with the position it was written
        # for (plan0, shown there in the lesson) and the line's end gets a plan read off the board
        played_on = {l['lesson'] for l in D['lines'] if l['main'] and l.get('dp')}
        for L in D['lessons']:
            if L['id'] in P and not L.get('cut'): L['plan0' if L['id'] in played_on else 'plan'] = P[L['id']]      # cut: written for an end that is gone
    # plans for the other lines (data/line_plans.json, written by pipeline/plan_lines.py): a line's own plan, or "ps", the
    # lesson whose main line ends on the same position
    LP = json.load(open(paths.DATA / 'line_plans.json'))
    for D in (W, B):
        lids = {l['id'] for l in D['lines']}
        for l in D['lines']:
            p = LP.get(l['id'])
            if not p: continue
            if 'same' in p: l['ps'] = p['same']
            else: l['plan'] = dict(h=p['h'], b=[list(x) for x in p['b']])
    gone = sorted(set(LP) - {l['id'] for D in (W, B) for l in D['lines']})
    assert not gone, gone
    line_plans = [(k, dict(h=p['h'], b=p['b'])) for k, p in LP.items() if 'b' in p]
    for k, pl in list(PLAN_W.items()) + list(PLAN_B.items()) + line_plans:
        for t in [pl['h']] + [x[1] for x in pl['b']]:
            bad = [m for m in re.findall(r'\b[a-h][1-8]\b', t) if m not in ('f7', 'f2')] + re.findall(r'\b[KQRBN]x?[a-h][1-8]\b|O-O', t)
            assert not bad, (k, t, bad)
        assert all(x[0] in ('king', 'pawns', 'pieces', 'target', 'them', 'watch') for x in pl['b']), k
    # the deep dives' own words (content/course.py DEEP) are checked the same way
    for t in [x for X in C.get('deep', []) for x in (X['title'], X['name'], X['tag'], X['why'])] + \
             [x for u in C.get('deepUnits', []) for x in (u['title'], u['kicker'], u['why'], u['idea'][0]['t'])]:
        bad = [m for m in re.findall(r'\b[a-h][1-8]\b', t) if m not in ('f7', 'f2')] + re.findall(r'\b[KQRBN]x?[a-h][1-8]\b|O-O', t)
        assert not bad, (t, bad)
    # the same position must get the same move whatever the move order; a pin, a guard or an attack that a label
    # speaks of must be on the board
    # data/build/lint.ok keeps the hash of the books that last passed, so a machine without python-chess can still
    # assemble the page from books that are already checked (and refuses books that changed since)
    books = hashlib.sha256((paths.BUILD / 'data_white.json').read_bytes() + (paths.BUILD / 'data_black.json').read_bytes()).hexdigest()
    ok = paths.BUILD / 'lint.ok'
    if lint_repeats:
        problems = [x for side in ('white', 'black') for x in lint_repeats(side) + lint_pins(side) + lint_labels(side)]
        assert not problems, '\n' + '\n'.join(problems)
        # every line is one a player can play: the king gets castled, and nothing odd is played in front of it before
        # that (pipeline/playable.py; content/playable_ok.py lists the lines that keep a finding on purpose)
        import lint_playable
        for side in ('white', 'black'):
            bad, allowed, stale = lint_playable.check(side)
            assert not bad and not stale, '\n' + '\n'.join(
                [f'{side} {lid}: ' + ', '.join(f'{k} at move {mv} ({s})' for k, mv, s in f) for lid, f, _ in bad] +
                [f'{side} {lid}: listed in content/playable_ok.py, and nothing is wrong with it any more' for lid in stale])
        if not ok.exists() or ok.read_text().strip() != books: ok.write_text(books + '\n')
    else:
        assert ok.exists() and ok.read_text().strip() == books, \
            'python-chess is missing and the books changed since pipeline/lint_claims.py last passed: install it to check them'
        print('python-chess is missing: the books are unchanged since they last passed the check, so it is not run again')
    changed = stamp_versions((W, B))
    # progress records are shared between the books, so ids must never collide
    wl, bl = {l['id'] for l in W['lines']}, {l['id'] for l in B['lines']}
    assert not (wl & bl), sorted(wl & bl)[:10]
    assert not ({p['id'] for p in W['puzzles']} & {p['id'] for p in B['puzzles']})
    # the reminder emails name lessons, not moves: line id -> lesson title, for supabase/functions/nudge
    titles = {l['id']: L['title'] for D in (W, B) for L in D['lessons'] for l in D['lines'] if l['lesson'] == L['id']}
    tj = paths.ROOT / 'supabase' / 'functions' / 'nudge' / 'titles.json'
    text = json.dumps(titles, sort_keys=True, separators=(',', ':'), ensure_ascii=False) + '\n'
    if not tj.exists() or tj.read_text() != text: tj.write_text(text)
    # what a line's switches are (Your book, app/lines.js): line id -> [its lesson's key, its opening's key], so a
    # reminder never counts a line the player has switched off
    keys = {l['id']: ['l:' + l['lesson'], 'c:' + s_ + ':' + C['id']] for s_, D in (('w', W), ('b', B)) for C in D['chapters'] for L in D['lessons'] if L['part'] in C['parts'] for l in D['lines'] if l['lesson'] == L['id']}
    kj = tj.with_name('keys.json'); text = json.dumps(keys, sort_keys=True, separators=(',', ':'), ensure_ascii=False) + '\n'
    if not kj.exists() or kj.read_text() != text: kj.write_text(text)

    dump = lambda d: json.dumps(d, separators=(',', ':')).replace('</', '<\\/')
    tpl = (paths.APP / 'template.html').read_text()
    site = json.load(open(paths.APP / 'site.json'))
    # chess.js (BSD-2) is inlined: free exploration needs legal moves, checks and full positions for the engine
    chessjs = (paths.APP / 'vendor' / 'chess.js').read_text()
    assert '</script' not in chessjs
    assert tpl.count('<!--__MARK__-->') == 1 and tpl.count('/*__LOGO__*/') == 1      # the header's mark: the one drawing the icons are made from, its colours the --lg-* tokens
    tpl = tpl.replace('<!--__MARK__-->', mark_logo(u='h', css=True)).replace('/*__LOGO__*/', mark_tokens() + ';')
    body = tpl.replace('<!--__PIECES__-->', syms).replace('/*__DATA_W__*/', dump(W)).replace('/*__DATA_B__*/', dump(B)).replace('/*__DATA_C__*/', dump(C))
    body = body.replace('/*__CHESSJS__*/', chessjs).replace("/*__HOME__*/''", json.dumps(site.get('home', '')))
    # the opening names (data/openings, lichess-org/chess-openings, CC0) for any position on any board
    import names as NAMES
    assert body.count("/*__OPENINGS__*/''") == 1
    body = body.replace("/*__OPENINGS__*/''", dump(NAMES.page_table()))
    # the game analysis, the move explainer and the product shell (welcome, games in, choices, the coach, the tour) live in their own files
    for mark, name in (('/*__INSIGHT__*/', 'insight.js'), ('/*__ANALYZE__*/', 'analyze.js'), ('/*__IDEAS__*/', 'ideas.js'), ('/*__WHY_JS__*/', 'why.js'), ('/*__PRODUCT_JS__*/', 'product.js'), ('/*__PRODUCT_CSS__*/', 'product.css'), ('/*__DASH_JS__*/', 'dash.js'), ('/*__DASH_CSS__*/', 'dash.css'), ('/*__HELP_JS__*/', 'help.js'), ('/*__HELP_CSS__*/', 'help.css'), ('/*__WHYNOT_JS__*/', 'whynot.js'), ('/*__TRAIN_JS__*/', 'train.js'), ('/*__TRAIN_CSS__*/', 'train.css'), ('/*__TACTICS_JS__*/', 'tactics.js'), ('/*__TACTICS_CSS__*/', 'tactics.css'), ('/*__LINES_JS__*/', 'lines.js'), ('/*__LINES_CSS__*/', 'lines.css'), ('/*__RATING_JS__*/', 'rating.js'), ('/*__SOCIAL_CSS__*/', 'social.css'), ('/*__MINI_JS__*/', 'mini.js'), ('/*__MINI_CSS__*/', 'mini.css'), ('/*__SQUARES_JS__*/', 'squares.js'), ('/*__SQUARES_CSS__*/', 'squares.css'), ('/*__LAB_JS__*/', 'lab.js'), ('/*__LAB_CSS__*/', 'lab.css'), ('/*__QUIZ_JS__*/', 'quizzes.js'), ('/*__QUIZ_CSS__*/', 'quizzes.css'),
                       ('/*__ENDINGS_JS__*/', 'endings.js'), ('/*__ENDINGS_CSS__*/', 'endings.css'), ('/*__DESK_CSS__*/', 'desk.css'), ('/*__PHONE_CSS__*/', 'phone.css')):
        assert body.count(mark) == 1, mark
        src = (paths.APP / name).read_text()
        for exp in ('Analyze', 'Ideas', 'Insight'): src = src.replace(f"if (typeof module !== 'undefined') module.exports = {exp};", '')
        body = body.replace(mark, src.replace('</', '<\\/'))
    # the endings (pipeline/build_endings.py) and the exact tables for the three smallest (pipeline/endtables.mjs)
    E = json.load(open(paths.BUILD / 'data_endings.json'))
    T = json.load(open(paths.DATA / 'endings' / 'tables.json')); T.pop('meta', None)
    assert body.count('/*__DATA_E__*/null') == 1 and body.count('/*__TABLES_E__*/null') == 1
    body = body.replace('/*__DATA_E__*/null', dump(E)).replace('/*__TABLES_E__*/null', dump(T))
    assert '/*__DATA' not in body and '/*__CHESSJS__*/' not in body and '/*__HOME__*/' not in body and '/*__OPENINGS__*/' not in body
    (paths.BUILD / 'playbook.html').write_text(body)
    page = site_html(body, site)
    (paths.DOCS / 'index.html').write_text(page)
    print('playbook.html', len(body), '| docs/index.html', len(page), '| lines changed since first release', changed, '| accounts', 'on' if site.get('supabaseUrl') and site.get('supabaseKey') else 'off (app/site.json has no project yet)')
    # the counts the README quotes, against the books just built: the page is written either way, the build fails on a stale one
    import lint_counts
    stale = lint_counts.run()[1]
    if stale:
        for x in stale: print('STALE:', x)
        print(f'{len(stale)} counts in the README are out of date. Run: python3 pipeline/lint_counts.py --write')
        sys.exit(3)


if __name__ == '__main__':
    main()
