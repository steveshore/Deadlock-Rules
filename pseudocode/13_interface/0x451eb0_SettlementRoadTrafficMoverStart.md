# 0x451eb0 SettlementRoadTrafficMoverStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451eb0 |
| Name | SettlementRoadTrafficMoverStart |
| Range | 0x451eb0-0x451f0a 90 sha256:87759f3303166efa30e5ce150a67b1c65c1c26e389b0d038e22043fac64b5e5d |
| System | 13 |
| File | 13_interface/0x451eb0_SettlementRoadTrafficMoverStart.md |
| Status | written |
| Build order | 5 |
| Tracker | 1810 |
| Rules | W4 |
| Arguments | stdcall ret 0xc; index:i32@[ebp+8] (mover number, the mover count 0x57e4b0 at the caller, 0 to 31); sprite:ptr@[ebp+0xc] (the mover's sprite, made from group 103 by the caller); square:i32@[ebp+0x10] (settlement square 0 to 35 the mover starts on) |
| Returns | none |
| Reads | mover+0x14:i32 speed (read back after it is written) |
| Writes | 0x57e4b4:i32 road traffic records, 32 records of 0x1c bytes (mover = 0x57e4b4 + 0x1c x index); mover+0x0:i32 square 0 to 35; mover+0x4:u32 direction bit (1, heading up); mover+0x8:i32 column sub-cell (0); mover+0xc:i32 row sub-cell (0); mover+0x10:i32 countdown to the next step (= speed); mover+0x14:i32 speed, ticks per sub-cell step 8 to 15; mover+0x18:ptr sprite; mover+0x4 again, the sprite's place, facing and steps through 0x451d7e; the sprite's depth through 0x451e85 |
| Random | first generator x1 @0x451ee5 |
| Calls | 0x440696 FirstGeneratorNext; 0x451d7e SettlementRoadTrafficDirectionChoose; 0x451e85 SettlementRoadTrafficDepthSet |
| Called by | 0x451f0a SettlementRoadTrafficMoverAdd |
| Data | none |
| Tests |  |

## What it does

Sets up road traffic mover number index (spec W4) when the number is below 32 (signed: a negative number is not refused) and the sprite is not 0: on the given square at sub-cell 0, 0, heading up, with a speed of 8 + (a first-generator draw & 7) ticks per sub-cell step and the countdown at that speed; then picks its first way from the square's road links (0x451d7e) and sets its sprite's depth (0x451e85).

## How it is used

Called only by 0x451f0a, which the settlement view's sprite pass 0x44ac60 calls for each square with road links (square byte +0x10 not 0) in drawing order while the local player sees the territory at level 4 and it has colonists (+0x30 not 0); 0x451f0a makes the sprite (group 103) and adds 1 to the count 0x57e4b0 afterwards. Draw order: this routine's own draw at 0x451ee5 (the speed) comes first, then the one draw of 0x451d7e at 0x451dea (the way); 0x451e85 draws none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x451eb0-0x451eb3
ptr sprite = argument 2     # the mover's sprite, made from group 103 by the caller ; 0x451eb4
i32 index = argument 1     # mover number, the count 0x57e4b0 at the caller ; 0x451eb7
if index < 0x20 (signed) and sprite != 0     # at most 32 movers; a negative number is not refused ; 0x451eba-0x451ec1
    ptr mover = 0x57e4b4 + index * 0x1c     # road traffic records, 0x1c bytes each (signed multiply, lower 32 bits kept) ; 0x451ec3-0x451ec6
    i32[mover] = argument 3     # +0 square 0 to 35            ; 0x451ecc-0x451ecf
    u32[mover + 0x4] = 1     # +4 direction bit: starts heading up ; 0x451ed1
    i32[mover + 0x8] = 0     # +8 column sub-cell              ; 0x451ed8-0x451eda
    i32[mover + 0xc] = 0     # +0xc row sub-cell               ; 0x451edd-0x451edf
    u32[mover + 0x18] = sprite     # +0x18 sprite              ; 0x451ee2
    u32 roll = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x451ee5
    i32[mover + 0x14] = (roll & 7) + 8     # +0x14 speed: ticks per sub-cell step, 8 to 15 ; 0x451eea-0x451ef0
    i32[mover + 0x10] = i32[mover + 0x14]     # +0x10 countdown to the next step ; 0x451ef3-0x451ef6
    SettlementRoadTrafficDirectionChoose 0x451d7e(mover)     # first way from the square's road links; draws once more ; 0x451ef9-0x451efa
    SettlementRoadTrafficDepthSet 0x451e85(mover)            ; 0x451eff-0x451f00
end
frame pop ebx; pop ebp; ret 0xc                              ; 0x451f05-0x451f07
```
