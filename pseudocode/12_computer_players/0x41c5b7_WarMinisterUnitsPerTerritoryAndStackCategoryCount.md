# 0x41c5b7 WarMinisterUnitsPerTerritoryAndStackCategoryCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c5b7 |
| Name | WarMinisterUnitsPerTerritoryAndStackCategoryCount |
| Range | 0x41c5b7-0x41c6c3 268 sha256:9630f859d4c112e3e203d29f876352df8d3788db91f4d6b54584bb9ca9e8f81d |
| System | 12 |
| File | 12_computer_players/0x41c5b7_WarMinisterUnitsPerTerritoryAndStackCategoryCount.md |
| Status | written |
| Build order | 1 |
| Tracker | 641 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); counts:ptr@[ebp+0xc] (i32 counts, 16 bytes per territory number: one per stack category 0 to 3) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f2aec:territory record 1, the loop start (the address is used as a number); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number for the loop end); territory + 0x7e (u8 cell count), + 0x20 (i8 owner), + 0x21 (u8, 0 for ocean), + 0x1a (i16 territory number), + 0x76 (ptr first defender), + 0x154 + 32 x square (ptr building of square 0 to 35); unit + 0x54 (ptr next defender); building + 0x23 + place (i8 queued unit type of queue place 0 to 3), + 0x28 + 2 x place (i16); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); counts + 16 x territory number + 4 x category (i32) |
| Writes | counts + 16 x territory number + 4 x category:i32 one added per unit counted |
| Random | none |
| Calls | 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit |
| Called by | 0x41c995 WarMinisterStackLimitEnforce |
| Data | units.csv |
| Tests |  |

## What it does

Counts the player's units per territory and stack category, for the stack-limit upkeep: in each of territories 1 to the territory count (both included) that has cells and that the player owns, each defender adds 1 under its sea category (SeaStackCategoryOfUnit 0x430b7a) in an ocean territory or its land category (LandStackCategoryOfUnit 0x430dea) on land; on land, every queue place 0 to 3 of the buildings on squares 0 to 35 that holds a unit type with 16-bit value + 0x28 equal to 0 also adds 1 under the land category of that type's class.

## How it is used

Called once at the start of the War minister's stack-limit upkeep 0x41c995, with a 0x700-byte stack buffer the caller has cleared; the counts are then read by the destination search 0x41c894.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x60; push ebx; push esi; push edi    # 0x60 bytes of locals: a unit record image and the slot number ; 0x41c5b7-0x41c5bf
ptr territory = 0x4f2aec     # territory record 1           ; 0x41c5c0
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count, both included; product low 32 bits; the jump at 0x41c5c5 enters the loop at this test ; 0x41c5c5, 0x41c69f-0x41c6b4
    if u8[territory + 0x7e] != 0     # the territory has cells ; 0x41c5ca-0x41c5ce
        if sx8(i8[territory + 0x20]) == argument 1     # owner is the player ; 0x41c5d4-0x41c5db
            if u8[territory + 0x21] == 0     # ocean; the jump at 0x41c60f ends this part and goes to the next territory ; 0x41c5e1-0x41c5e5, 0x41c60f
                ptr unit = u32[territory + 0x76]     # first defender ; 0x41c5e7
                while unit != 0     # tested before the first pass and at the end of each pass ; 0x41c5ea-0x41c5ec, 0x41c60b-0x41c60d
                    i32 category = SeaStackCategoryOfUnit 0x430b7a(unit)     # 0 to 3 ; 0x41c5f2-0x41c5f3
                    ptr counts_of_territory = argument 2 + sx16(i16[territory + 0x1a]) * 16     # 16 bytes per territory number (+ 0x1a), shift wraps ; 0x41c5f8-0x41c602
                    u32[counts_of_territory + category * 4] = u32[counts_of_territory + category * 4] + 1 ; 0x41c605
                    unit = u32[unit + 0x54]     # next defender ; 0x41c608
                end
            else
                ptr unit = u32[territory + 0x76]     # first defender ; 0x41c614
                while unit != 0     # tested before the first pass and at the end of each pass ; 0x41c617-0x41c619, 0x41c634-0x41c636
                    i32 category = LandStackCategoryOfUnit 0x430dea(unit)     # 0 to 3 ; 0x41c61b-0x41c61c
                    ptr counts_of_territory = argument 2 + sx16(i16[territory + 0x1a]) * 16 ; 0x41c621-0x41c62b
                    u32[counts_of_territory + category * 4] = u32[counts_of_territory + category * 4] + 1 ; 0x41c62e
                    unit = u32[unit + 0x54]     # next defender ; 0x41c631
                end
                i32 square = 0     # square 0 to 35, local at [ebp - 4]   ; 0x41c638-0x41c63a
                while square < 0x24 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c693-0x41c697
                    ptr building = u32[territory + (square << 5) + 0x154]     # building on the square (32-byte square records), or 0 ; 0x41c63d-0x41c643
                    i32 place = 0                                ; 0x41c64a
                    while place < 4 (signed)     # tested at the end of each pass; the first pass always runs; queue places 0 to 3 ; 0x41c68b-0x41c68e
                        if building != 0 and u8[building + place + 0x23] != 0 and i16[building + place * 2 + 0x28] == 0     # a queued unit whose 16-bit value + 0x28 is 0 ; 0x41c64c-0x41c65d
                            u8[unit_image + 7] = u8[0x49854b + sx8(i8[building + place + 0x23]) * 24]     # unit_image: 0x60 bytes at [ebp - 0x60], only its class byte + 7 is set, to unit table byte 11 class of the queued type ; 0x41c65f-0x41c66e
                            i32 category = LandStackCategoryOfUnit 0x430dea(address of unit_image) ; 0x41c671-0x41c675
                            ptr counts_of_territory = argument 2 + sx16(i16[territory + 0x1a]) * 16 ; 0x41c67a-0x41c684
                            u32[counts_of_territory + category * 4] = u32[counts_of_territory + category * 4] + 1 ; 0x41c687
                        end
                        place = place + 1                        ; 0x41c68a
                    end
                    square = square + 1            ; 0x41c690
                end
            end
        end
    end
    territory = territory + 0x6ce                                ; 0x41c699
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x41c6ba-0x41c6c0
```
