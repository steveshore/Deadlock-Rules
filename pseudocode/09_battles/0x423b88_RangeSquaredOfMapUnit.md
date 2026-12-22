# 0x423b88 RangeSquaredOfMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423b88 |
| Name | RangeSquaredOfMapUnit |
| Range | 0x423b88-0x423ba9 33 sha256:95d8708b39a564058f034f9379ca7c65d2f8dceb4e5f7c1203c13aebfc406530 |
| System | 9 |
| File | 09_battles/0x423b88_RangeSquaredOfMapUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 793 |
| Rules | F11.1 |
| Arguments | stdcall ret 4; map_unit:ptr@[ebp+8] (unit record on the world map) |
| Returns | i32@eax the unit's firing range squared, in battle field cells, 2 or more |
| Reads | none (TemporaryBattleUnitFillFromMapUnit 0x423aa7 reads the map unit, RangeSquaredOfBattleUnit 0x423f6e the tables) |
| Writes | none (only the 0x38-byte temporary battle unit record on its own stack, at [ebp-0x38]) |
| Random | none |
| Calls | 0x423aa7 TemporaryBattleUnitFillFromMapUnit; 0x423f6e RangeSquaredOfBattleUnit |
| Called by | 0x455e35 UnitDetailsTextFill |
| Data | none |
| Tests |  |

## What it does

Gives the squared firing range of a unit on the world map (spec F11.1 .441671): fills a 0x38-byte temporary battle unit record on its stack from the map unit with TemporaryBattleUnitFillFromMapUnit 0x423aa7 and returns RangeSquaredOfBattleUnit 0x423f6e of that record.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38                     ; 0x423b88-0x423b8b
ptr record = address of local_0x38     # 0x38-byte temporary battle unit record on the stack ; 0x423b8e
ptr map_unit = argument 1     # unit record on the world map     ; 0x423b92
TemporaryBattleUnitFillFromMapUnit 0x423aa7(map_unit, record)     # stdcall ; 0x423b91, 0x423b95
i32 range_squared = RangeSquaredOfBattleUnit 0x423f6e(record)     # firing range squared, at least 2; record is taken again with lea ; 0x423b9a-0x423b9e
return range_squared     # in eax, as the callee left it                  ; 0x423b9e
frame mov esp, ebp; pop ebp; ret 4                               ; 0x423ba3-0x423ba6
```
