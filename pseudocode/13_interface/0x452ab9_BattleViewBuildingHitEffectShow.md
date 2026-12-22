# 0x452ab9 BattleViewBuildingHitEffectShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452ab9 |
| Name | BattleViewBuildingHitEffectShow |
| Range | 0x452ab9-0x452b50 151 sha256:af35e1621a52fc521ccbab10a0f0a562e9631c3ce1b01502a9655db6f1fc0f2d |
| System | 13 |
| File | 13_interface/0x452ab9_BattleViewBuildingHitEffectShow.md |
| Status | written |
| Build order | 4 |
| Tracker | 1830 |
| Rules | UI U9.3 |
| Arguments | stdcall ret 8; building:ptr@[ebp+8] (battle building entry the shot hit, the shooter's building target battle unit +0x2c; may be 0); shooter_type:u32@[ebp+0xc] (the shooter's unit type, battle unit +0x4) |
| Returns | none (eax holds what the last call left) |
| Reads | building+0x6:u8 column (in thirds of a square); building+0x7:u8 row (in thirds of a square); effect sprite+0xe:i16 window x (left; not yet set on a new sprite); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540, by the shooter's unit type; 1 infantry, 6 Command Corps) |
| Writes | the effect sprite through SpriteCreateFromGroup 0x421790, SpritePlaceAtPointInSquareThirds 0x451c64 and SpriteDepthSetAndMoveInList 0x4213ef; DEBUG.TXT through 0x430287 (building 0) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x421790 SpriteCreateFromGroup; 0x451c64 SpritePlaceAtPointInSquareThirds; 0x4213ef SpriteDepthSetAndMoveInList; 0x452074 SoundPanFromViewX; 0x44edba SoundEffectPlayAtRandomPitch |
| Called by | 0x42eaec BattleUnitFireStep |
| Data | audio_video.json#tables.sound_calls; audio_video.json#tables.sound_files; units.csv; sprite_groups.json |
| Tests |  |

## What it does

Shows a shot's hit on a building in the Combat Report replay: makes a group 140 effect sprite at the building's cell (+6, +7), free-standing at depth 30001, and plays 29 bldghitr at random pitch when the shooter's unit type is infantry or Command Corps (class 1 or 6), otherwise 30 bldghitt, panned by the effect sprite's +0xe 16-bit value, which a sprite just made and not yet drawn has not had set. A building of 0 only writes 'NULL building in CreateBldgHit' to DEBUG.TXT, and when no sprite can be made nothing is shown or played.

## How it is used

Replay only (0x478f44): BattleUnitFireStep 0x42eaec calls it at 0x42ebd0 when a shot at a building target hits (BattleShotHitRoll 0x42e982), before the building's damage (BattleBuildingHitDamageAdd 0x42d137 at 0x42ebdd), so a building already past its hit points shows the effect again on each later hit. Draw order: the routine draws nothing itself; its one draw is the pitch draw of SoundEffectPlayAtRandomPitch 0x44edba (0x44edc2), made once whenever a sprite was made; sounds 29 and 30 load with no draw; no draw when the building is 0 or no sprite is made.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x452ab9-0x452abd
ptr building = argument 1     # battle building entry that the shot hit (the shooter's building target, battle unit + 0x2c) ; 0x452abe
if building == 0                                                 ; 0x452ac1-0x452ac3
    DebugLogMessageWrite 0x430287(0x4a7554)     # writes 'NULL building in CreateBldgHit' to DEBUG.TXT ; 0x452ac5-0x452aca
    return     # jumps to the frame exit; no effect, no sound    ; 0x452acf
end
ptr effect = SpriteCreateFromGroup 0x421790(0x8c, zx8(u8[building + 0x6]), zx8(u8[building + 0x7]), 0)     # make a sprite of group 140 with the building's column and row (in thirds of a square) as its pixel x and y, which the next call replaces; script 0 (the group's own) ; 0x452ad1-0x452ae4
if effect == 0, return     # no sprite made (no free slot): no effect and no sound; jumps to the frame exit ; 0x452ae9-0x452aed
SpritePlaceAtPointInSquareThirds 0x451c64(effect, zx8(u8[building + 0x6]), zx8(u8[building + 0x7]))     # place it at the building cell's point in the view ; 0x452aef-0x452afc
SpriteDepthSetAndMoveInList 0x4213ef(effect, 0x7531)     # depth 30001: a free-standing effect, not attached to any sprite ; 0x452b01-0x452b07
i32 shooter_class = sx8(i8[argument 2 * 24 + 0x49854b])     # argument 2: the shooter's unit type (battle unit + 0x4); unit table byte 11 class ; 0x452b0c-0x452b12
if shooter_class == 1 or shooter_class == 6     # infantry (Militia included) or Command Corps fired ; 0x452b1a-0x452b22
    SoundEffectPlayAtRandomPitch 0x44edba(0x1d, SoundPanFromViewX 0x452074(sx16(i16[effect + 0xe])))     # 29 bldghitr, panned by the effect sprite's + 0xe 16-bit value (not yet set: the sprite has not been drawn); one first-generator draw; then jumps to the frame exit ; 0x452b24-0x452b36
else
    SoundEffectPlayAtRandomPitch 0x44edba(0x1e, SoundPanFromViewX 0x452074(sx16(i16[effect + 0xe])))     # 30 bldghitt, panned the same way; one first-generator draw ; 0x452b38-0x452b45
end
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x452b4a-0x452b4d
```
