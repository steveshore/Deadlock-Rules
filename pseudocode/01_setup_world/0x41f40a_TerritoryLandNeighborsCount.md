# 0x41f40a TerritoryLandNeighborsCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f40a |
| Name | TerritoryLandNeighborsCount |
| Range | 0x41f40a-0x41f462 88 sha256:ee4d6a8b0734aec62724774ffc77e1a2450150a46f1f4f8cc36f23b919fe6dc6 |
| System | 1 |
| File | 01_setup_world/0x41f40a_TerritoryLandNeighborsCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 702 |
| Rules | F29.1 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the number of the territory's neighbors whose terrain is not ocean |
| Reads | territory + 0x5c0:i16 neighbor bit masks (7 values, neighbor number = value x 16 + bit); 0x4f241e:ptr territory records, 0x6ce bytes each: neighbor + 0x21 (u8 terrain, 0 ocean) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x45cb34 LandingBestScoringTerritory; 0x45cda6 LandingTerritoryHoverText |
| Data | none |
| Tests |  |

## What it does

Walks the territory's 7 neighbor mask 16-bit values (+0x5c0), bit by bit from bit 0 and stopping a value early once no set bit is left, and counts each neighbor (territory number 16-bit value x 16 + bit) whose terrain byte +0x21 is not 0 (not ocean).

## How it is used

A term of the computer landing score (F29.1 .228350, 'neighbouring land territories'; 0x45cb34) and shown on the landing screen (0x45cda6).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx                 ; 0x41f40a-0x41f40e
i32 land_neighbors = 0     # local [ebp-4]                      ; 0x41f40f-0x41f411
i32 word_index = 0                                               ; 0x41f414
while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f454-0x41f457
    ptr territory = argument 1                                   ; 0x41f416
    i16 bits = i16[territory + 0x5c0 + word_index * 2]     # neighbor bit mask 16-bit value ; 0x41f419
    i32 bit = 0                                                  ; 0x41f421
    while bits != 0 and bit < 16 (signed)     # tested before each pass ; 0x41f423, 0x41f449-0x41f451
        if (bits & 1) != 0                                       ; 0x41f425-0x41f427
            ptr neighbor = 0x4f241e + (word_index * 16 + bit) * 0x6ce     # territory record of neighbor number word_index x 16 + bit; signed product, lower 32 bits kept ; 0x41f429-0x41f436
            if u8[neighbor + 0x21] != 0, land_neighbors = land_neighbors + 1     # terrain not ocean ; 0x41f43c-0x41f442
        end
        bits = trunc16(bits >> 1)     # sar: signed, the sign bit is copied; only bits 0 to 15 of the first value are ever tested ; 0x41f445
        bit = bit + 1                                            ; 0x41f448
    end
    word_index = word_index + 1                                  ; 0x41f453
end
return land_neighbors                                           ; 0x41f459
frame pop ebx; pop ecx; pop ebp; ret 4                           ; 0x41f45c-0x41f45f
```
