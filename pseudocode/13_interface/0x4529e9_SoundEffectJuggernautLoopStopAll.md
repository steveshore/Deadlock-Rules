# 0x4529e9 SoundEffectJuggernautLoopStopAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4529e9 |
| Name | SoundEffectJuggernautLoopStopAll |
| Range | 0x4529e9-0x452a38 79 sha256:34fe7f8a56edd9593275f195be5067f22140d4a4c92804ecfeb14b6ccead356c |
| System | 13 |
| File | 13_interface/0x4529e9_SoundEffectJuggernautLoopStopAll.md |
| Status | written |
| Build order | 1 |
| Tracker | 1828 |
| Rules | UI U9.4 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4a7518:i32 first loop's channel (-1 none); 0x4a751c:i32 second loop's channel (-1 none) |
| Writes | 0x4a7510:ptr first Juggernaut loop slot (its battle unit, 0 when free); 0x4a7514:ptr second Juggernaut loop slot (its battle unit, 0 when free); 0x4a7518:i32 first loop's channel (-1); 0x4a751c:i32 second loop's channel (-1) |
| Random | none |
| Calls | 0x44ee58 SoundChannelEnd |
| Called by | 0x452f5a BattleReplayEnd; 0x453013 BattleReplayRunToEndButton |
| Data | none |
| Tests |  |

## What it does

Stops both Juggernaut engine loops: for each loop whose channel is not -1, ends the channel (0x44ee58), clears the loop's slot and sets the channel to -1.

## How it is used

Called by Exit Battle Report 0x452f5a and End Battle 0x453013; SoundEffectJuggernautLoopStop 0x452995 stops only the loop of one battle unit.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4529e9-0x4529ea
if i32[0x4a7518] first_loop_channel != -1     # -1: no loop      ; 0x4529ec-0x4529f3
    SoundChannelEnd 0x44ee58(i32[0x4a7518])                      ; 0x4529f5-0x4529fb
    u32[0x4a7510] first_loop_unit = 0     # slot free            ; 0x452a00-0x452a02
    i32[0x4a7518] = -1                                           ; 0x452a07
end
if i32[0x4a751c] second_loop_channel != -1                       ; 0x452a11-0x452a18
    SoundChannelEnd 0x44ee58(i32[0x4a751c])                      ; 0x452a1a-0x452a20
    u32[0x4a7514] second_loop_unit = 0     # slot free           ; 0x452a25-0x452a27
    i32[0x4a751c] = -1                                           ; 0x452a2c
end
frame pop ebp; ret                                               ; 0x452a36-0x452a37
```
