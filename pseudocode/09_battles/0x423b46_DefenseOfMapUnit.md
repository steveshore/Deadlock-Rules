# 0x423b46 DefenseOfMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423b46 |
| Name | DefenseOfMapUnit |
| Range | 0x423b46-0x423b67 33 sha256:a38d0eb15102d37b5e25fe2b2ef792baf1eb4fa9a3eb9ae659617cc48ed099a9 |
| System | 9 |
| File | 09_battles/0x423b46_DefenseOfMapUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 791 |
| Rules | F11.1 |
| Arguments | stdcall ret 4; map_unit:ptr@[ebp+8] (unit record on the world map) |
| Returns | i32@eax the unit's battle defense, at least 1 (halved when its colony is unpaid) |
| Reads | none (TemporaryBattleUnitFillFromMapUnit 0x423aa7 reads the map unit, DefenseOfBattleUnit 0x423d6c the tables) |
| Writes | none (only the 0x38-byte temporary battle unit record on its own stack, at [ebp-0x38]) |
| Random | none |
| Calls | 0x423aa7 TemporaryBattleUnitFillFromMapUnit; 0x423d6c DefenseOfBattleUnit |
| Called by | 0x4239ff StrengthOfMapUnit; 0x455e35 UnitDetailsTextFill; 0x45615a UnitOrdersDialogControlsFill |
| Data | none |
| Tests |  |

## What it does

Gives the defense of a unit on the world map (spec F11.1 .441671): fills a 0x38-byte temporary battle unit record on its stack from the map unit with TemporaryBattleUnitFillFromMapUnit 0x423aa7 and returns DefenseOfBattleUnit 0x423d6c of that record.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38                     ; 0x423b46-0x423b49
ptr record = address of local_0x38     # 0x38-byte temporary battle unit record on the stack ; 0x423b4c
ptr map_unit = argument 1     # unit record on the world map     ; 0x423b50
TemporaryBattleUnitFillFromMapUnit 0x423aa7(map_unit, record)     # stdcall ; 0x423b4f, 0x423b53
i32 defense = DefenseOfBattleUnit 0x423d6c(record)     # battle defense, at least 1; record is taken again with lea ; 0x423b58-0x423b5c
return defense     # in eax, as the callee left it                  ; 0x423b5c
frame mov esp, ebp; pop ebp; ret 4                               ; 0x423b61-0x423b64
```
