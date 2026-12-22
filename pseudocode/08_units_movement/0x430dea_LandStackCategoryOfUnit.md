# 0x430dea LandStackCategoryOfUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430dea |
| Name | LandStackCategoryOfUnit |
| Range | 0x430dea-0x430e4c 98 sha256:31e18f7e714ef9c994ffb3048a0188ac94ac349f7df13d416e7bdd1840c11edb |
| System | 8 |
| File | 08_units_movement/0x430dea_LandStackCategoryOfUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 1051 |
| Rules | F12.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record; only the class byte + 7 is read) |
| Returns | i32@eax the land stack category 0 to 3: 0 infantry, Command Corps, Scouts, fortifications and ships (class 0, 1, 4 to 7, 10), 1 artillery and Colonizers (class 2, 8), 2 aircraft (class 3), 3 warheads (class 9); 0 for a class above 10 or below 0 |
| Reads | unit + 7 (i8 class); index table 0x430e06 (11 bytes) and jump table 0x430e11 in the code section |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41c5b7 WarMinisterUnitsPerTerritoryAndStackCategoryCount; 0x41c6c3 WarMinisterStackLimitWeakerUnitDisband; 0x41c894 WarMinisterStackLimitDestinationFind; 0x41c995 WarMinisterStackLimitEnforce; 0x422521 TerritoryHasRoomForUnitType; 0x42351d TerritoryUnitPlacementCheck; 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition; 0x430f04 UnitCountsByStackCategoryInTerritory; 0x430fb5 WorldMapViewSelectedUnitIconRedraw; 0x434387 UnitDropOnWorldMapTerritory; 0x434b45 SelectedUnitNextOfSameCategory; 0x4560ad MissionAllowedForUnitGroup; 0x456535 UnitOrdersDialogCommand |
| Data | formula_tables.json#tables.unit_limit_land |
| Tests |  |

## What it does

Gives the category a unit counts in against the land stack limits 0x498520 (4, 2, 3, 4; spec F12.2 .224424) from its class (+7): classes 2 and 8 give 1, 3 gives 2, 9 gives 3, and 0, 1, 4 to 7 and 10 give 0 (through two separate cases that both return 0). A class outside 0 to 10 (unsigned test) gives 0.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x430dea-0x430deb
ptr unit = argument 1                                            ; 0x430ded
i32 class = sx8(i8[unit + 7])     # unit class                   ; 0x430df0
if class > 10 (unsigned), return 0     # also a negative class   ; 0x430df4-0x430df7, 0x430e46
u8 case_index = u8[0x430e06 + class]     # index table in the code section, only al changes, the upper bits of eax are already 0 ; 0x430df9
switch on class through jump table 0x430e11     # cases from d.sh func ; 0x430dff
    case 1, 6, 7: return 0     # infantry, Command Corps, Scout  ; 0x430e29-0x430e2b
    case 2, 8: return 1     # artillery, Colonizer               ; 0x430e2d-0x430e32
    case 3: return 2     # aircraft                              ; 0x430e34-0x430e39
    case 9: return 3     # warheads                              ; 0x430e3b-0x430e40
    case 0, 4, 5, 10: return 0     # no class, Sea Transport, warship, fortification ; 0x430e42-0x430e44
end
# table 0x430e06, 11 bytes (index) and table 0x430e11, 24 bytes (jump)
frame pop ebp; ret 4                                             ; 0x430e48-0x430e49
```
