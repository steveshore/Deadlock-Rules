# 0x43ef69 OverviewMapBackdropSampleScaled
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ef69 |
| Name | OverviewMapBackdropSampleScaled |
| Range | 0x43ef69-0x43f039 208 sha256:de46c999b3b0f52c422e4e7121a89bb4cc3125a0ae795b1ffc3ae2431bb037c5 |
| System | 13 |
| File | 13_interface/0x43ef69_OverviewMapBackdropSampleScaled.md |
| Status | written |
| Build order | 0 |
| Tracker | 1340 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0xc; target:ptr@[ebp+8] (the picture to fill; 0: nothing is copied); scale:i32@[ebp+0xc] (target pixels per world cell); target_row_length:i32@[ebp+0x10] (bytes from one target row to the next) |
| Returns | none |
| Reads | 0x4dd87c:ptr world picture color map (one byte per pixel, 32 pixels per cell; 0 when there is none); 0x4dd888:i32 world picture row length in bytes; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells |
| Writes | target:u8 world width x scale by world height x scale pixels |
| Random | none |
| Calls | none |
| Called by | 0x44b794 WorldMapViewSatellitePictureDraw; 0x44bbe8 OverviewMapFitToWorldAndPictureMake |
| Data | none |
| Tests |  |

## What it does

Copies the world picture's color map (32 pixels per cell) into the target at the given scale, taking every 32 / scale-th pixel of every 32 / scale-th row. The remainder of 32 / scale is added up, and one more source pixel or row is skipped each time the sum reaches the scale.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi; push edi ; 0x43ef69-0x43ef71
i32 scale = argument 2     # target pixels per world cell ; 0x43ef72
ptr source_row = u32[0x4dd87c] world_picture_color_map     # one byte per pixel, 32 pixels per cell; local [ebp - 0x20] ; 0x43ef75-0x43ef7a
if source_row != 0 and argument 1 != 0     # argument 1 is the target; with no color map or no target nothing is copied ; 0x43ef7d-0x43ef8b
    i32 target_width = sx8(i8[0x47fb6a] world_width) * scale     # signed product, lower 32 bits kept; local [ebp - 0x14] ; 0x43ef91-0x43ef9a
    i32 target_height = sx8(i8[0x47fb6b] world_height) * scale     # signed product, lower 32 bits kept; local [ebp - 0x18] ; 0x43ef9d-0x43efa6
    i32 source_step = 32 / scale     # signed division, rounds toward zero, the quotient kept; a scale of 0 would end the program; local [ebp - 4] ; 0x43efa9-0x43efb1
    i32 step_remainder = 32 mod scale     # the same division, the remainder kept; local [ebp - 8] ; 0x43efb4-0x43efbc
    i32 source_row_step = u32[0x4dd888] world_picture_row_length * source_step     # lower 32 bits kept; local [ebp - 0xc] ; 0x43efbf-0x43efc7
    i32 row = 0     # local [ebp - 0x10] ; 0x43efca-0x43efcc
    i32 row_carry = 0     # local [ebp - 0x1c] ; 0x43efcf-0x43efd1
    while row < target_height (signed)     # tested before the first pass and at the end of each pass ; 0x43efd4-0x43efda, 0x43f028-0x43f02e
        ptr source = source_row ; 0x43efdc
        ptr target = argument 1     # start of the current target row ; 0x43efdf
        i32 column = 0 ; 0x43efe2
        i32 column_carry = 0 ; 0x43efe4
        while column < target_width (signed)     # tested before the first pass and at the end of each pass ; 0x43efe6-0x43efe9, 0x43effe-0x43f001
            u8[target] = u8[source] ; 0x43efeb-0x43efed
            target = target + 1 ; 0x43efef
            source = source + source_step ; 0x43eff0
            column_carry = column_carry + step_remainder ; 0x43eff3
            if column_carry >= scale (signed) ; 0x43eff6-0x43eff8
                column_carry = column_carry - scale ; 0x43effa
                source = source + 1     # one more source pixel ; 0x43effc
            end
            column = column + 1 ; 0x43effd
        end
        source_row = source_row + source_row_step ; 0x43f003-0x43f006
        row_carry = row_carry + step_remainder ; 0x43f009-0x43f00c
        if row_carry >= scale (signed) ; 0x43f00f-0x43f012
            row_carry = row_carry - scale ; 0x43f014
            source_row = source_row + u32[0x4dd888] world_picture_row_length     # one more source row ; 0x43f017-0x43f01c
        end
        argument 1 = argument 1 + argument 3     # next target row: argument 3 is the target's row length in bytes ; 0x43f01f-0x43f022
        row = row + 1 ; 0x43f025
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x43f030-0x43f036
```
