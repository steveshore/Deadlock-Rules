# 0x44faf7 TextDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44faf7 |
| Name | TextDraw |
| Range | 0x44faf7-0x44fb7e 135 sha256:dba1dfab587c9163f8254909e5b2bdc18ee03412ec7f793757fa7564cc57c319 |
| System | 14 |
| File | 14_graphics/0x44faf7_TextDraw.md |
| Status | written |
| Build order | 2 |
| Tracker | 1769 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (left edge of the first glyph on the current surface, and of every line after a newline); y:i32@[ebp+0xc] (top edge of the first line); text:ptr@[ebp+0x10] (text ended by a 0 byte; 0 is logged and draws nothing); color:u8@[ebp+0x14] (palette entry for the glyphs' 0xff pixels) |
| Returns | none |
| Reads | 0x4a1030:i32 selected font slot (-1 none); 0x57e16c:i32 selected font line height; 0x57e168:ptr selected font widths (96 32-bit widths; read at glyph x 4, no range check); text bytes |
| Writes | none (the glyphs are drawn by 0x44f783) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x44fa8b FontSelect; 0x44f783 FontGlyphDraw |
| Called by | 0x4242c8 StatsBarResearchDraw; 0x4245b5 StatsBarMoraleDraw; 0x43029d; 0x44b794 WorldMapViewSatellitePictureDraw; 0x44fb7e TextDrawCenteredInBox; 0x44fbc1 TextDrawRightAligned; 0x4536db VideoCaptionDraw |
| Data | fonts.json#bitmap_fonts.fonts; fonts.json#bitmap_fonts.bytes_outside_32_to_127 |
| Tests |  |

## What it does

Draws a text in the selected font (font 0 is selected first when none is): a newline moves y down by the line height + 1 and x back to the start, a tab moves x to (x + 16) and 0x7ff0, and every other byte is drawn as glyph byte - 32 (16-bit, no range check) by 0x44f783 and moves x on by that glyph's width. A null text writes 'Null text in TextOut' to the debug log (0x430287) and draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44faf7-0x44fafc
ptr text = argument 3     # ended by a 0 byte                    ; 0x44fafd
if text == 0                                                     ; 0x44fb00-0x44fb02
    DebugLogMessageWrite 0x430287(0x4a103c "Null text in TextOut")     # writes the message to the debug log ; 0x44fb04-0x44fb09
    return     # jumps to the frame exit                         ; 0x44fb0e
end
if i32[0x4a1030] selected_font_slot == -1, FontSelect 0x44fa8b(0)     # no font chosen yet: font 0 ; 0x44fb10-0x44fb1b
i32 pen_x = argument 1     # x of the start of the line         ; 0x44fb20
while (u32 character = zx8(u8[text]); text = text + 1; trunc16(character) != 0)     # the next byte is read and tested before each pass; the loop ends at the 0 byte ; 0x44fb23, 0x44fb69-0x44fb75
    if sx16(trunc16(character)) == 9     # tab                    ; 0x44fb25-0x44fb2b
        pen_x = (pen_x + 0x10) & 0x7ff0     # the next multiple of 16 on the surface ; 0x44fb3e-0x44fb47
    else if sx16(trunc16(character)) == 10     # newline         ; 0x44fb2d-0x44fb2e
        argument 2 = argument 2 + i32[0x57e16c] selected_font_line_height + 1     # y one line down ; 0x44fb30-0x44fb36
        pen_x = argument 1     # back to the start x             ; 0x44fb39-0x44fb3c
    else
        i16 glyph = trunc16(character - 0x20)     # 16-bit; no range check, so bytes below 32 give a negative glyph ; 0x44fb49
        FontGlyphDraw 0x44f783(pen_x, argument 2 y, sx16(glyph), argument 4 color) ; 0x44fb4d-0x44fb58
        pen_x = pen_x + i32[u32[0x57e168] selected_font_widths + sx16(glyph) * 4]     # the glyph's width ; 0x44fb5d-0x44fb66
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x44fb77-0x44fb7b
```
