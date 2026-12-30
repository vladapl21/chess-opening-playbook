/* ---- Learn the board: the mini games' trainer (S.mini === 'learn'; the tab's page has its card over the games).
   The games ask for a square's name or its colour against a clock; this teaches them, with no clock, until all 64 are
   known by heart. It uses the games' stage (the side, the plate, the board, the answers under it) and their board.

   Steps (STEPS), in three parts. Where: the letters, the numbers, the middle four, each half, the board from Black's
   side. Colours: light on the right, counting the letter, the pieces at home, one step away, the middle sixteen. A
   step is a memory aid on the board with two or three lines beside it (`idea`), then a drill on that aid alone (`ask`),
   passed by so many right answers in a row (`need`). A right answer goes straight on; a miss stops (`miss`): the truth
   is on the board, the reason for that very square is beside it, and Next goes on. Nothing is timed.

   By heart: Every square (find it) and Every colour (say it), a round of ROUND squares at a time. Each square has a
   level for each, 0 to SOLID: a right answer is one more, a miss starts it again, and a round deals the squares known
   least first. All 64 at SOLID is the drill done; its map shows how far that is.

   Every square has a line on how to remember it (card): its file as a piece's home and its row as a place on the
   board, its colour counted from its letter and number, and what stands there or how far it is from the middle four.
   On the trainer's own page (no step open) a tap on a square shows them.

   What is kept, with the progress so it follows the player (Prog.d.mg.learn, merged in mgMerge): s the steps passed,
   nm and cl the squares' levels (where, colour), ok how many steps (the points: XP.mini each), at when. A step's
   drill left half-way is dropped, and so is a round. */
const Squares = (() => {
  const F = 'abcdefgh', HOME = 'rnbqkbnr', PW = {r: 'rook', n: 'knight', b: 'bishop', q: 'queen', k: 'king'}, NUM = ['', 'one', 'two', 'three'];
  const q = n => F.indexOf(n[0]) + (+n[1] - 1) * 8, nm = i => F[i & 7] + ((i >> 3) + 1), dark = i => ((i & 7) + (i >> 3)) % 2 === 0;
  const all = Array.from({length: 64}, (_, i) => i), file = k => all.filter(i => (i & 7) === k), rank = k => all.filter(i => (i >> 3) === k), eight = [0, 1, 2, 3, 4, 5, 6, 7];
  const MID4 = ['d4', 'e4', 'd5', 'e5'].map(q), MID16 = all.filter(i => (i & 7) >= 2 && (i & 7) <= 5 && (i >> 3) >= 2 && (i >> 3) <= 5);
  const DIAGD = all.filter(i => (i & 7) === (i >> 3)), DIAGL = all.filter(i => (i & 7) + (i >> 3) === 7), CORNERS = ['a1', 'h1', 'a8', 'h8'].map(q);
  // ---- how to remember a square: its file, its row, its colour, and what it is known for
  const FILEW = ['a is the left edge from White\'s side: a rook\'s file', 'b is the knight\'s file on the queen\'s side', 'c is the bishop\'s file on the queen\'s side', 'd is the queen\'s file',
    'e is the king\'s file', 'f is the bishop\'s file on the king\'s side', 'g is the knight\'s file on the king\'s side', 'h is the right edge from White\'s side: a rook\'s file'];
  const RANKW = ['1 is White\'s back row', '2 is where White\'s pawns start', '3 is the row in front of White\'s pawns', '4 is White\'s side of the middle',
    '5 is Black\'s side of the middle', '6 is the row in front of Black\'s pawns', '7 is where Black\'s pawns start', '8 is Black\'s back row'];
  const where = i => `${FILEW[i & 7]}. ${RANKW[i >> 3]}`;
  const count = i => { const f = (i & 7) + 1, r = (i >> 3) + 1, s = f + r; return `${F[f - 1]} is ${f}. ${f} and ${r} make ${s}: ${s % 2 ? 'odd, so light' : 'even, so dark'}`; };
  const quick = i => { const odd = (i & 7) % 2 === 0; return `${odd ? 'a, c, e and g' : 'b, d, f and h'} are dark on ${odd ? 'odd' : 'even'} rows`; };
  const land = i => {
    const f = i & 7, r = i >> 3, n = nm(i);
    if (r === 0 || r === 7){ const pc = HOME[f], side = pc === 'q' || pc === 'k' ? '' : f < 4 ? ' on the queen\'s side' : ' on the king\'s side';
      const more = n === 'h1' || n === 'a8' ? ': the light corner by the right hand' : n === 'a1' || n === 'h8' ? ': the dark corner by the left hand' : pc === 'q' ? ': a queen starts on her own colour' : '';
      return `${r ? 'Black' : 'White'}'s ${PW[pc]}${side} starts here${more}`; }
    if (n === 'f2' || n === 'f7') return `${n} is the square beside ${r === 1 ? 'White' : 'Black'}'s king that only the king guards`;
    if (r === 1 || r === 6) return `${r === 1 ? 'White' : 'Black'}'s ${F[f]}-pawn starts here`;
    if (MID4.includes(i)) return 'One of the middle four';
    if (['c3', 'f3', 'c6', 'f6'].includes(n)) return `Where ${r === 2 ? 'White' : 'Black'}'s knight usually comes out`;
    // every other square: counted from the nearest of the middle four
    const cf = f < 4 ? 3 : 4, cr = r < 4 ? 3 : 4, df = f - cf, dr = r - cr, parts = [];
    if (df) parts.push(`${NUM[Math.abs(df)]} ${df < 0 ? 'left' : 'right'}`);
    if (dr) parts.push(`${NUM[Math.abs(dr)]} ${dr < 0 ? 'down' : 'up'}`);
    return `From ${nm(cr * 8 + cf)}: ${parts.join(' and ')}, seen from White's side`;
  };
  // ---- a question. tap: a square of `ok` is tapped (`line`: a whole file or row is the answer); col: light or dark,
  // of `sq` (`from`: counted from a square whose colour shows)
  const rnd = () => Mini.rand();
  const from = (L, pool) => { const recent = L.seen.slice(-Math.min(3, pool.length - 1)), c = pool.filter(x => !recent.includes(x)), x = c[Math.floor(rnd() * c.length)]; L.seen.push(x); return x; };
  const qTap = i => ({t: 'tap', ask: [nm(i)], ok: new Set([i]), sq: i, say: `Tap ${nm(i)}.`, why: [where(i), land(i)]});
  const qCol = (i, home) => ({t: 'col', ask: [nm(i)], sq: i, say: `${nm(i)}: light or dark?`, why: [count(i), home ? land(i) : quick(i)]});
  const STEPS = [
    {id: 'files', part: 'Where', name: 'The letters', plate: 'a–h', need: 8,
      aid: ['The letters run a to h from White\'s left', 'Each one is a piece\'s home: rook, knight, bishop, queen, king, bishop, knight, rook', 'd is the queen\'s file and e the king\'s: the two in the middle'],
      pic: () => ({pieces: [...HOME].map((p, k) => ({pc: p, at: k, white: true})), marks: [...F].map((c, k) => [8 + k, 'lab', c])}),
      deal: L => { const k = from(L, eight); return {t: 'tap', ask: [F[k], 'file'], ok: new Set(file(k)), line: file(k), say: `Tap any square on the ${F[k]}-file.`, why: [FILEW[k]]}; }},
    {id: 'ranks', part: 'Where', name: 'The numbers', plate: '1–8', need: 8,
      aid: ['The numbers run 1 to 8, away from White', '1 and 2 are White\'s home rows, 7 and 8 Black\'s', '4 and 5 meet in the middle'],
      pic: () => ({marks: eight.map(k => [k * 8, 'lab', String(k + 1)]), tints: rank(3).concat(rank(4)).map(i => [i, 'g'])}),
      deal: L => { const k = from(L, eight); return {t: 'tap', ask: [String(k + 1), 'row'], ok: new Set(rank(k)), line: rank(k), say: `Tap any square on row ${k + 1}.`, why: [RANKW[k]]}; }},
    {id: 'centre', part: 'Where', name: 'The middle four', plate: 'e4', need: 6,
      aid: ['d4 and e4 on White\'s side, d5 and e5 on Black\'s', 'They are where the queen\'s file and the king\'s cross rows 4 and 5', 'Any other square can be counted from these'],
      pic: () => ({marks: MID4.map(i => [i, 'ok'])}),
      deal: L => qTap(from(L, MID4))},
    {id: 'white', part: 'Where', name: 'White\'s half', plate: '1–4', need: 10,
      aid: ['Find the letter first, then count up from White\'s edge', 'Row 3 is the one in front of the pawns. Row 4 is where the middle starts'],
      pic: () => ({tints: all.filter(i => i < 32).map(i => [i, 'g']), marks: ['a1', 'e1', 'h1', 'd4', 'e4'].map(n => [q(n), 'lab'])}),
      deal: L => qTap(from(L, all.filter(i => i < 32)))},
    {id: 'black', part: 'Where', name: 'Black\'s half', plate: '5–8', need: 10,
      aid: ['Count down from the far edge: 8, 7, 6, 5', 'Black\'s pawns start on 7. The row in front of them is 6'],
      pic: () => ({tints: all.filter(i => i >= 32).map(i => [i, 'g']), marks: ['a8', 'e8', 'h8', 'd5', 'e5'].map(n => [q(n), 'lab'])}),
      deal: L => qTap(from(L, all.filter(i => i >= 32)))},
    {id: 'turned', part: 'Where', name: 'From Black\'s side', plate: 'h–a', need: 10, flip: true,
      aid: ['As Black the board is turned: h is on your left and a on your right', 'Row 8 is nearest you and row 1 is the far edge', 'The king\'s file is still e: now the fourth from your left'],
      pic: () => ({coords: true, pieces: [{pc: 'k', at: q('e8'), white: false}], marks: CORNERS.map(i => [i, 'lab'])}),
      deal: L => qTap(from(L, all))},
    {id: 'corner', part: 'Colours', name: 'Light on the right', plate: 'h1', need: 8, blank: true, coords: true,
      aid: ['The corner by your right hand is light, from either side', 'So h1 and a8 are light, and a1 and h8 are dark', 'The long diagonal from a1 to h8 is dark all the way. From h1 to a8 it is light'],
      pic: () => ({marks: CORNERS.map(i => [i, 'lab']), dots: DIAGD.concat(DIAGL).filter(i => !CORNERS.includes(i))}),
      deal: L => { const i = from(L, DIAGD.concat(DIAGL)), d = DIAGD.includes(i);
        return Object.assign(qCol(i), {why: [`${nm(i)} is on the long diagonal from ${d ? 'a1 to h8: dark all the way' : 'h1 to a8: light all the way'}`, count(i)]}); }},
    {id: 'count', part: 'Colours', name: 'Count the letter', plate: '5+4', need: 10, blank: true, coords: true,
      aid: ['a is 1, b is 2, and so on to h, which is 8', 'Add the row\'s number. Even is dark, odd is light', 'e4: 5 and 4 make 9. Odd, so light', 'Quicker: a, c, e and g are dark on odd rows. b, d, f and h are dark on even rows'],
      pic: () => ({coords: true, marks: [...F].map((c, k) => [k, 'lab', String(k + 1)]).concat([[q('e4'), 'ok']])}),
      deal: L => qCol(from(L, all))},
    {id: 'home', part: 'Colours', name: 'The pieces at home', plate: 'd1', need: 8, blank: true, coords: true,
      aid: ['The queen starts on her own colour: White\'s on light d1, Black\'s on dark d8', 'So each king starts on the other colour: e1 is dark, e8 is light', 'Along a back row the colours take turns from the corner'],
      pic: () => ({pieces: [...HOME].map((p, k) => ({pc: p, at: k, white: true})).concat([...HOME].map((p, k) => ({pc: p, at: 56 + k, white: false})))}),
      deal: L => qCol(from(L, rank(0).concat(rank(7))), true)},
    {id: 'near', part: 'Colours', name: 'One step away', plate: 'e4', need: 8, blank: true,
      aid: ['A step sideways or straight ahead changes the colour', 'A step along a diagonal keeps it', 'A knight always lands on the other colour'],
      pic: () => ({marks: [[q('e4'), 'ok']].concat(['d3', 'f3', 'd5', 'f5'].map(n => [q(n), 'lab', '='])).concat(['e3', 'e5', 'd4', 'f4'].map(n => [q(n), 'lab', '≠']))}),      // (the same colour as e4, and the other one)
      deal: L => {
        const kinds = [['side', [[1, 0], [-1, 0], [0, 1], [0, -1]]], ['diag', [[1, 1], [1, -1], [-1, 1], [-1, -1]]], ['knight', [[1, 2], [2, 1], [2, -1], [1, -2], [-1, -2], [-2, -1], [-2, 1], [-1, 2]]]];
        for (;;){
          const a = Math.floor(rnd() * 64), [k, ds] = kinds[Math.floor(rnd() * 3)], [df, dr] = ds[Math.floor(rnd() * ds.length)], f = (a & 7) + df, r = (a >> 3) + dr;
          const t = r * 8 + f; if (f < 0 || f > 7 || r < 0 || r > 7 || a === L.seen[L.seen.length - 1] || t === L.tg) continue;      // (never from the same square twice running, nor to it)
          L.seen.push(a); L.tg = t;
          return {t: 'col', ask: [nm(a), nm(t)], from: a, sq: t, say: `${nm(a)} is ${dark(a) ? 'dark' : 'light'}. ${nm(t)}: light or dark?`,
            why: [k === 'diag' ? `${nm(a)} to ${nm(t)} is a step along a diagonal: the colour stays` : k === 'side' ? `${nm(a)} to ${nm(t)} is one step ${df ? 'sideways' : 'straight on'}: the colour changes` : `${nm(a)} to ${nm(t)} is a knight's move: the colour changes`, count(t)]};
        }
      }},
    {id: 'middle', part: 'Colours', name: 'The middle sixteen', plate: 'd5', need: 10, blank: true, coords: true,
      aid: ['e4 and d5 are light. d4 and e5 are dark', 'From them the colours take turns, a step at a time'],
      pic: () => ({tints: MID16.map(i => [i, 'g']), marks: MID4.map(i => [i, 'lab'])}),
      deal: L => qCol(from(L, MID16))},
    {id: 'names', part: 'By heart', heart: 'nm', name: 'Every square', plate: '64',
      aid: ['All 64 squares, the ones you know least first', 'Three right in a row makes a square solid', 'A miss starts that square again']},
    {id: 'colours', part: 'By heart', heart: 'cl', name: 'Every colour', plate: '64', blank: true,
      aid: ['All 64 colours, the ones you know least first', 'Three right in a row makes a square solid', 'A miss starts that square again']}
  ];
  const ARROW = '<svg class="mnto" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>';
  return {
    STEPS, TEACH: STEPS.filter(s => !s.heart).map(s => s.id), ROUND: 16, SOLID: 3, WAIT: 340, T: 0,
    look: {sq: null, flip: false},      // the trainer's own page: the square whose card shows, and the side
    where, count, quick, land,
    step(id){ return STEPS.find(s => s.id === id) || null; },
    // ---- what is kept
    rec(){ return (Prog.d.mg || {}).learn || {}; },
    recW(){ const m = Prog.d.mg || (Prog.d.mg = {}); const R = m.learn || (m.learn = {s: {}, nm: [], cl: [], ok: 0, at: 0}); if (!R.s) R.s = {}; return R; },
    passed(id){ return !!(this.rec().s || {})[id]; },
    lv(kind){ const a = this.rec()[kind] || []; return all.map(i => Math.max(0, Math.min(this.SOLID, a[i] || 0))); },
    solid(kind){ return this.lv(kind).filter(v => v >= this.SOLID).length; },
    upNext(){ return STEPS.find(s => !this.passed(s.id)) || null; },
    after(id){ const k = STEPS.findIndex(s => s.id === id); return STEPS[k + 1] || null; },
    busy(){ const L = S.ml; return !!L && (L.ph === 'ask' || L.ph === 'miss'); },
    halt(){ clearTimeout(this.T); this.T = 0; },
    // ---- getting about: the trainer's page, a step (a place of its own under it), and back
    begin(id, quiet){
      if (!this.step(id)) return; this.halt();
      S.ml = {step: id, ph: 'idea', row: 0, n: 0, k: 0, wrong: 0, seen: [], round: [], missed: [], tape: [], q: null, last: null, shown: false, lock: 0, asked: 0, flip: !!this.step(id).flip};
      if (!quiet){ render(); setHash(); }
    },
    home(){ this.halt(); S.ml = null; render(); setHash(); },
    // ---- a drill
    start(){
      const L = S.ml; if (!L || (L.ph !== 'idea' && L.ph !== 'done')) return;
      const st = this.step(L.step), v = Mini.view();
      Object.assign(L, {ph: 'ask', row: 0, n: 0, k: 0, wrong: 0, seen: [], round: [], missed: [], tape: [], last: null, shown: false, over: false, flip: !!st.flip});
      if (st.heart){ L.lv = this.lv(st.heart); L.was = this.solid(st.heart);
        if (st.id === 'names') L.flip = v === 'b' || (v === 'x' && !(this.hf = !this.hf)); }      // (Both: a round from each side in turn, White's first)
      this.deal(L); if (typeof Coach !== 'undefined') Coach.hush(); render();
    },
    // a round of a drill by heart: each square once at most, and always one of those known least among the squares the
    // round has not had (so what is not solid yet comes first, and the solid ones fill the round up as a review)
    heart(L){
      const left = all.filter(i => !L.round.includes(i)), low = Math.min(...left.map(i => L.lv[i])), pool = left.filter(i => L.lv[i] === low), i = pool[Math.floor(rnd() * pool.length)];
      return this.step(L.step).heart === 'nm' ? qTap(i) : Object.assign(qCol(i), {why: [count(i), land(i)]});
    },
    deal(L){ const st = this.step(L.step); L.q = st.heart ? this.heart(L) : st.deal(L); L.shown = false; L.asked = performance.now(); },
    // an answer from a hand: as in the games, a question takes none in its first moments
    take(x){ const L = S.ml; if (!L || L.ph !== 'ask' || L.shown || performance.now() - L.asked < Mini.GAP) return false; this.answer(x); return true; },
    // an answer: a square's number, or 'l' or 'd'
    answer(x){
      // (shown: the question up has been answered and the next is not dealt yet. Its lock and the timer that deals run
      // out together, and an answer that landed between the two would count for the old question a second time)
      const L = S.ml, now = performance.now(); if (!L || L.ph !== 'ask' || L.shown || now < L.lock) return;
      const Q = L.q, st = this.step(L.step); if (Q.t === 'tap' ? typeof x !== 'number' : x !== 'l' && x !== 'd') return;
      const ok = Q.t === 'tap' ? Q.ok.has(x) : (x === 'd') === dark(Q.sq);
      L.n++; L.k++; L.last = {ok, x, q: Q}; L.shown = true; L.tape.push(ok ? 'ok' : 'bad');
      if (st.heart){ L.lv[Q.sq] = ok ? Math.min(this.SOLID, L.lv[Q.sq] + 1) : 0; L.round.push(Q.sq); }
      if (ok){ L.row++; Sound.play('move'); } else { L.row = 0; L.wrong++; if (Q.sq != null) L.missed.push(Q.sq); Sound.play('wrong'); }
      const over = st.heart ? L.k >= this.ROUND : L.row >= st.need;
      if (!ok){ L.ph = 'miss'; L.over = over; render(); return; }      // a miss waits: its reason is there to be read
      this.paint(L); L.lock = now + this.WAIT;
      this.T = setTimeout(() => { if (S.ml !== L || L.ph !== 'ask') return; if (over) this.finish(L); else { this.deal(L); this.paint(L); } }, this.WAIT);
    },
    onward(){ const L = S.ml; if (!L || L.ph !== 'miss') return; if (L.over) return this.finish(L); L.ph = 'ask'; this.deal(L); render(); },
    finish(L){
      const st = this.step(L.step), R = this.recW(), had = !!R.s[st.id]; this.halt(); L.ph = 'done';
      if (st.heart){ R[st.heart] = L.lv.slice(); L.now = L.lv.filter(v => v >= this.SOLID).length; L.all = L.now === 64; if (L.all) R.s[st.id] = 1; }
      else R.s[st.id] = 1;
      L.won = !had && !!R.s[st.id]; R.ok = Object.keys(R.s).length; R.at = Date.now();
      Sound.play(L.won ? 'win' : 'done'); Prog.save(); render();
      if (L.won && typeof burst === 'function') burst(document.getElementById('mnAsk'), 18);
    },
    // ---- drawing
    frac(L){ if (!L) return STEPS.filter(s => this.passed(s.id)).length / STEPS.length; const st = this.step(L.step);
      return L.ph === 'idea' ? 0 : L.ph === 'done' ? 1 : st.heart ? L.k / this.ROUND : Math.min(1, L.row / st.need); },
    boardCls(L){ const st = L ? this.step(L.step) : null, play = L && (L.ph === 'ask' || L.ph === 'miss');
      return 'board mnboard' + (play && st.blank ? ' blank' : '') + (!L || (L.ph === 'ask' && L.q.t === 'tap') ? ' tap' : '') + (play && SET.mf ? ' fl' : ''); },
    // what the board shows: the trainer's page (letters and numbers, the square picked), a step's picture, a question
    // with what the last answer left on it, or a round's end
    boardOpts(L){
      if (!L) return {flip: this.look.flip, coords: true, marks: this.look.sq == null ? [] : [[this.look.sq, 'ok']], label: 'The board. Tap a square to see how to remember it'};
      const st = this.step(L.step), o = {flip: L.flip, label: 'The board'};
      if (L.ph === 'idea' || (L.ph === 'done' && !st.heart)) return Object.assign(o, st.pic ? st.pic() : {});
      if (L.ph === 'done') return Object.assign(o, {marks: [...new Set(L.missed)].map(i => [i, 'bad'])});      // a round's end: the squares it missed (how well each is known is the map beside it)
      const Q = L.q, la = L.last, marks = [], on = [], tints = [];
      o.coords = !!st.coords; o.blank = !!st.blank;
      if (L.shown && la){                                   // the answer just given
        const A = la.q;
        if (A.t === 'col'){ on.push(A.sq); if (A.from != null){ on.push(A.from); marks.push([A.from, 'no']); } marks.push([A.sq, la.ok ? 'ok' : 'bad']); }
        else if (A.line){ A.line.forEach(i => tints.push([i, 'g'])); marks.push([la.x, la.ok ? 'ok' : 'bad']); }
        else if (la.ok) marks.push([A.sq, 'ok']); else marks.push([la.x, 'bad'], [A.sq, 'want']);
      } else {
        if (la && la.ok && !la.q.line && la.q.from == null && Q.from == null){ marks.push([la.q.sq, 'ok']); if (la.q.t === 'col') on.push(la.q.sq); }      // the last square answered stays, as in the games
        if (Q.from != null){ on.push(Q.from); marks.push([Q.from, 'no'], [Q.sq, 'ask', '?']); }
      }
      return Object.assign(o, {marks, on, tints});
    },
    plateHTML(L){
      if (!L) return `<b>${this.look.sq == null ? '?' : nm(this.look.sq)}</b>`;
      const st = this.step(L.step);
      if (L.ph === 'idea') return `<b>${st.plate}</b>`;
      if (L.ph === 'done') return st.heart ? `<b class="tnum">${L.now}</b><span>of 64</span>` : '<b>✓</b>';
      const a = L.q.ask;
      return L.q.from != null ? `<b class="lrnfrom">${a[0]}</b>${ARROW}<b class="pop">${a[1]}</b>` : `<b class="pop">${a[0]}</b>${a[1] ? `<span>${a[1]}</span>` : ''}`;
    },
    ptsHTML(L){
      if (!L) return `<button class="btn lrnflip" type="button" id="lrnFlip" aria-label="Flip the board" data-key="F">${ICO.flip}</button>`;
      const st = this.step(L.step), k = STEPS.indexOf(st) + 1;
      if (L.ph === 'idea') return `<span class="mnwas"><b class="tnum">${k}</b> of ${STEPS.length}</span>`;
      if (L.ph === 'done') return st.heart ? (L.all ? '<span class="mnnew">By heart</span>' : `<span class="mnwas">${L.now === L.was ? 'Round over' : `${L.now > L.was ? '+' : '−'}${Math.abs(L.now - L.was)} solid`}</span>`) : '<span class="mnnew">Passed</span>';
      return `<b class="mnscore tnum" id="mnScore" aria-label="${st.heart ? 'Asked' : 'Right in a row'}">${st.heart ? L.k : L.row}</b><span class="lrnof">of ${st.heart ? this.ROUND : st.need}</span>`;
    },
    actHTML(L){
      const big = (id, word) => `<button class="btn primary big" type="button" id="${id}">${word}</button>`;
      if (!L){ const nx = this.upNext(); return big('lrnGo', nx ? `${Object.keys(this.rec().s || {}).length ? 'Carry on' : 'Start'}: ${esc(nx.name)}` : 'Another round: Every square'); }
      const st = this.step(L.step);
      if (L.ph === 'idea') return big('lrnStart', st.heart ? 'Start a round' : 'Start the drill');
      if (L.ph === 'miss') return `<p class="lrnshort">${esc(L.last.q.why[0])}</p>${big('lrnNext', 'Next')}`;      // (the reason in one line beside Next: a short phone's only, where the box with it is under the screen)
      if (L.ph === 'done'){ const nx = this.after(st.id);
        return st.heart ? big('lrnStart', 'Another round') + (L.all && nx ? `<button class="btn big" type="button" id="lrnOn" data-lrn="${nx.id}">Next: ${esc(nx.name)}</button>` : '')
          : nx ? `<button class="btn primary big" type="button" id="lrnOn" data-lrn="${nx.id}">Next: ${esc(nx.name)}</button>` : big('lrnHome', 'Back to the steps'); }
      if (L.q.t === 'col') return '<button class="mnans l" type="button" data-ans="l"><span>Light</span><kbd aria-hidden="true">←</kbd></button><button class="mnans d" type="button" data-ans="d"><span>Dark</span><kbd aria-hidden="true">→</kbd></button>';
      return `<p class="mncap" id="mnCap">${L.q.line ? esc(L.q.say.replace(/\.$/, '')) : 'Tap the square'}</p>`;
    },
    // a square's card: its colour, and how to remember it
    sqCard(i){ return `<div class="lrncard"><p class="lrnhd">${Mini.sqChip(i)}<b>${dark(i) ? 'A dark square' : 'A light square'}</b></p>${bullets([where(i), count(i), land(i)])}</div>`; },
    // a drill's map: the board in small, a square the fuller the better it is known
    mapHTML(kind, lv, word){
      lv = lv || this.lv(kind); const n = lv.filter(v => v >= this.SOLID).length;
      return `<div class="lrnmap"><svg viewBox="0 0 80 80" role="img" aria-label="${word}: ${n} of 64 squares solid">${all.map(i => `<rect class="v${lv[i]}" x="${(i & 7) * 10 + .5}" y="${(7 - (i >> 3)) * 10 + .5}" width="9" height="9" rx="1.6"/>`).join('')}</svg>
        <p><b>${word}</b><span><b class="tnum">${n}</b> of 64 solid</span></p></div>`;
    },
    pathHTML(cur){
      let s = '', part = '';
      STEPS.forEach((st, k) => {
        if (st.part !== part){ part = st.part; s += `<p class="lrnpart">${part}</p>`; }
        const done = this.passed(st.id), sub = st.heart ? `${this.solid(st.heart)} of 64` : done ? 'Passed' : `${st.need} in a row`;
        s += `<button class="lrnstep${done ? ' done' : ''}${st.id === cur ? ' cur' : ''}" type="button" data-lrn="${st.id}"${st.id === cur ? ' aria-current="step"' : ''}><i class="lrnn tnum" aria-hidden="true">${done ? '✓' : k + 1}</i><b>${esc(st.name)}</b><span>${sub}</span></button>`;
      });
      return `<div class="lrnpath">${s}</div>`;
    },
    panelHTML(L){
      if (!L) return `<p class="kicker">Training</p><h3>Learn the board</h3>${this.look.sq == null ? '<p class="lrnhint">Tap a square to see how to remember it.</p>' : this.sqCard(this.look.sq)}
        ${this.pathHTML()}<div class="lrnmaps">${this.mapHTML('nm', null, 'Where')}${this.mapHTML('cl', null, 'Colour')}</div>`;
      const st = this.step(L.step), k = STEPS.indexOf(st) + 1, head = `<p class="kicker">Step ${k} of ${STEPS.length} · ${st.part}</p>`, word = st.heart === 'nm' ? 'Where' : 'Colour';
      const tape = `<div class="mntape" id="mnTape" aria-hidden="true">${L.tape.map(c => `<i class="${c}"></i>`).join('')}</div>`;
      if (L.ph === 'idea') return `${head}<h3>${esc(st.name)}</h3>${bullets(st.aid)}${st.heart ? this.mapHTML(st.heart, null, word) : ''}<p class="lrnneed">${st.heart ? `A round is ${this.ROUND} squares` : `${st.need} right in a row passes it`}</p>${this.pathHTML(st.id)}`;
      if (L.ph === 'done'){
        const lost = [...new Set(L.missed)], miss = lost.length ? `<p class="mnweak"><span>Missed</span>${lost.map(i => Mini.sqChip(i)).join('')}</p>` : '';
        return st.heart ? `${head}<div class="donebox ${L.won ? '' : 'plain'}"><h4>${L.all ? 'All 64 by heart' : 'Round over'}</h4><span class="mntiles">${Mini.tile(L.k - L.wrong, 'Right')}${Mini.tile(L.wrong, 'Missed')}${Mini.tile(L.now, 'Solid of 64')}</span>${tape}${miss}</div>${this.mapHTML(st.heart, L.lv, word)}`
          : `${head}<div class="donebox"><h4>Step passed</h4><span class="mntiles">${Mini.tile(L.n, 'Asked')}${Mini.tile(L.wrong, 'Missed')}</span>${tape}</div><h3>${esc(st.name)}</h3>${bullets(st.aid)}${this.pathHTML(st.id)}`;
      }
      const la = L.last, A = la && la.q;
      const why = L.ph !== 'miss' ? '' : `<div class="lrnwhy" id="lrnWhy"><p class="lrnwh">${A.t === 'col' ? `${nm(A.sq)} is ${dark(A.sq) ? 'dark' : 'light'}` : A.line ? `You tapped ${nm(la.x)}` : `You tapped ${nm(la.x)}. ${nm(A.sq)} is ringed`}</p>${bullets(A.why)}</div>`;
      return `${head}<h3>${esc(st.name)}</h3>${why}${tape}${st.heart ? this.mapHTML(st.heart, L.lv, word) : bullets(st.aid)}`;
    },
    sayText(L){
      if (!L) return ''; const la = L.last;
      if (L.ph === 'miss') return la.q.t === 'col' ? `${nm(la.q.sq)} is ${dark(la.q.sq) ? 'dark' : 'light'}.` : `You tapped ${nm(la.x)}.`;
      return L.ph === 'ask' ? L.q.say : L.ph === 'done' ? (this.step(L.step).heart ? `Round over. ${L.now} of 64 solid.` : 'Step passed.') : '';
    },
    // Colour flash, where it is on: the square answered fills green or red (a miss keeps its colours until Next)
    flash(L){
      const host = document.querySelector('#mnb .mnfl'), la = L && L.last; if (!host || !SET.mf || !la || !L.shown) return;
      const A = la.q, hold = la.ok ? Mini.SOLID : 6e5, f = (i, c) => Mini.fill(host, i, c, L.flip, hold, nm(i));
      if (A.t === 'col') f(A.sq, la.ok ? 'g' : 'r'); else if (A.line) f(la.x, la.ok ? 'g' : 'r'); else if (la.ok) f(A.sq, 'g'); else { f(la.x, 'r'); f(A.sq, 'g'); }
    },
    // a right answer, and the question after it: the stage alone is drawn again, not the page
    paint(L){
      const b = document.getElementById('mnb'), a = document.getElementById('mnAsk'), pts = document.querySelector('#view .mnpts'), c = document.querySelector('#mnClock i'); if (!b || !a || !pts) return render();
      b.className = this.boardCls(L); b.innerHTML = Mini.board(this.boardOpts(L)); this.flash(L);
      if (!L.shown){ a.innerHTML = this.plateHTML(L); Mini.cap(); const cap = document.getElementById('mnCap'); if (cap && L.q.line) cap.textContent = L.q.say.replace(/\.$/, ''); }
      pts.innerHTML = this.ptsHTML(L); if (L.shown && !reduced){ const sc = document.getElementById('mnScore'); if (sc) sc.classList.add('bump'); }
      if (c) c.style.transform = `scaleX(${this.frac(L).toFixed(4)})`;
      const tape = document.getElementById('mnTape'); if (tape && L.shown) tape.insertAdjacentHTML('beforeend', `<i class="${L.tape[L.tape.length - 1]}"></i>`);
      const say = document.getElementById('mnSay'); if (say) say.textContent = L.shown ? '' : this.sayText(L);
    },
    render(){
      const L = S.ml || null, st = L ? this.step(L.step) : null, flip = L ? !!L.flip : !!this.look.flip, ph = L ? (L.ph === 'done' ? 'over' : L.ph) : 'look';
      const two = !!L && L.ph === 'ask' && L.q.t === 'col' || (!!L && L.ph === 'done' && !!st.heart && L.all && !!this.after(st.id));
      view.innerHTML = `<div class="sgrid hasup mngame g-learn" data-st="${ph}" data-side="${flip ? 'b' : 'w'}">
        <div class="upbar">${L ? upBtn('Learn the board', 'id="mnUp"', esc(st.name)) : upBtn('Mini games', 'id="mnUp"', 'Learn the board')}</div>
        <div class="bcol">
          <div class="mnhud">${Mini.sideHTML({flip})}<div class="mnask" id="mnAsk">${this.plateHTML(L)}</div><div class="mnpts">${this.ptsHTML(L)}</div></div>
          <div class="mnclock" id="mnClock" role="progressbar" aria-label="${L ? 'This step' : 'Steps passed'}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(this.frac(L) * 100)}"><i style="transform:scaleX(${this.frac(L).toFixed(4)})"></i></div>
          <div class="${this.boardCls(L)}" id="mnb">${Mini.board(this.boardOpts(L))}</div>
          <div class="mnrail" aria-hidden="true"></div>
          <div class="mnact${two ? ' two' : ''}" id="mnAct">${this.actHTML(L)}</div>
          <p class="sr" id="mnSay" role="status" aria-live="polite">${esc(this.sayText(L))}</p>
        </div>
        <div class="ccol"><div class="dpanel mnpanel lrnpanel">${this.panelHTML(L)}</div></div></div>`;
      const on = (id, fn) => { const e = document.getElementById(id); if (e) e.onclick = fn; };
      on('mnUp', () => L ? this.home() : Mini.leave());
      on('lrnGo', () => { const nx = this.upNext(); this.begin(nx ? nx.id : 'names'); });
      on('lrnStart', () => this.start()); on('lrnNext', () => this.onward()); on('lrnHome', () => this.home());
      on('lrnFlip', () => { this.look.flip = !this.look.flip; render(); });
      view.querySelectorAll('[data-lrn]').forEach(b => b.onclick = () => this.begin(b.dataset.lrn));
      view.querySelectorAll('.mnans').forEach(b => b.onclick = () => this.take(b.dataset.ans));
      this.flash(L);
      // a tap on the board: an answer, or on the trainer's own page the square whose card to show (a mouse as its
      // button goes down, a finger as it lifts, as in Find the square)
      const bd = document.getElementById('mnb'); let at = 0;
      const tap = e => {
        const X = S.ml, r = bd.getBoundingClientRect(), c = Math.floor((e.clientX - r.left) / r.width * 8), k = Math.floor((e.clientY - r.top) / r.height * 8); if (c < 0 || c > 7 || k < 0 || k > 7) return;
        const fl = X ? !!X.flip : !!this.look.flip, i = (fl ? k : 7 - k) * 8 + (fl ? 7 - c : c);
        if (!X){ e.preventDefault(); this.look.sq = i; render(); return; }
        if (X.ph === 'ask' && X.q.t === 'tap'){ e.preventDefault(); this.take(i); }
      };
      bd.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button === 0){ at = performance.now(); tap(e); } });
      bd.addEventListener('click', e => { if (performance.now() - at > 400) tap(e); });
    },
    // the keys: Enter or the space bar presses the button that leads on; ← or L and → or D answer light and dark; F
    // flips the board on the trainer's own page. A key held down is one press (Mini.press)
    key(e, fresh){
      const L = S.ml, t = e.target, tag = t && t.tagName ? t.tagName : ''; if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
      const k = e.key.length === 1 ? e.key.toLowerCase() : e.key, enter = k === 'Enter' || k === ' ', arrow = k === 'ArrowLeft' || k === 'ArrowRight';
      if (!fresh){ if ((enter || arrow) && !(t.closest && t.closest('.mnpanel'))) e.preventDefault(); return; }
      if (enter){ if (/^(BUTTON|A|SUMMARY)$/.test(tag)) return; const b = document.querySelector('#mnAct .btn.primary'); if (b){ e.preventDefault(); b.click(); } return; }
      if (!L && k === 'f' && !e.shiftKey){ e.preventDefault(); this.look.flip = !this.look.flip; render(); return; }
      if (L && L.ph === 'ask' && L.q.t === 'col'){ const c = k === 'ArrowLeft' || k === 'l' ? 'l' : k === 'ArrowRight' || k === 'd' ? 'd' : null; if (c){ e.preventDefault(); this.take(c); } }
    },
    // ---- the trainer's card on the tab's page, over the games
    cardHTML(){
      const any = Object.keys(this.rec().s || {}).length || this.lv('nm').some(Boolean) || this.lv('cl').some(Boolean), done = this.TEACH.filter(id => this.passed(id)).length;
      const m = (word, n, of) => `<span class="lrnm"><i>${word}</i><span class="lrnbar" aria-hidden="true"><i style="width:${Math.round(n / of * 100)}%"></i></span><b class="tnum">${n} of ${of}</b></span>`;
      return `<button class="mncard mnlearn" type="button" data-mini="learn"><span class="mnpic board mnboard" aria-hidden="true">${Mini.board({coords: true, tints: MID16.map(i => [i, 'g']), marks: [[q('e4'), 'ok'], [q('d5'), 'lab'], [q('b7'), 'lab'], [q('g2'), 'lab']]})}</span>
        <span class="mntx"><span class="mnlv">Training</span><b class="mnname">Learn the board</b><span class="mnline">Every square and its colour, a step at a time, until all 64 are by heart.</span></span>
        <span class="lrnmeters">${m('Steps', done, this.TEACH.length)}${m('Where', this.solid('nm'), 64)}${m('Colours', this.solid('cl'), 64)}</span><span class="btn primary mngo">${any ? 'Carry on' : 'Start'}</span></button>`;
    }
  };
})();
