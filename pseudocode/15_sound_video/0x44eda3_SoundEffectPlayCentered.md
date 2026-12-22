# 0x44eda3 SoundEffectPlayCentered
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44eda3 |
| Name | SoundEffectPlayCentered |
| Range | 0x44eda3-0x44edba 23 sha256:93def794b1792dc44d5845c8b7dfc1857e8701343521fda5f233ee5d0cec9aa9 |
| System | 15 |
| File | 15_sound_video/0x44eda3_SoundEffectPlayCentered.md |
| Status | written |
| Build order | 3 |
| Tracker | 1738 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; sound:i32@[ebp+8] (sound number; 18 frt1 from the settlement view) |
| Returns | i32@eax the channel the effect started on (1 to 6), or -1 when it was not started (from 0x44ec58) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x44ec58 SoundEffectStart |
| Called by | 0x421ac3 SpriteScriptsAndMovesStep; 0x44ee6f |
| Data | audio_video.json#tables.sound_calls |
| Tests |  |

## What it does

Starts a sound effect at full volume, normal speed (100%, 11,025 Hz) and centered (pan 64), not while sound is paused, through SoundEffectStart 0x44ec58.

## How it is used

Its one live caller is opcode 11 of the animation interpreter 0x421ac3 at 0x421da2 (sound 18 frt1, a defense test-fire in the settlement view); its other caller 0x44ee6f is reached by nothing. It draws no random number itself; SoundEffectStart's callee 0x44e95a draws only for sounds 24, 25 and 31, which this routine is never given.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44eda3-0x44eda4
i32 channel = SoundEffectStart 0x44ec58(argument 1, 100, 100, 0x40, 0)     # sound, full volume, normal speed, pan 64 centered, not while paused; the channel or -1 is left in eax ; 0x44eda6-0x44edb1
return channel                                                   ; 0x44edb7
frame pop ebp; ret 4                                             ; 0x44edb6-0x44edb7
```
