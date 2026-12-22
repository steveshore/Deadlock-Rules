# 0x45ba81 RaceDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ba81 |
| Name | RaceDialogInitialize |
| Range | 0x45ba81-0x45bb67 230 sha256:4ad9a2dd58c28f3dbec566a6dfb501425c6fe14754d93539242bbba4611d8bb5 |
| System | 2 |
| File | 02_turn_flow/0x45ba81_RaceDialogInitialize.md |
| Status | written |
| Build order | 24 |
| Tracker | 1989 |
| Rules | T4 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Select Your Race window, 9800; from its dialog procedure 0x45bbe9 on WM_INITDIALOG) |
| Returns | none (eax is what the last call left; the dialog procedure returns 1 itself) |
| Reads | 0x4dd918:u32 quit flag; 0x47fab0:i32 connection kind (-1 single player); 0x4dd920:i32 local player; 0x47fb48:i32 player count; 0x4af1b0:i32 selected race (read back after it is drawn) |
| Writes | 0x57f2f0:ptr Select Your Race dialog window handle; 0x57f2ec:u32 race round done (set to 0); 0x57f2c4:i32 race-pick order list, 7 entries of 4 bytes (the address is passed to memset 0x45f34c: all set to 0; not on the quit path); 0x57f2e0:i32 race-pick order count (set to 0); 0x57f2e4:i32 first race picker; 0x57f2e8:i32 race picker (both the local player in a single-player game, else a random slot below the player count); 0x4af1b0:i32 selected race (a random race 0 to 6) |
| Random | second generator x2 @0x45bb12,0x45bb33 |
| Calls | 0x44252a NetworkSynchronizationSingleWait; 0x4659a7; 0x45f34c; 0x465a37; 0x430287 DebugLogMessageWrite; 0x440678 RandomBelowLimit; 0x45b7c2 RaceDialogHeldRacesGray; 0x45b834 RaceDialogPickerRecordAndPromptShow; 0x45b95f RaceDialogSelectedRaceShow; 0x4659d7; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45bbe9 RaceDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Sets up the Select Your Race dialog (spec T4 .149529): stores its window, clears the round-done flag, runs the network synchronization 0x44252a, and ends the dialog with 0 at once if the program is closing. Otherwise it clears the race-pick order list and count, starts the 500-millisecond timer (on failure it writes "Couldn't get a timer." to DEBUG.TXT and ends the dialog with 0, but goes on with the rest), makes the local player (single player) or a random slot (network) the first picker, grays held races, notes the picker in the order list (0x45b834), draws any race 0 to 6 as the selected race, shows it and checks its race button, and places the dialog on the screen.

## How it is used

Draw order: the network synchronization 0x44252a first (through 0x4423ce, in a network game the host draws one RandomShort 0x44066c at 0x44243a); then, unless the quit flag is set, in a network game RandomBelowLimit(player count) at 0x45bb12 for the first picker, then always RandomBelowLimit(7) at 0x45bb33 for the selected race; RaceDialogHeldRacesGray 0x45b7c2, 0x45b834, 0x45b95f and 0x441339 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45ba81-0x45ba84
ptr dialog = argument 1     # the Select Your Race window (9800) ; 0x45ba85
u32[0x57f2f0] race_dialog_window = dialog     # RaceChoiceApply 0x45bc7c waits for this to be non-zero ; 0x45ba88
u32[0x57f2ec] race_round_done = 0                                ; 0x45ba8e-0x45ba90
NetworkSynchronizationSingleWait 0x44252a()     # network synchronization: 0x44235d, 0x4423ce (in a network game the host draws one RandomShort 0x44066c at 0x44243a), 0x4423ae ; 0x45ba95
if u32[0x4dd918] quit_flag != 0     # the program is closing     ; 0x45ba9a-0x45baa1
{
    EndDialog 0x4659a7(dialog, 0)     # the dialog will end with 0 ; 0x45baa3-0x45baa6
    return     # jumps to the frame exit; the race-pick order is not cleared ; 0x45baab
}
call 0x45f34c(0x57f2c4, 0, 0x1c)     # memset (cdecl): race-pick order list, 7 entries of 4 bytes, to 0 ; 0x45bab0-0x45babe
u32[0x57f2e0] race_pick_order_count = 0     # next free entry of the race-pick order list ; 0x45bac1-0x45bac3
u32 timer = SetTimer 0x465a37(dialog, 1, 500, 0)     # timer id 1, 500 milliseconds; its ticks run 0x45b9d9 ; 0x45bac8-0x45bad2
if timer == 0                                                    ; 0x45bad7-0x45bad9
{
    DebugLogMessageWrite 0x430287(0x4af253 "Couldn't get a timer.")     # a line in DEBUG.TXT ; 0x45badb-0x45bae0
    EndDialog 0x4659a7(dialog, 0)     # the dialog will end with 0; EndDialog returns and the initialization goes on below ; 0x45bae5-0x45bae8
}
if i32[0x47fab0] connection_kind == -1     # single-player game  ; 0x45baed-0x45baf4
{
    i32 first_picker = u32[0x4dd920] local_player                ; 0x45baf6
    u32[0x57f2e4] first_race_picker = first_picker               ; 0x45bafb
    u32[0x57f2e8] race_picker = first_picker     # then jumps past the network branch ; 0x45bb00-0x45bb05
}
else
{
    first_picker = RandomBelowLimit 0x440678(i32[0x47fb48] player_count, 0x4af269 'RaceInit')     # second generator draw: a slot 0 to player count - 1, whatever its player type; the text is never read ; 0x45bb07-0x45bb12
    u32[0x57f2e4] first_race_picker = first_picker               ; 0x45bb17
    u32[0x57f2e8] race_picker = first_picker                     ; 0x45bb1c
}
RaceDialogHeldRacesGray 0x45b7c2()     # enable the race buttons, gray the races already held ; 0x45bb21
RaceDialogPickerRecordAndPromptShow 0x45b834(dialog)     # store the picker in race-pick order entry u32[0x57f2e0] (entry 0) and count it, set the dialog text and the OK button ; 0x45bb26-0x45bb27
u32[0x4af1b0] selected_race = RandomBelowLimit 0x440678(7, 0x4af269 'RaceInit')     # second generator draw: any race 0 to 6, held or not ; 0x45bb2c-0x45bb38
RaceDialogSelectedRaceShow 0x45b95f(dialog, i32[0x4af1b0])     # show the race's description and video (or picture) ; 0x45bb3d-0x45bb44
CheckRadioButton 0x4659d7(dialog, 10, 16, i32[0x4af1b0] + 10)     # select race button 10 + race among controls 10 to 16, whoever is picking ; 0x45bb49-0x45bb57
DialogPlaceCenteredUpperThird 0x441339(dialog)     # places the dialog: centered across, a third of the way down the screen ; 0x45bb5c-0x45bb5d
frame pop ebx; pop ebp; ret 4                                    ; 0x45bb62-0x45bb64
```
