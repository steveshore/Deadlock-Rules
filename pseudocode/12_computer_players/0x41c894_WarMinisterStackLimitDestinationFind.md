# 0x41c894 WarMinisterStackLimitDestinationFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c894 |
| Name | WarMinisterStackLimitDestinationFind |
| Range | 0x41c894-0x41c995 257 sha256:01785e79c43a84e2365369f426410b184f4b7092a8fa517218a710e7ec9504c1 |
| System | 12 |
| File | 12_computer_players/0x41c894_WarMinisterStackLimitDestinationFind.md |
| Status | written |
| Build order | 1 |
| Tracker | 643 |
| Rules | F33.15 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); unit:ptr@[ebp+0xc] (unit record to move out); counts:ptr@[ebp+0x10] (i32 counts of 0x41c5b7, 16 bytes per territory number) |
| Returns | ptr@eax the territory record of the first neighbor with room, or 0 when none has room |
| Reads | unit + 0x38 (ptr territory); territory + 0x21 (u8, 0 for ocean), + 0x5c0 (i16 7 values of neighbor bits, bit b of value w = territory 16 x w + b); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); neighbor + 0x20 (i8 owner), + 0x648 (u32 unit strength of the other players in the territory, 0 none), + 0x21 (u8, 0 for ocean), + 0x1a (i16 territory number); counts + 16 x territory number + 4 x category (i32); 0x498530:i32 sea stack limits, 4 categories; 0x498520:i32 land stack limits, 4 categories |
| Writes | none |
| Random | none |
| Calls | 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit |
| Called by | 0x41c995 WarMinisterStackLimitEnforce |
| Data | formula_tables.json#tables.unit_limit_land; formula_tables.json#tables.unit_limit_ocean |
| Tests |  |

## What it does

Finds where a unit over the stack limit can go: its category is its sea category (0x430b7a) when its territory (+ 0x38) is ocean, else its land category (0x430dea); the result is the first neighbor in the order of the neighbor bits (+ 0x5c0, 16-bit value 0 to 6, bit 0 to 15) that the player owns, or that has no owner and + 0x648 equal to 0, that is ocean exactly when the unit's territory is, and whose count for the category is below the limit (signed; sea 0x498530, land 0x498520). It returns 0 when none qualifies.

## How it is used

Called twice by the stack-limit upkeep 0x41c995: for a unit in an ocean territory (0x41cac2) and for one on land (0x41cb9c); the result goes to the move 0x412293.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi    # 8 bytes of locals ; 0x41c894-0x41c89c
ptr unit = argument 2                                            ; 0x41c89d
ptr here = u32[unit + 0x38]     # the unit's territory, local at [ebp - 4] ; 0x41c8a0-0x41c8a6
if u8[here + 0x21] == 0     # ocean                              ; 0x41c8a9-0x41c8ad
    i32 category = SeaStackCategoryOfUnit 0x430b7a(unit)     # 0 to 3 ; 0x41c8af-0x41c8b7
else
    category = LandStackCategoryOfUnit 0x430dea(unit)     # 0 to 3 ; 0x41c8b9-0x41c8bf
end
i16 row = 0     # neighbor 16-bit value 0 to 6, local at [ebp - 6] ; 0x41c8c1
while trunc16(row) < 7 (signed, 16-bit)     # tested at the end of each pass; the first pass always runs ; 0x41c97f-0x41c984
    i32 bit = 0                                                  ; 0x41c8c7
    i32 neighbor_bits = sx16(i16[here + sx16(row) * 2 + 0x5c0])     # neighbor bits of territories 16 x row to 16 x row + 15 ; 0x41c8c9-0x41c8d0
    while neighbor_bits != 0 and bit < 16 (signed)     # the jump at 0x41c8d8 enters the loop at this test; a 16-bit value with bit 15 set stays negative and ends at bit 16 ; 0x41c8d8, 0x41c96e-0x41c975
        if (neighbor_bits & 1) != 0                             ; 0x41c8dd-0x41c8e0
            ptr neighbor = 0x4f241e + (sx16(row) * 16 + bit) * 0x6ce     # territory record of number 16 x row + bit; product low 32 bits ; 0x41c8e6-0x41c8f5
            if sx8(i8[neighbor + 0x20]) == argument 1 or (sx8(i8[neighbor + 0x20]) == -1 and u32[neighbor + 0x648] == 0)     # owned by the player, or unowned with + 0x648 = 0 ; 0x41c8fb-0x41c912
                u32 here_is_ocean = (u8[here + 0x21] == 0) ? 1 : 0     # sete, then and 1 ; 0x41c914-0x41c921
                u32 neighbor_is_ocean = (u8[neighbor + 0x21] == 0) ? 1 : 0 ; 0x41c923-0x41c92a
                if here_is_ocean == neighbor_is_ocean     # the same terrain kind ; 0x41c92d-0x41c92f
                    if u8[neighbor + 0x21] == 0     # the neighbor is ocean ; 0x41c931-0x41c935
                        i32 count = i32[argument 3 + sx16(i16[neighbor + 0x1a]) * 16 + category * 4]     # the neighbor's count of this category; 16 bytes per territory number, shift wraps ; 0x41c937-0x41c944
                        if count < i32[0x498530 + category * 4] (signed), return neighbor     # sea stack limits {3, 9, 3, 4}; the jump goes to the frame exit ; 0x41c947-0x41c950
                    else
                        count = i32[argument 3 + sx16(i16[neighbor + 0x1a]) * 16 + category * 4]     # the same read ; 0x41c952-0x41c95f
                        if count < i32[0x498520 + category * 4] (signed), return neighbor     # land stack limits {4, 2, 3, 4}; the jump goes to the frame exit ; 0x41c962-0x41c969
                    end
                end
            end
        end
        bit = bit + 1                                            ; 0x41c96b
        neighbor_bits = neighbor_bits >> 1 (signed, rounds toward minus infinity) ; 0x41c96c
    end
    row = trunc16(row + 1)                                       ; 0x41c97b
end
return 0     # no neighbor has room                             ; 0x41c98a
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc     # returns the neighbor's territory record or 0 in eax ; 0x41c98c-0x41c992
```
