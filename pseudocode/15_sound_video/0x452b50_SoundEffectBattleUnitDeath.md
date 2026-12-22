# 0x452b50 SoundEffectBattleUnitDeath
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452b50 |
| Name | SoundEffectBattleUnitDeath |
| Range | 0x452b50-0x452d33 483 sha256:d71b86fbbac9a11ab98a061991d0ac04e1e564f0599c891de8695c93f4dccf6d |
| System | 15 |
| File | 15_sound_video/0x452b50_SoundEffectBattleUnitDeath.md |
| Status | written |
| Build order | 4 |
| Tracker | 1831 |
| Rules | Assets: audio |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (battle unit record being destroyed; the only caller 0x42cf85 never passes 0); no_explosion_sprite:u32@[ebp+0xc] (not 0: no explosion sprite and no death sound; 1 from the Mind Blast and Mind Control kills 0x42ec59 and 0x42ed07, else 0) |
| Returns | none |
| Reads | unit + 0x4 (u32 unit type), + 0x19 (i8 column), + 0x1a (i8 row), + 0x24 (ptr sprite, 0 when none); unit sprite + 0x4 (i16 depth), + 0x6 (u32 x x 256), + 0xa (u32 y x 256), + 0xe (i16 window x); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540) |
| Writes | explosion sprite + 0x2c (u16 variable 0: start frame 0 to 2), + 0x6 and + 0xa (u32 x and y x 256, copied from the unit's sprite), depth = the unit sprite's + 2 through 0x4213ef; smoke sprite + 0x2e (u16 variable 1 = 5), + 0x6 and + 0xa (copied likewise), depth = the unit sprite's + 1 through 0x4213ef; unit sprite + 0x2c (variable 0 = 2, destroyed) and + 0x34 (its group's script) through 0x4218ad, then + 0x34 (ptr script = 0x4aea00, the defenses' battle script, class 10 only), depth = depth / 100 x 100 + 51 through 0x4213ef (other classes), + 0x22 (u16 horizontal step per frame = 0), + 0x24 (u16 vertical step per frame = 0) |
| Random | first generator x1 @0x452c27 |
| Calls | 0x430287 DebugLogMessageWrite; 0x421790 SpriteCreateFromGroup; 0x440696 FirstGeneratorNext; 0x4213ef SpriteDepthSetAndMoveInList; 0x452074 SoundPanFromViewX; 0x44edba SoundEffectPlayAtRandomPitch; 0x4218ad SpriteStateSetAndScriptRestart; 0x424132 JuggernautRaceValueOfBattleUnit; 0x452995 SoundEffectJuggernautLoopStop |
| Called by | 0x42cf85 BattleUnitDamageAddAndDestroy |
| Data | units.csv; sprite_groups.json#groups; sprite_groups.json#script_users; audio_video.json#tables.sound_files; audio_video.json#tables.sound_calls |
| Tests |  |

## What it does

Shows a battle unit's destruction by its class: unless argument 2 is set, an explosion sprite (group 134 to 138) on the unit's sprite and the death sound at random pitch, panned by the sprite's window x (25 die; 28 tankdie for artillery, aircraft and warships; 50 missle for warheads; 31 bldg for fortifications); smoke (group 139) for every class but aircraft, warships, warheads and fortifications; then puts the unit's own sprite into its destroyed state and stops the unit's Juggernaut engine loop if Juggernaut applies to it. A unit with no sprite (+0x24 = 0) still gets its explosion (argument 2 = 0) and smoke sprites made, but they stay where the sprite maker puts them (x = column x 256, y = row x 256, depth 1, no variable set), with no draw, no sound and no destroyed state.

## How it is used

Called by 0x42cf85 only while a battle is replayed (0x478f44 not 0). Draw order, the callees' draws included, all from the first generator and none from the battle seed: only when argument 2 is 0, the explosion sprite was made and the unit has a sprite, the start frame draw at 0x452c27 (mod 3), then the pitch draw of 0x44edba, then, for sounds 25 and 31 only, the variant draw of 0x44e95a (mod 13 or mod 7) when the sound is loaded into a channel that did not hold it; otherwise no draw.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x452b50-0x452b56
ptr unit = argument 1     # battle unit record being destroyed     ; 0x452b57
if unit == 0                                                     ; 0x452b5a-0x452b5c
    DebugLogMessageWrite 0x430287(0x4a7573)     # DEBUG.TXT line 'NULL warrior in DestroyAnim' ; 0x452b5e-0x452b63
    return     # jumps to the frame exit                         ; 0x452b68
end
i32 class = sx8(i8[0x49854b + u32[unit + 0x4] * 24])     # unit table byte 11 class ; 0x452b6d-0x452b73
if class > 10 (unsigned), go to other_class                      ; 0x452b7b-0x452b7e
switch on the index byte u8[0x452b8d + class] through jump table 0x452b98 (20 bytes)     # cases from d.sh func; classes 0, 1, 4, 6, 7, 8 go to other_class ; 0x452b80-0x452b86
    case 2: i32 death_sound = 0x1c     # artillery: sound 28 tankdie ; 0x452bac
        i32 explosion_group = 0x87     # sprite group 135        ; 0x452bb3
        i32 smoke_group = 0x8b     # sprite group 139 smoke ; 0x452bb8
        go to effects                                            ; 0x452bbd
    case 3, 5: death_sound = 0x1c     # aircraft, warship: sound 28 tankdie ; 0x452bbf
        explosion_group = 0x89     # sprite group 137            ; 0x452bc6
        smoke_group = -1     # no smoke                          ; 0x452bcb
        go to effects                                            ; 0x452bce
    case 9: death_sound = 0x32     # warhead: sound 50 missle    ; 0x452bd0
        explosion_group = 0x8a     # sprite group 138            ; 0x452bd7
        smoke_group = -1     # no smoke                          ; 0x452bdc
        go to effects                                            ; 0x452bdf
    case 10: death_sound = 0x1f     # fortification: sound 31 bldg (random variant) ; 0x452be1
        explosion_group = 0x88     # sprite group 136            ; 0x452be8
        smoke_group = -1     # no smoke                          ; 0x452bed
        go to effects                                            ; 0x452bf0
end
other_class: death_sound = 0x19     # classes 0, 1, 4, 6, 7, 8 and above 10: sound 25 die (random variant) ; 0x452bf2
explosion_group = 0x86     # sprite group 134                    ; 0x452bf9
smoke_group = 0x8b     # sprite group 139 smoke; goes on to effects ; 0x452bfe
effects: if argument 2 == 0     # no_explosion_sprite is 0: explosion and death sound ; 0x452c03-0x452c07
    ptr explosion = SpriteCreateFromGroup 0x421790(explosion_group, sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]), 0)     # sprite maker: group, column, row, script 0 (the group's); 0 when none was made ; 0x452c09-0x452c16
    if explosion != 0 and u32[unit + 0x24] != 0     # the unit has a sprite ; 0x452c1b-0x452c25
        u32 draw = FirstGeneratorNext 0x440696()                 ; 0x452c27
        u16[explosion + 0x2c] = trunc16(draw mod 3)     # variable 0: start frame 0 to 2 (unsigned division, remainder kept) ; 0x452c2c-0x452c35
        u32[explosion + 0x6] = u32[u32[unit + 0x24] + 0x6]     # x x 256 from the unit's sprite ; 0x452c39-0x452c3f
        u32[explosion + 0xa] = u32[u32[unit + 0x24] + 0xa]     # y x 256 from the unit's sprite ; 0x452c42-0x452c48
        SpriteDepthSetAndMoveInList 0x4213ef(explosion, sx16(i16[u32[unit + 0x24] + 0x4]) + 2)     # set the sprite's depth: the unit sprite's depth + 2 ; 0x452c4b-0x452c57
        i32 pan = SoundPanFromViewX 0x452074(sx16(i16[u32[unit + 0x24] + 0xe]))     # the unit sprite's window x ; 0x452c5c-0x452c64
        SoundEffectPlayAtRandomPitch 0x44edba(death_sound, pan)     # its channel or -1 is not used ; 0x452c69-0x452c6d
    end
end
if smoke_group != -1                                             ; 0x452c72-0x452c75
    ptr smoke = SpriteCreateFromGroup 0x421790(smoke_group, sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]), 0)     # sprite maker: group 139, column, row, script 0 ; 0x452c77-0x452c84
    if smoke != 0 and u32[unit + 0x24] != 0                      ; 0x452c89-0x452c91
        u16[smoke + 0x2e] = 5     # variable 1                   ; 0x452c93
        u32[smoke + 0x6] = u32[u32[unit + 0x24] + 0x6]     # x x 256 from the unit's sprite ; 0x452c99-0x452c9f
        u32[smoke + 0xa] = u32[u32[unit + 0x24] + 0xa]     # y x 256 from the unit's sprite ; 0x452ca2-0x452ca8
        SpriteDepthSetAndMoveInList 0x4213ef(smoke, sx16(i16[u32[unit + 0x24] + 0x4]) + 1)     # set the sprite's depth: the unit sprite's depth + 1 ; 0x452cab-0x452cb5
    end
end
if u32[unit + 0x24] != 0     # the unit's own sprite              ; 0x452cba-0x452cbe
    SpriteStateSetAndScriptRestart 0x4218ad(u32[unit + 0x24], 2, 1)     # restart its script with variable 0 = 2 (destroyed) ; 0x452cc0-0x452cc7
    if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 0xa     # class read again: fortification ; 0x452ccc-0x452cdd
        u32[u32[unit + 0x24] + 0x34] = 0x4aea00     # the defenses' battle script in place of the group's ; 0x452cdf-0x452ce2
    else     # the fortification branch jumps over this ; 0x452ce9
        i32 depth = sx16(i16[u32[unit + 0x24] + 0x4])            ; 0x452ceb-0x452cee
        i32 new_depth = (depth / 100) * 100 + 0x33     # signed division rounds toward zero, quotient kept; imul lower 32 bits kept; + 51 ; 0x452cf2-0x452cfd
        SpriteDepthSetAndMoveInList 0x4213ef(u32[unit + 0x24], new_depth)     # set the sprite's depth ; 0x452d00-0x452d04
    end
    u16[u32[unit + 0x24] + 0x22] = 0     # horizontal step per frame: the glide stops ; 0x452d09-0x452d0c
    u16[u32[unit + 0x24] + 0x24] = 0     # vertical step per frame          ; 0x452d12-0x452d15
end
if JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0     # Juggernaut applies to the unit ; 0x452d1b-0x452d23
    SoundEffectJuggernautLoopStop 0x452995(unit)                 ; 0x452d25-0x452d26
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8         ; 0x452d2b-0x452d30
```
