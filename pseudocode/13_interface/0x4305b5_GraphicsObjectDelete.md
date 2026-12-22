# 0x4305b5 GraphicsObjectDelete
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4305b5 |
| Name | GraphicsObjectDelete |
| Range | 0x4305b5-0x4305c6 17 sha256:07464228affea8ed821909138a368fb451123b6281246de547b948e99f621270 |
| System | 13 |
| File | 13_interface/0x4305b5_GraphicsObjectDelete.md |
| Status | written |
| Build order | 0 |
| Tracker | 1034 |
| Rules | UI U1.5 |
| Arguments | stdcall ret 4; graphics_object:ptr@[ebp+8] (handle of a Windows drawing object) |
| Returns | u32@eax DeleteObject's result, not 0 when the object was deleted |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x465b57 |
| Called by | 0x4398ec PaletteSystemClearToBlack; 0x439b2c PaletteRebuild; 0x439ce0 ScreenSurfaceBitmapAndDeviceContextFree; 0x43a79a PanelPercentBarDrawOnDeviceContext; 0x43a978 PanelPictureListItemDrawOnDeviceContext; 0x43ac05 PanelBevelDrawOnDeviceContext; 0x441073 ProgramExitCleanUpAndQuit |
| Data | none |
| Tests |  |

## What it does

Deletes the given Windows drawing object (DeleteObject) and returns its result.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4305b5-0x4305b6
return DeleteObject 0x465b57(argument 1)     # not 0 when the object was deleted; the code's test of the result decides nothing ; 0x4305b8-0x4305c0
frame pop ebp; ret 4                                         ; 0x4305c2-0x4305c3
```
