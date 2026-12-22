# 0x42a13c QueuedUnitMaterialsGather
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42a13c |
| Name | QueuedUnitMaterialsGather |
| Range | 0x42a13c-0x42a21d 225 sha256:927a455733afab820d3fa3a519ef7df2fdfdbdd0e494bd00890af7ec0f88e5f9 |
| System | 2 |
| File | 02_turn_flow/0x42a13c_QueuedUnitMaterialsGather.md |
| Status | written |
| Build order | 11 |
| Tracker | 944;232 |
| Rules | F23.5; B8 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4dd948:i32 building order list, 1,000 record numbers (indexed); 0x521e3e:building records, 0x114 bytes each (the address is used as a number); building + 2 (u16 flags: 2 all materials received, 4 switched on), + 4 (i8 type, 0 record free), + 8 (i16 territory number), + 0x23 + place (i8 queued unit type, 0 empty), + 0x28 + 2 x place (u16 queue labor, 0xffff while materials are gathered); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); territory + 0x20 (i8 owner, -1 for none); 0x4ed50c:player records, 0x25e bytes each (the address is used as a number); price: local [ebp-0x38], + 0 (u16 unit labor) |
| Writes | building + 0x28 + 2 x place (u16 queue labor, set to the unit's labor when the payment leaves nothing short); building + 0x5c + 0x2c x place (11 i32 queue materials of that place, cleared to 0 through memset 0x45f34c at the same time); price: local [ebp-0x38], 13 i32 (filled by 0x429547) |
| Random | none |
| Calls | 0x442c3c BuildingOrderListBuild; 0x429547 PriceOfUnitType; 0x443935 RequiredMaterialsCollectAndPay; 0x45f34c |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | units.csv |
| Tests |  |

## What it does

Gathering materials for queued units, L-11 (F23.5 .209066, B8): rebuilds the building order list (BuildingOrderListBuild 0x442c3c) and, for each record in that order that is in use, fully paid (flag 2) and switched on (flag 4) in a territory that has an owner, takes queue places 0 to 3 in turn: a place holding a unit whose labor is 0xffff gets the unit's price from 0x429547 and pays resources 1 to 10 from the territory through 0x443935 into the place's queue materials (+0x5c + 0x2c x place). When 0x443935 returns 0 (nothing short) the place's labor is set to the unit's labor (low 16 bits) and its queue materials are cleared to 0.

## How it is used

Called by the end-of-turn routine 0x4404a9 at 0x4405c1 (economy call 12, L-11), right after L-10; no random draws, here or in its callees.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx, esi, edi  ; 0x42a13c-0x42a144
BuildingOrderListBuild 0x442c3c()     # sort the 1,000 building records by building number ; 0x42a145
i32 place = 0                                                    ; 0x42a14a
while place < 1000 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42a20a-0x42a210
    ptr building = 0x521e3e + i32[0x4dd948 + place * 4] * 0x114     # building order list: record number; signed multiply, lower 32 bits kept ; 0x42a14c-0x42a157
    if u8[building + 4] != 0 and (u8[building + 2] & 2) != 0 and (u8[building + 2] & 4) != 0     # a record in use, its own materials all received, switched on ; 0x42a15d-0x42a175
        ptr territory = 0x4f241e + sx16(i16[building + 8]) * 0x6ce     # the building's territory record, kept in local [ebp-4] ; 0x42a17b-0x42a18b
        if sx8(i8[territory + 0x20]) != -1     # the territory has an owner (inc gives 0 for owner -1) ; 0x42a18e-0x42a196
            i32 queue_place = 0                                  ; 0x42a198
            # queue places 0 to 3
            while queue_place < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42a204-0x42a207
                if u8[building + 0x23 + queue_place] != 0 and u16[building + 0x28 + queue_place * 2] == 0xffff     # a queued unit whose labor is -1: materials still being gathered ; 0x42a19a-0x42a1a7
                    # price: local [ebp-0x38], 13 32-bit numbers: + 0 labor, + 4 + 4k amount of resource k for k 0 to 10, + 0x30 technology needed
                    call 0x429547(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, sx8(i8[building + 0x23 + queue_place]), address of price)     # unit price: the territory owner's player record, unit type ; 0x42a1a9-0x42a1c7
                    u32 short = RequiredMaterialsCollectAndPay 0x443935(territory, address of price, building + 0x5c + queue_place * 0x2c)     # pays resources 1 to 10 into this place's queue materials; returns a bit per resource still short, 0 when all are paid ; 0x42a1cc-0x42a1dc
                    if short == 0                                ; 0x42a1e1-0x42a1e3
                        u16[building + 0x28 + queue_place * 2] = trunc16(price[0])     # queue labor = the unit's labor: its labor starts ; 0x42a1e5-0x42a1e9
                        memset 0x45f34c(building + 0x5c + queue_place * 0x2c, 0, 0x2c)     # this place's queue materials cleared (11 32-bit numbers); the caller removes the 12 bytes ; 0x42a1ee-0x42a200
                    end
                end
                queue_place = queue_place + 1                    ; 0x42a203
            end
        end
    end
    place = place + 1                                            ; 0x42a209
end
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret              ; 0x42a216-0x42a21c
```
