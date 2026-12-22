# 0x423f19 FireDelayOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423f19 |
| Name | FireDelayOfBattleUnit |
| Range | 0x423f19-0x423f6e 85 sha256:9cb254655c69ccbdd38bc557e5017529df9c8b2c4a63f787f63f17b145e310eb |
| System | 9 |
| File | 09_battles/0x423f19_FireDelayOfBattleUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 801 |
| Rules | Formulas 11; F20.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record) |
| Returns | i32@eax the fire delay in ticks, 0 or more |
| Reads | unit + 0x4 (u32 unit type); 0x498556:i8 unit table byte 22 fire delay (24-byte records from 0x498540) |
| Writes | none |
| Random | none |
| Calls | 0x42408a MindControlRaceValueOfBattleUnit; 0x42402a MindBlastRaceValueOfBattleUnit |
| Called by | 0x423ba9 FireDelayOfMapUnit; 0x42bcbc BattleUnitAddFromMapUnit; 0x42eaec BattleUnitFireStep; 0x42ed4e BattleWaitingListTakeNextActingUnit; 0x42f7fc BattleReplayFieldAndUnitsReset |
| Data | units.csv |
| Tests | T3-0x423f19-01 |

## What it does

Gives the fire delay of a battle unit (spec F11.1 .253805): unit table byte 22 of its type, doubled while Mind Control (0x42408a) or Mind Blast (0x42402a) applies, at least 0. Mind Blast is asked only when Mind Control does not apply.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx           ; 0x423f19-0x423f1f
ptr unit = argument 1     # battle unit record                ; 0x423f20
u32 unit_type = u32[unit + 0x4]                               ; 0x423f23
i32 delay = sx8(i8[0x498556 + unit_type * 24])     # unit table byte 22 fire delay (index = type x 3, then x 8) ; 0x423f26-0x423f31
if MindControlRaceValueOfBattleUnit 0x42408a(unit) != 0 or MindBlastRaceValueOfBattleUnit 0x42402a(unit) != 0     # Mind Blast is asked only when Mind Control does not apply ; 0x423f34-0x423f46
    delay = delay + delay                                     ; 0x423f48-0x423f4d
end
i32 lowest = 0                                                ; 0x423f50-0x423f52
if lowest > delay (signed), delay = lowest     # at least 0; the larger of the two locals is picked through its address ; 0x423f55-0x423f62
return delay                                                  ; 0x423f65
frame pop ebx; pop ecx; pop ecx; pop ebp; ret 4               ; 0x423f67-0x423f6b
```
