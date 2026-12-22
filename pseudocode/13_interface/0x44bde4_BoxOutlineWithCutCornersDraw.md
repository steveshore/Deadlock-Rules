# 0x44bde4 BoxOutlineWithCutCornersDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44bde4 |
| Name | BoxOutlineWithCutCornersDraw |
| Range | 0x44bde4-0x44be48 100 sha256:95f2283eb1b0cf1f942b30723d4d430d6eb5c8c24b306e867051d47877c1ac17 |
| System | 13 |
| File | 13_interface/0x44bde4_BoxOutlineWithCutCornersDraw.md |
| Status | written |
| Build order | 1 |
| Tracker | 1667 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (box left); y:i32@[ebp+0xc] (box top); width:i32@[ebp+0x10]; height:i32@[ebp+0x14] |
| Returns | none |
| Reads | none |
| Writes | none (pixels of the current surface through the line routines) |
| Random | none |
| Calls | 0x454bdc BoxLineHorizontalDraw; 0x454e8d BoxLineVerticalDraw |
| Called by | 0x44bf9e ToolbarLayoutAndDraw |
| Data | none |
| Tests |  |

## What it does

Draws a one-pixel outline in palette 0 round a box, leaving out its four corner pixels. It calls the plain line routines, so it is not cut to the drawing clip box.

## How it is used

The toolbar layout 0x44bf9e draws each button's outline with it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44bde4-0x44bde9
i32 width = argument 3                                           ; 0x44bdea
i32 y = argument 2                                               ; 0x44bded
i32 x = argument 1                                               ; 0x44bdf0
i32 height = argument 4     # read from its argument slot at each use ; 0x44be09, 0x44be1b, 0x44be2e
// each call: x, y, length, palette index 0; the four corner pixels are left out
BoxLineHorizontalDraw 0x454bdc(x + 1, y, width - 2, 0)     # top edge ; 0x44bdf3-0x44bdfe
BoxLineHorizontalDraw 0x454bdc(x + 1, y + height - 1, width - 2, 0)     # bottom edge ; 0x44be03-0x44be14
BoxLineVerticalDraw 0x454e8d(x, y + 1, height - 2, 0)     # left edge ; 0x44be19-0x44be27
BoxLineVerticalDraw 0x454e8d(x + width - 1, y + 1, height - 2, 0)     # right edge ; 0x44be2c-0x44be3c
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x44be41-0x44be45
```
