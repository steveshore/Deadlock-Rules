# 0x42eaec BattleUnitFireStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42eaec |
| Name | BattleUnitFireStep |
| Range | 0x42eaec-0x42ed4e 610 sha256:88f1529d6247d847a999cc7842085c9d6fd4e611e2abb52f026732e9e75c3299 |
| System | 9 |
| File | 09_battles/0x42eaec_BattleUnitFireStep.md |
| Status | written |
| Build order | 9 |
| Tracker | 999 |
| Rules | F20.2 + F11.2 |
| Arguments | stdcall ret 4; shooter:ptr@[ebp+8] (battle unit record of the unit whose fire countdown reached 0; 0 does nothing) |
| Returns | none |
| Reads | shooter + 0x4 (u32 unit type), + 0xa (u16 experience), + 0x17 (u8 alive), + 0x19 (i8 column), + 0x1a (i8 row), + 0x21 (u8 fire countdown), + 0x28 (ptr unit target, 0 when none), + 0x2c (ptr building target: battle building entry, 0 when none); unit target + 0x18 (u8 side: player number), + 0x19 (i8 column), + 0x1a (i8 row), + 0x21 (u8 fire countdown); 0x4d1868:u32 distance squared (dx² + dy²) from the shooter to its target, set by the target choice 0x42da92; 0x4d1864:u32 battle random seed; 0x478f44:u32 watched battle replay flag (1 while a battle is replayed); 0x4d10c4:ptr current battle record, + 0x6 (i16 defending player, low byte read too), + 0x8 (i16 attacking player, low byte read); 0x4bfdcc:u32 attackers alive; 0x4bfdd0:u32 defenders alive |
| Writes | shooter + 0x21 (u8 fire countdown = 0 when out of range or no target, else fire delay + 0 to 2 (8-bit), or 1 at experience 22222); 0x4d1864:u32 battle random seed = seed x 0x41c64e6d + 0x3039 (lower 32 bits), once when the target is in range; on a Mind Control hit: unit target + 0x18 (u8 side = the other side's player number), + 0x21 (u8 fire countdown += max(shooter's fire delay - 2, 0), 8-bit), 0x4bfdcc:u32 attackers alive and 0x4bfdd0:u32 defenders alive (one moves from the target's old side to its new one) |
| Random | none |
| Calls | 0x42da92 BattleUnitTargetChooseOnMoveOrFire; 0x423f6e RangeSquaredOfBattleUnit; 0x423f19 FireDelayOfBattleUnit; 0x42cefa BuildingFootprintNearestCell; 0x45232f SoundEffectBattleUnitFire; 0x42e982 BattleShotHitRoll; 0x452ab9 BattleViewBuildingHitEffectShow; 0x423c2d AttackOfBattleUnit; 0x42d137 BattleBuildingHitDamageAdd; 0x42402a MindBlastRaceValueOfBattleUnit; 0x452709 BattleViewMindBlastCastEffectShow; 0x42408a MindControlRaceValueOfBattleUnit; 0x452778 BattleViewMindControlCastEffectShow; 0x4527e7 BattleViewMindBlastHitEffectShow; 0x42cf85 BattleUnitDamageAddAndDestroy; 0x424132 JuggernautRaceValueOfBattleUnit; 0x452995 SoundEffectJuggernautLoopStop; 0x4527fe BattleViewMindControlHitEffectShow; 0x4525df SoundEffectBattleUnitHit |
| Called by | 0x42fa99 BattleTickMoveAndFirePhases |
| Data | battle_tables.json#tables.constants |
| Tests | T3-0x42eaec-01 |

## What it does

The fire step of one battle unit (spec F20.2, F11.2): it chooses a target in range (0x42da92); out of range the fire countdown is 0 (retry next tick); else the battle seed steps once and the countdown becomes the fire delay + ((new seed >> 16) mod 3) (1 at experience 22222), and with no target at all it goes back to 0. A building target is rolled at its cell nearest the shooter (0x42cefa) and a hit does the shooter's attack to it (0x42d137); a unit target is rolled at its cell, and a hit does, in this order of tests, the Mind Blast race value with flag 1, or under Mind Control a side change (alive counts moved), the target's fire countdown raised by max(shooter's fire delay - 2, 0) and 2 damage with flag 1, else 42 at experience 22222 or the shooter's attack, flag 0 (0x42cf85).

## How it is used

Called by the battle tick 0x42fa99 for each unit of the fire phase in acting order. Draw order: (1) the draws of the target choice 0x42da92 (its battle-seed tie-break, which F20.2 says can never run, and the watched-replay effects of 0x42d7ae and 0x42d619); (2) this routine's own battle-seed step at 0x42eb3a, whenever the target is in range; (3) in a watched replay only, the shot effect 0x45232f, 0x452709 or 0x452778, each one first-generator draw through the sound start 0x44edba (pitch), plus any draws of the sound player 0x44ec58 through 0x44e95a when it loads a sound with variants; (4) BattleShotHitRoll 0x42e982: one battle-seed step when its chance is 1 to 99; (5) on a hit, in code order: building: the replay hit effect 0x452ab9 (one first-generator draw through 0x44edba, replay only) then 0x42d137; Mind Blast: 0x4527e7 (replay only, through 0x4525df: up to two 0x44edba draws) then 0x42cf85; Mind Control: 0x4527fe (likewise) then 0x42cf85; other hits: 0x42cf85 then 0x4525df (replay only); 0x42cf85 and 0x42d137 draw the first generator only in a replay, through the destruction effects 0x452b50 and 0x45254c (two draws each plus 0x44edba), when the target is destroyed. The battle seed is never touched by the replay effects.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi ; 0x42eaec-0x42eaf3
ptr shooter = argument 1     # battle unit record               ; 0x42eaf4
if shooter == 0, return     # jumps to the frame exit             ; 0x42eaf7-0x42eaf9
if u8[shooter + 0x21] > 0 (unsigned), return     # fire countdown still running; jumps to the frame exit ; 0x42eaff-0x42eb03
BattleUnitTargetChooseOnMoveOrFire 0x42da92(shooter, 1)     # target choice when firing (only targets in range); sets + 0x28, + 0x2c and u32[0x4d1868] ; 0x42eb09-0x42eb0c
if u8[shooter + 0x17] == 0, return     # not alive; jumps to the frame exit ; 0x42eb11-0x42eb15
# u32[0x4d1868] distance_squared: dx² + dy² from the shooter to its target, set by the target choice
if RangeSquaredOfBattleUnit 0x423f6e(shooter) < u32[0x4d1868] (unsigned)     # target out of range ; 0x42eb1b-0x42eb27
    u8[shooter + 0x21] = 0     # fire countdown: try again next tick ; 0x42eb29
    return     # jumps to the frame exit                         ; 0x42eb2d
end
i32 fire_delay = FireDelayOfBattleUnit 0x423f19(shooter)        ; 0x42eb32-0x42eb38
u32[0x4d1864] = u32[0x4d1864] * 0x41c64e6d + 0x3039     # battle random seed: x 1,103,515,245 + 12,345, lower 32 bits kept ; 0x42eb3a-0x42eb49
u32 random_number = u32[0x4d1864] >> 16     # upper 16 bits of the new seed, 0 to 65,535 ; 0x42eb4e-0x42eb53
u32 jitter = random_number mod 3     # unsigned division by 3, remainder kept: 0 to 2 ; 0x42eb56-0x42eb5d
u8[shooter + 0x21] = trunc8(fire_delay + jitter)     # fire countdown = fire delay + 0 to 2 (8-bit add) ; 0x42eb5f-0x42eb61
if u16[shooter + 0xa] == 0x56ce, u8[shooter + 0x21] = 1     # experience 22222: fire countdown 1 ; 0x42eb64-0x42eb6c
if u32[shooter + 0x28] == 0     # no unit target                  ; 0x42eb70-0x42eb74
    if u32[shooter + 0x2c] == 0     # no building target either   ; 0x42eb76-0x42eb7a
        u8[shooter + 0x21] = 0     # fire countdown: try again next tick ; 0x42eb7c
        return     # jumps to the frame exit                     ; 0x42eb80
    end
    ptr building = u32[shooter + 0x2c]     # battle building entry ; 0x42eb85
    # i32 nearest_column is local_0x4, i32 nearest_row is local_0x8
    BuildingFootprintNearestCell 0x42cefa(building, sx8(i8[shooter + 0x19]), sx8(i8[shooter + 0x1a]), address of nearest_column, address of nearest_row)     # the building's cell nearest the shooter's column (+ 0x19) and row (+ 0x1a) ; 0x42eb88-0x42eb9b
    if u32[0x478f44] != 0     # watched battle replay flag       ; 0x42eba0-0x42eba7
        SoundEffectBattleUnitFire 0x45232f(shooter)     # replay: the shot effect and its sound ; 0x42eba9-0x42ebaa
    end
    if BattleShotHitRoll 0x42e982(shooter, nearest_column, nearest_row) == 0, return     # a miss; jumps to the frame exit ; 0x42ebaf-0x42ebbd
    if u32[0x478f44] != 0     # watched battle replay flag       ; 0x42ebc3-0x42ebca
        BattleViewBuildingHitEffectShow 0x452ab9(building, u32[shooter + 0x4])     # replay: the building hit effect, by the shooter's unit type ; 0x42ebcc-0x42ebd0
    end
    BattleBuildingHitDamageAdd 0x42d137(building, AttackOfBattleUnit 0x423c2d(shooter))     # the shooter's attack done to the building ; 0x42ebd5-0x42ebdd
    return     # jumps to the frame exit                         ; 0x42ebe2
end
ptr target = u32[shooter + 0x28]     # the unit target's battle unit record ; 0x42ebe7
if u32[0x478f44] != 0     # watched battle replay flag           ; 0x42ebea-0x42ebf1
    if MindBlastRaceValueOfBattleUnit 0x42402a(shooter) != 0      ; 0x42ebf3-0x42ebfb
        BattleViewMindBlastCastEffectShow 0x452709(shooter)     # replay: the Mind Blast shot effect ; 0x42ebfd-0x42ebfe, 0x42ec03
    else if MindControlRaceValueOfBattleUnit 0x42408a(shooter) != 0 ; 0x42ec05-0x42ec0d
        BattleViewMindControlCastEffectShow 0x452778(shooter)     # replay: the Mind Control shot effect ; 0x42ec0f-0x42ec10, 0x42ec15
    else
        SoundEffectBattleUnitFire 0x45232f(shooter)     # replay: the shot effect and its sound ; 0x42ec17-0x42ec18
    end
end
if BattleShotHitRoll 0x42e982(shooter, sx8(i8[target + 0x19]), sx8(i8[target + 0x1a])) == 0, return     # at the target's column and row; a miss; jumps to the frame exit ; 0x42ec1d-0x42ec2f
if MindBlastRaceValueOfBattleUnit 0x42402a(shooter) != 0     # Mind Blast hit ; 0x42ec35-0x42ec3d
    if u32[0x478f44] != 0     # watched battle replay flag       ; 0x42ec3f-0x42ec46
        BattleViewMindBlastHitEffectShow 0x4527e7(target, shooter)     # replay: the Mind Blast hit effect ; 0x42ec48-0x42ec4a
    end
    BattleUnitDamageAddAndDestroy 0x42cf85(target, MindBlastRaceValueOfBattleUnit 0x42402a(shooter), 1)     # damage = the race table row 25 value ; 0x42ec4f-0x42ec59
    return     # jumps to the frame exit                         ; 0x42ec5e
end
if MindControlRaceValueOfBattleUnit 0x42408a(shooter) != 0     # Mind Control hit ; 0x42ec63-0x42ec6b
    if JuggernautRaceValueOfBattleUnit 0x424132(shooter) != 0, SoundEffectJuggernautLoopStop 0x452995(shooter)     # the Juggernaut sound step; not tested against the replay flag here ; 0x42ec71-0x42ec7c
    ptr battle = u32[0x4d10c4]     # current battle record          ; 0x42ec86
    u32 target_was_defender = (zx8(u8[target + 0x18]) == sx16(i16[battle + 0x6]))     # the target's side (player number) is the defending player ; 0x42ec81-0x42ec83, 0x42ec8c-0x42ec98
    if target_was_defender != 0                                  ; 0x42ec9a
        u8[target + 0x18] = u8[u32[0x4d10c4] + 0x8]     # side = attacking player (low byte) ; 0x42ec9c-0x42eca4
        u32[0x4bfdd0] = u32[0x4bfdd0] - 1     # defenders alive   ; 0x42eca7
        u32[0x4bfdcc] = u32[0x4bfdcc] + 1     # attackers alive   ; 0x42ecad, 0x42ecb3
    else
        u8[target + 0x18] = u8[u32[0x4d10c4] + 0x6]     # side = defending player (low byte) ; 0x42ecb5-0x42ecbd
        u32[0x4bfdd0] = u32[0x4bfdd0] + 1     # defenders alive   ; 0x42ecc0
        u32[0x4bfdcc] = u32[0x4bfdcc] - 1     # attackers alive   ; 0x42ecc6
    end
    i32 added_delay = FireDelayOfBattleUnit 0x423f19(shooter) - 2     # local_0xc ; 0x42eccc-0x42ecd5
    i32 zero = 0     # local_0x10                                 ; 0x42ecd8-0x42ecda
    if zero > added_delay (signed), added_delay = zero     # max(the shooter's fire delay - 2, 0); the code picks the address of local_0x10 or local_0xc ; 0x42ecdd-0x42ecea
    u8[target + 0x21] = trunc8(u8[target + 0x21] + trunc8(added_delay))     # the TARGET's fire countdown grows (8-bit add, low byte of the maximum) ; 0x42eced-0x42ecef
    if u32[0x478f44] != 0     # watched battle replay flag       ; 0x42ecf2-0x42ecf9
        BattleViewMindControlHitEffectShow 0x4527fe(target, shooter)     # replay: the Mind Control hit effect ; 0x42ecfb-0x42ecfd
    end
    BattleUnitDamageAddAndDestroy 0x42cf85(target, 2, 1)     # 2 damage                    ; 0x42ed02-0x42ed07
    return     # jumps to the frame exit                         ; 0x42ed0c
end
if u16[shooter + 0xa] == 0x56ce     # experience 22222             ; 0x42ed0e-0x42ed14
    BattleUnitDamageAddAndDestroy 0x42cf85(target, 42, 0)     # 42 damage                 ; 0x42ed16-0x42ed1b, 0x42ed20
else
    BattleUnitDamageAddAndDestroy 0x42cf85(target, AttackOfBattleUnit 0x423c2d(shooter), 0)     # damage = the shooter's attack ; 0x42ed22-0x42ed2c
end
if u32[0x478f44] != 0     # watched battle replay flag           ; 0x42ed31-0x42ed38
    SoundEffectBattleUnitHit 0x4525df(target, shooter, 0x8c)     # replay: the hit effect, sprite group 0x8c ; 0x42ed3a-0x42ed41
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4             ; 0x42ed46-0x42ed4b
```
