# 0x43a978 PanelPictureListItemDrawOnDeviceContext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a978 |
| Name | PanelPictureListItemDrawOnDeviceContext |
| Range | 0x43a978-0x43ac05 653 sha256:934d60885dfeb82ddaa0f2eb421005d3b68099be20ddb1db374dc2bcca6a97b9 |
| System | 13 |
| File | 13_interface/0x43a978_PanelPictureListItemDrawOnDeviceContext.md |
| Status | written |
| Build order | 5 |
| Tracker | 1257 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x1c; draw_item:ptr@[ebp+8] (Windows draw-item record: +0x10 state, +0x18 device context, +0x1c item rectangle); state:i32@[ebp+0xc] (bit 0 selected; -1 fills no background and sets no text color); frame_record:ptr@[ebp+0x10] (sprite frame record, 0 for no picture); text:ptr@[ebp+0x14] (zero-ended, 0 for none); box_width:i32@[ebp+0x18] (rounded up to even in place when there is a picture); box_height:i32@[ebp+0x1c]; text_format:u32@[ebp+0x20] (DrawTextA format bits) |
| Returns | none (eax holds what the last SelectObject returned) |
| Reads | draw_item + 0x10 (u8 state bits, bit 0 selected), + 0x18 (ptr device context), + 0x1c to + 0x28 (i32 left, top, right, bottom); frame_record + 0x4 (i16 width), + 0x6 (i16 height), + 0x8 (ptr loaded pixels, 0 when not loaded), + 0xc (u32 offset in SPRITELG.DAT); 0x47d924:ptr game palette handle; 0x47d973:text 'SPRITELG.DAT'; 0x4e11a8:bytes shared picture buffer (after the file read) |
| Writes | 0x4e11a8:bytes shared picture buffer (width x height bytes from SPRITELG.DAT, only when frame_record + 0x8 is 0); the pointer picture record 0x4d1e20 cleared through 0x430a1d (same condition); draw_item + 0x1c (moved for the text, then put back); the 2,500-byte local box buffer [ebp-0x9dc]; the device context's pixels, text color and background mode (transparent) |
| Random | none |
| Calls | 0x465b09; 0x465b45; 0x465b3f; 0x465b0f; 0x465b03; 0x465b63; 0x465b1b; 0x4305b5 GraphicsObjectDelete; 0x465afd; 0x430a1d PointerPictureRemove; 0x4406c7 FileBytesAtOffsetRead; 0x45f34c; 0x43a8e2 ScreenPictureCopyToDeviceContext; 0x465a19 |
| Called by | 0x426b88 SkirineenResourceTradeDialogProcedure; 0x456c74 UnitTypeListRowDraw; 0x45866a StatisticsDialogColonistFiguresRowDraw; 0x4586fe StatisticsDialogListRowDraw; 0x458efa EventLogDialogRowDraw; 0x45c28d SelectBuildingDialogListRowDraw |
| Data | sprite_groups.json#frame_record |
| Tests |  |

## What it does

Draws an owner-drawn list, combo or control item: the item rectangle navy with white text (state bit 0) or white with black text (nothing for state -1), the picture at its top-left and the text box_width + 8 to the right. A picture of exactly the box's size and at least 32 wide is copied as it is; any other of up to 2,500 pixels is centered in the box with pixel 0 transparent, on navy or palette index 255 by the draw-item record's own selected bit; a larger one is not drawn.

## How it is used

Black Market Resources icons 38-47 (0x426b88, state -1, no text, the control's own size); unit rows 32 x 32 (0x456c74: Building Production unit queue, Build Unit, Purchase Arms); the colony tree of 0x4586fe, 40 x 40 icons, and its morale bar of colonist pictures (0x45866a, state -1, each at its own size); the Event Log rows 32 x 32 (0x458efa); the Select Building rows with the 80 x 60 portrait (0x45c28d).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x9dc; push ebx; push esi; push edi     # locals: selected_background [ebp-4], previous_pen [ebp-8], previous_brush [ebp-0xc], box_pixels [ebp-0x10], box_row [ebp-0x14], row [ebp-0x18], box_buffer 2,500 bytes at [ebp-0x9dc] ; 0x43a978-0x43a983
ptr frame_record = argument 3     # + 4 width, + 6 height, + 8 loaded pixels, + 0xc offset in SPRITELG.DAT; 0 for no picture ; 0x43a984
ptr draw_item = argument 1     # draw-item record: + 0x10 state (bit 0 selected), + 0x18 device context, + 0x1c item rectangle (left, top, right, bottom) ; 0x43a987
ptr device_context = u32[draw_item + 0x18]                   ; 0x43a98a
ptr previous_palette = SelectPalette 0x465b09(device_context, u32[0x47d924], 0)     # 0x47d924 game palette handle; not realized ; 0x43a98d-0x43a99b
SelectPalette 0x465b09(device_context, previous_palette, 0)     # put back at once ; 0x43a99d-0x43a9a1
u32 selected_background = GetNearestPaletteIndex 0x465b45(previous_palette, 0x800000)     # the index nearest navy (0, 0, 128) in the palette the device context had, not in the game palette ; 0x43a9a6-0x43a9b1
ptr previous_pen = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(8))     # 8 NULL_PEN: the rectangles below get no outline ; 0x43a9b4-0x43a9c2
SetBkMode 0x465b03(device_context, 1)     # 1 TRANSPARENT    ; 0x43a9c5-0x43a9c8
if argument 2 != -1     # argument 2 state; -1 fills nothing and leaves the text color ; 0x43a9cd-0x43a9d1
    if (u8 argument 2 & 1) != 0     # bit 0 ODS_SELECTED     ; 0x43a9d7-0x43a9db
        ptr navy_brush = CreateSolidBrush 0x465b63(0x800000)     # navy ; 0x43a9dd-0x43a9e7
        ptr previous_brush = SelectObject 0x465b0f(device_context, navy_brush) ; 0x43a9e9-0x43a9f0
        Rectangle 0x465b1b(device_context, i32[draw_item + 0x1c], i32[draw_item + 0x20], i32[draw_item + 0x24], i32[draw_item + 0x28])     # the item rectangle ; 0x43a9f3-0x43aa0c
        SelectObject 0x465b0f(device_context, previous_brush) ; 0x43aa11-0x43aa15
        GraphicsObjectDelete 0x4305b5(navy_brush)            ; 0x43aa1a-0x43aa1b
        SetTextColor 0x465afd(device_context, 0xffffff)     # white; then past the else branch ; 0x43aa20-0x43aa2b
    else
        previous_brush = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(0))     # 0 WHITE_BRUSH ; 0x43aa2d-0x43aa3b
        Rectangle 0x465b1b(device_context, i32[draw_item + 0x1c], i32[draw_item + 0x20], i32[draw_item + 0x24], i32[draw_item + 0x28])     # the item rectangle ; 0x43aa3d-0x43aa56
        SetTextColor 0x465afd(device_context, 0)     # black ; 0x43aa5b-0x43aa5e
        SelectObject 0x465b0f(device_context, previous_brush) ; 0x43aa63-0x43aa65
    end
end
# argument 5 is box_width (changed in place), argument 6 box_height
if frame_record != 0                                         ; 0x43aa6a-0x43aa6c
    box_width = (box_width + 1) & 0xfffe     # rounded up to even; with no picture it is left as given ; 0x43aa72-0x43aa7b
    if u32[frame_record + 8] == 0     # the picture is not in memory ; 0x43aa7e-0x43aa82
        PointerPictureRemove 0x430a1d()     # drops a picture carried on the pointer, whose save-under buffer is the same 0x4e11a8 ; 0x43aa84
        FileBytesAtOffsetRead 0x4406c7(0x47d973 "SPRITELG.DAT", 0x4e11a8, u32[frame_record + 0xc], sx16(i16[frame_record + 4]) * sx16(i16[frame_record + 6]))     # into the shared picture buffer, width x height bytes (lower 32 bits of the product); the result is not read ; 0x43aa89-0x43aaa1
        ptr frame_pixels = 0x4e11a8     # 0x4e11a8 shared picture buffer; then past the else branch ; 0x43aaa6-0x43aaab
    else
        frame_pixels = u32[frame_record + 8]                 ; 0x43aaad
    end
    ptr box_pixels = 0     # 0 draws no picture              ; 0x43aab0-0x43aab2
    if sx16(i16[frame_record + 4]) == box_width and sx16(i16[frame_record + 6]) == box_height and i16[frame_record + 4] >= 0x20 (signed)     # exactly the box's size and at least 32 wide ; 0x43aab5-0x43aacc
        box_pixels = frame_pixels     # shown as it is, pixel 0 included ; 0x43aba1
    else if sx16(i16[frame_record + 4]) * sx16(i16[frame_record + 6]) <= 0x9c4 (signed)     # at most 2,500 pixels; a larger frame is not drawn ; 0x43aad2-0x43aae1
        box_pixels = address of box_buffer     # [ebp-0x9dc], 2,500 bytes; nothing checks that box_width x box_height fits in it ; 0x43aae7-0x43aaed
        if (u8[draw_item + 0x10] & 1) != 0     # the record's own state, not argument 2 ; 0x43aaf0-0x43aaf7
            call 0x45f34c(address of box_buffer, selected_background, 0x9c4)     # C runtime memset: 2,500 bytes of the navy index (its low byte); cdecl; then past the else branch ; 0x43aaf9-0x43ab10
        else
            call 0x45f34c(address of box_buffer, 0xff, 0x9c4)     # C runtime memset: palette index 255; cdecl ; 0x43ab12-0x43ab28
        end
        box_pixels = box_pixels + (box_width - sx16(i16[frame_record + 4])) / 2     # centered; signed, rounds toward zero ; 0x43ab2b-0x43ab3b
        box_pixels = box_pixels + ((box_height - sx16(i16[frame_record + 6])) / 2) * box_width     # signed, rounds toward zero; product's lower 32 bits kept ; 0x43ab3e-0x43ab52
        ptr box_row = box_pixels                             ; 0x43ab55-0x43ab58
        i32 row = 0                                          ; 0x43ab5b-0x43ab60
        while sx16(i16[frame_record + 6]) > row (signed)     # tested before each pass ; 0x43ab8d-0x43ab94
            i32 column = 0                                   ; 0x43ab62-0x43ab64
            while column < sx16(i16[frame_record + 4]) (signed)     # tested before each pass ; 0x43ab76-0x43ab7c
                if u8[frame_pixels + column] != 0     # pixel 0 is transparent ; 0x43ab66-0x43ab6a
                    u8[box_row + column] = u8[frame_pixels + column] ; 0x43ab6c-0x43ab72
                end
                column = column + 1                          ; 0x43ab75
            end
            frame_pixels = frame_pixels + sx16(i16[frame_record + 4]) ; 0x43ab7e-0x43ab82
            box_row = box_row + box_width                    ; 0x43ab84-0x43ab87
            row = row + 1                                    ; 0x43ab8a
        end
        box_pixels = address of box_buffer                   ; 0x43ab96-0x43ab9f
    end
    if box_pixels != 0                                       ; 0x43aba4-0x43aba8
        ScreenPictureCopyToDeviceContext 0x43a8e2(device_context, draw_item + 0x1c, box_pixels, box_width, box_height)     # at the item rectangle's top-left; opaque ; 0x43abaa-0x43abbb
    end
end
if argument 4 != 0     # argument 4 text, 0 for none          ; 0x43abc0-0x43abc4
    i32[draw_item + 0x1c] = i32[draw_item + 0x1c] + (box_width + 8)     # the text starts 8 pixels right of the picture box ; 0x43abc6-0x43abcf
    DrawTextA 0x465a19(device_context, argument 4, -1, draw_item + 0x1c, argument 7)     # -1 zero-ended text; argument 7 the text format ; 0x43abd2-0x43abe2
    i32[draw_item + 0x1c] = i32[draw_item + 0x1c] - (box_width + 8)     # the rectangle's left put back ; 0x43abe7-0x43abf0
end
SelectObject 0x465b0f(device_context, previous_pen)     # the text color and the transparent background mode stay changed ; 0x43abf3-0x43abf7
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x1c ; 0x43abfc-0x43ac02
```
