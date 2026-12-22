# 0x44edba SoundEffectPlayAtRandomPitch
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44edba |
| Name | SoundEffectPlayAtRandomPitch |
| Range | 0x44edba-0x44ede2 40 sha256:b29d0cc1085d8cdb025bbc3ad926845c588980ae722ab7aa5744e7e7c4dda0a0 |
| System | 15 |
| File | 15_sound_video/0x44edba_SoundEffectPlayAtRandomPitch.md |
| Status | written |
| Build order | 3 |
| Tracker | 1739 |
| Rules | Assets: audio |
| Arguments | stdcall ret 8; sound:i32@[ebp+8] (sound number); pan:i32@[ebp+0xc] (from 0x452074 of the source's x, or 64 centered) |
| Returns | i32@eax the channel the effect started on (1 to 6), or -1 when it was not started (from 0x44ec58) |
| Reads | none |
| Writes | none |
| Random | first generator x1 @0x44edc2 |
| Calls | 0x440696 FirstGeneratorNext; 0x44ec58 SoundEffectStart |
| Called by | 0x45232f SoundEffectBattleUnitFire; 0x45254c BattleExplosionMake; 0x4525df SoundEffectBattleUnitHit; 0x452709 BattleViewMindBlastCastEffectShow; 0x452778 BattleViewMindControlCastEffectShow; 0x452815 SoundEffectBattleCries; 0x452a38 SoundEffectBattleJuggernautBuildingHit; 0x452ab9 BattleViewBuildingHitEffectShow; 0x452b50 SoundEffectBattleUnitDeath |
| Data | audio_video.json#tables.sound_calls; audio_video.json#tables.sound_rules |
| Tests |  |

## What it does

Starts a battle sound effect at full volume with the given pan and a random speed of 85 to 114% (85 + a first-generator draw modulo 30, unsigned), not while sound is paused, through SoundEffectStart 0x44ec58.

## How it is used

Called by the battle sound routines (unit fires, explosion, shot hits, Mind Blast and Mind Control cast, battle cries, Juggernaut hits the building, building hit, unit dies). Draw order: the pitch draw at 0x44edc2 comes first and is made on every call, before any test; then, only when SoundEffectStart starts the effect and must load its file, 0x44e95a draws for sounds 24 (twice), 25 and 31 (once each). In the Combat Report replay these run on the view window's timer handler 0x4257c9 (WM_TIMER, timer 1 every 66 milliseconds) runs 0x444445 first and then, unless a zoom is busy or a video plays, the Combat Report replay frame 0x452f95 (view 2) or the ambience runner 0x44f098 at 0x42580a (settlement view 1).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44edba-0x44edbb
# the arguments of SoundEffectStart are pushed last to first; the draw is made between the pushes, before any test of 0x44ec58
push 0     # argument 5: not while paused                        ; 0x44edbd
push argument 2     # argument 4: pan                            ; 0x44edbf
u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767       ; 0x44edc2
i32 speed_percent = draw % 30 (unsigned) + 0x55     # div: the remainder is kept; 85 to 114 ; 0x44edc7-0x44edd0
push speed_percent     # argument 3                              ; 0x44edd3
push 100     # argument 2: full volume                           ; 0x44edd4
push argument 1     # argument 1: sound                          ; 0x44edd6
i32 channel = SoundEffectStart 0x44ec58(argument 1, 100, speed_percent, argument 2, 0)     # the channel or -1 is left in eax ; 0x44edd9
return channel                                                   ; 0x44eddf
frame pop ebp; ret 8                                             ; 0x44edde-0x44eddf
```
