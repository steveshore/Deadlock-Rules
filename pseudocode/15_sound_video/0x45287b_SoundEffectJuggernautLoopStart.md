# 0x45287b SoundEffectJuggernautLoopStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45287b |
| Name | SoundEffectJuggernautLoopStart |
| Range | 0x45287b-0x452995 282 sha256:00c4d2922ee325130bdeb38d4414e7506142f0b992afcac68900b1695dba6220 |
| System | 15 |
| File | 15_sound_video/0x45287b_SoundEffectJuggernautLoopStart.md |
| Status | written |
| Build order | 4 |
| Tracker | 1826 |
| Rules | Assets: audio; Formulas 30 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record of a Juggernaut heading for a building it is not next to) |
| Returns | none (eax holds what the last call left) |
| Reads | unit+0x17:u8 alive; unit+0x24:ptr sprite; unit sprite+0xe:i16 window x; 0x4a7510:ptr first Juggernaut loop slot (its battle unit, 0 when free); 0x4a7514:ptr second Juggernaut loop slot; 0x4a7518:i32 first loop's channel (-1 none); 0x4a751c:i32 second loop's channel (-1 none) |
| Writes | when the first slot is free: 0x4a7518:i32 = the channel returned (-1 when not started) and 0x4a7510:ptr = unit when it started; else when the second is free: 0x4a751c:i32 and 0x4a7514:ptr the same |
| Random | first generator x3 @0x452902,0x45290f,0x452931 |
| Calls | 0x452074 SoundPanFromViewX; 0x44ee3e SoundChannelPanSet; 0x440696 FirstGeneratorNext; 0x4406b8 FirstGeneratorSetSeed; 0x44ee0b SoundEffectPlayLooped |
| Called by | 0x42d619 JuggernautBuildingTargetChooseAndHit |
| Data | audio_video.json#tables.sound_rules; audio_video.json#tables.sound_calls; audio_video.json#tables.sound_files |
| Tests |  |

## What it does

Keeps the Juggernaut engine loop of a battle unit going in the Combat Report replay: when the unit already holds a loop slot it only sets that loop's pan to its sprite's x; otherwise, when a slot is free, it starts a looping jugg_a to jugg_c (46 + draw mod 3) at 85 to 114% speed (85 + draw mod 30), panned by its x, and takes the slot only when the loop started. The pitch and clip are drawn with the first generator seeded with the unit record's address, and the generator is then seeded with a draw made before, so they depend only on the unit's record slot.

## How it is used

Called (replay only, 0x478f44) by JuggernautBuildingTargetChooseAndHit 0x42d619 on each target choice of a Juggernaut that is not next to its building. Draw order (its own draws; its callees draw nothing): draw 1 (0x452902) kept, seed = unit address, draw 2 (0x45290f) the pitch, draw 3 (0x452931) the clip, then seed = draw 1; made on every call in which the unit holds no slot and a slot is free, whether or not the loop then starts.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x45287b-0x452880
ptr unit = argument 1     # battle unit record of the Juggernaut    ; 0x452881
if unit == 0, return     # jumps to the frame exit                 ; 0x452884-0x452886
if u32[unit + 0x24] == 0, return     # no sprite; jumps to the frame exit ; 0x45288c-0x452890
if u8[unit + 0x17] == 0, return     # not alive; jumps to the frame exit ; 0x452896-0x45289a
if unit == u32[0x4a7510]     # first Juggernaut loop slot: this unit's loop already plays there ; 0x4528a0-0x4528a6
    SoundChannelPanSet 0x44ee3e(u32[0x4a7518], SoundPanFromViewX 0x452074(sx16(i16[u32[unit + 0x24] + 0xe])))     # first loop's channel follows the sprite's x; no draw ; 0x4528a8-0x4528bc
    return     # jumps to the frame exit                             ; 0x4528c1
end
if unit == u32[0x4a7514]     # second Juggernaut loop slot          ; 0x4528c6-0x4528cc
    SoundChannelPanSet 0x44ee3e(u32[0x4a751c], SoundPanFromViewX 0x452074(sx16(i16[u32[unit + 0x24] + 0xe])))     # second loop's channel; no draw ; 0x4528ce-0x4528e2
    return     # jumps to the frame exit                             ; 0x4528e7
end
if u32[0x4a7510] != 0 and u32[0x4a7514] != 0, return     # both slots in use: no loop and no draw; jumps to the frame exit ; 0x4528ec-0x4528fc
u32 kept_draw = FirstGeneratorNext 0x440696()     # draw 1, 0 to 32,767, kept ; 0x452902-0x452907
FirstGeneratorSetSeed 0x4406b8(unit)     # seed = the battle unit record's address (0x4bfdd4 + 0x38 x slot) ; 0x452909-0x45290a
u32 draw = FirstGeneratorNext 0x440696()     # draw 2         ; 0x45290f
i32 speed_percent = draw % 30 (unsigned) + 0x55     # div: the remainder is kept; 85 to 114 ; 0x452914-0x452922
i32 pan = SoundPanFromViewX 0x452074(sx16(i16[u32[unit + 0x24] + 0xe]))     # the sprite's x ; 0x452923-0x452930
draw = FirstGeneratorNext 0x440696()     # draw 3              ; 0x452931
i32 sound = draw % 3 (unsigned) + 0x2e     # div: the remainder is kept; 46 to 48, jugg_a to jugg_c ; 0x452936-0x452942
i32 channel = SoundEffectPlayLooped 0x44ee0b(sound, pan, speed_percent)     # 1 to 6, or -1 when not started ; 0x452943-0x452948
FirstGeneratorSetSeed 0x4406b8(kept_draw)     # the stream goes on from the kept draw 1 ; 0x45294a-0x45294b
if u32[0x4a7510] == 0     # first slot free                       ; 0x452950-0x452957
    u32[0x4a7518] = channel     # first loop's channel (-1 when not started) ; 0x452959
    if u32[0x4a7518] != 0xffffffff, u32[0x4a7510] = unit     # the slot is taken only when the loop started; then jumps to the frame exit ; 0x45295f-0x45296e
else if u32[0x4a7514] == 0     # second slot free (always, by the test above) ; 0x452970-0x452977
    u32[0x4a751c] = channel     # second loop's channel          ; 0x452979
    if u32[0x4a751c] != 0xffffffff, u32[0x4a7514] = unit     # taken only when the loop started ; 0x45297f-0x452988
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x45298e-0x452992
```
