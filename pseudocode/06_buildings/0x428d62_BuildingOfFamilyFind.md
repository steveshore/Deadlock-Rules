# 0x428d62 BuildingOfFamilyFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428d62 |
| Name | BuildingOfFamilyFind |
| Range | 0x428d62-0x428d9a 56 sha256:1b37e96028d4b0c5f9f1b6022ea114e7bf40ef915d75e53a00fe709d36d891e7 |
| System | 6 |
| File | 06_buildings/0x428d62_BuildingOfFamilyFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 919 |
| Rules | F10.1 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); family:i32@[ebp+0xc] (building family, building record + 5); first_square:i32@[ebp+0x10] (0 to 35) |
| Returns | i32@eax the first square from first_square to 35 whose building, finished or not, is of the family, else -1 |
| Reads | territory+0x154:ptr building anchored on the square (square records territory + 0x140 + 32 x square, + 0x14); building+0x5:i8 family |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x413583 ComputerPlayerMinisterBuildingSiteFind; 0x414a20 ComputerPlayerEmptyTerritoriesRaze; 0x4176bd ComputerPlayerBuildingSiteChoose; 0x41b376 WarMinisterWantedBuildingChoose; 0x41bccf ComputerPlayerAircraftRefuelSiteRequest; 0x41e69e ComputerPlayerMissileBaseTerritoriesCount; 0x42306f TerritoryShrineAndArtifactCheck; 0x428eba AutomaticBuildingSiteFind; 0x428f5b BuildingPlacementCheck; 0x434649 ColonistsDropOnWorldMapTerritory; 0x435e0a BuildingSetDownClickOnSettlementSquare; 0x43f65c ColonistMoveCheckAndApply; 0x448edc SettlementRoadsRebuild; 0x451365 MissionPassResultsApply |
| Data | none |
| Tests | T3-0x428d62-01 |

## What it does

Finds the first square, from first_square up to 35, whose anchored building (finished or a construction site) has the given family, and returns it, else -1. Only anchor squares hold a building pointer, so each building is met once.

## Pseudocode

```
frame push ebp; mov ebp, esp; push esi                           ; 0x428d62-0x428d65
i32 family = argument 2                                          ; 0x428d66
ptr territory = argument 1                                       ; 0x428d69
i32 square = argument 3                                          ; 0x428d6c
while square < 36 (signed)     # tested before the first pass and at the loop end ; 0x428d6f-0x428d72, 0x428d8d-0x428d90
    ptr building = u32[territory + 0x154 + square * 32]     # square record (territory + 0x140 + 32 x square) + 0x14: building anchored there, or 0 ; 0x428d74-0x428d79
    if building != 0 and sx8(i8[building + 0x5]) == family, return square     # finished or not; jumps to the frame exit with square in eax ; 0x428d80-0x428d8a
    square = square + 1                                          ; 0x428d8c
end
return -1                                                        ; 0x428d92
frame pop esi; pop ebp; ret 0xc                                  ; 0x428d95-0x428d97
```
