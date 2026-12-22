# 0x444a4a CheatCodeCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444a4a |
| Name | CheatCodeCommand |
| Range | 0x444a4a-0x444afa 176 sha256:9d79e22c2fa073d612d8a865728040a5a233f10e57a04fb60afd725dd8e4af49 |
| System | 13 |
| File | 13_interface/0x444a4a_CheatCodeCommand.md |
| Status | written |
| Build order | 21 |
| Tracker | 1478 |
| Rules | F37.8; UI U6.6 |
| Arguments | cdecl; none |
| Returns | none (eax holds the last call's result; the caller 0x444b09 does not read it) |
| Reads | 0x47fab0:u32 connection kind (-1 no network); 0x479338:u32 version limits routine (0x42fdf4 in the full version); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x480087:text 'Pied Piper Sentinel' (message box title, address passed only); 0x48009b:text 'Nice try, but that special code is not authorized under section 4.2.5 of the secret code police manual.' (address passed only); 0x481adc:address frame record 0 of the 64 x 64 frame table of sprite group 014 (the message box picture, passed on) |
| Writes | none directly (the cheats 0x4447b3, 0x444853 and 0x444805 change the game) |
| Random | none |
| Calls | 0x465ab5; 0x4447b3 StocksAndCreditsCheat; 0x444853 ResearchCompleteCheat; 0x444805 HousingFillCheat; 0x45a5fc MessageBoxShow |
| Called by | 0x444b09 MainWindowCommand |
| Data | dialogs.json; menus_keys.json#command_codes; strings.json#tables.code_literals; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Command 961 (Ctrl+F1, spec F37.8): only in a single-player game (0x47fab0 = -1) of the full version (0x479338 holds 0x42fdf4) it opens Command Code Input (dialog 8800, procedure 0x444894) and acts on its result through the jump table 0x444a94: 1 MAKE IT SO (0x4447b3), 2 GHOTI (0x444853), 3 FRODO (0x444805), 4 TOUCHE opens Show Video (dialog 10510, procedure 0x42b5d8), 5 SAGE RAT shows the Pied Piper Sentinel message box with one Cancel button (buttons 2); -1 (a wrong code, Esc, the close box) and 0 do nothing and give no message.

## How it is used

Called only by the menu command switch 0x444b09 for command 961 (at 0x445113), in every view. Draw order: it draws nothing itself, and neither do StocksAndCreditsCheat 0x4447b3 and ResearchCompleteCheat 0x444853 (their stats-bar paths reach 0x42a312 only as a forecast, which skips its Art roll); FRODO's HousingFillCheat 0x444805 ends with MapAreaRedraw 0x425168, which in the settlement view draws through 0x44ac60, for each road traffic mover it adds in drawing order, the mover's speed (0x451ee5) and then its first way (0x451dea), and then 0x421ac3(1) once for each random script entry (0x421d17) in sprite-list order, and in the isometric world view can make at most one first-generator draw in the music tick 0x44f5a3 (only when a track ends during the drawing); the top-down world and battle views draw nothing; while a modal box is open (Command Code Input, Show Video, the message box) its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x444a4a-0x444a4b
if u32[0x47fab0] != -1, go to done     # connection kind: a network game; the command does nothing ; 0x444a4d-0x444a54
if u32[0x479338] != 0x42fdf4, go to done     # version limits routine: not the full version (0x42fdf4); the command does nothing ; 0x444a5a-0x444a65
i32 code = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x2260 (Command Code Input, dialog 8800), u32[0x4dd8c4] main window, 0x444894 CommandCodeInputDialogProcedure, 0)     # 1 to 5 for the code typed, -1 for any other text, Esc or the close box ; 0x444a6b-0x444a83
if code > 5 (unsigned), go to done     # -1 (a wrong code, Esc or the close box): nothing, and no message ; 0x444a88-0x444a8b
switch code (table 0x444a94): case 0 -> done; case 1 -> make_it_so; case 2 -> ghoti; case 3 -> frodo; case 4 -> touche; case 5 -> sage_rat ; 0x444a8d
# table 0x444a94, 24 bytes (jump)
make_it_so: StocksAndCreditsCheat 0x4447b3()     # MAKE IT SO: 100 of each resource in the home territory, 5,000 credits ; 0x444aac
frame pop ebp; ret                                               ; 0x444ab1-0x444ab2
ghoti: ResearchCompleteCheat 0x444853()     # GHOTI: the technology being researched is learned ; 0x444ab3
frame pop ebp; ret                                               ; 0x444ab8-0x444ab9
frodo: HousingFillCheat 0x444805()     # FRODO: every own territory's population set to its housing room ; 0x444aba
frame pop ebp; ret                                               ; 0x444abf-0x444ac0
touche: DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x290e (Show Video, dialog 10510), u32[0x4dd8c4] main window, 0x42b5d8 ShowVideoDialogProcedure, 0)     # TOUCHE ; 0x444ac1-0x444ad9
frame pop ebp; ret                                               ; 0x444ade-0x444adf
sage_rat: MessageBoxShow 0x45a5fc(0x480087 title "Pied Piper Sentinel", 0x48009b text "Nice try, but that special code is not authorized under section 4.2.5 of the secret code police manual.", 2 (one button, Cancel), 0 (no advice), 0x481adc picture record, frame 0 of sprite group 014)     # SAGE RAT ; 0x444ae0-0x444af3
done: frame pop ebp; ret     # eax holds the last call's result; the caller does not read it ; 0x444af8-0x444af9
```
