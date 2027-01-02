/* Why not the obvious move? (pipeline/whynot.py)

A player who knows the book's move still asks why it is that move and not the one staring at them: the knight comes
out while a pawn can be taken, a check is given while the queen could be won. The build finds every such move of both
books (a capture that wins something left alone, a piece not taken back), asks the engine about both moves and reads
the book's own lines, and puts the facts on the node (`wn`). `whyNot(idx)` says them in a line or two:

  - the book's move mates, or forces mate;
  - the capture gives something up (the engine's judgment): the other side's answer, in words, and what it costs;
  - the capture is as good a move: said plainly, and then why the book waits (in how many of its lines you take the
    same thing later, and when; what the book answers when the other side guards it).

A reason the engine does not back is never given. It is read in one place: the coach's word on a wrong move, when the
move played is that capture (app/why.js). As cards beside every such move, with a count of the ones found, it was
sent back: off the point for training, and not what was wanted (common tactics were: see app/tactics.js). */
const WN_PC = {p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen'};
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
    out = {q, lines: lines.slice(0, 3), g: w.g, t: w.t, fen};
  } catch(e){ out = null; }
  memo.set(idx, out); return out;
}
