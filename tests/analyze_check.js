// Runs the game analysis under Node on the PGN files in data/games and checks the result against known facts.
//   node tests/analyze_check.js            (prints a summary and exits 1 on a failed check)
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.join(__dirname, '..');
const ctx = {console, setTimeout, Date, exports: {}, module: {exports: {}}};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(root, 'app/vendor/chess.js'), 'utf8') + '\n;globalThis.Chess = typeof Chess !== "undefined" ? Chess : exports.Chess;', ctx);
vm.runInContext(fs.readFileSync(path.join(root, 'app/insight.js'), 'utf8') + '\n;globalThis.Insight = Insight;', ctx);
vm.runInContext(fs.readFileSync(path.join(root, 'app/analyze.js'), 'utf8') + '\n;globalThis.Analyze = Analyze;', ctx);
const books = {w: JSON.parse(fs.readFileSync(path.join(root, 'data/build/data_white.json'))), b: JSON.parse(fs.readFileSync(path.join(root, 'data/build/data_black.json')))};
const A = ctx.Analyze, assert = (c, m) => { if (!c){ console.error('FAILED:', m); process.exitCode = 1; } };
(async () => {
  for (const [file, user] of [['vladapl_1.pgn vladapl_2.pgn', 'vladapl'], ['aqua_alpaca.pgn', 'aqua_alpaca']]){
    const text = file.split(' ').map(f => fs.readFileSync(path.join(root, 'data/games', f), 'utf8')).join('\n\n');
    const raw = A.parsePGN(text); assert(A.guessUser(raw) === user, 'guessUser ' + A.guessUser(raw));
    const t0 = Date.now(), P = await A.run(text, '', books), ms = Date.now() - t0;
    const sys = s => Object.entries(s.systems).sort((a, b) => b[1].n - a[1].n).map(([k, t]) => `${k} ${t.n} (${t.w}-${t.l}${t.d ? '-' + t.d : ''}, ${t.depth} plies)`).join(', ');
    console.log(`\n== ${user}: ${P.n} of ${raw.length} games in ${ms} ms | ${P.tc} ${P.rating} (peak ${P.peak}), opponents ${P.oppAvg} | ${P.all.w}-${P.all.l}-${P.all.d}`);
    console.log('White', JSON.stringify(P.white.first), '| in the book:', sys(P.white), '| outside', P.white.off);
    console.log('Black vs', JSON.stringify(Object.fromEntries(Object.entries(P.black.vs).map(([k, t]) => [k, t.n]))), '| in the book:', sys(P.black), '| outside', P.black.off);
    for (const [k, s] of Object.entries(P.slots)) console.log('  slot', k, Object.entries(s.opts).map(([o, t]) => `${o} ${t.n}`).join(', '));
    console.log('  buckets', Object.entries(P.buckets).map(([b, o]) => b + ': ' + Object.entries(o).map(([k, t]) => `${k} ${t.n}/${A.pct(t.w + t.d / 2, t.n)}%`).join(', ')).join(' | '));
    for (const f of P.facts) console.log('  fact:', f.text);
    console.log('  leaks:', P.leaks.slice(0, 5).map(l => `${l.side}:${l.ch} node ${l.node} ${l.uci} x${l.n}`).join(' | '), '| warned moves played:', P.warned.length);
    assert(P.n === raw.length, 'every game should be usable');
    assert(P.white.all.n + P.black.all.n === P.n, 'colours add up');
    assert(Object.keys(P.white.first).every(k => k === 'e4') || user !== 'vladapl', 'vladapl opens with the e-pawn');
    assert(P.white.off === 0, 'every White game starts with the playbook move: ' + P.white.off);
    const faced = Object.values(P.black.systems).reduce((a, t) => a + t.n, 0);
    assert(faced >= P.black.all.n * 0.9, 'nearly every Black game is sorted into a chapter by what White set up: ' + faced);
    if (user === 'vladapl') assert(P.leaks[0].ch === 'slav' && P.leaks[0].n >= 15, 'the old habit against the d-pawn is the biggest leak');
    assert(JSON.stringify(P).length < 60000, 'profile stays small: ' + JSON.stringify(P).length);
    assert(P.games.every(g => g.ch === null || books[g.me].chapters.some(c => c.id === g.ch)), 'chapters exist');
  }
  // a player who plays the Sicilian as Black and the London as White: both were outside the library once
  const fake = ['1. d4 d5 2. Bf4 Nf6 3. e3 e6 4. Nf3 c5 5. c3 Nc6 1-0', '1. e4 c5 2. Nf3 d6 3. d4 cxd4 4. Nxd4 Nf6 5. Nc3 a6 0-1'].flatMap((m, i) => Array.from({length: 30}, (_, k) =>
    `[White "${i ? 'opp' + k : 'newbie'}"]\n[Black "${i ? 'newbie' : 'opp' + k}"]\n[Result "${m.split(' ').pop()}"]\n[WhiteElo "1100"]\n[BlackElo "1090"]\n[TimeControl "600"]\n[Date "2026.10.${String(k % 28 + 1).padStart(2, '0')}"]\n\n${m}\n`)).join('\n');
  const Q = await A.run(fake, '', books);
  console.log('\n== newbie:', Q.n, 'games | slots', JSON.stringify(Object.fromEntries(Object.entries(Q.slots).map(([k, s]) => [k, Object.keys(s.opts)]))), '| outside the book', Q.white.off, Q.black.off);
  assert(Q.user === 'newbie' && Q.n === 60 && Q.tc === 'rapid', 'newbie basics');
  assert(Q.slots.white.opts.d4.n === 30 && Q.slots.whiteD4.opts.london.n === 30 && Q.slots.blackE4.opts.sicilian.n === 30, 'named what they play');
  // both are in the library now: the Sicilian pack for Black, the London pack for White
  assert(Q.white.off === 0 && Q.black.off === 0, 'both colours inside the library: ' + Q.white.off + ' ' + Q.black.off);
  assert((Q.white.systems.london || {}).n === 30, 'the d-pawn games are sorted into the London: ' + JSON.stringify(Q.white.systems));
  // a King's Indian player: the games are read against that system, not the first one, and again at once for another pick
  const kid = Array.from({length: 30}, (_, k) => `[White "opp${k}"]\n[Black "fianchetto"]\n[Result "0-1"]\n[WhiteElo "1100"]\n[BlackElo "1090"]\n[TimeControl "600"]\n[Date "2026.10.${String(k % 28 + 1).padStart(2, '0')}"]\n\n1. d4 Nf6 2. c4 g6 3. Nc3 Bg7 4. e4 O-O 5. Nf3 d6 6. Be2 e5 0-1\n`).join('\n');
  const K = await A.run(kid, '', books);
  console.log('\n== fianchetto:', K.n, 'games | home', JSON.stringify(K.home), '| systems', JSON.stringify(Object.keys(K.black.systems)), '| top leak', K.leaks[0] && [K.leaks[0].ch, K.leaks[0].uci, K.leaks[0].n].join(' '));
  assert(K.home.blackD4 === 'kid' && K.home.blackE4 === 'e5' && K.home.white === 'e4', 'the system the games fit: ' + JSON.stringify(K.home));
  assert((K.black.systems.kid || {}).n === 30 && K.black.off === 0 && K.leaks[0].ch === 'kid' && K.leaks[0].uci === 'e8g8' && K.leaks[0].n === 30, 'castling before the d-pawn is the leak, inside the King\'s Indian');
  assert(!('_games' in JSON.parse(JSON.stringify(K))), 'the games as read are never stored with the profile');
  const K2 = A.again(K, books, {blackD4: 'slav'});
  assert(K2.home.blackD4 === 'slav' && K2.leaks[0].ch === 'slav' && K2.leaks[0].uci === 'g8f6' && K2.leaks[0].n === 30 && K2.black.off === 30, 'with the Slav picked, the knight on move one is the leak: ' + JSON.stringify(K2.leaks[0]));
  assert(A.again(JSON.parse(JSON.stringify(K)), books, {blackD4: 'slav'}).home.blackD4 === 'kid', 'a stored profile has no games to read again and stays as it is');
  const V = await A.run(fs.readFileSync(path.join(root, 'data/games/vladapl_1.pgn'), 'utf8'), 'vladapl', books, null, {blackD4: 'kid'});
  assert(V.home.blackD4 === 'kid' && V.leaks.some(l => l.ch === 'kid') && !V.leaks.some(l => l.ch === 'slav'), 'given picks win over the habit');
  // the quick reader of a game's moves (sanMove) makes the very moves the chess library reads, on every stored game,
  // and Analyze.newest plays through only the games it is asked for
  let moves = 0, bad = 0, all = [];
  for (const f of fs.readdirSync(path.join(root, 'data/games'))) for (const g of A.parsePGN(fs.readFileSync(path.join(root, 'data/games', f), 'utf8'))){
    all.push(g); const a = new ctx.Chess(), b = new ctx.Chess();
    for (const san of g.moves){ const y = b.move(san, {sloppy: true}); if (!y) break; const x = A.sanMove(a, san); moves++;
      if (!x || x.from !== y.from || x.to !== y.to || x.promotion !== y.promotion || x.san !== y.san){ bad++; if (!x) a.move(san, {sloppy: true}); } }
  }
  console.log('\n== quick replay:', moves, 'moves,', bad, 'read differently');
  assert(moves > 9000 && bad === 0, 'the quick reader and the library agree on every move');
  const C = new ctx.Chess('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1');
  assert(A.sanMove(C, 'O-O-O').to === 'c1' && A.sanMove(C, 'O-O').to === 'g8' && A.sanMove(new ctx.Chess('8/P6k/8/8/8/8/7K/8 w - - 0 1'), 'a8=N').promotion === 'n' && A.sanMove(new ctx.Chess(), 'Ke2') === null, 'castling both ways, a promotion, and an illegal move refused');
  const mine = all.filter(g => /aqua_alpaca/i.test((g.h.White || '') + (g.h.Black || ''))), N3 = A.newest(mine, 'aqua_alpaca', 3);
  assert(N3.length === 3 && N3[0].t >= N3[1].t && N3[1].t >= N3[2].t && N3[0].h && N3[0].t === Math.max(...mine.map(g => Date.parse((g.h.UTCDate || g.h.Date).replace(/\./g, '-') + 'T' + (g.h.UTCTime || '00:00:00') + 'Z') || 0)), 'the newest three games, newest first');
  console.log(process.exitCode ? '\nanalysis checks FAILED' : '\nanalysis checks passed');
})();
