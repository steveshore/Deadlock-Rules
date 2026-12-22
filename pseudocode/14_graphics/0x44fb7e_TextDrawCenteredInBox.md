# 0x44fb7e TextDrawCenteredInBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44fb7e |
| Name | TextDrawCenteredInBox |
| Range | 0x44fb7e-0x44fbc1 67 sha256:a0916ff73aa9156de55e9c3b7f1af33897621a296cc75a965e27314c4154d62c |
| System | 14 |
| File | 14_graphics/0x44fb7e_TextDrawCenteredInBox.md |
| Status | written |
| Build order | 3 |
| Tracker | 1770 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x18; x:i32@[ebp+8] (left edge of the box); y:i32@[ebp+0xc] (top edge of the box); box_width:i32@[ebp+0x10] (width in pixels; 0 draws from x, not centered across); box_height:i32@[ebp+0x14] (height in pixels; 0 draws from y, not centered down); text:ptr@[ebp+0x18] (text ended by a 0 byte); color:u8@[ebp+0x1c] (palette entry for the glyphs' 0xff pixels, passed on as 32 bits) |
| Returns | none |
| Reads | none (the text and the selected font are read by the callees) |
| Writes | none |
| Random | none |
| Calls | 0x44f947 TextHorizontalCenteringOffset; 0x44f95f TextVerticalCenteringOffset; 0x44faf7 TextDraw |
| Called by | 0x4247b3 StatsBarProductionDraw; 0x431a70 WorldMapViewStockpilesDraw; 0x431c08 WorldMapViewTerritoryNameDraw; 0x43c940 StillPictureWindowMake; 0x44a0a7 SettlementViewBuildingDraw; 0x44bf9e ToolbarLayoutAndDraw |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Draws a text in the selected font centered in a box: x moves right by TextHorizontalCenteringOffset 0x44f947 (box width - widest line, halved by a signed shift) when the box width is not 0, y moves down by TextVerticalCenteringOffset 0x44f95f (box height - text height, halved likewise) when the box height is not 0, then TextDraw 0x44faf7 draws it in the given color.

## How it is used

The still picture window 0x43c940 passes width 0, so its text is centered only up and down; the territory names (0x431c08, a 128 x 32 box), the readouts (0x44bf9e) and the flat building labels (0x44a0a7, the frame box) center on both axes.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x44fb7e-0x44fb83
ptr text = argument 5                                            ; 0x44fb84
i32 y = argument 2                                               ; 0x44fb87
i32 x = argument 1                                               ; 0x44fb8a
if argument 3 box_width != 0     # 0 leaves x as the left edge   ; 0x44fb8d-0x44fb91
    x = x + TextHorizontalCenteringOffset 0x44f947(box_width, text)     # (box width - widest line) shifted right 1, signed ; 0x44fb93-0x44fb9c
end
if argument 4 box_height != 0     # 0 leaves y as the top edge   ; 0x44fb9e-0x44fba2
    y = y + TextVerticalCenteringOffset 0x44f95f(box_height, text)     # (box height - text height) shifted right 1, signed ; 0x44fba4-0x44fbad
end
TextDraw 0x44faf7(x, y, text, argument 6 color)                  ; 0x44fbaf-0x44fbb5
frame pop edi, esi, ebx; pop ebp; ret 0x18                       ; 0x44fbba-0x44fbbe
```
