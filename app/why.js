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
//   the line      for the book's move: its note in full, what the board adds, how many of the opening's lines play
//                 the same move at this point, and its place in the order of the player's moves (a strip of three)
// The engine's card, arrows and numbers stay off the board while a line is played, as ever: its judgment comes out
// in plain words, without its name. The card says first what to do now (the move went back: play the green arrow),
// then the two moves, each under the colour of its arrow. Show me plays the answer out and puts the position back.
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
    this.cur = X; this.ask(X);      // (the page stays where it is: on a phone the card's head is under the board, and Cue says when the rest is below the screen)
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
  // the book's notes in the card's own plain words: a note may say "with tempo", the card says what that is
  plain(t){ return String(t || '').replace(/\b([Dd])evelop with tempo\b/g, (m, d) => (d === 'D' ? 'Bring' : 'bring') + ' a piece out with a threat').replace(/\bwith tempo\b/g, 'with a threat').replace(/\ba tempo\b/g, 'a move').replace(/\btempo\b/g, 'move'); },
  cost(dp){ return dp >= 170 ? 'about two pawns' : dp >= 120 ? 'a pawn and a half' : dp >= 75 ? 'about a pawn' : 'about half a pawn'; },
  // what to say: {mark, title, sub (what it costs, in a few words), bad: [...], good: [...], order: [before, the move, after], demo: [uci, ...]}
  parts(X){
    const E = X.eng, nd = N[X.ni], bad = [], good = [], dot = s => /[.!?”]$/.test(s) ? s : s + '.';
    const real = !E || E.give >= .05 || E.mated;                    // the engine agrees something is given up (or there is no engine to ask)
    const warn = X.warn !== undefined ? N[X.warn] : null;
    let mark = null, title, sub = '';
    if (E) mark = E.mated || E.give >= .28 ? 'blunder' : E.give >= .16 ? 'mistake' : E.give >= .09 ? 'slip' : null;
    else if (X.pun) mark = X.pun.kind === 'mate' || X.pun.gain - X.pun.took >= 3 ? 'blunder' : 'mistake';
    else if (warn) mark = (warn.g || []).includes('blunder') ? 'blunder' : 'mistake';
    // why not: the book's own word, the order, the answer that punishes it, what the board shows, the names, the habit
    if (warn && warn.t) for (const s of sentences(this.plain(warn.t)).slice(0, 2)) bad.push(s);
    const soon = X.early && X.early <= 3 ? X.early : 0;                 // a move of this line due in the next few moves: the order slipped, not the idea
    if (soon) bad.push(`Right idea, too early: your line plays it ${movesLater(soon)} later.`);
    let demo = null, reply = '';
    // a queen or a rook taken for nothing is named: "your queen", not its worth
    const lost = (() => { try { const pc = X.pun && !X.pun.took && new Chess(X.fenP).get(X.pun.u.slice(2, 4)); if (pc && ((pc.type === 'q' && X.pun.gain === 9) || (pc.type === 'r' && X.pun.gain === 5))) return pc.type === 'q' ? 'your queen' : 'your rook'; } catch(e){} return ''; })();
    if (X.pun && real){ bad.push(dot(X.pun.lines[0]) + (X.pun.lines[1] ? ' ' + dot(X.pun.lines[1]) : '') + (X.pun.kind === 'mate' ? '' : ` That costs ${lost || (X.pun.gain === 2 && !X.pun.took ? 'two pawns\' worth' : LOSTW(X.pun.gain))}${X.pun.took ? ` for ${TOOKW(X.pun.took)}` : ''}.`)); demo = [X.u, X.pun.u]; }
    else if (E && E.reply && (E.give >= .09 || E.mated)){
      // the reply in words, when it does something to point at (a threat, a capture, a fork), or when the next moves do
      let idea = '', on = ''; try { idea = Ideas.of(X.fenP, E.reply, {me: X.me, prev: X.u}).lines.find(x => IDEA_TACT.test(x)) || ''; } catch(e){}
      if (!idea && E.pv[2] && E.pv[3]) try { const f2 = fenAfter(X.fenP, [E.reply]), f3 = fenAfter(f2, [E.pv[2]]), w2 = wordsAt(f2, E.pv[2]), w3 = wordsAt(f3, E.pv[3]);
        if (/takes|check|mate/i.test(w2 + ' ' + w3)) on = `Then you: ${lc(w2)}. ${OPP}: ${lc(w3)}.`; } catch(e){}
      reply = `${OPP}'s best reply: ${lc(wordsAt(X.fenP, E.reply))}.`;
      if (idea || on) bad.push(`${reply}${idea ? ' ' + dot(idea) : ' ' + on}`);
      demo = E.pv.slice(0, 4);
    }
    if (warn && !demo){ const d = [X.u]; for (let i = X.warn, n = 0; n < 3; n++){ const k = (N[i].k || [])[0]; if (k === undefined) break; d.push(N[k].u); i = k; } if (d.length > 1) demo = d; }
    if (E && E.reply && !demo && E.give >= .05) demo = E.pv.slice(0, 3);
    for (const f of X.vs.facts){
      if (bad.length >= 3) break;
      if (!real && ['ignored', 'ignoredmate', 'missed'].includes(f.k)) continue;       // a threat or a shot the engine does not back is no reason
      if (X.pun && real && f.k === 'ignored') { bad.push(dot(f.s2.split('. ').slice(0, 2).join('. '))); continue; }
      bad.push(dot(f.s2));
    }
    if (X.named && !warn && !soon) bad.push(`That is the ${X.named.nm}: ${X.named.own ? 'a real opening, just not the one in your book' : 'a real line, just not the one your book takes'}.`);
    if (X.trans && !soon && !warn) bad.push(`It reaches the same position as “${X.trans}”, in another order. Your book sticks to one order, so there is less to remember.`);
    if (X.habit && X.habit.other >= 2 && N[X.par].l && !warn) bad.push(`That is the right move in ${X.habit.other} of your other lines. Here ${OPP} played “${N[X.par].l}” instead, so the answer changes.`);
    // what it costs, in a few words under the title: the engine's judgment, never its name or its numbers
    if (E){
      if (E.mated) sub = `${OPP} can force mate after it`;
      else if (E.give >= .05) sub = E.dp < 250 ? `Costs ${this.cost(E.dp)}`
        : E.sp <= -300 ? 'You are losing after it' : E.sp < -80 ? `${OPP} is clearly better after it`
        : E.sp <= 80 ? 'Your lead is gone after it' : 'You keep only part of your lead';
      else if (warn) ;                                               // the book's own note has said it
      else if (!soon){ sub = E.dp <= -40 ? 'At least as good as your book\'s move' : 'About as good as your book\'s move';
        // the capture your book leaves alone at this very move (app/whynot.js): why it can wait, in the book's own terms
        const wn = (() => { try { const w = whyNot(X.ni); return w && w.t === X.u && w.g < 9 && w.lines[1] ? w : null; } catch(e){ return null; } })();
        bad.unshift(wn ? `It loses nothing. ${wn.lines.slice(1).join(' ')}` : 'It loses nothing. But your book plays a different move here, and the moves after it are built on that one.'); }
    }
    if (!bad.length && reply) bad.push(reply);
    title = warn ? 'The move to avoid here' : soon && (!mark || mark === 'slip') ? 'Right move, wrong moment'
      : mark === 'blunder' ? (E && E.mated || (X.pun && X.pun.kind === 'mate') ? 'That walks into mate' : X.pun && X.pun.gain >= 5 ? (lost ? `That loses ${lost}` : 'That loses too much') : X.pun && X.pun.gain >= 3 ? 'That loses a piece' : 'A serious mistake')
      : mark === 'mistake' ? `That hands ${OPP} the better game`
      : mark === 'slip' ? 'A step back' : E && E.give >= .05 ? 'Okay, but there is better' : E ? 'A fine move, just not your book\'s' : 'Not your book\'s move';
    // why the book's move: its note, what the board adds, the habit, the name; its place in the order is the strip under them
    if (nd.t) for (const s of sentences(this.plain(nd.t)).slice(0, 3)) good.push(s);
    for (const s of (nd.t ? ideasBeyond(X.ni) : ideaOf(X.ni))) if (good.length < 3 && !good.includes(dot(s))) good.push(dot(s));
    if (X.habit && X.habit.same >= 3 && X.habit.same * 2 >= X.habit.of) good.push(X.habit.same === X.habit.of ? `You play it here in all ${X.habit.of} lines of this opening: one move to remember.` : `You play it here in ${X.habit.same} of this opening's ${X.habit.of} lines.`);
    if (nameStart(X.ni)){ const ps = nameParts(Openings.ofNode(X.ni)), last = ps[ps.length - 1];
      good.push(`It gives the opening its name: the ${ps.length > 1 && / (Variation|Line|Attack|Defense|System|Gambit)$/.test(last) ? ps.slice(-2).join(', ') : last}.`); }
    const before = (() => { for (let i = X.par; i; i = N[i].p) if (isMine(N[i])) return N[i].l; return null; })(), after = (X.later || []).length ? N[X.later[0]].l : null;
    return {mark, title, sub, bad: bad.slice(0, 4), good: good.slice(0, 5), order: before || after ? [before, nd.l, after] : null, demo};
  },
  // the card: the verdict, what to do now (the move went back: play the green arrow), then the two moves side by side
  // in words, each under the colour of its arrow on the board
  // past: the card for a move of a game or a line that is over, stepped back to (nothing to play, nothing to show again)
  html(X, past){
    const P = this.parts(X), nd = N[X.ni], wait = X.eng === undefined;      // the engine answers in half a second: what is said is said once, checked
    const list = xs => xs.length ? `<ul class="wyl">${xs.map(x => `<li>${esc(String(x).replace(/\.$/, ''))}</li>`).join('')}</ul>` : '';
    const sign = P.mark && !wait ? markIcon(P.mark) : '';             // the sign sits on the coach's picture, or beside the label with no coach
    const face = typeof knightSVG === 'function' && SET.coach ? `<span class="wyface">${knightSVG(P.mark ? 'think' : 'cheer')}${sign}</span>` : '';
    const who = typeof coachName === 'function' && SET.coach ? coachName() : '';
    const lab = [who, P.mark && !wait ? MARKS[P.mark][0] : ''].filter(Boolean).join(' · ');
    const showing = S.drill && S.drill.demo, cap1 = s => s ? s[0].toUpperCase() + s.slice(1) : '';
    const ord = P.order ? `<p class="wyord"><span class="wyk">The order</span>${P.order.map((l, i) => l ? [l, i === 1] : null).filter(Boolean).map(([l, now], k) => `<span class="wyst${now ? ' now' : ''}">${k ? '<i aria-hidden="true">→</i>' : ''}<b>${esc(l)}</b></span>`).join('')}</p>` : '';
    return `<div class="wycard" role="status" data-why="${wait ? 'wait' : P.mark || 'fine'}">
      <div class="wyhd">${face}<div>${lab ? `<p class="wyk">${face ? '' : sign}${esc(lab)}</p>` : ''}<p class="wyt">${esc(wait ? 'Not your book\'s move' : P.title)}</p>${wait || !P.sub ? '' : `<p class="wysub">${esc(P.sub)}</p>`}</div><button class="wywhy" type="button" data-cue aria-label="See why, further down">Why<i aria-hidden="true"></i></button></div>
      ${past ? '' : '<p class="wygo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19 17.5 6.5M9 6h9v9"/></svg><span><b>Your turn again.</b> <span class="wylong">Your move went back: play the green arrow to carry on.</span><span class="wyshort">Play the green arrow.</span></span></p>'}
      <div class="wyside you"><p class="wyk"><i></i>You played</p><p class="wymv">${esc(cap1(X.words))}</p>
        ${wait ? '<p class="wwait">Looking at it…</p>' : list(P.bad)}
        ${!wait && !past && P.demo && P.demo.length > 1 ? `<button class="wyshow" type="button" id="whyShow" ${showing ? 'disabled' : ''}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>${showing ? 'Showing…' : 'Show me what happens'}</button>` : ''}</div>
      <div class="wyside bk"><p class="wyk"><i></i>Your book plays</p><p class="wymv">${esc(nd.l)}${markOf(X.ni) === 'key' ? markIcon('key') : ''}</p>
        ${list(P.good)}${ord}</div></div>`;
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
    if (PHONE.matches){ const b = document.getElementById('db'); if (b && b.getBoundingClientRect().top < stickTop() - 4) pageSettle('db'); }      // asked for from down the page: the board is where it happens
    const step = () => {
      if (S.drill !== D || !D.demo) return;
      if (D.demo.k >= us.length){ D.demo = null; D.busy = was; renderDrillBoard(); redraw(); return; }
      D.demo.k++; renderDrillBoard({u: us[D.demo.k - 1], meta: {}});
      setTimeout(step, D.demo.k >= us.length ? (reduced ? 900 : 1500) : (reduced ? 500 : 950));
    };
    setTimeout(step, 350);
  }
};
