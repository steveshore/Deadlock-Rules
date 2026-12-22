# 0x4312cd SettlementViewOtherPlayersUnitIconsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4312cd |
| Name | SettlementViewOtherPlayersUnitIconsDraw |
| Range | 0x4312cd-0x43130d 64 sha256:2e4320d28cf065a98f0850b4dd6e0fbcd987d16138695f238d103d89b8d346e2 |
| System | 13 |
| File | 13_interface/0x4312cd_SettlementViewOtherPlayersUnitIconsDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1058 |
| Rules | UI U5.2 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); x:i32@[ebp+0xc] (point of the first icon; the routine moves this slot right); y:i32@[ebp+0x10] |
| Returns | none |
| Reads | none (the units are read by 0x430e4c and 0x430bd4) |
| Writes | none |
| Random | none |
| Calls | 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition; 0x430bd4 UnitIconWithRankBadgeDraw |
| Called by | 0x44a387 SettlementViewCaptionDraw |
| Data | none |
| Tests |  |

## What it does

Draws, left to right from (x, y), the icon of every unit of other colonies that the local player sees in the territory, category 0 to 4 in turn and each category in unit order, each icon's width + 4 pixels apart.

## How it is used

The third unit row of the settlement view's caption.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4312cd-0x4312d2
# argument 1 is the territory; x (argument 2) moves right with each icon, y (argument 3) is the same for all
i32 category = 0                                                 ; 0x4312d3
while category < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x431301-0x431304
    i32 position = 0                                             ; 0x4312d5
    while (ptr unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(argument 1, category, position, 1)) != 0     # tested before each pass; 1: only units of colonies other than the territory's owner, in unit order; 0 when there are no more ; 0x4312d7-0x4312d9, 0x4312dc-0x4312ea
        position = position + 1     # the code adds it just before the call, which gets the old value ; 0x4312db
        argument 2 = argument 2 + UnitIconWithRankBadgeDraw 0x430bd4(argument 2, argument 3, unit) + 4     # the returned icon width plus 4 pixels ; 0x4312ec-0x4312fe
    end
    category = category + 1                                      ; 0x431300
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x431306-0x43130a
```
