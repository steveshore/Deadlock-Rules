# 0x44f947 TextHorizontalCenteringOffset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f947 |
| Name | TextHorizontalCenteringOffset |
| Range | 0x44f947-0x44f95f 24 sha256:54a8ebd99aa12f17d01a9d3c643b904a4d1260ca935e0ed3ee0a1a5ee741708b |
| System | 14 |
| File | 14_graphics/0x44f947_TextHorizontalCenteringOffset.md |
| Status | written |
| Build order | 1 |
| Tracker | 1765 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 8; box_width:i32@[ebp+8] (width in pixels of the box the text is centered in); text:ptr@[ebp+0xc] (text ended by a 0 byte) |
| Returns | i32@eax (box width - width of the text's widest line) shifted right 1, signed (rounds toward minus infinity) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x44f898 TextWidestLineWidth |
| Called by | 0x44fb7e TextDrawCenteredInBox; 0x4536db VideoCaptionDraw |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Gives the x offset that centers a text in a box: (box width - the text's widest line width in the selected font, 0x44f898) halved by a signed shift, which rounds toward minus infinity (an odd negative difference goes one further left).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f947-0x44f948
i32 text_width = TextWidestLineWidth 0x44f898(argument 2 text)     # in the selected font ; 0x44f94a-0x44f94d
return (argument 1 box_width - text_width) >> 1     # in eax; the width is pushed and popped through the stack; shift right signed, rounds toward minus infinity ; 0x44f952-0x44f959
frame pop ebp; ret 8                                             ; 0x44f95b-0x44f95c
```
