# 0x423ba9 FireDelayOfMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423ba9 |
| Name | FireDelayOfMapUnit |
| Range | 0x423ba9-0x423bca 33 sha256:94a4e53ba85cc0ffcf083e9fb58df55d28336688d4ef5d015fcdaa84d3d30ce6 |
| System | 9 |
| File | 09_battles/0x423ba9_FireDelayOfMapUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 794 |
| Rules | F11.1 |
| Arguments | stdcall ret 4; map_unit:ptr@[ebp+8] (unit record on the world map) |
| Returns | i32@eax the unit's fire delay in ticks, 0 or more |
| Reads | none (TemporaryBattleUnitFillFromMapUnit 0x423aa7 reads the map unit, FireDelayOfBattleUnit 0x423f19 the tables) |
| Writes | none (only the 0x38-byte temporary battle unit record on its own stack, at [ebp-0x38]) |
| Random | none |
| Calls | 0x423aa7 TemporaryBattleUnitFillFromMapUnit; 0x423f19 FireDelayOfBattleUnit |
| Called by | 0x4239ff StrengthOfMapUnit; 0x455e35 UnitDetailsTextFill |
| Data | none |
| Tests |  |

## What it does

Gives the fire delay of a unit on the world map (spec F11.1 .441671): fills a 0x38-byte temporary battle unit record on its stack from the map unit with TemporaryBattleUnitFillFromMapUnit 0x423aa7 and returns FireDelayOfBattleUnit 0x423f19 of that record.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38                     ; 0x423ba9-0x423bac
ptr record = address of local_0x38     # 0x38-byte temporary battle unit record on the stack ; 0x423baf
ptr map_unit = argument 1     # unit record on the world map     ; 0x423bb3
TemporaryBattleUnitFillFromMapUnit 0x423aa7(map_unit, record)     # stdcall ; 0x423bb2, 0x423bb6
i32 fire_delay = FireDelayOfBattleUnit 0x423f19(record)     # fire delay in ticks, at least 0; record is taken again with lea ; 0x423bbb-0x423bbf
return fire_delay     # in eax, as the callee left it                  ; 0x423bbf
frame mov esp, ebp; pop ebp; ret 4                               ; 0x423bc4-0x423bc7
```
