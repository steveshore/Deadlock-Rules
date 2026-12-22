# 2 Turn flow, timers, random numbers, network

<!-- made by rewrite/tools/docs.py from spec rev 2398, UI doc rev 917, tracker rev 304; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/02_turn_flow/README.md](../pseudocode/02_turn_flow/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Turns (Turn structure T1 to T8; Formulas 34): all players give orders in the same turn, and each order takes effect as soon as the game receives it, first come, first served. A player ends the turn with End Turn (command 48) and can take it back (command 54) until the turn resolves, which happens once every colony has ended it. Two optional timers (T2, 0x43611a) end every colony's turn not yet done when they run out. At the end of the turn conflicts are settled by fixed loops: territories in map order, units in creation order, players in slot order.

The turn loop (F23.2, main routine 0x442dd1) runs the start-of-turn steps (random events first, 0x448774 at 0x4431aa: after the previous turn's resolve and the turn number's increase at 0x443411, and on turn 1 too), the orders (0x4362ca: the human colonies' units move toward their destinations and the local player gets the turn-1 greeting or a Skirineen visit that is due, then the computer players, then the wait for humans), and then the resolve steps in the order of Formulas 23: missions first pass, the economy step (0x4404a9, passes L-1 to L-16, F23.5), battles, unit upkeep, bar refresh (F23.1) and missions second pass, then the territory refresh (F23.4, 0x441fd2) with captures, visibility (F23.6, seen levels 0 to 4) and victory checks. The rules of each step are in its own system; this file holds the order and the step routines.

Random numbers (Formulas 30): two generators. The first (0x440696, seed 0x4dd924) is a linear congruential generator seeded from timeGetTime at start-up; it serves mainly the computer players, dialogs, clips, sounds and battle playback, and from turn 20 the copy check 0x42fe65 draws from it on every 66 ms timer tick, so its stream depends on running time. The second is the runtime library's (0x4636fc), with a random number below n (0x440678) serving riots, events, missions, experience and new-game placement, and a 32-bit variant (0x4636e0) for the game and world seeds.

Every action of a player or a computer player is a command (Appendix: All actions are commands): sent through 0x445300 or 0x446945 and applied by the one receiver 0x44717a, whose table lists each command type with its handler and rule. The network commands (T8) only run the session: joining, sending the setup, host changes, the random-number check and network saves; a colony that leaves is removed at once (T7, command 13).

Read in this order: Turn structure, Formulas 34, Formulas 23 with F23.1 to F23.6, Formulas 30, then the command table and See also. Setup before turn 1 is system 1, the message system and the dialogs system 13, saving system 16.

## Rules (spec catalog)

### [.17903] Turn structure

[.17918] All players plan at the same time; the turn resolves once everyone has ended it (0x446463, 0x445380, 0x4361bc).

<!-- table .148795 rows .148796 .148811 .149157 .149413 .149529 .149923 .150145 .150327 .150875 -->
| # | Rule | Tag |
| --- | --- | --- |
| T1 | Everyone gives orders in the same turn, and each order takes effect as soon as the game receives it (Formulas 34). A player ends the turn with End Turn (command 48, 0x446463). Until the turn resolves, a player who has ended it can take it back and keep working (command 54, 0x445380). Both commands carry the turn number: one sent for another turn is ignored and only writes a line to DEBUG.TXT ("Bad End Turn in NetTurnDone", 0x446471; "Illegal un-end turn", 0x445399), and a take-back for a player whose turn is not ended is ignored the same way (0x44538c). The turn resolves once every player has ended it. | Exe |
| T2 | Optional timers: Auto End starts a countdown at both network sync points of every turn (0x442517 in 0x4424e5: at the turn start, 0x4431d3, and again after the autosave, 0x443346; the one started after the autosave runs through the resolve, where only the battle view checks it, 0x4257e3-0x4257fa, and if it runs out there it marks every colony in play done through 0x4464b1, 0x43616a, marks that the next turn’s first sync clears); Last Player starts one when every colony but one has ended its turn and no countdown is running (0x4361eb). The countdown runs on the Last Player length whenever Last Player is on, otherwise on the Auto End length (0x43611a), so with both on every turn ends the Last Player length after it starts and the Auto End length is not used. The countdown counts real time from its start (timeGetTime against the start time 0x4d1e88, 0x43611a) but is checked only on the ticks of the map-area window's 66 ms timer (0x4257c9, F37.6): in the world and settlement views only while the players give orders (0x425818; flag 0x4bf68c, set at 0x443287 just before the orders step and cleared at 0x443300 after the autosave), in the battle view on every tick, also while Pause Battle is on (0x4257fa), and never while the pop-up or dialog movie window is open (0x454219 at 0x4257da; the advisor box does not stop it, nor does a modal dialog such as Select Building, whose message loop is Windows’ own and passes the timer’s ticks on to the map-area window (BWCC32.DLL’s DialogBoxParamA hands every dialog unchanged to USER32’s DialogBoxIndirectParamA, from the Windows copy of BWCC32.DLL at RVA 0x1ac09; Microsoft’s About Dialog Boxes, SetTimer and EnableWindow pages)). So the Auto End countdown, started at the network sync of the turn start (0x4424e5), also counts the time the turn-start steps after that sync take, and a countdown that runs out while it is not checked ends the turns at the first check after. It stops only when the turn ends (0x43640f): taking back End Turn does not stop a countdown already running (0x445380 leaves the flag 0x47a748 set), so when it runs out the colony that took it back has its turn ended again (0x43616a). When it runs out, the game ends the turn of every colony in play that is not yet done at once (0x43616a: each through 0x4464b1, which sends command 48). Command 53 (receiver 0x44533e: every player's turn done) is sent only by 0x44535b (game master only), which nothing calls. Each length is 3–960 seconds; defaults Auto End 30, Last Player 60 (F18.1). | Exe |
| T3 | Battles are calculated after the turn ends and can be replayed from the Combat Report (Formulas 20, 21). | Exe |
| T4 | Start of game: each player picks a race (command 47, 0x45bc7c), then a landing territory, which becomes their home territory (command 46, 0x45ccc4). The landing territory must be land, unowned and not next to a territory a colony owns, unless no such territory is left; players pick in turn from a random first picker (F29.1). When the Select Your Race dialog (9800, 0x45bcef) ends with 0 (only from its init: its timer could not be started, or the program is already closing, 0x45bae8, 0x45baa6), each colony in slot order is instead given a random race that no colony holds at that moment (0x45b76c: a random race 0–6, moved up with wrap-round past races in use); after a timer failure the init still goes on (0x45baed-0x45bb5c): in a network game it draws the first picker ("RaceInit", random below the player count, 0x45bb12), it draws a race ("RaceInit", random below 7, 0x45bb33) before the fallback races are drawn, and it stores the first picker in the race-pick order that sets the landing order (0x57f2c4, cleared at 0x45bab4 before the timer; 0x45b834), so that order holds the first picker in entry 0 and 0 in entries 1 to 6; a landing screen that does start then lets only slot 0 and that first picker pick (only slot 0 in a single-player game, where the local player is slot 0 and picks first) and the other colonies get no landing territory (0x45c9de, 0x45c7b5). In the dialog (init 0x45ba81, commands 0x45bb67, a 500 ms timer 0x45b9d9), colonies pick one at a time in slot order, starting from a random slot (the local player in a single-player game) and going round once. Races already held are grayed (0x45b7c2: the race byte of each slot below the player count that is not −1, whatever the slot's player type), and each pick starts with a random free race selected (0x45b76c; the first with any race 0–6), shown with its description and video; from the second pick on, its race button is checked only when the local player is the one picking (0x45b928-0x45b943; the first pick's button is checked whoever picks, 0x45bb49-0x45bb57), so while another colony picks, the description and video show the drawn race but the checked button stays where it was. The local player reads "Select which race you will command." and can press OK, which sends command 47; while another colony picks, the dialog reads "Player #n is selecting a race." with OK disabled. The free race buttons stay enabled then (0x45b834 disables only OK and 0x45b7c2 grays only held races), so the local player can still press one, which selects that race (0x4af1b0) and shows its description and video (0x45bb83-0x45bb9f) until the next pick draws a race over it (0x45b8cb) or, while a computer colony picks, its next timer tick does (0x45ba29); no pick is changed by it. A computer colony takes a fresh random free race at the next timer tick (0x45b8cb moves on). The receiver of command 47 (0x45bc7c) checks only the sender's player type. From a slot of player type 3 or more it keeps the pick in a list instead and writes "Early Select Race" to DEBUG.TXT (0x45bcc2-0x45bce6); the dialog's timer reads that list only while a colony of player type 1 or 2 is picking, and then gives that colony the race of an entry with its number without moving the pick on (0x45ba4e-0x45ba6a). From any other slot it sets the sender's race with no check that it is 0–6 or not already held (only the sender's dialog grays held races), waits until this machine's dialog is open, and moves the pick on from whichever colony this machine is waiting on, without checking that the sender is that colony (0x45bc9e-0x45bcbb). | Exe |
| T5 | Starting colony: 1 City Center, 1 Housing (both placed automatically, Formulas 35), 400 colonists, 500 credits, 100 food, 75 wood, 100 energy, 150 iron, and 1 Colonizer. All confirmed in the code (Formulas 29). | Exe |
| T6 | All orders resolve together at the end of the turn, in the fixed order given in Formulas 23 (missions, economy, battles, upkeep, settling, victory checks). The random events listed there first run at the start of each turn instead, before its orders: after the previous turn’s resolve and the turn number’s increase (0x443411), and on turn 1 too (0x448774, called at 0x4431aa; F23.2). | Exe |
| T7 | Leaving the game: a colony that surrenders, or whose player quits or disconnects, is removed at once (command 13, 0x441d98). All its units are destroyed. Each of its territories becomes neutral with 0 colonists, and every building there is demolished; half of each building's resources is added to that territory's stockpile, which stays there, and half of its credits goes to the treasury of the colony being removed, so it is lost (0x428caa is called with the leaving colony's record, 0x441e3f-0x441e5c, not the territory owner's as in G9). The walk runs from territory record 0 through the territory count (0x441df1-0x441e71), so when colony 0 leaves after a saved game was loaded, record 0, which is not a map territory and whose owner byte a load leaves at 0 (.541747), also gets 0 colonists and owner −1. Every other player is told, in the Opponent Surrenders box spoken by their own race's advisor (situation 27, OK only; 0x441ead-0x441f54), "The X colony has given up all claims to the planet. Their colonists have left.", unless a colony has already won (game-won flag 0x57e850); the leaving colony's own player is not told. In a network game a leaving colony of player type 1, 2 or −1 that is not the local player's first leaves the network session as a dropped player (0x446dd6 at 0x441e9a, without sending command 13), and after the removal, when that colony is not the local player's, only one human is left (0x4333a0) and no colony has won, the game plays on locally (0x446d6c at 0x441f7b, T8). The machine that removes a colony first sends command 13 (0x44552e, 0x44553e) and then removes it itself (0x445544); the receiver (0x445511) acts only in a network game (connection type 0x47fab0 ≠ −1). The handler of command 2 (session disconnected, 0x44554e) never runs: the network library hands each received message to the dispatcher 0x447134, which returns at once for type 2 without queueing it (0x44713a-0x447152); the receiver 0x44717a is fed only from that queue, which only the dispatcher fills after its type test (0x447171), and the exe gives the library no other code address (0x441acf) and no pointer to the queue. As the handler is written, when a session disconnects every machine shows a "Player Disconnected" box, "Session #N disconnected." (Yes and No both just close it); then the host removes colony N − 1, and any other machine removes the game master's colony (0x47fab8), each by the same route (0x4455a1), so every machine also sends its own command 13 for that colony; a machine that has already removed it finds player type 0 and only redraws the map (0x441db5). | Exe |
| T8 | Network commands: types 2, 3, 9, 12, 49–52 and 55–59 only run the network session: joining, sending the game setup, changing the host when the host drops, checking that every computer's random numbers agree, and sending a saved game to all players (NetGame.Sav). When only one human player is left, the game drops its network connection and plays on locally (0x446d6c): the local player becomes host, every other slot 0–6 of type 1, 2 or -1 (unclaimed) becomes a computer colony of type 3 (Senator Bob) without the personality record that a new game copies to player +0x42 (0x4120a4 is not called), and every computer colony's turn is ended (0x441d70). The human count (0x4333a0) includes unclaimed slots (type -1), so a game with one human and an unclaimed slot stays networked (unclaimed slots exist only while a network saved game is being loaded: at the end of the load those still unclaimed become computer colonies, 0x410510). When a human player leaves a network game or is dropped (0x446dd6), its player type becomes 0 (none). If it was the host and at least two humans are left, the first remaining human slot becomes host (0x446d37, command 52; the search goes from slot 0, skips the old host and takes the first slot of type 1, 2 or −1, so an unclaimed slot can be chosen, and then no computer announces itself and every other human gets the 10-second question below; the new host waits for answers from all the humans counted before the drop but itself and the old host, unclaimed slots included, 0x446eec, so with an unclaimed slot it too gets the question): the new host announces itself with command 51 (sender 0x446d05, receiver 0x446cf4) and waits until every other human has answered with command 52 (receiver 0x446d1d counts the answers in 0x4dd92c, which the new host first sets to 1 at 0x446eef; the lobby uses the same cell for the slot the next joining player gets, 0x4464f7, and the sync points wait for that many answers less 1, 0x4423ce; when a player other than the host is dropped, or the host while at most two humans are counted, the host lowers the cell by 1, 0x4470cd-0x4470da, but not the count of sync answers 0x4dd934, so when the dropped player had already sent its command 49 for the pending sync the host’s wait ends one answer early (0x442417-0x44241f) and it draws and sends command 50 (0x44243a-0x44245f) while another machine has not reached the sync point; the host also draws and sends command 50 when its wait ends because the quit flag 0x4dd918 was set (0x442421), as when its window is closed at turn 0 (0x4443b9-0x44442d); a machine that gets command 50 early makes its check draw at once (0x4466a6), in the middle of whatever it is doing); each other human waits for command 51, switches to the new host (NetSwitchMasters) and answers with 52; when all have answered, the new host sends command 3 (sender 0x446cdc, receiver 0x446ccb), which the others wait for with no time limit and no question, so if command 3 never comes they wait for ever (0x44708a-0x4470a2); anyone kept waiting more than 10 seconds for the command 52 answers (the new host) or for command 51 (the others) is asked (Network Error) "The slaves are not responding to our messages. Shall we exit the game?" on the new host, or "The master is not responding to our messages. Shall we exit the game?" on the others. Yes makes that player the host and passes every other human slot to the computer, as when one human is left (0x446d6c); No waits another 10 seconds. A player who can't connect to the new host makes itself host and drops the network; "Unable to connect to the new game master." only goes to DEBUG.TXT (0x430287). That machine passes no slot to the computer (0x4470a6-0x4470cb: 0x446d6c is not called), and the turn start’s one-human test runs only while the game is networked (0x443190), so the other humans’ colonies stay human there; with no network their End Turn (command 48) never arrives, so unless a turn timer ends their turns (T2, 0x43616a) the orders wait (0x4363d8-0x436406) goes on until the player quits or loads a game (F37.1). Once the others are in, the new host ends every computer colony's turn (0x441d70). When the local player leaves, it first sends command 13 (0x44552e, T7) and then closes its connection. A leaving host with more than two humans counted first waits, with no time limit and no question, until the new host's command 51 arrives (0x446ea0-0x446ec1; it stops waiting early only when the connection is gone), and makes that player host before it closes its connection (0x446ecf). They change no game rules. The game setup (command 12, 0x44653c) gives each computer its player number, every player's type and race, the game seed, the Game Options values and the whole world settings block (0x47fb60, 20 bytes, 0x4465f6: world seeds 1 and 2, territory count, width, height, color, the five terrain shares and territory size); when it says the host runs the full version, a limited-version player's game becomes the full version for that game (0x479338). Rejoining (0x4464f7, 0x410565, 0x4102b6, 0x4103a4, command 59 0x410a70): a player who drops out of a running game cannot come back, because a joining player (command 9) only takes the next free slot below the player count and a dropped colony is removed (T7). The only way back is to resume a network saved game. Then the host sends NetGame.Sav to everyone (commands 55–58); each computer notes the race each session slot picked in the lobby, loads the save, swaps the saved colonies so that each race sits in the slot that picked it (0x4102b6: the swap compares race bytes only, not the player type, so a lobby race that belonged to a removed colony, whose record keeps its race with type 0, swaps that empty record into the slot; such a player is then not marked unclaimed and gets the message below), and renumbers territory owners, units and technologies to match. Every saved colony is then marked unclaimed (type −1), and each human whose lobby race is in the save claims that colony with command 59 (type 1). A human whose race is not in the save gets "Your race was not found in this game. you will not be able to continue." and leaves. At the end of the load, after a second sync (0x4423ce at 0x410633), every colony still unclaimed becomes a computer colony (0x410510): slot s gets player type 3 + (s mod 4), that is Senator Bob in slots 0 and 4, William the Cool in slots 1 and 5, Psycho Psusie in slots 2 and 6 and Techademus in slot 3 (never Spyder the Spoiler). Because every saved colony was marked unclaimed, this also replaces the personality of a colony that was a computer in the save. Then each slot's player number byte (player +0x0) is set to its slot and 0x4120a4 runs for every slot, so each computer colony gets its personality record (player +0x42), its minister slots cleared (player +0x5a on) and its personality's setup routine run (F33). So no colony stays unclaimed in play: a colony whose player does not come back is played by the computer (answers GAP-23); a claim that arrives later still makes that slot human (type 1, 0x410a4a). Player type at player +0x1: 0 none, 1 local human, 2 remote human, 3 or more computer; type 2 exists only on the host, for players who joined (0x4464f7): the game setup sends type 2 as 1 (0x44670a) and a claim by command 59 sets type 1 on every computer (0x410a4a), so on the other computers every human slot is type 1. | Exe |

## Code behavior (spec Formulas)

### [.72487] 23. End-of-turn order (answers T6)

[.72522] Once every player has ended the turn (0x4432ae), every machine in the game resolves it itself, after a network sync (0x443344-0x443346), in this fixed order (0x443371-0x4433ee; random events, listed first, run at the start of the next turn, 0x4431aa):

[.72605] - Random events (Formulas 15). They run at the start of the next turn, before orders are given (F23.2).

[.72635] - Missions, first pass: Repair, Uncloak, Mechanical Sabotage and Transfer (F27.1).

[.72773] - Economy (0x4404a9, F23.5): labeled passes in code order, each run over all territories (or all players) before the next starts:

[.205492]   - L-1 (0x443516): clear the shipment log: last turn's economy shipments, already reported at the start of this turn (0x443536, called at 0x443207), and the shipments made while paying for orders this turn, which are never reported.

[.205541]   - L-2 (0x4435c5): clear every territory's wanted levels; then each player's research points and each territory's forecast and wanted levels are cleared again.

[.205699]   - L-3 (0x440405): taxes, every territory (Formulas 7).

[.205753]   - L-4 (0x42a92f, pass 1): production, every owned territory: resources, trade, research, culture, art, construction, upgrades and unit building (F23.5).

[.205905]   - L-5 (0x43fb19): record each territory's food need and energy need (Formulas 5). The walk runs from territory record 0 through the territory count; the food need (population ÷ 100, 0x43fb03) goes to +0x674 and the energy need (0x43fa9a) to +0x678, each kept to its low 16 bits, sign-extended.

[.205986]   - L-6 (0x44427c): automatic shipping of food and energy to cover those needs (F23.5).

[.206071]   - L-7 (0x43fb62): food eaten and starvation (Formulas 5).

[.206128]   - L-8 (0x43fc2b): energy used and energy shortage (Formulas 5).

[.206191]   - L-9 (0x42a92f, pass 2): iron to steel and endurium to triidium (F23.5).

[.206264]   - L-10 (0x42a07a): construction sites still short of materials gather them (F23.5).

[.206347]   - L-11 (0x42a13c): queued units still short of materials gather them (F23.5).

[.206424]   - L-12 (0x43f847): population growth, then workers reassigned (Formulas 4).

[.206499]   - L-13 (0x43fef6): morale, every territory (Formulas 6).

[.206555]   - L-14 (0x44df27): research, each player (Formulas 31, F23.5).

[.206617]   - L-15 (0x4401ae): riots and defections, each territory (Formulas 28).

[.206687]   - L-16 (0x440456): bar refresh (F23.1). L-17 and a call before L-1 are debug checks with no effect on play.

[.73109] - Battles (Formulas 20, F23.3).

[.73133] - Unit upkeep is paid.

[.73155] - Bar refresh (F23.1), then missions, second pass: Spy, Subvert, Poison Land, Steal Technology, Steal Resources, Shaman Dance and Build Settlement (F27.1).

[.73179] - Captures and territory refresh (F23.4): after-battle clean-up and captures (Formulas 32), aircraft out of fuel crash (Formulas 26), overcrowded units are disbanded, empty unguarded territories become unowned, visibility is recomputed, then Time Dilation pays out (Formulas 16).

[.73295] - Victory and elimination checks (Formulas 25).

[.185889] F23.1 Bar refresh (Exe, 0x440456, 0x43ff3c). Between unit upkeep and the second mission pass, and again at the end of the economy step, in step 7 and before each turn's orders (step "1", 0x443265), every territory's idle colonists are put to work, every stockpile is cut to at most 10,000 units of each resource (resources 1–10, Food to Art, territory +0x3a + 4 × resource, signed compare; resource 0 is not touched), and every building's production bars are rebuilt. A building with labor still to do (a construction site, or a damaged building, F28.4) gets a single construction bar at 100%; a finished one gets its normal bars, with the Upgrade bar first when an upgrade is available (0x429ad6).

[.197021] F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and "1"–"23" passed to the no-op 0x430296 are the developers' own). Each turn runs: start-of-turn steps, then orders, then the resolve steps in the list above, then the turn number goes up by 1 (0x443411). A new game's first turn is turn 1: the new-game setup sets the counter 0x4ed500 to 0 (0x441695) and the main routine sets it to 1 before the loop (0x4430f8); a loaded game keeps its saved turn (0x4375d0). The two are told apart by the loaded-game flag 0x47fa7c. ResetVariables clears it (0x4419b9) at the start of each game, before the setup screens (0x4430b6), and at the start of every load (0x43862f); only the setup screen's Load Game sets it to 1, after a successful load (state 14, 0x43dded). The main routine reads it only before the loop (0x4430d4, 0x443112): when it is 1, the new-game setup (0x441680), the first territory refresh (0x441fd2, F23.4), the view and menu set-up (0x44279a), turn = 1 and the technology reset (0x44dfdc, F24.1) are all skipped. A load during play (command 120) leaves the flag at 0; nothing reads it again until the next game starts. Start-of-turn steps, in order: if exactly one human is left and the game is networked, that player becomes host and every other human slot passes to the computer (0x446d6c); random events (0x448774); from turn 2 on, message 30 ("We have urgent reports for you from the following battles") listing last turn's battles that involve the local player, and message 69 ("Please give us your new orders") when the Auto End timer is off (0x47fb78) and no other message is waiting (0x44269b; message 30 runs the territory names together with nothing between them, because each name is followed by the empty text at 0x47fe53, the end of "USER32"); a network sync point (0x4424e5; a machine that waits there more than 750 ms shows the Re-synching Machines box, 0x44236c, whose Quit Game makes the local player leave the game, 0x446dd6, and sets the quit flag 0x4dd918; UI U6.5); the shipping messages (48) queued during the last resolve (0x443536); a dialog (0x43727e); the automatic research choice ("0.6", F24.2); the surrender prompt ("0.7", 0x442929) and the clearing of lost home territories ("0.8", 0x4428d6), both F25.1; then a bar refresh (F23.1; 0x440456 at 0x443265) and screen work (0x44267d, hint number set on turns 1–4 by 0x44275c). Then everyone gives orders (0x4362ca): on every machine the step first gives each unit of a human colony that has a destination it has not reached a move toward it (0x4345df, M6), and gives the local player the turn-1 greeting or, from turn 2 when one is due, the Skirineen visit, where that player can already buy (0x42b532, 0x42b445); the step goes on only after the greeting clip has ended or the visit’s dialog has closed (0x454402, 0x42b482). Then on the host each computer player's ministers give theirs, in slot order (0x43634e-0x4363c4), and then the game waits until every colony has ended its turn. A game loaded during orders (flag 0x47a718, set to 1 only by the load routine at 0x4387bd) starts the orders step again from its screen set-up, and on the host the computer players' turns run again. Then the game autosaves to AUTOSAVE.SAV (0x43846e), so the autosave holds the turn's orders before they are resolved. Between the orders and the autosave each territory’s buildings are copied into its squares’ battle copy (0x442da8 at 0x4432d1; Appendix Save file layout). After the autosave the computer players’ reaction flags are cleared (0x4155a0 at 0x4432f0, F33.16); then, unless the game is being quit (test at 0x4432f5), the message log is cleared (0x4371aa at 0x443311, Appendix: Event messages), a modeless box still open in 0x4dd908 is closed (0x44265d at 0x443322, UI U6.5), and the pop-up or dialog movie window and the advisor box are closed (0x45417a at 0x443333). Then the resolve: another network sync (0x4424e5 at 0x443346), the unit and building order lists rebuilt (0x442c6b, F27.1), and list steps 2–8. So random events fall between one turn's victory check and the next turn's orders, after the turn number has gone up, and they also run on turn 1 before any orders. When a new game is set up (not for a game loaded at setup, loaded-game flag 0x47fa7c above), step 7 runs once before turn 1 (0x4430ee). Random events therefore open the turn.

[.947530] The two network sync points of a turn are the same routine 0x4424e5 (called at 0x4431d3 before the orders and at 0x443346 after the autosave). Each clears the turn-done mark of all 7 player slots (0x4424fa) and, when Auto End is on, starts the Auto End countdown again (0x442517). In a game that is not networked the waits in it return at once (0x4423de). The autosave, written between the two, therefore holds the turn-done mark set for every colony in play whenever the orders step ended normally, which it does only when every colony has ended its turn (0x4363c6-0x4363d4). A Load Game of that file during the orders, outside a network game, reads those marks back. The orders step then starts again (0x4363e6) and on the host runs the computer players’ turns again (0x43634e-0x4363b4; 0x4464b1 sets no mark that is already set, 0x4464be). It then ends at once, because every colony counts as done (0x4363c6-0x4363d4), and the turn goes on to the autosave and the resolve. A save made by the player during the orders holds the marks as they stood: on the host every computer colony is already done. The autosave is written also when the quit flag ended the orders step early (0x4363ef): the main routine tests the flag only after the autosave (0x4432e2, then 0x4432f5). A quit flag set during the start-of-turn steps skips the orders and the autosave (0x443250).

[.199220] F23.4 Step 7, territory refresh (Exe, 0x441fd2). Three calls: the turn's step 7 (0x4433dd) and the new-game call before turn 1 (0x4430ee, not for a game loaded at setup, F23.2) pass 0; loading a save passes 1 (0x4387ae), which skips the after-battle clean-up, the unit placement checks, the unowned-territory rule and Time Dilation (0x442098, 0x4420e4). In order:

[.199299] - Refuel coverage is worked out for every player (0x423210, Formulas 26).

[.199372] - For each territory from 1 up (the loop runs to the territory count + 1, so its last pass works on the cleared record after the last territory; the array 0x4f241e has room for 112 records): the squares' display copies are refreshed (Appendix, Territory squares); the unhappy colonist count is stored (+0x36; 0x440114, P2; the happy count is not kept); the crop-plague icon flag is cleared; the colonist count is saved as last turn's; after-battle clean-up (0x4232da, below); unit placement checks (0x42351d, below); then a territory with no colonists and an empty defenders list becomes unowned (0x441f8e with no owner).

[.199780] - Visibility levels (0–4) are recomputed for every territory and player (0x441d36; GAP-13).

[.199871] - Display work for the local player (0x448c8b: the world map's roads between the local player's settled territories are laid again, W4) and a bar refresh (F23.1).

[.200012] - From turn 2 on, Time Dilation pays out (0x44dc78, Formulas 16): each territory of a holding player that is in use (cell count +0x7e not 0), is land and has colonists, and lacks flag +0x1d bit 0 (value 1), gains 100 of each of its 10 stockpiles, and the player gains 500 credits. Then, on every call, whether or not Time Dilation ran (0x4420f8-0x44213c): if the settlement view is open on a territory the local player now sees below level 3, the game switches to the world view (0x435b18, F23.6); if the settlement view is still open, its ambience sounds start again (0x44f431, UI U11.3).

[.200254] After-battle clean-up, per territory (0x4232da). Units on missions 1–6 (Spy to Mechanical Sabotage) are covert here: they never defend, and never capture on their own. If hostile non-covert invaders are still present, covert defenders move to the invaders list and every other defender is removed. Each aircraft among the invaders that is not on a covert mission crashes if the territory is outside its type's refuel reach (the territory's refuel mark for its owner, +0x6d + player, is above its unit type; message 28), so a spying Supernova Spyjet never crashes there. Any other invader, covert ones included, whose colony has a ground or sea unit there that is not on a covert mission (0x4230a7), or already owns the territory, moves to the defenders list; if the territory belonged to someone else it changes hands (0x441f8e: new owner, colonists, starvation and tax adjustment set to 0, morale 100, or 80 when the race-table riot threshold (row 21, 0x4b8726) is 0, which is the Cyth alone with Standard racial abilities, every race with All have best and no race with None; Formulas 32). After the first change of hands in a territory the game checks it (0x42306f): a Native Shrine there gives message 59 ("Our colonists in %s have unearthed a native shrine!"), and territory flag +0x1c bit 0x10 runs the artifact find (0x441aea, GAP-10). Next each defender: an aircraft crashes in the same way, covert or not; one that does not crash moves to the invaders unless its colony has a ground or sea unit there, or the territory has colonists and belongs to its colony; and a defender on a covert mission whose colony neither owns the territory nor has a ground or sea unit there moves to the invaders. Then every unit (all 560 records, in every territory's clean-up) gets its covert hit mark set (1 on a covert mission, else 0) and its move points back from the unit table and its current territory is recorded as its start territory; a unit with 100 or more damage is removed; and every damaged unit not on a covert mission is put on Repair (mission 10), so unless it moves, all its damage goes in the next turn's first mission pass (F27.2).

[.201624] Unit placement checks (0x42351d, for each territory from the refresh at 0x4420a5), in order. Invaders that are neither aircraft (unit class 3) nor on a covert mission (0x422ff1) are removed. A defender not owned by the territory's owner moves to the invaders if it is on a covert mission, and is removed otherwise. Then the owner's stack limits: its units are counted per category, on land by 0x430dea (infantry (Militia included), Command Corps, Scouts and fortifications 4, artillery and Colonizers 2, aircraft 3, warheads 4; table 0x498520) and at sea by 0x430b7a (ships 3, other non-air units 9, aircraft 3, warheads 4; table 0x498530). While a category is over its limit, one of the owner's units of that category standing in the territory is disbanded (0x4227fb): the one with the lowest rank (0x4239d9: experience below 100 rank 0, up to 400 rank 1, above rank 2), then the lowest unit type, then the least experience, and on a full tie the first in serial-number order (0x442be2, F27.1); its owner gets message 29. At sea a ground unit that points to a ship which does not carry it is removed; a ground unit with no ship stays (GAP-15). Last, for each colony in slot order, its invaders in the territory are counted by the land categories and limits (0x430dea, 0x498520, at sea too) and disbanded the same way, with message 29.

[.206794] F23.5 Economy passes (Exe, 0x4404a9; developer labels L-1 to L-17). Each labeled pass finishes for every territory, or every player, before the next starts. The older wording "for each territory in turn" was wrong, and so were two places in the old list (below).

[.207058] Production, L-4 and L-9 (0x42a92f, per territory 0x42a312). Only owned territories produce. Workers are reassigned first (B11), in both passes. Only buildings that are switched on and have all their materials work. Pass 1 adds food, energy, wood, iron, endurium, electronic parts and anti-matter pods to the territory's stock, trade to the treasury and research to the colony's pool; it records culture for morale, rolls art (Formulas 31) and applies construction labor, upgrade labor and unit building. Pass 2 runs only the steel and triidium bars: missing iron or endurium is shipped in first, then the conversion is one for one, up to the stock. Bar output reads the energy supply set by L-8 (0x429d62), so pass 1 runs at last turn's supply and a shortage found this turn first slows pass 2 and next turn's buildings (the supply is written only by L-8, 0x43fc81, and reset to 100% at 0x441536; Formulas 5 does not say which turn).

[.800764] Widths in production (0x42a312). In pass 1 each bar's output enters its sum as its low 16 bits, signed (0x42a413), and each sum is added to the stock, or in a forecast to the forecast, again as its low 16 bits, signed (0x42a843, 0x42a7dc), so a sum above 32,767 is added as a negative number; no stock limit is applied here (the 10,000 cap is F23.1's). Trade is added to the treasury in full (0x42a830), research to the colony's points as a 16-bit add that wraps (0x42a83a), and the territory's trade, culture and research of the turn are kept as 16-bit numbers (0x42a90c, 0x42a917, 0x42a922). In pass 2 the steel and triidium sums take each output in full (0x42a7a7, 0x42a7b6); the iron stock is compared with the steel sum and the endurium stock with the triidium sum as signed numbers, and each shortfall is shipped in (0x4440a0; iron first, then endurium, both before either conversion; 0x42a85f-0x42a89c); each sum is then cut to its stock, the smaller of the two compared signed, so a negative stock gives a negative conversion, and the amount moved is its low 16 bits, signed (0x42a8d7-0x42a8fc). A site's labor left is lowered by the low 16 bits of its construction output in a 16-bit subtraction that wraps, and a negative result becomes 0 (0x42a621-0x42a649); upgrade progress is a 16-bit add that wraps, compared signed with the labor needed (0x42a515-0x42a52a).

[.207948] Construction and unit building come in pass 1. They run before food and energy are used and before missing materials are gathered. The old list put them after the second production pass. A site whose materials are completed in L-10 first takes labor the next turn. On turn 1, in the tutorial (0x499c20, F37.12), the local player's sites finish at once.

[.208341] Automatic shipping, L-6 (0x44427c, 0x4440a0 "Collect Material"). It runs over resources 1 to 10 in turn (0x444305), each until nothing moves. A territory's wanted level (+0x670 + 4 × resource) is set every turn for food and energy only (0x43fb19); for the other resources it holds what the last territory summary counted (0x43f3b8 clears all eleven levels, then 0x43f2f2 adds, at each switched-on building site whose materials are not all received, its price less what it has received, with no floor (steel, endurium and triidium received also count against the iron price), so a level can fall below 0). The computer players' planning and some panels run that summary, but L-2 clears every wanted level again in the same economy step (0x4435c5 at 0x4404d7, and 0x44051b) and nothing run between L-2 and L-6 rebuilds the summary, so at L-6 only the food and energy levels set by L-5 can be above 0: L-6 ships food and energy, and another resource only to a territory whose stock of it is below 0 (the compare at 0x4442a6 is signed; a stock left negative by an oversale, Formulas 14). For each owned territory whose stock is below its wanted level, the game takes up to 10 units at a time from the supplier that the search 0x443f96 picks (Formulas 22): it walks the owner's other territories in map order from territory 1, searches each one that holds more than its own wanted level (signed compare) tier by tier for a route below the best tier found so far (at first tier 0 to 2, 0x443d36), makes one with such a route the candidate at that tier, and takes the first candidate whose price per unit at its tier the treasury of the destination’s owner covers (0x444055), so a later territory replaces a candidate that is too dear only with a route of a lower tier; routes are priced 2 to 4 before Hoverway, Transporters and the race change (Formulas 22; "no route" territories never supply). It repeats until nothing moves. The fee is paid per unit, a shipment shrinks to what the treasury can pay, and no stock goes above 10,000. Each shipment is logged and reported by message 48 at the start of the next turn (0x443536, called at 0x443207; F22.1; main routine step "6").

[.209066] Gathering materials, L-10 and L-11 (0x42a07a, 0x42a13c; "Collect Req. Res" 0x443935). Buildings are taken in the order of the building list 0x4dd948 (F27.1): by building number, the record's first word, lowest first. A building gets its number when it is started (0x4293af, once its first payment succeeds) or placed automatically (0x4294f8): the next value of the counter of the colony that owns its territory (0x571da6 + 2 × owner), the same counter that numbers its units (F12.3). ResetVariables starts the counters at 0x2800 + 0x800 × player (0x441a5b; 0x2000 for owner −1), and they are saved in the game header (+0x20, 16 bytes; 0x437514, 0x437613). So all of player 0's buildings come first, then player 1's, and so on, each colony's in the order they were started, as long as a colony has made fewer than 2,048 buildings and units in all; past that its numbers run into the next colony's. A site still short of a material other than metal pays from its territory's stock; when that stock does not cover what is still owed, the whole amount owed is shipped in from the owner's other territories, not the amount less the stock (0x4439cf), so the territory keeps the stock it held and pays the shipping fee on that many extra units; nothing is kept back in the supplying territories, because every payment first clears all wanted levels (0x4435c5). Metal is paid by value (triidium 10, endurium 5, steel 5, iron 1), one unit at a time, larger units first, even when the last unit overpays (R1). Only a site that is switched on (its Shut Down box not ticked) and stands in a territory with an owner gathers at L-10 (0x42a0ab, 0x42a0c1); a shut-down site waits. When everything is paid, the site can take workers. Each queued unit still short of materials is handled the same way at L-11, but only in a building whose own materials are all in, that is switched on and that stands in a territory with an owner (0x42a167-0x42a196), so a unit queued in a shut-down building waits without gathering; its labor starts only when all are paid. Queuing a unit is refused only for a missing technology or too few credits (0x4437dc), so a unit can wait in the queue for materials. (At the order, B8 pays what the territory’s own stock and shipping can cover at once; this step pays the rest.)

[.209921] Research, L-14 (0x44df27). The colony's research points are added to its progress on the technology being researched. When progress reaches the cost, message 46 is posted and the technology is learned (0x44de3b). With nothing being researched, the points go to the empty slot (technology 0, cost 0) and are lost: they pile up in technology 0's progress word for that colony (16 bits, 0x44df48), which counts toward nothing. On such a turn with research points other than 0 (with 0 points the routine stops at once, 0x44df4d), while any technology is open, message 47 ("research center on-line") is posted (0x44ddb9), and technology 0 is learned (0x44de3b) whether or not one is open (0x44df97); this stops once the stored total passes 32,767, because the word then reads negative and is below the cost 0 (0x44df61-0x44df68), and starts again when it wraps back past 0. The routine does not check that the technology being researched is still unknown: a colony whose choice stays on a technology it has learned gets message 46 and learns it again every turn. A human's choice moves on at the next turn start (F24.2), but a computer colony keeps it when no technology on its personality's research list may be researched and no minister names one (0x41983b, F33.1).

[.241003] F23.6 What each player sees (Exe; refresh 0x441d36, level 0x441c11, units 0x41ff97). Each territory holds a seen level 0–4 for each player (territory +0x66 + player). All levels are recomputed at new-game setup, when a game is loaded, in every end-of-turn step 7, when an ion storm starts or ends (0x4483e1, 0x448407), and when the developer see-all switch (0x4d1d14) is turned on or off (0x43058b); the network rejoin load of NetGame.Sav is one of the loads (0x41063d). The highest rule that applies wins:

[.241342] - 4: the player owns the territory. (The developer see-all switch, 0x4d1d14, gives the local player 4 everywhere.)

[.241456] - 3: one of the player's units is among the territory's invaders (units in a territory their colony does not own, +0x7a list); or the player's race has row 46 of the working race table 0x4b8600 set (the Re'Lu alone with Standard racial abilities, every colony with All have best, none with None; 0x441ca4), so such a colony sees every territory at 3; or a neighboring territory that is in use (+0x7e not 0) and not an unusable slot (flag 0x100, +0x1d bit 0x1; 0x441ce8) is owned by the player or holds one of the player's units among its invaders. Units on covert missions count.

[.241823] - 2: the player knows Orbital Surveillance (technology 22) and no ion storm is active (F15.5).

[.241917] - 1: the territory has a finished City Center (0x441c1f-0x441c2e).

[.241963] - 0: none of these.

[.241982] What the levels allow: at 1 or more the territory's owner (or its terrain, if unowned) is shown; at 2 or more other players' units there are shown; at 3 or more the player may open its settlement view (a view open on a territory that drops below 3 closes at end of turn, in step 7 right after the levels are refreshed (0x4420d5, 0x4420f8-0x44211f); in play a level drops below 3 only there, since the other refreshes are new-game setup and loads, which open the world view (0x4419c7), and the ion storm, which changes only level 2, and every way into the settlement view or to another territory in it tests 3 or more (0x434f92-0x434fa0, 0x425094-0x425099; Exit Battle Report goes back to the view and territory saved on entry, 0x452f70-0x452f7f), so the settlement view never shows a territory the local player sees below 3; only the developer see-all switch, which nothing in play reaches, refreshes the levels with a redraw and no such test (0x430584-0x430590)), and computer players count its buildings and may choose it as a target (they see nothing more than a human would); at 3 or more on a land territory the settlement view's caption shows "Population %d/%d", population over housing room (0x44a387, 0x43f788), where the population of a territory the player doesn't own is the one saved at the last step 7 (+0x38, 0x442094); at 4 the other colony figures are shown. On the world map (0x43161d top-down, 0x432b3a isometric) a colony's territory gets a settlement marker (UI U4.3): at 2 or more the colony's flag, with or without Housing; with a finished Housing, at 2 or more a size sign that steps with population (over 300, 1,000 and 2,000) and, at any level, the sign of a finished City Center, so a City Center without a finished Housing shows no sign; at 2 or more, when the population used is not 0, a colonist figure with the population in hundreds beside it and, on a territory with flag 0x20 (F15.2), a plague sign, so a population of 0 shows the flag alone, without the plague sign. The population used is the real one at 4, else the saved one (+0x38) (0x4316d3-0x4318a1, 0x432bf0-0x432db1). The Statistics report (0x45803b) is built in eight passes: first the territories nobody owns, then players 0 to 6. A player's pass starts with its colony entry when it is in the game (+0x1) and its race box is ticked; with the research box ticked, that entry is followed by the colony's research and its technologies for the local colony only, or for every listed colony with the developer see-all switch (0x4d1d14) on (0x4580ed). Then, for each territory the pass's player owns: with the territories box, the territory when its owner's race box is ticked and the player sees it at 2 or more (0x45820f-0x45822e; its row shows the territory's live population (+0x30) over its housing room (0x43f788), its morale (+0x27) and its happy and unhappy colonists (0x440114), whoever owns it, not the population saved at the last step 7 that the settlement view caption uses for a territory the player does not own, 0x458846-0x458883); with the units box, the units the player can see there (as above; 0x430e4c: the owner's units first, then the others, by category), each kept by the race box of the unit's own owner (0x4582b5), not the territory owner's, the first one kept adding the territory entry ahead of it when that is not in yet and the territories box is ticked, with no race or seen-level test (0x4582c1-0x458306); with the buildings box, when the owner's race box is ticked and the player sees the territory at 3 or more, its buildings square by square: at 4 a square holding a building now (square +0x14), below 4 a square whose type remembered at the last step 7 is not 0 (square +0x1a, .529641), so below 4 a building placed or destroyed during the turn shows only after the next step 7, and a 2 × 2 building is listed by its top-right square (at 4 by its anchor) (0x4583a7-0x4583e1). So a seen unit of a ticked race in a territory whose owner's race is not ticked is listed (with that territory when the territories box is ticked) under the previous colony's entries, and one in a territory nobody owns is listed in the same way at the top before any colony; and in the pass for territories nobody owns the race tested for buildings is 0, so their buildings show only while the ChCht box is ticked (0x45805f-0x458061, 0x45837c-0x45838c). Another player's unit is shown at the territory where it started the turn, not where it has moved since, and only if that territory is at 2 or more for the viewer. A unit on a covert mission (Spy, Subvert, Poison Land, Steal Technology, Steal Resources, Mechanical Sabotage; 0x422ff1) is never shown to other players. Computer players test the unit's current mission (0x41ff97 with 0x422ff1), but the screens a human sees (the territory unit icons 0x430f04, the settlement view caption and the Statistics report, through 0x430e4c) test the covert hit mark set at the last step 7 (unit +0x2 bit 0, .520891): a unit sent on a covert mission during the turn is still shown there until the next step 7, and a unit taken off a covert mission stays hidden there until then; with the developer see-all switch (0x4d1d14) on, those screens show marked units too.

### [.78466] 30. Random-number generator

[.78494] The game has two generators. The first (0x440696, seed 0x4dd924) is a standard linear congruential generator: seed = seed × 1,103,515,245 + 12,345 (32-bit), and each draw is bits 16–30 of the new seed (0–32,767). Battles keep their own seed (Formulas 20).

[.428165] The second is the runtime library's (seed 0x4b3e44, 64 bits; 0x4636fc): seed = seed × 0x15A400004E35 + 1 (64-bit), and each draw is the seed's top 32 bits with the sign bit cleared. A random number below n (0x440678) is that draw modulo n, or 0 when n is 0. A 32-bit variant (0x4636e0: the low 32 bits × 22,695,477 + 1, bits 16–30 returned) draws the game and world seeds and, every turn, the 32 battle record seeds (0x42fbf2), and, in a network game only (0x4423de), the random-number check of every sync wait (0x4423ce): the host draws once in its wait (“WaitSync”, 0x44243a) and sends the number with command 50, and every other machine draws once when that command is applied (“NetSyncDone”, 0x4466a6). A turn has two sync points of two waits each (0x4424e5 at 0x4431d3 and 0x443346; 0x4423ce at 0x4424ed and 0x44251c), so every machine makes four of these draws a turn, besides those of the syncs before turn 1 and in a network load (0x4418d3, 0x45cd22, 0x44252a, 0x4105b5, 0x410633). The variant changes only the low 32 bits of the second generator’s seed (0x4636e0 writes 0x4b3e44 alone), which the next draw of the second generator reads (0x4636fc), so these draws move its stream too. Random-number-below-n serves riots and defections, random events, Skirineen scandals, artifacts and free technologies, uncloaking, experience, covert missions, production-bar effects and new-game placements (46 call sites). The first generator serves mainly the computer players, the Skirineen and mercenary dialogs, advisor clips, sounds and music, and battle playback (102 call sites). Seeds: at startup the first generator is seeded from timeGetTime (0x442f1c, through 0x4406b8) and the second from the clock (0x443059, through 0x4636cc, which sets the low 32 bits and clears the high 32 bits). In battle playback the Juggernaut engine sound (0x45287b) draws once from the first generator and keeps the result, seeds the generator with the Juggernaut's battle unit record address (0x4bfdd4 + 0x38 × slot), draws the pitch (85 + draw mod 30) and the clip (46 + draw mod 3), then seeds it with the kept result (0–32,767): the pitch and clip depend only on the slot, and the stream goes on from that small seed. This is done on every call in which the Juggernaut holds no loop slot and one of the two slots is free, also when the loop does not start (Sound Effects off, sound paused, no free channel: 0x44ee0b returns −1 and the slot stays free), so each later call for that Juggernaut draws and reseeds again (0x452902-0x45297f). The wrapper 0x44066c (returns the 32-bit variant) never reads its one argument; 0x440678 never reads its second. When the game records are reset, the game seed (0x4ed504) is drawn (0x44196a); a new game seeds the second generator with it (0x4416c4; with 0 in the tutorial, so the tutorial game is always the same) and then draws the two world seeds (0x47fb60, 0x47fb64; not in the tutorial). World creation seeds it with world seed 2 (0x47fb64) before it draws the world picture (0x4398b5). The world build and the world picture run the window message loop at their quit checks (0x438944), in a new game and in a load. On a single machine nothing that loop runs draws from this generator: the menu commands are closed while the game-running flag 0x47faa0 is 0 (0x444b20; a load clears it before the picture, 0x440fb5 at 0x438720), and no network command can arrive. In a network game the timer applies received commands during the passes (0x44448d), except on a machine loading a received saved game, where the receive guards 0x480120 and 0x5728c0 stay set until the load has returned (0x446bd4, 0x44444d, 0x4105a2-0x4105ab). Only three received commands draw from this generator: 47 (race choice, 0x45b783), 50 (random-number check, 0x4466a6) and 57 (saved-game load); in the normal course none of them can arrive during the passes, because the host sends command 50 only after every other machine has sent command 49 from its own sync point, which comes after its passes (0x45cd22, 0x4105b5). The exceptions are the early command 50 of T8 (a player who leaves after its command 49, or a host whose quit flag is set during the wait): a machine other than the host that is still in its passes then draws once in the middle of them, and its world, world picture and every later draw differ from the other machines’ (a remake decision). Loading a saved game (0x438579) copies the 20 world settings bytes at 0x47fb60 before the read (0x438588-0x438593) and compares them after it (0x438707-0x43871c): only when they differ does it reseed the second generator with world seed 2 (0x438753-0x438759) and redraw the world picture (0x43875f); when they are equal it does not reseed, and the stream goes on from the game seed draw at the start of the load (0x43862f), so the turns after the load depend on the clock seed of the program’s start-up (0x443059) and on every draw made since in this run. The start menu’s Load Game first sets the 20 bytes to 255 (0x43ddd0), so a load from there reseeds unless all 20 saved bytes are 255; only a Load Game during play keeps the stream. Saves hold no generator seed, so this decides the second generator's stream after a load. The game seed is also taken from a loaded or received game header (0x4375d8, 0x44658e).

[.496108] From turn 20 on, a copy check (0x42fe65) draws one number from the first generator every time it runs, and it runs on every 66 ms tick of the main window's timer (0x444445 → 0x444496) and, during play, on every tick of the map-area window's timer too (0x4257c9 → 0x444445, F37.6), so about twice every 66 ms and once more in the orders step (0x4362da). So the first generator's stream also depends on how long the game has been running (as it does on how long advisor boxes stay open, whose idle clip picks are timed by the clock, .276379), not only on what happens in it. The check passes in the shipped program: on a draw that is a multiple of 4 it compares the limited-mode values (0x42fd99 keys 1, 3, 2, 5, 4, 6 must give 2, 3, 2, 4, 2, 0) and two path characters (0x47fc6e, 0x47fc7e must each be a backslash, 0x5c: byte 2 of the CD check path 0x47fc6c, which 0x440781 sets to '.\DEADLOCK.TXT', and byte 2 of the separate drive root text 0x47fc7c 'C:\', so both always pass), and only when one differs does it set the limits pointer to the full-game function (0x479338 = 0x42fdf4, as start-up already does) and quit (message 0x7B0, then WM_QUIT) (session 64).

[.729853] Sounds, music and battle playback draw from the first generator as follows. Every battle and ambience sound draws its pitch (85 + a draw modulo 30) on every call of 0x44edba or 0x44ede2, before the start routine 0x44ec58 tests Sound Effects On, the pause, the sound library and the channels, so the draw is made even when no sound plays (0x44edc2, 0x44edea); the variant draws of sounds 24, 25 and 31 (Assets: audio, Random variants) come after it, and only when the sound's file is loaded into a channel (0x44ecd4-0x44ecf3), so their number depends on the sound settings and on which channels have finished playing. In battle playback, in this order per event: a unit firing, a Mind Blast or a Mind Control cast, one pitch draw (0x452366, 0x452730, 0x45279f), for a cast none when the caster has no sprite or is not alive (0x452710-0x45271e, 0x45277f-0x45278d); a shot or mind hit, the pitch and then the hit variant draws (0x4526f3), none when no hit effect sprite can be made (0x45261a); an explosion, its frame run (modulo 3), its wait (modulo 15), the pitch and the sound 31 variant (modulo 7) (0x45254c), none when no sprite can be made (0x452586); a destroyed unit, its explosion's frame run (modulo 3), the pitch and the variant of sound 25 or 31 (0x452c27, 0x452c6d), none when the unit was killed by a Mind Blast or a Mind Control hit, when no explosion sprite can be made or when the unit has no sprite (0x452c03-0x452c25); a replay start, the cry draw (modulo 5) and the 1-in-50 draw (modulo 50) even when no unit is Berserk, then one pitch draw per Berserk unit (0x452839-0x45286a); a shot that hits a building, after its firing draw, one pitch draw for the building hit sound (0x452ab9 through 0x44edba, at 0x452b31 or 0x452b45), made before the building's damage is applied (0x42ebd0, then 0x42d137 at 0x42ebdd), none when the building is null or no sprite of group 140 can be made (0x452ac1, 0x452aed); a Juggernaut hitting its building, one pitch draw (0x452aa1), none on the hit that destroys it, when no effect sprite can be made or when it has no sprite; the Juggernaut loop as above. Settlement ambience (0x44f098, run on each 66 ms tick of the map-area timer while the settlement view is shown and no video plays, 0x4257c9 → 0x42580a, and not while sound is paused, 0x44f0a6): each slot that is ready draws its entry (modulo 32) and, for a sound, the pan (modulo 3) and the pitch; a sound that does not start (Sound Effects off, no sound library or driver, every effect channel busy) leaves the slot ready, so it draws again on the next tick, up to nine draws per tick for the three slots (0x44f29f-0x44f33e); a looping sound at full volume draws its hold (modulo 4,000) and an ended sound its wait (modulo 2,000). Music (0x44f5a3, on the sound tick): a title track (modulo 4), a race track (modulo 10) and, after a race track ends, the wait (modulo 6), a combat track (modulo 3); with no sample handle on channel 0 (no sound library, or no wave device opened) a track is started, with its draw, on every sound tick once the wait has passed (Assets: audio, Music). Each ground picture of the settlement view or the battle field (0x449bd3 through 0x44aed7 when both its arguments are not 0, at every layout of the settlement view 0x44b0d5 and of the battle field 0x44b346; only at Settlement Detail 1 to 4, none at No Detail) first fills its noise table with 192 draws (0x448f63 at 0x449c50, the low 7 bits of each; UI U9.2, How the ground picture is made); at Medium and High the shade smoothing 0x4496e9 then makes one draw per row, rows 1 to height − 2 from the top (0x44971d; UI U9.2, Medium and High then smooth the shades). The sound tick 0x44e7fa, whose music step may draw, runs inside the picture making: every fourth row of the height field (UI U9.2, How the ground picture is made), before row 256 of the smoothing (0x4496fe-0x449706) and before rows 1 and 257 of the ramp edge clean-up (0x449836-0x44983e). So the first generator's stream also depends on the sound settings, on whether the computer has sound, on playback timing, and on the Settlement Detail setting and how often those views are laid out.

[.740024] Animation scripts draw from the first generator too: in each animation step (0x421ac3, called with one step at 0x44ab1e, 0x44ae95, 0x44b417, 0x452fd3 and 0x453047) every random word a running script reaches makes one draw (0x421d17; the variable becomes lowest + the draw modulo (highest − lowest + 1)), sprite by sprite in the order of the moving-sprite list (by depth). Only the scripts of the settlement view's building, construction-site and defense sprites and of the colonist figures hold random words (UI U10.1, Animation scripts; rewrite data sprite_groups.json, animation); the scripts of battle units, shots, hit and cast effects, explosions, warheads and road walkers draw nothing, and the script sound word (0x421da0: sound 18 through 0x44eda3) makes no pitch draw. The settlement view's sprite making (0x44ac60) makes its draws each time it runs: the movers' draws of W4 (made at 0x44ae76, stepped once at 0x44ae8e) and one animation step (0x44ae95). The Show Flat Buildings key in the settlement view runs it twice (0x44aeb4, then the map redraw 0x425168, which runs it again at 0x4251ab), the second run freeing the first run's sprites and movers (0x44ac8e-0x44ac95), so one press makes all those draws twice.

### [.89938] 34. Turn order and ties between players

[.89978] Human players have no order: all of them plan at the same time (0x4363d8-0x436406 waits until all are done). Computer colonies plan one after another in slot order on the host’s machine early in the orders step, before the host’s own player gives its other orders (0x43634e-0x4363c4). Two things come before them on every machine: each unit of a human colony that has a destination it has not reached is given a move toward it (0x4345df, M6), and the local player gets the turn-1 greeting or, from turn 2 when one is due, the Skirineen visit, where that player can already buy (0x42b532, 0x42b445); the computer colonies plan only after the greeting clip has ended or the visit’s dialog has closed (0x454402, 0x42b482).

[.90040] - During planning, each order takes effect at once on the machine where it is given and, in a network game, is sent to the others, who carry it out when they receive it (for example placing a building: 0x4457ff runs 0x429329 and sends with 0x446945; received at 0x446b9e, 0x44717a). Buying Skirineen mercenaries works the same way (0x44628f, 0x427fc0). Players do not compete for Skirineen technologies: each machine draws the offers for its own player (0x4273be) and removes only what that player bought (0x4274fb).

[.90221] - At the end of the turn, conflicts are settled by fixed loops, with one exception: when two or more colonies have units other than warheads, not on covert missions, invading the same territory, the order in which they fight is random (0x42f24a, 0x42f2d7-0x42f32f; the generator is started with the turn number, 0x4bfdbc). The fixed loops are:

[.90301]   - territories in number order, from 1 up, for the economy (0x4404f6-0x440647) and for battles (0x42fc0d-0x42fc3b); within the economy, materials for construction sites and for queued units are gathered in building-number order instead (0x42a07a, 0x42a13c; list made by 0x442c3c), that is the buildings placed by slot 0 first, then those of slot 1 and so on, each group in the order of placing (0x4293af, 0x441a54-0x441a6d);

[.90360]   - units in unit-number order for missions and for settling (0x442be2, 0x442bbd; passes at 0x443373 and 0x4433ca, 0x451365, settling at 0x451bd9). A new unit takes the next number of the counter of the territory’s owner, not of its own colony; each counter starts at 0x2800 + 0x800 × the owner’s slot (0x441a54-0x441a6d, 0x4226b5-0x4226c9) and also numbers the buildings made there (0x4293ab-0x4293bf, 0x4294f4-0x429500). So the units made in their own colony’s territories come slot by slot, all of slot 0 first; a ship built into an ocean another colony owns takes that colony’s next number and sorts among its units, and a unit made in an unowned territory (a ship built into an unowned ocean, a mercenary placed there) takes a number of the counter for no owner, which starts at 0x2000, and comes before all of them (0x442bbd compares the numbers as unsigned 16-bit numbers); creation order holds only among the units numbered by one counter;

[.90416]   - players in slot order for per-player steps (for example research 0x4405ef-0x440614, victory 0x4533d7-0x453523).

## Program and files (spec Appendix)

### [.117614] All actions are commands

[.117639] Every player action and every computer-player action is packaged as a command message and goes through the same path: on its own machine the sending routine applies it directly, by calling the routine that makes the change, either before sending (for example 0x445dfe, 0x446065) or after (for example 0x445e62, 0x445eaf), and sends it (0x446945, which sends nothing outside a network game; 0x445300; in a network game a command about a computer player (player type 3 or more, 0x44697b-0x44698c) first waits until the network library’s queue test (0x44698e) returns nonzero, and each pass of that wait runs the window message loop (0x4411b8 at 0x44696b) and the network service call (0x446970) and applies the next received message (0x446b9e at 0x446976), so on the host commands received from other machines, with their random draws, can be applied in the middle of a computer player’s moves, as network timing gives; when the quit flag 0x4dd918 is set during the wait the command is not sent, 0x44695e; a human player’s command is sent at once); on every other machine it is applied by one receiver (0x44717a, fed only by the incoming message queue 0x446b9e: a ring of 100 places of 82 bytes (0x5728c4 to 0x5748cc) filled by 0x446b25, which holds at most 99 waiting messages; a message that arrives while 99 wait is dropped with only "Internal Capsule Queue Overflowed!" in DEBUG.TXT, so that machine never applies the command), which dispatches to the handler for that command. Local, computer and network players therefore change the game the same way, and the game state only changes when a command is applied.

[.858215] In a network game the host passes on what it receives (0x447189-0x447214): when the game was not launched with TEN (0x47fabc), the network game flag 0x4dd928 is set, a connection is chosen (0x47fab0 not -1) and the local player is the game master (0x47fab8), every received message other than types 9 and 12 is copied and sent again (0x445300) with byte +0 = 0x47fab4, byte +1 = the network number (player record +4) of the player the message names (+0x10) and byte +2 = 0xfe, before the host decides whether to apply it; a message naming player 7 or more is neither passed on nor applied, and only writes “Illegal capsule in DispatchNetMessage” to DEBUG.TXT (0x4471c1-0x4471d4). Every machine sends its own commands with byte +2 = 0xfe as well (0x4469ac), while the host’s setup message to each joined machine carries that machine’s number there (0x4467eb, 0x4467f2). No receiver reads bytes +0 to +2 or any sequence number; the only guard is that a machine drops a message naming its own player (0x447251). So a machine other than the sender and the host applies a command twice when the network library delivers it both the sender’s message and the host’s copy, and the host applies and passes on again any copy the library hands back to it; which machines a message with byte +2 = 0xfe reaches is decided inside DLNET.DLL, not in the exe.

[.175729] Player actions: command types. The receiver (0x44717a) applies each command type as below. Types 0, 1, 4–8, 10, 11, 28, 35, 36 and 45 do nothing, and so do types 60 to 255 (the type byte +0x3 is compared unsigned with 59, 0x447281-0x447289); types 9 and 12 are handled before the jump table (0x447296), whatever the player word (+0x10) holds. Every other type is applied only when its player word is 0 to 6 and is not the local player (0x447240-0x447257), so a machine never applies a received command of its own player, and on the host only when that player's type (player record +1) is below 3 (0x44725d-0x44727b), so the host never applies a received command of a computer colony, whose commands it gives itself. A handler finds the unit or building the command names by its number (+0x0; 0x4454cd units, 0x445487 buildings). If there is none, or in a worker move (29, 0x4458c0) the territory is not the commanding player's, it only writes a line to DEBUG.TXT (0x44540c; the unit lookup 0x4454cd writes its own line through 0x430287) and the command does nothing. The move (19, 0x44562e) and disband (20, 0x44572c) handlers read the unit number as a signed word, while the lookup compares it with the unsigned number, so a unit numbered 0x8000 or more is never found by them and its moves and disbands are lost on the other machines (F12.3: a colony's counter starts at 0x2800 + 0x800 × player). A move the receiving machine refuses (0x422886) also only writes a DEBUG.TXT line, while the giving machine has already made it (0x4456e2 sends command 19 only after its own move succeeds), so the machines then differ. End Turn (48, 0x446463) counts only when the turn number it carries is the current turn.

<!-- table .175936 rows .175937 .175987 .176075 .176136 .176191 .176252 .176340 .176396 .176454 .176542 .176631 .176666 .176709 .176755 .176804 .176855 .176899 .176957 .177021 .177121 .177200 .177266 .177332 .177391 .177465 .177527 .177606 .177660 .177723 .177780 .177827 .177900 .177963 .178031 .178113 .178180 .178225 .178254 .178301 .178350 .178413 .178473 .178533 .178583 .178643 .178693 .178743 .178803 -->
| Type | Action | Handler → main routine | Spec rule |
| --- | --- | --- | --- |
| 2 | Player disconnected (network); the host then removes that colony. Never applied: the dispatcher 0x447134 returns for type 2 before the queue (0x44713a-0x447152) | 0x44554e | T7, T8 |
| 3 | Host change: the new game master is ready | 0x446ccb | T8 |
| 9 | Network: a player joins the session | 0x4464f7 | T8 |
| 12 | Network: game setup sent to every player | 0x44653c | T8 |
| 13 | A colony leaves the game (surrender, quit or disconnect) | 0x445511 → 0x441d98 | T7 |
| 14 | Diplomacy message | 0x4455ad → 0x42b204 | Diplomacy |
| 15 | Custom chat message | 0x4455f2 → 0x42b204 | Diplomacy |
| 16 | Diplomacy message, second form: the message queue 0x42b204 sends command 16 (0x446924) for message kind −1, command 15 (0x445617) for a custom chat text (kind −2) and command 14 (0x4455d8) for any other kind; each receiver queues the message again on its own machine. Command 14 (receiver 0x4455ad) carries four words: sender, recipient mask, kind and one argument, all a clip message (kind 0 or more, 0x42ad8b) uses. Command 16 carries the sender, one word with the mask in its high byte and the notice kind in its low byte, and the notice's two arguments (0x42aff0 uses no more); the receiver rebuilds kind −1 from the command number, so only recipients 0–7 and notice kinds 0–255 survive, and the arguments arrive as unsigned 16-bit numbers. Neither command carries the queue's seventh argument, which no message uses | 0x4468ef → 0x42b204 | Diplomacy |
| 17 | Set a unit's battle order, mission, retreat setting or fourth field | 0x446356 | U10 |
| 18 | Rename a unit | 0x4463b1 | U10 |
| 19 | Move a unit | 0x44562e → 0x422886 | M5 |
| 20 | Disband a unit | 0x44572c → 0x4227a4 | U6 |
| 21 | Start a building | 0x445782 → 0x429329 | G12 |
| 22 | Demolish a building | 0x445841 → 0x428caa | G9 |
| 23 | Queue a unit | 0x445af8 → 0x429696 | B8 |
| 24 | Remove a unit from a queue | 0x445bb1 → 0x4297cc | B8 |
| 25 | Set a building's production bars | 0x445c3f → 0x4284eb | B3 |
| 26 | Building settings: shut down, circular queue, ship launch ocean | 0x445cf5 → 0x428525 | B5, B15 |
| 27 | All workers home: non-housing buildings to 0 workers, happy colonists back into the dwellings (computer players only) | 0x4459c0 → 0x428168 | B14 |
| 29 | Move one worker between buildings | 0x4458c0 → 0x4284af | B12 |
| 30 | Move colonists between territories | 0x445d69 → 0x43f65c | W5 |
| 31 | Put idle colonists to work | 0x445a07 → 0x42879b | B13 |
| 32 | Choose the technology to research | 0x445e2f → 0x44dfc4 | Formulas 31 |
| 33 | Set the colony-wide tax level | 0x445e6d → 0x435d3e | P10 |
| 34 | Set a territory's tax adjustment (−1, 0 or +1) | 0x445eba → 0x4335f3 | P10 |
| 37 | Move resources by hand | 0x445f02 → 0x443bb7 | R6 |
| 38 | Offer resources for sale to another colony | 0x4460d7 | R7 |
| 39 | Answer a sale offer (1 declined, 2 accepted, 3 withdrawn, 4 completed) | 0x4460a1 | R7 |
| 40 | Complete a sale | 0x445fd6 → 0x443c1e | R7 |
| 41 | Skirineen: buy or sell resources | 0x446203 → 0x426620 | Formulas 14 |
| 42 | Skirineen: hire a unit | 0x446265 → 0x427fc0 | Formulas 14 |
| 43 | Skirineen: buy a technology | 0x4462bc → 0x4275ed | Formulas 14 |
| 44 | Skirineen: buy information on a territory | 0x446309 → 0x45dbb8 | Formulas 14 |
| 46 | Choose the home (landing) territory | 0x446843 → 0x45ccc4 | T4 |
| 47 | Choose a race | 0x4468d6 → 0x45bc7c | T4 |
| 48 | End turn | 0x446463 | T1 |
| 49 | Network: sync acknowledged (the host counts it in 0x4dd934) | 0x44664d | T8 |
| 50 | Network: random-number check (a machine other than the host compares the host's draw with its own next draw, labeled NetSyncDone, which it makes at the moment the command is applied (0x4466a6), with no test of what the machine is doing then, and on a mismatch only writes "Random Numbers out of sync in NetSyncDone" to DEBUG.TXT) | 0x446667 | T8 |
| 51 | Host change: switch to the new game master | 0x446cf4 | T8 |
| 52 | Host change: new game master takes over | 0x446d1d | T8 |
| 53 | End every player's turn (its only sender, 0x44535b, is never called; the timer uses command 48, T2) | 0x44533e | T2 |
| 54 | Take back End Turn | 0x4453c9 → 0x445380 | T1 |
| 55 | Network save: start sending NetGame.Sav | 0x410886 | T8 |
| 56 | Network save: receive a block | 0x410938 | T8 |
| 57 | Network save: finish and load (each machine but the host then deletes the NetGame.Sav it received, 0x410a37; the host loaded the saved game it picked and keeps it) | 0x410a20 | T8 |
| 58 | Network save: write the received blocks (unpacked by 0x410148 and written to NetGame.Sav; a failed write only puts "Error Saving Block" in DEBUG.TXT (0x430287), the block's length is still counted and the transfer goes on; when NetGame.Sav could not be created at command 55 (0x4108d1), the blocks are dropped without a message and the 64-byte block buffer is not emptied (0x4109a6)) | 0x41099f | T8 |
| 59 | Hand a player slot back to a human player | 0x410a70 | T8 |

## Interface, art and sound (UI doc)

#### [mghqw6rscwp.38156] U6.5 Network dialogs (part)

[mghqw6rscwp.174849] Packing (session 54; not a rule). Each 1 KB chunk is run-length packed before it is split into messages (0x4101a3): a run of 2–128 equal bytes becomes a count byte 1 − n followed by the byte; other bytes go out in literal blocks of up to 127, each after a count byte n − 1. The receiver appends each message's 64 data bytes (from message offset +0x12) to the buffer 0x4b469c (0x410938, command 56; dispatch 0x447523); at the chunk's end (0x41099f, command 58; 0x447533) it unpacks it (0x410148; unpacked length = message words +0x14 and +0x16, high and low byte; the unpack stops when it has written that many bytes, and the same length is written to the file and added to the received count, 0x4109af-0x4109f0) into 0x4b428c, writes it to NetGame.Sav (on failure the debug message "Error Saving Block"), adds it to the received count 0x4b424c and sets the bar to received × 100 / size (0x4b4248). 0x410963 closes the file and the box (also at every game close, 0x440fba).

## See also

Blocks of other systems that name this system's rules or code:

- [.16959] system 1, Game setup: The host picks these before the game starts. The Tag column says which are ... (names 0x44653c, 0x4466d8)
- [.147799] system 1, Game setup: Last-player timer / Once every colony but one has ended its turn, the last ... (names 0x4361eb, T2)
- [.148023] system 1, Game setup: Auto end turn / Every turn ends after X seconds (T2). X is 3–960 ... (names T2)
- [.152147] system 3, World map and territories: W1 / A Colonizer on the Build Settlement mission settles its territory at the ... (names F23.4)
- [.152914] system 3, World map and territories: W3 / You see your own territories, territories where your units are, and territories ... (names F23.6)
- [.153048] system 3, World map and territories: W4 / Resources move between territories for a shipping fee set by the route ... (names F23.4)
- [.155671] system 3, Settlement grid and placement: G9 / Demolishing a building whose materials are all in (building +2 bit 0x2, ... (names F23.5)
- [.156238] system 3, Settlement grid and placement: G12 / Starting a building (command 21, code 0x429329): the placement checks in Formulas ... (names 0x429ad6, 0x42a07a, F23.5)
- [.22465] system 4, Resources and transport: Art objects / Art Complex: each turn one object is made when a random ... (names random number)
- [.156939] system 4, Resources and transport: R1 / Iron, steel, endurium and triidium are all metal. "Metal" costs are paid ... (names 0x443684, 0x443896, 0x4438bd, 0x443935)
- [.159765] system 5, Colonists: population, labor, morale, taxes: P4 / Housing adds room for colonists, and spare room raises growth: growth falls ... (names 0x429ad6)
- [.162290] system 6, Buildings: B2 / A site without all its materials gathers them automatically: when the stock ... (names 0x443935, F23.5)
- [.162508] system 6, Buildings: B3 / Every working building has up to five production bars, for example a ... (names 0x429ad6)
- [.162898] system 6, Buildings: B4 / Five bar kinds need a technology the colony knows (0x429ad6, switch 0x429b64): ... (names 0x429ad6)
- [.163903] system 6, Buildings: B8 / Unit queues (commands 23 and 24; code 0x429696, 0x4297cc, 0x4298d5). Each unit-building ... (names 0x42a13c, 0x441f8e, F23.5)
- [.165243] system 6, Buildings: B10 / Labor is not a fixed amount per worker: a construction site has ... (names F23.1)
- [.166172] system 6, Buildings: B13 / Putting colonists to work (0x42879b): the territory's automatic assignment runs first (0x4281d3); ... (names 0x445487)
- [.29520] system 7, Technologies: There are 35 technologies in 8 levels. Research points come from the research bars ... (names F23.5)
- [.31166] system 7, Technologies: 4 / Orbital Surveillance System / 500 / Rocketry / Anti-Colony Assault Silo; seen ... (names F23.6)
- [.450021] system 8, Movement, combat and missions: M6 / Destinations (world view click 0x434387, turn start 0x4345df). Clicking a territory with ... (names F23.4)
- [.42753] system 11, Victory: You win by owning the agreed number of territories with a finished City Center, ... (names Formulas 34)
- [.175155] system 11, Victory: V6 / A colony is eliminated when it owns no territories; units don't count. ... (names T7)
- [.139729] system 1, 8. Race modifiers (exact): Where the race table lives (Exe): 54 rows at 0x499184, 16 bytes each: the ... (names F23.6)
- [.55604] system 11, 10. Corrections and additions to the catalog: - Only one City Center per territory. City Center victory needs the target number ... (names Formulas 34)
- [.218638] system 6, 10. Corrections and additions to the catalog: F10.1 Native Shrines and ancient artifacts (Exe; placement 0x43c420, check 0x42306f, find 0x441aea). Placement ... (names 0x440678, random number)
- [.255800] system 9, 11. Battles in detail: - At 0 or below the shot misses; at 100 or more it hits; ... (names random number)
- [.430201] system 8, 12. Moving on the world map (answers M2): F12.3 A new unit (Exe, 0x422656; used when a queued unit is finished 0x4299a7, ... (names 0x571da4, Formulas 23)
- [.59302] system 10, 14. Black-market scandals: - Chance per deal (%) = base × race factor ÷ 100, rounded down; ... (names F23.2)
- [.79735] system 10, 14. Black-market scandals: Skirineen prices (code). Information on a territory costs 25 credits (picked in the Skirineen ... (names F23.6)
- [.425031] system 10, 14. Black-market scandals: Skirineen technology offers (code; dialog init 0x42777d, commands 0x427824, list 0x4273be). The list is ... (names 0x440696)
- [.192342] system 10, 15. Random events: F15.5 Ion storm (Exe, 0x4483ab). Planet-wide: every player is told (message 76) and Orbital ... (names 0x441d36)
- [.193495] system 10, 15. Random events: F15.8 Natives join (Exe, 0x4481bb). Needs a territory with colonists, room left in its ... (names random number)
- [.579563] system 4, 16. Time Dilation: Exe (0x44dc78, run by the territory refresh from turn 2 on, F23.4): a territory ... (names F23.4)
- [.445891] system 1, 18. Building the world map: F18.2 Building the world map as the code runs it (Exe; 0x439737, with the ... (names 0x44653c, 0x45bcef, 0x4636e0, 0x4636fc)
- [.447970] system 1, 18. Building the world map: - Oceans: the target is Ocean slider × (territories with blocks that are not ... (names random number)
- [.448687] system 1, 18. Building the world map: - Records (0x43c170): every territory record from 0 to the count, both included (0x43c27d; ... (names 0x4636fc)
- [.64737] system 9, 20. How a battle runs: - No defenders (no unit that joins the battle, no Militia and no switched-on ... (names 0x4230a7)
- [.65538] system 9, 20. How a battle runs: Results: with attackers left, the attacker gets message 31 ("All defending %s forces have ... (names 0x4230a7)
- [.65759] system 9, 20. How a battle runs: Randomness: battles use their own random-number sequence, separate from the rest of the game. ... (names 0x440678, 0x440696)
- [.239456] system 9, 20. How a battle runs: - Who joins. In a territory's normal battle on land (settlement field flag set, ... (names F23.5)
- [.257846] system 9, 20. How a battle runs: - Retreat territory, chosen when a unit joins: the first neighboring territory, in territory-number ... (names F23.4)
- [.260665] system 9, 20. How a battle runs: - A territory's normal battle on land (settlement field flag set, battle record +0xb, ... (names F23.4)
- [.620249] system 9, 20. How a battle runs: - Border battle sides. Each side is the owner of the first unit found ... (names 0x4232da, End Turn)
- [.287643] system 9, 20. How a battle runs: - Who never joins a battle. A covert unit (missions 1–6: Spy, Subvert, Poison ... (names random number)
- [.72416] system 4, 22. Shipping costs (answers R5): - When the territory’s stock does not cover a building or unit material, the ... (names 0x443935)
- [.217570] system 4, 22. Shipping costs (answers R5): F22.1 Shipping in code (Exe). Price per unit (0x443e91, route tier and player): 0 ... (names 0x443516, 0x443536, 0x4438bd, 0x443935)
- [.841188] system 4, 22. Shipping costs (answers R5): Collect Material keeps a current supplier for each receiving territory (+0x6c8) with its price ... (names 0x4438bd, 0x443935, 0x443f61, 0x44427c)
- [.198867] system 9, 23. End-of-turn order (answers T6): F23.3 Battles (Exe, 0x42fbd6). Step 4 clears the battle records (32 slots: a skipped ... (names 0x44066c, 0x4636e0, F23.2)
- [.73745] system 7, 24. Technology visibility and the Maug bonus: - Research costs by level: 1 = 50, 2 = 100, 3 = 250, ... (names 0x44df27)
- [.211730] system 7, 24. Technology visibility and the Maug bonus: F24.1 Technology table at a new game (Exe, 0x44dfdc; race flag 0x44dd0e). A new ... (names F23.2)
- [.212611] system 7, 24. Technology visibility and the Maug bonus: F24.2 Automatic research choice (Exe, start-of-turn step "0.6", 0x442b65; pick 0x44ddb9). At the start ... (names F23.5)
- [.73977] system 11, 25. Victory, elimination and surrender (answers V5, V6): - City Center victory: count every territory you own that is in use, lacks ... (names Formulas 34)
- [.214625] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.1 Surrender prompt (Exe, start-of-turn steps "0.7" 0x442929 and "0.8" 0x4428d6). Each player's home ... (names 0x44552e, T7)
- [.438872] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.3 The victory check, in order (Exe, 0x453338, step 22 of every turn; skipped ... (names Formulas 34)
- [.628731] system 11, 25. Victory, elimination and surrender (answers V5, V6): Elimination in a network game (0x45318c, T8). A colony of player type 1, 2 ... (names 0x4333a0, 0x441d70, 0x446d6c, 0x446dd6)
- [.505985] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.4 What a saved game keeps of the victory state (Exe, header writer 0x4374c9, ... (names Formulas 34)
- [.82378] system 8, 26. Aircraft fuel: - When: the fuel check runs in step 7 of the end-of-turn order (Formulas ... (names Formulas 23)
- [.183219] system 10, 27. Mission effects: F27.1 Mission passes (Exe, 0x451365, called at 0x443373 and 0x4433ca). Missions are resolved in ... (names 0x442be2, 0x442c3c, 0x442c6b, 0x451365)
- [.183777] system 10, 27. Mission effects: F27.2 Repair (Exe, 0x4513f5). In the first pass, a unit on Repair loses all ... (names F23.4)
- [.435527] system 10, 27. Mission effects: F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk ... (names 0x441f8e, 0x451365)
- [.76989] system 5, 28. Riots and defections: - Defections happen only where your units are on Suppress Population. The chance each ... (names random number)
- [.187654] system 5, 28. Riots and defections: F28.1 Order of the checks (Exe, 0x4401ae; run for each settled territory at the ... (names random number)
- [.188461] system 5, 28. Riots and defections: F28.3 Defections (Exe, 0x4401ae, 0x440114). The roll is a random number below 100 against ... (names random number)
- [.189130] system 5, 28. Riots and defections: F28.4 Building damage (Exe, 0x440045, 0x451757, 0x448308, 0x43ff3c, 0x429ad6, 0x4280c8, 0x43f788; answers GAP-08). Damage ... (names 0x429ad6, 0x43ff3c, F23.1)
- [.78051] system 1, 29. Setup options from the code: - Free Orbital Surveillance (flag 0x400, 0x4415c5-0x4415d4). It is lost before the first turn: ... (names 0x441d36)
- [.228350] system 1, 29. Setup options from the code: - Computer players (player type 3 or more, or 0) pick at the next ... (names random number)
- [.249177] system 1, 29. Setup options from the code: - A game launched from Mplayer takes these options from the registry instead (0x410b80), ... (names game master)
- [.422007] system 1, 29. Setup options from the code: - Start: launched with MPLAYER on the command line (0x442e1d), setup starts at state ... (names game master)
- [.423207] system 1, 29. Setup options from the code: - Memory check (0x43c89c): when the world has more than 900 blocks (width × ... (names 0x4466d8, game master)
- [.84229] system 6, 31. Construction, upgrades, research and unit building: - Construction: a site's remaining labor goes down by the construction output (25 labor ... (names 0x429ad6)
- [.84466] system 6, 31. Construction, upgrades, research and unit building: - Upgrade: a building can upgrade to the next building of the same family ... (names 0x429ad6, F23.1)
- [.85727] system 4, 31. Construction, upgrades, research and unit building: - Art: each turn an Art Complex makes an art object with a chance ... (names random number)
- [.86181] system 9, 32. Upkeep and capturing territories: Capturing a territory (step 7, 0x441fd2, for each territory 0x4232da, after the battles): when ... (names 0x4230a7, 0x4232da, 0x441fd2)
- [.86410] system 9, 32. Upkeep and capturing territories: - Buildings, construction sites and stockpiles are not cleared by the capture, so they ... (names 0x441f8e)
- [.86708] system 9, 32. Upkeep and capturing territories: Related rules: visibility is F23.6, start positions F20.1, targets and buildings F20.2–F20.3, Sea Transports ... (names F23.6)
- [.639921] system 12, 33. How the original computer players work: Which personality each computer gets at a new game (0x441680, 0x4417e3-0x4418c7): the computer slots ... (names 0x440678, random number)
- [.305243] system 12, 33. How the original computer players work: F33.11 Gov. minister (Exe; score 0x41893e, orders 0x418a06, follow-up 0x418a41). It wants a Shipyard ... (names F23.2)
- [.321353] system 12, 33. How the original computer players work: - Acting (0x41d000, follow-up step; skipped while 0x499c20 is set): each task force acts ... (names random number)
- [.324972] system 12, 33. How the original computer players work: - Attack and Ghosts act (0x450d1b, phase 1; Attack routes with flag 1, Ghosts ... (names 0x440696, random number)
- [.326108] system 12, 33. How the original computer players work: - Strike (0x4505c0): with no destination (+0x10 = 0) it does nothing, not even ... (names 0x4362ca)
- [.336404] system 12, 33. How the original computer players work: - OwnSeas (kind 13, phase 2, 0x41eaf4): +0x18 = 0; the enemy is re-chosen ... (names 0x41ff97)
- [.338721] system 12, 33. How the original computer players work: - Enemy choice (0x4140a9(p, ghosts, &kind, &cont); from personality routines 0x4119fe, 0x411af6, 0x411d7d and ... (names random number)
- [.343381] system 12, 33. How the original computer players work: - Computer diplomatic notices (0x42b204 with a3 = −1, sent as command 16, shown ... (names 0x440696)
- [.490157] system 12, 33. How the original computer players work: - Computer message queue (0x4bf91c; queue 0x42b204(sender, recipients mask, kind, a4–a7), show 0x42b384, clear ... (names T8)
- [.344005] system 12, 33. How the original computer players work: - Territory counts (0x4206f5, before each computer player p's turn, p as viewer; run ... (names 0x4362ca, 0x443684, random number)
- [.461704] system 12, 33. How the original computer players work: - Unit counts (0x41ffd9, in the same counts): each unit p sees (0x41ff97, F23.6) ... (names 0x41ff97, F23.6)
- [.347449] system 12, 33. How the original computer players work: F33.16 Senator Bob's turn (Exe, 0x411652). Each turn, in this order: drop departed enemies ... (names 0x440696, random number)
- [.351162] system 12, 33. How the original computer players work: - Razing empty territories (0x414a20(p, list), Bob, before the war decision): each colony territory ... (names random number)
- [.359217] system 12, 33. How the original computer players work: - Diplomatic taunts (0x4155b6(p, r); all five personalities, last step; r = 30 Bob, ... (names random number)
- [.460592] system 12, 33. How the original computer players work: - Personality changes (0x414f00(p); each computer turn right after the territory counts, from 0x4362ca; ... (names 0x4362ca, random number)
- [.375596] system 12, 33. How the original computer players work: - So the opening scripts never form task forces of other kinds (operation 5), ... (names F23.1)
- [.376168] system 12, 33. How the original computer players work: - Message reactions (Exe; personality-table slot 6: Psycho Psusie 0x415138, the other four 0x4153dd). ... (names 0x443536)
- [.376705] system 12, 33. How the original computer players work: - The other four (0x4153dd) first: on messages 14 (a spy may be subverting ... (names random number)
- [.377888] system 12, 33. How the original computer players work: - 0x415138 (Psusie's whole reaction): nothing while the game is quitting (0x4dd918) or while ... (names 0x440696, random number)
- [.379612] system 12, 33. How the original computer players work: - Replies to diplomacy messages (Exe; personality-table slot 4, 0x415775, the same for all ... (names 0x440696)
- [.92616] system 13, 36. Cursors: - while sending or syncing orders in network games (at 0x445300 only when the ... (names 0x446b9e)
- [.390537] system 13, 37. Menus, keys and dialogs (answers GAP-20): 110 / File: New Game / Ctrl+N / the local player's own advisor (the ... (names 0x43846e)
- [.390908] system 13, 37. Menus, keys and dialogs (answers GAP-20): 120 / File: Load Game / Ctrl+L / Full version only: the same Save ... (names random number)
- [.391011] system 13, 37. Menus, keys and dialogs (answers GAP-20): 130 / File: Save Game / Ctrl+S / Saves the game (0x43846e) (names 0x43846e)
- [.392403] system 13, 37. Menus, keys and dialogs (answers GAP-20): 350 / Map: End Turn / Alt+E / Not in battle view: ends the ... (names 0x4464b1, End Turn, T8)
- [.393524] system 13, 37. Menus, keys and dialogs (answers GAP-20): Commands with a key or a toolbar button but no menu item: arrow keys ... (names 0x45417a, F23.6)
- [.394230] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.2 Menu state (Exe; 0x444592, run by the main window for WM_INITMENU, 0x4452cb, when ... (names End Turn)
- [.394762] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.3 Help dialog (Exe; dialog 10300 "Deadlock Help", 0x43b9d9(parent, topic, entry), proc 0x43b971, display ... (names End Turn)
- [.399531] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.6 Main window and toolbar (Exe; window classes 0x4408e1; main window proc 0x445199; toolbar ... (names 0x42fe65, 0x446b9e)
- [.401923] system 13, 37. Menus, keys and dialogs (answers GAP-20): Zoom Out to World View / — / Yes / 0x434f00 / End Turn ... (names End Turn)
- [.402080] system 13, 37. Menus, keys and dialogs (answers GAP-20): End Turn / Yes / Yes / 0x4356eb (Alt+E) / Zoom In (should be ... (names End Turn)
- [.406075] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.8 Command codes and unused commands (Exe). Ctrl+F1 (command 961, 0x444a4a) works only in ... (names 0x430e4c, 0x44df27)
- [.407192] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.9 Dialog contents (Exe). Territory Morale (dialog 18300; View Territory Morale button 0x433884, proc ... (names 0x443684)
- [.412799] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.11 Game Options view and the waiting box (Exe). Reports: View Game Options (command ... (names 0x4333a0, 0x4333d7, 0x4453e2, 0x4464b1)
- [.416361] system 13, 37. Menus, keys and dialogs (answers GAP-20): 23 / 1 / world view / 5018 End Turn / End Turn (names End Turn)
- [.417240] system 13, 37. Menus, keys and dialogs (answers GAP-20): 38 / 2 / a building placed / (clip only); 5032 End Turn / ... (names End Turn)
- [.845316] system 13, 37. Menus, keys and dialogs (answers GAP-20): Quirks: A refused opening of Unit Orders ends the box before it shows (EndDialog ... (names 0x441fd2, 0x445487)
- [.848904] system 13, 37. Menus, keys and dialogs (answers GAP-20): From the code, with what was seen in play named: A building’s double-click in ... (names End Turn)
- [.466646] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.13 Mouse on the world map (Exe; map-area mouse messages in 0x425ebc: press 0x425a5b, ... (names 0x4454cd, F23.6)
- [.112378] system 15, Race advisor situations: 27 / Battle result: enemy driven away / RSLT / 1/1/1/1/1/1/1 / “Opponent Surrenders” ... (names 0x441d98, T7)
- [.276379] system 15, Race advisor situations: How advisor clips play (Exe; pick 0x42a970, show 0x454851, video window 0x4542ec, idle loop ... (names Formulas 30, random number)
- [.123867] system 15, How sounds are played: - Pitch. Battle sounds and the settlement ambience sounds play at a random 85–114% ... (names Formulas 30)
- [.125096] system 15, Battle sounds: Unit destroyed: infantry (Militia included), Sea Transport, Command Corps, Scout or Colonizer (0x452b50, by ... (names 0x42351d)
- [.125594] system 15, Battle sounds: A Juggernaut attacks a building / While a Juggernaut heads for its building target ... (names Formulas 30)
- [.125716] system 15, Settlement ambience: While a settlement is shown, three ambience slots run at once. Each slot picks ... (names Formulas 30)
- [.736495] system 15, Music: The next track is chosen on the sound tick (0x44f5a3) when Background Music On ... (names Formulas 30)
- [.246251] system 13, Event messages: - The log holds at most 50 messages (0x571db8, 16 bytes each, count 0x5720d8) ... (names 0x4371aa)
- [.246404] system 13, Event messages: - Priority orders the log: before the turn's messages are shown (call 44 "0.5", ... (names random number)
- [.138917] system 0, Data tables in the exe: 0x479338 / Pointer to the version-limits function: full game 0x42fdf4 (keys 1–6 give 7, ... (names 0x42fe65)
- [.532018] system 0, Data tables in the exe: 0x47ff78, 0x47ff88 / Metal order, 4 dwords each: resource codes 7, 6, 5, 4 ... (names 0x4438bd, 0x443935)
- [.548177] system 0, Data tables in the exe: 0x476fa0, 0x476fe0, 0x477270, 0x477960, 0x47af84, 0x4aec58, 0x4aeca8, 0x4aef90, 0x480908 / Small string pointer tables ... (names 0x440696, Formulas 30)
- [.121573] system 0, Key code locations: 0x453338, 0x45318c / City Center victory check and tie handling; colony elimination (Formulas 34) (names Formulas 34)
- [.121672] system 0, Key code locations: 0x442dd1, 0x44b0d5, 0x445300, 0x446dd6 / Places that show the busy cursor (Formulas 36) (names 0x442dd1, 0x446dd6)
- [.203002] system 0, Developer labels in the code: The exe carries the developers' own names for many steps (Exe). They change no ... (names 0x430296, 0x44066c, 0x440678)
- [.203407] system 0, Developer labels in the code: Main routine 0x442dd1, startup (written to DEBUG.TXT) / GetDeviceCaps, FindCD, SalesPitch, PreloadSprites1, Intro, FreeSmacker, ... (names 0x442dd1)
- [.203726] system 0, Developer labels in the code: Main routine, turn loop (0x430296) / 0.1–0.8, then 1, 2, 4, 5, 7, 8, ... (names 0x430296, F23.2)
- [.204177] system 0, Developer labels in the code: Economy step 0x4404a9 (0x430296) / L-1 to L-17 / One label before each pass. ... (names 0x430296, 0x4404a9, F23.5, Formulas 23)
- [.204330] system 0, Developer labels in the code: Paying for things (0x430296) / Collect Req. Res (0x443935), Collect Material (0x4440a0) / Gathering ... (names 0x430296, 0x443935)
- [.204457] system 0, Developer labels in the code: Random rolls (0x440678, 0x44066c) / GameSeed, Combat, Art, DoRiot, Revolt, Revolt2, Revolt3, AiTeam, FindArtifact, ... (names 0x44066c, 0x440678)
- [.498032] system 16, Save file layout: The save file is written by 0x43846e and read by 0x438579 (its call of ... (names 0x43846e)
- [.507174] system 16, Game header (block 2): 0x00 / 4 / 0x4ed500 / Turn number / F23.2 (names F23.2)
- [.507689] system 16, Game header (block 2): 0x20 / 16 / 0x571da4 / Serial counters / 8 words, 0x2000 + 0x800 ... (names 0x571da4, Formulas 23)
- [.510084] system 16, Player records (block 4): 0x08 / 1 / Turn done / Set when the colony ends its orders, ... (names 0x4361bc, 0x4424e5, T8)
- [.510779] system 16, Player records (block 4): 0x3C / 2 / Research points / This turn's total, written by the territory ... (names F23.5)
- [.512370] system 16, Territories (block 11): The writer 0x437dbe saves territories 1 to the territory count (0x47fb68); territory 0 is ... (names 0x445487, 0x4454cd)
- [.569931] system 16, Territories (block 11): 0x36 / 1 / Unhappy icons / Stored by step 7 from 0x440114 (0x442089, ... (names F23.4)
- [.570157] system 16, Territories (block 11): 0x38 / 2 / Last turn's colonists / Copy of +0x30 made by step ... (names F23.4)
- [.515059] system 16, Buildings (block 9): The writer 0x437a58 counts the records in use (type byte +0x4 not 0) of ... (names 0x445487)
- [.516440] system 16, Buildings (block 9): 0x00 / 2 / Number / Serial number from the owner's counter (Formulas 23, ... (names Formulas 23)
- [.519609] system 16, Units (block 10): The writer 0x437be7 counts the records in use (type byte +0x6 not 0) of ... (names 0x4454cd)
- [.520891] system 16, Units (block 10): 0x02 / 2 / Covert hit mark / Set at every step 7 for ... (names F23.4)
- [.521287] system 16, Units (block 10): 0x0A / 1 / Move points left / The unit's move points left, not ... (names F23.4)
- [.521590] system 16, Units (block 10): 0x25 / 1 / Mission / 0 none, 1–6 covert, 7 Shaman Dance, 8 ... (names 0x451365)
- [.522741] system 16, Computer players (block 12): The writer 0x4380d8 first checks every task force (0x41c0b8: a member slot whose unit ... (names 0x4454cd)
- [.525338] system 16, Small blocks (1, 3, 5, 6, 7, 8): Id block (1): 0x7A bytes built on the stack by 0x4373dc and checked by ... (names 0x43846e)
- [.527072] system 16, Small blocks (1, 3, 5, 6, 7, 8): Message log (7): the count is the game header +0x3C (0–50). For each entry ... (names 0x4371aa)
- [.529233] system 16, Territory squares: 0x19 / 1 / Remembered race / Building race byte +6, from the same ... (names 0x441fd2)
- [.529641] system 16, Territory squares: The remembered fields are what other colonies' views draw (0x44a7xx–0x44ad61, 0x458979); step 7 (0x441fd2) ... (names 0x441fd2)
- [mghqw6rscwp.1230] system 13, U1 Screen flow: The program runs startup once, then loops: start menu → setup screens → new-game ... (names 0x442dd1, F23.2)
- [mghqw6rscwp.192186] system 13, U1 Screen flow: Loading a saved game (session 57). The load command (0x4387fc: File menu 120 and ... (names 0x4360f7, 0x4361eb, 0x4371aa, 0x441fd2)
- [mghqw6rscwp.439834] system 13, U1 Screen flow: After the load, a load from the start menu and a Load Game during ... (names 0x4371aa, 0x441d36, 0x4424e5, 0x44269b)
- [mghqw6rscwp.150351] system 13, U1 Screen flow: Waiting for Game (0x43cc73; not a rule; session 50). Opened on a joining computer ... (names game master)
- [mghqw6rscwp.2853] system 13, U1 Screen flow: - Select Your Race (dialog 9800, 0x45bcef; T4). (names 0x45bcef, T4)
- [mghqw6rscwp.3498] system 13, U1 Screen flow: - The player gives orders on the world map and in the settlement view, ... (names End Turn)
- [mghqw6rscwp.3804] system 13, U1 Screen flow: U1.5 After a game. DEADLOCK.PRF is written (0x43d049) and the game is closed (0x440fac(1); ... (names 0x410963, 0x446aaa, 0x446c3f, 0x446dd6)
- [mghqw6rscwp.155303] system 13, U2 Main window: Main window messages (proc 0x445199; not a rule; session 51). Create (0x444374): the game ... (names 0x42fe65, 0x45417a)
- [mghqw6rscwp.47352] system 13, U2 Main window: End Turn / button / 2 / 18 (double width) / 23 / Yes ... (names End Turn)
- [mghqw6rscwp.48370] system 13, U2 Main window: - Every item's stored rectangle (used for clicks) is H − 6 high, at ... (names End Turn)
- [mghqw6rscwp.48950] system 13, U2 Main window: - Countdown: while a turn countdown runs (T2; seconds left in 0x4816dc, set by ... (names T2)
- [mghqw6rscwp.180658] system 13, U2 Main window: Production part (part 4, 0x4247b3; not a rule; session 56). Nothing is drawn while ... (names F23.1)
- [mghqw6rscwp.333616] system 13, U2 Main window: Network turn-done boxes (0x424174; not a rule). Only in a network game (0x47fab0 not ... (names 0x4362ca, 0x445380, 0x446463, 0x4464b1)
- [mghqw6rscwp.4769] system 13, U3 Menus, keys and mouse: &Map / &Next Territory N (630) · &Previous Territory P (640) · — · ... (names End Turn)
- [mghqw6rscwp.5782] system 13, U3 Menus, keys and mouse: Notes: the Alt+1 to Alt+6 tax-level items (513–518) are not in the resource; the ... (names End Turn)
- [mghqw6rscwp.246032] system 13, U3 Menus, keys and mouse: Key state and the message pump (session 89; menus_keys.json key_state and message_pump). The exe ... (names 0x45417a)
- [mghqw6rscwp.152552] system 13, U3 Menus, keys and mouse: Message pump (0x4411b8; not a rule; session 50). Waiting loops (still screens, the network ... (names 0x45417a)
- [mghqw6rscwp.134768] system 13, U3 Menus, keys and mouse: A pick-up on the map (F37.13: colonists, a resource, a unit, Demolish, and the ... (names 0x45417a)
- [mghqw6rscwp.184017] system 13, U4 World map view: - Edge scrolling while dragging (0x425762; session 56). On each tick of the map-area ... (names 0x43611a, 0x4362ca, T2)
- [mghqw6rscwp.61214] system 13, U4 World map view: - Then for each territory in use (cell count +0x7e not 0, not an ... (names F23.6)
- [mghqw6rscwp.62103] system 13, U4 World map view: - Then the same overlays as the top-down view (U4.4), placed at the isometric ... (names F23.6)
- [mghqw6rscwp.62235] system 13, U4 World map view: U4.4 Territory overlays (both views). Each is placed from a cell of the territory's ... (names 0x4362ca)
- [mghqw6rscwp.201727] system 13, U4 World map view: - Unit icon details (session 64). Counting (0x430f04, over the unit array in order): ... (names 0x430e4c)
- [mghqw6rscwp.190283] system 13, U4 World map view: - What a point on a territory's 4 × 3 info block hits (0x43417e(x, ... (names 0x430e4c)
- [mghqw6rscwp.64323] system 13, U4 World map view: - Settlement marker: F23.6 (size by population, City Center, flag, population text, plague). (names F23.6)
- [mghqw6rscwp.146559] system 14, U4.6 World picture: - Ground patches (0x43e0b1; bar 50–100%, 50 + 10 × pass + 10 × ... (names 0x4636fc)
- [mghqw6rscwp.189292] system 13, U5 Settlement view: - Last, the caption (0x44a387, session 57): the territory name 16 pixels below the ... (names 0x430e4c, F23.6)
- [mghqw6rscwp.210768] system 14, U5 Settlement view: Seen copies (0x44a5fe(square, x, y), below seen level 4): a building record is made ... (names 0x441fd2)
- [mghqw6rscwp.234210] system 13, U6 Dialogs: Dialogs that Windows draws (session 87; dialogs.json opening.system_dialogs; rules spec F37.4). Two kinds of ... (names 0x42fe65, 0x43846e, 0x44554e, 0x447134)
- [mghqw6rscwp.11275] system 13, U6.1 Setup dialogs: 9800 Select Your Race (0x45bcef, proc 0x45bbe9; T4) — 241 × 250, MS Sans ... (names 0x45417a, 0x45b9d9, 0x45ba81, 0x45bcef)
- [mghqw6rscwp.110839] system 13, U6.1 Setup dialogs: Behavior (return value): the dialog closes with 1 from its timer once every colony ... (names 0x45b76c, T4)
- [mghqw6rscwp.14393] system 13, U6.2 In-game dialogs: 10200 Oolan's Advice (advisor question, proc 0x43694d, F37.12: opened by New Game 0x435c8f, by ... (names 0x441d98)
- [mghqw6rscwp.216295] system 13, U6.2 In-game dialogs: Unabashed Sales Pitch before research (limited version only; 0x436b5b; not a rule; session 76). ... (names 0x440696, Formulas 30)
- [mghqw6rscwp.16394] system 13, U6.2 In-game dialogs: 10400 3 Button Dialog (message box with three buttons, 0x45a5fc, proc 0x45a575, U8.1; uses ... (names End Turn)
- [mghqw6rscwp.226332] system 13, U6.2 In-game dialogs: Construction-site box (template 10400, proc 0x45b64b, opened by the building orders 0x433f8f at 0x43402c ... (names 0x443684)
- [mghqw6rscwp.227602] system 13, U6.2 In-game dialogs: Sale offer box of the buyer (template 10400, proc 0x45541a, opened at 0x446129 by ... (names 0x446b9e)
- [mghqw6rscwp.72946] system 13, U6.3 Colony management dialogs: Behavior of 12500 and 12600 (proc 0x457aaa; opened by 0x433f8f: 12500 for a building ... (names 0x443684)
- [mghqw6rscwp.74308] system 13, U6.3 Colony management dialogs: Behavior (0x45c497; list 0x45bfc7, details 0x45bd3c, commands 0x45c074; rules in the rules spec's section ... (names 0x4435c5, 0x443684, 0x4438bd)
- [mghqw6rscwp.116882] system 13, U6.3 Colony management dialogs: Behavior, list entries (draw item 0x4586fe; the tree is built by 0x45803b, rules spec ... (names F23.6)
- [mghqw6rscwp.118573] system 13, U6.3 Colony management dialogs: - 0x10000000 unit (low word = unit id, 0x4454cd): icon 0x430b24(owner, type); own unit: ... (names 0x4454cd)
- [mghqw6rscwp.168068] system 13, U6.5 Network dialogs: Waiting for More Players box (template 10400, modal, proc 0x45a6cc; not a rule except ... (names 0x4464f7, 0x4466d8, game master)
- [mghqw6rscwp.41012] system 13, U6.5 Network dialogs: 18500 Downloading Save Game (modeless, opened at 0x41067e and 0x41091e; proc 0x410074; T8) — ... (names T8)
- [mghqw6rscwp.79324] system 13, U6.5 Network dialogs: Behavior (proc 0x410074; modeless, handle 0x4d2d10; T8): it shows the progress of sending a ... (names 0x4101a3, 0x410565, 0x410886, 0x410963)
- [mghqw6rscwp.102667] system 13, U6.5 Network dialogs: Re-synching Machines box (network games only; 0x44236c, proc 0x44214a; rules F23.2). While a machine ... (names 0x410565, 0x43846e, 0x4424e5, 0x44265d)
- [mghqw6rscwp.175662] system 13, U6.5 Network dialogs: Mplayer hooks (session 54; not a rule). Under MPLAYER the Re-synching Machines box (0x410e1a ... (names game master)
- [mghqw6rscwp.41605] system 13, U6.6 Debug and unused dialogs: Commands 991–994 (0x444b09, and 0x445128 while busy) call 0x430561 with 0–3: 991 opens 9050 ... (names 0x441d36)
- [mghqw6rscwp.188038] system 0, U6.6 Debug and unused dialogs: Debug log (session 57). DEBUG.TXT is opened and closed again for each write (0x46162c). ... (names 0x430296, 0x4333a0)
- [mghqw6rscwp.165895] system 13, U7 Reports and logs: Combat Report picker and Statistics: opening and buttons (session 53). Combat Report picker (9875, ... (names F23.6)
- [mghqw6rscwp.52873] system 13, U7 Reports and logs: - Cancel skips the rest: it runs the shown message's handler only if it ... (names 0x4371aa)
- [mghqw6rscwp.55210] system 13, U8 Messages, advisors and help: - The picture (record +0x10) is drawn by the dialog into its picture control ... (names End Turn)
- [mghqw6rscwp.122425] system 14, U9 Battle screen: - How the ground picture is made (0x449bd3 at Settlement Detail 1–4; closed in ... (names 0x440696, Formulas 30)
- [mghqw6rscwp.84315] system 13, U9 Battle screen: U9.3 Playback (0x452f95, run on each tick of the map-area window's 66 ms timer ... (names 0x43611a, T2)
- [mghqw6rscwp.265465] system 14, U10 Art by screen: Animation scripts (session 95; rewrite data sprite_groups.json, object animation). A group's script (entry +4) ... (names 0x440696)
- [mghqw6rscwp.141343] system 14, U10 Art by screen: Sprite memory (session 49). A group's pixels are in memory when its frame records' ... (names 0x442dd1)
- [mghqw6rscwp.88945] system 14, U10 Art by screen: Turn countdown digits / 011 (0x48353c) / 0–9; 10–19 under 10 seconds / U2.2, ... (names T2)
- [mghqw6rscwp.89849] system 14, U10 Art by screen: Settlement marker / F23.6 (its paragraph What the levels allow) and the rules spec ... (names F23.6)
- [mghqw6rscwp.100518] system 15, U11 Sound and video cues: Tutorial / Each step completed / Oolan's tutorial clips in order / 0x44d2cf → ... (names T1, T7)
- [mghqw6rscwp.100886] system 15, U11 Sound and video cues: Opponent Surrenders / Another colony leaves the game / Situation 27 / 0x441d98 / ... (names 0x441d98, T7)
- [mghqw6rscwp.277285] system 15, U11 Sound and video cues: Movie size, place, frames and closing (session 103; rewrite data audio_video.json, video_rules). Every movie ... (names 0x4371aa, 0x45417a)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| buildings.csv | (whole file), also read here by 0x429ad6, 0x42a07a, 0x441fd2 (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| formula_tables.json | tables.metal_order, also read here by 0x4438bd, 0x443935 (listed under system 4) | 0x47ff78 | R1 .156939 |
| formula_tables.json | tables.metal_value, also read here by 0x4438bd, 0x443935 (listed under system 4) | 0x47ff88 | R1 .156939 |
| races.csv | (whole file), also read here by 0x441c11, 0x441f8e (listed under system 1) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| strings.json | tables.string_pointers, also read here by 0x441d98, 0x44554e (listed under system 13) | 0x4a1054-0x4a1a97 (657 dword slots; the strings they point to follow from 0x4a1a98) | Appendix .545481 (the block), .535609 (0x4a1148, 0x4a1410), .540420 (0x4a1300), .540970 (0x4a1314) |
| strings.json | tables.code_literals, also read here by 0x443935, 0x44554e (listed under system 0) |  | Developer labels .203002; DEBUG.TXT .205019; command codes F37.8 .406075 |
| technologies.csv | (whole file), also read here by 0x441c11, 0x44df27 (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |
| units.csv | (whole file), also read here by 0x4230a7, 0x4232da, 0x42351d, 0x42a13c (listed under system 8) | 0x498540 0x498798 | Appendix .119788 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 103 | 0x4b4250 | Network load: session slot races (runtime) | Documented | T8 |
| 104 | 0x44554e | Player disconnected (network); host removes that colony | Documented | T7, T8 |
| 105 | 0x446ccb | Host change: new game master ready | Not a rule | T8 |
| 106 | 0x445511 | Colony leaves the game (surrender, quit, disconnect) | Documented | T7 |
| 135 | 0x446843 | Choose home (landing) territory | Documented | T4 |
| 136 | 0x4468d6 | Choose race | Documented | T4 |
| 137 | 0x446463 | End turn | Documented | T1 |
| 138 | 0x44664d | Network: sync acknowledged | Not a rule | T8 |
| 139 | 0x446667 | Network: random-number check | Not a rule | T8 |
| 140 | 0x446cf4 | Host change: switch to new game master | Not a rule | T8 |
| 141 | 0x446d1d | Host change: new game master takes over | Not a rule | T8 |
| 142 | 0x44533e | End every player's turn (command 53; sender never called) | Documented | T2 |
| 143 | 0x4453c9 | Take back End Turn | Documented | T1 |
| 144 | 0x410886 | Network save: start (NetGame.Sav) | Not a rule | T8 |
| 145 | 0x410938 | Network save: receive a block | Not a rule | T8 |
| 146 | 0x410a20 | Network save: finish and load | Not a rule | T8 |
| 147 | 0x41099f | Network save: write received blocks | Not a rule | T8 |
| 148 | 0x410a70 | Hand a player slot back to a human | Not a rule | T8 |
| 149 | 0x4464f7 | Network: a player joins the session (type 9) | Not a rule | T8 |
| 150 | 0x44653c | Network: game setup sent to every player (type 12) | Not a rule | T8 |
| 158 | 0x4406b8 | Main routine, call 8: startup, store one value at 0x4dd924 | Not a rule |  |
| 174 | 0x441fd2 | Main routine, call 24: new game, territory refresh (step 7) once before turn 1 | Documented | F23.2, F23.4 |
| 182 | 0x441d36 | Main routine, call 32: visibility levels 0-4 per territory and player | Documented | F23.4, F23.6 |
| 186 | 0x4371aa | Main routine, call 36: clear the message log | Not a rule | F23.2 |
| 188 | 0x4333a0 | Main routine, call 38: turn loop head, count human players | Documented | F23.2 |
| 189 | 0x446d6c | Main routine, call 39: start of turn, last human becomes host | Documented | F23.2 |
| 191 | 0x44269b | Main routine, call 41 "0.2": battle reports (message 30) and new-orders prompt (message 69) | Documented | F23.2 |
| 192 | 0x4424e5 | Main routine, call 42 "0.3": network sync point ("WaitSync") | Not a rule | F23.2 |
| 193 | 0x443536 | Main routine, call 43 "6": post shipping messages (48) queued in the last resolve | Documented | F23.2 |
| 198 | 0x440456 | Main routine, call 48 "1": bar refresh | Documented | F23.1 |
| 201 | 0x4362ca | Main routine, call 51 "7": orders (unit destinations, turn-1 greeting or Skirineen visit, computer ministers, then wait for humans) | Documented | F23.2 |
| 203 | 0x43846e | Main routine, call 53 "9": autosave to AUTOSAVE.SAV | Documented | F23.2 |
| 205 | 0x4371aa | Main routine, call 55 "11": clear the message log | Not a rule | F23.2 |
| 206 | 0x44265d | Main routine, call 56 "12": close a window | Not a rule | F23.2 |
| 207 | 0x45417a | Main routine, call 57 "13": close the video window | Not a rule | F23.2 |
| 208 | 0x4424e5 | Main routine, call 58 "14": network sync point | Not a rule | F23.2 |
| 209 | 0x442c6b | Main routine, call 59 "10": sort the building and unit lists by number | Documented | F27.1 |
| 210 | 0x451365 | Main routine, call 60 "15": missions, first pass (Repair, Uncloak, Sabotage, Transfer) | Documented | Formulas 23, F27.1-F27.4 |
| 211 | 0x4404a9 | Main routine, call 61 "16": economy step | Documented | Formulas 23 step 3, F23.5 |
| 214 | 0x440456 | Main routine, call 64 "19": bar refresh | Documented | F23.1 |
| 215 | 0x451365 | Main routine, call 65 "20": missions, second pass (Spy, Subvert, Poison, Steal, Shaman, Settle) | Documented | Formulas 23, F27.1, F27.5 |
| 216 | 0x441fd2 | Main routine, call 66 "21": territory refresh (step 7) | Documented | F23.4 |
| 222 | 0x443516 | Economy step, call 2 "L-1": clear the shipment log (0x5720ec, up to 100 entries) | Documented | Formulas 23 step 3, F23.5 |
| 223 | 0x4435c5 | Economy step, call 3 "L-2": clear each territory's wanted levels (+0x670, 11 values) | Documented | Formulas 23 step 3, F23.5 |
| 225 | 0x42a92f | Economy step, call 5 "L-4": production pass 1, every owned territory (resources, trade, research, culture, art, construction, upgrades, unit building) | Documented | Formulas 23 step 3, F23.5 |
| 227 | 0x44427c | Economy step, call 7 "L-6": automatic shipping of resources 1 to 10 ("Collect Material") | Documented | F23.5 |
| 230 | 0x42a92f | Economy step, call 10 "L-9": production pass 2, steel and triidium conversion | Documented | Formulas 23 step 3, F23.5 |
| 231 | 0x42a07a | Economy step, call 11 "L-10": construction sites gather missing materials | Documented | F23.5, B2, F27.1 |
| 232 | 0x42a13c | Economy step, call 12 "L-11": queued units gather missing materials | Documented | F23.5, B8 |
| 237 | 0x440456 | Economy step, call 17 "L-16": bar refresh | Documented | F23.1 |
| 266 | 0x47aa98 | Message 28: %s has run out of fuel. It has crashed somewhere in %s. There were n... | Documented | F23.4 |
| 267 | 0x47aaaa | Message 29: %s had to be disbanded. There were too many units in %s. | Documented | F23.4, U1 |
| 268 | 0x47aabc | Message 30: %s | Documented | F23.2, F23.3 |
| 284 | 0x47abdc | Message 46: %s technology has just been developed! | Documented | F23.5 |
| 285 | 0x47abee | Message 47: Our research center has come on-line. We may now begin to research ne... | Documented | F23.5 |
| 348 | 0x4805f9 | Unable to connect to the new game master. | Documented | T8 |
| 390 | 0x4a597b | Synchronization may take a long time. This is especially true if everyone has ended their... | Not a rule |  |
| 419 | 0x410148 | Function | Not a rule | UI U6.5 |
| 420 | 0x4101a3 | Function | Not a rule | UI U6.5 |
| 421 | 0x41027d | Note each session slot's race before a network load | Documented | T8 |
| 422 | 0x4102b6 | Swap loaded colonies into the slots that picked their race | Documented | T8 |
| 423 | 0x4103a4 | Renumber owners after a network load | Documented | T8 |
| 425 | 0x410565 | Load a network saved game and claim the local colony | Documented | T8 |
| 428 | 0x410938 | Function | Not a rule | UI U6.5 |
| 429 | 0x410963 | Function | Not a rule | UI U6.5 |
| 430 | 0x41099f | Function | Not a rule | UI U6.5 |
| 431 | 0x410a20 | Function | Not a rule |  |
| 432 | 0x410a4a | Make a player slot human (type 1) | Documented | T8 |
| 433 | 0x410a70 | Command 59 handler | Documented | T8 |
| 434 | 0x410a84 | Send command 59 and claim the slot | Documented | T8 |
| 435 | 0x410aa8 | Function | Not a rule |  |
| 713 | 0x41ff97 | Where a player sees a unit (other players' units) | Documented | F23.6 |
| 779 | 0x423038 | Does the territory hold a non-covert unit of another colony among its invaders | Documented | F23.4 |
| 781 | 0x4230a7 | Function | Documented | F23.4 (.200254) |
| 784 | 0x4232da | After-battle clean-up of one territory | Documented | F23.4 |
| 785 | 0x42351d | Function | Documented | F23.4 |
| 939 | 0x429ad6 | Set a building's bar kinds (construction while labor left) | Documented | F23.1, F28.4, B4 |
| 943 | 0x42a07a | Function | Documented | F23.5, B2 |
| 944 | 0x42a13c | Function | Documented | F23.5, B8 |
| 947 | 0x42a92f | Function | Documented | Formulas 23 step 3, F23.5 |
| 1019 | 0x42fe65 | Function | Documented | Formulas 30 |
| 1026 | 0x430296 | Function | Not a rule | Formulas 23 |
| 1052 | 0x430e4c | Function | Documented | F23.6 |
| 1085 | 0x4333a0 | Count human players (type 1 or 2) | Documented | F23.2, T8 |
| 1086 | 0x4333d7 | Count computer colonies (type >= 3) | Documented | T8 |
| 1087 | 0x4333fd | Count colonies (type not 0) | Documented | T8 |
| 1150 | 0x4360f7 | Start the turn countdown | Documented | T2 |
| 1151 | 0x43611a | Turn timer tick: expiry ends every colony's turn | Documented | T2, T8 |
| 1152 | 0x4361bc | Count colonies whose turn is done | Documented | T8 |
| 1153 | 0x4361eb | Start the Last Player countdown when one colony is left | Documented | T2, T8 |
| 1155 | 0x4362ca | Function | Documented | F23.2 |
| 1363 | 0x43ff3c | Rebuild bar kinds for every building | Documented | F23.1 |
| 1369 | 0x440456 | Bar refresh: auto-assign, 10,000 cap, rebuild bars | Documented | F23.1 |
| 1370 | 0x4404a9 | Economy step for all territories | Documented | Formulas 23 step 3, F23.5 |
| 1371 | 0x44066c | Function | Documented | Formulas 30, Developer labels (.203002) |
| 1372 | 0x440678 | Random number below n | Documented | Formulas 30 |
| 1373 | 0x440696 | Function | Documented | Formulas 30 |
| 1374 | 0x4406b8 | Function | Documented | Formulas 30 |
| 1398 | 0x441be5 | Player has a unit among a territory's invaders | Documented | F23.6 |
| 1399 | 0x441c11 | Seen level of a territory for a player (0-4) | Documented | F23.6 |
| 1400 | 0x441d36 | Refresh all seen levels | Documented | F23.6 |
| 1401 | 0x441d70 | End the turn of every computer colony | Documented | T8 |
| 1402 | 0x441d98 | Remove a colony from the game (command 13) | Documented | T7; Assets: Videos |
| 1403 | 0x441f8e | Change a territory's owner | Documented | F23.4 |
| 1404 | 0x441fd2 | Function | Documented | F23.2, F23.4, Appendix Save file layout |
| 1410 | 0x4424e5 | Function | Documented | T1, T2 |
| 1412 | 0x44253e | Function | Not a rule |  |
| 1417 | 0x44269b | Function | Documented | F23.2 |
| 1424 | 0x442bbd | Function | Documented | F27.1 |
| 1425 | 0x442be2 | Sort unit order list | Documented | F27.1 |
| 1426 | 0x442c11 | Function | Documented | F27.1 |
| 1427 | 0x442c3c | Sort building order list | Documented | F27.1, F23.5 |
| 1428 | 0x442c6b | Rebuild unit and building order lists | Documented | F27.1 |
| 1432 | 0x442dd1 | End-of-turn routine (calls every step in order) | Documented | Formulas 23, F23.2 |
| 1434 | 0x443516 | Clear the shipment log (L-1) | Documented | F23.5 |
| 1436 | 0x4435c5 | Clear every territory's wanted levels (L-2) | Documented | F23.5 |
| 1439 | 0x443684 | Metal payment helper (value of a metal) | Documented | F23.5, R1 |
| 1444 | 0x443896 | Metal payment helper | Documented | F23.5, R1 |
| 1445 | 0x4438bd | Metal payment helper (pay metal by value) | Documented | F23.5, R1 |
| 1446 | 0x443935 | "Collect Req. Res": gather a site's missing materials | Documented | F23.5, F22.1, R1 |
| 1456 | 0x443f61 | Function | Documented | F23.5 |
| 1459 | 0x44427c | Function | Documented | F23.5 |
| 1484 | 0x44533e | Function | Documented | T2 |
| 1485 | 0x44535b | Function | Not a rule | T2 |
| 1486 | 0x445380 | Function | Documented | T1 |
| 1487 | 0x4453c9 | Function | Documented | T1 |
| 1488 | 0x4453e2 | Function | Documented | T1, F37.11 |
| 1489 | 0x44540c | Function | Not a rule | Appendix: All actions are commands |
| 1490 | 0x445487 | Function | Not a rule | Appendix: All actions are commands |
| 1491 | 0x4454cd | Function | Not a rule | Appendix: All actions are commands |
| 1492 | 0x445511 | Function | Documented | T7 |
| 1493 | 0x44552e | Leave the game: send command 13, remove the colony | Documented | T7, F25.1 |
| 1494 | 0x44554e | Function | Documented | T7 |
| 1548 | 0x446463 | Function | Documented | T1 |
| 1549 | 0x4464b1 | End one colony's turn | Documented | T1, T8 |
| 1550 | 0x4464f7 | Command 9 handler: a player joins the next free slot | Documented | T8 |
| 1551 | 0x44653c | Function | Documented | T8 |
| 1552 | 0x44664d | Function | Documented | T8 |
| 1553 | 0x446667 | Function | Documented | T8 |
| 1554 | 0x4466d8 | Function | Not a rule |  |
| 1555 | 0x44681e | Function | Documented | T4 |
| 1556 | 0x446843 | Function | Documented | T4 |
| 1557 | 0x44685c | Function | Documented | T4 |
| 1558 | 0x4468d6 | Function | Documented | T4 |
| 1562 | 0x4469f6 | Function | Not a rule |  |
| 1563 | 0x446aaa | Function | Not a rule | Appendix: All actions are commands |
| 1564 | 0x446ac6 | Function | Not a rule | Appendix: All actions are commands |
| 1566 | 0x446b25 | Function | Not a rule | Appendix: All actions are commands |
| 1567 | 0x446b9e | Function | Not a rule | Appendix: All actions are commands |
| 1568 | 0x446c3f | Function | Not a rule | Appendix: All actions are commands |
| 1569 | 0x446c4f | Function | Not a rule | Appendix: All actions are commands |
| 1570 | 0x446ccb | Function | Documented | T8 |
| 1571 | 0x446cdc | Function | Documented | T8 |
| 1572 | 0x446cf4 | Function | Documented | T8 |
| 1573 | 0x446d05 | Function | Documented | T8 |
| 1574 | 0x446d1d | Function | Documented | T8 |
| 1575 | 0x446d37 | Function | Not a rule |  |
| 1576 | 0x446d6c | Function | Documented | F23.2, T8 |
| 1577 | 0x446dd6 | Function | Documented | T8 |
| 1578 | 0x447134 | Function | Not a rule | Appendix: All actions are commands |
| 1718 | 0x44df27 | Research per player (L-14) | Documented | F23.5 |
| 1983 | 0x45b76c | Function | Documented | T4 |
| 1984 | 0x45b7c2 | Function | Documented | T4 |
| 1986 | 0x45b8cb | Function | Documented | T4 |
| 1988 | 0x45b9d9 | Function | Documented | T4 |
| 1989 | 0x45ba81 | Function | Documented | T4 |
| 1992 | 0x45bc7c | Function | Documented | T4 |
| 1993 | 0x45bcef | Function | Documented | T4 |
| 2226 | 0x4636e0 | Function | Documented | Formulas 30 |
| 2227 | 0x4636fc | Function | Documented | Formulas 30 |
| 2495 | 0x571da4 | Serial counters, 8 words (run-time cells) | Documented | Formulas 23, F12.3 |
