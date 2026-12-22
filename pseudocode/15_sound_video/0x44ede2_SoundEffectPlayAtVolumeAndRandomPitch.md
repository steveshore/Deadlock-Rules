# 0x44ede2 SoundEffectPlayAtVolumeAndRandomPitch
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ede2 |
| Name | SoundEffectPlayAtVolumeAndRandomPitch |
| Range | 0x44ede2-0x44ee0b 41 sha256:76d0fc65d3349828a90133d1e8ebf56c97bb44d4ee70d717d5554722df3c366b |
| System | 15 |
| File | 15_sound_video/0x44ede2_SoundEffectPlayAtVolumeAndRandomPitch.md |
| Status | written |
| Build order | 3 |
| Tracker | 1740 |
| Rules | Assets: audio |
| Arguments | stdcall ret 12; sound:i32@[ebp+8] (ambience sound number); pan:i32@[ebp+0xc] (0x20 left, 0x40 center or 0x5f right); volume_percent:i32@[ebp+0x10] (0 for a looping sound, which then fades up; 100 for the others) |
| Returns | i32@eax the channel the effect started on (1 to 6), or -1 when it was not started (from 0x44ec58) |
| Reads | none |
| Writes | none |
| Random | first generator x1 @0x44edea |
| Calls | 0x440696 FirstGeneratorNext; 0x44ec58 SoundEffectStart |
| Called by | 0x44f098 AmbienceSlotsRun |
| Data | audio_video.json#tables.sound_calls; audio_video.json#tables.ambience_lists |
| Tests |  |

## What it does

Starts a settlement ambience sound at the given volume percent and pan with a random speed of 85 to 114% (85 + a first-generator draw modulo 30, unsigned), not while sound is paused, through SoundEffectStart 0x44ec58.

## How it is used

Called only by the ambience runner 0x44f098 at 0x44f326, which runs from the view window's timer handler 0x4257c9 (WM_TIMER, timer 1 every 66 milliseconds) at 0x42580a while the settlement view is shown (0x47fa9c = 1) and no zoom or video holds the tick, after that handler's call of 0x444445. Draw order: the pitch draw at 0x44edea comes first, on every call and before any test; SoundEffectStart's callee 0x44e95a draws nothing for the ambience sounds (not 24, 25 or 31). This covers this routine's draws only, not the runner's own entry, pan and timing draws.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44ede2-0x44ede3
# the arguments of SoundEffectStart are pushed last to first; the draw is made between the pushes, before any test of 0x44ec58
push 0     # argument 5: not while paused                        ; 0x44ede5
push argument 2     # argument 4: pan                            ; 0x44ede7
u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767       ; 0x44edea
i32 speed_percent = draw % 30 (unsigned) + 0x55     # div: the remainder is kept; 85 to 114 ; 0x44edef-0x44edf8
push speed_percent     # argument 3                              ; 0x44edfb
push argument 3     # argument 2: volume percent (0 or 100 from the ambience runner)                 ; 0x44edfc
push argument 1     # argument 1: sound                          ; 0x44edff
i32 channel = SoundEffectStart 0x44ec58(argument 1, argument 3, speed_percent, argument 2, 0)     # the channel or -1 is left in eax ; 0x44ee02
return channel                                                   ; 0x44ee08
frame pop ebp; ret 0xc                                           ; 0x44ee07-0x44ee08
```
