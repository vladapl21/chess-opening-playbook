/* Help: the sheet behind the ? beside Settings and the account (on a phone with no room for it in the corner, the first
   row of Settings opens it). Short answers to the questions players ask, the way chess.com's and lichess's help pages
   are laid out (a search, then the questions by subject, then the keys the boards answer to), folded so that only the
   question that is opened says more. Its words follow the house rules: plain words, "your book", no notation. */
const Help = {
  q: '', at: null,
  sw: c => `<i class="hsw" style="--c:var(--arr-${c})" aria-hidden="true"></i>`,
  // [id, heading, [[question, [answer lines]]]]: an answer is a few short lines, never a paragraph
  sections(){
    const sw = this.sw, mk = k => typeof markChip === 'function' ? markChip(k) : '';
    return [
      ['start', 'Getting started', [
        ['What is mychessprep.com?', ['It teaches you a set of openings to play with White and with Black: your book.', 'The lines are the ones players at your level really meet, so what you learn comes up in your games.']],
        ['Where do I start?', ['Home. Each unit teaches one opening a step at a time: watch a step, then play it from memory.', 'After the steps: drill the unit\'s lines, play its practice games, then pass its checkpoint.']],
        ['What is each tab for?', ['<b>Home</b>: the course, unit by unit, with the endings under it.', '<b>Train</b>: pick any spot in your book and learn every branch from it, or let the coach pick the spots you slip on.',
          '<b>Sandbox</b>: practice games where the other side plays what real players choose.', '<b>Endings</b>: the endgames every player needs.', '<b>Your games</b>: how you score, and where your games leave your book.', '<b>Shop</b>: outfits for your coach, paid for with tokens.']]
      ]],
      ['board', 'On the board', [
        ['How do I move a piece?', ['Drag it, or tap it and then tap the square.', 'On a phone the piece grows under your finger, and a soft disc marks the square it will land on.']],
        ['What do the arrows mean?', [`${sw('g')}<b>Green</b>: your book's move.`, `${sw('r')}<b>Red</b>: the move you played when it wasn't your book's, or a threat to watch.`,
          `${sw('e')}<b>Purple</b>: the engine's best moves, the boldest first.`, `${sw('b')}<b>Blue</b>: another idea a lesson points out.`]],
        ['What do the signs on the moves mean?', [`${mk('key')} the move that punishes a mistake.`, `${mk('slip')}, ${mk('mistake')} and ${mk('blunder')}: how much a move gives away.`, 'They show in lessons, and on the board as you play a line or a practice game. A checkpoint shows none: it asks for the move.']],
        ['What are the numbers on my pieces?', ['The order your moves brought them out. A purple number is a move this line plays in another order than the main line.', 'The Move numbers switch beside the board turns them off.']],
        ['What does the bar beside the board show?', ['Who is better: the white part grows as White gets better, and fills the bar at checkmate.', 'The number is in pawns: plus means White is better, minus means Black is, whichever colour you play.']],
        ['When can I see the engine?', ['In a lesson (the Engine switch), on the board with the engine, and as soon as a line, a practice game or a checkpoint is over.', 'Never while you are being asked for a move.']],
        ['Can I try a move of my own?', ['Yes. On a lesson\'s board move any piece: a move your book plays opens its line, any other opens the board with the engine.']]
      ]],
      ['learn', 'Learning your book', [
        ['How does Train work?', ['<b>For you</b>: spots picked from where you slip and where your games leave your book.', '<b>Your openings</b>: open an opening, follow the replies and stop at any spot.',
          '<b>Learn</b> shows each branch from the spot move by move, with the reason for every move, then you play it from memory.', '<b>From memory</b> asks for every branch with no arrows. A branch you slip on comes round again.']],
        ['When does a line come back?', ['Play it clean and it comes back after a day, then after 2, 4, 8 and 16 days.', 'A slip starts it again: it is due at once.']],
        ['What happens when I play a wrong move?', ['The move goes back. The coach says why it isn\'t your book\'s move and what your book plays: play the green arrow to carry on.', 'A slip counts once, before anything is said.']],
        ['What are today\'s five?', ['Five lines a day, picked for you: what you slipped on, what is due, then new lines from lessons you have studied.', 'Five lines on a day keep your streak going.']],
        ['What is the Sandbox for?', ['Practice games. The other side plays the moves real players choose; you play your book.', 'A game ends where your book does. Clean games in a row make your run.']]
      ]],
      ['progress', 'Streaks, levels and the shop', [
        ['How does the streak work?', ['A day with five lines played counts: today\'s five, or any five.', 'Miss up to three days in a row and the streak is on hold, not lost: play five lines and it carries on.']],
        ['How do I earn points?', ['Lessons, steps, clean lines, practice games, checkpoints and finished days all give points.', 'Each level needs a few more points than the one before.']],
        ['How do I get tokens?', ['One for each badge, one for every third day in a row, and one for each level from 5 on.', 'The shop opens at level 5, with a new shelf every day.']]
      ]],
      ['games', 'Your games', [
        ['Where do my games come from?', ['Your chess.com or Lichess username, given when you start: your book is built around the openings you already play.', 'On the website your newest games are read again for the monthly recap and the check on your last games.']],
        ['What is on Your games?', ['<b>Overview</b>: how you score, by kind of game.', '<b>Openings</b>: each opening of your book, and where your games leave it.', '<b>Games</b>: your last three games, checked against your book.', '<b>Recap</b>: each month in numbers.']]
      ]],
      ['account', 'Account and devices', [
        ['Do I need an account?', ['No: your progress is kept in this browser.', 'Sign in to have it on every device. What each device has done is joined up, never written over.']],
        ['Can I use it as an app?', ['Yes: Settings, then Install as an app. After the first visit it opens with no connection.']],
        ['How do I change my openings?', ['Settings, then Advanced settings: pick another line for a slot and type your username to confirm.']],
        ['How do I start again?', ['Settings, then Advanced settings, then Reset account. It asks for your username first.']]
      ]]
    ];
  },
  KEYS: [['← →', 'Back or forward one move'], ['Home End', 'The first or the last move'], ['F', 'Flip the board (the board with the engine)'], ['Enter', 'The next practice game (Sandbox)'], ['Esc', 'Close a sheet'], ['?', 'This help']],
  sheet(){ return document.getElementById('helpSheet'); },
  isOpen(){ const h = this.sheet(); return !!h && !h.hidden; },
  open(at){
    if (!document.getElementById('setSheet').hidden) Settings.close();
    if (typeof Acct !== 'undefined' && !document.getElementById('acctSheet').hidden) Acct.close();
    this.q = ''; this.at = at || null; this.sheet().hidden = false; this.render();
    const P = document.getElementById('helpPanel'), t = at && P.querySelector(`[data-hsec="${at}"]`);
    if (t){ t.scrollIntoView({block: 'start'}); }
    // the search is the first thing a keyboard gets; on a touch screen the close button, so no keyboard comes up unasked
    (matchMedia('(hover:hover)').matches ? P.querySelector('#helpQ') : P.querySelector('.x')).focus({preventScroll: true});
  },
  close(){ const h = this.sheet(); if (!h || h.hidden) return; h.hidden = true; const b = document.getElementById('helpBtn'); (b && b.offsetParent ? b : document.getElementById('setBtn').offsetParent ? document.getElementById('setBtn') : document.getElementById('acctBtn')).focus({preventScroll: true}); },
  // the words to search in a question: its own and its answer's, without the markup
  plain: x => String(x).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim().toLowerCase(),
  render(){
    const P = document.getElementById('helpPanel'); if (!P) return;
    P.innerHTML = `<button class="x" type="button" aria-label="Close" data-key="Esc" data-helpx>×</button>
      <div><h2 id="helpTitle">Help</h2></div>
      <label class="hsearch"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg><input id="helpQ" type="search" placeholder="Search help" autocomplete="off" enterkeyhint="search" aria-label="Search help"></label>
      <div class="hquick">${typeof Tour !== 'undefined' && PERSONA !== 'new' ? '<button type="button" class="btn small" data-helptour>Take the tour again</button>' : ''}<button type="button" class="btn small hkeysbtn" data-helpgo="keys">Keyboard shortcuts</button></div>
      <div id="helpBody"></div>`;
    const q = P.querySelector('#helpQ'); q.value = this.q;
    q.oninput = () => { this.q = q.value; this.body(); };
    this.body();
  },
  body(){
    const B = document.getElementById('helpBody'); if (!B) return;
    const q = this.plain(this.q), words = q ? q.split(' ').filter(Boolean) : [], hit = s => words.every(w => s.includes(w));
    let n = 0;
    const secs = this.sections().map(([id, h, items]) => {
      const shown = items.filter(([qq, a]) => !words.length || hit(this.plain(qq + ' ' + a.join(' '))));
      n += shown.length; if (!shown.length) return '';
      return `<section class="hsec" data-hsec="${id}"><p class="kicker">${h}</p>${shown.map(([qq, a]) => `<details class="hq" ${words.length ? 'open' : ''}><summary>${qq}</summary><ul>${a.map(x => `<li>${x}</li>`).join('')}</ul></details>`).join('')}</section>`;
    }).join('');
    const keysHit = !words.length || hit(this.plain('keyboard shortcuts keys ' + this.KEYS.map(k => k.join(' ')).join(' ')));
    const keys = keysHit ? `<section class="hsec hkeys" data-hsec="keys"><p class="kicker">Keyboard shortcuts</p><dl>${this.KEYS.map(([k, t]) => `<div><dt>${k.split(' ').map(x => `<kbd>${x}</kbd>`).join('')}</dt><dd>${t}</dd></div>`).join('')}</dl></section>` : '';
    B.innerHTML = secs + keys + (n || keys ? '' : `<p class="hnone">Nothing in the help mentions “${esc(this.q.trim())}”.</p>`);
  }
};
document.getElementById('helpBtn').addEventListener('click', () => Help.open());
document.getElementById('helpSheet').addEventListener('click', e => {
  if (e.target.id === 'helpSheet' || e.target.closest('[data-helpx]')){ Help.close(); return; }
  if (e.target.closest('[data-helptour]')){ Help.close(); Tour.start(true); return; }
  const g = e.target.closest('[data-helpgo]'); if (g){ const t = document.querySelector(`#helpPanel [data-hsec="${g.dataset.helpgo}"]`); if (t) t.scrollIntoView({block: 'start', behavior: reduced ? 'auto' : 'smooth'}); }
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && Help.isOpen()){ e.preventDefault(); Help.close(); return; }
  // ? opens it from anywhere but a field (lichess's key for its shortcuts)
  if (e.key === '?' && !Help.isOpen() && !(e.target.closest && e.target.closest('input,textarea,select,[contenteditable]')) && !(typeof Acct !== 'undefined' && Acct.mode)){ e.preventDefault(); Help.open(); }
});
new MutationObserver(() => { if (Nav.on && !Nav.busy) setHash(); }).observe(document.getElementById('helpSheet'), {attributes: true, attributeFilter: ['hidden']});
