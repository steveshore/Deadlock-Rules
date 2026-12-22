# 0x438960 WorldBlockBorderMask
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438960 |
| Name | WorldBlockBorderMask |
| Range | 0x438960-0x438a75 277 sha256:dfbd5b92290d15bab7832cead28fbfaf468bc60600f10fabe1fc74bc6f7fe4fc |
| System | 1 |
| File | 01_setup_world/0x438960_WorldBlockBorderMask.md |
| Status | written |
| Build order | 0 |
| Tracker | 1211 |
| Rules | F18.2 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (block column 0 to 39); y:i32@[ebp+0xc] (block row 0 to 39); territory:i32@[ebp+0x10] (number of the territory the block belongs to) |
| Returns | u32@eax border mask 0 to 0xff: bit 1 the block above, 2 left, 4 below, 8 right, 0x10 up-left, 0x20 up-right, 0x40 down-left, 0x80 down-right, set when that block's territory 16-bit value differs from territory |
| Reads | 0x4ee596:i16 world cell + 2 territory number of block (x - 1, y) (0x4ee5a0 - 10, indexed by 400 x y + 10 x x); 0x4ee410:i16 the same of block (x, y - 1) (0x4ee5a0 - 400); 0x4ee5aa:i16 the same of block (x + 1, y) (0x4ee5a0 + 10); 0x4ee730:i16 the same of block (x, y + 1) (0x4ee5a0 + 400); 0x4ee406:i16 the same of block (x - 1, y - 1) (0x4ee5a0 - 410); 0x4ee726:i16 the same of block (x - 1, y + 1) (0x4ee5a0 + 390); 0x4ee73a:i16 the same of block (x + 1, y + 1) (0x4ee5a0 + 410); 0x4ee41a:i16 the same of block (x + 1, y - 1) (0x4ee5a0 - 390) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x438b94 WorldTerritoryBlockListAndBorderMasksBuild; 0x43bf04 WorldTerritoryBlockBorderMasksSet |
| Data | none |
| Tests |  |

## What it does

Gives the border mask of block (x, y) of a territory (spec F18.2 .448687): each of the eight neighbors whose territory 16-bit value differs from the territory number sets its bit. The tests toward row or column 0 are skipped at 0, those toward the far side only at 40 (the grid's full size), not at the map's width or height.

## How it is used

The callers store the result in the block's world cell + 4, for every block of a territory's block list: 0x438b94 (0x438c19) and 0x43bf04 (0x43bf38, in the territory records step 0x43c170).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x438960-0x438965
i32 territory = argument 3     # territory number the block belongs to ; 0x438966
i32 y = argument 2     # block row 0 to 39 ; 0x438969
i32 x = argument 1     # block column 0 to 39 ; 0x43896c
u32 mask = 0                                                     ; 0x43896f
# the territory 16-bit value of block (column c, row r) is i16[0x4ee5a0 + 400 x r + 10 x c]; each test below reads one neighbor through a base address moved by its offset
if x != 0                                                        ; 0x438971-0x438973
{
    i32 left = sx16(i16[0x4ee596 + y * 400 + x * 10])     # block (x - 1, y) ; 0x438975-0x438982
    if territory != left, mask = 2     # left ; 0x438986-0x43898a
}
if y != 0                                                        ; 0x43898f-0x438991
{
    i32 above = sx16(i16[0x4ee410 + y * 400 + x * 10])     # block (x, y - 1) ; 0x438993-0x4389a0
    if territory != above, mask = mask | 1     # above ; 0x4389a4-0x4389a8
}
if x < 40 (signed)                                               ; 0x4389ab-0x4389ae
{
    i32 right = sx16(i16[0x4ee5aa + y * 400 + x * 10])     # block (x + 1, y); for x 39 this is block (0, y + 1) ; 0x4389b0-0x4389bd
    if territory != right, mask = mask | 8     # right ; 0x4389c1-0x4389c5
}
if y < 40 (signed)                                               ; 0x4389c8-0x4389cb
{
    i32 below = sx16(i16[0x4ee730 + y * 400 + x * 10])     # block (x, y + 1); for y 39 this lies past the grid, in territory record 0 ; 0x4389cd-0x4389da
    if territory != below, mask = mask | 4     # below ; 0x4389de-0x4389e2
}
if x != 0 and y != 0                                             ; 0x4389e5-0x4389eb
{
    i32 up_left = sx16(i16[0x4ee406 + y * 400 + x * 10])     # block (x - 1, y - 1) ; 0x4389ed-0x4389fa
    if territory != up_left, mask = mask | 0x10     # up-left ; 0x4389fe-0x438a02
}
if x != 0 and y != 40                                            ; 0x438a05-0x438a0c
{
    i32 down_left = sx16(i16[0x4ee726 + y * 400 + x * 10])     # block (x - 1, y + 1) ; 0x438a0e-0x438a1b
    if territory != down_left, mask = mask | 0x40     # down-left ; 0x438a1f-0x438a23
}
if x != 40 and y != 40                                           ; 0x438a26-0x438a2e
{
    i32 down_right = sx16(i16[0x4ee73a + y * 400 + x * 10])     # block (x + 1, y + 1) ; 0x438a30-0x438a3d
    if territory != down_right, mask = mask | 0x80     # down-right ; 0x438a41-0x438a45
}
if x != 40 and y != 0                                            ; 0x438a4b-0x438a52
{
    i32 up_right = sx16(i16[0x4ee41a + y * 400 + x * 10])     # block (x + 1, y - 1) ; 0x438a54-0x438a61
    if territory != up_right, mask = mask | 0x20     # up-right ; 0x438a65-0x438a69
}
return mask     # 0 to 0xff ; 0x438a6c
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc               ; 0x438a6e-0x438a72
```
