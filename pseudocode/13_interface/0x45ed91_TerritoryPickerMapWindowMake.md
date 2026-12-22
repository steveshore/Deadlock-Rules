# 0x45ed91 TerritoryPickerMapWindowMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ed91 |
| Name | TerritoryPickerMapWindowMake |
| Range | 0x45ed91-0x45eebe 301 sha256:b8bcef67de3ca000d31bdc97edce5d7d1e18f903f7f2d7e1b65ea7519401f335 |
| System | 13 |
| File | 13_interface/0x45ed91_TerritoryPickerMapWindowMake.md |
| Status | written |
| Build order | 7 |
| Tracker | 2061 |
| Rules | UI U6.6 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of a territory picker, with a control 43 below the map) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x47fb60:world settings base (the address is used as a number); 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4af4dc:i32 starting x of the local point (0); 0x4af4e0:i32 starting y of the local point (0); 0x4af4e4:text "XenoWinG" (window class); 0x4af4ec:text "" (empty window title); 0x4dd8bc:u32 program handle; 0x57f810:i32 territory-picker map scale (read back); 0x57f814:u32 territory-picker map window (read back); 0x57f818:i32 territory-picker map width in pixels (read back); 0x57f81c:i32 territory-picker map height in pixels (read back) |
| Writes | 0x57f810:i32 territory-picker map scale (pixels per world cell); 0x57f814:u32 territory-picker map window (0 when it cannot be made); 0x57f818:i32 territory-picker map width in pixels; 0x57f81c:i32 territory-picker map height in pixels |
| Random | none |
| Calls | 0x465a61; 0x465953; 0x465989; 0x4659d1; 0x46592f; 0x45ed10 TerritoryPickerMapDraw; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x4264ef SkirineenInformationPurchaseDialogInitialize; 0x427181 MercenaryLandingDialogInitialize; 0x4557b6 SelectShipLaunchSiteDialogInitialize; 0x457e6b CombatReportPickerInitialize; 0x45c91e LandingDialogInitialize; 0x45f0d7 |
| Data | dialogs.json#dialogs.9875 |
| Tests |  |

## What it does

Makes the map of a territory picker: it sets the pixels per world cell (the smaller of the room across and the room above control 43, divided by the larger side of the world), makes the map as a child window centered in that space, draws it and places the dialog. When the window cannot be made the map is not drawn, but the dialog is still placed.

## How it is used

The common initialization step of every territory picker: Spy Report, mercenary landing, ship launch site, Combat Report, landing site and the unused 0x45f0d7.

## Pseudocode

```
# client_rectangle is at [ebp - 0x20] (16 bytes; its right edge, the client width, at [ebp - 0x18]); point is at [ebp - 0x8] (x) and [ebp - 0x4] (y)
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi; push edi ; 0x45ed91-0x45ed99
ptr dialog = argument 1 ; 0x45ed9a
ptr settings = 0x47fb60     # world settings base: + 0xa world width, + 0xb world height in cells ; 0x45ed9d
u32[point + 0x0] = u32[0x4af4dc]     # starting x, 0 ; 0x45eda2-0x45eda8
u32[point + 0x4] = u32[0x4af4e0]     # starting y, 0 ; 0x45edab-0x45edb1
ptr frame_control = GetDlgItem 0x465a61(dialog, 43)     # control 43, the frame below the map ; 0x45edb4-0x45edb7
MapWindowPoints 0x465953(frame_control, dialog, address of point, 1)     # point = the top left corner of control 43 in the dialog's client area ; 0x45edbc-0x45edc4
GetClientRect 0x465989(dialog, address of client_rectangle) ; 0x45edc9-0x45edce
i32 room_across = i32[ebp - 0x18] - 10     # client width less 10; kept at [ebp - 0xc] ; 0x45edd3-0x45edd9
i32 room_down = i32[ebp - 0x4] - 8     # top of control 43 less 8; kept at [ebp - 0x10] ; 0x45eddc-0x45ede2
if i8[settings + 0xa] > i8[settings + 0xb] (signed) ; 0x45ede5-0x45edeb
    ptr larger = settings + 0xa ; 0x45eded-0x45edf0
else
    larger = settings + 0xb ; 0x45edf2
end
i32 larger_side = sx8(i8[larger])     # the larger of world width and height in cells ; 0x45edf5-0x45edf8
if room_across < room_down (signed) ; 0x45edf9-0x45edff
    ptr smaller = address of room_across ; 0x45ee01-0x45ee04
else
    smaller = address of room_down ; 0x45ee06
end
i32[0x57f810] = i32[smaller] / larger_side     # 0x57f810 territory-picker map scale, pixels per world cell; signed, rounds toward zero, remainder dropped ; 0x45ee09-0x45ee11
i32[0x57f818] = sx8(i8[settings + 0xa]) * i32[0x57f810]     # map width in pixels, lower 32 bits kept ; 0x45ee16-0x45ee20
i32[0x57f81c] = sx8(i8[settings + 0xb]) * i32[0x57f810]     # map height in pixels, lower 32 bits kept ; 0x45ee25-0x45ee2f
i32 map_x = (i32[ebp - 0x18] - i32[0x57f818]) / 2     # signed, rounds toward zero ; 0x45ee34-0x45ee41
i32 map_y = (i32[ebp - 0x4] - i32[0x57f81c]) / 2     # signed, rounds toward zero ; 0x45ee44-0x45ee51
u32[0x57f814] = CreateWindowExA 0x4659d1(0, 0x4af4e4 "XenoWinG", 0x4af4ec "", 0x50000000, map_x, map_y, u32[0x57f818], u32[0x57f81c], dialog, 0x1c7, u32[0x4dd8bc], 0)     # 0x57f814 map window; style: child window, visible; control id 0x1c7; 0x4dd8bc program handle ; 0x45ee54-0x45ee86
if u32[0x57f814] != 0 ; 0x45ee8b-0x45ee8d
    MoveWindow 0x46592f(u32[0x57f814], map_x, map_y, u32[0x57f818], u32[0x57f81c], 0)     # the same place and size, no repaint ; 0x45ee8f-0x45eea5
    TerritoryPickerMapDraw 0x45ed10() ; 0x45eeaa
end
DialogPlaceCenteredUpperThird 0x441339(dialog) ; 0x45eeaf-0x45eeb0
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x45eeb5-0x45eebb
```
