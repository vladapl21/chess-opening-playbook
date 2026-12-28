/* ---- Mini games (the tab `mini`): short games for seeing the board without looking at it. The tab's page lists
   them (MINI: one so far, and a card alone is the page's hero); a game is a place deeper (S.mini: its id) with the way
   back over its panel, and on a phone the header and the tabs step aside for it as for any board in play. A game
   lives only on its own page: left, its run is over (Mini.sync, from render).

   Light or dark? (`colours`). A square is named and the answer is its colour. The board beside the question has gone
   blank: every square the tone between the two, so nothing on it gives the answer away. A square that is answered
   shows in its own colour where it stands, ringed green or red, until the next answer. Thirty seconds from the first
   answer (the clock waits for it: no countdown), and a miss costs three of them and a moment in which the right
   colour shows. Squares missed before come up more often. At the end the whole board is back, the misses ringed.
   These games name squares: that is what they train, so the house rule against notation does not reach them.

   What is kept, with the progress so it follows the player (Prog.d.mg[id], merged by mgMerge): n the runs finished,
   ok those that got Mini.OK right or more (the points: XP.mini each), best the most right in one run, row the longest
   run of right answers, at when it was last played, and for each square how often it was answered right and wrong
   (r, w: 64 each, a1 first). Nothing of a run is stored before it is over. */
const MINI = [
  {id: 'colours', name: 'Light or dark?', kick: 'See the board', line: 'A square is named. Say its colour before the clock runs out.'}
];
// points: a run that got far enough (computed from the record, like every other point)
const mgXP = d => { let x = 0; for (const k in (d.mg || {})) x += ((d.mg[k] || {}).ok || 0) * XP.mini; return x; };
// two copies of the record: every count is the higher one (a count never goes down)
function mgMerge(o, r){
  if (!o.mg && !r.mg) return;
  const x = o.mg || {}, y = r.mg || {}, m = {};
  for (const id of new Set(Object.keys(x).concat(Object.keys(y)))){ const a = x[id] || {}, b = y[id] || {}, t = {};
    for (const f of ['n', 'ok', 'best', 'row', 'at']) t[f] = Math.max(a[f] || 0, b[f] || 0);
    for (const f of ['r', 'w']){ const p = a[f] || [], q = b[f] || []; t[f] = Array.from({length: Math.max(p.length, q.length)}, (_, k) => Math.max(p[k] || 0, q[k] || 0)); }
    m[id] = t; }
  o.mg = m;
}
const Mini = {
  SECS: 30, MISS: 3, OK: 10, LOCK: 650, T: 0,
  rand: Math.random,      // (a test deals its own squares)
  game(id){ return MINI.find(g => g.id === id) || null; },
  rd(id){ return (Prog.d.mg || {})[id] || {}; },
  st(id){ const m = Prog.d.mg || (Prog.d.mg = {}); return m[id] || (m[id] = {n: 0, ok: 0, best: 0, row: 0, at: 0, r: [], w: []}); },
  // a square by its number, a1 = 0, b1 = 1 … h8 = 63: a1 is dark, and each step along a row or a file flips the colour
  dark: i => ((i & 7) + (i >> 3)) % 2 === 0,
  name: i => 'abcdefgh'[i & 7] + ((i >> 3) + 1),
  playing(){ return !!S.mg && S.mg.state === 'run'; },

  // ---- the board: blank until a square is answered (o.on: the squares shown in their colour; o.marks: [square, kind])
  mark(i, k, label){ const x = (i & 7) * 100, y = (7 - (i >> 3)) * 100;
    return `<g class="mnm ${k}"><rect x="${x + 6}" y="${y + 6}" width="88" height="88" rx="12"/><text x="${x + 50}" y="${y + 62}" text-anchor="middle">${label || this.name(i)}</text></g>`; },
  board(o = {}){
    const on = new Set(o.on || []), co = !o.small && SET.coords;
    let s = `<svg viewBox="0 0 800 800" role="img" aria-label="${o.show ? 'The board' : 'The board, its colours hidden'}"><rect class="q0" width="800" height="800"/>`;
    for (let i = 0; i < 64; i++) s += `<rect class="q ${this.dark(i) ? 'd' : 'l'}${on.has(i) ? ' on' : ''}" data-q="${i}" x="${(i & 7) * 100}" y="${(7 - (i >> 3)) * 100}" width="100" height="100"/>`;
    s += `<path class="grid" d="${[1, 2, 3, 4, 5, 6, 7].map(k => `M${k * 100} 0V800M0 ${k * 100}H800`).join('')}"/>`;
    if (co){ for (let r = 0; r < 8; r++) s += `<text class="mnco" x="6" y="${(7 - r) * 100 + 20}">${r + 1}</text>`;
      for (let c = 0; c < 8; c++) s += `<text class="mnco" x="${c * 100 + 86}" y="793">${'abcdefgh'[c]}</text>`; }
    return s + `<g class="mnmk">${(o.marks || []).map(m => this.mark(m[0], m[1], m[2])).join('')}</g></svg>`;
  },
  // a game's picture on its card: a few squares answered, one being asked
  pic(){ const q = n => 'abcdefgh'.indexOf(n[0]) + (+n[1] - 1) * 8, ok = ['f5', 'c3', 'g7', 'b6'].map(q), bad = q('e2'), ask = q('d4');
    return this.board({small: true, on: ok.concat([bad]), marks: ok.map(i => [i, 'ok']).concat([[bad, 'bad'], [ask, 'ask', '?']])}); },

  // ---- the tab's page
  tile: (v, l) => `<span class="mnt"><b class="tnum">${v}</b><i>${l}</i></span>`,
  tiles(R){ return R.n ? `<span class="mntiles">${this.tile(R.best || 0, 'Best')}${this.tile(R.row || 0, 'In a row')}${this.tile(R.n, R.n === 1 ? 'Run' : 'Runs')}</span>` : ''; },
  cardHTML(g){ const R = this.rd(g.id);
    return `<button class="mncard" type="button" data-mini="${g.id}"><span class="mnpic board mnboard" aria-hidden="true">${this.pic(g.id)}</span>
      <span class="mntx"><span class="kicker">${esc(g.kick)}</span><b class="mnname">${esc(g.name)}</b><span class="mnline">${esc(g.line)}</span>${this.tiles(R)}<span class="btn primary big mngo">Play</span></span></button>`; },
  renderHub(){
    view.innerHTML = `<div class="mnhub"><div class="mngrid">${MINI.map(g => this.cardHTML(g)).join('')}</div></div>`;
    view.querySelectorAll('[data-mini]').forEach(b => b.onclick = () => this.open(b.dataset.mini));
  },
  render(){ if (S.mini && !this.game(S.mini)) S.mini = null; if (S.mini) this.renderGame(); else { this.halt(); S.mg = null; this.renderHub(); } },

  // ---- getting in and out
  open(id){ if (!this.game(id)) return; S.mini = id; this.arm(); go('mini', {top: true}); },
  again(){ if (!S.mini) return; this.arm(); render(); },
  halt(){ clearInterval(this.T); this.T = 0; if (S.mg) clearTimeout(S.mg.lockT); },
  drop(){ this.halt(); S.mg = null; S.mini = null; },
  leave(){ this.drop(); go('mini', {top: true}); },
  sync(){ if (S.view !== 'mini' && (S.mini || S.mg)) this.drop(); },

  // ---- a run. armed: the first square is up and the clock waits for the first answer; run; done
  arm(){ this.halt(); S.mg = {id: S.mini, state: 'armed', score: 0, row: 0, best: 0, miss: [], log: [], end: 0, lock: 0, sq: null, last: null, top: false}; S.mg.sq = this.pick(); },
  // the next square: never the one just asked, seldom one of the last few, and more often one that has been missed
  pick(){
    const G = S.mg, R = this.rd(G.id), r = R.r || [], w = R.w || [], recent = G.log.slice(-6).map(x => x[0]), ws = []; let tot = 0;
    for (let i = 0; i < 64; i++){ const a = r[i] || 0, b = w[i] || 0, x = i === G.sq ? 0 : recent.includes(i) ? .1 : 1 + 3 * b / (a + b + 2); ws.push(x); tot += x; }
    let t = this.rand() * tot; for (let i = 0; i < 64; i++){ t -= ws[i]; if (t <= 0) return i; } return 63;
  },
  answer(c){      // 'l' or 'd'
    const G = S.mg, now = performance.now(); if (!G || G.state === 'done' || now < G.lock || G.sq === null) return;
    if (G.state === 'armed'){ G.state = 'run'; G.end = now + this.SECS * 1000; this.T = setInterval(() => this.tick(), 50); if (typeof Coach !== 'undefined') Coach.hush(); }
    const i = G.sq, ok = (c === 'd') === this.dark(i);
    G.log.push([i, ok ? 1 : 0]); G.last = {i, ok, c};
    if (ok){ G.score++; G.row++; G.best = Math.max(G.best, G.row); Sound.play('move'); G.sq = this.pick(); this.paint(); return; }
    // a miss: three seconds off the clock, the right colour shown for a moment, then the next square
    G.row = 0; G.miss.push(i); G.end -= this.MISS * 1000; G.lock = now + this.LOCK; Sound.play('wrong'); this.paint();
    G.lockT = setTimeout(() => { if (S.mg !== G || G.state !== 'run') return; G.sq = this.pick(); G.last = Object.assign({}, G.last, {held: true}); this.paint(); }, this.LOCK);
  },
  left(){ const G = S.mg; return !G ? 0 : G.state === 'armed' ? this.SECS * 1000 : G.state === 'run' ? Math.max(0, G.end - performance.now()) : 0; },
  tick(){
    const G = S.mg; if (!G || G.state !== 'run'){ this.halt(); return; }
    const ms = this.left(), c = document.getElementById('mnClock');
    if (c){ c.firstElementChild.style.transform = `scaleX(${(ms / (this.SECS * 1000)).toFixed(4)})`; c.classList.toggle('low', ms < 5000); c.setAttribute('aria-valuenow', Math.ceil(ms / 1000)); }
    if (ms <= 0) this.finish();
  },
  finish(){
    const G = S.mg; if (!G || G.state === 'done') return;
    this.halt(); G.state = 'done';
    const R = this.st(G.id), was = R.best || 0;
    R.n = (R.n || 0) + 1; if (G.score >= this.OK) R.ok = (R.ok || 0) + 1;
    G.top = G.score > was; R.best = Math.max(was, G.score); R.row = Math.max(R.row || 0, G.best); R.at = Date.now();
    for (const f of ['r', 'w']) R[f] = Array.from({length: 64}, (_, k) => (R[f] || [])[k] || 0);
    for (const [i, ok] of G.log) (ok ? R.r : R.w)[i]++;
    Sound.play(G.top ? 'win' : 'done');
    Prog.save(); render();
    if (G.top && typeof burst === 'function') burst(document.getElementById('mnAsk'), 18);
  },

  // ---- drawing a run without drawing the page again: the square asked, the score, the answered square on the board
  askHTML(G){
    if (G.state === 'done') return `<b class="tnum">${G.score}</b><span>${G.score === 1 ? 'square' : 'squares'}</span>`;
    return `<b class="pop">${this.name(G.sq)}</b>`;
  },
  paint(){
    const G = S.mg, L = G.last, root = document.querySelector('#view .mngame'); if (!root) return;
    const hold = L && !L.ok && !L.held;      // a miss being shown: the square asked stays up with its colour
    root.dataset.st = G.state;
    const ask = document.getElementById('mnAsk'); if (ask && !hold) ask.innerHTML = this.askHTML(G);
    const sc = document.getElementById('mnScore'); if (sc) sc.textContent = G.score;
    const row = document.getElementById('mnRow'); if (row) row.textContent = G.row >= 3 ? `${G.row} in a row` : '';
    const b = document.getElementById('mnb');
    if (b && L){ b.querySelectorAll('.q.on').forEach(q => q.classList.remove('on')); const q = b.querySelector(`.q[data-q="${L.i}"]`); if (q) q.classList.add('on');
      b.querySelector('.mnmk').innerHTML = this.mark(L.i, L.ok ? 'ok' : 'bad'); }
    // the buttons: the right colour lights up, the wrong one tapped goes red for as long as the miss is shown
    if (L && !L.held){ const right = this.dark(L.i) ? 'd' : 'l';
      root.querySelectorAll('.mnans').forEach(a => { const k = a.dataset.ans; a.classList.remove('hit', 'no'); void a.offsetWidth; if (k === right) a.classList.add('hit'); else if (!L.ok) a.classList.add('no'); });
      clearTimeout(this.ft); this.ft = setTimeout(() => root.querySelectorAll('.mnans').forEach(a => a.classList.remove('hit', 'no')), L.ok ? 260 : this.LOCK); }
    if (hold){ const hud = root.querySelector('.mnhud'), c = document.getElementById('mnClock');
      if (c){ c.classList.remove('hit'); void c.offsetWidth; c.classList.add('hit'); }
      if (hud && !reduced){ const p = document.createElement('span'); p.className = 'mnpen tnum'; p.textContent = `−${this.MISS}`; p.setAttribute('aria-hidden', 'true'); hud.appendChild(p); setTimeout(() => p.remove(), 800); } }
    const say = document.getElementById('mnSay'); if (say && L && !L.held) say.textContent = L.ok ? '' : `${this.name(L.i)} is ${this.dark(L.i) ? 'dark' : 'light'}.`;
    this.tick();
  },
  sqChip(i){ const d = this.dark(i); return `<span class="mnsq ${d ? 'd' : 'l'}"><i class="mnsw" aria-hidden="true"></i>${this.name(i)}<span class="sr"> ${d ? 'dark' : 'light'}</span></span>`; },
  // the squares that are missed most: twice or more, and one answer in four
  weak(id){ const R = this.rd(id), r = R.r || [], w = R.w || [];
    return w.map((b, i) => [i, b || 0, (b || 0) / ((r[i] || 0) + (b || 0) || 1)]).filter(x => x[1] >= 2 && x[2] >= .25).sort((a, b) => b[1] - a[1] || b[2] - a[2]).slice(0, 4).map(x => x[0]); },
  // the next badge a run can earn, and the score it asks for
  nextHTML(id){ const best = this.rd(id).best || 0, B = typeof BADGES !== 'undefined' && id === 'colours' ? BADGES.filter(x => x.group === 'Mini games' && x.at > best)[0] : null;
    return B ? `<p class="mnnext"><span class="mnmedal" aria-hidden="true">${medalSVG(B.tier, B.glyph)}</span><span><b>${esc(B.name)}</b> at ${B.at} in one run</span></p>` : ''; },
  howHTML(){ return `<details class="mnhow"><summary>How to see it</summary>${bullets(['The corner square a1 is dark, and h1 is light', 'One step along a row or a file flips the colour', 'A diagonal keeps its colour all the way'])}</details>`; },
  panelHTML(g, G, R){
    if (G.state === 'done'){
      const miss = [...new Set(G.miss)];
      return `<p class="kicker">${esc(g.name)}</p><div class="donebox ${G.top ? '' : 'plain'}"><h4>${G.top ? 'New best' : 'Time\'s up'}</h4>
        <span class="mntiles">${this.tile(G.score, 'Right')}${this.tile(G.miss.length, 'Missed')}${this.tile(G.best, 'In a row')}</span>
        ${miss.length ? `<p class="mnweak"><span>Missed</span>${miss.map(i => this.sqChip(i)).join('')}</p>` : ''}</div>
        ${G.top ? '' : `<p class="mnbest">Your best is <b class="tnum">${R.best || 0}</b></p>`}${this.nextHTML(g.id)}${this.howHTML()}`;
    }
    const wk = this.weak(g.id);
    return `<p class="kicker">${esc(g.kick)}</p><h3>${esc(g.name)}</h3>
      ${bullets([`${this.SECS} seconds, from your first answer`, `A miss costs ${this.MISS} seconds`])}<p class="mnrow tnum" id="mnRow" aria-hidden="true"></p>
      ${this.tiles(R)}${wk.length ? `<p class="mnweak"><span>You miss these most</span>${wk.map(i => this.sqChip(i)).join('')}</p>` : ''}${this.nextHTML(g.id)}${this.howHTML()}`;
  },
  renderGame(){
    const g = this.game(S.mini); if (!S.mg || S.mg.id !== g.id) this.arm();
    const G = S.mg, R = this.rd(g.id), done = G.state === 'done';
    const ans = (k, word, key) => `<button class="mnans ${k}" type="button" data-ans="${k}"><i class="mnsw" aria-hidden="true"></i><span>${word}</span><kbd aria-hidden="true">${key}</kbd></button>`;
    view.innerHTML = `<div class="sgrid hasup mngame" data-st="${G.state}">
      <div class="upbar">${upBtn('Mini games', 'id="mnUp"', esc(g.name))}</div>
      <div class="bcol">
        <div class="mnhud"><div class="mnclock" id="mnClock" role="timer" aria-label="Seconds left" aria-valuenow="${Math.ceil(this.left() / 1000)}"><i></i></div><b class="mnscore tnum" id="mnScore" aria-label="Right so far">${G.score}</b></div>
        <div class="mnask" id="mnAsk">${this.askHTML(G)}</div>
        <div class="board mnboard ${done ? 'show' : ''}" id="mnb">${this.board({show: done, marks: done ? [...new Set(G.miss)].map(i => [i, 'bad']) : []})}</div>
        <div class="mnact" id="mnAct">${done ? '<button class="btn primary big" type="button" id="mnAgain">Play again</button>' : ans('l', 'Light', '←') + ans('d', 'Dark', '→')}</div>
        <p class="sr" id="mnSay" role="status" aria-live="polite">${done ? `${G.score} right.` : ''}</p>
      </div>
      <div class="ccol"><div class="dpanel mnpanel">${this.panelHTML(g, G, R)}</div></div></div>`;
    document.getElementById('mnUp').onclick = () => this.leave();
    view.querySelectorAll('.mnans').forEach(b => b.onclick = () => this.answer(b.dataset.ans));
    const ag = document.getElementById('mnAgain'); if (ag) ag.onclick = () => this.again();
    if (G.state === 'run'){ if (!this.T) this.T = setInterval(() => this.tick(), 50); this.paint(); }
  }
};
// the keys: ← or L for light, → or D for dark; Enter or the space bar plays again once a run is over
document.addEventListener('keydown', e => {
  if (S.view !== 'mini' || !S.mini || !S.mg || e.metaKey || e.ctrlKey || e.altKey || Nav.sheet()) return;
  const t = e.target, tag = t && t.tagName ? t.tagName : '';
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
  if (S.mg.state === 'done'){ if ((e.key === 'Enter' || e.key === ' ') && !/^(BUTTON|A|SUMMARY)$/.test(tag)){ e.preventDefault(); Mini.again(); } return; }
  const c = e.key === 'ArrowLeft' || e.key === 'l' || e.key === 'L' ? 'l' : e.key === 'ArrowRight' || e.key === 'd' || e.key === 'D' ? 'd' : null;
  if (c){ e.preventDefault(); Mini.answer(c); }
});
