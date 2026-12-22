# 0x43ff3c AllBuildingsBarKindsRebuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ff3c |
| Name | AllBuildingsBarKindsRebuild |
| Range | 0x43ff3c-0x43ff99 93 sha256:39e478c6a24e4530f43e1309e136b647c3d2896d8a660c7391b382491292df74 |
| System | 2 |
| File | 02_turn_flow/0x43ff3c_AllBuildingsBarKindsRebuild.md |
| Status | written |
| Build order | 2 |
| Tracker | 1363 |
| Rules | F23.1 |
| Arguments | none |
| Returns | none |
| Reads | 0x4f241e+0x20:i8 territory owner (-1 none), territory records of 0x6ce bytes; 0x4f241e+0x154:ptr building record of each of the 36 slots, 32 bytes each; 0x4ed50c:player records of 0x25e bytes; 0x47fb68:i16 territory count |
| Writes | none |
| Random | none |
| Calls | 0x429ad6 BuildingBarKindsSet |
| Called by | 0x440456 AllTerritoriesBarsRefresh |
| Data | none |
| Tests |  |

## What it does

Rebuilds the bar kinds of every building (spec F23.1 .185889, F28.4 .189130). For every territory from 0 to the territory count (u16 0x47fb68) whose owner (signed byte territory + 0x20) is not -1, it goes through the 36 building slots (32 bytes each, from territory + 0x154; the slot's first 32-bit number is the building record, 0 when the slot is empty) and calls BuildingBarKindsSet 0x429ad6 with the owner's player record and the building.

Unlike the bar refresh, this loop starts at territory 0.

## How it is used

Its only caller is the end of the bar refresh (AllTerritoriesBarsRefresh 0x440456).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                ; 0x43ff3c-0x43ff41
i32 territory_number = 0                                        ; 0x43ff42
go to loop_test                                                 ; 0x43ff44
loop: ptr territory = 0x4f241e + territory_number * 0x6ce       ; 0x43ff46-0x43ff4c
if sx8(i8[territory + 0x20]) owner + 1 != 0     # owner is not -1 (no owner) ; 0x43ff52-0x43ff57
    i32 slot = 0                                                ; 0x43ff59
    slot_loop: ptr building = u32[territory + 0x154 + slot * 32] ; 0x43ff5b-0x43ff60
    if building != 0                                            ; 0x43ff67-0x43ff69
        call 0x429ad6(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, building)   # BuildingBarKindsSet(owner's player record, building) ; 0x43ff6b-0x43ff7d
    end
    slot = slot + 1                                             ; 0x43ff82
    if slot < 36 (signed), go to slot_loop                      ; 0x43ff83-0x43ff86
end
territory_number = territory_number + 1                         ; 0x43ff88
loop_test: if territory_number <= sx16(i16[0x47fb68]) territory_count (signed), go to loop ; 0x43ff89-0x43ff92
frame pop edi, esi, ebx; pop ebp; ret                           ; 0x43ff94-0x43ff98
```
