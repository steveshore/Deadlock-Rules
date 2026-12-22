# 0x44fbc1 TextDrawRightAligned
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44fbc1 |
| Name | TextDrawRightAligned |
| Range | 0x44fbc1-0x44fbea 41 sha256:e1ee563582c732fe1cf3571f3ba2af0fe4dbfa69cbbf5337d5af640766b37c9e |
| System | 14 |
| File | 14_graphics/0x44fbc1_TextDrawRightAligned.md |
| Status | written |
| Build order | 3 |
| Tracker | 1771 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (left edge of the field); y:i32@[ebp+0xc] (top edge of the text); field_width:i32@[ebp+0x10] (width in pixels of the field the text ends at the right of); text:ptr@[ebp+0x14] (text ended by a 0 byte); color:u8@[ebp+0x18] (palette entry for the glyphs' 0xff pixels, passed on as 32 bits) |
| Returns | none |
| Reads | none (the text and the selected font are read by the callees) |
| Writes | none |
| Random | none |
| Calls | 0x44f931 TextRightAlignmentOffset; 0x44faf7 TextDraw |
| Called by | 0x430cc3 UnitIconSelectedMovePointsDraw; 0x43161d WorldMapViewTopDownSettlementMarkerDraw; 0x432b3a WorldMapViewIsometricSettlementMarkerDraw; 0x44a387 SettlementViewCaptionDraw |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Draws a text in the selected font so that its widest line ends at the right edge of a field: TextDraw 0x44faf7 at x + TextRightAlignmentOffset 0x44f931 (field width - widest line width; a text wider than the field starts left of x), y unchanged, in the given color.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi                      ; 0x44fbc1-0x44fbc5
ptr text = argument 4                                            ; 0x44fbc6
i32 x = argument 1                                               ; 0x44fbc9
x = x + TextRightAlignmentOffset 0x44f931(argument 3 field_width, text)     # field width - widest line width; wraps ; 0x44fbcc-0x44fbd5
TextDraw 0x44faf7(x, argument 2 y, text, argument 5 color)       ; 0x44fbd7-0x44fbdf
frame pop esi, ebx; pop ebp; ret 0x14                            ; 0x44fbe4-0x44fbe7
```
