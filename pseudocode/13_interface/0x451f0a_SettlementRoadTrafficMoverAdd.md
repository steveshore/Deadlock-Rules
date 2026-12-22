# 0x451f0a SettlementRoadTrafficMoverAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451f0a |
| Name | SettlementRoadTrafficMoverAdd |
| Range | 0x451f0a-0x451f44 58 sha256:38ff47661b2aa0a0d25ca26ae08783a590fddd770e4d68b96ef4fc0b000321b6 |
| System | 13 |
| File | 13_interface/0x451f0a_SettlementRoadTrafficMoverAdd.md |
| Status | written |
| Build order | 6 |
| Tracker | 1811 |
| Rules | W4 |
| Arguments | stdcall ret 4; square:i32@[ebp+8] (settlement square 0 to 35 the mover starts on: 0x480b54[place] at the caller) |
| Returns | none |
| Reads | 0x57e4b0:i32 road traffic mover count (0 to 32) |
| Writes | 0x57e4b0:i32 road traffic mover count (+1 when a mover is made); the mover record 0x57e4b4 + 0x1c x count and its sprite through 0x451eb0 |
| Random | none |
| Calls | 0x421790 SpriteCreateFromGroup; 0x451eb0 SettlementRoadTrafficMoverStart |
| Called by | 0x44ac60 SettlementViewSpritesCreate |
| Data | none |
| Tests |  |

## What it does

Adds one settlement road traffic mover (spec W4) on the given square when fewer than 32 are in use (signed test): makes a sprite of group 103 at (0, 0) with the group's own script (0x421790) and, when one was made, starts mover number count on the square with it (0x451eb0) and adds 1 to the count; when no sprite slot is free nothing is added.

## How it is used

Called only by the settlement view's sprite pass 0x44ac60 (0x44ae76), for each square in drawing order (table 0x480b54) that has road links (+0x10 not 0), while the local player sees the shown territory at level 4 and it has colonists (+0x30 not 0), after the square's colonist figures have been made; 0x44ac60 sets the count to 0 first (0x44ac95). Draw order: no draw of its own; when a mover is made, 0x451eb0 draws its speed (0x451ee5) and then its callee 0x451d7e draws the first way (0x451dea); 0x421790 draws none, and nothing is drawn when the count is full or no sprite is made.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x451f0a-0x451f0d
# argument 1 (square): the settlement square 0 to 35 the mover starts on, read at 0x451f2a
if i32[0x57e4b0] >= 32 (signed), return     # road traffic mover count: all 32 records in use; jumps to the frame exit ; 0x451f0e-0x451f15
ptr sprite = SpriteCreateFromGroup 0x421790(103, 0, 0, 0)     # group 103 road walker at (0, 0), the group's own script ; 0x451f17-0x451f24
if sprite == 0, return     # no free sprite slot: no mover, the count stays; jumps to the frame exit ; 0x451f26-0x451f28
SettlementRoadTrafficMoverStart 0x451eb0(i32[0x57e4b0], sprite, i32 argument 1)     # mover number = the count ; 0x451f2a-0x451f34
i32[0x57e4b0] = i32[0x57e4b0] + 1                            ; 0x451f39
frame pop ebx; pop ebp; ret 4                                ; 0x451f3f-0x451f41
```
