# 0x425940 MapAreaScrollBarHorizontalMessage
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425940 |
| Name | MapAreaScrollBarHorizontalMessage |
| Range | 0x425940-0x425a48 264 sha256:85fe1f8f828cc340c9083a22de4e0ab8fd4257ca6a3b702f6d138776c18919d7 |
| System | 13 |
| File | 13_interface/0x425940_MapAreaScrollBarHorizontalMessage.md |
| Status | written |
| Build order | 11 |
| Tracker | 840 |
| Rules | UI U4.1 |
| Arguments | stdcall ret 4; message_word:u32@[ebp+8] (the WM_HSCROLL wParam: low 16 bits the scroll code, high 16 bits the thumb position; -1 from 0x425a48) |
| Returns | none |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x47faf4:u32 isometric world view switch; 0x47801c:u32 top-down view scroll position, rows (kept on a thumb move); 0x47a710:u32 isometric view origin y (kept on a thumb move); 0x480a7c:u32 settlement view scroll offset down, pixels (kept on a thumb move); 0x4d1e48:i32 isometric view origin x lower limit (minus the world's row count), added to the thumb position; 0x4bf690:u32 page step across; 0x4bf69c:u32 end step across |
| Writes | none (the origin routines 0x435171, 0x435205, 0x435284 and 0x43544b write the origin) |
| Random | none |
| Calls | 0x43544b MapAreaScrollBySteps; 0x435171 WorldMapViewTopDownOriginSet; 0x435205 WorldMapViewIsometricOriginSet; 0x435284 SettlementViewOriginSet; 0x425168 MapAreaRedraw; 0x42521a WorldMapViewSatellitePanelRefresh; 0x4256e1 MapAreaScrollBarThumbsSet |
| Called by | 0x425a48 MapAreaScrollBarsFollowOrigin; 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles a message of the map area's horizontal scroll bar: line left and right move one step (0x43544b direction 0 or 1, 1), page left and right the page step 0x4bf690, left and right edge the end step 0x4bf69c; thumb track and thumb position (4, 5) set the origin's column, isometric x (thumb position + 0x4d1e48) or settlement pixels across to the 16-bit thumb position, keeping the other coordinate (0x435171, 0x435205, 0x435284), then redraw the map and the satellite map (0x425168, 0x42521a). Every code, end scroll (8), codes above 7 and -1 included, ends by setting both thumbs from the origin (0x4256e1).

## How it is used

The map-area window procedure 0x425ebc calls it for WM_HSCROLL (0x114) with wParam, in both of its message switches (busy flags 0x47fa90 clear, 0x425f7d, or set, 0x426031), so scroll bar messages are handled even while busy; 0x425a48 calls it with -1 to set the thumbs only. Draw order: no draw of its own; a line, page or edge code runs one 0x43544b move and a thumb code one 0x425168 redraw, either of which can draw: 0x43544b redraws the map (0x425168) after every move: in the isometric world view 0x432dfc's sound tick 0x44e7fa can make first-generator draws in the music tick 0x44f5a3 (0x44f62f, 0x44f662, 0x44f66f, 0x44f6a8; at most one per sound tick, only when a track ends during the drawing); in the settlement view 0x44ac60 draws for each road traffic mover it adds (speed 0x451ee5, then first way 0x451dea) and then 0x421ac3(1) once per random script entry (0x421d17); the top-down world view draws nothing; 0x42521a and 0x4256e1 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x425940-0x425941
u32 message_word = argument 1     # the WM_HSCROLL wParam: low 16 bits the scroll code, high 16 bits the thumb position ; 0x425943
u32 code = zx16(trunc16(message_word))                            ; 0x425946
if code <= 7 (unsigned)     # 8 (end scroll) and any other code, -1 included (0xffff), go straight to the thumbs ; 0x425949-0x42594c
    switch code     # cases in the order of their code below    ; 0x425952
    # table 0x425959, 32 bytes (jump)
    case 3: MapAreaScrollBySteps 0x43544b(1 right, u32[0x4bf690] page step across)     # page right ; 0x425979-0x425981
        break     # on to the thumbs                             ; 0x425986
    case 1: MapAreaScrollBySteps 0x43544b(1 right, 1)     # line right ; 0x42598b-0x42598f
        break                                                    ; 0x425994
    case 7: MapAreaScrollBySteps 0x43544b(1 right, u32[0x4bf69c] end step across)     # right edge ; 0x425999-0x4259a1
        break                                                    ; 0x4259a6
    case 2: MapAreaScrollBySteps 0x43544b(0 left, u32[0x4bf690] page step across)     # page left ; 0x4259ab-0x4259b3
        break                                                    ; 0x4259b8
    case 0: MapAreaScrollBySteps 0x43544b(0 left, 1)     # line left ; 0x4259bd-0x4259c1
        break                                                    ; 0x4259c6
    case 6: MapAreaScrollBySteps 0x43544b(0 left, u32[0x4bf69c] end step across)     # left edge ; 0x4259c8-0x4259d0
        break                                                    ; 0x4259d5
    case 4, 5: if u32[0x47fa9c] view == 0     # thumb position, thumb track; the world view ; 0x4259d7-0x4259de
            if u32[0x47faf4] isometric world view switch == 0     # top-down ; 0x4259e0-0x4259e7
                u32 row = u32[0x47801c]     # top-down row, kept; pushed first, so it is argument 2 ; 0x4259e9
                u32 position = zx16(trunc16(message_word >> 16))     # the new column; shr is unsigned and the and with 0xffff changes nothing ; 0x4259ef-0x4259f6
                WorldMapViewTopDownOriginSet 0x435171(position, row)     # column, row (kept) ; 0x4259f9-0x4259fa
                # on to the redraw ; 0x4259ff
            else
                u32 y = u32[0x47a710]     # isometric y, kept; argument 2 ; 0x425a01
                u32 position = zx16(trunc16(message_word >> 16))   ; 0x425a07-0x425a0e
                position = position + u32[0x4d1e48]     # isometric origin x lower limit (minus the world rows): the bar counts from 0 ; 0x425a11
                WorldMapViewIsometricOriginSet 0x435205(position, y)     # isometric x, y (kept) ; 0x425a17-0x425a18
                # on to the redraw ; 0x425a1d
            end
        else
            # the settlement view (1) and the battle view (2, which has no scroll bars)
            u32 down = u32[0x480a7c]     # pixels down, kept; argument 2 ; 0x425a1f
            u32 position = zx16(trunc16(message_word >> 16))     # the new pixels across ; 0x425a25-0x425a2c
            SettlementViewOriginSet 0x435284(position, down)     # pixels across, pixels down (kept) ; 0x425a2f-0x425a30
        end
        MapAreaRedraw 0x425168()                                  ; 0x425a35
        WorldMapViewSatellitePanelRefresh 0x42521a()              ; 0x425a3a
    end
end
MapAreaScrollBarThumbsSet 0x4256e1()     # both thumbs from the origin, for every code ; 0x425a3f
frame pop ebp; ret 4                                             ; 0x425a44-0x425a45
```
