/* Train: the tab that was Drill (the view keeps its old name, `drill`, as Home keeps `course`). Not a list of lines to
   pick from (that was sent back as an old copy of the Sandbox) but a place to work on your book:
   - the Train page: today's five, the spots the coach picks for you (where your slips come, where your games leave
     your book, your last game, what is due, new lines from lessons you have studied) and your openings, White's then
     Black's, each with how well you know its lines;
   - an opening opened: its tree, a spot at a time. The board at the spot, your book's move there with its reason, the
     other side's replies with how often each comes and how well you know what follows, the moves that led here, and
     Train from here;
   - a session: the branches from a spot, one after the other on the drill board, from memory. A move you have never
     played right, or keep slipping on, is shown before it is yours (the arrow and its reason), and its branch comes
     round again at the end with no help, as a branch you slip on does; the end says which held. Learn (every branch
     played along first) was sent back as slow and of no use for lines already known.
   What you know is read from the line records (Prog.rec). A session left half-way is kept with the progress (d.trs) and
   waits on the page until it is finished or a week has gone by. */
const TR_MAX = 8;           // branches in a session from a spot: the ones that need it most, in the tree's own order
const TR_PICK = 6;          // and in a session the coach picks
// Train's own records, which follow the account: the longest run of right moves in a session, the sessions finished and
// the perfect ones (every branch clean at the first go, no move shown). Each merges as the higher.
function tgMerge(o, r){
  if (!o.tg && !r.tg) return; const x = o.tg || {}, y = r.tg || {}, m = k => Math.max(x[k] || 0, y[k] || 0);
  o.tg = {c: m('c'), n: m('n'), p: m('p'), at: m('at')};
}
function tgXP(d){ return (((d && d.tg) || {}).p || 0) * XP.perfect; }
const TR_STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.5l-5.9 3.1 1.2-6.5L2.5 9.500l6.600-.9z"/></svg>';
const TR_CREST = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="cr" d="M12 2.4 19.6 5v6.300c0 4.600-3.100 8.400-7.600 10.300-4.500-1.900-7.600-5.700-7.600-10.300V5z"/><path class="cs" d="M12 7.300l1.500 3.100 3.400.5-2.500 2.400.6 3.400-3-1.600-3 1.600.6-3.400-2.500-2.400 3.400-.5z"/></svg>';
const Train = {
  // ---- the game in it. A run: right moves from memory in a row through a session (a move shown first is no part of
  // it; a slip ends it). Stars: what a branch was worth, three for a clean one. A crest: how much of an opening is solid.
  COMBO: 3, TIERS: [[1, 'master', 'Mastered'], [.8, 'gold', 'Gold'], [.5, 'silver', 'Silver'], [.25, 'bronze', 'Bronze']],
  rand: Math.random, FLOW: 950,
  rec(){ return (Prog.d && Prog.d.tg) || {}; },
  hit(D, first){ const T = S.trs; if (!T || !first) return; T.combo = (T.combo || 0) + 1; T.lost = 0; if (T.combo > (T.best || 0)) T.best = T.combo; T.pop = T.combo; },
  miss(D){ const T = S.trs; if (!T) return; T.lost = (T.combo || 0) >= this.COMBO ? T.combo : 0; T.combo = 0; T.pop = 0; },
  comboHTML(){
    const T = S.trs, c = (T && T.combo) || 0; if (!T) return '';
    if (c >= this.COMBO){ const pop = T.pop === c && !reduced; T.pop = 0; return `<span class="trncombo${pop ? ' pop' : ''}${c >= 10 ? ' hot' : ''}" aria-label="${c} right in a row">${FLAME}<b class="tnum">${c}</b></span>`; }
    if (T.lost){ const l = T.lost; T.lost = 0; return reduced ? '' : `<span class="trncombo lost" aria-hidden="true">${FLAME}<b class="tnum">${l}</b></span>`; }
    return '';
  },
  // a branch's stars: 3 clean; 2 when its slips gave little away (half a clean run's worth or more); else 1; none with a move shown
  stars(D){ return D.tn ? 0 : !D.mistakes ? 3 : D.grade && D.grade.g >= .5 ? 2 : 1; },
  starsHTML(n, cls = ''){ return `<span class="trnstars ${cls}" role="img" aria-label="${n} of 3 stars">${[1, 2, 3].map(k => `<i class="${k <= n ? 'on' : ''}" style="--k:${k}">${TR_STAR}</i>`).join('')}</span>`; },
  // an opening's crest: the share of its lines that are solid
  tier(t){ const sh = t.n ? t.solid / t.n : 0; return this.TIERS.find(x => sh >= x[0]) || null; },
  toNext(t){ const cur = this.tier(t), k = cur ? this.TIERS.indexOf(cur) - 1 : this.TIERS.length - 1; if (k < 0 || !t.n) return null; const nx = this.TIERS[k]; return [Math.max(1, Math.ceil(nx[0] * t.n - 1e-9) - t.solid), nx[2]]; },
  crestHTML(t, words){
    const T = this.tier(t), nx = this.toNext(t), tip = `${T ? T[2] : 'No crest yet'}${nx ? ` · ${plural(nx[0], 'more solid line')} to ${nx[1]}` : ''}`;
    return `<span class="trncrest ${T ? 't-' + T[1] : 't-none'}" role="img" aria-label="${esc(tip)}">${TR_CREST}</span>${words && T ? `<span class="trntier t-${T[1]}">${T[2]}</span>` : ''}`;
  },
  chaptersOf(ids){ const m = new Map(); for (const id of ids){ const c = lineChapter(id); if (c) (m.get(c) || m.set(c, []).get(c)).push(id); } return m; },
  tiersNow(s, chs){ const lines = bookLines(s), o = {}; for (const ch of chs){ const T = this.tier(this.tally(lines.filter(x => x.ch === ch).map(x => x.id))); o[ch] = T ? T[1] : ''; } return o; },

  // ---- what is known of a line: new, slipped (its last run had a slip), learning, solid (clean three times running)
  state(id){ const r = Prog.rec(id); if (!r) return 'new'; if (!r.box) return r.seen ? 'slip' : 'new'; return r.box >= 3 ? 'solid' : 'learn'; },
  due(id){ const r = Prog.rec(id); return !!r && r.due <= Date.now(); },
  tally(ids){ const t = {n: ids.length, new: 0, slip: 0, learn: 0, solid: 0, due: 0}; for (const id of ids){ t[this.state(id)]++; if (this.due(id)) t.due++; } return t; },
  // how much a line needs work: a slip, then due, then new, then still being learnt, then solid
  need(id){ const r = Prog.rec(id); if (!r) return 2; if (!r.box) return r.seen ? 4 : 2; return r.due <= Date.now() ? 3 : r.box < 3 ? 1 : 0; },

  // ---- the open book's tree
  through(j){ return (linesByNode.get(j) || []).filter(id => DRILLSET.has(id)); },
  mine(j){ return bookKids(j).find(c => isMine(N[c])); },
  theirs(j){ return j === undefined || j === null ? [] : bookKids(j).filter(c => !isMine(N[c])).sort((a, b) => (N[b].q || 0) - (N[a].q || 0)); },
  // where the branches that lead to a position part: the nearest position above it where the other side has a choice
  // in your book, no more than eight moves up (else the move before it), so a session meets the move in its place
  above(j, floor){
    let q = j;
    for (let k = 0; k < 16; k++){ const p = N[q].p; if (p === null || p === undefined || q === floor) break; if (!isMine(N[q]) && this.theirs(p).length > 1) return p; q = p; }
    const p = N[j].p; return p === null || p === undefined ? j : p;
  },
  // the branches from a spot in the tree's order: the likeliest reply first at every choice on the way down
  order(spot, ids){
    const key = id => { const n = LINES[id].n, out = []; for (let i = Math.max(0, n.indexOf(spot)) + 1; i < n.length; i++){ const c = n[i]; if (!isMine(N[c])) out.push(this.theirs(N[c].p).indexOf(c)); } return out; };
    const K = new Map(ids.map(id => [id, key(id)])); return ids.slice().sort((a, b) => cmpArr(K.get(a), K.get(b)));
  },
  // the lines a session takes from a spot: those through `focus` first (the move it is about), then the ones that need
  // it most, the likeliest first; then in the tree's order
  pick(spot, max, focus){
    const ids = this.through(spot), on = new Set(focus !== undefined ? this.through(focus) : []);
    const by = ids.slice().sort((a, b) => (on.has(b) - on.has(a)) || (this.need(b) - this.need(a)) || (lineReach(b) - lineReach(a)));
    return this.order(spot, by.slice(0, max));
  },
  // the deepest position every one of these lines goes through
  meet(ids){ if (!ids.length) return 0; const ns = ids.map(id => LINES[id].n); let k = 0; while (ns.every(n => n[k] !== undefined && n[k] === ns[0][k])) k++; return ns[0][Math.max(0, k - 1)]; },
  branchName(id){ const l = LINES[id], L = lessonOf(id); return l.main && L ? L.title : l.title; },
  chapterAt(j){ for (const C of DATA.chapters) for (const r of (C.roots || [])){ let i = j; while (i !== null && i !== undefined){ if (i === r) return C; i = N[i].p; } } return null; },
  // the words for a move that is not in the book, from the position it was played in
  wordsAt(j, uci){
    const ch = new Chess(); let prev = null; for (const i of pathTo(j).slice(1)) prev = ch.move(uciObj(N[i].u));
    const mv = ch.move(uciObj(uci)); if (!mv) return 'another move'; ch.undo(); return moveWords(ch, mv, prev);
  },
  pic(j, arrows){ return `<div class="thumb">${boardSVG(N[j].f, {mini: true, coords: false, flip: FLIP, arrows: arrows || []})}</div>`; },

  // ---- the Train page
  // At most three spots, from what the record and the games say, the freshest first and no two alike at one spot.
  forYou(){
    const C = [], add = c => { if (c && c.ids.length) C.push(c); };
    for (const s of ['w', 'b']) withBook(s, () => {
      // where slips come: the positions of the moves the line records say were missed, while they still need work
      const at = new Map();
      for (const id of DRILLABLE){ const r = Prog.rec(id); if (!r || !r.sl || r.box >= 3) continue;
        for (const [i, c] of Object.entries(r.sl)){ const m = LINES[id].n[+i]; if (m === undefined || !isMine(N[m])) continue; const P = N[m].p; if (P === null || P === undefined) continue;
          const e = at.get(P) || {P, m, n: 0, w: 0, last: 0}; e.n += c; e.w += c * (r.box ? 1 : 2); e.last = Math.max(e.last, r.last || 0); at.set(P, e); } }
      for (const e of at.values()){ const spot = this.above(e.P), name = Openings.ofNode(e.P);
        add({kind: 'slip', s, spot, focus: e.m, at: e.P, ids: this.pick(spot, TR_PICK, e.m), rank: 1 + 1 / (1 + e.w), when: e.last,
          kick: 'Where you slip', title: name ? nameParts(name).pop() : this.branchName(this.through(e.m)[0]), why: `${e.n === 1 ? 'A slip' : e.n + ' slips'} on ${lc(N[e.m].l)}`, arrows: [N[e.m].u.slice(0, 4) + 'g']}); }
      // due for review: the opening with the most lines due, from where they all meet
      const due = DRILLABLE.filter(id => this.due(id)), byCh = {};
      for (const id of due){ const L = lessonOf(id), Ch = L && chapterOf(L); if (Ch) (byCh[Ch.id] = byCh[Ch.id] || []).push(id); }
      const top = Object.entries(byCh).sort((a, b) => b[1].length - a[1].length)[0];
      if (top){ const ids = this.order(0, top[1].sort((a, b) => lineReach(b) - lineReach(a)).slice(0, TR_MAX)), spot = this.meet(ids);
        add({kind: 'due', s, spot, at: spot, ids, rank: 4, when: 0, kick: 'Due for review', title: CHAPTERS[top[0]].name, why: `${plural(top[1].length, 'line')} due`}); }
      // new lines from a lesson already studied: the lesson with the most, from where its new lines meet
      const fresh = {}; for (const id of DRILLABLE){ if (Prog.rec(id)) continue; const L = lessonOf(id); if (L && lessonSeen(s, L.id)) (fresh[L.id] = fresh[L.id] || []).push(id); }
      const fl = Object.entries(fresh).sort((a, b) => b[1].length - a[1].length)[0];
      if (fl){ const ids = this.order(0, fl[1].sort((a, b) => lineReach(b) - lineReach(a)).slice(0, TR_PICK)), spot = this.meet(ids);
        add({kind: 'new', s, spot, at: spot, ids, rank: 5, when: 0, kick: 'New lines', title: LESSONS[fl[0]].title, why: `${plural(fl[1].length, 'line')} from a lesson you studied`}); }
    });
    // where your games leave your book: the places your own move left it in two games or more
    let T = null; try { T = typeof Dash !== 'undefined' ? Dash.fold('all') : null; } catch(e){}
    for (const L of ((T && T.leaks) || []).filter(L => L.n >= 2).slice(0, 3)) withBook(L.side, () => {
      if (!N[L.node]) return; const bk = this.mine(L.node); if (bk === undefined) return; const spot = this.above(L.node);
      add({kind: 'games', s: L.side, spot, focus: bk, at: L.node, ids: this.pick(spot, TR_PICK, bk), rank: 2 + 1 / (1 + L.n), when: 0,
        kick: 'From your games', title: (n => n ? nameParts(n).pop() : 'Your book')(Openings.ofNode(L.node)), why: `${plural(L.n, 'game')}: you played ${lc(this.wordsAt(L.node, L.uci))}`, arrows: [L.uci.slice(0, 4) + 'r', N[bk].u.slice(0, 4) + 'g']});
    });
    // your last game, where your own move left the book (until its line is drilled clean)
    const R = typeof Review !== 'undefined' && Review.on() ? Review.left()[0] : null, B = R && Review.bookLine(R);
    if (B) withBook(R.me, () => { const P = N[B.bk].p; if (P === null || P === undefined) return; const spot = this.above(P), w = Review.leftWords(R);
      add({kind: 'last', s: R.me, spot, focus: B.bk, at: P, ids: this.pick(spot, TR_PICK, B.bk), rank: 0, when: R.added || 0, rv: R.id,
        kick: 'Your last game', title: (n => n ? nameParts(n).pop() : 'Your book')(Openings.ofNode(P)), why: w[0], arrows: [N[B.bk].u.slice(0, 4) + 'g']}); });
    C.sort((a, b) => a.rank - b.rank || b.when - a.when);
    // a session left half-way comes first, whatever has been read since, until it is finished or a week has gone by
    const out = this.waiting().slice(0, 1).map(e => ({kind: 'cont', key: e.key, s: e.s, spot: e.spot, at: e.spot, ids: e.ids.slice(e.k), k: e.k, of: e.ids.length, kick: 'Carry on',
      title: e.title || withBook(e.s, () => this.branchName(e.ids[e.k])), why: `Branch ${e.k + 1} of ${e.ids.length} · left ${this.ago(e.t)}`, arrows: []})), seen = new Set(out.map(c => c.s + ':' + c.spot)), kinds = {};
    for (const c of C){ const k = c.s + ':' + c.spot; if (seen.has(k) || (kinds[c.kind] || 0) >= 2) continue; seen.add(k); kinds[c.kind] = (kinds[c.kind] || 0) + 1; out.push(c); if (out.length === 3) break; }
    // nothing to go on yet: the first opening of your book, from its start
    if (!out.length) for (const s of ['w', 'b']){ if (out.length) break; withBook(s, () => {
      for (const Ch of DATA.chapters){ const r = (Ch.roots || [])[0]; if (r === undefined) continue;
        const ids = this.pick(r, TR_PICK); if (ids.length){ out.push({kind: 'start', s, spot: r, at: r, ids, kick: 'Start here', title: Ch.name, why: Ch === DATA.chapters[0] && s === 'w' ? 'The first opening of your book' : 'The first opening you have on', arrows: []}); break; } } }); }
    return out;
  },
  // ---- how long a session takes. Each branch is your moves from the spot at your pace from memory, slower for a line
  // that is new or slipped and quicker for a solid one; a move shown before it is yours costs the reading of its card
  // (the pace kept as w) and its branch a second round at the end; a branch you are likely to slip on costs the coach's
  // word and its second round; and a few seconds between branches. The paces start from these and become the player's
  // own as sessions are timed (kept on this device: a measure of the device's player, not progress).
  PACE_S: {w: 6.5, m: 3.2},
  pace(){ try { const p = JSON.parse(localStorage.getItem('playbook-pace') || 'null'); if (p && p.w > 0 && p.m > 0) return p; } catch(e){} return Object.assign({}, this.PACE_S); },
  timed(kind, secs, moves){
    if (!moves || secs <= 0) return; const per = secs / moves; if (per > 40) return;      // walked away: not a pace
    const p = this.pace(), k = kind === 'watch' ? 'w' : 'm', lo = k === 'w' ? 2 : 1.2, hi = k === 'w' ? 20 : 12;
    p[k] = Math.round((p[k] * .7 + Math.max(lo, Math.min(hi, per)) * .3) * 100) / 100;
    try { localStorage.setItem('playbook-pace', JSON.stringify(p)); } catch(e){}
  },
  // (the card's own book must be on the page: its lines' moves are read from it)
  secs(ids, spot){
    const P = this.pace(), T = {ids, spot}; let t = 0;
    for (let k = 0; k < ids.length; k++){
      const id = ids[k], n = LINES[id].n, s0 = this.s0Of(T, k), m = n.slice(s0 + 1).filter(i => isMine(N[i])).length, st = this.state(id), sh = this.teach(id, s0).size;
      const mem = m * P.m * {new: 1.35, slip: 1.2, learn: 1, solid: .75}[st], miss = sh ? 0 : {new: .5, slip: .45, learn: .2, solid: .06}[st];
      t += 3 + mem + sh * P.w + (sh ? 3 + m * P.m : 0) + miss * (14 + mem);
    }
    return t;
  },
  timeWords(t){ return t < 45 ? 'under a minute' : `about ${Math.max(1, Math.round(t / 60))} min`; },
  // how well a set of lines is known: one bar, the numbers in words beside it
  sayOf(t){ return [['solid', 'solid'], ['learn', 'learning'], ['slip', 'slipped'], ['new', 'new']].filter(([k]) => t[k]).map(([k, w]) => `${t[k]} ${w}`).join(' · '); },
  // the records Train keeps, over the openings' list: the longest run, the perfect sessions, the crests
  shelfHTML(){
    const g = this.rec(); let ops = 0, have = 0; const cr = {bronze: 0, silver: 0, gold: 0, master: 0};
    for (const s of ['w', 'b']){ if (!BOOKS[s]) continue; const by = {}; for (const x of bookLines(s)) (by[x.ch] = by[x.ch] || []).push(x.id);
      for (const ch in by){ ops++; const T = this.tier(this.tally(by[ch])); if (T){ cr[T[1]]++; have++; } } }
    const best = cr.master ? 'master' : cr.gold ? 'gold' : cr.silver ? 'silver' : cr.bronze ? 'bronze' : 'none';
    const tile = (cls, pic, num, word) => `<span class="trnsh ${cls}"><i aria-hidden="true">${pic}</i><span><b class="tnum">${num}</b><em>${word}</em></span></span>`;
    return `<div class="trnshelf" role="group" aria-label="Your Train records">${tile('run', FLAME, g.c || 0, 'right moves in a row, your best')}${tile('star', TR_STAR, g.p || 0, g.p === 1 ? 'perfect session' : 'perfect sessions')}${tile('crest', `<span class="trncrest t-${best}">${TR_CREST}</span>`, `${have}<small>/ ${ops}</small>`, 'openings with a crest')}</div>`;
  },
  meterHTML(t, words){
    const seg = [['solid', 'solid'], ['learn', 'learning'], ['slip', 'slipped'], ['new', 'new']].filter(([k]) => t[k]);
    const say = this.sayOf(t);
    return `<span class="trnmeter" role="img" aria-label="${say}">${seg.map(([k]) => `<i class="m-${k}" style="flex:${t[k]}"></i>`).join('')}</span>${words ? `<span class="trnsay">${say}</span>` : ''}`;
  },
  // a spot to train: what it is, why, how well its branches are known and how long they take. The first one leads the
  // page (hero): the same card at the size of a page's one action, with its button
  cardHTML(c, k, hero){
    const t = this.tally(c.ids);
    return `<button type="button" class="trncard ${hero ? 'trnhero' : ''} k-${c.kind}" data-trsug="${k}" data-bk="${c.s}">${withBook(c.s, () => this.pic(c.at !== undefined ? c.at : c.spot, c.arrows))}
      <span class="trncx"><span class="kicker">${esc(c.kick)}</span><b class="trnt">${esc(c.title)}</b><span class="trnwhy">${esc(c.why)}</span>
        <span class="trnmeta">${this.meterHTML(t)}<span class="trngo">${c.kind === 'cont' ? 'Carry on' : `${c.ids.length} ${c.ids.length === 1 ? 'branch' : 'branches'}`}<i aria-hidden="true">›</i></span></span>
        <span class="trntime">${PIC.clock || ''}${this.timeWords(withBook(c.s, () => this.secs(c.ids, c.spot)))}${c.kind === 'cont' ? ' left' : ''}</span>
        ${hero ? `<span class="btn big primary trnhbtn">${c.kind === 'cont' ? 'Carry on' : 'Train it'}</span>` : ''}</span></button>${c.kind === 'cont' ? `<button type="button" class="trndrop" data-trdrop="${c.key}" aria-label="Drop this session">×</button>` : ''}`;
  },
  /* ---- the openings that need you most, marked in Your openings. What spaced repetition says to study first is what
     you are about to forget; what opening coaches say to study first is what you meet most. So an opening weighs by the
     part of your games with that colour it holds that you would not get through from memory today: each line counts by
     how often a game goes down it (the other side's moves as players play them) times what is not known of it (the
     ratings' model: its box, faded once it is overdue). On top of that, where your own games say so: how you score in
     the opening against how you score with that colour (from ten games, drawn toward your average so a few games don't
     decide it), and the places your own move left your book there. The two that weigh most are marked Train this, with
     the reason that weighs most for each. */
  weak(){
    const now = Date.now(), out = [];
    let T = null; try { T = typeof Dash !== 'undefined' ? Dash.fold('all') : null; } catch(e){}
    const sc = t => t && t[0] ? (t[1] + t[3] / 2) / t[0] : null;
    for (const s of ['w', 'b']) withBook(s, () => {
      // (an opening's share of your games is read over the whole book, whatever is switched off: Lines)
      const by = {}, all = {}; let W = 0;
      for (const x of bookLines(s)) (by[x.ch] = by[x.ch] || []).push([x.id, Math.max(lineReach(x.id), .0005)]);
      for (const x of Lines.tree(s).T) for (const l of Lines.linesOf(x)){ const w = Math.max(lineReach(l.id), .0005); W += w; all[x.C.id] = (all[x.C.id] || 0) + w; }
      const avg = T && T.col ? sc(T.col[s]) : null;
      for (const ch in by){
        if (!CHAPTERS[ch] || !(CHAPTERS[ch].roots || []).length) continue;
        let w = 0, gap = 0; const st = {new: 0, slip: 0, due: 0, n: by[ch].length};
        for (const [id, lw] of by[ch]){ w += lw; gap += lw * (1 - Rating.know(Prog.rec(id), now)); const k = this.state(id); if (k === 'new') st.new++; else if (k === 'slip') st.slip++; if (this.due(id)) st.due++; }
        const miss = W ? gap / W : 0, share = W ? (all[ch] || w) / W : 0, rec = T && T.ch ? T.ch[s + ':' + ch] : null, n = rec ? rec[0] : 0;
        const adj = avg !== null && n >= 10 ? (rec[1] + rec[3] / 2 + 10 * avg) / (n + 10) : null, low = adj !== null ? Math.max(0, avg - adj) : 0;
        const leak = ((T && T.leaks) || []).filter(L => L.side === s && L.n >= 2 && this.chapterAt(L.node) === CHAPTERS[ch]).reduce((a, L) => a + L.n, 0);
        const pts = miss * 100 + low * 60 + Math.min(4, leak) * 1.5;
        // the reason: what weighs most
        const part = [miss * 100, low * 60, Math.min(4, leak) * 1.5], top = part.indexOf(Math.max(...part));
        const know = st.slip ? `${st.slip} slipped` : st.due ? `${st.due} due` : st.new ? `${st.new} new` : 'fading';
        const why = top === 1 ? `you score ${Math.round(sc(rec) * 100)}% here, ${Math.round(avg * 100)}% with ${s === 'w' ? 'White' : 'Black'}` : top === 2 ? `your games leave your book here ${leak === 1 ? 'once' : leak + ' times'}` : `${oneIn(share)} · ${know}`;
        out.push({s, ch, pts, miss, share, why});
      }
    });
    out.sort((a, b) => b.pts - a.pts);
    // marked: the two that weigh most, if they weigh enough to say so (a few points of your games, or a score well under)
    const hot = out.filter(o => o.pts >= 2.5).slice(0, 2);
    return {all: out, hot: new Map(hot.map((o, k) => [o.s + ':' + o.ch, Object.assign({k}, o)]))};
  },
  bookHTML(s, W){
    return withBook(s, () => {
      const lines = bookLines(s), rows = DATA.chapters.map(Ch => { const ids = lines.filter(x => x.ch === Ch.id).map(x => x.id); if (!ids.length || !(Ch.roots || []).length) return '';
        const t = this.tally(ids), h = W && W.hot.get(s + ':' + Ch.id);
        return `<button type="button" class="trnrow ${h ? 'hot' : ''}" data-trch="${s}:${Ch.id}">${h ? `<span class="trnhot"><b>Train this</b>${esc(h.why)}</span>` : ''}<span class="trnn">${this.crestHTML(t)}<b>${esc(Ch.name)}</b>${(T => T ? `<span class="trntier t-${T[1]}">${T[2]}</span>` : '')(this.tier(t))}${t.due ? `<i class="due now">${t.due} due</i>` : ''}<i class="trnchev" aria-hidden="true">›</i></span>${this.meterHTML(t)}<span class="trnfoot"><span class="trnsay">${this.sayOf(t)}</span></span></button>`; }).join('');
      const off = Lines.dark(s).length;
      return rows || off ? `<div class="trnbook" data-bk="${s}">${colHead(s)}${rows}${off ? `<button type="button" class="trnoff" data-book="drill">${plural(off, 'opening')} off</button>` : ''}</div>` : '';
    });
  },
  renderHome(){
    this.cards = this.forYou();
    // the spots the review of the last games has to drill (the other side's new move, the first costly move), besides
    // the one a card already has: they are drilled from Your games
    const RV = typeof Review !== 'undefined' && Review.on() ? Review.list().filter(R => Review.todo(R)) : [], card = this.cards.find(c => c.rv);
    const rvn = RV.reduce((a, R) => { const d = R.d || {}; return a + ((R.by === 'opp' || (R.by === 'me' && !(card && card.rv === R.id))) && !(d.o && d.o[1]) ? 1 : 0) + (R.mk && !(d.m && d.m[1]) ? 1 : 0); }, 0);
    const W = this.weak();
    view.innerHTML = `<div class="trnpage">
      ${typeof Tac !== 'undefined' ? Tac.segHTML('lines') : ''}
      <div class="trntop ${this.cards.length ? '' : 'nohero'}">${this.cards.length ? `<div class="trncell trnhcell">${this.cardHTML(this.cards[0], 0, true)}</div>` : ''}<div class="trnside">${todayHTML()}${Rating.cardHTML('o')}</div></div>
      <div class="trnbk">${Lines.chipHTML('drill')}</div>
      ${this.cards.length > 1 || rvn ? `<section class="trnsec" aria-label="For you"><p class="kicker">More for you</p>${this.cards.length > 1 ? `<div class="trncards">${this.cards.slice(1).map((c, k) => `<div class="trncell">${this.cardHTML(c, k + 1)}</div>`).join('')}</div>` : ''}
        ${rvn ? `<button type="button" class="trnrv" id="trRv"><span><b>Your last games</b> · ${plural(rvn, 'spot')} to drill</span><i class="trnchev" aria-hidden="true">›</i></button>` : ''}</section>` : ''}
      ${Lines.total()[0] ? `<section class="trnsec" aria-label="Your openings"><p class="kicker">Your openings</p>${this.shelfHTML()}<div class="trnbooks">${this.bookHTML('w', W)}${this.bookHTML('b', W)}</div></section>` : ''}</div>`;
    const dg = document.getElementById('dailyGo'); if (dg) dg.onclick = dailyGo;
    if (typeof Tac !== 'undefined') Tac.wireSeg();
    view.querySelectorAll('[data-trsug]').forEach(b => b.onclick = () => { const c = this.cards[+b.dataset.trsug]; if (!c) return; if (c.kind === 'cont') return this.resume(c.key); this.start(Object.assign({from: 'home', title: c.title}, c)); });
    view.querySelectorAll('[data-trdrop]').forEach(b => b.onclick = () => { this.drop(b.dataset.trdrop); this.renderHome(); });
    view.querySelectorAll('[data-trch]').forEach(b => b.onclick = () => { const [s, ch] = b.dataset.trch.split(':'); this.openChapter(s, ch); });
    const rv = document.getElementById('trRv'); if (rv) rv.onclick = () => { S.gseg = 'games'; go('games'); };
  },

  // ---- an opening opened: a spot at a time
  openChapter(s, ch){ useSide(s); const Ch = CHAPTERS[ch]; if (!Ch || !(Ch.roots || []).length) return; this.openAt(s, Ch.roots[0], ch); },
  openAt(s, j, ch){
    if (s !== SIDE) useSide(s);
    const Ch = ch ? CHAPTERS[ch] : this.chapterAt(j);
    S.tr = {s, at: j, ch: Ch ? Ch.id : null}; S.trs = null; S.drill = S.drillState = null;
    if (S.view !== 'drill'){ S.view = 'drill'; render(); setHash(); pageTo(0); } else { render(); setHash(); }
  },
  // a step back up the tree: to the position before the other side's last choice (never above the opening's start)
  up(){ const X = S.tr, Ch = CHAPTERS[X.ch], root = Ch ? Ch.roots[0] : 0, path = pathTo(X.at), k = Math.max(0, path.indexOf(root)); if (path.length - 1 <= k) return;
    this.openAt(X.s, path[Math.max(k, path.length - 3)], X.ch); },
  renderTree(){
    const X = S.tr; if (X.s !== SIDE) useSide(X.s);
    const at = X.at, Ch = CHAPTERS[X.ch] || this.chapterAt(at), root = Ch ? Ch.roots[0] : 0, my = myTurnAt(at), mv = my ? this.mine(at) : undefined;
    const reps = this.theirs(my ? mv : at), ids = this.through(at), t = this.tally(ids), name = Openings.ofNode(at);
    const path = pathTo(at), k0 = Math.max(0, path.indexOf(root)), steps = path.slice(k0 + 1), last = N[at].u;
    const say = mv !== undefined ? sayAfter(walkNote(moveWhy(mv, 1)[0], 2), N[mv].l) : '';
    const rep = c => { const tt = this.tally(this.through(c)), nm = (x => x && sayNorm(x) !== sayNorm(N[c].l) ? x : '')(nameStart(c));      // (no chip that only says the label again)
      return `<button type="button" class="trnrep" data-trgo="${c}"><span class="trnpc">${pieceIcon(N[c].pc, N[c].w === 1)}</span>
        <span class="trnl"><b>${esc(N[c].l)}</b>${nm ? `<span class="chip named">${esc(nm)}</span>` : ''}<span class="trnsub">${tt.n ? plural(tt.n, 'line') : 'off'}</span></span>
        <span class="trnpct tnum">${N[c].q ? pctTxt(N[c].q) : ''}</span>${this.meterHTML(tt)}<i class="trnchev" aria-hidden="true">›</i></button>`; };
    const end = !reps.length && mv === undefined;
    const pl = end ? (id => id ? planOf(id) : null)(ids.find(id => LINES[id].n[LINES[id].n.length - 1] === at)) : null;
    const many = ids.length > TR_MAX, wait = this.waiting().find(e => e.s === X.s && e.spot === at);
    const timeline = steps.length ? `<div class="trnway"><p class="kicker">The moves here</p><ol class="timeline">${[root].concat(steps).map((j, i) => { if (!i) return `<li><button class="trow trnroot ${at === root ? 'cur' : ''}" data-trgo="${root}"><span class="lbl">${esc(Ch ? Ch.name : 'The start')}</span></button></li>`;
      const nd = N[j], no = Math.floor((ply(j) - 1) / 2) + 1; return `<li><button class="trow ${nd.w === ME ? 'you' : 'blk'} ${j === at ? 'cur' : ''}" data-trgo="${j}"><span class="n">${no}${nd.w ? '' : '…'}</span>${pieceIcon(nd.pc, nd.w === 1)}<span class="lbl">${esc(nd.l)}</span></button></li>`; }).join('')}</ol></div>` : '';
    view.innerHTML = `<div class="sgrid hasup trntree">
      <div class="upbar">${upBtn('Train', 'id="trUp"', esc(Ch ? Ch.name : ''))}</div>
      <div class="bcol"><div class="board" id="trb">${this.boardHTML(at, mv)}</div>
        <div class="controls"><button class="ctl" id="trTop" aria-label="The opening's first position" data-key="Home" ${at === root ? 'disabled' : ''}>${ICO.first}</button><button class="ctl" id="trBk" aria-label="Back up the tree" data-key="←" ${at === root ? 'disabled' : ''}>${ICO.prev}</button>${ids.length ? `<button class="btn primary trncta" type="button" id="trGo2">${wait ? `Carry on · ${wait.k + 1} of ${wait.ids.length}` : 'Train from here'}</button>` : ''}</div></div>
      <div class="ccol">
        <div class="dpanel trnhere">${opnHTML(name) || `<h3>${esc(Ch ? Ch.name : '')}</h3>`}
          ${ids.length ? `<div class="trnfrom"><p class="trnfh"><b>${plural(ids.length, 'line')} from here</b>${t.due ? `<i class="due now">${t.due} due</i>` : ''}</p>${this.meterHTML(t, true)}
            <div class="lesson-actions">${wait ? `<button class="btn primary" id="trCont" data-key="${wait.key}">Carry on · branch ${wait.k + 1} of ${wait.ids.length}</button><button class="btn" id="trTest">Start again</button>` : '<button class="btn primary" id="trTest">Train from here</button>'}</div>
            ${many ? `<p class="trnnote">The ${TR_MAX} that need it most.</p>` : ''}</div>`
            : (linesByNode.get(at) || []).some(id => DATA.drillAllSet.has(id)) ? `<div class="trnfrom"><p class="trnfh"><b>Switched off</b></p><div class="lesson-actions"><button class="btn" data-book="drill">Your book</button></div></div>` : ''}</div>
        ${mv !== undefined ? `<div class="trnmine"><p class="kicker">Your book here</p><p class="trnmv">${pieceIcon(N[mv].pc, N[mv].w === 1)}<b>${esc(N[mv].l)}</b></p>${say ? `<p class="trnsay2">${esc(say)}</p>` : ''}</div>` : ''}
        ${reps.length ? `<div class="trnreps"><p class="kicker">${mv !== undefined ? `Then ${OPP} plays` : `${OPP} plays`}</p>${reps.map(rep).join('')}</div>` : ''}
        ${typeof Tac !== 'undefined' ? Tac.hereHTML(X.s, at, mv) : ''}
        ${end ? `<div class="dpanel"><p class="trnend">Your book ends here.</p></div>${planCardHTML(pl)}` : ''}
        ${timeline}
      </div></div>`;
    this.wireTree(at, mv); if (typeof Tac !== 'undefined') Tac.wireHere();
  },
  boardHTML(at, mv, extra){ const u = N[at].u, ar = []; if (mv !== undefined) ar.push(N[mv].u.slice(0, 4) + 'g'); if (extra) ar.push(extra);
    return boardSVG(N[at].f, {coords: true, flip: FLIP, arrows: ar, last: u ? [u.slice(0, 2), u.slice(2, 4)] : null, aria: 'The spot in your book'}); },
  wireTree(at, mv){
    const X = S.tr, b = document.getElementById('trb');
    document.getElementById('trUp').onclick = () => { Nav.back = performance.now(); S.tr = null; render(); setHash(); };
    const top = document.getElementById('trTop'); if (top) top.onclick = () => { const Ch = CHAPTERS[X.ch]; if (Ch) this.openAt(X.s, Ch.roots[0], X.ch); };
    const bk = document.getElementById('trBk'); if (bk) bk.onclick = () => this.up();
    const g2 = document.getElementById('trGo2'); if (g2) g2.onclick = () => { const c = document.getElementById('trCont') || document.getElementById('trTest'); if (c) c.click(); };      // (a phone: the page's one action, beside the steps under the board)
    view.querySelectorAll('[data-trgo]').forEach(e => { e.onclick = () => this.openAt(X.s, +e.dataset.trgo, X.ch);
      // a reply under the pointer is drawn on the board, in blue
      if (e.classList.contains('trnrep')){ const c = +e.dataset.trgo, show = on => { if (b) b.innerHTML = this.boardHTML(at, mv, on ? N[c].u.slice(0, 4) + 'b' : null); };
        e.onmouseenter = () => show(true); e.onmouseleave = () => show(false); e.onfocus = () => show(true); e.onblur = () => show(false); } });
    const go = () => { const ids = this.pick(at, TR_MAX); if (ids.length) this.start({s: X.s, spot: at, ids, from: 'tree', title: (n => n ? nameParts(n).pop() : '')(Openings.ofNode(at))}); };
    const m = document.getElementById('trTest'); if (m) m.onclick = () => { const w = this.waiting().find(e => e.s === X.s && e.spot === at); if (w) this.drop(w.key); go(); };
    const c = document.getElementById('trCont'); if (c) c.onclick = () => this.resume(c.dataset.key);
  },
  render(){ if (S.tr && S.tr.at !== undefined && BOOKS[S.tr.s]){ S.tac = null; return this.renderTree(); } S.tr = null; if (S.tac && typeof Tac !== 'undefined') return Tac.render(); this.renderHome(); },
  // the place's address: the tab, or an opening's spot by the moves that reach it (node numbers change with a build)
  token(){ const X = S.tr; if (!X) return 'drill'; return withBook(X.s, () => ['drill', X.s].concat(pathTo(X.at).slice(1).map(i => N[i].u)).join('.')); },
  // and back: the spot an address names, if the book still has it
  fromToken(h){
    const p = h.split('.'); if (p[0] !== 'drill' || !BOOKS[p[1]]) return false;
    return withBook(p[1], () => { let j = 0; for (const u of p.slice(2)){ const c = (N[j].k || []).find(x => N[x].u === u); if (c === undefined) return false; j = c; }
      S.tr = {s: p[1], at: j, ch: (this.chapterAt(j) || {}).id || null}; return true; });
  },

  // ---- a session: the branches from a spot, one after the other, from memory. Where you need it, and only there, a move
  // is shown before it is yours to play: one you have never played right (in any line, or in a unit's step played from
  // memory: nothing to recall yet) and one you keep slipping on (two slips or more, the last of them more recent than any
  // line through it clean three times running), with the arrow and its reason, at the game's own pace. A branch that had such a move is not
  // counted that time and comes round again at the end with no help; so does a branch you slip on. The session is kept
  // with the progress (d.trs) as it goes, so one left half-way waits on Train's page, on every device, until it is
  // finished or a week has gone by.
  HOLD: 7 * 864e5,
  known(){
    // the moves of yours played right in a unit's step from memory (a step's own record, not a line's)
    const k = `${Prog.d.updated || 0}:${Rating._v || 0}`; if (this._kn && this._kn.k === k) return this._kn.s;
    const set = new Set();
    try { for (const U of Object.values(UNIT)){ if (!U.walk || !U.walk.length) continue; const p = up(U.id); U.walk.forEach((w, n) => { if (p['d' + n]) for (const i of walkNodes(w)) set.add(i); }); } } catch(e){}
    this._kn = {k, s: set}; return set;
  },
  teach(id, s0){
    const n = LINES[id].n, out = new Map(), K = this.known();
    for (let i = s0 + 1; i < n.length; i++){ const m = n[i]; if (!isMine(N[m])) continue;
      let played = K.has(m), slips = 0, slipAt = 0, solidAt = 0;
      for (const L of (linesByNode.get(m) || [])){ const r = Prog.rec(L); if (!r || !r.seen) continue; const sl = (r.sl && r.sl[LINES[L].n.indexOf(m)]) || 0;
        slips += sl; if (r.seen > sl) played = true;
        if (sl && !r.box) slipAt = Math.max(slipAt, r.last || 1);            // a line whose last run slipped, with slips here
        if ((r.box || 0) >= 3) solidAt = Math.max(solidAt, r.last || 1); }    // a line through here clean three times running
      if (!played) out.set(m, 'new'); else if (slips >= 2 && slipAt > solidAt) out.set(m, 'slip');
    }
    return out;
  },
  hash(t){ let h = 2166136261; for (let i = 0; i < t.length; i++){ h ^= t.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); },
  pathOf(s, j){ return withBook(s, () => pathTo(j).slice(1).map(i => N[i].u).join('.')); },
  nodeAt(s, path){ return withBook(s, () => { let j = 0; for (const u of (path ? path.split('.') : [])){ const c = (N[j].k || []).find(x => N[x].u === u); if (c === undefined) return null; j = c; } return j; }); },
  start(o){
    if (o.s !== SIDE) useSide(o.s);
    if (o.from === 'tree') S.tr = {s: o.s, at: o.spot, ch: (S.tr && S.tr.ch) || (this.chapterAt(o.spot) || {}).id || null}; else S.tr = null;
    const path = this.pathOf(o.s, o.spot);
    // branches that are known come in a shuffled order (which one is next can only be read off the board); a session
    // with new ones keeps the tree's order, the likeliest answer first
    if (!o.kept && !window.__steady && o.ids.length > 2 && o.ids.filter(id => ['solid', 'learn'].includes(this.state(id))).length >= o.ids.length * .6){ const a = o.ids.slice(); for (let i = a.length - 1; i > 0; i--){ const j = Math.floor(this.rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
      // (a line another one goes on from is played before it: after it, it would have nothing left to ask)
      const pre = (x, y) => { const m = LINES[x].n, n = LINES[y].n; return m.length < n.length && m.every((v, i) => n[i] === v); };
      for (let i = 1; i < a.length; i++){ const j = a.findIndex((y, k) => k < i && pre(a[i], y)); if (j >= 0){ const [x] = a.splice(i, 1); a.splice(j, 0, x); } }
      o = Object.assign({}, o, {ids: a}); }
    S.trs = {key: o.s + ':' + this.hash(path + '|' + o.ids.slice().sort().join(',')), s: o.s, spot: o.spot, path, ids: o.ids.slice(), k: 0, res: {}, out: [], back: {}, from: o.from || 'home', title: o.title || '', rv: o.rv || null, r0: Rating.now().o, t0: Date.now()};
    S.trs.tier0 = this.tiersNow(o.s, [...this.chaptersOf(o.ids).keys()]);
    this.run();
  },
  // where a branch starts: at the spot, or further down where it parts from the branches this session has already had.
  // The moves they share were asked with the first of them, so a move is asked once; the board plays them in (Past) and
  // the first thing to answer is the other side's new move. A branch that would have nothing left to ask starts at the
  // spot; one that comes round again starts where it did.
  s0Of(T, k){
    const id = T.ids[k], n = LINES[id].n, base = Math.max(0, n.indexOf(T.spot)), first = T.ids.indexOf(id);
    if (first < k) return this.s0Of(T, first);
    let s0 = base;
    for (let j = 0; j < k; j++){ const m = LINES[T.ids[j]].n; let c = 0; while (c < n.length && c < m.length && n[c] === m[c]) c++; s0 = Math.max(s0, c - 1); }
    return n.slice(s0 + 1).some(i => isMine(N[i])) ? s0 : base;
  },
  // the other side's move a branch opens with, when the branches before it went another way from the same position
  devOf(T, k, s0){
    const n = LINES[T.ids[k]].n, c = n[s0 + 1]; if (c === undefined || isMine(N[c]) || !k) return null;
    const was = [...new Set(T.ids.slice(0, k).map(x => LINES[x].n).filter(m => m[s0] === n[s0] && m[s0 + 1] !== undefined && m[s0 + 1] !== c).map(m => m[s0 + 1]))];
    return was.length ? {now: c, was} : null;
  },
  run(){
    const T = S.trs, id = T.ids[T.k], s0 = this.s0Of(T, T.k), again = T.ids.indexOf(id) < T.k;
    S.drill = S.drillState = {kind: 'line', side: SIDE, tr: true, guided: false, id, i: s0, s0, mistakes: 0, tries: 0, sel: null, busy: false, msg: '', state: 'play', hint: null, flash: null, unit: null, daily: false, said: null, tour: false, rv: T.rv,
      teach: again ? new Map() : this.teach(id, s0), taught: null, tn: 0, t0: Date.now(), dev: again ? null : this.devOf(T, T.k, s0), again, leadFrom: T.k > 0 && s0 > Math.max(0, LINES[id].n.indexOf(T.spot)) ? Math.max(0, s0 - 2) : 0};
    Why.warm(); this.keep(T.k);
    S.view = 'drill'; render(); setHash(); pageTo(0, reduced ? 'auto' : 'smooth');
    setTimeout(drillAdvance, PACE.start);
  },
  // a branch is over: counted as any line played from memory is, unless a move was shown in it (then it comes again)
  finish(D){
    if (D.trEnd){ D.busy = true; return; }      // (its beat before the next branch: nothing is asked)
    D.hint = null; D.taught = null;
    const T = S.trs; if (!T){ D.state = 'done'; D.busy = false; render(); return; }
    const r = T.res[D.id] || (T.res[D.id] = {}), mine = LINES[D.id].n.slice(D.s0 + 1).filter(i => isMine(N[i])).length;
    if (D.tn){ r.t = (r.t || 0) + 1; T.out[T.k] = 't'; if (!T.back[D.id]){ T.back[D.id] = 1; T.ids.push(D.id); } }
    else { this.timed('mem', (Date.now() - (D.t0 || Date.now())) / 1000, mine);
      D.grade = Rating.ofLine(D); Prog.record(D.id, D.mistakes === 0, D.slipAt, {g: D.grade.g}); r.c = D.mistakes === 0; T.out[T.k] = r.c; if (r.first === undefined) r.first = r.c; if (D.mistakes) r.m = (r.m || 0) + D.mistakes; else Sound.play('done');
      if (r.c === false && !T.back[D.id]){ T.back[D.id] = 1; T.ids.push(D.id); } }
    D.stars = this.stars(D); T.st = T.st || {}; if (T.st[D.id] === undefined && !D.tn) T.st[D.id] = D.stars;
    const last = T.k + 1 >= T.ids.length;
    if (last) this.close(T);      // (the last branch: the session is over whether or not its end is looked at)
    this.keep(T.k + 1);
    // a clean branch goes straight on to the next, as a quiz's line does: its stars show for a beat and the board plays
    // the next one in. A slip or a move shown stops at the result (the coach's word, the engine, Again), and so does the
    // last branch.
    if (!last && !D.tn && !D.mistakes){ D.trEnd = true; D.busy = true; renderDrillPanel(); renderDrillBoard(); clearTimeout(T.tm); T.tm = setTimeout(() => { if (S.trs === T && S.drill === D) this.next(); }, this.FLOW); return; }
    D.state = 'done'; D.busy = false; render();
  },
  next(){
    const T = S.trs;
    if (T.k + 1 < T.ids.length){ T.k++; return this.run(); }
    T.k = T.ids.length; this.close(T); this.keep(T.k); render();
  },
  // a session finished: counted once, with its best run; perfect when every branch was clean the first time, none shown
  close(T){
    if (T.closed) return; T.closed = true;
    const ids = [...new Set(T.ids)], perfect = ids.length > 0 && ids.every(id => (T.st || {})[id] === 3 && !(T.res[id] || {}).t);
    const g = Prog.d.tg || (Prog.d.tg = {}); g.n = (g.n || 0) + 1; g.at = Date.now(); T.newBest = (T.best || 0) >= this.COMBO && (T.best || 0) > (g.c || 0); if ((T.best || 0) > (g.c || 0)) g.c = T.best;
    if (perfect){ g.p = (g.p || 0) + 1; T.perfect = true; }
    const now = this.tiersNow(T.s, Object.keys(T.tier0 || {})), rank = x => ['', 'bronze', 'silver', 'gold', 'master'].indexOf(x || '');
    T.up = Object.keys(now).filter(ch => rank(now[ch]) > rank((T.tier0 || {})[ch])).map(ch => [ch, now[ch]]);
  },
  again(){ this.run(); },
  // a new session on the branches that slipped
  redo(){ const T = S.trs, ids = [...new Set(T.ids)].filter(id => T.res[id] && T.res[id].first === false); if (ids.length) this.start({s: T.s, spot: T.spot, ids, from: T.from, title: T.title, rv: T.rv}); },
  leave(){ const T = S.trs; Nav.back = performance.now(); S.trs = null; S.drill = S.drillState = null; if (!(T && T.from === 'tree')) S.tr = null; render(); setHash(); pageTo(0); },
  done(){ const T = S.trs; return !!T && T.k >= T.ids.length; },
  // the session as it stands, with the progress: k is the next branch to play; a finished one is marked done, and one
  // done or untouched for a week goes
  keep(k){
    const T = S.trs; if (!T) return;
    const d = Prog.d.trs || (Prog.d.trs = {}), now = Date.now(), fin = k >= T.ids.length;
    d[T.key] = {s: T.s, path: T.path, ids: T.ids, k: Math.min(k, T.ids.length), res: T.res, out: T.out, back: T.back, from: T.from, title: T.title, rv: T.rv, t0: T.t0, t: now, done: fin ? now : 0, best: T.best || 0, st: T.st || {}};
    this.prune(d); Prog.save();
  },
  prune(d){ const now = Date.now(); for (const key of Object.keys(d)){ const e = d[key]; if (!e || now - (e.done || e.t || 0) > this.HOLD) delete d[key]; } },
  // the sessions left half-way, newest first, whose spot and branches the book still has
  waiting(){
    const d = Prog.d.trs || {}, now = Date.now(), out = [];
    for (const [key, e] of Object.entries(d)){ if (!e || e.done || now - (e.t || 0) > this.HOLD || !BOOKS[e.s]) continue;
      const spot = this.nodeAt(e.s, e.path); if (spot === null) continue;
      const ok = withBook(e.s, () => e.ids.every(id => LINES[id] && DRILLSET.has(id))); if (!ok || e.k >= e.ids.length) continue;
      out.push(Object.assign({key, spot}, e)); }
    return out.sort((a, b) => b.t - a.t);
  },
  resume(key){
    const e = this.waiting().find(x => x.key === key); if (!e) return;
    if (e.s !== SIDE) useSide(e.s);
    S.tr = e.from === 'tree' ? {s: e.s, at: e.spot, ch: (this.chapterAt(e.spot) || {}).id || null} : null;
    S.trs = {key, s: e.s, spot: e.spot, path: e.path, ids: e.ids.slice(), k: e.k, res: e.res || {}, out: e.out || [], back: e.back || {}, from: e.from, title: e.title, rv: e.rv, r0: Rating.now().o, t0: e.t0, combo: 0, best: e.best || 0, st: e.st || {}};
    S.trs.tier0 = this.tiersNow(e.s, [...withBook(e.s, () => this.chaptersOf(e.ids)).keys()]);
    this.run();
  },
  // a session left half-way, given up from its card
  drop(key){ const d = Prog.d.trs || {}; if (d[key]){ d[key].done = Date.now(); Prog.save(); } },
  ago(t){ const m = (Date.now() - t) / 6e4; return m < 60 ? 'earlier today' : m < 1440 ? `${Math.round(m / 60)} ${Math.round(m / 60) === 1 ? 'hour' : 'hours'} ago` : `${Math.round(m / 1440)} ${Math.round(m / 1440) === 1 ? 'day' : 'days'} ago`; },
  upHTML(){ const T = S.trs; return upBtn(T.from === 'tree' && T.title ? esc(T.title) : 'Train', 'id="trLeave"', T.title && T.from !== 'tree' ? esc(T.title) : ''); },
  // a move shown before it is yours to play: why it is shown, the move, and its reason
  teachHTML(D){
    const m = D.taught, nx = N[m], why = sayAfter(walkNote(moveWhy(m, 1)[0], 2), nx.l);
    const face = typeof knightSVG === 'function' && SET.coach ? `<span class="cnface">${knightSVG('think')}</span>` : '';
    return `<div class="coachnote gcoach trnteach" role="status">${face}<div class="cntx"><p class="kicker">${D.teach.get(m) === 'slip' ? 'You slip here' : 'A new move'}</p>
      <p class="gmove">${pieceIcon(nx.pc, nx.w === 1)}${esc(nx.l)}</p>${why ? `<p class="gwhy">${esc(why)}</p>` : ''}${D.flash && !D.flash.ok && D.msg ? `<p class="gwarn">${esc(D.msg)}</p>` : ''}</div></div>`;
  },
  panelHTML(D){
    const T = S.trs, id = D.id, n = LINES[id].n, of = T.ids.length, k = Math.min(T.k, of - 1);
    const dots = T.ids.map((x, i) => `<i class="${i === T.k ? 'cur' : ''} ${T.out[i] === true ? 'ok' : T.out[i] === false ? 'bad' : T.out[i] === 't' ? 'tau' : ''}"></i>`).join('');
    const mineN = n.slice(D.s0 + 1).filter(i => isMine(N[i])).length, doneN = n.slice(D.s0 + 1, D.i + 1).filter(i => isMine(N[i])).length;
    const name = Openings.ofNode(dNode()), again = T.ids.indexOf(id) < T.k;
    const head = `<div class="trnhead"><p class="kicker">${again ? 'Again' : 'Branch'} · ${k + 1} of ${of}</p>${D.state === 'done' ? '' : this.comboHTML()}<span class="trndots" aria-hidden="true">${dots}</span></div>
      <h3>${esc(this.branchName(id))}</h3>${name ? `<p class="wopn">${esc(name)}</p>` : ''}<div class="progressbar" aria-hidden="true"><i style="width:${D.state === 'done' ? 100 : Math.round(doneN / Math.max(1, mineN) * 100)}%"></i></div>`;
    if (D.cv && typeof Tac !== 'undefined'){ const h = Tac.cvPanel(D); if (h) return `<div class="dpanel wpanel">${head}${h}</div>`; }
    if (D.trEnd) return `<div class="dpanel wpanel">${head}<p class="trnflow" role="status"><b>Clean</b>${this.starsHTML(D.stars === undefined ? 3 : D.stars, reduced ? '' : 'in')}<span>Next branch</span></p></div>`;
    if (D.state === 'done'){
      // a branch that is over has the engine on, its card under the buttons and its line under the board (drillOver):
      // step back through the branch, try a move of your own, or play the engine's line on the explore board
      if (this.done()) return `<div class="dpanel wpanel"><div class="trnhead"><p class="kicker">The end</p><span class="trndots" aria-hidden="true">${dots}</span></div><h3>${esc(T.title || this.branchName(id))}</h3>${this.sumHTML()}<div id="pastwhy"></div><div id="deng"></div></div>`;
      const last = T.k + 1 >= T.ids.length;
      const h = D.tn ? `${D.tn === 1 ? 'A move' : D.tn + ' moves'} shown` : D.mistakes ? `${D.mistakes} ${D.mistakes === 1 ? 'slip' : 'slips'}` : 'Clean';
      const st = D.tn ? '' : this.starsHTML(D.stars === undefined ? this.stars(D) : D.stars, D.starred || reduced ? '' : 'in'); D.starred = true;
      const sub = (D.mistakes && !D.tn && D.grade ? `<p class="rworth">${esc(Rating.worth(D.grade))}</p>` : '') + ((D.tn || D.mistakes) && T.ids.indexOf(id) === T.k && T.ids.lastIndexOf(id) > T.k ? '<p class="egsub">It comes round again at the end, from memory.</p>' : '');
      return `<div class="dpanel wpanel">${head}<div id="pastwhy"></div><div class="donebox ${D.mistakes ? 'bad' : ''}"><h4 class="trnres">${h}${st}</h4>${sub}
        <div class="lesson-actions"><button class="btn primary" id="trNext">${last ? 'See how it went' : 'Next branch'}</button>${D.mistakes ? '<button class="btn" id="trAgain">Again</button>' : ''}</div><div id="deng"></div></div></div>`;
    }
    if (D.taught !== null && D.taught !== undefined) return `<div class="dpanel wpanel">${head}${this.teachHTML(D)}${D.feed && D.feed.length > 1 ? `<p class="feedback">${D.feed[1]}</p>` : ''}</div>`;
    return `<div class="dpanel wpanel">${head}<div class="status ${D.busy ? 'wait' : ''} ${D.tries ? 'bad' : ''}"><span class="bub"></span>Your move</div>
      ${D.why ? Why.html(D.why) : `<p class="feedback">${D.msg || (D.feed && D.feed.length ? D.feed.join('') : '&nbsp;')}</p>`}</div>`;
  },
  // the end of a session: how each branch went (the first time it counted), and the ones that slipped again
  sumHTML(){
    const T = S.trs, ids = [...new Set(T.ids)], bad = ids.filter(id => T.res[id] && T.res[id].first === false), ok = ids.length - bad.length;
    const dr = Rating.rated('o') ? Rating.now().o - (T.r0 || Rating.now().o) : 0;
    const st = T.st || {}, got = ids.reduce((a, id) => a + (st[id] || 0), 0), first = !T.summed && !reduced; T.summed = true;
    // what the session was worth, a tile each, counted: its stars, its longest run
    const tiles = [`<span class="trnstat"><b class="tnum">${got}<small>/ ${ids.length * 3}</small></b><em>stars</em></span>`,
      (T.best || 0) >= this.COMBO ? `<span class="trnstat${T.newBest ? ' best' : ''}"><b class="tnum">${T.best}</b><em>${T.newBest ? 'in a row · your best' : 'in a row'}</em></span>` : '',
      T.cvn ? `<span class="trnstat gift"><b class="tnum">${T.cvok || 0}<small>/ ${T.cvn}</small></b><em>${T.cvn === 1 ? 'gift caught' : 'gifts caught'}</em></span>` : ''].join('');
    const ups = (T.up || []).map(([ch, t]) => { const C = withBook(T.s, () => CHAPTERS[ch]), w = (this.TIERS.find(x => x[1] === t) || [])[2]; return C && w ? `<p class="trnup${first ? ' in' : ''}"><span class="trncrest t-${t}" aria-hidden="true">${TR_CREST}</span><span><b>${esc(C.name)}</b> is now ${w}</span></p>` : ''; }).join('');
    return `<div class="donebox ${bad.length ? 'bad' : ''} trnsum${T.perfect ? ' perfect' : ''}"><h4>${T.perfect ? 'Perfect session' : `${ok} of ${ids.length} clean`}</h4>
      <div class="trnstats${first ? ' in' : ''}">${tiles}</div>${ups}${dr ? `<p class="trnrt">Opening rating <b class="tnum">${Rating.fmt(Rating.now().o)}</b> ${Rating.deltaHTML(dr)}</p>` : ''}
      <ul class="trnlist">${ids.map(id => { const r = T.res[id] || {}; return `<li class="${r.first === false ? 'bad' : 'ok'}">${r.t && st[id] === undefined ? `<i aria-hidden="true">${ICON.check}</i>` : this.starsHTML(st[id] || 0, 'sm')}<span>${esc(this.branchName(id))}</span>${r.first === false ? `<em>${r.c ? 'held the second time' : 'slipped again'}</em>` : r.t ? '<em>learnt today</em>' : ''}</li>`; }).join('')}</ul>
      <div class="lesson-actions">${bad.length ? `<button class="btn primary" id="trRedo">The ${bad.length === 1 ? 'one' : bad.length} that slipped, again</button>` : ''}<button class="btn ${bad.length ? '' : 'primary'}" id="trDone">${T.from === 'tree' ? 'Back to the spot' : 'Back to Train'}</button></div></div>`;
  },
  wirePanel(D){
    const b = id => document.getElementById(id);
    if (b('trNext')) b('trNext').onclick = () => this.next();
    if (b('trAgain')) b('trAgain').onclick = () => this.again();
    if (b('trRedo')) b('trRedo').onclick = () => this.redo();
    if (b('trDone')) b('trDone').onclick = () => this.leave();
    const T = S.trs, sum = document.querySelector('.trnsum.perfect'); if (sum && T && !T.cheered){ T.cheered = true; try { burst(sum.querySelector('h4'), 22); Sound.play('win'); } catch(e){} }
    const ws = b('whyShow'); if (ws) ws.onclick = () => Why.show(renderDrillPanel);
  }
};
