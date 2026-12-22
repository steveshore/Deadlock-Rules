# 0x425ebc MapAreaWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425ebc |
| Name | MapAreaWindowProcedure |
| Range | 0x425ebc-0x426053 407 sha256:cf30db17e2eb1a18d276f9fb255613379c2a8562ea7d4a7bb53674b095a26ad0 |
| System | 13 |
| File | 13_interface/0x425ebc_MapAreaWindowProcedure.md |
| Status | written |
| Build order | 28 |
| Tracker | 847 |
| Rules | UI U2; UI U3 + F37.13 |
| Arguments | stdcall ret 0x10; window:u32@[ebp+8] (the map-area window); message:u32@[ebp+0xc] (the message number); word_parameter:u32@[ebp+0x10] (wParam); long_parameter:u32@[ebp+0x14] (lParam) |
| Returns | i32@eax 0 for each message with a case (twelve while no busy bit is set, seven while one is); DefWindowProcA's result for every other message |
| Reads | 0x47fa90:u32 busy bits (any bit set: the mouse messages go to DefWindowProcA) |
| Writes | none |
| Random | none |
| Calls | 0x42568e MapAreaWindowAnimationTimerStart; 0x4256bd MapAreaWindowSizeChanged; 0x425832 MapAreaWindowPaint; 0x4256a3 MapAreaWindowDestroy; 0x4257c9 MapAreaWindowTimerStep; 0x425940 MapAreaScrollBarHorizontalMessage; 0x425841 MapAreaScrollBarVerticalMessage; 0x425b38 MapAreaPointerMove; 0x425a5b MapAreaPointerLeftButtonDown; 0x425e9b MapAreaPointerLeftButtonUp; 0x425de4 MapAreaPointerDoubleClick; 0x425b7d MapAreaPointerRightButtonDown; 0x4659cb |
| Called by | ptr in 0x4408e1; export @BackWndProc$qpvuiuil |
| Data | menus_keys.json#window_procedures |
| Tests |  |

## What it does

The procedure of the map-area window class XenoBackground (UI mghqw6rscwp.183129, .241078): sends WM_CREATE (1) to the timer start 0x42568e, WM_DESTROY (2) to 0x4256a3, WM_SIZE (5) to 0x4256bd with lParam, WM_PAINT (0xf) to 0x425832, WM_TIMER (0x113) to the timer step 0x4257c9, WM_HSCROLL (0x114) and WM_VSCROLL (0x115) with wParam to 0x425940 and 0x425841, and, only while no busy bit 0x47fa90 is set, the mouse messages WM_MOUSEMOVE (0x200, 0x425b38), WM_LBUTTONDOWN (0x201, 0x425a5b), WM_LBUTTONUP (0x202, 0x425e9b), WM_LBUTTONDBLCLK (0x203, 0x425de4) and WM_RBUTTONDOWN (0x204, 0x425b7d), and returns 0; every other message, keys included, and the mouse messages while a busy bit is set go to DefWindowProcA. The two message switches are the same code twice, the second without the mouse cases.

## How it is used

Registered as the procedure of class XenoBackground (style 0x2b, so double-clicks arrive as WM_LBUTTONDBLCLK) by MainWindowClassesRegister 0x4408e1 (the pointer stored at 0x4409a8) and run by Windows for every message of the map-area window made when play begins (0x442586, CreateWindowExA at 0x4425da; handle 0x4dd8cc), whether dispatched by the message pump or by a modal box's loop. Draw order: it draws nothing itself; a WM_TIMER message gives the draws of MapAreaWindowTimerStep 0x4257c9 as its How it is used gives them (GameTimerStep 0x444445's first, then the replay frame's, the ambience's, the animation tick's and edge scrolling's by view); WM_SIZE those of MapAreaWindowSizeChanged 0x4256bd through the relayout 0x4253ce (first-generator draws in the settlement and battle replay views through 0x424d2f, in the world view only the isometric drawing's music tick, at most one per sound tick); WM_HSCROLL and WM_VSCROLL those of the map redraws of 0x425940 and 0x425841; the mouse messages those of 0x425b38, 0x425a5b, 0x425e9b and 0x425de4 as their cells give; WM_CREATE, WM_DESTROY, WM_PAINT, WM_RBUTTONDOWN (0x425b7d) and DefWindowProcA draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x425ebc-0x425ec0
u32 long_parameter = argument 4     # lParam                     ; 0x425ec1
u32 word_parameter = argument 3     # wParam                     ; 0x425ec4
u32 message = argument 2                                         ; 0x425ec7
u32 window = argument 1     # the map-area window                ; 0x425eca
if u32[0x47fa90] busy_bits == 0     # no busy bit set: the full switch, mouse messages included ; 0x425ecd-0x425ed4
    u32 test = message     # a copy that the tests below compare and count down ; 0x425eda
    if message > 0x115 (signed)                                  ; 0x425edc-0x425ee2
        test = message - 0x200                                   ; 0x425f11
        if test <= 4 (unsigned)     # 0x200 to 0x204; any other message above 0x115 goes to DefWindowProcA below ; 0x425f17-0x425f1a
            switch test through jump table 0x425f27 (20 bytes, cases 0 to 4)     # cases from d.sh func ; 0x425f20
            # table 0x425f27, 20 bytes (jump)
                case 0: MapAreaPointerMove 0x425b38(word_parameter, long_parameter)     # WM_MOUSEMOVE (0x200): key state, point ; 0x425f96-0x425f98
                    return 0     # jumps to the frame exit       ; 0x425f9d-0x425f9f
                case 1: MapAreaPointerLeftButtonDown 0x425a5b(long_parameter, word_parameter)     # WM_LBUTTONDOWN (0x201): point, key state ; 0x425fa4-0x425fa6
                    return 0                                     ; 0x425fab-0x425fad
                case 2: MapAreaPointerLeftButtonUp 0x425e9b(long_parameter)     # WM_LBUTTONUP (0x202): point ; 0x425fb2-0x425fb3
                    return 0                                     ; 0x425fb8-0x425fba
                case 3: MapAreaPointerDoubleClick 0x425de4(long_parameter, word_parameter)     # WM_LBUTTONDBLCLK (0x203): point, key state ; 0x425fbf-0x425fc1
                    return 0                                     ; 0x425fc6-0x425fc8
                case 4: MapAreaPointerRightButtonDown 0x425b7d(window, long_parameter)     # WM_RBUTTONDOWN (0x204): window, point ; 0x425fcd-0x425fcf
                    return 0                                     ; 0x425fd4-0x425fd6
        end
    else if message == 0x115     # WM_VSCROLL                      ; 0x425ee4
        MapAreaScrollBarVerticalMessage 0x425841(word_parameter)     # scroll code and thumb position ; 0x425f89-0x425f8a
        return 0                                                 ; 0x425f8f-0x425f91
    else if message > 0xf (signed)                               ; 0x425eea-0x425eed
        test = message - 0x113                                   ; 0x425f01
        if test == 0     # WM_TIMER (0x113); the timer number (word_parameter) is not looked at ; 0x425f07
            MapAreaWindowTimerStep 0x4257c9()                    ; 0x425f70
            return 0                                             ; 0x425f75-0x425f77
        end
        test = test - 1                                          ; 0x425f09
        if test == 0     # WM_HSCROLL (0x114); any other message from 0x10 to 0x112 goes to DefWindowProcA below ; 0x425f0a-0x425f0c
            MapAreaScrollBarHorizontalMessage 0x425940(word_parameter)     # scroll code and thumb position ; 0x425f7c-0x425f7d
            return 0                                             ; 0x425f82-0x425f84
        end
    else if message == 0xf     # WM_PAINT                         ; 0x425eef
        MapAreaWindowPaint 0x425832(window)                      ; 0x425f56-0x425f57
        return 0                                                 ; 0x425f5c-0x425f5e
    else
        test = test - 1                                          ; 0x425ef1
        if test == 0     # WM_CREATE (1)                         ; 0x425ef2
            MapAreaWindowAnimationTimerStart 0x42568e(window)     # timer 1, 66 milliseconds ; 0x425f3b-0x425f3c
            return 0                                             ; 0x425f41-0x425f43
        end
        test = test - 1                                          ; 0x425ef4
        if test == 0     # WM_DESTROY (2)                        ; 0x425ef5
            MapAreaWindowDestroy 0x4256a3(window)     # timer 1 stopped, picture freed ; 0x425f63-0x425f64
            return 0                                             ; 0x425f69-0x425f6b
        end
        test = test - 3                                          ; 0x425ef7
        if test == 0     # WM_SIZE (5); any other message below 0xf, and every message from 0x80000000 up (read as negative), goes to DefWindowProcA below ; 0x425efa-0x425efc
            MapAreaWindowSizeChanged 0x4256bd(window, long_parameter)     # the new client width and height ; 0x425f48-0x425f4a
            return 0                                             ; 0x425f4f-0x425f51
        end
    end
else
    # some busy bit set: the same handlers without the mouse messages, which go to DefWindowProcA below
    u32 test = message                                           ; 0x425fd8
    if message > 0xf (signed)                                    ; 0x425fda-0x425fdd
        test = message - 0x113                                   ; 0x425fee
        if test == 0     # WM_TIMER (0x113)                      ; 0x425ff4
            MapAreaWindowTimerStep 0x4257c9()                    ; 0x426027
            return 0                                             ; 0x42602c-0x42602e
        end
        test = test - 1                                          ; 0x425ff6
        if test == 0     # WM_HSCROLL (0x114)                    ; 0x425ff7
            MapAreaScrollBarHorizontalMessage 0x425940(word_parameter) ; 0x426030-0x426031
            return 0                                             ; 0x426036-0x426038
        end
        test = test - 1                                          ; 0x425ff9
        if test == 0     # WM_VSCROLL (0x115); any other message above 0xf, the mouse messages 0x200 to 0x204 included, goes to DefWindowProcA below ; 0x425ffa-0x425ffc
            MapAreaScrollBarVerticalMessage 0x425841(word_parameter) ; 0x42603a-0x42603b
            return 0                                             ; 0x426040-0x426042
        end
    else if message == 0xf     # WM_PAINT                         ; 0x425fdf
        MapAreaWindowPaint 0x425832(window)                      ; 0x426013-0x426014
        return 0                                                 ; 0x426019-0x42601b
    else
        test = test - 1                                          ; 0x425fe1
        if test == 0     # WM_CREATE (1)                         ; 0x425fe2
            MapAreaWindowAnimationTimerStart 0x42568e(window)     ; 0x425ffe-0x425fff
            return 0                                             ; 0x426004-0x426006
        end
        test = test - 1                                          ; 0x425fe4
        if test == 0     # WM_DESTROY (2)                        ; 0x425fe5
            MapAreaWindowDestroy 0x4256a3(window)                ; 0x42601d-0x42601e
            return 0                                             ; 0x426023-0x426025
        end
        test = test - 3                                          ; 0x425fe7
        if test == 0     # WM_SIZE (5); any other message below 0xf, and every message from 0x80000000 up, goes to DefWindowProcA below ; 0x425fea-0x425fec
            MapAreaWindowSizeChanged 0x4256bd(window, long_parameter) ; 0x426008-0x42600a
            return 0                                             ; 0x42600f-0x426011
        end
    end
end
return DefWindowProcA 0x4659cb(window, message, word_parameter, long_parameter)     # every message without a case above ; 0x426044-0x426048
frame pop esi; pop ebx; pop ebp; ret 0x10     # returns the result in eax ; 0x42604d-0x426050
```
