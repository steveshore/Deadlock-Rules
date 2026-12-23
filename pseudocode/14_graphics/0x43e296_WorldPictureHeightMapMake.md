# 0x43e296 WorldPictureHeightMapMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43e296 |
| Name | WorldPictureHeightMapMake |
| Range | 0x43e296-0x43e5b1 795 sha256:7c7af6ae24be439a87415bfb4cb4770549206b6db3272b498725601012b89ec6 |
| System | 14 |
| File | 14_graphics/0x43e296_WorldPictureHeightMapMake.md |
| Status | written |
| Build order | 9 |
| Tracker | 1332 |
| Rules | UI U4.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dd880:u32 world picture height map (pointer to signed 16-bit values, width in pixels per row); 0x4dd888:i32 world picture width in pixels; 0x4dd884:i32 world picture height in pixels; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a3:i8 world cell + 0x5 ground kind (cells of 10 bytes, 40 per row; indexed); 0x47f6e0:i32 ground kind height table + 0 base height (32 bytes per kind 0 to 5; indexed); 0x47f6e4:i32 + 4 number of bumps; 0x47f6f0:i32 + 0x10 slope minimum; 0x47f6f4:i32 + 0x14 slope maximum; 0x47f6f8:i32 + 0x18 flat top; 0x47f6fc:ptr + 0x1c peak table (64 signed 16-bit entries at 0x47f4e0, 0x47f560, 0x47f5e0 or 0x47f660); 0x4d2d10:u32 progress box window; height map 16-bit values (16-bit, read for the bump add) |
| Writes | height map 16-bit values through 0x4dd880 (16-bit: the base height of every pixel of the W x 32 by H x 32 picture, then each bump's change added with 16-bit wrap) |
| Random | second generator xN @0x43e400,0x43e418,0x43e430,0x43e467 loop |
| Calls | 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x465a5b; 0x454266 VideoTick; 0x4636fc SecondGeneratorNext |
| Called by | 0x43f115 WorldPictureMake |
| Data | formula_tables.json#tables.world_picture_heights; formula_tables.json#tables.world_picture_peaks_ocean_and_swamp; formula_tables.json#tables.world_picture_peaks_forest_and_plains; formula_tables.json#tables.world_picture_peaks_kind_4; formula_tables.json#tables.world_picture_peaks_mountains |
| Tests | T3-0x43e296-01 |

## What it does

Makes the world picture's height map (UI U4.6 Heights): first every cell's 32 x 32 pixel block gets its ground kind's base height, then, cell rows top to bottom and each row left to right, each cell adds its kind's number of bumps, flat-topped cones at a random point 0 to 30 pixels from the cell's top-left corner with a random peak from the kind's 64-entry table (x 8) and a random slope; each bump changes every pixel of the square center - reach to center + reach - 1 (reach = (|peak| / 8 x 16) / slope, rounded toward zero) that lies inside the picture and whose distance ((larger axis distance x 8 + half the smaller x 8) x slope / 16, rounded toward zero) is below |peak|, by +-(|peak| - the larger of the distance and the flat top), added to the 16-bit value with wrap. Every even cell row of the bump pass first runs the message pump and quit check (0x438944; when the quit flag is set the routine returns at once, leaving the remaining bumps undone) and sets the progress bar (control 12) to row x 50 / height, rounded toward zero; the movie tick runs at cell columns 0, 16 and 32 of every row.

## How it is used

Called by the world picture driver 0x43f115 after the generator has been reseeded with world seed 2. Draw order (its own draws; its callees draw nothing from this generator; the movie tick 0x454266 can draw idle clips from the first generator, 0x42aafe, 0x42ab43): for each cell, row by row and left to right, for each of the kind's bumps (count = table + 4: ocean 40, swamp 10, forest 2, plains 1, kind 4 25, mountains 150), four draws of SecondGeneratorNext 0x4636fc: x offset = draw % 31, y offset = draw % 31, peak entry = draw % 64, slope = draw % 16 + the kind's minimum, held to its maximum (all signed remainders of draws that are never negative). A quit stops the draws at the start of an even cell row.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x40; push ebx; push esi; push edi ; 0x43e296-0x43e29e
ptr heights = u32[0x4dd880]     # world picture height map: signed 16-bit values, world picture width in pixels per row ; 0x43e29f-0x43e2a4
// Pass 1: every cell's 32 x 32 block gets its kind's base height
i32 row = 0                                                  ; 0x43e2a7-0x43e2a9
while sx8(i8[0x47fb6b]) > row (signed)     # world height in cells ; 0x43e2ac, 0x43e334-0x43e33e
{
    i32 column = 0                                           ; 0x43e2b1-0x43e2b3
    while sx8(i8[0x47fb6a]) > column (signed)     # world width in cells ; 0x43e2b6, 0x43e325-0x43e32f
    {
        i32 kind = sx8(i8[0x4ee5a3 + row * 400 + column * 10])     # world cell + 5 ground kind (cell record 10 bytes, 40 cells per row: row x 0x32 x 8) ; 0x43e2b8-0x43e2c9
        i32 base_height = i32[0x47f6e0 + kind * 32]     # ground kind height table + 0 base height ; 0x43e2cd-0x43e2d0
        i32 pixel_y = row * 32                               ; 0x43e2d6-0x43e2dc
        while row * 32 + 32 > pixel_y (signed)               ; 0x43e2df, 0x43e314-0x43e320
        {
            i32 pixel_x = column * 32                        ; 0x43e2e1-0x43e2e7
            while column * 32 + 32 > pixel_x (signed)        ; 0x43e2ea, 0x43e303-0x43e30f
            {
                u16[heights + (pixel_y * i32[0x4dd888] + pixel_x) * 2] = trunc16(base_height)     # 0x4dd888 world picture width in pixels; product signed, lower 32 bits kept ; 0x43e2ec-0x43e2fc
                pixel_x = pixel_x + 1                        ; 0x43e300
            }
            pixel_y = pixel_y + 1                            ; 0x43e311
        }
        column = column + 1                                  ; 0x43e322
    }
    row = row + 1                                            ; 0x43e331
}
// Pass 2: the bumps of every cell, cell rows top to bottom, each row left to right
row = 0                                                      ; 0x43e344-0x43e346
while sx8(i8[0x47fb6b]) > row (signed)     # world height in cells ; 0x43e349, 0x43e59a-0x43e5a4
{
    if (row & 1) == 0     # even cell rows only ; 0x43e34e-0x43e352
    {
        i32 quit = WorldBuildMessagePumpAndQuitCheck 0x438944()     # message pump (0x4411b8), then 1 when the quit flag 0x4dd918 is set, else 0 ; 0x43e354
        if quit != 0, return     # the rest of the pass is skipped ; 0x43e359-0x43e35b
        i32 percent = (row * 50) / sx8(i8[0x47fb6b])     # product signed, lower 32 bits kept; division signed, rounds toward zero, quotient kept ; 0x43e363-0x43e371
        SetDlgItemInt 0x465a5b(u32[0x4d2d10], 12, percent, 0)     # progress box window, bar control 12, unsigned ; 0x43e361, 0x43e373-0x43e37c
    }
    column = 0                                               ; 0x43e381-0x43e383
    while sx8(i8[0x47fb6a]) > column (signed)     # world width in cells ; 0x43e386, 0x43e587-0x43e591
    {
        if (column & 0xf) == 0     # columns 0, 16 and 32 ; 0x43e38b-0x43e38f
            VideoTick 0x454266()     # keeps the progress box's movie running ; 0x43e391
        kind = sx8(i8[0x4ee5a3 + row * 400 + column * 10])     # world cell + 5 ground kind ; 0x43e396-0x43e3a7
        i32 bump_count = i32[0x47f6e4 + kind * 32]     # + 4 number of bumps ; 0x43e3ab-0x43e3b6
        i32 slope_minimum = i32[0x47f6f0 + kind * 32]     # + 0x10 ; 0x43e3b9-0x43e3c4
        i32 slope_maximum = i32[0x47f6f4 + kind * 32]     # + 0x14 ; 0x43e3c7-0x43e3d2
        ptr peak_table = u32[0x47f6fc + kind * 32]     # + 0x1c pointer to 64 signed 16-bit peaks (0x47f4e0, 0x47f560, 0x47f5e0 or 0x47f660) ; 0x43e3d5-0x43e3e0
        i32 flat_top = i32[0x47f6f8 + kind * 32]     # + 0x18 ; 0x43e3e3-0x43e3ec
        i32 bump = 0                                         ; 0x43e3ef-0x43e3f1
        if bump < bump_count (signed)     # no bump when the count is 0 or less ; 0x43e3f4-0x43e3fa
        {
            while bump < bump_count (signed)     # tested at the end of each pass; the first pass always runs ; 0x43e578-0x43e57e
            {
                // four draws per bump, in this order: x offset, y offset, peak entry, slope
                i32 draw = SecondGeneratorNext 0x4636fc()     # 0 to 2,147,483,647 ; 0x43e400
                i32 center_x = draw % 31 + column * 32     # signed division by 31, remainder kept: 0 to 30 ; 0x43e405-0x43e415
                draw = SecondGeneratorNext 0x4636fc()        ; 0x43e418
                i32 center_y = draw % 31 + row * 32     # signed division by 31, remainder kept: 0 to 30 ; 0x43e41d-0x43e42d
                draw = SecondGeneratorNext 0x4636fc()        ; 0x43e430
                draw = draw % 64     # and 0x8000003f with the sign fix (dec, or 0xffffffc0, inc): the signed remainder; the draw is never negative, so 0 to 63 ; 0x43e435-0x43e440
                i32 peak = sx16(i16[peak_table + draw * 2]) * 8     # shift left 3 ; 0x43e441-0x43e44b
                if peak < 0 (signed)                         ; 0x43e44e-0x43e452
                {
                    i32 peak_sign = -1                       ; 0x43e454
                    peak = 0 - peak     # peak now holds the size |p| ; 0x43e45b-0x43e45e
                }
                else
                    peak_sign = 1                            ; 0x43e460
                draw = SecondGeneratorNext 0x4636fc()        ; 0x43e467
                draw = draw % 16     # and 0x8000000f with the sign fix: the signed remainder, 0 to 15 ; 0x43e46c-0x43e477
                i32 slope = draw + slope_minimum             ; 0x43e478-0x43e47b
                if slope > slope_maximum (signed), slope = slope_maximum ; 0x43e47e-0x43e489
                i32 reach = ((peak / 8) * 16) / slope     # / 8: shift right 3 rounding toward zero (adds 7 when negative; peak is not negative here); x 16 is a shift left 4, wraps; then signed division, rounds toward zero, quotient kept ; 0x43e48c-0x43e4a0
                i32 pixel_x = center_x - reach               ; 0x43e4a3-0x43e4a6
                while pixel_x < center_x + reach (signed)     # center_x - reach up to center_x + reach - 1 ; 0x43e4a9, 0x43e567-0x43e56f
                {
                    i32 pixel_y = center_y - reach           ; 0x43e4ae-0x43e4b1
                    while pixel_y < center_y + reach (signed)     # center_y - reach up to center_y + reach - 1 ; 0x43e4b4, 0x43e558-0x43e560
                    {
                        if pixel_x >= 0 and pixel_x < i32[0x4dd888] and pixel_y >= 0 and pixel_y < i32[0x4dd884]     # inside the picture (width, height in pixels), all signed ; 0x43e4b9-0x43e4db
                        {
                            i32 across = abs(pixel_x - center_x) * 8     # cdq, xor, sub: absolute value; then shift left 3 ; 0x43e4dd-0x43e4ec
                            i32 down = abs(pixel_y - center_y) * 8   ; 0x43e4ee-0x43e4fa
                            if down < across (signed)        ; 0x43e4fd-0x43e4ff
                                i32 distance = across + (down >> 1)     # shift right rounds toward minus infinity; down is even and not negative, so exact ; 0x43e501-0x43e508
                            else
                                distance = down + (across >> 1)     # likewise exact ; 0x43e50a-0x43e50e
                            distance = lower32(distance * slope)     # signed product, lower 32 bits kept ; 0x43e511-0x43e514
                            distance = distance / 16     # shift right 4 after adding 15 when negative: rounds toward zero (never negative here) ; 0x43e517-0x43e521
                            if distance < peak (signed)      ; 0x43e524-0x43e52a
                            {
                                if distance > flat_top (signed)     ; 0x43e52c-0x43e532
                                    i32 lowered_by = distance     # read through the address of the local ; 0x43e534-0x43e537
                                else
                                    lowered_by = flat_top     # likewise ; 0x43e539
                                i32 change = (peak - lowered_by) * peak_sign     # signed product, lower 32 bits kept ; 0x43e53c-0x43e541
                                i32 index = pixel_y * i32[0x4dd888] + pixel_x     # signed product, lower 32 bits kept ; 0x43e545-0x43e54e
                                u16[heights + index * 2] = trunc16(u16[heights + index * 2] + trunc16(change))     # 16-bit add, wraps ; 0x43e550-0x43e553
                            }
                        }
                        pixel_y = pixel_y + 1                ; 0x43e557
                    }
                    pixel_x = pixel_x + 1                    ; 0x43e566
                }
                bump = bump + 1                              ; 0x43e575
            }
        }
        column = column + 1                                  ; 0x43e584
    }
    row = row + 1                                            ; 0x43e597
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret  ; 0x43e5aa-0x43e5b0
```
