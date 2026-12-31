/* ------------------------------------------------------------------ ENDINGS
   The Endings tab and the endings course (app/endings.js, inlined by assemble.py after product.js), for the house
   player and for a player with a playbook of their own (egOn). The tab has two parts (S.egTab): Learn, the course, and
   Practise, the endings to play. The course is the same eight units for both, each taught a step at a time (a step is
   watched, then played alone: EG.practice); the house player also has their own endings in the tab (kind `mine`, from
   a scan of the games: pipeline/scan_endings.py) and what those games add to a unit (EG.units). Every position, line
   and step's practice is built by pipeline/build_endings.py (EGD). A hint (EG.hint: first which piece, then the arrow)
   is there in every game and practice; a game or a step played with one doesn't count. Each position has a rating on the
   lichess puzzle scale (r), and the player gets the ones near their level (EG.level: their rating moved to that scale,
   with the Easier and Harder setting egl). King and queen, king and rook, and king and pawn against a lone king are
   judged by exact tables (EGT, pipeline/endtables.mjs); a lone king against two pieces by the rule that only a
   stalemate or a piece left to be taken throws the win away; everything else by the engine, which also plays the
   other side. Show me how plays a position's line (sol: the method's moves, the table's, Stockfish's or the solution
   of a position from a real game; else the engine's move by move) with the reason for each move (ex, EGD.why, or what
   the board shows). Progress is Prog.d.end (merged in mergeProg by egMerge): p, each position played as [runs, clean,
   last time, best stars]; u, each unit: l when its pictures were seen, a the steps done (time each), and q, from the
   time the course had checkpoints, the best [score, of, time] (a checkpoint passed still passes its unit). */
const EGD = dataOf('d-e'), EGT = dataOf('d-t');      // (the page's data blocks: template.html)
const EG_MATE = 99000;
const EG_HOUSE = 1160;      // the house player's chess.com blitz rating (their main account): the level their endings start from
function egOn(){ return !!EGD && typeof PERSONA !== 'undefined' && (PERSONA === 'house' || PERSONA === 'ready'); }
const egKey = fen => fen.split(' ').slice(0, 4).join(' ');
const egUci = m => m.from + m.to + (m.promotion || '');

// The exact tables: one byte per position, ((strong king * 64 + its piece) * 64 + lone king) * 2 + side to move (0: the
// stronger side), squares a1 = 0; 0 is a draw, anything else the distance in plies plus one.
const EGTB = {
  t: null, wait: null,
  load(){
    if (this.wait) return this.wait;
    const un = async b64 => { const raw = atob(b64), bin = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) bin[i] = raw.charCodeAt(i);      // (a plain loop: Uint8Array.from with a function for every character was many times slower)
      return new Uint8Array(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); };
    const go = EGT && typeof DecompressionStream === 'function' ? Promise.all(['kqk', 'krk', 'kpk'].map(k => un(EGT[k]))) : Promise.reject(new Error('no tables'));
    this.wait = go.then(([q, r, p]) => { this.t = {kqk: q, krk: r, kpk: p}; }, () => { this.t = null; });
    return this.wait;
  },
  // the value for the side to move: {w: 1 a win, 0 a draw, -1 a loss; d: plies to mate, or for king and pawn to the
  // promotion that wins}, or null when the position isn't one of the three
  probe(fen){
    if (!this.t) return null;
    const [pl, turn] = fen.split(' '), a = fenArr(pl);
    let wk = -1, bk = -1, x = -1, xp = '', n = 0;
    for (let i = 0; i < 64; i++){ const p = a[i]; if (!p) continue; n++; if (p === 'K') wk = i; else if (p === 'k') bk = i; else { x = i; xp = p; } }
    const name = n === 3 && {q: 'kqk', r: 'krk', p: 'kpk'}[xp.toLowerCase()]; if (!name) return null;
    const white = xp === xp.toUpperCase(), f = white ? 0 : 56;
    const stm = (turn === 'w') === white ? 0 : 1, v = this.t[name][((((white ? wk : bk) ^ f) * 64 + (x ^ f)) * 64 + ((white ? bk : wk) ^ f)) * 2 + stm];
    return v ? {w: stm ? -1 : 1, d: v - 1} : {w: 0, d: null};
  },
  // the value for the side that plays u, after it
  after(fen, u){
    const ch = new Chess(fen); if (!ch.move(uciObj(u))) return null;
    if (ch.in_checkmate()) return {w: 1, d: 0};
    if (ch.in_stalemate() || ch.insufficient_material()) return {w: 0, d: null};
    const r = this.probe(ch.fen()); return r && {w: -r.w, d: r.d};
  },
  each(fen, f){ let best = null; for (const m of new Chess(fen).moves({verbose: true})){ const u = egUci(m), r = this.after(fen, u); if (!r) continue; const k = f(m, r); if (k && (!best || cmpArr(k, best.k) > 0)) best = {k, u}; } return best && best.u; },
  // the quickest win, else a move that holds the draw (a capture first). A promotion that keeps the win is the goal of
  // king and pawn reached, so it comes first: its distance is the new queen's plies to mate, which can't be set against
  // the plies to the promotion of a king move (a king step beside the pawn on the seventh was picked for ever)
  best(fen){ return this.each(fen, (m, r) => r.w === 1 ? [2, m.promotion === 'q' ? 1 : 0, -r.d] : r.w === 0 ? [1, m.captured ? 1 : 0, 0] : [0, r.d, 0]); },
  // the other side's defence: a draw if there is one, else the longest loss, toward the middle
  defend(fen){ return this.each(fen, (m, r) => { const t = sqi(m.to), mid = -Math.max(Math.abs(3.5 - t % 8), Math.abs(3.5 - (t >> 3)));
    return r.w === 1 ? [3, -r.d, 0] : r.w === 0 ? [2, m.captured ? 1 : 0, mid] : [1, r.d, mid]; }); },
  // the attacking side in a drawn position: the move that leaves the defender the fewest moves that hold
  tricky(fen){ return this.each(fen, (m, r) => {
    if (r.w === 1) return [9, -r.d]; if (r.w < 0) return null;
    const ch = new Chess(fen); ch.move(uciObj(egUci(m))); const f2 = ch.fen();
    const holds = ch.moves({verbose: true}).filter(x => { const q = this.after(f2, egUci(x)); return q && q.w >= 0; }).length;
    return [1, -holds, m.piece === 'p' ? 1 : 0]; }) || this.defend(fen); }
};

// one search for the endings: the score for the side to move (a mate as +-(100000 - 100 n)) and the engine's line
function egSearch(fen, cb, depth = 18, ms = 700){
  const stm = fen.split(' ')[1] === 'w' ? 1 : -1;
  Engine.run({fen, multipv: 1, depth, ms, onDone: j => { const l = j.lines[0]; cb(l && l.pv && l.pv[0] ? {s: scoreNum(l.s) * stm, pv: l.pv} : null); }, onFail: () => cb(null)});
}
// a lone king with nothing to say: the move toward the middle
function egMid(fen){
  let best = null;
  for (const m of new Chess(fen).moves({verbose: true})){ const t = sqi(m.to), k = -Math.max(Math.abs(3.5 - t % 8), Math.abs(3.5 - (t >> 3))); if (!best || k > best.k) best = {k, u: egUci(m)}; }
  return best && best.u;
}

// The cage: the squares their king can stand on or walk to while your pieces stand still. It steps a king's step at a
// time onto squares your pieces neither stand on nor attack (through the king itself: backing away along the line
// it is checked on is no way out); its own square counts unless it is in check there. pipeline/method.py has the
// same cage (the build writes its size after every move of a step's line, and tests/cage_check.mjs holds the two to
// each other). Drawn on the board in the lines of a mate taught a step at a time, and wherever a player asks for it.
// EGC.next is its first ring alone: the squares their king could step to now (a mate taught by what each move takes
// from it, bishop and knight, draws those: the build writes their count as `ns`).
const EGC = {
  KD: [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]], ND: [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]],
  next(fen, strong){ return this.of(fen, strong, true); },
  of(fen, strong, one){
    const a = fenArr(fen.split(' ')[0]), mine = p => !!p && (p === p.toUpperCase()) === (strong === 'w');
    let k0 = -1; for (let i = 0; i < 64; i++) if (a[i] && a[i].toLowerCase() === 'k' && !mine(a[i])) k0 = i;
    if (k0 < 0) return [];
    a[k0] = null;
    const att = new Uint8Array(64), on = (f, r) => f >= 0 && f < 8 && r >= 0 && r < 8;
    const ray = (s, df, dr) => { let f = (s & 7) + df, r = (s >> 3) + dr; while (on(f, r)){ const t = r * 8 + f; att[t] = 1; if (a[t]) break; f += df; r += dr; } };
    const hop = (s, list) => { for (const [df, dr] of list){ const f = (s & 7) + df, r = (s >> 3) + dr; if (on(f, r)) att[r * 8 + f] = 1; } };
    for (let i = 0; i < 64; i++){ const p = a[i]; if (!mine(p)) continue; const t = p.toLowerCase();
      if (t === 'k') hop(i, this.KD); else if (t === 'n') hop(i, this.ND);
      else if (t === 'p') hop(i, strong === 'w' ? [[1, 1], [-1, 1]] : [[1, -1], [-1, -1]]);
      else { if (t !== 'b') for (const d of this.KD.slice(0, 4)) ray(i, d[0], d[1]); if (t !== 'r') for (const d of this.KD.slice(4)) ray(i, d[0], d[1]); } }
    const seen = new Set(att[k0] || one ? [] : [k0]), todo = [k0];
    while (todo.length){ const s = todo.pop();
      for (const [df, dr] of this.KD){ const f = (s & 7) + df, r = (s >> 3) + dr; if (!on(f, r)) continue; const t = r * 8 + f;
        if (t === k0 || seen.has(t) || att[t] || a[t]) continue; seen.add(t); if (!one) todo.push(t); } }
    return [...seen].map(sqn);
  },
  // the kinds it means something for: one king against pieces alone
  fits(K){ return !!K && ['kqk', 'krk', 'bare'].includes(K.how); }
};
const EG = {
  pick: (() => { try { return JSON.parse(localStorage.getItem('playbook-endings') || 'null'); } catch(e){ return null; } })(),
  last: null,
  kind: id => EGD.kinds.find(k => k.id === id),
  item: id => EGD.items.find(i => i.id === id),
  // The course as this player sees it. What the house player's own games add to a unit (its line under the title, a
  // picture after the unit's, a question on its last step) is that player's alone.
  units(){
    const h = typeof PERSONA !== 'undefined' && PERSONA === 'house', c = this._ul || (this._ul = {});
    const mine = U => { const t = U.mine.tries || [], al = U.along.slice();
      if (t.length && al.length){ const L = al[al.length - 1]; al[al.length - 1] = Object.assign({}, L, {tries: (L.tries || []).concat(t)}); }
      return Object.assign({}, U, {why: U.mine.why || U.why, slides: U.slides.concat(U.mine.slides || []), along: al}); };
    return c[h] || (c[h] = EGD.units.map(U => h && U.mine ? mine(U) : U));
  },
  unit(id){ return EGD && this.units().find(u => u.id === id); },
  rd(){ return Prog.d.end || {p: {}, u: {}}; },
  st(){ const d = Prog.d; d.end = d.end || {}; d.end.p = d.end.p || {}; d.end.u = d.end.u || {}; return d.end; },
  up(uid){ const u = this.st().u; return u[uid] || (u[uid] = {}); },
  pr(id){ return this.rd().p[id] || [0, 0, 0, 0]; },
  savePick(){ try { localStorage.setItem('playbook-endings', JSON.stringify(this.pick)); } catch(e){} },
  engineKind: K => K.how === 'engine' || K.how === 'mate',
  canPlay(K){ return !this.engineKind(K) || Engine.state !== 'failed'; },
  chosen(){ const ks = this.kindsOn().map(k => k.id), p = (this.pick || []).filter(k => ks.includes(k)); return p.length ? p : null; },
  // the kinds this player has: the house player's own endings are theirs alone
  kindsOn(){ return EGD.kinds.filter(k => k.id !== 'mine' || PERSONA === 'house'); },
  // a position's kind, with what the position itself says about its goal (a position from a real game may be a mate
  // to find, or a draw to hold, in a kind that is about winning)
  kindFor(it){ const K = this.kind(it.k); return it.goal || it.how ? Object.assign({}, K, it.goal ? {goal: it.goal} : {}, it.how ? {how: it.how} : {}) : K; },
  // the player's level on the lichess puzzle scale: the house player's rating, or what the player's own games show,
  // moved to that scale (chess.com ratings sit about 350 under it, lichess's about 50), and 150 a step for Easier and
  // Harder (the setting egl, from -3 to 3)
  level(){
    const me = typeof meOf === 'function' ? meOf(Prog.d) : null, P = me && me.P;
    const lich = ((me && me.src) || {}).site === 'lichess' || (P && P.site === 'lichess');
    const base = PERSONA !== 'house' && P && P.rating ? P.rating + (lich ? 50 : 350) : PERSONA === 'house' ? EG_HOUSE + 350 : 1300;
    return Math.round((base + 150 * (+SET.egl || 0)) / 10) * 10;
  },
  // the positions near the level: 250 under it to 300 over; where fewer than n are, the nearest ones (all of a kind
  // whose positions share one rating)
  dist(it){ const lo = this.level() - 250, hi = lo + 550; return it.r < lo ? lo - it.r : it.r > hi ? it.r - hi : 0; },
  near(list, n = 3){
    if (list.length <= n) return list;
    const cut = list.map(it => this.dist(it)).sort((a, b) => a - b)[n - 1];
    return list.filter(it => this.dist(it) <= cut);
  },
  // the positions a game can start from, each once, near the player's level: a unit's kinds; the kinds picked, each
  // with its positions nearest the level; or for Everything, the kinds that have positions at that level. (A unit's
  // whole line, the first ending its last step asks for, is not among them: whole() is that one.)
  pool(uid){
    const U = uid && this.unit(uid), pick = !U && this.chosen(), ks = U ? U.kinds : pick || this.kindsOn().map(k => k.id), seen = new Set();
    const all = EGD.items.filter(it => !it.whole && ks.includes(it.k) && this.canPlay(this.kindFor(it)) && !seen.has(it.fen) && seen.add(it.fen));
    if (U) return this.near(all);
    const by = {}; for (const it of all) (by[it.k] = by[it.k] || []).push(it);
    const fit = Object.keys(by).filter(k => by[k].some(it => !this.dist(it))), keep = pick || !fit.length ? Object.keys(by) : fit;
    return keep.flatMap(k => this.near(by[k]));
  },
  // the next position: a kind at random among those picked (each as likely as any other), and in it a position never
  // played, else the one played longest ago; never the one just played
  next(uid){
    const pool = this.pool(uid).filter(it => it.id !== this.last); if (!pool.length) return this.pool(uid)[0] || null;
    const ks = [...new Set(pool.map(it => it.k))], k = ks[Math.floor(Math.random() * ks.length)];
    return pool.filter(it => it.k === k).map(it => ({it, r: this.pr(it.id)})).sort((a, b) => (a.r[0] ? 1 : 0) - (b.r[0] ? 1 : 0) || a.r[2] - b.r[2])[0].it;
  },
  fen(D){ return D.kind === 'egq' ? (D.view || D.items[D.k].fen) : D.hist[D.hist.length - 1]; },
  legal(D){ const fen = this.fen(D); return new Chess(fen).moves({verbose: true}).map(egUci); },
  lastU(D){ return D.kind === 'egq' ? D.lastU : D.moves.length ? D.moves[D.moves.length - 1] : null; },
  cap(D){ return D.k.cap || (D.it.par ? D.it.par + 12 : 40); },
  goalText(D){ return this.goalOf(D.k, D.it); },
  goalOf(K, it){ K = it ? Object.assign({}, K, it.goal ? {goal: it.goal} : {}, it.how ? {how: it.how} : {}) : K;
    return K.goal === 'mate' && K.how === 'mate' && it.par ? `Mate in ${it.par}` : {mate: 'Mate them', queen: 'Queen the pawn', hold: 'Hold the draw', win: 'Win it'}[K.goal]; },
  // the line Show me how plays from the start, when the build worked one out; and while a game follows a real game's
  // solution, that game's reply
  solOf(it){ return it.sol && it.sol.length ? it.sol : null; },
  onSol(D){ const s = D.it.pz && this.solOf(D.it); return !!s && D.moves.every((u, k) => s[k] === u); },
  // their answer comes from the line while it is followed: a real game's own replies, and a unit's whole line whose
  // defence is the longest there is (def: bishop and knight; what was learnt a step at a time is what is met alone)
  lineReply(D){ const s = (D.it.pz || D.it.def) && this.solOf(D.it); return s && D.moves.every((u, k) => s[k] === u) ? s[D.moves.length] || null : null; },

  // ---- a game against the engine (and Play along, the same board with the green arrow)
  async start(id, o = {}){
    await EGTB.load();
    const it = this.item(id); if (!it) return;
    const K = this.kindFor(it);
    if (['kqk', 'krk', 'kpk'].includes(K.how) && !EGTB.t){ toast('This ending needs a newer browser.'); return; }
    this.last = id;
    S.egState = {kind: 'eg', id, it, k: K, me: it.me, near: !!it.ns, hist: [it.fen], moves: [], keys: [egKey(it.fen)], state: 'play', busy: false, sel: null, flash: null,
      hint: null, hl: 0, htext: '', hinted: false, msg: '', feed: '', tries: 0, slips: 0, mine: 0, unit: o.unit || null, tick: 0};
    S.view = 'endings'; render(); setHash(); pageTo(0, reduced ? 'auto' : 'smooth');
  },
  // a line of a unit to play along: the green arrow shows each of your moves, the other side's come by themselves
  async along(uid, k){
    await EGTB.load();
    const U = this.unit(uid), L = U && U.along[k]; if (!L) return;
    const it = {id: L.id, fen: L.fen, me: L.me, k: U.kinds[0]};
    S.egState = {kind: 'eg', guided: true, id: L.id, it, L, lk: k, cage: !!(L.cg || L.ns), near: !!L.ns, k: Object.assign({}, this.kind(U.kinds[0]), {goal: 'along'}), me: L.me, line: L.moves, ex: L.ex || '', hist: [L.fen], moves: [],
      keys: [egKey(L.fen)], state: 'play', busy: false, sel: null, flash: null, hint: L.moves[0], msg: '', feed: '', tries: 0, slips: 0, mine: 0, unit: uid, tick: 0};
    S.view = 'endings'; render(); setHash(); pageTo(0, reduced ? 'auto' : 'smooth');
  },
  // ---- a step played alone (its practice, prac: built by pipeline/build_endings.py): from where the step starts, or
  // a little earlier in the line when the step is short, with no arrow. Your moves are the step's, and the build judged
  // every other one at each of them (asks): a move as good as the step's is no slip, and the step's own move is played
  // in its place (the line goes on from there); a mate, or a draw that holds, ends it as the step's move would;
  // anything else is a slip, answered and taken back, and the second one on a move shows the arrow. A hint says which
  // piece and the step's rule, a second one shows the arrow. The step is done (u.a) once it is played without a hint.
  async practice(uid, k){
    await EGTB.load();
    const U = this.unit(uid), L = U && U.along[k], P = L && L.prac; if (!P) return;
    const it = {id: L.id + '-p', fen: P.fen, me: L.me, k: U.kinds[0]};
    S.egState = {kind: 'eg', prac: true, id: it.id, it, L, P, lk: k, cage: false, pcage: !!(L.cg || L.ns), near: !!L.ns, k: this.kind(U.kinds[0]), me: L.me, line: P.moves, hist: [P.fen], moves: [], keys: [egKey(P.fen)],
      state: 'play', busy: false, sel: null, flash: null, hint: null, msg: '', feed: '', good: '', tries: 0, slips: 0, hl: 0, htext: '', hinted: false, mine: 0, unit: uid, tick: 0};
    this.seen(L.id);
    S.view = 'endings'; render(); setHash(); pageTo(0, reduced ? 'auto' : 'smooth');
  },
  // the steps watched this visit: the unit's next action is then the step played alone
  seen(id){ (S.egSeen || (S.egSeen = new Set())).add(id); },
  pracTry(D, u, to){
    const i = D.moves.length, want = D.line[i], fen0 = this.fen(D);
    if (u === want) return this.pracGo(D, u);
    const [rep, why] = (D.P.asks[i >> 1] || {})[u] || [null, 'less'];
    if (why === 'mate' || why === 'held') return this.pracGo(D, u, '', true);
    if (why === 'less') return this.pracGo(D, want, `That works too. Here is the step's move: ${lc(wordsAt(fen0, want))}.`);
    // a slip: answered, taken back; the second one on this move shows the arrow
    if (D.tries === 0) D.slips++;
    D.tries++; D.flash = {sq: to, ok: false};
    const ch = new Chess(fen0); ch.move(uciObj(u));
    const said = rep ? `${OPP}: ${lc(wordsAt(ch.fen(), rep))}` : '';
    D.msg = {stale: 'Stalemate: a draw.', draw: said ? `${said}. That lets it go.` : 'That lets it go.', lose: `${said}. That loses.`, mated: `${said}: mate.`,
      slower: said ? `${said}. Still a mate, but a slower one.` : 'Still a mate, but a slower one.', out: said ? `${said}. Their king gets out of the box: a slower mate.` : 'Their king gets out of the box: a slower mate.'}[why] || '';
    D.good = ''; D.goodTag = ''; D.feed = ''; D.htext = '';
    const tag = this.tagAt(D, i >> 1); if (tag && D.msg) D.msg += ` The rule here: ${lc(tag)}.`;      // (a mate taught as a method: which of its rules the move is)
    if (D.tries >= 2){ D.hint = want; D.hinted = true; D.msg += ' Play the arrow\'s move.'; }
    renderDrillBoard(); renderDrillPanel();
    setTimeout(() => { if (S.drill === D && D.flash && !D.flash.ok){ D.flash = null; renderDrillBoard(); } }, 650);
  },
  // a move of the step's (u): yours, or the step's own in place of one as good (note says so); ends: it ends the ending
  pracGo(D, u, note = '', ends = false){
    const fen0 = this.fen(D), ch = new Chess(fen0); if (!ch.move(uciObj(u))) return;
    const fen1 = ch.fen(), t = ++D.tick, j = D.moves.length >> 1;
    D.hist.push(fen1); D.moves.push(u); D.keys.push(egKey(fen1));
    D.tries = 0; D.mine++; D.hint = null; D.hl = 0; D.htext = ''; D.flash = null; D.feed = ''; D.sel = null;
    D.msg = note; D.good = ends ? '' : D.P.say[j] || ''; D.goodTag = ends ? '' : this.tagAt(D, j);
    const slide = note ? {u, meta: {}} : undefined;                   // your own move lands at once; the step's, played for you, slides
    const r = ends ? null : D.line[D.moves.length];
    if (!r){ renderDrillBoard(slide); return this.pracDone(D); }
    D.busy = true; renderDrillBoard(slide); renderDrillPanel();
    this.reply(D, fen1, r, t);
  },
  pracDone(D, last){
    D.state = 'done'; D.busy = false; D.hint = null; D.res = 'done';
    if (!D.hinted){ const u = this.up(D.unit), a = u.a || (u.a = {}); if (!a[D.L.id]) a[D.L.id] = Date.now(); Prog.save(); }
    if (!D.hinted && !D.slips) Sound.play('done');
    render();
    if (last && last.u){ const el = document.getElementById('db'); if (el) animateMove(el.querySelector('svg'), last.u, {}, false); }
  },
  // ---- a hint, in a game or a step played alone: the first says which piece to move (and the rule of the step the
  // move belongs to, where there is one), the second shows the arrow. Either one means the game or the step doesn't
  // count: it has to be played once without.
  hint(D){
    if (!D || D.kind !== 'eg' || D.guided || D.state !== 'play' || D.busy || D.hint) return;
    const lv = (D.hl || 0) + 1;
    const put = u => {
      if (S.drill !== D || D.state !== 'play' || !u) return;
      D.hl = lv; D.hinted = true;
      if (lv >= 2){ D.hint = u; D.shown = true; }
      else { const p = new Chess(this.fen(D)).get(u.slice(0, 2)), rule = this.ruleAt(D), tag = this.tagAt(D, D.mine);
        D.htext = `${tag ? tag + ': m' : 'M'}ove your ${PIECE_NAME[p ? p.type : 'k']}.` + (rule ? ' ' + rule : ''); }
      renderDrillBoard(); renderDrillPanel();
    };
    if (D.prac) return put(D.line[D.moves.length]);
    this.bestFor(D, put);
  },
  // the move a hint gives: the line's while a game follows one (a unit's whole line, a real game's solution), else the
  // tables', else the engine's
  bestFor(D, cb){
    const fen = this.fen(D), s = this.solOf(D.it);
    if (s && s[D.moves.length] && D.moves.every((m, k) => s[k] === m)) return cb(s[D.moves.length]);
    if (EGTB.probe(fen)) return cb(EGTB.best(fen));
    if (Engine.state === 'failed') return cb(null);
    const t = D.tick; D.busy = true; renderDrillPanel();
    egSearch(fen, r => { if (S.drill !== D) return; D.busy = false; if (D.tick !== t){ renderDrillPanel(); return; } cb(r && r.pv[0]); }, 16, 900);
  },
  // the rule of the step a move belongs to: a step played alone's own; in a unit's whole line, followed so far, the step
  // of the move to play
  ruleAt(D){
    if (D.prac){      // a short step's practice starts in the steps before it: a move of those has its own step's rule
      const U = this.unit(D.unit), mine = L => Math.ceil(L.moves.length / 2), extra = D.P.asks.length - mine(D.L);
      if (!U || D.mine >= extra) return D.L.rule;
      let left = extra - D.mine, k = D.lk - 1;
      while (k > 0 && left > mine(U.along[k])){ left -= mine(U.along[k]); k--; }
      return (U.along[k] || D.L).rule;
    }
    const it = D.it, U = it.whole && this.unit(it.whole), s = this.solOf(it);
    if (!U || !it.at || !s || !D.moves.every((m, k) => s[k] === m)) return '';
    const L = U.along[it.at[Math.min(D.mine, it.at.length - 1)]]; return L ? L.rule : '';
  },
  // their king's squares on the board: all it can walk to, or (near: a mate taught by what each move takes from it) the
  // ones it can step to now
  squares(D, fen){ return D.near ? EGC.next(fen, D.me) : EGC.of(fen, D.me); },
  cageWords(D, n){ return `Their king can ${D.near ? 'step to' : 'reach'} <b class="tnum">${n}</b> ${n === 1 ? 'square' : 'squares'}`; },
  cageBtn(D){ return `<button class="btn small gcagebtn" id="egCage" type="button" aria-pressed="${!!S.egCage}">${S.egCage ? `Their king can ${D.near ? 'step to' : 'reach'} ${this.squares(D, this.fen(D)).length}` : 'Show their king\'s squares'}</button>`; },
  // What a line taught a step at a time may say beside its moves (bishop and knight does): tag, the rule each move of
  // yours follows; opp, why their king went where it went; show, the squares and arrows drawn with a move of yours.
  // From the step's line, its practice, or the unit's whole line while it is followed.
  notes(D){
    if (D.prac) return D.P;
    if (D.L && D.L.step) return D.L;
    const it = D.it, s = it && it.whole && this.solOf(it);
    return s && D.moves.every((m, k) => s[k] === m) ? it : null;
  },
  tagAt(D, k){ const M = this.notes(D); return (M && M.tag && M.tag[k]) || ''; },
  // why their king made the move it just made
  oppNote(D){ const M = this.notes(D), k = (D.moves.length >> 1) - 1; return (D.feed && M && M.opp && k >= 0 && M.opp[k]) || ''; },
  oppHTML: note => `<p class="gopp"><b>Their king</b>${esc(note)}</p>`,
  // what is drawn with the move the arrow shows (a step watched, Show me how)
  showAt(D){ const M = D.guided && D.state === 'play' && !D.busy && D.hint ? this.notes(D) : null; return (M && M.show && M.show[D.mine]) || null; },
  hintBtn(D){
    if (D.state !== 'play' || D.hint) return '';
    return `<button class="btn small eghint" id="egHint" type="button" ${D.busy ? 'disabled' : ''}>${D.hl ? 'Show the move' : 'Hint'}</button>`;
  },
  // Show me how: a position's line on the same board, the arrow showing each of your moves with why it is played (Play
  // it makes the move for you) and the other side's coming by themselves; where the build worked out no line, the
  // engine's move each turn. Nothing is recorded: Try it yourself starts the game.
  async show(id, o = {}){
    await EGTB.load();
    const it = this.item(id); if (!it) return;
    const K = this.kindFor(it), line = this.solOf(it);
    if (!line && Engine.state === 'failed'){ toast('Show me how needs the engine, and it couldn\'t start here.'); return; }
    this.last = id;
    S.egState = {kind: 'eg', guided: true, show: true, live: !line, cage: EGC.fits(K), near: !!it.ns, id, it, k: K, me: it.me, line, ex: line ? it.ex || '' : '', hist: [it.fen], moves: [], keys: [egKey(it.fen)],
      state: 'play', busy: false, sel: null, flash: null, hint: line ? line[0] : null, msg: '', feed: '', tries: 0, slips: 0, mine: 0, unit: o.unit || null, tick: 0};
    S.view = 'endings'; render(); setHash(); pageTo(0, reduced ? 'auto' : 'smooth');
    if (!line) this.liveHint(S.egState);
  },
  // the engine's move for you, where there is no line (the tables' where they know)
  liveHint(D){
    const t = ++D.tick, fen = this.fen(D), tb = EGTB.probe(fen); D.busy = true; D.hint = null; renderDrillPanel();
    const got = u => { if (S.drill !== D || D.tick !== t) return; D.busy = false; D.hint = u || null; if (!u) return this.finish(D, 'along'); renderDrillBoard(); renderDrillPanel(); };
    if (tb) return got(EGTB.best(fen));
    egSearch(fen, r => got(r && r.pv[0]), 18, 1500);
  },
  // why a move of yours is played: the build's reason for the line's move, else what the board shows it does
  whyOf(D, fen, u, k){
    if (D.L && D.L.say && D.L.say[k]) return D.L.say[k];
    if (D.it && D.it.say && D.it.say[k] && this.solOf(D.it) && D.moves.every((m, j) => D.it.sol[j] === m)) return D.it.say[k];      // a unit's whole line, followed
    const c = D.ex && D.ex[k], w = c && EGD.why && EGD.why[c]; if (w) return w;
    try { const x = typeof Ideas !== 'undefined' && Ideas.of(fen, u, {me: D.me}); return (x && x.lines && x.lines[0]) || ''; } catch(e){ return ''; }
  },
  tryMove(u, to){
    const D = S.drill; if (!D || D.busy || D.state !== 'play') return;
    if (D.kind === 'egq') return this.answer(D, u, to);
    if (D.guided) return this.guidedTry(D, u, to);
    if (D.prac) return this.pracTry(D, u, to);
    const fen0 = this.fen(D), ch = new Chess(fen0), mv = ch.move(uciObj(u)); if (!mv) return;
    const fen1 = ch.fen(), t = ++D.tick;
    D.sel = null; D.hint = null; D.hl = 0; D.htext = ''; D.flash = null; D.msg = ''; D.feed = ''; D.busy = true;
    D.hist.push(fen1); D.moves.push(u); D.keys.push(egKey(fen1));
    renderDrillBoard(); renderDrillPanel();                          // your move lands at once
    this.judge(D, fen1, mv, v => { if (S.drill !== D || D.tick !== t) return; v.ok ? this.accept(D, fen1, v, t) : this.slip(D, fen0, fen1, to, v, t); });
  },
  // is the move good? {ok, done: 'won' | 'held', reply: their move, why: what went wrong}
  judge(D, fen1, mv, cb){
    const goal = D.k.goal, hold = goal === 'hold', ch = new Chess(fen1), K = egKey(fen1);
    if (ch.in_checkmate()) return cb({ok: true, done: 'won'});
    if (ch.in_stalemate()) return cb(hold ? {ok: true, done: 'held'} : {ok: false, why: 'stale'});
    if (ch.insufficient_material()) return cb(hold ? {ok: true, done: 'held'} : {ok: false, why: 'nomat'});
    if (D.keys.filter(k => k === K).length >= 3) return cb(hold ? {ok: true, done: 'held'} : {ok: false, why: 'rep'});
    const queened = mv.flags.includes('p');
    // a position from a real game, its solution followed: the known answer, and the game's own reply
    if (D.it.pz && this.onSol(D)) return cb({ok: true, reply: D.it.sol[D.moves.length] || null});
    if (D.k.how === 'mate'){
      // a mate to find: the move has to keep a mate within the moves it should take (two more for a long one)
      return egSearch(fen1, r => {
        if (!r) return cb(Engine.state === 'failed' ? {ok: false, why: 'noeng'} : {ok: true, reply: egMid(fen1)});
        const s = -r.s, left = s >= EG_MATE ? Math.round((100000 - s) / 100) : null, par = D.it.par || 3;
        if (left === null) return cb({ok: false, why: 'nomate', reply: r.pv[0]});
        if (D.mine + 1 + left > par + (par > 3 ? 2 : 0)) return cb({ok: false, why: 'slower'});
        cb({ok: true, reply: r.pv[0]});
      }, 20, 1000);
    }
    if (D.k.how === 'bare'){
      const take = ch.moves({verbose: true}).find(m => m.captured);
      if (take) return cb({ok: false, why: 'drop', reply: egUci(take)});
      return egSearch(fen1, r => cb({ok: true, reply: r ? r.pv[0] : egMid(fen1)}), 12, 300);
    }
    const tb = EGTB.probe(fen1);
    if (tb){
      const mine = -tb.w;
      if (hold ? mine < 0 : mine <= 0) return cb({ok: false, why: mine < 0 ? 'lose' : 'draw', reply: tb.w > 0 ? EGTB.best(fen1) : EGTB.defend(fen1)});
      if ((goal === 'queen' && queened) || goal === 'win') return cb({ok: true, done: 'won'});
      return cb({ok: true, reply: tb.w < 0 ? EGTB.defend(fen1) : EGTB.tricky(fen1)});
    }
    egSearch(fen1, r => {
      if (!r) return cb(Engine.state === 'failed' ? {ok: false, why: 'noeng'} : {ok: true, reply: egMid(fen1)});
      const s = -r.s, keep = Math.min(200, (D.it.v || 400) / 2);    // from your side
      if (hold ? s <= -200 : s < keep) return cb({ok: false, why: s <= -EG_MATE ? 'mated' : s <= -200 ? 'lose' : 'draw', reply: r.pv[0]});
      // won: a pawn queened, their king left alone, or for an ending that started short of +8, the engine at +9
      const bare = !fen1.split(' ')[0].split('').some(c => D.me === 'w' ? 'pnbrq'.includes(c) : 'PNBRQ'.includes(c));
      if ((goal === 'queen' && queened) || (goal === 'win' && (queened || bare || ((D.it.v || 0) < 800 && s >= 900)))) return cb({ok: true, done: 'won'});
      cb({ok: true, reply: r.pv[0]});
    });
  },
  accept(D, fen1, v, t){
    D.tries = 0; D.mine++;
    if (v.done) return this.finish(D, v.done);
    if (D.k.goal === 'hold' && D.mine >= (D.it.hold || 10)) return this.finish(D, 'held');
    // a position from a real game is solved once its solution's moves are played, each one good
    if (D.it.pz && D.k.how !== 'mate' && D.mine >= Math.ceil(D.it.sol.length / 2)) return this.finish(D, 'won');
    if (D.mine >= this.cap(D)) return this.finish(D, 'slow');
    this.reply(D, fen1, this.lineReply(D) || v.reply, t);
  },
  // their move, after a moment, sliding in
  reply(D, fen1, r, t){
    setTimeout(() => {
      if (S.drill !== D || D.tick !== t) return;
      const ch = new Chess(fen1), m = r && ch.move(uciObj(r));
      if (!m){ D.busy = false; renderDrillPanel(); return; }
      const fen2 = ch.fen(); D.hist.push(fen2); D.moves.push(r); D.keys.push(egKey(fen2)); D.busy = false;
      D.feed = `${OPP}: ${lc(wordsAt(fen1, r))}`;
      if (D.prac){ if (D.moves.length >= D.line.length) return this.pracDone(D, {u: r}); renderDrillBoard({u: r, meta: {}}); renderDrillPanel(); return; }
      const hold = D.k.goal === 'hold';
      // (a line played along ends where it was written to end: a draw held a step at a time ends in stalemate, and that is its last move, not a result)
      const own = !D.guided || D.live;
      if (own && ch.in_checkmate()) return this.finish(D, 'lost', {u: r});
      if (own && (ch.in_stalemate() || ch.insufficient_material() || D.keys.filter(k => k === egKey(fen2)).length >= 3)) return this.finish(D, hold ? 'held' : 'drawn', {u: r});
      if (D.live){ renderDrillBoard({u: r, meta: {}}); return this.liveHint(D); }
      if (D.guided){ D.hint = D.line[D.moves.length] || null; if (!D.hint) return this.finish(D, 'along', {u: r}); }
      renderDrillBoard({u: r, meta: {}}); renderDrillPanel();
    }, D.guided ? PACE.along : PACE.opp);
  },
  slip(D, fen0, fen1, to, v, t){
    const mu = D.moves[D.moves.length - 1];
    D.hist.pop(); D.moves.pop(); D.keys.pop(); D.busy = false;
    if (v.why === 'noeng'){ D.msg = this.whyText(v, fen1); renderDrillBoard(); renderDrillPanel(); return; }
    // what the slip threw away, for the rating (Rating.ofEnding): a slower win costs half of what letting the result go does
    if (D.tries === 0){ D.slips++; (D.costs = D.costs || []).push({slower: .5, nomate: .8, lose: 1.4, mated: 1.4}[v.why] || 1); }
    else if (D.tries === 1 && D.costs && D.costs.length) D.costs[D.costs.length - 1] += .4;      // (the same move missed twice)
    D.tries++; D.flash = {sq: to, ok: false};
    D.msg = this.whyText(v, fen1); keepSaid(D, fen0, D.msg, typeof mu === 'string' ? mu : null);      // kept for a step back to this move once the ending is over
    renderDrillBoard(); renderDrillPanel();
    setTimeout(() => { if (S.drill === D && D.flash && !D.flash.ok){ D.flash = null; renderDrillBoard(); } }, 650);
    if (D.tries < 2) return;
    // the second miss: the arrow
    const hint = u => { if (S.drill !== D || D.tick !== t || !u) return; D.hint = u; D.shown = true; D.msg = 'Play the arrow\'s move.'; renderDrillBoard(); renderDrillPanel(); };
    const tb = EGTB.probe(fen0);
    if (tb) hint(EGTB.best(fen0)); else egSearch(fen0, r => hint(r && r.pv[0]), 16, 900);
  },
  // what a move that throws it away runs into, in a line
  whyText(v, fen1){
    const said = v.reply ? `${OPP}: ${lc(wordsAt(fen1, v.reply))}` : '';
    const map = {noeng: 'This ending needs the engine, and it couldn\'t start here.', stale: 'Stalemate: a draw.', nomat: 'Nothing left to mate with: a draw.', rep: 'Third time in this position: a draw.',
      drop: `${said}. That throws the win away.`, draw: `${said}. That lets the win go.`, lose: `${said}. That loses.`, mated: `${said}, with mate to follow.`,
      nomate: `${said}. The mate is gone.`, slower: 'Still a mate, but a slower one.'};
    return map[v.why] || '';
  },
  guidedTry(D, u, to){
    const want = D.live ? D.hint : D.line[D.moves.length];
    if (!want || u !== want){ D.flash = {sq: to, ok: false}; D.msg = 'Follow the green arrow.'; renderDrillBoard(); renderDrillPanel();
      setTimeout(() => { if (S.drill === D && D.flash && !D.flash.ok){ D.flash = null; D.msg = ''; renderDrillBoard(); renderDrillPanel(); } }, 700); return; }
    const fen0 = this.fen(D), ch = new Chess(fen0), mv = ch.move(uciObj(u)); const fen1 = ch.fen(), t = ++D.tick;
    D.hist.push(fen1); D.moves.push(u); D.keys.push(egKey(fen1)); D.flash = null; D.msg = ''; D.mine++;
    D.said = lc(wordsAt(fen0, u));
    if (D.live){
      // the engine's way: over when the ending is won (or held), else their reply and your next move
      D.busy = true; D.hint = null; renderDrillBoard(); renderDrillPanel();
      return this.judge(D, fen1, mv, v => { if (S.drill !== D || D.tick !== t) return;
        if (v.done || !v.reply || D.mine >= 30 || (D.k.goal === 'hold' && D.mine >= (D.it.hold || 10))) return this.finish(D, 'along');
        this.reply(D, fen1, v.reply, t); });
    }
    const r = D.line[D.moves.length];
    if (!r){ renderDrillBoard(); return this.finish(D, 'along'); }
    D.busy = true; D.hint = null; renderDrillBoard(); renderDrillPanel();
    this.reply(D, fen1, r, t);
  },
  // Play it: the arrow's move made for you
  playIt(D){ if (!D || !D.guided || D.busy || D.state !== 'play' || !D.hint) return; const u = D.hint; this.guidedTry(D, u, u.slice(2, 4)); },
  finish(D, res, last){
    if (D.show) res = 'along';                                       // Show me how records nothing
    D.state = 'done'; D.busy = false; D.res = res; D.hint = null;
    const won = res === 'won' || res === 'held', par = D.it.par, clean = won && !D.slips && !D.hinted;     // (a hint, like a slip, means it doesn't count)
    D.stars = !won || D.hinted ? 0 : D.slips ? (D.slips === 1 ? 2 : 1) : par ? (D.mine <= par + 2 ? 3 : D.mine <= par + 6 ? 2 : 1) : 3;
    if (res === 'along' && D.show){}
    else if (res === 'along' && D.L && D.L.step) this.seen(D.L.id);    // a step watched: it counts once it is played alone (EG.practice)
    else if (res === 'along'){ const u = this.up(D.unit), a = u.a || (u.a = {}); a[D.id] = Date.now(); Prog.save(); }
    else if (!D.tour){
      // (its last three runs as they were worth, the newest last: the ending rating reads them)
      const p = this.st().p, r = p[D.id] || [0, 0, 0, 0]; D.grade = Rating.ofEnding(D, won);
      p[D.id] = [r[0] + 1, r[1] + (clean ? 1 : 0), Date.now(), Math.max(r[3] || 0, D.stars), (r[4] || []).concat([Math.round(D.grade.g * 100)]).slice(-3)];
      const n = this.st().n || (this.st().n = [0, 0]); n[0]++; if (clean) n[1]++;
      Prog.save();
    }
    if (clean) Sound.play('done');
    render();
    if (last && last.u){ const el = document.getElementById('db'); if (el) animateMove(el.querySelector('svg'), last.u, {}, false); }
  },

  // ---- the board's panel
  panelHTML(D){
    if (D.kind === 'egq') return this.quizPanelHTML(D);
    if (D.prac) return this.pracPanelHTML(D);
    const K = D.k, U = D.unit && this.unit(D.unit);
    if (D.guided){
      const mine = D.line ? Math.ceil(D.line.length / 2) : 0, par = D.it.par;
      const bar = mine ? `<div class="progressbar" aria-hidden="true"><i style="width:${D.state === 'done' ? 100 : Math.round(D.mine / mine * 100)}%"></i></div>` : '';
      // a step of a mate taught a step at a time: its number and name, and its rule; the whole mate names the step
      // each move belongs to as it comes
      const L = D.L && D.L.name ? D.L : null, at = L && L.at ? L.at[Math.min(D.mine, L.at.length - 1)] : null;
      const cageN = D.cage && D.state !== 'done' ? this.squares(D, this.fen(D)).length : null;
      // (the rule comes after the move and its reason: on a phone the panel is under the board, and the move is what is read first)
      const rule = L ? `<p class="grule"><b>The step.</b> ${esc(L.step ? L.rule : L.rules[at])}</p>` : '';
      const head = L ? `<p class="kicker">${L.step ? `Step ${L.step[0]} of ${L.step[1]}` : `${esc(L.name)} · step ${at + 1} of ${L.steps.length}`}</p><h3>${esc(L.step ? L.name : L.steps[at])}</h3>${bar}`
        : `<p class="kicker">${D.show ? 'Show me how' : 'Play along'}</p><h3>${esc(D.show ? this.goalOf(K, D.it) : U ? U.title : K.name)}</h3>${bar}`
        + (D.show ? `<p class="egcount tnum">${plural(D.mine, 'move')}${par ? ` · par ${par}` : ''}</p>` : '');
      const cageLine = cageN !== null ? `<p class="gcage"><i aria-hidden="true"></i>${this.cageWords(D, cageN)}</p>` : '';
      if (D.state === 'done' && L && L.step && L.prac && !D.show)
        return `<div class="dpanel">${head}<div class="donebox"><h4>Now you</h4><p class="egsub">The same step, with no arrow.</p>
          <div class="lesson-actions"><button class="btn primary" id="egPrac">Your turn</button><button class="btn" id="egAgain">Watch it again</button></div>${stepQuiet(D) ? '' : '<div id="deng"></div>'}</div></div>`;
      if (D.state === 'done'){
        if (D.show) return `<div class="dpanel">${head}<div class="donebox"><h4>${par && D.mine <= par ? 'That\'s par' : 'That\'s how'}</h4>
          <div class="lesson-actions"><button class="btn primary" id="egTry">Try it yourself</button><button class="btn" id="egAgain">Again</button></div><div id="deng"></div></div></div>`;
        return `<div class="dpanel">${head}<div class="donebox"><h4>${L && !L.step ? `That is ${lc(L.name)}` : 'Played along'}</h4><div class="lesson-actions">${this.nextBtn(D)}<button class="btn" id="egAgain">Again</button></div><div id="deng"></div></div></div>`;
      }
      // (what their king did and why, then the rule your move follows, the move, and its reason)
      const my = !D.busy && D.hint, fen = this.fen(D), opp = this.oppNote(D), tag = my ? this.tagAt(D, D.mine) : '';
      const said = !D.feed ? '' : opp ? this.oppHTML(opp) : `<p class="gsaid">${esc(D.feed)}</p>`;
      const why = my ? this.whyOf(D, fen, D.hint, D.mine) : '', point = D.show && !D.moves.length && D.it.pt ? `<p class="gsaid">${esc(D.it.pt)}</p>` : '';
      return `<div class="dpanel">${head}<div class="coachnote gcoach" role="status"><div class="cntx">${point}${said}${my ? `<p class="gmove">${tag ? `${esc(tag)}<span class="sr">: ${esc(lc(wordsAt(fen, D.hint)))}</span>` : esc(wordsAt(fen, D.hint))}</p>${why ? `<p class="gwhy">${esc(why)}</p>` : ''}` : '<p class="gmove wait">&nbsp;</p>'}${D.msg ? `<p class="gwarn">${esc(D.msg)}</p>` : ''}</div></div>${cageLine}${rule}
        ${D.show && my ? '<div class="lesson-actions"><button class="btn" id="egPlayIt">Play it</button></div>' : ''}</div>`;
    }
    const par = D.it.par, cnt = K.goal === 'hold' ? `<div class="progressbar" aria-hidden="true"><i style="width:${Math.round(Math.min(1, D.mine / (D.it.hold || 10)) * 100)}%"></i></div><p class="egcount tnum">${D.mine} of ${D.it.hold || 10} moves held</p>`
      : K.how === 'mate' ? '' : `<p class="egcount tnum">${D.mine} ${D.mine === 1 ? 'move' : 'moves'}${par ? ` · par ${par}` : ''}</p>`;
    const head = `<p class="kicker">${esc(K.name)}${D.it.src ? ' · vs ' + esc(D.it.src.split(' ').slice(1).join(' ')) : U && U.title !== K.name ? ' · ' + esc(U.title) : ''}</p><h3>${this.goalText(D)}</h3>${cnt}`;
    if (D.state === 'done') return `<div class="dpanel">${head}${this.doneBox(D)}</div>`;
    const status = 'Your move';
    // their king's squares, for the asking: the same cage the step-by-step lines draw
    const cg = EGC.fits(K) ? this.cageBtn(D) : '';
    return `<div class="dpanel">${head}<div class="status ${D.busy ? 'wait' : ''} ${D.tries ? 'bad' : ''}"><span class="bub"></span>${status}</div>
      <p class="feedback">${D.msg ? esc(D.msg) : D.feed ? esc(D.feed) : '&nbsp;'}</p>${D.htext ? `<p class="eghtext">${esc(D.htext)}</p>` : ''}
      <div class="egacts">${this.hintBtn(D)}${cg}</div></div>`;
  },
  // a step played alone: the step's name and how far it has got; after each move of yours the step's reason for it, and
  // their reply; a hint, a slip's answer; at the end, done (or played with a hint, and so to be played again)
  pracPanelHTML(D){
    const L = D.L, n = D.P.asks.length, mineT = !!(L.tries && L.tries.length);
    const head = `<p class="kicker">Step ${L.step[0]} of ${L.step[1]} · your turn</p><h3>${esc(L.name)}</h3>
      <div class="progressbar" aria-hidden="true"><i style="width:${Math.round(Math.min(1, D.mine / n) * 100)}%"></i></div><p class="egcount tnum">${D.mine} of ${n} moves</p>`;
    if (D.state === 'done'){
      const ok = !D.hinted, sub = !ok ? 'Play it once without a hint to finish the step.' : D.slips ? plural(D.slips, 'slip') : 'Clean';
      return `<div class="dpanel">${head}<div class="donebox ${ok && !D.slips ? '' : 'bad'}"><h4>${ok ? 'Step done' : 'Played with a hint'}</h4><p class="egsub">${esc(sub)}</p>
        <div class="lesson-actions">${ok ? this.nextBtn(D) : '<button class="btn primary" id="egPracAgain">Again</button>'}${ok ? '<button class="btn" id="egPracAgain">Again</button>' : ''}<button class="btn" id="egWatch">Watch the step</button>${mineT ? '<button class="btn" id="egTries">From your game</button>' : ''}</div>${stepQuiet(D) ? '' : '<div id="deng"></div>'}</div></div>`;
    }
    // (a slip's answer alone; else a move as good as the step's first, then the step's reason for the move, then their reply)
    const note = (D.msg ? `<p class="${D.tries ? 'gwarn' : 'gnote'}">${esc(D.msg)}</p>` : '') + (D.good ? `<p class="gok">${ICON.check}<span>${D.goodTag ? `<b>${esc(D.goodTag)}</b>` : ''}${esc(D.good)}</span></p>` : '') + (!D.feed ? '' : this.oppNote(D) ? this.oppHTML(this.oppNote(D)) : `<p class="gsaid">${esc(D.feed)}</p>`) + (D.htext ? `<p class="eghtext">${esc(D.htext)}</p>` : '');
    return `<div class="dpanel">${head}<div class="status ${D.tries ? 'bad' : ''}"><span class="bub"></span>Your move</div>
      ${note ? `<div class="coachnote gcoach" role="status"><div class="cntx">${note}</div></div>` : ''}
      <div class="egacts">${this.hintBtn(D)}${D.pcage ? this.cageBtn(D) : ''}</div></div>`;
  },
  starsHTML(n){ return `<span class="egstars" aria-label="${n} of 3 stars">${[1, 2, 3].map(k => `<svg viewBox="0 0 24 24" class="${k <= n ? 'on' : ''}" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4L2.8 9.5l6.4-.8z"/></svg>`).join('')}</span>`; },
  doneBox(D){
    const won = D.res === 'won' || D.res === 'held';
    const h = {won: D.k.how === 'mate' ? 'Mate' : D.k.goal === 'mate' ? `Mate in ${D.mine}` : D.k.goal === 'queen' ? 'Queened' : 'Won', held: 'Held', slow: 'Too slow', lost: 'Mated', drawn: 'A draw'}[D.res];
    const clean = won && !D.slips && !D.hinted;
    const sub = won ? (D.hinted ? (D.unit ? `With a hint: ${D.k.goal === 'hold' ? 'hold' : 'win'} it without one to count it` : 'With a hint') : D.slips ? plural(D.slips, 'slip') : 'Clean')
      : D.res === 'slow' ? `${D.k.goal === 'mate' ? 'No mate' : 'Not won'} in ${this.cap(D)} moves` : '';
    const worth = won && !clean && D.grade ? `<p class="rworth">Worth ${Math.round(D.grade.g * 100)}% of a clean one for your rating</p>` : '';
    const showme = this.canShow(D.it) && !(clean && D.stars === 3) ? '<button class="btn" id="egShow">Show me how</button>' : '';
    return `<div class="donebox ${clean ? '' : 'bad'}"><h4>${h}</h4>${won ? this.starsHTML(D.stars) : ''}${sub ? `<p class="egsub">${esc(sub)}</p>` : ''}${worth}${D.it.why ? `<p class="egsub">In the game: ${esc(lc(D.it.why))}</p>` : D.it.pt ? `<p class="egsub">${esc(D.it.pt)}</p>` : ''}
      <div class="lesson-actions">${this.nextBtn(D)}<button class="btn" id="egAgain">Again</button>${showme}</div><div id="deng"></div></div>`;
  },
  // Show me how can play a position when it has a line, or when the engine is there to play one
  canShow(it){ return !!(it && (this.solOf(it) || Engine.state !== 'failed'));
  },
  nextBtn(D){
    if (D.unit){ const U = this.unit(D.unit), nx = this.unitNext(U);
      return nx ? `<button class="btn primary" id="egUnitNext">${esc(nx.cta)}</button><button class="btn" data-egunit="${U.id}">Back to the unit</button>` : `<button class="btn primary" data-egunit="${U.id}">Back to the unit</button>`; }
    return '<button class="btn primary" id="egNext">Next ending</button>';
  },
  wirePanel(){
    const D = S.drill, p = document.getElementById('dpanel'); if (!p || !D) return;
    const b = id => document.getElementById(id);
    if (b('egNext')) b('egNext').onclick = () => { const it = this.next(); this.peek = null; if (it) this.start(it.id); };
    if (b('egTries')) b('egTries').onclick = () => this.tries(D.unit, D.lk);
    if (b('egPrac')) b('egPrac').onclick = () => this.practice(D.unit, D.lk);
    if (b('egPracAgain')) b('egPracAgain').onclick = () => this.practice(D.unit, D.lk);
    if (b('egHint')) b('egHint').onclick = () => this.hint(D);
    if (b('egRetry')) b('egRetry').onclick = () => this.retry(D);
    if (b('egWatch')) b('egWatch').onclick = () => this.along(D.unit, D.lk);
    if (b('egCage')) b('egCage').onclick = () => { S.egCage = !S.egCage; renderDrillBoard(); renderDrillPanel(); };
    if (b('egAgain')) b('egAgain').onclick = () => D.kind === 'egq' ? this.tries(D.unit, D.lk) : D.show ? this.show(D.id, {unit: D.unit}) : D.guided ? this.along(D.unit, this.unit(D.unit).along.findIndex(l => l.id === D.id)) : this.start(D.id, {unit: D.unit});
    if (b('egShow')) b('egShow').onclick = () => this.show(D.id, {unit: D.unit});
    if (b('egTry')) b('egTry').onclick = () => this.start(D.id, {unit: D.unit});
    if (b('egPlayIt')) b('egPlayIt').onclick = () => this.playIt(D);
    if (b('egUnitNext')) b('egUnitNext').onclick = () => { const nx = this.unitNext(this.unit(D.unit)); if (nx) nx.go(); };
    if (b('egQNext')) b('egQNext').onclick = () => this.quizNext(D);
    p.querySelectorAll('[data-egunit]').forEach(x => x.onclick = () => this.openUnit(x.dataset.egunit));
  },

  // ---- the house player's own question after a unit's last step (U.mine.tries, put on that step by EG.units): a position
  // from their games, one move to find. A wrong move is answered (what it runs into) and tried again, and the second miss
  // shows the move. (Nothing is recorded: the step counts when it is played alone.)
  tries(uid, k){
    const U = this.unit(uid), L = U && U.along[k]; if (!L || !L.tries || !L.tries.length) return;
    S.egState = {kind: 'egq', tries: true, unit: uid, L, lk: k, cage: !!L.cg, items: L.tries, k: 0, res: [], miss: 0, state: 'play', sel: null, flash: null, msg: '', view: null, lastU: null, arrows: null, me: L.tries[0].me, busy: false, answered: null};
    S.view = 'endings'; render(); setHash(); pageTo(0, reduced ? 'auto' : 'smooth');
  },
  retry(D){ D.answered = null; D.arrows = null; D.flash = null; D.msg = ''; D.sel = null; renderDrillBoard(); renderDrillPanel(); },
  // what an old checkpoint asked to pass (the course had one before its last step was endings to win: a record that
  // passed one still counts, u.q = [score, of, when])
  need: n => n <= 3 ? n - 1 : Math.ceil(n * .8),
  oldPass: u => !!(u && u.q && u.q[1] && u.q[0] >= EG.need(u.q[1])),
  answer(D, u, to){
    if (D.answered) return;
    const it = D.items[D.k], ok = it.ok.includes(u);
    if (D.res[D.k] === undefined) D.res[D.k] = ok;                    // the first try is the one that counts
    D.answered = ok ? 'ok' : 'bad'; D.sel = null; D.flash = {sq: to, ok};
    if (ok){ D.arrows = [u + 'g']; D.msg = /mate/i.test(it.ask) && !/pass|wait/i.test(it.ask) ? 'Mate.' : 'That\'s it.'; }
    else {
      const [r, what] = it.bad[u] || [null, 'draw'], ch = new Chess(it.fen); ch.move(uciObj(u));
      const said = r ? `${OPP}: ${lc(wordsAt(ch.fen(), r))}` : '';
      // the answer shows on the second miss
      D.miss = (D.missAt === D.k ? D.miss : 0) + 1; D.missAt = D.k;
      D.arrows = D.miss < 2 ? [u + 'r'] : [u + 'r', it.ok[0] + 'g'];
      D.msg = {stale: 'Stalemate: a draw.', draw: said ? `${said}. A draw.` : 'A draw.', lose: `${said}. That loses.`, mated: `${said}: mate.`,
        less: `That still ${{hold: 'holds', win: 'wins'}[D.L.goal] || 'mates'}, but it is not this step's move.`}[what] || '';
    }
    renderDrillBoard(); renderDrillPanel();
  },
  quizNext(D){
    if (D.k + 1 < D.items.length){ D.k++; D.answered = null; D.arrows = null; D.flash = null; D.msg = ''; D.me = D.items[D.k].me; render(); return; }
    D.state = 'done';
    if (D.res.every(Boolean)) Sound.play('done'); render();
  },
  quizPanelHTML(D){
    const n = D.items.length;
    {
      const L = D.L, kick = 'From your games';
      if (D.state === 'done'){ const first = D.res.filter(Boolean).length;
        return `<div class="dpanel"><p class="kicker">${kick}</p><div class="donebox"><h4>${first === n ? (n === 1 ? 'First try' : 'Every one first try') : `${first} of ${n} first try`}</h4>
          <div class="lesson-actions">${this.nextBtn(D)}<button class="btn" id="egWatch">Watch the step again</button></div></div></div>`; }
      const it = D.items[D.k], cageN = D.cage ? EGC.of(it.fen, D.me).length : null;
      return `<div class="dpanel"><p class="kicker">${kick}${n > 1 ? ` · ${D.k + 1} of ${n}` : ''}</p><h3>${esc(it.ask)}</h3>
        <div class="progressbar" aria-hidden="true"><i style="width:${Math.round(D.k / n * 100)}%"></i></div>
        ${D.answered === 'ok' ? `<p class="feedback good">${esc(D.msg)}${it.why ? `<span class="pwhy">${esc(it.why)}</span>` : ''}</p><div class="lesson-actions"><button class="btn primary" id="egQNext">${D.k + 1 < n ? 'Next' : 'Done'}</button></div>`
          : D.answered ? `<p class="feedback bad">${esc(D.msg)}${D.miss >= 2 && it.why ? `<span class="pwhy">${esc(it.why)}</span>` : ''}</p><div class="lesson-actions"><button class="btn primary" id="egRetry">Try again</button></div>`
          : `<div class="status"><span class="bub"></span>${MYC} to move</div><p class="grule">${esc(L.rule)}</p>`}
        ${cageN !== null && !D.answered ? `<p class="gcage"><i aria-hidden="true"></i>Their king can reach <b class="tnum">${cageN}</b> ${cageN === 1 ? 'square' : 'squares'}</p>` : ''}</div>`;
    }
  },

  // ---- the course: units, each taught a step at a time, then endings to win (or draws to hold) alone. The pictures are
  // on the unit's page to look at; they are not a step. There is no checkpoint: its questions were the steps' own
  // positions again, and an ending won alone, with nobody pointing at the move, is the test.
  // e: the endings' part of a record (the player's own unless another is given: Level.xp counts any record)
  steps(U, e){
    const u = ((e || this.rd()).u || {})[U.id] || {}, a = u.a || {}, won = this.won(U, e), hold = this.kind(U.kinds[0]).goal === 'hold';
    const st = [], was = !!U.was && U.was.a.every(id => a[id]);      // (a unit written again: the steps it had, all done, stand for the new ones)
    if (U.along.length) st.push({key: 'along', title: this.walk(U) ? 'Step by step' : 'Play along', n: was ? U.along.length : U.along.filter(l => a[l.id]).length, of: U.along.length, done: was || U.along.every(l => a[l.id])});
    st.push({key: 'prac', title: hold ? 'Hold them alone' : 'Win them alone', n: Math.min(won, U.need), of: U.need, done: won >= U.need});
    return st;
  },
  // a mate taught a step at a time: each line to play along is one step with its own questions
  walk: U => !!(U.along[0] && U.along[0].name),
  // the unit's whole line, played alone from its start: the first ending its last step asks for
  whole(U){ return EGD.items.find(it => it.whole === U.id) || null; },
  // the endings of the unit won (or held) without a slip, each position once: its whole line and its kinds' positions
  // (a unit written again: its old whole line, won, counts while the new one isn't)
  won(U, e){ const p = (e || this.rd()).p || {}, ok = id => p[id] && p[id][1] > 0, W = U.was && this.whole(U);
    return EGD.items.filter(it => (it.whole ? it.whole === U.id : U.kinds.includes(it.k)) && ok(it.id)).length + (W && !ok(W.id) && ok(U.was.w) ? 1 : 0); },
  // passed: every step done, or an old checkpoint passed
  passed(U, e){ return this.steps(U, e).every(s => s.done) || this.oldPass(((e || this.rd()).u || {})[U.id]); },
  // the next ending to win in a unit: the whole line first, then the unit's kinds in turn (a different kind each
  // time), in each the position nearest the player's level that is not won yet
  final(U){
    const p = this.rd().p, ok = it => p[it.id] && p[it.id][1] > 0, W = this.whole(U);
    if (W && !ok(W)) return W;
    const pool = this.pool(U.id), left = pool.filter(it => !ok(it)); if (!left.length) return this.next(U.id);
    const k = U.kinds[(this.won(U) + (W ? 1 : 0)) % U.kinds.length], of = left.filter(it => it.k === k), xs = of.length ? of : left;
    return xs.slice().sort((a, b) => this.dist(a) - this.dist(b) || a.r - b.r)[0];
  },
  finalName(U, it){ return it && it.whole ? ({mate: 'The whole mate', win: 'The whole win', hold: 'The whole draw'}[this.walkGoal(U)] || 'The whole ending') + ', alone' : ''; },
  walkGoal(U){ const g = this.kind(U.kinds[0]).goal; return g === 'hold' ? 'hold' : g === 'mate' ? 'mate' : 'win'; },
  mineU(){ return PERSONA === 'house' ? this.units().filter(U => !U.lib) : []; },
  libU(){ return this.units().filter(U => U.lib); },
  listOf(U){ return U.lib ? this.libU() : this.mineU(); },
  // the unit up next: the first of the player's own not passed, then the first of the basics
  cur(){ return this.mineU().find(U => !this.passed(U)) || this.libU().find(U => !this.passed(U)) || null; },
  // the one thing that leads on in a unit
  unitNext(U){
    const s = this.steps(U).find(x => !x.done); if (!s) return null;
    const a = (this.rd().u[U.id] || {}).a || {};
    if (s.key === 'along'){ const k = U.along.findIndex(l => !a[l.id]), L = U.along[k], mine = L.prac && S.egSeen && S.egSeen.has(L.id);      // watched this visit: now played alone
      return {cta: mine ? `Your turn: ${lc(L.name)}` : !L.name ? 'Play along' : L.step ? `Step ${L.step[0]}: ${lc(L.name)}` : `Play ${lc(L.name)}`, go: () => mine ? this.practice(U.id, k) : this.along(U.id, k)}; }
    const it = this.final(U), hold = this.walkGoal(U) === 'hold';
    return {cta: it && it.whole ? this.finalName(U, it) : hold ? `Hold the next one · ${s.n} of ${s.of}` : `Win the next one · ${s.n} of ${s.of}`, go: () => { const x = this.final(U); if (x) this.start(x.id, {unit: U.id}); }};
  },
  // from: where the unit was opened ('tab', the Endings tab's Learn part, or 'home'), for its way back; a unit opened
  // from inside another (the bar over a game, the arrows to the units either side) keeps the one it had
  openUnit(id, from){ const U = this.unit(id); if (!U || (!U.lib && PERSONA !== 'house')){ S.courseAt = 'end'; return go('course'); }
    if (from) S.egFrom = from;
    S.egUnit = id; S.egSlide = 0; S.drill = S.egState = null; S.view = 'egunit'; render(); setHash(); pageTo(0, reduced ? 'auto' : 'smooth'); },
  // back from a unit: to the Endings tab's Learn part when it was opened there, else to the endings on Home
  unitBack(){ if (S.egFrom === 'tab'){ S.egTab = 'learn'; S.drill = S.egState = null; return go('endings'); } S.courseAt = 'end'; go('course'); },
  slideBoard(s, mini){ return boardSVG(s.fen.split(' ')[0], {coords: !mini, mini, flip: s.me === 'b', arrows: (s.arrows || []).slice(), circles: (s.circles || []).slice(), aria: s.h}); },
  // The endings on the Course tab: one page, the openings and then these. The units from the player's own games, then
  // the basics; the one up next is ringed and opens like the others. (There is no switch between two courses.)
  // a unit's row on the path: its number (a tick once passed), its first picture, its name and why, and its steps
  rowHTML(U, k, cur){
    const pass = this.passed(U), st = this.steps(U), done = st.filter(s => s.done).length, isCur = U === cur;
    return `<li class="urow"><div class="rail">${pass ? `<span class="ubub pass" title="Passed">${ICON.check}</span>` : `<span class="ubub ${isCur ? 'cur' : ''}">${k + 1}</span>`}</div>
      <button class="ucard ${isCur ? 'cur' : ''}" data-egunit="${U.id}" aria-label="${esc(`Endings unit ${k + 1}: ${U.title}${pass ? ', passed' : ''}`)}"><div class="thumb">${this.slideBoard(U.slides[0], true)}</div>
        <span class="ut"><b>${esc(U.title)}</b><span class="egwhy">${esc(U.why)}</span></span><span class="ust"><span class="pips" aria-label="${done} of ${st.length} steps">${st.map(s => `<i class="${s.done ? 'on' : ''}"></i>`).join('')}</span></span></button></li>`;
  },
  courseHTML(){
    const own = this.mineU(), lib = this.libU(), cur = this.cur(), all = own.concat(lib), passedN = all.filter(U => this.passed(U)).length;
    const row = (U, k) => this.rowHTML(U, k, cur);
    return `<section class="egsec" id="egsec" aria-label="Endings"><div class="eglib"><h3>Endings</h3><span class="tnum">${passedN} of ${all.length} passed</span></div>
      ${own.length ? `<ol class="path" aria-label="Endings from your games">${own.map(row).join('')}</ol>` : ''}
      ${own.length && lib.length ? '<p class="kicker egk">The basics</p>' : ''}
      ${lib.length ? `<ol class="path" aria-label="${own.length ? 'The basics' : 'The endings course'}">${lib.map(row).join('')}</ol>` : ''}</section>`;
  },
  // put them under whatever the Course tab has drawn (the path, or the library after the course), and wire them
  attach(){
    const view = document.getElementById('view'); if (!view || view.querySelector('#egsec')) return;
    view.insertAdjacentHTML('beforeend', this.courseHTML());
    view.querySelectorAll('[data-egunit]').forEach(b => b.onclick = () => this.openUnit(b.dataset.egunit, 'home'));      // (the library's picks too: everything here is Home's)
    // back from an endings unit, or the old address of the endings course: the page opens at them (after whatever
    // scroll the change of view started, and once more when the boards above have taken their room)
    if (S.courseAt === 'end'){ S.courseAt = null; const jump = () => { const e = document.getElementById('egsec'); if (e && S.view === 'course' && Math.abs(e.getBoundingClientRect().top) > 40) e.scrollIntoView({block: 'start'}); };
      setTimeout(jump, 30); setTimeout(jump, 400); }
  },
  // The one or two endings units this player most needs, for the library's "Also for you": a unit made from their own
  // games first (those endings are the ones that got away), then the units whose endings slipped most when tried,
  // then the next one not passed. Each with a few words on why it is there.
  picks(n = 2){
    const R = this.rd(), out = [];
    for (const U of this.mineU().concat(this.libU())){
      if (this.passed(U)) continue;
      let runs = 0, clean = 0; for (const it of EGD.items) if ((it.whole ? it.whole === U.id : U.kinds.includes(it.k)) && R.p[it.id]){ runs += R.p[it.id][0] || 0; clean += R.p[it.id][1] || 0; }
      const u = R.u[U.id] || {}, slips = Math.max(0, runs - clean), touched = runs > 0 || !!u.l || !!Object.keys(u.a || {}).length;
      const own = PERSONA === 'house' && !!U.mine;      // an ending the house player's own games came down to
      const need = (own ? 1 : 0) + (runs >= 2 ? 1.5 * slips / runs : 0) + (touched ? .25 : 0);
      const why = slips >= 2 ? `${slips} of your ${runs} tries had a slip` : own ? 'From your games' : touched ? 'Started' : 'Next ending';
      out.push({U, need, why, touched});
    }
    return out.map((o, k) => [o, k]).sort((a, b) => b[0].need - a[0].need || a[1] - b[1]).slice(0, n).map(x => x[0]);
  },
  cardHTML(o){
    const U = o.U, st = this.steps(U);
    return `<li class="dcard"><button type="button" data-egunit="${U.id}" aria-label="${esc(U.title)}, endings">
      <span class="dtop"><span class="dthumb">${this.slideBoard(U.slides[0], true)}</span><span class="dhead"><span class="chips"><span class="chip">Endings</span></span><b>${esc(U.title)}</b></span></span>
      <span class="dfoot"><span class="dmeta"><span class="pips" aria-hidden="true">${st.map(x => `<i class="${x.done ? 'on' : ''}"></i>`).join('')}</span>${esc(o.why)}</span><span class="btn small">${o.touched ? 'Continue' : 'Start'}</span></span></button></li>`;
  },
  renderUnit(){
    const U = this.unit(S.egUnit); if (!U || (!U.lib && PERSONA !== 'house')){ S.view = 'course'; S.courseAt = 'end'; return render(); }
    const list = this.listOf(U), k = list.indexOf(U), n = U.slides.length; S.egSlide = Math.max(0, Math.min(S.egSlide || 0, n - 1));
    if (S.egSlide === n - 1 && !(this.rd().u[U.id] || {}).l){ this.up(U.id).l = Date.now(); Prog.save(); }
    // (the unit's next action is `act`: a local `go` would hide the global one, and ← Course calls that)
    const s = U.slides[S.egSlide], u = this.rd().u[U.id] || {}, a = u.a || {}, st = this.steps(U), nx = st.find(x => !x.done), act = this.unitNext(U);
    const idea = `<div class="idea"><div class="board" id="ideaBoard">${this.slideBoard(s)}</div>
      <div class="ideacap"><p class="kicker">The idea · ${S.egSlide + 1} of ${n}</p>${capsHTML(n, S.egSlide, j => `<h3>${esc(U.slides[j].h)}</h3>${bullets(U.slides[j].t)}`)}
        <div class="ideanav"><button class="ctl" id="iPrev" aria-label="Previous picture" data-key="←" ${S.egSlide === 0 ? 'disabled' : ''}>${ICON.prev}</button>
          <span class="dots" aria-hidden="true">${U.slides.map((_, j) => `<i class="${j === S.egSlide ? 'cur' : (u.l || j < S.egSlide) ? 'on' : ''}"></i>`).join('')}</span>
          <button class="ctl" id="iNext" aria-label="Next picture" data-key="→" ${S.egSlide >= n - 1 ? 'disabled' : ''}>${ICON.next}</button></div></div></div>`;
    const head = (t, cnt) => `<h3>${esc(t)}${cnt ? ` <span class="cnt">${cnt}</span>` : ''}</h3>`;
    const step = (x, j) => {
      const prim = x === nx ? 'primary' : '';
      let body;
      if (x.key === 'along') body = head(x.title, `${x.n}/${x.of}`) + (this.walk(U) ? '<p class="sp">Watch a step, then play it yourself</p>' : '') + `<div class="sx"><div class="lrows">${U.along.map((l, i) => {
        const name = l.name ? (l.step ? l.step[0] + '. ' : '') + l.name : U.title + (U.along.length > 1 ? ' · ' + (i + 1) : '');
        const row = `<button class="lrow" data-egalong="${i}" aria-label="${esc((l.prac ? 'Watch: ' : '') + name)}"><div class="thumb">${boardSVG(l.fen.split(' ')[0], {mini: true, flip: l.me === 'b'})}</div><span><b>${esc(name)}</b></span><span class="tick ${a[l.id] ? '' : 'no'}">${a[l.id] ? ICON.check + 'Done' : ''}</span></button>`;
        return l.prac ? `<div class="lrowp">${row}<button class="btn small" data-egprac="${i}" aria-label="${esc('Your turn: ' + name)}">Your turn</button></div>` : row; }).join('')}</div></div>`;
      else {
        // the endings to win alone: the whole line first, then new positions of the unit's kinds near your level
        const W = this.whole(U), p = this.rd().p, wOk = !!(W && p[W.id] && p[W.id][1] > 0), more = Math.min(x.of - (W ? 1 : 0), x.n - (wOk ? 1 : 0)), hold = this.walkGoal(U) === 'hold';
        const row = (t, ok) => `<div class="mrow wonrow"><span>${esc(t)}</span><span class="tick ${ok ? '' : 'no'}">${ok ? ICON.check + (hold ? 'Held' : 'Won') : ''}</span></div>`;
        const rows = (W ? [row(this.finalName(U, W), wOk)] : []).concat(Array.from({length: x.of - (W ? 1 : 0)}, (_, i) => row(hold ? 'A draw to hold, new to you' : 'An ending new to you', i < more)));
        body = head(x.title, `${x.n}/${x.of}`) + `<p class="sp">${hold ? 'Held to the end' : 'Won'} without a slip or a hint</p><div class="sx"><div class="mtable">${rows.join('')}</div>
          <div class="lesson-actions"><button class="btn ${prim}" data-egstep="prac">${x.done ? 'Play another' : esc(this.unitNext(U) ? this.unitNext(U).cta : 'Play another')}</button></div></div>`;
      }
      return `<li class="step ${x.done ? 'done' : ''} ${x === nx ? 'next' : ''} ${S.stepOpen === U.id + ':' + x.key ? 'open' : ''}" data-skey="${U.id}:${x.key}"><span class="sn">${x.done ? ICON.check : stepPic(x.key) || j + 1}</span><div>${body}</div></li>`;
    };
    const prev = list[k - 1], next = list[k + 1];
    view.innerHTML = `<div class="crumbs"><button class="btn up" id="egBack"><i class="upi" aria-hidden="true"></i><b>${S.egFrom === 'tab' ? 'Endings' : 'Home'}</b></button><span class="where">${U.lib && this.mineU().length ? 'The basics · ' : ''}Unit ${k + 1} of ${list.length}</span><span class="spacer"></span>
        ${prev ? `<button class="btn small unav" data-egunit="${prev.id}" aria-label="Previous unit">‹<span class="navtxt"> Unit ${k}</span></button>` : ''}${next ? `<button class="btn small unav" data-egunit="${next.id}" aria-label="Next unit"><span class="navtxt">Unit ${k + 2} </span>›</button>` : ''}</div>
      <div class="ugrid"><div class="bcol">${idea}</div><div class="ucol"><header class="uhead">${this.passed(U) ? '<div class="chips"><span class="chip good">Passed</span></div>' : ''}<h2>${esc(U.title)}</h2><p class="egwhy">${esc(U.why)}</p>
        ${nx && act ? `<div class="cta" style="margin-top:14px"><button class="btn primary" id="uGo">${esc(act.cta)}</button></div>` : ''}</header>
        <ol class="steps">${st.map(step).join('')}</ol></div></div>`;
    const slide = d => { S.egSlide = Math.max(0, Math.min(n - 1, S.egSlide + d)); this.renderUnit(); };
    document.getElementById('iPrev').onclick = () => slide(-1);
    document.getElementById('iNext').onclick = () => slide(1);
    document.getElementById('egBack').onclick = () => this.unitBack();
    const g = document.getElementById('uGo'); if (g) g.onclick = () => { const m = this.unitNext(U); if (m) m.go(); };
    view.querySelectorAll('[data-egunit]').forEach(b => b.onclick = () => this.openUnit(b.dataset.egunit));
    view.querySelectorAll('[data-egalong]').forEach(b => b.onclick = () => this.along(U.id, +b.dataset.egalong));
    view.querySelectorAll('[data-egprac]').forEach(b => b.onclick = () => this.practice(U.id, +b.dataset.egprac));
    wireSteps();
    view.querySelectorAll('[data-egstep]').forEach(b => b.onclick = () => { const it = this.final(U); if (it) this.start(it.id, {unit: U.id}); });
  },

  // ---- the Endings tab: pick the kinds, start, play; the course's endings and a step's questions play on the same page
  // the card above the kinds: what the next ending is, with its idea to look at first; or the idea, picture by picture
  topHTML(it){
    const K = this.kind(it.k), I = S.egIdea && S.egIdea.k === K.id && K.idea ? K.idea : null;
    if (I){
      const i = S.egIdea.i = Math.max(0, Math.min(S.egIdea.i || 0, I.length - 1)), sl = I[i];
      return `<div class="dpanel egtop"><p class="kicker">${esc(K.name)} · The idea</p><h3>${esc(sl.h)}</h3>${bullets(sl.t)}
        ${I.length > 1 ? `<div class="ideanav"><button class="ctl" id="eiPrev" aria-label="Previous picture" data-key="←" ${i === 0 ? 'disabled' : ''}>${ICON.prev}</button><span class="dots" aria-hidden="true">${I.map((_, j) => `<i class="${j === i ? 'cur' : j < i ? 'on' : ''}"></i>`).join('')}</span><button class="ctl" id="eiNext" aria-label="Next picture" data-key="→" ${i >= I.length - 1 ? 'disabled' : ''}>${ICON.next}</button></div>` : ''}
        <div class="lesson-actions"><button class="btn primary" id="egStart">Start</button><button class="btn" id="eiBack">Back</button></div></div>`;
    }
    const who = it.src ? 'vs ' + it.src.split(' ').slice(1).join(' ') : K.name;
    return `<div class="dpanel egtop"><p class="kicker">${esc(K.group)} · ${esc(who)}</p><h3>${esc(this.goalOf(K, it))}</h3>
      <div class="lesson-actions"><button class="btn primary" id="egStart">Start</button>${this.canShow(it) ? '<button class="btn" id="egShowTop">Show me how</button>' : ''}${K.idea ? '<button class="btn" id="egIdea">The idea</button>' : ''}</div></div>`;
  },
  sideHTML(){
    const D = S.drill; if (D && D.state === 'play') return '';
    const pick = this.chosen(), kinds = this.kindsOn(), groups = [...new Set(kinds.map(k => k.group))], p = this.rd().p, open = S.egOpen || (S.egOpen = new Set());
    const chip = (K, label) => `<button data-egk="${K.id}" aria-pressed="${!!pick && pick.includes(K.id)}" ${this.canPlay(K) ? '' : 'disabled'}>${esc(label || K.name)}</button>`;
    const played = Object.values(p).reduce((a, r) => a + r[0], 0), clean = Object.values(p).reduce((a, r) => a + r[1], 0), stars = Object.values(p).reduce((a, r) => a + (r[3] || 0), 0);
    // a group of one is a single chip; the others fold, with the number picked beside the name
    const grp = g => { const ks = kinds.filter(k => k.group === g), n = pick ? ks.filter(k => pick.includes(k.id)).length : 0;
      if (ks.length === 1) return `<div class="seg egone">${chip(ks[0], g)}</div>`;
      return `<details class="egg" data-eggrp="${esc(g)}" ${open.has(g) ? 'open' : ''}><summary><b>${esc(g)}</b><span class="egn tnum">${n ? `${n} of ${ks.length}` : ks.length}</span></summary>
        <div class="seg"><button class="sbcol" data-egg="${esc(g)}" aria-pressed="${n === ks.length}">All ${esc(lc(g))}</button>${ks.map(K => chip(K)).join('')}</div></details>`; };
    return `<div class="dpanel">
      <div class="eggroups"><div class="seg"><button data-egk="all" aria-pressed="${!pick}">Everything</button></div>
        ${groups.map(grp).join('')}</div>
      <div class="eglv"><span>Positions near <b class="tnum">${this.level()}</b></span><div class="seg"><button data-eglv="-1" ${(+SET.egl || 0) <= -3 ? 'disabled' : ''}>Easier</button><button data-eglv="1" ${(+SET.egl || 0) >= 3 ? 'disabled' : ''}>Harder</button></div></div>
      ${Engine.state === 'failed' ? `<p class="lockednote">${Engine.why === 'file' ? 'Most endings need the engine, and the engine needs the page opened from the web.' : 'The engine couldn\'t start here, so only the endings it isn\'t needed for are on.'}</p>` : ''}
      <div class="queue"><div><b class="tnum">${played}</b><span>played</span></div><div><b class="tnum">${clean}</b><span>clean</span></div><div><b class="tnum">${stars}</b><span>stars</span></div></div>
    </div>`;
  },
  wireSide(){
    view.querySelectorAll('[data-egk]').forEach(b => b.onclick = () => { const id = b.dataset.egk;
      this.peek = null;
      if (id === 'all') this.pick = null;
      else { const p = new Set(this.pick || []); p.has(id) ? p.delete(id) : p.add(id); this.pick = p.size ? [...p] : null; }
      S.egIdea = null; this.savePick(); this.render(); });
    view.querySelectorAll('[data-eglv]').forEach(b => b.onclick = () => { setSetting('egl', Math.max(-3, Math.min(3, (+SET.egl || 0) + +b.dataset.eglv))); this.peek = null; S.egIdea = null; this.render(); });
    view.querySelectorAll('[data-egg]').forEach(b => b.onclick = () => { const ks = this.kindsOn().filter(k => k.group === b.dataset.egg).map(k => k.id), p = new Set(this.pick || []);
      const all = ks.every(k => p.has(k)); ks.forEach(k => all ? p.delete(k) : p.add(k)); this.pick = p.size ? [...p] : null; this.peek = null; S.egIdea = null; this.savePick(); this.render(); });
    view.querySelectorAll('details.egg').forEach(d => d.ontoggle = () => { const g = d.dataset.eggrp; d.open ? S.egOpen.add(g) : S.egOpen.delete(g); });
  },
  // ---- the tab's two parts: Learn, the course (up to it, until every unit is passed), and Practise
  tab(){ return S.egTab || (this.cur() ? 'learn' : 'prac'); },
  tabsHTML(t){ return segHTML([['eglearn', 'Learn'], ['egprac', 'Practise']], t === 'learn' ? 'eglearn' : 'egprac', 'egtab'); },
  // the course's progress: a pip a unit, and the count in words
  meterHTML(){ const all = this.mineU().concat(this.libU()), n = all.filter(U => this.passed(U)).length;
    return `<div class="cmeter"><div class="bar" aria-hidden="true">${all.map(U => `<i class="${this.passed(U) ? 'on' : ''}"></i>`).join('')}</div><span>${n} of ${all.length} passed</span></div>`; },
  // the tab's own header, the same on Learn and on Practise: the switch, and the rest of the row is the course's
  // progress and the ending rating (the switch alone on a bar as wide as the page, most of it empty, was sent back). On
  // a phone the switch is the whole row, and the progress and the rating keep their places further down (`.egph`).
  headHTML(t){ return `<div class="eghd">${this.tabsHTML(t)}<div class="egstat">${this.meterHTML()}${typeof Rating !== 'undefined' ? Rating.statHTML('e') : ''}</div></div>`; },
  wireTabs(){ view.querySelectorAll('[data-egtab]').forEach(b => b.onclick = () => { S.egTab = b.dataset.egtab === 'eglearn' ? 'learn' : 'prac'; this.peek = null; S.egIdea = null; this.render(); pageTo(0); }); },
  // Learn: the unit up next, with its steps and the one button that leads on, then every unit of the course
  renderLearn(){
    const all = this.mineU().concat(this.libU()), cur = this.cur();
    let hero;
    if (cur){
      const act = this.unitNext(cur), a = (this.rd().u[cur.id] || {}).a || {}, last = this.steps(cur).slice(-1)[0], nx = cur.along.find(l => !a[l.id]);
      const li = (t, done, next) => `<li class="${done ? 'done' : next ? 'next' : ''}">${done ? ICON.check : ''}${esc(t)}</li>`;
      hero = `<section class="chero eghero"><div class="board">${this.slideBoard(cur.slides[0])}</div>
        <div><div class="chips"><span class="chip">Up next · ${all.indexOf(cur) + 1} of ${all.length}</span></div><h3>${esc(cur.title)}</h3><p class="egwhy">${esc(cur.why)}</p>
          <ol class="ministeps" aria-label="Steps in this unit">${cur.along.map(l => li(l.name || cur.title, a[l.id], l === nx)).join('')}${li(last.title, last.done, !nx)}</ol>
          <div class="cta"><button class="btn primary" id="egLGo">${esc(act ? act.cta : 'Open the unit')}</button><button class="btn" data-egunit="${cur.id}">Open the unit</button></div></div></section>`;
    } else hero = `<section class="chero done eghero"><div><h3>Every ending passed</h3><div class="cta"><button class="btn primary" data-egtab="egprac">Practise</button></div></div></section>`;
    view.innerHTML = `${this.headHTML('learn')}<div class="chead solo egph">${this.meterHTML()}</div>
      ${hero}<ol class="path egpath" aria-label="The endings course">${all.map((U, k) => this.rowHTML(U, k, cur)).join('')}</ol>`;
    this.wireTabs();
    view.querySelectorAll('[data-egunit]').forEach(b => b.onclick = () => this.openUnit(b.dataset.egunit, 'tab'));
    const g = document.getElementById('egLGo'); if (g) g.onclick = () => { S.egFrom = 'tab'; const m = this.unitNext(cur); if (m) m.go(); else this.openUnit(cur.id, 'tab'); };
  },
  render(){
    if (!egOn()){ S.view = 'course'; return render(); }
    if (!EGTB.wait) setTimeout(() => EGTB.load(), 60);      // (the tables are unpacked once the page is on the screen, not before it)
    const D = S.drill, U = D && D.unit && this.unit(D.unit);
    if (!D && this.tab() === 'learn') return this.renderLearn();
    // the way back is the bar over the panel, so the board's column starts at the top and fits the screen whole
    const up = U ? upBtn(esc(U.title), `data-egunit="${U.id}"`) : D ? upBtn('Endings', 'id="egHome"') : '';
    const pool = this.pool();
    if (!D && (!this.peek || !pool.includes(this.peek))){ this.peek = this.next() || EGD.items[0]; S.egIdea = null; }
    const prev = !D && this.peek, K0 = prev && this.kind(prev.k), I = prev && S.egIdea && K0.idea ? K0.idea[S.egIdea.i || 0] : null;
    // before a game the board shows the next ending, or a picture of its idea
    const shown = I ? this.slideBoard(I) : prev ? boardSVG(prev.fen.split(' ')[0], {coords: true, flip: prev.me === 'b'}) : '';
    view.innerHTML = `${D ? '' : this.headHTML('prac')}<div class="sgrid ${up ? 'hasup' : ''}">${up ? `<div class="upbar">${up}</div>` : ''}
      <div class="bcol"><div class="mat top"></div><div class="board ${D && (D.state === 'play' || drillOver(D)) ? 'input' : ''} ${D && D.guided ? 'guided' : ''}" id="db">${D ? '' : shown}</div><div class="mat bot"></div>
        <div class="sbtool"><div id="dctl"></div><p class="evaltext" id="deval" ${drillOver(D) && !stepQuiet(D) ? '' : 'hidden'}>Engine: thinking…</p></div></div>
      <div class="ccol"><div id="dpanel">${D ? this.panelHTML(D) : this.topHTML(prev)}</div>
        <div id="egside">${U ? '' : (D ? '' : (typeof Rating !== 'undefined' ? `<div class="egph">${Rating.cardHTML('e')}</div>` : '')) + this.sideHTML()}</div></div></div>`;
    if (D) renderDrillBoard(); else { const el = document.getElementById('db'); matUpdate(el, I ? I.fen : prev.fen, I ? I.me === 'b' : prev.me === 'b', true); }
    wireBoardInput(); this.wirePanel(); this.wireSide(); this.wireTabs();
    const st = document.getElementById('egStart'); if (st) st.onclick = () => { const it = this.peek || this.next(); this.peek = null; S.egIdea = null; if (it) this.start(it.id); };
    // (the rating's own button, here, plays the next ending)
    view.querySelectorAll('#egside [data-go="endings"]').forEach(b => b.onclick = e => { e.stopPropagation(); const it = this.peek || this.next(); this.peek = null; S.egIdea = null; if (it) this.start(it.id); });
    const ib = id => document.getElementById(id);
    if (ib('egIdea')) ib('egIdea').onclick = () => { S.egIdea = {k: prev.k, i: 0}; this.render(); };
    if (ib('egShowTop')) ib('egShowTop').onclick = () => { const it = this.peek; this.peek = null; S.egIdea = null; if (it) this.show(it.id); };
    if (ib('eiBack')) ib('eiBack').onclick = () => { S.egIdea = null; this.render(); };
    if (ib('eiPrev')) ib('eiPrev').onclick = () => { S.egIdea.i--; this.render(); };
    if (ib('eiNext')) ib('eiNext').onclick = () => { S.egIdea.i++; this.render(); };
    const h = document.getElementById('egHome'); if (h) h.onclick = () => { S.drill = S.egState = null; this.render(); };
    view.querySelectorAll('.upbar [data-egunit]').forEach(b => b.onclick = () => this.openUnit(b.dataset.egunit));
  },
  xp(d){
    const e = d.end; if (!e) return 0; let x = 0;
    for (const r of Object.values(e.p || {})) x += (r[1] || 0) * XP.clean + Math.max(0, (r[0] || 0) - (r[1] || 0)) * XP.slip;
    for (const id in (e.u || {})){ const u = e.u[id]; if (u.l) x += XP.lesson; for (const k in (u.a || {})) x += XP.lesson;
      // a unit passed: its steps and its endings won alone, or (in a unit of now or one that has left the course) a
      // checkpoint passed back when the course had one
      const U = this.unit(id); if (U ? this.passed(U, e) : this.oldPass(u)) x += XP.pass; }
    return x;
  }
};
// points from the endings, for Level.xp (a function, so the template can call it before this file's objects exist)
function egXP(d){ return EGD ? EG.xp(d) : 0; }
// the endings' part of the progress record, merged from two copies: o is the copy being written, r the other one
function egMerge(o, r){
  if (!r.end) return;
  const a = o.end || (o.end = {}), b = r.end;
  // a position: the higher of each count; what its last runs were worth (the fifth), from the copy played last
  a.p = a.p || {}; for (const id in (b.p || {})){ const x = a.p[id] || [0, 0, 0, 0], y = b.p[id], g = ((y[2] || 0) > (x[2] || 0) ? y[4] : x[4]) || y[4] || x[4];
    a.p[id] = [0, 1, 2, 3].map(k => Math.max(x[k] || 0, y[k] || 0)); if (g) a.p[id][4] = g.slice(-3); }
  a.u = a.u || {};
  for (const id in (b.u || {})){
    const x = a.u[id] || (a.u[id] = {}), y = b.u[id];
    if (y.l) x.l = x.l ? Math.min(x.l, y.l) : y.l;
    if (y.a){ x.a = x.a || {}; for (const k in y.a) x.a[k] = x.a[k] ? Math.min(x.a[k], y.a[k]) : y.a[k]; }
    if (y.q && (!x.q || y.q[0] > x.q[0] || (y.q[0] === x.q[0] && y.q[2] < x.q[2]))) x.q = y.q.slice();
  }
  if (b.n){ a.n = a.n || [0, 0]; a.n = a.n.map((v, k) => Math.max(v || 0, b.n[k] || 0)); }
}
