// app/why.js: the coach's word on a wrong move in a line drill or a Sandbox game. Not "wrong, try again": why the move
// played is not the move, and why the book's move is, the way a coach at the board would say it.
//
// It is put together from five places, the most telling first:
//   the book      a move the book itself shows as one to avoid has its own note; a move of this line played too soon
//                 is an order slip; a move that is right in other lines of the opening says which habit it came from
//   the board     Ideas.punish (the answer that wins something) and Ideas.versus (the move against the book's move:
//                 a threat left standing, a shot missed, a square or a line the next moves need, a piece moved twice,
//                 the queen or an edge pawn before the pieces)
//   the engine    both moves searched side by side for a moment: what the move gives up in pawns, and the other
//                 side's best answer. A reason the engine does not back (a pawn "left to be taken" that can't be
//                 taken for free) is left out, and a move the engine likes as much as the book's is called a good move
//   the names     a move that starts another opening is named ("the Ruy Lopez: a real opening, not this book's")
//   the line      for the book's move: its note in full, what the board adds, where it comes in the order of the
//                 player's moves, and how many of the opening's lines play the same move at this point
// The engine's card, arrows and numbers stay off the board while a line is played, as ever: its judgment comes out
// in words. Show me plays the answer out on the board and puts the position back.
const Why = {
  cur: null, _pos: null,
  // a line or a game is starting: the engine is started now (it only waits; nothing of it shows), so that its word on
  // the first wrong move comes in half a second and not after its own start
  warm(){ if (location.protocol !== 'file:' && Engine.state === 'off') try { Engine.boot(); } catch(e){} },
  // ctx: fen (the position), u (the move played), ni (the book's move: its node), par (the position's node),
  //      later (nodes of the player's next moves after the book's), early (how many moves later the line plays u),
  //      warn (the book's own node for u, when the book shows it as a move to avoid), tell (called when the engine has answered)
  make(ctx){
    const X = Object.assign({side: SIDE, me: ME === 1 ? 'w' : 'b', eng: undefined}, ctx), nd = N[X.ni];
    X.book = nd.u; X.words = wordsAt(X.fen, X.u); X.fenP = fenAfter(X.fen, [X.u]);
    X.pun = X.warn === undefined ? punishOf(X.fen, X.u) : null;
    const later = [{u: nd.u, l: nd.l}].concat((X.later || []).map(i => ({u: N[i].u, l: N[i].l})));
    try { X.vs = Ideas.versus(X.fen, X.u, X.book, {me: X.me, prev: N[X.par].u || null, later}); } catch(e){ X.vs = {facts: [], lines: []}; }
    try { X.named = this.named(X); X.trans = this.road(X); X.habit = this.habit(X); } catch(e){}
    this.cur = X; this.ask(X);
    // on a phone the panel is under the board: the board goes to the top of the screen so the coach's word shows under it
    if (PHONE.matches) setTimeout(() => { const b = document.getElementById('db'); if (b && this.cur === X && Math.abs(b.getBoundingClientRect().top - 6) > 24) pageBy(b.getBoundingClientRect().top - 6, reduced ? 'auto' : 'smooth'); }, 60);
    return X;
  },
  // the name the move played starts, when it is another opening than the book's move makes
  named(X){
    const pre = nodeUcis(X.par), a = Openings.ofMoves(pre), b = Openings.ofMoves(pre.concat([X.u])), bk = Openings.ofNode(X.ni);
    if (!b || b === a || b === bk) return null;
    const pb = nameParts(b), pa = a ? nameParts(a) : [], pk = bk ? nameParts(bk) : []; let k = 0; while (k < pb.length - 1 && pb[k] === pa[k]) k++;
    // a part like "Open Variation" says little alone: it keeps the part before it
    const nm = (pb.length - k === 1 && k >= 1 && / (Variation|Line|Attack|Defense|System|Gambit)$/.test(pb[pb.length - 1]) ? pb.slice(-2) : pb.slice(k).slice(-2)).join(', ');
    return nm && !pk.includes(nm) ? {nm, own: pb[0] !== pk[0]} : null;
  },
  // another road to a position the book has: the lesson it belongs to
  road(X){
    if (!this._pos || this._pos.side !== SIDE){ const m = new Map(), turn = new Map([[0, 'w']]);
      for (let i = 1; i < REPN; i++){ const p = N[i].p; if (p === null || p === undefined || !turn.has(p)) continue; const t = turn.get(p) === 'w' ? 'b' : 'w'; turn.set(i, t);
        if ((linesByNode.get(i) || []).length){ const k = N[i].f.split(' ')[0] + ' ' + t; if (!m.has(k)) m.set(k, i); } }
      this._pos = {side: SIDE, m}; }
    const f = X.fenP.split(' '), j = this._pos.m.get(f[0] + ' ' + f[1]);
    if (j === undefined || N[j].p === X.par) return null;
    const id = (linesByNode.get(j) || [])[0], L = id && lessonOf(id);
    return L ? L.title : null;
  },
  // how many of the opening's lines play the book's move, and how many the move played, as the same one of the player's moves
  habit(X){
    const lid = (linesByNode.get(X.ni) || [])[0], ch = lid && lineChapter(lid); if (!ch) return null;
    let k = 0; for (let i = X.ni; i; i = N[i].p) if (isMine(N[i])) k++;
    let same = 0, other = 0, of = 0;
    for (const l of DATA.lines){ if (lineChapter(l.id) !== ch) continue; let c = 0, at = null;
      for (let j = 1; j < l.n.length; j++) if (isMine(N[l.n[j]]) && ++c === k){ at = N[l.n[j]]; break; }
      if (!at) continue; of++; if (at.u === X.book) same++; else if (at.u === X.u) other++; }
    return {same, other, of, k};
  },
  // both moves searched side by side: what the move played gives up, and the best answer to it
  ask(X){
    if (X.book === X.u || Engine.state === 'failed' || location.protocol === 'file:'){ X.eng = null; return; }
    const sg = ME === 1 ? 1 : -1, done = e => { if (X.eng !== undefined && X.eng !== null) return; const was = X.eng; X.eng = e; if (e || was === undefined) this.told(X); };
    X.wait = setTimeout(() => { if (X.eng === undefined){ X.eng = null; this.told(X); } }, 1600);      // a slow start: say what the board shows, and add the engine's word when it comes
    Engine.run({fen: X.fen, multipv: 2, depth: 14, ms: 450, moves: [X.u, X.book],
      onDone: j => { const P = (j.lines || []).find(l => l && l.pv[0] === X.u), B = (j.lines || []).find(l => l && l.pv[0] === X.book);
        if (!P || !B) return done(null);
        const sp = scoreNum(P.s) * sg, sb = scoreNum(B.s) * sg, share = s => 1 / (1 + Math.pow(10, -Math.max(-1500, Math.min(1500, s)) / 400));
        done({dp: Math.max(-3000, Math.min(3000, sb - sp)), give: share(sb) - share(sp), sp, sb, mated: sp <= -90000, pv: P.pv.slice(0, 5), reply: P.pv[1] || null, d: j.d}); },
      onFail: () => done(null)});
  },
  told(X){ clearTimeout(X.wait); if (this.cur === X && typeof X.tell === 'function') try { X.tell(X); } catch(e){} },
  cost(dp){ return dp >= 170 ? 'about two pawns' : dp >= 120 ? 'a pawn and a half' : dp >= 75 ? 'about a pawn' : 'about half a pawn'; },
  // what to say: {mark, title, bad: [...], good: [...], demo: [uci, ...]}
  parts(X){
    const E = X.eng, nd = N[X.ni], bad = [], good = [], dot = s => /[.!?”]$/.test(s) ? s : s + '.';
    const real = !E || E.give >= .05 || E.mated;                    // the engine agrees something is given up (or there is no engine to ask)
    const warn = X.warn !== undefined ? N[X.warn] : null;
    let mark = null, title;
    if (E) mark = E.mated || E.give >= .28 ? 'blunder' : E.give >= .16 ? 'mistake' : E.give >= .09 ? 'slip' : null;
    else if (X.pun) mark = X.pun.kind === 'mate' || X.pun.gain - X.pun.took >= 3 ? 'blunder' : 'mistake';
    else if (warn) mark = (warn.g || []).includes('blunder') ? 'blunder' : 'mistake';
    // why not: the book's own word, the order, the answer that punishes it, what the board shows, the names, the habit, the engine
    if (warn && warn.t) for (const s of sentences(warn.t).slice(0, 2)) bad.push(s);
    const soon = X.early && X.early <= 3 ? X.early : 0;                 // a move of this line due in the next few moves: the order slipped, not the idea
    if (soon) bad.push(`It is a move of this line, played too soon: it comes ${movesLater(soon)} later.`);
    let demo = null;
    if (X.pun && real){ bad.push(dot(X.pun.lines[0]) + (X.pun.lines[1] ? ' ' + dot(X.pun.lines[1]) : '') + (X.pun.kind === 'mate' ? '' : ` That costs ${LOSTW(X.pun.gain)}${X.pun.took ? ` for ${TOOKW(X.pun.took)}` : ''}.`)); demo = [X.u, X.pun.u]; }
    else if (E && E.reply && (E.give >= .09 || E.mated)){
      // the answer in words, with what it does when that is a threat, a capture or a fork; else how the engine's line goes on
      let idea = '', on = ''; try { idea = Ideas.of(X.fenP, E.reply, {me: X.me, prev: X.u}).lines.find(x => IDEA_TACT.test(x)) || ''; } catch(e){}
      // (only when something happens in it: a capture or a check within the next two moves)
      if (!idea && E.pv[2] && E.pv[3]) try { const f2 = fenAfter(X.fenP, [E.reply]), f3 = fenAfter(f2, [E.pv[2]]), w2 = wordsAt(f2, E.pv[2]), w3 = wordsAt(f3, E.pv[3]);
        if (/takes|check|mate/i.test(w2 + ' ' + w3)) on = `Then you: ${lc(w2)}. ${OPP}: ${lc(w3)}.`; } catch(e){}
      bad.push(`${OPP}'s best answer: ${lc(wordsAt(X.fenP, E.reply))}.${idea ? ' ' + dot(idea) : on ? ' ' + on : ''}`); demo = E.pv.slice(0, 4);
    }
    if (warn && !demo){ const d = [X.u]; for (let i = X.warn, n = 0; n < 3; n++){ const k = (N[i].k || [])[0]; if (k === undefined) break; d.push(N[k].u); i = k; } if (d.length > 1) demo = d; }
    if (E && E.reply && !demo && E.give >= .05) demo = E.pv.slice(0, 3);
    for (const f of X.vs.facts){
      if (bad.length >= 4) break;
      if (!real && ['ignored', 'ignoredmate', 'missed'].includes(f.k)) continue;       // a threat or a shot the engine does not back is no reason
      if (X.pun && real && f.k === 'ignored') { bad.push(dot(f.s2.split('. ').slice(0, 2).join('. '))); continue; }
      bad.push(dot(f.s2));
    }
    if (X.named && !warn) bad.push(`That move has a name: the ${X.named.nm}. ${X.named.own ? 'A real opening, but not the one your book plays here' : 'A real line, but not the one your book takes here'}.`);
    if (X.trans && !soon && !warn) bad.push(`It reaches a position from your book by another road (“${X.trans}”). The book keeps to one order, so there is one thing to remember.`);
    if (X.habit && X.habit.other >= 2 && N[X.par].l && !warn) bad.push(`You do play that move at this point in ${X.habit.other} of your other lines. Here ${OPP} has just played something else (“${N[X.par].l}”), and the answer changes with it.`);
    if (E){
      if (E.mated) bad.push('The engine finds a forced mate against you after it.');
      else if (E.give >= .05) bad.push(E.dp < 250 ? `By the engine it gives up ${this.cost(E.dp)} against the book's move.`
        : E.sp <= -300 ? 'By the engine you are losing after it.' : E.sp < -80 ? `By the engine ${OPP} is clearly better after it.`
        : E.sp <= 80 ? 'By the engine the game is only level after it: what the book\'s move had is gone.' : 'By the engine you are still better after it, but most of what the book\'s move had is gone.');
      else if (warn) ;                                               // the book's own note has said what the engine thinks of it
      else if (E.dp <= -40) bad.unshift('The engine likes it even a little more than the book\'s move. Your book plays the other one for the plan behind it, and so that there is one move to remember here.');
      else bad.unshift('Nothing wrong with it by the engine: it is about as good as the book\'s move. It just isn\'t the move your book is built on.');
    }
    title = warn ? 'The move to avoid here' : soon && (!mark || mark === 'slip') ? 'Right move, wrong moment'
      : mark === 'blunder' ? (E && E.mated || (X.pun && X.pun.kind === 'mate') ? 'That walks into mate' : 'That loses material') : mark === 'mistake' ? `That hands ${OPP} the better game`
      : mark === 'slip' ? 'A step back' : E && E.give >= .05 ? 'Playable, but it gives ground' : E ? 'A fair move, but not your book\'s' : 'Not your book\'s move';
    // why the book's move: its note in full, what the board adds, its place in the order, the habit, the name
    if (nd.t) for (const s of sentences(nd.t).slice(0, 3)) good.push(s);
    for (const s of (nd.t ? ideasBeyond(X.ni) : ideaOf(X.ni))) if (good.length < 4 && !good.includes(dot(s))) good.push(dot(s));
    const before = (() => { for (let i = X.par; i; i = N[i].p) if (isMine(N[i])) return N[i].l; return null; })(), after = (X.later || []).length ? N[X.later[0]].l : null;
    if (before && after) good.push(`In your line it comes after “${before}” and before “${after}”.`);
    else if (after) good.push(`Next in your line: “${after}”.`);
    if (X.habit && X.habit.same >= 3 && X.habit.same * 2 >= X.habit.of) good.push(X.habit.same === X.habit.of ? `Every line of this opening in your book (${X.habit.of}) plays it at this point: one habit covers them all.` : `It is your move at this point in ${X.habit.same} of this opening's ${X.habit.of} lines in your book.`);
    if (nameStart(X.ni)){ const ps = nameParts(Openings.ofNode(X.ni)), last = ps[ps.length - 1];
      good.push(`It is the move that makes this the ${ps.length > 1 && / (Variation|Line|Attack|Defense|System|Gambit)$/.test(last) ? ps.slice(-2).join(', ') : last}.`); }
    return {mark, title, bad: bad.slice(0, 5), good: good.slice(0, 6), demo};
  },
  html(X){
    const P = this.parts(X), nd = N[X.ni], wait = X.eng === undefined;      // the engine answers in half a second: what is said is said once, checked
    const face = typeof knightSVG === 'function' && SET.coach ? `<span class="cnface">${knightSVG(P.mark ? 'think' : 'cheer')}</span>` : '';
    const who = typeof coachName === 'function' && SET.coach ? `<b class="gwho">${esc(coachName())}</b>` : '';
    const showing = S.drill && S.drill.demo;
    return `<div class="coachnote gcoach wycard" role="status" data-why="${P.mark || 'fine'}">${face}<div class="cntx">${who}
      <p class="wyt">${P.mark ? markChipIn(P.mark) : ''}<span>${esc(P.title)}</span></p>
      <p class="wyou"><i class="wdot r"></i>Your move: ${esc(lc(X.words))}</p>
      ${wait ? '<p class="wwait">Looking at it…</p>' : bullets(P.bad, 'wbad')}
      <p class="wbk"><i class="wdot g"></i>The book's move: <span>${esc(lc(nd.l))}</span>${markOf(X.ni) === 'key' ? markChipIn('key') : ''}</p>
      ${bullets(P.good, 'wgood')}
      ${P.demo && P.demo.length > 1 ? `<div class="lesson-actions"><button class="btn small" type="button" id="whyShow" ${showing ? 'disabled' : ''}>${showing ? 'Showing…' : 'Show me what happens'}</button></div>` : ''}</div></div>`;
  },
  // on the board: the move played in red beside the book's move in green (the board draws the green one as its hint)
  arrows(X){ return [X.u.slice(0, 4) + 'r']; },
  // Show me: the move played and what follows, played out on the board, then the position put back
  show(redraw){
    const D = S.drill, X = D && D.why; if (!X || D.demo) return;
    const P = this.parts(X); if (!P.demo || P.demo.length < 2) return;
    const ch = new Chess(X.fen), fens = [ch.fen()], us = [];
    for (const u of P.demo){ if (!ch.move(uciObj(u))) break; us.push(u); fens.push(ch.fen()); }
    if (us.length < 2) return;
    D.demo = {fens, us, k: 0}; D.sel = null; D.flash = null; const was = D.busy; D.busy = true; redraw();
    if (PHONE.matches){ const b = document.getElementById('db'); if (b) pageBy(b.getBoundingClientRect().top - 6, reduced ? 'auto' : 'smooth'); }      // the board is where it happens
    const step = () => {
      if (S.drill !== D || !D.demo) return;
      if (D.demo.k >= us.length){ D.demo = null; D.busy = was; renderDrillBoard(); redraw(); return; }
      D.demo.k++; renderDrillBoard({u: us[D.demo.k - 1], meta: {}});
      setTimeout(step, D.demo.k >= us.length ? (reduced ? 900 : 1500) : (reduced ? 500 : 950));
    };
    setTimeout(step, 350);
  }
};
