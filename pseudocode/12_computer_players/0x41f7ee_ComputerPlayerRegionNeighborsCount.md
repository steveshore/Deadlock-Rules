# 0x41f7ee ComputerPlayerRegionNeighborsCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f7ee |
| Name | ComputerPlayerRegionNeighborsCount |
| Range | 0x41f7ee-0x41f9a0 434 sha256:3d74fa7b4b2dcc7e4536a5d603f685fbe7765bb0a7735c5387b540f0d8a2666f |
| System | 12 |
| File | 12_computer_players/0x41f7ee_ComputerPlayerRegionNeighborsCount.md |
| Status | written |
| Build order | 1 |
| Tracker | 708 |
| Rules | F33.15 .458763 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (the computer player p whose view is built, 0 to 6) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end and the neighbors); 0x4f2aec:territory record 1 (the address is used as a number for the loop start); 0x4bb938:region records, 32 x 0x6a bytes, region r at 0x4bb938 + 0x6a x r (the address is used as a number); territory+0x5d8:i8 land group number (-1 none); territory+0x5c0:i16 neighbor bits (7 values, bit b of value w = territory 16 x w + b); territory+0x1c:u32 flags (bit 0x1000 << p, p's search mark); territory+0x20:i8 owner (-1 none); territory+0x21:u8 terrain (0 ocean) |
| Writes | 0x4bb938-0x4bc678:region records, 32 x 0x6a bytes; 0x4bb938+0x12:u16 unowned land neighbors (region + 0x12, set to 0 then counted up; 0x4bb94a + 0x6a x r); 0x4bb938+0x14:u16 neighbors owned by other players than p (region + 0x14; 0x4bb94c + 0x6a x r); 0x4bb938+0x16:u16 bit mask of those neighbors' owners (region + 0x16; 0x4bb94e + 0x6a x r); region+0x18 to +0x21:u8 10 bytes set to 0; region+0x22:u16 neighbor bit mask, 7 values (bit b of value w = territory 16 x w + b), set to 0 then filled; territory+0x1c:u32 flags (bit 0x1000 << p set on each neighbor counted, cleared in every territory by 0x4350f5 before each region and at the end) |
| Random | none |
| Calls | 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x45f34c |
| Called by | 0x41f9a0 ComputerPlayerRegionRecordsCount |
| Data | none |
| Tests |  |

## What it does

For each region r, 0 to 31, it clears p's search mark in all territories and the region's neighbor counts, then for every territory 1 to the territory count in land group r it visits each neighbor: the neighbor's bit is set in the region's mask (+0x22, group members included), and a neighbor outside the group not yet marked is marked and counted once: unowned land adds 1 to +0x12, a territory owned by another player than p adds 1 to +0x14 and its owner's bit to +0x16, unowned ocean and p's own territories are only marked. Last it clears p's search mark again.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi ; 0x41f7ee-0x41f7f5
# argument 1 is the player p whose view is built, and its search mark is the territory flag bit 0x1000 << p
i32 region_number = 0     # [ebp-0xc]; region r holds land group r ; 0x41f7f6-0x41f7f8
ptr region = 0x4bb938     # [ebp-0x8] region records, 32 of 0x6a bytes ; 0x41f7fb
while region_number < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f97e-0x41f982
    FlagBitsOfAllTerritoriesClear 0x4350f5(0x1000 << argument 1)     # clear p's search mark in every territory (shift count is the low 5 bits of p) ; 0x41f802-0x41f80d
    u16[region + 0x14] = 0     # neighbors owned by other players than p ; 0x41f812-0x41f815
    u16[region + 0x16] = 0     # bit mask of those neighbors' owners ; 0x41f81b-0x41f81e
    u16[region + 0x12] = 0     # unowned land neighbors        ; 0x41f824-0x41f827
    call 0x45f34c(region + 0x22, 0, 0xe)     # memset (cdecl): the neighbor bit mask, 7 16-bit values, to 0 ; 0x41f82d-0x41f83d
    call 0x45f34c(region + 0x18, 0, 0xa)     # memset (cdecl): bytes + 0x18 to + 0x21 to 0 ; 0x41f840-0x41f850
    ptr territory = 0x4f2aec     # [ebp-0x4] territory record 1  ; 0x41f853
    while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; tested first (the code jumps to the test) ; 0x41f85a, 0x41f95b-0x41f971
        if sx8(i8[territory + 0x5d8]) == region_number     # the territory is in land group r ; 0x41f85f-0x41f86c
            i32 word = 0     # [ebp-0x10]                        ; 0x41f872-0x41f874
            while word < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f94a-0x41f94e
                i16 bits = i16[territory + 0x5c0 + word * 2]     # neighbor bits: bit b = territory 16 x 16-bit value + b ; 0x41f877-0x41f87d
                i32 bit = 0     # [ebp-0x14]                     ; 0x41f885-0x41f887
                while bits != 0 and bit < 16 (signed)     # tested first (the code jumps to the test) ; 0x41f88a, 0x41f938-0x41f941
                    if (trunc8(bits) & 1) != 0                    ; 0x41f88f-0x41f892
                        i32 neighbor_number = (word << 4) + bit     ; 0x41f898-0x41f89e
                        ptr neighbor = 0x4f241e + neighbor_number * 0x6ce     # imul lower 32 bits kept ; 0x41f8a1-0x41f8a7
                        u16[region + 0x22 + (neighbor_number >> 4) * 2] = u16[region + 0x22 + (neighbor_number >> 4) * 2] | trunc16(1 << (neighbor_number & 0xf))     # neighbor bit mask, group members included; >> 4 signed ; 0x41f8ad-0x41f8bf
                        if sx8(i8[neighbor + 0x5d8]) != region_number     # outside the group ; 0x41f8c4-0x41f8ce
                            if (u32[neighbor + 0x1c] & (0x1000 << argument 1)) == 0     # not yet counted for this region ; 0x41f8d0-0x41f8dd
                                if sx8(i8[neighbor + 0x20]) == -1     # unowned ; 0x41f8df-0x41f8e4
                                    if u8[neighbor + 0x21] != 0     # terrain not ocean ; 0x41f8e6-0x41f8ea
                                        u16[0x4bb94a + region_number * 0x35 * 2] = trunc16(u16[0x4bb94a + region_number * 0x35 * 2] + 1)     # region + 0x12 unowned land neighbors; then jumps to the mark ; 0x41f8ec-0x41f8f8
                                    end
                                else
                                    i32 owner = sx8(i8[neighbor + 0x20])     ; 0x41f8fa
                                    if owner != argument 1     # owned by another player than p ; 0x41f8fe-0x41f901
                                        u16[0x4bb94c + region_number * 0x35 * 2] = trunc16(u16[0x4bb94c + region_number * 0x35 * 2] + 1)     # region + 0x14 ; 0x41f903-0x41f907
                                        u16[0x4bb94e + region_number * 0x35 * 2] = u16[0x4bb94e + region_number * 0x35 * 2] | trunc16(1 << u8[neighbor + 0x20])     # region + 0x16 owner bit ; 0x41f90f-0x41f91d
                                    end
                                end
                                u32[neighbor + 0x1c] = u32[neighbor + 0x1c] | (0x1000 << argument 1)     # mark it counted (also unowned ocean and p's own) ; 0x41f925-0x41f92f
                            end
                        end
                    end
                    bit = bit + 1                                 ; 0x41f932
                    bits = trunc16(bits >> 1)     # 16-bit, signed, rounds toward minus infinity: a set bit 15 never empties bits, so bit < 16 ends the loop ; 0x41f935
                end
                word = word + 1                                  ; 0x41f947
            end
        end
        territory = territory + 0x6ce                            ; 0x41f954
    end
    region_number = region_number + 1                            ; 0x41f977
    region = region + 0x6a                                       ; 0x41f97a
end
FlagBitsOfAllTerritoriesClear 0x4350f5(0x1000 << argument 1)     # clear p's search mark again ; 0x41f988-0x41f993
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4             ; 0x41f998-0x41f99d
```
