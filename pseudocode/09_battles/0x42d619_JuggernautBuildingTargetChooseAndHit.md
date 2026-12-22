# 0x42d619 JuggernautBuildingTargetChooseAndHit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42d619 |
| Name | JuggernautBuildingTargetChooseAndHit |
| Range | 0x42d619-0x42d7ae 405 sha256:4b491cddc476702c8afbc12401525dd8f17fefd887693b57e29dc2b0a308a973 |
| System | 9 |
| File | 09_battles/0x42d619_JuggernautBuildingTargetChooseAndHit.md |
| Status | written |
| Build order | 8 |
| Tracker | 984 |
| Rules | F20.2 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (battle unit record of a Juggernaut); firing:u32@[ebp+0xc] (the target choice 0x42da92's argument 2: not 0 when called from the fire step 0x42eaec, 0 when moving; passed on to 0x42da92 and to the repeat call) |
| Returns | none |
| Reads | unit + 0x19 (i8 column), + 0x1a (i8 row), + 0x2c (ptr building target); battle building + 0x4 (i16 building type), + 0x8 (i16 battle damage), + 0xe (i16 battle hit points), + 0x10 (ptr next battle building); 0x4d10c4:ptr current battle record, + 0x60 (ptr first battle building); 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4; 1 farms); 0x478f44:u32 watched battle replay flag (1 while a battle is replayed) |
| Writes | unit + 0x28 (ptr unit target = 0), + 0x2c (ptr building target: 0 when its building is destroyed and it is adjacent while moving; the nearest new building), + 0x9 (u8 battle order: 4 Attack Buildings around the call of 0x42da92, then 2 Juggernaut); 0x4d1868:u32 squared distance to the target = 9,999, then 0 when adjacent to its building |
| Random | none |
| Calls | 0x42cefa BuildingFootprintNearestCell; 0x423c2d AttackOfBattleUnit; 0x42d137 BattleBuildingHitDamageAdd; 0x42cf85 BattleUnitDamageAddAndDestroy; 0x452a38 SoundEffectBattleJuggernautBuildingHit; 0x42d619 JuggernautBuildingTargetChooseAndHit; 0x45287b SoundEffectJuggernautLoopStart; 0x42d5e0 BattleBuildingPickedByJuggernaut; 0x42da92 BattleUnitTargetChooseOnMoveOrFire |
| Called by | 0x42d619 JuggernautBuildingTargetChooseAndHit; 0x42da92 BattleUnitTargetChooseOnMoveOrFire |
| Data | buildings.csv |
| Tests | T3-0x42d619-01 |

## What it does

Target choice of a Juggernaut (spec F20.2 .235546): it clears the unit target and sets the target distance 0x4d1868 to 9,999. With a building target adjacent (dx x dx + dy x dy to its nearest cell at most 2, signed) the distance becomes 0; when firing it adds its attack to the building (0x42d137) and 2 damage to itself (0x42cf85), when moving it drops a destroyed building (battle damage at least battle hit points) and chooses again; not adjacent, it keeps the building. With none, it takes the nearest standing building that is not a farm (family 1) and that no Juggernaut has picked (0x42d5e0), strictly nearer by an unsigned compare (the first wins a tie), and with no such building it chooses as Attack Buildings (order 4) through 0x42da92, where Juggernaut does not apply (0x424132 needs order 2): a building found there, a farm or one another Juggernaut picked included, becomes its building target and is kept and hit as above from the next call.

## How it is used

Draws: none of its own. On a replay only, its callees draw from the first generator for display: when firing adjacent, 0x42d137 (explosion effects 0x45254c when the building blows up), then 0x42cf85 (0x452b50 when the Juggernaut dies), then 0x452a38 (1 draw for the sound pitch in 0x44edba); not adjacent, 0x45287b (its engine loop draws and reseeds the first generator). The battle seed 0x4d1864 is drawn only by the tie-break of call 0x42da92 (reached when no building is left; see that routine). Called by the target choice 0x42da92 when Juggernaut applies (0x424132); the fire step 0x42eaec fires only when the unit's squared range is at least 0x4d1868, so a Juggernaut fires only while adjacent to its building.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi ; 0x42d619-0x42d620
ptr unit = argument 1     # battle unit record of the Juggernaut ; 0x42d621
u32[unit + 0x28] = 0     # unit target: none                   ; 0x42d624-0x42d626
u32[0x4d1868] = 0x270f     # squared distance to the target = 9,999 ; 0x42d629
if u32[unit + 0x2c] != 0     # it already has a building target  ; 0x42d633-0x42d637
    # i32 nearest_column at [ebp-0x4], i32 nearest_row at [ebp-0x8]: filled by 0x42cefa
    BuildingFootprintNearestCell 0x42cefa(u32[unit + 0x2c], sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]), address of nearest_column, address of nearest_row) ; 0x42d63d-0x42d652
    i32 nearest_row_copy = nearest_row; i32 nearest_column_copy = nearest_column     # [ebp-0xc], [ebp-0x10] ; 0x42d657-0x42d660
    i32 dx = sx8(i8[unit + 0x19]) - nearest_column_copy          ; 0x42d663-0x42d669
    i32 dy = sx8(i8[unit + 0x1a]) - nearest_row_copy             ; 0x42d66c-0x42d670
    i32 distance_squared = lower32(dx * dx) + dy * dy     # signed products, lower 32 bits kept ; 0x42d673-0x42d67c
    if distance_squared <= 2 (signed)     # adjacent              ; 0x42d67e-0x42d681
        u32[0x4d1868] = 0     # squared distance to the target   ; 0x42d683-0x42d685
        if argument 2 != 0     # firing                          ; 0x42d68a-0x42d68e
            BattleBuildingHitDamageAdd 0x42d137(u32[unit + 0x2c], AttackOfBattleUnit 0x423c2d(unit))     # its attack to the building ; 0x42d690-0x42d69a
            BattleUnitDamageAddAndDestroy 0x42cf85(unit, 2, 0)     # 2 damage to the Juggernaut itself ; 0x42d69f-0x42d6a4
            if u32[0x478f44] != 0     # watched battle replay flag ; 0x42d6a9-0x42d6b0
                SoundEffectBattleJuggernautBuildingHit 0x452a38(unit)     # building hit effect and sound ; 0x42d6b6-0x42d6b7
            end
            return     # jumps to the frame exit                ; 0x42d6bc
        end
        # moving: drop the building once it is destroyed and choose again
        if i16[u32[unit + 0x2c] + 0x8] < i16[u32[unit + 0x2c] + 0xe] (signed), return     # battle damage below battle hit points: keep it; jumps to the frame exit ; 0x42d6c1-0x42d6cf
        u32[unit + 0x2c] = 0     # building target: none           ; 0x42d6d5-0x42d6d7
        JuggernautBuildingTargetChooseAndHit 0x42d619(unit, argument 2)     # this routine again, with no building target ; 0x42d6da-0x42d6de
        return     # jumps to the frame exit                    ; 0x42d6e3
    end
    if u32[0x478f44] != 0     # not adjacent; watched battle replay flag ; 0x42d6e8-0x42d6ef
        SoundEffectJuggernautLoopStart 0x45287b(unit)     # Juggernaut engine sound loop ; 0x42d6f5-0x42d6f6
    end
    return     # jumps to the frame exit                        ; 0x42d6fb
end
# no building target: take the nearest standing building that is not a farm and that no Juggernaut has picked
u32 best_distance_squared = 0xffffffff                           ; 0x42d700
ptr building = u32[u32[0x4d10c4] + 0x60]     # current battle record + 0x60: first battle building ; 0x42d707-0x42d70c
while building != 0     # tested at 0x42d70f before the first pass and at 0x42d78b after each ; 0x42d70f-0x42d711, 0x42d78b-0x42d78d
    if sx8(i8[0x4979ab + sx16(i16[building + 0x4]) * 40]) - 1 != 0     # building table byte 7 family of its type: not 1 (farm) ; 0x42d713-0x42d723
        if i16[building + 0x8] < i16[building + 0xe] (signed)     # battle damage below battle hit points: standing ; 0x42d725-0x42d72d
            if BattleBuildingPickedByJuggernaut 0x42d5e0(building) == 0 ; 0x42d72f-0x42d737
                # i32 column at [ebp-0x18], i32 row at [ebp-0x1c]: filled by 0x42cefa
                BuildingFootprintNearestCell 0x42cefa(building, sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]), address of column, address of row) ; 0x42d739-0x42d74c
                i32 row_copy = row; i32 column_copy = column     # [ebp-0x20], [ebp-0x24] ; 0x42d751-0x42d75a
                i32 dx = sx8(i8[unit + 0x19]) - column_copy      ; 0x42d75d-0x42d763
                i32 dy = sx8(i8[unit + 0x1a]) - row_copy     # kept in [ebp-0x28] ; 0x42d766-0x42d76d
                u32 distance_squared = lower32(dx * dx) + dy * dy     # signed products, lower 32 bits kept ; 0x42d770-0x42d77b
                if distance_squared < best_distance_squared (unsigned)     # strictly nearer: the first wins a tie ; 0x42d77d-0x42d780
                    u32[unit + 0x2c] = building     # building target ; 0x42d782
                    best_distance_squared = distance_squared     ; 0x42d785
                end
            end
        end
    end
    building = u32[building + 0x10]     # next battle building   ; 0x42d788
end
if u32[unit + 0x2c] == 0     # no building left                  ; 0x42d78f-0x42d793
    u8[unit + 0x9] = 4     # battle order Attack Buildings for the choice ; 0x42d795
    BattleUnitTargetChooseOnMoveOrFire 0x42da92(unit, argument 2)     # the general target choice ; 0x42d799-0x42d79d
    u8[unit + 0x9] = 2     # battle order back to Juggernaut     ; 0x42d7a2
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8          ; 0x42d7a6-0x42d7ab
```
