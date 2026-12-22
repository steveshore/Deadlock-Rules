# 0x423b67 MoveDelayOfMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423b67 |
| Name | MoveDelayOfMapUnit |
| Range | 0x423b67-0x423b88 33 sha256:4dee95f6af1635ad4bad95dd2154646efc423dcbf968f1a6b18091a674993691 |
| System | 9 |
| File | 09_battles/0x423b67_MoveDelayOfMapUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 792 |
| Rules | F11.1 |
| Arguments | stdcall ret 4; map_unit:ptr@[ebp+8] (unit record on the world map) |
| Returns | i32@eax the unit's battle move delay in ticks, at least 0 |
| Reads | none (TemporaryBattleUnitFillFromMapUnit 0x423aa7 reads the map unit, MoveDelayOfBattleUnit 0x423eab the tables) |
| Writes | none (only the 0x38-byte temporary battle unit record on its own stack, at [ebp-0x38]) |
| Random | none |
| Calls | 0x423aa7 TemporaryBattleUnitFillFromMapUnit; 0x423eab MoveDelayOfBattleUnit |
| Called by | 0x455e35 UnitDetailsTextFill |
| Data | none |
| Tests |  |

## What it does

Gives the move delay of a unit on the world map (spec F11.1 .441671): fills a 0x38-byte temporary battle unit record on its stack from the map unit with TemporaryBattleUnitFillFromMapUnit 0x423aa7 and returns MoveDelayOfBattleUnit 0x423eab of that record.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38                     ; 0x423b67-0x423b6a
ptr record = address of local_0x38     # 0x38-byte temporary battle unit record on the stack ; 0x423b6d
ptr map_unit = argument 1     # unit record on the world map     ; 0x423b71
TemporaryBattleUnitFillFromMapUnit 0x423aa7(map_unit, record)     # stdcall ; 0x423b70, 0x423b74
i32 move_delay = MoveDelayOfBattleUnit 0x423eab(record)     # move delay in ticks, at least 0; record is taken again with lea ; 0x423b79-0x423b7d
return move_delay     # in eax, as the callee left it                  ; 0x423b7d
frame mov esp, ebp; pop ebp; ret 4                               ; 0x423b82-0x423b85
```
