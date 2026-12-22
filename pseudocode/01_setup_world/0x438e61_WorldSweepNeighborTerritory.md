# 0x438e61 WorldSweepNeighborTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438e61 |
| Name | WorldSweepNeighborTerritory |
| Range | 0x438e61-0x438ed2 113 sha256:6668087cf100175982a5d47ba1be50fac57f7d1f22b3ec75feb9935ec35f1b9b |
| System | 1 |
| File | 01_setup_world/0x438e61_WorldSweepNeighborTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 1218 |
| Rules | F18.2 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (block column); y:i32@[ebp+0xc] (block row); direction:i32@[ebp+0x10] (0 up, 1 down, 2 right, 3 left) |
| Returns | i16@ax territory number of the neighbor block in that direction, or -1 (0xffff) when the neighbor is off the map, free, or its territory has 48 blocks; eax is 0xffffffff for off the map or full, the zero-extended number otherwise (0x0000ffff when free); the caller tests only the lower 16 bits |
| Reads | 0x47d4bc:i32 column step by direction (4 entries: 0, 0, 1, -1); 0x47d4cc:i32 row step by direction (4 entries: -1, 1, 0, 0); 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4f249c:i8 territory record + 0x7e block count (territory records 0x4f241e + 0x6ce x number) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x438ed2 WorldTerritoriesGrowOverFreeBlocks |
| Data | none |
| Tests | T3-0x438e61-01 |

## What it does

For the growth sweeps (spec F18.2 .446789), gives the territory a free block may join from its neighbor in one direction: the neighbor's territory number when the neighbor lies on the map, belongs to a territory, and that territory's block count is not 48; else -1. It is 0x438dbe without the 1-in-6 check above 28 blocks, and draws nothing.

## How it is used

Called by the sweep step of 0x438ed2 (0x439047) for the four directions in turn from a random start direction; the first answer that is not -1 is written into the free block's territory 16-bit value.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x438e61-0x438e62
i32 direction = argument 3     # 0 up, 1 down, 2 right, 3 left ; 0x438e64
i32 neighbor_x = i32[0x47d4bc + direction * 4] + argument 1     # column step by direction (0, 0, 1, -1) ; 0x438e67-0x438e6e
i32 neighbor_y = i32[0x47d4cc + direction * 4] + argument 2     # row step by direction (-1, 1, 0, 0) ; 0x438e71-0x438e78
if neighbor_x < 0 or neighbor_x >= sx8(i8[0x47fb6a]) or neighbor_y < 0 or neighbor_y >= sx8(i8[0x47fb6b])     # signed; world width and height in cells ; 0x438e7b-0x438e97
{
    return -1     # off the map ; 0x438e99-0x438e9c
}
u16 neighbor = u16[0x4ee5a0 + neighbor_y * 400 + neighbor_x * 10]     # the neighbor block's territory 16-bit value; only the lower 16 bits of eax are set, the upper 16 bits keep those of neighbor_x x 5, which are 0 ; 0x438e9e-0x438eab
if neighbor != 0xffff     # the neighbor block belongs to a territory ; 0x438eaf-0x438eb3
{
    if sx8(i8[0x4f249c + sx16(neighbor) * 0x6ce]) == 0x30     # territory record + 0x7e block count is 48 ; 0x438eb5-0x438ec9
    {
        return -1     # the territory is full ; 0x438ecb
    }
}
return neighbor                                                  ; 0x438ecf
frame pop ebp; ret 0xc     # returns neighbor (0x0000ffff when the neighbor block is free) ; 0x438ece-0x438ecf
```
