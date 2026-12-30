/* The Analysis tab (inlined at __LAB_JS__, after the board's trainer): a free board over your book.

   It is the explore board (S.ex, with `tab` set: its moves, its steps, its keys, the opening's name over the panel, the
   engine's card) opened at move one with no way back, and one card more beside it, the book's: what your book plays in
   the position on the board, or, when it is the other side's turn, what they play there, likeliest first, each with the
   name of the variation it starts and how many of your lines go on from it; the named variations your book holds further
   on from here; the moves that start a named opening your book has no line for; and the lines that run on from here,
   the longest first. Any move can be made for either side: one the book has goes on in the book, any other leaves it
   (the card says where, and takes the board back).

   Whose book it reads is whose side the board is seen from: Flip the board turns it and loads the other book. There is
   no White | Black switch. The engine is a switch of its own here (off to start with: the card is about the book).

   Nothing is kept: the tab remembers its position for the visit (Lab.keep), and the board another page opens with the
   engine is still that page's own. */
const Lab = {
  keep: null, eng: false, open_: {},
  fresh(){ return {start: START_FEN, base: 0, moves: [], i: 0, flip: SIDE === 'b', side: SIDE, back: null, tab: true, title: '', plan: null, rel: false, answer: false, sel: null, busy: false, auto: null, anim: null}; },
  on(){ return S.view === 'explore' && !!S.ex && !!S.ex.tab; },
  // the tab: the board as it was left this visit, else move one
  open(quiet){
    stopPlay(); exStopAuto();
    if (!(S.ex && S.ex.tab)) S.ex = this.keep || this.fresh();
    const X = this.keep = S.ex; X.tab = true; X.back = null; X.side = X.flip ? 'b' : 'w';
    if (!BOOKS[X.side]){ X.side = SIDE; X.flip = SIDE === 'b'; }
    if (X.side !== SIDE) useSide(X.side);
    S.view = 'explore'; S.studyFrom = 'learn'; exSave();
    if (!quiet){ render(); pageTo(0); setHash(); }
  },
  flip(){ const X = S.ex; exStopAuto(); X.flip = !X.flip; const s = X.flip ? 'b' : 'w'; if (BOOKS[s]){ X.side = s; if (s !== SIDE) useSide(s); S.view = 'explore'; } X.sel = null; exSave(); render(); },
  // ---- the book at the position on the board
  // the nodes in play that reach a position (the board and whose move it is), the ones the book goes on from first
  nodes(ch){ const f = ch.fen().split(' '), xs = (bookPos().get(f[0] + ' ' + f[1]) || []).slice(); return xs.sort((a, b) => (bookKids(b).length ? 1 : 0) - (bookKids(a).length ? 1 : 0)); },
  // the book's moves from there, one of each (two orders of moves can reach the position and play the same move on)
  kids(xs){ const seen = new Map(); for (const x of xs) for (const c of bookKids(x)){ const o = seen.get(N[c].u); if (!o) seen.set(N[c].u, {c, all: [c]}); else o.all.push(c); } return [...seen.values()]; },
  ids(k){ const s = new Set(); for (const c of k.all) for (const id of (linesByNode.get(c) || [])) s.add(id); return [...s]; },
  // where the moves on the board left the book: the last position the book has, and the move it plays or meets there
  left(X){
    const ch = new Chess(X.start); let at = 0;
    for (let k = 0; k < X.i; k++){ if (!ch.move(uciObj(X.moves[k]))) break; if (this.nodes(ch).length) at = k + 1; }
    return at;
  },
  // the named variations the book holds from here on: every move below the position that starts a name, the nearest of
  // each name, with the moves that reach it and how often a game gets there (the other side's odds along the way)
  named(xs){
    const out = new Map(), seen = new Set(), q = xs.map(x => ({x, path: [], r: 1, d: 0}));
    while (q.length){ const {x, path, r, d} = q.shift(); if (d >= 16) continue;
      for (const c of bookKids(x)){ if (seen.has(c)) continue; seen.add(c);
        const p = path.concat(N[c].u), rr = isMine(N[c]) ? r : r * (N[c].q || 0.02), nm = nameStart(c);
        if (nm && d){ const full = Openings.ofNode(c); if (full && !out.has(full)) out.set(full, {name: full, tail: nm, path: p, r: rr, d: d + 1, c}); }      // (a move from this very position has its name on its own row above)
        q.push({x: c, path: p, r: rr, d: d + 1}); } }
    return [...out.values()].sort((a, b) => b.r - a.r || a.d - b.d);      // (the likeliest first)
  },
  // a legal move here that starts a named opening and has no line in the book
  strangers(ch, ucis, have){
    // (the name before is read once and each move is made and taken back on the one board: it was two replays of the
    // whole game for every legal move, which a phone felt at every step)
    const out = [], base = Openings.ofMoves(ucis);
    for (const m of ch.moves({verbose: true})){ const u = m.from + m.to + (m.promotion || ''); if (have.has(u)) continue;
      ch.move(m); const nm = Openings.here(ch); ch.undo(); if (nm && nm !== base) out.push({u, name: nm, label: moveWords(ch, m)}); }
    return out;
  },
  rowHTML(k, mine){
    const c = k.c, ids = this.ids(k), on = ids.filter(id => DRILLSET.has(id)), t = Train.tally(on.length ? on : ids), mk = typeof markOf === 'function' ? markOf(c) : null;
    return `<button class="labrow ${mine ? 'me' : ''}" type="button" data-labu="${N[c].u}">${pieceIcon(N[c].pc || 'p', N[c].w === 1)}<span class="labl">${namedLabel(c, 'lbl')}${mk && typeof markChipIn === 'function' ? markChipIn(mk) : ''}</span>
      ${mine ? '' : `<span class="labq tnum">${N[c].q ? pctTxt(N[c].q) : ''}</span>`}<span class="labn tnum">${ids.length} ${ids.length === 1 ? 'line' : 'lines'}</span>${Train.meterHTML(t)}<i class="trnchev" aria-hidden="true">›</i></button>`;
  },
  cardHTML(X, ch){
    this.keep = X;
    const xs = this.nodes(ch), ucis = X.moves.slice(0, X.i), turnW = ch.turn() === 'w', myTurn = turnW === (ME === 1), who = ME === 1 ? 'White' : 'Black', they = ME === 1 ? 'Black' : 'White';
    const head = `<div class="labhd"><span class="labside">${pieceIcon('k', ME === 1)}<b>Your book as ${who}</b></span><button class="eswitch" type="button" id="labEng" aria-pressed="${this.eng}"><i aria-hidden="true"></i>Engine</button></div>`;
    if (!xs.length){
      const at = this.left(X), n = X.i - at;
      return `<div class="pcard labcard off">${head}<p class="labout"><b>Not in your book.</b> ${at ? `It left your book ${n === 1 ? 'with the last move' : n + ' moves ago'}.` : 'No line of yours starts this way.'}</p>
        <div class="lesson-actions"><button class="btn primary" type="button" id="labBack">Back to your book</button>${this.eng ? '' : '<button class="btn" type="button" id="labEngOn">See what the engine plays</button>'}</div></div>`;
    }
    const ks = this.kids(xs), mine = ks.filter(k => isMine(N[k.c])), theirs = ks.filter(k => !isMine(N[k.c])).sort((a, b) => (N[b.c].q || 0) - (N[a.c].q || 0));
    // (a list shows its first few, the next forty behind a fold: at move one the whole book is below the position)
    const CAP = 46, fold = (key, rows, shown, word) => rows.length <= shown ? rows.join('') : rows.slice(0, shown).join('') + `<details class="labmore" data-labfold="${key}" ${this.open_[key] ? 'open' : ''}><summary>${Math.min(rows.length, CAP) - shown} more ${word}${rows.length > CAP ? ` of ${rows.length - shown}` : ''}</summary>${rows.slice(shown, CAP).join('')}${rows.length > CAP ? `<p class="labnote">The rest come up as you go down a line.</p>` : ''}</details>`;
    let body = '';
    if (!ks.length) body = `<p class="labout"><b>Your line ends here.</b> ${(() => { const id = (linesByNode.get(xs[0]) || [])[0], p = id && planOf(id); return p && p.plan && p.plan.kick ? esc(p.plan.kick) : 'From here you are on your own.'; })()}</p>`;
    else if (myTurn){
      body = `<h4 class="labh">Your book plays</h4>${mine.map(k => { const why = moveWhy(k.c, 2); return this.rowHTML(k, true) + (why.length ? `<ul class="bul labwhy">${why.map(w => `<li>${esc(w)}</li>`).join('')}</ul>` : ''); }).join('')}`;
    } else {
      body = `<h4 class="labh">${they} plays here <small>likeliest first</small></h4>${fold('their', theirs.map(k => this.rowHTML(k, false)), 6, 'moves')}`;
      const st = this.strangers(ch, ucis, new Set(ks.map(k => N[k.c].u)));
      if (st.length) body += `<h4 class="labh">Named, and not in your book</h4>${fold('str', st.map(s => `<button class="labrow out" type="button" data-labu="${s.u}"><span class="labl"><span class="lbl">${esc(s.label)}</span><i class="ntag">${esc(s.name)}</i></span><i class="trnchev" aria-hidden="true">›</i></button>`), 4, 'named moves')}`;
    }
    const nm = this.named(xs);
    if (nm.length) body += `<h4 class="labh">Named variations from here <small>${nm.length}</small></h4>${fold('named', nm.map(v => `<button class="labrow var" type="button" data-labpath="${v.path.join(' ')}"><span class="labl"><span class="lbl">${esc(v.name)}</span></span><span class="labq tnum">${v.r < 0.9995 ? pctTxt(v.r) : ''}</span><span class="labn tnum">${Math.ceil(v.d / 2)} ${Math.ceil(v.d / 2) === 1 ? 'move' : 'moves'} on</span><i class="trnchev" aria-hidden="true">›</i></button>`), 6, 'named variations')}`;
    // the lines that run on from here, the longest first
    const ids = [...new Set(xs.flatMap(x => linesByNode.get(x) || []))], dep = X.i;
    const ls = ids.map(id => ({id, l: LINES[id], more: LINES[id].n.length - 1 - dep})).filter(o => o.more > 0).sort((a, b) => b.more - a.more);
    if (ls.length > 1 || (ls.length === 1 && ks.length)) body += `<h4 class="labh">Lines from here <small>${ls.length}</small></h4>${fold('lines', ls.map(o => { const L = lessonOf(o.id), st = Train.state(o.id);
      return `<button class="labrow line" type="button" data-labline="${o.id}"><span class="labl"><span class="lbl">${esc(o.l.main && L ? L.title : o.l.title || (L ? L.title : o.id))}</span>${L && !o.l.main ? `<i class="ntag">${esc(L.title)}</i>` : ''}</span><span class="labn tnum">${Math.ceil(o.more / 2)} ${Math.ceil(o.more / 2) === 1 ? 'move' : 'moves'} more</span><i class="labst s-${st}" aria-hidden="true"></i><span class="sr">${{new: 'New', slip: 'Slipped', learn: 'Learning', solid: 'Known'}[st]}</span><i class="trnchev" aria-hidden="true">›</i></button>`; }), 5, 'lines')}`;
    return `<div class="pcard labcard">${head}${body}</div>`;
  },
  // the arrows on the board: your book's move in green; on their turn the replies of one player in ten or more, in blue
  arrows(ch){
    const xs = this.nodes(ch); if (!xs.length) return [];
    const ks = this.kids(xs), myTurn = (ch.turn() === 'w') === (ME === 1);
    return myTurn ? ks.filter(k => isMine(N[k.c])).map(k => N[k.c].u.slice(0, 4) + 'g') : ks.filter(k => !isMine(N[k.c]) && (N[k.c].q || 0) >= 0.1).slice(0, 4).map(k => N[k.c].u.slice(0, 4) + 'b');
  },
  wire(X){
    const on = (id, fn) => { const e = document.getElementById(id); if (e) e.onclick = fn; };
    on('labEng', () => { this.eng = !this.eng; render(); }); on('labEngOn', () => { this.eng = true; render(); });
    on('labBack', () => { exStopAuto(); exStep(this.left(X) - X.i); });
    on('labNew', () => { exStopAuto(); X.moves = []; X.i = 0; X.sel = null; exSave(); render(); });
    view.querySelectorAll('[data-labu]').forEach(b => b.onclick = () => { exStopAuto(); exPush(b.dataset.labu, true); });
    view.querySelectorAll('[data-labpath]').forEach(b => b.onclick = () => { exStopAuto(); const p = b.dataset.labpath.split(' '); X.moves = X.moves.slice(0, X.i).concat(p); X.i = X.moves.length; X.anim = p[p.length - 1]; X.sel = null; exSave(); render(); });
    // a line: its moves are put on the board from here on, and the first of them is played (the arrows step through the rest)
    view.querySelectorAll('[data-labline]').forEach(b => b.onclick = () => { exStopAuto(); const l = LINES[b.dataset.labline]; if (!l) return; const us = l.n.slice(1).map(i => N[i].u);
      if (us.slice(0, X.i).join(' ') !== X.moves.slice(0, X.i).join(' ')){ X.moves = us; X.i = Math.min(X.i + 1, us.length); } else { X.moves = us; X.i = Math.min(X.i + 1, us.length); }
      X.anim = X.moves[X.i - 1] || null; X.sel = null; exSave(); render(); });
    view.querySelectorAll('[data-labfold]').forEach(d => d.addEventListener('toggle', () => { this.open_[d.dataset.labfold] = d.open; }));
  }
};
