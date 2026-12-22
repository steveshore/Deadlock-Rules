# 0x439bac PaletteRebuildAndRealizeInDeviceContext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439bac |
| Name | PaletteRebuildAndRealizeInDeviceContext |
| Range | 0x439bac-0x439bc0 20 sha256:cc6a4723b97284fb47e15aa13b6befb5d7c8ecab446e8b148938f8e42b69b6a6 |
| System | 14 |
| File | 14_graphics/0x439bac_PaletteRebuildAndRealizeInDeviceContext.md |
| Status | written |
| Build order | 2 |
| Tracker | 1234 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; device_context:ptr@[ebp+8] (the device context to realize the game palette in: the main window device context 0x4dd8d8 from 0x439bc0, the movie window's device context 0x57e990 from 0x45374c) |
| Returns | i32@eax 1 when the palette was realized in the device context; 0 when the device context or the game palette handle is 0 (from 0x4399d1) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x439b2c PaletteRebuild; 0x4399d1 PaletteRealizeInDeviceContext |
| Called by | 0x439bc0 PaletteRebuildAndMainWindowInvalidate; 0x45374c VideoMoviePaletteCopyAndRealize |
| Data | palette.csv |
| Tests |  |

## What it does

Rebuilds the game palette (0x439b2c) and then selects and realizes it in the given device context (0x4399d1), returning that routine's result.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x439bac-0x439bad
PaletteRebuild 0x439b2c()                                       ; 0x439baf
i32 realized = PaletteRealizeInDeviceContext 0x4399d1(argument 1)     # argument 1: the device context to realize the game palette in ; 0x439bb4-0x439bb7
return realized     # 1, or 0 when the device context or the palette handle is 0 (left in eax) ; 0x439bb7
frame pop ebp; ret 4                                            ; 0x439bbc-0x439bbd
```
