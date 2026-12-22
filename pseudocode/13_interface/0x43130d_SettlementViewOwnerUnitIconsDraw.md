# 0x43130d SettlementViewOwnerUnitIconsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43130d |
| Name | SettlementViewOwnerUnitIconsDraw |
| Range | 0x43130d-0x43134d 64 sha256:d4afa9ecd9ef89c80e427184924fe3a384ea2b49af5eef022e0128ea95138c30 |
| System | 13 |
| File | 13_interface/0x43130d_SettlementViewOwnerUnitIconsDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1059 |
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

Draws, left to right from (x, y), the icon of every unit of the territory's owner that the local player sees in the territory, category 0 to 4 in turn and each category in unit order, each icon's width + 4 pixels apart.

## How it is used

The first unit row of the settlement view's caption.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x43130d-0x431312
# argument 1 is the territory; x (argument 2) moves right with each icon, y (argument 3) is the same for all
i32 category = 0                                                 ; 0x431313
while category < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x431341-0x431344
    i32 position = 0                                             ; 0x431315
    while (ptr unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(argument 1, category, position, 0)) != 0     # tested before each pass; 0: only units of the territory's owner, in unit order; 0 when there are no more ; 0x431317-0x431319, 0x43131c-0x43132a
        position = position + 1     # the code adds it just before the call, which gets the old value ; 0x43131b
        argument 2 = argument 2 + UnitIconWithRankBadgeDraw 0x430bd4(argument 2, argument 3, unit) + 4     # the returned icon width plus 4 pixels ; 0x43132c-0x43133e
    end
    category = category + 1                                      ; 0x431340
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x431346-0x43134a
```
