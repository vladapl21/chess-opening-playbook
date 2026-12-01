// Exact tables for the mates with two pieces, worked out backwards from the mates
// (node pipeline/endtables4.mjs [kbbk] [kbnk] [krrk]):
//   kbbk   king and two bishops against a lone king
//   kbnk   king, bishop and knight against a lone king
//   krrk   king and two rooks against a lone king, never leaving a rook to be taken (so a little longer, here and
//          there, than the quickest mate there is: the method never gives a rook away either)
// plies to mate with best play on both sides. They are for the build alone (pipeline/method.py picks and checks the
// moves of a line to play along with them): 33 MB each, so they are written to data/endings/tb4/, which is not
// committed, and the page never sees them. What the build works out with them is kept in its cache, so a rebuild
// needs neither this script nor its files.
//
// The stronger side is White. Squares are 0..63 (a1 = 0, h1 = 7, a8 = 56). One byte per position, index
// ((((wk * 64 + a) * 64 + b) * 64 + bk) * 2 + side to move (0 White, 1 Black); a and b are the two bishops, the
// bishop and then the knight, or the two rooks. 0 is a draw (or no legal position), anything else the distance in plies plus one.
//
// The method: every position where Black is mated is lost in 0. A White-to-move position that has a move into a
// position lost in n is won in n + 1 (the first time one is found: they are found in order). A Black-to-move
// position is lost in n + 2 when its last move still open leads to a win in n + 1; a move that takes a piece is
// never closed (what is left can't mate), and a position with no move and no check is stalemate.
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'data', 'endings', 'tb4');
const F = s => s & 7, R = s => s >> 3;
const KM = [], NM = [], ADJ = new Uint8Array(64 * 64);
for (let s = 0; s < 64; s++){
  const k = [], n = [];
  for (let df = -2; df <= 2; df++) for (let dr = -2; dr <= 2; dr++){
    const f = F(s) + df, r = R(s) + dr; if (f < 0 || f > 7 || r < 0 || r > 7 || (!df && !dr)) continue;
    if (Math.abs(df) <= 1 && Math.abs(dr) <= 1) k.push(r * 8 + f);
    if (Math.abs(df) + Math.abs(dr) === 3 && df && dr) n.push(r * 8 + f);
  }
  KM.push(k); NM.push(n); for (const t of k) ADJ[s * 64 + t] = 1;
}
const DIAG = [[1, 1], [1, -1], [-1, 1], [-1, -1]], ORTH = [[1, 0], [-1, 0], [0, 1], [0, -1]];
// the squares along each line from s, nearest first
const rays = dirs => Array.from({length: 64}, (_, s) => dirs.map(([df, dr]) => { const o = []; let f = F(s) + df, r = R(s) + dr; while (f >= 0 && f < 8 && r >= 0 && r < 8){ o.push(r * 8 + f); f += df; r += dr; } return o; }));
const BRAYS = rays(DIAG), RRAYS = rays(ORTH);
// does a bishop (a rook) on s attack t, with the blockers x and y on the board (64 for none)?
function bHits(s, t, x, y){
  const df = F(t) - F(s), dr = R(t) - R(s); if (!df || Math.abs(df) !== Math.abs(dr)) return false;
  const st = (dr > 0 ? 8 : -8) + (df > 0 ? 1 : -1);
  for (let q = s + st; q !== t; q += st) if (q === x || q === y) return false;
  return true;
}
function rHits(s, t, x, y){
  const df = F(t) - F(s), dr = R(t) - R(s); if ((df && dr) || (!df && !dr)) return false;
  const st = df ? (df > 0 ? 1 : -1) : (dr > 0 ? 8 : -8);
  for (let q = s + st; q !== t; q += st) if (q === x || q === y) return false;
  return true;
}
const nHits = (s, t) => { const df = Math.abs(F(s) - F(t)), dr = Math.abs(R(s) - R(t)); return df + dr === 3 && df && dr; };
const PIECES = {kbbk: 'BB', kbnk: 'BN', krrk: 'RR'};

function build(name){
  const [TA, TB] = PIECES[name];
  const SZ = 64 * 64 * 64 * 64, I = (wk, a, b, bk) => ((wk * 64 + a) * 64 + b) * 64 + bk;
  const W = new Uint8Array(SZ), B = new Uint8Array(SZ), cnt = new Uint8Array(SZ);
  const hits = (T, s, t, x, y) => T === 'B' ? bHits(s, t, x, y) : T === 'R' ? rHits(s, t, x, y) : nHits(s, t);
  // is t attacked by White's two pieces (a and b; 64 = that piece is off the board), the kings standing on wk and
  // (for blocking) nowhere: Black's king never blocks a line onto the square it steps to
  const hit = (t, wk, a, b) => (a < 64 && hits(TA, a, t, wk, b)) || (b < 64 && hits(TB, b, t, wk, a));
  // where a piece on s could have come from, the others standing on x, y and z
  const from = (T, s, x, y, z, f) => {
    if (T === 'N'){ for (const q of NM[s]) if (q !== x && q !== y && q !== z) f(q); return; }
    for (const ray of (T === 'B' ? BRAYS : RRAYS)[s]) for (const q of ray){ if (q === x || q === y || q === z) break; f(q); }
  };
  const legal = (wk, a, b, bk) => wk !== a && wk !== b && wk !== bk && a !== b && a !== bk && b !== bk && !ADJ[wk * 64 + bk];
  let qB = [], qW = [];
  // ---- every Black-to-move position: its legal moves counted, the mates found
  let mates = 0, stale = 0;
  for (let wk = 0; wk < 64; wk++) for (let a = 0; a < 64; a++){ if (a === wk) continue;
    for (let b = 0; b < 64; b++){ if (b === wk || b === a) continue;
      for (let bk = 0; bk < 64; bk++){
        if (bk === wk || bk === a || bk === b || ADJ[wk * 64 + bk]) continue;
        const i = I(wk, a, b, bk); let n = 0, open = false;
        for (const t of KM[bk]){
          if (t === wk || ADJ[wk * 64 + t]) continue;
          if (t === a){ if (!hit(t, wk, 64, b)){ n++; open = true; } continue; }
          if (t === b){ if (!hit(t, wk, a, 64)){ n++; open = true; } continue; }
          if (!hit(t, wk, a, b)) n++;
        }
        if (!n){ if (hit(bk, wk, a, b)){ B[i] = 1; qB.push(i); mates++; } else { cnt[i] = 255; stale++; } }
        else cnt[i] = open ? 255 : n;
      }
    }
  }
  console.log(name, 'mates', mates, 'stalemates', stale);
  // ---- backwards, a ply at a time
  let ply = 0, maxW = 0, maxB = 0;
  const wonFrom = (wk, a, b, bk) => {              // a White-to-move position one move before one lost in `ply`
    if (hit(bk, wk, a, b)) return;                  // Black's king can't be in check with White to move
    const i = I(wk, a, b, bk); if (W[i]) return; W[i] = ply + 2; qW.push(i);
  };
  while (qB.length){
    qW = [];
    for (const i of qB){
      const bk = i & 63, b = (i >> 6) & 63, a = (i >> 12) & 63, wk = i >> 18;
      for (const s of KM[wk]) if (s !== a && s !== b && s !== bk && !ADJ[s * 64 + bk]) wonFrom(s, a, b, bk);           // the king came from s
      from(TA, a, wk, b, bk, s => wonFrom(wk, s, b, bk));
      from(TB, b, wk, a, bk, s => wonFrom(wk, a, s, bk));
    }
    if (qW.length) maxW = ply + 1;
    qB = [];
    for (const i of qW){
      const bk = i & 63, b = (i >> 6) & 63, a = (i >> 12) & 63, wk = i >> 18;
      for (const s of KM[bk]){                       // Black's king came from s
        if (s === wk || s === a || s === b || ADJ[s * 64 + wk]) continue;
        const j = I(wk, a, b, s); if (B[j] || cnt[j] === 255 || !cnt[j]) continue;
        if (--cnt[j] === 0){ B[j] = ply + 3; qB.push(j); }
      }
    }
    ply += 2; if (qB.length) maxB = ply;
  }
  console.log(name, 'longest win', maxW, 'plies (mate in', (maxW + 1) / 2, '), longest loss', maxB, 'plies');
  fs.mkdirSync(OUT, {recursive: true});
  const out = Buffer.alloc(SZ * 2);
  for (let i = 0; i < SZ; i++){ out[i * 2] = W[i]; out[i * 2 + 1] = B[i]; }
  fs.writeFileSync(path.join(OUT, name + '.bin'), out);
  console.log(name, 'written', out.length);
}
const want = process.argv.slice(2);
for (const n of ['kbbk', 'kbnk', 'krrk']) if (!want.length || want.includes(n)) build(n);
