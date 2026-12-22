# 0x45b8cb RaceDialogPickerAdvance
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b8cb |
| Name | RaceDialogPickerAdvance |
| Range | 0x45b8cb-0x45b95f 148 sha256:5e02ff775e4b6936768a75f350c649c3528d5cbbd5e949d6ac3bcd2d51dbec33 |
| System | 2 |
| File | 02_turn_flow/0x45b8cb_RaceDialogPickerAdvance.md |
| Status | written |
| Build order | 8 |
| Tracker | 1986 |
| Rules | T4 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Select Your Race window, 9800: the timer's window from 0x45b9d9, the stored handle 0x57f2f0 from 0x45bc7c) |
| Returns | none |
| Reads | 0x57f2e8:i32 race picker (player number of the colony picking now); 0x47fb48:i32 player count; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 0 none); 0x57f2e4:i32 first race picker (set by the dialog initialization 0x45ba81); 0x4dd920:i32 local player; 0x4af1b0:i32 selected race (0 to 6) |
| Writes | 0x57f2e8:i32 race picker (the next slot whose player type is not 0, wrapping to 0 at the player count); 0x57f2ec:u32 race round done (set to 1 when the picker is back at the first picker); 0x4af1b0:i32 selected race (the drawn free race) |
| Random | none |
| Calls | 0x45b7c2 RaceDialogHeldRacesGray; 0x45b76c FreeRaceRandomPick; 0x4659d7; 0x45b95f RaceDialogSelectedRaceShow; 0x45b834 RaceDialogPickerRecordAndPromptShow |
| Called by | 0x45b9d9 RaceDialogTimerTick; 0x45bc7c RaceChoiceApply |
| Data | dialogs.json |
| Tests |  |

## What it does

Moves the Select Your Race picker on to the next player slot whose player type is not 0 (wrapping to slot 0 at the player count); when that is the first picker again it only sets the round-done flag. Otherwise it grays the races already held, draws a free race as the new picker's selected race, checks its race button (controls 10 to 16) only when the picker is the local player, shows the race's description and video, and sets the dialog text and the OK button for the picker (0x45b834).

## How it is used

Draw order: one second-generator draw per call when the round is not over, through FreeRaceRandomPick 0x45b76c at 0x45b91e (its RandomBelowLimit(7) at 0x45b783), after RaceDialogHeldRacesGray 0x45b7c2 and before 0x45b95f and 0x45b834; none of these other callees draws. Called by the dialog's timer 0x45b9d9 after a computer colony's pick and by 0x45bc7c after a human's command 47.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45b8cb-0x45b8ce
ptr dialog = argument 1     # the Select Your Race window (9800) ; 0x45b8cf
next_slot: u32[0x57f2e8] race_picker = u32[0x57f2e8] + 1     # move to the next player slot ; 0x45b8d2
if i32[0x57f2e8] >= i32[0x47fb48] player_count (signed)          ; 0x45b8d8-0x45b8e3
    u32[0x57f2e8] = 0     # wrap round to slot 0                 ; 0x45b8e5-0x45b8e7
end
if u8[0x4ed50d + i32[0x57f2e8] * 0x25e] player_type == 0, go to next_slot     # player records + 1 (0x25e-byte records from 0x4ed50c); signed product, lower 32 bits kept; an empty slot is skipped ; 0x45b8ec-0x45b8fe
if i32[0x57f2e8] == i32[0x57f2e4] first_race_picker     # back at the slot that picked first: the round is over ; 0x45b900-0x45b90b
{
    u32[0x57f2ec] = 1     # race round done; the next timer tick 0x45b9d9 ends the dialog ; 0x45b90d
    return     # jumps to the frame exit                         ; 0x45b917
}
RaceDialogHeldRacesGray 0x45b7c2()     # enable the race buttons, gray the races already held ; 0x45b919
u32[0x4af1b0] selected_race = FreeRaceRandomPick 0x45b76c()     # second generator draw: RandomBelowLimit(7), moved up past held races ; 0x45b91e-0x45b923
if i32[0x57f2e8] == i32[0x4dd920] local_player                   ; 0x45b928-0x45b933
    CheckRadioButton 0x4659d7(dialog, 10, 16, u32[0x4af1b0] + 10)     # select the race button 10 + race among controls 10 to 16 ; 0x45b935-0x45b943
end
RaceDialogSelectedRaceShow 0x45b95f(dialog, u32[0x4af1b0])     # show the race's description and video (or picture) ; 0x45b948-0x45b94f
RaceDialogPickerRecordAndPromptShow 0x45b834(dialog)     # note the picker in the pick order, set the dialog text and the OK button ; 0x45b954-0x45b955
frame pop ebx; pop ebp; ret 4                                    ; 0x45b95a-0x45b95c
```
