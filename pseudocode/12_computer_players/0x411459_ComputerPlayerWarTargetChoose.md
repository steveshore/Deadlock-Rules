# 0x411459 ComputerPlayerWarTargetChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411459 |
| Name | ComputerPlayerWarTargetChoose |
| Range | 0x411459-0x411544 235 sha256:b59ec0d186a1b3454db5b055dfd4596732bc1e1fc9c5a2552905c01cb6cd84c4 |
| System | 12 |
| File | 12_computer_players/0x411459_ComputerPlayerWarTargetChoose.md |
| Status | written |
| Build order | 0 |
| Tracker | 456 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number, 0 to 6); list:ptr@[ebp+0xc] (first entry of the colony's territory list ring, 0x4b4d60 at both call sites) |
| Returns | i32@eax the player number (0 to 6) of the neighboring owner with the lowest diplomacy odds; 0 when no neighbor qualifies |
| Reads | 0x4b526c:i32 diplomacy odds, 7 x 7 x 32-bit, [player x 7 + owner]; 0x47fb5c:u8 computer flags (bit 0x40: computers ally against humans); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c); 0x4f241e:territory records, 0x6ce bytes each (address used as a number, territory record by number); list entry + 0 (ptr territory), + 4 (ptr next entry); territory + 0x5c0 (i16 x 7 neighbor bits); neighbor + 0x20 (i8 owner) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x411652 SenatorBobTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests | T3-0x411459-01 |

## What it does

Walks the colony's territory list ring from its first entry and, for each territory, its neighbors in number order (16-bit value x 16 + bit of the 7 neighbor 16-bit values at + 0x5c0); of the neighbors owned by another player (not the player, not -1, and not a computer when flag 0x40 is set) it keeps the owner with the strictly lowest diplomacy odds 0x4b526c[player][owner], the first found on ties. Returns that owner, or 0 when none qualifies.

## How it is used

Senator Bob's war decision step 4 (0x4116c0, F33.16 .349131) and Techademus's war step (0x411fb2, .363763) pass the result straight to the war declaration 0x41447d.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x411459-0x411461
ptr first_entry = argument 2     # list: the colony's territory list 0x4b4d60, a ring of 10-byte entries (territory, next entry, 16-bit value) ; 0x411462-0x411465
i32 chosen_owner = 0     # stays 0 when no neighbor qualifies   ; 0x411468-0x41146a
i32 lowest_odds = 0x7fffffff                                     ; 0x41146d
ptr entry = argument 2     # argument 2 itself is reused as the walking entry ; 0x411474
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x411474
    ptr territory = u32[entry + 0x0]                             ; 0x411474-0x411479
    i32 word_index = 0                                           ; 0x41147c
    while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41147e
        i16 neighbor_bits = i16[territory + 0x5c0 + word_index * 2]     # neighbor set, 7 values of 16 bits, territory number = 16-bit value x 16 + bit ; 0x41147e-0x411481
        i32 bit_index = 0                                        ; 0x411489
        while neighbor_bits != 0 and bit_index < 16 (signed)     # the jump at 0x41148b enters at this test ; 0x41148b, 0x41150b-0x411513
            if (neighbor_bits & 1) != 0                         ; 0x41148d-0x41148f
                ptr neighbor = 0x4f241e + (word_index * 16 + bit_index) * 0x6ce     # 0x4f241e territory records, 0x6ce bytes each; signed multiply, lower 32 bits kept ; 0x411491-0x41149e
                if sx8(i8[neighbor + 0x20]) != argument 1     # owner is not the player itself ; 0x4114a4-0x4114ab
                    if sx8(i8[neighbor + 0x20]) + 1 != 0     # owner is not -1 (unowned) ; 0x4114ad-0x4114b2
                        i32 owner = sx8(i8[neighbor + 0x20])    ; 0x4114b4
                        if i32[0x4b526c + argument 1 * 28 + owner * 4] < lowest_odds (signed)     # 0x4b526c diplomacy odds [player][owner], 7 x 7 x 32-bit; a tie keeps the first found ; 0x4114b8-0x4114c9
                            if (u8[0x47fb5c] & 0x40) == 0 or sx8(i8[0x4ed50d + sx8(i8[neighbor + 0x20]) * 0x25e]) < 3 (signed)     # 0x47fb5c computer flags (0x40: computers ally against humans); 0x4ed50d player records + 1 player type; then a computer owner (type 3 or more) is passed over ; 0x4114cb-0x4114e9
                                lowest_odds = i32[0x4b526c + argument 1 * 28 + sx8(i8[neighbor + 0x20]) * 4] ; 0x4114eb-0x4114fd
                                chosen_owner = sx8(i8[neighbor + 0x20])     # the neighbor register is reused for the owner ; 0x411500-0x411504
                            end
                        end
                    end
                end
            end
            bit_index = bit_index + 1                            ; 0x411507
            neighbor_bits = trunc16(neighbor_bits >> 1)     # signed shift, rounds toward minus infinity: with bit 15 set the value never reaches 0 and the bound 16 ends the loop ; 0x411508
        end
        word_index = word_index + 1                              ; 0x411519
    end     # loop test word_index < 7 (signed)                  ; 0x41151a-0x41151d
    entry = u32[entry + 0x4]     # next entry of the ring        ; 0x411523-0x411529
end     # loop test entry != first_entry                         ; 0x41152c-0x411532
return chosen_owner                                              ; 0x411538
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x41153b-0x411541
```
