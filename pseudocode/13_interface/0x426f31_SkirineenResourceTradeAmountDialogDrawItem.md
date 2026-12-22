# 0x426f31 SkirineenResourceTradeAmountDialogDrawItem
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426f31 |
| Name | SkirineenResourceTradeAmountDialogDrawItem |
| Range | 0x426f31-0x426f99 104 sha256:8a341a0c3d5dd641c846d3e69561c964018298906a805260d9f77c93e28bb954 |
| System | 13 |
| File | 13_interface/0x426f31_SkirineenResourceTradeAmountDialogDrawItem.md |
| Status | written |
| Build order | 6 |
| Tracker | 869 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; control:u16@[ebp+8] (control id, the low 16 bits of the WM_DRAWITEM word parameter); draw_item:ptr@[ebp+0xc] (the draw-item record) |
| Returns | none (eax is left as the last call left it; the caller 0x426f99 returns 1) |
| Reads | 0x4844ac:frame record group 021 frame 0, minus button (+0x4 width, +0x6 height, +0x8 loaded picture): 0x4844b0:i16 width, 0x4844b2:i16 height, 0x4844b4:u32 loaded picture; 0x4844bc:frame record group 021 frame 1, plus button: 0x4844c0:i16 width, 0x4844c2:i16 height, 0x4844c4:u32 loaded picture; 0x481bcc frame record 15 of sprite group 014 (the address is passed); draw_item + 0x14 (u32 control window), + 0x18 (u32 device context) |
| Writes | none |
| Random | none |
| Calls | 0x43acea PaintingDrawInOwnerDrawnControl; 0x43ade8 PanelPictureButtonDrawOnDeviceContext |
| Called by | 0x426f99 SkirineenResourceTradeAmountDialogProcedure |
| Data | sprite_groups.json#groups; sprite_groups.json#group_014_frames; dialogs.json#dialogs.13050 |
| Tests |  |

## What it does

Draws the owner-drawn controls of Trading Materials 13050: control 7 gets picture 15 of sprite group 014, and the arrows 53 and 63 get the minus and plus picture buttons of sprite group 021. Other controls are left alone.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x426f31-0x426f32
ptr draw_item = argument 2     # the draw-item record: + 0x14 control window, + 0x18 device context ; 0x426f34-0x426f37
u16 control = u16 argument 1                                 ; 0x426f39
if control == 7     # the picture                            ; 0x426f3d-0x426f41
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[draw_item + 0x14], u32[draw_item + 0x18], 0x481bcc)     # 0x481bcc: frame record 15 of sprite group 014 ; 0x426f51-0x426f61
else if control == 53     # the minus arrow (control - 7 - 0x2e) ; 0x426f43-0x426f47
    ptr frame_record = 0x4844ac     # sprite group 021 frame 0, minus button ; 0x426f63
    PanelPictureButtonDrawOnDeviceContext 0x43ade8(draw_item, u32[frame_record + 8], sx16(i16[frame_record + 4]), sx16(i16[frame_record + 6]))     # its loaded picture, width and height ; 0x426f68-0x426f7b
else if control == 63     # the plus arrow (control - 53 - 10); any other control is left alone ; 0x426f49-0x426f4f
    ptr frame_record = 0x4844bc     # sprite group 021 frame 1, plus button ; 0x426f7d
    PanelPictureButtonDrawOnDeviceContext 0x43ade8(draw_item, u32[frame_record + 8], sx16(i16[frame_record + 4]), sx16(i16[frame_record + 6]))     # its loaded picture, width and height ; 0x426f82-0x426f90
end
frame pop ebp; ret 8                                         ; 0x426f95-0x426f96
```
