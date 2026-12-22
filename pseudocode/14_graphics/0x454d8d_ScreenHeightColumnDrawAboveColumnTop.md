# 0x454d8d ScreenHeightColumnDrawAboveColumnTop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454d8d |
| Name | ScreenHeightColumnDrawAboveColumnTop |
| Range | 0x454d8d-0x454e2c 159 sha256:bf5dba7792f877b0a173352dd9f3fc6a617bff689a7a6328105f5f6f5f04cd68 |
| System | 14 |
| File | 14_graphics/0x454d8d_ScreenHeightColumnDrawAboveColumnTop.md |
| Status | written |
| Build order | 0 |
| Tracker | 1883 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (screen column on the drawing surface); foot_row:i32@[ebp+0xc] (screen row of the column's foot, its lowest pixel); height:i32@[ebp+0x10] (rows above the foot: height + 1 rows are drawn before cutting); color:u8@[ebp+0x14] (palette index, low byte of the 32-bit argument) |
| Returns | none |
| Reads | 0x4d1e58:i32 column clip box left; 0x4d1e5c:i32 column clip box top; 0x4d1e60:i32 column clip box right (x must be below it); 0x575468:i32 column top table (highest row drawn so far, one per screen column, indexed by x); 0x4d2d70:ptr row offset table of the drawing surface (32-bit offset per row); 0x4d2d6c:ptr pixel buffer of the drawing surface; 0x4d2d7c:i32 row step of the drawing surface in bytes |
| Writes | 0x575468:i32 column top table entry of column x (set to the new top row); pixels of the drawing surface in column x |
| Random | none |
| Calls | none |
| Called by | 0x432438 WorldMapViewIsometricCellDiamondWithRoadsDraw; 0x432622 WorldMapViewIsometricCellDiamondHighlightedDraw; 0x4327ad WorldMapViewIsometricCellDiamondHighlightedWithRoadsDraw; 0x448f8b SettlementPictureGroundPatchDraw |
| Data | none |
| Tests | T3-0x454d8d-01 |

## What it does

Draws one vertical run of one color in screen column x, from foot_row up height rows, keeping only the part above what the column already holds (rows above the column top table entry) and below the column clip box top, then makes the run's top row the column's new top. A run of an even height of 2 or more is drawn two rows too long at its foot, which the rewrite must reproduce.

## How it is used

The pixel-column primitive of the height-field drawings: the isometric world view cells (0x432438, 0x432622, 0x4327ad; UI U4.3 .124263) and the settlement and battle ground patches (0x448f8b; UI U9.2 .122425), each drawn from the bottom of the screen up after 0x448f48 has set every column top to the bottom.

## Pseudocode

```
frame enter 0, 0; push edi; push ebx; push ecx; push edx         ; 0x454d8d-0x454d94
i32 x = argument 1     # screen column                           ; 0x454d95
if x < i32[0x4d1e58] (signed), return     # column clip box left, through the shared exit at 0x454e24 ; 0x454d98-0x454d9e
if x >= i32[0x4d1e60] (signed), return     # column clip box right, through the shared exit at 0x454e24 ; 0x454da4-0x454daa
no operation (nop) four times                                    ; 0x454dac-0x454daf
i32 span = argument 3     # height: pixels above the bottom row; the span is span + 1 rows ; 0x454db0
i32 bottom = argument 2     # screen row of the column's foot    ; 0x454db3
i32 column_top = i32[0x575468 + x * 4]     # column top table: highest row drawn so far in this screen column ; 0x454db6
if bottom >= column_top (signed)                                 ; 0x454dbd-0x454dbf
    span = span - bottom + column_top - 1     # keep only the rows above the column top ; 0x454dc1-0x454dc5
    if span < 0 (signed), return     # nothing shows above what the column holds, through the shared exit at 0x454e24 ; 0x454dc6-0x454dc8
    bottom = column_top - 1                                      ; 0x454dca-0x454dcc
end
i32 top = bottom - span                                          ; 0x454dcd
i32 clip_top = i32[0x4d1e5c]     # column clip box top                  ; 0x454dcf
if top < clip_top (signed)                                       ; 0x454dd5-0x454dd7
    span = span - clip_top + top                                 ; 0x454dd9-0x454ddb
    top = clip_top                                               ; 0x454ddd
end
if span < 0 (signed), return     # through the shared exit at 0x454e24 ; 0x454ddf-0x454de1
i32[0x575468 + x * 4] = top     # the column now holds everything from top down ; 0x454de3
ptr pixel = u32[u32[0x4d2d70] + top * 4] + x + u32[0x4d2d6c]     # row offset table of the drawing surface, plus the surface's pixel buffer ; 0x454dea-0x454def, 0x454df5, 0x454dfe
u8 color = trunc8(argument 4)                                   ; 0x454df2
i32 row_step = i32[0x4d2d7c]     # bytes from one row of the surface to the next ; 0x454df8
i32 pairs = span >> 1     # shifted as unsigned (span is 0 or more here); the bit shifted out says whether span is odd ; 0x454e04
if span is even     # the shifted-out bit is 0             ; 0x454e06
    u8[pixel] = color     # one single row first            ; 0x454e08
    if pairs == 0     # span 0: one pixel in all           ; 0x454e0a
        frame pop edx; pop ecx; pop ebx; pop edi; leave; ret 0x10 ; 0x454e0c-0x454e11
    end
    pixel = pixel + row_step     # then pairs + 1 pairs follow, so an even span of 2 or more draws span + 3 rows, two below the bottom ; 0x454e14
end
i32 two_rows = row_step << 1                                     ; 0x454e16-0x454e18
while pairs >= 0 (signed)     # tested at the end of each pass; the first pass always runs; runs pairs + 1 times ; 0x454e21-0x454e22
    u8[pixel] = color                                           ; 0x454e1a
    u8[pixel + row_step] = color                                ; 0x454e1c
    pixel = pixel + two_rows                                     ; 0x454e1f
    pairs = pairs - 1     # the loop test is on the sign of this result ; 0x454e21
end
frame pop edx; pop ecx; pop ebx; pop edi; leave; ret 0x10  ; 0x454e24-0x454e29
```
