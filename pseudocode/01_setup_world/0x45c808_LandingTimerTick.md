# 0x45c808 LandingTimerTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c808 |
| Name | LandingTimerTick |
| Range | 0x45c808-0x45c8e5 221 sha256:28a78b3ff02ad493646c451eaf1131fd19a8c18efea9590788f5c390ad56cf9c |
| System | 1 |
| File | 01_setup_world/0x45c808_LandingTimerTick.md |
| Status | written |
| Build order | 10 |
| Tracker | 2006 |
| Rules | F29.1 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Select Your Landing Site window, 9875; from its dialog procedure 0x45ca9b on WM_TIMER) |
| Returns | none (eax is what ComService left) |
| Reads | 0x57f5e8:u32 landing picks done; 0x57f5e4:i32 landing picker (player number); 0x4ed50d:i8 player records + 1 player type (0x4ed50c + 0x25e x player; 0 or 3 and more: computer); 0x57f5e0:u32 neighbor rule dropped for computer landing picks; 0x574930:ptr ComService (DLNET network service routine) |
| Writes | 0x57f5e0:u32 neighbor rule dropped (set to 1 when a computer pick finds nothing with the rule); 0x4ed50c+0x6:i16 home (landing) territory number, player records of 0x25e bytes (0x4ed512 + 0x25e x player); 0x4f241e+0x20:i8 territory owner, territory records of 0x6ce bytes (0x4f243e + 0x6ce x territory) |
| Random | none |
| Calls | 0x45417a MovieAndAdvisorClipWindowsClose; 0x465941; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x4659a7; 0x45cb34 LandingBestScoringTerritory; 0x45c58c LandingBarredTerritoriesMark; 0x45c7b5 LandingPickerAdvance; 0x45ed10 TerritoryPickerMapDraw; indirect@0x45c8d9 |
| Called by | 0x45ca9b LandingDialogProcedure |
| Data | none |
| Tests |  |

## What it does

One tick of the landing screen's 1-second timer (spec F29.1 .228350). When every colony has picked it closes the race movie, stops the timer, clears the landing flag bits of every territory and ends the dialog with 1; else, when the picker is a computer colony (type 0, or 3 and more), it picks the best scoring territory (0x45cb34; on -1 it drops the neighbor rule for good and picks again), makes it the colony's home territory and property, adds the barred marks (0x45c58c), passes the turn on (0x45c7b5) and redraws the map. Every tick ends with a call of the network service ComService.

## How it is used

A human picker (type 1 or 2) is only waited for: the pick arrives through command 46 (0x45ccc4).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45c808-0x45c80c
ptr dialog = argument 1     # the Select Your Landing Site window (9875) ; 0x45c80d
if u32[0x57f5e8] landing_picks_done != 0                         ; 0x45c810-0x45c817
{
    MovieAndAdvisorClipWindowsClose 0x45417a()     # close the race movie pop-up and the advisor video ; 0x45c819
    KillTimer 0x465941(dialog, 1)     # the 1-second landing timer ; 0x45c81e-0x45c821
    FlagBitsOfAllTerritoriesClear 0x4350f5(6)     # clear bits 0x4 (barred for landing) and 0x2 (picked) of every territory ; 0x45c826-0x45c828
    EndDialog 0x4659a7(dialog, 1)     # the dialog returns 1 to 0x45cd1c ; 0x45c82d-0x45c830
    go to service                                                ; 0x45c835
}
i32 picker = i32[0x57f5e4] landing_picker     # the multiply by 0x12f (x 2 in the address) is the record offset ; 0x45c83a
if u8[0x4ed50d + picker * 0x25e] player_type != 0     # player records + 1 (0x25e-byte records from 0x4ed50c); signed product, lower 32 bits kept ; 0x45c844-0x45c84c
{
    if sx8(i8[0x4ed50d + picker * 0x25e]) < 3 (signed), go to service     # a human (type 1 or 2) picks through the dialog and command 46 ; 0x45c84e-0x45c863
}
# a computer colony (type 0, or 3 or more) picks at this tick
i32 territory = LandingBestScoringTerritory 0x45cb34(i32[0x57f5e4], 1, u32[0x57f5e0] neighbor_rule_dropped) ; 0x45c865-0x45c878
if territory == -1     # nothing meets the neighbor rule ; 0x45c87a-0x45c87d
{
    u32[0x57f5e0] = 1     # dropped for this and every later pick of this landing screen ; 0x45c87f
    territory = LandingBestScoringTerritory 0x45cb34(i32[0x57f5e4], 1, u32[0x57f5e0])     # its result is not tested again ; 0x45c889-0x45c89c
}
u16[0x4ed512 + i32[0x57f5e4] * 0x25e] = trunc16(territory)     # player record + 6: home territory ; 0x45c89e-0x45c8a8
u8[0x4f243e + territory * 0x6ce] = u8[0x57f5e4]     # territory record + 0x20: owner = the picker (low byte); territory records 0x6ce bytes from 0x4f241e; signed product, lower 32 bits kept ; 0x45c8b0-0x45c8bc
LandingBarredTerritoriesMark 0x45c58c(u32[0x57f5e0])     # add the new colony's barred marks ; 0x45c8c3-0x45c8c9
LandingPickerAdvance 0x45c7b5(dialog)     # the turn passes to the next picker ; 0x45c8ce-0x45c8cf
TerritoryPickerMapDraw 0x45ed10()     # redraw the picker map ; 0x45c8d4
service: call through u32[0x574930] ComService()     # network service routine of the DLNET library, on every tick ; 0x45c8d9
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x45c8df-0x45c8e2
```
