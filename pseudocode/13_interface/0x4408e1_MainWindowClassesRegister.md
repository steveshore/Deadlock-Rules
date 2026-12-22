# 0x4408e1 MainWindowClassesRegister
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4408e1 |
| Name | MainWindowClassesRegister |
| Range | 0x4408e1-0x4409c9 232 sha256:c418177c95fbab4e804d14b626fde36e1174fec000f87626be2d52cc92c9e162 |
| System | 13 |
| File | 13_interface/0x4408e1_MainWindowClassesRegister.md |
| Status | written |
| Build order | 0 |
| Tracker | 1378;156 |
| Rules | UI U1.1 |
| Arguments | stdcall ret 4; program_handle:u32@[ebp+8] (the program instance) |
| Returns | i32@eax 1 always |
| Reads | none (the class names 0x47fa27, 0x47fa18, 0x47fa33, 0x47fa3d, 0x47fa46, 0x47fa51 and 0x47fa5e are passed by address only) |
| Writes | [ebp-0x28] 40-byte window class record |
| Random | none |
| Calls | 0x45f34c; 0x46594d; 0x465947; 0x465b3f; 0x465923 |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | menus_keys.json#window_procedures |
| Tests |  |

## What it does

Registers the program's seven window classes: XenoMainWnd, XenoBalloonWnd, XenoVideo, XenoWinG, XenoCustom, XenoSpeedBar and XenoBackground, all with style 0x2b, 16 bytes of window data, icon 3, the arrow cursor and an empty background brush. The registration results are not checked.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi ; 0x4408e1-0x4408e8
ptr program_handle = argument 1 ; 0x4408e9
# window_class is the WNDCLASSA record: + 0 style, + 4 window procedure, + 8 extra class bytes, + 0xc extra window bytes, + 0x10 program, + 0x14 icon, + 0x18 cursor, + 0x1c background brush, + 0x20 menu name, + 0x24 class name
ptr window_class = address of the 0x28-byte local at [ebp - 0x28] ; 0x4408ec
call 0x45f34c(window_class, 0, 0x28)     # C runtime memset; cdecl ; 0x4408ef-0x4408f9
u32[window_class + 0] = 0x2b     # redraw when the height (1) or width (2) changes, double-clicks (8), own device context (0x20) ; 0x4408fc
i32[window_class + 0xc] = 16     # bytes of data kept with each window ; 0x440902
u32[window_class + 0x10] = program_handle ; 0x440909
u32[window_class + 0x14] = LoadIconA 0x46594d(program_handle, 3)     # icon 3 ; 0x44090c-0x440914
u32[window_class + 0x18] = LoadCursorA 0x465947(0, 0x7f00)     # the standard arrow cursor (IDC_ARROW) ; 0x440917-0x440923
u32[window_class + 0x1c] = GetStockObject 0x465b3f(5)     # stock object 5, the empty brush: Windows paints no background ; 0x440926-0x44092d
u32[window_class + 4] = 0x445199     # MainWindowProcedure ; 0x440930
u32[window_class + 0x24] = 0x47fa27 "XenoMainWnd" ; 0x440937
RegisterClassA 0x465923(window_class)     # none of the seven results is tested ; 0x44093e-0x44093f
u32[window_class + 4] = 0x4260ee     # BalloonHelpWindowProcedure ; 0x440944
u32[window_class + 0x24] = 0x47fa18 "XenoBalloonWnd" ; 0x44094b
RegisterClassA 0x465923(window_class) ; 0x440952-0x440953
u32[window_class + 4] = 0x453c2e     # VideoWindowProcedure ; 0x440958
u32[window_class + 0x24] = 0x47fa33 "XenoVideo" ; 0x44095f
RegisterClassA 0x465923(window_class) ; 0x440966-0x440967
u32[window_class + 4] = 0x4211f7     # OffScreenPictureWindowProcedure ; 0x44096c
u32[window_class + 0x24] = 0x47fa3d "XenoWinG" ; 0x440973
RegisterClassA 0x465923(window_class) ; 0x44097a-0x44097b
u32[window_class + 4] = 0x4300a3     # PanelXenoCustomWindowProcedure ; 0x440980
u32[window_class + 0x24] = 0x47fa46 "XenoCustom" ; 0x440987
RegisterClassA 0x465923(window_class) ; 0x44098e-0x44098f
u32[window_class + 4] = 0x44c61f     # ToolbarWindowProcedure ; 0x440994
u32[window_class + 0x24] = 0x47fa51 "XenoSpeedBar" ; 0x44099b
RegisterClassA 0x465923(window_class) ; 0x4409a2-0x4409a3
u32[window_class + 4] = 0x425ebc     # MapAreaWindowProcedure ; 0x4409a8
u32[window_class + 0x24] = 0x47fa5e "XenoBackground" ; 0x4409af
RegisterClassA 0x465923(window_class) ; 0x4409b6-0x4409b7
return 1 ; 0x4409bc
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x4409c1-0x4409c6
```
