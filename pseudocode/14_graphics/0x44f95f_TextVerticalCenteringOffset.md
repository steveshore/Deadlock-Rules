# 0x44f95f TextVerticalCenteringOffset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f95f |
| Name | TextVerticalCenteringOffset |
| Range | 0x44f95f-0x44f977 24 sha256:f26434ff1f724497110ba79ce963c3a1fbb8aaf170935faf424339e9ab1a1a91 |
| System | 14 |
| File | 14_graphics/0x44f95f_TextVerticalCenteringOffset.md |
| Status | written |
| Build order | 1 |
| Tracker | 1766 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 8; box_height:i32@[ebp+8] (height in pixels of the box the text is centered in); text:ptr@[ebp+0xc] (text ended by a 0 byte) |
| Returns | i32@eax (box height - height of the text) shifted right 1, signed (rounds toward minus infinity) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x44f902 TextHeightInPixels |
| Called by | 0x4242c8 StatsBarResearchDraw; 0x4245b5 StatsBarMoraleDraw; 0x44fb7e TextDrawCenteredInBox |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Gives the y offset that centers a text in a box: (box height - the text's height in the selected font, 0x44f902) halved by a signed shift, which rounds toward minus infinity.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f95f-0x44f960
i32 text_height = TextHeightInPixels 0x44f902(argument 2 text)     # in the selected font ; 0x44f962-0x44f965
return (argument 1 box_height - text_height) >> 1     # in eax; the height is pushed and popped through the stack; shift right signed, rounds toward minus infinity ; 0x44f96a-0x44f971
frame pop ebp; ret 8                                             ; 0x44f973-0x44f974
```
