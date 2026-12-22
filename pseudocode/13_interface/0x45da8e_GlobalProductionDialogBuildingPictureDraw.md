# 0x45da8e GlobalProductionDialogBuildingPictureDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45da8e |
| Name | GlobalProductionDialogBuildingPictureDraw |
| Range | 0x45da8e-0x45db21 147 sha256:b002c7e70e39761a512db0271e1bd4408ceb5f4e16f364d5f7b90069845d984e |
| System | 13 |
| File | 13_interface/0x45da8e_GlobalProductionDialogBuildingPictureDraw.md |
| Status | written |
| Build order | 2 |
| Tracker | 2033 |
| Rules | Assets: Buildings |
| Arguments | stdcall ret 4; draw_item:ptr@[ebp+8] (the draw-item record, + 0x4 control id, + 0x14 control window, + 0x18 device context) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4af3bc+0x0:i16 building type of each Global Production control group record (+ 16 x group); 0x4979aa:i8 building table byte 6 portrait frame (40-byte rows from 0x4979a4); 0x47fa78:ptr local player record (+ 0x2 i8 race); 0x486314:ptr pixels of the group 000 portrait frame records (+ 0x8 of the 16-byte records at 0x48630c); 0x4dd8f4:u32 screen color planes; 0x4dd8f8:u32 screen bits a pixel |
| Writes | none |
| Random | none |
| Calls | 0x465aeb; 0x43af18 BitmapCopyToDeviceContext; 0x465b57; 0x465989; 0x43ac05 PanelBevelDrawOnDeviceContext |
| Called by | 0x45db21 GlobalProductionDialogProcedure |
| Data | dialogs.json#control_calls.control_group_table; buildings.csv; sprite_groups.json#groups; dialogs.json#dialogs.13700 |
| Tests |  |

## What it does

Draws one building picture of the Global Production dialog (controls 10 to 15): the 80 x 60 portrait of that control group's building type, the City Center's for the local player's race, with a sunken bevel round the control. When the bitmap cannot be made nothing is drawn.

## Pseudocode

```
# client_rectangle is at [ebp - 0x10] (16 bytes)
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi ; 0x45da8e-0x45da95
ptr draw_item = argument 1     # the draw-item record: + 0x4 control id, + 0x14 control window, + 0x18 device context ; 0x45da96
i32 group = i32[draw_item + 0x4] - 10     # controls 10 to 15 show the control groups 0 to 5 ; 0x45da99-0x45da9c
i32 building_type = sx16(i16[0x4af3bc + group * 16])     # 0x4af3bc Global Production control group table, + 0 building type ; 0x45da9f-0x45daa4
i32 frame_number = sx8(i8[0x4979aa + building_type * 40])     # building table byte 6 portrait frame ; 0x45daab-0x45daae
if group == 1     # City Center ; 0x45dab6-0x45dab7
    frame_number = frame_number + sx8(i8[u32[0x47fa78] + 0x2])     # 0x47fa78 local player record, + 0x2 race ; 0x45dab9-0x45dac2
end
# 0x486314 is the pixels pointer (+ 0x8) of the group 000 portrait frame records (0x48630c, 16 bytes each); this routine neither tests it nor loads the frame
ptr bitmap = CreateBitmap 0x465aeb(80, 60, u32[0x4dd8f4], u32[0x4dd8f8], u32[0x486314 + frame_number * 16])     # width, height, 0x4dd8f4 screen color planes, 0x4dd8f8 screen bits a pixel, pixels ; 0x45dac4-0x45dae2
if bitmap != 0 ; 0x45dae4-0x45dae6
    BitmapCopyToDeviceContext 0x43af18(u32[draw_item + 0x18], bitmap, 0, 0, 80, 60)     # to (0, 0), 80 x 60 ; 0x45dae8-0x45daf4
    DeleteObject 0x465b57(bitmap) ; 0x45daf9-0x45dafa
    GetClientRect 0x465989(u32[draw_item + 0x14], address of client_rectangle) ; 0x45daff-0x45db06
    PanelBevelDrawOnDeviceContext 0x43ac05(u32[draw_item + 0x18], address of client_rectangle, 1)     # 1: sunken ; 0x45db0b-0x45db14
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x45db19-0x45db1e
```
