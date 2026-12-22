# 0x430b7a SeaStackCategoryOfUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430b7a |
| Name | SeaStackCategoryOfUnit |
| Range | 0x430b7a-0x430bd4 90 sha256:58fa9169a1e8b8329a5d457245de5cb35913d9056e14e32a68da9a08269b086c |
| System | 8 |
| File | 08_units_movement/0x430b7a_SeaStackCategoryOfUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 1046 |
| Rules | F12.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record; only the class byte + 7 is read) |
| Returns | i32@eax the sea stack category 0 to 3: 0 ships (class 4, 5), 1 other units (class 0 to 2, 6 to 8, 10), 2 aircraft (class 3), 3 warheads (class 9); 0 for a class above 10 or below 0 |
| Reads | unit + 7 (i8 class); index table 0x430b96 (11 bytes) and jump table 0x430ba1 in the code section |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41c5b7 WarMinisterUnitsPerTerritoryAndStackCategoryCount; 0x41c894 WarMinisterStackLimitDestinationFind; 0x41c995 WarMinisterStackLimitEnforce; 0x422521 TerritoryHasRoomForUnitType; 0x42351d TerritoryUnitPlacementCheck; 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition; 0x430f04 UnitCountsByStackCategoryInTerritory; 0x430fb5 WorldMapViewSelectedUnitIconRedraw; 0x434387 UnitDropOnWorldMapTerritory; 0x434b45 SelectedUnitNextOfSameCategory; 0x4560ad MissionAllowedForUnitGroup; 0x456535 UnitOrdersDialogCommand |
| Data | formula_tables.json#tables.unit_limit_ocean |
| Tests |  |

## What it does

Gives the category a unit counts in against the sea stack limits 0x498530 (3 ships, 9 other units, 3 aircraft, 4 warheads; spec F12.2 .224424) from its class (+7): classes 4 and 5 give 0, 0 to 2, 6 to 8 and 10 give 1, 3 gives 2, 9 gives 3. A class outside 0 to 10 (unsigned test) gives 0.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x430b7a-0x430b7b
ptr unit = argument 1                                            ; 0x430b7d
i32 class = sx8(i8[unit + 7])     # unit class                   ; 0x430b80
if class > 10 (unsigned), return 0     # also a negative class   ; 0x430b84-0x430b87, 0x430bce
u8 case_index = u8[0x430b96 + class]     # index table in the code section, only al changes, the upper bits of eax are already 0 ; 0x430b89
switch on class through jump table 0x430ba1     # cases from d.sh func ; 0x430b8f
    case 4, 5: return 0     # Sea Transport, warship: ships      ; 0x430bb5-0x430bb7
    case 0, 1, 2, 6, 7, 8, 10: return 1     # ground units       ; 0x430bb9-0x430bbe
    case 3: return 2     # aircraft                              ; 0x430bc0-0x430bc5
    case 9: return 3     # warheads                              ; 0x430bc7-0x430bcc
end
# table 0x430b96, 11 bytes (index) and table 0x430ba1, 20 bytes (jump)
frame pop ebp; ret 4                                             ; 0x430bd0-0x430bd1
```
