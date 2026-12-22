# 0x43134d SettlementViewWaitingUnitIconsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43134d |
| Name | SettlementViewWaitingUnitIconsDraw |
| Range | 0x43134d-0x431416 201 sha256:ba30165925f73ba0bedf88c1c399d84704a15b232cc1c16fe9dcbba455610225 |
| System | 13 |
| File | 13_interface/0x43134d_SettlementViewWaitingUnitIconsDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1060 |
| Rules | UI U5.2 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); x:i32@[ebp+0xc] (point of the first icon; the routine moves this slot right); y:i32@[ebp+0x10] |
| Returns | i32@eax 1 when at least one icon was drawn, else 0 |
| Reads | 0x484314:ptr sprite group 3 frame 0 picture, the hatch tile (32 x 32); 0x484310:i16 sprite group 3 frame 0 width (32), used as the row length; territory + 0x20 (u8 owner), + 0x154 + 32 x square (ptr building of the square); building + 0x23 + entry (u8 unit type of queue entry 0 to 3, 0 empty), + 0x28 + 2 x entry (u16 labor left) |
| Writes | [ebp-0x60] a stand-in unit record of 0x5c bytes: 0 but type + 6 and owner + 8 |
| Random | none |
| Calls | 0x45f34c; 0x430bd4 UnitIconWithRankBadgeDraw; 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x44a387 SettlementViewCaptionDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

For each building on the territory's 36 squares, draws left to right from (x, y) an icon for every unit in the first four queue entries that is finished but still waiting (labor left 0), with the hatch tile over it. A building whose first entry is empty is skipped. Returns 1 when it drew any, else 0.

## How it is used

The second unit row of the settlement view's caption; the caller places the other players' row 40 pixels lower when it returns 1 than when it returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x60; push ebx; push esi; push edi     # 0x60 bytes of locals ; 0x43134d-0x431355
# argument 1 is the territory; x (argument 2) moves right with each icon, y (argument 3) is the same for all; u8 unit[0x5c] at [ebp - 0x60] is a stand-in unit record
i32 drawn = 0     # the result, in eax                           ; 0x431356
i32 square = 0     # local [ebp-4]                               ; 0x431358-0x43135a
while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x431403-0x431407
    ptr building = ptr[argument 1 + square * 0x20 + 0x154]     # the square's building (square records of 32 bytes from territory + 0x140, + 0x14) ; 0x43135d-0x431366
    if building != 0 and u8[building + 0x23] != 0     # a building whose first queue entry is empty is skipped ; 0x43136d-0x431379
        i32 entry = 0                                            ; 0x43137f
        while entry < 4 (signed)     # tested at the end of each pass; the first pass always runs; the first four queue entries ; 0x4313fb-0x4313fe
            if u8[building + entry + 0x23] != 0 and u16[building + entry * 2 + 0x28] == 0     # + 0x23 unit type of the entry, + 0x28 its labor left: finished but still waiting ; 0x431381-0x43138e
                call 0x45f34c(address of unit, 0, 0x5c)     # C runtime memset: 92 bytes to 0 (so experience + 0x28 is 0 and no rank badge is drawn); cdecl, the caller removes the arguments ; 0x431390-0x43139d
                u8[unit + 6] = u8[building + entry + 0x23]     # type, local [ebp-0x5a] ; 0x4313a0-0x4313a4
                u8[unit + 8] = u8[argument 1 + 0x20]     # owner: the territory's owner, local [ebp-0x58] ; 0x4313a7-0x4313ad
                i32 step = UnitIconWithRankBadgeDraw 0x430bd4(argument 2, argument 3, address of unit) + 4     # the icon's width plus 4 pixels ; 0x4313b0-0x4313c1
                ScreenPictureCopyInClipped 0x43a60f(ptr[0x484314], argument 2 - step / 2, argument 3 - 32, step, 32, sx16(i16[0x484310]), 0)     # the hatch tile, sprite group 3 frame 0, 32 x 32: step wide (half of it, signed and rounded toward zero, left of x), 32 high ending at y, row length the tile's own width 32, mode 0 (pixel 0 transparent); with step above 32 (icons wider than 28) the columns past 32 show the start of the tile's next row ; 0x4313c4-0x4313ed
                argument 2 = argument 2 + step                   ; 0x4313f2
                drawn = 1                                        ; 0x4313f5
            end
            entry = entry + 1                                    ; 0x4313fa
        end
    end
    square = square + 1                                          ; 0x431400
end
# returns drawn, which eax holds here
return drawn                                                     ; 0x431413
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc  ; 0x43140d-0x431413
```
