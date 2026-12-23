# 0x44f726 TextWrapAtSpacesToWidth
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f726 |
| Name | TextWrapAtSpacesToWidth |
| Range | 0x44f726-0x44f783 93 sha256:27c05b98844d7703c4a1d7bce5c4f5bc98279d232a7dc8acec26a6d37c4b5eb2 |
| System | 14 |
| File | 14_graphics/0x44f726_TextWrapAtSpacesToWidth.md |
| Status | written |
| Build order | 1 |
| Tracker | 1760 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 8; text:ptr@[ebp+8] (text ended by a 0 byte, changed in place); width_limit:i32@[ebp+0xc] (the width in pixels a line may reach) |
| Returns | none |
| Reads | 0x57e168:ptr selected font widths (96 32-bit widths; read at byte x 4 - 0x80, no range check); text bytes |
| Writes | text bytes (newlines become spaces, then the chosen spaces become newlines 0x0a) |
| Random | none |
| Calls | 0x44f70c TextNewlinesToSpaces |
| Called by | 0x436d06 GameEndMessageHandler; 0x44a0a7 SettlementViewBuildingDraw; 0x453d2e VideoMovieOpen |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Wraps a text in place to a pixel width in the selected font: newlines become spaces first (0x44f70c); then per line the widths of the bytes, spaces included, are added until the sum reaches the width (signed, sum >= width), and the line's last space becomes a newline, or, when the line has no space, the byte it stopped at becomes one if it is a space; a 16-bit value wider than the width is not broken and the next line is measured from where the sum stopped.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44f726-0x44f72b
i32 width_limit = argument 2     # the width in pixels a line may reach; with 0 or less and a text that is not empty the routine never ends ; 0x44f72c
ptr place = argument 1     # the text, ended by a 0 byte, changed in place ; 0x44f72f
TextNewlinesToSpaces 0x44f70c(place)     # every newline becomes a space first ; 0x44f732-0x44f733
while u8[place] != 0     # one pass per line; tested before each pass ; 0x44f738, 0x44f777-0x44f77a
    i32 line_width = 0                                           ; 0x44f73a
    ptr last_space = 0     # the line's last space so far, 0 for none ; 0x44f73c
    while width_limit > line_width (signed) and u8[place] != 0     # tested before each pass ; 0x44f73e, 0x44f756-0x44f75d
        line_width = line_width + i32[u32[0x57e168] selected_font_widths + zx8(u8[place]) * 4 - 0x80]     # the width of glyph byte - 32, spaces included; no range check on the byte ; 0x44f740-0x44f74a
        if u8[place] == 0x20, last_space = place                 ; 0x44f74e-0x44f753
        place = place + 1                                        ; 0x44f755
    end
    if width_limit <= line_width (signed)     # the line is full   ; 0x44f75f-0x44f761
        if last_space != 0                                       ; 0x44f763-0x44f765
            u8[last_space] = 0x0a     # the line's last space becomes a newline ; 0x44f767
            place = last_space + 1     # the next line is measured from the byte after it ; 0x44f76a-0x44f76d
        else
            if u8[place] == 0x20, u8[place] = 0x0a     # no space in the line: the byte it stopped at becomes a newline only when it is a space; the next line is measured from that newline ; 0x44f76f-0x44f774
        end
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x44f77c-0x44f780
```
