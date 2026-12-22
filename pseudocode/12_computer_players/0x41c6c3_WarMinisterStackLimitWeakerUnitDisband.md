# 0x41c6c3 WarMinisterStackLimitWeakerUnitDisband
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c6c3 |
| Name | WarMinisterStackLimitWeakerUnitDisband |
| Range | 0x41c6c3-0x41c894 465 sha256:bf4144c24400f37a0bd6b6cddfc89baffd88efb0706f04bb4f22c0c3d2e0757d |
| System | 12 |
| File | 12_computer_players/0x41c6c3_WarMinisterStackLimitWeakerUnitDisband.md |
| Status | written |
| Build order | 23 |
| Tracker | 642 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (computer player number); counts:ptr@[ebp+0xc] (i32 unit counts of 0x41c5b7 built by 0x41c995, 16 bytes per territory number, one 32-bit count per land stack category 0 to 3) |
| Returns | none |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4f2aec:territory record 1 (the walks start there; the address is used as a number); 0x47fb68:i16 territory count; territory + 0x7e (u8 in use), + 0x20 (i8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x1a (i16 territory number), + 0x154 + 32 x slot (ptr building record, slots 0 to 35), + 0x5d8 (u8 land group), + 0x76 (ptr defender list head); building + 0x23 (i8 first queued unit type), + 0x28 (u16 labor still needed for the first queued unit); 0x49854b:i8 unit table byte 11 class (0x498540 + 24 x type + 11); counts + 16 x territory number + 4 x category (i32); 0x498520:i32 land stack limits, 4 categories; unit + 0x6 (i8 type), + 0x7 (i8 class), + 0x36 (u16 task-force number + 1, 0 = none), + 0x54 (ptr next unit in the list) |
| Writes | a unit record on the stack at [ebp-0x70]: + 0x7 (u8 class of the queued unit; only this byte is set, for 0x430dea) |
| Random | none |
| Calls | 0x430dea LandStackCategoryOfUnit; 0x41c00e ComputerTaskForceMemberRemove; 0x44575c SendUnitDisband |
| Called by | 0x41c995 WarMinisterStackLimitEnforce |
| Data | units.csv; formula_tables.json#tables.unit_limit_land |
| Tests |  |

## What it does

For each in-use land territory of the player, in territory order, and each of its 36 building slots: when the slot's first queued unit is finished (labor still needed 0) and the territory's count in that unit class's land stack category is at or above the limit, it looks over the defender lists of all the player's land territories in the same land group for the unit of the same class with the lowest type below the queued type (the first on a tie); for a queued Colonizer (type 24) any unit of the same category counts, and a Colonizer found is picked and kept, so nothing is disbanded for that slot. A pick that is not a Colonizer leaves its task force (0x41c00e, when +0x36 is not 0) and is disbanded (command 20, 0x44575c), and the routine returns, so at most one unit goes per call; the unit may stand in another territory of the land group than the one whose count is full.

## How it is used

Called once at the end of the stack-limit upkeep 0x41c995 (0x41cc3a), with the counts that routine built.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x70; push ebx; push esi; push edi ; 0x41c6c3-0x41c6cb
// player = argument 1 (i32), counts = argument 2 (ptr: 4 signed 32-bit counts per territory number, one per land stack category)
// unit_on_stack is a unit record on the stack at [ebp-0x70]; only its class byte (+0x7, at [ebp-0x69]) is ever set
ptr territory = 0x4f2aec     # territory record 1 (records of 0x6ce bytes from 0x4f241e) ; 0x41c6cc
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned; multiply signed, lower 32 bits kept)     # 0x47fb68 territory count; tested first: the jump at 0x41c6d3 goes to the test ; 0x41c6d3, 0x41c86f-0x41c885
    if u8[territory + 0x7e] != 0 and sx8(i8[territory + 0x20]) == player and u8[territory + 0x21] != 0     # in use, owned by the player, land (terrain not 0 ocean) ; 0x41c6d8-0x41c6fc
        i32 slot = 0                                             ; 0x41c702-0x41c704
        while slot < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c85e-0x41c862
            ptr building = u32[territory + 0x154 + (slot << 5)]     # building slot table, 32 bytes per slot ; 0x41c707-0x41c710
            if building != 0                                     ; 0x41c717-0x41c719
                i32 queued_type = sx8(i8[building + 0x23])     # first queued unit type ; 0x41c71f
                if queued_type != 0 and u16[building + 0x28] == 0     # its labor still needed is 0: finished and waiting for room ; 0x41c723-0x41c730
                    i16 queued_class = trunc16(sx8(i8[0x49854b + queued_type * 24]))     # unit table byte 11 class ; 0x41c736-0x41c741
                    ptr pick = 0                                 ; 0x41c745
                    u8[unit_on_stack + 0x7] = trunc8(queued_class)     # a unit of the queued unit's class ; 0x41c747-0x41c74a
                    i32 category = LandStackCategoryOfUnit 0x430dea(address of unit_on_stack) ; 0x41c74d-0x41c756
                    if i32[counts + sx16(i16[territory + 0x1a]) * 16 + category * 4] >= i32[0x498520 + category * 4] (signed)     # count in this territory at the land stack limit ; 0x41c759-0x41c779
                        ptr other = 0x4f2aec     # territory record 1 ; 0x41c77f
                        while other <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned; multiply signed, lower 32 bits kept)     # tested first: the jump at 0x41c786 goes to the test ; 0x41c786, 0x41c81d-0x41c833
                            if sx8(i8[other + 0x20]) == player and u8[other + 0x21] != 0 and u8[other + 0x5d8] == u8[territory + 0x5d8]     # the player's land territory in the same land group (in-use byte +0x7e not tested) ; 0x41c78b-0x41c7b2
                                ptr unit = u32[other + 0x76]     # defender list head ; 0x41c7b4-0x41c7b7
                                while unit != 0     # tested first, then at the end of each pass ; 0x41c7ba-0x41c7bc, 0x41c812-0x41c814
                                    u8 candidate = sx8(i8[unit + 0x7]) == sx16(queued_class) and queued_type > sx8(i8[unit + 0x6]) (signed)     # same class, lower type ; 0x41c7be-0x41c7d0
                                    if candidate == 0 and queued_type == 24     # a Colonizer is queued ; 0x41c7d2-0x41c7d5
                                        if pick == 0 or sx8(i8[pick + 0x6]) != 24     # no Colonizer picked yet ; 0x41c7d7-0x41c7e2
                                            candidate = LandStackCategoryOfUnit 0x430dea(unit) == category     # any unit of the same category ; 0x41c7e4-0x41c7ed
                                        end
                                    end
                                    if candidate != 0 and (pick == 0 or i8[unit + 0x6] < i8[pick + 0x6] (signed))     # lowest type so far, the first on a tie ; 0x41c7ef-0x41c7f9
                                        pick = unit                      ; 0x41c7fb-0x41c7fd
                                    else
                                        if queued_type == 24 and sx8(i8[unit + 0x6]) == 24     # a Colonizer found is always picked ; 0x41c7ff-0x41c80b
                                            pick = unit                  ; 0x41c80d
                                        end
                                    end
                                    unit = u32[unit + 0x54]     # next unit in the list ; 0x41c80f
                                end
                            end
                            other = other + 0x6ce                ; 0x41c816
                        end
                        if pick != 0 and sx8(i8[pick + 0x6]) != 24     # a Colonizer picked is kept ; 0x41c839-0x41c844
                            if u16[pick + 0x36] != 0     # in a task force ; 0x41c846-0x41c84b
                                ComputerTaskForceMemberRemove 0x41c00e(pick) ; 0x41c84d-0x41c84e
                            end
                            SendUnitDisband 0x44575c(pick)       ; 0x41c853-0x41c854
                            return     # at most one unit per call; jumps to the frame exit ; 0x41c859
                        end
                    end
                end
            end
            slot = slot + 1                                      ; 0x41c85b
        end
    end
    territory = territory + 0x6ce                                ; 0x41c868
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x41c88b-0x41c891
```
