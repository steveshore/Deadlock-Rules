# 0x45ccc4 LandingHomeTerritoryApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ccc4 |
| Name | LandingHomeTerritoryApply |
| Range | 0x45ccc4-0x45cd1c 88 sha256:d5e47be9df208bf4fb7e508e2ffbc85e126b605a6970a0807d42a88207c56eed |
| System | 1 |
| File | 01_setup_world/0x45ccc4_LandingHomeTerritoryApply.md |
| Status | written |
| Build order | 10 |
| Tracker | 2012 |
| Rules | T4; F29.1 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); territory:i32@[ebp+0xc] (territory number) |
| Returns | none |
| Reads | 0x57f5e0:u32 neighbor rule dropped for computer landing picks; 0x57f5ec:ptr landing dialog window (set by 0x45c91e) |
| Writes | 0x4ed50c+0x6:i16 home (landing) territory number, player records of 0x25e bytes (0x4ed512 + 0x25e x player); 0x4f241e+0x20:i8 territory owner, territory records of 0x6ce bytes (0x4f243e + 0x6ce x territory) |
| Random | none |
| Calls | 0x45c58c LandingBarredTerritoriesMark; 0x45c7b5 LandingPickerAdvance; 0x45ed10 TerritoryPickerMapDraw; 0x430287 DebugLogMessageWrite |
| Called by | 0x44681e SendLandingHomeTerritory; 0x446843 ReceiveLandingHomeTerritory |
| Data | none |
| Tests |  |

## What it does

Applies command 46 (spec T4, F29.1): makes the territory the player's home territory (player record + 6) and property (owner + 0x20), adds the barred marks (0x45c58c with the stored choice 0x57f5e0), then passes the landing turn on (0x45c7b5) and redraws the picker map. When no landing screen has been opened it only writes 'Synchronization Bad in Select Home Territory' to DEBUG.TXT.

## How it is used

The sender 0x44681e (a human's OK on the landing screen) sends command 46 with (player, territory) and then calls it on its own machine; the receiver 0x446843 calls it with the capsule's 16-bit values +0x10 (player) and +0x12 (territory).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45ccc4-0x45ccc5
i32 territory = argument 2                                       ; 0x45ccc7
i32 player = argument 1                                          ; 0x45ccca
u16[0x4ed512 + player * 0x25e] = trunc16(territory)     # player record + 6: home territory; 0x25e-byte records from 0x4ed50c; signed product, lower 32 bits kept ; 0x45cccd-0x45ccd3
u8[0x4f243e + territory * 0x6ce] = trunc8(player)     # territory record + 0x20: owner; 0x6ce-byte records from 0x4f241e; signed product, lower 32 bits kept ; 0x45ccdb-0x45cce1
LandingBarredTerritoriesMark 0x45c58c(u32[0x57f5e0] neighbor_rule_dropped)     # add the new colony's barred marks ; 0x45cce8-0x45ccee
if u32[0x57f5ec] landing_dialog != 0     # set by the landing initialization 0x45c91e and never cleared ; 0x45ccf3-0x45ccfa
{
    LandingPickerAdvance 0x45c7b5(u32[0x57f5ec])     # the turn passes to the next picker ; 0x45ccfc-0x45cd02
    TerritoryPickerMapDraw 0x45ed10()     # redraw the picker map; then jump past the else ; 0x45cd07-0x45cd0c
}
else
{
    DebugLogMessageWrite 0x430287(0x4af378)     # DEBUG.TXT line "Synchronization Bad in Select Home Territory" ; 0x45cd0e-0x45cd13
}
frame pop ebp; ret 8                                             ; 0x45cd18-0x45cd19
```
