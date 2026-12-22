# 0x4205fb ComputerPlayerTerritoryWorthSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4205fb |
| Name | ComputerPlayerTerritoryWorthSet |
| Range | 0x4205fb-0x4206f5 250 sha256:3d958fd8af028f58b770bdb7501e705f040c3ca3b804cd84cba5e7c454804641 |
| System | 12 |
| File | 12_computer_players/0x4205fb_ComputerPlayerTerritoryWorthSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 721 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; viewer:i32@[ebp+8] (the computer player whose view is built, 0 to 6) |
| Returns | none |
| Reads | 0x47724c-0x477260:i32 five 0 values copied as the start of the per-terrain counts (the address is used as a number); 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end); 0x4f2aec:territory record 1 (the address is used as a number for the loop start); 0x497f1c:i32 building cost table, 11 amounts per building type (44 bytes), the first being the credit cost; territory+0x20:i8 owner; territory+0x21:i8 terrain (0 ocean, 1 plains, 2 forest, 3 swamp, 4 mountains); territory+0x30:i16 colonists; territory+0x144:u8 bonus square flag of square 0 (+ 32 x square); territory+0x154:ptr building of square 0 (+ 32 x square; only the anchor square holds it); territory+0x656:u16 worth (second pass); building+0x4:i8 building type |
| Writes | territory+0x656:u16 worth of the territory in the viewer's view |
| Random | none |
| Calls | none |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | buildings.csv |
| Tests |  |

## What it does

Sets every territory's worth (+ 0x656, 16 bits): its colonists (+ 0x30); for each of the viewer's territories with colonists, plus for each square holding a building the building type's credit cost (table 0x497f1c) and 200 more when the square is a bonus square (+ 0x144 + 32 x square). A second pass adds 250 x (5 - n) to each of the viewer's territories with colonists when n, the number of the viewer's territories with colonists of the same terrain (+ 0x21, counted in the first pass), is below 5.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x4205fb-0x420603
i32 territories_of_terrain[5] = copy of the 5 32-bit numbers at 0x47724c (all 0)     # local_0x14, per terrain 0 to 4 the viewer's territories with colonists ; 0x420604-0x420611
ptr territory = 0x4f2aec     # territory record 1 (territory n at 0x4f241e + 0x6ce x n) ; 0x420613
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; signed product, lower 32 bits kept; the first test is reached by the jump ; 0x420618, 0x42067d-0x420692
    i32 worth = sx16(i16[territory + 0x30])     # colonists      ; 0x42061a
    if sx8(i8[territory + 0x20]) == argument 1     # owner is the viewer ; 0x42061e-0x420625
        if u16[territory + 0x30] != 0     # it has colonists      ; 0x420627-0x42062c
            territories_of_terrain[sx8(i8[territory + 0x21])] = territories_of_terrain[sx8(i8[territory + 0x21])] + 1     # terrain ; 0x42062e-0x420632
            i32 square = 0                                       ; 0x420636
            while square < 0x24 (signed)     # squares 0 to 35; tested at the end of each pass; the first pass always runs ; 0x42066c-0x42066f
                ptr building = u32[territory + 0x154 + square * 32]     # building of the square; only its anchor square holds it ; 0x420638-0x42063d
                if building != 0                                 ; 0x420644-0x420646
                    worth = worth + i32[0x497f1c + sx8(i8[building + 0x4]) * 44]     # building cost table, first of the 11 amounts of the type: its credit cost ; 0x420648-0x42064f
                    if u8[territory + 0x144 + square * 32] != 0     # bonus square ; 0x420656-0x420663
                        worth = worth + 200                      ; 0x420665
                    end
                end
                square = square + 1                              ; 0x42066b
            end
        end
    end
    u16[territory + 0x656] = trunc16(worth)     # worth of the territory in the viewer's view ; 0x420671
    territory = territory + 0x6ce                                ; 0x420678
end
territory = 0x4f2aec     # territory record 1                    ; 0x420694
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # the first test is reached by the jump ; 0x420699, 0x4206d5-0x4206ea
    if sx8(i8[territory + 0x20]) == argument 1     # owner is the viewer ; 0x42069b-0x4206a2
        if u16[territory + 0x30] != 0     # it has colonists      ; 0x4206a4-0x4206a9
            if territories_of_terrain[sx8(i8[territory + 0x21])] < 5 (signed)     # few territories of this terrain ; 0x4206ab-0x4206b4
                i32 bonus = (5 - territories_of_terrain[sx8(i8[territory + 0x21])]) * 250     # signed, lower 32 bits kept ; 0x4206b6-0x4206c3
                u16[territory + 0x656] = trunc16(u16[territory + 0x656] + trunc16(bonus))     ; 0x4206c9
            end
        end
    end
    territory = territory + 0x6ce                                ; 0x4206d0
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x4206ec-0x4206f2
```
