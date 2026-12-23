# Deadlock Remake — Decisions

Nov 24, 2026 · @Steve

This doc holds choices for the web remake. The original game's rules live in Doc, which records only what DEADLOCK.exe v1.31 does; nothing here changes it.

## Remake notes

These notes were moved out of the Rules Spec on 2026-11-24. Every row is decided since the design chat of 2026-12-19; its other decisions follow in the next section.

| Topic | Note | Moved from | Status |
| --- | --- | --- | --- |
| Assets | The original images, videos and audio are private reference for redrawing the art in a new style. The remake must not ship them. | Assets intro | Decided |
| Fuel Depots | Follow the code: no ground movement bonus; they only refuel aircraft. | Formulas 12 | Decided |
| Grid generation | Exactly as the original: each territory's 6×6 grid is made at random with the original's draws, and the only fairness rule is the 8-land-square minimum. Fairer starts can be a later option. | G11 | Decided (Steve, 2026-12-19) |
| Turns | One server holds the game and works everything out. All players play the same turn at the same time. As in the original (T1), each order takes effect when the server receives it; orders are not held back until the turn ends. The server resolves the turn once all players have ended it or the timer runs out. | Turn structure | Decided (Steve, 2026-12-19) |
| Battles | The server resolves battles at the end of the turn and stores only the seed, the starting units and the result. The browser replays a battle by running the same C# rules, so the rules are written once. A replay always shows the battle that counted, also with a third colony in it, where the original’s replay could end at another tick (Formulas 21 .65958). | Formulas 21 | Decided (Steve, 2026-12-19) |
| Random numbers | Use the original's generators with the same draws in the same order, so that a seed gives the original's world, the recorded turns serve as tests, and server and browser replay battles identically. | Formulas 30 | Decided (Steve, 2026-12-19) |
| Commands | As in the original, every action of a person or a computer player is a command, applied in one place on the server. One code path serves single player, multiplayer and replays. | Appendix | Decided (Steve, 2026-12-19) |
| Computer players | Exactly as the original: its ministers, personalities, order of thinking and weaknesses, checked against the recorded turns. The ministers run one after the other in the original’s order, not as independent services. Smarter opponents can come later. | Formulas 33 | Decided (Steve, 2026-12-19) |
| Network play | Network play uses SignalR. Players only play other copies of the new version, never an original copy, so the original's byte-level network transport (Net\*, Mplayer, TEN, modem) is not traced or reproduced. | Steve, 2026-12-06 (question open since session 65) | Decided |
| Random streams in network play | Settled by the row Turns: only the server holds the game’s random streams, so no tick count is shared between clients and no client works out the game from its own data. In the original every machine does so and all must stay equal (Formulas 30 .496108; a sale between colonies, 0x44604e and 0x445fd6). | Formulas 30 | Decided (Steve, 2026-12-19) |
| Endless border-battle rescan and off-field path flood | Guard both: stop the endless rescan of border battles by skipping that pair of territories and going on with the next (it happens with an ocean territory whose invaders from it are all land units, with an aircraft out over it; or a covert unit that names the attacking side while no other unit of its colony crossed, found by the emulator in session 180, Rules Spec .620249; or a ship that holds a land territory as the one it came from; or a turn whose 839 battle units are used up, .286617). The rule is the same for every cause: a border battle that is not fought ends its pair of territories. A battle that was fought and left units of both sides is fought again, as in the original (item 4.12). And treat a battle square off the field as impassable in the path flood. The original hangs in the first case and in the second reads the battle memory past the field as path costs (Rules Spec .286617, .263904, .614698). | Review queue, session 178 | Decided (Steve, 2026-12-17) |
| Timer and interface random draws | Draws made by the timer and the interface (the copy check on every 66 ms tick from turn 20, the advisor idle clips, sounds, the message pick 0x42a970) use a random stream of their own, so a computer turn’s draws follow from the seed alone. The original makes them from the first generator, which the computer turns also use, so its turns depend on wall-clock time and interface state (Rules Spec Formulas 30 .496108, .276379, .490157). Which stream any other draw uses is in the row Which random stream a draw uses. | Review queue, session 179 (cold read of system 12) | Decided (Steve, 2026-12-17) |
| Which random stream a draw uses | A draw that the game itself makes (the setup, the turn, a computer player) comes from the game’s stream, at the moment the event happens, not when a message is shown. This holds also for draws that only choose a text or a clip: the text of a computer player’s notice (0x42b010), the 1 in 2 of every war declaration (0x4144d0), the taunts (0x4155bf, 0x415625, 0x4156a4, 0x4156c3), the comment (0x4153a3) and the war and peace rolls it brings (0x415a2b, 0x415a61), the clip of a computer player’s answer (0x42aa78), the copy check of each orders step (0x4362da) and the preselected races of the race screen (0x45bb33, 0x45b91e). A draw that depends on the screen, the clock or what a player opens or sends comes from the separate stream: drawing, animation, music, sounds, battle playback, the clips of dialogs and of a player’s own message, and the Terrain Color (0x43d89f). Where such a draw still changes the game, the server makes it and saves it: the technologies the Skirineen offer (0x427412) and the turn of the next black-market visit (0x42b4e0). The number checks between computers (0x44243a, 0x4466a6) and all draws of loading a game are not made. | Twelfth check of the rules (Rules Spec .428165) | Decided (Steve, 2026-12-23) |
| Stack bytes the code never wrote | Where the original reads stack bytes it never wrote, the remake uses 0: the site value of the computer players’ site search for every building that is no farm, mine or power plant, housing and the War minister’s value to beat included (Rules Spec .301634), and the uncleared count arrays of 0x41684e (.332263). The exe cannot give the original’s values: they are whatever earlier calls, Windows included, left there. | Review queue, session 179 (cold read of system 12) | Decided (Steve, 2026-12-17) |
| Early command 50 in network play | The remake holds command 50 until the world and the world picture are built. In the original, a machine other than the host that is still building them applies a command 50 that arrives early (when a player leaves before the host’s sync ends, or the host’s quit flag is set during its wait), and its random-number check then draws from the second generator in the middle of the passes, so its world and every later second-generator draw differ from the other machines’ (Rules Spec .428165, .150875). | Review queue, session 179 (open item O034) | Decided (Steve, 2026-12-17) |
| Timing reference | Screen recordings of the original are wanted, later, with the play runs (rewrite\\review\\PLAY\_CHECKLIST.md), as the reference for animation, video and sound timing, which the exe does not give. | Review queue, session 178 (open item O088, L20) | Decided (Steve, 2026-12-17) |

## Decisions of the design chat, 2026-12-19

Steve decided every row. D numbers are rows of DESIGN\_QUESTIONS.md; other numbers are items of PACKAGE\_GAP\_REVIEW.md.

| Topic | Decision | Question |
| --- | --- | --- |
| Art of the first version | The first version uses the original art, in Steve’s private copy only, so that screens can be compared with the exact captures pixel by pixel. Redrawn art later replaces it file by file, with the same size, anchor point and frame count. Nothing goes public until every file is replaced. | D001 |
| Computer players and waiting time | The separate stream for timer and interface draws stays. Computer players’ orders then do not repeat a recorded game move for move; a test sets the recorded starting number first. Each game has its own streams, seeded when the game is created and saved with it. | D003 |
| Saved games | Everything is saved: all state in the Rules Spec list .958866, random streams included. A loaded game goes on as if it had never been closed, and a new game always starts clean. Loading again and giving the same orders gives the same result. | D004, D007, 2.8, 2.11 |
| Refused Select Building in the tutorial | The pointer stays empty and nothing can be placed. If an original save with a building of type 0 is read for a test, its square counts as empty. | D005 |
| Messages 64 and 65 (defectors) | Both show the values their text asks for: the number of colonists, the colony they left and the technology they brought. The defection rules stay the same. | D006 |
| Labels and group boxes | All option labels and all controls stay visible where the game puts them, also in dialogs 13100 and 8975. The places that differ from the Windows 11 captures are listed as known differences. | D009 |
| Faults that crash, hang or damage memory | The remake does what was meant. Normal rules and numbers stay the same. The cases are listed under Faults the remake corrects. | 4.1 to 4.11, 4.14, 4.15 |
| Faults with a clear but odd result | The first version copies them all. They are listed under Faults the remake copies, to choose from later. | 4.12, 4.13, 4.18 |
| End of the game | A win or a defeat always shows its message and movie and ends the game, whatever the Change Borders setting. Messages 90 to 96 no longer depend on that setting. | 2.1, 4.20 |
| War with nobody | Copied: when William the Cool or Spyder the Spoiler finds no enemy, the colony counts as at war from then on and does not choose an enemy on its own again, unless it becomes Psycho Psusie with no Attack or Ghosts task force, which ends that war (0x411ad6). The declaration to nobody is not sent, but its 1 in 2 draw is still made (0x4144d0), and when that draw is even, the draw that goes with showing the notice is made too, though nobody gets it (0x42b010, .343381); the remake makes it at once after the 1 in 2 draw, from the game’s stream, and does not wait for the moment a message would be shown. Its side effect is copied too: the odds of the colony one slot lower toward player 6 become −1, so in a game of seven that colony then prefers player 6 as its enemy (0x4144f2, .342651). | 4.3 |
| Drawing faults | Drawn correctly: no stray border lines on maps 40 blocks wide or high, no missing roads, and every unit of a battle visible, also above 149. | 4.19 |
| Diplomacy replies | The server works out every reply of a computer player at once, in the original’s order and with its odds. No reply depends on whether a message was shown. | 2.9 |
| Landing screen | Only the first OK counts; each colony gets one home territory. | 2.13 |
| Loading the autosave | It opens with the player’s orders as they were, and the player can change them and ends the turn. The computer players keep the orders they gave. | 2.5 |

## Faults the remake corrects

Steve decided the rule on 2026-12-19: do what was meant. The last column applies it to each case; Steve has not reviewed it case by case.

| Item | Fault of the original | What the remake does |
| --- | --- | --- |
| 4.1 | A route with more than 50 entries overwrites the routine’s own values, and from 52 entries on its return address, which the closing 0 or the 53rd entry overwrites (0x422f02, .286314). The other route list, 0x4b6820, has room for 50 entries and overwrites the task force records behind it (.323376). | Neither list has a limit; the same territory is picked from the whole list. |
| 4.2 | Arrow keys or F in a paused or finished battle overrun the list of drawn sprites (O032). | The list is emptied before every redraw. |
| 4.3 | Messages read the race name of a colony that does not exist (O041). | No name is read; the message is worded without a colony. |
| 4.4 | Militia and forts in an unowned territory read the race of player record 255 and the unpaid flag of player record −1 (.239456). Steal Resources there reads the race of player −1 (0x450f76-0x450f88, .59058). | They use the neutral values of the race table and count as paid. Steal Resources uses the neutral value too. |
| 4.5 | New Game or Quick Start after a cancelled Load Game starts with settings of 255 (.422294). | A cancelled load leaves the settings as they were. |
| 4.6 | Next Territory from the last territory reads one record too many (0x435b3f). | The search goes on at territory 1. |
| 4.7 | Territory record 0, which is not on the map, can be chosen for a spy report (0x4264ae), a mercenary ship (.810107), a Spy task force (.332263) or as the random destination of an Explore task force (.321353). | Record 0 is never offered, chosen or counted. When Explore draws 0, the draw is used up and the task force has no destination that turn. |
| 4.8 | A computer slot that the route search does not reach gets no personality, and the first orders crash (.639921). | Slots left over get the next personalities of the same row of the table, lowest slot first. The original measures the way from the home of the player at each computer (0x4417ff-0x441815); the remake measures it from the home of the player who created the game. |
| 4.9 | The block list of a territory with more than 48 blocks shares its bytes with the first squares: at world creation the squares are written over the list, and later readers take square bytes as block addresses (.447331). | The list has room for all blocks. The map stays the same. |
| 4.10 | An aircraft target or an occupied mark off the battle field reads other memory (.255523, .614698). | A cell off the field has no road, no cover and no mark. To be checked against the recorded battles when it is built. |
| 4.11 | The target search of the OwnSeas task force can repeat without end (O006). | The search ends as soon as it marks a territory as refused that is already marked, because later passes would then choose the same again (.336404); where a later random draw could still have ended the repetition in the original, the remake does not wait for it. The task force then has no destination and no attack that turn, and wants what the original wants at that point: 3 warships and no aircraft, so the aircraft it has are released (0x41eeb7). |
| 4.14 | Energy supply divides by zero with a negative stock and no need (.51784); a route search can start from an address that was never set (.323992). | With no need, the supply is 100% and a negative stock becomes 0, as in the original just before it divides (0x43fc53-0x43fc58). Without a start, no player and no territory are named. |
| 4.15 | From the 26th successful Poison Land mission while no random events run (Random Events off, up to turn 8, or the tutorial), the event overwrites the Skirineen deal log (O008). | The event is dropped and the deal log stays intact. Messages and experience are given as before. |
| 4.17 | No music starts while Windows has been up for about 25 to 50 days (.736495). | Does not arise: the remake uses its own clock. |
| 4.21 | The unit limit check of a sea territory repeats without end when more than 9 non-air units go down with the ships it disbands, for example with 7 full Sea Transports (.201624). | The check of a category ends when no unit of it is left to disband. Every other result stays the same. |
| 4.22 | The Labor minister’s wanted list has 12 places and no limit; a 13th entry in one turn (a Farm and 12 Museums) overwrites its count, later ones the research wishes and turn counters (.308995). | The list has no limit; every entry stays in it and nothing else changes. |
| 4.23 | With 32 or more continents the world build never ends, because the masks of linked continents hold 32 bits (.448687). | Every continent gets its own number and record, and the links have no limit of 32. The landing score (0x45cc32) and the War minister’s choice of buildings (0x41b43a, 0x41b50e) have none either; the row for the whole colony stays apart from the continents. |
| 4.24 | Debug dialogs Minister Stats and AI Task Forces: the search for the next computer player can run without end in a game with none; a negative minister weight typed there stalls the share-out of workers (UI .42140, UI .72165, .298781). | The search ends after one round of all players. The share-out also ends when no minister that still asks has a weight above 0. |
| 4.26 | Start of a network game: when a player leaves before the race screen, the race round can go on without end, or colonies get no landing pick (.149529, .227714); a pick that arrives before a slower machine has made the pick before it leaves that machine waiting for ever (.149529); a player whose race is not in the network save can leave without the others being told, and a player can still join after the start, so the others wait for ever (.150875). | The race and landing rounds go over the colonies still in the game. When the first picker drawn (0x45bb12) has already left, the next colony still in the game, in slot order, picks first; there is still only one draw. Every leaver is announced to the others. A pick counts only after the picks before it. Nobody can join once the game has started. |
| 4.27 | Loading a saved game with a colony that got no personality (type 127) stops the program (.639921). | That colony becomes an ordinary computer colony, of type 3 + (slot mod 4), as the original gives to unclaimed colonies of a network save (0x410510). |
| 4.29 | The search for a warhead launch site can read address 0 and stop the program, when a route of one entry is followed in the list by old entries of longer routes (0x41a35a, .341202). | The closing 0 in entry 1 is passed over. The old entries still count as in the original, so the list is kept between searches and saved with the game. |
| 4.30 | Units numbered 0x8000 and up, after 10,240 (player 6) to 22,528 (player 0) units and buildings of one colony, are dropped from their task force at every check, and the needs count writes outside its table (0x41b78c, .320042). | They are ordinary unit numbers: such a unit keeps its place in the task force, it is never taken for a wanted class, and nothing is written outside the table. |

## Faults the remake copies

These are the candidates for later improvement. The first version behaves as the original does.

| Item | Behavior of the original | Where |
| --- | --- | --- |
| 4.3 | William and Spyder can be at war with nobody. | .342651 |
| 4.12 | Mind Control with a third colony in a border battle miscounts the units alive; a border battle that leaves units of both sides is fought again. | 0x42eaec, 0x42f5ee |
| 4.13 | A unit disbanded while boarding leaves a link that the next new unit takes over; unit numbers repeat after 2,048 units and buildings of a colony. | .224930 |
| 4.18 | Computer skill has no effect on who lands first. | .227714 |
| 4.18 | Row 22 of the race table is never used. | .139729 |
| 4.18 | The Gov. minister never sets the start of its upkeep amount. | .297342 |
| 4.18 | Farm and Museum steps of the build-up scripts ignore their counts. | .355010 |
| 4.18 | Uncloak and Mechanical Sabotage missions never end. | .184355, .184701 |
| 4.18 | The length of Poison Land is never read. | .185301 |
| 4.18 | A technology that is still chosen after it was learned is learned again every turn. | .209921 |
| 4.18 | The +2 attack bonus of the battle unit pick never applies, and a tie-break in the target choice never runs. | .235217, .236866 |
| 4.18 | William queues a Colonizer in an unfinished City Center. | O009 |
| 4.18 | An upgrade from a 2 x 2 building can produce twice in one turn. | O013 |
| 4.18 | A scandal can push morale below 0. | O065 |
| 4.21 | When too many full Sea Transports share a sea territory, squads on the 3 ships that stay are disbanded too. | .201624 |
| 4.25 | A turn’s 33rd battle takes the first battle record again, and a record used again keeps the seed and the Command Corps bonus of the battle before. | .198867, .255389 |
| 4.25 | A third colony’s Command Corps in a border battle gives its bonus to the attackers, not to that colony. | .255389 |
| 4.25 | A scandal’s cut below −128 makes morale wrap round to a high value. | .541747 |
| 4.25 | Large amounts wrap at 16 bits: Steal Resources from a stock of 43,691 or more, a turn’s production above 32,767, and research points. | .435527, .800764 |
| 4.25 | The Defense minister’s value of a territory grows with every square and can wrap past 32 bits. | .302985 |
| 4.25 | The Labor minister can place more workers than it was handed. | .310175 |
| 4.25 | A demolition rebuilds the roads of record 0, not those of its territory. | .153048 |
| 4.25 | Technology 0 (Nothing) can be learned from defectors and stops a later theft. | .188461, .435527 |
| 4.25 | Group orders give every unit the clicked unit’s battle order, also one it may not have, and its mission and retreat percentage (0x456740-0x45674f). | .168385 |
| 4.25 | Ground units that are destroyed or leave the field after moving, and ships that leave the field, leave their last cell marked as occupied. | .614698 |
| 4.25 | A second Attack or Ghosts task force against the same enemy is never ended. | .357323 |
| 4.28 | A computer colony that lost its home territory still judges a home continent and a home land group: continent 0 (change of personality) and land group 0 (Expand task forces, aircraft orders). On the largest maps the original reads other memory for them; the remake uses 0 on every map size. | .460592, .301634 |
| 4.31 | The Last Player countdown does not start when a player leaves and only one colony has still to end its turn. | .149157 |

## Decision log

| Date | Decision |
| --- | --- |
| 2026-11-24 | The Rules Spec records only what DEADLOCK.exe v1.31 does. The code beats the manuals and play; remake choices live in this doc. |
| 2026-12-06 | Network play uses SignalR; the new version plays only against copies of itself, never an original copy. The original's byte-level network transport does not need tracing. |
| 2026-12-17 | Five remake decisions from the review queue (Remake notes rows): guard the endless border-battle rescan and the off-field path flood; a separate random stream for timer and interface draws; 0 for stack bytes the code never wrote; hold an early command 50 until the world and world picture are built; screen recordings of the original as the timing reference, with the play runs. |
| 2026-12-19 | Design chat: all open rows of DESIGN\_QUESTIONS.md, the Proposed and Open rows of the Remake notes, and Part 4 of the gap review decided (see Decisions of the design chat). |
| 2026-12-22 | Item 4.21, found in the check of the rules, added under the two rules of 2026-12-19: the endless unit limit check at sea is corrected; the extra squads it disbands are copied. |
| 2026-12-22 | Items 4.22 to 4.25, found in the ninth check of the rules, added under the two rules of 2026-12-19: the full Labor list, the 32 continents and the debug dialogs are corrected; eleven odd results are copied. Rows 4.1, 4.4, 4.7, 4.9, War with nobody and Stack bytes made exact; Explore no longer goes to record 0. |
| 2026-12-23 | Items 4.26 to 4.28, found in the tenth check of the rules, decided by Steve: the start of a network game and the load of a colony without personality are corrected; a colony without a home is copied, with continent and land group 0 on every map size. How the searches of rows 4.11 and Endless border-battle rescan end, the wider limits of row 4.23 and the notice draw of War with nobody are decided too. Rows Stack bytes, 4.1, 4.22 and 4.25 made exact. |
| 2026-12-23 | Items 4.29 to 4.31, found in the eleventh check of the rules, decided by Steve: the warhead launch site and the unit numbers from 0x8000 are corrected; the Last Player countdown is copied. Also decided: what the task force of row 4.11 wants when the search ends, when the notice draw of War with nobody is made, and who picks first in row 4.26 when the picker drawn has left. |
| 2026-12-23 | Found in the twelfth check of the rules, decided by Steve: which random stream a draw uses (new row); every border battle that is not fought ends its pair of territories, whatever the cause; the route list 0x4b6820 has no limit either (4.1); Steal Resources in an unowned territory uses the neutral race value (4.4); the personalities go by the distance from the home of the player who created the game (4.8). Rows 4.14, 4.15 and Group orders of 4.25 made exact. |
