# 0x43c170 WorldTerritoryRecordsBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c170 |
| Name | WorldTerritoryRecordsBuild |
| Range | 0x43c170-0x43c29e 302 sha256:5a231a1401164248ec103782ac9f268ea793c718c3bc04779a68b9586a390e3b |
| System | 1 |
| File | 01_setup_world/0x43c170_WorldTerritoryRecordsBuild.md |
| Status | written |
| Build order | 5 |
| Tracker | 1289 |
| Rules | W4; F18.2 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when every territory with blocks got an inland spot and a marker cell; 0 when one did not (the map fails and is built again with a new world seed 1) |
| Reads | 0x47fb6a:i8 world width in blocks; 0x47fb6b:i8 world height in blocks; 0x47fb68:i16 territory count; 0x4ee59e world cell records, 10 bytes each, 40 per row (+2 i16 territory number); 0x4f241e territory records, 0x6ce bytes each (+0x21 i8 terrain, +0x7e u8 world cell count) |
| Writes | 0x478018:u32 top-down view scroll position, columns (0); 0x47801c:u32 top-down view scroll position, rows (0); 0x47fb68:u16 territory count (raised to the highest territory number of a cell + 1); 0x571db4:u32 continent count; 0x4ee59e world cell records inside the map: +0 u8 column, +1 u8 row, +6 u8 world map road links (0); 0x4f241e territory records 0 to count: all 0x6ce bytes set to 0 but +0x21 terrain, then +0x20 i8 owner -1, +0x74 i8 marker cell -1, +0x75 i8 inland spot -1, +0x1a i16 territory number, +0x27 i8 morale % 100, +0x1c u32 flags bit 0x100 unused when the territory has no blocks |
| Random | none |
| Calls | 0x44e038 WorldTerritoryNameMarksReset; 0x45f34c; 0x44e07e WorldTerritoryNameChoose; 0x438b94 WorldTerritoryBlockListAndBorderMasksBuild; 0x43bf04 WorldTerritoryBlockBorderMasksSet; 0x439225 WorldTerritoryNeighborSetBuild; 0x43c080 WorldTerritoryInlandSpotFind; 0x43c02e WorldTerritoryMarkerCellSet; 0x448b32 WorldMapRoadsToNeighborTerritoriesBuild; 0x41fac4 WorldContinentsNumber; 0x41fbd8 WorldContinentLinksBuild |
| Called by | 0x439737 WorldBuild |
| Data | none |
| Tests |  |

## What it does

Records step of the world build (F18.2): sets each map cell's column and row, clears its world map road links and raises the territory count to the highest territory number of a cell + 1; then, for records 0 to the count (inclusive), clears the record but its terrain, sets owner, marker cell and inland spot to none, its number and morale 100, chooses its name and builds its block list and border masks. A record with no blocks is flagged unused (+0x1c bit 0x100); one with blocks gets its border masks, neighbor set, inland spot and marker cell, and returns 0 at once when either is not found, else its world map roads; last the continents are numbered (0x41fac4, count to 0x571db4) and linked (0x41fbd8), and it returns 1.

## How it is used

Draw order: its own code draws nothing; the only draws are the name choices 0x44e07e, one second-generator draw (0x4636fc) per record in record order 0 to the territory count, record 0 and the record number count included, whenever the terrain's name list is not empty; the other callees draw nothing. A return of 0 makes the world build 0x439737 start again from a new world seed 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x43c170-0x43c175
ptr cells = 0x4ee59e     # world cell records, 10 bytes each, 40 per row ; 0x43c176
u32[0x47801c] = 0     # top-down view scroll position, rows      ; 0x43c17b-0x43c17d
u32[0x478018] = 0     # top-down view scroll position, columns   ; 0x43c182-0x43c184
i32 y = 0                                                        ; 0x43c189
while y < sx8(i8[0x47fb6b]) (signed)     # world height in blocks; tested before each pass ; 0x43c18b, 0x43c1d0-0x43c1d9
    i32 x = 0                                                    ; 0x43c18d
    while x < sx8(i8[0x47fb6a]) (signed)     # world width in blocks; tested before each pass ; 0x43c18f, 0x43c1c4-0x43c1cd
        ptr cell = cells + y * 400 + x * 10                      ; 0x43c191-0x43c1a0
        u8[cell + 0] = trunc8(x)     # column                    ; 0x43c1a2
        u8[cell + 1] = trunc8(y)     # row                       ; 0x43c1a4
        u8[cell + 6] = 0     # world map road links              ; 0x43c1a7
        if i16[cell + 2] >= i16[0x47fb68] (signed, 16-bit)     # the cell's territory number is not below the territory count ; 0x43c1ab-0x43c1b6
            u16[0x47fb68] = trunc16(zx16(u16[cell + 2]) + 1)     # territory count = that number + 1 ; 0x43c1b8-0x43c1bd
        end
        x = x + 1                                                ; 0x43c1c3
    end
    y = y + 1                                                    ; 0x43c1cf
end
WorldTerritoryNameMarksReset 0x44e038()                          ; 0x43c1db
i32 number = 0     # territory number                            ; 0x43c1e0
while number <= sx16(i16[0x47fb68]) (signed)     # territory count; tested before each pass, so records 0 to count are done ; 0x43c1e2, 0x43c276-0x43c27f
    ptr territory = 0x4f241e + number * 0x6ce     # territory record ; 0x43c1e7-0x43c1ed
    i32 terrain = sx8(i8[territory + 0x21])                      ; 0x43c1f3
    call 0x45f34c(territory, 0, 0x6ce)     # C runtime fill: the whole record set to 0 ; 0x43c1f7-0x43c204
    u8[territory + 0x21] = trunc8(terrain)     # terrain kept    ; 0x43c207-0x43c209
    u8[territory + 0x20] = 0xff     # owner: none                ; 0x43c20c
    u8[territory + 0x75] = 0xff     # inland spot: none yet      ; 0x43c210
    u8[territory + 0x74] = 0xff     # marker cell: none yet      ; 0x43c214
    u16[territory + 0x1a] = trunc16(number)     # own number     ; 0x43c218
    u8[territory + 0x27] = 100     # morale %                    ; 0x43c21c
    WorldTerritoryNameChoose 0x44e07e(territory)                 ; 0x43c220-0x43c221
    WorldTerritoryBlockListAndBorderMasksBuild 0x438b94(number)  ; 0x43c226-0x43c227
    if u8[territory + 0x7e] == 0     # world cell count: no blocks ; 0x43c22c-0x43c230
        u32[territory + 0x1c] = u32[territory + 0x1c] | 0x100     # flagged unused ; 0x43c26e
    else
        WorldTerritoryBlockBorderMasksSet 0x43bf04(territory)    ; 0x43c232-0x43c233
        WorldTerritoryNeighborSetBuild 0x439225(number)         ; 0x43c238-0x43c239
        if WorldTerritoryInlandSpotFind 0x43c080(territory) == 0, return 0     # no inland spot: the map fails ; 0x43c23e-0x43c24a
        if WorldTerritoryMarkerCellSet 0x43c02e(territory) == 0, return 0     # no marker cell: the map fails ; 0x43c24c-0x43c258
        WorldMapRoadsToNeighborTerritoriesBuild 0x448b32(0x4f241e + number * 0x6ce)     # the same record, its address worked out again ; 0x43c25a-0x43c26c
    end
    number = number + 1                                          ; 0x43c275
end
u32[0x571db4] = WorldContinentsNumber 0x41fac4()     # number the continents; continent count ; 0x43c285-0x43c28a
WorldContinentLinksBuild 0x41fbd8()                              ; 0x43c28f
return 1                                                         ; 0x43c294
frame pop edi; pop esi; pop ebx; pop ebp; ret     # returns eax: 1 built, 0 the map fails ; 0x43c299-0x43c29d
```
