# 0x431484 WorldMapViewTopDownCellBordersDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x431484 |
| Name | WorldMapViewTopDownCellBordersDraw |
| Range | 0x431484-0x43159b 279 sha256:78fc1ede16e7dc3c7ccbe48db920dde4bee92d96f5da0c6e4c7ea2a8dc23d2d9 |
| System | 13 |
| File | 13_interface/0x431484_WorldMapViewTopDownCellBordersDraw.md |
| Status | written |
| Build order | 2 |
| Tracker | 1063 |
| Rules | UI U4.2 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (left column of the cell in the window); y:i32@[ebp+0xc] (top row); territory:ptr@[ebp+0x10] (the cell's territory record); edges:i32@[ebp+0x14] (world cell byte + 4, sign-extended: 1 top, 2 left, 4 bottom, 8 right, corners 0x10 top left, 0x20 top right, 0x40 bottom left, 0x80 bottom right) |
| Returns | none |
| Reads | 0x47faf8:u32 Change Borders setting (0 to 2); territory + 0x1c (u8 flags: 1 selected, 2 marked in a picker), + 0x21 (u8 terrain, 0 ocean) |
| Writes | none |
| Random | none |
| Calls | 0x43a4f8 BoxLineVerticalDrawOrDarkenInClipBox; 0x43a48b BoxLineHorizontalDrawOrDarkenInClipBox |
| Called by | 0x431c82 WorldMapViewTopDownDraw |
| Data | none |
| Tests |  |

## What it does

Draws the border lines of one 32 x 32 cell of the top-down world map from its edge byte: full edges and one-pixel corner dots, in palette color 255 for the selected territory, 11 for one marked in a picker, 64 for ocean, else black (Change Borders 2) or two shades darker than the picture (Change Borders 1). At Change Borders 0 only the selected territory's border is drawn.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x431484-0x431489
i32 edges = argument 4     # the cell's edge byte: 1 top, 2 left, 4 bottom, 8 right; corners 0x10 top left, 0x20 top right, 0x40 bottom left, 0x80 bottom right ; 0x43148a
ptr territory = argument 3                                       ; 0x43148d
i32 x = argument 1     # the cell's left column; y (argument 2) is its top row ; 0x431490
if (u8[territory + 0x1c] & 1) != 0     # the selected territory  ; 0x431493-0x431497
    i32 color = 0xff     # palette color 255                     ; 0x431499-0x43149e
else if (u8[territory + 0x1c] & 2) != 0     # marked in a picker ; 0x4314a0-0x4314a4
    color = 0xb     # palette color 11                           ; 0x4314a6-0x4314ab
else if u8[territory + 0x21] == 0     # terrain 0: ocean         ; 0x4314ad-0x4314b1
    color = 0x40     # palette color 64                          ; 0x4314b3-0x4314b8
else if u32[0x47faf8] border_setting == 2                        ; 0x4314ba-0x4314c1
    color = 0     # palette color 0, black                       ; 0x4314c3-0x4314c5
else
    color = -1     # not a color: the line routines make each pixel two shades darker (a pixel at shade 0 or 1 stays) ; 0x4314c7
end
if u32[0x47faf8] border_setting == 0 and color != 0xff, return     # Change Borders 0: only the selected territory's borders are drawn ; 0x4314ca-0x4314d9
# a pixel shared by two of the lines or dots below is drawn by each, so with color -1 it is darkened each time
if (edges & 2) != 0     # left                                   ; 0x4314df-0x4314e5
    BoxLineVerticalDrawOrDarkenInClipBox 0x43a4f8(x, argument 2, 32, color) ; 0x4314e7-0x4314ee
end
if (edges & 8) != 0     # right                                  ; 0x4314f3-0x4314f9
    BoxLineVerticalDrawOrDarkenInClipBox 0x43a4f8(x + 31, argument 2, 32, color) ; 0x4314fb-0x431505
end
if (edges & 1) != 0     # top                                    ; 0x43150a-0x431510
    BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(x, argument 2, 32, color) ; 0x431512-0x431519
end
if (edges & 4) != 0     # bottom                                 ; 0x43151e-0x431524
    BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(x, argument 2 + 31, 32, color) ; 0x431526-0x431531
end
if (edges & 0x10) != 0     # top left corner, one pixel          ; 0x431536-0x43153c
    BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(x, argument 2, 1, color) ; 0x43153e-0x431545
end
if (edges & 0x20) != 0     # top right corner                    ; 0x43154a-0x431550
    BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(x + 31, argument 2, 1, color) ; 0x431552-0x43155c
end
if (edges & 0x40) != 0     # bottom left corner                  ; 0x431561-0x431567
    BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(x, argument 2 + 31, 1, color) ; 0x431569-0x431574
end
if (edges & 0x80) != 0     # bottom right corner                 ; 0x431579-0x43157f
    BoxLineHorizontalDrawOrDarkenInClipBox 0x43a48b(x + 31, argument 2 + 31, 1, color) ; 0x431581-0x43158f
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x431594-0x431598
```
