# 0x459273 SetupGameOptionsDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x459273 |
| Name | SetupGameOptionsDialogInitialize |
| Range | 0x459273-0x45957c 777 sha256:cc2569c35879b1aa0647c34286901d863f1db930b994c202c5768e7b392f6c8b |
| System | 13 |
| File | 13_interface/0x459273_SetupGameOptionsDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 1950 |
| Rules | F18.1 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (the Game Options dialog window, 9000) |
| Returns | none |
| Reads | 0x479338:ptr version limits function (0x42fdf4 full game, 0x42fd99 limited; compared with 0x42fdf4 and called with keys 1, 4 and 5); 0x47fab0:i32 connection kind (-1 single-player); 0x47fabc:u32 TEN launch; 0x4b4cac:u32 MPLAYER launch; 0x47fb78:u32 Auto End timer on; 0x47fb80:u32 Last Player timer on; 0x47fb7c:u32 Auto End seconds; 0x47fb84:u32 Last Player seconds; 0x47fb4c:i32 City Centers to win; 0x4af08c:i32 victory choices (5 entries: 2, 3, 5, 7, 10; entries 0 to 3 searched); 0x4af088:i32 victory choice index; 0x47fb48:i32 number of players (2 to 7); 0x47fb58:i32 computer skill level (0 to 4 presets, 5 Custom); 0x4af074:u32 computer flags of each preset skill (5 entries); 0x47fb50:u32 Random Events option; 0x47fb54:u32 Fast Production option; 0x4a1410:ptr Racial Abilities names (10 string pointers); 0x47fb88:u32 racial abilities option |
| Writes | 0x47fb54:u32 Fast Production option (1 in a network game of the full game; 0 in the limited version); 0x47fb78:u32 Auto End timer on; 0x47fb7c:u32 Auto End seconds (240); 0x4af088:i32 victory choice index (match found, then capped); 0x47fb4c:i32 City Centers to win; 0x47fb80:u32 Last Player timer on (0 in a single-player game); 0x47fb48:i32 number of players (capped); 0x47fb58:i32 computer skill level (capped); 0x47fb5c:u32 computer flags (preset skill only) |
| Random | none |
| Calls | 0x465a61; 0x4659c5; 0x4659ad; indirect@0x45935f; indirect@0x459381; indirect@0x4593a4; indirect@0x4593c7; indirect@0x4593ea; indirect@0x45940d; 0x4659d7; 0x4659e3; 0x465a5b; 0x4659f5; indirect@0x459550; 0x45915c SetupGameOptionsDialogDifficultyRatingShow; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x459805 SetupGameOptionsDialogProcedure |
| Data | setup.json#tables.version_limits; setup.json#tables.victory_cities; setup.json#tables.skill_flags; setup.json#tables.racial_abilities_names; dialogs.json#dialogs.9000 |
| Tests |  |

## What it does

Sets up the Game Options dialog when it opens: in a network game it switches Fast Production on (full game) and, with TEN or MPLAYER and neither timer on, Auto End on at 240 seconds; it matches the City Centers target against the first four victory choices, removes the demo note in the full game, switches Last Player off and disables its controls in a single-player game, caps players, victory choice and skill by the version limits (disabling the radios above them, none in the full game) and copies a preset skill's computer flags. It then sets the radios, check boxes and timer seconds from the settings, fills the Racial Abilities combo box with its ten names and selects the current one, shows the difficulty rating and places the dialog.

## How it is used

Called by the Game Options procedure 0x459805 for WM_INITDIALOG (0x459838), every time the dialog opens in setup state 8.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x459273-0x45927b
u32 dialog = argument 1     # the Game Options dialog window (9000) ; 0x45927c
ptr limits_pointer = 0x479338     # address of u32[0x479338] version limits function: 0x42fdf4 full game, 0x42fd99 limited ; 0x45927f
if i32[0x47fab0] != -1     # 0x47fab0 connection kind: a network game ; 0x459284-0x45928b
{
    if u32[limits_pointer] == 0x42fdf4     # the full game ; 0x45928d-0x459294
    {
        u32[0x47fb54] = 1     # 0x47fb54 Fast Production option switched on ; 0x459296
    }
    if u32[0x47fabc] != 0 or u32[0x4b4cac] != 0     # 0x47fabc TEN launch; 0x4b4cac MPLAYER launch ; 0x4592a0-0x4592b0
    {
        if u32[0x47fb78] == 0 and u32[0x47fb80] == 0     # 0x47fb78 Auto End on; 0x47fb80 Last Player on: neither timer on ; 0x4592b2-0x4592c2
        {
            u32[0x47fb78] = 1     # Auto End switched on          ; 0x4592c4
            u32[0x47fb7c] = 240     # 0x47fb7c Auto End seconds   ; 0x4592ce
        }
    }
}
# Find the victory choice whose City Centers target equals 0x47fb4c, among choices 0 to 3 only (not 4, 10 Cities)
i32 choice = 0                                               ; 0x4592d8
while choice < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4592f2-0x4592f5
{
    if i32[0x4af08c + choice * 4] == i32[0x47fb4c]     # 0x4af08c victory choices (2, 3, 5, 7, 10); 0x47fb4c City Centers to win ; 0x4592da-0x4592e7
    {
        i32[0x4af088] = choice     # 0x4af088 victory choice index ; 0x4592e9
        go to found     # leaves the loop                    ; 0x4592ef
    }
    choice = choice + 1                                      ; 0x4592f1
}
# no match: the index keeps the value it had (1, 3 Cities, at the first opening)
found: i32[0x47fb4c] = i32[0x4af08c + i32[0x4af088] * 4]     # the target becomes that of the choice ; 0x4592f7-0x459303
if u32[limits_pointer] == 0x42fdf4     # the full game: remove the demo note ; 0x459308-0x45930f
{
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 60))     # control 60: the black frame round the note ; 0x459311-0x45931a
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 61))     # control 61: the demo note text ; 0x45931f-0x459328
}
if i32[0x47fab0] == -1     # a single-player game ; 0x45932d-0x459334
{
    u32[0x47fb80] = 0     # Last Player switched off              ; 0x459336-0x459338
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 51), 0)     # Last Player check box disabled ; 0x45933d-0x459348
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 50), 0)     # Last Player seconds box disabled ; 0x45934d-0x459358
}
# Number of Players: capped at version key 1 itself (full game 7, limited 2)
i32 player_limit = call through u32[limits_pointer](1)     # local_0x4 ; 0x45935d-0x459361
i32[0x47fb48] = smaller of i32[0x47fb48] and player_limit (signed)     # 0x47fb48 number of players (2 to 7); chosen through a pointer to the cell or to the local ; 0x459364-0x45937a
i32 control = call through u32[limits_pointer](1) + 30     # first players radio above the limit ; 0x45937f-0x459385
while control <= 35 (signed)     # radios 30 (Two) to 35 (Seven); none in the full game ; 0x459388-0x45938b, 0x45939d-0x4593a0
{
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, control), 0)     ; 0x45938d-0x459397
    control = control + 1                                    ; 0x45939c
}
# Victory Condition: index capped at version key 4 - 1 (full game 4, limited 1)
i32 victory_limit = call through u32[limits_pointer](4) - 1     # local_0x8 ; 0x4593a2-0x4593a7
i32[0x4af088] = smaller of i32[0x4af088] and victory_limit (signed)     # chosen through a pointer ; 0x4593aa-0x4593c0
control = call through u32[limits_pointer](4) + 42     # first victory radio above the limit ; 0x4593c5-0x4593cb
while control <= 46 (signed)     # radios 42 (2 Cities) to 46 (10 Cities); none in the full game ; 0x4593ce-0x4593d1, 0x4593e3-0x4593e6
{
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, control), 0)     ; 0x4593d3-0x4593dd
    control = control + 1                                    ; 0x4593e2
}
# Computer Skill Level: capped at version key 5 - 1 (full game 5, Custom; limited 3, Boosted)
i32 skill_limit = call through u32[limits_pointer](5) - 1     # local_0xc ; 0x4593e8-0x4593ed
i32[0x47fb58] = smaller of i32[0x47fb58] and skill_limit (signed)     # 0x47fb58 computer skill level; chosen through a pointer ; 0x4593f0-0x459406
control = call through u32[limits_pointer](5) + 36     # first skill radio above the limit ; 0x45940b-0x459411
while control <= 40 (signed)     # radios 36 (Hog Tied) to 40 (Supercharged); none in the full game ; 0x459414-0x459417, 0x459429-0x45942c
{
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, control), 0)     ; 0x459419-0x459423
    control = control + 1                                    ; 0x459428
}
if i32[0x47fb58] < 5 (signed)     # a preset skill, not Custom ; 0x45942e-0x459435
{
    u32[0x47fb5c] = u32[0x4af074 + i32[0x47fb58] * 4]     # 0x47fb5c computer flags from 0x4af074 flags of each preset skill ; 0x459437-0x459443
}
CheckRadioButton 0x4659d7(dialog, 42, 46, i32[0x4af088] + 42)     # victory choice ; 0x459448-0x459456
CheckRadioButton 0x4659d7(dialog, 36, 40, i32[0x47fb58] + 36)     # skill; Custom (5) names control 41, outside the range ; 0x45945b-0x459469
CheckRadioButton 0x4659d7(dialog, 30, 35, i32[0x47fb48] + 28)     # players 2 to 7 are radios 30 to 35 ; 0x45946e-0x45947c
CheckDlgButton 0x4659e3(dialog, 47, u32[0x47fb50])     # 0x47fb50 Random Events option ; 0x459481-0x45948a
CheckDlgButton 0x4659e3(dialog, 52, u32[0x47fb78])     # Auto End check box ; 0x45948f-0x459498
CheckDlgButton 0x4659e3(dialog, 51, u32[0x47fb80])     # Last Player check box ; 0x45949d-0x4594a6
SetDlgItemInt 0x465a5b(dialog, 49, u32[0x47fb7c], 0)     # Auto End seconds, written signed ; 0x4594ab-0x4594b6
SetDlgItemInt 0x465a5b(dialog, 50, u32[0x47fb84], 0)     # 0x47fb84 Last Player seconds, written signed ; 0x4594bb-0x4594c6
SendDlgItemMessageA 0x4659f5(dialog, 6, 0x14b, 0, 0)     # CB_RESETCONTENT: empty the Racial Abilities combo box ; 0x4594cb-0x4594d7
i32 option = 0                                               ; 0x4594dc
while option < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x459503-0x459507
{
    i32 item = SendDlgItemMessageA 0x4659f5(dialog, 6, 0x143, 0, u32[0x4a1410 + option * 4])     # CB_ADDSTRING of 0x4a1410 Racial Abilities names ; 0x4594de-0x4594ef
    SendDlgItemMessageA 0x4659f5(dialog, 6, 0x151, item, option)     # CB_SETITEMDATA: the item keeps its option number ; 0x4594f4-0x4594fe
    option = option + 1                                      ; 0x459503
}
SendDlgItemMessageA 0x4659f5(dialog, 6, 0x14e, u32[0x47fb88], 0)     # CB_SETCURSEL: 0x47fb88 racial abilities option ; 0x459509-0x459519
if u32[limits_pointer] == 0x42fdf4     # the full game ; 0x45951e-0x459525
{
    CheckDlgButton 0x4659e3(dialog, 48, u32[0x47fb54])     # Fast Production check box; then jumps over the else branch ; 0x459527-0x459535
}
else
{
    u32[0x47fb54] = 0     # Fast Production switched off          ; 0x459537-0x459539
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 48), 0)     ; 0x45953e-0x459549
}
if call through u32[limits_pointer](5) != 6     # version key 5 below 6: no Custom ; 0x45954e-0x459555
{
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 41), 0)     # Custom button disabled ; 0x459557-0x459562
}
SetupGameOptionsDialogDifficultyRatingShow 0x45915c(dialog)  ; 0x459567-0x459568
DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x45956d-0x45956e
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x459573-0x459579
```
