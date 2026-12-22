# 0x45254c BattleExplosionMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45254c |
| Name | BattleExplosionMake |
| Range | 0x45254c-0x4525df 147 sha256:e02f03e5dda26b53b5f0ed2b269e00647c4114ce16f9d5f7124b98977f3e92d1 |
| System | 15 |
| File | 15_sound_video/0x45254c_BattleExplosionMake.md |
| Status | written |
| Build order | 4 |
| Tracker | 1819 |
| Rules | Assets: audio; UI U9.3 |
| Arguments | stdcall ret 0xc; column:i32@[ebp+8] (column of the point, in thirds of a square); row:i32@[ebp+0xc] (row of the point, in thirds of a square); kind:i32@[ebp+0x10] (0 corner, 1 edge, 2 center; sprite group 134 + kind) |
| Returns | none |
| Reads | 0x4a74f2-0x4a7510:u16 explosion delay table (15 values: 0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 5, 6, 8, 10; copied whole to the stack, local_0x20); effect_sprite+0xe:i16 window x (still 0: the new sprite has not been drawn) |
| Writes | local_0x20:u16 x15 copy of the delay table; effect_sprite+0x2c:u16 script variable 0 = first draw mod 3 (which of three frame runs); effect_sprite+0x2e:u16 script variable 1 = delay table entry (second draw mod 15) |
| Random | first generator x2 @0x452588,0x45259a |
| Calls | 0x421790 SpriteCreateFromGroup; 0x440696 FirstGeneratorNext; 0x451c64 SpritePlaceAtPointInSquareThirds; 0x4213ef SpriteDepthSetAndMoveInList; 0x452074 SoundPanFromViewX; 0x44edba SoundEffectPlayAtRandomPitch |
| Called by | 0x42cf85 BattleUnitDamageAddAndDestroy; 0x42d137 BattleBuildingHitDamageAdd; 0x42d7ae BattleWarheadTargetChoiceAndDetonation |
| Data | audio_video.json#tables.sound_calls; audio_video.json#tables.sound_files; sprite_groups.json |
| Tests |  |

## What it does

Makes an explosion sprite of group 134 + kind at a third-square point (0x451c64), depth 30002, with script variable 0 a random frame run 0 to 2 and variable 1 a random wait from the 15-entry delay table 0x4a74f2, and plays sound 31 (bldg_a to bldg_g) panned by the new sprite's +0xe 16-bit value, which is still 0 then (so by the view's left edge, not by where the explosion is), at random pitch. When no sprite slot is free it does nothing: no draw and no sound.

## How it is used

Called only in a replay, for each third-square point of a destroyed building's ground (0x42d137 at 0x42d254), of a destroyed fortification's building (0x42cf85 at 0x42d0f1) and for the 3 x 3 points of a warhead's detonation (0x42d7ae at 0x42d920). Draw order, all first generator, when the sprite is made: the frame-run draw (0x452588), the delay draw (0x45259a), the pitch draw in SoundEffectPlayAtRandomPitch 0x44edba, and then, only when SoundEffectStart must load sound 31's file into a channel, its variant draw modulo 7 in 0x44e95a.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi; push edi ; 0x45254c-0x452554
i32 row = argument 2     # row of the point, in thirds of a square (edi) ; 0x452555
i32 column = argument 1     # column of the point, in thirds of a square (esi) ; 0x452558
u16 delay_table[15] = copy of the 30 bytes at 0x4a74f2     # local_0x20, the explosion delay table 0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 5, 6, 8, 10; copied as 7 four-byte moves (rep movsd, ecx 7) and one two-byte move (movsw), with esi and edi pushed before and popped after ; 0x45255b-0x45256f
ptr effect_sprite = SpriteCreateFromGroup 0x421790(argument 3 + 0x86, column, row, 0)     # new sprite of group 134 + kind (argument 3: 0 to 2) at x = column, y = row (placed below), the group's own script; 0 when no slot is free ; 0x452570-0x45257d
if effect_sprite == 0, return     # no sprite: no draw and no sound ; 0x452582-0x452586
u32 first_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x452588
u16[effect_sprite + 0x2c] = trunc16(first_draw % 3)     # unsigned div: the remainder is kept; variable 0 = 0 to 2, which of the three frame runs the explosion script shows ; 0x45258d-0x452596
u32 second_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x45259a
u16[effect_sprite + 0x2e] = delay_table[second_draw % 15]     # unsigned div: the remainder is kept; variable 1 = the wait before the explosion shows ; 0x45259f-0x4525ad
SpritePlaceAtPointInSquareThirds 0x451c64(effect_sprite, column, row)     # place the sprite at the third-square point (UI .158626) ; 0x4525b1-0x4525b4
SpriteDepthSetAndMoveInList 0x4213ef(effect_sprite, 0x7532)     # depth 30002 ; 0x4525b9-0x4525bf
i32 pan = SoundPanFromViewX 0x452074(sx16(i16[effect_sprite + 0xe]))     # the new sprite's +0xe 16-bit value, still 0: nothing writes it before the first draw (0x421790, 0x451c64 and 0x4213ef do not; a freed record is cleared, 0x4213bb), so the pan is (0 - the view's left edge) x 128 / the view width (spec .123968) ; 0x4525c4-0x4525c9
SoundEffectPlayAtRandomPitch 0x44edba(0x1f, pan)     # sound 31, bldg_a to bldg_g; one first-generator draw, and a variant draw when its file is loaded; the channel it returns is not used ; 0x4525ce-0x4525d1
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc  ; 0x4525d6-0x4525dc
```
