# 0x44bf9e ToolbarLayoutAndDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44bf9e |
| Name | ToolbarLayoutAndDraw |
| Range | 0x44bf9e-0x44c16c 462 sha256:67dc45526319995734fc113d687aa5c51e7a8b8f0653d9df572ba8acb23b0ec9 |
| System | 13 |
| File | 13_interface/0x44bf9e_ToolbarLayoutAndDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1669 |
| Rules | UI U2.3 + F37.12 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x577f8c:i32 toolbar height; 0x4dd8c8:u32 toolbar window handle; 0x4df1a8:background picture, 128 x 64 (the address is passed only); 0x577f90:toolbar client rectangle (left and top 0, right 0x577f98 and bottom 0x577f9c the client width and height; the address is passed only); 0x4dd8ec:u32 screen width; 0x4816d4:ptr current toolbar list (48-byte records); 0x484310:i16 group 3 frame 0 width (the 32 x 32 grid hatch tile); 0x484314:ptr group 3 frame 0 picture (the disabled-button overlay); 0x4816dc:u32 toolbar countdown seconds left; toolbar record + 0x6 (u16 button id), + 0x8 (i16 kind: 1 gap, 2 readout, 3 button, 0 ends the list), + 0xc (u16 flags: 1 pressed, 0x4000 disabled), + 0xe (i16 width in units), + 0x18 (ptr icon picture), + 0x1c (readout text, passed) |
| Writes | toolbar record + 0x10 (i16 left), + 0x12 (i16 top, 2), + 0x14 (i16 width; a gap a third of it), + 0x16 (i16 height, toolbar height - 6) of every record of the current list; the toolbar's picture (through the drawing callees); the current surface (0x439f66: the toolbar's surface, then surface 1) |
| Random | none |
| Calls | 0x465935; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43b0c1 BoxFillWithTiledPicture; 0x439fda PanelFrameDrawInClipBox; 0x44bde4 BoxOutlineWithCutCornersDraw; 0x43a1b8 BoxOutlineDrawInClipBox; 0x43a60f ScreenPictureCopyInClipped; 0x44be48 ToolbarCountdownDigitsDraw; 0x44bcce BoxSunkenEdgeWithCutCornersDraw; 0x44fb7e TextDrawCenteredInBox; 0x465929; 0x465a13 |
| Called by | 0x4362ca AllPlayersOrdersGive; 0x44c16c ToolbarCountdownSecondsSet; 0x44c180 ToolbarListPick; 0x44c1ef ToolbarReadoutTextSetByIdentifier; 0x44c23b; 0x44c31c ToolbarWindowSizeChanged; 0x44c375 ToolbarPointerLeftButtonDown; 0x44c48b ToolbarPointerLeftButtonUp; 0x44c564 ToolbarPointerMove; 0x44c7a0 ToolbarButtonsEnableOnlyByIdentifier; 0x44c7df ToolbarAllListsButtonsEnable; 0x44c867 ToolbarBattleButtonsDisableByIdentifier |
| Data | sprite_groups.json |
| Tests |  |

## What it does

Lays out the current toolbar list and draws the toolbar into its picture: it tiles the background, draws the raised band, then for each record from x = 8 sets its click rectangle (x, 2, units x (H - 10) + 4, H - 6; a gap's width a third of that, signed division rounding toward zero) and draws a readout (sunken box and text at y = 8, H - 16 high) or a button (outline at y = 3, face by flag 1, icon and disabled overlay at x + 2, y = 5, countdown digits on id 23), each item starting width - 1 after the last. Then it selects surface 1 again and repaints the toolbar window; with no toolbar window or surface it does nothing, not even the layout.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x44bf9e-0x44bfa4
i32 x = 8     # the first item's left edge                       ; 0x44bfa5
i32 item_height = i32[0x577f8c] toolbar_height - 6               ; 0x44bfaa-0x44bfb2
if u32[0x4dd8c8] toolbar_window == 0, return     # no toolbar window: no layout and no drawing ; 0x44bfb5-0x44bfbc
u32 surface = GetWindowLongA 0x465935(u32[0x4dd8c8], 12)     # window long 12: the surface slot of the toolbar's picture ; 0x44bfc2-0x44bfcf
if surface == 0, return                                          ; 0x44bfd1-0x44bfd3
ScreenSurfaceSelectAsCurrent 0x439f66(surface)                   ; 0x44bfd9-0x44bfda
BoxFillWithTiledPicture 0x43b0c1(0x4df1a8 background_picture, 0x577f90 toolbar_client_rectangle, 128, 64) ; 0x44bfdf-0x44bff0
PanelFrameDrawInClipBox 0x439fda(0, 0, u32[0x4dd8ec] screen_width, u32[0x577f8c], 1)     # inside 1: the raised band ; 0x44bff5-0x44c007
ptr item = u32[0x4816d4] current_toolbar_list     # then the jump to the loop test ; 0x44c00c-0x44c012
while item != 0 and u16[item + 0x8] != 0     # kind 0 ends the list ; 0x44c136-0x44c13f
    i32 width = sx16(i16[item + 0xe]) * (i32[0x577f8c] - 10) + 4     # units x (H - 10) + 4; imul signed, lower 32 bits kept ; 0x44c017-0x44c026
    u16[item + 0x10] = trunc16(x)     # the stored rectangle (for clicks): left ; 0x44c029
    u16[item + 0x12] = 2     # top                                ; 0x44c02d
    u16[item + 0x14] = trunc16(width)     # width                 ; 0x44c033
    u16[item + 0x16] = trunc16(item_height)     # height H - 6    ; 0x44c037-0x44c03b
    i32 kind = sx16(i16[item + 0x8])                             ; 0x44c03f
    if kind - 1 borrows (unsigned: kind is 0)     # never true: the loop runs only while the kind is not 0 ; 0x44c043-0x44c046
        # nothing drawn
    else if kind == 1     # a gap                                 ; 0x44c04c
        width = width / 3     # cdq; idiv: signed, rounds toward zero; the quotient is kept ; 0x44c120-0x44c12a
        u16[item + 0x14] = trunc16(width)     # a gap stores a third of the width ; 0x44c12c
    else if kind - 2 == 0     # a readout                         ; 0x44c052-0x44c053
        BoxSunkenEdgeWithCutCornersDraw 0x44bcce(x, 8, width, item_height - 10)     # H - 16 high ; 0x44c0f5-0x44c100
        TextDrawCenteredInBox 0x44fb7e(x, 8, width, item_height - 10, item + 0x1c, 0xff)     # the readout text in palette 255; then the jump to the step ; 0x44c105-0x44c11e
    else if kind - 3 == 0     # a button                          ; 0x44c059-0x44c05a
        BoxOutlineWithCutCornersDraw 0x44bde4(x, 3, width, item_height)     # palette 0, corner pixels left out ; 0x44c060-0x44c067
        BoxOutlineDrawInClipBox 0x43a1b8(x + 1, 4, width - 2, item_height - 2, u16[item + 0xc] & 1, 2)     # mode 2 bevel, raised or pressed by flag 1 ; 0x44c06c-0x44c087
        if u32[item + 0x18] != 0     # the icon picture            ; 0x44c08c-0x44c090
            ScreenPictureCopyInClipped 0x43a60f(u32[item + 0x18], x + 2, 5, width - 4, item_height - 4, width - 4, 1)     # opaque; the picture's row length is taken as width - 4 ; 0x44c092-0x44c0ac
        end
        if u8[item + 0xd] & 0x40 != 0     # flag 0x4000: disabled ; 0x44c0b1-0x44c0b5
            ScreenPictureCopyInClipped 0x43a60f(u32[0x484314] hatch_picture, x + 2, 5, width - 4, item_height - 4, sx16(i16[0x484310]) hatch_width, 0)     # the 32 x 32 hatch tile, pixel 0 transparent ; 0x44c0b7-0x44c0d8
        end
        if u16[item + 0x6] == 23 and u32[0x4816dc] countdown_seconds_left != 0     # id 23 while a turn countdown runs ; 0x44c0dd-0x44c0eb
            ToolbarCountdownDigitsDraw 0x44be48(item)     # then the jump to the step ; 0x44c0ed-0x44c0f3
        end
    end
    x = x + (width - 1)     # the next item starts width - 1 further: items overlap by one pixel ; 0x44c130-0x44c131
    item = item + 0x30     # the next 48-byte record              ; 0x44c133
end
ScreenSurfaceSelectAsCurrent 0x439f66(1)                         ; 0x44c145-0x44c147
InvalidateRect 0x465929(u32[0x4dd8c8], 0, 0)     # the whole window, background not erased ; 0x44c14c-0x44c156
UpdateWindow 0x465a13(u32[0x4dd8c8])                             ; 0x44c15b-0x44c161
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret           ; 0x44c166-0x44c16b
```
