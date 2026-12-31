/* ---- Mini games (the tab `mini`): short games for seeing the board without looking at it, each a little harder than
   the last. The tab's page lists them (MINI) under the one control they share, Play as; a game is a place deeper
   (S.mini: its id) with the way back over its panel, and on a phone the header and the tabs step aside for it as for
   any board in play. A game lives only on its own page: left, its run is over (Mini.sync, from render).

   One shape for all of them. Over the board: whose side the board is seen from, the thing asked on a dark plate, the
   score. The clock is a rail along the board's top edge, and the strip under the board is the colour of the side that
   sits there. The clock waits for the first answer (no countdown), a miss costs three seconds and a moment in which
   the truth shows, and at the end the board says what was missed.

   Light or dark? (`colours`). A square is named and the answer is its colour: the two answers are the two colours.
   The board has gone blank, every square the tone between the two, so nothing on it gives the answer away; the square
   answered shows in its own colour where it stands until the next answer.

   Find the square (`find`). A square is named and the answer is a tap on it, on a board with no letters and no
   numbers. A miss names the square that was tapped and rings the one that was asked.

   Follow the piece (`follow`). One piece on the board and a square named: can it go there in one move? If it can it
   goes, so the piece travels. Three right in a row and it goes dark: the piece is no longer drawn and has to be
   followed in the head, each answer worth two. A miss puts the lights back on, with the piece, its squares and the
   square asked. A new piece comes every few questions (with one piece picked, a new square), shown for its first one.

   Both sides. The setting `mv` (it follows the account like every setting): White, Black, or Both. With Both a run
   starts from the other side than the last one did and the board turns as it goes: every Mini.TURN squares, or with
   each new piece. A turn is a spin of the board with the clock stopped, the side named beside the question and the
   strip under the board changing colour.

   These games name squares: that is what they train, so the house rule against notation does not reach them.

   The settings, at the bottom of a game (they follow the account like every setting): Play as; Colour flash (`mf`, off
   to start with: a square answered fills green or red for a moment where a ring would have marked it); Miss effects
   (`mx`: the shot at the clock, or its still form); Sound (the app's own `snd`). Beside the board they are a dock at
   the foot of the panel (dockHTML); in one column and on a phone they are a sheet that the gear in the game's bar
   opens (#mnSheet). None of them changes while a run is on.

   Restart (the game's bar, or R): the run on the board is dropped, nothing of it kept, and a new one stands ready at
   once. For a start that went wrong when a record is what is wanted.

   Practice (the setting `mp`, per game): the board shows everything (its letters and numbers, in Light or dark? its
   colours, in Follow the piece the piece, which never goes dark), the plate says so, and nothing of the run is kept.

   Follow the piece's piece (the setting `fp`): the knight, the queen, or all four in the same order every run. Each
   has a record of its own (Mini.key: `follow-n`, `follow-q`, and `follow` for all four).

   The trainer, Learn the board, is app/squares.js: it shares the stage and the board (S.mini === 'learn').

   What is kept, with the progress so it follows the player (Prog.d.mg[id], merged by mgMerge): n the runs finished,
   ok those that scored Mini.OK or more (the points: XP.mini each), best the highest score, row the longest run of
   right answers, at when it was last played, and how often each thing asked was answered right and wrong (r, w: the
   sixty-four squares, a1 first; for Follow the piece its four pieces, rook, bishop, knight, queen, or with one piece
   picked the squares it could go to and the squares it couldn't). Nothing of a run is stored before it is over. */
const MINI = [
  {id: 'find', name: 'Find the square', skill: 'Squares', level: 1, secs: 30, unit: ['square', 'squares'],
    line: 'A square is named. Tap it on a board with no letters and no numbers.',
    how: ['As White, a1 is the corner by your left hand. As Black it is the far corner on your right', 'The letters run a to h from White\'s left, the numbers 1 to 8 away from White', 'Know the middle first: d4, e4, d5, e5']},
  {id: 'colours', name: 'Light or dark?', skill: 'Colours', level: 2, secs: 30, unit: ['square', 'squares'],
    line: 'A square is named. Say its colour.',
    how: ['The corner square a1 is dark, and h1 is light', 'One step along a row or a file flips the colour', 'A diagonal keeps its colour all the way']},
  {id: 'follow', name: 'Follow the piece', skill: 'Pieces', level: 3, secs: 45, unit: ['point', 'points'],
    line: 'A piece goes from square to square. Say where it can go, then follow it in the dark.',
    how: ['A rook keeps its letter or its number', 'A bishop keeps its colour: one letter and one number at a time', 'A knight lands on the other colour: two one way, one the other', 'A queen is a rook and a bishop in one'],
    howp: {n: ['Two one way, then one the other: never a straight line', 'It always lands on the other colour', 'From the middle it has eight squares, from a corner only two'],
      q: ['Same letter, same number, or the same diagonal', 'On a diagonal the letter and the number change by the same count', 'If neither matches, it can\'t go there']}}
];
// points: a run that got far enough (computed from the record, like every other point)
const mgXP = d => { let x = 0; for (const k in (d.mg || {})) x += ((d.mg[k] || {}).ok || 0) * XP.mini; return x; };
// two copies of the record: every count is the higher one (a count never goes down)
function mgMerge(o, r){
  if (!o.mg && !r.mg) return;
  const x = o.mg || {}, y = r.mg || {}, m = {};
  for (const id of new Set(Object.keys(x).concat(Object.keys(y)))){ const a = x[id] || {}, b = y[id] || {}, t = {};
    // the trainer's record (app/squares.js): a step passed on either copy is passed; the squares' levels can go down
    // as well as up (a miss starts a square again), so they are the copy's that was played last
    if (id === 'learn'){ const s = Object.assign({}, a.s, b.s), late = (b.at || 0) > (a.at || 0) ? b : a, early = late === a ? b : a;
      m[id] = {s, ok: Object.keys(s).length, at: Math.max(a.at || 0, b.at || 0), nm: ((late.nm || []).length ? late.nm : early.nm || []).slice(), cl: ((late.cl || []).length ? late.cl : early.cl || []).slice()}; continue; }
    for (const f of ['n', 'ok', 'best', 'row', 'at']) t[f] = Math.max(a[f] || 0, b[f] || 0);
    for (const f of ['r', 'w']){ const p = a[f] || [], q = b[f] || []; t[f] = Array.from({length: Math.max(p.length, q.length)}, (_, k) => Math.max(p[k] || 0, q[k] || 0)); }
    m[id] = t; }
  o.mg = m;
}
const Mini = {
  MISS: 3, OK: 10, TURN: 6, TURNMS: 520, LIFE: 6, DARK: 3, PCS: 'rbnq', T: 0,
  GAP: 150,               // a new question takes no answer for this long: less than anyone needs to read it, more than a finger's second tap
  CHORD: 45,              // R restarts when no other key went down this close to it, before or after: a slip of the finger is two keys at once
  HOLD: {colours: 650, find: 900, follow: 1300},      // how long a miss stays up
  rand: Math.random,      // (a test deals its own)
  flipNext: false,        // Both: the side the next run starts from
  game(id){ return MINI.find(g => g.id === id) || null; },
  has(id){ return id === 'learn' || !!this.game(id); },      // a place under the tab: a game, or the trainer (app/squares.js)
  // Follow the piece is played with one piece or with all four (the setting `fp`), and each has a record of its own:
  // the knight's and the queen's under keys of their own, all four's under the game's id, where it has always been
  FP: [['n', 'Knight'], ['q', 'Queen'], ['a', 'All four']],
  fp(){ return SET.fp === 'n' || SET.fp === 'q' ? SET.fp : 'a'; },
  key(id){ return id === 'follow' && this.fp() !== 'a' ? 'follow-' + this.fp() : id; },
  setPiece(k){
    if (this.playing() || !this.FP.some(p => p[0] === k) || k === this.fp()) return;
    setSetting('fp', k);
    // (another piece is another run, seen from the side the board already shows)
    if (S.mini === 'follow' && S.mg){ const f = S.mg.flip; this.arm(); S.mg.flip = f; if (this.view() === 'x') this.flipNext = !f; }
    render();
  },
  pieceHTML(){
    const p = this.fp();
    return `<div class="mnseg mnfp" role="group" aria-label="Piece">${this.FP.map(([k, lab]) => `<button type="button" data-mnfp="${k}" aria-pressed="${p === k}">${k === 'a' ? '' : pieceIcon(k, true)}${lab}</button>`).join('')}</div>`;
  },
  rd(id){ return (Prog.d.mg || {})[this.key(id)] || {}; },
  st(id){ const m = Prog.d.mg || (Prog.d.mg = {}), k = this.key(id); return m[k] || (m[k] = {n: 0, ok: 0, best: 0, row: 0, at: 0, r: [], w: []}); },
  // ---- Practice (the setting `mp`: the ids of the games it is on for). The board shows everything: its letters and
  // numbers, in Light or dark? its colours too, and in Follow the piece the piece itself, which never goes dark. A run
  // played that way is for learning, and nothing of it is kept: no record, no points, no badge
  PRAC: {find: 'Letters and numbers on the board', colours: 'The board keeps its colours and its letters', follow: 'The piece stays in sight, with letters and numbers'},
  PRSUB: 'The board shows everything. Nothing is kept',
  prac(id){ return String(SET.mp || '').split(',').includes(id); },
  setPrac(id, on){
    if (this.playing() || !this.game(id) || !!on === this.prac(id)) return;
    setSetting('mp', MINI.map(g => g.id).filter(x => x === id ? on : this.prac(x)).join(','));
    if (S.mini === id && S.mg && S.mg.state === 'armed'){ S.mg.prac = !!on; S.mg.hid = false; }
    render(); if (this.sheetIsOpen()) this.sheetRender();
  },
  // a square by its number, a1 = 0, b1 = 1 … h8 = 63: a1 is dark, and each step along a row or a file flips the colour
  dark: i => ((i & 7) + (i >> 3)) % 2 === 0,
  name: i => 'abcdefgh'[i & 7] + ((i >> 3) + 1),
  // where a square is drawn (the board is 800 units wide), from White's side or from Black's
  sq(i, flip){ const f = i & 7, r = i >> 3; return [(flip ? 7 - f : f) * 100, (flip ? r : 7 - r) * 100]; },
  // the squares a piece can go to in one move on a board with nothing else on it
  reach(pc, s){
    const f = s & 7, r = s >> 3, out = [], inb = (x, y) => x >= 0 && x < 8 && y >= 0 && y < 8;
    const ray = (df, dr) => { for (let x = f + df, y = r + dr; inb(x, y); x += df, y += dr) out.push(y * 8 + x); };
    if (pc === 'n'){ for (const [df, dr] of [[1, 2], [2, 1], [2, -1], [1, -2], [-1, -2], [-2, -1], [-2, 1], [-1, 2]]) if (inb(f + df, r + dr)) out.push((r + dr) * 8 + f + df); return out; }
    if (pc !== 'b') [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(d => ray(d[0], d[1]));
    if (pc !== 'r') [[1, 1], [1, -1], [-1, 1], [-1, -1]].forEach(d => ray(d[0], d[1]));
    return out;
  },
  playing(){ return (!!S.mg && S.mg.state === 'run') || (typeof Squares !== 'undefined' && Squares.busy()); },

  // ---- whose side the board is seen from
  view(){ return SET.mv === 'w' || SET.mv === 'b' ? SET.mv : 'x'; },
  startFlip(){ const v = this.view(); if (v !== 'x') return v === 'b'; const f = this.flipNext; this.flipNext = !f; return f; },
  setView(k){ if (this.playing() || !['w', 'b', 'x'].includes(k) || k === this.view()) return; setSetting('mv', k); this.flipNext = false; if (S.mini && S.mg && S.mg.state === 'armed') this.arm(); render(); if (this.sheetIsOpen()) this.sheetRender(); },
  viewHTML(note){
    const v = this.view(), b = (k, lab, ic) => `<button type="button" data-mnview="${k}" aria-pressed="${v === k}">${ic}${lab}</button>`;
    return `<div class="mnview"><span class="mnvl">Play as</span><div class="mnseg" role="group" aria-label="Play as">${b('w', 'White', pieceIcon('k', true))}${b('b', 'Black', pieceIcon('k', false))}${b('x', 'Both', '')}</div>${note ? `<small class="mnnote">${note}</small>` : ''}</div>`;
  },
  wireView(){ view.querySelectorAll('[data-mnview]').forEach(b => b.onclick = () => this.setView(b.dataset.mnview)); },
  turnNote(id){ return this.view() !== 'x' ? '' : id === 'follow' ? (this.fp() === 'a' ? 'The board turns with each new piece' : 'The board turns with each new start') : `The board turns every ${this.TURN} squares`; },

  // ---- the settings a game has at its foot. Three switches beside Play as: each a setting like any other (it follows
  // the account), flipped here and nowhere while a run is on
  OPTS: [['mf', 'Colour flash', 'Squares flash green or red'], ['mx', 'Miss effects', 'The shot at the clock on a miss'], ['snd', 'Sound', 'Everywhere in the app']],
  PICS: {
    re: '<svg class="mnico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 12a7.5 7.5 0 1 0 2.3-5.4"/><path d="M4.2 4.2v4.6h4.6"/></svg>',
    gear: '<svg class="mnico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3.2"/><path d="M19.4 13.5a7.6 7.6 0 0 0 0-3l2-1.5-2-3.5-2.4 1a7.6 7.6 0 0 0-2.6-1.5L14 2.5h-4l-.4 2.5A7.6 7.6 0 0 0 7 6.5l-2.4-1-2 3.5 2 1.5a7.6 7.6 0 0 0 0 3l-2 1.5 2 3.5 2.4-1a7.6 7.6 0 0 0 2.6 1.5l.4 2.5h4l.4-2.5a7.6 7.6 0 0 0 2.6-1.5l2.4 1 2-3.5z"/></svg>',
    mf: '<i class="mnric fl" aria-hidden="true"><i></i><i></i><i></i><i></i></i>',
    mx: '<i class="mnric" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"><path d="M10 3.2l1.9 5.1 5.1 1.9-5.1 1.9L10 17.2l-1.9-5.1L3 10.2l5.1-1.9z"/><path d="M18.2 14.2l.9 2.3 2.3.9-2.3.9-.9 2.3-.9-2.3-2.3-.9 2.3-.9z"/></svg></i>',
    snd: '<i class="mnric" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9H4zM16.5 8.5a5 5 0 010 7M19 6a8.5 8.5 0 010 12"/></svg></i>',
    mp: '<i class="mnric" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.6 12s3.4-6.4 9.4-6.4 9.4 6.4 9.4 6.4-3.4 6.4-9.4 6.4S2.6 12 2.6 12z"/><circle cx="12" cy="12" r="2.7"/></svg></i>',
    hv: '<i class="mnric" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="3.5" width="8" height="17" rx="2"/><path d="M4.2 9v6M1.6 10.5v3M19.8 9v6M22.4 10.5v3"/></svg></i>',
    info: '<svg class="mnico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 19.5V11M12 19.5V4.5M19 19.5v-6"/></svg>'
  },
  calm(){ return reduced || !SET.anim || SET.mx === false; },
  // a phone that can buzz does, a little, at an answer, a miss and the end (the sheet's last row; never on a desktop)
  HV: ['hv', 'Vibration', 'A short buzz at an answer and a miss'],
  canBuzz(){ return typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function' && window.matchMedia && matchMedia('(pointer:coarse)').matches; },
  buzz(p){ if (SET.hv === false || !this.canBuzz()) return; try { navigator.vibrate(p); } catch(e){} },      // no shot, no shards, no jolt: a miss is a red piece of the rail and its tag
  opt(k){
    if (this.playing() || !(this.OPTS.some(o => o[0] === k) || k === 'hv')) return;
    setSetting(k, !SET[k]);
    if (k === 'snd' && SET.snd) Sound.play('move');
    document.querySelectorAll(`[data-mnopt="${k}"]`).forEach(b => b.setAttribute(b.getAttribute('role') === 'switch' ? 'aria-checked' : 'aria-pressed', !!SET[k]));
    if (k === 'mf'){ const b = document.getElementById('mnb'), G = S.mg; if (b && G && G.state !== 'done'){ b.classList.toggle('fl', !!SET.mf); if (SET.mf) this.demo(G); } }
  },
  // the dock at the foot of the panel, beside the board
  dockHTML(){
    const pr = `<button type="button" class="eswitch mnopt mnprsw" data-mnprac aria-pressed="${this.prac(S.mini)}" data-tip="${this.PRSUB}"><i aria-hidden="true"></i>Practice</button>`;
    return `<div class="mndock" role="group" aria-label="Game settings">${this.viewHTML()}<div class="mnsws">${pr}${this.OPTS.map(([k, name, tip]) =>
      `<button type="button" class="eswitch mnopt" data-mnopt="${k}" aria-pressed="${!!SET[k]}" data-tip="${tip}"><i aria-hidden="true"></i>${name}</button>`).join('')}</div></div>`;
  },
  // the game's bar: Restart, and (where there is no dock: one column, a phone) the gear that opens the settings
  toolsHTML(G){
    return `<div class="mntools"><button class="btn mnre" type="button" id="mnRe" data-key="R" aria-disabled="${G.state === 'armed'}">${this.PICS.re}<span>Restart</span><kbd aria-hidden="true">R</kbd></button>` +
      `<button class="btn mngear" type="button" id="mnSet" aria-haspopup="dialog" aria-label="Game settings" data-tip="Game settings">${this.PICS.gear}</button></div>`;
  },
  // the sheet: the same settings, a row each (a phone's, and a narrow window's)
  sheetEl(){ return document.getElementById('mnSheet'); },
  sheetIsOpen(){ const s = this.sheetEl(); return !!s && !s.hidden; },
  sheetOpen(){
    if (this.playing() || !S.mini) return;
    if (typeof Help !== 'undefined') Help.close();
    this.sheetEl().hidden = false; this.sheetRender();
    document.querySelector('#mnSetPanel .x').focus({preventScroll: true});
  },
  sheetClose(){ const s = this.sheetEl(); if (!s || s.hidden) return; s.hidden = true; const b = document.getElementById('mnSet'); if (b && b.offsetParent) b.focus({preventScroll: true}); },
  sheetRender(){
    const P = document.getElementById('mnSetPanel'), v = this.view(), g = this.game(S.mini); if (!P || !g) return;
    const b = (k, lab, ic) => `<button type="button" data-mnview="${k}" aria-pressed="${v === k}">${ic}${lab}</button>`, note = this.turnNote(g.id);
    P.innerHTML = `<button class="x" type="button" aria-label="Close" data-key="Esc" data-mnx>×</button>
      <div><h2 id="mnSetTitle">Game settings</h2></div>
      <div class="setrow"><b>Play as</b><div class="setseg" role="group" aria-label="Play as">${b('w', 'White', pieceIcon('k', true))}${b('b', 'Black', pieceIcon('k', false))}${b('x', 'Both', '')}</div>${note ? `<span>${note}</span>` : ''}</div>
      <button type="button" class="switch mnrow mnprow" role="switch" aria-checked="${this.prac(g.id)}" data-mnprac>${this.PICS.mp}<span><b>Practice</b><span>${this.PRSUB}</span></span><i class="knob" aria-hidden="true"></i></button>
      ${this.OPTS.concat(this.canBuzz() ? [this.HV] : []).map(([k, name, sub]) => `<button type="button" class="switch mnrow" role="switch" aria-checked="${SET[k] !== false && !!SET[k]}" data-mnopt="${k}">${this.PICS[k]}<span><b>${name}</b><span>${sub}</span></span><i class="knob" aria-hidden="true"></i></button>`).join('')}`;
  },
  // ---- a phone: a game is the screen. Nothing scrolls there; the board is as large as the rows round it leave (fit), a
  // gutter in from each edge, and what a wider screen keeps beside the board is a sheet (Stats and tips) opened from the
  // row under the answers. The trainer's pages still scroll (they are lists), with the board sized the same way
  staged(){ return PHONE.matches && S.view === 'mini' && !!S.mini && S.mini !== 'learn' && !!S.mg; },
  stageSync(){
    const on = this.staged(), root = document.documentElement, was = root.classList.contains('mnstage');
    root.classList.toggle('mnstage', on); if (on && !was && pageY()) pageTo(0);
    if (!on && this.infoOn) this.infoOn = false;
    this.cap(); this.fit();
  },
  fit(){
    const g = document.querySelector('#view .mngame'); if (!g) return;
    const col = g.querySelector('.bcol'), bd = col && col.querySelector('.mnboard'); if (!bd) return;
    if (!PHONE.matches){ g.style.removeProperty('--mn-bd'); g.style.removeProperty('--mn-act'); return; }
    const cs = getComputedStyle(col), W = col.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight); let size;
    if (this.staged()){
      const act = col.querySelector('.mnact'), foot = col.querySelector('.mnfoot'), need = k => k ? parseFloat(getComputedStyle(k).minHeight) || 0 : 0;
      const room = () => { let rest = 0;
        for (const c of col.children){ const k = getComputedStyle(c); if (k.display === 'none' || k.position === 'absolute') continue;
          rest += (parseFloat(k.marginTop) || 0) + (parseFloat(k.marginBottom) || 0) + (c === bd ? 0 : c === act || c === foot ? need(c) : c.getBoundingClientRect().height); }
        return col.clientHeight - rest; };
      // a short screen: the piece's picker moves from under the answers into the sheet, so the board keeps its width
      g.classList.remove('tight'); let r = room(); if (r < W && g.classList.contains('g-follow')){ g.classList.add('tight'); r = room(); }
      size = Math.min(W, r);
      // what the board leaves goes to the answers first (a taller target for a thumb), then to the row under them
      const over = Math.max(0, r - size); g.style.setProperty('--mn-act', Math.round(need(act) + Math.min(over, 30)) + 'px');
      g.classList.toggle('roomy', over - Math.min(over, 30) + need(foot) >= 176);
    } else { const app = document.getElementById('app'); size = Math.min(W, (app ? app.clientHeight : innerHeight) - 268); g.style.removeProperty('--mn-act'); }
    g.style.setProperty('--mn-bd', Math.max(168, Math.floor(size / 8) * 8) + 'px');      // (a whole number of pixels a square)
  },
  // The question's letters stand on the middle of the plate. A font's own box (its ascent and descent) leaves capitals
  // and numbers low or high in their line, each font by its own amount, and a browser rounds that to whole pixels at
  // each size: so it is measured for the type as it stands (the font that has loaded, at the size on the page), and
  // the question and the score are moved by that many pixels (--cap-d, --cap-b on the game)
  caps: {},
  cap(){
    const g = document.querySelector('#view .mngame'); if (!g) return;
    for (const [v, sel] of [['--cap-d', '#mnAsk b'], ['--cap-b', '#mnScore']]){
      const t = g.querySelector(sel); if (!t) continue;
      const cs = getComputedStyle(t), font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`; let ok = true; try { ok = !document.fonts || document.fonts.check(font); } catch(e){}
      const key = font + '|' + ok; let px = this.caps[key];
      if (px === undefined){
        const el = document.createElement('span'); el.style.cssText = `position:absolute;left:0;top:0;visibility:hidden;white-space:nowrap;font:${font};line-height:1;letter-spacing:0`;
        el.innerHTML = '8<i style="display:inline-block;width:1px;height:0;vertical-align:baseline"></i>'; g.appendChild(el);
        const r = el.getBoundingClientRect(), base = el.lastChild.getBoundingClientRect().bottom - r.top; let up = r.height * .7, down = 0;
        try { const c = document.createElement('canvas').getContext('2d'); c.font = font; const m = c.measureText('8'); if (m.actualBoundingBoxAscent){ up = m.actualBoundingBoxAscent; down = m.actualBoundingBoxDescent || 0; } } catch(e){}
        el.remove(); px = this.caps[key] = r.height ? Math.round((r.height / 2 - (base - (up - down) / 2)) * 2) / 2 : 0;       // (to the half pixel)
      }
      g.style.setProperty(v, px + 'px');
      // and across: a name's ink is not the middle of its letters' boxes (an h starts at its stem, a 1 has air beside
      // it), so a name alone on its plate is moved by the half pixel that puts its ink on the middle; beside a piece and
      // an arrow the three are centred as one, so there the air after the name's last letter is taken off its box
      if (v === '--cap-d'){ const txt = t.textContent, solo = ![...t.parentElement.children].some(x => x !== t && !x.classList.contains('sr') && !/mnprt|mnx2/.test(x.className)), k2 = key + '|' + solo + '|' + txt; let dx = this.caps[k2];
        if (dx === undefined){ dx = 0; try { const c = document.createElement('canvas').getContext('2d'); c.font = font; const m = c.measureText(txt), ls = parseFloat(cs.letterSpacing) || 0;
          dx = solo ? Math.round(((m.width + ls * txt.length) / 2 - (m.actualBoundingBoxRight - m.actualBoundingBoxLeft + ls * (txt.length - 1)) / 2) * 2) / 2 : Math.round((m.width - m.actualBoundingBoxRight + ls) * 2) / 2; } catch(e){} this.caps[k2] = dx; }
        t.style.left = solo && dx ? dx + 'px' : ''; t.style.marginRight = !solo && dx ? -dx + 'px' : ''; }
    }
  },
  // Stats and tips: the panel as a sheet
  infoOpen(){ if (this.playing() || !this.staged()) return; this.infoOn = true; const g = document.querySelector('#view .mngame'); if (g) g.classList.add('info'); const x = document.querySelector('#view .mninfohd .x'); if (x) x.focus({preventScroll: true}); setHash(); },
  infoClose(){ if (!this.infoOn) return; this.infoOn = false; const g = document.querySelector('#view .mngame'); if (g) g.classList.remove('info'); const b = document.querySelector('#view [data-mninfo]'); if (b) b.focus({preventScroll: true}); setHash(); },
  medalRow(id){ const m = this.medalsHTML(id); return m ? `<p class="mnmedrow"><span>Medals</span>${m}</p>` : ''; },
  medalsHTML(id){
    const best = this.rd(id).best || 0, B = typeof BADGES !== 'undefined' ? BADGES.filter(x => x.mini === this.key(id)) : [];
    return B.length ? `<span class="mnmeds" role="img" aria-label="${B.filter(b => best >= b.at).length} of ${B.length} badges">${B.map(b => `<i class="${best >= b.at ? 'on ' : ''}t-${b.tier}">${b.at}</i>`).join('')}</span>` : '';
  },
  footHTML(g, G){
    const R = this.rd(g.id), done = G.state === 'done', info = `<button class="btn small mninfob" type="button" data-mninfo aria-haspopup="dialog">${this.PICS.info}<span>Stats and tips</span></button>`;
    const pick = g.id === 'follow' ? this.pieceHTML() : '';
    const word = G.prac ? '<b>Practice</b><span>Nothing is kept</span>' : done && G.top ? `<b class="new">New best</b>${this.medalsHTML(g.id)}` : R.n ? `<span>Best</span><b class="tnum">${R.best || 0}</b>${this.medalsHTML(g.id)}` : `<span>${g.secs} seconds</span>${this.medalsHTML(g.id)}`;
    // (a tall phone has room under them for what the sheet leads with: the tiles and the next badge)
    const extra = R.n || done ? `<div class="mnextra">${done ? `<span class="mntiles">${this.tile(G.score, g.id === 'follow' ? 'Points' : 'Right')}${this.tile(G.miss.length, 'Missed')}${this.tile(G.best, 'In a row')}</span>` : this.tiles(R)}${this.nextHTML(g.id)}</div>` : `<div class="mnextra">${bullets(this.rules(g).slice(0, 2))}</div>`;
    return `${pick}<div class="mnbrief"><p class="mnrec">${word}</p>${info}</div><div class="mnbrief run">${this.tapeHTML(G).replace('id="mnTape"', 'id="mnTape2"')}</div>${extra}`;
  },
  sideHTML(G){ return `<span class="mnside" id="mnSide" data-tip="The board is seen from ${G.flip ? 'Black' : 'White'}'s side"><span class="mnkg">${pieceIcon('k', !G.flip)}</span><b>${G.flip ? 'Black' : 'White'}</b></span>`; },

  // ---- the board. o.flip: from Black's side; o.blank: the colours hidden; o.on: squares shown in their colour all the
  // same; o.coords: the letters and numbers; o.marks: [square, kind, label]; o.dots: squares dotted; o.piece: {pc, at,
  // white, off}; o.wave: the colours come back in a wave (the end of a run); and for the trainer's pictures o.tints:
  // [square, kind] squares washed in a colour, and o.pieces: [{pc, at, white}] pieces that only stand there
  mark(i, k, flip, label){ const [x, y] = this.sq(i, flip);
    return `<g class="mnm ${k}"><rect x="${x + 6}" y="${y + 6}" width="88" height="88" rx="12"/><text x="${x + 50}" y="${y + 62}" text-anchor="middle">${label || this.name(i)}</text></g>`; },
  board(o = {}){
    const on = new Set(o.on || []), flip = !!o.flip;
    let s = `<svg viewBox="0 0 800 800" role="img" aria-label="${o.label || 'The board'}"><rect class="q0" width="800" height="800"/>`;
    for (let i = 0; i < 64; i++){ const [x, y] = this.sq(i, flip);
      s += `<rect class="q ${this.dark(i) ? 'd' : 'l'}${on.has(i) ? ' on' : ''}" data-q="${i}" x="${x}" y="${y}" width="100" height="100"${o.wave ? ` style="--k:${(x + y) / 100}"` : ''}/>`; }
    if (o.blank) s += `<path class="grid2" d="${[1, 2, 3, 4, 5, 6, 7].map(k => `M${k * 100 + 2} 0V800M0 ${k * 100 + 2}H800`).join('')}"/><path class="grid" d="${[1, 2, 3, 4, 5, 6, 7].map(k => `M${k * 100} 0V800M0 ${k * 100}H800`).join('')}"/>`;
    if (o.coords) for (let k = 0; k < 8; k++) s += `<text class="mnco" x="8" y="${k * 100 + 25}">${flip ? k + 1 : 8 - k}</text><text class="mnco" x="${k * 100 + 92}" y="790" text-anchor="end">${'abcdefgh'[flip ? 7 - k : k]}</text>`;
    if (o.tints) s += o.tints.map(([i, k]) => { const [x, y] = this.sq(i, flip); return `<rect class="mnti ${k}" x="${x}" y="${y}" width="100" height="100"/>`; }).join('');
    s += `<rect class="night" width="800" height="800"/>${o.shade ? '<path class="mnshade" d="M470 0H800V800H250z"/>' : ''}<g class="mndots">${this.dotsSVG(o.dots, flip)}</g><g class="mnmk">${(o.marks || []).map(m => this.mark(m[0], m[1], flip, m[2])).join('')}</g><g class="mnfl"></g>`;
    if (o.pieces) s += o.pieces.map(p => { const [x, y] = this.sq(p.at, flip); return `<use class="mnp2" href="#p-${p.white ? 'w' : 'b'}${p.pc}" x="${x}" y="${y}" width="100" height="100"/>`; }).join('');
    if (o.piece){ const p = o.piece, [x, y] = this.sq(p.at, flip); s += `<g class="mnpc${p.off ? ' off' : ''}" style="transform:translate(${x}px,${y}px)"><use href="#p-${p.white ? 'w' : 'b'}${p.pc}" width="100" height="100"/></g>`; }
    return s + '</svg>';
  },
  dotsSVG(dots, flip){ return (dots || []).map(i => { const [x, y] = this.sq(i, flip); return `<circle class="mndot" cx="${x + 50}" cy="${y + 50}" r="15"/>`; }).join(''); },
  // a game's picture on its card
  pic(id){
    const q = n => 'abcdefgh'.indexOf(n[0]) + (+n[1] - 1) * 8;
    if (id === 'find') return this.board({marks: [[q('e4'), 'ok'], [q('g6'), 'bad'], [q('c6'), 'ask', '?']]});
    if (id === 'follow') return this.board({shade: true, piece: {pc: 'b', at: q('c1'), white: true}, dots: this.reach('b', q('c1')).filter(i => i !== q('g5')), marks: [[q('g5'), 'ok']]});
    const ok = ['f5', 'c3', 'g7', 'b6'].map(q), bad = q('e2');
    return this.board({blank: true, on: ok.concat([bad]), marks: ok.map(i => [i, 'ok']).concat([[bad, 'bad'], [q('d4'), 'ask', '?']])});
  },

  // ---- the tab's page: Play as, then a card a game
  tile: (v, l) => `<span class="mnt"><b class="tnum">${v}</b><i>${l}</i></span>`,
  tiles(R){ return R.n ? `<span class="mntiles">${this.tile(R.best || 0, 'Best')}${this.tile(R.row || 0, 'In a row')}${this.tile(R.n, R.n === 1 ? 'Run' : 'Runs')}</span>` : ''; },
  lvHTML(g, tag = 'p'){ return `<${tag} class="mnlv"><span class="mnpips" role="img" aria-label="Level ${g.level} of ${MINI.length}">${MINI.map((_, k) => `<i${k < g.level ? ' class="on"' : ''}></i>`).join('')}</span>${esc(g.skill)}</${tag}>`; },
  cardHTML(g){ const R = this.rd(g.id), pc = g.id === 'follow' && this.fp() !== 'a' ? this.FP.find(p => p[0] === this.fp())[1] : '';
    return `<button class="mncard g-${g.id}" type="button" data-mini="${g.id}"><span class="mnpic board mnboard${g.id === 'colours' ? ' blank' : ''}" aria-hidden="true" data-mndemo="${g.id}">${this.pic(g.id)}</span>
      <span class="mntx">${this.lvHTML(g, 'span')}<b class="mnname">${esc(g.name)}</b><span class="mnline">${esc(g.line)}</span><span class="mncrec">${R.n || pc ? `<span class="mnbestc">${pc}${pc && R.n ? ' · ' : ''}${R.n ? `Best <b class="tnum">${R.best || 0}</b>` : ''}</span>` : ''}${this.medalsHTML(g.id)}</span>${this.prac(g.id) ? '<span class="mnbestc mnprc">Practice is on</span>' : ''}<span class="btn primary mngo">Play</span></span></button>`; },
  // The tab's first page, to the measure of the Quizzes' (asked for: the same magnitude, with what fits this tab). Its
  // name in the display face with Play as beside it, the trainer's row, then the stage: the three games side by side
  // on slants, each in its own light (day, the board's green, night: they get harder as the light goes), its board
  // tilted and playing its own game in silence (Mini.Demo), its level, its line, its best and its medals, and Play.
  renderHub(){
    view.innerHTML = `<div class="mnhub"><div class="mntop"><div><p class="kicker">Mini games</p><h2>Pick a game</h2></div><div class="mnbar">${this.viewHTML(this.view() === 'x' ? 'The board turns as you play' : '')}</div></div>
      ${Squares.cardHTML()}<div class="mngrid mnfront" id="mnFront">${MINI.map(g => this.cardHTML(g)).join('')}</div></div>`;
    view.querySelectorAll('[data-mini]').forEach(b => b.onclick = () => this.open(b.dataset.mini, true));
    const fr = document.getElementById('mnFront');      // (the part under a mouse widens: the stage is told which, a finger never widens one)
    if (fr){ fr.onpointerover = e => { const c = e.pointerType === 'mouse' && e.target.closest('.mncard'), k = c ? c.dataset.mini : ''; if (fr.dataset.hov !== k) fr.dataset.hov = k; }; fr.onpointerleave = () => { fr.dataset.hov = ''; }; }
    this.wireView(); this.Demo.start();
  },
  // The games play themselves on their cards, in silence: a scripted loop a game (nothing is dealt at random), one board
  // drawn a tick, the three in turn. Nothing plays with less motion asked for or animations off, or once the page is left.
  Demo: {
    t: 0, k: 0, at: {}, T: 780,
    q: n => 'abcdefgh'.indexOf(n[0]) + (+n[1] - 1) * 8,
    frames(id){
      const q = this.q, M = Mini;
      if (id === 'find'){ const out = []; for (const [ask, tap] of [['e4', 'e4'], ['g6', 'g6'], ['c3', 'd3'], ['b7', 'b7'], ['f2', 'f2'], ['d5', 'd5'], ['h4', 'g4'], ['a6', 'a6']]){
        out.push({marks: [[q(ask), 'ask', ask]]}); out.push(ask === tap ? {marks: [[q(ask), 'ok', ask]]} : {marks: [[q(tap), 'bad', tap], [q(ask), 'ask', ask]]}); } return out; }
      if (id === 'colours'){ const out = []; let on = []; for (const [ask, ok] of [['f5', 1], ['c3', 1], ['g7', 1], ['e2', 0], ['b6', 1], ['d4', 1], ['h1', 1], ['a5', 0]]){
        const keep = on.slice(-3); out.push({blank: true, on: keep.map(x => x[0]), marks: keep.map(x => [x[0], x[1] ? 'ok' : 'bad']).concat([[q(ask), 'ask', '?']])});
        on.push([q(ask), ok]); const now = on.slice(-4); out.push({blank: true, on: now.map(x => x[0]), marks: now.map(x => [x[0], x[1] ? 'ok' : 'bad'])}); } return out; }
      const out = []; let at = q('c1'); const hops = [['b', 'g5', 0], ['b', 'd2', 0], ['b', 'a5', 1], ['n', 'c6', 1], ['n', 'e5', 1], ['n', 'g4', 0], ['n', 'e3', 0], ['b', 'c1', 0]]; let pc = 'b';
      for (const [p, to, dark] of hops){ if (p !== pc){ pc = p; } const reach = M.reach(pc, at).filter(i => i !== q(to));
        out.push({shade: !!dark, piece: {pc, at, white: true}, dots: reach, marks: [[q(to), 'ask', '?']]}); at = q(to); out.push({shade: !!dark, piece: {pc, at, white: true}, marks: [[at, 'ok']]}); }
      return out;
    },
    start(){
      this.stop(); if (reduced || SET.anim === false) return;
      this.els = [...view.querySelectorAll('[data-mndemo]')].map(el => ({el, id: el.dataset.mndemo, fr: this.frames(el.dataset.mndemo), i: -1})); if (!this.els.length) return;
      this.t = setInterval(() => this.tick(), this.T);
    },
    stop(){ if (this.t) clearInterval(this.t); this.t = 0; this.els = []; },
    tick(){
      if (document.hidden || !this.els.length) return; if (!this.els[0].el.isConnected) return this.stop();
      const hov = this.els.find(r => { const c = r.el.closest('.mncard'); return c && c.matches(':hover'); }), r = hov || this.els[this.k++ % this.els.length];
      r.i = (r.i + 1) % r.fr.length; r.el.innerHTML = Mini.board(r.fr[r.i]);
    }
  },
  // into a game from its card: the game is there at once, and a curtain in the card's light sweeps off it
  curtain(id){
    if (reduced || SET.anim === false) return; const g = this.game(id); if (!g) return;
    document.querySelectorAll('.mncurtain').forEach(e => e.remove());
    const c = document.createElement('div'); c.className = 'mncurtain g-' + id; c.setAttribute('aria-hidden', 'true'); c.innerHTML = `<b>${esc(g.name)}</b>`;
    document.body.appendChild(c); setTimeout(() => c.remove(), 720);
  },
  render(){
    if (S.mini && !this.has(S.mini)) S.mini = null;
    if (S.mini === 'learn'){ this.halt(); S.mg = null; Squares.render(); }
    else if (S.mini){ S.ml = null; this.renderGame(); }
    else { this.halt(); Squares.halt(); S.mg = null; S.ml = null; this.renderHub(); }
  },

  // ---- getting in and out
  open(id, from){ if (!this.has(id)) return; this.Demo.stop(); S.mini = id; S.ml = null; if (id === 'learn') S.mg = null; else this.arm(); go('mini', {top: true}); if (from && id !== 'learn') this.curtain(id); },
  WAIT: 700,      // a run just over takes no tap for this long: the answers stood where Play again now stands
  fresh(){ const G = S.mg; return !!G && G.state === 'done' && performance.now() - (G.overAt || 0) < this.WAIT; },
  again(){ if (!S.mini || this.fresh()) return; this.infoOn = false; this.arm(); render(); },
  // Restart: the run on the board is dropped (nothing of it is kept) and a new one stands ready, its clock waiting
  // for the first answer. Before a first answer there is nothing to restart (the button waits); once a run is over it
  // is Play again
  restart(keep){
    const G = S.mg; if (!G || !S.mini || G.state === 'armed') return false;
    if (G.state === 'done'){ this.again(); return true; }
    // (the button keeps the focus only when the keyboard pressed it: left on it after a click, a stray Enter would restart again)
    const was = Math.min(1, this.left() / (this.game(G.id).secs * 1000)), held = !!keep && document.activeElement && document.activeElement.id === 'mnRe';
    this.fxClear(); [this.ft, this.rt, this.TT].forEach(clearTimeout); this.arm(); render();
    if (typeof Coach !== 'undefined') Coach.hush();          // (a restart is still the middle of playing: the coach keeps out of it)
    const re = document.getElementById('mnRe'), c = document.querySelector('#mnClock i'), say = document.getElementById('mnSay');
    if (say) say.textContent = 'A new run.';
    if (re && held) re.focus({preventScroll: true});
    if (reduced || !SET.anim) return true;
    if (re){ re.classList.add('going'); setTimeout(() => re.classList.remove('going'), 420); }
    // the rail fills again from where the run stood
    if (c){ c.style.transition = 'none'; c.style.transform = `scaleX(${was.toFixed(4)})`; void c.offsetWidth; c.style.transition = 'transform .26s cubic-bezier(.2,.8,.2,1)'; c.style.transform = 'scaleX(1)';
      setTimeout(() => { if (c.isConnected && S.mg && S.mg.state === 'armed'){ c.style.transition = ''; c.style.transform = ''; } else if (c.isConnected) c.style.transition = ''; }, 300); }
    return true;
  },
  halt(){ clearInterval(this.T); this.T = 0; if (S.mg) clearTimeout(S.mg.lockT); },
  drop(){ this.halt(); Squares.halt(); this.fxClear(); this.sheetClose(); this.infoOn = false; S.mg = null; S.ml = null; S.mini = null; },
  leave(){ this.drop(); go('mini', {top: true}); },
  sync(){ if (S.view !== 'mini' && (S.mini || S.mg)) this.drop(); },

  // ---- a run. armed: the first question is up and the clock waits for the first answer; run; done
  arm(){
    this.halt(); const g = this.game(S.mini);
    const G = S.mg = {id: g.id, state: 'armed', score: 0, right: 0, row: 0, best: 0, n: 0, miss: [], log: [], tape: [], yn: [], end: 0, lock: 0, asked: performance.now(), flip: this.startFlip(), last: null, hold: false, top: false, sq: null, prac: this.prac(g.id)};
    this.deal(G);
  },
  // the next thing to ask. True when the board turns for it (Both: every TURN squares, or with a new piece)
  deal(G){
    const both = this.view() === 'x';
    if (G.id === 'follow'){
      let turn = false;
      if (G.pc === undefined || G.life >= this.LIFE){ turn = both && G.pc !== undefined; this.piece(G); } else G.fresh = false;
      G.hid = !G.prac && G.row >= this.DARK && !G.fresh;        // dark: after a run of right answers, but a new piece is seen once (never in practice)
      this.target(G); return turn;
    }
    G.sq = this.pick(); return both && G.n > 0 && G.n % this.TURN === 0;
  },
  // the next square: never the one just asked, seldom one of the last few, and more often one that has been missed
  pick(){
    const G = S.mg, R = this.rd(G.id), r = R.r || [], w = R.w || [], recent = G.log.slice(-6).map(x => x[0]), ws = []; let tot = 0;
    for (let i = 0; i < 64; i++){ const a = r[i] || 0, b = w[i] || 0, x = i === G.sq ? 0 : recent.includes(i) ? .1 : 1 + 3 * b / (a + b + 2); ws.push(x); tot += x; }
    let t = this.rand() * tot; for (let i = 0; i < 64; i++){ t -= ws[i]; if (t <= 0) return i; } return 63;
  },
  // a new piece on a new square. With one piece picked it is that piece again, from a new square. With all four the
  // pieces come in the same order in every run (rook, bishop, knight, queen, and round again), so no run is dealt an
  // easier hand than another: a run with three rooks once beat one with three knights, and that was luck
  piece(G){
    const fp = this.fp(), pc = fp === 'a' ? this.PCS[(G.pid || 0) % this.PCS.length] : fp;
    let at; do { at = Math.floor(this.rand() * 64); } while (at === G.at);
    G.pc = pc; G.at = at; G.life = 0; G.fresh = true; G.tg = null; G.pid = (G.pid || 0) + 1;
  },
  // the square to ask about: as often one it can go to as one it can't (never four of a kind running), and a square it
  // can't go to is mostly a near miss: beside one of its lines, and for a bishop on its own colour
  target(G){
    const reach = this.reach(G.pc, G.at), set = new Set(reach), last = G.yn.slice(-3);
    const yes = last.length === 3 && last.every(v => v === last[0]) ? !last[0] : this.rand() < .5;
    let pool;
    if (yes) pool = reach.filter(s => s !== G.tg);
    else {
      const no = Array.from({length: 64}, (_, s) => s).filter(s => !set.has(s) && s !== G.at && s !== G.tg);
      const beside = s => reach.some(t => Math.max(Math.abs((t & 7) - (s & 7)), Math.abs((t >> 3) - (s >> 3))) === 1);
      const close = no.filter(s => beside(s) && (G.pc !== 'b' || this.dark(s) === this.dark(G.at)));
      pool = close.length >= 3 && this.rand() < .8 ? close : no;
    }
    if (!pool.length) pool = reach;
    G.tg = pool[Math.floor(this.rand() * pool.length)]; G.yn.push(set.has(G.tg));
  },
  // ---- an answer from a hand. Two things keep one press from answering two questions. A key held down is one press
  // however long it is held: its repeats answer nothing, and the same key answers again only once it has been let go
  // (press: the browser's own word for a repeat, a key that never came up, or one that "came up" and went down in the
  // same instant, which is how some systems report a repeat). And a question takes no answer in its first GAP
  // milliseconds, from a key, a button or a tap: nobody reads a square that fast, so whatever lands then was meant for
  // the question before.
  keys: {},
  press(e){
    const now = performance.now(), k = e.code || e.key, st = this.keys[k] || (this.keys[k] = {down: false, at: -1e9, up: -1e9});
    const again = !!e.repeat || (st.down && now - st.at < 1000) || now - st.up < 25;
    st.down = true; st.at = now; return !again;
  },
  release(e){ const st = this.keys[e.code || e.key]; if (st){ st.down = false; st.up = performance.now(); } },
  take(x){ const G = S.mg; if (!G || performance.now() - (G.asked || 0) < this.GAP) return false; this.answer(x); return true; },
  // an answer: 'l' or 'd' (Light or dark?), a square's number (Find the square), 'y' or 'n' (Follow the piece)
  answer(x){
    // (hold: a miss is up and the next question is not dealt yet. The miss's lock and the timer that deals run out
    // together, and an answer that landed between the two would count for the old question a second time)
    const G = S.mg, now = performance.now(); if (!G || G.state === 'done' || G.hold || now < G.lock) return;
    if (G.id === 'find' ? typeof x !== 'number' : typeof x !== 'string') return;
    const g = this.game(G.id), root = document.querySelector('#view .mngame');
    if (G.state === 'armed'){ G.state = 'run'; G.end = now + g.secs * 1000; this.T = setInterval(() => this.tick(), 50); if (typeof Coach !== 'undefined') Coach.hush(); if (root) root.dataset.st = 'run'; const re = document.getElementById('mnRe'); if (re) re.setAttribute('aria-disabled', 'false'); }
    let ok, pts = 1, L;
    if (G.id === 'follow'){
      const truth = this.reach(G.pc, G.at).includes(G.tg); ok = (x === 'y') === truth; pts = G.hid ? 2 : 1;
      L = {ok, x, truth, pc: G.pc, from: G.at, tg: G.tg, hid: G.hid}; G.log.push([this.fp() === 'a' ? this.PCS.indexOf(G.pc) : truth ? 0 : 1, ok ? 1 : 0]); if (!ok) G.miss.push(G.pc);      // (kept by piece, or with one piece by whether it could go there)
      if (truth) G.at = G.tg;         // it can go there: it goes
      G.life++;
    } else {
      const i = G.sq; ok = G.id === 'find' ? x === i : (x === 'd') === this.dark(i);
      L = {i, ok, x}; G.log.push([i, ok ? 1 : 0]); if (!ok) G.miss.push(i);
    }
    L.pts = ok ? pts : 0; L.t = now; G.n++; G.last = L; G.tape.push(!ok ? 'bad' : pts === 2 ? 'ok two' : 'ok');
    if (ok){ G.right++; G.score += pts; G.row++; G.best = Math.max(G.best, G.row); Sound.play('move'); }
    else { L.lost = G.row; G.row = 0; G.end -= this.MISS * 1000; Sound.play('wrong'); }
    const hold = ok ? 0 : this.HOLD[G.id];
    G.hold = !!hold; this.show(G);
    const next = () => { if (S.mg !== G || G.state !== 'run') return; G.hold = false; const turn = this.deal(G); if (turn) this.turn(G); this.ask(G, turn); };
    if (hold){ G.lock = now + hold; G.lockT = setTimeout(next, hold); } else next();
  },
  left(){ const G = S.mg; return !G ? 0 : G.state === 'armed' ? this.game(G.id).secs * 1000 : G.state === 'run' ? Math.max(0, G.end - performance.now()) : 0; },
  tick(){
    const G = S.mg; if (!G || G.state !== 'run'){ this.halt(); return; }
    const ms = this.left(), c = document.getElementById('mnClock');
    if (c){ c.firstElementChild.style.transform = `scaleX(${Math.min(1, ms / (this.game(G.id).secs * 1000)).toFixed(4)})`; c.classList.toggle('mid', ms < 10000 && ms >= 5000); c.classList.toggle('low', ms < 5000); c.setAttribute('aria-valuenow', Math.ceil(ms / 1000)); }
    if (ms <= 0) this.finish();
  },
  finish(){
    const G = S.mg; if (!G || G.state === 'done') return;
    this.halt(); G.state = 'done'; G.hold = false; G.hid = false; G.overAt = performance.now();
    if (G.prac){ G.top = false; Sound.play('done'); render(); return; }       // practice: nothing of the run is kept
    const R = this.st(G.id), was = R.best || 0, len = G.id !== 'follow' ? 64 : this.fp() === 'a' ? this.PCS.length : 2;
    R.n = (R.n || 0) + 1; if (G.score >= this.OK) R.ok = (R.ok || 0) + 1;
    G.top = G.score > was; R.best = Math.max(was, G.score); R.row = Math.max(R.row || 0, G.best); R.at = Date.now();
    for (const f of ['r', 'w']) R[f] = Array.from({length: len}, (_, k) => (R[f] || [])[k] || 0);
    for (const [i, ok] of G.log) (ok ? R.r : R.w)[i]++;
    Sound.play(G.top ? 'win' : 'done'); this.buzz(G.top ? [14, 50, 14, 50, 40] : 30);
    // a medal this score is the first to reach (the highest of them): struck over the board, then it goes to its place
    const won = typeof BADGES !== 'undefined' ? BADGES.filter(b => b.mini === this.key(G.id) && was < b.at && G.score >= b.at).pop() : null; G.medal = won ? won.at : 0;
    if (won && !reduced && SET.anim !== false) Moment.start(1900);      // (the medal is seen first: its badge's word and a level wait behind it)
    Prog.save(); render();
    if (G.top && typeof burst === 'function') burst(document.getElementById('mnAsk'), 18);
    if (won) this.strike(G, won);
  },
  // The medal a run has just earned: a disc struck onto the board (a ring, the board's edge in its colour), held a
  // moment, then thrown to its place among the game's medals, which lights as it lands. In the layer the misses are
  // drawn in: over the page, moving nothing in it. With animations off the place is simply lit.
  strike(G, B){
    // (its place: the one of the game's medal rows that is really on the screen; on a phone the panel's is in a sheet off it)
    const seen = e => { const r = e.getBoundingClientRect(); if (!r.width || r.bottom <= 0 || r.top >= innerHeight) return false; const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!t && (t === e || e.contains(t) || t.contains(e)); };
    const slot = [...document.querySelectorAll('#view .mnmeds i')].filter(e => +e.textContent === B.at && seen(e))[0], bd = document.getElementById('mnb');
    if (!slot || !bd || reduced || SET.anim === false || typeof medalSVG !== 'function') return;
    const r = bd.getBoundingClientRect(), size = Math.round(Math.min(r.width * .46, 190)), fx = this.fx(), d = document.createElement('div');
    d.className = 'mnstrike t-' + B.tier; d.style.cssText = `left:${Math.round(r.left + r.width / 2 - size / 2)}px;top:${Math.round(r.top + r.height / 2 - size / 2)}px;width:${size}px;height:${size}px`;
    d.innerHTML = `<i class="mnsring"></i><span class="mnsdisc">${medalSVG(B.tier, String(B.at))}</span><b class="mnsword">${B.tier.charAt(0).toUpperCase() + B.tier.slice(1)} medal</b>`;
    slot.classList.add('pending'); fx.appendChild(d); this.fxT = this.fxT || [];
    this.fxT.push(setTimeout(() => {
      if (!d.isConnected) return; const a = d.getBoundingClientRect(), z = slot.getBoundingClientRect(); if (!z.width){ d.remove(); slot.classList.remove('pending'); return; }
      const dx = z.left + z.width / 2 - (a.left + a.width / 2), dy = z.top + z.height / 2 - (a.top + a.height / 2), k = z.width / a.width;
      d.classList.add('fly'); const an = d.animate([{transform: 'none', opacity: 1}, {transform: `translate(${dx}px,${dy}px) scale(${k})`, opacity: .9}], {duration: 520, easing: 'cubic-bezier(.5,0,.3,1)', fill: 'forwards'});
      an.onfinish = () => { d.remove(); if (slot.isConnected){ slot.classList.remove('pending'); slot.classList.add('fresh'); } };
    }, 1150));
  },
  // the board turns to the other side: a spin with the clock stopped (no spin where animations are off)
  turn(G){
    const now = performance.now(), ms = reduced || !SET.anim ? 0 : this.TURNMS;
    G.flip = !G.flip; if (ms && G.id !== 'colours'){ G.lock = Math.max(G.lock, now + ms); G.end += ms; }      // (a square's colour is the same from either side: nothing to wait for there)
    this.drawBoard(G, ms > 0);
    const s = document.getElementById('mnSide'), root = document.querySelector('#view .mngame');
    if (s){ s.outerHTML = this.sideHTML(G); const n = document.getElementById('mnSide'); if (n && ms) n.classList.add('new'); }
    if (root) root.dataset.side = G.flip ? 'b' : 'w';
    const say = document.getElementById('mnSay'); if (say) say.textContent = `${G.flip ? 'Black' : 'White'}'s side.`;
  },

  // ---- drawing a run without drawing the page again
  // what is marked on the board: the last square answered, and while a miss is up what was wrong with it
  marksOf(G){
    const L = G.last; if (!L) return [];
    if (G.id === 'colours') return [[L.i, L.ok ? 'ok' : 'bad']];
    if (G.id === 'find') return L.ok ? [[L.i, 'ok']] : G.hold ? [[L.x, 'bad'], [L.i, 'want']] : [[L.i, 'want']];
    return L.ok ? (L.hid ? [] : [[L.tg, L.truth ? 'ok' : 'no']]) : G.hold ? [[L.tg, 'bad']] : [];
  },
  boardOf(G){
    const done = G.state === 'done', L = G.last, lost = [...new Set(G.miss)];
    if (G.id === 'colours') return this.board({flip: G.flip, blank: !done && !G.prac, coords: G.prac || SET.coords, wave: done && !reduced && !G.prac, on: !done && L ? [L.i] : [], marks: done ? lost.map(i => [i, 'bad']) : this.marksOf(G), label: done ? 'The board' : 'The board, its colours hidden'});
    if (G.id === 'find') return this.board({flip: G.flip, coords: !!G.prac, marks: done ? lost.map(i => [i, 'bad']) : this.marksOf(G), label: G.prac ? 'The board' : 'The board, with no letters and no numbers'});
    const up = !done && G.hold && L && !L.ok;        // a miss being shown: the piece where it stood, and its squares
    return this.board({flip: G.flip, coords: !!G.prac, marks: done ? [] : this.marksOf(G), dots: up ? this.reach(L.pc, L.from) : [], label: 'The board',
      piece: {pc: up ? L.pc : G.pc, at: up ? L.from : G.at, white: !G.flip, off: !done && !up && G.hid}});
  },
  boardCls(G){ const done = G.state === 'done';
    return 'board mnboard' + (done ? ' show' : G.id === 'colours' ? (G.prac ? '' : ' blank') : G.id === 'find' ? ' tap' : G.hid && !G.hold ? ' dark' : '') + (!done && SET.mf ? ' fl' : '') + (G.prac ? ' prac' : ''); },
  drawBoard(G, spin){
    const b = document.getElementById('mnb'); if (!b) return;
    b.className = this.boardCls(G); b.innerHTML = this.boardOf(G);
    const p = b.querySelector('.mnpc'); if (p) p.dataset.pid = G.pid;
    if (G.last && G.state !== 'done') this.flash(G, G.last, true);       // (a board drawn again in mid-flash, for a turn: the flash goes on from where it was)
    clearTimeout(this.TT);
    // the spin's class goes when the spin is over: left on, everything marked on the board afterwards faded in late
    if (spin){ void b.offsetWidth; b.classList.add('turn'); this.TT = setTimeout(() => { const x = document.getElementById('mnb'); if (x) x.classList.remove('turn'); }, this.TURNMS + 30); }
  },
  // the piece on the board: where it stands now, lit or dark (a new piece jumps there, the same one slides)
  drawPiece(G){
    const p = document.querySelector('#mnb .mnpc'); if (!p) return;
    const u = p.firstElementChild, [x, y] = this.sq(G.at, G.flip), fresh = p.dataset.pid !== String(G.pid);
    if (fresh){ p.classList.add('jump'); u.setAttribute('href', `#p-${G.flip ? 'b' : 'w'}${G.pc}`); }
    p.style.transform = `translate(${x}px,${y}px)`; p.classList.toggle('off', !!G.hid && !G.hold);
    if (fresh){ p.dataset.pid = G.pid; void p.getBoundingClientRect(); p.classList.remove('jump'); }
  },
  askHTML(G){
    const g = this.game(G.id), tag = G.prac ? '<i class="mnprt">Practice</i>' : '';
    if (G.state === 'done') return `<b class="tnum">${G.score}</b><span>${g.unit[G.score === 1 ? 0 : 1]}</span>${tag}`;
    if (G.id === 'follow') return `${tag}${pieceIcon(G.pc, !G.flip)}<svg class="mnto" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg><b class="pop">${this.name(G.tg)}</b>${G.hid ? '<i class="mnx2 tnum" aria-hidden="true">×2</i>' : ''}<span class="sr">${G.hid ? 'In the dark. ' : ''}Can the ${PIECE_NAME[G.pc]} go to ${this.name(G.tg)}?</span>`;
    return `<b class="pop">${this.name(G.sq)}</b>${tag}`;
  },
  float(text, cls){
    const host = document.querySelector('#view .mnpts'); if (!host || reduced) return;
    const p = document.createElement('span'); p.className = 'mnfloat tnum ' + cls; p.textContent = text; p.setAttribute('aria-hidden', 'true'); host.appendChild(p); setTimeout(() => p.remove(), 850);
  },
  // ---- Colour flash (the setting `mf`): the square answered fills green when the answer was right and red when it was
  // wrong, with its name, and fades. A miss holds its colours for as long as the miss is up: in Find the square the one
  // tapped in red and the one asked in green. In the dark Follow the piece shows nothing for a right answer, as ever.
  // A layer of its own in the board's drawing (.mnfl: over the marks, under the piece); each flash takes itself away.
  flashes(G, L){
    const c = L.ok ? 'g' : 'r';
    return G.id === 'find' ? (L.ok ? [[L.i, 'g']] : [[L.x, 'r'], [L.i, 'g']]) : G.id === 'colours' ? [[L.i, c]] : L.ok && L.hid ? [] : [[L.tg, c]];
  },
  flash(G, L, again){
    const host = document.querySelector('#mnb .mnfl'); if (!host || !SET.mf) return;
    const solid = L.ok ? this.SOLID : this.HOLD[G.id], gone = again ? performance.now() - L.t : 0; if (gone > solid + this.FADE) return;
    for (const [i, c] of this.flashes(G, L)) this.fill(host, i, c, G.flip, solid - gone, this.name(i));
  },
  SOLID: 260, FADE: 360,
  fill(host, i, c, flip, solid, label){
    const [x, y] = this.sq(i, flip), g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    g.setAttribute('class', 'mnf ' + c); g.style.animationDelay = Math.round(solid) + 'ms';
    g.innerHTML = `<rect x="${x}" y="${y}" width="100" height="100"/>` + (label ? `<text x="${x + 50}" y="${y + 62}" text-anchor="middle">${label}</text>` : '');
    host.appendChild(g); setTimeout(() => g.remove(), Math.max(0, solid) + this.FADE + 40);       // (a timer, not the animation's end: with less motion asked for there is no animation, and the square simply goes)
  },
  // Colour flash switched on: two squares show what it looks like (no names: they would be a hint)
  demo(G){
    const host = document.querySelector('#mnb .mnfl'); if (!host) return;
    const busy = new Set([G.sq, G.at, G.tg]), free = [42, 45, 34, 37, 26, 29, 50, 53].filter(i => !busy.has(i));
    this.fill(host, free[0], 'g', G.flip, 420); setTimeout(() => { const h = document.querySelector('#mnb .mnfl'); if (h && SET.mf) this.fill(h, free[1], 'r', G.flip, 420); }, 180);
  },
  // ---- a miss, on the clock. The seconds it costs are a piece of the rail, and the miss is seen to take it: a shot
  // flies from the wrong answer to the rail, the piece breaks off in shards that fall away, a tag on the rail says what
  // was lost, the board's edge flashes and the board jolts. All of it is drawn in a layer of its own over the page
  // (#mnfx, fixed to the screen, takes no pointer), so nothing in the stage changes size or place. With animations off,
  // or for a reader who asked for less motion, the piece goes red and fades and the tag shows: nothing flies.
  fx(){ let f = document.getElementById('mnfx'); if (!f){ f = document.createElement('div'); f.id = 'mnfx'; f.className = 'mnfx'; f.setAttribute('aria-hidden', 'true'); document.body.appendChild(f); } return f; },
  fxClear(){ const f = document.getElementById('mnfx'); if (f) f.innerHTML = ''; (this.fxT || []).forEach(clearTimeout); this.fxT = []; },
  hit(G, L){
    const c = document.getElementById('mnClock'), b = document.getElementById('mnb'); if (!c || !b) return;
    const r = c.getBoundingClientRect(), br = b.getBoundingClientRect(), total = this.game(G.id).secs * 1000, ms = Math.max(0, G.end - performance.now());
    if (r.width < 40) return;
    const f1 = Math.min(1, ms / total), f0 = Math.min(1, (ms + this.MISS * 1000) / total);       // what is left, and what was
    const w = Math.max(8, (f0 - f1) * r.width), x0 = Math.min(r.left + f1 * r.width, r.right - w), cx = x0 + w / 2, cy = r.top + r.height / 2;
    const fx = this.fx(), still = this.calm(); if (!fx.firstChild) this.fxT = [];
    const later = (fn, ms) => { (this.fxT = this.fxT || []).push(setTimeout(fn, ms)); };
    const add = (cls, css, life) => { const e = document.createElement('i'); e.className = cls; for (const k in css) e.style[k] = typeof css[k] === 'number' ? css[k] + 'px' : css[k]; fx.appendChild(e); later(() => e.remove(), life); return e; };
    const tag = () => add('mntag tnum' + (still ? ' still' : ''), {left: Math.max(r.left + 40, Math.min(r.right - 40, cx)), top: cy}, 1000).textContent = `−${this.MISS}s`;
    c.classList.remove('hit'); void c.offsetWidth;
    if (still){ c.classList.add('hit'); add('mnslice', {left: x0, top: r.top, width: w, height: r.height}, 700); tag(); return; }
    // where the shot starts: the answer that was wrong (the square tapped, or the button pressed)
    let from = [br.left + br.width / 2, br.bottom];
    if (G.id === 'find'){ const [x, y] = this.sq(L.x, G.flip); from = [br.left + (x + 50) / 800 * br.width, br.top + (y + 50) / 800 * br.height]; }
    else { const a = document.querySelector(`#view .mnans[data-ans="${L.x}"]`); if (a){ const ar = a.getBoundingClientRect(); from = [ar.left + ar.width / 2, ar.top + ar.height / 2]; } }
    const dx = cx - from[0], dy = cy - from[1], dist = Math.hypot(dx, dy) || 1, T = Math.round(Math.max(110, Math.min(210, dist / 3)));
    const bend = dist * .14 * (dx < 0 ? 1 : -1), mx = from[0] + dx * .55 - dy / dist * bend, my = from[1] + dy * .55 + dx / dist * bend;
    // until the shot lands the rail looks whole: the piece is still there, in the rail's own colour
    add('mnghost', {left: x0, top: r.top, width: w, height: r.height, background: getComputedStyle(c.firstElementChild).backgroundColor}, T);
    for (let k = 0; k < 4; k++) add('mnshot' + (k ? ' tail' : ''), {left: 0, top: 0}, T + 60).animate(
      [{transform: `translate(${from[0]}px,${from[1]}px) scale(${.5 - k * .08})`, opacity: k ? .5 - k * .1 : 1}, {transform: `translate(${mx}px,${my}px) scale(${1 - k * .16})`, offset: .55}, {transform: `translate(${cx}px,${cy}px) scale(${1.15 - k * .2})`, opacity: k ? 0 : 1}],
      {duration: T, delay: k * 16, easing: 'cubic-bezier(.45,0,.85,.55)', fill: 'both'});
    later(() => {
      if (!document.getElementById('mnClock')) return;
      c.classList.add('hit');
      const n = Math.max(3, Math.min(7, Math.round(w / 9))), g = 1500;
      for (let k = 0; k < n; k++){
        const vx = (this.rand() - .35) * 230, vy = -70 - this.rand() * 150, spin = (this.rand() - .5) * 540, D = 620 + this.rand() * 160, at = t => `translate(${(vx * t).toFixed(1)}px,${(vy * t + g * t * t / 2).toFixed(1)}px) rotate(${(spin * t).toFixed(0)}deg) scale(${(1 + t * 1.1).toFixed(2)})`;
        add('mnshard', {left: x0 + k * w / n, top: r.top, width: Math.ceil(w / n), height: r.height}, D + 40).animate(
          [0, .25, .5, .75, 1].map(q => ({transform: at(q * D / 1000), opacity: q < .6 ? 1 : 1 - (q - .6) / .4, offset: q})), {duration: D, easing: 'linear', fill: 'both'});
      }
      add('mnboom', {left: cx, top: cy}, 460); tag();
      add('mnvig', {left: br.left, top: br.top, width: br.width, height: br.height, borderRadius: getComputedStyle(b).borderRadius}, 560);
      b.classList.remove('ouch'); void b.offsetWidth; b.classList.add('ouch'); later(() => { const x = document.getElementById('mnb'); if (x) x.classList.remove('ouch'); }, 340);
    }, T);
  },
  // the answer just given: the score, the board, the answers' own colours, the words
  show(G){
    const L = G.last, root = document.querySelector('#view .mngame'), b = document.getElementById('mnb'); if (!root || !b || !L) return;
    const sc = document.getElementById('mnScore');
    if (sc){ sc.textContent = G.score; if (L.ok && !reduced){ sc.classList.remove('bump'); void sc.offsetWidth; sc.classList.add('bump'); } }
    const row = document.getElementById('mnRow');
    if (row){ clearTimeout(this.rt); row.classList.remove('lost');
      // a run of right answers that a miss ends: its flame goes out and drops, it doesn't just vanish
      if (!L.ok && L.lost >= 3 && !this.calm()){ row.hidden = false; row.lastElementChild.textContent = L.lost; void row.offsetWidth; row.classList.add('lost');
        this.rt = setTimeout(() => { const r = document.getElementById('mnRow'); if (r){ r.classList.remove('lost'); r.hidden = !S.mg || S.mg.row < 3; if (S.mg) r.lastElementChild.textContent = S.mg.row; } }, 540); }
      else { row.hidden = G.row < 3; row.lastElementChild.textContent = G.row; } }
    for (const id of ['mnTape', 'mnTape2']){ const tape = document.getElementById(id); if (tape) tape.insertAdjacentHTML('beforeend', `<i class="${G.tape[G.tape.length - 1]}"></i>`); }
    this.buzz(L.ok ? 8 : [22, 40, 22]);
    if (L.pts === 2) this.float('+2', 'up');
    if (!L.ok) this.hit(G, L);
    if (G.id === 'colours'){ b.querySelectorAll('.q.on').forEach(q => q.classList.remove('on')); const q = b.querySelector(`.q[data-q="${L.i}"]`); if (q) q.classList.add('on'); }
    if (G.id === 'follow'){
      if (!L.ok){ b.classList.remove('dark'); const p = b.querySelector('.mnpc'); if (p) p.classList.remove('off'); b.querySelector('.mndots').innerHTML = this.dotsSVG(this.reach(L.pc, L.from), G.flip); }
      else if (L.truth){ const p = b.querySelector('.mnpc'), [x, y] = this.sq(G.at, G.flip); if (p) p.style.transform = `translate(${x}px,${y}px)`; }
    }
    b.querySelector('.mnmk').innerHTML = this.marksOf(G).map(m => this.mark(m[0], m[1], G.flip, m[2])).join('');
    this.flash(G, L);
    // the two answers: the right one lights up, the wrong one pressed goes red for as long as the miss is up
    const right = G.id === 'colours' ? (this.dark(L.i) ? 'd' : 'l') : G.id === 'follow' ? (L.truth ? 'y' : 'n') : null;
    if (right){ root.querySelectorAll('.mnans').forEach(a => { a.classList.remove('hit', 'no'); void a.offsetWidth; if (a.dataset.ans === right) a.classList.add('hit'); else if (!L.ok) a.classList.add('no'); });
      clearTimeout(this.ft); this.ft = setTimeout(() => root.querySelectorAll('.mnans').forEach(a => a.classList.remove('hit', 'no')), L.ok ? 260 : this.HOLD[G.id]); }
    const words = L.ok ? '' : G.id === 'colours' ? `${this.name(L.i)} is ${this.dark(L.i) ? 'dark' : 'light'}.` : G.id === 'find' ? `You tapped ${this.name(L.x)}.` : `The ${PIECE_NAME[L.pc]} ${L.truth ? 'can' : 'can\'t'} go to ${this.name(L.tg)}.`;
    const say = document.getElementById('mnSay'); if (say) say.textContent = words;
    const cap = document.getElementById('mnCap'); if (cap){ cap.textContent = G.id === 'find' && !L.ok ? `You tapped ${this.name(L.x)}` : ''; cap.classList.toggle('bad', !L.ok); }
    this.tick();
  },
  // the next question: the plate, and what of the last answer stays on the board (a turn has drawn the board itself)
  ask(G, turned){
    const a = document.getElementById('mnAsk'), b = document.getElementById('mnb');
    G.asked = performance.now();
    if (a){ a.innerHTML = this.askHTML(G); a.classList.toggle('dark', !!G.hid); this.cap(); }
    if (b && !turned){
      if (G.id === 'follow'){ b.querySelector('.mndots').innerHTML = ''; if (!G.last || !G.last.ok) b.querySelector('.mnmk').innerHTML = ''; this.drawPiece(G); b.classList.toggle('dark', !!G.hid); }
      else if (G.last && !G.last.ok) b.querySelector('.mnmk').innerHTML = this.marksOf(G).map(m => this.mark(m[0], m[1], G.flip, m[2])).join('');
    }
    const cap = document.getElementById('mnCap'); if (cap && !G.hold){ cap.textContent = ''; cap.classList.remove('bad'); }
    this.tick();
  },

  // ---- the panel beside the board
  sqChip(i){ const d = this.dark(i); return `<span class="mnsq ${d ? 'd' : 'l'}"><i class="mnsw" aria-hidden="true"></i>${this.name(i)}<span class="sr"> ${d ? 'dark' : 'light'}</span></span>`; },
  // the squares that are missed most: twice or more, and one answer in four
  weak(id){ const R = this.rd(id), r = R.r || [], w = R.w || [];
    return w.map((b, i) => [i, b || 0, (b || 0) / ((r[i] || 0) + (b || 0) || 1)]).filter(x => x[1] >= 2 && x[2] >= .25).sort((a, b) => b[1] - a[1] || b[2] - a[2]).slice(0, 4).map(x => x[0]); },
  // where the misses are, over every run: the board in small, a square the redder the more of its answers were wrong;
  // for Follow the piece, each piece with the share of its answers that were right
  statsHTML(id){
    const R = this.rd(id), r = R.r || [], w = R.w || [];
    if (id === 'follow'){
      // all four: a bar a piece; one piece: a bar for the squares it could go to and one for those it couldn't
      const one = this.fp() !== 'a', rows = (one ? [['y', r[0] || 0, w[0] || 0], ['n', r[1] || 0, w[1] || 0]] : [...this.PCS].map((p, k) => [p, r[k] || 0, w[k] || 0])).filter(x => x[1] + x[2] >= 3); if (!rows.length) return '';
      return `<div class="mnstat col"><p class="mnsth">${one ? 'Your answers' : 'Your pieces'}</p><ul class="mnpcs${one ? ' yn' : ''}">${rows.map(([p, a, b]) => { const pct = Math.round(a / (a + b) * 100);
        return `<li>${one ? `<span>${p === 'y' ? 'It can' : 'It can\'t'}</span>` : pieceIcon(p, true)}<span class="mnbar2" aria-hidden="true"><i style="width:${pct}%"></i></span><b class="tnum">${pct}%</b><span class="sr"> ${one ? 'right' : `of ${PIECE_NAME[p]} answers right`}</span></li>`; }).join('')}</ul></div>`;
    }
    if (!w.some(Boolean)) return '';
    let s = '';
    for (let i = 0; i < 64; i++){ const a = r[i] || 0, b = w[i] || 0, x = (i & 7) * 10, y = (7 - (i >> 3)) * 10;
      s += `<rect class="${a + b ? 'k' : 'u'}" x="${x + .5}" y="${y + .5}" width="9" height="9" rx="1.6"/>` + (b ? `<rect class="m" x="${x + .5}" y="${y + .5}" width="9" height="9" rx="1.6" fill-opacity="${Math.min(1, .25 + b / (a + b)).toFixed(2)}"/>` : ''); }
    const wk = this.weak(id);
    return `<div class="mnstat"><svg class="mnheat" viewBox="0 0 80 80" role="img" aria-label="The board from White's side: the squares you miss in red">${s}</svg>
      <div class="mnstx"><p class="mnsth">Where you miss</p>${wk.length ? `<p class="mnweak">${wk.map(i => this.sqChip(i)).join('')}</p>` : ''}</div></div>`;
  },
  // the next badge a run can earn, and the score it asks for
  nextHTML(id){ const best = this.rd(id).best || 0, B = typeof BADGES !== 'undefined' ? BADGES.filter(x => x.mini === this.key(id) && x.at > best)[0] : null;
    return B ? `<p class="mnnext"><span class="mnmedal" aria-hidden="true">${medalSVG(B.tier, B.glyph)}</span><span><b>${esc(B.name)}</b> at ${B.at} in one run</span></p>` : ''; },
  howHTML(g){ return `<details class="mnhow"><summary>How to see it</summary>${bullets((g.howp || {})[this.fp()] || g.how)}</details>`; },
  rules(g){
    const a = `${g.secs} seconds, from your first ${g.id === 'find' ? 'tap' : 'answer'}`, m = `A miss costs ${this.MISS} seconds`;
    return (g.id === 'follow' ? ['Can the piece go there in one move? If it can, it goes', `${g.secs} seconds. A miss costs ${this.MISS}`].concat(this.prac(g.id) ? [] : 'Three right in a row and it goes dark: answers count double',      // (in practice it never goes dark)
      this.fp() === 'a' ? 'The pieces come in the same order every run' : `It starts from a new square every ${this.LIFE} questions`) : [a, m]).concat(this.turnNote(g.id) || []);
  },
  tapeHTML(G){ return `<div class="mntape" id="mnTape" aria-hidden="true">${G.tape.map(c => `<i class="${c}"></i>`).join('')}</div>`; },
  missedHTML(G){
    if (!G.miss.length) return '';
    if (G.id !== 'follow') return `<p class="mnweak"><span>Missed</span>${[...new Set(G.miss)].map(i => this.sqChip(i)).join('')}</p>`;
    const n = {}; for (const p of G.miss) n[p] = (n[p] || 0) + 1;
    return `<p class="mnweak"><span>Missed</span>${Object.keys(n).map(p => `<span class="mnsq">${pieceIcon(p, true)}${n[p] > 1 ? `×${n[p]}` : ''}<span class="sr"> ${PIECE_NAME[p]}</span></span>`).join('')}</p>`;
  },
  panelHTML(g, G, R){
    const done = G.state === 'done', pick = g.id === 'follow' ? this.pieceHTML() : '';
    const head = done
      ? `<p class="kicker">${esc(g.name)}</p><div class="donebox ${G.top ? '' : 'plain'}"><h4>${G.prac ? 'Practice run' : G.top ? 'New best' : 'Time\'s up'}</h4>
          <span class="mntiles">${this.tile(G.score, g.id === 'follow' ? 'Points' : 'Right')}${this.tile(G.miss.length, 'Missed')}${this.tile(G.best, 'In a row')}</span>${G.prac ? '' : this.medalRow(g.id)}${this.tapeHTML(G)}${this.missedHTML(G)}</div>${pick}`
      : `${this.lvHTML(g)}<h3>${esc(g.name)}</h3>${pick}${G.prac ? `<p class="mnpnote"><b>Practice</b><span>${this.PRAC[g.id]}. Nothing is kept.</span></p>` : ''}${bullets(this.rules(g))}${this.tapeHTML(G)}${this.tiles(R)}${G.prac ? '' : this.medalRow(g.id)}`;
    return `${head}${this.statsHTML(g.id)}${this.nextHTML(g.id)}${this.howHTML(g)}`;
  },
  actHTML(g, G){
    const arm = this.fresh() ? ' arming' : '';
    if (G.state === 'done') return G.prac ? `<button class="btn primary big${arm}" type="button" id="mnAgain">Practise again</button><button class="btn big" type="button" id="mnReal">Play for a record</button>`
      : `<button class="btn primary big${arm}" type="button" id="mnAgain">Play again</button>`;
    const ans = (k, word, key, pic) => `<button class="mnans ${k}" type="button" data-ans="${k}">${pic || ''}<span>${word}</span><kbd aria-hidden="true">${key}</kbd></button>`;
    const ic = d => `<svg class="mnyn" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
    if (g.id === 'colours') return ans('l', 'Light', '←') + ans('d', 'Dark', '→');
    if (g.id === 'follow') return ans('y', 'Yes', '←', ic('M5 12.5l4.5 4.5L19 7.5')) + ans('n', 'No', '→', ic('M6.5 6.5l11 11M17.5 6.5l-11 11'));
    return `<p class="mncap" id="mnCap">${G.state === 'armed' ? 'Tap the square' : ''}</p>`;
  },
  renderGame(){
    const g = this.game(S.mini); if (!S.mg || S.mg.id !== g.id) this.arm();
    const G = S.mg, R = this.rd(g.id), done = G.state === 'done';
    const pts = done ? (G.prac ? '<span class="mnwas">Not kept</span>' : G.top ? '<span class="mnnew">New best</span>' : `<span class="mnwas">Best <b class="tnum">${R.best || 0}</b></span>`)
      : `<span class="mnstreak tnum" id="mnRow" ${G.row >= 3 ? '' : 'hidden'}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.6 2.2c.5 3-1 4.6-2.6 6.3C8.3 10.3 6.5 12.2 6.5 15.3 6.5 19 9 21.8 12 21.8s5.5-2.5 5.5-6.1c0-2.7-1.4-4.4-2.4-5.6-.2 1.4-.8 2.5-1.9 3 .6-3.6-.2-7.1-.6-10.9z"/></svg><b>${G.row}</b></span><b class="mnscore tnum" id="mnScore" aria-label="Score">${G.score}</b>`;
    view.innerHTML = `<div class="sgrid hasup mngame g-${g.id}${G.prac ? ' prac' : ''}${this.infoOn && this.staged() ? ' info' : ''}" data-st="${G.state}" data-side="${G.flip ? 'b' : 'w'}">
      <div class="upbar">${upBtn('Mini games', 'id="mnUp"', esc(g.name))}${this.toolsHTML(G)}</div>
      <div class="bcol">
        <div class="mnhud">${this.sideHTML(G)}<div class="mnask${G.hid && !done ? ' dark' : ''}" id="mnAsk">${this.askHTML(G)}</div><div class="mnpts">${pts}</div></div>
        <div class="mnclock" id="mnClock" role="timer" aria-label="Seconds left" aria-valuenow="${Math.ceil(this.left() / 1000)}"><i></i></div>
        <div class="${this.boardCls(G)}" id="mnb">${this.boardOf(G)}</div>
        <div class="mnrail" aria-hidden="true"></div>
        <div class="mnact" id="mnAct">${this.actHTML(g, G)}</div>
        <div class="mnfoot" id="mnFoot">${this.footHTML(g, G)}</div>
        <p class="sr" id="mnSay" role="status" aria-live="polite">${done ? `${G.score} ${g.unit[G.score === 1 ? 0 : 1]}.` : ''}</p>
      </div>
      <button class="mninfoback" type="button" data-mninfox aria-label="Close" tabindex="-1"></button>
      <div class="ccol"><div class="mninfohd"><b>Stats and tips</b><button class="x" type="button" aria-label="Close" data-mninfox>×</button></div><div class="dpanel mnpanel">${this.panelHTML(g, G, R)}</div>${this.dockHTML()}</div></div>`;
    document.getElementById('mnUp').onclick = () => this.leave();
    document.getElementById('mnRe').onclick = e => this.restart(e.detail === 0);
    document.getElementById('mnSet').onclick = () => this.sheetOpen();
    view.querySelectorAll('[data-mnopt]').forEach(b => b.onclick = () => this.opt(b.dataset.mnopt));
    view.querySelectorAll('[data-mnprac]').forEach(b => b.onclick = () => this.setPrac(g.id, !this.prac(g.id)));
    view.querySelectorAll('[data-mnfp]').forEach(b => b.onclick = () => this.setPiece(b.dataset.mnfp));
    const real = document.getElementById('mnReal'); if (real) real.onclick = () => { if (this.fresh()) return; this.setPrac(g.id, false); this.again(); };
    view.querySelectorAll('.mnans').forEach(b => b.onclick = () => this.take(b.dataset.ans));
    const ag = document.getElementById('mnAgain'); if (ag) ag.onclick = () => this.again();
    view.querySelectorAll('[data-mninfo]').forEach(b => b.onclick = () => this.infoOpen());
    view.querySelectorAll('[data-mninfox]').forEach(b => b.onclick = () => this.infoClose());
    if (ag && this.fresh()) setTimeout(() => { const a = document.getElementById('mnAgain'); if (a) a.classList.remove('arming'); }, this.WAIT);
    const p = document.querySelector('#mnb .mnpc'); if (p) p.dataset.pid = G.pid;
    // Find the square: a tap on the board is the answer, read from where it lands (a mouse answers as its button goes
    // down, a finger as it lifts, so a finger that only scrolls the page answers nothing)
    const bd = document.getElementById('mnb'); let at = 0;
    const tap = e => { const X = S.mg; if (!X || X.id !== 'find' || X.state === 'done') return;
      const r = bd.getBoundingClientRect(), c = Math.floor((e.clientX - r.left) / r.width * 8), k = Math.floor((e.clientY - r.top) / r.height * 8); if (c < 0 || c > 7 || k < 0 || k > 7) return;
      e.preventDefault(); this.take((X.flip ? k : 7 - k) * 8 + (X.flip ? 7 - c : c)); };
    bd.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button === 0){ at = performance.now(); tap(e); } });
    bd.addEventListener('click', e => { if (performance.now() - at > 400) tap(e); });
    this.wireView();
    if (G.state === 'run'){ if (!this.T) this.T = setInterval(() => this.tick(), 50); this.tick(); }
  }
};
// the keys: ← or L for light, → or D for dark; ← or Y for yes, → or N for no; Enter or the space bar plays again once
// a run is over; R restarts. A press counts once (Mini.press): a key held down, and its repeats, answer nothing more,
// and they are kept from pressing a button that has the focus too (a held Enter clicks it again and again).
// R sits beside D on a keyboard, and a run is not to be lost to a finger that caught both: R restarts only when it is
// pressed by itself, no other key down within Mini.CHORD milliseconds before it or after it (so it waits that long).
document.addEventListener('keydown', e => {
  const fresh = Mini.press(e), now = performance.now(), code = e.code || e.key;
  if (code !== 'KeyR' && fresh){ Mini.other = now; clearTimeout(Mini.reT); }
  if (e.key === 'Escape' && Mini.sheetIsOpen()){ e.preventDefault(); Mini.sheetClose(); return; }
  if (e.key === 'Escape' && Mini.infoOn){ e.preventDefault(); Mini.infoClose(); return; }
  if (S.view === 'mini' && S.mini === 'learn'){ if (!(e.metaKey || e.ctrlKey || e.altKey || Nav.sheet())) Squares.key(e, fresh); return; }      // the trainer has its own keys
  if (S.view !== 'mini' || !S.mini || !S.mg || e.metaKey || e.ctrlKey || e.altKey || Nav.sheet()) return;
  const t = e.target, tag = t && t.tagName ? t.tagName : '';
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
  if (!fresh){ if ((e.key === 'Enter' || e.key === ' ' || /^Arrow(Left|Right)$/.test(e.key)) && !(t.closest && t.closest('.mnpanel'))) e.preventDefault(); return; }
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key, left = k === 'ArrowLeft', right = k === 'ArrowRight';
  if (k === 'r' && !e.shiftKey){ e.preventDefault(); clearTimeout(Mini.reT); if (now - (Mini.other || -1e9) >= Mini.CHORD) Mini.reT = setTimeout(() => { if (S.view === 'mini' && S.mini && !Nav.sheet()) Mini.restart(); }, Mini.CHORD); return; }
  if (S.mg.state === 'done'){ if ((e.key === 'Enter' || e.key === ' ') && !/^(BUTTON|A|SUMMARY)$/.test(tag)){ e.preventDefault(); Mini.again(); } return; }
  const c = S.mg.id === 'colours' ? (left || k === 'l' ? 'l' : right || k === 'd' ? 'd' : null) : S.mg.id === 'follow' ? (left || k === 'y' ? 'y' : right || k === 'n' ? 'n' : null) : null;
  if (c){ e.preventDefault(); Mini.take(c); }
}, true);
document.addEventListener('keyup', e => Mini.release(e), true);
// the stage is measured again whenever the screen changes (a phone turned, the browser's bars, the keyboard), and the
// plate's type whenever a font arrives
(() => { const again = () => { if (S.view === 'mini' && S.mini) Mini.fit(); };
  addEventListener('resize', again); addEventListener('orientationchange', again); if (window.visualViewport) visualViewport.addEventListener('resize', again);
  PHONE.addEventListener('change', () => { if (S.view === 'mini' && S.mini) render(); });
  const cap = () => { Mini.caps = {}; Mini.cap(); again(); };
  if (document.fonts){ if (document.fonts.ready) document.fonts.ready.then(cap); if (document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', cap); } })();
window.addEventListener('blur', () => { Mini.keys = {}; });
// the settings' sheet: a tap outside it or on its cross closes it; its rows are the dock's own controls
document.getElementById('mnSheet').addEventListener('click', e => {
  if (e.target.id === 'mnSheet' || e.target.closest('[data-mnx]')){ Mini.sheetClose(); return; }
  const v = e.target.closest('[data-mnview]'); if (v){ Mini.setView(v.dataset.mnview); return; }
  if (e.target.closest('[data-mnprac]')){ Mini.setPrac(S.mini, !Mini.prac(S.mini)); return; }
  const o = e.target.closest('[data-mnopt]'); if (o) Mini.opt(o.dataset.mnopt);
});
new MutationObserver(() => { if (Nav.on && !Nav.busy) setHash(); }).observe(document.getElementById('mnSheet'), {attributes: true, attributeFilter: ['hidden']});

