# 0x43a36f BoxLineHorizontalDrawInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a36f |
| Name | BoxLineHorizontalDrawInClipBox |
| Range | 0x43a36f-0x43a3ca 91 sha256:d861afadbfe3c0436a33d05393bdd07c32604499ee7dbd167ef9b5ee498b6925 |
| System | 13 |
| File | 13_interface/0x43a36f_BoxLineHorizontalDrawInClipBox.md |
| Status | written |
| Build order | 1 |
| Tracker | 1246 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (start column); y:i32@[ebp+0xc] (row); length:i32@[ebp+0x10] (pixels); color:u32@[ebp+0x14] (palette index) |
| Returns | none |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (first column outside); 0x4dcea8:i32 drawing clip box bottom (first row outside) |
| Writes | none (the current surface's pixels, through the line routine) |
| Random | none |
| Calls | 0x454bdc BoxLineHorizontalDraw |
| Called by | 0x439fda PanelFrameDrawInClipBox |
| Data | none |
| Tests |  |

## What it does

Draws a horizontal line in a palette color, cut to the drawing clip box; nothing is drawn when its row lies outside or no length is left.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x43a36f-0x43a372
i32 length = argument 3                                      ; 0x43a373
i32 y = argument 2                                           ; 0x43a376
i32 x = argument 1                                           ; 0x43a379
if y >= i32[0x4dcea0] (signed) and y < i32[0x4dcea8] (signed)     # 0x4dcea0 drawing clip box top, 0x4dcea8 bottom (first row outside); else nothing is drawn ; 0x43a37c-0x43a38a
    if x < i32[0x4dce9c] (signed)     # 0x4dce9c drawing clip box left: cut the start ; 0x43a38c-0x43a392
        length = length - (i32[0x4dce9c] - x)                ; 0x43a394-0x43a39c
        x = i32[0x4dce9c]                                    ; 0x43a39e
    end
    if length + x > i32[0x4dcea4] (signed)     # 0x4dcea4 drawing clip box right (first column outside): cut the end ; 0x43a3a3-0x43a3ac
        length = i32[0x4dcea4] - x                           ; 0x43a3ae-0x43a3b4
    end
    if length > 0 (signed)                                   ; 0x43a3b6-0x43a3b8
        BoxLineHorizontalDraw 0x454bdc(x, y, length, argument 4)     # argument 4 color, a palette index ; 0x43a3ba-0x43a3c0
    end
end
frame pop ebx; pop ebp; ret 0x10                             ; 0x43a3c5-0x43a3c7
```
