# 0x423f6e RangeSquaredOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423f6e |
| Name | RangeSquaredOfBattleUnit |
| Range | 0x423f6e-0x423fdc 110 sha256:2248a971b638b0e02a088d5cf03933c78e77a38a3a49f877e3457a41ab260e07 |
| System | 9 |
| File | 09_battles/0x423f6e_RangeSquaredOfBattleUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 802 |
| Rules | F11.1 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record) |
| Returns | i32@eax the firing range, squared, in battle field cells (compared with dx x dx + dy x dy), 2 or more |
| Reads | unit + 0x4 (u32 unit type); 0x498557:i8 unit table byte 23 range (24-byte records from 0x498540) |
| Writes | none |
| Random | none |
| Calls | 0x424132 JuggernautRaceValueOfBattleUnit; 0x42408a MindControlRaceValueOfBattleUnit; 0x42402a MindBlastRaceValueOfBattleUnit |
| Called by | 0x423b88 RangeSquaredOfMapUnit; 0x42b876 BattleFortificationCoverLayerFill; 0x42d319 BattleUnitTargetNearestEnemyFortification; 0x42d423 BattleUnitBuildingTargetChoose; 0x42da92 BattleUnitTargetChooseOnMoveOrFire; 0x42e5ab BattleUnitMoveStep; 0x42e982 BattleShotHitRoll; 0x42eaec BattleUnitFireStep |
| Data | units.csv |
| Tests | T3-0x423f6e-01 |

## What it does

Gives the squared firing range of a battle unit (spec F11.1 .253890): 2 under Juggernaut (0x424132); otherwise the Mind Control value (race table row 26, 0x42408a) when it is not 0, else unit table byte 23 of its type; that value multiplied by itself (signed, lower 32 bits kept) while Mind Blast applies (0x42402a); at least 2.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx           ; 0x423f6e-0x423f74
ptr unit = argument 1     # battle unit record                ; 0x423f75
if JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0        ; 0x423f78-0x423f80
    return 2     # Juggernaut: range 2 whatever the unit; jumps to the frame exit ; 0x423f82-0x423f87
end
i32 range = MindControlRaceValueOfBattleUnit 0x42408a(unit)     # race table row 26 while Mind Control applies, else 0 ; 0x423f89-0x423f8f
if range == 0                                                 ; 0x423f92-0x423f96
    range = sx8(i8[0x498557 + u32[unit + 0x4] * 24])     # unit table byte 23 range (index = type x 3, then x 8) ; 0x423f98-0x423fa6
end
if MindBlastRaceValueOfBattleUnit 0x42402a(unit) != 0         ; 0x423fa9-0x423fb1
    range = range * range     # signed, lower 32 bits kept    ; 0x423fb3-0x423fb9
end
i32 lowest = 2                                                ; 0x423fbc
if lowest > range (signed), range = lowest     # at least 2; the larger of the two locals is picked through its address ; 0x423fc3-0x423fd0
return range                                                  ; 0x423fd3
frame pop ebx; pop ecx; pop ecx; pop ebp; ret 4               ; 0x423fd5-0x423fd9
```
