# 0x428525 BuildingSettingsApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428525 |
| Name | BuildingSettingsApply |
| Range | 0x428525-0x428559 52 sha256:8674e865bc0a0e9fbae25b1213ea16b12d4492161f1f4f171f37d6c8eab236f1 |
| System | 6 |
| File | 06_buildings/0x428525_BuildingSettingsApply.md |
| Status | written |
| Build order | 2 |
| Tracker | 904 |
| Rules | B5; B15 + B8 |
| Arguments | stdcall ret 0xc; building:ptr@[ebp+8] (building record; 0 skips the two writes but then reads address 0x8); flags:u16@[ebp+0xc] (the new flags value, low 16 bits of the pushed number); launch_ocean:u16@[ebp+0x10] (the new launch ocean territory number, low 16 bits of the pushed number) |
| Returns | none |
| Reads | building+0x8:i16 territory number; 0x4f241e:territory records (0x6ce bytes each; the address of the building's record is passed on, nothing is read there) |
| Writes | building+0x2:u16 flags value (switched on, circular queue and the other flag bits); building+0x10:u16 launch ocean territory |
| Random | none |
| Calls | 0x4281d3 TerritoryWorkersAssignAutomatically |
| Called by | 0x445cf5 ReceiveBuildingSettings; 0x445d30 SendBuildingSettings |
| Data | none |
| Tests |  |

## What it does

Applies command 26, Building settings (B5, B15): writes the building's whole flags 16-bit value (+0x2) and its launch ocean (+0x10), then re-runs the automatic assignment (0x4281d3) of the building's territory, so a building shut down loses its workers and one turned on can take them back.

## How it is used

The command 26 receiver 0x445cf5 calls it with the building the message names (0x445487 of message +0x12) and the message's +0x14 and +0x16; 0x445d30 sends command 26 (0x446945) and then applies it at once with the building's own +0x2 and +0x10.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x428525-0x428526
ptr building = argument 1                                        ; 0x428528
if building != 0                                                 ; 0x42852b-0x42852d
    u16[building + 0x2] = trunc16(argument 2)     # flags 16-bit value: switched on, circular queue (B5, B8) ; 0x42852f-0x428533
    u16[building + 0x10] = trunc16(argument 3)     # launch ocean territory (B15) ; 0x428537-0x42853b
end
# a building of 0 is not caught here: the next line then reads address 0x8
ptr territory = 0x4f241e + sx16(i16[building + 0x8]) * 0x6ce     # territory records; signed, lower 32 bits kept ; 0x42853f-0x428549
call 0x4281d3(territory)     # automatic assignment of the building's territory ; 0x42854f-0x428550
frame pop ebp; ret 0xc                                           ; 0x428555-0x428556
```
