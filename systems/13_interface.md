# 13 Interface (screens, dialogs, menus, keys)

<!-- made by rewrite/tools/docs.py from spec rev 2867, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/13_interface/README.md](../pseudocode/13_interface/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Screen flow (U1 mghqw6rscwp.1215): startup once (main routine 0x442dd1), then the start menu 8900 and the setup chain of F29.3 (0x43de1c), the new-game screens (Select Your Race 9800, Approaching Gallius IV 9850, Select Your Landing Site 9875), then turns on the world map and in the settlement view, and back to the start menu. Each turn opens Current Events 10150 (U7.2); the Combat Report replays the turn's battles in the battle view (U9).

Main window, menus and keys: the main window XenoMainWnd (proc 0x445199) holds the toolbar (proc 0x44c61f; records and layout U2.2, U2.3) and the map area (proc 0x425ebc) with the stats bar (U2.4). Every menu item and key sends a command number to one switch 0x444b09 (F37.1 .390109; menu 100 and accelerator table 400 in U3, menus_keys.json); menu graying is F37.2, the mouse on the world map F37.13 .466646, the picture on the pointer U3.3.

Views: the world view (view 0 of 0x47fa9c) is drawn isometric (0x432dfc, the default) or top-down (0x431c82), with the territory overlays of U4.4 and the overview map of U4.5; the settlement view (view 1, U5) draws one territory's 6 x 6 grid back to front (0x44a66f) and takes building placement, colonist moves and Demolish (.92704); the battle view (view 2, U9) replays a battle record. The pictures they draw (world and ground pictures, sprites, building frames) are made in system 14.

Dialogs (U6, 48 templates, F37.4 .396294; dialogs.json): every dialog is listed with its template table, opener, procedure and behavior, grouped as setup (U6.1), in-game (U6.2), colony management (U6.3), options (U6.4), network (U6.5) and debug or unused (U6.6). Every game message box goes through 0x45a5fc (U8.1); help is the tree of F37.3 .394762, reached by F1, right-click help (F37.7) and Advice buttons; balloon help is F37.10. The rules a dialog applies (limits, prices, refusals) are in their own systems; the dialog blocks point to them.

Also here: the tutorial step machine (F37.12 .414072, 0x44d4c6), command codes (F37.8 .406075), cursors (Formulas 36 .92314), the Event messages appendix (.118267, events.json) and the screenshots of U12 (mghqw6rscwp.126796). Read U1, then U2 and U3 with F37.1, then U4, U5 and U9, then the dialogs.

## Code behavior (spec Formulas)

### [.92314] 36. Cursors

[.92327] - The game contains no custom cursor images. It uses only the standard Windows arrow and the Windows busy cursor (an hourglass on older Windows, a spinning circle on newer versions) (every LoadCursorA call asks for 0x7f00 or 0x7f02, for example 0x44091c and 0x44b400; no cursor resource).

[.92509] - The busy cursor shows:

[.92534]   - while the end of the turn is being worked out (0x4432bf to 0x4433ff);

[.92582]   - while zooming into a settlement (0x44b13c to 0x44b2f5);

[.92616]   - while sending or syncing orders in network games (at 0x445300 only when the network library's send answers 1; the arrow comes back once 0x446b9e finds the send queue empty, 0x446bac-0x446bc0);

[.92667]   - in network games while the machines synchronize at the end of the turn (part of working it out, 0x4432bf) and while a player is dropped or the host changes (0x446dfd; arrow again at 0x446f69, 0x447011, 0x44711b); while the battle view opens (0x44b355 to 0x44b3f9); and while the settlement pictures load at the start of play (0x443141 to 0x443165). Waiting for opponents to finish their orders (0x4363d8-0x436406) does not set it: the arrow was set at 0x4431e9.

[.92704] - Demolishing buildings (Exe; button 0x433abe, click 0x4339cd, building at a square 0x43392c; answers GAP-21): the Demolish button (settlement toolbar, menu command 807) works only in a territory where your seen level is 4, that is your own; otherwise Oolan says "Sorry. You cannot demolish buildings in an opponent's territory. Nice try, though." The button attaches a demolish image to the mouse pointer (an image that follows the pointer, 0x430a66, image record 0x479530); it is not a Windows cursor. Clicking a grid square that holds a building (any square of a 4-square building) asks "Demolish Building: Demolishing this X will give you back half the resources you used to build it. However, this building will be gone. Are you sure you want to demolish your X?" The box has OK and Cancel (buttons 6, UI U8.1); OK sends command 22 (0x44587e) with the building's anchor square (building +0x7), and the building is removed at once with the G9 refund (0x428caa); Cancel or a click off the grid does nothing. Computer players demolish through the same command (0x414aa7, 0x417e6a).

### [.390058] 37. Menus, keys and dialogs (answers GAP-20)

[.390109] F37.1 Menu commands and keys (Exe; menu resource 100, accelerator table 400, command switch 0x444b09). Every menu item and key sends a command number to one switch. The switch ignores every command while a busy flag is set (0x47fa90: network waits) or before a game is running (0x47faa0 = 0); only the debug commands 990–994 pass then. Views: 0x47fa9c = 0 world, 1 settlement, 2 battle. The switch is called only by the main window for WM_COMMAND (0x44528e), and the code never sends that window a command: only a menu item or a key of table 400 does. Toolbar buttons send no command; their tables hold the addresses of the same routines (F37.6). The switch has 69 cases; it tests the view itself for 650 (world), 651 and 807 (settlement) and the version for 120, and every other test is inside the routine called (data file menus_keys.json, commands).

<!-- table .390496 rows .390497 .390537 .390908 .391011 .391069 .391133 .391235 .391296 .391546 .391612 .391803 .391896 .391996 .392091 .392192 .392297 .392403 .392637 .392699 .392772 .392849 .392935 .393005 .393084 .393144 .393268 .393328 .393393 .393468 -->
| Command | Menu item | Key | What it does |
| --- | --- | --- | --- |
| 110 | File: New Game | Ctrl+N | the local player's own advisor (the race of the local player record +2) asks the surrender question (situation 25, dialog 10200, 0x435c8f) in a box titled "Surrender Now or Die!" with the text "Are you sure you wish to surrender?" and the buttons OK (10) and Cancel (2) (0x4a15d4, 0x4a15d8, 0x4a1058, 0x4a105c); unless it is canceled, the Save Game prompt (dialog 10500: "Would you like to save the current game before continuing?" Yes, No, Cancel; proc 0x45a4ed). Yes saves first (0x43846e; a failed save stops here); Yes or No then ends the current game (quit flag 0x4dd918) |
| 120 | File: Load Game | Ctrl+L | Full version only: the same Save Game prompt, also under Mplayer, where closing the window shows a yes/no box instead (F37.6), then the load (0x4387fc). Outside a network game the local player's slot becomes the human player and the host, and every other human slot (type 1 or 2) becomes a computer player with a random personality (raw random number mod 5, plus 3), set up afresh (0x43817a); the opening-script flag it clears is set again when the load runs every computer colony's setup again, so each computer colony starts a new opening script (F33.16) |
| 130 | File: Save Game | Ctrl+S | Saves the game (0x43846e) |
| 150 | File: Personal Settings | Ctrl+O | Dialog 13100 (0x45d73c) |
| 151 | File: Message Filter | Ctrl+F | Message Viewing Options, dialog 14500 (Appendix: Event messages) |
| 160 | File: Exit to Windows | Alt+F4 | Closes the main window the way its close box does, so once a game has started it first asks, as F37.6 says |
| 630 | Map: Next Territory | N | Not in battle view or the tutorial: the next territory after the current one (0x478014) in number order, wrapping, that the local colony owns; the world view centers on it, the settlement view switches to it (0x435b3f); the search ends when it comes back to the current territory, which is not tried itself, so when the local colony owns no other territory nothing happens: no message, no redraw (0x435b3f) |
| 640 | Map: Previous Territory | P | The same, backwards (0x435bea) |
| 650 | Map: Zoom In to Settlement | keypad + | World view only: the settlement view of the current territory when the local colony has seen it at level 3 or more, else Oolan refuses (0x434f00) |
| 651 | Map: Zoom Out from Settlement | keypad − | Settlement view only: back to the world view, through the same routine as Zoom In and with the same test (0x434f00): when the local colony has seen the current territory at a level below 3, Oolan refuses and the settlement view stays (0x434f00) |
| 995 | Map: Top-down World | F7 | Switches the world map between the isometric view (0x47faf4 = 1, the default; 0x432dfc) and the top-down view (0; 0x431c82); kept in DEADLOCK.PRF. The routine has no test of the view and the item is grayed only during a replay (F37.2), so in the settlement view F7 switches the world map unseen (the setting shows on the return to the world view) and lays the settlement view out again (0x435b07), making its ground picture again with its draws (.729853) |
| 405 | Map: View Stats Bar | Space | Not in battle view: shows or hides the stats bar (0x47faf0) |
| 408 | Map: Change Borders | B | World view only: border display 0 → 1 → 2 → 0 (0x47faf8, starts at 1) |
| 409 | Map: Center on Territory | C | World view only: centers the map on the current territory (0x43540d) |
| 412 | Map: Show Flat Buildings | F | Settlement or battle view: flat building drawing on or off (0x480b10) |
| 350 | Map: End Turn | Alt+E | Not in battle view: ends the local colony's turn (0x4464b1, T8); while other colonies are still giving orders, opens the waiting box (dialog 10400, modeless, 0x45f184) unless it is already open (0x4356eb) |
| 813 | Reports: View Game Options | — | Dialog 18000 (0x433420) |
| 801 | Reports: Combat Report | F2 | Battle replay (0x4357dc, Formulas 21) |
| 802 | Reports: Empire Stats Report | F3 | Statistics, dialog 13400 (0x458d61) |
| 540 | Reports: Research Report | F4 | Assign Research Project, dialog 10250 (0x43561d), or a "Good News!" box when nothing is being researched and nothing is left to research (F37.5) |
| 803 | Reports: Events Report | F5 | Event Log, dialog 10100 (0x4371e8) |
| 310 | Diplomacy: Contact Skirineen | F8 | Black market, dialog 13000 (0x4359ac) |
| 804 | Diplomacy: Send Message | F6 | Dialog 13600 (0x45d1d0) |
| 413–416 | Diplomacy: Send Insult, Threat, Brag, Complaint | Ctrl+I, Ctrl+T, Ctrl+B, Ctrl+C | Canned message 35–38 (0x42b599), sent to the recipients last chosen in the Send Message dialog (local colony record +0x38) |
| 510 | Taxes: Set Tax Rates | Alt+T | Dialog 11000 (0x45e681) |
| 900 | Help: Contents | F1 | Help dialog 10300 at its root (F37.3) |
| 901–912 | Help: the 12 topics | — | Help dialog 10300 at that topic (F37.3) |
| 140 | Help: About Deadlock | — | Dialog 10000 (0x455bcb) |

[.393524] Commands with a key or a toolbar button but no menu item: arrow keys 401–404 scroll the map one step per press (0x43544b: one map step in the world view, separate origins for the isometric and top-down maps; 50 pixels left or right, 25 up or down in the settlement and battle views); Page Up / Page Down (406, 407) raise or lower 0x478020 within 2–4, not in battle view, and every press lays the map area out again (0x4253ce), also at the limit, where the size stays (0x42510a, 0x42512c), so in the settlement view each press makes the ground picture again with its draws from the first generator (.729853); Esc (410) cancels the current mouse mode (0x4444d1, called with 0 from the case at 0x445021): it closes any movie or still window and the advisor clip window (0x45417a, 0x4542a7), lets go of whatever is on the pointer without running its drop routine, so a carried item is simply let go and nothing is moved (0x430a1d through 0x4444c2), and closes the balloon help (0x42621e through 0x4444c2); Delete (411) opens Disband Unit (U6) in the world view when a unit is selected (0x433690; 0x4d1e70); D (807) arms Demolish in the settlement view (Formulas 36); Alt+1 to Alt+6 (513–518) set the colony's tax level to 0–5 (command 33, only when it changes, 0x435d61); 351 would open Global Production (dialog 13700, 0x43366e) and 352 Budget Allocation (dialog 14200, 0x43362a), but no menu item, key or toolbar button sends 351 or 352 and nothing else calls the two routines, so neither dialog ever opens in play; in the same way 806 and 991–994 below have a case that nothing reaches, and so do 610, 962 and 963, whose routines run only through the map and the command codes (F37.8); 806 shows no box: it appends the line "Turn nnn: Not Implemented Yet" (the turn number in three places) to DEBUG.TXT (0x444afa, 0x430287, 0x430140); Ctrl+M (550) is handled by nothing. F10 (990) and 991–994 are developer debug switches (990 writes the system figures to DEBUG.TXT, 0x430477, and opens no box; the see-all switch 0x4d1d14, F23.6, and three flags, 0x4d1d10, 0x4d1d18 and 0x4d1d1c, that nothing reads but the menu's check marks, UI U6.6).

[.559128] Keys in the battle view (Exe; data file menus_keys.json, battle_keys). View 2 is stored by one instruction, 0x452f25 in the replay start 0x452e86, so the battle view exists only while a battle of the Combat Report is replayed (0x478f44 = 1); the replay end 0x452f5a puts back the view saved at the start (0x57e83c). The Combat Report (0x4357dc) runs the message pump until the view is no longer 2, so the keys send their commands as at any other time. Of the 45 keys, 14 act in the battle view: the arrow keys move the picture 50 pixels left or right and 25 up or down (0x435284), F switches flat building drawing (0x480b10), and Alt+1 to Alt+6, Esc, F10 and Ctrl+F1 work as in the other views. 15 do nothing: N, P, Space, Alt+E, Page Up, Page Down and F2 because their routines leave in view 2; B, C and Delete because theirs need the world view; D and keypad + and − because the switch tests the view; Ctrl+M because it has no case; and F7 because its item is grayed during a replay (F37.2) and Windows sends no command for a key whose menu item is grayed. The items of N, P, Space, Alt+E, B, C and keypad + and − are grayed in the same way, so for those keys the command is not even sent. The other 16 keys (Ctrl+N, Ctrl+L, Ctrl+S, Ctrl+O, Ctrl+F, F1, F3, F4, F5, F6, F8, Ctrl+I, Ctrl+T, Ctrl+B, Ctrl+C, Alt+T) belong to the five menus that are grayed by their place on the bar during a replay; their routines have no test of the view, and Windows sends no command for them while their whole menu is grayed: F3 and F4 pressed during a replay open nothing (seen in play, 2026-12-18; the other 14 keys were not tried). No key ends a replay or goes to another battle: Replay, Previous Battle, Next Battle and Exit Battle Report are toolbar buttons only (F37.6), and Esc only cancels the mouse mode and closes a movie, an advisor clip and the balloon help (0x4444d1).

[.394230] F37.2 Menu state (Exe; 0x444592, run by the main window for WM_INITMENU, 0x4452cb, when the menu named is the game's menu: Windows sends that message when the bar is opened). Load Game is grayed in a network game for every player but the host; New Game is grayed while 0x4b4cac is set; Load Game and Save Game are grayed in the limited version (0x479338 not the full-game function 0x42fdf4), a test skipped while 0x4b4cac is set. No call enables these three items (110, 120, 130) again: once grayed, which needs the menu to be opened in that state, they stay grayed until the program ends, so a player who was not the host of a network game finds Load Game grayed in later games too. While a watched battle is replayed (0x478f44) Next and Previous Territory, Zoom In and Out, Top-down World, View Stats Bar, Change Borders, Center on Territory and End Turn (630, 640, 650, 651, 995, 405, 408, 409, 350) are grayed, and the same routine enables them again when no battle is replayed; Show Flat Buildings (412) and the items of the other menus are never grayed one by one. Whole menus are grayed by their place on the bar: during the Combat Report replay every menu but Map (0x43576f; 0x4357a8 enables all six again, without looking at the tutorial flag), and in the tutorial every menu but File (0x44d018; enabled again when the tutorial ends, 0x44d0f5; F37.12). The routine also sets check marks: on 513–518 for the tax level, as command 513–518 itself does (0x435d61), and on 991–994 for the debug flags 0x4d1d10–0x4d1d1c. None of these is an item of the menu and nothing adds items (UI U3.2), so no check mark ever shows.

[.394762] F37.3 Help dialog (Exe; dialog 10300 "Deadlock Help", 0x43b9d9(parent, topic, entry), proc 0x43b971, display 0x43b4d7). The help is a tree of 215 entries of 28 bytes: the root "On-Line Help System" (0x47f124), 12 topics (0x47efd4: Interface, Colony Upkeep, Resources, Technology, Buildings, Military Units, Unit Orders and Missions, Diplomacy, Events, Black Market, Racial Abilities, Strategy Tips) and 202 entries under them. The table holds 216 records (0x47d9a0-0x47f13f): the one more is Time Dilation’s entry (0x47ec00), which lies outside the Technology topic’s count (F37.5). An entry holds three string numbers (name, side-panel text, body text; RT_STRING 1–687, of which 160 to 162 are empty or absent: the root 595–597, the topics 598–633, Time Dilation's entry 502–504; the help texts 547–567 and 667–681 have no entry, so they never show: Hurricanes, Sea Beast, Transportation Strike, Torrential Seas, Bumper Harvest, Baby Boom, Fanatical Troops, Juggernaut, Sabotage, Steal Resources, Disbanding Units, Torrential Skies), a narrator clip (+6; the root and the Help Button entry hold 1353, the first NOPEN clip, so they play a random NOPEN clip, .278820), a picture (+8: a sprite frame record, 0 in 59 entries; shown beside the text with the chosen child's picture, or with the parent's picture for an entry without children, 0x43b40e), button flags (+0xc: 0x10 Previous, 0x8 Next, 0x4 Overview, 0x2 Detail; bit 0x1 is set in every entry and never tested), its children (+0xe), its parent (+0x12), its number of children (+0x16) and its place among its parent's children (+0x18; 0 in the exe: InitHelp 0x43b318, run by the main routine before every start menu (0x443081; after a game the program goes back to 0x443064, 0x443455), numbers the 12 topics and their children, so Time Dilation's entry keeps 0, and its Previous opens the Technology topic's last entry, Transporters, and its Next the second, Synthetic Fertilizer). When the small-sprites flag 0x47fa80 is set, InitHelp also clears the pictures of the Technology topic's 34 entries (Time Dilation's stays). An entry with children lists their names; one without shows its side-panel text. Detail (or a double click) opens the chosen child, Overview goes to the parent with the entry left selected in its list and that entry's picture shown (row = the entry's place +0x18, 0x43b93b-0x43b948; every other way in selects row 0), Previous and Next step through the parent's children and wrap around, Enter presses the default button, Done (2), and closes the dialog (0x43b95c); the procedure's case for id 1, which would open Detail when there are children and Overview otherwise (0x43b94f), never runs, because template 10300 has no control 1 and nothing posts that id (UI U6, Command cases without a control). All four buttons are always shown; those a page has no use for are grayed (EnableWindow, 0x43b62b-0x43b696): topics can use all four, the 202 entries all but Detail, the root only Detail. The Interface topic's 25 entries name the main screen's parts: Treasury, Turn Readout, the Combat, Statistics, Technology, Events, Send Message, Black Market, Taxes, Morale, Toggle Resources/Military Units, Buildings, Demolish, Zoom In, Zoom Out, Help and End Turn buttons, Colony Colors, Moving Units, Territory Population, Satellite View, Population Bar, Technology Bar, Colony Stockpile Box and Settlement Labor.

[.396294] F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where known: 5000 Minister Stats (Debug); 8800 Command Code Input; 8900 start menu (0x45e01e); 8950 Game Style; 8975 Multi-Player Setup (0x45b0fc); 8980 Enter Name; 9000 Game Options (setup); 9050 AI Task Forces; 9100 Modem/Serial Link Configuration; 9200 Join a Network Game; 9700 Planet Type (0x43d678); 9750 World Creation; 9800 Select Your Race; 9850 Approaching Gallius IV; 9875 Select Your Landing Site; 10000 About Deadlock; 10100 Event Log; 10150 Current Events; 10200 Oolan's Advice (advisor question, 0x43694d); 10250 Assign Research Project; 10300 Deadlock Help; 10400, 10401, 10402 message boxes with 3, 2 and 1 buttons; 10500 Save Game prompt; 10510 Show Video; 11000 Set Tax Rates; 12500 and 12600 Building Production; 12700 Build Unit; 12800 Select Building (Build button 0x4360c6, settlement view only); 12900 Unit Orders; 13000 Choose Your Poison (black market); 13050 Trading Materials; 13100 Personal Settings; 13400 Statistics; 13600 Send Message; 13700 Global Production; 13900 Black Market Resources; 14100 Transfer Materials; 14200 Budget Allocation; 14500 Message Viewing Options; 18000 Game Options (view); 18200 Custom Difficulty Settings; 18300 Territory Morale; 18400 Deadlock Sales Pitch; 18500 Downloading Save Game; 20000 Starting MPlayer Game Session. How they are opened (session 82, scan of every call): each dialog is made by DialogBoxParamA (modal, 74 calls) or CreateDialogParamA (modeless, 10 calls: 9850 twice, 18500 twice and six boxes on template 10400), and the exe imports both from BWCC32.dll, not from USER32 (from the Windows copy of BWCC32.DLL, both copy the template unchanged and hand it with the game’s dialog procedure to USER32’s DialogBoxIndirectParamA and CreateDialogIndirectParamA, RVA 0x1abdd and 0x1ac31; UI U6 Dialogs, How the dialogs are made); it imports no other function that makes a dialog from a template. 47 of the 48 templates are opened; no code opens 20000. There are 60 dialog procedures: template 10400 is used with nine (the message box 0x45a575, which also serves 10401 and 10402, and eight waiting, progress and offer boxes: 0x45b64b, 0x45f184, 0x4559b6, 0x455b24, 0x45a6cc, 0x44214a, 0x45541a, 0x4551f4), 9875 with five (0x427297, 0x457f11, 0x455879, 0x45ca9b, 0x426593), 10200 with three (0x42abf6, 0x43694d, 0x44d2cf), 10250 with two (0x45b091, 0x4279cc), 12700 with two (0x447db0, 0x427f24), and 12500 and 12600 share 0x457aaa; three more procedures are opened by nothing: 0x410c99 (an MPLAYER joining box), 0x43d0a8 (a name-entry box) and 0x45f0d7 (a territory picker). Outside the templates Windows draws two kinds of dialog itself: the file dialog of the save and load commands (0x43834f, Appendix Save file layout) and eight MessageBoxA calls (0x41126e and 0x4113ca Mplayer sound 'Warning', 0x422096 'Army list validation error', 0x445192 'Bad Game File', 0x445580 'Player Disconnected' with Yes and No, 0x44eb67 and 0x44ec16 wave-device errors, 0x464b98 the runtime library's error box). Every call with its parent window, procedure and parameter, and every procedure's message handlers, are in the rewrite data file dialogs.json (opening).

[.398272] F37.5 Research dialog (Exe; dialog 10250 "Assign Research Project", init 0x45ac91, commands 0x45af0f; Reports: Research Report, F4). The list holds every technology the local colony can see (technology record +0x2 has the colony's bit; Formulas 24), in technology number order, with the current research (player +0x3a) selected when it is listed (its row, technology +0x4, is not -1); otherwise row 0 is selected while the panel still describes the current research (0x45ae86-0x45aefb). So after message 60, whose research is the technology the artifact has just given, already known and out of the list (.136815), OK sends row 0's technology, since it differs from the research at opening (0x45af86); with no current research, row 0 is selected and described. Beside the list, the selected technology's panel (0x45aae7) shows its name, Research Cost (technology +0x1e), Months To Complete and Leads To. Months To Complete is the cost less the colony's progress on it, divided by the colony's research points per turn (player +0x3c) and rounded up (0x44dd4f): "1 turn" or "n turns" (n with thousands commas, 0x441405, while Research Cost is written with none, 0x45ac23), and "Never" when the colony has no research points (result 0) or the progress equals the cost exactly (result −1); when the progress is above the cost (a learned technology whose last turn of research passed its cost, L-14 .209921) and the points are above 0 it shows "1 turn" (0x44dd8a-0x44dd9d). Leads To names the first three of its follow-on technologies (+0x20, +0x22, +0x24), a single space for an empty slot (0x4af182). When nothing is visible, research is set to none (0x445e48 with 0), the dialog is ended with 0 and, still inside its opening, a message box titled "Research Report" says "We have studied all the technologies that are known to us. There is nothing more to study." (OK alone, picture 0x481c2c; 0x45ae51-0x45ae81); the opening then goes on (selection, panel, centering) before the dialog closes, and its result 0 is not Cancel's 2, so the handler of messages 46 and 47 sends no automatic choice. With no current research the panel is then filled for technology -1, the 40 bytes before the technology table (0x498bbc), since the empty list's selection reads as -1 (0x45aedb-0x45aefb); nothing of it is seen, as the dialog has ended. The Research Report and message 65 reach this when nothing is being researched, nothing is visible and Time Dilation is not known: the automatic choice then gives Time Dilation (0x44ddb9, F24.2), which is not listed. The Research Report (0x43561d) opens the dialog only when something is being researched (player +0x3a not 0) or the automatic choice finds a technology (0x44ddb9, F24.2; the pick is only tested, not stored); otherwise no dialog opens and no clip plays: a message box titled "Good News!" says "We have researched all of the technologies we can. The planet will soon be ours!" (0x4356cc-0x4356e1; box type 4, template 10402, picture 0x481b2c). OK: with no selection the automatic choice picks one (0x44ddb9, F24.2); a choice other than the current research is sent (0x445e48). Cancel closes without a change; in the tutorial it (and Esc and the close box) is refused and the current message is shown again, so the dialog closes only by OK (0x45afb3-0x45afc1, F37.12). Opened by an event message (OK in the Events box), the handlers differ: for messages 46 and 47 Cancel sends the automatic choice at once (0x44ddb9, 0x445e48; 0x436bb8-0x436bd1); for messages 60 and 65 the dialog's result is not read (0x436c57, 0x436cd8), so the research stays as it was: after message 60 it is the technology the artifact has just given, already known, which the automatic choice of the same turn start replaces right after the Events box (0x442b65 at 0x443229, F24.2); after message 65 it is none, since the dialog opens then only when nothing is being researched (0x436c88-0x436ca6), which that choice replaces only when its lab test holds and the empty slot (technology 0) is marked known for the colony, as in F24.2 (0x442b89-0x442ba0). Buying from the Skirineen the technology being researched also opens it, for the buyer only and after that technology's help entry, when the automatic choice finds another technology (0x4275ed, 0x427651-0x42767d); that result is not read either (0x427682), so after Cancel the research stays the bought technology, already known, which the automatic choice at the next turn start replaces (F24.2). Advice opens help entry t − 1 of the Technology topic for the selected technology t (0x43b9d9(dialog, 3, t − 1)); it first closes the advisor box's movie (0x4542a7), and after the help call it picks a clip of situation 0 with one first-generator draw (0x42a9e8), also in the tutorial, and plays it in the advisor box only outside the tutorial (0x45b003-0x45b034); with no selection Advice does nothing (0x45afe2). The Technology topic lists 34 entries (technologies 1–34); Time Dilation's entry (0x47ec00) lies right after them, outside the topic's count, so it is reached only through this Advice button and never appears in the help list.

[.399531] F37.6 Main window and toolbar (Exe; window classes 0x4408e1; main window proc 0x445199; toolbar proc 0x44c61f; button lists 0x480c84 world, 0x4810a4 settlement, 0x4814f4 battle, 48-byte records, picked by view at 0x43be42). The main window holds the toolbar along its top and the map area below it, with scroll bars; balloon help windows open over it. Two 66 ms timers drive the game loop (0x444445): the main window's timer 1 (set at 0x444374, its WM_TIMER at 0x445297) and, from when play begins and the map-area window is made (0x4427c1), that window's own timer 1 (0x42568e), each of whose ticks first runs the same step (0x4257c9, call at 0x4257cc) before the map area's own work. The two fire independently, so during play the step runs about twice every 66 ms (the cell 0x5728c0 only stops one call from running inside another: each call first advances the movies (0x454266), also a call made inside another, as from the message loop of a modal box opened by the tutorial step or by a received command; the rest runs only when no other call is running, in this order: the sound tick (0x44e7fa(0); its test that 0x4a009c is -1 always passes, since nothing writes that cell), the network service (pointer 0x574930), the tutorial step machine (0x44d4c6), balloon help while the main window is the active window (0x4263d3), every received command waiting in the ring, one after another until it is empty (0x446b9e, applied by 0x44717a, .117639), and last the copy check (0x42fe65)), and what it runs (the tutorial step machine, balloon help, the copy check) counts about twice as many ticks per second (from the code, not timed in play). Closing the window once a game has started (turn > 0) asks first: outside Mplayer (0x4b4cac is 0) in the full version, so in a single-player game and in any network game not launched from Mplayer, a TEN game included (0x4443c2-0x4443d6), the Save Game prompt (dialog 10500; only Cancel keeps playing; Yes saves, and a failed save keeps playing; No, or any other result such as -1 when the box cannot be made, ends the game without saving, 0x4443f7-0x44440c, unlike New Game, which keeps the game on any result but No and a successful Yes), otherwise a yes/no message box (0x481b1c); then the game ends (0x4443b5). Toolbar buttons call their routines directly, not through menu commands. Each record holds the help entry, the tooltip name, a button id, a flags word and the routine. A button ignores clicks while the busy flag 0x47fa90 is set or while it is disabled (flag 0x4000). The two toggle buttons (Toggle Units/Stockpiles, Pause Battle) act when pressed; the others act on the release of the left button, which runs the routine of every item under the pointer that shows pressed and has the pressed id (0x44c4f1-0x44c515), not of the button that was pressed: most buttons share id 0 (UI U2.2), so pressing Combat Report, moving onto Colony Stats. Report and releasing there opens the Colony Stats. Report. Neighboring items share one pixel column (UI U2.3) and no walk over the items stops at the first hit (press 0x44c375, release 0x44c48b, right-click 0x44c40b): a press on that column presses both items and the pressed id becomes the right-hand one's, and a toggle there acts at once, so a press between End Battle and Pause Battle presses End Battle and toggles Pause Battle; a release there over two pressed buttons with id 0 runs both routines, the left one first (Combat Report and Colony Stats. Report, Replay Battle and End Battle; the second runs only while the pressed id is still the same, 0x44c4f5, so not when a battle was watched from the Combat Report and a left-button release in the toolbar in that time cleared the id, 0x44c547); a right-click there opens both help entries one after the other. The toolbar does not take the mouse capture, so when the left button is released outside it the pressed id (0x4816d8) stays, and a later left-button release over a button with that id (a press begun in another window) runs its routine; the next left-button release inside the toolbar clears the pressed id (0x44c547). Right-click opens the button's Interface help entry even when the button is disabled; battle buttons have none. In the tutorial each new toolbar starts with every button disabled (0x44c7a0(999)), and the tutorial enables buttons by id.

<!-- table .400844 rows .400845 .400924 .400986 .401028 .401084 .401151 .401213 .401269 .401335 .401404 .401462 .401529 .401641 .401750 .401843 .401923 .402004 .402080 -->
| Button | World | Settlement | Routine | Right-click help (Interface entry shown) |
| --- | --- | --- | --- | --- |
| Treasury readout: credits and " Cr." | Yes | Yes | — | Treasury |
| Turn readout | Yes | Yes | — | Turn Readout |
| Combat Report | Yes | Yes | 0x4357dc (F2) | Combat Button |
| Colony Stats. Report | Yes | Yes | 0x435959 (F3) | Statistics Button |
| Research Report | Yes | Yes | 0x43561d (F4) | Technology Button |
| Events Report | Yes | Yes | 0x4371e8 (F5) | Events Button |
| Send Chat Message | Yes | Yes | 0x43597b (F6) | Send Message Button |
| Contact Black Market | Yes | Yes | 0x4359ac (F8) | Black Market Button |
| Set Tax Rates | Yes | Yes | 0x43364c (Alt+T) | Taxes Button |
| View Territory Morale | Yes | Yes | 0x433884 (F37.9) | Morale Button |
| Toggle Units/Stockpiles on Map | Yes | — | 0x435a36: flips 0x47fa98 and redraws | Toggle Resources/Military Units |
| Start Construction | — | Yes | 0x4360c6: Select Building, dialog 12800 | Zoom Out (should be Buildings Button) |
| Demolish Building | — | Yes | 0x433abe (Formulas 36) | Help Button (should be Demolish Button) |
| Zoom In to Settlement | Yes | — | 0x434f00 | Buildings Button (should be Zoom In) |
| Zoom Out to World View | — | Yes | 0x434f00 | End Turn Button (should be Zoom Out) |
| Help | Yes | Yes | 0x435a8b (F37.7) | Demolish Button (should be Help Button) |
| End Turn | Yes | Yes | 0x4356eb (Alt+E) | Zoom In (should be End Turn Button) |

[.402156] The right-click help of the last six buttons is off: their entry numbers (11–16) follow the help strings' order, but the help list puts the entries in another order, so each shows a neighboring entry. The battle toolbar (during a Combat Report replay) has Replay Battle (0x452ff6: restart), End Battle (0x453013: run the rest of the battle at once and show the result; the remaining ticks still make every playback effect, with its sound and its first-generator draws (.729853), all within this one call, and the effect sprites made are freed only by their own animation (0x421d54), which does not run between those ticks, or, when attached to a unit’s sprite, with that unit when it leaves the field (0x42e463) or, for an aircraft, a warhead or a ship only, when it is destroyed (0x42d0a2-0x42d0bd; 0x421841), while a destroyed ground unit’s sprite and the effects attached to it stay, so once no sprite slot is free (at most 149 sprites) later explosions and hit effects are not made and make no draws and no sound (0x453030-0x45303e); it does not look at Pause Battle, so it also runs a paused replay to its end), Pause Battle (0x45306a: toggle 0x57e838), Previous Battle and Next Battle (0x453072, 0x45309f) and Exit Battle Report (0x452f5a: back to the view, territory and stats-bar setting saved on entry). Previous and Next step through the turn's battle list (0x4d03c4, 0x68-byte records, count 0x4bfdb8) to the nearest battle the local colony fought as defender (+0x6) or attacker (+0x8); Next also stops at battles in which the colony only had units as a third side (bit in +0xa, set for the owner of every unit put into the battle, 0x42bdbf-0x42bdcc); with the developer see-all switch (0x4d1d14) on, both stop at every battle (0x452e27, 0x452e70); each is disabled when there is none (0x44c867). The Combat Report itself (0x4357dc, not in battle view): when no territory has a battle the local colony can watch (0x42f6c7), a message box titled "Good News" says "There aren't any battles to watch this turn." (0x43593a-0x43594f; box type 4, template 10402, with the empty Event Log's picture, frame 8 at 0x481b5c, not the Oolan's Advice picture, frame 9) Otherwise a territory picker opens (template 9875 with proc 0x457f11, titled "Combat Reports"; marking 0x457d00) with those territories highlighted: every territory starts not selectable (flag 0x4 of +0x1c, 0x457d17) and becomes selectable when its battle can be watched by the local player (0x42f6c7) or, with the developer see-all switch 0x4d1d14 on, by player 1, 2, 3, 4, 5 or 6, tried in that order (player 0 only as the local player; 0x457d81-0x457dd0). View Combat replays the first such battle in territory order (with the developer switch on, the first record of the battle list, 0x4357f1-0x4357ff); double-clicking a highlighted territory replays its battle (looked up for the local player only, 0x43589e-0x4358ad, so with the developer switch on nothing starts when only another player could watch it); a single click only selects. During a replay every top menu but Map is grayed (F37.2).

[.403551] F37.7 Right-click help and Advice buttons (Exe; map area 0x425b7d, screen parts 0x424ff8 with five rectangles at 0x477edc; all open the help dialog of F37.3 at the place named as topic: entry). Right-clicking the map area does nothing in the tutorial (0x499c20) or the battle view. World view, on a map cell (0x43417e): a territory marker → Interface: Territory Population; another map object → Resources: Transporting Resources when the stockpile display is on (0x47fa98) and the territory is the local colony's own (seen level 4), else Interface: Moving Units; an empty cell → the terrain's Colony Upkeep entry (table 0x478040: Oceans, Plains, Forests, Swamps, Mountains). Settlement view, on a grid square: a building → Buildings: Production Bars; a square with a bonus (square +0x144) → Colony Upkeep: Square Bonuses; any other square → Colony Upkeep: Settlement Ground Types. The other screen parts: satellite view → Interface: Satellite View; population bar → Population Bar; technology bar → Technology Bar; stockpile box → Colony Stockpile Box. Toolbar buttons: F37.6.

[.404628] Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes Button; Send Message → Diplomacy: Sending Messages; Choose Your Poison (black market) → the Black Market topic; Black Market Resources → Black Market: Buying/Selling Resources; the black-market technology list (template 10250, proc 0x4279cc) → the Technology topic's entry for the selected technology (topic 3, entry technology - 1), or the Technology topic itself when no row is selected (0x427927-0x427952); Buying Technology (Black Market topic, entry 1) is opened only by id 9, which that template has no button for, so it never opens there; the black-market information picker (template 9875, 0x426593) → Buying Information; the black-market unit list (template 12700, 0x427f24) → Buying Military Units; Assign Research Project → F37.5; Select Your Race → the Racial Abilities topic; Select Building → the Buildings topic; Event Log and Current Events → the Events topic; Select Your Landing Site → the Colony Upkeep entry for the selected territory's terrain (table 0x4af2cc, the same values as 0x478040); message boxes (0x45a5fc) → the place their caller passes (0x45a458; never used: no call asks for an Advice button, and in the one box that shows one all the same, 0x434048, it only closes the box, UI U8.1). Statistics' Advice shows a message box instead: "Use this dialog box to look over your colony and anything you know about other colonies." plus a note that double-clicking buildings or units gives them orders. Unit Orders' Advice (0x456784) shows a message box too, titled "Oolan's Advice", with OK alone and no help place: "You can rename your units and give them battle orders and missions. Battle orders control how they behave in combat. Unit missions allow them to perform special actions."; so does Building Production's Advice (0x45755f): "Distribute your production between the available tasks by clicking and dragging the blue bars. As new technologies are developed new tasks become available."; so does Build Unit’s Advice (template 12700, 0x447c02-0x447c17), but its text cell is one off, so it shows only “%d Labor” (0x4a1900) instead of its help text (0x4a1904); none of the three tests the tutorial. Global Production and Budget Allocation: Advice does nothing. The Help toolbar button opens the help root, then, unless 0x478538 is set, a 1 in 3 chance plays a random Oolan line (0x42a970(8, 3, −1)). Buying a technology from the black market opens that technology's help entry for the buyer at once (0x4275ed).

[.406075] F37.8 Command codes and unused commands (Exe). Ctrl+F1 (command 961, 0x444a4a) works only in a single-player game (0x47fab0 = −1) of the full version: it opens Command Code Input (dialog 8800, proc 0x444894). OK reads the first 62 characters typed, turns a–z into capitals and compares the whole text with five codes in this order; it must equal one exactly, so a space before or after it makes it wrong (data file menus_keys.json, command_codes): MAKE IT SO adds 100 of each of the ten resources to the colony's home territory (player +6) and 5,000 credits (0x4447b3), and does nothing at all, credits included, when the colony has no home territory (+6 = −1); GHOTI learns the technology being researched at once (0x44de3b, Formulas 24; it posts no message 46, which only the research step 0x44df27 posts, 0x44df80; with nothing being researched that is the empty slot 0) and stores the pick of F24.2 (0x44ddb9) as the next project itself, without command 32 (0x444853); FRODO sets the population of every territory of the local colony to its housing room (0x43f788; 0x444829-0x44482f), lowering it where the colonists are more than the room, and to 0 in a territory with no Housing, Apartment Complex or Luxury Housing, finished or being built and reassigns its labor (0x4281d3; 0x444805); TOUCHE opens Show Video (dialog 10510); SAGE RAT gives the message box "Nice try, but that special code is not authorized under section 4.2.5 of the secret code police manual." (titled Pied Piper Sentinel); any other text does nothing and gives no message, and neither do Esc and the close box (the dialog has no Cancel button). Ctrl+F1 and the codes work in every view, the battle view included. Commands 962 (FRODO) and 963 (GHOTI) run the same routines directly, but no key or menu item sends them. Command 610 (0x434b45; no key or menu item, but Shift-pressing the selected unit on the world map runs the same routine, F37.13) cycles the selected unit (0x4d1e70): it selects the next unit of the same category (sea categories 0x430b7a on ocean, land 0x430dea) in the current territory (0x478014), wrapping to the first. The units cycled are those the local player sees there (0x430e4c) on the selected unit's side: the territory owner's units when the selected unit's owner is the territory's owner, otherwise every unit there that is not the owner's, other colonies' units included, since there is no test of the local player (0x434b8f-0x434b98, 0x434bc1-0x434bca); a unit so picked becomes the selected unit, and the Shift press then marks its reach with its own owner (0x434e12-0x434e2d). Delete (411, 0x433690) tests no owner either, so after OK such a unit of another colony is disbanded (0x44575c); command 20 carries that unit's owner as its player (0x446945), and the owner's own machine (the host, for a computer colony) never applies a received command of that player (.175729), so that machine keeps the unit unless it made the deletion itself (a host deleting a computer colony’s unit disbands it at once): the deleting machine broadcasts command 20 (0x4469e5) and then disbands the unit itself (0x445777), and every other machine disbands it when the command reaches it, which rests on the network library (excluded; for a computer colony’s unit the send first waits on it, 0x44697b-0x446996), so that part is not checked in play. Two machines run from the code (2026-12-22) gave this result; the machines’ games then differ and go out of step (“Random Numbers out of sync in NetSyncDone”). The counter 0x47a720 goes up by one and gives the position; when no unit is at it, it goes back to 0 and the first unit is taken, or the selection is cleared when there is none (0x434bb5-0x434bdb). The category is the selected unit's, worked out by the current territory's terrain (0x434b68). The current territory need not be the pressed unit's: a press makes its cell's territory current only after it acts (0x434ee8), and a press on a territory marker keeps the selection, so after a unit in one territory is selected and another territory's marker pressed, Shift on the selected unit picks position 1 of that other territory's units of the category (the hit test 0x43417e has reset the counter, the territories differing), or its first, or clears the selection when it has none.

[.407192] F37.9 Dialog contents (Exe). Territory Morale (dialog 18300; View Territory Morale button 0x433884, proc 0x4336f6): only for the current territory, and only when it is land with population (else "Territories must have population before they have morale.") and the local colony's own (seen level 4; else "You may only view the morale of settlements that you own."). Title "Morale in <territory>". It shows the current morale (terr +0x27) and the forecast (0x43fd2c), then the signed modifiers from the morale components of Formulas 6, numbered as 0x43fd2c stores them after the current morale at 0x4dd898 (1 overpopulation, 2 food, 3 minus the patrols, 4 tax, 5 suppression, 6 culture, 7 art): Over population (component 1), Starvation (2), Taxation (4), Military Presence (3 + 5, patrols and suppression), Culture and Art (6 + 7); when the culture component is at its cap of 25 the line "Culture at Maximum" shows. Global Production (dialog 13700, command 351, proc 0x45db21): six building kinds (Farm, City Center, Surface Mine, Factory, Nuclear Plant, University; table 0x4af3bc) with the production bars the colony has for each, plus Build Units and Upgrade bars, drawn from fixed starting values; clicking a bar moves it (0–100, 0x45d855) but the value is never stored or applied, and OK and Cancel both only close the dialog: it is not a working feature. Budget Allocation (dialog 14200, command 352, proc 0x45b705): six minister panels (Labor, Commerce, Government, War, Defense, Technology) with Allocations buttons and an Enable Ministers box; its code only places (0x441339) and closes the dialog, so it changes nothing. Statistics (dialog 13400, F3 or the Colony Stats. Report button, proc 0x458d61): one list (control 6) filtered by race boxes (bit mask 0x4af04c, bit n for race n, not for player n: a colony goes by its race, 0x45806e-0x4580a5, a unit by its owner’s race, 0x45829d-0x4582bb) and by kind: territories, buildings, units, research (mask 0x4af050); double-clicking one of the local colony's buildings or units in the list opens its orders (0x4584b5). Send Message (dialog 13600, F6 or the Send Chat Message button, proc 0x45d1d0): the type is Random Insult, Threat, Brag or Complaint (situations 35–38, clip picked by 0x42aa11) or Custom (typed text, up to 59 characters, the edit's limit set at opening, 0x45d005-0x45d011; a line break typed with Enter takes two of them); recipients: one box per opponent, named by its race in player-number order, the template's Opp. 1–6 boxes left over being removed (0x45cef6, UI U6), with Select All and Clear; Send first keeps the type and the recipients in the local colony record (+0x39, and +0x38, the mask's low byte only, which the next opening reads back with its sign, 0x45d08a-0x45d0a3, 0x45cfcc), then passes the message to 0x42b204 for the chosen colonies (mask 0x47fb74), also when no box is ticked: a Random type after its clip pick's first-generator draw (0x42aa11, 0x45d0f0-0x45d120), Custom with the edit's text, and with an empty edit nothing is sent but the dialog still closes (0x45d0c0-0x45d0e6); Select All sets every bit of the mask but the local colony's, those of players not in the game and bits 7 to 31 included (0x45d185-0x45d194); View Sent Messages (box 21) lists nothing: it is the local colony's own bit of that mask (the seventh box slot 0x57f60c holds the local player, 0x45cf5f; clicking it toggles that bit, 0x45d16c-0x45d17d; Select All and Clear leave it as it is, 0x45d185-0x45d1b7), and when it is set the message is also played or shown on the sender's own machine (the message players 0x42ad8b and 0x42aefc test the local player's bit, 0x42ada5-0x42adb4). Set Tax Rates (dialog 11000, Alt+T or the Set Tax Rates button; proc 0x45e681, init 0x45e476, commands 0x45e517): the colony level panel is headed by the race name over "General Tax Rate" (text 8, 0x45e4c0-0x45e4e0; the dialog's caption stays the template's) with six buttons for the colony level (player +0xb, none to oppressive). The lower panel, "Tax Adjustment for: <territory>", starts on the current territory (0x478014) and offers −1, 0 and +1 only when the local colony's seen level of it is 4 (0x45e30e), with no terrain test, so an owned ocean territory gets them too, and with the developer see-all switch (0x4d1d14) on every territory does; otherwise the heading is the territory's name alone, the buttons and readouts are hidden and text 17 "You can only tax land territories that you own." shows (0x45e3f9); with no current territory (0) that panel shows the name text of territory record 0 (0x4f241e). Next and Previous step, wrapping, to the next or previous territory in number order whose owner (+0x20) is the local colony and whose terrain (+0x21) is not ocean (0x45e154, 0x45e1b0); from a territory shown without the buttons they do not start from its number: Next tests 2 up to the territory count, then 1, and Previous tests the count − 1 down to 1, then the count (0x45e16a, 0x45e1c6); with none, nothing changes. Readouts (0x45e209): Local Revenue (that territory's tax this turn, F7.1) and its Morale Effect (the tax component of morale at its level, Formulas 6); Total Revenue (the colony's tax income over all its territories, 0x43f4b5) and the morale effect of the colony level. Each button writes its value at once into the game's own records, the colony level (player +0xb) or the shown territory's adjustment (+0x26), and the readouts are worked out again (0x45e612-0x45e638), with no command and without the toolbar refresh that OK's colony-level command makes (0x435d3e); the dialog saved the colony level and every territory's adjustment when it opened. OK sends command 33 with the colony level, then command 34 for each territory of the local colony whose adjustment changed (0x445ed8); Cancel puts the saved values back. Advice opens Interface: Taxes Button. Building orders (0x433f8f; from the settlement view or a Statistics double-click): only for a building in a territory the local colony owns (seen level 4); otherwise Oolan says "You are not able to change the production of your opponent's buildings. However, congratulations on your clever idea!" A building whose materials are all in (+0x2 bit 0x2) opens Building Production (dialog 12500 when its type has a fifth bar, bar 4 (building table byte 28 not 0, 0x433fce), else 12600; proc 0x457aaa). A construction site still waiting for materials opens instead a box with the building's name (dialog 10400; init 0x45b4b0, commands 0x45b3d0): under "Materials Collected", each resource the building costs as delivered / required, the delivered amounts being the site's own stock (+0x30) and the required ones its price (a City Center's from the City Center count stored when it was placed, 0x429641; others the colony's current price, 0x4295cd, Formulas 17). Iron shows as metal value: iron + 5 × steel + 5 × endurium + 10 × triidium (0x443684). A Shut Down box switches the site off or on (command 26, B5); Advice explains that the site needs its materials before labor can be assigned and that they are imported automatically as they become available.

[.409912] F37.10 Personal Settings and balloon help (Exe; dialog 13100, command 150 0x435a47, proc 0x45d73c: init 0x45d3e9, commands 0x45d51a). The dialog edits a working copy of the interface settings; OK copies it back, Cancel drops it. Copying back only writes the settings (0x45d5b9-0x45d5cb): switching Sound Effects On off stops no effect or ambience sound already playing, and switching Background Music On off does not end the track playing; it only keeps new tracks from starting (0x44f60b) and stops the feeding of the track (0x44e6e6). Every setting is saved in DEADLOCK.PRF (F29.2). Settings and defaults: Sound Effects On (0x47fad4, on); Background Music On (0x47fad0, on); beside each a volume readout that sets the volume where it is clicked or dragged (0x45d274; sound effects 0x47fb40, default 127; music 0x47fb3c, default 100; a click or drag x pixels from the readout's left edge stores min(100, x × 100 / (width − 1)) × 127 / 100 (0x45d293-0x45d2cc) and the readout shows the stored value × 100 / 127 as a percent (0x45d379-0x45d39c), each division rounded down, so the percent shown can be one below the one clicked (a click at 50% stores 63 and shows 49%; the music default 100 shows 78%)). Volume changes take effect at once and Cancel does not undo them. Video Playback On (0x47facc, on; the tutorial forces it on); Video Subtitles On (0x47fae8, off: the transcript is shown over the video, 0x45384b); Use Enlarged Talking Heads on Hi-Res displays (0x47fadc, on: talking heads drawn at double size, 0x453eb3; written to DEADLOCK.PRF but never read back, so each start resets it to on); Use Large Cinematics (0x47fae0, off: read at startup, 0x43cb8a, and at each victory or defeat movie, 0x454500, to choose the large video files); Force Small Sprites (0x47fac8, off: building animations are not loaded, 0x442d5c). Every click of Force Small Sprites, on or off, shows a message box titled "Sprite Options": "Changes to this setting will not take effect until you re-start the game." (0x45d6f4-0x45d710), also when the change is then undone by a second click or dropped by Cancel. Before each start menu (0x442c84, called at 0x443070, so at startup and again after every game that goes back to the menu), when it is off, the computer's physical memory in whole megabytes plus 1 is below 12 (less than 11 MB; 0x442cd9) and group 31's frame 1 is not empty (width word 0x489d10 above 1; 170 in the exe, 0 once small sprites have been applied), the game offers to switch it on ("Possible memory shortage"): Yes switches it on and applies it at once, No switches it off, so a player who answers No is asked again each time (0x442ce2, 0x442d46-0x442d57). Settlement Detail: No Detail, Really Low, Low, Medium, High (0x47fad8 = 0–4, default High). No Detail fills the settlement view with one flat color per terrain (0x480c50); Medium adds a ground layer (0x4496e9) and High one more (0x4497d7). Changing the detail while in the settlement view redraws it after OK. Balloon Help Enabled (0x47faec, on). A further setting, 0x47fae4 (control 0x12, which the template does not have), is copied and saved but nothing uses it. Advice shows "This dialog allows you to adjust your sound and display preferences. These will be saved and automatically restored the next time you play."

[.411938] Balloon help (0x4263d3, run on the ticks of the game timers, F37.6; window XenoBalloonWnd 0x4260ee, text 0x4261de). When it is on and the mouse rests for 5 ticks (about a sixth of a second during play, since the step runs on both 66 ms timers, F37.6), a balloon opens beside the cursor. Its text is the first that applies: the tooltip name of the toolbar item under the cursor, for every item whose button id is not −1, whatever its kind and flags (0x44c701): buttons, disabled ones included, and the treasury and turn readouts (ids 1 and 2) give their names, and only the gaps (id −1) give none; a screen part: on the satellite view the territory's terrain and "Owned by:" the owner's race, Nobody, or Unknown when the local colony's seen level of it is 0; on the population bar nothing over the left 32 pixels (the icon box), "Happy Colonists" from 32 to 91 pixels in, and from 92 pixels "Unhappy Colonists" only when the local colony has unhappy colonists (0x42455c), else nothing (0x42562b-0x42565f); on the technology bar nothing over the left 32 pixels, "Current Research Project" above half the part's height (rounded toward zero; the name line) and "Research Progress" from there down (the progress bar; 0x425661-0x425684); on the stockpile box the resource's name and "stockpile" when the point is inside the 24 × 24 square from one of the ten icons' kept places (0x4bf6a0, 0x4bf6c8; tried in table order 0 to 9), and nothing between the icons (0x4255c3-0x4255f7); on the landing screen, the landing-site text (F29.1). On the landing screen's map a right-button press opens the balloon at once, without the 5-tick rest and whether balloon help is on or off (0x47faec is not tested), and every other button message the map passes on (left press, release and double-click, right release and double-click) closes it (0x45c8e5: 0x45c8f4, 0x45c8fb). The step runs only while the main window is the active window (GetActiveWindow, 0x44447b-0x444488), so while a dialog or another program is active no rest is counted and the timer opens no balloon, and every balloon the timer opens is a child of the main window. Each tick on which the pointer has not moved since the last tick adds 1 to the rest count while no balloon is open, and the balloon opens when the count reaches 5; each tick on which it has moved takes 1 off, not below 0 (0x426401-0x426434), so after a short move fewer than 5 still ticks open it again (resting 4 ticks, moving for one and then 2 still ticks open it). Switching balloon help off closes an open balloon at the next tick on which the main window is active (0x42644b-0x426454).

[.412799] F37.11 Game Options view and the waiting box (Exe). Reports: View Game Options (command 813, 0x4335d1; dialog 18000, proc 0x433420) only shows the game's settings: Cities required to win (fixed when the game started, 0x57e870), Racial Abilities (the name of option 0x47fb88 from the 10-name table 0x4a1410, 0x433524-0x433529, so every choice of the Game Options dialog: Standard abilities, No abilities, All have best, All use ChCht, All use Cyth, All use Human, All use Maug, All use Relu, All use Tarth, All use Uva Mosk), Human players (types 1 and 2, and unclaimed, −1; 0x4333a0), Computer players (type 3 and up, 0x4333d7), AI skill level (Hog Tied to Custom), Fast Production and Random Events (ON or OFF), Last player limit and Turn time limit ("N seconds." or OFF). OK closes it; it has no Advice button. The waiting box (dialog 10400, modeless, proc 0x45f184) opens when the local player ends the turn (0x4356eb) while some colony, computer colonies included (T8), has not, unless another modeless box is already open (handle 0x4dd908 is shared). When the local colony's turn is already ended, End Turn first shows a message box titled "Relax, colony leader." with the text "Your turn has been logged. (You probably push elevator buttons a million times too, don't you)?" (OK, picture 0x481b1c; 0x43570c-0x435721) and then goes on as above: the turn stays ended (0x4464b1 does nothing then) and the waiting box opens when it is not open and some colony has not ended its turn. It is titled "Waiting For Opponents" and says that the turn is not over until everyone presses End Turn or the timer runs out, and that the player can keep working meanwhile. The template's OK and Shut Down buttons are removed. Continue Turn (the Cancel button renamed) takes the end of turn back (command 54, 0x4453e2; T1) and closes the box. Advice shows "Wait for Opponents Advice". The box closes itself when the turn resolves (0x436420).

[.414072] F37.12 Tutorial (Exe; start menu Tutorial button 0x43d2f7 → setup 0x44d018; step machine 0x44d4c6, run by the 66 ms game timer; current step 0x499c34; step table 0x499c3c, 52 records of 10 bytes: times shown, picture group and frame, advisor clip, text string; message box dialog 10200 "Oolan's Advice", 0x44d44d with proc 0x44d2cf). Setup: the fixed game of F29.2 (2 players, 5 City Centers, Random Events on, computer flags 0x8, which game setup then replaces with 0x28 = Hog Tied, F29.2; timers off, racial abilities Standard, the default message switches), the world from 0x499c0c with the random seed fixed at 0 (0x4416ab; the same map every time), top menus 1–5 grayed, video playback forced on, every toolbar button disabled (not by 0x44d018, which ends by enabling every button of the three lists, 0x44c7df at 0x44d0eb, but by the toolbar's list pick, which in the tutorial disables them all, 0x44c1d0 -> 0x44c7a0(999)). Yet each turn's orders begin by enabling every button of all three lists, with no tutorial test, when the settlement-view territory 0x577f7c (kept from the last settlement view) is set and the local colony sees it at level 4 (0x44b09d at 0x4362e8, laid out and drawn at once by 0x44bf9e at 0x4362fd); the buttons stay enabled until the step machine next enables one button (0x44c7a0) or a view change picks a list (0x44c180), so the player sees them all enabled at the start of each turn's orders and, from turn 4, when no step runs, can use every button until the view changes. Opening the settlement view does not enable them in the tutorial (0x44b125-0x44b12c skip 0x44b09d, and the list pick 0x43be42(2) at 0x44b150 disables them all). Each message opens Oolan's Advice with its clip and text (strings 5001–5041, step-table records 22 and 42 both 5017; records 0–4, 21, 28, 38, 44, 46 and 51 hold 5045, a single space; 5037 "Press this button to end your turn." and 5042 exist but no record names them) and Continue, Repeat (plays the clip again) and End Tutorial. Each tick with no box open, the machine waits while the current step's message has already been shown; otherwise it checks the step's condition below, shows its messages, sets the one toolbar button left enabled (0x44c7a0: enabling one disables all others; a view change also disables all, and so does every other new layout of the map area: the relayout 0x4253ce, called from 14 places such as a change of the map area's size (0x4256d7) and Top-down World (0x435b11), picks the view's list again (0x424d2f: 0x43be42 at 0x424e76, or through the settlement and battle layouts 0x44b0d5 and 0x44b346), and in the tutorial the pick disables every button (0x44c1d0-0x44c1de), the one the step left enabled included; no step enables it again, so the step waits on with that button disabled (from the code, not checked in play)) and moves on. A new turn sets the step: turn 1 → 8, turn 2 → 25, turn 3 → 40, turn 4 → 47 (0x44275c); the machine has cases only for turns 0–3, so from turn 4 no step runs (only the 300-tick repeat below). Each step shows step-table records by number (0x44d44d(record), the number pushed as a constant), not always its own: step 25 shows records 24 and 25, step 44 records 44, 45 and 47, step 49 records 49–51; records 0–4 and 46 are never shown. If 300 ticks pass without a new message (about 10 seconds, since the step runs on both 66 ms timers, F37.6; from the code, not timed in play), the last message is shown again, also while a pop-up movie plays: the repeat (0x44d4e3-0x44d4fb) has no video test, unlike steps 8 and 25 (0x44d5bd, 0x44d85f), and comes before the shown test and the turn test, so it runs from turn 4 too; the tick counter (0x499c24) is cleared when a box opens and again when it closes, so the 300 ticks count from the close, and the record becomes the last message only after its box closes (0x44d472, 0x44d498-0x44d49f). Each box first closes any balloon help window (0x42621e) and, once it is closed, the advisor clip window (0x4542a7).

<!-- table .415365 rows .415366 .415421 .415519 .415622 .415714 .415767 .415874 .415978 .416038 .416099 .416179 .416277 .416361 .416406 .416474 .416565 .416629 .416730 .416797 .416852 .416909 .416974 .417076 .417138 .417240 .417305 .417399 .417470 .417583 .417649 -->
| Step | Turn | Waits for | Messages | Button left enabled |
| --- | --- | --- | --- | --- |
| 5–7 | 0 | set during setup (0x44179b) | 5001 choose a race; 5002 the planet; 5003 terrain types | — |
| 8 | 1 | no video playing | 5004 how to win; 5005 toolbar, satellite view, morale; 5006 zoom in | Zoom In |
| 11 | 1 | settlement view | 5007 settlement view; 5008 Start Construction | Start Construction |
| 13 | 1 | Select Building open | 5009 pick the Farm | — |
| 14 | 1 | Farm chosen (others refused) | 5010 place the Farm; the Farm is put on the cursor (0x436018) | none |
| 15 | 1 | a building placed | 5011 City Centers; 5012 Colonizers; 5013 double-click the City Center | none |
| 17 | 1 | the City Center double-clicked (0x434116) | — | none |
| 18 | 1 | the building's orders box open | 5014 Add Unit | none |
| 19 | 1 | a unit picked (only the Colonizer; the step is done as soon as Build Unit returns it, before the full-queue test and the queuing, so a pick whose queuing is then refused completes it too; 0x4575f7-0x457600) | 5015 Build Units bar to 100% | none |
| 20 | 1 | OK with a Colonizer in the first queue place (+0x23) and Build Units, the fifth bar (+0x1d), at exactly 100 (0x457464-0x45747e); a Colonizer in a later place does not count | 5016 drag colonists to the Farm | none |
| 21 | 1 | a second colonist dragged onto the Farm (it must hold exactly one before the drop, 0x433c0f) | (clip only); 5017 Zoom Out | Zoom Out |
| 23 | 1 | world view | 5018 End Turn | End Turn |
| 25 | 2 | no video playing | 5019 the advisor; 5020 unit orders | none |
| 26 | 2 | unit orders open (double-click the Colonizer) | 5021 choose Build Settlement | none |
| 27 | 2 | Build Settlement chosen | 5022 drag the Colonizer | none |
| 28 | 2 | a unit dragged into a territory the colony does not own | (clip only); 5023 zoom in | Zoom In |
| 30 | 2 | settlement view | 5024 press Morale | View Territory Morale |
| 31 | 2 | Morale opened (0x433788 in the dialog, with no test of the step, like the Research dialog's OK, 0x45af4c: the step tests only the action-done flag 0x499c30, cleared when step 28 completes, 0x44d93c, and not by step 30, so either one used since then completes the step at once; the button also sets the step's flag after either refusal box, 0x433908-0x433911, so a refusal completes the step) | 5025 what changes morale | none |
| 32 | 2 | Morale closed | 5026 double-click the Farm | none |
| 33 | 2 | a building's orders box open (0x44d9de tests only the mark 0x499c38 = 2 that every building's orders box sets, 0x4578f9: the Farm through a double-click in the settlement view, or any building through the Statistics dialog) | 5027 food bar to 100% | none |
| 34 | 2 | OK with the food bar at 100 (the bar 0x412e57 finds for food; for a building with no food bar it gives -1 and the test reads the workers byte +0x18, so there OK goes on only with exactly 100 workers; 0x457496-0x4574b1) | 5028 the stockpile; 5029 Start Construction | Start Construction |
| 36 | 2 | Select Building open | 5030 pick the University | unchanged (Start Construction, enabled by step 34; 0x44da52-0x44da80 enables and disables nothing) |
| 37 | 2 | University chosen (others refused) | 5031 place it; the University is put on the cursor | none |
| 38 | 2 | a building placed | (clip only); 5032 End Turn | End Turn |
| 40 | 3 | turn start | 5033 messages to rivals; 5034 the new territory; 5017 Zoom Out | Zoom Out |
| 43 | 3 | world view | 5035 drag a colonist into the new territory | none |
| 44 | 3 | colonists moved between territories (0x43488c, the one setter that tests the step; the step itself tests only the action-done flag 0x499c30, which steps 40 and 43 do not clear, so the Research dialog's OK (0x45af4c) or the Morale dialog (0x433788, 0x433911), which set it with no test of the step, used after step 38 completes (cleared at 0x44daf5) complete step 44 at once; their toolbar buttons are disabled from step 40, and the F4 key does not reach the Research dialog while the top menus are grayed, seen in play, 2026-12-18) | (clip only); 5036 moving resources; 5038 Research | Research Report |
| 48 | 3 | the research dialog open | 5039 choose a technology | none |
| 49 | 3 | a technology chosen | 5040 build a factory; 5041 goodbye; (clip only); the tutorial ends | all |

[.417751] While the tutorial runs, actions not called for are refused and the current message is shown again (0x44d4b6): a press on the satellite map at every step, in the world view and in the settlement view (0x425ab5-0x425ac3; a press that drops what is on the pointer does only that, F37.13); double-clicking a building except the City Center at step 17 or the Farm at step 33 (0x434052); opening a unit's orders except by double-clicking the Colonizer on the world map at step 26 (0x434fc5) or, at step 26, any of the colony's units in the Statistics dialog, whose double-click (0x4584b5) has no tutorial test, so there only the opening checks the step and not the unit kind (0x4564cb-0x4564dc); any choice in unit orders but Build Settlement at step 27 (0x456535; a refused OK and Cancel both leave the box open, so there it closes only that way); pressing Add Unit.. in a building's orders box except at step 19, before Build Unit opens (0x45757e-0x457591); picking a unit to build except the Colonizer at step 19, and Cancel in Build Unit at any step (0x447aff; OK and a double-click are refused like a wrong pick, also with nothing selected, and Esc and the close box send Cancel's id 2, so the box closes only by picking the Colonizer, unit type 24, at step 19); opening Select Building except at steps 13 and 36 (0x45c4fe-0x45c506; it first marks Select Building as opened, 0x499c38 = 1 at 0x45c4ef, which stays like the Unit Orders mark in the Quirks below, then ends the box before it shows with 0, EndDialog at 0x45c50d-0x45c512); in Select Building, choosing a type other than the Farm at step 14 or the University at step 37, and Cancel at any step (0x45c074; both leave the box open, so at steps 14 and 37 it closes only with the right choice); dropping colonists on the world map except at step 44 (0x434649; tested only after the Abandoning question and the refusals every drop can meet, 0x434879; the colonists leave the pointer); OK in a building's orders box except at steps 20 and 34 with the bar set (0x457318), and that box's Cancel (also Esc and the close box; refused before the snapshot is put back, 0x4573ba-0x4573c8) and Delete Unit (0x4576c1-0x4576cf) at every step; that box's other controls, Advice, Circular Queue, Set Port.., the minus and plus buttons, the lock boxes and Shut Down, have no tutorial test and act at every step (0x45755f, 0x4577d5-0x4578d9), while dragging its bars is tested by their own window procedure (0x456b03), which shows the message again but still sets the bar (0x456b77-0x456ba5); Cancel in the Research dialog at every step (also Esc and the close box, 0x45afb3-0x45afc1), so it closes only by OK; dragging colonists inside a settlement except onto the Farm at step 21 (0x433b44; the step counts as done only when the Farm held exactly 1 worker before the drop, 0x433c0f, and any other drop onto the Farm goes ahead without completing it). Dragging units on the world map works only at step 28 (0x434bed); the step counts as done as soon as a unit is dropped on a territory that is not the local colony's (0x434431-0x434450). Also: at steps 15 and 38 a click that does not place the building shows the current message again and puts the Farm or the University back on the pointer (0x435fdc-0x43600a; not after the empty-settlement refusal, Formulas 19), no right-click help on the map (F37.7), Next and Previous Territory do nothing, Zoom In and Zoom Out (0x434f00, which a double-click on the satellite map in the world view, 0x425e5e, or on empty ground of the world map, 0x4350c9, also runs) go ahead only at steps 11, 23, 30 and 43 and only when the current territory (0x478014) is the colony's home territory (player +6; 0x434f13-0x434f4e); otherwise the current message is shown again and the world view is centered on the home territory's first cell (0x43532a at 0x434f8b), which does nothing in the settlement view, so there Zoom Out is simply refused, computer task forces do not act (F33), there are no random events (0x44878f), and on turn 1 the local colony's construction finishes at once (Production, L-4 and L-9). The tutorial ends after step 49 or with End Tutorial (0x44d0f5), which is id 2 of Oolan's Advice: the box's procedure tests only the low word of the command (0x44d3e6-0x44d407), and Windows sends id 2 for Esc and for the close box too (UI U6), so Esc or the close box on any tutorial message also ends the tutorial: the tutorial flag is cleared, every toolbar button and menu is enabled again and the game goes on as a normal game.

[.845316] Quirks: A refused opening of Unit Orders ends the box before it shows (EndDialog with 0, 0x4564e6) but goes on: it marks the Unit Orders box as opened (0x499c38 = 4, which stays until another box sets its own mark, 1 at 0x45c4ef, 2 at 0x4578f9 or 5 at 0x45ace5, or Select Building’s closing clears it, 0x45c235-0x45c277) and runs the fill 0x45615a, which writes the mission and battle order resets of U10 into the unit, and since step 26 waits only for that mark (0x44d8aa), a refused opening from the Statistics dialog completes step 26 as soon as it is reached while that mark still stands. When the tutorial refuses Select Building, Build passes the 0 the box ends with to 0x436018 (0x4360ef), which skips only −1, so building type 0 (No Building) goes on the pointer, and a click on the grid of a land territory (0x428f9a) with population or Housing then starts a building of type 0 on any square, even a taken one, at no cost, through the Start a building command (0x4457ff, command 21): type 0 has size 0 and family 0, so the placement check finds no error (0x428f5b, 0x429043-0x42904d), and its cost row is all 0 (0x497f1c). That building has labor left 0, is switched on and has all its materials at once (0x429126, 0x4293c8), and takes the square’s building field (0x429057), so a building already there leaves the square; on most squares nothing of it shows, for a building whose size is not 1 is drawn only through the mark 0x8000 that a 2 x 2 building leaves on its top-right square (0x44aa06-0x44aa16, 0x44aa39-0x44aa78); only when it was placed on the anchor of a 2 x 2 building is it drawn, at that building’s place, as a finished building from picture group 0 (both seen in turn 4 of the tutorial, play run of 2026-12-18) (0x449fe2; the site picture’s division by the full labor (a signed integer division with no zero test, 0x449f1a, which with a divisor of 0 would raise the Windows exception EXCEPTION_INT_DIVIDE_BY_ZERO), 0 for type 0, is reached only with labor left above 0, 0x449fa3, 0x44adc5, 0x42c1e8), the production pass skips it (type 0, 0x42a36d-0x42a38d), and it is not saved (the building block keeps only records of a type, 0x437aab), so after loading the square looks up a number no record has, ‘NULL building from FindBuildingByGlobalID’ goes to DEBUG.TXT and the square is empty (0x437f69, 0x445487; the same line comes for each link of a neighboring saved building in the record list that names a No Building: +0x110 of the building made just before it, 0x437bad, and +0x10c of the one made just after it, 0x437b93), while the square keeps the flag 0x4000 that placing set (0x4290d9-0x4290dc). Placing it also posts message 52, ‘Our colonists have started making the No Building in (territory).’ (0x4293cd-0x4293e7), and at steps 15 and 38 it completes the step that waits for a building placed (0x435f07-0x435f21). It takes no workers (worker limit 0, 0x4280cf-0x4280db) and never finishes or gets message 50, since only the production pass lowers labor left; its labor left stays 0, for a riot, sabotage and an earthquake raise it at most to the full labor, 0 (0x4400b8-0x4400de, 0x451757-0x451779, 0x448333-0x44833a). In a battle its hit points are 0 (the full labor 0 is tested, 0x42c267-0x42c27f, and the table’s hit points are 0), and the repair after the battle skips it (0x42ce41, 0x42ce9c). A save made with a No Building on the anchor of a 2 x 2 building cannot be loaded: the load’s territory refresh (0x441fd2, called by 0x438579) takes the building of the anchor for the top-right square with the mark 0x8000, with no test for 0, and reads its type at 0x44203e, an access violation (the game stopped there, play run of 2026-12-18). Demolishing it asks the usual question naming ‘No Building’ and gives back half of a zero cost (0x428caa), but only on a square that has the mark 0x4000 alone; on the anchor of a 2 x 2 building it replaced, the marks 0x1000 and 0x4000 together make the square lookup 0x43392c return 0, so nothing is asked (both seen in the same run); the removal clears the 0x4000 flag only over the footprint, which for size 0 has no square (0x428bea), so after a demolish or a load the square counts as taken for every later building (0x42901f-0x429025), and the square lookup 0x43392c (demolish, colonist drops, presses, double-clicks) answers there with the building of the square one row on (0x4339a8-0x4339b0), if any. A building whose square it took keeps its record (0x429057 only overwrites the field), which is still saved (0x437aab) with no square holding it. The unit-dragging step is counted as done before the drop is checked, so a drop whose move is then refused completes it too, and Alt group destinations (M6) work at that step as outside the tutorial (0x4344ce reads Alt with no tutorial test). Messages 0–4 and 46 are never shown; turn 4 sets step 47, which no step handles, so from turn 4 no new message comes, but the last one is still shown again every 300 ticks until the tutorial is ended (0x44d4e3-0x44d4fb). The end also sets 0x47fac4, saved in DEADLOCK.PRF (+0x5e); the start menu’s default button would be Tutorial only while 0x47fac4 is 0 (0x45e0de-0x45e0ec), but setup state 2 calls the tutorial end 0x44d0f5 at 0x43d27f before every opening of the start menu, so the cell is always 1 there and the default is always Quick Start.

[.848904] From the code, with what was seen in play named: A building’s double-click in the Statistics dialog (0x4584b5) has no tutorial test, and neither has the building’s orders opening (0x433f8f), so there any of the colony’s buildings opens its orders at any step (a site still waiting for materials opens the box 10400 instead and sets no mark, 0x43401a-0x43402c), and the opening marks the building’s orders box as opened (0x499c38 = 2 at 0x4578f9, which stays like the Unit Orders mark above); since steps 18 and 33 wait only for that mark (0x44d70e, 0x44d9de), any building’s orders opened from the Statistics dialog completes step 33, also when the mark was set at an earlier step and still stands, while step 17 moves on only through the settlement view’s double-click (0x434116); the Statistics toolbar button is disabled at those steps, and F3 is the Empire Stats Report item of the Reports menu, which the tutorial grays as a top menu (0x44d021-0x44d02d) while the item itself stays enabled, a case Microsoft’s About Keyboard Accelerators does not cover (it disables an accelerator only when its own menu item is grayed); the rest of this sentence holds from the code whenever the dialog is open, F3 does not open it in the tutorial (seen in play, 2026-12-18), and its toolbar button opens it in turn 4, where a double-click on the Farm then opens Farm Production (play run of 2026-12-18; completing step 33 this way was not seen). At a step where it is not called for, the Select Building box can be opened only while Start Construction is enabled there, that is while every button is enabled at the start of a turn’s orders and from turn 4 (step 47), in the settlement view (from the code: Start Construction, toolbar record 15 at 0x481374, is the only opener of Select Building, 0x4360c6, and Build acts only in the settlement view, 0x4360c9; play can get there, play run of 2026-12-18: in turns 1 to 3 every button is enabled only from the turn’s start until the step machine’s next tick shows the step’s message, time enough in turn 3 for one press, of Start Construction, whose picture on the pointer step 40’s messages then take away, or of End Turn, which leads to turn 4 with the tutorial still on, where the picture stays on the pointer and the placing works; later in turn 3 turn 4 cannot be reached, for it needs End Turn, whose button is disabled there and whose key Alt+E is an item of the Map menu, grayed as a top menu, 0x44d021-0x44d02d, and does nothing in turn 3, seen in play, 2026-12-18; DialogBoxParamA is BWCC32.DLL’s, which returns the 0 of EndDialog unchanged (from the Windows copy of BWCC32.DLL: it returns the result of USER32’s DialogBoxIndirectParamA, RVA 0x1ac09-0x1ac26)). A building’s orders box opened at another step through the Statistics dialog closes only by OK at step 20 or 34 or once the tutorial has ended, since the tutorial refuses its Cancel and Delete Unit at every step (from the code: the box’s only EndDialog, 0x457555, is reached through OK, 0x457446, and no other routine ends it; seen in turn 4, play run of 2026-12-18: OK, Cancel and the close box were all refused, and Cancel worked after End Tutorial). Key D (command 807) still arms Demolish in a settlement view of the colony’s own territory, and a click on a building then demolishes it after the usual question, although the tutorial disables the Demolish toolbar button: D has no menu item, so the grayed top menus do not stop it, and neither the command case (0x444fcc, which tests only that the view is the settlement view), the arming routine 0x433abe, the click 0x4339cd nor the command 0x44587e tests the tutorial flag 0x499c20 (from the code and Microsoft’s documentation: the menu resource 100 has no item 807, 411 or 513 to 518, the message loop passes the keys to TranslateAcceleratorA, 0x4412bb, with no tutorial test, and an accelerator is disabled only when its identifier is that of a grayed or disabled menu item, About Keyboard Accelerators). In the same way Delete (411) and Alt+1 to Alt+6 (513–518) have no menu item, and neither the command switch nor their routines (0x433690, 0x435d61) test the tutorial flag, so in the tutorial Delete still opens Disband Unit for a unit selected in the world view and disbands it on OK, and Alt+1 to Alt+6 still set the colony’s tax level (command 33), although the tutorial grays every menu but File (from the code and Microsoft’s documentation, as for D; the CheckMenuItem of 0x435d61 on 513 to 518 finds no item).

[.466646] F37.13 Mouse on the world map (Exe; map-area mouse messages in 0x425ebc: press 0x425a5b, release 0x425e9b, move 0x425b38, double-click 0x425de4). A press first drops whatever is on the pointer (0x430a38: its drop routine runs at that point); otherwise it acts on the screen part under it (0x424ff8). Releasing the button over the map area also drops what is on the pointer (0x425e9b), so press, drag and release moves a picked-up item. Satellite view: a press centers the map on the territory at that point (0x44b740; world view 0x43532a, settlement view 0x425069, which switches the settlement view to that territory, 0x44b0d5 and 0x435117, only when the local colony sees it at level 3 or more, and otherwise does nothing at all, no message and no redraw, 0x425099-0x42509c); in the tutorial it is refused (0x44d4b6). A double-click on the satellite map acts only in the world view (0x425e38-0x425e3f; in any other view it does nothing beyond its first press): the territory of the world cell under it (0x44b740, 0x425e41-0x425e52) becomes current (0x435117) and the view zooms into it (0x434f00, F37.1: seen level 3 needed). World view, press on a map cell (0x434bed; cell 0x431418 in the top-down view, 0x43238b in the isometric view; outside the map nothing happens). What lies under the cell (0x43417e) decides: a territory marker (a hit no greater than the territory count, 0x434c97-0x434ca0; a stockpile hit is 0xF000 or more and a unit’s number at least 0x2000, F12.3 A new unit, so neither falls there) puts that territory's colonists on the pointer (drop 0x434649, W5); another map object, while the stockpile display is on (0x47fa98) and the territory is the local colony's own (seen level 4; the hit test offers a stockpile only in a territory the local colony owns, which the local player always sees at level 4, F23.6, so the unit branch is not reached with a stockpile, 0x434d7e), puts that resource on the pointer (drop 0x434904, R6 and R7); any other object is taken as a unit (0x4454cd): it is selected (0x4d1e70), the territories it can reach this turn are marked (0x422f48 with the unit type's range and movement mode, mode 1 counted as 5) and it goes on the pointer (drop 0x434387, M6). With Shift held, a press on a unit only selects it and marks its reach; Shift on the unit that is already selected selects the next unit of the same category in the current territory instead (0x434b45, command 610; the territory current before this press, which is not the unit's after a press on another territory's marker, F37.8). Every press on a map cell first clears the reach marks of every territory (0x4350d6), so a press on a territory marker or on a stockpile keeps the selected unit (0x4d1e70) but the redraw shows it without its reach; a press on empty ground also clears the selection. Each press on a cell also makes that cell's territory the current territory. In the tutorial Shift does nothing, and a press on a unit acts only at step 28; at any other step it does nothing else (no message, current territory unchanged, no redraw), but the reach marks were already cleared at the press (0x4350d6), so the selected unit stays selected and shows no reach after the next redraw (0x434e37-0x434e4a). World view, double-click on a map cell (0x434fc5): the cell's territory becomes current (0x435117); on empty ground the view zooms into it (0x434f00, F37.1: seen level 3 needed); on a unit the Unit Orders dialog opens (12900, proc 0x4567a7; Group orders with Alt, U10). A territory marker, or any object while the stockpile display is on, does nothing. In the tutorial a double-click on a unit opens Unit Orders only at step 26 and only for a Colonizer (unit type 24); otherwise the current message is shown again. Settlement view: a press goes to 0x433e99. A double-click (0x434052) acts only in a land territory the colony has seen at level 2 or more, on one of the 6 × 6 squares (0x449ba1). Outside the tutorial, on a square without a building or with Shift held, it opens the square information box (0x433d96: the square's bonus, terrain and yields at 100%); on a building in the colony's own territory (seen level 4) it opens that building's orders (0x433f8f); a building elsewhere does nothing. In the tutorial Shift does nothing and there is no square box; in the colony's own territory, at step 17 only the City Center opens (and the step becomes 18), at step 33 only the Farm, while an empty square there passes no building to the building orders (0x434129-0x43412b, then 0x434144-0x43414b), which then shows Oolan's refusal "You are not able to change the production of your opponent's buildings. However, congratulations on your clever idea!" (0x433f99-0x433f9b, 0x434033-0x434048), and anything else shows the current message again. A press on the population bar, technology bar or stockpile box (screen parts 2 to 4) does nothing beyond the drop above (0x425aad-0x425ab3). The battle view ignores presses on the map.

[.846200] Quirks: Only a release inside the map-area window reaches the release routine 0x425e9b: the exe never captures the mouse (no SetCapture import, UI U3), so a release over the toolbar (0x44c48b) or outside the main window drops nothing, and the item stays on the pointer until the next press or release in the map area, or until a routine clears the pointer without its drop routine (0x430a1d: Esc, zoom, a new layout).

[.846618] Not checked in play (the second sentence only): Moving the mouse with the left button held and Shift up, with nothing on the pointer, repeats the press at each new point (0x425b61-0x425b71), wherever the button went down: nothing records where a press began, so a drag begun on the toolbar acts as a press at its first move over the map area (the exe imports no SetCapture, the toolbar and the map area are windows of their own classes, 0x440994 and 0x4409a8, and a move with the mouse not captured goes to the window under the cursor with the left button flag set, Microsoft’s WM_MOUSEMOVE page). The double-click on the satellite map has no tutorial test of its own (0x425e25-0x425e63), and its first press is not refused when that press only drops what is on the pointer (0x425a77-0x425a87), so in the tutorial the territory still becomes current and only the zoom’s own test stops the zoom (F37.12: steps 11, 23, 30 and 43 with the home territory current; otherwise the current message is shown again and the world view is centered on the home territory) (from the code, not checked in play).

[.597386] Dropping colonists on a map cell (0x434649, W5): outside the map, or on the territory they came from, nothing happens. The amount is 100, or everyone when the source has fewer than 200, cut to the destination's housing room left (its housing capacity, 0x43f788, less its colonists; 0x434734–0x434755). When the source has no more colonists than that amount, the box "Abandoning Territory" (OK and Cancel: "You will abandon this territory if you move everyone out of it. Are you sure that you want to leave %s?") is asked first, before any other check (0x434758–0x434795); Cancel ends the drop. Then these are refused, in order: a destination of another owner ("You can only move colonists into territories you own."), one with no Housing-family building ("You must first send a Colonizer here and give it the Build Settlement mission..."), too few credits for 1 per 4 colonists of the cut amount, rounded up ("Transfer failed": "You need 25 credits to move each colonist.", although the price is 25 per 100; 0x434805–0x434817), and a destination already at its housing capacity ("%s is full of colonists..."). In the tutorial the drop is tested only after the Abandoning question and these refusals (0x434879-0x4348a4): at any step but 44 it is refused (0x44d4b6) and the colonists leave the pointer; at step 44 it completes the step. The move is then made with the Move colonists command (command 30, 0x445dd5) for the cut amount; if that refuses it, only DEBUG.TXT gets a line (0x4348da).

## Program and files (spec Appendix)

### [.118267] Event messages

[.118282] The 97 event messages (numbered 1–97; record i holds message i; record 0, "No event." with picture 1, is what the lookup 0x436440 returns for a number it does not find) sit in a table of 18-byte records at 0x47a8a0:

<!-- table .118380 rows .118381 .118397 .118425 .118475 .118495 .118523 .118577 .118620 -->
| Byte | Meaning |
| --- | --- |
| 0 | Priority (value below) |
| 2–5 | Code that fills in and acts on the message |
| 6 | Message number |
| 8 | Category (value below) |
| 10 | Picture: frame of sprite group 014 (see Assets) |
| 12 | Advisor video situation (see Assets) |
| 14–17 | Pointer to the message text (text in text/game_messages.txt) |

[.244936] What priority and category do (Exe; post 0x437021, log 0x436f73, make room 0x436e83, sort 0x4364a1 with 0x436463, show 0x43727e / 0x4366e5 / 0x4364c0, options 0x4373ba / 0x4372a5; answers GAP-22):

[.245134] - Category = the Message Viewing Options switch the message belongs to (dialog 14500). There are 16 three-state switches at 0x47fafc, one per category: 0 unchecked = ignore the event completely, 1 checked = log it and show it, 2 gray = log it but don't show it. Clicking a switch cycles 0 → 1 → 2 → 0; Cancel restores the old set. Categories: 0 Combat Results, 1 Technology Results, 2 Special Events, 3 Building Completions, 4 Unit Completions, 5 Unit Mission Updates, 6 Transportation Records, 7 New Turn Announcement, 8 Morale Warnings, 9 Empty Queue Warnings, 10 Spy Mission Results, 11 New Settlement Built, 12 Population Warnings, 13 Energy Shortage Warnings; 14 and 15 have no switch and no message. Defaults: all checked except Unit Mission Updates and Transportation Records, which are gray. The switches are kept in DEADLOCK.PRF (F29.2).

[.245980] - Category −1 (messages 90–96: a colony destroyed, a colony that gave up the planet, our colony lost, another colony’s City Center victory, our victory, the target raised after a tie, demo end; table 0x47a8a0, byte 8) is logged whatever the message switches say (0x437051-0x437054). As for every message, only the local player’s messages are logged (0x437032), and with 50 messages in the log the log is first sorted, highest priority first (0x436e95), and then its first entry, so the one with the highest priority and not the oldest, is dropped to make room, but only if its priority is not higher than the new message’s; otherwise the new one is lost (0x437064-0x437085, 0x436eb0).

[.246099] - Only the local player's messages are logged. For a computer player the host passes the message to that player type's handler table (0x470b24) instead.

[.246251] - The log holds at most 50 messages (0x571db8, 16 bytes each, count 0x5720d8) and 3 KB of text (0x4d1ed4), of which the texts may fill only 3,070 of the 3,072 bytes that 0x4371aa clears: a new text with its terminating 0 must end before 0x4d2ad3, 0xBFF bytes in (0x436fac-0x436fb8). It is cleared at main-routine calls 36 and 55, by a load (0x437905, 0x438634), and by the victory or defeat movie routine (0x454473, at 0x4544ce), after it picks the clip and closes the speed bar and background windows and before the movie plays.

[.246404] - Priority orders the log: before the turn's messages are shown (call 44 "0.5", dialog "Events for turn N"), the log is sorted highest priority first; equal priorities come in an order set by the sort routine (0x464ab4, steps 0x4648d0), not necessarily the order they were logged: the compare (0x436463) never reports two messages equal and no random number is drawn, so the same log always gives the same order. So battle results (110–111) come first and those of priority 10 (48, 50, 51, 58 and 69) near the end, before 97 (0).

[.246666] - Priority also decides what happens when the log is full (50 messages, 0x437064-0x437079) or its text area has no room for the new text (0x436f93-0x436fb8, repeated until the text fits, so several messages can go): a new message is logged only if no logged message has a higher priority, and then the highest-priority logged message is discarded to make room; a refused message is dropped (the debug line 'Not enough memory to log event.' when the text area is full). A full log therefore drops the most important old message, not the least (as the code is written).

[.246968] - Showing: the dialog steps through the sorted log and shows each message whose category switch is checked; gray ones are skipped but stay in the Event Log. For category −1 the check reads the word just before the switches (0x47faf8, a map display setting cycled by a menu command, 0x43235c, default 1), so messages 90–96 are shown only while that setting is 1. Cancel in the dialog skips ahead to the game-ending messages (92–94) and runs the game-end handler of the first one that is shown (0x4368ab); like messages 90, 91, 95 and 96 they are shown only while the Change Borders setting is 1, so at 0 or 2 no game-end handler runs and the game goes on after a win or a defeat (0x436d06 sets the quit flag 0x4dd918 only when it runs; F25.5).

[.247422] - If the Auto End timer is off (0x47fb78) and no logged message would be shown, message 69 (New Turn Announcement, "Please give us your new orders") is posted (0x442739).

[.247584] - Advisor video: a shown message plays its advisor video 3 times in 5 for the first video of each opening of the dialog, then 1 time in 5 (0x4364c0, flag 0x4d1ed0). Every shown message takes part, whatever its situation (situation 0 gives an idle clip). Until a message of the current opening of the dialog has won, a message wins when a draw of the first generator is even or, failing that, when a second draw divided by 5 leaves 0 (3 times in 5 in all); after a win, one draw divided by 5 must leave 0 (1 time in 5) (0x436518-0x43653a). The win mark (0x4d1ed0) is cleared each time the dialog opens (0x436740), so also each time it is opened again after a Combat Report (by the handler of message 30, UI U7.2), and it is set as soon as the draw is won (0x436540), before the clip is looked up, so a won draw whose situation has no clip still ends the higher odds (text 5 is then emptied). The clip pick (0x42a970) draws once more, except for situations 10 and 29, whose variant is set by the code. When the message at log entry 0 loses its draws, a random idle clip (situation 0, one more draw) plays and the mark stays clear (0x436631-0x436663), so the next shown message still has the 3 in 5 odds; an opening after a Combat Report starts past entry 0, so it never plays that idle clip.

[.441024] - Never posted: messages 4, 11, 12, 35, 36, 37, 68, 77, 78, 80–83, 87–89 and 91 have no post site in the code (every call of 0x437021 and 0x437118 passes a fixed number; dl.py posts), so they never appear. Message 4 is the Suppress Population report ("We are suppressing the colonists in %s", F6.1); 77, 78, 80–83 and 87–89 are the random events that never happen (Formulas 15). Category −1 is stored as the word 0xffff and read signed (session 74).

<!-- table .118890 rows .118891 .118922 .118933 .118944 .118955 .118968 .118983 .118995 .119011 .119027 .119042 .119055 .119071 .119086 .119098 .119111 .119124 .119137 .119152 .119164 .119176 .119191 .119203 .119219 .119231 .119243 .119255 .119267 .119279 .119291 .119303 .119318 .119333 .119348 .119360 .119372 .119387 .119402 .119419 .119436 .119450 -->
| Messages | Priority | Category |
| --- | --- | --- |
| 1 | 20 | 2 |
| 2 | 29 | 5 |
| 3 | 28 | 5 |
| 4–5 | 30 | 5 |
| 6–14 | 30 | 10 |
| 15 | 30 | 5 |
| 16–21 | 30 | 10 |
| 22–23 | 31 | 11 |
| 24–29 | 30 | 5 |
| 30 | 111 | 0 |
| 31–39 | 110 | 0 |
| 40–41 | 30 | 0 |
| 42 | 35 | 0 |
| 43 | 20 | 12 |
| 44 | 20 | 13 |
| 45 | 20 | 12 |
| 46–47 | 20 | 1 |
| 48 | 10 | 6 |
| 49 | 20 | 3 |
| 50–51 | 10 | 3 |
| 52 | 20 | 3 |
| 53–54 | 100 | 2 |
| 55 | 20 | 4 |
| 56 | 15 | 9 |
| 57 | 17 | 9 |
| 58 | 10 | 3 |
| 59 | 70 | 2 |
| 60 | 60 | 2 |
| 61 | 40 | 3 |
| 62–63 | 40 | 2 |
| 64–65 | 50 | 2 |
| 66–67 | 40 | 8 |
| 68 | 40 | 2 |
| 69 | 10 | 7 |
| 70–83 | 40 | 2 |
| 84–89 | 50 | 2 |
| 90–91 | 90 | −1 |
| 92–95 | 80 | −1 |
| 96 | 91 | −1 |
| 97 | 0 | 2 |

## Interface, art and sound (UI doc)

### [mghqw6rscwp.1215] U1 Screen flow

[mghqw6rscwp.1230] The program runs startup once, then loops: start menu → setup screens → new-game screens → turns → back to the start menu. Main routine 0x442dd1; the rules side of each step is in F23.2 and F29.3.

[mghqw6rscwp.1427] U1.1 Startup (once per run).

[mghqw6rscwp.439538] - First of all (0x442df1): when a window of the class XenoMainWnd already exists (FindWindowA), the program brings that window to the front (SetForegroundWindow, 0x442e07) and its main routine returns 0 at once (0x442e0c), so a second copy of the program ends before it makes a window of its own.

[mghqw6rscwp.1457] - Main window, menu 100 and accelerators 400 are created (call 9, 0x440ce2); the screen metrics are read first (call 7, 0x440c75): a 2 GB GlobalAlloc probe that is freed at once, the screen width and height (GetSystemMetrics 0 and 1, into 0x4dd8ec and 0x4dd8f0; caps in U2.1), the toolbar height (32, or 40 from width 1000), then the palette (0x4398ec, 0x439957), SMACKW32.DLL (0x45458f) and DLNET (0x447548: a failed LoadLibraryA only skips the look-ups, with no message, and no GetProcAddress result is tested, so the function cells stay 0 and any later call through a missing function goes to address 0). Session 54: the window (0x440ce2) has class XenoMainWnd, title "Deadlock: Planetary Conquest", style 0x2cb0000 (caption, system menu, minimize and maximize boxes, clip children), position (−1, −1) and size screen width + 2 by screen height + 2, so its border lies off screen; if it cannot be made, the call returns −2. Then come its DC (0x4dd8d8), menu 100 (0x4dd8d0), the game palette (0x439b2c), the screen's bits per pixel and planes (GetDeviceCaps 12 and 14: 0x4dd8f8, 0x4dd8f4), a memory DC (0x4dd8dc), bitmap resource 2 (0x43b267 → 0x4dd8e0, made with CreateDIBitmap from the resource's pixels and the 256 colors of the live table 0x4afbf0 as it stands then, which take the place of the resource's own color table; the pixels are found after a full table of 2 to the power of the bit count entries, the header's count of colors used being ignored, which fits this resource: 8 bits, colors used 0; its 128 × 64 pixels copied to 0x4df1a8), bitmap 55 and its pattern brush (0x4dd8e4, 0x4dd8e8) and accelerators 400; the window is shown, and the 0x3b0-byte palette table 0x4af718 is copied to 0x4afc18 and applied (0x439bc0). Before the window classes, right after the libraries are loaded (0x4409db: CTL3D32.DLL only when the platform id 0x4d1c8c is not 1, and the version routine 0x4303ce, run by main routine call 2, has always set it to 1 by then (mghqw6rscwp.68769), so CTL3D32.DLL is never loaded, its four cells 0x47fc80-0x47fc8c keep their stubs (0x4409c9, 0x4409d5), Ctl3dRegister and Ctl3dAutoSubclass (0x442ecc, 0x442ed5), Ctl3dColorChange (0x4412a3) and Ctl3dUnregister do nothing, and the dialogs get no Ctl3d look; then BWCC32.DLL and WING32.DLL), the GOG patch (0x442ec3 → 0x465bbf → 0x440808) puts ChangeDisplaySettingsA, looked up in USER32, into 0x47fc98 in place of WinG's GetDIBColorTable and calls it to switch the display to 1024 × 768 at 32 bits per pixel with flag 4 (full screen), not using the result, so when the switch succeeds the screen metrics read at call 7 are 1024 and 768. The window classes come before (call 6, 0x4408e1): XenoMainWnd 0x445199, XenoBalloonWnd 0x4260ee, XenoVideo 0x453c2e, XenoWinG 0x4211f7, XenoCustom 0x4300a3, XenoSpeedBar 0x44c61f and XenoBackground 0x425ebc, all with style 0x2b (own DC, double-clicks, redraw on resize), 16 bytes of window data, icon 3, the arrow cursor and no background brush (stock object 5).

[mghqw6rscwp.438938] - Right after the main window is made, the program asks Windows for the screen’s number of colors (GetDeviceCaps with index 24, 0x442f53); when the answer is exactly 16 it shows the message box (0x45a5fc, type 4, picture 0x481adc; 0x442f5d) titled “Possible display problems” with the text “Deadlock is designed to run with at least 256-colors and may look odd with your current settings.”, an empty line and “Set the number of screen colors by using the windows setup program, control panel, or your video card configuration program.”; the box’s result is not tested and start-up goes on (0x442f77).

[mghqw6rscwp.1587] - FindCD (0x440730) looks for the game CD. In this exe (session 54) it always selects the full version (0x479338 = 0x42fdf4 at 0x4407fc): the drive loop is cut down to drive C, whose drive test always passes (1 shifted by the drive index is tested by itself, not against the GetLogicalDrives mask, 0x44076a-0x440775) and whose GetDriveTypeA result is not used (0x44077c); if GetLogicalDrives returned 0, the jump at 0x440764 would land inside the instruction the GOG patch put at 0x440862 and the program would fail; the GOG patch writes the four bytes 2e 5c 5c 44 (a dot, two backslashes and D) over the start of the names 0x47fc5c and 0x47fc6c (0x44078b, 0x440781), so the only check is for DEADLOCK.DPE in the current folder (FindFirstFileA, 0x4407a4), not C:\DEADLOCK.DPE; when that file exists, 0x47fa70 = 1 and C:\ (0x47fc7c) becomes the CD folder (0x4dd938, flag 0x47fa94), which the file path builder 0x440878 puts in front of a name that _lopen cannot open in the game folder, without checking that the file is there (the caller opens it). Drive errors are not reported (SetErrorMode 1). So the limited (demo) version never runs here. A second CD check, 0x42fc40, is left in the exe with no caller (session 56): once per session (0x4793a4), when a CD folder is known and the full version is set, it picks one of 13 Smacker files on the CD at random (table 0x47933c: name and size, e.g. CH\CINSTT.SMK 225,156 bytes) and compares its size (FindFirstFileA); after two wrong sizes it shows "CD-ROM not found" ("The Deadlock CD-ROM can not be found in your CD-ROM drive.\n\nYou may continue playing in demo mode.", picture 0x481aec), switches to the limited version (0x479338 = 0x42fd99), retitles the main window "Deadlock Demo" and clears 0x47fa94; then, if DEADLOCK.TXT is missing from the root of the CD drive, it clears 0x47fa94 and the CD folder. It does nothing on a computer that joined a network game whose host runs the full version (0x47faa8, set at 0x44662a).

[mghqw6rscwp.1734] - Deadlock Sales Pitch (dialog 18400, 0x440f71) opens only in the limited version, and only when 0x47fa74 is 0 (0x47fa74 is set only when Play on Mplayer in Multi-Player Setup 8975 starts MPCHECK.EXE, 0x45b329; so the exit pitch is skipped after an Mplayer launch).

[mghqw6rscwp.1880] - Intro (0x43cb4e): DEADLOCK.PRF is read (F29.2), then video MISC\INTRO1L plays (MISC\INTRO1H when Use Large Cinematics is on). If it cannot start (0x454402 returns 0, 0x43cbc1), the text "DEADLOCK v1.31" shows for 3,000 ms in its place; a video that starts, even one cut short, skips the text. Then MISC\INTRO2L (or 2H) plays. A start from MPLAYER or TEN skips both videos. Last, the Accolade trademark and copyright text shows for 7,000 ms. A key or a click ends either text early (0x43cb2d).

[mghqw6rscwp.2222] - The video and sound libraries load, memory is tested, the help tree is built, sprites load and the intro music starts (calls 14–20).

[mghqw6rscwp.2356] U1.2 Start menu and setup (each game). The setup chain of F29.3 (0x43de1c): start menu 8900 → Game Options 9000 → Planet Type 9700 (→ World Creation 9750 for Custom) → game start. Quick Start skips straight to the game; Load Game opens the load dialog; Tutorial starts F37.12. Multi-Player Setup 8975, Enter Name 8980, Modem/Serial 9100 and Join 9200 are reached only through the start menu's button 11, which is hidden and disabled, so they do not appear in play; a PLAYONTEN start opens none of them. Game Style 8950 is never opened (U6.6). The next paragraph gives the states.

[mghqw6rscwp.229914] Setup states and launch words (session 87; not a rule; F29.3). Setup (0x43de1c) loops over a state number: the table 0x43debb has one case for each of the states 0 to 19, each case calls the state's routine, and the value the routine returns is the next state; state 0 ends setup and quits, state 18 ends it and starts the game. The start of the command line is compared with MPLAYER, TEN and PLAYONTEN (0x442e1d: 7, 3 and 9 characters; 0x45f514 upper-cases both sides with 0x463218 before each character compare, so a launch word is taken in any letter case), so at most one of the three launch cells is set (0x4b4cac, 0x47fabc, 0x47fac0), and nothing else writes them. The first state is 19 with MPLAYER, 8 (hosting) or 13 (joining) with TEN, else 1, which goes straight to 2. States and what each opens: 2 start menu 8900, 3 Game Style 8950, 4 Multi-Player Setup 8975, 5 no box: it only writes 'Not Implemented.' to DEBUG.TXT (0x43d4d6, through 0x430287 and 0x430140) and returns 3, 6 Modem/Serial 9100, 7 Enter Name 8980, 8 Game Options 9000, 9 Planet Type 9700, 10 World Creation 9750, 11 Join a Network Game 9200, 12 hosting (the waiting box), 13 joining, 14 Load Game, 15 to 17 pass on to 18, 19 the Mplayer start. Reached states by launch: with no launch word 1, 2, 8, 9, 10, 14 and 15 to 18, opening 8900, 9000, 9700 and 9750; with MPLAYER 19, 12 and 15 to 18; with TEN 8, 9, 10, 12, 13 and 15 to 18; with PLAYONTEN only 1, 2 and 4, and no dialog: states 2 and 4 each test the cell before their dialog, state 2 returns 4 and state 4 returns 2, so setup alternates between them, each round of state 4 calling NetShutdown (0x5748e4) and then the Multi-Player Setup procedure with the Play on TEN command (U6.5); nothing in the exe ends that loop. States 4, 6, 7 and 11 (and 12 and 13 without a launch word) are reached only when the start menu returns 11, the id of its hidden, disabled button, which no call shows or enables: a network game is hosted only when the connection cell 0x47fab0 is not −1 at the end of Planet Type or World Creation (state 12 in place of 15), and besides the MPLAYER and TEN starts only the Multi-Player Setup procedure stores a connection there. States 3 and 5 are reached in no case: only 5 returns 3 and only 3 returns 5. One return can never happen: in state 12 the quit after a failed NetInitialize when TEN is set (0x43dc3f), because that path is entered only without TEN (0x43dbd3). The data file dialogs.json lists every state's returns with their conditions (opening.setup_flow).

[mghqw6rscwp.192186] Loading a saved game (session 57). The load command (0x4387fc: File menu 120 and the start menu's Load Game, setup state 14) sends the file to the other players in a network game (0x410651, U6.5); otherwise it asks for the file (0x43834f(0)), stops if none is picked, hands the host role over (0x446dd6(local, 1)) and loads it (0x438579(file, 1)). The load keeps a copy of the world settings 0x47fb60 (20 bytes), then opens the file; every failure shows a "Load Game Error" box (d[0x4a17fc], picture group 014 frame 0, OK): "Could not open file %s." when it cannot be opened; "%s is not a valid saved game. Unable to load game." when the first 0x7a bytes fail the check 0x43746c (the copyright line 0x47d414, 53 characters and the ending 0, the version 0x47fb44 at +0x36, 0 at +0x3a; +0x3e goes to 0x4d2adc); "%s is corrupt. Unable to load game." when any part fails to read, which also sets the quit flag 0x4dd918. Each text is made with wsprintfA in an 80-byte stack buffer with no length limit (0x4385c5, 0x438601, 0x4386c3), and the name is the full path the file dialog returns, so a path longer than 58 characters (could not open), 30 (not a valid saved game) or 45 (corrupt) runs past the buffer over the routine's saved frame pointer and return address. Before the parts are read the game state is reset (0x44195c, 0x4371aa) and the modeless box 0x4dd908 closed (0x44265d); the parts are read in this order: header 0x4375a8, 0x4376a8, players 0x4376ed, race table 0x437742, technologies 0x4377ca, 0x4378f0, world cells 0x4379f5, 0x437b3c, 0x437d05, territories 0x437ea3, players' types 0x43817a (F37.1). Then the deal log is cleared (0x448525), the black market reset (0x42b445(1)) and the building and unit records rebuilt (0x438340, G12). When the loaded world settings differ from the copy, the old game is closed (0x440fac(0), 0x43be88) and the world picture made again behind the progress box 9850 (proc 0x457b5c), seeded with world seed 2 (0x47fb64, U4.6), then the Terrain Color palette is loaded (0x43965c) and the view centered (0x44279a: on the local player's home territory, player + 6, whoever owns it now, which also becomes the selected territory, 0x4427e5-0x442824; only when that number is 0 or −1 on the first territory in use, + 0x7e not 0, that the local player owns, which then becomes the selected territory too; the first territory in use stays selected only when the local player owns none, 0x44282c-0x442883, 0x43513f; nothing is centered when the local player owns none), unless the quit flag is set (then the settings copy 0x47fb60 is cleared). Last, unless quitting: every computer colony is set up again (F33.16), 0x441fd2(1), the Cities required to win 0x57e870 = 0x47fb4c, 0x47a718 = 1, the game-running flag 0x47faa0 = 1, the turn timer restarted when on (0x4360f7(0x47fb7c), T2) and the Last Player countdown checked (0x4361eb). Unused: 0x43883b(file) opens a saved game, skips the first 0x7a bytes (no check), reads the 0x6a-byte header and 20 more bytes, then the player record of the header's slot (+0x34), but its success test is inverted: it returns −1 when that record is read and the record's byte +2 only when the read fails.

[mghqw6rscwp.439834] After the load, a load from the start menu and a Load Game during play go on differently. From the start menu (setup state 14, 0x43ddcd) a successful load sets the loaded-game flag 0x47fa7c to 1 (0x43dded) and setup ends. The main routine then skips the new-game setup and the technology reset (0x4430d4, 0x443112) but runs the rest of its start-up path (0x443108-0x443174). That path holds the victory tracking reset (0x4530cc), the working race table built again from the setup options (0x41f02c), the count of owned territories and City Centers (0x453109), a morale update of all territories (0x43fef6 with 1), the visibility refresh (0x441d36), and the clearing of the computer players’ message list (0x42b357) and of the message log just read (0x4371aa at 0x44316f). The turn loop then starts from its top (0x443188), so the saved turn’s start-of-turn steps run again: random events (0x448774), the battle and new-orders messages from turn 2 on (0x44269b), the first network sync, which clears every turn-done mark (0x4424e5 at 0x4431d3), the shipping messages, Current Events, the automatic research choice, the surrender prompt and the clearing of lost home territories, then the orders. Because Load Game there first sets the world settings to bytes of 255 (0x43ddd0), the load from there reseeds the second generator with world seed 2 and makes the world picture again, unless all 20 saved bytes are 255 (Formulas 30). A Load Game during play (command 120, outside a network game) runs none of this. The load’s last steps set 0x47a718 (0x4387bd), and the waiting orders step starts again from its screen set-up (0x4363e6, 0x4362df), on the host after the computer players’ turns run again. The message log, cleared at the start of the load (0x438634) and then read from the file, and the turn-done marks stay as loaded.

[mghqw6rscwp.150351] Waiting for Game (0x43cc73; not a rule; session 50). Opened on a joining computer once it has connected (setup state 13, 0x43ddad) and, in a game launched from Mplayer, on every computer that is not the game master (0x410c3f; F29.3). It is a modeless 10400 box (proc 0x4559b6, handle 0x4dd908, so the message pump passes it its keys; U3.2). Init (0x455908): OK and Shut Down are removed, the title is "Waiting for Game" and the text "Deadlock is waiting for the master computer to start the game."; control 7 shows the picture 0x481afc (0x43acea); the box is placed centered across, with a third of the free height above it (0x441339) and colored as the other dialogs (0x43b1e0, 0x43b177). Under Mplayer (0x4b4cac) the network service (0x574930) and the message pump (0x4411b8) first run until NetEnterGame (0x5748f8, with 0x47f3c8) succeeds; then, in both cases, they run until the network game flag 0x4dd928 is set or the program is closing (0x4dd91c), and the box is destroyed. Advice (9): a message box "Slave Waiting Advice": "Once you join a network game, you must wait for other players to log on. When the game master has enough players the game will begin." Cancel (0x45595f): under Mplayer it posts a quit message, so the pump sets 0x4dd91c and 0x4dd918 and the program ends; then EndDialog. Without Mplayer only EndDialog, which does not end the wait. Under Mplayer only (0x411148): the system menu is removed, Cancel is renamed "Quit Game" and disabled, and a one-second timer (id 2; 0x41104d) counts 0x470110 down from 31 (its value in the data, never reset; the opening step 0x411148 already runs one count, 0x4111a3, so the first text reads 30 and the notification comes after 30 timer ticks; in a second such box in the same run the count goes on below 0, so Cancel is never enabled again; if SetTimer fails, 0x47010c = 0, nothing is counted, text 8 keeps the plain line and Cancel stays enabled, but the notification box still shows at opening when 0x470110 is already 0, 0x41105e-0x411065, 0x41111c), the text reading "… Waiting for N seconds" ("second" at 1). At 0 the timer stops, Cancel is enabled, the text goes back to the plain line and a message box "Mplayer Game Notification" says "It has taken an unusually long amount of time to initiate the Deadlock game. This may be due to simple network slowdowns or there may be a more serious problem with the game master's computer. You can continue waiting or click 'Cancel' to return to your game room." Any other timer message and the box's destruction stop the timer (0x4111ad). The same restyle without the timer (0x4111c7: no system menu, Cancel reads "Quit Game") is given to Select Your Landing Site under Mplayer (0x45ca04).

[mghqw6rscwp.2781] U1.3 New-game screens (0x441680, main-routine call 23), in this order.

[mghqw6rscwp.2853] - Select Your Race (dialog 9800, 0x45bcef; T4).

[mghqw6rscwp.2900] - Approaching Gallius IV (dialog 9850): the progress box while the world is built, at 10, 25, 75, 90 and 100% (0x439737, F18.2) and then at the values the picture steps set (0x43e363, 0x43e0de, 0x43ea39, 0x43e5d7).

[mghqw6rscwp.3028] - Select Your Landing Site (template 9875, 0x45cd1c; F29.1).

[mghqw6rscwp.3088] - The world map opens, centered on the home territory (call 25).

[mghqw6rscwp.3151] U1.4 Each turn, as the player sees it.

[mghqw6rscwp.3191] - Random-event and battle messages are posted; from turn 2, battle reports (message 30) and the new-orders prompt (message 69).

[mghqw6rscwp.3318] - Shipping messages (48) from the last resolve are posted.

[mghqw6rscwp.3376] - Current Events (dialog 10150, 0x43727e) opens.

[mghqw6rscwp.3424] - When the home territory is lost: the surrender prompt (0x442929, F25.1).

[mghqw6rscwp.3498] - The player gives orders on the world map and in the settlement view, then presses End Turn. While others are still playing, the Waiting For Opponents box shows (F37.11).

[mghqw6rscwp.3669] - The turn resolves (missions, economy, battles, upkeep, territory refresh, victory check). The Combat Report can then be opened (F21).

[mghqw6rscwp.3804] U1.5 After a game. DEADLOCK.PRF is written (0x43d049) and the game is closed (0x440fac(1); session 52: the game-running flag 0x47faa0 is cleared and the network saved-game transfer is closed (0x410963); with a non-zero argument, that is after every game (0x443423) and at the program's exit (0x441088), while Load Game passes 0 when it must build a new world (0x438720), the local player leaves the session (0x446dd6(local, 1), T8), which outside a network game (0x47fab0 = -1) only shows the hourglass cursor and then the arrow; the music (0x44f592) and the ambience slots (0x44f3c6) are stopped, the movie or still is closed (0x45417a) and, after the tutorial end (0x44d0f5), the two child windows are destroyed (0x442622, U2) and the sprite store is released (0x44ce34); then the whole allocation table is freed (0x41f2dd: 0x41f260 on each of its 64 entries; a block asked for while all 64 are taken is handed out but not cleared or recorded, so it is never freed, 0x41f241-0x41f255), which also frees the picture buffers 0x4dd910 (the height map), 0x480a70 ('Back Buf') and 0x4dd90c ('Mini Ter'), since all three come from the table allocator 0x41f1a0; after the menu is removed from the main window (SetMenu with 0, 0x441004) their own frees (0x41f260 at 0x441018, 0x441033 and 0x44104e) find no entry, free nothing and only clear the pointers; then the send queue is flushed (0x446aaa), and, with a non-zero argument only (0x44105f-0x441068), the capsule ring is emptied (0x446c3f: both pointers back to 0x5728c4) and the network is shut down (NetShutdown, 0x5748e4)). A game started from MPLAYER or TEN, or a quit, ends the program. Otherwise the flow goes back to the memory test before the start menu (jump to 0x443064), so the help tree, sprites and intro music are set up again and the start menu reopens.

[mghqw6rscwp.124966] Program exit (0x441073, main routine call 70; closed in session 43, U13). In order: the end-of-demo pitch (0x440f71(1), limited version only, U6) unless Multi-Player Setup ended without a connection type, also for Play on Mplayer (0x47faa4); the game is closed (0x440fac(1)); the old palette is selected back into the main window’s DC and the game palette deleted (0x47d928, 0x47d924); the menu is destroyed (0x4dd8d0); the GDI objects made at startup are deleted (0x4dd8e4 from bitmap 55, the brush 0x4dd8e8, 0x4dd8e0 from bitmap 2), then the memory DC (0x4dd8dc) and the main window’s DC (0x4dd8d8); the two child windows 0x4dd8c8 and 0x4dd8cc are destroyed (0x442622); the allocation table is freed (0x41f2dd); Ctl3dUnregister is called (pointer 0x47fc88, a stub that does nothing, since CTL3D32.DLL is never loaded, U1.1); the movie, sound and other libraries are unloaded (0x454694 FreeSmacker, 0x44e5d3, 0x4477d6, 0x440b9d); the main window is destroyed; then 0x440850 calls the pointer 0x47fc98, ChangeDisplaySettingsA since start-up (U1.1), with (0, 0), which puts back the display mode of the Windows settings, and posts the quit message; 0x440b9d leaves that pointer in place, as the GOG patch put ten no-operation bytes over its reset (0x440c2d-0x440c36).

### [mghqw6rscwp.44529] U2 Main window

[mghqw6rscwp.44544] The main window (class XenoMainWnd, proc 0x445199) holds the toolbar along its top and the map area below it; the map area carries the stats bar down its right side. Window behavior (closing, the 66 ms game timer, button clicks, right-click help, the tutorial lock) is in F37.6; balloon tooltips are in F37.10; cursors are in F36. Sizes in this section are in pixels.

[mghqw6rscwp.153491] Child windows (0x442586; not a rule; session 51). When play begins, for a new game (0x4430f3) or a loaded one (0x43877d), 0x44279a sets the game menu and then (0x4427c1) the main window gets two child windows (visible, clipping siblings and children): the toolbar, class XenoSpeedBar (handle 0x4dd8c8), at (0, 0), screen width × bar height (0x577f8c: 32 when the screen is under 1,000 pixels wide, else 40); and the map area, class XenoBackground (0x4dd8cc), at (0, bar height − 1), screen width wide and screen height − caption height (GetSystemMetrics 4, SM_CYCAPTION) − menu height (GetSystemMetrics 15, SM_CYMENU) − bar height − 1 high (0x44258a-0x4425b8; both heights are Windows settings that the exe does not hold), so it overlaps the toolbar's bottom row by one pixel. When either handle is 0 afterwards (0x4427c6-0x4427da), 0x44279a shows the Out of Memory Error box of U9.5 and sets the quit flag 0x4dd918 (0x442888-0x4428a2); the toolbar's sprite set (0x44267d) and the centering are skipped, and a child window that was made is not destroyed there. Both are destroyed (0x442622) when the game is closed (0x440fac at 0x440fe4, U1.5), so after every game, again at program exit (0x44116a), and by the victory or defeat movie before it plays (0x454473 at 0x4544c9).

[mghqw6rscwp.183129] Map-area window (class XenoBackground, proc 0x425ebc; not a rule; session 56). Like the picture windows it keeps an off-screen picture of its client area. Create starts timer 1 at 66 ms (0x42568e; each tick runs 0x4257c9, U9.3); destroy stops the timer and frees the picture (0x4256a3); size remakes the picture (0x421070) and, when that succeeds, stores the window as 0x4dd8cc and lays the area out again (0x4256bd → 0x4253ce); paint copies the picture to the window (0x425832 → 0x421153); WM_HSCROLL and WM_VSCROLL go to 0x425940 and 0x425841 (U4.1). The mouse messages (move 0x425b38, left button down 0x425a5b, up 0x425e9b, double-click 0x425de4, right button down 0x425b7d; F37.13) are handled only while the busy flags 0x47fa90 are all clear; while any is set they go to DefWindowProc, as does every other message. 0x425210, which has no caller, only calls the map redraw 0x425168.

[mghqw6rscwp.156676] Toolbar messages (proc 0x44c61f; not a rule; session 52). While the program is busy (0x47fa90) only size, destroy and paint are handled. Size (0x44c31c): a new off-screen picture the size of the client area is made and filled with color 0 (0x421070; window longs 8 = picture, 0xc = surface slot), the handle, width and height are kept (0x4dd8c8, 0x577f98, 0x577f9c; the width and height are the right and bottom of the rectangle 0x577f90, whose left and top stay 0, that the layout tiles with the background picture, 0x44bfe6) and the buttons are laid out again (0x44bf9e, U2.3). Destroy (0x44c357): the picture is freed (0x421115). Paint (0x44c366): the picture is copied to the window with the game palette (0x421153). The map area (0x4256b3, 0x4256c8, 0x425838) and the picture windows (0x421235 ff.) use the same three helpers; the video window uses the first two (0x453b54, 0x453f80), and its paint 0x453b84 has code of its own.

[mghqw6rscwp.177351] Picture window (class XenoWinG, proc 0x4211f7; not a rule; session 55). The territory pickers' map (0x45ed91) and the picture panels of help, Research and the Skirineen dialog (0x43b6f0) are windows of this class. Like the toolbar it keeps an off-screen picture the size of its client area: size → 0x421070, destroy → 0x421115, paint → 0x421153; erase background returns 1 without erasing. Each left or right button message (down, up, double-click; 0x201–0x206) is posted to the parent dialog as message 0x1A0A with the message number as wParam and the click point as lParam (0x4211d7); everything else goes to DefWindowProc.

[mghqw6rscwp.155303] Main window messages (proc 0x445199; not a rule; session 51). Create (0x444374): the game timer, id 1, every 66 ms. Destroy (0x444389): the quit flags 0x4dd918 and 0x4dd91c are set, the main window handle 0x4dd8c4 is cleared and the timer stopped. Erase background (0x444768): the window is filled black (stock black brush, a pattern copy from (0, 0) whose width and height are the window's right and bottom screen edges (GetWindowRect, 0x444794-0x444797), not its width and height: with the window at (−1, −1) that is screen width + 1 by screen height + 1, which still covers the whole client area). Activate (0x44452d): becoming inactive drops any picture on the pointer without its drop routine (0x430a1d, U3.3) and closes the balloon (0x42621e, F37.10) (0x4444c2); becoming active redoes the palette and redraws (0x4444a4). Switching to another program (activate app, 0x4444f4): pauses sound and music (reason 2, U11.1), closes any movie or still (0x45417a) and the advisor video window (0x4542a7), and does the same as becoming inactive (0x4444d1(1), the Esc routine of F37.1 with the pause); coming back redraws the active window, redoes the palette and lifts the pause (0x44f4b7(2)). Query new palette (message 0x30f, 0x4452ab): the palette is redone and the window redrawn (0x4444a4), and the procedure returns 0. Palette changed (0x444547): unless the window that changed it is the game's own, the palette is redone (0x4444a4). Message 0x7b0 (0x44517b): a "Bad Game File" box, "The game files have been corrupted or tampered with. Deadlock can not run in this state. Please call Accolade customer support."; it is sent by the tamper check 0x42fe65 (from turn 20, on one draw in four), which then posts the quit message.

[mghqw6rscwp.44913] U2.1 Screen-size modes. Two sizes, chosen from the screen width (0x4dd8ec, GetSystemMetrics) just before the main window is made (0x440ca6, in main routine call 7; the window is made in call 9, 0x440ce2; this exe takes a width over 1280 as 1280 and a height over 1024 as 1024, 0x465b93 and 0x465ba9 after GetSystemMetrics):

<!-- table mghqw6rscwp.45042 rows mghqw6rscwp.45043 mghqw6rscwp.45096 mghqw6rscwp.45132 mghqw6rscwp.45206 -->
|  | Screen narrower than 1,000 px | 1,000 px or wider |
| --- | --- | --- |
| Toolbar height (0x577f8c) | 32 | 40 |
| Button icon size (sprite table) | 22 × 22 (0x48368c) | 30 × 30 (0x48188c) |
| Global sprite set loaded (0x43be88) | 4 | 5 |

[mghqw6rscwp.45250] The stats bar uses its own test at 0x424d4c: wider than 1,000 px (strictly) gives the large stats bar of U2.4. So a screen exactly 1,000 px wide gets the large toolbar and the small stats bar.

[mghqw6rscwp.45443] U2.2 Toolbar records (Exe; lists 0x480c84 world, 0x4810a4 settlement, 0x4814f4 battle, picked by view at 0x43be42; at main-routine call 49 (0x44267d at 0x443276, each turn start) and when play begins for a new or loaded game (0x44279a at 0x4427e0, when the toolbar and map-area windows exist) the settlement list is picked when the view is a settlement (0x47fa9c = 1), else the world list; 48-byte records, layout in exe_facts.md). Each record holds: the Interface help entry (byte +0, −1 none), the tooltip name (+2), a button id (+6, −1 for a gap), the kind (+8: 1 gap, 2 readout, 3 button, 0 end of list), the icon frame (+0xa), flags (+0xc: 0x8000 toggle, 0x4000 disabled, 1 pressed), the width in units (+0xe), the rectangle (+0x10, filled at layout), the icon picture (+0x18, filled from the sprite table at 0x44c180 for every record whose icon frame is not −1: that frame's pixels, or frame 0's when the frame has none, 0x44c1a0-0x44c1b9), the readout text (+0x1c, 15 characters) and the routine (+0x2c). The button id is what the tutorial uses to enable one button (0x44c7a0, F37.12); id 0 is shared by several buttons.

[mghqw6rscwp.46174] World and settlement toolbars, left to right (a dash = not on that toolbar; Units = width units):

<!-- table mghqw6rscwp.46272 rows mghqw6rscwp.46273 mghqw6rscwp.46343 mghqw6rscwp.46387 mghqw6rscwp.46412 mghqw6rscwp.46487 mghqw6rscwp.46512 mghqw6rscwp.46555 mghqw6rscwp.46605 mghqw6rscwp.46671 mghqw6rscwp.46714 mghqw6rscwp.46739 mghqw6rscwp.46786 mghqw6rscwp.46837 mghqw6rscwp.46862 mghqw6rscwp.46905 mghqw6rscwp.46978 mghqw6rscwp.47003 mghqw6rscwp.47071 mghqw6rscwp.47119 mghqw6rscwp.47166 mghqw6rscwp.47191 mghqw6rscwp.47241 mghqw6rscwp.47292 mghqw6rscwp.47317 mghqw6rscwp.47352 -->
| Item (tooltip name) | Kind | Units | Icon frame | Id | World | Settlement |
| --- | --- | --- | --- | --- | --- | --- |
| Your Treasury | readout | 4 | — | 1 | Yes | Yes |
| gap |  | 1 |  |  | Yes | Yes |
| Turn Number (world) / Game Turn (settlement) | readout | 2 | — | 2 | Yes | Yes |
| gap |  | 1 |  |  | Yes | Yes |
| Combat Report | button | 1 | 0 | 0 | Yes | Yes |
| Colony Stats. Report | button | 1 | 1 | 0 | Yes | Yes |
| Research Report | button | 1 | 2 | 47 world, 0 settlement | Yes | Yes |
| Events Report | button | 1 | 3 | 0 | Yes | Yes |
| gap |  | 1 |  |  | Yes | Yes |
| Send Chat Message | button | 1 | 8 | 0 | Yes | Yes |
| Contact Black Market | button | 1 | 10 | 0 | Yes | Yes |
| gap |  | 1 |  |  | Yes | Yes |
| Set Tax Rates | button | 1 | 7 | 0 | Yes | Yes |
| View Territory Morale | button | 1 | 14 | 0 world, 30 settlement | Yes | Yes |
| gap |  | 1 |  |  | Yes | Yes |
| Toggle Units/Stockpiles on Map (toggle) | button | 1 | 6 | 99 | Yes | — |
| Start Construction | button | 1 | 16 | 12 | — | Yes |
| Demolish Building | button | 1 | 17 | 99 | — | Yes |
| gap |  | 1 |  |  | Yes | Yes |
| Zoom In to Settlement | button | 1 | 4 | 11 | Yes | — |
| Zoom Out to World View | button | 1 | 5 | 22 | — | Yes |
| gap |  | 1 |  |  | Yes | Yes |
| Help | button | 1 | 11 | 0 | Yes | Yes |
| End Turn | button | 2 | 18 (double width) | 23 | Yes | Yes |

[mghqw6rscwp.47407] The gap names read "Nothing". Routines and right-click help entries are in the F37.6 table.

[mghqw6rscwp.157365] Button state (session 52). When a settlement view opens outside the tutorial (0x44b0d5 calls 0x44b09d only while the tutorial flag 0x499c20 is 0, 0x44b125) and at the start of every turn's orders (0x4362e8, in the tutorial too, F37.12), nothing changes while there is no settlement-view territory (0x577f7c = 0, 0x44b0a0-0x44b0a7; only the turn's-orders call can meet this, before any settlement view was opened or after one opened on a cell with no territory, 0x44b135-0x44b137); else every button of all three lists is enabled (0x44c7df) if the local colony sees the territory at level 4; otherwise Start Construction (id 12) and Demolish Building (id 99) are disabled (0x44c83a sets flag 0x4000 on every settlement button with that id, without a new layout). At game start (ResetVariables 0x44195c → 0x44bcbc) the timer readout is cleared (0x4816dc = 0) and no button is pressed (0x4816d8 = −1). 0x44c23b (no callers) would set the picture (+0x18) of the first button with a given id in a list (it stops there, 0x44c255-0x44c258) and lay the toolbar out again when that list is shown.

[mghqw6rscwp.47499] Battle toolbar (Combat Report replay, F21), left to right: a lead gap of 8 units; Replay Battle (frame 19); End Battle (20); Pause Battle (23, toggle, id 99); gap; Previous Battle (21, id 1); Next Battle (22, id 2); gap; Exit Battle Report (24, double width, 2 units, id 23). No battle button has a help entry. 0x44c867 disables Previous (1) or Next (2) at the ends of the list.

[mghqw6rscwp.47878] Icon frames 9, 12, 13 and 15 are 1 × 1 placeholders in both sprite tables; no toolbar uses them. Frames 0–17 are square, 18 and 24 are double width (44 × 22 or 60 × 30), 19–24 have their hot spot at the left edge.

[mghqw6rscwp.48092] U2.3 Toolbar layout and drawing (0x44bf9e, run on every change). With H the toolbar height:

[mghqw6rscwp.48185] - One unit is H − 10 pixels. An item is units × (H − 10) + 4 pixels wide; a gap is a third of that, rounded down (0x44c120-0x44c128): 8 pixels for a one-unit gap on the 32-pixel bar, 11 on the 40-pixel bar. Items start at x = 8 and overlap by one pixel (each starts width − 1 after the last).

[mghqw6rscwp.48370] - Every item's stored rectangle (used for clicks) is H − 6 high, at y = 2 (0x44c02d-0x44c03b), but a button is drawn one pixel lower: its outline at y = 3, H − 6 high, its face at y = 4, H − 8 high, and its icon and overlay at y = 5, H − 10 high (0x44c060-0x44c0d8); a readout's sunken box and its text box are drawn at y = 8, H − 16 high (0x44c0f5-0x44c119). At H = 32 a button is 26 wide, the treasury 92 and the turn readout and End Turn 48; at H = 40 these are 34, 124 and 64.

[mghqw6rscwp.48528] - A button: an outline (0x44bde4: palette 0, not clipped, with its four corner pixels left out: top and bottom edges from x + 1, w − 2 long, left and right edges from y + 1, h − 2 long), a face drawn raised or pressed by flag 1 (0x43a1b8 in mode 2, below), then the icon inset 2 pixels, copied opaque, width − 4 by H − 10, with width − 4 as its row length; the icon frame’s own width and height (U2.2 frame sizes above) are not read (0x44c08c-0x44c0ac). A disabled button (flag 0x4000) gets the grid hatch tile (sprite group 3, one 32 x 32 frame, picture 0x484314) over its icon, copied with pixel 0 transparent in the icon’s place and size but with the tile’s own row length of 32 (0x484310; 0x44c0b1-0x44c0d8), so on a double-width button the columns past 32 show the pixels of the tile’s next row.

[mghqw6rscwp.48713] - A readout: a sunken box (0x44bcce) with its text (0x44fb7e). The box (x, y, w, h), not clipped, has corners cut by 3 pixels: top edge palette 0 and bottom edge palette 255 from x + 3, w − 6 long; left edge palette 0 and right edge palette 255 from y + 3, h − 6 long; the corner steps are top-left 2 pixels at (x + 1, y + 1) and 1 at (x + 1, y + 2) in palette 0, top-right 2 pixels at (x + w − 3, y + 1) in palette 0 and 1 at (x + w − 2, y + 2) in 255, bottom-left 1 pixel at (x + 1, y + h − 3) in 0 and 2 at (x + 1, y + h − 2) in 255, bottom-right 1 pixel at (x + w − 2, y + h − 3) and 2 at (x + w − 3, y + h − 2) in 255. 0x44c27b fills the texts for the local player: the treasury as credits followed by " Cr." and the turn number, each text cut to its first 15 characters (0x44c209, 0x45f4c4), so from 1,000,000,000 credits on, or at −100,000,000 credits or less, the end of " Cr." is lost ("1,000,000,000 C") (0x44c1ef copies a text into the first item with that id in the list it is given and lays the toolbar out again only when that list is the one shown; 0x44c27b fills the world list and the settlement list in turn, so either view shows the current texts); then it redraws the stats bar's Production and Research parts (0x425287 and 0x425361, at 0x44c30c and 0x44c311: unless 0x47faf0 is set, each draws its part again, 0x4247b3 or 0x4242c8, invalidates the part's rectangle and repaints the movie window, 0x4543dc).

[mghqw6rscwp.48950] - Countdown: while a turn countdown runs (T2; seconds left in 0x4816dc, set by 0x44c16c), the item with id 23 shows the seconds as digit pictures centered on it (0x44be48; capped at 999; no leading zeros). The run is 1 + the digit frames’ widths wide and starts at the item’s left + (item width − run width) ÷ 2; every digit has the top item top + (item height − height of digit frame 0) ÷ 2, both rounded toward zero (0x44be5b-0x44be75, 0x44bf50-0x44bf5d); the frames’ hot spots are not used. The digits come from sprite table 0x48353c, frames 0–9, or 10–19 while fewer than 10 seconds remain. Exit Battle Report also has id 23, so it shows the digits too when a countdown runs during a replay.

[mghqw6rscwp.49338] - A button shows pressed (flag 1) while the pointer is over it and its id is the pressed id 0x4816d8; a move clears flag 1 of every other item except toggles and disabled ones (0x44c564: 0x44c5c2-0x44c5f8). The item with the pressed id gets its whole flags word set to 1 (0x44c5c2-0x44c5d5), so a toggle with that id loses its toggle bit and acts on release from then on, until the program closes. Id 99 makes this possible: Demolish Building and Toggle Units/Stockpiles share it, so press Demolish, release outside the toolbar, go to the world view and move over the toggle. The held mouse buttons are not looked at (0x44c56a), and most buttons share id 0 (U2.2), so while Combat Report is held, moving onto Colony Stats. Report shows that one pressed instead. No walk stops at the first item hit, so on the pixel column two neighboring items share both show pressed. The toolbar does not take the mouse capture (U2, window procedures): after the left button is released outside the toolbar the pressed id stays, a button the pointer left the toolbar from stays drawn pressed, and that button then shows pressed whenever the pointer is over it, with or without a mouse button held, until the next left-button release in the toolbar sets the pressed id to -1 (0x44c547) or a press on another button that is not a toggle replaces it.

[mghqw6rscwp.132637] Dialog backgrounds and frames (session 48). Dialogs are painted with Windows drawing calls, not the game's own surface. Tile fill 0x43afac(dc, bitmap, rect, 128, 64) lays the bitmap of resource 2 (0x4dd8e0) on a 128 × 64 grid of the rect's own coordinates; when 0x47d51c is 0 it fills light gray instead (stock brush), one column and one row more than the tiles cover (0x43b093-0x43b0aa). 0x47d51c starts at 1 and is cleared at start-up (0x442eb6) when the command line begins with "-p" or the game was started with MPLAYER or TEN, so those starts have plain gray dialogs. Dialog procs use three helpers: WM_ERASEBKGND → 0x43b1e0(window) tiles the area to repaint (the whole client area when the update rect is empty) and then draws a one-pixel sunken edge round the client area, on a device context of its own (GetDC, 0x43b1ec), and marks the painted area for repainting without erasing (0x43b23d); WM_CTLCOLORSTATIC → 0x43b177 tiles the static control's own client area, sets transparent text and returns a hollow brush, so labels sit on the tiled picture; WM_CTLCOLORBTN → 0x43b1b7 gives buttons with an id above 9 (check and radio boxes) transparent text and the 8 by 8 pattern brush of bitmap 55 (0x4dd8e8); lower ids keep the Windows default. On Windows 11 that pattern is not seen: Windows sends WM_CTLCOLORSTATIC for radio buttons (seen in a test window of our own), so 0x43b177 answers and they show the same tiles as the labels, starting at each button’s own corner (exact captures of 9800, equal to the pixel). 0x43b177 tiles the whole control each time Windows asks, so a redraw of only a part of the button wipes its label: the reason why, on Windows 11, some buttons lose their label after a click (captures of 9800 and 9700; in a test window of our own with template 9700 every clicked radio button lost its label with this answer and none without it, 2026-12-23). Bevel 0x43ac05(dc, rect, sunken) draws one-pixel lines with no fill: sunken = dark gray (75, 75, 75) top and left, white bottom and right; raised = the reverse. XenoCustom panels (class proc 0x4300a3; paint 0x42ff18 on WM_PAINT, WM_ERASEBKGND ignored) tile their client area, then draw by the low four bits of the window style: 7 = a chamfered outline with 4-pixel cut corners: the top edge and the top-right cut black, the right edge, the bottom-right cut and the bottom edge white, then the bottom-left cut, the left edge and the top-left cut black (stock pens, 0x42ffc3-0x430084); any style other than 7, 8 and 9 gets the tiling only, with no frame (0x42ff5e-0x42ff67); 8 = raised edge, then 4 pixels in, a sunken edge; 9 = sunken edge with a raised edge 1 pixel inside (an etched groove). The only XenoCustom controls are the three style-9 panels of Select Your Race 9800. Picture button 0x43ade8(draw-item record, bitmap, w, h) fills the item light gray with a black outline, centers the w × h picture with at least 2 pixels of margin (0x43a8e2; the height copied is the smaller of the width copied and the item height − 4, not h, 0x43aea6-0x43aeb8, which shows nothing for the two 16 × 16 pictures in use) and adds a bevel 1 pixel in, sunken while pressed (its only callers: the Trading Materials arrows, 0x426f31, and the minus and plus buttons 53-57 and 63-67 of Building Production 12500 and 12600, 0x456cae; 0x45daf4 uses the blit 0x43af18). Blit 0x43af18 copies a whole bitmap to (x, y); 0x43af60, a stretched copy of the upper left part of a bitmap to the upper left corner of a device context (StretchBlt, both places 0, 0, each with a size of its own), has no caller.

[mghqw6rscwp.138819] Dialog item helpers (session 49). Percent bar 0x43a79a(dc, rect, color, percent, text): two one-pixel sunken bevels (0x43ac05) inside the rect, then, with w = (right − 2) × percent ÷ 100 (right as given, before the bevels; rounded toward zero), the inside from y = 2 is filled with the color from x = 2 to w − 1 (the fill is asked for up to 2 + w but the clip region set before it ends at w, 0x43a7fe, 0x43a830; nothing for w of 2 or less) and light gray (stock brush) from 2 + w on, so the two columns w and w + 1 are painted by neither and keep what was there (at 100% the gray’s region runs backward and does paint them, 0x43a86e-0x43a8b8, seen on Windows 11); the centered one-line text is drawn in white clipped to x = 2 to w and in black clipped from x = 2 + w (0x43a7eb-0x43a7f5, 0x43a830, 0x43a86e), so it changes color where the bar ends and the 2-pixel strip between the two parts shows no text; when the text is null the white text is skipped (0x43a844) but the black one is not (0x43a8d5); no caller passes null. The fixed starting point (2, 2) suits a rectangle at (0, 0), which every caller passes (a client rectangle or a draw-item rectangle). Users include the progress box of U6.5 (navy 0x800000, text "N%"). Picture list item 0x43a978(draw item, state, frame record, text, w, h, text format), used for owner-drawn list and combo rows: unless state is −1 it fills the item rect (no outline) navy with white text when state bit 0 (selected) is set, else white with black text. The frame is read from SPRITELG.DAT into 0x4e11a8 when not in memory (dropping any pointer picture first, U3.3). w is rounded up to even when there is a picture. A frame of exactly w × h and at least 32 wide is shown as it is; any other frame of up to 2,500 pixels is centered in a w × h box of the item's background, chosen by the draw-item record's own state (+0x10 bit 0, selected), not by the state argument: the palette index nearest navy (0x800000) in the palette that was selected in the device context before the call (the game palette 0x47d924 is selected and the old one put back, and the old one is searched, 0x43a98d-0x43a9ac; that device context is the one Windows passes in the draw-item record, +0x18, and the game never leaves a palette selected in such a device context, every SelectPalette of the exe being undone except the one on the main window’s own device context 0x4dd8d8, so the palette searched is the one Windows’ control code had selected: a newly obtained device context holds DEFAULT_PALETTE, the system’s static colors (Microsoft’s Display Device Context Defaults and GetStockObject pages), and in the running game (2026-12-18) the box around the picture of a selected research row in Statistics is navy, as these colors give), else 255; so with state -1 (0x426c21, 0x4586b4, 0x4586e5) no rect is filled while a selected item still gets that background (0x43aaf3) with pixel 0 transparent; larger frames are not shown. The picture goes at the item's top-left (0x43a8e2, U10.1) and the text starts w + 8 to the right.

[mghqw6rscwp.154073] Dialog placement and default button (session 51). Most dialogs are placed by 0x441339: x = (screen width − w) ÷ 2, y = (screen height − h) ÷ 3, both rounded toward zero, where w and h are the dialog’s whole window size from GetWindowRect, frame and caption included (0x441349-0x441376; the result of GetWindowRect is not tested, so were the call to fail, w and h would come from the stack bytes left in the rectangle, 0x441344-0x441357); the size is kept, and the box goes to the top of the Z order without being redrawn by the move (SetWindowPos with insert-after 0 and flags 9 = SWP_NOSIZE + SWP_NOREDRAW, 0x441378-0x441383). Select Your Landing Site (init 0x45c91e, at 0x45ca0a) uses 0x441390 instead: the same y, and the same x unless w + 450 is more than the screen width, when x = screen width − w − 225; it too keeps the size and brings the box to the top, and lets the move redraw it (flags 1, 0x4413ed). Default button 0x4412dd(dialog, id): when the dialog has a default button (DM_GETDEFID), that button is set back to a plain push button (BM_SETSTYLE, redrawn); then id becomes the default (DM_SETDEFID) and gets the keyboard focus. Seven dialog inits use it (eight calls), among them Select Your Landing Site (OK when the local player picks, else Advice; both calls in 0x45c6c7) and the Re-synching Machines box (Advice, U6.5).

[mghqw6rscwp.49426] U2.4 Stats bar (layout 0x424d2f; screen parts 0x477ed4, 32 bytes each: on flag, framed flag +4 (1 for World Map, Satellite Map and Production, 0 for Morale and Research; no instruction writes it), rectangle at +8, draw routine +0x18 (every part holds there the empty routine 0x424ac0, which nothing calls), name +0x1c: World Map, Satellite Map, Morale, Research, Production; no instruction reads the names, session 78). A column down the right of the map area, 12 pixels in from its right edge. Its width is the larger of 180 and S (0x424d6e-0x424d8c), where S is 300 on a screen wider than 1,000 px and 150 otherwise.

<!-- table mghqw6rscwp.49736 rows mghqw6rscwp.49737 mghqw6rscwp.49799 mghqw6rscwp.49875 mghqw6rscwp.49912 mghqw6rscwp.49951 -->
| Part (internal name) | Top | Height | Right-click help (F37.7) |
| --- | --- | --- | --- |
| Satellite Map | 12 | S, then fitted to the world | Interface: Satellite View |
| Morale | S + 18 | 24 | Population Bar |
| Research | S + 48 | 24 | Technology Bar |
| Production | S + 78 | to 12 pixels above the bottom | Colony Stockpile Box |

[mghqw6rscwp.50025] Part 0, World Map, is the rest of the map area. The satellite map is fitted to the world (0x44bbe8): one cell is min(width ÷ world columns, height ÷ world rows) pixels (0x577f88), and the picture (buffer "Mini Ter") is centered across the column; the picture is made only at the first fit (while 0x4dd90c is 0, 0x44bc79-0x44bc80), so later layouts refit the part but keep that picture until the game close frees it (0x44103f-0x441055). While 0x47faf0 is set (View Stats Bar, Space, U3.2) the layout clears the on flags of the four parts and sets only the map part’s (0x424eac-0x424ebe), and the four parts are not drawn (0x425422); but their rectangles keep the places the last layout with the bar shown gave them (all zero, matching nothing, when the bar has not been shown since the program started), and the hit test 0x424ff8 reads only the rectangles, never the on flags, trying part 0 first. Where the map part’s new rectangle does not cover an old part, a press or a double-click on the old satellite map place still acts as on the satellite map (0x425a96, 0x425e0a), and a right-click or the balloon help on any old part still answers as with the bar shown (0x425bb0, 0x4254b3). In the battle view no part answers the mouse (0x424ff8 gives −1).

[mghqw6rscwp.179761] Morale part (part 2, 0x4245b5; not a rule; session 56). Nothing is drawn while 0x47faf0 is set. The part's rectangle (0x477f1c–0x477f28) is clipped (0x439eda) and tiled with the background picture (U2.3), and the SPRITELG.DAT frame record 0x48369c is drawn centered in a box 24 pixels wide at the left edge (0x42426d). The local player's colonists are summed over all its territories into happy and unhappy (0x42455c → 0x440114, F28.3). From 32 pixels in, the happy icon (sprite group 86 + race, frame 0) is drawn centered in a band 24 pixels high (each icon's top is the larger of the part's top and the part's top + (band height - frame height) / 2, rounded toward zero, so an icon taller than its band starts at the part's top: 0x4246cd-0x4246f5, 0x424721-0x424749; frame 13, 18 to 23 pixels high, is always taller than its 12-pixel band below) and "x n" (the happy count) 8 pixels after it in color 0xFF; when the unhappy count is not 0, 60 pixels further on come the unhappy icon (frame 13 of the same group, centered in a band 12 pixels high) and its "x n" in color 0xDA. The text is meant to be centered down the part (0x44f95f), but its height is measured from the text buffer before anything is written there (0x424694-0x4246ac), so it depends on bytes left on the stack: text one line high when they start with a byte other than 0 and hold no line break before the first 0; no height, so the text starts at the middle of the part, when the first byte is 0; more lines when they hold line breaks. Which of these happens in play is not known from the code. The part is then invalidated and the movie window repainted (0x4543dc: window 0x4a75fc, a pop-up clip, the opening movie or a dialog's movie; nothing when there is none).

[mghqw6rscwp.312590] Research part (part 3, 0x4242c8; not a rule). Nothing is drawn while 0x47faf0 is set. With x, y, w and h the part's rectangle (0x477f3c–0x477f48), the area is clipped (0x439eda, w + 1 by h + 1) and tiled with the background picture (U2.3), and the SPRITELG.DAT frame record 0x4836ac is drawn centered in a box 24 pixels wide at the left edge (0x42426d). From x + 32 the name of the local player's current research (player +0x3a, technology record +0x14; 'Nothing' for 0) is drawn in color 0xFF, centered down the top 12 pixels (0x44f95f). Below it a bar box at (x + 32, y + 12), w − 32 wide and 12 high, is filled with palette 0 (0x43a565 mode 1). When there is a current research, with its cost c (technology record +0x1e, 0x44dd41), the colony's progress v on it (technology record word +0x6 + 2 × the player's number) and the colony's research points per turn r (colony summary +0x10, 0x43f4b5): the invested share is v × 100 ÷ c and the projected share that value plus r × 100 ÷ c, each then held to at most 100 (the projected share adds the invested share before it is held); each bar is share × (w − 32) ÷ 100 pixels wide, every division rounded toward zero, and is drawn as six stripes 2 pixels high ((12 + 5) ÷ 6) from the top of the box, the projected bar in palette 0xE5 + 3, 2, 0, 1, 2, 4 (table 0x478064) and then over it the invested bar in 0xEA + the same steps; a bar 0 pixels wide is left out. Last, a sunken bevel round the bar box (0x43a1b8 mode 2, flag 1); the part is invalidated and the movie window repainted (0x4543dc, U10).

[mghqw6rscwp.180658] Production part (part 4, 0x4247b3; not a rule; session 56). Nothing is drawn while 0x47faf0 is set. With W and H the part's width and height plus 1, the area is clipped and filled with palette 0 (0x43a565 mode 1); sprite group 9 frame 0 (300 × 91) is drawn along the bottom edge from the left, frame 1 (109 × 100) in the top-left corner and frame 2 (133 × 100) in the top-right corner. Ten stockpiles follow in four rows (table 0x477f74: column, row, resource, icon frame of group 8): Food and Wood in row 0 (columns −1, +1); Energy, Iron and Endurium in row 1 (−2, 0, +2); Anti-matter, Steel and Triidium in row 2 (−2, 0, +2); Electronics and Art in row 3 (−1, +1). With column step c = (W − 90) ÷ 4 + 34 (rounded toward zero, 0x4248ef-0x4248ff) and row step r = (H − 120) ÷ 5 + 30, an icon's point is x = left + (column × c + W) ÷ 2 and y = top + (row + 1) × r − 8, moved 4 pixels up in row 1 and 3 down in row 2; the icon is drawn at that point plus its hot spot, and its place in the part is kept (0x4bf6a0, 0x4bf6c8) for the stockpile balloon text. The values come from the local player's colony summary (0x43f4b5): the stock (+0x20 + 4 × resource, thousands commas 0x441405) centered in the box at (x + 2, y − 2), 2 wide and 10 high, so on about (x + 3, y + 3), a little below the point (0x4249fe-0x424a13), in color 0xFF (the stock text is written into an 8-byte buffer that lies just before the stored row step, 0x4249ce-0x4249e4: a stock of 1,000,000 or more, possible only with 100 or more of the colony's territories at the 10,000 cap of F23.1, writes its last digit and the ending 0 over the row step's low two bytes, so every later stockpile of that draw is placed with a wrong row step, 78 + that digit when the part is at least 120 pixels high, read again at 0x424946), and below it (box x + 2, y + 6) the net change (+0x4c + 4 × resource): "+n" in color 0xEA, or the negative number in color 0xDA. Font slot 0 is used and the main font (0x4dd8fc) put back afterwards; then the part is invalidated and 0x4543dc runs.

[mghqw6rscwp.333616] Network turn-done boxes (0x424174; not a rule). Only in a network game (0x47fab0 not −1) and not while quitting (0x4dd918), on surface 1 (0x439f66): for each player slot 0 to 6 whose type (+0x1) is above 0, a box 12 wide and 8 high at x = the screen width (0x4dd8ec) − 16 × the player count (0x47fb48) − 4 + 16 × slot, y = 1, filled with the race's color (0x43a565 mode 1; palette index by race from table 0x478030: ChCht 214, Cyth 206, Humans 212, Maug 239, Re'lu 217, Tarth 218, Uva Mosk 219) and given a bevel (0x43a1b8 mode 2) that is raised while the player has not ended the turn (+0x8 = 0) and sunken once it has. The row's start counts the players but each box is placed by its slot, so the row fits only when the players in use hold the first slots; a box whose slot equals the count starts 4 pixels before the right edge, so only its left 4 columns show, and boxes of later slots lie past the edge and do not show (0x4241a9-0x4241da). Then the rectangle from (start, 1) to (start + 16 × count + 1, 10) of the map-area window (0x4dd8cc) is invalidated and the movie window repainted (0x4543dc). It runs after every layout of the map area (0x4253ce, at 0x425444), in the world, settlement and battle views alike, in the orders step (0x4362ca) before the computer players move (0x43631b) and again when the wait for the humans has ended (0x43641b), and when a colony ends or takes back its turn (0x4464b1, 0x446463, 0x445380).

### [mghqw6rscwp.4135] U3 Menus, keys and mouse

[mghqw6rscwp.4160] The menu bar has six menus (menu resource 100) and 45 keys (accelerator table 400). What each command does, and when items are grayed, is in F37.1 and F37.2; mouse use on the world map is in F37.13. This section records the exact layout.

[mghqw6rscwp.4398] U3.1 Menu bar, top to bottom. An underlined letter is shown here after &; the key text is right-aligned in the menu. A rule marks a separator.

<!-- table mghqw6rscwp.4541 rows mghqw6rscwp.4542 mghqw6rscwp.4575 mghqw6rscwp.4769 mghqw6rscwp.5081 mghqw6rscwp.5234 mghqw6rscwp.5414 mghqw6rscwp.5451 -->
| Menu | Items in order (command) |
| --- | --- |
| &File | &New Game Ctrl+N (110) · &Load Game… Ctrl+L (120) · &Save Game… Ctrl+S (130) · — · &Personal Settings… Ctrl+O (150) · Message &Filter… Ctrl+F (151) · — · E&xit to Windows Alt+F4 (160) |
| &Map | &Next Territory N (630) · &Previous Territory P (640) · — · &Zoom In to Settlement + (650) · Zoom &Out from Settlement − (651) · — · &Top-down World F7 (995) · &View Stats Bar Space (405) · Change &Borders B (408) · &Center on Territory C (409) · Show &Flat Buildings F (412) · — · &End Turn Alt+E (350) |
| &Reports | &View Game Options (813) · — · &Combat Report F2 (801) · Empire &Stats Report F3 (802) · &Research Report F4 (540) · &Events Report F5 (803) |
| &Diplomacy | &Contact Skirineen F8 (310) · &Send Message F6 (804) · Send &Insult Ctrl+I (413) · Send &Threat Ctrl+T (414) · Send &Brag Ctrl+B (415) · Send Com&plaint Ctrl+C (416) |
| Ta&xes | &Set Tax Rates Alt+T (510) |
| &Help | &Contents F1 (900) · — · I&nterface (901) · Colony &Upkeep (902) · &Resources (903) · &Buildings (904) · &Military Units (905) · Unit &Orders and Missions (906) · &Technology (907) · B&lack Market (908) · &Diplomacy (909) · Random &Events (910) · Rac&ial Abilities (911) · &Strategy Tips (912) · — · &About Deadlock (140) |

[mghqw6rscwp.5782] Notes: the Alt+1 to Alt+6 tax-level items (513–518) are not in the resource; the menu code checks them by the tax level (F37.2). The + and − keys are the numeric-keypad keys only. New Game has no three dots in the resource. Three item texts have a space before the tab that starts the key text: '&Next Territory ', '&Previous Territory ' and '&End Turn '. No underlined letter is used twice within a menu. The Help menu’s flags in the resource (0x5b7cf4) mark it as a popup, as the last popup of the bar and with MF_HELP, the flag with which a menu resource asks Windows to put that menu at the right end of the menu bar; where it is placed is up to Windows, not the game’s code.

[mghqw6rscwp.5962] U3.2 Keys (accelerator table 400).

<!-- table mghqw6rscwp.5997 rows mghqw6rscwp.5998 mghqw6rscwp.6026 mghqw6rscwp.6098 mghqw6rscwp.6199 mghqw6rscwp.6245 mghqw6rscwp.6316 mghqw6rscwp.6336 mghqw6rscwp.6352 mghqw6rscwp.6397 mghqw6rscwp.6443 mghqw6rscwp.6470 mghqw6rscwp.6505 mghqw6rscwp.6535 mghqw6rscwp.6563 mghqw6rscwp.6602 mghqw6rscwp.6625 -->
| Key | Command | In the menu |
| --- | --- | --- |
| Ctrl+N, Ctrl+L, Ctrl+S, Ctrl+O, Ctrl+F | 110, 120, 130, 150, 151 | File |
| N, P, Num+, Num−, F7, Space, B, C, F, Alt+E | 630, 640, 650, 651, 995, 405, 408, 409, 412, 350 | Map |
| F2, F3, F4, F5 | 801, 802, 540, 803 | Reports |
| F8, F6, Ctrl+I, Ctrl+T, Ctrl+B, Ctrl+C | 310, 804, 413–416 | Diplomacy |
| Alt+T | 510 | Taxes |
| F1 | 900 | Help |
| Alt+1 … Alt+6 | 513–518 (tax level 0–5) | no |
| Left, Right, Up, Down | 401–404 (scroll) | no |
| PgUp, PgDn | 406, 407 | no |
| Esc | 410 (cancel mouse mode) | no |
| Del | 411 (Disband Unit) | no |
| D | 807 (arm Demolish) | no |
| Ctrl+M | 550 (handled by nothing) | no |
| F10 | 990 (debug) | no |
| Ctrl+F1 | 961 (Command Code Input, F37.8) | no |

[mghqw6rscwp.6672] Ctrl+C sends a Complaint; it is not Copy. Exit to Windows shows Alt+F4 but has no entry of its own in table 400 (Windows supplies Alt+F4).

[mghqw6rscwp.237018] Menu and key table in the code (session 88; data file menus_keys.json). The main window is made without a menu, and its class names none. The start-up routine 0x440ce2 loads menu 100 (LoadMenuA at 0x440d4c, handle in 0x4dd8d0) and key table 400 (LoadAcceleratorsA at 0x440e0e, handle in 0x4dd8c0). The menu bar is put on the main window (0x4dd8c4) when play begins, for a new game and after a save has been loaded (SetMenu at 0x4427af in 0x44279a), and taken off when the game is closed (SetMenu with 0 at 0x441004 in 0x440fac), so the setup screens have no menu bar. The menu is freed at program exit (DestroyMenu at 0x4410d1 in 0x441073). The exe imports no function that adds, changes or removes a menu item or shows a pop-up menu: the bar always holds exactly the items of resource 100, and the code only grays and checks them (F37.2). The keys work in one place, the message pump 0x4411b8 (TranslateAcceleratorA at 0x4412bb): a key of the table becomes a command of the main window and the key message goes no further. The table takes an entry only when Shift, Ctrl and Alt are held exactly as the entry says, so B and Ctrl+B are different keys. ResetVariables 0x44195c also hands the key-table handle to the network library (NetInitDLLPtrs through 0x574910, call at 0x441ac9); DLNET.DLL and DLNETNT.DLL import TranslateAcceleratorA themselves, and what they do with the table is not in the exe.

[mghqw6rscwp.238645] Menu state in the code (session 88; menus_keys.json menu_state; the rule is F37.2). The exe has 17 EnableMenuItem, 7 CheckMenuItem and 4 DrawMenuBar calls in six routines: the menu state routine 0x444592 (WM_INITMENU), 0x43576f and 0x4357a8 (Combat Report replay), 0x435d61 (commands 513–518), 0x44d018 and 0x44d0f5 (tutorial start and end). Single items are grayed by command number and whole menus by their place on the bar (0 File to 5 Help), after which the bar is redrawn. The two loops of the Combat Report run over places 0 to 9, but the bar has only six. Keys and grayed items (Windows, not the exe): Microsoft's description of TranslateAccelerator says that for a key whose command is a menu item Windows first sends WM_INITMENU, so 0x444592 runs before the command, and that it sends no command when that item is disabled or grayed. Whether a key is also stopped when only its whole menu is grayed by place (Combat Report replay, tutorial) is not in the exe; in the running game (2026-12-18) it is: F3 and F4 do nothing in a replay, and F3, F4, C and Alt+E do nothing in the tutorial, while D, which has no menu item, still works there.

[mghqw6rscwp.239657] Commands in the code (session 88; menus_keys.json main_window and commands; the rules are F37.1). The main window (class XenoMainWnd, procedure 0x445199) handles thirteen messages: WM_CREATE, WM_DESTROY, WM_SIZE, WM_ACTIVATE, WM_CLOSE, WM_ERASEBKGND, WM_ACTIVATEAPP, WM_COMMAND, WM_TIMER, WM_INITMENU, WM_QUERYNEWPALETTE, WM_PALETTECHANGED and the program's own 0x7b0. It has no case for a key or mouse message, so keys reach it only as commands. WM_COMMAND goes to the command switch 0x444b09, which has 69 cases in 61 blocks. All 42 menu items and all 45 keys but Ctrl+M (550) have a case. Ten cases have no menu item and no key: 351, 352, 610, 806, 962, 963 and 991–994. The code never sends the main window a command (0x111 is pushed in two places, both for dialogs, and no SendMessageA or PostMessageA call carries it to the main window), and the only windows of a standard control class are two scroll bars, so these ten cases are never reached. The routines of 610, 962 and 963 run another way (F37.8). Those of 351, 352, 806 and 991–994 are reached by nothing: Global Production 13700 and Budget Allocation 14200 never open in play, the Not Implemented Yet line is never written (806 shows no box: 0x444afa only appends "Turn nnn: Not Implemented Yet" to DEBUG.TXT through 0x430287 and 0x430140), and the debug flags are never switched. Toolbar buttons call their routines through the button tables, not by command.

[mghqw6rscwp.241078] Window procedures, keys and the mouse (session 89; menus_keys.json window_procedures). The exe has eleven window procedures: those of its seven classes and four that a dialog's init routine puts on button controls with SetWindowLongA (index -4). They are the eleven routines that call DefWindowProcA; the exe does not import CallWindowProcA, RegisterClassExA, SetWindowsHookExA, SetCapture, SetClassLongA or GetMessageA. None of the eleven has a case for a key message (0x100–0x107), so a key pressed over the main window, the game view, the toolbar or a picture window does nothing by itself: keys act through the key table, in dialogs (U6) and where the code asks for the state of a key. Mouse messages by procedure. Game view (XenoBackground 0x425ebc): move 0x425b38, left down 0x425a5b, left up 0x425e9b, left double-click 0x425de4, right down 0x425b7d. Toolbar (XenoSpeedBar 0x44c61f): move 0x44c564, left down 0x44c375, left up 0x44c48b, right down 0x44c40b. The toolbar has no case for WM_LBUTTONDBLCLK although its class has the CS_DBLCLKS style: a second left press on a button within the double-click time goes to DefWindowProcA and presses nothing, and the release that follows finds no pressed button, so a quick double click acts only once and a quick second click is lost. Picture window (XenoWinG 0x4211f7): left and right down, up and double-click (0x201–0x206), all through 0x4211d7. Percent bars of Building Production (0x456b03; controls 38–42 of 12500 and 12600, set at 0x45710f): left down and move with the left button held 0x456aaa, left up ends the drag (cell 0x4aef8c). Volume bars of Personal Settings (0x45d30b; controls 29 and 30 of 13100, set at 0x45d400 and 0x45d415): left down and move with the left button held 0x45d274. Bars of Global Production (0x45d8fc; controls 20–34 of 13700, set at 0x45d9ce, 0x45da25 and 0x45da4c): move 0x45d8e4, left down 0x45d855. Sliders of World Creation (0x45ea7d; controls 16–23 of 9750, set at 0x45eb5c): move 0x45ea17, left down 0x45ea2f. None of these four procedures answers WM_LBUTTONDBLCLK: the controls are buttons, whose window class has CS_DBLCLKS, so a second press within the double-click time arrives as WM_LBUTTONDBLCLK and goes to DefWindowProcA, and that press does not move the bar or slider (a move with the button held then does). The main window, the balloon window (XenoBalloonWnd 0x4260ee), the video window (XenoVideo 0x453c2e) and the framed panel (XenoCustom 0x4300a3) handle no mouse message; no procedure handles a middle-button message, and only the picture window handles the right button's release or double-click. While the busy cell 0x47fa90 is not 0 the game view handles only create, destroy, size, paint, timer and the two scroll-bar messages and the toolbar only destroy, size and paint, so every mouse message there is dropped. Of the four procedures put on controls, those of the Building Production and Personal Settings bars pass every message to DefWindowProcA, the ones they answer too (0x456b03, 0x45d30b), and those of Global Production and World Creation only what they do not answer; none passes anything to the button's own procedure (that of the percent bars is stored in 0x57e9d4 and never read), so these controls keep nothing of a button: they do not draw as one, take no key and send no command.

[mghqw6rscwp.246032] Key state and the message pump (session 89; menus_keys.json key_state and message_pump). The exe asks for the state of a key in four places and imports no other function that reads the keyboard. Alt (GetKeyState 0x12) is asked for at 0x433b66 in the colonist drop 0x433b44 (B12), at 0x4344d0 in the unit drop 0x434387 (M6) and at 0x4564ba in the Unit Orders init 0x4564a2 (U10); the first and the third only outside the tutorial (0x499c20). Scroll Lock (GetAsyncKeyState 0x91) is asked for at 0x44e623 in 0x44e60c, the push-to-talk of U11.1. Each tests bit 15 of the answer: the key is down at that moment. The Scroll Lock query also needs bit 0 (pressed since the previous query, 0x44e62f) to start the recorder, so the recorder starts only at the first poll after the key goes down. Shift is never asked for; it is read from the wParam of a mouse message (its value 4, MK_SHIFT) at 0x425b67 (a mouse move in the game view with the left button held counts as a new press only with Shift up), 0x433f0a (settlement press 0x433e99), 0x4340db (settlement double-click 0x434052) and 0x434db4 (world press 0x434bed); the rules are F37.13. Nothing reads Ctrl. The message pump 0x4411b8 (U3.2) is the program's only message loop: it holds the only calls of PeekMessageA (0x4411cd), IsDialogMessageA (0x441294), TranslateAcceleratorA (0x4412bb), TranslateMessage (0x4412c8) and DispatchMessageA (0x4412d1), and 18 calls in 12 routines run it. So while Windows runs a loop of its own (a modal dialog, a message box, the file dialog, an open menu) no key of the key table sends a command and no key or click closes a movie or still. A key press that closes a movie or still (0x45417a) is not used up: the same message goes on to the modeless box, the key table and the dispatch, so a key of the table is also sent as its command. Only WM_KEYDOWN (0x100) and the left button (0x201) close; a key pressed with Alt held (0x104) and a right click do not. Typed characters (WM_CHAR) go to the window with the focus, and no window procedure has a case for them, so they act only in a dialog's controls.

[mghqw6rscwp.247925] Keys in the battle view (session 90; menus_keys.json battle_keys; the rule is F37.1). The battle view is view 2 of the game view (0x47fa9c). 63 instructions hold that cell; 57 compare it and five write it: 0x452f25 stores 2 (replay start 0x452e86), 0x452f75 puts back the view that the start saved in 0x57e83c (replay end 0x452f5a), 0x4419c7 (ResetVariables 0x44195c) and 0x44d07c (tutorial start 0x44d018) store 0, and 0x435b2a flips it between 0 and 1 (zoom 0x435b18). So the battle view shows only while a battle of the Combat Report is replayed. The replay start is called in five places: twice in the Combat Report 0x4357dc and once each in Replay Battle 0x452ff6, Previous Battle 0x453072 and Next Battle 0x45309f; those three and Exit Battle Report 0x452f5a are held only by the battle toolbar's button table (0x481550, 0x481610, 0x481640, 0x4816a0), so no key reaches them. After the start the Combat Report calls the message pump 0x4411b8 again and again (loops at 0x4358bc and 0x435906) until the view is not 2 or the program is closing (0x4dd918), so the key table works during a replay. The menu then has File, Reports, Diplomacy, Taxes and Help grayed by place (0x43576f) and nine Map items grayed at WM_INITMENU (0x444592; Menu state in the code, above). The 45 keys in view 2: 14 act. Left, Right, Up and Down (0x43544b, view test 0x435457) move the origin with 0x435284 by 50 pixels across or 25 down and redraw the map (0x425168); F (0x44aea1, tests 0x44aea4 and 0x44aec0) flips 0x480b10 and redraws, without the call of 0x44ac60 that the settlement view makes; Alt+1 to Alt+6 (0x435d61), Esc (0x4444d1), F10 (0x430477) and Ctrl+F1 (0x444a4a) have no test of the view. 15 do nothing. N (0x435b3f, test 0x435b5c), P (0x435bea, 0x435c07), Alt+E (0x4356eb, 0x4356ef), Space (0x4250d5, 0x4250d8), PgUp (0x4250ef, 0x4250f2), PgDn (0x425111, 0x425114) and F2 (0x4357dc, 0x4357e2) leave when the view is 2; B (0x43235c, 0x43235f), C (0x43540d, 0x435410) and Del (0x433690, 0x433693) leave unless it is 0; Num+ (0x4450f3), Num− (0x445103) and D (0x444fcc) are tested in the switch; Ctrl+M has no case; F7 (0x435b07) has no test, but its item is one of the nine grayed, like those of N, P, Space, Alt+E, B, C, Num+ and Num−, so Windows sends no command for these nine keys. The other 16 keys are items of the five menus grayed by place (Ctrl+N, Ctrl+L, Ctrl+S, Ctrl+O, Ctrl+F; F3, F4, F5; F8, F6, Ctrl+I, Ctrl+T, Ctrl+B, Ctrl+C; Alt+T; F1): their routines have no test of the view, and their commands are not sent while the menu is grayed (tried with F3 and F4, 2026-12-18; paragraph on menu state). The game view has no case for a key and takes no press on the map in view 2 (F37.13), so the Shift and Alt tests are not reached there.

[mghqw6rscwp.152552] Message pump (0x4411b8; not a rule; session 50). Waiting loops (still screens, the network waits, the world build's quit check 0x438944) call it; it handles at most one queued message per call and returns 1 only for a quit message. A quit message (0x12) sets 0x4dd91c and the quit flag 0x4dd918 and skips the movie test below, then goes through the balloon tests and the modeless box, accelerator, translate and dispatch steps like any other message before 1 is returned (0x4411da-0x4411f9). While a movie or still that a key or click may close is showing (0x47fa8c), a key press or a left-button press closes it (0x45417a, U11.4) and clears 0x47fa8c. While a balloon is open (0x47816c, set to 1 when one opens at 0x4263af and cleared when it closes, 0x4261c2 and 0x426245), any left or right button press or release, or a mouse move to a new pointer position, closes the balloon (0x42621e, F37.10). The key or press that closes a movie, still or balloon is not taken: it then goes on to the modeless box, the accelerators and the window like any other message (0x441216-0x441281). A message for the open modeless box (0x4dd908) goes to IsDialogMessage; a system color change (0x15) calls the pointer 0x47fc8c (CTL3D32's Ctl3dColorChange, or the stand-in 0x4409d5 that returns 1 when that library is not loaded) and is not dispatched; anything else goes through the accelerator table 400 for the main window, then is translated and dispatched.

[mghqw6rscwp.134699] U3.3 Picture on the pointer (record 0x4d1e20, 40 bytes; session 49).

[mghqw6rscwp.134768] A pick-up on the map (F37.13: colonists, a resource, a unit, Demolish, and the building chosen in Select Building, which rides with anchor 1 when building table byte +9 is 1, else 2, and drop routine 0x435e0a, 0x436018) puts a picture on the pointer with 0x430a66(window, pixels, x, y, w, h, anchor, drop routine); before anything else it closes any movie or still and the advisor video window (0x45417a at 0x430a77) and lets go of any picture already on the pointer without running its drop routine (0x430a1d at 0x430a7c), even when the new picture is then refused; so arming Demolish (its button or key D, 0x433b1a) while the building chosen in Select Building rides on the pointer drops that choice, and the building is no longer carried; the picture must be under 50,000 pixels. 0x430a66 draws nothing itself: Demolish draws the picture at once (0x430962 at 0x433b1f) and a world-view press redraws the map (0x425168 at 0x434eed), but after a settlement-view press (0x433e99) or a building choice (0x436018) the picture first shows at the next pointer move (0x430992) or map redraw. It is drawn on the map picture (window 0x4dd8cc; surface 1 clipped to the map area, 0x425133). Record: +0 save-under buffer (0x4e11a8), +4 saved flag, +8 picture, +0xC and +0x10 top-left, +0x14 and +0x18 size, +0x1C anchor, +0x20 window, +0x24 drop routine. On each mouse move (0x430992, from 0x425b38) what lay under the picture is put back (0x430728: opaque copy, then the rectangle, cut to the view with its scroll bars (corner 0x477edc, 0x477ee0, size 0x477ee4, 0x477ee8; 0x43076e-0x430818), is invalidated); the picture is placed at x − w/2 and, by anchor, y − h/2 (0), y − (h − 25) (1) or y − (h − 50) (2); what lies under the new place is saved (0x430824 → 0x43a6fe) and the picture is drawn with pixel 0 transparent (0x430860 → 0x43a60f mode 0). A map redraw (0x425168) and Demolish's arming (0x433abe) redraw it in place (0x430962). Drop (0x430a38, on a map press or release, 0x425a5b, 0x425e9b): the background is put back, the record is cleared (0x430a1d) and the drop routine runs with the point. Zooming (0x435b18), the window layout (0x4253ce) and every routine that loads a frame into the shared buffer 0x4e11a8 (dialog list pictures 0x43a978, Planet Type paintings, help, tutorial and advisor stills) clear it without running the drop routine. 0x430a58 tells whether a picture is on the pointer; the animation tick (U5) waits while one is.

### [mghqw6rscwp.58208] U4 World map view

[mghqw6rscwp.58226] The world view (view 0, 0x47fa9c) fills the map area left of the stats bar (U2.4). It has two drawings: isometric, the default, and top-down. Top-down World (F7, 995; 0x435b07) switches 0x47faf4 between 1 (isometric, 0x432dfc) and 0 (top-down, 0x431c82); the setting is kept in DEADLOCK.PRF. 0x425168 redraws the map part; 0x4253ce lays out and redraws the whole window. Mouse use is in F37.13; what a player can see of a territory (seen levels) is in the rules spec. Sizes in this section are in pixels.

[mghqw6rscwp.58731] U4.1 View size, scrolling and centering.

[mghqw6rscwp.58772] - View size (world view: top-down 0x431e61, isometric 0x43317b; settlement view 0x44b0d5, U5.1; session 64 corrected 0x43317b, which earlier notes called a settlement-view routine). The map area is the client area (0x4d2d74, 0x4d2d78) less 24 each way, and across also less the stats column 0x4bf678 and 12 more while the stats bar is shown (0x47faf0 = 0; View Stats Bar, Space, 405). The usable part is that area times 0x478020 ÷ 4: A across, B down. The picture is W × H: top-down world columns × 32 by rows × 32 (0x47fb6a, 0x47fb6b), isometric (columns + rows) × 32 by half that. A horizontal bar (height SM_CYHSCROLL) is added when W > A; a vertical bar (width SM_CXVSCROLL) when H plus the horizontal bar's height > B, and then a horizontal bar too if there is none yet and W plus the vertical bar's width > A. What is left is cut to whole 32-pixel cells: c = (A − vertical bar) ÷ 32, r = (B − horizontal bar) ÷ 32, and A, B become at most 32c, 32r. Shown: the smaller of W and A across, of H and B down; top-down that ÷ 32 gives the visible columns 0x4bf67c and rows 0x4bf680, isometric it is the pixel size 0x4d1e68, 0x4d1e6c. The view with its bars (0x477ee4, 0x477ee8 = shown size + bar) is centered in the map area: corner 0x477edc = (area width − 0x477ee4) ÷ 2 + 12, 0x477ee0 = (area height − 0x477ee8) ÷ 2 + 12. Scroll steps: page c cells across (0x4bf690) and r down (0x4bf694); end steps 0x4bf69c, 0x4bf698 = columns − c and rows − r top-down, 0x4d1e4c and 0x4d1e54 isometric. Isometric origin limits (0x435205 holds 0x47a70c, 0x47a710 in them): x from 0x4d1e48 = −rows to 0x4d1e4c = columns − 0x4d1e68 ÷ 32, y from 0x4d1e50 = 0 to 0x4d1e54 = (H − 0x4d1e6c) ÷ 32. All divisions round toward zero. Page Up and Page Down (406, 407) raise or lower 0x478020 within 2–4 (start 4, the whole area), then relay the window; not in the battle view.

[mghqw6rscwp.59141] - Scrolling: the top-down origin cell is 0x478018, 0x47801c (set to 0, 0 at world creation, 0x43c17b); the isometric origin is 0x47a70c, 0x47a710. Arrow keys move one cell (F37.1); the scroll bars follow (0x425841, 0x425940). The top-down origin is kept between 0 and world size less the visible cells (0x435171): the map does not wrap.

[mghqw6rscwp.182128] - Scroll bars (make 0x424b10, remove 0x424ac7; session 56). Each relayout (0x4253ce) first destroys both bars (vertical 0x4bf688, horizontal 0x4bf684) and clears their sizes, 0x478024 (vertical bar width) and 0x478028 (horizontal bar height); the view-size routines (0x431e61 and 0x43317b for the top-down and isometric world views, 0x44b0d5 for the settlement view) set those sizes from the system metrics when the picture does not fit. 0x424b10 then makes each bar whose size is not 0 as a SCROLLBAR child of the map-area window (XenoBackground, 0x4dd8cc): the vertical one (id 2) along the right edge of the map part (part 0), as high as the part less the horizontal bar; the horizontal one (id 1) along its bottom edge, as wide as the part. Range and position: top-down view, 0 to world rows less visible rows 0x4bf680 (columns less 0x4bf67c), position 0x47801c (0x478018); isometric view, 0 to 0x4d1e54 (0x4d1e4c − 0x4d1e48), position 0x47a710 (0x47a70c − 0x4d1e48); settlement view, 0 to 0x4bf698 (0x4bf69c), position 0x480a7c (0x480a78). The battle view has no scroll bars: its set-up (0x44b346) sets neither size, so after the relayout has cleared them 0x424b10 makes none.

[mghqw6rscwp.198177] - Scroll bar messages (WM_VSCROLL 0x425841, WM_HSCROLL 0x425940; session 64). Line up or left and line down or right move one step as the arrow keys (0x43544b(direction, 1); directions 0 left, 1 right, 2 up, 3 down; F37.1): one cell in the world views, 50 pixels across or 25 down in the settlement and battle views. Page up or left and page down or right call it with the page step (0x4bf694 down, 0x4bf690 across), the bar menu's top or left edge and bottom or right edge with the end step (0x4bf698 down, 0x4bf69c across). In the settlement view those steps are pixel sizes that 0x43544b still multiplies by 50 or 25, so a page click jumps to the end of the range; in the isometric view the left and right edge steps are shorter than the range by the world's row count. Thumb track and thumb position (4, 5) put the 16-bit thumb position straight into the origin: top-down column or row (0x435171), isometric x = position + 0x4d1e48 and y = position (0x435205), settlement and battle views pixels (0x435284); each holds it in its limits, then the map and the satellite map are redrawn (0x425168, 0x42521a); the steps redraw inside 0x43544b. Every message, end scroll (8) and any other code included, then sets both thumbs from the origin (0x4256e1).

[mghqw6rscwp.184017] - Edge scrolling while dragging (0x425762; session 56). On each tick of the map-area timer (0x4257c9) while the players give orders (0x4bf68c, set by the main routine at 0x443287, just before the orders step 0x4362ca, and cleared at 0x443300, after the autosave, so not during the turn-start steps or the resolve), except while the pop-up or dialog movie window 0x4a75fc is open (0x454219, which does not test the advisor box 0x4a75f8, so an advisor clip does not stop the tick; the tick also tests the view-switch flag 0x47802c, but only the switch 0x435b18 sets it, around calls that run no message loop, so no tick ever finds it set), and never in the battle view (there the tick runs the playback unless Pause Battle is on, then the turn countdown 0x43611a whether Pause Battle is on or not (T2), and returns, 0x4257e3-0x4257ff), if a picture is on the pointer (0x430a58) and the cursor is at a screen edge (x ≤ 0, x ≥ screen width − 1, y ≤ 0, y ≥ screen height − 1), the view moves one step that way as with the arrow keys (0x43544b(direction, 1), F37.1). The four edge tests are separate (0x42577a-0x4257bb), so at a screen corner the view moves one step left or right and then one step up or down, each a full move with its own redraw. The scroll bar thumbs are then set from the origin (0x4256e1, also used by the scroll bar handlers): world view, top-down 0x478018 and 0x47801c, isometric 0x47a70c − 0x4d1e48 and 0x47a710; settlement and battle views 0x480a78 and 0x480a7c.

[mghqw6rscwp.191219] - Settlement and battle view origin (0x435284(x, y), session 57; from the scroll bar handlers at 0x425928 and 0x425a30 and the arrow keys 0x43544b): each coordinate is held between 0 and the picture size less the view size (width 0x577f74 − (0x477ee4 − 0x478024), height 0x577f78 − (0x477ee8 − 0x478028)) and stored in 0x480a78 and 0x480a7c. The lower clamp comes first (0x43528a-0x4352bb) and the upper one last (0x4352d4-0x435311), so a negative limit would give a negative origin, but while the screen-size back buffer exists the limit is negative only for a view higher than 1280 pixels, where the buffer’s height is capped and the view’s is not (0x44af8e-0x44afae, 0x44b1a1-0x44b1b3): the settlement view is measured on the map area’s surface 1 (0x44b15b; every routine that selects another surface selects 1 again before it returns), which is as wide as the buffer (0x4dd8ec, 0x44b002-0x44b00c) and 1 pixel less high (0x4425da, 0x44af73-0x44afae), so the picture is at least the view (0x44b1b6-0x44b1d8), and the battle view is 600 by 400 on a picture of 600 by 400 (0x44b346). When that buffer cannot be had and the 640 by 400 one is used instead (‘Back Buf 2’, 0x44afcb-0x44aff1) a settlement view wider than 640 or higher than 400, less its scroll bar, gets a negative limit, and then a negative origin (on a 1024 by 768 screen at zoom 4 the view is 688 wide, so the across limit is -48).

[mghqw6rscwp.59435] - Centering (0x43532a, world view only): the origin is set so that a cell sits near the middle, not the same cell in both views. Top-down: the first cell of the territory at the given cell (its cell list +0x80, entry 0: the cell with the lowest row and, in that row, the lowest column, since the world build fills the list row by row (0x438b94 in the records step, which rebuilds the list 0x438b0f made in the terrain step)), not the given cell: origin = that cell less half the visible columns and rows (0x4bf67c, 0x4bf680), each half rounded toward zero (0x435368-0x435397), then held in the limits of 0x435171. Isometric: the given cell itself: origin column = column − row − 0x4d1e68 ÷ 64, origin row = (column + row) ÷ 2 − 0x4d1e6c ÷ 64, each division rounded toward zero (0x4353a2-0x4353e0), then held in the limits of 0x435205 (View size above); inside those limits the cell's point (0x4323ef, U4.3) lands 32 x (0x4d1e68 ÷ 64) pixels right of the view's left edge, at the middle or 16 pixels left of it, and 32 x (0x4d1e6c ÷ 64) + 32 pixels below its top edge, plus 16 when column + row is odd. Every caller passes the territory's first cell (list +0x80, entry 0) except a click on the satellite map (0x425ae7), which passes the cell clicked, so there the two views center on different cells. Then the territory at the given cell becomes the selected territory (0x435117) and the scroll bars are moved (0x425a48). Used by Center on Territory (C, 409: the selected territory's first cell, list +0x80), Next and Previous Territory (N, P; own territories), a click on the satellite map, the start of a game (U1.3), and a zoom the tutorial refuses (0x434f8b, F37.12).

[mghqw6rscwp.59965] - Selected territory: 0x478014; its flag +0x1c bit 0 is set and the old one's cleared (0x435117), then the map and satellite map are redrawn (0x425168, 0x42521a). The drawings highlight by that bit, not by 0x478014: the top-down inner fill (0x431d58, bit 0 or 1) and border color 255 (0x431493), the isometric diamond (0x432fdf, bit 0 or 1). 0x435117 moves the bit only when the number changes (0x435120). Game setup sets the bit on the home territory as it selects it (0x44192e-0x44193d). The start of play (0x44279a) writes 0x478014 directly (0x4427f7, 0x44284f) and then centers through 0x435117 with the same number, so no bit moves (unless, with no home territory, the centered territory is not the one written). In a loaded game bit 0 therefore stays on the territories that had it when the game was saved (the territory block keeps + 0x1c, 0x437ea3; normally the one then selected): that territory stays highlighted while the selected one, when it is another, is drawn without its highlight, and since a later change clears the bit only on the territory in 0x478014 (0x435137, 0x434ed8), the one selected at saving keeps its highlight until it is selected and left again (from the code, not seen in play). When the selected territory changes, and at every press on a cell of the world map (0x434bed), the picked mark (+0x1c bit 0x2) of every territory from 0 to the count is cleared (0x4350d6, called at 0x435128 and 0x434c7a).

[mghqw6rscwp.60127] U4.2 Top-down view (0x431c82). Square cells, 32 × 32.

[mghqw6rscwp.60182] - Background: the world picture (buffer 0x4dd87c, row length 0x4dd888; made when the world is built) copied from the origin cell (0x43a60f).

[mghqw6rscwp.60322] - For each visible cell, in order: the inner 30 × 30 made two shades lighter when its territory is selected or marked in a picker (+0x1c bits 0, 1; box fill 0x43a565 mode 0 with value 2 at 0x431d6f: each pixel's shade + 2 inside its ramp, held to 7; not a tint, session 97); border lines from cell byte +4 (0x431484: bit 1 top, 2 left, 4 bottom, 8 right edge, full 32 pixels; bits 0x10, 0x20, 0x40, 0x80 one-pixel corner dots top-left, top-right, bottom-left, bottom-right); road links from cell byte +6 on the local player's own territories (group 013, 0x43159b; W4): frame 2 times style + variant, the variant (x times y times links) & 1 with x and y the cell's screen position (0x4315c7-0x4315d9, as in the isometric plain routine, U4.3, The diamond routines); the pass steps x and y by 32 from the view's corner (0x477edc, 0x477ee0; 0x431d05-0x431d12, 0x431daf, 0x431dc5), which is also the drawing clip box's left and top edges since the corner is never below 12 (U4.1), so variant 1 is used only when links is odd and both corner coordinates are odd; the 32 by 32 piece at (links & 3) times 32 across and (links >> 2) times 32 down in the frame is copied with pixel 0 transparent; a frame with no picture draws nothing (0x4315e0).

[mghqw6rscwp.60834] - Border color, first match: palette 255 for the selected territory; 11 for a territory marked in a picker (bit 1: Spy Report, mercenary landing, ship launch site); 64 for ocean; then by Change Borders (B, 408; 0x47faf8 cycles 0 → 1 → 2 → 0, start 1): 0 draws only the selected territory's border, 1 darkens the picture under the line by two shades (a corner pixel that two edges share is darkened twice, and a third time when its corner dot is set too, 0x4314df-0x43158f), 2 draws it black (palette 0).

[mghqw6rscwp.61214] - Then for each territory in use (cell count +0x7e not 0, not an unused slot +0x1d bit 0), the overlays of U4.4: building icons, name, units or stockpiles, settlement marker (0x43161d, F23.6).

[mghqw6rscwp.61406] U4.3 Isometric view (0x432dfc). Cell (x, y) is a diamond 64 wide and 32 high: screen x = (x − y) × 32 − origin column × 32 + the view's left (0x477edc), screen y = (x + y) × 16 − origin row × 32 + the view's top (0x477ee0) + 32, a point near the diamond's bottom corner (0x4323ef; origin 0x47a70c, 0x47a710); taken relative to the view and turned back by the click conversion 0x43238b below, it gives cell (x + 1, y + 1), not (x, y), since h + b + 1280 = 32 times x + 1312 and b + 1280 - h = 32 times y + 1312: it is the corner shared with the diamond of cell (x + 1, y + 1) (0x4323f9-0x43242b). It is not the point the diamond routines are given, which is the diamond's left corner: the pass 0x432dfc starts from the column clip box’s bottom (0x432f43) and draws the cell’s diamond with its left corner at (x - 32, y - 17) when the shown height 0x4d1e6c is a multiple of 32, so the point lies one pixel right of and below the bottom corner (left corner + (31, 16)), but at (x - 32, y - 1) when the shown height is 16 more than a multiple of 32 (a whole picture of (columns + rows) x 16 rows with columns + rows odd), so the point then lies at the diamond's middle and the overlays sit 16 pixels higher on their diamonds; a click is turned back into a cell by 0x43238b: for the point (px, py) inside the view (from the part test 0x424ff8), with a = origin column times 32 + px, b = origin row times 32 + py and h = a ÷ 2, cell x = (h + b + 1280) ÷ 32 − 40 and cell y = (b + 1280 − h) ÷ 32 − 40, every division rounding toward zero (0x43238f-0x4323e2).

[mghqw6rscwp.61611] - Each diamond is made from the same 32 × 32 cell of the world picture, raised by the height buffer 0x4dd880, by one of four routines: plain 0x432064, with roads 0x432438, highlighted 0x432622, highlighted with roads 0x4327ad. Highlighted = selected or marked in a picker (+0x1c bits 0, 1); roads = cell byte +6 not 0 (group 013).

[mghqw6rscwp.204546] - Pass order (0x432dfc; session 64). On surface 1 the view rectangle (stats-bar record 0x477ed4 x, y; size 0x4d1e68 × 0x4d1e6c) is filled with palette 0 (0x43a565 mode 1). The column clip box is left = the larger of 0 and the view x (0x4d1e58), top likewise (0x4d1e5c), right = the smaller of the client width and view x + width − 1 (0x4d1e60), bottom likewise (0x4d1e64); a pixel column of a diamond is drawn only when its x is below right (0x43209e in the plain routine, 0x454da4 for the other three), so the view's last pixel column, view x + width − 1, is never covered by a diamond and keeps the palette 0 fill; the pass writes it itself (0x432e2c-0x432eaf) and then calls 0x439eda(view x, view y, width, height) (0x432eb4-0x432ec6), which sets only the separate drawing clip box 0x4dce9c-0x4dcea8 of the line, box and picture routines: left = the larger of 0 and view x, top likewise, right = the smaller of the surface width and view x + width, bottom likewise, without the - 1 (0x439ee0-0x439f5b); 0x448f48(bottom) resets the column top table. Cells go by screen rows from the bottom up, each row a run of diamonds left to right. Start: s = origin y (0x47a710) + view height ÷ 32, h = origin x (0x47a70c) ÷ 2 rounded down; column s + h, row s − h − 1, x = column clip box left, less 32 when origin x is odd; y = column clip box bottom. Along a run each next diamond is 64 to the right, column + 1, row − 1; the run stops at column clip box right, at column = world columns or at row < 0; cells with row ≥ world rows or column < 0 are skipped. Between runs y goes up 16 and the start moves half a diamond: column − 1 and x − 32 on one run, row − 1 and x + 32 on the next, beginning with the first when origin x is even; runs go on while y ≥ column clip box top − 16. Every fourth run calls 0x44e7fa(0). For each cell: highlighted with roads 0x4327ad, highlighted 0x432622 (shade argument 2), roads 0x432438, else 0x432064, each given x, y and the color and height bytes of the cell's bottom pixel row (picture offset row × 32 × row length + 31 × row length + column × 32); then the borders (below) when the setting is not 0 and the cell's edge byte +4 is not 0. Last, 0x44fa8b(0), then per territory 1..TERR_COUNT in use (+0x7e not 0, +0x1d bit 0 clear): name 0x431c08; stockpiles 0x431a70 (stockpiles mode, seen at level 2 or more) or units 0x43122f (units mode); settlement marker 0x432b3a; building icons 0x4318af; then 0x44fa8b(0x4dd8fc). The top-down view puts the building icons first (U4.2).

[mghqw6rscwp.124263] - The diamond routines (0x432064 plain, 0x432622 highlighted; closed in session 43, U13) walk the 32 × 32 picture cell from its bottom row up. Each row of 32 pixels becomes a line 32 screen columns wide that goes right and one pixel down every two columns; each next row starts one column further right and, every second row, one pixel higher, so the cell fills a 64 × 32 diamond. Each pixel is a one-pixel column rising by its height byte (0x4dd880, 0 to 31 after the packing of the world picture, U4.6 Packing, so the plain routine’s signed read at 0x4320aa never meets a byte of 128 or more), drawn only above what that screen column already holds (top table 0x575468; the highlighted routine and both road routines call the column draw 0x454d8d, which fills two extra rows below a column whose rows left after cutting are an odd number of 3 or more, as for the settlement ground (U9.2); the plain one draws the column inline (0x4320aa-0x432131, repeated along the row at 0x43216e-0x4321f5 and 0x432214-0x43229b) with the same cuts but exactly the rows left, never the two extra rows (its loop 0x43212a-0x432131 runs count + 1 times), so a plain and a highlighted diamond of the same cell can differ by those two pixels in a column). Highlighted (0x432622, called with 2): each pixel keeps its color ramp and is drawn two shades lighter, at most shade 7, the ramp's lightest. The two road routines (0x432438 plain, 0x4327ad highlighted) walk the cell the same way with a road piece of group 013 beside it: frame 2 × style + variant (style 0 road, 1 Hoverway, 2 Transporters), the piece at (links & 3) × 32 across and (links >> 2) × 32 down in the 128 × 128 frame, read bottom row up like the picture. The variant is (x × y × links) & 1 in the plain routine (0x432459-0x432465) and (x + y + links) & 1 in the highlighted one (0x4327ce-0x4327d6), x and y being the diamond's screen position; since the pass 0x432dfc moves x by 32 or 64 and y by 16, x and y keep the parity of the column clip box's left and bottom edges, so the variant depends on the links and the view's position, and a road cell can switch variant when its territory is selected or marked. Where the piece's byte is not 0 it replaces the picture's color and the column still rises by the picture's height byte (0x4324aa-0x4325ed, 0x432806-0x432990). In the highlighted routine road pixels are drawn unlightened, except the first pixel of each even row (the diamond's left edge), which is lightened like the picture's pixels (0x43281b-0x432853).

[mghqw6rscwp.61941] - Borders (0x4329c5) only when Change Borders is 1 or 2, drawn along the heights: at 2 as palette-0 lines (0x43a425), at 1 by darkening the pixels under each line by four shades (0x43a458; the 255 passed as its color is not used; corrected in session 49); at 0 none is drawn, not even the selected territory's.

[mghqw6rscwp.206389] - Border geometry (0x4329c5(x, y, territory, edge byte, picture offset); session 64). Only edge bits 4 (bottom) and 8 (right) are drawn: the top and left edges and the corner bits 0x10–0x80 never show in this view, and the territory argument is not used, so the selected territory has no border color of its own. h(r, c) is the height byte (0x4dd880) of the cell's pixel row r, column c. Bit 4: for j = 0–30 a segment from (x + j, y + ⌊j ÷ 2⌋ − h(31, j)) to (x + j + 1, y + ⌊j ÷ 2⌋ − h(31, j + 1)). Bit 8: for j = 0–30 a segment from (x + 32 + j, y + 16 − ⌊j ÷ 2⌋ − h(31 − j, 31)) to (x + 33 + j, y + 16 − ⌊j ÷ 2⌋ − h(30 − j, 31)). Setting 2 draws each segment in palette 0 (0x43a425); setting 1 darkens under it (0x43a458, color argument 255).

[mghqw6rscwp.62103] - Then the same overlays as the top-down view (U4.4), placed at the isometric cell point; the settlement marker is 0x432b3a (F23.6). Its pictures (session 66): group 104 + the owner's race, frame 0, 4, 8 or 12 by colonists (300 or fewer, more than 300, more than 1,000, more than 2,000; 0x432c01-0x432c25) when the territory has a finished Housing and is seen at level 2 or more, frame 16 for a finished City Center at any seen level (0x432c30-0x432c7c, 0x431713-0x431762; only when a finished Housing is found too), frame 20 the flag, at level 2 or more; the top-down twin 0x43161d takes the colonist frames from group 111 + race instead (rules spec Assets, groups 104–117). At level 2 or more, when the population used is not 0 (F23.6), a colonist figure (frame 0 of group 86 + the owner's race, table 0x479878), the population in hundreds as '%d' right-aligned in palette color 255 (0x44fbc1) and, with territory flag 0x20 (set while a plague of F15.2 kills there, 0x447fd3, and cleared at its cure, 0x447fa2; not the crop-plague flag 0x40 of the stockpile overlay), the plague sign (frame 4 of group 19, table 0x479554) over the figure follow. Places, each picture at the given point plus its frame's hot spot, from the marker cell's point x, y: top-down (0x43144f) size frame at (x, y + 32), City Center sign (x + 16, y + 40), flag (x - 14, y + 40), figure and plague sign (x + 42, y + 24), number in a 28-pixel field from (x + 32, y + 2); isometric (0x4323ef) size frame and City Center sign at (x, y), flag (x - 28, y - 4), figure and plague sign (x + 32, y + 6), number in a 56-pixel field from (x, y - 6). Nothing of the marker is drawn when that point lies outside the view (left <= x < left + width, top <= y < top + height, record 0x477ed4 + 8 to + 0x14; 0x431664-0x431694, 0x432b81-0x432bb1), even where its pictures would be partly visible.

[mghqw6rscwp.62235] U4.4 Territory overlays (both views). Each is placed from a cell of the territory's cell list (+0x80): entry +0x75 for the name, units and stockpiles, entry +0x74 for building icons and the settlement marker. Toggle Units/Stockpiles on Map (toolbar button, id 99; 0x435a39) switches 0x47fa98, start 0 (units); at the start of each turn's orders step it is set back to units and its button is shown released (0x44c899 at 0x4362e3, in 0x4362ca).

[mghqw6rscwp.62546] - Name (0x431c08, units mode only): the territory name in palette 255, in a 128 × 32 box one cell below the name cell.

[mghqw6rscwp.62664] - Building icons (0x4318af, units mode, territory seen at level 2 or more): sprite table 0x479554, frame 0 for a Shipyard or Hydroport (family 7), 1 for an Airport or Military Airbase (8), 2 for a Fuel Depot (12), each only when a finished one stands there (0x428d9a), 3 for an owned territory with energy below 100% (+0x35); placed in a 2 × 2 block of 16-pixel steps from an anchor: the cell point of the cell left of the settlement cell (cell list entry +0x74, not the name cell +0x75) (0x43144f top-down, 0x4323ef isometric) + (0, 16) top-down or − (4, 16) isometric, each icon at the anchor + its block step + its hot spot; nothing is drawn unless the anchor lies inside the view (left ≤ x < left + width, top ≤ y < top + height: 0x477edc, 0x477ee0, 0x477ee4, 0x477ee8; 0x431932-0x431962), so the icons of a territory whose anchor is just outside the view are not drawn even where they would be partly visible.

[mghqw6rscwp.62977] - Units (0x43122f, units mode): one icon per unit shown in the territory, invaders and the owner's units counted apart (0x430f04) and drawn per category of the stacking limits (F12.2; ocean 0x431074, land 0x431159), each category one cell further right (at most 3), stacked units offset 4 pixels. Shown: the local player's units by their territory +0x3c; other colonies' units by +0x38, only where the local player sees the territory at level 2 or more, and those with the covert mark (+0x2 bit 0x1; rules spec .520891) only with debug flag 0x4d1d14. Icon: table 0x479470 by race and unit type (0x430b24); a rank badge from table 0x47953c (frame rank − 1) for rank 1 or 2 (F33.15); the selected unit (0x4d1e70) gets a frame (0x430c82, 0x430cc3, 0x430fb5).

[mghqw6rscwp.201727] - Unit icon details (session 64). Counting (0x430f04, over the unit array in order): a unit in use (type +0x6 not 0) counts when it is the local player's and its +0x3c is the territory, or another colony's whose +0x38 is the territory, without the covert mark (+0x2 bit 0x1, set at step 7 for a unit on a covert mission and at the purchase of a Skirineen mercenary; rules spec .520891) unless debug flag 0x4d1d14 is set, in a territory the local player sees at level 2 or more. A unit of the territory's owner (+0x20) is a defender, any other an invader (the local player's own units too, in a territory it does not own). Category by unit class (+0x7, unit table byte +0xb: 1 infantry and Militia, 2 artillery, 3 aircraft, 4 Sea Transport, 5 warships, 6 Command Corps, 7 Scout, 8 Colonizer, 9 warheads, 10 defenses): in an ocean territory (+0x21 = 0; 0x430b7a) classes 4 and 5 → 0, 3 → 2, 9 → 3, the rest → 1; on land (0x430dea) 2 and 8 → 1, 3 → 2, 9 → 3, the rest → 0; category 4 never comes up. The ocean (0x431074) and land (0x431159) routines do the same: per category 0–4, first the invaders, then the defenders, each in unit order (0x430e4c finds the i-th one again with the same tests; when it finds none, the debug line 'Wrong count of invaders in DrawWorldSeaUnits' or the defenders, or DrawWorldLandUnits, form is logged, 0x430287). Place (0x430cff): column = name cell x + the category (at most 3), row = name cell y for invaders, y + 1 for defenders. Cell point: top-down 0x43144f + (16, 32), the cell's bottom middle; isometric 0x4323ef, x = (column − row) × 32 − 32 × origin x + 0x477edc, y = (column + row) × 16 − 32 × origin y + 0x477ee0 + 32. With n units in that category and side, the i-th is drawn at the point + (2n − 2 − 4k, 2n − 2 − 4k), k = n − 1 − i: a diagonal stack 4 pixels a step, centered on the point, the last unit in front at the bottom right. Icon (0x430bd4): a frame record (words x offset, y offset, width, height; dword pixels) from sprite table 0x479470 entry (unit table word +0x8 + race; race 0 for warheads) + 16 × unit table byte +0xa (0x430b24), copied at the point plus its offsets (0x43a60f). Rank badge: rank 1 or 2 (0x4239d9 on unit +0x28: below 100 → 0, up to 400 → 1, above → 2) draws frame rank − 1 of table 0x47953c with its left edge at the icon's right edge + its x offset − its width (0x430c3e-0x430c4d) and its top at the icon's top + its y offset − its height. The selected unit (0x4d1e70) then gets frame 0 of table 0x479548 at the cell point plus that frame's offsets (0x430c82) and its move points left (+0xa) as '%d' right-aligned in a 32-pixel field from point x − 16 to point x + 16, at point y − 10 (0x430cc3 → 0x44fbc1, last argument 13). After the territory's units, when the selected unit's +0x3c is that territory, 0x430fb5 draws it once more, with frame and number, on top; it passes k = i (its place in unit order) where the first pass used n − 1 − i, so in a stack of two or more it is drawn again at the mirrored place unless it is the middle one.

[mghqw6rscwp.63683] - Stockpiles (0x431a70, stockpiles mode, territory seen at level 2 or more): up to ten slots, each shown only when that stock is not 0: an icon from table 0x48276c and the amount as text in palette 255. Slots from table 0x477f7c (16 bytes: resource, icon frame), cell offsets 0x47a6a4 (x) and 0x47a6cc (y):

[mghqw6rscwp.190283] - What a point on a territory's 4 × 3 info block hits (0x43417e(x, y, any), session 57; from the world press 0x434bed and double-click 0x434fc5 with any = 0, the right-click 0x425b7d with 1): the cell's offset from the territory's name cell (cell list +0x80[+0x75]) gives slot = column + 4 × row, 0–11; outside the block → −1. In stockpiles mode slots 0–8 and 11 (as slot 9) are the stockpile slots: hit (slot | 0xF000) when that stock is not 0 (0x434158). Otherwise slots 0–3 are other players' units and 4–7 the owner's units of category slot and slot − 4 (0x430e4c): the hit is the n-th such unit's number (word +0), n = 0x47a720, set back to 0 (and the slot kept in 0x47a724) whenever the slot differs from the last call's or the cell's territory differs from the current territory (0x478014, which this routine does not set; 0x4341ed-0x434208), so a right-click (0x425b7d, which does not change the current territory) on the block of a territory that is not current resets it on every call; units of category 4 (no unit has it, U4.4) would be drawn in column 3 and never hit. Slot 10 is the settlement: the territory number when its population (+0x30) is not 0, in both modes (0x43435e-0x43437b). Slot 9, the settlement marker cell (+0x74, one column right of and two rows below the name cell, 0x43c02e), always gives −1 (jump table 0x434220, case 9 to 0x43437d), and in units mode slots 8 and 11 give −1 too (0x43432a-0x434336). With any = 0 only the local player's units and territories count.

<!-- table mghqw6rscwp.63989 rows mghqw6rscwp.63990 mghqw6rscwp.64030 mghqw6rscwp.64076 mghqw6rscwp.64136 -->
| Row | Slots left to right (icon frame) |
| --- | --- |
| 1 | Food (2), Wood (0), Energy (1), Iron (9) |
| 2 | Endurium (4), Anti-matter (8), Steel (7), Triidium (3) |
| 3 | Electronics (5), —, —, Art (6) |

[mghqw6rscwp.64173] - Crop plague (+0x1c bit 0x40, F15.3): frame 4 of table 0x479554 over the Food slot, drawn as part of slot 1 (Wood, resource 3) at that slot's icon point less (32, 16) plus its hot spot (0x431b89-0x431bc5); a slot with no stock draws nothing (0x431b4a), so a plagued territory with no Wood shows no plague icon. Credits are not shown. A drag from a slot is a shipment (F37.13).

[mghqw6rscwp.64323] - Settlement marker: F23.6 (size by population, City Center, flag, population text, plague).

[mghqw6rscwp.111313] U4.5 Overview map (0x44b794(x, y, scale, mode, backdrop); not a rule). It draws every territory as its cells (terr +0x80 list of +0x7e cell records: byte 0 column, byte 1 row, byte 4 edge mask) at scale pixels per cell, after copying the backdrop picture when that argument is set: 0x43ef69(target, scale, target row length) samples the world picture's color map (U4.6) at every 32 ÷ scale-th pixel, carrying the remainder, into W × scale by H × scale pixels; when there is no current drawing surface (its pixel pointer 0x4d2d6c = 0) nothing at all is drawn: no backdrop, territory or frame (0x44b7a0-0x44b7a7); a missing world picture (0x4dd87c, tested in 0x43ef69) leaves out only the backdrop.

[mghqw6rscwp.111607] - Mode 0, the Satellite Map panel (0x44bb65; its mode word 0x480c64 is 0 in the data and never written; nothing is drawn while View Stats Bar 0x47faf0 is set): each draw copies the "Mini Ter" picture into the panel itself (0x43a60f, row length the panel width, 0x44bb9a-0x44bbb2) and passes 0x44b794 the backdrop argument only when "Mini Ter" is 0 (0x44bbb7-0x44bbc4), so the backdrop is sampled from the world picture on every draw only when that buffer could not be allocated; then a territory the local player has seen below level 2 is darkened per cell by two shades (0x44b58f → 0x43a565 mode 0, value −2); borders are drawn in palette index 255 for the current territory (0x478014), otherwise in the border setting's color. On the world map (0x47fa9c = 0), the visible part is framed: in the top-down view only when the world is wider or taller than the view (0x44b86a-0x44b886), with a rectangle in color 12 (0x43a1b8 mode 0); in the isometric view (0x47faf4 set) always, with four lines in color 0xDA forming the diamond (0x44b8c6-0x44b9bd) (corners from 0x43238b, scaled by 0x44b765, lines 0x43a425).

[mghqw6rscwp.112234] - Mode 1: only that view frame; no caller uses it.

[mghqw6rscwp.112284] - Mode 2, the territory picker of Combat Report (0x4af4d8 = 1): a territory marked picked (+0x1c bit 0x2) is lightened by three shades (mode 0, value 3) and bordered in 255; one that cannot be picked (bit 0x4) is darkened by three shades (value −3) and bordered in 0 (here the territories without a battle to watch: 0x457d00 sets bit 0x4 on every territory and clears it where there is one, 0x457dde); others get the setting's border.

[mghqw6rscwp.112537] - Mode 3, the other territory pickers: drawn exactly as mode 2, by the same code (0x44b9c7; the mode switch is 0x44b7e5-0x44b7fe). The word +0x24 is not read.

[mghqw6rscwp.112822] - Mode 4 (only the unused debug highlight 0x420755; 0x44ba3e-0x44baca): a territory whose word +0x24 is non-zero is filled with its low byte as the palette index (0x43a565 mode 1) and, when it has cells and a label cell (+0x74 ≠ −1), the word is printed one cell above the label cell as a number (format 0x480c75, 0x44faf7) in color 255; every territory gets border 0. Only the debug displays write +0x24 (0x4207f8–0x420ac4; Debug Region, 0x4207e2, stores the region number + 1).

[mghqw6rscwp.112897] - Markers (modes 0, 2, 3; 0x44b63f, at the label cell: its left edge at the cell's middle, cell x + scale / 2 rounded toward 0, and its rows ending above y = cell y + scale − 2, the frame's hot spot not used; each marker is read from SPRITELG.DAT when drawn (0x44b5d8); one reaching above row 0 is cut to the rows that fit, taken from its top, so its lower part is lost (0x44b5ee-0x44b5f9)): mode 0, each owned territory the local player has seen at level 1 or more (every owned one on turn 0) gets its owner race's 13 × 11 marker from frame list 0x481a5c (7 records of 16 bytes, one per race, from SPRITELG.DAT); mode 3, on the same condition (0x44bb04-0x44bb1f), the owner race's icon (sprite table 0x479950 + 12 × race, record +0x140); mode 2, only territories with a battle the local player took part in (as defender, attacker or a third colony with a unit in it: battle record +0x6, +0x8, mask +0xa), with the race icon of each player 0–6 fighting there (0x42f6c7) side by side.

[mghqw6rscwp.113424] - Borders (0x44b434(terr, x, y, scale, color)): per cell, edge-mask bits 1, 2, 4, 8 draw the top, left, bottom and right edges (0x43a48b horizontal, 0x43a4f8 vertical) and bits 0x10, 0x20, 0x40, 0x80 one-pixel corners (top-left, top-right, bottom-left, bottom-right). Color −1 means the Borders setting (0x47faf8): 0 draws none, 2 draws color 0, 1 colors by terrain (table 0x480c50: ocean 0x40, plains 0x18, forest 0x38, swamp 0x48, mountains 0x20).

[mghqw6rscwp.113877] - Territory-picker map (0x45ed10, after init and each change): on the map window's own surface (window long +0xC → 0x439f66, with no test that the window long is set, unlike the painting panels 0x427324, 0x43b40e and 0x45aa34, which draw nothing when it is 0) it draws the map at scale 0x57f810 in mode 2 or 3 (the scale is set when the map window is made, 0x45ed91: the smaller of the dialog's client width less 10 and control 43's top in dialog coordinates less 8, divided by the larger of the world's column and row counts, 0x47fb6a and 0x47fb6b, rounded toward zero; the window, class XenoWinG with control id 0x1c7, the id of the advisor still windows too, is the scale times the columns by the scale times the rows, 0x57f818 by 0x57f81c, at x = (client width less map width) divided by 2 and y = (control 43's top less map height) divided by 2, each rounded toward zero, so it is centered in the band above control 43), a sunken bevel round the whole surface (0x43a1b8 mode 2, flag 1, size 0x57f818 × 0x57f81c), invalidates the window and returns to surface 1. Pickers include the Black Market mercenary landing (proc 0x427297: init 0x427181, background 0x43b1e0, colors 0x43b177, commands 0x427211, map message 0x1A0A 0x4271fc).

### [mghqw6rscwp.64415] U5 Settlement view

[mghqw6rscwp.64434] The settlement view (view 1, 0x47fa9c) shows one territory's 6 × 6 grid (G1) in the map area. Zoom In to Settlement (Num+, 650; toolbar id 11) and Zoom Out (Num−, 651; toolbar id 22) both run 0x434f00, which in the tutorial refuses except at steps 11, 23, 30 and 43 with the home territory current (a refusal shows the current message again and centers the world view on the home territory, 0x434f50-0x434f8b; F37.12), then has Oolan refuse when the local colony has seen the current territory below level 3 (F37.1), and only then runs 0x435b18, which drops anything on the pointer (0x430a1d), switches the view between 0 and 1 and relays the window (0x4253ce). The territory shown is 0x577f7c. Rules for what is drawn are in P5, P11 (colonists), W4 (roads), Formulas 19 (placing a building), Formulas 36 (demolish) and B12 (moving colonists). Sizes are in pixels.

[mghqw6rscwp.64955] U5.1 Layout. Squares are diamonds 100 wide and 50 high: square (i, j) is at x = (i − j) × 50 + X0 − 50, y = (i + j) × 25 + Y0 (0x449ad8; X0, Y0 = 0x577f6c, 0x577f70), the top-left corner of the box round the square’s diamond: the diamond’s left corner is (x, y + 25), its top corner (x + 50, y) and its center (x + 50, y + 25), as the outline 0x449e73 draws it (0x449e82-0x449ec9); 0x449b51 below turns the center and the top corner back into (i, j), but the point (x, y) itself, the center of square (i - 1, j), into (i - 1, j), less the scroll offset 0x480a78, 0x480a7c, plus the map part's corner (0x449b13). A point inside the map part (not the screen point: 0x449ba1 does not take off the part's corner that 0x449b13 adds; its callers that start from a window point, 0x425b7d, 0x4339cd, 0x433b44, 0x435e0a, take it off first with 0x424ff8) is turned back into a grid cell by 0x449ba1: it adds the scroll offset, subtracts X0 and Y0, and 0x449b51 then gives i = (x/2 + y + 1000) / 50 − 20 and j = (y − x/2 + 1000) / 50 − 20 (integer division, x/2 rounded toward zero; session 52). The ground builder (0x449bd3, U9.2) uses 0x449b51 to find its first square. The background is the settlement picture (buffer 0x480a70, row length 0x577f74) copied at the scroll offset; with no picture or no territory nothing more is drawn. The picture is built when the view opens (0x44b0d5 → 0x44aed7): ground from the world picture around the territory's settlement cell at the Settlement Detail level (F37.10), then a diamond outline in palette 11 round every land square (0x449e73; none on water squares, type 0xfff); U9.2 has the details, shared with the battle view. Arrow keys scroll 50 pixels across or 25 down (F37.1); Page Up and Page Down change the zoom 0x478020 as in U4.1 and relay the window, which runs the size step below again.

[mghqw6rscwp.199579] Opening and size (0x44b0d5(stats bar flag 0x47faf0, cell x, y); session 64). It runs on every relayout in the settlement view (0x4253ce → 0x424e1b, with the selected territory's settlement cell, cell list +0x80[+0x74]), when a territory is shown in the view (0x4250c3, which then selects it, 0x435117) and from 0x45d66d (then the map is redrawn). The shown territory 0x577f7c becomes the territory of world cell (x, y), or 0 when the cell has none; outside the tutorial, and only when the cell has a territory, the toolbar button state is set (0x44b09d at 0x44b12e, U2.2). The wait cursor shows while it works, and the settlement sprite set is loaded (0x43be42(2)). Map area and zoom as in U4.1: A = area width × 0x478020 ÷ 4, B = area height × 0x478020 ÷ 4. The picture (0x44b01c) is the larger of 600 and A, held to at most the back buffer width 0x577f80, across (0x577f74), and the larger of 350 and B, held to at most the buffer height 0x577f84, down (0x577f78; 0x44b1b6-0x44b1d8); X0 = picture width ÷ 2 and Y0 = picture height ÷ 2 − 150 (0x577f6c, 0x577f70); row starts 0x576868[i] = i × width; the world cell is kept in 0x480a68, 0x480a6c. Scroll bars are added as in U4.1 but measured against 600 × 350, not the picture: horizontal when 600 > A; vertical when 350 plus the horizontal bar > B, then horizontal too if there is none and 600 plus the vertical bar > A. The view is A × B with the bars inside (0x477ee4, 0x477ee8), centered in the area (corner as in U4.1, + 12). The origin is centered each time: 0x480a78 = the larger of 0 and (picture width − A) ÷ 2, 0x480a7c the same down; both are 0 when the area is at least 600 by 350, but when A is below 600 (or B below 350) and the buffer is larger, the picture is wider (or higher) than the view and the origin starts at half the difference, rounded down. Then the picture is built (0x44aed7), the page steps become A and B (0x4bf690, 0x4bf694) and the end steps picture width − A and height − B (0x4bf69c, 0x4bf698); the arrow cursor returns, the colonist icons are placed (0x44ac60, U5.4), surfaces 0 and 1 are made current in turn (0x439f66), and when the shown territory changed (none before, or another number) its ambience starts (0x44f431). So when the zoom makes the area smaller than 600 × 350, the picture is still made 600 by 350 (within the back buffer), the view opens on its middle and the bars scroll over the rest (origin limit 0x435284: picture size − (view size − bar)).

[mghqw6rscwp.65542] U5.2 Drawing order (0x44a66f). Squares are drawn back to front by diagonal, square index = row × 6 + column, table 0x480b54: 0, 6, 1, 12, 7, 2, 18, 13, 8, 3, 24, 19, 14, 9, 4, 30, 25, 20, 15, 10, 5, 31, 26, 21, 16, 11, 32, 27, 22, 17, 33, 28, 23, 34, 29, 35 (diagonals row + column = 0 to 10 in turn, the higher row first within a diagonal) (table 0x480a80 holds each square's place in that order). Two passes in that order:

[mghqw6rscwp.65791] - Ground: the road piece of each square (0x449e13, group 012, frame (links & 7) times 2 + (links >> 3) from table 0x480b14, at the given point + its hot spot + (50, 50), pixel 0 transparent; a frame with no picture, as after a low-memory load of a group's first frame only (U10.1, Loading sprites), falls back to frame 0, and nothing is drawn when frame 0 has none either (0x449e21-0x449e41); links from square +0x10 at seen level 4 (which the player's own territories always have, 0x44a789-0x44a7c1), else from the seen copy +0x1c, and during a battle replay from the battle record's word +0x10 + 2 times square (0x44a755-0x44a782); W4), then the ground decal of a rough or rocky square (0x44a1d3, group 101; U10.4). A square whose type word has any of its top four bits set gets no decal and no tree; type and road links come from square +0x2 and +0x10 at seen level 4, else from the seen copies +0x1e and +0x1c.

[mghqw6rscwp.65996] - Square by square: the moving sprites of list 0x4bce88 up to a depth (0x4219d9; three cuts per square, see the next item), so units walk in front of and behind buildings correctly; the trees of a wooded square (0x44a1d3, group 102); the bonus icon of a bonus square (square byte +4 not 0; 0x44a33f: group 008 frame 0x480be4[bonus], 50 right and 40 down of the square point; not during a battle replay, 0x478f44). Table 0x480be4 holds 11 entries, 0, 2, 1, 0, 9, 7, 4, 3, 5, 8, 6, one for each resource code 0 to 10 (codes 1 to 10 give the same frames as the stockpile icons, U4.4), so every bonus shows its own resource’s icon: food (1) frame 2, energy (2) frame 1, wood (3) frame 0, iron (4) frame 9 and endurium (6) frame 4 (the bonus byte is 0x47f2d8[square kind] = 1, 2, 6, 3, 4, 0x43c627). The Shift-click information box names the bonus from table 0x4a117c: 1 and 3 both "Fertile", 2 "Energy-rich", 4 "Mineral-rich", 6 "Endurium-rich"; then the building (during a battle replay 0x44a494 from the battle copy, below seen level 4 0x44a5fe from the seen copy, at seen level 4 0x44a0a7 with the frame of 0x449f6e; two-square buildings by bldg_t +0x9).

[mghqw6rscwp.207135] - Both passes in full (0x44a66f; session 64). Nothing is drawn without the settlement picture (0x480a70). Drawing clip box: the view less its bars (corner 0x477edc, 0x477ee0; size 0x477ee4 − 0x478024 by 0x477ee8 − 0x478028); the picture is copied there from the origin (0x480a78, 0x480a7c); with no shown territory nothing more. During a battle replay (0x478f44) whose battle record (0x57e834) has byte +0xb = 0, only the moving sprites are drawn (all of them, depth up to 0x7fff) and nothing else. Square record = territory +0x140 + 32 × square (byte +0 column, +1 row); its point from 0x449b13. Ground pass, places 0–35 (square = 0x480b54[place]): road links (0x449e13, nothing when 0) from the battle record's word +0x10 + 2 × square during a replay, else +0x10 at seen level 4, else the seen copy +0x1c; then, when the type word (+0x2 at level 4, else the seen copy +0x1e) has its top four bits clear and its low 12 bits are not 2 or 3, the decal 0x44a1d3(x, y, type, road links, place). Square pass, places 0–35, D = 100 × place: sprites up to depth D + 50; types 2 and 3 (top bits clear) get 0x44a1d3 (trees) here; when the top bits are clear and square byte +4 is not 0, the bonus icon (0x44a33f; not in a replay; +4 is the square's own byte at every seen level); sprites up to D + 75; the building (below); sprites up to D + 99; the shortage icon (0x44a026, U5.3) over the square's building (+0x14) when it is one square wide, otherwise over the building of square + 5 (+0xa0) when this square has +0x3 bit 0x80. This icon step reads the live building records at every seen level and during a battle replay, with none of the seen-level or replay tests that pick the building picture (0x44aa8f-0x44aad5 against 0x44a961-0x44a9b9): so below seen level 4 the local player sees the icon over another colony's building that is switched on and short of energy, also where the seen copy shows another building or none, although a seen copy never shows a building switched on, and a replay shows the buildings' present shortage, not the battle's. After all 36: the caption (0x44a387) and every sprite left (depth up to 0x7fff). Building, by case: in a replay, battle type byte +0x18 not 0 → 0x44a494(square, x, y), at x − 100 when two squares wide (bldg_t +0x9 ≠ 1); below seen level 4, seen type +0x1a not 0 → 0x44a5fe(square, x or x − 100, y); at level 4, a one-square building at +0x14 → 0x44a0a7(x, y, 0x449f6e(it), type, it); a two-square building at +0x14 is not drawn at its own square; a square with no building, +0x3 bit 0x80 and a building at square + 5 draws that one at x − 100.

[mghqw6rscwp.66395] - The buildings' colonist icons (0x44ac60, U5.4) are not a step of this routine: 0x44ac60 only makes the colonist figure and road traffic sprites, and runs before 0x44a66f (the map redraw 0x425168 at 0x4251ab before 0x4251b0, 0x44af60 before 0x44af65, 0x457547 before 0x45754c, the opening 0x44b0d5 at 0x44b307 and the Show Flat Buildings key 0x44aea1 at 0x44aeb4; not on the animation tick 0x44ab03, the battle view or the replay frames); the figures are then drawn by the square pass's sprite cuts (0x44a88d, 0x44a959, 0x44aa87) and the last cut (0x44aaf7).

[mghqw6rscwp.189292] - Last, the caption (0x44a387, session 57): the territory name 16 pixels below the view's top (0x477ee0), right-aligned (0x44fbc1) in a field that starts 16 pixels in from the view's left edge (0x477edc) and is the view's width less the vertical scroll bar's width (0x478024) less 32 wide, so it ends 16 pixels left of the scroll bar and starts further left the longer it is; the population line below is right-aligned in the same field (0x44a449-0x44a461), and only the unit icon rows start 16 pixels in from the left. Not during a battle replay (0x478f44), and only at the local player's seen level 3 or more: on land the line "Population %d/%d" (d[0x4a1778]; F23.6; the colonists are +0x30 at seen level 4, else last turn's count +0x38, 0x44a423) 14 pixels lower, then three rows of unit icons (0x430bd4), left to right, icon width + 4 apart, the first and the last going through categories 0–4: the territory owner's units there (0x43130d, starting 32 pixels below the name), then units finished but still waiting in a building's queue (no category order: building by building over squares 0 to 35, and in each its first four queue entries in order, type byte +0x23 not 0 and word +0x28 = 0; a building whose first queue entry is empty is passed over, 0x431375-0x431379; 0x43134d), each with the disabled overlay d[0x484314] drawn over it (copied icon width + 4 pixels wide and 32 high from a tile with rows of 32 pixels, 0x4313c1-0x4313ed, so for an icon wider than 28 pixels the columns past 32 show the start of the tile’s next row), 40 pixels lower; then other players' units (0x4312cd), another 40 lower, or 40 lower than the owner's row when nothing is waiting. Units are those placed in the territory (+0x3c own, +0x38 others; 0x430e4c); another player's unit needs seen level 2 and, when it has the covert mark (+0x2 bit 0x1: on a covert mission at the last step 7, or just bought from the Skirineen; rules spec .520891), is listed only with 0x4d1d14.

[mghqw6rscwp.191560] - Unused (no caller; session 57): 0x435da0(territory, square) reads the top four bits of the square's type word (+0x140 + 32 × square, +0x2) and returns the record of the square they point to in the shown territory 0x577f7c: 0 → none, 0x1000 → the same square, 0x2000 → square − 1, 0x4000 → square + 6, 0x8000 → square + 5, any other value → the same square.

[mghqw6rscwp.66449] U5.3 Flat buildings (Show Flat Buildings, F, 412; 0x480b10, start 0; toggled by 0x44aea1 in the settlement and battle views). When on, each building is drawn as a flat picture (0x449f6e; in a replay, 0x44a494, not every defense, U10.4; two-square-wide buildings from frame list 0x489f4c) with a text label (0x44a0a7): "Construction Site" (0x4a1774) when the building's flag +0x2 bit 0x20 is set, nothing for an empty slot, else the building name (bldg_t +0x0). Colonist figures are still made and drawn while flat buildings are on: the switch skips only the building's animation sprite (0x44adb6-0x44adbd jumps to the figures at 0x44ae10), and the square pass's last sprite cut draws the figures over the building picture, flat or not (0x44aa87).

[mghqw6rscwp.66930] U5.4 Colonist icons (0x44ac60, 0x44ab43; P5). Per building: its workers (+0x18), then for Housing the unhappy colonists up to the free room; sprite group 086 + race (race 1, Cyth, group 087, when the territory has no owner, 0x44ab55-0x44ab61), unhappy ones in sprite state 1 (0x4218ad). Depth: a building's first figure gets D + 99 (D = 100 times the place of the square whose record holds the building, 100 more for a 2 x 2 building (building table byte +0x9 = 2, 0x44ad9e-0x44adb2): a live 2 x 2 building is held by its anchor, one place before the top-right square whose pass draws its picture, so D + 99 falls in that square's last cut, while below seen level 4 the remembered copy is held by the top-right square itself (spec .529641), so its figures get depths 100 higher and are drawn in the next place's last cut, after that place's building picture (0x44ad70-0x44ad84)) and each next one 1 less (0x44ac1c-0x44ac1f, caller 0x44ae30-0x44ae38), so a building with more than 23 figures (a ChCh-t Luxury Housing holds up to 30: 15 doubled by race table row 18) gives its 24th figure the building sprite's own depth D + 76 (0x44ae03-0x44ae0b) and puts the 25th and later in the cut before the building picture (sprites up to D + 75, U5.2), under it. A figure whose sprite cannot be made (no free sprite slot, at most 149 sprites) is left out and uses no depth step, but the unhappy count returned still includes it, so the caller (0x44ae3d) takes it off the territory's unhappy colonists left to show all the same. In the player's own territory the happy and unhappy split comes from 0x440114, elsewhere from territory +0x36.

[mghqw6rscwp.446801] Where the colonist figures stand (0x44ab43). The settlement pass gives each building the point (x, y) that 0x449b13 gives the square whose record holds it (0x44ad05; 100 less across for the remembered copy of a two-square-wide building, 0x44ad84); the building’s own sprite stands at (x + 50, y + 50) (0x44adeb-0x44adf8) and the first figure at (x + 50, y + 46) (0x44ae22-0x44ae2f), 50 further right and 25 further down when the building is two squares wide (building table byte +0x9 = 2, 0x44ab84-0x44ab95). Figure i, counted from 0 with the workers first and then the unhappy colonists, takes column c = i mod 5 and row r = i ÷ 5 and stands 6 × (c − r) pixels right of and 3 × (c + r) pixels above the first figure (0x44abcf-0x44ac06). So each row holds five figures, each 6 pixels right of and 3 pixels above the one before, and each next row starts 6 pixels left of and 3 pixels above the start of the row before. These are the sprites’ points, at which each frame’s hot spot is put.

[mghqw6rscwp.67250] U5.5 Mouse and placement (map part only; press 0x433e99, double-click 0x434052).

[mghqw6rscwp.67332] - A press acts only when the local player sees the territory at level 3 or more and the point is inside the grid (0x449ba1 gives 0–5 on both axes).

[mghqw6rscwp.67479] - Shift + press (not in the tutorial): the square information box (0x433d96: a message box titled "Mineral Survey" with picture 0x481bcc giving the square's bonus name, its square type name and the territory's terrain name, then the square's Food, Wood, Energy, Iron and Endurium yields at 100% (0x429c1e, F37.13); a water square (type 0xfff) is named as square type 6, "Wet", 0x433dc1-0x433dcf).

[mghqw6rscwp.67602] - Moving colonists (seen level 4): a press on a building with workers picks one up. The pointer shows a colonist of the player's race (table 0x479878), the building is kept in 0x4d1e78, and releasing over another building runs 0x433b44 (B12; Alt moves as many as fit). Refusal texts 0x4a156c–0x4a157c (the construction-site text 0x4a44c7 has no %s, so the building name formatted into it is unused), each shown in a message box with picture frame 11 (0x481b8c, U10.6). After every drop onto a building, moved or refused, the Production and Research parts of the stats bar and the map are redrawn (0x425287, 0x425361, 0x425168); a drop off the grid or on an empty square redraws nothing.

[mghqw6rscwp.67903] - Placing a building: Start Construction (toolbar id 12) opens Select Building 12800 (U6); the chosen building rides on the pointer (0x4d1e74) and a click sets it down (0x435e0a). For a building two squares wide the click point is moved 50 pixels left before the cell is found. The refusals and their messages are in Formulas 19.

[mghqw6rscwp.68232] - Demolish (D, 807, or the toolbar): the demolish pointer (image record 0x479530), then a click on a building (0x4339cd) and the confirm box (Formulas 36).

[mghqw6rscwp.68387] - Double-click on the player's own building: Building Production 12500 or 12600 once all its materials are in (building +0x2 bit 0x2, 0x433fc1), whether or not labor is still owed; the construction-site box 10400 while materials are still missing (0x433f8f; U6). Outside the tutorial a double-click on a square without a building, or on any square with Shift held, opens the square information box "Mineral Survey" instead, in a land territory seen at level 2 or more (0x434065-0x4340e2; F37.13), while Shift + press needs level 3.

[mghqw6rscwp.68539] - Right-click help on a square: building topic (4, 34), else square topics (1, 13) or (1, 12) (F37.7).

[mghqw6rscwp.68641] - Next and Previous Territory (N, P) also work here: the next own territory is shown and becomes the selected territory (0x435117, 0x425069), but the world map origin is not moved: Zoom Out (0x435b18) only lays the area out again, which sets the origin back from the old top-down position 0x478018, 0x47801c (0x424e97-0x424ea3), so the world view comes back where it was left.

### [mghqw6rscwp.6811] U6 Dialogs

[mghqw6rscwp.6822] The exe holds 48 dialog templates; what opens each is listed in F37.4. Each entry below gives the template as stored: size, font, then every control in template order (dialog units; 1 unit is 1/4 of the font's average character width across and 1/8 of its height down). Ampersands are left out of the texts, except in an edit box, whose text is its content, not a label (9100’s control 21 holds “AT&F&D2”). Leading spaces are left out too: the readouts 16 and 17 of 9750 and 29 and 30 of 13100 hold “ 30” and 9750’s readout 18 holds “ 12”, and the texts shown empty in 12700 (22–27), 13050 (80) and 18400 (5, 8 and 14) are a single space. A row of kind “frame” is a static control with the style SS_GRAYFRAME, except eight with SS_BLACKFRAME: control 60 of 9000, control 43 of 9875, one frame without an id in 10300, two in 12500, one in 12600 and two in 12800. "Owner-drawn" controls are painted by the game (pictures, bars, readouts); XenoVideo and XenoCustom are the game's own window classes (video or picture area, framed panel); BorShade is BWCC32.DLL’s dip line, 2 pixels high, a gray row over a white row (mghqw6rscwp.233154). Every other control is a standard Windows control drawn by Windows.

[mghqw6rscwp.221750] Esc and the close box (session 85). Every template except 9800 Select Your Race has a system menu, so its title bar has a close box. Windows sends command id 2 for the close box and, in a modal dialog, for Esc (standard dialog behavior, not code in the exe); no dialog procedure handles WM_CLOSE itself. In a dialog with a Cancel button (id 2) both therefore act as Cancel. Dialogs without a control 2: Game Options view (18000), Territory Morale (18300) and Statistics (13400) close with result 2 where OK gives 1 (0x4335be, 0x433822, 0x4585dd); Command Code Input (8800) closes with −1 (0x444a39), which its opener 0x444a4a takes as no code; a one-button message box (10402) returns 1, the same as OK, and a two-button box (10401) returns 2, its right button Cancel or No (0x45a47f, 0x45a298). Minister Stats (5000), AI Task Forces (9050), Select Your Race (9800), About Deadlock (10000) and the Sales Pitch (18400) have no case for id 2, so there Esc and the close box do nothing. Modeless boxes: the message pump 0x4411b8 passes keys to a dialog (IsDialogMessage) only for the box whose handle is in 0x4dd908, so Esc does not reach the boxes kept in 0x4d2d10 (18500 Downloading Save Game, 9850 Approaching Gallius IV); in 18500 the close box destroys the box (0x410137).

[mghqw6rscwp.223025] Command cases without a control, and buttons without a case (session 85; dialogs.json commands against the templates). Deadlock Help (10300) has a case for id 1, which acts as Detail (22) when the shown entry has sub-entries and as Overview (23) otherwise (0x43b94f); the template has no control 1, its default button is Done (2) and nothing posts the id, so the case never runs. Building Production's procedure 0x457aaa keeps its cases 11–14 (Add Unit.., Delete Unit, Circular Queue, Set Port..) for 12600, which has none of those controls. The only code that sends a command itself is the map double-click of the territory pickers that share 0x45eeeb (Select Your Landing Site, spy report, mercenary landing and ship launch site; posts id 1, 0x45ef92) and the direct call of the Multi-Player Setup procedure with id 15 at 0x43d455. Buttons no command case answers: Advice (9) of Game Style (8950), Budget Allocation (14200) and Global Production (13700) does nothing; Enable Ministers (22) of 14200 only ticks itself, and the procedure of 14200 has no WM_DRAWITEM handler either, so its owner-drawn buttons 10–15 and 38–43 are never painted, nor a WM_CTLCOLORBTN one (Global Production's has, 0x45db43), so Enable Ministers keeps the Windows default background instead of the pattern brush of 0x43b1b7 (0x45b70b-0x45b71f); the percent bars of Building Production (12500 and 12600: 38–42; they answer the mouse through 0x456b03), the owner-drawn readouts of World Creation (9750: 16–23) and Personal Settings (13100: 29, 30), the pictures and bars of Global Production (13700: 10–15, 20–34; the bars answer clicks through 0x45d855, F37.9), the disabled pictures 38–47 of Black Market Resources (13900) and the disabled bar 12 of 18500 and 9850 take no command. Several boxes destroy a button when they open, among them these two: the mercenary list (12700, init 0x427c82) destroys Show All Units (16) at 0x427cd4, and the custom message box (10200, proc 0x42abf6) destroys Continue (1) and Repeat (10) at 0x42ad0d and 0x42ad1b, relabels End Tutorial (2) as "OK" and makes it the default button (0x4412dd); its ids 1 and 2 both close the box with the id (0x42ad70).

[mghqw6rscwp.233154] How the dialogs are made (session 87; dialogs.json opening.api; rules spec F37.4). The exe makes every dialog with two functions it imports from BWCC32.dll (Borland Windows Custom Controls), not from USER32: DialogBoxParamA (import slot 0x580284, stub 0x465ab5; modal, 74 calls) and CreateDialogParamA (slot 0x580288, stub 0x465abb; modeless, 10 calls: 9850 twice, 18500 twice and six boxes on template 10400). They are the only two functions the exe imports from that DLL, and it imports no other function that makes a dialog from a template, so Windows does not start the program without the DLL. The exe also loads the DLL by name at start-up (0x440a6d) and calls its BWCCRegister (0x465bbf), which registers the BorShade control class the templates use for their dip lines. No template names a dialog class of its own. From the Windows copy of BWCC32.DLL (session 186; version 2.03; addresses as RVA, the address less the image base 0x10000), its two functions differ from USER32’s only in loading the template themselves: DialogBoxParamA (RVA 0x1abdd) and CreateDialogParamA (RVA 0x1ac31) load the template from the exe, copy it (SpecialLoadDialog, RVA 0x11b42), hand the unchanged copy with the game's own dialog procedure to USER32’s DialogBoxIndirectParamA or CreateDialogIndirectParamA and free it afterwards. SpecialLoadDialog changes a dialog only when its template names a class beginning BorDlg (MangleDialog, RVA 0x11aef), and no template names a class. So every dialog is a standard dialog that USER32 makes, runs and draws, and BWCC32.DLL draws nothing in it but the BorShade lines (next paragraph); the tiled background and the colors of the dialogs are the game's own code (the handlers named with each dialog), and the font is the template’s MS Sans Serif 8 pt, made by Windows (mghqw6rscwp.259681).

[mghqw6rscwp.422066] How a BorShade line is drawn (session 186; from the Windows copy of BWCC32.DLL, addresses as RVA). Six controls use BWCC32.DLL’s BorShade class, all with style 2, a horizontal dip: two in Set Tax Rates (11000), three in Personal Settings (13100) and one in Send Message (13600). When the line is created (RVA 0x19f2f) it keeps its left, top and width in pixels and makes itself exactly 2 pixels high (RVA 0x1a024-0x1a07c), whatever the template’s height (2 dialog units in 11000, 1 in 13100 and 13600). It does not handle WM_PAINT itself, which goes to Windows’ default and erases the background, and paints when its background is erased (RVA 0x1a121): with the stock gray brush (the stock black brush on a monochrome screen) it fills the top row from the second pixel to the next to last (width minus 2 pixels), and with the stock white brush the row below it (RVA 0x14b51, two pattern fills). It draws no text and no pen line, leaves its two end columns unpainted, lets mouse clicks through to the dialog and takes no keyboard focus. In the captures (U12) the lines of 11000 and 13600 show as a gray row (about 128, 128, 128) over a white row; in both captures of 13100 (2026-12-03 and 2026-12-18) the three lines, which lie inside the Audio/Video Options group box that Windows draws, do not show: the group box comes after them in the template and paints the dialog’s background over its whole inside, so it covers them, and with them the two volume readouts and their labels (seen on Windows 11, 2026-12-18: each line shows as in 11000 when it alone is painted again, and disappears when the group box is painted again). In 11000 no group box lies over the lines. The same happens in Multi-Player Setup (8975): its group boxes cover its radio buttons and its two Internet Play buttons, and a click brings back only the round marks of the two radio buttons clicked between; in Modem/Serial Link Configuration (9100) the group boxes come first and everything shows. BWCC32.DLL draws no dialog background in the game: the exe never calls its BWCCGetPattern (RVA 0x12959).

[mghqw6rscwp.411491] What Windows adds to the templates (session 184). All 48 templates have the style 0x90c800c0 (9800: 0x90c000c0, no system menu): a pop-up window with a caption, a modal frame and a font of its own (DS_MODALFRAME, DS_SETFONT); none has DS_3DLOOK (0x4), the exe’s header gives subsystem version 3.10, and CTL3D32.DLL is never loaded (platform 1, 0x4409e5). Microsoft documents DS_3DLOOK as obsolete, the system applying the three-dimensional look to dialog boxes by itself, and DS_SETFONT as a request: the system selects a font according to the template’s font data if possible (https://learn.microsoft.com/en-us/windows/win32/dlgbox/dialog-box-styles). So the frame, title bar and close box, the three-dimensional borders, the drawing of the standard controls and the size in pixels of a dialog unit (set by the font Windows picks for MS Sans Serif 8 pt) are not in the exe: they come from Windows (USER32), not from BWCC32.DLL, which hands every template to USER32 unchanged and draws only the BorShade lines (from the Windows copy of BWCC32.DLL, RVA 0x1abdd, 0x1ac31, 0x11b42; mghqw6rscwp.233154), and only a capture shows them (U12). The captures show base units of 7 by 13 pixels: a dialog unit is 7/4 pixel across and 13/8 pixel down, each rounded to the nearest pixel, and the text is bold (mghqw6rscwp.259681).

[mghqw6rscwp.234210] Dialogs that Windows draws (session 87; dialogs.json opening.system_dialogs; rules spec F37.4). Two kinds of dialog have no template in the exe and are drawn by Windows with its own look (no tiled background, no game font). The file dialog: routine 0x43834f(save) fills an OPENFILENAME record and calls COMDLG32's GetSaveFileNameA when save is not 0 (0x438442), GetOpenFileNameA otherwise (0x438453). The main window owns it; the file types are "Deadlock Saved Games (*.SAV)" (*.SAV) and "All Files (*.*)" (*.*), the default extension is SAV, the flags are 0xa (ask before overwriting; do not change the current folder), and it has no title of its own, no start folder and no offered name. The routine returns the chosen name, or 0 when the dialog was canceled. It is called to save at 0x43847e (routine 0x43846e) and to load at 0x41065c (0x410651) and 0x438813 (0x4387fc); the record is in the rules spec, Appendix Save file layout. Windows message boxes: USER32's MessageBoxA is called in eight places, and every other message box is the game's own (U8.1). (1) 0x41126e, no owner window, caption "Warning", text "Unable to load function <name> from Mpsound.dll", OK: a function of Mpsound.dll was not found (0x41122c). (2) 0x4113ca, no owner, "Warning", "Mpsound.dll not found", OK (0x41138a, when 0x41127d returns 0). (3) 0x422096, owned by the main window, caption "Army list validation error", text "The freeArmies array has been over written!", "Called from test #<n>", an empty line, "freeArmies[<i>] = <hex> = <number>" and "freeArmies[6] = <hex> = <number>", OK: the list check 0x422029 found a value other than 0 in one of the entries 0–5 and 7–12 of the table 0x47792c; it then clears that entry and returns at once, so that time the rest of the check (the free list, the territory lists and the units on no list) is skipped (0x4220a0). (4) 0x445192, main window, caption "Bad Game File", text "The game files have been corrupted or tampered with.", "Deadlock can not run in this state.", an empty line, "Please call Accolade customer support.", OK: the main window's message 0x7b0 (0x44517b), sent by the file check 0x42fe65, after which the program ends. (5) 0x445580, main window, caption "Player Disconnected", text "Session #<n> disconnected.", buttons Yes and No, which both only close it: network command 2 (0x44554e), which never runs, so the box never shows: the dispatcher 0x447134 returns for type 2 without queueing it (0x44713a-0x447152; rules spec T7 .150327). (6) 0x44eb67, main window, caption "waveOutGetNumDevs()", text "No wave devices!", OK: the sound start 0x44eb29, when the cell 0x57e0fc is not 0 and Windows reports no wave device; it is shown whatever the fourth argument is, and the sound start 0x44e1db tries up to eight formats while each try fails (0x44e4ab-0x44e55b), so with no wave device the box appears eight times. (7) 0x44ec16, main window, caption "AIL_waveOutOpen() Error=<code>", text from the sound library's call through 0x4a0200, OK: the same routine, when opening the wave device fails and its fourth argument is not 0. (8) 0x464b98, no owner, caption the program's file name without its path, text the runtime library's error message, with the stop icon: the runtime library's error box (0x464b3c).

[mghqw6rscwp.243564] Keys in dialogs (session 89; menus_keys.json dialog_keys). None of the 63 dialog procedures (60 in use, 3 unused) has a case for a key message, for WM_GETDLGCODE, WM_VKEYTOITEM or WM_CHARTOITEM, or for a focus or scroll message; together they handle only WM_DESTROY, WM_ERASEBKGND, WM_DRAWITEM, WM_MEASUREITEM, WM_INITDIALOG, WM_COMMAND, WM_TIMER, the color messages 0x132 (WM_CTLCOLORMSGBOX, which 32-bit Windows never sends, so its case in the start menu never runs), 0x135, 0x136 and 0x138, and the picture window's 0x1a0a. Every key in a dialog is therefore handled by Windows, not by the program: Tab and Shift+Tab step through the tab stops in template order, the arrow keys move inside a group, Enter sends the default button's id (id 1 when the template has none), Esc sends id 2 (see the paragraph on Esc and the close box), an underlined letter acts with Alt or alone, Space presses the button that has the focus, and edit, list and combo boxes take text and arrow keys. The dialog tables below give each control's text without the & that marks its underlined letter; dialogs.json gives the texts with it. Letters used twice in one template: F (controls 32 and 38) and I (controls 33 and 37) in 9000, A (controls 9 and 23) in 9100. Choose Your Poison 13000 marks four buttons as the default (10–13), and its first tab stop is control 2. Focus when a dialog opens: 53 init blocks return 1, so Windows gives the focus to the first control that is shown, enabled and a tab stop. Nine return 0 and choose it themselves: 13050 (SetFocus on control 10 at 0x426dbd), 8980 (control 14 at 0x43d5da), 8800 (control 14 at 0x4448e9), 14100 (control 10 at 0x44fef8), the box 10400 of 0x44214a (the default-button routine 0x4412dd with control 9 at 0x4421ed), the start menu 8900 (0x4412dd at 0x45e0ef with control 14, or 15 when the cell 0x47fac4 is 0), the unused name-entry procedure 0x43d0a8 (control 14 at 0x43d0de), and View Game Options 18000 (0x433420) and Custom Difficulty Settings 18200 (0x459008), which set no focus: it stays where it was before the dialog opened. Select Your Landing Site 9875 (0x45ca9b) returns 1 when the local player picks and 0 otherwise; its init makes OK (control 1) the default at 0x45c727 for the local player and Advice (control 9) at 0x45c764 otherwise. Four procedures that return 1 also call 0x4412dd, so the default button changes but Windows still gives the focus to the first tab stop: Oolan's Advice 10200 (0x42abf6: control 2 at 0x42ad31; 0x43694d: control 10 at 0x436a5c), the box 10400 of 0x45b64b (control 2 at 0x45b619) and Select Your Race 9800 (0x45bbe9: control 1 at 0x45b888).

#### [mghqw6rscwp.7303] U6.1 Setup dialogs

[mghqw6rscwp.7322] 8900 Deadlock: Planetary Conquest (start menu, setup state 2, 0x43d264; proc 0x45e01e) — 222 × 124, MS Sans Serif 8 pt, 7 controls. Buttons act as in F29.3. Button 11 is the hidden, disabled Multi-Player button; control 7 is the picture at the left.

<!-- table mghqw6rscwp.7542 rows mghqw6rscwp.7543 mghqw6rscwp.7578 mghqw6rscwp.7631 mghqw6rscwp.7674 mghqw6rscwp.7717 mghqw6rscwp.7762 mghqw6rscwp.7806 mghqw6rscwp.7849 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 14 | default button | Quick Start | 104, 7, 112, 14 |  |
| 15 | button | Tutorial | 104, 23, 112, 14 |  |
| 13 | button | New Game | 104, 46, 112, 14 |  |
| 11 | button |  | 1, 1, 1, 1 | hidden, disabled |
| 12 | button | Load Game | 104, 63, 112, 14 |  |
| 2 | button | Exit Game | 104, 89, 112, 14 |  |
| 7 | owner-drawn | (picture) | 9, 8, 91, 105 | disabled |

[mghqw6rscwp.170711] Behavior (proc 0x45e01e; session 54): with MPLAYER (0x4b4cac) Load Game, Tutorial, Quick Start and New Game (12, 15, 14, 13) are disabled; Load Game is also disabled when the version has no saving (0x479338 key 6). The default button is Quick Start; it would be Tutorial only when 0x47fac4 is 0, which cannot happen here, since 0x44d0f5 sets it just before the menu opens (0x43d27f). Control 7 shows painting 2 of table 0x484a8c, or painting 0 in Small Sprites mode (0x47fa80). Buttons 2 and 11–15 close the menu with their own id (0x45dff8). The box is placed centered across, with a third of the free height above it (0x441339); background 0x43b1e0; the procedure answers message WM_CTLCOLORMSGBOX (0x132) for control 7 with the stock brush 5 (NULL_BRUSH, 0x45e053-0x45e074), but 32-bit Windows never sends that message (it served the message boxes of 16-bit Windows), so control 7 never gets that brush and no color message of the start menu is handled.

[mghqw6rscwp.7902] 9000 Game Options (setup; setup state 8, 0x43d526; proc 0x459805) — 364 × 204, MS Sans Serif 8 pt, 44 controls. Option values and defaults: F29.2; Custom opens Custom Difficulty Settings 18200. Advice (9) shows an "Oolan's Advice" box (picture 0x481b6c, text 0x4a1438): what the dialog sets, that the demo grays some options out, and that Last Player is for multi-player games only (0x4596e4). Text 61 is the demo note, inside frame 60; the full game removes both (0x459311-0x459328); text 62 is the difficulty readout under the picture.

<!-- table mghqw6rscwp.8135 rows mghqw6rscwp.8136 mghqw6rscwp.8171 mghqw6rscwp.8224 mghqw6rscwp.8258 mghqw6rscwp.8330 mghqw6rscwp.8404 mghqw6rscwp.8481 mghqw6rscwp.8553 mghqw6rscwp.8631 mghqw6rscwp.8675 mghqw6rscwp.8715 mghqw6rscwp.8755 mghqw6rscwp.8837 mghqw6rscwp.8955 mghqw6rscwp.9058 mghqw6rscwp.9098 mghqw6rscwp.9148 mghqw6rscwp.9200 mghqw6rscwp.9253 mghqw6rscwp.9286 mghqw6rscwp.9340 mghqw6rscwp.9373 mghqw6rscwp.9436 mghqw6rscwp.9484 mghqw6rscwp.9535 mghqw6rscwp.9688 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 7 | owner-drawn | (picture) | 33, 8, 42, 38 | disabled |
| 60 | frame |  | 29, 157, 140, 38 |  |
| — | group box + text | Number of Players | 82, 4, 87, 95 | label at 86, 4 |
| — | group box + text | Victory Condition | 175, 4, 90, 95 | label at 179, 4 |
| — | group box + text | Computer Skill Level | 271, 4, 86, 95 | label at 274, 4 |
| — | group box + text | Rules Options | 81, 105, 88, 45 | label at 84, 105 |
| — | group box + text | Advanced Options | 175, 105, 182, 72 | label at 179, 105 |
| 1 | default button | OK | 197, 186, 50, 14 |  |
| 2 | button | Cancel | 251, 186, 50, 14 |  |
| 9 | button | Advice | 306, 186, 50, 14 |  |
| 30–35 | radio | Two, Three, Four, Five, Six, Seven | 93, 16 + 13n, 33, 12 | n = 0–5 |
| 42–46 | radio | 2 Cities, 3 Cities, 5 Cities, 7 Cities, 10 Cities | 197, y 18/32/46/59/75, 45, 12 | 7 Cities is 15 high |
| 36–40 | radio | Hog Tied, Hindered, Fair Fight, Boosted, Supercharged | 283, y 16/27/39/51/63, 62, 12 |  |
| 41 | button | Custom | 289, 79, 50, 14 |  |
| 47 | check box | Random Events | 86, 117, 79, 12 |  |
| 48 | check box | Fast Production | 86, 131, 79, 12 |  |
| 51 | check box | Last Player has | 184, 119, 89, 12 |  |
| 50 | edit |  | 277, 119, 38, 12 |  |
| 52 | check box | Auto End turn in | 184, 134, 89, 12 |  |
| 49 | edit |  | 277, 134, 38, 12 |  |
| — | text | seconds. | 317, 119 and 317, 134, 37, 12 | two labels |
| — | text | Racial Abilities | 194, 155, 39, 17 |  |
| 6 | combo | Standard Abilities | 238, 154, 97, 46 |  |
| 61 | text | SPECIAL NOTE / To enjoy all of the features of Deadlock, you must play with a non-demo Deadlock CD in your CD-ROM drive. | 33, 160, 132, 32 |  |
| 62 | text | Current Difficulty Rating / / 100% | 9, 50, 66, 59 |  |

[mghqw6rscwp.166950] Behavior (proc 0x459805; session 53): init 0x459273 and commands 0x45957c (what they set and the limits: rules spec F18.1, Game Options dialog), background 0x43b1e0, label colors 0x43b177, button colors (WM_CTLCOLORBTN) 0x43b1b7, the owner-drawn picture 0x481b6c (0x43acea). Text 62 reads "Current Difficulty Rating" and, two lines below, "n%" (0x45915c; the formula is in F18.1); it is worked out again at opening and after each choice that changes it (players, victory, skill, Custom, Fast Production). At opening the skill radio is checked with CheckRadioButton over ids 36–40 and id 36 + skill (0x45945b-0x459469); with skill 5 (Custom) that id is 41, the Custom push button, outside the range, so Windows clears all five skill radios and none shows checked.

[mghqw6rscwp.219091] Player-count radios (session 84): the command code takes ids 29–35 and sets the number of players (0x47fb48) to id − 28, so id 29 would mean one player; the template has radios 30–35 (Two to Seven) only, so one player cannot be picked here.

[mghqw6rscwp.9752] 9700 Planet Type (setup state 9, 0x43d7fc; proc 0x43d678) — 192 × 123, MS Sans Serif 8 pt, 9 controls. Small to Huge apply the presets of F18.1; Custom opens World Creation.

<!-- table mghqw6rscwp.9896 rows mghqw6rscwp.9897 mghqw6rscwp.9932 mghqw6rscwp.9963 mghqw6rscwp.10006 mghqw6rscwp.10046 mghqw6rscwp.10121 mghqw6rscwp.10160 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 102, 7, 82, 88 |  |
| 1 | default button | OK | 89, 104, 45, 14 |  |
| 2 | button | Cancel | 138, 104, 45, 14 |  |
| 21–24 | radio | Small, Medium, Large, Huge | 114, 14 + 14n, 65, 12 | n = 0–3 |
| 25 | radio | Custom | 114, 76, 65, 12 |  |
| 7 | owner-drawn | (picture) | 7, 7, 90, 89 | disabled |

[mghqw6rscwp.10212] 9750 World Creation (setup state 10, 0x43d8e4; proc 0x45ec40) — 247 × 196, MS Sans Serif 8 pt, 29 controls. Controls 16–23 are owner-drawn slider readouts; the texts shown are the template's placeholders ("3O%" with a letter O is as stored). Ranges: F18.1. The picture box (control 7) shows painting 2 (Large) of the chosen Terrain Color's planet-painting list, painting 0 with Small Spr. on (0x45ecd7, table 0x4af448: Earth like 0x484a8c, Tropical 0x484b4c, Martian 0x484aec, Icy 0x484bac, Dry 0x484c0c; spec Planet paintings), and is redrawn when radios 11–15 pick another color (0x45ec13). With Terrain Color -1 (0xff after a canceled Load Game, then Planet Type Custom; spec Start menu) no radio is checked (0x45eb35) and the picture reads the list pointer at 0x4af444 (0x6f, the tail of a string) instead of a table entry, so 0x43acea reads address 0x97 (0x77 with Small Sprites on) at 0x43acf9 and faults before anything is drawn (from the code; not run).

<!-- table mghqw6rscwp.10427 rows mghqw6rscwp.10428 mghqw6rscwp.10463 mghqw6rscwp.10516 mghqw6rscwp.10586 mghqw6rscwp.10672 mghqw6rscwp.10715 mghqw6rscwp.10755 mghqw6rscwp.10795 mghqw6rscwp.10883 mghqw6rscwp.11040 mghqw6rscwp.11117 mghqw6rscwp.11175 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 7 | owner-drawn | (picture) | 12, 7, 85, 86 | disabled |
| — | group box + text | Terrain Colors | 7, 96, 85, 69 | label at 11, 96 |
| — | group box + text | World Generation Parameters | 109, 3, 132, 163 | label at 113, 3 |
| 1 | default button | OK | 80, 176, 50, 14 |  |
| 2 | button | Cancel | 134, 176, 50, 14 |  |
| 9 | button | Advice | 188, 176, 50, 14 |  |
| 11–15 | radio | Earth like, Tropical, Martian, Icy, Dry | 23, 105 + 11n, 65, 12 | n = 0–4 |
| — | text | Width, Height, Territory Size, Oceans, Plains, Forests, Marshes, Mountains | 111, y 24/39/59/88/103/117/133/148, 45, 10 | Territory Size is 20 high |
| 16, 17 | owner-drawn | 30, 30 (width, height) | 158, 22 and 158, 38, 77, 12 |  |
| 18 | owner-drawn | 12 (territory size) | 158, 61, 77, 12 |  |
| 19–23 | owner-drawn | 3O%, 20%, 20%, 20%, 20% (terrain shares) | 158, y 87/102/117/132/147, 77, 12 |  |

[mghqw6rscwp.171453] Sliders (session 54; rules F18.1): at init (0x45eb54) controls 16–23 get the window procedure 0x45ea7d; they are rows 0–7 of table 0x4af45c (14 bytes each: w+0 minimum, w+2 maximum, w+4 value, w+6 the value when the press began, w+8 percent sign). Paint (0x45e926) draws a dark blue (0x800000) bar to (value − minimum) × 100 / (maximum − minimum), Oceans (row 3) on a 0–100 scale, labeled with the value (format "%d", 0x4af4cc) followed by "%" on the five terrain sliders (0x43a79a). A left-button press (0x45ea2f) on a terrain slider first stores the five terrain values in w+6; the press, and moving with the left button held (0x45ea17), set the value from the pointer (0x45e724): x × range / (width − 1) + minimum, kept within the slider's range (Oceans: x × 100 / (width − 1), at most 75). Other messages go to DefWindowProc.

[mghqw6rscwp.445773] Buttons of 9750 (0x45eb74): OK (1) copies the chosen Terrain Color (0x57f80c) to 0x47fb6c and the slider values, rows 0–7 of table 0x4af45c, to the world settings: width 0x47fb6a, height 0x47fb6b, territory size 0x47fb72 and the five terrain shares 0x47fb6d–0x47fb71, Oceans first (0x45eb98-0x45ebdd), then ends the dialog with 1; Cancel (2) ends it with 2 and copies nothing (0x45ebeb); Advice (9) shows the message box “Oolan’s Advice” with “Choose how you would like your world to be constructed.” (0x45a5fc, type 4, picture 0x481b6c; 0x45ebf7-0x45ec0c).

[mghqw6rscwp.11275] 9800 Select Your Race (0x45bcef, proc 0x45bbe9; T4) — 241 × 250, MS Sans Serif 8 pt, 15 controls. Control 17 plays the race's video in a window that moves itself to a multiple of 4 (0x453b1b), so it stands at x 12, not 14; once that control is gone every later race shows its still for the rest of the dialog (0x45b97b-0x45b9ce): it is destroyed and the still shown in the tutorial, with Video Playback On off or while the main window is minimized (0x45b989-0x45b9bc, 0x4540fe), or by the movie start 0x453d2e when the movie cannot be played (0x45b9bc then destroys the dead handle again, which fails harmlessly), and Advice (id 9) destroys it whenever a race movie is open, since closing the movie first (0x45417a at 0x45bba6) destroys the movie window, here control 17, so after Advice no race movie plays again in that dialog; text 46 is the race's ability panel; text 8 at the foot is the picker prompt, written at init and each time the pick passes on (0x45b834, called at 0x45bb27 and 0x45b955; T4): “Select which race you will command.” with OK enabled on the machine whose player picks, else “Player #n is selecting a race.” (n the picking player’s number plus 1) with OK disabled. Proc 0x45bbe9 (session 53): init 0x45ba81, 500 ms timer 0x45b9d9, commands 0x45bb67 (all T4), background 0x43b1e0, label and button colors 0x43b177 and 0x43b1b7.

<!-- table mghqw6rscwp.11489 rows mghqw6rscwp.11490 mghqw6rscwp.11525 mghqw6rscwp.11580 mghqw6rscwp.11624 mghqw6rscwp.11665 mghqw6rscwp.11763 mghqw6rscwp.11826 mghqw6rscwp.11884 mghqw6rscwp.11939 mghqw6rscwp.12010 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 17 | XenoVideo | Alien Picture Here | 8, 10, 115, 161 |  |
| 1 | default button | OK | 127, 233, 50, 14 |  |
| 9 | button | Advice... | 182, 233, 50, 14 |  |
| 10–16 | radio | ChCh't, Cyth, Human, Maug, Re'Lu, Tarth, Uva Mosk | 131, 14 + 12n, 44, 13 | n = 0–6 |
| — | XenoCustom |  | 127, 10, 109, 92 | frame round the race list |
| — | XenoCustom |  | 127, 107, 109, 87 | frame round text 46 |
| — | XenoCustom |  | 7, 198, 228, 31 | frame round text 8 |
| 46 | text | Text Here / 1 / 2 / 3 / 4 / 5 / 6 / 7 | 129, 110, 104, 81 |  |
| 8 | text | Text | 9, 201, 224, 24 |  |

[mghqw6rscwp.110839] Behavior (return value): the dialog closes with 1 from its timer once every colony has a race (0x45b9ff). It closes with 0 only from init: when the program is already closing (quit flag 0x4dd918, set when the main window is destroyed; 0x45baa6) or when its 500 ms timer cannot be started ("Couldn't get a timer.", 0x45bae8). On 0 every colony is given a random free race (0x45b76c, the rules spec's T4); after a quit the setup then stops at its next quit check (0x4417be).

[mghqw6rscwp.12045] 9850 Approaching Gallius IV (world-building progress; modeless, opened at 0x439762 for a new game, 0x439737, and at 0x438742 for a loaded game, 0x438579, only when its 20 bytes of world settings differ from those in memory; proc 0x457b5c) — 161 × 202, MS Sans Serif 8 pt, 4 controls. Control 12 is the progress bar (for a new game 10, 25, 75, 90, 100%, F18.2; the picture steps, which run after the 100% (0x4398a8, 0x4398bb), then set it again from 0 on, 0x43e363, 0x43e0de, 0x43ea39, 0x43e5d7, and a loaded game shows only those).

[mghqw6rscwp.220914] The box is modeless. Its window handle is kept in 0x4d2d10, the same cell the Downloading Save Game box (18500) uses, and the world build and the world-picture steps write its text line and bar through that cell. It is opened by the world build (0x439762) and by loading a saved game whose world settings differ from those in memory (0x438707-0x43871c, 0x438742) (session 84). Cancel (id 2), and the close box, for which Windows sends the same id, set the quit flag 0x4dd918 and destroy the box (0x457cda-0x457cef). The world build stops at its next quit check (0x438944, between its steps from 0x439801 on) and the rest of the new-game setup is skipped (0x4417be, 0x4417d6); the main routine then closes the game and goes back to the start of its loop, so the start menu opens again (0x443103, 0x443413-0x443455). The program ends instead only when 0x4dd91c is set, as it is for a game launched from MPLAYER or TEN (0x443428-0x443444). In a load the world-picture steps stop at the same check (0x43e0cf and others), and the load clears the world settings and returns 0 (0x43876f-0x4387f1).

<!-- table mghqw6rscwp.12216 rows mghqw6rscwp.12217 mghqw6rscwp.12252 mghqw6rscwp.12301 mghqw6rscwp.12351 mghqw6rscwp.12399 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 12 | owner-drawn | 0% | 7, 160, 145, 13 | disabled |
| 7 | XenoVideo | Picture | 7, 6, 147, 134 | disabled |
| 2 | default button | Cancel | 102, 181, 50, 14 |  |
| 8 | text | Loading Colonizer | 8, 147, 144, 10 |  |

[mghqw6rscwp.12447] 9875 Select Your Landing Site (0x45cd1c, proc 0x45ca9b; F29.1) — 222 × 255, MS Sans Serif 8 pt, 5 controls. On the screen its title reads "Select Landing Sites" (0x4a14cc, set by the init at 0x45c930-0x45c937). The template has no map control: the territory map is painted by the dialog's code in the space above the frame. The same template is reused, retitled, for Select Ship Launch Site (0x45782d, proc 0x455879), the Combat Report picker (F37.6), the black-market information picker (F37.7) and the mercenary landing picker (F14.1).

[mghqw6rscwp.365698] Pick prompt (0x45c6c7, at the init 0x45c91e and each time the turn to pick passes, 0x45c7b5): on every machine the pick is prepared (0x45c66a) and the picking colony's race movie plays as a pop-up (table 0x4af2b0); control 8 then reads "<race> colony leader, please select your landing site." with OK enabled and made the default button on the machine whose colony picks (0x57f5e4 = the local player), or "Please wait while the <race> colony leader chooses a landing site..." with OK disabled and Advice (9) the default button on every other machine and during a computer colony's pick; <race> is the picking colony's race name (0x4a1068). Map clicks (0x45c8e5) update the balloon on every machine but move the pick only on the picking machine (F29.1 .227875). Cancel (Quit Game under Mplayer, 0x4111c7), on any machine and whoever is picking, sets the quit flag 0x4dd918 and closes the screen with 1, the same result as a finished landing (0x45ca5e-0x45ca6d), so no colony gets the fallback pick of F29.1 (0x45cd1c) and the new game ends before play begins (0x4417d6): the after-game steps of U1.5 follow (0x443413-0x443423).

<!-- table mghqw6rscwp.12793 rows mghqw6rscwp.12794 mghqw6rscwp.12829 mghqw6rscwp.12872 mghqw6rscwp.12912 mghqw6rscwp.12952 mghqw6rscwp.12985 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 61, 234, 50, 14 |  |
| 2 | button | Cancel | 114, 234, 50, 14 |  |
| 9 | button | Advice | 168, 234, 50, 14 |  |
| 43 | frame |  | 4, 201, 215, 29 |  |
| 8 | text |  | 7, 205, 209, 19 | landing-site text (F29.1) |

[mghqw6rscwp.162112] Ship launch site use (proc 0x455879, opened from the Building Production dialog at 0x45781a with the building's word +8; B15; session 53): init 0x4557b6 (it selects the first allowed ocean, 0x45577f; with none the dialog still opens, B15), WM_ERASEBKGND 0x43b1e0, WM_CTLCOLORSTATIC 0x43b177, map click message 0x1A0A → 0x455811 → 0x45eeeb (a double-click on an allowed territory also posts OK, 0x45ef92). Commands (0x455826): OK ends the dialog with the picked territory (0x4af4d4), Cancel with −1, Advice opens a message box titled "Oolan's Advice" with picture 0x481b6c: "Specify an ocean territory to launch new ships into. All ships created by this port will be launched into this ocean. You may change your launch site at any time."

[mghqw6rscwp.184655] Black-market information picker use (template 9875, proc 0x426593, opened by 0x45dcb2; F37.7 .79735; session 56). Init 0x4264ef titles the dialog "Skirineen Spy Report Selection" and sets control 8 to "Please select the territory you want a report on.\nThis will cost you 25 credits."; it clears mark 6 on every territory (0x4350f5), bars every territory and then frees those the local player sees below level 3 (0x426460: territory +0x1c bit 0x4), and picks the first free one (0x4264ae: mark bit 0x2, 0x4af4d4). With none free the dialog ends at once with −1; otherwise the map window is made (0x45ed91). WM_ERASEBKGND 0x43b1e0, WM_CTLCOLORSTATIC 0x43b177 (brush 0x4dd8e0), map click message 0x1A0A → 0x426539 → 0x45eeeb: a left click on a cell of a territory that has cells and is neither barred nor flagged 0x100 moves the mark there and redraws (0x45ed10); a double-click posts OK. Commands (0x42654e): OK ends the dialog with the picked territory (0x4af4d4), Cancel with −2, Advice (9) opens help page 9, entry 2 (0x43b9d9).

[mghqw6rscwp.364312] Mercenary landing picker use (template 9875, proc 0x427297, opened by the Buy of Purchase Arms, 0x427d5b; F14.1 .426029). Init 0x427181 titles the dialog "Purchased Units Arriving" and sets control 8 to "You may place your purchased unit in any territory that you own, providing there is room for it." and "Highlight the territory you want your unit sent to and it will be delivered immediately." (two paragraphs, 0x4a1378), though unowned ocean territories next to the colony's own are allowed too (F14.1); it clears mark 6 on every territory (0x4350f5), marks the allowed territories (0x427018) and picks the lowest-numbered (0x427140). With none allowed the dialog ends at once with −1 and the purchase shows "Nowhere To Place Unit"; otherwise the map window is made (0x45ed91). Either way it then draws 1 in 5 for a Skirineen situation 9 clip, which plays in the black market dialog (13000, window 0x57f638), not in the picker, which has no advisor box. WM_ERASEBKGND 0x43b1e0, WM_CTLCOLORSTATIC 0x43b177, map click message 0x1A0A → 0x4271fc → 0x45eeeb as in the spy report picker. Commands (0x427211): OK draws 1 in 5 for a Skirineen situation 10 clip, also played in the black market dialog, and ends the dialog with the picked territory (0x4af4d4); Cancel ends it with −2; Advice (9) opens an "Oolan's Advice" box (picture 0x481b6c, 0x45a5fc) holding the same text as control 8.

#### [mghqw6rscwp.13042] U6.2 In-game dialogs

[mghqw6rscwp.13063] 10000 About Deadlock (Help: About Deadlock, command 140, 0x435a69; proc 0x455bcb) — 179 × 136, MS Sans Serif 8 pt, 6 controls. The texts are as stored in the template.

<!-- table mghqw6rscwp.13231 rows mghqw6rscwp.13232 mghqw6rscwp.13267 mghqw6rscwp.13320 mghqw6rscwp.13350 mghqw6rscwp.13455 mghqw6rscwp.13487 mghqw6rscwp.13540 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 7 | owner-drawn | (picture) | 10, 7, 55, 56 | disabled |
| — | frame |  | 68, 5, 99, 76 |  |
| — | text | Deadlock / version 1.31 / / / ©1996 / Accolade Inc. / All Rights Reserved | 74, 11, 86, 65 |  |
| — | frame |  | 12, 86, 155, 21 |  |
| — | text | Have a nice game, Human! | 41, 92, 96, 9 |  |
| 1 | default button | OK | 117, 115, 50, 14 |  |

[mghqw6rscwp.56833] Behavior: placed centered across, with a third of the free height above it (0x441339); the picture control shows 64 × 64 frame 19 of table 0x481adc (0x481c0c); OK closes (0x455bb4). Nothing else is filled in by code.

[mghqw6rscwp.13584] 10100 Event Log (Events Report button, 0x4371e8; proc 0x458f68) — 278 × 170, MS Sans Serif 8 pt, 4 controls.

<!-- table mghqw6rscwp.13693 rows mghqw6rscwp.13694 mghqw6rscwp.13729 mghqw6rscwp.13773 mghqw6rscwp.13813 mghqw6rscwp.13853 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 136, 148, 43, 16 |  |
| 2 | button | Cancel | 183, 148, 43, 16 |  |
| 9 | button | Advice | 230, 148, 43, 16 |  |
| 6 | list |  | 8, 9, 264, 130 |  |

[mghqw6rscwp.13883] 10150 Current Events (0x43727e; the battle-report handler 0x436aaf opens it with its own call at 0x436afd; proc 0x4366e5) — 270 × 178, MS Sans Serif 8 pt, 7 controls. Same frames as 10200: text 5 inside frame 99 at the left, text 8 inside frame 43 at the right.

<!-- table mghqw6rscwp.14095 rows mghqw6rscwp.14096 mghqw6rscwp.14131 mghqw6rscwp.14162 mghqw6rscwp.14213 mghqw6rscwp.14252 mghqw6rscwp.14292 mghqw6rscwp.14326 mghqw6rscwp.14359 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 99 | frame |  | 5, 7, 93, 142 |  |
| 1 | default button | Next Event | 51, 159, 69, 14 |  |
| 2 | button | Close | 123, 159, 69, 14 |  |
| 9 | button | Advice | 195, 159, 69, 14 |  |
| 43 | frame |  | 102, 7, 160, 143 |  |
| 8 | text |  | 106, 11, 152, 137 |  |
| 5 | text | Text | 7, 11, 88, 135 |  |

[mghqw6rscwp.14393] 10200 Oolan's Advice (advisor question, proc 0x43694d, F37.12: opened by New Game 0x435c8f, by the removal of a colony 0x441d98 and four times by the surrender prompt 0x442929; custom diplomacy message 0x42aefc and diplomacy clip 0x42ad8b, proc 0x42abf6; tutorial step box 0x44d44d, proc 0x44d2cf) — 270 × 178, MS Sans Serif 8 pt, 7 controls. Same frames as 10150, with the tutorial's three buttons.

[mghqw6rscwp.220472] The tutorial step box tests for no clip on the clip record's address (0x4a7724 + 8 times the clip number; 0x44d325, and 0x44d430 for Repeat), which is never 0, so the clip always plays and the call that would set control 14 to an empty text (0x44d33c) never runs; the template has no control 14 anyway (session 84).

[mghqw6rscwp.347266] Message picture of 10150 and 10200 (0x44d167; Current Events at 0x4366b6 and the advisor question at 0x436a54 with group 14, the tutorial step box at 0x44d3a1 with the step-table group and frame, and no picture there when the group is -1, 0x44d388). A group or frame below 0 stands for minus that value plus the current player's race (player record 0x47fa78 + 2; 0x44d179-0x44d19b): the step table holds group -125 (records 16, 18, 19, 25, 26, 27), group -86 (records 20, 41, 43) and frame -21 of group 0 (records 8, 15, 17), so those pictures follow the player's race. A frame not in memory is read from SPRITELG.DAT into the shared buffer 0x4e11a8, and the read is not checked, so a failed read shows whatever the buffer held. The picture goes in a picture window (class XenoWinG, control id 5003) at frame 43's left + 4 and top + 4 in dialog client coordinates, as large as the sprite frame (64 x 64 for group 14), filled with palette index 11 and the frame copied over it with pixel 0 transparent (0x43a60f mode 0); text 8 is moved to x = frame 43's left + the sprite frame's width + 12, y = frame 43's top + 2, width = frame 43's width - (the sprite frame's width + 16), height = frame 43's height - 4 (0x44d1e9-0x44d2bf).

[mghqw6rscwp.281427] In the surrender prompt (0x442929) the question shows Yes on button 10 and No on button 2 (0x4429f1–0x442a0e). Before the three later boxes (Accepting Surrender, We have lost the planet! and Refusing Surrender) the two texts become OK and Cancel (0x442a38–0x442a47); either button, Esc or the close box only closes such a box, because the prompt ignores their result. Button 1 is removed in every box (0x4369ae).

<!-- table mghqw6rscwp.14645 rows mghqw6rscwp.14646 mghqw6rscwp.14681 mghqw6rscwp.14712 mghqw6rscwp.14761 mghqw6rscwp.14802 mghqw6rscwp.14848 mghqw6rscwp.14882 mghqw6rscwp.14915 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 99 | frame |  | 5, 7, 93, 142 |  |
| 1 | default button | Continue | 71, 159, 61, 14 |  |
| 10 | button | Repeat | 136, 159, 61, 14 |  |
| 2 | button | End Tutorial | 201, 159, 61, 14 |  |
| 43 | frame |  | 102, 7, 160, 143 |  |
| 8 | text |  | 106, 11, 152, 137 |  |
| 5 | text | Text | 7, 11, 88, 135 |  |

[mghqw6rscwp.14949] 10250 Assign Research Project (F37.5; proc 0x45b091; opened by the Research Report, 0x43561d, by the event message handlers 0x436b07, 0x436c04 and 0x436c85 (calls at 0x436bb3, 0x436c52, 0x436cd3) and by the Skirineen technology purchase 0x4275ed (call at 0x42767d)) — 324 × 205, MS Sans Serif 8 pt, 8 controls. Text 8's placeholder is a sample technology panel; list 6 is the technology list. In the tutorial the advisor box shows the still (0x4546ad) and text 5 is never written, so it keeps the template's placeholder "Text"; outside the tutorial, when no clip is picked, text 5 is emptied (0x45ad9b) (from the code: the template’s text 5 is ‘Text’, and its only writers, 0x45ada3 and 0x454851 at 0x4548e5, are skipped while the tutorial flag is set, at the opening 0x45acfa and on a list pick or Advice 0x45b05a, 0x45b01a).

[mghqw6rscwp.216295] Unabashed Sales Pitch before research (limited version only; 0x436b5b; not a rule; session 76). Just before Assign Research Project opens at 0x436ba8, when the program is the limited version (0x479338 = 0x42fd99), the technology being researched (player +0x3a) has a tech level above 1, which after the handler's test (0x436b19) is the technology just developed (message 46) or, after message 47, technology 0 Nothing at level 0, so message 47 never shows the pitch and the once-flag 0x47a864 is 0, the flag is set and a message box (0x45a5fc, type 4, picture 0x481aec) titled "Unabashed Sales Pitch" shows one of seven texts (table 0x47af84), picked by one draw of the first random generator (0x440696 mod 7; rules spec Formulas 30). Each text is a sales line for the full game; the first: "Facing an unconquerable city? Just one Assault Trooper can work wonders. Buy the full version of Deadlock and research 36 awesome technologies!"

<!-- table mghqw6rscwp.15187 rows mghqw6rscwp.15188 mghqw6rscwp.15223 mghqw6rscwp.15267 mghqw6rscwp.15307 mghqw6rscwp.15348 mghqw6rscwp.15381 mghqw6rscwp.15415 mghqw6rscwp.15446 mghqw6rscwp.15572 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 143, 184, 54, 14 |  |
| 2 | button | Cancel | 202, 184, 54, 14 |  |
| 10 | button | Advice | 261, 184, 54, 14 |  |
| 6 | list |  | 111, 125, 203, 49 |  |
| 43 | frame |  | 109, 7, 206, 114 |  |
| 99 | frame |  | 8, 7, 95, 167 |  |
| 8 | text | Phase Disruptor Cannon / / Tech Level / 3 / / Research Cost / 400 / / Leads To / 1 / 2 / 3 | 212, 11, 100, 107 |  |
| 5 | text | Text | 11, 12, 88, 157 |  |

[mghqw6rscwp.15607] 10300 Deadlock Help (F37.3; 0x43b9d9, proc 0x43b971) — 345 × 210, MS Sans Serif 8 pt, 12 controls. Text 14 is the side-panel text: hidden in the template, with the same placeholder as 10250's text 8, it is shown in place of list 6, holding the entry's side-panel text (+2), for an entry without children, and hidden again, with list 6 shown, for an entry with children (0x43b4fb-0x43b518, 0x43b5a1-0x43b5f1).

<!-- table mghqw6rscwp.15788 rows mghqw6rscwp.15789 mghqw6rscwp.15824 mghqw6rscwp.15858 mghqw6rscwp.15889 mghqw6rscwp.15923 mghqw6rscwp.15968 mghqw6rscwp.16014 mghqw6rscwp.16058 mghqw6rscwp.16104 mghqw6rscwp.16146 mghqw6rscwp.16178 mghqw6rscwp.16228 mghqw6rscwp.16262 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 43 | frame |  | 107, 4, 236, 111 |  |
| 99 | frame |  | 8, 5, 95, 183 |  |
| — | frame |  | 107, 118, 236, 70 |  |
| 2 | default button | Done | 67, 192, 46, 14 |  |
| 23 | button | Overview... | 119, 192, 46, 14 |  |
| 22 | button | Detail... | 167, 192, 46, 14 |  |
| 20 | button | << Previous | 219, 192, 46, 14 |  |
| 21 | button | Next >> | 267, 192, 46, 14 |  |
| 6 | list |  | 198, 10, 141, 92 |  |
| 8 | text | 1 / 2 / 3 / 4 / 5 | 114, 122, 228, 63 |  |
| 5 | text | Text | 11, 9, 88, 174 |  |
| 14 | text | Phase Disruptor Cannon / / Tech Level / 3 / / Research Cost / 400 / / Leads To / 1 / 2 / 3 | 209, 7, 123, 105 | hidden |

[mghqw6rscwp.140365] Picture panel (session 49). At init (0x43b795) 0x43b6f0 makes a 148 × 148 XenoWinG child window (handle 0x4dcec0) 8 pixels in from the top-left of frame 43, left of the list; the same routine makes the painting window of Research (10250, 0x45ac91) and of the Skirineen technology dialog (0x42777d). 0x43b40e(entry, index) redraws it each time an entry is shown (0x43b4d7) and when the list selection changes (a double click acts as Detail): the panel is filled black; the entry's own picture (record +8; for an entry without children, its parent's) is drawn; then, when the selected child (for an entry without children, the entry itself) has a picture, the ground decal of group 101 frame 0 (65 × 34) and that picture over it; last a sunken bevel round the panel (0x43a1b8 mode 2, flag 1). Each picture is read from SPRITELG.DAT into 0x4e11a8 on every draw, at the record's +0xc and width × height, and centered in the 148 × 148 panel ((148 − w) / 2, (148 − h) / 2, halved toward 0), pixel 0 transparent (0x43b39b); the record's loaded picture (+8) and hot spot are not used. With Small Spr. set (0x47fa80) InitHelp 0x43b318 clears the picture of the Technology topic's 34 entries, which then show none (F37.3; session 96). Topic records point to their pictures (e.g. Interface 0x48413c).

[mghqw6rscwp.16394] 10400 3 Button Dialog (message box with three buttons, 0x45a5fc, proc 0x45a575, U8.1; uses in F37.9; also the construction-site box, 0x433f8f, proc 0x45b64b; the sale offer boxes of the buyer, 0x4460d7, proc 0x45541a, and of the seller, 0x4461a4, proc 0x4551f4; the modeless waiting box of End Turn, 0x4356eb, proc 0x45f184, F37.11; the Re-synching Machines box, 0x44236c, proc 0x44214a, the Initializing Network box, proc 0x455b24, and the Waiting for More Players box, 0x43dcad, proc 0x45a6cc, U6.5; and the Waiting for Game box, 0x43cc73, proc 0x4559b6, U1.2) — 212 × 132, MS Sans Serif 8 pt, 7 controls. Check box 10 Shut Down is used by the construction-site box (F37.9), where it toggles the building's shut-down bit (command 26).

<!-- table mghqw6rscwp.16692 rows mghqw6rscwp.16693 mghqw6rscwp.16728 mghqw6rscwp.16760 mghqw6rscwp.16795 mghqw6rscwp.16847 mghqw6rscwp.16890 mghqw6rscwp.16930 mghqw6rscwp.16970 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 72, 7, 132, 100 |  |
| 8 | text | Text | 75, 11, 126, 93 |  |
| 7 | owner-drawn | (picture) | 8, 8, 56, 41 | disabled |
| 1 | default button | OK | 45, 112, 50, 14 |  |
| 2 | button | Cancel | 100, 112, 50, 14 |  |
| 9 | button | Advice | 154, 112, 50, 14 |  |
| 10 | check box | Shut Down | 8, 57, 57, 12 |  |

[mghqw6rscwp.226332] Construction-site box (template 10400, proc 0x45b64b, opened by the building orders 0x433f8f at 0x43402c for one of the colony's own buildings whose materials are not all in; rules F37.9; session 86). Init 0x45b4b0 keeps the building in 0x57f2bc and its territory in 0x57f2c0, titles the box with the building's name and fills text 8: the line "Materials Collected" (0x4a18c4) and an empty line, then, for each of resources 1–10 that the building's cost names (0x4295cd; the City Center's from 0x429641), the resource's name, under it "<collected>/<needed>" and an empty line (format 0x4af1a3; the collected amount is the building's dword +0x30 + 4 × resource, and for resource 4 the metal value 0x443684). OK (1) is removed; Cancel (2) is relabeled "OK" (0x4a1058) and made the default button (0x4412dd); Shut Down (10) gets its label (0x4a18c8) and is checked while bit 4 of the building's word +0x2 is clear. Commands 0x45b3d0: ids 1–2 (the OK button, Esc) close the box with the id; Advice (9) shows Oolan's Advice with the text 0x4a18c0 ("This construction site requires more materials before labor may be assigned to it. …", picture 0x481bcc); Shut Down (10) flips bit 4 and sends command 26 (0x445d30). Control 7 is the building's portrait (draw 0x45b442; U10). The procedure has no WM_CTLCOLORBTN case (0x45b651-0x45b672), so Shut Down (10) keeps the Windows default text and background colors on the tiled box, while the Shut Down check box of Building Production gets the transparent text and pattern brush of 0x43b1b7 (0x457ad2-0x457ad5).

[mghqw6rscwp.227602] Sale offer box of the buyer (template 10400, proc 0x45541a, opened at 0x446129 by the receiver of command 38, 0x4460d7, when the local player owns the target territory; rules R7; session 86). Init 0x4554d6: the title is "An offer to you" (0x4a1388); Shut Down (10) is removed; text 8 reads "The <seller's race> offer to transfer <amount> <resource> to <target territory> for <price> credits per unit.", an empty line, "It would cost us an additional <shipping> credits to transfer the materials.", an empty line, "The total cost would be <total> credits." (0x4a138c), where shipping = 0x443f34(source, target) × amount and total = amount × price + shipping. The seller (the source territory's owner) is kept in 0x57e9c0, the answer cell 0x57e9a0[seller] is cleared and a 500 ms timer (id 1) is started; without a timer the text "Couldn't get system timer to receive message." goes to the debug log (0x430287) and the box closes with 0 without sending command 39, so the seller's box is never answered and waits until the seller cancels (0x4555c7-0x4555dd). The box is placed centered across, with a third of the free height above it (0x441339). Commands 0x45560d: OK (1) sends command 39 with answer 2 (0x4460ba) and leaves the box open with OK and Cancel still active: a second OK sends answer 2 again, and a later Cancel sends answer 1, which replaces the 2 in the seller's answer cell when both arrive before the seller's 500 ms tick (0x4553b8) reads it, so an accepted offer can still end declined (0x455633-0x455668); Cancel (2) sends answer 1 and closes with 0; Advice (9) shows Oolan's Advice with the text 0x4a1390 (picture 0x481bbc). Timer 0x455690: after the waiting network messages are handled (0x446b9e), the box closes with 1 once the cell holds 3 or 4 (the seller's two closing answers). WM_DESTROY 0x4554b1 stops the timer. After the box has closed, the receiver reads the seller's answer cell (0x44612e; session 87): 3 shows the message box "Offer Withdrawn." with "The other player has withdrawn their offer." (0x44616e), 4 shows "Sale Completed." with "You have made the purchase!" (0x446152), both with OK alone and the picture 0x481bec; any other value (the buyer's own Cancel) shows nothing. The answers travel as command 39, whose receiver 0x4460a1 only stores the number in the cell: 1 declined, 2 accepted, 3 withdrawn, 4 completed.

[mghqw6rscwp.228979] Sale offer box of the seller (template 10400, proc 0x4551f4, opened at 0x4461f9 by 0x4461a4 right after it sends command 38, with the buyer as lParam; rules R7; session 86). Init 0x4552a6: the title is "Making an Offer" (0x4a137c); Shut Down (10) is removed; text 8 reads "Making offer to the <buyer's race>" (0x4a1380); the local player's answer cell 0x57e9a0[local] is cleared and a 500 ms timer (id 1) is started (without one the text "Couldn't get system timer to send message." goes to the debug log and the box closes with 3 without sending command 39, so the buyer's box is never told the offer is withdrawn and stays open until the buyer presses Cancel, its OK then sending an answer 2 that no box reads; 0x455316-0x45532c); OK (1) is removed and the box is placed centered across, with a third of the free height above it (0x441339). Commands 0x45535a: ids 1–2 (Cancel, Esc) send command 39 with answer 3 and close with 3; Advice (9) shows Oolan's Advice with the text 0x4a1384 (picture 0x481bbc). Timer 0x4553b8: answer 1 (declined) closes the box with 1; answer 2 (accepted) sends command 39 with answer 4 and closes with 4. WM_DESTROY 0x455288 stops the timer.

[mghqw6rscwp.17014] 10401 2 Button Dialog (message box with two buttons; F37.9) — 212 × 132, MS Sans Serif 8 pt, 6 controls. Same layout as 10400 without Advice; OK moves right.

<!-- table mghqw6rscwp.17172 rows mghqw6rscwp.17173 mghqw6rscwp.17208 mghqw6rscwp.17240 mghqw6rscwp.17275 mghqw6rscwp.17327 mghqw6rscwp.17371 mghqw6rscwp.17411 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 72, 7, 132, 100 |  |
| 8 | text | Text | 75, 11, 126, 93 |  |
| 7 | owner-drawn | (picture) | 8, 8, 56, 41 | disabled |
| 1 | default button | OK | 100, 112, 50, 14 |  |
| 2 | button | Cancel | 154, 112, 50, 14 |  |
| 10 | check box | Shut Down | 8, 57, 57, 12 |  |

[mghqw6rscwp.17455] 10402 1 Button Dialog (message box with one button; F37.9) — 212 × 132, MS Sans Serif 8 pt, 5 controls. Same layout as 10400 with OK only.

<!-- table mghqw6rscwp.17594 rows mghqw6rscwp.17595 mghqw6rscwp.17630 mghqw6rscwp.17662 mghqw6rscwp.17697 mghqw6rscwp.17749 mghqw6rscwp.17793 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 72, 7, 132, 100 |  |
| 8 | text | Text | 75, 11, 126, 93 |  |
| 7 | owner-drawn | (picture) | 8, 8, 56, 41 | disabled |
| 1 | default button | OK | 154, 112, 50, 14 |  |
| 10 | check box | Shut Down | 8, 57, 57, 12 |  |

[mghqw6rscwp.17837] 10500 Save Game (Save Game prompt, F37.6; proc 0x45a4ed; opened at 0x435d06, 0x442290, 0x4443e5 and 0x444df7) — 177 × 101, MS Sans Serif 8 pt, 6 controls. Two controls share id 7: the No button and the picture.

<!-- table mghqw6rscwp.18048 rows mghqw6rscwp.18049 mghqw6rscwp.18084 mghqw6rscwp.18115 mghqw6rscwp.18204 mghqw6rscwp.18247 mghqw6rscwp.18281 mghqw6rscwp.18320 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 54, 9, 117, 62 |  |
| — | text | Would you like to save the current game before continuing? | 57, 18, 111, 35 |  |
| 1 | default button | Yes | 11, 80, 50, 14 |  |
| 7 | button | No | 66, 80, 50, 14 |  |
| 2 | button | Cancel | 120, 80, 50, 14 |  |
| 7 | owner-drawn | (picture) | 6, 9, 41, 41 | disabled |

[mghqw6rscwp.18372] 10510 Show Video (TOUCHE code, F37.8; 0x444ac1, proc 0x42b5d8) — 130 × 200, MS Sans Serif 8 pt, 3 controls.

<!-- table mghqw6rscwp.18480 rows mghqw6rscwp.18481 mghqw6rscwp.18516 mghqw6rscwp.18567 mghqw6rscwp.18604 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | Show Video | 13, 179, 50, 14 |  |
| 2 | button | Done | 68, 179, 50, 14 |  |
| 10511 | list |  | 6, 4, 119, 169 |  |

[mghqw6rscwp.57036] Behavior: list 10511 holds all 1,464 clips of the clip table (0x4a7724, 8-byte records), in table order; each row shows the clip's transcript (string id at record +6) or "Video #n" when the transcript is empty. Show Video plays the selected clip as a pop-up with its transcript (0x454402); nothing happens with no row selected. Done closes.

[mghqw6rscwp.18638] 18400 Deadlock Sales Pitch (limited version at startup, U1; 0x440f71, proc 0x440e56) — 278 × 225, MS Sans Serif 8 pt, 6 controls. Texts 14, 8 and 5 are empty in the template.

<!-- table mghqw6rscwp.18813 rows mghqw6rscwp.18814 mghqw6rscwp.18849 mghqw6rscwp.18893 mghqw6rscwp.18946 mghqw6rscwp.18979 mghqw6rscwp.19011 mghqw6rscwp.19042 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 218, 204, 50, 14 |  |
| 7 | owner-drawn | (picture) | 6, 13, 46, 41 | disabled |
| — | frame |  | 57, 11, 210, 185 |  |
| 14 | text |  | 60, 15, 204, 14 |  |
| 8 | text |  | 61, 31, 201, 13 |  |
| 5 | text |  | 61, 47, 202, 146 |  |

[mghqw6rscwp.57378] Behavior (0x440f71: limited version only, and only while 0x47fa74 is 0): it opens twice per run. At startup (0x442fe8, lParam 0) text 14 reads "You are about to play the Demo version of Deadlock", text 8 "If you enjoy this, you'll LOVE the full game." and text 5 lists the demo's restrictions (only the most basic technologies, a 40-turn solo game, no load or save). At program exit (0x441073, lParam 1) the texts become "You have been playing the Demo version of Deadlock", "If you enjoyed this, you'll LOVE the full game!" and a list of what the full version adds; this one is skipped when Multi-Player Setup ended without a connection type (0x47faa4, set at 0x43d4be, also for Play on Mplayer, result 16). The picture shows 64 × 64 frame 5 of table 0x481adc (0x481b2c). Init also resets the palette (0x45f2dc, 0x439bc0) and places the box centered across, with a third of the free height above it (0x441339). OK closes.

#### [mghqw6rscwp.19074] U6.3 Colony management dialogs

[mghqw6rscwp.19105] 11000 Set Tax Rates (Taxes: Set Tax Rates, command 510, Alt+T, 0x43364c; proc 0x45e681; F37.9) — 245 × 200, MS Sans Serif 8 pt, 28 controls. Radios 513–518 are the six general rates and carry the ids of the Alt+1–6 commands; the right-hand panel is the adjustment for one territory, stepped with Prev. and Next. The live texts replace the placeholders: text 13 is "Local Revenue" with the amount below it, written with thousands commas and followed by " Cr." (0x45e241), text 15 "Total Revenue" in the same way (0x45e2ba), and texts 14 and 16 "Morale Effect" with the number below it and no plus sign, so 10 rather than the template's +10 (0x45e277, 0x45e2e8); text 8 is the race name with "General Tax Rate" below it (0x45e4c0-0x45e4e0), and the caption stays the template's.

<!-- table mghqw6rscwp.19417 rows mghqw6rscwp.19418 mghqw6rscwp.19453 mghqw6rscwp.19505 mghqw6rscwp.19536 mghqw6rscwp.19568 mghqw6rscwp.19599 mghqw6rscwp.19631 mghqw6rscwp.19685 mghqw6rscwp.19751 mghqw6rscwp.19785 mghqw6rscwp.19820 mghqw6rscwp.19863 mghqw6rscwp.19903 mghqw6rscwp.19943 mghqw6rscwp.20076 mghqw6rscwp.20127 mghqw6rscwp.20184 mghqw6rscwp.20279 mghqw6rscwp.20358 mghqw6rscwp.20397 mghqw6rscwp.20435 mghqw6rscwp.20487 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 7 | owner-drawn | (picture) | 8, 9, 32, 32 | disabled |
| — | frame |  | 49, 8, 94, 158 |  |
| — | frame |  | 149, 8, 88, 158 |  |
| — | frame |  | 53, 13, 86, 22 |  |
| — | frame |  | 153, 13, 81, 22 |  |
| 8 | text | Tarth / General Tax Rate | 56, 16, 80, 16 |  |
| 46 | text | Tax Adjustment for / Territory #32 | 157, 16, 74, 18 |  |
| — | BorShade |  | 52, 115, 87, 2 |  |
| — | BorShade |  | 152, 115, 82, 2 |  |
| 1 | default button | OK | 79, 178, 50, 14 |  |
| 2 | button | Cancel | 133, 178, 50, 14 |  |
| 9 | button | Advice | 187, 178, 50, 14 |  |
| 513–518 | radio | No Taxes, Minimal Taxes, Light Taxes, Moderate Taxes, Heavy Taxes, Oppressive Taxes | 59, 40 + 12n, 72, 12 | n = 0–5 |
| 16 | text | Morale Effect / +10 | 56, 122, 81, 20 |  |
| 15 | text | Total Revenue / 3,400 cr. | 56, 143, 81, 20 |  |
| 10–12 | radio | Reduced Taxes, Standard Taxes, Increased Taxes | 158, 40 + 12n, 72, 12 | n = 0–2 |
| 17 | text | You can only tax land territories that you own. | 154, 76, 80, 19 |  |
| 20 | button | Prev. | 154, 98, 38, 14 |  |
| 21 | button | Next | 195, 98, 38, 14 |  |
| 14 | text | Morale Effect / +10 | 153, 121, 81, 20 |  |
| 13 | text | Local Revenue / 3,400 cr. | 153, 142, 81, 20 |  |

[mghqw6rscwp.20545] 12500 Building Production (building orders 0x433f8f, proc 0x457aaa; F37.9) — 315 × 207, MS Sans Serif 8 pt, 46 controls. Opened when the building type has a fifth bar, bar 4 (building table byte 28 not 0, 0x433fce), else 12600. The resource names and numbers are template placeholders.

<!-- table mghqw6rscwp.20784 rows mghqw6rscwp.20785 mghqw6rscwp.20820 mghqw6rscwp.20864 mghqw6rscwp.20904 mghqw6rscwp.20944 mghqw6rscwp.20975 mghqw6rscwp.21008 mghqw6rscwp.21040 mghqw6rscwp.21093 mghqw6rscwp.21129 mghqw6rscwp.21176 mghqw6rscwp.21280 mghqw6rscwp.21349 mghqw6rscwp.21396 mghqw6rscwp.21485 mghqw6rscwp.21528 mghqw6rscwp.21573 mghqw6rscwp.21608 mghqw6rscwp.21654 mghqw6rscwp.21694 mghqw6rscwp.21725 mghqw6rscwp.21770 mghqw6rscwp.21816 mghqw6rscwp.21861 mghqw6rscwp.21913 mghqw6rscwp.22026 mghqw6rscwp.22064 mghqw6rscwp.22105 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 149, 187, 50, 14 |  |
| 2 | button | Cancel | 203, 187, 50, 14 |  |
| 9 | button | Advice | 257, 187, 50, 14 |  |
| — | frame |  | 79, 5, 114, 43 |  |
| — | frame |  | 199, 5, 109, 172 |  |
| — | frame |  | 6, 55, 188, 122 |  |
| 7 | owner-drawn | (picture) | 15, 5, 58, 43 | disabled |
| 10 | text | Stats | 83, 8, 107, 37 |  |
| — | text | Worker Assignments | 58, 60, 73, 8 |  |
| — | panel × 4 |  | origins (first control) 10, 79; 10, 94; 10, 109; 10, 124 | 3 controls each, rows below |
| 33–36 | text | Construction, Wood, Steel, Triidium | 10, 79, 47, 10 |  |
| 38–41 | owner-drawn | Button | 83, 79, 53, 10 |  |
| 48–51 | text | 18 turns, 10, 100, 3 | x, y 151, 80; 151, 93; 151, 108; 151, 123, 42, 10 |  |
| 37 | text | Build Units | 10, 139, 47, 17 |  |
| 42 | owner-drawn | Button | 83, 139, 53, 10 |  |
| 52 | text | 10 | 151, 138, 42, 10 |  |
| 78 | check box | Shut Down | 12, 157, 48, 12 |  |
| — | text | Unit Queue | 231, 10, 44, 8 |  |
| 6 | list |  | 204, 22, 99, 94 |  |
| 11 | button | Add Unit.. | 216, 115, 75, 14 |  |
| 12 | button | Delete Unit | 216, 131, 75, 14 |  |
| 14 | button | Set Port.. | 216, 147, 75, 14 |  |
| 13 | check box | Circular Queue | 223, 163, 60, 12 |  |
| — | panel × 5 |  | origins (first control) 59, 78; 59, 93; 59, 108; 59, 123; 59, 138 | 3 controls each, rows below |
| 73–77 | check box |  | 59, 78, 9, 12 |  |
| 53–57 | owner-drawn |  | 70, 79, 12, 10 |  |
| 63–67 | owner-drawn |  | 137, 79, 12, 10 |  |

[mghqw6rscwp.22147] 12600 Building Production (building orders 0x433f8f, proc 0x457aaa; F37.9) — 200 × 207, MS Sans Serif 8 pt, 39 controls. 12500 without the Unit Queue panel.

[mghqw6rscwp.220584] The shared procedure 0x457aaa also addresses controls 6, 13 and 14, which 12600 lacks; those calls do nothing in this template (session 84; dialogs.json control_calls).

<!-- table mghqw6rscwp.22304 rows mghqw6rscwp.22305 mghqw6rscwp.22340 mghqw6rscwp.22383 mghqw6rscwp.22422 mghqw6rscwp.22462 mghqw6rscwp.22493 mghqw6rscwp.22526 mghqw6rscwp.22579 mghqw6rscwp.22615 mghqw6rscwp.22663 mghqw6rscwp.22776 mghqw6rscwp.22867 mghqw6rscwp.22914 mghqw6rscwp.23017 mghqw6rscwp.23130 mghqw6rscwp.23168 mghqw6rscwp.23209 mghqw6rscwp.23251 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 34, 186, 50, 14 |  |
| 2 | button | Cancel | 87, 186, 50, 14 |  |
| 9 | button | Advice | 140, 186, 50, 14 |  |
| — | frame |  | 74, 5, 114, 43 |  |
| — | frame |  | 11, 55, 178, 122 |  |
| 7 | owner-drawn | (picture) | 10, 5, 58, 43 | disabled |
| 10 | text | Stats | 78, 8, 107, 37 |  |
| — | text | Worker Assignments | 12, 60, 154, 8 |  |
| — | panel × 5 |  | origins (first control) 15, 79; 15, 94; 15, 109; 15, 124; 15, 139 | 3 controls each, rows below |
| 33–37 | text | Construction, Wood, Tritanium, Endurium, Unit Construction | 15, 79, 49, 8 |  |
| 38–42 | owner-drawn | Button | 88, 79, 53, 10 |  |
| 48–52 | text | 18 turns, 10, 100, 3, 10 | x, y 156, 80; 156, 93; 156, 108; 156, 123; 156, 138, 30, 10 |  |
| — | panel × 5 |  | origins (first control) 65, 78; 65, 93; 65, 108; 65, 123; 65, 138 | 3 controls each, rows below |
| 73–77 | check box |  | 65, 78, 9, 12 |  |
| 53–57 | owner-drawn |  | 75, 79, 12, 10 |  |
| 63–67 | owner-drawn |  | 142, 79, 12, 10 |  |
| 78 | check box | Shut Down | 18, 158, 60, 12 |  |

[mghqw6rscwp.72946] Behavior of 12500 and 12600 (proc 0x457aaa; opened by 0x433f8f: 12500 for a building that can build units, 12600 otherwise; only for the colony's own territory and once the materials are in, else Oolan's refusal or the construction-site box 10400, F37.9). Init (0x4578e6, B5): title "<building> Production", a snapshot of the building for Cancel, lock boxes 73–77 from the building's lock bits, Shut Down (78) removed when the building is switched on (B5), has all its materials (flag 0x2) and has no energy upkeep (0x457a19-0x457a3b), while a switched-off building with no upkeep keeps it, ticked, Set Port.. (14) removed unless the building is a port (family 7), Circular Queue (13) from bit 8. Control 7 is the building's portrait (0x456cae; race added for City Center, the Art Complex and the housing types, 0x456d03-0x456d35). Bars 38-42 are painted by their own window procedure (0x456b03, below), not by the draw-item routine 0x456cae, which has no case for them; minus 53-57 and plus 63-67 are owner-drawn picture buttons (0x43ade8 with group 021 frame 0, 0x4844ac, for minus and frame 1, 0x4844bc, for plus; 0x456efa-0x456f27) and set the lowest share whose output (0x429d62) is at least one more than now (plus, only below 100) or at least the output of one share less (minus, only above 0), 100 when no share from 0 to 99 reaches it (0x456fac, called at 0x4578c5 and 0x457890), lock boxes keep a share fixed (B3). Unit Queue rows are 32 px high (0x456f35): the unit's 32 × 32 race icon with its name, then, for a unit still gathering materials (labor left -1, 0x456d89), the first of resources 1 to 10 whose gathered amount is below the unit's cost (0x429547) as "have/need name" (no thousands commas), or nothing when none is short; iron is compared by the metal value of all metal gathered for that queue place (iron + 5 x steel + 5 x endurium + 10 x triidium, 0x443684, R1) against the unit's iron cost and labeled "Iron", while steel, endurium and triidium are also compared on their own (0x456db4-0x456e28); for any other unit the turns left: the labor left of the units ahead whose labor is not -1, plus this unit's, plus the rate less 1, divided by the rate and rounded toward zero, the rate being the fifth bar's unit output at the shares now on the screen, not yet sent (0x57eb1c, worked out by 0x457093); a unit ahead still gathering materials is left out, as production skips it (0x429919); the number has no thousands commas; "No labor!" when that output is 0, "Finished: No Room" when the count is 0, else "1 turn" / "n turns" (0x456e2f-0x456ebd). Add Unit.. opens Build Unit 12700 (refused before it opens when the building is unfinished or shut down, 0x45759b-0x4575c1, and in the tutorial at every step but 19, F37.12; the full queue is tested only after Build Unit returns a pick, 0x45760a-0x457630, so with the fourth place taken the box opens and the pick is then refused with "Only four units may be queued in a building at one time..."); Delete Unit asks "Do you want to remove this <unit> from the build queue?" in a box titled "Remove Unit From Queue" with OK and Cancel (buttons 6, template 10401; 0x45775f-0x45777b), and OK removes the unit; OK applies, Cancel restores the snapshot except the unit queue, whose added and removed units were already sent (commands 23 and 24) and stay so (0x4573cd-0x45742d), and then does what OK does (B3, B8). Advice (9) shows the message box "Oolan's Advice" with "Distribute your production between the available tasks by clicking and dragging the blue bars." and "As new technologies are developed new tasks become available." (OK alone, no help place, picture 0x481b6c; 0x45755f-0x457574); the title without the apostrophe, "Oolans Advice" (0x4a1220), is the full-queue refusal's.

[mghqw6rscwp.328526] Text 10 of 12500 and 12600 (0x45719c, at init 0x457a01 and after Shut Down 0x457806) reads "Labor Assigned: W/L" and "Energy Use: E" (a tab before each colon) on two lines (0x4a1210), with a third line "   (when completed)" when the building's labor left (word +0x14) is not 0 and its type's upkeep (building table +0xc) is not 0 (0x4a120c): W the workers (+0x18), L the worker limit (0x4280c8), shown as 0 while Shut Down is ticked (the dialog's running bit 0x57e9d0; 0x4571f8-0x457209, 0x45723b-0x45724c), E the type's upkeep byte. For a building of another colony while the developer see-all switch 0x4d1d14 is on (not reached in play: nothing sends command 992, which turns the switch on, U6.6) a line "Run By: <name>" (a tab before the colon) is added (0x4a1214, 0x4a1218), the name being the raw identifier from table 0x4aef90 (DEFENSE_MIN, WAR_MIN, GOVERNMENT_MIN, ECONOMIC_MIN, TECH_MIN, LABOR_MIN; spec .548177) by the building's minister byte +0xe with no range check, and there the limit is shown without the Shut Down test (0x4572a1, 0x4572df).

[mghqw6rscwp.164106] Bars, readouts and queue of 12500/12600 (session 53; the share rules are B3). At opening (0x457a4c) and after each Shut Down toggle (0x4577f8; a share change from a bar click, minus or plus instead recomputes the outputs and readouts in 0x45692e, 0x456a81-0x456a96) 0x457093 works out every bar's output at the current shares (bar_output 0x429d62 into 0x57eb0c) and, for each of the five rows, sets label 33–37 to the name of the building's bar code (+0x1E[row], names 0x4a11a4). A row whose code is 0 loses its bar, readout, minus, plus and lock controls, and its lock bit is cleared. Each shown bar control is subclassed to 0x456b03, and its readout (48–52) is set by 0x456810: the output as a number, except row 0 (construction), which shows the turns left: "Never" when the output is 0, otherwise the labor still to do (building word +0x14, or when that is 0 the upgrade labor 0x42864f less word +0x16) divided by the output, rounded up — "Finished" at 0, "1 turn", else "n turns" (thousands commas). The division is (labor + output − 1) ÷ output rounded toward zero (0x45689c-0x4568a0, 0x4568bd-0x4568c1), which rounds up only for a labor of 0 or more: when 0x4285cf finds no upgrade, 0x42864f gives −1, so with words +0x14 and +0x16 at 0 the labor is −1 and an output of 1 shows "-1 turns" (the minus sign from 0x441405). The bar refresh sets row 0’s code to 0 in that case (0x429b2a), so the readout shows it only while the building’s row 0 still holds the upgrade bar from an earlier refresh. A change in row 4's output redraws the Unit Queue. Bar control (0x456b03): painted as a percent bar (0x43a79a) with the text "n%", red (0x000080) when the row is locked, navy (0x800000) otherwise. A click copies the shares (0x57eb44) and sets the clicked row's share to min(100, x × 100 ÷ (bar width − 1)) (width from control 38's client rect, 0x57e9f0), through 0x45692e (B3) when it differs; a move with the left button held over any of the five bars sets the share of the bar under the pointer while the held flag 0x4aef8c is set; it is one flag for all five bars, set by a press on any bar and cleared only by a left-button release over a bar or when the dialog opens (0x457905), and the bars do not take the mouse capture, so a drag from one bar onto another sets the other's share, and after a release outside the bars a move with the left button held over a bar (a press begun elsewhere) sets that bar's share. In the tutorial a click on any row shows the tutorial refusal (0x44d4b6) except row 4 at step 20 and row 1 at step 34, but the click still takes effect. Unit Queue (0x456f53): the list is emptied and gets one item per filled queue slot (+0x23…+0x26), item data the slot number. Unit row picture (0x456c74, also used by Build Unit 12700 and Purchase Arms): only for unit types 1–24, the local race's 32 × 32 icon of the type (0x430b24) drawn with its text by 0x43a978.

[mghqw6rscwp.23297] 12700 Build Unit (Add Unit.. in 12500, 0x4575d5, proc 0x447db0, B8; the black market's Purchase Arms, 0x45dc70, proc 0x427f24) — 246 × 191, MS Sans Serif 8 pt, 16 controls.

<!-- table mghqw6rscwp.23470 rows mghqw6rscwp.23471 mghqw6rscwp.23506 mghqw6rscwp.23537 mghqw6rscwp.23580 mghqw6rscwp.23620 mghqw6rscwp.23660 mghqw6rscwp.23692 mghqw6rscwp.23744 mghqw6rscwp.23781 mghqw6rscwp.23827 mghqw6rscwp.23857 mghqw6rscwp.23952 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 5, 74, 110, 80 |  |
| 1 | default button | OK | 80, 171, 50, 14 |  |
| 2 | button | Cancel | 135, 171, 50, 14 |  |
| 9 | button | Advice | 189, 171, 50, 14 |  |
| 6 | list |  | 120, 7, 120, 131 |  |
| 16 | check box | Show All Units | 120, 142, 85, 12 |  |
| — | text | Requires | 20, 79, 79, 8 |  |
| 22–27 | text |  | 20, 91 + 10n, 79, 8 | n = 0–5 |
| — | frame |  | 5, 7, 110, 62 |  |
| — | text | Attack / Defense / Speed / Firing Rate / Range / Move Pts. / Upkeep | 8, 9, 38, 58 |  |
| 15 | text | 0 / 0 / Ultra Slow / 500 rounds/sec. / 2.6 squares / 5 territories / 8 credits | 56, 9, 56, 57 |  |

[mghqw6rscwp.78144] Behavior, unit queue (proc 0x447db0, opened by Add Unit.. in 12500; init 0x447ae4, list 0x4479df, panel 0x4477f8, commands 0x447aff): the list (6, rows 32 px high, 0x447c5e; each row, 0x447c37, is a picture list item, 0x43a978 through 0x456c74: the unit type's 32 x 32 icon for the local colony's race, 0x430b24, and the unit type's name, unit table +0x0; nothing is drawn for a type outside 1 to 24) holds the building's eight unit types (building table bytes 29–36) whose technology the colony has; Show All Units (16, 0x480890, kept between openings and between games until the program is closed: it starts at 0 and only the box's toggle changes it, 0x447c1e) lists them all. Units the colony can't pay for are listed too; the panel shows the stats (15) of a new unit of the selected type (0x455e35 on a cleared 92-byte unit record with only the type and the local player as owner set, so every other value is 0; 0x4478b9-0x4478e8; the values are still worked out as in F11.1 for that owner, so attack and defense include the local colony’s race rows and are halved while its units are unpaid, player +9 bit 0; 0x423aa7, 0x423c2d, 0x423d6c) and its needs (22–27: price with shipping, labor, materials, technology); the price line uses the same shipping estimate as Select Building below (0x444316: the shortfall only, the Iron shortfall priced as Iron, with Steel, Endurium and Triidium not counted (0x444334-0x444349), −1 shows the bare price; 0x447855-0x447888) and has thousands commas (0x441405); nothing limits the material lines (0x447933): a type with six or more materials would write past the five slots of 0x574984 over the territory pointer 0x574998, and lines past 27 have no control, which no unit type of the game's data reaches (at most three materials and a technology) in red or yellow when short (0x447c7c): the price line (22) only ever red, when the credits are below the bare unit price (0x447cb8-0x447cdf), with no yellow test for the shipping it shows (0x447862-0x447888), so credits between the price and the shown total leave it uncolored; the materials and the technology use the same checks as Select Building below (colony totals 0x4436ab), except that the fourth need line, control 27, is never tested as a material: it takes resource 0, which is not tested (0x447d25-0x447d2c, 0x447d53-0x447d55), so only a technology there gets a color (Select Building does the same with its fifth line, control 26, 0x45c3ff-0x45c406); no unit type of the game’s data has four materials. OK or a double-click returns the selected unit type (−1 with none); Cancel returns −1. Queuing itself, and its refusals, are B8. In the tutorial only step 19 with unit 24 may be picked and Cancel is blocked (F37.12). Advice shows an Oolan's Advice box whose text pointer is one off: it shows "%d Labor" (0x4a1900) instead of the help text at 0x4a1904.

[mghqw6rscwp.79047] Behavior, mercenaries (proc 0x427f24, opened by Purchase Arms in the black market, 0x45dc70 with lParam 13, which the procedure never reads: its init gets only the dialog window; init 0x427c82, Buy 0x427d5b, draw 0x427d05): the same template lists the mercenaries on offer, newest first, with each row's unit icon and two lines of text, the unit type's name and the price as "n cr." (0x427bf9; no mercenary name is shown, the bought unit is named from the list 0x4a13b8, F14.1); Buy and its refusals are F14.1; Buy with no row selected closes the dialog without a message (0x427dee-0x427df5). The selected offer (0x427b12, on every list notification but a double-click, 0x427daa-0x427dca, and at init for row 0, which init selects, 0x427c6a) writes its price into control 22 as '<price with thousands commas> credits' (format 0x4a1400) and the unit type's stats into control 15 (0x455e35, for a blank record with the type and the local player); with no row selected, which only an empty list allows, the panel shows unit type 0 and 0 credits instead of being cleared (0x427b24-0x427b44).

[mghqw6rscwp.220149] Controls template 12700 lacks (session 84): two calls set texts that nothing shows. The unit type's name is set into control 14 (0x427b53 in the mercenary use, 0x44783b in the unit-queue use), and the credits line of Black Market Resources (control 34, routine 0x426687) is also written from the mercenary list (0x427cfb, in its init 0x427c82).

[mghqw6rscwp.24060] 12800 Select Building (Build button 0x4360c6, settlement view only; proc 0x45c497; the result goes to 0x436018, F37.12) — 319 × 231, MS Sans Serif 8 pt, 23 controls. Texts 20–26 sit under Required To Build and texts 28–31 under Produces; text 32's "Power Usage: None" is a placeholder.

<!-- table mghqw6rscwp.24319 rows mghqw6rscwp.24320 mghqw6rscwp.24355 mghqw6rscwp.24386 mghqw6rscwp.24418 mghqw6rscwp.24451 mghqw6rscwp.24498 mghqw6rscwp.24538 mghqw6rscwp.24578 mghqw6rscwp.24610 mghqw6rscwp.24666 mghqw6rscwp.24698 mghqw6rscwp.24745 mghqw6rscwp.24803 mghqw6rscwp.24842 mghqw6rscwp.24892 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 9, 9, 151, 191 |  |
| — | frame |  | 14, 61, 141, 74 |  |
| — | frame |  | 14, 152, 142, 44 |  |
| 1 | default button | Build | 152, 210, 50, 14 |  |
| 2 | button | Cancel | 206, 210, 50, 14 |  |
| 9 | button | Advice | 261, 210, 50, 14 |  |
| 6 | list |  | 170, 9, 140, 161 |  |
| 16 | check box | Show All Buildings | 169, 179, 93, 12 |  |
| 14 | text |  | 14, 19, 141, 12 |  |
| — | text | Required To Build | 50, 48, 67, 11 |  |
| 20–26 | text |  | 17, y 64/74/84/94/104/114/123, 136, 10 |  |
| — | text | Produces | 64, 140, 40, 10 |  |
| 28–31 | text |  | 17, y 155/165/175/184, 136, 10 |  |
| 32 | text | Power Usage: None | 14, 35, 141, 12 |  |

[mghqw6rscwp.74308] Behavior (0x45c497; list 0x45bfc7, details 0x45bd3c, commands 0x45c074; rules in the rules spec's section 19, Choosing a building): during the tutorial the dialog closes at once unless the step is 13 or 36 (F37.12): the opening marks the box as opened (0x499c38 = 1, 0x45c4ef), shows the current message again (0x44d4b6) while the dialog is not yet shown, ends it with 0 (EndDialog, 0x45c50d-0x45c512) and still places it (0x441339 at 0x45c51a). Build passes that 0 to 0x436018, which skips only −1, so building type 0 (No Building) goes on the pointer: frame 0 of group 000 (Building portraits, 80 x 60), since building table word +4 is 0, with anchor 2, since size byte +9 is 0, and drop routine 0x435e0a (F37.12). List rows are 100 × 60 px: the building's 80 × 60 portrait and name (0x45c28d; race added for housing, City Center and Art Complex). Selecting a type fills the left side: 14 its name; 20 the price plus the shipping estimate of missing materials (0x444316, never below 0: a dry run of the gathering in the rules spec's B2, but of the shortfall only, the needed amount less the territory's stock (0x444334-0x444349), while a real payment ships the whole amount still owed when the stock does not cover it (0x4439c5-0x4439d8, rules spec .209066); so for a material other than metal that the territory holds some but not enough of, the shown total is below the fee then charged. For metal the estimate prices the Iron shortfall as Iron, while the payment counts metal by value: it ships nothing when the territory's Iron, Steel, Endurium and Triidium cover the price, and otherwise ships the whole value owed, Triidium first (0x4438bd). It clears every territory's wanted levels (0x4435c5), then for each material 1–10 the territory holds less of than needed calls Collect Material (0x4440a0) with its apply flag 0, which moves and charges nothing and only books the amount against the suppliers' wanted levels (+0x670) so that a supplier is not counted twice; the fees are summed, and the first material that cannot be gathered ends the walk with the result −1 (0x444351-0x44435f), so the line shows the bare price and the later materials get no call: their suppliers’ wanted levels and the territory’s price per unit (+0x6cc, rules spec .841188) stay as they were) as "n cr." with thousands commas (0x441405, for example "1,500 cr."; the labor, material and upkeep numbers have none); 21 "n Labor"; 22–26 each needed material as "n <material>", then the required technology; 28–31 what it produces ("Nothing" when none); 32 "Upkeep: n Energy/turn" or "Upkeep: None". Colors (0x45c32e): the price is red when the colony's credits are below the price and yellow when they cover the price but not the shipping; the price and the materials are tested against the cost table's base amounts (0x497f1c; 0x45c361-0x45c3a7, 0x45c431-0x45c452), not the amounts shown, which come from 0x4295cd (0x45bdab): for a City Center, whose shown price and materials are multiplied by the colony's City Center count, or whose credits are halved when it has none (Formulas 17), the colors follow the base amounts; a material is yellow when this territory lacks it (for Iron, when the territory’s metal value, Iron + 5 x Steel + 5 x Endurium + 10 x Triidium (0x443684), is below the Iron amount, not its Iron stock; 0x45c40f-0x45c42d, and in Build Unit 0x447d35-0x447d53) but the colony holds enough elsewhere (0x4436ab: the material summed over every territory the territory's owner holds (0x4435f8); for Iron the sum counted is Iron + 5 × Steel + 5 × Endurium + 10 × Triidium (0x443684); text colors 0x00FFFF yellow, 0x0000FF red), red when the colony lacks it too; the technology is red when the colony does not have it. Build or a double-click picks the type when the colony can build it, else the "Not enough Stuff!" box comes and the dialog closes with −1 (0x45c1d3-0x45c242); in the tutorial a wrong type and Cancel only show the current message again and the dialog stays open (0x45c195, 0x45c1b0, 0x45c26e, F37.12); Show All Buildings toggles the list filter; outside the tutorial Cancel closes with −1 (0x45c275). When the list is empty (Show All Buildings off and nothing the colony can build now, rules spec .470621), the left side is not filled (0x45bd4e-0x45bd54): on opening it keeps the template's texts (all empty but 32, "Power Usage: None"), after Show All Buildings is switched off it keeps the texts of the type shown last, and the colors (0x45c32e) still follow the type, shipping estimate and material slots of the type shown last (0x4af28c, 0x57f3d8, 0x57f3c4); Build then closes with −1 (0x45c1ba). Nothing limits the material and technology lines to the five slots of 0x57f3c4 (0x45be49-0x45bece): a sixth line would go to control 27 and overwrite the shipping estimate 0x57f3d8, which no building of the game's data reaches (at most three materials and a technology).

[mghqw6rscwp.24941] 12900 Unit Orders (world-map double-click 0x434fc5, also opened by the Statistics double-click 0x4584b5, call at 0x458571; proc 0x4567a7; F37.13) — 240 × 138, MS Sans Serif 8 pt, 17 controls. Readout 11 (0x45615a, format 0x4aef69) shows the unit type's name, the experience (+0x28) with thousands commas (0x441405), the rank's name (+0x2a, table 0x4a1834), Accuracy as the unit's base hit chance (0x423bca, F11.1) and Health as 100 - damage (+0x2c) x 100 / defense (0x423b46), rounded toward zero; the defense is halved while the colony is unpaid, so the shown Health falls then and can reach 0 or below. Control 15 is filled by 0x455e35 (as in 12700 and the mercenaries list) with seven lines (format 0x4aef53): Attack and Defense as numbers (0x423b25, 0x423b46, F11.1); Speed, the word at place move delay + 1 (0x423b67, the move delay being at least 0), at most 7, of the list Does Not Move, Ultra Fast, Very Fast, Fast, Fast, Slow, Very Slow, Ultra Slow (0x4a1840); Firing Rate, the word at place fire delay + 1 (0x423ba9, at least 0), at most 9, of the list Does Not Shoot, 500, 100, 50, 10, 2, 1, 0.75, 0.67, 0.5 (0x4a1860), followed by ' round/sec.' at place 1 and ' rounds/sec.' at every later place (0x455ef1-0x455f0d), so it reads '500 round/sec.' but '1 rounds/sec.'; Range, the squared range (0x423b88, at least 2) turned into steps by its square root rounded down (0x455f12-0x455f37) and written in squares of 3 steps (0x455f3b-0x455fd2): '<n>.3 squares' with one step over, '<n>.6 squares' with two (not rounded to .7), '1 square' for exactly 3 steps and '<n> squares' for other whole squares (a squared range of 50 gives 7 steps, '2.3 squares'); Move Pts., the unit table's moves (byte 16): 'Does Not Move' for 0, '1 point', else '<n> points' (0x455fd5-0x456016); Upkeep, the unit table's upkeep (byte 14): 'None' for 0, '1 credit', else '<n> credits' (0x456019-0x45605a). Since both delays are at least 0 (0x423efb-0x423f10, 0x423f50-0x423f65) and the squared range at least 2 (0x423fbc-0x423fd3, and 2 under Juggernaut, 0x423f82), 'Does Not Move' on the Speed line and 'Does Not Shoot' on the Firing Rate and Range lines never show: a warhead (fire delay -1, squared range 0) shows Ultra Fast, '500 round/sec.' and '0.3 squares', and a fortification (move delay -1) shows Ultra Fast. The template's placeholder words (for example '5 territories') are never written by the code. Advice (9) shows the message box "Oolan's Advice" with OK alone, no help place and the picture 0x481b6c, also in the tutorial (0x456784-0x456799; its text in F37.7).

<!-- table mghqw6rscwp.25087 rows mghqw6rscwp.25088 mghqw6rscwp.25123 mghqw6rscwp.25166 mghqw6rscwp.25206 mghqw6rscwp.25246 mghqw6rscwp.25277 mghqw6rscwp.25310 mghqw6rscwp.25342 mghqw6rscwp.25385 mghqw6rscwp.25418 mghqw6rscwp.25455 mghqw6rscwp.25488 mghqw6rscwp.25528 mghqw6rscwp.25563 mghqw6rscwp.25602 mghqw6rscwp.25675 mghqw6rscwp.25743 mghqw6rscwp.25839 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 74, 119, 50, 14 |  |
| 2 | button | Cancel | 129, 119, 50, 14 |  |
| 9 | button | Advice | 184, 119, 50, 14 |  |
| — | frame |  | 4, 6, 128, 108 |  |
| — | text | Name | 141, 6, 60, 8 |  |
| 10 | edit |  | 141, 15, 93, 12 |  |
| — | text | Battle Orders | 141, 33, 60, 8 |  |
| 25 | combo |  | 141, 42, 93, 76 |  |
| — | text | Mission | 141, 62, 60, 8 |  |
| 23 | combo |  | 141, 71, 93, 63 |  |
| — | text | Retreat at | 139, 95, 35, 8 |  |
| 16 | edit | 100 | 178, 94, 17, 11 |  |
| — | text | % damage. | 198, 95, 38, 8 |  |
| — | text | Type / Experience / Rank / Accuracy / Health | 8, 10, 41, 41 |  |
| 11 | text | Colonizer / 0 / Veteran / 100% / 100% | 45, 10, 83, 42 |  |
| — | text | Attack / Defense / Speed / Firing Rate / Range / Move Pts. / Upkeep | 9, 54, 41, 58 |  |
| 15 | text | 0 / 0 / Ultra Slow / 500 rounds/sec. / 2.6 squares / 5 territories / 8 credits | 69, 55, 59, 57 |  |

[mghqw6rscwp.25948] 13000 Choose Your Poison (Diplomacy: Contact Skirineen, command 310, F8, 0x4359ac; the automatic visit at 0x42b477; proc 0x45df90, commands 0x45dd65) — 229 × 178, MS Sans Serif 8 pt, 11 controls. Buttons 10–13 are all marked default in the template. Purchase Resources opens 13900, Purchase Technology opens 10250 with the black market's procedure 0x4279cc (0x45dc91: this box as parent, lParam 0) and Purchase Arms opens 12700. The init (0x45dec3) disables Purchase Technology (12) and Purchase Arms (13) unless version key 3 is 10 (0x45df28-0x45df50), which the full game always gives (Appendix .138917), so in v1.31 both work. Text 61 is the demo note, inside frame 60; the full game removes both (0x45df55-0x45df79), so the note is never seen. Every button but the one that closes the box (2) first closes the advisor video window (0x4542a7, in 0x45dd65), so the greeting or idle clip stops before the purchase dialog or the help opens, and the advisor box shows no clip until the next one (situation 0, or 3 after Advice) starts.

[mghqw6rscwp.185686] Behavior, Skirineen technology (template 10250, proc 0x4279cc; session 56): WM_ERASEBKGND 0x43b1e0, init 0x42777d, commands 0x427824, WM_CTLCOLORSTATIC 0x43b177. Init titles the box "Skirineen Technologies for Sale" and builds the offer (0x4273be); with nothing offered it shows the message box "No Technologies Are Available" ("Lately our sources have not supplied us with any new technologies. We promise that this situation will change. Please contact us again.", picture 0x481c2c) and ends the dialog with 0 (0x4277bc), which is therefore never shown, but the set-up below still runs (the description then shows offer entry 0, the technology of an earlier list or 0, and the clip's draw is made; when its movie opens, SmackOpen only prepares the clip's sound sample and loads no sound into it (SMACKW32.DLL, base 0x400000: its routines at RVA 0x4d60 and 0x5d60), and the exe decodes and draws no frame before the dialog’s set-up returns (frames only through 0x453aab); Windows then destroys the dialog before it is shown and before it takes another message (Microsoft’s EndDialog page), since BWCC32.DLL’s DialogBoxParamA hands the dialog unchanged to USER32’s DialogBoxIndirectParamA (from the Windows copy of BWCC32.DLL, RVA 0x1ac09), so no timer tick steps the clip (0x454266, 0x453aab), the dialog’s destruction closes it (0x453c2e, 0x4541c4) and the clip is neither seen nor heard; only the movie palette loaded at the open stays (0x45374c at 0x453ff9)). Then it makes the painting panel (0x43b6f0), fills list 6 with "<name> @ <price> credits" (0x42753c), describes the selection (0x427695: control 8 gets the technology's name, a blank line, the label 'ResearchCost' with no space, the technology's research cost in research points (technology record +0x1e, 0x44dd41), not the list price or the charge of Formulas 14, four blank lines, 'Leads To' and the names of the technologies in its first three leads-to places, +0x20, +0x22 and +0x24, a single space for an empty place; there is no Tech Level line, unlike the template's placeholder text) and plays the Skirineen (speaker 7) clip. The selected row comes from LB_GETCURSEL (0x42775a, −1 for none). Every notification of list 6 (a selection change, a double-click, a focus change) only redescribes (0x42799e-0x4279c0): a double-click does not buy, unlike the mercenary list (0x427daa). Buy (1) with no selection just closes; when the treasury is below the row's price it shows "Not Enough Credits" ("You do not have enough funds for this technology!\nObviously, we cannot complete this sale. A pity. Now this technology will have to be sold to someone else.", picture 0x481bec) and closes; otherwise it sends command 43 (prices and payment: rules spec Formulas 14), whose apply on the buyer's machine (0x4275ed) opens the technology's help entry and, when it is the technology being researched and some technology is left to research (0x44ddb9), Assign Research Project, while this box is still open; only after those close does it refresh the toolbar readouts and the stats bar's production and research parts (0x44c27b), close (0x427906) and drop the row (0x4274fb). Cancel closes. The template's one extra button, id 10, is labeled Advice; here, as in the research use, it opens help on the selected technology (page 3, entry tech − 1), or with no row selected the Technology topic itself (entry −1, 0x427941). The case for id 9 (help page 9, entry 1: Buying Technology, help_tree record 170, the Black Market topic's second entry) has no control in this template, so it never runs (session 85). After the help closes the Skirineen clip plays again. 0x4275c8 next to it has no caller: it sets +0xC and +0x10 of its second argument to 32 when the first is 10 or 13.

<!-- table mghqw6rscwp.26260 rows mghqw6rscwp.26261 mghqw6rscwp.26296 mghqw6rscwp.26329 mghqw6rscwp.26367 mghqw6rscwp.26407 mghqw6rscwp.26551 mghqw6rscwp.26582 mghqw6rscwp.26616 mghqw6rscwp.26651 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 43 | frame |  | 112, 5, 110, 90 |  |
| 2 | button | Done | 114, 156, 50, 14 |  |
| 9 | button | Advice | 170, 156, 50, 14 |  |
| 10–13 | default button | Purchase Resources..., Purchase Information..., Purchase Technology..., Purchase Arms... | 120, y 11/30/50/71, 92, 15 |  |
| 99 | frame |  | 7, 5, 95, 166 |  |
| 5 | text | Text | 10, 9, 88, 159 |  |
| 60 | frame |  | 113, 100, 109, 51 |  |
| 61 | text | SPECIAL NOTE: / To use all of the features of the black market, you must play with a non-demo CD in your CD-ROM drive. | 117, 104, 101, 44 |  |

[mghqw6rscwp.26803] 13050 Trading Materials (black-market resource purchase and sale 0x42697a, proc 0x426f99) — 197 × 125, MS Sans Serif 8 pt, 10 controls.

<!-- table mghqw6rscwp.26930 rows mghqw6rscwp.26931 mghqw6rscwp.26966 mghqw6rscwp.26997 mghqw6rscwp.27050 mghqw6rscwp.27093 mghqw6rscwp.27133 mghqw6rscwp.27197 mghqw6rscwp.27235 mghqw6rscwp.27274 mghqw6rscwp.27305 mghqw6rscwp.27385 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 50, 8, 139, 91 |  |
| 7 | owner-drawn | (picture) | 10, 8, 33, 28 | disabled |
| 1 | default button | OK | 86, 106, 50, 14 |  |
| 2 | button | Cancel | 139, 106, 50, 14 |  |
| 8 | text | How much Food do you wish to buy? | 55, 13, 130, 20 |  |
| 53 | owner-drawn |  | 77, 37, 17, 15 |  |
| 63 | owner-drawn |  | 143, 37, 17, 15 |  |
| 10 | edit |  | 97, 38, 43, 14 |  |
| — | text | Price per unit: / Your Stockpile: / / Total Cost: | 56, 58, 62, 37 |  |
| 80 | text |  | 120, 58, 51, 37 |  |

[mghqw6rscwp.75423] Behavior (0x426f99; init 0x426cb1, commands 0x426de8, draw 0x426f31): opened by a Buy (53–62) or Sell (63–72) button of Black Market Resources 13900 with that button's id; any other id closes it with 0. The title is "Purchasing <resource>" or "Selling <resource>" and text 8 "How much <resource> are you willing to buy?" or "… do you feel you can sell?". The amount edit (10) starts at 0, selected and focused. Text 80 shows the unit price (purchase or sale price), the stock in the working copy and the total cost or gain (0x426c33). The arrows 53 and 63 (owner-drawn with 0x43ade8, 53 from 0x4844ac and 63 from 0x4844bc) step the amount by 1 and cut it to what the trade allows (0x4267b6, the rules spec's Skirineen prices); typing updates the total but leaves the typed number. OK returns the typed number, which 13900 cuts again; Cancel returns 0. Control 7 shows frame 15 of table 0x481adc (0x481bcc).

[mghqw6rscwp.27417] 13400 Statistics (Reports: Empire Stats Report, command 802, F3, 0x435959; proc 0x458d61; F37.9) — 308 × 196, MS Sans Serif 8 pt, 16 controls. The race check boxes are spelled as stored (ChCht, Humans, Re'lu).

<!-- table mghqw6rscwp.27627 rows mghqw6rscwp.27628 mghqw6rscwp.27663 mghqw6rscwp.27694 mghqw6rscwp.27726 mghqw6rscwp.27770 mghqw6rscwp.27810 mghqw6rscwp.27912 mghqw6rscwp.28010 mghqw6rscwp.28061 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 215, 6, 86, 90 |  |
| — | frame |  | 215, 99, 86, 65 |  |
| 1 | default button | OK | 197, 174, 50, 14 |  |
| 9 | button | Advice | 251, 174, 50, 14 |  |
| 10–16 | check box | ChCht, Cyth, Humans, Maug, Re'lu, Tarth, Uva Mosk | 220, 10 + 12n, 49, 12 | n = 0–6 |
| 18–20 | check box | View Territories, View Buildings, View Units | 220, 107 + 13n, 76, 12 | n = 0–2 |
| 22 | check box | View Research | 220, 146, 76, 12 |  |
| 6 | list |  | 8, 7, 199, 157 |  |

[mghqw6rscwp.116882] Behavior, list entries (draw item 0x4586fe; the tree is built by 0x45803b, rules spec F23.6). Each entry is drawn with a 40 by 40 icon (0x43a978) and its text to the right; building, materials, technology, research and unit entries first move the item's left edge 40 pixels right (0x4589b7, 0x458a88, 0x458b62, 0x458c79, 0x458d1b), so their fill, icon and text start 40 pixels in, under the colony and territory entries, which are not moved; the entry's item data holds a kind bit and its numbers:

[mghqw6rscwp.117112] - 0x80000000 colony (low byte = player): icon group 001 frame 63 + race (the race portraits, list 0x4848cc); text "<race> commander\nCities Built: n" (0x4a14ac, count 0x57e854). With the debug see-all switch 0x4d1d14 on, for a player with +0x1 set the text becomes "<race>, n Cr. <research> Tax:n" (0x4a14b0: credits +0xc, technology +0x3a, +0xb).

[mghqw6rscwp.117459] - 0x40000000 territory (low byte): the owner's race portrait (frame 63 + race), or the record 0x48401c when unowned; text "<name> n/n Pop. n Morale" (0x4a14b4: population +0x30, 0x43f788) and a bar drawn by 0x45866a from the territory's morale split (0x440114): 40 pixels in from the item's left and 12 down, the owner race's colonist picture (record 0x479878 + 12 × race, frame 0) once per happy colonist, then frame 13 once per unhappy one, each the picture's width right of the last (0x43a978, last argument 0x40); nothing when the owner is −1 (session 64).

[mghqw6rscwp.117720] - 0x20000000 building: icon from group 001 (list 0x4844dc, 0x4589ac-0x4589b1) by building table byte 6 (+ race as in U10.4). At a seen level of 4 the building now on the square gives the type, race (building +6) and workers, so an unfinished building shows its own icon and name; below 4 the copy kept at the last step 7 gives them (square +0x1a type, +0x19 race), and a square whose remembered labor (+0x1b) is not 0 shows frame 71 with the text "Construction Site" (0x45893d-0x458980); a Native Shrine has icon 70. The row's left edge is moved 40 pixels (0x4589b7) before the icon and text are drawn; after them the row also gets colonist figures from 0x45866a (0x4589e7-0x4589f5): for the territory owner's race (territory +0x20; none when the territory has no owner), one frame-0 figure of group 086 + race per worker of the building (seen level 4: building +0x18, else the seen copy's square +0x1d) and no unhappy ones, starting another 40 pixels in, so 80 from the row's left edge, and 12 pixels down.

[mghqw6rscwp.117882] - 0x08000000 two materials of a territory, a kind no entry ever has: the fill 0x45803b sets only the colony, research, technology, territory, unit and building kinds, so this row is never drawn. As coded, bits 8 to 15 give both the territory and the first material, and the low byte the second (0x458a0b-0x458a2f): for each, an icon from list 0x48276c by table 0x4af020 (materials 1–10 → 2, 1, 0, 9, 7, 4, 3, 5, 8, 6) and "Stock :n\nProduction:+n" (0x4a14bc: stock +0x3a, production from the colony summary 0x43f3b8 into 0x57eba8); the second sits halfway across the row when present.

[mghqw6rscwp.118248] - 0x04000000 technologies (byte 1, and the low byte when non-zero): their names, one per line; icon 0x483fcc (frame 0 of the small event pictures, the frame list after group 017, U10.1).

[mghqw6rscwp.118377] - 0x02000000 a colony's research (low byte = that colony's current technology, player +0x3a, 0x45811f-0x45812e; listed for the local colony only, or for every listed colony with the see-all switch 0x4d1d14, 0x4580ed; the turns are always worked out for the local colony's own project, 0x458b7f-0x458ba1): "Current Project: <technology>\nETA: <turns>" (0x4a14c8; ETA from 0x44dd4f: "1 turn", "n turns", "Never" at 0; "No Project" when negative); icon 0x483fcc.

[mghqw6rscwp.118573] - 0x10000000 unit (low word = unit id, 0x4454cd): icon 0x430b24(owner, type); own unit: "<name>\t<experience>\n<mission>\t<battle order>" (names from 0x4a1834 by +0x2a, 0x4aec58 by +0x25, 0x4aeca8 by +0x24); another colony's unit: name and experience only.

[mghqw6rscwp.118829] - An entry with item +0x8 = −1 draws nothing.

[mghqw6rscwp.28091] 13600 Send Message (Diplomacy: Send Message, command 804, F6, 0x43597b; proc 0x45d1d0; F37.9) — 329 × 186, MS Sans Serif 8 pt, 24 controls.

<!-- table mghqw6rscwp.28231 rows mghqw6rscwp.28232 mghqw6rscwp.28267 mghqw6rscwp.28300 mghqw6rscwp.28334 mghqw6rscwp.28374 mghqw6rscwp.28410 mghqw6rscwp.28463 mghqw6rscwp.28509 mghqw6rscwp.28549 mghqw6rscwp.28589 mghqw6rscwp.28625 mghqw6rscwp.28755 mghqw6rscwp.28785 mghqw6rscwp.28884 mghqw6rscwp.28929 mghqw6rscwp.28969 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 58, 10, 129, 147 |  |
| — | frame |  | 195, 10, 125, 146 |  |
| — | text | Message Type | 65, 6, 52, 8 |  |
| — | text | Send To | 198, 6, 33, 8 |  |
| 7 | owner-drawn | (picture) | 8, 10, 48, 45 | disabled |
| 1 | default button | Send | 134, 166, 50, 14 |  |
| 2 | button | Cancel | 188, 166, 50, 14 |  |
| 9 | button | Advice | 242, 166, 50, 14 |  |
| — | BorShade |  | 198, 130, 119, 1 |  |
| 10–14 | radio | Random Insult, Random Threat, Random Brag, Random Complaint, Custom (you type it) | 66, 19 + 15n, 119, 12 | n = 0–4 |
| 8 | edit |  | 66, 96, 82, 55 |  |
| 15–20 | check box | Opp. 1, Opp. 2, Opp. 3, Opp. 4, Opp. 5, Opp. 6 | 199, 19 + 13n, 88, 12 | n = 0–5 |
| 23 | button | Select All | 200, 107, 55, 14 |  |
| 22 | button | Clear | 260, 107, 55, 14 |  |
| 21 | check box | View Sent Messages | 199, 138, 119, 12 |  |

[mghqw6rscwp.167458] Behavior (session 53): init 0x45cfc0 restores the last choices kept in the local colony record, the recipients mask (+0x38 → 0x47fb74) and the message type (+0x39); it ticks the type radio (0x45ce94: one of 10–14, only when the type changes, 0x4af3a8), names and ticks the recipient boxes (0x45cef6: boxes 15–20 take, in player-number order, the race names of the players other than the local one whose player type, +0x1, is not 0, each ticked when that player's bit is in the mask, and the boxes left over are destroyed, so only as many boxes as opponents show), limits edit 8 to 59 characters, fills it with the text buffer 0x4a1908, which holds "Type custom messages here." until a Send with Custom copies the edit's text into it (0x45d0af-0x45d0bb), so the next opening shows the last custom text sent (an empty edit after an empty Send), and a Send with Custom and an untouched edit sends "Type custom messages here." itself; then it places the box centered across, with a third of the free height above it (0x441339). Commands 0x45d02e (rules spec F37.9): the switch reads only the control id, so every notification of edit 8 (when it is clicked or tabbed into, typed in or left) ticks Custom (0x45d160).

[mghqw6rscwp.29026] 13700 Global Production (command 351, 0x43366e, which nothing sends, so the dialog never opens in play, U3; proc 0x45db21; F37.9) — 290 × 214, MS Sans Serif 8 pt, 46 controls. Owner-drawn controls 10–15 are the building pictures and 20–34 the bars (template text "B"). Trade is listed twice in the left column, as stored.

<!-- table mghqw6rscwp.29288 rows mghqw6rscwp.29289 mghqw6rscwp.29324 mghqw6rscwp.29368 mghqw6rscwp.29408 mghqw6rscwp.29448 mghqw6rscwp.29481 mghqw6rscwp.29511 mghqw6rscwp.29543 mghqw6rscwp.29574 mghqw6rscwp.29607 mghqw6rscwp.29638 mghqw6rscwp.29670 mghqw6rscwp.29797 mghqw6rscwp.29881 mghqw6rscwp.29924 mghqw6rscwp.29963 mghqw6rscwp.30024 mghqw6rscwp.30063 mghqw6rscwp.30103 mghqw6rscwp.30199 mghqw6rscwp.30261 mghqw6rscwp.30302 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 120, 191, 50, 14 |  |
| 2 | button | Cancel | 175, 190, 50, 14 |  |
| 9 | button | Advice | 230, 189, 50, 14 |  |
| — | frame |  | 147, 96, 134, 40 |  |
| — | frame |  | 5, 6, 134, 40 |  |
| — | frame |  | 147, 6, 134, 40 |  |
| — | frame |  | 5, 51, 134, 40 |  |
| — | frame |  | 147, 51, 134, 40 |  |
| — | frame |  | 5, 96, 134, 40 |  |
| — | frame |  | 5, 142, 134, 40 |  |
| — | text | Food, Wood, Culture, Trade, Iron, Endurium, Trade, Steel, Triidium | 55, y 15/27/60/73/106/118/146/157/170, 40, 10 |  |
| — | text | Energy, Anti Matter, Research, Electronics | 197, y 15/27/60/73, 40, 10 |  |
| — | text | Build Units | 158, 104, 40, 10 |  |
| — | text | Upgrade | 158, 119, 40, 10 |  |
| 10–13 | owner-drawn | B, B, B, B | 9, y 9/54/99/145, 45, 34 |  |
| 14 | owner-drawn | B | 150, 9, 45, 34 |  |
| 15 | owner-drawn | B | 150, 54, 45, 34 |  |
| 20–28 | owner-drawn | B, B, B, B, B, B, B, B, B | 99, y 15/27/60/73/106/121/146/158/170, 35, 8 |  |
| 29–32 | owner-drawn | B, B, B, B | 240, y 15/27/60/73, 37, 8 |  |
| 33 | owner-drawn | B | 212, 102, 64, 10 |  |
| 34 | owner-drawn | B | 212, 118, 64, 10 |  |

[mghqw6rscwp.170293] Bars and buttons (session 54): OK and Cancel close the box with 1 or 2 (0x45da70); no other command is handled. Each bar is subclassed (0x45d8fc): paint 0x45d7d8 draws the value held in the control's user data as a dark blue (0x800000) bar to that percentage with a blank label (text " ", 0x4af41c; 0x43a79a); a value of −1 draws a full gray (0x808080) bar. A click sets the value to x × 100 / (width − 1), at most 100 (0x45d855); a gray bar (−1) ignores clicks and drags (0x45d86a).

[mghqw6rscwp.30343] 13900 Black Market Resources (the black market's Purchase Resources, 0x45dc4f, proc 0x426b88) — 288 × 233, MS Sans Serif 8 pt, 64 controls. Ten resource panels in two columns.

<!-- table mghqw6rscwp.30519 rows mghqw6rscwp.30520 mghqw6rscwp.30555 mghqw6rscwp.30599 mghqw6rscwp.30639 mghqw6rscwp.30679 mghqw6rscwp.30725 mghqw6rscwp.30880 mghqw6rscwp.30911 mghqw6rscwp.31133 mghqw6rscwp.31191 mghqw6rscwp.31266 mghqw6rscwp.31305 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 127, 216, 50, 14 |  |
| 2 | button | Cancel | 180, 216, 50, 14 |  |
| 9 | button | Advice | 233, 216, 50, 14 |  |
| 34 | text | Treasury: 0 cr. | 40, 5, 173, 11 |  |
| — | panel × 10 |  | origins (first control) 6, 21; 6, 59; 6, 98; 6, 137; 6, 177; 146, 21; 146, 59; 146, 98; 146, 137; 146, 177 | 6 controls each, rows below |
| — | frame |  | 6, 21, 136, 34 |  |
| — | text | Food, Energy, Wood, Iron, Steel, Endurium, Triidium, Electronics, Anti-Matter, Art | x, y 11, 17; 9, 55; 9, 94; 9, 133; 9, 173; 149, 17; 149, 55; 149, 94; 149, 133; 149, 173, w 29/29/26/21/24/36/32/42/42/24, 8 |  |
| 38–47 | owner-drawn | (picture) | 12, 28, 21, 20 | disabled |
| 80–89 | text | Buy Price: 1 / Sell Price: 3 / Stock: 512 | 36, 26, 62, 26 |  |
| 53–62 | button | Buy | 99, 24, 40, 13 |  |
| 63–72 | button | Sell | 99, 39, 40, 13 |  |

[mghqw6rscwp.76292] Behavior (0x426b88; init 0x42670a, commands 0x42697a): for the current territory only, and only the colony's own (else Oolan's refusal; Skirineen prices in the rules spec). The dialog works on a copy of the credits and the territory's ten stocks (0x4bf724). Text 34 reads "Your Treasury: n cr." and texts 80–89 "Sell For : n / Buy For : n / Stock : n" (sale price, purchase price, stock in the copy; 0x4266b9). Icons 38–47 are drawn from the icon table 0x48276c, frames 2, 1, 0, 9, 7, 4, 3, 5, 8, 6 in control order (0x4af024). Buy opens Trading Materials 13050, refused when one unit costs more than the credits left ("You do not have enough money to buy these resources."); Sell opens it too, refused when the copy's stock is 0. After either, the copy, its row and the treasury line update. OK sends command 41 for every sale, then every purchase, and refreshes the toolbar readouts and the stats bar's production and research parts (0x44c27b); Cancel drops the copy. Advice opens help topic 9, entry 0 (Black Market: Buying/Selling Resources).

[mghqw6rscwp.31345] 14100 Transfer Materials (resource drop on a territory 0x434904, R6 and R7; proc 0x44ff1b) — 199 × 139, MS Sans Serif 8 pt, 12 controls. The texts are template placeholders.

<!-- table mghqw6rscwp.31519 rows mghqw6rscwp.31520 mghqw6rscwp.31555 mghqw6rscwp.31636 mghqw6rscwp.31668 mghqw6rscwp.31711 mghqw6rscwp.31750 mghqw6rscwp.31790 mghqw6rscwp.31854 mghqw6rscwp.31886 mghqw6rscwp.31928 mghqw6rscwp.31960 mghqw6rscwp.32000 mghqw6rscwp.32036 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 8 | text | Transferring FOOD from Territory #3 to Territory #7 | 51, 8, 137, 27 |  |
| — | frame |  | 10, 36, 179, 73 |  |
| 1 | default button | OK | 31, 118, 50, 14 |  |
| 2 | button | Cancel | 85, 118, 50, 14 |  |
| 9 | button | Advice | 139, 118, 50, 14 |  |
| — | text | How much do you wish to transfer? | 16, 46, 123, 15 |  |
| 10 | edit |  | 143, 45, 33, 12 |  |
| 15 | text | Asking Price | 45, 71, 94, 8 |  |
| 11 | edit |  | 143, 69, 33, 12 |  |
| — | text | Total Cost: | 86, 91, 53, 8 |  |
| 12 | text | 3000 | 143, 91, 33, 12 |  |
| 7 | owner-drawn | (picture) | 10, 6, 33, 28 | disabled |

[mghqw6rscwp.77280] Behavior (0x44ff1b; init 0x44fd5f, commands 0x44fc4d; rules R7): opened by dropping a stockpile on another territory (0x434904). Between two of the colony's territories it is "Transferring Materials": text 8 "Transferring <resource> from <territory> to <territory>.", the per-unit shipping price is used and the price edit (11) and its label (15) are removed. Toward another colony it is "Selling Materials": "Offering to sell some of our <resource> in <territory> to the <race>." with "Sale price offered:" and an editable price, which starts at 1 (0x44fedd). The amount edit (10) starts at 0, focused, with its text selected so that typing replaces it (0x44fefd, in both forms); any change to 10 or 11 recomputes Total Cost (12, 0x44fbec): amount × shipping per unit (0x57e494) when the two territories have the same owner, else amount × (price + shipping per unit), the buyer's payment of R7; the edits are read and the total shown as unsigned numbers (0x44fbfe, 0x44fc2a, 0x44fc3f) and the product is kept to its lower 32 bits, so a total above 4,294,967,295 shows wrapped. OK applies R7's limits (amount cut to the stock, price above 200 asked about); Cancel closes. Advice shows an Oolan's Advice box (text 0x4a1818, picture frame 9, 0x481b6c). Control 7 shows frame 14 of table 0x481adc (0x481bbc).

[mghqw6rscwp.385494] Drop messages (0x434904; rules R6, R7). A drop on a neutral territory or on one never seen shows a message box titled "Oolan's Advice" with "You can only ship resources to territories that another colony owns." (picture 0x481bbc, OK). After an offer the seller is shown one of three boxes, all titled "Trade Completed!" (0x4a15ac), the refusal included, each with picture 0x481bec and OK: declined, "This colony felt that your offer would cost too much.  They refuse to trade with you." (0x434b12); accepted and sold, "Your offer is accepted with enthusiasm.  More money is yours!" (0x434ad5); accepted but the sale moved nothing, "They like your offer.  Unfortunately, they do not have enough money to pay your price." (0x434af1). A withdrawn offer (result 3) shows no box, and neither does a move between two of the colony's own territories, also when it is refused (R6).

[mghqw6rscwp.32089] 14200 Budget Allocation (command 352, 0x43362a, which nothing sends, so the dialog never opens in play, U3; proc 0x45b705, which does nothing with the settings, F37.9) — 302 × 222, MS Sans Serif 8 pt, 40 controls. Six minister panels in two columns.

<!-- table mghqw6rscwp.32279 rows mghqw6rscwp.32280 mghqw6rscwp.32315 mghqw6rscwp.32345 mghqw6rscwp.32377 mghqw6rscwp.32408 mghqw6rscwp.32441 mghqw6rscwp.32473 mghqw6rscwp.32507 mghqw6rscwp.32560 mghqw6rscwp.32604 mghqw6rscwp.32644 mghqw6rscwp.32684 mghqw6rscwp.32807 mghqw6rscwp.32881 mghqw6rscwp.32971 mghqw6rscwp.33068 mghqw6rscwp.33275 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 9, 6, 139, 60 |  |
| — | frame |  | 153, 6, 139, 60 |  |
| — | frame |  | 9, 69, 139, 60 |  |
| — | frame |  | 153, 69, 139, 60 |  |
| — | frame |  | 9, 133, 139, 60 |  |
| — | frame |  | 153, 133, 139, 60 |  |
| 22 | check box | Enable Ministers | 11, 198, 72, 12 |  |
| 1 | default button | OK | 122, 201, 50, 14 |  |
| 2 | button | Cancel | 182, 201, 50, 14 |  |
| 9 | button | Advice | 242, 201, 50, 14 |  |
| — | panel × 6 |  | origins (first control) 20, 11; 20, 74; 20, 138; 164, 11; 164, 74; 164, 138 | 5 controls each, rows below |
| 10–15 | owner-drawn | (picture; texts "" then "Button") | 20, 11, 34, 33 |  |
| — | text | Allocations | x, y 68, 12; 67, 75; 68, 140; 212, 12; 213, 74; 213, 139, 72, 9 |  |
| 38–43 | owner-drawn | Button | x, y 64, 22; 63, 85; 64, 150; 208, 22; 209, 84; 209, 149, 78, 11 |  |
| — | text | Minister of Labor, Minister of Commerce, Minister of Government, Minister of War, Minister of Defense, Minister of Technology | x, y 15, 46; 15, 109; 15, 174; 159, 46; 159, 109; 159, 173, 45, 18 |  |
| — | text | Responsible for building a large, happy work force., Responsible for producing and distributing resources., Responsible for building City Centers., Responsible for taking territory and waging offensive war., Responsible for defending our territories., Responsible for generating research. | x, y 61, 37; 60, 100; 61, 164; 206, 37; 206, 99; 206, 164, 82, 26 |  |

#### [mghqw6rscwp.33644] U6.4 Options dialogs

[mghqw6rscwp.33665] 13100 Personal Settings (File: Personal Settings, command 150, Ctrl+O, 0x435a47; proc 0x45d73c; F37.10) — 309 × 181, MS Sans Serif 8 pt, 28 controls. Owner-drawn 30 and 29 are the Volume readouts beside Sound Effects On and Background Music On (template text "30", never drawn: each readout's own window procedure (0x45d30b) paints it as a percent bar (0x43a79a) over its client area, navy (0x800000) to the stored volume times 100 / 127 percent, labeled "n%" (format 0x4af3ac; F37.10); 29 shows the music volume 0x47fb3c, 30 the sound volume 0x47fb40).

[mghqw6rscwp.220753] The init code also ticks a control 18 from the cell 0x57f62c (0x45d4b1), and the command code has a case for id 18; the template has no control 18 (session 84).

<!-- table mghqw6rscwp.33931 rows mghqw6rscwp.33932 mghqw6rscwp.33967 mghqw6rscwp.34003 mghqw6rscwp.34038 mghqw6rscwp.34074 mghqw6rscwp.34110 mghqw6rscwp.34146 mghqw6rscwp.34187 mghqw6rscwp.34228 mghqw6rscwp.34302 mghqw6rscwp.34394 mghqw6rscwp.34473 mghqw6rscwp.34526 mghqw6rscwp.34582 mghqw6rscwp.34636 mghqw6rscwp.34691 mghqw6rscwp.34774 mghqw6rscwp.34854 mghqw6rscwp.34945 mghqw6rscwp.35003 mghqw6rscwp.35047 mghqw6rscwp.35087 mghqw6rscwp.35127 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | BorShade |  | 101, 109, 198, 1 |  |
| — | BorShade |  | 102, 52, 197, 1 |  |
| — | BorShade |  | 101, 129, 198, 1 |  |
| — | text | Volume | 186, 21, 36, 9 |  |
| — | text | Volume | 186, 36, 37, 9 |  |
| 30 | owner-drawn | 30 | 222, 19, 77, 12 |  |
| 29 | owner-drawn | 30 | 222, 35, 77, 12 |  |
| — | group box + text | Settlement Detail | 10, 74, 76, 77 | label at 14, 74 |
| 24–28 | radio | No Detail, Really Low, Low, Medium, High | 18, y 85/97/109/121/132, 48, 12 |  |
| — | group box + text | Audio/Video Options | 98, 10, 204, 140 | label at 102, 10 |
| 11 | check box | Sound Effects On | 103, 19, 81, 12 |  |
| 12 | check box | Background Music On | 103, 35, 81, 12 |  |
| 13 | check box | Video Playback On | 103, 56, 75, 12 |  |
| 14 | check box | Video Subtitles On | 103, 68, 74, 12 |  |
| 16 | check box | Use Enlarged Talking Heads on Hi-Res displays | 103, 81, 168, 12 |  |
| 17 | check box | Use Large Cinematics (4x or faster CD-ROM) | 103, 94, 197, 12 |  |
| 19 | check box | Force Small Sprites (don't load building animations) | 103, 113, 196, 12 |  |
| 15 | check box | Balloon Help Enabled | 103, 132, 87, 12 |  |
| 1 | default button | OK | 143, 158, 50, 14 |  |
| 2 | button | Cancel | 197, 158, 50, 14 |  |
| 9 | button | Advice | 251, 158, 50, 14 |  |
| 7 | owner-drawn | (picture: frame 9 of the 64 x 64 table 0x481adc, record 0x481b6c, drawn by 0x45d71a at 0x45d728) | 11, 7, 74, 61 | disabled |

[mghqw6rscwp.35180] 14500 Message Viewing Options (command 151, Ctrl+F, 0x4373ba; proc 0x4372a5) — 275 × 189, MS Sans Serif 8 pt, 19 controls. Each event type is a three-state box; text 8 explains the states.

[mghqw6rscwp.219642] Boxes and entries (session 84): at opening the loop at 0x4372f3 sets ids 10–25 from the 16 entries at 0x47fafc; the template has the boxes 10–23 and the command code handles ids 10–23, so the last two entries have no box.

<!-- table mghqw6rscwp.35369 rows mghqw6rscwp.35370 mghqw6rscwp.35405 mghqw6rscwp.35436 mghqw6rscwp.35468 mghqw6rscwp.35632 mghqw6rscwp.35676 mghqw6rscwp.35716 mghqw6rscwp.35960 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 5, 6, 264, 115 |  |
| — | frame |  | 5, 128, 264, 31 |  |
| 8 | text | CHECKED means log the event and show it to me. / GRAY means log it, but don't show me. / UNCHECKED means ignore the event completely. | 9, 131, 257, 27 |  |
| 1 | default button | OK | 164, 166, 50, 14 |  |
| 2 | button | Cancel | 219, 166, 50, 14 |  |
| 10–13, 23, 15, 17 | 3-state box | Combat Results, Technology Results, Special Events, Building Completions, Energy Shortage Warnings, Unit Mission Updates, New Turn Announcement | 10, y 12/27/42/57/72/87/103, 117, 12 | left column, in this order |
| 18–22, 14, 16 | 3-state box | Morale Warnings, Empty Queue Warnings, Spy Mission Results, New Settlement Built, Population Warnings, Unit Completions, Transportation Records | 131, y 12/27/42/57/72/87/103, 133, 12 | right column, in this order |

[mghqw6rscwp.36202] 18000 Game Options (Reports: View Game Options, command 813, 0x4335d1; proc 0x433420; F37.11) — 237 × 141, MS Sans Serif 8 pt, 5 controls. The labels are one text with tab stops ([tab] in the table marks each tab character, session 85); text 8 holds the values.

<!-- table mghqw6rscwp.36406 rows mghqw6rscwp.36407 mghqw6rscwp.36442 mghqw6rscwp.36474 mghqw6rscwp.36505 mghqw6rscwp.36549 mghqw6rscwp.36601 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 56, 8, 175, 105 |  |
| 8 | text |  | 154, 14, 72, 94 |  |
| 1 | default button | OK | 181, 120, 50, 14 |  |
| 7 | owner-drawn | (picture) | 7, 8, 43, 40 | disabled |
| — | text | Cities required to win[tab]: / / Racial Abilities[tab][tab]: / Human players[tab][tab]: / Computer players[tab]: / AI skill level[tab][tab]: / / Fast Production[tab][tab]: / Random Events[tab][tab]: / Last player limit[tab][tab]: / Turn time limit[tab][tab]: | 64, 13, 87, 93 |  |

[mghqw6rscwp.36811] 18200 Custom Difficulty Settings (Custom in 9000, 0x4597d8; proc 0x459008; F33.4) — 310 × 122, MS Sans Serif 8 pt, 15 controls.

[mghqw6rscwp.219332] Check boxes and flags (session 84): at opening the loop at 0x459059 ticks ids 10–22 from the 13 bits of 0x47fb5c (bit n → id 10 + n), and the command code toggles bit id − 10 for ids 10–21. The template has only the boxes 13 and 15–21, so bits 0, 1, 2, 4 and 12 have no box and this dialog cannot change them.

<!-- table mghqw6rscwp.36939 rows mghqw6rscwp.36940 mghqw6rscwp.36975 mghqw6rscwp.37005 mghqw6rscwp.37037 mghqw6rscwp.37081 mghqw6rscwp.37121 mghqw6rscwp.37161 mghqw6rscwp.37223 mghqw6rscwp.37275 mghqw6rscwp.37445 mghqw6rscwp.37508 mghqw6rscwp.37549 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 8, 8, 126, 85 |  |
| — | frame |  | 140, 8, 162, 85 |  |
| 1 | default button | OK | 147, 100, 50, 14 |  |
| 2 | button | Cancel | 200, 100, 50, 14 |  |
| 9 | button | Advice | 253, 100, 50, 14 |  |
| 15 | check box | AI doesn't research techs | 13, 12, 117, 12 |  |
| 13 | check box | -20% production | 13, 25, 116, 12 |  |
| 17–21 | check box | Extra Starting Resources, +20% production, Start with extra people, Have Orbital Surveillance, Start with Technology | 147, 12 + 13n, 152, 12 | n = 0–4 |
| 16 | check box | Computers Ally vs. Humans | 147, 77, 152, 12 |  |
| — | text | Disadvantages | 11, 4, 54, 8 |  |
| — | text | Advantages | 143, 4, 45, 8 |  |

[mghqw6rscwp.37588] 18300 Territory Morale (View Territory Morale button 0x433884, proc 0x4336f6; F37.9) — 172 × 128, MS Sans Serif 8 pt, 7 controls.

<!-- table mghqw6rscwp.37718 rows mghqw6rscwp.37719 mghqw6rscwp.37754 mghqw6rscwp.37785 mghqw6rscwp.37837 mghqw6rscwp.37880 mghqw6rscwp.37920 mghqw6rscwp.37954 mghqw6rscwp.38126 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 55, 7, 108, 95 |  |
| 7 | owner-drawn | (picture) | 7, 8, 42, 36 | disabled |
| 1 | default button | OK | 60, 107, 50, 14 |  |
| 9 | button | Advice | 113, 107, 50, 14 |  |
| 8 | text | 100 | 134, 11, 22, 76 |  |
| — | text | Morale is currently: / Morale will become: / / MODIFIERS / Over population: / Starvation: / Taxation: / Military Presence: / Culture and Art: | 60, 11, 76, 76 |  |
| 10 | text |  | 78, 88, 66, 9 |  |

#### [mghqw6rscwp.38156] U6.5 Network dialogs

[mghqw6rscwp.38177] 8975 Multi-Player Setup (setup state 4, 0x43d43f; proc 0x45b0fc; F29.3) — 232 × 136, MS Sans Serif 8 pt, 16 controls. The Master Options box has its own label text rather than a caption.

<!-- table mghqw6rscwp.38364 rows mghqw6rscwp.38365 mghqw6rscwp.38400 mghqw6rscwp.38443 mghqw6rscwp.38483 mghqw6rscwp.38526 mghqw6rscwp.38573 mghqw6rscwp.38615 mghqw6rscwp.38661 mghqw6rscwp.38714 mghqw6rscwp.38767 mghqw6rscwp.38816 mghqw6rscwp.38869 mghqw6rscwp.38947 mghqw6rscwp.38983 mghqw6rscwp.39026 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 62, 116, 50, 14 |  |
| 2 | button | Cancel | 117, 116, 50, 14 |  |
| 9 | button | Advice... | 174, 116, 50, 14 |  |
| 11 | radio | Start New Game | 116, 19, 87, 12 |  |
| 12 | radio | Join Game | 116, 32, 87, 12 |  |
| 13 | radio | Network (LAN) | 117, 70, 74, 12 |  |
| 14 | radio | Modem / Serial Link | 117, 84, 102, 12 |  |
| 16 | button | Play on Mplayer (TM) | 11, 68, 87, 16 |  |
| 15 | button | Play on TEN (TM) | 11, 87, 87, 16 |  |
| 7 | owner-drawn | (picture) | 15, 9, 49, 43 | disabled |
| — | group box + text | Type of Connection | 111, 57, 112, 49 | label at 115, 57 |
| — | group box |  | 111, 6, 111, 44 |  |
| — | text | Master Options | 117, 7, 54, 8 |  |
| — | group box + text | Internet Play | 5, 57, 97, 49 | label at 11, 57 |

[mghqw6rscwp.68769] Behavior (0x45b0fc): Play on TEN (15) and Play on Mplayer (16) are disabled when the dialog's own GetVersionExA call (OSVERSIONINFO on the stack at ebp-0x94, platform id at ebp-0x84; 0x45b15e-0x45b194) reports platform 0 (Win32s) or 2 (Windows NT family); this test never reads the patched platform cell 0x4d1c8c, so on Windows NT-family systems the two buttons are disabled. Elsewhere in this exe (GOG) the platform is always 1: right after GetVersionExA the version routine 0x4303ce stores 1 in the platform id 0x4d1c8c (11 bytes at 0x4303e4: the store and four no-ops), so DLNET.DLL is always the network library (never DLNETNT.DLL) and the platform 0 and 2 branches of the WAIL32 and Smacker loaders are never taken. The platform 0 name 'Windows 3.1 and Win32s' (0x47a38e) is left without a reader (session 78). The 11 bytes were changed after the program was linked: the relocation table still lists the address 0x4303eb inside them, whose dword now reads 0x90909090 (the no-ops), so the replaced code held an address there, which fits a test of platform 0 that loads 0x47a38e like the two tests that follow (0x4303ef); the no-CD and display changes of this exe left such entries too (0x440794, 0x4407ff, 0x440812, 0x440837, 0x440845, 0x440c2f, 0x440c33, 0x440c96, 0x440ca2, 0x442ec5), and none of the changed bytes has an entry of its own. Who made the change is in no file of the game folder: the 1.31 patch notes (PATCHME.TXT) list DLNETNT.DLL among the patch’s files, which this change keeps from ever loading (0x44755d), and say that CTL3D32.DLL is no longer loaded under Windows 95, which the test at 0x4409e5 does without the change (session 184). On opening, the connection type is reset to Network (LAN) (0x47fab0 = 0), Master Options shows the last choice (0x47faac, Start New Game or Join Game) and the box is placed centered across, with a third of the free height above it (0x441339); owner-drawn control 7 shows frame 3 of table 0x481adc (0x481b0c). The radios set 0x47faac and 0x47fab0 at once. OK and Cancel close with their ids and setup goes on as in F29.3. Advice... shows an "Oolan's Advice" box (text 0x4a6d7c: what the choices mean, and that TEN and Mplayer charge for their service). Play on Mplayer runs MPCHECK.EXE: when it starts, 0x47fa74 = 1 and the dialog closes with 16 (setup quits); when it cannot, an "Mplayer Launch Error" box asks for MPCHECK.EXE in the Deadlock folder. Play on TEN calls DLNET's TenButton("TEN\setup.exe") and the dialog stays open; its error codes show a "Play on TEN" box: −1 Windows 95 needed, −2 and −4 bad or missing tengame.ini, −3 bad ten.ini, −5 TEN installer not found. Launched with PLAYONTEN, setup state 4 skips the dialog, sends the proc the TEN button's command directly (0x43d451) and returns to the start menu state, which with PLAYONTEN returns to state 4 without opening the start menu (U1.2).

[mghqw6rscwp.357012] Message box pictures of Multi-Player Setup (0x45b0fc): Advice... shows frame 3 of the 64 x 64 table 0x481adc (0x481b0c, 0x45b298); the Mplayer Launch Error box (0x45b342) and the Play on TEN error boxes (0x45b3b0) show frame 0 (0x481adc).

[mghqw6rscwp.39095] 8980 Enter Name (setup state 7, 0x43d642; proc 0x43d569; F29.3) — 166 × 74, MS Sans Serif 8 pt, 4 controls.

[mghqw6rscwp.143737] An unused name-entry procedure 0x43d0a8 (session 49; no pointer to it in the exe) sets text 14 to the buffer 0x4dd81a and gives it the focus; OK copies text 14 (up to 30 characters) into 0x4a1660 ("New Player"). It has the usual background and label helpers (0x43b1e0, 0x43b177) but no Cancel case.

<!-- table mghqw6rscwp.39203 rows mghqw6rscwp.39204 mghqw6rscwp.39239 mghqw6rscwp.39281 mghqw6rscwp.39320 mghqw6rscwp.39369 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 56, 53, 50, 14 |  |
| 2 | button | Cancel | 108, 53, 50, 14 |  |
| 8 | text | Type in the new name | 8, 11, 134, 8 |  |
| 14 | edit |  | 10, 26, 149, 14 |  |

[mghqw6rscwp.39401] 9100 Modem/Serial Link Configuration (setup state 6, 0x43d4e7; proc 0x459ce7; F29.3) — 271 × 183, MS Sans Serif 8 pt, 30 controls. Advice is disabled in the template. Ids 25, 26 and 27 are each used twice: by the Modem Initialization Commands, Connect Rate and How To Connect boxes and by the COM 1, COM 2 and COM 3 radios. The edit texts are the template's sample commands and number.

<!-- table mghqw6rscwp.39713 rows mghqw6rscwp.39714 mghqw6rscwp.39749 mghqw6rscwp.39801 mghqw6rscwp.39852 mghqw6rscwp.39900 mghqw6rscwp.39967 mghqw6rscwp.40011 mghqw6rscwp.40051 mghqw6rscwp.40102 mghqw6rscwp.40176 mghqw6rscwp.40268 mghqw6rscwp.40340 mghqw6rscwp.40415 mghqw6rscwp.40510 mghqw6rscwp.40547 mghqw6rscwp.40583 mghqw6rscwp.40621 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 32 | group box | Port To Configure | 7, 4, 117, 60 |  |
| 27 | group box | How To Connect | 131, 4, 135, 60 |  |
| 26 | group box | Connect Rate | 7, 70, 118, 80 |  |
| 25 | group box | Modem Initialization Commands | 130, 70, 137, 80 |  |
| 1 | default button | OK | 105, 162, 50, 14 |  |
| 2 | button | Cancel | 160, 162, 50, 14 |  |
| 9 | button | Advice... | 216, 162, 50, 14 | disabled |
| 25–28 | radio | COM 1, COM 2, COM 3, COM 4 | 43, 14 + 12n, 41, 12 | n = 0–3 |
| 22–24 | radio | Call on Modem, Answer Modem, Direct Connect | 159, 14 + 16n, 73, 12 | n = 0–2 |
| 10–13 | radio | 2400, 9600, 14400, 19200 | 25, 82 + 15n, 39, 12 | n = 0–3 |
| 14–17 | radio | 28800, 38400, 57600, 115200 | 68, 82 + 15n, 39, 12 | n = 0–3 |
| — | text | Init Modem, Dial Modem, Answer Modem, Number To Call | 145, 87 + 16n, 54, 8 | n = 0–3 |
| 21 | edit | AT&F&D2 | 201, 84, 50, 12 |  |
| 20 | edit | ATDT | 201, 99, 50, 12 |  |
| 19 | edit | ATA^M | 201, 115, 50, 12 |  |
| 18 | edit | 408-555-1234 | 201, 132, 50, 12 |  |

[mghqw6rscwp.69990] Behavior (0x459ce7; init 0x459a6f, commands 0x459aca): the settings live in DLNET's buffer (pointer 0x57ebd8), one 0x314-byte record per COM port; COM 1's record doubles as the dialog's working copy. The first opening in a run selects COM 1 and fills all four records with 9600, Direct Connect, Init "AT&F&D2", Dial "ATDT", Answer "ATA" and an empty number (0x4598ac), replacing the template's texts; it also sets each port's set flag (0x4af0c0) to its old value ANDed with the table 0x4af0b0 {0, 1, 0, 0} (0x4598ba-0x4598c4), so only COM 2 could keep one; besides this reset only OK writes the flags in the game's own code (0x459c82), and their address is handed to the network library (ComInitVarPtrs, 0x441a85). Each opening shows the working copy (edits 21, 20, 19, 18; 30 characters each) with its rate and connect mode, and checks the selected port (0x57ebdc). Picking a port only changes the selection; the rate and connect radios write to the working copy at once. OK reads the edits, copies the working copy into the selected port's record, marks that port as set (0x4af0c0) and closes with 1. Cancel also keeps the edits in the working copy, then closes with 2. Advice... is disabled and has no handler.

[mghqw6rscwp.40666] 9200 Join a Network Game (setup state 11, 0x43d93d; proc 0x459d68; F29.3) — 178 × 101, MS Sans Serif 8 pt, 5 controls.

<!-- table mghqw6rscwp.40785 rows mghqw6rscwp.40786 mghqw6rscwp.40821 mghqw6rscwp.40864 mghqw6rscwp.40902 mghqw6rscwp.40941 mghqw6rscwp.40972 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | Join | 7, 80, 50, 14 |  |
| 2 | button | Cancel | 63, 80, 50, 14 |  |
| 9 | button | Advice | 121, 80, 50, 14 |  |
| 11 | list |  | 7, 18, 164, 52 |  |
| — | text | Current Games | 6, 8, 60, 8 |  |

[mghqw6rscwp.70891] Behavior (0x459d68): on opening it clears the game list (20 slots of 0x52 bytes at 0x57ebe0) and starts the connection for the chosen type (mode 1 LAN, 2 modem or serial; DLNET NetTest, then NetInitialize). On failure a box says so and the dialog closes with 2: "Netbios Error" (could not initialize; is Netbios enabled) for LAN, "Serial Error" (couldn't initialize connection) after NetShutdown for modem. Then, after a failure too (EndDialog only ends the dialog once the opening returns: 0x459e73 and 0x459ed8 go on to 0x459edd), NetProbeInit, no game selected (0x47f3c8 = −1), a 50 ms timer (no timer: closes with 2) and the box is placed centered across, with a third of the free height above it (0x441339). Each 50 ms tick (modem: ComPeekConnect first) reads at most one announced game (NetGetGameInfo); one whose slot byte (+0) is 20 or more is ignored (0x459f6b). Games are kept by slot (20 records of 0x52 bytes; a slot is listed while its word +0x32 is not 0xffff): an announcement for an unlisted slot, or for a listed slot under another name (+0x12), is copied over the slot's record and added to Current Games as a new row (name at record +0x12, item data = game slot) without removing the slot's earlier row, so one slot can show two or more rows (0x459f8c-0x459ffc). A game not heard from for over 7 seconds is removed: its record is cleared and only the first row among indexes 0 to 19 whose item data is its slot is deleted (0x45a033-0x45a096), so its other rows, and a row at index 20 or more, stay until the dialog closes. Deleting the chosen game's row does not clear the selection (0x47f3c8; LB_DELETESTRING sends no selection change), so Join then reads the cleared record, whose version word is 0, and shows "Version Control Error", or joins whatever game later takes that slot (0x45a206-0x45a23e). Clicking or double-clicking a row only selects it. Join with no selection does nothing; otherwise it runs the memory check of F29.3 (0x43c89c; going back keeps the dialog open) and the version check (F29.3): another version shows "Version Control Error" and the dialog stays open; else it closes with 1. Cancel closes with 2. Advice shows "Multi-Player Connections" (what the list is). Modem status commands 20–24 set the dialog's title to Dialing, Waiting for Call, Modem Error, Connected or Ringing.

[mghqw6rscwp.162699] Initializing Network box (template 10400, modeless, handle 0x4dd908, proc 0x455b24; not a rule; session 53). Shown while the network starts: before Join a Network Game opens (setup state 11, 0x43d943), around NetInitialize when hosting (0x43dba6; with TEN it opens without NetTest or NetInitialize and is closed again right after NetMasterGame, 0x43dc89-0x43dc9f; with MPLAYER it is not opened, 0x43db76) and when joining (0x43dd66, unless 0x4b4cac or 0x47fabc is set). Init 0x455ace removes OK, Cancel and Shut Down (ids 1, 2, 10), titles the box "Initializing Network", sets text 8 to "Deadlock is now registering with the network. This can take up to 10 seconds, so you have some time to just sit and admire your monitor." and places it centered across, with a third of the free height above it (0x441339). Commands 0x455a8f: id 2, which only Windows can send here since Cancel is removed (the close box, or Esc passed to the box by the message pump through 0x4dd908), calls EndDialog, which on this modeless box neither destroys it nor clears 0x4dd908 (it is still destroyed later, at the addresses given at the end); Advice (9) opens a message box titled "Initializing Network Advice" with picture 0x481b0c: "NetBios needs to register all the computers to give each station an ID number. This can take several seconds to do." WM_DRAWITEM draws picture 0x481afc (0x43acea); background and label colors as other dialogs (0x43b1e0, 0x43b177). The box is closed with DestroyWindow (0x43d988, 0x43dc2a, 0x43dc9f, 0x43dda1).

[mghqw6rscwp.215213] Host start failure boxes (setup state 12, 0x43d9b2; not a rule; session 76). Unless MPLAYER (0x4b4cac) or 0x47fabc is set, hosting first asks DLNET whether the link is there (NetTest, tested against 1 for LAN or 2 for modem or serial, 0x47fab0). If it is not, a message box (0x45a5fc, type 4, picture 0x481b0c) shows and setup goes back to state 4: for modem or serial the title is "Serial Error" and the text "Couldn't initialize connection."; for LAN the title is "Netbios Error" and the text is the territory label format "%s" over "Owned by: Nobody", shown as it stands. The routine reads its four texts through edi = 0x4a1a50 at +0x10 to +0x1c (0x4a1a60 Serial Error, 0x4a1a64 Couldn't initialize connection., 0x4a1a68 Netbios Error, 0x4a1a6c '%s\nOwned by: Nobody'), and this box takes +0x1c, one slot past the network texts. If NetTest passes, the Initializing Network box opens; when NetInitialize then fails, the same title shows with the text "Couldn't initialize connection." for both link types, the Initializing Network box is destroyed and setup goes back to state 4.

[mghqw6rscwp.168068] Waiting for More Players box (template 10400, modal, proc 0x45a6cc; not a rule except F29.3; session 54). The game master opens it (0x43dcad) after the session "Game 1" (or the name typed in Enter Name, 0x43d618) is opened (NetMasterGame) and the Initializing Network box is closed. Init: the joined count 0x4dd92c = 1 (each join, command 9 at 0x4464f7, adds one); Shut Down (id 10) is removed; the title is "Waiting for Connect" when the connection kind 0x47fab0 is not 0 (0x45a73f): a modem or serial link, and also under MPLAYER, whose start sets it to 2 (0x410b3b in 0x410aff), so the MPLAYER box is titled "Waiting for Connect" too; else "Waiting for More Players"; text 8 reads "Deadlock is waiting for N players. Only you have joined so far." (N = player count 0x47fb48); with MPLAYER 0x410fb2 also runs; a 500 ms timer (id 1) starts (if it cannot, the box closes with 2); the box is placed centered across, with a third of the free height above it (0x441339). Each tick: on a modem or serial link (not MPLAYER) nothing is done until ComPeekConnect reports a connection (a result other than 1 jumps past both the service and the send, 0x45a810-0x45a818); once it does, and on every other link, the link is serviced (ComService), and without MPLAYER the game information is then sent again (NetSendGameInfo(0, N, 1)) whenever no broadcast is pending (0x45a820-0x45a834, 0x45a842-0x45a85f). Once J > 1 players have joined, text 8 reads "Waiting for N players. Including you, the game now has J players." (MPLAYER: the first number is NetGetNumPlayers − J). The box closes with 1 when J reaches N (MPLAYER: when NetGetNumPlayers equals J). Timer 2 exists only with MPLAYER (0x410e99). Buttons: OK closes with 1 (start with the players joined so far), Cancel with 2 (MPLAYER also posts WM_QUIT), Advice… opens a message box (U8.1; title Oolan's Advice, OK, picture 0x481b0c): "You are the game master, so you control how many players may join this game. Select OK when you have enough players. Any remaining players will be taken over by the computer. Choosing CANCEL will end this game." DLNET's status commands retitle it: 20 "Dialing", 22 "Modem Error", 23 "Connected, Waiting for Players" (23 also sends the game information). Closing stops the timer (MPLAYER: 0x411033 first). Background 0x43b1e0, label colors 0x43b177, picture 0x43acea with frame 0x481afc. Result (0x43dcc8): 1 sends the game setup to the joined computers (0x4466d8, SendSlaveInfo) and the game starts (state 15); 2 quits with MPLAYER or TEN, else returns to Multi-Player Setup; with TEN the game state is reported to TEN first (TenCheckMaster, TenAddStringParam, TenGameState).

[mghqw6rscwp.41012] 18500 Downloading Save Game (modeless, opened at 0x41067e and 0x41091e; proc 0x410074; T8) — 161 × 40, MS Sans Serif 8 pt, 1 control: the progress bar.

<!-- table mghqw6rscwp.41164 rows mghqw6rscwp.41165 mghqw6rscwp.41200 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 12 | owner-drawn | 0% | 7, 15, 145, 13 | disabled |

[mghqw6rscwp.79324] Behavior (proc 0x410074; modeless, handle 0x4d2d10; T8): it shows the progress of sending a saved game to the other players. Control 12 is a bar drawn in dark blue (0x800000) to the percentage held as its text, labeled "n%" (0x43a79a); the box is placed centered across, with a third of the free height above it (0x441339), its background tiled like the other dialogs (0x43b1e0), and any command 2 (only its close box sends one, U6, Esc and the close box) destroys it (0x41012d-0x41013a) without clearing the handle 0x4d2d10, so the transfer goes on and the later bar updates (0x4107bb, 0x410a16) and the close (0x410963) act on the destroyed window. Sender (0x410651, network Load Game, 0x438809): after the file is picked (0x43834f) the box opens, before the file is tried (0x410689), and the file is read; on failure "Load Game Error": "Could not open file <name>." and nothing more: the box is not destroyed, so it stays open at 0% until its close box or the game close (0x410963), and another try opens a second box, whose handle overwrites 0x4d2d10 (0x410850-0x41087d). That text is made with wsprintfA in a 100-byte stack buffer with no length limit (0x41085d), so a path longer than 78 characters runs past it: 79 to 82 characters reach only the saved frame pointer, which the caller 0x4387fc does not use, and 83 or more the return address; the file dialog sets no file-must-exist flag (flags 0xa, 0x43842c), so a typed name of a missing file gets there. Otherwise it sends the size (command 55), then the file in 1 KB chunks packed into 64-byte messages (0x4101a3, 0x446ac6), each chunk closed by command 58, then command 57. A chunk whose read returns 0 is skipped, with no messages and no command 58, while the count of bytes left still goes down by 1,024 (0x410736-0x410738, 0x410801), so the other machines' NetGame.Sav lacks it; a short read still packs and sends the smaller of the bytes left and 1,024, the rest being old buffer bytes (0x410752-0x410775). At every 16th message, counted over the whole file (0x4b4244), the bar is set to (size - bytes left) times 100 divided by the size, where the bytes left go down only after each chunk (0x41079e-0x4107bb), so it shows the bytes sent before the current chunk and never reaches 100; then the box is destroyed (0x410832) and the game loads locally (0x410565). Receiver (0x410886, command 55): closes any earlier transfer, opens NetGame.Sav for writing and opens the box at 0%.

[mghqw6rscwp.41248] 20000 Starting MPlayer Game Session — 200 × 117, MS Sans Serif 8 pt, 3 controls. No code that opens it was found: the only push of 20000 (0x42fb8a) is not a dialog call.

<!-- table mghqw6rscwp.41418 rows mghqw6rscwp.41419 mghqw6rscwp.41454 mghqw6rscwp.41486 mghqw6rscwp.41521 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| — | frame |  | 72, 7, 121, 102 |  |
| 8 | text | Text | 75, 33, 116, 58 |  |
| 7 | owner-drawn | (picture) | 15, 32, 46, 48 | disabled |

[mghqw6rscwp.102667] Re-synching Machines box (network games only; 0x44236c, proc 0x44214a; rules F23.2). While a machine waits at a network sync point (WaitSync 0x4423ce) for more than 750 ms after the sync started (time stamp 0x5720e8, set by 0x44235d only before the first of the two waits of the turn-start sync 0x4424e5, at 0x4424e8, and of the network saved-game load, at 0x4105b0, and in 0x44252a; the second waits, 0x44251c and 0x410633, are not stamped again, so their 750 ms count from the start of the first wait and the box can open as soon as the second wait begins; a box opened during the first wait stays open through the second), it opens dialog 10400 modeless, unless another modeless box is open (handle 0x4dd908, shared with the waiting box). Title "Re-synching Machines"; text 8 says that all the computers are being synchronized, which happens when one machine is slower than the others, a computer is not responding or a player has a dialog box open, and that the game continues once all machines are in sync. OK and Shut Down are removed; Cancel is renamed Quit Game. Quit Game: in the full version (0x479338 = 0x42fdf4) outside Mplayer the save prompt 10500 (proc 0x45a4ed) opens first: Cancel keeps the box, Yes saves (0x43846e(0, 1); a failed save keeps the box), No, or any other result such as -1 when the prompt cannot be made, goes on without saving (0x4422a2-0x4422a8); otherwise an "Exit Game" Yes/No box asks "Are you sure you want to exit Deadlock?" and only No keeps the box (0x4422d8): while another game message box is open, such as this box's own Advice box, which disables only the main window and so leaves this pop-up's Quit Game usable, the Exit Game box does not show (U8.1) and Quit Game leaves at once (0x45a5fc returns 1 without a box while its flag 0x4af158 is set, 0x45a607 and 0x45a68c, and 0x4422d8 keeps the box only for 2; that the Advice box, owned by the main window, 0x45a67d, leaves this pop-up usable is Microsoft’s documented rule that a modal box disables only its owner and the owner’s child windows, which holds here: BWCC32.DLL’s DialogBoxParamA and CreateDialogParamA, through which the exe opens every dialog, hand each dialog unchanged to USER32’s DialogBoxIndirectParamA and CreateDialogIndirectParamA (from the Windows copy of BWCC32.DLL, RVA 0x1ac09 and 0x1ac5d), and a click reaches a window that is not the active one (Microsoft’s Mouse Input Overview)). Then the local player leaves the game (0x446dd6(local, 1)), the quit flag 0x4dd918 is set and the box is ended with EndDialog (0x442305) although it is modeless, which Microsoft’s About Dialog Boxes page says a modeless box’s procedure must not do (DestroyWindow, as in 0x4423ae, is the documented way), so what Windows then does with the box is not documented; the handle 0x4dd908 is not cleared there. Advice opens an Oolan's Advice box: synchronization may take a long time, above all when everyone has ended the turn but someone still has a dialog box open, and the game cannot continue until that box is closed. Under Mplayer the box also runs the Mplayer hooks (0x410e1a at open, 0x410e7f on commands, 0x410d28 on timer 2). Advice is the default button (0x4412dd). The box closes when the sync ends (0x4423ae, after the turn-start sync); the network saved-game load (0x410565) closes it too, at 0x4105f8, before a player whose race was not found in the game leaves with the Net Load Error box, and at 0x410642, after its second sync (0x4423ce at 0x410633). The same close is main-routine call 56 (0x44265d), and 0x44252a (time stamp, WaitSync, close) is the sync that Select Your Race runs before it opens (0x45bcef) and in its init (0x45ba81).

[mghqw6rscwp.175662] Mplayer hooks (session 54; not a rule). Under MPLAYER the Re-synching Machines box (0x410e1a at open, 0x410d28 on timer 2, 0x410e7f on any command) and the game master's Waiting for More Players box (0x410fb2 at open, 0x410e99 on timer 2, 0x411033 on close) lose the system menu (WS_SYSMENU cleared), get a 1-second timer (id 2) and rename Cancel to Quit Game, which stays disabled while the timer runs; the waiting box also loses OK and Advice…. Each tick counts down a counter that starts at 31 (0x470100 for re-synching, 0x470108 for waiting) and adds it under the text: "Waiting for N seconds" ("second" at 1); the waiting box's text is then "Deadlock is waiting for P players …" with P = NetGetNumPlayers − 1. Since the box's own 500 ms timer 1 writes "Waiting for … players. Including you, the game now has J players." into the same text 8 once J > 1 (0x45a865-0x45a8cc), the two texts take turns while the count runs; at 0 the plain text set is again the "Only you have joined so far" line (0x410edd-0x410ef2). The waiting box sets and repaints text 8 before it shows the notification box (0x410f64-0x410fa3); the re-synching box shows the notification box first, so its text still reads "Waiting for 1 second" behind it (0x410d97-0x410daa). When the counter reaches 0 the timer stops, Quit Game is enabled, the plain text returns and a box titled "Mplayer Game Notification" says it has taken an unusually long time to sync the game (a problem may be on the game master's computer; keep waiting or click Quit Game to return to the game room) or to initiate it (a problem may be on one of the other players' computers; keep waiting or click Cancel). The counters are never reset: a second such box in the same run goes on from the seconds left; once the count has reached 0, a later box counts on below 0 and never enables Quit Game. Any command stops the re-synching timer: after Advice the count and its text stand still, the notification box does not come and Quit Game stays disabled in that box (0x44230c-0x442330). World building under MPLAYER (9850, 0x457c59 → 0x4111fc) also clears the system menu and removes Cancel (id 2). An unused procedure 0x410c99 (no pointer in the exe) would put "Joining Deadlock Game Offer On Mplayer Network. One Moment Please..." into text 8 and center the box (0x410c5f), close with 2 on Cancel (0x410c7e) and draw picture 0x481b0c.

#### [mghqw6rscwp.41575] U6.6 Debug and unused dialogs

[mghqw6rscwp.41605] Commands 991–994 (0x444b09, and 0x445128 while busy) call 0x430561 with 0–3: 991 opens 9050 and then toggles flag 0x4d1d10; 992 toggles 0x4d1d14 and calls 0x441d36 and 0x425168; 993 opens 5000 (titled "Debug Message") and then toggles 0x4d1d18; 994 toggles 0x4d1d1c. Nothing reads 0x4d1d10, 0x4d1d18 or 0x4d1d1c but the menu-state routine's check marks (0x4445e3, 0x44461f, 0x44463d), so 991, 993 and 994 change nothing beyond their dialogs and check marks. None of 991–994 is in menu 100 or accelerator table 400, and no code sends them; only the menu-state routine (0x444592) names them, to check their items. F10 (command 990) opens no dialog: it writes the display and memory figures to the debug log (0x430477, through 0x430140, DEBUG.TXT): Palette Size, Number of Colors, Reserved Colors, Color Planes, Bits per Pixel and Bits per color (GetDeviceCaps 104, 24, 106, 14, 12, 108 of the screen), Palette Device YES or NO (raster caps bit 0x100), the version line of 0x4303ce, Total Physical Memory, "Largest Physical Block", which is the available physical memory (GlobalMemoryStatus), and "Num Allocations", the count 0x4b8f74 of the allocation table 0x4b88f4 (format 0x47a3f2). The startup writes the same figures once, right after it creates the log (0x442e18, after 0x4300e0), so every DEBUG.TXT starts with them.

[mghqw6rscwp.42140] 5000 Minister Stats (Debug) (command 993; 0x414edb, proc 0x414dea) — 291 × 198, MS Sans Serif 8 pt, 35 controls. Six minister columns (Defense, War, Gov., Commerce, Tech., Labor) and a Res./Stock column; the numbers are template placeholders. The fill (0x414af8, at opening 0x414e3f and on Next AI) shows player 0x470ce4, the same cell as AI Task Forces (mghqw6rscwp.72165), whatever that player's type at opening, a human player included; Next AI (id 21, 0x414d99) moves to the next player whose type (+0x1) is 3 or more, wrapping, and stays without a refill when there is none; the search stops only on coming back to the player it started from (0x414dde), and 0x470ce4 (1 in the file) is never reset between games, so when it holds a player number at or above the current player count (0x47fb48), left from a game with more players, and no player has type 3 or more, the search never ends and the game hangs (0x414da1-0x414de4). For each minister slot n = 0 to 5 (player +0x5a + 0x56 × n): text 38 + n shows granted/requested Money (+0xe/+0x26), then labor (+0x42) and the wanted building's name (+0x44); text 61 + n shows granted/requested Food (+0x10/+0x28), Wood (+0x14/+0x2c), Energy (+0x12/+0x2a), Power as power share/upkeep request (+0x3e/+0x3c), Metal as Iron (+0x16/+0x2e), Anti-Matter (+0x20/+0x38), Electronics (+0x1e/+0x36) and Art (+0x22/+0x3a); edit 50 + n shows the minister's weight (slot +1, shown as an unsigned number, 0x414cc0), which OK writes back as a byte (0x414e94; a value of 128 to 255 becomes a negative weight in the worker share-out, spec F33.7 .298781). Text 14 reads "<race>: <personality name>" (player +0x42, spec .87638). Text 5 reads "Wars: " followed by the race name and a space for each player in the enemy mask 0x4b5330 (two enemies of the same race show the same name twice), or "Wars: None" when the mask is 0 (0x414c29-0x414cbb). Text 44 shows the pool's credits (0x4b51c4), the player's credits (+0xc) and the build-up script's workers-placed count 0x4b549c; text 67 shows the colony's stock totals of 0x4435f8, not the allocator's figures of F33.6 (.298050): Food, Wood, Energy, a blank Power line, Iron alone (no Steel, Endurium or Triidium added), Anti-Matter, Electronics and Art, and no Money (0x414ce3-0x414d78). Edit 56 shows 0x470c14[player], 20 for every player in the exe; OK writes it back (0x414eb1) and nothing else reads that table, so the edit changes nothing. OK closes the dialog; other commands do nothing.

<!-- table mghqw6rscwp.42383 rows mghqw6rscwp.42384 mghqw6rscwp.42419 mghqw6rscwp.42463 mghqw6rscwp.42518 mghqw6rscwp.42568 mghqw6rscwp.42629 mghqw6rscwp.42739 mghqw6rscwp.42787 mghqw6rscwp.42826 mghqw6rscwp.42880 mghqw6rscwp.42979 mghqw6rscwp.43056 mghqw6rscwp.43095 mghqw6rscwp.43136 mghqw6rscwp.43169 mghqw6rscwp.43224 mghqw6rscwp.43265 mghqw6rscwp.43307 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 245, 175, 40, 14 |  |
| — | text | Credits / labor / building | 6, 33, 42, 38 |  |
| 38 | text | 100/150 / 1 / 2 / 3 | 48, 33, 32, 34 |  |
| 39–43 | text | 100/100 (each) | 80 + 32n, 33, 32, 40 | n = 0–4 |
| — | text | Defense, War, Gov., Commerce, Tech., Labor | x 47/81/112/141/178/208, 20, w 33/28/28/37/28/28, 13 |  |
| 50–55 | edit |  | 45 + 32n, 150, 29, 13 | n = 0–5 |
| — | text | Priority: | 3, 151, 38, 13 |  |
| 61 | text | 100/150 / 1 / 2 / 3 / 4 | 48, 73, 32, 71 |  |
| — | text | Food / Wood / Energy / Power / Metal / Anti-Matter / Electronics / Art | 6, 73, 42, 71 |  |
| 62–66 | text | 100/150 / 1 / 2 / 3 / 4 (each) | 80 + 32n, 73, 32, 71 | n = 0–4 |
| 44 | text | 100/100 | 240, 33, 43, 40 |  |
| — | text | Res./Stock | 240, 20, 43, 13 |  |
| 56 | edit |  | 237, 150, 47, 13 |  |
| 67 | text | 100/150 / 1 / 2 / 3 / 4 | 240, 73, 43, 71 |  |
| 14 | text | Computer AI | 2, 4, 108, 13 |  |
| 21 | button | Next AI | 131, 175, 50, 14 |  |
| 5 | text | Wars: | 178, 4, 108, 13 |  |

[mghqw6rscwp.43343] 8800 Command Code Input (Ctrl+F1, command 961, 0x444a4a; proc 0x444894; F37.8) — 159 × 59, MS Sans Serif 8 pt, 3 controls.

<!-- table mghqw6rscwp.43466 rows mghqw6rscwp.43467 mghqw6rscwp.43502 mghqw6rscwp.43545 mghqw6rscwp.43598 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 104, 37, 50, 14 |  |
| 8 | text | Please enter your command. | 7, 4, 94, 8 |  |
| 14 | edit |  | 7, 16, 148, 15 |  |

[mghqw6rscwp.250640] How the code is read (session 90; menus_keys.json command_codes; the rule is F37.8). The opener 0x444a4a is called only by the switch (0x445113). It leaves unless the game is single-player (0x47fab0 = −1, test 0x444a4d) and the full version (0x479338 holds 0x42fdf4, test 0x444a5a). The dialog's init (0x4448e0) gives the edit control 14 the focus, selects all its text (EM_SETSEL with 0 and −1) and places the dialog (0x441339). OK (id 1, 0x444921) reads the control with GetDlgItemTextA into a 64-byte buffer with a limit of 63, so at most 62 characters are taken; the control has no ES_AUTOHSCROLL style and the code sets no text limit, so it takes only what fits its width. 0x4631f4 upper-cases the buffer: 0x463218 takes 0x20 off every character whose flag byte in the table 0x4b3c49 has bit 8, which is set for a to z only. The text is then compared with five texts that lie one after the other from 0x480060: MAKE IT SO (result 1), GHOTI (2), FRODO (3), TOUCHE (4) and SAGE RAT (5), character by character up to the ending zero, so the whole text must be equal and nothing is trimmed. The dialog ends with the result of the first equal text, and with −1 when none is (0x444a2f); id 2 (Esc, the close box) also ends it with −1 (0x444a39). After the dialog the results 1 to 5 go through the jump table 0x444a94: 1 calls 0x4447b3, 2 calls 0x444853, 3 calls 0x444805, 4 opens Show Video (10510, call 0x444ad9) and 5 shows the message box of 0x444af3 (U8.1); every other result does nothing, and a wrong code gives no message. Result 1 redraws only the toolbar readouts and the stats bar's Production and Research parts, not the map, so the stockpile display of the world view (U4.4, Stockpiles) keeps showing the old amounts until the map is next drawn.

[mghqw6rscwp.43629] 8950 Game Style (setup state 3, 0x43d3c2, opener 0x43d3fa; proc 0x43d323; F29.3) — 218 × 111, MS Sans Serif 8 pt, 6 controls. Unreachable (session 47): in the setup state machine 0x43de1c only state 5 (0x43d4d3, 'Not Implemented.' 0x47f443) returns state 3, and state 5 is returned only by this dialog's own button 12. The first state is 19 (MPLAYER), 8 or 13 (TEN) or 1; the start menu 0x43d264 returns 4 (8975, button 11), 14 (button 12), 8 (button 13), 15 (button 14, after 0x43d13b), 15 (button 15, after tutorial setup 0x44d018), else 0. With PLAYONTEN (0x47fac0) states 2 and 3 return 4 before their dialogs, so 8900 and 8950 are skipped.

<!-- table mghqw6rscwp.43753 rows mghqw6rscwp.43754 mghqw6rscwp.43789 mghqw6rscwp.43867 mghqw6rscwp.43930 mghqw6rscwp.43970 mghqw6rscwp.44009 mghqw6rscwp.44048 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 10 | default button | Single Player vs. Computer Opponents | 65, 11, 150, 17 |  |
| 11 | button | Multi-player via LAN or Modem | 65, 30, 150, 17 |  |
| 12 | button | E-mail | 65, 50, 150, 17 |  |
| 2 | button | Cancel | 111, 89, 50, 14 |  |
| 9 | button | Advice | 164, 89, 50, 14 |  |
| 7 | owner-drawn | (picture) | 6, 11, 53, 53 | disabled |

[mghqw6rscwp.44101] 9050 AI Task Forces (command 991; 0x41d63c, proc 0x41d5d4) — 295 × 264, MS Sans Serif 8 pt, 10 controls. Eight text rows; the template text is "Text / 2 / 3" in each.

<!-- table mghqw6rscwp.44268 rows mghqw6rscwp.44269 mghqw6rscwp.44304 mghqw6rscwp.44348 mghqw6rscwp.44390 mghqw6rscwp.44436 -->
| Id | Kind | Text | x, y, w, h | Note |
| --- | --- | --- | --- | --- |
| 1 | default button | OK | 182, 243, 50, 14 |  |
| 10 | text | Text / 2 / 3 | 7, 5, 281, 27 |  |
| 21 | button | Next Player | 236, 243, 50, 14 |  |
| 11–17 | text | Text / 2 / 3 (each) | 7, 34 + 29n, 281, 27 | n = 0–6 |

[mghqw6rscwp.72165] Behavior (0x41d5d4; init 0x41d54e, fill 0x41d32c, commands 0x41d566; opened by debug command 0x430576): it shows the computer task forces of player 0x470ce4, which keeps its value between openings. Title "Task Forces for player #n, the <race>". Texts 10–17 are task forces 1–8 (records 0x4b6880 + player × 0x420 + n × 0x84, F33.8): first line the kind (names 0x476fa0), the destination's name or "No Destination" and the enemy's race or "No Enemy", four spaces apart; second line its 16 member slots: an entry of 0 shows nothing; an entry above 0 shows the unit type name of the unit in that slot (pointer at record + 0x44 + 4 × slot), or "Dead Unit" when that pointer is 0 (0x41d487-0x41d4b2); a negative entry shows "(CLASS)", the unit class name at minus the entry (names 0x476fe0: NO CLASS, TROOPER, ARTILLERY …; 0x41d44d). Next Player moves to the next computer player (player type, +0x1, 3 or more; 0x41d5b9), wrapping, and stays when there is none; as in Minister Stats (mghqw6rscwp.42140), the search stops only on coming back to its starting player (0x41d5c8-0x41d5ce), so it never ends when 0x470ce4 is at or above the player count and no player has type 3 or more. OK closes with 0. The box is placed centered across, with a third of the free height above it (0x441339).

[mghqw6rscwp.80171] Unused proc 0x45f0d7: a dialog proc nothing refers to (no pointer to it in the exe). It is a copy of the territory-picker procs (init 0x45ed91 puts a map child window of class XenoWinG over control 43; clicks 0x45eeeb, message 0x1A0A); OK clears the marks of the choice in all territories (0x4350f5(6)) and closes with the territory the click chose (0x4af4d4); control 7 gets a hollow brush. The waiting box (10400) proc 0x45f184 that follows it is in use (F37.1, F37.11).

### [mghqw6rscwp.50452] U7 Reports and logs

[mghqw6rscwp.50472] Four reports open from the toolbar (U2.2), the Reports menu (U3.1) and keys F2–F5; the fifth screen, Current Events, opens by itself each turn. Templates are in U6.2 and U6.3; what each report computes is in the rules spec entries named below.

<!-- table mghqw6rscwp.50716 rows mghqw6rscwp.50717 mghqw6rscwp.50764 mghqw6rscwp.51060 mghqw6rscwp.51155 mghqw6rscwp.51256 mghqw6rscwp.51315 -->
| Screen | Opened by | Template, proc | Behavior |
| --- | --- | --- | --- |
| Combat Report | 0x4357dc (F2) | 9875 retitled as the territory picker, proc 0x457f11; then the battle view with the battle toolbar (U2.2) | F21, F37.6. No battle this turn that the local player may watch (0x42f6c7): a message box instead of the picker. While a battle is replayed the top-level menus except Map are grayed (0x43576f, F37.2) |
| Colony Stats. Report (menu: Empire Stats Report) | 0x435959 (F3) | 13400, proc 0x458d61 | F37.9 |
| Research Report | 0x43561d (F4) | 10250, proc 0x45b091 | F37.5; opening it plays advisor situation 13 |
| Events Report | 0x4371e8 (F5) | 10100, proc 0x458f68 | U7.1 |
| Current Events | 0x43727e, each turn (U1.4); also from the battle-report handler 0x436aaf with its own call (0x436afd) | 10150, proc 0x4366e5 | U7.2 |

[mghqw6rscwp.165895] Combat Report picker and Statistics: opening and buttons (session 53). Combat Report picker (9875, proc 0x457f11) opening (0x457e6b): title “Combat Reports”, OK renamed “View Combat”, text 8 “Please select which combat to view.”, every territory’s marks cleared, all but those with a battle to watch barred (0x457d00) and the first of those picked; with none (possible only with the developer see-all switch 0x4d1d14 on, 0x435834-0x43583f) it ends at once with −1. Commands (0x457ec2): OK (View Combat) ends it with 1, which replays the battle found before the picker opened, not the territory picked with a single click (rules spec F21 .65958); a double-click on the map (0x45efa5) ends it with 0x1A0A, which replays the picked territory's battle, Cancel with −1, Advice opens a message box titled "Oolan's Advice" with picture 0x481b3c: "Territories that have battles in them are highlighted. To see a battle in a highlighted territory, press the View Combat button. You can also double click on a territory to view any specific battle you want to see." Statistics 13400 (proc 0x458d61): init 0x45845d keeps the list handle (0x57eb58); the first time the report opens in a program run (flag 0x4af054) the race filter 0x4af04c is set to the local colony's race alone. Then 0x457fdd ticks race boxes 10–16 from that filter and disables the box of any race with no colony in the game (0x45cebe), 0x457f9c ticks the view boxes 18–22 from 0x4af050 (bit n → box 18 + n), the tree is built (0x45803b, F23.6) and the box is placed centered across, with a third of the free height above it (0x441339). Both filters are kept between openings. Each list row is 40 px high (measure 0x458d43: 40 × 40 for list 6).

[mghqw6rscwp.381485] Statistics double-click (0x4584b5, from a double-click notification of list 6, 0x458617; rules spec F37.9). The selected row's item data picks a building (bit 0x20000000: territory in the low byte, building slot in the next byte) or a unit (bit 0x10000000: unit id in the low word). A building of a territory the local colony owns opens its orders (0x433f8f), owned by the Statistics dialog; a unit of the local colony opens Unit Orders (dialog 12900, proc 0x4567a7), owned by the main window and not by the Statistics dialog, so the Statistics dialog stays enabled while Unit Orders is open and its list, boxes and OK can still be used (the Statistics dialog 13400 and Unit Orders are both modal boxes owned by the main window, DialogBoxParamA at 0x435974 and 0x458571; Microsoft’s documented rule is that a modal box disables only its owner, here already disabled, and the owner’s child windows, and dispatches messages for other windows during its loop, which holds here: BWCC32.DLL’s DialogBoxParamA, through which the exe opens every dialog, hands each dialog unchanged to USER32’s DialogBoxIndirectParamA (from the Windows copy of BWCC32.DLL, RVA 0x1ac09), and a click reaches a window that is not the active one (Microsoft’s Mouse Input Overview)). After Unit Orders closes the list is redrawn without erasing (InvalidateRect on control 6, 0x458576-0x458585) but not filled again (0x45803b is not called); after a building's orders the code updates only the toolbar readouts and the stats bar's production and research parts (0x44c27b) and redraws the map (0x425168), both only when the building has all its materials (+0x2 bit 0x2, 0x433fc1-0x434013), a construction site included; after the box 10400 of a site that still waits for materials neither is done. The list is not drawn again in either case. Rows are drawn from the stored item data (0x4586fe), so each shows its building's or unit's current values, and a unit no longer found draws as an empty row (0x458c95-0x458c9e), until a box is ticked or the dialog opens again. Played on 2026-12-18: a double-click on the empty list, or below the last row with or without a selected row, opens nothing and writes no line to DEBUG.TXT; a double-click on a unit row opens Unit Orders.

[mghqw6rscwp.219864] Statistics tick loops (session 84): each loop covers one id the template lacks. The race loop (0x457fdd) sets ids 10–17 (8 entries) and the view loop (0x457f9c) ids 18–22 (5 bits of 0x4af050); the template has no control 17 or 21, and the command code handles ids 10–16, 18–20 and 22.

[mghqw6rscwp.51403] U7.1 Event Log (dialog 10100). With an empty log, a message box opens instead: title "Event Log", text "There are no events which require your attention." Otherwise:

[mghqw6rscwp.51570] - The title becomes "Events for turn N" with the current turn number (0x458e5e), replacing the template's "Event Log".

[mghqw6rscwp.51688] - List 6 holds every entry of this turn's log (0x5720d8 entries at 0x571db8, 16 bytes each), in log order, which is priority order once Current Events has sorted it. The first row is selected.

[mghqw6rscwp.51880] - Each row is 32 pixels high (0x458f4a) and drawn by the dialog (0x458efa): the message's event picture (picture number from the message record +0xa) as a 32 × 32 frame of table 0x483fcc, then the entry's text.

[mghqw6rscwp.52094] - OK and Cancel close it. Advice opens the help at topic 8 (Events). Double-clicking a row does nothing.

[mghqw6rscwp.52198] U7.2 Current Events (dialog 10150, one message at a time):

[mghqw6rscwp.52258] - The title is "Events for turn N" with N = the current turn − 1, the turn whose results are shown.

[mghqw6rscwp.52357] - It starts at the entry passed to it (0 each turn; n + 1 from the battle-report handler 0x436aaf) and shows the first entry whose category is switched on in Message Viewing Options (0x4364c0, which also places the picture and plays the advisor clip). If no entry is shown, the dialog closes at once and the player never sees it.

[mghqw6rscwp.52686] - OK runs the shown message's handler (record +2; 0x436aa8 is the empty handler and is skipped), then moves on to the next entry that is switched on; after the last one the dialog closes.

[mghqw6rscwp.80594] - Battle-report handler (0x436aaf, message 30; reached only through the record's handler pointer): it closes the advisor video and the Events box, opens the Combat Report (0x4357dc, F37.6), then always opens Events for turn N again at the next entry, n + 1: its test of n against the log count 0x5720d8 (0x436ad6-0x436adc) always passes, since n is the entry being shown, so when no later entry is switched on the reopened box closes in its opening (0x43679e) and is never seen. Its store 0x47a860 = 0 (0x436ae0) changes nothing: the cell is 0 in the exe and is only ever set to 0 (also at 0x43664b), so the idle clip plays only at entry 0 (rules spec .247584).

[mghqw6rscwp.52873] - Cancel skips the rest: it runs the shown message's handler only if it is the game-end handler 0x436d06 (messages 92–94), then steps to the first remaining entry with the game-end handler that is shown (0x4364c0 at 0x4368ab) and runs that handler at once, without waiting for a press (0x4368c0-0x4368c8 back to 0x436851), so a victory or defeat message that is shown can't be skipped, though its text shows only until its movie or still starts. Messages 90 to 96 have category −1 in the event message table (+8), and for them the shown test reads the Change Borders setting 0x47faf8 in place of a switch (0x4364c0 at 0x43650a): they are shown, and messages 92 to 94 run the game-end handler, only while that setting is 1 (key B cycles it 0, 1, 2 in the world view, 0x43235c; it is 1 when the program starts and is neither saved nor reset by a new game). At 0 or 2 neither OK nor Cancel reaches the handler, the quit flag 0x4dd918 stays clear, and play goes on after a win or a defeat (0x443413; F25.5). The game-end handler's movie routine clears the message log (0x4371aa at 0x4544ce, called from 0x454473 for messages 92 to 94 whether or not a movie plays), so after it neither OK nor Cancel finds another entry and the dialog closes (0x43683c, 0x4368ca); a second game-end entry is never shown. With none left the dialog closes.

[mghqw6rscwp.53165] - Advice: on message 96 (the limited version's turn limit, F25.3) it opens a box titled "Oolan's Advice": "The demo you have been playing has reached its turn limit." followed by a thank-you line. On any other message it closes the advisor video, opens the help at topic 8 (Events), then plays a random idle clip (situation 0) of the local player's race advisor in the dialog's advisor box (0x42a970, 0x454851).

[mghqw6rscwp.53576] - The dialog is placed centered across, with a third of the free height above it (0x441339).

[mghqw6rscwp.221223] Handlers and the Events window (session 84): OK calls the handler through its pointer at 0x436810 as handler(entry index, dialog window). The research handlers (0x436b07 for messages 46 and 47, 0x436c04 for message 60, 0x436c85 for message 65) open Assign Research Project (10250) with the Events box as parent and then play the advisor clip in the Events box (0x454851), but only when the research equals the log entry's value and the automatic choice (0x44ddb9) still finds a technology; otherwise OK just closes the message. The battle-report handler 0x436aaf and the game-end handler 0x436d06 close the Events box with result 0 through the cell 0x4d1ecc, which holds its window.

### [mghqw6rscwp.53664] U8 Messages, advisors and help

[mghqw6rscwp.53695] U8.1 Message boxes (0x45a5fc(title, text, buttons, help, picture); proc 0x45a575). Every message box of the game's own goes through this routine; only eight calls, seven for errors (Mpsound.dll, the sound device, the game-file check, the army list check, the runtime library) and one for a box that never shows (Player Disconnected), open a plain Windows MessageBoxA instead (0x465959; listed in the paragraph Dialogs that Windows draws, U6), without the game's look and without the one-box flag 0x4af158 below. It fills a 20-byte record (title, text, help, buttons, picture) and opens one of the three templates of U6.2:

<!-- table mghqw6rscwp.53966 rows mghqw6rscwp.53967 mghqw6rscwp.54008 mghqw6rscwp.54039 mghqw6rscwp.54078 mghqw6rscwp.54149 mghqw6rscwp.54216 -->
| Buttons value | Template | Buttons shown |
| --- | --- | --- |
| 4 | 10402 1 Button Dialog | OK |
| 6 | 10401 2 Button Dialog | OK, Cancel |
| 0x18 (24) | 10401 2 Button Dialog | Yes, No (relabeled OK and Cancel) |
| 7 | 10400 3 Button Dialog | the template's own: OK, Cancel, Advice |
| any other | 10400 3 Button Dialog | one button per set bit (below), others removed |

[mghqw6rscwp.54300] - Buttons value bits, in order: 1 Advice (result 9), 2 Cancel (2), 4 OK (1), 8 No (7), 16 Yes (6); labels "&Advice", "Cancel", "OK", "No", "Yes" (table 0x4af120, filled by 0x45a699). For a value not in the table, the first set bit labels control 9, the second control 2 and the third control 1; with one button, controls 2 and 1 are removed, with two, control 1; set bits past the third label nothing, and with three or more set bits, or none, no control is removed (0x45a369-0x45a3e3; no call passes more than two bits, U8 message box calls).

[mghqw6rscwp.54662] - The result is the clicked button's bit result, except that the 1-button box returns 1 for every command, Esc and the close box included (0x45a2ae-0x45a2b8), and the 2-button boxes return 1 for control 1 (OK or Yes; the left button of the two) and 2 for control 2 (Cancel or No; the right one). The box with buttons value 2 (shown by the call at 0x444af3) has only a Cancel button, which gives 2, but Esc and the close box give −1 there.

[mghqw6rscwp.54839] - Advice (result 9) keeps the box open and opens the help dialog (F37.3) at the record's help word: topic in the low half, entry in the high half. With help 0 it does nothing.

[mghqw6rscwp.55014] - Init (0x45a40c): the title, the text into control 8, the labels, then the Shut Down check box (control 10) is removed and the box is placed centered across, with a third of the free height above it (0x441339).

[mghqw6rscwp.55210] - The picture (record +0x10) is drawn by the dialog into its picture control (0x45a4c8, 0x43acea). Callers pass a 64 × 64 frame of table 0x481adc (16-byte records): 0x481b1c (frame 4) for the End Turn and window-close prompts, 0x481b5c (8) for the empty Event Log, 0x481b6c (9) for Oolan's Advice boxes such as the demo turn limit and Zoom In refused, 0x481bac (13) for the aircraft fuel question. Save Game (10500, proc 0x45a4ed) draws frame 4 the same way.

[mghqw6rscwp.55668] - Only one box at a time: while one is open (0x4af158) a second call returns 1 at once without showing anything.

[mghqw6rscwp.217779] Message box calls (session 84; dialogs.json message_box lists all 117 with title, text, buttons and picture). The buttons values passed are 4 (OK; 101 calls, template 10402), 6 (Cancel and OK; 6 calls, 10401), 0x18 (No and Yes; 8 calls, 10401: Yes returns 1 and No returns 2), 2 (one call, the refused command code of Ctrl+F1 at 0x444af3: template 10400 with control 9 relabeled Cancel and controls 2 and 1 removed, result 2) and 0 (one call, 0x434048, the box shown when building orders are asked for in a territory whose seen level for the local player is not 4: its buttons and help arguments are the other way round, buttons 0 and help 4, so it shows the template's three buttons OK, Cancel and Advice unchanged and each of them closes the box with −1). No call passes the Advice bit, and no other call passes a help value, so the Advice branch of a message box never runs. The button records start at 0x4af11c (12 bytes each: flag, result, label pointer); the flag is not read, the record's index is the bit number, and the label pointers are stored before WinMain by 0x45a699, the first entry (priority 32) of the run-time library's start-up table 0x4b41fc. Sixteen calls show a text formatted into a local buffer, and one (the TEN start, 0x45b3c0) picks its text by the start routine's result, −5 to −1.

[mghqw6rscwp.55780] U8.2 Event pictures and advisor video. Each event message has a picture and an advisor video situation (rules spec chapter Event messages: picture and advisor video). Current Events (U7.2) shows the 64 × 64 picture beside the text and plays the clip in the dialog's advisor box (0x454851, placed by control 99: the 148 × 148 picture at left + (width − 148) / 2, rounded toward zero, and top + 4; the transcript goes into control 5, which is moved to the picture's x, top + 156, 148 wide and the box's height − 164 high (0x454877-0x45490b), and stays empty for a clip with no transcript; a still picture shows when no video can play, in a window of its own (0x4546ad, class XenoWinG, control id 0x1c7) with no outline: four slots hold these windows (0x4a7618, with the owning dialog at 0x4a7628), a dialog's still window is reused by its later stills (the slot whose owner at 0x4a7628 is that dialog, 0x454720-0x454730), a slot is freed once its window no longer exists, and while all four hold other dialogs’ windows no still is drawn; the still’s window and the clip’s window, XenoVideo, can exist together at the same place, for example after a tutorial message opened while the game was minimized, when the clip could not play: the window made later lies below the other, neither has WS_CLIPSIBLINGS, a clip then played shows over the still at once, and a repaint of the dialog during the clip can put the whole still over it until the clip’s next changed frame, 0.1 to 1.0 seconds in 5 of 9 tries, with nothing of the still left afterward (Windows 11, 2026-12-18, clip window made first; the other order was not tried)). The Event Log (U7.1) shows the same picture numbers from the 32 × 32 table 0x483fcc. Clip choice and the advisor situations are in Assets: Videos.

[mghqw6rscwp.56299] U8.3 Help. Three ways in, all ending in the Deadlock Help dialog (10300, F37.3: a tree of 12 topics and 202 entries):

[mghqw6rscwp.56418] - Balloon help (F37.10): a balloon opens beside the cursor after it rests for 5 runs of the balloon step (0x4263d3): about a sixth of a second during play, when the step runs on the ticks of both 66 ms timers (F37.6); toolbar items show their tooltip name (U2.2). The balloon is a child window of the active window (GetActiveWindow), as wide and high as its text measures with DrawTextA (format 0x401, stock font 12) plus 10 pixels each way, placed at the pointer plus half the cursor's width and half its height (GetSystemMetrics 13 and 14, each halved and rounded toward zero) in that window's client coordinates; x is held to at most the client width less the balloon's width and y to at most the client height less its height, with no lower bound, so in a window smaller than the balloon it starts left of or above the client area (0x426280-0x4263a1). When the window cannot be made, only the debug line "Couldn't Create Balloon Help" is written (0x4263bb); the rest count is cleared as after an open, so the next try comes after 5 more still ticks. The balloon's paint (0x4260ee) fills the whole client area with a light gray rectangle (stock brush 1) framed in black (stock pen 7) and draws the text in black on a transparent background with stock font 12, from 4 pixels below the top; DrawTextA format 5 (centered and vertically centered without single line, 0x426185-0x426194) centers each line across only, since Windows ignores vertical centering without single line, so the text starts at the top edge plus 4.

[mghqw6rscwp.56564] - Right-click help (F37.7): on the map area, the stats bar parts (U2.4) and the toolbar buttons.

[mghqw6rscwp.56660] - Advice buttons in dialogs (F37.7 lists the topic each opens) and the Help button and menu.

### [mghqw6rscwp.80874] U9 Battle screen

[mghqw6rscwp.80891] The battle view (view 2, 0x47fa9c) replays one battle of this turn's list (F21, F37.6) in the map area, drawn like the settlement view (U5) of the battle's territory. It is opened only from the Combat Report (U7) and from its own Replay, Previous and Next buttons; the toolbar is the battle toolbar (U2.2). What each toolbar button does, the battle list and which battles can be watched are in F37.6; the menus grayed during a replay in F37.2. Sizes are in pixels.

[mghqw6rscwp.81356] U9.1 Entering (0x452e86, with a battle record of list 0x4d03c4; a record of 0 does nothing, 0x452e8d, and the Combat Report passes its search result 0x42f6c7 untested, so then no replay starts and the report's wait loop ends at once because the view is not 2, 0x4358ad-0x4358d1). The current view, selected territory and stats-bar setting are saved (0x57e83c, 0x57e840, 0x57e844) with the record's place in the list (0x57e84c); the frame counter 0x57e848 and the pause flag 0x57e838 are cleared. Then, in order:

[mghqw6rscwp.81654] - The advisor video window closes (0x4542a7). Toggle Units/Stockpiles is reset to units (0x47fa98 = 0) and Pause Battle is shown released (0x44c8c2: flag bit 1 cleared on the battle list's button with id 99). Every toolbar button is enabled (0x44c7df), then Previous (1) and Next (2) are disabled when there is no battle in that direction (0x44c867).

[mghqw6rscwp.82004] - The replay flag 0x478f44 is set, the field is set up from the record (0x42f7fc, F21), the view becomes 2, the stats-bar setting 0x47faf0 becomes 2 (parts 1–4 off, U2.4), and the battle's territory becomes the selected territory (record +2, territory number +0x1a).

[mghqw6rscwp.121060] - Field reset (0x42f7fc; closed in session 43, U13): the battle globals are set as at the real battle's start (0x42ee56: tick 0, end tick −1, side counts 0) and the battle generator 0x4d1864 gets the record's seed (record word +0, set per record at turn end, F23.3), so the re-run draws the same numbers. Land battle (record +0xb ≠ 0): the field is rebuilt from the settlement squares (0x42c2bd, terr +0x140); each battle building of the record (list +0x60) blocks its footprint (0x42b830(column, row, size): 3 × size − 1 cells each way, bits 3 in 0x4d10cc) and each fortification unit (unit table byte 11 = 10) a 2 × 2 block at its current cell (+0x19, +0x1a; 0x42f884-0x42f8a3), where the earlier run of the battle left it, read before the unit reset below puts its start cell back; since fortifications never move (.238452), that is its start cell. Sea or open-field battle: both field layers (0x4d10cc, 0x4d12b2, 486 bytes each) are cleared and the first is filled with 0x60 when the territory is ocean (terrain +0x21 = 0). Every unit of the record (list +0x58) is put back: alive, its starting side (+8 → +0x18), start cell (+0xc, +0xd → current and previous cell), start heading (+0xe → +0x1d), damage at the start (+0x10 → +0x1e), no target, move and fire countdowns recomputed (0x423eab, 0x423f19), failed moves 0; units that are not aircraft (unit table byte 17 ≠ 3) mark their cell (bit 1); defenders and attackers are counted again (0x4bfdd0, 0x4bfdcc; a unit counts as a defender when its starting side is the defending colony, record +0x6, and as an attacker otherwise, 0x42f979-0x42f998, while the real battle tests the attacking colony, record +0x8, 0x42bfe0-0x42c003, so a third colony's unit is counted on the other side; Formulas 21). The buildings are marked again with their damage (+8) set to 0, and the fortification cover map is rebuilt (0x42b876, F20.2).

[mghqw6rscwp.82270] - The window is laid out again (0x4253ce), which builds the field (U9.2); the combat music starts (0x44f557, Assets: audio) and the battle cries play (0x452815).

[mghqw6rscwp.82431] U9.2 The field (0x44b346, called by the window layout 0x424d2f while the view is 2; it replaces the settlement view's 0x44b0d5). The pointer is the hourglass while the field is built, then the arrow.

[mghqw6rscwp.82632] - Toolbar list 3, the battle list, is chosen (0x43be42).

[mghqw6rscwp.82688] - Size: a fixed 600 × 400 picture (0x44b01c; less if the picture buffer is smaller, U9.5). The grid center is X0 = 600 ÷ 2 = 300, Y0 = 400 ÷ 2 − 150 = 50 (0x577f6c, 0x577f70), so the 6 × 6 diamonds of U5.1 span x 0–600 and y 50–350, with 50 pixels free above and below. The scroll offset (0x480a78, 0x480a7c) is set to 0.

[mghqw6rscwp.83009] - Place: centered in the map area with a 12-pixel margin, left = (width − 24 − 600) ÷ 2 + 12, top = (height − 24 − 400) ÷ 2 + 12 (0x477edc, 0x477ee0; size 0x477ee4, 0x477ee8 = 600, 400). The stats bar is off, so the map area is the whole window below the toolbar.

[mghqw6rscwp.83271] - Ground (0x44aed7): the picture is drawn from the world picture around the territory's settlement cell (cell list +0x80, entry +0x74), taken one cell further right for a sea battle (record +0xb = 0), at the Settlement Detail level of F37.10 (0x449a6a selects the picture as the drawing surface without a surface slot, so the current surface number 0x4d2d80 keeps the previous surface's number, and sets the drawing clip box and the column clip box 0x4d1e58-0x4d1e64 of the world map pass to the whole picture (the column clip box’s right and bottom are the picture’s width and height, one past its last column and row, 0x449ac2-0x449ad1, where the world pass sets view x + width - 1 and view y + height - 1, U4.3; so the column draw 0x454d8d, which skips a column at or right of the right edge (0x454da4), covers the picture’s last pixel column; the bottom edge is read only by the world pass, 0x432ecb and 0x432f43), 0x449bd3 draws it; No Detail fills the whole picture, width × height bytes, with one palette entry by the terrain of the territory shown (0x577f7c +0x21): table 0x480c50 with its low two bits set, shade 3 (0x449bf6-0x449c21): ocean 67, plains 27, forest 59, swamp 75, mountains 35). Then every land square, in the drawing order of U5.2, gets a diamond outline in palette 11 (0x449e73: four lines through 0x43a425); water squares (type word +2 = 0xfff, Formulas 1) get none.

[mghqw6rscwp.83838] - Sprites: the moving-sprite list is emptied (0x4216fb: 150 slots of 64 bytes at 0x4bce8c, list head 0x4bce88), each unit in the battle gets its battle sprite (0x452d33; groups in Assets: images: the race group by unit type, 270–277 under Berserk or Juggernaut), and one animation step runs (0x421ac3(1)).

[mghqw6rscwp.84143] - The settlement ambience slots are stopped (0x44f3c6: each of the 3 slots still playing is ended, Assets: audio, Settlement ambience); the world view layout does the same.

[mghqw6rscwp.84315] U9.3 Playback (0x452f95, run on each tick of the map-area window's 66 ms timer 1 (0x42568e) by 0x4257c9, after the game step 0x444445 and before the turn countdown (0x43611a at 0x4257fa, T2), which runs also while Pause Battle is on; the main window's own 66 ms timer runs only the game step, 0x445297). On each timer tick, unless Pause Battle is on (0x57e838), the view is being switched (0x47802c) or the pop-up or dialog movie window 0x4a75fc is open (0x454219; an advisor box clip does not stop it), and while the battle has not ended (0x42f9eb):

[mghqw6rscwp.84574] - The changed-area rectangle 0x4bce78 is cleared (0x42192d) and the frame counter rises; every second frame (0x4a74e4 = 2, a constant) one battle tick runs (0x42fa99, F20.2) and the counter restarts.

[mghqw6rscwp.84773] - Every sprite takes one animation step (0x421ac3(1)), the field is drawn with the settlement view's passes (0x44a66f, U5.2; in the replay of a battle whose record byte +0xb is 0 (every battle at sea, every border battle and every fight between two invading colonies, on land too) only the picture and the moving sprites, 0x44a6ee-0x44a712; else the territory's buildings and the moving sprites by depth; no bonus icons on the squares during a replay, no colonist icons; the energy shortage icons are drawn in a replay too, from the live building records, 0x44aa8c-0x44aad5), and only the changed rectangle is repainted (InvalidateRect on the background window), then the movie window 0x4a75fc (0x4543dc; not the advisor box 0x4a75f8), which repaints nothing here: the map-area timer runs this step only when no movie window is open (0x4257da-0x4257e1), and nothing the step calls during a replay opens one.

[mghqw6rscwp.85141] - One battle tick therefore takes two frames, 2 × 66 = 132 ms, about 7.6 ticks a second, by the code. On Windows 11 it takes about 156 ms, as the recordings show: in a test program of our own a timer set to 66 ms came every 78.1 ms on average (120 ticks, 2026-12-23). A moving sprite glides between tick positions: its step per frame is the distance divided by (ticks × 2) (0x4522af-0x4522c5), ticks being one more than the move countdown just set for the step (0x42e934-0x42e93a).

[mghqw6rscwp.85356] - Once the battle has ended the frame routine does nothing and the last picture stays until a button is used.

[mghqw6rscwp.331380] Road traffic depth (0x451e85, after every placing and every move of a road walker, 0x451f00 and 0x45205b; W4): a walker's depth is its square's place × 100 + 1 (place from table 0x480a80), 1 more when its direction (record +0x4) is 1 or 2, so it is drawn early in its square's pass, before the square's trees, bonus icon, building and colonist figures (cuts D + 50, D + 75 and D + 99 in U5.2; colonist figures from D + 99 down, U5.4).

[mghqw6rscwp.212089] Battle sprite placement (0x4521dc(warrior, ticks); from the battle moves 0x42e706–0x42e964 and the start 0x452dd0; session 64). With no sprite (+0x24) nothing happens. The sprite's old rectangle goes to the changed area; its facing comes from the step mask +0x1d (0x451cfc), and with none (−1) it is facing 0 with no glide. Except for warheads (class 9) the facing becomes the frame set (+0x30) and the script restarts (0x4218ad(sprite, 0, 1)); defenses (class 10) get script 0x4aea00. The position is the warrior's third-square point (+0x19, +0x1a; defenses one third further each way; 0x451c64). With t ticks (t > 0) the step per frame is the table step ÷ (t × 2) (words +0x22, +0x24), the table step for facings 0–7 in 1/256 pixel being dx 4096, 8192, 4096, 0, −4096, −8192, −4096, 0 (0x4a74a4) and dy −2048, 0, 2048, 4096, 2048, 0, −2048, −4096 (0x4a74c4); with t = 0 it is 0. Then the depth (0x45208e; one less when t = 0) is set (0x4213ef): 30003 for units of movement type 3 (unit table byte +0x11, aircraft); for column third 18 or more, (row third ÷ 3 + 35) × 100 + 160 + T (35 is the constant 0x480b0c), which is the last entry, number 35, of the place table 0x480a80; otherwise square (row third ÷ 3) × 6 + column third ÷ 3, held to 0–35, gives its place × 100 + 60 (0x480a80), plus 15 for a defense, else plus T. T by (column third mod 3, row third mod 3), table 0x4a74e8: (0, 0) 0, (0, 1) 5, (0, 2) 20, (1, 0) 5, (1, 1) 0, (1, 2) 25, (2, 0) 20, (2, 1) 25, (2, 2) 30. Against the settlement passes' cuts (U5.2: D + 50, + 75, + 99) a unit is drawn after its square's trees and bonus icon, and before the building when T ≤ 15, after it otherwise.

[mghqw6rscwp.213681] Building hit (0x452ab9(field building, attacker type); session 64): a sprite of group 140 (0x8c) at the building's third point (bytes +6, +7), depth 30001, and sound 29 when the attacker is infantry or Command Corps (class 1 or 6), else 30, panned by the sprite's word +0xe, which is still 0 then, so as if the source stood at x 0 (0x452074, 0x44edba; rules spec .123968). It runs only in battle playback (0x478f44), and the effect and sound come before the building's damage (0x42ebd0, then 0x42d137 at 0x42ebdd), whereas a unit hit's effect comes after the damage (0x42ed41). A null building writes 'NULL building in CreateBldgHit' to DEBUG.TXT.

[mghqw6rscwp.85465] U9.4 Toolbar buttons on screen (rules in F37.6).

[mghqw6rscwp.85515] - Replay Battle (0x452ff6): Exit, then Entering again with the same record (U9.1), so the music, cries and field start over.

[mghqw6rscwp.85639] - End Battle (0x453013; does nothing when the battle is already over, 0x453016-0x45301d): runs the remaining ticks with nothing drawn until the end (0x42f9eb, 0x453030-0x45303e), though each tick still makes its playback effects: their sounds all start within this one call, and their sprites, which only their own animation step frees and none runs between the ticks, or, for one attached to a unit’s sprite, that unit’s leaving the field (0x42e463) or, for an aircraft, a warhead or a ship only, its destruction (0x42d0a2-0x42d0bd; 0x421841), stay (up to the 149-sprite limit) and appear in the one frame drawn below, stops the Juggernaut engine loops (0x4529e9), then draws one frame as in U9.3.

[mghqw6rscwp.85812] - Pause Battle (0x45306a): a toggle button; while it is pressed the frame routine is skipped. End Battle does not look at it (0x453013): pressed while the replay is paused, it still runs the battle to its end and draws the last frame, and Pause Battle stays pressed.

[mghqw6rscwp.85905] - Previous Battle and Next Battle (0x453072, 0x45309f): Exit first, then Entering for the battle found; with none found the player is left in the view saved on entry (not reached: the replay start disables each button when the same search from the same battle finds none, 0x452ee5-0x452f0a, and a disabled button does not run, 0x44c4b9; the developer see-all switch 0x4d1d14 changes the search and the disabling alike, from the code).

[mghqw6rscwp.86176] - Exit Battle Report (0x452f5a): stops the Juggernaut engine loops (0x4529e9), clears the replay flag and the record, restores the saved view, selected territory and stats-bar setting, and returns to the race music (0x44f52c). During a turn countdown it shows the seconds (U2.3, id 23).

[mghqw6rscwp.86462] U9.5 Picture buffer (0x44af6c, when play begins, 0x4427b4: the start of play 0x44279a takes it after putting the game menu bar on the main window, which the program start has already made, 0x440ce2). The settlement and battle picture ("Back Buf", 0x480a70) is the screen width (0x4dd8ec) by min(1280, screen height − caption − menu bar − toolbar height 0x577f8c) pixels; the battle field is cut to that height when it is under 400. If that buffer cannot be had, "Back Buf 2" of 256,000 bytes is used as 640 × 400 (0x577f80, 0x577f84); if that fails too, the start of play shows the box "Out of Memory Error" ("There is not enough memory to run the game." and, after a blank line, "Try playing Deadlock in a lower screen resolution or on a smaller map."; texts 0x4a5a7e and 0x4a5a92 through 0x4a16c8 and 0x4a16cc; OK only, no advice button, picture group 014 frame 0; 0x4428af-0x4428c4) and sets the quit flag 0x4dd918 (0x4428c9), which both callers test next (0x443103, 0x438795): the main window keeps the menu bar but gets no child windows.

### [mghqw6rscwp.126796] U12 Screenshots

[mghqw6rscwp.126812] Captures of the running game (DEADLOCK.exe v1.31, GOG) taken with computer use on 2026-12-03 and, for the rows dated so, 2026-12-18: the game window in windowed mode on a 1024 × 768 display, title bar included; the files are in Deadlock Tools\screens. The first 14 rows were taken in session 46, the other rows dated 2026-12-03 in session 47. Frame = the group 014 picture the capture shows (U10.6), where the file shows one. Message boxes come from 0x45a5fc: flags 4 use template 10402, flags 6 template 10401. The .jpg files, all dated 2026-12-18, have colors that are close, not exact, and the .png files dated 2026-12-18 are exact and show only the dialog (the dialogs 8975, 8980, 9100, 9200 and the two 10400 network boxes were opened through the start menu’s hidden button, F29.3); the .jpg files include group 014 frame 6 (the Advice box of the Combat Report picker) and frame 21 (the Skirineen No Technologies Are Available box). Frames 7, 16, 18 and 20 have no users (U10.6). Unit Orders 12900 did not open on a single click on a unit.

<!-- table mghqw6rscwp.127523 rows mghqw6rscwp.127524 mghqw6rscwp.127591 mghqw6rscwp.127660 mghqw6rscwp.127738 mghqw6rscwp.127814 mghqw6rscwp.127920 mghqw6rscwp.128001 mghqw6rscwp.128122 mghqw6rscwp.128219 mghqw6rscwp.128326 mghqw6rscwp.128404 mghqw6rscwp.128481 mghqw6rscwp.128636 mghqw6rscwp.128756 mghqw6rscwp.128855 mghqw6rscwp.128943 mghqw6rscwp.129010 mghqw6rscwp.129075 mghqw6rscwp.129148 mghqw6rscwp.129225 mghqw6rscwp.129294 mghqw6rscwp.129361 mghqw6rscwp.129455 mghqw6rscwp.129551 mghqw6rscwp.129662 mghqw6rscwp.129764 mghqw6rscwp.129840 mghqw6rscwp.129935 mghqw6rscwp.130032 mghqw6rscwp.130124 mghqw6rscwp.130224 mghqw6rscwp.130375 mghqw6rscwp.130487 mghqw6rscwp.130624 mghqw6rscwp.130751 mghqw6rscwp.130914 mghqw6rscwp.131032 mghqw6rscwp.131135 mghqw6rscwp.131239 mghqw6rscwp.131360 mghqw6rscwp.131467 mghqw6rscwp.131553 mghqw6rscwp.426338 mghqw6rscwp.426442 mghqw6rscwp.426519 mghqw6rscwp.426597 mghqw6rscwp.426718 mghqw6rscwp.426830 mghqw6rscwp.426934 mghqw6rscwp.427040 mghqw6rscwp.427136 mghqw6rscwp.427214 mghqw6rscwp.427302 mghqw6rscwp.427425 mghqw6rscwp.427534 mghqw6rscwp.427622 mghqw6rscwp.427715 mghqw6rscwp.427822 mghqw6rscwp.427904 mghqw6rscwp.427990 mghqw6rscwp.428082 mghqw6rscwp.428181 mghqw6rscwp.430818 mghqw6rscwp.430925 mghqw6rscwp.431067 mghqw6rscwp.431163 mghqw6rscwp.431236 mghqw6rscwp.431337 mghqw6rscwp.431498 mghqw6rscwp.431600 mghqw6rscwp.431699 mghqw6rscwp.431797 -->
| File | Dialog or screen | Frame | Notes | Resolution | Windowed | Date |
| --- | --- | --- | --- | --- | --- | --- |
| 8900_start.png | 8900 start menu | — | — | 1023 × 765 | Yes | 2026-12-03 |
| 9000_game_options.png | 9000 Game Options | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 9700_planet_type.png | 9700 Planet Type | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 9750_world_creation.png | 9750 World Creation | — | Reached by Custom in 9700 | 1024 × 768 | Yes | 2026-12-03 |
| 9800_select_race.png | 9800 Select Your Race | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 9850_approaching_gallius.png | 9850 Approaching Gallius IV | — | At 98 %; picture area black | 1024 × 768 | Yes | 2026-12-03 |
| 9875_select_landing_site.png | 9875 Select Your Landing Site | — | — | 1024 × 768 | Yes | 2026-12-03 |
| main_landing_portrait.png | World map with the advisor box | — | After landing | 1024 × 768 | Yes | 2026-12-03 |
| main_screen.png | World map (main screen) | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 10000_about_014f19.png | 10000 About Deadlock | 19 | — | 1024 × 768 | Yes | 2026-12-03 |
| 10402_combat_no_battles_014f8.png | 10402 "Good News" | 8 | Combat Report 0x4357dc with no battle (title 0x4a15cc, message 0x4a15d0) | 1024 × 768 | Yes | 2026-12-03 |
| 10402_events_none_014f8.png | 10402 "Event Log" | 8 | Event Log 0x4371e8 with no event (0x47d3e2) | 1024 × 768 | Yes | 2026-12-03 |
| 18000_game_options_view_014f9.png | 18000 Game Options (view) | 9 | 0x433420 | 1024 × 768 | Yes | 2026-12-03 |
| 10250_research_assign.png | 10250 Assign Research Project | — | — | 1024 × 768 | Yes | 2026-12-03 |
| menu_file.png | File menu (U3) | — | — | 1024 × 768 | Yes | 2026-12-03 |
| menu_map.png | Map menu (U3) | — | — | 1024 × 768 | Yes | 2026-12-03 |
| menu_reports.png | Reports menu (U3) | — | — | 1024 × 768 | Yes | 2026-12-03 |
| menu_diplomacy.png | Diplomacy menu (U3) | — | — | 1024 × 768 | Yes | 2026-12-03 |
| menu_taxes.png | Taxes menu (U3) | — | — | 1024 × 768 | Yes | 2026-12-03 |
| menu_help.png | Help menu (U3) | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 10300_help_contents.png | 10300 Deadlock Help | — | Contents page | 1024 × 768 | Yes | 2026-12-03 |
| 10300_help_interface.png | 10300 Deadlock Help | — | Interface page | 1024 × 768 | Yes | 2026-12-03 |
| 13100_personal_settings_014f9.png | 13100 Personal Settings | 9 | Picture 0x45d71a | 1024 × 768 | Yes | 2026-12-03 |
| 14500_message_viewing_options.png | 14500 Message Viewing Options | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 13400_statistics.png | 13400 Statistics | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 13600_send_message_014f11.png | 13600 Send Message | 11 | 0x45d250 | 1024 × 768 | Yes | 2026-12-03 |
| 11000_set_tax_rates_014f17.png | 11000 Set Tax Rates | 17 | 0x45e701 | 1024 × 768 | Yes | 2026-12-03 |
| 13000_choose_your_poison.png | 13000 Choose Your Poison | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 13900_black_market_resources.png | 13900 Black Market Resources | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 13050_trading_materials_buy_014f15.png | 13050 Trading Materials | 15 | Title "Purchasing steel"; draw 0x426f31 → 0x426f51 | 1024 × 768 | Yes | 2026-12-03 |
| 10402_sell_refusal_014f14.png | 10402 message box | 14 | 0x426b66, message 0x4a1468 | 1024 × 768 | Yes | 2026-12-03 |
| 10250_skirineen_tech_for_sale.png | 10250 (Skirineen technology for sale) | — | Opener 0x45dc91 (procedure 0x4279cc), lParam 0; the call in 0x4275ed (template push 0x427672, lParam 0x11) opens 10250 as Assign Research Project | 1024 × 768 | Yes | 2026-12-03 |
| 9875_skirineen_spy_report.png | 9875 template (Skirineen spy report) | — | 0x45dcfb, proc 0x426593 | 1024 × 768 | Yes | 2026-12-03 |
| 10402_no_units_available_014f13.png | 10402 message box | 13 | Purchase Arms (12700, proc 0x427f24): init 0x427c82 refuses at 0x427ca9 | 1024 × 768 | Yes | 2026-12-03 |
| 10402_morale_no_population_014f9.png | 10402 message box | 9 | 0x4338ee, message 0x4a1610 | 1024 × 768 | Yes | 2026-12-03 |
| 18300_territory_morale_014f10.png | 18300 Territory Morale | 10 | 0x433864 | 1024 × 768 | Yes | 2026-12-03 |
| settlement_view.png | Settlement view | — | Demolish Building tooltip shown | 1024 × 768 | Yes | 2026-12-03 |
| 10402_colonist_empty_square_014f11.png | 10402 message box | 11 | 0x433d57, message 0x4a1578 | 1024 × 768 | Yes | 2026-12-03 |
| 10401_demolish_confirm_014f12.png | 10401 message box | 12 | 0x433a76, flags 6 | 1024 × 768 | Yes | 2026-12-03 |
| 12800_select_building.png | 12800 Select Building | — | — | 1024 × 768 | Yes | 2026-12-03 |
| 10402_setdown_occupied_014f12.png | 10402 message box | 12 | 0x435e0a refusal, one of six that all use 0x481b9c | 1024 × 768 | Yes | 2026-12-03 |
| O069_dialog_12500.jpg | 12500 City Center Production | — | Empty unit queue | 1024 × 768 | Yes | 2026-12-18 |
| O070_dialog_12700.jpg | 12700 Build Unit | — | — | 1024 × 768 | Yes | 2026-12-18 |
| O071_dialog_12900.jpg | 12900 Unit Orders | — | — | 1024 × 768 | Yes | 2026-12-18 |
| O072_dialog_14100_transfer.jpg | 14100 Transfer Materials | 14 | Transferring Materials form | 1024 × 768 | Yes | 2026-12-18 |
| O072_dialog_14100_sell.jpg | 14100 Transfer Materials | 14 | Selling Materials form | 1024 × 768 | Yes | 2026-12-18 |
| O073_dialog_10150.jpg | 10150 Events for turn N | — | Battle report message | 1024 × 768 | Yes | 2026-12-18 |
| O074_dialog_10100.jpg | 10100 Event Log | — | Six entries, the first selected | 1024 × 768 | Yes | 2026-12-18 |
| O075_dialog_10200.jpg | 10200 Oolan’s Advice | — | Tutorial message | 1024 × 768 | Yes | 2026-12-18 |
| O076_dialog_10500.jpg | 10500 save prompt | — | — | 1024 × 768 | Yes | 2026-12-18 |
| O077_battle_start.jpg | Battle view | — | Start of a replay | 1024 × 768 | Yes | 2026-12-18 |
| O077_battle_end_wreck.jpg | Battle view | — | After the fight, the destroyed Colonizer a wreck | 1024 × 768 | Yes | 2026-12-18 |
| O078_combat_reports_picker.jpg | 9875 template (Combat Reports) | — | One battle | 1024 × 768 | Yes | 2026-12-18 |
| O079_world_view_top_down.jpg | World view, top-down | — | — | 1024 × 768 | Yes | 2026-12-18 |
| O082_dialog_18200.jpg | 18200 Custom Difficulty Settings | — | — | 1024 × 768 | Yes | 2026-12-18 |
| O083_dialog_10400.jpg | 10400 (construction-site box) | — | Factory, iron 0/50 | 1024 × 768 | Yes | 2026-12-18 |
| O084_dialog_12600.jpg | 12600 Farm Production | — | — | 1024 × 768 | Yes | 2026-12-18 |
| O086_picker_advice.jpg | 10402 message box | 6 | 0x457ef3 | 1024 × 768 | Yes | 2026-12-18 |
| O086_skirineen_no_units.jpg | 10402 message box | 13 | 0x427ca9 | 1024 × 768 | Yes | 2026-12-18 |
| O086_skirineen_no_technologies.jpg | 10402 message box | 21 | 0x42779f | 1024 × 768 | Yes | 2026-12-18 |
| O087_dialog_13100.jpg | 13100 Personal Settings | 9 | — | 1024 × 768 | Yes | 2026-12-18 |
| 8800_command_code_input.png | 8800 Command Code Input | — | Opened with Ctrl+F1 | 284 × 125 | Yes | 2026-12-18 |
| 8975_multi_player_setup.png | 8975 Multi-Player Setup | 3 | The group boxes cover the choices (mghqw6rscwp.422066) | 412 × 250 | Yes | 2026-12-18 |
| 9100_modem_serial.png | 9100 Modem/Serial Link Configuration | — | — | 480 × 326 | Yes | 2026-12-18 |
| 8980_enter_name.png | 8980 Enter Name | — | — | 297 × 149 | Yes | 2026-12-18 |
| 10400_initializing_network.png | 10400 (Initializing Network box) | 2 | — | 377 × 244 | Yes | 2026-12-18 |
| 10400_waiting_for_more_players.jpg | 10400 (Waiting for More Players box) | 2 | Hosting over Network (LAN), 7 players, nobody joined | 1024 × 768 | Yes | 2026-12-18 |
| 9200_join_network_game.png | 9200 Join a Network Game | — | No games found | 318 × 193 | Yes | 2026-12-18 |
| 9000_list_open.png | 9000 Game Options | — | Racial Abilities list open | 643 × 361 | Yes | 2026-12-18 |
| 9000_button_held.png | 9000 Game Options | — | Advice button held down | 643 × 361 | Yes | 2026-12-18 |
| 13100_covered_controls_repainted.png | 13100 Personal Settings | 9 | Not what a player sees: the covered lines and volume readouts painted again from outside the game (mghqw6rscwp.422066) | 547 × 323 | Yes | 2026-12-18 |

## See also

Blocks of other systems that name this system's rules or code:

- [.16959] system 1, Game setup: The host picks these before the game starts. The Tag column says which are ... (names 0x459273)
- [.149157] system 2, Turn structure: T2 / Optional timers: Auto End starts a countdown at both network sync points ... (names 0x4257c9, 0x454219, F37.6)
- [.149529] system 2, Turn structure: T4 / Start of game: each player picks a race (command 47, 0x45bc7c), then ... (names 0x45b834, 0x45bb67)
- [.150875] system 2, Turn structure: T8 / Network commands: types 2, 3, 9, 12, 49–52 and 55–59 only run ... (names 0x4423ce, F37.1)
- [.153048] system 3, World map and territories: W4 / Resources move between territories for a shipping fee set by the route ... (names 0x425168, 0x43159b, 0x432438, 0x4327ad)
- [.158373] system 4, Resources and transport: R6 / Moving resources by hand (command 37, code 0x443bb7): an amount of one ... (names 0x434904)
- [.158645] system 4, Resources and transport: R7 / Selling to another colony (commands 38–40, code 0x443c1e): the seller drags resources ... (names 0x434904, 0x44fc4d, 0x44fd5f)
- [.160168] system 5, Colonists: population, labor, morale, taxes: P5 / Unhappy colonists don't work; they stay home in the housing (P2, B11). ... (names 0x44ab43, 0x44ac60, settlement view)
- [.161618] system 5, Colonists: population, labor, morale, taxes: P11 / Morale is a running percentage per territory (Formulas 6). The happy and ... (names 0x44ac60, settlement view, toolbar)
- [.162508] system 6, Buildings: B3 / Every working building has up to five production bars, for example a ... (names 0x456b03, 0x457318)
- [.163286] system 6, Buildings: B5 / A building can be shut down and turned on again (command 26, ... (names 0x457318, 0x4578e6, 0x45b3d0, F37.9)
- [.163903] system 6, Buildings: B8 / Unit queues (commands 23 and 24; code 0x429696, 0x4297cc, 0x4298d5). Each unit-building ... (names 0x4436ab, 0x4479df, 0x447db0, 0x457318)
- [.166011] system 6, Buildings: B12 / Moving workers (command 29, 0x4284af): one worker moves from one building to ... (names F37.12)
- [.166551] system 6, Buildings: B15 / Building settings (command 26, 0x428525): shut down or turn on (B5), the ... (names 0x45577f, 0x4557b6)
- [.31166] system 7, Technologies: 4 / Orbital Surveillance System / 500 / Rocketry / Anti-Colony Assault Silo; seen ... (names settlement view)
- [.168385] system 8, Military units: U10 / Unit orders (command 17, 0x446356): each unit has a battle order, a ... (names 0x45615a, 0x4564a2, 0x456535)
- [.36228] system 9, Movement, combat and missions: Battles play out automatically on the settlement grid after the turn ends; you set ... (names 0x452f95, 0x453013)
- [.41229] system 10, Diplomacy, black market and random events: - Send canned or custom messages (insult, threaten, brag, complain) to any players; each ... (names 0x42abf6, 0x42aefc)
- [.41312] system 10, Diplomacy, black market and random events: - Sell resources to another colony at a price you set; if they accept, ... (names 0x45541a)
- [.42753] system 11, Victory: You win by owning the agreed number of territories with a finished City Center, ... (names Current Events)
- [.51342] system 5, 4. Population growth and housing: - New population = pop + pop × growth % / 100; +20 extra ... (names F37.8)
- [.220904] system 8, 12. Moving on the world map (answers M2): F12.1 When a move is allowed (Exe; move order 0x422886, route search 0x422f9c and ... (names F37.13)
- [.79735] system 10, 14. Black-market scandals: Skirineen prices (code). Information on a territory costs 25 credits (picked in the Skirineen ... (names 0x42670a, Oolan)
- [.425031] system 10, 14. Black-market scandals: Skirineen technology offers (code; dialog init 0x42777d, commands 0x427824, list 0x4273be). The list is ... (names 0x42777d, 0x427824)
- [.426029] system 10, 14. Black-market scandals: Where a bought mercenary may land (landing dialog init 0x427181, commands 0x427211; marking 0x427018): ... (names 0x427181, 0x427211)
- [.60021] system 10, 15. Random events: - The other events (romance, rainstorms, loyal infantry, hurricanes, sea beasts, tidal waves, solar ... (names 0x437021, 0x47a8a0)
- [.229273] system 1, 18. Building the world map: F18.1 Planet Type presets and setup limits (Exe; Planet Type dialog 0x43d7fc, presets also ... (names 0x45ead6)
- [.431347] system 1, 18. Building the world map: Game Options dialog (dialog 9000; init 0x459273, commands 0x45957c). Number of Players: Two to ... (names 0x45915c, 0x459273)
- [.445891] system 1, 18. Building the world map: F18.2 Building the world map as the code runs it (Exe; 0x439737, with the ... (names 0x44252a)
- [.447331] system 1, 18. Building the world map: - Leftovers: if the 20th sweep still met a free block (even one it ... (names 0x42f361, 0x44b434, 0x44b58f)
- [.448687] system 1, 18. Building the world map: - Records (0x43c170): every territory record from 0 to the count, both included (0x43c27d; ... (names 0x431484, 0x4329c5, 0x438944)
- [.64005] system 3, 19. Water: - Placement errors the game checks, in order (0x428f5b): an ocean territory (reported as ... (names F37.12)
- [.470621] system 3, 19. Water: - Choosing a building (Start Construction, Select Building dialog 12800, 0x45c074, list 0x45bfc7): the ... (names 0x436018)
- [.463555] system 3, 19. Water: - Setting down a building (0x435e0a, the click with a building on the cursor): ... (names 0x430a1d, 0x430a38, 0x436018, 0x44d4b6)
- [.65759] system 9, 20. How a battle runs: Randomness: battles use their own random-number sequence, separate from the rest of the game. ... (names 0x437021)
- [.239456] system 9, 20. How a battle runs: - Who joins. In a territory's normal battle on land (settlement field flag set, ... (names 0x42b830)
- [.258868] system 9, 20. How a battle runs: - Messages. If every unit in the battle is a warhead, or no unit ... (names 0x437021)
- [.65958] system 9, 21. How battles are shown (Combat Report): Battles are calculated instantly at the end of the turn; nothing is recorded frame ... (names 0x452f95, settlement view)
- [.841188] system 4, 22. Shipping costs (answers R5): Collect Material keeps a current supplier for each receiving territory (+0x6c8) with its price ... (names 0x444316)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x4371aa, 0x43727e, 0x44236c, 0x44265d)
- [.200012] system 2, 23. End-of-turn order (answers T6): - From turn 2 on, Time Dilation pays out (0x44dc78, Formulas 16): each territory ... (names 0x435b18, settlement view)
- [.207948] system 2, 23. End-of-turn order (answers T6): Construction and unit building come in pass 1. They run before food and energy ... (names F37.12)
- [.241982] system 2, 23. End-of-turn order (answers T6): What the levels allow: at 1 or more the territory's owner (or its terrain, ... (names 0x43161d, 0x432b3a, 0x44a387, 0x45803b)
- [.216969] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.2 What the victory check counts (Exe, 0x453109, run by the victory check 0x453338 ... (names F37.11)
- [.938308] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.5 The game’s end after a win or a defeat (Exe). The victory check ... (names 0x43235c, 0x4364c0, Current Events)
- [.435527] system 10, 27. Mission effects: F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk ... (names 0x437021, 0x444853)
- [.76777] system 5, 28. Riots and defections: - Riots: below the race's riot threshold (row 21 of the working race table ... (names 0x44ac60, settlement view, toolbar)
- [.188461] system 5, 28. Riots and defections: F28.3 Defections (Exe, 0x4401ae, 0x440114). The roll is a random number below 100 against ... (names 0x437021)
- [.227714] system 1, 29. Setup options from the code: - Order: players pick one at a time. The first picker is random ("SelectInit", ... (names 0x45b834)
- [.227875] system 1, 29. Setup options from the code: - Where a human may land: before each pick, every ocean territory, every territory ... (names 0x45c8e5)
- [.397667] system 1, 29. Setup options from the code: Custom Difficulty Settings (Exe; dialog 18200, proc 0x459008): check box n stands for bit ... (names Oolan)
- [.248312] system 1, 29. Setup options from the code: - These values are replaced by DEADLOCK.PRF from the game folder at startup (main-routine ... (names 0x43cb4e)
- [.571044] system 16, 29. Setup options from the code: - Layout of DEADLOCK.PRF (Exe; filled by 0x43ccf8, applied by 0x43ce4f; written with CREATE_ALWAYS ... (names 0x47fafc)
- [.249177] system 1, 29. Setup options from the code: - A game launched from Mplayer takes these options from the registry instead (0x410b80), ... (names message box)
- [.249289] system 1, 29. Setup options from the code: - The tutorial's setup (0x44d018, F37.12) sets its own: 2 players, 5 City Centers, ... (names F37.12)
- [.422007] system 1, 29. Setup options from the code: - Start: launched with MPLAYER on the command line (0x442e1d), setup starts at state ... (names 0x43cc73, message box)
- [.422294] system 1, 29. Setup options from the code: - Start menu (dialog 8900, 0x43d264; buttons in F37.4). Opening it ends any tutorial ... (names 0x44d0f5, F37.12, F37.4)
- [.423207] system 1, 29. Setup options from the code: - Memory check (0x43c89c): when the world has more than 900 blocks (width × ... (names 0x45a6cc)
- [.423684] system 1, 29. Setup options from the code: - Multi-Player Setup (dialog 8975, 0x43d43f): Start New Game or Join Game, over Network ... (names 0x43cc73, 0x459d68)
- [.428165] system 2, 30. Random-number generator: The second is the runtime library's (seed 0x4b3e44, 64 bits; 0x4636fc): seed = seed ... (names 0x438944, 0x4423ce, 0x44252a, settlement view)
- [.496108] system 2, 30. Random-number generator: From turn 20 on, a copy check (0x42fe65) draws one number from the first ... (names 0x4257c9, 0x444445, F37.6)
- [.729853] system 2, 30. Random-number generator: Sounds, music and battle playback draw from the first generator as follows. Every battle ... (names 0x4257c9, 0x44aed7, 0x44b0d5, 0x44b346)
- [.740024] system 2, 30. Random-number generator: Animation scripts draw from the first generator too: in each animation step (0x421ac3, called ... (names 0x425168, 0x44ac60, settlement view)
- [.87638] system 12, 33. How the original computer players work: Personalities. Each computer player is one of five built-in personalities, set by its player ... (names 0x43d0a8)
- [.88062] system 12, 33. How the original computer players work: - Minister 4, research: the code names it the Tech minister (minister table 0x470b88 ... (names 0x414af8)
- [.88396] system 12, 33. How the original computer players work: - Names: the code's Minister Stats debug dialog (dialog 5000, filled slot by slot ... (names 0x414af8)
- [.298050] system 12, 33. How the original computer players work: - The allocator counts the colony's stocks (0x4435f8 at 0x412ab8: each of the eleven ... (names 0x4435f8)
- [.343381] system 12, 33. How the original computer players work: - Computer diplomatic notices (0x42b204 with a3 = −1, sent as command 16, shown ... (names 0x42aefc, message box)
- [.490157] system 12, 33. How the original computer players work: - Computer message queue (0x4bf91c; queue 0x42b204(sender, recipients mask, kind, a4–a7), show 0x42b384, clear ... (names 0x430a58, 0x454219, message box)
- [.344005] system 12, 33. How the original computer players work: - Territory counts (0x4206f5, before each computer player p's turn, p as viewer; run ... (names 0x4253ce, 0x44c27b, 0x44dd4f, 0x45803b)
- [.364794] system 12, 33. How the original computer players work: - Setup (Exe; personality table 0x470b10; setups Senator Bob 0x4115ba, William the Cool 0x4117b0, ... (names F37.1)
- [.376168] system 12, 33. How the original computer players work: - Message reactions (Exe; personality-table slot 6: Psycho Psusie 0x415138, the other four 0x4153dd). ... (names 0x437021)
- [.90040] system 2, 34. Turn order and ties between players: - During planning, each order takes effect at once on the machine where it ... (names 0x444445)
- [.93977] system 14, Buildings: Frame 0 of every building group is the whole building (Airport, group 22: 158 ... (names 0x436018, 0x47d9a0)
- [.99814] system 14, World map: 012 / Road pieces / 16 / Road pieces on a settlement's squares, chosen ... (names 0x449e13, settlement view)
- [.99897] system 14, World map: 013 / Road and Hoverway overlays (large) / 6 / World-map roads between the ... (names 0x43159b)
- [.100372] system 14, Settlement view: 002 / Flat-building pictures / 2 / Flat-building pictures only, while Show Flat Buildings ... (names settlement view)
- [.100462] system 14, Settlement view: 003 / Grid hatch tile / 1 / Hatched 32 × 32 tile drawn ... (names 0x43134d, 0x44bf9e, settlement view, toolbar)
- [.101394] system 14, Settlement view: 101 / Ground features / 16 / Ground decals of rough squares (frames 2–7 ... (names 0x44a1d3)
- [.101462] system 14, Settlement view: 102 / Trees / 8 / Trees: lightly wooded squares frames 0–3, densely wooded ... (names 0x44a1d3)
- [.101550] system 14, Effects: 103 / Small debris / 8 / Small debris/sparks; in the code, the traffic ... (names 0x451f0a)
- [.101594] system 14, Effects: 104–110 / World-map settlement markers (one group per race, race order; entry 0x479950 + ... (names 0x432b3a, 0x44b63f, 0x481a5c)
- [.101719] system 14, Effects: 111–117 / World-map settlement markers, top-down view (one group per race, race order; entry ... (names 0x43161d)
- [.102353] system 14, Effects: 140 / Tiny effect / 4 / Watched battle: a shot that hits a ... (names 0x452ab9)
- [.102686] system 14, Interface: 001 / Building icons and race portraits / 72 / Small building icons (frames ... (names 0x4586fe, toolbar)
- [.102878] system 14, Interface: 004 / Toolbar buttons (small) / 25 / Main toolbar button icons, 22 × ... (names 0x44c180, toolbar)
- [.102959] system 14, Interface: 005 / Toolbar buttons (large) / 25 / Main toolbar button icons, 30 × ... (names 0x44c180, toolbar)
- [.103162] system 14, Interface: 008 / Resource icons / 10 / Resource icons: 0 wood, 1 energy, 2 ... (names 0x44a33f, settlement view)
- [.103268] system 14, Interface: 011 / Digits / 20 / Digits of the toolbar’s countdown: frames 0–9, and ... (names 0x44be48, toolbar)
- [.103374] system 14, Interface: 017 / Dots / 2 / Rank badges on world-map unit icons, frame rank ... (names 0x43122f)
- [.103408] system 14, Interface: 018 / Selection boxes / 2 / Frame 0: frame around the selected unit’s ... (names 0x430c82)
- [.103471] system 14, Interface: 019 / Status icons / 5 / World-map territory icons: 0 Shipyard or Hydroport, ... (names 0x43161d, 0x4318af, 0x431a70, 0x432b3a)
- [.103551] system 14, Interface: 021 / Scroll arrows / 2 / Minus (frame 0) and plus (frame 1) ... (names 0x426f31, 0x456cae)
- [.103810] system 14, Artwork: 009 / Space backgrounds / 3 / Background of the stats bar’s Production part: ... (names 0x4247b3)
- [.104019] system 14, Artwork: 015 / Advice topic paintings / 12 / Paintings shown in the advisor / ... (names Oolan)
- [.104242] system 14, Buildings: which images each building uses: From the building table in the exe. Settlement sprite = group drawn in the ... (names 0x456cae, 0x4586fe, 0x45b442, 0x45c28d)
- [.109126] system 15, Videos: All 1,413 Smacker videos are MP4 in videos/<folder>/<original name>.mp4. Folders: CH ChCh-t, CY Cyth, ... (names Current Events, Oolan)
- [.109765] system 15, Race advisor situations: Files are <folder>/<race letter><code><variant>.mp4 (race letters C, Y, H, M, R, T, U). Clip ... (names 0x42b5d8)
- [.111250] system 15, Race advisor situations: 13 / Research advisor: opened / CURR / 3/3/3/3/3/3/3 / research dialog opened by ... (names 0x43561d)
- [.111548] system 15, Race advisor situations: 17 / Research advisor: what next? / TECH / 3/3/3/3/3/3/3 / research dialog opened ... (names 0x436b07, 0x436c04, 0x436c85)
- [.112221] system 15, Race advisor situations: 25 / Reaction to the Surrender command / 3 picked clips per race / ... (names 0x435c8f)
- [.113352] system 15, Race advisor situations: 39 / Diplomacy message: Custom / CUST / 4/4/4/4/4/4/4 / custom diplomacy message: the ... (names 0x42abf6, 0x42aefc)
- [.276379] system 15, Race advisor situations: How advisor clips play (Exe; pick 0x42a970, show 0x454851, video window 0x4542ec, idle loop ... (names 0x444445, F37.1, Oolan)
- [.278074] system 15, Skirineen trader (SK): Skirineen clips (Exe; answers GAP-26). Situation 3 plays when the black market opens by ... (names 0x427181, 0x427211, 0x42777d, 0x427824)
- [.115091] system 15, Oolan the narrator (NA): Narrator idle loops are MISC NIDLEA–E. Tutorial clips are named by the tutorial records ... (names 0x42b5d8, 0x43b4d7, 0x44d2cf, 0x47d9a0)
- [.278820] system 15, Oolan the narrator (NA): Oolan's clips by situation (Exe; answers GAP-26): 2 (NOPEN) plays when an advice topic ... (names 0x435a8b, F37.1, Oolan, toolbar)
- [.115540] system 15, Shared movies (MISC): RACE_CH, RACE_CY, RACE_HU, RACE_MA, RACE_RE, RACE_TA, RACE_UV / Race showcase on the race-selection screen ... (names 0x45b95f, 0x45c6c7)
- [.115819] system 15, Shared movies (MISC): <letter>HEADA, <letter>IDLEA–E, <letter>TAILA / Idle loop of the advisor window for each race (C, ... (names 0x42b5d8)
- [.268103] system 14, Shared movies (MISC): Technology paintings (Exe; Research dialog 0x45aa34, also 0x427324; draw 0x43b39b). Technology n, by its ... (names 0x427324, 0x45aa34)
- [.270416] system 14, Shared movies (MISC): Planet paintings (Exe; Planet Type dialog proc 0x43d678, start menu proc 0x45e01e; draw 0x43acea). ... (names 0x43d678, 0x45e01e, 0x45ec40)
- [.123644] system 15, How sounds are played: - Sound numbers. The game refers to sounds by number 0–87 through a table ... (names F37.10)
- [.123867] system 15, How sounds are played: - Pitch. Battle sounds and the settlement ambience sounds play at a random 85–114% ... (names settlement view)
- [.123968] system 15, How sounds are played: - Pan. Battle sounds are panned by where the source is on the battle ... (names 0x4216fb, 0x452ab9)
- [.125096] system 15, Battle sounds: Unit destroyed: infantry (Militia included), Sea Transport, Command Corps, Scout or Colonizer (0x452b50, by ... (names 0x4216fb)
- [.125594] system 15, Battle sounds: A Juggernaut attacks a building / While a Juggernaut heads for its building target ... (names 0x4529e9)
- [.126113] system 15, Settlement ambience: The list is chosen only when the settlement view opens on another territory than ... (names 0x44f3c6, settlement view)
- [.126848] system 15, Music: Title / Title and menu screens (0x4430a3 to 0x4417a5): the mode is set before ... (names 0x440fac)
- [.127114] system 15, Music: Combat / During a battle replay (0x452e86 → 0x44f557, its only call: the Combat ... (names 0x44f52c, 0x44f557, 0x452f5a)
- [.728136] system 15, Music: A music file that cannot be opened switches Background Music On (0x47fad0) off (0x44efaf-0x44efba, ... (names F37.10)
- [.117639] system 2, All actions are commands: Every player action and every computer-player action is packaged as a command message and ... (names 0x4411b8)
- [.178583] system 2, All actions are commands: 55 / Network save: the transfer starts; each receiving machine opens NetGame.Sav for writing ... (names 0x410886)
- [.138917] system 0, Data tables in the exe: 0x479338 / Pointer to the version-limits function: full game 0x42fdf4 (keys 1–6 give 7, ... (names 0x42fc40, 0x43d678, 0x440730)
- [.120208] system 0, Data tables in the exe: 0x47a8a0 / Event message table (above) (names 0x47a8a0)
- [.534755] system 0, Data tables in the exe: 0x4af45c / World Creation slider rows, 8 × 14 bytes (Width, Height, Territory Size, ... (names 0x45ead6)
- [.535791] system 0, Data tables in the exe: 0x47fafc, 0x499bcc, 0x499c0c / Message switches, 16 dwords as the exe starts them (1, ... (names 0x47fafc)
- [.548177] system 0, Data tables in the exe: 0x476fa0, 0x476fe0, 0x477270, 0x477960, 0x47af84, 0x4aec58, 0x4aeca8, 0x4aef90, 0x480908 / Small string pointer tables ... (names 0x476fe0)
- [.121672] system 0, Key code locations: 0x442dd1, 0x44b0d5, 0x44b346, 0x445300, 0x446dd6 / Places that show the busy cursor (Formulas 36) (names 0x44b0d5, 0x44b346, Formulas 36)
- [.121761] system 0, Key code locations: 0x4360c6 / Build button handler (settlement view only); opens the Select Building dialog 0x3200 (names settlement view)
- [.250765] system 0, Key code locations: 0x433abe / Demolish button handler; the click goes to 0x4339cd, which sends command 22 ... (names 0x433abe, Formulas 36)
- [.121855] system 16, Original file formats: - SPRITELG.DAT: raw 8-bit pixels with no header. Where each frame lives (offset, width, ... (names 0x481a5c)
- [.122380] system 16, Original file formats: - Videos: Smacker (.SMK) files with sound; advisor clips 148×148 at about 15 frames ... (names Oolan)
- [.122535] system 16, Original file formats: - Video transcripts: each clip has a string-table resource in the exe (string numbers ... (names F37.12, F37.3)
- [.498032] system 16, Save file layout: The save file is written by 0x43846e and read by 0x438579 (its call of ... (names 0x43746c, 0x45a5fc, 0x481adc)
- [.966300] system 16, What a saved game does not hold: Tutorial / 0x499c20 / Off: a game saved in the tutorial goes on as ... (names 0x4357a8, 0x44d0f5)
- [.967770] system 16, What a saved game does not hold: Player type of the other human players / Outside a network game each becomes ... (names F37.1)
- [.968122] system 16, What a saved game does not hold: Interface settings and display state are not part of a saved game, and a ... (names 0x44c899, 0x47fafc, F37.10)
- [.525338] system 16, Small blocks (1, 3, 5, 6, 7, 8): Id block (1): 0x7A bytes built on the stack by 0x4373dc and checked by ... (names 0x43746c)
- [.527072] system 16, Small blocks (1, 3, 5, 6, 7, 8): Message log (7): the count is the game header +0x3C (0–50). For each entry ... (names 0x436f73, 0x4371aa)
- [.529141] system 16, Territory squares: 0x18 / 1 / Battle copy: type / Building type: that of the square's ... (names 0x42f361, 0x442da8)
- [.529233] system 16, Territory squares: 0x19 / 1 / Remembered race / Building race byte +6, from the same ... (names 0x42f361)
- [mghqw6rscwp.110018] system 14, U2 Main window: Rectangle outline 0x43a1b8(x, y, w, h, color or flag, mode), used well beyond the ... (names 0x439fda, 0x43a1b8, 0x454bdc, 0x454e2c)
- [mghqw6rscwp.119302] system 14, U2 Main window: Framed panel 0x439fda(x, y, w, h, inside) (closed in session 43; U13): a one-pixel ... (names 0x4245b5, 0x439fda, 0x43a1b8, 0x43a36f)
- [mghqw6rscwp.120624] system 14, U2 Main window: Box fill 0x43a565(x, y, w, h, value, mode), cut to the current drawing clip ... (names 0x43a565, 0x44b58f, 0x454944, 0x4549ee)
- [mghqw6rscwp.138268] system 14, U2 Main window: Line helpers (session 49). 0x43a48b(x, y, length, color) and 0x43a4f8 (vertical) are the clipped ... (names 0x431484, 0x43a36f, 0x43a3ca, 0x43a425)
- [mghqw6rscwp.144036] system 14, U4.6 World picture: World picture (0x43f115; session 50). It is more than a picture: its sea and ... (names 0x438944, 0x45a5fc, message box)
- [mghqw6rscwp.104197] system 14, U5 Settlement view: Animation tick (0x436220; called on the game timer path 0x425801 while 0x4bf68c is set ... (names 0x430a58, 0x44a66f, 0x44ab03, 0x451fcb)
- [mghqw6rscwp.211136] system 14, U5 Settlement view: Battle replay buildings (0x44a494(square, x, y)). State s = 0x42f731(square): −2 when there is ... (names 0x42f731)
- [mghqw6rscwp.274626] system 14, U5 Settlement view: What the settlement sprites' scripts show (session 95; rewrite data sprite_groups.json, animation scripts; U10.1). ... (names 0x451f44)
- [mghqw6rscwp.188038] system 0, U6.6 Debug and unused dialogs: Debug log (session 57). DEBUG.TXT is opened and closed again for each write (0x46162c). ... (names 0x4336e7, 0x43391d, 0x43599d)
- [mghqw6rscwp.122425] system 14, U9 Battle screen: - How the ground picture is made (0x449bd3 at Settlement Detail 1–4; closed in ... (names 0x44b01c)
- [mghqw6rscwp.158626] system 14, U9 Battle screen: Sprite helpers shared by the battle view and the settlement road traffic (session 52). ... (names 0x449b13)
- [mghqw6rscwp.177977] system 14, U9 Battle screen: Moving-sprite list (session 55). 150 slots of 64 bytes at 0x4bce8c; free slots chain ... (names 0x4216fb, 0x4219d9, 0x424d2f, 0x425168)
- [mghqw6rscwp.261956] system 14, U10 Art by screen: 0x481a5c / group 010 / 7 / 13 × 11 / Satellite Map race ... (names 0x44b63f, 0x481a5c)
- [mghqw6rscwp.88183] system 14, U10 Art by screen: 0x483fcc / group 017 / 22 / 32 × 32 / Small event pictures: ... (names 0x483fcc)
- [mghqw6rscwp.88263] system 14, U10 Art by screen: 0x48423c / group 007 / 9 / 148 × 148 / Advisor still when ... (names Oolan)
- [mghqw6rscwp.260925] system 14, U10 Art by screen: 0x484c6c / the list above / 7 / 200 × 248 / Race still ... (names 0x430a1d, 0x43a1b8)
- [mghqw6rscwp.261465] system 14, U10 Art by screen: 0x484f6c / the list above / 2 / 122 × 204 / Picture of ... (names 0x457b5c)
- [mghqw6rscwp.267578] system 14, U10 Art by screen: Who makes sprites, and with which script (session 95; sprite_groups.json script_users). All 13 calls ... (names 0x44ab43, 0x44ac60)
- [mghqw6rscwp.269696] system 14, U10 Art by screen: Data tables that hold frame records (session 96; sprite_groups.json record_tables). Outside the group table, ... (names 0x43be42, 0x44c180, 0x47d9a0, 0x480c84)
- [mghqw6rscwp.271192] system 14, U10 Art by screen: Loading sprites (sessions 96–97; sprite_groups.json loading). SPRITELG.DAT is read in two ways. Loaders read ... (names 0x44d167)
- [mghqw6rscwp.273579] system 14, U10 Art by screen: Groups never drawn, and readers of the group table (sessions 95 and 97; sprite_groups.json ... (names 0x430b24)
- [mghqw6rscwp.256301] system 14, U10 Art by screen: Bitmap text, drawing details (session 93; fonts.json routines). A glyph is cut only at ... (names 0x44c27b, toolbar)
- [mghqw6rscwp.257878] system 14, U10 Art by screen: Which font a text gets (session 93; fonts.json selections and calls). The selector 0x44fa8b ... (names 0x457b5c, toolbar)
- [mghqw6rscwp.259681] system 14, U10 Art by screen: Text that Windows draws (session 93; fonts.json windows_text). The exe imports no function that ... (names 0x457b5c)
- [mghqw6rscwp.115710] system 14, U10 Art by screen: Palette. The game's 256-color palette is stored in the exe: DATA 0x4afbf0, file offset ... (names 0x439bc0)
- [mghqw6rscwp.252206] system 14, U10 Art by screen: Color tables in the exe (session 92; rewrite data palette.csv lists every color, every ... (names 0x439bc0, 0x43b267, 0x440ce2, 0x440e56)
- [mghqw6rscwp.136242] system 14, U10 Art by screen: Drawing surfaces (session 49). The game draws into 8-bit WinG bitmaps. WING32.DLL is loaded ... (names 0x421070, message box)
- [mghqw6rscwp.141343] system 14, U10 Art by screen: Sprite memory (session 49). A group's pixels are in memory when its frame records' ... (names toolbar)
- [mghqw6rscwp.143006] system 14, U10 Art by screen: Still screens (session 49). 0x43ca91(frames, palette table, ms, text; the text, when given, is ... (names 0x436aa8, 0x4411b8)
- [mghqw6rscwp.88679] system 14, U10 Art by screen: Toolbar button icons, bar 32 high / 004 (0x48368c), 22 × 22 / toolbar ... (names toolbar)
- [mghqw6rscwp.88767] system 14, U10 Art by screen: Toolbar button icons, larger bar / 005 (0x48188c), 30 × 30 / toolbar record ... (names toolbar)
- [mghqw6rscwp.89447] system 14, U10 Art by screen: Crop plague over the Food slot (territory flag 0x40; only while the territory has ... (names 0x43161d, 0x432b3a)
- [mghqw6rscwp.90541] system 14, U10 Art by screen: Bonus square icon / 008 through table 0x480be4 / food 2, energy 1, wood ... (names 0x480be4)
- [mghqw6rscwp.115148] system 14, U10 Art by screen: Construction sites (0x449ed5, drawn while the building still has labor left, +0x14 ≠ 0): ... (names 0x451f0a)
- [mghqw6rscwp.91050] system 14, U10 Art by screen: Rough and rocky decals and the trees take a per-square variant (territory +0x1a plus ... (names 0x449e13)
- [mghqw6rscwp.91816] system 14, U10 Art by screen: U10.6 Dialog pictures (U6, U8). Owner-drawn picture controls and message boxes show a 64 ... (names 0x430a1d, 0x43ac05, 0x43afac, 0x481adc)
- [mghqw6rscwp.92221] system 14, U10 Art by screen: 9 / 0x481b6c / Oolan's Advice box from Transfer Materials (and 24 other sites) ... (names Oolan)
- [mghqw6rscwp.92903] system 14, U10 Art by screen: Other dialog art: building portraits (000) in Select Building (0x45c28d), Building Production (0x456cae), the ... (names 0x427324, 0x43a565, 0x456cae, 0x4586fe)
- [mghqw6rscwp.94303] system 15, U11 Sound and video cues: What each screen and action plays. Sound effects and music go through the Miles ... (names toolbar)
- [mghqw6rscwp.94982] system 15, U11 Sound and video cues: Sound Effects On is off / No effect or ambience sound starts; one already ... (names F37.10)
- [mghqw6rscwp.95073] system 15, U11 Sound and video cues: Background Music On is off / No music track starts and the music stream ... (names F37.10)
- [mghqw6rscwp.95201] system 15, U11 Sound and video cues: Volume settings / Effects play at the sound volume (0x47fb40), music at the music ... (names F37.10)
- [mghqw6rscwp.95599] system 15, U11 Sound and video cues: The game window loses focus / The same pause, reason 2; on reactivation the ... (names 0x4444f4)
- [mghqw6rscwp.95749] system 15, U11 Sound and video cues: Mplayer voice chat (MPLAYER launch, 0x4b4cac, and a digital driver opened: Mpsound.dll is loaded, ... (names 0x44e5d3, 0x454219)
- [mghqw6rscwp.96064] system 15, U11 Sound and video cues: Video Playback On is off / The advisor box shows the advisor's still (0x4546ad) ... (names F37.10)
- [mghqw6rscwp.96910] system 15, U11 Sound and video cues: World map, settlement view, dialogs / Race theme (mode 2) / 0x44f52c when a ... (names 0x44f52c, settlement view)
- [mghqw6rscwp.97067] system 15, U11 Sound and video cues: Battle screen / Combat (mode 3): COMBAT1–3 / 0x44f557 at battle start (0x452f4a), so ... (names 0x44f557)
- [mghqw6rscwp.97301] system 15, U11 Sound and video cues: Settlement view / View shown / Three ambience slots from the list for the ... (names 0x44f3c6, settlement view)
- [mghqw6rscwp.97776] system 15, U11 Sound and video cues: Settlement view / View left (world view, battle) / Ambience slots stopped / 0x44f3c6 ... (names 0x44f3c6)
- [mghqw6rscwp.98824] system 15, U11 Sound and video cues: Battle / Battle report closed, or End Battle pressed (0x453040) / Juggernaut loops stopped ... (names 0x4529e9, 0x452f5a)
- [mghqw6rscwp.99068] system 15, U11 Sound and video cues: Start-up / Program start / MISC INTRO1, then INTRO2 (L or H by Use ... (names 0x43cb4e)
- [mghqw6rscwp.99198] system 15, U11 Sound and video cues: Select Your Race (9800) / A race button is chosen / RACE_CH … RACE_UV ... (names 0x45b95f, 0x45c6c7)
- [mghqw6rscwp.99726] system 15, U11 Sound and video cues: Current Events / Each message shown / Race advisor clip of the message's situation ... (names 0x4364c0, 0x4366e5, Current Events)
- [mghqw6rscwp.99871] system 15, U11 Sound and video cues: Research (10250) / Opened by the player / any notification of list 6 / ... (names 0x43561d, 0x45ac91)
- [mghqw6rscwp.100029] system 15, U11 Sound and video cues: Research / Opened from messages 46, 47, 60, 65 or a Skirineen purchase / ... (names 0x436b07, 0x436c04, 0x436c85, 0x45ac91)
- [mghqw6rscwp.100161] system 15, U11 Sound and video cues: Black market (13000), its Skirineen technology dialog (10250) and Purchase Arms / Opened, purchases, ... (names 0x427181, 0x427211, 0x42777d, 0x427824)
- [mghqw6rscwp.100358] system 15, U11 Sound and video cues: Deadlock Help / Advice (10300) / Topic opened; help screen from the Help toolbar ... (names 0x435a8b, 0x43b9d9, Oolan, toolbar)
- [mghqw6rscwp.100518] system 15, U11 Sound and video cues: Tutorial / Each step completed / Oolan's tutorial clips in order / 0x44d2cf → ... (names 0x44d2cf, Oolan)
- [mghqw6rscwp.100593] system 15, U11 Sound and video cues: Diplomacy message received / Insult, Threaten, Brag, Complain, Custom / Sender's race, situations 35–39 ... (names 0x42abf6, 0x42aefc)
- [mghqw6rscwp.100723] system 15, U11 Sound and video cues: Surrender prompt / Shown; Yes; No; the Surrender command / Conquering race's advisor 22 ... (names 0x435c8f)
- [mghqw6rscwp.101069] system 15, U11 Sound and video cues: Show Video (10510, TOUCHE) / Show Video clicked / The selected clip of the ... (names 0x42b5d8)
- [mghqw6rscwp.101182] system 15, U11 Sound and video cues: Minimized window and movie captions (closed in session 41; U13). The main window's size ... (names Oolan)
- [mghqw6rscwp.160143] system 15, U11 Sound and video cues: Video window (class XenoVideo, proc 0x453c2e; not a rule; session 53). Every movie (advisor ... (names 0x421070, 0x421115, 0x43a1b8, F37.10)
- [mghqw6rscwp.277285] system 15, U11 Sound and video cues: Movie size, place, frames and closing (session 103; rewrite data audio_video.json, video_rules). Every movie ... (names 0x4371aa, 0x442622, 0x444445, 0x45c6c7)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| dialogs.json | custom_classes |  |  |
| dialogs.json | opening |  |  |
| dialogs.json | control_calls |  |  |
| dialogs.json | message_box |  |  |
| dialogs.json | dialogs |  |  |
| events.json | tables.event_messages | 0x47a8a0 | Appendix: Event messages .118267 (tables .118380, .118890); Assets: Event messages .107777 (table .108114) |
| events.json | tables.post_sites |  | Appendix: Event messages .441024; dumps/message_posts.txt |
| menus_keys.json | menu |  |  |
| menus_keys.json | accelerators |  |  |
| menus_keys.json | menu_against_keys |  |  |
| menus_keys.json | loading |  |  |
| menus_keys.json | menu_state |  |  |
| menus_keys.json | main_window |  |  |
| menus_keys.json | window_procedures |  |  |
| menus_keys.json | dialog_keys |  |  |
| menus_keys.json | key_state |  |  |
| menus_keys.json | message_pump |  |  |
| menus_keys.json | commands |  |  |
| menus_keys.json | command_codes |  |  |
| menus_keys.json | battle_keys |  |  |
| menus_keys.json | toolbars |  |  |
| strings.json | tables.string_resources |  | F37.3 .394762 (help), F37.12 .414072 (tutorial), F33.15 .343381 (diplomacy), Appendix .120248 and .122535 (clips) |
| strings.json | tables.help_tree | 0x47d9a0-0x47f13f (root 0x47f124 = entry 215, topics 0x47efd4-0x47f123 = entries 203-214, Time Dilation 0x47ec00 = entry 168) | F37.3 .394762, F37.5 .398272 (Advice for a technology) |
| strings.json | tables.tutorial_texts | 0x499c3c | F37.12 .414072 and its step table |
| strings.json | tables.constants |  |  |
| strings.json | tables.string_pointers | 0x4a1054-0x4a1a97 (657 dword slots; the strings they point to follow from 0x4a1a98) | Appendix .545481 (the block), .535609 (0x4a1148, 0x4a1410), .540420 (0x4a1300), .540970 (0x4a1314) |
| strings.json | tables.pointer_tables |  | Appendix .548177 (these tables), .545481 (the block); F33 .302196; F14 .173902; U10 .168385 |
| strings.json | tables.name_tables |  |  |
| strings.json | tables.register_base_texts |  |  |
| strings.json | tables.one_character_texts |  |  |
| strings.json | tables.elsewhere |  |  |
| audio_video.json | tables.sound_files, also read here by 0x452ab9 (listed under system 15) | 0x4a0280 | Assets: audio .123644, code map .127809 |
| audio_video.json | tables.ambience_lists, also read here by 0x44f3c6 (listed under system 15) | 0x4a04c0 | Assets: audio, Settlement ambience .125716, .126162 |
| audio_video.json | tables.sound_calls, also read here by 0x452ab9 (listed under system 15) |  |  |
| audio_video.json | tables.video_clips, also read here by 0x42abf6, 0x42b5d8, 0x43561d, 0x435a8b, 0x4364c0, 0x43694d, 0x43b4d7, 0x44d2cf (listed under system 15) | 0x4a7724 | Assets: Videos .109126, .122535, code map .120248 |
| audio_video.json | tables.clip_ranges, also read here by 0x436c04, 0x436c85, 0x43b4d7 (listed under system 15) | 0x47853c | Assets: Videos .110006, .113465, .278820, code map .120353-.120491 |
| audio_video.json | tables.race_movies, also read here by 0x45b95f (listed under system 15) | 0x4af1b4 | Assets: Videos .115540 |
| audio_video.json | tables.race_movies_2, also read here by 0x45c6c7 (listed under system 15) | 0x4af2b0 | Assets: Videos .115540 |
| audio_video.json | tables.clip_picks, also read here by 0x427181, 0x427211, 0x42777d, 0x427824, 0x42abf6, 0x42aefc, 0x43561d, 0x435a8b, 0x4364c0, 0x43694d, 0x436b07, 0x45ac91, 0x45af0f, 0x45dd65, 0x45dec3 (listed under system 15) |  | Assets: Videos .110006 (Triggered by), .276379, .277347, .278074, .278820 |
| audio_video.json | tables.video_calls, also read here by 0x457b5c (listed under system 15) |  | Assets: Videos .110006, .247584 |
| audio_video.json | tables.video_rules, also read here by 0x457b5c (listed under system 15) |  | Assets: Videos .110006, .276379 |
| battle_tables.json | tables.field_shape, also read here by 0x42b830 (listed under system 9) | 0x478f4c | F20.1 .232031 |
| battle_tables.json | tables.replay_steps, also read here by 0x4521dc (listed under system 9) |  | Formulas 21 .65958; UI U9.3 |
| buildings.csv | (whole file), also read here by 0x414af8, 0x42f361, 0x42f731, 0x42f7fc, 0x433f8f, 0x436018, 0x4479df, 0x44ab43, 0x44ac60, 0x456cae, 0x45719c, 0x4578e6, 0x4586fe, 0x45b442, 0x45b4b0, 0x45bd3c, 0x45c28d, 0x45c32e, 0x45d955, 0x45da8e (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| computer_players.json | tables.personalities, also read here by 0x414af8, 0x437021 (listed under system 12) | 0x470b10 | Computer personalities .87638; F33.16 Setup .364794, Message reactions .376168; save layout player +0x42 .510929 |
| computer_players.json | tables.message_reactions, also read here by 0x437021 (listed under system 12) | 0x470f1e | F33.16 message reactions .377888 |
| fonts.json | windows_text, also read here by 0x426256 (listed under system 14) |  |  |
| formula_tables.json | tables.tax_morale, also read here by 0x45e209 (listed under system 5) | 0x47f934 | Formulas 6 .52102 |
| formula_tables.json | tables.skirineen_sale_price, also read here by 0x4266b9, 0x426c33 (listed under system 10) | 0x4781bc | Skirineen prices .79735, table .79900 |
| formula_tables.json | tables.skirineen_purchase_price, also read here by 0x4266b9, 0x426c33 (listed under system 10) | 0x4781e8 | Skirineen prices .79735, table .79900, F33.16 .347449 |
| formula_tables.json | tables.settlement_drawing_place, also read here by 0x45208e (listed under system 4) | 0x480a80 | UI U5.2 .65542, .212089 |
| formula_tables.json | tables.settlement_bonus_icon_frame, also read here by 0x44a33f (listed under system 4) | 0x480be4 | UI U5.2 .65996 |
| formula_tables.json | tables.terrain_color, also read here by 0x44b434 (listed under system 4) | 0x480c50 | UI .83271, .113424 |
| palette.csv | (whole file), also read here by 0x43b267, 0x440ce2, 0x440e56, 0x4549ee, 0x454a4a, 0x457b5c (listed under system 14) | 0x4afbf0 0x4af4f0 0x457ba2 |  |
| races.csv | (whole file), also read here by 0x414af8, 0x41d32c, 0x44ab43, 0x45615a, 0x4586fe, 0x45c6c7, 0x45cebe (listed under system 1) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| save_layout.json | records, also read here by 0x4371aa (listed under system 16) |  |  |
| setup.json | tables.world_creation_sliders, also read here by 0x45ea2f, 0x45ead6 (listed under system 1) | 0x4af45c | F18.1 .229965 |
| setup.json | tables.victory_cities, also read here by 0x459273 (listed under system 11) | 0x4af08c | V1 .174451, Game Options .431347 |
| setup.json | tables.difficulty_rating_victory, also read here by 0x45915c (listed under system 11) | 0x4af0a4 | Game Options .431347 |
| setup.json | tables.skill_flags, also read here by 0x459273 (listed under system 1) | 0x4af074 | F29.2 .247763, presets .83458, flag bits .397667 |
| setup.json | tables.racial_abilities_names, also read here by 0x459273 (listed under system 1) | 0x4a1410 | Game Options .431347 |
| setup.json | tables.version_limits, also read here by 0x459273 (listed under system 1) | 0x479338 | Appendix .138917, T8 .150875 |
| setup.json | tables.message_switches, also read here by 0x4364c0, 0x437021, 0x43722d, 0x4372a5 (listed under system 1) | 0x47fafc | Message categories .245134 |
| sprite_groups.json | sprite_file, also read here by 0x42426d, 0x44b5d8 (listed under system 14) |  |  |
| sprite_groups.json | frame_record, also read here by 0x43a978, 0x43b40e, 0x44a1d3 (listed under system 14) |  |  |
| sprite_groups.json | group_table, also read here by 0x433abe, 0x436018, 0x44a1d3 (listed under system 14) | 0x479470 |  |
| sprite_groups.json | groups, also read here by 0x42426d, 0x4245b5, 0x4247b3, 0x426b88, 0x426f31, 0x427324, 0x430b24, 0x430bd4, 0x430c82, 0x43134d, 0x43159b, 0x43161d, 0x4318af, 0x431a70, 0x432438, 0x4327ad, 0x432b3a, 0x433e99, 0x434bed, 0x449e13, 0x44a1d3, 0x44a33f, 0x44b63f, 0x44be48, 0x44d167, 0x45866a, 0x4586fe, 0x458efa, 0x45aa34, 0x45b442, 0x45c28d, 0x45da8e (listed under system 14) |  |  |
| sprite_groups.json | animation, also read here by 0x4521dc (listed under system 14) |  |  |
| sprite_groups.json | table_readers, also read here by 0x43161d, 0x432b3a (listed under system 14) |  |  |
| sprite_groups.json | lists_without_group_entry, also read here by 0x427324, 0x44b63f, 0x4586fe, 0x45aa34 (listed under system 14) |  |  |
| sprite_groups.json | group_014_frames, also read here by 0x426f31, 0x427c82, 0x4336f6, 0x433abe, 0x433d96, 0x4356eb, 0x4357dc, 0x4371e8, 0x444a4a, 0x447aff, 0x44ff1b, 0x4551f4, 0x45541a, 0x455826, 0x45595f, 0x4559b6, 0x455a8f, 0x455b24, 0x455bcb, 0x457318, 0x457ec2, 0x45858f, 0x459805, 0x45a4c8, 0x45ac91, 0x45b0fc, 0x45d1d0, 0x45d71a, 0x45e681, 0x45f184 (listed under system 14) |  |  |
| strings.json | tables.clip_transcripts, also read here by 0x42b5d8, 0x43561d, 0x435a8b, 0x43694d (listed under system 15) | 0x4a7724 | Appendix .120248, .122535 |
| strings.json | tables.code_literals, also read here by 0x410d28, 0x410e1a, 0x410e99, 0x410fb2, 0x41104d, 0x411148, 0x4111c7, 0x422029, 0x4245b5, 0x424b10, 0x426256, 0x42b5d8, 0x4303ce, 0x430477, 0x4336f6, 0x436b07, 0x436f73, 0x4371e8, 0x43746c, 0x440730, 0x444894, 0x444a4a, 0x447548, 0x4477f8, 0x44a387, 0x44af6c, 0x44b5d8, 0x44b794, 0x44c27b, 0x44d167, 0x4551f4, 0x45541a, 0x45615a, 0x4564a2, 0x456810, 0x456b03, 0x4586fe, 0x45b0fc (listed under system 0) |  | Developer labels .203002; DEBUG.TXT .205019; command codes F37.8 .406075 |
| strings.json | tables.runtime_strings, also read here by 0x41127d, 0x447548 (listed under system 0) |  | DLNET loader: exe_facts.md (sessions 51, 76); no rule depends on this text |
| technologies.csv | (whole file), also read here by 0x427324, 0x42753c, 0x427695, 0x436b07, 0x444853, 0x4477f8, 0x44dd41, 0x44dd4f, 0x4586fe, 0x45aa34, 0x45aae7, 0x45ac91, 0x45bd3c, 0x45c32e (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |
| units.csv | (whole file), also read here by 0x41d32c, 0x427b12, 0x427bbb, 0x42f731, 0x42f7fc, 0x430b24, 0x434bed, 0x4477f8, 0x447aff, 0x447c37, 0x45208e, 0x4521dc, 0x452ab9, 0x45615a, 0x456c74, 0x456cae, 0x457318, 0x4586fe (listed under system 8) | 0x498540 0x498798 0x430b2b | Appendix .119788 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 9 | 0x47a8a0 | Event message table, 18-byte records x98 | Documented | Appendix: Event messages |
| 32 | 0x470c14 | Debug per-player value (Minister Stats dialog 5000) | Not a rule | UI U6.6 |
| 41 | 0x476fe0 | Task-force wanted-class names (debug dialog 9050) | Not a rule | UI U6.6 |
| 44 | 0x478030 | Race colors (player status panel) | Not a rule | UI U2 |
| 45 | 0x478064 | Research bar stripe shades | Not a rule |  |
| 52 | 0x47933c | CD Smacker file list (unused CD check) | Not a rule | UI U1.1 |
| 54 | 0x47efe2 | Help topic children pointers | Documented | F37.3 |
| 65 | 0x47fafc | Message Viewing Options switches (16 categories, 0 off / 1 show / 2 log only) | Documented | Appendix: Event messages |
| 70 | 0x480a80 | Square drawing-order place (settlement view) | Not a rule | UI U5.2 |
| 72 | 0x480b54 | Square drawing order of a settlement | Not a rule | W4, UI U5.2 |
| 73 | 0x480be4 | Bonus code to icon frame (group 008) | Not a rule | UI U5.2 |
| 74 | 0x480c50 | No Detail flat color by terrain | Documented | F37.10 |
| 75 | 0x499c3c | Tutorial step table (52 x 10 bytes) | Documented | F37.12 |
| 82 | 0x4a7324 | Settlement road traffic directions | Not a rule | W4 |
| 90 | 0x4af020 | Resource to Statistics icon index | Not a rule |  |
| 92 | 0x4af120 | Message box button table | Not a rule | UI U8.1 |
| 152 | 0x430477 | Main routine, call 2: startup, write display and memory info to DEBUG.TXT | Not a rule |  |
| 154 | 0x41f2dd | Main routine, call 4: startup, free loaded resources (table 0x4b88f4) | Not a rule |  |
| 156 | 0x4408e1 | Main routine, call 6: startup, register window classes (XenoMainWnd and others) | Not a rule |  |
| 157 | 0x440c75 | Main routine, call 7: startup, screen metrics and video setup | Not a rule |  |
| 159 | 0x440ce2 | Main routine, call 9: startup, create main window, menu and accelerators | Not a rule | UI U3.2 |
| 161 | 0x440f71 | Main routine, call 11 "SalesPitch": dialog box | Documented | UI U1.1 |
| 163 | 0x43cb4e | Main routine, call 13 "Intro": intro videos | Documented | UI U1.1 |
| 168 | 0x43b318 | Main routine, call 18 "InitHelp": set up help | Documented | F37.3 |
| 175 | 0x44279a | Main routine, call 25: new game, set the menu and center the map on the home territory | Not a rule |  |
| 183 | 0x4253ce | Main routine, call 33: redraw the map area | Not a rule |  |
| 194 | 0x43727e | Main routine, call 44 "0.5": show dialog resource 10150 | Not a rule |  |
| 200 | 0x44275c | Main routine, call 50 "5": hint page number on turns 1-4 | Documented | F37.12 |
| 202 | 0x442da8 | Main routine, call 52 "8": copy buildings into each square's display fields | Not a rule |  |
| 219 | 0x440fac | Main routine, call 69: after the game, close it and free its resources | Not a rule |  |
| 220 | 0x441073 | Main routine, call 70: program exit, free everything and destroy the main window | Not a rule | UI U1.5 |
| 221 | 0x422029 | Economy step, call 1: debug check of the army lists | Not a rule |  |
| 238 | 0x422029 | Economy step, call 18 "L-17": debug check of the army lists | Not a rule |  |
| 273 | 0x47ab16 | Message 35: We have abandoned %s. | Documented | Appendix: Event messages |
| 274 | 0x47ab28 | Message 36: We have achieved a great victory. The %s colony has lost. Their home... | Documented | Appendix: Event messages |
| 275 | 0x47ab3a | Message 37: Our military was horribly routed! %s forces have captured our home te... | Documented | Appendix: Event messages |
| 306 | 0x47ad68 | Message 68: We need more money. The %s in %s has deserted our military because of... | Documented | Appendix: Event messages |
| 307 | 0x47ad7a | Message 69: Please give us your new orders. We are all anxious to see what you wi... | Documented | Appendix: Event messages |
| 345 | 0x47d3b8 | Not enough memory to log event. | Not a rule |  |
| 356 | 0x4a2a68 | Once you join a network game, you must wait for other players to log on. When the game ma... | Not a rule | UI U1.2 |
| 357 | 0x4a2c38 | Deadlock is waiting for %d players. Only you have joined so far. | Not a rule | UI U6.5 |
| 362 | 0x4a38c9 | You are setting the options you wish to use for this game. If you are playing the demo ve... | Not a rule |  |
| 369 | 0x4a4472 | Sorry. You cannot demolish buildings in an opponent's territory. Nice try, though. | Documented | Formulas 36 |
| 374 | 0x4a4740 | You are not able to change the production of your opponent's buildings. However, congratu... | Documented | F37.9 |
| 380 | 0x4a4ba8 | You may only view settlements if they are next to your colony, you have a unit spying in t... | Documented | F37.1 |
| 387 | 0x4a5020 | You may only view the morale of settlements that you own. | Documented | F37.9 |
| 388 | 0x4a505a | Territories must have population before they have morale. | Documented | F37.9 |
| 397 | 0x4a6119 | The Deadlock CD-ROM can not be found in your CD-ROM drive. You may continue playing in de... | Not a rule | UI U1.1 |
| 400 | 0x4a6ea9 | Unable To Launch Deadlock On Mplayer! Please make sure the MPCHECK.EXE file is in the Dea... | Not a rule |  |
| 401 | 0x4a6f6b | To play Deadlock over TEN, you must be using Windows 95. | Not a rule |  |
| 426 | 0x410651 | Function | Not a rule | UI U6.5; T8 |
| 427 | 0x410886 | Function | Not a rule | UI U6.5; T8 |
| 437 | 0x410c5f | Function | Not a rule | UI U6.5 |
| 438 | 0x410c7e | Function | Not a rule | UI U6.5 |
| 439 | 0x410c99 | Function | Not a rule | UI U6.5 |
| 440 | 0x410d28 | Function | Not a rule | UI U6.5 |
| 441 | 0x410e1a | Function | Not a rule | UI U6.5 |
| 442 | 0x410e7f | Function | Not a rule | UI U6.5 |
| 443 | 0x410e99 | Function | Not a rule | UI U6.5 |
| 444 | 0x410fb2 | Function | Not a rule | UI U6.5 |
| 445 | 0x411033 | Function | Not a rule | UI U6.5 |
| 446 | 0x41104d | Function | Not a rule | UI U1.2 |
| 447 | 0x411148 | Function | Not a rule | UI U1.2 |
| 448 | 0x4111ad | Function | Not a rule | UI U1.2 |
| 449 | 0x4111c7 | Function | Not a rule | UI U1.2 |
| 450 | 0x4111fc | Function | Not a rule | UI U6.5 |
| 452 | 0x41127d | Function | Not a rule |  |
| 517 | 0x414af8 | Minister Stats debug dialog: fill columns | Documented | Formulas 33 |
| 519 | 0x414dea | Function | Not a rule |  |
| 520 | 0x414edb | Function | Documented | UI U6.6 |
| 660 | 0x41d32c | AI Task Forces debug dialog text | Documented | F33.8 |
| 661 | 0x41d54e | Function | Not a rule | UI U6.6 |
| 662 | 0x41d566 | Function | Not a rule | UI U6.6 |
| 663 | 0x41d5d4 | Function | Not a rule | UI U6.6 |
| 664 | 0x41d63c | Function | Documented | UI U6.6 |
| 698 | 0x41f2dd | Function | Not a rule |  |
| 723 | 0x420755 | Function | Not a rule |  |
| 729 | 0x421070 | Function | Not a rule | UI U2 |
| 730 | 0x421115 | Function | Not a rule | UI U2 |
| 731 | 0x421153 | Function | Not a rule | UI U2 |
| 732 | 0x4211d7 | Function | Not a rule | UI U2 |
| 733 | 0x4211f7 | Function | Not a rule | UI U2, UI U3 |
| 735 | 0x42133c | Function | Not a rule | UI U9 |
| 741 | 0x4216fb | Function | Not a rule | UI U9.2 |
| 749 | 0x4219d9 | Function | Not a rule | UI U5.2 |
| 756 | 0x422029 | Function | Not a rule |  |
| 808 | 0x424174 | Function | Not a rule | UI U2 |
| 809 | 0x42426d | Function | Not a rule |  |
| 811 | 0x42455c | Function | Not a rule |  |
| 812 | 0x4245b5 | Function | Not a rule | UI U2.4 |
| 813 | 0x4247b3 | Function | Not a rule | UI U2.4 |
| 814 | 0x424ac0 | Function | Not a rule | UI U2.4 |
| 815 | 0x424ac7 | Function | Not a rule | UI U4.1 |
| 816 | 0x424b10 | Function | Not a rule | UI U4.1 |
| 817 | 0x424d2f | Function | Not a rule | UI U2.4 |
| 818 | 0x424ff8 | Function | Documented | F37.7 |
| 819 | 0x425069 | Function | Documented | F37.13, UI U5.5 |
| 820 | 0x4250d5 | Function | Documented | F37.1 |
| 821 | 0x4250ef | Function | Documented | F37.1 |
| 822 | 0x425111 | Function | Documented | F37.1 |
| 823 | 0x425133 | Function | Not a rule | UI U3.3 |
| 824 | 0x425168 | Function | Not a rule | UI U4 |
| 825 | 0x425210 | Function | Not a rule | UI U2 |
| 826 | 0x42521a | Function | Not a rule | UI U4.1 |
| 827 | 0x425287 | Function | Not a rule | UI U2.4 |
| 828 | 0x4252f4 | Function | Not a rule | UI U2.4 |
| 829 | 0x425361 | Function | Not a rule | UI U2.4 |
| 830 | 0x4253ce | Redraw the map area of the current view | Not a rule |  |
| 831 | 0x42545f | Function | Documented | F37.10 |
| 832 | 0x42568e | Function | Not a rule | UI U2 |
| 833 | 0x4256a3 | Function | Not a rule | UI U2 |
| 834 | 0x4256bd | Function | Not a rule | UI U2 |
| 835 | 0x4256e1 | Function | Not a rule | UI U4.1 |
| 836 | 0x425762 | Function | Not a rule | UI U4.1 |
| 837 | 0x4257c9 | Function | Not a rule | UI U9.3, T2 (.149157) |
| 838 | 0x425832 | Function | Not a rule | UI U2 |
| 839 | 0x425841 | Function | Not a rule | UI U4.1 |
| 840 | 0x425940 | Function | Not a rule | UI U4.1 |
| 841 | 0x425a48 | Function | Not a rule | UI U4.1 |
| 842 | 0x425a5b | Function | Documented | F37.13 |
| 843 | 0x425b38 | Function | Documented | F37.13 |
| 844 | 0x425b7d | Function | Documented | F37.7 |
| 845 | 0x425de4 | Function | Documented | F37.13, F37.12 |
| 846 | 0x425e9b | Function | Documented | F37.13 |
| 847 | 0x425ebc | Function | Not a rule | UI U2, UI U3 |
| 848 | 0x4260ee | Function | Documented | F37.10, UI U3 |
| 849 | 0x4261de | Function | Documented | F37.10 |
| 850 | 0x42621e | Function | Documented | F37.10 |
| 851 | 0x426256 | Function | Documented | F37.10 |
| 852 | 0x4263d3 | Function | Documented | F37.10 |
| 854 | 0x4264ae | Function | Not a rule |  |
| 855 | 0x4264ef | Function | Not a rule | UI U6.1 |
| 856 | 0x426539 | Function | Not a rule | UI U6.1 |
| 857 | 0x42654e | Function | Not a rule | UI U6.1 |
| 858 | 0x426593 | Function | Not a rule | UI U6.1 |
| 860 | 0x426687 | Function | Not a rule | UI U6.3 |
| 861 | 0x4266b9 | Function | Not a rule | UI U6.3 |
| 862 | 0x42670a | Function | Documented | Skirineen prices (.79735) |
| 865 | 0x426b88 | Function | Not a rule | UI U6.3 |
| 866 | 0x426c33 | Function | Not a rule | UI U6.3 |
| 867 | 0x426cb1 | Function | Not a rule | UI U6.3 |
| 868 | 0x426de8 | Function | Not a rule | UI U6.3 |
| 869 | 0x426f31 | Function | Not a rule | UI U6.3 |
| 870 | 0x426f99 | Function | Not a rule | UI U6.3 |
| 873 | 0x427181 | Mercenary landing-site dialog init | Documented | F14.1, Assets: Videos |
| 874 | 0x4271fc | Function | Not a rule | UI U4.5 |
| 875 | 0x427211 | Mercenary landing-site dialog commands | Documented | F14.1, Assets: Videos |
| 876 | 0x427297 | Function | Not a rule | UI U4.5 |
| 877 | 0x427324 | Draw a technology painting (second dialog) | Documented | Assets |
| 880 | 0x42753c | Function | Not a rule | Formulas 14 |
| 881 | 0x4275c8 | Function | Not a rule | UI U6.3 |
| 883 | 0x427695 | Function | Not a rule | Formulas 14 |
| 884 | 0x42775a | Function | Not a rule | UI U6.3 |
| 885 | 0x42777d | Skirineen technology dialog init | Documented | Formulas 14, Assets: Videos |
| 886 | 0x427824 | Skirineen technology dialog commands | Documented | Formulas 14, Assets: Videos, F37.7 (.404628), UI U6.3 |
| 887 | 0x4279cc | Function | Not a rule | UI U6.3 |
| 891 | 0x427b12 | Function | Not a rule |  |
| 892 | 0x427bbb | Function | Not a rule |  |
| 893 | 0x427c82 | Skirineen Units for Sale dialog init | Documented | F14.1 |
| 894 | 0x427d05 | Function | Not a rule | UI U6.3 |
| 896 | 0x427f24 | Function | Not a rule | UI U6.3 |
| 953 | 0x42abf6 | Custom diplomacy message dialog | Documented | Diplomacy, Assets: Videos |
| 955 | 0x42aefc | Show a custom diplomacy message | Documented | Diplomacy, Assets: Videos |
| 964 | 0x42b5d8 | Function | Not a rule | UI U6.2 |
| 967 | 0x42b830 | Function | Not a rule | UI U9.1 |
| 1006 | 0x42f361 | Copy a territory's buildings into its squares' display fields | Not a rule |  |
| 1010 | 0x42f731 | Function | Not a rule | UI U5.3 |
| 1011 | 0x42f7fc | Function | Documented | UI U9.1, Formulas 21 (.65958) |
| 1016 | 0x42fc40 | Function | Not a rule | UI U1.1 |
| 1020 | 0x42ff18 | Function | Not a rule | UI U2.3 |
| 1021 | 0x4300a3 | Function | Not a rule | UI U2.3, UI U3 |
| 1028 | 0x4303ce | Function | Not a rule |  |
| 1032 | 0x430477 | Function | Documented | UI U6.6 |
| 1033 | 0x430561 | Function | Not a rule | F37.1, UI U3.2 |
| 1034 | 0x4305b5 | Function | Not a rule | UI U1.5 |
| 1036 | 0x430728 | Function | Not a rule | UI U3.3 |
| 1037 | 0x430824 | Function | Not a rule | UI U3.3 |
| 1038 | 0x430860 | Function | Not a rule | UI U3.3 |
| 1039 | 0x430962 | Function | Not a rule | UI U3.3 |
| 1040 | 0x430992 | Function | Not a rule | UI U3.3 |
| 1041 | 0x430a1d | Function | Not a rule | UI U3.3 |
| 1042 | 0x430a38 | Function | Not a rule | UI U3.3 |
| 1043 | 0x430a58 | Function | Not a rule |  |
| 1044 | 0x430a66 | Attach an image to the mouse pointer with a click callback | Documented | Formulas 36 |
| 1045 | 0x430b24 | Function | Not a rule | UI U4.4, UI U10.1 |
| 1047 | 0x430bd4 | Function | Not a rule | UI U4.4 |
| 1048 | 0x430c82 | Function | Not a rule | UI U4.4 |
| 1049 | 0x430cc3 | Function | Not a rule | UI U4.4 |
| 1050 | 0x430cff | Function | Not a rule | UI U4.4 |
| 1054 | 0x430fb5 | Function | Not a rule | UI U4.4 |
| 1055 | 0x431074 | Function | Not a rule | UI U4.4 |
| 1056 | 0x431159 | Function | Not a rule | UI U4.4 |
| 1057 | 0x43122f | Function | Not a rule | UI U4.4 |
| 1058 | 0x4312cd | Function | Not a rule | UI U5.2 |
| 1059 | 0x43130d | Function | Not a rule | UI U5.2 |
| 1060 | 0x43134d | Function | Not a rule | UI U5.2 |
| 1061 | 0x431418 | Function | Not a rule | UI U4.2 |
| 1062 | 0x43144f | Function | Not a rule |  |
| 1063 | 0x431484 | Function | Not a rule | UI U4.2 |
| 1064 | 0x43159b | Function | Not a rule | W4 |
| 1065 | 0x43161d | Function | Documented | F23.6, Assets |
| 1066 | 0x4318af | Function | Not a rule | UI U4.4 |
| 1067 | 0x431a70 | Function | Not a rule | UI U4.4 |
| 1068 | 0x431c08 | Function | Not a rule | UI U4.4 |
| 1069 | 0x431c82 | Function | Not a rule | UI U4.2 |
| 1071 | 0x431e61 | Function | Not a rule | UI U4.1 |
| 1072 | 0x432064 | Function | Not a rule | UI U4.3 |
| 1073 | 0x43235c | Function | Documented | F37.1 |
| 1074 | 0x43238b | Function | Not a rule | UI U4.3 |
| 1075 | 0x4323ef | Function | Not a rule |  |
| 1076 | 0x432438 | Function | Not a rule | W4, UI U4.3 |
| 1077 | 0x432622 | Function | Not a rule | UI U4.3 |
| 1078 | 0x4327ad | Function | Not a rule | W4, UI U4.3 |
| 1079 | 0x4329c5 | Function | Not a rule | UI U4.3 |
| 1080 | 0x432b3a | Function | Documented | F23.6, Assets, UI U4.3 |
| 1082 | 0x432dfc | Function | Not a rule | UI U4.3 |
| 1084 | 0x43317b | Function | Not a rule | UI U4.1 |
| 1088 | 0x433420 | Function | Documented | F37.11, UI U6 |
| 1089 | 0x4335d1 | Function | Documented | F37.1 |
| 1091 | 0x43362a | Function | Documented | F37.1, UI U3.2 |
| 1092 | 0x43364c | Function | Documented | F37.1 |
| 1093 | 0x43366e | Function | Documented | F37.1, UI U3.2 |
| 1094 | 0x433690 | Disband Unit dialog | Documented | F37.1, UI U6, F37.12 (.417751) |
| 1095 | 0x4336e7 | Function | Not a rule | UI U6.6 |
| 1096 | 0x4336f6 | Function | Documented | F37.9 |
| 1097 | 0x433884 | Function | Documented | F37.9 |
| 1098 | 0x43391d | Function | Not a rule | UI U6.6 |
| 1099 | 0x43392c | Building at a settlement grid square | Documented | Formulas 36 |
| 1101 | 0x433abe | Demolish button handler | Documented | Formulas 36 |
| 1103 | 0x433d96 | Function | Not a rule | UI U5.2 |
| 1104 | 0x433e99 | Function | Documented | F37.13 |
| 1105 | 0x433f8f | Function | Documented | F37.9, UI U6.2 |
| 1106 | 0x434052 | Function | Documented | F37.13 |
| 1107 | 0x434158 | Function | Not a rule | UI U4.4 |
| 1108 | 0x43417e | Function | Not a rule | UI U4.4 |
| 1112 | 0x434904 | Function | Documented | R6, R7, UI U6.3 |
| 1113 | 0x434b45 | Function | Documented | F37.8 |
| 1114 | 0x434bed | Function | Documented | F37.13 |
| 1115 | 0x434f00 | Function | Documented | F37.1, F37.12 (.417751) |
| 1116 | 0x434fc5 | Function | Documented | F37.13 |
| 1117 | 0x4350d6 | Function | Not a rule |  |
| 1119 | 0x435117 | Function | Documented | F37.13 |
| 1120 | 0x435171 | Function | Not a rule | UI U4.1 |
| 1121 | 0x435205 | Function | Not a rule | UI U4.1 |
| 1122 | 0x435284 | Function | Not a rule | UI U4.1 |
| 1123 | 0x43532a | Function | Documented | F37.13, UI U4.1 |
| 1124 | 0x43540d | Function | Documented | F37.1 |
| 1125 | 0x43544b | Function | Documented | F37.1 (.393524), UI U3.2 |
| 1126 | 0x43561d | Open the research dialog (player) | Documented | Assets: Videos |
| 1127 | 0x4356eb | Function | Documented | F37.1, F37.11 (.412799) |
| 1128 | 0x43576f | Function | Documented | F37.2 |
| 1129 | 0x4357a8 | Function | Documented | F37.2 |
| 1130 | 0x4357dc | Function | Documented | F37.6, F37.1, UI U3.2 |
| 1131 | 0x435959 | Function | Documented | F37.1 |
| 1132 | 0x43597b | Function | Documented | F37.1 |
| 1133 | 0x43599d | Function | Not a rule | UI U6.6 |
| 1135 | 0x435a36 | Function | Documented | F37.6 |
| 1136 | 0x435a47 | Function | Documented | F37.1 |
| 1137 | 0x435a69 | Function | Documented | F37.1 |
| 1138 | 0x435a8b | Open Oolan's advice (menu) | Documented | Assets: Videos |
| 1139 | 0x435b07 | Function | Documented | F37.1 |
| 1140 | 0x435b18 | Function | Not a rule | UI U5 |
| 1141 | 0x435b3f | Function | Documented | F37.1 |
| 1142 | 0x435bea | Function | Documented | F37.1 |
| 1143 | 0x435c8f | Surrender command dialog | Documented | F37.1 |
| 1145 | 0x435d61 | Function | Documented | F37.1, F37.2, F37.12 (.417751) |
| 1146 | 0x435da0 | Function | Not a rule | UI U5.2 |
| 1148 | 0x436018 | Function | Documented | F37.12 |
| 1156 | 0x436440 | Find an event message record by number | Documented | Appendix: Event messages |
| 1157 | 0x436463 | Compare two logged messages by priority | Documented | Appendix: Event messages |
| 1158 | 0x4364a1 | Sort the message log by priority | Documented | Appendix: Event messages |
| 1159 | 0x4364c0 | Show one logged message if its category is checked | Documented | Appendix: Event messages; Assets: Videos |
| 1160 | 0x4366e5 | Events for turn N dialog procedure | Documented | UI U7.2 |
| 1161 | 0x43694d | Advisor question dialog (record: speaker, situation, title, text, picture, buttons) | Documented | Assets: Videos |
| 1162 | 0x436aa8 | Function | Not a rule | UI U7.2 |
| 1163 | 0x436aaf | Function | Not a rule | UI U7.2 |
| 1164 | 0x436b07 | Message 46/47 handler: research dialog | Documented | Assets: Videos |
| 1165 | 0x436c04 | Message 60 handler: research dialog | Documented | Assets: Videos |
| 1166 | 0x436c85 | Message 65 handler: research dialog | Documented | Assets: Videos |
| 1168 | 0x436e83 | Make room in a full message log | Documented | Appendix: Event messages |
| 1169 | 0x436f73 | Add a message to the log | Documented | Appendix: Event messages |
| 1170 | 0x437021 | Post an event message | Documented | Appendix: Event messages |
| 1172 | 0x4371aa | Clear the message log | Documented | Appendix: Event messages |
| 1173 | 0x4371e8 | Event Log dialog | Documented | Appendix: Event messages |
| 1174 | 0x43722d | Any logged message that will be shown? | Documented | Appendix: Event messages |
| 1175 | 0x43727e | Sort the log and show Events for turn N | Documented | Appendix: Event messages |
| 1176 | 0x4372a5 | Message Viewing Options dialog procedure | Documented | Appendix: Event messages |
| 1177 | 0x4373ba | Open Message Viewing Options (dialog 14500) | Documented | Appendix: Event messages |
| 1179 | 0x43746c | Function | Not a rule | UI U1.2 |
| 1210 | 0x438944 | Function | Not a rule |  |
| 1235 | 0x439bc0 | Function | Not a rule | UI U6.2 |
| 1241 | 0x439eda | Function | Not a rule | UI U9.2 |
| 1242 | 0x439f66 | Function | Not a rule | UI U9.2 |
| 1244 | 0x439fda | Function | Not a rule | UI U2.3 |
| 1245 | 0x43a1b8 | Function | Not a rule | UI U2.3 |
| 1246 | 0x43a36f | Function | Not a rule | UI U2.3 |
| 1247 | 0x43a3ca | Function | Not a rule | UI U2.3 |
| 1248 | 0x43a425 | Function | Not a rule | UI U9.2 |
| 1249 | 0x43a458 | Function | Not a rule | UI U2.3 |
| 1250 | 0x43a48b | Function | Not a rule | UI U2.3 |
| 1251 | 0x43a4f8 | Function | Not a rule | UI U2.3 |
| 1252 | 0x43a565 | Function | Not a rule | UI U4.2 |
| 1255 | 0x43a79a | Function | Not a rule | UI U2.3 |
| 1257 | 0x43a978 | Function | Not a rule | UI U2.3 |
| 1258 | 0x43ac05 | Function | Not a rule | UI U2.3 |
| 1260 | 0x43ade8 | Function | Not a rule | UI U2.3 |
| 1261 | 0x43af18 | Function | Not a rule | UI U2.3 |
| 1262 | 0x43af60 | Function | Not a rule | UI U2.3 |
| 1263 | 0x43afac | Function | Not a rule | UI U2.3 |
| 1264 | 0x43b0c1 | Function | Not a rule | UI U2.3 |
| 1265 | 0x43b177 | Function | Not a rule | UI U2.3 |
| 1266 | 0x43b1b7 | Function | Not a rule | UI U2.3 |
| 1267 | 0x43b1e0 | Function | Not a rule | UI U2.3 |
| 1268 | 0x43b267 | Function | Not a rule | UI U2.3 |
| 1269 | 0x43b318 | InitHelp: number the help-topic tree | Documented | F37.3 |
| 1271 | 0x43b40e | Function | Not a rule | UI U6.2 |
| 1272 | 0x43b4d7 | Advice topic display | Documented | F37.3 |
| 1273 | 0x43b6f0 | Function | Not a rule | UI U6.2 |
| 1274 | 0x43b795 | Function | Not a rule | UI U6.2 |
| 1275 | 0x43b7cf | Function | Documented | F37.3 |
| 1276 | 0x43b971 | Function | Documented | F37.3 |
| 1277 | 0x43b9d9 | Open Oolan's advice dialog 10300 at a topic | Documented | F37.3 |
| 1281 | 0x43be42 | Function | Documented | F37.6 |
| 1302 | 0x43cc73 | Function | Not a rule | UI U1.2 |
| 1307 | 0x43d0a8 | Function | Not a rule | UI U6.1 |
| 1319 | 0x43d678 | Planet Type dialog proc (dialog 9700): radio buttons 0x15-0x19, picture = painting of the selected type | Documented | F18.1, Assets: Planet paintings (.270416) |
| 1340 | 0x43ef69 | Function | Not a rule | UI U4.5 |
| 1376 | 0x440730 | Function | Not a rule | UI U1.1 |
| 1377 | 0x440878 | Function | Not a rule |  |
| 1378 | 0x4408e1 | Function | Not a rule | UI U1.1 |
| 1381 | 0x440b9d | Function | Not a rule |  |
| 1382 | 0x440c75 | Function | Not a rule | UI U1.1, UI U2.1 |
| 1383 | 0x440ce2 | Function | Not a rule | UI U1.1, UI U3.2 |
| 1384 | 0x440e56 | Function | Not a rule | UI U6.2 |
| 1385 | 0x440f71 | Function | Documented | UI U6.2 |
| 1386 | 0x440fac | Function | Not a rule | UI U1.5, UI U3.2 |
| 1387 | 0x441073 | Function | Not a rule | UI U1.5, UI U3.2 |
| 1388 | 0x4411b8 | Function | Not a rule | UI U3.2, UI U3 |
| 1389 | 0x4412dd | Function | Not a rule | UI U2.3, UI U6 |
| 1390 | 0x441339 | Function | Not a rule |  |
| 1391 | 0x441390 | Function | Not a rule | UI U2.3 |
| 1392 | 0x441405 | Function | Not a rule |  |
| 1405 | 0x44214a | Function | Not a rule | UI U6.5 |
| 1406 | 0x44235d | Function | Not a rule | UI U6.5 |
| 1407 | 0x44236c | Function | Not a rule | UI U6.5 |
| 1408 | 0x4423ae | Function | Not a rule | UI U6.5 |
| 1409 | 0x4423ce | Function | Not a rule | UI U6.5 |
| 1411 | 0x44252a | Function | Not a rule | UI U6.5 |
| 1413 | 0x442586 | Function | Not a rule | UI U2 |
| 1414 | 0x442622 | Function | Not a rule | UI U1.5 |
| 1415 | 0x44265d | Function | Not a rule | UI U6.5 |
| 1416 | 0x44267d | Function | Not a rule | UI U2.2 |
| 1418 | 0x44275c | Function | Documented | F37.12 |
| 1419 | 0x44279a | New game: set the menu, center the view on the home territory | Not a rule | UI U3.2, UI U9.5 |
| 1431 | 0x442da8 | Function | Not a rule |  |
| 1437 | 0x4435f8 | Function | Documented | UI U6.3, F33.6 (.298050) |
| 1440 | 0x4436ab | Function | Not a rule | UI U6.3 |
| 1460 | 0x444316 | Function | Not a rule | UI U6.3 |
| 1461 | 0x444374 | Function | Not a rule | UI U2 |
| 1462 | 0x444389 | Function | Not a rule | UI U2 |
| 1463 | 0x4443b5 | Function | Documented | F37.6 |
| 1464 | 0x444445 | Function | Documented | F37.6 |
| 1466 | 0x4444c2 | Function | Not a rule | UI U2 |
| 1467 | 0x4444d1 | Function | Documented | F37.1 |
| 1468 | 0x4444f4 | Function | Not a rule | UI U2 |
| 1469 | 0x44452d | Function | Not a rule | UI U2 |
| 1470 | 0x444547 | Function | Not a rule | UI U2 |
| 1472 | 0x444592 | Function | Documented | F37.2 |
| 1473 | 0x444768 | Function | Not a rule | UI U2 |
| 1474 | 0x4447b3 | Function | Documented | F37.8, UI U6.6 |
| 1475 | 0x444805 | Function | Documented | F37.8, UI U6.6 |
| 1476 | 0x444853 | Function | Documented | F37.8, UI U6.6 |
| 1477 | 0x444894 | Function | Documented | F37.8, UI U6.6 |
| 1478 | 0x444a4a | Function | Documented | F37.8, UI U6.6 |
| 1479 | 0x444afa | Function | Documented | F37.1, UI U3.2 |
| 1480 | 0x444b09 | Function | Documented | F37.1, UI U3.2 |
| 1481 | 0x44517b | Function | Not a rule | UI U2 |
| 1482 | 0x445199 | Function | Documented | F37.6, UI U3.2 |
| 1580 | 0x447548 | Function | Not a rule |  |
| 1581 | 0x4477d6 | Function | Not a rule | UI U1.5 |
| 1582 | 0x4477f8 | Function | Not a rule |  |
| 1583 | 0x4479df | Function | Not a rule |  |
| 1584 | 0x447ae4 | Function | Not a rule | UI U6.3 |
| 1585 | 0x447aff | Function | Not a rule | UI U6.3; F37.12 |
| 1586 | 0x447c37 | Function | Not a rule | UI U6.3 |
| 1587 | 0x447c5e | Function | Not a rule | UI U6.3 |
| 1588 | 0x447c7c | Function | Not a rule |  |
| 1589 | 0x447db0 | Function | Documented | B8; UI U6.3 |
| 1627 | 0x449a6a | Function | Not a rule | UI U9.2 |
| 1628 | 0x449ad8 | Function | Not a rule | UI U5.1 |
| 1629 | 0x449b13 | Function | Not a rule | UI U5.1 |
| 1630 | 0x449b51 | Function | Not a rule | UI U5.1, UI U9.2 |
| 1631 | 0x449ba1 | Function | Not a rule |  |
| 1633 | 0x449e13 | Draw a road piece on a settlement square | Documented | W4; Assets: World map group 012 (.99814) |
| 1634 | 0x449e73 | Function | Not a rule | UI U9.2 |
| 1639 | 0x44a1d3 | Function | Not a rule | UI U5.2 |
| 1640 | 0x44a33f | Function | Not a rule | UI U5.2 |
| 1641 | 0x44a387 | Function | Documented | F23.6 |
| 1644 | 0x44a66f | Draw the settlement view | Not a rule | W4, UI U5.2 |
| 1645 | 0x44ab03 | Function | Not a rule | UI U5.2 |
| 1646 | 0x44ab43 | Draw colonist icons on a building (settlement view) | Documented | P5 |
| 1647 | 0x44ac60 | Draw a settlement's buildings and colonists | Documented | P5, P11 |
| 1648 | 0x44aea1 | Function | Documented | F37.1, UI U3.2 |
| 1649 | 0x44aed7 | Function | Not a rule | UI U9.2 |
| 1650 | 0x44af56 | Function | Not a rule | UI U5.2 |
| 1651 | 0x44af6c | Function | Not a rule | UI U9.5 |
| 1652 | 0x44b01c | Function | Not a rule | UI U9.2 |
| 1653 | 0x44b09d | Function | Not a rule |  |
| 1654 | 0x44b0d5 | Function | Not a rule | UI U5.1 |
| 1655 | 0x44b346 | Function | Not a rule | UI U9.2 |
| 1656 | 0x44b434 | Function | Not a rule | UI U4.5 |
| 1657 | 0x44b58f | Function | Not a rule | UI U4.5 |
| 1658 | 0x44b5d8 | Function | Not a rule | UI U4.5 |
| 1659 | 0x44b63f | Function | Not a rule | UI U4.5 |
| 1660 | 0x44b740 | Function | Documented | F37.13 |
| 1661 | 0x44b765 | Function | Not a rule | UI U4.5 |
| 1662 | 0x44b794 | Function | Not a rule | UI U4.5 |
| 1663 | 0x44bb65 | Function | Not a rule | UI U4.5 |
| 1664 | 0x44bbe8 | Function | Not a rule | UI U2.4 |
| 1665 | 0x44bcbc | Function | Not a rule | UI U2.2 |
| 1666 | 0x44bcce | Function | Not a rule | UI U2.3 |
| 1667 | 0x44bde4 | Function | Not a rule | UI U2.3 |
| 1668 | 0x44be48 | Function | Not a rule | UI U2.3 |
| 1669 | 0x44bf9e | Function | Not a rule | UI U2.3 |
| 1670 | 0x44c16c | Show the turn countdown | Not a rule | T2 |
| 1671 | 0x44c180 | Function | Not a rule | UI U2.2 |
| 1672 | 0x44c1ef | Function | Not a rule | UI U2.3 |
| 1673 | 0x44c23b | Function | Not a rule | UI U2.2 |
| 1674 | 0x44c27b | Function | Not a rule |  |
| 1675 | 0x44c31c | Function | Not a rule | UI U2 |
| 1676 | 0x44c357 | Function | Not a rule | UI U2 |
| 1677 | 0x44c366 | Function | Not a rule | UI U2 |
| 1678 | 0x44c375 | Function | Documented | F37.6 |
| 1679 | 0x44c40b | Function | Documented | F37.6, F37.7 |
| 1680 | 0x44c48b | Function | Documented | F37.6 |
| 1681 | 0x44c564 | Function | Documented | F37.6 |
| 1682 | 0x44c61f | Function | Documented | F37.6, UI U3 |
| 1683 | 0x44c701 | Function | Documented | F37.10 |
| 1684 | 0x44c7a0 | Function | Documented | F37.6 |
| 1685 | 0x44c7df | Function | Documented | F37.12 |
| 1686 | 0x44c83a | Function | Not a rule | UI U2.2 |
| 1687 | 0x44c867 | Function | Not a rule | UI U2.2 |
| 1688 | 0x44c899 | Function | Not a rule | UI U4.4 |
| 1689 | 0x44c8c2 | Function | Not a rule | UI U9.1 |
| 1706 | 0x44d0f5 | Function | Documented | F37.12, F37.2 |
| 1707 | 0x44d167 | Function | Documented | F37.12 |
| 1708 | 0x44d2cf | Function | Documented | F37.12 |
| 1709 | 0x44d44d | Function | Documented | F37.12 |
| 1710 | 0x44d4b6 | Function | Documented | F37.12 |
| 1711 | 0x44d4c6 | Function | Documented | F37.12 |
| 1714 | 0x44dd41 | Function | Documented | F37.5 |
| 1715 | 0x44dd4f | Function | Documented | F37.5 |
| 1729 | 0x44e5d3 | Function | Not a rule |  |
| 1749 | 0x44f3c6 | Function | Not a rule | UI U9.2, UI U1.5 |
| 1753 | 0x44f52c | Function | Not a rule | UI U9.4 |
| 1754 | 0x44f557 | Function | Not a rule | UI U9.1 |
| 1772 | 0x44fbec | Function | Not a rule | UI U6.3 |
| 1773 | 0x44fc4d | Function | Documented | R7 |
| 1774 | 0x44fd5f | Function | Documented | R7 |
| 1775 | 0x44ff1b | Function | Not a rule | UI U6.3 |
| 1808 | 0x451d7e | Function | Not a rule | W4 |
| 1809 | 0x451e85 | Function | Not a rule | W4 |
| 1810 | 0x451eb0 | Function | Not a rule | W4 |
| 1811 | 0x451f0a | Function | Not a rule | W4 |
| 1812 | 0x451f44 | Function | Not a rule | W4 |
| 1813 | 0x451fcb | Function | Not a rule | W4 |
| 1815 | 0x45208e | Function | Not a rule | UI U9.3 |
| 1816 | 0x4521dc | Function | Not a rule | UI U9.3 |
| 1828 | 0x4529e9 | Function | Not a rule | UI U9.4 |
| 1830 | 0x452ab9 | Function | Not a rule | UI U9.3 |
| 1833 | 0x452de5 | Function | Documented | F37.6 |
| 1834 | 0x452e42 | Function | Documented | F37.6 |
| 1836 | 0x452f5a | Function | Documented | F37.6, F37.1, UI U3.2 |
| 1837 | 0x452f95 | Function | Not a rule | UI U9.3 |
| 1838 | 0x452ff6 | Function | Documented | F37.6 |
| 1839 | 0x453013 | Function | Documented | F37.6 |
| 1840 | 0x453072 | Function | Documented | F37.6 |
| 1841 | 0x45309f | Function | Documented | F37.6 |
| 1862 | 0x454219 | Function | Documented | F37.12 |
| 1868 | 0x4543dc | Function | Not a rule | UI U9.3 |
| 1872 | 0x454694 | Function | Not a rule |  |
| 1875 | 0x454944 | Function | Not a rule | UI U2.3 |
| 1876 | 0x4549ee | Function | Not a rule | UI U2.3 |
| 1877 | 0x454a4a | Function | Not a rule | UI U4.2, UI U10.1 |
| 1880 | 0x454bdc | Function | Not a rule | UI U2.3 |
| 1881 | 0x454c4d | Function | Not a rule | UI U2.3 |
| 1882 | 0x454c89 | Function | Not a rule | UI U2.3 |
| 1884 | 0x454e2c | Function | Not a rule | UI U2.3 |
| 1885 | 0x454e5a | Function | Not a rule | UI U2.3 |
| 1886 | 0x454e8d | Function | Not a rule | UI U2.3 |
| 1888 | 0x454fd6 | Function | Not a rule | UI U2.3 |
| 1889 | 0x4550db | Function | Not a rule | UI U2.3 |
| 1890 | 0x4551f4 | Seller's waiting dialog for a sale offer | Documented | R7, Diplomacy, UI U6.2 |
| 1891 | 0x45541a | Buyer's dialog for a sale offer | Documented | R7, Diplomacy, UI U6.2 |
| 1893 | 0x45577f | Function | Documented | B15 (.166551) |
| 1894 | 0x4557b6 | Function | Documented | B15 |
| 1895 | 0x455811 | Function | Not a rule | UI U6.1 |
| 1896 | 0x455826 | Function | Not a rule | UI U6.1 |
| 1897 | 0x455879 | Function | Documented | B15 |
| 1898 | 0x455908 | Function | Not a rule | UI U1.2 |
| 1899 | 0x45595f | Function | Not a rule | UI U1.2 |
| 1900 | 0x4559b6 | Function | Not a rule | UI U1.2 |
| 1901 | 0x455a8f | Function | Not a rule | UI U6.5 |
| 1902 | 0x455ace | Function | Not a rule | UI U6.5 |
| 1903 | 0x455b24 | Function | Not a rule | UI U6.5 |
| 1904 | 0x455bb4 | Function | Not a rule | UI U6.2 |
| 1905 | 0x455bcb | Function | Not a rule | UI U6.2 |
| 1911 | 0x45615a | Function | Documented | U10 |
| 1912 | 0x4564a2 | Function | Documented | U10 |
| 1913 | 0x456535 | Function | Documented | U10 |
| 1914 | 0x4567a7 | Function | Documented | F37.13 |
| 1915 | 0x456810 | Function | Not a rule | UI U6.3 |
| 1917 | 0x456aaa | Function | Not a rule | UI U6.3 |
| 1918 | 0x456b03 | Function | Not a rule | UI U6.3, UI U3 |
| 1919 | 0x456c74 | Function | Not a rule | UI U6.3 |
| 1920 | 0x456cae | Building Production dialog draw item: portrait (byte 6 + race offsets, building's own race) | Documented | Assets: Buildings |
| 1921 | 0x456f35 | Function | Not a rule | UI U6.3 |
| 1922 | 0x456f53 | Function | Not a rule | UI U6.3 |
| 1924 | 0x457093 | Function | Not a rule | UI U6.3 |
| 1925 | 0x45719c | Function | Not a rule |  |
| 1926 | 0x457318 | Function | Documented | B3, B8, F37.12 (.417751) |
| 1927 | 0x4578e6 | Function | Documented | B5 |
| 1928 | 0x457aaa | Function | Not a rule | UI U6.3 |
| 1929 | 0x457d00 | Function | Documented | F37.6 |
| 1930 | 0x457e30 | Function | Not a rule |  |
| 1931 | 0x457e6b | Function | Not a rule | UI U7 |
| 1932 | 0x457ec2 | Function | Not a rule | UI U7 |
| 1933 | 0x457f11 | Function | Documented | F37.6 |
| 1934 | 0x457f9c | Function | Not a rule | UI U7 |
| 1935 | 0x457fdd | Function | Not a rule | UI U7 |
| 1936 | 0x45803b | Function | Documented | F23.6 |
| 1937 | 0x45845d | Function | Not a rule | UI U7 |
| 1938 | 0x4584b5 | Function | Documented | F37.9, F37.12, UI U7 |
| 1939 | 0x45858f | Function | Documented | F37.9 |
| 1940 | 0x45866a | Function | Not a rule | UI U6.3 |
| 1941 | 0x4586fe | Statistics list draw item, every kind of row: building icons 40x40 (own: building race; others: slot race, frame 71 Construction Site; Native Shrine +7) | Not a rule | UI U6.3 |
| 1942 | 0x458d43 | Function | Not a rule | UI U7 |
| 1943 | 0x458d61 | Function | Documented | F37.9 |
| 1944 | 0x458e2c | Function | Documented | F37.7, UI U7.1 |
| 1945 | 0x458e5e | Function | Not a rule | UI U7.1 |
| 1946 | 0x458efa | Function | Not a rule | UI U7.1 |
| 1947 | 0x458f4a | Function | Not a rule | UI U7.1 |
| 1948 | 0x458f68 | Function | Documented | F37.7, UI U7.1 |
| 1949 | 0x45915c | Function | Documented | F18.1 |
| 1950 | 0x459273 | Function | Documented | F18.1 |
| 1952 | 0x459805 | Function | Not a rule | UI U6.1 |
| 1953 | 0x4598ac | Function | Not a rule | UI U6.5 |
| 1954 | 0x45995e | Function | Not a rule | UI U6.5 |
| 1955 | 0x4599ee | Function | Not a rule | UI U6.5 |
| 1956 | 0x459a6f | Function | Not a rule | UI U6.5 |
| 1957 | 0x459aca | Function | Not a rule | UI U6.5 |
| 1958 | 0x459ce7 | Function | Not a rule | UI U6.5 |
| 1959 | 0x459d68 | Function | Documented | UI U6.5; F29.3 (.423684) |
| 1960 | 0x45a298 | Function | Not a rule | UI U8.1 |
| 1961 | 0x45a30b | Function | Not a rule | UI U8.1 |
| 1962 | 0x45a40c | Function | Not a rule | UI U8.1 |
| 1963 | 0x45a458 | Function | Not a rule | UI U8.1 |
| 1964 | 0x45a4c8 | Function | Not a rule | UI U8.1 |
| 1965 | 0x45a4ed | Function | Documented | F37.1 |
| 1966 | 0x45a575 | Function | Not a rule | UI U8.1 |
| 1967 | 0x45a5fc | Function | Not a rule | UI U8.1 |
| 1968 | 0x45a6cc | Function | Documented | F29.3, UI U6.5 |
| 1969 | 0x45aa34 | Research dialog: technology painting | Documented | Assets |
| 1970 | 0x45aae7 | Function | Documented | F37.5 |
| 1971 | 0x45ac65 | Function | Documented | F37.5 |
| 1972 | 0x45ac91 | Research dialog init | Documented | F37.5 |
| 1973 | 0x45af0f | Research dialog commands | Documented | F37.5 |
| 1974 | 0x45b091 | Research dialog procedure | Documented | Assets: Videos; F37.5 |
| 1975 | 0x45b0fc | Function | Not a rule | UI U6.5 |
| 1976 | 0x45b3d0 | Function | Documented | F37.9 |
| 1977 | 0x45b442 | Construction-site dialog picture: portrait, race added only for Art Complex and City Center | Documented | Assets: Buildings |
| 1978 | 0x45b4b0 | Function | Documented | F37.9 |
| 1979 | 0x45b64b | Function | Documented | F37.9, UI U6.2 |
| 1980 | 0x45b6d8 | Function | Not a rule |  |
| 1981 | 0x45b6e7 | Function | Documented | F37.9 |
| 1982 | 0x45b705 | Function | Documented | F37.9 |
| 1985 | 0x45b834 | Function | Documented | T4 |
| 1987 | 0x45b95f | Function | Documented | T4 |
| 1990 | 0x45bb67 | Function | Documented | T4 |
| 1991 | 0x45bbe9 | Function | Not a rule | UI U6.1 |
| 1994 | 0x45bd3c | Function | Not a rule | UI U6.3 |
| 1997 | 0x45c28d | Select Building list item: portrait (local race) + name | Documented | Assets: Buildings |
| 1998 | 0x45c310 | Function | Not a rule |  |
| 1999 | 0x45c32e | Function | Not a rule |  |
| 2000 | 0x45c497 | Function | Documented | UI U6.3, F37.12 (.417751) |
| 2004 | 0x45c6c7 | Function | Not a rule | UI U6 |
| 2007 | 0x45c8e5 | Function | Not a rule |  |
| 2009 | 0x45ca25 | Function | Documented | F37.7, F29.1 (.227875), UI U6.1 |
| 2010 | 0x45ca9b | Function | Not a rule | F29.1, UI U6.1 |
| 2015 | 0x45ce94 | Function | Not a rule | UI U6.3 |
| 2016 | 0x45cebe | Function | Not a rule |  |
| 2017 | 0x45cef6 | Function | Documented | F37.9 (.407192) |
| 2018 | 0x45cfc0 | Function | Not a rule | UI U6.3 |
| 2019 | 0x45d02e | Function | Documented | F37.9 |
| 2020 | 0x45d1d0 | Function | Not a rule | F37.9, UI U6.3 |
| 2021 | 0x45d274 | Function | Documented | F37.10 |
| 2022 | 0x45d30b | Function | Documented | F37.10, UI U3 |
| 2023 | 0x45d3e9 | Function | Documented | F37.10 |
| 2024 | 0x45d51a | Function | Documented | F37.10 |
| 2025 | 0x45d71a | Function | Documented | F37.10 |
| 2026 | 0x45d73c | Function | Documented | F37.10 |
| 2027 | 0x45d7d8 | Function | Not a rule | UI U6.3 |
| 2028 | 0x45d855 | Function | Documented | F37.9 |
| 2029 | 0x45d8e4 | Function | Not a rule | UI U3.2; UI U6.3 |
| 2030 | 0x45d8fc | Function | Documented | F37.9, UI U3 |
| 2031 | 0x45d955 | Function | Documented | F37.9 |
| 2032 | 0x45da70 | Function | Not a rule | UI U6.3 |
| 2033 | 0x45da8e | Global Production picture boxes: portraits of the buildings in table 0x4af3bc (City Center by race) | Documented | Assets: Buildings |
| 2034 | 0x45db21 | Function | Not a rule | F37.9, UI U6.3 |
| 2036 | 0x45dc4f | Function | Documented | UI U6.3 |
| 2037 | 0x45dc70 | Function | Documented | UI U6.3 |
| 2038 | 0x45dc91 | Function | Not a rule | UI U6.3 |
| 2040 | 0x45dd65 | Black market dialog commands | Documented | Black market; Assets: Videos |
| 2041 | 0x45dec3 | Black market dialog init | Documented | Black market; Assets: Videos |
| 2042 | 0x45df90 | Function | Not a rule | UI U6.3 |
| 2043 | 0x45dff8 | Function | Not a rule | UI U6.1 |
| 2044 | 0x45e01e | Start menu dialog proc (dialog 8900: Quick Start, Tutorial, New Game, Load Game, Exit Game); picture = planet painting 2, or 0 with Force Small Sprites on | Documented | F29.3, F37.4, Assets: Planet paintings (.270416) |
| 2045 | 0x45e154 | Function | Documented | F37.9 |
| 2046 | 0x45e1b0 | Function | Documented | F37.9 |
| 2047 | 0x45e209 | Function | Documented | F37.9 |
| 2048 | 0x45e30e | Function | Documented | F37.9 |
| 2049 | 0x45e476 | Function | Documented | F37.9 |
| 2050 | 0x45e517 | Function | Documented | F37.9 |
| 2051 | 0x45e681 | Function | Not a rule | F37.9, UI U6.3 |
| 2053 | 0x45e926 | Function | Not a rule | UI U6.1, F18.1 |
| 2054 | 0x45ea17 | Function | Not a rule |  |
| 2055 | 0x45ea2f | Function | Not a rule | UI U6.1, F18.1 |
| 2056 | 0x45ea7d | Function | Not a rule | UI U6.1, UI U3 |
| 2057 | 0x45ead6 | World Creation dialog init | Documented | F18.1 |
| 2059 | 0x45ec40 | Function | Not a rule | Planet paintings |
| 2060 | 0x45ed10 | Function | Not a rule | UI U4.5 |
| 2061 | 0x45ed91 | Function | Not a rule | UI U6.6 |
| 2062 | 0x45eebe | Function | Not a rule | UI U6.6 |
| 2063 | 0x45eeeb | Function | Not a rule |  |
| 2064 | 0x45efa5 | Function | Documented | Formulas 21 (.65958), UI U7 |
| 2065 | 0x45f05b | Function | Not a rule |  |
| 2066 | 0x45f0d7 | Function | Not a rule | UI U6.6 |
| 2201 | 0x4631f4 | Function | Not a rule | UI U6.6 |
| 2202 | 0x463218 | Function | Not a rule | UI U6.6 |
| 2393 | 0x465ab5 | Import stub BWCC32.DLL!DialogBoxParamA | Not a rule |  |
| 2394 | 0x465abb | Import stub BWCC32.DLL!CreateDialogParamA | Not a rule |  |
| 2430 | 0x45a699 | Function | Not a rule | UI U8.1 |
| 2431 | 0x410074 | Function | Not a rule | UI U6.5; T8 |
| 2432 | 0x457b5c | Function | Not a rule | F18.2, UI U6.1 |
| 2434 | 0x45f184 | Function | Not a rule | F37.1, F37.11, UI U6.2 |
| 2435 | 0x426054 | Function | Not a rule |  |
| 2436 | 0x480c84 | Toolbar button list, world view, 48-byte records x22 | Documented | F37.6, UI U2.2 |
| 2437 | 0x4810a4 | Toolbar button list, settlement view, 48-byte records x23 | Documented | F37.6, UI U2.2 |
| 2438 | 0x4814f4 | Toolbar button list, battle view, 48-byte records x10 | Documented | F37.6, UI U2.2, UI U3.2 |
| 2439 | 0x4af3bc | Global Production control groups, 16-byte records x6 | Documented | F37.9, UI U6.3 |
| 2440 | 0x481adc | Sprite group 014 frame records, 16 bytes x22 | Not a rule | UI U8.1, UI U10.6 |
| 2441 | 0x4b3c48 | C runtime character class table (257 bytes) | Not a rule | UI U6.6 |
| 2459 | 0x481a5c | Frame list without a group: Satellite Map race markers, 7 x 13x11 | Not a rule | UI U4.5, UI U10.1 |
| 2460 | 0x483fcc | Frame list without a group: small event pictures, 22 x 32x32 | Not a rule | UI U7.1, UI U6.3, UI U10.1 |
| 2469 | 0x4adc18 | Tint table: 8 bytes 206 to 192, indexed by shade | Not a rule | UI U4.2, UI U10.1 |
| 2475 | 0x47d9a0 | Help tree, 216 records of 28 bytes (picture +8) | Not a rule | F37.3, UI U6 |
| 2499 | 0x4409d5 | Function | Not a rule |  |
| 2500 | 0x45306a | Function | Documented | F37.6 |
