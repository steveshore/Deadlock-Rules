# 0x45866a StatisticsDialogColonistFiguresRowDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45866a |
| Name | StatisticsDialogColonistFiguresRowDraw |
| Range | 0x45866a-0x4586fe 148 sha256:a451325891d2da22b2eed5cd200152e3bd7930c7d45dca444c88491b6bfbdb0b |
| System | 13 |
| File | 13_interface/0x45866a_StatisticsDialogColonistFiguresRowDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1940 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 0x10; draw_item:ptr@[ebp+8] (Windows draw-item record of the row; its rectangle at + 0x1c is moved); owner:i32@[ebp+0xc] (player slot, -1 for none); happy_count:i32@[ebp+0x10] (figures of frame 0: happy colonists, or the workers of a building); unhappy_count:i32@[ebp+0x14] (figures of frame 13: unhappy colonists, 0 for a building) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c, indexed by the owner); 0x479878:ptr frame list of sprite group 86 + race, colonist figures (12-byte group entries, indexed by race); frame record + 4 i16 width, + 6 i16 height; draw-item record + 0x1c i32 left, + 0x20 i32 top |
| Writes | draw-item record + 0x1c i32 left (+ 40, then + the figure width for each figure), + 0x20 i32 top (+ 12) |
| Random | none |
| Calls | 0x43a978 PanelPictureListItemDrawOnDeviceContext |
| Called by | 0x4586fe StatisticsDialogListRowDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

In a Statistics list row, moves the row's left edge 40 pixels right and its top 12 down, then, unless the owner is -1, draws the owner race's colonist figure (frame 0 of sprite group 86 + race) once per first count and frame 13 once per second count, each one figure width right of the last.

## How it is used

The territory rows (0x4588c1) pass the happy and unhappy colonists; the building rows (0x4589f5) pass the workers of the building and 0. The row's picture and text are drawn before the call, so the moved rectangle affects only the figures.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x45866a-0x45866f
i32 owner = argument 2     # player slot, -1 for none            ; 0x458670
ptr draw_item = argument 1     # Windows draw-item record: + 0x1c left, + 0x20 top of the item rectangle ; 0x458673
i32[draw_item + 0x1c] left = i32[draw_item + 0x1c] + 40     # the caller's record itself is changed ; 0x458676
i32[draw_item + 0x20] top = i32[draw_item + 0x20] + 12           ; 0x45867a
if owner != -1                                                   ; 0x45867e-0x458681
    i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player records + 2 ; 0x458683-0x458689
    ptr figure = u32[0x479878 + race * 12]     # frame list of sprite group 86 + race: its frame record 0, the happy colonist or the worker ; 0x458691-0x458694
    i32 drawn = 0                                                ; 0x45869b
    while drawn < argument 3 (signed)     # tested before the first pass and again at the end of each pass ; 0x45869d-0x4586a0, 0x4586c1-0x4586c4
        # state -1: no row background is painted; text 0: none; the frame record's own width (+ 4) and height (+ 6); the text format 0x40 is not used without a text
        PanelPictureListItemDrawOnDeviceContext 0x43a978(draw_item, -1, figure, 0, sx16(i16[figure + 0x4]), sx16(i16[figure + 0x6]), 0x40) ; 0x4586a2-0x4586b4
        i32[draw_item + 0x1c] left = i32[draw_item + 0x1c] + sx16(i16[figure + 0x4])     # one figure width to the right ; 0x4586b9-0x4586bd
        drawn = drawn + 1                                        ; 0x4586c0
    end
    figure = figure + 0xd0     # 13 records of 16 bytes on: frame 13 of the list, the unhappy colonist ; 0x4586c6
    drawn = 0                                                    ; 0x4586cc
    while drawn < argument 4 (signed)     # tested before the first pass and again at the end of each pass ; 0x4586ce-0x4586d1, 0x4586f2-0x4586f5
        PanelPictureListItemDrawOnDeviceContext 0x43a978(draw_item, -1, figure, 0, sx16(i16[figure + 0x4]), sx16(i16[figure + 0x6]), 0x40) ; 0x4586d3-0x4586e5
        i32[draw_item + 0x1c] left = i32[draw_item + 0x1c] + sx16(i16[figure + 0x4]) ; 0x4586ea-0x4586ee
        drawn = drawn + 1                                        ; 0x4586f1
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x4586f7-0x4586fb
```
