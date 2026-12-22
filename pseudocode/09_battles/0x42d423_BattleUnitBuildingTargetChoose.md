# 0x42d423 BattleUnitBuildingTargetChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42d423 |
| Name | BattleUnitBuildingTargetChoose |
| Range | 0x42d423-0x42d5e0 445 sha256:50ce38e1ed0ede27aa503a3eeb25aec15eb8d0ff304043666cc06e28e9b3aa07 |
| System | 9 |
| File | 09_battles/0x42d423_BattleUnitBuildingTargetChoose.md |
| Status | written |
| Build order | 3 |
| Tracker | 982 |
| Rules | F20.2 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (battle unit record choosing a building target); in_range_only:u32@[ebp+0xc] (not 0: only buildings within the unit's firing range, ignored for warheads; 0x42d7ae passes 0, 0x42da92 passes its own argument 2) |
| Returns | u32@eax the squared distance (column difference squared + row difference squared) from the unit to the nearest footprint cell of the building picked, or to the fortification found for Attack Forts; 0xffffffff when none; for a warhead, the distance to the building with the most hit points left |
| Reads | 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead); 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4; 10 missile building); 0x4d10c4:ptr current battle record, + 0x60 (ptr first battle building); 0x4d1868:u32 squared distance of the last target search (read back after 0x42d319 finds a fortification); unit + 0x4 (u32 unit type), + 0x9 (u8 battle order), + 0x19 (i8 column), + 0x1a (i8 row); battle building + 0x4 (i16 building type), + 0x8 (i16 battle damage), + 0xe (i16 battle hit points), + 0x10 (ptr next battle building) |
| Writes | unit + 0x2c (ptr building target: the building picked, 0 when none, and 0 after the any-building repeat search; not written when Attack Forts finds a fortification); unit + 0x9 (u8 battle order: set to 4 for the repeat search, then put back); 0x4d1868:u32 squared distance of the last target search = the result |
| Random | none |
| Calls | 0x42d319 BattleUnitTargetNearestEnemyFortification; 0x42cefa BuildingFootprintNearestCell; 0x42d2c0 BattleBuildingPickedByEnoughWarheads; 0x423f6e RangeSquaredOfBattleUnit; 0x42d423 BattleUnitBuildingTargetChoose |
| Called by | 0x42d423 BattleUnitBuildingTargetChoose; 0x42d7ae BattleWarheadTargetChoiceAndDetonation; 0x42da92 BattleUnitTargetChooseOnMoveOrFire |
| Data | units.csv; buildings.csv |
| Tests | T3-0x42d423-01 |

## What it does

Chooses a battle unit's building target (spec F20.2 .236088, .237837). Attack Forts (order 18) first tries the nearest enemy fortification (0x42d319) and returns its distance when one is found; Attack <kind> (orders above 4) looks only at standing buildings of family order - 4; a warhead takes the standing building not already taken by enough warheads (0x42d2c0) with the most hit points left (missile buildings count 50 more; the first of equals), any other unit the nearest by footprint cell (0x42cefa), within its range (0x423f6e) when in_range_only is set, with a hit point tie-break (spec .236088); with no building of the wanted family it searches again as Attack Buildings (order 4), keeps that distance, but clears the building target.

## How it is used

Called by the target choice 0x42da92 for an attacker that is not a warhead, not a Juggernaut and not on Attack Units Only (order 3), and by the warhead choice 0x42d7ae (argument 2 = 0, not for order 3); it calls itself once for the any-building repeat search. 0x42da92 ends the choice when the order is 4 or more and unit + 0x2c is set, else it runs the unit search with this distance as the nearest so far.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x42d423-0x42d42b
ptr unit = argument 1     # battle unit record choosing a building target; argument 2 is the in-range-only flag ; 0x42d42c
i32 is_warhead = (sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 9)     # unit table byte 11 class 9: 1 for a warhead, else 0 (sete, then and 1) ; 0x42d42f-0x42d446
ptr best_building = 0                                            ; 0x42d449-0x42d44b
u32 best_distance = 0xffffffff     # squared distance to the building picked; none yet ; 0x42d44e
u32 best_hit_points_left = 0 if is_warhead != 0 else 0xffffffff     # a warhead looks for the most hit points left, from 0; any other unit breaks a distance tie by fewer ; 0x42d455-0x42d45e
i16 wanted_family = 0     # 0: any building                      ; 0x42d461
if u8[unit + 0x9] > 4 (unsigned)     # battle order 5 or more    ; 0x42d467-0x42d46b
    wanted_family = trunc16(zx8(u8[unit + 0x9]) - 4)     # Attack <kind>: building family = order - 4 ; 0x42d46d-0x42d476
end
if u8[unit + 0x9] == 0x12     # order 18, Attack Forts           ; 0x42d47a-0x42d47e
    if BattleUnitTargetNearestEnemyFortification 0x42d319(unit, argument 2) + 1 != 0     # nearest enemy fortification search; it gives -1 when there is none ; 0x42d480-0x42d48a
        return u32[0x4d1868]     # the fortification's squared distance, stored by 0x42d319 ; 0x42d48c-0x42d491
    end
    wanted_family = 0     # no fortification: any building       ; 0x42d496
end
ptr building = u32[u32[0x4d10c4] + 0x60]     # current battle record + 0x60: first battle building ; 0x42d49c-0x42d4a1
while building != 0     # tested at the end of each pass, and once before the first ; 0x42d4a4-0x42d4a6, 0x42d59b-0x42d59d
    if i16[building + 0x8] < i16[building + 0xe] (signed)     # battle damage below battle hit points: still standing ; 0x42d4ac-0x42d4b4
        and (wanted_family == 0                                  ; 0x42d4ba-0x42d4bf
            or sx8(i8[0x4979ab + sx16(i16[building + 0x4]) * 40]) == sx16(wanted_family))     # building table byte 7 family of its type ; 0x42d4c1-0x42d4d6
        # nearest_column (i32, [ebp-0x18]) and nearest_row (i32, [ebp-0x1c]) are written by the call
        BuildingFootprintNearestCell 0x42cefa(building, sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]), address of nearest_column, address of nearest_row)     # the unit's column and row ; 0x42d4dc-0x42d4ef
        i32 nearest_row_copy = nearest_row; i32 nearest_column_copy = nearest_column     # [ebp-0x20], [ebp-0x24] ; 0x42d4f4-0x42d4fd
        i32 column_difference = sx8(i8[unit + 0x19]) - nearest_column_copy ; 0x42d500-0x42d506
        i32 row_difference = sx8(i8[unit + 0x1a]) - nearest_row_copy     # kept at [ebp-0x28] ; 0x42d509-0x42d510
        u32 distance = column_difference * column_difference + row_difference * row_difference     # signed products, lower 32 bits kept ; 0x42d513-0x42d51e
        if is_warhead != 0                                       ; 0x42d520-0x42d524
            if BattleBuildingPickedByEnoughWarheads 0x42d2c0(building) == 0     # not yet taken by enough other warheads ; 0x42d526-0x42d52e
                u32 hit_points_left = sx16(i16[building + 0xe]) - sx16(i16[building + 0x8]) ; 0x42d530-0x42d538
                if sx8(i8[0x4979ab + sx16(i16[building + 0x4]) * 40]) == 0xa     # family 10: missile building ; 0x42d53a-0x42d54c
                    hit_points_left = hit_points_left + 0x32     # counts 50 more ; 0x42d54e
                end
                if hit_points_left > best_hit_points_left (unsigned)     # strictly more: the first of equals stays ; 0x42d551-0x42d554
                    best_hit_points_left = hit_points_left       ; 0x42d556
                    best_distance = distance                     ; 0x42d559
                    best_building = building                     ; 0x42d55c-0x42d55f
                end
            end
        else
            if argument 2 == 0                                ; 0x42d561-0x42d565
                or distance <= RangeSquaredOfBattleUnit 0x423f6e(unit) (signed) ; 0x42d567-0x42d56f
                if distance < best_distance (unsigned)     # nearer: taken, best_hit_points_left is left as it is ; 0x42d571-0x42d574
                    best_distance = distance                     ; 0x42d576
                    best_building = building                     ; 0x42d579-0x42d57c
                else
                    if distance == best_distance                 ; 0x42d57e-0x42d581
                        u32 tie_hit_points_left = sx16(i16[building + 0xe]) - sx16(i16[building + 0x8]) ; 0x42d583-0x42d58b
                        if tie_hit_points_left < best_hit_points_left (unsigned) ; 0x42d58d-0x42d590
                            best_hit_points_left = tie_hit_points_left ; 0x42d592
                            best_building = building             ; 0x42d595
                        end
                    end
                end
            end
        end
    end
    building = u32[building + 0x10]     # next battle building   ; 0x42d598
end
if best_building == 0 and wanted_family != 0     # Attack <kind> found no building of its family ; 0x42d5a3-0x42d5ae
    u8 saved_order = u8[unit + 0x9]                              ; 0x42d5b0
    u8[unit + 0x9] = 4     # Attack Buildings, for the repeat search over any building ; 0x42d5b3
    best_distance = BattleUnitBuildingTargetChoose 0x42d423(unit, argument 2)     # it sets unit + 0x2c itself ; 0x42d5b7-0x42d5c0
    u8[unit + 0x9] = saved_order                                 ; 0x42d5c3
end
u32[unit + 0x2c] = best_building     # building target; still 0 after the repeat search, so the building it found is cleared ; 0x42d5c6-0x42d5c9
u32[0x4d1868] = best_distance                                    ; 0x42d5cc-0x42d5cf
return best_distance                                             ; 0x42d5d4
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x42d5d7-0x42d5dd
```
