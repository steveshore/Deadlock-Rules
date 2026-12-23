# 0x44d167 MessagePictureWindowMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44d167 |
| Name | MessagePictureWindowMake |
| Range | 0x44d167-0x44d2cf 360 sha256:ff31c89b55cf50e1031c2e5403e263b4cf2f46c5f3cc572f23a4ee5b524a899e |
| System | 13 |
| File | 13_interface/0x44d167_MessagePictureWindowMake.md |
| Status | written |
| Build order | 5 |
| Tracker | 1707 |
| Rules | F37.12 |
| Arguments | stdcall ret 0xc; dialog:u32@[ebp+8] (the dialog window: Current Events 10150 or Oolan's Advice 10200); group:i32@[ebp+0xc] (sprite group; below 0 it means minus the value plus the local player's race); frame:i32@[ebp+0x10] (frame in the group; below 0 it means minus the value plus the local player's race) |
| Returns | u32@eax the new picture window (class XenoWinG, control id 5003), 0 when it could not be made |
| Reads | 0x47fa78:ptr local player record (+2 i8 race, only for a group or frame below 0); 0x479470:ptr sprite group table (12-byte entries by group, + 0 frame list pointer); frame record (16 bytes from the frame list by frame) +0x4:i16 width, +0x6:i16 height, +0x8:ptr pixels (0 when not loaded), +0xc:u32 offset in SPRITELG.DAT; 0x499e44:text 'SPRITELG.DAT'; 0x499e50:text empty window title (the zero that ends 'SPRITELG.DAT'); 0x499e51:text window class 'XenoWinG'; 0x4dd8bc:u32 program handle; dialog controls 8 (message text) and 43 (frame around it) |
| Writes | 0x4e11a8:bytes shared picture buffer (width x height bytes read from SPRITELG.DAT through FileBytesAtOffsetRead 0x4406c7, only when frame record +0x8 is 0); dialog control 8 moved and resized; the new window's off-screen surface (filled with palette index 11, then the picture copied with pixel 0 transparent) |
| Random | none |
| Calls | 0x430a1d PointerPictureRemove; 0x4406c7 FileBytesAtOffsetRead; 0x465a61; 0x465a91; 0x465953; 0x46592f; 0x4659d1; 0x465935; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a565 BoxFillByModeInClipBox; 0x43a60f ScreenPictureCopyInClipped; 0x465929 |
| Called by | 0x4364c0 EventMessageDialogEntryShow; 0x43694d AdvisorQuestionDialogProcedure; 0x44d2cf TutorialMessageDialogProcedure |
| Data | sprite_groups.json#groups; dialogs.json; strings.json#tables.code_literals |
| Tests |  |

## What it does

Puts a sprite frame picture into a message box: it makes a XenoWinG child window (control id 5003) of the frame's size at the left of frame control 43 plus 4 pixels across and down, fills its surface with palette index 11 and copies the picture onto it with pixel 0 transparent, and moves the text control 8 to the right of the picture inside the frame (x = frame left + picture width + 12, y = frame top + 2, frame width - picture width - 16 wide, frame height - 4 high). A frame whose pixels are not loaded is first read from SPRITELG.DAT into the shared buffer 0x4e11a8, after the picture on the pointer is removed (it can use the same buffer); returns the window.

## How it is used

Called by the Current Events message step 0x4364c0 (group 14, the event pictures, with the frame from the event table 0x47a8aa; the window is kept in 0x4d2ad4 and destroyed before the next message's picture is made), by the initialization of Oolan's Advice for advisor questions 0x43694d (group 14 and the question record's 16-bit value + 0x10, skipped when it is -1) and by the initialization of the tutorial box 0x44d2cf (the step-table record's group + 2 and frame + 4, skipped when the group is -1); the last two ignore the result.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi     # locals: rectangle at [ebp - 0x18] (i32 left, top [ebp - 0x14], right [ebp - 0x10], bottom [ebp - 0xc]); i32 height [ebp - 8]; ptr pixels [ebp - 4] ; 0x44d167-0x44d16f
i32 frame = argument 3     # sprite frame number; below 0: minus it, plus the local player's race ; 0x44d170
i32 group = argument 2     # sprite group number; below 0: minus it, plus the local player's race ; 0x44d173
u32 dialog = argument 1     # the dialog window that gets the picture ; 0x44d176
if group < 0 (signed)                                            ; 0x44d179-0x44d17b
    group = (0 - group) + sx8(i8[u32[0x47fa78] + 2])     # local player record + 2: race ; 0x44d17d-0x44d189
end
if frame < 0 (signed)                                            ; 0x44d18b-0x44d18d
    frame = (0 - frame) + sx8(i8[u32[0x47fa78] + 2])     # local player record + 2: race ; 0x44d18f-0x44d19b
end
ptr frame_record = u32[0x479470 + group * 12] + (frame << 4)     # sprite group table entry + 0: frame list; 16-byte frame records ; 0x44d19d-0x44d1aa
i32 width = sx16(i16[frame_record + 0x4])                        ; 0x44d1ac
i32 height = sx16(i16[frame_record + 0x6])                           ; 0x44d1b0-0x44d1b4
if u32[frame_record + 0x8] != 0     # the frame's pixels are loaded ; 0x44d1b7-0x44d1bb
    ptr pixels = u32[frame_record + 0x8]                             ; 0x44d1bd-0x44d1c3
else
    PointerPictureRemove 0x430a1d()     # the picture on the pointer may keep its pixels in the same shared buffer (0x430a9c) ; 0x44d1c5
    FileBytesAtOffsetRead 0x4406c7(0x499e44, 0x4e11a8, u32[frame_record + 0xc], lower32(width * height))     # 'SPRITELG.DAT' into the shared picture buffer at the frame's file offset; signed product, lower 32 bits; the result is not tested ; 0x44d1ca-0x44d1dd
    pixels = 0x4e11a8     # shared picture buffer               ; 0x44d1e2
end
u32 text_control = GetDlgItem 0x465a61(dialog, 8)     # the message text ; 0x44d1e9-0x44d1f1
GetWindowRect 0x465a91(GetDlgItem 0x465a61(dialog, 0x2b), address of rectangle)     # frame control 43 around the text, screen coordinates ; 0x44d1f3-0x44d200
MapWindowPoints 0x465953(0, dialog, address of rectangle, 2)     # into the dialog's client coordinates ; 0x44d205-0x44d20e
MoveWindow 0x46592f(text_control, i32[address of rectangle + 0] + width + 0xc, i32[address of rectangle + 4] + 2, (i32[address of rectangle + 8] - i32[address of rectangle + 0]) - (width + 0x10), (i32[address of rectangle + 12] - i32[address of rectangle + 4]) - 4, 1)     # the text moves right of the picture, inside the frame; repainted ; 0x44d213-0x44d23c
u32 picture_window = CreateWindowExA 0x4659d1(0, 0x499e51, 0x499e50, 0x50000000, i32[address of rectangle + 0] + 4, i32[address of rectangle + 4] + 4, width, height, dialog, 0x138b, u32[0x4dd8bc], 0)     # class 'XenoWinG', empty title (the zero that ends 'SPRITELG.DAT'), child and visible, control id 5003, program handle ; 0x44d241-0x44d277
if picture_window != 0                                           ; 0x44d279-0x44d27b
    u32 surface = GetWindowLongA 0x465935(picture_window, 0xc)     # the window's off-screen surface number ; 0x44d27d-0x44d280
    if surface != 0                                              ; 0x44d285-0x44d287
        ScreenSurfaceSelectAsCurrent 0x439f66(surface)           ; 0x44d289-0x44d28a
        BoxFillByModeInClipBox 0x43a565(0, 0, width, height, 0xb, 1)     # filled with palette index 11 ; 0x44d28f-0x44d29b
        ScreenPictureCopyInClipped 0x43a60f(pixels, 0, 0, width, height, width, 0)     # mode 0: pixel 0 transparent, so index 11 shows through ; 0x44d2a0-0x44d2ae
        ScreenSurfaceSelectAsCurrent 0x439f66(1)     # back to the screen surface ; 0x44d2b3-0x44d2b5
        InvalidateRect 0x465929(picture_window, 0, 0)            ; 0x44d2ba-0x44d2bf
    end
end
return picture_window     # 0 when the window could not be made ; 0x44d2c4
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc   ; 0x44d2c6-0x44d2cc
```
