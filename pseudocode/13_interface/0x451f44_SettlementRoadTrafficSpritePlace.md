# 0x451f44 SettlementRoadTrafficSpritePlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451f44 |
| Name | SettlementRoadTrafficSpritePlace |
| Range | 0x451f44-0x451fcb 135 sha256:1f9bc358bb11c7374617482ae5e94777e68c18c8558be988d89b0f4410f2bd60 |
| System | 13 |
| File | 13_interface/0x451f44_SettlementRoadTrafficSpritePlace.md |
| Status | written |
| Build order | 3 |
| Tracker | 1812 |
| Rules | W4 |
| Arguments | stdcall ret 0x14; column_third:i32@[ebp+8] (column in thirds of a square: square mod 6 x 3 + traffic record +0x8); row_third:i32@[ebp+0xc] (row in thirds: square / 6 x 3 + traffic record +0xc); direction:u32@[ebp+0x10] (new direction bit 1 up, 2 right, 4 down, 8 left, or another value); ticks_per_step:i32@[ebp+0x14] (ticks per sub-square step, traffic record +0x10, 8 to 15); sprite:ptr@[ebp+0x18] (the traffic record's sprite, record +0x18) |
| Returns | none |
| Reads | 0x4a74a4:i32 step x of each heading (8 entries: 4096, 8192, 4096, 0, -4096, -8192, -4096, 0); 0x4a74c4:i32 step y of each heading (8 entries: -2048, 0, 2048, 4096, 2048, 0, -2048, -4096); 0x4a7320:i32 road traffic speed divisor (1) |
| Writes | sprite+0x30:u16 frame set (script variable 2), the facing; sprite+0x22:u16 horizontal step per frame; sprite+0x24:u16 vertical step per frame; sprite +0x6 and +0xa through 0x451c64; sprite +0x2c, +0x34 and +0x1e through 0x4218ad |
| Random | none |
| Calls | 0x451cfc SpriteFacingOfStepMask; 0x451c64 SpritePlaceAtPointInSquareThirds; 0x4218ad SpriteStateSetAndScriptRestart |
| Called by | 0x451d7e SettlementRoadTrafficDirectionChoose |
| Data | none |
| Tests |  |

## What it does

Places a settlement road traffic sprite (spec W4) at its point in thirds of a square (0x451c64) and turns it to its direction: the facing (0x451cfc: up 0, right 2, down 4, left 6) goes to the frame set and, through 0x4218ad with a script restart, to script variable 0, and the step per frame is the heading's step x and y divided by ticks per step x 0x4a7320, rounded toward zero. A direction with no facing gives facing 0 and no movement (steps 0).

## How it is used

Called only by 0x451d7e, which picks the traffic record's next direction at a square from its road links and the first generator (0x440696, table 0x4a7324); this routine draws nothing itself.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x451f44-0x451f4c
ptr sprite = argument 5     # the traffic record's sprite (record +0x18) ; 0x451f4d
i32 ticks_per_step = argument 4     # ticks per sub-square step (record +0x10) ; 0x451f50
i32 facing = SpriteFacingOfStepMask 0x451cfc(argument 3)     # direction bit 1, 2, 4, 8 gives 0, 2, 4, 6 ; 0x451f53-0x451f5b
if facing == -1     # no single direction                       ; 0x451f5d-0x451f60
    facing = 0                                                   ; 0x451f62
    ticks_per_step = 0     # the sprite stands still             ; 0x451f64
end
u16[sprite + 0x30] = trunc16(facing)     # frame set (script variable 2) ; 0x451f66
SpritePlaceAtPointInSquareThirds 0x451c64(sprite, argument 1, argument 2)     # column third, row third ; 0x451f6a-0x451f71
if ticks_per_step != 0                                           ; 0x451f76-0x451f78
    i32 distance_across = i32[0x4a74a4 + facing * 4]     # step x of the heading ; 0x451f7a-0x451f81
    i32 distance_down = i32[0x4a74c4 + facing * 4]     # step y of the heading ; 0x451f84-0x451f8b
    i32 divisor = ticks_per_step * i32[0x4a7320]     # signed, lower 32 bits kept; 0x4a7320 holds 1 ; 0x451f8e-0x451f90
    u16[sprite + 0x22] = trunc16(distance_across / divisor)     # signed, rounds toward zero, quotient kept ; 0x451f97-0x451f9d
    u16[sprite + 0x24] = trunc16(distance_down / divisor)     # signed, rounds toward zero, quotient kept ; 0x451fa1-0x451fab
else
    u16[sprite + 0x22] = 0                                       ; 0x451fad
    u16[sprite + 0x24] = 0                                       ; 0x451fb3
end
SpriteStateSetAndScriptRestart 0x4218ad(sprite, facing, 1)     # script variable 0 = facing, script restarted ; 0x451fb9-0x451fbd
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x14 ; 0x451fc2-0x451fc8
```
