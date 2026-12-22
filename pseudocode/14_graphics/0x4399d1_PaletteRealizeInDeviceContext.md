# 0x4399d1 PaletteRealizeInDeviceContext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4399d1 |
| Name | PaletteRealizeInDeviceContext |
| Range | 0x4399d1-0x439a14 67 sha256:368cae82ac5351e7bf3f6ac6c086bb404925f1b3be9899990518b09b16cba137 |
| System | 14 |
| File | 14_graphics/0x4399d1_PaletteRealizeInDeviceContext.md |
| Status | written |
| Build order | 0 |
| Tracker | 1231 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; device_context:ptr@[ebp+8] (a Windows device context, may be 0) |
| Returns | i32@eax 1 when the palette was realized; 0 when the device context is 0 or no game palette is made (0x47d924 is 0) |
| Reads | 0x47d924:u32 game palette handle (the logical palette made by 0x439b2c) |
| Writes | none (the device context's realized palette, through SelectPalette and RealizePalette) |
| Random | none |
| Calls | 0x465b09; 0x465b21 |
| Called by | 0x4260ee BalloonHelpWindowProcedure; 0x439bac PaletteRebuildAndRealizeInDeviceContext |
| Data | none |
| Tests |  |

## What it does

Selects the game palette 0x47d924 into the given device context (not forced into the background), realizes it, and selects the device context's previous palette back; returns 1, or 0 without doing anything when the device context or the palette handle is 0.

## How it is used

Called by the balloon window's paint handler 0x4260ee with the device context from BeginPaint, and by 0x439bac, which first rebuilds the palette (0x439b2c) and then realizes it in its caller's device context.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x4399d1-0x4399d5
ptr device_context = argument 1                                 ; 0x4399d6
if device_context == 0, return 0                                ; 0x4399d9-0x4399db, 0x439a0c
if u32[0x47d924] == 0, return 0     # 0x47d924 game palette handle: none made yet ; 0x4399dd-0x4399e4, 0x439a0c
ptr old_palette = SelectPalette 0x465b09(device_context, u32[0x47d924], 0)     # not forced into the background ; 0x4399e6-0x4399f4
RealizePalette 0x465b21(device_context)                         ; 0x4399f6-0x4399f7
SelectPalette 0x465b09(device_context, old_palette, 0)     # the old palette back ; 0x4399fc-0x439a00
return 1                                                        ; 0x439a05-0x439a0a
frame pop esi; pop ebx; pop ebp; ret 4                          ; 0x439a0e-0x439a11
```
