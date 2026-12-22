# 0x4204ff ComputerPlayerContinentHighestPlayerStrengthsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4204ff |
| Name | ComputerPlayerContinentHighestPlayerStrengthsSet |
| Range | 0x4204ff-0x420567 104 sha256:b6d212d6c2b35a27f016f5846d31aacdfd8b5a4d3ce4380a8b4f32a5aa806bad |
| System | 12 |
| File | 12_computer_players/0x4204ff_ComputerPlayerContinentHighestPlayerStrengthsSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 719 |
| Rules |  + F33.15 |
| Arguments | stdcall ret 4; players:u32@[ebp+8] (mask of players, bit q = player q; the caller passes 0x7f without the viewer's bit) |
| Returns | none |
| Reads | 0x4b8f78:continent records, 32 x 0x14e bytes, continent c at 0x4b8f78 + 0x14e x c (the address is used as a number); 0x4bb938:end of the continent records (0x4b8f78 + 32 x 0x14e; the address is used as a number for the loop end); 0x4b8f78+0x106:i32 ground and sea unit strength per player (7 x 4 bytes); 0x4b8f78+0x122:i32 unit strength of all units per player (7 x 4 bytes) |
| Writes | 0x4b8f78+0x146:i32 highest ground and sea unit strength among the players of the mask; 0x4b8f78+0x14a:i32 highest unit strength of all units among the players of the mask |
| Random | none |
| Calls | none |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | none |
| Tests |  |

## What it does

For each of the 32 continent records, sets + 0x146 to the highest ground and sea unit strength (+ 0x106 + 4q) and + 0x14a to the highest strength of all units (+ 0x122 + 4q) among the players q 0 to 6 whose bit is in the mask, each starting from 0 (signed comparisons). Both are written on every pass of the player loop, so the last pass leaves the maximum.

## How it is used

Called by the territory counts 0x4206f5 with the mask 0x7f minus the viewer's bit, so the values are the strongest other player's; only the debug continent text 0x420f5c reads them.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4204ff-0x420504
ptr record = 0x4b8f78     # continent record 0; 32 records of 0x14e bytes end at 0x4bb938 ; 0x420505
while record < 0x4bb938 (unsigned)     # the first test is reached by the jump ; 0x42050a, 0x420558-0x42055e
    i32 highest_ground_and_sea = 0                               ; 0x42050c
    i32 highest_all_units = 0                                    ; 0x42050e
    i32 player = 0                                               ; 0x420510
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42054d-0x420550
        if (argument 1 & (1 << player)) != 0     # player mask: every player but the viewer ; 0x420512-0x42051e
            if highest_ground_and_sea < i32[record + 0x106 + player * 4] (signed)     # ground and sea unit strength of the player ; 0x420520-0x420527
                highest_ground_and_sea = i32[record + 0x106 + player * 4]     ; 0x420529
            end
            if highest_all_units < i32[record + 0x122 + player * 4] (signed)     # all unit strength of the player ; 0x420530-0x420537
                highest_all_units = i32[record + 0x122 + player * 4]     ; 0x420539
            end
        end
        u32[record + 0x146] = highest_ground_and_sea     # written on every pass; the last pass leaves the maximum ; 0x420540
        u32[record + 0x14a] = highest_all_units                  ; 0x420546
        player = player + 1                                      ; 0x42054c
    end
    record = record + 0x14e                                      ; 0x420552
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x420560-0x420564
```
