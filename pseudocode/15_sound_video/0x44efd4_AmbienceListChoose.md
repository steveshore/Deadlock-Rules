# 0x44efd4 AmbienceListChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44efd4 |
| Name | AmbienceListChoose |
| Range | 0x44efd4-0x44f098 196 sha256:d03c97f8994c461b8ab07011c2a30740659ea16c3a377f89518e1e9070b5adb9 |
| System | 15 |
| File | 15_sound_video/0x44efd4_AmbienceListChoose.md |
| Status | written |
| Build order | 0 |
| Tracker | 1747 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record of the settlement shown) |
| Returns | none |
| Reads | territory+0x154:ptr building record of each of the 36 squares (squares of 32 bytes from + 0x140, building at square + 0x14, anchor square only); building+0x5:i8 family; building+0x14:u16 labor left; 0x57e0f4:i32 ambience slot count; 0x4a04c0, 0x4a0540, 0x4a05c0, 0x4a0640: ambience lists 1 to 4 (their addresses are stored, not read) |
| Writes | 0x57e0f4:i32 ambience slot count = 3; 0x57e104:u32 ambience slots + 0x0 state of each slot = 0 (16-byte slots, + 16 x slot for slots 0 to 2); 0x57e0f8:ptr active ambience list |
| Random | none |
| Calls | none |
| Called by | 0x44f431 AmbienceSettlementStart |
| Data | audio_video.json#tables.ambience_lists |
| Tests |  |

## What it does

Chooses the settlement ambience list for a territory: counts the squares that hold a building (the anchor square of each, so one per building, finished or not) and notes whether any finished (labor left 0) building of family 2, 3 or 4 (mine, power plant or Art Complex, factory) is there; sets 3 ambience slots, each to state 0 (draw), and puts list 4 (0x4a0640) into 0x57e0f8 for 8 or more buildings with such a finished one, else list 3 (0x4a05c0) for 5 or more, list 2 (0x4a0540) for 3 or more, list 1 (0x4a04c0) otherwise.

## How it is used

Called only by the ambience start 0x44f431, after the slots are stopped (0x44f3c6) and before the first run 0x44f098.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push esi; push edi       ; 0x44efd4-0x44efd9
ptr territory = argument 1     # territory record                ; 0x44efda
i32 buildings = 0     # squares that hold a building pointer      ; 0x44efdd
i32 producer_finished = 0     # local_0x4: a finished mine, power plant, Art Complex or factory ; 0x44efdf-0x44efe1
i32 square = 0                                                   ; 0x44efe4
while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44f025-0x44f028
    ptr building = u32[territory + 0x140 + square * 32 + 0x14]     # the square's building record, 0 for none ; 0x44efe6-0x44eff3
    if building != 0                                             ; 0x44eff6-0x44eff8
        buildings = buildings + 1                                ; 0x44effa
        if sx8(i8[building + 0x5]) == 2 or sx8(i8[building + 0x5]) == 3 or sx8(i8[building + 0x5]) == 4     # family: mines, power plants and Art Complex, factories ; 0x44effb-0x44f014
            if u16[building + 0x14] == 0, producer_finished = 1     # labor left 0: finished ; 0x44f016-0x44f01d
        end
    end
    square = square + 1                                          ; 0x44f024
end
u32[0x57e0f4] = 3     # ambience slot count                       ; 0x44f02a
i32 slot = 0                                                     ; 0x44f034-0x44f036
while slot < i32[0x57e0f4] (signed)     # tested at the top      ; 0x44f046-0x44f04c
    u32[0x57e104 + slot * 16] = 0     # slot state 0: draw an entry ; 0x44f038-0x44f03f
    slot = slot + 1                                              ; 0x44f045
end
if buildings >= 8 (signed) and producer_finished != 0            ; 0x44f04e-0x44f057
    u32[0x57e0f8] = 0x4a0640     # ambience list 4; then jumps to the frame exit ; 0x44f059-0x44f063
else if buildings >= 5 (signed)                                  ; 0x44f065-0x44f068
    u32[0x57e0f8] = 0x4a05c0     # ambience list 3; then jumps to the frame exit ; 0x44f06a-0x44f074
else if buildings >= 3 (signed)                                  ; 0x44f076-0x44f079
    u32[0x57e0f8] = 0x4a0540     # ambience list 2; then jumps to the frame exit ; 0x44f07b-0x44f085
else
    u32[0x57e0f8] = 0x4a04c0     # ambience list 1               ; 0x44f087
end
frame pop edi; pop esi; pop ecx; pop ebp; ret 4                  ; 0x44f091-0x44f095
```
