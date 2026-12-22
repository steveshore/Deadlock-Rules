# 0x45232f SoundEffectBattleUnitFire
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45232f |
| Name | SoundEffectBattleUnitFire |
| Range | 0x45232f-0x45254c 541 sha256:b59cb2ef052c137504dc1f6d059e3a0b407dcec4935f6b2423e56d1720d8db88 |
| System | 15 |
| File | 15_sound_video/0x45232f_SoundEffectBattleUnitFire.md |
| Status | written |
| Build order | 4 |
| Tracker | 1818 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit that fires; 0 is allowed and does nothing) |
| Returns | none |
| Reads | unit+0x4:u32 unit type; unit+0x17:u8 alive; unit+0x19:i8 column; unit+0x1a:i8 row; unit+0x24:ptr sprite; unit+0x28:ptr unit target (battle unit); target+0x19:i8 column; target+0x1a:i8 row; sprite+0x4:i16 depth; sprite+0xe:i16 window x; sprite+0x2c:u16 script variable 0 (state: 0 placed, 1 firing, 2 destroyed); sprite+0x30:u16 frame set (facing 0 to 7, script variable 2); 0x4bce8c:address moving-sprite slots (150 of 64 bytes; the address is used as a number to get the unit sprite's slot number) |
| Writes | sprite+0x2c:u16 script variable 0 = 1 (firing; own-sprite firers only); sprite+0x2e:u16 script variable 1 = shots - 1 (own-sprite firers only); sprite+0x30:u16 frame set = the facing toward the unit target (own-sprite firers with a unit target in another cell); shot_sprite+0x0:u16 flags \| 0x10 (attached); shot_sprite+0x2e:u16 script variable 1 = shots - 1; shot_sprite+0x30:u16 frame set = the unit sprite's; shot_sprite+0x32:u16 the unit sprite's slot number (parent) |
| Random | none |
| Calls | 0x452074 SoundPanFromViewX; 0x44edba SoundEffectPlayAtRandomPitch; 0x451cfc SpriteFacingOfStepMask; 0x421790 SpriteCreateFromGroup; 0x4213ef SpriteDepthSetAndMoveInList |
| Called by | 0x42eaec BattleUnitFireStep |
| Data | audio_video.json#tables.sound_calls; audio_video.json#tables.sound_files; sprite_groups.json; units.csv |
| Tests |  |

## What it does

In a Combat Report replay, for a living battle unit with a sprite: plays the fire sound (sound = unit type - 1, 0 to 23) panned by the sprite's x at random pitch, then shows the shots. Unit types 5 to 14 and 24 (cannons, aircraft, ships, Colonizer) get a shot sprite of group 282 + type - 5 (292 for the Colonizer) attached to the unit's sprite, one depth above it, with the unit's facing and script variable 1 = shots - 1 (types 6, 10: 2 shots; 7, 11: 3; 8: 4; the others 1); every other type fires with its own sprite unless that sprite is destroyed (state 2): state 1, variable 1 = shots - 1 (type 2: 2 shots, 3: 3, 4: 4, others 1), and, when it has a unit target in another cell, its facing turns toward that target (0x451cfc of the direction mask).

## How it is used

Called by BattleUnitFireStep 0x42eaec only in a replay (0x478f44 not 0): at 0x42ebaa when the unit fires at a building, at 0x42ec18 when it fires at a unit with neither Mind Blast nor Mind Control. Draw order: one first-generator draw on every call, the pitch draw of SoundEffectPlayAtRandomPitch 0x44edba (sounds 0 to 23 have no random variant, so 0x44e95a draws nothing for them); the sprite routines it calls draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45232f-0x452333
ptr unit = argument 1     # battle unit that fires               ; 0x452334
if unit == 0, return     # jumps to the frame exit               ; 0x452337-0x452339
if u32[unit + 0x24] == 0, return     # sprite: none              ; 0x45233f-0x452343
if u8[unit + 0x17] == 0, return     # alive: no                  ; 0x452349-0x45234d
ptr unit_sprite = u32[unit + 0x24]     # the unit's sprite (a moving-sprite slot) ; 0x452353
i32 pan = SoundPanFromViewX 0x452074(sx16(i16[unit_sprite + 0xe]))     # window x of the sprite ; 0x452356-0x45235b
SoundEffectPlayAtRandomPitch 0x44edba(u32[unit + 0x4] - 1, pan)     # sound = unit type - 1 (0 to 23); one first-generator draw; the channel it returns is not used ; 0x452360-0x452366
u16 shots = 1     # mov si, 1: only the low 16 bits of esi are set; the upper 16 bits keep the caller's value and are never used ; 0x45236b
u32 unit_type = u32[unit + 0x4]                                  ; 0x45236f
if unit_type > 24 (unsigned), go to own_sprite_fires     # 1 shot ; 0x452372-0x452375
switch unit_type     # jump table 0x452382; cases 0, 1 and 15 to 23 go to own_sprite_fires with 1 shot ; 0x45237b
# table 0x452382, 100 bytes (jump)
case 5: u32 shot_group = 0x11a; shots = 1; go to shot_sprite_make     # Laser Cannon, group 282 ; 0x4523e6-0x4523ef
case 6: shot_group = 0x11b; shots = 2; go to shot_sprite_make     # Fusion Cannon, group 283 ; 0x4523f4-0x4523fd
case 7: shot_group = 0x11c; shots = 3; go to shot_sprite_make     # Disruptor Cannon, group 284 ; 0x452402-0x45240b
case 8: shot_group = 0x11d; shots = 4; go to shot_sprite_make     # Holocaust Cannon, group 285 ; 0x452410-0x452419
case 9: shot_group = 0x11e; shots = 1; go to shot_sprite_make     # Turbo Wing Fighter, group 286 ; 0x45241e-0x452427
case 10: shot_group = 0x11f; shots = 2; go to shot_sprite_make     # Starflare Bomber, group 287 ; 0x45242c-0x452435
case 11: shot_group = 0x120; shots = 3; go to shot_sprite_make     # Supernova Spyjet, group 288 ; 0x45243a-0x452443
case 12: shot_group = 0x121; shots = 1; go to shot_sprite_make     # Sea Transport, group 289 ; 0x452448-0x452451
case 13: shot_group = 0x122; shots = 1; go to shot_sprite_make     # Shockwave Dreadnought, group 290 ; 0x452456-0x45245f
case 14: shot_group = 0x123; shots = 1; go to shot_sprite_make     # Shockwave Carrier, group 291 ; 0x452464-0x45246d
case 24: shot_group = 0x124; shots = 1; go to shot_sprite_make     # Colonizer, group 292 ; 0x452472-0x45247b
case 4: shots = shots + 3     # Assault Trooper, 4 shots: inc esi three times ; 0x45247d-0x45247f
case 3: shots = shots + 2     # Battle Trooper, 3 shots: enters at the second inc esi ; 0x45247e-0x45247f
case 2: shots = shots + 1     # SAM Trooper, 2 shots: enters at the last inc esi; all three go on to own_sprite_fires ; 0x45247f
end
# the unit fires with its own sprite
own_sprite_fires: if u16[u32[unit + 0x24] + 0x2c] == 2, return     # sprite variable 0 (state) 2: destroyed ; 0x452480-0x452488
u16[u32[unit + 0x24] + 0x2c] = 1     # sprite variable 0 (state) = 1: firing ; 0x45248e-0x452491
shots = shots - 1     # dec esi                                  ; 0x452497
u16[u32[unit + 0x24] + 0x2e] = shots     # sprite variable 1 = shots - 1 ; 0x452498-0x45249b
if u32[unit + 0x28] == 0, return     # no unit target (a building target leaves the facing as it is) ; 0x45249f-0x4524a3
ptr target = u32[unit + 0x28]     # unit target (battle unit)    ; 0x4524a9
i32 column_difference = sx8(i8[target + 0x19]) - sx8(i8[unit + 0x19])     # column ; 0x4524ac-0x4524b4
i32 row_difference = sx8(i8[target + 0x1a]) - sx8(i8[unit + 0x1a])     # row ; 0x4524b6-0x4524c1
u32 direction_mask = 0                                           ; 0x4524c3
if column_difference > 0 (signed)                                ; 0x4524c5-0x4524c7
    direction_mask = 2     # target in a higher column           ; 0x4524c9-0x4524ce
else if column_difference < 0 (signed)                           ; 0x4524d0-0x4524d2
    direction_mask = 8     # target in a lower column            ; 0x4524d4
end
if row_difference < 0 (signed)                                   ; 0x4524d9-0x4524db
    direction_mask = direction_mask | 1     # target in a lower row ; 0x4524dd-0x4524e0
else if row_difference > 0 (signed)                              ; 0x4524e2-0x4524e4
    direction_mask = direction_mask | 4     # target in a higher row ; 0x4524e6
end
if direction_mask == 0, return     # target on the same cell     ; 0x4524e9-0x4524eb
i32 facing = SpriteFacingOfStepMask 0x451cfc(direction_mask)     # facing 0 to 7 from the mask (UI .158626) ; 0x4524ed-0x4524ee
u16[u32[unit + 0x24] + 0x30] = trunc16(facing)     # sprite frame set (variable 2) = the facing ; 0x4524f3-0x4524f6
return                                                           ; 0x4524fa
# unit types 5 to 14 and 24 fire through a shot sprite attached to the unit's sprite
shot_sprite_make: ptr shot_sprite = SpriteCreateFromGroup 0x421790(shot_group, 0, 0, 0)     # new sprite of the group at x 0, y 0 with the group's own script; 0 when no slot is free ; 0x4524fc-0x452503
if shot_sprite == 0, return                                      ; 0x452508-0x45250a
shots = shots - 1     # dec esi                                  ; 0x45250c
u16[shot_sprite + 0x2e] = shots     # variable 1 = shots - 1     ; 0x45250d
u16[shot_sprite + 0x30] = u16[u32[unit + 0x24] + 0x30]     # frame set (facing) = the unit sprite's ; 0x452511-0x452518
i32 slot_offset = u32[unit + 0x24] - 0x4bce8c     # byte offset of the unit's sprite in the moving-sprite slots ; 0x45251c-0x45251f
if slot_offset < 0 (signed), slot_offset = slot_offset + 0x3f     # never for a real slot ; 0x452525-0x452529
u16[shot_sprite + 0x32] = trunc16(slot_offset >> 6)     # signed shift: the parent's slot number (64-byte slots), rounded toward zero by the adjustment above ; 0x45252c-0x45252f
u16[shot_sprite] = u16[shot_sprite] | 0x10     # flag 0x10: attached to the sprite whose slot number is at +0x32 ; 0x452533
SpriteDepthSetAndMoveInList 0x4213ef(shot_sprite, sx16(i16[u32[unit + 0x24] + 0x4]) + 1)     # depth = the unit sprite's depth + 1 ; 0x452537-0x452541
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x452546-0x452549
```
