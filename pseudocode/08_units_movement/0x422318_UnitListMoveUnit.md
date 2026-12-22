# 0x422318 UnitListMoveUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422318 |
| Name | UnitListMoveUnit |
| Range | 0x422318-0x4223ae 150 sha256:51c0af9daeafe23b3094755d02604bd6d99212092f3f866c9de11767848a6cba |
| System | 8 |
| File | 08_units_movement/0x422318_UnitListMoveUnit.md |
| Status | written |
| Build order | 5 |
| Tracker | 761 |
| Rules | F12.1 + F27.7 |
| Arguments | stdcall ret 0x10; unit:ptr@[ebp+8] (unit record); territory:ptr@[ebp+0xc] (territory record whose list the unit joins); from_list:ptr@[ebp+0x10] (address of the list head that holds the unit, territory + 0x76 defenders or + 0x7a invaders); to_list:ptr@[ebp+0x14] (address of the list head the unit joins) |
| Returns | i32@eax 1 when the unit was moved or the two lists are the same, 0 when from_list does not hold the unit |
| Reads | 0x477c69:text DEBUG.TXT line 'Re-Linking an invalid ARMY.'; from_list + 0 (ptr first unit); to_list + 0 (ptr first unit); entry + 0x54 (ptr next unit); unit + 0x54 (ptr next), + 0x58 (ptr previous) |
| Writes | previous unit + 0x54 (ptr next); next unit + 0x58 (ptr previous); from_list + 0 (ptr first unit, when the unit was first); to_list's old first unit + 0x58 (ptr previous = the unit); unit + 0x54 (ptr next = to_list's old first unit), + 0x58 (ptr previous = 0), + 0x3c (ptr territory); to_list + 0 (ptr first unit = the unit); DEBUG.TXT through 0x430287 |
| Random | none |
| Calls | 0x422029 UnitListValidateAll; 0x430287 DebugLogMessageWrite |
| Called by | 0x4224ef TransportCargoMoveWithTransport; 0x422886 UnitMoveToTerritory; 0x4232da TerritoryCleanUpAfterBattle; 0x42351d TerritoryUnitPlacementCheck; 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x451365 MissionPassResultsApply |
| Data | none |
| Tests | T3-0x422318-01 |

## What it does

Moves a unit from one unit list to the front of another and sets its territory (+ 0x3c) to the given territory (spec F12.1); gives 1. When the two lists are the same it gives 1 and changes nothing; when from_list does not hold the unit it writes 'Re-Linking an invalid ARMY.' to DEBUG.TXT and gives 0. The unit lists are checked before and after (0x422029, tests 6 and 7).

## How it is used

Moves units between territories' defender (+ 0x76) and invader (+ 0x7a) lists: moves (F12.1), boarding (0x4224ef moves the cargo too), the after-battle and placement checks (0x4232da, 0x42351d, 0x42c88a) and Transfer (0x451365, F27.7).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x422318-0x42231d
ptr to_list = argument 4     # address of the list head the unit joins ; 0x42231e
ptr from_list = argument 3     # address of the list head that holds the unit ; 0x422321
ptr unit = argument 1                                            ; 0x422324
if to_list == from_list                                          ; 0x422327-0x422329
    return 1     # nothing moves and unit + 0x3c is not written; jumps to the frame exit ; 0x42232b-0x422330
end
UnitListValidateAll 0x422029(6)     # unit list check, test 6 ; 0x422332-0x422334
ptr entry = u32[from_list]     # first unit of the list          ; 0x422339
while entry != 0     # tested before the first pass at 0x42233b-0x42233d and after each pass at 0x422397-0x422399 ; 0x42233b-0x42233d, 0x422397-0x422399
    if unit == entry                                             ; 0x42233f-0x422341
        if u32[unit + 0x58] != 0, u32[u32[unit + 0x58] + 0x54] = u32[unit + 0x54]     # the previous unit's next skips the unit ; 0x422343-0x42234f
        if u32[unit + 0x54] != 0, u32[u32[unit + 0x54] + 0x58] = u32[unit + 0x58]     # the next unit's previous skips the unit ; 0x422352-0x42235e
        if unit == u32[from_list], u32[from_list] = u32[unit + 0x54]     # the unit was the list's first ; 0x422361-0x422368
        if u32[to_list] != 0, u32[u32[to_list] + 0x58] = unit     # the old first unit's previous = the unit ; 0x42236a-0x422371
        u32[unit + 0x54] = u32[to_list]     # next = the old first unit, or 0 ; 0x422374-0x422376
        u32[unit + 0x58] = 0                                     ; 0x422379-0x42237b
        u32[to_list] = unit     # the unit becomes the first of the new list ; 0x42237e
        u32[unit + 0x3c] = argument 2     # territory whose list holds the unit ; 0x422380-0x422383
        UnitListValidateAll 0x422029(7)     # unit list check, test 7 ; 0x422386-0x422388
        return 1     # jumps to the frame exit                   ; 0x42238d-0x422392
    end
    entry = u32[entry + 0x54]     # next unit of the list        ; 0x422394
end
DebugLogMessageWrite 0x430287(0x477c69)     # DEBUG.TXT line 'Re-Linking an invalid ARMY.' ; 0x42239b-0x4223a0
return 0                                                         ; 0x4223a5
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x4223a7-0x4223ab
```
