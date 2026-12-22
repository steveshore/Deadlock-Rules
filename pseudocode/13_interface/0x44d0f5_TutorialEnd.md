# 0x44d0f5 TutorialEnd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44d0f5 |
| Name | TutorialEnd |
| Range | 0x44d0f5-0x44d167 114 sha256:7f4218848547567098ec4b7b668763eaefeafbf9c7af84088bbd4a171b68876e |
| System | 13 |
| File | 13_interface/0x44d0f5_TutorialEnd.md |
| Status | written |
| Build order | 6 |
| Tracker | 1706 |
| Rules | F37.12; F37.2 |
| Arguments | none |
| Returns | none |
| Reads | 0x4dd8d0:u32 game menu (menu 100); 0x4dd8c4:u32 main window |
| Writes | 0x499c20:u32 tutorial runs (0); 0x47fac4:u32 tutorial done (1; saved in DEADLOCK.PRF +0x5e); 0x499c34:u32 current tutorial step (0); 0x499c3c-0x499e44:u16 times shown of each tutorial step-table record (52 records of 10 bytes, +0 of each set to 0) |
| Random | none |
| Calls | 0x44c7df ToolbarAllListsButtonsEnable; 0x4659b3; 0x4659b9 |
| Called by | 0x43d264 SetupStateTwoStartMenu; 0x440fac GameCloseAndResourcesFree; 0x44d2cf TutorialMessageDialogProcedure; 0x44d4c6 TutorialStepCheckAndAdvance |
| Data | none |
| Tests |  |

## What it does

Ends the tutorial (F37.12): clears the tutorial-runs flag, sets tutorial done, sets the current step and the times shown of all 52 step-table records to 0, enables every button of the three toolbar lists (0x44c7df), enables top menus 1 to 5 by position when the game menu exists, and redraws the menu bar when the main window exists.

## How it is used

The start menu state 0x43d264 calls it before every opening of the menu (so tutorial done is always 1 there); the game close 0x440fac calls it after every game and when a loaded game replaces the world; the Oolan's Advice procedure 0x44d2cf calls it for End Tutorial (control 2) before ending the box; the step machine 0x44d4c6 calls it after step 49 has shown records 49 to 51 (0x44dc6d).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x44d0f5-0x44d0f8
u32[0x499c20] tutorial_runs = 0     # eax is cleared and stored  ; 0x44d0f9-0x44d0fb
u32[0x47fac4] tutorial_done = 1     # saved in DEADLOCK.PRF (+0x5e) ; 0x44d100
u32[0x499c34] current_tutorial_step = 0     # eax is cleared and stored ; 0x44d10a-0x44d10c
i32 record = 0                                                   ; 0x44d111
while record < 0x34 (signed)     # 52 step-table records; tested at the end of each pass; the first pass always runs ; 0x44d121-0x44d124
{
    u16[0x499c3c + (record + record * 4) * 2] times_shown = 0     # record x 10 bytes: times shown of each tutorial step-table record ; 0x44d113-0x44d116
    record = record + 1                                          ; 0x44d120
}
ToolbarAllListsButtonsEnable 0x44c7df()     # every button of the three toolbar lists ; 0x44d126
if u32[0x4dd8d0] game_menu != 0                                  ; 0x44d12b-0x44d132
{
    i32 position = 1                                             ; 0x44d134
    while position <= 5 (signed)     # top menus 1 to 5 (all but File); tested at the end of each pass; the first pass always runs ; 0x44d14b-0x44d14e
    {
        EnableMenuItem 0x4659b3(u32[0x4dd8d0] game_menu, position, 0x400 (MF_BYPOSITION, MF_ENABLED)) ; 0x44d139-0x44d145
        position = position + 1                                  ; 0x44d14a
    }
}
if u32[0x4dd8c4] main_window != 0                                ; 0x44d150-0x44d157
    DrawMenuBar 0x4659b9(u32[0x4dd8c4] main_window)              ; 0x44d159-0x44d15f
end
frame pop ebx; pop ebp; ret                                      ; 0x44d164-0x44d166
```
