/* Why not the obvious move? (pipeline/whynot.py)

A player who knows the book's move still asks why it is that move and not the one staring at them: the knight comes
out while a pawn can be taken, a check is given while the queen could be won. The build finds every such move of both
books (a capture that wins something left alone, a piece not taken back), asks the engine about both moves and reads
the book's own lines, and puts the facts on the node (`wn`). `whyNot(idx)` says them in a line or two:

  - the book's move mates, or forces mate;
  - the capture gives something up (the engine's judgment): the other side's answer, in words, and what it costs;
  - the capture is as good a move: said plainly, and then why the book waits (in how many of its lines you take the
    same thing later, and when; what the book answers when the other side guards it).

A reason the engine does not back is never given. It is said in a lesson (on the move's card), in Train (a spot's
move, a move shown first), in a course's step, and in a drill from memory only after the move is played: never before.

Each one is also an idea to find (`Wn`): played right from memory for the first time, it is kept in the record
(`Prog.d.wn`, by the position and the move, so two orders of moves find the same one; merged as the earliest), counted
on Train's page and in the profile, and worth a few points. */
const WN_PC = {p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen'};
function wnMerge(o, r){
  if (!o.wn && !r.wn) return;
  const x = o.wn || {}, y = r.wn || {}, m = {};
  for (const k of new Set(Object.keys(x).concat(Object.keys(y)))) m[k] = x[k] && y[k] ? Math.min(x[k], y[k]) : (x[k] || y[k]);
  o.wn = m;
}
function wnXP(d){ return Object.keys((d && d.wn) || {}).length * XP.idea; }
function whyNot(idx){
  const nd = N[idx], w = nd && nd.wn; if (!w || nd.p === null || nd.p === undefined || !DATA._ix) return null;
  const memo = DATA._ix.wnm || (DATA._ix.wnm = new Map()); if (memo.has(idx)) return memo.get(idx);
  let out = null;
  try {
    const fen = nodeFen(nd.p), what = WN_PC[w.c] || 'piece', dot = s => /[.!?”]$/.test(s) ? s : s + '.', lines = [];
    const low = s => /^(White|Black)\b/.test(s) ? s : s[0].toLowerCase() + s.slice(1);      // (after a colon: a verb, not a name)
    // the question names the capture so it cannot be mistaken for the book's own move, when that takes something too
    const ch = new Chess(fen), to = nd.u.slice(2, 4), bt = ch.get(to) || (nd.pc === 'p' && nd.u[0] !== nd.u[2] ? {type: 'p'} : null), by = ch.get(w.t.slice(0, 2));
    const q = w.k === 'back' ? 'Why not take back?' : bt && to === w.t.slice(2, 4) && by ? `Why not take with the ${WN_PC[by.type] || 'king'}?`
      : bt ? (bt.type === w.c ? `Why not take the other ${what}?` : `Why not take the ${what} instead?`) : `Why not take the ${what}?`;
    const l = w.l || [0, 0, 0], every = l[0] > 0 && l[1] === l[0], most = l[0] > 0 && l[1] / l[0] >= .6;
    const when = l[2] <= 1 ? 'on your next move' : `${movesLater(l[2])} later`;
    const mate = w.m !== undefined && w.m <= 4;
    if (mate) lines.push(w.m === 0 ? 'Your book\'s move is mate.' : `Your book\'s move forces mate: the ${what} can stay where it is.`);
    else if (w.g >= 9){
      // it gives something up: the answer that shows it, in words (what the board shows, else the other side's best reply
      // when that reply does something to point at), then the verdict when the answer has not said what it costs
      const P = punishOf(fen, w.t), f1 = fenAfter(fen, [w.t]); let cost = false;
      if (P && P.lines && P.lines.length){ lines.push(dot(P.lines[0]) + (P.kind === 'mate' ? '' : ` That costs ${LOSTW(P.gain)}${P.took ? ` for ${TOOKW(P.took)}` : ''}.`)); cost = true; }
      else if (w.r){
        const rw = wordsAt(f1, w.r); let idea = ''; try { idea = Ideas.of(f1, w.r, {me: SIDE, prev: w.t}).lines.find(x => IDEA_TACT.test(x)) || ''; } catch(e){}
        if (idea && /^Threatens to take/.test(idea) && /\b(hits|attacks)\b/.test(rw)) idea = '';      // (the move's own words have said it)
        if (rw && (idea || /takes|check|mate|hits|attacks|pin/i.test(rw))) lines.push(`${OPP} answers: ${lc(rw)}.${idea ? ' ' + dot(idea) : ''}`);
      }
      if (!cost){ const it = w.k === 'back' ? 'Taking back' : 'Taking it'; lines.push(w.g >= 28 ? `${it} is a blunder here: your book\'s move keeps far more.` : w.g >= 16 ? `${it} is a mistake here: your book\'s move keeps much more.` : `${it} is a little worse than your book\'s move.`); }
      if ((every || most) && lines.length < 3) lines.push(`You take ${w.k === 'back' ? 'back' : 'it'} ${when} all the same.`);
    } else {
      // as good a move: said plainly, then why the book waits
      lines.push(w.g <= -9 ? 'Taking it is at least as good.' : w.k === 'back' ? 'Taking back at once is fine too.' : bt ? 'That capture is fine too.' : 'Taking it at once is fine too.');
      if (every || most) lines.push(`It can wait: ${every ? (l[0] > 1 ? 'in every line of your book ' : '') : 'in most lines of your book '}you take it ${when}.`);
      else {
        let idea = ''; try { idea = (ideaOf(idx) || []).find(x => IDEA_TACT.test(x)) || ''; } catch(e){}
        // no threat to point at: what the move is, when that is a reason by itself (the king made safe, a piece brought out)
        const castles = nd.pc === 'k' && Math.abs(nd.u.charCodeAt(0) - nd.u.charCodeAt(2)) === 2, home = nd.u[1] === (nd.w ? '1' : '8');
        lines.push(idea ? `Your book\'s move does more first: ${low(dot(idea))}`
          : castles ? 'Your book castles first: your king is safe before anything is taken.'
          : (nd.pc === 'n' || nd.pc === 'b') && home ? 'Your book brings a piece out first.'
          : 'Both moves are good. Your book keeps to one, so there is one line to remember.');
      }
      if (w.d && /attack|hits?\b|takes|wins|pins|check|fork/i.test(w.d[1]) && lines.length < 3) lines.push(`If ${OPP} guards it (${lc(w.d[0])}), your book answers: ${lc(w.d[1])}.`);
    }
    out = {q, lines: lines.slice(0, 3), key: Wn.key(idx), g: w.g, t: w.t, fen};
  } catch(e){ out = null; }
  memo.set(idx, out); return out;
}

const Wn = {
  rd(){ return (Prog.d && Prog.d.wn) || {}; },
  hash(t){ let h = 2166136261; for (let i = 0; i < t.length; i++){ h ^= t.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); },
  // an idea's name in the record: the position before the move and the move (what the build keyed it by), shortened
  keyIn(nd, i){ const x = nd[i]; return this.hash(`${nd[x.p].f} ${x.w ? 'w' : 'b'} ${x.u}`); },
  key(idx){ return this.keyIn(N, idx); },
  has(idx){ return !!this.rd()[this.key(idx)]; },
  mine(nd, i, me){ const x = nd[i]; return !!x.wn && x.w === me && x.p !== null && x.p !== undefined; },
  // every idea on the lines a book has in play: Map(key → a node that has it), made once a book
  all(s){
    const B = BOOKS[s]; if (!B) return new Map(); if (B._wn && B._wnOf === B.drillAll) return B._wn;
    const m = new Map(), nd = B.nodes, me = s === 'w' ? 1 : 0, lm = new Map(B.lines.map(x => [x.id, x]));
    for (const id of (B.drillAll || [])){ const l = lm.get(id); if (!l) continue; for (const i of l.n) if (this.mine(nd, i, me)){ const k = this.keyIn(nd, i); if (!m.has(k)) m.set(k, i); } }
    B._wnOf = B.drillAll; return (B._wn = m);
  },
  // [found, all]: over both books, over one book, or over some lines of the book on the page
  count(s){ const d = this.rd(); let f = 0, n = 0; for (const x of (s ? [s] : ['w', 'b'])) for (const k of this.all(x).keys()){ n++; if (d[k]) f++; } return [f, n]; },
  of(ids){ const d = this.rd(), seen = new Set(); let f = 0; for (const id of ids){ const l = LINES[id]; if (!l) continue; for (const i of l.n) if (this.mine(N, i, ME)){ const k = this.key(i); if (!seen.has(k)){ seen.add(k); if (d[k]) f++; } } } return [f, seen.size]; },
  // the move was just played right from memory: its idea is found (true the first time)
  find(idx){
    if (!whyNot(idx)) return false; const k = this.key(idx); if (this.rd()[k]) return false;
    (Prog.d.wn || (Prog.d.wn = {}))[k] = Date.now(); Prog.save(); return true;
  },
  // the card: the question and the lines; fresh: just found (the count beside it); quiet: no word on whether it is found
  html(idx, o = {}){
    const w = whyNot(idx); if (!w) return '';
    const got = o.fresh || this.has(idx), c = o.fresh ? this.count() : null;
    const tag = o.fresh ? `<span class="wnnew"><b>Idea found</b><span class="tnum">${c[0]} of ${c[1]}</span></span>` : o.quiet ? '' : `<span class="wntag">${got ? 'Found' : 'Play it from memory to find it'}</span>`;
    return `<div class="wn${o.fresh ? ' fresh' + (reduced || SET.anim === false ? ' still' : '') : ''}${got ? ' got' : ''}${o.cls ? ' ' + o.cls : ''}" role="note"><span class="wni" aria-hidden="true">${PIC.idea}</span><div class="wntx"><b class="wnq">${esc(w.q)}</b>
      <ul class="bul wnl">${w.lines.map(x => `<li>${esc(String(x).replace(/\.$/, ''))}</li>`).join('')}</ul>${tag}</div></div>`;
  },
  // a drill's own: the idea of the move just played (D.wn: {i, fresh}), under the word on that move
  drill(D){ const x = D && D.wn; return x && D.state === 'play' && !D.why ? this.html(x.i, {fresh: x.fresh, quiet: true}) : ''; },
  // found of all, with the bulb (nothing where there are none)
  meterHTML(f, n, cls = ''){ return n ? `<span class="wnmeter ${cls}${f >= n ? ' full' : ''}" aria-label="${f} of ${n} ideas found"><i aria-hidden="true">${PIC.idea}</i><b class="tnum">${f}</b><span class="tnum">/ ${n}</span>${cls.includes('w') ? `<em>${n === 1 ? 'idea' : 'ideas'}</em>` : ''}</span>` : ''; },
  // a right move in a drill from memory: what the panel shows of its idea, and whether it was just found
  played(D, ni, first){ D.wn = null; if (!whyNot(ni)) return; const fresh = !!first && !D.tour && this.find(ni); D.wn = {i: ni, fresh};
    if (fresh){ try { Sound.play('tick'); } catch(e){} if (S.trs) S.trs.ideas = (S.trs.ideas || 0) + 1; } }
};
