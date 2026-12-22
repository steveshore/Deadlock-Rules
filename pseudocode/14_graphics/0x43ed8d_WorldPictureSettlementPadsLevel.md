# 0x43ed8d WorldPictureSettlementPadsLevel
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ed8d |
| Name | WorldPictureSettlementPadsLevel |
| Range | 0x43ed8d-0x43ef69 476 sha256:80af20eac575242c799c43df30941abe44647c552aaf47fd239ecaf77edf3926 |
| System | 14 |
| File | 14_graphics/0x43ed8d_WorldPictureSettlementPadsLevel.md |
| Status | written |
| Build order | 0 |
| Tracker | 1339 |
| Rules | UI U4.6 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, records 0 through the territory count (the address is used as a number): territory + 0x21 (u8 terrain, 0 ocean), + 0x74 (i8 settlement cell's index in the cell list, -1 none), + 0x80 (ptr list of cell records); cell + 0 (i8 column), + 1 (i8 row); 0x4dd880:ptr world picture height map (signed 16-bit values, one per pixel); 0x4dd884:i32 world picture height in pixels (rows x 32); 0x4dd888:i32 world picture row length in pixels (columns x 32) |
| Writes | height map 16-bit values (through 0x4dd880) of land pixels in and up to 10 pixels around each settlement cell's 33 x 33 block |
| Random | none |
| Calls | none |
| Called by | 0x43f115 WorldPictureMake |
| Data | none |
| Tests | T3-0x43ed8d-01 |

## What it does

For each land territory with a settlement cell, in territory number order from record 0 through the territory count, takes the height of the cell's middle pixel (row and column + 16; at least 2) and gives it to every land pixel (height above 0) of the 33 x 33 block from the cell's top-left pixel, and moves each land pixel from 10 pixels before to 9 after that block toward it by (100 - 10 x the larger axis distance)% of the difference, the change rounded toward zero and added as a 16-bit number. Later territories overwrite earlier ones where their areas meet, and a pad height is read after the earlier territories have changed the heights.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx, esi, edi ; 0x43ed8d-0x43ed95
i32 territory_number = 0     # record 0 is visited too           ; 0x43ed96-0x43ed9b
while sx16(i16[0x47fb68] territory count) >= territory_number (signed)     # tested at the start of each pass; the record numbered by the count is included ; 0x43ef52-0x43ef5c
{
    ptr territory = 0x4f241e + territory_number * 0x6ce     # territory records; signed multiply, low 32 bits kept ; 0x43eda0-0x43eda7
    if u8[territory + 0x21] terrain != 0 and sx8(i8[territory + 0x74]) settlement cell index != -1     # land with a settlement cell ; 0x43edad-0x43edbc
    {
        ptr cell = u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4]     # the settlement cell's record ; 0x43edc2-0x43edc6
        i32 left = sx8(i8[cell + 0]) << 5     # column x 32, the cell's first pixel column ; 0x43edcd-0x43edd0
        i32 top = sx8(i8[cell + 1]) << 5     # row x 32, the cell's first pixel row ; 0x43edd3-0x43eddd
        ptr corner_pixel = u32[0x4dd880] + (lower32(top * i32[0x4dd888] row length) + left) * 2     # signed 64-bit product, low 32 bits kept ; 0x43ede0-0x43edea
        i32 pad_height = sx16(i16[corner_pixel + (i32[0x4dd888] << 4) * 2 + 0x20])     # the pixel at row top + 16, column left + 16 ; 0x43edf0-0x43edfe
        if pad_height < 2 (signed), pad_height = 2               ; 0x43ee01-0x43ee07
        i32 y = top - 10                                         ; 0x43ee0e-0x43ee14
        while y < top + 0x2a (signed)     # rows top - 10 to top + 41 ; 0x43ef41-0x43ef49
        {
            i32 x = left - 10                                    ; 0x43ee19-0x43ee1c
            while x < left + 0x2a (signed)     # columns left - 10 to left + 41 ; 0x43ef35-0x43ef3a
            {
                if x >= 0 and y >= 0 and x < i32[0x4dd888] row length and y < i32[0x4dd884] picture height (all signed)     # inside the picture ; 0x43ee21-0x43ee43
                {
                    ptr pixel = u32[0x4dd880] + (lower32(y * i32[0x4dd888]) + x) * 2     # signed multiply, low 32 bits kept ; 0x43ee49-0x43ee56
                    if left > x or x > left + 0x20 or y < top or y > top + 0x20 (all signed)     # outside the 33 x 33 pad block ; 0x43ee5c-0x43ee74
                    {
                        if i16[pixel] > 0 (signed)     # land only ; 0x43ee7a-0x43ee7e
                        {
                            i32 difference = pad_height - sx16(i16[pixel]) ; 0x43ee84-0x43ee8c
                            i32 column_distance_tenths = 0               ; 0x43ee8f-0x43ee91
                            i32 row_distance_tenths = 0                  ; 0x43ee94-0x43ee96
                            if left > x (signed), column_distance_tenths = (left - x) * 10 ; 0x43ee99-0x43eea6
                            if x > left + 0x20 (signed), column_distance_tenths = (x - (left + 0x20)) * 10 ; 0x43eea9-0x43eebe
                            if y < top (signed), row_distance_tenths = (top - y) * 10 ; 0x43eec1-0x43eed0
                            if y > top + 0x20 (signed), row_distance_tenths = (y - (top + 0x20)) * 10 ; 0x43eed3-0x43eeee
                            i32 distance_percent = column_distance_tenths if column_distance_tenths > row_distance_tenths (signed), else row_distance_tenths ; 0x43eef1-0x43ef03
                            i32 change = lower32((100 - distance_percent) * difference) / 100     # signed 64-bit product, low 32 bits sign-extended; signed division rounds toward zero, quotient kept; x kept across it ; 0x43ef06-0x43ef1b
                            u16[pixel] = trunc16(u16[pixel] + trunc16(change))     # 16-bit add, wraps ; 0x43ef1e-0x43ef25
                        }
                    }
                    else
                    {
                        if i16[pixel] > 0 (signed)     # land only ; 0x43ef27-0x43ef2b
                        {
                            u16[pixel] = trunc16(pad_height)     ; 0x43ef2d-0x43ef31
                        }
                    }
                }
                x = x + 1                                        ; 0x43ef34
            }
            y = y + 1                                            ; 0x43ef40
        }
    }
    territory_number = territory_number + 1                      ; 0x43ef4f
}
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret              ; 0x43ef62-0x43ef68
```
