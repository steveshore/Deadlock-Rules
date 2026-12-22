# 0x43c64d SquareValuesOfAllTerritoriesSetUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c64d |
| Name | SquareValuesOfAllTerritoriesSetUp |
| Range | 0x43c64d-0x43c89c 591 sha256:7e298d451b5e5fbc08e395795eae961e7779de5d4fa324134d5557b0a4f2c861 |
| System | 3 |
| File | 03_territories/0x43c64d_SquareValuesOfAllTerritoriesSetUp.md |
| Status | written |
| Build order | 3 |
| Tracker | 1297 |
| Rules | Formulas 1 (.47299); Formulas 3 (.50561) |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n; records 0 to 111); 0x4dd87c:ptr color map buffer (world picture pixels; only tested for 0 here); 0x47f274:u16 food base by terrain (low 16 bits of a 32-bit entry; 5 entries, 20 bytes, per terrain 0 to 4); 0x47f278:u16 wood base by terrain (same rows); 0x47f27c:u16 energy base by terrain (same rows); 0x47f280:u16 iron base by terrain (same rows); 0x47f284:u16 endurium base by terrain (same rows); territory+0x7e:u8 world cell count; territory+0x1d:u8 flags (bit 0: flag 0x100 of the 32-bit flags at + 0x1c, unusable slot); territory+0x21:i8 terrain (0 ocean, 1 to 4 land); counts (local, 8 32-bit counts by square kind, filled by 0x43c39e) |
| Writes | 0x4dd7f0:u32 Native Shrine count (set to 0); territory+0x5cf:u8 usable-square count (result of 0x43c563); territory+0x1c:u32 flags, bit 0x100 unusable slot (set on every record skipped); square+6:u16 energy value, +8:u16 food value, +0xa:u16 wood value, +0xc:u16 iron value, +0xe:u16 endurium value (squares at territory + 0x140, 32 bytes each, square = row x 6 + column) |
| Random | none |
| Calls | 0x43c563 TerritorySquareKindsAndBonusesRoll; 0x43c2f7 WorldPictureSeaUnderGridToLand; 0x45f34c; 0x43c39e NeighborSquareKindsCount |
| Called by | 0x439737 WorldBuild |
| Data | none |
| Tests |  |

## What it does

Sets up the squares of every territory at new-game setup (Formulas 1, Formulas 3): zeroes the Native Shrine count; for each territory record 0 to 111 whose number is at most the territory count, that has world cells, while the color map buffer exists, and that is not already marked unusable, a land territory is rolled once by 0x43c563, and when that roll gives fewer than 8 squares with at most 10 sea pixels its sea pixels become land (0x43c2f7); then every such territory, land or ocean, is rolled again by 0x43c563 and the result stored as the usable-square count (+0x5cf). Each of its 36 squares then gets its five values: the terrain's base plus, for each of the 10 counts of the 3 x 3 block around it (0x43c39e, the square itself twice), the amount for that kind (Formulas 1 table); each product is a 32-bit signed product and the sum is kept to 16 bits. Every other record gets flag 0x100 (unusable slot) at +0x1c.

## How it is used

Draw order (all draws are made by 0x43c563 through RandomBelowLimit 0x440678, the second generator; this routine and 0x43c2f7, 0x43c39e draw none): territories in record order 0 to the territory count; for a land territory two rolls of 0x43c563 (the first one's results are overwritten by the second), for an ocean territory one. Each roll goes through squares 0 to 35 in order (square = row x 6 + column) and per square draws: nothing when more than 10 of its 25 pixels are sea (kind 0xfff); else RandomBelowLimit(10) 'SBld' for the kind, then, when the kind is not 0xfff, RandomBelowLimit(16) 'SBld2' for the bonus. So a square draws 0, 1 or 2 numbers; an ocean territory's squares with at most 10 sea pixels draw 'SBld' only, since every slot of the ocean row is 0xfff.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x43c64d-0x43c655
ptr counts = address of local_0x28     # 8 32-bit counts by square kind: 0 Clear, 1 Rough, 2 Lightly wooded, 3 Densely wooded, 4 Rocky, 5 Worthless, 6 unusable (water), 7 off the grid (edge) ; 0x43c656
u32[0x4dd7f0] = 0     # Native Shrine count                     ; 0x43c659-0x43c65b
i32 territory_number = 0     # local_0x4                         ; 0x43c660-0x43c662
while territory_number < 112 (signed)     # tested at the end of each pass; the first pass always runs; records 0 to 111 ; 0x43c88b-0x43c88f
{
    ptr territory = 0x4f241e + territory_number * 0x6ce     # territory record; product signed, lower 32 bits kept ; 0x43c665-0x43c66c
    if sx16(i16[0x47fb68]) >= territory_number (signed) and u8[territory + 0x7e] != 0 and u32[0x4dd87c] != 0 and (u8[territory + 0x1d] & 1) == 0     # number up to the territory count, has world cells, world picture buffer made, not marked unusable ; 0x43c672-0x43c69d
    {
        if u8[territory + 0x21] != 0     # land (terrain 0 is ocean) ; 0x43c6a3-0x43c6a7
        {
            i8 rolled = call 0x43c563(territory)     # first roll of the 36 squares (draws, see What it does); returns the count of squares with at most 10 sea pixels ; 0x43c6a9-0x43c6aa
            u8[territory + 0x5cf] = rolled     # usable-square count ; 0x43c6af
            if sx8(rolled) < 8 (signed)                          ; 0x43c6b5-0x43c6bb
            {
                call 0x43c2f7(territory)     # every sea pixel under the 6 x 6 grid becomes land; no draws ; 0x43c6bd-0x43c6be
            }
        }
        u8[territory + 0x5cf] = call 0x43c563(territory)     # second roll, for every territory here, land with 8 or more rolled squares included; replaces the first roll's kinds and bonuses ; 0x43c6c3-0x43c6c9
        i32 square_number = 0     # local_0x8                    ; 0x43c6cf-0x43c6d1
        while square_number < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43c875-0x43c879
        {
            ptr square = territory + 0x140 + square_number * 32     # square record (32 bytes each) ; 0x43c6d4-0x43c6dc
            call 0x45f34c(counts, 0, 32)     # memset: the 8 counts to 0; cdecl ; 0x43c6e2-0x43c6ec
            NeighborSquareKindsCount 0x43c39e(territory, square_number % 6, square_number / 6, counts)     # column, row: signed division by 6, remainder and quotient; 10 counts in all ; 0x43c6ef-0x43c709
            i32 terrain = sx8(i8[territory + 0x21])     # 0 ocean, 1 to 4; bases are 5 32-bit entries (20 bytes) per terrain, the low 16 bits read ; 0x43c70e
            u16[square + 8] = trunc16(u16[0x47f274 + terrain * 20] + i32[counts + 0] * 250 + i32[counts + 8] * 150 + i32[counts + 0xc] * 100 + i32[counts + 4] * 50 + i32[counts + 0x10] * 50 + i32[counts + 0x18] * 300 + i32[counts + 0x1c] * 150)     # food: base + Clear 250, Lightly wooded 150, Densely wooded 100, Rough 50, Rocky 50, water 300, edge 150; products signed, lower 32 bits kept; each addition 16-bit, wrapping ; 0x43c712-0x43c759
            u16[square + 0xa] = trunc16(u16[0x47f278 + terrain * 20] + i32[counts + 0] * 50 + i32[counts + 8] * 250 + i32[counts + 0xc] * 300 + i32[counts + 4] * 25 + i32[counts + 0x10] * 25 + i32[counts + 0x1c] * 150)     # wood: base + Clear 50, Lightly wooded 250, Densely wooded 300, Rough 25, Rocky 25, edge 150 ; 0x43c75d-0x43c7a4
            u16[square + 6] = trunc16(u16[0x47f27c + terrain * 20] + i32[counts + 0] * 75 + i32[counts + 8] * 100 + i32[counts + 0xc] * 150 + i32[counts + 4] * 300 + i32[counts + 0x10] * 50 + i32[counts + 0x18] * 25 + i32[counts + 0x1c] * 75)     # energy: base + Clear 75, Lightly wooded 100, Densely wooded 150, Rough 300, Rocky 50, water 25, edge 75 ; 0x43c7a8-0x43c7ee
            u16[square + 0xc] = trunc16(u16[0x47f280 + terrain * 20] + i32[counts + 0] * 50 + i32[counts + 8] * 75 + i32[counts + 0xc] * 100 + i32[counts + 4] * 100 + i32[counts + 0x10] * 300 + i32[counts + 0x1c] * 150)     # iron: base + Clear 50, Lightly wooded 75, Densely wooded 100, Rough 100, Rocky 300, edge 150 ; 0x43c7f2-0x43c82c
            u16[square + 0xe] = trunc16(u16[0x47f284 + terrain * 20] + i32[counts + 0] * 25 + i32[counts + 8] * 75 + i32[counts + 0xc] * 125 + i32[counts + 4] * 50 + i32[counts + 0x10] * 100 + i32[counts + 0x1c] * 25)     # endurium: base + Clear 25, Lightly wooded 75, Densely wooded 125, Rough 50, Rocky 100, edge 25 ; 0x43c830-0x43c86e
            # kind 5 (Worthless) adds nothing to any value
            square_number = square_number + 1     # local_0x8        ; 0x43c872
        }
    }
    else     # reached by the tests' jumps; the used branch jumps over it at 0x43c87f ; 0x43c87f
    {
        u32[territory + 0x1c] = u32[territory + 0x1c] | 0x100     # flags: unusable slot ; 0x43c881
    }
    territory_number = territory_number + 1     # local_0x4      ; 0x43c888
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     ; 0x43c895-0x43c89b
```
