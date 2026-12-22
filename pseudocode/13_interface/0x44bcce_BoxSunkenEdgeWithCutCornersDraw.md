# 0x44bcce BoxSunkenEdgeWithCutCornersDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44bcce |
| Name | BoxSunkenEdgeWithCutCornersDraw |
| Range | 0x44bcce-0x44bde4 278 sha256:f084362fd06d5489c22c3204d051b2a0a2eebf4f6c53ba01bd00adcd6a846812 |
| System | 13 |
| File | 13_interface/0x44bcce_BoxSunkenEdgeWithCutCornersDraw.md |
| Status | written |
| Build order | 1 |
| Tracker | 1666 |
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

Draws a one-pixel sunken edge round a box with its corners cut by 3 pixels: top and left edges in palette 0, bottom and right edges in palette 255, and short steps in each corner. It calls the plain line routines, so it is not cut to the drawing clip box.

## How it is used

The toolbar layout 0x44bf9e draws the box of each readout (treasury, turn number) with it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44bcce-0x44bcd3
i32 width = argument 3                                           ; 0x44bcd4
i32 y = argument 2                                               ; 0x44bcd7
i32 x = argument 1                                               ; 0x44bcda
i32 height = argument 4     # read from its argument slot at each use ; 0x44bcf6, 0x44bd08, 0x44bd1e, 0x44bd80, 0x44bd99, 0x44bdb2
// each call: x, y, length, palette index (0 dark, 255 light)
// the four edges, 3 pixels short at both ends
BoxLineHorizontalDraw 0x454bdc(x + 3, y, width - 6, 0)     # top edge ; 0x44bcdd-0x44bce8
BoxLineHorizontalDraw 0x454bdc(x + 3, y + height - 1, width - 6, 255)     # bottom edge ; 0x44bced-0x44bd01
BoxLineVerticalDraw 0x454e8d(x, y + 3, height - 6, 0)     # left edge ; 0x44bd06-0x44bd14
BoxLineVerticalDraw 0x454e8d(x + width - 1, y + 3, height - 6, 255)     # right edge ; 0x44bd19-0x44bd2e
// the corner steps
BoxLineHorizontalDraw 0x454bdc(x + 1, y + 1, 2, 0)     # top left ; 0x44bd33-0x44bd3f
BoxLineHorizontalDraw 0x454bdc(x + 1, y + 2, 1, 0)     # top left ; 0x44bd44-0x44bd50
BoxLineHorizontalDraw 0x454bdc(x + width - 3, y + 1, 2, 0)     # top right ; 0x44bd55-0x44bd62
BoxLineHorizontalDraw 0x454bdc(x + width - 2, y + 2, 1, 255)     # top right ; 0x44bd67-0x44bd77
BoxLineHorizontalDraw 0x454bdc(x + 1, y + height - 3, 1, 0)     # bottom left ; 0x44bd7c-0x44bd8d
BoxLineHorizontalDraw 0x454bdc(x + 1, y + height - 2, 2, 255)     # bottom left ; 0x44bd92-0x44bda6
BoxLineHorizontalDraw 0x454bdc(x + width - 2, y + height - 3, 1, 255)     # bottom right ; 0x44bdab-0x44bdc0
BoxLineHorizontalDraw 0x454bdc(x + width - 3, y + height - 2, 2, 255)     # bottom right ; 0x44bdc5-0x44bdd8
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x44bddd-0x44bde1
```
