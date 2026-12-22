# 0x45b442 ConstructionSiteDialogBuildingPortraitDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b442 |
| Name | ConstructionSiteDialogBuildingPortraitDraw |
| Range | 0x45b442-0x45b4b0 110 sha256:f56f9cdfb0e3e9e10cfe45954fdc9a3bcfd68c31994bb3048c1705f69b4b1b21 |
| System | 13 |
| File | 13_interface/0x45b442_ConstructionSiteDialogBuildingPortraitDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1977 |
| Rules | Assets: Buildings |
| Arguments | stdcall ret 0xc; argument 1 (the dialog window, not read); control:u16@[ebp+0xc] (the control id); draw_item:ptr@[ebp+0x10] (the draw-item record, + 0x14 control window, + 0x18 device context) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x57f2bc:ptr construction-site building of the box (+ 0x4 i8 building type); 0x4979aa:i8 building table byte 6 portrait frame (40-byte rows from 0x4979a4); 0x47fa78:ptr local player record (+ 0x2 i8 race); 0x48630c:group 000 portrait frame records, 16 bytes each (the address is used as a number) |
| Writes | none |
| Random | none |
| Calls | 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | 0x45b64b ConstructionSiteDialogProcedure |
| Data | buildings.csv; sprite_groups.json#groups; dialogs.json#dialogs.10400 |
| Tests |  |

## What it does

Draws the construction-site box's control 7: the portrait of the building kept in 0x57f2bc, with the local player's race added to the frame number for Art Complex and City Center only.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45b442-0x45b443
ptr draw_item = argument 3     # the draw-item record: + 0x14 control window, + 0x18 device context ; 0x45b445
if u32[0x57f2bc] != 0     # 0x57f2bc construction-site building of the box ; 0x45b448-0x45b44f
    if u16 argument 2 == 7     # control 7, the portrait ; 0x45b451-0x45b456
        i32 frame_number = sx8(i8[0x4979aa + sx8(i8[u32[0x57f2bc] + 0x4]) * 40])     # building + 0x4 type; 0x4979aa building table byte 6 portrait frame ; 0x45b458-0x45b465
        if sx8(i8[u32[0x57f2bc] + 0x4]) == 22 or sx8(i8[u32[0x57f2bc] + 0x4]) == 33     # Art Complex, City Center ; 0x45b46d-0x45b489
            frame_number = frame_number + sx8(i8[u32[0x47fa78] + 0x2])     # 0x47fa78 local player record, + 0x2 race ; 0x45b48b-0x45b495
        end
        PaintingDrawInOwnerDrawnControl 0x43acea(u32[draw_item + 0x14], u32[draw_item + 0x18], 0x48630c + frame_number * 16)     # 0x48630c group 000 portrait frame records, 16 bytes each ; 0x45b497-0x45b4a7
    end
end
frame pop ebp; ret 0xc ; 0x45b4ac-0x45b4ad
```
