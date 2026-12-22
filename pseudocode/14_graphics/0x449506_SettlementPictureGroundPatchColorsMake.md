# 0x449506 SettlementPictureGroundPatchColorsMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449506 |
| Name | SettlementPictureGroundPatchColorsMake |
| Range | 0x449506-0x4496e9 483 sha256:c6bce8a806d585e030b7c06b2acfd421a87653fe846f92a9424aaa469fdd0ceb |
| System | 14 |
| File | 14_graphics/0x449506_SettlementPictureGroundPatchColorsMake.md |
| Status | written |
| Build order | 0 |
| Tracker | 1624 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x14; column:i32@[ebp+8] (column of the world-picture pixel in the 7 x 7 block, 1 to 5 from the caller); row:i32@[ebp+0xc] (row in the 7 x 7 block, 1 to 5); colors:ptr@[ebp+0x10] (7 x 7 color bytes round the 5 x 5 block, 7 bytes a row, from 0x4490a7); patch:ptr@[ebp+0x14] (100 bytes written: the 10 x 10 patch, 10 bytes a row); detail:i32@[ebp+0x18] (Settlement Detail level 1 to 4, 0x47fad8, F37.10) |
| Returns | none |
| Reads | 0x4dd888:i32 world picture width in pixels (row width in bytes); 0x4dd884:i32 world picture height in pixels; 0x577c68-0x577f68:i32 noise table (192 values 0 to 127, made by 0x448f63); 0x577f68:i32 noise index; colors + row * 7 + column (center), - 7 (above), - 1 (left), + 1 (right), + 7 (below):u8 |
| Writes | 0x577f68:i32 noise index (one step per speckle pixel tried; back to 0 after a band when above 101); patch + 0 to 99:u8 patch colors |
| Random | none |
| Calls | none |
| Called by | 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x449506-01 |

## What it does

Fills the 10 x 10 color patch of one world-picture pixel of the settlement or battle ground with the pixel's own color; from detail 3 (Medium) on, for each of the four neighbors (above, below, left, right, in that order) whose color differs, the five patch rows or columns next to that neighbor take its color where the next noise value is below 60, 50, 40, 30 and 20 from the edge inwards. Later passes overwrite earlier ones where the bands cross, so the right-hand neighbor wins the corners it shares.

## How it is used

Called by the ground builder 0x449bd3 for each of the 25 pixels of a square's 5 x 5 block, after 0x44916e has made the patch heights; 0x448f8b then draws the patch.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # push ecx makes room for the four neighbor color bytes ; 0x449506-0x44950c
i32 row = argument 2     # row in the 7 x 7 color block, 1 to 5 from the caller ; 0x44950d
i32 column = argument 1     # column in the 7 x 7 color block, 1 to 5 from the caller ; 0x449510
if column < 0 (signed) or row < 0 (signed) or column >= i32[0x4dd888] (signed) or row >= i32[0x4dd884] (signed)     # world picture width and height in pixels, not the block's size ; 0x449513-0x449529
    u8 center_color = 0                                         ; 0x44953d
else
    center_color = u8[argument 3 + row * 7 + column]     # row * 8 - row, color block of 7 bytes a row ; 0x44952b-0x449538
    jump past the then part                                    ; 0x44953b
end
i32 index = 0                                                    ; 0x44953f
while index < 100 (signed)     # tested at the end of each pass; the first pass always runs ; 0x449548-0x44954b
    u8[argument 4 + index] = center_color     # the 10 x 10 patch, row by row ; 0x449541-0x449544
    index = index + 1                                            ; 0x449547
end
if i32 argument 5 < 3 (signed), return     # detail level below Medium: one flat color ; 0x44954d-0x449551
ptr center = argument 3 + row * 7 + column                       ; 0x449557-0x449561, 0x44956b-0x449575, 0x44957f-0x449589, 0x449593-0x44959d
u8 color_above = u8[center - 7]     # local_0x1 ; 0x449564-0x449568
u8 color_left = u8[center - 1]     # local_0x2 ; 0x449578-0x44957c
u8 color_right = u8[center + 1]     # local_0x3 ; 0x44958c-0x449590
u8 color_below = u8[center + 7]     # local_0x4 ; 0x4495a0-0x4495a4
# the neighbor above: patch rows 0 to 4, all 10 columns, threshold 60 in row 0 down to 20 in row 4
if center_color != color_above                                 ; 0x4495a7-0x4495aa
    ptr out = argument 4                                         ; 0x4495ac
    i32 band = 0                                                 ; 0x4495af
    i32 threshold = 60                                           ; 0x4495b1
    while band < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4495dd-0x4495e0
        i32 step = 0                                             ; 0x4495b6
        while step < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4495d4-0x4495d7
            i32 noise_index = i32[0x577f68]     # noise index ; 0x4495b8
            i32[0x577f68] = noise_index + 1                      ; 0x4495be
            if threshold > i32[0x577c68 + noise_index * 4] (signed), u8[out] = color_above     # noise table, values 0 to 127 ; 0x4495c4-0x4495d0
            step = step + 1                                      ; 0x4495d2
            out = out + 1                                        ; 0x4495d3
        end
        band = band + 1                                          ; 0x4495d9
        threshold = threshold - 10                               ; 0x4495da
    end
    if i32[0x577f68] > 101 (signed), i32[0x577f68] = 0     # checked once after the band, not at each draw ; 0x4495e2-0x4495ed
end
# the neighbor below: patch rows 9 down to 5, columns 9 down to 0, threshold 60 in row 9 down to 20 in row 5
if center_color != color_below                                 ; 0x4495f2-0x4495f5
    out = argument 4 + 99                                        ; 0x4495f7-0x4495fa
    band = 0                                                     ; 0x4495fd
    threshold = 60                                               ; 0x4495ff
    while band < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44962b-0x44962e
        step = 0                                                 ; 0x449604
        while step < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x449622-0x449625
            noise_index = i32[0x577f68]                          ; 0x449606
            i32[0x577f68] = noise_index + 1                      ; 0x44960c
            if threshold > i32[0x577c68 + noise_index * 4] (signed), u8[out] = color_below ; 0x449612-0x44961e
            step = step + 1                                      ; 0x449620
            out = out - 1                                        ; 0x449621
        end
        band = band + 1                                          ; 0x449627
        threshold = threshold - 10                               ; 0x449628
    end
    if i32[0x577f68] > 101 (signed), i32[0x577f68] = 0           ; 0x449630-0x44963b
end
# the neighbor to the left: in each patch row, columns 0 to 4, threshold 60 in column 0 down to 20 in column 4
if center_color != color_left                                  ; 0x449640-0x449643
    i32 row_start = 0                                            ; 0x449645
    while row_start < 100 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44967a-0x44967d
        out = argument 4 + row_start                             ; 0x449647-0x44964a
        step = 0                                                 ; 0x44964c
        threshold = 60                                           ; 0x44964e
        while step < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x449672-0x449675
            noise_index = i32[0x577f68]                          ; 0x449653
            i32[0x577f68] = noise_index + 1                      ; 0x449659
            if threshold > i32[0x577c68 + noise_index * 4] (signed), u8[out] = color_left ; 0x44965f-0x44966b
            step = step + 1                                      ; 0x44966d
            threshold = threshold - 10                           ; 0x44966e
            out = out + 1                                        ; 0x449671
        end
        row_start = row_start + 10                               ; 0x449677
    end
    if i32[0x577f68] > 101 (signed), i32[0x577f68] = 0           ; 0x44967f-0x44968a
end
# the neighbor to the right: in each patch row, columns 9 down to 5, threshold 60 in column 9 down to 20 in column 5
if center_color != color_right                                 ; 0x44968f-0x449692
    row_start = 0                                                ; 0x449694
    while row_start < 100 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4496cc-0x4496cf
        out = argument 4 + row_start + 9                         ; 0x449696-0x44969b
        step = 0                                                 ; 0x44969e
        threshold = 60                                           ; 0x4496a0
        while step < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4496c4-0x4496c7
            noise_index = i32[0x577f68]     # held in ecx, so the center color is lost from here on (no longer needed) ; 0x4496a5
            i32[0x577f68] = noise_index + 1                      ; 0x4496ab
            if threshold > i32[0x577c68 + noise_index * 4] (signed), u8[out] = color_right ; 0x4496b1-0x4496bd
            step = step + 1                                      ; 0x4496bf
            threshold = threshold - 10                           ; 0x4496c0
            out = out - 1                                        ; 0x4496c3
        end
        row_start = row_start + 10                               ; 0x4496c9
    end
    if i32[0x577f68] > 101 (signed), i32[0x577f68] = 0           ; 0x4496d1-0x4496dc
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x14      ; 0x4496e1-0x4496e6
```
