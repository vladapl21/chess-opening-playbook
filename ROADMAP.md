# Roadmap: mychessprep, from my playbook to a personal opening trainer

**Where this is going.** Anyone opens the app, is greeted Duolingo-style, signs up, brings in their recent games, and gets an opening repertoire matched to how they actually play. When the games don't settle a choice, they pick between options shown as boards. Then they work through a gamified course built from their own games: openings a step at a time, games won down every line, endings won alone, and threat-spotting from their own blunders.

**Today's app** is that course for one player (me), built by hand from 200 of my games. The plan below turns each hand-made step into something the app does for any player, in small releases that are each usable on their own.

## Decisions (November 8, 2026)

| Question | Decision | Why |
|---|---|---|
| Hosting | Static site on GitHub Pages, served from `main` → `/docs` | Free, already set up, and the app is one page |
| A domain of its own (November 29) | mychessprep.com: the same `docs` folder, served by Cloudflare from this repository. The app's name follows the domain: mychessprep | Still free and still static: no traffic limit, nothing to build on the host, and the site works from any address |
| A wrong move (November 29) | Explained in full at once, the book's move included, in line drills and the Sandbox. The slip is counted before anything is shown | "Not your book's move" teaches nothing on move four, where nothing hangs. The reasons are what make a move stick |
| Accounts | Supabase: Auth plus Postgres with row-level security | Free tier, works from a static site, and has room for each player's games and repertoire later |
| Sign-in | Email and password | No extra setup. Google can be added later |
| Who uses it this week | Just me, with everything built so others can join later | Real use first, then open it up |
| Repertoires for other players | Ready-made systems from a library, matched to their games; the player chooses on toss-ups | Keeps the hand-checked lines and notes, and makes personalisation a matching problem |
| Bringing in games | chess.com or Lichess username (public APIs), PGN upload as a fallback | No files to export for most people |
| Where analysis runs | In the browser (a Web Worker, Stockfish compiled to WebAssembly), results saved to the account | No server costs, and games never leave the device unprocessed |
| The claude.ai artifact | Stays as a personal build with its own storage | Its sandbox blocks network calls, so it can't reach Supabase. The site is the main app |
| What comes first (November 12) | The systems library. Personal playbooks stay unannounced until players who prefer other openings have real lessons to choose | A playbook that tells half its players "your opening is not written yet" is not a product |
| Visitors without an account | The welcome screen and the Sandbox. Same tabs, the rest locked until games are in | The site is the product now, not a showcase of one player's book |
| How many games (December 12) | No bar. An account gets a playbook whatever it has: its games read as they are, or the library's playbook with the main choices asked when there are none | A bar of 200 games kept a player who had signed up and linked an account locked out of every tab, with nothing to do about it |
| Games in | Username first (chess.com and Lichess public APIs, called from the page), PGN file as the fallback. 150 is the target, 50 the minimum | No export step for most players |
| The analysis | A script in the page: rules and counting, no language model, no engine (`app/analyze.js`) | Instant, free, the same answer every time, and it runs under Node for tests |
| The coach | Three faces to choose from in Settings and on the bring-your-games screen (Pip the knight, Rocco the rook, Dot the pawn; `COACHES` and `FACES` in `product.js`), bottom right, speech bubbles. Says something the first time a tab is opened and after a drill; never during a test; can be switched off | Short things read better in a bubble than in a block of text |
| One position, one move (November 12) | The build fails when two move orders reach one position and the book answers differently, or when a label claims a pin, a guard or an attack that is not on the board. Each setup has one order, with a stated reason wherever it changes | A drill that asks for two different moves in one position can't be memorised, and a label that is wrong once makes every label suspect |
| Changed lines (November 12) | Every line carries a version that goes up when its moves change; an older progress record counts as due and is marked Changed | Lines get rewritten, and nobody should be told they have mastered moves the line no longer has |
| Engine in the app (November 10) | Stockfish.js 19, lite single-threaded build, in a web worker; hidden while you are being tested | Runs on a plain static host with no special headers, and the same worker will do the game analysis in Phase 3 |

Facts that shape the design:

- Lichess's [opening explorer API now requires authentication](https://lichess.org/@/thibault/blog/the-opening-explorer-now-requires-authentication/FSWh9Zg3), so the app can't ask it for opponent statistics at run time. Opponent move odds get baked into each system pack at build time, as the books already do with Maia.
- chess.com's public API sometimes answers browsers without CORS headers. If that bites, imports go through a small Supabase Edge Function.
- Supabase's built-in email sender allows only a few emails an hour. That's fine for one player, but a custom SMTP sender is needed before friends join.

## Phase 0: the live site (done)

- The course is merged into `main` (PR #1).
- GitHub Pages: Settings → Pages → Deploy from a branch → `main` / `/docs`. Vlad switches this on; the GitHub proxy can't change repository settings.

## Phase 1: accounts and synced progress

- `supabase/schema.sql`: `profiles` and `progress` tables, row-level security (each person sees only their own rows), grants, and a trigger that creates a profile on sign-up.
- The site build loads `@supabase/supabase-js@2.105.4` from jsDelivr. The project URL and publishable key live in `app/site.json` (both public by design). The artifact build leaves accounts out.
- An account sheet in the header: create an account, sign in, reset a password, sign out, and a status that says when progress was last saved.
- Sync is local-first. Every save goes to the browser at once and to the account a second later. Progress is pulled and merged on sign-in, on load, and whenever the tab comes back into view. Merge rules: the newest record wins for each drill line and puzzle; course steps keep the best score and any completion; sandbox counters keep the higher number. Progress made without an account is adopted by the first account that signs in on that device. A different account signing in on the same device starts from its own saved progress instead.
- Tested in Playwright against a fake Supabase that keeps one in-memory server across two browsers ("two devices").

## Phase 1.5: the engine, plans and the rest of the course (done)

- **Sign-in after signing out.** The account sheet opens on "Sign in" with the last email filled in, with tabs for both forms.
- **A built-in engine.** Stockfish.js runs in the browser: the three best moves in words, the other side's idea (a search with the move handed to them), and the line it expects. It is off during drills, practice games and checkpoints and comes on when they end.
- **The explore board.** "Play on from here" at the end of any line, drill, puzzle, practice game or missed checkpoint position: moves for both sides, or the engine answers.
- **Plans.** One card per lesson for the position its main line ends in: king, pawns, pieces, target, their plan, watch for (`content/plans.py`).
- **The four units that were "coming soon".** The Black Scotch, Vienna and King's Gambit lines rebuilt around the bishop-to-c5 setup, and two skill units from my own games: Finish the job and Endings.

## Phase 1.6: one move per position (done)

- **The complaint.** Two Slav lines reached the same position by different move orders and then asked for different moves, and one of them called a bishop sortie a pin when nothing was pinned.
- **One order for the Slav setup,** used in the Queen's Gambit, London, Colle, Torre, Veresov and Réti lessons, with the reason written at each place where the order has to change (README, "One setup, one order").
- **The same sweep over both books.** 43 lines changed, 18 added, 10 removed. Along the way the engine found a real hole: in the Colle, closing the chain with the e-pawn before the c-pawn let White's queen check and win the b-pawn.
- **`pipeline/lint_claims.py`** checks repeats, pin claims and labels that say a move guards or hits a piece; `assemble.py` runs it and stops on a finding.
- **Line versions** (`data/line_versions.json`), so the changed lines came back into review marked Changed.

## Phase 1.7: fixes from play (done, November 12)

- Engine numbers follow the usual convention for both colours (plus: White is better); a key under the engine card says so.
- Skill units: every wrong move has a reason (`pipeline/explain_skills.py`), longer tricks are listed and can be played out, safe moves that are not the engine's first choice count, "Show me the danger", and the engine per position in practice sets.
- Sandbox: several openings at once.
- Three coaches to choose from: Pip, Rocco and Dot. Bigger face, narrower bubble.
- Settings and the account button moved out of the header into the corner of the screen; the header fits one row on an ordinary monitor and centres its rows when it has to wrap.
- A lesson opened from a course unit has "Next lesson" at the top. The Sandbox has "Free play: pick openings" to leave a course practice game.

## Phase 1.32: mychessprep, a coach for every wrong move, a phone that holds still (done, November 29)

- **The site is mychessprep.com** and the app is mychessprep: the header, the title, the name under the home-screen icon, shared links. Cloudflare serves the `docs` folder from this repository; the old github.io address forwards. The service worker now keeps the page and the engine on the first visit, so the app opens with no connection from then on (the live site had kept nothing until the second visit).
- **A wrong move is explained like a coach would**, in a line drill and in a Sandbox game: a verdict (a sound move is called one), why not (the answer that punishes it; a threat left standing; a square or a line your own next moves need; a piece moved twice, the queen or an edge pawn before the pieces; an order slip; another opening by its name), what the engine makes of it (both moves searched side by side, said in words), and why the book's move (its note in full, its place in your order, how many of the opening's lines play it). Both moves are arrows on the board, and Show me plays the answer out and puts the position back.
- **The other side answers at once.** No wait between moves and no "is choosing" line, in drills, the Sandbox, the reviews and the endings; the explore board's engine answers in a third of a second.
- **One Course page.** The endings are under the openings (no switch between two courses), and one or two endings units are among the library's Also for you, picked by what got away.
- **A phone that holds still.** The document no longer scrolls on a phone (the page scrolls inside the app), so the bar at the bottom cannot move with a browser's bars or a bounce; the page does not zoom; and everything that is tapped is sized for a thumb, with the shop's Daily shop | Locker a full row.

## Phase 1.33: the coach's card redrawn, and a name in lower case (done, November 29)

- **The coach's word on a wrong move, redrawn.** Four parts in one order: the verdict (the sign on the coach's picture, what it costs in a few words), **what to do now** (*Your turn again. Your move went back: play the green arrow to carry on*, with the green arrow breathing on the board), **You played** under the red arrow's colour and **Your book plays** under the green one's, with the order of your moves as three chips. Plain words throughout: nothing is said "by the engine", and the phrases that leaned on a term are rewritten.
- **mychessprep**, one word in lower case: the wordmark (light, bold, bold in green), the title, the name under the home-screen icon, the shared-link picture.
- **Found on the live site, and fixed in the page:** plain `http://` was served as it was (no service worker there, and a second sign-in beside the real one), so the page now sends it to `https://` and says so in a header; the `www` name is sent on the same way once it exists; an expired email link, which the accounts service reports after the `#`, now says it has expired instead of showing the welcome screen; a link's code survives the hop from the old github.io address.

## Phase 1.46: endings learnt by playing them, Train that teaches only what you don't know, a board that is the screen (done, December 6)

- **Endings: Learn and Practise.** The Endings tab opens on **Learn**, the endings course (the unit up next with its steps and its button, then all eight units; a unit opened there goes back to it), with **Practise** beside it for every kind of ending at your level.
- **A step is played, not asked.** Each step of an endings unit is watched and then played alone, from where it starts and for three moves of yours or more, with no arrow: the build judges every other move at each of them, so a move as good as the step's is no slip (the step's own is played in its place), a slower mate or one that lets their king out of the box is answered and taken back, and the second miss shows the arrow. One question after each step, one move with the arrow just gone, was sent back. Steps of one move were merged into the next.
- **Hints** in every ending, in the course and in Practise: which piece to move (with the step's rule), then the move. A step or an ending played with one is played, not counted, so a unit is passed only without them.
- **Bishop and knight from the middle.** The mate started with their king already walking into the wrong corner. It now starts in the middle, with two steps that drive the king to the edge and into a corner, and the defence is the longest the tables allow at almost every move.
- **Train teaches only what you don't know.** Learn, which played every branch along before asking for it, was slow and of no use for lines already known, and went. A session is from memory, and only a move never played right, or slipped on again and again, is shown first; its branch comes round again at the end with no help. A session left half-way is kept with the progress and waits as **Carry on** until it is finished or a week old: it used to vanish when a new game came in.
- **Ratings that move like ratings.** The opening rating is a performance rating now: every line played from memory is a game against the line's own rating (longer and rarer lines rated higher), with five draws against 1000 to start, so the first games move it a long way and it settles; a new player is rated after ten lines. Ten clean lines had taken the old one to 2000. Rating badges come every hundred points from 1,100 to 2,500.
- **The leaderboard.** The switch between the two boards took five clicks (a missing table made the page fetch and draw in a loop); the coaches' rows were blank; the Bot and Coach tags are gone, with one line saying rivals and coaches are there; half the rivals have names like chess.com's players; and a wide screen has a column for you beside the board.
- **A board that is the screen.** On a wide screen a page with a board no longer scrolls at all: the board's column stands whole and still, its last rank clear of the screen's foot, and only the panel beside it scrolls. A new suite checks every board page at fourteen sizes.
- **Knight arrows** are bent like the knight's move, the book's and the ones you draw.
- **Next.** The house player's own question after the rook mate could be a short step of its own; a Train session could end with a position from its spot.


## Phase 1.47: nobody locked out, bishop and knight as a method, the Endings header (done, December 12)

- **An account always gets a playbook.** A player who signed up and linked a chess.com account stayed locked out of every tab: the account had fewer than 200 games that weren't bullet, the page said to play more first, and there was no other way in. The bar is gone. Whatever the account has is read (the slower games first; bullet and daily only fill up a small set), a handful of games gives a thin picture and says so, and no games at all gives the library's playbook with the three main choices asked anyway. **Start without my games** is on the connect screen for when a site can't be reached; a fetch that fails is tried again before the page gives up; games that can't be read no longer end the visit; a locked tab's button leads to the step the player is on; and an account the old bar turned away is read by itself the next time it opens the site. The games can be connected later from **Your games**, and the playbook made in the meantime is kept.
- **Bishop and knight as a method.** Their king walked into the corner by itself, and the waiting moves and long king moves came with no reason. The unit is written again as named rules (king first and the knight beside it, the wall, to the post, check it out of the corner, the knight's W, if it runs, two squares in the corner), eight steps along one line of 31 moves in which their king plays a longest defence at every move, checked by the build against the exact table. Each move of yours carries its rule's name and its reason, each move of theirs a line on why it went there (*Its only square*; *the other way it would be mated five moves sooner*, also checked), the squares a move takes are ringed on the board and the squares their king can step to are tinted and counted. The other thing their king can do when the knight drops back is a step of its own. Alone, a slip names the rule the move should have followed.
- **The Endings tab's header.** The switch between Learn and Practise sat alone on a grey bar as wide as the page. The row now holds the switch, the course as eight pips with how many units are passed, and the ending rating with a link to the leaderboard, the same on both parts.
- **Next.** The reasons for their king's moves could come to the two bishops' mate the same way; a first playbook made without games could ask two more questions about style in place of the record it doesn't have.

## Phase 1.45: every course ends with games won, ratings and a leaderboard, arrows of your own (done, December 5)

- **No more checkpoints.** Play showed the checkpoints were the weakest part of every course: their positions were the steps' own again, often a move with nothing to find. Every opening unit is now its steps and then **Win the games**: a practice game won without a slip down each of its lines, the other side choosing among the lines not won yet. The drill and the three practice games that came before the checkpoint asked for the same lines twice and went with it. A deep dive's part is its idea, its lessons to play along and its games. Every endings unit is its steps and then **Win them alone**: the whole line from its start with no arrow, then two more of its kinds near the player's level, each won or held without a slip. A unit passed under the old checkpoint stays passed.
- **Endings about their method.** A Lucena was won by taking a rook left loose. The rook endings to win and to hold now start with nothing to take on either side, and Stockfish's line from a position to win takes nothing in its first eight moves; the pawn draws start with no capture. The tables' best move now promotes when the pawn reaches the seventh (it shuffled the king beside it).
- **Ratings.** An opening rating at the top of Train and an ending rating on the Endings tab, both from 1000. The opening rating is how much of the book would be played from memory today (lines weighted by how often a game goes down them, by how well each is known, fading past its review); the ending rating is a performance rating against the positions' own ratings. One snapshot a day gives the change since yesterday and the month's line, and badges come at 1,200 to 2,000 and for the top of a leaderboard.
- **A Social tab.** A leaderboard of both ratings: you, the other players of the website (a new table, `supabase/leaderboard.sql`, read while signed in, with a switch in Settings to stay off it), and 27 bots: the three coaches, chess legends with a twist and the game's own jokes, each marked as a bot, their ratings stepping a little every day and never under 100.
- **Train.** The two openings that need it most are marked **Train this** in Your openings, with the reason: lines your games go down that you don't know well, a score well under your others, or the places your games leave the book. Every card says about how long it takes, from the branches it holds at your own pace. The engine comes on the moment a branch is over.
- **Arrows of your own.** The right mouse button draws on any board, as on chess.com: a drag an arrow, a click a square, Shift green and Alt blue; the same again takes it off, a left click clears it.
- **A board that fits.** Beside the panel the board's column (the taken pieces over and under it, the steps, the engine's word) is sized to the screen, with the way back over the panel, so nothing is cut off at the foot and only the panel scrolls.
- **Points for everything played.** A skill unit's practice sets, the missed shots and the last games drilled earn points now, as lines, steps, lessons, practice games, endings and units already did.
- **Next.** The leaderboard's ratings are written by each player's browser, so it is a board among friends; a server that worked them out from the progress it already keeps would make it one to trust. A Train session could end with a question on a position from its spot.

## Phase 1.44: Train in place of Drill, Help, buttons that say what they do (done, December 5)

- **Drill is now Train, and works differently.** Drill was today's five, a pointer from the last games and a list of every line to pick by hand: the Sandbox without the other side's choices. Train is for learning the lines, a spot at a time. Its page has today's five, **For you** (up to three spots picked from where your slips come, the lines that are due, new lines from a lesson you have studied, the places your own move left the book in two games or more, and your last game) and **Your openings**, each with a bar of how well its lines are known. An opening opened is its tree: the board at a spot with your book's move and its reason, the other side's replies with how often each comes and how well you know what follows, and the moves that led there. **Learn** plays every branch from the spot with the arrow and the reason and then asks for it from memory; **From memory** asks with no arrows; a branch you slip on comes round again at the end, and the end says which held. Nothing new is stored: what you know is read from the line records. The address is `/train` (`/drill` and `#drill` still open it), and a spot of the tree has its own.
- **Help.** A **?** beside Settings and the account, and the **?** key: a search, short answers by subject (getting started, the board, learning your book, streaks and the shop, your games, the account) and the keys the boards answer to, laid out after the help pages of chess.com and lichess. On the narrowest phones it is the first row of Settings.
- **Buttons that say what they do.** The buttons under a board only lit up under the pointer; now each one with no words of its own shows a label with its key (and never on a touch screen). **Flip the board** is two arrows going round a small board, set apart from the steps, and **F** flips the board with the engine.
- **The bar at checkmate** stood at the middle. It fills with the winner's colour now, and the line under the board says *Checkmate: White wins*. The engine's number sits in a small pill in the colour of the side it favours.
- **The engine's line under the board was cut off** between a tablet and the sidebar (a 1024 by 768 window had the verdict below the bottom of the screen). The board takes the header's height off now, and the buttons and the whole line are on the screen at every size from 1000 by 660 to 1920 by 1080.
- **Next.** A session from a spot could end with a question on a position from it, as the endings' steps do; Help's answers could open the place they describe.

## Phase 1.43: openings taught a step at a time, lines that cross into each other (done, December 3)

- **Every opening unit is taught a step at a time**, as the endings are. A friend found the course not very instructive: a unit opened with a few idea boards and then a whole lesson to play along, one long line. Now each unit's lessons are cut into short named steps (*Aim at f7*, *Small pawn, then the big center*, *Let the e-pawn go and castle*), each with the rule that picks its moves and a reason for every move of yours, written for that step wherever the book's note didn't already say it. A step is watched with the arrow, then played from memory; a slip leads with Again, a clean run counts it and leads to the next step, which starts where it ended. The unit's page lists the steps, and its board shows each where it ends, with its rule. All 34 opening units have their steps, and the build checks every one against its lesson's main line: no move skipped, none out of order, no notation, and no note shown that names a square.
- **A line that turns into another is followed.** The Nimzowitsch Defense with the e-pawn after the knight is the Italian once both knights are out, and the app didn't know: a practice game stopped at the end of the Nimzowitsch line, and the engine's card at the end of it led with the Ruy Lopez bishop where the book plays the Italian one. Now a practice game carries on down the line it crossed into (the line counts as met), a line that ends where another lesson goes on says so with **Go on**, and the engine's card says what the book plays there, under **Your book**, whatever the engine ranks first (at the end of the Nimzowitsch line its three best can all be other moves).
- **Notes put right on the way:** a knight note that named squares and called the knight safe from a pin the next move made, a note that said a queen check won the knight back where the queen in fact takes the queen, and a "with tempo".
- **Next.** The steps could end with a question or two on a fresh position, as the endings' steps do; the deep dives' parts still open with idea boards and a lesson to play along.

## Phase 1.42: moves a player would find, a board that never jumps (done, December 2)

- **Your moves are the ones a player would find.** The lines played on past their written end took the engine's first choice whenever it was a capture, a check or a little ahead of the rest, and that was often a quiet move nobody plays or remembers where the obvious one wins as well. Against the French with the early queen, the book pushed the h-pawn at the queen instead of taking back a piece, then pushed the d-pawn where the e-pawn won the queen. Now Stockfish only says which moves are good enough (within four points of win chance of its best), and among them the book plays a mate, a capture that wins a piece or more, taking back, else the move club players pick most often (Maia at 1500 and 1900). Every line the build plays on was worked out again that way: 1,696 lines of the two books play something else past their written end.
- **The written moves too.** An audit put every written move of both books, about 5,200 positions, beside the move a player would find. The 133 changed by hand are listed with the reason in `content/natural_fixes.py` (74 White, 59 Black: a recapture a line skipped, a capture it walked past, a move almost no club player makes where a common one does as well), and the lines were cut there and played on; the side lines that a cut made the same came back through `fill.py` as replies to the new moves. What stays on purpose is listed with them: a system's own moves (the King's Indian's e-pawn push, the English's e-pawn), traps and mates, a plan the lessons teach by name (the knight that jumps at the Italian bishop), and a declined pawn offer that turns into a lesson the book already has. The engine check (`make check`) then put a deeper search on every move it doubted: five played-on moves gave up half a pawn or more against a capture or a break as easy to see, and were fixed by hand; the rest are the common move within half a pawn of a move almost nobody plays, and stay.
- **The board never jumps.** Stepping through a finished line moved the board a few pixels up or down at every step on a desktop: the engine's card beside it grew and shrank, and the page under it got shorter. The board's grid now never gets shorter while the same game is on it, and whatever still moves the board is scrolled back before the screen is drawn. A new test reads the board's place every 40 ms through finished lines and games, a lesson and the engine's board, at three desktop sizes and two phones, and fails on any move at all.
- **The engine keeps up with the steps.** The card keeps its shape while a search starts (it was a "Thinking" card a third of its height), the positions either side of the one on the board are read ahead, and a position read before shows its answer at once.
- **A phone's board from edge to edge**, as in chess.com's app.
- **A move from a step back.** A finished line stepped back took a tap or a click from its last position, not the one on the board, so a piece that had moved on since would not pick up to try something with the engine. The board reads the position it shows now, and the engine test makes such a move with the mouse and with a finger, in a line and in a practice game.
- **Two threats at once.** The words on a move name a double attack when the move makes one threat and uncovers another and no answer meets both, and of two threats the one on the bigger piece comes first: the push in the French line uncovers the bishop on the queen before it hits the knight.
- **Next.** The drafts (`pipeline/drafts/`) still take the engine's move where the setup's order says nothing; a new pack goes through the audit before it ships, and the drafting walk could pick the way the build does.

## Phase 1.41: the Overview, every number named and the game itself in numbers (done, December 2)

- **The numbers say what they are.** The colours' 56% and 48% were scores printed beside counts with no name, so they read as shares that didn't add up; and the middle at move 12 left out the games over before it. Every table now splits all the games one way, its rows adding up to them and its shares to 100%, with the columns named once over each part (games and share, won · drawn · lost, score) and in words on a phone. The score tile says what a score is (a win counts 1, a draw ½), and the openings list has its columns named too.
- **Seven parts under the coach's read**, each a card with one sentence on what stands out, folded on a phone: **Results** (colour, time control, the opponent's rating in five bands, length, how games were won and lost, the best win), **Your style** (the middle, castling, both kings, when you castled, the queens, trades by move 20, gambits, pawn storms, the bishop pair), **The phases** (where games end, the endgame they come to), **The clock** (where your time goes by phase against your opponents', short of time, the clocks after move 25, your book's pace, long thinks), **Material** (a piece up or down, who drops material first, drops per ten games by phase), **When you play** (time of day, day of the week, game of the session, after a loss, streaks) and **Your moves** (by piece, checks and captures, checkmates by piece, chess.com's accuracy where it was given).
- **Read from the moves and the clock.** `app/insight.js` replays each game once with a light board of its own (checked against chess.js on every house game) and reads the [%clk] chess.com and Lichess keep on every move: plain counting, no engine. Each month keeps about 1 KB more, and a month kept in the older shape is read again once.
- **The coach reads them too.** The biggest leak outside the openings takes the second card: short of time (Drill your book), a kind of endgame (its unit), a piece up and not won (Practise endings), two losses in a row, a time of day.
- **Next.** Accuracy by phase needs the engine on every game; it could run over the last few games while the part is on screen, as the reviews do.

## Phase 1.40: every game in numbers, and an open line against the French (done, December 2)

- **Your games is a dashboard.** Four parts in place of five: Overview, Openings, Games and the monthly recap. Last 3 games, Missed shots and Game reviews showed the same games under three switches; they are one part now, the last three on top and the other two a fold each.
- **The whole history, read once.** On the website the account's every month is read from chess.com or Lichess, newest first, and kept as a small summary with the progress. The Overview counts all of it: the games with a won, drawn and lost bar, the score, the rating month by month, the games a month, each colour, and how the games go (the middle open or shut, where the kings castle, the queens, the length, the opponent, how the losses come). All time, 12 months or 3.
- **The coach's read.** At most three cards on top of the Overview. An opening well under the rest: **Drill these lines**. An opening far under the rest where the library has another line: **Try the other line**, which opens the switch in Advanced settings with the line picked. A player who scores better in open games than closed ones is offered the open line where there is one. A line just switched to is judged on the games played since.
- **A row an opening.** Its board, the games, the bar, the score, the lines known; the lines to work on with a Drill button each; where the book is left. An opening's own page shows the same record, and every lesson met in a game carries its own.
- **The Exchange against the French.** A second variation for White beside the push past: trade on move three, the c-pawn two squares at the pawn that takes back, then both knights, the bishop and castle. Nine lessons and 66 lines, a course unit, a checkpoint and a deep dive. The French shared its unit with the Scandinavian and the Pirc, so a unit can now give one opening up and keep the rest.
- **A checkpoint takes the move of the line you play.** It took any move the library has for the position, so with two variations of one step either move was marked right.
- **Next.** The Sicilian's e-pawn line still leads into the push past by another order of moves; with the Exchange in play it could trade there too. A system of several openings that was switched away from (the Slav for the King's Indian) has no row of its own any more: the games against the d-pawn could be shown as one. The dashboard could draw the score month by month beside the rating.

## Phase 1.39: a phone that keeps the board still (done, December 1)

- **A board in play has the screen to itself.** On a phone a game, a line, an ending, a checkpoint, a lesson and the board with the engine have no header and no bar of tabs: the way back is at the top, the board under it, and what is said about a move fits under the board. The tabs are one tap back.
- **The page never moves by itself.** A wrong move used to push the page down to its explanation, and the end of a game to its buttons. Now nothing does. The verdict and what to do now are under the board; **Why**, beside the verdict, says the reasons are further down and goes there when tapped; a pill at the bottom of the screen does the same on a screen too short for the verdict.
- **The end of a game, under the board.** The row under the board is the two step arrows, the result and **Next game** (or Next line, Next ending): the next game is one tap away with the board in view, and the report is under it.
- **A mistake can be seen again.** Every wrong move's card is kept with the game. Once it is over, stepping back to that move (the arrows, the arrow keys, a tap on the slip in the report) shows the move played in red, the book's in green and the coach's word again, on any screen. An ending and a review drill keep their one line the same way.
- **Flip the board.** The set-up board is turned with one button under the board, two arrows going round and the words. It was a White | Black switch on the panel, which did not say what it did. The set-up board has **Back to the menu** over its panel like a game.
- **The Sandbox's menu on a phone is three rows.** Openings, The other side plays, Start from, each with what is picked beside its name; a tap lays one open. The two rows of openings to swipe sideways are gone, and so is every other row that swiped: nothing on a phone scrolls sideways.
- **A held piece, a little smaller and lower.** It grows by a little more than half and rides just above the finger.
- **Less on a phone.** No coach's picture when the coach has nothing to say (it covered the button under it), no bar beside a board, no tags over a lesson's name, no settings for the next game in the middle of this one; a line drill's panel, Play along and a lesson each lead with the word on the move.
- **Next.** The lesson page on a phone is shorter but still long under the board: the list of lines could fold away until it is asked for. The step arrows could take a swipe across the board as well.

## Phase 1.38: a way out you can see, eight endings taught a step at a time, a piece under a finger (done, December 1)

- **The way out of a game.** A Sandbox game has a bar over its panel, as wide as the panel: **Leave the game**, and **Back to the menu** once it is over. It was a row at the bottom of the settings, behind a button. The browser's Back leaves a game for the menu too.
- **The board with the engine goes back the same way.** **Back to your game** (or the lesson, the drill, the unit: wherever it was opened from) is that same bar over the panel, not a small button in the top left corner. Every other way back in the app has the same look now: an arrow on its tile, then the name of the place.
- **No line over the board.** A faint line ran along the top of every big board, under the pieces taken. It was the header's own bottom border: the header's rules were written for a class the row of taken pieces also carries.
- **Level and streak, as rows.** At the foot of the sidebar the level and the streak were two small boxes in three typefaces. They are rows in the tabs' own look now, like Settings under them: a picture on its tile, a name, the number at the right. In the header's chips both numbers are in one face.
- **The endings course is eight units, every one a step at a time.** King and pawn (winning it, and holding it from the other side), the Lucena bridge and the Philidor defence are taught the way the mates are: one line cut into steps, a rule for each, a reason for every move, the step's own questions straight after. Ten units that were pictures and a quiz are out of the course (checks, forks and skewers among them); their endings are all still in the Endings tab, and points earned in them stand. The course is the same for every playbook: the queen and rook mates were the hand-built one's alone.
- **A piece under a finger.** On a touch screen a held piece grows, rides above the finger, and a soft disc marks the square it will land on, as chess.com does it. One piece of code carries a piece on the three boards that take moves.
- **Next.** The named mates could come back to the course as a unit that teaches one pattern at a time (watch it, then find it twice). (The lesson page on a phone: Phase 1.39.)

## Phase 1.37: the Sandbox as a game of its own, a way back that stays, one look for the small things (done, December 1)

- **The Sandbox has a menu, a game and a result.** With nothing on the board the tab is its menu: the score (clean games in a row, the best run, the lines met), the openings, three ways for the other side to play with a picture and a line each, where games start, and one large **Play**. A game is the board between its two players (who they are, what each has taken) with its panel beside it, and says which colour you got as it starts; the settings wait behind one button. The end is a headline with its picture, the run of clean games beside it and **Next game** straight under it. The run and its best follow the player to every device.
- **Under the board, one row.** A finished game's steps are on the left and the engine's verdict on the right. **Set up a position** moved into the menu: it floated alone under the board, a long way from the button that starts a game.
- **The way back stays on the screen.** The bar with **← Home** and its like sticks to the top of the page while the page scrolls, and its button is full-sized. It was a small button at the top left that scrolled away.
- **The browser's Back goes up.** On the website Back (a phone's swipe or button, a mouse's side button) does what the page's own button does: a lesson to its unit, the unit to Home, an open sheet closed, another tab's first page to Home. It used to leave the site from anywhere.
- **A page lands where you expect.** A new place opens at its top at once; the way back returns to where the page was left; a game that starts or ends keeps the board on the screen and brings the next button into view.
- **Everything answers a tap.** Press states on every button, chip, tile and row, a quick fade as a place opens, and hover styles only where a pointer hovers (on a phone they used to stick to the last thing tapped).
- **One look for the small things.** Four corner sizes in place of nine, two typefaces in place of three, one height and weight for buttons and chips, a picture on a tile wherever a box leads with one. The streak was the worst of it and is the model now: the header's chip, the Today card and the profile share one flame (an outline when it is out), one number and one week row, and the profile's streak and level boxes are built alike.

## Phase 1.36: a calmer mark, a sidebar, and mates taught a step at a time (done, November 30)

- **The mark, calmer.** The gold stars and the sheen are gone. The tile is a chessboard now, four squares by four in two shades of its green, with the bishop between its two pawns: two colours, and nothing on it that is not chess. The browser tab's icon is the same drawing as every other size (it was the bishop alone), and the icons' addresses carry the drawing's version so a browser that kept the old one fetches the new.
- **A wide screen is filled.** From 1180 points the header is a sidebar down the left: the mark and the name, the six tabs each with its picture, and the level, the streak, Settings and the account at its foot. The page takes the rest: a board as tall as the screen allows with its panel beside it, and Home in two columns, the openings down the left and the endings down the right, so it is half as long. Before, a wide screen showed a column in its middle with empty bands either side.
- **Pictures beside names.** Every tab has its picture from 900 points up, a unit's steps carry one each (a lamp for the idea, a play button, a target, a board, a flag), and so do the parts behind a switch in Your games, an opening's page and the Shop.
- **A mate, a step at a time.** The queen mate, the rook mate, two bishops and bishop and knight were one line to play along and then mates to win alone; the line's moves read like an engine's, with a label for a reason. Each is now the method, a step at a time: the step's rule, its moves to play along with a reason written for every one, then a position or two where the player finds the step's move, a wrong move answered and tried again. After the steps comes the whole mate with every move under the name of its step, and only then the mates to win alone.
- **The cage.** The squares their king can still reach are tinted on the board and counted beside it, in the steps, their questions and Show me how, and for the asking in a game of your own.
- **Checked by exact tables.** Every move of those lines keeps the mate, leaves no stalemate and no piece to be taken. For two pieces against a king the tables are new (`pipeline/endtables4.mjs`: two bishops, bishop and knight, two rooks); the build keeps what it works out with them in its cache.
- **Next for the endings.** King and pawn, the opposition and the rook endings still have the older form (pictures, one line, endings to win, a checkpoint). They are the next to be cut into steps with their own questions.

## Phase 1.35: Home, mychessprep.com, a mark with some life in it (done, November 30)

- **Home.** The Course tab is **Home**, first from the left, with a house for its picture, at `mychessprep.com/home`. The mark in the corner goes there. `/course` and old `#course` links still open it.
- **mychessprep.com.** The name carries its `.com`: the wordmark, the tab's title, the footer, the picture a shared link shows. The label under a home-screen icon stays the short form, which fits there.
- **A new mark.** A bishop between two pawns on a green tile: lighter at the top, a lip like the side of a button, a long hard shadow, gold sparks. One drawing for the header, the tab, the home-screen icons and the shared-link picture; the tab's smallest sizes take the bishop alone. Under the pointer the bishop leans and the sparks turn.
- **A phone's header.** The name shows beside the mark wherever it fits. The account's picture sits in the middle of a round target (it sat to the left of a wider one), and on a signed-in phone it stands in for the gear: Settings is a button in the sheet it opens.
- **A unit on a phone has one way on.** No arrows to the units either side, and only the step that is next is laid open; the others are a name and a count until tapped. Home's hero is the next unit's board, name and button.

## Phase 1.34: addresses without a #, a board that plays on, a phone gone over screen by screen (done, November 30)

- **A place is a path.** On the website the address bar reads `mychessprep.com/drill`, `/unit/<id>`, `/black/line/<id>`: no `#`, a reload stays where it was, and an old `#` link still opens its place and is rewritten. The claude.ai copy and any other host keep the `#`. Cloudflare and the service worker both answer a path with the page, so a deep link opens with no connection too.
- **The end of a line plays on.** A piece moved on a finished drill opens the explore board with the move made, as the page had always said. A line that ended on the player's own move had left the board deaf to the pointer; the test that covered it called the move directly and never touched the board. It now clicks, and taps on a phone.
- **A phone, screen by screen.** The line at the end of the page is small, in the middle and at the bottom of the screen even on a short page (it sat in the middle of one, under 140 points of space). The buttons that lead on run the width of their card. A game under way is the board and then its panel. The Drill page with nothing on the board has no empty board. An opening's page has the other openings as one row to swipe, so its board is on the first screen. A lesson with many lines shows eight and folds the rest. Six buttons under a board are one row, the profile's week runs the width of the sheet, and on the narrowest phones "days in a row" no longer breaks over three lines.
- **The wordmark is one colour**, and it plays: under the pointer a letter hops, its neighbours a little, and the bishop on the mark leans. The mark is a new bishop, drawn once (`app/mark.py`) for the header, every icon and the shared-link picture.

## Phase 1.31: a phone's own navigation, streaks that survive, an app that installs (done, November 29)

- **The tabs on a phone are a bar along the bottom**: a picture and a name each, under the thumb, the header left with the level, the streak, settings and the account. Three layouts were built and measured on the real page (the bar, a menu in the header, a floating dock of pictures); the bar keeps every tab one tap away with its name and still moves the board up the screen. Above 640 points nothing changes.
- **A finished drill steps back and forward**: four buttons under the board and the arrow keys, on a line, a missed shot, a review drill and an ending, from move one to the end, with the engine reading the position on the board and the explore board opening from wherever it stands.
- **A streak goes on hold, not out**: up to three missed days are bridged by the next day played. While it is on hold the flame is grey with its number standing, the Today card says Recover your streak and how many days are left, and the coach says so once on each of those days, with a button that starts today's five. Nothing new is stored: the rule reads the days played, so two devices always agree. The reminder email now goes out on the last night of a hold as well as the night before one.
- **The website installs as an app**: a manifest, icons drawn from the header's mark, and a service worker that keeps the page, the engine and the fonts, so it opens full screen from a phone's home screen and works with no connection. Settings has Install as an app (the browser's prompt, or the two steps on an iPhone).
- **Ready for a domain of its own**: every address on the site is relative and account emails link back to wherever the page is open, so the `docs` folder can be served from any host; `wrangler.jsonc` and `docs/_headers` are there for Cloudflare. What is left is outside the repository: the domain itself, and the address in Supabase's settings (README, "A domain of its own").

## Phase 1.30: endings as a manual, at your level (done, November 23)

- **Every back button works**: a unit's ← Course had stopped answering in the endings course (a local name hid the one it calls). The suite now walks every way back.
- **At your level**: every position has a rating on the lichess puzzle scale, and the player's level is their rating moved onto it (1510 for the hand-built playbook). Everything deals only the kinds with positions near it, a unit's endings to win are picked near it, and a checkpoint question holds a position from each band and asks the nearest. Easier and Harder move it, and the setting follows the account.
- **Positions from real games**: 287 endings and mates from the lichess puzzle database (CC0), picked for being well liked and much played in six bands of ratings and kept only when Stockfish agrees: the right king move and the right pawn move in pawn endings, rook, minor piece and queen endings, and eight of the named mates with the dovetail mate added. One is solved by playing its solution through, against the real game's replies, and then says what it was about.
- **A manual**: every kind's idea is the plan, each step on its own board, and what to watch for (the queen mate in seven pictures, king and pawn in five). The pawn races from the house player's games were read again with the engine: the king had to come back for its pawns, not go after theirs.
- **Show me how** plays a position's line to par, the arrow on each move with why it is played (shrink the box, take the opposition, onto a key square), Play it for each move, and Try it yourself after. The queen and rook mates now play the quickest mate with the method breaking the ties, so following the line is par.
- **The basics for everyone with a playbook**: the tab and the eleven units of the basics, at their own level.

## Phase 1.29: every basic ending, and the named mates (done, November 23)

- **The Endings tab holds the basics**: 48 kinds in eight groups (the mates, seventeen named mating patterns, pawn endings with the opposition, the edge pawn, triangulation and the Réti, passed pawns, rook endings with the Vančura and the short side, minor pieces, queen endings, and the house player's own). Each has its idea, a picture or two with one line, shown before a game; the kinds fold by group.
- **Named mates are found, not stumbled into**: a move counts only while the mate is still there in time.
- **The basics in the course**: eleven units after the seven from the games, built from the same kinds.
- **The material beside the board** is one tight list, the queen first, with the lead right beside it; **Set up a position** sits centred under the Sandbox's board, with no box around it.

## Phase 1.28: endings (first version built, November 23)

The house player's games were scanned for endings (Stockfish on every position of every ending): 51 stood won and 10 of those were not won. That scan is what the endings are built around.

- **An Endings tab**, a sandbox for endings: fifteen kinds in five groups, the house player's own nine among them, each won (or held) against the engine with every move judged before the other side answers. A move that throws it away is taken back with the answer that punishes it; stars for a clean win.
- **Exact tables** for king and queen, king and rook, and king and pawn against a lone king, worked out backwards from the end and checked against python-chess on every position.
- **An endings course** behind an Openings | Endings switch on the Course tab: seven units in the order the games need them, each with pictures, a line to play along, endings to win and a checkpoint.
- **Next:** the same for every player. The scan runs in the page on their own games (the way the opening analysis does), and the units and their order come from what it finds, with the house player's units as the library they are picked from.

## Phase 1.27: the engine at the end of a drill (done, November 22)

- **A finished drill keeps its board**, like a finished practice game: when a line (Play along too), a missed shot or a review drill ends, the engine comes on by itself, with the verdict under the board, the arrows on it and its card in the panel. A move for either side, or a tap on one of the engine's moves, plays on from there on the explore board. The Play on with the engine buttons are gone.
- **The site as it stands is kept** at /v1/ and as the `v1` branch, with its own saved progress, so the playbook can grow from here while that copy stays as it was.

## Phase 1.26: less to read, and better sound and movement (done, November 21)

A friend's first try of it found too much reading and too much in the way before the first move. Every screen was gone over with one question for each line of text: does something on the same screen already say it, and would anyone miss it?

- **The tour is three steps**: pick your coach, play the green arrow's move, and the button that always leads on. No shop, no Fast forward, and Next is held for a moment only. The rest is explained where it is met: the first time a place is opened, the coach says what it is for in a line or two, once.
- **Drills.** A slip gets one thing, the answer that punishes it; a second miss, the arrow and why. The coach's note after the line is one line (the move that caught you and the line's move there) instead of four bullets. While a line is on the board the page is the board and its panel: the Today card and the line picker wait (the panel's own button says which of today's five is next).
- **Everywhere else.** Units lose their explanations of each step (a step is its name, its count and its button), lessons show the first line of a note with the rest behind More and the five likeliest answers with the rest folded, plans two lines, the opening pages their title and their lessons, the Sandbox and the explore board their instructions, Settings the line under each setting, the shop its earnings table, the onboarding its sub-lines, and the coach its daily repeats of what the page already shows. The library shows the coach's pick once.
- **Sound.** Every sound is synthesised again, sample by sample, and levelled to the same loudness in every theme. Soft is the default.
- **Movement.** Natural lifts the piece with a shadow, Arcade leaves after-images and lands with a ring and sparks, Dynamic arcs, tilts and lands with a squash, and a Dynamic capture shakes the board. A piece that scales or turns now does it around its own foot (it used to fly off the board).

## Phase 1.25: the last openings on the cards, and a polish pass (done, November 21)

Nothing on a choice card says "being written" any more, and the app was gone over screen by screen on a phone and a desktop.

- **The French** for Black (13 lessons, 107 lines): the Advance with three pieces on the base of the chain, the Exchange, the Steinitz, the Burn and the Tarrasch, and the second moves that hold the d-pawn back.
- **The Queen's Gambit Declined** for Black (two chapters, 13 lessons, 124 lines): the Lasker Defense against the pin, the Exchange, the Catalan and the quiet lines; and against the London, the Colle and the Jobava, where your own c-pawn goes two squares.
- **The Ruy Lopez** for White (10 lessons, 89 lines), a third answer to "where does the bishop go on move three" beside the two Italians: the Closed, the pawns that chase the bishop, the Berlin, the Steinitz, the Classical, the Bird, the Cozio and the Schliemann. The Nimzowitsch line that reaches that position by another order now ends a move earlier, where the three part.
- **Drafted and checked like the packs before them**: each has a course unit, a deep dive, cards at a glance and written plans for its main lessons, and no line loses ground to the engine at depth 14. A setup's order now only brings a piece out from home, so a drafted line never moves a developed piece twice for nothing.
- **A choice card holds up to six systems** (five against the e-pawn): from five on they stand in a grid.
- **The shop.** Every piece on the shelf has a rarity: mostly common, a rare one now and then, an epic one on one day of each week, never a legendary one. The crate is a banner under the shelf with a page of its own, and a bought crate floats and glows until it is tapped.
- **A line that changes keeps its record.** Nothing on the page says a line changed, and nothing comes due because of it.
- **The tour.** On a phone the card is a sheet at the bottom of the screen and never covers what it points at. A first run has no Fast forward, and Next waits behind a bar that fills while the step is read.
- **The coaches and the hats** were redrawn with light and shade.
- **The sweep.** Every screen at 390 and 1280 pixels in both themes, with checks for sideways scrolling, clipped labels, overlapping and undersized buttons, and 2,800 random taps with no script error. Fixed on the way: the shop's shelf below the fold on a phone, small things to tap, long choices in Advanced settings.
- **The cost.** The page is 11.4 MB (was 10).
- **Next** is outside the code: more friends on it, a real address, and the app stores. In the library, the one large opening not written is the Queen's Gambit for White (the London and the English are the d-pawn and flank repertoires for now).

## Phase 1.24: two variations of four openings (done, November 20)

The choice the last phase ended on: which Sicilian, which line against the Caro-Kann, the center attack or the slow Italian.

- **Second steps.** A slot can sit within a pack of another slot (`within` in `PACKS`): it exists only while that pack is in play. One rule for the builds and checks (`pipeline/packs.py`), the page (`slotOn`) and the game analysis (`inPlay`). On the choice cards a second step comes right after the card that opens it; in Advanced settings it is a row of its own while its system is in play.
- **The Dragon** for Black, beside the Kan: 13 lessons, 132 lines. One setup against everything, the Yugoslav Attack given by hand.
- **Inside White's e-pawn repertoire**, each beside the house line: the **Open Sicilian** (14 lessons, 86 lines: the English Attack setup against every Sicilian), the **Advance** against the Caro-Kann (6 lessons, 25 lines) and the **slow Italian** (7 lessons, 69 lines, in place of the Italian's two units). A card asks about one of these only when the player's own games go the other way; otherwise the first line stands and Advanced settings can change it.
- **Drafted like the Scandinavian** (`pipeline/drafts/`): the other side by the Maia odds, yours from the setup's order where Stockfish accepts it. Each has a course unit, a deep dive, cards at a glance and plans, and no line loses ground to the engine at depth 14.
- **One line shortened.** The Nimzowitsch line that runs into the Italian is held with both Italians, so it ends where they part.
- **The cost.** The page is 10 MB (was 8.7).
- **Next** (done in Phase 1.25): the French and the Queen's Gambit Declined for Black, and the Ruy Lopez for White as a third variation of the e-pawn's second step. Still open: second variations where players ask for them (the Najdorf, the Exchange against the Caro-Kann).

## Phase 1.23: notes from play, one commit each (done, November 20)

- **No line twice in a row in the Sandbox.** Whatever the odds are set to, the opponent steers the next game away from the line the last one ended on (`SB_PREVL`, `sbEndsElse`); a position with one line left plays it again.
- **Buying is a moment, and crates.** A piece bought today stays on the shelf, greyed to *Owned*, after confetti, a chime and a hop from the coach. Crates hold thirteen pieces the shelf never sells (eight colours, five auras behind the coach) in four rarities; legendary pieces come only from there. A crate opens on a reel that slows under a marker and then shows the piece.
- **The flame changes colour** at 5, 10, 20, 30, 50 and 100 days.
- **Material beside the board.** The pieces each side has taken and the lead in points, above and below every big board.
- **A finished Sandbox game keeps its board.** The engine is on it at once, with the verdict under the board and buttons to step back through the game; a move for either side opens the explore board. The Play on with the engine button is gone from there.
- **Advanced settings.** The systems, and Reset account: both ask for the username. A reset wins over every other device's copy (`reset` in the record) and lands on the welcome screen with Use the same account again or Link another.
- **Piece animations and sounds** in Settings: six kinds of slide with a preview board, three sound themes made in the browser. Defaults for everyone, nothing asked at the start.

## Phase 1.22: lines that don't stop when the pieces are out (done, November 20)

Notes from play: in the Four Knights and the Vienna the lines ended once the knights and bishops were out, and what comes after is exactly what isn't obvious. The same was true across both books: half the Vienna lines were five moves long.

- **Every line played on** (`pipeline/deepen.py`, a step of both builds). The other side makes the reply club players pick most; your side plays the move the book already has for that position, else a natural move Stockfish accepts. A line runs to at least move nine and on through anything forced, to move thirteen at most, and never comes back to a position it has had. 1,550 of the 1,721 lines in the library grew. The median line went from 12 plies to 20, and the lines that ended by move six went from 871 to 51 (stems and lines that show a mistake). A stem (the lesson on the first three moves) stays as written.
- **Replies without a line** (`pipeline/fill.py`). 166 new side lines: every reply picked one time in ten that comes up in three games in a thousand, with a finer net for the Italian and for the Four Knights and Vienna, and 28 named gambits and attacks that are rare by the odds (the Fritz, the Ulvestad, the Kloss and the Colman in the Two Knights, the Portuguese, the Philidor Gambit, the Dubov Italian, the Blackmar-Diemer's side lines, the Halasz, the Fyfe, the Williams and others). The Two Knights was then worked through by hand, turn by turn: 35 more lines, one for every reply with real odds in the Fried Liver, the knight to the rim, the Traxler, the Fritz and the Ulvestad.
- **Plans follow the lines.** A main line that was played on gets a plan from its new last position, and the hand-written plan shows in the lesson at the move it was written for. A divider in the list of moves, *How it usually goes on*, marks where the added moves begin. A quiet position gets the engine's next moves for both sides, so no line ends without a plan.
- **The cost.** Every changed line shows as Changed and is due again, and the page is 8 MB (1.2 MB over the wire) where it was 4.5. It opens in 0.4 s on a laptop.
- **Hand fixes and circles.** A check that takes nothing gives way to a capture that is as good, and a line never comes back to a position it has had: two lines had been checking back and forth to the last move. A move fixed by hand (`content/deepen_fixes.py`) holds for the position, and the build works the line out again by itself. `make check` now reads the lines as built and measures a flagged move against the engine's own move at the same depth; one finding is left, and it is a choice.
- **Next: a choice of variation inside an opening.** Which Sicilian, which line against the Caro-Kann, the center attack or the slow Italian. Each variation is a pack of its own, drafted like the Scandinavian (`pipeline/draft.py`: a setup's order, the moves fixed by hand, lessons, notes, a course unit), and the choice needs a second step: the family first (Sicilian), then the variation, on the would-you-rather card and in Settings. First batch proposed: the Dragon beside the Kan for Black, the Open Sicilian beside the small c-pawn for White, the slow Italian beside the center attack, the Advance beside the bishop chase against the Caro-Kann.

## Phase 1.21: a lesson board you can move on, and no more waiting on games (done, November 20)

- **Move any piece in a lesson.** The line's own move steps on. A move the book answers opens that line. Anything else opens the explore board with the move made and the engine on.
- **The order of your moves, on the board.** Each piece carries the number of the move that put it there, on from the start and kept with the settings; a purple number is played at another turn than in the main line. The strip of small diagrams from Phase 1.19 is gone: it was more to decode than the board.
- **The lag.** Reading a month of games replayed every game through the chess library's own move reader on the page's main thread: on a slow phone, 23 seconds for the last three games and two minutes for the first monthly recap, with the page frozen. A reader written for the job is nine times quicker, only the newest three games are replayed for the reviews, and the recap yields every four games. The same month now takes a quarter of a second and about nine seconds in the background.
- **Said once.** The engine's verdict and depth are under the board, so the card beside it lists the moves only. The explore board's way back is a centred button. The coach's bubble closes with a bigger cross on a phone.
- **The welcome page** shows a lesson's board with its opening's name in place of the tilted board, the speech bubble and the four locked cards.

## Phase 1.20: one book, a daily shop, marks on the board (done, November 20)

Notes from play, the same day: the shop said everything twice, the marks were only in lessons, and switching between White and Black by hand was a chore in the Sandbox.

- **No White/Black switch.** The header is the brand, the tabs and the player's corner. The Sandbox plays both books: with Everything picked, games come with White and with Black in turn, a tap on a colour keeps that one, and openings from both books can be picked together. Drill lists both books an opening at a time, Your games shows White's and then Black's in every part, and whatever is opened loads its own book with the board turned to it. A drill or a practice game under way keeps its colour across tabs.
- **An opening's lines are its lessons' lines.** The Sandbox used to take an opening's lines from what its first moves reach, which left out the odd move orders filed under it: 45 of the 71 lines under Philidor & Petrov could come up, and 16 of the 39 under rare first moves. Found while counting the lines of both books together.
- **The daily shop.** The whole shop is one shelf of six pieces that changes at midnight (two hats, two colours, glasses, something for the neck, picked by the date from everything not owned), with the locker beside it. The header is the switch and a timer. Gone: the heading, the day names, the card for tomorrow, the sub-lines and the items that were always for sale.
- **Marks with the usual signs, on the board.** !, ?!, ? and ?? in blue, amber, orange and red (the family other sites use, not their values). In a line drill and a Sandbox game they come up as the moves are played, with the word beside the badge for a moment, and the key move keeps its ! on the piece through the reply. Phase 1.19 held them back until the game was over; in play that only hid the part that helps.
- **Variation names.** The name of the position is the panel's heading in a drill and sits above the move card in a lesson: the variation large, the names that lead to it as a trail above, a flash when a move starts a named line, and that move tagged with the name in every list of moves.
- **Plainer words.** Headlines made of two fragments joined by a comma are gone from the app and the content (unit ideas, opening pages, lesson and game titles, badges), and so are lines that repeat a heading, a timer or a number beside them. It is a house rule now.

## Phase 1.19: key moves, move order, the coach on a game that left the book (done, November 20)

Notes from play: the openings weren't sticking as fast as hoped, least of all a setup whose moves come in another order from line to line.

- **Marks on the moves.** In every lesson the other side's inaccuracies, mistakes and blunders carry a mark, and so does your key move: the answer that makes one cost. Judged from the stored engine numbers as a share of the point, a move into a forced mate, and what the notes already call a mistake. Their own shapes and colours. Nothing is marked while a line is being played; the Sandbox marks its list when the game is over. The old "Key move" chip, which sat on half the moves, is gone.
- **Your moves, in order.** A strip under a lesson's board: each of your moves as a small picture, the main line above a line that plays them in another order with the move that changed places ringed in both, and a switch that puts each move's number on its piece. A drill names a move of the line played before its turn as that (right move, wrong moment), and the coach's note says the order slipped, not the move.
- **A game that left the book.** When your own move left it, the coach says which move and what your book plays, with the drill on the bubble; the Drill page leads with that line and the coach brings it up once a day until it has been drilled clean, which is now kept with the game.
- **The Sandbox.** The fold-out of the other side's moves has an arrow and keeps its state; the start position moved under the board; the count of lines met is every line a game can end on with the openings picked, counted from the book on the page (274 for the house White book until the odd lines made it 343; 524 for Black), and from a set position it counts the lines through it.
- **Moves land at once.** Your own move in every drill, game and checkpoint and on the explore board, and every move on the set-up board. Only the reply slides.
- **Counts that keep up.** `pipeline/lint_counts.py` works out every number the README quotes from the built books and the build fails on a stale one. It found the At a glance table two releases behind (278 lines for 343, 79 lessons for 82, a count of positions from the first release).
- **The wardrobe, refitted.** Hats sit on their rim with a shadow and the picture makes room for them; scarves, leis, chains and ties are drawn along each coach's neck, and on the knight they are cut to its outline so they read as worn. Shop cards show the piece by itself.

## Phase 1.18: three more systems and the odd lines (done, November 19)

- **The Scandinavian** for Black (slot `blackE4`, pack `scandi`; `content/black/bscandi.py`): 10 lessons, 120 lines, unit `b-scandi` with a deep dive.
- **The King's Indian** for Black (slot `blackD4`, pack `kid`; `content/black/bkid.py`): two chapters (`kid` against the c-pawn, `kidx` against the London, the Torre, the Colle, the Jobava and the Trompowsky), 12 lessons, 136 lines, units `b-kid` and `b-kidx`. The d-pawn slot now has a real choice, so its would-you-rather card shows.
- **The English** for White (slot `white`, pack `flank`; `content/white/english.py`): three chapters (`english` against the e-pawn, `engsym` against the c-pawn, the knight and the fianchetto, `engrare` against the d-pawn and rare moves), 15 lessons, 191 lines, units `w-english`, `w-engsym` and `w-engrare`.
- **Odd lines** in the house books (`content/black/bodd.py`, `content/white/odd.py`): 111 lines for the named oddities, from the Bongcloud and the Halloween Gambit to the Borg and the Lemming, each in the chapter where it belongs.
- **`pipeline/draft.py`** drafts a pack: the other side's moves by the Maia odds, yours from the setup's order wherever Stockfish accepts it. It writes the lessons, the titles (real names first) and the named lines; the notes for the moves that matter are still written by hand. The script for each pack is in `pipeline/drafts/` and reproduces its module exactly. All three packs and the odd lines pass the depth-14 checks with nothing to look at.
- A choice card offers up to four systems. Every new line has a plan at its end (five were written by hand).
- **Open:** the chapter for White's other first moves is shared by every Black pack, so a King's Indian player answers the English and the flank openings with the e-pawn and the d-pawn like everyone else. A fianchetto answer there needs that chapter split into packs.

## Phase 1.17: a set-up board with arrows, no stale counts (done, November 19)

- **The Sandbox's set-up board.** Arrows under the board and on the keyboard step back and forward through the moves made, a tap on a move in the list jumps to it, the heading says how many lines go on from the position, the other side's moves show how often they are played, and the opening's name follows along. The rest of the Sandbox's settings are out of the way while a position is set up.
- **Your games** opens straight on its parts: the header with a count of games is gone, and no text quotes a total any more.
- **Wording.** The last "your study" and "this guide" notes in the Italian now say "your book" or say nothing; the Italian page's two panels about changes to the study are gone; a Sandbox report no longer repeats its slip count, and a plan read off the board says "soon" where "then" had nothing before it.

## Phase 1.16: a plan at the end of every line, real names, a tour that keeps up (done, November 19)

- **A plan at the end of every line.** The main lines kept their written plans; the other 811 lines got one (767 read off the board, 42 shared with a main line, two written). A side line that ends where a main line ends shares its plan; the rest are read off the last position and Stockfish's line from there: pieces still at home, castling now or once a piece is out, the pawn or piece move the engine plays next and what it hits, the material and what it means for trades, a king that can't castle, a pawn with no neighbour, the other side's next two moves in words. Six Black lessons got written plans. The card shows at the end of a line in study, after a clean drill and in every Sandbox report.
- **Real names.** Opening names come from lichess's list (CC0): every board in study, drills, the Sandbox and the explore board shows the position's name, and the reviews name a move that starts a named line. Move descriptions with a real name behind them gave way to it: *Nimzowitsch Defense* for "Knight first", *Englund Gambit* for "The e-pawn gambit", *Evans Gambit* for "The b-pawn gambit", *Saragossa Opening* for "Small c-pawn move", 136 move labels, 62 lesson titles, 55 line titles, 38 parts and all 22 opening tiles in all. The "Not in your study" chips and sentences are gone from lessons.
- **The tour keeps up.** Its steps now cover the plan and the opening names, and its test fails when a tab, a part of Your games, a setting or a listed feature isn't named in it.

## Phase 1.15: the last three games, practice from a position, plainer words (done, November 19)

- **Last 3 games** (Your games). The three newest games, reviewed: where each left the book and whose move it was, the book's move or the engine's answer, and the first move that cost a pawn and a half or more. Drill it plays that spot on the drill board; Drill your line and Practise from here when the player left the book. Read from the account on the website every quarter of an hour, or pasted in any copy; the coach says when a new review is waiting, and the Drill page points to what is left to drill. Kept in the progress record and merged per game.
- **The Sandbox from a position.** A set-up board takes the book's moves for both sides; practice games then start there and only its lines come up. Practise from here in a lesson and in a review does the same.
- **Wording.** The footer line about the coach's study is gone; the repertoire is "your book" everywhere (no "study", "guide" or "prep"); lesson chips that only meant something to the house player are gone or kept to it; the Drill page no longer says the same thing three times; a few kickers and coach lines say something concrete instead.

## Phase 1.14: a tour, and every move explained (done, November 19)

A friend played it for the first time and missed half of it: playing on with the engine, the other side's answers in a lesson, even the switch between White and Black.

- **The tour.** The first time the app opens, the coach the player picks shows them around in about two minutes: the White | Black switch (tapped, and back), the tabs, a unit, Play along (one move on the arrow), today's five, a slip punished and the arrow after two misses (played by the coach), Play on with the engine (tapped) and the explore board, a lesson's list of the other side's answers, the move card, the engine switch, Your games, the Sandbox, the level, the streak, the shop, Settings, the account and the coach. It can't be skipped; Fast forward plays it through by itself, Show me does one tap, Back goes back. Nothing in it is recorded. It is stamped in the progress record, so it runs once per player, and Settings has Take the tour again.
- **Every move explained** (`app/ideas.js`). Each move, the player's and the other side's, is read from the board with a few rules: what it wins, threatens or stops, a fork, a check that wins something, a pin, a guard taken away, an uncovered attack. A wrong move is answered with the reply that punishes it and what that costs; a second miss adds why the book's move is the move, and the coach's note at the end of the line says both. It shows in drills, Play along, the Sandbox, the lesson's move card ("On the board", leaving out what the note already says), a practice set's refutations and the explore board's last move. About 85% of the books' moves get at least one line.
- **The README** has a guide to where everything is, the tour, the explainer, and the tests as a table.

## Phase 1.13: learning by playing (done, November 17)

The app is for a player who would rather play than read; the learning should happen in the playing.

- **Play along** replaces "Learn the lines" in every course unit. A lesson is played on the drill board with the move to make as a green arrow and the coach's word beside the board in two bullets at most; a wrong move just doesn't go and isn't counted. Played to its end, the lesson counts as studied and the next step is the same line once from memory. The unit page has one button that always leads on: that line from memory, then the next lesson to play along, then the practice games and the checkpoint. Skipping to the end of a lesson's page no longer counts as studying it; stepping through it (or letting it play) still does.
- **A slip in a unit drill keeps the line in front.** Again leads, ahead of the way back to the unit; a clean run leads to the unit's next thing. A unit drill or play-along stays under the Course tab, with a way back to the unit above the board.
- **The header** is a grid: brand and the player's things on one row, the tabs on their own row, so nothing sits on a tab at any width; on a phone the White/Black switch gets the middle row. The level is a ring that fills toward the next level around a number in ink. The streak in the coach's bubble is a pill: flame, number, "days in a row".
- **Fewer words at a time.** The coach, the unit steps, the course and opening pages, the lesson notes, the welcome screen and the shop's lock speak in short bullets instead of paragraphs.

## Phase 1.12: the monthly recap, daily drops, a coach that says something (done, November 17)

- **Monthly recap**, a fourth part of Your games (`Recap` in `app/product.js`). The month's games are read straight from the playbook's own account (the house playbook's chess.com account, `HOUSE_ACCT`; a personal playbook's account from `me.src`), bullet and daily left out, run through the same analysis, and kept as a small summary per month in `d.recap.m` (the newest copy of each month wins a merge; `d.recap.seen`, the last finished month opened, is the latest; `d.recap.chk`, the last good check, the latest). The part shows the month beside the one before: games, score, rating and how far it moved, moves in the book, the rating day by day, what changed in plain sentences, each opening's games and time in the book beside the lines drilled from it that month, highlights, the place the player left the book most, and the months side by side. A check runs when the app opens and when Your games opens, at most every six hours, and **Check now** runs one at once; the month before is read again after it ends so its recap is final, and the coach says when a finished month is new. The claude.ai copy can't reach chess.com, so it points to the website. The analysis rows gained `tc`, `ot` (lost or won on time) and `by: 'end'` (the book ran out, nobody left it).
- **No accounts or dates in the house playbook's text.** Lesson notes say "Against X:" instead of a date and an account, the game data no longer carries dates or account names, and the skill units' boards say only who the game was against.
- **Shop.** The first-full-week token and the spent row are gone. Twenty drops come out on set weekdays, two a day picked by the date (`Shop.on`), with the time left and a card for tomorrow; bought ones go in the locker and leave the rotation. A switch between the shop and the locker (`S.shopTab`); five new colours, eight hats, two faces and four neck items, all of them drops. On phones the drops sit two to a row and the mannequin is smaller.
- **The coach.** A note in the drill panel when a line ends (`Coach.lineNote`): the move that caught the player, what they played, what the book says about that move when it knows it (the warned moves), why the line's move is the move, how often that move has caught them (`sl` on the line's record counts slips per move), a link to study it; on a clean run only something worth saying (the move that caught them held, a lesson's lines all clean, full strength). A checkpoint with misses names the lesson most of them came from (`Coach.quizNote`). Once a day per tab, what is worth knowing there (`Coach.news`); a tap on the coach brings that back. Badges keep their medal bubble, now with a sentence on what they were for. Fixed: the level wrapper dropped the slips; "Black's" and opening names were lower-cased mid-sentence; developing moves now say which knight or bishop; a first move played within half a second of a line starting could make the line count twice (the drill now ends a line once and plays each opponent move once).

## Phase 1.11: levels, and a calmer Your games (done, November 15)

- **Levels.** Everything practised earns points: 10 for a line without a slip (4 with one), 5 for a lesson studied, 5 for a practice game, 15 for a day with today's five, 40 for a checkpoint. Each level asks for a little more (45 points to level 2, then 60, 75…). The level sits in the corner with a small bar; points float up from it and a new level drops a card, held back while a line is being played (`XP` and `Level` in the template, `Lv` in `app/product.js`). Points are worked out from the record, never stored; `d.lvl` keeps the highest level celebrated (the higher wins across devices), and a line whose moves change keeps the points it earned (`ps`, `pc` on the line's record).
- **The shop opens at level 5** instead of after a week in a row, and every level from 5 on is a token.
- **Your games opens on one grid.** A switch above it (your openings, missed shots, game reviews) shows one part at a time. Each opening is a tile in the old cheat-sheet look: their move highlighted, the answer as a green arrow, the games and the record, and how many of its lines are known. Game reviews are a list that opens at the key moment. A player's own Your games has the same switch: every opening in their playbook for both colours (including the ones not met yet), where they leave the book, and the recent games with where they score. Its table no longer pushes the page sideways on a phone.
- **No cheat sheet tab.** Each opening's page has a switch between its lessons and the opening at a glance, the same cards as before (`glanceHTML`). Old `#cheat` links open an opening's page at a glance.
- **Not done: more theory.** The book builders need python-chess, Stockfish and the Maia net, and this round's environment couldn't install them. The next lines to write are the ones under Phase 5, "Next", starting with the Caro-Kann gaps that `check_black.py` lists.

## Phase 1.9: sync, the shop, course games (done, November 14)

- **Everything follows the account.** Settings keep a time per setting; worn items per slot; every save reads and merges first; unknown fields are carried along. The claude.ai copy used to replace one device's progress with the other's newer copy and never heard the other device while open: it now merges and listens (`Prog.take`). `tests/e2e_artifact_sync.py` and the accounts test check two devices for both.
- **Shop** (`SHOP`, `Shop`, `renderShop`, `gearSVG` in `app/product.js`): tokens from badges and every third day in a row, a wardrobe that opens after a week in a row, colours and gear for all three coaches.
- **Course practice games**: the unit, its clean games and the way back sit at the top of the game's panel; free play is a wide button under the board; no opening picker during a course game.

## Phase 1.10: after the course (done, November 14)

- **The big moment.** The last unit's checkpoint opens a congratulations screen: the coach in a graduation cap, a gold medal, five numbers from the course, the badge and its token, and the coach's suggestion for what next (`renderGrad` in `app/product.js`). It shows once; `d.course.grad` keeps the moment (earliest wins across devices), and a course finished before this existed gets its screen the next time the Course tab opens.
- **The library.** After that the Course tab shows the coach's pick and two more deep dives, each with one sentence on why. The others are folded away, and the first course's path and its units stay one click away (`renderLibrary`, `deepRank`). The ranking is how often the player meets the opening (a chapter's games shared between the units that teach it), weighed by slips in drills and practice games, the checkpoint, and the results in those games.
- **Deep dives.** `DEEP` in `content/course.py` groups each unit's optional lessons into parts with hand-written titles and words. The build adds the boards: where the part's lessons split (blue arrows) and one per lesson at its own first new move (green for the answer, red for a move to leave alone). It also adds six checkpoint positions per part. Parts work like units, numbered Part 1, 2…, and open in order once the course is finished. Two badges: one deep dive, three deep dives.
- Still to do: hand-written idea boards for the biggest deep dives (the Italian, against the Italian), a deep dive for the Slav (it has no optional lessons yet), and a short "since you finished" recap on the library.

## Phase 1.8: the daily habit (done, November 13)

- **Today's five** opens the Drill tab: five lines from move one, from both books, slips first (oldest first), then changed lines, what is due, new lines from studied lessons, then new lines in course order. Any line played to its end counts toward the day; five different lines keep the streak (`Daily` and `dailyNext` in the template; `d.days` in the progress record, merged across devices as a union per day).
- A **!** on the Drill tab until today's five are done. The red counts beside White and Black and on Drill are gone.
- **Badges** in the profile (the flame in the corner, or the account button): sixteen of them in four groups, locked ones grey with a progress bar. A new one arrives as a medal in the coach's bubble, held back while a line, practice game or checkpoint is being played (`BADGES`, `Badges`, `profileHTML` in `app/product.js`; `d.badges` keeps the first date).
- **Reminder emails**, written but not switched on: `supabase/functions/nudge` (Deno) with its rules in `pick.js`, `supabase/nudge.sql` for the log table and the hourly schedule. At most one a week, only in the player's evening, only with reminders on. Needs a Resend key and a sending domain (README, "Reminder emails").
- **Connect your account**: the chess username is part of sign-up and the games are read straight after; bullet is left out; under 200 games that aren't bullet, the page says to play more first and remembers it (that bar went in Phase 1.47: it kept a player with fewer games locked out of everything). No game counts anywhere in the app's words.
- **Learn folded into Your games**: the openings list there opens each opening's page; the tab is gone (`#learn` links still work).
- **Settings follow the account** (`d.set`, the newer copy wins). The system switch is folded away in Settings and asks for the username.
- **The explore board keeps the game from move one**, with a mark and a button for where you came in.
- **The footer** says whose playbook it is, then a copyright line.
- A bug found on the way: a second function called `fenAfter` (for the skill units) had replaced the puzzle one, so a solved missed shot threw an error and showed no final position. Renamed, and three suites now fail on page errors instead of printing them.

## Phase 2: onboarding (first version built, November 12)

Built (see README, "Where it is going"):

- The shell: Sandbox first, the colour switch keeps its tab, Settings (theme, text size, board colour, board letters, coach).
- Three states of the page: house playbook, new player (locked tabs, Sandbox open), personal playbook. Kept as `me` in the progress record and merged across devices.
- Welcome, account first, games by username or PGN file, the reading screen, findings, would-you-rather cards, the "ready" screen.
- The personal playbook: course order and unit text from the profile, chapter numbers, Your games (results by opening, where you leave the book, recent games).
- The coach.

Still to do in this phase:

- **More systems, first** (Phase 5 below). Order suggested by what club players at this level play: for Black against the e-pawn the Sicilian and the Caro-Kann; against the d-pawn the classical defence and a fianchetto setup; for White a d-pawn system. The would-you-rather cards already list them as "being written" (`CATALOG` in `app/product.js`); a system becomes selectable by adding its lessons and setting `ready`.
- The questions from the old plan that are not asked yet: rating and time control are read from the games. The daily goal is fixed at five lines; a choice of three, five or ten could come later.
- **Sign in with chess.com.** chess.com has OAuth 2.0 / OpenID Connect by application (their form); once approved, it plugs into Supabase as a custom OIDC provider and the username comes with the sign-in.
- Sentences about the house player's games are cut at start-up by a pattern (`PERS` in `app/product.js`). Better: mark them in the content so they can be replaced by the player's own.
- "Update from new games" re-reads everything. It should add to what is there.
- The real chess.com and Lichess calls have only been run against a stand-in. Check both in a browser with a real username, and add the Edge Function fallback if chess.com refuses the page.

The original plan for this phase, for reference:

- **Welcome.** An original mascot (a knight), with "Get started" and "I already have an account".
- **A few quick questions.** Which colours you want to work on, your rating and time control, and a daily goal (5, 10, 15 or 20 minutes).
- **Account**, then **bring your games**: a chess.com or Lichess username with a month range, or a PGN file.
- **Analysis screen** with live progress, then **"Here's what we found"**: the first moves you face most, your score against each, and where you leave your preparation.
- **Choices.** For every toss-up, two or three cards, each with a board, a one-line pitch, how it fits your games, and your record in it. Then the course opens.
- **Storage.** The profile holds usernames, rating and daily goal; games are kept compact (moves and metadata); plus the analysis summary and the chosen systems.

## Phase 3: the analysis engine

- **In a worker.** Parse the PGNs, walk each game through the system packs' move trees, and count frequency and score for each opponent first move and each system. Note where you leave the book.
- **Toss-ups.** Two systems that are close in frequency and score, a first move none of your systems answers, or a system you score badly in that has a natural alternative.
- **Blunder mining** with Stockfish WebAssembly on your own moves (the engine worker from Phase 1.5). This produces personal "Spot the threat", "Finish the job" and "Endings" sets in the same format as `data/course_threats.json`.
- **Plans for any position.** The plan cards are hand-written today. For generated repertoires they need a template filled from the position: pawn structure, king placement, open files and the engine's top lines.
- **Course generator.** Units come from the chosen systems, ordered by how often you face them and how badly you score, with skill units mixed in.

## Phase 4: gamification

- Done (Phase 1.8): the daily goal ring, the streak, badges with the coach's medal, scarce reminder emails.
- Done (Phase 1.9 and 1.10): the shop and the coach's wardrobe; the course-complete celebration and the library.
- Done (Phase 1.11): points and levels, the shop at level 5.
- Done (Phase 1.12): the monthly recap, daily drops in the shop.
- Done (Phase 1.13): Play along, a lesson played with the arrows and the coach before it is played from memory.
- Done (Phase 1.14): the first-time tour, led by the coach the player picks.
- Still to do: a streak freeze (one a week), a smaller celebration when you pass a checkpoint, and optional sound.
- Leagues and friends later, once other players exist.

## Phase 5: the systems library (ongoing)

**Done so far (November 12 to 19):**

- **Packs.** `PACKS` in `content/black/bmeta.py` names the slots and their packs; the build writes `slot` and `pack` on every chapter and `packs` on the book. The page cuts the books to the packs in play (`applyPacks` in the template; the choice lives in `Prog.d.packs` for the house playbook and in the picks of a personal one, with a copy on the device). Settings has a row per slot with more than one pack. The would-you-rather cards offer every ready system. `lint_repeats` runs per combination of packs.
- **The Caro-Kann** for Black (`content/black/bcaro.py`, lessons and notes in one file): 7 lessons, 59 lines, a course unit (`b-caro`), plans for the three core lessons, 12 cheat-sheet rows. Engine-checked at depth 14 with no line losing ground.
- **The London** for White (item 2 below): the first pack in the White book, which now has a slot of its own (`white`).

**Next, in this order:**

1. ~~The Sicilian for Black~~ Done on November 13 (`content/black/bsicilian.py`: the Kan setup, 5 lessons, 31 lines, unit `b-sicilian`). Original note: (slot `blackE4`, pack `sicilian`). Same recipe as the Caro-Kann: explore with Maia odds, write `content/black/bsicilian.py`, add the chapter to `CHAPTERS`, `CH_META`, `PACKS`, `CHEAT`, a course unit and plans. The catalogue entry in `product.js` becomes ready by itself once the pack exists.
2. ~~A d-pawn system for White~~ Done on November 19: the London (`content/white/london.py`, lessons and notes in one file): 3 chapters (`london` against the d-pawn, `lindian` against the king's knight, `lrare` for the rest), 18 lessons, 102 lines, units `w-london`, `w-lindian` and `w-lrare`, deep dives for the first two, a plan for every lesson, 19 cheat-sheet rows. One setup, one order (README); Black's moves from the Maia odds, every White move checked at depth 14 with no line losing ground (`pipeline/check_white.py`, now part of `make check`). `PACKS` for White sits in `content/white/content2_meta.py`; the e-pawn book is untouched (same lines, same node numbers; only the root gained a second child). The page sets the book's first move to the system in play (`applyPacks`), so the Sandbox opens with the d-pawn; `oddsRoot` stays on the e-pawn node, where the odds are the house player's own games. Original note: (slot `white`). The White build has no packs yet: give its chapters `slot`/`pack` the way `build_black.py` does and write `packs` into the book. The White book's root has one first move today; the chapter stats, `e4` and `oddsRoot` fields assume it.
3. ~~The English for White~~ Done on November 19 (Phase 1.18).
4. Coverage gaps in the Caro-Kann that `check_black.py` lists as `W-MISS` (the most common: the Two Knights after the bishop comes out, the pawn trade with the bishop check taken), and in the London that `check_white.py` lists as `B-MISS`. The London's are almost all move orders into positions the book already has, by a path it doesn't (the tree is kept by moves, not positions): the most common is the king's knight before the queen's knight and then the e-pawn or the bishop, about one game in 150 each.
5. ~~A second answer to the d-pawn for Black~~ Done on November 19: the King's Indian, and the Scandinavian as a fourth answer to the e-pawn (Phase 1.18). ~~The French and the Queen's Gambit Declined~~ Done on November 21 (Phase 1.25), with the Ruy Lopez for White. Left for later: the shared chapter for White's other first moves, split into packs so a King's Indian player can fianchetto there too.

**The tools these need** (none are in the repository, and each new chat starts on a clean machine): `pip install chess`; Stockfish built from source (`git clone https://github.com/official-stockfish/Stockfish`, `make -j build ARCH=x86-64-avx2` in `src`, with the two network files fetched from the Stockfish repository's releases or raw files); the Maia weights (`git clone https://github.com/CSSLab/maia-chess`, the `maia_weights` folder); and `git clone https://github.com/LeelaChessZero/lczero-training`. Point `STOCKFISH`, `MAIA_WEIGHTS` and `LCZERO_TRAINING` at them. With network access on, a chat can set all of this up in about ten minutes. The exact commands that worked on November 17 are in the README ("Changing the books"): the tag `sf_17.1`, so new evaluations match the cached ones; `make net` is blocked by the proxy, but `raw.githubusercontent.com/official-stockfish/networks` serves both network files; a sparse clone of maia-chess fetches only the weights.

- **Split today's two books into packs.** For White: Italian, Two Knights, the Sicilian with c3, the Caro-Kann main line, the French advance, Scandinavian, Pirc, Philidor and Petrov, and the rare first moves. For Black: the e-pawn setup with the bishop on c5, the Slav setup, and the answers to the English and Réti.
- **Add alternatives so toss-ups have real choices.** Against 1.e4, a Caro-Kann setup (done). Against 1.d4, a King's Indian setup. For White, a London system for d-pawn players (done).
- **Each pack** gets lines, opponent odds at 1200 to 1800, engine checks, and notes with no notation, built by the existing pipeline.
- **The repeat check has to run across packs.** Two packs chosen together can transpose into each other (a Vienna that becomes an Italian), so the one-move-per-position check runs on the combined repertoire a player ends up with, not on each pack alone.

## Phase 6: open it to friends

- Invite codes, a privacy note, limits on imports, and a custom email sender.
- ~~Installable on phones as an offline-capable web app (PWA)~~ Done on November 29 (Phase 1.31). ~~A custom domain~~ mychessprep.com, on Cloudflare (Phase 1.32).

## Still to decide

- ~~The app's name~~ mychessprep, with the domain (November 29). The mascot's look: three coaches to choose from.
- Whether to add Google sign-in.
- Friends and leaderboards.
