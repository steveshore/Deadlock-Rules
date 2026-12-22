# 0x451d7e SettlementRoadTrafficDirectionChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451d7e |
| Name | SettlementRoadTrafficDirectionChoose |
| Range | 0x451d7e-0x451e85 263 sha256:056f9be3c6551c7a3baf68358ef84283b108b7d75e78e11d91c64ed232d8964c |
| System | 13 |
| File | 13_interface/0x451d7e_SettlementRoadTrafficDirectionChoose.md |
| Status | written |
| Build order | 4 |
| Tracker | 1808 |
| Rules | W4 |
| Arguments | stdcall ret 4; mover:ptr@[ebp+8] (road traffic record, 0x1c bytes, from 0x57e4b4) |
| Returns | none |
| Reads | 0x577f7c:ptr territory of the settlement view; territory+0x150+32 x square:i8 road links of the square (square record territory + 0x140 + 32 x square, byte +0x10: 1 up, 2 right, 4 down, 8 left); 0x4a7324:i32 road traffic way table (16 rows by the links turned to the heading, 6 entries of 4 bytes each, 24 bytes per row: 0 straight on, 1 turn left, 2 turn right, 3 turn back); mover+0x0:i32 square 0 to 35; mover+0x4:u32 direction bit (1 up, 2 right, 4 down, 8 left); mover+0x8:i32 column sub-cell 0 to 2; mover+0xc:i32 row sub-cell 0 to 2; mover+0x10:i32 countdown to the next step; mover+0x18:ptr sprite |
| Writes | mover+0x4:u32 direction bit (the new direction); the sprite's place, facing and steps through 0x451f44 |
| Random | first generator x1 @0x451dea |
| Calls | 0x440696 FirstGeneratorNext; 0x451f44 SettlementRoadTrafficSpritePlace |
| Called by | 0x451eb0 SettlementRoadTrafficMoverStart; 0x451fcb SettlementRoadTrafficMoversStep |
| Data | none |
| Tests |  |

## What it does

Picks the next direction of a settlement road traffic mover at its square (spec W4) and places its sprite: the square's road links are turned to the mover's heading (ahead, right, behind, left), one draw from the first generator, taken mod 6, picks one of the six entries of that links row in table 0x4a7324 (straight on, turn left, turn right or turn back), and the sprite is placed at the mover's point in thirds of a square with the new direction (0x451f44), which is then stored in the mover.

## How it is used

Called when a mover is made (0x451eb0, heading up, right after that routine's own draw of the speed 8 + draw & 7) and by the step routine 0x451fcb each time a mover reaches sub-cell 0, 0 of a square; this routine makes one draw from the first generator (0x451dea) and its callee 0x451f44 draws none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x451d7e-0x451d83
ptr mover = argument 1     # road traffic record, 0x1c bytes, from 0x57e4b4 ; 0x451d84
u32 direction = u32[mover + 0x4]     # +4 direction bit: 1 up, 2 right, 4 down, 8 left ; 0x451d87
i32 square_offset = i32[mover] << 5     # +0 square 0 to 35, times 32 (wraps) ; 0x451d8a-0x451d8c
i32 links = sx8(i8[u32[0x577f7c] + square_offset + 0x150])     # 0x577f7c territory of the settlement view; square record (territory + 0x140 + 32 x square) byte +0x10, road links 1 up, 2 right, 4 down, 8 left ; 0x451d8f-0x451d95
# turn the links to the heading, so that bit 1 is ahead, 2 to the right, 4 behind, 8 to the left
if direction == 2     # heading right: turn the 4 bits right by 1 ; 0x451d9d-0x451da2
    if (links & 1) != 0, links = links | 0x10                ; 0x451dcb-0x451dd3
    links = links >> 1     # signed, rounds toward minus infinity ; 0x451dd6-0x451dd8
else if direction == 4     # heading down: turn the 4 bits by 2 ; 0x451da4-0x451da7
    if (links & 1) != 0, links = links | 0x10                ; 0x451db0-0x451db8
    if (links & 2) != 0, links = links | 0x20                ; 0x451dbb-0x451dc3
    links = links >> 2     # signed, rounds toward minus infinity ; 0x451dc6-0x451dc9
else if direction == 8     # heading left: turn the 4 bits left by 1; any other direction (1 up) keeps the links as they are ; 0x451da9-0x451dae
    links = links + links                                    ; 0x451dda
    if (links & 0x10) != 0, links = links | 1                ; 0x451ddc-0x451de4
    links = links & 0xf                                      ; 0x451de7
end
u32 roll = FirstGeneratorNext 0x440696()     # 0 to 32,767     ; 0x451dea
u32 entry = roll mod 6     # unsigned division by 6, remainder kept: 0 to 5 ; 0x451def-0x451df6
i32 way = i32[0x4a7324 + links * 24 + entry * 4]     # road traffic way table, row = turned links: 0 straight on, 1 turn left, 2 turn right, 3 turn back ; 0x451df8-0x451e02
u32 new_direction = direction                                ; 0x451e05
if way == 1     # turn left (up, left, down, right, up)        ; 0x451e07-0x451e08
    if new_direction == 1                                    ; 0x451e12-0x451e15
        new_direction = 8                                    ; 0x451e17-0x451e1c
    else
        new_direction = new_direction >> 1     # signed, rounds toward minus infinity ; 0x451e1e-0x451e20
    end
else if way == 2     # turn right (up, right, down, left, up)  ; 0x451e0a-0x451e0b
    if new_direction == 8                                    ; 0x451e22-0x451e25
        new_direction = 1                                    ; 0x451e27-0x451e2c
    else
        new_direction = new_direction + new_direction        ; 0x451e2e-0x451e30
    end
else if way == 3     # turn back; any other way (0) keeps the direction ; 0x451e0d-0x451e10
    if new_direction == 1                                    ; 0x451e32-0x451e35
        new_direction = 4                                    ; 0x451e37-0x451e3c
    else if new_direction == 2                               ; 0x451e3e-0x451e41
        new_direction = 8                                    ; 0x451e43-0x451e48
    else
        new_direction = new_direction >> 2     # signed, rounds toward minus infinity: 4 gives 1, 8 gives 2 ; 0x451e4a
    end
end
i32 row_third = (i32[mover] / 6) * 3 + i32[mover + 0xc]     # square / 6 signed, rounds toward zero, quotient kept; +0xc row sub-cell 0 to 2 ; 0x451e54-0x451e61
i32 column_third = (i32[mover] mod 6) * 3 + i32[mover + 0x8]     # signed division by 6, remainder kept (sign of the dividend); +0x8 column sub-cell 0 to 2 ; 0x451e65-0x451e72
SettlementRoadTrafficSpritePlace 0x451f44(column_third, row_third, new_direction, u32[mover + 0x10], u32[mover + 0x18])     # +0x10 countdown to the next step (equal to the speed +0x14 at both callers), +0x18 sprite ; 0x451e4d-0x451e53, 0x451e64, 0x451e75-0x451e76
u32[mover + 0x4] = new_direction                             ; 0x451e7b
frame pop edi; pop esi; pop ebx; pop ebp; ret 4              ; 0x451e7e-0x451e82
```
