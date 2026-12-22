# 0x428eba AutomaticBuildingSiteFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428eba |
| Name | AutomaticBuildingSiteFind |
| Range | 0x428eba-0x428f5b 161 sha256:c931b7c3d18b5fe65367c4e317241517bdd4e51652ea758baf1bde6ad5d88a33 |
| System | 1 |
| File | 01_setup_world/0x428eba_AutomaticBuildingSiteFind.md |
| Status | written |
| Build order | 2 |
| Tracker | 923 |
| Rules | Formulas 35 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); building_type:i32@[ebp+0xc] (building type 1 to 34) |
| Returns | i32@eax the anchor square 0 to 35 where the building would be placed automatically, or -1 when there is none |
| Reads | 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4); 0x478418:i32 placement order (36 entries, rank 0 to 35 -> square 6 x row + column); territory+0x21:u8 terrain (0 ocean) |
| Writes | none |
| Random | none |
| Calls | 0x428ddf TerritoryBordersTerritoryOfTerrain; 0x428d62 BuildingOfFamilyFind; 0x428f5b BuildingPlacementCheck; 0x428e44 BuildingFootprintCoversBonusSquare |
| Called by | 0x411544 SenatorBobCityCenterUnaffordableOrRoomFoundCheck; 0x413583 ComputerPlayerMinisterBuildingSiteFind; 0x41a076 WarMinisterWarheadLaunchSiteFind; 0x429495; 0x4294c2 AutomaticBuildingPlace |
| Data | buildings.csv; formula_tables.json#tables.placement_order |
| Tests |  |

## What it does

Finds where a building of the type would be placed automatically in a territory (Formulas 35): -1 for an ocean territory, for a Shipyard or Hydroport (family 7) with no ocean neighbor (0x428ddf), or for a City Center (family 9) where one already stands, finished or not (0x428d62). Otherwise it tries the 36 squares in the placement order 0x478418 and returns the first one the placement check 0x428f5b passes whose footprint covers no bonus square (0x428e44); failing that, the last one that passed, or -1 when none passed.

## How it is used

0x4294c2 AutomaticBuildingPlace places the building on the square it gives; the computer players' build checks 0x411544, 0x41a076 and the dead 0x429495 test it for -1, while the site finder 0x413583 tests it for 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x428eba-0x428ec0
i32 building_type = argument 2                               ; 0x428ec1
ptr territory = argument 1                                   ; 0x428ec4
i32 family = sx8(i8[0x4979ab + building_type * 40])     # building table byte 7 family ; 0x428ec7-0x428eca
if u8[territory + 0x21] == 0     # terrain 0: ocean territory ; 0x428ed2-0x428ed6
    return -1                                                ; 0x428ed8-0x428edb
end
if family == 7     # Shipyard, Hydroport                     ; 0x428edd-0x428ee0
    if TerritoryBordersTerritoryOfTerrain 0x428ddf(territory, 0) == 0     # no ocean neighbor ; 0x428ee2-0x428eec
        return -1                                            ; 0x428eee-0x428ef1
    end
end
if family == 9     # City Center                             ; 0x428ef3-0x428ef6
    if BuildingOfFamilyFind 0x428d62(territory, 9, 0) != -1     # one already there, finished or not ; 0x428ef8-0x428f03
        return -1                                            ; 0x428f05-0x428f08
    end
end
i32 last_legal_square = -1     # local_0x4                   ; 0x428f0a
i32 rank = 0                                                 ; 0x428f11
while rank < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x428f4b-0x428f4e
{
    if BuildingPlacementCheck 0x428f5b(territory, building_type, i32[0x478418 + rank * 4]) == 0     # placement order: square of this rank; 0 = may be placed ; 0x428f13-0x428f23
        if BuildingFootprintCoversBonusSquare 0x428e44(territory, building_type, i32[0x478418 + rank * 4]) == 0 ; 0x428f25-0x428f35
            return i32[0x478418 + rank * 4]     # first legal square that covers no bonus square ; 0x428f37-0x428f3e
        end
        last_legal_square = i32[0x478418 + rank * 4]     # legal but covers a bonus square: keep the latest ; 0x428f40-0x428f47
    end
    rank = rank + 1                                          ; 0x428f4a
}
return last_legal_square                                     ; 0x428f50
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     # every return comes here with eax ; 0x428f53-0x428f58
```
