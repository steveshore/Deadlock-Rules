# 0x435c8f NewGameCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435c8f |
| Name | NewGameCommand |
| Range | 0x435c8f-0x435d3e 175 sha256:cbde02b7c7e781b8d1bea477f9f09d233b9037316b614079c106db60576cb03f |
| System | 13 |
| File | 13_interface/0x435c8f_NewGameCommand.md |
| Status | written |
| Build order | 4 |
| Tracker | 1143 |
| Rules | F37.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47a728-0x47a742:advisor question record template (26 bytes: +4 situation 25, +0x10 u16 picture frame 4; the rest filled here); 0x47fa78:ptr local player record, + 2 (i8 race); 0x4a15d4:ptr text "Surrender Now or Die!"; 0x4a15d8:ptr text "Are you sure you wish to surrender?"; 0x4a1058:ptr text "Ok"; 0x4a105c:ptr text "Cancel"; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x4dd918:u32 quit flag (set to 1 when the current game is to end) |
| Random | none |
| Calls | 0x465ab5; 0x43846e SavedGameFileWrite |
| Called by | 0x444b09 MainWindowCommand |
| Data | dialogs.json; strings.json#tables.string_pointers; menus_keys.json#commands |
| Tests |  |

## What it does

The New Game command (110): the player's own advisor (speaker = the local player's race, situation 25) asks "Surrender Now or Die!" / "Are you sure you wish to surrender?" in dialog 10200 (procedure 0x43694d) with Ok and Cancel; Cancel keeps the game. Otherwise it asks whether to save first: the Save Game prompt (dialog 10500, procedure 0x45a4ed: Yes 1, No 7, Cancel 2); No ends the current game (quit flag 0x4dd918), Yes saves through SavedGameFileWrite 0x43846e(0, 1), asking for the file, and ends the game only when the save succeeds; Cancel, a canceled file choice, a failed save or any other result keeps the game.

## How it is used

Called from the command switch 0x444b09 for menu item File: New Game and Ctrl+N. It draws no random number itself; the question box's procedure 0x43694d draws at most one from the first generator when it opens (its clip pick 0x42a970(race, 25, -1)); the Save Game prompt and SavedGameFileWrite draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x435c8f-0x435c97
copy 26 bytes from 0x47a728 to question     # the advisor question record [ebp-0x1c]: +0 speaker, +4 situation (25 in the template), +8 title, +0xc text, +0x10 u16 picture frame (4 in the template), +0x12 first button text, +0x16 second button text ; 0x435c98-0x435ca7
i32 question.speaker = sx8(i8[u32[0x47fa78] + 2])     # the local player's race: the player's own advisor speaks ; 0x435ca9-0x435cb2
question.title = u32[0x4a15d4]     # "Surrender Now or Die!" ; 0x435cb5-0x435cba
question.text = u32[0x4a15d8]     # "Are you sure you wish to surrender?" ; 0x435cbd-0x435cc2
question.first_button_text = u32[0x4a1058]     # "Ok" (control 10, closes with 1) ; 0x435cc5-0x435cca
question.second_button_text = u32[0x4a105c]     # "Cancel" (control 2, closes with 2) ; 0x435ccd-0x435cd2
i32 answer = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x27d8 (dialog 10200), u32[0x4dd8c4] main window, 0x43694d, address of question) ; 0x435cd5-0x435cef
if answer != 2     # Cancel (or Esc) keeps the game ; 0x435cf4-0x435cf7
    # Ask whether to save first: the Save Game prompt (dialog 10500, procedure 0x45a4ed: Yes 1, No 7, Cancel 2)
    i32 choice = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x2904 (dialog 10500), u32[0x4dd8c4] main window, 0x45a4ed, 0) ; 0x435cf9-0x435d16
    if choice == 7, go to quit     # No: end the game without saving ; 0x435d18-0x435d1b
    if choice - 1 != 0, go to done     # Cancel, or any other result: keep the game ; 0x435d1d-0x435d1e
    if SavedGameFileWrite 0x43846e(0, 1) == 0, go to done     # Yes: save, asking for the file; a canceled file choice or a failed save keeps the game ; 0x435d20-0x435d2b
    quit: u32[0x4dd918] quit flag = 1     # the current game ends ; 0x435d2d
end
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x435d37-0x435d3d
```
