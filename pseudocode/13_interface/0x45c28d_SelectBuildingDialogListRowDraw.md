# 0x45c28d SelectBuildingDialogListRowDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c28d |
| Name | SelectBuildingDialogListRowDraw |
| Range | 0x45c28d-0x45c310 131 sha256:8ffa1d35533b4b0f03e702796fe1166af86f2fa9996da46362a194318b77642e |
| System | 13 |
| File | 13_interface/0x45c28d_SelectBuildingDialogListRowDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1997 |
| Rules | Assets: Buildings |
| Arguments | stdcall ret 8; argument 1 (not read); draw_item:ptr@[ebp+0xc] (the draw-item record, + 0x8 item number, + 0x10 item state) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x57f32c:u32 building type of each Select Building list row (by row); 0x4979a4:ptr building table name text (40-byte rows); 0x4979aa:i8 building table byte 6 portrait frame (40-byte rows from 0x4979a4); 0x47fa78:ptr local player record (+ 0x2 i8 race); 0x48630c:group 000 portrait frame records, 16 bytes each (the address is used as a number) |
| Writes | none |
| Random | none |
| Calls | 0x43a978 PanelPictureListItemDrawOnDeviceContext |
| Called by | 0x45c497 SelectBuildingDialogProcedure |
| Data | buildings.csv; sprite_groups.json#groups; dialogs.json#dialogs.12800 |
| Tests |  |

## What it does

Draws one row of the Select Building list: the building's 80 x 60 portrait with its name beside it. The frame number adds 3 x the local player's race for the three housing types and the race for Art Complex and City Center.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x45c28d-0x45c290
ptr draw_item = argument 2     # the draw-item record: + 0x8 item number (the row), + 0x10 item state; argument 1 is not read ; 0x45c291
if u32[draw_item + 0x8] < 35 (unsigned)     # row -1 (an empty list) fails this test too ; 0x45c294-0x45c298
    i32 building_type = u32[0x57f32c + u32[draw_item + 0x8] * 4]     # 0x57f32c building type of each Select Building list row ; 0x45c29a-0x45c29d
    if building_type < 35 (signed) ; 0x45c2a4-0x45c2a7
        i32 frame_number = sx8(i8[0x4979aa + building_type * 40])     # building table byte 6 portrait frame ; 0x45c2a9-0x45c2ac
        if building_type == 1 or building_type == 2 or building_type == 3     # Housing, Apartment Complex, Luxury Housing ; 0x45c2b4-0x45c2c1
            frame_number = frame_number + sx8(i8[u32[0x47fa78] + 0x2]) * 3     # 0x47fa78 local player record, + 0x2 race ; 0x45c2c3-0x45c2d0
        end
        if building_type == 22 or building_type == 33     # Art Complex, City Center ; 0x45c2d2-0x45c2da
            frame_number = frame_number + sx8(i8[u32[0x47fa78] + 0x2])     # the local player's race ; 0x45c2dc-0x45c2e6
        end
        PanelPictureListItemDrawOnDeviceContext 0x43a978(draw_item, u32[draw_item + 0x10], 0x48630c + frame_number * 16, u32[0x4979a4 + building_type * 40], 80, 60, 0x24)     # item state; 0x48630c group 000 portrait frame records, 16 bytes each; 0x4979a4 building table name text; picture width and height; DrawTextA format: one line, centered in height ; 0x45c2e8-0x45c306
    end
end
frame pop ebx; pop ebp; ret 8 ; 0x45c30b-0x45c30d
```
