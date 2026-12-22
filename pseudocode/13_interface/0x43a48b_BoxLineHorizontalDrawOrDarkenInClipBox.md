# 0x43a48b BoxLineHorizontalDrawOrDarkenInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a48b |
| Name | BoxLineHorizontalDrawOrDarkenInClipBox |
| Range | 0x43a48b-0x43a4f8 109 sha256:709eff968284911fadfc7187bdcd7cb76db846954867e6dcf168c71fce0d55a2 |
| System | 13 |
| File | 13_interface/0x43a48b_BoxLineHorizontalDrawOrDarkenInClipBox.md |
| Status | written |
| Build order | 1 |
| Tracker | 1250 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (start column); y:i32@[ebp+0xc] (row); length:i32@[ebp+0x10] (pixels); color:i32@[ebp+0x14] (palette index, or -1 to darken by two shades) |
| Returns | none |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (first column outside); 0x4dcea8:i32 drawing clip box bottom (first row outside) |
| Writes | none (the current surface's pixels, through the line routines) |
| Random | none |
| Calls | 0x454bdc BoxLineHorizontalDraw; 0x454c4d BoxLineHorizontalDarkenTwoShades |
| Called by | 0x431484 WorldMapViewTopDownCellBordersDraw; 0x44b434 WorldMapViewSatelliteTerritoryBordersDraw |
| Data | none |
| Tests |  |

## What it does

Cuts a horizontal line to the drawing clip box as 0x43a36f does, then draws it in the palette color, or darkens its pixels by two shades when the color is -1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x43a48b-0x43a48f
i32 color = argument 4     # palette index, or -1 to darken  ; 0x43a490
i32 length = argument 3                                      ; 0x43a493
i32 y = argument 2                                           ; 0x43a496
i32 x = argument 1                                           ; 0x43a499
if y >= i32[0x4dcea0] (signed) and y < i32[0x4dcea8] (signed)     # 0x4dcea0 drawing clip box top, 0x4dcea8 bottom (first row outside); else nothing is drawn ; 0x43a49c-0x43a4aa
    if x < i32[0x4dce9c] (signed)     # 0x4dce9c drawing clip box left: cut the start ; 0x43a4ac-0x43a4b2
        length = length - (i32[0x4dce9c] - x)                ; 0x43a4b4-0x43a4bc
        x = i32[0x4dce9c]                                    ; 0x43a4be
    end
    if length + x > i32[0x4dcea4] (signed)     # 0x4dcea4 drawing clip box right (first column outside): cut the end ; 0x43a4c3-0x43a4cc
        length = i32[0x4dcea4] - x                           ; 0x43a4ce-0x43a4d4
    end
    if length > 0 (signed)                                   ; 0x43a4d6-0x43a4d8
        if color != -1                                       ; 0x43a4da-0x43a4dd
            BoxLineHorizontalDraw 0x454bdc(x, y, length, color)     # then past the else branch ; 0x43a4df-0x43a4e8
        else
            BoxLineHorizontalDarkenTwoShades 0x454c4d(x, y, length) ; 0x43a4ea-0x43a4ed
        end
    end
end
frame pop esi; pop ebx; pop ebp; ret 0x10                    ; 0x43a4f2-0x43a4f5
```
