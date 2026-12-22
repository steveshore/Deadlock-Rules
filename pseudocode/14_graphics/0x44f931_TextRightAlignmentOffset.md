# 0x44f931 TextRightAlignmentOffset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f931 |
| Name | TextRightAlignmentOffset |
| Range | 0x44f931-0x44f947 22 sha256:bc87023859092106dcd38d7a9eb36b0010383b3a5f68027dae51bf8996f50b0f |
| System | 14 |
| File | 14_graphics/0x44f931_TextRightAlignmentOffset.md |
| Status | written |
| Build order | 1 |
| Tracker | 1764 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 8; field_width:i32@[ebp+8] (width in pixels of the field the text ends at the right of); text:ptr@[ebp+0xc] (text ended by a 0 byte) |
| Returns | i32@eax field width - width of the text's widest line (wraps; negative when the text is wider) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x44f898 TextWidestLineWidth |
| Called by | 0x44fbc1 TextDrawRightAligned |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Gives how far right of a field's left edge a text starts so that its widest line ends at the field's right edge: the field width less the text's width in the selected font (0x44f898).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f931-0x44f932
i32 text_width = TextWidestLineWidth 0x44f898(argument 2 text)     # in the selected font ; 0x44f934-0x44f937
return argument 1 field_width - text_width     # in eax; wraps; the width is pushed and popped through the stack ; 0x44f93c-0x44f941
frame pop ebp; ret 8                                             ; 0x44f943-0x44f944
```
