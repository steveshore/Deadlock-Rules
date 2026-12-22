# 0x41f9a0 ComputerPlayerRegionRecordsCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f9a0 |
| Name | ComputerPlayerRegionRecordsCount |
| Range | 0x41f9a0-0x41fac4 292 sha256:0aebce9974eec4b0fe69410f4400b9cf9a648943163b7edd44d4855fc3ca298d |
| System | 12 |
| File | 12_computer_players/0x41f9a0_ComputerPlayerRegionRecordsCount.md |
| Status | written |
| Build order | 16 |
| Tracker | 709 |
| Rules | F33.15 (.458763) |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (the computer player p whose view is built, 0 to 6; only passed on to ComputerPlayerRegionNeighborsCount 0x41f7ee) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end); 0x4f2aec:territory record 1 (the address is used as a number for the loop start); territory + 0x5d8 (i8 land group number, -1 none), + 0x22 (i8 continent number), + 0x20 (i8 owner, -1 none), + 0x30 (u16 colonists), + 0x21 (i8 terrain), + 0x154 + 32 x square (ptr building, 36 squares, held by the anchor square only); building + 0x4 (i8 building type); 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4); summary + 0x4c (i32 net change per turn of resource r at + 4 x r, 0 to 10, low 16 bits used; the summary is local_0x78, filled by 0x43f3b8) |
| Writes | 0x4bb938-0x4bc678:region records, 32 x 0x6a bytes, region r at 0x4bb938 + 0x6a x r, each set to 0 first (memset 0x45f34c); 0x4bb938+0x0:u16 continent number (-1 at the start, then the continent of the group's last territory in map order); 0x4bb93a:u16 region number r (region + 0x2); 0x4bb93c:u16 owner (region + 0x4; -1 at the start, then the owner of the group's last territory in map order); region + 0x6 (u16 territories), + 0x8 (u16 territories by terrain, at + 2 x terrain), + 0x30 (u16 buildings), + 0x34 (u16 buildings by family, at + 2 x family), + 0x32 (u16 colonists), + 0x52 (u16 net change per turn of resource r at + 2 x r, 11 entries, entry 0 always 0); all sums wrap at 16 bits; local_0x78 (0x78 bytes, set to 0 for each territory) |
| Random | none |
| Calls | 0x45f34c; 0x43f3b8 ColonySummaryAddTerritory; 0x41f7ee ComputerPlayerRegionNeighborsCount |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | buildings.csv |
| Tests |  |

## What it does

Region records (spec F33.15 .458763): clears the 32 region records (number r, continent and owner -1), then for each territory 1 to the territory count in a land group (+0x5d8) adds it into its group's record: continent and owner (the last territory's), territories, territories by terrain, colonists, buildings and buildings by family (each building once, by its anchor square), and the net change per turn of each resource from the summary 0x43f3b8 fills for that territory alone; last it counts the regions' neighbors (ComputerPlayerRegionNeighborsCount 0x41f7ee(p)).

## How it is used

The step of the territory counts 0x4206f5 after the land groups 0x41f6e7 (F33.10) and before ComputerPlayerSeenUnitStrengthsCount 0x41ffd9.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x78; push ebx; push esi ; 0x41f9a0-0x41f9a7
# argument 1 is the computer player p whose view is built; only the neighbor count 0x41f7ee uses it
# local_0x78 is a 0x78-byte summary that 0x43f3b8 fills; its 11 32-bit values at [ebp-0x2c] (summary + 0x4c) are the net changes per turn
i32 region_number = 0     # ebx                                  ; 0x41f9a8
while region_number < 0x20 (signed)     # 32 region records; tested at the end of each pass; the first pass always runs ; 0x41f9e6-0x41f9e9
    call 0x45f34c(0x4bb938 + region_number * 0x6a, 0, 0x6a)     # memset (cdecl): the region record to 0; imul keeps the lower 32 bits ; 0x41f9aa-0x41f9bd
    u16[0x4bb93a + region_number * 0x35 * 2] = trunc16(region_number)     # region + 0x2 region number ; 0x41f9c0-0x41f9c3
    u16[0x4bb938 + region_number * 0x35 * 2] = 0xffff     # region + 0x0 continent, -1 none ; 0x41f9cb-0x41f9ce
    u16[0x4bb93c + region_number * 0x35 * 2] = 0xffff     # region + 0x4 owner, -1 none ; 0x41f9d8-0x41f9db
    region_number = region_number + 1                            ; 0x41f9e5
end
ptr territory = 0x4f2aec     # territory record 1 (ebx)          ; 0x41f9eb
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; imul keeps the lower 32 bits; tested first (the code jumps to the test) ; 0x41f9f0, 0x41fa99-0x41faae
    if sx8(i8[territory + 0x5d8]) + 1 != 0     # in a land group (-1 none) ; 0x41f9f5-0x41f9fd
        ptr region = sx8(i8[territory + 0x5d8]) * 0x6a + 0x4bb938     # region record of the land group (esi); imul keeps the lower 32 bits ; 0x41fa03-0x41fa0d
        u16[region + 0x0] = trunc16(sx8(i8[territory + 0x22]))     # continent number; the group's last territory in map order sets it ; 0x41fa13-0x41fa17
        u16[region + 0x4] = trunc16(sx8(i8[territory + 0x20]))     # owner; set the same way ; 0x41fa1a-0x41fa1e
        u16[region + 0x6] = trunc16(u16[region + 0x6] + 1)     # territories ; 0x41fa22
        u16[region + 0x32] = trunc16(u16[region + 0x32] + u16[territory + 0x30])     # colonists ; 0x41fa26-0x41fa2a
        i32 terrain = sx8(i8[territory + 0x21])                   ; 0x41fa2e
        u16[region + 0x8 + terrain * 2] = trunc16(u16[region + 0x8 + terrain * 2] + 1)     # territories by terrain ; 0x41fa32
        i32 square = 0     # eax                                 ; 0x41fa37
        while square < 0x24 (signed)     # 36 squares; tested at the end of each pass; the first pass always runs ; 0x41fa62-0x41fa65
            ptr building = u32[territory + (square << 5) + 0x154]     # building pointer, held by the anchor square only ; 0x41fa39-0x41fa3e
            if building != 0                                     ; 0x41fa45-0x41fa47
                u16[region + 0x30] = trunc16(u16[region + 0x30] + 1)     # buildings ; 0x41fa49
                i32 family = sx8(i8[0x4979ab + sx8(i8[building + 0x4]) * 40])     # building table byte 7 family of the building's type ; 0x41fa4d-0x41fa54
                u16[region + 0x34 + family * 2] = trunc16(u16[region + 0x34 + family * 2] + 1)     # buildings by family ; 0x41fa5c
            end
            square = square + 1                                  ; 0x41fa61
        end
        call 0x45f34c(address of local_0x78, 0, 0x78)     # memset (cdecl): the summary to 0 ; 0x41fa67-0x41fa74
        ColonySummaryAddTerritory 0x43f3b8(territory, address of local_0x78)     # add the territory into the summary (stdcall; it also recomputes the territory's forecast + 0x69c and wanted amounts + 0x670) ; 0x41fa77-0x41fa7c
        i32 resource = 0     # eax                               ; 0x41fa81
        while resource < 0xb (signed)     # 11 entries; tested at the end of each pass; the first pass always runs ; 0x41fa8e-0x41fa91
            u16 change = u16[ebp + resource * 4 - 0x2c]     # low 16 bits of summary 32-bit value 0x4c + 4 x resource, the net change per turn ; 0x41fa83
            u16[region + 0x52 + resource * 2] = trunc16(u16[region + 0x52 + resource * 2] + change)     # net change by resource; entry 0 gets 0 ; 0x41fa88
            resource = resource + 1                              ; 0x41fa8d
        end
    end
    territory = territory + 0x6ce     # next territory record    ; 0x41fa93
end
ComputerPlayerRegionNeighborsCount 0x41f7ee(argument 1)     # the neighbor counts and masks of every region ; 0x41fab4-0x41fab7
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4             ; 0x41fabc-0x41fac1
```
