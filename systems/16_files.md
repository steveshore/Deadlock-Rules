# 16 Files (save/load, settings, original file formats)

<!-- made by rewrite/tools/docs.py from spec rev 2867, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/16_files/README.md](../pseudocode/16_files/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Saved games (Appendix Save file layout .498015, the master copy of the layout): the save 0x43846e writes twelve blocks in a fixed order (id block, game header, world seeds, player records, race table, technologies, message log, world cells, buildings, units, territories, computer players); the load 0x438579 reads them back in the same order. The file is opened with CreateFileA and never shortened, so a longer old file keeps its tail. The name comes from the Windows file dialog 0x43834f (COMDLG32, *.SAV); the autosave before each turn's resolve writes AUTOSAVE.SAV with no retry, also when the game is left during the orders (New Game, Exit, a failed load), since the quit test comes after it (0x4432f5).

Loading: the Load Game command 0x4387fc hands a network game to the network load (system 2, T8) and otherwise picks a file and calls 0x438579. The load sets every computer colony up again (F33.16) and, outside a network game, turns the other human slots into random personalities (0x43817a); it then refreshes the territories (0x441fd2, F23.4). What follows depends on where the load was chosen. From the start menu the main routine then runs its start-up path, which clears the message log just read (0x4371aa at 0x44316f), and the turn loop starts from the top, so the saved turn's start-of-turn steps run again, random events included (0x4431aa). A Load Game during play only starts the orders step again (0x47a718, 0x4363e6), with the message log and turn-done marks as loaded (Original UI Spec, Loading a saved game). A running opening script is not saved (.89100). The field maps of each block (header, player records, territories, buildings, units, computer players, small blocks, territory squares) are tables here; their rules are in the systems that use the fields.

Settings: DEADLOCK.PRF (.571044) keeps the options between games: filled from the options by 0x43ccf8, written by 0x43d049 after the game (main-routine call 68), read by 0x43cfc9 and applied by 0x43ce4f at start-up (0x43cb85) and again when the start menu's Load Game loads no game (0x43ddcd); its version word is 0x47fb44, as in the save's id block. The setup rules that use it (F29.2) are in system 1.

Original file formats (.121832): SPRITELG.DAT (raw pixels; frames placed only by the exe's sprite group table, system 14), the run-time palette (0x4afbf0), Smacker videos and their transcripts (string resources), no cursors of its own. The save layout is the data file save_layout.json. Read in this order: Save file layout with its block maps, then DEADLOCK.PRF, then Original file formats. Network saves are in system 2, the Save Game prompts and dialogs in system 13.

## Code behavior (spec Formulas)

### [.77319] 29. Setup options from the code (part)

[.571044] - Layout of DEADLOCK.PRF (Exe; filled by 0x43ccf8, applied by 0x43ce4f; written with CREATE_ALWAYS by 0x43d049): +0x00 'DEAD'; +0x04 word version 0x131 (0x47fb44); one byte each: +0x06 Use Large Cinematics 0x47fae0, +0x07 Use Enlarged Talking Heads 0x47fadc (written, never read back), +0x08 Force Small Sprites 0x47fac8, +0x09 Video Playback 0x47facc, +0x0A Background Music 0x47fad0, +0x0B Sound Effects 0x47fad4, +0x0C Settlement Detail 0x47fad8, +0x0D 0x47fae4, +0x0E Video Subtitles 0x47fae8, +0x0F Balloon Help 0x47faec, +0x10 View Stats Bar 0x47faf0 (bit 0 only), +0x11 world view 0x47faf4; +0x12 16 bytes, the message switches 0x47fafc (low byte of each dword); +0x22 word music volume 0x47fb3c; +0x24 word sound volume 0x47fb40; +0x26 the player name 0x4a1660 (copied both ways with strcpy, no length limit; 0x38 bytes to +0x5E); +0x5E tutorial done 0x47fac4; +0x5F map width, +0x60 map height, +0x61 five terrain percentages, +0x74 word territory size (the world settings 0x47fb6a–0x47fb72; the size is written as a word, sign-extended (0x43cd53: a size of 0x80 or more gives 0xFF in the high byte), and read back as its low byte); +0x66 players 0x47fb48, +0x67 City Centers to win 0x47fb4c, +0x68 Random Events 0x47fb50, +0x69 Fast Production 0x47fb54, +0x6A computer skill 0x47fb58, +0x6B Auto End on 0x47fb78, +0x6C word Auto End seconds 0x47fb7c, +0x6E Last Player on 0x47fb80, +0x70 word Last Player seconds 0x47fb84, +0x72 racial abilities 0x47fb88 (bytes, read back sign-extended). +0x6F, +0x73 and +0x76–0x85 are never written: like the bytes after the name's 0, they hold what the last file read into the static buffer had there, else 0. The world seeds and planet color are not kept. Rewrite data file save_layout.json, settings_file.

## Program and files (spec Appendix)

### [.121832] Original file formats

[.121855] - SPRITELG.DAT: raw 8-bit pixels with no header. Where each frame lives (offset, width, height) comes only from the 16-byte frame records in the exe. The sprite group table (0x479470, 293 groups) leads to 5,171 of them; 129 more are in 21 frame lists outside that table, which the code addresses directly (for example 0x481a5c, the Satellite Map’s race markers). Palette index 0 is transparent when a frame is drawn in the transparent mode, as all moving sprites are (0x43a60f mode 0, 0x454a95); in the opaque mode it is copied like any other color (mode 1, 0x454b7f).

[.122059] - Palette: built at run time as 256 colors in the table at 0x4afbf0 (rewrite data palette.csv; UI U10.1). Entries 16–79 come from the planet color table at 0x4afff0 + planet color × 256 bytes (5 tables, mostly terrain), entries 10–15 from 0x4b04f0 and 144–255 from 0x4b0508; all three are copied when a world is ready, or when a saved game is loaded whose world settings differ from those in memory (0x43965c, 0x438712-0x43871c). In play entries 80–143 keep the colors of the world-building table 0x4af4f0 (copied to 16–143 when the Approaching Gallius IV box opens) until a movie writes its own; an advisor still picture puts the same 64 colors back (0x4afaf0). Before a game the menus and setup screens use the table 0x4af718, entries 10–245. Entries 0–9 and 246–255 are reserved for Windows system colors.

[.122380] - Videos: Smacker (.SMK) files with sound; advisor clips 148×148 at about 15 frames per second. 1,413 files in CH, CY, HU, MA, RE, TA, UV, SK, NA and MISC. The clip table (0x4a7724) has 1,464 entries naming 1,404 files (56 named twice, 2 three times); a VICT or DEFEAT entry names a pair, H or L added by the video size. 16 entries name a file that is not in the game folder: CTRIBA, YTRIBA, HTRIBA, MTRIBA, RTRIBA, TTRIBA and UTRIBA (situation 21), HANNOA, HANNOB and TANNOA (situation 19), SSSSSA, SSSSSB and SSSSSC (Skirineen 11), NHEADA and NTAILA (Oolan 4 and 5), all never played, and CBRAGU (clip 146, in no range). HVICTA, MVICTA, TVICTA, UVICTA and NSESPC are in the game folder, but nothing names them; INTRO1, INTRO2, START and the seven race movies RACE_CH to RACE_UV are in no clip entry either: the code that plays them or its tables (0x4af1b4, 0x4af2b0) name them (rewrite data strings.json and audio_video.json). 29 clips are in no situation range and no help or tutorial record, so only Show Video (cheat TOUCHE) plays them: 146 CBRAGU, 588 MDAMAA, 802 RINSTT, 822 RTHRTT, 843 RBRAGU, 862 RCMPTS, 863 RCMPTT, 864 RCMPTU, 865 RCMPTV, 1154 UINSTU, 1300 NONED, 1301 NONEE, 1305 NONEI, 1321 NTWOI, 1329 NTHRED, 1335 NFOURC, 1336 NFOURD, 1337 NFOURE, 1338 NFOURF, 1342 NTIEA, 1346 NTIEE, 1366 NCATAH, 1367 NCATAI, 1394 NSTECF, 1396 NSTECH, 1421 NSCOMD, 1422 NSCOME, 1438 NSGLOA, 1444 NSSHAC. Show Video can choose each of the 16 entries without a file; for those its pop-up does not open (0x454402 returns 0).

[.122535] - Video transcripts: each clip has a string-table resource in the exe (string numbers 1001–2433) holding what is said; the clip table (word +6) links clip to string number; 64 clips hold 0 (no transcript), and Show Video lists those as "Video #n". No clip names 1079, 1252, 1421, 1593, 1764, 1933 or 2102 (each "YOU SHOULD NEVER SEE THIS MESSAGE.") or 14 of the Skirineen commando bidding lines (2227, 2230, 2232, 2233, 2235, 2236, 2238–2241, 2243, 2245, 2246 and 2248; clips 1263–1267 use the other five), so those never show. The other string resources are the help texts 1–687 (F37.3), the defeat speech 2434 (loaded by number at 0x436da4), the tutorial texts 5001–5045 (F37.12) and the computer diplomatic notices 6001–6192 (F33.15). All are loaded with LoadStringA (18 calls); none is longer than the buffer its call passes, so none is cut (rewrite data strings.json).

[.122697] - Cursors: none in the exe; only the standard Windows arrow and busy cursors (every LoadCursorA call asks for 0x7f00 or 0x7f02, for example 0x44091c and 0x44b400).

### [.498015] Save file layout

[.498032] The save file is written by 0x43846e and read by 0x438579 (its call of the header reader is at 0x438640), in the order below (Exe). Its name comes from the file dialog 0x43834f (the Windows file dialog of COMDLG32.DLL, not a dialog template of the exe: GetSaveFileNameA to save, GetOpenFileNameA to load, owned by the main window; filter pairs 'Deadlock Saved Games (*.SAV)' *.SAV and 'All Files (*.*)' *.*, default extension SAV, flags 0xa = overwrite prompt and no change of folder, name buffer 0x4d2ae0 of 0x118 bytes; the title buffer 0x4d2bf8, also 0x118 bytes, gets '*.sav' before the dialog opens and the bare name from Windows, and nothing reads it. No name is offered: the code at 0x43835f that would build '%s%03d' from the local colony's short race name 0x4a17c5, such as ChCht or UvMsk, and the turn number 0x4ed500 is never run, because test ebx,ebx; je; test ebx,ebx; jne at 0x43835b jumps past it for every value, and the name buffer is emptied before the dialog opens) and it is opened with CreateFileA. The save 0x43846e(name, retry) is called from seven places: the Save Game command 130 (0x444e34) and the Save Game prompt 10500 answered Yes before a new game (0x435d24), before Load Game (0x444e19), when the window is closed (0x444403) and in the Re-synching box (0x4422ae), all with no name (so the file dialog opens) and retry 1; the autosave before each turn's resolve (0x4432eb in the main routine: name AUTOSAVE.SAV 0x47ff3b, retry 0), which is written also when the game is left during the orders, because the main routine tests the quit flag only after it (0x4432f5): after New Game (0x435d2d), Exit to Windows or closing the window (0x44442d), or a load that failed partway (0x4386ae), when it holds what the failed load left in memory; and a retry of its own that never runs (0x43855d, below). Any failure (the file cannot be opened, or a block writer returns 0) closes the file; with retry 0 the save just returns 0, otherwise the box Save Game Error, 'Unable to save current game. Would you like to try again?' with Yes and No (0x45a5fc, 0x481adc), opens. Yes is meant to save again (the call at 0x43855a-0x43855d hands on the name the save was called with, which is none for every caller with retry 1, so the file dialog would open again, 0x438478-0x43847e), but the code compares the answer with 6 (0x438555), while the box returns 1 for Yes and 2 for No (0x45a2cc-0x45a2db): so Yes does the same as No, nothing is saved and the save returns 0. The file is opened with OPEN_ALWAYS (CreateFileA disposition 4, 0x4384ab), which keeps an existing file's contents, and nothing shortens it (the exe imports no SetEndOfFile, and its SetFilePointer and DeleteFileA calls are elsewhere), so a save written over a longer file keeps that file's bytes after its own end; the loader never reads them (three of the five saves read by the layout in session 106 end with such bytes: 6,682 to 67,841 of them). The load 0x438579(name, flag) is called by Load Game (0x438833, flag 1) and by the network rejoin load of NetGame.Sav (0x410578, flag 0). The loader mirrors the writer block by block; the twelve readers are 0x43746c, 0x4375a8, 0x4376a8, 0x4376ed, 0x437742, 0x4377ca, 0x4378f0, 0x4379f5, 0x437b3c, 0x437d05, 0x437ea3 and 0x43817a (what the load does before and after them: Original UI Spec, Loading a saved game). This section is the master copy of the layout (decided 2026-12-04); the field map of each block follows the table, under its own heading (added one block at a time; blocks without a map yet are still to be read).

[.653540] No block writer or reader compares the byte count that WriteFile or ReadFile hands back with the size it asked for; only the call's own result is tested (writers such as 0x43745f, 0x43759c, 0x4379c3 and 0x437e79; readers 0x4375be, 0x4376bc, 0x43770a, 0x437759, 0x4377e3, 0x43791d, 0x437a26, 0x437b69, 0x437d33, 0x437ede and 0x43819a). So a short write counts as written, and a file that ends early still loads with no error box, because at the end of a file ReadFile succeeds with fewer bytes or none. One kind of cut stops the program: when the file ends in the territories between the top-right square of a 2 × 2 building and that building’s anchor square, the anchor’s building pointer stays 0, and the refresh of the same load reads the building through it without a test (0x442032-0x44203e). A block read straight into memory (the world seeds 0x47fb60, the player records, the race table, the world cells and the three pieces of block 12) keeps what that memory held in the bytes not read; the building, unit and territory arrays were cleared before their reads and stay cleared. A block read into a stack buffer copies what the buffer held: the game header (0x4375a8 copies every field from it), the technologies (0x4377ca: the previous technology's 0x12 bytes, stack leftovers for the first), the message log (0x4378f0: the previous entry's head and text are added again) and the building and unit counts (0x437b3c, 0x437d05: the count has no value before the read, so a stack leftover sizes the record read and the pointer pass after it) (Exe).

<!-- table .498579 rows .498580 .498618 .498775 .498833 .498919 .499012 .499088 .499193 .499261 .499328 .499491 .499578 .499644 -->
| # | Block | Writer | Contents and size |
| --- | --- | --- | --- |
| 1 | Id block | 0x4373dc | Text 0x47d414 ('Deadlock (c)1996 Accolade...', with two spaces after ‘Deadlock’), version 0x47fb44, the saved flag 0x4d2adc, −1 and 0x14 zero bytes (the copy of 0x47d450 'If you read this...' never runs); 0x7A bytes (map below) |
| 2 | Game header | 0x4374c9 | 0x6A bytes: options, counters and flags (map below; tracker row 1180) |
| 3 | World seeds | 0x43768a | 0x14 bytes from 0x47fb60 (world seeds 0x47fb60, 0x47fb64) |
| 4 | Player records | 0x4376c6 | Player count (0x47fb48) × 0x1092 bytes from 0x4ed50c: the 7 player records of 0x25E bytes, then (count − 1) × 0x1092 bytes of the memory after them (map below) |
| 5 | Race table | 0x437721 | 0x2F4 bytes from the working race table 0x4b8600 |
| 6 | Technologies | 0x437763 | Masks and research progress: 0x12-byte writes, 7 players, 0x24 technologies |
| 7 | Message log | 0x437831 | The message log 0x571db8 (count in the header +0x3C, at most 50): each entry a 0xC-byte head and its text (lstrlen, at most 0x3FF bytes) |
| 8 | World cells | 0x437992 | 10 bytes per cell, rows of 0x190 bytes |
| 9 | Buildings | 0x437a58 | The building records in use (of 1,000 records of 0x114 bytes; in use while type byte +4 is not 0), one 4-byte count first, then the records (map below) |
| 10 | Units | 0x437be7 | One 4-byte count, then the unit records in use (of 560 records of 0x5C bytes; byte +6) (map below) |
| 11 | Territories | 0x437dbe | Territories 1 to the territory count, 0x5D8 bytes each (map below; tracker row 1198) |
| 12 | Computer players | 0x4380d8 | 0x1CE0 bytes of task forces from 0x4b6904 (0x420 per player, 8 × 0x84 within it), 0x1C bytes of enemy masks from 0x4b5330 and 0xC4 bytes of attack odds from 0x4b526c (map below) |

#### [.958866] What a saved game does not hold

[.499788] The twelve blocks above are all that a saved game holds (Exe). The tables below list everything else that lasts from one step or turn to a later one and can change the rules, the computer players’ choices or what the player is shown, with what a load and a new game do to it. A load during play is Load Game from the File menu (command 120): it goes on in the orders step and the computer players give their orders again. A load from the start menu and a new game also run the start-up path of the main routine (0x4430fe-0x443174) and then a whole turn from its start (Original UI Spec, Loading a saved game). “As it was” means the value left by the game played before in the same run of the program; when the program has just been started it is 0 unless the row says otherwise. Memory that is not listed is worked out again before it is read, except the old entries of the route list 0x4b6820 (left as they were by every load and new game), which the warhead launch site can read past the end of a route of one entry (.341202).

[.959009] Left as it was by a load during play. The third column gives a load from the start menu and a new game, which are alike unless the cell says otherwise.

<!-- table .959161 rows .959162 .959217 .959873 .960712 .961039 .961129 .961249 .961467 .961652 .961856 .962084 .962280 .962519 .962704 .963194 .963414 .963804 .963982 .964157 .964310 -->
| What | Where | Start-menu load, new game | What follows |
| --- | --- | --- | --- |
| Running random events | 0x5749a0, records 0 to 24, 28 bytes each (records 25 to 49 are the Skirineen deal log 0x574c5c, which every load and new game sets, 0x448525) | As it was | The events of the game before go on in the territories of the same numbers (F15.1), and the events of the saved game are lost when the program was started again since. The territory’s plague flag (0x20) is saved, so it then stays set: only the event’s own handler clears it (0x447fa2). The plague kills no more there, but the plague sign stays, computer players take no colonists from the territory (0x416be9), and moving colonists out still starts a plague in the destination (0x43f72c). The ion storm flag (0x571da0 bit 0) also stays, until a later ion storm’s event ends it (F15.5). |
| Continent links: continents next to each continent (+0x8) and two steps away (+0xc) | 0x4b8f78 + 0x14E × continent | Load: as it was. New game: worked out when the world is made (0x41fbd8, its only writer) | Right only when the loaded game has the world that was made last in this run of the program; otherwise they are that other world’s links, or 0. With 0, computer players hardly act across the sea: no Sea Transport joins a Colonize Continent or Transport Units task force (0x41c2af), no such transport is arranged for units two steps away (0x41c352-0x41c41c), War asks for and queues no units for continents two steps away (0x41ac65, 0x41a430), no launch ocean is set (0x41d6f8), and levels 1 and 4 are never given to a player on a continent (0x420332, F33.15). The territories’ own neighbor masks (+0x5C0, +0x5D0, +0x5D4) are saved. |
| Number of territories of each continent (+0x6) | 0x4b8f7e + 0x14E × continent | Load: as it was. New game: counted while the landing site is picked (0x41f462 from 0x45cb49) | Read in play only by the personality changes (0x414f00, F33.16). With 0, no personality changes while the colony sees a territory of its home continent. |
| Power-share counters | 0x4b5368, 6 × 2 bytes per player | As it was | F33.6 |
| Short-of-food marks | 0x4b58c8, one per player | As it was | The first orders read the mark of the game before (F33.13). |
| Defense building counts by family | 0x4b5718, 15 × 4 bytes, one set for all colonies | As it was | The first computer colony’s Defense score reads the counts left by the last computer colony of the game before (F33.9). |
| War’s building site | 0x4b6804, one per player | As it was | A territory address. Read before it is set again only when War wishes for a Missile Base without a site (0x41b590-0x41b59e). |
| Patrol flags | 0x4b53c0, 1 byte per player | As it was | A flag set since the colony’s last orders in the game before can put units on Patrol in its first orders; those orders clear it (0x413ee2, F33.15). |
| Message reaction flags | 0x4b53c8, one per player | 0: cleared at the end of every orders step (0x4432f0) | A computer colony that had reacted to a message since the last clearing does not react again until the orders step ends. |
| Waiting messages of the computer players | 0x4bf91c, 42 entries of 28 bytes; 0x478ea8, 0x478eac | Emptied (0x44316a) | Messages of the game before that were still waiting are shown after the load. |
| Territory and City Center counts of each colony | 0x4a7590, 0x57e854, 7 × 4 bytes each | Counted (0x443120) | The computer players’ orders and the Statistics report use the counts of the game before until the next victory check (0x453338). |
| Victory marks: reached the target last turn, has won, game won | 0x57e874, 0x57e882, 0x57e850 | Cleared (0x4530cc) | F25.4. The first is written to the header (+0x5C) but not read back. |
| Turn countdown: running flag and start time | 0x47a748, 0x4d1e88 | Stopped (0x43640d); started again at the first sync when Auto End is on | A load starts it again when the loaded game has Auto End on (0x4387e0). Otherwise a countdown that was running goes on: with both timers of the loaded game off, the time left counts as 0, so the next check ends the turn of every colony in play (0x436140-0x436194); with only Last Player on, it runs on the Last Player length from the old start time. |
| Skirineen technology offers: turn of the last draw, list, number | 0x47823c, 0x4bf7dc, 0x4bf85c | As it was | At the same turn number the list of the game before is shown again with no draw (Skirineen technology offers). |
| Shipment log and its count | 0x5720ec, 100 entries of 20 bytes; 0x47ff74 | As it was | After a load during play the entries are never reported (the next L-1 clears them). After a load from the start menu or a new game, the first turn’s start posts message 48 for each of them (0x443207): the shipments of the game before, named with the territories that have those numbers in the new world. |
| Play counts of the diplomacy clips | 0x4a7724, first word of each 8-byte entry | As it was | The least-played rule of these clips counts over all games of one run of the program. |
| Player named by the last diplomatic notice of its kind | 0x478ea4, −1 when the program starts | As it was | A first notice about the same player is dropped (0x42b12a, F33.15). |
| Selected unit | 0x4d1e70, a record address | As it was | The unit that now stands in the same record counts as selected until the next choice on the map. |
| First random-number generator | 0x4dd924 | As it was | Seeded when the program starts (0x442f1c); no load and no new game seeds it again, so it goes on from where it is (F30). |

[.964436] Cleared or set again by every load (the reset 0x44195c that runs before the file is read, or the steps after it). A new game starts all of these afresh too.

<!-- table .964593 rows .964594 .964622 .965018 .965147 .965332 .965524 .965611 .965780 .965856 .966060 .966200 .966300 .966587 .966736 -->
| What | Where | After a load |
| --- | --- | --- |
| Second random-number generator | 0x4b3e44, 8 bytes | The reset draws once (the game seed, then replaced by the saved one). When the loaded world settings (block 3) differ from those in memory, it is seeded with world seed 2 and the world picture is drawn again (0x438753-0x43875f), without the sea turned to land at the new game (.50561); otherwise it goes on from where it is. So the same saved game can go on differently each time it is loaded (F30). |
| Next visit of the black market | 0x478eb4 | The turn plus the larger of 20 and (turn − 2 + random 0–4) (0x4386fd; Black market). |
| Skirineen deal log | 0x574c5c, 0x578 bytes | Emptied, the first word of each entry −1 (0x448525): deals made in the orders before the save can no longer become a scandal (Formulas 14). |
| Opening scripts: running, number, position | 0x4b56fc, 0x4b56e0, 0x4b56c4 | Every computer colony of race 0 to 6 starts an opening script again from its first step (0x4120a4; Opening script). |
| Research wishes and counters | 0x4b58f0, 0x4b5998 | Starting values (0x419a81, F33.1). |
| Research list, research-building cap, defense level | 0x4b5218, 0x470c30, 0x4b5234 | Set by each personality’s setup (F33.16); Techademus draws its research list again. |
| Extra worker mask | 0x4b534c | 0, then 0x20 for Techademus (F33.7, F33.16). |
| Ghosts flag of the enemy choice | 0x4b85e4 | 0, as for an attack, until the next enemy choice sets it (0x4140a9, 0x411ab0); a task force that chooses its enemy again before that starts from 0 (0x41e2a8). |
| Battle records of the last worked-out turn | 0x4d03c4, count 0x4bfdb8 | Cleared (0x42fb6c): no Combat Report of those battles after a load. |
| City Center target | 0x57e870 | The Game Options setting; a target raised by a tie is lost (F25.4). |
| Tutorial | 0x499c20 | Off: a game saved in the tutorial goes on as an ordinary game, with random events. When the world settings are the same, the menus that the tutorial grayed stay gray, because only the tutorial’s end (0x44d0f5) and the end of a Combat Report (0x4357a8) enable them. |
| Last 0xF6 bytes of each territory record | territory +0x5D8 to +0x6CD | 0 until the computer players’ counts and the route searches fill them again. |
| Empty records between buildings and units | 0x521e3e, 0x56545e | Closed: the records in use are packed to the front in their old order, so new records get other places than in the game that went on, and searches that take the first fitting record can choose differently. |

[.967007] Held by the file, but not what the game goes on with. Besides the rows below, the territory refresh that ends every load (0x441fd2 with 1, 0x4387ae; F23.4) works out again the refuel marks (+0x6d), the seen levels (+0x66), the unhappy colonist count (+0x36), the squares’ display copies (+0x19 to +0x1f), makes last turn’s colonist count (+0x38) equal to the present one (+0x30) and clears the crop plague sign (flag 0x40), so a sign that was showing when the game was saved is gone after the load; it also lays the world map’s roads again (0x448c8b) and runs the bar refresh of F23.1 (0x440456: automatic worker assignment, stocks cut to 10,000, production bars); and a load from the start menu moves the morale values one step on from the saved ones, as an economy step does (0x443127, .52594).

<!-- table .967061 rows .967062 .967083 .967447 .967561 .967770 .967909 .968026 -->
| What | After a load |
| --- | --- |
| Task force number of every unit (+0x36) | Set to 0 (0x437d9d). The task forces themselves are loaded with their members, but War’s next follow-up takes every unit that says it is in no task force out of every member place (0x41cc48, F33.15). So after a load the computer colonies’ task forces lose all the members they had, and fill up again from all free units. One value of a task force comes back wrong: the Sea Transport that an OwnSeas task force escorted last (task force +0x1C) is read back as the memory address in the file (0x43817a), while the units have moved to the front of their list, so it can stand for another unit or an empty record; that task force can then stay away from the transport for a turn and make no draw (0x41ecb4-0x41ecc5). |
| Destination of every unit (+0x44) | Set to 0 (0x437d98): moves over several turns have to be ordered again (M6). |
| Personality record and the six minister slots of each computer player (player +0x42, +0x5A) | Set up again by player type (0x4120a4, F33.16): ministers’ grants, power shares and building wishes start from 0. |
| Player type of the other human players | Outside a network game each becomes a computer player of a random personality (0x43817a, F37.1). |
| Working race table | Load from the start menu: built again from the racial abilities option (0x41f02c at 0x44310d). |
| Message log and turn-done marks | Load from the start menu: both cleared (0x44316f, 0x4424fa). |

[.968122] Interface settings and display state are not part of a saved game, and a load changes none of them: the interface settings kept in DEADLOCK.PRF (F29.2, F37.10; the message viewing switches 0x47fafc among them), Show All of the Select Building and Build Unit dialogs (0x4af288, 0x480890), the zoom step 0x478020 and the Statistics filters (0x4af04c, 0x4af050). The game settings that DEADLOCK.PRF keeps as well are different: the saved game holds them, and a load replaces them (0x4375e8-0x437676, 0x4376a8): the number of players, City Centers to win, Fast Production, Random Events, computer skill, Auto End and Last Player with their seconds, racial abilities, and the map size, terrain percentages and territory size (header .506906 and world seeds block .525990). They stay in force after the loaded game and are written to DEADLOCK.PRF with the rest. A load also replaces the computer flags (0x47fb5c), the two world seeds, the Terrain Color and the territory count, which DEADLOCK.PRF does not hold (.249059, .571044). The map goes back from stockpiles to units (0x47fa98) at the start of every orders step (0x44c899), so also after a load.

#### [.506906] Game header (block 2)

[.506928] The header is 0x6A bytes, all little-endian. The writer 0x4374c9 copies the fields into a buffer and writes it at once; the reader 0x4375a8 reads 0x6A bytes and copies each field back, except as noted (Exe).

<!-- table .507136 rows .507137 .507174 .507214 .507252 .507330 .507378 .507502 .507554 .507605 .507689 .507851 .507947 .508083 .508147 .508220 .508261 .508406 .508466 .508510 .508573 .508639 .508726 -->
| Offset | Size | Memory | Field | Notes |
| --- | --- | --- | --- | --- |
| 0x00 | 4 | 0x4ed500 | Turn number | F23.2 |
| 0x04 | 4 | 0x4ed504 | Game seed | F18.2 |
| 0x08 | 4 | 0x4ed508 | Unused | Nothing else reads or writes it: 0 in a new game |
| 0x0C | 4 | 0x47fb48 | Player count | Setup option |
| 0x10 | 4 | 0x47fb4c | City Centers to win | Setup option (2, 3, 5, 7 or 10); the running target 0x57e870 is not saved (F25.4) |
| 0x14 | 4 | 0x47fb54 | Fast Production | 0 or 1 (F7.1) |
| 0x18 | 4 | 0x47fb50 | Random Events | 0 or 1 (F10.1) |
| 0x1C | 4 | 0x47fb58 | Computer skill | 0 Hog Tied to 4 Supercharged, 5 Custom (F29.1) |
| 0x20 | 16 | 0x571da4 | Serial counters | 8 words, 0x2000 + 0x800 × i at a new game; player p uses word p + 1 for the unit and building numbers of its territories, and word 0 numbers the units made in an unowned territory (0x4226b5) (Formulas 23, F12.3) |
| 0x30 | 4 | 0x571da0 | World flags | Bit 0 = an ion storm is running (F15.5); no other bit is used |
| 0x34 | 4 | 0x4dd920 | Local player | Read back only by Load Game (flag 1); the network rejoin load (flag 0) keeps the computer's own slot |
| 0x38 | 4 | 0x571db4 | Continent count | Records at 0x4b8f78 (F33) |
| 0x3C | 4 | 0x5720d8 | Message log count | 0 to 50; the entries are block 7 |
| 0x40 | 4 | 0x47fb78 | Auto End on | 0 or 1 |
| 0x44 | 4 | 0x47fb74 | Send Message recipients | Last recipient mask; reset from the local player record +0x38 each time the Send Message box opens |
| 0x48 | 4 | 0x47fb7c | Auto End seconds | 3 to 960, default 30 |
| 0x4C | 4 | 0x47fb80 | Last Player on | 0 or 1 |
| 0x50 | 4 | 0x47fb84 | Last Player seconds | 3 to 960, default 60 |
| 0x54 | 4 | 0x47fb88 | Racial abilities | Setup option (Formulas 29) |
| 0x58 | 4 | 0x47fb5c | Computer flags | Bits from the skill or Custom Difficulty (F33.16) |
| 0x5C | 14 | 0x57e874 | Reached target last turn | 7 words, one per player slot; written but not read back (F25.4) |

#### [.508973] Player records (block 4)

[.508998] The block is player count × 0x1092 bytes from 0x4ed50c (writer 0x4376c6, reader 0x4376ed), but 0x1092 is the size of all 7 player records (7 × 0x25E), not of one. So the block always holds all 7 records, followed by (player count − 1) × 0x1092 bytes of whatever lies after them in memory: the world cells 0x4ee59e (0x3E80 bytes, 40 rows of 0x190), and with 5 or more players the start of the territory array 0x4f241e. The reader puts those bytes back too. Both are read again later (block 8 reads only the map's own width × height of cells; block 11 clears the whole territory array before reading), so the extra bytes change only cells outside the map (Exe). Fields of one record (slot p at 0x4ed50c + 0x25E × p):

<!-- table .509713 rows .509714 .509743 .509768 .509905 .509926 .509967 .510056 .510084 .510211 .510367 .510480 .510503 .510532 .510584 .510668 .510732 .568768 .510779 .510864 .510929 .511128 -->
| Offset | Size | Field | Notes |
| --- | --- | --- | --- |
| 0x00 | 1 | Slot number |  |
| 0x01 | 1 | Type | 0 empty, 1 human, 2 network human (set when a player joins, 0x44652a), 3 or more computer: personality = type − 3 (F33) |
| 0x02 | 1 | Race | 0–6 |
| 0x03 | 1 | Unused | Never read or written |
| 0x04 | 2 | Network id | From the network layer when the player joins (0x446518, 0x446562) |
| 0x06 | 2 | Home territory |  |
| 0x08 | 1 | Turn done | Set when the colony ends its orders, cleared for all 7 slots at both network sync points of each turn by 0x4424e5 (0x4424fa; called at 0x4431d3 before the orders and at 0x443346 after the autosave), so an autosave written after every colony ended its turn (0x4363c6-0x4363d4) holds it set for every colony in play; counted by 0x4361bc (T8) |
| 0x09 | 1 | Unpaid | Bit 0 = upkeep could not be paid; cleared at each upkeep step (0x43fa10, Formulas 32); battle units of an unpaid colony get +0x16 = 0xFF |
| 0x0A | 1 | Deal count | Added to the black-market deal severity, never written except by the new-game reset (Formulas 14) |
| 0x0B | 1 | Tax level |  |
| 0x0C | 4 | Treasury | Credits |
| 0x10 | 0x28 | Unused | Never read or written by name |
| 0x38 | 1 | Send Message recipients | Default recipient mask for the Send Message box |
| 0x39 | 1 | Send Message type | Default message type for that box |
| 0x3A | 1 | Current research | Technology number |
| 0x3B | 1 | Unused | Never read or written (session 104 scan) |
| 0x3C | 2 | Research points | This turn's total, written by the territory pass (F23.5) |
| 0x3E | 4 | Mercenaries bought | One bit per mercenary offer (Formulas 14) |
| 0x42 | 24 | Personality | Computer players: the 24-byte entry of 0x470ac8 + 24 × type copied at a new game (0x4120a4): name pointer, setup routine, per-turn routine, 0x415775, 0x415a7a, handler (F33) |
| 0x5A | 6 × 0x56 | Minister slots | Computer players; fields below |

[.511193] Minister slot i is at record +0x5A + 0x56 × i. Routine pointers are exe addresses, saved as they are; 0x4121f9 means none. A load reads the slots back with the player records. Unless it ends with the quit flag set, it then clears all six slots of every computer colony and sets them up again for its personality (0x4120a4 for player slots 0 to 6, called at 0x4387a1, and at 0x43827f for a human slot made a computer; the clearing at 0x412103). So no saved slot value is used after a load (Exe):

<!-- table .511322 rows .511323 .511352 .511375 .511431 .511471 .511512 .511556 .511777 .511859 .511945 .512003 .512022 .512064 .512154 -->
| Offset | Size | Field | Notes |
| --- | --- | --- | --- |
| 0x00 | 1 | Position | i |
| 0x01 | 1 | Weight | From the personality's minister list |
| 0x02 | 4 | Score routine | From 0x470b88 |
| 0x06 | 4 | Orders routine | From 0x470b88 |
| 0x0A | 4 | Follow-up routine | From 0x470b88 |
| 0x0E | 24 | Granted | 12 words: resources 0–10 (money, food, energy, wood, iron, steel, endurium, triidium, electronics, anti-matter, art), word 11 upkeep; +0x24 rises by a building's upkeep when one is ordered (0x4138b4) |
| 0x26 | 24 | Requested | 12 words, same order; word 11 (+0x3C) is the slot's upkeep |
| 0x3E | 2 | Power share | The minister’s share of the colony’s spare power, counted with its upkeep grant against its upkeep request (F33.6); lowered by a building's energy upkeep when one is ordered (0x4138a5) |
| 0x40 | 2 | Upkeep copy | +0x3C as set by the score routine |
| 0x42 | 2 | Labor |  |
| 0x44 | 2 | Wanted building | Building type |
| 0x46 | 2 | First tried | Turn a build that found only a poor site was first tried; after 3 turns it is cleared and the building goes on the poor site (0x4137b9-0x4137c4, 0x41372f) |
| 0x48 | 14 | Unused | Never read or written |

#### [.512347] Territories (block 11)

[.512370] The writer 0x437dbe saves territories 1 to the territory count (0x47fb68); territory 0 is not saved. Each is 0x6CE − [0x47d44c] = 0x6CE − 0xF6 = 0x5D8 bytes, so the last 0xF6 bytes of every record are not saved. Pointers are written as numbers: the two unit-list heads (+0x76, +0x7A) and each square's building (+0x154 + 32 × i) as the word at +0 of the record they point to (its number), each cell pointer (+0x80) as x | y << 16 from cell bytes +0 and +1. The reader 0x437ea3 first clears the whole territory array (0x2FA20 bytes), reads each record, then turns the numbers back into pointers (units 0x4454cd, buildings 0x445487, cells 0x4ee59e + 0x190 × y + 10 × x) (Exe).

<!-- table .513045 rows .513046 .513075 .513111 .513146 .513273 .513299 .513369 .569274 .569331 .513419 .513484 .569554 .513521 .569611 .513573 .513622 .513675 .513708 .569874 .513730 .569931 .570100 .570157 .513752 .513829 .513868 .513968 .514027 .514094 .514177 .514253 .570362 .514301 .514363 .514495 .570419 .570477 .514564 .514637 .514711 -->
| Offset | Size | Field | Notes |
| --- | --- | --- | --- |
| 0x00 | 0x1A | Name | Text (0x44e07e) |
| 0x1A | 2 | Number | Territory index |
| 0x1C | 4 | Flags | 0x1 the selected territory of the world view (0x434ee0, read at 0x431493), 0x4 barred for landing or launching, 0x10 ancient artifact (F10.1: set at game setup by 0x43c469, tested by 0x423096, cleared by 0x441bd8 when the find gives a technology), 0x20 plague (set at 0x447fd3, cleared at 0x447fa2), 0x40 the crop plague sign (set at 0x44847a, cleared at 0x44208c, shown at 0x431b8e), 0x100 (+0x1D bit 0) a record not in play: set for a record with no world cells (0x43c26e) and for every one of the 112 records that the square setup skips (0x43c881: number above the territory count, no world cells, or already marked; the inland-spot search also sets it on entry and clears it when it finds a spot, 0x43c08a, 0x43c134); such records are not counted for victory (F25.2, 0x45313c), and the route searches (0x422ad5, 0x443dc5) and the continent numbering (0x41fb1b) pass over them; bit 0x1000 << p (p = 0–6, so players 4–6 use +0x1E) marks the territories a search for player p has reached, set by 0x41f65e, 0x41f7ee, 0x4229fb, 0x422c72 and 0x443d36; 0x4350f5 (which clears the bits of its mask in all 112 territory records, not only up to the territory count) clears that bit in every territory before each search; other callers clear bits 0x2 and 0x4 (mask 6: 0x426512, 0x4271a4, 0x4557eb, 0x457e9c, 0x45c679, 0x45c694, 0x45c828, 0x45eed4), bit 0x2 alone (0x4336d6, 0x4345cc, 0x434de1, 0x434ec2) and bits 0x200–0x800 (0x41eb60; set by computer-player routines, 0x41ea35, 0x41ec84, 0x41ee4f, 0x41f5ad, 0x41f5c8), so a save keeps the marks the last searches left (session 106) |
| 0x20 | 1 | Owner | −1 none |
| 0x21 | 1 | Terrain | 0 ocean, 1 plains, 2 forest, 3 swamp, 4 mountains |
| 0x22 | 1 | Continent | Record 0x4b8f78 + 0x14E × c |
| 0x23 | 1 | Unused | No reference found (session 105 scan) |
| 0x24 | 2 | Picker value | Written only by the debug territory displays (0x4207f8, 0x42094d–0x420ac4); the other territory pickers fill a territory whose word is not 0 with its low byte and print the word (0x44ba3e; UI U4.5) |
| 0x26 | 1 | Tax adjustment | Added to the colony's tax level (P10) |
| 0x27 | 1 | Morale | 100 at a new game |
| 0x28 | 1 | Unused | No reference found (session 105 scan) |
| 0x29 | 1 | Starvation | Index into 0x47f98c (morale) |
| 0x2A | 2 | Trade income | This turn's trade output, the sum of the territory's trade bars in production pass 1, which also adds it to the treasury (0x42a830); stored at 0x42a90c beside culture +0x2C and research +0x2E, also by a forecast (0x42a312 with argument 2 = 0), which pays nothing: each colony summary (0x43f3b8, F33.15), so also each redraw of the stats bar, writes the three again from the workers and buildings of that moment, and a saved game holds these later values; read by 0x43f3b8 |
| 0x2C | 2 | Culture | Morale part min(culture, 25) |
| 0x2E | 2 | Research points | Summed into player +0x3C |
| 0x30 | 2 | Population | Colonists |
| 0x32 | 2 | Growth % |  |
| 0x34 | 1 | Unused | No reference found (session 105 scan) |
| 0x35 | 1 | Energy % |  |
| 0x36 | 1 | Unhappy icons | Stored by step 7 from 0x440114 (0x442089, F23.4); other colonies' views of the settlement draw this many unhappy colonists (0x44acb5, UI U5.4) |
| 0x37 | 1 | Unused | No reference found (session 105 scan) |
| 0x38 | 2 | Last turn's colonists | Copy of +0x30 made by step 7 (0x442094, F23.4); 400 at a new game (0x44150f); shown instead of +0x30 below seen level 4 (caption 0x44a423, world views 0x4316cf, 0x432bec) |
| 0x3A | 44 | Stock | 11 dwords, resource k at +0x3A + 4k (k 0 money to 10 art) |
| 0x66 | 7 | Seen level | Per player, 0–4 |
| 0x6D | 7 | Refuel mark | Per player; compared with unit type for aircraft retreat and stay (F20.4) |
| 0x74 | 1 | Marker cell | Index into the cell list (+0x80) of the marker cell; set by 0x43c02e; −1 at world build |
| 0x75 | 1 | Label cell | Index into the cell list; −1 at world build |
| 0x76 | 4 | Defenders | First unit of the territory's own list (saved as its number) |
| 0x7A | 4 | Invaders | First unit of the invaders' list (saved as its number) |
| 0x7E | 1 | Cell count | 0 = no land (not in use) |
| 0x7F | 1 | Unused | No reference found (session 105 scan) |
| 0x80 | 0xC0 | Cells | Up to 48 world-cell pointers (saved as x |
| 0x140 | 36 × 32 | Squares | The 6 × 6 settlement grid; square i at +0x140 + 32i, its building pointer at +0x14 (saved as its number) |
| 0x5C0 | 14 | Neighbors | 7 words, bit t = territory t is a neighbor |
| 0x5CE | 1 | Unused | No reference found (session 105 scan) |
| 0x5CF | 1 | Usable squares | Count of usable squares, set by the square roll (0x43c6af, 0x43c6c9; Formulas 1) |
| 0x5D0 | 4 | Neighbor continents | Bit per continent of a neighbor (F33) |
| 0x5D4 | 4 | Coast mask | Lowest set bit read for the Shipyard reason (F33) |
| 0x5D8 | 0xF6 | Not saved | Work values rebuilt during play: region +0x5D8, building family counts +0x5DA, computer-player strengths +0x60E–+0x650, players with a unit that can spy there +0x654, worth +0x656, route costs +0x662 (a word for each player), wanted +0x670 and forecast +0x69C (11 dwords each), Collect Material scratch +0x6C8 |

#### [.515039] Buildings (block 9)

[.515059] The writer 0x437a58 counts the records in use (type byte +0x4 not 0) of the 1,000 building records of 0x114 bytes at 0x521e3e, writes that count as one dword, then each record in use in array order, 0x114 bytes each, with the two list pointers (+0x10C, +0x110) replaced by the number (word +0x0) of the record they point to, or 0. A record in use whose number is 0 only adds a line to DEBUG.TXT ('Found a building with GlobalID = 0'), and a list pointer to it is saved as 0, the same as no pointer, so that link is lost on load (0x437ae3–0x437afe). The reader 0x437b3c clears all 1,000 records, reads the count and then count × 0x114 bytes in one read, so the records come back packed into slots 0 to count − 1 in their saved order (the gaps of destroyed buildings close up); it then turns each saved number back into a pointer with 0x445487, which finds the first record with that number (none: 0 and a DEBUG.TXT line). The reader does not check the count against 1,000. After the whole file is read, 0x428a36 (from 0x438340) rebuilds the list heads: the in-use head is a record with previous pointer 0, the free list is the slots after the last record in use (G12). Records are made by 0x4290eb (from 0x429329 command 21 and 0x4294c2 automatic placement), which writes every field below except +0x00 (the number), +0x0E (the minister), +0x0F, +0x27 and the list pointers; the number comes from the owner's serial counter (game header +0x20) after the price is paid. All values are little-endian (Exe).

<!-- table .516410 rows .516411 .516440 .516570 .516903 .517009 .517074 .517266 .517365 .517422 .517474 .517631 .517715 .517756 .517899 .517962 .518078 .518220 .518325 .518394 .518498 .518557 .518640 .518781 .518944 .519085 .519164 -->
| Offset | Size | Field | Notes |
| --- | --- | --- | --- |
| 0x00 | 2 | Number | Serial number from the owner's counter (Formulas 23, F12.3); commands and saved pointers name a building by it |
| 0x02 | 2 | Flags | 0x2 all materials received (construction site paid; labor may remain), 0x4 switched on (B5; set at creation), 0x8 circular queue (B8), 0x40 message 50 already given (message 51 after that, 0x42a6fc; never set when a City Center is finished, Formulas 31 .84229), 0x100 << bar: bar 0–4 locked on the Building Production screen (B3). Command 26 (0x428525) replaces the whole word |
| 0x04 | 1 | Type | Building type 1–34; 0 = record free; +1 when an upgrade finishes (0x42a5ca, Formulas 31) |
| 0x05 | 1 | Family | Building table byte 7 of the type at creation (0x4290ff-0x429109), never written again. It always equals byte 7 of the current type, because the type changes only by an upgrade (+1, 0x42a5ca), which is allowed only into a type with the same byte 7 (0x4285cf at 0x428603-0x428617), so the routines that take the family from the record (the Expand target value of F33.8, and 0x420190) and those that take it from the table by type (0x41f9a0) agree |
| 0x06 | 1 | Race | Race of the territory's owner at creation for Housing, Apartment Complex, Luxury Housing, Art Complex and City Center (0x42921b), else 0; picks the portrait and icon (Assets) |
| 0x07 | 1 | Square | Anchor square 0–35 of the territory grid; set again when an upgrade turns a building of 2 × 2 squares into one of one square (0x42a528-0x42a587, 0x42a21d) |
| 0x08 | 2 | Territory | Territory number (territory +0x1A) |
| 0x0A | 2 | Unused | Set to 0 at creation, never read |
| 0x0C | 2 | City Center number | City Center only: the owner's City Center count − 1 at creation (0x42958a), read by its price (0x429671, Formulas 17); else 0 |
| 0x0E | 1 | Minister | Computer colonies: the minister that owns the building (F33.3) |
| 0x0F | 1 | Unused | Never written by name |
| 0x10 | 2 | Launch ocean | Shipyards and Hydroports (family 7): territory number new ships are launched into (B15; default 0x42922b, command 26) |
| 0x12 | 2 | Tried mark | Computer-player work mark, 0 or 1 (F33) |
| 0x14 | 2 | Labor left | Labor still needed to finish the building (the labor of its price at creation); 0 = finished |
| 0x16 | 2 | Upgrade progress | Labor put into a running upgrade, compared with the upgrade's labor (0x42864f); 0 when it finishes (Formulas 31) |
| 0x18 | 1 | Workers | People working in it; in housing, the colonist icons at home (one per 100 colonists) |
| 0x19 | 5 | Bar shares | Share of bars 0–4 in % (command 25, 0x4284eb) |
| 0x1E | 5 | Bar codes | What bars 0–4 make (0x412e57); bar 0 is 2 for construction or 0x11 for an upgrade |
| 0x23 | 4 | Queue | Unit type in queue places 0–3, 0 = empty |
| 0x27 | 1 | Unused | Never written: 0, since a new game and a load clear the records |
| 0x28 | 8 | Queue labor | 4 words, one per place: labor still needed for that unit; −1 while its materials are still being gathered (0x42976b) |
| 0x30 | 0x2C | Materials received | 11 dwords, resource k at +0x30 + 4k, toward the building's price while it is a construction site (G9 refund, F33 wanted amounts); cleared to 0 when L-10 pays the last material (0x42a113-0x42a125), while a building paid in full when it is placed keeps what it paid here (0x4293c8) |
| 0x5C | 0xB0 | Queue materials | 4 × 11 dwords: place j, resource k at +0x5C + 0x2C × j + 4k (refunded when a unit leaves the queue, 0x4297cc); cleared to 0 when L-11 pays the last material (0x42a1ee-0x42a1fb) and when the unit is finished (0x4299bc-0x4299c9), while a unit paid in full when it is queued keeps what it paid here (0x42975a-0x429764) |
| 0x10C | 4 | Next | Next record of the in-use or free list (saved as its number) |
| 0x110 | 4 | Previous | Previous record (saved as its number) |

#### [.519592] Units (block 10)

[.519609] The writer 0x437be7 counts the records in use (type byte +0x6 not 0) of the 560 unit records of 0x5C bytes at 0x56545e, writes that count as one dword, then each record in use in array order, 0x5C bytes each, with pointers replaced: the three territory pointers (+0x38, +0x3C, +0x40) by the territory's number (word +0x1A), the list pointers (+0x54, +0x58) and the three cargo pointers (+0x48 + 4i) by the number (word +0x0) of the unit they point to, or 0. A record in use whose number is 0 only adds a DEBUG.TXT line ('Found an army with GlobalID = 0'), and a list or cargo pointer to it is saved as 0, the same as no pointer, so that link is lost on load (0x437c99–0x437cc7). The destination (+0x44) is written as a raw memory address. The reader 0x437d05 clears all 560 records, reads the count and count × 0x5C bytes in one read (packed into slots 0 to count − 1, as for buildings; the count is not checked), turns the unit numbers back into pointers with 0x4454cd, and sets every unit's destination (+0x44) and task-force number (+0x36) to 0 (M6). The territory numbers become pointers again only after the territories are read (0x437f98, from the territory reader 0x437ea3); the free list is rebuilt by 0x422191 (F12.3). Records are made by 0x422656. All values little-endian (Exe).

<!-- table .520776 rows .520777 .520806 .520891 .521058 .521099 .521143 .521216 .521246 .521287 .521402 .521534 .521590 .521708 .570586 .521759 .521873 .521927 .521986 .522035 .522119 .522187 .522260 .522362 .522446 .522529 .522643 -->
| Offset | Size | Field | Notes |
| --- | --- | --- | --- |
| 0x00 | 2 | Number | Serial number from the eight counters of the game header +0x20 (0x571da4; .507689, F12.3): from word player + 1 for the colony that owned the territory it was made in, from word 0 in an unowned territory |
| 0x02 | 2 | Covert hit mark | Set at every step 7 for each unit with damage below 100: 1 if it is on a covert mission 1–6, else 0 (0x4234c4, 0x422ff1; F23.4); bit 0 is also set on a unit bought from the Skirineen mercenaries (F14.1); read by 0x430eab, 0x430f41 |
| 0x04 | 2 | Unused | Never written by name |
| 0x06 | 1 | Type | Unit type; 0 = record free |
| 0x07 | 1 | Class | Unit table byte 0xB (stack-limit class; 4 = transport) |
| 0x08 | 1 | Owner | Player slot |
| 0x09 | 1 | Unused | Never written by name |
| 0x0A | 1 | Move points left | The unit's move points left, not fuel: unit table byte 0x10 (move points; a warhead's range) at creation and again at every step 7 (0x4234e8, F23.4), and after each move that byte less the cost of the cheapest route from the territory where the unit started the turn (+0x38) to the one it moved to (0x4228cf-0x4228e4, 0x4229c1-0x4229d2, F12.1), so the costs of several moves in one turn are not added up |
| 0x0B | 25 | Name | Text, '%s %s #%d' at creation (race adjective, type name, number & 0x3FF; 0x422656), cut to its first 24 characters (0x42274b), so a long name such as a Groundbreaker Warhead's loses its end, number included; renamed in Unit Orders (U10) |
| 0x24 | 1 | Order | Standing order from Unit Orders (U10) |
| 0x25 | 1 | Mission | 0 none, 1–6 covert, 7 Shaman Dance, 8 Build Settlement, 9 Patrol, 10 Repair, 11 Uncloak, 12 Suppress Population, 13–19 Transfer to the colony of race 0–6 (F27.7; names 0x4aec58; mission passes 0x451365) (F27) |
| 0x26 | 1 | Retreat % | 0–100, 100 at creation (F20) |
| 0x27 | 1 | Unused | No reference found (session 105 scan) |
| 0x28 | 2 | Experience | Raised by battles (F20.4) and by five of the missions (F27.6), 30–99 each time while below 500 (0x451086) |
| 0x2A | 2 | Rank | Level from the experience (0x4239d9) |
| 0x2C | 2 | Damage | 0 = undamaged; written only by the after-battle step (0x42cbe0, capped at table defense minus 1, F20.4) and by Repair, which clears it (0x4513fc, F27.2) |
| 0x2E | 8 | Unused | Never read or written by name |
| 0x36 | 2 | Task force | Computer task-force number + 1, 0 none (F33); 0 after a load |
| 0x38 | 4 | Start territory | Where the unit started the turn (F12.1) |
| 0x3C | 4 | Territory | The territory whose list holds the unit (0x422383, in the list move 0x422318) |
| 0x40 | 4 | Came-from territory | The first territory of its own colony in the route list of its last move, else its start territory (F20.5, .286314); each end of turn sets it to the territory the unit stands in |
| 0x44 | 4 | Destination | Territory pointer (M6); saved as an address, 0 after a load |
| 0x48 | 12 | Cargo | 3 unit pointers, a transport's places (F12.2; saved as numbers) |
| 0x54 | 4 | Next | Next unit of its territory's defender or invader list, or of the free list (saved as its number); a unit that joins a list becomes its first unit (0x42236a-0x42237e, 0x422261-0x422277), so a list runs from the latest arrival to the earliest |
| 0x58 | 4 | Previous | Previous unit of that list (saved as its number) |

#### [.522713] Computer players (block 12)

[.522741] The writer 0x4380d8 first checks every task force (0x41c0b8: a member slot whose unit pointer no longer points to a unit with the slot's number and the task force's owner is emptied and its word set to − the class the task force's template wants there, 0x476b30), turns each task force's destination pointer (+0x10) into a territory index (0x437ffe), writes three pieces, then turns the destinations back into pointers (0x43806e). When one of the three writes fails it returns 0 at once (0x438127, 0x438144, 0x438164) and the destinations stay indexes in memory: the retry of the save that would turn them into indexes again never runs (0x43855d: Yes does the same as No), so after Yes, No or a failed autosave (retry 0) the game goes on with indexes where the pointers belong, and the next save takes these for pointers and changes them once more ((index − 0x4f241e) / 0x6CE, 0x437ffe). The reader 0x43817a reads the three pieces, clears the opening-script flags 0x4b56fc (7 dwords: a running opening script is not saved, F33.16), on Load Game changes the player types (F33.16, Razing empty territories; its network test at 0x43825a always passes, since the load's reset 0x44195c(1) has cleared the network flag 0x4dd928), rebuilds each member's unit pointer from its word (word > 0: 0x4454cd, else 0) and the destinations (0x43806e). All values little-endian (Exe).

<!-- table .523534 rows .523535 .523568 .523703 .523792 -->
| Offset | Size | Memory | Contents |
| --- | --- | --- | --- |
| 0x0000 | 0x1CE0 | 0x4b6904 | Task forces: 7 players × 8 records of 0x84 bytes, record i of player p at 0x420 × p + 0x84 × i (map below) |
| 0x1CE0 | 0x1C | 0x4b5330 | Enemy masks: one dword per player, bit q = at war with q (F33) |
| 0x1CFC | 0xC4 | 0x4b526c | Attack odds: 7 × 7 dwords, player p, enemy q at 28p + 4q (F33) |

[.523881] Task-force record (0x84 bytes; names of the kinds in F33.8):

<!-- table .523942 rows .523943 .523972 .524010 .524063 .524093 .524123 .524178 .524203 .524266 .524343 .524393 .524428 .524476 .524564 -->
| Offset | Size | Field | Notes |
| --- | --- | --- | --- |
| 0x00 | 4 | Kind | 0 None to 14 Suicide |
| 0x04 | 4 | Purpose | Expand task forces (kind 1) only: the build code it was made for, set after the maker 0x41cec4 (which clears the record) by 0x41bc04, and by 0x41b6aa for the task forces it makes for free Colonizers (2, 3, 4 or 1, or a first-generator number mod 5; 0x41b6f1-0x41b738); 0x41bc04 compares it so that no second one is made for the same code (0x41bc17-0x41bc4a); otherwise 0 |
| 0x08 | 2 | Enemy | Player slot |
| 0x0A | 2 | Player | Owner slot |
| 0x0C | 2 | Region | Region number given by the maker 0x41cec4 (the region of a territory, its +0x5D8; −1 none; 0 from the Soften request 0x4500ff); read only when a task force is split, to hand it on to the new ones (0x450bbb, 0x450bdc): the routine that compares it with the region of a territory, 0x41a3a6, is never called |
| 0x0E | 2 | Weight | F33.8 |
| 0x10 | 4 | Destination | Territory pointer (saved as its index, (pointer − 0x4f241e) / 0x6CE, 0x437ffe; 0 means none, so territory 0 would also come back as none; the index read back is not range-checked, 0x43806e) |
| 0x14 | 4 | Target continent | Transport Units and Colonize; Suicide countdown |
| 0x18 | 4 | Counter | Attack and Ghosts set it to 0; an Expand task force gets the score its target had to beat (0x41bcbb); Strike sets it to 1 as the committed mark (0x4505c0), Pummel counts in it the turns waited (0x41e6cf), back to 0 once it has a target (0x41e8e5), Transport Units and Colonize Cont. keep their state in it, 0 or more (0x41da67, 0x41db4f, 0x41dd7b; .334299), and OwnSeas sets it to 0 or 1 (0x41eb09, 0x41ed0b, 0x41ed24, 0x41ed66) |
| 0x1C | 4 | Value | By kind: Transport Units (kind 5), the number of member slots that held a unit when last counted (0x41db8e-0x41dba2; a change sets the wait turns to 3); Soften (kind 7), 1 once it has struck (0x41e445), else 0 (0x41e45d, 0x41e49b); Pummel (kind 12), 1 when it has chosen a target (0x41e8e8), else 0 (0x41e8f3); for these two it is read by 0x4500ff (0x45018e); OwnSeas (kind 13), the memory address of the Sea Transport it escorted last time, 0 for none (written at 0x41ecd7 and 0x41ecf0; compared with the transport found this turn at 0x41ecb4 and 0x41ecc5, F33.15; tried first by 0x41e8ff at 0x41e909, which takes it only while it is a Sea Transport of the lead’s owner in a task force on the lead’s continent, or on any continent when the lead is an aircraft, 0x41e92f-0x41e938). The save writes the field as it stands and the load does not convert it (0x43817a); since the unit reader packs the unit records into slots 0 to count − 1 (0x437d05), a saved address can name another unit’s record or an empty one after the load |
| 0x20 | 4 | Wait turns | Turns to wait: Transport Units (0x41da1e) sets 3 when its member count (+0x1C) changes and counts down (0x41dba5, 0x41dbae); the Attack split (0x450b7e) sets 3 + random & 7 and splits when it has counted down (0x450b9b, 0x450ba3); the Attack and Ghosts tail tests it (0x450edc) (session 106) |
| 0x24 | 32 | Members | 16 words: a unit's number, −class for a unit still wanted, 0 empty |
| 0x44 | 64 | Member pointers | 16 unit pointers; saved as raw addresses and rebuilt from the words on load |

#### [.525306] Small blocks (1, 3, 5, 6, 7, 8)

[.525338] Id block (1): 0x7A bytes built on the stack by 0x4373dc and checked by 0x43746c (U1.2): +0x00 the text 0x47d414 'Deadlock (c)1996 Accolade Inc. All Rights Reserved.' (53 characters, with two spaces after 'Deadlock' and two after ‘Inc.’) with its terminating 0 (0x36 bytes, compared in full); +0x36 dword version 0x47fb44 (0x131 in v1.31), must match; +0x3A dword 0, must be 0; +0x3E dword 0x4d2adc, read back into 0x4d2adc (the save routine 0x43846e sets it to 1 first; nothing else reads it); +0x42 dword −1, a switch that is always −1, so the next 0x14 bytes are zeros and the text 0x47d450 'If you read this...' is never copied; +0x46 0x14 bytes 0; +0x5A 0x20 bytes never set: whatever the stack held (not read back). The reader tests only that ReadFile succeeded, not the count of bytes read (0x437486), so a file of 0x3e bytes or more whose first 0x3e bytes are right passes the check, and for a shorter file the missing bytes are whatever the reader's stack held.

[.525990] World seeds (3): 0x14 bytes from 0x47fb60, written by 0x43768a and read back to the same place by 0x4376a8 (F18.2): +0x00 dword world seed 1; +0x04 dword world seed 2; +0x08 word territory count (0x47fb68); +0x0A byte map width and +0x0B byte map height in cells (0x47fb6a, 0x47fb6b); +0x0C byte planet color, the Terrain Color 0–4 (0x47fb6c: a random pick for a Planet Type preset, 0x43d8ad, or the World Creation choice 0x57f80c, 0x45eb9d; read by the palette loader 0x43965c); +0x0D 5 bytes terrain percentages: oceans, plains, forests, marshes, mountains (0x47fb6d); +0x12 byte territory size (0x47fb72); +0x13 byte unused (no reference).

[.526488] Race table (5): the working race table 0x4b8600 as made at game start from the race table with the racial-abilities option (Formulas, Where the race table lives): 54 rows of 7 words (0x2F4 bytes), row r, race k at 14r + 2k. Writer 0x437721, reader 0x437742.

[.526746] Technologies (6): for each technology 0–35 in order (record 0x498be4 + 0x28 × t), 0x12 bytes: word +0 known-by-player bits, word +2 visible-to-player bits, then 7 words, the research progress of players 0–6 (record +6 + 2p). Writer 0x437763, reader 0x4377ca. The rest of the record is not saved: +4 is the row of the technology in the Research dialog’s list, written when the list is filled (0x45ade8, 0x45ae38), and +0x14 on is fixed data.

[.527072] Message log (7): the count is the game header +0x3C (0–50). For each entry (log 0x571db8, 16 bytes each: word +0 message number, word +2 never read or written as a field of its own (the add routine 0x436f73 writes the message number as 32 bits at 0x437009, so word +2 holds its high half, 0 for message numbers 0 to 0x7FFF), dword +4 text pointer, dwords +8 and +0xC two values) the writer 0x437831 writes a 0xC-byte head: word +0 message number (entry +0), word +2 text length L = min(lstrlen, 0x3FF), dword +4 and dword +8 the entry's two values (+8, +0xC); then L bytes of text, without a terminating 0 (a longer text is cut to 0x3FF bytes). The reader 0x4378f0 clears the log (0x4371aa), then for each entry reads the head and the text, stores the two values in the entry slot and adds the text with the log's own add routine 0x436f73, which applies the same 3 KB room rule as during play (Appendix: Event messages). The reader stores the two values in slot i (0x43794e, 0x43795c) before the add routine fills slot 'count': the same slot, since the texts of a save fitted in the 0xC00-byte text area 0x4d1ed4 in play, so the add drops nothing. The count is not checked against 50, nor the text length L against the reader's 0x400-byte stack buffer (0x43792c: a good file has at most 0x3FF, but a damaged one with a larger L overruns the stack, and a negative L asks ReadFile for a huge count), and a failed add (out of memory) fails the load with the 'is corrupt' box.

[.527719] World cells (8): width × height cells (block 3), row by row, 10 bytes each, from the cell array 0x4ee59e (row y at 0x190 × y, cell x at 10x). Writer 0x437992, reader 0x4379f5; cells outside the map are not saved. Cell bytes: +0 x, +1 y, +2 word territory number, +4 border mask (F18.2), +5 ground kind (W4), +6 road links (bits 1, 2, 4, 8; W4), +7 unused (no instruction holds it, session 104 scan), +8 word road distance (a work value of the road search, reset to 0x7FFF before each search, 0x448a1b).

#### [.528200] Territory squares

[.528218] Each territory record holds its 6 × 6 settlement grid at +0x140: square i (0–35, row-major, i = 6y + x) is 32 bytes at +0x140 + 32i, saved with the territory (block 11). Fields found in the code (Exe):

<!-- table .528420 rows .528421 .528450 .528468 .528486 .528740 .528847 .573715 .573901 .573979 .574057 .574134 .528886 .528947 .528985 .529037 .529141 .529233 .529323 .529389 .529466 .529519 .529589 -->
| Offset | Size | Field | Notes |
| --- | --- | --- | --- |
| 0x00 | 1 | x | 0–5 |
| 0x01 | 1 | y | 0–5 |
| 0x02 | 2 | Kind and marks | Low 12 bits the square's kind, in the order of the Formulas 1 table: 0 Clear, 1 Rough, 2 Lightly wooded, 3 Densely wooded, 4 Rocky, 5 Worthless (never rolled: the roll table 0x47f338 gives 0–4 or 0xFFF); 0xFFF: no square, not usable (Formulas 1 counts it as water; 0x43c39e, 0x43c64d); 0x1000 anchor of a 2 × 2 building, 0x2000 its right square, 0x4000 the square above (and the one square of a one-square building), 0x8000 above right (0x429057; cleared 0x428c0e); roads skip 0x2000 squares (W4) |
| 0x04 | 1 | Bonus | Not 0 = bonus square (Colony Upkeep: Square Bonuses; F33 adds 200 to a building's value) |
| 0x05 | 1 | Unused | No reference found |
| 0x06 | 2 | Energy value | The square's value of Formulas 1, set by the square grid 0x43c64d (0x43c7ee); read for bar 15 by the output of a building square 0x429c1e (0x429cf3, Formulas 2) |
| 0x08 | 2 | Food value | Set by 0x43c64d (0x43c759); read for bar 12 (0x429ce0) |
| 0x0A | 2 | Wood value | Set by 0x43c64d (0x43c7a4); read for bar 13 (0x429ccb) |
| 0x0C | 2 | Iron value | Set by 0x43c64d (0x43c82c); read for bar 3 (0x429cb6) |
| 0x0E | 2 | Endurium value | Set by 0x43c64d (0x43c86e); read for bar 4 (0x429ca1) |
| 0x10 | 1 | Road links | Bits 1, 2, 4, 8 (rebuilt by 0x448edc) |
| 0x11 | 1 | Unused | No reference found |
| 0x12 | 2 | Path cost | Work value of the road search |
| 0x14 | 4 | Building | Pointer to the building held by its anchor square (saved as the building's number) |
| 0x18 | 1 | Battle copy: type | Building type: that of the square's one-square building, or for the top-right square of a 2×2 building (+3 bit 0x80) that of the building at square + 5; 0 with no building; the own square of a 2×2 building keeps its old value (0x42f361). Copied for every territory right after orders, before the autosave (0x442da8 at 0x4432d1), and again when a land battle is set up (F20.5) |
| 0x19 | 1 | Remembered race | Building race byte +6, from the same building as +0x18 (0x42f361, which leaves it as it was on a square with no building) and again at end-of-turn step 7 with +0x1a (0x441fd2); seen copies are drawn with it (UI U5.3) |
| 0x1A | 1 | Remembered type | Building type at step 7, 0 when empty |
| 0x1B | 1 | Remembered labor | Low byte of the building's labor left at step 7 |
| 0x1C | 1 | Remembered roads | Copy of +0x10 at step 7 |
| 0x1D | 1 | Remembered workers | Building +0x18 at step 7, 0 when empty |
| 0x1E | 2 | Remembered kind | Copy of +0x02 at step 7 |

[.529641] The remembered fields are what other colonies' views draw (0x44a7xx–0x44ad61, 0x458979); step 7 (0x441fd2) copies type, race, labor and workers only for a square holding a one-square building (building table byte 9, size 1) and for the top-right square of a 2 × 2 building (+0x3 bit 0x80, set by the placement 0x429057), which takes them from the building pointer of square i + 5, the anchor (the bottom-left square). The anchor of a 2 × 2 building keeps its old values; any other empty square gets type and workers 0 and keeps its race and labor. Roads and kind are copied for every square.

## See also

Blocks of other systems that name this system's rules or code:

- [.147799] system 1, Game setup: Last-player timer / Once every colony but one has ended its turn, the last ... (names saved game)
- [.150327] system 2, Turn structure: T7 / Leaving the game: a colony that surrenders, or whose player quits, is ... (names saved game)
- [.150875] system 2, Turn structure: T8 / Network commands: types 2, 3, 9, 12, 49–52 and 55–59 only run ... (names saved game)
- [.153048] system 3, World map and territories: W4 / Resources move between territories for a shipping fee set by the route ... (names 0x4f241e)
- [.156238] system 3, Settlement grid and placement: G12 / Starting a building (command 21, code 0x429329): the placement checks in Formulas ... (names 0x438340, 0x521e3e)
- [.168385] system 8, Military units: U10 / Unit orders (command 17, 0x446356): each unit has a battle order, a ... (names saved game)
- [.224930] system 8, 12. Moving on the world map (answers M2): - Computer players only: each computer unit belongs to a task force (unit +0x36, ... (names saved game)
- [.430201] system 8, 12. Moving on the world map (answers M2): F12.3 A new unit (Exe, 0x422656; used when a queued unit is finished 0x4299a7, ... (names 0x56545e)
- [.541747] system 10, 14. Black-market scandals: - Scandal effects (Exe, 0x448560; table 0x4808c4, three words a row by severity): with ... (names 0x437ea3, saved game)
- [.810107] system 10, 14. Black-market scandals: The marking and the first pick walk the territory records from record 0, which ... (names saved game)
- [.190189] system 10, 15. Random events: F15.1 Event step (Exe, 0x448774, 0x447eb7; answers GAP-09 with F15.2–F15.8). After turn 8 with ... (names 0x438579, saved game)
- [.431347] system 1, 18. Building the world map: Game Options dialog (dialog 9000; init 0x459273, commands 0x45957c). Number of Players: Two to ... (names DEADLOCK.PRF)
- [.445891] system 1, 18. Building the world map: F18.2 Building the world map as the code runs it (Exe; 0x439737, with the ... (names saved game)
- [.447331] system 1, 18. Building the world map: - Leftovers: if the 20th sweep still met a free block (even one it ... (names saved game)
- [.448687] system 1, 18. Building the world map: - Records (0x43c170): every territory record from 0 to the count, both included (0x43c27d; ... (names 0x4f241e)
- [.239456] system 9, 20. How a battle runs: - Who joins. In a territory's normal battle on land (settlement field flag set, ... (names 0x4ed50c)
- [.620249] system 9, 20. How a battle runs: - Border battle sides. Each side is the owner of the first unit found ... (names saved game)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x43846e, AUTOSAVE.SAV)
- [.199372] system 2, 23. End-of-turn order (answers T6): - For each territory from 1 up (the loop runs to the territory count ... (names 0x4f241e)
- [.505985] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.4 What a saved game keeps of the victory state (Exe, header writer 0x4374c9, ... (names 0x4374c9, 0x4375a8, 0x438579, saved game)
- [.183777] system 10, 27. Mission effects: F27.2 Repair (Exe, 0x4513f5). In the first pass, a unit on Repair loses all ... (names 0x437d05)
- [.77743] system 1, 29. Setup options from the code: - One race for all: every player uses the abilities of one chosen race ... (names DEADLOCK.PRF)
- [.247763] system 1, 29. Setup options from the code: F29.2 Setup defaults and DEADLOCK.PRF (Exe; load 0x43cfc9 and 0x43ce4f, save 0x43d049 and 0x43ccf8; ... (names 0x43ccf8, 0x43cfc9, 0x43d049, DEADLOCK.PRF)
- [.248312] system 1, 29. Setup options from the code: - These values are replaced by DEADLOCK.PRF from the game folder at startup (main-routine ... (names 0x43cfc9, 0x4dd7f4, DEADLOCK.PRF)
- [.248611] system 1, 29. Setup options from the code: - The game writes DEADLOCK.PRF each time a game is left (main-routine call 68, ... (names DEADLOCK.PRF)
- [.249059] system 1, 29. Setup options from the code: - The settings are written when a game’s turn loop ends (0x44341c), so each ... (names DEADLOCK.PRF)
- [.249289] system 1, 29. Setup options from the code: - The tutorial's setup (0x44d018, F37.12) sets its own: 2 players, 5 City Centers, ... (names DEADLOCK.PRF)
- [.422294] system 1, 29. Setup options from the code: - Start menu (dialog 8900, 0x43d264; buttons in F37.4). Opening it ends any tutorial ... (names 0x4387fc, 0x43ccf8, 0x4dd7f4, DEADLOCK.PRF)
- [.428165] system 2, 30. Random-number generator: The second is the runtime library's (seed 0x4b3e44, 64 bits; 0x4636fc): seed = seed ... (names 0x438579, saved game)
- [.87638] system 12, 33. How the original computer players work: Personalities. Each computer player is one of five built-in personalities, set by its player ... (names DEADLOCK.PRF)
- [.639921] system 12, 33. How the original computer players work: Which personality each computer gets at a new game (0x441680, 0x4417e3-0x4418c7): the computer slots ... (names saved game)
- [.294691] system 12, 33. How the original computer players work: - Starting a technology (0x4197d4): if it is level 3 or higher, no colony ... (names saved game)
- [.308995] system 12, 33. How the original computer players work: - Territory step (0x418b83), for each territory: D = the morale change from overpopulation, ... (names saved game)
- [.323992] system 12, 33. How the original computer players work: - Attack and Ghosts target (0x4506ff): the destination stays while it is the enemy's, ... (names 0x4b5330)
- [.324972] system 12, 33. How the original computer players work: - Attack and Ghosts act (0x450d1b, phase 1; Attack routes with flag 1, Ghosts ... (names 0x4b5330)
- [.329598] system 12, 33. How the original computer players work: - Pummel (kind 12, phase 0, 0x41e6cf): with n members it looks for a ... (names 0x4b5330)
- [.332263] system 12, 33. How the original computer players work: - Spy (kind 6, phase 1, 0x41684e): only the first slot counts (0x41685a); if ... (names 0x4b5330)
- [.339771] system 12, 33. How the original computer players work: - Drop an enemy (0x4143c0(p, q); from 0x41445d, 0x41455d, 0x41557b, 0x415a6c, 0x41ce59, 0x4509ff): returns ... (names 0x4b5330)
- [.342651] system 12, 33. How the original computer players work: - Declare war (0x41447d(p, q); from the personality routines 0x4116c7, 0x411a05, 0x411b16, 0x411b38, 0x411d84, ... (names 0x43817a, 0x4b5330, saved game)
- [.344005] system 12, 33. How the original computer players work: - Territory counts (0x4206f5, before each computer player p's turn, p as viewer; run ... (names 0x437ea3, saved game)
- [.348421] system 12, 33. How the original computer players work: - Drop departed enemies (0x41452b(p)): every player q in p's enemy mask 0x4b5330[p] whose ... (names 0x4b5330)
- [.349131] system 12, 33. How the original computer players work: - War decision (Bob only; the first step that returns non-zero ends it): (1) ... (names 0x43817a)
- [.351162] system 12, 33. How the original computer players work: - Razing empty territories (0x414a20(p, list), Bob, before the war decision): each colony territory ... (names saved game)
- [.361463] system 12, 33. How the original computer players work: - Psusie's turn (0x411b81; only the differences from Senator Bob): no dropping of departed ... (names 0x4b5330)
- [.364794] system 12, 33. How the original computer players work: - Setup (Exe; personality table 0x470b10; setups Senator Bob 0x4115ba, William the Cool 0x4117b0, ... (names 0x43817a, saved game)
- [.390537] system 13, 37. Menus, keys and dialogs (answers GAP-20): 110 / File: New Game / Ctrl+N / the local player's own advisor (the ... (names 0x43846e)
- [.390908] system 13, 37. Menus, keys and dialogs (answers GAP-20): 120 / File: Load Game / Ctrl+L / Full version only: the same Save ... (names 0x43817a, 0x4387fc)
- [.391011] system 13, 37. Menus, keys and dialogs (answers GAP-20): 130 / File: Save Game / Ctrl+S / Saves the game (0x43846e) (names 0x43846e)
- [.391896] system 13, 37. Menus, keys and dialogs (answers GAP-20): 995 / Map: Top-down World / F7 / Switches the world map between the ... (names DEADLOCK.PRF)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names 0x43834f)
- [.407192] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.9 Dialog contents (Exe). Territory Morale (dialog 18300; View Territory Morale button 0x433884, proc ... (names 0x4f241e)
- [.409912] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.10 Personal Settings and balloon help (Exe; dialog 13100, command 150 0x435a47, proc 0x45d73c: ... (names DEADLOCK.PRF)
- [.845316] system 13, 37. Menus, keys and dialogs (answers GAP-20): Quirks: A refused opening of Unit Orders ends the box before it shows (EndDialog ... (names 0x438579, DEADLOCK.PRF)
- [.123644] system 15, How sounds are played: - Sound numbers. The game refers to sounds by number 0–87 through a table ... (names DEADLOCK.PRF)
- [.728136] system 15, Music: A music file that cannot be opened switches Background Music On (0x47fad0) off (0x44efaf-0x44efba, ... (names DEADLOCK.PRF)
- [.178693] system 2, All actions are commands: 57 / Network save: finish and load (each machine but the host then deletes ... (names saved game)
- [.245134] system 13, Event messages: - Category = the Message Viewing Options switch the message belongs to (dialog 14500). ... (names DEADLOCK.PRF)
- [.246251] system 13, Event messages: - The log holds at most 50 messages (0x571db8, 16 bytes each, count 0x5720d8) ... (names 0x571db8)
- [mghqw6rscwp.1880] system 13, U1 Screen flow: - Intro (0x43cb4e): DEADLOCK.PRF is read (F29.2), then video MISC\INTRO1L plays (MISC\INTRO1H when Use ... (names DEADLOCK.PRF)
- [mghqw6rscwp.192186] system 13, U1 Screen flow: Loading a saved game (session 57). The load command (0x4387fc: File menu 120 and ... (names 0x4375a8, 0x4376a8, 0x4376ed, 0x437742)
- [mghqw6rscwp.3804] system 13, U1 Screen flow: U1.5 After a game. DEADLOCK.PRF is written (0x43d049) and the game is closed (0x440fac(1); ... (names 0x43d049, DEADLOCK.PRF)
- [mghqw6rscwp.58226] system 13, U4 World map view: The world view (view 0, 0x47fa9c) fills the map area left of the stats ... (names DEADLOCK.PRF)
- [mghqw6rscwp.59965] system 13, U4 World map view: - Selected territory: 0x478014; its flag +0x1c bit 0 is set and the old ... (names 0x437ea3)
- [mghqw6rscwp.144036] system 14, U4.6 World picture: World picture (0x43f115; session 50). It is more than a picture: its sea and ... (names saved game)
- [mghqw6rscwp.234210] system 13, U6 Dialogs: Dialogs that Windows draws (session 87; dialogs.json opening.system_dialogs; rules spec F37.4). Two kinds of ... (names 0x43834f, 0x43846e, 0x4387fc)
- [mghqw6rscwp.12045] system 13, U6.1 Setup dialogs: 9850 Approaching Gallius IV (world-building progress; modeless, opened at 0x439762 for a new game, ... (names 0x438579)
- [mghqw6rscwp.220914] system 13, U6.1 Setup dialogs: The box is modeless. Its window handle is kept in 0x4d2d10, the same cell ... (names saved game)
- [mghqw6rscwp.79324] system 13, U6.5 Network dialogs: Behavior (proc 0x410074; modeless, handle 0x4d2d10; T8): it shows the progress of sending a ... (names 0x43834f, 0x4387fc, saved game)
- [mghqw6rscwp.102667] system 13, U6.5 Network dialogs: Re-synching Machines box (network games only; 0x44236c, proc 0x44214a; rules F23.2). While a machine ... (names 0x43846e)
- [mghqw6rscwp.42140] system 13, U6.6 Debug and unused dialogs: 5000 Minister Stats (Debug) (command 993; 0x414edb, proc 0x414dea) — 291 × 198, MS ... (names 0x4b5330)
- [mghqw6rscwp.51688] system 13, U7 Reports and logs: - List 6 holds every entry of this turn's log (0x5720d8 entries at 0x571db8, ... (names 0x571db8)
- [mghqw6rscwp.252206] system 14, U10 Art by screen: Color tables in the exe (session 92; rewrite data palette.csv lists every color, every ... (names saved game)
- [mghqw6rscwp.141343] system 14, U10 Art by screen: Sprite memory (session 49). A group's pixels are in memory when its frame records' ... (names 0x438579)
- [mghqw6rscwp.90143] system 14, U10 Art by screen: Rough squares (type 1), ground pass / 101 / 2–3 on territory terrain 0, ... (names saved game)
- [mghqw6rscwp.99368] system 15, U11 Sound and video cues: Approaching Gallius IV (9850) / World built for a new game (0x439737) or a ... (names 0x438579)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| save_layout.json | blocks |  |  |
| save_layout.json | records |  |  |
| save_layout.json | settings_file |  |  |
| save_layout.json | pointer_conversions |  |  |
| save_layout.json | after_load |  |  |
| save_layout.json | not_saved |  |  |
| save_layout.json | block_constants |  |  |
| save_layout.json | routines |  |  |
| menus_keys.json | commands, also read here by 0x4387fc (listed under system 13) |  |  |
| races.csv | (whole file), also read here by 0x437721, 0x437742 (listed under system 1) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| technologies.csv | (whole file), also read here by 0x437763, 0x4377ca (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 218 | 0x43d049 | Main routine, call 68: after the game, save preferences to DEADLOCK.PRF | Not a rule |  |
| 398 | 0x4a61a2 | Unable to save current game. Would you like to try again? | Not a rule |  |
| 1178 | 0x4373dc | Function | Documented | Appendix Save file layout |
| 1180 | 0x4374c9 | Function | Documented | Appendix Save file layout, F25.4 |
| 1181 | 0x4375a8 | Function | Documented | Appendix Save file layout, F25.4 |
| 1182 | 0x43768a | Function | Documented | Appendix Save file layout |
| 1183 | 0x4376a8 | Function | Documented | Appendix Save file layout |
| 1184 | 0x4376c6 | Function | Documented | Appendix Save file layout |
| 1185 | 0x4376ed | Function | Documented | Appendix Save file layout |
| 1186 | 0x437721 | Function | Documented | Appendix Save file layout |
| 1187 | 0x437742 | Function | Documented | Appendix Save file layout |
| 1188 | 0x437763 | Function | Documented | Appendix Save file layout |
| 1189 | 0x4377ca | Function | Documented | Appendix Save file layout |
| 1190 | 0x437831 | Function | Documented | Appendix Save file layout |
| 1191 | 0x4378f0 | Function | Documented | Appendix Save file layout |
| 1192 | 0x437992 | Function | Documented | Appendix Save file layout |
| 1193 | 0x4379f5 | Function | Documented | Appendix Save file layout |
| 1194 | 0x437a58 | Function | Documented | Appendix Save file layout |
| 1195 | 0x437b3c | Function | Documented | Appendix Save file layout |
| 1196 | 0x437be7 | Function | Documented | Appendix Save file layout |
| 1197 | 0x437d05 | Function | Documented | Appendix Save file layout, M6 |
| 1198 | 0x437dbe | Function | Documented | Appendix Save file layout |
| 1199 | 0x437ea3 | Function | Documented | Appendix Save file layout |
| 1200 | 0x437ffe | Function | Documented | Appendix Save file layout |
| 1201 | 0x43806e | Function | Documented | Appendix Save file layout |
| 1202 | 0x4380d8 | Function | Documented | Appendix Save file layout |
| 1203 | 0x43817a | Function | Documented | F37.1, Appendix Save file layout, F33.16 |
| 1204 | 0x438340 | Function | Documented | G12 |
| 1205 | 0x43834f | Function | Not a rule | Appendix: Save file layout; F37.4 |
| 1206 | 0x43846e | Function | Documented | Appendix: Save file layout |
| 1207 | 0x438579 | Function | Documented | F33.16, F23.4, UI U1.2, Formulas 30 |
| 1208 | 0x4387fc | Function | Documented | F29.3, F37.1, UI U1.2 |
| 1209 | 0x43883b | Function | Not a rule | UI U1.2 |
| 1303 | 0x43ccf8 | Fill the DEADLOCK.PRF record from the options | Documented | F29.2 |
| 1305 | 0x43cfc9 | Read DEADLOCK.PRF | Not a rule | F29.2 |
| 1306 | 0x43d049 | Write DEADLOCK.PRF | Not a rule | F29.2 |
| 2486 | 0x4ed50c | Player records, 7 x 0x25E bytes (run-time cells) | Documented | Appendix Save file layout |
| 2488 | 0x4f241e | Territory records, 112 x 0x6CE bytes (run-time cells) | Documented | Appendix Save file layout |
| 2489 | 0x521e3e | Building records, 1,000 x 0x114 bytes (run-time cells) | Documented | Appendix Save file layout |
| 2490 | 0x56545e | Unit records, 560 x 0x5C bytes (run-time cells) | Documented | Appendix Save file layout |
| 2491 | 0x571db8 | Message log, 50 entries of 16 bytes and a 0xC00-byte text area 0x4d1ed4 (run-time cells) | Documented | Appendix Save file layout |
| 2493 | 0x4b5330 | Enemy masks, 7 dwords, bit q = at war with q (run-time cells) | Documented | Appendix Save file layout |
| 2496 | 0x4dd7f4 | DEADLOCK.PRF record, 0x86 bytes (static buffer) | Documented | F29.2 |
