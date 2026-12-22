# 0x43dfe8 WorldPictureRoundPatchMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43dfe8 |
| Name | WorldPictureRoundPatchMake |
| Range | 0x43dfe8-0x43e0b1 201 sha256:3b62708b0dcf328c83c67e7cf18405bdf28e55f15eddfaa32b406ca6063693e4 |
| System | 14 |
| File | 14_graphics/0x43dfe8_WorldPictureRoundPatchMake.md |
| Status | written |
| Build order | 1 |
| Tracker | 1330 |
| Rules | UI U4.6 + F18.2 (.448687) |
| Arguments | stdcall ret 20; center_x:i32@[ebp+8] (pixel column of the patch center); center_y:i32@[ebp+0xc] (pixel row of the patch center); color:u8@[ebp+0x10] (palette index given to the painted pixels: 0x20, 0x18, 0x28, 0x38 or 0x48 from 0x47f7a0); size:i32@[ebp+0x14] (patch size; half of it, size >> 1, is the radius); percent:i32@[ebp+0x18] (chance in percent that each pixel is painted) |
| Returns | none |
| Reads | 0x4dd87c:ptr world picture color map (one palette index byte per pixel); 0x4dd884:i32 world picture height in pixels (rows x 32); 0x4dd888:i32 world picture row length in pixels (columns x 32); color map byte of each pixel tested (i8, 0x40 sea) |
| Writes | color map bytes (buffer 0x4dd87c) of the painted pixels |
| Random | second generator xN @0x43e022 loop |
| Calls | 0x4636fc SecondGeneratorNext |
| Called by | 0x43e0b1 WorldPictureGroundPatchesMake |
| Data | none |
| Tests | T3-0x43dfe8-01 |

## What it does

Paints one round ground patch on the world picture's color map: with r = size >> 1, it visits the square of rows center_y - r to center_y + r - 1, each row from column center_x - r to center_x + r - 1, and for each pixel inside the picture draws once from the second generator and gives the pixel the color when draw % 100 < percent, the pixel is not sea (0x40) and its distance (the larger axis distance + half the smaller, halves by sar) is at most r. The square ends one pixel short of +r, so the patch is not quite symmetric.

## How it is used

Called count times per pass and cell by the ground patch step 0x43e0b1 (UI U4.6 .146559) with a size of s / 2 + a random below s / 2 and a percent of p / 2 + a random below p / 2. Draw order (its own draws, it calls nothing else): one draw per pixel of the square that lies inside the picture, row by row from the top, each row from the left, made before the percent, sea and round tests, so pixels outside the circle or on sea draw too.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx, esi, edi     ; 0x43dfe8-0x43dff0
i32 radius = i32 argument 4 size >> 1     # sar, rounds toward minus infinity (the size is not negative in play) ; 0x43dff1-0x43dff4
i32 y = i32 argument 2 center_y - radius                         ; 0x43dff6-0x43dffb
while y < center_y + radius (signed)     # tested at the start of each pass; rows center_y - radius to center_y + radius - 1 ; 0x43e09b-0x43e0a2
{
    i32 x = i32 argument 1 center_x - radius                     ; 0x43e000-0x43e005
    while x < center_x + radius (signed)     # tested at the start of each pass; columns center_x - radius to center_x + radius - 1 ; 0x43e08d-0x43e094
    {
        if x >= 0 and y >= 0 and x < i32[0x4dd888] row length and y < i32[0x4dd884] picture height (all signed)     # inside the picture ; 0x43e00a-0x43e020
        {
            i32 draw = SecondGeneratorNext 0x4636fc()     # 0 to 2^31 - 1; made for every pixel of the square inside the picture, before the tests below ; 0x43e022
            if draw % 100 < i32 argument 5 percent (signed)     # signed division, remainder kept (0 to 99) ; 0x43e027-0x43e032
            {
                ptr pixel = u32[0x4dd87c] color map + lower32(y * i32[0x4dd888]) + x     # signed 64-bit product, low 32 bits kept ; 0x43e034-0x43e047
                if sx8(i8[pixel]) != 0x40     # not sea ; 0x43e04a-0x43e050
                {
                    i32 column_distance = abs(x - center_x)     # cdq, xor, sub ; 0x43e052-0x43e05e
                    i32 row_distance = abs(y - center_y)     # cdq, xor, sub ; 0x43e060-0x43e06e
                    if row_distance < column_distance (signed)   ; 0x43e070-0x43e072
                    {
                        i32 distance = column_distance + (row_distance >> 1)     # the larger plus half the smaller (sar) ; 0x43e074-0x43e07a
                    }
                    else
                    {
                        i32 distance = row_distance + (column_distance >> 1)     # sar ; 0x43e07c-0x43e07e
                    }
                    if distance <= radius (signed)               ; 0x43e080-0x43e082
                    {
                        u8[pixel] = u8 argument 3 color          ; 0x43e084-0x43e08a
                    }
                }
            }
        }
        x = x + 1                                                ; 0x43e08c
    }
    y = y + 1                                                    ; 0x43e09a
}
frame pop edi, esi, ebx; pop ecx; pop ecx; pop ebp; ret 0x14     ; 0x43e0a8-0x43e0ae
```
