# 0x430a66 PointerPictureAttach
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430a66 |
| Name | PointerPictureAttach |
| Range | 0x430a66-0x430b22 188 sha256:5f46c09e0692fe9be57835e61ca3484c722f2c8e2c41c9ba0578fd4f4e4b5ee2 |
| System | 13 |
| File | 13_interface/0x430a66_PointerPictureAttach.md |
| Status | written |
| Build order | 5 |
| Tracker | 1044 |
| Rules | Formulas 36 |
| Arguments | stdcall ret 0x20; window:u32@[ebp+8] (window the picture is drawn in; every caller passes the map picture window 0x4dd8cc); picture:ptr@[ebp+0xc] (the sprite frame's pixels, frame +8); x:i32@[ebp+0x10] (pointer x in that window); y:i32@[ebp+0x14] (pointer y); width:i32@[ebp+0x18] (frame +4); height:i32@[ebp+0x1c] (frame +6); anchor:u32@[ebp+0x20] (0 picture centered on the point, 1 bottom 25 pixels below it, 2 bottom 50 pixels below it); drop_routine:ptr@[ebp+0x24] (routine run with the point when the picture is dropped, 0x430a38) |
| Returns | i32@eax 1 when the picture is on the pointer; 0 when it is refused (width or height 0, or width x height 50,000 or more, signed) |
| Reads | 0x4d1e38:i32 pointer picture record +0x18 height (read back for anchors 1 and 2) |
| Writes | 0x4d1e20:ptr pointer picture record +0 save-under buffer (set to the address of the shared frame buffer 0x4e11a8); 0x4d1e24:u32 record +4 saved flag (0); 0x4d1e28:ptr record +8 picture; 0x4d1e2c:i32 record +0xc left; 0x4d1e30:i32 record +0x10 top; 0x4d1e34:i32 record +0x14 width; 0x4d1e38:i32 record +0x18 height; 0x4d1e3c:u32 record +0x1c anchor; 0x4d1e40:u32 record +0x20 window; 0x4d1e44:ptr record +0x24 drop routine (the whole 40-byte record 0x4d1e20-0x4d1e48 is first cleared by 0x430a1d) |
| Random | none |
| Calls | 0x45417a MovieAndAdvisorClipWindowsClose; 0x430a1d PointerPictureRemove |
| Called by | 0x433abe DemolishPointerPictureAttach; 0x433e99 SettlementViewPointerLeftButtonDown; 0x434bed WorldMapViewPointerLeftButtonDown; 0x436018 BuildingChosenPointerPictureAttach |
| Data | none |
| Tests |  |

## What it does

Puts a picture on the mouse pointer (UI U3.3): it closes any movie or still and the advisor clip window, drops any picture already on the pointer without its drop routine, refuses a picture with a zero side or of 50,000 pixels or more, and otherwise fills the pointer picture record with the picture, its size, the window, the anchor and the drop routine, the left edge at x minus half the width and the top edge by anchor (y minus half the height, y minus height plus 25, or y minus height plus 50; halves round toward zero). It draws nothing itself: the picture shows at the next redraw in place (0x430962) or pointer move (0x430992).

## How it is used

Every pick-up of the map uses it, all in the map picture window: the Demolish button 0x433abe (demolish image 0x479530, anchor 0, drop 0x4339cd, then redrawn at once by 0x430962), the settlement-view press 0x433e99 (colonists, anchor 0, drop 0x433b44), the world-view press 0x434bed (three sites: drops 0x434649, 0x434904 and the unit drop 0x434387, anchor 0, then the map is redrawn by 0x425168) and the chosen building of Select Building 0x436018 (the building's picture, anchor 1 for a one-square building and 2 for a larger one, from building table +9; drop 0x435e0a).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x430a66-0x430a6b
i32 height = argument 6     # picture height in pixels      ; 0x430a6c
i32 width = argument 5      # picture width in pixels       ; 0x430a6f
ptr record = 0x4d1e20       # the pointer picture record (40 bytes) ; 0x430a72
MovieAndAdvisorClipWindowsClose 0x45417a()     # any movie or still and the advisor clip window close first ; 0x430a77
PointerPictureRemove 0x430a1d()     # a picture already on the pointer is dropped without its drop routine; the record is cleared ; 0x430a7c
if width == 0, return 0     # refused                       ; 0x430a81-0x430a83, 0x430b19
if height == 0, return 0    # refused                       ; 0x430a89-0x430a8b, 0x430b19
i32 pixels = lower32(width * height)     # signed 64-bit product, lower half kept ; 0x430a91-0x430a93
if pixels >= 50000 (signed), return 0     # refused; a negative product passes ; 0x430a95-0x430a9a, 0x430b19
ptr[record + 0x0] = 0x4e11a8     # save-under buffer: the shared frame buffer ; 0x430a9c
ptr picture = argument 2                                     ; 0x430aa2
ptr[record + 0x8] = picture                                  ; 0x430aa5
i32[record + 0x14] = width                                   ; 0x430aa8
i32[record + 0x18] = height                                  ; 0x430aab
u32 window = argument 1                                      ; 0x430aae
u32[record + 0x20] = window                                  ; 0x430ab1
u32 saved = 0                                                ; 0x430ab4
u32[record + 0x4] = saved     # nothing saved under the picture yet ; 0x430ab6
ptr drop_routine = argument 8                                ; 0x430ab9
ptr[record + 0x24] = drop_routine                            ; 0x430abc
u32 anchor = argument 7                                      ; 0x430abf
u32[record + 0x1c] = anchor                                  ; 0x430ac2
i32 half_width = width / 2     # sar, then 1 added back for a negative odd width: rounds toward zero ; 0x430ac5-0x430ac9
i32 left = argument 3 - half_width     # x of the point     ; 0x430acc-0x430acf
i32[record + 0xc] = left                                     ; 0x430ad1
u32 anchor_test = argument 7 - 1                             ; 0x430ad4-0x430ad7
if anchor == 0     # sub 1 borrows                           ; 0x430ada
    i32 half_height = height / 2     # rounds toward zero, as half_width ; 0x430ae3-0x430ae7
    i32 top = argument 4 - half_height     # y of the point ; 0x430aea-0x430aed
    i32[record + 0x10] = top                                 ; 0x430aef
    go to accepted                                           ; 0x430af2
end
if anchor == 1                                               ; 0x430adc
    i32 raised = i32[record + 0x18] + -25     # height less 25 ; 0x430af4-0x430af7
    i32 top_1 = argument 4 - raised                          ; 0x430afa-0x430afd
    i32[record + 0x10] = top_1                               ; 0x430aff
    go to accepted                                           ; 0x430b02
end
anchor_test = anchor_test - 1                                ; 0x430ade
if anchor_test != 0, go to accepted     # any anchor above 2 (no caller passes one) leaves the top at 0, from the clearing above ; 0x430adf, 0x430ae1
i32 raised_2 = i32[record + 0x18] + -50     # anchor 2: height less 50 ; 0x430b04-0x430b07
i32 top_2 = argument 4 - raised_2                            ; 0x430b0a-0x430b0d
i32[record + 0x10] = top_2                                   ; 0x430b0f
accepted: return 1     # the picture is on the pointer; nothing is drawn here ; 0x430b12-0x430b17
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x20 ; 0x430b1b-0x430b1f
```
