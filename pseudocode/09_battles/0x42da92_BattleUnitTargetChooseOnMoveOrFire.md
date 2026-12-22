# 0x42da92 BattleUnitTargetChooseOnMoveOrFire
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42da92 |
| Name | BattleUnitTargetChooseOnMoveOrFire |
| Range | 0x42da92-0x42dd0c 634 sha256:1180f45a67dc639e907dfa3b7fda59956876f8e668d8bf4ea897280a81c9a2fc |
| System | 9 |
| File | 09_battles/0x42da92_BattleUnitTargetChooseOnMoveOrFire.md |
| Status | written |
| Build order | 8 |
| Tracker | 986 |
| Rules | F20.2 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (battle unit record choosing its target); in_range_only:u32@[ebp+0xc] (not 0: only unit targets within the unit's firing range; the fire step 0x42eaec passes 1, the move step 0x42e5ab passes 0, 0x42d619 passes its own argument 2) |
| Returns | none (eax is left holding 0x42d7ae's or 0x42d619's result, or the squared distance; no caller reads it) |
| Reads | unit + 0x4 (u32 unit type), + 0x9 (u8 battle order), + 0x18 (u8 side: player number), + 0x19 (i8 column), + 0x1a (i8 row), + 0x28 (ptr unit target, after the building choice), + 0x2c (ptr building target, after the building choice); candidate battle unit + 0x4 (u32 unit type; 6 Fusion Cannon), + 0xa (i16 experience), + 0x17 (u8 alive), + 0x18 (u8 side), + 0x19 (i8 column), + 0x1a (i8 row), + 0x1e (i16 damage), + 0x28 (ptr unit target), + 0x2c (ptr building target), + 0x30 (ptr next battle unit); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead); 0x4d10c4:ptr current battle record, + 0x6 (i16 defending player), + 0x58 (ptr first battle unit); 0x4d1864:u32 battle random seed (only in the tie-break, which never runs) |
| Writes | unit + 0x28 (ptr unit target: 0 before the building choice; each candidate in turn while it is scored; then the best candidate, 0 when none; 0 when a building ends the choice); unit + 0x2c (ptr building target = 0 for a defender or Attack Units Only); 0x4d1868:u32 squared distance to the target (the unit target's, else the building's; 0xffffffff when neither); 0x4d1864:u32 battle random seed = seed x 0x41c64e6d + 0x3039 (lower 32 bits), only in the tie-break, which never runs |
| Random | none |
| Calls | 0x42d7ae BattleWarheadTargetChoiceAndDetonation; 0x424132 JuggernautRaceValueOfBattleUnit; 0x42d619 JuggernautBuildingTargetChooseAndHit; 0x42d423 BattleUnitBuildingTargetChoose; 0x423f6e RangeSquaredOfBattleUnit; 0x423d6c DefenseOfBattleUnit; 0x423c2d AttackOfBattleUnit |
| Called by | 0x42d619 JuggernautBuildingTargetChooseAndHit; 0x42e5ab BattleUnitMoveStep; 0x42eaec BattleUnitFireStep |
| Data | units.csv |
| Tests | T3-0x42da92-01 |

## What it does

Chooses a battle unit's target (spec F20.2 .236088, .236866): a warhead goes to 0x42d7ae and a Juggernaut to 0x42d619; an attacker not on Attack Units Only first takes a building (0x42d423), which ends the choice for Attack Forts with a fortification found and for orders 4 and above with a building target; else it scores every living enemy unit (within range when in_range_only is set) with 256 adjacent, 128 targets this unit, 64 no farther than the nearest so far, 32 killable, 16 has a building target, 8 damaged, 4 Fusion Cannon, 2 experience at least the highest so far, and takes the first whose score is higher (unsigned) than the best so far. It stores the target's squared distance in 0x4d1868.

## How it is used

Draw order: the routine's own draws are the inline battle-seed tie-break (0x42dc75, then repeated at 0x42dc9f until the draw differs from the last), which can never run; of its callees, BattleWarheadTargetChoiceAndDetonation 0x42d7ae and JuggernautBuildingTargetChooseAndHit 0x42d619 step no battle seed of their own and draw from the first generator only in a watched replay (0x478f44), in the order their files give, and 0x42d423, 0x424132, 0x423f6e, 0x423d6c and 0x423c2d draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x42da92-0x42da9a
ptr unit = argument 1     # battle unit record choosing its target; argument 2 is the in-range-only flag (1 when firing, 0 when moving) ; 0x42da9b
# 0x49854b unit table byte 11 class (24-byte records from 0x498540), by unit type (+0x4)
u32 is_warhead = (sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 9)     # class 9: 1 for a warhead, else 0 (sete, then and 1) ; 0x42da9e-0x42dab2
if is_warhead != 0                                                 ; 0x42dab5-0x42dab7
    BattleWarheadTargetChoiceAndDetonation 0x42d7ae(unit)     # the warhead's target choice; its result is left in eax ; 0x42dab9-0x42daba
    return     # jumps to the frame exit                           ; 0x42dabf
end
if JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0     # Juggernaut applies ; 0x42dac4-0x42dacc
    JuggernautBuildingTargetChooseAndHit 0x42d619(unit, argument 2)     # the Juggernaut's target choice; its result is left in eax ; 0x42dace-0x42dad2
    return     # jumps to the frame exit                           ; 0x42dad7
end
ptr best_target = 0     # the unit target chosen so far          ; 0x42dadc-0x42dade
u32 best_distance = 0xffffffff     # squared distance of the nearest so far; none yet ; 0x42dae1
u32 best_experience = 0     # highest experience so far           ; 0x42dae8-0x42daea
u32 best_score = 0                                                 ; 0x42daed-0x42daef
u32 last_draw = 0     # the tie-break's last random number (the tie-break never runs, see below) ; 0x42daf2-0x42daf4
u32 side = zx8(u8[unit + 0x18])     # side: player number          ; 0x42daf7-0x42daf9
ptr battle = u32[0x4d10c4]     # current battle record              ; 0x42dafc
u32 is_defender = (side == sx16(i16[battle + 0x6]))     # the battle record's defending player; sete, then and 1 ; 0x42db02-0x42db0b
if is_defender != 0 or u8[unit + 0x9] == 3     # a defender, or battle order 3 Attack Units Only ; 0x42db0e-0x42db16
    u32[unit + 0x2c] = 0     # no building target                  ; 0x42db18-0x42db1a
    # jumps to the unit search                                     ; 0x42db1d
else
    u32[unit + 0x28] = 0     # no unit target                      ; 0x42db1f-0x42db21
    best_distance = BattleUnitBuildingTargetChoose 0x42d423(unit, argument 2)     # squared distance to the building (or fortification) found, 0xffffffff when none ; 0x42db24-0x42db2d
    if u8[unit + 0x9] == 0x12 and u32[unit + 0x28] != 0     # Attack Forts (order 18) found a fortification unit ; 0x42db30-0x42db3a
        u32[0x4d1868] = best_distance     # squared distance to the target ; 0x42db3c-0x42db3f
        return     # jumps to the frame exit                       ; 0x42db44
    end
    if u8[unit + 0x9] >= 4 (unsigned) and u32[unit + 0x2c] != 0     # Attack Buildings, Attack <kind> or Attack Forts, with a building target ; 0x42db49-0x42db53
        u32[unit + 0x28] = 0     # no unit target                  ; 0x42db55-0x42db57
        u32[0x4d1868] = best_distance     # squared distance to the target ; 0x42db5a-0x42db5d
        return     # jumps to the frame exit                       ; 0x42db62
    end
end
# Unit search: score every living enemy unit in battle-list order; best_distance starts from the building found, if any
ptr candidate = u32[u32[0x4d10c4] + 0x58]     # the battle record's first battle unit ; 0x42db67-0x42db6c
if candidate != 0                                                  ; 0x42db6f-0x42db71
    while candidate != 0     # tested at the end of each pass; the first pass always runs ; 0x42dced-0x42dcef
        u32 score = 0                                              ; 0x42db77
        if u8[candidate + 0x17] != 0 and u8[candidate + 0x18] != u8[unit + 0x18]     # alive, and of the other side ; 0x42db79-0x42db89
            u32[unit + 0x28] = candidate     # unit target set to the candidate while it is scored (put right after the loop) ; 0x42db8f
            i32 candidate_row = sx8(i8[candidate + 0x1a])          ; 0x42db92-0x42db96
            i32 candidate_column = sx8(i8[candidate + 0x19])       ; 0x42db99-0x42db9d
            i32 column_difference = sx8(i8[unit + 0x19]) - candidate_column ; 0x42dba0-0x42dba9
            i32 row_difference = sx8(i8[unit + 0x1a]) - candidate_row ; 0x42dbac-0x42dbb3
            u32 distance = column_difference * column_difference + row_difference * row_difference     # squared distance; signed products, lower 32 bits kept ; 0x42dbb6-0x42dbc5
            if argument 2 == 0 or RangeSquaredOfBattleUnit 0x423f6e(unit) >= distance (signed)     # moving, or within the range when firing ; 0x42dbc8-0x42dbd7
                if distance <= 2 (signed)     # adjacent          ; 0x42dbdd-0x42dbe1
                    score = score + 0x100     # 256                ; 0x42dbe3
                end
                if u32[candidate + 0x28] == unit     # it targets this unit ; 0x42dbe9-0x42dbec
                    score = score + 0x80     # 128                 ; 0x42dbee
                end
                if distance <= best_distance (unsigned)     # no farther than the nearest so far ; 0x42dbf4-0x42dbfa
                    score = score + 0x40     # 64                  ; 0x42dbfc
                    if distance < best_distance (unsigned)     # a new nearest ; 0x42dbff-0x42dc05
                        best_distance = distance                   ; 0x42dc07-0x42dc0a
                        best_score = best_score & 0xffffffbf     # take bit 0x40 off the best score ; 0x42dc0d
                    end
                end
                i32 defense_left = DefenseOfBattleUnit 0x423d6c(candidate) - sx16(i16[candidate + 0x1e])     # defense minus damage ; 0x42dc11-0x42dc1d
                if defense_left <= AttackOfBattleUnit 0x423c2d(unit) (signed)     # this unit's attack would destroy it ; 0x42dc1e-0x42dc27
                    score = score + 0x20     # 32                  ; 0x42dc29
                end
                if u32[candidate + 0x2c] != 0     # it has a building target ; 0x42dc2c-0x42dc30
                    score = score + 0x10     # 16                  ; 0x42dc32
                end
                if sx16(i16[candidate + 0x1e]) > 0 (signed)     # damaged ; 0x42dc35-0x42dc3a
                    score = score + 8                              ; 0x42dc3c
                end
                if u32[candidate + 0x4] == 6     # unit type 6 Fusion Cannon ; 0x42dc3f-0x42dc43
                    score = score + 4                              ; 0x42dc45
                end
                if sx16(i16[candidate + 0xa]) >= best_experience (unsigned)     # experience at least the highest so far ; 0x42dc48-0x42dc4f
                    score = score + 2                              ; 0x42dc51
                    if sx16(i16[candidate + 0xa]) > best_experience (unsigned)     # a new highest ; 0x42dc54-0x42dc5b
                        best_experience = sx16(i16[candidate + 0xa]) ; 0x42dc5d-0x42dc61
                        best_score = best_score & 0xfffffffd     # take bit 0x2 off the best score ; 0x42dc64
                    end
                end
                # Random tie-break. It never runs: distance < best_distance gives score bit 0x40 and has just taken bit 0x40 off best_score, so score == best_score cannot hold with it
                if score == best_score and distance < best_distance (unsigned) ; 0x42dc68-0x42dc73
                    u32[0x4d1864] = u32[0x4d1864] * 0x41c64e6d + 0x3039     # battle random seed: x 1,103,515,245 + 12,345, lower 32 bits kept ; 0x42dc75-0x42dc84
                    u32 draw = (u32[0x4d1864] >> 16) mod 0xffffffff     # upper 16 bits of the new seed, 0 to 65,535 (unsigned division, remainder kept; it equals the shifted seed) ; 0x42dc89-0x42dc98
                    while draw == last_draw     # draw again until it differs from the last one ; 0x42dc9a-0x42dc9d, 0x42dcc4-0x42dcc7
                        u32[0x4d1864] = u32[0x4d1864] * 0x41c64e6d + 0x3039     # battle random seed, as above ; 0x42dc9f-0x42dcae
                        draw = (u32[0x4d1864] >> 16) mod 0xffffffff     # as above ; 0x42dcb3-0x42dcc2
                    end
                    if draw > last_draw (unsigned)                 ; 0x42dcc9-0x42dccc
                        score = score + 1                          ; 0x42dcce
                    end
                    last_draw = draw                               ; 0x42dccf
                end
                if score > best_score (unsigned)     # beats the best so far: the new target ; 0x42dcd2-0x42dcd5
                    best_target = candidate                        ; 0x42dcd7
                    best_score = score                             ; 0x42dcda
                    best_distance = distance                       ; 0x42dcdd-0x42dce0
                    best_experience = sx16(i16[candidate + 0xa])   ; 0x42dce3-0x42dce7
                end
            end
        end
        candidate = u32[candidate + 0x30]     # next battle unit   ; 0x42dcea
    end
end
u32[unit + 0x28] = best_target     # unit target: the best candidate, 0 when none ; 0x42dcf5-0x42dcf8
u32[0x4d1868] = best_distance     # squared distance to the target (to the building when no unit was chosen; 0xffffffff when neither) ; 0x42dcfb-0x42dcfe
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8      ; 0x42dd03-0x42dd09
```
