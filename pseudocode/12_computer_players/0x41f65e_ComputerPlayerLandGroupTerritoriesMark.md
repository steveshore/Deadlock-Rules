# 0x41f65e ComputerPlayerLandGroupTerritoriesMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f65e |
| Name | ComputerPlayerLandGroupTerritoriesMark |
| Range | 0x41f65e-0x41f6e7 137 sha256:196b15d9463765eb476e46548dd62531aa7f6b25953a9e78be7c5b75d5beb852 |
| System | 12 |
| File | 12_computer_players/0x41f65e_ComputerPlayerLandGroupTerritoriesMark.md |
| Status | written |
| Build order | 0 |
| Tracker | 706 |
| Rules | F33.10 (.314877) |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); player:i32@[ebp+0xc] (player number 0 to 6, picks the search mark bit 0x1000 << player) |
| Returns | none |
| Reads | territory+0x5c0:i16 7 x 16-bit neighbor bits (bit b of value w = territory 16 x w + b); 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); territory+0x1c:u32 flags (bit 0x1000 << player the search mark); territory+0x1d:u8 bit 0 the unusable flag (flag 0x100 of + 0x1c); territory+0x21:u8 terrain (0 ocean); territory+0x20:u8 owner |
| Writes | territory+0x1c:u32 flags, bit 0x1000 << player set in this territory and in every territory reached |
| Random | none |
| Calls | 0x41f65e ComputerPlayerLandGroupTerritoriesMark |
| Called by | 0x41f65e ComputerPlayerLandGroupTerritoriesMark; 0x41f6e7 ComputerPlayerLandGroupsNumber |
| Data | none |
| Tests |  |

## What it does

Marks the territory with the search bit 0x1000 << player (+ 0x1c), then calls itself for each neighbor that is not yet marked, is usable (+ 0x1d bit 0 clear), is land (+ 0x21 not 0) and has the same owner (+ 0x20), so every territory connected to it by land of the same owner ends up marked. The neighbors are taken in order: 16-bit values 0 to 6 of + 0x5c0, bits from low to high.

## How it is used

The land groups step 0x41f6e7 (0x41f763) clears the mark in all territories (0x4350f5), calls it on a group's first territory, and then gives every marked territory the group number (+ 0x5d8; spec F33.10 .314877).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41f65e-0x41f663
i32 player = argument 2     # player number 0 to 6: the search mark is bit 0x1000 << player ; 0x41f664
ptr territory = argument 1                                       ; 0x41f66e
u32[territory + 0x1c] = u32[territory + 0x1c] | (0x1000 << player)     # mark the territory reached ; 0x41f667-0x41f66c, 0x41f671
i32 word_index = 0                                               ; 0x41f674
while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f6db-0x41f6de
    i16 bits = i16[argument 1 + 0x5c0 + word_index * 2]     # neighbor bits: bit b = territory 16 x word_index + b ; 0x41f676-0x41f679
    i32 bit_index = 0                                            ; 0x41f681
    while bits != 0 and bit_index < 16 (signed)     # tested at 0x41f6d0, entered there ; 0x41f683, 0x41f6d0-0x41f6d8
        if (bits & 1) != 0                                       ; 0x41f685-0x41f688
            ptr neighbor = 0x4f241e + ((word_index << 4) + bit_index) * 0x6ce     # territory records, 0x6ce bytes each ; 0x41f68a-0x41f697
            if (u32[neighbor + 0x1c] & (0x1000 << argument 2)) == 0     # not yet reached ; 0x41f69d-0x41f6aa
                if (u8[neighbor + 0x1d] & 1) == 0     # usable (flag 0x100 of + 0x1c clear) ; 0x41f6ac-0x41f6b0
                    if u8[neighbor + 0x21] != 0     # land (terrain 0 is ocean) ; 0x41f6b2-0x41f6b6
                        if u8[argument 1 + 0x20] == u8[neighbor + 0x20]     # same owner as this territory ; 0x41f6b8-0x41f6c1
                            ComputerPlayerLandGroupTerritoriesMark 0x41f65e(neighbor, argument 2)     # recursion ; 0x41f6c3-0x41f6c7
                        end
                    end
                end
            end
        end
        bits = trunc16(bits >> 1)     # 16-bit sar: signed, rounds toward minus infinity ; 0x41f6cc
        bit_index = bit_index + 1                                ; 0x41f6cf
    end
    word_index = word_index + 1                                  ; 0x41f6da
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x41f6e0-0x41f6e4
```
