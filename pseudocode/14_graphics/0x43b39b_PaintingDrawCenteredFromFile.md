# 0x43b39b PaintingDrawCenteredFromFile
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b39b |
| Name | PaintingDrawCenteredFromFile |
| Range | 0x43b39b-0x43b40e 115 sha256:f77c9e9ca4b5de2cdfecaa047cb6f1d89400efb25f9d9e10be76b6824e262844 |
| System | 14 |
| File | 14_graphics/0x43b39b_PaintingDrawCenteredFromFile.md |
| Status | written |
| Build order | 5 |
| Tracker | 1270 |
| Rules | Assets |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (frame record: a painting, a help picture or the group 101 ground decal) |
| Returns | none (eax holds what ScreenPictureCopyInClipped 0x43a60f returned) |
| Reads | record +0x4:i16 width, +0x6:i16 height, +0xc:u32 offset in SPRITELG.DAT; 0x47d988:text 'SPRITELG.DAT' |
| Writes | 0x4e11a8:bytes shared picture buffer (width x height bytes from SPRITELG.DAT through FileBytesAtOffsetRead 0x4406c7); the pointer picture record 0x4d1e20 cleared through 0x430a1d; the current surface's pixels in the 148 x 148 area at its top-left (pixel 0 transparent) |
| Random | none |
| Calls | 0x430a1d PointerPictureRemove; 0x4406c7 FileBytesAtOffsetRead; 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x427324 SkirineenTechnologyDialogPicturePanelDraw; 0x43b40e HelpDialogPicturePanelDraw; 0x4546ad AdvisorClipStillPictureShow; 0x45aa34 ResearchDialogPicturePanelDraw |
| Data | sprite_groups.json#frame_record; sprite_groups.json#lists_without_group_entry |
| Tests |  |

## What it does

Drops any picture on the pointer (0x430a1d), reads the record's picture straight from SPRITELG.DAT into the shared buffer 0x4e11a8 and copies it onto the current surface centered in a 148 x 148 area at its top-left ((148 - width) / 2, (148 - height) / 2, rounded toward zero), pixel 0 transparent; the record's loaded picture (+0x8) is not used.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x43b39b-0x43b39e
ptr record = argument 1     # frame record: +4 i16 width, +6 i16 height, +0xc offset in SPRITELG.DAT (its +8 loaded pixels are not used) ; 0x43b39f
PointerPictureRemove 0x430a1d()     # drops any picture on the pointer and clears its record 0x4d1e20 (its save-under buffer is also 0x4e11a8) ; 0x43b3a2
i32 byte_count = lower32(sx16(i16[record + 0x4]) * sx16(i16[record + 0x6]))     # width x height; signed product, lower 32 bits kept ; 0x43b3a7-0x43b3af
FileBytesAtOffsetRead 0x4406c7(0x47d988, 0x4e11a8, u32[record + 0xc], byte_count)     # 'SPRITELG.DAT': byte_count bytes from the record's offset into the shared picture buffer 0x4e11a8 ; 0x43b3b1-0x43b3bf
i32 x = 0x94 - sx16(i16[record + 0x4])     # 148 minus the width; the width passes through the stack ; 0x43b3c4-0x43b3cf
x = x / 2     # sar then adc of the carry when negative: rounds toward zero ; 0x43b3d1-0x43b3d5
i32 y = 0x94 - sx16(i16[record + 0x6])     # 148 minus the height ; 0x43b3d8-0x43b3e3
y = y / 2     # rounds toward zero, as above ; 0x43b3e5-0x43b3e9
ScreenPictureCopyInClipped 0x43a60f(0x4e11a8, x, y, sx16(i16[record + 0x4]), sx16(i16[record + 0x6]), sx16(i16[record + 0x4]), 0)     # centered in a 148 x 148 area at the current surface's top-left; row length = width; mode 0: pixel 0 transparent ; 0x43b3ec-0x43b404
frame pop ebx; pop ebp; ret 4                                ; 0x43b409-0x43b40b
```
