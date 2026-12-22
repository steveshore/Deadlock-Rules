# 0x4260ee BalloonHelpWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4260ee |
| Name | BalloonHelpWindowProcedure |
| Range | 0x4260ee-0x4261de 240 sha256:198aec3f44b964db8f1bad74f265e4515dcb455823cff65a087600fa5d0044a2 |
| System | 13 |
| File | 13_interface/0x4260ee_BalloonHelpWindowProcedure.md |
| Status | written |
| Build order | 1 |
| Tracker | 848 |
| Rules | F37.10; UI U3 |
| Arguments | stdcall ret 0x10; window:ptr@[ebp+8] (the balloon window); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (message parameter, passed on to DefWindowProcA only); long_parameter:u32@[ebp+0x14] (message parameter, passed on to DefWindowProcA only) |
| Returns | i32@eax 0 for WM_PAINT (0xf); for every other message the result of DefWindowProcA |
| Reads | 0x478178:ptr balloon text pointer (zero-ended text drawn in the balloon) |
| Writes | 0x47816c:u32 balloon open flag (set to 0 at WM_DESTROY) |
| Random | none |
| Calls | 0x4659e9; 0x4399d1 PaletteRealizeInDeviceContext; 0x465b3f; 0x465b0f; 0x465afd; 0x465b03; 0x465989; 0x465b1b; 0x465a19; 0x4659a1; 0x4659cb |
| Called by | ptr in 0x4408e1; export @BalloonWndProc$qpvuiuil |
| Data | none |
| Tests |  |

## What it does

Window procedure of class XenoBalloonWnd, the balloon help window (spec F37.10 .411938). WM_DESTROY (2) clears the balloon open flag 0x47816c and goes on to DefWindowProcA; WM_PAINT (0xf) realizes the game palette, fills the whole client area light gray with a black frame (stock brush 1, stock pen 7) and draws the balloon text 0x478178 in black, transparent background, stock font 12 (ANSI variable font), centered across, from 4 pixels below the top, then returns 0; every other message goes to DefWindowProcA.

## How it is used

Registered as the procedure of class XenoBalloonWnd by 0x4408e1 MainWindowClassesRegister (exported as @BalloonWndProc); the balloon window is created by 0x426256 when the mouse rests and destroyed by 0x42621e BalloonHelpClose, which sends the WM_DESTROY handled here.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x58; push ebx; push esi; push edi ; 0x4260ee-0x4260f6
u32 message = argument 2                                     ; 0x4260f7
ptr window = argument 1     # the balloon window             ; 0x4260fa
u32 test = message                                           ; 0x4260fd
if message == 2     # WM_DESTROY                             ; 0x4260ff-0x426102
    u32[0x47816c] = 0     # balloon open flag: no balloon is open; then on to DefWindowProcA below ; 0x4261c0-0x4261c2
else if message == 0xf     # WM_PAINT; any other message goes to DefWindowProcA below ; 0x426108-0x42610b
    # local_0x48 is the 64-byte paint record, local_0x58 the 16-byte rectangle (left, top, right, bottom)
    ptr device_context = BeginPaint 0x4659e9(window, address of local_0x48) ; 0x426111-0x42611b
    PaletteRealizeInDeviceContext 0x4399d1(device_context)   ; 0x42611d-0x42611e
    ptr old_pen = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(7))     # stock 7 black pen ; 0x426123-0x426131
    ptr old_brush = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(1))     # stock 1 light gray brush; kept in local_0x4 ; 0x426133-0x426141
    ptr old_font = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(0xc))     # stock 12 ANSI variable font; kept in local_0x8 ; 0x426144-0x426152
    SetTextColor 0x465afd(device_context, 0)     # black text ; 0x426155-0x426158
    SetBkMode 0x465b03(device_context, 1)     # transparent background ; 0x42615d-0x426160
    GetClientRect 0x465989(window, address of local_0x58)     # rectangle = the client area ; 0x426165-0x42616a
    Rectangle 0x465b1b(device_context, i32 local_0x58 left, i32 local_0x54 top, i32 local_0x50 right, i32 local_0x4c bottom)     # light gray box with a black frame over the whole window ; 0x42616f-0x42617c
    local_0x54 top = local_0x54 top + 4                      ; 0x426181
    DrawTextA 0x465a19(device_context, u32[0x478178] balloon text pointer, -1, address of local_0x58, 5)     # -1: the whole text up to its zero byte; format 5 = centered (1) + vertical center (4), no single line ; 0x426185-0x426194
    SelectObject 0x465b0f(device_context, old_pen)           ; 0x426199-0x42619b
    SelectObject 0x465b0f(device_context, old_brush)         ; 0x4261a0-0x4261a4
    SelectObject 0x465b0f(device_context, old_font)          ; 0x4261a9-0x4261ad
    EndPaint 0x4659a1(window, address of local_0x48)         ; 0x4261b2-0x4261b7
    return 0     # jumps to the frame exit                   ; 0x4261bc-0x4261be
end
return DefWindowProcA 0x4659cb(window, message, argument 3, argument 4)     # every message but WM_PAINT ; 0x4261c8-0x4261d0
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x4261d5-0x4261db
```
