# 0x42e5ab BattleUnitMoveStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42e5ab |
| Name | BattleUnitMoveStep |
| Range | 0x42e5ab-0x42e982 983 sha256:3452857b0a071aff8b68aaa10130a01a9335fc7cc62ead459bce21ea052c5780 |
| System | 9 |
| File | 09_battles/0x42e5ab_BattleUnitMoveStep.md |
| Status | written |
| Build order | 24 |
| Tracker | 997 |
| Rules | F20.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record of the unit whose move countdown reached 0; 0 does nothing) |
| Returns | none (eax holds the last callee's or comparison's value; the caller does not read it) |
| Reads | unit + 0x4 (u32 unit type), + 0x8 (u8 first side), + 0x9 (u8 battle order; 19 the fortification order), + 0x12 (i16 retreat damage), + 0x14 (i16 retreat territory, -1 none), + 0x17 (u8 alive), + 0x18 (u8 side: player number), + 0x19 (i8 column; 127 off the field), + 0x1a (i8 row), + 0x1b (i8 previous column), + 0x1c (i8 previous row), + 0x1e (i16 damage), + 0x20 (u8 move countdown), + 0x22 (u8 failed-move count), + 0x28 (ptr unit target); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead, 10 defense unit); 0x498551:i8 unit table byte 17 movement type (24-byte records from 0x498540); 0x4d10c4:ptr current battle record, + 0x6 (i16 defending player), + 0x8 (i16 attacking player); 0x478f4c:u8 approach strip table (18 rows of 9 bytes, read at 0x478f4c + 9 x row + column - 18; the address is also used as a number); 0x4d1868:u32 squared distance to the target (set by 0x42da92, or here while retreating); 0x4d186c:u32 movement type of the unit acting (1 ground, 2 sea, 3 air); 0x478f44:u32 watched battle replay flag (not 0 while the battle is shown); 0x4d10cc:u8 battle field cells (27 x 18 bytes, + 27 x row + column; bit 0x1 occupied, bit 0x4 road, high 4 bits cell type; the address is also used as a number); 0x478f28:u8 move delay change table (7 entries of 4 bytes, the first byte read, by cell type) |
| Writes | 0x4d186c:u32 movement type of the unit acting = unit table byte 17 of the unit's type; 0x4d1868:u32 squared distance to the retreat cell (only while retreating); 0x478f48:u32 attacker-moving flag = 1 when the unit's side is the battle record's attacking player, else 0 (ground units and ships only, before the path flood); 0x4d10cc:u8 battle field cells, ground units and ships that moved: bit 0x1 cleared at the previous cell, then set at the cell left and the cell entered; unit + 0x1b (u8 previous column), + 0x1c (u8 previous row) = the cell left, when it moved; unit + 0x20 (u8 move countdown) = move delay (plus the terrain change for a ground unit) after a move or for a unit that only faces its target, 0 after a failed move; unit + 0x22 (u8 failed-move count) = 0 after a move, + 1 after a failed move, 0 again when it passes 100 and the unit leaves; unit + 0x19 (u8 column), + 0x1a (u8 row): on a watched replay set to the cell left around the call of 0x4521dc, then put back |
| Random | none |
| Calls | 0x42e3da BattleUnitLeaveFieldAndMoveToRetreatTerritory; 0x42da92 BattleUnitTargetChooseOnMoveOrFire; 0x42e4ba BattleUnitDestinationCell; 0x4521dc BattleViewWarriorSpritePlace; 0x423f6e RangeSquaredOfBattleUnit; 0x424132 JuggernautRaceValueOfBattleUnit; 0x42e55a BattleUnitFaceTargetCell; 0x423eab MoveDelayOfBattleUnit; 0x42e1b5 BattleWarheadFlightStep; 0x42e049 AircraftFlightStepTowardCell; 0x42ded8 BattlePathCostMapFloodFromTarget; 0x42e239 BattleGroundOrShipStepToLowestPathCost |
| Called by | 0x42fa99 BattleTickMoveAndFirePhases |
| Data | units.csv; battle_tables.json#tables.field_shape; battle_tables.json#tables.move_delay_change |
| Tests | T3-0x42e5ab-01 |

## What it does

One battle move of a unit (spec F20.2 .238443 to .238982, F20.4 .258307): a unit whose damage has reached its retreat damage, with a retreat territory and still on its first side, heads for column 0 (defender) or the easternmost existing cell of its row (attacker) and leaves the field (0x42e3da) once dx x dx + dy x dy is at most 2; any other unit first chooses its target (0x42da92 with in_range_only 0) and its destination cell (0x42e4ba), and a ground unit stops when dx x dx + dy x dy is at most 2 or below its squared range (equal does not stop it; a Juggernaut never stops here); a defense unit, or an order-19 unit whose unit target's range does not reach it, only faces the cell. Otherwise a warhead flies (0x42e1b5), another air unit flies (0x42e049), and a ground unit or ship floods the path costs (0x42ded8) and steps (0x42e239); a unit that moved gets its move delay (a ground unit -1 when the cell left is road, else plus table 0x478f28 by that cell's type) and its failed-move count cleared, one that did not gets countdown 0 and one more failed move, leaving the field after 101.

## How it is used

Draw order: the routine draws nothing itself and steps no battle seed. Of its callees, 0x42da92 holds the only battle-seed draw, a tie-break that never runs, and on a watched replay its callees 0x42d7ae and 0x42d619 make first-generator draws for display (see those routines); 0x42e4ba, 0x423f6e, 0x424132, 0x42e55a, 0x423eab, 0x42e1b5, 0x42e049, 0x42ded8, 0x42e239 and 0x4521dc draw nothing; the leave-the-field routine BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e3da (called at 0x42e6be and 0x42e970) draws nothing either.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x42e5ab-0x42e5b3
ptr unit = argument 1                                        ; 0x42e5b4
ptr target_column_address = address of i32 target_column (local [ebp-4]); the destination cell is target_column, target_row (local [ebp-8]) ; 0x42e5b7
if unit == 0, go to done                                     ; 0x42e5ba-0x42e5bc
u32 is_defense_unit = (sx8(i8[0x49854b + 24 * u32[unit + 0x4]]) == 10)     # unit table byte 11 class; 10 defense unit (types 19 to 21); kept in local [ebp-0xc] ; 0x42e5c2-0x42e5d9
u32[0x4d186c] = sx8(i8[0x498551 + 24 * u32[unit + 0x4]])     # movement type of the unit acting = unit table byte 17 (1 ground, 2 sea, 3 air) ; 0x42e5dc-0x42e5ea
if i16[unit + 0x1e] >= i16[unit + 0x12] (signed) and i16[unit + 0x14] != -1 and u8[unit + 0x18] == u8[unit + 0x8]     # damage at least retreat damage, a retreat territory, still on its first side ; 0x42e5ef-0x42e60e
    # retreating: head for column 0 (defender) or the east end of the unit's row (attacker)
    i32 target_row = sx8(i8[unit + 0x1a])                    ; 0x42e614-0x42e618
    if zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x6])     # side is the battle record's defending player ; 0x42e61b-0x42e634
        i32 target_column = 0     # then jumps to the distance ; 0x42e636-0x42e63a
    else
        target_column = 26                                   ; 0x42e63c
        while true     # the jump at 0x42e642 enters at the cell test; the column steps down at 0x42e644 ; 0x42e642
            u32 cell_exists                                  ; 0x42e646
            if target_row >= 18 (unsigned), cell_exists = 0     # a row off the field, a negative row included ; 0x42e646-0x42e64e
            else if target_column < 18 (unsigned), cell_exists = 1     # settlement grid ; 0x42e650-0x42e65a
            else if target_column >= 27 (unsigned), cell_exists = 0 ; 0x42e65c-0x42e663
            else cell_exists = zx8(u8[0x478f4c + 9 * target_row + target_column - 18])     # approach strip table ; 0x42e665-0x42e672
            if cell_exists != 0, break                       ; 0x42e677-0x42e679
            if target_column <= 17 (signed), break           ; 0x42e67b-0x42e67e
            target_column = target_column - 1                ; 0x42e644
        end
    end
    i32 column_difference = sx8(i8[unit + 0x19]) - target_column     # copies of the target kept in locals [ebp-0x10], [ebp-0x14] ; 0x42e680-0x42e691
    i32 row_difference = sx8(i8[unit + 0x1a]) - target_row     # kept in local [ebp-0x18] ; 0x42e694-0x42e69b
    u32[0x4d1868] = column_difference * column_difference (signed, lower 32 bits kept) + row_difference * row_difference (signed, lower 32 bits kept)     # squared distance to the target ; 0x42e69e-0x42e6ab
    if u32[0x4d1868] > 2 (unsigned), go to move     # no target choice and no stop check while retreating ; 0x42e6b0-0x42e6b7
    BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e3da(unit)     # within 1 cell of its edge: the unit leaves the field ; 0x42e6bd-0x42e6be
    go to done                                               ; 0x42e6c3
end
BattleUnitTargetChooseOnMoveOrFire 0x42da92(unit, 0)     # any target, not only those in range; sets 0x4d1868 ; 0x42e6c8-0x42e6cb
if u8[unit + 0x17] == 0, go to done     # not alive          ; 0x42e6d0-0x42e6d4
if sx8(i8[unit + 0x19]) == 127, go to done     # off the field (a warhead not yet entered) ; 0x42e6da-0x42e6e1
if BattleUnitDestinationCell 0x42e4ba(unit, address of target_column, address of target_row) == 0     # no destination: stays put ; 0x42e6e7-0x42e6f4
    if u32[0x478f44] != 0, BattleViewWarriorSpritePlace 0x4521dc(unit, 0)     # watched battle replay: place the sprite ; 0x42e6f6-0x42e706
    go to done                                               ; 0x42e70b
end
if u32[0x4d186c] != 3 and u32[0x4d186c] != 2     # ground units only; ships and aircraft keep moving ; 0x42e710-0x42e720
    if u32[0x4d1868] <= 2 (unsigned) or RangeSquaredOfBattleUnit 0x423f6e(unit) > u32[0x4d1868] (unsigned)     # adjacent, or the target nearer than the range (at exactly the range it goes on) ; 0x42e722-0x42e737
        if JuggernautRaceValueOfBattleUnit 0x424132(unit) == 0     # a Juggernaut keeps closing in ; 0x42e739-0x42e741
            # stop: no move, the move countdown stays 0, the failed-move count is not changed
            if u32[0x478f44] == 0, go to done     # the facing happens only on a watched replay ; 0x42e743-0x42e74a
            BattleUnitFaceTargetCell 0x42e55a(unit, target_column, target_row) ; 0x42e750-0x42e756
            BattleViewWarriorSpritePlace 0x4521dc(unit, 0) ; 0x42e75b-0x42e75e
            go to done                                       ; 0x42e763
        end
    end
end
move: if is_defense_unit != 0 or (u8[unit + 0x9] == 19 and u32[unit + 0x28] != 0 and RangeSquaredOfBattleUnit 0x423f6e(u32[unit + 0x28]) < u32[0x4d1868] (unsigned))     # a defense unit; or battle order 19 with a unit target whose range does not reach this unit ; 0x42e768-0x42e788
    BattleUnitFaceTargetCell 0x42e55a(unit, target_column, target_row) ; 0x42e78a-0x42e790
    u8[unit + 0x20] = trunc8(MoveDelayOfBattleUnit 0x423eab(unit))     # move countdown ; 0x42e795-0x42e79b
    if u32[0x478f44] != 0, BattleViewWarriorSpritePlace 0x4521dc(unit, 0) ; 0x42e79e-0x42e7ae
    go to done                                               ; 0x42e7b3
end
u8 old_column = u8[unit + 0x19]     # kept in register bl     ; 0x42e7b8
u8 old_row = u8[unit + 0x1a]     # kept in local [ebp-0x19]  ; 0x42e7bb-0x42e7be
if u32[0x4d186c] == 3     # air                              ; 0x42e7c1-0x42e7c8
    if sx8(i8[0x49854b + 24 * u32[unit + 0x4]]) == 9     # class 9 warhead ; 0x42e7ca-0x42e7e3
        BattleWarheadFlightStep 0x42e1b5(unit, target_column, target_row)     # then jumps to the moved test ; 0x42e7e5-0x42e7f0
    else
        AircraftFlightStepTowardCell 0x42e049(unit, target_column, target_row)     # then jumps to the moved test ; 0x42e7f2-0x42e7fd
    end
else
    u32[0x478f48] = (zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x8]))     # attacker-moving flag: 1 when the side is the battle record's attacking player, else 0 ; 0x42e7ff-0x42e816
    BattlePathCostMapFloodFromTarget 0x42ded8(target_column, target_row, sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a])) ; 0x42e81b-0x42e82a
    BattleGroundOrShipStepToLowestPathCost 0x42e239(unit)    ; 0x42e82f-0x42e830
end
# moved test: the old byte is zero-extended and the new one sign-extended, so a negative column or row counts as moved even when unchanged
if zx8(old_column) == sx8(i8[unit + 0x19]) and zx8(old_row) == sx8(i8[unit + 0x1a]), go to not_moved ; 0x42e835-0x42e84c
if u32[0x4d186c] != 3     # ground units and ships mark cells; aircraft mark none ; 0x42e852-0x42e859
    u8[0x4d10cc + 27 * sx8(i8[unit + 0x1c]) + sx8(i8[unit + 0x1b])] = that byte & 0xfe     # battle field cells: clear occupied bit 0x1 of the previous cell (unit + 0x1b previous column, + 0x1c previous row) ; 0x42e85b-0x42e86e
    u8[unit + 0x1b] = old_column                             ; 0x42e872
    u8[unit + 0x1c] = old_row                                ; 0x42e875-0x42e878
    u8[0x4d10cc + 27 * sx8(i8[unit + 0x1c]) + sx8(i8[unit + 0x1b])] = that byte | 1     # the cell left stays occupied ; 0x42e87b-0x42e88e
    u8[0x4d10cc + 27 * sx8(i8[unit + 0x1a]) + sx8(i8[unit + 0x19])] = that byte | 1     # the cell entered is occupied; then jumps past the air branch ; 0x42e892-0x42e8a9
else
    u8[unit + 0x1b] = old_column                             ; 0x42e8ab
    u8[unit + 0x1c] = old_row                                ; 0x42e8ae-0x42e8b1
end
u8[unit + 0x20] = trunc8(MoveDelayOfBattleUnit 0x423eab(unit))     # move countdown ; 0x42e8b4-0x42e8ba
if u32[0x4d186c] == 1     # ground: terrain change from the cell left ; 0x42e8bd-0x42e8c4
    if u8[0x4d10cc + 27 * zx8(old_row) + zx8(old_column)] & 4 != 0     # the cell left is road ; 0x42e8c6-0x42e8e7
        u8[unit + 0x20] = trunc8(u8[unit + 0x20] - 1)     # then jumps to the replay test ; 0x42e8e9-0x42e8ec
    else
        u8 cell_left = u8[0x4d10cc + 27 * zx8(old_row) + zx8(old_column)] ; 0x42e8ee-0x42e903
        u8[unit + 0x20] = trunc8(u8[unit + 0x20] + u8[0x478f28 + 4 * (zx8(cell_left) >> 4)])     # terrain move change table, first byte of each 4-byte entry, by the cell type in the high 4 bits ; 0x42e907-0x42e911
    end
end
if u32[0x478f44] != 0     # watched replay: place the sprite from the old cell, with the countdown + 1 as its glide time ; 0x42e914-0x42e91b
    u8 new_column = u8[unit + 0x19]     # local [ebp-0x1a]    ; 0x42e91d-0x42e920
    u8 new_row = u8[unit + 0x1a]     # local [ebp-0x1b]       ; 0x42e923-0x42e926
    u8[unit + 0x19] = old_column                             ; 0x42e929
    u8[unit + 0x1a] = old_row                                ; 0x42e92c-0x42e92f
    BattleViewWarriorSpritePlace 0x4521dc(unit, zx8(u8[unit + 0x20]) + 1) ; 0x42e932-0x42e93a
    u8[unit + 0x19] = new_column                             ; 0x42e93f-0x42e942
    u8[unit + 0x1a] = new_row                                ; 0x42e945-0x42e948
end
u8[unit + 0x22] = 0     # failed-move count                  ; 0x42e94b
go to done                                                   ; 0x42e94f
not_moved: u8[unit + 0x20] = 0     # move countdown: tries again next tick ; 0x42e951
u8[unit + 0x22] = trunc8(u8[unit + 0x22] + 1)     # failed-move count ; 0x42e955
if u32[0x478f44] != 0, BattleViewWarriorSpritePlace 0x4521dc(unit, 0) ; 0x42e958-0x42e964
if u8[unit + 0x22] > 100 (unsigned)     # 101 failed moves with no move in between (stops, face-only ticks and ticks with no destination leave the count) ; 0x42e969-0x42e96d
    BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e3da(unit)     # the unit leaves the field      ; 0x42e96f-0x42e970
    u8[unit + 0x22] = 0                                      ; 0x42e975
end
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x42e979-0x42e97f
```
