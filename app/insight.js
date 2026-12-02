/* app/insight.js: what kind of game each game was, read from its moves and its clock, and the player's record in each
   kind. These are the numbers under Your games' Overview. Plain counting, no engine. app/analyze.js feeds it while it
   replays a game (`game` → `push` each move → `done`); `sum` puts a set of games together (a month, a profile), `merge`
   joins two sums in the order they were played, and `rows` reads one kind back as [games, won, lost, drawn] rows.
   Runs in the page and under Node (tests/analyze_check.js).

   Every kind of game (F) splits all the games: a game is in exactly one of its buckets, so its rows add up to the games
   counted. A bucket is kept as [won, lost, drawn].
   The phases are divided the way lichess divides them: the middlegame starts once either side's back rank holds fewer
   than four of its own pieces, or ten or fewer queens, rooks, bishops and knights are left on the board; the endgame once
   six or fewer are. Material counts 1, 3, 3, 5, 9. A change counts once the position is quiet (the next move takes
   nothing), and a change undone within two moves (a check before the recapture) is no change. A drop is two points or
   more. The clock is the [%clk] after each move; time trouble is a clock under a tenth of the starting time. */
const Insight = (() => {
  const VAL = {p: 1, n: 3, b: 3, r: 5, q: 9, k: 0}, PI = {p: 0, n: 1, b: 2, r: 3, q: 4, k: 5};
  // the kinds of game and their buckets, in the order they are kept (a new bucket goes at the end of its list, a new
  // kind anywhere: a sum keeps each kind's array by its name)
  const F = {
    col: ['w', 'b'],                                         // your colour
    tc: ['blitz', 'rapid', 'classical', 'bullet', 'daily', 'other'],
    opp: ['lo2', 'lo1', 'lv', 'hi1', 'hi2', 'un'],           // the opponent's rating against yours: 150+ under ... 150+ over, unrated
    len: ['s', 'm', 'l', 'x'],                               // under 25 moves, 25 to 39, 40 to 59, 60 or more
    end: ['m', 'r', 't', 'a', 'g', 'p', 's', 'i', 'f', 'o'],  // mate, resignation, time, abandoned; agreed, repetition, stalemate, no material, fifty moves, other
    ph: ['o', 'm', 'e'],                                     // the phase the game ended in
    eg: ['none', 'pawn', 'rook', 'minor', 'queen', 'rm', 'qx'], // the endgame the game spent longest in: ... rooks with minor pieces, queens with others
    ctr: ['open', 'closed', 's'],                            // the middle at move 12: two or fewer d- and e-pawns left, more, over before
    cs: ['k', 'q', 'n'],                                     // your castling
    cb: ['same', 'opp', 'me', 'them', 'none'],               // both kings
    cw: ['e', 'm', 'l', 'n'],                                // when you castled: by move 10, 11 to 20, later, never
    qn: ['early', 'late', 'on'],                             // both queens off by move 20, later, never
    tr: ['few', 'some', 'many', 's'],                        // queens, rooks, bishops and knights left at move 20: 11+, 7 to 10, 6 or fewer, over before
    gam: ['down', 'up', 'even'],                             // a pawn or more down or up for three moves in the first fifteen
    st: ['me', 'them', 'both', 'none'],                      // two pawn pushes or more at a king on its wing
    bp: ['me', 'them', 'no'],                                // the bishop pair against none for six moves or more
    mat: ['up', 'down', 'both', 'level'],                    // a piece's worth ahead at some point, behind, both, neither
    fd: ['me', 'them', 'none'],                              // who dropped material first
    tt: ['yes', 'no', 'nc'],                                 // your clock under a tenth of the start; no clock in the game
    ck: ['ahead', 'level', 'behind', 's', 'nc'],             // the clocks after move 25 (a tenth of the start either way is level)
    tod: ['n', 'm', 'a', 'e', 'u'],                          // night 0-6, morning 6-12, afternoon 12-18, evening 18-24, unknown
    dow: ['1', '2', '3', '4', '5', '6', '0'],                // Monday first
    ses: ['1', '2', '4'],                                    // the first game of a sitting, the second or third, the fourth or later
    aft: ['f', 'w', 'd', 'l1', 'l2']                         // the game before in the sitting: none, a win, a draw, a loss, two losses or more
  };
  const GAP = 30 * 6e4;                                       // a sitting: the next game starts within half an hour of the last one's end
  const z = n => new Array(n).fill(0), plus = (a, b) => { for (let i = 0; i < b.length; i++) a[i] = (a[i] || 0) + (b[i] || 0); return a; };
  const sqOf = s => (s.charCodeAt(0) - 97) + 8 * (+s[1] - 1);   // a1 = 0 ... h8 = 63
  function tcOf(s){ const m = /^(\d+)(?:\+(\d+))?$/.exec(String(s || '').trim()); return m ? {base: +m[1], inc: +(m[2] || 0)} : null; }
  function classOf(h){
    const k = String(h.TimeClass || '').toLowerCase(); if (F.tc.includes(k)) return k;
    const e = /(ultrabullet|bullet|blitz|rapid|classical|correspondence)/i.exec(h.Event || ''); if (e) return {ultrabullet: 'bullet', correspondence: 'daily'}[e[1].toLowerCase()] || e[1].toLowerCase();
    const tc = String(h.TimeControl || ''); if (tc.includes('/')) return 'daily'; const t = tcOf(tc); if (!t) return 'other';
    const v = t.base + 40 * t.inc; return v < 180 ? 'bullet' : v < 600 ? 'blitz' : v < 1800 ? 'rapid' : 'classical';
  }
  // when the game was played: the start (a game with only an end time takes that: near enough for the hour), and whether the hour is known
  function when(h){
    const day = String(h.UTCDate || h.Date || '').replace(/\./g, '-'), at = /\d\d:\d\d:\d\d/.exec(h.UTCTime || h.StartTime || ''), end = /\d\d:\d\d:\d\d/.exec(h.EndTime || '');
    const te = end ? Date.parse(`${String(h.EndDate || h.UTCDate || h.Date || '').replace(/\./g, '-')}T${end[0]}Z`) : NaN;
    let t = Date.parse(`${day}T${at ? at[0] : '12:00:00'}Z`), known = !!at;
    if (!at && !isNaN(te)){ t = te; known = true; }
    return {t: isNaN(t) ? 0 : t, te: isNaN(te) ? 0 : te, known: known && !isNaN(t)};
  }
  function ending(h, last, r, fin){
    const t = String(h.Termination || '').toLowerCase();
    if (/checkmate/.test(t) || /#/.test(last || '')) return 'm';
    if (/abandon/.test(t)) return 'a';
    if (/insufficient/.test(t)) return 'i';                    // "drawn by timeout vs insufficient material" is a draw
    if (/time/.test(t)) return r === 0.5 ? 'i' : 't';
    if (/resign/.test(t)) return 'r';
    if (/agree/.test(t)) return 'g';
    if (/repetition/.test(t)) return 'p';
    if (/stalemate/.test(t)) return 's';
    if (/50|fifty/.test(t)) return 'f';
    const plain = !t || /normal/.test(t);                      // lichess says "Normal": a win without mate is a resignation,
    if (r !== 0.5) return plain ? 'r' : 'o';                   // and a draw is read off the last position, else agreed;
    return fin || (plain ? 'g' : 'o');                         // anything else ("Double forfeit", "Rules infraction") is other
  }

  /* ---- one game, a move at a time */
  function game(me, h, clocks){
    const op = me === 'w' ? 'b' : 'w', B = new Array(64).fill(null), back = 'rnbqkbnr';
    for (let f = 0; f < 8; f++){ B[f] = 'w' + back[f]; B[8 + f] = 'wp'; B[48 + f] = 'bp'; B[56 + f] = 'b' + back[f]; }
    const cnt = {w: {p: 8, n: 2, b: 2, r: 2, q: 1}, b: {p: 8, n: 2, b: 2, r: 2, q: 1}}, br = {w: 8, b: 8}, king = {w: 4, b: 60};
    const mat = c => cnt[c].p + 3 * (cnt[c].n + cnt[c].b) + 5 * cnt[c].r + 9 * cnt[c].q;
    const big = () => cnt.w.n + cnt.w.b + cnt.w.r + cnt.w.q + cnt.b.n + cnt.b.b + cnt.b.r + cnt.b.q;
    const G = {ply: 0, bal: [0], cap: [false], mph: [0], ph: 0, mg: 0, eg: 0, castle: {w: '', b: ''}, cmove: {w: 0, b: 0}, qOff: 0, ctr: '', tr: -1,
      egt: {}, bpMe: 0, bpThem: 0, storm: {w: 0, b: 0}, pc: z(6), cc: z(4), last: '', lastP: '', lastC: ''};
    return {
      B, cnt,
      push(m){
        const c = m.color, o = c === 'w' ? 'b' : 'w', f = sqOf(m.from), t = sqOf(m.to), fl = m.flags || '', ph0 = G.ph, rank = s => s >> 3;
        G.ply++; G.mph[G.ply] = ph0;
        // the board
        if (fl.includes('e')) B[t + (c === 'w' ? -8 : 8)] = null;
        B[t] = m.promotion ? c + m.promotion : B[f]; B[f] = null;
        if (fl.includes('k') || fl.includes('q')){ const r = c === 'w' ? 0 : 56, [a, b] = fl.includes('k') ? [7, 5] : [0, 3]; B[r + b] = B[r + a]; B[r + a] = null;
          G.castle[c] = fl.includes('k') ? 'k' : 'q'; G.cmove[c] = Math.ceil(G.ply / 2); }
        if (m.piece === 'k') king[c] = t;
        if (m.captured) cnt[o][m.captured]--;
        if (m.promotion){ cnt[c].p--; cnt[c][m.promotion]++; }
        // each side's own back rank (castling moves the king and the rook along it: no change)
        const own = c === 'w' ? 0 : 7, theirs = 7 - own;
        if (rank(f) === own) br[c]--; if (rank(t) === own) br[c]++;
        if (m.captured && !fl.includes('e') && rank(t) === theirs) br[o]--;
        // the phase of the position now (it never goes back)
        const n = big(); let ph = n <= 6 ? 2 : n <= 10 || br.w < 4 || br.b < 4 ? 1 : 0; ph = Math.max(ph, G.ph);
        if (ph >= 1 && !G.mg) G.mg = G.ply; if (ph === 2 && !G.eg) G.eg = G.ply; G.ph = ph;
        G.bal[G.ply] = mat(me) - mat(op); G.cap[G.ply] = !!m.captured;
        if (!G.qOff && !cnt.w.q && !cnt.b.q) G.qOff = G.ply;
        if (G.ply === 24){ let p = 0; for (const s of [3, 4]) for (let r = 0; r < 8; r++){ const x = B[r * 8 + s]; if (x && x[1] === 'p') p++; } G.ctr = p <= 2 ? 'open' : 'closed'; }
        if (G.ply === 40) G.tr = n;
        if (ph === 2){ const q = cnt.w.q + cnt.b.q, r = cnt.w.r + cnt.b.r, mi = cnt.w.n + cnt.w.b + cnt.b.n + cnt.b.b;
          const k = !q && !r && !mi ? 'pawn' : !q && !mi ? 'rook' : !q && !r ? 'minor' : !r && !mi ? 'queen' : !q ? 'rm' : 'qx'; G.egt[k] = (G.egt[k] || 0) + 1; }
        if (cnt[me].b >= 2 && cnt[op].b < 2) G.bpMe++; else if (cnt[op].b >= 2 && cnt[me].b < 2) G.bpThem++;
        // a pawn pushed at a king that has gone to a wing, into the other half of the board, in the first thirty moves
        if (m.piece === 'p' && G.ply <= 60){ const kf = king[o] & 7, tf = t & 7;
          if ((kf <= 2 || kf >= 5) && Math.abs(tf - kf) <= 1 && (c === 'w' ? rank(t) >= 4 : rank(t) <= 3)) G.storm[c]++; }
        const san = m.san || '';
        if (c === me){ G.pc[PI[m.piece] !== undefined ? PI[m.piece] : 0]++; if (/[+#]/.test(san)) G.cc[0]++; if (m.captured) G.cc[1]++; }
        else { if (/[+#]/.test(san)) G.cc[2]++; if (m.captured) G.cc[3]++; }
        G.last = san; G.lastP = m.piece; G.lastC = c;
      },
      /* the game as a few codes and numbers. o: {r: 1 | 0.5 | 0, h: headers, fin: 's' | 'i' | 'p' | '' for the last
         position (stalemate, no material, repetition), e and oe: the ratings} */
      done(o){
        const n = G.ply, h = o.h || {}, r = o.r, x = {r, col: me, n};
        const w = when(h); x.t = w.t; x.known = w.known;
        x.tc = classOf(h);
        const d = o.e && o.oe ? o.oe - o.e : null;
        x.opp = d === null ? 'un' : d <= -150 ? 'lo2' : d <= -50 ? 'lo1' : d < 50 ? 'lv' : d < 150 ? 'hi1' : 'hi2';
        const mv = Math.ceil(n / 2); x.len = mv < 25 ? 's' : mv < 40 ? 'm' : mv < 60 ? 'l' : 'x';
        x.end = ending(h, G.last, r, o.fin);
        if (x.end === 'm' && r !== 0.5){ x.mate = [G.lastC === me ? 1 : 0, PI[G.lastP] || 0]; }
        x.ph = 'ome'[G.ph];
        const eg = Object.entries(G.egt).sort((a, b) => b[1] - a[1])[0]; x.eg = eg ? eg[0] : 'none';    // (a tie: the one reached first)
        x.ctr = G.ctr || 's';
        x.cs = G.castle[me] || 'n';
        x.cb = G.castle[me] && G.castle[op] ? (G.castle[me] === G.castle[op] ? 'same' : 'opp') : G.castle[me] ? 'me' : G.castle[op] ? 'them' : 'none';
        x.cw = !G.castle[me] ? 'n' : G.cmove[me] <= 10 ? 'e' : G.cmove[me] <= 20 ? 'm' : 'l'; x.cm = G.cmove[me];
        x.qn = !G.qOff ? 'on' : G.qOff <= 40 ? 'early' : 'late';
        x.tr = G.tr < 0 ? 's' : G.tr >= 11 ? 'few' : G.tr >= 7 ? 'some' : 'many';
        const sm = G.storm[me] >= 2, sa = G.storm[op] >= 2; x.st = sm && sa ? 'both' : sm ? 'me' : sa ? 'them' : 'none';
        x.bp = G.bpMe >= 12 && G.bpMe > G.bpThem ? 'me' : G.bpThem >= 12 && G.bpThem > G.bpMe ? 'them' : 'no';
        x.mg = G.mg; x.eg0 = G.eg;
        // material: the balance where the position is quiet, then the changes, a change undone within four plies taken out
        const L = [0]; for (let i = 1; i <= n; i++) L[i] = i === n || !G.cap[i + 1] ? G.bal[i] : L[i - 1];
        let steps = []; for (let i = 1; i <= n; i++) if (L[i] !== L[i - 1]) steps.push({i, d: L[i] - L[i - 1]});
        const kept = []; for (let k = 0; k < steps.length; k++){ const s = steps[k], u = steps[k + 1];
          if (u && u.i - s.i <= 4 && Math.abs(s.d) >= 2 && Math.abs(s.d + u.d) <= 1){ if (s.d + u.d) kept.push({i: u.i, d: s.d + u.d}); k++; continue; }
          kept.push(s); }
        steps = kept;
        let lv = 0, hi = 0, lo = 0, first = ''; const drops = z(6), lvAt = z(n + 1); let si = 0;
        for (let i = 1; i <= n; i++){
          while (si < steps.length && steps[si].i === i){ const s = steps[si++]; lv += s.d; const p = G.mph[i];
            if (s.d <= -2){ drops[p]++; if (!first) first = 'me'; } else if (s.d >= 2){ drops[3 + p]++; if (!first) first = 'them'; } }
          lvAt[i] = lv; hi = Math.max(hi, lv); lo = Math.min(lo, lv);
        }
        x.mat = hi >= 3 && lo <= -3 ? 'both' : hi >= 3 ? 'up' : lo <= -3 ? 'down' : 'level'; x.fd = first || 'none'; x.dr = drops;
        // a pawn or more down (or up) for three moves running inside the first fifteen: a gambit, or a pawn taken
        let run = 0, sign = 0; x.gam = 'even';
        for (let i = 1; i <= Math.min(n, 30); i++){ const s = Math.sign(lvAt[i]); run = s && s === sign ? run + 1 : s ? 1 : 0; sign = s; if (run >= 6){ x.gam = s < 0 ? 'down' : 'up'; break; } }
        x.pc = G.pc.slice(); x.cc = G.cc.slice();
        // the clock
        const tc = tcOf(h.TimeControl), C = clocks || [], have = C.filter(v => v !== null && v !== undefined).length;
        x.clk = !!tc && tc.base > 0 && n >= 2 && have >= n * 0.9;
        let dur = 0;
        if (x.clk){
          const base = tc.base, inc = tc.inc, thr = base / 10, prev = {w: base, b: base}, T = z(12), tm = [];
          let tt = 0, ttm = 0, ttn = 0, ott = 0, long = 0;
          for (let i = 1; i <= n; i++){
            const c = i % 2 ? 'w' : 'b', v = C[i - 1], mine = c === me, p = G.mph[i];
            if (v === null || v === undefined){ prev[c] = null; if (mine) tm.push(-1); continue; }
            const u = prev[c] === null ? null : Math.max(0, prev[c] - v + inc);
            if (u !== null){ dur += u; if (mine){ T[p] += u; T[3 + p]++; if (u >= thr) long++; } else { T[6 + p] += u; T[9 + p]++; } }
            if (mine){ tm.push(u === null ? -1 : Math.round(u * 10) / 10); if (prev[c] !== null && prev[c] < thr){ ttn++; if (!tt){ tt = 1; ttm = Math.ceil(i / 2); } } }
            else if (prev[c] !== null && prev[c] < thr) ott = 1;
            prev[c] = v;
          }
          x.T = T.map(v => Math.round(v)); x.tm = tm; x.tt = tt ? 'yes' : 'no'; x.ttm = ttm; x.ttn = ttn; x.ott = ott; x.long = long;
          const lastOf = c => { for (let i = n; i >= 1; i--) if ((i % 2 ? 'w' : 'b') === c && C[i - 1] !== null && C[i - 1] !== undefined) return C[i - 1]; return base; };
          x.left = [Math.round(1000 * Math.min(1, lastOf(me) / base)), Math.round(1000 * Math.min(1, lastOf(op) / base))];
          if (n < 50 || C[48] === null || C[48] === undefined || C[49] === null || C[49] === undefined) x.ck = 's';
          else { const a = me === 'w' ? C[48] : C[49], b = me === 'w' ? C[49] : C[48]; x.ck = Math.abs(a - b) < base / 10 ? 'level' : a > b ? 'ahead' : 'behind'; }
        } else { x.tt = 'nc'; x.ck = 'nc'; }
        x.te = w.te || (x.t ? x.t + (dur ? dur * 1000 : 6e5) : 0);
        const hr = x.known ? new Date(x.t).getHours() : -1; x.tod = hr < 0 ? 'u' : hr < 6 ? 'n' : hr < 12 ? 'm' : hr < 18 ? 'a' : 'e';
        x.dow = String(x.t ? new Date(x.t).getDay() : 1);
        const acc = me === 'w' ? [h.WhiteAccuracy, h.BlackAccuracy] : [h.BlackAccuracy, h.WhiteAccuracy];
        x.ac = acc.map(v => { const f = parseFloat(v); return isFinite(f) && f > 0 && f <= 100 ? Math.round(f * 10) : 0; });
        return x;
      }
    };
  }

  /* ---- a set of games together */
  function blank(){
    const f = {}; for (const k in F) f[k] = z(F[k].length * 3);
    // t: your seconds in the opening, middlegame, endgame; your moves in each; the same two for the opponent
    // tb: games with a clock, your clock left at the end (per mille of the start, summed), theirs
    // tt: the move your time trouble began (summed), your moves made in it, games where theirs did, your long thinks (a tenth of the clock or more)
    // bk: your seconds and moves while in your book (the first move left out), on the first move out of it, and after
    // dr: material dropped (two points or more, not won back) by you in each phase, by them
    // pc: your moves by piece (pawn, knight, bishop, rook, queen, king); cc: your checks, your captures, theirs
    // mt, md: checkmates you gave and got, by the piece that gave them; cm: your castling move (summed), games castled
    // pl: plies in wins, losses, draws; ac: chess.com's accuracy x10 (yours summed, games, theirs, games); phs: the
    // middlegame's first ply (summed), games, the endgame's, games; sk: the runs (streaks)
    return {v: 1, n: 0, f, t: z(12), tb: z(3), tt: z(4), bk: z(6), dr: z(6), pc: z(6), cc: z(4), mt: z(6), md: z(6), cm: z(2), pl: z(3), ac: z(4), phs: z(4), sk: null};
  }
  function put(S, k, b, r){ const i = F[k].indexOf(b); if (i < 0) return; S.f[k][i * 3 + (r === 1 ? 0 : r === 0 ? 1 : 2)]++; }
  function add(S, x){
    S.n++;
    for (const k in F) put(S, k, x[k], x.r);
    if (x.T){ plus(S.t, x.T); S.tb[0]++; S.tb[1] += x.left[0]; S.tb[2] += x.left[1]; if (x.tt === 'yes') S.tt[0] += x.ttm; S.tt[1] += x.ttn; S.tt[2] += x.ott; S.tt[3] += x.long; }
    if (x.T && x.bkp >= 4 && x.tm){
      // your moves are every second ply from yours: the k-th at ply 2k+1 with White, 2k+2 with Black (counted from 1)
      let out = false;
      x.tm.forEach((u, k) => { const ply = x.col === 'w' ? 2 * k + 1 : 2 * k + 2; if (u < 0 || k === 0) return;
        if (ply <= x.bkp){ S.bk[0] += u; S.bk[1]++; } else if (!out){ out = true; S.bk[2] += u; S.bk[3]++; } else { S.bk[4] += u; S.bk[5]++; } });
    }
    plus(S.dr, x.dr); plus(S.pc, x.pc); plus(S.cc, x.cc);
    if (x.mate) (x.mate[0] ? S.mt : S.md)[x.mate[1]]++;
    if (x.cm){ S.cm[0] += x.cm; S.cm[1]++; }
    S.pl[x.r === 1 ? 0 : x.r === 0 ? 1 : 2] += x.n;
    if (x.ac[0]){ S.ac[0] += x.ac[0]; S.ac[1]++; } if (x.ac[1]){ S.ac[2] += x.ac[1]; S.ac[3]++; }
    if (x.mg){ S.phs[0] += x.mg; S.phs[1]++; } if (x.eg0){ S.phs[2] += x.eg0; S.phs[3]++; }
  }
  // the runs of a set of results in the order played: the first and the last run, the longest of wins and of losses
  function runs(rs){
    if (!rs.length) return null;
    const out = {n: rs.length, w: 0, l: 0, a: null, z: null, one: true}; let cur = null;
    for (const r of rs){ if (cur && cur[0] === r) cur[1]++; else { if (cur){ if (!out.a) out.a = cur.slice(); out.one = false; } cur = [r, 1]; }
      if (r === 1) out.w = Math.max(out.w, cur[1]); if (r === 0) out.l = Math.max(out.l, cur[1]); }
    out.z = cur.slice(); if (!out.a) out.a = cur.slice(); return out;
  }
  function joinRuns(A, B){
    if (!A) return B ? JSON.parse(JSON.stringify(B)) : null; if (!B) return JSON.parse(JSON.stringify(A));
    const out = {n: A.n + B.n, w: Math.max(A.w, B.w), l: Math.max(A.l, B.l), a: A.a.slice(), z: B.z.slice(), one: false};
    if (A.z[0] === B.a[0]){ const len = A.z[1] + B.a[1];
      if (A.z[0] === 1) out.w = Math.max(out.w, len); if (A.z[0] === 0) out.l = Math.max(out.l, len);
      if (A.one) out.a = [A.a[0], len]; if (B.one) out.z = [B.z[0], len]; out.one = A.one && B.one; }
    return out;
  }
  // games: what `done` gave, with `r`, `t`, `te`, and `bkp` (the ply where the game left the book, 0 when it never was in it)
  function sum(xs){
    const S = blank(), gs = xs.slice().sort((a, b) => a.t - b.t); let prev = null, lr = 0, k = 0;
    for (const x of gs){
      const same = !!prev && !!x.t && !!prev.te && x.t >= prev.t && x.t - prev.te <= GAP;
      if (!same){ k = 0; lr = 0; }
      k++; x.ses = k === 1 ? '1' : k <= 3 ? '2' : '4';
      x.aft = !same ? 'f' : prev.r === 1 ? 'w' : prev.r === 0.5 ? 'd' : lr >= 2 ? 'l2' : 'l1';
      lr = x.r === 0 ? lr + 1 : 0;
      add(S, x); prev = x;
    }
    S.sk = runs(gs.map(x => x.r));
    return S;
  }
  // two sums, A played before B
  function merge(A, B){
    if (!A) return B ? merge(blank(), B) : null; if (!B) return merge(A, blank());
    const S = blank(); S.n = (A.n || 0) + (B.n || 0);
    for (const k in F){ plus(S.f[k], (A.f || {})[k] || []); plus(S.f[k], (B.f || {})[k] || []); }
    for (const k of ['t', 'tb', 'tt', 'bk', 'dr', 'pc', 'cc', 'mt', 'md', 'cm', 'pl', 'ac', 'phs']){ plus(S[k], A[k] || []); plus(S[k], B[k] || []); }
    S.sk = joinRuns(A.sk, B.sk);
    return S;
  }
  // a sum as it is kept: each array without the zeros at its end (a missing number reads as 0 everywhere)
  function pack(S){
    if (!S) return null; const trim = a => { let n = a.length; while (n && !a[n - 1]) n--; return a.slice(0, n); }, out = {v: S.v, n: S.n, f: {}};
    for (const k in S.f){ const a = trim(S.f[k]); if (a.length) out.f[k] = a; }
    for (const k of ['t', 'tb', 'tt', 'bk', 'dr', 'pc', 'cc', 'mt', 'md', 'cm', 'pl', 'ac', 'phs']){ const a = trim(S[k] || []); if (a.length) out[k] = a; }
    out.sk = S.sk; return out;
  }
  // one kind's rows: [[games, won, lost, drawn], ...] in the order of its buckets
  function rows(S, k){ const a = (S && S.f && S.f[k]) || []; return F[k].map((b, i) => { const w = a[i * 3] || 0, l = a[i * 3 + 1] || 0, d = a[i * 3 + 2] || 0; return [w + l + d, w, l, d]; }); }
  return {F, VAL, game, sum, merge, blank, pack, rows, runs, joinRuns, tcOf, classOf, when, ending};
})();
if (typeof module !== 'undefined') module.exports = Insight;
