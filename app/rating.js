/* Ratings and the Social tab (inlined after app/train.js).

   Two ratings on a chess.com-like scale, both starting at 1000, both worked out from the progress record, so every
   device shows the same number. What is stored is one snapshot a day of each (d.rt: {o, e}, day -> [rating, when];
   merged per day as the newest), for the change since yesterday and the best so far.

   Openings: how much of your book you would play from memory today. Every line of the books in play counts, the ones a
   game goes down more often for more (by the square root of how often: the other side's moves as players play them,
   so the commonest lines weigh most without one short line outweighing hundreds; White's book and Black's count the
   same), by how well it is known: its box in the spaced reviews (a line slipped on last time counts for a little, one
   clean five times running in full), faded once it is overdue (by half every two of its intervals, as a memory fades
   unpractised). The rating is 1000 plus 2000 times that share: the course's main lines held are about 1200, every line
   of the book clean once about 1700, all of it solid 3000. Getting a line clean and keeping it so moves it up; a slip,
   which sends a line back to the first box, and lines left past their review move it down.

   Endings: a performance rating over the endings played: each position is a game against its own rating (the lichess
   puzzle scale), won or held without a slip scoring 1, otherwise 0, with each position counted up to three times and
   three draws against 1000 to start. It is the rating at which those games' expected score is the score they had.

   The Social tab is a leaderboard of both: you, the players of the website (a row each in the leaderboard table,
   supabase/leaderboard.sql, read and written only while signed in, and only for a player who has not switched it off in
   Settings), and a few dozen bots. A bot's rating takes a small step every day, the same step on every device (a hash
   of its name and the day), drawn back toward where it started and never under 100. Bots are marked as bots. */
const RT_EPOCH = Date.UTC(2026, 10, 1);       // the day the bots' ratings start from
const Rating = {
  STR: [.15, .35, .55, .72, .87, 1],
  _c: {}, t: 0,
  // a line's knowledge today: nothing while new; its box's strength, faded once it is overdue
  know(r, now){
    if (!r || !r.seen) return 0;
    const box = Math.min(5, r.box || 0), over = Math.max(0, now - (r.due || now));
    return this.STR[box] * Math.pow(.5, over / (box ? 2 * INTERVALS[box] * DAY : 3 * DAY));
  },
  // how often a game goes down a line of book s, read from the book itself (no book needs to be loaded: this runs at boot too)
  reach(s, id){
    const B = BOOKS[s], c = B._rch || (B._rch = new Map()); if (c.has(id)) return c.get(id);
    const l = (B.lineMap || (B.lineMap = Object.fromEntries(B.lines.map(x => [x.id, x]))))[id], me = s === 'w' ? 1 : 0; let p = 1;
    if (l) for (const i of l.n){ const nd = B.nodes[i]; if (nd && nd.w !== me && nd.q) p *= nd.q; }
    c.set(id, p); return p;
  },
  // the share of a book you would play from memory today
  side(s, now){
    const B = BOOKS[s]; if (!B || !B.drillable) return 0;
    let W = 0, K = 0; for (const id of B.drillable){ const w = Math.sqrt(Math.max(this.reach(s, id), 1e-4)); W += w; K += w * this.know(Prog.rec(id), now); }
    return W ? K / W : 0;
  },
  opening(now = Date.now()){ return Math.round(1000 + 2000 * (this.side('w', now) + this.side('b', now)) / 2); },
  ending(){
    if (typeof EGD === 'undefined' || !EGD) return 1000;
    const its = this._its || (this._its = new Map(EGD.items.map(i => [i.id, i]))), p = (Prog.d.end || {}).p || {}, xs = [[1000, 3, .5]];
    for (const id in p){ const it = its.get(id), r = p[id]; if (!it || !r || !r[0]) continue; xs.push([it.r || 1200, Math.min(3, r[0]), (r[1] || 0) / r[0]]); }
    let lo = 100, hi = 3000;
    for (let k = 0; k < 36; k++){ const m = (lo + hi) / 2; let e = 0, sc = 0; for (const [rr, n, s] of xs){ e += n / (1 + Math.pow(10, (rr - m) / 400)); sc += n * s; } if (e < sc) lo = m; else hi = m; }
    return Math.round((lo + hi) / 2);
  },
  // both, worked out again when the record or the hour changes (a line fades by the hour, not by the second); _v counts
  // the saves, so two saves in one millisecond still count as two changes
  now(){
    const c = this._c, k = `${Prog.d.updated || 0}:${this._v || 0}:${Math.floor(Date.now() / 36e5)}:${(BOOKS.w || {}).drillable ? BOOKS.w.drillable.length : 0}:${(BOOKS.b || {}).drillable ? BOOKS.b.drillable.length : 0}`;
    if (c.k !== k){ try { const o = this.opening(), e = this.ending(); c.k = k; c.o = o; c.e = e; } catch(err){ console.error('rating', err); if (c.o === undefined){ c.o = 1000; c.e = 1000; } } }
    return {o: c.o, e: c.e};
  },
  // today's snapshot of each, written when it changed (true then); the newest sixty days are kept
  note(){
    const r = this.now(), rt = Prog.d.rt || (Prog.d.rt = {}), t = dayKey(0), at = Date.now(); let ch = false;
    for (const k of ['o', 'e']){ const m = rt[k] || (rt[k] = {}), v = m[t]; if (!v || v[0] !== r[k]){ m[t] = [r[k], at]; ch = true; }
      const ks = Object.keys(m).sort(); while (ks.length > 60) delete m[ks.shift()]; }
    return ch;
  },
  // the last snapshot before today, and the change since
  prev(k){ const m = (Prog.d.rt || {})[k] || {}, t = dayKey(0), ks = Object.keys(m).filter(x => x < t).sort(); return ks.length ? m[ks[ks.length - 1]][0] : null; },
  change(k){ const p = this.prev(k); return p === null ? 0 : this.now()[k] - p; },
  best(k){ const m = (Prog.d.rt || {})[k] || {}; return Math.max(this.now()[k], ...Object.values(m).map(v => v[0] || 0)); },
  // the days' snapshots, oldest first (today's from now)
  series(k, n = 30){ const m = Object.assign({}, (Prog.d.rt || {})[k] || {}); m[dayKey(0)] = [this.now()[k]]; return Object.keys(m).sort().slice(-n).map(d => m[d][0]); },
  fmt: n => Math.round(n).toLocaleString('en-US'),
  deltaHTML(d, words){ if (!d) return ''; return `<span class="rdelta ${d > 0 ? 'up' : 'down'}" aria-label="${d > 0 ? 'up' : 'down'} ${Math.abs(d)} today">${d > 0 ? '▲' : '▼'} ${Math.abs(d)}${words ? ' today' : ''}</span>`; },
  // a line of the days, for beside the number (no axis: the number says it)
  spark(k){
    const v = this.series(k, 30); if (v.length < 2) return '';
    const lo = Math.min(...v), hi = Math.max(...v), sp = Math.max(8, hi - lo), w = 120, h = 34;
    const pts = v.map((x, i) => `${(i / (v.length - 1) * w).toFixed(1)},${(h - 3 - (x - lo) / sp * (h - 6)).toFixed(1)}`).join(' ');
    return `<svg class="rspark" viewBox="0 0 ${w} ${h}" aria-hidden="true"><polyline points="${pts}" fill="none" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  },
  // the card on Train's page (k: 'o') and on the Endings tab (k: 'e')
  cardHTML(k){
    const r = this.now()[k], d = this.change(k), b = this.best(k);
    return `<div class="rcard"><div class="rnum"><p class="kicker">${k === 'o' ? 'Opening rating' : 'Ending rating'}</p><b class="tnum">${this.fmt(r)}</b>${this.deltaHTML(d, true)}</div>
      ${this.spark(k)}<div class="rside"><span class="rbest">Best <b class="tnum">${this.fmt(b)}</b></span><button type="button" class="linkish" data-go="social">Leaderboard</button></div></div>`;
  }
};
// a snapshot a moment after the record changes (a line played, an ending won), and then the leaderboard row
(function(){ const save = Prog.save; Prog.save = function(...a){ Rating._v = (Rating._v || 0) + 1; const out = save.apply(this, a); clearTimeout(Rating.t); Rating.t = setTimeout(() => { if (Rating.note()){ save.apply(Prog, []); Lead.push(); } }, 1200); return out; }; })();

const LEAD_BOTS = [
  // [id, name, opening base, ending base, how far a day moves it, kind, coach]
  ['pip', 'Pip the knight', 1310, 1180, 9, 'coach', 'knight'], ['rocco', 'Rocco the rook', 1460, 1640, 7, 'coach', 'rook'], ['dot', 'Dot the pawn', 1090, 990, 11, 'coach', 'pawn'],
  ['capa', 'José Raúl Capablanka', 2030, 2260, 6], ['tal', 'Mikhail Tal-ented', 1890, 1490, 14], ['morphy', 'Paul Morphling', 1970, 1710, 8], ['fisch', 'Bobby Fisherman', 2090, 1880, 7],
  ['alekh', 'Alexander Alekhinda', 1830, 1770, 9], ['lasker', 'Emanuel Laser Tag', 1700, 1960, 8], ['steinitz', 'Wilhelm Steinitzel', 1610, 1530, 10], ['petro', 'Tigran Petrosiesta', 1540, 1840, 5],
  ['botv', 'Mikhail Bot-vinnik', 1770, 1690, 6], ['smyslov', 'Vasily Smyslow-mo', 1490, 1800, 6], ['philidor', 'François-André Philiboar', 1380, 1720, 7], ['nimzo', 'Aron Nimzo-witty', 1600, 1410, 12],
  ['rubin', 'Akiba Rubinsteam', 1650, 1870, 7], ['menchik', 'Vera Menchick-pea', 1520, 1480, 8], ['greco', 'Gioachino Greco-Roman', 1430, 1220, 13], ['anderssen', 'Adolf Andersnack', 1560, 1300, 12],
  ['enpass', 'En Passant Pete', 1180, 1050, 15], ['fried', 'Fried Liver Fiona', 1260, 980, 14], ['zug', 'Zugzwang Zoe', 1120, 1350, 10], ['blunder', 'Sir Blunders-a-Lot', 860, 790, 16],
  ['castle', 'Castle Early Carl', 990, 1110, 9], ['fork', 'Forky McForkface', 1050, 920, 15], ['scholar', 'Scholar\'s Mate Sam', 930, 840, 14], ['bishop', 'Bad Bishop Barbara', 1210, 1260, 11]
];
const Lead = {
  rows: null, at: 0, busy: false, err: '', pushed: 0, sent: '',
  board: 'o',
  day(){ return Math.max(0, Math.floor((Date.now() - RT_EPOCH) / DAY)); },
  hash(s){ let h = 2166136261; for (let i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; },
  // a bot's rating on a day: its walk from the start, a small step a day, drawn back toward its base, never under 100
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
  // the other players of the website, read while signed in (and at most every two minutes)
  async fetch(force){
    if (!this.can() || this.busy || (!force && this.rows && Date.now() - this.at < 12e4)) return;
    this.busy = true;
    try {
      const q = await Cloud.sb.from('leaderboard').select('user_id,name,opening,ending,updated_at').order(this.board === 'o' ? 'opening' : 'ending', {ascending: false}).limit(100);
      if (q.error) throw q.error;
      this.rows = (q.data || []).filter(r => r.user_id !== Cloud.user.id); this.err = ''; this.at = Date.now();
    } catch(e){ this.rows = this.rows || []; this.err = 'off'; }
    this.busy = false;
    if (S.view === 'social') renderSocial();
  },
  // this player's row: written when a rating changes (at most once a minute), taken off when switched off in Settings
  async push(force){
    if (!this.can()) return;
    try {
      if (!this.on()){ if (this.sent !== 'off'){ await Cloud.sb.from('leaderboard').delete().eq('user_id', Cloud.user.id); this.sent = 'off'; } return; }
      const r = Rating.now(), row = {user_id: Cloud.user.id, name: this.me(), opening: r.o, ending: r.e}, key = JSON.stringify(row);
      if (!force && (key === this.sent || Date.now() - this.pushed < 6e4)) return;
      this.pushed = Date.now();
      const q = await Cloud.sb.from('leaderboard').upsert(row); if (!q.error) this.sent = key;
    } catch(e){}
  },
  // everyone on one board, best first: you, the players read, the bots
  list(k){
    const day = this.day(), r = Rating.now();
    const out = [{you: true, name: this.me(), r: r[k], d: Rating.change(k)}];
    for (const p of (this.rows || [])) if (p && p.name) out.push({name: String(p.name).slice(0, 24), r: +(k === 'o' ? p.opening : p.ending) || 1000, d: 0, real: true});
    for (const b of LEAD_BOTS){ const t = this.bot(b, k, day); out.push({bot: true, coach: b[5] === 'coach' ? b[6] : null, name: b[1], r: t, d: t - this.bot(b, k, Math.max(0, day - 1))}); }
    return out.sort((a, b) => b.r - a.r || (a.you ? -1 : b.you ? 1 : 0));
  }
};

function renderSocial(){
  const k = Lead.board, L = Lead.list(k), me = L.findIndex(x => x.you), you = L[me], n = L.length;
  const av = x => x.coach ? `<span class="sav coach">${knightSVG('', x.coach)}</span>` : `<span class="sav ${x.you ? 'you' : x.bot ? 'bot' : ''}" style="--h:${Lead.hash(x.name) % 360}">${esc((x.name.match(/[A-Za-z]/) || ['?'])[0].toUpperCase())}</span>`;
  const row = (x, i) => `<li class="socrow ${x.you ? 'me' : ''}"><span class="srank tnum">${i + 1}</span>${av(x)}<span class="sname"><b>${esc(x.you ? x.name : x.name)}</b>${x.you ? '<span class="chip good">You</span>' : x.bot ? `<span class="chip">${x.coach ? 'Coach' : 'Bot'}</span>` : ''}</span><span class="srat tnum">${Rating.fmt(x.r)}</span><span class="sdel">${Rating.deltaHTML(x.d)}</span></li>`;
  const signIn = Cloud.sb && !Cloud.user ? '<p class="socnote">Sign in to see the other players and to be on the board yourself.</p>' : Cloud.sb && Lead.on() === false ? '<p class="socnote">You are hidden from the other players (Settings).</p>' : '';
  view.innerHTML = `<section class="soc">
    <div class="sochead"><h2>Leaderboard</h2>${segHTML([['lbo', 'Openings'], ['lbe', 'Endings']], 'lb' + k, 'socb')}</div>
    <div class="socme">${av(you)}<div><p class="kicker">${k === 'o' ? 'Your opening rating' : 'Your ending rating'}</p><b class="tnum">${Rating.fmt(you.r)}</b>${Rating.deltaHTML(you.d, true)}</div>
      <div class="socpos"><b class="tnum">#${me + 1}</b><span>of ${n}</span></div></div>
    <ol class="soclist" aria-label="${k === 'o' ? 'Opening ratings' : 'Ending ratings'}">${L.map(row).join('')}</ol>
    ${signIn}<p class="socnote">${k === 'o' ? 'Up as lines get clean and stay so; down with slips and lines left past their review.' : 'Up as you win endings rated higher than you; down as they get away.'} Bots and coaches play every day, a little up or down.</p></section>`;
  view.querySelectorAll('[data-socb]').forEach(b => b.onclick = () => { Lead.board = b.dataset.socb.slice(2); renderSocial(); Lead.fetch(true); });
  Lead.fetch();
}
