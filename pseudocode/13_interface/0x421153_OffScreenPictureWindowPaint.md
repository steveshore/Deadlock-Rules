# 0x421153 OffScreenPictureWindowPaint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421153 |
| Name | OffScreenPictureWindowPaint |
| Range | 0x421153-0x4211d7 132 sha256:b64805fee4edf7fc4133d0012bb39c169aa6075331f812861bbbd00e91191d10 |
| System | 13 |
| File | 13_interface/0x421153_OffScreenPictureWindowPaint.md |
| Status | written |
| Build order | 0 |
| Tracker | 731 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:ptr@[ebp+8] |
| Returns | none |
| Reads | window long 8:ptr device context of the off-screen picture, 0 none; 0x47d924:u32 game palette handle; 0x47fc9c:ptr WinGBitBlt entry point (the stub 0x4409c9 when WING32.DLL or the entry is missing) |
| Writes | the window's pixels; [ebp-0x44] the PAINTSTRUCT, 64 bytes; [ebp-0x54] the client rectangle, 16 bytes |
| Random | none |
| Calls | 0x4659e9; 0x465935; 0x465b09; 0x465b21; 0x465989; indirect@0x4211ae; 0x465b51; 0x4659a1 |
| Called by | 0x4211f7 OffScreenPictureWindowProcedure; 0x425832 MapAreaWindowPaint; 0x44c366 ToolbarWindowPaint |
| Data | none |
| Tests |  |

## What it does

Paints a window that keeps an off-screen picture: when it has one (window long 8), selects and realizes the game palette, copies the picture to the window from the corner (0, 0) with WinGBitBlt and puts the old palette back. The paint is ended in any case.

## How it is used

The WM_PAINT step of the picture windows, the map area and the toolbar.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54; push ebx; push esi; push edi     # paint_record: the 64-byte PAINTSTRUCT at [ebp - 0x44]; client: the rectangle left, top, right, bottom at [ebp - 0x54] ; 0x421153-0x42115b
ptr window = argument 1                                      ; 0x42115c
ptr window_context = BeginPaint 0x4659e9(window, address of paint_record)     # the window's device context ; 0x42115f-0x421169
ptr picture_context = GetWindowLongA 0x465935(window, 8)     # window long 8: the off-screen picture's device context, 0 none ; 0x42116b-0x421173
if picture_context != 0                                      ; 0x421175-0x421177
    ptr old_palette = SelectPalette 0x465b09(window_context, u32[0x47d924] game_palette, 0)     # 0: as a foreground palette; local [ebp - 4] ; 0x421179-0x421187
    RealizePalette 0x465b21(window_context)                  ; 0x42118a-0x42118b
    GetClientRect 0x465989(window, address of client)     # left and top are 0 ; 0x421190-0x421195
    call through u32[0x47fc9c] WinGBitBlt(window_context, 0, 0, i32[client + 8] + 1, i32[client + 0xc] + 1, picture_context, 0, 0)     # to x 0, y 0, width right + 1 and height bottom + 1 (one column and one row more than the client area, which Windows clips), from the picture's corner 0, 0 ; 0x42119a-0x4211ae
    GdiFlush 0x465b51()                                      ; 0x4211b4
    SelectPalette 0x465b09(window_context, old_palette, 1)     # 1: as a background palette ; 0x4211b9-0x4211bf
end
EndPaint 0x4659a1(window, address of paint_record)           ; 0x4211c4-0x4211c9
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x4211ce-0x4211d4
```
