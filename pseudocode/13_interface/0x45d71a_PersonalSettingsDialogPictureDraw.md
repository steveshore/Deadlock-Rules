# 0x45d71a PersonalSettingsDialogPictureDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d71a |
| Name | PersonalSettingsDialogPictureDraw |
| Range | 0x45d71a-0x45d73c 34 sha256:c618d819e9fdfc2d3bd29bce2056e98a76b9dd8ce4c02883631e58009a3a56dc |
| System | 13 |
| File | 13_interface/0x45d71a_PersonalSettingsDialogPictureDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 2025 |
| Rules | F37.10 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the Personal Settings dialog's window, not read); draw_item:ptr@[ebp+0xc] (lParam of WM_DRAWITEM: the DRAWITEMSTRUCT) |
| Returns | none (eax holds the DRAWITEMSTRUCT address, or what 0x43acea left) |
| Reads | draw_item + 0x4 (u32 control id), + 0x14 (u32 the control's window), + 0x18 (u32 its device context); 0x481b6c: picture record passed as the third argument of 0x43acea, sprite group 014 frame 9 (not read here) |
| Writes | none (the control's pixels through 0x43acea) |
| Random | none |
| Calls | 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | 0x45d73c PersonalSettingsDialogProcedure |
| Data | sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The Personal Settings dialog's draw-item step (F37.10): for control 7, the picture at the top left, it draws picture record 0x481b6c (sprite group 014 frame 9, the 64 x 64 picture of the "Oolan's Advice" boxes) in the control through 0x43acea; any other owner-drawn control is left alone here (the Volume readouts 29 and 30 paint themselves, 0x45d30b).

## How it is used

Called by the Personal Settings dialog procedure 0x45d73c for WM_DRAWITEM (0x2b, at 0x45d7c3), which then returns 1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x45d71a-0x45d71b
ptr draw_item = argument 2     # lParam of WM_DRAWITEM: the DRAWITEMSTRUCT ; 0x45d71d
u32 control_id = u32[draw_item + 0x4]     # DRAWITEMSTRUCT +4: the control's id ; 0x45d720
if control_id - 7 == 0     # control 7: the picture at the top left ; 0x45d723-0x45d726
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[draw_item + 0x14] control_window, u32[draw_item + 0x18] device_context, 0x481b6c)     # picture record 0x481b6c: sprite group 014 frame 9 (64 x 64), the picture of the "Oolan's Advice" boxes ; 0x45d728-0x45d733
end
frame pop ebp; ret 8                                         ; 0x45d738-0x45d739
```
