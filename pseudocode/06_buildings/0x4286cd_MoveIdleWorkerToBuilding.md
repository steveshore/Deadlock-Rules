# 0x4286cd MoveIdleWorkerToBuilding
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4286cd |
| Name | MoveIdleWorkerToBuilding |
| Range | 0x4286cd-0x428741 116 sha256:e46a244d1586732f43b8a5e581e3e1d26d0a90caedc3e087d03157851220d600 |
| System | 6 |
| File | 06_buildings/0x4286cd_MoveIdleWorkerToBuilding.md |
| Status | written |
| Build order | 1 |
| Tracker | 909 |
| Rules | B13 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); target:ptr@[ebp+0xc] (building record that takes the worker, may be 0) |
| Returns | i32@eax 1 when a worker moved, else 0 |
| Reads | territory + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 4 (i8 type), + 5 (i8 family), + 0x14 (u16 labor left), + 0x18 (i8 workers) |
| Writes | target + 0x18 (u8 workers, one more); the source housing + 0x18 (u8 workers, one less) |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding |
| Called by | 0x42879b IdleColonistsPutToWork |
| Data | none |
| Tests |  |

## What it does

Moves one colonist from the first housing in grid order that has workers (other than the target) to the target building, when the target is below its worker limit (0x4280c8) (spec B13). Nothing moves, and 0 is returned, when the target is 0, or is housing that is either type 1 (Housing) or has no labor left.

## How it is used

Called once per colonist by 0x42879b, which puts up to n idle colonists to work.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x4286cd-0x4286d1
ptr target = argument 2                                          ; 0x4286d2
ptr territory = argument 1                                       ; 0x4286d5
if target == 0, return 0     # jumps to 0x428739                 ; 0x4286d8-0x4286da
if sx8(i8[target + 5]) == 13     # the target is housing         ; 0x4286dc-0x4286e3
    if sx8(i8[target + 4]) == 1 or u16[target + 0x14] == 0, return 0     # type 1 Housing, or no labor left; jumps to 0x428739 ; 0x4286e5-0x4286f1
end
if WorkerLimitOfBuilding 0x4280c8(target) > sx8(i8[target + 0x18]) (signed)     # the target is below its limit ; 0x4286f3-0x4286ff
    i32 square = 0                                               ; 0x428701
    while square < 36 (signed)     # tested after each square; 0 passes it ; 0x428734-0x428737
        ptr source = u32[territory + 0x154 + square * 32]     # building of the square, 0 when empty ; 0x428703-0x428708
        if source != 0 and source != target and sx8(i8[source + 5]) == 13 and u8[source + 0x18] != 0     # another housing with workers ; 0x42870f-0x428724
            u8[target + 0x18] = trunc8(u8[target + 0x18] + 1)    ; 0x428726
            u8[source + 0x18] = trunc8(u8[source + 0x18] - 1)    ; 0x428729
            return 1                                             ; 0x42872c-0x428731
        end
        square = square + 1                                      ; 0x428733
    end
end
return 0                                                         ; 0x428739
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x42873b-0x42873e
```
