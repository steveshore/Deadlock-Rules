# 0x445199 MainWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445199 |
| Name | MainWindowProcedure |
| Range | 0x445199-0x4452fd 356 sha256:533ac8929e48f54cc8b09fc572561c5ffda59f74dcad36b2f881ac8c7a3b061d |
| System | 13 |
| File | 13_interface/0x445199_MainWindowProcedure.md |
| Status | written |
| Build order | 26 |
| Tracker | 1482 |
| Rules | F37.6; UI U3.2 + F37.1 |
| Arguments | stdcall ret 0x10; window:ptr@[ebp+8] (the main window); message:u32@[ebp+0xc] (the message number); word_parameter:u32@[ebp+0x10] (wParam); long_parameter:u32@[ebp+0x14] (lParam) |
| Returns | i32@eax 1 for WM_ERASEBKGND (0x14) and the program's own message 0x7b0; 0 for the other eleven messages with a case; DefWindowProcA's result for every other message |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x444374 MainWindowCreateGameTimerStart; 0x444389 MainWindowDestroyGameTimerStop; 0x4443b5 MainWindowCloseConfirmAndQuit; 0x44455b MainWindowSizeChanged; 0x444b09 MainWindowCommand; 0x444445 GameTimerStep; 0x444547 MainWindowPaletteChanged; 0x4444a4 MainWindowPaletteRealizeAndRedraw; 0x4444f4 MainWindowApplicationActivationChanged; 0x44452d MainWindowActivationChanged; 0x444592 MenuStateSetWhenOpened; 0x444768 MainWindowEraseBackgroundFillBlack; 0x44517b MainWindowBadGameFileBoxShow; 0x4659cb |
| Called by | ptr in 0x4408e1; export @MainWndProc$qpvuiuil |
| Data | menus_keys.json#main_window |
| Tests |  |

## What it does

The procedure of the main window class XenoMainWnd (spec F37.6, UI .155303, .239657): sends each of its thirteen messages to its handler (WM_CREATE 1 to 0x444374, WM_DESTROY 2 to 0x444389, WM_SIZE 5 to 0x44455b, WM_ACTIVATE 6 to 0x44452d, WM_CLOSE 0x10 to 0x4443b5, WM_ERASEBKGND 0x14 to 0x444768, WM_ACTIVATEAPP 0x1c to 0x4444f4, WM_COMMAND 0x111 to the command dispatch 0x444b09, WM_TIMER 0x113 to GameTimerStep 0x444445, WM_INITMENU 0x116 to 0x444592, WM_QUERYNEWPALETTE 0x30f to 0x4444a4, WM_PALETTECHANGED 0x311 to 0x444547, and 0x7b0, sent by the tamper check, to 0x44517b) and returns 0, or 1 after WM_ERASEBKGND and 0x7b0; every other message, keys and mouse messages included, goes to DefWindowProcA. The handled messages, WM_CLOSE among them, are not passed on to DefWindowProcA.

## How it is used

Registered as the procedure of class XenoMainWnd by MainWindowClassesRegister 0x4408e1 (the pointer stored at 0x440930) and run by Windows for every message of the main window made by MainWindowCreate 0x440ce2 (dispatched by the message pump 0x4411b8, or sent directly). Draw order: it draws nothing itself; a WM_TIMER message gives the draws of GameTimerStep 0x444445 as its How it is used gives them (VideoTick's, SoundTick's, those of the received commands applied, in the order they arrived, then the copy check's first-generator draw from turn 20 on); a WM_COMMAND message gives the draws of the command that 0x444b09 runs (see that routine); the other handlers draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x445199-0x44519d
u32 long_parameter = argument 4     # lParam                     ; 0x44519e
u32 word_parameter = argument 3     # wParam                     ; 0x4451a1
u32 message = argument 2                                         ; 0x4451a4
ptr window = argument 1     # the main window                    ; 0x4451a7
u32 test = message     # a copy that the tests below compare and count down ; 0x4451aa
if message <= 0x1c (signed)     # also every message from 0x80000000 up, read as negative ; 0x4451ac-0x4451af
    if message == 0x1c     # WM_ACTIVATEAPP                      ; 0x4451b1
        MainWindowApplicationActivationChanged 0x4444f4(word_parameter, long_parameter)     # word_parameter 0 when the game loses the focus ; 0x4452b4-0x4452b6
        return 0     # jumps to the frame exit                   ; 0x4452bb-0x4452bd
    end
    switch message through jump table 0x4451c7 (84 bytes, cases 0 to 20)     # cases from d.sh func; a message above 0x14 (unsigned), 0x15 to 0x1b or from 0x80000000 up, and cases 0, 3, 4, 7 to 15 and 17 to 19 go to DefWindowProcA below ; 0x4451b7-0x4451c0
    # table 0x4451c7, 84 bytes (jump)
        case 1: MainWindowCreateGameTimerStart 0x444374(window)     # WM_CREATE: timer 1, 66 milliseconds ; 0x44525d-0x44525e
            return 0                                             ; 0x445263-0x445265
        case 2: MainWindowDestroyGameTimerStop 0x444389(window)     # WM_DESTROY: quit flags, timer 1 stopped ; 0x44526a-0x44526b
            return 0                                             ; 0x445270-0x445272
        case 5: MainWindowSizeChanged 0x44455b(window, word_parameter, long_parameter)     # WM_SIZE: size type, width and height ; 0x445280-0x445283
            return 0                                             ; 0x445288-0x44528a
        case 6: MainWindowActivationChanged 0x44452d(word_parameter, long_parameter)     # WM_ACTIVATE: lower 16 bits of word_parameter 0 when the window becomes inactive ; 0x4452bf-0x4452c1
            return 0                                             ; 0x4452c6-0x4452c8
        case 16: MainWindowCloseConfirmAndQuit 0x4443b5()     # WM_CLOSE: DefWindowProcA is not called, so the window is destroyed only by the handler ; 0x445277
            return 0                                             ; 0x44527c-0x44527e
        case 20: MainWindowEraseBackgroundFillBlack 0x444768(window, word_parameter)     # WM_ERASEBKGND: word_parameter is the device context ; 0x4452d4-0x4452d6
            return 1     # the background is erased              ; 0x4452db-0x4452e0
    end
else if message <= 0x30f (signed)                                ; 0x44521b-0x445221
    if message == 0x30f     # WM_QUERYNEWPALETTE                 ; 0x445223
        MainWindowPaletteRealizeAndRedraw 0x4444a4()             ; 0x4452ab
        return 0     # 0 although the palette was realized       ; 0x4452b0-0x4452b2
    end
    test = message - 0x111                                       ; 0x445229
    if test == 0     # WM_COMMAND (0x111)                        ; 0x44522f
        MainWindowCommand 0x444b09(window, word_parameter)     # the menu and key command dispatch; the command number is the lower 16 bits of word_parameter ; 0x44528c-0x44528e
        return 0                                                 ; 0x445293-0x445295
    end
    test = test - 2                                              ; 0x445231
    if test == 0     # WM_TIMER (0x113); the timer number is not looked at ; 0x445234
        GameTimerStep 0x444445()                                 ; 0x445297
        return 0                                                 ; 0x44529c-0x44529e
    end
    test = test - 3                                              ; 0x445236
    if test == 0     # WM_INITMENU (0x116); any other message from 0x1d to 0x30e goes to DefWindowProcA below ; 0x445239-0x44523f
        MenuStateSetWhenOpened 0x444592(word_parameter)     # word_parameter is the menu handle ; 0x4452ca-0x4452cb
        return 0                                                 ; 0x4452d0-0x4452d2
    end
else
    test = message - 0x311                                       ; 0x445244
    if test == 0     # WM_PALETTECHANGED (0x311)                 ; 0x44524a
        MainWindowPaletteChanged 0x444547(window, word_parameter)     # word_parameter is the window that changed the palette ; 0x4452a0-0x4452a2
        return 0                                                 ; 0x4452a7-0x4452a9
    end
    test = test - 0x49f                                          ; 0x44524c
    if test == 0     # the program's own message 0x7b0, sent by the tamper check 0x42fe65; any other message above 0x30f goes to DefWindowProcA below ; 0x445252-0x445258
        MainWindowBadGameFileBoxShow 0x44517b()                  ; 0x4452e2
        return 1                                                 ; 0x4452e7-0x4452ec
    end
end
return DefWindowProcA 0x4659cb(window, message, word_parameter, long_parameter)     # every message without a case above ; 0x4452ee-0x4452f2
frame pop esi; pop ebx; pop ebp; ret 0x10     # returns the result in eax ; 0x4452f7-0x4452fa
```
