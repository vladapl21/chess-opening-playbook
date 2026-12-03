// The move explainer (app/ideas.js) for scripts: one JSON request per line on stdin, [fen, uci, me, prev], and one JSON
// answer per line on stdout, the lines it writes for that move. pipeline/walk_facts.py uses it.
const fs = require('fs'), path = require('path'), vm = require('vm'), readline = require('readline');
const root = path.join(__dirname, '..');
const ctx = {console, exports: {}, module: {exports: {}}};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(root, 'app/vendor/chess.js'), 'utf8') + '\n;globalThis.Chess = typeof Chess !== "undefined" ? Chess : exports.Chess;', ctx);
vm.runInContext(fs.readFileSync(path.join(root, 'app/ideas.js'), 'utf8') + '\n;globalThis.Ideas = Ideas;', ctx);
const I = ctx.Ideas;
const rl = readline.createInterface({input: process.stdin});
rl.on('line', s => {
  let out = [];
  try { const [fen, u, me, prev] = JSON.parse(s); out = I.of(fen, u, {me, prev: prev || null}).lines; } catch(e){ out = ['?' + e.message]; }
  process.stdout.write(JSON.stringify(out) + '\n');
});
