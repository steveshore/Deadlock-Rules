# 0x45b9d9 RaceDialogTimerTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b9d9 |
| Name | RaceDialogTimerTick |
| Range | 0x45b9d9-0x45ba81 168 sha256:c14bbcd05858923ec66e42c6fdf9537a51f2184c85fa6139dd349ca156804d82 |
| System | 2 |
| File | 02_turn_flow/0x45b9d9_RaceDialogTimerTick.md |
| Status | written |
| Build order | 9 |
| Tracker | 1988 |
| Rules | T4 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Select Your Race window, 9800; from its dialog procedure 0x45bbe9 on WM_TIMER) |
| Returns | none (eax is what ComService left) |
| Reads | 0x57f2ec:u32 race round done; 0x57f2e8:i32 race picker (the address is used as a number, read through it); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 0 or 3 and more: computer); 0x4af1d0:i32 early race pick count; 0x57f2f4:early race pick queue of 8-byte entries {u32 player, u32 race at + 4} (the address is used as a number); 0x4af1b0:u8 selected race (low byte); 0x574930:ptr ComService (DLNET network service routine) |
| Writes | 0x4af1b0:i32 selected race (a computer colony's pick); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c) of the picker |
| Random | none |
| Calls | 0x465941; 0x4659a7; 0x45b76c FreeRaceRandomPick; 0x45b8cb RaceDialogPickerAdvance; indirect@0x45ba75 |
| Called by | 0x45bbe9 RaceDialogProcedure |
| Data | none |
| Tests |  |

## What it does

One tick of the Select Your Race dialog's 500-millisecond timer (spec T4 .149529): when the round is done it stops the timer and ends the dialog with 1; when the picker is a computer colony (type 0, or 3 and more) it draws a free race, stores it as the picker's race and moves the picker on (0x45b8cb); for a human picker it only looks in the early pick queue for an entry of the picker and, if one is found, copies its race. Every tick ends with a call of the network service ComService.

## How it is used

Draw order: a computer colony's tick makes two second-generator draws: FreeRaceRandomPick 0x45b76c at 0x45ba29 (the colony's race), then the next picker's preselected race inside RaceDialogPickerAdvance 0x45b8cb (0x45b91e), the second only when the round is not over. A human picker's tick and the closing tick draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45b9d9-0x45b9dd
ptr dialog = argument 1     # the Select Your Race window (9800) ; 0x45b9de
ptr race_picker_address = 0x57f2e8     # the address is used as a number: u32[race_picker_address] is the race picker ; 0x45b9e1
ptr early_pick_queue = 0x57f2f4     # the address is used as a number: entries of 8 bytes {u32 player, u32 race} ; 0x45b9e6
if u32[0x57f2ec] race_round_done != 0                            ; 0x45b9eb-0x45b9f2
{
    KillTimer 0x465941(dialog, 1)     # the 500-millisecond race timer    ; 0x45b9f4-0x45b9f7
    EndDialog 0x4659a7(dialog, 1)     # the dialog returns 1 to 0x45bcef ; 0x45b9fc-0x45b9ff
    go to service                                                ; 0x45ba04
}
if u8[0x4ed50d + i32[race_picker_address] * 0x25e] player_type != 0     # player records + 1 (0x25e-byte records from 0x4ed50c); signed product, lower 32 bits kept ; 0x45ba06-0x45ba14
{
    if sx8(i8[0x4ed50d + i32[race_picker_address] * 0x25e]) < 3 (signed), go to human_picker     # type 1, 2 (or -1): a human picks through the dialog and command 47 ; 0x45ba16-0x45ba27
}
# a computer colony (type 0, or 3 or more) picks at this tick
u32[0x4af1b0] selected_race = FreeRaceRandomPick 0x45b76c()     # second generator draw: RandomBelowLimit(7), moved up past held races ; 0x45ba29-0x45ba2e
u8[0x4ed50e + i32[race_picker_address] * 0x25e] = u8[0x4af1b0]     # player record + 2: race = the low byte of the pick ; 0x45ba33-0x45ba3f
RaceDialogPickerAdvance 0x45b8cb(dialog)     # the turn passes to the next picker ; 0x45ba46-0x45ba47
go to service                                                    ; 0x45ba4c
human_picker: i32 entry = 0                                      ; 0x45ba4e
while entry < i32[0x4af1d0] early_pick_count (signed)     # tested at the top; the jump at 0x45ba50 goes to the test first ; 0x45ba50, 0x45ba6d-0x45ba73
{
    if u32[early_pick_queue + entry * 8] == u32[race_picker_address]     # queued player = the picker ; 0x45ba52-0x45ba57
    {
        u8[0x4ed50e + i32[race_picker_address] * 0x25e] = u8[early_pick_queue + entry * 8 + 4]     # race = the queued race (low byte, 0x57f2f8 + 8 x entry); the entry is not removed and the picker does not move on ; 0x45ba59-0x45ba63
        go to service                                            ; 0x45ba6a
    }
    entry = entry + 1                                            ; 0x45ba6c
}
service: call through u32[0x574930] ComService()     # network service routine of the DLNET library, on every tick ; 0x45ba75
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x45ba7b-0x45ba7e
```
