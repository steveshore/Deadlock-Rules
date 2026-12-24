# 11 Victory and elimination

<!-- made by rewrite/tools/docs.py from spec rev 2855, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/11_victory/README.md](../pseudocode/11_victory/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

A colony wins in one of two ways: City Center victory, owning the number of City Centers chosen at setup (2, 3, 5, 7 or 10; Game Options, table 0x4af08c, `setup.json` victory_cities) and holding it for one full turn (V1, V5), or conquest victory, when every other colony is gone (V2). A colony is eliminated when it owns no counted territory; units do not keep it alive (V6).

Each turn, step 22 runs the victory check 0x453338 (F25.3). It first counts, for every colony, the territories it owns that are in use and are not barred from counting (F25.2), and their finished City Centers (F25.2, 0x453109; territory counts at 0x4a7590, City Center counts at 0x57e854); a colony with no counted territory is eliminated (0x45318c). Then the City Center tie rule runs over the players in slot order (moved here from Formulas 34): a player at or above the target is marked, a marked player qualifies the next turn, one qualifier wins, and with several (with different counts only when the later slot has the higher one, 0x4533ec) only those on the highest count that carry the has-won mark stay in the game and the target is raised to that count plus one.

A human player whose home territory is taken is asked once whether to surrender, at the start of the next turn (F25.1, step 0.7 0x442929; step 0.8 0x4428d6 forgets home territories owned by someone else). Accepting removes the colony at once (T7, command 13).

Messages 90 and 92 to 96 announce eliminations, defeat, victory, a raised target and the limited version's turn limit (message 91 is never posted). When message 92, 93 or 94 is shown in Current Events, the game end handler 0x436d06 shows the victory or defeat movie or its still and ends the game (quit flag 0x4dd918; the movies are in system 15). All these messages have category −1, which Current Events shows only while the Change Borders map setting (key B, 0x47faf8; 0, 1 or 2, and 1 when the program starts) is 1 (0x4364c0 at 0x43650a); at 0 or 2 the handler never runs and play goes on after a win or a defeat (F25.5). The City Center target 0x57e870 is not saved: loading a game sets it from the setup option again (F25.4).

The cost of City Centers (V3, V4) is in the Victory catalog table; how it grows is Formulas 17 in system 6.

## Rules (spec catalog)

### [.42745] Victory

[.42753] You win by owning the agreed number of territories with a finished City Center, captured ones included, counting only territories that are in use and lack the not-in-play flag (0x453109-0x453165), at two victory checks in a row (0x4533d9-0x453492), or by being the only colony left that owns territories (0x453529-0x453541). When two or more colonies qualify at the same check, only those on the highest count that carry the has-won mark stay in the game, every other colony is eliminated, and the number needed becomes that highest count plus one (0x45360c-0x453696; Formulas 34). Each colony is compared only with the best count of the slots before it (0x4533ec), so with different counts two qualify together only when the later slot has the higher count; with the higher count in the earlier slot that colony wins at once. After a win or a defeat the game ends only when its message is shown in Current Events, which needs the Change Borders map setting at 1 (F25.5).

<!-- table .174435 rows .174436 .174451 .174626 .174702 .174879 .174947 .175155 -->
| # | Rule | Tag |
| --- | --- | --- |
| V1 | City Center victory: own the number set at setup (2, 3, 5, 7 or 10) and hold it for one full turn (Formulas 25, 34). The choices are the Game Options radio buttons (table 0x4af08c). | Exe |
| V2 | Conquest victory: all other colonies are gone (Formulas 25, 34). | Exe |
| V3 | A City Center costs 500 credits, 600 labor, 250 metal and 50 energy (building cost table). A colony that has no City Center pays half the credits, 250 (0x429611-0x42962a). From the second one on, the credits, metal and energy are multiplied (V4). | Exe |
| V4 | Each City Center costs more than the last (Formulas 17). | Exe |
| V5 | Every territory the colony owns that has a finished City Center counts toward the target, including the starting one; a City Center under construction does not count, and only territories that are in use and lack the not-in-play flag are counted (F25.2, 0x453136-0x45315f). Only one City Center is allowed per territory, and the target must be held for one full turn (Formulas 25). | Exe |
| V6 | A colony is eliminated when it owns no territories; units don't count. When a human player's home territory is taken, they are asked once whether to surrender (Formulas 25). Surrendering removes the colony at once (T7). | Exe |

## Code behavior (spec Formulas)

### [.54971] 10. Corrections and additions to the catalog (part)

[.55604] - Only one City Center per territory. City Center victory needs the target number held for one full turn; for ties see Formulas 34.

### [.73920] 25. Victory, elimination and surrender (answers V5, V6)

[.73977] - City Center victory: count every territory you own that is in use, lacks the not-in-play flag and has a finished City Center, including your starting one (F25.2). Only one City Center per territory. The target must be held for one full turn. If two or more colonies qualify at the same check (with different counts only when the later slot has the higher one, 0x4533ec), the tie rule in Formulas 34 applies: only the colonies on the highest count that carry the has-won mark stay, every other colony is eliminated, and the target becomes that count plus one (0x45361e-0x453696).

[.74228] - Elimination: a colony is out when it owns no territories. Units still on the map don't keep it alive; the game announces that its remaining forces are fleeing the planet (0x453109-0x453187, 0x4534af-0x45351a, 0x4532b2-0x45332e, 0x45318c, message 90 text 0x47cb1e).

[.74400] - Surrender prompt: when a human player's home territory is captured, they are asked once whether to surrender (F25.1).

[.74512]   - Accept: the colonists evacuate and the game ends as a loss for that player (0x442a4a-0x442af2).

[.74589]   - Refuse: play continues and the question is not asked again (0x442a11-0x442a16, 0x442af4-0x442b28).

[.74650] - Conquest victory: every other colony is eliminated (0x453511-0x453517, 0x453529-0x453544).

[.214625] F25.1 Surrender prompt (Exe, start-of-turn steps "0.7" 0x442929 and "0.8" 0x4428d6). Each player's home territory is the landing territory set at game start (player field +0x6). At the start of a turn, before orders, if the local player is still in the game and their home territory is now owned by another colony or is neutral, a dialog headed "Surrender" asks "Are you quite sure you wish to surrender?". It is shown by the advisor of the race that owns the home territory; if the territory is neutral, by the race of the first other colony still in the game, and if there is none, no prompt appears. The home territory is then forgotten, so the question is asked only once per game. Yes: "Accepting Surrender" (the colonists evacuate to the colony ship and leave everything behind), then "We have lost the planet!", and the colony leaves the game at once (command 13, T7; 0x44552e at 0x442adc; in a network game a host that surrenders does not wait for the new host, T8). Then the defeat movie plays (Videos, situation 34; 0x454473 with message 92 at 0x442ae3, with no still screen if it cannot play) and the game ends (quit flag 0x4dd918 set at 0x442ae8; UI U1.5). No: "Refusing Surrender" and play goes on. Step "0.8" then forgets the home territory of every colony whose home is owned by another colony or is neutral (0x442909–0x44291b), so computer players are never asked, and retaking the home territory later does not bring the prompt back. The capture happens in one turn's resolve and the prompt comes at the start of the next turn.

[.216969] F25.2 What the victory check counts (Exe, 0x453109, run by the victory check 0x453338 each turn and twice, with the same result, when play starts, 0x4530cf and 0x443120). For each colony the code counts the territories it owns that are in use (cell count +0x7e not 0) and lack territory flag +0x1d bit 0x1; a colony whose count is 0 is eliminated. Among those territories it counts the ones with a finished City Center (a building of family 9 with no labor left, 0x428d9a), and that number is what the City Center victory target is compared with. A City Center still under construction does not count. At the start of play of every game, new or loaded from the setup screen (main-routine call 27, 0x4530cc at 0x443108) the counts are made (and a second time at 0x443120, before the first turn), the target is set from Game Options (0x47fb4c to 0x57e870, fixed for the game, F37.11), and the per-colony flags "reached the target last turn" (0x57e874) and "has won" (0x57e882) and the game-won flag (0x57e850) are cleared.

[.438872] F25.3 The victory check, in order (Exe, 0x453338, step 22 of every turn; skipped while the game is quitting or with one player). After the counts (F25.2), one pass over the colonies still in the game, in slot order (0x4533d9-0x453523), makes for each the target test of Formulas 34 and then the elimination test: one with no counted territory is eliminated (0x4532b2). In the limited version a game with no network (0x47fab0 = −1) ends for the local player once the turn number is 40 or more (a negative turn number also counts; 0x4534c9–0x4534f7): message 96, then that colony is eliminated (0x4534f9–0x45350a). The test is made only while the local colony still has a counted territory, and after its own City Center test in the same pass, so a local colony that qualifies on that turn is eliminated (messages 96 and 92) and is still the single winner (game-won flag, message 94) unless another colony also qualifies, or exactly one other colony is left with territories, which then wins by conquest (0x453529–0x453544). Eliminating a colony (0x4532b2) tells the local player message 92 if it is theirs and otherwise message 90 naming its race; then 0x45318c removes its units and frees its territories (Formulas 25): each territory it owns gets population 0 and no owner (0x4531de, 0x4531e4), and each building there is demolished with the refund of G9 (0x428caa at 0x45320a), so half the credits go to the eliminated colony's treasury and half of each material stays in the stockpile of the now neutral territory. With the debug see-all switch on (0x4d1d14) the local colony is never eliminated this way: computer flag 0x40 is cleared instead. A tie (below) still eliminates it: the tie step posts its own messages and calls 0x45318c without that test (0x45363a–0x453686). If exactly one colony with territories is left, it has won (conquest). One winner: the game-won flag is set (0x57e850); the local player gets message 94 if they won, otherwise message 93 naming the winner and the target if the local colony is still in the game. Only colonies that qualified by City Centers are named (0x453408–0x45347f), so a conquest winner that did not also qualify is not named: message 93 then names no race (possible only while the debug see-all switch keeps the local colony in the game). Two or more winners: every colony below the top count or without the win mark is eliminated (0x45361e–0x453630; the mark is set only for a winner, 0x453483 and 0x453537, and cleared only by new-game setup 0x4530cc and the network rejoin load 0x4104eb, F25.4, so a mark from an earlier tie still keeps a colony at the top count), the local player getting message 93 for their own colony and 90 for any other; the target becomes the top count + 1 and the local player, if still in the game, gets message 95 naming the winners and the new target. Message 91 is never posted.

[.628731] Elimination in a network game (0x45318c, T8). A colony of player type 1, 2 or −1 first leaves the network session as a dropped player (0x446dd6 at 0x453251, without sending command 13), and its player type then becomes 0. If the eliminated colony is not the local player's, only one human is left (0x4333a0, unclaimed slots counted) and no colony has won yet (game-won flag 0x57e850 clear), the game plays on locally as in T8: the local player becomes host and every computer colony's turn is ended (0x441d70; 0x453286–0x4532a1). Unlike 0x446d6c it does not close the network connection here (that happens when the game is closed, UI U1.5) and changes no other slot, since the only human left is the local player. Once a colony has won, the network is kept.

[.505985] F25.4 What a saved game keeps of the victory state (Exe, header writer 0x4374c9, reader 0x4375a8, Load Game 0x438579). The City Center target 0x57e870 is not saved: Load Game sets it to the setup's City Centers option again (0x4387b8), so a target raised by a tie (Formulas 34) falls back to the setup value after loading. The marks for players who reached the target last turn (0x57e874, 7 words) are written into the header but never read back: after a load during play (command 120) they keep the values of the game that was running; a game loaded from the setup screen has them cleared when its play starts by main-routine call 27 (0x4530cc at 0x443108), which runs for new and loaded games alike, also clears the has-won marks and the game-won flag and sets the target from 0x47fb4c again; the only other clearing is the network rejoin load (0x4104eb). The has-won marks 0x57e882 and the game-won flag 0x57e850 are not saved.

[.938308] F25.5 The game’s end after a win or a defeat (Exe). The victory check only posts messages; it does not end the game. Messages 92 (the local colony is eliminated), 93 (another colony has won, or the local colony lost a tie) and 94 (the local colony has won) carry the game-end handler 0x436d06, which plays the victory or defeat movie, or shows its still, and then sets the quit flag 0x4dd918 (0x436d77, 0x436de0, 0x436e72); the turn loop stops only on that flag (0x443413). The handler runs only from Current Events, for an entry that is shown, by OK or by Cancel (UI U7.2; 0x436810, 0x436881). Messages 90 to 96 have category −1 in the event message table (+8), and for category −1 the shown test reads the Change Borders map setting 0x47faf8 in place of a switch (0x4364c0 at 0x43650a): key B cycles it 0, 1, 2 in the world view (0x43235c), it is 1 when the program starts, and it is neither saved nor reset by a new game. So a win or a defeat ends the game only when Current Events shows its message with that setting at 1. At 0 or 2 the messages stay in the Event Log and play goes on: none of the quit flag’s other writers runs on a win or a defeat (the accepted surrender 0x442ae8, New Game 0x435d2d, closing the main window 0x44442d, 0x44438c, a quit message 0x4411ea, Quit Game in the Re-synching Machines box 0x4422ee, Cancel during the world build or on the landing screen 0x457ce4, 0x45ca5e, and load and memory errors 0x410622, 0x4386ae, 0x43f1b7, 0x4428a2, 0x4428c9). A single winner keeps its mark (0x57e874 is not cleared when it qualifies, 0x453483-0x453490) and qualifies again at each later check while it holds the target or is the only colony left, so message 94 or 93 is posted again each turn and the game ends at the first Current Events that shows it; an eliminated local colony gets message 92 only once (0x4532d9).

### [.89938] 34. Turn order and ties between players (part)

[.90461] City Center tie rule. Each turn, for players in slot order (0x453338, called at 0x4433ee; only in a game with more than one player, 0x45336d; only finished City Centers count, 0x453109, 0x428d9a):

[.90522] - A player is marked as having reached the target when their count is at or above it (0x57e870; 0x4533e0) and not below the highest such count of the slots checked before them (0x4533ec). If they were already marked at the last check, they now qualify (0x4533f9-0x453490). Failing either test clears the mark (0x4534a5), so they must pass at two checks in a row.

[.90644] - A player whose count is lower than the best count seen so far in the loop loses their mark. Because the loop runs in slot order, this can reset a higher-numbered player's progress: each player is compared only with the best count of the players before it (0x4533ec, 0x45349c), so an earlier player holding the target with fewer City Centers keeps its mark.

[.90825] Then:

[.90832] - One player qualifies: they win ("Gallius IV is ours forever"); everyone else is told their claim is lost (message 94 to the winner, message 93 to every other player still in the game, 0x45354f-0x453602).

[.90939] - Two or more qualify: only the players tied on the highest count that carry the has-won mark stay in the game (0x45361e–0x453630). The mark is set when a player qualifies (0x453483) or wins by conquest (0x453537) and is cleared only by new-game setup (F25.2) and the network rejoin load (F25.4), so a player tied on the highest count that reached the target only this turn is eliminated, while one marked in an earlier tie stays. Every other colony is eliminated, including any that also held the target with fewer City Centers. The target becomes that highest count + 1, and the survivors are told the victory condition went up.

[.91222] - Only one colony left with territories: conquest victory (0x4534af-0x453547).

## See also

Blocks of other systems that name this system's rules or code:

- [.147465] system 1, Game setup: Victory / City Centers needed to win: 2, 3, 5, 7 or 10 (Game ... (names City Centers needed to win)
- [.431347] system 1, 18. Building the world map: Game Options dialog (dialog 9000; init 0x459273, commands 0x45957c). Number of Players: Two to ... (names Victory Condition)
- [.73295] system 2, 23. End-of-turn order (answers T6): - Victory and elimination checks (Formulas 25). (names Formulas 25)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x4428d6, 0x442929, F25.1)
- [.86601] system 9, 32. Upkeep and capturing territories: - Capturing a colony's home territory gives only the messages of any capture (36 ... (names Formulas 25)
- [.329598] system 12, 33. How the original computer players work: - Pummel (kind 12, phase 0, 0x41e6cf): with n members it looks for a ... (names F25.2)
- [.460592] system 12, 33. How the original computer players work: - Personality changes (0x414f00(p); each computer turn right after the territory counts, from 0x4362ca; ... (names City Centers needed to win)
- [.90040] system 2, 34. Turn order and ties between players: - During planning, each order takes effect at once on the machine where it ... (names 0x4428d6)
- [.111048] system 15, Race advisor situations: 10 / City Center news / XENO / 4/4/4/4/4/4/4 / messages 53, 54; the ... (names F25.2)
- [.111990] system 15, Race advisor situations: 22 / Battle taunt: we overran you / DCDE / 1/1/1/1/1/1/1 / surrender prompt ... (names 0x442929, F25.1)
- [.112067] system 15, Race advisor situations: 23 / Battle taunt: you are conquered / DCDE / 1/1/1/1/1/1/1 / surrender prompt, ... (names 0x442929)
- [.112147] system 15, Race advisor situations: 24 / Battle taunt: unwise move / DCDE / 1/1/1/1/1/1/1 / surrender prompt, No: ... (names 0x442929)
- [.112823] system 15, Race advisor situations: 33 / Victory movie / VICT / 1/1/1/1/1/1/1 / victory movie for message 94 ... (names 0x436d06)
- [.112891] system 15, Race advisor situations: 34 / Defeat movie / MISC DEFEATH/L / 1/1/1/1/1/1/1 / defeat movie for messages ... (names 0x436d06)
- [.246968] system 13, Event messages: - Showing: the dialog steps through the sorted log and shows each message whose ... (names 0x436d06, F25.5)
- [.535109] system 0, Data tables in the exe: 0x4af074, 0x4af088, 0x4af08c, 0x4af0a4 / Game Options: computer flags by skill, 5 dwords (0x28, ... (names V1)
- [.121573] system 0, Key code locations: 0x453338, 0x45318c / City Center victory check and tie handling; colony elimination (Formulas 34) (names 0x45318c, 0x453338)
- [.962280] system 16, What a saved game does not hold: Territory and City Center counts of each colony / 0x4a7590, 0x57e854, 7 × 4 ... (names 0x453338, 0x4a7590)
- [.962519] system 16, What a saved game does not hold: Victory marks: reached the target last turn, has won, game won / 0x57e874, 0x57e882, ... (names 0x4530cc, F25.4)
- [.966200] system 16, What a saved game does not hold: City Center target / 0x57e870 / The Game Options setting; a target raised by ... (names F25.4)
- [.507378] system 16, Game header (block 2): 0x10 / 4 / 0x47fb4c / City Centers to win / Setup option (2, ... (names F25.4)
- [.508726] system 16, Game header (block 2): 0x5C / 14 / 0x57e874 / Reached target last turn / 7 words, one ... (names F25.4)
- [.513146] system 16, Territories (block 11): 0x1C / 4 / Flags / 0x1 the selected territory of the world view ... (names F25.2)
- [mghqw6rscwp.439834] system 13, U1 Screen flow: After the load, a load from the start menu and a Load Game during ... (names 0x4530cc, 0x453109)
- [mghqw6rscwp.3424] system 13, U1 Screen flow: - When the home territory is lost: the surrender prompt (0x442929, F25.1). (names 0x442929, F25.1)
- [mghqw6rscwp.8330] system 13, U6.1 Setup dialogs: — / group box + text / Victory Condition / 175, 4, 90, 95 ... (names Victory Condition)
- [mghqw6rscwp.14393] system 13, U6.2 In-game dialogs: 10200 Oolan's Advice (advisor question, proc 0x43694d, F37.12: opened by New Game 0x435c8f, by ... (names 0x442929)
- [mghqw6rscwp.281427] system 13, U6.2 In-game dialogs: In the surrender prompt (0x442929) the question shows Yes on button 10 and No ... (names 0x442929)
- [mghqw6rscwp.52873] system 13, U7 Reports and logs: - Cancel skips the rest: it runs the shown message's handler only if it ... (names 0x436d06, F25.5)
- [mghqw6rscwp.53165] system 13, U7 Reports and logs: - Advice: on message 96 (the limited version's turn limit, F25.3) it opens a ... (names F25.3)
- [mghqw6rscwp.221223] system 13, U7 Reports and logs: Handlers and the Events window (session 84): OK calls the handler through its pointer ... (names 0x436d06)
- [mghqw6rscwp.143006] system 14, U10 Art by screen: Still screens (session 49). 0x43ca91(frames, palette table, ms, text; the text, when given, is ... (names 0x436d06)
- [mghqw6rscwp.100723] system 15, U11 Sound and video cues: Surrender prompt / Shown; Yes; No; the Surrender command / Conquering race's advisor 22 ... (names 0x442929, F25.1)
- [mghqw6rscwp.100968] system 15, U11 Sound and video cues: End of game / Messages 92–94, surrender accepted (then without a still, 0x442ae3) / ... (names 0x436d06)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| setup.json | tables.victory_cities | 0x4af08c | V1 .174451, Game Options .431347 |
| setup.json | tables.difficulty_rating_victory | 0x4af0a4 | Game Options .431347 |
| audio_video.json | tables.video_clips, also read here by 0x436d06 (listed under system 15) | 0x4a7724 | Assets: Videos .109126, .122535, code map .120248 |
| events.json | tables.event_messages, also read here by 0x436d06 (listed under system 13) | 0x47a8a0 | Appendix: Event messages .118267 (tables .118380, .118890); Assets: Event messages .107777 (table .108114) |
| strings.json | tables.clip_transcripts, also read here by 0x436d06 (listed under system 15) | 0x4a7724 | Appendix .120248, .122535 |
| strings.json | tables.constants, also read here by 0x436d06 (listed under system 13) |  |  |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 85 | 0x4a7590 | Territories per colony (runtime, victory check) | Documented | F25.2 |
| 177 | 0x4530cc | Main routine, call 27: new game, and a load from the start menu: reset victory tracking and count City Centers per player | Documented | Formulas 25, F25.2 |
| 180 | 0x453109 | Main routine, call 30: count owned territories and City Centers per player | Documented | F25.2 |
| 196 | 0x442929 | Main routine, call 46 "0.7": surrender prompt for the local player | Documented | F25.1 |
| 197 | 0x4428d6 | Main routine, call 47 "0.8": forget each player's home territory once the player no longer owns it | Documented | F25.1 |
| 217 | 0x453338 | Main routine, call 67 "22": City Center victory check and ties | Documented | Formulas 25, 34 |
| 328 | 0x47aef4 | Message 90: The %s colony has been totally destroyed. Their remaining forces are ... | Documented | F25.3 |
| 329 | 0x47af06 | Message 91: The %s colony has given up all claims to the planet. Their colonists ... | Documented | F25.3 |
| 330 | 0x47af18 | Message 92: We lost the battle and enemy forces are burning down our colony! WE M... | Documented | F25.3 |
| 331 | 0x47af2a | Message 93: The %s colony owns %d City Centers and has held them for one turn. Ou... | Documented | F25.3 |
| 332 | 0x47af3c | Message 94: GALLIUS IV IS OURS FOREVER! | Documented | F25.3 |
| 333 | 0x47af4e | Message 95: The %s colonies have all built the agreed upon number of City Centers ... | Documented | F25.3 |
| 334 | 0x47af60 | Message 96: Thank you for playing this demo version of Deadlock. Your epic battle... | Documented | F25.3 |
| 392 | 0x4a5c30 | So you are going to fight on. You must have something planned. What could it be? | Documented | F25.1 |
| 1167 | 0x436d06 | Game end handler (messages 92-94) | Documented | Assets: Videos |
| 1420 | 0x4428d6 | Forget home territories that their player no longer owns (0.8) | Documented | F25.1 |
| 1421 | 0x442929 | Surrender prompt (0.7) | Documented | F25.1 |
| 1842 | 0x4530cc | Function | Documented | F25.2 |
| 1843 | 0x453109 | Count each colony's territories and finished City Centers | Documented | F25.2 |
| 1844 | 0x45318c | Colony elimination | Documented | Formulas 25, F25.3 (.438872) |
| 1845 | 0x4532b2 | Function | Documented | F25.3 |
| 1846 | 0x453338 | City Center victory check and ties | Documented | Formulas 25, 34 |
