# 0x430992 PointerPictureMoveToPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430992 |
| Name | PointerPictureMoveToPoint |
| Range | 0x430992-0x430a1d 139 sha256:95fe7e4001aa72a1c06449d1e747d9c259d8ace4aefeb76d3fd544dd10bbea99 |
| System | 13 |
| File | 13_interface/0x430992_PointerPictureMoveToPoint.md |
| Status | written |
| Build order | 4 |
| Tracker | 1040 |
| Rules | UI U3.3 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (pointer column in the map-area window); y:i32@[ebp+0xc] (pointer row) |
| Returns | i32@eax 1 when a picture is on the pointer and was moved, 0 when there is none |
| Reads | 0x4d1e20:address of the pointer picture record, 40 bytes; 0x4d1e28:ptr record + 8 picture; 0x4d1e2c:i32 record + 0xc left; 0x4d1e30:i32 record + 0x10 top; 0x4d1e34:i32 record + 0x14 width; 0x4d1e38:i32 record + 0x18 height; 0x4d1e3c:u32 record + 0x1c anchor (0 centered on the point, 1 bottom 25 pixels below it, 2 bottom 50 pixels below it) |
| Writes | 0x4d1e2c:i32 record + 0xc left; 0x4d1e30:i32 record + 0x10 top |
| Random | none |
| Calls | 0x430728 PointerPictureBackgroundRestore; 0x430824 PointerPictureBackgroundSave; 0x430860 PointerPictureDraw |
| Called by | 0x425b38 MapAreaPointerMove |
| Data | none |
| Tests |  |

## What it does

Moves the picture on the pointer to the point (x, y): puts back what lay under it, places it at x - width / 2 and, by its anchor, at y - height / 2 (0), y - (height - 25) (1) or y - (height - 50) (2), then saves what lies under the new place and draws it, returning 1. With no picture it does nothing and returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x430992-0x430995
ptr record = 0x4d1e20     # the pointer picture record (40 bytes); x = argument 1, y = argument 2 (the pointer in the map-area window) ; 0x430996
if ptr[record + 8] picture != 0                                  ; 0x43099b-0x43099f
    PointerPictureBackgroundRestore 0x430728()     # puts back what lay under the old place ; 0x4309a1
    i32[record + 0xc] left = argument 1 - i32[record + 0x14] / 2     # x less half the width (signed, rounds toward zero) ; 0x4309a6-0x4309b5
    u32 anchor = u32[record + 0x1c]     # 0, 1 or 2; any other value keeps the old top ; 0x4309b8
    if anchor == 0     # sub 1 borrows                           ; 0x4309bb-0x4309be
        i32[record + 0x10] top = argument 2 - i32[record + 0x18] / 2     # centered: y less half the height (signed, rounds toward zero) ; 0x4309c7-0x4309d9
    else if anchor == 1                                          ; 0x4309c0
        i32[record + 0x10] top = argument 2 - (i32[record + 0x18] - 25)     # the picture's bottom edge 25 pixels below the point ; 0x4309db-0x4309e9
    else if anchor == 2                                          ; 0x4309c2-0x4309c5
        i32[record + 0x10] top = argument 2 - (i32[record + 0x18] - 50)     # the picture's bottom edge 50 pixels below the point ; 0x4309eb-0x4309f6
    end
    PointerPictureBackgroundSave 0x430824(i32[record + 0xc], i32[record + 0x10]) ; 0x4309f9-0x4309ff
    PointerPictureDraw 0x430860(i32[record + 0xc], i32[record + 0x10]) ; 0x430a04-0x430a0a
    return 1                                                     ; 0x430a0f-0x430a14
end
return 0     # no picture on the pointer                         ; 0x430a16
frame pop ebx; pop ebp; ret 8                                    ; 0x430a18-0x430a1a
```
