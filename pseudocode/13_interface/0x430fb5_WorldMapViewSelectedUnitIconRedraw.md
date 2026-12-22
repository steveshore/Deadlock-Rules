# 0x430fb5 WorldMapViewSelectedUnitIconRedraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430fb5 |
| Name | WorldMapViewSelectedUnitIconRedraw |
| Range | 0x430fb5-0x431074 191 sha256:1d3e19330bb9acb6b5c4e236e729aa6f3ba2df13183ef8cb0f7f5dfc0f93a988 |
| System | 13 |
| File | 13_interface/0x430fb5_WorldMapViewSelectedUnitIconRedraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1054 |
| Rules | UI U4.4 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x47a584:i32 five 32-bit zeros, the start values of the invader counts (copied to [ebp-0x18]); 0x47a598:i32 five 32-bit zeros, the start values of the defender counts (copied to [ebp-0x2c]); 0x4d1e70:ptr selected unit (0 none); unit + 8 (u8 owner), + 0x3c (ptr current territory); territory + 0x20 (u8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x75 (i8 index of the name cell in the cell list); territory + 0x80 (ptr cell list, 4 bytes per entry); cell + 0 (i8 column), + 1 (i8 row) |
| Writes | [ebp-0x18] invader counts; [ebp-0x2c] defender counts (both through 0x430f04) |
| Random | none |
| Calls | 0x430f04 UnitCountsByStackCategoryInTerritory; 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit; 0x430cff WorldMapViewUnitIconAtStackPlaceDraw |
| Called by | 0x43122f WorldMapViewTerritoryUnitIconsDraw |
| Data | none |
| Tests |  |

## What it does

Draws the selected unit (0x4d1e70) once more over the units of its territory on the world map: counts the territory's units again, takes the unit's stack category and draws it through 0x430cff at the territory's name cell, one row lower for a unit of the territory's owner. It passes the unit's place in unit order.

## How it is used

Called after the ocean or land pass over all units, only when the selected unit's current territory is the one being drawn.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2c; push ebx; push esi; push edi     # 0x2c bytes of locals ; 0x430fb5-0x430fbd
i32 invaders[5] at [ebp - 0x18] = the five 32-bit values at 0x47a584 (all 0)     # rep movsd, 5 x 4 bytes ; 0x430fbe-0x430fcb
i32 defenders[5] at [ebp - 0x2c] = the five 32-bit values at 0x47a598 (all 0)     # rep movsd, 5 x 4 bytes ; 0x430fcd-0x430fda
if ptr[0x4d1e70] selected_unit == 0, return                      ; 0x430fdc-0x430fe3
ptr unit = ptr[0x4d1e70]                                         ; 0x430fe9
ptr territory = ptr[unit + 0x3c]     # the unit's current territory ; 0x430fef
i32 place = UnitCountsByStackCategoryInTerritory 0x430f04(territory, address of invaders, address of defenders)     # adds one per unit shown; returns the selected unit's place in its stack in unit order (0 = first) ; 0x430ff2-0x431000
if u8[ptr[unit + 0x3c] + 0x21] == 0     # terrain 0: an ocean territory ; 0x431002-0x431009
    i32 category = SeaStackCategoryOfUnit 0x430b7a(unit)         ; 0x43100b-0x431011
else
    category = LandStackCategoryOfUnit 0x430dea(unit)            ; 0x431013-0x431014
end
i32 label_column = sx8(i8[ptr[territory + sx8(i8[territory + 0x75]) * 4 + 0x80]])     # cell list entry + 0x75 (the name cell); cell + 0 column ; 0x431019-0x431024
i32 label_row = sx8(i8[ptr[territory + sx8(i8[territory + 0x75]) * 4 + 0x80] + 1])     # the entry read again; cell + 1 row; local [ebp-4] ; 0x431027-0x431036
if u8[territory + 0x20] != u8[unit + 8]     # the owners differ: the unit is an invader (also in a territory nobody owns) ; 0x431039-0x431047
    WorldMapViewUnitIconAtStackPlaceDraw 0x430cff(unit, label_column, label_row, category, place, address of invaders)     # place counts from the first unit here; the passes over all units (0x431074, 0x431159) give the count of units still to draw instead ; 0x431049-0x431059
else
    WorldMapViewUnitIconAtStackPlaceDraw 0x430cff(unit, label_column, label_row + 1, category, place, address of defenders)     # defenders stand one row lower ; 0x43105b-0x431068
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x43106d-0x431073
```
