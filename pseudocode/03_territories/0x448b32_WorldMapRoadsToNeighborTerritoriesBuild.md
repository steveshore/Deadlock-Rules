# 0x448b32 WorldMapRoadsToNeighborTerritoriesBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448b32 |
| Name | WorldMapRoadsToNeighborTerritoriesBuild |
| Range | 0x448b32-0x448c4e 284 sha256:e07a7ff79f37027edeac171394aee312ca42ef46ec6d2be16ec8b1fdc02d4d56 |
| System | 3 |
| File | 03_territories/0x448b32_WorldMapRoadsToNeighborTerritoriesBuild.md |
| Status | written |
| Build order | 2 |
| Tracker | 1612 |
| Rules | W4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | 0x4dd920:u32 local player; 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, record of territory n at 0x4f241e + 0x6ce x n; the address is used as a number); territory+0x20:i8 owner; territory+0x30:u16 population; territory+0x7e:u8 world cell count; territory+0x21:u8 terrain (0 ocean); territory+0x5c0:i16 neighbor bits (7 values, bit b of value w = territory 16 w + b); territory+0x74:i8 marker cell number; territory+0x80:ptr world cells of the territory (4 bytes each); world cell+0:i8 x, +1:i8 y |
| Writes | none |
| Random | none |
| Calls | 0x448a1b WorldRoadDistanceSearch; 0x4487e4 WorldRoadPathLayBack |
| Called by | 0x43c170 WorldTerritoryRecordsBuild; 0x448c8b WorldMapRoadsRebuild |
| Data | none |
| Tests |  |

## What it does

For a land territory of the local player with colonists and world cells, finds each neighboring territory (numbers up to the territory count) of the same owner with colonists and land, and lays a world-map road between the two territories' marker cells: the cheapest path search 0x448a1b, then the road laid back along it by 0x4487e4, both given (from x, from y, to x, to y).

## How it is used

Called for every territory, after the links are cleared (0x448c4e), by step 7 of the turn 0x448c8b and at world creation 0x43c170, so each pair of neighbors is searched from both ends.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx, esi, edi ; 0x448b32-0x448b3a
ptr territory = argument 1                                       ; 0x448b3b
if sx8(i8[territory + 0x20]) != u32[0x4dd920], return     # owner is not the local player ; 0x448b3e-0x448b48
if u16[territory + 0x30] == 0, return     # no colonists (population) ; 0x448b4e-0x448b53
if u8[territory + 0x7e] == 0, return     # no world cells       ; 0x448b59-0x448b5d
if u8[territory + 0x21] == 0, return     # terrain 0: ocean     ; 0x448b63-0x448b67
i32 word = 0     # kept at [ebp-4]                        ; 0x448b6d-0x448b6f
while word < 7 (signed)     # tested after each pass; the 7 16-bit values of neighbor bits, territory + 0x5c0 ; 0x448c3b-0x448c3f
{
    i32 bit = 1                                                  ; 0x448b72
    i32 bit_number = 0                                           ; 0x448b77
    while bit_number < 16 (signed)     # tested after each pass ; 0x448c2f-0x448c32
    {
        if sx16(i16[territory + 0x5c0 + word * 2]) & bit != 0     # neighbor bit set ; 0x448b79-0x448b86
        {
            i32 number = word * 16 + bit_number     # neighbor territory number ; 0x448b8c-0x448b92
            if number <= sx16(i16[0x47fb68]) (signed)     # territory count ; 0x448b94-0x448b9d
            {
                ptr neighbor = 0x4f241e + number * 0x6ce     # territory records, 0x6ce bytes each; product signed, lower 32 bits kept ; 0x448ba3-0x448ba9
                if u8[neighbor + 0x20] == u8[territory + 0x20] and u16[neighbor + 0x30] != 0 and u8[neighbor + 0x21] != 0     # same owner, colonists, land ; 0x448baf-0x448bc2
                {
                    i32 from_x = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4] + 0])     # marker cell of the territory: x ; 0x448bc4-0x448bd2
                    i32 from_y = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4] + 1])     # its y ; 0x448bd5-0x448be4
                    i32 to_x = sx8(i8[u32[neighbor + 0x80 + sx8(i8[neighbor + 0x74]) * 4] + 0])     # marker cell of the neighbor: x ; 0x448be7-0x448bf5
                    i32 to_y = sx8(i8[u32[neighbor + 0x80 + sx8(i8[neighbor + 0x74]) * 4] + 1])     # its y ; 0x448bf8-0x448c07
                    call 0x448a1b(from_x, from_y, to_x, to_y)     # world-map cheapest path search; result not used ; 0x448c0a-0x448c16
                    call 0x4487e4(from_x, from_y, to_x, to_y)     # lay the world-map road back along it; result not used ; 0x448c1b-0x448c27
                }
            }
        }
        bit_number = bit_number + 1                              ; 0x448c2c
        bit = bit + bit                                          ; 0x448c2d
    }
    word = word + 1                                              ; 0x448c38
}
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 4             ; 0x448c45-0x448c4b
```
