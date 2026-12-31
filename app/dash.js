/* ---- Your games as a dashboard, for the house playbook and a personal one alike (it replaced two pages that listed
   the same things under five switches). Four parts: Overview (every game the account has played, in numbers, with the
   coach's read on top), Openings (the record against each one, the lines to work on, where the book is left), Games
   (the last three reviewed, then what the older pages kept: missed shots and reviewed games, or the recent games) and
   the monthly recap (Recap, app/product.js).

   The numbers come from one of three places (`Dash.fold`):
     months   the account's whole history, a summary per calendar month in d.recap.m (Recap.sum). On the website the
              months not read yet are read once, newest first (`fill`), and the summaries follow the player;
     profile  a personal playbook made from a file, or where the account can't be read (the claude.ai copy);
     book     the house playbook where chess.com can't be reached: the record the book was built on.
   The coach's read (`advice`) says where an opening is lacking and offers the drill, or, when it is far under the rest
   and the library has another answer, the switch (Settings, Advanced settings: confirmed there as always). An opening
   whose system was switched (d.sw) is judged on the months after the switch only.
   The record stays small however long the history is: the newest DASH_KEEP months are kept a month each, and everything
   before them is one summary (d.recap.old: the same sums, and a line a month for the charts). A month that grows old
   is folded into it (`compact`); `old.from` and `old.to` say which months it holds, so a copy of one of them that comes
   back from another device is never counted twice. */
const DASH_FACETS = ['centre', 'castle', 'queens', 'length', 'opponent'];
const DASH_MIN = 8, DASH_LINE = 5, DASH_GAP = 8, DASH_FAR = 12, DASH_KEEP = 24;
// the shape a month is kept in: 3 added the kinds of game, the clock and the material (`x`, app/insight.js), so a month
// kept in an older shape is read again once
const DASH_V = 3;
const DASH_TCS = ['bullet', 'blitz', 'rapid', 'classical'];      // the ratings shown, in this order (those the account has)
// the kinds of game on the Overview (app/insight.js): a table's title, and each row's words and the clause the sentence
// over a part uses ("You score 61% when the kings castle on opposite sides"); no clause, no sentence about that row
const XMIN = 10;      // a score on fewer games than this is shown, but greyed and never picked out
const XK = {
  col: ['Your colour', {w: ['White', 'you have White'], b: ['Black', 'you have Black']}],
  tc: ['Time control', {blitz: ['Blitz', 'you play blitz'], rapid: ['Rapid', 'you play rapid'], classical: ['Classical', 'you play classical'], bullet: ['Bullet', 'you play bullet'], daily: ['Daily', 'you play daily chess'], other: ['Other', '']}],
  opp: ["Your opponent's rating", {lo2: ['150 or more under yours', 'they are rated 150 or more under you'], lo1: ['50 to 149 under', 'they are rated 50 to 149 under you'], lv: ['Within 50 of yours', 'your ratings are within 50'],
    hi1: ['50 to 149 over', 'they are rated 50 to 149 over you'], hi2: ['150 or more over yours', 'they are rated 150 or more over you'], un: ['No rating', '']}],
  len: ['How long the game went', {s: ['Under 25 moves', 'the game is over inside 25 moves'], m: ['25 to 39 moves', 'the game lasts 25 to 39 moves'], l: ['40 to 59 moves', 'the game lasts 40 to 59 moves'], x: ['60 moves or more', 'the game goes past move 60']}],
  ph: ['Where the game ended', {o: ['In the opening', 'the game ends in the opening'], m: ['In the middlegame', 'the game ends in the middlegame'], e: ['In the endgame', 'the game reaches the endgame']}],
  eg: ['The endgame it came to', {none: ['No endgame', 'the game never reaches an endgame'], pawn: ['Kings and pawns', 'it comes down to kings and pawns'], rook: ['Rooks', 'it comes down to rooks'], minor: ['Bishops and knights', 'it comes down to bishops and knights'],
    queen: ['Queens', 'it comes down to queens'], rm: ['Rooks with bishops or knights', 'rooks and minor pieces are left'], qx: ['Queens with other pieces', 'queens are left with other pieces']}],
  ctr: ['The middle at move 12', {open: ['Open (two middle pawns or fewer)', 'the middle opens up'], closed: ['Closed (three or four)', 'the middle stays shut'], s: ['Over before move 12', '']}],
  cs: ['Your castling', {k: ['Kingside', 'you castle kingside'], q: ['Queenside', 'you castle queenside'], n: ["You didn't castle", "you don't castle"]}],
  cb: ['Both kings', {same: ['Same side', 'both kings castle on the same side'], opp: ['Opposite sides', 'the kings castle on opposite sides'], me: ['Only you castled', 'only you castle'], them: ['Only they castled', 'only they castle'], none: ['Neither castled', 'neither king castles']}],
  cw: ['When you castled', {e: ['By move 10', 'you castle by move 10'], m: ['Moves 11 to 20', 'you castle on moves 11 to 20'], l: ['After move 20', 'you castle after move 20'], n: ['Never', "you don't castle"]}],
  qn: ['The queens', {early: ['Off by move 20', 'the queens come off by move 20'], late: ['Off later', 'the queens come off after move 20'], on: ['Stayed on', 'the queens stay on']}],
  tr: ['Pieces left at move 20', {few: ['11 or more: few trades', 'the pieces stay on'], some: ['7 to 10', 'some pieces come off'], many: ['6 or fewer: many trades', 'most pieces come off by move 20'], s: ['Over before move 20', '']}],
  gam: ['Material in the first 15 moves', {down: ['A pawn or more down: a gambit', 'you give a pawn early'], up: ['A pawn or more up', 'you win a pawn early'], even: ['Level', 'the material stays level early']}],
  st: ['Pawns storming a king', {me: ['You stormed theirs', 'you storm their king'], them: ['They stormed yours', 'they storm your king'], both: ['Both', 'both sides storm the kings'], none: ['Neither', 'nobody storms a king']}],
  bp: ['The bishop pair', {me: ['Yours alone', 'you keep the bishop pair'], them: ['Theirs alone', 'they keep the bishop pair'], no: ['Neither, or both', '']}],
  mat: ['The material', {up: ['You got a piece ahead', 'you get a piece ahead'], down: ['You fell a piece behind', 'you fall a piece behind'], both: ['Both, at different times', 'the material swings both ways'], level: ['Never a piece apart', 'the material stays close']}],
  fd: ['First to drop material', {me: ['You', 'you drop material first'], them: ['They', 'they drop material first'], none: ['Nobody', 'nobody drops material']}],
  tt: ['Short of time', {yes: ['You were', 'you run short of time'], no: ["You weren't", "you don't run short of time"], nc: ['No clock in the game', '']}],
  ck: ['The clocks after move 25', {ahead: ['You had more time', 'you have more time after move 25'], level: ['About level', 'the clocks are level after move 25'], behind: ['You had less', 'you have less time after move 25'], s: ['Over before move 25', ''], nc: ['No clock in the game', '']}],
  tod: ['Time of day', {n: ['Night', 'you play at night'], m: ['Morning', 'you play in the morning'], a: ['Afternoon', 'you play in the afternoon'], e: ['Evening', 'you play in the evening'], u: ['Unknown', '']}],
  dow: ['Day of the week', {'1': ['Mon', 'you play on a Monday'], '2': ['Tue', 'you play on a Tuesday'], '3': ['Wed', 'you play on a Wednesday'], '4': ['Thu', 'you play on a Thursday'], '5': ['Fri', 'you play on a Friday'], '6': ['Sat', 'you play on a Saturday'], '0': ['Sun', 'you play on a Sunday']}],
  ses: ['Game of the session', {'1': ['The first', "it's your first game of a session"], '2': ['The second or third', "it's your second or third game in a row"], '4': ['The fourth or later', "you've already played three in a row"]}],
  aft: ['The game before', {f: ['None: a new session', ''], w: ['A win', "you've just won"], d: ['A draw', "you've just drawn"], l1: ['A loss', "you've just lost"], l2: ['Two losses or more in a row', "you've just lost twice in a row"]}]
};
// a line under a table's title where its rows need it
const XSUB = {ctr: 'The d- and e-pawns left on the board', tr: 'Queens, rooks, bishops and knights on the board', gam: 'For three moves running', st: 'Two pawn pushes or more at a king that has gone to a wing',
  bp: 'Two bishops against fewer, for six moves or more', mat: 'A piece is 3 points, counted when the position is quiet', fd: 'Two points or more, not won back at once', tt: 'Under a tenth of your starting time',
  ck: 'A tenth of the starting time either way is about level', tod: 'In your own time: the score, then the games', dow: 'The score, then the games', ses: 'A session: games less than half an hour apart', eg: 'The one it spent longest in', ph: 'The middlegame starts once the pieces are out, the endgame at six or fewer'};
const DASH_LAB = {centre: ['The middle', {open: 'Opens up', closed: 'Stays shut'}], castle: ['The kings', {'same side': 'Same side', 'opposite sides': 'Opposite sides', 'only me': 'Only you castle', none: 'You never castle'}],
  queens: ['The queens', {on: 'Stay on', 'off early': 'Come off early'}], length: ['The game', {short: 'Under 25 moves', middle: '25 to 45 moves', long: 'Past move 45'}],
  opponent: ['The opponent', {'higher rated': 'Rated above you', 'about level': 'About level', 'lower rated': 'Rated below you'}]};
const Dash = {
  filling: false, fp: null, ferr: '', _les: {}, _memo: null, held: false,
  /* ---- the book: which lesson a position belongs to, and a position by the moves that reach it */
  // the one lesson whose lines pass through a position ('' while several still share it: the first moves)
  lessonAt(s, node){
    let ix = this._les[s];
    if (!ix){ ix = this._les[s] = new Map(); for (const l of BOOKS[s].lines){ if (!LIDX[s][l.lesson]) continue; for (const i of l.n){ const c = ix.get(i); ix.set(i, c === undefined ? l.lesson : c === l.lesson ? c : ''); } } }
    return ix.get(node) || '';
  },
  pathOf(s, node){ const Nn = BOOKS[s].nodes, us = []; for (let i = node; Nn[i] && Nn[i].p !== null && Nn[i].p !== undefined; i = Nn[i].p) us.push(Nn[i].u); return us.reverse().join(' '); },
  nodeAt(s, path){ const Nn = BOOKS[s].nodes; let i = 0; for (const u of (path ? path.split(' ') : [])){ const c = (Nn[i].k || []).find(x => Nn[x].u === u); if (c === undefined) return -1; i = c; } return i; },
  // an opening kept under another variation of the same step (the push past, with the Exchange in play) counts for the
  // one in play: it is the same defence met. An opening of a system that isn't in play has no row.
  chKey(key){
    const [s, id] = key.split(':'), D = BOOKS[s]; if (!D) return null;
    if (D.chapters.some(c => c.id === id)) return key;
    const F = (D.full || D).chapters.find(c => c.id === id), P = F && F.slot && (D.packs || {})[F.slot]; if (!P || !slotOn(D, F.slot)) return null;
    const mine = P.packs[packOf(D, F.slot)] || [], theirs = P.packs[F.pack] || [];
    return mine.length === 1 && theirs.length === 1 ? s + ':' + mine[0] : null;
  },
  ch(s, id){ return BOOKS[s].chapters.find(c => c.id === id); },
  // the month an opening's system was switched in ('' when it never was): its own record starts after it
  since(key){ const [s, id] = key.split(':'), C = this.ch(s, id), t = C && C.slot && (Prog.d.sw || {})[C.slot]; return t ? Recap.key(t) : ''; },
  // another answer the library has for an opening's slot, when the opening is that slot's whole pack (a second step)
  alt(s, C){
    const D = BOOKS[s], P = C.slot && (D.packs || {})[C.slot]; if (!P || !P.within || (P.packs[C.pack] || []).length !== 1) return null;
    const K = CATALOG.find(x => x.slot === C.slot), ids = Object.keys(P.packs).filter(id => id !== C.pack); if (!K || !ids.length) return null;
    const o = K.opts.find(x => x.id === ids[0]); return o ? {slot: C.slot, id: o.id, name: o.name, feel: o.feel || ''} : null;
  },
  feel(C){ const K = CATALOG.find(x => x.slot === C.slot), o = K && K.opts.find(x => x.id === C.pack); return (o && o.feel) || ''; },

  /* ---- the months before the newest DASH_KEEP, as one summary */
  cut(){ return Recap.shift(Recap.key(Date.now()), -DASH_KEEP); },
  old(){ const o = Recap.on() && Recap.st().old; return o && o.a === Recap.aid() && o.v === DASH_V ? o : null; },
  newOld(aid){ const T = () => [0, 0, 0, 0]; return {v: DASH_V, a: aid, at: 0, from: '', to: '', all: T(), col: {w: T(), b: T()}, ch: {}, ls: {}, bk: {}, lks: [], per: [], inb: 0, bp: 0, me: 0, them: 0, early: 0, clock: 0, x: null}; },
  // one month into it: every sum, and a line for the charts [month, games, won, lost, drawn, rating at its end, time control, best rating]
  into(O, k, M){
    this.plus(O.all, M.all); this.plus(O.col.w, M.col.w); this.plus(O.col.b, M.col.b);
    for (const f of ['inb', 'bp', 'me', 'them', 'early', 'clock']) O[f] += M[f] || 0;
    for (const [key, c] of Object.entries(M.ch || {})) this.plus(O.ch[key] || (O.ch[key] = [0, 0, 0, 0, 0]), c);
    for (const [key, c] of Object.entries(M.ls || {})) this.plus(O.ls[key] || (O.ls[key] = [0, 0, 0, 0]), c);
    for (const f in (M.bk || {})) for (const b in M.bk[f]) this.plus((O.bk[f] = O.bk[f] || {})[b] || (O.bk[f][b] = [0, 0, 0, 0]), M.bk[f][b]);
    for (const x of (M.lks || [])){ const e = O.lks.find(y => y[0] === x[0] && y[1] === x[1] && y[2] === x[2]); if (e) for (let i = 3; i < 7; i++) e[i] += x[i]; else O.lks.push(x.slice()); }
    const rs = M.rs || []; if (M.all[0]) O.per.push([k, M.all[0], M.all[1], M.all[2], M.all[3], rs.length ? rs[rs.length - 1][1] : 0, M.tc || '', rs.length ? Math.max(...rs.map(r => r[1])) : 0]);
    // the kinds of game, in the order played (the streaks run across months): a month older than all of it goes first
    if (M.x) O.x = Insight.pack(O.from && k < O.from ? Insight.merge(M.x, O.x) : Insight.merge(O.x, M.x));
    if (!O.from || k < O.from) O.from = k; if (!O.to || k > O.to) O.to = k;
  },
  seal(O){ O.at = Date.now(); O.lks = O.lks.sort((a, b) => b[3] - a[3]).slice(0, 16); O.per.sort((a, b) => a[0] < b[0] ? -1 : 1); return O; },
  // a month that has grown old goes into the summary (once the whole history has been read, so it has all it needs)
  compact(){
    if (!Recap.on() || !this.full() || this.filling) return;
    const st = Recap.st(), cut = this.cut(), aid = Recap.aid(); let O = this.old(), did = false;
    for (const k of Object.keys(st.m).sort()){ const M = st.m[k]; if (k > cut || M.a !== aid || !M.fin) continue;
      if (!O) O = this.newOld(aid); if (!(O.from && k >= O.from && k <= O.to)) this.into(O, k, Recap.month(k)); delete st.m[k]; did = true; }
    if (did){ st.old = this.seal(O); Prog.save(); }
  },

  /* ---- the numbers */
  range(){ return ['12', '3'].includes(S.grange) ? S.grange : 'all'; },
  blank(src){ const T = () => [0, 0, 0, 0]; return {src, all: T(), col: {w: T(), b: T()}, ch: {}, own: {}, ls: {}, bk: {}, leaks: [], inb: 0, bp: 0, me: 0, them: 0, early: 0, clock: 0, per: [], tc: '', now: 0, peak: 0, pts: [], rts: [], x: null, xn: 0}; },
  // The ratings by time control, bullet first: [{tc, now, peak, pts: [[month, the rating at its end]], n}]. `now` is
  // the newest there is whatever the range, the best and the line are the range's. From the months' own ratings
  // (Recap.rated: every game the account played, bullet too); while those are still being read, the time control
  // played most stands in from the months' summaries (`one`).
  ratings(range, one){
    const h = Recap.on() ? Recap.st().rh : null, out = [], lo = !range || range === 'all' ? '' : Recap.shift(Recap.key(Date.now()), -(+range));
    if (h && h.a === Recap.aid()){ const ks = Object.keys(h.m || {}).sort();
      for (const tc of DASH_TCS){ const all = ks.filter(k => h.m[k][tc] && h.m[k][tc][0]); if (!all.length) continue;
        const inr = all.filter(k => k > lo);
        out.push({tc, now: h.m[all[all.length - 1]][tc][0], peak: Math.max(0, ...inr.map(k => h.m[k][tc][1] || h.m[k][tc][0])), pts: inr.map(k => [k, h.m[k][tc][0]]), n: inr.reduce((t, k) => t + (h.m[k][tc][2] || 0), 0)}); } }
    if (one && one.tc && one.now && (!out.some(r => r.tc === one.tc) || (one.pts.length > (out.find(r => r.tc === one.tc) || {pts: []}).pts.length && !(h && h.full)))){
      const i = out.findIndex(r => r.tc === one.tc), r = {tc: one.tc, now: one.now, peak: one.peak, pts: one.pts, n: one.n || 0}; if (i >= 0) out[i] = r; else out.push(r);
      out.sort((a, b) => DASH_TCS.indexOf(a.tc) - DASH_TCS.indexOf(b.tc)); }
    return out.filter(r => DASH_TCS.includes(r.tc));
  },
  plus(a, b){ for (let i = 0; i < b.length; i++) a[i] = (a[i] || 0) + (b[i] || 0); return a; },
  // the months, once they hold the whole history or more games than what there was before them (the profile the
  // playbook was made from, or the games the house book was built on): numbers never go down while the history is read
  source(){
    if (PERSONA === 'new') return 'none';                       // a visitor without games has no numbers (the house book's are the house player's)
    const back = PERSONA === 'ready' ? ((Product.me() || {}).P ? 'profile' : 'none') : 'book', ks = Recap.on() ? Recap.months() : [], O = this.old(), n = ks.reduce((s, k) => s + (O && O.from && k >= O.from && k <= O.to ? 0 : Recap.month(k).all[0]), O ? O.all[0] : 0);
    if (!n) return back; if (this.full()) return 'months';
    const st = s => BOOKS[s].stats || {}, had = back === 'profile' ? Product.me().P.n : back === 'book' ? (st('w').total || st('w').white || 0) + (st('b').total || 0) : 0;
    return n >= had ? 'months' : back;
  },
  fold(range){
    range = range || this.range(); const src = this.source(), key = src + range + (Recap.on() ? Object.keys(Recap.st().m).length + ':' + (this.fp ? this.fp.i : 0) : '');
    if (this._memo && this._memo.key === key && Date.now() - this._memo.t < 900) return this._memo.T;
    const T = src === 'months' ? this.fromMonths(range) : src === 'profile' ? this.fromProfile(Product.me().P) : src === 'book' ? this.fromBook() : this.blank('none');
    T.n = T.all[0]; T.range = src === 'months' ? range : 'all';
    // the deeper numbers stand only when they hold the same games as the rest (while the history is read again they don't)
    T.xn = T.x ? T.x.n : 0; if (T.xn !== T.n) T.x = null;
    T.leaks.sort((a, b) => b.n - a.n || b.l - a.l);
    this._memo = {key, t: Date.now(), T}; return T;
  },
  fromMonths(range){
    const T = this.blank('months'), cur = Recap.key(Date.now()), tcs = {}, lk = {};
    const O = this.old(), held = k => !!O && !!O.from && k >= O.from && k <= O.to;
    let ks = Recap.months().slice().reverse().filter(k => !held(k)); if (range !== 'all') ks = ks.filter(k => k > Recap.shift(cur, -(+range)));
    const Ms = ks.map(k => [k, Recap.month(k)]).filter(([, M]) => M.all[0]), was = range === 'all' && O ? O : null;
    for (const [, M] of Ms) if (M.tc) tcs[M.tc] = (tcs[M.tc] || 0) + M.all[0];
    if (was) for (const p of was.per) if (p[6]) tcs[p[6]] = (tcs[p[6]] || 0) + p[1];
    T.tc = Object.keys(tcs).sort((a, b) => tcs[b] - tcs[a])[0] || '';
    if (was){
      this.plus(T.all, was.all); this.plus(T.col.w, was.col.w); this.plus(T.col.b, was.col.b);
      for (const f of ['inb', 'bp', 'me', 'them', 'early', 'clock']) T[f] += was[f] || 0;
      // (a switched opening's own record starts after the switch: the old months are before it, or can't be told apart)
      for (const [key, c] of Object.entries(was.ch)){ const to = this.chKey(key); if (!to) continue; this.plus(T.ch[to] || (T.ch[to] = [0, 0, 0, 0, 0]), c); if (to === key && !this.since(to)) this.plus(T.own[to] || (T.own[to] = [0, 0, 0, 0, 0]), c); }
      for (const [key, c] of Object.entries(was.ls)){ const [s, id] = key.split(':'); if (LIDX[s] && LIDX[s][id]) this.plus(T.ls[key] || (T.ls[key] = [0, 0, 0, 0]), c); }
      for (const f in was.bk) for (const b in was.bk[f]) this.plus((T.bk[f] = T.bk[f] || {})[b] || (T.bk[f][b] = [0, 0, 0, 0]), was.bk[f][b]);
      for (const [s, path, uci, n, w, l, d] of was.lks) lk[s + '|' + path + '|' + uci] = {side: s, path, uci, n, w, l, d};
      T.x = was.x ? Insight.merge(was.x, null) : null; T.xgap = !was.x;
      for (const p of was.per){ T.per.push({k: p[0], all: p.slice(1, 5)}); if (p[6] === T.tc && p[5]){ T.pts.push([p[0], p[5]]); T.peak = Math.max(T.peak, p[7] || p[5]); } }
    }
    for (const [k, M] of Ms){
      this.plus(T.all, M.all); this.plus(T.col.w, M.col.w); this.plus(T.col.b, M.col.b);
      for (const f of ['inb', 'bp', 'me', 'them', 'early', 'clock']) T[f] += M[f] || 0;
      for (const [key, c] of Object.entries(M.ch)){ const to = this.chKey(key); if (!to) continue; this.plus(T.ch[to] || (T.ch[to] = [0, 0, 0, 0, 0]), c); if (to === key && k > this.since(to)) this.plus(T.own[to] || (T.own[to] = [0, 0, 0, 0, 0]), c); }
      for (const [key, c] of Object.entries(M.ls || {})){ const [s, id] = key.split(':'); if (LIDX[s] && LIDX[s][id]) this.plus(T.ls[key] || (T.ls[key] = [0, 0, 0, 0]), c); }
      for (const f in (M.bk || {})) for (const b in M.bk[f]) this.plus((T.bk[f] = T.bk[f] || {})[b] || (T.bk[f][b] = [0, 0, 0, 0]), M.bk[f][b]);
      for (const [s, path, uci, n, w, l, d] of (M.lks || [])){ const id = s + '|' + path + '|' + uci, e = lk[id] || (lk[id] = {side: s, path, uci, n: 0, w: 0, l: 0, d: 0}); e.n += n; e.w += w; e.l += l; e.d += d; }
      const mine = M.tc === T.tc && M.rs.length ? M.rs : null; if (mine){ T.pts.push([k, mine[mine.length - 1][1]]); T.peak = Math.max(T.peak, ...mine.map(r => r[1])); }
      if (M.best && M.best.oe && (!T.best || M.best.oe > T.best.oe)) T.best = Object.assign({k}, M.best);
      if (M.x && !T.xgap) T.x = Insight.merge(T.x, M.x); else T.xgap = true;
      T.per.push({k, all: M.all.slice()});
    }
    // the rating now is the newest there is, whatever the range
    const newest = Recap.months().map(k => Recap.month(k)).find(M => M.tc === T.tc && M.rs.length); T.now = newest ? newest.rs[newest.rs.length - 1][1] : T.pts.length ? T.pts[T.pts.length - 1][1] : 0;
    for (const e of Object.values(lk)){ const node = this.nodeAt(e.side, e.path); if (node < 0 || !Review.inBook(e.side).has(node)) continue; e.node = node; T.leaks.push(e); }
    if (T.xgap) T.x = null;
    T.rts = this.ratings(range, {tc: T.tc, now: T.now, peak: T.peak, pts: T.pts, n: tcs[T.tc] || 0});
    return T;
  },
  fromProfile(P){
    const T = this.blank('profile'), arr = t => t ? [t.n, t.w, t.l, t.d] : [0, 0, 0, 0], mon = {};
    T.all = arr(P.all); T.col = {w: arr(P.white.all), b: arr(P.black.all)}; T.tc = P.tc || ''; T.now = P.rating || 0; T.peak = P.peak || 0;
    for (const s of ['w', 'b']) for (const [id, t] of Object.entries((s === 'w' ? P.white : P.black).systems || {})){ const to = this.chKey(s + ':' + id); if (!to) continue;
      const c = [t.n, t.w, t.l, t.d, Math.round((t.depth || 0) * 2 * t.n)]; this.plus(T.ch[to] || (T.ch[to] = [0, 0, 0, 0, 0]), c); if (to === s + ':' + id) T.own[to] = c.slice(); }
    for (const g of (P.games || []).slice().reverse()){
      if (g.ch){ T.inb++; T.bp += g.bp || 0; if (g.by === 'me') T.me++; else if (g.by === 'opp') T.them++; const les = this.lessonAt(g.me, g.nd); if (les){ const t = T.ls[g.me + ':' + les] || (T.ls[g.me + ':' + les] = [0, 0, 0, 0]); t[0]++; t[g.r === 1 ? 1 : g.r === 0 ? 2 : 3]++; } }
      if (g.r === 0){ if (g.ot) T.clock++; else if (g.pl < 50) T.early++; }
      if (g.t){ const k = Recap.key(g.t), m = mon[k] || (mon[k] = {k, all: [0, 0, 0, 0], r: 0}); m.all[0]++; m.all[g.r === 1 ? 1 : g.r === 0 ? 2 : 3]++; if (g.tc === T.tc && g.e) m.r = g.e; }
    }
    T.per = Object.values(mon).sort((a, b) => a.k < b.k ? -1 : 1); T.pts = T.per.filter(m => m.r).map(m => [m.k, m.r]);
    for (const f of DASH_FACETS) if (P.buckets[f]){ T.bk[f] = {}; for (const b in P.buckets[f]) T.bk[f][b] = arr(P.buckets[f][b]); }
    T.leaks = (P.leaks || []).filter(L => BOOKS[L.side].nodes[L.node] && this.ch(L.side, L.ch)).map(L => ({side: L.side, node: L.node, uci: L.uci, n: L.n, w: L.w, l: L.l, d: L.d}));
    T.x = P.ins ? Insight.merge(P.ins, null) : null;            // (whole arrays: a sum is kept without its trailing zeros)
    for (const g of (P.games || [])) if (g.r === 1 && g.oe && (!T.best || g.oe > T.best.oe)) T.best = {opp: g.opp, oe: g.oe, k: g.t ? Recap.key(g.t) : ''};
    // the ratings by time control: the account's own months where they are read, else what the games it was made from say
    const by = {}; for (const g of (P.games || []).slice().reverse()){ if (!g.e || !g.tc || !g.t) continue; const o = by[g.tc] || (by[g.tc] = {tc: g.tc, now: 0, peak: 0, n: 0, mon: {}}); o.now = g.e; o.peak = Math.max(o.peak, g.e); o.n++; o.mon[Recap.key(g.t)] = g.e; }
    T.rts = this.ratings('all', null);
    for (const o of Object.values(by)) if (DASH_TCS.includes(o.tc) && !T.rts.some(r => r.tc === o.tc)) T.rts.push({tc: o.tc, now: o.now, peak: o.peak, n: o.n, pts: Object.keys(o.mon).sort().map(k => [k, o.mon[k]])});
    T.rts.sort((a, b) => DASH_TCS.indexOf(a.tc) - DASH_TCS.indexOf(b.tc));
    return T;
  },
  // the house playbook where its account can't be read: the games the book was built on
  fromBook(){
    const T = this.blank('book');
    for (const s of ['w', 'b']){ const st = BOOKS[s].stats || {}, c = [st.total || st.white || 0, st.wins || 0, st.losses || 0, st.draws || 0]; T.col[s] = c; this.plus(T.all, c);
      for (const C of BOOKS[s].chapters) if (C.stats && C.stats.n) T.ch[s + ':' + C.id] = T.own[s + ':' + C.id] = [C.stats.n, C.stats.w, C.stats.l, C.stats.d || 0, 0]; }
    return T;
  },
  score(t){ return t && t[0] ? Math.round((t[1] + t[3] / 2) / t[0] * 100) : 0; },
  depth(t){ return t && t[0] && t[4] ? Math.round(t[4] / t[0] / 2 * 10) / 10 : 0; },
  // an opening against the rest of its colour: 1 strong, -1 lacking, 0 neither (or too few games to say)
  mark(T, s, t){ if (!t || t[0] < DASH_MIN) return 0; const g = this.score(t) - this.score(T.col[s]); return g >= DASH_GAP ? 1 : g <= -DASH_GAP ? -1 : 0; },

  /* ---- the whole history: every month of the account not read yet, newest first, once (the website only) */
  // (the list of months at most once an hour: the two passes over the history ask for the same one; rread: the months
  // this visit has read, whose ratings are kept or have none to keep)
  rread: {},
  async months(a){ const id = a.site + ':' + a.user, now = Date.now(); if (!this._ar || this._ar.id !== id || now - this._ar.at > 36e5) this._ar = {id, at: now, ks: await this.archive(a)}; return this._ar.ks; },
  async archive(a){
    if (a.site === 'lichess'){
      const r = await fetch(`https://lichess.org/api/user/${encodeURIComponent(a.user.trim())}`); if (!r.ok) throw new Error('http ' + r.status);
      const t0 = (await r.json()).createdAt || Date.now(), out = []; for (let k = Recap.key(t0); k <= Recap.key(Date.now()); k = Recap.shift(k, 1)) out.push(k); return out;
    }
    const r = await fetch(`https://api.chess.com/pub/player/${encodeURIComponent(a.user.trim().toLowerCase())}/games/archives`); if (!r.ok) throw new Error('http ' + r.status);
    return ((await r.json()).archives || []).map(u => { const m = /(\d{4})\/(\d{2})$/.exec(u); return m ? m[1] + '-' + m[2] : ''; }).filter(Boolean).sort();
  },
  full(){ const f = Recap.st().full; return !!f && f.a === Recap.aid() && f.v === DASH_V; },
  async fill(){
    if (this.filling || this.held || !Recap.can() || Recap.busy || this.full() || this.ferr) return;
    const st = Recap.st(), a = Recap.acct(), aid = Recap.aid(), cur = Recap.key(Date.now()), cut = this.cut(); let O = this.old() || this.newOld(aid);
    this.filling = true; this.fp = {i: 0, n: 0, k: ''}; this.paint(true);
    const keep = () => { if (O.from) st.old = this.seal(O); Prog.save(); };
    try {
      // what is not kept yet: a month of the newest DASH_KEEP that is not final in its newest form, an older one the summary doesn't hold
      const todo = (await this.months(a)).filter(k => k < cur && (k > cut ? !((Recap.month(k) || {}).v >= DASH_V && Recap.month(k).fin) : !(O.from && k >= O.from && k <= O.to))).reverse(); this.fp.n = todo.length;
      for (const k of todo){
        this.fp.k = k; this.paint(true);
        const P = await Analyze.run(await Recap.read(a, k), a.user, {w: BOOKS.w.full, b: BOOKS.b.full}, null, packsNow()); this.rread[k] = 1;
        if (Recap.aid() !== aid) throw new Error('account changed');
        const M = Recap.sum(P, k); if (k > cut) st.m[k] = M; else { this.into(O, k, M); delete st.m[k]; }
        this.fp.i++; if (this.fp.i % 6 === 0){ keep(); this.paint(); }
      }
      st.full = {a: aid, at: Date.now(), v: DASH_V}; keep();
    } catch(e){ this.ferr = 'net'; if (this.fp.i) keep(); }
    this.filling = false; this.paint();
  },
  // The ratings by time control through the whole history (d.recap.rh). A month keeps its own as it is read, so a new
  // account has them all once its history is in; an account whose history was read before they were kept has its
  // months fetched once more, for the ratings alone (nothing is read again for its moves).
  async rfill(){
    if (this.rfilling || this.filling || this.held || this.rerr || !Recap.can() || Recap.busy) return;
    const a = Recap.acct(), aid = Recap.aid(); if (a.site !== 'chess.com' || Recap.rh().full) return;
    this.rfilling = true;
    try {
      const cur = Recap.key(Date.now()), todo = (await this.months(a)).filter(k => k < cur && !Recap.rh().m[k] && !this.rread[k]).reverse(); let i = 0;
      for (const k of todo){ await Recap.read(a, k); if (Recap.aid() !== aid) throw new Error('account changed'); if (++i % 12 === 0){ Prog.save(); this.paint(); } }
      const h = Recap.rh(); h.full = h.at = Date.now(); Prog.save();
    } catch(e){ this.rerr = 'net'; }
    this.rfilling = false; this.paint();
  },
  auto(){ this.compact(); if (!Recap.can()) return; Recap.auto(); if (!Recap.busy && !Recap.err && Recap.st().chk){ this.fill(); if (!this.filling && this.full()) this.rfill(); } },
  paint(soft){
    if (S.view !== 'games' || !['over', 'open'].includes(this.seg())) return;
    // (soft: the line that says what is being read, and its button; the page is drawn again only when its numbers changed)
    if (soft){ const w = document.getElementById('dWhen'), b = document.getElementById('dGo'), busy = Recap.busy || this.filling; if (w) w.textContent = this.whenText();
      if (b){ b.disabled = !!busy; b.textContent = busy ? 'Reading…' : 'Check now'; } return; }
    renderGames();
  },

  /* ---- the coach's read: at most three things, the worst first, each with what to do about it */
  advice(T){
    const out = [], sc = t => this.score(t), col = s => s === 'w' ? 'White' : 'Black', games = n => plural(n, 'game');
    if (T.n < 20) return out;
    const rows = []; for (const s of ['w', 'b']) for (const C of BOOKS[s].chapters){ const t = T.own[s + ':' + C.id]; if (t && t[0] >= DASH_MIN) rows.push({s, C, t, v: sc(t), gap: sc(T.col[s]) - sc(t), alt: this.alt(s, C)}); }
    rows.sort((a, b) => b.gap - a.gap);
    const nm = r => `${r.C.name} with ${col(r.s)}`, known = r => { const ls = chLines(r.s, r.C); return ls.length ? ` You know ${ls.filter(lineClean).length} of ${plural(ls.length, 'line')}.` : ''; };
    // far under the rest, with another answer in the library: the switch, and the drill beside it
    const far = rows.find(r => r.alt && r.t[0] >= DASH_FAR && r.gap >= DASH_FAR && r.v <= 42);
    if (far) out.push({tone: 'bad', id: 'far:' + far.s + ':' + far.C.id, h: `${nm(far)}: you score ${far.v}%`, p: `${games(far.t[0])}. Your other ${col(far.s)} openings score ${sc(T.col[far.s])}%. The library has another answer: ${lc(far.alt.name)}.`,
      go: [[`switch:${far.alt.slot}:${far.alt.id}`, 'Try the other line', 1], [`drillch:${far.s}:${far.C.id}`, 'Train this one']]});
    // the biggest leak outside the openings (the clock, a kind of endgame, a piece up and not won, after two losses)
    const deep = this.adviceDeep(T); if (deep[0]) out.push(deep[0]);
    // the kind of game that suits the player, when an opening in play goes the other way and the library has one that doesn't
    const O = (T.bk.centre || {}).open, K = (T.bk.centre || {}).closed, lean = O && K && O[0] >= 10 && K[0] >= 10 ? sc(O) - sc(K) : 0;
    if (!far && Math.abs(lean) >= 10){ const want = lean > 0 ? 'open' : 'closed', not = lean > 0 ? 'closed' : 'open';
      let hit = null; for (const s of ['w', 'b']) for (const C of BOOKS[s].chapters){ const a = this.alt(s, C); if (!hit && a && this.feel(C) === not && a.feel === want) hit = {s, C, a}; }
      if (hit) out.push({tone: 'warn', id: 'feel', h: lean > 0 ? 'Open games suit you' : 'Closed games suit you', p: `${sc(O)}% when the middle opens up, ${sc(K)}% when it stays shut. Your ${hit.C.name.split(':')[0]} ${want === 'open' ? 'locks the middle' : 'opens it'}; the library has a line that ${want === 'open' ? 'opens it' : 'keeps it shut'}.`,
        go: [[`switch:${hit.a.slot}:${hit.a.id}`, 'Try that line', 1]]}); }
    // lacking: the lines to drill
    for (const r of rows){ if (out.length >= 3 || out.filter(o => o.id.startsWith('low:')).length >= 2 || r === far || r.gap < DASH_GAP) continue;
      out.push({tone: 'warn', id: 'low:' + r.s + ':' + r.C.id, h: `${nm(r)}: you score ${r.v}%`, p: `${games(r.t[0])}, ${r.gap} points under your ${col(r.s)} average.${known(r)}`, go: [[`drillch:${r.s}:${r.C.id}`, 'Train these lines', 1], [`open:${r.s}:${r.C.id}`, 'Open it']]}); }
    // one line that costs points
    const line = this.lines(T, -1)[0];
    if (line && out.length < 3 && !out.some(o => o.id.endsWith(':' + line.s + ':' + line.ch))) out.push({tone: 'warn', id: 'line:' + line.id, h: `${line.title}: you score ${line.v}%`, p: `${line.chName} with ${col(line.s)}, ${games(line.t[0])}.`, go: [[`line:${line.s}:${line.main}`, 'Drill the line', 1]]});
    if (deep[1] && out.length < 3) out.push(deep[1]);
    // where the book is left most
    const L = T.leaks[0]; if (L && L.n >= 3 && out.length < 3) out.push({tone: 'info', id: 'leak', h: 'Where you leave your book most', leak: L});
    // and what goes well
    const best = rows.slice().sort((a, b) => a.gap - b.gap)[0]; if (best && best.gap <= -DASH_GAP && out.length < 3) out.push({tone: 'good', id: 'best', h: `Your best: ${nm(best)}, where you score ${best.v}%`, p: `${games(best.t[0])}, ${-best.gap} points over your ${col(best.s)} average.`, go: [[`open:${best.s}:${best.C.id}`, 'Open it']]});
    if (!out.length) out.push({tone: 'good', id: 'even', h: 'Nothing stands out', p: 'No opening is far under the others. Keep the daily five going.', go: [['drill', 'Go to Train']]});
    return out.slice(0, 3);
  },
  // what the deeper numbers say needs work, the costliest first: each card's cost is the points it loses in a hundred games
  adviceDeep(T){
    const X = T.x; if (!X || X.n < 30) return [];
    const out = [], N = X.n, avg = this.score(T.all), sc = t => this.score(t), at = (k, b) => this.at(X, k, b), games = n => plural(n, 'game');
    const tY = at('tt', 'yes'), tN = at('tt', 'no'), C = X.tb[0];
    if (C >= 20 && tY[0] >= 10 && tY[0] / C >= 0.15 && sc(tN) - sc(tY) >= 10)
      out.push({cost: (sc(tN) - sc(tY)) * tY[0] / N, tone: 'warn', id: 'x:tt', h: `Short of time in ${this.pct(tY[0], C)}% of your games`, p: `You score ${sc(tY)}% when your clock falls under a tenth, ${sc(tN)}% when it doesn't. Moves you know cost no time: the drill makes your book quick.`, go: [['drill', 'Train your book', 1]]});
    const up = at('mat', 'up'); if (up[0] >= 10 && sc(up) <= 78)
      out.push({cost: (90 - sc(up)) * up[0] / N, tone: 'warn', id: 'x:conv', h: `A piece up: you score ${sc(up)}%`, p: `${games(up[0])} where you got a piece ahead and never fell one behind: ${up[1]} won. Trade pieces, not pawns, and take it into an ending.`, go: [['endings', 'Practise endings', 1]]});
    for (const [b, unit, name] of [['rook', 'eg-rook', 'Rook endings'], ['pawn', 'eg-kp', 'King and pawn endings'], ['rm', 'eg-rook', 'Rooks with minor pieces'], ['minor', '', 'Bishop and knight endings'], ['queen', '', 'Queen endings']]){
      const t = at('eg', b); if (t[0] >= 8 && avg - sc(t) >= 10)
        out.push({cost: (avg - sc(t)) * t[0] / N, tone: 'warn', id: 'x:eg:' + b, h: `${name}: you score ${sc(t)}%`, p: `${games(t[0])} came down to one; your average is ${avg}%.`, go: [[unit && EG.unit(unit) ? 'egunit:' + unit : 'endings', unit && EG.unit(unit) ? `Open ${EG.unit(unit).title}` : 'Practise endings', 1]]}); }
    const l2 = at('aft', 'l2'); if (l2[0] >= 10 && avg - sc(l2) >= 10)
      out.push({cost: (avg - sc(l2)) * l2[0] / N, tone: 'warn', id: 'x:tilt', h: `After two losses in a row: you score ${sc(l2)}%`, p: `${games(l2[0])}; your average is ${avg}%. Stop after the second loss, or do today's five instead.`, go: [['daily', "Today's five", 1]]});
    for (const b of ['n', 'm', 'a', 'e']){ const t = at('tod', b); if (t[0] >= 15 && avg - sc(t) >= 10)
      out.push({cost: (avg - sc(t)) * t[0] / N, tone: 'info', id: 'x:tod:' + b, h: `${XK.tod[1][b][0]} games: you score ${sc(t)}%`, p: `${games(t[0])}; your average is ${avg}%.`}); }
    return out.filter(o => o.cost >= 1).sort((a, b) => b.cost - a.cost);
  },
  // the lessons with a record, the lowest scores first (dir -1) or the highest (1): the lines of the book in play only
  lines(T, dir){
    const out = [];
    for (const [key, t] of Object.entries(T.ls)){ if (t[0] < DASH_LINE) continue; const [s, id] = key.split(':'), L = LIDX[s][id]; if (!L) continue;
      const P = BOOKS[s].parts.find(p => p.id === L.part), C = P && this.ch(s, P.ch); if (!C) continue; const v = this.score(t), gap = this.score(T.col[s]) - v;
      if (dir < 0 ? gap >= 15 : gap <= -15) out.push({s, id, ch: C.id, chName: C.name, title: L.title, main: L.lines[0], t, v, gap}); }
    return out.sort((a, b) => dir < 0 ? b.gap - a.gap || b.t[0] - a.t[0] : a.gap - b.gap || b.t[0] - a.t[0]);
  },
  // the switch is never one tap: it opens where every switch is made, with the line picked and the username to type
  offer(slot, id){ Rep.open = true; Rep.ask = {slot, id}; Settings.open(); const i = document.getElementById('repName'); if (i){ i.scrollIntoView({block: 'center'}); i.focus(); } },

  /* ---- drawing */
  n(x){ return Number(x || 0).toLocaleString(); },
  // won, drawn, lost as one bar; the numbers are beside it in words wherever it is shown
  bar(t, cls){
    const [n, w, l, d] = t; if (!n) return `<span class="wdl ${cls || ''} none" aria-hidden="true"></span>`;
    return `<span class="wdl ${cls || ''}" role="img" aria-label="${w} won, ${d} drawn, ${l} lost">${w ? `<i class="w" style="flex:${w}"></i>` : ''}${d ? `<i class="d" style="flex:${d}"></i>` : ''}${l ? `<i class="l" style="flex:${l}"></i>` : ''}</span>`;
  },
  wld(t){ return `${this.n(t[1])} won · ${this.n(t[2])} lost${t[3] ? ` · ${this.n(t[3])} drawn` : ''}`; },
  mon(k, yr){ const [y, m] = k.split('-').map(Number); return new Date(Date.UTC(y, m - 1, 15)).toLocaleDateString(undefined, Object.assign({month: 'short', timeZone: 'UTC'}, yr ? {year: '2-digit'} : {})); },
  whenText(){
    const st = Recap.st(), a = Recap.acct(), site = a && a.site === 'lichess' ? 'Lichess' : 'chess.com';
    if (Recap.busy) return 'Reading your newest games…';
    if (this.filling) return this.fp && this.fp.n ? `Reading your history: ${Recap.name(this.fp.k, true)}, ${this.fp.i + 1} of ${plural(this.fp.n, 'month')}` : 'Reading your history…';
    if (Recap.err === 'missing') return `${site} doesn't know ${a.user}.`;
    if (Recap.err || this.ferr) return `${site} didn't answer. I'll try again after ${Recap.at(Recap.nextAt())}.`;
    return st.chk ? `Checked ${Recap.ago(st.chk)}.` : 'Not checked yet.';
  },
  statusHTML(T){
    const a = Recap.on() ? Recap.acct() : null;
    if (!a) return '';                                                                              // a playbook made from a file: there is nothing to read again
    const site = a.site === 'lichess' ? 'Lichess' : 'chess.com';
    if (!SITE) return `<section class="rcstat"><div><b>${T.src === 'book' ? 'The games your book was built on' : 'The games your playbook was made from'}</b><span>The website reads your whole history from ${site}.</span></div>${HOME ? `<a class="btn small" href="${HOME}#games" target="_blank" rel="noopener">Open the website</a>` : ''}</section>`;
    const busy = Recap.busy || this.filling;
    return `<section class="rcstat"><div><b>${site} · ${esc(a.user)}</b><span id="dWhen">${esc(this.whenText())}</span></div><button class="btn small" type="button" id="dGo" ${busy ? 'disabled' : ''}>${busy ? 'Reading…' : 'Check now'}</button></section>`;
  },
  rangeHTML(T){
    if (T.src !== 'months') return '';
    const R = this.range(); return `<div class="seg drange" role="group" aria-label="Which games">${[['all', 'All time'], ['12', '12 months'], ['3', '3 months']].map(([k, l]) => `<button type="button" data-drange="${k}" aria-pressed="${R === k}">${l}</button>`).join('')}</div>`;
  },
  tile(lab, val, sub){ return `<li><span class="rclab">${lab}</span><b class="tnum">${val}</b>${sub}</li>`; },
  // a line through the months: the rating at the end of each month it was played in
  lineHTML(T){
    const pts = T.pts; if (pts.length < 2) return `<p class="rcnone">${pts.length ? `One month of ${esc(T.tc)} games: ${pts[0][1]}.` : 'No rated games to draw.'}</p>`;
    const W = innerWidth < 620 ? 360 : 600, H = innerWidth < 620 ? 170 : 160, px = 36, py = 14, lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1])), pad = Math.max(8, Math.round((hi - lo) * 0.15));
    const y0 = lo - pad, y1 = hi + pad, X = i => px + i / Math.max(1, pts.length - 1) * (W - px - 10), Y = e => py + (1 - (e - y0) / (y1 - y0)) * (H - py * 2 - 8);
    const marks = [...new Set([0, Math.floor((pts.length - 1) / 2), pts.length - 1])], few = pts.length <= 36;
    return `<div class="rcchart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${XK.tc[1][T.tc] ? XK.tc[1][T.tc][0] + ' rating' : 'Rating'} from ${pts[0][1]} in ${Recap.name(pts[0][0], true)} to ${pts[pts.length - 1][1]} in ${Recap.name(pts[pts.length - 1][0], true)}">
      ${[y0 + pad, y1 - pad].map(v => `<line class="rcg" x1="${px}" x2="${W - 10}" y1="${Y(v)}" y2="${Y(v)}"/><text class="rcax" x="${px - 6}" y="${Y(v) + 4}" text-anchor="end">${v}</text>`).join('')}
      ${marks.map((i, j) => `<text class="rcax" x="${X(i)}" y="${H - 1}" text-anchor="${j === 0 ? 'start' : j === marks.length - 1 ? 'end' : 'middle'}">${this.mon(pts[i][0], true)}</text>`).join('')}
      <polyline class="rcl" points="${pts.map(([, e], i) => `${X(i).toFixed(1)},${Y(e).toFixed(1)}`).join(' ')}"/>
      ${pts.map(([k, e], i) => `${few || i === pts.length - 1 ? `<circle class="rcp${i === pts.length - 1 ? ' end' : ''}" cx="${X(i)}" cy="${Y(e)}" r="${few ? 4 : 5}"/>` : ''}<circle class="rch" cx="${X(i)}" cy="${Y(e)}" r="${Math.max(6, Math.min(14, (W - px) / pts.length / 2))}" data-tip="${this.mon(k, true)}: ${e}" tabindex="0"/>`).join('')}
      </svg><span class="rctip" hidden></span></div>`;
  },
  // a line with no axis along the foot of a rating's tile (stretched to the tile's width, its stroke kept as it is)
  sparkHTML(pts){
    if (!pts || pts.length < 2) return '';
    const v = pts.map(p => p[1]), lo = Math.min(...v), sp = Math.max(8, Math.max(...v) - lo), w = 120, h = 24;
    return `<svg class="dspark" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" aria-hidden="true"><polyline fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke" points="${v.map((x, i) => `${(i / (v.length - 1) * w).toFixed(1)},${(h - 3 - (x - lo) / sp * (h - 6)).toFixed(1)}`).join(' ')}"/></svg>`;
  },
  // The ratings: a tile for each time control the account has a rating in (bullet, blitz, rapid; classical on Lichess),
  // and the one picked drawn through the months under them. The tiles are the switch (S.grt; the time control played
  // most to start with).
  rtPick(T){ const R = T.rts; return R.find(r => r.tc === S.grt) || R.find(r => r.tc === T.tc) || R.slice().sort((a, b) => b.n - a.n)[0] || null; },
  rtHTML(T){
    const R = T.rts, pick = this.rtPick(T); if (!pick) return '';
    const nm = tc => XK.tc[1][tc] ? XK.tc[1][tc][0] : tc;
    const tile = r => `<button type="button" class="drt" data-drt="${r.tc}" aria-pressed="${r === pick}" aria-label="${nm(r.tc)} rating ${r.now}${r.peak > r.now ? `, best ${r.peak}` : ''}"><span class="drth"><i aria-hidden="true">${PIC['tc' + r.tc] || ''}</i>${nm(r.tc)}</span><b class="tnum">${r.now}</b><span class="rcsub">${r.peak > r.now ? `best ${r.peak}` : 'your best'}</span>${this.sparkHTML(r.pts)}</button>`;
    return `<section class="pcard drtc"><p class="kicker">${R.length > 1 ? 'Ratings' : nm(pick.tc) + ' rating'}</p><div class="drts n${R.length}" role="group" aria-label="Which rating">${R.map(tile).join('')}</div>
      ${this.lineHTML({pts: pick.pts, tc: pick.tc})}<p class="rcsub drtnote">${pick.n ? `${this.n(pick.n)} rated ${pick.n === 1 ? 'game' : 'games'}` : ''}${pick.tc === 'bullet' ? `${pick.n ? ' · ' : ''}not read for openings` : ''}</p></section>`;
  },
  // a bar a month: how many games, and a tap opens that month's recap
  barsHTML(T){
    const per = T.per.slice(-(innerWidth < 620 ? 12 : 24)); if (per.length < 2) return '';
    const W = innerWidth < 620 ? 360 : 600, H = 120, py = 6, base = H - 18, top = Math.max(...per.map(m => m.all[0])), slot = (W - 4) / per.length, bw = Math.max(4, Math.min(24, slot - 2));
    const marks = [...new Set([0, Math.floor((per.length - 1) / 2), per.length - 1])], can = Recap.on() && T.src === 'months';
    return `<div class="rcchart mbars"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Games a month, ${Recap.name(per[0].k, true)} to ${Recap.name(per[per.length - 1].k, true)}">
      <line class="rcg" x1="2" x2="${W - 2}" y1="${base}" y2="${base}"/>
      ${per.map((m, i) => { const h = Math.max(2, m.all[0] / top * (base - py)), x = 2 + i * slot + (slot - bw) / 2;
        return `<path class="mbar" d="M${x.toFixed(1)},${base} v${-(h - 3).toFixed(1)} q0,-3 3,-3 h${(bw - 6).toFixed(1)} q3,0 3,3 v${(h - 3).toFixed(1)} z"/><rect class="rch" x="${(2 + i * slot).toFixed(1)}" y="${py}" width="${slot.toFixed(1)}" height="${base - py}" data-tip="${this.mon(m.k, true)}: ${plural(m.all[0], 'game')}, ${this.score(m.all)}%" ${can ? `data-dmon="${m.k}"` : ''} tabindex="0"/>`; }).join('')}
      ${marks.map((i, j) => `<text class="rcax" x="${(2 + i * slot + slot / 2).toFixed(1)}" y="${H - 2}" text-anchor="${j === 0 ? 'start' : j === marks.length - 1 ? 'end' : 'middle'}">${this.mon(per[i].k, true)}</text>`).join('')}
      </svg><span class="rctip" hidden></span></div>`;
  },
  adviceHTML(T){
    const A = this.advice(T); if (!A.length) return `<section class="pcard dcoach"><div class="dch"><div class="cface">${knightSVG('think')}</div><p class="kicker">The coach's read</p></div><p class="rcnone">A few more games and I can say where the points go.</p></section>`;
    return `<section class="pcard dcoach"><div class="dch"><div class="cface">${knightSVG(A[0].tone === 'good' ? 'cheer' : 'think')}</div><p class="kicker">The coach's read</p></div>
      <div class="dadv">${A.map(a => `<article class="adv ${a.tone}"><h4>${esc(a.h)}</h4>${a.leak ? `<div class="leaks rcleak">${Product.leakHTML(a.leak, true)}</div>` : `<p>${esc(a.p)}</p>`}
        ${a.go ? `<div class="advgo">${a.go.map(([act, label, main]) => `<button type="button" class="btn small${main ? ' primary' : ''}" data-dact="${act}">${esc(label)}</button>`).join('')}</div>` : ''}</article>`).join('')}</div></section>`;
  },
  /* ---- the Overview below the coach's read. Every table splits the games one way, so its rows add up to all of them:
     how many games (and their share of all), won · drawn · lost, and the score (the share of the points: a win 1, a
     draw a half), coloured only when it is far from the average on enough games. */
  pct(a, b){ return b ? Math.round(a / b * 100) : 0; },
  cls(v, avg, n){ return n < XMIN ? 'few' : v - avg >= DASH_GAP ? 'up' : avg - v >= DASH_GAP ? 'dn' : ''; },
  wld3(t){ return `${this.n(t[1])} won${t[3] ? ` · ${this.n(t[3])} drawn` : ''} · ${this.n(t[2])} lost`; },
  // a line of parts that wraps between them and never inside one: the numbers are never cut short
  seps(s){ return s.split(' · ').map(p => `<span>${p}</span>`).join(' · '); },
  xhead(){ return `<div class="xr xhd" aria-hidden="true"><span></span><span>Games · share</span><span>Won · drawn · lost</span><span>Score</span></div>`; },
  xrow(lab, t, avg, N){
    const v = this.score(t);
    return `<div class="xr" role="row"><span class="xl" role="rowheader">${esc(lab)}</span><span class="xn tnum" role="cell"><b>${this.n(t[0])}</b><i>${this.pct(t[0], N)}%</i></span><span class="xw" role="cell">${this.bar(t)}<small class="tnum">${this.seps(this.wld3(t))}</small></span><b class="xs tnum ${this.cls(v, avg, t[0])}" role="cell">${v}%</b></div>`;
  },
  // one kind of game as a table (rows with no games add nothing and are left out); rows: [[label, t], ...] for the old shape
  xtable(X, k, avg, rows){
    const [title, lab] = XK[k], sub = XSUB[k], N = rows ? rows.reduce((a, r) => a + r[1][0], 0) : X.n;
    if (!rows){ const rs = Insight.rows(X, k); rows = Insight.F[k].map((b, i) => [lab[b][0], rs[i]]); }
    rows = rows.filter(r => r[1][0]); if (rows.length < 2) return '';
    return `<div class="xg"><p class="xgh">${esc(title)}${sub ? `<span>${esc(sub)}</span>` : ''}</p><div class="xt" role="table" aria-label="${esc(title)}">${rows.map(([l, t]) => this.xrow(l, t, avg, N)).join('')}</div></div>`;
  },
  // the headings over the columns, once over a part's tables
  xtables(parts){ parts = parts.filter(Boolean); return parts.length ? `<div class="xt xtop">${this.xhead()}</div>${parts.join('')}` : ''; },
  xsec(id, title, line, body){
    if (!body) return '';
    const o = (S.xsec || {})[id], open = o === undefined ? !PHONE.matches : o;
    return `<details class="pcard xsec" data-xsec="${id}" ${open ? 'open' : ''}><summary><b>${esc(title)}</b>${line ? `<span class="xhl">${esc(line)}</span>` : ''}</summary><div class="xbody">${body}</div></details>`;
  },
  at(X, k, b){ return Insight.rows(X, k)[Insight.F[k].indexOf(b)]; },
  // the sentence over a part: of its tables, the one whose rows are furthest apart, its best row and its worst (two rows
  // of one table: two kinds of game from different tables read as an odd pair)
  contrast(X, ks, avg){
    const min = Math.max(XMIN, Math.round(X.n * 0.05)); let top = null;
    for (const k of ks){ const rs = Insight.rows(X, k), c = [];
      Insight.F[k].forEach((b, i) => { const say = XK[k][1][b][1]; if (say && rs[i][0] >= min) c.push({v: this.score(rs[i]), say}); });
      if (c.length < 2) continue; c.sort((a, b) => b.v - a.v); const d = c[0].v - c[c.length - 1].v;
      if (!top || d > top.d) top = {d, hi: c[0], lo: c[c.length - 1]}; }
    if (!top) return '';
    return top.d < DASH_GAP ? 'Your score hardly moves with any of these.' : `You score ${top.hi.v}% when ${top.hi.say}, and ${top.lo.v}% when ${top.lo.say}.`;
  },
  // how the games ended: the decisive ones by how, the draws by why
  endHTML(X){
    const t = b => this.at(X, 'end', b), dec = [['m', 'Checkmate'], ['r', 'Resignation'], ['t', 'On time'], ['a', 'Abandoned']].map(([b, l]) => [l, t(b)]).filter(([, x]) => x[1] + x[2]);
    const dr = [['g', 'agreed'], ['p', 'by repetition'], ['s', 'by stalemate'], ['i', 'with too little to mate'], ['f', 'by the fifty-move rule'], ['o', 'other']].map(([b, l]) => [l, t(b)[3]]).filter(([, n]) => n);
    if (!dec.length) return '';
    return `<div class="xg"><p class="xgh">How the games were won and lost</p><div class="xt xends" role="table" aria-label="How the games were won and lost">${dec.map(([l, x]) => `<div class="xr" role="row"><span class="xl" role="rowheader">${l}</span><span class="xn tnum" role="cell"><b>${this.n(x[1] + x[2])}</b><i>${this.pct(x[1] + x[2], X.n)}%</i></span><span class="xw" role="cell">${this.bar([x[1] + x[2], x[1], x[2], 0])}<small class="tnum">${this.seps(`you won ${this.n(x[1])} · you lost ${this.n(x[2])}`)}</small></span><b class="xs"></b></div>`).join('')}</div>
      ${dr.length ? `<p class="xnote">Draws: ${dr.map(([l, n]) => `${this.n(n)} ${l}`).join(', ')}.</p>` : ''}</div>`;
  },
  // a share of a whole, in three parts (the phases): a bar each, the parts in a ramp of one colour, the numbers under it
  splitHTML(title, bars){
    bars = bars.filter(([, v]) => v.reduce((a, b) => a + b, 0) > 0); if (!bars.length) return '';
    const PH = ['Opening', 'Middlegame', 'Endgame'];
    return `<div class="xg"><p class="xgh">${esc(title)}</p><div class="xkey" aria-hidden="true">${PH.map((p, i) => `<span><i class="xp${i + 1}"></i>${p}</span>`).join('')}</div>
      ${bars.map(([lab, v]) => { const tot = v.reduce((a, b) => a + b, 0), sh = v.map(x => this.pct(x, tot));
        return `<div class="xsplit"><span class="xsl">${esc(lab)}</span><span class="xsb" role="img" aria-label="${esc(lab)}: ${PH.map((p, i) => `${p.toLowerCase()} ${sh[i]}%`).join(', ')}">${v.map((x, i) => x ? `<i class="xp${i + 1}" style="flex:${x}"></i>` : '').join('')}</span><span class="xsn tnum">${sh.join(' · ')}%</span></div>`; }).join('')}</div>`;
  },
  // two numbers side by side for each phase (you and them): a thin bar each, the value at its end
  pairHTML(title, rows, unit, sub){
    rows = rows.filter(r => r[1] !== null || r[2] !== null); if (!rows.length) return '';
    const top = Math.max(...rows.flatMap(r => [r[1] || 0, r[2] || 0]), 0.0001), f = v => v === null ? '–' : v >= 10 || !unit ? (Math.round(v * 10) / 10).toString() : v.toFixed(1);
    return `<div class="xg"><p class="xgh">${esc(title)}${sub ? `<span>${esc(sub)}</span>` : ''}</p><div class="xkey" aria-hidden="true"><span><i class="xyou"></i>You</span><span><i class="xthem"></i>Them</span></div><div class="xpairs">${rows.map(([lab, a, b]) =>
      `<div class="xpair"><span class="xsl">${esc(lab)}</span><span class="xpb"><span><i class="xyou" style="width:${a === null ? 0 : Math.max(1, a / top * 100)}%"></i><b class="tnum">${f(a)}${unit}</b></span><span><i class="xthem" style="width:${b === null ? 0 : Math.max(1, b / top * 100)}%"></i><b class="tnum">${f(b)}${unit}</b></span></span></div>`).join('')}</div></div>`;
  },
  // small tiles: a time of day or a day of the week each, its score and its games
  tilesHTML(X, k, avg, keep){
    const rs = Insight.rows(X, k), lab = XK[k][1], ts = Insight.F[k].map((b, i) => [b, rs[i]]).filter(([b, t]) => t[0] && (!keep || keep.includes(b))); if (ts.length < 2) return '';
    return `<div class="xg"><p class="xgh">${esc(XK[k][0])}${XSUB[k] ? `<span>${esc(XSUB[k])}</span>` : ''}</p><ul class="xtiles">${ts.map(([b, t]) => { const v = this.score(t);
      return `<li aria-label="${esc(lab[b][0])}: score ${v}%, ${plural(t[0], 'game')}"><span>${esc(lab[b][0])}</span><b class="tnum ${this.cls(v, avg, t[0])}">${v}%</b><small class="tnum">${this.n(t[0])}</small></li>`; }).join('')}</ul></div>`;
  },
  // each section of the Overview, from the sums (app/insight.js)
  deepHTML(T){
    const X = T.x; if (!X || X.n < 10) return '';
    const avg = this.score(T.all), N = X.n, sc = t => this.score(t), at = (k, b) => this.at(X, k, b), tab = k => this.xtable(X, k, avg), note = t => t ? `<p class="xnote">${t}</p>` : '';
    const per = (a, n, d = 1) => n ? Math.round(a / n * Math.pow(10, d)) / Math.pow(10, d) : 0, mv = ply => Math.round(ply / 2);
    const out = [];
    // results
    const bw = T.best && T.best.oe ? `Your best win: against ${esc(T.best.opp)}, rated ${T.best.oe}${T.best.k ? `, in ${Recap.name(T.best.k, true)}` : ''}.` : '';
    out.push(this.xsec('results', 'Results', this.contrast(X, ['col', 'tc', 'opp', 'len'], avg), this.xtables(['col', 'tc', 'opp', 'len'].map(tab)) + this.endHTML(X) + note(bw)));
    // style
    const sty = ['ctr', 'cs', 'cb', 'cw', 'qn', 'tr', 'gam', 'st', 'bp'];
    out.push(this.xsec('style', 'Your style', this.contrast(X, sty, avg), this.xtables(sty.map(tab))));
    // the phases
    const ph = Insight.rows(X, 'ph'), lost = ph.map(t => t[2]), L = lost.reduce((a, b) => a + b, 0), worst = lost.indexOf(Math.max(...lost));
    const egN = N - at('eg', 'none')[0], starts = X.phs[1] ? `The middlegame starts around move ${mv(X.phs[0] / X.phs[1])}${X.phs[3] ? `, the endgame around move ${mv(X.phs[2] / X.phs[3])}` : ''}. ${egN ? `${this.pct(egN, N)}% of your games reach an endgame.` : ''}` : '';
    out.push(this.xsec('phases', 'The phases', L >= 5 ? `${this.pct(lost[worst], L)}% of your losses end in the ${['opening', 'middlegame', 'endgame'][worst]}.` : '',
      this.xtables([tab('ph'), tab('eg')]) + note(starts) + (egN >= 5 ? `<p class="xgo"><button type="button" class="btn small" data-dact="endings">Practise endings</button></p>` : '')));
    // the clock
    const C = X.tb[0];
    if (C >= 10){
      const t = X.t, tY = at('tt', 'yes'), tS = this.pct(tY[0], C), secs = (a, n) => n ? a / n : null;
      const line = tY[0] >= 3 ? `You run short of time in ${tS}% of your games with a clock, and score ${sc(tY)}% in them.` : `You spend ${this.pct(t[0], t[0] + t[1] + t[2])}% of your time on the opening's ${this.pct(t[3], t[3] + t[4] + t[5])}% of your moves.`;
      const s1 = (a, n) => (n ? a / n : 0).toFixed(1), bk = X.bk[1] >= 10 && X.bk[3] >= 5 ? `In your book you take ${s1(X.bk[0], X.bk[1])} seconds a move; on your first move out of it, ${s1(X.bk[2], X.bk[3])}; after that, ${s1(X.bk[4], X.bk[5])}.` : '';
      const tail = [bk, tY[0] >= 3 ? `Your time trouble starts around move ${Math.round(X.tt[0] / tY[0])}. They run short in ${this.pct(X.tt[2], C)}% of games.` : '',
        `At the end you have ${Math.round(X.tb[1] / C / 10)}% of your clock left on average; they have ${Math.round(X.tb[2] / C / 10)}%.`, X.tt[3] ? `A long think (a tenth of your clock or more on one move): ${per(X.tt[3], C)} a game.` : ''].filter(Boolean);
      out.push(this.xsec('clock', 'The clock', line, this.splitHTML('Where your time goes', [['Your moves', [t[3], t[4], t[5]]], ['Your time', [t[0], t[1], t[2]]], ['Their time', [t[6], t[7], t[8]]]])
        + this.pairHTML('Seconds a move', [['Opening', secs(t[0], t[3]), secs(t[6], t[9])], ['Middlegame', secs(t[1], t[4]), secs(t[7], t[10])], ['Endgame', secs(t[2], t[5]), secs(t[8], t[11])]], ' s')
        + this.xtables([tab('tt'), tab('ck')]) + tail.map(note).join('')));
    }
    // the material
    const mf = at('fd', 'me'), tf = at('fd', 'them');
    out.push(this.xsec('material', 'Material', mf[0] >= 5 && tf[0] >= 5 ? `When you drop material first you score ${sc(mf)}%; when they do, ${sc(tf)}%.` : '',
      this.xtables([tab('mat'), tab('fd')]) + this.pairHTML('Material dropped, per ten games', [['Opening', X.dr[0] / N * 10, X.dr[3] / N * 10], ['Middlegame', X.dr[1] / N * 10, X.dr[4] / N * 10], ['Endgame', X.dr[2] / N * 10, X.dr[5] / N * 10]], '', 'Two points or more, not won back at once')));
    // when you play
    const sk = X.sk, runs = sk ? `Your longest winning streak: ${plural(sk.w, 'game')}; your longest losing streak: ${plural(sk.l, 'game')}.${sk.z[0] !== 0.5 && sk.z[1] >= 2 ? ` Right now: ${plural(sk.z[1], sk.z[0] === 1 ? 'win' : 'loss')} in a row.`.replace('losss', 'losses') : ''}` : '';
    out.push(this.xsec('habits', 'When you play', this.contrast(X, ['aft', 'ses', 'tod', 'dow'], avg), this.tilesHTML(X, 'tod', avg, ['n', 'm', 'a', 'e']) + this.tilesHTML(X, 'dow', avg) + this.xtables([tab('ses'), tab('aft')]) + note(runs)));
    // your moves
    const pc = X.pc, pm = pc.reduce((a, b) => a + b, 0), PN = ['Pawn', 'Knight', 'Bishop', 'Rook', 'Queen', 'King'], cc = X.cc;
    const mates = (arr, who) => { const tot = arr.reduce((a, b) => a + b, 0); return tot ? `${who} ${tot}: ${PN.map((p, i) => [p.toLowerCase(), arr[i]]).filter(x => x[1]).sort((a, b) => b[1] - a[1]).map(([p, n]) => `${n} with ${p === 'king' ? 'the king' : 'a ' + p}`).join(', ')}.` : ''; };
    const len = [[X.pl[0], at('col', 'w')[1] + at('col', 'b')[1]], [X.pl[1], at('col', 'w')[2] + at('col', 'b')[2]]];
    const facts = [mates(X.mt, 'Checkmates you gave'), mates(X.md, 'Checkmates you got'),
      X.cm[1] ? `You castle on move ${per(X.cm[0], X.cm[1], 0)} on average.` : '', len[0][1] && len[1][1] ? `Your wins take ${mv(len[0][0] / len[0][1])} moves on average, your losses ${mv(len[1][0] / len[1][1])}.` : '',
      X.ac[1] >= 5 ? `chess.com's accuracy, in the ${plural(X.ac[1], 'game')} you had it review: you ${per(X.ac[0], X.ac[1] * 10)}, them ${per(X.ac[2], Math.max(1, X.ac[3]) * 10)}.` : ''].filter(Boolean);
    out.push(this.xsec('moves', 'Your moves', cc[0] + cc[2] ? `You give ${per(cc[0], N)} checks a game; they give ${per(cc[2], N)}.` : '',
      (pm ? `<div class="xg"><p class="xgh">What you move<span>Your moves by piece</span></p><ul class="xbars">${PN.map((p, i) => `<li><span>${p}</span><span class="xbt"><i style="width:${this.pct(pc[i], Math.max(...pc))}%"></i></span><b class="tnum">${this.pct(pc[i], pm)}%</b></li>`).join('')}</ul></div>` : '')
      + this.pairHTML('A game, on average', [['Checks', cc[0] / N, cc[2] / N], ['Captures', cc[1] / N, cc[3] / N]], '') + facts.map(note).join('')));
    return `<div class="xsecs">${out.filter(Boolean).join('')}</div>`;
  },
  // the numbers an older record kept (before the history is read again): the same tables, the games none of them held
  // put in a row of their own so each still adds up
  xold(T){
    const B = T.bk || {}, avg = this.score(T.all), rest = ts => { const r = T.all.slice(); for (const t of ts) for (let i = 0; i < 4; i++) r[i] -= t ? t[i] : 0; return r; };
    const z = () => [0, 0, 0, 0], g = (f, k) => (B[f] || {})[k] || z();
    const parts = [
      B.centre && this.xtable(null, 'ctr', avg, [['Open (two centre pawns or fewer)', g('centre', 'open')], ['Closed (three or four)', g('centre', 'closed')], ['Over before move 12', rest([g('centre', 'open'), g('centre', 'closed')])]]),
      B.castle && this.xtable(null, 'cb', avg, [['Same side', g('castle', 'same side')], ['Opposite sides', g('castle', 'opposite sides')], ['Only you castled', g('castle', 'only me')], ["You didn't castle", g('castle', 'none')]]),
      B.queens && this.xtable(null, 'qn', avg, [['Off by move 20', g('queens', 'off early')], ['Stayed on, or came off later', g('queens', 'on')]]),
      B.length && this.xtable(null, 'len', avg, [['Under 25 moves', g('length', 'short')], ['25 to 45 moves', g('length', 'middle')], ['Past move 45', g('length', 'long')]]),
      B.opponent && this.xtable(null, 'opp', avg, [['Rated above you', g('opponent', 'higher rated')], ['About level', g('opponent', 'about level')], ['Rated below you', g('opponent', 'lower rated')], ['No rating', rest([g('opponent', 'higher rated'), g('opponent', 'about level'), g('opponent', 'lower rated')])]])];
    if (!parts.some(Boolean)) return '';            // (the book's own games keep only the record by colour: the card beside the coach has it)
    const body = this.xtables([T.col.w[0] && T.col.b[0] ? this.xtable(null, 'col', avg, [['White', T.col.w], ['Black', T.col.b]]) : '', ...parts]);
    return body ? `<div class="xsecs">${this.xsec('results', 'How your games go', Recap.on() && SITE && (this.filling || !this.full()) ? 'The rest comes once your whole history is read.' : '', body)}</div>` : '';
  },
  overHTML(){
    const T = this.fold(), top = this.statusHTML(T) + this.rangeHTML(T);
    // a playbook started without games: the account can be connected from here, and the playbook stays as it is
    const link = PERSONA === 'ready' && !Recap.on() && SITE && !(Product.me().P || {}).n ? `<div class="cta"><button class="btn primary" data-dact="connect">Connect your chess account</button></div>` : '';
    if (!T.n) return `${top}<section class="rcempty"><div class="cface">${knightSVG('think')}</div><div><h3>${Recap.busy || this.filling ? 'Reading your games…' : T.src === 'months' ? 'No games in this range' : 'No games yet'}</h3>${link}</div></section>`;
    const inb = T.inb ? Math.round(T.bp / T.inb / 2 * 10) / 10 : 0, first = T.me + T.them ? Math.round(T.me / (T.me + T.them) * 100) : 0;
    const tiles = `<ul class="rctiles dtiles ${T.inb ? 'n3' : ''}">
      ${this.tile('Games', this.n(T.n), `${this.bar(T.all)}<span class="rcsub">${this.wld3(T.all)}</span>`)}
      ${this.tile('Score', this.score(T.all) + '%', `<span class="rcsub">of the points: a win counts 1, a draw ½</span>`)}
      ${T.inb ? this.tile('Moves in the book', inb, `<span class="rcsub">${T.me + T.them ? `you're first to leave it in ${first}% of games` : 'on average, per game'}</span>`) : ''}</ul>`;
    const cols = `<section class="pcard dcol"><p class="kicker">By colour</p><ul class="dcols">${['w', 'b'].map(s => { const t = T.col[s]; return t[0] ? `<li><span class="dcn"><i class="sw ${s}" aria-hidden="true"></i>${s === 'w' ? 'White' : 'Black'}</span>${this.bar(t)}<b class="tnum">${this.score(t)}%</b><span class="rcsub">${this.n(t[0])} games · ${this.wld3(t)} · score ${this.score(t)}%</span></li>` : ''; }).join('')}</ul></section>`;
    const chart = this.rtHTML(T);
    const bars = this.barsHTML(T), right = chart + (bars ? `<section class="pcard"><p class="kicker">Games a month</p>${bars}</section>` : '');
    // with nothing to draw over time (the book's own games) the colours stand beside the coach's read
    return `${top}${tiles}<div class="dgrid">${this.adviceHTML(T)}${right ? `<div class="dstack">${right}</div>` : cols}</div>${T.x ? this.deepHTML(T) : this.xold(T)}`;
  },
  // one opening: its board, its name, how many games, the bar, the score, and the lines known
  rowHTML(T, s, C){
    const t = T.ch[s + ':' + C.id], ls = chLines(s, C), known = ls.filter(lineClean).length, m = this.mark(T, s, T.own[s + ':' + C.id]), since = this.since(s + ':' + C.id), own = T.own[s + ':' + C.id];
    const note = since && T.src === 'months' ? `<span class="onew">New line since ${Recap.name(since)}${own && own[0] ? `: ${plural(own[0], 'game')}, ${this.score(own)}%` : ''}</span>` : '';
    return `<button class="dop${t ? '' : ' unmet'}" type="button" data-ch="${C.id}">${chTileBoard(s, C)}<span class="onm"><b>${esc(C.name)}</b><span class="osub">${t ? `${plural(t[0], 'game')}${this.depth(t) ? ` · ${this.depth(t)} moves in the book` : ''}` : 'Not met in your games'}</span>${note}</span>
      ${t ? `<span class="orc"><span class="ogn tnum">${plural(t[0], 'game')}</span>${this.bar(t)}<span class="rcsub">${this.wld(t)}</span></span><b class="osc tnum ${m > 0 ? 'up' : m < 0 ? 'dn' : ''}">${this.score(t)}%</b>` : '<span class="orc"></span><b class="osc"></b>'}
      <span class="oknow" title="Lines you have played from memory without a slip"><span class="obar" aria-hidden="true"><i style="width:${ls.length ? Math.round(known / ls.length * 100) : 0}%"></i></span><span class="tnum">${known} of ${ls.length} lines</span></span>
      <span class="ogo" aria-hidden="true">${ICON.next}</span></button>`;
  },
  openHTML(){
    const T = this.fold();
    const side = s => { const cs = BOOKS[s].chapters.slice().sort((a, b) => ((T.ch[s + ':' + b.id] || [0])[0]) - ((T.ch[s + ':' + a.id] || [0])[0])), t = T.col[s];
      // what is left over belongs to no opening of the book in play: another first move, a system switched away from
      const rest = t.slice(0, 4); for (const C of cs){ const c = T.ch[s + ':' + C.id]; if (c) for (let i = 0; i < 4; i++) rest[i] -= c[i]; }
      const out = rest[0] > 0 && rest.every(x => x >= 0) ? `<div class="dop off"><span class="thumb" aria-hidden="true"></span><span class="onm"><b>Outside your book</b><span class="osub">${plural(rest[0], 'game')}</span></span><span class="orc"><span class="ogn tnum">${plural(rest[0], 'game')}</span>${this.bar(rest)}<span class="rcsub">${this.wld(rest)}</span></span><b class="osc tnum">${this.score(rest)}%</b><span class="oknow"></span><span class="ogo"></span></div>` : '';
      return `<section class="gside" data-bk="${s}"><p class="mcol"><i class="sw ${s}" aria-hidden="true"></i>${s === 'w' ? 'White' : 'Black'}${t[0] ? `<span class="mrec tnum">${this.n(t[0])} games · score ${this.score(t)}%</span>` : ''}</p>
        <div class="dops"><div class="dophd" aria-hidden="true"><span></span><span>Opening</span><span>Won · drawn · lost</span><span>Score</span><span>Lines you know</span><span></span></div>${cs.map(C => this.rowHTML(T, s, C)).join('')}${out}</div></section>`; };
    const weak = this.lines(T, -1).slice(0, 5), col = s => s === 'w' ? 'White' : 'Black';
    const work = weak.length ? `<section class="dsec"><p class="kicker">Lines to work on</p><div class="dlns">${weak.map(x => `<div class="dln"><span class="onm"><b>${esc(x.title)}</b><span class="osub">${esc(x.chName)} with ${col(x.s)} · ${plural(x.t[0], 'game')}</span></span><span class="orc">${this.bar(x.t)}<span class="rcsub">${this.wld3(x.t)}</span></span><b class="osc tnum dn">${x.v}%<small>score</small></b><button type="button" class="btn small" data-dact="line:${x.s}:${x.main}">Drill</button></div>`).join('')}</div></section>` : '';
    const lk = T.leaks.filter(L => L.n >= 2).slice(0, 4), leaks = lk.length ? `<section class="dsec"><p class="kicker">Where you leave your book</p><div class="leaks">${lk.map(L => Product.leakHTML(L, true)).join('')}</div></section>` : '';
    return `${this.rangeHTML(T)}${side('w')}${side('b')}${work}${leaks}`;
  },
  // the last three games, then what is kept from the older pages behind a fold each
  gamesHTML(){
    const fold = (id, title, n, inner) => inner ? `<details class="gfold" data-gfold="${id}" ${(S.gfold || {})[id] ? 'open' : ''}><summary><b>${title}</b><span class="tnum">${n}</span></summary><div class="gfin">${inner}</div></details>` : '';
    let more = '';
    if (PERSONA === 'ready' && (Product.me() || {}).P){
      const P = Product.me().P, cn = (s, id) => (BOOKS[s].chapters.find(c => c.id === id) || {}).name || '', games = P.games.slice(0, 40);
      more = fold('recent', 'Recent games', games.length, games.length ? `<div class="grows">${games.map(g => `<div class="grow"><span class="chip ${g.r === 1 ? 'win' : g.r === 0 ? 'loss' : 'draw'}">${g.r === 1 ? 'Won' : g.r === 0 ? 'Lost' : 'Draw'}</span><span class="grw"><b>${esc(g.opp)}</b>${g.oe ? ` <i>${g.oe}</i>` : ''}</span><span class="gch">${g.me === 'w' ? 'White' : 'Black'} · ${esc(g.ch ? cn(g.me, g.ch) || 'Outside your book' : 'Outside your book')}${g.ch ? ` · ${plural(Math.floor(g.bp / 2), 'move')} in the book` : ''}</span></div>`).join('')}</div>` : '')
        + `<p class="gnew"><button class="btn small" type="button" data-pgo="setup">Read my newer games</button></p>`;
    } else {
      const SD = ['w', 'b'], part = (s, inner) => inner ? `<section class="gside" data-bk="${s}">${colHead(s)}${inner}</section>` : '';
      const shots = Object.fromEntries(SD.map(s => [s, withBook(s, () => (DATA.insights || []).filter(I => I.puz === undefined ? LINES[I.game] : DATA.puzzles[I.puz]).map(shotTile))]));
      const nS = shots.w.length + shots.b.length, nG = BOOKS.w.games.length + BOOKS.b.games.length;
      more = fold('shots', 'Shots you missed', nS, nS ? SD.map(s => part(s, shots[s].length ? `<div class="mshots">${shots[s].join('')}</div>` : '')).join('') : '')
        + fold('reviews', 'Reviewed games', nG, nG ? SD.map(s => part(s, BOOKS[s].games.length ? `<div class="grevs">${withBook(s, () => DATA.games.map(gameRow).join(''))}</div>` : '')).join('') : '');
    }
    return `${Review.on() ? Review.html() : ''}${more}`;
  },
  seg(){ const g = S.gseg; return g === 'last' || g === 'shots' ? 'games' : g === 'leaks' ? 'open' : ['over', 'open', 'games', 'recap'].includes(g) ? (g === 'recap' && !Recap.on() ? 'over' : g) : 'over'; },
  render(){
    this._memo = null; S.gseg = this.seg(); const seg = S.gseg;
    const segs = [['over', 'Overview', undefined, 'Overview'], ['open', 'Your openings', BOOKS.w.chapters.length + BOOKS.b.chapters.length, 'Openings'], ['games', 'Games', undefined, 'Games']];
    if (Review.on()) segs[2][4] = seg !== 'games' && Review.fresh();
    if (Recap.on()) segs.push(['recap', 'Monthly recap', undefined, 'Recap']);
    const body = seg === 'open' ? this.openHTML() : seg === 'games' ? this.gamesHTML() : seg === 'recap' ? Recap.html() : this.overHTML();
    if (Recap.on()) segs[segs.length - 1][4] = Recap.fresh();      // after the body: opening a finished month marks it seen
    view.innerHTML = `${segHTML(segs, seg, 'gseg')}<div class="gbody dashb d-${seg}">${body}</div>`;
    this.wire(seg); this.auto(); if (Review.on()) Review.auto();
  },
  wire(seg){
    view.querySelectorAll('[data-gseg]').forEach(b => b.onclick = () => { S.gseg = b.dataset.gseg; renderGames(); });
    view.querySelectorAll('[data-drange]').forEach(b => b.onclick = () => { S.grange = b.dataset.drange; renderGames(); });
    view.querySelectorAll('[data-drt]').forEach(b => b.onclick = () => { if (S.grt === b.dataset.drt) return; S.grt = b.dataset.drt; renderGames(); const again = document.querySelector(`[data-drt="${S.grt}"]`); if (again) again.focus({preventScroll: true}); });
    view.querySelectorAll('[data-dact]').forEach(b => b.onclick = () => this.act(b.dataset.dact));
    view.querySelectorAll('[data-dmon]').forEach(b => { const go1 = () => { Recap.sel = b.dataset.dmon; S.gseg = 'recap'; renderGames(); pageTo(0); }; b.onclick = go1; b.onkeydown = e => { if (e.key === 'Enter') go1(); }; });
    view.querySelectorAll('[data-leak]').forEach(b => b.onclick = () => { const [s, line, kid] = b.dataset.leak.split(':'); useSide(s); openLine(line, Math.max(0, LINES[line].n.indexOf(+kid)), 'games'); });
    view.querySelectorAll('[data-puz]').forEach(b => b.onclick = () => { const sd = b.closest('[data-bk]').dataset.bk; if (sd !== SIDE) useSide(sd); startPuzzle(+b.dataset.puz); });
    view.querySelectorAll('[data-gfold]').forEach(d => d.addEventListener('toggle', () => { (S.gfold = S.gfold || {})[d.dataset.gfold] = d.open; }));
    view.querySelectorAll('[data-xsec]').forEach(d => d.addEventListener('toggle', () => { (S.xsec = S.xsec || {})[d.dataset.xsec] = d.open; }));
    view.querySelectorAll('[data-pgo]').forEach(b => b.onclick = () => { Product.msg = null; go(b.dataset.pgo); });
    const g = view.querySelector('#dGo'); if (g) g.onclick = () => { this.ferr = ''; Recap.reread(); Recap.check(); };
    if (seg === 'recap') Recap.wire(view); else this.tips(view);
    if (seg === 'games' && Review.on()) Review.wire(view);
  },
  // the word over a point of a chart, under the pointer or the keyboard's focus
  tips(root){
    root.querySelectorAll('.rcchart').forEach(c => { const tip = c.querySelector('.rctip'), show = e => { const t = e.target.closest('[data-tip]'); if (!t){ tip.hidden = true; return; }
        const r = c.getBoundingClientRect(), b = t.getBoundingClientRect(); tip.textContent = t.dataset.tip; tip.hidden = false; const w = tip.offsetWidth; tip.style.left = Math.min(r.width - w, Math.max(0, b.left - r.left + b.width / 2 - w / 2)) + 'px'; tip.style.top = Math.max(0, (c.classList.contains('mbars') ? 0 : b.top - r.top - 30)) + 'px'; };
      c.addEventListener('pointerover', show); c.addEventListener('focusin', show); c.addEventListener('pointerleave', () => tip.hidden = true); c.addEventListener('focusout', () => tip.hidden = true); });
  },
  act(a){
    const [k, x, y] = a.split(':');
    if (k === 'switch') return this.offer(x, y);
    if (k === 'drill') return go('drill');
    if (k === 'daily') return dailyGo();
    if (k === 'endings'){ S.egTab = 'prac'; return go('endings'); }
    if (k === 'egunit'){ if (EG.unit(x)) return EG.openUnit(x, 'home'); return go('endings'); }
    if (k === 'open'){ useSide(x); return setChapter(y, true); }
    if (k === 'line'){ useSide(x); if (LINES[y]) startDrillLine(y); return; }
    if (k === 'drillch') return Train.openChapter(x, y);       // the opening opened in Train, a spot at a time
    if (k === 'connect'){ Product.msg = null; return go('setup'); }   // a playbook started without games: connect the account now
  },

  /* ---- the same numbers on an opening's own page: its record under the hero's buttons, each lesson's on its card */
  heroHTML(s, C){
    const T = this.fold('all'), key = s + ':' + C.id, all = T.ch[key], own = T.own[key];
    // a line just switched to is not judged on the games before it: its own games once there are some, and until then
    // the games against this opening, said to be from before
    const fresh = T.src === 'months' && this.since(key), t = fresh && own && own[0] ? own : all; if (!t || !t[0]) return '';
    const m = fresh && t === all ? 0 : this.mark(T, s, own), word = t[0] === 1 ? 'game' : 'games';
    return `<div class="hrec"><span class="hrn"><b class="tnum">${this.n(t[0])}</b> ${fresh ? (t === all ? `${word} before this line` : `${word} with this line`) : word}</span>${this.bar(t)}<b class="osc tnum ${m > 0 ? 'up' : m < 0 ? 'dn' : ''}">${this.score(t)}%</b></div>`;
  },
  lessonRec(s, id){
    const T = this.fold('all'), t = T.ls[s + ':' + id]; if (!t || !t[0]) return '';
    const v = this.score(t), gap = t[0] >= DASH_LINE ? this.score(T.col[s]) - v : 0;
    return `<span class="lrec ${gap >= 15 ? 'dn' : gap <= -15 ? 'up' : ''}">${plural(t[0], 'game')} · ${v}%</span>`;
  }
};
