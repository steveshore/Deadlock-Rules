# 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430e4c |
| Name | UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition |
| Range | 0x430e4c-0x430f04 184 sha256:a4b9ba6711bbf477d90c93d620e4dcb9b345d3c218027f430fa0d3f398daea53 |
| System | 2 |
| File | 02_turn_flow/0x430e4c_UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition.md |
| Status | written |
| Build order | 1 |
| Tracker | 1052 |
| Rules | F23.6 |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record); category:i32@[ebp+0xc] (stack category: sea categories of SeaStackCategoryOfUnit 0x430b7a on ocean, land categories of LandStackCategoryOfUnit 0x430dea on land); position:i32@[ebp+0x10] (0-based count of earlier matches to skip); others:i32@[ebp+0x14] (0 = only the territory owner's units, not 0 = only other colonies' units) |
| Returns | ptr@eax the unit record of the matching unit at that position, in unit-record order; 0 when there are not that many |
| Reads | 0x56545e:unit records, 560 of 0x5c bytes (the loop start); 0x571d9e:end of the unit records (the loop limit); 0x4dd920:u32 local player; 0x4d1d14:u32 developer see-all switch; unit + 0x2 (u8 bit 0 covert hit mark), + 0x6 (u8 unit type, 0 = empty record), + 0x8 (i8 owner), + 0x38 (ptr territory where the unit started the turn), + 0x3c (ptr current territory); territory + 0x20 (i8 owner), + 0x21 (u8 terrain, 0 = ocean), + 0x66 + local player (i8 seen level 0 to 4) |
| Writes | none |
| Random | none |
| Calls | 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit |
| Called by | 0x431074 WorldMapViewSeaUnitIconsDraw; 0x431159 WorldMapViewLandUnitIconsDraw; 0x4312cd SettlementViewOtherPlayersUnitIconsDraw; 0x43130d SettlementViewOwnerUnitIconsDraw; 0x43417e WorldMapViewTerritoryInformationBlockHitTest; 0x434b45 SelectedUnitNextOfSameCategory; 0x45803b StatisticsDialogListFill |
| Data | none |
| Tests |  |

## What it does

Walks the unit records in order and returns the unit at the given position among those in the territory that the local player can see, of the given stack category, owned by the territory's owner (others = 0) or by another colony (others not 0). The local player's own units count where they are now; another colony's unit counts at its start-of-turn territory, only when the local player sees that territory at level 2 or more and the unit's covert hit mark (+0x2 bit 0) is clear or the developer see-all switch is on (spec F23.6).

## How it is used

The world map and its unit stacks (0x431074, 0x431159, 0x4312cd, 0x43130d), the map click and cycle through a territory's units (0x43417e, 0x434b45; position from counter 0x47a720) and the Statistics report (0x45803b) call it with position 0, 1, 2 ... until it returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x430e4c-0x430e51
ptr territory = argument 1     # territory record               ; 0x430e52
i32 matches_passed = 0                                          ; 0x430e55
ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes       ; 0x430e57
go to loop_test                                                 ; 0x430e5c
next_unit: if u8[unit + 0x6] == 0, go to skip     # unit type 0: an empty record ; 0x430e61-0x430e65
if sx8(i8[unit + 0x8]) == u32[0x4dd920]     # local player owns the unit ; 0x430e6b-0x430e75
    ptr place = u32[unit + 0x3c]     # current territory        ; 0x430e77-0x430e7a
else
    place = u32[unit + 0x38]     # territory where the unit started the turn ; 0x430e7c
end
if territory != place, go to skip                               ; 0x430e7f-0x430e81
# others flag (argument 4): 0 = only the territory owner's units, not 0 = only other colonies' units
if argument 4 != 0 and u8[unit + 0x8] != u8[territory + 0x20], go to visible_check     # another colony's unit, wanted ; 0x430e83-0x430e8f
if argument 4 != 0, go to skip     # the owner's unit, not wanted ; 0x430e91-0x430e95
if u8[unit + 0x8] != u8[territory + 0x20], go to skip     # another colony's unit, not wanted ; 0x430e97-0x430e9d
visible_check: if sx8(i8[unit + 0x8]) != u32[0x4dd920]     # not the local player's unit ; 0x430e9f-0x430ea9
    if (u8[unit + 0x2] & 1) != 0 and u32[0x4d1d14] == 0, go to skip     # covert hit mark, and the developer see-all switch off ; 0x430eab-0x430eb8
    if sx8(i8[territory + 0x66 + u32[0x4dd920]]) < 2 (signed), go to skip     # local player's seen level ; 0x430eba-0x430ec7
end
if u8[territory + 0x21] == 0     # terrain 0: ocean            ; 0x430ec9-0x430ecd
    i32 category = SeaStackCategoryOfUnit 0x430b7a(unit)        ; 0x430ecf-0x430ed5
else
    category = LandStackCategoryOfUnit 0x430dea(unit)           ; 0x430ed7-0x430ed8
end
if category != argument 2, go to skip                           ; 0x430edd-0x430ee0
if matches_passed == argument 3                                 ; 0x430ee2-0x430ee5
    return unit     # jumps to the frame exit                   ; 0x430ee7-0x430ee9
end
matches_passed = matches_passed + 1                             ; 0x430eeb
skip: unit = unit + 0x5c                                        ; 0x430eec
loop_test: if unit < 0x571d9e (unsigned), go to next_unit     # end of the unit records ; 0x430eef-0x430ef5
return 0                                                        ; 0x430efb
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10              ; 0x430efd-0x430f01
```
