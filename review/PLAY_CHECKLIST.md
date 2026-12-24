# Play checklist

Everything the review left for a run of the original game (DEADLOCK.exe v1.31, GOG): items the code cannot settle without play, the screenshots the screen tests need, and the screen recordings Steve asked for (2026-12-17). Made in session 180 from rewrite\review\open_items.tsv (Result "needs a run" and "needs a capture") and REVIEW_QUEUE.md (the session 171 and session 178 "needs a run" lines, which stay open until the runs are done). Screenshot rules: NEXT_SESSION.md, "Screenshot rules" (game window only, never GOG Galaxy; the game switches the display to 1024 x 768).

Session 184 (Steve, 2026-12-17: settle without the game whatever can be settled): every item was tried by code trace, reasoning and emulator runs, the game folder's own libraries (WAIL32.DLL, SMACKW32.DLL) and Microsoft's documentation; settled and dropped from this list: O005, O006, O013, O032, O033, O037, O041, O052, O080, O081, O100, O101, O110. Session 186 (Steve, 2026-12-18: the Windows copy of BWCC32.DLL may be read): it hands every dialog to USER32 unchanged and draws only the BorShade lines; settled and dropped: O024, O103, O111, O112 (O059, not on this list, settled too); O023, O061, O087 and the screenshots stay, with what BWCC32.DLL settles in their open_items.tsv Answers. Each row's answer so far is in open_items.tsv.

Play runs of 2026-12-18 (tutorial, then a new game): settled and dropped from this list: O018, O019, O026, O027, O069, O070, O071, O072, O073, O074, O075, O076, O077, O078, O079, O082, O083, O084, O086. Captures, saves and notes: Deadlock Work\play\run1_2026-12-18 and Deadlock Work\play\run2_2026-12-18. Play run 3 of 2026-12-18 settled and dropped: Q171, S180, O021, O051, O109, O114 (notes: Deadlock Work\play\run3_2026-12-18). Partly settled: O061 (only the Downloading Save Game bar is left, which needs a network game), O087 (13100 captured: its three BorShade lines do not show). Not tested: O023, O057, O060, O085, O113 and the recordings of section 3; they need a network game, a debugger, a very long game or a recorder.

Play run 4 of 2026-12-18 settled and dropped: O060, O087 (notes: Deadlock Work\play\run4_2026-12-18). Partly settled: O057 (what the overflow does), O085 (five network dialogs and 8800 captured).

Play run 5 of 2026-12-18: the recordings of section 3 made; 106 exact captures added (screens\exact); ten whole turns saved before and after with their generator values (rewrite\tests\turns). Notes: Deadlock Work\play\run5_2026-12-18.

Check of 2026-12-22: O113 settled in the code and dropped from this list. Two and three machines run from the code: the other machines disband the unit, its owner's machine keeps it, and the games then go out of step (spec .406075; open_items.tsv).

**Nothing is left on this list since 2026-12-23.** O023 and O061 were settled with copies of the two dialogs in test programs; O038, O057 and O085 are closed, because the remake does not depend on the answer (open_items.tsv says why for each). The rows below stay for anyone who wants to try them.

Setting up a network game (tried in run 4, on one computer): two computers on the same local network, each with this game; on each, with the start menu open, run press11.py 11 (Deadlock Work\play\run4_2026-12-18), which sends the start menu the command of its hidden button 11 and changes no file. Multi-Player Setup opens; its choices are covered by its group boxes but work when clicked. One computer takes Start New Game and Network (LAN) and waits in Waiting for More Players; the other takes Join Game. Both need NetBIOS over TCP/IP on that network, and a VPN is better off. The game refuses to start twice on one desktop (0x442dd1). Not tried: a second computer joining. Do not press Cancel in Join a Network Game: in the one try the game then stayed busy and had to be stopped.

## 1. Runs (none open; what each row asked)

Each row: what to set up and watch; the addresses the code path runs through; the spec or UI text written from the code. A run that shows the behavior closes the item in open_items.tsv (Result "settled in play", with the save or capture that shows it).

| Item | What to check in play | Addresses | Notes |
|---|---|---|---|
| O023 | Network game: let another player surrender or leave, so that the Opponent Surrenders box (only button OK) opens. Press Enter and see whether the box closes or stays. | 0x441d98 0x47fcc0 0x4412dd | Sessions 184 (W1) and 186 (B1): open_items.tsv Answer. BWCC32.DLL hands the box to USER32 unchanged, so Enter and the focus are Windows' alone and undocumented here; also note whether any button shows a focus rectangle. |
| O061 | Network game: load a saved game as the host and note the font of the text in the Downloading Save Game bar, on either computer (the list rows and the other bars are settled). | 0x43a85e 0x43a8d5 0x43abe2 0x456beb 0x45e9a3 0x410121 | UI .259681. Session 186 (B2): BWCC32.DLL leaves the game's buttons Windows buttons (the four BeginPaint bars are in the system font); still open: the draw-item device contexts of the list rows and the Downloading Save Game bar. |
| O038 | Whether the flood queue of 0x42de4b can pass 511 entries (no in-queue mark). | 0x42de4b | Session 185: not settled by any route, marked unknowable (open_items.tsv Answer; spec F20.2 .871561): at most 1,181 waiting proven, 386 the most found for fields of the battle's structure. A run can show an overflow only if one happens (watch the highest tail 0x4d1c74 - head 0x4d1c70 during battles), never that none can. |
| O057 | a long game where one computer colony owns 13 or more territories (12 with its Farm want) with no Labor-minister culture building and negative morale from patrols, starvation or overpopulation; with a debugger watch the count 0x4b58c4 after the Labor score step 0x41956e: 13 entries make it 22 (entry 21 at 0x4b58fa) and overwrite the research wishes 0x4b58f0. | 0x4b587c 0x4b58c4 0x418c8b 0x418caa | What the overflow does was seen in run 4 from a changed save (spec .308995); left is only whether an unchanged game gets there. |

## 2. Screenshots (none open; 15 of 16 targets captured, L15/L19)

| Item | Target | Notes |
|---|---|---|
| O085 | Screenshot of the Re-synching Machines, Downloading Save Game and other waiting boxes of a network game (low priority; 8800, 8975, 8980, 9100, 9200 and two of the 10400 boxes were captured in run 4). | Screenshot rules in NEXT_SESSION.md; 13700 and 14200 cannot be opened in play (session 88). |

## 3. Screen recordings (Steve, 2026-12-17; open item O088, L20): done in play run 5

Made on 2026-12-18 in Deadlock Work\play\run5_2026-12-18\rec, twelve recordings, with sound except world_scroll_zoom and the battle of battle_settlement (the game's sound was off), about 48 looks a second, every changed rectangle kept exactly; frames.py in the same folder rebuilds any frame. They are in the final package, folder recordings, whose README.md lists what each shows and when. Covered: three battles, the settlement view with a building under construction, the world map (scrolling, zooming, unit orders, two turn ends with a battle), the intro, an advisor clip, the start of the tutorial, the new-game screens. Not recorded separately: the research and production bars, and the Skirineen dialogs (single captures only).

The list they were made from:

The exe gives no reference for animation, video or sound timing. Record the original during the play runs above, as the timing reference for the remake (Remake decisions doc, row "Timing reference"):

- a battle from the first tick to the end, with sound (battle tick timing, unit and shot animation, explosions and smoke);
- the settlement view while colonists and road movers walk, and a building under construction;
- the world map view: scrolling, zooming, unit movement and the end-of-turn sequence;
- the intro and at least one advisor clip with its idle animation, and the music changes between screens;
- dialogs with animated parts (Combat Report replay, the Skirineen dialogs, the research and production bars).

## 4. Play session for untested code (done in play run 6, 2026-12-18; notes in Deadlock Work\play\run6_2026-12-18\NOTES.md)

Parts of the game that neither a test vector nor a recorded turn has reached. Each is recorded like play run 5: back up the game's files, start the generator log (Deadlock Work\play\run5_2026-12-18\turnwatch.py), save before the orders, save after them, end the turn, save at the start of the next turn, put the game's files back. The pairs become turn tests in rewrite\tests\turns.

Result: A to F are recorded and are turn tests now: A, B and E in sea_and_elimination; C in demolition_partly_delivered; D in message_log_text_limit and message_log_entry_limit; F in computer_landing_free and computer_landing_held. Only 0x41d65e was not reached: a computer player's normal moves cannot reach it, because of the rule in F12.2 of the rules spec.

| Item | What to play | Addresses |
|---|---|---|
| A | Sea transport: put ground units on a Sea Transport, carry them over more than one turn, and land them, once on free land and once on an enemy's. | 0x42243d 0x41d65e 0x41c110 |
| B | A move over several turns: send a unit to a territory it cannot reach in one turn, and end turns until it arrives. | 0x412293 0x422c72 0x41e1c4 |
| C | The refund for a demolished building: demolish one finished building and one still under construction; note the stocks before and after. | 0x428caa |
| D | A full message log: many events in one turn, from a late game with fast losses, or from a changed save if play does not get there. | 0x436e83 |
| E | The elimination of a colony: take or destroy a colony's last territory. | 0x45318c |
| F | Sea landings of the computer players: end turns on a map with much ocean until one lands troops. This can take long; a changed save may be needed. | 0x41d08a 0x41d13c 0x41d65e 0x41d6f8 0x41d7f2 0x41d850 0x41d8c3 0x41d926 0x41d976 0x41d9a1 0x41da1e |

The load at the start of each game is logged too (the generator log runs before the load), because every load draws the computer players' opening scripts again.
