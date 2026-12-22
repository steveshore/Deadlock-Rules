# 0x43a4f8 BoxLineVerticalDrawOrDarkenInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a4f8 |
| Name | BoxLineVerticalDrawOrDarkenInClipBox |
| Range | 0x43a4f8-0x43a565 109 sha256:8ecbb5a518cc84c6b29663f7b2fad075960714f5c393b2bf2be8745e1b3340e6 |
| System | 13 |
| File | 13_interface/0x43a4f8_BoxLineVerticalDrawOrDarkenInClipBox.md |
| Status | written |
| Build order | 1 |
| Tracker | 1251 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (column); y:i32@[ebp+0xc] (start row); length:i32@[ebp+0x10] (pixels); color:i32@[ebp+0x14] (palette index, or -1 to darken by two shades) |
| Returns | none |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (first column outside); 0x4dcea8:i32 drawing clip box bottom (first row outside) |
| Writes | none (the current surface's pixels, through the line routines) |
| Random | none |
| Calls | 0x454e8d BoxLineVerticalDraw; 0x454c89 BoxLineVerticalDarkenTwoShades |
| Called by | 0x431484 WorldMapViewTopDownCellBordersDraw; 0x44b434 WorldMapViewSatelliteTerritoryBordersDraw |
| Data | none |
| Tests |  |

## What it does

Cuts a vertical line to the drawing clip box as 0x43a3ca does, then draws it in the palette color, or darkens its pixels by two shades when the color is -1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x43a4f8-0x43a4fc
i32 color = argument 4     # palette index, or -1 to darken  ; 0x43a4fd
i32 length = argument 3                                      ; 0x43a500
i32 y = argument 2                                           ; 0x43a503
i32 x = argument 1                                           ; 0x43a506
if x >= i32[0x4dce9c] (signed) and x < i32[0x4dcea4] (signed)     # 0x4dce9c drawing clip box left, 0x4dcea4 right (first column outside); else nothing is drawn ; 0x43a509-0x43a517
    if y < i32[0x4dcea0] (signed)     # 0x4dcea0 drawing clip box top: cut the start ; 0x43a519-0x43a51f
        length = length - (i32[0x4dcea0] - y)                ; 0x43a521-0x43a529
        y = i32[0x4dcea0]                                    ; 0x43a52b
    end
    if length + y > i32[0x4dcea8] (signed)     # 0x4dcea8 drawing clip box bottom (first row outside): cut the end ; 0x43a530-0x43a539
        length = i32[0x4dcea8] - y                           ; 0x43a53b-0x43a541
    end
    if length > 0 (signed)                                   ; 0x43a543-0x43a545
        if color != -1                                       ; 0x43a547-0x43a54a
            BoxLineVerticalDraw 0x454e8d(x, y, length, color)     # then past the else branch ; 0x43a54c-0x43a555
        else
            BoxLineVerticalDarkenTwoShades 0x454c89(x, y, length) ; 0x43a557-0x43a55a
        end
    end
end
frame pop esi; pop ebx; pop ebp; ret 0x10                    ; 0x43a55f-0x43a562
```
