# 0x4409db ControlAndDrawingLibrariesLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4409db |
| Name | ControlAndDrawingLibrariesLoad |
| Range | 0x4409db-0x440b9d 450 sha256:cdda586fc332a9219a19e2d6687bce36e18429f06c27b96e14d34011946ee667 |
| System | 0 |
| File | 00_program/0x4409db_ControlAndDrawingLibrariesLoad.md |
| Status | written |
| Build order | 0 |
| Tracker | 1380;153 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4d1c8c:u32 platform id (1 since start-up); 0x47fcf4-0x47fdef:text library and function names; 0x5720dc:u32 CTL3D32.DLL library handle (0 when not loaded); 0x5720e0:u32 BWCC32.DLL library handle (0 when not loaded); 0x5720e4:u32 WING32.DLL library handle (0 when not loaded) |
| Writes | 0x5720dc:u32 CTL3D32.DLL library handle (0 when not loaded); 0x5720e0:u32 BWCC32.DLL library handle (0 when not loaded); 0x5720e4:u32 WING32.DLL library handle (0 when not loaded); 0x47fc80:ptr Ctl3dRegister address; 0x47fc84:ptr Ctl3dAutoSubclass address; 0x47fc88:ptr Ctl3dUnregister address; 0x47fc8c:ptr Ctl3dColorChange address; 0x47fc90:ptr BWCCRegister address; 0x47fc94:ptr WinGSetDIBColorTable address; 0x47fc98:ptr WinGGetDIBColorTable address (ChangeDisplaySettingsA after the GOG patch); 0x47fc9c:ptr WinGBitBlt address; 0x47fca0:ptr WinGStretchBlt address; 0x47fca4:ptr WinGCreateDC address; 0x47fca8:ptr WinGRecommendDIBFormat address; 0x47fcac:ptr WinGGetDIBPointer address; 0x47fcb0:ptr WinGCreateBitmap address |
| Random | none |
| Calls | 0x46586f; 0x465845 |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | strings.json#tables.dll_function_names |
| Tests |  |

## What it does

Loads CTL3D32.DLL (only when the platform id 0x4d1c8c is not 1, so never in this release), BWCC32.DLL and WING32.DLL, and stores the addresses of the functions it finds in 0x47fc80-0x47fcb0. A missing library is skipped without a message, and a function that is not found leaves its cell on the stub it holds from the file (0x4409c9, or 0x4409d5 for Ctl3dColorChange).

## How it is used

Right after it the GOG patch (0x442ec3) puts ChangeDisplaySettingsA into 0x47fc98, and 0x440b9d frees the libraries at exit.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi ; 0x4409db-0x4409df
ptr names = 0x47fcf4     # block of library and function names, one after another; the code reaches each by its offset ; 0x4409e0
# A name that is not found leaves its cell as it was: on the stub it holds from the file (0x4409c9, or 0x4409d5 in 0x47fc8c), both of which return 1.
if u32[0x4d1c8c] platform_id != 1     # start-up has always set it to 1 by now, so CTL3D32.DLL is never loaded ; 0x4409e5-0x4409ec
    u32[0x5720dc] three_dimensional_controls_library = LoadLibraryA 0x46586f(names + 0 "CTL3D32.DLL") ; 0x4409ee-0x4409f4
    if u32[0x5720dc] != 0 ; 0x4409f9-0x4409fb
        ptr found = GetProcAddress 0x465845(u32[0x5720dc], names + 0xc "Ctl3dRegister") ; 0x4409fd-0x440a0c
        if found != 0, u32[0x47fc80] = found ; 0x440a0e-0x440a12
        found = GetProcAddress 0x465845(u32[0x5720dc], names + 0x1a "Ctl3dAutoSubclass") ; 0x440a18-0x440a27
        if found != 0, u32[0x47fc84] = found ; 0x440a29-0x440a2d
        found = GetProcAddress 0x465845(u32[0x5720dc], names + 0x2c "Ctl3dUnregister") ; 0x440a33-0x440a42
        if found != 0, u32[0x47fc88] = found ; 0x440a44-0x440a48
        found = GetProcAddress 0x465845(u32[0x5720dc], names + 0x3c "Ctl3dColorChange") ; 0x440a4e-0x440a5d
        if found != 0, u32[0x47fc8c] = found ; 0x440a5f-0x440a63
    end
end
u32[0x5720e0] borland_controls_library = LoadLibraryA 0x46586f(names + 0x4d "BWCC32.DLL") ; 0x440a69-0x440a72
if u32[0x5720e0] != 0 ; 0x440a77-0x440a79
    ptr found = GetProcAddress 0x465845(u32[0x5720e0], names + 0x58 "BWCCRegister") ; 0x440a7b-0x440a8a
    if found != 0, u32[0x47fc90] = found ; 0x440a8c-0x440a90
end
u32[0x5720e4] drawing_library = LoadLibraryA 0x46586f(names + 0x65 "WING32.DLL") ; 0x440a96-0x440a9f
if u32[0x5720e4] != 0     # else the routine ends, with no message ; 0x440aa4-0x440aa6
    ptr found = GetProcAddress 0x465845(u32[0x5720e4], names + 0x70 "WinGSetDIBColorTable") ; 0x440aac-0x440abb
    if found != 0, u32[0x47fc94] = found ; 0x440abd-0x440ac1
    found = GetProcAddress 0x465845(u32[0x5720e4], names + 0x85 "WinGGetDIBColorTable") ; 0x440ac7-0x440ad9
    if found != 0, u32[0x47fc98] = found     # replaced right after this routine by ChangeDisplaySettingsA (the GOG patch, 0x442ec3) ; 0x440adb-0x440adf
    found = GetProcAddress 0x465845(u32[0x5720e4], names + 0x9a "WinGBitBlt") ; 0x440ae5-0x440af7
    if found != 0, u32[0x47fc9c] = found ; 0x440af9-0x440afd
    found = GetProcAddress 0x465845(u32[0x5720e4], names + 0xa5 "WinGStretchBlt") ; 0x440b03-0x440b15
    if found != 0, u32[0x47fca0] = found ; 0x440b17-0x440b1b
    found = GetProcAddress 0x465845(u32[0x5720e4], names + 0xb4 "WinGCreateDC") ; 0x440b21-0x440b33
    if found != 0, u32[0x47fca4] = found ; 0x440b35-0x440b39
    found = GetProcAddress 0x465845(u32[0x5720e4], names + 0xc1 "WinGRecommendDIBFormat") ; 0x440b3f-0x440b51
    if found != 0, u32[0x47fca8] = found ; 0x440b53-0x440b57
    found = GetProcAddress 0x465845(u32[0x5720e4], names + 0xd8 "WinGGetDIBPointer") ; 0x440b5d-0x440b6f
    if found != 0, u32[0x47fcac] = found ; 0x440b71-0x440b75
    found = GetProcAddress 0x465845(u32[0x5720e4], names + 0xea "WinGCreateBitmap") ; 0x440b7b-0x440b8d
    if found != 0, u32[0x47fcb0] = found ; 0x440b8f-0x440b93
end
frame pop esi; pop ebx; pop ebp; ret ; 0x440b99-0x440b9c
```
