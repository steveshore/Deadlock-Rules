# 0x452995 SoundEffectJuggernautLoopStop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452995 |
| Name | SoundEffectJuggernautLoopStop |
| Range | 0x452995-0x4529e9 84 sha256:71628bf072a844b125d8181400a11bce41e3387d5799a5589b78e3dc13791294 |
| System | 15 |
| File | 15_sound_video/0x452995_SoundEffectJuggernautLoopStop.md |
| Status | written |
| Build order | 1 |
| Tracker | 1827 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit; every caller passes one that is not 0) |
| Returns | none |
| Reads | 0x4a7510:ptr first Juggernaut loop slot (its battle unit, 0 when free); 0x4a7514:ptr second Juggernaut loop slot; 0x4a7518:i32 first loop's channel (-1 none); 0x4a751c:i32 second loop's channel (-1 none) |
| Writes | 0x4a7510:ptr = 0 and 0x4a7518:i32 = -1 when the unit holds the first slot; 0x4a7514:ptr = 0 and 0x4a751c:i32 = -1 when it holds the second |
| Random | none |
| Calls | 0x44ee58 SoundChannelEnd |
| Called by | 0x42e3da BattleUnitLeaveFieldAndMoveToRetreatTerritory; 0x42eaec BattleUnitFireStep; 0x452a38 SoundEffectBattleJuggernautBuildingHit; 0x452b50 SoundEffectBattleUnitDeath |
| Data | none |
| Tests |  |

## What it does

Stops the Juggernaut engine loop of a battle unit: when the unit holds the first loop slot (0x4a7510) it ends that loop's channel (0x44ee58 on 0x4a7518) and frees the slot (0, channel -1); else when it holds the second (0x4a7514) the same with 0x4a751c. A unit that holds no slot changes nothing.

## How it is used

Called when a Juggernaut hits its building (0x452a38), when it dies (0x452b50 at 0x452d26) or leaves the field (BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e3da, replay only). BattleUnitFireStep 0x42eaec has a call for the case that a Mind Control succeeds, but it tests the unit that used it, always a Command Corps and never a Juggernaut (0x42ec71-0x42ec7c), so that call never runs and the loop of a Juggernaut taken that way goes on; outside the replay no loop is ever set (0x45287b runs only in the replay), so the slots are 0 and the call changes nothing. The comments of both written callers agree with the code.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x452995-0x452996
ptr unit = argument 1     # battle unit                          ; 0x452998
if unit == u32[0x4a7510]     # first Juggernaut loop slot: the unit it plays for ; 0x45299b-0x4529a1
    SoundChannelEnd 0x44ee58(u32[0x4a7518])     # the first loop's channel ; 0x4529a3-0x4529a9
    u32[0x4a7510] = 0     # slot free                            ; 0x4529ae-0x4529b0
    u32[0x4a7518] = 0xffffffff     # channel: none; then jumps to the frame exit ; 0x4529b5-0x4529bf
else if unit == u32[0x4a7514]     # second Juggernaut loop slot  ; 0x4529c1-0x4529c7
    SoundChannelEnd 0x44ee58(u32[0x4a751c])     # the second loop's channel ; 0x4529c9-0x4529cf
    u32[0x4a7514] = 0     # slot free                            ; 0x4529d4-0x4529d6
    u32[0x4a751c] = 0xffffffff     # channel: none               ; 0x4529db
end
frame pop ebp; ret 4                                             ; 0x4529e5-0x4529e6
```
