# 0x431074 WorldMapViewSeaUnitIconsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x431074 |
| Name | WorldMapViewSeaUnitIconsDraw |
| Range | 0x431074-0x431159 229 sha256:81e46a1a7b112f310790e99393347faa7f11892775a25374510500a80814903c |
| System | 13 |
| File | 13_interface/0x431074_WorldMapViewSeaUnitIconsDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1055 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 0x14; territory:ptr@[ebp+8] (territory record); label_column:i32@[ebp+0xc] (column of the territory's label cell); label_row:i32@[ebp+0x10] (row of the label cell); invaders:ptr@[ebp+0x14] (i32 counts by stack category 0 to 4 of the units of other colonies, from 0x430f04); defenders:ptr@[ebp+0x18] (i32 counts by stack category 0 to 4 of the owner's units) |
| Returns | none |
| Reads | 0x47a5ac:i32 five 32-bit zeros copied to the drawn counts at [ebp-0x14] (cleared again before each use); invaders[0..4], defenders[0..4] (i32) |
| Writes | none |
| Random | none |
| Calls | 0x45f34c; 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition; 0x430cff WorldMapViewUnitIconAtStackPlaceDraw; 0x430287 DebugLogMessageWrite |
| Called by | 0x43122f WorldMapViewTerritoryUnitIconsDraw |
| Data | none |
| Tests |  |

## What it does

Draws the unit icons of an ocean territory: for each stack category 0 to 4 it draws first the invaders (other colonies' units, at the label cell row) and then the defenders (the owner's units, one row lower), each side in unit-record order through 0x430e4c and 0x430cff, the n-th drawn of a category getting place from the front k = count - 1 - n; a unit not found logs 'Wrong count of invaders (or defenders) in DrawWorldSeaUnits' (0x430287) and is not counted as drawn.

## How it is used

Called by 0x43122f for a territory whose terrain (+0x21) is 0; it does exactly what the land routine 0x431159 does, apart from a copy of five zeros from 0x47a5ac that is cleared again at once and the two debug texts.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x431074-0x43107c
i32 drawn[5] at [ebp - 0x14] = the five 32-bit values at 0x47a5ac (all 0)     # rep movsd, 5 x 4 bytes; cleared again before each use, so this copy changes nothing ; 0x43107d-0x43108a
i32 category = 0                                             ; 0x43108c
while category < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x431147-0x43114a
    call 0x45f34c(address of drawn, 0, 0x14)     # C runtime memset (cdecl): drawn[0..4] = 0 ; 0x43108e-0x43109b
    i32 position = 0                                         ; 0x43109e
    while position < i32[argument 4 + category * 4] (signed)     # invaders[category]; tested first: 0x4310a0 jumps to the test ; 0x4310a0, 0x4310e1-0x4310e7
        ptr unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(argument 1, category, position, 1)     # 1: units of colonies other than the owner (invaders) ; 0x4310a2-0x4310a9
        if unit != 0                                         ; 0x4310ae-0x4310b2
            WorldMapViewUnitIconAtStackPlaceDraw 0x430cff(unit, argument 2, argument 3, category, i32[argument 4 + category * 4] - drawn[category] - 1, argument 4)     # label cell row; place from the front k = n - 1 - drawn ; 0x4310b4-0x4310cb
            drawn[category] = drawn[category] + 1            ; 0x4310d0-0x4310d4
        else
            DebugLogMessageWrite 0x430287(0x47a5eb)     # "Wrong count of invaders in DrawWorldSeaUnits" ; 0x4310d6-0x4310db
        end
        position = position + 1                              ; 0x4310e0
    end
    call 0x45f34c(address of drawn, 0, 0x14)     # C runtime memset (cdecl): drawn[0..4] = 0 ; 0x4310e9-0x4310f6
    position = 0                                             ; 0x4310f9
    while position < i32[argument 5 + category * 4] (signed)     # defenders[category]; tested first: 0x4310fb jumps to the test ; 0x4310fb, 0x43113e-0x431144
        unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(argument 1, category, position, 0)     # 0: the territory owner's units (defenders) ; 0x4310fd-0x431104
        if unit != 0                                         ; 0x431109-0x43110d
            WorldMapViewUnitIconAtStackPlaceDraw 0x430cff(unit, argument 2, argument 3 + 1, category, i32[argument 5 + category * 4] - drawn[category] - 1, argument 5)     # one row below the label cell ; 0x43110f-0x431128
            drawn[category] = drawn[category] + 1            ; 0x43112d-0x431131
        else
            DebugLogMessageWrite 0x430287(0x47a618)     # "Wrong count of defenders in DrawWorldSeaUnits" ; 0x431133-0x431138
        end
        position = position + 1                              ; 0x43113d
    end
    category = category + 1                                  ; 0x431146
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x431150-0x431156
```
