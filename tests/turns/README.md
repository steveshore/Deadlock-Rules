# Whole-turn tests

Fifty turns played in the original game (DEADLOCK.exe v1.31, GOG) on 2026-12-18, each with the saved game before the turn is worked out, the random-number generator values, and the saved game after it. A rewrite loads the first, works out the turn, and compares its state with the last.

| Set | Turns | What happens |
|---|---|---|
| new_game_human | 1 to 4 | A new 25 x 25 Earth-like world with 3 players; the human plays the Humans. Turn 1: Nuclear Fusion chosen, Housing and a Farm placed, one colonist to the Housing and two to the Farm (one of the four stays at the City Center). Turn 2: one colonist moved from the Housing to the Farm, the Colonizer sent to Gretna Plains. Turns 3 and 4: no new orders. |
| late_game_tarth | 73 to 77 | A late game with 7 players; the human plays the Tarth. Turns 73 to 76: no new orders. Turn 77: three units sent to Weird Bird Glen (a battle). |
| late_game_tarth_attack | 78 | Continues START78 of the set above: four units attack the Maug settlement Swamp of Joys and lose; Maug assault forces attack Tarth Landing and are destroyed. |
| sea_and_elimination | 1 to 7 | A new world with 4 players; the human plays the Uva Mosk. A Colonizer sent to Minkle Woods arrives in turn 2, after two turns (a move over several turns). A Laser Squad boards a Sea Transport, spends the end of turn 3 at sea and lands on free land (Ya Ya Bog) in turn 4. Three Battle Troopers on a second Sea Transport, with a warship, go to sea in turn 5 and take Cyth Landing in turn 6. In turn 7 the last Cyth territory, Big Pass Ridgehills, is taken and the Cyth colony is eliminated. |
| demolition_partly_delivered | 1 | A Shipyard that had received 50 of its 75 iron is demolished in the orders: treasury 200 to 275, iron 0 to 25 (half of what was paid and delivered). `ORDERS1_before_demolishing.SAV` is the state just before. |
| computer_landing_free | 8 to 22 | Computer players land on free land. Made from START8 of sea_and_elimination by changing the save: player 1 (ChCh't) owns the human's ships, Colonizer and some ground units, and has task forces for a landing. Three units land on Cex Meadows in turn 20. In the orders of turn 12 the computer player changes from Spyder the Spoiler to Psycho Psusie. |
| computer_landing_held | 8 to 22 | The same, but the human owns the land: player 1 is William the Cool, and takes Cex Meadows in turn 21 in a battle after landing. |
| message_log_text_limit | 8 | The message log fills up by the length of its text. Made from START8 of sea_and_elimination by putting a human unit into every unowned territory and 40 more at home. |
| message_log_entry_limit | 8 | The message log reaches its limit of 50 entries. Made from the same save with 75 units that are given to the Maug, one short message each. |

## Files

- `index.tsv`: one row for each turn: its three saved games and the generator values before and after.
- `STARTn.SAV`: saved in the orders phase of turn n, before any order. `ORDERSn.SAV`: the same turn after the orders were given.
- `AUTOSAVE_turnn.SAV`: the game's own autosave of turn n, written after the orders and just before the turn is worked out (step 9 of the turn loop, rules spec F23.2). Use this one as the starting state. The game writes it over the older, longer file without shortening it, so the bytes after the end of the save-file layout are left from an older save and mean nothing.
- `ORDERSn.SAV` exists for turns 77 and 78 of the Tarth sets, for all turns of sea_and_elimination, and for demolition_partly_delivered.
- In sea_and_elimination the human's treasury was raised while the orders of turns 1 and 2 were given. Start from the autosave, which holds the result.
- The two computer_landing sets have a START file for turn 8 and turn 23 only: between them no orders were given, and the state after turn n is `AUTOSAVE_turn(n+1).SAV`, which holds the computer players' orders of turn n + 1.
- `orders_start.tsv` (computer_landing sets): the first generator's value just before the computer players' orders of each turn. The values of turns 21 to 23 of computer_landing_held were found by working out the orders from successive draws until every field matched; they stand in the log too. For turn 22 more than one value fits. Row 8 is the value before the draws of the load.
- The state after turn n is `START(n+1).SAV`. It was saved while the human gave orders in turn n + 1, so it also holds what had happened in that turn by then:
  - the start-of-turn steps (0.1 to 0.8);
  - **the computer players' orders of turn n + 1** (0x4362ca runs them before it waits for the human): new buildings, workers, research, queues, unit moves, task forces, minister slots, treasuries, and the building-number counters. Without the computer players' code these fields of the computer colonies cannot match;
  - the marks of route searches in the territory flags (bits 0x1000 << player), and in turns 78 and 79 the marks of the Combat Report map (bits 0x2 and 0x4);
  - the income of each territory (+0x2A trade, +0x2C culture, +0x2E research) and of the player (+0x3C) as the stats bar's forecast wrote it when it was last drawn (0x43f4b5, 0x42a312 with argument 2 = 0), not as the turn was worked out.
- `generator_log.tsv`: the whole log that `seeds.tsv` was taken from: every generator value seen during the recording, with the second it was seen, the turn number and the autosaves. It also covers the computer players' orders after each turn end, which draw from the first generator. Those orders begin only when the player has closed the Current Events box, and from turn 20 the copy check 0x42fe65 draws once about 0.1 seconds before them, so their start value is not the turn's last value: look for the next quick run of values in the log. After a load there is no copy-check draw. Some values in between are missing. The log starts before the set's first turn, so it begins with values of the game that was running before.
- `seeds.tsv`: every generator value seen from 300 ms before to 20 ms after the autosave was copied, and the last one before that. Values were read from the running game about every 30 microseconds; the second generator's two halves are read one after the other, so a row in the middle of the calculation can hold halves of two different values, and some values in between are missing. The rows before and after the calculation are whole.

## What a saved game does not hold

The complete list, with what a load and a new game do to each item, is in the rules spec, Appendix "What a saved game does not hold" (.958866); the same list as data is `not_saved` in `data\save_layout.json`. What matters for these sets:

- Running events (0x5749a0): turn 73 starts an ion storm that turn 74 ends, so work out turn 74 with the event records left by turn 73; from its autosave alone the storm flag and 101 seen levels come out wrong.
- The deal log 0x574c5c: after a load it is empty, the first 16-bit word of each entry 0xffff, not 0. In the running game it is not empty at three turns of computer_landing_held: computer player 1 made black market deals in its orders before turns 11 and 13 (one each) and turn 15 (two), and each deal takes draws of the second generator at the start of the turn (0x448560, rules spec .59302). Worked out from the START files alone, these three turns come out wrong. With one, one and two entries of player 1 put in the log the second generator matches (checked on 2026-12-22 with entries in the player's first territory; the kinds and prices of the real deals were not worked out). Carry the log over from the computer players' orders of the turn before.
- The message viewing options at 0x47fafc: use the initial values from data_section.json.
- The shipment log (0x5720ec): new_game_human was started in a program that had just played another game, and START1.SAV shows it: its message log holds two shipments of that game ("20 tons of food has been shipped from Broiling Sea to Human Landing", "79 KW of energy"), although nothing was shipped in the new game.

For the computer players' orders also:

- The opening scripts: the set late_game_tarth begins just after a load in turn 73, so its scripts are in their first step in START73 and go on with the second in the orders of turn 74. The choice made by that load's draws was not recorded; the new buildings in START73 fit script 5 for player 2 and script 10 for player 3 (positions 0x475f18 and 0x4764e8, plus 48 bytes for the second turn).
- The power-share counters 0x4b5368 and the short-of-food marks 0x4b58c8: the three sets come from one run of the program, in the order late_game_tarth, new_game_human, late_game_tarth_attack, so the values go on from one set to the next.
- The order of the unit and building records in memory: carry the memory on from turn to turn. Loading each autosave instead gives 1 wrong field in the orders of turn 75 and 15 in those of turn 76.
- The continent records (0x4b8f78): set +0x6 to the number of territories of each continent.
- The next visit of the black market 0x478eb4: a load in turn 8 sets it to turn 28.
- +0x36 and +0x44 of every unit: an autosave holds them as the running game had them. Keep them to work out the turn it belongs to; clear them to copy a real load.

## Comparing

On 2026-12-18 a program written only from this documentation worked out all ten turns: the second generator's value, every unit's damage and experience, and every field of the human colonies matched, except the marks and later moves named above. The three battles came out right too. A second program then added the computer players' orders: in all turns every field of the computer colonies matched as well, and its draws from the first generator follow generator_log.tsv to the last value. What is left: the Combat Report marks in the flags of territories 2, 19 and 22 (turns 78 and 79).

The six sets added after that were checked with the same programs: the second generator's value matches in all 40 turns (turns 11, 13 and 15 of computer_landing_held only with the deal log carried over, see above), and in both computer_landing sets every field matches in every turn, computer players' orders included. For sea_and_elimination, demolition_partly_delivered and the message_log sets only the turn itself was worked out, without the computer players' orders that follow it; the human colony's fields match but for route marks in territory flags and the Previous link of two buildings.

The orders of 38 computer player turns (turns 2 to 5 and 74 to 78) were also run with the original program's own code in an emulator, from the same memory: afterwards every byte of the program's data was the same. Both programs are in the final folder under worked_examples.

- The second generator (runtime library, 0x4b3e44 low half and 0x4b3e48 high half, rules spec F30) decides the results of the turn. It stands still between turns: each turn's value after equals the next turn's value before, in all the rows where the two can be compared. The set late_game_tarth_attack starts with a load, so its first value does not continue the set before it.
- The first generator (0x4dd924) is also moved by sounds, music and advisor clips while the player gives orders, so its value before the turn is the last one seen before the calculation began.
- The saved game holds no time of saving: the program reads the date and time only once, at start-up, to seed the second generator (0x443050-0x44305e); the first generator starts from the milliseconds since Windows started (0x442f16). The last 32 bytes of the id block at the start of the file are never set and keep whatever the stack held when the save was written (0x4373dc), so they can differ between two saves of the same game.
