# 0x423b25 AttackOfMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423b25 |
| Name | AttackOfMapUnit |
| Range | 0x423b25-0x423b46 33 sha256:7ac9a457a699bdc2d2fe89ffd80e4ac4ce4084fd8b8556f646fead465a7e742c |
| System | 9 |
| File | 09_battles/0x423b25_AttackOfMapUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 790 |
| Rules | F11.1 |
| Arguments | stdcall ret 4; map_unit:ptr@[ebp+8] (unit record on the world map) |
| Returns | i32@eax the unit's battle attack, at least 1 (halved when its colony is unpaid) |
| Reads | none (TemporaryBattleUnitFillFromMapUnit 0x423aa7 reads the map unit, AttackOfBattleUnit 0x423c2d the tables) |
| Writes | none (only the 0x38-byte temporary battle unit record on its own stack, at [ebp-0x38]) |
| Random | none |
| Calls | 0x423aa7 TemporaryBattleUnitFillFromMapUnit; 0x423c2d AttackOfBattleUnit |
| Called by | 0x4239ff StrengthOfMapUnit; 0x43fcd5 SuppressionMoraleOfTerritory; 0x455e35 UnitDetailsTextFill |
| Data | none |
| Tests |  |

## What it does

Gives the attack of a unit on the world map (spec F11.1 .441671): fills a 0x38-byte temporary battle unit record on its stack from the map unit with TemporaryBattleUnitFillFromMapUnit 0x423aa7 and returns AttackOfBattleUnit 0x423c2d of that record.

## How it is used

Feeds Suppress Population (0x43fcd5, F6.1), unit strength 0x4239ff and the unit stats text 0x455e35.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38                     ; 0x423b25-0x423b28
ptr record = address of local_0x38     # 0x38-byte temporary battle unit record on the stack ; 0x423b2b
ptr map_unit = argument 1     # unit record on the world map     ; 0x423b2f
TemporaryBattleUnitFillFromMapUnit 0x423aa7(map_unit, record)     # stdcall ; 0x423b2e, 0x423b32
i32 attack = AttackOfBattleUnit 0x423c2d(record)     # battle attack, at least 1; record is taken again with lea ; 0x423b37-0x423b3b
return attack     # in eax, as the callee left it                  ; 0x423b3b
frame mov esp, ebp; pop ebp; ret 4                               ; 0x423b40-0x423b43
```
