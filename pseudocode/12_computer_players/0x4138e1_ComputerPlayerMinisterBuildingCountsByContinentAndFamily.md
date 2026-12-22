# 0x4138e1 ComputerPlayerMinisterBuildingCountsByContinentAndFamily
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4138e1 |
| Name | ComputerPlayerMinisterBuildingCountsByContinentAndFamily |
| Range | 0x4138e1-0x413a44 355 sha256:cbfd499c26df2f2a6875695bb6831eb42bdc9fbceb947bccd088d34ead230a0c |
| System | 12 |
| File | 12_computer_players/0x4138e1_ComputerPlayerMinisterBuildingCountsByContinentAndFamily.md |
| Status | written |
| Build order | 0 |
| Tracker | 497 |
| Rules | F33.2; F33.10 (.303941); F33.15 (.322256) |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); minister:i32@[ebp+0xc] (minister number: 0 Defense, 1 War, 2 Government, 3 Commerce, 4 Technology, 5 Labor; callers pass 1 or 4); counts:ptr@[ebp+0x10] (0x7bc-byte buffer: 33 rows of 15 u32 counts by family, rows 0 to 31 continents, row 32 the whole colony) |
| Returns | none |
| Reads | 0x521e3e-0x56545e building records (1,000 of 0x114 bytes): + 0x5 (i8 family), + 0x8 (i16 territory number), + 0xe (i8 owning minister); 0x4f241e territory records (0x6ce bytes each): + 0x20 (i8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x22 (i8 continent number), + 0x5c0 (7 i16 values of neighbor bits, bit b of value w = territory 16 w + b), + 0x5d0 (u32 continents next to the territory), + 0x5d4 (u32 continents next to those); 0x4b5208:u16 ocean-neighbor values (read for the or); 0x56545e:end of the building records (the address is used as a number, the loop end) |
| Writes | counts + 60 x continent + 4 x family (u32 count of that continent), counts + 0x780 + 4 x family (u32 whole-colony count), all 0x7bc bytes cleared first; 0x4b5208-0x4b5216:u16 7 values of ocean territories next to a counted Shipyard or Hydroport of the minister (bit b of 16-bit value w = territory 16 w + b), cleared first |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x41893e GovernmentMinisterScore; 0x4199cb TechnologyMinisterResearchBuildingWanted; 0x41b97b WarMinisterScore; 0x41ba63 WarMinisterOrders |
| Data | buildings.csv; computer_players.json#tables.ministers |
| Tests |  |

## What it does

Clears the count buffer and the 7 ocean-neighbor 16-bit values 0x4b5208, then counts every building record owned by the given minister (+0xe) in a territory the player owns, by family: in the row of the territory's continent (+0x22) and in the whole-colony row 32 at +0x780. A Shipyard or Hydroport (family 7) is counted instead in the row of every continent whose bit is set in the territory's +0x5d0 or +0x5d4 masks, plus row 32, and its territory's ocean neighbors (+0x5c0 bits whose territory has terrain 0) are marked in 0x4b5208.

## How it is used

Callers pass minister 4 (Technology: 0x41893e, research buildings 0x4199cb) or 1 (War: score 0x41b97b, orders 0x41ba63); the War orders count is the one 0x4b5208 holds when the stack-limit upkeep 0x41c995 reads it (F33.15).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x4138e1-0x4138e7
call 0x45f34c(counts, 0, 0x7bc)     # memset: clear 33 rows of 15 counts (rows 0 to 31 continents, row 32 the whole colony) ; 0x4138e8-0x4138f7
call 0x45f34c(0x4b5208, 0, 0xe)     # memset: clear the 7 16-bit values of ocean territories next to a counted Shipyard or Hydroport ; 0x4138fa-0x413908
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes ; 0x41390b
while building < 0x56545e (unsigned)     # tested before each pass (jumps to the test first); 0x56545e is the end of the building records ; 0x413910, 0x413a30-0x413a36
{
    if building != 0 and sx8(i8[building + 0xe]) == minister     # the test of building is never false ; 0x413915-0x413924
    {
        ptr territory = 0x4f241e + sx16(i16[building + 0x8]) * 0x6ce     # territory record (signed product, lower 32 bits kept) ; 0x41392a-0x41393a
        if sx8(i8[territory + 0x20]) == player     # territory owner ; 0x41393d-0x413947
        {
            if sx8(i8[building + 0x5]) == 7     # family 7: Shipyard or Hydroport ; 0x41394d-0x413954
            {
                i32 continent = 0                            ; 0x41395a
                while continent < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x413999-0x41399c
                {
                    if (1 << continent) & u32[territory + 0x5d4] != 0 or (1 << continent) & u32[territory + 0x5d0] != 0     # continent bits of the territory record ; 0x41395c-0x413982
                        u32[counts + continent * 60 + sx8(i8[building + 0x5]) * 4] += 1     # that continent's row, family 7 ; 0x413984-0x413995
                    end
                    continent = continent + 1                ; 0x413998
                }
                i32 word = 0                                 ; 0x41399e
                while word < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4139ec-0x4139ef
                {
                    i16 bits = i16[territory + 0x5c0 + word * 2]     # neighbor bits: bit b of 16-bit value w = territory 16 w + b ; 0x4139a0-0x4139a3
                    i32 bit = 0                              ; 0x4139ab
                    while bits != 0 and bit < 16 (signed)     # tested before each pass (jumps to the test first) ; 0x4139ad, 0x4139e1-0x4139e9
                    {
                        if (bits & 1) != 0 and u8[0x4f241e + (word * 16 + bit) * 0x6ce + 0x21] == 0     # a neighbor whose terrain is ocean (0) ; 0x4139af-0x4139ca
                            u16[0x4b5208 + word * 2] = u16[0x4b5208 + word * 2] | trunc16(1 << bit)     # mark the ocean neighbor ; 0x4139cc-0x4139d5
                        end
                        bit = bit + 1                        ; 0x4139dd
                        bits = bits >> 1 (16-bit, signed, rounds toward minus infinity) ; 0x4139de
                    }
                    word = word + 1                          ; 0x4139eb
                }
                u32[counts + 0x780 + sx8(i8[building + 0x5]) * 4] += 1     # whole-colony row 32 ; 0x4139f1-0x4139f8
                skip the else block (jump to the next building)            ; 0x4139ff
            }
            else
            {
                u32[counts + sx8(i8[territory + 0x22]) * 60 + sx8(i8[building + 0x5]) * 4] += 1     # the row of the territory's continent ; 0x413a01-0x413a19
                u32[counts + 0x780 + sx8(i8[building + 0x5]) * 4] += 1     # whole-colony row 32 ; 0x413a1c-0x413a23
            }
        }
    }
    building = building + 0x114                              ; 0x413a2a
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0xc   ; 0x413a3c-0x413a41
```
