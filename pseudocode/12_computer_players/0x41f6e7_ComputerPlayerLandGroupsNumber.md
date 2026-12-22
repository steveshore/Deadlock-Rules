# 0x41f6e7 ComputerPlayerLandGroupsNumber
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f6e7 |
| Name | ComputerPlayerLandGroupsNumber |
| Range | 0x41f6e7-0x41f7ee 263 sha256:2cd3183899fa9cf31c07790c209cf33db4edaadadd6e93972920d0e3160d3aa2 |
| System | 12 |
| File | 12_computer_players/0x41f6e7_ComputerPlayerLandGroupsNumber.md |
| Status | written |
| Build order | 2 |
| Tracker | 707 |
| Rules | F33.10 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number 0 to 6; picks the search mark bit 0x1000 << player of territory + 0x1c) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number: start of the reset loop and end of every loop at record territory count); 0x4f2aec:territory record 1 (the address is used as a number: start of the group loop); territory+0x20:i8 owner (-1 none); territory+0x5d8:i8 land group number (-1 none); territory+0x21:u8 terrain (0 ocean); territory+0x7e:u8 world cell count (0 = not in use); territory+0x1d:u8 bit 0 the unusable flag (flag 0x100 of + 0x1c); territory+0x1c:u32 flags (bit 0x1000 << player the search mark, set by 0x41f65e) |
| Writes | territory+0x5d8:i8 land group number: -1 in records 0 to territory count, then the group number 0 to 31 in every territory of each group |
| Random | none |
| Calls | 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x41f65e ComputerPlayerLandGroupTerritoriesMark; 0x430287 DebugLogMessageWrite |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | none |
| Tests |  |

## What it does

Numbers the connected groups of land territories (spec F33.10 .314877): clears every territory's land group number (+ 0x5d8) to -1, then goes through territories 1 to the territory count, and each one that has an owner, is in no group yet, is land, is in use and is not an unusable slot starts the next group: the search mark of the player is cleared everywhere (0x4350f5), the flood fill 0x41f65e marks the territories joined to it by land of the same owner, and every marked territory from the start territory on gets the group number. It stops after 32 groups (numbers 0 to 31); a marked territory already in a group and usable only writes 'A region connection was illegal.' to DEBUG.TXT (0x430287).

## How it is used

Called once per computer player turn by 0x4206f5 with that player, after ComputerPlayerContinentCountsReset 0x41fe57 and before 0x41f9a0, which fills the region records 0x4bb938 from the groups.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x41f6e7-0x41f6ed
i32 player = argument 1     # player number 0 to 6: picks the search mark bit 0x1000 << player of territory + 0x1c ; 0x41f6ee
i32 group = 0     # local_0x4: the next land group number       ; 0x41f6f1-0x41f6f3
ptr territory = 0x4f241e     # territory records, 0x6ce bytes each, from record 0 ; 0x41f6f6
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # tested first (the jump at 0x41f6fb); records 0 to territory count ; 0x41f6fb, 0x41f70a-0x41f71f
    i8[territory + 0x5d8] = -1     # land group number: none    ; 0x41f6fd
    territory = territory + 0x6ce                                ; 0x41f704
end
territory = 0x4f2aec     # territory record 1                    ; 0x41f721
while group < 32 (signed) and territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # tested first (the jump at 0x41f726) ; 0x41f726, 0x41f7c5-0x41f7e0
    # a new group starts at a territory that has an owner (any player), is in no group yet, is land, is in use and is not an unusable slot
    if sx8(i8[territory + 0x20]) != -1 and sx8(i8[territory + 0x5d8]) == -1 and u8[territory + 0x21] != 0 and u8[territory + 0x7e] != 0 and (u8[territory + 0x1d] & 1) == 0 ; 0x41f72b-0x41f750
        FlagBitsOfAllTerritoriesClear 0x4350f5(0x1000 << player)     # the shift count is taken mod 32 ; 0x41f752-0x41f75c
        ComputerPlayerLandGroupTerritoriesMark 0x41f65e(territory, player)     # marks it and every territory joined to it by land of the same owner ; 0x41f761-0x41f763
        ptr scanned = territory     # the scan starts at the group's first territory, not at record 0 ; 0x41f768
        while scanned <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # tested first (the jump at 0x41f76a) ; 0x41f76a, 0x41f7a5-0x41f7ba
            if (u32[scanned + 0x1c] & (0x1000 << player)) != 0     # marked by the search ; 0x41f76c-0x41f778
                if sx8(i8[scanned + 0x5d8]) == -1                ; 0x41f77a-0x41f782
                    u8[scanned + 0x5d8] = trunc8(group)          ; 0x41f784-0x41f78d
                else
                    if (u8[scanned + 0x1d] & 1) == 0     # already in a group and usable ; 0x41f78f-0x41f793
                        DebugLogMessageWrite 0x430287(0x477290)     # DEBUG.TXT line "A region connection was illegal." ; 0x41f795-0x41f79a
                    end
                end
            end
            scanned = scanned + 0x6ce                            ; 0x41f79f
        end
        group = group + 1                                        ; 0x41f7bc
    end
    territory = territory + 0x6ce                                ; 0x41f7bf
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4         ; 0x41f7e6-0x41f7eb
```
