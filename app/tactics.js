/* Tactics in your openings (the other half of Train).

   A line drill asks for the book's move against the book's replies. Games are lost to what it never asks: a natural
   move that walks into a fork, a gift from the other side played past because the hand was already on the next book
   move. The build reads both out of the books (pipeline/tactics.py -> data/tactics.json, put on each book as `tac` by
   assemble.py), and this plays them:

     a shot    the other side left your book with a move players really make, and it loses: find how
     a trap    you played the natural move instead of your book's, and it loses: find what they have (their pieces are
               yours to move, the board stays on your side)
     the gift  the bishop's sacrifice on the h-pawn wherever your book plays it: the sacrifice, then every answer of
               their king, a drill an answer; and the positions where it only looks like it works

   An item is a position of your book and a forced line. On the board it is a review drill with `tac` on it
   (kind 'rv': fen0, moves, i; Review's own fen, legal and lastU), so the drill board, the moves that led here, the step
   back, the engine at the end and the keys are the ones every drill has; what is asked, judged, said and kept is
   here (Review.tryRv, advance, finish, panelHTML and wirePanel hand over to Tac when the drill carries `tac`).

   Three ways to play: a set (eight positions, the ones missed first, then the ones due, then new ones by how often
   they come up: each explained when it is over), the blitz (three minutes and three strikes, no lead-in, nothing
   explained until the end), and a drill of one answer of the king. Kept with the progress: Prog.d.tac = {p: {id:
   [seen, right, last, box, due]}, bz: [best, runs, when], dw: [best, runs, when]}, merged by tacMerge (a position as
   the copy played last, the bests as the higher). An item is in play only while its position is on a line that is
   switched on (Your book), like everything else that asks. */
const TAC_SET = 8, TAC_BLITZ = 180, TAC_STRIKES = 3, TAC_DAYS = [1, 3, 8, 21];
const TAC_KIND = {
  fork: ['Fork', 'Forks', 'One piece hits two things at once. Only one of them can be saved.'],
  loose: ['Loose piece', 'Loose pieces', 'A piece with no guard, or too few, is simply taken.'],
  pin: ['Pin', 'Pins', 'A pinned piece cannot move and guards nothing: what leans on it falls.'],
  disc: ['Discovered attack', 'Discovered attacks', 'One piece steps away and the piece behind it attacks.'],
  mate: ['Checkmate', 'Checkmates', 'The king is caught.'],
  skewer: ['Skewer', 'Skewers', 'The bigger piece is hit first. When it steps away, the one behind it falls.'],
  guard: ['Removing the guard', 'Guards removed', 'Take the guard first, then what it was guarding.'],
  trapped: ['Trapped piece', 'Trapped pieces', 'A piece with no square to go to is attacked and lost.'],
  gift: ['The Greek gift', 'Greek gifts', 'The bishop gives itself up on the h-pawn to pull the king out.'],
  f7: ['Sacrifice by the king', 'Sacrifices by the king', 'A piece given up on the pawn only the king guards.'],
  check: ['Check that wins', 'Checks that win', 'A check gains the move it takes to win something.'],
  win: ['Combination', 'Combinations', 'A short forced line that wins material.']};
const TAC_ORDER = ['fork', 'loose', 'pin', 'disc', 'guard', 'skewer', 'trapped', 'check', 'mate', 'f7', 'gift', 'win'];
// their king's answers to the sacrifice, in the order they are learnt, each with its rule
const TAC_BR = {
  back: ['The king goes back', 'Queen to the h-file. She threatens mate where the pawn stood, and if the rook steps aside to make room the f-pawn falls with check.'],
  fwd: ['The king comes forward', 'The king has come out at your knight. The h-pawn goes up: its next step is a check that drives the king off.'],
  side: ['The king steps to the side', 'The knight moves and your other bishop gives check from behind it. Whatever the knight lands on, it keeps.'],
  no: ['They leave the bishop', 'You are a pawn up. The knight comes in anyway, or the bishop steps back out.'],
  takes: ['They take the knight', 'Take back. If it was their queen, you have won her for two pieces.'],
  corner: ['The king goes to the corner', 'The queen checks on the h-file and it is mate next move.'],
  other: ['Something else', 'Carry on with the attack: the queen to the h-file.']};
const TAC_BRS = ['back', 'fwd', 'side', 'no', 'takes', 'corner', 'other'];
const TAC_BRW = {back: 'King back', fwd: 'King forward', side: 'King to the side', no: 'Bishop left alone', takes: 'Knight taken', corner: 'King to the corner', other: 'Something else'};

function tacMerge(o, r){
  if (!r.tac) return; const a = o.tac || (o.tac = {p: {}}), b = r.tac; a.p = a.p || {};
  for (const id in (b.p || {})){ const x = a.p[id], y = b.p[id]; if (!x || (y[2] || 0) > (x[2] || 0)) a.p[id] = y.slice(); }
  for (const k of ['bz', 'dw']){ const x = a[k], y = b[k]; if (y) a[k] = x ? [Math.max(x[0] || 0, y[0] || 0), Math.max(x[1] || 0, y[1] || 0), Math.max(x[2] || 0, y[2] || 0)] : y.slice(); }
}
// the points: a position found once at the first try (counted from the record, never kept)
function tacXP(d){ let n = 0; const p = (d && d.tac && d.tac.p) || {}; for (const id in p) if ((p[id][1] || 0) > 0) n++; return n * XP.pos; }

const Tac = {
  rand: Math.random,
  rd(){ return (Prog.d && Prog.d.tac) || {p: {}}; },
  d(){ const d = Prog.d; if (!d.tac) d.tac = {p: {}}; if (!d.tac.p) d.tac.p = {}; return d.tac; },
  rec(id){ return (this.rd().p || {})[id] || null; },
  // new, miss (the last try went wrong), due (found before, time to see it again), ok
  state(id){ const r = this.rec(id); return !r ? 'new' : !r[3] ? 'miss' : (r[4] || 0) <= Date.now() ? 'due' : 'ok'; },
  found(id){ const r = this.rec(id); return !!r && (r[1] || 0) > 0; },
  // every item of a book whose position is on a line that is switched on
  all(s){
    const B = BOOKS[s]; if (!B || !B.tac || !B.tac.length || !N || !linesByNode) return [];      // (nothing until a book is on the page: the badges are counted at boot)
    const key = B.drillable; if (B._tc && B._tc.key === key) return B._tc.list;
    const list = withBook(s, () => B.tac.filter(x => N[x.n] && Train.through(x.n).length).map(x => Object.assign({s, ch: (Train.chapterAt(x.n) || {}).id || null}, x)));
    Object.defineProperty(B, '_tc', {value: {key, list}, writable: true, configurable: true, enumerable: false}); return list;
  },
  both(){ return this.all('w').concat(this.all('b')); },
  pool(f){ return this.both().filter(x => (x.k === 's' || x.k === 't') && (!f || f(x))); },
  gifts(br){ return this.both().filter(x => x.k === 'g' && (!br || x.b === br)); },
  byId(id){ if (!this._ix || this._ixw !== BOOKS.w.drillable || this._ixb !== BOOKS.b.drillable){ this._ix = new Map(this.both().map(x => [x.i, x])); this._ixw = BOOKS.w.drillable; this._ixb = BOOKS.b.drillable; } return this._ix.get(id) || null; },
  on(){ return this.both().length > 0; },
  weight(x){ return (x.r || 0.0001) * (x.p || 5); },
  // the curveballs a Train branch can meet: the other side's mistakes at a position that are not in the book
  shotsAt(s, n){ return this.all(s).filter(x => x.k === 's' && x.n === n && !x.bk); },
  hereAt(s, n){ return this.all(s).filter(x => x.n === n && (x.k === 's' || x.k === 't')); },
  tally(xs){ const t = {n: xs.length, ok: 0, miss: 0, due: 0, new: 0, found: 0}; for (const x of xs){ t[this.state(x.i)]++; if (this.found(x.i)) t.found++; } return t; },
  shuffle(a){ a = a.slice(); for (let i = a.length - 1; i > 0; i--){ const j = Math.floor(this.rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; },
  // a set from a pool: the ones missed first, then the ones due, then new ones by how often they come up (a shot and a
  // trap in turn, no position twice), then the ones known longest ago; played in a shuffled order
  pick(pool, n = TAC_SET){
    const st = x => this.state(x.i), last = x => (this.rec(x.i) || [])[2] || 0, out = [], seen = new Set(), take = (xs, max) => { for (const x of xs){ if (out.length >= n || max-- <= 0) break; const k = x.s + ':' + x.n; if (seen.has(k)) continue; seen.add(k); out.push(x); } };
    take(pool.filter(x => st(x) === 'miss').sort((a, b) => last(a) - last(b)), 3);
    take(pool.filter(x => st(x) === 'due').sort((a, b) => ((this.rec(a.i) || [])[4] || 0) - ((this.rec(b.i) || [])[4] || 0)), 2);
    const fresh = pool.filter(x => st(x) === 'new').sort((a, b) => this.weight(b) - this.weight(a)), A = fresh.filter(x => x.k !== 't'), B = fresh.filter(x => x.k === 't'), mix = [];
    for (let i = 0; i < Math.max(A.length, B.length); i++){ if (A[i]) mix.push(A[i]); if (B[i]) mix.push(B[i]); }
    // (a piece simply left hanging is the commonest kind by far: a quarter of a set at most, unless the pool is nothing else)
    let loose = 0; const cap = Math.ceil(n / 4);
    take(mix.filter(x => x.t !== 'loose' || loose++ < cap), n);
    take(pool.filter(x => st(x) !== 'new' && st(x) !== 'ok').sort((a, b) => last(a) - last(b)), n);
    take(pool.filter(x => st(x) === 'ok').sort((a, b) => last(a) - last(b)), n);
    return this.shuffle(out).map(x => x.i);
  },
  kindName(x){ return x.k === 't' ? 'Their shot' : x.k === 's' ? 'Your shot' : 'The Greek gift'; },
  where(x){ return withBook(x.s, () => { let nm = ''; try { nm = Openings.ofNode(x.n) || ''; } catch(e){} return nm || (CHAPTERS[x.ch] ? CHAPTERS[x.ch].name : ''); }); },

  // ---- a session: a set, the blitz, a drill of one answer of the king, or "does it work here?"
  start(o){
    const ids = (o.ids || []).filter(id => this.byId(id)); if (!ids.length) return;
    this.stop();
    S.tcs = {mode: o.mode || 'set', title: o.title || 'Tactics', ids, k: 0, out: [], back: o.back || 'home', score: 0, strikes: 0, left: TAC_BLITZ * 1000, go: false, run: 0, best: 0, t0: Date.now(), again: o};
    if (o.back !== 'tree') S.tr = null; this.run();
  },
  run(){
    const T = S.tcs, x = this.byId(T.ids[T.k]); if (!x){ return this.next(); }
    if (x.s !== SIDE) useSide(x.s);
    const pre = withBook(x.s, () => nodeUcis(x.n)), sol = x.l.split(' '), lead = x.k === 's' || x.k === 't', moves = lead ? [x.m].concat(sol) : sol, blitz = T.mode === 'blitz', works = T.mode === 'works';
    const fen0 = Review.fenAt(pre, pre.length), hero = (new Chess(fen0).turn() === 'w') === !lead ? 'w' : 'b';
    const D = {kind: 'rv', tac: x, side: x.s, me: x.s, hero, fen0, pre: blitz && lead ? pre.concat([x.m]) : pre, moves: blitz && lead ? sol : moves, h0: blitz && lead ? 0 : lead ? 1 : 0, off: blitz && lead ? 0 : lead ? 1 : 0, i: 0,
      last: blitz && lead ? x.m : pre[pre.length - 1] || null, opp: '', no: Math.floor(pre.length / 2) + 1, mistakes: 0, tries: 0, sel: null, busy: false, state: 'play', hint: null, flash: null, msg: '', feed: [], tname: T.title};
    if (blitz && lead) D.fen0 = fenAfter(fen0, [x.m]);
    if (blitz) D.nolead = true;
    if (works) D.moves = D.moves.slice(0, 6);      // (played out on the board once answered: the sacrifice, the king, the check, its answer and a move each)
    if (works){ D.ask = true; D.busy = true; D.arrows = [sol[0].slice(0, 4) + 'b']; }
    T.D = D; S.drill = S.drillState = D;
    S.view = 'drill'; render(); setHash(); if (!blitz || T.k === 0) pageTo(0);      // (renderDrill sets a review drill going: Review.advance, which is Tac.advance here)
  },
  mineAt(D, i = D.i){ return i % 2 === D.h0; },
  advance(){
    const D = S.drill, T = S.tcs; if (!D || !D.tac || S.view !== 'drill' || D.state !== 'play' || D.ask) return;
    if (Past.wait(D, () => this.advance())) return;
    if (D.i >= D.moves.length) return this.itemDone();
    if (this.mineAt(D)){ D.busy = false; D.tries = 0; renderDrillPanel(); return; }
    D.busy = true; const at = D.i, first = at === 0;
    setTimeout(() => { if (S.drill !== D || D.i !== at || D.state !== 'play') return;
      const u = D.moves[D.i]; D.i++; D.busy = false; D.flash = null;
      renderDrillBoard({u, meta: {}}); renderDrillPanel(); this.advance(); }, first ? 420 : PACE.opp + 120);
  },
  tryMove(u, to){
    const D = S.drill, T = S.tcs; if (!D || D.ask || D.state !== 'play') return;
    const x = D.tac, exp = D.moves[D.i], alt = (x.a && x.a[D.i - D.off]) || []; D.sel = null;
    if (T && T.mode === 'blitz' && !T.go){ T.go = true; T.at = performance.now(); this.tick(); }
    if (u === exp || alt.includes(u)){
      D.i++; D.flash = {sq: exp.slice(2, 4), ok: true}; D.hint = null; D.tries = 0;
      D.msg = u !== exp ? 'That wins too. The line goes on with its own move.' : '';
      if (T){ T.run++; T.best = Math.max(T.best, T.run); }
      renderDrillBoard(); renderDrillPanel();
      D.busy = true; setTimeout(() => { if (S.drill === D){ D.flash = null; this.advance(); } }, PACE.own);
      return;
    }
    if (T){ T.run = 0; }
    if (T && T.mode === 'blitz') return this.strike(D, to);
    if (D.tries === 0) D.mistakes++;
    D.tries++; D.flash = {sq: to, ok: false};
    if (D.tries >= 2){ D.hint = exp; D.shown = true; }
    D.msg = D.tries >= 2 ? 'The move is on the board. Play it.' : x.k === 't' ? `Not that. ${OPP} has something that wins at once.` : 'Not that. Something here wins at once.';
    renderDrillBoard(); renderDrillPanel();
    setTimeout(() => { if (S.drill === D && D.flash && !D.flash.ok){ D.flash = null; renderDrillBoard(); } }, 650);
  },
  // what is kept of a position: found at the first try it moves a box up and comes back later; missed, it comes back at once
  record(x, ok){
    const P = this.d().p, r = (P[x.i] || [0, 0, 0, 0, 0]).slice(), now = Date.now();
    r[0] = (r[0] || 0) + 1;
    if (ok){ r[1] = (r[1] || 0) + 1; r[3] = Math.min(TAC_DAYS.length, (r[3] || 0) + 1); r[4] = now + TAC_DAYS[r[3] - 1] * 864e5; } else { r[3] = 0; r[4] = now; }
    r[2] = now; P[x.i] = r;
  },
  itemDone(){
    const D = S.drill, T = S.tcs; if (!D || D.state === 'done' || D.counted) return; D.counted = true;
    const res = !D.mistakes ? 'ok' : D.shown ? 'shown' : 'miss';
    this.record(D.tac, res === 'ok'); if (T) T.out[T.k] = res;
    if (T && T.mode === 'blitz'){ T.score++; Prog.save(); this.paintBar(); return this.next(); }
    D.state = 'done'; D.busy = false; D.hint = null; if (res === 'ok') Sound.play('done');
    Prog.save(); render();
  },
  next(){
    const T = S.tcs; if (!T) return;
    if (T.mode === 'blitz' && T.k + 1 >= T.ids.length) return this.endBlitz();
    if (T.k + 1 < T.ids.length){ T.k++; return this.run(); }
    T.k = T.ids.length; this.close(T); render();
  },
  // a set is over: counted once
  close(T){
    if (T.closed) return; T.closed = true;
    const n = T.ids.length, ok = T.out.filter(r => r === 'ok').length; T.ok = ok; T.stars = ok === n ? 3 : ok >= n * .75 ? 2 : ok >= n / 2 ? 1 : 0;
    if (T.mode === 'works'){ const d = this.d(), b = d.dw || [0, 0, 0]; T.newBest = ok > (b[0] || 0) && n >= 4; d.dw = [Math.max(b[0] || 0, n >= 4 ? ok : 0), (b[1] || 0) + 1, Date.now()]; }
    if (ok === n && n >= 4 && !reduced && SET.anim !== false) setTimeout(() => { const h = document.querySelector('.tacsum'); if (h && typeof burst === 'function') burst(h, 26); }, 60);
    if (ok === n && n >= 4) Sound.play('win');
    Prog.save();
  },
  done(){ const T = S.tcs; return !!T && T.k >= T.ids.length; },
  leave(){ const T = S.tcs; Nav.back = performance.now(); this.stop(); S.tcs = null; S.drill = S.drillState = null; S.tac = T && T.back === 'tree' && S.tr ? null : {pg: T && T.back === 'gift' ? 'gift' : 'home'}; S.view = 'drill'; render(); setHash(); },
  stop(){ const T = S.tcs; if (T && T.timer){ clearInterval(T.timer); T.timer = null; } },
  // a session lives only on its own board: left by a tab or the browser's Back, it is over (what was found stays found)
  sync(){ const T = S.tcs; if (T && (S.view !== 'drill' || !S.drill || !S.drill.tac)){ this.stop(); S.tcs = null; if (S.drillState && S.drillState.tac) S.drillState = null; if (S.drill && S.drill.tac) S.drill = null; } },

  // ---- the blitz: three minutes on the clock from the first move, three strikes
  blitzIds(){
    const P = this.pool(), out = [], seen = new Set(), bag = P.map(x => [x, Math.sqrt(this.weight(x)) * (this.state(x.i) === 'miss' ? 2 : 1)]);
    while (bag.length && out.length < 90){ let tot = 0; for (const b of bag) tot += b[1]; let r = this.rand() * tot, k = 0; while (k < bag.length - 1 && (r -= bag[k][1]) > 0) k++; const x = bag.splice(k, 1)[0][0], key = x.s + ':' + x.n; if (seen.has(key)) continue; seen.add(key); out.push(x.i); }
    return out;
  },
  blitz(){ const ids = this.blitzIds(); if (ids.length) this.start({mode: 'blitz', title: 'Blitz', ids}); },
  tick(){
    const T = S.tcs; if (!T || T.timer) return;
    T.timer = setInterval(() => {
      if (S.tcs !== T){ clearInterval(T.timer); return; }
      const now = performance.now(), D = S.drill; if (T.go && !T.hold && !T.over && D && D.state === 'play' && document.visibilityState !== 'hidden') T.left -= now - T.at; T.at = now;
      if (T.left <= 0){ T.left = 0; this.paintBar(); return this.endBlitz(); }
      this.paintBar();
    }, 100);
  },
  clock(ms){ const s = Math.ceil(ms / 1000); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; },
  paintBar(){ const T = S.tcs; if (!T) return; const c = document.getElementById('tacClock'), s = document.getElementById('tacScore'), r = document.getElementById('tacRail');
    if (c){ c.textContent = this.clock(T.left); c.classList.toggle('low', T.left <= 20000); } if (s) s.textContent = T.score; if (r) r.style.setProperty('--p', Math.max(0, T.left / (TAC_BLITZ * 1000))); },
  strike(D, to){
    const T = S.tcs; T.strikes++; T.out[T.k] = 'miss'; this.record(D.tac, false); D.counted = true;
    D.flash = {sq: to, ok: false}; D.hint = D.moves[D.i]; D.busy = true; T.hold = true;
    renderDrillBoard(); const bar = document.querySelector('.upbar .tacbz'); if (bar) bar.outerHTML = this.barHTML();
    setTimeout(() => { if (S.tcs !== T) return; T.hold = false; T.at = performance.now(); if (T.strikes >= TAC_STRIKES) this.endBlitz(); else this.next(); }, 1150);
  },
  endBlitz(){
    const T = S.tcs; if (!T || T.over) return; T.over = true; this.stop();
    const d = this.d(), b = d.bz || [0, 0, 0]; T.newBest = T.score > (b[0] || 0) && T.score > 0; d.bz = [Math.max(b[0] || 0, T.score), (b[1] || 0) + 1, Date.now()];
    T.n = T.k + (T.out[T.k] ? 1 : 0); T.k = T.ids.length; T.closed = true;
    const D = S.drill; if (D){ D.state = 'done'; D.busy = false; }
    if (T.newBest) Sound.play('win');
    Prog.save(); render();
    if (T.newBest && !reduced && SET.anim !== false) setTimeout(() => { const h = document.querySelector('.tacsum'); if (h && typeof burst === 'function') burst(h, 26); }, 60);
  },
  barHTML(){ const T = S.tcs; return `<span class="tacbz" aria-live="off"><b class="tacclock ${T.left <= 20000 ? 'low' : ''}" id="tacClock" aria-label="Time left">${this.clock(T.left)}</b><span class="tacstr" role="img" aria-label="${T.strikes} of ${TAC_STRIKES} strikes">${Array.from({length: TAC_STRIKES}, (_, i) => `<i class="${i < T.strikes ? 'x' : ''}"></i>`).join('')}</span><b class="tacscore" id="tacScore" aria-label="Found">${T.score}</b></span>`; },

  // ---- does it work here? (the sacrifice where your book plays it, and where it only looks the same)
  answer(yes){
    const D = S.drill, T = S.tcs; if (!D || !D.ask) return; D.ask = false; D.ans = yes;
    const right = (D.tac.k === 'g') === yes; D.mistakes = right ? 0 : 1; D.arrows = null;
    this.record(D.tac, right); if (T){ T.out[T.k] = right ? 'ok' : 'miss'; T.run = right ? T.run + 1 : 0; T.best = Math.max(T.best, T.run); } D.counted = true;
    Sound.play(right ? 'done' : 'wrong'); renderDrillPanel();
    const step = () => { if (S.drill !== D) return; if (D.i >= D.moves.length){ D.state = 'done'; D.busy = false; Prog.save(); render(); return; }
      const u = D.moves[D.i]; D.i++; renderDrillBoard({u, meta: {}}); setTimeout(step, reduced ? 80 : 620); };
    setTimeout(step, 350);
  },
  worksIds(){
    const G = this.gifts(), yes = new Map(), pr = x => ({back: 0, fwd: 1, side: 2}[x.b] ?? 5);
    for (const x of G){ const k = x.s + ':' + x.n, y = yes.get(k); if (!y || pr(x) < pr(y)) yes.set(k, x); }
    const no = this.both().filter(x => x.k === 'x'), Y = this.shuffle([...yes.values()]), Nn = this.shuffle(no), out = [];
    for (let i = 0; out.length < TAC_SET && (Y[i] || Nn[i]); i++){ if (Nn[i]) out.push(Nn[i]); if (Y[i] && out.length < TAC_SET) out.push(Y[i]); }
    return this.shuffle(out).map(x => x.i);
  },

  // ---- a gift in the middle of a Train branch. Now and then, where the build found one, the other side does not play
  // the book's move: it plays a move players really make there, and it loses. Nothing says so. Seen, it is punished and
  // the branch goes back to its line; played past (the hand already on the book's next move), the panel says what it
  // was and the arrow shows it. It is no slip of the line and changes no star: it is a count of its own (T.cvn, T.cvok),
  // it counts for the run, and the position is kept as found or missed like any other.
  CV_ODDS: .6, CV_MAX: 2,
  curve(D, j){
    const T = S.trs; if (!T || D.again || D.tn || (D.teach && D.teach.size) || D.guided || window.__steady) return false;      // (__steady: a test that plays a session move for move)
    if (D.cvPlan === undefined){
      D.cvPlan = null;
      if ((T.cvn || 0) < this.CV_MAX && this.rand() < this.CV_ODDS){
        const n = LINES[D.id].n, xs = []; for (let i = D.s0; i < n.length - 1; i++) if (!isMine(N[n[i + 1]])) for (const x of this.shotsAt(SIDE, n[i])) xs.push(x);
        if (xs.length){ let tot = 0; for (const x of xs) tot += x.p || 5; let r = this.rand() * tot, k = 0; while (k < xs.length - 1 && (r -= xs[k].p || 5) > 0) k++; D.cvPlan = xs[k]; }
      }
    }
    const x = D.cvPlan; if (!x || x.n !== j || D.cvDone) return false;
    D.busy = true; D.msg = ''; const at = D.i;
    setTimeout(() => { if (S.drill !== D || D.i !== at || D.state !== 'play') return;
      const fen0 = nodeFen(j), w = Review.words(fen0, x.m);
      D.cv = {x, fen0, moves: [x.m].concat(x.l.split(' ')), i: 1, miss: false, over: false}; D.cvDone = true; D.busy = false; D.flash = null; D.hint = null; D.tries = 0; T.cvn = (T.cvn || 0) + 1;
      D.feed = (D.feed || []).slice(0, 1).concat([`<span class="ofeed"><b>${OPP}: ${esc(lc(w))}.</b></span>`]);
      renderDrillBoard({u: x.m, meta: {}}); renderDrillPanel(); }, PACE.opp);
    return true;
  },
  cvFen(D){ return fenAfter(D.cv.fen0, D.cv.moves.slice(0, D.cv.i)); },
  cvLegal(D){ return D.cv.over ? [] : new Chess(this.cvFen(D)).moves({verbose: true}).map(m => m.from + m.to + (m.promotion || '')); },
  cvTry(u, to){
    const D = S.drill, T = S.trs, c = D.cv; if (!c || c.over) return; const exp = c.moves[c.i], alt = (c.x.a && c.x.a[c.i - 1]) || []; D.sel = null;
    if (u === exp || alt.includes(u)){
      const first = c.i === 1 && !c.miss; c.i++; D.flash = {sq: exp.slice(2, 4), ok: true}; D.hint = null; D.msg = '';
      if (first){ c.caught = true; if (T) T.cvok = (T.cvok || 0) + 1; Train.hit(D, true); Sound.play('done'); }
      renderDrillBoard(); renderDrillPanel(); D.busy = true;
      setTimeout(() => { if (S.drill === D && D.cv === c){ D.flash = null; this.cvAdvance(D); } }, PACE.own);
      return;
    }
    if (!c.miss){ c.miss = true; Train.miss(D); }
    D.flash = {sq: to, ok: false}; D.hint = exp;
    renderDrillBoard(); renderDrillPanel();
    setTimeout(() => { if (S.drill === D && D.flash && !D.flash.ok){ D.flash = null; renderDrillBoard(); } }, 650);
  },
  cvAdvance(D){
    const c = D.cv; if (!c || S.drill !== D) return;
    if (c.i >= c.moves.length){ c.over = true; D.busy = false; this.record(c.x, !c.miss); Prog.save(); renderDrillBoard(); renderDrillPanel(); return; }
    if (c.i % 2 === 1){ D.busy = false; renderDrillPanel(); return; }
    const at = c.i; setTimeout(() => { if (S.drill !== D || D.cv !== c || c.i !== at) return; const u = c.moves[c.i]; c.i++; D.busy = false; renderDrillBoard({u, meta: {}}); this.cvAdvance(D); }, PACE.opp + 120);
  },
  cvBack(){
    const D = S.drill; if (!D || !D.cv || !D.cv.over) return;
    D.cv = null; D.hint = null; D.flash = null; D.msg = ''; D.feed = []; renderDrillBoard(); renderDrillPanel(); drillAdvance();
  },
  // what the panel says of it: nothing until it is caught or played past
  cvPanel(D){
    const c = D.cv, x = c.x, K = TAC_KIND[x.t] || TAC_KIND.win;
    if (!c.miss && !c.over && c.i <= 1) return '';
    if (c.over){
      let idea = ''; try { idea = Review.idea(fenAfter(c.fen0, [x.m]), c.moves[1], SIDE, x.m); } catch(e){}
      return `<div class="donebox taccv ${c.miss ? 'bad' : ''}"><h4>${c.miss ? 'A gift, played past' : 'Gift caught'}</h4>
        <p class="tackind"><b>${esc(K[0])}.</b> ${esc(x.t === 'mate' ? K[2] : idea || K[2])}</p><p class="tacmeta">${OPP}'s move is not in your book. ${x.p} in 100 players make it here.</p>
        <div class="lesson-actions"><button class="btn primary" type="button" data-cvgo>Back to your line</button></div></div>`;
    }
    return c.miss ? `<div class="tacplate shot"><span class="tactag">A gift</span><p class="tacask"><b>${OPP}'s move is not in your book.</b> It loses. The move is on the board.</p></div>`
      : `<div class="status ${D.busy ? 'wait' : ''}"><span class="bub"></span>Your move</div><p class="feedback"><b>Caught.</b> Carry on: it wins more.</p>`;
  },

  // ---- the tactics at a spot of an opening's tree (Train): the mistakes players make from here, yours and theirs
  hereHTML(s, at, mv){
    const xs = this.hereAt(s, at).concat(mv !== undefined ? this.hereAt(s, mv) : []).sort((a, b) => (b.p || 0) - (a.p || 0)).slice(0, 5); if (!xs.length) return '';
    const row = x => { const K = TAC_KIND[x.t] || TAC_KIND.win, w = Review.words(nodeFen(x.n), x.m), f = this.found(x.i);
      return `<button type="button" class="trnrep tacrep ${x.k === 't' ? 'trap' : 'shot'}" data-tachere="${x.i}"><span class="tacrt" aria-hidden="true"></span>
        <span class="trnl"><b>${x.k === 't' ? `Don't play ${esc(lc(w))}` : `If ${OPP} plays ${esc(lc(w))}`}</b><span class="trnsub">${esc(K[0])}${x.k === 't' ? ` for ${OPP}` : ''} · ${x.p} in 100 play it${f ? ' · found' : ''}</span></span><i class="trnchev" aria-hidden="true">›</i></button>`; };
    return `<div class="trnreps tachere"><p class="kicker">Tactics from here</p>${xs.map(row).join('')}</div>`;
  },
  wireHere(){ view.querySelectorAll('[data-tachere]').forEach(b => b.onclick = () => { const x = this.byId(b.dataset.tachere); if (x) this.start({mode: 'set', title: this.where(x) || 'Tactics', ids: [x.i], back: 'tree'}); }); },

  // ---- the panel beside the board
  upHTML(){ const T = S.tcs; return upBtn(T && T.mode === 'blitz' && !T.over ? 'Leave the blitz' : T && T.back === 'gift' ? 'The Greek gift' : T && T.back === 'tree' ? 'Back to the spot' : 'Tactics', 'id="tacLeave"') + (T && T.mode === 'blitz' && !T.over ? this.barHTML() : ''); },
  dotsHTML(T){ return `<span class="tacdots" role="img" aria-label="${T.out.filter(r => r === 'ok').length} found of ${T.ids.length}">${T.ids.map((id, i) => `<i class="${T.out[i] || ''} ${i === T.k ? 'cur' : ''}"></i>`).join('')}</span>`; },
  askHTML(D){
    const x = D.tac, T = S.tcs, fenB = Review.fenAt(D.pre, D.pre.length), blitz = T && T.mode === 'blitz';
    if (T && T.mode === 'works') return `<div class="tacplate gift"><span class="tactag">The Greek gift</span><p class="tacask"><b>Does the sacrifice work here?</b></p></div>`;
    if (x.k === 'g'){ const br = TAC_BR[x.b] || TAC_BR.other; return `<div class="tacplate gift"><span class="tactag">The Greek gift</span><p class="tacask"><b>${esc(br[0])}.</b> Play the sacrifice, then answer the king.</p></div>`; }
    const mw = blitz ? '' : Review.words(fenB, x.m).replace(/-/g, '\u2011');
    return x.k === 't'
      ? `<div class="tacplate trap"><span class="tactag">Their shot</span><p class="tacask"><b>You played the natural move${mw ? `: ${esc(lc(mw))}` : ''}.</b> It loses. Play ${OPP}'s move that shows why.</p></div>`
      : `<div class="tacplate shot"><span class="tactag">Your shot</span><p class="tacask"><b>${x.bk ? `${OPP} slipped` : `${OPP} left your book`}${mw ? `: ${esc(lc(mw))}` : ''}.</b> It loses. Find how.</p></div>`;
  },
  // what the line was, in words, once it is over: the kind with its one line, and what the first move did
  explainHTML(D){
    const x = D.tac, K = TAC_KIND[x.t] || TAC_KIND.win, sol = x.l.split(' '), fenA = x.k === 'g' || x.k === 'x' ? Review.fenAt(D.pre, D.pre.length) : fenAfter(Review.fenAt(nodeUcisOf(x), 1e3), [x.m]);
    let idea = ''; if (x.k !== 'g' && x.t !== 'mate') try { idea = Review.idea(fenA, sol[0], D.side, x.m || null); } catch(e){}
    if (x.t === 'mate' && sol.length > 1) idea = `Mate in ${Math.ceil(sol.length / 2)}.`;
    const book = x.k === 't' ? withBook(x.s, () => { const c = Train.mine(x.n); return c !== undefined ? N[c].l : ''; }) : '';
    const meta = x.k === 's' && !x.bk ? `${x.p} in 100 players make that move here.` : x.k === 't' ? `${x.p} in 100 players make that move here.${book ? ` Your book plays: ${esc(lc(book))}.` : ''}` : '';
    return `${x.k === 'g' ? `<p class="tacrule">${esc((TAC_BR[x.b] || TAC_BR.other)[1])}</p>` : `<p class="tackind"><b>${esc(K[0])}.</b> ${esc(K[2])}</p>`}
      ${idea ? `<p class="tacidea">${esc(idea)}</p>` : ''}${meta ? `<p class="tacmeta">${meta}</p>` : ''}`;
  },
  panelHTML(D){
    const T = S.tcs;
    if (T && this.done()) return this.sumHTML(T);
    const x = D.tac, over = D.state === 'done', works = T && T.mode === 'works', blitz = T && T.mode === 'blitz';
    const head = T ? `<div class="tachead"><p class="kicker">${esc(T.title)}</p>${blitz ? '' : this.dotsHTML(T)}</div>` : '';
    const where = blitz ? '' : `<p class="tacwhere">${esc(this.where(x))}</p>`;
    if (works){
      const right = !D.mistakes, yes = x.k === 'g';
      const verdict = D.ask ? '' : `<div class="tacverdict ${right ? 'ok' : 'bad'}"><h4>${yes ? 'It works' : 'Not yet'}</h4><p>${esc(yes ? 'Every answer of the king loses. The line on the board is one of them.' : this.whyNot(x))}</p></div>`;
      return `<div class="dpanel tacp">${head}${this.askHTML(D)}${where}
        ${D.ask ? `<div class="tacyn"><button class="btn big tacyes" type="button" id="tacYes" data-key="Y">It works</button><button class="btn big tacno" type="button" id="tacNo" data-key="N">Not yet</button></div>` : verdict}
        ${over ? `<div class="lesson-actions"><button class="btn primary" id="tacNext">${T.k + 1 >= T.ids.length ? 'See the result' : 'Next'}</button></div><div id="deng"></div>` : ''}</div>`;
    }
    const status = over || blitz ? '' : `<div class="status ${D.busy ? 'wait' : ''} ${D.tries ? 'bad' : ''}"><span class="bub"></span>${x.k === 't' ? `${OPP} to move: you play it` : 'Your move'}</div>`;
    const res = !D.mistakes ? 'ok' : D.shown ? 'shown' : 'miss';
    const one = T && T.ids.length === 1, doneBox = !over ? '' : `<div class="donebox tacdone ${res === 'ok' ? '' : 'bad'}"><h4>${res === 'ok' ? 'Found' : res === 'miss' ? 'Found at the second try' : 'Shown'}</h4>${this.explainHTML(D)}
      <div class="lesson-actions"><button class="btn primary" id="tacNext">${one ? (T.back === 'tree' ? 'Back to the spot' : 'Done') : T && T.k + 1 >= T.ids.length ? 'See the result' : 'Next'}</button></div><div id="deng"></div></div>`;
    if (over) return `<div class="dpanel tacp">${head}${doneBox}<p class="tacwas"><span class="tactag ${x.k === 't' ? 'trap' : x.k === 's' ? 'shot' : 'gift'}">${esc(this.kindName(x))}</span>${esc(this.where(x))}</p></div>`;
    return `<div class="dpanel tacp">${head}${this.askHTML(D)}${where}${status}
      <p class="feedback">${D.msg || '&nbsp;'}</p></div>`;
  },
  whyNot(x){
    const pc = {q: 'queen', r: 'rook', b: 'bishop', n: 'knight', p: 'pawn', k: 'king'}[x.pc] || 'piece';
    return x.b === 'takes' ? `Their ${pc} takes your knight when it checks, and the attack is over.`
      : x.b === 'fwd' ? 'The king comes forward and nothing follows: the queen has no check that matters.'
      : x.b === 'back' ? (x.q ? 'The king goes back, and when your queen comes they have an answer. You are a piece down.' : 'The king goes back and your queen cannot follow to the h-file. You are a piece down.')
      : 'The king gets away and you are a piece down.';
  },
  sumHTML(T){
    const n = T.mode === 'blitz' ? (T.n || 0) : T.ids.length, ok = T.mode === 'blitz' ? T.score : (T.ok || 0), rd = this.rd(), missed = T.ids.slice(0, n).filter((id, i) => T.out[i] && T.out[i] !== 'ok');
    const rows = T.ids.slice(0, n).map((id, i) => { const x = this.byId(id); if (!x || !T.out[i]) return ''; const K = TAC_KIND[x.t] || TAC_KIND.win;
      return `<li class="tacrow ${T.out[i]}"><i class="tacr" aria-hidden="true"></i><span><b>${esc(x.k === 'g' ? (TAC_BR[x.b] || TAC_BR.other)[0] : x.k === 'x' ? 'Not yet' : K[0])}</b><small>${esc(this.kindName(x))} · ${esc(this.where(x))}</small></span><span class="sr">${T.out[i] === 'ok' ? 'found' : 'missed'}</span></li>`; }).join('');
    const head = T.mode === 'blitz'
      ? `<h3 class="tacbig"><b class="tnum">${T.score}</b> found</h3><p class="tacsub">${T.newBest ? 'Your best blitz.' : `Your best: ${(rd.bz || [0])[0]}.`} ${T.strikes >= TAC_STRIKES ? 'Three strikes.' : 'Time.'}</p>`
      : `<h3 class="tacbig"><b class="tnum">${ok}</b> of ${n} ${T.mode === 'works' ? 'right' : 'found at the first try'}</h3>${T.mode === 'works' ? '' : `<p class="tacstars">${Train.starsHTML(T.stars || 0, 'big')}</p>`}`;
    return `<div class="dpanel tacp tacsum"><p class="kicker">${esc(T.title)}</p>${head}
      <div class="lesson-actions">${missed.length ? `<button class="btn primary" id="tacRedo">Again: the ${missed.length === 1 ? 'one' : missed.length} missed</button>` : ''}<button class="btn ${missed.length ? '' : 'primary'}" id="tacMore">${T.mode === 'blitz' ? 'Blitz again' : T.mode === 'works' ? 'Another round' : 'Another set'}</button><button class="btn" id="tacBack">${T.back === 'gift' ? 'The Greek gift' : T.back === 'tree' ? 'Back to the spot' : 'Tactics'}</button></div>
      ${rows ? `<ol class="tacrows">${rows}</ol>` : ''}</div>`;
  },
  wirePanel(){
    const D = S.drill, T = S.tcs, $ = id => document.getElementById(id);
    const lv = $('tacLeave'); if (lv) lv.onclick = () => this.leave();
    const nx = $('tacNext'); if (nx) nx.onclick = () => T && T.ids.length === 1 ? this.leave() : this.next();
    const y = $('tacYes'); if (y) y.onclick = () => this.answer(true);
    const n = $('tacNo'); if (n) n.onclick = () => this.answer(false);
    const bk = $('tacBack'); if (bk) bk.onclick = () => this.leave();
    const more = $('tacMore'); if (more) more.onclick = () => { const o = T.again, back = T.back; if (T.mode === 'blitz') return this.blitz(); if (T.mode === 'works') return this.start({mode: 'works', title: T.title, ids: this.worksIds(), back}); const ids = o.poolf ? this.pick(o.poolf()) : []; if (ids.length) this.start(Object.assign({}, o, {ids})); else this.leave(); };
    const redo = $('tacRedo'); if (redo) redo.onclick = () => { const n = T.mode === 'blitz' ? (T.n || 0) : T.ids.length, ids = T.ids.slice(0, n).filter((id, i) => T.out[i] && T.out[i] !== 'ok'); this.start({mode: T.mode === 'works' ? 'works' : 'set', title: T.mode === 'blitz' ? 'From your blitz' : T.title, ids, back: T.back, poolf: T.again.poolf}); };
  },

  // ---- the page: Train's other half
  segHTML(cur){ return this.on() ? `<div class="tacseg">${segHTML([['lines', 'Lines'], ['tactics', 'Tactics']], cur, 'trseg')}</div>` : ''; },
  wireSeg(){ view.querySelectorAll('[data-trseg]').forEach(b => b.onclick = () => { const t = b.dataset.trseg === 'tactics'; if (!!S.tac === t && !(S.tac && S.tac.pg !== 'home')) return; S.tac = t ? {pg: 'home'} : null; S.tr = null; render(); setHash(); }); },
  token(){ return 'drill.tactics' + (S.tac && S.tac.pg === 'gift' ? '.gift' : ''); },
  playToken(){ return 'drill.tactics' + (S.tcs && S.tcs.back === 'gift' ? '.gift' : '') + '.play'; },
  fromToken(h){ const p = h.split('.'); if (p[0] !== 'drill' || p[1] !== 'tactics') return false; S.tac = {pg: p[2] === 'gift' && this.gifts().length ? 'gift' : 'home'}; S.tr = null; return true; },
  meterHTML(t){ const pc = k => t.n ? t[k] / t.n * 100 : 0; return `<span class="trnmeter tacmeter" role="img" aria-label="${t.ok + t.due} found, ${t.miss} missed, ${t.new} new">${t.ok + t.due ? `<i class="m-solid" style="width:${pc('ok') + pc('due')}%"></i>` : ''}${t.miss ? `<i class="m-slip" style="width:${pc('miss')}%"></i>` : ''}${t.new ? `<i class="m-new" style="width:${pc('new')}%"></i>` : ''}</span>`; },
  teaseHTML(x){
    const fen = withBook(x.s, () => fenAfter(nodeFen(x.n), [x.m]));
    return `<div class="tactease ${x.k === 't' ? 'trap' : 'shot'}"><div class="tacboard">${boardSVG(fen.split(' ')[0], {mini: true, coords: false, flip: x.s === 'b', last: [x.m.slice(0, 2), x.m.slice(2, 4)]})}</div></div>`;
  },
  render(){ if (!this.on()){ S.tac = null; return Train.renderHome(); } if (S.tac && S.tac.pg === 'gift' && this.gifts().length) return this.renderGift(); S.tac = {pg: 'home'}; this.renderHome(); },
  renderHome(){
    const P = this.pool(), t = this.tally(P), rd = this.rd(), shots = P.filter(x => x.k === 's'), traps = P.filter(x => x.k === 't'), ts = this.tally(shots), tt = this.tally(traps);
    // the next set is dealt once and stands until something is played or switched (the page drawn again shows the same position)
    const sig = P.length + ':' + JSON.stringify(rd.p || {}).length + ':' + ((rd.bz || [])[1] || 0);
    if (!this.nextIds || this.nextSig !== sig || !this.nextIds.every(id => this.byId(id))){ this.nextIds = this.pick(P); this.nextSig = sig; }
    const ids = this.nextIds, first = this.byId(ids[0]), nMiss = P.filter(x => this.state(x.i) === 'miss').length, nDue = P.filter(x => this.state(x.i) === 'due').length;
    const G = this.gifts(), gpos = new Set(G.map(x => x.s + ':' + x.n)).size;
    const kinds = TAC_ORDER.map(k => [k, P.filter(x => x.t === k)]).filter(([k, xs]) => xs.length >= 3);
    const chRow = s => withBook(s, () => DATA.chapters.map(Ch => { const xs = P.filter(x => x.s === s && x.ch === Ch.id); if (!xs.length) return ''; const c = this.tally(xs), a = xs.filter(x => x.k === 's').length, b = xs.length - a;
      return `<button type="button" class="trnrow tacop" data-tacch="${s}:${Ch.id}"><span class="trnn"><b>${esc(Ch.name)}</b><i class="trnchev" aria-hidden="true">›</i></span>${this.meterHTML(c)}<span class="trnfoot"><span class="trnsay">${a ? plural(a, 'shot') : ''}${a && b ? ', ' : ''}${b ? plural(b, 'trap') : ''}${c.found ? ` · ${c.found} found` : ''}</span></span></button>`; }).join(''));
    const col = s => { const rows = chRow(s); return rows ? `<div class="trnbook" data-bk="${s}">${colHead(s)}${rows}</div>` : ''; };
    view.innerHTML = `<div class="trnpage tacpage">
      ${this.segHTML('tactics')}
      <section class="tachero" aria-label="The next set">
        ${first ? this.teaseHTML(first) : ''}
        <div class="tacheroX">
          <h2 class="tach">${first ? (first.k === 't' ? 'You played the natural move. It loses.' : `${first.s === 'w' ? 'Black' : 'White'} just ${first.bk ? 'slipped' : 'left your book'}. It loses.`) : 'Every position found.'}</h2>
          <p class="tacsubh">${t.n ? `${plural(TAC_SET, 'position')} from your own lines${nMiss ? `, ${nMiss === 1 ? 'the one' : `the ${Math.min(3, nMiss)}`} you missed first` : nDue ? `, ${Math.min(2, nDue)} to see again` : ''}.` : ''}</p>
          <div class="lesson-actions"><button class="btn big primary" type="button" id="tacGo">${t.found ? 'Next set' : 'Start'}</button><button class="btn big tacbzgo" type="button" id="tacBlitz"><span class="tacbzt" aria-hidden="true">3:00</span>Blitz${(rd.bz || [0])[0] ? `<small>best ${(rd.bz || [0])[0]}</small>` : ''}</button></div>
        </div>
      </section>
      <div class="tactwo">
        <div class="tacside shot"><p class="tacsn"><b class="tnum">${ts.found}</b><span>of ${ts.n}</span></p><p class="tacsl"><b>Your shots</b>their mistakes in your lines, found</p>${this.meterHTML(ts)}</div>
        <div class="tacside trap"><p class="tacsn"><b class="tnum">${tt.found}</b><span>of ${tt.n}</span></p><p class="tacsl"><b>Their shots</b>the traps in your lines, seen through</p>${this.meterHTML(tt)}</div>
      </div>
      ${G.length ? `<section class="trnsec" aria-label="Patterns"><p class="kicker">A pattern in your book</p>${this.giftCardHTML(G, gpos)}</section>` : ''}
      ${kinds.length ? `<section class="trnsec" aria-label="By kind"><p class="kicker">Pick a kind</p><div class="tackinds">${kinds.map(([k, xs]) => { const c = this.tally(xs); return `<button type="button" class="tackindb" data-tack="${k}"><b>${esc(TAC_KIND[k][1])}</b><span class="tnum">${c.found}/${c.n}</span></button>`; }).join('')}</div></section>` : ''}
      <section class="trnsec" aria-label="By opening"><p class="kicker">Pick an opening</p><div class="trnbooks">${col('w')}${col('b')}</div></section></div>`;
    this.wireSeg();
    const $ = id => document.getElementById(id);
    const go = $('tacGo'); if (go) go.onclick = () => this.start({mode: 'set', title: 'Tactics', ids: this.nextIds, poolf: () => this.pool()});
    const bz = $('tacBlitz'); if (bz) bz.onclick = () => this.blitz();
    view.querySelectorAll('[data-tack]').forEach(b => b.onclick = () => { const k = b.dataset.tack, f = () => this.pool(x => x.t === k); this.start({mode: 'set', title: TAC_KIND[k][1], ids: this.pick(f()), poolf: f}); });
    view.querySelectorAll('[data-tacch]').forEach(b => b.onclick = () => { const [s, ch] = b.dataset.tacch.split(':'), f = () => this.pool(x => x.s === s && x.ch === ch), nm = withBook(s, () => CHAPTERS[ch] ? CHAPTERS[ch].name : 'Tactics'); this.start({mode: 'set', title: nm, ids: this.pick(f()), poolf: f}); });
    const gg = $('tacGift'); if (gg) gg.onclick = () => { S.tac = {pg: 'gift'}; render(); setHash(); };
  },
  // the sacrifice drawn on the position your games reach most: the bishop's way in, the knight's check, the queen's road
  giftPic(G){
    const qh = x => { const l = x.l.split(' '); return x.b === 'back' && l[4] && l[4][2] === 'h' ? 0 : x.b === 'back' ? 1 : 2; };
    const x = G.slice().sort((a, b) => qh(a) - qh(b) || (b.r || 0) - (a.r || 0))[0]; if (!x) return null;
    const sol = x.l.split(' '), fen = withBook(x.s, () => nodeFen(x.n)), ar = [sol[0].slice(0, 4) + 'r']; let q = null;
    if (sol[2]) ar.push(sol[2].slice(0, 4) + 'g');
    try { const ch = new Chess(fen); for (let i = 0; i < sol.length; i++){ const m = ch.move(uciObj(sol[i])); if (!m) break; if (i % 2 === 0 && i >= 2 && m.piece === 'q'){ q = sol[i]; break; } } } catch(e){}
    if (q){ const qs = (() => { const ch = new Chess(fen); for (let f = 0; f < 64; f++){ const sq = 'abcdefgh'[f % 8] + (Math.floor(f / 8) + 1), p = ch.get(sq); if (p && p.type === 'q' && p.color === ch.turn()) return sq; } return null; })(); if (qs) ar.push(qs + q.slice(2, 4) + 'g'); }
    return {x, fen, ar};
  },
  giftCardHTML(G, gpos){
    const pic = this.giftPic(G), brs = TAC_BRS.filter(b => G.some(x => x.b === b)), c = this.tally(G);
    return `<button type="button" class="tacgift" id="tacGift">${pic ? `<span class="tacgb">${boardSVG(pic.fen.split(' ')[0], {mini: true, coords: false, flip: pic.x.s === 'b', arrows: pic.ar})}</span>` : ''}
      <span class="tacgx"><b class="tacgt">The Greek gift</b><span class="tacgw">The bishop gives itself up on the h-pawn to pull their king out. Your book plays it in ${plural(gpos, 'position')}.</span>
        <span class="tacgbr">${brs.map(b => { const xs = G.filter(x => x.b === b), f = xs.filter(x => this.found(x.i)).length; return `<i class="${f ? (f >= Math.min(3, xs.length) ? 'tgall' : 'tgsome') : ''}">${esc(TAC_BRW[b])}</i>`; }).join('')}</span></span><i class="trnchev" aria-hidden="true">›</i></button>`;
  },
  renderGift(){
    const G = this.gifts(), pic = this.giftPic(G), brs = TAC_BRS.filter(b => G.some(x => x.b === b)), no = this.both().filter(x => x.k === 'x'), rd = this.rd();
    const CHECK = [['bishop', 'Your bishop has a clear line to the h-pawn beside their castled king.'], ['knight', 'Your knight can check next move, and nothing of theirs takes it on that square.'],
      ['queen', 'Your queen can follow to the h-file.'], ['pawn', 'Their knight cannot get back in front of the king: your pawn keeps it out.']];
    const row = b => { const xs = G.filter(x => x.b === b), pos = new Set(xs.map(x => x.s + ':' + x.n)).size, c = this.tally(xs);
      return `<li class="tacbr"><div class="tacbrx"><b>${esc(TAC_BR[b][0])}</b><p>${esc(TAC_BR[b][1])}</p>${this.meterHTML(c)}<small>${plural(pos, 'position')}${c.found ? ` · ${c.found} found` : ''}</small></div><button class="btn ${c.found ? '' : 'primary'}" type="button" data-tacbr="${b}">${c.found ? 'Again' : 'Drill'}</button></li>`; };
    view.innerHTML = `<div class="crumbs">${upBtn('Tactics', 'id="tacUp"')}</div>
      <div class="tacgpage">
        <div class="tacgcol">${pic ? `<div class="tacgboard">${boardSVG(pic.fen.split(' ')[0], {coords: false, flip: pic.x.s === 'b', arrows: pic.ar})}</div><p class="tacgcap">${esc(this.where(pic.x))}</p>` : ''}</div>
        <div class="tacgtext">
          <h2 class="tach">The Greek gift</h2>
          <p class="tacsubh">The bishop gives itself up on the h-pawn. If the king takes, the knight checks and the queen follows.</p>
          <section class="trnsec"><p class="kicker">Before the bishop goes</p><ol class="taccheck">${CHECK.map(([k, t]) => `<li>${t}</li>`).join('')}</ol></section>
          <section class="trnsec"><p class="kicker">Then their king picks</p><ol class="tacbrs">${brs.map(row).join('')}</ol></section>
          ${no.length ? `<section class="trnsec"><p class="kicker">And when it only looks the same</p><div class="tacworks"><p><b>Does it work here?</b> Positions from your book: some where your book sacrifices, some where the sacrifice loses.${(rd.dw || [0])[0] ? ` Your best: ${(rd.dw || [0])[0]} of ${TAC_SET}.` : ''}</p><button class="btn" type="button" id="tacWorks">Try ${TAC_SET}</button></div></section>` : ''}
        </div></div>`;
    const $ = id => document.getElementById(id);
    $('tacUp').onclick = () => { Nav.back = performance.now(); S.tac = {pg: 'home'}; render(); setHash(); };
    view.querySelectorAll('[data-tacbr]').forEach(b => b.onclick = () => { const br = b.dataset.tacbr, seen = new Set(), f = () => this.gifts(br), xs = f().sort((a, c) => ({miss: 0, new: 1, due: 2, ok: 3}[this.state(a.i)] - {miss: 0, new: 1, due: 2, ok: 3}[this.state(c.i)]) || (c.r || 0) - (a.r || 0)).filter(x => { const k = x.s + ':' + x.n; if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, 6);
      this.start({mode: 'set', title: TAC_BR[br][0], ids: xs.map(x => x.i), back: 'gift', poolf: f}); });
    const w = $('tacWorks'); if (w) w.onclick = () => this.start({mode: 'works', title: 'Does it work here?', ids: this.worksIds(), back: 'gift'});
  }
};
const nodeUcisOf = x => withBook(x.s, () => nodeUcis(x.n));

// the review drill's hooks hand over when the drill on the board is a tactic
(() => {
  const R = Review, t = R.tryRv.bind(R), a = R.advance.bind(R), p = R.panelHTML.bind(R), w = R.wirePanel.bind(R), f = R.finish.bind(R);
  const on = () => S.drill && S.drill.tac;
  R.tryRv = (u, to) => on() ? Tac.tryMove(u, to) : t(u, to);
  R.advance = () => on() ? Tac.advance() : a();
  R.panelHTML = D => D && D.tac ? Tac.panelHTML(D) : p(D);
  R.wirePanel = () => on() ? Tac.wirePanel() : w();
  R.finish = () => on() ? Tac.itemDone() : f();
})();
// Enter goes on; Y and N answer "does it work here?"
document.addEventListener('keydown', e => {
  if (!S.tcs || S.view !== 'drill' || e.repeat || e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test((e.target && e.target.tagName) || '')) return;
  if (typeof Settings !== 'undefined' && Settings.isOpen && Settings.isOpen()) return;
  const D = S.drill, k = e.key.toLowerCase();
  if (D && D.ask && (k === 'y' || k === 'n')){ e.preventDefault(); Tac.answer(k === 'y'); }
  else if (e.key === 'Enter' && !(e.target && e.target.closest && e.target.closest('button,a'))){ const b = document.getElementById('tacNext') || document.querySelector('.tacsum .btn.primary'); if (b){ e.preventDefault(); b.click(); } }
});
document.addEventListener('click', e => { const b = e.target && e.target.closest ? e.target.closest('[data-cvgo]') : null; if (b) Tac.cvBack(); });
document.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.repeat && S.view === 'drill' && S.drill && S.drill.cv && S.drill.cv.over && !(e.target && e.target.closest && e.target.closest('button,a,input,textarea'))){ e.preventDefault(); Tac.cvBack(); } });
