# 0x42d7ae BattleWarheadTargetChoiceAndDetonation
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42d7ae |
| Name | BattleWarheadTargetChoiceAndDetonation |
| Range | 0x42d7ae-0x42da92 740 sha256:ba034287d1a6f68ed7b80ce4394eadd462d6906e677bc74e97732d95eeae6aee |
| System | 9 |
| File | 09_battles/0x42d7ae_BattleWarheadTargetChoiceAndDetonation.md |
| Status | written |
| Build order | 7 |
| Tracker | 985 |
| Rules | F20.2 |
| Arguments | stdcall ret 4; warhead:ptr@[ebp+8] (battle unit record of a warhead, unit class 9) |
| Returns | none |
| Reads | 0x4d10c4:ptr current battle record, + 0x58 (ptr first battle unit); 0x478f44:u32 watched battle replay flag (not 0 while the battle is shown); 0x4bfdc8:u32 warhead share level (how many other warheads may already hold a target); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead); 0x498551:i8 unit table byte 17 move type (24-byte records from 0x498540; 3 air); warhead + 0x9 (u8 battle order; 3 Attack Units Only), + 0xa (u16 experience; 22222 special), + 0x18 (u8 side: player number), + 0x19 (i8 column; 127 before it enters), + 0x1a (i8 row), + 0x24 (ptr sprite), + 0x28 (ptr unit target), + 0x2c (ptr building target); battle unit + 0x4 (u32 unit type), + 0x17 (u8 alive), + 0x18 (u8 side), + 0x19 (i8 column), + 0x1a (i8 row), + 0x1e (i16 damage), + 0x30 (ptr next battle unit); sprite + 0x2c (u16 sprite state) |
| Writes | warhead + 0x19 (u8 column = 32 when it enters), + 0x1a (u8 row = the target row when it enters with a target), + 0x28 (ptr unit target picked); 0x4bfdc8:u32 warhead share level (0, then raised by 1 while no target is free, during a choice); 0x4d1868:u32 squared distance of the last target search = 9999 on every path but the explosion |
| Random | none |
| Calls | 0x42cefa BuildingFootprintNearestCell; 0x42cf85 BattleUnitDamageAddAndDestroy; 0x423c2d AttackOfBattleUnit; 0x42d137 BattleBuildingHitDamageAdd; 0x45254c BattleExplosionMake; 0x4218ad SpriteStateSetAndScriptRestart; 0x42d423 BattleUnitBuildingTargetChoose; 0x42d26d BattleUnitPickedByEnoughWarheads; 0x423d6c DefenseOfBattleUnit |
| Called by | 0x42da92 BattleUnitTargetChooseOnMoveOrFire |
| Data | battle_tables.json#tables.constants; units.csv |
| Tests | T3-0x42d7ae-01 |

## What it does

One warhead step (spec F20.2 .237837). With no target and still at column 127 it chooses one: none for experience 22222; else, from share level 0 up to (not including) the number of warheads in the battle, a building (0x42d423, unless Attack Units Only) or else the living enemy unit with the most defense left (above 0) that is not taken by more than share-level warheads (0x42d26d), and with nothing found at every level it enters at column 32 with no target. Otherwise it works out its target cell (the unit target's cell, the building's footprint cell nearest the warhead (0x42cefa), or column 9 of its own row), enters at column 32 on that row if still at 127, and once its column is at or west of the target column it explodes: damage 127 to itself, its attack to the target (0x42cf85 or 0x42d137), then attack / 2 (rounded toward zero) to every other non-air unit within 1 column and 1 row of the target cell except its unit target, or 42 to every unit when its experience is 22222, then on a shown replay 3 x 3 explosion sprites (0x45254c).

## How it is used

Called by the target choice 0x42da92 in place of the normal choice for any unit of class 9, each time the warhead moves or fires; the move itself is 0x42e1b5. Draw order: this routine steps no battle seed and draws nothing itself; draws happen only in callees and only on a shown replay (0x478f44): first-generator draws in 0x42cf85 (through 0x452b50 when a unit is destroyed) and 0x42d137 (explosions 0x45254c), in the order self-damage, target damage, the other units in list order, then, for the 9 cells row by row, west to east, each explosion sprite made by 0x45254c draws its frame run and wait (0x452588, 0x45259a) and the pitch of sound 31 (0x44edc2), and the sound's variant as described for 0x42cf85.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x42d7ae-0x42d7b6
ptr warhead = argument 1     # battle unit record of a warhead (unit class 9) ; 0x42d7b7
# + 0x28 unit target, + 0x2c building target, + 0x19 column (127 until it enters the field), + 0x1a row
if u32[warhead + 0x28] != 0 or u32[warhead + 0x2c] != 0 or sx8(i8[warhead + 0x19]) != 127     # it has a target, or it is already on the field ; 0x42d7ba-0x42d7cd
    # the cell it flies to: target_column (local_0x4), target_row (local_0x8)
    if u32[warhead + 0x28] != 0     # unit target: that unit's cell ; 0x42d7d3-0x42d7d7
        i32 target_column = sx8(i8[u32[warhead + 0x28] + 0x19])     # the unit target's column ; 0x42d7d9-0x42d7e0
        i32 target_row = sx8(i8[u32[warhead + 0x28] + 0x1a])     # the unit target's row ; 0x42d7e3-0x42d7ed
    else if u32[warhead + 0x2c] != 0     # building target: its footprint cell nearest the warhead ; 0x42d7ef-0x42d7f3
        BuildingFootprintNearestCell 0x42cefa(u32[warhead + 0x2c], sx8(i8[warhead + 0x19]), sx8(i8[warhead + 0x1a]), address of target_column, address of target_row) ; 0x42d7f5-0x42d80f
    else
        # no target: column 9 of its own row
        target_column = 9                                          ; 0x42d811
        target_row = sx8(i8[warhead + 0x1a])                       ; 0x42d818-0x42d81c
    end
    if sx8(i8[warhead + 0x19]) == 127     # not yet entered: it enters at column 32 on the target row ; 0x42d81f-0x42d826
        u8[warhead + 0x19] = 32                                    ; 0x42d828
        u8[warhead + 0x1a] = trunc8(target_row)                    ; 0x42d82c-0x42d82f
    end
    if sx8(i8[warhead + 0x19]) <= target_column (signed)     # it has reached the target's column: it explodes ; 0x42d832-0x42d839
        BattleUnitDamageAddAndDestroy 0x42cf85(warhead, 127, 0)     # damage 127 to the warhead itself (a unit of experience 22222 takes only 42, so that one ignores it) ; 0x42d83f-0x42d844
        i32 attack = AttackOfBattleUnit 0x423c2d(warhead)          ; 0x42d849-0x42d84f
        if u32[warhead + 0x28] != 0                                ; 0x42d852-0x42d856
            BattleUnitDamageAddAndDestroy 0x42cf85(u32[warhead + 0x28], attack, 0)     # its full attack to the unit target ; 0x42d858-0x42d865
        else if u32[warhead + 0x2c] != 0                           ; 0x42d867-0x42d86b
            BattleBuildingHitDamageAdd 0x42d137(u32[warhead + 0x2c], attack)     # its full attack to the building target ; 0x42d86d-0x42d873
        end
        i32 splash = attack / 2     # signed division, rounds toward zero, quotient kept ; 0x42d878-0x42d883
        ptr unit = u32[u32[0x4d10c4] + 0x58]     # current battle record, + 0x58 first battle unit ; 0x42d886-0x42d88b
        while unit != 0     # every battle unit in list order, either side, living or not ; 0x42d88e-0x42d890, 0x42d8f2-0x42d8f4
            if u16[warhead + 0xa] == 0x56ce     # experience 22222: 42 to every unit, the warhead itself and its target included ; 0x42d892-0x42d898
                BattleUnitDamageAddAndDestroy 0x42cf85(unit, 42, 0)                         ; 0x42d89a-0x42d8a4
            else if unit != warhead and unit != u32[warhead + 0x28]     # not itself, not its unit target ; 0x42d8a6-0x42d8ad
                if abs(sx8(i8[unit + 0x19]) - target_column) - 1 <= 0 (signed)     # within 1 column of the target cell ; 0x42d8af-0x42d8be
                    if abs(sx8(i8[unit + 0x1a]) - target_row) - 1 <= 0 (signed)     # within 1 row of the target cell ; 0x42d8c0-0x42d8cf
                        if sx8(i8[0x498551 + u32[unit + 0x4] * 24]) != 3     # unit table byte 17 move type of its type: not air ; 0x42d8d1-0x42d8e2
                            BattleUnitDamageAddAndDestroy 0x42cf85(unit, splash, 0)     # half the attack ; 0x42d8e4-0x42d8ea
                        end
                    end
                end
            end
            unit = u32[unit + 0x30]     # next battle unit         ; 0x42d8ef
        end
        if u32[0x478f44] != 0     # watched battle replay flag: the battle is shown ; 0x42d8f6-0x42d8fd
            # 3 x 3 explosion sprites around the target cell, row by row, each row west to east
            i32 row = target_row - 1                               ; 0x42d903-0x42d906
            while row <= target_row + 1 (signed)                   ; 0x42d907, 0x42d92f-0x42d935
                i32 column = target_column - 1                     ; 0x42d909-0x42d90c
                while column <= target_column + 1 (signed)         ; 0x42d90d, 0x42d926-0x42d92c
                    i32 kind = 0     # 2 the center, 1 an edge, 0 a corner ; 0x42d90f
                    if row == target_row, kind = kind + 1          ; 0x42d911-0x42d916
                    if column == target_column, kind = kind + 1    ; 0x42d917-0x42d91c
                    BattleExplosionMake 0x45254c(column, row, kind)     # explosion sprite of group 134 + kind, with its sound ; 0x42d91d-0x42d920
                    column = column + 1                            ; 0x42d925
                end
                row = row + 1                                      ; 0x42d92e
            end
        end
        return     # 0x4d1868 is not written on this path          ; 0x42d937
    end
    # still flying toward the target
    if u32[0x478f44] != 0     # watched battle replay flag         ; 0x42d93c-0x42d943
        i32 near_row = target_row     # local_0x10                 ; 0x42d945-0x42d948
        i32 near_column = target_column     # local_0x14           ; 0x42d94b-0x42d94e
        ptr flier = warhead                                        ; 0x42d951
        i32 column_difference = sx8(i8[flier + 0x19]) - near_column ; 0x42d953-0x42d957
        i32 row_difference = sx8(i8[flier + 0x1a]) - near_row      ; 0x42d95a-0x42d95e
        i32 distance_squared = column_difference * column_difference + row_difference * row_difference     # lower 32 bits of each product kept ; 0x42d961-0x42d96a
        if distance_squared <= 16 (signed) and u32[warhead + 0x24] != 0 and u16[u32[warhead + 0x24] + 0x2c] == 0     # within 4 cells, it has a sprite, and the sprite is in state 0 ; 0x42d96c-0x42d97f
            SpriteStateSetAndScriptRestart 0x4218ad(u32[warhead + 0x24], 1, 1)     # the sprite goes to state 1, its animation restarted ; 0x42d981-0x42d988
        end
    end
    u32[0x4d1868] = 9999     # squared distance to the target: none for a warhead ; 0x42d98d
    return                                                         ; 0x42d997
else
    # no target and still at column 127: choose one
    if u16[warhead + 0xa] == 0x56ce     # experience 22222: no target; it flies along its row to column 9 ; 0x42d99c-0x42d9a2
        u32[0x4d1868] = 9999                                       ; 0x42d9a4
        u8[warhead + 0x19] = 32                                    ; 0x42d9ae
        return                                                     ; 0x42d9b2
    end
    u32 warhead_count = 0     # local_0x18                         ; 0x42d9b7-0x42d9b9
    ptr counted = u32[u32[0x4d10c4] + 0x58]     # first battle unit ; 0x42d9bc-0x42d9c1
    while counted != 0     # every battle unit, either side, living or not ; 0x42d9c4-0x42d9c6, 0x42d9e9-0x42d9eb
        if sx8(i8[0x49854b + u32[counted + 0x4] * 24]) == 9     # unit table byte 11 class of its type: warhead ; 0x42d9c8-0x42d9e1
            warhead_count = warhead_count + 1                      ; 0x42d9e3
        end
        counted = u32[counted + 0x30]                              ; 0x42d9e6
    end
    u32[0x4bfdc8] = 0     # warhead share level: how many other warheads may already hold a target ; 0x42d9ed-0x42d9f4
    while u32[0x4bfdc8] < warhead_count (unsigned)                 ; 0x42da6d-0x42da75
        if u8[warhead + 0x9] != 3     # battle order not Attack Units Only: a building first ; 0x42d9f6-0x42d9fa
            if BattleUnitBuildingTargetChoose 0x42d423(warhead, 0) != 0xffffffff     # a building was picked ; 0x42d9fc-0x42da05
                u32[0x4d1868] = 9999                               ; 0x42da07
                return                                             ; 0x42da11
            end
        end
        i32 best_defense_left = 0                                  ; 0x42da13
        ptr candidate = u32[u32[0x4d10c4] + 0x58]                  ; 0x42da15-0x42da1a
        while candidate != 0                                       ; 0x42da1d-0x42da1f, 0x42da51-0x42da53
            if u8[candidate + 0x17] != 0 and u8[candidate + 0x18] != u8[warhead + 0x18]     # alive, and of another side ; 0x42da21-0x42da2d
                if BattleUnitPickedByEnoughWarheads 0x42d26d(candidate) == 0 ; 0x42da2f-0x42da37
                    i32 defense_left = DefenseOfBattleUnit 0x423d6c(candidate) - sx16(i16[candidate + 0x1e])     # defense minus damage ; 0x42da39-0x42da43
                    if best_defense_left < defense_left (signed)     # the first of equals stays ; 0x42da45-0x42da47
                        u32[warhead + 0x28] = candidate     # unit target ; 0x42da49
                        best_defense_left = defense_left           ; 0x42da4c
                    end
                end
            end
            candidate = u32[candidate + 0x30]                      ; 0x42da4e
        end
        if u32[warhead + 0x28] != 0                                ; 0x42da55-0x42da59
            u32[0x4d1868] = 9999                                   ; 0x42da5b
            return                                                 ; 0x42da65
        end
        u32[0x4bfdc8] = u32[0x4bfdc8] + 1     # every target is taken at this level: allow one more warhead per target ; 0x42da67
    end
    u8[warhead + 0x19] = 32     # nothing to target: it enters at column 32 on its own row ; 0x42da7b
    u32[0x4d1868] = 9999                                           ; 0x42da7f
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x42da89-0x42da8f
```
