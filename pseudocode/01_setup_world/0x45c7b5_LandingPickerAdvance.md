# 0x45c7b5 LandingPickerAdvance
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c7b5 |
| Name | LandingPickerAdvance |
| Range | 0x45c7b5-0x45c808 83 sha256:6ea1abad7754db3761d941c77b71e7144582b7177ef1d23feb61a5224208c211 |
| System | 1 |
| File | 01_setup_world/0x45c7b5_LandingPickerAdvance.md |
| Status | written |
| Build order | 9 |
| Tracker | 2005 |
| Rules | F29.1 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Select Your Landing Site window, 9875) |
| Returns | none |
| Reads | 0x57f5f0:i32 landing order position (index into 0x57f2c4); 0x47fb48:i32 player count; 0x57f2c4:i32 race-pick order (player numbers in the order they picked a race, filled by 0x45b834; indexed by the position); 0x57f3dc:i32 first landing picker |
| Writes | 0x57f5f0:i32 landing order position (one back, wrapping from -1 to the player count - 1); 0x57f5e8:u32 landing picks done (set to 1 when the turn comes back to the first picker); 0x57f5e4:i32 landing picker (the player whose turn it is) |
| Random | none |
| Calls | 0x45c6c7 LandingDialogPickingPlayerShow |
| Called by | 0x45c808 LandingTimerTick; 0x45ccc4 LandingHomeTerritoryApply |
| Data | none |
| Tests |  |

## What it does

Passes the landing turn to the next colony (spec F29.1): moves one place back in the race-pick order list 0x57f2c4, wrapping round to the last place. When that colony is the first picker every colony has picked and it sets the picks-done flag 0x57f5e8; else it makes that colony the picker and refreshes the screen for it (0x45c6c7).

## How it is used

Called after each landing, by the timer tick 0x45c808 for a computer pick and by command 46 0x45ccc4 for a human pick; the timer closes the screen at its next tick once the flag is set.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45c7b5-0x45c7b6
# argument 1: ptr dialog, the Select Your Landing Site window (9875)
i32[0x57f5f0] landing_order_position = i32[0x57f5f0] - 1     # the turn passes back one place in the race-pick order ; 0x45c7b8
if i32[0x57f5f0] < 0     # jns: the sign of the result of the decrement ; 0x45c7be
{
    i32[0x57f5f0] = i32[0x47fb48] player_count - 1     # wrap round to the last place ; 0x45c7c0-0x45c7c6
}
i32 next_picker = i32[0x57f2c4 + i32[0x57f5f0] * 4]     # race-pick order: player numbers in the order they picked a race ; 0x45c7cb-0x45c7d0
if next_picker == i32[0x57f3dc] first_landing_picker     # round complete: every colony has picked ; 0x45c7d7-0x45c7dd
{
    u32[0x57f5e8] landing_picks_done = 1     # the next timer tick 0x45c808 closes the screen; then jump past the else ; 0x45c7df-0x45c7e9
}
else
{
    i32[0x57f5e4] landing_picker = i32[0x57f2c4 + i32[0x57f5f0] * 4]     # read again from the list ; 0x45c7eb-0x45c7f7
    LandingDialogPickingPlayerShow 0x45c6c7(dialog)     # show the screen for the new picker (the local player gets the pick prepared and OK enabled; others are shown as picking) ; 0x45c7fc-0x45c7ff
}
frame pop ebp; ret 4                                             ; 0x45c804-0x45c805
```
