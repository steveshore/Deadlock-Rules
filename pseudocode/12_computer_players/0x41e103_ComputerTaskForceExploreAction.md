# 0x41e103 ComputerTaskForceExploreAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e103 |
| Name | ComputerTaskForceExploreAction |
| Range | 0x41e103-0x41e13a 55 sha256:202b8af9a5c9a72f7f1089a4beb1751ad64d8f174b8c91765f7f938e3da0797b |
| System | 12 |
| File | 12_computer_players/0x41e103_ComputerTaskForceExploreAction.md |
| Status | written |
| Build order | 26 |
| Tracker | 680 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (an Explore task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | none (eax keeps what the last call left) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number) |
| Writes | task_force + 0x10 (ptr destination territory record) |
| Random | first generator x1 @0x41e10a |
| Calls | 0x440696 FirstGeneratorNext; 0x41c4b0 ComputerTaskForceMembersMove |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | none |
| Tests | T3-0x41e103-01 |

## What it does

The phase 1 action of an Explore task force (kind 2): each time it acts it sets its destination to territory record (FirstGeneratorNext 0x440696 mod the territory count), 0 to territory count - 1, the division unsigned, and moves its members there (0x41c4b0, route flag 0).

## How it is used

Called by the task-force action step 0x41ef29 (jump table 0x41ef4c) for kind 2 in phase 1. Draw order: one first-generator draw at 0x41e10a; its callee ComputerTaskForceMembersMove 0x41c4b0 draws none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                                ; 0x41e103-0x41e106
ptr task_force = argument 1     # an Explore task-force record, 0x84 bytes ; 0x41e107
u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767             ; 0x41e10a
u32 territory_count = sx16(i16[0x47fb68])     # territory count        ; 0x41e10f-0x41e116
u32 index = draw mod territory_count     # unsigned division of the 64-bit number 0:draw, remainder kept: 0 to territory count - 1 ; 0x41e118-0x41e11a
u32[task_force + 0x10] = 0x4f241e + index * 0x6ce     # destination: territory record index; the product keeps its lower 32 bits ; 0x41e11c-0x41e128
ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # route flag 0, every member ; 0x41e12b-0x41e130
frame pop ebx; pop ebp; ret 4                                         ; 0x41e135-0x41e137
```
