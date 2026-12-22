# 0x451e85 SettlementRoadTrafficDepthSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451e85 |
| Name | SettlementRoadTrafficDepthSet |
| Range | 0x451e85-0x451eb0 43 sha256:35de007bcfab264f8bfd963dd2237544e521ba8307926680f331ca7b85ea1e2d |
| System | 13 |
| File | 13_interface/0x451e85_SettlementRoadTrafficDepthSet.md |
| Status | written |
| Build order | 2 |
| Tracker | 1809 |
| Rules | W4 |
| Arguments | stdcall ret 4; mover:ptr@[ebp+8] (road traffic record, 0x1c bytes, from 0x57e4b4) |
| Returns | none |
| Reads | 0x480a80:i32 place of each square in the settlement view's drawing order (36 entries, the inverse of the order 0x480b54); mover+0x0:i32 square 0 to 35; mover+0x4:i32 direction bit (1 up, 2 right, 4 down, 8 left); mover+0x18:ptr sprite |
| Writes | none (the sprite's depth, through 0x4213ef) |
| Random | none |
| Calls | 0x4213ef SpriteDepthSetAndMoveInList |
| Called by | 0x451eb0 SettlementRoadTrafficMoverStart; 0x451fcb SettlementRoadTrafficMoversStep |
| Data | none |
| Tests |  |

## What it does

Sets the drawing depth of a settlement road traffic sprite (spec W4) from the square it is on: the square's place in the drawing order x 100 + 1, or + 2 while it moves up or right (direction bit 1 or 2).

## How it is used

Called after the mover is made (0x451eb0, after its first turn 0x451d7e) and after each of its steps (0x451fcb), so the sprite stays in depth order as it changes square.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x451e85-0x451e86
ptr mover = argument 1     # road traffic record, 0x1c bytes from 0x57e4b4 ; 0x451e88
i32 square = u32[mover]     # +0 square 0 to 35               ; 0x451e8b
i32 depth = i32[0x480a80 + square * 4] * 0x64     # the square's place in the drawing order x 100 (signed, lower 32 bits kept) ; 0x451e8d
depth = depth + 1                                            ; 0x451e95
if u32[mover + 0x4] == 1 or u32[mover + 0x4] == 2     # +4 direction bit: 1 up, 2 right ; 0x451e96-0x451ea0
    depth = depth + 1                                        ; 0x451ea2
end
SpriteDepthSetAndMoveInList 0x4213ef(u32[mover + 0x18], depth)     # +0x18 sprite ; 0x451ea3-0x451ea7
frame pop ebp; ret 4                                         ; 0x451eac-0x451ead
```
