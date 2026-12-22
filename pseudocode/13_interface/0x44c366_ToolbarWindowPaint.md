# 0x44c366 ToolbarWindowPaint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c366 |
| Name | ToolbarWindowPaint |
| Range | 0x44c366-0x44c375 15 sha256:4e21281a339869d65f97db529e1dec571b9532c488f1931ef65a6b5bbc16c474 |
| System | 13 |
| File | 13_interface/0x44c366_ToolbarWindowPaint.md |
| Status | written |
| Build order | 1 |
| Tracker | 1677 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:ptr@[ebp+8] (the toolbar window) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x421153 OffScreenPictureWindowPaint |
| Called by | 0x44c61f ToolbarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The toolbar window's WM_PAINT step: copies its off-screen picture to the window with the game palette (0x421153).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c366-0x44c367
OffScreenPictureWindowPaint 0x421153(argument 1)     # the toolbar window ; 0x44c369-0x44c36c
frame pop ebp; ret 4                                             ; 0x44c371-0x44c372
```
