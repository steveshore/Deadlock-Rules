# 0x452a38 SoundEffectBattleJuggernautBuildingHit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452a38 |
| Name | SoundEffectBattleJuggernautBuildingHit |
| Range | 0x452a38-0x452ab9 129 sha256:575356ca6750ff7a9fdf1f7f37dbe1eca340bc64bdadbcb76b8ab94fc6a27c45 |
| System | 15 |
| File | 15_sound_video/0x452a38_SoundEffectBattleJuggernautBuildingHit.md |
| Status | written |
| Build order | 4 |
| Tracker | 1829 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record of a Juggernaut that has just hit the building it is next to) |
| Returns | none (eax holds what the last call left) |
| Reads | unit+0x17:u8 alive; unit+0x19:i8 column; unit+0x1a:i8 row; unit+0x24:ptr sprite; unit sprite+0x4:i16 depth; unit sprite+0xe:i16 window x |
| Writes | none |
| Random | none |
| Calls | 0x421790 SpriteCreateFromGroup; 0x451c64 SpritePlaceAtPointInSquareThirds; 0x4213ef SpriteDepthSetAndMoveInList; 0x452995 SoundEffectJuggernautLoopStop; 0x452074 SoundPanFromViewX; 0x44edba SoundEffectPlayAtRandomPitch |
| Called by | 0x42d619 JuggernautBuildingTargetChooseAndHit |
| Data | audio_video.json#tables.sound_calls; audio_video.json#tables.sound_files; sprite_groups.json |
| Tests |  |

## What it does

Shows a Juggernaut's hit on its building in the Combat Report replay: makes a group 140 effect sprite at the Juggernaut's own cell; when the Juggernaut has a sprite the effect gets that sprite's depth + 1 (not attached), its engine loop is stopped (0x452995) and 49 bldghitt plays at random pitch, panned by its x; with no Juggernaut sprite the effect is at depth 30001 and nothing is stopped or played. A Juggernaut that is not alive, or a sprite that cannot be made, gives nothing.

## How it is used

Called (replay only, 0x478f44) by JuggernautBuildingTargetChooseAndHit 0x42d619 at 0x42d6b7, after the building's damage (0x42d137) and the Juggernaut's own 2 damage (0x42cf85). Draw order: one first-generator draw for the pitch in SoundEffectPlayAtRandomPitch 0x44edba (0x44edc2); sound 49 draws nothing when loaded; no draw when the Juggernaut is not alive, has no sprite or no effect sprite can be made.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x452a38-0x452a3c
ptr unit = argument 1     # battle unit record of the Juggernaut    ; 0x452a3d
if unit == 0, return     # jumps to the frame exit                 ; 0x452a40-0x452a42
if u8[unit + 0x17] == 0, return     # not alive (its own 2 damage may have just destroyed it); jumps to the frame exit ; 0x452a44-0x452a48
ptr effect = SpriteCreateFromGroup 0x421790(0x8c, sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]), 0)     # make a sprite of group 140 at the Juggernaut's column and row, script 0 (the group's own) ; 0x452a4a-0x452a60
if effect == 0, return     # no sprite made: the loop is not stopped and no sound plays; jumps to the frame exit ; 0x452a62-0x452a64
SpritePlaceAtPointInSquareThirds 0x451c64(effect, sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]))     # place it at the cell's point in the view ; 0x452a66-0x452a71
if u32[unit + 0x24] != 0     # the Juggernaut has a sprite           ; 0x452a76-0x452a7a
    SpriteDepthSetAndMoveInList 0x4213ef(effect, sx16(i16[u32[unit + 0x24] + 0x4]) + 1)     # depth = the Juggernaut sprite's depth + 1 (not attached to it) ; 0x452a7c-0x452a86
    SoundEffectJuggernautLoopStop 0x452995(unit)     # ends its engine loop if it holds a slot ; 0x452a8b-0x452a8c
    SoundEffectPlayAtRandomPitch 0x44edba(0x31, SoundPanFromViewX 0x452074(sx16(i16[u32[unit + 0x24] + 0xe])))     # 49 bldghitt, panned by the Juggernaut sprite's x; one first-generator draw; then jumps to the frame exit ; 0x452a91-0x452aa6
else
    SpriteDepthSetAndMoveInList 0x4213ef(effect, 0x7531)     # depth 30001; no loop stop and no sound ; 0x452aa8-0x452aae
end
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x452ab3-0x452ab6
```
