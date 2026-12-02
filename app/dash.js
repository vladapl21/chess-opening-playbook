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
  old(){ const o = Recap.on() && Recap.st().old; return o && o.a === Recap.aid() && o.v === 2 ? o : null; },
  newOld(aid){ const T = () => [0, 0, 0, 0]; return {v: 2, a: aid, at: 0, from: '', to: '', all: T(), col: {w: T(), b: T()}, ch: {}, ls: {}, bk: {}, lks: [], per: [], inb: 0, bp: 0, me: 0, them: 0, early: 0, clock: 0}; },
  // one month into it: every sum, and a line for the charts [month, games, won, lost, drawn, rating at its end, time control, best rating]
  into(O, k, M){
    this.plus(O.all, M.all); this.plus(O.col.w, M.col.w); this.plus(O.col.b, M.col.b);
    for (const f of ['inb', 'bp', 'me', 'them', 'early', 'clock']) O[f] += M[f] || 0;
    for (const [key, c] of Object.entries(M.ch || {})) this.plus(O.ch[key] || (O.ch[key] = [0, 0, 0, 0, 0]), c);
    for (const [key, c] of Object.entries(M.ls || {})) this.plus(O.ls[key] || (O.ls[key] = [0, 0, 0, 0]), c);
    for (const f in (M.bk || {})) for (const b in M.bk[f]) this.plus((O.bk[f] = O.bk[f] || {})[b] || (O.bk[f][b] = [0, 0, 0, 0]), M.bk[f][b]);
    for (const x of (M.lks || [])){ const e = O.lks.find(y => y[0] === x[0] && y[1] === x[1] && y[2] === x[2]); if (e) for (let i = 3; i < 7; i++) e[i] += x[i]; else O.lks.push(x.slice()); }
    const rs = M.rs || []; if (M.all[0]) O.per.push([k, M.all[0], M.all[1], M.all[2], M.all[3], rs.length ? rs[rs.length - 1][1] : 0, M.tc || '', rs.length ? Math.max(...rs.map(r => r[1])) : 0]);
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
  blank(src){ const T = () => [0, 0, 0, 0]; return {src, all: T(), col: {w: T(), b: T()}, ch: {}, own: {}, ls: {}, bk: {}, leaks: [], inb: 0, bp: 0, me: 0, them: 0, early: 0, clock: 0, per: [], tc: '', now: 0, peak: 0, pts: []}; },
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
      T.per.push({k, all: M.all.slice()});
    }
    // the rating now is the newest there is, whatever the range
    const newest = Recap.months().map(k => Recap.month(k)).find(M => M.tc === T.tc && M.rs.length); T.now = newest ? newest.rs[newest.rs.length - 1][1] : T.pts.length ? T.pts[T.pts.length - 1][1] : 0;
    for (const e of Object.values(lk)){ const node = this.nodeAt(e.side, e.path); if (node < 0 || !Review.inBook(e.side).has(node)) continue; e.node = node; T.leaks.push(e); }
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
  async archive(a){
    if (a.site === 'lichess'){
      const r = await fetch(`https://lichess.org/api/user/${encodeURIComponent(a.user.trim())}`); if (!r.ok) throw new Error('http ' + r.status);
      const t0 = (await r.json()).createdAt || Date.now(), out = []; for (let k = Recap.key(t0); k <= Recap.key(Date.now()); k = Recap.shift(k, 1)) out.push(k); return out;
    }
    const r = await fetch(`https://api.chess.com/pub/player/${encodeURIComponent(a.user.trim().toLowerCase())}/games/archives`); if (!r.ok) throw new Error('http ' + r.status);
    return ((await r.json()).archives || []).map(u => { const m = /(\d{4})\/(\d{2})$/.exec(u); return m ? m[1] + '-' + m[2] : ''; }).filter(Boolean).sort();
  },
  full(){ const f = Recap.st().full; return !!f && f.a === Recap.aid() && f.v === 2; },
  async fill(){
    if (this.filling || this.held || !Recap.can() || Recap.busy || this.full() || this.ferr) return;
    const st = Recap.st(), a = Recap.acct(), aid = Recap.aid(), cur = Recap.key(Date.now()), cut = this.cut(); let O = this.old() || this.newOld(aid);
    this.filling = true; this.fp = {i: 0, n: 0, k: ''}; this.paint(true);
    const keep = () => { if (O.from) st.old = this.seal(O); Prog.save(); };
    try {
      // what is not kept yet: a month of the newest DASH_KEEP that is not final in its newest form, an older one the summary doesn't hold
      const todo = (await this.archive(a)).filter(k => k < cur && (k > cut ? !((Recap.month(k) || {}).v >= 2 && Recap.month(k).fin) : !(O.from && k >= O.from && k <= O.to))).reverse(); this.fp.n = todo.length;
      for (const k of todo){
        this.fp.k = k; this.paint(true);
        const P = await Analyze.run(await Recap.read(a, k), a.user, {w: BOOKS.w.full, b: BOOKS.b.full}, null, packsNow());
        if (Recap.aid() !== aid) throw new Error('account changed');
        const M = Recap.sum(P, k); if (k > cut) st.m[k] = M; else { this.into(O, k, M); delete st.m[k]; }
        this.fp.i++; if (this.fp.i % 6 === 0){ keep(); this.paint(); }
      }
      st.full = {a: aid, at: Date.now(), v: 2}; keep();
    } catch(e){ this.ferr = 'net'; if (this.fp.i) keep(); }
    this.filling = false; this.paint();
  },
  auto(){ this.compact(); if (!Recap.can()) return; Recap.auto(); if (!Recap.busy && !Recap.err && Recap.st().chk) this.fill(); },
  paint(soft){
    if (S.view !== 'games' || !['over', 'open'].includes(this.seg())) return;
    if (soft){ const w = document.getElementById('dWhen'); if (w) w.textContent = this.whenText(); return; }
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
    if (far) out.push({tone: 'bad', id: 'far:' + far.s + ':' + far.C.id, h: `${nm(far)}: ${far.v}%`, p: `${games(far.t[0])}. Your other ${col(far.s)} openings score ${sc(T.col[far.s])}%. The library has another answer: ${lc(far.alt.name)}.`,
      go: [[`switch:${far.alt.slot}:${far.alt.id}`, 'Try the other line', 1], [`drillch:${far.s}:${far.C.id}`, 'Drill this one']]});
    // the kind of game that suits the player, when an opening in play goes the other way and the library has one that doesn't
    const O = (T.bk.centre || {}).open, K = (T.bk.centre || {}).closed, lean = O && K && O[0] >= 10 && K[0] >= 10 ? sc(O) - sc(K) : 0;
    if (!far && Math.abs(lean) >= 10){ const want = lean > 0 ? 'open' : 'closed', not = lean > 0 ? 'closed' : 'open';
      let hit = null; for (const s of ['w', 'b']) for (const C of BOOKS[s].chapters){ const a = this.alt(s, C); if (!hit && a && this.feel(C) === not && a.feel === want) hit = {s, C, a}; }
      if (hit) out.push({tone: 'warn', id: 'feel', h: lean > 0 ? 'Open games suit you' : 'Closed games suit you', p: `${sc(O)}% when the middle opens up, ${sc(K)}% when it stays shut. Your ${hit.C.name.split(':')[0]} ${want === 'open' ? 'locks the middle' : 'opens it'}; the library has a line that ${want === 'open' ? 'opens it' : 'keeps it shut'}.`,
        go: [[`switch:${hit.a.slot}:${hit.a.id}`, 'Try that line', 1]]}); }
    // lacking: the lines to drill
    for (const r of rows){ if (out.length >= 2 || r === far || r.gap < DASH_GAP) continue;
      out.push({tone: 'warn', id: 'low:' + r.s + ':' + r.C.id, h: `${nm(r)}: ${r.v}%`, p: `${games(r.t[0])}, ${r.gap} points under your ${col(r.s)} average.${known(r)}`, go: [[`drillch:${r.s}:${r.C.id}`, 'Drill these lines', 1], [`open:${r.s}:${r.C.id}`, 'Open it']]}); }
    // one line that costs points
    const line = this.lines(T, -1)[0];
    if (line && out.length < 3 && !out.some(o => o.id.endsWith(':' + line.s + ':' + line.ch))) out.push({tone: 'warn', id: 'line:' + line.id, h: `${line.title}: ${line.v}%`, p: `${line.chName} with ${col(line.s)}, ${games(line.t[0])}.`, go: [[`line:${line.s}:${line.main}`, 'Drill the line', 1]]});
    // where the book is left most
    const L = T.leaks[0]; if (L && L.n >= 3 && out.length < 3) out.push({tone: 'info', id: 'leak', h: 'Where you leave your book most', leak: L});
    // and what goes well
    const best = rows.slice().sort((a, b) => a.gap - b.gap)[0]; if (best && best.gap <= -DASH_GAP && out.length < 3) out.push({tone: 'good', id: 'best', h: `Your best: ${nm(best)}, ${best.v}%`, p: `${games(best.t[0])}, ${-best.gap} points over your ${col(best.s)} average.`, go: [[`open:${best.s}:${best.C.id}`, 'Open it']]});
    if (!out.length) out.push({tone: 'good', id: 'even', h: 'Nothing stands out', p: 'No opening is far under the others. Keep the daily five going.', go: [['drill', 'Go to Drill']]});
    return out;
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
    return `<div class="rcchart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Rating from ${pts[0][1]} in ${Recap.name(pts[0][0], true)} to ${pts[pts.length - 1][1]} in ${Recap.name(pts[pts.length - 1][0], true)}">
      ${[y0 + pad, y1 - pad].map(v => `<line class="rcg" x1="${px}" x2="${W - 10}" y1="${Y(v)}" y2="${Y(v)}"/><text class="rcax" x="${px - 6}" y="${Y(v) + 4}" text-anchor="end">${v}</text>`).join('')}
      ${marks.map((i, j) => `<text class="rcax" x="${X(i)}" y="${H - 1}" text-anchor="${j === 0 ? 'start' : j === marks.length - 1 ? 'end' : 'middle'}">${this.mon(pts[i][0], true)}</text>`).join('')}
      <polyline class="rcl" points="${pts.map(([, e], i) => `${X(i).toFixed(1)},${Y(e).toFixed(1)}`).join(' ')}"/>
      ${pts.map(([k, e], i) => `${few || i === pts.length - 1 ? `<circle class="rcp${i === pts.length - 1 ? ' end' : ''}" cx="${X(i)}" cy="${Y(e)}" r="${few ? 4 : 5}"/>` : ''}<circle class="rch" cx="${X(i)}" cy="${Y(e)}" r="${Math.max(6, Math.min(14, (W - px) / pts.length / 2))}" data-tip="${this.mon(k, true)}: ${e}" tabindex="0"/>`).join('')}
      </svg><span class="rctip" hidden></span></div>`;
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
  // a row of the kinds of game: its words, how many, the score as a meter
  facetHTML(T, cols){
    const avg = this.score(T.all), row = (lab, t) => { const v = this.score(t), d = v - avg; return `<li><span class="fcl">${esc(lab)}</span><span class="fcm" aria-hidden="true"><i class="${d >= DASH_GAP ? 'up' : d <= -DASH_GAP ? 'dn' : ''}" style="width:${v}%"></i></span><b class="tnum ${d >= DASH_GAP ? 'up' : d <= -DASH_GAP ? 'dn' : ''}">${v}%</b><span class="fcn tnum">${this.n(t[0])}</span></li>`; };
    const groups = DASH_FACETS.map(f => { const B = T.bk[f]; if (!B) return ''; const [head, lab] = DASH_LAB[f], rows = Object.keys(lab).filter(k => B[k] && B[k][0] >= Math.max(5, T.n * 0.03)); if (rows.length < 2) return '';
      return `<div class="facet"><p class="fch">${head}</p><ul>${rows.map(k => row(lab[k], B[k])).join('')}</ul></div>`; }).filter(Boolean);
    const lost = T.all[2], how = lost >= 8 && T.src !== 'book' ? `<div class="facet"><p class="fch">Your losses</p><ul>${[['Before move 25', T.early], ['On the clock', T.clock], ['Later', lost - T.early - T.clock]].filter(x => x[1] > 0).map(([lab, n]) => `<li><span class="fcl">${lab}</span><span class="fcm" aria-hidden="true"><i style="width:${Math.round(n / lost * 100)}%"></i></span><b class="tnum">${Math.round(n / lost * 100)}%</b><span class="fcn tnum">${this.n(n)}</span></li>`).join('')}</ul></div>` : '';
    if (!groups.length && !how) return '';
    // each colour leads the list where the page has charts beside the coach's read (without them the colours have a card there)
    const col = cols && T.col.w[0] && T.col.b[0] ? `<div class="facet"><p class="fch">Your colour</p><ul>${row('White', T.col.w)}${row('Black', T.col.b)}</ul></div>` : '';
    return `<section class="pcard dfac"><p class="kicker">How your games go</p><div class="facets">${col}${groups.join('')}${how}</div></section>`;
  },
  overHTML(){
    const T = this.fold(), top = this.statusHTML(T) + this.rangeHTML(T);
    if (!T.n) return `${top}<section class="rcempty"><div class="cface">${knightSVG('think')}</div><div><h3>${Recap.busy || this.filling ? 'Reading your games…' : T.src === 'months' ? 'No games in this range' : 'No games yet'}</h3></div></section>`;
    const inb = T.inb ? Math.round(T.bp / T.inb / 2 * 10) / 10 : 0, first = T.me + T.them ? Math.round(T.me / (T.me + T.them) * 100) : 0;
    const tiles = `<ul class="rctiles dtiles">
      ${this.tile('Games', this.n(T.n), `${this.bar(T.all)}<span class="rcsub">${this.wld(T.all)}</span>`)}
      ${this.tile('Score', this.score(T.all) + '%', `<span class="rcsub">${T.col.w[0] && T.col.b[0] ? `White ${this.score(T.col.w)}% · Black ${this.score(T.col.b)}%` : 'of the points'}</span>`)}
      ${T.now ? this.tile(`${T.tc ? T.tc[0].toUpperCase() + T.tc.slice(1) : ''} rating`, T.now, T.peak && T.peak > T.now ? `<span class="rcsub">best ${T.peak}</span>` : '<span class="rcsub">your best so far</span>') : ''}
      ${T.inb ? this.tile('Moves in the book', inb, `<span class="rcsub">${T.me + T.them ? `you leave it first in ${first}%` : 'on average, per game'}</span>`) : ''}</ul>`;
    const cols = `<section class="pcard dcol"><p class="kicker">By colour</p><ul class="dcols">${['w', 'b'].map(s => { const t = T.col[s]; return t[0] ? `<li><span class="dcn"><i class="sw ${s}" aria-hidden="true"></i>${s === 'w' ? 'White' : 'Black'}</span>${this.bar(t)}<b class="tnum">${this.score(t)}%</b><span class="rcsub">${this.n(t[0])} games · ${this.wld(t)}</span></li>` : ''; }).join('')}</ul></section>`;
    const chart = T.pts.length ? `<section class="pcard"><p class="kicker">${T.tc ? T.tc[0].toUpperCase() + T.tc.slice(1) + ' rating' : 'Rating'}</p>${this.lineHTML(T)}</section>` : '';
    const bars = this.barsHTML(T), right = chart + (bars ? `<section class="pcard"><p class="kicker">Games a month</p>${bars}</section>` : ''), fac = this.facetHTML(T, !!right);
    // with nothing to draw over time (the book's own games) the colours stand beside the coach's read; with the charts
    // there, they lead the list of how the games go
    return `${top}${tiles}<div class="dgrid">${this.adviceHTML(T)}${right ? `<div class="dstack">${right}</div>` : cols}</div>${fac}`;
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
      return `<section class="gside" data-bk="${s}"><p class="mcol"><i class="sw ${s}" aria-hidden="true"></i>${s === 'w' ? 'White' : 'Black'}${t[0] ? `<span class="mrec tnum">${this.n(t[0])} games · ${this.score(t)}%</span>` : ''}</p><div class="dops">${cs.map(C => this.rowHTML(T, s, C)).join('')}${out}</div></section>`; };
    const weak = this.lines(T, -1).slice(0, 5), col = s => s === 'w' ? 'White' : 'Black';
    const work = weak.length ? `<section class="dsec"><p class="kicker">Lines to work on</p><div class="dlns">${weak.map(x => `<div class="dln"><span class="onm"><b>${esc(x.title)}</b><span class="osub">${esc(x.chName)} with ${col(x.s)} · ${plural(x.t[0], 'game')}</span></span><span class="orc">${this.bar(x.t)}</span><b class="osc tnum dn">${x.v}%</b><button type="button" class="btn small" data-dact="line:${x.s}:${x.main}">Drill</button></div>`).join('')}</div></section>` : '';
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
    view.querySelectorAll('[data-dact]').forEach(b => b.onclick = () => this.act(b.dataset.dact));
    view.querySelectorAll('[data-dmon]').forEach(b => { const go1 = () => { Recap.sel = b.dataset.dmon; S.gseg = 'recap'; renderGames(); pageTo(0); }; b.onclick = go1; b.onkeydown = e => { if (e.key === 'Enter') go1(); }; });
    view.querySelectorAll('[data-leak]').forEach(b => b.onclick = () => { const [s, line, kid] = b.dataset.leak.split(':'); useSide(s); openLine(line, Math.max(0, LINES[line].n.indexOf(+kid)), 'games'); });
    view.querySelectorAll('[data-puz]').forEach(b => b.onclick = () => { const sd = b.closest('[data-bk]').dataset.bk; if (sd !== SIDE) useSide(sd); startPuzzle(+b.dataset.puz); });
    view.querySelectorAll('[data-gfold]').forEach(d => d.addEventListener('toggle', () => { (S.gfold = S.gfold || {})[d.dataset.gfold] = d.open; }));
    view.querySelectorAll('[data-pgo]').forEach(b => b.onclick = () => { Product.msg = null; go(b.dataset.pgo); });
    const g = view.querySelector('#dGo'); if (g) g.onclick = () => { this.ferr = ''; Recap.check(); };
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
    if (k === 'open'){ useSide(x); return setChapter(y, true); }
    if (k === 'line'){ useSide(x); if (LINES[y]) startDrillLine(y); return; }
    if (k === 'drillch'){ useSide(x); S.dfilter.ch = x + ':' + y; S.dmore = true; const nx = nextSmart(); if (nx) return startSmart(nx); return go('drill'); }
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
