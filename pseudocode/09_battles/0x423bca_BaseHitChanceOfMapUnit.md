# 0x423bca BaseHitChanceOfMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423bca |
| Name | BaseHitChanceOfMapUnit |
| Range | 0x423bca-0x423beb 33 sha256:06962937532b3c702a88b005e9d9f8b1bf256a0d0e32bd4b7f229162d2d769c0 |
| System | 9 |
| File | 09_battles/0x423bca_BaseHitChanceOfMapUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 795 |
| Rules | F11.1 |
| Arguments | stdcall ret 4; map_unit:ptr@[ebp+8] (unit record on the world map) |
| Returns | i32@eax the unit's base hit chance in percent (100 under Juggernaut, else 50 + 15 x rank + race table row 39) |
| Reads | none (TemporaryBattleUnitFillFromMapUnit 0x423aa7 reads the map unit, BaseHitChanceOfBattleUnit 0x423fdc the tables) |
| Writes | none (only the 0x38-byte temporary battle unit record on its own stack, at [ebp-0x38]) |
| Random | none |
| Calls | 0x423aa7 TemporaryBattleUnitFillFromMapUnit; 0x423fdc BaseHitChanceOfBattleUnit |
| Called by | 0x4239ff StrengthOfMapUnit; 0x45615a UnitOrdersDialogControlsFill |
| Data | none |
| Tests |  |

## What it does

Gives the base hit chance of a unit on the world map (spec F11.1 .441671): fills a 0x38-byte temporary battle unit record on its stack from the map unit with TemporaryBattleUnitFillFromMapUnit 0x423aa7 and returns BaseHitChanceOfBattleUnit 0x423fdc of that record.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38                     ; 0x423bca-0x423bcd
ptr record = address of local_0x38     # 0x38-byte temporary battle unit record on the stack ; 0x423bd0
ptr map_unit = argument 1     # unit record on the world map     ; 0x423bd4
TemporaryBattleUnitFillFromMapUnit 0x423aa7(map_unit, record)     # stdcall ; 0x423bd3, 0x423bd7
i32 base_hit_chance = BaseHitChanceOfBattleUnit 0x423fdc(record)     # base hit chance in percent; record is taken again with lea ; 0x423bdc-0x423be0
return base_hit_chance     # in eax, as the callee left it                  ; 0x423be0
frame mov esp, ebp; pop ebp; ret 4                               ; 0x423be5-0x423be8
```
