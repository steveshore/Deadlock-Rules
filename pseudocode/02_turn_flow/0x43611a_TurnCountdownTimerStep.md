# 0x43611a TurnCountdownTimerStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43611a |
| Name | TurnCountdownTimerStep |
| Range | 0x43611a-0x4361bc 162 sha256:8e3b246d3f3de9f2e3d2484461b04ee2216c513d3bff34ddf3254539635ca55b |
| System | 2 |
| File | 02_turn_flow/0x43611a_TurnCountdownTimerStep.md |
| Status | written |
| Build order | 23 |
| Tracker | 1151 |
| Rules | T2; T8 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4d1e88:u32 countdown start time (milliseconds from timeGetTime); 0x47a748:u32 countdown running; 0x47fb80:u32 Last Player timer on; 0x47fb84:u32 Last Player seconds; 0x47fb78:u32 Auto End timer on; 0x47fb7c:u32 Auto End seconds; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6); 0x4ed514:u8 player records + 8 turn done; 0x47a744:i32 seconds left last shown by this step |
| Writes | 0x47a748:u32 countdown running (0 when it runs out); 0x47a744:i32 seconds left last shown by this step (written only here); the toolbar seconds through 0x44c16c; turn done and command 48 through SendEndTurn 0x4464b1 |
| Random | none |
| Calls | 0x465b81; 0x4464b1 SendEndTurn; 0x44c16c ToolbarCountdownSecondsSet |
| Called by | 0x4257c9 MapAreaWindowTimerStep |
| Data | none |
| Tests |  |

## What it does

While a turn countdown runs, works out the whole seconds left: the Last Player length (0x47fb84) when Last Player is on, otherwise the Auto End length (0x47fb7c) when Auto End is on, otherwise 0, minus the whole seconds since the countdown started (unsigned difference of timeGetTime values divided by 1,000, rounded down). When that is 0 or less (signed) it stops the countdown and ends the turn of every slot 0 to 6 whose player type is not 0 and whose turn is not done, in slot order, each through SendEndTurn 0x4464b1 (command 48); then, whenever the seconds left differ from the value it last showed, it stores and shows them (0x44c16c), so on the step that runs out the toolbar shows 0 or a value below 0.

## How it is used

Called on every pass of 0x4257c9: in the battle view (0x47fa9c = 2) always, in the other views only when 0x4bf68c is not 0. TurnCountdownStart 0x4360f7 starts the countdown and shows its length without updating 0x47a744.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x43611a-0x43611e
u32 now = timeGetTime 0x465b81()     # milliseconds            ; 0x43611f-0x436126
u32 elapsed_seconds = (now - u32[0x4d1e88] countdown_start_time) / 1000     # unsigned, wraps, rounds down ; 0x436128-0x436135
if u32[0x47a748] countdown_running != 0                       ; 0x436137-0x43613e
    i32 seconds_left = 0                                       ; 0x436140
    if u32[0x47fb80] last_player_timer_on != 0                 ; 0x436142-0x436149
        seconds_left = u32[0x47fb84] last_player_seconds - elapsed_seconds     # wraps ; 0x43614b-0x436153
    else
        if u32[0x47fb78] auto_end_timer_on != 0, seconds_left = u32[0x47fb7c] auto_end_seconds - elapsed_seconds     # wraps ; 0x436155-0x436164
    end
    if seconds_left <= 0 (signed)     # the countdown has run out ; 0x436166-0x436168
        u32[0x47a748] countdown_running = 0                    ; 0x43616a-0x43616c
        i32 slot = 0                                           ; 0x436171
        while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43619a-0x43619d
            if i8[0x4ed50d + slot * 0x25e] != 0 and u8[0x4ed514 + slot * 0x25e] == 0     # player record + 1 player type (in play), + 8 turn done ; 0x436173-0x436191
                SendEndTurn 0x4464b1(slot)     # ends that colony's turn and sends command 48 ; 0x436193-0x436194
            end
            slot = slot + 1                                     ; 0x436199
        end
    end
    if seconds_left != u32[0x47a744] seconds_left_shown       ; 0x43619f-0x4361a5
        u32[0x47a744] seconds_left_shown = seconds_left        ; 0x4361a7
        ToolbarCountdownSecondsSet 0x44c16c(u32[0x47a744])     # shows the seconds on the toolbar (0x4816dc) and redraws it ; 0x4361ad-0x4361b3
    end
end
frame pop esi; pop ebx; pop ebp; ret                          ; 0x4361b8-0x4361bb
```
