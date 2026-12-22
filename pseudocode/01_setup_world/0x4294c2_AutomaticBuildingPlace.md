# 0x4294c2 AutomaticBuildingPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4294c2 |
| Name | AutomaticBuildingPlace |
| Range | 0x4294c2-0x429547 133 sha256:7babbe378feb909e989d2261393f33ded174fc90604f59072ae90c8f8f459be3 |
| System | 1 |
| File | 01_setup_world/0x4294c2_AutomaticBuildingPlace.md |
| Status | written |
| Build order | 3 |
| Tracker | 930 |
| Rules | Formulas 35; F23.5 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); building_type:i32@[ebp+0xc] (building type 1 to 34) |
| Returns | ptr@eax the new building record, or 0 when no square was found or no building record was free |
| Reads | 0x4979ad:i8 building table byte 9 size, 1 or 2 (40-byte records from 0x4979a4); 0x571da6:u16 building and unit number counters, 16-bit value per player 0 to 6 (index -1, 0x571da4, for an unowned territory); territory+0x20:i8 owner (-1 none); building+0x2:u16 state bits |
| Writes | 0x571da6:u16 building and unit number counter of the territory's owner (plus 1; 0x571da4 for owner -1); building+0x0:u16 building number; building+0x2:u16 state bits (bit 0x2 materials in set) |
| Random | none |
| Calls | 0x428eba AutomaticBuildingSiteFind; 0x428ad8 BuildingRecordTake; 0x4290eb NewBuildingRecordFill; 0x429057 BuildingFootprintMark; 0x42879b IdleColonistsPutToWork; 0x448edc SettlementRoadsRebuild |
| Called by | 0x43c420 ArtifactsAndNativeShrinesPlacement; 0x4414c8 HomeSettlementSetup; 0x451365 MissionPassResultsApply |
| Data | buildings.csv |
| Tests |  |

## What it does

Places a building of the type in the territory already finished (Formulas 35): it takes the square from AutomaticBuildingSiteFind 0x428eba and a free building record (0x428ad8), and returns 0 when either fails. Otherwise it fills the record with labor 0 (0x4290eb), gives it the next number of the owner's counter (0x571da6 + 2 x owner, raised first; F23.5 .209066), marks its materials in, puts it on its squares (0x429057), puts all idle colonists to work (0x42879b with -1 and this building) and rebuilds the settlement roads (0x448edc).

## How it is used

Places the starting City Center and Housing (and the extra Housing or Laser Defense) of each colony at game start (0x4414c8), the Housing of a new settlement (0x451365, Build Settlement) and the Native Shrines of artifact territories (0x43c420, type 34, in an unowned territory, so the counter at 0x571da4 is raised).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x4294c2-0x4294c8
i32 building_type = argument 2                               ; 0x4294c9
ptr territory = argument 1                                   ; 0x4294cc
i32 square = AutomaticBuildingSiteFind 0x428eba(territory, building_type)     # local_0x4 ; 0x4294cf-0x4294d6
if square == -1     # no legal square                        ; 0x4294d9-0x4294da
    return 0     # jumps to 0x42953d                         ; 0x42953d
end
ptr building = BuildingRecordTake 0x428ad8()                 ; 0x4294dc-0x4294e1
if building == 0     # no free building record               ; 0x4294e3-0x4294e5
    return 0     # jumps to 0x42953d (the same line as above) ; 0x42953d
end
NewBuildingRecordFill 0x4290eb(territory, building, building_type, square, 0)     # labor 0: finished at once ; 0x4294e7-0x4294ef
i32 owner = sx8(i8[territory + 0x20])     # owner, -1 for none ; 0x4294f4
u16[0x571da6 + owner * 2] = trunc16(u16[0x571da6 + owner * 2] + 1)     # building and unit number counter of the owner (owner -1 reaches 0x571da4) ; 0x4294f8
u16[building + 0x0] = u16[0x571da6 + owner * 2]     # building number ; 0x429500-0x429508
u16[building + 0x2] = u16[building + 0x2] | 2     # materials in ; 0x42950b
i32 size = sx8(i8[0x4979ad + building_type * 40])     # building table byte 9 size, 1 or 2 ; 0x429510-0x429513
call 0x429057(territory, building, square, size)     # puts the building on its squares ; 0x42951b-0x429521
IdleColonistsPutToWork 0x42879b(territory, -1, building, 0, 0)     # all idle colonists, to this building ; 0x429526-0x42952e
SettlementRoadsRebuild 0x448edc(territory)                   ; 0x429533-0x429534
return building                                              ; 0x429539-0x42953b
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     # returns the building record or 0 in eax ; 0x42953f-0x429544
```
