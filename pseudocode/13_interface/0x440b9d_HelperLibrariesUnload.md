# 0x440b9d HelperLibrariesUnload
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440b9d |
| Name | HelperLibrariesUnload |
| Range | 0x440b9d-0x440c75 216 sha256:36ac093ba68027581aef89387aa3fe41501b8e1254e45b69b78b95f7e533037f |
| System | 13 |
| File | 13_interface/0x440b9d_HelperLibrariesUnload.md |
| Status | written |
| Build order | 0 |
| Tracker | 1381 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x5720dc:u32 CTL3D32.DLL library handle (0 when not loaded); 0x5720e0:u32 BWCC32.DLL library handle (0 when not loaded); 0x5720e4:u32 WING32.DLL library handle (0 when not loaded) |
| Writes | 0x5720dc:u32 CTL3D32.DLL library handle (set to 0); 0x5720e0:u32 BWCC32.DLL library handle (set to 0); 0x5720e4:u32 WING32.DLL library handle (set to 0); 0x47fc80:ptr Ctl3dRegister address; 0x47fc84:ptr Ctl3dAutoSubclass address; 0x47fc88:ptr Ctl3dUnregister address; 0x47fc8c:ptr Ctl3dColorChange address; 0x47fc90:ptr BWCCRegister address; 0x47fc94:ptr WinGSetDIBColorTable address; 0x47fc9c:ptr WinGBitBlt address; 0x47fca0:ptr WinGStretchBlt address; 0x47fca4:ptr WinGCreateDC address; 0x47fca8:ptr WinGRecommendDIBFormat address; 0x47fcac:ptr WinGGetDIBPointer address; 0x47fcb0:ptr WinGCreateBitmap address |
| Random | none |
| Calls | 0x46583f |
| Called by | 0x441073 ProgramExitCleanUpAndQuit |
| Data | none |
| Tests |  |

## What it does

Frees each helper library that is loaded (CTL3D32.DLL, BWCC32.DLL, WING32.DLL), clears its handle and puts the stubs back in its function cells (0x4409c9, and 0x4409d5 in 0x47fc8c). The cell 0x47fc98 is left as it is, with ChangeDisplaySettingsA for the program exit.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x440b9d-0x440b9e
if u32[0x5720dc] three_dimensional_controls_library != 0     # CTL3D32.DLL ; 0x440ba0-0x440ba7
    FreeLibrary 0x46583f(u32[0x5720dc]) ; 0x440ba9-0x440baf
    u32[0x5720dc] = 0 ; 0x440bb4-0x440bb6
    u32[0x47fc80] = 0x4409c9     # Ctl3dRegister back to the stub that takes one argument and returns 1 ; 0x440bbb
    u32[0x47fc84] = 0x4409c9     # Ctl3dAutoSubclass ; 0x440bc5
    u32[0x47fc88] = 0x4409c9     # Ctl3dUnregister ; 0x440bcf
    u32[0x47fc8c] = 0x4409d5     # Ctl3dColorChange back to LibraryStubReturnOne, which takes no argument ; 0x440bd9
end
if u32[0x5720e0] borland_controls_library != 0     # BWCC32.DLL ; 0x440be3-0x440bea
    FreeLibrary 0x46583f(u32[0x5720e0]) ; 0x440bec-0x440bf2
    u32[0x5720e0] = 0 ; 0x440bf7-0x440bf9
    u32[0x47fc90] = 0x4409c9     # BWCCRegister ; 0x440bfe
end
if u32[0x5720e4] drawing_library != 0     # WING32.DLL ; 0x440c08-0x440c0f
    FreeLibrary 0x46583f(u32[0x5720e4]) ; 0x440c11-0x440c17
    u32[0x5720e4] = 0 ; 0x440c1c-0x440c1e
    u32[0x47fc94] = 0x4409c9     # WinGSetDIBColorTable ; 0x440c23
    # ten no-operation instructions, put by the GOG patch over the reset of 0x47fc98, which keeps ChangeDisplaySettingsA for the program exit ; 0x440c2d-0x440c36
    u32[0x47fc9c] = 0x4409c9     # WinGBitBlt ; 0x440c37
    u32[0x47fca0] = 0x4409c9     # WinGStretchBlt ; 0x440c41
    u32[0x47fca4] = 0x4409c9     # WinGCreateDC ; 0x440c4b
    u32[0x47fca8] = 0x4409c9     # WinGRecommendDIBFormat ; 0x440c55
    u32[0x47fcac] = 0x4409c9     # WinGGetDIBPointer ; 0x440c5f
    u32[0x47fcb0] = 0x4409c9     # WinGCreateBitmap ; 0x440c69
end
frame pop ebp; ret ; 0x440c73-0x440c74
```
