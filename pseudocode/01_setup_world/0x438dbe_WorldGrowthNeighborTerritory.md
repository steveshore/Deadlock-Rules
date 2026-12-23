# 0x438dbe WorldGrowthNeighborTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438dbe |
| Name | WorldGrowthNeighborTerritory |
| Range | 0x438dbe-0x438e61 163 sha256:19d02287ce7076bb2961052e20d2ba1e387de5b06f6daaf89b14022e73e19a07 |
| System | 1 |
| File | 01_setup_world/0x438dbe_WorldGrowthNeighborTerritory.md |
| Status | written |
| Build order | 1 |
| Tracker | 1217 |
| Rules | F18.2 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (block column of the free block); y:i32@[ebp+0xc] (block row); direction:i32@[ebp+0x10] (0 up, 1 down, 2 right, 3 left) |
| Returns | i16@ax territory number of the neighbor block in that direction when its territory accepts the block, or -1 (0xffff) when the neighbor is off the map, free, refused by the draw (above 28 blocks it accepts 1 time in 6), or its territory has 48 blocks; eax is 0xffffffff for off the map, refused or full, else the territory 16-bit value in the lower 16 bits and the caller's ebx upper 16 bits (0 at the only call site); the caller tests only the lower 16 bits |
| Reads | 0x47d4bc:i32 column step by direction (4 entries: 0, 0, 1, -1); 0x47d4cc:i32 row step by direction (4 entries: -1, 1, 0, 0); 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:u16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4f249c:i8 territory record + 0x7e block count (territory records 0x4f241e + 0x6ce x number) |
| Writes | none |
| Random | second generator x1 @0x438e29 |
| Calls | 0x4636fc SecondGeneratorNext |
| Called by | 0x438ed2 WorldTerritoriesGrowOverFreeBlocks |
| Data | none |
| Tests | T3-0x438dbe-01 |

## What it does

For the random growth draws (spec F18.2 .446789), gives the territory a free block may join from its neighbor in one direction: the neighbor's territory number when the neighbor lies on the map and belongs to a territory, that territory has 28 blocks or fewer or passes a 1-in-6 draw (draw mod 6 is 0), and its block count is not 48; else -1. Draw order: one draw at most (0x438e29), made only when the neighbor belongs to a territory of more than 28 blocks, before the test for 48.

## How it is used

Called by the growth step of 0x438ed2 (0x438f70) for the four directions in turn from a random start direction (the caller's draw at 0x438f44, made before this routine's); the first answer that is not -1 is written into the free block's territory 16-bit value. The sweeps that follow use 0x438e61, which draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x438dbe-0x438dc1
i32 direction = argument 3     # 0 up, 1 down, 2 right, 3 left  ; 0x438dc2
i32 neighbor_x = i32[0x47d4bc + direction * 4] + argument 1     # column step by direction (0, 0, 1, -1) ; 0x438dc5-0x438dcc
i32 neighbor_y = i32[0x47d4cc + direction * 4] + argument 2     # row step by direction (-1, 1, 0, 0) ; 0x438dcf-0x438dd6
if neighbor_x < 0 or neighbor_x >= sx8(i8[0x47fb6a]) or neighbor_y < 0 or neighbor_y >= sx8(i8[0x47fb6b])     # signed; world width and height in cells ; 0x438dd9-0x438df5
{
    return -1     # off the map; jumps to the frame exit ; 0x438df7-0x438dfa
}
u16 neighbor = u16[0x4ee5a0 + neighbor_y * 400 + neighbor_x * 10]     # the neighbor block's territory 16-bit value, in bx ; 0x438dfc-0x438e09
if neighbor != 0xffff     # the neighbor block belongs to a territory ; 0x438e0d-0x438e11
{
    if sx8(i8[0x4f249c + sx16(neighbor) * 0x6ce]) > 28 (signed)     # territory record + 0x7e block count over 28; product signed, lower 32 bits kept ; 0x438e13-0x438e27
    {
        u32 accept_draw = SecondGeneratorNext 0x4636fc()     # the one draw: 1 in 6 ; 0x438e29
        if accept_draw % 6 != 0     # idiv by 6: signed remainder kept, takes the sign of the dividend ; 0x438e2e-0x438e38
        {
            return -1     # refused (5 times in 6); jumps to the frame exit ; 0x438e3a-0x438e3d
        }
    }
    if sx8(i8[0x4f249c + sx16(neighbor) * 0x6ce]) == 48     # block count read again: the territory is full ; 0x438e3f-0x438e53
    {
        return -1     # jumps to the frame exit ; 0x438e55-0x438e58
    }
}
u32 result = zx16(neighbor) | (upper 16 bits of the caller's ebx)     # mov eax, ebx: ebx was saved, only its lower 16 bits were loaded (bx); the upper 16 bits are 0 at the only call site ; 0x438e5a
return result                                                    ; 0x438e5e
frame pop ebx; pop ebp; ret 0xc     # returns result in eax (0x0000ffff when the neighbor block is free) ; 0x438e5c-0x438e5e
```
