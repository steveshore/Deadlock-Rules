# 0x43acea PaintingDrawInOwnerDrawnControl
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43acea |
| Name | PaintingDrawInOwnerDrawnControl |
| Range | 0x43acea-0x43ade8 254 sha256:0e0bd90c84d4f714c2ecef5735daa06c51858b84e57171cb155f0fa10acd81f4 |
| System | 14 |
| File | 14_graphics/0x43acea_PaintingDrawInOwnerDrawnControl.md |
| Status | written |
| Build order | 5 |
| Tracker | 1259 |
| Rules | Assets: Planet paintings (.270416); UI U10.6 |
| Arguments | stdcall ret 0xc; window:ptr@[ebp+8] (the owner-drawn control's window, DRAWITEMSTRUCT +0x14); device_context:ptr@[ebp+0xc] (its device context, DRAWITEMSTRUCT +0x18); record:ptr@[ebp+0x10] (frame record: a 148 x 148 painting such as 0x484a8c + 16 x n, or a 64 x 64 frame of group 014 such as 0x481afc; never 0 from its callers) |
| Returns | none (eax holds what the last call left) |
| Reads | record +0x4:i16 width, +0x6:i16 height, +0x8:ptr pixels already in memory (0 when not loaded), +0xc:u32 offset in SPRITELG.DAT; 0x47d92c:16 bytes rectangle of zeros (left, top, right, bottom); 0x47d973:text 'SPRITELG.DAT'; 0x4dd8e0:u32 background tile bitmap (128 x 64); the control's client rectangle (GetClientRect) |
| Writes | 0x4e11a8:bytes shared picture buffer (width x height bytes read from SPRITELG.DAT through FileBytesAtOffsetRead 0x4406c7, only when record +0x8 is 0); the pointer picture record 0x4d1e20 cleared through 0x430a1d (same condition); the control's pixels (picture, bevel, tiled background); the device context's background mode set to transparent |
| Random | none |
| Calls | 0x430a1d PointerPictureRemove; 0x4406c7 FileBytesAtOffsetRead; 0x43a8e2 ScreenPictureCopyToDeviceContext; 0x43ac05 PanelBevelDrawOnDeviceContext; 0x465989; 0x465b03; 0x45f2dc; 0x43afac BoxFillWithTiledBitmap |
| Called by | 0x410c99; 0x426f31 SkirineenResourceTradeAmountDialogDrawItem; 0x433420 GameOptionsViewDialogProcedure; 0x4336f6 TerritoryMoraleDialogProcedure; 0x43d323 SetupGameStyleDialogProcedure; 0x43d678 SetupPlanetTypeDialogProcedure; 0x440e56 SalesPitchDialogProcedure; 0x44214a ResynchingMachinesDialogProcedure; 0x44ff1b TransferMaterialsDialogProcedure; 0x4551f4 SaleOfferSellerDialogProcedure; 0x45541a SaleOfferBuyerDialogProcedure; 0x4559b6 WaitingForGameDialogProcedure; 0x455b24 InitializingNetworkDialogProcedure; 0x455bcb AboutDeadlockDialogProcedure; 0x456cae BuildingProductionDialogDrawItem; 0x459008 SetupCustomDifficultyDialogProcedure; 0x459805 SetupGameOptionsDialogProcedure; 0x45a4c8 MessageBoxPictureDraw; 0x45a4ed SaveGamePromptDialogProcedure; 0x45a6cc WaitingForMorePlayersDialogProcedure; 0x45b0fc SetupMultiPlayerDialogProcedure; 0x45b442 ConstructionSiteDialogBuildingPortraitDraw; 0x45d1d0 SendMessageDialogProcedure; 0x45d71a PersonalSettingsDialogPictureDraw; 0x45e01e SetupStartMenuDialogProcedure; 0x45e681 SetTaxRatesDialogProcedure; 0x45ec40 WorldCreationDialogProcedure; 0x45f184 WaitEndTurnDialogProcedure |
| Data | sprite_groups.json#frame_record; sprite_groups.json#lists_without_group_entry; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Draws a frame record into an owner-drawn picture control: the picture (from memory at record +0x8, or else read from SPRITELG.DAT into the shared buffer 0x4e11a8 after dropping any picture on the pointer) opaque at the control's top-left corner (0, 0), a sunken one-pixel bevel over its outer pixels (0x43ac05), then the background tiled (0x43afac, 128 x 64) over the parts of the client area right of and below the picture.

## How it is used

The WM_DRAWITEM handler of the dialogs with a picture box: planet paintings in Planet Type, the start menu and World Creation (spec .270416), and the 64 x 64 group 014 frames of message boxes and other dialogs (UI U10.6).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x30; push ebx; push esi; push edi ; 0x43acea-0x43acf2
ptr record = argument 3     # frame record: +4 i16 width, +6 i16 height, +8 pixels already in memory (0 when not loaded), +0xc offset in SPRITELG.DAT ; 0x43acf3
ptr device_context = argument 2     # the owner-drawn control's device context ; 0x43acf6
ptr pixels = u32[record + 0x8]     # read before the test of record below, so a record of 0 would fault here ; 0x43acf9
if record != 0                                               ; 0x43acfc-0x43acfe
    if pixels == 0     # the picture is not in memory: read it from the file ; 0x43ad00-0x43ad02
        PointerPictureRemove 0x430a1d()     # drops any picture on the pointer and clears its record 0x4d1e20 (its save-under buffer is also 0x4e11a8) ; 0x43ad04
        pixels = 0x4e11a8     # the shared picture buffer ; 0x43ad09
        i32 byte_count = lower32(sx16(i16[record + 0x4]) * sx16(i16[record + 0x6]))     # width x height; signed product, lower 32 bits kept ; 0x43ad0e-0x43ad16
        FileBytesAtOffsetRead 0x4406c7(0x47d973, 0x4e11a8, u32[record + 0xc], byte_count)     # 'SPRITELG.DAT': byte_count bytes from the record's offset into the buffer ; 0x43ad18-0x43ad26
    end
    i32 picture_rectangle[4] = the 16 bytes at 0x47d92c     # local_0x10: left 0, top 0, right 0, bottom 0 (the data holds zeros); esi and edi are pushed and popped around the copy ; 0x43ad2b-0x43ad3d
    picture_rectangle.right = sx16(i16[record + 0x4])     # local_0x8: the width ; 0x43ad3e-0x43ad42
    picture_rectangle.bottom = sx16(i16[record + 0x6])     # local_0x4: the height ; 0x43ad45-0x43ad49
    ScreenPictureCopyToDeviceContext 0x43a8e2(device_context, address of picture_rectangle, pixels, sx16(i16[record + 0x4]), sx16(i16[record + 0x6]))     # the picture at the control's top-left corner (0, 0), opaque ; 0x43ad4c-0x43ad5c
    PanelBevelDrawOnDeviceContext 0x43ac05(device_context, address of picture_rectangle, 1)     # sunken bevel: one-pixel lines on the picture's own outer pixels, dark gray (75, 75, 75) top and left, white bottom and right ; 0x43ad61-0x43ad68
end
# right_strip: i32 rectangle at local_0x20: left, top (local_0x1c), right (local_0x18), bottom (local_0x14)
GetClientRect 0x465989(argument 1, address of right_strip)     # argument 1: the control's window; the whole client area ; 0x43ad6d-0x43ad74
SetBkMode 0x465b03(device_context, 1)     # TRANSPARENT ; 0x43ad79-0x43ad7c
# lower_strip: i32 rectangle at local_0x30: left, top (local_0x2c), right (local_0x28), bottom (local_0x24)
call 0x45f2dc(address of lower_strip, address of right_strip, 0x10)     # memory copy of the 16-byte client rectangle; cdecl, the caller removes 12 bytes ; 0x43ad81-0x43ad90
right_strip.left = sx16(i16[record + 0x4])     # the part right of the picture (full height); record is read even when it is 0 ; 0x43ad93-0x43ad97
if right_strip.left < right_strip.right (signed)             ; 0x43ad9a-0x43ada0
    BoxFillWithTiledBitmap 0x43afac(device_context, u32[0x4dd8e0], address of right_strip, 0x80, 0x40)     # tile the background bitmap 0x4dd8e0 on a 128 x 64 grid (light gray when tiled backgrounds 0x47d51c is 0) ; 0x43ada2-0x43adb4
end
lower_strip.top = sx16(i16[record + 0x6])     # the part below the picture (full width) ; 0x43adb9-0x43adbd
if lower_strip.top < lower_strip.bottom (signed)             ; 0x43adc0-0x43adc6
    BoxFillWithTiledBitmap 0x43afac(device_context, u32[0x4dd8e0], address of lower_strip, 0x80, 0x40)     # the same tile fill ; 0x43adc8-0x43adda
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x43addf-0x43ade5
```
