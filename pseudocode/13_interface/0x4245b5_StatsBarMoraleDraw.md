# 0x4245b5 StatsBarMoraleDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4245b5 |
| Name | StatsBarMoraleDraw |
| Range | 0x4245b5-0x4247b3 510 sha256:6c6340d0858dc23f7d07162303bb98eb2b884b29147fca21223416d3ba949bc9 |
| System | 13 |
| File | 13_interface/0x4245b5_StatsBarMoraleDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 812 |
| Rules | UI U2.4 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47faf0:u32 View Stats Bar setting (not 0: nothing is done; 1 hidden, 2 battle replay); 0x47fa78:ptr local player record; player +0x0:i8 number; player +0x2:i8 race; 0x479470:ptr sprite group table, 12-byte entries, +0 the group's frame list (UI U10.1); frame record +0x4:i16 width, +0x6:i16 height, +0x8:ptr loaded picture; 0x477f1c:i32 Morale part left; 0x477f20:i32 Morale part top; 0x477f24:i32 Morale part width; 0x477f28:i32 Morale part height (stats-bar part 2, record 0x477ed4 + 2 x 32, rectangle at + 8); 0x47808c-0x47809c: 16 bytes, all 0, copied into the local rectangle and then overwritten; 0x4df1a8:background picture, 128 x 64 (the address is passed only); 0x48369c:frame record 1 of sprite group 4, the part's icon (the address is passed only); 0x4dd8cc:u32 map-area window handle (class XenoBackground) |
| Writes | none (its locals; the pixels of the current surface, and the clip box through 0x439eda) |
| Random | none |
| Calls | 0x439eda ClipBoxSetInsideSurface; 0x43b0c1 BoxFillWithTiledPicture; 0x42426d StatsBarIconReadAndDrawCentered; 0x42455c PlayerHappyAndUnhappyColonistIconsTotal; 0x44f95f TextVerticalCenteringOffset; 0x461e8c; 0x44faf7 TextDraw; 0x43a60f ScreenPictureCopyInClipped; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x4252f4 StatsBarMoraleRedraw; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Data | sprite_groups.json#groups; strings.json#tables.code_literals |
| Tests |  |

## What it does

Draws the stats bar's Morale part unless the stats bar is off: the tiled background, the part's icon, the local player's happy colonist icon with 'x n' in color 0xff and, when there are unhappy colonists, their icon 60 pixels further right with 'x n' in color 0xda. Then it marks the part of the map-area window for repainting and repaints the movie window (0x4543dc).

## How it is used

It draws on the surface that is current; it does not select surface 1 itself.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x278; push ebx; push esi; push edi     # locals: rectangle (16 bytes at [ebp-0x278]), icon_pixels (576 bytes at [ebp-0x268]), text (16 bytes at [ebp-0x28]), unhappy_count ([ebp-8]), happy_count ([ebp-4]) ; 0x4245b5-0x4245c0
if u32[0x47faf0] != 0, return     # View Stats Bar off (1 hidden, 2 battle replay): jumps to the frame exit ; 0x4245c1-0x4245c8
i32 race = sx8(i8[u32[0x47fa78] + 0x2])     # local player's race ; 0x4245ce-0x4245d3
ptr frames = u32[0x479470 + (86 + race) * 12]     # frame list of sprite group 86 + race, the race's colonist icons; frame records of 16 bytes ; 0x4245d7-0x4245dd
i32 left = i32[0x477f1c]     # Morale part rectangle (stats-bar part 2 record 0x477ed4 + 2 x 32, + 8): left ; 0x4245e4
i32 top = i32[0x477f20]                                      ; 0x4245ea-0x4245ef
i32 width = i32[0x477f24]                                    ; 0x4245f2-0x4245f7
i32 height = i32[0x477f28]                                   ; 0x4245fa
copy 16 bytes from 0x47808c to rectangle     # rep movsd of 4 32-bit values, all 0; every field is overwritten next; esi and edi are saved round the copy ; 0x424600-0x424615
i32[rectangle + 0] = left                                    ; 0x424616
i32[rectangle + 4] = top                                     ; 0x42461c-0x42461f
i32[rectangle + 8] = left + width     # right                ; 0x424625-0x42462a
i32[rectangle + 0xc] = top + height     # bottom             ; 0x424630-0x424635
ClipBoxSetInsideSurface 0x439eda(left, top, width, height)   ; 0x42463b-0x424643
BoxFillWithTiledPicture 0x43b0c1(0x4df1a8, rectangle, 128, 64)     # background picture ; 0x424648-0x42465b
StatsBarIconReadAndDrawCentered 0x42426d(left, top, 24, height, 0x48369c, icon_pixels)     # the part's icon: frame 1 (22 x 22) of sprite group 4 ; 0x424660-0x424673
i32 x = left + 32                                            ; 0x424678
PlayerHappyAndUnhappyColonistIconsTotal 0x42455c(sx8(i8[u32[0x47fa78] + 0x0]), address of happy_count, address of unhappy_count)     # local player's number ; 0x42467b-0x42468c
i32 text_top = TextVerticalCenteringOffset 0x44f95f(height, text) + top     # text is measured before anything is written to it: the height comes from whatever bytes the stack holds there (no height when the first byte is 0, else one line plus one for each newline before the first 0 byte) ; 0x424691-0x42469e
call 0x461e8c(text, 0x478156 "x %d", happy_count)     # C runtime sprintf; cdecl, the caller removes 12 bytes ; 0x4246a0-0x4246b1
TextDraw 0x44faf7(x + sx16(i16[frames + 0x4]) + 8, text_top, text, 0xff)     # 8 pixels right of the happy icon, frame 0 (+ 0x4 width); color 0xff ; 0x4246b4-0x4246c8
i32 happy_icon_top = top + (24 - sx16(i16[frames + 0x6])) / 2     # + 0x6 frame height; signed, rounds toward zero ; 0x4246cd-0x4246e2
if top > happy_icon_top (signed), happy_icon_top = top     # the larger of the two ; 0x4246e5-0x4246f5
ScreenPictureCopyInClipped 0x43a60f(u32[frames + 0x8], x, happy_icon_top, sx16(i16[frames + 0x4]), sx16(i16[frames + 0x6]), sx16(i16[frames + 0x4]), 0)     # frame 0, its loaded picture; mode 0: pixel 0 transparent ; 0x4246f7-0x42470d
if unhappy_count != 0                                        ; 0x424712-0x424716
    x = x + 60                                               ; 0x424718
    ptr unhappy_frame = frames + 0xd0     # frame 13 (13 x 16 bytes) ; 0x42471b
    i32 unhappy_icon_top = top + (12 - sx16(i16[unhappy_frame + 0x6])) / 2     # signed, rounds toward zero ; 0x424721-0x424736
    if top > unhappy_icon_top (signed), unhappy_icon_top = top ; 0x424739-0x424749
    ScreenPictureCopyInClipped 0x43a60f(u32[unhappy_frame + 0x8], x, unhappy_icon_top, sx16(i16[unhappy_frame + 0x4]), sx16(i16[unhappy_frame + 0x6]), sx16(i16[unhappy_frame + 0x4]), 0) ; 0x42474b-0x424761
    call 0x461e8c(text, 0x478156 "x %d", unhappy_count)     # C runtime sprintf; cdecl, the caller removes 12 bytes ; 0x424766-0x424777
    TextDraw 0x44faf7(x + sx16(i16[unhappy_frame + 0x4]) + 8, text_top, text, 0xda)     # the same text_top; color 0xda ; 0x42477a-0x42478e
end
InvalidateRect 0x465929(u32[0x4dd8cc] map_area_window, rectangle, 0)     # no erase ; 0x424793-0x4247a2
MovieWindowInvalidate 0x4543dc()     # repaints the movie window 0x4a75fc when it is open ; 0x4247a7
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret  ; 0x4247ac-0x4247b2
```
