/* Your book: what is switched on. One page (the view `book`, Train's) lists every opening of the book in play, its
   lessons and their lines, White's and then Black's, each with a switch. A thing switched off is not asked for: Train's
   spots and sessions, today's five, Next line and the practice games leave it out. Nothing is lost: its record waits,
   and what a player opens by hand still works (a lesson's Drill this line, a unit's games, a position set up).

   The switches are kept with the progress, so they follow the account: Prog.d.on = {key: [1 | 0, when]}, a key being
   an opening ('c:<side>:<chapter>'), a lesson ('l:<id>': a lesson and its main line share an id) or a line's id. The last word wins: a line is on or off by whichever
   of its own switch, its lesson's and its opening's was set last (nothing set: on). So a switch on an opening carries
   every lesson and line under it along, and a line set after that keeps its own word; two copies merge a key at a time
   as the one set last (mergeProg).

   BOOKS[s].drillAll is every line that can be drilled, BOOKS[s].drillable the ones that are on (Lines.apply). */
const Lines = {
  v: 0, _sig: null, _undo: null,
  ck(s, ch){ return 'c:' + s + ':' + ch; }, lk(id){ return 'l:' + id; },
  rd(){ return (Prog.d && Prog.d.on) || {}; },
  // a book's openings, lessons and lines to drill, read once: T = [{C, key, les: [{L, lines}]}], of = line -> [lesson, opening's key]
  tree(s){
    const B = BOOKS[s]; if (B._lt) return B._lt;
    const all = new Set(B.drillAll), byL = {}; for (const l of B.lines) if (all.has(l.id)) (byL[l.lesson] = byL[l.lesson] || []).push(l);
    const T = B.chapters.map(C => ({C, key: this.ck(s, C.id), les: B.lessons.filter(L => C.parts.includes(L.part) && byL[L.id]).map(L => ({L, lines: byL[L.id]}))})).filter(x => x.les.length);
    const of = new Map(); for (const x of T) for (const y of x.les) for (const l of y.lines) of.set(l.id, [this.lk(y.L.id), x.key]);
    return (B._lt = {T, of});
  },
  // is a line on: the last word of its own switch, its lesson's and its opening's (a tie goes to the nearer one)
  on(s, id, d){
    const x = this.tree(s).of.get(id); if (!x) return true; d = d || this.rd();
    let b = d[id] || null; for (const k of x){ const e = d[k]; if (e && (!b || e[1] > b[1])) b = e; }
    return b ? !!b[0] : true;
  },
  // the switches changed (here, or on another device): the lists everything reads are made again
  sync(){ const sig = JSON.stringify(this.rd()); if (sig !== this._sig){ this._sig = sig; this.apply(); } },
  apply(){
    const d = this.rd(), any = Object.keys(d).length > 0;
    for (const s of ['w', 'b']){ const B = BOOKS[s]; B.drillable = any ? B.drillAll.filter(id => this.on(s, id, d)) : B.drillAll; B.drillSet = new Set(B.drillable); B._dl = null; }
    for (const s of ['w', 'b']) if (BOOKS[s]._ix) BOOKS[s]._ix.sbl.clear();      // (each book keeps its own: loadBook)
    DRILLABLE = DATA.drillable; DRILLSET = new Set(DRILLABLE); if (DATA._ix){ DATA._ix.dl = DRILLABLE; DATA._ix.ds = DRILLSET; } this.v++;
  },
  // set switches (one, or a colour's openings: `sets` is [[key, on]]). `undo`: the words of a notice that can take it
  // back, for a change that carries other choices away (a whole colour, an opening or a lesson with choices inside it)
  set(sets, undo){
    const was = JSON.stringify(this.rd()), d = Prog.d.on || (Prog.d.on = {}), t = Date.now(); for (const [k, on] of sets) d[k] = [on ? 1 : 0, t];
    const gone = this.tidy(); Prog.save(); this.sync(); renderChrome();
    if (undo && (undo.always || gone)) this.offer(undo.words, was); else this._undo = null;
  },
  // a switch set before the last word of the opening or the lesson over it can never count again: it goes
  tidy(){
    const d = Prog.d.on; if (!d) return 0; let n = 0;
    for (const s of ['w', 'b']) for (const x of this.tree(s).T){ const c = d[x.key];
      for (const y of x.les){ const lk = this.lk(y.L.id); let l = d[lk]; if (l && c && c[1] > l[1]){ delete d[lk]; l = null; n++; }
        for (const ln of y.lines){ const e = d[ln.id]; if (e && ((c && c[1] > e[1]) || (l && l[1] > e[1]))){ delete d[ln.id]; n++; } } } }
    return n;
  },
  // the notice with Undo: the switches as they stood, put back whole (stamped now, so another device takes them too)
  offer(words, was){ this._undo = was; toast(words, 'Undo', () => this.undo(), 7000); },
  undo(){
    if (this._undo === null) return; const old = JSON.parse(this._undo), t = Date.now(), d = {}; this._undo = null;
    // what was set then, as it was; what has been set since goes back under its opening's word (on, stamped just
    // before, so a line's or a lesson's own word from then still stands over it)
    const cur = this.rd(); for (const k in old) d[k] = [old[k][0], t];
    for (const s of ['w', 'b']) for (const x of this.tree(s).T){
      const sub = [x.key].concat(x.les.flatMap(y => [this.lk(y.L.id)].concat(y.lines.map(l => l.id))));
      if (!d[x.key] && sub.some(k => cur[k] && !old[k])) d[x.key] = [1, t - 1]; }
    Prog.d.on = d; this.tidy(); Prog.save(); this.sync(); renderChrome();
    if (S.view === 'book') this.render(); else if (!S.drill) render();
  },
  // how many of some lines are on, and what a switch over them shows: on, off or mixed
  tally(s, lines){ const d = this.rd(); let n = 0; for (const l of lines) if (this.on(s, l.id, d)) n++; return [n, lines.length]; },
  stateOf(t){ return !t[0] ? 'off' : t[0] === t[1] ? 'on' : 'mix'; },      // ('part' is a class of the lesson pages)
  linesOf(x){ return x.les.flatMap(y => y.lines); },
  count(s){ const B = BOOKS[s]; return [B.drillable.length, B.drillAll.length]; },
  total(){ const w = this.count('w'), b = this.count('b'); return [w[0] + b[0], w[1] + b[1]]; },
  // the openings of a colour with nothing on (Train and the practice games leave them out)
  dark(s){ return this.tree(s).T.filter(x => !this.tally(s, this.linesOf(x))[0]); },
  // the openings: [with something on, all of them, the lines off inside the ones that are on]
  ops(){
    let on = 0, all = 0, part = 0;
    for (const s of ['w', 'b']) for (const x of this.tree(s).T){ const t = this.tally(s, this.linesOf(x)); all++; if (t[0]){ on++; part += t[1] - t[0]; } }
    return [on, all, part];
  },
  // how much is on, in words: the openings first (a book is a handful of openings before it is a thousand lines)
  words(){
    const [on, all, part] = this.ops();
    return !on ? 'Nothing is on' : (on === all ? `All ${all} openings on` : `${on} of ${all} openings on`) + (part ? ` · ${plural(part, 'line')} off` : '');
  },

  // ---- the way in: one button with the place's name and how much is on (Train's page, the practice games' menu, Settings)
  chipHTML(from){
    const [on, all, part] = this.ops();
    return `<button type="button" class="bkchip ${on < all || part ? 'some' : ''} ${on ? '' : 'none'}" data-book="${from || ''}"><span class="bkchn">${PIC.book || ''}<b>Your book</b><span>${this.words()}</span></span><i>${on ? 'Change' : 'Choose'}</i></button>`;
  },
  open(from){ S.bookFrom = from || (S.view === 'sandbox' ? 'sandbox' : 'drill'); S.view = 'book'; render(); setHash(); },
  // what a tap on a row's switch does: something on (all of it or a part) goes off, something off comes on
  flip(key, kind, s){
    const T = this.tree(s).T; let lines = null, name = '';
    if (kind === 'g'){ const g = (this.groups(s) || []).find(g => g.key === key); if (!g) return; const off = this.stateOf(this.tally(s, this.groupLines(g))) === 'off';
      return this.set(g.xs.map(x => [x.key, off]), {always: true, words: `${g.name}: all ${off ? 'on' : 'off'}`}); }
    if (kind === 'c'){ const x = T.find(x => x.key === key); lines = x && this.linesOf(x); name = x && x.C.name; }
    else if (kind === 'l'){ for (const x of T){ const y = x.les.find(y => y.L.id === key); if (y){ lines = y.lines; name = y.L.title; break; } } }
    else lines = [{id: key}];
    if (!lines) return; const st = this.stateOf(this.tally(s, lines));
    this.set([[kind === 'l' ? this.lk(key) : key, st === 'off']], kind === 'n' ? null : {words: `${name}: all ${st === 'off' ? 'on' : 'off'}`});
  },
  side(s, on){ this.set(this.tree(s).T.map(x => [x.key, on]), {always: true, words: `${sideName(s)}: all ${on ? 'on' : 'off'}`}); },
  // every other opening of the colour off; this one as it stands (on, if all of it was off)
  only(s, key){
    const T = this.tree(s).T, x = T.find(x => x.key === key); if (!x) return;
    const sets = T.filter(y => y !== x).map(y => [y.key, false]); if (!this.tally(s, this.linesOf(x))[0]) sets.push([key, true]);
    this.set(sets, {always: true, words: `Only ${x.C.name} with ${sideName(s)}`});
  },
  isOnly(s, key){ const T = this.tree(s).T; return T.length > 1 && T.every(x => (x.key === key) === !!this.tally(s, this.linesOf(x))[0]); },

  // ---- the page
  // a switch over several lines can be on, off or a part of them: a checkbox to a screen reader; a line's is a switch
  swHTML(key, kind, s, st, name){
    return `<button type="button" class="bksw ${st}" role="${kind === 'n' ? 'switch' : 'checkbox'}" aria-checked="${st === 'on' ? 'true' : st === 'off' ? 'false' : 'mixed'}" aria-label="${esc(name)}" data-tip="${st === 'off' ? 'Switch on' : 'Switch off'}" data-bksw="${kind}:${s}:${esc(key)}"><i class="knob" aria-hidden="true"></i></button>`;
  },
  countWords(t){ return t[0] === t[1] ? plural(t[1], 'line') : !t[0] ? `${plural(t[1], 'line')} · off` : `${t[0]} of ${plural(t[1], 'line')} on`; },
  STATE: {new: 'New', slip: 'Slipped', learn: 'Learning', solid: 'Known'},
  openHTML(id, s, name){ return `<button type="button" class="bkgo" data-bkline="${esc(id)}" data-bks="${s}" aria-label="Open ${esc(name)}">Open<i aria-hidden="true">›</i></button>`; },
  opHTML(s, x){
    const lines = this.linesOf(x), t = this.tally(s, lines), st = this.stateOf(t), open = !!S.bkOpen[x.key], only = this.isOnly(s, x.key);
    const body = !open ? '' : `<div class="bkles">
      ${this.tree(s).T.length > 1 ? `<p class="bkonly">${only ? `<span>Only this is on with ${sideName(s)}</span>` : `<button type="button" class="btn small" data-bkonly="${s}:${esc(x.key)}">Drill only this with ${sideName(s)}</button>`}</p>` : ''}
      ${x.les.map(y => {
      const lt = this.tally(s, y.lines), ls = this.stateOf(lt), one = y.lines.length === 1, lo = !one && !!S.bkOpen[y.L.id];
      // a lesson with one line is that line: its row opens the lesson, with nothing to unfold
      const name = one ? `<span class="bkname flat"><span class="bkt"><b>${esc(y.L.title)}</b><small>${this.STATE[Train.state(y.lines[0].id)]}${lt[0] ? '' : ' · off'}</small></span></span>${this.openHTML(y.lines[0].id, s, y.L.title)}`
        : `<button type="button" class="bkname" data-bkopen="${esc(y.L.id)}" aria-expanded="${lo}"><span class="bkt"><b>${esc(y.L.title)}</b><small>${this.countWords(lt)}</small></span><i class="bkchev" aria-hidden="true"></i></button>`;
      return `<div class="bkle ${ls} ${lo ? 'open' : ''}"><div class="bkrow">${name}${this.swHTML(y.L.id, 'l', s, ls, y.L.title)}</div>
        ${lo ? `<ul class="bklines">${y.lines.map(l => { const on = this.on(s, l.id), nm = l.main ? 'Main line' : l.title, k = Train.state(l.id);
          return `<li class="bkline ${on ? 'on' : 'off'}"><span class="bklname"><i class="bkdot k-${k}" aria-hidden="true"></i><span class="bkt"><b>${esc(nm)}</b><small>${this.STATE[k]}${on ? '' : ' · off'}</small></span></span>${this.openHTML(l.id, s, nm)}${this.swHTML(l.id, 'n', s, on ? 'on' : 'off', nm)}</li>`; }).join('')}</ul>` : ''}</div>`; }).join('')}</div>`;
    const meter = withBook(s, () => Train.meterHTML(Train.tally(lines.map(l => l.id))));
    return `<div class="bkop ${st} ${open ? 'open' : ''}"><div class="bkrow"><button type="button" class="bkname" data-bkopen="${esc(x.key)}" aria-expanded="${open}">${chTileBoard(s, x.C)}<span class="bkt"><b>${esc(x.C.name)}</b><small>${this.countWords(t)}</small>${meter}</span><i class="bkchev" aria-hidden="true"></i></button>${this.swHTML(x.key, 'c', s, st, x.C.name)}</div>${body}</div>`;
  },
  // A colour that holds an opening added beside the others (the Queen's Gambit beside the e-pawn) is listed in groups,
  // each with one switch over its openings: the opening being learnt is one tap from being all the app asks for.
  // A group is only a way to set its openings' switches at once: nothing is kept for it.
  groups(s){
    if (typeof packSlots !== 'function') return null; const T = this.tree(s).T, G = [], used = new Set(); let base = null;
    for (const {slot, D, v} of packSlots()){
      if (D.side !== s || !slotOn(D, slot) || (v.packs[v.default] || []).length) continue;
      const id = packOf(D, slot), chs = new Set(v.packs[id] || []), xs = T.filter(x => chs.has(x.C.id)); if (!xs.length) continue;
      const of = (sl, pk) => { const C = CATALOG.find(x => x.slot === sl); return (C && C.opts.find(o => o.id === pk)) || {}; }, o = of(slot, id);
      xs.forEach(x => used.add(x)); G.push({key: slot, name: o.title || o.name || id, xs});
      if (!base && v.within) base = of(v.within[0], v.within[1]).group || null;
    }
    const rest = T.filter(x => !used.has(x)); if (!G.length || !rest.length) return null;
    return [{key: 'base', name: base || 'The others', xs: rest}].concat(G);
  },
  groupLines(g){ return g.xs.flatMap(x => this.linesOf(x)); },
  groupHTML(s, g){
    const st = this.stateOf(this.tally(s, this.groupLines(g))), on = g.xs.filter(x => this.tally(s, this.linesOf(x))[0]).length, n = g.xs.length;
    return `<div class="bkgrp ${st}"><span class="bkgn"><b>${esc(g.name)}</b><small>${on === n ? plural(n, 'opening') : !on ? `${plural(n, 'opening')} · off` : `${on} of ${plural(n, 'opening')} on`}</small></span>${this.swHTML(g.key, 'g', s, st, g.name)}</div>`;
  },
  colHTML(s){
    const T = this.tree(s).T, c = this.count(s), G = this.groups(s);
    return `<section class="bkcol" aria-label="${sideName(s)}"><div class="bkcolhd"><span class="bkch">${colHead(s)}<span class="bkcn">${c[0] === c[1] ? plural(c[1], 'line') : `${c[0]} of ${plural(c[1], 'line')} on`}</span></span><span class="spacer"></span>
      <button type="button" class="btn small" data-bkside="${s}:1" ${c[0] === c[1] ? 'disabled' : ''}>All on</button><button type="button" class="btn small" data-bkside="${s}:0" ${c[0] ? '' : 'disabled'}>All off</button></div>
      ${G ? G.map(g => this.groupHTML(s, g) + g.xs.map(x => this.opHTML(s, x)).join('')).join('') : T.map(x => this.opHTML(s, x)).join('')}${typeof bookAddHTML === 'function' ? bookAddHTML(s) : ''}</section>`;
  },
  render(){
    S.bkOpen = S.bkOpen || {};
    const [n, all] = this.total(), [on, ops] = this.ops(), from = S.bookFrom === 'sandbox' ? 'sandbox' : 'drill';
    view.innerHTML = `<div class="crumbs">${upBtn(from === 'sandbox' ? 'Sandbox' : 'Train', `data-go="${from}"`)}<span class="where">Your book</span></div>
      <div class="bkpage">
        <header class="bkhd"><div class="bkhx"><h2>Your book</h2><p>Switch off what you're not working on. Nothing is lost.</p></div>
          <div class="bksum" role="status" aria-live="polite"><b class="tnum">${on}</b><span>of ${plural(ops, 'opening')} on</span><small>${n === all ? `${all.toLocaleString()} lines` : `${n.toLocaleString()} of ${all.toLocaleString()} lines`}</small><i class="bkbar" aria-hidden="true"><i style="width:${all ? Math.max(n ? 2 : 0, Math.round(n / all * 100)) : 0}%"></i></i></div></header>
        <div class="bkcols">${this.colHTML('w')}${this.colHTML('b')}</div>
      </div>`;
  },
  // every tap on the page (one listener, set once)
  wire(){
    document.addEventListener('click', e => {
      const b = e.target.closest('[data-book]'); if (b){ e.preventDefault(); const sh = document.getElementById('setSheet'); if (sh && !sh.hidden) Settings.close(); if (typeof Help !== 'undefined' && Help.isOpen && Help.isOpen()) Help.close(); this.open(b.dataset.book || null); return; }
      if (S.view !== 'book') return;
      const t = e.target.closest('[data-bksw],[data-bkopen],[data-bkside],[data-bkonly],[data-bkline]'); if (!t || !view.contains(t)) return;
      // the page is drawn again; the thing tapped keeps the focus (a keyboard goes on from where it was)
      const keep = sel => { this.render(); const el = sel && view.querySelector(sel); if (el) el.focus({preventScroll: true}); };
      if (t.dataset.bksw){ const [kind, s, ...k] = t.dataset.bksw.split(':'); this.flip(k.join(':'), kind, s); keep(`[data-bksw="${CSS.escape(t.dataset.bksw)}"]`); }
      else if (t.dataset.bkopen){ const k = t.dataset.bkopen; S.bkOpen[k] = !S.bkOpen[k]; keep(`[data-bkopen="${CSS.escape(k)}"]`); }
      else if (t.dataset.bkonly){ const [s, ...k] = t.dataset.bkonly.split(':'); this.only(s, k.join(':')); keep(`[data-bkopen="${CSS.escape(k.join(':'))}"]`); }
      else if (t.dataset.bkline){ useSide(t.dataset.bks); openLine(t.dataset.bkline, undefined, 'book'); }
      else if (t.dataset.bkside && t.dataset.bkside.includes(':')){ const [s, on] = t.dataset.bkside.split(':'); this.side(s, on === '1'); keep(`[data-bkside="${s}:${on === '1' ? 0 : 1}"]`); }
    });
  },
};
Lines.wire();
