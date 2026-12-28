<div align="center">

<img src="docs/img/mark.png" width="72" alt="">

# mychessprep.com

**A chess opening course built from your own games.<br>Every move in plain words, with no notation.**

<a href="https://mychessprep.com/"><img alt="Open the app" src="https://img.shields.io/badge/-Open%20the%20app%20%E2%86%92-0d6a4e?style=for-the-badge"></a>
<a href="#what-it-does"><img alt="What it does" src="https://img.shields.io/badge/-What%20it%20does-24332c?style=for-the-badge"></a>
<a href="#the-repertoires"><img alt="The repertoires" src="https://img.shields.io/badge/-The%20repertoires-24332c?style=for-the-badge"></a>
<a href="ROADMAP.md"><img alt="Roadmap" src="https://img.shields.io/badge/-Roadmap-24332c?style=for-the-badge"></a>

![Stockfish 17.1](https://img.shields.io/badge/checked%20with-Stockfish%2017.1-2f6b52)
![Maia](https://img.shields.io/badge/opponent%20odds-Maia%201300%2F1500-2f6b52)
![Single file](https://img.shields.io/badge/app-one%20HTML%20file-2f6b52)
![Engine in the browser](https://img.shields.io/badge/in%20the%20browser-Stockfish.js%2019-2f6b52)
![Tests](https://img.shields.io/badge/browser%20tests-29%20suites-2f6b52)
![License: MIT](https://img.shields.io/badge/license-MIT-2f6b52)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/hero-dark.png">
  <img src="docs/img/hero-light.png" alt="A lesson on the Fried Liver Attack at the knight sacrifice: the key-move mark on the board, the number of each move on the piece that made it, the opening's name above the move card and the list of moves beside it" width="100%">
</picture>

</div>

The app reads your chess.com or Lichess games, works out which openings you play and where you leave the book, and turns that into a course. Units come in the order your games need them. You learn each line by playing it, drill it from memory, and practise against an opponent who answers the way club players do. It began as one player's course, written by hand from 149 blitz games, and the same thing is now built for anyone who connects an account.

<div align="center">

[Using it](#using-it-where-everything-is) · [The tour](#first-time-here-the-tour) · [Every move explained](#every-move-explained) · [Key moves](#key-moves-and-the-order-of-your-moves) · [Train](#train-every-branch-from-a-spot) · [Ratings](#ratings-and-the-leaderboard) · [The dashboard](#your-games-a-dashboard-of-every-game) · [Last 3 games](#your-last-three-games-review-and-drill) · [Features](#features-in-detail) · [The repertoires](#the-repertoires) · [How it was made](#how-it-was-made) · [For developers](#for-developers)

</div>

## What it does

<table>
<tr>
<td width="33%" valign="top"><a href="#home-one-course-through-both-books"><img src="docs/img/course.png" alt="Home: the current unit and the path of units"></a><br><b>A course in your order</b><br>Units are sorted by how often you meet each opening and how you score in it. A game won down each of a unit's lines opens the next one.</td>
<td width="33%" valign="top"><a href="#home-one-course-through-both-books"><img src="docs/img/play.png" alt="A step of a unit: a green arrow for the move to make and the coach's card with the reason beside the board"></a><br><b>A step at a time</b><br>Each opening cut into named steps: watch one with a reason for every move, then play it from memory.</td>
<td width="33%" valign="top"><a href="#key-moves-and-the-order-of-your-moves"><img src="docs/img/marks.png" alt="A lesson with marks on the moves and move numbers on the pieces"></a><br><b>The moves that matter</b><br>!, ?!, ? and ?? on the board, the opening's real name above it, and your move numbers on the pieces.</td>
</tr>
<tr>
<td valign="top"><a href="#sandbox-play-your-book-against-a-realistic-opponent"><img src="docs/img/sandbox.png" alt="A Sandbox game's report"></a><br><b>Practice games</b><br>An opponent that only plays lines from your book, as often as club players choose them. White and Black in turn.</td>
<td valign="top"><a href="#your-last-three-games-review-and-drill"><img src="docs/img/review.png" alt="Two reviewed games with the spot to drill in each"></a><br><b>Your last three games</b><br>Where each one left the book and its first costly move, ready to drill.</td>
<td valign="top"><a href="#the-engine-and-what-to-do-when-the-line-ends"><img src="docs/img/engine.png" alt="The explore board with the engine's arrows"></a><br><b>An engine that talks</b><br>Stockfish in the browser gives the best moves and the other side's idea in words, and plays on when a line ends.</td>
</tr>
<tr>
<td valign="top"><a href="#your-games-a-dashboard-of-every-game"><img src="docs/img/parts.png" alt="Your games: every game in numbers, by kind of game and by the clock"></a><br><b>Every game, in numbers</b><br>Your whole history by colour, opponent, style, phase, clock and habit, with the coach's read on what to drill or change.</td>
<td valign="top"><a href="#train-every-branch-from-a-spot"><img src="docs/img/train.png" alt="Train: today's five, the spots the coach picked as cards, and your openings with how well you know their lines"></a><br><b>Train where you slip</b><br>The coach picks the spots you slip on and where your games leave your book; or open an opening and learn every branch from any spot.</td>
<td valign="top"><a href="#systems"><img src="docs/img/frenchx.png" alt="The Exchange against the French: pawns traded, every piece on an open line"></a><br><b>A line that suits you</b><br>Where the library has two answers to an opening, pick yours: against the French, push past or trade and open the game.</td>
</tr>
<tr>
<td valign="top"><a href="#ratings-and-the-leaderboard"><img src="docs/img/rating.png" alt="The opening rating at the top of Train: the number, the change since yesterday and the last month as a line"></a><br><b>A rating for your book</b><br>Starts at 1000, climbs as your lines get clean and stay clean, and drops when they fade or slip. Endings have one too.</td>
<td valign="top"><a href="#ratings-and-the-leaderboard"><img src="docs/img/social.png" alt="The Social tab: the leaderboard of opening ratings, and beside it your number, your place and the next badge"></a><br><b>A leaderboard</b><br>Your two ratings against the other players, practice rivals and the three coaches.</td>
<td valign="top"><a href="#drawing-on-the-board"><img src="docs/img/draw.png" alt="A lesson's board with arrows and squares drawn on it"></a><br><b>Draw on any board</b><br>Drag with the right button for an arrow, click a square to mark it, as on chess.com.</td>
</tr>
<tr>
<td valign="top"><a href="#endings-learn-them-then-practise-at-your-level"><img src="docs/img/endings-learn.png" alt="The Endings tab, Learn: the queen mate up next with its steps, and the eight units of the course"></a><br><b>Learn the endings</b><br>Eight endings every player needs, each a step at a time, from the queen mate to bishop and knight.</td>
<td valign="top"><a href="#endings-learn-them-then-practise-at-your-level"><img src="docs/img/endings-alone.png" alt="A step of bishop and knight played alone, with the first hint: the rule's name, which piece to move and the step's rule"></a><br><b>Then play them yourself</b><br>Watch a step, then play it alone with no arrow. A hint when you want one; it just doesn't count.</td>
<td valign="top"><a href="#endings-learn-them-then-practise-at-your-level"><img src="docs/img/endings.png" alt="The Endings tab, Practise: a pawn ending from a real game, its kind and goal, and the kinds folded by group"></a><br><b>Practise at your level</b><br>Over sixty kinds of ending, mates to rook endings, dealt near your rating against the engine.</td>
</tr>
</table>

> [!TIP]
> New here? Open the app: the tour is three steps, and the coach explains each place the first time you open it.

## Why it exists

Most opening courses are written for everyone: long lines in notation, chosen because they are best in theory, taught in an order that has nothing to do with what you will face. This one starts from **real games** and works outward.

| | |
|---|---|
| **The chapters come from the games** | Each book is split by what the opponent actually played, ordered by how often it happened, with the record next to it. |
| **The opponent plays like a real opponent** | Every opponent move carries the odds that a club player would choose it, from [Maia](https://maiachess.com), a network trained to predict human moves at a given rating. Drills, the Sandbox and every "how often" figure use them. |
| **Words and real names** | *Bishop aims at f7*, *Knight takes back*, *Queen breaks the pin*. An opening or a gambit that has a name is called by it, the way lichess.org gives it. |
| **Every move says why** | The board is read for each move on both sides: the piece it wins, the threat it makes or stops, the fork, the pin. A wrong move gets the coach's word: why it is not the move, and why the book's move is. |
| **Lines that don't stop early** | A line is played on past the point where the pieces are out, until the next move is no longer forced or hard to find, with the other side making the reply club players pick most. |
| **Checked by an engine, built for a human** | Every move was checked with Stockfish 17.1. Lines were chosen to be easy to remember, such as one setup against a whole family of move orders. |
| **Moves a player would find** | The engine only says which of your moves are good enough. Of those the book plays the one a club player would find: a mate, a free piece, taking back, else the move players pick most often. A quiet engine move that wins a little more than the obvious one is never the book's. |
| **Lines a player can play** | An engine is happy with its king in the middle of a closed position behind a pawn storm; a club player loses that game. So every line runs until you have castled, castling comes as soon as it is a good move, and until the king is safe no move of yours is a king walk or a g- or h-pawn sent up the board unless nothing else will do. The build fails on a line that breaks this ([`lint_playable.py`](pipeline/lint_playable.py)). Before, 608 lines ended with the king in the middle and the queens on; now ten keep an exception, each with its reason and a plan that says what the king does ([`playable_ok.py`](content/playable_ok.py)). What was learnt stayed: 569 lines got a few moves longer, 31 changed a move, and the Queen's Gambit was drafted again. |
| **One position, one move** | However a position is reached, the answer is the same. The build stops if two lines disagree, or if a label speaks of a pin, a guard or an attack that is not on the board. |
| **A line ends, the game doesn't** | Every line ends with a plan: where the king goes, which pawns move, what to aim at, what the other side wants. The engine takes over from there. |
| **The games feed back in** | Missed tactics become puzzles, the three newest games are reviewed as they come in, and every month ends with a recap. |

## Where it is going: a playbook for any player

<img src="docs/img/welcome.png" alt="The welcome screen: one line saying the course is built from your own games, Connect your account, a lesson board with its opening name, the three steps and the coach" width="100%">

Everything above was built by hand for one player. The site now has the first version of the same thing for anyone:

1. **Welcome.** A new visitor sees the same tabs, with only the Sandbox open. The rest opens with their playbook.
2. **Connect your account.** The sign-up form asks for a chess.com or Lichess username, and the games are read as soon as the account exists (a username can also be given later, or a PGN file dropped in). The page fetches the newest games itself from the sites' public APIs. It reads the slower games first, because bullet is too fast to show what someone knows; bullet and daily games only fill up a set that would otherwise be small. **Every account gets a playbook, however few games it has.** There used to be a bar of 200 games that weren't bullet, and a player under it was told to play more first and left with every tab locked: that is gone. With a handful of games the page reads those and says the picture is thin; with none (a new chess account, a username with no public games, or **Start without my games**) the cards ask for the three main choices anyway and the playbook is the library's, with the games to be connected later from **Your games**. A site that can't be reached is tried again and then offered the same way out, and an account that the old bar turned away is read by itself the next time it opens the site. The app never shows a count of games: it talks about connecting an account.
3. **The reading screen.** A script reads every game while the board plays through them: what the player opens with, what they meet, how each opening scores, which kinds of game they win (kings on the same side or opposite sides, queens on or off, short or long games), and the exact positions where they leave the playbook. It is rules and counting ([`app/analyze.js`](app/analyze.js)): no language model and no engine.
4. **Would you rather.** Where the player's own habit differs from what the library teaches, a card puts the two side by side with their record in each. An opening with variations gets a second card: pick the Sicilian and the next card asks which one, and a player whose own Italians, Sicilians or Caro-Kanns with White mostly go another way than the book's first line is asked which of the two they want. Two more cards set the order of the course and how wide the drills go.
5. **Their playbook.** The course is reordered by their games, every chapter shows their own record, and Your games lists where they leave the book, each with a button into the lesson.

<img src="docs/img/findings.png" alt="What the games say: rating, record, what the player already plays, where they score, and the position where they leave the book most" width="100%">

<img src="docs/img/choices.png" alt="A would-you-rather card for the d-pawn: the Queen's Gambit Declined the player uses now, marked You play this with their record in it, the Slav setup or the King's Indian, each on its own board with one line about it" width="100%">

<img src="docs/img/choices2.png" alt="The second step after the Sicilian is picked: which Sicilian, the Kan with its small pawn moves or the Dragon with the bishop on the long diagonal, each on its own board" width="100%">

**What it cannot do yet.** Every system the choice cards offer is written: the e-pawn, the London or the English as White; the e-pawn reply, the Caro-Kann, the Sicilian, the Scandinavian or the French against the e-pawn; the Slav setup, the King's Indian or the Queen's Gambit Declined against the d-pawn. Four openings come in more than one variation (below): the Sicilian with Black (the Kan or the Dragon), and with White the bishop on move three (the Italian's center attack, the slow Italian or the Ruy Lopez), the line against the Sicilian (the Alapin or the Open Sicilian) and the line against the Caro-Kann (the main line or the Advance). A player whose own opening is none of these (the Dutch, the Queen's Gambit as White) picks the nearest one from the cards. Puzzles from a player's own mistakes need the engine run over their games, which is not built yet.

A **coach**, one of three characters to pick from (Pip the knight, Rocco the rook, Dot the pawn), says the short things in a speech bubble at the bottom right: what a place is for, in a line or two, the first time it is opened, the end of today's five with the streak, a new badge with its medal, a new monthly recap, why a section is locked. Tapping the coach brings back what is worth knowing on that tab. When a drill line ends with a slip, the coach's note in the drill panel is one line: the move that caught you (and how many times it has) and the line's move there. The coach talks in a line or two, never paragraphs, and it is the coach the player picks that leads the [tour](#first-time-here-the-tour) on the first visit. It never speaks while a drill, a practice game or an ending is being played, and it can be switched off in **Settings**, which also has light and dark mode, text size, five board colours, the letters on the board and the tour again. Settings are kept with the progress, so the coach and the look follow an account to every device. The system for each part of the repertoire is in Settings too, folded away at the bottom: switching one swaps whole course units, so it asks for the player's username first.

## At a glance

|                                   | White book                | Black book                       |
| --------------------------------- | ------------------------: | -------------------------------: |
| Games it is built from            | 76, all opened with 1.e4  | 73: 44 against 1.e4, 24 against 1.d4 |
| Record in those games             | 48–28                     | 37–35–1                          |
| Chapters (openings)               | 8                         | 9                                |
| Lessons                           | 82                        | 65                               |
| Lines you can drill               | 423                       | 548                              |
| Positions on those lines          | 5,541                     | 7,839                            |
| Positions with a written note     | 727                       | 709                              |
| Lessons with a written plan       | 76                        | 62                               |
| Lines that end with a plan        | 397                       | 539                              |
| Game reviews                      | 10                        | 11                               |
| Missed-shot puzzles               | 12                        | 13                               |
| Patterns across games             | –                         | 4                                |
| Cards at a glance                 | 47                        | 71                               |

The course on top of both books has **17 units**. Fourteen are opening units: 55 core lessons and 92 optional ones, and 55 games to win at the ends of the units. Three are skill units made of positions from my own games: 20 threats I walked into, 12 winning positions I let slip and 10 endings. Finishing the course opens a library of **11 deep dives**: the optional lessons in 27 parts, with 87 more games to win.

Those are the numbers for my own playbook. The library behind it also holds the systems other players can pick ([Systems](#systems)): with the London, the English and the Ruy Lopez for White and the Caro-Kann, the Sicilian, the Scandinavian, the French, the King's Indian and the Queen's Gambit Declined for Black, the books have 25 chapters, 209 lessons and 1351 lines for White, 18 chapters, 138 lessons and 1314 lines for Black, and the course has 43 units and 35 deep dives.

## Using it: where everything is

Everything is reached from eight tabs (**Home**, **Sandbox**, **Endings**, **Train**, **Mini games**, **Your games**, **Social**, **Shop**; **Endings** once there is a playbook), each with its picture, and from the player's own things: the level ring, the streak flame, **Settings**, **Help** and the account. On a wide screen (1180px and up) they are a sidebar down the left, the mark and the name at its top, the tabs under them and the player's things at its foot as rows in the tabs' own look (a picture on its tile, a name, and for **Level** and **Day streak** the number at the right), and the page takes the rest of the screen: a board as tall as the screen allows with its panel beside it (the board and everything under it always fit on the screen; only the panel scrolls), and on Home the openings down the left and the endings down the right. Narrower, they are a header (the tabs in a row, the player's things in the corner; where the row gets tight a long name gives way to a short one, **Minis**). On a phone the tabs are a bar along the bottom of the screen; the header keeps the mark, the name where it fits, and the corner. **Home** is the course, and the mark goes there from anywhere. On a signed-in phone the account's picture stands in for the gear, and **Settings** is a button in the sheet it opens; on the narrowest phones **Help** is the first row of Settings. There is no switch between White and Black: every tab holds both books, and the board turns to the colour of the line on it. The coach sits at the bottom right. Hold the pointer over a button and a label says what it does, with its key where it has one.

| To… | Go to | What happens |
| --- | --- | --- |
| practise White and Black in one sitting | **Sandbox** | With **Everything** picked, games come with White and with Black in turn. Pick a colour, or openings from either book, to narrow it. |
| practise endings and mating patterns | **Endings → Practise** | Pick kinds of ending (mates, named mating patterns, pawn, passed pawn, rook, minor piece and queen endings, positions from real games, your own), read the idea, and win them against the engine, at positions near your level (**Easier** and **Harder** move it). **Show me how** plays the line that hits par, saying why each move is played. A move that throws the win away is taken back with the answer that punishes it; a second miss shows the arrow. **Hint** says which piece to move, and a second one shows the move; an ending won with one is played, not clean. Stars for a clean win. |
| learn an ending so it can be played without thinking | **Endings → Learn** (or under the openings on **Home**) | Eight units, every one taught a step at a time: the queen mate, the rook mate, king and pawn (winning it, and holding it), the Lucena and Philidor positions, two bishops, bishop and knight. Each step has its rule and a few moves to play along with the reason for every one, and then **Your turn**: the same step played alone, with no arrow, for three moves of yours or more. A hint is there if you want one; a step played with one doesn't count yet. The unit ends with endings to win alone, without a slip or a hint: the whole line from its start, then more at your level. There is no checkpoint. |
| train your eye for the board | **Mini games** | Three short games, each a little harder: **Light or dark?** (a square is named: say its colour), **Find the square** (tap it on a board with no letters and no numbers) and **Follow the piece** (can it go there in one move? then it goes dark and you follow it in your head). Each is played from White's side, from Black's, or both in turn. |
| leave a practice game, or the board with the engine | the bar over the panel | **Leave the game**, **Back to the menu**, **Back to your game**: one wide button with the name of where it leads. The browser's Back does the same. |
| move a piece on a phone | hold it and drag | The piece grows a little and rides just above your finger, and a soft disc marks the square it will land on. A tap on the piece and a tap on the square works too. |
| see a mistake again | step back to it with the arrows under the board once the game or the line is over | The move you played as a red arrow, your book's as a green one, and the coach's word on it over the report. A tap on the slip in a practice game's report goes straight there. |
| learn the next thing | **Home** | The big button on the current unit always goes to the next step. |
| see the move to make, and why | **Step by step**, a unit's first step | A few moves of a lesson at a time, with a name and a rule. The move to make is a green arrow, and the coach's card says what the other side just played and the reason for your move, written for that move. Then the same moves from memory. |
| play a line that turns into another | a practice game, the end of a line, the engine's card | When the moves reach a position another line of your book goes on from, your book goes on from there: a practice game carries on down that line, a finished line names the lesson it joined with **Go on**, and the engine's card says what your book plays there. |
| practise where you slip | **Train** | **For you**: up to three spots, picked from where your slips come, the lines that are due, new lines from lessons you have studied, the places your games leave your book and your last game. Each card shows the spot, says why, and starts a session with the number of branches and about how long they take; a session left half-way is the first card, **Carry on**. Today's five are at the top. |
| learn every branch from one spot of an opening | **Train → an opening** | The opening's tree, a spot at a time: the board, your book's move there with its reason, the other side's replies with how often each comes and how well you know what follows, and the moves that led there. **Train from here** asks for every branch from the spot, from memory: only a move you have never played right, or keep slipping on, is shown first with the green arrow and its reason. A slip gets the coach's word on the spot, a branch you slip on (or where a move was shown) comes round again at the end, and the end says which held. |
| choose what you are drilling | **Your book**, the button under Today on **Train** (also in the Sandbox's menu and in **Settings**) | Every opening of both books with a switch; open one for its lessons and a lesson for its lines. Off means Train, today's five and the practice games stop asking for it. Its progress waits. **Drill only this** switches the colour's other openings off in one tap. |
| learn a second opening with White | **Your book → The Queen's Gambit → Add**, at the foot of White's column | The Queen's Gambit joins the e-pawn openings: six openings, 269 lines, and six units that lead the course on **Home**. Nothing is put away. Practice games as White then open with either first move. |
| pick the opening to train next | **Train → Your openings** | The two that need it most are marked **Train this**, with the reason: lines your games go down that you don't know well, a score well under your other games, or the places your games leave your book there. |
| see your opening rating | the top of **Train** | It starts at 1000 once ten lines are played from memory, moving a long way at first and less as the lines add up: a clean line wins a game against it, a slip loses one, and a line past its review fades. Beside it: the change since yesterday and the last month as a line. The ending rating is on the **Endings** tab, under **Practise**. |
| see where you stand | **Social** | A leaderboard of opening ratings and one of ending ratings: you, the other players of the website, the three coaches and practice rivals, and beside it your place and the next badge. |
| draw on the board | the right mouse button, on any board | Drag for an arrow, click a square to mark it: orange arrows and red squares, with Shift green, with Alt blue. The same again takes it off, a left click clears the board, and a new position starts clean. |
| see which moves matter in a line | a lesson, a drill or a Sandbox game | The other side's inaccuracies (**?!**), mistakes (**?**) and blunders (**??**) carry a mark on the board, and so does your **key move** (**!**): the answer that makes one cost. |
| learn the order of a setup | the numbers on your pieces in a lesson | Each piece carries the number of the move that put it there. A purple number is played at another turn than in the main line. **Move numbers** under the board turns them off. |
| try another move in a lesson | drag or tap any piece on the lesson's board | The line's own move steps on. A move your book answers opens that line. Anything else opens the explore board with the engine on. |
| drill what went wrong in a recent game | **Your games → Games** | Your three newest games: where each left your book and its first costly move. **Drill it** plays that spot. When your own move left the book, the coach says so and **Drill the line** starts the book's line at once; Train has a card for it too. The website reads the games from your account; any copy takes a pasted game. |
| practise from one position | **Sandbox → Set up a position** (the last row of its menu), or **Practise from here** in a lesson | Practice games start there, and only the lines that go on from it come up. |
| keep playing when a line ends | just move a piece | When a drill line, a branch in Train, a missed shot or a practice game ends, the engine is on its board already: move a piece for either side, or tap one of its moves, to play on from there on the explore board. A finished Sandbox game also steps back through the game. In a lesson: **Play on from here** at the last move, or **Explore from here** at any move. |
| see who is ahead | the rows above and below any big board | The pieces each side has taken, with the lead in points on the side that is ahead. |
| see what the other side can play | a lesson, from **Your games** → an opening | Every position lists the other side's moves with how often club players choose them. Tap one to see the answer. |
| ask the engine | the **Engine** switch under a lesson's board | The three best moves as purple arrows, the other side's idea as a red dashed one, all in words. Off while a drill, a practice game or an ending is being played, and on by itself once it is over. At checkmate the bar fills with the winner's colour and the line under the board says who won. |
| turn the board round | **Flip the board**, the last button under the board with the engine and the set-up board (or **F**) | Two arrows round a little board: the board turns to the other side's view. |
| find out what something does | **Help**, the **?** beside Settings (or the **?** key) | Short answers by subject (getting started, the board, learning your book, streaks and the shop, your games, the account), a search over all of them, and the keys the boards answer to. |
| play a whole game from the book | **Sandbox** | An opponent that only plays lines from the book, picked by how often club players choose them or by what you know least. |
| see how you really score | **Your games** | A dashboard of every game the account has played: the record, the rating over time, each colour, the kinds of game you win and lose, and the coach's read on top. **Openings** has a row for each one with your record against it. |
| see where else your points go | **Your games → Overview**, the parts under the coach's read | Results, your style, the phases, the clock, material, when you play and your moves: each part a card with one sentence on what stands out, every table adding up to all your games. On a phone each part folds; tap one to open it. |
| find the opening that costs you points | **Your games → Overview**, the coach's read | The opening furthest under the rest, with **Train these lines**, which opens it in Train; when it is far under and the library has another line against it, **Try the other line**. |
| play something more open against the French | **Settings → Advanced settings → Against the French → Trade and open the game (Exchange)** | Type your username and press **Switch**. The French lessons, the course unit and the Sandbox change to the Exchange; your progress in the push past is kept. |
| look back at the games | **Your games → Games** | The last three games reviewed, then the shots you missed and the reviewed games, a fold each. The monthly recap is the last part. |
| see the level, the badges and the streak | the ring or the flame in the corner | Either opens the profile. The flame takes a new colour at 5, 10, 20, 30, 50 and 100 days. |
| dress the coach | **Shop** | Opens at level 5. The daily shop has six new pieces every day, crates hold the pieces it never sells, and what is yours is in the locker. |
| change the look, the sound or the coach, or see the tour again | **Settings** | Light or dark, text size, board colours, letters on the board, how pieces slide, sounds, the coach, **Take the tour again**. |
| switch a system or a variation, or start over | **Settings → Advanced settings** | The systems, the variations inside them (which Sicilian, which Italian) and **Reset account**. Each asks for your username first. |
| keep the progress on every device | the account button | On the website. The claude.ai copy keeps it with the claude.ai account by itself. |
| ask for a tip | tap the coach | What is worth knowing on the tab you are on. |

## First time here: the tour

<img src="docs/img/tour.png" alt="The tour's second step: the board lit with a green arrow on the e-pawn, the rest of the page dimmed, and Pip's card beside it, step 2 of 3, asking to play the green arrow's move, with Back and Show me" width="100%">

The first time the app opens, the tour is three steps, with the rest of the page dimmed:

1. **Pick your coach.** Pip the knight, Rocco the rook or Dot the pawn (skipped when one was already picked while the games came in).
2. **Your first move.** The first lesson's board with the green arrow on it: the player makes the move, or taps **Show me**.
3. **Start here.** The course's button, which is always the next thing to do.

That's all. Everything else is explained where it is met: the first time a place is opened (the Train tab and an opening opened in it, the Sandbox, Your games and each of its parts, the shop, a lesson, the explore board), the coach says what it is for in a line or two, once. The shop isn't in the tour at all: it opens at level 5, and the coach says what it is when it does.

**Next** is held for a moment the first time (a short bar fills on it), so a tap can't skip a step unread. **Back** goes back a step, and the arrow keys and Enter work too. On a phone the card is a sheet across the bottom of the screen, and what it points at is always in view above it. Nothing done in the tour counts: no line is recorded and no points or streak days are given. It is taken once per player rather than once per device, since it is kept with the progress, and **Settings → Take the tour again** runs it from wherever the player is and comes back there (Escape closes it then).

## Every move explained

<img src="docs/img/ideas.png" alt="A drill in the Two Knights where the knight took the e-pawn: the move played as a red arrow and the book's knight jump as a green one, and beside the board the coach's card: a blunder, that loses a piece; your turn again, play the green arrow to carry on; you played knight takes the pawn, Black answers knight takes the knight, that costs a piece for a pawn; your book plays knight jumps at f7, and why" width="100%">

The written notes say why the important moves are played, but not every move has one, and a note written for the book's move can't answer the move the player tried instead. So the page also reads the board ([`app/ideas.js`](app/ideas.js)) and says what each move does, in the same plain words:

- **The move to make.** *Threatens to take Black's e-pawn.* *A fork: your knight hits Black's king and rook at once.* *Stops the mate on f7.* *Pins your knight: moving it would drop the queen.*
- **The other side's move.** Shown under it in drills and in a unit's steps, so its idea is clear before the reply: *Guards Black's e-pawn from your knight.* *Threatens to take your queen.*
- **A wrong move.** In a line drill and a Sandbox game it gets the coach's word, below. In a practice set, a review drill and an ending, the reply that punishes it is named with what it costs: *Black answers: knight takes the knight. That costs a piece for a pawn.*
- **Everywhere else.** In a lesson the move card adds what the board shows under the note, leaving out what the note already says. The explore board says what the last move did. In a practice set, the opponent's punishing answer comes with the reason it works.

### When a move is wrong: the coach's word

A red flash and "not your book's move" teaches nothing, least of all on move four, where nothing is hanging and the move played looks as natural as the book's. So a wrong move in a line drill or a Sandbox game is explained the way a coach at the board would explain it ([`app/why.js`](app/why.js)). The move played is a red arrow, the book's move a green one, and the card beside the board has four parts, in this order:

- **The verdict.** A title, the sign on the coach's picture when something is given up, and what it costs in a few words: *That loses a piece*, *That hands Black the better game*, *A step back · Costs about half a pawn*, or *A fine move, just not your book's · About as good as your book's move* when nothing is wrong with it. A sound move is called a sound move.
- **What to do now.** *Your turn again. Your move went back: play the green arrow to carry on.* It comes before the reasons, and the green arrow on the board breathes while the card is up, so nobody sits looking at a mistake wondering what happens next.
- **You played**, under the red arrow's colour. The answer that punishes it and what that costs. A threat that was already there and is still there (*Black's knight was already attacking your e-pawn. Your book's move guards it.*). What it does to your own next moves: *It blocks your next move: "Bishop aims at f7"*, *That square is needed for a move you play soon*. An opening habit broken: a piece moved twice while others wait at home, the queen or an edge pawn too early, the f-pawn before castling, a knight on the edge. An order slip is named as one (*Right idea, too early: your line plays it one move later*), a move from another opening gets its name (*That is the Ruy Lopez: a real opening, just not the one in your book*), and a move that is right in other lines says so. **Show me what happens** plays the answer out on the board, move by move, and puts the position back.
- **Your book plays**, under the green one's. Its note in full, what the board adds, how many of the opening's lines in your book play it at this point, and **the order**: the move before it, the move itself and the move after it as three chips, the one to play lit.

Both moves are searched side by side for half a second, and what comes of it is said in plain words with no mention of an engine: the sign, the cost under the title, the best reply when it does something. A reason that search does not back is left out, so a pawn "left to be taken" that can't be taken for free is never held against you. No number and no notation anywhere on the card.

<img src="docs/img/why.png" alt="A drill on move three where the d-pawn was pushed one square instead of bringing the bishop out: the pawn's move as a red arrow, the bishop's as a green one, and the coach's card: a fine move, just not your book's; your turn again, play the green arrow to carry on; you played d-pawn one square, with what it blocks; your book plays bishop aims at f7, with its note and the order as three chips" width="100%">

The slip is counted once, however many tries the position takes; the move is still yours to make. A move the book itself shows as one to avoid gets the book's own words first. With no engine (the page opened as a file) the board's reasons stand alone.

**On a phone the page does not move.** The card comes straight under the board, the verdict and what to do now (*Your turn again. Play the green arrow.*) on the screen with it, and **Why**, a button beside the verdict with an arrow that bobs, says the reasons are further down: a tap goes there, and so does a scroll. Nothing pushes the page down to them. On a screen too short for the verdict, a pill at the bottom of the screen says **See why** instead.

**The card is kept.** When the game or the line is over, step back to the move with the arrows under the board (or the arrow keys): the board shows the move you played in red and your book's in green, and the coach's word on it is there again, over the report. In a practice game's report a tap on the slip goes straight to it, and a line's done box has **See the slip on the board**.

<img src="docs/img/slip-back.png" alt="A finished practice game stepped back to the move that slipped: the move played as a red arrow and the book's move as a green one on the board, and beside it, over the report, the coach's card again with its verdict, You played and Your book plays" width="100%">

It is rules, not an engine and not a language model: what attacks what, captures counted piece by piece (a static exchange that leaves pinned pieces out), threats found by letting the other side move twice, a two-move look for checks that win something, pins along lines and guards taken away. It says at most two things, the most important first, and answers instantly. `node tests/ideas_check.js` runs it over every move in both books: about 85% of them get at least one line, and none of the lines uses notation.

## Key moves, and the order of your moves

<img src="docs/img/marks.png" alt="A lesson on the Damiano Defense: Black's second move carries an orange question mark on the board and the word Mistake on the move card; the list of moves shows the same signs, and the pieces that have moved carry their move numbers" width="100%">

A line is easier to remember when it is clear which moves in it matter. In every lesson the moves carry a mark where one is due:

- **The other side's moves** are judged by what they hand you. The engine's number before and after the move becomes a share of the point (a pawn matters less in a game that is already won), and a move that gives away 9% of it is an **inaccuracy**, 16% a **mistake**, 28% a **blunder**. A move that walks into a forced mate is a blunder whatever the share, and so is a move the book's own notes call one.
- **Your key move** is the answer that makes a mistake or a blunder cost: the knight sacrifice of the Fried Liver, the pawn you take anyway against the Damiano. A move of yours that the book shows on purpose as one to avoid reads as a mistake.

The signs are the ones every chess player reads: **!** for a key move, **?!** for an inaccuracy, **?** for a mistake, **??** for a blunder. The colours are of the same family as the big sites' (blue, amber, orange, red) without being their values. A mark shows in three places: as a badge on the board at the corner of the piece's square, with the word beside it for a moment (*Inaccuracy*, *Key move*); as a chip with one sentence on the move card (*It hands you the better game*, *It makes the mistake cost*); and as the sign in the list of moves, with a legend under it. Most moves have none: about one of the other side's moves in six, and one of yours in fifteen.

In a line drill and in a **Sandbox** game the marks come up as the moves are played. The other side's slip is marked when it lands, and the answer that punishes it gets its **!** on the piece that made it, which stays there while the reply is played. A practice set and a missed shot show none: they ask for the move.

<img src="docs/img/order.png" alt="A lesson's board for a line of the Slav setup: each Black piece that has moved carries the number of the move that put it there, and the queen's knight's number is purple, with one line under the board saying it is played at another turn than in the main line" width="60%">

The order of a setup is shown on the board itself. In a lesson every piece of yours carries the number of the move that put it there, so the position reads as the order it was built in. The opening's main line is the order to know. When a line plays one of the same moves at another turn, which is where a setup gets mixed up, that piece's number is purple, with one line under the board saying so. **Move numbers** beside the engine switch turns them off, and the choice is kept with the settings on every device. An earlier version drew every move as a small diagram in a strip under the board; in use it was more to decode than the board, so it is gone.

A drill knows the difference too. A move that belongs to the line but is played before its turn is not just wrong: the panel says *That move comes two moves later*, without saying which move is due, and the coach's note at the end says the order slipped, with **See the order** leading to the lesson at that move.

## Your last three games: review and drill

<img src="docs/img/review.png" alt="Two reviewed games: with Black, White left the book on move two with the h-pawn, and the best answer is given with a Drill it button; with White, the player took the pawn with the knight instead of the book's knight jump at f7, with buttons to drill the line or practise from that position" width="100%">

A loss to something you have never seen is the best time to learn the answer. **Games**, in Your games, opens with your three newest games, reviewed: on the website they are read from your account when the app opens and every quarter of an hour (**Check now** reads at once), and any copy takes a pasted game. A new game comes in and the oldest goes; the coach says when a new one is waiting. When it was your own move that left the book, the coach says which move it was and what your book plays there, and the bubble's **Drill the line** starts the book's line at once. Until that line has been drilled clean, it is a card on the Train page (**Your last game**) and the coach brings it up once a day on the other pages. Each review answers two questions:

- **Where did it leave the book, and whose move was it?** When the opponent left it, the review names their move and what it is after, lists the replies your book does cover with how often they come up, and gives the engine's answer with its reason. **Drill it** plays that position on the drill board: the engine's answer and the moves after it, the other side's moves played for you. When you left it, the review shows what you played and what that allowed, your book's move and why; **Drill your line** plays the book's line from move one, and **Practise from here** opens the Sandbox at that position.
- **What was the first move that cost something?** The engine reads your moves from where the book ends to move 30 and names the first one that lost a pawn and a half or more, after a second, deeper look. The review shows what you played, what it allowed and the better move, and **Drill it** plays the better move and the engine's line on.

In these drills a wrong move is answered with what punishes it, a second miss shows the arrow, and a clean run is kept with the review, on every device. The engine's part runs while the reviews are on screen, so it never takes the engine away from a lesson, and what it finds is kept, so it is worked out once.

## Features in detail

### Home: one course through both books

<img src="docs/img/course.png" alt="Home: the current unit with its board and its next step, then the path of seventeen units with White, Black and skill units, locked ones greyed out" width="100%">

The course is the front page. Units alternate between White, Black and skills in the order that matters for my games: the Italian first (my main weapon, and only 5 wins in the last 12), then the Slav setup against the d-pawn (a third of my Black games), then threat-spotting. Every opening unit has two steps:

1. **Step by step.** The unit's lessons, cut into short steps the way the endings are taught. A step has a name (*Aim at f7*, *Small pawn, then the big center*, *Let the e-pawn go and castle*), the rule that picks its moves in a sentence or two, and a few moves. **Watch** plays it on the board with the move to make as a green arrow; the coach's card says what the other side just played and why the arrow's move is the move, in a reason written for that move (*Push now, and leave the e-pawn: the d-pawn hits Black's bishop and Black's e-pawn at the same time*). A wrong move just doesn't go, and nothing is counted. Then **Your turn**: the same moves from memory, where a slip gets the coach's word as in a drill. A slip leads with **Again**; a clean run counts the step and leads to the next one, which starts where it ended. The unit's page lists its steps, and its board shows each one where it ends, with its rule.
2. **Win the games.** A practice game down each of the unit's lines (five in the Italian), each won without a slip. The other side picks among the lines not won yet, as often as club players choose them, so every game is a line still to win and its order is never known in advance. A game with a slip counts nothing, and its line comes round again. The unit's page ticks off each line as it is won, and the last one passes the unit and opens the next.

A unit used to end with three more steps: each main line drilled from move one, three practice games and a checkpoint of six positions. The checkpoint asked for moves the steps had just played, often a move with nothing to find, and the drill and the games asked for the same lines twice. So they are one step now: a game won down every line, with the other side choosing, is the test.

<img src="docs/img/unit-games.png" alt="The Italian unit's page: Step by step done, and Win the games open with its five lines, two of them ticked Won, and the button Win the next game" width="100%">

Each unit used to open with a few idea boards and then a whole lesson to play along with, one long line at a time. A friend who tried it found that not very instructive, and the endings had already been rebuilt a step at a time, so the openings were too: every move of yours in every unit's lessons now belongs to a named step with its rule, and has a reason under its name (written for that step where the book's own note doesn't already say it, the note where it does; a reason that would only say the move's name again is left out). The reasons say only what the board shows, and the build checks every step against its lesson's main line: no move left out, none out of order.

The app is made for a player who would rather play than read, so the learning happens in the playing. One button on the course and unit pages always leads on: the next step to watch, or to play from memory once watched; then the games to win. A lesson counts as studied once the step that plays its last move has been watched, or when it is stepped through to the end on its page (jumping to the last move doesn't count). Optional "go deeper" lessons sit under each unit, finished units come back through today's five, and every lesson stays reachable from its opening's page under Your games.

<img src="docs/img/play.png" alt="Step 2 of the Italian unit, Small pawn, then the big center: a green arrow for the d-pawn's push, and the coach's card saying what Black just played, the move to make now and the reason for it, with the step's rule under it" width="100%">

Three skill units sit between the opening units, each built from positions in my own games at the move where it went wrong:

- **Spot the threat.** My next move lost material. Any move that loses nothing counts, not only the engine's favourite. Play a losing move and the opponent's answer is played out on the board with the reason in words: what it costs, or, when the point is a few moves deep, the line move by move with a button that plays it out. **Show me the danger** draws the threat first, at the price of the first-try point.
- **Finish the job.** I was winning by a lot and my next move let it go, which is how 21 of my 91 losses happened. Find the move that keeps the win.
- **Endings.** Endings I reached level or better and then lost: back ranks, pawn endings and active rooks. Find the move that holds the result.

A skill unit is the habit and two practice sets, and passes once both sets are at the mark (seven of ten threats, four of six finishes, four of five endings). In a practice set, every position opens on the explore board with the engine as soon as it is answered, right or wrong, with the move I tried already on the board.

### After the course: a library, picked for you

<img src="docs/img/grad.png" alt="Course complete: the coach in a graduation cap beside a gold medal, five numbers from the course, the new badge, and the coach's suggestion for what to learn next" width="100%">

The last game the course asks for ends it with a big moment: the coach in a graduation cap, a gold medal, four numbers from the course (units passed, lines played clean, the games won without a slip out of those played, days from start to finish), the Course complete badge and its shop token. It shows once. The moment is stamped in the progress and reaches every device.

From then on the Home tab is a library, not a catalogue. The coach suggests three deep dives, picked from how the course went. The main factor is how often I meet each opening, weighed by where I slipped on its lines, how many of the unit's games had a slip, and how my real games in it went. Each card says why in one sentence. The rest stay folded away, and the first course's path is one click away.

<img src="docs/img/library.png" alt="The library: the coach's pick with its Start button, and under Also for you two more deep dives and two endings units picked from the player's own games, each card with a board, then the finished first course" width="100%">

A deep dive takes one opening past the course. It is made of the lessons that opening's unit marks "go deeper", grouped into parts by idea. The Italian has four parts:

- Black's early sidesteps
- the pawn declined
- the main line where Black takes
- the traps behind the bishop move

Each part works like a unit, in three steps:

- **The idea**: a board where the part's lines split, with blue arrows for the other side's tries, then one board per lesson with my answer in green
- **Play along**: each of its lessons, with the move to make as a green arrow and the reason for it
- **Win the games**: a game won without a slip down each of the part's lines, the other side choosing; the last one opens the next part

Finishing a deep dive earns a badge, and three earn another.

### Your games and the openings: two books on one page

<img src="docs/img/learn-black.png" alt="The Black book's Italian page: the other openings White played as chips, the key idea and the lessons" width="100%">

**Openings**, in Your games, lists White's and then Black's: one row an opening, with how often it came up, the record in it and how many of its lines you know. Each row opens that opening's page (on a screen wider than a phone, the chips at the top move between them), with every lesson in it and, one switch away, every decision in it at a glance. There is no separate Learn tab: the course is the way through the lessons, and the opening pages are where to look one up.

Nothing has to be switched to get from one book to the other. A row, an opening in Train, a missed shot or a game review opens in its own book, the board turned to its colour, and each book remembers the page it was left on. A drill or a practice game under way keeps its colour too: leave it for a page of the other book and it is as it was when you come back. Every opening page starts with a board showing the key idea, the plan in one sentence, your record against it under the buttons, and three facts from the games. A lesson you have met in a game carries its own record on its card. One example: *"37% of club players jump the knight at f7 after the small d-pawn move. Castle and it fails."* Lessons are grouped into parts and tagged **core**, **common** or **rare**, so the most frequent lines come first.

### Study: step through any line

<img src="docs/img/demo.gif" alt="Stepping through the Scotch lesson move by move: each move has a plain-English label and a note" width="100%">

Each lesson is a board you step through with the buttons or the arrow keys. Above the move card is the opening's name for the position on the board, the one lichess.org uses, with the variation in large type and the names that lead to it in a small line above (*Italian Game › Two Knights Defense*, then **Traxler Counterattack**). When a move starts a named line, the name flashes, and in the list of moves that move carries the name as a tag: the variations are worth knowing by name, and the name is a hook to hang the moves on. Every move has its label and one line about it (the first line of its note, with the rest behind **More**, or for a move with no note what the board shows: a threat made or stopped, a piece won, a fork, a pin; see [Every move explained](#every-move-explained)), arrows and circles where they help, and the engine's verdict in words (*Equal*, *Better for White*) with the number beside it. Wherever the opponent has a choice, the five likeliest are listed with how often players at this level pick them (the rest behind **N more**), and one click jumps into that branch.

<img src="docs/img/study.png" alt="Study view: flipped board for Black, the opening's name (Scotch Game: Classical Variation) above the move card with the first line of its note, the other lines in the lesson as chips, and the move list" width="100%">

### The engine, and what to do when the line ends

<img src="docs/img/engine.png" alt="The explore board at the end of a Scotch lesson: purple arrows for the engine's three best moves, a red dashed arrow for Black's threat, the moves described in words, and the plan card below" width="100%">

A line in a book has to stop somewhere, and the position it stops in can still look dangerous. Two things pick up from there.

**A plan.** The last position of every line comes with a short card: where your king goes, which pawns to push, where the pieces belong, what to aim at, what the opponent wants and what to watch for. It shows at the end of a line in Study, after a clean drill and at the end of every practice game. The main lines' plans are written by hand and checked against Stockfish's continuation. A side line that ends where a main line ends shares its plan; every other line gets one read off the board and Stockfish's line from there (depth 18): the pieces still at home, castling now or once a piece is out, the pawn move the engine plays next and what it hits, the material and what it means for trades, a king that can't castle, a pawn with no neighbour, and the other side's next two moves in words. Lines that end in mate have none.

**The engine.** Stockfish runs in the browser. Switch it on under the board in Study. When a drill line, a branch in Train, a missed shot, a review drill, an ending or a Sandbox game ends, it comes on by itself: the verdict under the board, the arrows on it and the card beside it. So it does at the end of a course unit's line (below). Four buttons under the board (and the arrow keys) step back and forward through what was just played, from move one to the end, and the engine reads whichever position is on the board. It stays out of the way while you are being tested. The card shows:

- the three best moves for the side to move, in words, each with a purple arrow and its value. Numbers follow the usual convention whichever colour you play (plus: White is better, minus: Black is better); the words beside them are from your side;
- the other side's idea, found by asking the engine what they would play if it were their move again: a red dashed arrow, marked **Threat** when it wins something;
- the line it expects, as a row of plain-English moves that can be played out on the board.

**In a course unit.** A step of a unit that is over, watched or played from memory, is a finished line like any other: the buttons under the board step back through it. Where the unit's line is over (the last step of an opening's line, the last step of an ending), the engine comes on by itself. In the middle of a unit it stays back, because its best move there is the next step's answer. It is still one move away: move one of the other side's pieces to any legal square and the board opens with the engine on that move, **Back to the step** over its panel. Where a step ends on your turn, their pieces go to where they could have gone instead of their last move, and the engine reads that. A step that showed no engine at all, at the end of a unit too, was sent back.

**Play on from here** opens the explore board, where you move the pieces for both sides, or tick a box and the engine answers your moves. A line under the board says what the last move did. The board carries the whole game from move one: step back past the point where you came in all the way to the start, and a button brings you back to that point. A different move before it starts a new line from there.

<img src="docs/img/board-mate.png" alt="The board with the engine at a checkmate: the bar beside it filled white, Checkmate: White wins under the board, and over the last button under it a dark label, Flip the board, with its key F" width="100%">

**The bar and the number.** The bar beside a board is in the pieces' two colours, your side's at the bottom as on the board. At checkmate it fills with the winner's colour and the line under the board says **Checkmate: White wins**; at stalemate it stands in the middle. The number beside the verdict sits in a small pill, light when it favours White and dark when it favours Black, and the pointer over it says what it means. The board is sized so that the line under it is always on the screen: between a tablet and the sidebar the header is measured and the board takes the height that is left. Under the board, every button says what it does when the pointer is over it, with its key (the arrow keys, Home and End, **F**), and **Flip the board** is two arrows going round a small board, set apart from the steps.

### When one line turns into another

Two orders of moves often reach the same position. The Nimzowitsch Defense with the knight first and the e-pawn after it is the Italian once both knights are out; a Scotch Gambit becomes the Italian's main line a few moves later. The book plays the same move in both (one position, one move), and the app knows when a game has crossed from one line into another:

- **In a practice game** the other side's moves can leave the line the game was on and reach a position another line goes on from. The game carries on down that line as your book plays it, and the line counts as met in the report.
- **When a line ends** on a position another lesson goes on from, the done box says so (*The same position as The Italian setup: your book goes on from there*), and **Go on** opens that lesson at that position.
- **The engine's card** says what your book plays, on a line of its own under **Your book**, in any position your book goes on from, whatever the engine ranks first. Its favourite is often another good move (the Ruy Lopez bishop where your book plays the Italian one), and it no longer reads as the move to play.

### The moves that led here

A drill seldom starts at move one: a line starts where its lesson does, a Train session at its spot, a unit's step where the one before ended, a practice game at the position set up, a spot from your last games in the middle of that game. The board used to appear at that position, and the first thing asked was to remember how it came about.

Now the board plays the moves that led there first: a beat on the starting position, then every move at a pace that fits them all into a second or two (a few moves slowly, twenty quickly), without a sound, and the drill's own first move waits for them. The same start is not played in twice running (the second branch of a Train session, a step played alone straight after it was watched), and not at all with animations off.

While the drill is on, **←** goes back through every move so far, those played in and those played since, and **→** forward; **Home** is the first position and **End** the one to play. On a wider screen the same four steps are under the board from the drill's first drawing (greyed at move one, so the board never changes size when the first move is made), the last of them lit while the board is looking back: **Back to your move**. A board looking back is a little paler and takes no move: a tap on it, End or the lit button returns to the position to play, and only then does a move count. A key pressed while the moves are still being played in takes the board over at once. On a phone the moves are played in and a tap skips them; there are no steps under a board in play there.

### Train: every branch from a spot

<img src="docs/img/train.png" alt="The Train page: today's five with the streak, then For you, three cards (your last game, where you slip, due for review) each with a small board of the spot, why it was picked and what it starts, the spots the last games left, and Your openings, White's and Black's side by side, a row an opening with a bar of how well its lines are known" width="100%">

The Train tab (it was Drill) is where your book is learnt and kept, from memory. It used to be a list of lines to pick from, which made it the Sandbox without the other side's choices; now the Sandbox is for playing games and Train is for learning the lines, a spot at a time. The page has four parts:

- **Your opening rating** at the top ([below](#ratings-and-the-leaderboard)), with its change since yesterday.
- **Today's five** ([below](#todays-five-and-the-streak)).
- **For you**: up to three spots of your book, picked from what your record and your games say: where your slips come (while those lines still need work), the places your own move left the book in two games or more, your last game when your move left the book, the opening with the most lines due, and new lines from a lesson you have studied. Each card is the spot on a small board with the move it is about, why it was picked (*6 slips on knight jumps at f7*), how well its branches are known, how many branches it starts and about how long they take. No two cards start from one spot, and with nothing to go on yet the first card is the first opening of your book. A session you left half-way is the first card, **Carry on**, on every device, until it is finished or a week has gone by (its cross gives it up); a new game coming in no longer makes it vanish.
- **Your openings**, White's and then Black's: a row an opening, with a bar of how well its lines are known (solid, learning, slipped, new, with the numbers in words beside it) and how many are due. The two that need it most are marked **Train this**, with the reason in a few words ([below](#which-openings-to-train)).

<img src="docs/img/train-tree.png" alt="The Italian opened in Train, a reply down: the board with your book's move as a green arrow; beside it the opening's name, how many lines go on from here with their bar and the button Train from here, your book's move with its reason, and Black's replies with how often each comes and how well you know what follows" width="100%">

**An opening opened is its tree, a spot at a time.** The board shows the spot with your book's move as a green arrow. Beside it: the opening's name, how many of your lines go on from there and how well you know them, **Train from here** (or **Carry on**, where a session from that spot was left), your book's move with its reason, and the other side's replies, the likeliest first, each with how often players at your level choose it and how well you know what follows. Under the pointer a reply is drawn on the board in blue, and a tap goes down to it. The moves that led to the spot are listed under the replies, each a tap back, and the step back under the board goes up to the last choice. Where your book ends, its plan. A spot has its own address (`/train/w/e2e4/e7e5/…`), so the browser's Back goes up the tree and a spot can be bookmarked.

<img src="docs/img/train-teach.png" alt="A session in Train from the Italian: a branch of the session with a dot for each branch, the green arrow on the board for a move of yours you have never played, and the coach's card: A new move, the move in words and its reason" width="100%">

**A session is the branches from a spot, one after the other, from memory.** Eight at most: the ones that need it most (a slip, then due, then new, then still being learnt), played in the tree's order, the likeliest reply first at every choice. Only the moves that need it are shown first: a move of yours you have never played right, or one you keep slipping on, comes with the green arrow and the coach's card (*A new move*, *You slip here*, and its reason) before it is yours to play; everything you already know is asked with no arrow. Each branch starts at the spot, not at move one, so the moves before it aren't played over and over. A slip gets the coach's word on the spot ([above](#when-a-move-is-wrong-the-coachs-word)); a branch you slip on, or one where a move was shown, comes round once more at the end with no help, and the end says how many held the first time and which held the second, with **Again: the ones that slipped**. A spot the coach picked starts with the branches through the move it is about. Points, the streak and the schedule count the branches played from memory, never a branch where a move was shown. There used to be a **Learn** mode that played every branch along with the arrow first: it was slower than practising and of no use for lines already known, so it went.

**The engine is on as soon as a branch is over**, as at the end of any line: its word under the board, its moves as arrows and its card under the result, so a branch can be checked straight away, and a move for either side plays on from there on the explore board. It goes off again when the next branch starts.

<img src="docs/img/train-this.png" alt="Your openings in Train: White's openings and Black's side by side, a row each with a bar of how well its lines are known, two of them marked Train this with the reason beside it" width="100%">

<a id="which-openings-to-train"></a>**Which openings to train.** In **Your openings**, the two that need it most carry **Train this** and why: *1 in 5 of your games · 4 slipped*, *you score 38% here, 52% with Black*, *your games leave your book here 3 times*. The measure takes what spaced-repetition and repertoire trainers rank by, how often a line comes up and how well it is remembered, and adds your results. It is three things added up:

- the share of your games with that colour that go down lines of it you don't know well: each line by how often a game goes down it, times how far its record is from solid, so a common line half-forgotten weighs far more than a rare one never seen;
- how far your score in it is under your score with that colour, once there are ten games (drawn toward your average while there are few, so three bad games don't mark an opening);
- the places your own move left the book there in two games or more.

An opening is marked only when it weighs enough to say so: a few in a hundred of your games, or a score clearly under the rest.

**How long a card takes** is worked out from the branches it holds: for each one, its moves of yours at the pace you play them, a little longer for a line that is new or slipped and shorter for a solid one, the moves that will be shown first and their branch played again, and the time a slip costs, as often as lines in that state slip. It starts from about three seconds a move from memory and then follows your own pace, measured on every branch you play (a pause of over forty seconds a move is not a pace).

Lines are scheduled in Leitner boxes: a clean run sends a line further out (1, 2, 4, 8, then 16 days), and a slip brings it back today. What you know of a line is read from those records, so the bars, the cards and the tree are the same on every device; the one thing Train keeps of its own is a session left half-way.

### Your book: switch on what you are working on

<img src="docs/img/book.png" alt="Your book: in White's column two e-pawn openings switched off, the Queen's Gambit's group with its one switch, and its Slav switched on and unfolded to its lessons, one lesson unfolded to its two lines, a switch on each row; Black's column beside it" width="100%">

A book grows, and nobody works on all of it at once. **Your book** is one page with every opening of both books, White's column and Black's, and a switch on each. An opening unfolds to its lessons and a lesson to its lines, each with a switch of its own, so the choice can be as coarse as *everything with Black* or as fine as one line.

- **Off means the app stops asking for it.** Train's cards, rows and sessions, today's five, **Next line** and the practice games leave it out. Nothing is lost: the line's progress waits, it does not fade in the opening rating while it is off, and whatever you open yourself still works (a lesson's **Drill this line**, a unit's games, a position you set up).
- **The last word wins.** Switch an opening off and every line under it is off; switch one of its lines back on and that line stays on. A switch that covers both shows as half on.
- **Drill only this.** The first thing inside an opened opening: the colour's other openings go off in one tap, and the choices inside this one stay as they were.
- **Groups.** A colour that holds an opening added beside the others is listed in groups, *The e-pawn* and *The Queen's Gambit*, each with one switch over its openings: while a new opening is learnt, one tap switches the old ones off, and one tap brings them back.
- **Undo.** A change that carries other choices away (a whole colour, a group, Drill only this, an opening with choices inside it) can be taken back from the notice at the foot of the screen.
- **It says how much is on, openings first.** *All 17 openings on*, *12 of 17 openings on · 3 lines off*. The same button is under Today on Train, first in the Sandbox's menu and in Settings, and Help finds it under the words people type (turn off, hide, pause, filter).
- **No dead ends.** With everything off, Today's button and the Sandbox's Play both read **Choose what to drill**. With fewer lines on than a day asks for, a line played again counts toward today's five once every line that is on has been played.
- **It follows the account.** The switches are kept with the progress: off on the phone is off on the laptop, and when two devices disagree the newer word for each switch stands.

The page was tried by a reader with no knowledge of the code before it shipped, at four screen sizes and in both themes. That reading changed it: one name for the place instead of three, the openings before the lines in every count, the way in moved up to a phone's first screen, **Open** as its own button so a name never both folds and leaves, a lesson of one line with nothing to unfold, the words *Known*, *Learning*, *Slipped* and *New* instead of dots, Undo, and a switch that can be told from its card when it is off (3 to 1 in both themes).

### Today's five and the streak

<img src="docs/img/today.png" alt="Today's five with its count and its button, and under a line the streak of four with the last seven days as a row of circles, one missed day bridged" width="70%">

Under the rating, the Train tab has **today's five**: five lines from move one, about a quarter of an hour. They come from both books, in this order: lines you slipped on, oldest first; lines whose moves have changed; lines that are due; new lines from lessons you have studied; then new lines in course order. Five different lines in a day keep the **streak** going (any line played to its end counts, in Train or a Sandbox game too). The tab carries a small **!** until today's five are done.

**A missed day doesn't end a streak.** It goes **on hold** for three days: the flame goes out (an outline, with its number still standing), the Today card's button reads **Recover your streak** and says how many days are left, and the week's row shows the missed days as dashed rings. On each of those days the coach says so once when the app is opened, with a button that starts today's five. The fifth line brings the streak back: the missed days are bridged, not counted, and show as links in the week's row. A fourth missed day ends it. It is all read from the days themselves, so every device agrees, and tokens and badges count a recovered streak as one.

You play your side's moves from memory and the opponent's moves play themselves, each with its label and what it is after. You can drag or tap, and you castle by moving the king two squares or onto its rook. The other side answers at once: there is no wait and no "is thinking" line between moves. When a line is over, the coach's note is one line: the move that caught you (and how many times it has) and the line's move there, with a link to study it. A clean run gets a note only when it means something: the move that caught you last time held, every line of a lesson is now clean, or the line has reached full strength.

The **flame** in the corner changes colour as the streak grows: orange to start, gold at 5 days, rose at 10, violet at 20, blue at 30, teal at 50 and white-hot at 100. The profile names the colour and the day the next one comes.

**Badges** sit in the profile (the flame in the top corner, or the account button): lines known without a slip, streaks, course units passed, lines at full strength, practice games, the two [ratings](#ratings-and-the-leaderboard), and the [mini games](#mini-games-see-the-board-without-looking-at-it). Locked ones are grey with how far along you are; a new one arrives as a medal in the coach's bubble.

**Levels** sit beside the flame, as a ring that fills toward the next level around the level number. Everything played on a board earns points:

- 10 for a line played to its end without a slip, 4 with one: in a drill, today's five, a branch of a Train session played from memory, or a practice game;
- 5 for a practice game on top of its line, 4 for a step of a unit played from memory without a slip, 5 for a lesson studied;
- 10 for an ending won or held without a slip or a hint (4 otherwise), 5 for an endings unit's pictures and 5 for each step played alone without a hint;
- 10 for a game of yours drilled from Your games without a slip (4 with one), 4 for a missed shot found (1 for a try that missed), 2 for each position right in a skill unit's practice sets;
- 15 for a day with today's five done, and 40 for a unit passed: an opening unit, a skill unit, an endings unit or a part of a deep dive.

Watching (a step watched, a line played along, **Show me how**) earns nothing but the lesson it completes. Each level asks for a little more than the last (45 points to level 2, then 60, 75, 90…). Points float up from the chip as they come in, and a new level drops a card from it; a level reached in the middle of a line waits until the line is over. The points are worked out from the progress itself, so every device shows the same level.

<img src="docs/img/levels.png" alt="The level chip in the corner and the card for level 5: the shop is open, with a button to go there" width="60%">

<img src="docs/img/slip.png" alt="A drill line done with one slip: under the result, what the run was worth for the rating (62% of a clean run: a mistake in 13 moves); the coach's note says move five has caught you twice, with the line's move under it and a link to study the move; the steps back through the line under the board" width="100%">

<img src="docs/img/badges.png" alt="The profile: the streak and the last seven days, then badges in four groups, earned ones in colour and locked ones grey" width="100%">

### Ratings and the leaderboard

<img src="docs/img/rating.png" alt="The opening rating at the top of Train: the number in large figures, a green arrow with the change since yesterday, the best so far, and the last month as a thin line" width="70%">

**The opening rating** is at the top of Train, on a scale like chess.com's, and starts at 1000. It is a performance rating, worked out the way a chess rating is: every line of the books in play that you have played from memory is a game against that line (its last three runs, read from its record), and the line has a rating of its own, higher for a long line that asks for many moves of yours and for a rare one. A line left past its review fades toward a loss, as a memory does when it isn't used. The rating is the one at which those games' expected score is the score they had, starting from five draws against 1000: with few games each new one moves it a long way, and as they add up it settles, as a new player's rating does. You are rated after ten lines; until then the card says how many to go, and the rating is on no leaderboard and earns no badge. The end of a Train session says how much it moved. (The first opening rating was a share of the book known, scaled to look like a rating; ten clean lines took it to 2000, which said nothing.)

**What a run is worth.** A clean run is a win. A run with slips used to be a loss, whatever the slips were: one small slip at the end of a long line cost what five blunders in a short one did. Now it is worth part of a win, three quarters at most, and four things decide how much:

| What | How it counts |
| --- | --- |
| **How much each slip gave away** | The engine's judgment of the move, the same one the coach's word is written from. A sound move that just isn't your book's costs about a fifth of what a blunder or a move into mate does; an inaccuracy and a mistake are in between. With no engine to ask, the board decides: a move that loses a piece or walks into mate counts as a blunder, the line's own move played before its turn as a small slip |
| **How many slips** | Their costs add up. Three mistakes in an eight-move line leave almost nothing |
| **A move missed twice** | Costs two fifths of a mistake more than missing it once |
| **How long the line is** | The slips are set against the moves the run asked of you: one mistake in fourteen moves leaves 61% of a win, in eight 52%, in four 37% |

The newest run of a line counts three times, the one before twice, the one before that once: a line put right recovers, and a line just slipped on shows at once. A practice game counts against the line's rating plus 80, because nobody says which line is coming. The box at the end of a run says what it was worth and why (*Worth 52% of a clean run: a mistake in 9 moves*). Runs from before this are read from the line's counts as they were (the clean runs since its last slip are wins, the slip a slip of unknown size), and the rating's history starts again from the day the change went in. Games on chess.com don't move it: it measures how well the book is known, and what a game shows goes into Train's suggestions instead.

**The ending rating** is on the Endings tab, beside the endings to practise, and starts at 1000 too. It is the same kind of rating: every ending played is a game against that position's own rating (the lichess puzzle scale), each position counted up to three times, with three draws against 1000 to start from. Won or held without a slip and without a hint is a win; not won is a loss; in between, a slip costs by what it threw away (a slower win half of what letting the win go does, a move that loses more), a hint that names the piece caps the result at three fifths of a win and the move shown, by a hint or after a second miss, at two fifths.

Both are worked out from the progress, so every device shows the same numbers. One snapshot of each is kept a day, for the change since yesterday beside the number and the line of the last month. Badges come every hundred points from 1,100 to 2,500 for each rating (bronze, silver from 1,500, gold from 2,000), and for the top of a leaderboard.

<img src="docs/img/social.png" alt="The Social tab: the leaderboard with a switch between Openings and Endings, a row a player with its rank, a round letter or the coach's picture, the name, the rating and its change since yesterday, and beside it your number and place, the next badge and the players either side" width="100%">

**The Social tab** is a leaderboard of both ratings, with a switch between them: your row (marked *You*), the other players of the website, the three coaches (Pip the knight, Rocco the rook, Dot the pawn, each with their own picture) and practice rivals: chess legends with a twist (José Raúl Capablanka, Mikhail Tal-ented, Paul Morphling, Mikhail Botvinnicks…) and players named the way chess.com's players name themselves (EnPassantPete, friedliver_fiona, ZugzwangZoe92, BongcloudBenny…). No row carries a tag; one line under the board says the rivals and the coaches are there. A rival's rating takes a small step every day, the same step on every device (worked out from its name and the day), drawn back toward where it started and never under 100, and its change since yesterday shows beside it like yours. On a wide screen the board has a column beside it for you: your number, your place, the next badge and how far it is, the players just above and below you, and what moves your number.

The other players are read on the website while signed in. A player is on the board under the chess username they linked, or *Player* and four letters when there is none; never an email. **Show me on the leaderboard** in Settings takes your row off the board for everyone, and it follows the account. Signed out, or on the claude.ai copy, the board is you, the coaches and the rivals. The table the website reads is set up once with [`supabase/leaderboard.sql`](supabase/leaderboard.sql).

### Shop: a wardrobe for the coach

<img src="docs/img/shop.png" alt="The shop: the coach in a top hat with the tokens beside it, the switch between the daily shop and the locker with the time left until midnight, today's six pieces, each shown by itself with its rarity and its price, and the collector's crate under them" width="100%">

The wardrobe opens at **level 5**, about a week of drills in, and tokens come in from the start: one for each badge, one for every third day in a row and one for every level from 5 on. They are worked out from the progress itself, minus what has been bought, so every device shows the same number.

The shop has a **daily shop**: 6 pieces a day (two hats, two colours, one pair of glasses, one thing for the neck) out of 38, and a timer that counts down to midnight, when the shelf changes. The six are picked by the date, so every device shows the same shelf. Every piece has a rarity, and the shelf follows it: most days are common pieces with a rare one among them now and then (a rare piece comes round about a third as often as a common one), and on one day of each week an epic piece takes a place on the shelf. Legendary pieces are never sold. Buying is a small moment: the card pops with confetti and a chime, the coach hops in the new piece, and the card stays on the shelf for the day with its button greyed to *Owned*. What is bought is in the **locker**, where everything owned can be worn or taken off; a piece already in the locker leaves the rotation. Six pieces need a badge first (the crown and the gold colour a month in a row, the wizard hat fifty lines, the graduation cap the whole course…): the locker lists them with how far along that badge is, and they join the shop's rotation once it is earned.

The **collector's crate** sits under the shelf, with a button to buy one and another that opens its own page: the odds, and every piece inside. It holds thirteen pieces the shelf never has: eight colours and five auras (a glow, embers, frost, a starfield and a supernova drawn behind the coach), in four rarities. A crate costs two tokens and gives one of them, never one already owned: common six times in ten, rare 27 in a hundred, epic one in ten, legendary three in a hundred, and the two legendary pieces (the Aurora colour, which shifts as you watch, and the Supernova) come from nowhere else. A crate that has been bought floats in front of the page and glows until it is tapped. Then a reel of pieces runs past a marker, ticking as it slows, and the piece is shown in its rarity's colour, ready to wear.

<img src="docs/img/crate.png" alt="A crate opened on a legendary piece: the reel stopped on the Supernova aura under the marker, the piece shown large in gold with its rarity, and the buttons Wear it, Open another and Done" width="60%">

A card shows the piece by itself, up close; the whole outfit is on the coach beside the shelf. Each piece is fitted to each coach: a hat sits on its rim with a shadow under it and the picture makes room for it, and everything worn at the neck is drawn along the neck's own line (a scarf is that line as a band, a lei is beads on it, a tie hangs from a point of it). The knight is seen from the side, so what goes round its neck is cut to its outline and reads as worn, not stuck on. What the coach wears shows everywhere the coach does.

### Sandbox: play your book against a realistic opponent

<img src="docs/img/sandbox.png" alt="A finished Sandbox game with Black: the two players above and below the board with the pieces each has taken, the engine's arrows on the board, the steps and the engine's verdict in one row under it, and beside it the result (1 slip, Next game straight under the headline, the slip on a small board), the engine's three best moves in words and the plan from the last position" width="100%">

The Sandbox is a game of its own: a menu, a game, and a result that leads straight to the next one.

**The menu.** With nothing on the board the tab is its menu. At the top, the score: clean games **in a row**, your **best run**, and the **lines met** out of every line a game can end on with the openings picked (counted from the book on the page, with a bar that fills). Under it, what the next game is made of:

- **Openings.** **Everything**, or a row of openings for each colour. A tap on **White** or **Black** keeps that colour only, and the opening chips are a multi-select across both rows: pick the French with White and the Ruy Lopez with Black and the session mixes just those two. An opening's lines are the lines of its lessons, the odd move orders filed under it included. With Everything picked, games come with White and with Black in turn.
- **The other side plays.** Three choices, a picture and a name each, with one line under them for the one that is on. **Like real games:** each reply is weighted by how often club players choose it. **Even spread:** every line in the book is equally likely. **My weak spots:** lines you have never played or that are due count more, and solid ones count less.
- **Start from.** Move one, or a position of your own (below).

Then **Play**, the one large button, and the Enter key does the same.

<img src="docs/img/phone-menu.png" alt="Two phone screens of the Sandbox's menu. The first: the score, then three rows, Openings with Everything beside it, The other side plays with Like real games, Start from with Move one, and one large Play button. The second: the Openings row laid open, with Everything, then White and its openings wrapping under it, then Black" width="62%">

On a phone the menu is the whole page (no empty board above it) and it is three rows: **Openings**, **The other side plays** and **Start from**, each with what is picked beside its name. A tap lays one open, one at a time, and a colour's openings wrap under its name: there is no row to swipe sideways. Play keeps to the bottom of the screen, under the thumb, and the game opens on a screen of its own.

**A game.** The board turns to your colour and says which one you got (*You play Black*, over the board for a moment). Beside the board are the two players: the other side above it with how it is playing, you below, each with the pieces it has taken. The panel has the opening's name, **Your move**, the other side's last move with how often it is played, and the moves so far. The way out is a bar over the panel, as wide as the panel: **Leave the game** while one is on the board, **Back to the menu** once it is over (the browser's Back does the same). The menu is out of the way: **Settings for the next game** under the list of moves opens it, and a change made there waits for the next game (**Start it now** starts one at once).

**The end.** A headline with its picture, **Clean game** or the number of slips, the line the game ended on, and the run of clean games beside it. A run that beats your best says so. **Next game** is straight under the headline (Enter again), with **Study this line** and **Drill it** beside it; each slip follows on a small board (red for what you tried, green for the move in your book), then the engine. Under the board there is one row: the steps back and forward through the game on the left, the engine's verdict on the right. The run and the best run are part of your progress, so they are the same on every device.

To practise one position, **Set up a position**, the last row of the menu, turns the board into a set-up board: play the moves for both sides (only moves in your book go, and the book's moves for the side to move are listed as buttons, the other side's with how often they are played), then **Practise from here**. **Flip the board**, a button under the board at the end of the row of steps, turns it round to the other colour's book, and **Back to the menu**, over the panel, leaves. The arrows under the board and the arrow keys step back and forward through the moves you made, a tap on a move in the list jumps to it, and the heading says how many lines go on from the position on the board. Every game until you change it starts there, and only the lines that go on from it come up; the menu then shows the position as a small picture with **Change the position** and **Start from move one**, the empty board shows it too, and the button reads **Play from move 4**. On the set-up board nothing slides: a move for either side, a step back and a step forward are there at once.

<img src="docs/img/setup.png" alt="The set-up board after three moves of the Italian: the board, under it the four step buttons and at the end of their row the button Flip the board with two arrows going round, and beside it the panel with Back to the menu over it, the position's opening name, the moves Black can play as buttons with how often they are played, and Practise from here" width="88%">

A move that leaves the book gets the same coach's word as in a drill: the verdict, what to do now (the move went back, the green arrow is the move), why not that move, why the book's, and the answer played out on the board if you ask. The opening's name sits above the game and follows it move by move, and the marks come up on the board as the moves are played (see [Key moves](#key-moves-and-the-order-of-your-moves)). The game ends with the plan from its last position, whichever line it took. Any line you slipped on goes straight back into today's drill. No line comes twice in a row, whichever odds are set: the opponent steers the next game to another line, and only a position with a single line left repeats it. Changing the opening or the odds mid-game applies to the next game, with a button to start it right away, so the current game is never cut off.

A finished game stays on the board with the engine on it: the verdict in words and the number under the board, the engine's arrows on it, and buttons (or the arrow keys) to step back through the game. Move a piece for either side and the explore board opens with that move made. **Next game** leaves all of it behind.

Your own move lands the moment you let go of the piece, here and in every drill, practice set and on the explore board; only the other side's reply slides in. **What else Black plays here** folds away behind its arrow and stays the way you left it. The count in the score (*12 / 343 lines met*) is every line a game can end on with the openings picked, or from the position set up, counted from the book on the page.

### Endings: learn them, then practise at your level

<img src="docs/img/endings-learn.png" alt="The Endings tab, Learn: one row across the top with the switch between Learn and Practise, eight pips for the units and 0 of 8 passed, and the ending rating, 1,000, with a link to the leaderboard; under it the queen mate up next with its first picture, its steps as chips and the button Step 1: a knight's jump away, and down the right the eight units of the course" width="100%">

Every playbook has an **Endings** tab in two parts, and one row across its top says where you stand in both: the switch between them, the course as eight pips with how many units are passed, and the ending rating with a link to the leaderboard. (The switch used to sit alone on a bar as wide as the page, most of it empty.) **Learn** is the endings course: the unit up next with its steps and the one button that leads on, then all eight units; a unit opened here goes back here, and stays under the tab. **Practise** is every kind of ending at your level. The tab opens on Learn until every unit is passed, then on Practise. The course is also on Home, under the openings. The hand-built one also has the positions a scan of the games found ([`pipeline/scan_endings.py`](pipeline/scan_endings.py)), as a kind of their own in the tab, **From your games**: every position of every ending was scored by Stockfish, and of the 51 endings that stood won, 10 were not won. Four ran out of time, two let a mate in on the back row, one missed a mate in one with a rook, one let a perpetual check in, one missed a rook skewer, one walked into a knight fork, and two were pawn endings where the king had to move and a pawn did.

<img src="docs/img/endings.png" alt="The Endings tab, Practise: the board shows a pawn ending from a real game; the card beside it says Pawn endings, The right king move, Win it, with Start, Show me how and The idea; under it the kinds folded by group, Pawn endings open with its chips, and Rated about 1510 with Easier and Harder" width="100%">

**Practise** works like the Sandbox. The kinds of ending fold by group; pick some (or **Everything**) and the card above them names the next one and its goal. **The idea** shows its pictures, **Show me how** plays it for you, **Start** plays it against the engine.

| Group | Kinds |
| --- | --- |
| Mates | Queen mate, Rook mate, Two rooks, Two bishops, Bishop and knight |
| Mating patterns | Back-rank, Smothered, Anastasia's, Arabian, Hook, Vuković's, Boden's, Double bishop, Blackburne's, Morphy's, Greco's, Opera, Epaulette, Dovetail, Damiano's, Lolli's, Kill box and Blind swine mates |
| Pawn endings | King and pawn, Stop the pawn, The opposition, The edge pawn, Races, Breakthrough, Triangulation, The Réti manoeuvre, The right king move, The right pawn move |
| Passed pawns | Outside passed pawn, Protected passed pawn, Two pawns against a rook, Rook behind the passed pawn |
| Rook endings | Lucena, Philidor, King cut off, Vančura, Short side defence, Rook against pawn, Rook on the seventh, Rook endings: find the move |
| Minor pieces | The wrong bishop, Knight against pawn, Stamma's mate, Bishops and knights: find the move |
| Queen endings | Queen against a pawn, Queen against an edge pawn, Queen against rook, Queen endings: find the move |
| From your games | The nine positions where a won ending of yours slipped, with your side to move (the hand-built playbook's) |

Each kind has its goal: mate them, find the mate in one, two or three, queen the pawn and keep the win, win it, or hold the draw. A move that throws the goal away is taken back at once with the answer that punishes it (*Black: king takes the queen. That lets the win go.*); the second miss shows the arrow. **Hint** says which piece to move, and a second press shows the move; an ending played with a hint (or the arrow after a second miss) is recorded as played, not clean, so it earns no stars and never counts for a unit. In a named mate a move counts only while the mate is still there in time, so a slower mate is taken back too. The other side always plays its best defence. A win without a slip earns three stars. When the ending is over the engine comes on, and a move on the board plays on from there.

**At your level.** Every position has a rating on the lichess puzzle scale. The level is the player's rating moved onto that scale: my chess.com blitz rating, 1160, plus 350 makes 1510 for the hand-built playbook, and a personal playbook takes the rating its games show (plus 350 from chess.com, plus 50 from Lichess). **Everything** deals only the kinds with positions from 250 under the level to 300 over it, so the queen mate and the first king and pawn lessons drop out at 1510, and within a kind it deals the positions nearest the level. **Easier** and **Harder** move the level 150 at a time; it is a setting, so it follows the account. A unit's endings to win alone are picked the same way.

**Positions from real games.** Five kinds (the right king move, the right pawn move, and rook, minor piece and queen endings to find the move in) and eight of the named mates also come from the [lichess puzzle database](https://database.lichess.org/#puzzles): well-liked, much-played puzzles in six bands of ratings from 400 to 2500, 564 picked by [`pipeline/lichess_endings.py`](pipeline/lichess_endings.py) and 287 kept by the build, a mate only when Stockfish finds that mate with that one first move and a win only when the solution's first move keeps it. A game from one follows the real game's replies while you follow its solution, and is solved once the solution's moves are played; then one line says what the position was about (zugzwang, a skewer, the pawn that gets through).

<img src="docs/img/endings-show.png" alt="Show me how on a king and pawn ending: a green arrow on the board shows the king's step; the card says Show me how, Queen the pawn, 0 moves, par 8, King steps aside, Take the opposition: now their king has to give way, and a Play it button" width="100%">

**Show me how** plays the position's line on the same board: the green arrow shows each move, one line says why it is played, **Play it** makes it for you, and the other side answers by itself. Against a lone king the squares it can still reach are tinted and counted. The queen and rook mates play the quickest mate by the exact table, the method breaking the ties (shrink the box, else bring the king), so the line is par; king and pawn plays the quickest promotion, each move tagged by what it does (take the opposition, step onto a key square, push where the king guards); a lone king against two pieces plays Stockfish's line; positions from real games play their solution; the rest play the engine's move each turn and say what the board shows it does. **Try it yourself** starts the game. Nothing is recorded. It is there before a game and after one that wasn't clean, never during one.

**The manual.** Every kind's idea is written as a manual: the plan, each step on its own board with arrows, and what to watch for. The queen mate runs to seven pictures (the plan, a knight's jump away, follow the king, stop at two squares, bring your king, mate, the stalemate trap), the rook mate to six, two bishops to seven (the plan and a picture for each step of the mate), king and pawn to five (the goal, the key squares, take the opposition, step round, then the pawn), and the defence, the edge pawn, triangulation, the Réti, the Lucena and the Philidor each to two to four.

**The positions.** The named mates start from one to three positions per pattern, each a mate with one quickest first move; the build turns each around (mirrored, and with the colours swapped) and adds pawns away from the king, and keeps a position only when Stockfish still finds that one first move. The other endings are drawn at random from fixed seeds and kept only when the tables or Stockfish agree on the result and some moves throw it away; for the ones to hold, a shallow search like the page's must agree with a deep one about every move. Every green arrow in an idea is checked to keep what the position has.

**The judges.** King and queen, king and rook, and king and pawn against a lone king are judged by exact tables, worked out backwards from every mate by [`pipeline/endtables.mjs`](pipeline/endtables.mjs) (about 300 KB packed, and every value checked against python-chess's rules by [`pipeline/check_tables.py`](pipeline/check_tables.py)). Against a lone king with two pieces, only a stalemate or a piece left to be taken throws the win away. Everything else is judged by Stockfish in the browser, which also plays the other side.

<img src="docs/img/endings-course.png" alt="A unit of the endings course: King and pawn: win it, unit 3 of 8, its third picture, Take the opposition, a board with a green arrow for the king's step and a red one for the pawn push, three short lines under it, and the unit's two steps: Step by step with its three steps, each with Your turn beside it, then Win them alone, the whole win first" width="100%">

**The endings course** is on the Home tab with the openings (under them, or beside them on a wide screen): one page, no switch between two courses. It is eight units, the same for every playbook, each at the player's level, and every one is taught a step at a time (below):

1. **The queen mate:** a knight's jump away, bring your king, mate.
2. **The rook mate:** the box, rook and king take turns, mate on the edge.
3. **King and pawn: win it.** Your king goes first, facing theirs and going round it; now the pawn; guard the last square.
4. **King and pawn: hold it.** The same ending from the other side, with your king alone: face their king, straight back, the last row, to the stalemate.
5. **The Lucena position:** send their king away and ready the rook, then walk out and block the check (the bridge).
6. **The Philidor position:** your rook on the third row, and when the pawn steps up, to the far end to check from behind.
7. **Two bishops:** to the middle, up the board, round to the corner side, into the corner, wait, check, mate.
8. **Bishop and knight:** build the wall, walk your king to its post, out of the dark corner, their king runs for the middle, back to the edge, if it turns back instead, the W again, mate in the light corner.

There were eighteen. Ten of them were a row of pictures, sometimes one line to click through, and a quiz (the named mates in three units, pawn races, passed pawns, the other rook, minor-piece and queen endings, triangulation, and two made of single moves from my games: the back rank, and checks, forks and skewers), and they read as filling space. They are out of the course. Nothing was thrown away: every one of those kinds is in the **Endings** tab with its pictures under **The idea** and its positions to win at your level, and a checkpoint passed in a unit that is gone keeps its points. What a hand-built playbook adds is small and is its player's alone: the line under four of the titles says which games put the unit there, and the rook mate has one more picture and one more question, from the game where a rook check beside the king was mate and the check played lost a rook.

After the opening course is finished, one or two endings units are also among the library's picks under **Also for you**, chosen by what got away: the units whose endings slipped most when you tried them (for the hand-built playbook, the endings its own games came down to first), each with a few words on why it is there.

A unit is its pictures (on its page to look at; they are not a step), its steps, and then **Win them alone** (**Hold them alone** for a draw): three endings won or held without a slip and without a hint, with no arrow. The first is the unit's whole line from its start; the other two are positions of its kinds near your level, a different kind each time where it has more than one, never one already won. A slip is taken back with the answer that punishes it, as anywhere, and the game goes on; it just doesn't count. Each one is ticked off on the unit's page, and the third passes the unit. An ending of the unit's kinds won alone in the Endings tab counts too.

There is no checkpoint any more. Its questions were the steps' own positions again, or a move with nothing to find, so it said little that the steps had not; an ending won alone, with nobody pointing at the move, is the test. A checkpoint passed back when the course had one still counts.

**An ending to win is about its method.** A Lucena position was once won by taking the other side's rook, left where it could be taken, which taught nothing about the Lucena. So the rook endings to win (the Lucena, the king cut off) and to hold (the Philidor) start with nothing to take on either side and no piece left where it can be taken for less than it is worth, and for the two to win, Stockfish's line takes nothing in its first eight moves; the pawn endings to hold start with no capture. The build throws out every position that fails.

<img src="docs/img/endings-steps.png" alt="Step 2 of the two bishops mate, March up the board: the board shows the bishops side by side with the squares the other king can still reach tinted; the card names the move, gives its reason, the count of squares the king can reach, and the step's rule" width="100%">

**An ending, a step at a time.** One line to play along and then an ending to win alone is how the mates were first taught, and it left too much out: the line showed good moves without the method behind them. The four mates were the first to be taught as their method, and the pawn and rook endings follow them: every unit of the course is now built this way.

- **The steps.** The whole ending is one line, written by hand and cut into its steps: three for the queen, three for the rook, three to win king and pawn and three to hold it, two for the Lucena bridge, two for the Philidor defence, five for two bishops and eight for bishop and knight (one of them a side line: the other thing their king can do when the knight drops back). A step of one move was merged into the next, so every step but a unit's first has three moves of yours or more.
- **A step** is its name, its rule in a sentence or two, and its moves to play along. Every move has a reason written for that move (*The second one steps up and they are side by side again, a row higher. Their king is down to six squares.*), not a label picked from a list.
- **Then your turn.** Straight after a step's line comes **Your turn**: the same step from where it starts, played alone with no arrow, the other side answering as in the line. A short step starts a little earlier in the line, so it is always at least three moves of yours (a unit's first step is as long as it is). After each move of yours its reason is there to read, then their reply. A wrong move is answered with what it runs into (*Black: king takes the queen. That lets it go.*, *Their king gets out of the box: a slower mate.*) and taken back; the second on the same move shows the arrow. The step counts once it is played without a hint. One question after each step, which was how it worked before, was one move with the arrow just gone; the steps are now practised the way they will be played.
- **The whole line, alone.** After the steps, the unit's last step opens with the whole line from its start (**The whole mate, alone**, **The whole win, alone**, **The whole draw, alone**), with no arrow and no step named: every step at once, from memory. **Show me how** on it plays the line the steps taught, with the reasons written for them. A draw is held from the lone king's side or the rook's, so the board is turned.
<img src="docs/img/endings-hold.png" alt="Step 3 of King and pawn: hold it, The last row: the board is turned to the lone black king, a green arrow shows its step to face the white king beside the pawn, and the card gives the move, its reason and the step's rule" width="100%">

<img src="docs/img/endings-alone.png" alt="Step 4 of bishop and knight played alone, It runs for the middle: no arrow on the board; the card says Step 4 of 8, your turn, two of four moves, the rule and the reason for the last move with a tick, why their king went where it went, and the first hint: Knight up: move your knight, with the step's rule, and the button Show the move" width="100%">

<img src="docs/img/endings-bn.png" alt="Step 1 of bishop and knight, Build the wall, at its last move: a green arrow takes the bishop to its square in front of the knight, the four squares of the wall are ringed in red, and the squares their king can step to are tinted; the card says Their king: It comes forward again the moment it can, then The wall as the move's headline with its reason, Their king can step to 5 squares, and the step's rule" width="100%">

**Bishop and knight, as a method.** This is the one mate that can't be found at the board, and it was taught as a line of good moves: their king walked into the corner by itself, waiting moves and long king moves came with no reason, and nothing said what to do if their king did something else. It is written again as rules, each with a name:

1. **King first, knight beside it.** Your king to the middle, the knight out beside it on a square of your bishop's colour.
2. **The wall.** The bishop diagonally in front of the knight: four squares in a row that their king can't cross.
3. **To the post.** Your king walks round the wall to its post, two steps diagonally from the corner their king runs to. Face to face with their move, their king gives way.
4. **Check it out of the corner**, with the knight from the square in front of your king, then **shut the door** with the bishop (after a **pass** if their king hasn't stepped yet).
5. **The knight's W:** drop back, up with check, drop back, up with check, your king **stepping across** each time, the bishop checking from behind when their king turns back.
6. **If it runs** when the knight drops back: king across, knight up, bishop round in front. A net in three moves, then back to the edge.
7. **Two squares in the corner:** the knight checks when their king stands beside the corner, never when it is in it.

- **Their king defends as well as it can.** The line is 31 moves, and at every one of them their king plays a longest defence by the exact table for this ending (the build stops on a move that isn't: `defence='longest'`). It stays in the middle while it can, heads for the corner your bishop can't check, and runs for the open board when the knight drops back. The quickest mate from the start is 28 moves; the line gives three of them away for the sake of the wall and the two passes, which are what a person can remember.
- **Every move says what it is.** The name of its rule is the move's headline, with the reason under it. Over it, **Their king** says why the other side went where it went: *Its only square.*, or *Toward the dark corner. The other way it would be mated five moves sooner.* (The build checks both kinds of claim against the table.) The squares a move takes from their king are ringed on the board, a blue arrow shows the move it prepares, and the squares their king can step to are tinted and counted.
- **The other branch is a step of its own.** When the knight drops back their king has two squares. The line follows the better defence (it runs), and **If it turns back instead** teaches the other from the same position, ending where the main line picks up again.
- **Played alone,** a step's reasons come without the pictures, and a slip names the rule the move should have followed (*The rule here: check.*); a hint names the rule and the piece. The whole line alone is answered with the line's own defence while you follow it.
- A player who had passed the unit as it was keeps it passed.

- **A move that is as good** is not called wrong. When a step is played alone, a move that mates as fast (within a move), or also wins, or also holds, is no slip: *That works too. Here is the step's move*, and the step's own move is played in its place, so the line the step teaches goes on.
- **Hints.** **Hint** says which piece to move and the step's rule; a second press shows the move. Use them as often as you like: a step played with one is marked *Played with a hint* and counts once it is played again without, and so does an ending to win alone.
- **The cage.** The squares their king can still reach are tinted on the board and counted beside it, in the steps' lines and in **Show me how**. When a step is played alone, and in a game of your own, **Show their king's squares** turns it on. (Bishop and knight shows the squares their king can step to now in its place: a knight shuts no lines, so the squares it could walk to in the end say little there.)

Every move of yours in those lines is checked before it is taught. In the mates it is checked against exact tables: it keeps the mate, leaves no stalemate and leaves no piece to be taken. In king and pawn it is checked against the king and pawn table (it keeps the win, or the draw), and in the two rook endings by Stockfish (the win kept, the draw kept). The build judges every other legal move at every move of yours in a step the same way, so a step played alone answers at once, with no engine in the page. For two pieces the tables are made by [`pipeline/endtables4.mjs`](pipeline/endtables4.mjs) (two bishops, bishop and knight, two rooks: worked out backwards from every mate, 33 MB each, so they are made where the build runs and not committed; their longest mates, 19 and 33 moves, are the known ones). [`pipeline/method.py`](pipeline/method.py) reads them, and the build keeps what it worked out in its cache, so a rebuild needs neither. The page's cage and the build's are held to each other by `node tests/cage_check.mjs`.

### Mini games: see the board without looking at it

<img src="docs/img/mini.png" alt="The Mini games tab: Play as White, Black or Both over three cards, Light or dark?, Find the square and Follow the piece, each with a picture of the game, its level as one, two or three pips, a line on what it asks, the best score and Play" width="100%">

A strong player knows what colour a square is without looking, where a square is from either side of the board, and where a piece can go from a square nobody is showing them. That is what playing blindfold is made of, and it is trained apart from any opening: the **Mini games** tab is three short games for it, each a little harder than the last, open to everyone, a new visitor included (they need no book). None of them is a puzzle: nothing asks for the best move.

Every game is one stage. Over the board: whose side you are seeing it from, the thing asked in large type on a dark plate, and the score. The clock is a rail along the top edge of the board, and the strip under the board is the colour of the side that sits there. The clock waits for your first answer (no countdown, no Start), a miss costs three seconds and a moment in which the truth shows, and the things you miss come back more often.

**Light or dark?** A square is named and the answer is its colour: the two answers are the two colours, or the arrow keys (**←** or **L**, **→** or **D**). The board has gone blank, every square the same tone, so nothing on it gives the answer away; the square just answered shows in its own colour where it stands, ringed green or red, and is gone at the next answer.

<img src="docs/img/mini-colours.png" alt="Light or dark? in play: the square to answer on a dark plate over a board whose squares have all gone the same tone, the last square answered shown in its own colour with a green ring, the clock as a rail along the board's top edge, the score beside the plate and the two answers, Light and Dark, in the board's own two colours" width="100%">

**Find the square.** A square is named and the answer is a tap on it, on a board with no letters and no numbers down its edges. A miss names the square you tapped and rings the one that was asked, so each miss is a correction and not only a lost three seconds. From Black's side it is a different skill, which is why it is played from both.

<img src="docs/img/mini-find.png" alt="Find the square from Black's side after a miss: the square tapped ringed in red with its name, the square that was asked ringed in green dashes, the side named beside the question and the strip under the board in Black's colour" width="100%">

**Follow the piece** is the harder one. One piece stands on the board and a square is named: can it go there in one move? **Yes** or **No** (**←** or **Y**, **→** or **N**). If it can, it goes there, so the piece travels and the next question starts from where it landed. Three right in a row and **it goes dark**: the piece is no longer drawn, the board dims, and you follow it in your head, each answer worth two. A miss puts the lights back on, with the piece, the squares it could have gone to and the square that was asked. A new piece comes every six questions (a rook or a bishop to start with, then knights and queens too), shown once before it can go dark again. The squares asked are as often ones it can reach as not, and the ones it can't are mostly near misses: the square beside the rook's line, the diagonal of the other colour.

<img src="docs/img/mini-follow.png" alt="Follow the piece in the dark: the plate shows a piece, an arrow and the square asked with a times-two mark, the board is dimmed with no piece on it, the run of right answers is a flame beside the score, and the answers are Yes and No" width="100%">

**Play as** is one setting for all three, on the tab's page and in every game's panel: **White**, **Black** or **Both**. With **Both**, the default, a run starts from the other side than your last one, and the board turns while you play: every six squares, or with each new piece. A turn is one spin of the board with the clock stopped; the side is named beside the question and the strip under the board changes colour, so it is never a surprise. (Light or dark? keeps taking answers through a turn: a square's colour is the same from either side.)

**At the end** the board says what you missed, the plate holds the score (**New best** when it is), and the panel has the run as a row of dots, how many you missed and which, your longest run of right answers, what you miss most over time (the squares as a small map of the board; for the piece game a bar a piece) and the next badge. **Play again** is one tap, or Enter. **How to see it** is folded in each panel for whoever wants the trick: the corner by White's left hand is dark and a step flips the colour; a rook keeps its letter or its number; a knight always lands on the other colour.

<img src="docs/img/mini-end.png" alt="The end of a run of Follow the piece: 15 points on the plate and New best beside it, the tiles for the points, the misses and the longest run, the run as a row of dots with the double answers ringed and the one miss in red, the piece that was missed, a bar for each piece and the next badge, with Play again under the board" width="100%">

A run that scores ten or more earns a few points toward the level, and each game has three badges from its best run (the last of them **Eagle eye**, **Board in your head** and **Blindfold**). The best, the runs, what you miss and the side you play from are kept with the rest of the progress, so they follow you to every device. A run left half-way is dropped: nothing waits, and there is no rating to lose. More games for the same skill (the squares between two pieces, two pieces followed at once, a position remembered) have a place on the same page.

### Your games: a dashboard of every game

<img src="docs/img/games.png" alt="Your games, the Overview: the account and a Check now button, the range (all time, 12 months, 3 months), three tiles (games with a won, drawn and lost bar, the score with what it means, moves in the book), the coach's read with three cards, and beside it the ratings (a tile each for bullet, blitz and rapid with its number, its best and a small line, the one picked drawn month by month under them) and the games a month" width="100%">

Your games is a dashboard. It opens on the **Overview**: every game the account has played, in numbers. Three tiles on top: the games with a bar for won, drawn and lost; the score (your share of the points: a win counts 1, a draw ½); how many moves the games stay in the book and how often you are the first to leave it. Then the coach's read, the ratings and the games played each month (a bar opens that month's recap). **All time**, **12 months** and **3 months** narrow all of it.

**The ratings** are a card of their own: a tile for each time control the account is rated in (bullet, blitz, rapid; classical on Lichess), each with the rating now, its best and its line through the months along the foot of the tile. The one played most is drawn as a chart under the tiles, and a tap on another tile draws that one. The openings are read from the blitz, rapid and classical games. Bullet is too fast to read an opening from, so its games are never analysed: only the rating each one left is kept, and under bullet's chart the card says *not read for openings*. chess.com's months hold every game with the rating it left, so a month keeps its ratings as it is read (an account whose history was read before this gets one light pass over its months, for the ratings alone); Lichess gives its whole rating history in one answer. The recap's rating tile names the month's other ratings under it.

<img src="docs/img/parts.png" alt="The parts under the coach's read, two columns of cards: Results (your colour, your opponent's rating, how long the game went, how the games were won and lost) and The clock (where your time goes as three bars split into opening, middlegame and endgame, seconds a move against your opponents', short of time, the clocks after move 25); every table has the columns Games and share, Won drawn lost, and Score" width="100%">

Under it, seven parts, each a card with one sentence on top saying what stands out (*You score 72% when they are rated 150 or more under you, and 47% when your ratings are within 50*), folded on a phone so the seven sentences come first:

| Part | What it splits your games by |
| --- | --- |
| **Results** | your colour, the time control, your opponent's rating against yours (five bands), how long the game went, how the games were won and lost (checkmate, resignation, time, abandoned, and the draws by why), your best win |
| **Your style** | the middle at move 12 (open or closed), your castling, both kings (same side, opposite sides, only one, neither), when you castled, the queens (off by move 20, later, never), the pieces left at move 20 (few trades or many), material in the first 15 moves (a gambit, a pawn won, level), pawns storming a king, the bishop pair |
| **The phases** | where the game ended (opening, middlegame, endgame, divided the way lichess divides them), the endgame it came to (kings and pawns, rooks, bishops and knights, queens, the mixed ones), when the middlegame and the endgame start |
| **The clock** | where your time goes (your moves, your time and their time split by phase), seconds a move by phase against your opponents', short of time (under a tenth of your starting time), the clocks after move 25, how fast you play in your book and on the first move out of it, the clock left at the end, long thinks |
| **Material** | the material story (a piece up, a piece down, both, never a piece apart), who dropped material first, material dropped per ten games in each phase, yours against theirs |
| **When you play** | time of day and day of the week (a tile each with the score and the games), game of the session, the game before (a win, a draw, a loss, two losses in a row), your longest streaks and the one you're on |
| **Your moves** | what you move (your moves by piece), checks and captures a game against your opponents', the checkmates you gave and got by piece, when you castle, how long your wins and losses take, chess.com's accuracy for the games you had it review |

Every table splits all your games one way, so its rows add up to them and the shares to 100%: each row has the games and their share of all, won · drawn · lost as one bar with the numbers beside it, and the score, green or red when it stands eight points or more from your average over ten games or more (a row of fewer games is greyed). Material is counted 1, 3, 3, 5, 9 once the position is quiet (the next move takes nothing), so an exchange is not a drop and a capture taken back two moves later doesn't count. The clock is read from the clock chess.com and Lichess keep on every move. All of it is plain counting over the moves and the clock ([`app/insight.js`](app/insight.js)), no engine.

On the website the whole history is read from the account once: the newest months first, then every month before them, one request a month, with the month being read named in the strip at the top. Each month is kept as a small summary with the progress (about 3 KB), so the numbers follow the account to every device and a later visit reads only what is new. The claude.ai copy can't reach chess.com, so there the page shows the games the book was built on and says where the history is read.

**The coach's read** is on top of the Overview: at most three cards, the worst first, each with the button for what to do about it. The biggest leak outside the openings (the one that costs most points in a hundred games) takes the second card.

| What the games show | What the card offers |
| --- | --- |
| An opening eight points or more under the rest of its colour, over eight games or more | **Train these lines**: the opening opens in Train, at its first position |
| Short of time in 15% of your games or more, scoring ten points less in them | **Train your book** (moves you know cost no time) |
| A kind of endgame ten points under your average, over eight games or more | the endings unit for it (**The Lucena position**, **King and pawn: win it**) or the Endings tab |
| A piece up and never a piece down, but scoring 78% or less | **Practise endings** |
| Ten points under your average right after two losses in a row, or at one time of day | a word on it (and **Today's five** instead of the next game) |
| An opening twelve points or more under the rest and at 42% or less, over twelve games or more, where the library has another line against it | **Try the other line**, with **Train this one** beside it |
| Ten points better when the middle opens up than when it stays shut (or the other way round), with an opening in your book that goes against that and one in the library that doesn't | **Try that line** |
| One lesson fifteen points under the rest, over five games or more | **Drill the line** |
| The position where your own move leaves the book most | its lesson |
| The opening that goes best | its page |

The switch is never one tap: the button opens Advanced settings with the line picked and the username to type, as for every switch of system. A line just switched to is not judged on the games played before it: its row keeps the opening's whole record and says since when the line is new, and the coach waits for games played with it.

<img src="docs/img/openings.png" alt="Your games, Openings: a row for each of White's openings with its little board, the games, the won and lost bar, the score in green or red, and the lines known; then the lines to work on, each with a Drill button" width="100%">

**Openings** is one row an opening, White's and then Black's, the ones met most first, under the names of the columns: the board with the move that defines it and your answer as a green arrow, the games, the bar, the score (green or red when it stands eight points over or under that colour's average) and a bar for how many of its lines you play from memory. A row opens the opening's page. Under the rows come **Lines to work on**, the lessons that cost most points, each with a **Drill** button, and **Where you leave your book**, the positions where your own move left the book most often, each with a way into its lesson.

**Games** opens with the last three games, reviewed ([above](#your-last-three-games-review-and-drill)), and keeps the rest a fold each. **Shots you missed** are four patterns that cost games, each opening a set of the real positions to practise. **Reviewed games** are the most instructive games as a list; each opens at the key moment, with the story in plain words, the better continuation and the lesson that fixes the problem. A personal playbook has its recent games there instead.

<img src="docs/img/puzzle.png" alt="A missed shot from a real game set as a puzzle: Black to move, find the best move" width="100%">

**Missed shots** are positions from the games where one move won and a different one was played. They were found by scanning every game with Stockfish and then picked by hand.

### Monthly recap: how the month went

<img src="docs/img/recap.png" alt="The monthly recap: the account and when it was last checked with a Check now button, the month with arrows to the months around it, four numbers beside the month before, the rating through the month, what changed since the month before, and each opening met with its games, time in the book and lines drilled" width="100%">

**Monthly recap**, the last part of Your games, takes one month out of the same history and reads it closely. It reads the month's games straight from the chess.com account the playbook belongs to (a personal playbook uses the chess.com or Lichess account it was built from) and sets the month beside the one before: games and score, the rating at the end of the month and how far it moved, how many moves the games stayed in the book, and the rating through the month day by day. Below that come the changes that matter in plain sentences (the score, each colour, time in the book, how often you were the first to leave it, quick losses, losses on time, any opening whose score moved a lot), then each opening met that month with its games, its time in the book against the month before and the lines drilled from it that month, so practice and results sit side by side. Highlights (the best win and the game that stayed in the book longest, each linked to the game) and the position where you left the book most close the month, and a table puts the months next to each other.

The games are checked when the app opens and when Your games opens, at most every six hours (**Check now** reads them at once), and the strip at the top says when they were last read and when the next check is. The month before is read once more after it ends, so its recap is final. When a month is over, the coach says its recap is ready and the switch carries a dot until it is opened. Each month is a small summary kept with the progress, so it follows the account to every device. The claude.ai copy can't reach chess.com, so there the part points to the website, where the recaps are made.

### Each opening at a glance

<img src="docs/img/glance.png" alt="The Italian at a glance: one card per decision, the opponent's move highlighted and the answer drawn as a green arrow, with the rule in a few words" width="100%">

Every opening's page has a switch between its lessons and the opening **at a glance**: one card per decision, the opponent's move highlighted, your answer as the green arrow and the rule in a few words. Tap a card to open that position in its lesson. Together the cards are what used to be the cheat sheet, now kept with the opening they belong to.

### Material, movement and sound

<img src="docs/img/settings.png" alt="Settings: appearance, text size, board colour, the letters on the board, piece animations with six kinds and a small preview board, sounds with three themes and a Hear it button, and the coach" width="50%">

Two thin rows sit above and below every big board (a lesson, a drill, a Sandbox game, the explore board): the pieces each side has taken, and **+3** or whatever the lead is on the side that is ahead.

How a piece slides is a setting. **Piece animations** has six kinds: slow, medium (the default), fast, natural (the piece is lifted, with its shadow under it, and a longer move takes longer), arcade (it leaves after-images, runs past its square and settles back with a ring and a burst of sparks) and dynamic (the piece arcs and tilts as it travels and lands with a squash and a ring; a capture shakes the board). A small board beside them plays the one picked, a capture every second time, and the switch turns sliding off. **Sounds** has a switch, three themes (soft, the default, then wood and arcade) and **Hear it**: a move, a capture, castling and a check each have their own, a wrong move in a drill buzzes, a clean line chimes, and the shop has its own for a buy and a crate. Every sound is made in the browser, sample by sample, so there are no files to load, and every sound in every theme is levelled to the same loudness. Nobody is asked about either when they start: both come with a default and follow the player to every device.

**Advanced settings**, folded at the bottom of Settings, holds what shouldn't happen by accident: switching a system, and **Reset account**. Each asks for your username. A reset clears the lines, the streak, the badges, the level and the locker on every device, keeps the settings, and lands on the welcome screen with two choices: use the same chess account again, or link another.

### Drawing on the board

<img src="docs/img/draw.png" alt="A lesson's board with an orange arrow, a green arrow drawn with Shift and two squares marked red" width="70%">

Every big board (a lesson, a drill, a practice game, an ending, Train, the explore board) takes the right mouse button the way chess.com's and lichess's do. **Drag** from one square to another and an arrow follows the pointer; let go and it stays. **Click** a square and it is marked. Arrows are orange and squares red; hold **Shift** for green, **Alt** for blue. The same arrow or square again takes it off, and a click with the left button on the board clears it all, as does the next position: what is drawn stays while the board shows the same position, even when the page is drawn again around it. The right button never picks up a piece, the browser's menu doesn't open over a board, and on a Mac a Ctrl-click is a right click. A touch screen has no right button, so on a phone nothing is drawn.

### Getting around: the way back, and where a page lands

**The way back is always on the screen, and it says where it goes.** A page that was opened from another one (a unit, a lesson, an opening's page, a line being drilled) has a bar at its top with the way back: an arrow on its tile and the name of the place, **Home**, **The Slav setup**, **Your games**. The bar stays at the top of the screen while the page scrolls under it, so the button is never out of reach.

<img src="docs/img/wayback.png" alt="The board with the engine, opened from a finished practice game: the sidebar on the left with Level, Day streak and Settings as rows at its foot, the board, and over the panel beside it one wide button, Back to your game, with the engine's best moves under it" width="100%">

On a page that is a board and its panel with nothing else (a Sandbox game, the board with the engine) the way back is not a small button in the top left corner: it is a bar over the panel, as wide as the panel, **Leave the game** or **Back to your game** (**Back to the lesson**, **Back to the drill**: wherever the board was opened from), and it stays there while the panel scrolls. On a phone it is the first thing on the page, the width of the screen. A drill, a Train session and a unit's step have it over the panel too, so their board starts at the top of the screen.

**The board's column always fits the screen.** Where the panel sits beside the board (981 pixels wide and up), the board is sized so that it and everything in its column (the rows of taken pieces over and under it, the steps and the engine's word under it) are on the screen at once, with nothing cut off at the foot and no gap over the board: only the panel beside it scrolls. It is measured when a page or a game is drawn and when the window changes size, never in the middle of a game.

**The browser's own Back does the same thing.** On the website, Back (the browser's button, a phone's swipe from the edge or its back button, a mouse's side button) goes up one level, exactly as the page's own button does: from a lesson to its unit, from the unit to Home. It leaves a Sandbox game for the Sandbox's menu, closes Settings or the account sheet when one is open, and from another tab's first page it goes Home. Only from Home does it leave the site. A link straight to a lesson is the exception: Back from there returns to wherever the link was followed from.

**A page lands where you expect it.** A new place opens at its top, at once (it used to open wherever the last page had been scrolled to and then slide up). The way back returns to where the page was left: open the ninth unit from Home, come back, and Home is at the ninth unit, not at its top. Inside a page nothing scrolls unless what you asked for is off the screen, and then only far enough to show it: when a game starts or ends the board stays put and the button that leads on comes into view.

<img src="docs/img/touch.png" alt="Two phone screens of a practice game: a pawn held by a finger, drawn larger on its own square; and the same pawn on its way, riding just above the finger with a soft round disc on the square it will land on" width="70%">

**A piece under a finger.** On a touch screen a finger covers the piece it holds and the square it is over. So a piece that is held grows (by a little more than half: larger was too much), and once it moves it rides just above the finger, with a soft disc on the square the finger is over: the square it will land on. It shows over the board's own edge when it has to. Under a mouse a piece is carried at the pointer as before, and a tap on a piece and then on a square works everywhere.

**Everything answers a tap.** Buttons, chips, tiles and rows give a little when pressed, a new page fades in over a sixth of a second, and hover styles apply only where there is a pointer that hovers, so on a touch screen nothing stays lit after it was tapped.

### One look for the small things

Buttons, chips, switches, counters and boxes are built from one small set of parts: four corner sizes (a tag, a control, a card, a sheet), one height for a button and one for a small one, a number in the display face with its word beside it in the text face, and a picture on a rounded tile wherever a box leads with one (the same tile as in the sidebar). There are two typefaces, Barlow and Barlow Condensed; small counters are set in Barlow with figures of equal width. The streak is the example: the chip in the header, the Today card and the profile show the same flame, number and week row, the profile's streak and level boxes are laid out the same way, and a streak of zero is the flame's outline, not a grey blob.

### Help, and what each button does

<img src="docs/img/help.png" alt="The Help sheet: a search box, Take the tour again and Keyboard shortcuts, then the questions under Getting started and On the board, with What do the arrows mean? opened to four lines, each with a small arrow in its colour" width="70%">

**Help** is the **?** beside Settings and the account, and the **?** key opens it from anywhere but a text field, as on lichess. It is laid out the way the help pages of chess.com and lichess are: a search, then short answers by subject (getting started, on the board, learning your book, streaks, levels, ratings and the shop, mini games, your games, the account and devices), each folded until it is opened, then the keys the boards answer to (not on a touch screen, which has no keys). An answer is a few short lines, with the app's own pictures where they help: the four colours of arrow, the marks on the moves. **Take the tour again** is at the top. On the narrowest phones, where the corner has no room for it, Help is the first row of Settings.

**Every button says what it does.** Hold the pointer over a button with no words of its own (the steps under a board, **Flip the board**, Settings, Help, the level and the streak, a close button) and a small dark label comes up over it, with its key where it has one. The same label shows when a button is reached with the keyboard. A touch screen has no labels: there a hover would stick to the last thing tapped.

### On a phone, and as an app

<img src="docs/img/phones.png" alt="Three phone screens: the Train tab with a twelve-day streak on hold, the button Recover your streak and the coach's reminder, over the bar of seven tabs; a Slav lesson in dark mode, the board under the lesson's name with no header and no tabs; and the openings in Your games, over the bar of tabs" width="100%">

On a phone the page is one column and the seven tabs are a bar along the bottom of the screen, under the thumb: a picture and a name each, the one in view on a soft pill, the **!** on Train until today's five are done. Three layouts were built and measured before this one was kept: the bar, a menu in the header and a floating dock of pictures alone. The menu left the most room but put every tab two taps away and out of sight; the dock's pictures needed their names. The bar puts the board 54 points higher on the screen than the old row of tabs did. Under 375 points wide the names are set a little smaller, so all seven fit. Wider than a phone, the tabs stay in the header.

The bar does not move. On a phone the document itself never scrolls: the page scrolls inside the app, so a browser's own bars never slide in and out and nothing bounces past the ends, and there is nothing for the bar or the coach to slide with. The page does not zoom either (no pinch, no double tap, and text fields are large enough that a phone does not zoom in on them by itself): a zoomed page left the boards and the bar half off the screen. And everything that is tapped is sized for a thumb: buttons and chips 40 to 46 points tall, the steps under a board wider, the switches between the parts of a page (Daily shop | Locker, the parts of Your games) a full row across the screen.

The rest of the layout follows the width. The buttons that lead on (**Play**, **Drill this line**, **Start with the idea**) run the width of their card, one alone or two as halves. A game under way is the board and then its panel, with nothing between them. An opening's page has no row of the other openings (Your games, one tap back, lists them), so the board is on the first screen, and a lesson with many lines shows eight of them with the rest behind **N more** (on any screen). Nothing on a phone swipes sideways: a list that does not fit wraps, folds or goes. The page ends with one small line, in the middle and at the bottom of the screen even when the page is shorter than the screen.

A unit on a phone has one way on. There are no arrows to the units either side (Home lists them all), and only the step that is next is laid open: the others are their name and their count, and a tap opens one. On Home, the unit that is next is its board, its name and its button.

<img src="docs/img/phone-board.png" alt="Three phone screens of one practice game, none with a header or a bar of tabs. The first: Leave the game across the top, the board with a red and a green arrow, and under it the coach's verdict with a Why button beside it and Your turn again, play the green arrow. The second: the finished game, with two step buttons, 1 slip and a Next game button in one row under the board. The third: the game stepped back to the slip, both moves as arrows and the coach's word again" width="100%">

**A board in play is the whole screen.** A game, a line, an ending, a practice set, a lesson and the board with the engine have no header and no bar of tabs on a phone: the way back (**Leave the game**, **Back to the menu**, the unit, the lesson) is the first thing on the screen, the board is under it, and what is said about the move fits under the board. The board runs from one edge of the screen to the other, as in chess.com's app: a bigger board, and the squares further apart under the thumb. The tabs are one tap back.

**And the page stays where it is.** Nothing scrolls the page while a board is on it: not a wrong move, not the end of a game. On every screen, phone or desktop, the board itself never moves by a pixel unless the player scrolls: not when the engine's card beside it grows or shrinks, not when the coach's word on a slip comes and goes, not at a step back through a finished game. A step back to a position the engine has read shows its answer at once, and the positions either side are read ahead while the board is looked at. What is further down says so where the eyes already are (**Why** beside a verdict, a pill at the bottom of the screen when there is no room for that), and goes there when it is tapped. When a game or a line ends, the row under the board is the two step arrows, the result and the button that leads on (**Next game**, **Next line**), so the next game is one tap away with the board still in view; the report is under it for whoever scrolls.

A few things a phone does not need are not on it: the next game's settings during a game (they are on the menu), the bar beside a board that showed the engine's number as a height (its word under the board says it), the lesson's tags over its name, and the coach's picture when the coach has nothing to say (alone, it covered the button under it). A line drill's panel starts with the opening's name and the word on the last moves, Play along with the move to make and why, a lesson with the word on the move straight under the steps.

The website **installs as an app**. On an iPhone: open it in Safari, tap **Share**, then **Add to Home Screen**. It then opens full screen from its own icon, with no browser bars. Chrome and Edge offer **Install** (Settings has the button, and the steps for an iPhone). From the first visit on, the app works without a connection: the page, the engine and the fonts are kept on the device, progress is saved there as always, and it syncs with the account when the connection is back. An installed app keeps its own storage on an iPhone, so sign in inside it once to bring your progress along.

## The repertoires

### White: 1.e4, built around the Italian

| Chapter | When Black plays | Games | Record | The plan in one line |
| --- | --- | ---: | :---: | --- |
| **The Italian** | 1…e5 2…Nc6 | 14 | 8–6 | Bishop aimed at f7. Against …Bc5, play c3 and d4 (the Møller attack and four traps). Against the Two Knights, Ng5 (the Fried Liver and the main line). Rebuilt from my coach's study. |
| **Philidor & Petrov** | 1…e5 without …Nc6 | 11 | 7–4 | Take the center, then look at f7. Covers the copycat trap in the Petrov and the queen fork against the Philidor. |
| **Caro-Kann** | 1…c6 | 13 | 8–5 | Chase the bishop with the h-pawn, trade it off, castle long. If Black offers a knight trade, take it. |
| **Sicilian** | 1…c5 | 12 | 7–5 | The small c-pawn move, then d4. Whenever Black's knight is in reach of your d-pawn, push the pawn at it. |
| **Scandinavian** | 1…d5 | 8 | 5–3 | Develop with tempo against the queen. Every queen move is another move ahead. |
| **Pirc & Modern** | 1…d6, 1…g6 | 8 | 6–2 | Line up queen and bishop, castle long, trade the fianchetto bishop, push the h-pawn. |
| **French** | 1…e6 | 6 | 4–2 | Advance: lock the center and support the pawn chain from behind. |
| **Rare first moves** | 1…Nc6, 1…Nf6, 1…b6 | 4 | 3–1 | Take the whole center, develop and castle, with the one trick to know for each. |

### White: the Queen's Gambit, beside the e-pawn

A second opening with White, added from **Your book** and held together with the e-pawn openings: a player switches on whichever is being worked on, and practice games open with either first move. It is one setup in one order (d-pawn, c-pawn, queen's knight, e-pawn one square, king's knight, bishop in front of the queen, castle, then the e-pawn again), built around five lines a coach gave move for move.

| Chapter | When Black plays | Lines | The plan in one line |
| --- | --- | ---: | --- |
| **The Slav** | 1…d5 2…c6 | 32 | When the light bishop comes out, trade the c-pawn for the d-pawn and bring the queen to the b-file: she hits two pawns at once. When it stays home, finish the setup and push the e-pawn a second time. Three of the coach's lines are here, and the Semi-Slav attack is a fourth. |
| **Queen's Gambit Accepted** | 1…d5 2…dxc4 | 46 | E-pawn one square, and the bishop takes the pawn back. If Black holds it with the b-pawn: a-pawn, trade, queen to the long diagonal with the rook at the end of it (the coach's fifth line). |
| **Queen's Gambit Declined** | 1…d5 2…e6, or 1…e6 | 42 | The same setup move for move. Against the pin, carry on; against the triangle of pawns, the e-pawn goes two squares as a gambit. |
| **Marshall Defense & gambits** | 2…Nf6, the Albin, the Chigorin, the Baltic, the Austrian | 56 | Take the d-pawn and chase what takes back. One quiet knight move and the e-pawn forks knight and bishop; castle into the e-pawn and the bishop takes the h-pawn with check. |
| **Indian Defenses** | 1…Nf6 | 39 | Three pawns abreast against the fianchetto; the setup around the pin in the Nimzo-Indian; push past the Benoni, take the Budapest pawn. |
| **Other replies to the d-pawn** | 1…e5, 1…f5, 1…g6, 1…d6, 1…c5, 1…b6, 1…Nc6 | 54 | The Englund's queen raid walks into a net, and the Dutch is met by the bishop at once: two natural ways to chase it end in mate on move five. |

**How the moves were chosen.** The coach's lines are kept exactly as given. Everywhere else your move is one a player can play, and the engine only says which moves are good enough: the setup's next move where it costs next to nothing; castling as soon as it is a good move; while the king is still in the middle, a piece coming out or a center pawn before anything else; otherwise the move club players make most among the good ones. When Black's light bishop leaves home, the queen goes to the b-pawn it left, in every line and not only the coach's. The traps are still there, where a natural move sets one: the queen on the long diagonal after the b-pawn guards the gambit pawn (half of those who guard it walk in), the bishop on f7 when Black takes one pawn too many (six in ten do), the bishop that dares the Dutch pawns forward (one in four chases it, and three in four of those are mated two moves later). Every line was then checked the usual way: no position has two answers, and the engine's check lists nothing new.

The first draft chose differently: of the moves within half a pawn of the engine's best, the one that scored highest against what club players answer. Where no move stood out that was the engine's own first choice, in two positions out of three, and the lines showed it: against the Old Benoni the a-pawn, the queen and the g-pawn were out before a single kingside piece, with the king in the middle of a closed position. The engine calls that +2; a club player loses it. The draft was sent back, and the pack was drafted again under the rule that now holds for every line of both books: your king gets castled, and nothing odd is played in front of it first ([`playable.py`](pipeline/playable.py)). Of its 269 lines, 176 castle inside the line (85 of 263 before) and none ends with the king in the middle while the queens are on (73 before).

### Black: 1…e5 against the e-pawn, one Slav setup against the d-pawn

| Chapter | When White plays | Games | Record | The plan in one line |
| --- | --- | ---: | :---: | --- |
| **The Italian** | 1.e4 e5 2.Nf3 Nc6 3.Bc4 | 14 | 9–5 | Giuoco Piano. Against c3 and d4: take, check, trade bishops, strike with …d5. Against the slow Italian, one setup every time, castling before the knight can jump at f7. |
| **Ruy Lopez** | 3.Bb5 | 7 | 5–2 | The knight hits the e-pawn, then the bishop goes to its Italian diagonal and you castle. Against the exchange, take back toward the center. |
| **Scotch & center gambits** | 2.d4 or 3.d4 | 9 | 3–6 | The bishop goes to c5 at once, as in the Italian. After a knight trade the queen comes to f6 with a threat on f2, the d-pawn takes back and you castle long. Against the Scotch Gambit the same bishop, then …d5; against the Danish and Göring, …d5 straight away; against the Center Game, kick the queen, pin and castle. |
| **Four Knights & Vienna** | 2.Nc3 or 3.Nc3 | 8 | 3–5 | Knights first, then the bishop to its usual diagonal: against the Spanish bishop that is the Ruy Lopez lesson, against the Italian bishop the Italian one. Against the Vienna bishop: knight out, …Bc5, …d6, and …h6 against the pin. Against the Vienna Gambit, leave the pawn, play …Bc5 and …d6, then the knight jumps at White's bishop. |
| **Early attacks** | 2.Qh5, 2.Qf3, 2.f4, 2.Bc4 | 6 | 3–3 | Against the queen: block f7, tuck the bishop beside the king, then castle or jump into the center. Against the King's Gambit, leave the pawn and play …Bc5, which stops White castling, then …d6, both knights out, and the knight jumps at White's bishop, the same move as against the Vienna Gambit. |
| **Queen's Gambit** | 1.d4 d5 2.c4 | 8 | 5–3 | The Slav: …c6, the light bishop out before …e6, trade it for White's, then always queen's knight, dark bishop to d6, castle. When White's bishop comes at your knight, the knight jumps to the middle and a queen check on the edge wins the bishop. |
| **London System** | 1.d4 d5 2.Bf4 | 5 | 2–3 | Copy the bishop, …e6, trade the light bishops, then offer the dark ones. The queen always takes back. |
| **Other d-pawn systems** | Colle, Torre, Veresov, Jobava, gambits | 11 | 5–5–1 | The same setup in the same order: bishop out before White's bishop and trade it. When White's queen takes back, …c6 comes before …e6, which shuts out a queen check that wins the b-pawn. When the knight is taken, take back with the e-pawn. |
| **Other first moves** | 1.c4, 1.Nf3, 1.g3, 1.e3 | 4 | 2–2 | …e5 against the c-pawn, and the Slav setup against 1.Nf3. |

72 of the 73 Black games fall into a chapter. The remaining one, an experiment with 1…b6, sits outside the book.

The named oddities are in both books too, each in the chapter where it belongs. For Black: the Halloween Gambit in the Four Knights; the Bongcloud, the Portuguese, the Alapin, the Tortoise, the Whale and Mengarini's Opening among White's second moves; the Kádas, the Ware, the Barnes, the Amar and the Sodium Attack among the first moves. For White: the Borg, the Barnes, the Ware, the Goldsmith, the Lemming, the Carr, the Hippopotamus and the Duras Gambit on move one, the Gunderam Defense and Gambit and five other odd second moves, and seven odd third moves in the Italian. 111 lines in all, drafted from the positions the books already answer, so a position that was known keeps its move.

**Gambits and replies that had no line.** The books already answered the gambits club players spring most (the Danish, the Göring, the Scotch Gambit, the King's Gambit, the Vienna Gambit, the Halloween, the Stafford, the Latvian, the Elephant, the Englund, the Smith-Morra, the Blackmar-Diemer, the Tennison, the Traxler). A scan of every book position against the Maia odds then found the replies that come up often and had nothing, and a second list added the named lines that are rare by the odds and cost a game the first time they are met. 166 side lines came out of it:

| Book | Named lines added | Frequent replies added |
| --- | --- | --- |
| **White** | In the Two Knights: the Fritz, the Ulvestad, the Kloss Gambit and the Colman. Elsewhere: the Philidor Gambit, the Albin-Blackburne, the Latvian's Greco and Fraser lines, the Maróczy Gambit in the Elephant, the Chiodini, the Portuguese and the Kloosterboer in the Scandinavian, the Anti-Alapin Gambit | 89, most of them in the Italian: the quiet third moves, five more answers in the Blackburne Shilling, the bishop that steps back, and the Two Knights worked through turn by turn (35 lines: every reply with real odds in the Fried Liver, the knight to the rim, the Traxler, the Fritz, the Ulvestad and the early queen and pawn moves) |
| **Black** | The Dubov Italian and the Walbrodt-Baird Gambit, the Pachman Wing Gambit, the Neumann in the Ponziani, the Relfsson in the Scotch, the Halasz-McDonnell, the Fyfe in the Vienna, the Walthoffen and the Rotlewi in the King's Gambit Declined, three more Blackmar-Diemer lines, the Slav's Diemer Gambit, the Williams in the Bird, the Pachman in the Nimzo-Larsen | 49: the Four Knights with the Italian bishop, the small d-pawn on move two, and the bishop moves a Caro-Kann, a Sicilian or a Scandinavian player meets every week |

### Systems

The library can hold more than one answer to the same question. A **slot** is one decision in a repertoire ("what do I play against the e-pawn?") and a **pack** is one answer to it. A player has one pack per slot, chosen in the would-you-rather cards or later in Settings. Some answers have variations of their own, and those are a **second step**: the Sicilian is one pick against the e-pawn, and which Sicilian (the Kan or the Dragon) is asked on its own card once the Sicilian is picked. The e-pawn repertoire for White has three of them: where the bishop goes on move three (the Italian's center attack, the slow Italian or the Ruy Lopez), which line against the Sicilian, which line against the Caro-Kann. A card can hold up to six systems; from five on they stand in a grid. A second step has its own row in Advanced settings while the system it belongs to is in play, and its chapters are held only then. Each variation is a pack like any other, and the page cuts both books down to the packs in play before anything else is built: chapters, course units, drills, the cheat sheet and the Sandbox all follow. Progress in the other pack is kept.

| Slot | Packs | |
| --- | --- | --- |
| White's first move | **Open with the e-pawn** (1.e4): the eight chapters above | the first system; 8 chapters |
| | **The London** (1.d4 and 2.Bf4): the setup, the queen raid on the b-pawn, Black's knight first, Black's bishop first, the Slav setup; the knight first (the fianchetto, the e-pawn, the d-pawn, the c-pawn at once); the other first moves (the e-pawn one square, the gambit, the c-pawn two squares, the fianchetto, sidelines) | 3 chapters, 18 lessons, 115 lines |
| | **The English** (1.c4): the King's English with the Reversed Dragon, the Smyslov and the Keres; the Symmetrical and the Anglo-Indian; Black's d-pawn at once (the Anglo-Scandinavian, the Agincourt, the Caro-Kann setup) and rare first moves | 3 chapters, 15 lessons, 194 lines |
| With the e-pawn, the bishop on move three | **The center attack** (c-pawn one square, then the d-pawn two): the big center, the traps, the Two Knights with the knight jump | the first variation; in the eight chapters above |
| | **The slow Italian** (d-pawn and c-pawn one square each): one setup against the bishop and the knight; the Anti-Fried Liver, Paris and Hungarian defenses; the Blackburne-Kostić and Rousseau gambits | 7 lessons, 68 lines |
| | **The Ruy Lopez** (3.Bb5): the Closed with the Chigorin, the Breyer and the Flohr; the pawns that chase the bishop; the Berlin, the Steinitz, the Classical, the Bird, the Cozio and the Schliemann | 10 lessons, 83 lines |
| With the e-pawn, against the Caro-Kann | **The main line** (3.Nc3): the bishop out, the knight or the pawn instead, the third-move tries | the first variation; in the eight chapters above |
| | **The Advance** (3.e5): the bishop out and the quiet setup behind the chain, the c-pawn at once, the e-pawn that shuts the bishop in, the f-pawn at your chain, the rare second moves | 6 lessons, 25 lines |
| With the e-pawn, against the Sicilian | **The Alapin** (2.c3): the small c-pawn move against every second move | the first variation; in the eight chapters above |
| | **The Open Sicilian** (2.Nf3 and 3.d4): the Najdorf, the Dragon, the Classical and the Scheveningen; the Accelerated Dragon, the Sveshnikov and the e-pawn at your knight; the Kan and the Taimanov; the rare second moves | 14 lessons, 83 lines |
| With the e-pawn, against the French | **The push past** (3.e5): the queen at your chain, Black's other development, the knight skipped, the c-pawn first | the first variation; in the eight chapters above |
| | **The Exchange** (3.exd5 and 4.c4, the Monte Carlo): both knights, the bishop and castle on open lines; the pin on your knight; Black takes the c-pawn or holds the middle with the c-pawn or the bishop; the queen that takes back; the Franco-Sicilian, the Small Center and the other second moves | 9 lessons, 66 lines |
| With the e-pawn, a second opening | **Not in your book** | the first variation; nothing is held |
| | **The Queen's Gambit** (1.d4 and 2.c4), beside the e-pawn and not in its place: the Slav with the queen at the b-pawn and the Semi-Slav with the e-pawn's second step; the gambit accepted, with the queen trick when Black keeps the pawn; the gambit declined in the same setup; the Marshall Defense and the Albin, Chigorin, Baltic and Austrian; the King's Indian, the Grünfeld, the Nimzo-Indian, the Benoni, the Benko and the Budapest; the Englund, the Dutch and the other first moves | 6 chapters, 48 lessons, 269 lines |
| Against the e-pawn | **Meet it head-on** (1…e5): Italian, Ruy Lopez, Scotch, Four Knights and Vienna, early attacks | the first system; 5 chapters |
| | **Caro-Kann** (1…c6): the push past, the pawn trade and the c-pawn attack, the main line, both knights, sidelines | 7 lessons, 73 lines |
| | **Sicilian: the Kan** (1…c5 with the small e-pawn and a-pawn moves): the open game, the early bishop, the small c-pawn and the pawn offer, sidelines | the first system; 1 chapters |
| | **Sicilian: the Dragon** (1…c5 with the bishop on the long diagonal): the Yugoslav Attack, the Classical, other sixth moves, the queen that takes back; the Moscow check, the Italian bishop, the small c-pawn; the early bishop, the Closed Sicilian, the Alapin, the d-pawn on move two, the f-pawn | 13 lessons, 131 lines |
| | **Scandinavian** (1…d5): the queen takes back and steps to the side, then one setup; the push past, the Tennison and Blackmar-Diemer gambits, quiet second moves | 10 lessons, 121 lines |
| | **French** (1…e6): the Advance and the three pieces on its base; the Exchange; the Steinitz, the Burn and the Tarrasch; the knight, the Italian bishop, the f-pawn and the small d-pawn on move two | 13 lessons, 112 lines |
| Against the d-pawn | **The Slav setup** | the first system; 3 chapters |
| | **King's Indian** (1…Nf6 and 2…g6): the Classical, the Four Pawns Attack, the early bishop, the quiet setups; and the same five moves against the London, the Torre, the Colle, the Jobava and the Trompowsky | 2 chapters, 12 lessons, 136 lines |
| | **Queen's Gambit Declined** (1…d5 and 2…e6): the Lasker Defense against the pin, the Exchange, both knights out, the Catalan and the quiet third moves; and against the London, the Colle, the Jobava and the Blackmar-Diemer, where your own c-pawn goes two squares | 2 chapters, 13 lessons, 119 lines |

The Caro-Kann is written as the Slav setup's twin: c-pawn one square, d-pawn two, light bishop out before the e-pawn moves. It reuses the Slav's rules where the positions are alike (after a pawn trade, both knights come out before the bishop; in the main line the queen's knight goes first). Two of its lines win a pawn against a move a third of club players make.

The London is a whole White repertoire on its own, since a player who picks it has no e-pawn lines left: one chapter for each of Black's three answers (the d-pawn, about half of club players; the king's knight, one in six; everything else). It is one setup in one order (below), with a trick ready for the usual tries: the knight that punishes the queen raid on the b-pawn while your c-pawn is at home, the queen check that wins the knight when Black jumps it at your queen, the queen that hits the b-pawn once Black's light bishop has gone to your knight, the c-pawn capture that wins Black's queen when it stands behind its bishop on your bishop's diagonal, and the one move that avoids the mate trap in the e-pawn gambit (a line that shows the trap is marked as a mistake and never drilled). Black's moves come from the Maia odds at club level; the house player has no games with it, so its chapters show no record. Opening the White book with the London in play, the Sandbox plays the d-pawn for you, and the course puts the three London units where the e-pawn units were.

The Exchange is the French for a player who would rather have an open game than a locked one. The pawns are traded on move three, the c-pawn goes two squares at the pawn that takes back (the Monte Carlo), and then both knights, the bishop and the king come out with nothing in their way: the same four moves in the same order every game. When Black takes the c-pawn the bishop takes back and is developed; when a bishop comes out to guard the pawn, you trade on that square, whatever came before; when Black's c-pawn comes on move two instead, the knight comes out and takes back in the middle. The French shared its course unit with the Scandinavian and the Pirc: with the Exchange in play that unit keeps the other two, and the Exchange has a unit of its own straight after it.

The newest packs are each one setup in one order, like the London, and were drafted the same way ([`pipeline/draft.py`](pipeline/draft.py)): the other side's moves come from the Maia odds, yours from the setup's order wherever Stockfish accepts it, and the engine's move where it doesn't. Every place where the order changes has a note that says why, and every drafted move went through the audit for moves a player would not find (below, Lines played on).

| Pack | The order | Where it changes |
| --- | --- | --- |
| **French** | E-pawn one square, d-pawn two. Against the push past: c-pawn two squares, queen's knight, queen behind the c-pawn, then the bishop beside the king and the king's knight round to the square that hits the d-pawn. Against a knight that guards the pawn: your knight hits it too. After a trade: knight, bishop, castle | When the pawn pushes at your knight, the knight steps back and the c-pawn goes at the chain. When the bishop pins the knight, you take the e-pawn first and then break the pin. Against the small a-pawn move in the Advance the c-pawn steps past, to shut that side before White's pawns can open it. |
| **Queen's Gambit Declined** | D-pawn two squares, e-pawn beside it, king's knight, bishop one square, castle; then the h-pawn asks the pinning bishop and the knight jumps into the middle | After a trade of pawns the c-pawn backs the d-pawn up and the knights come behind it. Against a system without the c-pawn (the London, the Colle) the knight comes first and your own c-pawn goes two squares; where White brings the king's knight first, the light bishop comes out before the e-pawn. |
| **The Ruy Lopez** | The bishop at the knight; back one step when the a-pawn asks, and another when the b-pawn does; castle, rook beside the king, c-pawn one square, the small h-pawn move, d-pawn two squares, then the queen's knight round to the kingside | Against the small d-pawn the d-pawn goes two squares at once, while the knight is pinned. The knight that jumps into the middle is taken. When Black castles before the d-pawn moves, the small h-pawn move comes first. When Black's a-pawn asks late and the e-pawn is loose, the bishop takes the knight and the knight takes the pawn. |
| **Scandinavian** | Take back with the queen, step to the side when the knight hits her, then king's knight, c-pawn one square, light bishop out, e-pawn one square | The queen goes home early when a knight or a bishop is about to trap her on the edge. Against the push past, the bishop comes out first and the c-pawn goes two squares. |
| **Sicilian: the Dragon** | C-pawn two squares, take the d-pawn when it comes, then d-pawn one square, king's knight, g-pawn one square, bishop to the long diagonal, castle, queen's knight | When White leaves the f-pawn at home, the knight jumps at the bishop. Against the small c-pawn, and the gambit that offers it, the knight hits the e-pawn first. A queen that takes back in the middle is hit by the queen's knight, and a bishop check is blocked by the bishop. |
| **The Open Sicilian** | King's knight, d-pawn two squares, take back with the knight, queen's knight, f-pawn one square, bishop beside the queen, queen, castle long, then the g-pawn | When Black's e-pawn hits the knight in the middle it steps back toward the queenside, or jumps forward when the square in front is free. Against the Accelerated Dragon the bishop comes out before the f-pawn, to stop the d-pawn going two squares. When the knights are traded, the queen takes back. |
| **The slow Italian** | The Italian bishop, d-pawn one square, c-pawn one square, castle, rook beside the king, queen's knight behind the d-pawn, the small h-pawn move, bishop back out of reach, then the knight round to the kingside | When Black's knight leaves its post to go at f2, or Black opens the middle before castling, the d-pawn strikes or takes at once. When Black has spent a move on the d-pawn and then brings the knight out, your knight jumps at f7. The knight that jumps into the middle on move three is taken. |
| **The Advance** (against the Caro-Kann) | Push past the d-pawn, then king's knight, bishop one square, castle; the c-pawn one square when Black's c-pawn hits the chain; then the queen's knight and the other bishop | When Black trades on the chain, the knight takes back with a hit on the bishop. A pawn that hits the chain from the other side is taken. |
| **King's Indian** | Knight, g-pawn one square, bishop to the long diagonal, d-pawn one square, castle, then the e-pawn two squares | When White's queen's knight comes out in front of its own c-pawn, your d-pawn goes two squares to stop the e-pawn. With White's bishop at your knight, the queen's knight backs up the e-pawn first. |
| **The Queen's Gambit** | D-pawn, c-pawn, queen's knight, e-pawn one square, king's knight, bishop in front of the queen, castle, then the e-pawn again | Against an early light bishop: trade the c-pawn for the d-pawn and bring the queen out at the b-pawn. When Black takes the c-pawn, the bishop takes it back before the knights come out. Against the fianchetto the e-pawn goes two squares at once; against the Dutch the dark bishop comes out on move two. Elsewhere a move leaves the order only to castle, to take something back, or where the setup's move would give something up, and the note there says why. |
| **English** | C-pawn two squares, queen's knight, g-pawn one square, bishop to the long diagonal, e-pawn two squares, king's knight tucked in behind it, castle, d-pawn one square | When Black's d-pawn comes two squares, take it; once the c-pawn is gone, the king's knight comes out in front of the f-pawn instead. Against the e-pawn one square the knight comes out first. When knight and bishop (or queen and bishop) aim at f2, the e-pawn goes one square. |

The chapter for White's other first moves is shared by every Black pack. A King's Indian player meets the English and the flank openings with the same e-pawn and d-pawn answers as everyone else; a fianchetto answer there would give one position two moves.

Inside the packs a player can hold together, one position still gets one move. A line that reaches an opening with two variations by another move order is held with both, so it stops where they part: the Nimzowitsch line that reaches the position after both knights ends on Black's e-pawn move, before the Italian bishop or the Ruy Lopez one, and those lessons take it from there. Two packs of the same slot may answer a position differently, so the repeat check runs once for every combination of one pack per slot. The game analysis follows the same rule: a player's games are read against one pack per slot (the ones they picked, or before they pick, the ones their games fit), so a move that only another system plays still counts as leaving the book.

### One setup, one order

The Slav setup covers the Queen's Gambit, the London, the Colle and the other d-pawn systems, so it has to come out the same way every time. A drill should never ask for two different moves in one position, and it should never ask for the same moves in a different order without saying why. The order is:

1. **d-pawn** two squares.
2. **c-pawn** one square, as soon as something asks for it (the table below). Otherwise it waits.
3. **King's knight.**
4. **Light bishop** out to f5, then the **e-pawn** one square behind it. If White offers the light bishops, trade.
5. **Queen's knight** to d7.
6. **Dark bishop** to d6.
7. **Castle.** If White's e-pawn then pushes into the middle, take it and trade knights.

The places where the order changes, each with the reason the lesson gives:

| When | What changes | Why |
| --- | --- | --- |
| White's c-pawn attacks the d-pawn | …c6 on move two | It guards the d-pawn with a pawn and keeps the bishop's diagonal open. |
| White plays the small e-pawn move with no piece out | Bishop before the king's knight; the knight comes after …Nd7 | From home the queen still guards the edge square, so White's knight can't chase the bishop, and the knight on d7 blocks the queen check. |
| White trades the c-pawn for your d-pawn | Both knights before the bishop, and the queen's knight goes to c6 | With the c-pawns gone, White's queen can hit the b-pawn the moment the bishop leaves. The knight on c6 answers that by jumping to the edge at the queen. |
| White's queen has taken back on d3 after the bishop trade | …c6 before …e6 | Without it the queen checks on the queenside and wins the b-pawn. Club players find that check about one game in six. |
| London bishop on f4 | Dark bishop to d6 straight after …e6, and the queen takes back | Trading the London bishop is the point; taking back with a pawn loses a pawn in the c-pawn lines. |
| Both White knights out in the Queen's Gambit | Take the c-pawn and hold it with the b-pawn | The bishop can't come out safely yet, and White needs several moves to win the pawn back. |
| White's bishop comes at the king's knight | The knight jumps to the middle if that square is free | It hits the bishop, and the queen check on the edge wins it if White takes the knight. |
| White fianchettoes, or the c-pawn pushes past | Dark bishop one square shorter, to e7 | On d6 it would be hit by the pawn or stare at a guarded pawn. |

The London has its own order, the same against almost every Black setup:

1. **d-pawn** two squares.
2. **Dark bishop** out to f4, before the e-pawn moves and shuts it in.
3. **E-pawn** one square.
4. **King's knight.**
5. **C-pawn** one square.
6. **Queen's knight** to d2, beside the queen.
7. **Light bishop** to d3.
8. **Castle.**

The places where it changes:

| When | What changes | Why |
| --- | --- | --- |
| Black's dark bishop comes to d6, opposite yours | Bishop back to g3; if Black takes, the h-pawn takes back | It keeps the London bishop. After the trade the rook behind the h-pawn looks straight at Black's h-pawn. |
| Black's light bishop comes out to f5 | Light bishop to d3 at once, and the queen takes back | It is Black's best minor piece. With the queen on d3, a knight jump at her loses the knight to a queen check. |
| That bishop stays on f5 behind the e-pawn, or steps back to g6 | Take it, before the queen's knight goes to d2 | With the knight on d2 the queen no longer guards your bishop, and Black's bishop would take it for free. |
| Black's light bishop goes to g4, at your knight | C-pawn, then the queen to b3 | The bishop has left Black's b-pawn without a guard. |
| Black's queen comes to b6 at your b-pawn, your c-pawn already on c3 | Queen to b3, offering the trade; if Black's c-pawn chases her, to c2 | If Black trades, the a-pawn takes back toward the middle and the rook gets the a-file. |
| The same, with your c-pawn at home and Black's on c5 | Queen's knight to c3 | If the queen takes the b-pawn, the knight takes on d5, the rook chases her, and the knight check next to the king wins the corner rook. |
| The same, with Black's c-pawn on c6 | Queen to c1 | The knight trick doesn't work with that pawn guarding d5. |
| Black's c-pawn takes on d4 | The e-pawn takes back | It keeps a pawn in the middle and opens the e-file. |
| Black's queen stands behind its bishop on your bishop's diagonal | Take on c5 with the d-pawn | If the bishop takes back, your bishop takes the queen. Half of club players fall for it. |
| Black's rook goes behind the e-pawn | Knight to e5 before the castle | The knight takes the square before Black's e-pawn can push. |
| Black fianchettoes | Light bishop to e2, and h3 once Black's d-pawn moves | On d3 a pawn fork waits for it; h3 gives the London bishop a way back when the knight or the e-pawn comes at it. |
| Black's c-pawn goes two squares on move one, or straight after the knight | Push the d-pawn past it, then the queen's knight and the e-pawn | With the bishop out first, Black's queen would come at the b-pawn with gain of time. |

Three checks keep it that way ([`pipeline/lint_claims.py`](pipeline/lint_claims.py)), and the build stops when any of them finds something:

- **Repeats.** Every position where it is your move is collected across all lines of a book. If two move orders reach the same position and the book answers with different moves, that is an error.
- **Pins.** A label or note that speaks of a pin needs a real one on the board: a piece attacked by a bishop, rook or queen with its king or a more valuable piece right behind it. A bishop that comes at a knight while the e-pawn is still at home pins nothing, and the text may not say it does.
- **Guards and hits.** A label that says the move guards a piece, or hits one, is compared with the board: after the move, that piece must have a new guard or a new attacker.

## How it was made

```mermaid
flowchart LR
    G["Game exports<br/>data/games/*.pgn"] --> C["Sort games<br/>by opening"]
    S["Coach's study<br/>(White Italian)"] --> L
    C --> L["Lessons, labels, notes<br/>content/white · content/black"]
    M["Maia 1300 + 1500<br/>human move odds"] --> L
    F["Stockfish 17.1<br/>move checks, evals"] --> L
    G --> R["Game scans<br/>missed shots"]
    F --> R
    L --> DP["deepen.py<br/>every line played on"]
    M --> DP
    F --> DP
    DP --> B["build_white.py<br/>build_black.py"]
    R --> B
    B --> J["data_white.json<br/>data_black.json"]
    J --> A["assemble.py<br/>+ app/template.html"]
    K["content/course.py<br/>+ skill positions"] --> CB["build_course.py"]
    J --> CB
    CB --> A
    PL["content/plans.py<br/>a plan per lesson"] --> A
    A --> P["docs/index.html<br/>one page, both books"]
    E["docs/engine<br/>Stockfish.js 19"] -. "loaded on demand" .-> P
```

1. **The games.** PGN exports of my games live in [`data/games`](data/games). `black_games.py` collects the Black games and `black_chapters.py` sorts them by White's setup. The White build does the same by Black's reply.
2. **Your moves.** The White Italian chapter started from my coach's Lichess study and was rebuilt line by line. The other seven White chapters and the whole Black book were written from my games. The aim was sound lines that are easy to remember (one setup against many move orders, the same idea showing up across chapters), with every move checked by Stockfish.
3. **The opponent's moves.** The Maia 1300 and 1500 models are averaged to give the probability of every legal move in every position. [`pipeline/maia.py`](pipeline/maia.py) is a short NumPy implementation of the Leela Chess Zero network forward pass. It reads the Maia weight files directly, so it needs no lc0 binary, TensorFlow or GPU. While the books were being written, [`expand.py`](pipeline/expand.py) walked the tree and listed every opponent reply with at least a 10% chance whose line is reached in at least 0.4% of games, flagging any position the book had no answer for yet. [`check_black.py`](pipeline/check_black.py) checks every Black line for legality, the quality of your moves (Stockfish multi-PV), how realistic the opponent's moves are, and which common replies a line leaves uncovered.
4. **Words, not notation.** Hand-written labels and notes live in [`content/`](content), keyed by the move sequence that reaches each position: `n(path, label, text, tags, arrows, circles)`. Moves without a hand-written label get one from [`label2.py`](pipeline/label2.py), which describes what the move does in context: captures and recaptures, checks, pins, attacks on a bigger or loose piece, castling, pawn pushes. [`lint_notes.py`](pipeline/lint_notes.py) checks claims in the notes, such as pins or "a piece up", against the real positions.
5. **Game reviews.** [`scan_games.py`](pipeline/scan_games.py) evaluates every move of every game. [`find_shots.py`](pipeline/find_shots.py) keeps positions where the move played lost at least 1.8 pawns and a deeper multi-PV search shows one clearly best move, at least 1.5 pawns ahead of the next. The cleanest of these became the puzzles. The game stories and the cross-game patterns were written from the same scans.
6. **Lines played on.** A line as written often stops when the pieces are out, and that is where the questions start. [`deepen.py`](pipeline/deepen.py), a step of both builds, continues every line two moves at a time. The other side makes the reply club players pick most (Maia). Your side plays the move the book already has for that position, else the move a player would find ([`natural.py`](pipeline/natural.py)): Stockfish only says which moves are good enough (within four points of win chance of its best), and among them the book plays a mate, a capture that wins a piece or more once the exchanges are played out, taking back, else the move club players pick most often (Maia at 1500 and 1900). The engine's own first choice was often a quiet move no one would play or remember where the obvious one wins as well: a pawn move at the queen instead of taking back a piece, a central push where the push that uncovers an attack on the queen wins it. A line goes on until it is 18 plies long and the next move is neither forced nor an only move, and never past 26, with one thing that keeps it going: your king still in the middle with the queens on. Castling is played as soon as it is a good move, before the engine's favourite where it costs little, and the line is not over until you have castled or the game is decided ([`playable.py`](pipeline/playable.py); 32 plies at most). It never comes back to a position it has had: when the other side's reply does bring a position back, the line returns to that turn and tries another move. A line that is already won, a line that shows a mistake on purpose, and a stem (a lesson on the first three moves that other lines go on from) stay as written. [`fill.py`](pipeline/fill.py) then looks for replies the book had no line for: any reply picked at least one time in ten that comes up in three games in a thousand, with a finer net for the Italian and for the Four Knights and Vienna, plus a list of named gambits that are rare by the odds and cost a game the first time they are met (the Fritz, the Ulvestad, the Portuguese, the Dubov Italian, the Blackmar-Diemer's side lines and others), and the Two Knights by hand, reply by reply, since the net doesn't read the lines it has just drafted. Each becomes a side line of the lesson it leaves, and the line it leaves is still played on. Where a pick misses the point, [`content/deepen_fixes.py`](content/deepen_fixes.py) fixes the move by hand for that position, and the build works the line out again by itself. The written moves went through the same eye: `natural.py audit` lists every one where the pick differs, with each move's share of club players and its value, and [`content/natural_fixes.py`](content/natural_fixes.py) holds the ones changed by hand (a recapture a line skipped, a capture it walked past, a move almost no club player makes where a common one does as well), applied by both builds before the lines are played on. What stays on purpose is listed there too: a system's own moves, traps, plans the lessons teach by name. The results are cached, so a rebuild needs no engine. `make check` reads the lines as built, and a move it flags is measured once more against the engine's own move at the same depth, so two searches that merely disagree no longer show up as a loss.
7. **Build.** [`build_white.py`](pipeline/build_white.py) and [`build_black.py`](pipeline/build_black.py) merge all lines into one tree per book ([`tree.py`](pipeline/tree.py)). They attach labels, notes, arrows, odds and evaluations, precompute the legal moves wherever you are to move, and write `data/build/data_*.json`. [`assemble.py`](pipeline/assemble.py) injects both books and the piece set into [`app/template.html`](app/template.html) and writes [`docs/index.html`](docs/index.html).
8. **The course.** [`content/course.py`](content/course.py) lists the units in order: required and optional lessons, and the idea boards as move paths with arrows. `DEEP` in the same file groups each unit's optional lessons into deep dives: parts with a title, a line on why they matter and the words for their first board. The build places that board where the part's lessons split, and adds one board per lesson at its own first new move. Every lesson goes in exactly one part, so the deep dives reuse moves already in the books. [`content/walks.py`](content/walks.py) cuts each unit's lessons into its steps: a name, the rule, the moves (both sides, as the main line plays them) and a reason for every move of yours, or the book's own note where it already says it. [`pipeline/walk_facts.py`](pipeline/walk_facts.py) prints what a step is written from: every move of a unit's main lines with its label, its note, what the board shows it does and the other side's likeliest replies. [`build_course.py`](pipeline/build_course.py) resolves every path against its book (a path that leaves the repertoire fails the build; so does a step whose moves are not its lesson's next ones, a move of a lesson's main line no step plays, a count of reasons that doesn't match, or notation in a step's words) and writes `data/build/data_course.json`. The skill positions come from a Stockfish scan of all 200 games. [`data/course_threats.json`](data/course_threats.json) holds moves that lost at least 20 points of win chance to a tactic, with the moves that would have held and the engine's answer to every other legal move. [`course_finish.json`](data/course_finish.json) and [`course_endings.json`](data/course_endings.json) use the same format. The first has positions where I had at least a 78% win chance and my move gave up 15 points or more; the second has endgame moves that cost 12 points or more. In both, a move counts as right when it stays within 7 points of the best one.
9. **Plans.** [`content/plans.py`](content/plans.py) has plans written by hand for the positions the lessons' main lines ended in, kept to six kinds of bullet: king, pawns, pieces, target, their plan, watch for. A main line the build has played on ends somewhere else now, so its end gets a plan read off the new last position like a side line's ([`plan_lines.py`](pipeline/plan_lines.py)), and the written plan shows in the lesson at the move it was written for. The list of moves has a divider there, *How it usually goes on*: before it is the opening to know, after it the likeliest game. `assemble.py` attaches them and checks them for notation.
10. **Checks.** `assemble.py` refuses to build a page in which one position gets two different answers, or a label claims a pin, a guard or an attack that is not there ([`lint_claims.py`](pipeline/lint_claims.py)). `make check` adds an engine pass over every Black line ([`check_black.py`](pipeline/check_black.py)) and a wording pass that compares notes with their positions ([`lint_notes.py`](pipeline/lint_notes.py)). The numbers in this README are checked too: [`lint_counts.py`](pipeline/lint_counts.py) works every quoted count out again from the built books, `assemble.py` runs it after writing the page and fails on a stale one, and `--write` puts them right. The page itself never quotes a count: what it shows is counted from the book it carries.
11. **Line versions.** Progress is stored per line. [`data/line_versions.json`](data/line_versions.json) keeps a fingerprint of every line's moves, and `assemble.py` raises a line's version when the moves change. Nothing on the page says a line changed, and nothing comes due because of it: the record a player has for the line stands, and takes the new version the next time the line is played. A book that keeps improving must not hand its players a list of chores every time it does.
12. **Caches.** Every Stockfish and Maia result is cached in [`data/cache`](data/cache) and committed. That makes the build reproducible byte for byte with nothing but python-chess, in a few seconds and without any engine.

## For developers

The whole app is one HTML file built from plain Python and JavaScript. Each part below opens.

<details>
<summary><b>Under the hood</b> · one file, the board, the engine, progress and accounts</summary>

- **One file.** The app is one HTML file of about 12 MB (1.9 MB over the wire) with both books inline: plain HTML, CSS and JavaScript, with no framework or bundler. [chess.js](https://github.com/jhlywa/chess.js) is inlined for the explore board. The only scripts loaded from elsewhere are the engine, when you ask for it, and supabase-js, on the website when accounts are set up. Fonts come from Google Fonts (Barlow Condensed and Barlow); offline, the app falls back to system fonts.
- **Board.** The board is SVG, drawn with an original piece set ([`app/pieces.py`](app/pieces.py)). It supports drag and tap input, legal-move hints, arrows, circles and a flipped view for Black. Legal moves are precomputed for every book position where you move, so lessons, drills and the sandbox need no chess library.
- **Engine.** [`docs/engine`](docs/engine) holds the lite single-threaded build of [Stockfish.js](https://github.com/nmrugg/stockfish.js) 19: a 28 KB script and a 1.8 MB WebAssembly file, fetched the first time the engine is switched on and run in a web worker. The page talks to it in plain UCI text. Each position gets two searches: a short one with the move handed to the other side (their idea), then the three best moves to depth 22 or seven seconds. Results are kept for the session, so stepping back and forth is instant. The engine's moves are put into words by a small JavaScript twin of `label2.py`. The single-threaded build needs no special server headers, so it runs on GitHub Pages; it can't start from a page opened as a file, and the card says so.
- **Explanations.** [`app/ideas.js`](app/ideas.js) reads a position with chess.js and a few rules (attack maps, a static exchange that leaves pinned pieces out, threats found with a null move, a two-move look for forcing checks) and returns at most two plain-English lines for a move: `Ideas.of` for what a move does, `Ideas.punish` for the best answer to a move off the book, `Ideas.reply` for why a known answer works. It has no DOM, so `tests/ideas_check.js` runs it under Node over every book move. The page calls it when a move is shown, never ahead of time.
- **The dashboard.** `Dash` in [`app/dash.js`](app/dash.js) draws Your games for every player with a book. Its numbers have one shape (`Dash.fold`) and come from the account's history, kept as a summary per calendar month in the progress record (`recap.m`, written by `Recap.sum`: the record, each colour, the rating by day, each opening and each lesson met, each kind of game, the places the book was left, each kept by the moves that reach it); from a personal playbook's profile; or from the house book's own stats where chess.com can't be reached. `Dash.fill` reads the months not kept yet, newest first, once per account. `Dash.advice` writes the coach's read from the record with the line in play (`own`), which for a slot that was switched starts the month after the switch (`sw`). The switch itself stays where it was: the card opens Advanced settings with the line picked.
- **Last three games.** `Review` in [`app/product.js`](app/product.js) reads the newest games through the recap's reader, walks each through the lines in play to find where it left the book, and asks the in-browser engine for an answer line (each move at depth 13) and for the first costly move (every position at depth 10, a candidate checked again at depth 14). The reviews live in the progress record and merge game by game. Drill it is its own drill kind on the drill board: a start position and a list of moves, played with chess.js.
- **Opening names.** [`pipeline/names.py`](pipeline/names.py) reads lichess's list (a name for each position, keyed by the position rather than the moves, so a transposition gets the same name) and the page carries it as one table of about 150 KB: a hash of each position, its family and its variation. A position is named after the last named position on the way to it, the way lichess names a game, so the explore board and the reviews name positions the book never reaches. The renames in [`content/opening_names.py`](content/opening_names.py) are applied at the end of both book builds and checked: every path and id in it must be in the book.
- **Plans for every line.** [`pipeline/plan_lines.py`](pipeline/plan_lines.py) gives each line that isn't a main line its plan: one written in `content/plans.py`, the plan of a main line that ends on the same position, or one read off the board from Stockfish's line (depth 18, cached by position by `plan_pv.py`). Each bullet states something the board or that line shows, and the assembly checks every plan for notation like the written ones.
- **The tour.** `Tour` in [`app/product.js`](app/product.js) is a list of three steps, each naming what to light up, what to set up first (a view, or a guided line started with `tour: true` so nothing is recorded), what to say and, on one step, a move to wait for. The rest of the app is explained by `Coach.tip()`, said once on the first visit to each place. A dimmed SVG layer with a hole lets clicks through only where the step asks for one. Taking the tour is stamped in the progress record (the earliest stamp wins on merge) and in the browser, so it starts once per player.
- **Train.** `Train` in [`app/train.js`](app/train.js) (the view keeps its old name, `drill`, as Home keeps `course`) reads everything it shows from the line records: a line is new, slipped, learning or solid by its box, and a set of lines is a bar of those four. **For you** (`forYou`) gathers spots from the moves the records say were missed (`sl`), the lines due, a studied lesson's new lines, the places the dashboard says your games leave the book and the last game's review, then takes the strongest three with no two at one spot. A spot's session (`pick`) takes up to eight of the lines through it, those through the card's move first and then the ones that need it most, and orders them down the tree (`order`); each branch is a line drill that starts at the spot (`tr: true`, guided when it is watched), so the schedule, the streak and the points count it like any other, and once it is over the engine comes on as at the end of any line (`drillOver`). An opening's spot is an address of its own, the moves that reach it (`/train/w/e2e4/…`), so a rebuild that renumbers the nodes keeps it. **Train this** (`weak`) adds up, for each opening, the share of the colour's games down lines of it not known well (each line by how often a game goes down it, times one less what its record says is known, `Rating.know`), how far the score in it is under the colour's (from ten games, drawn toward the average by ten games' worth) and the places the book was left there, and marks the two highest that weigh enough. A card's time (`secs`) is each branch's moves of yours at the player's own pace (`timed` keeps a running mean of the seconds a move, watched and from memory, per device), longer for a new or slipped line, plus a slip's cost as often as lines in that state slip.
- **Ratings and the leaderboard.** `Rating` in [`app/rating.js`](app/rating.js) works both ratings out from the progress record, again whenever it changes or the hour turns, and keeps one snapshot a day of each (`rt`, merged per day as the newer copy) for the change since yesterday and the line of the month. Both are performance ratings from a few draws against 1000 (the opening one counts each line played from memory as games against the line's own rating, and waits for ten lines). `Lead` is the Social tab: the rivals' daily steps (a hash of the name and the day, so every device agrees), and on the website the `leaderboard` table, read while signed in and written at most once a minute when a rating changes.
- **What a run is worth.** `Rating.cost(X, tries)` turns the coach's word on a slip (`app/why.js`: the share of the point the engine says the move gave up) into a cost in moves, `Rating.result(n, costs)` sets the costs against the moves the run asked for, and `Prog.record` keeps what each of a line's last three runs was worth beside its counts (`g`, a practice game marked as one). `Rating.games` blends them, the newest counting most; a record from before reads from its counts. An ending keeps the same in its position's record.
- **The moves that led here.** `Past` in the template knows every position from move one to the one a drill is at (`seq`), plays them in when a drill is first drawn (`meet`: the drill's first move waits, `wait`), and steps through them on the arrow keys and the buttons under the board (`step`). While `D.pv` is set the board shows an earlier position and `tryMove` takes nothing.
- **Ratings by time control.** chess.com's month of games holds every game with the rating it left, bullet too: `Recap.rated` reads them before the bullet games are dropped, and `d.recap.rh` keeps a month's last rating, its best and its count for each time control (merged a month at a time). `Dash.ratings` folds them for the range and `Dash.rtHTML` draws the tiles and the chart.
- **Drawing and the board's column.** `Draw` in the template listens for the right button on any board that carries its position (`data-pos`), keeps what is drawn per board and per position, and paints it again when the board is drawn again. `Fit` measures, where the panel sits beside the board, how much of the screen the board's column has after the rows round the board, and sets the board's height (`--fit`) so the column fits whole.
- **Mini games.** `Mini` in [`app/mini.js`](app/mini.js) is the tab's page (a card for each game in `MINI`) and the games themselves, which share one stage and one run: a question dealt, an answer taken, what it was shown, the next question. A game is a place of its own (`/mini/find`), drawn as a board and its panel like every board page, so the sizing, the phone's shell and the way back are the app's own. The board is its own drawing (sixty-four squares that can all take one tone, a layer that dims it, a piece that slides), and every square is placed through one function that knows which side is at the bottom, so a game is played from either side without knowing it. The clock is a timestamp, read fifty milliseconds apart, that a miss moves forward and a turn of the board moves back. What is asked is dealt by weight from one generator (a square missed before more often, the last few seldom; a piece's target as often reachable as not). A run writes once, at its end: `Prog.d.mg[id]` holds the runs, those that scored enough (the points), the best, the longest run of right answers and, for each square or piece, how often it was right and wrong. Two copies merge as the higher of every count, so nothing earned on one device is lost on another; the side played from is a setting like the others.
- **The engine in a course unit.** A step that is over is a finished drill (`drillOver`), and three small functions say what the engine does there: `stepEndsLine` (the unit's line is over: the engine comes on), `stepQuiet` (a step in the middle: no card, no arrows, no verdict) and `stepInstead` (on a quiet step that ends on the player's turn, the moves the other side could have made instead of its last one, each paired with where that piece stands now, so dragging it there opens the explore board a move back with that move made).
- **Help and the labels.** `Help` in [`app/help.js`](app/help.js) is the questions by subject, the keys, and a search that keeps a question when every word typed is in it or its answer. `Tip` in the template is one label for every button that has no words of its own: it reads `aria-label` (or `data-tip`) and `data-key`, shows under a mouse or the keyboard's focus and never under a finger, and keeps inside the screen.
- **Two books, one engine.** `loadBook()` swaps every index (nodes, lines, lessons, chapters, whose move is whose, board orientation), and `useSide()` calls it whenever something of the other book is opened: there is no switch for it. A drill or a practice game carries its colour (`D.side`), so `render()` puts the right book back when its tab is opened again. Pages that show both books at once (Your games, the Train page) read the other one through `withBook()`. Line ids never collide between the books (the build checks this), so one progress store holds both.
- **Who is looking.** The page shows one of three things ([`app/product.js`](app/product.js)): the hand-built playbook (the personal build, and any account that had progress before personal playbooks existed), the welcome state for a player without games, or a personal playbook. The profile from the analysis is saved with the progress record, so it follows the account. For anyone but the house player, sentences about my own games are removed from the lesson notes when the page starts.
- **Progress and accounts.** Progress is always saved in the browser first. On the website, an account (email and password through [Supabase](https://supabase.com)) keeps a copy in the cloud, so the same progress shows up on every device. Sync pulls and merges on sign-in, on load and whenever the tab comes back into view: the newest record wins for each drill line and puzzle (for a line whose moves have changed, the record made on the current moves wins over a newer one made on the old moves), course steps keep the best result, the days of the streak add up across devices, badges keep the date they were first earned, bought items stay bought, each month's recap keeps its newest summary, and each setting and each worn item takes its newest value on its own (a board colour changed on the phone never undoes a coach picked on the laptop), and the ratings keep each day's newest snapshot. Every save reads the account's copy first and merges, so two devices never write over each other, and a field the page doesn't know is carried along untouched. The claude.ai copy does the same through its own database, and hears the other devices while it is open. The project URL and publishable key live in [`app/site.json`](app/site.json), the tables and row-level security in [`supabase/schema.sql`](supabase/schema.sql), and the leaderboard's in [`supabase/leaderboard.sql`](supabase/leaderboard.sql). When the page runs as a Claude artifact, it syncs to the artifact's own per-user storage instead.
- **Reminder emails.** Off unless the player turns them on (a box at sign-up, a switch in the profile). A Supabase Edge Function ([`supabase/functions/nudge`](supabase/functions/nudge)) runs every hour and sends at most one email a week: in the player's early evening, when today's five are not done, because a streak of three days or more is on its last night on hold, or goes on hold at midnight, or because lines they slipped on have waited three days. Every email has a link that turns them off. Setup is under [Reminder emails](#for-developers).
- **An app that installs, on any host.** The website is the [`docs`](docs) folder as it stands: no server code and no build step on the host. Beside the page sit [`manifest.webmanifest`](docs/manifest.webmanifest), the icons ([`pipeline/make_icons.py`](pipeline/make_icons.py) draws them from the header's mark, with `og.png` for shared links) and [`sw.js`](docs/sw.js), a service worker that serves the page from the network when it answers within a few seconds and from its kept copy otherwise, keeps the engine's files and the fonts, reads the manifest from the network so a new name or icon is never held back by a kept copy, and leaves every request for a player's data alone. Every address is relative and account emails link back to wherever the page is open, so the folder works under any domain. Cloudflare serves it at [mychessprep.com](https://mychessprep.com/) from this repository ([`wrangler.jsonc`](wrangler.jsonc), with the response headers in [`docs/_headers`](docs/_headers)); GitHub Pages still serves the same folder at the old github.io address, where the page forwards to the domain.
- **A kept copy.** [`docs/v1`](docs/v1) is the site as it stood on 22 November 2026, served at [/v1/](https://mychessprep.com/v1/) and kept as the `v1` branch. [`pipeline/freeze.py`](pipeline/freeze.py) made it from that day's build: no accounts, and its own saved progress in the browser (every key it writes gets `v1:` in front; it starts from what the live site had saved there). It is never built again.
- **Endings.** [`content/endings.py`](content/endings.py) has the kinds and their manuals (`MANUAL`), the positions given by hand, the house player's own, the course, and the words for why a move is played (`WHY`) and what a real game's position is about (`THEMES`); [`pipeline/lichess_endings.py`](pipeline/lichess_endings.py) picks rated positions from the lichess puzzle database once (`data/endings/puzzles.json`); [`pipeline/build_endings.py`](pipeline/build_endings.py) makes the rest at random from fixed seeds and keeps only those the tables or Stockfish agree with, works out every line Show me how plays and tags why each move is played, and judges every other legal move at every move of yours in a step played alone (`data/build/data_endings.json`; Stockfish's answers are cached, so a rebuild needs no engine). A unit with `walk` is an ending taught a step at a time, and every unit has one: the build checks every move of its hand-written line (a mate against the exact tables, king and pawn against its table, a rook ending by Stockfish) and writes a line for each step with its practice (the step played alone, from at least three moves of yours), and the whole line as the first ending to win alone (for two pieces the tables come from `node pipeline/endtables4.mjs`, once, and what the build works out with them is cached too). [`pipeline/check_walk.py`](pipeline/check_walk.py) lists, for a line being written, every move that keeps the result at each turn, so a reason says "the only move" only where it is. Where there is no Stockfish binary, the site's own engine does: `docs/engine/stockfish-19-lite-single.js` runs under Node as a UCI engine, so a two-line shell script that starts it can be given as `STOCKFISH`. [`app/endings.js`](app/endings.js) plays them on the drill board.
- **Deep links.** On the website every place has an address of its own, with no `#`: [`mychessprep.com/home`](https://mychessprep.com/home) (the course; the tab was once called Course, and `/course` still opens it), `/sandbox`, `/drill`, `/games`, `/shop`, `/endings`, `/unit/<unit-id>` (a unit brings its own book), `/ending/<unit-id>`, `/opening/<chapter>` (an opening's page) and `/line/<line-id>`. An opening's page and a lesson's line carry their book: White's as they are, Black's under `/black`, for example [`/black/opening/london`](https://mychessprep.com/black/opening/london) or [`/black/line/bs-classical`](https://mychessprep.com/black/line/bs-classical). A tab's address carries no colour, since every tab holds both books. The address bar follows the page, a reload stays where it was, and a path that names no place opens the app. Anywhere else the same places are a `#` (the claude.ai copy, a preview address, a folder of another host: `#drill`, `#unit.<unit-id>`, `#b.line.<line-id>`), and an old `#` link to the website still opens its place and is rewritten (`#cheat` too: an opening's page at a glance).

<details>
<summary><b>Data model</b></summary>

Each book is one JSON object. Its `nodes` form a tree of positions, and everything else points into it by index.

| Key | What it holds |
| --- | --- |
| `nodes` | The move tree (fields below) |
| `lines` | A named path through the tree: `{id, lesson, title, main, n: [node indexes]}` |
| `lessons` | `{id, part, title, sub, why, pri: core/common/rare, outcome, lines, plan}` |
| `parts`, `chapters` | Grouping, chapter text, hero boards, facts and per-chapter game stats |
| `games` | Reviews: opponent, ratings, result, date, story, key moments, replay lines |
| `puzzles` | Missed shots: game, position, accepted answers, title, note |
| `cheat` | The cards at a glance on each opening's page: the position, your move, the rule in a few words, the lesson |
| `insights` | Patterns across games, each linked to a puzzle or a moment in a game |
| `legal` | Legal moves (UCI) for every position where you are to move |
| `stats` | Totals behind the headings: games, wins, losses, first moves |

| Node field | Meaning |
| --- | --- |
| `p`, `k` | Parent index and children |
| `u`, `pc`, `w` | Move in UCI, the piece that moved, whether White made it |
| `f` | Position after the move (FEN board field) |
| `l`, `t` | Plain-English label and note |
| `a`, `c` | Arrows and circled squares, e.g. `c4f7r` = red arrow from c4 to f7 |
| `e` | Stockfish evaluation in centipawns, from White's side |
| `q` | Probability that the opponent plays this move at this level |
| `g` | Tags: `key`, `trap`, `warn`, `mistake`, `best`, `game`, … |
| `cap`, `chk`, `mate`, `x`, `ep` | Capture, check, mate, castling rook move, en passant |

</details>

<details>
<summary><b>Line scheduling and sandbox odds</b></summary>

**Lines.** Each line sits in a Leitner box. A clean run moves it up one box and a slip drops it to box 0.

| Box | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| Comes back after | same day | 1 day | 2 days | 4 days | 8 days | 16 days |

**Sandbox.** At each opponent turn, the move is drawn from the replies in your book with these weights:

| Setting | Weight of a reply |
| --- | --- |
| Like real games | its human probability `q` |
| Even spread | the number of book lines behind it |
| My weak spots | the sum of "need" over the lines behind it (never played 3, due 2.5, solid 0.35, otherwise 1), times √`q` |

</details>

</details>

<details>
<summary><b>Repository layout</b> · where each file lives</summary>

```
app/
  template.html            the whole app: markup, styles and script for both books
  pieces.py                the original SVG piece set
  site.json                Supabase project URL and publishable key for the website build
  analyze.js               game analysis for a personal playbook: PGN in, profile out; rules and counting only
  ideas.js                 what a move does, read from the board: threats, forks, pins, captures; the answer to a wrong move;
                           a move against the book's move (Ideas.versus)
  why.js                   the coach's word on a wrong move in a drill or a Sandbox game: the board, the engine, the book
  endings.js, endings.css  the Endings tab and the endings units on the Home tab
  phone.css                the phone's own sizes: everything tapped is big enough for a thumb
  product.js, product.css  welcome, locked sections, bringing games in, the reading screen, findings, choices, the coach, the tour, the last three games
  dash.js, dash.css        Your games as a dashboard: the numbers from the account's whole history, the coach's read, a row an opening
  train.js, train.css      the Train tab: For you, Your openings with Train this, an opening's tree a spot at a time, sessions
  help.js, help.css        the Help sheet: the questions by subject, the keys, the search
  rating.js, social.css    the opening and ending ratings, the Social tab's leaderboard and its rivals
  mini.js, mini.css        the Mini games tab: its page and its three games (a square's colour, a square to tap, a piece to follow)
  vendor/chess.js          chess.js 0.10.3 (BSD-2-Clause), inlined into the page for the explore board
supabase/
  schema.sql               accounts: profiles and progress tables, row-level security
  leaderboard.sql          the Social tab: a row of ratings per player, read by the signed in, written by its owner
  nudge.sql                reminder emails: the log table and the hourly schedule
  functions/nudge/         the reminder-email function: index.ts (Deno), pick.js (who gets which email), titles.json
content/
  course.py                the course: units and idea boards; the deep dives (DEEP)
  plans.py                 the plans written by hand: each lesson's main line (W, B) and side lines (LW, LB)
  opening_names.py         real names in place of move descriptions: labels, lesson and line titles, parts
  white/                   White book: lessons, labels and notes, chapter text, game reviews; london.py and english.py,
                           the London and English packs; odd.py, odd first, second and third moves; wfill.py, the side
                           lines fill.py drafted
  black/                   Black book: bcontent (lessons), bnotes + bnotes2 (labels, notes, arrows),
                           bmeta (chapters, game reviews, puzzles, cheat sheet, insights); bcaro, bsicilian, bscandi and
                           bkid, the packs; bodd, odd first and second moves; bfill, the side lines fill.py drafted
  deepen_fixes.py          moves fixed by hand in the lines the build plays on
  natural_fixes.py         written moves a player would not find, and the move the lines play instead
  playable_ok.py           the lines that keep a king in the middle or a pawn storm on purpose, each with its reason
pipeline/
  build_white.py           build the White book    -> data/build/data_white.json
  build_black.py           build the Black book    -> data/build/data_black.json
  build_course.py          build the course        -> data/build/data_course.json
  plan_pv.py, plan_lines.py
                           Stockfish's line from every line end (cached); a plan for every line -> data/line_plans.json
  names.py                 the opening names: every book position's, the curated renames, the page's lookup table
  assemble.py              inject the books, the course, the plans and the names into the template -> docs/index.html
  tree.py, label2.py       move tree; context-aware plain-English labels
  maia.py, expand.py       human move odds (Maia, NumPy only) and the coverage walk
  human_odds.py, sf.py     command-line helpers: Maia odds and Stockfish top moves for any line
  deepen.py                plays every line on past the point where the pieces are out (part of both builds)
  natural.py               your move the way a player would find it; `audit` lists the written moves it would change
  playable.py              on top of it: castle as soon as it is a good move, nothing odd in front of an uncastled king
  lint_playable.py         every line of both books read for those two things (assemble.py stops on a finding)
  natural_fix.py           applies content/natural_fixes.py in both builds, before the lines are played on
  fill.py                  drafts side lines for frequent replies and named gambits the book had no line for
  draft.py                 drafts a pack's lines: the other side by the Maia odds, yours from a setup's order where the
                           engine accepts it; writes the lessons, the titles and the named lines (not part of the build)
  drafts/                  the scripts that drafted the Scandinavian, the King's Indian, the English and the odd lines:
                           each one's order, hand-fixed moves, lessons and notes; run one to rewrite its module
  eng.py                   Stockfish wrapper
  black_games.py, black_chapters.py, scan_games.py, find_shots.py
                           game import, sorting by opening, engine scans, missed shots
  explain_skills.py        the reason for every wrong move in the skill units: the engine's line, cut where the loss is on the board
  check_black.py, check_white.py, lint_notes.py
                           engine and wording checks (check_white.py: the White packs after the first, or any named lesson)
  lint_claims.py           one position, one move; pins, guards and attacks in the text must be on the board
  lint_counts.py           every count the README quotes, against the built books (--write puts them right)
  endtables.mjs, endtb.py  the exact tables for a queen, a rook or a pawn against a lone king, and their reader
  endtables4.mjs, method.py
                           the exact tables for two pieces against a lone king (not committed: for the build alone),
                           and what reads them: the cage, and the checks on a mate taught a step at a time
  check_walk.py            for a line being written for an ending: which moves keep the result at each turn
  paths.py, common.py      paths, environment variables, shared imports
data/
  games/                   PGN exports of my games
  cache/                   Stockfish and Maia results, so builds need no engine
  openings/                opening names from lichess-org/chess-openings (CC0), unchanged
  endings/                 the exact tables (tables.json) and rated positions from the lichess puzzle database (puzzles.json, CC0)
  line_plans.json          the plan for every line that isn't a main line: its own, a main line's, or read off the board
  black_*.json             Black games, per-move scans, candidate shots
  line_versions.json       a fingerprint of every line's moves; a line's version goes up when they change
  course_threats.json, course_finish.json, course_endings.json
                           skill-unit positions from all 200 games, with the engine's answers
  build/                   data_white.json, data_black.json, data_course.json, playbook.html
docs/
  index.html               the built app, served by GitHub Pages
  manifest.webmanifest, sw.js
                           what makes the website install as an app and open without a connection
  apple-touch-icon.png, icon-*.png, favicon.*, og.png
                           the icons and the shared-link picture (pipeline/make_icons.py)
  404.html, _headers       a page for a wrong address; response headers for hosts that read them
  engine/                  Stockfish.js 19 (GPL-3.0): the script, the WebAssembly file and the license
  img/                     the images in this README
tests/
  e2e_white.py, e2e_black.py, e2e_sandbox_switch.py, e2e_course.py, e2e_accounts.py, e2e_engine.py,
  e2e_versions.py, e2e_shell.py, e2e_onboarding.py, e2e_skills.py, e2e_packs.py, e2e_daily.py,
  e2e_shop.py, e2e_artifact_sync.py, e2e_library.py, e2e_recap.py, e2e_tour.py, e2e_review.py, e2e_marks.py,
  e2e_endings.py, e2e_pwa.py, e2e_why.py, e2e_nav.py, e2e_dash.py, e2e_still.py, e2e_train.py, e2e_help.py,
  e2e_board.py, e2e_fit.py, e2e_social.py, e2e_past.py, e2e_lines.py, e2e_mini.py
                           end-to-end browser tests (Playwright)
  history.py               a made-up history for the house account (its own games over the months, and games down the
                           book's lines with the results chosen): chess.com stubbed for e2e_dash.py and the pictures
  analyze_check.js         the analysis run under Node on data/games, checked against known facts
  ideas_check.js           the move explainer on known positions, then over every move of both books
  cage_check.mjs           the squares a lone king can reach (or step to): the page's count against the build's, on every step's line
  nudge_check.mjs          the reminder-email rules on made-up progress records
  serve.py                 serves the built page over local HTTP for the engine test and screenshots
  fake_supabase.js         stand-in for supabase-js so account tests run offline
  readme_shots.py          regenerates docs/img
```

</details>

<details>
<summary><b>Build it yourself</b> · the tools and the five build steps</summary>

The built app is committed, so [`docs/index.html`](docs/index.html) opens straight from disk. Everything works that way except the engine, which needs the page served over HTTP: run `python3 -m http.server` inside `docs/` and open `http://localhost:8000`. To rebuild the app:

```bash
git clone https://github.com/vladapl21/chess-opening-playbook.git
cd chess-opening-playbook
python3 -m pip install -r requirements.txt     # python-chess (+ numpy for Maia)
make build                                     # or run the four scripts below
```

```bash
python3 pipeline/build_white.py
python3 pipeline/build_black.py
python3 pipeline/build_course.py
python3 pipeline/assemble.py
```

With the committed caches the rebuilt files are byte-identical to the ones in the repo.

</details>

<details>
<summary><b>Changing the books</b> · adding a line, a lesson or a system</summary>

Edit the files in [`content/`](content) and rebuild. Positions that are not in the cache yet need the engines, which are not part of this repository:

| Variable | Points to | Default |
| --- | --- | --- |
| `STOCKFISH` | a [Stockfish](https://stockfishchess.org/download/) binary (17.1 was used) | `stockfish` on your `PATH` |
| `MAIA_WEIGHTS` | a folder with `maia-1300.pb.gz` and `maia-1500.pb.gz` from [CSSLab/maia-chess](https://github.com/CSSLab/maia-chess) | `vendor/maia` |
| `LCZERO_TRAINING` | a checkout of [LeelaChessZero/lczero-training](https://github.com/LeelaChessZero/lczero-training) (for `tf/policy_index.py`) | `vendor/lczero-training` |

One way to set them up (`vendor/` is ignored by git). Stockfish's own download of its networks may be blocked; the two files are also in the [networks repository](https://github.com/official-stockfish/networks), and the build checks them by name:

```bash
mkdir -p vendor && cd vendor
git clone --depth 1 --branch sf_17.1 https://github.com/official-stockfish/Stockfish stockfish-src
(cd stockfish-src/src && for n in nn-1c0000000000.nnue nn-37f18f62d772.nnue; do
   curl -sSfLo $n https://raw.githubusercontent.com/official-stockfish/networks/master/$n; done && make -j build ARCH=x86-64-avx2)
git clone --depth 1 --filter=blob:none --sparse https://github.com/CSSLab/maia-chess && (cd maia-chess && git sparse-checkout set maia_weights)
git clone --depth 1 https://github.com/LeelaChessZero/lczero-training
cd .. && export STOCKFISH=$PWD/vendor/stockfish-src/src/stockfish MAIA_WEIGHTS=$PWD/vendor/maia-chess/maia_weights LCZERO_TRAINING=$PWD/vendor/lczero-training
```

Some useful commands while writing:

```bash
python3 pipeline/human_odds.py "e4 e5 Nf3 Nc6 Bc4"     # what club players play here, with odds
python3 pipeline/sf.py -d 18 "e4 e5 Nf3 Nc6 Bc4 Bc5"   # Stockfish's top three moves
python3 pipeline/check_black.py 16 bi-main,bs-classical  # check lessons (or all, without ids)
python3 pipeline/check_white.py 16 ld-setup,ln-kid      # the same for White: the later packs, or any lesson named
python3 pipeline/lint_notes.py                         # notes that contradict their position
python3 pipeline/lint_claims.py                        # same position, different move; pins, guards, attacks not on the board
python3 pipeline/lint_counts.py --write                # the counts this README quotes, put right after the books change
python3 pipeline/drafts/english.py                     # redraft a pack from its order, fixed moves and notes (needs the engines)
```

</details>

<details>
<summary><b>Reminder emails</b> · what has to be set up outside this repository</summary>

The reminder emails need three things outside this repository: the Supabase CLI, an email service with an API (the function uses [Resend](https://resend.com)), and a domain that service may send from. Until they are set up, the switch in the profile is stored and nothing is sent.

```bash
supabase functions deploy nudge --no-verify-jwt     # the cron call and the unsubscribe links carry their own secret
supabase secrets set RESEND_API_KEY=… NUDGE_FROM="Pip <pip@mychessprep.com>" NUDGE_SECRET=<a long random string> SITE_URL=https://mychessprep.com/
```

Then put the project ref and the same secret into [`supabase/nudge.sql`](supabase/nudge.sql) and run it in the SQL editor: it adds the table that logs what was sent and the hourly schedule. To see who would get which email without sending anything, post `{"dry": true}` to the function with the `x-nudge-secret` header. The rules themselves are in [`pick.js`](supabase/functions/nudge/pick.js) and checked by `node tests/nudge_check.mjs`.

</details>

<details>
<summary><b>The leaderboard</b> · one table to add</summary>

The Social tab reads the other players from a table of its own. Paste [`supabase/leaderboard.sql`](supabase/leaderboard.sql) into the Supabase SQL editor once and run it (it is safe to run again): it adds `leaderboard`, a row per player with the name it shows, the two ratings and when they changed. Any signed-in player can read it, only its owner can write or delete a row, nobody signed out can read it, and a row goes with its account. Until it has run, the board shows each player with the coaches and the rivals. The page writes a player's row when a rating changes, at most once a minute, and deletes it when **Show me on the leaderboard** is switched off.

The ratings are worked out in the browser, so this is a board among friends rather than a ranking to trust: a player who wanted to could write any number from 100 to 3500 into their own row.

</details>

<details>
<summary><b>A domain of its own</b> · serving the site from anywhere</summary>

The site is at [mychessprep.com](https://mychessprep.com/). It is the [`docs`](docs) folder: static files, relative addresses, nothing to build on the host. Cloudflare serves it straight from this repository (**Workers & Pages → Import a repository**; [`wrangler.jsonc`](wrangler.jsonc) names `docs` as the folder, and every push to `main` goes live), with the response headers in [`docs/_headers`](docs/_headers), so the engine's files are cached for good. The Worker's name in `wrangler.jsonc` is the one the domain is attached to: leave it.

Three things follow the address, and all three now say mychessprep.com:

1. `home` in [`app/site.json`](app/site.json): the address in shared links, in the claude.ai copy's link to the website, and the one the old github.io address forwards to. Then `python3 pipeline/assemble.py`.
2. In Supabase, **Authentication → URL Configuration**: the Site URL and the Redirect URLs, or confirmation and password emails point at the old address.
3. `SITE_URL` in the reminder function's secrets, if the emails are set up.

**Places as paths.** `"paths": true` in `app/site.json` gives every place a path on the site's own domain (`Route` in the template; hash addresses everywhere else). Three things make a path open the app: `"not_found_handling": "single-page-application"` in `wrangler.jsonc` (Cloudflare answers a navigation to an address that is no file with the page), the service worker (it answers any such address with the one kept page, so a deep link opens with no connection too), and the head, which names the manifest, the icons, the service worker and the engine from the site's root, not beside the page. The names `engine`, `img` and `v1`, and anything with a file extension, are files; everything else is the app's. A host without that fallback (GitHub Pages) would need `paths` off.

To move it again, change those three. An installed app belongs to the address it was installed from, so install it again after a move. GitHub Pages can serve the same folder with a custom domain instead (**Settings → Pages**), should the host ever change.

</details>

<details>
<summary><b>Tests</b> · what each suite covers</summary>

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium
make test
```

The tests drive the real page in Chromium. Run them one at a time, as `make test` does: they are timing-sensitive on a small machine. Screenshots land in `tests/out/`, and `make shots` regenerates the images in this README.

| Suite | What it covers |
| --- | --- |
| `e2e_white.py`, `e2e_black.py` | Every chapter in both books, lessons stepped through, drills played by dragging and tapping (correct moves, slips, castling), every puzzle solved, sandbox games across every opening and odds setting, deep links, both books on Your games with a tile, a shot and a review each opening in its own book, and the phone layout in light and dark mode with nothing scrolling sideways. |
| `e2e_sandbox_switch.py` | Everything plays White and Black in turn with the board turned to match, and counts the lines of both books; a colour, an opening, and openings from both books at once; every line of an opening's lessons can come up. Changing the Sandbox opening in the middle of a game never blocks a move. A position set up by hand (by the board and by the move buttons, a move not in the book refused, a move taken back) and practised: every game goes through it. **Practise from here** in a lesson does the same. A game that ends on a side line ends with that line's plan. Your own move lands at once and the reply slides; the set-up board never slides; the fold-out of the other side's moves keeps its state; the start position is the last row of the menu, over Play; the count of lines met equals the lines a game can end on. The Sandbox as a game: its menu (the score, three ways for the other side to play, Play, and Enter for it), the two players beside the board and the colour said as the game starts, the settings behind one button while a game is on, the result with its headline, the run of clean games and its best (a run that beats the best says so, a slip ends it), the row under the board, and the run merged between two devices. The set-up board is turned with Flip the board, under the board at the end of the row of steps (no pair of colour buttons), and left with Back to the menu over the panel. A game that crosses into another line: the Nimzowitsch Defense's order reaching the Italian carries on down the Italian with the book's move expected, the line counted as met, and no game that goes round in circles. |
| `e2e_marks.py` | The marks on known positions in both books (the Borg, the Damiano and its answer, the Fried Liver, the Grob, the Bongcloud, the Jerome Gambit, and openings that get none), how many moves get one, the chip, badge, sign and legend in a lesson, the four signs and their colours in both themes, the marks coming up on the board during a drill and a Sandbox game with the word beside them, the key move's badge staying through the reply; the opening's name with its trail and the tags on the moves that start a named line; the move numbers on the pieces (on from the start, kept with the settings, purple where a line plays a move at another turn), the lesson board taking moves for either side (the line's move, another book line, or the explore board with the engine), one engine readout, a drill that names a move played before its turn, the material beside the board as one list with the queen first and the lead right beside it, and a phone in dark mode. |
| `e2e_course.py` | The first units the way a person would: Home's button starting the first step, the step watched with the arrows and its reasons (a wrong move that doesn't count), the same moves from memory with a slip (Again leads, the step doesn't count) and then clean (the next step leads, and starts where it ended), the unit's page with its two steps, a step's end on a phone; the last step, a game down each of the unit's lines with the other side picking among the lines not won yet: a game with a slip that counts nothing, each line ticked off as it is won, the last one passing the unit and opening the next; the second unit's games starting from White's own first move; a threat set where wrong moves get played out and punished, and no checkpoint anywhere. |
| `e2e_skills.py` | The skill units: Show me the danger, any move that loses nothing accepted, the reason for a wrong move in words (a longer trick move by move, playable on the board), the engine after each answer in a practice set, a unit passed with its second set, and engine numbers from White's side with the words from yours. |
| `e2e_engine.py` | The real engine over local HTTP: the switch in Study, three different best moves with their arrows, the plan at the end of a line, moves for both sides on the explore board by tap and by drag, the engine answering, its line played out, a reload that keeps the position, the note when the page is opened as a file, and the steps on a finished line and a finished missed shot: back to move one and forward again by button and by key, the engine reading the position on the board. A piece moved at the end of a finished line plays on from there on the explore board: by a real click, and by a tap on a phone, at the end and at a step back. The engine's card names the book's move under Your book in a position the book goes on from, from its first search on and whatever the engine ranks first, and has no such line elsewhere. A course unit's steps: a step in the middle of a unit is a finished line with no engine on it (no card, no arrows, no verdict) that steps back through its moves; one of the other side's pieces dragged to a legal square opens the explore board with that move made, the engine on and **Back to the step**; a move of your own does nothing; and the step that ends the unit's line has the engine on by itself, watched or played from memory, at the end and at a step back, with a move for either side playing on. |
| `e2e_accounts.py` | Two browsers against a fake Supabase server as two devices on one account: sign-up carrying local progress along, sync both ways, an outage and recovery, a second account on the same device, the email confirmation, password reset and expired-link flows, and a new player signed up with a chess username whose games are read once, straight after (a hundred games: straight to the findings, with nothing to clear), every tab open once the cards are answered, and an account the old bar of games had turned away read by itself when it signs in again. Settings, the streak, badges, worn items, the level, the tour, the last three games' reviews, the ratings' snapshots and the points for the games drilled reach the other device, even when both change things at once or an older page writes a smaller copy. The leaderboard: this player's row written under their name with their rating, another player read and shown without a bot's mark, and the row taken off when the switch in Settings goes off, a switch that follows the account.  On the phone: the sign-in sheet's sizes, the account's picture in place of the gear, and Settings opened from the account's sheet. The mini games' records on two devices: the higher of every count stands, with its points, and the side they are played from is the newer choice. |
| `e2e_artifact_sync.py` | The same for the claude.ai copy, with a stand-in for its database shared by two browser contexts, the ratings' snapshots, the points for the games drilled, the mini games' records and the side they are played from included. |
| `e2e_versions.py` | The claims check on boards with a known answer; a record made before a line's moves changed stands as it was, with nothing on the page that says the line changed, and takes the new version after the next clean run; two devices merge to the newer version. |
| `e2e_shell.py` | The tab order, no colour switch and both books under every tab (the Sandbox's two rows, Train's two lists of openings, a Black line loading its own book and keeping it across tabs), Settings, and the shell at sixteen widths from a small phone to a wide monitor with the level, streak, settings, help and account showing: nothing overlaps a tab and nothing scrolls sideways; from 1180 points the header is a sidebar fixed to the left for the height of the screen (the brand over the tabs over the player's things, every tab a picture and its name, nothing to scroll to even on a short screen, the page beside it and never under it), and from 900 a tab in the header has its picture too; up to 640 points the tabs are a bar fixed to the bottom with a picture and an uncut name each and targets large enough to tap, clear of the coach and of the page's last line, the document itself not scrolling (the page scrolls inside the app, and the bar is exactly where it was after a scroll to the end) and zoom off; above that they are words in the header. Then a phone at three sizes: on every tab, in a lesson, a unit, Settings and the profile, nothing tapped is under 40 points either way, no text field is under 16px, nothing scrolls sideways, and the shop's Daily shop | Locker is a full row with room around its words. The phone's layout: the line at the end of the page is small, in the middle and at the bottom of the screen even on a short page, clear of the coach; the buttons that lead on run the width of the page; an opening's page has the other openings as one row to swipe; a lesson with many lines shows eight and folds the rest; six buttons under a board are one row. The wordmark, mychessprep.com, is one colour, and under the pointer a letter hops with its neighbours while the bishop leans and the sparks turn. On a phone the name shows wherever it fits beside the corner, a signed-in phone has the account's picture in place of the gear, in the middle of a round target, and Help beside it (in Settings on the narrowest phones), a unit has no arrows to its neighbours and lays open only the step that is next. Skipping to the end of a lesson doesn't count as studying it. A piece under a finger: held it grows on its square (a little more than half, no more), dragged it rides just above the finger with a disc on the square under it, and let go there the move is made; under a mouse it is its own size at the pointer. On a phone at three sizes: no page has a row that swipes sideways; a game has no header and no tabs, the way back at the top and room under the board; a wrong move leaves the page where it was, with the verdict and Why on the screen; a finished game has the steps, the result and Next game in the row under the board; a tap on the slip in the report puts it back on the board with the coach's word; and everything in all of it is big enough for a thumb, the Mini games page, a run and its end included. The eight tabs fit the header at every width, the sidebar on a short screen and the phone's bar down to 320px. |
| `e2e_train.py` | Train over local HTTP: the tab and its page (the opening rating on top, today's five, For you and both books' openings; no board and no list of lines to pick); a time on every card; one or two openings marked **Train this**, the ones that weigh most, with the reason; slips seeded into the record making the first card, at the spot where the branches with the slipped move part, with those branches first; a card for the lines due; no two cards alike; each opening's row with a bar that adds up to its lines and its count due; an opening opened at its first position with its own address, how many lines go on from there, your book's move with its reason and the green arrow, the replies likeliest first, one drawn in blue under the pointer and gone after, a tap down the tree, the arrow key and the list of moves back up, a reload that stays at the spot; a session from memory where a move never played right, or slipped on again and again, is shown first with its arrow and reason and its branch is not counted and comes round again at the end with no help, a moves already known asked with no arrow, a slip that comes round again too, and the end that says which held; a session left half-way kept as the first card, **Carry on**, taken up where it was left and given up from its cross; the engine on the board, its steps under it and its card in the result as soon as a branch is over, and off again for the next; the way back to the spot; a Black opening in its own book, the board turned; a phone with nothing sideways, nothing under 40 points, the board edge to edge and a session's result in the row under the board; no notation. |
| `e2e_help.py` | Help beside Settings at the sidebar's foot and as a **?** in the header, a round target with its label; open with the search focused, seven subjects (the endings among them) and the keys, over twenty questions, no notation; the arrows' question with a swatch for each colour and the marks drawn as on the board; the search (the streak's questions found and opened, the keys found by name, nothing found said so, everything back when it is cleared); Escape giving the focus back to its button, the **?** key from anywhere but a field, a lesson that doesn't step behind it, Settings and Help never open together, Take the tour again; on the narrowest phones Help in Settings, and on every phone the sheet across the screen with nothing under 40 points and nothing sideways. |
| `e2e_board.py` | The labels: over each step under the board with its key, after a moment and then at once along the row, gone when the pointer leaves or a key is pressed, kept inside the screen, none where the button says its name already and no native title beside them, none after a tap; Flip the board with its icon set apart and the **F** key both ways; the bar at checkmate filled with the winner's colour for both colours and on a turned board, with the words under the board; the number's pill and its label; a bar drawn again from where it was; the board with the engine, a lesson and a finished line at eight window sizes from 1000 by 660 to 1920 by 1080, the buttons and the engine's whole line on the screen; six buttons under a board on one row on a phone; drawing with the right button (an arrow dragged, a square clicked, green with Shift and blue with Alt, no piece picked up, the same again taking it off, kept when the board is drawn again with the same position, cleared by a left click and by the next move); a knight's arrow bent like its move, drawn and in a lesson; a drill's board column whole on the screen at four desktop sizes from 1024 by 768 to 1920 by 1080, the way back over the panel and no gap over the board. |
| `e2e_fit.py` | A page with a board is the screen on a wide one: every board page (a lesson, with the engine too, a line drill and one that is over, a unit's step watched and from memory, an opening in Train and a session, the Sandbox's menu, a game and one that is over, the set-up board, the board with the engine, the Endings tab, a step watched and played alone, an ending's whole line and Show me how, a practice set, the opening, skill, deep-dive and endings units) at ten desktop sizes from 1024 by 768 to 2560 by 1440: the page never scrolls, the board's column whole on the screen and never moving whatever is scrolled or wheeled, the panel scrolling by itself; the panel keeping its place when drawn again, back on the way back, at its top on a new place, the bar's line, its fading foot, room for the coach, the Sandbox's Play on the screen and the next game's button brought up at the end of a game; a window too short for the smallest board scrolling with the board whole where the page starts; and in one column the board whole where the page starts. |
| `e2e_social.py` | The ratings and the Social tab: both ratings performance ratings from a few draws against 1000; the opening rating unrated until ten lines (the card says how many to go), then moving a long way with the first games and less later, up with clean lines and down with lines left past their review; what a run with slips is worth (less for a bigger slip, for more of them, for a move missed twice and for a shorter line; nothing at all for five blunders in four moves), and what that does to the rating on an easy line (a small slip costs fewer points than a blunder, one slip fewer than three, a practice game counts against a higher rating, a line put right comes back); records from before runs were graded read as they were; the ending rating up with a hard ending won and down with one that got away, an ending won with a slip or a hint in between; each on its own page with its change and its best; the board best first with no tag but *You*, the coaches with their pictures in their rows, your place, the next badge every hundred points and the players either side beside it; one click on the switch changing the board, and a table that can't be read not read again and again; a rival's day-to-day step small and never under 100; the rating badges earned and kept; each day's snapshot merged as the newer copy; a phone with the bar of seven tabs, nothing sideways and the names whole. |
| `e2e_past.py` | The moves that led here: a line that starts part-way in is played in from move one, a move at a time, in under two and a half seconds, without a sound and without the board moving on the screen, the drill's own first move waiting for it; the keys and the steps under the board go back through the moves and forward again; a board looking back takes no move and counts no slip, and a tap on it returns to the position to play; the moves played since count too; the same start is not played in twice, another one is; a Train session (the first branch only), a unit's step, a practice game from a position set up, a missed shot; a practice set's question is never played in; animations off and the tour's line; a phone (played in, no steps under the board, a tap skips it); a finished line keeps its own steps. |
| `e2e_lines.py` | Your book: the page (the openings by colour, a row unfolding to its lessons and lines, a switch on each), the last word between a line, its lesson and its opening, Undo on a change that carries others away, what Train, today's five and the practice games leave out, everything off with no dead end, a few lines on, a reload, a phone and the keyboard. |
| `e2e_still.py` | The board stays still: its top read every 40 ms through the steps of a finished line and a finished practice game, a lesson with the engine on and the board with the engine, at three desktop sizes and two phones, from three scroll positions; the engine's card keeping its shape while a search starts; and a phone's board from edge to edge. |
| `e2e_mini.py` | Mini games over local HTTP: the tab's page with its three cards, their levels and **Play as** kept across a reload; every square's colour against chess.js, where each square stands from White's side and from Black's, and where a rook, bishop, knight and queen can go from every square against a plain reckoning; **Light or dark?** with the clock driven by the test (the first square up and the clock waiting, a right answer, a miss that costs three seconds and shows the right colour, the keys, the end, New best, Play again on Enter) and from both sides (the board turns after six squares and still takes answers); **Find the square** (a right tap, the corners from both sides, a miss that names the square tapped, the turn with the clock stopped and taps refused meanwhile); **Follow the piece** (the piece going where it can, going dark after three, a right answer worth two there, a miss that brings the piece and its squares back, a new piece every six questions shown once, the board turning with it); what is kept, the points and a badge a game, with the coach's medal held until the run is over; a run left by the bar, by a tab and by the browser's Back dropped; thousands of questions dealt (never a square twice running, a missed one more often, yes and no in balance); two copies merged as the higher counts; a reload, a link straight to a game and a link to a game that does not exist; four window sizes with the board and its rows on one screen; Help's questions and keys; the dark theme; three phones a game (the header and the tabs gone, the board square and centred, the answers and Play again on the screen, every target sixty high); and a new visitor, for whom the tab is open. |
| `e2e_onboarding.py` | A new visitor from the welcome screen to a personal playbook, with the games in `data/games` fetched through a stand-in for chess.com (a hundred of them: read, with no bar to clear) and as a PGN file on a phone, fifty games and then twenty. A card with four systems sits side by side on a wide screen and stacks on a phone. Then nobody who has named a chess account stays locked: an account with a few games, with none, with bullet only and with one game; chess.com answering with errors twice before it answers; chess.com down, **Start without my games**, and the games connected later from Your games with the playbook kept; games that can't be read. Each ends with every tab open. |
| `e2e_packs.py` | Systems: with nothing chosen the playbook is what it always was; the Caro-Kann chosen in Settings swaps the chapters, course units, drills, cards and Sandbox, keeps the other system's progress and switches back; a new player who plays it is offered it; the London does the same for White; the Scandinavian, the King's Indian and the English switch in and out the same way, with their main lines drilled clean. |
| `e2e_daily.py` | Today's five across both books, a streak, badges with the coach's medal held back until a line is over, settings from another device, the explore board stepped back to move one, and the coach's one-line notes: the move that caught you with the line's move, the same move counted when it catches you again, and the note when it holds. Then the streak on hold: eight patterns of days played and missed with the streak and the days left each gives, two devices agreeing, the grey flame, the Today card's Recover your streak, the week's dashed rings, the coach's reminder said once a day with its button starting today's five, and the fifth line bringing the streak back. |
| `e2e_shop.py` | The levels climbed line by line (the points floating up, a card for each level, one held back while a line is played) until level 5 opens the wardrobe; buying and wearing; the tokens adding up; the daily shop: six pieces by kind and a timer, the same shelf all day and a new one the next, a bought piece in the locker and out of the rotation, and a badge's piece waiting in the locker until the badge is earned; the rarities over twelve weeks of shelves (one epic day a week, commons more than twice as often as rares, never a legendary piece); the crate under the shelf and on its own page, and a bought crate that waits for a tap before the reel runs. The fit: every hat on every coach inside its picture with a shadow under its rim, what goes round the knight's neck cut to its outline, a card showing the piece by itself, and the cards' buttons on one line. |
| `e2e_recap.py` | chess.com stubbed with three months of the house account's games: the first check reads all three, past months come out final, the month sits beside the one before, the chart has a tip for each day, Check now reads only what can still change, a failed check saves nothing, the coach says when a finished month is new and opens it, and the claude.ai copy points to the website instead. |
| `e2e_dash.py` | Your games as a dashboard, chess.com stubbed with eight months of a made-up history in which the French loses more than it wins: the first visit reads the newest months and then every month before them once, and a second visit reads nothing again; the tiles, the range, a bar for each month, and a bar that opens its month's recap; the ratings (a tile for bullet, blitz and rapid with the number, the best and the line the stubbed months give, the one played most drawn under them, a tap or the keyboard picking another, the card keeping its height, bullet's games counted nowhere else, the months' ratings kept with the progress, and Lichess's whole rating history read from one answer); the coach's read names the French and offers the Exchange, a player who scores better in open games is offered the open line, and too few games get no read; **Train this one** opens the French in Train; the switch from the card opens Advanced settings with the line picked and wants the username; after it the opening keeps its whole record, says since when the line is new and is not judged; the rows, the lines to work on, an opening's page with its record and each lesson's; the folds of Games; the keys merged between two copies; a phone at 390 and 320 with nothing wider than the screen and nothing tapped smaller than 40; no notation; a failed read keeps the book's own numbers; the claude.ai copy asks nothing of chess.com |
| `e2e_library.py` | The course finished by its last game won and the big moment (shown once, with the badge kept quiet, and its four numbers); the library: the coach's pick, reasons that change when the course record changes, the path of the first course; a deep dive part by part: the boards and their words, games limited to the part, the last game of a part opening the next, a finished deep dive with its badge, each page's link after a reload, and the phone layout in dark mode. |
| `e2e_tour.py` | The tour is three steps that say fewer than 45 words, none about the shop: it starts by itself with the coach pick; there is no way to close it or speed it up (Escape says it is three steps); Next held for a moment behind its bar (the Enter key too) but not on a step come back to; the green arrow's move by hand and with Show me; Back; the last step lights the course's button; no progress left behind; the stamp in the record and on the device; the first-visit tips on every tab and part, one or two short lines each and said once; no second start after a reload; the replay from Settings without the coach pick or the bar, ending where it began, and closed by Escape; and at phone width in dark mode the card as a sheet docked to the bottom of the screen, clear of what it points at on every step, with nothing scrolling sideways. |
| `e2e_review.py` | chess.com stubbed with the house account's newest games and the real engine over local HTTP: the first check keeps the newest three; a game where White leaves the Black book on move two gets the engine's answer, one where the player leaves the White book gets the book's move and why, and one where the queen goes on move seven gets the first costly move; each is drilled (a wrong move punished, the arrow after two, a clean run kept); the reviews after a reload; a new game pushing the oldest out; a pasted game and the question of which side; the coach's word about a game that left the book, with the drill on its button, Train's card for the last game (the bubble quiet on that page) and the once-a-day reminder until the book's line is drilled clean, then the card gone; the Sandbox from the position; a phone in dark mode. |
| `e2e_endings.py` | The Endings tab and the endings course over local HTTP with the real engine: the tab opening on Learn (the unit up next with its steps and its button, the eight units; a unit opened there going back to it and staying under the tab), then Practise; the kinds folded by group, the card that names the next ending and opens its idea picture by picture, a named mate where a move that lets the mate go is taken back, a rook mate won with the exact table's moves (stars, the record, the points, the engine on the board after, and the steps back through the game), a slip taken back with the answer that punishes it and the arrow on the second miss, a hint in a game (which piece, then the arrow) and a win with it played but not clean, a king and pawn draw held, a Lucena won and a Philidor held, a bishop left to be taken, one of the house player's own endings; the one Course page (the endings under the openings, no switch; back from a unit lands at them), the endings among the library's picks, chosen by what slipped; the level (the kinds Everything deals at 1510, Easier and Harder), a unit's endings to win near it, a pawn ending from a real game solved with its own replies, Show me how played to par with why each move is played and then Try it yourself, Show me how with the engine's moves, every way back (a unit's Home, the units either side, a unit game's crumb, Endings), and the same course for a player with a playbook of their own with nothing of the house player's games in it; the course's eight units, each a line cut into steps with a rule, a reason for every move and a practice of its own; a draw held a step at a time from the lone king's side to the stalemate, where every other move loses, and in the Philidor position a move that also holds taken as no slip and the step's own played in its place, the whole win alone to the queen, and a checkpoint passed in a unit that is gone keeping its points; each unit's steps and then its endings to win alone until it passes; deep links, the merge of two records, a phone in the dark, and no Endings tab for a new visitor. A mate taught a step at a time (the rook mate): the unit lists its steps by name and then the whole mate; a step's line shows its name, its rule and the reason written for each move, with the cage drawn, counted and equal to the build's; the step does not count when watched; **Your turn** plays it alone with no arrow and no cage, a slip answered and taken back, the second one on a move showing the arrow and keeping the step from counting, a move as good as the step's taken as no slip with the step's own played in its place, a hint (which piece and the step's rule, then the arrow) keeping it from counting too, and the step done once played without; no engine between a line and its practice; then the whole mate alone with no arrow, Show me how on it with the steps' reasons, and two more rook mates near the level passing the unit; a rook mate won in the tab counting for the unit too. The header row on Learn and on Practise (the switch in the same place on both, the course's pips, the ending rating once, the row whole at four widths). Bishop and knight as a method: eight steps, one a side line; in a step watched the rule's name as each move's headline, why their king went where it went, the squares a move is about ringed and the squares their king can step to drawn and counted; alone, the reasons with no picture named, a slip that names the rule and a hint that names the rule and the piece; the side line from its own position; the whole line alone answered with its own defence, won in its 31 moves; Show me how with the same notes; and a pass of the unit as it was, kept. A unit's steps and the engine: the first two steps over with no engine on them, their king's other moves there to drag (the board opening a move back with that one made), and the last step with the engine on. |
| `e2e_why.py` | The coach's word on a wrong move, over local HTTP with the real engine: an order slip named as one, a quiet early move with what the board shows, what it costs said without the engine's name and the book's note in full, both moves as arrows, what to do now said first (the move went back, the green arrow breathes, the status row and the floating coach step aside), the order as three chips, a sound move called sound with its opening's name, one slip counted however many tries; a blunder with its sign, the answer that punishes it and Show me, which plays it out, takes no move meanwhile and puts the position back; a move the book warns about, with the book's own words; the same in a Sandbox game; on a phone the page does not move, the verdict and what to do now are on the screen under the board, Why goes to the reasons and hides once they are in view, Show me brings the board back, and on a screen too short for the verdict the pill at the bottom says See why; and the board's reasons alone when there is no engine. No notation in any of it. |
| `e2e_nav.py` | Getting around, on the website's page with places as paths: the browser's Back goes from a lesson to its unit to Home, from another tab to Home, and closes an open sheet; the page's own button uses up the same entry; a new place opens at its top in the same breath and the way back returns to where the page was left; the bar with the way back stays at the top of the screen with a full-sized button (1280 wide and a phone); a Sandbox game and the board with the engine have theirs over the panel, as wide as it and named for where it leads, Back leaves a game for the menu, and no line is drawn over a board; a link straight to a unit has nothing under it; every `:hover` rule sits inside `@media (hover:hover)`; on a phone the Sandbox's menu is the page, three rows that fold open one at a time with what is picked beside each name, the openings wrapping and none to swipe, and Play at the bottom; a game has the screen to itself (no header, no tabs, the bar that leaves at the top); a finished game has not moved the page and has the result and Next game in the row under the board; scrolled down to the report, the pill at the bottom is Next game. |
| `e2e_pwa.py` | The website as an app: the manifest and every icon it names, addresses from the site's root, the status bar's colour following the theme, the site's own address in what a shared link shows and the forward from the old one; the service worker keeps the page and the engine on the first visit, the app opens with no connection with its progress, the engine runs from its kept files, a newer page replaces the kept one, a changed manifest is read at once and a changed picture the time after, and requests to other hosts are never answered from a copy; clean addresses (every place by its path, Home at `/home` with the old `/course` and `#course` still opening it, the mark going home, a reload that stays, Black's lessons under `/black`, old `#` links rewritten, a path that is no place, the engine and the manifest from a deep path, a deep path opened with no connection, and `#` addresses on any other host); Install as an app in Settings (the browser's prompt, the two steps on an iPhone, nothing inside the installed app or on the claude.ai copy). |
| `ideas_check.js` | The move explainer under Node: known positions (a threat, a guard, the aim at f7, a mate threat made and stopped, a pin, a trade, a recapture that wins nothing, a fork, castling, the answers that punish a wrong move), a position for every phrase of a move set against the book's move (a pawn in the bishop's way, a square the line needs, an edge pawn, the queen first, a piece moved twice, a threat left standing, the f-pawn, a shot missed, the king moved, no new piece, and a good square with nothing to say), then every move of both books, with no notation in any line. |
| `analyze_check.js` | The game analysis on `data/games`, checked against known facts; a King's Indian player's games are read against that system, and again at once when another is picked. |
| `cage_check.mjs` | The cage under Node: every line of a mate taught a step at a time is played through, and the page's count of the squares the lone king can reach after each move is held to the build's; then positions known by hand (two squares on the edge, a rook's box, a stalemate, a check, a mate). A line that counts the squares their king can step to in its place (bishop and knight) is held to the build the same way, and to their king's own legal moves. |
| `nudge_check.mjs` | The reminder-email rules on made-up progress records: a streak counted across missed days as the page counts it, the last night on hold, the night before a hold. |
| `pipeline/lint_counts.py` | Not a browser test: every count this README quotes (the table at the top, the course and library totals, the systems) worked out again from the built books. `assemble.py` runs it and fails on a stale number; `--write` puts them right. |

</details>

## Credits

- **[Stockfish](https://stockfishchess.org)** 17.1 produced every evaluation and move check in the books (GPL-3.0; not included).
- **[Stockfish.js](https://github.com/nmrugg/stockfish.js)** 19 by Nathan Rugg and Chess.com, a WebAssembly port of Stockfish, is the engine in the app (GPL-3.0; unchanged release files in [`docs/engine`](docs/engine) with their license and a link to the source).
- **[chess.js](https://github.com/jhlywa/chess.js)** 0.10.3 by Jeff Hlywa supplies the rules on the explore board (BSD-2-Clause; inlined with its notice).
- **[lichess-org/chess-openings](https://github.com/lichess-org/chess-openings)** supplies the opening names: the name of every position, in the book or off it (CC0; unchanged in [`data/openings`](data/openings)).
- **The [lichess puzzle database](https://database.lichess.org/#puzzles)** supplies the rated endings and mates from real games, with their ratings (CC0; the ones picked are in [`data/endings/puzzles.json`](data/endings/puzzles.json) with their puzzle ids and game links).
- **[Maia Chess](https://maiachess.com)** by the University of Toronto's Computational Social Science Lab supplied the human move odds. See McIlroy-Young, Sen, Kleinberg and Anderson, *Aligning Superhuman AI with Human Behavior: Chess as a Model System*, KDD 2020. Weights are not included.
- **[lczero-training](https://github.com/LeelaChessZero/lczero-training)** provided the policy index used to read Maia's output.
- **[python-chess](https://github.com/niklasf/python-chess)** by Niklas Fiekas handles move generation, PGN parsing and engine communication in the pipeline (GPL-3.0).
- **The Italian chapter** of the White book is rebuilt from a Lichess study by my coach, Aleks_Ra (2022).
- **Fonts:** Barlow Condensed and Barlow (SIL Open Font License), served by Google Fonts.
- **Games:** my own games on chess.com. Opponents appear under their public usernames.

## License

The code and the written content are released under the [MIT License](LICENSE). Stockfish, Maia, lczero-training and python-chess keep their own licenses. The two engine files in [`docs/engine`](docs/engine) are Stockfish.js under the GPL-3.0; the app runs them as a separate program in a web worker and talks to them over the UCI text protocol. chess.js keeps its BSD-2-Clause license.
