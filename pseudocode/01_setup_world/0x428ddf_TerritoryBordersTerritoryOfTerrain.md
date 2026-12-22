# 0x428ddf TerritoryBordersTerritoryOfTerrain
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428ddf |
| Name | TerritoryBordersTerritoryOfTerrain |
| Range | 0x428ddf-0x428e44 101 sha256:036b41bca6f77432ef81e90215b4a731c0f1c3deb1676010ee1c30f5e6b37102 |
| System | 1 |
| File | 01_setup_world/0x428ddf_TerritoryBordersTerritoryOfTerrain.md |
| Status | written |
| Build order | 0 |
| Tracker | 921 |
| Rules | F29.1 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); terrain:i32@[ebp+0xc] (terrain 0 ocean, 1 plains, 2 forest, 3 swamp, 4 mountains) |
| Returns | i32@eax 1 when a neighbor in use, not flagged unused, has that terrain; else 0 |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n; the address is used as a number); territory+0x5c0:i16 neighbor bits (7 values, bit b of value w = territory 16 w + b); neighbor+0x7e:u8 world cell count (0 = not in use); neighbor+0x21:i8 terrain; neighbor+0x1d:u8 flags (bit 0, flag 0x100 of the 32-bit flags at + 0x1c: unused) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x413583 ComputerPlayerMinisterBuildingSiteFind; 0x4188f5 GovernmentMinisterCoastalTerritoryWithoutShipyardFind; 0x428eba AutomaticBuildingSiteFind; 0x428f5b BuildingPlacementCheck; 0x45cb34 LandingBestScoringTerritory |
| Data | none |
| Tests |  |

## What it does

Tells whether a territory borders a territory of a given terrain: it goes through the neighbor bits (+0x5c0, 7 values of 16 bits, a 16-bit value's remaining bits stop when it shifts down to 0) and returns 1 at the first neighbor that is in use (+0x7e not 0), has that terrain (+0x21) and is not flagged unused (+0x1d bit 0); else 0.

## How it is used

With terrain 0 it is the coast test for family 7 (Shipyards and Hydroports) in the placement check 0x428f5b, the automatic placement 0x428eba and the computer players' site finder 0x413583, and a sea-border test in 0x4188f5; 0x45cb34 calls it for terrains 0, 4, 3 and 2 and adds 10, 5, 4 and 3 to a territory score.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x428ddf-0x428de3
i32 word_number = 0                                              ; 0x428de4
while word_number < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x428e37-0x428e3a
    ptr territory = argument 1                                   ; 0x428de6
    i16 bits = i16[territory + word_number * 2 + 0x5c0]     # neighbor bits, 16-bit value word_number (bit b = territory 16 x word_number + b) ; 0x428de9
    i32 bit_number = 0                                           ; 0x428df1
    while bits != 0 and bit_number < 16 (signed)     # jumps to this test first ; 0x428df3, 0x428e2c-0x428e34
        if (bits & 1) != 0                                       ; 0x428df5-0x428df7
            ptr neighbor = 0x4f241e + (word_number * 16 + bit_number) * 0x6ce     # territory records, 0x6ce bytes each ; 0x428df9-0x428e06
            if u8[neighbor + 0x7e] != 0 and sx8(i8[neighbor + 0x21]) == argument 2 and (u8[neighbor + 0x1d] & 1) == 0     # in use, terrain is the one asked for, not flagged unused ; 0x428e0c-0x428e1f
                return 1     # jumps to the frame exit           ; 0x428e21-0x428e26
            end
        end
        bit_number = bit_number + 1                              ; 0x428e28
        bits = trunc16(bits >> 1)     # 16-bit, signed, rounds toward minus infinity ; 0x428e29
    end
    word_number = word_number + 1                                ; 0x428e36
end
return 0                                                         ; 0x428e3c
frame pop esi; pop ebx; pop ebp; ret 8     # returns eax         ; 0x428e3e-0x428e41
```
