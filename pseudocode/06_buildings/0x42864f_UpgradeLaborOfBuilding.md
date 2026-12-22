# 0x42864f UpgradeLaborOfBuilding
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42864f |
| Name | UpgradeLaborOfBuilding |
| Range | 0x42864f-0x42868d 62 sha256:a5d7c4091ad21b908e9b5bb3c89abb9d41321fd2defd2299ce756e4c88e3c34a |
| System | 6 |
| File | 06_buildings/0x42864f_UpgradeLaborOfBuilding.md |
| Status | written |
| Build order | 1 |
| Tracker | 907 |
| Rules | Formulas 31 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record) |
| Returns | i32@eax the labor the upgrade needs, 3 x (next type's labor - this type's labor), or -1 when the building cannot upgrade |
| Reads | building+0x4:i8 type; 0x4979ae:i16 building table bytes 10-11 labor (0x4979a4 + 40 x type); 0x4979d6:i16 the same labor of the next type (0x4979ae + 40, indexed by this type) |
| Writes | none |
| Random | none |
| Calls | 0x4285cf BuildingCanUpgrade |
| Called by | 0x42a312 TerritoryProductionBarsApply; 0x456810 BuildingProductionDialogBarReadoutSet |
| Data | buildings.csv |
| Tests | T3-0x42864f-01 |

## What it does

Gives the labor a building's upgrade needs (Formulas 31): when BuildingCanUpgrade 0x4285cf allows it, 3 x (the next type's labor - this type's labor) from the building table bytes 10-11; otherwise -1.

## How it is used

Compared with the building's upgrade progress (+ 0x16) by the production step 0x42a312, and shown as turns to finish by 0x456810.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x42864f-0x428652
ptr building = argument 1                                        ; 0x428653
if BuildingCanUpgrade 0x4285cf(building) != 0                    ; 0x428656-0x42865e
    i32 next_labor = sx16(i16[0x4979d6 + sx8(i8[building + 0x4]) * 40])     # building table bytes 10-11 (labor) of the next type: 0x4979ae + 40 ; 0x428660-0x428667
    i32 this_labor = sx16(i16[0x4979ae + sx8(i8[building + 0x4]) * 40])     # building table bytes 10-11 (labor) of this type ; 0x42866f-0x428676
    i32 labor = (next_labor - this_labor) * 3     # then jumps to the frame exit ; 0x42867e-0x428683
else
    labor = -1     # cannot upgrade                              ; 0x428685
end
return labor                                                     ; 0x42868a
frame pop ebx; pop ebp; ret 4     # returns labor in eax         ; 0x428688-0x42868a
```
