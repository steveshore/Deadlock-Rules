# 0x44c61f ToolbarWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c61f |
| Name | ToolbarWindowProcedure |
| Range | 0x44c61f-0x44c701 226 sha256:ff4fc078de3502a63a41cc549500f38bb90ab90e84835a84a541724953441141 |
| System | 13 |
| File | 13_interface/0x44c61f_ToolbarWindowProcedure.md |
| Status | written |
| Build order | 7 |
| Tracker | 1682 |
| Rules | F37.6; UI U3 |
| Arguments | stdcall ret 0x10; window:ptr@[ebp+8] (the toolbar window, class XenoSpeedBar); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (message parameter, passed on to DefWindowProcA only); long_parameter:u32@[ebp+0x14] (message parameter: the point of a mouse message, x in the lower 16 bits and y in the upper 16 bits, or the new client width and height of WM_SIZE) |
| Returns | i32@eax 0 for every message handled (WM_DESTROY 2, WM_SIZE 5, WM_PAINT 0xf always; WM_MOUSEMOVE 0x200, WM_LBUTTONDOWN 0x201, WM_LBUTTONUP 0x202, WM_RBUTTONDOWN 0x204 only while no busy bit is set); for every other message the result of DefWindowProcA |
| Reads | 0x47fa90:u32 busy bits (network waits; any bit set leaves only destroy, size and paint handled) |
| Writes | none (what the called steps write) |
| Random | none |
| Calls | 0x44c31c ToolbarWindowSizeChanged; 0x44c357 ToolbarWindowDestroy; 0x44c366 ToolbarWindowPaint; 0x44c375 ToolbarPointerLeftButtonDown; 0x44c40b ToolbarPointerRightButtonDown; 0x44c48b ToolbarPointerLeftButtonUp; 0x44c564 ToolbarPointerMove; 0x4659cb |
| Called by | ptr in 0x4408e1; export @SpeedBarProc$qpvuiuil |
| Data | menus_keys.json |
| Tests |  |

## What it does

Window procedure of class XenoSpeedBar, the toolbar (spec F37.6 .399531, UI .156676, .241078): WM_DESTROY, WM_SIZE and WM_PAINT go to ToolbarWindowDestroy 0x44c357, ToolbarWindowSizeChanged 0x44c31c and ToolbarWindowPaint 0x44c366 at any time; while no busy bit of 0x47fa90 is set, WM_MOUSEMOVE, WM_LBUTTONDOWN, WM_LBUTTONUP and WM_RBUTTONDOWN go to ToolbarPointerMove 0x44c564, ToolbarPointerLeftButtonDown 0x44c375, ToolbarPointerLeftButtonUp 0x44c48b and ToolbarPointerRightButtonDown 0x44c40b; each handled message returns 0 and every other message (the mouse messages too while busy) goes to DefWindowProcA.

## How it is used

Registered as the procedure of class XenoSpeedBar by 0x4408e1 MainWindowClassesRegister (at 0x440994, exported as @SpeedBarProc); the toolbar window (handle 0x4dd8c8) is a child of the main window along its top (UI U2.2 .45443).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x44c61f-0x44c622
u32 long_parameter = argument 4     # lParam: for the mouse messages the point (x lower 16 bits, y upper 16 bits); for WM_SIZE the new client width and height ; 0x44c623
u32 message = argument 2     # Windows message number      ; 0x44c626
ptr window = argument 1     # the toolbar window (class XenoSpeedBar) ; 0x44c629
if u32[0x47fa90] == 0     # busy bits: none set, every handled message is taken ; 0x44c62c-0x44c633
{
    u32 test = message                                       ; 0x44c639
    if test > 0x200 (signed)                                 ; 0x44c63b-0x44c641
    {
        if message == 0x201     # WM_LBUTTONDOWN             ; 0x44c659-0x44c65f
        {
            ToolbarPointerLeftButtonDown 0x44c375(window, message, long_parameter) ; 0x44c690-0x44c693
            return 0     # jumps to the frame exit           ; 0x44c698-0x44c69a
        }
        if message == 0x202     # WM_LBUTTONUP               ; 0x44c661-0x44c662
        {
            ToolbarPointerLeftButtonUp 0x44c48b(window, message, long_parameter) ; 0x44c6a8-0x44c6ab
            return 0                                         ; 0x44c6b0-0x44c6b2
        }
        if message == 0x204     # WM_RBUTTONDOWN             ; 0x44c664-0x44c667
        {
            ToolbarPointerRightButtonDown 0x44c40b(window, message, long_parameter) ; 0x44c69c-0x44c69f
            return 0                                         ; 0x44c6a4-0x44c6a6
        }
        # any other message above 0x200 goes to DefWindowProcA below ; 0x44c669
    }
    else if message == 0x200     # WM_MOUSEMOVE              ; 0x44c643
    {
        ToolbarPointerMove 0x44c564(window, long_parameter)  ; 0x44c6b4-0x44c6b6
        return 0                                             ; 0x44c6bb-0x44c6bd
    }
    else
    {
        if message == 2     # WM_DESTROY                     ; 0x44c645-0x44c648
        {
            ToolbarWindowDestroy 0x44c357(window)            ; 0x44c67c-0x44c67d
            return 0                                         ; 0x44c682-0x44c684
        }
        if message == 5     # WM_SIZE                        ; 0x44c64a-0x44c64d
        {
            ToolbarWindowSizeChanged 0x44c31c(window, long_parameter) ; 0x44c66e-0x44c670
            return 0                                         ; 0x44c675-0x44c677
        }
        if message == 0xf     # WM_PAINT                     ; 0x44c64f-0x44c652
        {
            ToolbarWindowPaint 0x44c366(window)              ; 0x44c686-0x44c687
            return 0                                         ; 0x44c68c-0x44c68e
        }
        # any other message up to 0x1ff goes to DefWindowProcA below ; 0x44c654
    }
}
else
{
    # busy (network wait): only destroy, size and paint are handled; the mouse messages go to DefWindowProcA
    u32 test = message                                       ; 0x44c6bf
    if message == 2     # WM_DESTROY                         ; 0x44c6c1-0x44c6c4
    {
        ToolbarWindowDestroy 0x44c357(window)                ; 0x44c6dd-0x44c6de
        return 0                                             ; 0x44c6e3-0x44c6e5
    }
    if message == 5     # WM_SIZE                            ; 0x44c6c6-0x44c6c9
    {
        ToolbarWindowSizeChanged 0x44c31c(window, long_parameter) ; 0x44c6d2-0x44c6d4
        return 0                                             ; 0x44c6d9-0x44c6db
    }
    if message == 0xf     # WM_PAINT                         ; 0x44c6cb-0x44c6ce
    {
        ToolbarWindowPaint 0x44c366(window)                  ; 0x44c6e7-0x44c6e8
        return 0                                             ; 0x44c6ed-0x44c6ef
    }
    # any other message goes to DefWindowProcA below         ; 0x44c6d0
}
return DefWindowProcA 0x4659cb(window, message, argument 3, long_parameter)     # argument 3 is wParam, passed on only ; 0x44c6f1-0x44c6f7
frame pop ebx; pop ebp; ret 0x10                             ; 0x44c6fc-0x44c6fe
```
