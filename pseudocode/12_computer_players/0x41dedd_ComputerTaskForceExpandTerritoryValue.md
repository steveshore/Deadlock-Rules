# 0x41dedd ComputerTaskForceExpandTerritoryValue
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41dedd |
| Name | ComputerTaskForceExpandTerritoryValue |
| Range | 0x41dedd-0x41df7a 157 sha256:45e1cad520a1859c0207230df4612d4f086c1aef5be58385de809e902fa4df6c |
| System | 12 |
| File | 12_computer_players/0x41dedd_ComputerTaskForceExpandTerritoryValue.md |
| Status | written |
| Build order | 3 |
| Tracker | 676 |
| Rules | F33.8 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); purpose:i32@[ebp+0xc] (Expand purpose 0 to 5: 0 housing, 1 farm for food, 2 farm for wood, 3 mine for iron, 4 Nuclear Plant for energy, 5 mine for endurium) |
| Returns | i32@eax the territory's value for an Expand task force of that purpose: 0 when the territory has an owner; else the site value of its best square for the purpose's building (for housing an unset stack slot of the square score whenever a square is free) + 1 per square with a bonus + 1 per building + 5 more per City Center or Native Shrine |
| Reads | 0x4771a8:i16 building type by Expand purpose (6 values: 1, 4, 4, 7, 10, 7); 0x4771b4:i16 bar code by Expand purpose (6 values: -1, 12 food, 13 wood, 3 iron, 15 energy, 4 endurium); territory + 0x20 (i8 owner, -1 none), + 0x144 + 32 x square (u8 square bonus, squares 0 to 35), + 0x154 + 32 x square (ptr building record, in its anchor square only); building + 0x5 (i8 family: 9 City Center, 11 Native Shrine) |
| Writes | none |
| Random | none |
| Calls | 0x412f75 ComputerPlayerBuildingSiteScore |
| Called by | 0x41df7a ComputerTaskForceExpandTargetFind |
| Data | computer_players.json#tables.expand_purposes |
| Tests |  |

## What it does

Values an unowned territory for an Expand task force (spec F33.8 .301634): the site value the square score 0x412f75 gives for the purpose's building type and bar code (the yield of its best square, 0 when no square is free; its own score is dropped), plus 1 for each of the 36 squares with a bonus byte, 1 for each building and 5 more for each City Center (family 9) or Native Shrine (family 11). A territory with an owner is worth 0. For housing (purpose 0, bar code -1) the square score never sets the site value of its best square, so whenever a square is free the value starts from whatever 32-bit value its unset stack slot holds (what that was in recorded turns: 0x412f75).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx    ; 0x41dedd-0x41dee3
i32 purpose = argument 2     # Expand purpose 0 to 5         ; 0x41dee4
ptr territory = argument 1                                   ; 0x41dee7
i32 value = 0     # the stack slot [ebp-4]; the square score's site-value output goes here ; 0x41deea-0x41deec
if sx8(i8[territory + 0x20]) + 1 == 0     # owner -1: unowned; any other owner returns 0 ; 0x41deef-0x41def4
    i32 building_type = sx16(i16[0x4771a8 + purpose * 2])     # expand purposes, building type: 1 Housing, 4 Farm, 4 Farm, 7 Surface Mine, 10 Nuclear Plant, 7 Surface Mine ; 0x41def6
    i32 site_purpose = sx16(i16[0x4771b4 + purpose * 2])     # expand purposes, bar code: -1 none, 12 food, 13 wood, 3 iron, 15 energy, 4 endurium ; 0x41defe
    i32 best_square     # the stack slot [ebp-8]: the best-square output, never read here ; 0x41df06-0x41df0d
    ComputerPlayerBuildingSiteScore 0x412f75(territory, building_type, site_purpose, address of best_square, address of value)     # pushes of value's and best_square's addresses at 0x41df06-0x41df0d ; 0x41df0e-0x41df11
    # the call overwrites value with the site value of its best square (its own stack slot [ebp-0x1c], set to 0 at its start, so 0 when no square is free)
    # housing (purpose 0, bar code -1): the square score never sets its stack slot [ebp-0x18], which it copies into [ebp-0x1c] for the best square (0x4134fa), so whenever a square is free value starts from whatever 32-bit value that unset stack slot holds (F33.8 .301634)
    # the square score's own result in eax is dropped
    i32 square = 0                                           ; 0x41df16
    while square < 0x24 (signed)     # the 36 squares; tested at the end of each pass; the first pass always runs ; 0x41df6b-0x41df6e
        if u8[territory + 0x144 + square * 32] != 0, value = value + 1     # square bonus byte: the square holds something ; 0x41df18-0x41df27
        ptr building = u32[territory + 0x154 + square * 32]     # building record, kept in its anchor square only ; 0x41df2a-0x41df2c
        if building != 0                                     ; 0x41df2f-0x41df37
            value = value + 1     # one per building         ; 0x41df39
            i32 family = sx8(i8[building + 0x5])     # building family ; 0x41df3c-0x41df48
            if family == 9 or sx8(i8[building + 0x5]) == 0xb     # City Center or Native Shrine; the pointer and family are read again for the second test ; 0x41df4c-0x41df64
                value = value + 5                            ; 0x41df66
            end
        end
        square = square + 1                                  ; 0x41df6a
    end
end
return value                                                 ; 0x41df70
frame pop ebx; pop ecx; pop ecx; pop ebp; ret 8              ; 0x41df73-0x41df77
```
