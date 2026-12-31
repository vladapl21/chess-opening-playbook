/* Quizzes: the book as a catalogue of tests (the sixth tab). A colour, an opening, its variations (the parts of the
   book), and in each variation quizzes of about ten lines, cut in the tree's order so a quiz is one corner of the tree;
   at the foot of an opening the final exams (each variation's, and the opening's own), and under a colour's openings
   that colour's final. A quiz is its lines from memory in one sitting, in a new order each time: the first from move
   one, each of the others from where it leaves the ones already played, so a move is asked once. Every line is marked
   (clean is full marks; a line with a slip loses a flat tenth and each slip's cost against the line's length; a move
   missed twice costs more), the marks are weighted by the moves each line asked for, and the sitting ends on a report
   card with a letter grade. What is kept is each quiz's best mark (Prog.d.qz[key] = [best, sittings, when, last]),
   which the catalogue shows beside every quiz and exam. A sitting that is left is dropped: nothing of it is kept but
   the lines already played, which count as lines played from memory always do. */
function qzMerge(o, r){
  if (!o.qz && !r.qz) return;
  const x = o.qz || {}, y = r.qz || {}, m = {};
  for (const k of new Set(Object.keys(x).concat(Object.keys(y)))){ const a = x[k], b = y[k];
    if (!a || !b){ m[k] = (a || b).slice(); continue; }
    const nw = (b[2] || 0) > (a[2] || 0) ? b : a;      // the best of the two, the sittings of whichever has more, the last of the newer
    m[k] = [Math.max(a[0] || 0, b[0] || 0), Math.max(a[1] || 0, b[1] || 0), Math.max(a[2] || 0, b[2] || 0), nw[3] || 0]; }
  o.qz = m;
}
// the points of the quizzes: one sum for each quiz passed and each exam passed (the lines themselves earn as lines do)
function qzXP(d){ let x = 0; const q = (d && d.qz) || {}; for (const k in q){ const b = (q[k] && q[k][0]) || 0; if (k[0] === 'q'){ if (b >= 70) x += XP.quiz; } else if (b >= 80) x += XP.exam; } return x; }

const Qz = {
  PASS: 70, EXAM: 80, SIZE: 10, HOLD: 2800,
  GR: [[97, 'A+'], [93, 'A'], [90, 'A−'], [87, 'B+'], [83, 'B'], [80, 'B−'], [77, 'C+'], [73, 'C'], [70, 'C−'], [60, 'D'], [0, 'F']],
  PTS: {'A+': 4, 'A': 4, 'A−': 3.7, 'B+': 3.3, 'B': 3, 'B−': 2.7, 'C+': 2.3, 'C': 2, 'C−': 1.7, 'D': 1, 'F': 0},
  rand: Math.random, cardOn: false, fresh: null, tm: [],
  letter(p){ return this.GR.find(([m]) => p >= m)[1]; },
  tone(p){ return p >= 90 ? 'a' : p >= 80 ? 'b' : p >= 70 ? 'c' : p >= 60 ? 'd' : 'f'; },
  // one line's mark, of 1: its moves asked, what each slip cost (Rating.cost: a sound move .3, a mistake about 1, a
  // blunder 1.6, a move missed twice .4 more), and whether a move had to be shown
  mark(n, costs, twice){ if (!costs.length) return 1; const C = costs.reduce((a, b) => a + b, 0); return Math.max(0, Math.round((1 - (twice ? .25 : .1) - 1.6 * C / (Math.max(1, n) + 2)) * 100) / 100); },
  busy(){ return !!S.qzs || this.cardOn; },
  /* ---- the catalogue: a colour's openings, their variations, the quizzes and the exams, read once from the book */
  cat(s){
    const B = BOOKS[s]; if (B._qz && B._qzOf === B.drillAll) return B._qz;
    const nd = B.nodes, T = Lines.tree(s).T, part = Object.fromEntries((B.parts || []).map(p => [p.id, p])), ltitle = Object.fromEntries(B.lessons.map(L => [L.id, L.title]));
    const ord = new Map(), key = l => { let k = ord.get(l.id); if (!k){ k = l.n.map(i => { const p = nd[i].p; return p === null || p === undefined ? 0 : (nd[p].k || []).indexOf(i); }); ord.set(l.id, k); } return k; };
    const cmp = (a, b) => { const x = key(a), y = key(b); for (let i = 0; i < x.length && i < y.length; i++) if (x[i] !== y[i]) return x[i] - y[i]; return x.length - y.length; };      // the tree's own order: neighbours share their first moves
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const ops = T.map(({C, les}) => {
      const vars = [], groups = [];
      for (const pid of C.parts){ const lines = les.filter(x => x.L.part === pid).flatMap(x => x.lines).slice().sort(cmp); if (lines.length) groups.push({pid, lines, also: []}); }
      // a variation of one line is no quiz of its own: the line joins the variation beside it (the one before it, else
      // the one after), in the tree's order with that one's lines
      for (let i = 0; i < groups.length && groups.length > 1; ){
        if (groups[i].lines.length > 1){ i++; continue; }
        const j = i > 0 ? i - 1 : 1, g = groups[j]; g.lines = g.lines.concat(groups[i].lines).sort(cmp); g.also = g.also.concat(groups[i].pid, groups[i].also); groups.splice(i, 1);
      }
      for (const {pid, lines, also} of groups){
        // as many quizzes as makes them nearest to ten lines each, the lines shared out evenly
        const n = lines.length, q = Math.max(1, Math.round(n / this.SIZE)), base = Math.floor(n / q), extra = n % q, quizzes = []; let at = 0;
        for (let k = 0; k < q; k++){ const sz = base + (k < extra ? 1 : 0), ls = lines.slice(at, at + sz); at += sz;
          const names = [...new Set(ls.map(l => ltitle[l.lesson]).filter(Boolean))];
          quizzes.push({key: `q:${s}:${pid}:${k + 1}`, kind: 'quiz', k: k + 1, ids: ls.map(l => l.id), sub: names.slice(0, 2).join(' · ') + (names.length > 2 ? ` +${names.length - 2}` : '')}); }
        vars.push({id: pid, also, name: (part[pid] || {}).title || C.name, ids: lines.map(l => l.id), quizzes, exam: q >= 2 ? {key: `v:${s}:${pid}`, kind: 'var', n: clamp(Math.round(n * .4), 8, 20)} : null});
      }
      const ids = vars.flatMap(v => v.ids), nq = vars.reduce((a, v) => a + v.quizzes.length, 0);
      return {C, id: C.id, name: C.name, vars, ids, nq, exam: nq >= 2 ? {key: `o:${s}:${C.id}`, kind: 'open', n: clamp(Math.round(ids.length * .3), 10, 24)} : null};
    }).filter(o => o.vars.length);
    const total = ops.reduce((a, o) => a + o.ids.length, 0);
    B._qzOf = B.drillAll;
    return (B._qz = {s, ops, nq: ops.reduce((a, o) => a + o.nq, 0), exam: ops.length >= 2 ? {key: 's:' + s, kind: 'side', n: clamp(Math.round(total * .06), 16, 30)} : null});
  },
  keys(o){ return o.vars.flatMap(v => v.quizzes.map(q => [q.key, 0]).concat(v.exam ? [[v.exam.key, 1]] : [])).concat(o.exam ? [[o.exam.key, 1]] : []); },
  sideKeys(s){ const c = this.cat(s); return c.ops.flatMap(o => this.keys(o)).concat(c.exam ? [[c.exam.key, 1]] : []); },
  rd(){ return (Prog.d && Prog.d.qz) || {}; },
  rec(k){ return this.rd()[k] || null; },
  // of a list of [key, is it an exam]: how many there are, were sat and were passed, and the grade point average of the best marks
  tally(keys){ const d = this.rd(); let taken = 0, passed = 0, pts = 0;
    for (const [k, ex] of keys){ const r = d[k]; if (!r) continue; taken++; if (r[0] >= (ex ? this.EXAM : this.PASS)) passed++; pts += this.PTS[this.letter(r[0])]; }
    return {n: keys.length, taken, passed, gpa: taken ? pts / taken : null}; },
  // a quiz or an exam by its key: what it is called, where it belongs and the lines it is made of
  find(key){
    const [k, s, a, b] = String(key).split(':'), c = BOOKS[s] && this.cat(s); if (!c) return null;
    if (k === 's') return c.exam ? {it: c.exam, s, ch: null, name: `The ${sideName(s)} final`, sub: 'Every opening', pool: c.ops.map(o => o.ids)} : null;
    if (k === 'o'){ const o = c.ops.find(x => x.id === a); return o && o.exam ? {it: o.exam, s, ch: o.id, name: `${o.name}: the final`, sub: 'Every variation', pool: o.vars.map(v => v.ids)} : null; }
    for (const o of c.ops) for (const v of o.vars){ if (v.id !== a) continue;
      if (k === 'v') return v.exam ? {it: v.exam, s, ch: o.id, name: `${v.name}: the final`, sub: o.name, pool: v.quizzes.map(q => q.ids)} : null;
      const q = v.quizzes[+b - 1]; return q ? {it: q, s, ch: o.id, name: (v.quizzes.length > 1 ? `Quiz ${q.k} · ` : '') + v.name, sub: o.name, ids: q.ids} : null; }
    return null;
  },
  shuffle(a){ for (let i = a.length - 1; i > 0; i--){ const j = Math.floor(this.rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; },
  // an exam's paper: a share of every group (a quiz, a variation, an opening), the lines met more often likelier
  draw(s, pool, n){
    pool = pool.filter(g => g.length); const total = pool.reduce((a, g) => a + g.length, 0); n = Math.min(n, total);
    const w = id => Math.sqrt(Rating.reach(s, id) || 1e-6) + .02, floor = n >= pool.length ? 1 : 0;
    const quota = pool.map(g => Math.min(g.length, Math.max(floor, Math.floor(n * g.length / total)))); let left = n - quota.reduce((a, b) => a + b, 0);
    for (let guard = 0; left !== 0 && guard < 2000; guard++){
      if (left > 0){ let bi = -1; pool.forEach((g, i) => { if (quota[i] < g.length && (bi < 0 || g.length - quota[i] > pool[bi].length - quota[bi])) bi = i; }); if (bi < 0) break; quota[bi]++; left--; }
      else { let bi = -1; quota.forEach((q, i) => { if (q > floor && (bi < 0 || q > quota[bi])) bi = i; }); if (bi < 0) break; quota[bi]--; left++; }
    }
    return pool.flatMap((g, i) => g.map(id => [Math.pow(this.rand(), 1 / w(id)), id]).sort((x, y) => y[0] - x[0]).slice(0, quota[i]).map(x => x[1]));
  },
  /* ---- a sitting */
  open(key){
    const f = this.find(key); if (!f || this.cardOn) return;
    this.begin({key, s: f.s, ch: f.ch, kind: f.it.kind, name: f.name, sub: f.sub, ids: this.shuffle(f.ids ? f.ids.slice() : this.draw(f.s, f.pool, f.it.n))});
  },
  begin(o){
    if (o.s !== SIDE) useSide(o.s);
    S.qz = {s: o.s, ch: o.ch || null}; this.fresh = null;
    S.qzs = {key: o.key, s: o.s, ch: o.ch || null, kind: o.kind, name: o.name, sub: o.sub || '', ids: o.ids.filter(id => LINES[id]), k: 0, res: [], t0: Date.now()};
    if (!S.qzs.ids.length){ S.qzs = null; return; }
    this.run();
  },
  // where a line starts: the deepest spot it shares with a line already played in this sitting (0: from move one)
  spot(T, k){ const n = LINES[T.ids[k]].n; let s0 = 0; for (let j = 0; j < k; j++){ const m = LINES[T.ids[j]].n; let c = 0; while (c < n.length && c < m.length && n[c] === m[c]) c++; s0 = Math.max(s0, c - 1); } return s0; },
  mine(id, s0){ const n = LINES[id].n, me = SIDE === 'w' ? 1 : 0; let m = 0; for (let i = s0 + 1; i < n.length; i++) if (N[n[i]].w === me) m++; return m; },      // (by the book's colour: the page's own side may not be set yet)
  run(){
    const T = S.qzs; if (!T) return;
    // a line an earlier one already played to its end has nothing left to ask: it is passed over, with nothing marked
    while (T.k < T.ids.length && this.mine(T.ids[T.k], this.spot(T, T.k)) === 0){ T.res[T.k] = {id: T.ids[T.k], n: 0, slips: 0, c: 0, twice: false, mark: 1, skip: true}; T.k++; }
    if (T.k >= T.ids.length) return this.finish();
    const id = T.ids[T.k], s0 = this.spot(T, T.k);
    S.drill = S.drillState = {kind: 'line', side: SIDE, qz: true, guided: false, id, i: s0, s0, mistakes: 0, tries: 0, sel: null, busy: false, msg: '', state: 'play', hint: null, flash: null, unit: null, daily: false, said: null, tour: false, rv: null, t0: Date.now()};
    Why.warm();
    S.view = 'drill'; render(); setHash(); pageTo(0);
    setTimeout(() => { if (S.qzs === T && S.drill && S.drill.qz && S.drill.id === id && !S.drill.qzEnd) drillAdvance(); }, PACE.start);
  },
  // a line is over (finishLine): it is marked, counted as a line played from memory is, and the next one starts by itself
  lineDone(D){
    const T = S.qzs; if (!T || D.qzEnd) return;
    D.qzEnd = true; D.busy = true; D.hint = null;      // (still in play to everything that waits for a drill to be over: the coach, a badge, a level)
    const n = LINES[D.id].n, at = (D.slipAt || []).map(([i]) => n[i - 1]), W = D.whys || {}, M = D.missed || {};
    const costs = at.map(p => Rating.cost(W[p], M[p] || 1)), twice = at.some(p => (M[p] || 1) >= 2), mine = this.mine(D.id, D.s0 || 0);
    D.grade = Rating.ofLine(D); Prog.record(D.id, D.mistakes === 0, D.slipAt, {g: D.grade.g});
    T.res[T.k] = {id: D.id, n: mine, slips: costs.length, c: costs.reduce((a, b) => a + b, 0), twice, mark: this.mark(mine, costs, twice)};
    if (!costs.length) Sound.play('done');
    renderDrillPanel(); renderDrillBoard();
    const tm = setTimeout(() => { if (S.qzs === T) this.next(); }, costs.length ? 1150 : 700); this.tm.push(tm);
  },
  next(){ const T = S.qzs; if (!T) return; T.k++; if (T.k < T.ids.length) this.run(); else this.finish(); },
  score(T){ let tot = 0, got = 0, slips = 0, bad = 0; for (const r of T.res){ if (!r || r.skip) continue; tot += Math.max(1, r.n); got += Math.max(1, r.n) * r.mark; slips += r.slips; if (r.slips) bad++; } return {pct: tot ? Math.round(100 * got / tot) : 100, moves: tot, slips, bad, lines: T.res.filter(r => r && !r.skip).length}; },
  finish(){
    const T = S.qzs; if (!T) return;
    const sc = this.score(T), d = Prog.d.qz || (Prog.d.qz = {}), old = d[T.key] || null, exam = T.kind !== 'quiz';
    T.done = Object.assign(sc, {g: this.letter(sc.pct), old: old ? old[0] : null, first: !old, best: !old || sc.pct > old[0], exam, pass: sc.pct >= (exam ? this.EXAM : this.PASS)});
    this.cardOn = true;      // (before the save: the points, a level and a badge wait behind the card)
    d[T.key] = [Math.max(old ? old[0] : 0, sc.pct), (old ? old[1] : 0) + 1, Date.now(), sc.pct]; Prog.save();
    // the catalogue is drawn under the card, at the place the quiz belongs to, so the card can hand its grade to the tile
    S.qzs = null; S.drill = S.drillState = null; S.view = 'quizzes'; S.qz = {s: T.s, ch: T.ch}; this.fresh = T.key;
    render(); setHash();
    this.card(T);
  },
  leave(){ const T = S.qzs; Nav.back = performance.now(); this.drop(); S.view = 'quizzes'; if (T) S.qz = {s: T.s, ch: T.ch}; render(); setHash(); },
  // the sitting is dropped (left by the bar, a tab or the browser's Back): nothing of it is kept
  drop(){ this.tm.forEach(clearTimeout); this.tm = []; if (S.qzs){ S.qzs = null; if (S.drillState && S.drillState.qz) S.drillState = null; if (S.drill && S.drill.qz) S.drill = null; } },
  // from render(): a sitting lives only on its own board, and the living boards only on the catalogue
  sync(){ if (S.qzs && !(S.view === 'drill' && S.drillState && S.drillState.qz)) this.drop(); else if (!S.qzs && S.drillState && S.drillState.qz) S.drillState = null; if (S.view !== 'quizzes') this.Live.stop(); },
  upHTML(){ const T = S.qzs; return upBtn('Leave the quiz', 'id="qzLeave"', esc(T ? T.name : '')); },
  panelHTML(D){
    const T = S.qzs; if (!T) return '<div class="dpanel wpanel qzpanel"></div>';
    const of = T.ids.length, k = Math.min(T.k, of - 1), n = LINES[D.id].n, over = !!D.qzEnd, me = SIDE === 'w' ? 1 : 0;
    const pips = T.ids.map((x, i) => { const r = T.res[i]; return `<i class="${i === T.k && !over ? 'cur' : ''} ${r ? (r.slips ? (r.twice ? 'bad' : 'slip') : 'ok') : ''}"></i>`; }).join('');
    const mineN = this.mine(D.id, D.s0 || 0), doneN = n.slice((D.s0 || 0) + 1, D.i + 1).filter(i => N[i].w === me).length, name = Openings.ofNode(dNode());
    const head = `<div class="qzhead"><p class="kicker">${esc(T.name)}</p><span class="qzpips ${of > 16 ? 'many' : ''}" aria-hidden="true">${pips}</span></div>
      <h3>Line ${k + 1} <small>of ${of}</small></h3>${name ? `<p class="wopn">${esc(name)}</p>` : ''}<div class="progressbar" aria-hidden="true"><i style="width:${Math.round((T.k + (over ? 1 : doneN / Math.max(1, mineN))) / of * 100)}%"></i></div>`;
    if (over){ const r = T.res[T.k] || {}; return `<div class="dpanel wpanel qzpanel">${head}<p class="qzres ${r.slips ? 'bad' : 'ok'}" role="status">${r.slips ? plural(r.slips, 'slip') : 'Clean'}</p></div>`; }
    return `<div class="dpanel wpanel qzpanel">${head}<div class="status ${D.busy ? 'wait' : ''} ${D.tries ? 'bad' : ''}"><span class="bub"></span>Your move</div>
      ${D.why ? Why.html(D.why) : `<p class="feedback">${D.msg || (D.feed && D.feed.length ? D.feed.join('') : '&nbsp;')}</p>${Wn.drill(D)}`}</div>`;
  },
  wirePanel(){ const ws = document.getElementById('whyShow'); if (ws) ws.onclick = () => Why.show(renderDrillPanel); },
  // the grade as a stamp: red, with a thick dark outline, in a ring
  stampSVG(g){ const two = g.length > 1; return `<svg viewBox="0 0 200 200" aria-hidden="true"><circle class="qs0" cx="100" cy="100" r="84"/><circle class="qs1" cx="100" cy="100" r="84"/><text class="qs2 ${two ? 'two' : ''}" x="${two ? 97 : 100}" y="104" text-anchor="middle" dominant-baseline="central">${g}</text></svg>`; },
  /* ---- the report card: the lines ticked off one by one, the mark counted up, the grade stamped on in red; then the
     card hands the grade to the quiz's tile in the catalogue, which is already drawn under it */
  card(T){
    const R = T.done, old = document.getElementById('qzcard'); if (old) old.remove();
    const rows = T.res.filter(r => r && !r.skip).map((r, i) => `<li class="${r.slips ? (r.twice ? 'bad' : 'slip') : 'ok'}" style="--i:${i}"><i aria-hidden="true">${r.slips ? '!' : ICON.check}</i><span>${esc(Train.branchName(r.id))}</span><em>${r.slips ? plural(r.slips, 'slip') + (r.twice ? ', a move shown' : '') : 'Clean'}</em><b class="tnum">${Math.round(r.mark * 100)}</b></li>`).join('');
    const was = R.old === null ? '' : R.best ? `Your best was ${this.letter(R.old)}` : `Your best is still ${this.letter(R.old)} (${R.old}%)`;
    const el = document.createElement('div'); el.id = 'qzcard'; el.className = 'qzcardback'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', `Report card: ${T.name}, grade ${R.g}, ${R.pct} percent`);
    el.innerHTML = `<div class="qzpaper tone-${this.tone(R.pct)}" id="qzPaper"><span class="qzclip" aria-hidden="true"></span>
      <p class="qzph">Report card</p><h3>${esc(T.name)}</h3><p class="qzpsub">${esc(T.sub)} · ${sideName(T.s)}</p>
      <ol class="qzrows" id="qzRows">${rows}</ol>
      <div class="qzsum"><span class="qzpct tnum" id="qzPct">0%</span><span class="qzsumtx"><b>${plural(R.lines, 'line')} · ${plural(R.moves, 'move')}</b><span>${R.slips ? plural(R.slips, 'slip') + ' in ' + plural(R.bad, 'line') : 'Not one slip'}</span></span><div class="qzstamp" id="qzStamp" aria-hidden="true">${this.stampSVG(R.g)}</div></div>
      <p class="qzverdict" id="qzVerdict">${R.exam ? (R.pass ? '<b class="ok">Passed</b>' : `<b class="no">Not passed</b> The pass mark is ${this.letter(this.EXAM)}`) : R.best && !R.first ? '<b class="ok">New best</b>' : R.first ? '' : ''}${was ? ` <span>${esc(was)}</span>` : ''}</p>
      <div class="qzacts"><button class="btn primary" type="button" id="qzGo"><span>Continue</span><i class="qzwait" aria-hidden="true"></i></button><button class="btn" type="button" id="qzAgain">Sit it again</button></div></div>`;
    document.body.appendChild(el); document.documentElement.classList.add('qzon');
    const paper = el.querySelector('#qzPaper'), pct = el.querySelector('#qzPct'), stamp = el.querySelector('#qzStamp'), later = (fn, ms) => { const t = setTimeout(fn, ms); this.tm.push(t); return t; };
    const still = reduced || !SET.anim, n = T.res.filter(r => r && !r.skip).length, step = Math.max(28, Math.min(95, 1300 / Math.max(1, n))), tRows = still ? 0 : 260 + n * step;
    const count = () => { const t0 = performance.now(), D = 620; const f = () => { const u = Math.min(1, (performance.now() - t0) / D); pct.textContent = Math.round(R.pct * (1 - Math.pow(1 - u, 3))) + '%'; if (u < 1 && el.isConnected) requestAnimationFrame(f); }; f(); };
    const slam = () => { el.classList.add('graded'); paper.classList.add('thud'); Sound.play(R.pct >= this.PASS ? 'win' : 'wrong'); if (typeof Mini !== 'undefined') Mini.buzz(R.pct >= 90 ? [18, 40, 18] : 22);
      if (R.pct >= 90 && typeof burst === 'function') burst(stamp, 22, 'qzburst'); };
    if (still){ el.classList.add('shown', 'graded', 'still'); pct.textContent = R.pct + '%'; }
    else {
      requestAnimationFrame(() => el.classList.add('shown')); el.style.setProperty('--step', step + 'ms');
      for (let i = 0; i < n && step >= 40; i++) later(() => Sound.play('tick'), 180 + i * step);      // a tick a row, as it is marked
      later(count, tRows); later(slam, tRows + 640);
      // then the card goes by itself, unless it is being read (a tap on it keeps it)
      later(() => { if (!el.classList.contains('stay')){ el.classList.add('going'); el.style.setProperty('--hold', this.HOLD + 'ms'); this.auto = later(() => this.cardClose(true), this.HOLD); } }, tRows + 1500);
    }
    paper.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; el.classList.add('stay'); el.classList.remove('going'); clearTimeout(this.auto); });
    el.addEventListener('click', e => { if (e.target === el) this.cardClose(true); });
    el.querySelector('#qzGo').onclick = () => this.cardClose(true);
    el.querySelector('#qzAgain').onclick = () => { this.cardClose(false); this.open(T.key); };
    this.cardT = T; el.querySelector('#qzGo').focus({preventScroll: true});
    if (Nav.on && !Nav.busy) setHash();
  },
  cardClose(fly){
    const el = document.getElementById('qzcard'); if (!el || !this.cardOn) return;
    this.tm.forEach(clearTimeout); this.tm = []; this.cardOn = false; document.documentElement.classList.remove('qzon');
    const T = this.cardT, stamp = el.querySelector('#qzStamp'), tile = T && view.querySelector(`[data-qzkey="${T.key}"]`), to = tile && tile.querySelector('.qzg');
    const done = () => { el.remove(); if (tile){ tile.classList.remove('fresh', 'pending'); void tile.offsetWidth; tile.classList.add('fresh'); } Qz.after(); };
    if (Nav.on && !Nav.busy) setHash();
    if (tile) tile.scrollIntoView({block: 'nearest'});
    if (!fly || !to || reduced || !SET.anim || !stamp.animate){ done(); return; }
    // the grade flies from the card to its tile while the card fades
    const a = stamp.getBoundingClientRect(), b = to.getBoundingClientRect(), g = stamp.cloneNode(true); g.removeAttribute('id'); g.className = 'qzstamp qzfly';
    Object.assign(g.style, {left: a.left + 'px', top: a.top + 'px', width: a.width + 'px', height: a.height + 'px'}); document.body.appendChild(g); stamp.style.visibility = 'hidden';
    el.classList.add('out');
    const k = Math.max(.12, Math.min(1, b.height / Math.max(1, a.height)));
    g.animate([{transform: 'translate(0,0) scale(1) rotate(-12deg)', opacity: 1}, {transform: `translate(${b.left + b.width / 2 - (a.left + a.width / 2)}px, ${b.top + b.height / 2 - (a.top + a.height / 2)}px) scale(${k}) rotate(0deg)`, opacity: .9}], {duration: 520, easing: 'cubic-bezier(.5,0,.2,1)', fill: 'forwards'})
      .finished.then(() => { g.remove(); done(); }, () => { g.remove(); done(); });
  },
  // what waited behind the card: the points, a level, a badge, the coach's word
  after(){ if (typeof Lv === 'undefined' || this.busy()) return; Lv.check(); if (Lv.pending && !this.busy()) Lv.up(Lv.pending); if (Badges.queue.length) Badges.show(); Coach.onView(); },
  /* ---- the catalogue's pages */
  gradeHTML(key, exam, cap){
    const r = this.rec(key); if (!r) return `<span class="qzg none" aria-label="${cap ? cap + ': not sat yet' : 'Not sat yet'}"><b>–</b>${cap ? `<i>${cap}</i>` : ''}</span>`;
    const p = r[0], ok = p >= (exam ? this.EXAM : this.PASS);
    return `<span class="qzg tone-${this.tone(p)} ${exam && ok ? 'seal' : ''}" aria-label="Best ${this.letter(p)}, ${p} percent${exam ? (ok ? ', passed' : ', not passed') : ''}"><b>${this.letter(p)}</b><i class="tnum">${p}%</i></span>`;
  },
  // the three numbers over a page: quizzes passed, the average of every best mark (4 an A), exams passed
  statsHTML(keys){
    const q = this.tally(keys.filter(k => !k[1])), ex = this.tally(keys.filter(k => k[1])), all = this.tally(keys), gpa = all.gpa === null ? '–' : all.gpa.toFixed(1);
    return `<div class="qzstats"><span><b class="tnum">${q.passed}<small>/${q.n}</small></b><i>${q.n === 1 ? 'quiz' : 'quizzes'} passed</i></span><span><b class="tnum">${gpa}</b><i>grade average</i></span>${ex.n ? `<span><b class="tnum">${ex.passed}<small>/${ex.n}</small></b><i>${ex.n === 1 ? 'exam' : 'exams'} passed</i></span>` : ''}</div>`;
  },
  pipsHTML(o){ const d = this.rd(); return `<span class="qzpips ${o.nq > 16 ? 'many' : ''}" aria-hidden="true">${o.vars.flatMap(v => v.quizzes).map(q => { const r = d[q.key]; return `<i class="${r ? 'tone-' + this.tone(r[0]) : ''}"></i>`; }).join('')}</span>`; },
  token(){ const q = S.qz || {}; return 'quizzes' + (q.s ? '.' + q.s + (q.ch ? '.' + q.ch : '') : ''); },
  playToken(){ const T = S.qzs; return T ? 'quizzes.' + T.s + (T.ch ? '.' + T.ch : '') + '.play' : this.token(); },
  fromToken(h){ const [, s, ch] = h.split('.'); S.qz = {s: null, ch: null}; if (BOOKS[s]){ S.qz.s = s; if (ch && ch !== 'play' && this.cat(s).ops.some(o => o.id === ch)) S.qz.ch = ch; } },
  depth(){ return S.view === 'quizzes' ? (S.qz && S.qz.ch ? 1 : 0) : S.view === 'drill' && S.qzs ? (S.qzs.ch ? 2 : 1) : 0; },
  go(s, ch){ S.qz = {s: s || null, ch: ch || null}; if (s && s !== SIDE && BOOKS[s]) useSide(s); S.view = 'quizzes'; render(); setHash(); },
  up(){ const q = S.qz || {}; Nav.back = performance.now(); this.go(q.ch ? q.s : null, null); },
  pick(s){
    const d = document.getElementById('qzDuel'); if (!d || d.dataset.busy) return; d.dataset.busy = '1';
    if (reduced || !SET.anim) return this.go(s);
    d.classList.add('pick-' + s); setTimeout(() => this.go(s), 430);
  },
  render(){
    const q = S.qz || (S.qz = {s: null, ch: null});
    if (q.s && !BOOKS[q.s]) q.s = q.ch = null;
    const c = q.s ? this.cat(q.s) : null, o = c && q.ch ? c.ops.find(x => x.id === q.ch) : null; if (q.ch && !o) q.ch = null;
    if (o) this.renderOpening(c, o); else if (c) this.renderSide(c); else this.renderDuel();
    this.Live.start();
    const f = this.fresh ? view.querySelector(`[data-qzkey="${this.fresh}"]`) : null; if (f) f.classList.add(this.cardOn ? 'pending' : 'fresh');      // (under the card the tile's grade waits for the stamp)
  },
  sideHTML(s){
    const c = this.cat(s), all = this.tally(this.sideKeys(s)), t = this.tally(this.sideKeys(s).filter(k => !k[1])), pc = t.n ? Math.round(t.passed / t.n * 100) : 0;
    return `<button type="button" class="qzside ${s}" data-qzside="${s}" aria-label="${sideName(s)}: ${plural(c.ops.length, 'opening')}, ${plural(c.nq, 'quiz').replace('quizs', 'quizzes')}, ${t.passed} passed">
      <span class="qzstage" aria-hidden="true"><span class="qzfilm" data-qzfilm="${s}"></span></span>
      <span class="qzsidetx"><b>${sideName(s)}</b><span class="qzsub">${plural(c.ops.length, 'opening')} · ${c.nq} quizzes</span>
        <span class="qzmeter" aria-hidden="true"><i style="width:${pc}%"></i></span><span class="qzsub2">${t.passed} passed${all.gpa === null ? '' : ` · grade average ${all.gpa.toFixed(1)}`}</span></span></button>`;
  },
  renderDuel(){
    const keys = ['w', 'b'].flatMap(s => this.sideKeys(s));
    view.innerHTML = `<div class="qzroot"><div class="qztop"><div><p class="kicker">Quizzes</p><h2>Pick a side</h2></div>${this.statsHTML(keys)}</div>
      <div class="qzduel" id="qzDuel">${this.sideHTML('w')}${this.sideHTML('b')}<span class="qzor" aria-hidden="true">or</span></div></div>`;
  },
  opCardHTML(c, o, i){
    const t = this.tally(this.keys(o));
    return `<button type="button" class="qzop" data-qzop="${o.id}" style="--i:${i}"><span class="qzthumb" data-qzfilm="${c.s}:${o.id}">${chTileBoard(c.s, o.C)}</span>
      <span class="qzoptx"><b>${esc(o.name)}</b><span class="qzsub">${plural(o.vars.length, 'variation')} · ${o.nq === 1 ? '1 quiz' : o.nq + ' quizzes'}</span>${this.pipsHTML(o)}
        <span class="qzsub2">${t.taken ? `${t.passed} of ${t.n} passed · average ${t.gpa.toFixed(1)}` : 'Not started'}</span></span>
      ${o.exam ? this.gradeHTML(o.exam.key, true, 'Final') : ''}</button>`;
  },
  examTileHTML(key, name, sub, n, big){ const r = this.rec(key);
    return `<button type="button" class="qzq exam ${big ? 'big' : ''}" data-qzkey="${key}"><span class="qzseal" aria-hidden="true">${PIC.qzexam || ''}</span><span class="qzqn"><b>${esc(name)}</b><span class="qzsub">${n} lines${sub ? ' ' + esc(sub) : ''} · ${this.letter(this.EXAM)} passes${r && r[1] > 1 ? ` · sat ${r[1]} times` : ''}</span></span>${this.gradeHTML(key, true)}</button>`; },
  renderSide(c){
    const s = c.s, keys = this.sideKeys(s), G = Lines.groups(s);
    const grid = (ops, i0) => `<div class="qzgrid">${ops.map((o, i) => this.opCardHTML(c, o, i0 + i)).join('')}</div>`; let body = '', i0 = 0;
    if (G) for (const g of G){ const ids = new Set(g.xs.map(x => x.C.id)), ops = c.ops.filter(o => ids.has(o.id)); if (!ops.length) continue; body += `<h3 class="qzgh">${esc(g.name)}</h3>` + grid(ops, i0); i0 += ops.length; }
    else body = grid(c.ops, 0);
    view.innerHTML = `<div class="crumbs">${upBtn('Quizzes', 'data-qzup')}</div>
      <div class="qzpage"><header class="qzband ${s}"><span class="qzbandfilm" aria-hidden="true">${boardSVG(START_FEN, {mini: true, coords: false, flip: s === 'b'})}</span><div class="qzbandtx"><p class="kicker">Quizzes · every opening</p><h2>${sideName(s)}</h2><p class="qzsub">${plural(c.ops.length, 'opening')} · ${c.nq} quizzes</p></div>${this.statsHTML(keys)}</header>
      ${body}
      ${c.exam ? `<section class="qzfinal"><h3>Final exam</h3>${this.examTileHTML(c.exam.key, `The ${sideName(s)} final`, 'from every opening', c.exam.n, true)}</section>` : ''}</div>`;
  },
  renderOpening(c, o){
    const s = c.s, keys = this.keys(o);
    const tile = (v, q) => { const r = this.rec(q.key); return `<button type="button" class="qzq" data-qzkey="${q.key}"><span class="qzqn"><b>${v.quizzes.length > 1 ? 'Quiz ' + q.k : 'Quiz'}</b><span class="qzsub">${plural(q.ids.length, 'line')}${r && r[1] > 1 ? ` · sat ${r[1]} times` : ''}</span></span><span class="qzqs">${esc(q.sub)}</span>${this.gradeHTML(q.key)}</button>`; };
    const finals = o.vars.filter(v => v.exam).map(v => this.examTileHTML(v.exam.key, v.name, '', v.exam.n)).join('') + (o.exam ? this.examTileHTML(o.exam.key, o.name, 'from every variation', o.exam.n, true) : '');
    view.innerHTML = `<div class="crumbs">${upBtn(sideName(s), 'data-qzup')}</div>
      <div class="qzpage"><header class="qzband ${s} op"><span class="qzthumb big" data-qzfilm="${s}:${o.id}">${chTileBoard(s, o.C)}</span><div class="qzbandtx"><p class="kicker">${sideName(s)}</p><h2>${esc(o.name)}</h2><p class="qzsub">${plural(o.ids.length, 'line')} · ${o.nq === 1 ? '1 quiz' : o.nq + ' quizzes'}</p></div>${this.statsHTML(keys)}</header>
      ${o.vars.map((v, i) => `<section class="qzvar" style="--i:${i}"><div class="qzvh"><h3>${esc(v.name)}</h3><span class="qzsub">${plural(v.ids.length, 'line')}</span></div><div class="qztiles">${v.quizzes.map(q => tile(v, q)).join('')}</div></section>`).join('')}
      ${finals ? `<section class="qzfinal"><h3>Final exam</h3><div class="qztiles finals">${finals}</div></section>` : ''}</div>`;
  },
  /* ---- the living boards: a colour's board on the first page plays through its openings, one after another, without a
     word (a name over it read as "this colour's quiz is that opening"), and an opening's tile plays
     its own first moves (the one under the pointer; with none, each tile in sight in turn). One board a tick, so a
     phone is never asked for more; no motion at all where less was asked for (the tiles keep their own pictures). */
  Live: {
    t: 0, reels: [], spot: 0, cur: null,
    frames(s, C){ const nd = BOOKS[s].nodes, p = []; for (let i = C.tile; i !== null && i !== undefined; i = nd[i].p) p.unshift(i); let j = C.tile, more = 4; while (more-- > 0 && nd[j].k && nd[j].k.length){ j = nd[j].k[0]; p.push(j); } return p; },
    pic(s, i){ const nd = BOOKS[s].nodes[i], o = {mini: true, coords: false, flip: s === 'b'}; if (nd.u) o.last = [nd.u.slice(0, 2), nd.u.slice(2, 4)]; return boardSVG(nd.f, o); },
    show(r){ const [i] = r.fr[r.at % r.fr.length]; r.el.innerHTML = r.solo ? this.pic(r.s, i) : `<div class="thumb">${this.pic(r.s, i)}</div>`; },
    start(){
      this.stop();
      this.reels = [...view.querySelectorAll('[data-qzfilm]')].map(el => { const [s, ch] = el.dataset.qzfilm.split(':'), c = Qz.cat(s), ops = ch ? c.ops.filter(o => o.id === ch) : c.ops;
        const fr = ops.flatMap(o => { const f = this.frames(s, o.C).map(i => [i, o.name]); return ch ? f : f.concat([f[f.length - 1], f[f.length - 1], f[f.length - 1]]); });
        return {el, s, fr, at: ch ? -1 : Math.max(0, this.frames(s, ops[0].C).length - 1), solo: !ch, still: el.innerHTML}; }).filter(r => r.fr.length);
      this.reels.filter(r => r.solo).forEach(r => this.show(r));
      if (!this.reels.length || reduced || !SET.anim) return;
      this.t = setInterval(() => this.tick(), 660);
    },
    stop(){ if (this.t) clearInterval(this.t); this.t = 0; this.reels = []; this.cur = null; },
    rest(r){ r.at = -1; r.el.innerHTML = r.still; },
    tick(){
      if (document.hidden || !this.reels.length) return; if (!this.reels[0].el.isConnected) return this.stop();
      for (const r of this.reels) if (r.solo){ r.at++; this.show(r); }
      const cards = this.reels.filter(r => !r.solo); if (!cards.length) return;
      const hov = cards.find(r => { const h = r.el.closest('.qzop, .qzband'); return h && h.matches(':hover'); });
      let r = hov; if (!r){ const vis = cards.filter(x => { const b = x.el.getBoundingClientRect(); return b.bottom > 0 && b.top < innerHeight; }); if (!vis.length) return; r = vis[this.spot % vis.length]; }
      if (this.cur && this.cur !== r) this.rest(this.cur); this.cur = r;
      r.at++; if (r.at >= r.fr.length + 3){ this.rest(r); this.cur = null; if (!hov) this.spot++; return; }
      if (r.at < r.fr.length) this.show(r);
    }
  }
};
document.addEventListener('click', e => {
  const t = e.target.closest && e.target.closest('[data-qzside],[data-qzop],[data-qzkey],[data-qzup]'); if (!t || !view.contains(t)) return;
  if (t.dataset.qzside) return Qz.pick(t.dataset.qzside);
  if (t.dataset.qzop) return Qz.go(S.qz.s, t.dataset.qzop);
  if (t.dataset.qzkey) return Qz.open(t.dataset.qzkey);
  if (t.dataset.qzup !== undefined) return Qz.up();
});
document.addEventListener('keydown', e => { if (e.key === 'Escape' && Qz.cardOn){ e.preventDefault(); Qz.cardClose(true); } });
