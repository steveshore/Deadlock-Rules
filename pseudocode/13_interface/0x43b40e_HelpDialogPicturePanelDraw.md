# 0x43b40e HelpDialogPicturePanelDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b40e |
| Name | HelpDialogPicturePanelDraw |
| Range | 0x43b40e-0x43b4d7 201 sha256:388cfe80ed2cb2979c64c1214008406f7eccdc8f03d4cd1180e5f7b39fc31e9b |
| System | 13 |
| File | 13_interface/0x43b40e_HelpDialogPicturePanelDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1271 |
| Rules | UI U6.2 |
| Arguments | stdcall ret 8; entry:ptr@[ebp+8] (help entry record, 28 bytes); index:i32@[ebp+0xc] (row of the selected child; 0 for an entry without children) |
| Returns | none |
| Reads | 0x4dcec0:ptr picture panel window (0 when none); the panel's window data + 12 (surface number, 0 when none); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; entry + 0x8 (ptr picture, a frame record, 0 for none), + 0xe (ptr children, 28-byte records), + 0x12 (ptr parent); child + 0x8 (ptr picture); parent + 0x8 (ptr picture); 0x488efc:frame record of the ground decal, group 101 frame 0 (the address is passed only) |
| Writes | the panel's surface pixels; 0x4e11a8 shared picture buffer and the pointer picture record 0x4d1e20 through 0x43b39b; the current surface (1 at the end) |
| Random | none |
| Calls | 0x465935; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a565 BoxFillByModeInClipBox; 0x43b39b PaintingDrawCenteredFromFile; 0x43a1b8 BoxOutlineDrawInClipBox; 0x465929 |
| Called by | 0x43b4d7 HelpDialogEntryShow; 0x43b7cf HelpDialogCommand |
| Data | strings.json#tables.help_tree; sprite_groups.json#frame_record |
| Tests |  |

## What it does

Draws the 148 x 148 picture panel of Deadlock Help: black, then the entry's picture (its parent's when the entry has no children), then, when the indexed child (the entry itself when it has no children) has a picture, the ground decal and that picture over it, and a sunken bevel round the panel. Nothing is done without a panel window or its surface.

## How it is used

The index is 0 when an entry is shown, the entry's place when Overview shows its parent (0x43b948), or the row just selected in the list (0x43b8d1-0x43b8ec).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x43b40e-0x43b412
i32 index = argument 2                                       ; 0x43b413
ptr entry = argument 1     # help entry record, 28 bytes: + 8 picture (frame record, 0 for none), + 0xe children, + 0x12 parent ; 0x43b416
if u32[0x4dcec0] != 0     # 0x4dcec0 picture panel window    ; 0x43b419-0x43b420
    i32 surface = GetWindowLongA 0x465935(u32[0x4dcec0], 12)     # window data + 12: the number of the panel's off-screen surface ; 0x43b426-0x43b42e
    if surface != 0                                          ; 0x43b433-0x43b435
        ScreenSurfaceSelectAsCurrent 0x439f66(surface)       ; 0x43b43b-0x43b43c
        BoxFillByModeInClipBox 0x43a565(0, 0, i32[0x4d2d74], i32[0x4d2d78], 0, 1)     # 0x4d2d74 current surface width, 0x4d2d78 height; palette index 0, mode 1 plain fill ; 0x43b441-0x43b455
        if u32[entry + 0xe] != 0     # the entry has children ; 0x43b45a-0x43b45e
            ptr background_picture = u32[entry + 8]          ; 0x43b460
            ptr front_picture = u32[u32[entry + 0xe] + index * 28 + 8]     # the picture of the child at that index; then past the else branch ; 0x43b463-0x43b471
        else
            background_picture = u32[u32[entry + 0x12] + 8]     # the parent's picture ; 0x43b473-0x43b476
            front_picture = u32[entry + index * 28 + 8]     # the entry itself for index 0, else the record that many places after it ; 0x43b479-0x43b480
        end
        if background_picture != 0, PaintingDrawCenteredFromFile 0x43b39b(background_picture) ; 0x43b484-0x43b489
        if front_picture != 0                                ; 0x43b48e-0x43b490
            PaintingDrawCenteredFromFile 0x43b39b(0x488efc)     # the ground decal, group 101 frame 0 (65 x 34) ; 0x43b492-0x43b497
            PaintingDrawCenteredFromFile 0x43b39b(front_picture) ; 0x43b49c-0x43b49d
        end
        BoxOutlineDrawInClipBox 0x43a1b8(0, 0, i32[0x4d2d74], i32[0x4d2d78], 1, 2)     # flag 1 sunken, mode 2 bevel: round the whole surface ; 0x43b4a2-0x43b4b6
        InvalidateRect 0x465929(u32[0x4dcec0], 0, 0)     # the whole panel, no erase ; 0x43b4bb-0x43b4c5
        ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1 current again ; 0x43b4ca-0x43b4cc
    end
end
frame pop esi; pop ebx; pop ebp; ret 8                       ; 0x43b4d1-0x43b4d4
```
