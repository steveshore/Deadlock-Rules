# 0x452074 SoundPanFromViewX
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452074 |
| Name | SoundPanFromViewX |
| Range | 0x452074-0x45208e 26 sha256:df15c05ed5bc8dbcfee921ee2844917b7f7b76d7d36df5177fc0c4c053732181 |
| System | 15 |
| File | 15_sound_video/0x452074_SoundPanFromViewX.md |
| Status | written |
| Build order | 0 |
| Tracker | 1814 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; x:i32@[ebp+8] (window x of a battle sprite, the sprite's + 0xe 16-bit value sign-extended) |
| Returns | i32@eax the pan, (x - left edge) x 128 / view width; 0 to 127 for x inside the view |
| Reads | 0x477edc:i32 view left edge in the window; 0x477ee4:i32 view width (600 in the battle view) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x45232f SoundEffectBattleUnitFire; 0x45254c BattleExplosionMake; 0x4525df SoundEffectBattleUnitHit; 0x452709 BattleViewMindBlastCastEffectShow; 0x452778 BattleViewMindControlCastEffectShow; 0x45287b SoundEffectJuggernautLoopStart; 0x452a38 SoundEffectBattleJuggernautBuildingHit; 0x452ab9 BattleViewBuildingHitEffectShow; 0x452b50 SoundEffectBattleUnitDeath |
| Data | audio_video.json#tables.sound_rules |
| Tests |  |

## What it does

Gives the pan of a battle sound from a screen x: (x - view left edge 0x477edc), times 128 (shift left 7, wraps), divided by the view width 0x477ee4 with signed division that rounds toward zero.

## How it is used

Called by the battle sound routines (fire 0x45232f, explosion 0x45254c, hit 0x4525df, Mind Blast 0x452709, Mind Control 0x452778, Juggernaut loop 0x45287b, Juggernaut hit 0x452a38, building hit 0x452ab9, death 0x452b50) with the x of the sprite.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x452074-0x452075
i32 x = argument 1     # window x of the sprite (sprite + 0xe, sign-extended by the caller) ; 0x452077
i32 offset = x - i32[0x477edc]     # view left edge in the window ; 0x45207a
offset = offset << 7     # x 128; wraps                          ; 0x452080
i32 pan = offset / i32[0x477ee4]     # view width; edx:eax from cdq, signed idiv, rounds toward zero, quotient kept (remainder dropped) ; 0x452083-0x452084
return pan     # eax; 0 to 127 for x inside the view, outside that range otherwise ; 0x45208a-0x45208b
```
