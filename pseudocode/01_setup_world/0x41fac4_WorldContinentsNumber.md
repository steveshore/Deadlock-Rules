# 0x41fac4 WorldContinentsNumber
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41fac4 |
| Name | WorldContinentsNumber |
| Range | 0x41fac4-0x41fbd8 276 sha256:a63c04cb8a6fae6c652f173e2457389bc6059b905592e4082358afdcea9074d7 |
| System | 1 |
| File | 01_setup_world/0x41fac4_WorldContinentsNumber.md |
| Status | written |
| Build order | 4 |
| Tracker | 710 |
| Rules | F18.2 |
| Arguments | cdecl; none |
| Returns | i32@eax the number of continents numbered (0 or more; may pass 32), or 0 after an illegal continent connection |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop start and end); territory+0x1d:u8 bit 0 the unused flag (flag 0x100 of + 0x1c), bit 0x10 the reached flag (flag 0x1000 of + 0x1c, set by 0x422f48); territory+0x21:u8 terrain (0 ocean); territory+0x22:i8 continent number (-1 none); territory+0x7e:u8 world cell count; 0x4772b2:address text 'A continent connection was illegal. THIS IS A FATAL ERROR: The game will crash! ...' (the address is used as a number); 0x477321:address text 'Error: Too many continents on the world.' (the address is used as a number) |
| Writes | 0x4b8f78-0x4bb938:continent records, 32 x 0x14e bytes, all cleared; territory+0x22:i8 continent number (-1 in records 0 to the territory count, then the continent number of each territory reached) |
| Random | none |
| Calls | 0x45f34c; 0x422f48 ReachableTerritoriesSearch; 0x430287 DebugLogMessageWrite |
| Called by | 0x43c170 WorldTerritoryRecordsBuild |
| Data | none |
| Tests |  |

## What it does

Numbers the continents (F18.2): clears the 32 continent records, sets the continent number (+0x22) of territory records 0 to the territory count to -1, then for each territory 1 to the count that has world cells, is in use and has no number yet, floods from it with ReachableTerritoriesSearch 0x422f48 (budget 500, player -1, flag 0x1000; sea mode 2 for an ocean, ground mode 1 for land) and gives every reached record from the start territory up to the count that has no number the next continent number. Returns the count of continents; it returns 0 at once, after a DEBUG.TXT line, when a reached in-use territory already has a number, and logs 'Too many continents' each time the count reaches 32 or more but goes on.

## How it is used

Called once by the territory records step 0x43c170, which stores the result as the continent count 0x571db4 and then calls WorldContinentLinksBuild 0x41fbd8.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x41fac4-0x41fac9
ptr records = 0x4f241e     # territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n ; 0x41faca
i32 continent_count = 0     # also the number the next continent gets ; 0x41facf
call 0x45f34c(0x4b8f78, 0, 0x29c0)     # C runtime memset: clear the 32 continent records of 0x14e bytes ; 0x41fad1-0x41fae2

# every territory record 0 to the territory count (both included): no continent yet
ptr territory = records                                          ; 0x41fae5
go to clear_test                                                 ; 0x41fae7
clear_loop: i8[territory + 0x22] continent_number = -1           ; 0x41fae9
territory = territory + 0x6ce                                    ; 0x41faed
clear_test: if territory <= records + sx16(i16[0x47fb68] territory_count) * 0x6ce (unsigned), go to clear_loop     # product signed, low 32 bits ; 0x41faf3-0x41fb04

# territories 1 to the territory count: each one with world cells, in use and not yet numbered starts a new continent
territory = records + 0x6ce     # territory 1                    ; 0x41fb06
go to start_test                                                 ; 0x41fb0c
start_loop: if u8[territory + 0x7e] world_cell_count != 0        ; 0x41fb11-0x41fb15
{
    if (u8[territory + 0x1d] & 1) == 0     # not unused (flag 0x100 of + 0x1c) ; 0x41fb1b-0x41fb1f
    {
        if sx8(i8[territory + 0x22]) + 1 == 0     # continent number still -1 ; 0x41fb25-0x41fb2a
        {
            if u8[territory + 0x21] terrain == 0     # ocean: flood the sea ; 0x41fb30-0x41fb34
            {
                ReachableTerritoriesSearch 0x422f48(territory, 500, 2 sea, -1 no player, 0x1000 flag)     # sets flag 0x1000 in each territory reached ; 0x41fb36-0x41fb45
                go to number                                     ; 0x41fb4a
            }
            else
            {
                ReachableTerritoriesSearch 0x422f48(territory, 500, 1 ground, -1 no player, 0x1000 flag)     # land: flood the land ; 0x41fb4c-0x41fb5b
            }
            # each record from the start territory to the territory count that the flood reached gets this continent's number
            number: ptr reached = territory     # the scan starts at the start territory, not at record 0 ; 0x41fb60
            go to reached_test                                   ; 0x41fb62
            reached_loop: if (u8[reached + 0x1d] & 0x10) != 0     # flag 0x1000 of + 0x1c: reached ; 0x41fb64-0x41fb68
            {
                if sx8(i8[reached + 0x22]) + 1 == 0     # not yet numbered ; 0x41fb6a-0x41fb6f
                {
                    i8[reached + 0x22] = trunc8(continent_count) ; 0x41fb71-0x41fb73
                    go to reached_next                           ; 0x41fb76
                }
                if (u8[reached + 0x1d] & 1) == 0     # in use and already on a continent ; 0x41fb78-0x41fb7c
                {
                    DebugLogMessageWrite 0x430287(0x4772b2)     # DEBUG.TXT line "A continent connection was illegal. THIS IS A FATAL ERROR: The game will crash! ..." ; 0x41fb7e-0x41fb83
                    return 0     # the count of continents is 0      ; 0x41fb88-0x41fb8a
                }
            }
            reached_next: reached = reached + 0x6ce              ; 0x41fb8c
            reached_test: if reached <= records + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to reached_loop ; 0x41fb91-0x41fba2
            continent_count = continent_count + 1                ; 0x41fba4
            if continent_count >= 32 (signed)                    ; 0x41fba5-0x41fba8
            {
                DebugLogMessageWrite 0x430287(0x477321)     # DEBUG.TXT line "Error: Too many continents on the world."; the numbering goes on ; 0x41fbaa-0x41fbaf
            }
        }
    }
}
territory = territory + 0x6ce                                    ; 0x41fbb4
start_test: if territory <= records + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to start_loop ; 0x41fbba-0x41fbcb
return continent_count                                           ; 0x41fbd1
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x41fbd3-0x41fbd7
```
