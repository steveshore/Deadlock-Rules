# 0x42e55a BattleUnitFaceTargetCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42e55a |
| Name | BattleUnitFaceTargetCell |
| Range | 0x42e55a-0x42e5ab 81 sha256:40a6abce67fd2b0d34ac6625798f8dd72504e44e8f7002fbf26ebdc875205429 |
| System | 9 |
| File | 09_battles/0x42e55a_BattleUnitFaceTargetCell.md |
| Status | written |
| Build order | 0 |
| Tracker | 996 |
| Rules | F20.2 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (battle unit record); target_column:i32@[ebp+0xc]; target_row:i32@[ebp+0x10] |
| Returns | none |
| Reads | unit + 0x19 (i8 column), + 0x1a (i8 row) |
| Writes | unit + 0x1d (u8 heading: 2 east or 8 west, combined with 4 south or 1 north), only when the target is not in the unit's own cell |
| Random | none |
| Calls | none |
| Called by | 0x42e5ab BattleUnitMoveStep |
| Data | none |
| Tests | T3-0x42e55a-01 |

## What it does

Turns a battle unit to face a target cell without moving it (spec F20.2 .238452): the heading is 2 (east) or 8 (west) by the sign of the column difference, combined with 4 (south) or 1 (north) by the sign of the row difference; a target in the unit's own cell leaves the heading as it was.

## How it is used

Called twice by the move 0x42e5ab: at 0x42e756 for a ground unit that stops because its target is adjacent or in range, and only while a battle is shown in the Combat Report (0x478f44 not 0); and at 0x42e790, after which the move countdown is set again (0x423eab).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x42e55a-0x42e55e
i32 target_row = argument 3                                      ; 0x42e55f
i32 target_column = argument 2                                   ; 0x42e562
ptr unit = argument 1     # battle unit record                  ; 0x42e565
u32 heading = 0                                                  ; 0x42e568
if target_column > sx8(i8[unit + 0x19]) (signed)     # target east of the unit's column ; 0x42e56a-0x42e570
    heading = 2     # east                                       ; 0x42e572
    go to rows                                                   ; 0x42e577
end
if target_column < sx8(i8[unit + 0x19]) (signed), heading = 8     # west (column read again) ; 0x42e579-0x42e581
rows: if target_row > sx8(i8[unit + 0x1a]) (signed)     # target south of the unit's row ; 0x42e586-0x42e58c
    heading = heading | 4     # south                            ; 0x42e58e
    go to store                                                  ; 0x42e591
end
if target_row < sx8(i8[unit + 0x1a]) (signed), heading = heading | 1     # north (row read again) ; 0x42e593-0x42e59b
store: if heading != 0, u8[unit + 0x1d] heading = trunc8(heading)     # a target in the unit's own cell keeps the heading ; 0x42e59e-0x42e5a2
frame pop esi; pop ebx; pop ebp; ret 0xc                         ; 0x42e5a5-0x42e5a8
```
