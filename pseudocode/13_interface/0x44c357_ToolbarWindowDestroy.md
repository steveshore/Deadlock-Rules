# 0x44c357 ToolbarWindowDestroy
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c357 |
| Name | ToolbarWindowDestroy |
| Range | 0x44c357-0x44c366 15 sha256:43453a4e46fbe1fd2af0cd9640270ca7a32e5bb831efcd7d889cf19c1dddb781 |
| System | 13 |
| File | 13_interface/0x44c357_ToolbarWindowDestroy.md |
| Status | written |
| Build order | 4 |
| Tracker | 1676 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:ptr@[ebp+8] (the toolbar window) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x421115 OffScreenPictureWindowSurfaceFree |
| Called by | 0x44c61f ToolbarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The toolbar window's WM_DESTROY step: frees the window's off-screen picture (0x421115).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c357-0x44c358
OffScreenPictureWindowSurfaceFree 0x421115(argument 1)     # the toolbar window ; 0x44c35a-0x44c35d
frame pop ebp; ret 4                                             ; 0x44c362-0x44c363
```
