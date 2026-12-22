# 0x441073 ProgramExitCleanUpAndQuit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441073 |
| Name | ProgramExitCleanUpAndQuit |
| Range | 0x441073-0x4411b8 325 + 0x440850-0x440867 23 sha256:bb50de361ec96f6466f798a9ad200cba5b62a9c1ec675f622319a5949c3882a4 |
| System | 13 |
| File | 13_interface/0x441073_ProgramExitCleanUpAndQuit.md |
| Status | written |
| Build order | 23 |
| Tracker | 1387;220 |
| Rules | UI U1.5; UI U3.2 |
| Arguments | cdecl; none |
| Returns | none (eax holds what PostQuitMessage left) |
| Reads | 0x47faa4:u32 Play on Mplayer chosen; 0x47d924:u32 game palette handle; 0x47d928:u32 the main window device context's palette from before the game palette was selected; 0x4dd8d8:u32 main window device context; 0x4dd8d0:u32 game menu; 0x4dd8e4:u32 bitmap resource 55; 0x4dd8e8:u32 brush made with bitmap 55 (CreateBrushIndirect); 0x4dd8e0:u32 background tile bitmap (bitmap resource 2); 0x4dd8dc:u32 memory device context (compatible with the main window device context); 0x4dd8c4:u32 main window; 0x4dd8bc:u32 program handle; 0x47fc88:ptr Ctl3dUnregister address (called through); 0x47fc98:ptr ChangeDisplaySettingsA address (called through) |
| Writes | 0x47d924:u32 game palette handle (0); 0x47d928:u32 the main window device context's palette from before the game palette was selected (0); 0x4dd8d0:u32 game menu (0); 0x4dd8e4:u32 bitmap 55 (0); 0x4dd8e8:u32 brush made with bitmap 55 (0); 0x4dd8e0:u32 background tile bitmap (0); 0x4dd8dc:u32 memory device context (0); 0x4dd8d8:u32 main window device context (0); 0x4dd8c4:u32 main window (0); the display mode (put back to the Windows settings) and the thread's message queue (WM_QUIT) |
| Random | none |
| Calls | indirect@0x440859; 0x465a8b; 0x440f71 SalesPitchDialogRun; 0x440fac GameCloseAndResourcesFree; 0x465b09; 0x4305b5 GraphicsObjectDelete; 0x465a01; 0x465b5d; 0x465a7f; 0x442622 MainWindowChildWindowsDestroy; 0x41f2dd MemoryAllocationTableFreeAll; indirect@0x44117a; 0x454694 VideoSmackerLibraryFree; 0x44e5d3 SoundDriverLibraryStopAndUnload; 0x4477d6 NetworkLibraryUnload; 0x440b9d HelperLibrariesUnload; 0x4659c5 |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

The program's exit (UI U1.5 .124966): runs the end-of-demo pitch 0x440f71(1) unless 0x47faa4 is set (it never shows in this exe), closes the game with 0x440fac(1), selects the old palette back and deletes the game palette, destroys the menu, deletes the GDI objects made at startup (bitmap 55, the brush made with it, the background tile bitmap), the memory device context and the main window device context, destroys the child windows, frees the allocation table, calls Ctl3dUnregister, unloads the movie, sound, network and helper libraries and destroys the main window. Last, in the GOG patch piece 0x440850, it calls ChangeDisplaySettingsA(0, 0) to put back the display mode of the Windows settings and posts the quit message.

## How it is used

Called once by MainRoutineAndTurnLoop 0x442dd1 at 0x44345b, both when the setup screens are left without a game (0x4430c7) and after a game that ends the program (exit flag 0x4dd91c). Draw order: it draws nothing itself and its callees have no draws of their own (0x440fac's own cell); while 0x446dd6 and 0x446aaa wait inside 0x440fac they run the message pump 0x4411b8, during which the main window's timer step GameTimerStep 0x444445 can run, with the draws its file gives in order (movie tick, music tick, received commands, then the copy check 0x42fe65 from turn 20).

## Pseudocode

```
frame push ebp; mov ebp, esp                                   ; 0x441073-0x441074
if u32[0x47faa4] == 0     # 0x47faa4 Play on Mplayer chosen (set by Multi-Player Setup 0x43d43f) ; 0x441076-0x44107d
    SalesPitchDialogRun 0x440f71(1)     # the end-of-demo pitch (limited version only) ; 0x44107f-0x441081
end
GameCloseAndResourcesFree 0x440fac(1)     # closes the game; 1: the local player leaves the network session and the network is shut down ; 0x441086-0x441088
if u32[0x47d924] != 0     # 0x47d924 game palette handle     ; 0x44108d-0x441094
    SelectPalette 0x465b09(u32[0x4dd8d8], u32[0x47d928], 0)     # puts the 0x47d928 earlier palette back into the 0x4dd8d8 main window device context, as a foreground palette ; 0x441096-0x4410a4
    GraphicsObjectDelete 0x4305b5(u32[0x47d924])     # deletes the game palette ; 0x4410a9-0x4410af
    u32[0x47d924] = 0                                          ; 0x4410b4-0x4410b6
    u32[0x47d928] = 0                                          ; 0x4410bb-0x4410bd
end
if u32[0x4dd8d0] != 0     # 0x4dd8d0 game menu                ; 0x4410c2-0x4410c9
    DestroyMenu 0x465a01(u32[0x4dd8d0])                        ; 0x4410cb-0x4410d1
    u32[0x4dd8d0] = 0                                          ; 0x4410d6-0x4410d8
end
if u32[0x4dd8e4] != 0     # 0x4dd8e4 bitmap resource 55 ; 0x4410dd-0x4410e4
    GraphicsObjectDelete 0x4305b5(u32[0x4dd8e4])               ; 0x4410e6-0x4410ec
    u32[0x4dd8e4] = 0                                          ; 0x4410f1-0x4410f3
end
if u32[0x4dd8e8] != 0     # 0x4dd8e8 brush made with bitmap 55 ; 0x4410f8-0x4410ff
    GraphicsObjectDelete 0x4305b5(u32[0x4dd8e8])               ; 0x441101-0x441107
    u32[0x4dd8e8] = 0                                          ; 0x44110c-0x44110e
end
if u32[0x4dd8e0] != 0     # 0x4dd8e0 background tile bitmap (bitmap resource 2) ; 0x441113-0x44111a
    GraphicsObjectDelete 0x4305b5(u32[0x4dd8e0])               ; 0x44111c-0x441122
    u32[0x4dd8e0] = 0                                          ; 0x441127-0x441129
end
if u32[0x4dd8dc] != 0     # 0x4dd8dc memory device context (compatible with the main window's) ; 0x44112e-0x441135
    DeleteDC 0x465b5d(u32[0x4dd8dc])                           ; 0x441137-0x44113d
    u32[0x4dd8dc] = 0                                          ; 0x441142-0x441144
end
if u32[0x4dd8d8] != 0     # main window device context        ; 0x441149-0x441150
    ReleaseDC 0x465a7f(u32[0x4dd8c4], u32[0x4dd8d8])     # 0x4dd8c4 main window ; 0x441152-0x44115e
    u32[0x4dd8d8] = 0                                          ; 0x441163-0x441165
end
MainWindowChildWindowsDestroy 0x442622()     # the toolbar and background child windows ; 0x44116a
MemoryAllocationTableFreeAll 0x41f2dd()                        ; 0x44116f
call through u32[0x47fc88](u32[0x4dd8bc])     # 0x47fc88 Ctl3dUnregister address (CTL3D32.DLL), with the 0x4dd8bc program handle ; 0x441174-0x44117a
VideoSmackerLibraryFree 0x454694()                             ; 0x441180
SoundDriverLibraryStopAndUnload 0x44e5d3()                     ; 0x441185
NetworkLibraryUnload 0x4477d6()                                ; 0x44118a
HelperLibrariesUnload 0x440b9d()     # frees CTL3D32, BWCC32 and WING32; leaves 0x47fc98 in place (GOG patch) ; 0x44118f
if u32[0x4dd8c4] != 0     # main window                       ; 0x441194-0x44119b
    DestroyWindow 0x4659c5(u32[0x4dd8c4])                      ; 0x44119d-0x4411a3
    u32[0x4dd8c4] = 0                                          ; 0x4411a8-0x4411aa
end
go to patch     # the GOG patch's jump into code outside the routine's slot ; 0x4411af

# piece outside the slot (GOG patch, 0x440850-0x440867)
patch: call through u32[0x47fc98](0, 0)     # 0x47fc98 ChangeDisplaySettingsA address: with no settings, puts back the display mode of the Windows settings ; 0x440850-0x440859
PostQuitMessage 0x465a8b(0)                                    ; 0x44085b-0x44085d
go to exit                                                     ; 0x440862
exit: frame pop ebp; ret                                       ; 0x4411b6-0x4411b7
```
