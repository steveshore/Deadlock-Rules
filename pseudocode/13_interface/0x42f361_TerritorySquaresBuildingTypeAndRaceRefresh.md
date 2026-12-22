# 0x42f361 TerritorySquaresBuildingTypeAndRaceRefresh
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f361 |
| Name | TerritorySquaresBuildingTypeAndRaceRefresh |
| Range | 0x42f361-0x42f3cd 108 sha256:fbe9cafdaedffdee16282a9cdc3be3d7b329fdc6dbfc18b552cf8f924f142d4a |
| System | 13 |
| File | 13_interface/0x42f361_TerritorySquaresBuildingTypeAndRaceRefresh.md |
| Status | written |
| Build order | 0 |
| Tracker | 1006 |
| Rules |  |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory + 0x140 + 32 x square (square records, 36): square + 0x3 (u8 marks, bit 0x80 the top-right square of a 2 x 2 building), + 0x14 (ptr building record), + 0xb4 (ptr building record of square + 5, the building's own square); building + 0x4 (i8 building type), + 0x6 (u8 race byte); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4) |
| Writes | square + 0x18 (u8 battle copy: building type; 0 for a square with no building), + 0x19 (u8 race byte of the building; the same byte 0x441fd2 writes as the remembered race) |
| Random | none |
| Calls | none |
| Called by | 0x42f3cd TerritoryMainBattleSetUpAndRun; 0x442da8 TerritorySquaresBuildingTypeAndRaceRefreshAll |
| Data | buildings.csv |
| Tests | T3-0x42f361-01 |

## What it does

For each of the territory's 36 squares in order: a square holding a one-square building gets that building's type in + 0x18 and its race byte in + 0x19; an empty square marked 0x80 in + 0x3 (the top-right square of a 2 x 2 building) gets the type and race byte of the building of square + 5; any other empty square gets + 0x18 = 0. The own square of a 2 x 2 building, and + 0x19 of an empty unmarked square, are left as they were.

## How it is used

Called for every territory record from 0 to the territory count (0x442da8, from the main routine) and for the battle territory before a land battle opens (0x42f3cd).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi               ; 0x42f361-0x42f365
ptr territory = argument 1     # territory record             ; 0x42f366
i32 square_number = 0                                          ; 0x42f369
while square_number < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42f3c2-0x42f3c5
    ptr square = territory + 0x140 + square_number * 32     # 32-byte square records from territory + 0x140 (shift left 5) ; 0x42f36b-0x42f372
    if u32[square + 0x14] != 0     # square + 0x14: ptr building record ; 0x42f377-0x42f37b
        ptr building = u32[square + 0x14]                      ; 0x42f37d
        i32 size = sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40])     # building table byte 9 size of the building's type ; 0x42f380-0x42f387
        if size - 1 == 0     # one square: a 2 x 2 building's own square is left as it was ; 0x42f38f-0x42f390
            ptr building_again = u32[square + 0x14]            ; 0x42f392
            u8[square + 0x18] = u8[building_again + 0x4]     # battle copy: building type ; 0x42f395-0x42f398
            u8[square + 0x19] = u8[building_again + 0x6]     # race byte of the building; then on to the next square ; 0x42f39b-0x42f3a1
        end
    else
        if (u8[square + 0x3] & 0x80) != 0     # the top-right square of a 2 x 2 building ; 0x42f3a3-0x42f3a7
            ptr anchor_building = u32[square + 0xb4]     # building pointer of square + 5, the building's own square (0xa0 + 0x14) ; 0x42f3a9
            u8[square + 0x18] = u8[anchor_building + 0x4]     # battle copy: building type ; 0x42f3af-0x42f3b2
            u8[square + 0x19] = u8[anchor_building + 0x6]     # race byte of the building; then on to the next square ; 0x42f3b5-0x42f3bb
        else
            u8[square + 0x18] = 0     # no building: type 0; + 0x19 is left as it was ; 0x42f3bd
        end
    end
    square_number = square_number + 1                          ; 0x42f3c1
end
frame pop esi; pop ebx; pop ebp; ret 4                         ; 0x42f3c7-0x42f3ca
```
