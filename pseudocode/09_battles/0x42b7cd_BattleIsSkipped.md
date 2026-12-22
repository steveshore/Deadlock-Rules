# 0x42b7cd BattleIsSkipped
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b7cd |
| Name | BattleIsSkipped |
| Range | 0x42b7cd-0x42b830 99 sha256:6118eef38d3056dc5a27e4a72c766f87ac82fd3d40d35cdb13fcb3d1b40d6b18 |
| System | 9 |
| File | 09_battles/0x42b7cd_BattleIsSkipped.md |
| Status | written |
| Build order | 0 |
| Tracker | 966 |
| Rules | F20.4 |
| Arguments | none |
| Returns | i32@eax 1 when the battle is not (or no longer) fought: a side has no living units, unless there are no defenders and a living warhead remains; else 0 |
| Reads | 0x4bfdd0:u32 defenders alive; 0x4bfdcc:u32 attackers alive; 0x4d10c4:ptr current battle record; battle record + 0x58 (ptr first battle unit); battle unit + 0x4 (u32 unit type), + 0x17 (u8 alive), + 0x30 (ptr next battle unit); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x42f9eb BattleEndCheckWithTickLimit; 0x42fa99 BattleTickMoveAndFirePhases |
| Data | units.csv |
| Tests | T3-0x42b7cd-01 |

## What it does

Decides whether a battle is skipped (spec F20.4 .257623): with defenders alive it returns 1 only when no attacker is alive; with no defenders it returns 1 when no attacker is alive either, otherwise 0 if any living unit on the battle list is a warhead (class 9) and 1 if none is.

## How it is used

The battle results 0x42c88a use it to skip a battle with no ticks or messages; the tick loop end test 0x42f9eb and the tick 0x42fa99 use it too.

## Pseudocode

```
if u32[0x4bfdd0] != 0     # defenders alive                      ; 0x42b7cd-0x42b7d4
    return u32[0x4bfdcc] == 0     # skip only when no attacker is alive; cmp, sete, and 1 ; 0x42b822-0x42b82c
    frame ret                                                    ; 0x42b82f
end
if u32[0x4bfdcc] == 0     # attackers alive: neither side has a unit ; 0x42b7d6-0x42b7dd
    return 1                                                     ; 0x42b7df
    frame ret                                                    ; 0x42b7e4
end
ptr unit = u32[u32[0x4d10c4] + 0x58]     # battle record pointer; + 0x58 first battle unit ; 0x42b7e5-0x42b7ea
while unit != 0     # every unit on the battle list              ; 0x42b7ed-0x42b7ef, 0x42b818-0x42b81a
    if u8[unit + 0x17] != 0 and sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 9     # alive, and unit table byte 11 class warhead; sete, and 1, test ; 0x42b7f1-0x42b810
        return 0     # a living warhead strikes the undefended territory: fight ; 0x42b812
        frame ret                                                ; 0x42b814
    end
    unit = u32[unit + 0x30]     # next battle unit               ; 0x42b815
end
return 1     # attackers but no defenders and no living warhead: skip ; 0x42b81c
frame ret                                                        ; 0x42b821
```
