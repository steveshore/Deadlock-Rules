# 0x43a3ca BoxLineVerticalDrawInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a3ca |
| Name | BoxLineVerticalDrawInClipBox |
| Range | 0x43a3ca-0x43a425 91 sha256:f7892f71d3d4e31a92d57652e1e80585229b200cbd1f567c04504961fe2a74b8 |
| System | 13 |
| File | 13_interface/0x43a3ca_BoxLineVerticalDrawInClipBox.md |
| Status | written |
| Build order | 1 |
| Tracker | 1247 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (column); y:i32@[ebp+0xc] (start row); length:i32@[ebp+0x10] (pixels); color:u32@[ebp+0x14] (palette index) |
| Returns | none |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (first column outside); 0x4dcea8:i32 drawing clip box bottom (first row outside) |
| Writes | none (the current surface's pixels, through the line routine) |
| Random | none |
| Calls | 0x454e8d BoxLineVerticalDraw |
| Called by | 0x439fda PanelFrameDrawInClipBox |
| Data | none |
| Tests |  |

## What it does

Draws a vertical line downward in a palette color, cut to the drawing clip box; nothing is drawn when its column lies outside or no length is left.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x43a3ca-0x43a3cd
i32 length = argument 3                                      ; 0x43a3ce
i32 y = argument 2                                           ; 0x43a3d1
i32 x = argument 1                                           ; 0x43a3d4
if x >= i32[0x4dce9c] (signed) and x < i32[0x4dcea4] (signed)     # 0x4dce9c drawing clip box left, 0x4dcea4 right (first column outside); else nothing is drawn ; 0x43a3d7-0x43a3e5
    if y < i32[0x4dcea0] (signed)     # 0x4dcea0 drawing clip box top: cut the start ; 0x43a3e7-0x43a3ed
        length = length - (i32[0x4dcea0] - y)                ; 0x43a3ef-0x43a3f7
        y = i32[0x4dcea0]                                    ; 0x43a3f9
    end
    if length + y > i32[0x4dcea8] (signed)     # 0x4dcea8 drawing clip box bottom (first row outside): cut the end ; 0x43a3fe-0x43a407
        length = i32[0x4dcea8] - y                           ; 0x43a409-0x43a40f
    end
    if length > 0 (signed)                                   ; 0x43a411-0x43a413
        BoxLineVerticalDraw 0x454e8d(x, y, length, argument 4)     # argument 4 color, a palette index ; 0x43a415-0x43a41b
    end
end
frame pop ebx; pop ebp; ret 0x10                             ; 0x43a420-0x43a422
```
