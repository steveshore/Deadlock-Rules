# 0x453c2e VideoWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453c2e |
| Name | VideoWindowProcedure |
| Range | 0x453c2e-0x453cbc 142 sha256:bcd695344e01dde29ef73a8b253d4c1720e65fe6d15a505e57b96e819e4a3863 |
| System | 15 |
| File | 15_sound_video/0x453c2e_VideoWindowProcedure.md |
| Status | written |
| Build order | 5 |
| Tracker | 1855 |
| Rules | UI U11; UI U3 |
| Arguments | stdcall ret 0x10; window:ptr@[ebp+8] (a video window, class XenoVideo); message:u32@[ebp+0xc]; word_parameter:u32@[ebp+0x10] (wParam); long_parameter:u32@[ebp+0x14] (lParam) |
| Returns | i32@eax 0 for WM_DESTROY, WM_MOVE and WM_PAINT; 1 for WM_ERASEBKGND; DefWindowProcA's answer for any other message, WM_ACTIVATE included |
| Reads | none |
| Writes | 0x4a7600:u32 palette-reload flag (1 on WM_ACTIVATE) |
| Random | none |
| Calls | 0x453b46 VideoWindowDestroy; 0x453b84 VideoWindowPaint; 0x453b1b VideoWindowMoveToMultipleOfFour; 0x4659cb |
| Called by | ptr in 0x4408e1; export @VideoWndProc$qpvuiuil |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

The window procedure of the video windows: WM_DESTROY (2) goes to VideoWindowDestroy 0x453b46, WM_MOVE (3) to VideoWindowMoveToMultipleOfFour 0x453b1b with lParam, WM_PAINT (15) to VideoWindowPaint 0x453b84, each returning 0; WM_ERASEBKGND (20) returns 1 with nothing erased; WM_ACTIVATE (6) sets the palette-reload flag 0x4a7600 and, like every other message, goes to DefWindowProcA.

## How it is used

The procedure of window class XenoVideo, whose address is stored at 0x440958 in 0x4408e1 (exported as VideoWndProc); every movie window and the advisor box use it (UI .160143).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x453c2e-0x453c31
u32 long_parameter = argument 4     # lParam                     ; 0x453c32
u32 message = argument 2                                         ; 0x453c35
ptr window = argument 1     # the video window (class XenoVideo) ; 0x453c38
u32 message_index = message                                      ; 0x453c3b
if message_index <= 0x14 (unsigned)     # messages 0 to 20 go through the switch; any other goes to DefWindowProcA ; 0x453c3d-0x453c40
    message_index = u8[0x453c4f + message_index]     # index table 0x453c4f (21 bytes), then jump table 0x453c64 (6 entries) ; 0x453c42
    switch on message (table 0x453c64): cases 0, 1, 4, 5, 7 to 14, 16 to 19 -> default; case 2 -> destroy; case 3 -> move; case 6 -> activate; case 15 -> paint; case 20 -> erase ; 0x453c48
    # table 0x453c4f, 21 bytes (index)
    # table 0x453c64, 24 bytes (jump)
    destroy: VideoWindowDestroy 0x453b46(window)     # WM_DESTROY (2) ; 0x453c7c-0x453c7d
    return 0                                                     ; 0x453c82-0x453c84
    paint: VideoWindowPaint 0x453b84(window)     # WM_PAINT (15) ; 0x453c86-0x453c87
    return 0                                                     ; 0x453c8c-0x453c8e
    move: VideoWindowMoveToMultipleOfFour 0x453b1b(window, long_parameter)     # WM_MOVE (3): lParam holds the new x and y ; 0x453c90-0x453c92
    return 0                                                     ; 0x453c97-0x453c99
    erase: return 1     # WM_ERASEBKGND (20): nothing erased     ; 0x453c9b-0x453ca0
    activate: u32[0x4a7600] = 1     # WM_ACTIVATE (6), on activation and deactivation alike: 0x4a7600 palette-reload flag; then on to DefWindowProcA ; 0x453ca2
end
default: return DefWindowProcA 0x4659cb(window, message, argument 3, long_parameter)     # argument 3 is wParam ; 0x453cac-0x453cb2
frame pop ebx; pop ebp; ret 0x10                                 ; 0x453cb7-0x453cb9
```
