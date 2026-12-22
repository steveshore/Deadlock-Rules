# 0x42ed4e BattleWaitingListTakeNextActingUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42ed4e |
| Name | BattleWaitingListTakeNextActingUnit |
| Range | 0x42ed4e-0x42ee56 264 sha256:b162bebe4d31ceba12a085462459e73884debefd55d6feaf1c9d61f490f5b544 |
| System | 9 |
| File | 09_battles/0x42ed4e_BattleWaitingListTakeNextActingUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 1000 |
| Rules | F20.2 |
| Arguments | cdecl; none |
| Returns | ptr@eax the battle unit that acts next, taken out of the waiting list; 0 when the list is empty |
| Reads | 0x4d10c8:ptr first battle unit of the phase's waiting list (units whose move or fire countdown is 0, built by the tick 0x42fa99); unit + 0xa (i16 experience), + 0x18 (u8 side: player number), + 0x1e (i16 damage), + 0x34 (ptr next unit in the waiting list); 0x4d10c4:ptr current battle record, + 0x6 (i16 defending player) |
| Writes | 0x4d10c8:ptr first battle unit of the waiting list = the chosen unit's next, when the chosen unit was first; else the unit before the chosen one + 0x34 (ptr next unit in the waiting list) = the chosen unit's next |
| Random | none |
| Calls | 0x423f19 FireDelayOfBattleUnit; 0x423c2d AttackOfBattleUnit |
| Called by | 0x42fa99 BattleTickMoveAndFirePhases |
| Data | battle_tables.json#tables.constants |
| Tests | T3-0x42ed4e-01 |

## What it does

Scores the units of the waiting list in list order against running records (spec F20.2): +32 when its experience is above the highest so far, +16 when its damage is below the lowest so far (starting at 0x4000), +8 for a defender, +4 when its fire delay (0x423f19) is above the longest so far, +2 when its attack (0x423c2d) is above the highest so far (starting at 0xffffffff, so never), every comparison unsigned. It takes the first unit with the highest score (a later unit replaces it only with a strictly higher score) out of the list and returns it.

## How it is used

Called by the battle tick 0x42fa99 in a loop for each phase until the waiting list is empty: in the move phase each unit returned moves (0x42e5ab), in the fire phase each fires (0x42eaec), the fire phase also stopping when the battle is skipped (0x42b7cd). It draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x42ed4e-0x42ed56
# u32[0x4d10c8] waiting_list: first battle unit of this phase's waiting list (units whose countdown is 0), linked by unit + 0x34
ptr chosen = 0                                                     ; 0x42ed57-0x42ed59
ptr previous = 0     # the unit before the one being scored        ; 0x42ed5c-0x42ed5e
ptr chosen_previous = u32[0x4d10c8]     # the unit before the chosen one ; 0x42ed61-0x42ed66
u32 best_score = 0                                                 ; 0x42ed69-0x42ed6b
u32 highest_experience = 0                                         ; 0x42ed6e
u32 lowest_damage = 0x4000                                         ; 0x42ed70
u32 longest_fire_delay = 0                                         ; 0x42ed77-0x42ed79
u32 highest_attack = 0xffffffff     # no attack is above it, so the +2 never applies ; 0x42ed7c
ptr unit = u32[0x4d10c8]                                           ; 0x42ed83
while unit != 0     # tested before the first pass and at the end of each pass ; 0x42ed89-0x42ed8b, 0x42ee18-0x42ee1a
    u32 score = 0                                              ; 0x42ed91
    if highest_experience < sx16(i16[unit + 0xa]) (unsigned)     # experience ; 0x42ed93-0x42ed99
        score = score + 32                                     ; 0x42ed9b
        highest_experience = sx16(i16[unit + 0xa])             ; 0x42ed9e
    end
    if sx16(i16[unit + 0x1e]) < lowest_damage (unsigned)     # damage ; 0x42eda2-0x42eda9
        score = score + 16                                     ; 0x42edab
        lowest_damage = sx16(i16[unit + 0x1e])                 ; 0x42edae-0x42edb2
    end
    if zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x6])     # side is the current battle record's defending player ; 0x42edb5-0x42edce
        score = score + 8                                      ; 0x42edd0
    end
    if FireDelayOfBattleUnit 0x423f19(unit) > longest_fire_delay (unsigned) ; 0x42edd3-0x42eddc
        score = score + 4                                      ; 0x42edde
        longest_fire_delay = FireDelayOfBattleUnit 0x423f19(unit)     # called again ; 0x42ede1-0x42ede7
    end
    if AttackOfBattleUnit 0x423c2d(unit) > highest_attack (unsigned)     # never true ; 0x42edea-0x42edf3
        score = score + 2                                      ; 0x42edf5
        highest_attack = AttackOfBattleUnit 0x423c2d(unit)     # called again ; 0x42edf8-0x42edfe
    end
    if score > best_score (unsigned)     # ties keep the earlier unit ; 0x42ee01-0x42ee04
        best_score = score                                     ; 0x42ee06
        chosen = unit                                          ; 0x42ee09
        chosen_previous = previous                             ; 0x42ee0c-0x42ee0f
    end
    previous = unit                                            ; 0x42ee12
    unit = u32[unit + 0x34]     # next in the waiting list     ; 0x42ee15
end
# take the chosen unit out of the waiting list
if chosen != 0                                                     ; 0x42ee20-0x42ee24
    if chosen == u32[0x4d10c8]                                     ; 0x42ee26-0x42ee2f
        u32[0x4d10c8] = u32[u32[0x4d10c8] + 0x34]     # the list starts at the next unit ; 0x42ee31-0x42ee3e
    else
        u32[chosen_previous + 0x34] = u32[chosen + 0x34]           ; 0x42ee40-0x42ee49
    end
end
return chosen     # 0 when the list is empty                       ; 0x42ee4c
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret        ; 0x42ee4f-0x42ee55
```
