# 0x431159 WorldMapViewLandUnitIconsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x431159 |
| Name | WorldMapViewLandUnitIconsDraw |
| Range | 0x431159-0x43122f 214 sha256:7a3226a60bac08892774982ab4f9c5a2b1897ee13175ef645be9d2eb6831c03b |
| System | 13 |
| File | 13_interface/0x431159_WorldMapViewLandUnitIconsDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1056 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 0x14; territory:ptr@[ebp+8] (territory record); label_column:i32@[ebp+0xc] (column of the territory's label cell); label_row:i32@[ebp+0x10] (row of the label cell); invaders:ptr@[ebp+0x14] (i32 counts by stack category 0 to 4 of the units of other colonies, from 0x430f04); defenders:ptr@[ebp+0x18] (i32 counts by stack category 0 to 4 of the owner's units) |
| Returns | none |
| Reads | invaders[0..4], defenders[0..4] (i32) |
| Writes | none |
| Random | none |
| Calls | 0x45f34c; 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition; 0x430cff WorldMapViewUnitIconAtStackPlaceDraw; 0x430287 DebugLogMessageWrite |
| Called by | 0x43122f WorldMapViewTerritoryUnitIconsDraw |
| Data | none |
| Tests |  |

## What it does

Draws the unit icons of a land territory: for each stack category 0 to 4 it draws first the invaders (other colonies' units, at the label cell row) and then the defenders (the owner's units, one row lower), each side in unit-record order through 0x430e4c and 0x430cff, the n-th drawn of a category getting place from the front k = count - 1 - n; a unit not found logs 'Wrong count of invaders (or defenders) in DrawWorldLandUnits' (0x430287) and is not counted as drawn.

## How it is used

Called by 0x43122f for a territory whose terrain (+0x21) is not 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x431159-0x431161
i32 category = 0                                             ; 0x431162
while category < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43121d-0x431220
    call 0x45f34c(address of drawn, 0, 0x14)     # C runtime memset (cdecl): i32 drawn[5] at [ebp - 0x14] = 0 ; 0x431164-0x431171
    i32 position = 0                                         ; 0x431174
    while position < i32[argument 4 + category * 4] (signed)     # invaders[category]; tested first: 0x431176 jumps to the test ; 0x431176, 0x4311b7-0x4311bd
        ptr unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(argument 1, category, position, 1)     # 1: units of colonies other than the owner (invaders) ; 0x431178-0x43117f
        if unit != 0                                         ; 0x431184-0x431188
            WorldMapViewUnitIconAtStackPlaceDraw 0x430cff(unit, argument 2, argument 3, category, i32[argument 4 + category * 4] - drawn[category] - 1, argument 4)     # label cell row; place from the front k = n - 1 - drawn ; 0x43118a-0x4311a1
            drawn[category] = drawn[category] + 1            ; 0x4311a6-0x4311aa
        else
            DebugLogMessageWrite 0x430287(0x47a646)     # "Wrong count of invaders in DrawWorldLandUnits" ; 0x4311ac-0x4311b1
        end
        position = position + 1                              ; 0x4311b6
    end
    call 0x45f34c(address of drawn, 0, 0x14)     # C runtime memset (cdecl): drawn[0..4] = 0 ; 0x4311bf-0x4311cc
    position = 0                                             ; 0x4311cf
    while position < i32[argument 5 + category * 4] (signed)     # defenders[category]; tested first: 0x4311d1 jumps to the test ; 0x4311d1, 0x431214-0x43121a
        unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(argument 1, category, position, 0)     # 0: the territory owner's units (defenders) ; 0x4311d3-0x4311da
        if unit != 0                                         ; 0x4311df-0x4311e3
            WorldMapViewUnitIconAtStackPlaceDraw 0x430cff(unit, argument 2, argument 3 + 1, category, i32[argument 5 + category * 4] - drawn[category] - 1, argument 5)     # one row below the label cell ; 0x4311e5-0x4311fe
            drawn[category] = drawn[category] + 1            ; 0x431203-0x431207
        else
            DebugLogMessageWrite 0x430287(0x47a674)     # "Wrong count of defenders in DrawWorldLandUnits" ; 0x431209-0x43120e
        end
        position = position + 1                              ; 0x431213
    end
    category = category + 1                                  ; 0x43121c
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x431226-0x43122c
```
