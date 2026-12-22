# 0x445dd5 SendMoveColonistsBetweenTerritories
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445dd5 |
| Name | SendMoveColonistsBetweenTerritories |
| Range | 0x445dd5-0x445e2f 90 sha256:101d4af9393d4326fb2f606e36cce910cc6f8e29bde80133a760d5851ababe8e |
| System | 3 |
| File | 03_territories/0x445dd5_SendMoveColonistsBetweenTerritories.md |
| Status | written |
| Build order | 23 |
| Tracker | 1522 |
| Rules | W5; F33.7; F33.16 |
| Arguments | stdcall ret 0x10; source:ptr@[ebp+8] (territory record the colonists leave); destination:ptr@[ebp+0xc] (territory record they go to); count:i32@[ebp+0x10] (number of colonists, 0 to 0x3fff fits the command); full_reassignment:i32@[ebp+0x14] (not 0: both territories re-staffed by the automatic assignment 0x4281d3; 0: by 0x42836a) |
| Returns | i32@eax what 0x43f65c returned: 1 when the colonists moved (and command 30 was sent), 0 when refused |
| Reads | source + 0x1a (i16 territory number), + 0x20 (i8 owner); destination + 0x1a (i16 territory number) |
| Writes | none (0x43f65c writes) |
| Random | none |
| Calls | 0x43f65c ColonistMoveCheckAndApply; 0x446945 SendCommand |
| Called by | 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered; 0x414949 ComputerPlayerColonistsToSmallTerritoriesMove; 0x416c7c ComputerPlayerPowerPlantsStaff; 0x4170ea ComputerPlayerMinisterWorkersPlace; 0x417361; 0x417800 ComputerPlayerOpeningScriptRun; 0x418f43 LaborMinisterBuildingsStaff; 0x434649 ColonistsDropOnWorldMapTerritory |
| Data | none |
| Tests |  |

## What it does

Moves colonists between two territories of one owner (spec W5, command 30): it makes the move on this machine first (0x43f65c) and, only when that succeeded, sends command 30 from the source's owner with the count (bit 0x4000 set when full_reassignment is not 0), the source and the destination territory numbers (0x446945, which sends only in a network game). It returns what 0x43f65c returned.

## How it is used

The player's drop of colonists on the world map 0x434649 passes full_reassignment 1; the computer players' callers (F33.7, F33.16, the opening script's 100-colonist move) pass 0. The count is not masked: a count of 0x4000 or more would spill into the switch bit. The receiver is 0x445d69.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x445dd5-0x445ddb
i32 count = argument 3     # number of colonists                ; 0x445ddc
ptr source = argument 1     # territory record the colonists leave ; 0x445ddf
i32 packed = count     # count with the re-staffing switch in bit 0x4000 ; 0x445de2
i32 switch_bit = 0x4000                                          ; 0x445de4
if argument 4 == 0, switch_bit = 0     # 0x4000 + 0xffffc000 wraps to 0 ; 0x445de9-0x445def
packed = packed | switch_bit                                     ; 0x445df4
i32 moved = call 0x43f65c(source, argument 2, count, argument 4)     # local_0x4: the move on this machine first; 0 when refused ; 0x445df6-0x445e03
if moved != 0                                                    ; 0x445e06-0x445e08
    SendCommand 0x446945(sx8(i8[source + 0x20]), 0x1e, packed, sx16(i16[source + 0x1a]), sx16(i16[argument 2 + 0x1a]))     # sends command 30 from the source's owner: packed count, source territory number, destination territory number ; 0x445e0a-0x445e1f
end
return moved                                                     ; 0x445e24
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x10      ; 0x445e27-0x445e2c
```
