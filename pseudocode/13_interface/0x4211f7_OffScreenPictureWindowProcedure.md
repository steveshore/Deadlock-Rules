# 0x4211f7 OffScreenPictureWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4211f7 |
| Name | OffScreenPictureWindowProcedure |
| Range | 0x4211f7-0x421287 144 sha256:afb44ca18b98818bdf439c4ba5c3837f25f007509e97fbbcf0f470c082931f09 |
| System | 13 |
| File | 13_interface/0x4211f7_OffScreenPictureWindowProcedure.md |
| Status | written |
| Build order | 5 |
| Tracker | 733 |
| Rules | UI U2; UI U3 |
| Arguments | stdcall ret 0x10; window:u32@[ebp+8] (window of class XenoWinG); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (passed on to DefWindowProcA only); long_parameter:u32@[ebp+0x14] (WM_SIZE: client width and height, low and high 16 bits; mouse messages: the click point) |
| Returns | i32@eax 0 for WM_DESTROY, WM_SIZE and WM_PAINT; 1 for WM_ERASEBKGND and the mouse button messages 0x201 to 0x206; else the result of DefWindowProcA |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x421070 OffScreenPictureWindowSurfaceMake; 0x421115 OffScreenPictureWindowSurfaceFree; 0x421153 OffScreenPictureWindowPaint; 0x4211d7 PictureWindowMouseMessageToParentPost; 0x4659cb |
| Called by | ptr in 0x4408e1; export @WinGWndProc$qpvuiuil |
| Data | none |
| Tests |  |

## What it does

Window procedure of the picture window class XenoWinG: size remakes the window's off-screen picture (0x421070), destroy frees it (0x421115), paint copies it to the window (0x421153), and erase background returns 1 without erasing. Every left or right button press, release and double-click (0x201 to 0x206) is posted to the parent dialog (0x4211d7); every other message goes to DefWindowProcA.

## How it is used

The class is registered by 0x4408e1. It serves the picture panels of help, Research and the Skirineen technology dialog (0x43b6f0), the map of the territory pickers (0x45ed91) and the advisor still windows (0x4546ad).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4211f7-0x4211fa
u32 long_parameter = argument 4                              ; 0x4211fb
u32 message = argument 2     # Windows message number        ; 0x4211fe
u32 window = argument 1                                      ; 0x421201
if message > 0x14 (signed)     # the tests subtract the case numbers in turn from a copy of the message number ; 0x421204-0x421209
    if message == 0x201 or message == 0x202     # WM_LBUTTONDOWN, WM_LBUTTONUP (message - 0x201 below 2, unsigned) ; 0x42121e-0x421227
        PictureWindowMouseMessageToParentPost 0x4211d7(window, message, long_parameter)     # posts message 0x1a0a to the parent dialog: the mouse message and the click point ; 0x421259-0x42125c
        return 1     # jumps to the frame exit               ; 0x421261-0x421266
    else if message == 0x203     # WM_LBUTTONDBLCLK; its own copy of the same code ; 0x421229
        PictureWindowMouseMessageToParentPost 0x4211d7(window, message, long_parameter) ; 0x421268-0x42126b
        return 1     # jumps to the frame exit               ; 0x421270-0x421275
    else if message >= 0x204 and message <= 0x206     # WM_RBUTTONDOWN, WM_RBUTTONUP, WM_RBUTTONDBLCLK (message - 0x204 below 3, unsigned); they run the code of 0x201 and 0x202; any other message above 0x14 goes to DefWindowProcA below ; 0x42122b-0x421231
        PictureWindowMouseMessageToParentPost 0x4211d7(window, message, long_parameter) ; 0x421259-0x42125c
        return 1     # jumps to the frame exit               ; 0x421261-0x421266
    end
else if message == 0x14     # WM_ERASEBKGND                  ; 0x42120b
    return 1     # says the background is erased, without erasing; jumps to the frame exit ; 0x421252-0x421257
else if message == 2     # WM_DESTROY                        ; 0x42120d-0x421210
    OffScreenPictureWindowSurfaceFree 0x421115(window)       ; 0x42123e-0x42123f
    return 0     # jumps to the frame exit                   ; 0x421244-0x421246
else if message == 5     # WM_SIZE (message - 2 - 3)         ; 0x421212-0x421215
    OffScreenPictureWindowSurfaceMake 0x421070(window, long_parameter)     # long_parameter: the new client width (low 16 bits) and height (high 16 bits) ; 0x421233-0x421235
    return 0     # jumps to the frame exit                   ; 0x42123a-0x42123c
else if message == 0xf     # WM_PAINT (message - 2 - 3 - 0xa); any other message below 0x14 goes to DefWindowProcA below ; 0x421217-0x42121c
    OffScreenPictureWindowPaint 0x421153(window)             ; 0x421248-0x421249
    return 0     # jumps to the frame exit                   ; 0x42124e-0x421250
end
return DefWindowProcA 0x4659cb(window, message, argument 3, long_parameter) ; 0x421277-0x42127d
frame pop ebx; pop ebp; ret 0x10                             ; 0x421282-0x421284
```
