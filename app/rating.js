/* Ratings and the Social tab (inlined after app/train.js).

   Two ratings on a chess.com-like scale, worked out from the progress record, so every device shows the same number.
   What is stored is one snapshot a day of each (d.rt: {o, e}, day -> [rating, when]; merged per day as the newest), for
   the change since yesterday and the best so far.

   Both are performance ratings, the rating at which a set of games' expected score is the score they had, starting
   from a few draws against 1000 (five for the opening rating, three for the ending one): with few games each new one
   moves the rating a long way, and as they add up it settles, as a new player's rating does.

   Openings: every line of the books in play that you have played from memory is a game against the line (up to three
   games each: its last results, read from its record), its own rating being how many moves of yours it asks for and
   how rare it is (`diff`). A clean line wins, a slip loses, and a line left past its review fades towards a loss, as a
   memory fades unpractised. A new player is rated after ten lines (NEED): until then the cards say how many to go,
   the rating is not on the leaderboard and earns no badge. Snapshots of the opening rating before Rating.FROM were of
   the rating as it was then (a share of the book known) and are not read.

   Endings: each position played is a game against its own rating (the lichess puzzle scale), won or held without a
   slip scoring 1, otherwise 0, each counted up to three times.

   The Social tab is a leaderboard of both: you, the players of the website (a row each in the leaderboard table,
   supabase/leaderboard.sql, read and written only while signed in, and only for a player who has not switched it off in
   Settings), the three coaches, and practice rivals. A rival's rating takes a small step every day, the same step on
   every device (a hash of its name and the day), drawn back toward where it started and never under 100; a line under
   the board says the rivals are there. The page is the board and, beside it, you: your number, your place, the next
   badge, the players either side and what moves the number. */
const RT_EPOCH = Date.UTC(2026, 10, 1);       // the day the rivals' ratings start from
const Rating = {
  STR: [.15, .35, .55, .72, .87, 1], NEED: 10,
  FROM: '2026-12-05',          // the first day of the opening rating as a rating of games: snapshots before it were of the old kind
  _c: {}, t: 0,
  // a line's knowledge today: nothing while new; its box's strength, faded once it is overdue (Train reads it)
  know(r, now){ return !r || !r.seen ? 0 : this.STR[Math.min(5, r.box || 0)] * this.fade(r, now); },
  // a memory unpractised: by half every two of the line's intervals past its review (three days for a line slipped on)
  fade(r, now){ const box = Math.min(5, r.box || 0), over = Math.max(0, now - (r.due || now)); return Math.pow(.5, over / (box ? 2 * INTERVALS[box] * DAY : 3 * DAY)); },
  // how often a game goes down a line of book s, read from the book itself (no book needs to be loaded: this runs at boot too)
  reach(s, id){
    const B = BOOKS[s], c = B._rch || (B._rch = new Map()); if (c.has(id)) return c.get(id);
    const l = (B.lineMap || (B.lineMap = Object.fromEntries(B.lines.map(x => [x.id, x]))))[id], me = s === 'w' ? 1 : 0; let p = 1;
    if (l) for (const i of l.n){ const nd = B.nodes[i]; if (nd && nd.w !== me && nd.q) p *= nd.q; }
    c.set(id, p); return p;
  },
  // a line's own rating: 750, 30 for every move of yours it asks for (up to sixteen), and up to 250 more the rarer it is
  // among the book's lines (by how often a game goes down it: the commonest none, the rarest all of it). A short main
  // line is about 850, a long side line about 1,450; the book's lines are about 1,150 on average.
  diff(s, id){
    const B = BOOKS[s]; if (!B) return 1100;
    if (B._difOf !== B.drillable){
      const me = s === 'w' ? 1 : 0, ids = B.drillable || [], lm = new Map(B.lines.map(l => [l.id, l])), by = ids.map(x => [x, this.reach(s, x)]).sort((a, b) => b[1] - a[1]);
      const pct = new Map(by.map(([x], i) => [x, by.length > 1 ? i / (by.length - 1) : 0]));
      B._dif = new Map(ids.map(x => { const l = lm.get(x); let mine = 0; if (l) for (const i of l.n){ const nd = B.nodes[i]; if (nd && nd.w === me && nd.u) mine++; }
        return [x, Math.round(750 + 30 * Math.min(mine, 16) + 250 * (pct.get(x) || 0))]; }));
      B._difOf = B.drillable;
    }
    return B._dif.get(id) || 1100;
  },
  // a line's last games (up to three) and what they scored: the clean runs since its last slip are wins, the slip before
  // them a loss, any before that scored at the line's own rate; the whole faded by the time past its review
  games(r, now){
    const n = Math.min(3, r.seen || 0); if (!n) return null;
    const box = r.box || 0, w = Math.min(box, n), l = r.seen > box && n > w ? 1 : 0, rest = n - w - l;
    const p = rest ? Math.max(0, Math.min(1, ((r.clean || 0) - box) / Math.max(1, r.seen - box - 1))) : 0;
    return [n, (w + rest * p) / n * this.fade(r, now)];
  },
  // the lines of the books in play played from memory so far
  played(){ let n = 0; for (const s of ['w', 'b']){ const B = BOOKS[s]; if (!B || !B.drillable) continue; for (const id of B.drillable){ const r = Prog.rec(id); if (r && r.seen) n++; } } return n; },
  rated(k){ return k === 'e' || this.now().n >= this.NEED; },
  // the rating at which these games' expected score is the score they had
  perf(xs){
    let lo = 100, hi = 3000;
    for (let k = 0; k < 36; k++){ const m = (lo + hi) / 2; let e = 0, sc = 0; for (const [rr, n, s] of xs){ e += n / (1 + Math.pow(10, (rr - m) / 400)); sc += n * s; } if (e < sc) lo = m; else hi = m; }
    return Math.round((lo + hi) / 2);
  },
  opening(now = Date.now()){
    const xs = [[1000, 5, .5]];
    for (const s of ['w', 'b']){ const B = BOOKS[s]; if (!B || !B.drillable) continue;
      for (const id of B.drillable){ const r = Prog.rec(id), g = r && this.games(r, now); if (g) xs.push([this.diff(s, id), g[0], g[1]]); } }
    return this.perf(xs);
  },
  ending(){
    if (typeof EGD === 'undefined' || !EGD) return 1000;
    const its = this._its || (this._its = new Map(EGD.items.map(i => [i.id, i]))), p = (Prog.d.end || {}).p || {}, xs = [[1000, 3, .5]];
    for (const id in p){ const it = its.get(id), r = p[id]; if (!it || !r || !r[0]) continue; xs.push([it.r || 1200, Math.min(3, r[0]), (r[1] || 0) / r[0]]); }
    return this.perf(xs);
  },
  // both, worked out again when the record or the hour changes (a line fades by the hour, not by the second); _v counts
  // the saves, so two saves in one millisecond still count as two changes
  now(){
    const c = this._c, k = `${Prog.d.updated || 0}:${this._v || 0}:${Math.floor(Date.now() / 36e5)}:${(BOOKS.w || {}).drillable ? BOOKS.w.drillable.length : 0}:${(BOOKS.b || {}).drillable ? BOOKS.b.drillable.length : 0}`;
    if (c.k !== k){ try { const o = this.opening(), e = this.ending(), n = this.played(); c.k = k; c.o = o; c.e = e; c.n = n; } catch(err){ console.error('rating', err); if (c.o === undefined){ c.o = 1000; c.e = 1000; c.n = 0; } } }
    return {o: c.o, e: c.e, n: c.n};
  },
  // today's snapshot of each, written when it changed (true then); the newest sixty days are kept. No opening snapshot
  // until the player is rated.
  note(){
    const r = this.now(), rt = Prog.d.rt || (Prog.d.rt = {}), t = dayKey(0), at = Date.now(); let ch = false;
    for (const k of ['o', 'e']){ if (!this.rated(k)) continue;
      const m = rt[k] || (rt[k] = {}), v = m[t]; if (!v || v[0] !== r[k]){ m[t] = [r[k], at]; ch = true; }
      const ks = Object.keys(m).sort(); while (ks.length > 60) delete m[ks.shift()]; }
    return ch;
  },
  // the snapshots that count (for the opening rating, from the day it became a rating of games)
  snaps(k){ const m = (Prog.d.rt || {})[k] || {}, out = {}; for (const d in m) if (k !== 'o' || d >= this.FROM) out[d] = m[d]; return out; },
  // the last snapshot before today, and the change since
  prev(k){ const m = this.snaps(k), t = dayKey(0), ks = Object.keys(m).filter(x => x < t).sort(); return ks.length ? m[ks[ks.length - 1]][0] : null; },
  change(k){ if (!this.rated(k)) return 0; const p = this.prev(k); return p === null ? 0 : this.now()[k] - p; },
  best(k){ if (!this.rated(k)) return 0; return Math.max(this.now()[k], ...Object.values(this.snaps(k)).map(v => v[0] || 0)); },
  // the days' snapshots, oldest first (today's from now)
  series(k, n = 30){ const m = this.snaps(k); if (this.rated(k)) m[dayKey(0)] = [this.now()[k]]; return Object.keys(m).sort().slice(-n).map(d => m[d][0]); },
  fmt: n => Math.round(n).toLocaleString('en-US'),
  deltaHTML(d, words){ if (!d) return ''; return `<span class="rdelta ${d > 0 ? 'up' : 'down'}" aria-label="${d > 0 ? 'up' : 'down'} ${Math.abs(d)} today">${d > 0 ? '▲' : '▼'} ${Math.abs(d)}${words ? ' today' : ''}</span>`; },
  // a line of the days, for beside the number (no axis: the number says it)
  spark(k){
    const v = this.series(k, 30); if (v.length < 2) return '';
    const lo = Math.min(...v), hi = Math.max(...v), sp = Math.max(8, hi - lo), w = 120, h = 34;
    const pts = v.map((x, i) => `${(i / (v.length - 1) * w).toFixed(1)},${(h - 3 - (x - lo) / sp * (h - 6)).toFixed(1)}`).join(' ');
    return `<svg class="rspark" viewBox="0 0 ${w} ${h}" aria-hidden="true"><polyline points="${pts}" fill="none" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  },
  // before ten lines: how many to go, as a bar
  soonHTML(){ const n = Math.min(this.NEED, this.now().n); return `<span class="rsoon"><b>Rated after ${this.NEED} lines</b><span class="tnum">${n} of ${this.NEED} played</span><i class="rbar" aria-hidden="true"><i style="width:${n / this.NEED * 100}%"></i></i></span>`; },
  // the rating in one line, for a page's header (the Endings tab's): its name, the number, today's change, the way to the board
  statHTML(k){
    const name = k === 'o' ? 'Opening rating' : 'Ending rating', lb = `<button type="button" class="linkish" data-go="social">Leaderboard</button>`;
    if (!this.rated(k)) return `<div class="rstat"><span class="kicker">${name}</span><span class="rwait">after ${this.NEED} lines</span>${lb}</div>`;
    return `<div class="rstat"><span class="kicker">${name}</span><b class="tnum">${this.fmt(this.now()[k])}</b>${this.deltaHTML(this.change(k))}${lb}</div>`;
  },
  // the card on Train's page (k: 'o') and on a phone's Endings tab (k: 'e')
  cardHTML(k){
    const kick = `<p class="kicker">${k === 'o' ? 'Opening rating' : 'Ending rating'}</p>`;
    if (!this.rated(k)) return `<div class="rcard soon"><div class="rnum">${kick}${this.soonHTML()}</div><div class="rside"><button type="button" class="linkish" data-go="social">Leaderboard</button></div></div>`;
    const r = this.now()[k], d = this.change(k), b = this.best(k);
    return `<div class="rcard"><div class="rnum">${kick}<b class="tnum">${this.fmt(r)}</b>${this.deltaHTML(d, true)}</div>
      ${this.spark(k)}<div class="rside"><span class="rbest">Best <b class="tnum">${this.fmt(b)}</b></span><button type="button" class="linkish" data-go="social">Leaderboard</button></div></div>`;
  }
};
// a snapshot a moment after the record changes (a line played, an ending won), and then the leaderboard row
(function(){ const save = Prog.save; Prog.save = function(...a){ Rating._v = (Rating._v || 0) + 1; const out = save.apply(this, a); clearTimeout(Rating.t); Rating.t = setTimeout(() => { if (Rating.note()){ save.apply(Prog, []); Lead.push(); } }, 1200); return out; }; })();

const LEAD_BOTS = [
  // [id, name, opening base, ending base, how far a day moves it, coach]: the three coaches, legends of the game with a
  // twist, and players named the way players name themselves (never a living person's name)
  ['pip', 'Pip the knight', 1310, 1180, 9, 'knight'], ['rocco', 'Rocco the rook', 1460, 1640, 7, 'rook'], ['dot', 'Dot the pawn', 1090, 990, 11, 'pawn'],
  ['capa', 'José Raúl Capablanka', 2030, 2260, 6], ['tal', 'Mikhail Tal-ented', 1890, 1490, 14], ['morphy', 'Paul Morphling', 1970, 1710, 8], ['fisch', 'Bobby Fisherman', 2090, 1880, 7],
  ['alekh', 'Alexander Alekhinda', 1830, 1770, 9], ['lasker', 'Emanuel Laser Tag', 1700, 1960, 8], ['steinitz', 'Wilhelm Steinitzel', 1610, 1530, 10], ['petro', 'Tigran Petrosiesta', 1540, 1840, 5],
  ['botv', 'Mikhail Botvinnicks', 1770, 1690, 6], ['philidor', 'François-André Philiboar', 1380, 1720, 7], ['nimzo', 'Aron Nimzo-witty', 1600, 1410, 12], ['menchik', 'Vera Menchick-pea', 1520, 1480, 8],
  ['enpass', 'EnPassantPete', 1180, 1050, 15], ['fried', 'friedliver_fiona', 1260, 980, 14], ['zug', 'ZugzwangZoe92', 1120, 1350, 10], ['blunder', 'SirBlundersAlot', 860, 790, 16],
  ['castle', 'castle_early_carl', 990, 1110, 9], ['fork', 'Forky_McForkface', 1050, 920, 15], ['scholar', 'ScholarsMateSam', 930, 840, 14], ['bishop', 'badbishop_barb', 1210, 1260, 11],
  ['storm', 'pawnstorm_88', 1340, 1150, 12], ['owl', 'KnightOwl_2009', 1420, 1300, 10], ['e4', 'e4_enjoyer', 1250, 1020, 13], ['lift', 'Rook_Lift', 1560, 1620, 9],
  ['lad', 'TheLondonLad', 1380, 1210, 10], ['bong', 'BongcloudBenny', 760, 880, 17], ['hippo', 'hippo_defence', 1150, 1240, 11], ['tempo', 'tempo_thief', 1490, 1370, 9],
  ['mate2', 'MateInTwoMax', 1640, 1550, 8], ['dragon', 'DragonSlayer_22', 1720, 1430, 11], ['hpawn', 'h_pawn_harry', 1030, 1100, 13], ['gambit', 'gambit_greg', 1300, 1080, 14]
];
const Lead = {
  rows: null, at: 0, busy: false, err: '', pushed: 0, sent: '',
  board: 'o',
  day(){ return Math.max(0, Math.floor((Date.now() - RT_EPOCH) / DAY)); },
  hash(s){ let h = 2166136261; for (let i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; },
  // a rival's rating on a day: its walk from the start, a small step a day, drawn back toward its base, never under 100
  bot(b, k, day){
    const base = b[k === 'o' ? 2 : 3], v = b[4]; let r = base;
    for (let d = 1; d <= day; d++){ const u = this.hash(b[0] + k + d) / 4294967296 * 2 - 1; r = Math.max(100, r + Math.round(u * v - (r - base) * .08)); }
    return r;
  },
  // what this player is called on the board: the chess account they linked (the house player's own), else a short id
  me(){
    let n = '';
    if (typeof PERSONA !== 'undefined' && PERSONA === 'house') n = HOUSE_ACCT.user;
    else { const m = typeof Product !== 'undefined' && Product.me && Product.me(), s = m && m.src; n = s && s.user ? s.user : ''; }
    if (!n && Cloud.user) n = 'Player ' + String(Cloud.user.id).replace(/[^a-z0-9]/gi, '').slice(0, 4).toUpperCase();
    return (n || 'You').replace(/[^\w .'-]/g, '').slice(0, 24);
  },
  on(){ return SET.lb !== false; },
  can(){ return !!(Cloud.sb && Cloud.user); },
  // the other players of the website, read while signed in: at most every two minutes, and after a failed read (the
  // table not made yet, no connection) not again for five. The board is drawn again only when what was read changed.
  async fetch(force){
    if (!this.can() || this.busy || (!force && this.at && Date.now() - this.at < (this.err ? 3e5 : 12e4))) return;
    this.busy = true; const was = JSON.stringify(this.rows) + this.err;
    try {
      const q = await Cloud.sb.from('leaderboard').select('user_id,name,opening,ending,updated_at').order(this.board === 'o' ? 'opening' : 'ending', {ascending: false}).limit(100);
      if (q.error) throw q.error;
      this.rows = (q.data || []).filter(r => r.user_id !== Cloud.user.id); this.err = '';
    } catch(e){ this.rows = this.rows || []; this.err = 'off'; }
    this.at = Date.now(); this.busy = false;
    if (S.view === 'social' && JSON.stringify(this.rows) + this.err !== was) renderSocial();
  },
  // this player's row: written when a rating changes (at most once a minute), taken off when switched off in Settings.
  // Before ten lines the opening rating is not written (it goes as 1000).
  async push(force){
    if (!this.can()) return;
    try {
      if (!this.on()){ if (this.sent !== 'off'){ await Cloud.sb.from('leaderboard').delete().eq('user_id', Cloud.user.id); this.sent = 'off'; } return; }
      const r = Rating.now(), row = {user_id: Cloud.user.id, name: this.me(), opening: Rating.rated('o') ? r.o : 1000, ending: r.e}, key = JSON.stringify(row);
      if (!force && (key === this.sent || Date.now() - this.pushed < 6e4)) return;
      this.pushed = Date.now();
      const q = await Cloud.sb.from('leaderboard').upsert(row); if (!q.error) this.sent = key;
    } catch(e){}
  },
  // everyone on one board, best first: you (once rated), the players read, the coaches and the rivals
  list(k){
    const day = this.day(), r = Rating.now(), out = [];
    if (Rating.rated(k)) out.push({you: true, name: this.me(), r: r[k], d: Rating.change(k)});
    for (const p of (this.rows || [])) if (p && p.name) out.push({name: String(p.name).slice(0, 24), r: +(k === 'o' ? p.opening : p.ending) || 1000, d: 0, real: true});
    for (const b of LEAD_BOTS){ const t = this.bot(b, k, day); out.push({bot: true, coach: b[5] || null, name: b[1], r: t, d: t - this.bot(b, k, Math.max(0, day - 1))}); }
    return out.sort((a, b) => b.r - a.r || (a.you ? -1 : b.you ? 1 : 0));
  }
};

function renderSocial(){
  const k = Lead.board, L = Lead.list(k), at = L.findIndex(x => x.you), you = at >= 0 ? L[at] : null, n = L.length, R = Rating.now(), word = k === 'o' ? 'opening' : 'ending';
  const av = x => x.coach ? `<span class="sav cch">${knightSVG('', x.coach)}</span>` : `<span class="sav ${x.you ? 'you' : ''}" style="--h:${Lead.hash(x.name) % 360}">${esc((x.name.match(/[A-Za-z]/) || ['?'])[0].toUpperCase())}</span>`;
  const row = (x, i) => `<li class="socrow ${x.you ? 'me' : ''}"><span class="srank tnum">${i + 1}</span>${av(x)}<span class="sname"><b>${esc(x.name)}</b>${x.you ? '<span class="chip good">You</span>' : ''}</span><span class="srat tnum">${Rating.fmt(x.r)}</span><span class="sdel">${Rating.deltaHTML(x.d)}</span></li>`;
  const meAv = av({you: true, name: Lead.me()});
  // you, beside the board: the number and the place, or before ten lines how many to go
  const meCard = you ? `<div class="socme">${meAv}<div class="smnum"><p class="kicker">Your ${word} rating</p><b class="tnum">${Rating.fmt(you.r)}</b>${Rating.deltaHTML(you.d, true)}</div>
      <div class="socpos"><b class="tnum">#${at + 1}</b><span>of ${n}</span></div>${Rating.spark(k) ? `<div class="smspark">${Rating.spark(k)}<span>Best <b class="tnum">${Rating.fmt(Rating.best(k))}</b></span></div>` : ''}</div>`
    : `<div class="socme soon">${meAv}<div class="smnum"><p class="kicker">Your opening rating</p>${Rating.soonHTML()}</div><button class="btn small primary" data-go="drill">Train</button></div>`;
  // the next badge: every hundred from 1,100
  const nx = you ? Math.max(1100, Math.floor(you.r / 100) * 100 + 100) : 0, nB = nx && typeof BADGES !== 'undefined' && BADGES.find(B => B.id === `r${k}${nx / 100}`);
  const next = nB ? `<div class="socbox socnext"><span class="snmed">${medalSVG('locked', nB.glyph)}</span><div><p class="kicker">Next badge</p><b>${esc(nB.name)}</b><span class="tnum">${Rating.fmt(nx - you.r)} to go</span>
      <i class="rbar" aria-hidden="true"><i style="width:${Math.max(4, Math.min(100, (you.r - (nx - 100)) / 100 * 100))}%"></i></i></div></div>` : '';
  // the players either side of you
  const near = you && n > 1 ? `<div class="socbox socnear"><p class="kicker">Either side of you</p><ol>${[at - 1, at + 1].filter(i => i >= 0 && i < n).map(i => `<li>${av(L[i])}<span class="sname"><b>${esc(L[i].name)}</b></span><span class="tnum">${Rating.fmt(Math.abs(L[i].r - you.r))} ${i < at ? 'ahead' : 'behind'}</span></li>`).join('')}</ol></div>` : '';
  // what moves the number, with the button that does it
  const due = k === 'o' ? Prog.dueCount() : 0;
  const climb = `<div class="socbox socclimb"><p class="kicker">What moves it</p>${bullets(k === 'o' ? ['Every line you play from memory is a game against it: clean wins, a slip loses', 'A line left past its review counts for less each day', 'Early games move it a long way, later ones less'] : ['Every ending is a game against its rating: won or held without a slip wins it', 'Endings rated above you count for more'])}
      <button class="btn small ${due ? 'primary' : ''}" data-go="${k === 'o' ? 'drill' : 'endings'}">${k === 'o' ? (due ? `Train · ${plural(due, 'line')} due` : 'Train') : 'Play an ending'}</button></div>`;
  const signIn = Cloud.sb && !Cloud.user ? '<p class="socnote">Sign in to see the other players and to be on the board yourself.</p>' : Cloud.sb && Lead.on() === false ? '<p class="socnote">You are hidden from the other players (Settings).</p>' : '';
  view.innerHTML = `<section class="soc">
    <div class="socmain"><div class="sochead"><h2>Leaderboard</h2>${segHTML([['lbo', 'Openings'], ['lbe', 'Endings']], 'lb' + k, 'socb')}</div>
      <ol class="soclist" aria-label="${k === 'o' ? 'Opening ratings' : 'Ending ratings'}">${L.map(row).join('')}</ol>
      ${signIn}<p class="socnote">Practice rivals and the coaches fill out the board: they play a little every day.</p></div>
    <aside class="socside">${meCard}${next}${near}${climb}</aside></section>`;
  view.querySelectorAll('[data-socb]').forEach(b => b.onclick = () => { const v = b.dataset.socb.slice(2); if (v === Lead.board) return; Lead.board = v; renderSocial(); Lead.fetch(true); });
  Lead.fetch();
}
