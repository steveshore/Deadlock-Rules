# 0x43b6f0 PicturePanelWindowMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b6f0 |
| Name | PicturePanelWindowMake |
| Range | 0x43b6f0-0x43b795 165 sha256:e3c3706238f181aa1168df2e26ec3b03ad8d24d75a3a5f70da9379e0eef9945d |
| System | 13 |
| File | 13_interface/0x43b6f0_PicturePanelWindowMake.md |
| Status | written |
| Build order | 0 |
| Tracker | 1273 |
| Rules | UI U6.2 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the dialog's window; it holds frame control 43) |
| Returns | ptr@eax the panel window, 0 when it could not be made |
| Reads | 0x47d980:i32 constant point x (0); 0x47d984:i32 constant point y (0); 0x47d994:text '' (the window's title; the address is passed only); 0x47d995:text 'XenoWinG' (window class; the address is passed only); 0x4dd8bc:ptr program handle; 0x4dcec0:ptr picture panel window (read back) |
| Writes | 0x4dcec0:ptr picture panel window (0 when it could not be made) |
| Random | none |
| Calls | 0x465a61; 0x465953; 0x4659d1; 0x46592f |
| Called by | 0x42777d SkirineenTechnologyDialogInitialize; 0x43b795 HelpDialogInitialize; 0x45ac91 ResearchDialogInitialize |
| Data | dialogs.json |
| Tests |  |

## What it does

Makes the 148 x 148 picture panel of a dialog: a visible XenoWinG child window, control id 0x7fff, 8 pixels in from the top-left of frame control 43, kept in 0x4dcec0 and returned.

## How it is used

The panel of Deadlock Help (0x43b7b0), Research (0x45acf0) and the Skirineen technology dialog (0x4277c2).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi     # locals: point x [ebp-8] and y [ebp-4], panel_width [ebp-0xc], panel_height [ebp-0x10] ; 0x43b6f0-0x43b6f8
ptr dialog = argument 1                                      ; 0x43b6f9
i32[ebp - 8] = i32[0x47d980]     # 0x47d980 constant point x, 0 ; 0x43b6fc-0x43b702
i32[ebp - 4] = i32[0x47d984]     # 0x47d984 constant point y, 0 ; 0x43b705-0x43b70b
MapWindowPoints 0x465953(GetDlgItem 0x465a61(dialog, 0x2b), dialog, address of local_0x8, 1)     # the top-left of frame control 43, in the dialog's coordinates; 1 point ; 0x43b70e-0x43b71e
i32 x = i32[ebp - 8] + 8                                     ; 0x43b723-0x43b726
i32 y = i32[ebp - 4] + 8                                     ; 0x43b729-0x43b72c
i32 panel_width = 0x94     # 148 pixels                      ; 0x43b72f
i32 panel_height = 0x94     # 148 pixels                     ; 0x43b736
u32[0x4dcec0] picture_panel_window = CreateWindowExA 0x4659d1(0, 0x47d995 "XenoWinG", 0x47d994 "", 0x50000000, x, y, panel_width, panel_height, dialog, 0x7fff, u32[0x4dd8bc], 0)     # 0x50000000 WS_CHILD + WS_VISIBLE; control id 0x7fff; 0x4dd8bc program handle ; 0x43b73d-0x43b769
if u32[0x4dcec0] != 0                                        ; 0x43b76e-0x43b770
    MoveWindow 0x46592f(u32[0x4dcec0], x, y, panel_width, panel_height, 0)     # the same place and size; no repaint ; 0x43b772-0x43b782
end
return u32[0x4dcec0]     # 0 when the window could not be made ; 0x43b787
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x43b78c-0x43b792
```
