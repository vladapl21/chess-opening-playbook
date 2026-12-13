// The cage, in the page and in the build: node tests/cage_check.mjs
//
// A mate taught a step at a time shows the squares their king can still reach (the cage), and its lines count them.
// The page draws the cage itself (EGC in app/endings.js); the build has its own (pipeline/method.py) and writes the
// count after every move of every step's line (cg). This plays every such line through and holds the two to each
// other, then checks a few positions whose cage is known by hand. A line that counts the squares their king can step to
// in its place (ns: EGC.next) is held to the build the same way, and to their king's own moves.
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
import {createRequire} from 'module';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(import.meta.url);
const {Chess} = require(path.join(ROOT, 'app', 'vendor', 'chess.js'));
const tpl = fs.readFileSync(path.join(ROOT, 'app', 'template.html'), 'utf8'), js = fs.readFileSync(path.join(ROOT, 'app', 'endings.js'), 'utf8');
const grab = (src, re, what) => { const m = src.match(re); if (!m) throw new Error('not found in the page: ' + what); return m[0]; };
const code = [grab(tpl, /^const FILES = .*$/m, 'FILES'), grab(tpl, /^function fenArr\(f\)\{.*$/m, 'fenArr'), grab(tpl, /^const sqi = .*$/m, 'sqi'), grab(tpl, /^const sqn = .*$/m, 'sqn'),
  grab(js, /^const EGC = \{[\s\S]*?\n\};/m, 'EGC'), 'return EGC;'].join('\n');
const EGC = new Function(code)();
const D = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'build', 'data_endings.json'), 'utf8'));
let lines = 0, counts = 0, bad = 0;
for (const U of D.units) for (const L of U.along){
  if (!L.cg) continue;
  lines++;
  const ch = new Chess(L.fen), got = [EGC.of(ch.fen(), L.me).length];
  L.moves.forEach((u, k) => { ch.move({from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4]}); if (k % 2 === 0) got.push(ch.in_checkmate() ? 0 : EGC.of(ch.fen(), L.me).length); });
  counts += got.length;
  if (JSON.stringify(got) !== JSON.stringify(L.cg)){ bad++; console.log('MISMATCH', L.id, '\n  page ', got.join(' '), '\n  build', L.cg.join(' ')); }
}
// a mate taught by what each move takes from their king (bishop and knight) counts the squares it can step to: ns
let near = 0;
for (const U of D.units) for (const L of U.along){
  if (!L.ns) continue;
  lines++; near++;
  const ch = new Chess(L.fen), got = [EGC.next(ch.fen(), L.me).length];
  L.moves.forEach((u, k) => { ch.move({from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4]}); if (k % 2 === 0) got.push(EGC.next(ch.fen(), L.me).length); });
  counts += got.length;
  if (JSON.stringify(got) !== JSON.stringify(L.ns)){ bad++; console.log('MISMATCH (next)', L.id, '\n  page ', got.join(' '), '\n  build', L.ns.join(' ')); }
  // (and the squares the page draws are the squares its king has moves to, where it is its move)
  const c2 = new Chess(L.fen); L.moves.forEach((u, k) => { c2.move({from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4]});
    if (k % 2 === 0 && !c2.in_checkmate()){ const mv = c2.moves({verbose: true}).filter(m => !m.captured).map(m => m.to).sort().join(' '), sq = EGC.next(c2.fen(), L.me).sort().join(' ');
      if (mv !== sq){ bad++; console.log('MOVES', L.id, k, 'its moves', mv, 'drawn', sq); } } });
}
if (!near){ bad++; console.log('no line counts the squares their king can step to'); }
// known by hand: a queen a knight's jump from a king in the corner region, a rook's box, a stalemate, a check
const KNOWN = [['7k/8/8/6Q1/8/2K5/8/8 b - - 0 1', 'w', ['h7', 'h8']],                      // two squares on the edge
  ['8/8/2k5/8/8/3R4/8/4K3 b - - 0 1', 'w', null, 15],                                       // the rook's box: three files, five rows
  ['k7/2Q5/8/8/8/8/8/4K3 b - - 0 1', 'w', ['a8']],                                          // stalemate: its own square and no other
  ['1k6/2BB4/1K6/8/8/8/8/8 b - - 0 1', 'w', ['a8']],                                        // in check beside the corner: its own square does not count, the corner does
  ['k7/2B5/1KB5/8/8/8/8/8 b - - 0 1', 'w', []]];                                            // mate
// (one step of it: beside the corner with the bishops' check, one square; in the rook's box, the squares next to it)
for (const [fen, me, sq] of [['1k6/2BB4/1K6/8/8/8/8/8 b - - 0 1', 'w', ['a8']], ['8/8/2k5/8/8/3R4/8/4K3 b - - 0 1', 'w', ['b5', 'b6', 'b7', 'c5', 'c7']], ['k7/2B5/1KB5/8/8/8/8/8 b - - 0 1', 'w', []]]){
  const got = EGC.next(fen, me).sort();
  if (JSON.stringify(got) !== JSON.stringify(sq.slice().sort())){ bad++; console.log('KNOWN (next)', fen, 'got', got.join(' '), 'want', sq.join(' ')); }
}
for (const [fen, me, sq, n] of KNOWN){
  const got = EGC.of(fen, me).sort();
  const ok = sq ? JSON.stringify(got) === JSON.stringify(sq.slice().sort()) : got.length === n;
  if (!ok){ bad++; console.log('KNOWN', fen, 'got', got.join(' '), 'want', sq ? sq.join(' ') : n); }
}
console.log(`cage: ${lines} lines, ${counts} counts, ${KNOWN.length} known positions, ${bad} wrong`);
if (!lines || bad) process.exit(1);
