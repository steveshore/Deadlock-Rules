# 0x439225 WorldTerritoryNeighborSetBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439225 |
| Name | WorldTerritoryNeighborSetBuild |
| Range | 0x439225-0x439382 349 sha256:f983295fa6f307643e4dffa98d4063ced727ba277f8e0b2865fedf9f879c14b9 |
| System | 1 |
| File | 01_setup_world/0x439225_WorldTerritoryNeighborSetBuild.md |
| Status | written |
| Build order | 0 |
| Tracker | 1221 |
| Rules | F18.2 |
| Arguments | stdcall ret 4; territory_number:i32@[ebp+8] (territory 0 to 111) |
| Returns | none |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n); territory+0x7e:i8 world cell count (read signed); territory+0x80:ptr world cells of the territory (4 bytes each); world cell+0:i8 column x, +1:i8 row y; 0x4ee596:i16 territory number of the world cell to the left (world cells 0x4ee59e, 10 bytes each, 0x190 a row: cell (x - 1, y) + 2); 0x4ee410:i16 territory number of the world cell above (cell (x, y - 1) + 2); 0x4ee730:i16 territory number of the world cell below (cell (x, y + 1) + 2); 0x4ee5aa:i16 territory number of the world cell to the right (cell (x + 1, y) + 2); 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells |
| Writes | territory+0x5c0:u16 neighbor bits (7 values, bit b of value w = territory 16 w + b; all 14 bytes set to 0 first, then a bit set per neighbor) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x439469 WorldTerrainAndOceansRoll; 0x43c170 WorldTerritoryRecordsBuild |
| Data | none |
| Tests | T3-0x439225-01 |

## What it does

Builds a territory's neighbor set (spec F18.2 terrain and records steps): clears the 7 16-bit values of neighbor bits at +0x5c0, then for each of its world cells sets the bit of the territory in the cell to the left (x not 0), above (y not 0), below (y below height - 1) and to the right (x below width - 1), when that territory is not this one. Only side neighbors inside the map count; corners do not.

## How it is used

Called with the territory number by the terrain step 0x439469 (after the block list 0x438b0f, before the terrain roll) and again by the records step 0x43c170 (after the border masks 0x43bf04, before the inland spot 0x43c080).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x439225-0x43922d
i32 territory_number = argument 1                                ; 0x43922e
ptr territory = 0x4f241e + territory_number * 0x6ce     # territory record (0x6ce bytes each); product signed, lower 32 bits kept; local_0x8 ; 0x43922e-0x43923b
call 0x45f34c(territory + 0x5c0, 0, 14)     # C runtime memset: the 7 16-bit values of neighbor bits to 0; cdecl ; 0x43923e-0x439250
i32 cell_index = 0     # local_0x4                               ; 0x439253-0x439255
while cell_index < sx8(i8[territory + 0x7e]) (signed)     # world cell count; tested before each pass ; 0x439258, 0x439369-0x439373
{
    i32 x = sx8(i8[u32[territory + 0x80 + cell_index * 4] + 0])     # the cell's column, from the territory's list of world cells ; 0x43925d-0x43926a
    i32 y = sx8(i8[u32[territory + 0x80 + cell_index * 4] + 1])     # the cell's row ; 0x43926d-0x43927a
    if x != 0     # a cell to the left                           ; 0x43927e-0x439280
    {
        i32 other = sx16(i16[0x4ee596 + y * 400 + x * 10])     # territory number (cell + 2) of world cell (x - 1, y); y * 0x32 signed, lower 32 bits kept ; 0x439282-0x43928f
        if other != territory_number                             ; 0x439293-0x439296
        {
            u16[territory + 0x5c0 + (other >> 4) * 2] = u16[territory + 0x5c0 + (other >> 4) * 2] | trunc16(1 << (other & 15))     # neighbor bit; >> is signed (sar), the shift 16-bit ; 0x439298-0x4392ac
        }
    }
    if y != 0     # a cell above                                 ; 0x4392b4-0x4392b6
    {
        other = sx16(i16[0x4ee410 + y * 400 + x * 10])     # territory number of world cell (x, y - 1) ; 0x4392b8-0x4392c5
        if other != territory_number                             ; 0x4392c9-0x4392cc
        {
            u16[territory + 0x5c0 + (other >> 4) * 2] = u16[territory + 0x5c0 + (other >> 4) * 2] | trunc16(1 << (other & 15)) ; 0x4392ce-0x4392e2
        }
    }
    if y < sx8(i8[0x47fb6b]) - 1 (signed)     # world height in cells: a cell below inside the map ; 0x4392ea-0x4392f4
    {
        other = sx16(i16[0x4ee730 + y * 400 + x * 10])     # territory number of world cell (x, y + 1) ; 0x4392f6-0x439303
        if other != territory_number                             ; 0x439307-0x43930a
        {
            u16[territory + 0x5c0 + (other >> 4) * 2] = u16[territory + 0x5c0 + (other >> 4) * 2] | trunc16(1 << (other & 15)) ; 0x43930c-0x439320
        }
    }
    if x < sx8(i8[0x47fb6a]) - 1 (signed)     # world width in cells: a cell to the right inside the map ; 0x439328-0x439332
    {
        other = sx16(i16[0x4ee5aa + y * 400 + x * 10])     # territory number of world cell (x + 1, y) ; 0x439334-0x439341
        if other != territory_number                             ; 0x439345-0x439348
        {
            u16[territory + 0x5c0 + (other >> 4) * 2] = u16[territory + 0x5c0 + (other >> 4) * 2] | trunc16(1 << (other & 15)) ; 0x43934a-0x43935e
        }
    }
    cell_index = cell_index + 1                                  ; 0x439366
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x439379-0x43937f
```
