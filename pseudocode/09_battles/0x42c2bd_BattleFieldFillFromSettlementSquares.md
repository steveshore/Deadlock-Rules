# 0x42c2bd BattleFieldFillFromSettlementSquares
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42c2bd |
| Name | BattleFieldFillFromSettlementSquares |
| Range | 0x42c2bd-0x42c62a 877 sha256:c227456f0c65cf8006108885e318b8b297830fedf1df17d48eb251647cb6fd68 |
| System | 9 |
| File | 09_battles/0x42c2bd_BattleFieldFillFromSettlementSquares.md |
| Status | written |
| Build order | 0 |
| Tracker | 973 |
| Rules | F20.1 |
| Arguments | stdcall ret 4; squares:ptr@[ebp+8] (the territory's 36 square records, territory + 0x140, 32 bytes each: + 2 i16 type, + 0x10 i8 road links) |
| Returns | none |
| Reads | 0x478f44:u32 watched battle replay flag (1 while a battle is replayed); 0x4d10c4:ptr current battle record; battle record + 0x10 (u16 road links of squares 0 to 35, the word of square s at + 0x10 + 2 x s); squares + 32 x square + 2:i16 square type (0xfff water); squares + 32 x square + 0x10:i8 road links; 0x4d10cc:u8 battle field cells (read back by each OR) |
| Writes | 0x4d10cc-0x4d12b2 battle field, 27 columns x 18 rows of 1 byte (the address is also used as a number): all 0, then rows 0 to 17, columns 0 to 17 get the square type in the high nibble and road bit 0x4; 0x4d12b2-0x4d1498 second battle field layer, 27 x 18 bytes (the address is also used as a number): all 0; battle record (0x4d10c4) + 0x10 (i16 road links of squares 0 to 35, the word of square s at + 0x10 + 2 x s, only when 0x478f44 is 0) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x42ee56 BattleRecordOpenAndPrepareField; 0x42f7fc BattleReplayFieldAndUnitsReset |
| Data | none |
| Tests | T3-0x42c2bd-01 |

## What it does

Clears the battle field 0x4d10cc and its second layer 0x4d12b2 (27 x 18 bytes each), then fills the settlement part (rows and columns 0 to 17) from the territory's 36 squares: square s covers rows 3 x (s / 6) to +2 and columns 3 x (s mod 6) to +2, and each of its 9 cells gets the square's type (water 0xfff gives 6, else the low 4 bits) shifted into the high nibble. Outside a replay it first copies each square's road-links byte into the battle record (+ 0x10 + 2 x s), then marks road cells (bit 0x4) along the square's first row and first column from that stored value: the corner for any value but 0, 2 and 4; the two cells below for bit 0x4, the one below for 1; the two cells right for bit 0x2, the one right for 8.

## How it is used

Battle setup 0x42ee56 calls it for a land battle with the defending territory's squares (territory + 0x140); the replay reset 0x42f7fc calls it for a land battle record, when 0x478f44 is 1, so the road links already stored in the record are used.

## Pseudocode

```
// argument 1 (ptr squares) = the territory's 36 square records (territory + 0x140, 32 bytes each)
frame push ebp; mov ebp, esp; add esp, -0xa4; push ebx, esi   ; 0x42c2bd-0x42c2c7
call 0x45f34c(0x4d10cc, 0, 0x1e6)     # memset: battle field 0x4d10cc, 27 x 18 cells, to 0; cdecl ; 0x42c2c8-0x42c2d9
call 0x45f34c(0x4d12b2, 0, 0x1e6)     # memset: second layer 0x4d12b2, 27 x 18 cells, to 0; cdecl ; 0x42c2dc-0x42c2ed
i32 square_number = 0     # local_0x4                            ; 0x42c2f0-0x42c2f2
while square_number < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42c618-0x42c61c
{
    i32 column = 3 * (square_number mod 6)     # idiv, remainder kept (square_number is 0 to 35, never negative) ; 0x42c2f5-0x42c300
    i32 row = 3 * (square_number / 6)     # idiv, quotient kept, rounds toward zero ; 0x42c303-0x42c30e
    i32 square_type = sx16(i16[argument 1 + square_number * 32 + 2])     # square record + 2: type ; 0x42c311-0x42c31a
    if square_type == 0xfff     # water square                   ; 0x42c31f-0x42c325
        square_type = 6                                          ; 0x42c327-0x42c32c
    else
        square_type = square_type & 0xf                          ; 0x42c32e-0x42c330
    end
    # square_type is kept in local_0x8 (and copies); each cell of the square's 3 x 3 block gets trunc8(square_type << 4) in its high nibble
    u8[0x4d10cc + 27 * row + column] = u8[0x4d10cc + 27 * row + column] | trunc8(square_type << 4)     # battle field cell (row, column) ; 0x42c333-0x42c35a
    u8[0x4d10cc + 27 * row + column + 1] = u8[0x4d10cc + 27 * row + column + 1] | trunc8(square_type << 4) ; 0x42c35c-0x42c384
    u8[0x4d10cc + 27 * row + column + 2] = u8[0x4d10cc + 27 * row + column + 2] | trunc8(square_type << 4) ; 0x42c386-0x42c3ae
    u8[0x4d10cc + 27 * (row + 1) + column] = u8[0x4d10cc + 27 * (row + 1) + column] | trunc8(square_type << 4) ; 0x42c3b0-0x42c3d8
    u8[0x4d10cc + 27 * (row + 1) + column + 1] = u8[0x4d10cc + 27 * (row + 1) + column + 1] | trunc8(square_type << 4) ; 0x42c3da-0x42c405
    u8[0x4d10cc + 27 * (row + 1) + column + 2] = u8[0x4d10cc + 27 * (row + 1) + column + 2] | trunc8(square_type << 4) ; 0x42c407-0x42c432
    u8[0x4d10cc + 27 * (row + 2) + column] = u8[0x4d10cc + 27 * (row + 2) + column] | trunc8(square_type << 4) ; 0x42c434-0x42c45c
    u8[0x4d10cc + 27 * (row + 2) + column + 1] = u8[0x4d10cc + 27 * (row + 2) + column + 1] | trunc8(square_type << 4) ; 0x42c45e-0x42c489
    u8[0x4d10cc + 27 * (row + 2) + column + 2] = u8[0x4d10cc + 27 * (row + 2) + column + 2] | trunc8(square_type << 4) ; 0x42c48b-0x42c4b0
    if u32[0x478f44] == 0     # watched battle replay flag: not a replay ; 0x42c4b2-0x42c4b9
        i16[u32[0x4d10c4] + 0x10 + square_number * 2] = trunc16(sx8(i8[argument 1 + square_number * 32 + 0x10]))     # battle record + 0x10 + 2 x square: the square's road links (square record + 0x10, a signed byte) ; 0x42c4bb-0x42c4d2
    end
    u16 road_links = u16[u32[0x4d10c4] + 0x10 + square_number * 2]     # from the battle record, so a replay uses the stored value ; 0x42c4d7-0x42c4e0
    if road_links != 0 and road_links != 2 and road_links != 4     # 16-bit compares ; 0x42c4e5-0x42c4f4
        u8[0x4d10cc + 27 * row + column] = u8[0x4d10cc + 27 * row + column] | 4     # road: corner cell ; 0x42c4f6-0x42c50e
    end
    if (trunc8(road_links) & 4) != 0                             ; 0x42c512-0x42c515
        u8[0x4d10cc + 27 * (row + 1) + column] = u8[0x4d10cc + 27 * (row + 1) + column] | 4     # road: cell below the corner ; 0x42c517-0x42c532
        u8[0x4d10cc + 27 * (row + 2) + column] = u8[0x4d10cc + 27 * (row + 2) + column] | 4     # road: second cell below ; 0x42c536-0x42c557
    end
    if road_links == 1                                           ; 0x42c55b-0x42c55f
        u8[0x4d10cc + 27 * (row + 1) + column] = u8[0x4d10cc + 27 * (row + 1) + column] | 4     # road: cell below the corner ; 0x42c561-0x42c588
    end
    if (trunc8(road_links) & 2) != 0                             ; 0x42c58c-0x42c58f
        u8[0x4d10cc + 27 * row + column + 1] = u8[0x4d10cc + 27 * row + column + 1] | 4     # road: cell right of the corner ; 0x42c591-0x42c5b8
        u8[0x4d10cc + 27 * row + column + 2] = u8[0x4d10cc + 27 * row + column + 2] | 4     # road: second cell right ; 0x42c5bc-0x42c5e3
    end
    if road_links == 8                                           ; 0x42c5e7-0x42c5eb
        u8[0x4d10cc + 27 * row + column + 1] = u8[0x4d10cc + 27 * row + column + 1] | 4     # road: cell right of the corner ; 0x42c5ed-0x42c611
    end
    square_number = square_number + 1                            ; 0x42c615
}
frame pop esi, ebx; mov esp, ebp; pop ebp; ret 4                 ; 0x42c622-0x42c627
```
