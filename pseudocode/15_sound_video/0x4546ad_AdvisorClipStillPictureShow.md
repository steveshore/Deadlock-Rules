# 0x4546ad AdvisorClipStillPictureShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4546ad |
| Name | AdvisorClipStillPictureShow |
| Range | 0x4546ad-0x454851 420 sha256:2b2d24a28921d7fbbb35868422cf583b66cb258ede8cfde42a1bd2a14c67566b |
| System | 15 |
| File | 15_sound_video/0x4546ad_AdvisorClipStillPictureShow.md |
| Status | written |
| Build order | 6 |
| Tracker | 1873 |
| Rules | Assets: Videos + .276379 |
| Arguments | stdcall ret 0x14; dialog:u32@[ebp+8] parent dialog window; x:i32@[ebp+0xc] left edge in the dialog's client area; y:i32@[ebp+0x10] top edge; index:u32@[ebp+0x14] speaker 0 to 8 (mode 0) or race 0 to 6 (mode 1); mode:u32@[ebp+0x18] 0 advisor still, not 0 race still of Select Your Race |
| Returns | none |
| Reads | 0x4a7618:u32 still window of slots 0 to 3 (4 entries, 0 when none); 0x4a7628:u32 dialog that owns each slot's window (4 entries); 0x48423c advisor still frame records, 16 bytes each by speaker (the address is used as a number; record + 4 i16 width, + 6 i16 height, + 0xc u32 file offset in SPRITELG.DAT); 0x484c6c race still frame records of Select Your Race, 16 bytes each by race (the address is used as a number; same fields); 0x4afaf0 advisor still colors, 64 entries of 4 bytes (the copy source; the address is passed); 0x4dd8bc:u32 program handle; 0x4a770d text 'XenoWinG' (window class); 0x4a763e empty text (the closing zero of '%s.SMK' at 0x4a7638; window title); 0x4a7716 text 'SPRITELG.DAT' |
| Writes | 0x4a7618:u32 still window of the slot (set to 0 when its window is gone, set to the new window); 0x4a7628:u32 dialog of the slot (set to 0 or to the dialog); 0x4afd30 live palette entries 80 to 143 (0x4afbf0 + 4 x 80, 256 bytes written by memcpy 0x45f2dc; the address is passed); 0x4e11a8 shared buffer, here the picture bytes read by 0x4406c7 in mode 1 (the address is passed) |
| Random | none |
| Calls | 0x465935; 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate; 0x4659d1; 0x46592f; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43b39b PaintingDrawCenteredFromFile; 0x430a1d PointerPictureRemove; 0x4406c7 FileBytesAtOffsetRead; 0x43a60f ScreenPictureCopyInClipped; 0x43a1b8 BoxOutlineDrawInClipBox; 0x465929 |
| Called by | 0x454851 AdvisorClipPlayInDialog; 0x45ac91 ResearchDialogInitialize; 0x45b95f RaceDialogSelectedRaceShow |
| Data | sprite_groups.json#lists_without_group_entry; palette.csv |
| Tests |  |

## What it does

Copies the 64 advisor still colors into live palette entries 80 to 143 and refreshes the palette, then finds the still window of this dialog among four slots (or the first empty slot, making a 'XenoWinG' child window, control id 0x1c7, at x, y the size of the frame) and draws into it either the speaker's 148 x 148 advisor still centered (mode 0) or the race still of Select Your Race at 0, 0 with a sunken bevel outline (mode 1). When all four slots hold other dialogs' windows, or the window cannot be made, nothing is drawn.

## How it is used

0x454851 calls it with mode 0 when the advisor clip does not play; the tutorial research dialog (0x45ad60) with mode 0 and the local player's race; Select Your Race (0x45b9ce) with mode 1, the race 0x4af1b0 and x, y 10, 10.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x4546ad-0x4546b2
u32 index = argument 4     # speaker 0 to 8 (mode 0) or race 0 to 6 (mode 1) ; 0x4546b3
ptr still_windows = 0x4a7618     # u32[0x4a7618 + 4 x slot]: still window of slots 0 to 3, 0 when none ; 0x4546b6
// drop every slot whose window no longer answers with the still window's control id 0x1c7
i32 slot = 0                                                     ; 0x4546bb
while slot < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4546e3-0x4546e6
    if u32[still_windows + slot * 4] != 0                         ; 0x4546bd-0x4546c1
        if GetWindowLongA 0x465935(u32[still_windows + slot * 4], -12) != 0x1c7     # GWL_ID; a destroyed window gives 0 ; 0x4546c3-0x4546d2
            u32[still_windows + slot * 4] = 0                     ; 0x4546d4-0x4546d6
            u32[0x4a7628 + slot * 4] = 0     # 0x4a7628 dialog that owns the slot's window ; 0x4546d9-0x4546db
        end
    end
    slot = slot + 1                                              ; 0x4546e2
end
if argument 5 != 0     # mode 1: the race still of Select Your Race ; 0x4546e8-0x4546ec
    ptr record = index * 16 + 0x484c6c     # race still frame records, 16 bytes each (shift wraps) ; 0x4546ee-0x4546f7
else
    ptr record = index * 16 + 0x48423c     # advisor still frame records, 16 bytes each (shift wraps) ; 0x4546f9-0x4546fc
end
call 0x45f2dc(0x4afd30, 0x4afaf0, 0x100)     # C runtime copy: the 64 advisor still colors to live palette entries 80 to 143 ; 0x454702-0x454716
PaletteRebuildAndMainWindowInvalidate 0x439bc0()     # palette refresh, then repaint the main window ; 0x454719
// find the slot of this dialog
slot = 0                                                         ; 0x45471e
while slot < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x454733-0x454736
    if u32[still_windows + slot * 4] != 0 and u32[0x4a7628 + slot * 4] == argument 1, go to found     # argument 1 dialog ; 0x454720-0x454730
    slot = slot + 1                                              ; 0x454732
end
found: if slot == 4     # this dialog has no slot: take the first empty one ; 0x454738-0x45473b
    slot = 0                                                     ; 0x45473d
    while slot < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x454746-0x454749
        if u32[still_windows + slot * 4] == 0, go to chosen      ; 0x45473f-0x454743
        slot = slot + 1                                          ; 0x454745
    end
end
chosen: if slot >= 4 (signed), go to done     # all four slots hold other dialogs' windows: nothing is drawn ; 0x45474b-0x45474e
if u32[still_windows + slot * 4] == 0                             ; 0x454754-0x454758
    u32[still_windows + slot * 4] = CreateWindowExA 0x4659d1(0, 0x4a770d "XenoWinG", 0x4a763e "" (the closing zero of '%s.SMK'), 0x50000000 child and visible, argument 2 x, argument 3 y, sx16(i16[record + 4]) width, sx16(i16[record + 6]) height, argument 1 dialog, 0x1c7 control id, u32[0x4dd8bc] program handle, 0) ; 0x45475a-0x454790
end
if u32[still_windows + slot * 4] == 0, go to done     # the window could not be made ; 0x454793-0x454797
u32[0x4a7628 + slot * 4] = argument 1     # the slot now belongs to this dialog ; 0x45479d-0x4547a0
MoveWindow 0x46592f(u32[still_windows + slot * 4], argument 2, argument 3, sx16(i16[record + 4]), sx16(i16[record + 6]), 0)     # x, y, width, height; not repainted ; 0x4547a7-0x4547bc
ScreenSurfaceSelectAsCurrent 0x439f66(GetWindowLongA 0x465935(u32[still_windows + slot * 4], 0xc))     # select the window's own drawing surface (window long + 0xc) ; 0x4547c1-0x4547cc
if argument 5 == 0                                                ; 0x4547d1-0x4547d5
    PaintingDrawCenteredFromFile 0x43b39b(record)     # read the frame from SPRITELG.DAT and draw it centered in 148 x 148 ; 0x4547d7-0x4547dd
else
    PointerPictureRemove 0x430a1d()     # clear the mouse pointer picture ; 0x4547df
    i32 width = sx16(i16[record + 4])                             ; 0x4547e4
    i32 height = sx16(i16[record + 6])                            ; 0x4547e8
    i32 size = width * height     # signed, lower 32 bits kept    ; 0x4547ec
    FileBytesAtOffsetRead 0x4406c7(0x4a7716 "SPRITELG.DAT", 0x4e11a8, u32[record + 0xc], size)     # read width x height bytes at the frame's file offset into the shared buffer 0x4e11a8 ; 0x4547ee-0x4547fc
    ScreenPictureCopyInClipped 0x43a60f(0x4e11a8, 0, 0, sx16(i16[record + 4]), sx16(i16[record + 6]), sx16(i16[record + 4]), 0)     # copy at 0, 0: width, height, row length; mode 0 leaves pixel 0 out ; 0x454801-0x45481b
    BoxOutlineDrawInClipBox 0x43a1b8(0, 0, sx16(i16[record + 4]), sx16(i16[record + 6]), 1, 2)     # rectangle outline round the whole picture: mode 2 bevel, flag 1 sunken ; 0x454820-0x454832
end
InvalidateRect 0x465929(u32[still_windows + slot * 4], 0, 0)     # the whole window, background not erased ; 0x454837-0x45483e
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # back to drawing surface 1 ; 0x454843-0x454845
done: frame pop edi, esi, ebx; pop ebp; ret 0x14                 ; 0x45484a-0x45484e
```
