# 0x44f898 TextWidestLineWidth
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f898 |
| Name | TextWidestLineWidth |
| Range | 0x44f898-0x44f902 106 sha256:a3908ec8ad8589220cd46b7e7c35439b4c4e111302950345442e8b0a88d17fba |
| System | 14 |
| File | 14_graphics/0x44f898_TextWidestLineWidth.md |
| Status | written |
| Build order | 0 |
| Tracker | 1762 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; text:ptr@[ebp+8] (text ended by a 0 byte) |
| Returns | i32@eax width in pixels of the widest line of the text in the selected font (0 for an empty text) |
| Reads | 0x57e168:ptr selected font widths (96 32-bit widths); text bytes |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x44f931 TextRightAlignmentOffset; 0x44f947 TextHorizontalCenteringOffset |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Measures a text in the selected font and gives the width of its widest line: each byte 32 to 127 adds its glyph width, a newline ends the line, a tab moves to the next multiple of 16 pixels counted from the line's start, and every other byte counts 0 wide.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x44f898-0x44f89c
ptr character = argument 1     # the text, ended by a 0 byte     ; 0x44f89d
i32 line_width = 0     # width of the line so far, in pixels     ; 0x44f8a0
i32 widest = 0                                                   ; 0x44f8a2
u32 code; go to next_character     # the loop's test is at its end ; 0x44f8a4
measure: if trunc16(code) == 0xa     # newline                   ; 0x44f8a6-0x44f8aa
    if widest < line_width (signed), widest = line_width         ; 0x44f8ac-0x44f8b0
    line_width = 0                                               ; 0x44f8b2-0x44f8b4
else if trunc16(code) == 9     # tab                             ; 0x44f8b6-0x44f8ba
    line_width = line_width + (16 - (line_width & 0xf))     # on to the next multiple of 16, counted from the line's start ; 0x44f8bc-0x44f8ca
else
    i16 glyph = trunc16(code - 0x20)                             ; 0x44f8cc
    if glyph >= 0 and glyph < 0x60 (signed), line_width = line_width + u32[u32[0x57e168] font_widths + sx16(glyph) * 4]     # bytes outside 32 to 127 count 0 wide ; 0x44f8d0-0x44f8e4
end
next_character: code = zx8(u8[character]); character = character + 1 ; 0x44f8e7-0x44f8ea
if trunc16(code) != 0, go to measure                             ; 0x44f8ef-0x44f8f2
if widest < line_width (signed), widest = line_width     # the last line ; 0x44f8f4-0x44f8f8
return widest                                                    ; 0x44f8fa
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x44f8fc-0x44f8ff
```
