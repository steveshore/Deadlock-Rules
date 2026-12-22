# 0x44f902 TextHeightInPixels
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f902 |
| Name | TextHeightInPixels |
| Range | 0x44f902-0x44f931 47 sha256:69e1fc58a862e3f021ab8b7fc6356ad69b71a8dd567c4096f65571452c817f1a |
| System | 14 |
| File | 14_graphics/0x44f902_TextHeightInPixels.md |
| Status | written |
| Build order | 0 |
| Tracker | 1763 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; text:ptr@[ebp+8] (text ended by a 0 byte) |
| Returns | i32@eax height of the text in pixels in the selected font: (1 + newlines) x (line height + 1), 0 for an empty text |
| Reads | 0x57e16c:i32 selected font line height; text bytes |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x44f95f TextVerticalCenteringOffset; 0x4536db VideoCaptionDraw |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Gives the height of a text in the selected font: 0 for an empty text, else the number of lines (1 plus one per newline byte, a newline at the end included) times (the line height + 1) (signed product, lower 32 bits kept).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f902-0x44f903
ptr character = argument 1     # the text, ended by a 0 byte     ; 0x44f905
i32 lines = 0                                                    ; 0x44f908
if u8[character] != 0, lines = 1     # a text that is not empty has one line, plus one per newline ; 0x44f90a-0x44f90f
while u8[character] != 0     # tested before each pass: the jumps at 0x44f90d and 0x44f914 go to the test first ; 0x44f914, 0x44f920-0x44f923
    if sx8(i8[character]) == 0xa, lines = lines + 1              ; 0x44f916-0x44f91e
    character = character + 1                                    ; 0x44f91f
end
return lower32((u32[0x57e16c] font_line_height + 1) * lines)     # signed product; the upper half (edx) is dropped ; 0x44f925-0x44f92b
frame pop ebp; ret 4                                             ; 0x44f92d-0x44f92e
```
