# 0x45aa34 ResearchDialogPicturePanelDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45aa34 |
| Name | ResearchDialogPicturePanelDraw |
| Range | 0x45aa34-0x45aae7 179 sha256:822e3150df0572b2f60f1f19c5fcb201afa5af271a09e3f5fbc31d97df29eda4 |
| System | 13 |
| File | 13_interface/0x45aa34_ResearchDialogPicturePanelDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1969 |
| Rules | Assets |
| Arguments | stdcall ret 8; panel_window:ptr@[ebp+8] (the picture panel of Assign Research Project, 0 for none); painting:i32@[ebp+0xc] (technology number less 1; negative draws nothing) |
| Returns | none (eax is left over) |
| Reads | 0x484390:u16 width of frame 1 of sprite group 020 (0 when Force Small Sprites has emptied the paintings); 0x4af170:i8 group 020 frame of paintings 0 to 17 (0 to 11, 13, 14, 15, 12, 16, 17); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x48416c:frame record 3 of sprite group 015, the Technology help topic's picture (the address is passed only); 0x48437c:frame records of sprite group 020, technologies 1 to 18 (the address is passed only); 0x48484c:address 18 records before the second list of paintings 0x48496c, technologies 19 to 35 (the address is passed only) |
| Writes | none |
| Random | none |
| Calls | 0x465935; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a565 BoxFillByModeInClipBox; 0x43b39b PaintingDrawCenteredFromFile; 0x43a1b8 BoxOutlineDrawInClipBox; 0x465929 |
| Called by | 0x45aae7 ResearchDialogTechnologyDetailsShow |
| Data | dialogs.json#dialogs.10250; technologies.csv; sprite_groups.json#groups; sprite_groups.json#lists_without_group_entry |
| Tests |  |

## What it does

Draws the picture panel of Assign Research Project (10250): fills it black, draws the technology's painting centered from SPRITELG.DAT, or the Technology help topic's picture when the paintings have been emptied by Force Small Sprites, then a sunken bevel. It draws nothing without a panel window, without its surface or for a negative number.

## How it is used

Called when a technology is described (0x45ac57) with the panel window 0x57f2ac and the technology number less 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45aa34-0x45aa38
i32 painting = argument 2     # technology number less 1         ; 0x45aa39
ptr panel_window = argument 1                                    ; 0x45aa3c
if panel_window == 0, return                                     ; 0x45aa3f-0x45aa41
if painting < 0 (signed), return                                 ; 0x45aa47-0x45aa49
i32 surface = GetWindowLongA 0x465935(panel_window, 12)     # the number of the panel's own off-screen surface, kept at window long 12 ; 0x45aa4f-0x45aa52
if surface == 0, return                                          ; 0x45aa57-0x45aa59
ScreenSurfaceSelectAsCurrent 0x439f66(surface)                   ; 0x45aa5f-0x45aa60
BoxFillByModeInClipBox 0x43a565(0, 0, i32[0x4d2d74] surface_width, i32[0x4d2d78] surface_height, 0, 1)     # mode 1, plain fill with palette index 0, black ; 0x45aa65-0x45aa79
# each choice below gives the address of a 16-byte frame record
if u16[0x484390] == 0     # width of frame 1 of sprite group 020 (0x48437c + 16 + 4): 0 when Force Small Sprites has emptied the paintings ; 0x45aa7e-0x45aa86
    ptr picture = 0x48416c     # frame 3 of sprite group 015, the Technology help topic's picture, for every technology ; 0x45aa88-0x45aa8d
else if painting < 18 (signed)                                   ; 0x45aa8f-0x45aa92
    ptr picture = 0x48437c + (sx8(i8[0x4af170 + painting]) << 4)     # sprite group 020; the table holds 0 to 11, 13, 14, 15, 12, 16, 17 ; 0x45aa94-0x45aaa4
else
    ptr picture = 0x48484c + (painting << 4)     # painting 18 (technology 19) gives 0x48496c, the first record of the second list of paintings ; 0x45aaa6-0x45aaab
end
PaintingDrawCenteredFromFile 0x43b39b(picture)                   ; 0x45aab1-0x45aab2
BoxOutlineDrawInClipBox 0x43a1b8(0, 0, i32[0x4d2d74] surface_width, i32[0x4d2d78] surface_height, 1, 2)     # mode 2 with flag 1: a sunken bevel ; 0x45aab7-0x45aacb
InvalidateRect 0x465929(panel_window, 0, 0)     # the whole window, without erasing ; 0x45aad0-0x45aad5
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # back to surface 1 ; 0x45aada-0x45aadc
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x45aae1-0x45aae4
```
