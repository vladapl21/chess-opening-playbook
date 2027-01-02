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
        ['Where do I start?', ['Home. Each unit teaches one opening a step at a time: watch a step, then play it from memory.', 'Then win a game down each of the unit\'s lines, without a slip. That passes the unit and opens the next.']],
        ['Where are the other tabs on a phone?', ['The bar at the bottom holds Home, Sandbox, Train and Mini games.', '<b>More</b> opens the rest: Endings, Quizzes, Your games, Analysis, Social and the Shop.']],
        ['How does a unit end?', ['With games, not a quiz: the other side picks one of the unit\'s lines the way players do, and a game won without a slip wins that line.', 'Win every line and the unit is passed. An endings unit ends the same way: its whole line alone, with no arrow, then new positions of the same kind.']],
        ['What is each tab for?', ['<b>Home</b>: the course, unit by unit, with the endings under it.', '<b>Train</b>: pick any spot in your book and learn every branch from it, or let the coach pick the spots you slip on.',
          '<b>Sandbox</b>: practice games where the other side plays what real players choose.', '<b>Endings</b>: learn the endings every player needs a step at a time, then practise them.', '<b>Your games</b>: how you score, and where your games leave your book.', '<b>Social</b>: your ratings on the leaderboard.', '<b>Shop</b>: outfits for your coach, paid for with tokens.']]
      ]],
      ['board', 'On the board', [
        ['How do I move a piece?', ['Drag it, or tap it and then tap the square.', 'On a phone the piece grows under your finger, and a soft disc marks the square it will land on.']],
        ['Why does the board play some moves by itself at the start?', ['A drill often starts part-way into a line. The board plays the moves that led there first, quickly, so you know where you are.', 'Press ← to go back through them and → to come forward again. The steps under the board do the same.', 'The board takes no move while you look back: come back to your move first, or tap the board.']],
        ['What do the arrows mean?', [`${sw('g')}<b>Green</b>: your book's move.`, `${sw('r')}<b>Red</b>: the move you played when it wasn't your book's, or a threat to watch.`,
          `${sw('e')}<b>Purple</b>: the engine's best moves, the boldest first.`, `${sw('b')}<b>Blue</b>: another idea a lesson points out.`, '<i class="hsw" style="--c:var(--dr-o)" aria-hidden="true"></i><b>Orange</b>: an arrow you draw yourself (a square you mark is red).']],
        ['Can I draw on the board?', ['Yes, with a mouse: press the right button on a square and drag to another to draw an arrow; press it on a square to mark the square. The same again takes it off.', 'Hold Shift to draw in green, Alt (Option on a Mac) in blue. A left click on the board clears it all, and so does a move. On a Mac, Control and a click is the right button.']],
        ['What do the signs on the moves mean?', [`${mk('key')} the move that punishes a mistake.`, `${mk('slip')}, ${mk('mistake')} and ${mk('blunder')}: how much a move gives away.`, 'They show in lessons, and on the board as you play a line or a practice game. A practice set shows none: it asks for the move.']],
        ['What are the numbers on my pieces?', ['The order your moves brought them out. A purple number is a move this line plays in another order than the main line.', 'The Move numbers switch beside the board turns them off.']],
        ['What does the bar beside the board show?', ['Who is better: the white part grows as White gets better, and fills the bar at checkmate.', 'The number is in pawns: plus means White is better, minus means Black is, whichever colour you play.']],
        ['When can I see the engine?', ['In a lesson (the Engine switch), on the board with the engine, and as soon as a line, a branch in Train, a practice game or an ending is over.', 'Then step back through the moves, or move a piece of either side to look at another line. Never while you are being asked for a move.']],
        ['Where is the engine in a course unit?', ['It comes on by itself when the last step of a line is over: under the board, and in the panel.', 'After an earlier step it would give the next step away, so it waits. Move one of the other side\'s pieces there and the board opens with the engine on that move.', 'When it is your turn, their pieces go where they could have gone instead of their last move.']],
        ['Can I try a move of my own?', ['Yes. On a lesson\'s board move any piece: a move your book plays opens its line, any other opens the board with the engine.']]
      ]],
      ['learn', 'Learning your book', [
        ['Where can I look through my book move by move?', ['The <b>Analysis</b> tab is a free board over your book. Move for either side.', 'On your turn it shows the move your book plays, with its reason. On the other side\'s turn it lists what they play there, likeliest first, with the name of the variation each move starts and how many of your lines go on from it.',
          'Under them: the named variations your book holds further on, the named moves it has no line for, and the lines that run on from the position, the longest first.', '<b>Flip the board</b> reads your other colour\'s book. The <b>Engine</b> switch adds the engine\'s line.', 'A move your book does not have leaves it: the card says so, and <b>Back to your book</b> returns.']],
        ['How does Train work?', ['<b>For you</b>: spots picked from where you slip and where your games leave your book, each with how long it takes.', '<b>Your openings</b>: open an opening, follow the replies and stop at any spot.',
          '<b>Train from here</b> asks for every branch from the spot, from memory. A move you have never played right, or keep slipping on, is shown first, and its branch comes round again at the end with no help.', 'A session you leave half-way waits on the page until you finish it.']],
        ['How do I choose what I\'m drilling?', ['Open <b>Your book</b>: the button under Today on Train, in the Sandbox\'s menu and in Settings. <button type="button" class="btn small" data-book="drill">Open Your book</button>', 'Every opening has a switch. Open one for its lessons, and a lesson for its lines: each has its own.', 'Off means the app stops asking for it: Train, today\'s five and practice games skip it. Nothing is removed: its progress waits until you switch it back on.', 'What you open yourself still works: a lesson\'s Drill this line, a unit\'s games.<span hidden> select filter disable turn off hide remove lines openings</span>']],
        ['Can I pause or hide an opening while I learn a new one?', ['Yes. Turn it off in <b>Your book</b>, or open the new one there and tap <b>Drill only this</b>.', 'A line that is off stops fading in your opening rating, and comes back as you left it.<span hidden> skip disable switch off</span>']],
        ['Can I add a second opening with White?', ['Yes: the Queen\'s Gambit. Open <b>Your book</b> and tap <b>Add</b> at the foot of White\'s column.', 'It sits beside your e-pawn openings. Nothing is put away, and practice games as White open with either first move.', 'To work on it alone, switch the other openings off there, or open one of its openings and tap <b>Drill only this</b>.', 'Its units lead the course on Home. Advanced settings takes it out again.<span hidden> d4 d-pawn new opening learn another</span>']],
        ['What does Train this mean?', ['The openings that need you most. Each weighs by how much of your games it holds that you would not play from memory today: how often you meet its lines, times how well you know them now.', 'Where your games say so it also weighs how you score there against your average, and where your own move left your book.']],
        ['How long does a session take?', ['The time on a card counts your moves in each branch, slower for lines that are new or slipped, with the slips you are likely to make.', 'It learns your own pace as you play.']],
        ['What is Tactics, in Train?', ['The common mistakes on the way down your own lines. <b>Your shot</b>: the other side leaves your book with a move players really make, and it loses. <b>Their shot</b>: the natural move you might play instead of your book\'s, and what it loses to. There you play their pieces.', 'A set is eight positions: the ones you missed come first, then the ones due again, then new ones by how often they come up.', '<b>Blitz</b> is three minutes and three strikes, with nothing explained until the end.']],
        ['What is the Greek gift?', ['The bishop gives itself up on the h-pawn in front of a castled king. If the king takes, the knight checks and the queen follows.', 'Your book plays it in several openings. Its page in Tactics has what must be on the board first, a drill for each answer of their king, and <b>Does it work here?</b> for the positions where it only looks the same.']],
        ['Why did the other side play a move that is not in my book?', ['In a Train session the other side now and then leaves your book with a mistake players really make there. Nothing says so: it is a gift, and the move that wins is yours to find.', 'Caught or not, the branch then goes back to its line. It is no slip and costs no star. The end of the session counts the gifts you caught.']],
        ['Why does a branch start in the middle?', ['A session asks each move once. A branch starts where it parts from the ones you have just played: the board plays the shared moves in, and the other side\'s new move is marked <b>Different this time</b>.', 'Branches you know come in a shuffled order, so the only way to tell which one you are in is to look at the move.']],
        ['What are the flame, the stars and the crest in Train?', ['The flame counts your right moves in a row through a session, from three. A slip puts it out.', 'A branch earns three stars clean, two when its slips gave little away, one otherwise, and none when a move was shown.', 'An opening\'s crest is how much of it is solid: bronze from a quarter of its lines, silver from half, gold from four fifths, and mastered when every line is.']],
        ['When does a line come back?', ['Play it clean and it comes back after a day, then after 2, 4, 8 and 16 days.', 'A slip starts it again: it is due at once.']],
        ['What happens when I play a wrong move?', ['The move goes back. The coach says why it isn\'t your book\'s move and what your book plays: play the green arrow to carry on.', 'A slip counts once, before anything is said.']],
        ['What are today\'s five?', ['Five lines a day, picked for you: what you slipped on, what is due, then new lines from lessons you have studied.', 'Five lines on a day keep your streak going.']],
        ['What is the Sandbox for?', ['Practice games. The other side plays the moves real players choose; you play your book.', 'A game ends where your book does. Clean games in a row make your run.']]
      ]],
      ['quizzes', 'Quizzes', [
        ['What is a quiz?', ['About ten lines of one variation, from memory, in one sitting.', 'The first line starts at move one. Each of the others starts where it leaves the lines already played, so no move is asked twice.']],
        ['How is a quiz marked?', ['Each line is marked by itself: a clean line is full marks, and a slip costs more the more it gave away and the shorter the line.', 'A move missed twice costs more again. Longer lines weigh more in the total.', 'A+ is 97% and up, A 93%, B 83%, C 73%, D 60%.']],
        ['What is a final exam?', ['Lines drawn from a whole variation, a whole opening or every opening of a colour: a different paper each time.', 'A quiz is passed at C−, an exam at B−.']],
        ['Does a quiz count for anything else?', ['Every line played in one counts as a line played from memory always does: its review date, your opening rating, your points.', 'The catalogue keeps your best mark for each quiz and exam.']],
        ['What if I leave in the middle?', ['The sitting is dropped: no mark is kept. The lines already played still count as lines.']]]],
      ['endings', 'Endings', [
        ['How are the endings taught?', ['On the Endings tab, under Learn: eight endings, each a step at a time. Watch a step, then play it yourself with no arrow.', 'A move as good as the step\'s is fine: the step\'s own move is played in its place. Then win the ending alone, from the start, and new positions of it.']],
        ['What do the rings and tinted squares mean?', ['In the bishop and knight mate, a red ring is a square your move takes from their king, and a blue arrow is the move it prepares.', 'The tinted squares are the ones their king can step to now. The line over your move says why their king went where it went.']],
        ['Can I get a hint?', ['Yes, in any ending: the first hint says which piece to move, the second shows the move.', 'A step or an ending played with a hint doesn\'t count: play it once more without one.']],
        ['What is Practise?', ['Every kind of ending at your level: pick the ones you want, or Everything. Easier and Harder move the level.']]
      ]],
      ['mini', 'Mini games', [
        ['What are the mini games?', ['Three short games on their own tab that train you to see the board in your head, each a little harder than the last, and a trainer that teaches the squares.', 'In all of them the clock starts with your first answer, and a miss knocks 3 seconds off it.', 'A key held down answers once: let it go before the next answer.', 'Your best in each is kept with your progress, on every device.']],
        ['How does Find the square work?', ['A square is named: tap it. The board has no letters and no numbers.', 'A miss names the square you tapped and rings the right one.', 'As White, a1 is the corner by your left hand. As Black it is the far corner on your right.']],
        ['How does Light or dark? work?', ['A square is named: say whether it is a light square or a dark one. The board has gone blank, and each square you answer shows in its colour.', 'Squares you have missed come up more often.', 'To see it: the corner square a1 is dark, one step along a row or a file flips the colour, and a diagonal keeps it.']],
        ['How does Follow the piece work?', ['One piece is on the board and a square is named. Yes if the piece can go there in one move, and then it does go there.', 'Three right in a row and the piece goes dark: it still moves, but you have to follow it in your head. Answers in the dark count double.', 'A miss puts the lights back on and shows the squares it could reach.', '<b>Pick the piece</b> on the game\'s panel: Knight, Queen, or All four. Each has its own record and its own badges.', 'With all four the pieces come in the same order every run: rook, bishop, knight, queen, a new one every six questions. With one piece it starts from a new square every six.']],
        ['How do I learn the squares and their colours?', ['<b>Learn the board</b>, on the Mini games page. Nothing in it is timed.', 'Each step is a memory aid, then a drill on it: so many right in a row pass the step. A miss stops and shows the reason for that very square.', 'Then two drills by heart, Every square and Every colour: a round is 16 squares, the ones you know least first. Three right in a row makes a square solid, and a miss starts it again.', 'On its own page, tap any square to see how to remember it.']],
        ['What are a mini game\'s medals?', ['Three scores to reach in one run, shown as three discs beside the game\'s best.', 'The first run to reach a score strikes its medal. Each is also a badge on your profile.']],
        ['Can I practise a mini game with help on the board?', ['Yes: <b>Practice</b>, in the game\'s settings.', 'The board shows its letters and numbers. Light or dark? keeps its colours, and in Follow the piece the piece never goes dark.', 'Nothing of a practice run is kept: no record, no points, no badge. At the end, <b>Play for a record</b> switches it off.']],
        ['Can I see the board from Black\'s side?', ['Yes: <b>Play as</b>, on the Mini games page and in every game\'s settings. White, Black, or Both.', 'With Both the board turns as you play: every six squares, or with each new piece. The side you are on is named beside the question, and the strip under the board is its colour.']],
        ['Can I restart a run?', ['Yes: <b>Restart</b>, beside the game\'s name, or the R key.', 'The run is dropped and a new one stands ready at once. Nothing of the dropped run is kept.']],
        ['What can I set in a mini game?', ['The settings are at the foot of the panel beside the board. On a phone, tap the gear beside Restart.', '<b>Practice</b>: the board shows everything, and nothing is kept.', '<b>Colour flash</b>: the square you answer flashes green when you are right and red when you are wrong. It is off to start with.', '<b>Miss effects</b>: the shot at the clock when you miss. Switched off, a miss shows only what it cost.', '<b>Sound</b> is the app\'s own: it goes on or off everywhere.', 'On a phone that can, <b>Vibration</b> gives a short buzz at an answer and a miss.', 'They follow you to every device, and none of them changes while a run is on.']],
        ['How do the mini games work on a phone?', ['A game fills the screen and nothing scrolls: the question, the board, the answers.', 'Under the answers: your best, the three badge scores, and <b>Stats and tips</b>, which opens what a wider screen keeps beside the board.', 'When a run ends, Play again takes a moment to come to life, so a thumb still tapping answers does not start the next run.']]
      ]],
      ['progress', 'Streaks, levels, ratings and the shop', [
        ['How does the streak work?', ['A day with five lines played counts: today\'s five, or any five.', 'Miss up to three days in a row and the streak is on hold, not lost: play five lines and it carries on.']],
        ['How do I earn points?', ['Everything played on a board: lessons, steps, clean lines, practice games, endings, practice sets, missed shots, your last games drilled, a good run in a mini game, units passed and finished days.', 'Each level needs a few more points than the one before.']],
        ['What is my opening rating?', ['A rating like a chess rating: every line you play from memory is a game against that line. A long line or a rare one is rated higher.', 'A clean run is a win. A run with slips is worth part of one, up to three quarters.', 'You are rated after ten lines. The first games move it a long way, later ones less. A line left past its review counts for less each day.']],
        ['What does a slip cost my rating?', ['It depends on the slip. A fine move that just isn\'t your book\'s costs little, a blunder about five times as much.', 'One slip in a long line costs less than one in a short line. Several slips cost more, and so does missing the same move twice.', 'A practice game counts for more than a drill: nobody says which line is coming.', 'The newest run of a line counts most. The box at the end of a run says what it was worth.']],
        ['What is my ending rating?', ['Every ending you play is a game against its rating: won or held without a slip or a hint wins it.', 'A slip costs by what it threw away: a slower win costs less than letting the win go. A hint costs more, and the move shown more still.', 'It is on the Endings tab and on Social.']],
        ['Who is on the leaderboard?', ['You, the players of the website who are signed in, the three coaches and practice rivals. The coaches and the rivals play a little every day.', 'Settings, Show me on the leaderboard, takes you off it.']],
        ['When do I get a rating badge?', ['Every hundred points from 1,100, for each rating. Your profile shows the ones you have and the next.']],
        ['How do I get tokens?', ['One for each badge, one for every third day in a row, and one for each level from 5 on.', 'The shop opens at level 5, with a new shelf every day.']]
      ]],
      ['games', 'Your games', [
        ['Which ratings does Your games show?', ['Bullet, blitz and rapid, each with its best and its line through the months. Tap one to see its chart.', 'Your openings are read from blitz and rapid games. Bullet is too fast for that: only its rating is kept.']],
        ['Where do my games come from?', ['Your chess.com or Lichess username, given when you start: your book is built around the openings you already play.', 'On the website your newest games are read again for the monthly recap and the check on your last games.']],
        ['What if I have few games, or none?', ['You get a book all the same. A few games are read as they are; with none, you pick your openings yourself.', 'Connect a chess account later from Your games, and your book stays as you made it.']],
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
  KEYS: [['← →', 'Back or forward one move (during a drill too: back through the moves so far)'], ['Home End', 'The first or the last move'], ['F', 'Flip the board (the board with the engine, Learn the board)'], ['Enter', 'The next practice game (Sandbox), another run of a mini game, or Next in Learn the board'], ['R', 'Restart a mini game\'s run'], ['← L', 'Light (Light or dark?)'], ['→ D', 'Dark (Light or dark?)'], ['← Y', 'Yes (Follow the piece)'], ['→ N', 'No (Follow the piece)'], ['Esc', 'Close a sheet'], ['?', 'This help'],
    ['Right-drag', 'Draw an arrow (Shift: green, Alt: blue)'], ['Right-click', 'Mark a square'], ['Click', 'Clear what you drew']],
  sheet(){ return document.getElementById('helpSheet'); },
  isOpen(){ const h = this.sheet(); return !!h && !h.hidden; },
  open(at){
    if (!document.getElementById('setSheet').hidden) Settings.close();
    if (typeof Acct !== 'undefined' && !document.getElementById('acctSheet').hidden) Acct.close();
    if (typeof Mini !== 'undefined') Mini.sheetClose();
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
