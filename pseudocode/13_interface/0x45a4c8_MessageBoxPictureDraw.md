# 0x45a4c8 MessageBoxPictureDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a4c8 |
| Name | MessageBoxPictureDraw |
| Range | 0x45a4c8-0x45a4ed 37 sha256:ddb649fb78b8a59017a5d297933bb536a92f3b9fdd194355ed5d14d53f5ac910 |
| System | 13 |
| File | 13_interface/0x45a4c8_MessageBoxPictureDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1964 |
| Rules | UI U8.1 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the message box); draw_item:ptr@[ebp+0xc] (Windows draw-item record: + 0x14 control window, + 0x18 device context) |
| Returns | none (eax holds what the last call left) |
| Reads | message box record + 0x10 ptr picture (frame record) |
| Writes | none |
| Random | none |
| Calls | 0x465935; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | 0x45a575 MessageBoxDialogProcedure |
| Data | sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Draws the picture of a game message box, kept in the box's record, into the owner-drawn control being drawn.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45a4c8-0x45a4cb
ptr draw_item = argument 2     # Windows draw-item record: + 0x14 control window, + 0x18 device context ; 0x45a4cc
ptr box_record = GetWindowLongA 0x465935(argument 1, -21)     # the window's user data: the record of MessageBoxShow 0x45a5fc ; 0x45a4cf-0x45a4d4
PaintingDrawInOwnerDrawnControl 0x43acea(u32[draw_item + 0x14], u32[draw_item + 0x18], u32[box_record + 0x10] picture) ; 0x45a4d9-0x45a4e3
frame pop ebx; pop ebp; ret 8                                    ; 0x45a4e8-0x45a4ea
```
