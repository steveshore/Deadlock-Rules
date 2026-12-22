# 0x451fcb SettlementRoadTrafficMoversStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451fcb |
| Name | SettlementRoadTrafficMoversStep |
| Range | 0x451fcb-0x452071 166 sha256:2690c4ec64e7cbbf76f594493b90e5b9ec4f76656b95cdd16d0b8af88c3bc620 |
| System | 13 |
| File | 13_interface/0x451fcb_SettlementRoadTrafficMoversStep.md |
| Status | written |
| Build order | 5 |
| Tracker | 1813 |
| Rules | W4 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x57e4b0:i32 road traffic mover count (0 to 32); 0x57e4b4:i32 road traffic records, 32 records of 0x1c bytes (mover = 0x57e4b4 + 0x1c x index); mover+0x0:i32 square; mover+0x4:u32 direction bit (1 up, 2 right, 4 down, 8 left); mover+0x8:i32 column sub-cell 0 to 2; mover+0xc:i32 row sub-cell 0 to 2; mover+0x10:i32 countdown to the next step; mover+0x14:i32 speed (ticks per sub-cell step, 8 to 15) |
| Writes | mover+0x0:i32 square (+1, -1, +6 or -6, with no bound); mover+0x8:i32 column sub-cell; mover+0xc:i32 row sub-cell; mover+0x10:i32 countdown (back to the speed after a step); mover+0x4 and the sprite's place, facing and steps through 0x451d7e; the sprite's depth through 0x451e85 |
| Random | none |
| Calls | 0x451d7e SettlementRoadTrafficDirectionChoose; 0x451e85 SettlementRoadTrafficDepthSet |
| Called by | 0x44ab03 SettlementViewAnimationTick; 0x44ac60 SettlementViewSpritesCreate |
| Data | none |
| Tests |  |

## What it does

Steps every settlement road traffic mover once (spec W4): its countdown goes down by 1, and when it reaches 0 the mover moves one sub-cell in its direction (up and left decrease the row or column sub-cell, right and down increase it; past 0 or 2 it goes to the next square, square -6, +1, +6 or -1, with the sub-cell at the far side; any other direction does not move), the countdown starts again from its speed, a mover now at sub-cell 0, 0 picks its next way from that square's road links (0x451d7e, one first-generator draw), and its sprite's depth is set again (0x451e85).

## How it is used

Called by the settlement view's animation tick 0x44ab03 (once per counted 66-millisecond tick, whatever the number of steps counted) and by the sprite pass 0x44ac60 right after it has made the movers, at seen level 4 only, so a new mover's first step comes 7 to 14 ticks after it is made. Draw order: no draw of its own; each mover that reaches sub-cell 0, 0 in this pass draws once through 0x451d7e (0x451dea), in mover order 0 up.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x451fcb-0x451fcf
i32 index = 0                                                ; 0x451fd0
while index < i32[0x57e4b0] (signed)     # road traffic mover count; tested before each pass ; 0x451fd2, 0x452061-0x452067
    ptr mover = 0x57e4b4 + index * 0x1c     # road traffic records, 0x1c bytes each (signed multiply, lower 32 bits kept) ; 0x451fd7-0x451fda
    i32[mover + 0x10] = i32[mover + 0x10] - 1     # +0x10 countdown to the next step ; 0x451fe0
    if i32[mover + 0x10] == 0                                ; 0x451fe3
        u32 direction = u32[mover + 0x4]     # +4 direction bit ; 0x451fe5
        if direction == 1     # up                           ; 0x451fe8-0x451fe9
            i32[mover + 0xc] = i32[mover + 0xc] - 1     # +0xc row sub-cell ; 0x451ffa
            if i32[mover + 0xc] < 0 (signed)     # left the top of the square ; 0x451ffd
                i32[mover] = i32[mover] - 6     # +0 square: the square above, with no bound ; 0x451fff
                i32[mover + 0xc] = 2                         ; 0x452002-0x452009
            end
        else if direction == 2     # right                   ; 0x451feb-0x451fec
            i32[mover + 0x8] = i32[mover + 0x8] + 1     # +8 column sub-cell ; 0x45200b
            if i32[mover + 0x8] > 2 (signed)     # left the right side of the square ; 0x45200e-0x452014
                i32[mover] = i32[mover] + 1     # the next square in grid order, with no bound (from column 5, column 0 of the next row) ; 0x452016
                i32[mover + 0x8] = 0                         ; 0x452018-0x45201d
            end
        else if direction == 4     # down                    ; 0x451fee-0x451ff1
            i32[mover + 0xc] = i32[mover + 0xc] + 1          ; 0x45201f
            if i32[mover + 0xc] > 2 (signed)     # left the bottom of the square ; 0x452022-0x452028
                i32[mover] = i32[mover] + 6     # the square below, with no bound ; 0x45202a
                i32[mover + 0xc] = 0                         ; 0x45202d-0x452032
            end
        else if direction == 8     # left; any other direction does not move ; 0x451ff3-0x451ff8
            i32[mover + 0x8] = i32[mover + 0x8] - 1          ; 0x452034
            if i32[mover + 0x8] < 0 (signed)     # left the left side of the square ; 0x452037
                i32[mover] = i32[mover] - 1     # the previous square in grid order, with no bound (from column 0, column 5 of the row above) ; 0x452039
                i32[mover + 0x8] = 2                         ; 0x45203b
            end
        end
        i32[mover + 0x10] = i32[mover + 0x14]     # countdown starts again from the speed +0x14 ; 0x452042-0x452045
        if i32[mover + 0x8] == 0 and i32[mover + 0xc] == 0     # at sub-cell 0, 0 of a square ; 0x452048-0x452052
            SettlementRoadTrafficDirectionChoose 0x451d7e(mover)     # picks the way on from this square's road links; one draw ; 0x452054-0x452055
        end
        SettlementRoadTrafficDepthSet 0x451e85(mover)        ; 0x45205a-0x45205b
    end
    index = index + 1                                        ; 0x452060
end
frame pop esi; pop ebx; pop ebp; ret                         ; 0x45206d-0x452070
```
