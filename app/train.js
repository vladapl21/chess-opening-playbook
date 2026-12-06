/* Train: the tab that was Drill (the view keeps its old name, `drill`, as Home keeps `course`). Not a list of lines to
   pick from (that was sent back as an old copy of the Sandbox) but a place to work on your book:
   - the Train page: today's five, the spots the coach picks for you (where your slips come, where your games leave
     your book, your last game, what is due, new lines from lessons you have studied) and your openings, White's then
     Black's, each with how well you know its lines;
   - an opening opened: its tree, a spot at a time. The board at the spot, your book's move there with its reason, the
     other side's replies with how often each comes and how well you know what follows, the moves that led here, and
     Train from here;
   - a session: the branches from a spot, one after the other on the drill board. Learn plays each branch along, the
     reason with every move, and then asks for it from memory; From memory asks for each with no arrows. A branch you
     slip on comes round again at the end, and the end says which held.
   What you know is read from the line records (Prog.rec): nothing new is stored, so it follows you to every device. */
const TR_MAX = 8;           // branches in a session from a spot: the ones that need it most, in the tree's own order
const TR_PICK = 6;          // and in a session the coach picks
const Train = {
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
        add({kind: 'slip', s, spot, focus: e.m, at: e.P, ids: this.pick(spot, TR_PICK, e.m), mode: 'learn', rank: 1 + 1 / (1 + e.w), when: e.last,
          kick: 'Where you slip', title: name ? nameParts(name).pop() : this.branchName(this.through(e.m)[0]), why: `${e.n === 1 ? 'A slip' : e.n + ' slips'} on ${lc(N[e.m].l)}`, arrows: [N[e.m].u.slice(0, 4) + 'g']}); }
      // due for review: the opening with the most lines due, from where they all meet
      const due = DRILLABLE.filter(id => this.due(id)), byCh = {};
      for (const id of due){ const L = lessonOf(id), Ch = L && chapterOf(L); if (Ch) (byCh[Ch.id] = byCh[Ch.id] || []).push(id); }
      const top = Object.entries(byCh).sort((a, b) => b[1].length - a[1].length)[0];
      if (top){ const ids = this.order(0, top[1].sort((a, b) => lineReach(b) - lineReach(a)).slice(0, TR_MAX)), spot = this.meet(ids);
        add({kind: 'due', s, spot, at: spot, ids, mode: 'recall', rank: 4, when: 0, kick: 'Due for review', title: CHAPTERS[top[0]].name, why: `${plural(top[1].length, 'line')} due`}); }
      // new lines from a lesson already studied: the lesson with the most, from where its new lines meet
      const fresh = {}; for (const id of DRILLABLE){ if (Prog.rec(id)) continue; const L = lessonOf(id); if (L && lessonSeen(s, L.id)) (fresh[L.id] = fresh[L.id] || []).push(id); }
      const fl = Object.entries(fresh).sort((a, b) => b[1].length - a[1].length)[0];
      if (fl){ const ids = this.order(0, fl[1].sort((a, b) => lineReach(b) - lineReach(a)).slice(0, TR_PICK)), spot = this.meet(ids);
        add({kind: 'new', s, spot, at: spot, ids, mode: 'learn', rank: 5, when: 0, kick: 'New lines', title: LESSONS[fl[0]].title, why: `${plural(fl[1].length, 'line')} from a lesson you studied`}); }
    });
    // where your games leave your book: the places your own move left it in two games or more
    let T = null; try { T = typeof Dash !== 'undefined' ? Dash.fold('all') : null; } catch(e){}
    for (const L of ((T && T.leaks) || []).filter(L => L.n >= 2).slice(0, 3)) withBook(L.side, () => {
      if (!N[L.node]) return; const bk = this.mine(L.node); if (bk === undefined) return; const spot = this.above(L.node);
      add({kind: 'games', s: L.side, spot, focus: bk, at: L.node, ids: this.pick(spot, TR_PICK, bk), mode: 'learn', rank: 2 + 1 / (1 + L.n), when: 0,
        kick: 'From your games', title: (n => n ? nameParts(n).pop() : 'Your book')(Openings.ofNode(L.node)), why: `${plural(L.n, 'game')}: you played ${lc(this.wordsAt(L.node, L.uci))}`, arrows: [L.uci.slice(0, 4) + 'r', N[bk].u.slice(0, 4) + 'g']});
    });
    // your last game, where your own move left the book (until its line is drilled clean)
    const R = typeof Review !== 'undefined' && Review.on() ? Review.left()[0] : null, B = R && Review.bookLine(R);
    if (B) withBook(R.me, () => { const P = N[B.bk].p; if (P === null || P === undefined) return; const spot = this.above(P), w = Review.leftWords(R);
      add({kind: 'last', s: R.me, spot, focus: B.bk, at: P, ids: this.pick(spot, TR_PICK, B.bk), mode: 'learn', rank: 0, when: R.added || 0, rv: R.id,
        kick: 'Your last game', title: (n => n ? nameParts(n).pop() : 'Your book')(Openings.ofNode(P)), why: w[0], arrows: [N[B.bk].u.slice(0, 4) + 'g']}); });
    C.sort((a, b) => a.rank - b.rank || b.when - a.when);
    const out = [], seen = new Set(), kinds = {};
    for (const c of C){ const k = c.s + ':' + c.spot + ':' + c.mode; if (seen.has(k) || (kinds[c.kind] || 0) >= 2) continue; seen.add(k); kinds[c.kind] = (kinds[c.kind] || 0) + 1; out.push(c); if (out.length === 3) break; }
    // nothing to go on yet: the first opening of your book, from its start
    if (!out.length) withBook('w', () => { const Ch = DATA.chapters[0], r = Ch && (Ch.roots || [])[0]; if (r === undefined) return;
      out.push({kind: 'start', s: 'w', spot: r, at: r, ids: this.pick(r, TR_PICK), mode: 'learn', kick: 'Start here', title: Ch.name, why: 'The first opening of your book', arrows: []}); });
    return out;
  },
  // ---- how long a session takes. Each branch is your moves from the spot, at a pace for watching (the move with the
  // coach's card read beside it) and one for playing from memory, slower for a line that is new or slipped and quicker
  // for a solid one; a branch you are likely to slip on costs the coach's word and its second round at the end; and a
  // few seconds between branches. The paces start from these and become the player's own as sessions are timed (kept
  // on this device: a measure of the device's player, not progress).
  PACE_S: {w: 6.5, m: 3.2},
  pace(){ try { const p = JSON.parse(localStorage.getItem('playbook-pace') || 'null'); if (p && p.w > 0 && p.m > 0) return p; } catch(e){} return Object.assign({}, this.PACE_S); },
  timed(kind, secs, moves){
    if (!moves || secs <= 0) return; const per = secs / moves; if (per > 40) return;      // walked away: not a pace
    const p = this.pace(), k = kind === 'watch' ? 'w' : 'm', lo = k === 'w' ? 2 : 1.2, hi = k === 'w' ? 20 : 12;
    p[k] = Math.round((p[k] * .7 + Math.max(lo, Math.min(hi, per)) * .3) * 100) / 100;
    try { localStorage.setItem('playbook-pace', JSON.stringify(p)); } catch(e){}
  },
  // (the card's own book must be on the page: its lines' moves are read from it)
  secs(ids, mode, spot){
    const P = this.pace(); let t = 0;
    for (const id of ids){
      const n = LINES[id].n, m = n.slice(Math.max(0, n.indexOf(spot)) + 1).filter(i => isMine(N[i])).length, st = this.state(id);
      const mem = m * P.m * {new: 1.35, slip: 1.2, learn: 1, solid: .75}[st], miss = {new: .5, slip: .45, learn: .2, solid: .06}[st];
      t += 5 + (mode === 'learn' ? m * P.w : 0) + mem + miss * (14 + mem);
    }
    return t;
  },
  timeWords(t){ return t < 45 ? 'under a minute' : `about ${Math.max(1, Math.round(t / 60))} min`; },
  // how well a set of lines is known: one bar, the numbers in words beside it
  meterHTML(t, words){
    const seg = [['solid', 'solid'], ['learn', 'learning'], ['slip', 'slipped'], ['new', 'new']].filter(([k]) => t[k]);
    const say = seg.map(([k, w]) => `${t[k]} ${w}`).join(' · ');
    return `<span class="trnmeter" role="img" aria-label="${say}">${seg.map(([k]) => `<i class="m-${k}" style="flex:${t[k]}"></i>`).join('')}</span>${words ? `<span class="trnsay">${say}</span>` : ''}`;
  },
  cardHTML(c, k){
    const t = this.tally(c.ids);
    return `<button type="button" class="trncard k-${c.kind}" data-trsug="${k}" data-bk="${c.s}">${withBook(c.s, () => this.pic(c.at !== undefined ? c.at : c.spot, c.arrows))}
      <span class="trncx"><span class="kicker">${esc(c.kick)}</span><b class="trnt">${esc(c.title)}</b><span class="trnwhy">${esc(c.why)}</span>
        <span class="trnmeta">${this.meterHTML(t)}<span class="trngo">${c.mode === 'learn' ? 'Learn' : 'From memory'} · ${c.ids.length} ${c.ids.length === 1 ? 'branch' : 'branches'}<i aria-hidden="true">›</i></span></span>
        <span class="trntime">${PIC.clock || ''}${this.timeWords(withBook(c.s, () => this.secs(c.ids, c.mode, c.spot)))}</span></span></button>`;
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
      const by = {}; let W = 0;
      for (const x of bookLines(s)){ const w = Math.max(lineReach(x.id), .0005); W += w; (by[x.ch] = by[x.ch] || []).push([x.id, w]); }
      const avg = T && T.col ? sc(T.col[s]) : null;
      for (const ch in by){
        if (!CHAPTERS[ch] || !(CHAPTERS[ch].roots || []).length) continue;
        let w = 0, gap = 0; const st = {new: 0, slip: 0, due: 0, n: by[ch].length};
        for (const [id, lw] of by[ch]){ w += lw; gap += lw * (1 - Rating.know(Prog.rec(id), now)); const k = this.state(id); if (k === 'new') st.new++; else if (k === 'slip') st.slip++; if (this.due(id)) st.due++; }
        const miss = W ? gap / W : 0, share = W ? w / W : 0, rec = T && T.ch ? T.ch[s + ':' + ch] : null, n = rec ? rec[0] : 0;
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
        return `<button type="button" class="trnrow ${h ? 'hot' : ''}" data-trch="${s}:${Ch.id}">${h ? `<span class="trnhot"><b>Train this</b>${esc(h.why)}</span>` : ''}<span class="trnn"><b>${esc(Ch.name)}</b>${t.due ? `<i class="due now">${t.due} due</i>` : ''}<i class="trnchev" aria-hidden="true">›</i></span>${this.meterHTML(t, true)}</button>`; }).join('');
      return rows ? `<div class="trnbook" data-bk="${s}">${colHead(s)}${rows}</div>` : '';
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
      ${Rating.cardHTML('o')}
      ${todayHTML()}
      ${this.cards.length || rvn ? `<section class="trnsec" aria-label="For you"><p class="kicker">For you</p>${this.cards.length ? `<div class="trncards">${this.cards.map((c, k) => this.cardHTML(c, k)).join('')}</div>` : ''}
        ${rvn ? `<button type="button" class="trnrv" id="trRv"><span><b>Your last games</b> · ${plural(rvn, 'spot')} to drill</span><i class="trnchev" aria-hidden="true">›</i></button>` : ''}</section>` : ''}
      <section class="trnsec" aria-label="Your openings"><p class="kicker">Your openings</p><div class="trnbooks">${this.bookHTML('w', W)}${this.bookHTML('b', W)}</div></section></div>`;
    const dg = document.getElementById('dailyGo'); if (dg) dg.onclick = dailyGo;
    view.querySelectorAll('[data-trsug]').forEach(b => b.onclick = () => { const c = this.cards[+b.dataset.trsug]; if (c) this.start(Object.assign({from: 'home', title: c.title}, c)); });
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
        <span class="trnl"><b>${esc(N[c].l)}</b>${nm ? `<span class="chip named">${esc(nm)}</span>` : ''}<span class="trnsub">${plural(tt.n, 'line')}</span></span>
        <span class="trnpct tnum">${N[c].q ? pctTxt(N[c].q) : ''}</span>${this.meterHTML(tt)}<i class="trnchev" aria-hidden="true">›</i></button>`; };
    const end = !reps.length && mv === undefined;
    const pl = end ? (id => id ? planOf(id) : null)(ids.find(id => LINES[id].n[LINES[id].n.length - 1] === at)) : null;
    const many = ids.length > TR_MAX, learnFirst = t.new + t.slip > 0;
    const timeline = steps.length ? `<div class="trnway"><p class="kicker">The moves here</p><ol class="timeline">${[root].concat(steps).map((j, i) => { if (!i) return `<li><button class="trow trnroot ${at === root ? 'cur' : ''}" data-trgo="${root}"><span class="lbl">${esc(Ch ? Ch.name : 'The start')}</span></button></li>`;
      const nd = N[j], no = Math.floor((ply(j) - 1) / 2) + 1; return `<li><button class="trow ${nd.w === ME ? 'you' : 'blk'} ${j === at ? 'cur' : ''}" data-trgo="${j}"><span class="n">${no}${nd.w ? '' : '…'}</span>${pieceIcon(nd.pc, nd.w === 1)}<span class="lbl">${esc(nd.l)}</span></button></li>`; }).join('')}</ol></div>` : '';
    view.innerHTML = `<div class="sgrid hasup trntree">
      <div class="upbar">${upBtn('Train', 'id="trUp"', esc(Ch ? Ch.name : ''))}</div>
      <div class="bcol"><div class="board" id="trb">${this.boardHTML(at, mv)}</div>
        <div class="controls"><button class="ctl" id="trTop" aria-label="The opening's first position" data-key="Home" ${at === root ? 'disabled' : ''}>${ICO.first}</button><button class="ctl" id="trBk" aria-label="Back up the tree" data-key="←" ${at === root ? 'disabled' : ''}>${ICO.prev}</button></div></div>
      <div class="ccol">
        <div class="dpanel trnhere">${opnHTML(name) || `<h3>${esc(Ch ? Ch.name : '')}</h3>`}
          ${ids.length ? `<div class="trnfrom"><p class="trnfh"><b>${plural(ids.length, 'line')} from here</b>${t.due ? `<i class="due now">${t.due} due</i>` : ''}</p>${this.meterHTML(t, true)}
            <div class="lesson-actions"><button class="btn ${learnFirst ? 'primary' : ''}" id="trLearn">Learn</button><button class="btn ${learnFirst ? '' : 'primary'}" id="trTest">From memory</button></div>
            ${many ? `<p class="trnnote">The ${TR_MAX} that need it most, in the tree's order.</p>` : ''}</div>` : ''}</div>
        ${mv !== undefined ? `<div class="trnmine"><p class="kicker">Your book here</p><p class="trnmv">${pieceIcon(N[mv].pc, N[mv].w === 1)}<b>${esc(N[mv].l)}</b></p>${say ? `<p class="trnsay2">${esc(say)}</p>` : ''}</div>` : ''}
        ${reps.length ? `<div class="trnreps"><p class="kicker">${mv !== undefined ? `Then ${OPP} plays` : `${OPP} plays`}</p>${reps.map(rep).join('')}</div>` : ''}
        ${end ? `<div class="dpanel"><p class="trnend">Your book ends here.</p></div>${planCardHTML(pl)}` : ''}
        ${timeline}
      </div></div>`;
    this.wireTree(at, mv);
  },
  boardHTML(at, mv, extra){ const u = N[at].u, ar = []; if (mv !== undefined) ar.push(N[mv].u.slice(0, 4) + 'g'); if (extra) ar.push(extra);
    return boardSVG(N[at].f, {coords: true, flip: FLIP, arrows: ar, last: u ? [u.slice(0, 2), u.slice(2, 4)] : null, aria: 'The spot in your book'}); },
  wireTree(at, mv){
    const X = S.tr, b = document.getElementById('trb');
    document.getElementById('trUp').onclick = () => { Nav.back = performance.now(); S.tr = null; render(); setHash(); };
    const top = document.getElementById('trTop'); if (top) top.onclick = () => { const Ch = CHAPTERS[X.ch]; if (Ch) this.openAt(X.s, Ch.roots[0], X.ch); };
    const bk = document.getElementById('trBk'); if (bk) bk.onclick = () => this.up();
    view.querySelectorAll('[data-trgo]').forEach(e => { e.onclick = () => this.openAt(X.s, +e.dataset.trgo, X.ch);
      // a reply under the pointer is drawn on the board, in blue
      if (e.classList.contains('trnrep')){ const c = +e.dataset.trgo, show = on => { if (b) b.innerHTML = this.boardHTML(at, mv, on ? N[c].u.slice(0, 4) + 'b' : null); };
        e.onmouseenter = () => show(true); e.onmouseleave = () => show(false); e.onfocus = () => show(true); e.onblur = () => show(false); } });
    const go = mode => { const ids = this.pick(at, TR_MAX); if (ids.length) this.start({s: X.s, spot: at, ids, mode, from: 'tree', title: (n => n ? nameParts(n).pop() : '')(Openings.ofNode(at))}); };
    const l = document.getElementById('trLearn'); if (l) l.onclick = () => go('learn');
    const m = document.getElementById('trTest'); if (m) m.onclick = () => go('recall');
  },
  render(){ if (S.tr && S.tr.at !== undefined && BOOKS[S.tr.s]) return this.renderTree(); S.tr = null; this.renderHome(); },
  // the place's address: the tab, or an opening's spot by the moves that reach it (node numbers change with a build)
  token(){ const X = S.tr; if (!X) return 'drill'; return withBook(X.s, () => ['drill', X.s].concat(pathTo(X.at).slice(1).map(i => N[i].u)).join('.')); },
  // and back: the spot an address names, if the book still has it
  fromToken(h){
    const p = h.split('.'); if (p[0] !== 'drill' || !BOOKS[p[1]]) return false;
    return withBook(p[1], () => { let j = 0; for (const u of p.slice(2)){ const c = (N[j].k || []).find(x => N[x].u === u); if (c === undefined) return false; j = c; }
      S.tr = {s: p[1], at: j, ch: (this.chapterAt(j) || {}).id || null}; return true; });
  },

  // ---- a session: the branches from a spot, one after the other
  start(o){
    if (o.s !== SIDE) useSide(o.s);
    if (o.from === 'tree') S.tr = {s: o.s, at: o.spot, ch: (S.tr && S.tr.ch) || (this.chapterAt(o.spot) || {}).id || null}; else S.tr = null;
    S.trs = {s: o.s, spot: o.spot, ids: o.ids.slice(), mode: o.mode, k: 0, phase: o.mode === 'learn' ? 'watch' : 'try', res: {}, out: [], back: {}, from: o.from || 'home', title: o.title || '', rv: o.rv || null, r0: Rating.now().o};
    this.run();
  },
  run(){
    const T = S.trs, id = T.ids[T.k], s0 = Math.max(0, LINES[id].n.indexOf(T.spot)), watch = T.phase === 'watch';
    S.drill = S.drillState = {kind: 'line', side: SIDE, tr: true, guided: watch, id, i: s0, s0, mistakes: 0, tries: 0, sel: null, busy: false, msg: '', state: 'play', hint: null, flash: null, unit: null, daily: false, said: null, tour: false, rv: watch ? null : T.rv, t0: Date.now()};
    if (!watch) Why.warm();
    S.view = 'drill'; render(); setHash(); pageTo(0, reduced ? 'auto' : 'smooth');
    setTimeout(drillAdvance, PACE.start);
  },
  // a branch is over: watched, or played from memory (which counts, as any line does)
  finish(D){
    D.state = 'done'; D.busy = false; D.hint = null;
    const T = S.trs; if (!T){ render(); return; }
    const r = T.res[D.id] || (T.res[D.id] = {});
    this.timed(D.guided ? 'watch' : 'mem', (Date.now() - (D.t0 || Date.now())) / 1000, LINES[D.id].n.slice(D.s0 + 1).filter(i => isMine(N[i])).length);
    if (D.guided) r.w = 1;
    else { Prog.record(D.id, D.mistakes === 0, D.slipAt); r.c = D.mistakes === 0; T.out[T.k] = r.c; if (r.first === undefined) r.first = r.c; if (D.mistakes) r.m = (r.m || 0) + D.mistakes; else Sound.play('done'); }
    render();
  },
  // what comes after a branch: the same branch from memory (after watching it), the next branch, or the end. A branch
  // slipped on goes round once more at the end of the session.
  next(){
    const T = S.trs, id = T.ids[T.k], r = T.res[id] || {};
    if (T.phase === 'watch'){ T.phase = 'try'; return this.run(); }
    if (r.c === false && !T.back[id]){ T.back[id] = 1; T.ids.push(id); }
    if (T.k + 1 < T.ids.length){ T.k++; T.phase = T.mode === 'learn' && !T.res[T.ids[T.k]] ? 'watch' : 'try'; return this.run(); }
    T.k = T.ids.length; render();
  },
  again(phase){ const T = S.trs; T.phase = phase || 'try'; this.run(); },
  // a new session on the branches that slipped
  redo(mode){ const T = S.trs, ids = [...new Set(T.ids)].filter(id => T.res[id] && T.res[id].first === false); if (ids.length) this.start({s: T.s, spot: T.spot, ids, mode, from: T.from, title: T.title, rv: T.rv}); },
  leave(){ const T = S.trs; Nav.back = performance.now(); S.trs = null; S.drill = S.drillState = null; if (!(T && T.from === 'tree')) S.tr = null; render(); setHash(); pageTo(0); },
  done(){ const T = S.trs; return !!T && T.k >= T.ids.length; },
  upHTML(){ const T = S.trs; return upBtn(T.from === 'tree' && T.title ? esc(T.title) : 'Train', 'id="trLeave"', T.mode === 'learn' ? 'Learn' : 'From memory'); },
  panelHTML(D){
    const T = S.trs, id = D.id, n = LINES[id].n, watch = !!D.guided, of = T.ids.length, k = Math.min(T.k, of - 1);
    const dots = T.ids.map((x, i) => `<i class="${i === T.k ? 'cur' : ''} ${T.out[i] === true ? 'ok' : T.out[i] === false ? 'bad' : ''}"></i>`).join('');
    const mineN = n.slice(D.s0 + 1).filter(i => isMine(N[i])).length, doneN = n.slice(D.s0 + 1, D.i + 1).filter(i => isMine(N[i])).length;
    const name = Openings.ofNode(dNode());
    const head = `<div class="trnhead"><p class="kicker">${watch ? 'Learn' : 'From memory'} · branch ${k + 1} of ${of}</p><span class="trndots" aria-hidden="true">${dots}</span></div>
      <h3>${esc(this.branchName(id))}</h3>${name ? `<p class="wopn">${esc(name)}</p>` : ''}<div class="progressbar" aria-hidden="true"><i style="width:${D.state === 'done' ? 100 : Math.round(doneN / Math.max(1, mineN) * 100)}%"></i></div>`;
    if (D.state === 'done'){
      // a branch that is over has the engine on, its card under the buttons and its line under the board (drillOver):
      // step back through the branch, try a move of your own, or play the engine's line on the explore board
      if (this.done()) return `<div class="dpanel wpanel"><div class="trnhead"><p class="kicker">${T.mode === 'learn' ? 'Learn' : 'From memory'} · the end</p><span class="trndots" aria-hidden="true">${dots}</span></div><h3>${esc(T.title || this.branchName(id))}</h3>${this.sumHTML()}<div id="pastwhy"></div><div id="deng"></div></div>`;
      if (watch) return `<div class="dpanel wpanel">${head}<div class="donebox"><h4>Now you</h4><p class="egsub">The same moves, without the arrow.</p>
        <div class="lesson-actions"><button class="btn primary" id="trNext">Your turn</button><button class="btn" id="trWatch">Watch it again</button></div><div id="deng"></div></div></div>`;
      const last = T.k + 1 >= T.ids.length && !(D.mistakes && !T.back[id]);
      return `<div class="dpanel wpanel">${head}<div id="pastwhy"></div><div class="donebox ${D.mistakes ? 'bad' : ''}"><h4>${D.mistakes ? `${D.mistakes} ${D.mistakes === 1 ? 'slip' : 'slips'}` : 'Clean'}</h4>
        ${D.mistakes && !T.back[id] ? '<p class="egsub">It comes round again at the end.</p>' : ''}
        <div class="lesson-actions"><button class="btn primary" id="trNext">${last ? 'See how it went' : 'Next branch'}</button>${D.mistakes ? `<button class="btn" id="trAgain">Again</button><button class="btn" id="trWatch">Watch it</button>` : ''}</div><div id="deng"></div></div></div>`;
    }
    if (watch) return `<div class="dpanel wpanel">${head}${alongCardHTML(D, ni => sayAfter(walkNote(moveWhy(ni, 1)[0], 2), N[ni].l))}</div>`;
    return `<div class="dpanel wpanel">${head}<div class="status ${D.busy ? 'wait' : ''} ${D.tries ? 'bad' : ''}"><span class="bub"></span>Your move</div>
      ${D.why ? Why.html(D.why) : `<p class="feedback">${D.msg || (D.feed && D.feed.length ? D.feed.join('') : '&nbsp;')}</p>`}</div>`;
  },
  // the end of a session: how each branch went the first time, and what to do with the ones that slipped
  sumHTML(){
    const T = S.trs, ids = [...new Set(T.ids)], bad = ids.filter(id => T.res[id] && T.res[id].first === false), ok = ids.length - bad.length;
    const dr = Rating.now().o - (T.r0 || Rating.now().o);
    return `<div class="donebox ${bad.length ? 'bad' : ''} trnsum"><h4>${ok} of ${ids.length} clean</h4>${dr ? `<p class="trnrt">Opening rating <b class="tnum">${Rating.fmt(Rating.now().o)}</b> ${Rating.deltaHTML(dr)}</p>` : ''}
      <ul class="trnlist">${ids.map(id => { const r = T.res[id] || {}; return `<li class="${r.first === false ? 'bad' : 'ok'}"><i aria-hidden="true">${r.first === false ? '!' : ICON.check}</i><span>${esc(this.branchName(id))}</span>${r.first === false ? `<em>${r.c ? 'held the second time' : 'slipped again'}</em>` : ''}</li>`; }).join('')}</ul>
      <div class="lesson-actions">${bad.length ? `<button class="btn primary" id="trRedoL">Learn the ${bad.length === 1 ? 'one' : bad.length} that slipped</button><button class="btn" id="trRedoM">From memory again</button>` : ''}<button class="btn ${bad.length ? '' : 'primary'}" id="trDone">${T.from === 'tree' ? 'Back to the spot' : 'Back to Train'}</button></div></div>`;
  },
  wirePanel(D){
    const b = id => document.getElementById(id);
    if (b('trNext')) b('trNext').onclick = () => this.next();
    if (b('trAgain')) b('trAgain').onclick = () => this.again('try');
    if (b('trWatch')) b('trWatch').onclick = () => this.again('watch');
    if (b('trRedoL')) b('trRedoL').onclick = () => this.redo('learn');
    if (b('trRedoM')) b('trRedoM').onclick = () => this.redo('recall');
    if (b('trDone')) b('trDone').onclick = () => this.leave();
    const ws = b('whyShow'); if (ws) ws.onclick = () => Why.show(renderDrillPanel);
  }
};
