# 0x41f30c ComputerPlayerTerritoryNeighborRivalFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f30c |
| Name | ComputerPlayerTerritoryNeighborRivalFind |
| Range | 0x41f30c-0x41f376 106 sha256:23e24273a64bb5fdb93dbbe62c393b8f696d3cceec2bf44093169333c19bdf1c |
| System | 12 |
| File | 12_computer_players/0x41f30c_ComputerPlayerTerritoryNeighborRivalFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 699 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); territory:ptr@[ebp+0xc] (territory record) |
| Returns | i32@eax the owner (0 to 6) of the first neighboring territory owned by another player that the player has seen, or -1 when there is none |
| Reads | territory+0x5c0:i16 7 x 16-bit neighbor bits (bit b of value w = territory 16 x w + b); 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); neighbor+0x20:i8 owner (-1 none); neighbor+0x66:u8 seen level of each player, indexed by player |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose |
| Data | none |
| Tests | T3-0x41f30c-01 |

## What it does

Goes through the territory's neighbors in order (16-bit values 0 to 6 of + 0x5c0, bits from low to high, a 16-bit value stopping once its remaining bits are 0) and returns the owner of the first one that has an owner other than the player and that the player has seen (+ 0x66 + player not 0); else -1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x41f30c-0x41f310
i32 word_index = 0                                               ; 0x41f311
while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f368-0x41f36b
    ptr territory = argument 2                                   ; 0x41f313
    i16 bits = i16[territory + 0x5c0 + word_index * 2]     # neighbor bits: bit b = territory 16 x word_index + b ; 0x41f316
    i32 bit_index = 0                                            ; 0x41f31e
    while bits != 0 and bit_index < 16 (signed)     # tested at 0x41f35d, entered there ; 0x41f320, 0x41f35d-0x41f365
        if (bits & 1) != 0                                       ; 0x41f322-0x41f324
            ptr neighbor = 0x4f241e + ((word_index << 4) + bit_index) * 0x6ce     # territory records, 0x6ce bytes each ; 0x41f326-0x41f333
            if sx8(i8[neighbor + 0x20]) != -1     # owned (inc, then zero test) ; 0x41f339-0x41f33e
                if sx8(i8[neighbor + 0x20]) != argument 1     # owned by another player ; 0x41f340-0x41f347
                    i32 player = argument 1                      ; 0x41f349
                    if u8[neighbor + 0x66 + player] != 0     # the player has seen it ; 0x41f34c-0x41f351
                        return sx8(i8[neighbor + 0x20])     # its owner; jumps to the frame exit ; 0x41f353-0x41f357
                    end
                end
            end
        end
        bit_index = bit_index + 1                                ; 0x41f359
        bits = trunc16(bits >> 1)     # 16-bit sar: signed, rounds toward minus infinity ; 0x41f35a
    end
    word_index = word_index + 1                                  ; 0x41f367
end
return -1                                                        ; 0x41f36d
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x41f370-0x41f373
```
