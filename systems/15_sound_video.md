# 15 Sound and video

<!-- made by rewrite/tools/docs.py from spec rev 2855, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/15_sound_video/README.md](../pseudocode/15_sound_video/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Sound effects and music go through the Miles library (WAIL32.DLL, .123498); until it is loaded every AIL pointer (0x4a01e0) is a stub that returns 0 (mghqw6rscwp.159591). Sounds are numbered 0-87 through the sound file table 0x4a0280; up to 8 channels are opened (0x44eb29): channel 0 plays music, effects and ambience take channels 1-6, and a new sound is dropped when all six are busy (.123776). Every effect starts through 0x44eda3 (centered), 0x44edba (battle: panned by position, random pitch 85-114%), 0x44ede2 (ambience) or 0x44ee0b (Juggernaut loop); the interface itself is silent (U11 mghqw6rscwp.94303).

What plays when: battle sounds (fire, hit, death, battle cries, Juggernaut loops; table .124360, U11.3), settlement ambience (three slots drawing from one of four lists of 32 by the settlement's buildings, 0x44efd4 and 0x44f098, .125716) and music by mode (title, race theme with 60/30/10% odds and a 0-75 s pause, combat; 0x44f5a3, U11.2). Sound Effects On, Background Music On, the two volumes, a playing video, an inactive window and Mplayer voice chat hold sound back (U11.1).

Video: 1,413 Smacker files (.109126); the clip table 0x4a7724 has 1,464 entries. An advisor clip is picked by speaker (race 0-6, 7 Skirineen, 8 Oolan) and situation from the clip ranges 0x47853c, at random or by a given variant (0x42a970, .276379); diplomacy clips take the least-played clip (0x42aa11, .277347). Each event message names an advisor situation (table .108114); the race advisor situations, the Skirineen and Oolan clips and the shared movies (intro, START, race showcases, victory and defeat) are the tables .110005, .113464, .113961 and .115347; U11.4 lists every clip by screen and action.

Movies play in a child window of class XenoVideo (proc 0x453c2e, mghqw6rscwp.160143) through 0x453d2e, which refuses them while Video Playback On is off or the main window is minimized and sets their size, place and scale (mghqw6rscwp.277285); the advisor box then shows the advisor's still (0x4546ad). The data file audio_video.json holds the sound, music, ambience and clip tables and the rules above. Read in this order: Videos, Assets: audio, then U11. The paintings of technologies and planets and the animation scripts that also start sounds are in system 14; the dialogs that hold an advisor box are in system 13.

## Assets (spec)

### [.107777] Event messages: picture and advisor video

[.107819] Each event message names a picture (a frame of group 014, 64×64) and an advisor video situation (next table). When the message is shown, the picture appears beside the text and, when the message wins its draws (3 times in 5 until one has won in this opening of the dialog, then 1 time in 5, .247584), the player's race advisor plays a random clip of that situation. Message text is in text/game_messages.txt by number.

<!-- table .108114 rows .108115 .108170 .108181 .108194 .108205 .108216 .108229 .108243 .108255 .108267 .108279 .108291 .108303 .108315 .108327 .108339 .108351 .108363 .108375 .108390 .108405 .108416 .108431 .108442 .108456 .108471 .108483 .108494 .108508 .108520 .108532 .108544 .108556 .108571 .108583 .108596 .108609 .108621 .108632 .108647 .108663 .108675 .108687 .108699 .108711 .108726 .108741 .108753 .108767 .108782 .108794 .108806 .108818 .108829 .108840 .108851 .108863 .108875 .108887 .108902 .108914 .108926 .108938 .108950 .108962 .108973 .108985 .108999 .109011 .109023 .109035 .109047 .109060 .109072 .109083 .109095 .109108 -->
| Messages | Picture (grp 014 frame) | Advisor situation |
| --- | --- | --- |
| 1 | 17 | 4 |
| 2–3 | 13 | 9 |
| 4 | 10 | 0 |
| 5 | 13 | 0 |
| 6–7 | 13 | 8 |
| 8–10 | 13 | 7 |
| 11 | 10 | 8 |
| 12 | 10 | 7 |
| 13 | 13 | 7 |
| 14 | 10 | 9 |
| 15 | 15 | 7 |
| 16 | 15 | 9 |
| 17 | 13 | 7 |
| 18 | 15 | 7 |
| 19 | 13 | 9 |
| 20 | 13 | 7 |
| 21 | 13 | 9 |
| 22–23 | 12 | 9 |
| 24–26 | 13 | 9 |
| 27 | 7 | 9 |
| 28–29 | 13 | 9 |
| 30 | 6 | 4 |
| 31–32 | 6 | 7 |
| 33–34 | 6 | 20 |
| 35 | 12 | 0 |
| 36 | 6 | 7 |
| 37–38 | 6 | 8 |
| 39 | 6 | 20 |
| 40 | 13 | 7 |
| 41 | 13 | 6 |
| 42 | 13 | 0 |
| 43–44 | 15 | 4 |
| 45 | 12 | 4 |
| 46 | 21 | 16 |
| 47 | 12 | 16 |
| 48 | 14 | 0 |
| 49 | 8 | 9 |
| 50–52 | 12 | 9 |
| 53–54 | 21 | 10 |
| 55 | 13 | 9 |
| 56 | 12 | 9 |
| 57 | 15 | 9 |
| 58 | 12 | 9 |
| 59–60 | 21 | 5 |
| 61–62 | 18 | 8 |
| 63 | 10 | 8 |
| 64–65 | 8 | 5 |
| 66–67 | 10 | 8 |
| 68 | 17 | 6 |
| 69 | 8 | 11 |
| 70 | 18 | 8 |
| 71 | 1 | 6 |
| 72 | 8 | 5 |
| 73 | 1 | 8 |
| 74 | 14 | 6 |
| 75 | 20 | 6 |
| 76 | 20 | 9 |
| 77–78 | 20 | 6 |
| 79 | 15 | 6 |
| 80 | 20 | 4 |
| 81 | 20 | 6 |
| 82 | 19 | 4 |
| 83 | 19 | 6 |
| 84 | 7 | 5 |
| 85 | 15 | 5 |
| 86–87 | 7 | 5 |
| 88 | 11 | 5 |
| 89 | 15 | 5 |
| 90 | 6 | 29 |
| 91 | 5 | 27 |
| 92 | 18 | 30 |
| 93 | 5 | 31 |
| 94 | 7 | 5 |
| 95 | 21 | 5 |
| 96 | 21 | 31 |
| 97 | 1 | 0 |

### [.109119] Videos

[.109126] All 1,413 Smacker videos are MP4 in videos/<folder>/<original name>.mp4. Folders: CH ChCh-t, CY Cyth, HU Human, MA Maug, RE Re'Lu, TA Tarth, UV Uva Mosk, SK Skirineen trader, NA Oolan the narrator, MISC shared. File name = speaker letter + four-letter situation code + variant letter (A, B, C…). Most clips are picked by speaker + situation: a random variant, or the variant the code gives (Current Events: situation 10 by the colony’s City Center rank, situation 29 by the eliminated race) (0x42a970, .276379). The others are chosen in other ways: diplomacy clips 35–38 take the least-played clip of their range (0x42aa11, .277347), the idle loop draws its own clip (0x42aaa3), a help topic or a tutorial step plays the clip its record names (0x43b6d7, 0x44d32d), Show Video plays the clip chosen (0x42b743), and the intro, START and race movies are named by the code that plays them. Advisor clips are 148×148, about 15 fps, with sound. When its clip ends, the advisor window loops idle clips while waiting (MISC <letter>IDLEA–E, 0x4539a6). The head and tail clips (MISC <letter>HEADA, <letter>TAILA) are never picked: 0x42ab60 and 0x42abab, which would pick them, have no caller.

#### [.109741] Race advisor situations

[.109765] Files are <folder>/<race letter><code><variant>.mp4 (race letters C, Y, H, M, R, T, U). Clip counts are in race order. Every trigger below is from the code (Exe; answers GAP-26); a situation marked never played is one that no code picks. The files of 12, 18 and 32 still play through situations 9 and 13, 15 and 33; those of 1, 2, 19, 21, 26 and 28 play only through Show Video (0x42b5d8), which lists every clip of the clip table.

<!-- table .110005 rows .110006 .110057 .110205 .110289 .110373 .110440 .110532 .110624 .110727 .110845 .110955 .111048 .111109 .111190 .111250 .111323 .111406 .111486 .111548 .111625 .111709 .111813 .111896 .111990 .112067 .112147 .112221 .112293 .112378 .112450 .112533 .112601 .112661 .112748 .112823 .112891 .112962 .113059 .113158 .113253 .113352 -->
| # | Situation | Code | Clips per race | Triggered by |
| --- | --- | --- | --- | --- |
| 0 | Advisor idle loop (also used for minor messages with no clip of their own) | MISC <letter>IDLEA–E | 5/5/5/5/5/5/5 | messages 4, 5, 35, 42, 48, 97; the idle loop of every advisor window after its clip ends (0x4539a6); the Events dialog's message at log entry 0 when it loses its draws for a clip (0x43665e, .247584) and after its Advice button (0x436921); after a research dialog opened from a message (0x436be4, 0x436c65, 0x436ce6) and after Advice in the research dialog (0x45b011) |
| 1 | Advisor window opening | MISC <letter>HEADA | 1/1/1/1/1/1/1 | never played: the head-clip picker 0x42ab60 has no caller |
| 2 | Advisor window closing | MISC <letter>TAILA | 1/1/1/1/1/1/1 | never played: the tail-clip picker 0x42abab has no caller |
| 3 | Game start greeting | STAR | 1/1/1/1/1/1/1 | start of the orders step on turn 1, as a pop-up clip (0x42b532) |
| 4 | Warning (problem building up) | WARN | 3/3/3/3/3/3/3 | messages 1, 30, 43, 44, 45, 80, 82 |
| 5 | Great news (windfall) | GRAN | 3/3/3/3/3/3/3 | messages 59, 60, 64, 65, 72, 84–89, 94, 95 |
| 6 | Bad news (disaster or loss) | BRAN | 3/3/3/3/3/3/3 | messages 41, 68, 71, 74, 75, 77, 78, 79, 81, 83 |
| 7 | Good news (our action succeeded) | GCON | 3/3/3/3/3/3/3 | messages 8, 9, 10, 12, 13, 15, 17, 18, 20, 31, 32, 36, 40 |
| 8 | Bad news (our action failed) | BCON | 3/3/3/3/3/3/3 | messages 6, 7, 11, 37, 38, 61, 62, 63, 66, 67, 70, 73 |
| 9 | Routine report | EVNT | 3/3/3/3/3/3/3 | messages 2, 3, 14, 16, 19, 21–29, 49–52, 55–58, 76 |
| 10 | City Center news | XENO | 4/4/4/4/4/4/4 | messages 53, 54; the clip compares your City Center count (F25.2) with the highest other colony's: A you lead, B level, C behind (0x43658a); D is never played: the code compares the situation, which is 10 there, with 54 (0x4365ec), so neither message picks it |
| 11 | Advisor sign-off / asks for orders | EXIT | 12/12/12/12/12/12/12 | message 69 |
| 12 | News opener | EVNT / CURR mixed | 3/3/3/3/3/3/3 | never played: no code plays it |
| 13 | Research advisor: opened | CURR | 3/3/3/3/3/3/3 | research dialog opened by the player (0x43561d) |
| 14 | Research advisor: research changed | CURR | 3/3/3/3/3/3/3 | research dialog: 1 time in 10 at every notification of the list, not only a selection change (selection change, double-click, selection canceled, focus gained or lost: only the control id is tested, 0x45af1a-0x45af38); each makes the first-generator draw (at 0x45b048), also in the tutorial, where the clip is then not played (0x45b05a) |
| 15 | Research advisor: keep studying | CURR G–I, TECH G–I | 6/6/6/6/6/6/6 | 1 time in 3 after the research dialog opened by the player closes, as a pop-up clip (0x435672) |
| 16 | Research finished | TECH | 3/3/3/3/3/3/3 | messages 46, 47 |
| 17 | Research advisor: what next? | TECH | 3/3/3/3/3/3/3 | research dialog opened (by each handler only when the automatic research choice still finds a technology (F24.2); otherwise no dialog opens, no clip plays and nothing is drawn) by messages 46 or 60 only while the research is still the technology the message names (0x436b07, 0x436c04), by message 47 only when nothing is being researched at that time (its post carries 0), and by message 65 only when nothing is being researched (0x436c85 compares the research with the log entry's value, which message 65's post leaves at 0; the defectors' technology travels in message 64, whose handler does nothing), or after buying that technology from the Skirineen (0x4275ed) |
| 18 | Research advisor: let's get started | TECH | 3/3/3/3/3/3/3 | never played as its own situation; its three clips are also the last three of situation 15 |
| 19 | Skirineen commandos landing (black-market units arrive) | ANNO | 2/2/2/2/2/2/2 | never played: no code plays it |
| 20 | Damage report (light/heavy damage) | DAMA | 3/3/3/2/3/3/3 | messages 33, 34, 39 |
| 21 | Retaliation threat for hiring Skirineen units | TRIB | 1/1/1/1/1/1/1 | never played: no code plays it |
| 22 | Battle taunt: we overran you | DCDE | 1/1/1/1/1/1/1 | surrender prompt (F25.1), asked by the conquering race's advisor (0x442929; with a neutral home, by that of the first other colony in the game, F25.1) |
| 23 | Battle taunt: you are conquered | DCDE | 1/1/1/1/1/1/1 | surrender prompt, Yes: “Accepting Surrender”, conquering race's advisor (0x442929; with a neutral home as for 22) |
| 24 | Battle taunt: unwise move | DCDE | 1/1/1/1/1/1/1 | surrender prompt, No: “Refusing Surrender”, conquering race's advisor (0x442929; with a neutral home as for 22) |
| 25 | Reaction to the Surrender command | 3 picked clips per race | 3/3/3/3/3/3/3 | the Surrender command (“Surrender Now or Die!”, 0x435c8f), your own advisor |
| 26 | Victory in battle (enemy will leave) | WAIT | 1/1/1/1/1/1/1 | never played: no code plays it |
| 27 | Battle result: enemy driven away | RSLT | 1/1/1/1/1/1/1 | “Opponent Surrenders” dialog when another colony leaves the game (T7, 0x441d98); message 91 names this situation but is never posted |
| 28 | Battle result: enemy still holding | RSLT | 1/1/1/1/1/1/1 | never played: no code plays it |
| 29 | A colony has been eliminated | ELIM | 7/7/7/7/7/7/7 | message 90; the clip is chosen by the eliminated colony's race (0x43655a) |
| 30 | Defeat: lost the war | DFTW | 1/1/1/1/1/1/1 | message 92; also “We have lost the planet!” after accepting surrender (your own advisor) |
| 31 | Defeat: another colony won by City Centers | DFTC | 1/1/1/1/1/1/1 | messages 93, 96 |
| 32 | Victory (unused copy of 33) | VICT | 1/1/1/1/1/1/1 | never played: situation 33 is used instead |
| 33 | Victory movie | VICT | 1/1/1/1/1/1/1 | victory movie for message 94 (0x454473); if it cannot play, its transcript on a still screen (0x436d06) |
| 34 | Defeat movie | MISC DEFEATH/L | 1/1/1/1/1/1/1 | defeat movie for messages 92 and 93 and after accepting surrender (0x454473); for 92 and 93, if it cannot play, the defeat speech (string 2434, "Dream of your revenge, colony leader…") on a still screen (0x436d06) |
| 35 | Diplomacy message: Insult | INST | 20/20/20/20/19/20/20 | diplomacy message from a player or a computer player (commands 14–16): the sender's race, the clip played the fewest times so far (0x42aa11) |
| 36 | Diplomacy message: Threaten | THRT | 20/22/20/20/19/21/21 | diplomacy message from a player or a computer player (commands 14–16): the sender's race, the clip played the fewest times so far (0x42aa11) |
| 37 | Diplomacy message: Brag | BRAG | 20/20/20/20/20/20/19 | diplomacy message from a player or a computer player (commands 14–16): the sender's race, the clip played the fewest times so far (0x42aa11) |
| 38 | Diplomacy message: Complain | CMPT | 20/20/21/21/18/21/21 | diplomacy message from a player or a computer player (commands 14–16): the sender's race, the clip played the fewest times so far (0x42aa11) |
| 39 | Diplomacy message: Custom | CUST | 4/4/4/4/4/4/4 | custom diplomacy message: the sender's race, random clip (0x42abf6, 0x42aefc) |

[.276379] How advisor clips play (Exe; pick 0x42a970, show 0x454851, video window 0x4542ec, idle loop 0x4539a6 with 0x42aaa3). A clip is picked by speaker (race 0–6, 7 Skirineen, 8 Oolan) and situation from the clip ranges (races 0x47853c, Skirineen 0x478dfc, Oolan 0x478e5c), at random (a first-generator draw modulo the range's clip count, 0x42a9e8) unless the code gives a variant. With no variant (−1) the pick always draws once from the first generator, even when the range holds a single clip (0x42a9e8), as the victory (33) and defeat (34) ranges do for every race: the victory or defeat movie draws so before it tries to play, also when the movie then does not play (0x454473 at 0x4544ab and 0x4544c2), and when the victory movie does not play the still screen picks again for its transcript, one more draw (0x436e0f). A dialog with an advisor box plays the clip in a 148×148 window and puts its transcript in the text box. When the clip ends, the window loops that speaker's idle clips; for Oolan one loop in 10 plays a LOOP clip instead ("Any more questions?"), except while the setting at 0x499c20 is on. Each idle pick draws once from the first generator for the clip within the range (0x42ab43); for Oolan it first draws once more, the 1 in 10 (a draw modulo 10 that is 0, 0x42aafe), and makes that draw also while 0x499c20 is on, testing the setting only after it (0x42ab10). These idle picks are timed by the clock: clips advance in real time (0x453aab steps a frame only when SmackWait says one is due; called from the 66 ms timer 0x444445 and the modal loops through 0x454266), so the number of idle draws depends on how long a dialog with an advisor box stays open, and like the copy check (Formulas 30, .496108) they make the first generator's stream depend on running time. When the clip does not play (Video Playback On 0x47facc off, the main window minimized 0x48005c, a pop-up movie open, another dialog's advisor box open, or its file missing; 0x454851, 0x4542ec, 0x453d2e), a still picture of the speaker (frame record 0x48423c + 16 × speaker, 0x4546ad) shows with the transcript. Only an advisor box's window picks idle clips: the idle loop runs the pick 0x42aaa3 only when the window it serves is the advisor box window 0x4a75f8 (0x453a21), which 0x4542ec sets when it opens the box's video (0x45438d) and which goes back to -1 when that window closes (0x453b75; it starts as -1). A pop-up clip and the opening movie play in the other video window 0x4a75fc (0x454013), so they never pick an idle clip and draw no random number there. Nothing else the intro’s message loops run (0x454266, and the message loop at 0x454444) draws from the first generator either: the copy check needs turn 20 (Formulas 30, .496108), and the turn counter is 0 until a game is set up; the music pick needs a music mode, which is first set, to title music, after the intro (Assets: audio, Music); no network message can be waiting, as the message handler is registered only by ResetVariables after the intro; and before a game runs the main window carries out only commands 990 to 994 (F37.1), of which only F10 (990, the debug log) has a key, and it draws nothing. Some clips play as a pop-up with no dialog (0x454402): the turn-1 greeting (3), research keep-studying (15), the black market farewell (Skirineen 6) and Oolan's farewell (Oolan 3). Such a pop-up gets a new window centered on the screen (0x454013 passes popup 0 for x −1), drawn at twice its size when it is narrower than 150 px, the screen is wider than 1000 px and Use Enlarged Talking Heads is on (0x453e92), with the clip's transcript as its caption; the game waits in its message loop until the clip ends, a key is pressed or the left mouse button is clicked (0x4411fb; the key or click still acts as usual). When the clip plays to its own end (the window closes, 0x453a85-0x453a8e, and the wait stops at 0x454460), and also when the pop-up does not open (Video Playback off, the window minimized, the file missing, an advisor box movie open), the wait flag 0x47fa8c stays set, so the next key press or left click closes whatever pop-up or advisor box movie is showing then, until a still screen (0x43ca91) or the end of the intro clears the flag. If the idle clip the advisor box turns to has no file, the box's window is destroyed and stays empty, with no still (0x4539a6, 0x453d2e). In the tutorial the research dialog's box shows the still (0x45acfa) and situation 14 is not played.

[.277347] Diplomacy clips (35–38) use a least-played rule: each clip has a play count (clip table word +0), raised on every machine each time a diplomacy clip message is shown there, before the recipient test, so also when the local player is not a recipient and sees nothing (0x42ad9d, 0x42adb2), and the pick starts at a random clip in the range and takes the first one whose count is the lowest in the range (0x42aa11). A computer player picks the message type by its own odds (0x415727). Elimination clips (29): each advisor race has one clip per eliminated race, in race order, and its own slot repeats another clip. The ChCh-t list is out of order: a Cyth elimination plays "Good-bye Chcht! Good-bye!", a Re'Lu elimination "Say farewell to the Tarth!" and a Tarth elimination "The Re'Lu flee!"; no ChCh-t clip names the Cyth.

#### [.113442] Skirineen trader (SK)

<!-- table .113464 rows .113465 .113487 .113517 .113550 .113583 .113627 .113655 .113696 .113736 .113778 .113818 .113857 .113891 -->
| # | Situation | Files |
| --- | --- | --- |
| 0 | Idle loop | MISC SIDLEA–E |
| 1 | Window opening | MISC SHEADA |
| 2 | Window closing | MISC STAILA |
| 3 | Greeting (open for business) | SHLLOA–D |
| 4 | Services intro | SHLLOD |
| 5 | Market chatter (arriving) | SMRKTA–L |
| 6 | Market chatter (leaving) | SMRKTM–W, SHIREQ, SHIRES, SHIREV, SHIREX, SMRKTX |
| 7 | Hiring units (lower price) | SHIREA, SHIREC, SHIRED, SHIREF, SHIREI, SHIREL |
| 8 | Hiring units (good deal) | SHIREQ, SHIRES, SHIREV, SHIREX |
| 9 | Choosing a landing site | SDUTYA–F |
| 10 | Landing confirmed | SDUTYG–L |
| 11 | Commando strike damage report | SSSSSA–C |

[.278074] Skirineen clips (Exe; answers GAP-26). Situation 3 plays when the black market opens by itself and after its Advice button (0x45dec3, 0x45de84); 7 when you open the market yourself (0x45df06), when the Skirineen technology dialog (10250, Purchase Technology) opens (0x42777d, also when nothing is offered and the dialog is ended before it is shown, so the clip pick's draw is made then too, 0x427804) and after its help pages (0x427824); 0 after each purchase button once its dialog or box has closed (0x45dd65), also when Purchase Information opens no picker because the colony has fewer than 25 credits ("Insufficient Funds") or no territory is left to report on ("No Valid Targets") (0x45de55-0x45de7d); 6 one time in 3 as a pop-up when the market closes (0x42b4a2, 0x4359f3); 9 one time in 5 when the landing-site dialog for a hired unit opens, even when no territory may take the unit and the dialog closes at once (0x427181, draw at 0x4271c6); 10 one time in 5 when the site is confirmed (0x427211, draw at 0x42722b); both play in the black market dialog (Choose Your Poison 13000, window 0x57f638), since the landing dialog has no advisor box. Situations 1, 2, 4, 5, 8 and 11 are never played, so the SMRKTA–L greetings and the SSSSS commando damage reports are never heard. The ranges follow clip-table order, which is why 6 and 7 hold the clips listed.

#### [.113937] Oolan the narrator (NA)

<!-- table .113961 rows .113962 .113986 .114054 .114140 .114209 .114282 .114338 .114376 .114415 .114464 .114506 .114561 .114615 .114657 .114702 .114744 .114791 .114850 .114892 .114947 .114993 .115050 -->
| Code | Used for | Files |
| --- | --- | --- |
| PRE | Tutorial start: choosing race and landing territory | NPREA–C |
| ONE | Tutorial part 1: winning, first settlement, putting colonists to work | NONEA–I, NONEM–S |
| TWO | Tutorial part 2: Colonizer missions, ending the turn | NTWOA–M |
| THRE | Tutorial part 3: messages from rivals, colony progress | NTHREA–G |
| FOUR | Tutorial part 4: research and wrap-up | NFOURA–I |
| TIE | Tutorial helper lines | NTIEA–K |
| OPEN | Advice session opens | NOPENA–F |
| LOOP | Advice session: anything else? | NLOOPA–C |
| EXIT | Advice session farewell | NEXITA–H |
| CATA | Advice topic: game controls and tips | NCATAA–L |
| SCOL | Advice topic: colonists and terrain | NSCOLA–F |
| SRES | Advice topic: resources | NSRESA–L |
| STEC | Advice topic: technologies | NSTECA–H |
| SBLD | Advice topic: buildings | NSBLDA–L |
| SMIL | Advice topic: military units | NSMILA–I |
| SCOM | Advice topic: battle orders and missions | NSCOMA–K |
| SRAC | Advice topic: the races | NSRACA–I |
| SGLO | Advice topic: shipping and diplomacy | NSGLOA–D |
| SSHA | Advice topic: the Skirineen | NSSHAA–C |
| SESP | Advice topic: espionage and satellites | NSESPA–B (NSESPC.SMK is on disk, but no clip names it) |
| SSTR | Advice topic: strategy | NSSTRA–E |

[.115091] Narrator idle loops are MISC NIDLEA–E. Tutorial clips are named by the tutorial records 0x499c3c (0x44d2cf), advice-topic clips by the entries of the help tree 0x47d9a0 (0x43b4d7), which also name the 12 paintings of group 015. The topics “Unit Orders and Missions” and “Diplomacy” both name clip 1365, NCATAG (0x47f082, 0x47f09e), whose words are about missions and combat orders. No record of either names NONED, NONEE, NONEI, NTWOI, NTHRED, NFOURC–F, NTIEA, NTIEE, NCATAH, NCATAI, NSTECF, NSTECH, NSCOMD, NSCOME, NSGLOA and NSSHAC: only Show Video (0x42b5d8) plays them.

[.278820] Oolan's clips by situation (Exe; answers GAP-26): 2 (NOPEN) plays when an advice topic whose clip number is the first NOPEN clip opens, any other topic plays its own fixed clip (topic record word +6, 0x43b69b); 3 (NEXIT) one time in 3 as a pop-up after the help screen opened by the Help toolbar button closes (0x435a8b); Help > Contents (F1, command 900, F37.1) opens the same screen without it; 1 (NLOOP) one idle loop in 10 (above); 4 and 5 (head and tail) are never played.

#### [.115326] Shared movies (MISC)

<!-- table .115347 rows .115348 .115366 .115492 .115540 .115648 .115768 .115819 -->
| Files | Used for |
| --- | --- |
| INTRO1H/L, INTRO2H/L | Opening movie in two parts; H = high resolution, L = low resolution, chosen by the video size setting |
| START | Plays in the Approaching Gallius IV box while the world is built for a new or loaded game (Exe, 0x457bce); not in the tutorial or with Video Playback off (UI U11.4) |
| RACE_CH, RACE_CY, RACE_HU, RACE_MA, RACE_RE, RACE_TA, RACE_UV | Race showcase on the race-selection screen (0x45b95f, table 0x4af1b4; not in the tutorial, with Video Playback off, or when the clip cannot be opened: then the race’s still picture shows instead, 0x45b989-0x45b9ce); also played as a pop-up in Select Your Landing Site, each time a player's turn to pick comes, that player's race (0x45c6c7, its own copy of the table at 0x4af2b0) |
| CVICTH/L, HVICTH/L, MVICTH/L, RVICTH/L, TVICTH/L, UVICTH/L, YVICTH/L | Victory movie per race, high and low resolution |
| DEFEATH/L | Defeat movie, high and low resolution |
| <letter>HEADA, <letter>IDLEA–E, <letter>TAILA | Idle loop of the advisor window for each race (C, H, M, R, T, U, Y), the Skirineen (S) and the narrator (N). The opening (HEADA) and closing (TAILA) clips have no part in the game: their pickers 0x42ab60 and 0x42abab have no caller, so only Show Video (0x42b5d8) can play them (not the narrator’s two, whose files are not in the game folder) |

### [.122976] Assets: audio

[.122990] Audio folder: C:\Users\thest\Desktop\Deadlock Audio. No extraction needed. It holds sfx/ (107 sound effects, the original WAV files: 8-bit mono, 11025 Hz), music/ (28 tracks converted losslessly from the game's headerless RAW files to WAV), other/deadsong.wav, README.md and audio.json. audio.json is the machine-readable version of this section (sound numbers, triggers, variants, ambience lists, music rules). All files play in a browser as they are.

[.123498] The game plays sound through the Miles sound library (WAIL32.DLL). Video clips carry their own sound (see Assets: Videos) (WAIL32.DLL loaded at 0x44e1db; clips play through SMACKW32.DLL, 0x45458f, opened at 0x453dcc).

### [.123621] How sounds are played

[.123644] - Sound numbers. The game refers to sounds by number 0–87 through a table of file names (code map below). Some numbers share a file. When the file of a sound cannot be read (missing or unreadable WAV), Sound Effects On (0x47fad4) is switched off (0x44ea92-0x44eaa2): no effect or ambience sound starts after that, and the setting stays off, and is saved so in DEADLOCK.PRF, until the player switches it on again (F37.10).

[.123776] - Channels. Up to 8 channels are opened (Exe, 0x44eb29). Channel 0 plays music; sound effects and ambience use channels 1 to the number opened less 2, so 1–6 when all 8 open (0x44e89d-0x44e8b6; with fewer open, fewer effect channels are used and the last channel opened is never used), taking an idle one that last held the same sound, then an unused one, then any other idle one (0x44e885). When all of them are playing, the new sound is not played; nothing playing is cut off (except by a Juggernaut loop's stop, Battle sounds). While a video plays or the game window is inactive, every playing sample, the music included, is stopped and none start; they resume when the pause ends (0x44f44a, 0x44f4b7; UI U11.1).

[.123867] - Pitch. Battle sounds and the settlement ambience sounds play at a random 85–114% of normal speed (85 + a first-generator draw modulo 30, made on every call even when the sound then does not start, Formulas 30; 0x44edba, 0x44ede2, and 0x45290f for the Juggernaut loop), so repeats sound slightly different; the playback rate is that percentage of 11,025 Hz (0x44ed55). The defense test-fire in the settlement view (frt1, 0x44eda3) plays at normal speed.

[.123968] - Pan. Battle sounds are panned by where the source is on the battle screen (its sprite's window x, +0xe; a shot or mind hit instead by its hit effect's own position, x ÷ 256 plus the first word of the effect's frame list, which is the hit unit's cell point, 0x4526d7-0x4526ec; a building hit (0x452ab9) or an explosion (0x45254c, at 0x4525c4) reads its new effect sprite's +0xe before that sprite is ever drawn: nothing sets it then (0x421790, 0x451c64 and 0x4213ef do not write it, only the draw 0x421569 does), and every slot is cleared when freed (0x421363) and all at once by 0x4216fb, so it is 0 and the pan is (0 - the left edge) x 128 / the view width, a small negative value wherever the building or the explosion stands): pan = (x − the view's left edge 0x477edc) × 128 ÷ the view width 0x477ee4, rounded toward zero (0x452074), 0 at the left edge to 127 at the right; the value is not kept to 0–127 and goes to the driver as it is (0x44ec58, 0x44ee3e), so a source at or right of the right edge gives 128 or more and one 5 or more pixels left of a 600-pixel view a negative pan. Other sounds play centered, except the settlement ambience (.125716).

[.124095] - Volume. Every sound is scaled by the player's sound volume setting (0x47fb40, 0–127): its volume is the setting × the sound's volume percentage ÷ 100, rounded toward zero, and never more than the setting, so a percentage above 100 plays no louder (0x44ed1a-0x44ed42; battle sounds and one-shot ambience sounds start at 100, looping ambience sounds at 0, and the ambience fades set the volume by the same rule, 0x44f179-0x44f1b3, 0x44f23d-0x44f277).

[.124164] - Random variants. Three sound numbers pick a random file each time their file is loaded into a channel (0x44e95a), with the first generator: hit, sound 24 (a draw modulo 100; when it is 0, 328 of the 32,768 draws, eye_a–eye_c, else hit_a–hit_i; a second draw modulo 3 or 9 then gives the letter), death, sound 25 (die_a–die_m, a draw modulo 13) and building explosion, sound 31 (bldg_a–bldg_g, a draw modulo 7). A channel that last held the same sound is taken first and keeps its file (0x44ecd4-0x44ecef), so the sound then plays the same file again with no draw.

### [.124346] Battle sounds

<!-- table .124360 rows .124361 .124376 .124820 .124898 .124999 .125096 .125187 .125236 .125263 .125317 .125369 .125423 .125594 .266780 -->
| Event | Sound |
| --- | --- |
| A unit fires | One sound per unit type (sound number = unit type − 1, 0x452361-0x452366; file table 0x4a0280), only in a watched replay (0x42ebaa, 0x42ec18): Laser Squad inf1, SAM Trooper inf2, Battle Trooper inf3, Assault Trooper inf4, Laser/Fusion/Disruptor/Holocaust Cannon art1–art4, Turbo Wing Fighter air1, Starflare Bomber air2, Supernova Spyjet air3, Sea Transport shp1, Shockwave Dreadnought shp2, Shockwave Carrier shp3, Command Corps gen1 (not when it uses Mind Blast or Mind Control, which have their own sounds, 0x42ebfe, 0x42ec10), Laser/Energy/Anti Matter Defense frt1–frt3, Militia mil1, Scout sct1, Colonizer col1. The table also gives the three warheads dpe1, but a warhead fires no shot: while it flies its target counts as out of range (0x42d98d, 0x42eb1b-0x42eb2d), and on arrival it explodes (0x42d839) |
| Shot hits infantry or Command Corps (0x4526aa-0x4526bc) | hit_a–hit_i at random (1% eye_a–eye_c) (0x44e95a) |
| Shot hits any other unit | tankhitr if the shooter is infantry or Command Corps, otherwise tankhitt (0x4526c3-0x4526d2) |
| Shot hits a building | bldghitr if the shooter is infantry or Command Corps, otherwise bldghitt (0x452b0c-0x452b45) |
| Unit destroyed: infantry (Militia included), Sea Transport, Command Corps, Scout or Colonizer (0x452b50, by unit class; for this row and the next two: no explosion and no death sound when the unit was killed by a Mind Blast or a Mind Control hit (0x42ec59, 0x42ed07 pass 1 as the second argument), nor when no explosion sprite can be made or the unit has no sprite (0x452c03-0x452c25); its smoke and destroyed state still follow, except for a unit with no sprite: then its explosion sprite (when one is due) and its smoke sprite are still made but stay where the sprite maker puts them, at pixel x = the unit's column and y = its row (positions are kept times 256), near the top left corner of the battle picture, at depth 1 with no variable set, and the unit gets no destroyed state, 0x452c1b-0x452cbe; a battle unit has no sprite when the replayed battle has more than 149 units: the replay set-up empties the sprite list, 150 records of which at most 149 are in use, and gives the units their sprites in list order, 0x4216fb, 0x421288, 0x452d33, and nothing keeps a battle below that, since a move into a territory not the mover’s own has no room test, 0x422886, and the stack limits are applied only after the battles, 0x42351d) | die_a–die_m at random |
| Unit destroyed: artillery, aircraft or warship (Shockwave Dreadnought, Shockwave Carrier) (0x452bac, 0x452bbf), or a warhead shot down before it explodes (0x42d069-0x42d089) | tankdie |
| Warhead explodes (0x42d83f, 0x42d06e, 0x452bd0) | missle |
| An explosion in the battle view (0x45254c, Combat Report replay only): a building destroyed in a land battle, one at each third-square point of its ground, (3 × size − 1)² of them, for power plants and the Art Complex (family 3) (3 × size + 3)² (0x42d137); a destroyed fortification unit (Laser, Energy, Anti Matter Defense), the same for its building after its own death sound (0x42cf85), its size read from the building table at the unit type (19 to 21, which are Collective Tech Lab, Cultural Center and Museum, all of size 1 like the three defense buildings, 0x42d0cc); a warhead detonating, 3 × 3 (0x42d7ae). Each explosion whose sprite is made tries to start the sound (when no sprite slot is free, at most 149 sprites, the explosion is not shown and makes no draw and no sound, 0x452582-0x452586); with at most six effects playing (Channels) most are not played | bldg_a–bldg_g at random |
| Mind Blast fired (the Cyth with Standard racial abilities; 0x42ebf4, 0x452730) / hits (0x452675-0x45267d) | mindblas / mindblah |
| Mind Control cast (the Re'Lu with Standard racial abilities; 0x42ec06, 0x45279f) / hits (0x452684-0x45268c) | mindcons / mindconh |
| A battle replay starts (0x452e86, its only caller: the Combat Report's replay and its Replay, Previous and Next; never while the turn's battles are fought) | Battle cries (0x452815): one for each unit in the battle that Berserk applies to (infantry on the Berserk order of a race whose working race table row 27 is not 0, the Humans with Standard racial abilities; 0x452828, F11.1), so no Berserk unit means no cries. All of them play the same cry, picked once with two first-generator draws made even when no unit is Berserk: berz_a–berz_e by a draw modulo 5, and berz_f–berz_j instead when a second draw modulo 50 is 0 (656 of the 32,768 draws, about 2%), centered, each at random pitch |
| A Juggernaut attacks a building | While a Juggernaut heads for its building target and is not yet next to it (F20.2): a looping engine sound, jugg_a–jugg_c at random, pitch 85–114%, placed by its position; at most two loops play at once (0x45287b; none for a Juggernaut with no sprite, 0x45288c). While the Juggernaut holds one of the two loop slots, each later call only re-pans that loop's channel (0x44ee3e, 0x4528a0-0x4528e7), so a loop that has run its 99 plays is not started again and the Juggernaut keeps its slot, silent, until the loop is stopped; a loop that does not start (Sound Effects off, sound paused, no free channel) leaves the slot free, and the start is tried again on the next call (Formulas 30). The loop plays at most 99 times (0x44ee28-0x44ee31) and stops when the Juggernaut's hit on the building is shown (below), leaves the field or dies (0x452995), or when End Battle is pressed or the report is closed (0x4529e9, from 0x453040 and 0x452f5d). A Mind Control does not stop it: the call meant for that never runs, because it tests the unit that used Mind Control, always a Command Corps, and not the Juggernaut it took (0x42ec71-0x42ec7c); the stop ends the channel the loop was started on without checking that the loop still plays there (0x4529a3, 0x4529c9), so when the loop has already ended and the channel has gone to another effect, that effect is cut off. Each hit on the building comes after the Juggernaut's own 2 damage (0x42d6a4 before 0x42d6b7) and, while the Juggernaut is still alive, shows a small effect (group 140) at the Juggernaut's cell; then, when the Juggernaut has a sprite, the loop stops and bldghitt plays at random pitch (0x452a38). So the hit that destroys the Juggernaut shows neither (its death stops the loop, 0x452d26), and when no effect sprite can be made (149 sprites, 0x452a62) or the Juggernaut has no sprite (0x452a76; the effect then shows at depth 30001) no bldghitt plays and the loop goes on |
| Settlement view: a defense building test-fires | frt1 for all three defenses (Laser, Energy and Anti Matter), and the bird sounds stop (animation script 0x4adeca, opcode 11 at 0x421da0). Each defense's idle animation keeps turning its turret toward random directions or pausing; 1 in 32 of its choices instead turns it to one fixed direction and fires 1–5 shots, then it waits and carries on |

### [.125696] Settlement ambience

[.125716] While a settlement is shown, three ambience slots run at once. Each slot picks a random entry from the active list of 32. An entry is either a sound or 6 seconds of silence. Looping sounds (birds, traffic 1 and 3, people, industry) start silent, fade up 4% per update to full volume, hold for 2–6 seconds, then fade out 4% per update and stop; the others play once. When a sound has ended (a looping one after its fade-out) the slot waits 1–3 seconds (1,000 ms + a first-generator draw modulo 2,000) before it draws again (0x44f098). Each sound is placed at random left, center or right (pan 32, 64 or 95 by a draw modulo 3, 0x44f2d5-0x44f301). A sound that does not start (Sound Effects off, no sound library or driver, every effect channel busy) leaves its slot ready, so the slot draws a new entry on the next update (0x44f32b-0x44f33e; Formulas 30). The slots are updated in order, and when a slot starts a sound, every later slot whose last sound was on the channel just taken is made ready at once, whatever it was waiting for, so a later slot still in its 1–3 second wait, in its 6 seconds of silence or whose sound has just ended draws a new entry in the same update (0x44f386-0x44f3a6).

[.126113] The list is chosen only when the settlement view opens on another territory than the one the settlement or battle view showed last (the territory 0x577f7c, compared at 0x44b31a-0x44b329 before the start 0x44f431 at 0x44b338) and at each end of turn while the settlement view is shown (0x44213c). On a return to the same territory the slots, stopped when the view was left (0x44f3c6 at 0x424e6d, 0x424e92), draw again from the list chosen before, even when the buildings have changed since. Which list is chosen depends on the settlement: the number of buildings counts every building in the territory's 36 building slots, unfinished ones and every family included (0x44effa); only list 4's condition on families 2–4 needs a finished building (0x44f016):

<!-- table .126161 rows .126162 .126197 .126261 .126376 .126511 -->
| List | When | Contents (out of 32) |
| --- | --- | --- |
| 1 | Fewer than 3 buildings | 16 silence, birds_1 ×8, birds_2 ×8 |
| 2 | 3–4 buildings | 8 silence, birds_1 ×4, birds_2 ×4, traf_1 ×4, traf_3 ×4, people_1 ×4, people_2 ×2, people_6 ×2 |
| 3 | 5 or more buildings | 13 silence, traf_1 ×4, traf_2 ×2, traf_3 ×3, people_1 ×2, people_2 ×2, people_3 ×2, people_6 ×2, indust_9 ×2 |
| 4 | 8 or more buildings and at least one finished mine, power plant, Art Complex or factory (families 2, 3 and 4; 0x44efd4) | 7 silence, traf_1 ×4, traf_2, traf_3 ×3, people_1 ×2, people_2 ×2, people_3 ×2, people_6, people_8, indust_1–indust_8 once each, indust_9 |

[.126730] (The truck and construction sounds are in the sound table but in no list.) (file table 0x4a0280 entries 58-60, 69-73, 75 and 76; none in the ambience lists 0x4a04c0)

### [.126820] Music

<!-- table .126826 rows .126827 .126848 .126918 .127114 -->
| Mode | When | Tracks |
| --- | --- | --- |
| Title | Title and menu screens (0x4430a3 to 0x4417a5): the mode is set before each run of the setup, which opens with the start menu (except in a game launched from Mplayer or TEN, 0x43de20-0x43de85): at start-up and again after every game that goes back to the menu, whose end stops the music first (0x440fd0, in 0x440fac called at 0x443423; the jump back at 0x443455), so each time a new title track starts | TITLE1–4 at random (0x44f662-0x44f66a) (22050 Hz stereo, 0x44ef40) |
| Game | During play | The human player's race theme: 60% track 1, 30% track 2, 10% track 3 (0x44f66f-0x44f69b; on each machine its own player). After a track ends the game waits 0–75 seconds (a random multiple of 15) before the next (0x44f62f-0x44f645) (11025 Hz mono, 0x44ef63) |
| Combat | During a battle replay (0x452e86 → 0x44f557, its only call: the Combat Report's replay and each Replay, Previous and Next; never while the turn's battles are fought) | COMBAT1–3 at random (11025 Hz mono), a new track for every replay, Replay, Previous and Next included, since each start ends the track playing (0x44f592) and sets the mode again (0x44f557); race music resumes when the replay ends (0x452f5a → 0x44f52c) |

[.127218] Race theme files: ChCh-t _CHCHT_1–3, Cyth CYTH_1–3, Human HUMAN_1–3, Maug MAUG_1–3, Re'Lu RE_LU_1–3, Tarth TARTH_1–3, Uva Mosk UVAMOSK1–3 (music file table 0x4a0438, entries 0-20).

[.728136] A music file that cannot be opened switches Background Music On (0x47fad0) off (0x44efaf-0x44efba, in the track start 0x44ef0a): no track starts or is fed after that, and the setting stays off, and is saved so in DEADLOCK.PRF, until the player switches it on again (F37.10).

[.736495] The next track is chosen on the sound tick (0x44f5a3) when Background Music On is on, a mode is set, sound is not paused and channel 0's sample has ended; with no sample handle on channel 0 (no sound library, or no wave device opened) the end test is skipped, so a track is started, and its file opened again, on every sound tick once the wait has passed (in game mode a track and a wait in turn; the draws are in Formulas 30). The wait test compares timeGetTime (milliseconds since Windows started) with the wait end as signed numbers (0x44f64a-0x44f650), and each mode start sets the wait end to 0 (0x44f550, 0x44f572, 0x44f58c): while Windows has been running between 2^31 and 2^32 milliseconds (about 24.9 to 49.7 days) the time reads as negative and no title, game or combat track starts until the counter wraps (race music already going when that time begins goes on, its own wait end being negative too, until a replay sets the wait end to 0), and a wait end summed past 2^31 − 1 (0x44f643) reads as negative, so that wait is skipped.

[.859558] How a track ends (WAIL32.DLL read from its exports, session 184). The feed (0x44e6e2) hands each piece of the file to the sound library with the byte count of the read, not tested (0x44e730, 0x44e7f2, 0x44e7be-0x44e7d2), and at the end of the file the read gives 0 bytes. The library marks a buffer handed over with 0 bytes as the last one and starts nothing on it (0x2000a516-0x2000a569); when the buffer playing runs out and the other one is so marked, it reports the sample ended (0x200111a2-0x200111c2), so the track ends once its last bytes have played, and the next sound tick moves on. A music file whose first read gives 0 bytes ends at once, since the track start leaves the sample reported as ended (AIL_init_sample at 0x44ef31; 0x20009e27). A read that fails gives −1, not 0 (0x4628b4-0x4628b9): that buffer plays nothing, because its end then lies one byte before its start and every mixing routine (table 0x2000fb94) stops at once, and the track goes on with the next buffer.

### [.127357] Files the game never plays

[.127385] - constr_6.wav: its slot in the sound table points to dpe1 instead (entry 74, 0x4a03a8, holds 0x4a0783; that the slot was meant for constr_6 is inferred from its place between constr_5 and constr_7).

[.127452] - constr_1–5, 7, 8 and truck_1–3: in the sound table, but no code plays them. Every sound the code plays is a fixed number, the firing unit's type less one (sounds 0–23, Colonizer col1 included), a building hit (29 for a shot from infantry or Command Corps, else 30; 0x452b31, 0x452b45), a Juggernaut hitting its building (49, 0x452aa1), a Mind Blast or Mind Control cast (32 or 33; 0x452730, 0x45279f), a hit sound (24, 26, 27, 34 or 35), a death sound by class (25, 28, 31 or 50), a battle cry (36–45), a Juggernaut loop (46–48) or an ambience list entry, and the one routine that takes sound numbers as arguments (0x44ee6f) is never called.

[.127619] - DEADSONG.WAV: a 221-second song (22050 Hz, 16-bit, mono). Nothing in DEADLOCK.exe refers to it: the name is nowhere in the exe, neither in the sound table (0x4a0280) nor in the music table (0x4a0438), and the exe contains no CD audio call. From the files, not from the code: the GOG release installs it as an ordinary file in the game folder, and README.TXT names it as a file on the CD; the game folder holds no CD image or CD audio track.

### [.127773] Audio code map

<!-- table .127788 rows .127789 .127809 .127872 .127926 .128021 .128107 .128173 .128225 .128298 .128358 .128414 -->
| Address | Contents |
| --- | --- |
| 0x4a0280 | Sound file table, 88 entries (sound number → file) |
| 0x4a03e0 | Per-sound flag: loop with fade (ambience) |
| 0x4a04c0, 0x4a0540, 0x4a05c0, 0x4a0640 | Ambience lists 1–4 (32 entries; −6000 = 6 s silence) |
| 0x4a0438 | Music file table, 28 entries (race × 3 + track, then titles, then combat) |
| 0x44e95a | Load a sound into a channel; picks the random variant |
| 0x44ec58 | Play a sound with volume, speed and pan |
| 0x44efd4 / 0x44f098 | Choose the ambience list / run the ambience slots |
| 0x44f5a3 / 0x44ef0a | Pick the next music track / start it |
| 0x452e86 | Battle start: combat music and battle cries |
| 0x45232f, 0x4525df, 0x452b50 | Unit fire, hit and death sounds |

## Interface, art and sound (UI doc)

### [mghqw6rscwp.94278] U11 Sound and video cues

[mghqw6rscwp.94303] What each screen and action plays. Sound effects and music go through the Miles library (rules spec chapter Assets: audio, which gives the files, variants, pitch, pan and ambience lists); video clips carry their own sound (Assets: images and video, Videos and Event messages). The interface itself is silent: no dialog, menu, button, toolbar or map click plays a sound. Every effect starts through one of four routines, none of them called from interface code: 0x44eda3 (centered, normal speed), 0x44edba (battle: panned by position, random pitch), 0x44ede2 (ambience) and 0x44ee0b (Juggernaut loop).

[mghqw6rscwp.94903] U11.1 Settings and when sound is held back.

<!-- table mghqw6rscwp.94947 rows mghqw6rscwp.94948 mghqw6rscwp.94982 mghqw6rscwp.95073 mghqw6rscwp.95201 mghqw6rscwp.95330 mghqw6rscwp.95599 mghqw6rscwp.95749 mghqw6rscwp.96064 mghqw6rscwp.101433 mghqw6rscwp.96269 -->
| Condition | Effect | Address | Ref |
| --- | --- | --- | --- |
| Sound Effects On is off | No effect or ambience sound starts; one already playing is not stopped (switching the setting off only writes it, 0x45d5bf) | 0x44ec58 (0x47fad4) | F37.10 |
| Background Music On is off | No music track starts and the music stream stops being fed, but the track playing is not ended (switching the setting off only writes it, 0x45d5cb) | 0x44f5a3, 0x44e6e2 (0x47fad0) | F37.10 |
| Volume settings | Effects play at the sound volume (0x47fb40), music at the music volume (0x47fb3c) | 0x44ec58 (effects), 0x44e6e2 (music: set on channel 0 each time a stream buffer is fed, 0x44e7ac-0x44e7b8) | F37.10 |
| A video is playing (movie window 0x4a75fc or advisor box 0x4a75f8) | Every playing sample is stopped, the music on channel 0 included (0x44f44a), no new effect or music track starts and the music stream is not fed; when the last reason ends every stopped sample resumes (0x44f4b7). The video reason is added only while sound is not already paused (0x44e80f), so a video that starts during another pause does not hold sound: when that reason ends, sound resumes until the next tick pauses it again for the video | 0x44e7fa (run by the game timer and the draw loops) → 0x44f44a reason 1 / 0x44f4b7 | U8.2 |
| The game window loses focus | The same pause, reason 2; on reactivation the window is redrawn and sound resumes | 0x4444f4 (main window 0x4452b6) | U2 |
| Mplayer voice chat (MPLAYER launch, 0x4b4cac, and a digital driver opened: Mpsound.dll is loaded, 0x41138a, its MPSInitDigital_Miles gets the last channel opened, the one effects never use, and push-to-talk is on, 0x4a04a8 = 1, only when MPSInitRecorder returns 0; 0x44e562-0x44e5c4. The result of 0x41138a is not tested: when Mpsound.dll is missing, after the 'Mpsound.dll not found' box the start still calls both functions through empty pointers, address 0, 0x44e5b1, 0x44e5ba; a function missing from Mpsound.dll gives its own "Warning" box "Unable to load function <name> from Mpsound.dll" and an empty pointer (0x41122c), yet the library still counts as loaded (the Mpsound.dll of the GOG folder exports no MPSInitDigital_Miles, MPSInitMusic_Miles or MPSRegisterNotification, and MPSInitMusic_Mpath only under a decorated name, so there these look-ups fail and the start calls the first one at address 0, 0x44e5b1; read from the file, not run), so when MPSInit alone is missing it is called through address 0, 0x4113ad; at the program's exit the sound close (0x44e5d3, call at 0x44e605) closes the library (0x4113e0) when its use count 0x4705e4 is 1 by calling MPSDestroy with no test (0x4113ec) before FreeLibrary, so a missing MPSDestroy is called through address 0 too) | Pressing Scroll Lock (down, and pressed since the previous poll) while not recording and with neither the movie window nor the advisor box open (0x454219, 0x454234) pauses game sound (reason 4) and then starts the voice recorder (MPSStartRecorder); releasing it stops the recorder (MPSStopRecorder), and sound resumes at the first poll at which the library says it can play sound now (MPSCanPlaySoundNow); whenever it says it cannot, game sound is paused. While it says it cannot, a pause (0x44f44a) only marks sound paused, without keeping its reason or stopping any sample, and a resume (0x44f4b7) does nothing: a pause given then (the window losing focus, a video) ends at the next tick once the library can play again (0x44e7fa resumes reason 1 on every tick with no video while sound is paused), and a window reactivation then leaves reason 2 set, so game sound stays paused until the window loses focus and is reactivated again | 0x44e60c (polled from 0x44e873) | U3 |
| Video Playback On is off | The advisor box shows the advisor's still (0x4546ad) with the transcript; movies inside dialogs (race showcase, START) do not play; nor do the pop-up clips, the intro and the victory or defeat movie | 0x4542ec, 0x4540fe, 0x454013, 0x453cbc, 0x453d2e (0x47facc) | F37.10, U10.1 |
| The main window is minimized (0x48005c = 1, set by the size handler 0x44455b) | No movie starts and playing movies stop advancing; the advisor box shows the still (see the paragraph at the end of U11) | 0x453cbc, 0x453d2e, 0x454013, 0x4540fe, 0x453aab | U2 |
| Channels | Up to 8 channels are opened at start-up (0x44eb29). Channel 0 plays music; effects and ambience use channels 1 to the number opened less 2, so 1–6 when all 8 open (with fewer open, fewer effect channels, and the last channel opened is never used): an idle one that last held the same sound, then an unused one, then any other idle one. When all of them are busy the new sound is not played; nothing playing is cut off | 0x44e885, 0x44ec58 | Assets: audio |

[mghqw6rscwp.159591] Sound library set-up (session 52). Until the sound library is loaded, every AIL pointer (table from 0x4a01e0) points to a stub that returns 0 (0x44e130, 0x44e133, 0x44e13c, 0x44e145, 0x44e14e, one per argument count), so with no sound nothing is called. The start (0x44e1db) calls _AIL_startup (0x44e491) and opens the digital driver with the first wave format that works, in this order: 22,050 Hz 16-bit stereo, 11,025 Hz 8-bit stereo, 22,050 Hz 16-bit mono, 11,025 Hz 8-bit mono (only this last try shows the error box of a failed open, 0x44eb29); when all four fail it calls _AIL_set_preference(15, 1) and tries the same four again (0x44e497-0x44e560). After the digital driver opens (0x44e567), three sample buffers are allocated (0x44e157): each AIL_minimum_sample_buffer_size(driver, 11,025 Hz, format 0) bytes, at least 16,384 (size 0x57e134; buffers 0x57e138, 0x57e13c, 0x57e144). They are freed when sound shuts down (0x44e1b2, from 0x44e5e5).

[mghqw6rscwp.96596] U11.2 Music by screen (mode 0x4a04b4; next track chosen by 0x44f5a3 on the sound tick 0x44e87c).

<!-- table mghqw6rscwp.96693 rows mghqw6rscwp.96694 mghqw6rscwp.96723 mghqw6rscwp.96835 mghqw6rscwp.96910 mghqw6rscwp.97067 mghqw6rscwp.97154 -->
| Screen | Music | Set by | Ref |
| --- | --- | --- | --- |
| Title and start menus | Title (mode 1): TITLE1–4 | 0x44f579 at start-up after the intro videos (0x4430a3), and again before the start menu after every game that goes back to it (the jump back at 0x443455), after the game’s end has stopped the music (0x440fd0, called at 0x443423), so each time a new title track starts at random | U1.1 |
| Select Your Race | none (music stopped first) | 0x44f592 at 0x4417a5 | U1.3 |
| World map, settlement view, dialogs | Race theme (mode 2) | 0x44f52c when a game starts or loads (0x443174) and when a battle report closes (0x452f8e); a load during play does not come here, so when the save has other world settings, whose load stops the music (0x438720), there is none until a battle report closes; when the race theme is already the mode it does nothing, so the track playing goes on (0x44f52f), else it stops the music (0x44f592) and sets mode 2 | U1.4 |
| Battle screen | Combat (mode 3): COMBAT1–3 | 0x44f557 at battle start (0x452f4a), so at each Replay, Previous and Next too: it ends the track playing (0x44f592) and sets the mode again, and the next sound tick starts a new combat track at random | U9.1 |
| Program exit | stopped | 0x44f592 at 0x440fd0 | U1.5 |

[mghqw6rscwp.97206] U11.3 Sound effects by screen and action.

<!-- table mghqw6rscwp.97248 rows mghqw6rscwp.97249 mghqw6rscwp.97301 mghqw6rscwp.97594 mghqw6rscwp.97776 mghqw6rscwp.97888 mghqw6rscwp.97918 mghqw6rscwp.98019 mghqw6rscwp.98098 mghqw6rscwp.98193 mghqw6rscwp.98353 mghqw6rscwp.98447 mghqw6rscwp.98535 mghqw6rscwp.98630 mghqw6rscwp.98730 mghqw6rscwp.98824 -->
| Screen | Action | Sound (number file) | Address | Ref |
| --- | --- | --- | --- | --- |
| Settlement view | View shown | Three ambience slots from the list for the settlement's size | 0x44f431 (stop 0x44f3c6, choose list 0x44efd4, run 0x44f098; called at 0x44213c, 0x44b338; at 0x44b338 only when the territory differs from the one shown last, 0x44b31a-0x44b329, so a return to the same settlement keeps the list chosen before); slots run each timer tick while the settlement view is shown (0x42580a) | Assets: audio, Settlement ambience |
| Settlement view | Laser, Energy or Anti Matter Defense test-fires in its idle animation | 18 frt1, centered; birds 53 and 54 stopped | opcode 11 at 0x421da0 (0x44eda3, 0x44f6c5) | U5.2 |
| Settlement view | View left (world view, battle) | Ambience slots stopped | 0x44f3c6 at 0x424e6d, 0x424e92 | U9.2 |
| World map | any | none | — | U4 |
| Battle | Battle starts | Battle cries 36–45 (one per Berserk unit) | 0x452815 (0x45286a) | U9.1, F11.1 |
| Battle | A unit fires | Unit type − 1 (sounds 0–23) | 0x45232f (0x452366) | U9.3 |
| Battle | Mind Blast / Mind Control cast | 32 mindblas / 33 mindcons | 0x452730 / 0x45279f | U9.3 |
| Battle | Shot hits | 24 hit (random variant), 26 tankhitr or 27 tankhitt | 0x4525df (0x4526f3, panned by the hit effect's own position: x ÷ 256 plus the first word of its frame list, the hit unit's cell point; the centered call at 0x4526fd runs only for an effect with no frame list, and no sound at all when the effect cannot be made, 0x45261a) | Assets: audio, Battle sounds |
| Battle | Shot hits a building | 29 bldghitr or 30 bldghitt | 0x452b31, 0x452b45 | Assets: audio |
| Battle | Explosion: building or fortification destroyed, warhead detonates | 31 bldg (random variant), one per explosion | 0x4525d1 (0x45254c from 0x42cf85, 0x42d137, 0x42d7ae) | Assets: audio |
| Battle | Unit dies | 25 die (random variant), 28 tankdie (artillery, aircraft, warships), 50 missle (warheads that detonate; a warhead destroyed any other way plays as unit type 9, an aircraft: 28 tankdie, 0x42d069-0x42d086) or 31 bldg (fortifications) | 0x452b50 (0x452c6d; none for a unit killed by a Mind Blast or a Mind Control hit, second argument 1 from 0x42ec59 and 0x42ed07, nor when no explosion sprite can be made or the unit has no sprite, 0x452c03-0x452c25) | Assets: audio |
| Battle | Juggernaut heads for a building | 46–48 jugg loop, at most two | 0x45287b (0x452943) | F20.2 |
| Battle | Juggernaut hits the building | 49 bldghitt; loop stopped | 0x452a38 (0x452aa1) | F20.2 |
| Battle | Battle report closed, or End Battle pressed (0x453040) | Juggernaut loops stopped | 0x4529e9 from 0x452f5a | U9.4 |

[mghqw6rscwp.98911] U11.4 Video clips by screen and action. Clip choice and the situation numbers are in Assets: images and video, Videos.

<!-- table mghqw6rscwp.99030 rows mghqw6rscwp.99031 mghqw6rscwp.99068 mghqw6rscwp.99198 mghqw6rscwp.99368 mghqw6rscwp.99637 mghqw6rscwp.99726 mghqw6rscwp.99871 mghqw6rscwp.100029 mghqw6rscwp.100161 mghqw6rscwp.100358 mghqw6rscwp.100518 mghqw6rscwp.100593 mghqw6rscwp.100723 mghqw6rscwp.100886 mghqw6rscwp.100968 mghqw6rscwp.101069 -->
| Screen | Action | Clip | Address | Ref |
| --- | --- | --- | --- | --- |
| Start-up | Program start | MISC INTRO1, then INTRO2 (L or H by Use Large Cinematics); skipped from MPLAYER or TEN | 0x43cb4e | U1.1 |
| Select Your Race (9800) | A race button is chosen | RACE_CH … RACE_UV in control 17 (table 0x4af1b4); not in the tutorial, otherwise the still; Select Your Landing Site (9875): each time a player's turn to pick comes, that player's race movie as a pop-up (table 0x4af2b0, 0x45c6c7 → 0x454013) | 0x45b95f → 0x4540fe | U6.1 |
| Approaching Gallius IV (9850) | World built for a new game (0x439737) or a loaded game (0x438742 in the load routine 0x438579) | MISC START.SMK in control 7; in the tutorial (0x499c20) or when it cannot play, control 7 is removed and the box keeps its size: the two-strip picture 0x484f6c (244 x 204) is shown in a StillPic window centered across the box at y 20 (0x457bea-0x457c4a, U10) | 0x457bce → 0x4540fe | U6.1 |
| Main window | Orders step of turn 1 | Race advisor STAR greeting, pop-up | 0x42b532 | U1.4 |
| Current Events | Each message shown | Race advisor clip of the message's situation (0x4364c0); idle loop after it ends | 0x4364c0, 0x454851, 0x4539a6; situation 0 after the Advice button (0x4366e5) | U8.2 |
| Research (10250) | Opened by the player / any notification of list 6 / closed | Situations 13 / 14 (1 in 10) / 15 (1 in 3, pop-up) | 0x43561d, 0x45ac91 (the dialog's init picks 13 by its lParam), 0x45b036 (only the control id is tested, 0x45af1a-0x45af38, so every notification of list 6 makes one first-generator draw, 0x45b048, also in the tutorial), 0x435672 | U6.3 |
| Research | Opened from messages 46, 47, 60, 65 or a Skirineen purchase | Situation 17 | 0x436b07, 0x436c04, 0x436c85, 0x4275ed; the init 0x45ac91 picks 17 by its lParam | U6.3 |
| Black market (13000), its Skirineen technology dialog (10250) and Purchase Arms | Opened, purchases, landing site, closed | Skirineen situations 3, 7, 0, 9/10, 6 | 0x45dec3, 0x45df06, 0x42777d, 0x45dd65, 0x427181, 0x427211, 0x42b4a2, 0x427824 (after a help page), 0x4359ac (market opened by the player) | U6.2 |
| Deadlock Help / Advice (10300) | Topic opened; help screen from the Help toolbar button closed (not Help > Contents) | Oolan: the topic's clip (0x43b69b); NEXIT 1 in 3 (0x435a8b) | 0x43b9d9 | U8.3 |
| Tutorial | Each step completed | Oolan's tutorial clips in order | 0x44d2cf → 0x454851 (0x44d32d); Repeat (id 10) plays it again (0x44d438) | T1–T7 |
| Diplomacy message received | Insult, Threaten, Brag, Complain, Custom | Sender's race, situations 35–39 | 0x42aa11, 0x42abf6, 0x42aefc | U6.2 |
| Surrender prompt | Shown; Yes; No; the Surrender command | Conquering race's advisor 22 / 23 then 30 (own advisor) / 24; own advisor 25 | 0x442929, 0x435c8f | F25.1 |
| Opponent Surrenders | Another colony leaves the game | Situation 27 | 0x441d98 | T7 |
| End of game | Messages 92–94, surrender accepted (then without a still, 0x442ae3) | Victory (33) or defeat (34) movie | 0x436d06 → 0x454473; when the movie fails, a still (0x43ca91), for 94 with the victory transcript (0x436e0f) | U1.5 |
| Show Video (10510, TOUCHE) | Show Video clicked | The selected clip of the clip table | 0x42b5d8 → 0x454402 | U6.2 |

[mghqw6rscwp.101182] Minimized window and movie captions (closed in session 41; U13). The main window's size handler (0x44455b, WM_SIZE) sets 0x48005c to 1 while the window is minimized and to 0 otherwise. While it is 1 no movie starts (0x453cbc, 0x453d2e, 0x454013, 0x4540fe) and playing movies are not advanced (0x453aab), so the advisor box shows the still. While the window is minimized the advisor box window is still created, with Video Playback On on as well as off (0x4542ec, 0x454331-0x454341), but its movie is refused (0x453d2e, at 0x453d8e before any window value is set) and the still shows as well; the empty window draws nothing over it: it erases nothing (WM_ERASEBKGND returns 1, 0x453c9b), its paint draws only when window long 8 holds a frame bitmap, which stays 0, the frame step skips it (0x453ae3), and it has no border, so the still and the dialog show through its square as if it were not there; the empty window stays the advisor box (0x4a75f8) until its dialog closes, also after the main window is restored, so that dialog's clip never starts, and while it stays the advisor box counts as open (no pop-up movie opens, 0x454031; game sound stays paused as for any open advisor box, 0x44e806). With Video Playback On off and the window not minimized no advisor box window is made, but when the same dialog already has one, its movie is closed (0x45431d) and the empty window kept (0x4543d5). A pop-up movie can carry a caption (0x453d2e, fourth argument): up to 255 characters, wrapped at spaces to the movie width less 25 px in bitmap font 0 (U10.1) and drawn in color 0xFF over every frame, centered across the surface width ÷ the scale 0x4a7604, with its last line ending at (the surface height − 12) ÷ the scale, 12 px above the bottom at scale 1 (0x453707-0x45372f) (0x4536db, from the frame loop at 0x453867). Callers that pass one: race message clips shown to the local player (0x42ad8b, text = the clip's transcript string, clip record +6, only when 0x478538 is 0) and the clip pop-up 0x454402 (its third argument), whose every caller but the intro passes the clip's transcript (turn-1 greeting, research keep-studying, Skirineen farewell, Oolan's NEXIT, Show Video in 10510, the victory and defeat movies). The advisor box and dialog movies pass none. Movie palette: 0x45424f(first, count) sets the palette entries a movie frame may change (copied into 0x4afbf0 by 0x453750): 10–245 before a clip pop-up (0x454550) and on the start screen (0x43cb59); 80–143 after the pop-up (0x454569) and at 0x43cc62. 80–143 is also the range in the file (0x4a7608 = 80, 0x4a760c = 64); the calls at 0x454550 and 0x454569 are in the victory and defeat movie routine 0x454473.

[mghqw6rscwp.160143] Video window (class XenoVideo, proc 0x453c2e; not a rule; session 53). Every movie (advisor box, pop-up clip, dialog movies) plays in a child window of this class. Its window longs: 0 the Smacker handle, 4 the caption, 8 the device context of the off-screen picture, 0xC the drawing surface number. When 0x421070 makes no new picture, the old one is already freed (0x4210a8) but longs 8 and 0xC keep its values (0x42110b). Messages: WM_MOVE → 0x453b1b moves the window when its x is not a multiple of 4, to (x + 1) rounded down to a multiple of 4 (so 1 and 2 go down, 3 goes up; y kept); WM_PAINT → 0x453b84 copies the whole surface to the window with the game palette 0x47d924 selected; WM_ERASEBKGND returns 1 (nothing erased); WM_ACTIVATE sets the palette-reload flag 0x4a7600; WM_DESTROY → 0x453b46 closes the movie (0x4541c4, only when the window is the movie window 0x4a75fc or the advisor box 0x4a75f8 at that moment, 0x4541d5-0x4541e3: SmackClose and window long 0 cleared when long 0 holds a movie, and the close flag 0x57e994 and the repeat count 0x4a75cc set to 0 even when it held none), frees the off-screen picture (0x421115) and sets the movie window 0x4a75fc or the advisor box 0x4a75f8 back to −1. Frame step (0x4539a6 → 0x4537db, from 0x453aab): when 0x4a7600 or the movie's own palette-changed flag (handle +0x68) is set, 0x45374c copies the movie palette entries first … first + count − 1 (0x45424f) from handle +0x6C into 0x4afbf0, each 6-bit component × 4, realizes the palette (0x439bac) and clears both flags. 0x4537db decodes the frame (SmackDoFrame; a nonzero answer means nothing to draw yet) and fails when window long 0xC is not a surface 1–9 that exists. With Subtitles on and a caption it draws the caption (0x4536db). A movie narrower than 250 px that is not the advisor box gets a frame drawn into its picture: a raised bevel round the whole frame (0x43a1b8 mode 2, flag 0), a palette-11 outline 1 px in (mode 0) and a sunken bevel 2 px in (mode 2, flag 1). The changed rectangles (SmackToBufferRect) are then copied to the window through the blit pointer 0x47fca0; the scale 0x4a7604 is 1, or 2 for a movie narrower than 150 px that is not the advisor box on a screen wider than 1000 px while Use Enlarged Talking Heads is on (0x453e92; F37.10). The Smacker calls come from SMACKW32.DLL (0x45458f): SmackDoFrame 0x4a75d0, SmackToBufferRect 0x4a75d4, SmackNextFrame 0x4a75d8, SmackOpen 0x4a75dc, SmackToBuffer 0x4a75e0, SmackWait 0x4a75e4, SmackClose 0x4a75e8, SmackSoundUseMSS 0x4a75ec.

[mghqw6rscwp.277285] Movie size, place, frames and closing (session 103; rewrite data audio_video.json, video_rules). Every movie opens through 0x453d2e(window, popup, name, caption): in a game launched from Mplayer with voice chat started it first stops the voice recorder (MPSStopRecorder) and waits, with no time limit, until the voice chat library says it can play sound now (MPSCanPlaySoundNow; 0x453d46-0x453d70), also for a movie it then refuses; it is refused (0, the window kept) while Video Playback On is off or the main window is minimized, and when SmackOpen(path, 0x2400, −1) fails (file missing) the window is destroyed. Scale (0x4a7604): 2 when the movie is narrower than 150 px, the window is not the advisor box, the screen is wider than 1000 px and Use Enlarged Talking Heads is on, else 1; width and height are multiplied by it. Place: a window at left 0 with popup 0 is centered on the screen; a pop-up, or a movie under 150 px that is not the advisor box, goes to x = screen width − width − 12 (+10 when the scaled width is over 180), y = toolbar height (0x577f8c) + 12, but only when its size changes, so a window that already has that size stays where it is; any other window is not moved. When the movie window 0x4a75fc already holds a window (a pop-up still playing, or a dialog's movie control set by 0x4540fe), 0x454013 makes no new one: the new movie replaces the old one in that window (0x453cbc) with the caller's popup and close flag, and the x argument is not read (0x454041-0x45405b), so a modal clip pop-up opened while a diplomacy clip still plays is not centered but placed like a pop-up (top right, and only when its size differs). A new pop-up window (0x454013) is made 10 × 10: for x −1 at (0, 0) with popup 0, so a modal clip pop-up (0x454402) in a new window is centered; otherwise at (screen width − 180, toolbar height + 10) with the caller's popup (the diplomacy clip 0x42ad8b and the landing-site race movie 0x45c6c7, top right). Frames advance through 0x454266, which steps the advisor box when it is open, else the pop-up or dialog movie: from the main window's 66 ms timer (0x444445), each pass of the modal pop-up's loop, the world-build and world-picture steps behind 9850 (0x439737, 0x43e0b1, 0x43e296, 0x43e5b1, 0x43ea14) and 9850's init; each call runs up to 6 frame steps while SmackWait says a frame is due (0x453aab). At the last frame (0x4539a6): a repeat count (0x4a75cc) not 0 plays the movie again (counted down unless −1; only the Select Your Race movie sets −1, 0x45b9ab, so it repeats until the dialog closes); else the advisor box turns to its next idle clip (a missing idle file destroys the box, with no still); else, when the close flag 0x57e994 is set (pop-ups made with close 1: the modal clip pop-ups and the diplomacy clip), the pop-up and the advisor box close (0x45417a); else the movie stays on its last frame (dialog movies, the landing-site race movie). While 0x47fa8c is set (the modal pop-up and the still screens) a key press or left click in the message loop closes the pop-up and the advisor box (0x4411fb); a pop-up that fails to open, or whose clip plays to its own end, leaves it set (spec .276379). The victory and defeat movie (0x454473) first closes the advisor box, destroys the toolbar and background windows (0x442622) and clears the message log (0x4371aa). 0x4a7614, 0x4a75f4 and 0x4a75c4 are written by the movie code but never read. SmackSoundUseMSS is always loaded (platform id 1) and called once, with the sound driver (0x44e577).

## See also

Blocks of other systems that name this system's rules or code:

- [.59058] system 10, 13. Spying: - S spy race: row 42 of the working race table 0x4b8600 for the ... (names 0x4546ad)
- [.240047] system 9, 20. How a battle runs: - Damage. Each hit adds the shooter's attack to the building's battle damage (a ... (names 0x45254c)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x45417a, 0x454402)
- [.200012] system 2, 23. End-of-turn order (answers T6): - From turn 2 on, Time Dilation pays out (0x44dc78, Formulas 16): each territory ... (names 0x44f431)
- [.214625] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.1 Surrender prompt (Exe, start-of-turn steps "0.7" 0x442929 and "0.8" 0x4428d6). Each player's home ... (names 0x454473)
- [.435527] system 10, 27. Mission effects: F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk ... (names 0x4546ad)
- [.571044] system 16, 29. Setup options from the code: - Layout of DEADLOCK.PRF (Exe; filled by 0x43ccf8, applied by 0x43ce4f; written with CREATE_ALWAYS ... (names Background Music, Video Playback)
- [.249289] system 1, 29. Setup options from the code: - The tutorial's setup (0x44d018, F37.12) sets its own: 2 players, 5 City Centers, ... (names Video Playback)
- [.428165] system 2, 30. Random-number generator: The second is the runtime library's (seed 0x4b3e44, 64 bits; 0x4636fc): seed = seed ... (names 0x44ee0b, 0x45287b)
- [.729853] system 2, 30. Random-number generator: Sounds, music and battle playback draw from the first generator as follows. Every battle ... (names 0x44e7fa, 0x44ec58, 0x44edba, 0x44ede2)
- [.740024] system 2, 30. Random-number generator: Animation scripts draw from the first generator too: in each animation step (0x421ac3, called ... (names 0x44eda3)
- [.343381] system 12, 33. How the original computer players work: - Computer diplomatic notices (0x42b204 with a3 = −1, sent as command 16, shown ... (names 0x42a970)
- [.490157] system 12, 33. How the original computer players work: - Computer message queue (0x4bf91c; queue 0x42b204(sender, recipients mask, kind, a4–a7), show 0x42b384, clear ... (names 0x42a970, 0x42ad8b, 0x453d2e, 0x454013)
- [.377888] system 12, 33. How the original computer players work: - 0x415138 (Psusie's whole reaction): nothing while the game is quitting (0x4dd918) or while ... (names 0x42ad8b)
- [.379612] system 12, 33. How the original computer players work: - Replies to diplomacy messages (Exe; personality-table slot 4, 0x415775, the same for all ... (names 0x42aa11, 0x42ad8b)
- [.89978] system 2, 34. Turn order and ties between players: Human players have no order: all of them plan at the same time (0x4363d8-0x436406 ... (names 0x454402)
- [.393524] system 13, 37. Menus, keys and dialogs (answers GAP-20): Commands with a key or a toolbar button but no menu item: arrow keys ... (names 0x45417a, 0x4542a7)
- [.559128] system 13, 37. Menus, keys and dialogs (answers GAP-20): Keys in the battle view (Exe; data file menus_keys.json, battle_keys). View 2 is stored ... (names 0x452e86)
- [.398272] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.5 Research dialog (Exe; dialog 10250 "Assign Research Project", init 0x45ac91, commands 0x45af0f; Reports: ... (names 0x4542a7)
- [.399531] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.6 Main window and toolbar (Exe; window classes 0x4408e1; main window proc 0x445199; toolbar ... (names 0x44e7fa, 0x454266)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names 0x42a970, 0x478538)
- [.407192] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.9 Dialog contents (Exe). Territory Morale (dialog 18300; View Territory Morale button 0x433884, proc ... (names 0x42aa11, 0x42ad8b)
- [.409912] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.10 Personal Settings and balloon help (Exe; dialog 13100, command 150 0x435a47, proc 0x45d73c: ... (names Background Music, Sound Effects On, Video Playback)
- [.414072] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.12 Tutorial (Exe; start menu Tutorial button 0x43d2f7 → setup 0x44d018; step machine 0x44d4c6, ... (names 0x4542a7)
- [.116840] system 14, Assets: images and video: Setup: in the asset folder, right-click Deadlock_Media.zip and choose Extract All into the same ... (names Smacker)
- [.101897] system 14, Effects: 134 / Small explosion / 30 / Watched battle: a destroyed infantry unit, Command ... (names 0x452b50)
- [.102217] system 14, Effects: 138 / Warhead/blast effect / 20 / Watched battle: a warhead that detonates (0x452bd7); ... (names 0x45232f)
- [.102291] system 14, Effects: 139 / Smoke / 20 / Watched battle: smoke of a destroyed unit, but ... (names 0x452b50)
- [.102353] system 14, Effects: 140 / Tiny effect / 4 / Watched battle: a shot that hits a ... (names 0x452a38)
- [.176454] system 2, All actions are commands: 16 / Diplomacy message, second form: the message queue 0x42b204 sends command 16 (0x446924) ... (names 0x42ad8b)
- [.246251] system 13, Event messages: - The log holds at most 50 messages (0x571db8, 16 bytes each, count 0x5720d8) ... (names 0x454473)
- [.247584] system 13, Event messages: - Advisor video: a shown message plays its advisor video 3 times in 5 ... (names 0x42a970, advisor video)
- [.120248] system 0, Data tables in the exe: 0x4a7724 / Video clip table, 8-byte entries (count, file name, transcript string number), 1,464 ... (names 0x4a7724)
- [.121275] system 0, Key code locations: 0x42a970 / Pick a video: speaker (race 0–6, 7 Skirineen, 8 narrator), situation, variant ... (names 0x42a970)
- [.122380] system 16, Original file formats: - Videos: Smacker (.SMK) files with sound; advisor clips 148×148 at about 15 frames ... (names 0x454402, 0x4a7724, 0x4af1b4, 0x4af2b0)
- [.963804] system 16, What a saved game does not hold: Play counts of the diplomacy clips / 0x4a7724, first word of each 8-byte entry ... (names 0x4a7724)
- [mghqw6rscwp.1457] system 13, U1 Screen flow: - Main window, menu 100 and accelerators 400 are created (call 9, 0x440ce2); the ... (names 0x453c2e, 0x45458f)
- [mghqw6rscwp.1587] system 13, U1 Screen flow: - FindCD (0x440730) looks for the game CD. In this exe (session 54) it ... (names Smacker)
- [mghqw6rscwp.1880] system 13, U1 Screen flow: - Intro (0x43cb4e): DEADLOCK.PRF is read (F29.2), then video MISC\INTRO1L plays (MISC\INTRO1H when Use ... (names 0x454402)
- [mghqw6rscwp.3804] system 13, U1 Screen flow: U1.5 After a game. DEADLOCK.PRF is written (0x43d049) and the game is closed (0x440fac(1); ... (names 0x44f592, 0x45417a)
- [mghqw6rscwp.153491] system 13, U2 Main window: Child windows (0x442586; not a rule; session 51). When play begins, for a new ... (names 0x454473)
- [mghqw6rscwp.156676] system 13, U2 Main window: Toolbar messages (proc 0x44c61f; not a rule; session 52). While the program is busy ... (names 0x453b84)
- [mghqw6rscwp.155303] system 13, U2 Main window: Main window messages (proc 0x445199; not a rule; session 51). Create (0x444374): the game ... (names 0x4444a4, 0x44f4b7, 0x45417a, 0x4542a7)
- [mghqw6rscwp.241078] system 13, U3 Menus, keys and mouse: Window procedures, keys and the mouse (session 89; menus_keys.json window_procedures). The exe has eleven ... (names 0x453c2e)
- [mghqw6rscwp.246032] system 13, U3 Menus, keys and mouse: Key state and the message pump (session 89; menus_keys.json key_state and message_pump). The exe ... (names 0x44e60c, 0x45417a)
- [mghqw6rscwp.247925] system 13, U3 Menus, keys and mouse: Keys in the battle view (session 90; menus_keys.json battle_keys; the rule is F37.1). The ... (names 0x452e86)
- [mghqw6rscwp.152552] system 13, U3 Menus, keys and mouse: Message pump (0x4411b8; not a rule; session 50). Waiting loops (still screens, the network ... (names 0x45417a)
- [mghqw6rscwp.134768] system 13, U3 Menus, keys and mouse: A pick-up on the map (F37.13: colonists, a resource, a unit, Demolish, and the ... (names 0x45417a, advisor video)
- [mghqw6rscwp.204546] system 13, U4 World map view: - Pass order (0x432dfc; session 64). On surface 1 the view rectangle (stats-bar record ... (names 0x44e7fa)
- [mghqw6rscwp.144036] system 14, U4.6 World picture: World picture (0x43f115; session 50). It is more than a picture: its sea and ... (names 0x454266)
- [mghqw6rscwp.199579] system 13, U5 Settlement view: Opening and size (0x44b0d5(stats bar flag 0x47faf0, cell x, y); session 64). It runs ... (names 0x44f431)
- [mghqw6rscwp.234210] system 13, U6 Dialogs: Dialogs that Windows draws (session 87; dialogs.json opening.system_dialogs; rules spec F37.4). Two kinds of ... (names 0x41122c, 0x41138a, 0x44e1db, 0x44eb29)
- [mghqw6rscwp.11275] system 13, U6.1 Setup dialogs: 9800 Select Your Race (0x45bcef, proc 0x45bbe9; T4) — 241 × 250, MS Sans ... (names 0x453b1b, 0x453d2e, 0x4540fe, 0x45417a)
- [mghqw6rscwp.365698] system 13, U6.1 Setup dialogs: Pick prompt (0x45c6c7, at the init 0x45c91e and each time the turn to pick ... (names 0x4af2b0)
- [mghqw6rscwp.14393] system 13, U6.2 In-game dialogs: 10200 Oolan's Advice (advisor question, proc 0x43694d, F37.12: opened by New Game 0x435c8f, by ... (names 0x42ad8b)
- [mghqw6rscwp.220472] system 13, U6.2 In-game dialogs: The tutorial step box tests for no clip on the clip record's address (0x4a7724 ... (names 0x4a7724)
- [mghqw6rscwp.14949] system 13, U6.2 In-game dialogs: 10250 Assign Research Project (F37.5; proc 0x45b091; opened by the Research Report, 0x43561d, by ... (names 0x4546ad, 0x454851)
- [mghqw6rscwp.57036] system 13, U6.2 In-game dialogs: Behavior: list 10511 holds all 1,464 clips of the clip table (0x4a7724, 8-byte records), ... (names 0x454402, 0x4a7724)
- [mghqw6rscwp.25948] system 13, U6.3 Colony management dialogs: 13000 Choose Your Poison (Diplomacy: Contact Skirineen, command 310, F8, 0x4359ac; the automatic visit ... (names 0x4542a7, advisor video)
- [mghqw6rscwp.185686] system 13, U6.3 Colony management dialogs: Behavior, Skirineen technology (template 10250, proc 0x4279cc; session 56): WM_ERASEBKGND 0x43b1e0, init 0x42777d, commands ... (names 0x45374c, 0x453aab, 0x453c2e, 0x4541c4)
- [mghqw6rscwp.33665] system 13, U6.4 Options dialogs: 13100 Personal Settings (File: Personal Settings, command 150, Ctrl+O, 0x435a47; proc 0x45d73c; F37.10) — ... (names Background Music, Sound Effects On)
- [mghqw6rscwp.34473] system 13, U6.4 Options dialogs: 11 / check box / Sound Effects On / 103, 19, 81, 12 (names Sound Effects On)
- [mghqw6rscwp.34526] system 13, U6.4 Options dialogs: 12 / check box / Background Music On / 103, 35, 81, 12 (names Background Music)
- [mghqw6rscwp.34582] system 13, U6.4 Options dialogs: 13 / check box / Video Playback On / 103, 56, 75, 12 (names Video Playback)
- [mghqw6rscwp.68769] system 13, U6.5 Network dialogs: Behavior (0x45b0fc): Play on TEN (15) and Play on Mplayer (16) are disabled when ... (names Smacker)
- [mghqw6rscwp.80594] system 13, U7 Reports and logs: - Battle-report handler (0x436aaf, message 30; reached only through the record's handler pointer): it ... (names advisor video)
- [mghqw6rscwp.52873] system 13, U7 Reports and logs: - Cancel skips the rest: it runs the shown message's handler only if it ... (names 0x454473)
- [mghqw6rscwp.53165] system 13, U7 Reports and logs: - Advice: on message 96 (the limited version's turn limit, F25.3) it opens a ... (names 0x42a970, 0x454851, advisor video)
- [mghqw6rscwp.221223] system 13, U7 Reports and logs: Handlers and the Events window (session 84): OK calls the handler through its pointer ... (names 0x454851)
- [mghqw6rscwp.55780] system 13, U8 Messages, advisors and help: U8.2 Event pictures and advisor video. Each event message has a picture and an ... (names 0x4546ad, 0x454851, 0x4a7628, advisor video)
- [mghqw6rscwp.81356] system 13, U9 Battle screen: U9.1 Entering (0x452e86, with a battle record of list 0x4d03c4; a record of 0 ... (names 0x452e86)
- [mghqw6rscwp.81654] system 13, U9 Battle screen: - The advisor video window closes (0x4542a7). Toggle Units/Stockpiles is reset to units (0x47fa98 ... (names 0x4542a7, advisor video)
- [mghqw6rscwp.82270] system 13, U9 Battle screen: - The window is laid out again (0x4253ce), which builds the field (U9.2); the ... (names 0x452815)
- [mghqw6rscwp.122425] system 14, U9 Battle screen: - How the ground picture is made (0x449bd3 at Settlement Detail 1–4; closed in ... (names 0x44e7fa, 0x44f5a3)
- [mghqw6rscwp.123787] system 14, U9 Battle screen: - Medium and High then smooth the shades (0x4496e9): each inner pixel keeps its ... (names 0x44e7fa)
- [mghqw6rscwp.158626] system 14, U9 Battle screen: Sprite helpers shared by the battle view and the settlement road traffic (session 52). ... (names 0x44edba, 0x452074, 0x45254c)
- [mghqw6rscwp.213681] system 13, U9 Battle screen: Building hit (0x452ab9(field building, attacker type); session 64): a sprite of group 140 (0x8c) ... (names 0x44edba, 0x452074)
- [mghqw6rscwp.86176] system 13, U9 Battle screen: - Exit Battle Report (0x452f5a): stops the Juggernaut engine loops (0x4529e9), clears the replay ... (names 0x44f52c)
- [mghqw6rscwp.88263] system 14, U10 Art by screen: 0x48423c / group 007 / 9 / 148 × 148 / Advisor still when ... (names 0x4546ad)
- [mghqw6rscwp.260925] system 14, U10 Art by screen: 0x484c6c / the list above / 7 / 200 × 248 / Race still ... (names 0x4546ad)
- [mghqw6rscwp.265465] system 14, U10 Art by screen: Animation scripts (session 95; rewrite data sprite_groups.json, object animation). A group's script (entry +4) ... (names 0x44eda3, 0x44f6c5, 0x452b50)
- [mghqw6rscwp.267578] system 14, U10 Art by screen: Who makes sprites, and with which script (session 95; sprite_groups.json script_users). All 13 calls ... (names 0x452b50)
- [mghqw6rscwp.115710] system 14, U10 Art by screen: Palette. The game's 256-color palette is stored in the exe: DATA 0x4afbf0, file offset ... (names 0x45458f)
- [mghqw6rscwp.252206] system 14, U10 Art by screen: Color tables in the exe (session 92; rewrite data palette.csv lists every color, every ... (names 0x45374c, 0x4546ad)
- [mghqw6rscwp.136242] system 14, U10 Art by screen: Drawing surfaces (session 49). The game draws into 8-bit WinG bitmaps. WING32.DLL is loaded ... (names 0x453d2e)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| audio_video.json | tables.sound_files | 0x4a0280 | Assets: audio .123644, code map .127809 |
| audio_video.json | tables.loop_flags | 0x4a03e0 | Assets: audio .125716, .127872 |
| audio_video.json | tables.music_files | 0x4a0438 | Assets: audio, Music .126827, .127218, code map .128021 |
| audio_video.json | tables.ambience_lists | 0x4a04c0 | Assets: audio, Settlement ambience .125716, .126162 |
| audio_video.json | tables.sound_rules |  | Assets: audio .123776-.124164, .125716, Music .126827 |
| audio_video.json | tables.sound_calls |  |  |
| audio_video.json | tables.sound_cells |  | UI U11.1, .159591 |
| audio_video.json | tables.video_clips | 0x4a7724 | Assets: Videos .109126, .122535, code map .120248 |
| audio_video.json | tables.clip_ranges | 0x47853c | Assets: Videos .110006, .113465, .278820, code map .120353-.120491 |
| audio_video.json | tables.clip_reach |  |  |
| audio_video.json | tables.race_movies | 0x4af1b4 | Assets: Videos .115540 |
| audio_video.json | tables.race_movies_2 | 0x4af2b0 | Assets: Videos .115540 |
| audio_video.json | tables.cd_check_movies | 0x47933c | CD check (0x42fc40) |
| audio_video.json | tables.clip_picks |  | Assets: Videos .110006 (Triggered by), .276379, .277347, .278074, .278820 |
| audio_video.json | tables.video_calls |  | Assets: Videos .110006, .247584 |
| audio_video.json | tables.video_cells |  |  |
| audio_video.json | tables.video_rules |  | Assets: Videos .110006, .276379 |
| strings.json | tables.clip_transcripts | 0x4a7724 | Appendix .120248, .122535 |
| palette.csv | (whole file), also read here by 0x4546ad (listed under system 14) | 0x4afbf0 0x4af4f0 0x457ba2 |  |
| sprite_groups.json | groups, also read here by 0x452b50 (listed under system 14) |  |  |
| sprite_groups.json | script_users, also read here by 0x452b50 (listed under system 14) |  |  |
| sprite_groups.json | lists_without_group_entry, also read here by 0x4546ad (listed under system 14) |  |  |
| units.csv | (whole file), also read here by 0x45232f, 0x4525df, 0x452b50 (listed under system 8) | 0x498540 0x498798 0x430b2b | Appendix .119788 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 23 | 0x4a7724 | Video clip table | Documented | Assets: Videos; Appendix |
| 27 | 0x4a0280 | Sound file table | Documented | Assets: audio |
| 28 | 0x4a03e0 | Per-sound loop flag | Documented | Assets: audio |
| 29 | 0x4a04c0 | Ambience lists 1-4 | Documented | Assets: audio |
| 30 | 0x4a0438 | Music file table | Documented | Assets: audio |
| 78 | 0x4a00a0 | Sound channel states (runtime) | Not a rule | UI U11.1 |
| 79 | 0x4a0260 | Sound file images in memory (runtime) | Not a rule | UI U11.3 |
| 86 | 0x4a7628 | Dialogs that own the advisor still windows (runtime) | Not a rule |  |
| 93 | 0x4af1b4 | Race showcase video names | Documented | Assets |
| 187 | 0x44f52c | Main routine, call 37: music setup | Not a rule |  |
| 451 | 0x41122c | Function | Not a rule | UI U11.1 |
| 453 | 0x41138a | Function | Not a rule | UI U11.1 |
| 948 | 0x42a970 | Pick an advisor video | Documented | Assets: Videos |
| 949 | 0x42aa11 | Pick the least-played diplomacy clip | Documented | Assets: Videos |
| 950 | 0x42aaa3 | Idle clip name for a speaker | Documented | Assets: Videos |
| 951 | 0x42ab60 | Head clip name for a speaker (never called) | Not a rule | Assets: Videos |
| 952 | 0x42abab | Tail clip name for a speaker (never called) | Not a rule | Assets: Videos |
| 954 | 0x42ad8b | Show a diplomacy message clip | Documented | Assets: Videos |
| 1465 | 0x4444a4 | Function | Not a rule | UI U11 |
| 1471 | 0x44455b | Function | Not a rule | UI U11 |
| 1723 | 0x44e13c | Function | Not a rule | UI U11.1 |
| 1724 | 0x44e145 | Function | Not a rule | UI U11.1 |
| 1725 | 0x44e14e | Function | Not a rule | UI U11.1 |
| 1726 | 0x44e157 | Function | Not a rule | UI U11.1 |
| 1727 | 0x44e1b2 | Function | Not a rule | UI U11.1 |
| 1728 | 0x44e1db | Function | Not a rule |  |
| 1730 | 0x44e60c | Function | Not a rule | UI U11.1 |
| 1731 | 0x44e6e2 | Function | Not a rule | UI U11.1 |
| 1732 | 0x44e7fa | Function | Not a rule | UI U11.1 |
| 1733 | 0x44e885 | Function | Not a rule | UI U11.1 |
| 1734 | 0x44e95a | Load a sound into a channel | Documented | Assets: audio |
| 1735 | 0x44eacb | Load a sound | Not a rule | Assets: audio |
| 1736 | 0x44eb29 | Function | Not a rule | UI U11.1 |
| 1737 | 0x44ec58 | Play a sound | Documented | Assets: audio |
| 1738 | 0x44eda3 | Play a sound, centered | Not a rule | Assets: audio |
| 1739 | 0x44edba | Play a sound at random pitch, panned | Not a rule | Assets: audio |
| 1740 | 0x44ede2 | Function | Not a rule | Assets: audio |
| 1741 | 0x44ee0b | Play a looping sound | Not a rule | Assets: audio |
| 1742 | 0x44ee3e | Function | Not a rule | UI U11.1 |
| 1743 | 0x44ee58 | Function | Not a rule | UI U11.1 |
| 1744 | 0x44ee6f | Load and play up to four sounds | Not a rule | Assets: audio |
| 1745 | 0x44eee3 | Function | Not a rule | UI U11.2 |
| 1746 | 0x44ef0a | Start a music track | Documented | Assets: audio |
| 1747 | 0x44efd4 | Choose ambience list | Documented | Assets: audio |
| 1748 | 0x44f098 | Run ambience slots | Documented | Assets: audio |
| 1750 | 0x44f431 | Function | Not a rule | UI U11.3 |
| 1751 | 0x44f44a | Function | Not a rule | UI U11.1 |
| 1752 | 0x44f4b7 | Function | Not a rule | UI U11.1 |
| 1755 | 0x44f579 | Function | Not a rule | UI U11.2 |
| 1756 | 0x44f592 | Function | Not a rule | UI U11.2 |
| 1757 | 0x44f5a3 | Pick next music track | Documented | Assets: audio |
| 1758 | 0x44f6c5 | Stop a playing sound by number | Not a rule | Assets: audio |
| 1814 | 0x452074 | Sound pan from a screen position | Not a rule | Assets: audio |
| 1818 | 0x45232f | Unit fire sound | Documented | Assets: audio |
| 1819 | 0x45254c | Function | Not a rule | Assets: audio; UI U9.3 |
| 1820 | 0x4525df | Unit hit sound | Documented | Assets: audio |
| 1825 | 0x452815 | Battle cries | Documented | Assets: audio |
| 1826 | 0x45287b | Juggernaut engine loop | Documented | Assets: audio, Formulas 30 |
| 1827 | 0x452995 | Stop a Juggernaut engine loop | Documented | Assets: audio |
| 1829 | 0x452a38 | Juggernaut hits a building: effect and sound | Documented | Assets: audio |
| 1831 | 0x452b50 | Unit death sound | Documented | Assets: audio |
| 1835 | 0x452e86 | Battle start: combat music and battle cries | Documented | Assets: audio, F37.1, UI U3.2 |
| 1847 | 0x4536db | Function | Not a rule | UI U11 |
| 1848 | 0x45374c | Function | Not a rule | UI U11 |
| 1849 | 0x4537db | Function | Not a rule | UI U11 |
| 1850 | 0x4539a6 | Advisor window frame step: idle loop | Documented | Assets: Videos |
| 1851 | 0x453aab | Function | Not a rule | UI U11 |
| 1852 | 0x453b1b | Function | Not a rule | UI U11 |
| 1853 | 0x453b46 | Function | Not a rule | UI U11 |
| 1854 | 0x453b84 | Function | Not a rule | UI U11 |
| 1855 | 0x453c2e | Function | Not a rule | UI U11, UI U3 |
| 1856 | 0x453cbc | Function | Not a rule | UI U11 |
| 1857 | 0x453d2e | Function | Not a rule | UI U11 .160143, UI U11 .277285 |
| 1858 | 0x454013 | Function | Not a rule | UI U11.4 |
| 1859 | 0x4540fe | Function | Not a rule | UI U11.4 |
| 1860 | 0x45417a | Function | Not a rule | UI U11.4 |
| 1861 | 0x4541c4 | Function | Not a rule | UI U11.4 |
| 1863 | 0x454234 | Function | Not a rule | UI U11.1 |
| 1864 | 0x45424f | Function | Not a rule | UI U11 |
| 1865 | 0x454266 | Function | Not a rule |  |
| 1866 | 0x4542a7 | Close the advisor video window | Not a rule | Assets: Videos |
| 1867 | 0x4542ec | Open the advisor video window and play | Documented | Assets: Videos |
| 1869 | 0x454402 | Pop-up clip with transcript | Documented | Assets: Videos |
| 1870 | 0x454473 | Victory or defeat movie | Documented | Assets: Videos |
| 1871 | 0x45458f | Function | Not a rule |  |
| 1873 | 0x4546ad | Advisor still picture (no video) | Documented | Assets: Videos |
| 1874 | 0x454851 | Play a clip in a dialog's advisor box | Documented | Assets: Videos |
| 2476 | 0x4a75d0 | SMACKW32.DLL function pointers, 8 dwords | Not a rule | UI U11 .160143 |
| 2477 | 0x4a75cc | Movie state cells | Not a rule | UI U11 .277285 |
| 2478 | 0x57e994 | Movie close flag and advisor box dialog (run-time cells) | Not a rule | UI U11 .277285 |
| 2479 | 0x478538 | Pop-up clips off flag | Not a rule | UI U11 .101182 |
| 2480 | 0x4af2b0 | Race movie names for Select Your Landing Site (second copy), 7 pointers | Documented | Assets: Videos .115540 |
| 2481 | 0x4a01e0 | WAIL32.DLL function pointers, 32 dwords | Not a rule | UI U11.1 .159591 |
| 2482 | 0x4a00e0 | Sound file name buffer, 256 bytes | Not a rule | UI U11.1 .159591 |
| 2483 | 0x4a04a8 | Sound state cells, 6 dwords | Not a rule | UI U11.1 .159591 |
| 2484 | 0x44e130 | Function | Not a rule | UI U11.1 .159591 |
| 2485 | 0x44e133 | Function | Not a rule | UI U11.1 .159591 |
| 2501 | 0x4536d8 | Function | Not a rule | UI U11 .160143 |
