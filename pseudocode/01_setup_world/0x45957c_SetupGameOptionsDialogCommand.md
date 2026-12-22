# 0x45957c SetupGameOptionsDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45957c |
| Name | SetupGameOptionsDialogCommand |
| Range | 0x45957c-0x459805 649 sha256:dc4528aa34d08f287d968f73b2cf18f5dd50a20f50549e2ab4491f7fde5645d8 |
| System | 1 |
| File | 01_setup_world/0x45957c_SetupGameOptionsDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 1951 |
| Rules | F18.1 |
| Arguments | stdcall ret 0xc; dialog:ptr@[ebp+8] (window handle of the Game Options dialog 9000); command:u32@[ebp+0xc] (wParam of WM_COMMAND: low 16 bits = control id; the whole value is passed to EndDialog); lParam:u32@[ebp+0x10] (not read) |
| Returns | none |
| Reads | 0x47fb50:u32 Random Events option; 0x47fb54:u32 Fast Production option; 0x47fb58:u32 computer skill level (0 to 4 presets, 5 Custom); 0x47fb78:u32 Auto End timer on; 0x47fb7c:u32 Auto End seconds; 0x47fb7c:address Auto End seconds (the address is used as a number for the limit choice); 0x47fb80:u32 Last Player timer on; 0x47fb84:u32 Last Player seconds; 0x47fb84:address Last Player seconds (the address is used as a number for the limit choice); 0x4a1054:u32 text "Oolan's Advice" (message box title); 0x4a1438:u32 Game Options advice text; 0x481b6c:address passed as the fifth argument of 0x45a5fc (the address is used as a number); 0x4af074:u32 computer flags of each preset skill (5 x 32-bit); 0x4af088:u32 victory choice index; 0x4af08c:u32 victory choices (5 x 32-bit: 2, 3, 5, 7, 10 City Centers); 0x4dd8bc:u32 program handle |
| Writes | 0x47fb48:u32 player count (control id - 28); 0x47fb4c:u32 City Centers option of Game Options (the City Center victory target); 0x47fb50:u32 Random Events option (toggled); 0x47fb54:u32 Fast Production option (toggled); 0x47fb58:u32 computer skill level (control id - 36, or 5 Custom); 0x47fb5c:u32 computer flags (copied from the preset skill); 0x47fb78:u32 Auto End timer on (toggled, or 0 when Last Player is switched on); 0x47fb7c:u32 Auto End seconds (held to 3 to 960); 0x47fb80:u32 Last Player timer on (toggled, or 0 when Auto End is switched on); 0x47fb84:u32 Last Player seconds (held to 3 to 960); 0x47fb88:u32 racial abilities option (0 Standard, 1 None, 2 All have best, 3 to 9 all use race option - 3); 0x4af088:u32 victory choice index (control id - 42) |
| Random | none |
| Calls | 0x4659f5; 0x465977; 0x4659a7; 0x45a5fc MessageBoxShow; 0x45915c SetupGameOptionsDialogDifficultyRatingShow; 0x4659e3; 0x465ab5 |
| Called by | 0x459805 SetupGameOptionsDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Handles one WM_COMMAND of the Game Options dialog (9000, F18.1) by control id: radio buttons set the player count, the preset computer skill (with its computer flags) or the victory target, check boxes toggle Random Events, Fast Production and the two timers (switching one timer on switches the other off and unticks its box), Custom opens Custom Difficulty Settings (18200) and sets skill 5 unless it was canceled, Advice shows Oolan's Advice, and each change but Random Events and the timers refreshes the Current Difficulty Rating (0x45915c). OK reads the racial abilities combo box and the Last Player then Auto End seconds, each held to 3 to 960 (signed compares, so 2,147,483,648 or more becomes 3), and ends the dialog with the whole wParam; Cancel only ends the dialog.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi ; 0x45957c-0x459583
u32 command = argument 2     # wParam of WM_COMMAND: low 16 bits = control id ; 0x459584
ptr dialog = argument 1     # window handle of the Game Options dialog ; 0x459587
u32 control = zx16(trunc16(command))                         ; 0x45958a
if control > 0x34 (unsigned), go to done                     ; 0x45958d-0x459590
# the case number is the byte u8[0x4595a3 + control]; the jump goes through the table 0x4595d8
switch on control: cases 0, 3 to 8, 10 to 28, 49, 50 -> done; case 1 -> ok; case 2 -> cancel; case 9 -> advice; cases 29 to 35 -> players; cases 36 to 40 -> skill; case 41 -> custom; cases 42 to 46 -> victory; case 47 -> random_events; case 48 -> fast_production; case 51 -> last_player; case 52 -> auto_end ; 0x459596-0x45959c
# table 0x4595a3, 53 bytes (index)
# table 0x4595d8, 48 bytes (jump)

# OK (control 1)
ok: u32 racial_choice = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x147 CB_GETCURSEL, 0, 0)     # racial abilities combo box ; 0x459608-0x459614
u32[0x47fb88] racial_abilities_option = racial_choice        ; 0x459619
# translated (local_0x4) is written by GetDlgItemInt and never read
u32[0x47fb84] last_player_seconds = GetDlgItemInt 0x465977(dialog, 0x32, address of u32 translated, 0 unsigned)     # Last Player seconds edit box ; 0x45961e-0x45962c
i32 upper_limit_1 = 960     # local_0x8 ; 0x459631
if i32[0x47fb84] >= upper_limit_1 (signed)                   ; 0x459638-0x459640
{
    ptr chosen = address of upper_limit_1                    ; 0x459649
}
else
{
    chosen = 0x47fb84                                        ; 0x459642-0x459647
}
u32[0x47fb84] = u32[chosen]     # at most 960 ; 0x45964c-0x45964e
i32 lower_limit_1 = 3     # local_0xc ; 0x459653
if i32[0x47fb84] <= lower_limit_1 (signed)                   ; 0x45965a-0x459662
{
    chosen = address of lower_limit_1                        ; 0x45966b
}
else
{
    chosen = 0x47fb84                                        ; 0x459664-0x459669
}
u32[0x47fb84] = u32[chosen]     # at least 3; a value of 2,147,483,648 or more is negative here and becomes 3 ; 0x45966e-0x459670
u32[0x47fb7c] auto_end_seconds = GetDlgItemInt 0x465977(dialog, 0x31, address of translated, 0 unsigned)     # Auto End seconds edit box ; 0x459675-0x459683
i32 upper_limit_2 = 960     # local_0x10 ; 0x459688
if i32[0x47fb7c] >= upper_limit_2 (signed)                   ; 0x45968f-0x459697
{
    chosen = address of upper_limit_2                        ; 0x4596a0
}
else
{
    chosen = 0x47fb7c                                        ; 0x459699-0x45969e
}
u32[0x47fb7c] = u32[chosen]     # at most 960 ; 0x4596a3-0x4596a5
i32 lower_limit_2 = 3     # local_0x14 ; 0x4596aa
if i32[0x47fb7c] <= lower_limit_2 (signed)                   ; 0x4596b1-0x4596b9
{
    chosen = address of lower_limit_2                        ; 0x4596c2
}
else
{
    chosen = 0x47fb7c                                        ; 0x4596bb-0x4596c0
}
u32[0x47fb7c] = u32[chosen]     # at least 3 ; 0x4596c5-0x4596c7
EndDialog 0x4659a7(dialog, command)     # the whole wParam is the dialog result ; 0x4596cc-0x4596ce
go to done                                                   ; 0x4596d3

# Cancel (control 2)
cancel: EndDialog 0x4659a7(dialog, command)                  ; 0x4596d8-0x4596da
go to done                                                   ; 0x4596df

# Advice (control 9): message box
advice: MessageBoxShow 0x45a5fc(u32[0x4a1054] title "Oolan's Advice", u32[0x4a1438] Game Options advice text, 4, 0, 0x481b6c) ; 0x4596e4-0x4596f9
go to done                                                   ; 0x4596fe

# Number of Players radio buttons (controls 29 to 35; the dialog has 30 to 35)
players: u32[0x47fb48] player_count = control - 28           ; 0x459703-0x459709
SetupGameOptionsDialogDifficultyRatingShow 0x45915c(dialog)     # Current Difficulty Rating refresh ; 0x45970e-0x45970f
go to done                                                   ; 0x459714

# Computer Skill Level preset radio buttons (controls 36 to 40)
skill: u32[0x47fb58] computer_skill_level = control - 36     ; 0x459719-0x45971f
u32[0x47fb5c] computer_flags = u32[0x4af074 + u32[0x47fb58] * 4]     # computer flags of the preset skill ; 0x459724-0x459730
SetupGameOptionsDialogDifficultyRatingShow 0x45915c(dialog)     # Current Difficulty Rating refresh ; 0x459735-0x459736
go to done                                                   ; 0x45973b

# Victory Condition radio buttons (controls 42 to 46)
victory: u32[0x4af088] victory_choice_index = control - 42   ; 0x459740-0x459746
u32[0x47fb4c] city_centers_option = u32[0x4af08c + u32[0x4af088] * 4]     # 2, 3, 5, 7 or 10 City Centers ; 0x45974b-0x459757
SetupGameOptionsDialogDifficultyRatingShow 0x45915c(dialog)     # Current Difficulty Rating refresh ; 0x45975c-0x45975d
go to done                                                   ; 0x459762

# Random Events check box (control 47); no rating refresh
random_events: u32[0x47fb50] random_events_option = u32[0x47fb50] xor 1 ; 0x459767
go to done                                                   ; 0x45976e

# Fast Production check box (control 48)
fast_production: u32[0x47fb54] fast_production_option = u32[0x47fb54] xor 1 ; 0x459773
SetupGameOptionsDialogDifficultyRatingShow 0x45915c(dialog)     # Current Difficulty Rating refresh ; 0x45977a-0x45977b
go to done                                                   ; 0x459780

# Auto End check box (control 52): switching it on switches Last Player off
auto_end: u32[0x47fb78] auto_end_on = u32[0x47fb78] xor 1    ; 0x459782
if u32[0x47fb78] != 0                                        ; 0x459789-0x459790
{
    u32[0x47fb80] last_player_on = 0                         ; 0x459792-0x459794
    CheckDlgButton 0x4659e3(dialog, 0x33, u32[0x47fb80])     # untick Last Player ; 0x459799-0x4597a2
}
go to done                                                   ; 0x4597a7

# Last Player check box (control 51): switching it on switches Auto End off
last_player: u32[0x47fb80] = u32[0x47fb80] xor 1             ; 0x4597a9
if u32[0x47fb80] != 0                                        ; 0x4597b0-0x4597b7
{
    u32[0x47fb78] = 0                                        ; 0x4597b9-0x4597bb
    CheckDlgButton 0x4659e3(dialog, 0x34, u32[0x47fb78])     # untick Auto End ; 0x4597c0-0x4597c9
}
go to done                                                   ; 0x4597ce

# Custom skill button (control 41): Custom Difficulty Settings, dialog 18200
custom: i32 custom_result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x4718, dialog, 0x459008 its procedure SetupCustomDifficultyDialogProcedure, 0) ; 0x4597d0-0x4597e3
if custom_result != 2     # left any way but Cancel ; 0x4597e8-0x4597eb
{
    u32[0x47fb58] = 5     # Custom ; 0x4597ed
}
SetupGameOptionsDialogDifficultyRatingShow 0x45915c(dialog)     # Current Difficulty Rating refresh; falls through to done ; 0x4597f7-0x4597f8

done: frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x4597fd-0x459802
```
