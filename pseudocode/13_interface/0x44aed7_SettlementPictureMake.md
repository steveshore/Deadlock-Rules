# 0x44aed7 SettlementPictureMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44aed7 |
| Name | SettlementPictureMake |
| Range | 0x44aed7-0x44af56 127 sha256:477ff50df120dcd0b2a4b4927c1b9b4b2912e1d2547a367e712572261089f8d5 |
| System | 13 |
| File | 13_interface/0x44aed7_SettlementPictureMake.md |
| Status | written |
| Build order | 6 |
| Tracker | 1649 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (the territory shown, 0 makes nothing; both callers pass the value of 0x577f7c); picture:ptr@[ebp+0xc] (the settlement picture buffer 0x480a70, only tested: 0 makes nothing) |
| Returns | none (eax is left as the last callee left it) |
| Reads | 0x480b54:i32 settlement drawing order (36 entries: the square at each place); territory + 0x140 + 32 x square square records: + 0x2 (u16 type value, 0xfff water, compared whole) |
| Writes | the settlement picture at 0x480a70 through its callees (0x449a6a makes it the current surface, 0x449bd3 draws the ground, 0x449e73 the outlines); locals point_x, point_y (local_0x4, local_0x8) through 0x449ad8 |
| Random | none |
| Calls | 0x449a6a SettlementPictureSelectAsCurrentSurface; 0x449bd3 SettlementPictureGroundMake; 0x449ad8 SettlementViewSquareToPicturePoint; 0x449e73 SettlementPictureSquareOutlineDraw |
| Called by | 0x44b0d5 SettlementViewSetUpAtWorldCell; 0x44b346 BattleViewSetUpForReplayedBattle |
| Data | none |
| Tests |  |

## What it does

Makes the picture of the settlement view or the battle field when the territory and the picture buffer are both set: selects the settlement picture as the drawing surface (0x449a6a), draws the ground from the world picture (0x449bd3), then, place by place in the settlement drawing order 0x480b54, outlines every square that is not water (type 16-bit value 0xfff) as a diamond in palette 11 (0x449e73) at its picture point (0x449ad8 of column = square mod 6, row = square / 6).

## How it is used

Called at every layout of the settlement view by 0x44b0d5 (at 0x44b2c6, with 0x577f7c and 0x480a70) and of the battle field by 0x44b346 (at 0x44b3f4, with the battle territory it has just put into 0x577f7c, and 0x480a70); the ground maker 0x449bd3 reads the terrain from 0x577f7c, so the two agree. Draw order (first generator 0x440696, all through the callee 0x449bd3; this routine has no draw site of its own): none at No Detail; at Settlement Detail 1 to 4 first the 192 noise-table draws (0x448f63 at 0x449c50), then the music draws the sound tick 0x44e7fa may make every fourth row of the height field, then at Medium and High one draw per row of the shade smoothing 0x4496e9 (rows 1 to height - 2, the sound tick before rows 256, 512, ...), then at High only the sound tick draws of 0x4497d7 (before rows 1, 257, ...); 0x449a6a, 0x449ad8 and the outlines 0x449e73 draw nothing (spec .729853).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x44aed7-0x44aedf
# argument 1: ptr territory (both callers pass the territory that 0x577f7c holds); argument 2: ptr settlement picture buffer 0x480a70, only tested for 0
if ptr argument 1 != 0 and ptr argument 2 != 0     # territory, settlement picture buffer ; 0x44aee0-0x44aeea
{
    SettlementPictureSelectAsCurrentSurface 0x449a6a()     # the settlement picture becomes the current surface ; 0x44aeec
    SettlementPictureGroundMake 0x449bd3()     # the ground; draws from the first generator through its callees ; 0x44aef1
    i32 place = 0     # place in the drawing order, 0 to 35 ; 0x44aef6
    while place < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44af48-0x44af4b
    {
        i32 square = i32[0x480b54 + place * 4]     # settlement drawing order: the square at this place, 0 to 35 ; 0x44aef8
        ptr square_record = argument 1 + (square << 5) + 0x140     # wraps; the territory's 32-byte square records ; 0x44aeff-0x44af07
        i32 column = square mod 6     # idiv by 6, the remainder kept (takes the sign of the dividend) ; 0x44af0d-0x44af17
        i32 row = square / 6     # idiv by 6, the quotient kept, rounds toward zero ; 0x44af19-0x44af21
        SettlementViewSquareToPicturePoint 0x449ad8(column, row, address of i32 point_x (local_0x4), address of i32 point_y (local_0x8)) ; 0x44af23-0x44af2d
        if u16[square_record + 0x2] != 0xfff     # type 16-bit value: 0xfff is water ; 0x44af32-0x44af38
        {
            SettlementPictureSquareOutlineDraw 0x449e73(point_x, point_y, 11)     # diamond outline in palette 11 ; 0x44af3a-0x44af42
        }
        place = place + 1 ; 0x44af47
    }
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8 ; 0x44af4d-0x44af53
```
