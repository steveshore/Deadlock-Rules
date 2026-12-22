# 0x431a70 WorldMapViewStockpilesDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x431a70 |
| Name | WorldMapViewStockpilesDraw |
| Range | 0x431a70-0x431c08 408 sha256:b345afea93e4947bd8b1ca3c1573210853556c44a906d809f9b6906c5092aa65 |
| System | 13 |
| File | 13_interface/0x431a70_WorldMapViewStockpilesDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1067 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | 0x47a6a4:i32 ten column offsets of the stockpile slots from the name cell (copied to [ebp-0x38]); 0x47a6cc:i32 ten row offsets (copied to [ebp-0x60]); 0x477f7c:i32 stockpile slot table 0x477f74 + 8 resource (16 bytes a slot); 0x477f80:i32 stockpile slot table + 0xc icon frame number in sprite group 8; 0x47faf4:u32 isometric world view switch (0 top-down); 0x48276c:address of the frame records of sprite group 8, resource icons, 16 bytes each; 0x479554:ptr frame list of sprite group 19, status icons; territory + 0x1c (u8 flags, 0x40 crop plague), + 0x3a + 4 x resource (i32 stock), + 0x75 (i8 index of the name cell in the cell list); territory + 0x80 (ptr cell list, 4 bytes per entry); cell + 0 (i8 column), + 1 (i8 row); frame record + 0 (i16 hot spot x), + 2 (i16 hot spot y), + 4 (i16 width, also the row length), + 6 (i16 height), + 8 (ptr picture) |
| Writes | [ebp-0x8c] the 32-byte amount text |
| Random | none |
| Calls | 0x43144f WorldMapViewTopDownCellToPoint; 0x4323ef WorldMapViewIsometricCellToPoint; 0x43a60f ScreenPictureCopyInClipped; 0x441405 NumberToTextWithThousandsCommas; 0x44fb7e TextDrawCenteredInBox |
| Called by | 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

For each of the ten stockpile slots whose stock is not 0, draws the resource's icon in the slot's cell of the territory's block and the amount with thousands commas centered over it in palette color 255. With the Wood slot it also draws the crop plague icon over the Food slot when the territory has that flag, so a territory with no Wood shows none.

## How it is used

Both callers call it only in stockpiles mode and at seen level 2 or more.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x8c; push ebx; push esi; push edi     # 0x8c bytes of locals ; 0x431a70-0x431a7b
ptr territory = argument 1                                       ; 0x431a7c
i32 column_offsets[10] at [ebp - 0x38] = the ten 32-bit values at 0x47a6a4 (0, 1, 2, 3, 0, 1, 2, 3, 0, 3)     # rep movsd, 10 x 4 bytes; esi is kept on the stack around it ; 0x431a7f-0x431a8f
i32 row_offsets[10] at [ebp - 0x60] = the ten 32-bit values at 0x47a6cc (0, 0, 0, 0, 1, 1, 1, 1, 2, 2)     # rep movsd, 10 x 4 bytes ; 0x431a90-0x431aa0
i32 name_column = sx8(i8[ptr[territory + sx8(i8[territory + 0x75]) * 4 + 0x80]])     # cell list entry + 0x75 (the name cell); cell + 0 column; local [ebp-4] ; 0x431aa1-0x431aaf
i32 name_row = sx8(i8[ptr[territory + sx8(i8[territory + 0x75]) * 4 + 0x80] + 1])     # the entry read again; cell + 1 row; local [ebp-8] ; 0x431ab2-0x431ac1
i32 slot = 0                                                     ; 0x431ac4
while slot < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x431bf6-0x431bf9
    i32 resource = i32[0x477f7c + slot * 16]     # stockpile slot table 0x477f74 + 8: resource 1 to 10 ; 0x431ac6-0x431acb
    i32 icon_frame = i32[0x477f80 + slot * 16]     # stockpile slot table + 0xc: frame of sprite group 8; local [ebp-0x64] ; 0x431ad1-0x431adc
    # i32 box_x = local [ebp-0xc], i32 box_y = local [ebp-0x10]: the 32 x 32 box of the amount; icon_x = local [ebp-0x68], icon_y = local [ebp-0x6c]: the icon's point
    if u32[0x47faf4] isometric_view == 0     # top-down          ; 0x431adf-0x431ae6
        WorldMapViewTopDownCellToPoint 0x43144f(column_offsets[slot] + name_column, row_offsets[slot] + name_row, address of box_x, address of box_y)     # the cell's top left corner ; 0x431ae8-0x431b00
        i32 icon_x = box_x + 16     # the middle of the cell's bottom edge ; 0x431b05-0x431b0b
        i32 icon_y = box_y + 32                                  ; 0x431b0e-0x431b17
    else
        WorldMapViewIsometricCellToPoint 0x4323ef(column_offsets[slot] + name_column, row_offsets[slot] + name_row, address of box_x, address of box_y) ; 0x431b19-0x431b31
        icon_x = box_x                                           ; 0x431b36-0x431b39
        icon_y = box_y                                           ; 0x431b3c-0x431b3f
        box_x = box_x - 16     # the box stands on the point, centered across ; 0x431b42
        box_y = box_y - 32                                       ; 0x431b46
    end
    if i32[territory + resource * 4 + 0x3a] stock != 0     # a slot without stock draws nothing ; 0x431b4a-0x431b4f
        ptr icon = 0x48276c + (icon_frame << 4)     # frame records of sprite group 8, resource icons, 16 bytes each ; 0x431b55-0x431b5b
        ScreenPictureCopyInClipped 0x43a60f(ptr[icon + 8], sx16(i16[icon + 0]) + icon_x, sx16(i16[icon + 2]) + icon_y, sx16(i16[icon + 4]), sx16(i16[icon + 6]), sx16(i16[icon + 4]), 0)     # at the point plus the hot spot; width, height, row length = width, mode 0 (pixel 0 transparent) ; 0x431b61-0x431b84
        if slot == 1 and (u8[territory + 0x1c] & 0x40) != 0     # slot 1 is Wood (resource 3); flag 0x40: crop plague ; 0x431b89-0x431b92
            ptr plague_icon = ptr[0x479554] + 0x40     # sprite group 19 (status icons), frame 4 ; 0x431b94-0x431b99
            ScreenPictureCopyInClipped 0x43a60f(ptr[plague_icon + 8], sx16(i16[plague_icon + 0]) + icon_x - 32, sx16(i16[plague_icon + 2]) + icon_y - 16, sx16(i16[plague_icon + 4]), sx16(i16[plague_icon + 6]), sx16(i16[plague_icon + 4]), 0)     # 32 left and 16 up: over the Food slot, slot 0; with no Wood in stock it is not drawn ; 0x431b9c-0x431bc5
        end
        # u8 text[32] at [ebp - 0x8c]
        NumberToTextWithThousandsCommas 0x441405(i32[territory + resource * 4 + 0x3a], address of text) ; 0x431bca-0x431bd5
        TextDrawCenteredInBox 0x44fb7e(box_x, box_y, 32, 32, address of text, 0xff)     # palette color 255 ; 0x431bda-0x431bf0
    end
    slot = slot + 1                                              ; 0x431bf5
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x431bff-0x431c05
```
