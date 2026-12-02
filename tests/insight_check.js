// Checks app/insight.js under Node: its light board against chess.js on every game in data/games, every kind of game
// adding up to the games, the phases, the material and the clock on games made for them, the endings, the sittings,
// the runs, and two sums joined.
//   node tests/insight_check.js          (exits 1 on a failed check)
process.env.TZ = 'UTC';
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.join(__dirname, '..');
const ctx = {console, setTimeout, Date, exports: {}, module: {exports: {}}};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(root, 'app/vendor/chess.js'), 'utf8') + '\n;globalThis.Chess = typeof Chess !== "undefined" ? Chess : exports.Chess;', ctx);
vm.runInContext(fs.readFileSync(path.join(root, 'app/insight.js'), 'utf8') + '\n;globalThis.Insight = Insight;', ctx);
vm.runInContext(fs.readFileSync(path.join(root, 'app/analyze.js'), 'utf8') + '\n;globalThis.Analyze = Analyze;', ctx);
const books = {w: JSON.parse(fs.readFileSync(path.join(root, 'data/build/data_white.json'))), b: JSON.parse(fs.readFileSync(path.join(root, 'data/build/data_black.json')))};
const {Analyze: A, Insight: I, Chess} = ctx;
let bad = 0; const ok = (c, m) => { if (!c){ bad++; console.error('FAILED:', m); } };
const games = n => { let s = ''; return s; };

// a PGN of the moves given, with clocks when asked: clk(ply) → seconds after that ply
function pgn(moves, o = {}){
  const head = Object.assign({White: 'me', Black: 'them', Result: '*', WhiteElo: '1200', BlackElo: '1180', TimeControl: '300', UTCDate: '2026.11.02', UTCTime: '10:00:00'}, o.h || {});
  const ms = moves.split(/\s+/).filter(Boolean).filter(t => !/^\d+\.$/.test(t));
  const body = ms.map((m, i) => (i % 2 ? '' : `${i / 2 + 1}. `) + m + (o.clk ? ` {[%clk ${hms(o.clk(i + 1))}]}` : '')).join(' ');
  return Object.entries(head).map(([k, v]) => `[${k} "${v}"]`).join('\n') + `\n\n${body} ${head.Result}\n`;
}
const hms = s => { const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = (s % 60).toFixed(1).padStart(4, '0'); return `${h}:${String(m).padStart(2, '0')}:${x}`; };
const one = (text, user = 'me') => { const g = A.parsePGN(text)[0]; return A.replay(g, user); };

(async () => {
  // ---- the light board follows chess.js through every game of the house account
  let n = 0, plies = 0;
  for (const f of ['aqua_alpaca.pgn', 'vladapl_1.pgn', 'vladapl_2.pgn']){
    for (const g of A.parsePGN(fs.readFileSync(path.join(root, 'data/games', f), 'utf8'))){
      const c = new Chess(), X = I.game('w', g.h, null);
      for (const san of g.moves){ const m = A.sanMove(c, san) || c.move(san, {sloppy: true}); if (!m) break; X.push(m); plies++; }
      const B = c.board(); let same = true;
      for (let r = 0; r < 8; r++) for (let f2 = 0; f2 < 8; f2++){ const q = B[7 - r][f2], x = X.B[r * 8 + f2]; if ((q ? q.color + q.type : null) !== x) same = false; }
      const cnt = {w: {}, b: {}}; for (const row of B) for (const q of row) if (q && q.type !== 'k') cnt[q.color][q.type] = (cnt[q.color][q.type] || 0) + 1;
      for (const s of ['w', 'b']) for (const p of 'pnbrq') if ((cnt[s][p] || 0) !== X.cnt[s][p]) same = false;
      ok(same, `the board after ${g.h.White} – ${g.h.Black} (${g.h.Date})`); n++;
    }
  }
  console.log(`board: ${n} games, ${plies} moves followed`);

  // ---- every kind of game adds up to the games, for both accounts
  for (const [file, user] of [['vladapl_1.pgn vladapl_2.pgn', 'vladapl'], ['aqua_alpaca.pgn', 'aqua_alpaca']]){
    const text = file.split(' ').map(f => fs.readFileSync(path.join(root, 'data/games', f), 'utf8')).join('\n\n');
    const P = await A.run(text, user, books), S = I.merge(P.ins, null);      // (the profile keeps it without trailing zeros)
    ok(S && S.n === P.n, `${user}: the sum holds every game (${S && S.n} of ${P.n})`);
    for (const k in I.F){ const rs = I.rows(S, k), tot = rs.reduce((a, r) => a + r[0], 0), w = rs.reduce((a, r) => a + r[1], 0), l = rs.reduce((a, r) => a + r[2], 0);
      ok(tot === P.n && w === P.all.w && l === P.all.l, `${user}: ${k} adds up (${tot} of ${P.n}, ${w} won of ${P.all.w})`); }
    const col = I.rows(S, 'col'); ok(col[0][0] === P.white.all.n && col[1][0] === P.black.all.n, `${user}: colours as the profile has them`);
    ok(I.rows(S, 'tt')[2][0] === P.n, `${user}: no clocks in these files, so every game is "no clock"`);
    const ph = I.rows(S, 'ph'); ok(ph[0][0] + ph[1][0] + ph[2][0] === P.n && ph[1][0] > ph[0][0], `${user}: most games end in the middlegame or later: ${ph.map(r => r[0])}`);
    ok(S.phs[1] > P.n * 0.8 && S.phs[0] / S.phs[1] > 12 && S.phs[0] / S.phs[1] < 40, `${user}: the middlegame starts around move 6 to 20: ply ${(S.phs[0] / S.phs[1]).toFixed(1)}`);
    ok(S.pc.reduce((a, b) => a + b, 0) > P.n * 15, `${user}: moves counted by piece`);
    console.log(`${user}: ${S.n} games | phase ended ${ph.map(r => r[0])} | endgames ${I.rows(S, 'eg').map(r => r[0])} | material ${I.rows(S, 'mat').map(r => r[0])} | first drop ${I.rows(S, 'fd').map(r => r[0])} | castling ${I.rows(S, 'cb').map(r => r[0])} | ${JSON.stringify(S).length} bytes`);
    ok(JSON.stringify(S).length < 2200, `${user}: a sum stays small: ${JSON.stringify(S).length}`);
  }

  // ---- the material: a queen given for a pawn is a drop, a capture undone after a check is not
  let g = one(pgn('e4 e5 Qg4 d5 Qxg7 Bxg7 Nf3 Nc6 Nc3 Nf6 d3 O-O', {h: {Result: '0-1'}}));
  ok(g.x.fd === 'me' && g.x.mat === 'down' && g.x.dr[0] === 1, `a queen for a pawn: ${g.x.fd} ${g.x.mat} ${g.x.dr}`);
  g = one(pgn('e4 e5 Nf3 Nc6 Bc4 Nd4 Nxd4 Qf6 O-O exd4 d3 Ne7 c3 O-O', {h: {Result: '1/2-1/2'}}));
  ok(g.x.fd === 'none' && g.x.mat === 'level', `a knight taken and taken back two moves later is no drop: ${g.x.fd} ${g.x.mat}`);
  g = one(pgn('e4 e5 d4 exd4 c3 dxc3 Bc4 cxb2 Bxb2 d6 Nf3 Nf6 O-O Be7 Nc3 O-O e5 dxe5', {h: {Result: '1-0'}}));
  ok(g.x.gam === 'down', `the Danish: two pawns down in the opening is a gambit: ${g.x.gam}`);
  g = one(pgn('e4 e5 d4 exd4 c3 dxc3 Bc4 cxb2 Bxb2 d6 Nf3 Nf6 O-O Be7 Nc3 O-O e5 dxe5', {h: {Result: '0-1', White: 'them', Black: 'me'}}));
  ok(g.x.gam === 'up' && g.x.col === 'b', `and two pawns up from the other side: ${g.x.gam}`);
  g = one(pgn('e4 e5 Nf3 Nc6 Bc4 Bc5 O-O Nf6 d3 O-O', {h: {Result: '1/2-1/2'}}));
  ok(g.x.cb === 'same' && g.x.cs === 'k' && g.x.cw === 'e' && g.x.cm === 4, `both castle short by move 5: ${g.x.cb} ${g.x.cw} ${g.x.cm}`);

  // ---- the clock: 5 minutes; you (White) use 5 seconds a move, they use 1; a hundred and twenty plies of knights
  const shuffle = Array.from({length: 30}, () => 'Nf3 Nf6 Ng1 Ng8').join(' ');
  g = one(pgn(shuffle, {h: {Result: '0-1', Termination: 'them won on time'}, clk: p => p % 2 ? 300 - 5 * Math.ceil(p / 2) : 300 - Math.ceil(p / 2)}));
  const x = g.x;
  ok(x.clk && x.T[0] === 300 && x.T[3] === 60 && x.T[6] === 60 && x.T[9] === 60, `time by phase (all in the opening): ${x.T}`);
  ok(x.tt === 'yes' && x.ttm === 56 && x.ttn === 5, `short of time from move 56 (25 seconds left before it), five moves made under 30 seconds: ${x.tt} ${x.ttm} ${x.ttn}`);
  ok(x.ck === 'behind' && x.end === 't' && x.left[0] === 0 && x.left[1] === 800, `behind on the clock at move 25, lost on time: ${x.ck} ${x.end} ${x.left}`);
  g = one(pgn(shuffle.split(' ').slice(0, 40).join(' '), {h: {Result: '1/2-1/2', TimeControl: '180+2'}, clk: p => 180}));
  ok(g.x.clk && g.x.T[0] === 40 && g.x.tt === 'no' && g.x.ck === 's', `an increment counts: 2 seconds a move with the clock standing still: ${g.x.T[0]} ${g.x.tt} ${g.x.ck}`);

  // ---- how games end
  const E = I.ending;
  ok(E({Termination: 'me won by checkmate'}, 'Qf7#', 1) === 'm' && E({Termination: 'them won on time'}, 'Kg2', 0) === 't' && E({Termination: 'Game drawn by timeout vs insufficient material'}, 'Kg2', 0.5) === 'i', 'chess.com endings');
  ok(E({Termination: 'me won - game abandoned'}, 'e4', 1) === 'a' && E({Termination: 'Game drawn by repetition'}, 'Nf3', 0.5) === 'p' && E({Termination: 'Game drawn by 50-move rule'}, 'Kb1', 0.5) === 'f', 'more endings');
  ok(E({Termination: 'Normal'}, 'Rh8', 1) === 'r' && E({Termination: 'Normal'}, 'Qh7#', 0) === 'm' && E({Termination: 'Time forfeit'}, 'Kd2', 0) === 't' && E({Termination: 'Normal'}, 'Ke2', 0.5, 's') === 's', 'lichess endings');
  ok(E({Termination: 'Double forfeit'}, 'Nf3', 0.5) === 'o' && E({Termination: 'Rules infraction'}, 'Nf3', 1) === 'o' && E({}, 'Nf3', 0.5, 'p') === 'p', 'other endings');
  ok(I.classOf({TimeClass: 'blitz', TimeControl: '600'}) === 'blitz' && I.classOf({Event: 'Rated Rapid game', TimeControl: '180'}) === 'rapid' && I.classOf({TimeControl: '180+2'}) === 'blitz' && I.classOf({TimeControl: '1/86400'}) === 'daily', 'time classes');

  // ---- sittings: three games half an hour or less apart, then one the next day
  const at = (d, t, r) => ({r, t: Date.parse(`2026-11-${d}T${t}Z`), te: Date.parse(`2026-11-${d}T${t}Z`) + 5 * 6e4});
  const xs = [at('02', '10:00:00', 0), at('02', '10:20:00', 0), at('02', '10:40:00', 1), at('03', '09:00:00', 1)].map(o => Object.assign({col: 'w', dr: [], pc: [], cc: [], ac: [0, 0]}, o));
  const S = I.sum(xs);
  ok(xs.map(x => x.ses).join() === '1,2,2,1' && xs.map(x => x.aft).join() === 'f,l1,l2,f', `sittings and the game before: ${xs.map(x => x.ses)} ${xs.map(x => x.aft)}`);
  ok(S.sk.w === 2 && S.sk.l === 2 && S.sk.z.join() === '1,2', `runs: ${JSON.stringify(S.sk)}`);

  // ---- runs joined across two sums are the runs of the whole
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 300; k++){
    const all = Array.from({length: 1 + Math.floor(rnd() * 12)}, () => [1, 0, 0.5][Math.floor(rnd() * 2.2)]), cut = Math.floor(rnd() * all.length);
    const whole = I.runs(all), j = I.joinRuns(I.runs(all.slice(0, cut)), I.runs(all.slice(cut)));
    if (whole.w !== j.w || whole.l !== j.l || whole.a.join() !== j.a.join() || whole.z.join() !== j.z.join() || whole.one !== j.one){ ok(false, `runs joined: ${all} at ${cut}: ${JSON.stringify(whole)} vs ${JSON.stringify(j)}`); break; }
  }

  // ---- two months summed and then joined are the two months summed together
  const text = fs.readFileSync(path.join(root, 'data/games/aqua_alpaca.pgn'), 'utf8');
  const P = await A.run(text, 'aqua_alpaca', books), gx = P._games.map(g => g.x).sort((a, b) => a.t - b.t), half = Math.floor(gx.length / 2);
  const J = I.merge(I.sum(gx.slice(0, half)), I.sum(gx.slice(half))), W = I.sum(gx);
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  ok(same(Object.fromEntries(Object.keys(I.F).filter(k => k !== 'ses' && k !== 'aft').map(k => [k, J.f[k]])), Object.fromEntries(Object.keys(I.F).filter(k => k !== 'ses' && k !== 'aft').map(k => [k, W.f[k]]))), 'joined kinds');
  ok(['t', 'tb', 'dr', 'pc', 'cc', 'mt', 'md', 'pl', 'phs'].every(k => same(J[k], W[k])) && J.sk.w === W.sk.w && J.sk.l === W.sk.l && J.n === W.n, 'joined sums and runs');

  // a sum kept without its trailing zeros reads and joins as the whole one
  const Pk = I.pack(W); ok(JSON.stringify(Pk).length < JSON.stringify(W).length && JSON.stringify(I.rows(Pk, 'eg')) === JSON.stringify(I.rows(W, 'eg')) && JSON.stringify(I.merge(Pk, I.pack(J)).f) === JSON.stringify(I.merge(W, J).f), `a packed sum: ${JSON.stringify(Pk).length} of ${JSON.stringify(W).length} bytes`);
  console.log(`packed: ${JSON.stringify(Pk).length} bytes for ${W.n} games`);

  console.log(bad ? `\n${bad} insight check(s) failed` : '\ninsight checks passed');
  process.exitCode = bad ? 1 : 0;
})();
