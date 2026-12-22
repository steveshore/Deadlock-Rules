# 0x438ca2 WorldTerritorySeedRectanglePlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438ca2 |
| Name | WorldTerritorySeedRectanglePlace |
| Range | 0x438ca2-0x438dbe 284 sha256:f3f062f664860e79835a5c7f98ae4fe7e9ccd5cc19c8b3104986c67d78a64bdb |
| System | 1 |
| File | 01_setup_world/0x438ca2_WorldTerritorySeedRectanglePlace.md |
| Status | written |
| Build order | 1 |
| Tracker | 1216 |
| Rules | F18.2 |
| Arguments | stdcall ret 4; territory:i32@[ebp+8] (territory number 1 to the territory count; its lower 16 bits are written into the cells) |
| Returns | none (eax is left holding a work value) |
| Reads | 0x47fb68:u16 territory count; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:u16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x; 0xffff = free) |
| Writes | 0x47fb68:u16 territory count (lowered by 1 when no room is found); 0x4ee5a0:u16 world cell + 2 territory number of each block of the rectangle; 0x4f249c:u8 territory record + 0x7e block count, 12 or 16 (territory records 0x4f241e + 0x6ce x number) |
| Random | second generator xN @0x438cc7,0x438d06,0x438d25 loop |
| Calls | 0x4636fc SecondGeneratorNext |
| Called by | 0x439737 WorldBuild |
| Data | none |
| Tests | T3-0x438ca2-01 |

## What it does

Places a territory's seed (spec F18.2 .446483): up to 121 tries, each drawing a shape (4 columns by 3 rows when the draw is odd, 4 by 4 when even), a left column (draw mod (width - 3)) and a top row (draw mod (height - rows + 1)); the first try whose blocks are all free gives them all to the territory and sets its block count to 12 or 16. When all 121 tries fail, the territory count is lowered by 1 and the territory keeps no blocks.

## How it is used

Called by the world build 0x439737 (0x43980f) for territories 1 to the territory count in order, the count read again before each call. Draw order (this routine calls no other drawing routine): per try, the shape draw (0x438cc7), then the column draw (0x438d06, skipped when width - 3 is 0), then the row draw (0x438d25, skipped when height - rows + 1 is 0); a failed try starts again with a new shape draw.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x438ca2-0x438caa
i32 tries = 0     # kept at [ebp - 8]                           ; 0x438cab-0x438cad
# each try draws its shape and spot again; a try whose rectangle meets a block that is not free jumps back here from inside the check loops
try: i32 tries_before = tries; tries = tries + 1                 ; 0x438cb0-0x438cb3
if tries_before > 120 (signed)     # 121 tries (0 to 120) have failed ; 0x438cb6-0x438cb9
{
    u16[0x47fb68] = trunc16(u16[0x47fb68] - 1)     # territory count lowered by one; this territory is left with no blocks ; 0x438cbb
    return     # jumps to the frame exit; eax is left holding tries_before ; 0x438cc2
}
u32 shape_draw = SecondGeneratorNext 0x4636fc()     # draw 1: the shape ; 0x438cc7
i32 shape_remainder = shape_draw % 2     # signed remainder, takes the sign of the dividend (and, sign fix-up); the draw is 0 to 2,147,483,647, so 0 or 1 ; 0x438ccc-0x438cd7
if shape_remainder != 0                                          ; 0x438cd8-0x438cda
{
    i32 width = 4     # columns of the rectangle ; 0x438cdc
    i32 height = 3     # rows of the rectangle; kept at [ebp - 0xc]; then jumps past the else ; 0x438ce1-0x438ce8
}
else
{
    width = 4                                                    ; 0x438cea
    height = 4                                                   ; 0x438cef
}
i32 span_x = sx8(i8[0x47fb6a]) - (width - 1)     # world width in cells minus 3: the number of left columns that fit ; 0x438cf6-0x438d00
if span_x != 0                                                   ; 0x438d02-0x438d04
{
    u32 column_draw = SecondGeneratorNext 0x4636fc()     # draw 2: the left column ; 0x438d06
    i32 left = column_draw % span_x     # idiv: signed remainder kept, takes the sign of the dividend; 0 to span_x - 1 ; 0x438d0b-0x438d0e
}
else
{
    left = 0     # no draw when the map is exactly 3 columns wide ; 0x438d10
}
i32 span_y = sx8(i8[0x47fb6b]) - (height - 1)     # (left is first moved to esi) world height in cells minus 2 or 3: the number of top rows that fit ; 0x438d12-0x438d1f
if span_y != 0                                                   ; 0x438d21-0x438d23
{
    u32 row_draw = SecondGeneratorNext 0x4636fc()     # draw 3: the top row ; 0x438d25
    i32 top = row_draw % span_y     # idiv: signed remainder kept, takes the sign of the dividend; 0 to span_y - 1 ; 0x438d2a-0x438d2d
}
else
{
    top = 0     # no draw when the map has exactly height - 1 rows ; 0x438d2f
}
i32 row = 0     # (top is first stored at [ebp - 4])           ; 0x438d31-0x438d34
while row < height (signed)     # tested at the top and again at the end of each pass ; 0x438d36-0x438d39, 0x438d67-0x438d6a
{
    i32 column = 0                                               ; 0x438d3b
    while width > column (signed)     # tested at the top and again at the end of each pass ; 0x438d3d-0x438d3f, 0x438d62-0x438d64
    {
        if u16[0x4ee5a0 + (top + row) * 400 + (column + left) * 10] != 0xffff, go to try     # the block's territory 16-bit value: taken, so a new try ; 0x438d41-0x438d5b
        column = column + 1                                      ; 0x438d61
    }
    row = row + 1                                                ; 0x438d66
}
# every block of the rectangle is free: give them all to the territory
row = 0                                                          ; 0x438d6c
while row < height (signed)     # tested at the top and again at the end of each pass ; 0x438d6e-0x438d71, 0x438d9e-0x438da1
{
    column = 0                                                   ; 0x438d73
    while width > column (signed)     # tested at the top and again at the end of each pass ; 0x438d75-0x438d77, 0x438d99-0x438d9b
    {
        u16[0x4ee5a0 + (top + row) * 400 + (column + left) * 10] = trunc16(argument 1)     # world cell + 2: territory number ; 0x438d79-0x438d95
        column = column + 1                                      ; 0x438d98
    }
    row = row + 1                                                ; 0x438d9d
}
u8[0x4f249c + argument 1 * 0x6ce] = trunc8(width * height)     # territory record + 0x7e block count: 12 or 16; products signed, lower 32 bits kept (argument 1 x 0x367, then x 2 in the address) ; 0x438da3-0x438dae
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x438db5-0x438dbb
```
