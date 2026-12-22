# 0x42cf85 BattleUnitDamageAddAndDestroy
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42cf85 |
| Name | BattleUnitDamageAddAndDestroy |
| Range | 0x42cf85-0x42d137 434 sha256:1470c22fcf97b39ee76af75cc92fae72bac47894f8f333198fa1e716dee3146a |
| System | 9 |
| File | 09_battles/0x42cf85_BattleUnitDamageAddAndDestroy.md |
| Status | written |
| Build order | 5 |
| Tracker | 977 |
| Rules | F20.2; Formulas 11 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (battle unit record taking the damage); amount:i32@[ebp+0xc] (damage to add: the shooter's attack, the Mind Blast value, 2 for Mind Control and the Juggernaut's own cost, 3 from a power plant blast, 42 from experience 22222, 127 for a warhead's own detonation, half a warhead's attack); no_explosion_sprite:u32@[ebp+0x10] (passed on to 0x452b50: 1 from the Mind Blast and Mind Control hits 0x42ec59 and 0x42ed07, else 0) |
| Returns | none |
| Reads | unit + 0x0 (ptr the fortification's building record, class 10 only), + 0x4 (u32 unit type), + 0xa (u16 experience), + 0x17 (u8 alive), + 0x18 (u8 side: player number), + 0x19 (i8 column), + 0x1a (i8 row), + 0x1b (i8 previous column), + 0x1c (i8 previous row), + 0x1e (i16 damage), + 0x24 (ptr sprite); building record + 0x7 (i8 square slot 0 to 35); 0x4d10c4:ptr current battle record, + 0x2 (ptr territory record of the battle), + 0x6 (i16 defending player); 0x498551:i8 unit table byte 17 movement type (24-byte records from 0x498540; 2 sea, 3 air); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead, 10 fortification); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4, read with the unit type as index); 0x478f44:u32 watched battle replay flag (1 while a battle is replayed); 0x4bfdcc:u32 attackers alive; 0x4bfdd0:u32 defenders alive |
| Writes | unit + 0x1e (u16 damage + amount, 16-bit, wraps; not for experience 22222 unless the amount is 42), + 0x17 (u8 alive = 0 when destroyed), + 0x4 (u32 unit type: set to 9 and put back around 0x452b50 for a warhead on a replay); 0x4bfdd0:u32 defenders alive - 1 or 0x4bfdcc:u32 attackers alive - 1 when destroyed; 0x4d10cc:u8 battle field cells (27 x 18 bytes, + 27 x row + column; the address is also used as a number): bit 0 (occupied) cleared at the previous cell, and at the current cell for a ship |
| Random | none |
| Calls | 0x423d6c DefenseOfBattleUnit; 0x452b50 SoundEffectBattleUnitDeath; 0x421841 SpriteFreeWithAttachedSprites; 0x42b876 BattleFortificationCoverLayerFill; 0x45254c BattleExplosionMake; 0x428c4a BuildingOnSquareRemove |
| Called by | 0x42d137 BattleBuildingHitDamageAdd; 0x42d619 JuggernautBuildingTargetChooseAndHit; 0x42d7ae BattleWarheadTargetChoiceAndDetonation; 0x42eaec BattleUnitFireStep |
| Data | units.csv; buildings.csv |
| Tests | T3-0x42cf85-01 |

## What it does

Adds damage to a living battle unit (spec F11.2 .256059, F20.2 .239172): a unit with experience 22222 takes only an amount of exactly 42, any other unit the whole amount (16-bit, wraps). When the damage reaches the unit's defense (0x423d6c, signed) the unit is destroyed: its side's alive count drops, its alive flag is cleared, the occupied bit is cleared at its previous cell (and its current cell for a ship; aircraft none), and a fortification refills the cover layer (0x42b876) and, outside a replay, removes its building from the territory (0x428c4a); on a replay it plays the death effect (0x452b50), frees an aircraft's or ship's sprite and shows explosions over a fortification's footprint (0x45254c).

## How it is used

Draws: none of its own and none from the battle seed. On a replay only (0x478f44 not 0), its callees draw from the first generator for display, in this order: 0x452b50, when argument 3 is 0, its explosion sprite is made and the unit has a sprite, 2 draws (sprite frame, then the sound pitch in 0x44edba) and a third, the variant of sound 25 or 31, only when that sound's file is loaded into a channel (spec .124164, Formulas 30); then, for a fortification, 0x45254c for each point row by row and column by column, 3 draws each when its sprite is made (start frame, frame delay, sound pitch) and a fourth, the variant of sound 31, only when its file is loaded into a channel. Called for every kind of battle damage: the fire step 0x42eaec (Mind Blast 0x42ec59, Mind Control 0x42ed07, 42 at 0x42ed1b, attack at 0x42ed2c), the building blast 0x42d137, the Juggernaut 0x42d619 and the warhead 0x42d7ae (127 to itself at 0x42d844, 42 to every unit at 0x42d89f for experience 22222, else its attack or half of it at 0x42d8ea).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x42cf85-0x42cf8d
i32 amount = argument 2     # damage to add                    ; 0x42cf8e
ptr unit = argument 1     # battle unit record                 ; 0x42cf91
if u8[unit + 0x17] == 0, return     # alive flag: already destroyed; jumps to the frame exit ; 0x42cf94-0x42cf98
# experience 22222 (0x56ce): only an amount of exactly 42 is added; the destroyed test below still runs
if u16[unit + 0xa] != 0x56ce or amount == 0x2a     # experience; amount 42 ; 0x42cf9e-0x42cfa9
    u16[unit + 0x1e] = trunc16(u16[unit + 0x1e] + trunc16(amount))     # damage, 16-bit, wraps ; 0x42cfab
end
if DefenseOfBattleUnit 0x423d6c(unit) > sx16(i16[unit + 0x1e]) (signed), return     # damage still below the defense; jumps to the frame exit ; 0x42cfaf-0x42cfbb
# destroyed
if zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x6])     # side == current battle record's defending player; cmp, sete, and 1, test ; 0x42cfc1-0x42cfda
    u32[0x4bfdd0] = u32[0x4bfdd0] - 1     # defenders alive     ; 0x42cfdc-0x42cfe2
else
    u32[0x4bfdcc] = u32[0x4bfdcc] - 1     # attackers alive     ; 0x42cfe4
end
u8[unit + 0x17] = 0     # alive flag                            ; 0x42cfea
if sx8(i8[0x498551 + u32[unit + 0x4] * 24]) != 3     # unit table byte 17 movement type of the unit type: not air ; 0x42cfee-0x42cfff
    i32 previous_column = sx8(i8[unit + 0x1b])                  ; 0x42d005-0x42d009, 0x42d017
    u8[0x4d10cc + sx8(i8[unit + 0x1c]) * 27 + previous_column] = u8[0x4d10cc + sx8(i8[unit + 0x1c]) * 27 + previous_column] & 0xfe     # battle field cell of the previous row and column: clear bit 0, occupied ; 0x42d001, 0x42d00c-0x42d012, 0x42d01a
    if sx8(i8[0x498551 + u32[unit + 0x4] * 24]) == 2     # movement type sea: the ship's current cell too ; 0x42d01e-0x42d02f
        i32 column = sx8(i8[unit + 0x19])                       ; 0x42d035-0x42d039, 0x42d047
        u8[0x4d10cc + sx8(i8[unit + 0x1a]) * 27 + column] = u8[0x4d10cc + sx8(i8[unit + 0x1a]) * 27 + column] & 0xfe     # current row and column: clear bit 0 ; 0x42d031, 0x42d03c-0x42d042, 0x42d04a
    end
end
i32 class = sx8(i8[0x49854b + u32[unit + 0x4] * 24])     # unit table byte 11 class: 9 warhead, 10 fortification ; 0x42d04e-0x42d054
if u32[0x478f44] != 0     # watched battle replay flag: the battle is shown ; 0x42d05c-0x42d063
    if class == 9 and amount != 0x7f     # a warhead destroyed by anything but its own detonation (127) ; 0x42d069-0x42d071
        u32 saved_type = u32[unit + 0x4]                        ; 0x42d073
        u32[unit + 0x4] = 9     # unit type 9 (Turbo Wing Fighter) for the death effect ; 0x42d076
        SoundEffectBattleUnitDeath 0x452b50(unit, argument 3)     # death effect and sound by class; argument 3 not 0 skips the explosion sprite ; 0x42d07d-0x42d081
        u32[unit + 0x4] = saved_type                            ; 0x42d086
    else
        SoundEffectBattleUnitDeath 0x452b50(unit, argument 3)     # the branch above jumps over this one at 0x42d089 ; 0x42d089-0x42d08f
    end
    if sx8(i8[0x498551 + u32[unit + 0x4] * 24]) == 3 or sx8(i8[0x498551 + u32[unit + 0x4] * 24]) == 2     # movement type air or sea ; 0x42d094-0x42d0b8
        SpriteFreeWithAttachedSprites 0x421841(u32[unit + 0x24])     # free the unit's sprite and its attached children ; 0x42d0ba-0x42d0bd
    end
    if class != 0xa, return     # not a fortification; jumps to the frame exit ; 0x42d0c2-0x42d0c5
    BattleFortificationCoverLayerFill 0x42b876()                ; 0x42d0c7
    # building table byte 9 size read with the UNIT type (19 to 21) as the building type
    i32 span = sx8(i8[0x4979ad + u32[unit + 0x4] * 40]) * 3 - 1     # 2 for size 1, 5 for size 2 ; 0x42d0cc-0x42d0de
    i32 row = sx8(i8[unit + 0x1a])                              ; 0x42d0e1-0x42d0e5
    while row < sx8(i8[unit + 0x1a]) + span (signed)     # tested at 0x42d103 before the first pass and after each ; 0x42d103-0x42d10c
        i32 column = sx8(i8[unit + 0x19])                       ; 0x42d0e7-0x42d0eb
        while column < sx8(i8[unit + 0x19]) + span (signed)     # tested at 0x42d0f7 before the first pass and after each ; 0x42d0f7-0x42d100
            BattleExplosionMake 0x45254c(column, row, 1)     # explosion effect at that point, kind 1 ; 0x42d0ed-0x42d0f1
            column = column + 1                                 ; 0x42d0f6
        end
        row = row + 1                                           ; 0x42d102
    end
    return     # the building is not removed on a replay; jumps to the frame exit ; 0x42d10e
end
# not a replay
if class == 0xa     # fortification                             ; 0x42d110-0x42d113
    BattleFortificationCoverLayerFill 0x42b876()                ; 0x42d115
    # battle unit + 0 of a fortification is its building record (set by 0x42c024); building + 0x7 is its square slot
    BuildingOnSquareRemove 0x428c4a(u32[u32[0x4d10c4] + 0x2], sx8(i8[u32[unit] + 0x7]))     # current battle record + 0x2 territory, square slot ; 0x42d11a-0x42d129
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x42d12e-0x42d134
```
