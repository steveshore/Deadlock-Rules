# 0x427324 SkirineenTechnologyDialogPicturePanelDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427324 |
| Name | SkirineenTechnologyDialogPicturePanelDraw |
| Range | 0x427324-0x4273be 154 sha256:c207bdda1b226f5fc4f1bb513d8474c34b05b1947c4bff2d05e22a3821f82056 |
| System | 13 |
| File | 13_interface/0x427324_SkirineenTechnologyDialogPicturePanelDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 877 |
| Rules | Assets |
| Arguments | stdcall ret 8; panel_window:ptr@[ebp+8] (the painting panel of the Skirineen technology dialog 10250, 0x4bf860; 0 draws nothing); painting:i32@[ebp+0xc] (technology number less 1, 0 to 34; below 0 draws nothing) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4af170:i8 frame number of sprite group 020 by painting number 0 to 17; 0x48437c frame list of sprite group 020, 16-byte frame records (the address is used as a number); 0x48484c the list of paintings 18 to 34 at 0x48496c less 18 x 16 bytes (the address is used as a number); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; panel window extra bytes + 0xc (its drawing surface number, through GetWindowLongA) |
| Writes | the pixels of the panel window's drawing surface (through 0x43a565, 0x43b39b and 0x43a1b8) |
| Random | none |
| Calls | 0x465935; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a565 BoxFillByModeInClipBox; 0x43b39b PaintingDrawCenteredFromFile; 0x43a1b8 BoxOutlineDrawInClipBox; 0x465929 |
| Called by | 0x427695 SkirineenTechnologyDialogOfferDescriptionShow |
| Data | technologies.csv; sprite_groups.json#groups; sprite_groups.json#lists_without_group_entry; dialogs.json#dialogs.10250 |
| Tests |  |

## What it does

Draws the painting panel of the Skirineen technology dialog 10250 on the panel window's own surface: black, then the technology's painting centered, then a sunken bevel round the edge; it then has the window painted again and goes back to surface 1. Nothing is drawn when there is no window or surface, or for a number below 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x427324-0x427328
i32 painting = argument 2     # technology number less 1     ; 0x427329
ptr panel_window = argument 1                                ; 0x42732c
if panel_window == 0, return                                 ; 0x42732f-0x427331
if painting < 0 (signed), return     # technology 0          ; 0x427337-0x427339
i32 surface = GetWindowLongA 0x465935(panel_window, 0xc)     # the number of the window's own drawing surface, kept in its extra bytes + 0xc ; 0x42733b-0x42733e
if surface == 0, return                                      ; 0x427343-0x427345
ScreenSurfaceSelectAsCurrent 0x439f66(surface)               ; 0x427347-0x427348
BoxFillByModeInClipBox 0x43a565(0, 0, i32[0x4d2d74] surface_width, i32[0x4d2d78] surface_height, 0, 1)     # fills the whole surface with palette index 0 (black); mode 1 = plain fill ; 0x42734d-0x427361
if painting < 18 (signed)     # technologies 1 to 18         ; 0x427366-0x427369
    ptr frame_record = 0x48437c + (sx8(i8[0x4af170 + painting]) << 4)     # frame number by painting number, then the 16-byte frame record of sprite group 020 ; 0x42736b-0x42737b
else
    frame_record = 0x48484c + (painting << 4)     # technologies 19 to 35: the list of 17 paintings at 0x48496c (0x48484c + 18 x 16) ; 0x42737d-0x427382
end
PaintingDrawCenteredFromFile 0x43b39b(frame_record)     # read from SPRITELG.DAT, centered ; 0x427388-0x427389
BoxOutlineDrawInClipBox 0x43a1b8(0, 0, i32[0x4d2d74] surface_width, i32[0x4d2d78] surface_height, 1, 2)     # mode 2 with value 1: a sunken bevel round the surface ; 0x42738e-0x4273a2
InvalidateRect 0x465929(panel_window, 0, 0)     # the whole window is to be painted again, its background not erased ; 0x4273a7-0x4273ac
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # back to surface 1 ; 0x4273b1-0x4273b3
frame pop esi; pop ebx; pop ebp; ret 8                       ; 0x4273b8-0x4273bb
```
