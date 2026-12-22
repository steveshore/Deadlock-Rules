# 0x439fda PanelFrameDrawInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439fda |
| Name | PanelFrameDrawInClipBox |
| Range | 0x439fda-0x43a1b8 478 sha256:3ce4a94e0e3fa06f31c9f7c414c8bb670f90924d0d41110ac6df1e5ac35df2f3 |
| System | 13 |
| File | 13_interface/0x439fda_PanelFrameDrawInClipBox.md |
| Status | written |
| Build order | 2 |
| Tracker | 1244 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (box left); y:i32@[ebp+0xc] (box top); width:i32@[ebp+0x10]; height:i32@[ebp+0x14]; inside:i32@[ebp+0x18] (not 0: frame inside the box, raised look; 0: frame outside the box, sunken look) |
| Returns | none |
| Reads | none |
| Writes | none (the pixels of the current surface are drawn by the callees) |
| Random | none |
| Calls | 0x43a1b8 BoxOutlineDrawInClipBox; 0x43a36f BoxLineHorizontalDrawInClipBox; 0x43a3ca BoxLineVerticalDrawInClipBox |
| Called by | 0x424d2f MapAreaLayoutForCurrentView; 0x44bf9e ToolbarLayoutAndDraw |
| Data | none |
| Tests |  |

## What it does

Draws a framed panel on the current surface, cut to the drawing clip box: a one-pixel outline in palette 0 and two one-pixel rings in the grays 0xC2, 0xC5, 0xC9 and 0xCB. The frame lies inside the box and looks raised when the last argument is not 0; it lies outside the box and looks sunken when it is 0.

## How it is used

Used for the main window's background and the toolbar band (inside 1) and round the framed parts of the stats bar (inside 0).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x439fda-0x439fdf
i32 width = argument 3                                       ; 0x439fe0
i32 y = argument 2                                           ; 0x439fe3
i32 x = argument 1                                           ; 0x439fe6
# argument 4 is the height
# the line routines take x, y, length, palette color; the grays: 0xc2 = 206 (lightest), 0xc5 = 173, 0xc9 = 132, 0xcb = 99 (darkest)
if argument 5 inside != 0     # frame inside the box, raised look ; 0x439fe9-0x439fed
    BoxOutlineDrawInClipBox 0x43a1b8(x, y, width, height, 0, 0)     # color 0, mode 0: plain outline in palette 0, the box's own edge ; 0x439ff3-0x439ffd
    BoxLineHorizontalDrawInClipBox 0x43a36f(x + 1, y + 1, width - 2, 0xc5)     # outer ring, top ; 0x43a002-0x43a013
    BoxLineVerticalDrawInClipBox 0x43a3ca(x + 1, y + 1, height - 2, 0xc5)     # outer ring, left ; 0x43a018-0x43a02c
    BoxLineHorizontalDrawInClipBox 0x43a36f(x + 2, y + height - 2, width - 3, 0xcb)     # outer ring, bottom ; 0x43a031-0x43a047
    BoxLineVerticalDrawInClipBox 0x43a3ca(x + width - 2, y + 2, height - 3, 0xcb)     # outer ring, right ; 0x43a04c-0x43a061
    BoxLineHorizontalDrawInClipBox 0x43a36f(x + 2, y + 2, width - 4, 0xc2)     # inner ring, top ; 0x43a066-0x43a077
    BoxLineVerticalDrawInClipBox 0x43a3ca(x + 2, y + 2, height - 4, 0xc2)     # inner ring, left ; 0x43a07c-0x43a090
    BoxLineHorizontalDrawInClipBox 0x43a36f(x + 3, y + height - 3, width - 5, 0xc9)     # inner ring, bottom ; 0x43a095-0x43a0ab
    BoxLineVerticalDrawInClipBox 0x43a3ca(x + width - 3, y + 3, height - 5, 0xc9)     # inner ring, right; then jumps to the frame exit ; 0x43a0b0-0x43a0ca
else
    # frame outside the box, sunken look
    BoxOutlineDrawInClipBox 0x43a1b8(x - 1, y - 1, width + 2, height + 2, 0, 0)     # outline in palette 0, one pixel outside the box ; 0x43a0cf-0x43a0e6
    BoxLineHorizontalDrawInClipBox 0x43a36f(x - 2, y - 2, width + 4, 0xcb)     # inner ring, top ; 0x43a0eb-0x43a0fc
    BoxLineVerticalDrawInClipBox 0x43a3ca(x - 2, y - 2, height + 4, 0xcb)     # inner ring, left ; 0x43a101-0x43a115
    BoxLineHorizontalDrawInClipBox 0x43a36f(x - 1, y + height + 1, width + 3, 0xc5)     # inner ring, bottom ; 0x43a11a-0x43a12e
    BoxLineVerticalDrawInClipBox 0x43a3ca(x + width + 1, y - 1, height + 3, 0xc5)     # inner ring, right ; 0x43a133-0x43a148
    BoxLineHorizontalDrawInClipBox 0x43a36f(x - 3, y - 3, width + 6, 0xc9)     # outer ring, top ; 0x43a14d-0x43a15e
    BoxLineVerticalDrawInClipBox 0x43a3ca(x - 3, y - 3, height + 6, 0xc9)     # outer ring, left ; 0x43a163-0x43a177
    BoxLineHorizontalDrawInClipBox 0x43a36f(x - 2, y + height + 2, width + 5, 0xc2)     # outer ring, bottom ; 0x43a17c-0x43a192
    BoxLineVerticalDrawInClipBox 0x43a3ca(x + width + 2, y - 2, height + 5, 0xc2)     # outer ring, right ; 0x43a197-0x43a1ac
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x14           ; 0x43a1b1-0x43a1b5
```
