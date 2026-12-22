# 0x41c995 WarMinisterStackLimitEnforce
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c995 |
| Name | WarMinisterStackLimitEnforce |
| Range | 0x41c995-0x41cc48 691 sha256:5c45f95a4770b660941314d6f7729f867d4965ededc2d41e6f2c3a55755adaa6 |
| System | 12 |
| File | 12_computer_players/0x41c995_WarMinisterStackLimitEnforce.md |
| Status | written |
| Build order | 25 |
| Tracker | 644 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (computer player number) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f2aec:territory record 1, the loop start (the address is used as a number); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number for the loop end); 0x498530:i32 sea stack limits, 4 categories; 0x498520:i32 land stack limits, 4 categories; 0x4b5208-0x4b5216:u16 7 values of ocean territories next to a Shipyard or Hydroport counted for the War minister (bit b of 16-bit value w = territory 16 x w + b); territory + 0x7e (u8 cell count), + 0x20 (i8 owner), + 0x21 (u8, 0 for ocean), + 0x1a (i16 territory number), + 0x76 (ptr first defender); unit + 0x7 (i8 class, 4 Sea Transport), + 0x48 + 4 x place (u32 cargo places 0 to 2), + 0x54 (ptr next defender); destination + 0x1a (i16 territory number); counts + 16 x territory number + 4 x category (i32) |
| Writes | counts: 0x700 bytes of locals at [ebp-0x718], i32 per territory number and stack category, cleared (0x45f34c), filled by 0x41c5b7, then 1 taken off the territory and 1 added to the destination for each unit sent; the units moved through 0x412293 |
| Random | none |
| Calls | 0x45f34c; 0x41c5b7 WarMinisterUnitsPerTerritoryAndStackCategoryCount; 0x430b7a SeaStackCategoryOfUnit; 0x41c894 WarMinisterStackLimitDestinationFind; 0x412293 UnitMoveTowardDestination; 0x430dea LandStackCategoryOfUnit; 0x41c6c3 WarMinisterStackLimitWeakerUnitDisband |
| Called by | 0x41bbb3 WarMinisterFollowUp |
| Data | formula_tables.json#tables.unit_limit_land; formula_tables.json#tables.unit_limit_ocean |
| Tests |  |

## What it does

Moves the player's units out of its territories where a stack category is over its limit: it counts the units per territory and category (0x41c5b7), then in each territory 1 to the territory count that has cells and that the player owns, for each land category 0 to 3 (or sea category 0, 2 and 3 on the ocean) whose count is above the limit, it makes as many tries as the excess, each sending the first defender of that category (on the ocean a Sea Transport only with its 3 cargo places full) toward the first neighbor with room (0x41c894) and moving one in the counts; ocean ships (category 0) also get one try under the limit when the ocean is marked in 0x4b5208. Last it disbands at most one weaker unit for a full production slot (0x41c6c3).

## How it is used

Called by the War minister's follow-up step 0x41bbb3 after the task-force membership repair 0x41cc48 and before 0x41d000.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x718; push ebx; push esi; push edi     # 0x718 bytes of locals: the counts (0x700 bytes at [ebp - 0x718]) and the loop variables ; 0x41c995-0x41c9a0
call 0x45f34c(address of counts, 0, 0x700)     # memset: clear the counts, 16 bytes (four i32, stack categories 0 to 3) per territory number, 112 territory numbers ; 0x41c9a1-0x41c9b4
WarMinisterUnitsPerTerritoryAndStackCategoryCount 0x41c5b7(argument 1, address of counts)     # argument 1: the player ; 0x41c9b7-0x41c9c1
ptr territory = 0x4f2aec     # territory record 1, local at [ebp - 4] ; 0x41c9c6
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count, both included; product low 32 bits; the jump at 0x41c9cd enters the loop at this test ; 0x41c9cd, 0x41cc14-0x41cc2a
    if u8[territory + 0x7e] != 0 and sx8(i8[territory + 0x20]) == argument 1     # has cells and the player owns it ; 0x41c9d2-0x41c9e9
        if u8[territory + 0x21] == 0     # ocean; the jump at 0x41cb33 ends this part and goes to the next territory ; 0x41c9ef-0x41c9f6, 0x41cb33
            i16 category = 0     # edi, compared as its low 16 bits ; 0x41c9fc
            while category < 4 (signed, 16-bit)     # tested at the end of each pass; the first pass always runs ; 0x41cb29-0x41cb2d
                if category != 1     # sea category 1 (other non-air units) is never handled ; 0x41c9fe-0x41ca02
                    i32 excess = u32[address of counts + sx16(i16[territory + 0x1a]) * 16 + sx16(category) * 4] - u32[0x498530 + sx16(category) * 4]     # count minus the sea stack limit; shift wraps; local at [ebp - 0x10] ; 0x41ca08-0x41ca29
                    if excess > 0 (signed) or (category == 0 and ((1 << (u16[territory + 0x1a] & 0xf)) & sx16(i16[0x4b5208 + (sx16(i16[territory + 0x1a]) >> 4 (signed)) * 2])) != 0)     # over the limit, or ships in an ocean marked next to a War-owned Shipyard or Hydroport ; 0x41ca2c-0x41ca5e
                        i32 tries = 0     # local at [ebp - 0xc] ; 0x41ca64-0x41ca66
                        while (excess if excess > 1 (signed) else 1) > tries (signed)     # at least one try; the jump at 0x41ca69 enters the loop at this test; the 1 is the local at [ebp - 0x14] ; 0x41ca69, 0x41cb06-0x41cb22
                            ptr unit = u32[territory + 0x76]     # first defender ; 0x41ca6e-0x41ca71
                            while unit != 0     # tested before the first pass and at the end of each pass ; 0x41ca74-0x41ca76, 0x41caaf-0x41cab1
                                i32 unit_category = SeaStackCategoryOfUnit 0x430b7a(unit) ; 0x41ca78-0x41ca7e
                                if unit_category == sx16(category) ; 0x41ca80-0x41ca85
                                    if sx8(i8[unit + 7]) != 4, break     # not a Sea Transport: take it ; 0x41ca87-0x41ca8e
                                    i32 full = 1                 ; 0x41ca90
                                    i32 place = 0                ; 0x41ca95
                                    while place < 3 (signed)     # tested at the end of each pass; the first pass always runs; cargo places 0 to 2 ; 0x41caa3-0x41caa6
                                        if u32[unit + place * 4 + 0x48] == 0     # empty cargo place ; 0x41ca97-0x41ca9c
                                            full = 0             ; 0x41ca9e
                                            break                ; 0x41caa0
                                        end
                                        place = place + 1        ; 0x41caa2
                                    end
                                    if full != 0, break     # a Sea Transport with all 3 cargo places full: take it ; 0x41caa8-0x41caaa
                                end
                                unit = u32[unit + 0x54]     # next defender ; 0x41caac
                            end
                            if unit != 0                         ; 0x41cab3-0x41cab5
                                ptr destination = WarMinisterStackLimitDestinationFind 0x41c894(argument 1, unit, address of counts)     # local at [ebp - 8] ; 0x41cab7-0x41cac7
                                if destination != 0              ; 0x41caca-0x41cace
                                    UnitMoveTowardDestination 0x412293(unit, destination, 0)     # result not read ; 0x41cad0-0x41cad6
                                    u32[address of counts + sx16(i16[territory + 0x1a]) * 16 + unit_category * 4] = u32[address of counts + sx16(i16[territory + 0x1a]) * 16 + unit_category * 4] - 1 ; 0x41cadb-0x41caec
                                    u32[address of counts + sx16(i16[destination + 0x1a]) * 16 + unit_category * 4] = u32[address of counts + sx16(i16[destination + 0x1a]) * 16 + unit_category * 4] + 1 ; 0x41caef-0x41cb00
                                end
                            end
                            tries = tries + 1                    ; 0x41cb03
                        end
                    end
                end
                category = category + 1                          ; 0x41cb28
            end
        else
            i16 category = 0     # edi, compared as its low 16 bits ; 0x41cb38
            while category < 4 (signed, 16-bit)     # tested at the end of each pass; the first pass always runs ; 0x41cc03-0x41cc07
                i32 excess = u32[address of counts + sx16(i16[territory + 0x1a]) * 16 + sx16(category) * 4] - u32[0x498520 + sx16(category) * 4]     # count minus the land stack limit; local at [ebp - 0x10] ; 0x41cb3a-0x41cb5b
                if excess > 0 (signed)                           ; 0x41cb5e-0x41cb60
                    i32 tries = 0     # local at [ebp - 0xc] ; 0x41cb66-0x41cb68
                    while (excess if excess > 1 (signed) else 1) > tries (signed)     # the jump at 0x41cb6b enters the loop at this test; the 1 is the local at [ebp - 0x18] ; 0x41cb6b, 0x41cbe0-0x41cbfc
                        ptr unit = u32[territory + 0x76]     # first defender ; 0x41cb6d-0x41cb70
                        while unit != 0     # tested before the first pass and at the end of each pass ; 0x41cb73-0x41cb75, 0x41cb89-0x41cb8b
                            i32 unit_category = LandStackCategoryOfUnit 0x430dea(unit) ; 0x41cb77-0x41cb7d
                            if unit_category == sx16(category), break     # the first defender of the category ; 0x41cb7f-0x41cb84
                            unit = u32[unit + 0x54]     # next defender ; 0x41cb86
                        end
                        if unit != 0                             ; 0x41cb8d-0x41cb8f
                            ptr destination = WarMinisterStackLimitDestinationFind 0x41c894(argument 1, unit, address of counts)     # local at [ebp - 8] ; 0x41cb91-0x41cba1
                            if destination != 0                  ; 0x41cba4-0x41cba8
                                UnitMoveTowardDestination 0x412293(unit, destination, 0)     # result not read ; 0x41cbaa-0x41cbb0
                                u32[address of counts + sx16(i16[territory + 0x1a]) * 16 + unit_category * 4] = u32[address of counts + sx16(i16[territory + 0x1a]) * 16 + unit_category * 4] - 1 ; 0x41cbb5-0x41cbc6
                                u32[address of counts + sx16(i16[destination + 0x1a]) * 16 + unit_category * 4] = u32[address of counts + sx16(i16[destination + 0x1a]) * 16 + unit_category * 4] + 1 ; 0x41cbc9-0x41cbda
                            end
                        end
                        tries = tries + 1                        ; 0x41cbdd
                    end
                end
                category = category + 1                          ; 0x41cc02
            end
        end
    end
    territory = territory + 0x6ce                                ; 0x41cc0d
end
WarMinisterStackLimitWeakerUnitDisband 0x41c6c3(argument 1, address of counts) ; 0x41cc30-0x41cc3a
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # eax keeps what 0x41c6c3 left; no caller reads it ; 0x41cc3f-0x41cc45
```
