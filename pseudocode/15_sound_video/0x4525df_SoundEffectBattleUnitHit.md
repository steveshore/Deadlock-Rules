# 0x4525df SoundEffectBattleUnitHit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4525df |
| Name | SoundEffectBattleUnitHit |
| Range | 0x4525df-0x452709 298 sha256:2846d3c7c7df299840c0c611941edb55d936caf718e7867bf12310424ac74409 |
| System | 15 |
| File | 15_sound_video/0x4525df_SoundEffectBattleUnitHit.md |
| Status | written |
| Build order | 4 |
| Tracker | 1820 |
| Rules | Assets: audio |
| Arguments | stdcall ret 0xc; target:ptr@[ebp+8] (battle unit record of the unit hit); shooter:ptr@[ebp+0xc] (battle unit record of the unit that fired); group:i32@[ebp+0x10] (sprite group of the effect: 140 shot hit from 0x42ed41, 279 Mind Blast hit from 0x4527e7, 281 Mind Control hit from 0x4527fe) |
| Returns | none (eax holds what the last call left) |
| Reads | target+0x4:u32 unit type; target+0x17:u8 alive; target+0x19:i8 column; target+0x1a:i8 row; target+0x24:ptr sprite; shooter+0x4:u32 unit type; target sprite+0x4:i16 depth; effect sprite+0x6:i32 x (x 256); effect sprite+0x16:ptr frame list (its first i16 value); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 1 infantry, 6 Command Corps); 0x4bce8c sprite pool start (150 records of 64 bytes; the address is used as a number to get the target sprite's slot) |
| Writes | effect sprite+0x32:u16 parent slot (the target sprite's slot) and effect sprite+0x0:u16 flags \| 0x10 (attached), only when the target is alive and has a sprite |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x421790 SpriteCreateFromGroup; 0x451c64 SpritePlaceAtPointInSquareThirds; 0x4213ef SpriteDepthSetAndMoveInList; 0x452074 SoundPanFromViewX; 0x44edba SoundEffectPlayAtRandomPitch |
| Called by | 0x42eaec BattleUnitFireStep; 0x4527e7 BattleViewMindBlastHitEffectShow; 0x4527fe BattleViewMindControlHitEffectShow |
| Data | audio_video.json#tables.sound_rules; audio_video.json#tables.sound_calls; audio_video.json#tables.sound_files; units.csv; sprite_groups.json |
| Tests |  |

## What it does

Shows a hit in the Combat Report replay: makes an effect sprite of the given group at the target's cell (attached to the target's sprite at its depth + 2 while the target is alive and has a sprite, else free-standing at depth 30001) and plays the hit sound at random pitch, panned by the effect's x: 34 mindblah for group 279, 35 mindconh for group 281, else 24 hit when the target is infantry or Command Corps (class 1 or 6), 26 tankhitr when the shooter is, otherwise 27 tankhitt. With a target or shooter of 0 it only writes 'NULL warrior in CreateHit' to DEBUG.TXT, and when no sprite can be made it does nothing.

## How it is used

Replay only (0x478f44): the shot hit from BattleUnitFireStep 0x42eaec at 0x42ed41 after the damage, the Mind Blast and Mind Control hits through 0x4527e7 and 0x4527fe before it. Draw order: one first-generator draw for the pitch in SoundEffectPlayAtRandomPitch 0x44edba (0x44edc2), then, only when SoundEffectStart must load sound 24's file into the channel, two more in 0x44e95a (0x44e9c5, 0x44ea2c); no draw when a record is 0 or no sprite is made.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4525df-0x4525e4
i32 group = argument 3     # sprite group of the effect: 0x8c (140) shot hit, 0x117 (279) Mind Blast hit, 0x119 (281) Mind Control hit ; 0x4525e5
ptr target = argument 1     # battle unit record of the unit hit  ; 0x4525e8
if target == 0 or argument 2 == 0     # argument 2: battle unit record of the shooter ; 0x4525eb-0x4525f3
    DebugLogMessageWrite 0x430287(0x4a753a)     # writes 'NULL warrior in CreateHit' to DEBUG.TXT ; 0x4525f5-0x4525fa
    return     # jumps to the frame exit; no effect, no sound         ; 0x4525ff
end
ptr effect = SpriteCreateFromGroup 0x421790(group, sx8(i8[target + 0x19]), sx8(i8[target + 0x1a]), 0)     # make a sprite of the group at the target's column and row, script 0 (the group's own) ; 0x452604-0x452616
if effect == 0, return     # no sprite made: no effect and no sound; jumps to the frame exit ; 0x452618-0x45261a
SpritePlaceAtPointInSquareThirds 0x451c64(effect, sx8(i8[target + 0x19]), sx8(i8[target + 0x1a]))     # place it at the cell's point in the view ; 0x452620-0x45262b
if u8[target + 0x17] != 0 and u32[target + 0x24] != 0     # target alive and it has a sprite ; 0x452630-0x45263a
    i32 offset = u32[target + 0x24] - 0x4bce8c     # the target's sprite minus the start of the sprite pool ; 0x45263c-0x45263f
    if offset < 0 (signed), offset = offset + 0x3f     # so that the shift below rounds toward zero ; 0x452645-0x452649
    u16[effect + 0x32] = trunc16(offset >> 6)     # signed shift (offset / 64): the slot number of the target's sprite, the parent ; 0x45264c-0x45264f
    u16[effect] = u16[effect] | 0x10     # flag 0x10: attached to the parent sprite, so it moves with the target ; 0x452653
    SpriteDepthSetAndMoveInList 0x4213ef(effect, sx16(i16[u32[target + 0x24] + 0x4]) + 2)     # depth = the target sprite's depth + 2; then jumps over the else ; 0x452657-0x452668
else
    SpriteDepthSetAndMoveInList 0x4213ef(effect, 0x7531)     # depth 30001: a free-standing effect (target dead or with no sprite) ; 0x45266a-0x452670
end
if group == 0x117     # Mind Blast hit                              ; 0x452675-0x45267b
    i32 sound = 0x22     # 34 mindblah; then jumps to the play     ; 0x45267d-0x452682
else if group == 0x119     # Mind Control hit                       ; 0x452684-0x45268a
    sound = 0x23     # 35 mindconh; then jumps to the play         ; 0x45268c-0x452691
else
    i32 shooter_class = sx8(i8[u32[argument 2 + 0x4] * 24 + 0x49854b])     # unit table byte 11 class of the shooter's unit type ; 0x452693-0x45269c
    i32 target_class = sx8(i8[u32[target + 0x4] * 24 + 0x49854b])     # unit table byte 11 class of the target's unit type ; 0x4526a4-0x4526aa
    if target_class == 1 or target_class == 6     # infantry (Militia included) or Command Corps hit ; 0x4526b2-0x4526ba
        sound = 0x18     # 24 hit (hit_a to hit_i, or eye_a to eye_c, picked when its file is loaded); then jumps to the play ; 0x4526bc-0x4526c1
    else
        sound = 0x1a     # 26 tankhitr                             ; 0x4526c3
        if shooter_class != 1 and shooter_class != 6, sound = sound + 1     # 27 tankhitt when the shooter is not infantry or Command Corps ; 0x4526c8-0x4526d2
    end
end
if effect != 0 and u32[effect + 0x16] != 0     # effect is never 0 here; + 0x16 its frame list ; 0x4526d3-0x4526db
    i32 x = (i32[effect + 0x6] >> 8) + sx16(i16[u32[effect + 0x16]])     # signed shift: the effect's x (kept x 256) plus the first 16-bit value of its frame list ; 0x4526dd-0x4526e9
    SoundEffectPlayAtRandomPitch 0x44edba(sound, SoundPanFromViewX 0x452074(x))     # one first-generator draw; the channel or -1 is not used; then jumps to the frame exit ; 0x4526eb-0x4526f8
else
    SoundEffectPlayAtRandomPitch 0x44edba(sound, 0x40)     # centered (pan 64) ; 0x4526fa-0x4526fd
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x452702-0x452706
```
