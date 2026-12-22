# 0x42f7fc BattleReplayFieldAndUnitsReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f7fc |
| Name | BattleReplayFieldAndUnitsReset |
| Range | 0x42f7fc-0x42f9eb 495 sha256:57fe44dfd7b5c208f7c376b52846566d6410ae1e94e1f168f5b82a0dd9e9ee7b |
| System | 13 |
| File | 13_interface/0x42f7fc_BattleReplayFieldAndUnitsReset.md |
| Status | written |
| Build order | 3 |
| Tracker | 1011 |
| Rules | UI U9.1; Formulas 21 (.65958) + Formulas 21 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (battle record of list 0x4d03c4 to replay, passed by 0x452e86 BattleReplayStart) |
| Returns | none |
| Reads | record + 0x0 (i16 battle seed), + 0x2 (ptr territory record), + 0x6 (i16 defending player), + 0xb (u8 settlement field flag: not 0 a land battle), + 0x58 (ptr first battle unit), + 0x60 (ptr first battle building); 0x4d10c4:ptr current battle record (read back after it is set); territory + 0x21 (u8 terrain, 0 ocean), + 0x140 (36 square records, the address is passed); battle unit + 0x4 (u32 unit type), + 0x8 (u8 side at the start), + 0xc (u8 start column), + 0xd (u8 start row), + 0xe (u8 start heading), + 0x10 (u16 damage at the start), + 0x19 (i8 column), + 0x1a (i8 row), + 0x18 (u8 side, read back after it is set), + 0x30 (ptr next battle unit); battle building + 0x4 (i16 building type), + 0x6 (u8 column), + 0x7 (u8 row), + 0x10 (ptr next battle building); 0x4979ad:i8 building table byte 9 size (40-byte records); 0x49854b:i8 unit table byte 11 class (24-byte records; 10 fortification); 0x498551:i8 unit table byte 17 movement type (3 air); 0x4bfdcc:u32 attackers alive and 0x4bfdd0:u32 defenders alive (read for the increments); 0x4d10cc:u8 battle field cells (27 x 18 bytes, + 27 x row + column; read for the or) |
| Writes | 0x4bfdc0:u32 battle tick = 0; 0x4bfdc4:i32 end tick = -1; 0x4bfdd0:u32 defenders alive = 0, then + 1 per unit on the defending side; 0x4bfdcc:u32 attackers alive = 0, then + 1 per other unit; 0x4d10c4:ptr current battle record = record; 0x4d1864:i32 battle random seed = sx16(record + 0x0); battle unit + 0x17 (u8 alive = 1), + 0x18 (u8 side = side at the start), + 0x19 and + 0x1b (u8 column and previous column = start column), + 0x1a and + 0x1c (u8 row and previous row = start row), + 0x1d (u8 heading = start heading), + 0x1e (u16 damage = damage at the start), + 0x28 (ptr unit target = 0), + 0x2c (ptr building target = 0), + 0x20 (u8 move countdown), + 0x21 (u8 fire countdown), + 0x22 (u8 failed-move count = 0); battle building + 0x8 (u16 battle damage = 0); 0x4d10cc-0x4d12b2 battle field, 27 x 18 bytes (the address is also used as a number): bit 0x1 at the cell of each unit that is not an aircraft; on a sea or open-field battle all 0, then all 0x60 (water) on an ocean territory; 0x4d12b2-0x4d1498 fortification cover layer, 27 x 18 bytes (the address is also used as a number): all 0 on a sea or open-field battle; the callees 0x42c2bd, 0x42b830 and 0x42b876 write the field and cover layer as their own cells say |
| Random | none |
| Calls | 0x42c2bd BattleFieldFillFromSettlementSquares; 0x42b830 BattleFieldBuildingBlockMark; 0x45f34c; 0x423eab MoveDelayOfBattleUnit; 0x423f19 FireDelayOfBattleUnit; 0x42b876 BattleFortificationCoverLayerFill |
| Called by | 0x452e86 BattleReplayStart |
| Data | buildings.csv; units.csv |
| Tests |  |

## What it does

Sets the battle globals back as at the real battle's start for a Combat Report replay (spec .65958): makes the record the current battle, resets tick, end tick and alive counts and loads the battle seed from the record's first 16-bit value; rebuilds the field (from the territory's settlement squares on land, with every battle building's footprint and a 2 x 2 block per fortification unit; cleared, and water at sea, otherwise); then puts every battle unit back to its start side, cell, heading and damage, alive, with no targets and fresh move and fire countdowns, marks the cells of the units that are not aircraft and counts each side, marks the buildings again with their battle damage cleared, and refills the fortification cover layer (0x42b876).

## How it is used

No random draw: it sets the battle seed 0x4d1864 (a write), and neither it nor its callees 0x42c2bd, 0x42b830, 0x45f34c, 0x423eab, 0x423f19 and 0x42b876 draw.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x42f7fc-0x42f800
ptr record_pointer = 0x4d10c4     # the address of the current battle record pointer ; 0x42f801
u32[0x4bfdc0] battle_tick = 0                                 ; 0x42f806-0x42f808
i32[0x4bfdc4] end_tick = -1     # not set: both sides stand   ; 0x42f80d
u32[0x4bfdd0] defenders_alive = 0                             ; 0x42f817-0x42f819
u32[0x4bfdcc] attackers_alive = 0                             ; 0x42f81e
u32[record_pointer] = argument 1     # 0x4d10c4 current battle record = the battle record to replay ; 0x42f823-0x42f826
ptr record = u32[record_pointer]     # read back from 0x4d10c4 before each use below ; 0x42f828
i32[0x4d1864] battle_seed = sx16(i16[record + 0x0])     # the battle's stored random seed: the re-run draws the same numbers (a write, not a draw) ; 0x42f82a-0x42f82d
if u8[record + 0xb] != 0     # settlement field flag: a land battle ; 0x42f832-0x42f838
    BattleFieldFillFromSettlementSquares 0x42c2bd(u32[record + 0x2] + 0x140)     # the territory's 36 square records, as they are now ; 0x42f83a-0x42f845
    # each battle building blocks its footprint
    ptr battle_building = u32[u32[record_pointer] + 0x60]     # first battle building ; 0x42f84a-0x42f84c
    while battle_building != 0                                ; 0x42f84f-0x42f851, 0x42f877-0x42f879
        i32 size = sx8(i8[0x4979ad + sx16(i16[battle_building + 0x4]) * 40])     # building table byte 9 size of the building type ; 0x42f853-0x42f85a
        BattleFieldBuildingBlockMark 0x42b830(zx8(u8[battle_building + 0x6]), zx8(u8[battle_building + 0x7]), size)     # column, row, size ; 0x42f862-0x42f86f
        battle_building = u32[battle_building + 0x10]     # next battle building ; 0x42f874
    end
    # each fortification unit blocks a 2 x 2 block at its cell
    ptr battle_unit = u32[u32[record_pointer] + 0x58]     # first battle unit ; 0x42f87b-0x42f87d
    while battle_unit != 0                                    ; 0x42f880-0x42f882, 0x42f8ab-0x42f8ad
        if sx8(i8[0x49854b + u32[battle_unit + 0x4] * 24]) == 0xa     # unit table byte 11 class 10: fortification ; 0x42f884-0x42f895
            BattleFieldBuildingBlockMark 0x42b830(sx8(i8[battle_unit + 0x19]), sx8(i8[battle_unit + 0x1a]), 1)     # column and row as the last run left them (read before the reset below), size 1 ; 0x42f897-0x42f8a3
        end
        battle_unit = u32[battle_unit + 0x30]     # next battle unit ; 0x42f8a8
    end
else
    # 0x42f8af jumps past this else block to the unit reset
    call 0x45f34c(0x4d10cc, 0, 0x1e6)     # memset (cdecl): battle field, 27 x 18 cells, to 0 ; 0x42f8af, 0x42f8b1-0x42f8c2
    call 0x45f34c(0x4d12b2, 0, 0x1e6)     # memset (cdecl): fortification cover layer, 27 x 18 cells, to 0 ; 0x42f8c5-0x42f8d6
    if u8[u32[u32[record_pointer] + 0x2] + 0x21] == 0     # the battle territory's terrain: ocean ; 0x42f8d9-0x42f8e2
        call 0x45f34c(0x4d10cc, 0x60, 0x1e6)     # memset (cdecl): every cell type 6, water ; 0x42f8e4-0x42f8f5
    end
end
# every battle unit back to its start state
battle_unit = u32[u32[record_pointer] + 0x58]     # first battle unit ; 0x42f8f8-0x42f8fa
while battle_unit != 0                                        ; 0x42f8fd-0x42f8ff, 0x42f9a1-0x42f9a3
    u8[battle_unit + 0x17] = 1     # alive                    ; 0x42f905
    u8[battle_unit + 0x18] = u8[battle_unit + 0x8]     # side now = side at the start ; 0x42f909-0x42f90c
    u8[battle_unit + 0x1b] = u8[battle_unit + 0xc]     # previous column = start column ; 0x42f90f-0x42f912
    u8[battle_unit + 0x19] = u8[battle_unit + 0xc]     # column = start column ; 0x42f915
    u8[battle_unit + 0x1c] = u8[battle_unit + 0xd]     # previous row = start row ; 0x42f918-0x42f91b
    u8[battle_unit + 0x1a] = u8[battle_unit + 0xd]     # row = start row ; 0x42f91e
    u8[battle_unit + 0x1d] = u8[battle_unit + 0xe]     # heading = start heading ; 0x42f921-0x42f924
    u16[battle_unit + 0x1e] = u16[battle_unit + 0x10]     # damage = damage at the start ; 0x42f927-0x42f92b
    u32[battle_unit + 0x28] = 0     # unit target              ; 0x42f92f-0x42f931
    u32[battle_unit + 0x2c] = 0     # building target          ; 0x42f934-0x42f936
    u8[battle_unit + 0x20] = trunc8(MoveDelayOfBattleUnit 0x423eab(battle_unit))     # move countdown ; 0x42f939-0x42f93f
    u8[battle_unit + 0x21] = trunc8(FireDelayOfBattleUnit 0x423f19(battle_unit))     # fire countdown ; 0x42f942-0x42f948
    u8[battle_unit + 0x22] = 0     # failed-move count         ; 0x42f94b
    if sx8(i8[0x498551 + u32[battle_unit + 0x4] * 24]) != 3     # unit table byte 17 movement type is not 3 air ; 0x42f94f-0x42f960
        u8[0x4d10cc + sx8(i8[battle_unit + 0x1a]) * 27 + sx8(i8[battle_unit + 0x19])] = u8[0x4d10cc + sx8(i8[battle_unit + 0x1a]) * 27 + sx8(i8[battle_unit + 0x19])] | 1     # battle field cell of the unit's row and column: bit 0, a unit stands here ; 0x42f962-0x42f975
    end
    if zx8(u8[battle_unit + 0x18]) == sx16(i16[u32[record_pointer] + 0x6])     # on the defending player's side (cmp, sete, and 1) ; 0x42f979-0x42f98e
        u32[0x4bfdd0] = u32[0x4bfdd0] + 1     # defenders alive ; 0x42f990-0x42f996
    else
        u32[0x4bfdcc] = u32[0x4bfdcc] + 1     # attackers alive ; 0x42f998
    end
    battle_unit = u32[battle_unit + 0x30]     # next battle unit ; 0x42f99e
end
# every battle building blocks its footprint again, its battle damage cleared
battle_building = u32[u32[record_pointer] + 0x60]     # first battle building ; 0x42f9a9-0x42f9ab
while battle_building != 0                                    ; 0x42f9ae-0x42f9b0, 0x42f9dc-0x42f9de
    size = sx8(i8[0x4979ad + sx16(i16[battle_building + 0x4]) * 40])     # building table byte 9 size ; 0x42f9b2-0x42f9b9
    BattleFieldBuildingBlockMark 0x42b830(zx8(u8[battle_building + 0x6]), zx8(u8[battle_building + 0x7]), size)     # column, row, size ; 0x42f9c1-0x42f9ce
    u16[battle_building + 0x8] = 0     # battle damage         ; 0x42f9d3
    battle_building = u32[battle_building + 0x10]     # next battle building ; 0x42f9d9
end
BattleFortificationCoverLayerFill 0x42b876()                  ; 0x42f9e0
frame pop esi; pop ebx; pop ebp; ret 4                        ; 0x42f9e5-0x42f9e8
```
