# 0x43e5b1 WorldPictureRiversMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43e5b1 |
| Name | WorldPictureRiversMake |
| Range | 0x43e5b1-0x43e85b 682 sha256:4fceeb8d9470ae882921582e0a7c213d818cb95ca8c09d33cf71059546547734 |
| System | 14 |
| File | 14_graphics/0x43e5b1_WorldPictureRiversMake.md |
| Status | written |
| Build order | 9 |
| Tracker | 1333 |
| Rules | UI U4.6 + F18.2 (.445891) |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4d2d10:u32 progress box window (dialog 9850 Approaching Gallius IV); 0x4dd87c:ptr color map buffer (world picture pixels, one byte each: band in bits 0xf8, shade in bits 7); 0x4dd880:ptr world picture height map (signed 16-bit values, one per pixel); 0x4dd884:i32 world picture height in pixels; 0x4dd888:i32 world picture row width in pixels (one byte per pixel in the color map); color map bytes of the 8 neighbors and of the pixel left of each river pixel; height map 16-bit values |
| Writes | color map bytes (0x4dd87c buffer): the 2 x 2 block at each river pixel set to band 0x40 keeping the shade, the pixel left of it darkened by one shade |
| Random | second generator xN @0x43e61e loop |
| Calls | 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x465a5b; 0x454266 VideoTick; 0x4636fc SecondGeneratorNext |
| Called by | 0x43f115 WorldPictureMake |
| Data | none |
| Tests | T3-0x43e5b1-01 |

## What it does

Draws the rivers into the world picture's color map: row by row from the top and each row from the left, every pixel whose height is exactly 1 draws once from the second generator, and when the draw modulo 40 (signed) is 0 a river starts there and climbs, each step moving to the highest of its 8 neighbors (on the picture) whose height is at least its own − 1 and whose band is not 0x40, the last one in scan order (rows top to bottom, each left to right) winning a tie, and stopping when the best height found is 0; at each river pixel it sets the 2 x 2 block from that pixel right and down (clipped at the right and bottom edges) to band 0x40 keeping each pixel's shade, and lowers the shade of the pixel to its left by 1, not below 0 (not on column 0). Every 16th row (rows 0, 16, ...) it first stops if the world-build quit flag is set (0x438944) and otherwise sets the progress bar to row × 100 ÷ height (signed, rounded toward zero), then steps the box's movie on every row.

## How it is used

Step 7 of the world picture, run by the driver 0x43f115. Draw order (its own draws; it calls nothing that draws): one SecondGeneratorNext per pixel whose height map 16-bit value is exactly 1, in row-major order, made before the river of that pixel is traced; the count is the number of such pixels in the rows reached before a quit, and the rivers change no heights, so it does not depend on the earlier rivers.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi     # locals 0x4 to 0x1c ; 0x43e5b1-0x43e5b9
i32 row = 0                                                      ; 0x43e5ba-0x43e5bc
while row < i32[0x4dd884] world_picture_height (signed)     # tested at the top; the jump enters at the test ; 0x43e5bf, 0x43e845-0x43e84e
{
    if (u8 row & 0xf) == 0     # every 16th row: rows 0, 16, 32 ... ; 0x43e5c4-0x43e5c8
    {
        if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, return     # 1 when the world-build quit flag 0x4dd918 is set (after pumping messages through 0x4411b8): jumps to the frame exit ; 0x43e5ca-0x43e5d1
        i32 percent = (row * 100) / i32[0x4dd884] world_picture_height     # imul keeps the lower 32 bits; signed divide (cdq; idiv), rounds toward zero, quotient kept ; 0x43e5d9-0x43e5de
        SetDlgItemInt 0x465a5b(u32[0x4d2d10] progress_box_window, 0xc, percent, 0)     # control 12 of the progress box shows the percent; signed flag 0 ; 0x43e5d7, 0x43e5e4-0x43e5ed
    }
    VideoTick 0x454266()     # steps the advisor or pop-up movie ; 0x43e5f2
    i32 column = 0                                               ; 0x43e5f7-0x43e5f9
    while column < i32[0x4dd888] world_picture_row_width (signed)     # tested at the top; the jump enters at the test ; 0x43e5fc, 0x43e833-0x43e83c
    {
        if u16[u32[0x4dd880] height_map + (lower32(row * i32[0x4dd888]) + column) * 2] != 1, go to next_column     # only pixels whose height is exactly 1; imul keeps the lower 32 bits ; 0x43e601-0x43e618
        i32 draw = SecondGeneratorNext 0x4636fc()                ; 0x43e61e
        if draw % 40 != 0, go to next_column     # signed divide (cdq; idiv by 0x28), remainder kept, sign of the dividend ; 0x43e623-0x43e62d
        # a river starts here, 1 time in 40
        i32 river_column = column                                ; 0x43e633
        i32 river_row = row                                      ; 0x43e636
        i32 river_height = sx16(i16[u32[0x4dd880] + (lower32(row * i32[0x4dd888]) + column) * 2])     # read again signed: 1 ; 0x43e639-0x43e64f
        if river_height < 0 (signed), go to next_column     # never true here ; 0x43e652-0x43e656
        while river_height >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43e65c, 0x43e823-0x43e82a
        {
            # find the highest of the 8 neighbors that is not below river_height - 1 and not of band 0x40; ties go to the later one in scan order (rows top to bottom, each row left to right)
            i32 best_height = 0                                  ; 0x43e65c-0x43e65e
            i32 neighbor_row = river_row - 1                    ; 0x43e661
            while neighbor_row <= river_row + 1 (signed)     # tested at the top; the jump enters at the test ; 0x43e664, 0x43e6ee-0x43e6f3
            {
                i32 neighbor_column = river_column - 1          ; 0x43e669
                while neighbor_column <= river_column + 1 (signed)     # tested at the top; the jump enters at the test ; 0x43e66c, 0x43e6e6-0x43e6eb
                {
                    if river_column == neighbor_column and river_row == neighbor_row, go to next_neighbor     # the river pixel itself ; 0x43e66e-0x43e674
                    if neighbor_column < 0 (signed), go to next_neighbor     ; 0x43e676-0x43e678
                    if neighbor_row < 0 (signed), go to next_neighbor     ; 0x43e67a-0x43e67c
                    if neighbor_column >= i32[0x4dd888] (signed), go to next_neighbor     # off the right edge ; 0x43e67e-0x43e684
                    if neighbor_row >= i32[0x4dd884] (signed), go to next_neighbor     # off the bottom edge ; 0x43e686-0x43e68c
                    i32 neighbor_height = sx16(i16[u32[0x4dd880] + (lower32(neighbor_row * i32[0x4dd888]) + neighbor_column) * 2])     # imul keeps the lower 32 bits ; 0x43e68e-0x43e6a3
                    if river_height - 2 >= neighbor_height (signed), go to next_neighbor     # lower than river_height - 1 ; 0x43e6a6-0x43e6af
                    if neighbor_height < best_height (signed), go to next_neighbor     # an equal height replaces the earlier one ; 0x43e6b1-0x43e6b7
                    if (zx8(u8[u32[0x4dd87c] color_map + lower32(neighbor_row * i32[0x4dd888]) + neighbor_column]) & 0xf8) == 0x40, go to next_neighbor     # already band 0x40 (sea or river) ; 0x43e6b9-0x43e6d7
                    best_height = neighbor_height               ; 0x43e6d9-0x43e6dc
                    i32 best_column = neighbor_column     # locals, set before they are read ; 0x43e6df
                    i32 best_row = neighbor_row                 ; 0x43e6e2
                    next_neighbor: neighbor_column = neighbor_column + 1     ; 0x43e6e5
                }
                neighbor_row = neighbor_row + 1                ; 0x43e6ed
            }
            if best_height == 0, go to next_column     # no neighbor above 0 (one of height 0 leaves it 0): the river ends ; 0x43e6f9-0x43e6fd
            # paint the 2 x 2 block from the river pixel right and down into band 0x40, keeping each pixel's shade (low 3 bits)
            ptr row_start = u32[0x4dd87c] + lower32(river_row * i32[0x4dd888])     # one-operand imul, eax kept ; 0x43e703-0x43e711
            u8[row_start + river_column] = u8[row_start + river_column] & 7     ; 0x43e714
            row_start = u32[0x4dd87c] + lower32(river_row * i32[0x4dd888])     ; 0x43e718-0x43e726
            u8[row_start + river_column] = u8[row_start + river_column] | 0x40     ; 0x43e729
            if river_column < i32[0x4dd888] - 1 (signed)     # not the last column ; 0x43e72d-0x43e735
            {
                row_start = u32[0x4dd87c] + lower32(river_row * i32[0x4dd888])     ; 0x43e737-0x43e745
                u8[row_start + river_column + 1] = u8[row_start + river_column + 1] & 7     ; 0x43e748
                row_start = u32[0x4dd87c] + lower32(river_row * i32[0x4dd888])     ; 0x43e74d-0x43e75b
                u8[row_start + river_column + 1] = u8[row_start + river_column + 1] | 0x40     ; 0x43e75e
            }
            if river_row < i32[0x4dd884] - 1 (signed)     # not the last row ; 0x43e763-0x43e76b
            {
                row_start = u32[0x4dd87c] + lower32((river_row + 1) * i32[0x4dd888])     ; 0x43e76d-0x43e77c
                u8[row_start + river_column] = u8[row_start + river_column] & 7     ; 0x43e77f
                row_start = u32[0x4dd87c] + lower32((river_row + 1) * i32[0x4dd888])     ; 0x43e783-0x43e792
                u8[row_start + river_column] = u8[row_start + river_column] | 0x40     ; 0x43e795
            }
            if river_column < i32[0x4dd888] - 1 (signed) and river_row < i32[0x4dd884] - 1 (signed)     ; 0x43e799-0x43e7ab
            {
                row_start = u32[0x4dd87c] + lower32((river_row + 1) * i32[0x4dd888])     ; 0x43e7ad-0x43e7bc
                u8[row_start + river_column + 1] = u8[row_start + river_column + 1] & 7     ; 0x43e7bf
                row_start = u32[0x4dd87c] + lower32((river_row + 1) * i32[0x4dd888])     ; 0x43e7c4-0x43e7d3
                u8[row_start + river_column + 1] = u8[row_start + river_column + 1] | 0x40     ; 0x43e7d6
            }
            if river_column != 0     # darken the pixel to the left by one shade, not below 0 ; 0x43e7db-0x43e7dd
            {
                i32 left = sx8(i8[u32[0x4dd87c] + river_column + lower32(river_row * i32[0x4dd888]) - 1])     ; 0x43e7df-0x43e7ef
                i32 shade = (left & 7) - 1                       ; 0x43e7f4-0x43e7f9
                if shade < 0 (signed), shade = 0                 ; 0x43e7fa-0x43e7fe
                left = (left & 0xf8) | shade                     ; 0x43e800-0x43e805
                u8[u32[0x4dd87c] + river_column + lower32(river_row * i32[0x4dd888]) - 1] = trunc8(left)     # river_row is overwritten with the product here, then replaced below ; 0x43e807-0x43e816
            }
            # move the river to the chosen neighbor
            river_column = best_column                           ; 0x43e81a
            river_row = best_row                                 ; 0x43e81d
            river_height = best_height     # above 0 here, so the loop goes on ; 0x43e820
        }
        next_column: column = column + 1                         ; 0x43e830
    }
    row = row + 1                                                ; 0x43e842
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     ; 0x43e854-0x43e85a
```
