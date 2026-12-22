# 0x412944 ComputerPlayerUpkeepOfUnfinishedOrSwitchedOffBuildings
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412944 |
| Name | ComputerPlayerUpkeepOfUnfinishedOrSwitchedOffBuildings |
| Range | 0x412944-0x4129a9 101 sha256:454451d3fa074da2629729679c62aa8861923adbf76e1cac125398f75e90f925 |
| System | 12 |
| File | 12_computer_players/0x412944_ComputerPlayerUpkeepOfUnfinishedOrSwitchedOffBuildings.md |
| Status | written |
| Build order | 0 |
| Tracker | 484 |
| Rules | F33.6 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | i32@eax total energy upkeep of the buildings in the player's territories that are unfinished or switched off (0 or more) |
| Reads | 0x521e3e building records, 1,000 of 0x114 bytes: building + 0x2:u8 flags (0x2 all materials received, 0x4 switched on), + 0x4:u8 type (0 = record not in use), + 0x8:i16 territory, + 0x14:u16 labor left; 0x56545e: end of the building records (the first unit record), the loop bound only; 0x4f241e territory records, 0x6ce bytes each: territory + 0x20:i8 owner; 0x4979b0:i8 building table + 0xc energy upkeep (40 bytes per type; low byte only) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x412aa2 ComputerPlayerBudgetAllocate |
| Data | buildings.csv |
| Tests | T3-0x412944-01 |

## What it does

Adds up the energy upkeep (building table + 0xc) of every building in a territory the player owns that is unfinished (labor left, or not all materials received) or switched off (spec F33.6 .315443).

## How it is used

The allocator 0x412aa2 (0x412b15) subtracts it from the power still needed before power plants are staffed (0x416c7c).

## Pseudocode

```
frame push ebp; mov ebp, esp; push esi                           ; 0x412944-0x412947
i32 player = argument 1                                          ; 0x412948
i32 upkeep_total = 0                                             ; 0x41294b
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes ; 0x41294d
while building < 0x56545e (unsigned)     # end of the building records; the code jumps to this test first ; 0x412952, 0x41299b-0x4129a0
    if u8[building + 0x4] != 0     # type; 0 = record not in use ; 0x412954-0x412958
        if u16[building + 0x14] != 0 or (u8[building + 0x2] & 2) == 0 or (u8[building + 0x2] & 4) == 0     # labor left; all materials received; switched on ; 0x41295a-0x41296b
            i32 territory_owner = sx8(i8[0x4f241e + sx16(i16[building + 0x8]) * 0x6ce + 0x20])     # owner of the building's territory (signed product, lower 32 bits kept) ; 0x41296d-0x41297d
            if territory_owner == player                         ; 0x412981-0x412983
                upkeep_total = upkeep_total + sx8(i8[0x4979b0 + sx8(i8[building + 0x4]) * 40])     # building table energy upkeep (+0xc), low byte only ; 0x412985-0x412994
            end
        end
    end
    building = building + 0x114                                  ; 0x412996
end
return upkeep_total                                              ; 0x4129a2
frame pop esi; pop ebp; ret 4                                    ; 0x4129a4-0x4129a6
```
