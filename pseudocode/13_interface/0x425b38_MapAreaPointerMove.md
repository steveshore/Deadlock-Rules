# 0x425b38 MapAreaPointerMove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425b38 |
| Name | MapAreaPointerMove |
| Range | 0x425b38-0x425b7d 69 sha256:926f8a507ae5a7805913f0170da053228cd4a1039d776ae24099aa913363892a |
| System | 13 |
| File | 13_interface/0x425b38_MapAreaPointerMove.md |
| Status | written |
| Build order | 15 |
| Tracker | 843 |
| Rules | F37.13 |
| Arguments | stdcall ret 8; keys:u32@[ebp+8] (the message's wParam key state: its low byte is tested, value 1 MK_LBUTTON, value 4 MK_SHIFT; passed whole to 0x425a5b); point:u32@[ebp+0xc] (the message's lParam: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates, both read unsigned) |
| Returns | none (eax is left as the last call left it) |
| Reads | none (only its arguments) |
| Writes | none (through 0x425133 the current screen surface and drawing clip box; through 0x430992 the place of the picture on the pointer in its record 0x4d1e20-0x4d1e48; through 0x425a5b what the press writes) |
| Random | none |
| Calls | 0x425133 ScreenSurfaceSelectClippedToMapView; 0x430992 PointerPictureMoveToPoint; 0x425a5b MapAreaPointerLeftButtonDown |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The map area's mouse move (F37.13): selects screen surface 1 clipped to the map view (0x425133), then moves the picture on the pointer to the point (0x430992); when no picture is on the pointer, the left button is held (wParam value 1, tested at 0x425b61-0x425b65) and Shift is not (wParam value 4, tested at 0x425b67-0x425b6b), it repeats the left press 0x425a5b at the point with the move's key state.

## How it is used

The map-area window procedure 0x425ebc sends it WM_MOUSEMOVE (0x200, at 0x425f98, wParam as argument 1 and lParam as argument 2) while no busy bit 0x47fa90 is set. Draw order: it draws no random number itself, and 0x425133 and 0x430992 draw nothing; when it repeats the press, the draws are those of 0x425a5b without its drop path (nothing is on the pointer then), in the order 0x425a5b gives.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x425b38-0x425b3d
u32 point = argument 2     # lParam of WM_MOUSEMOVE: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates ; 0x425b3e
ScreenSurfaceSelectClippedToMapView 0x425133()     # surface 1, the map picture, clipped to the view less its scroll bars; on every move ; 0x425b41
i32 x = zx16(trunc16(point))     # lower 16 bits, read unsigned         ; 0x425b46
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits; the shift is unsigned and the mask 0xffff changes nothing ; 0x425b49-0x425b53
if PointerPictureMoveToPoint 0x430992(x, y) == 0     # 1 when a picture is on the pointer (it is moved to the point), 0 when there is none ; 0x425b56-0x425b5f
    if (u8 argument 1 & 1) != 0     # wParam key state: MK_LBUTTON, the left button is held ; 0x425b61-0x425b65
        if (u8 argument 1 & 4) == 0     # MK_SHIFT: Shift is not held ; 0x425b67-0x425b6b
            MapAreaPointerLeftButtonDown 0x425a5b(point, argument 1)     # the map-area left press again at the new point, with the move's key state ; 0x425b6d-0x425b71
        end
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x425b76-0x425b7a
```
