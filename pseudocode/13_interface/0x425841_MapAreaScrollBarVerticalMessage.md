# 0x425841 MapAreaScrollBarVerticalMessage
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425841 |
| Name | MapAreaScrollBarVerticalMessage |
| Range | 0x425841-0x425940 255 sha256:ba2ca4f51f1183b45ac2838bb08f9c73c94a02b486ca2a46db1834bac4912f41 |
| System | 13 |
| File | 13_interface/0x425841_MapAreaScrollBarVerticalMessage.md |
| Status | written |
| Build order | 11 |
| Tracker | 839 |
| Rules | UI U4.1 |
| Arguments | stdcall ret 4; message_word:u32@[ebp+8] (the WM_VSCROLL wParam: low 16 bits the scroll code, high 16 bits the thumb position; -1 from 0x425a48) |
| Returns | none |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x47faf4:u32 isometric world view switch; 0x478018:u32 top-down view scroll position, columns (kept on a thumb move); 0x47a70c:u32 isometric view origin x (kept on a thumb move); 0x480a78:u32 settlement view scroll offset across, pixels (kept on a thumb move); 0x4bf694:u32 page step down; 0x4bf698:u32 end step down |
| Writes | none (the origin routines 0x435171, 0x435205, 0x435284 and 0x43544b write the origin) |
| Random | none |
| Calls | 0x43544b MapAreaScrollBySteps; 0x435171 WorldMapViewTopDownOriginSet; 0x435205 WorldMapViewIsometricOriginSet; 0x435284 SettlementViewOriginSet; 0x425168 MapAreaRedraw; 0x42521a WorldMapViewSatellitePanelRefresh; 0x4256e1 MapAreaScrollBarThumbsSet |
| Called by | 0x425a48 MapAreaScrollBarsFollowOrigin; 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles a message of the map area's vertical scroll bar: line up and down move one step (0x43544b direction 2 or 3, 1), page up and down the page step 0x4bf694, top and bottom the end step 0x4bf698; thumb track and thumb position (4, 5) set the origin's row, isometric y or settlement pixels down to the 16-bit thumb position, keeping the other coordinate (0x435171, 0x435205, 0x435284), then redraw the map and the satellite map (0x425168, 0x42521a). Every code, end scroll (8), codes above 7 and -1 included, ends by setting both thumbs from the origin (0x4256e1).

## How it is used

The map-area window procedure 0x425ebc calls it for WM_VSCROLL (0x115) with wParam, in both of its message switches (busy flags 0x47fa90 clear, 0x425f8a, or set, 0x42603b), so scroll bar messages are handled even while busy; 0x425a48 calls it with -1 to set the thumbs only. Draw order: no draw of its own; a line, page or end code runs one 0x43544b move and a thumb code one 0x425168 redraw, either of which can draw: 0x43544b redraws the map (0x425168) after every move: in the isometric world view 0x432dfc's sound tick 0x44e7fa can make first-generator draws in the music tick 0x44f5a3 (0x44f62f, 0x44f662, 0x44f66f, 0x44f6a8; at most one per sound tick, only when a track ends during the drawing); in the settlement view 0x44ac60 draws for each road traffic mover it adds (speed 0x451ee5, then first way 0x451dea) and then 0x421ac3(1) once per random script entry (0x421d17); the top-down world view draws nothing; 0x42521a and 0x4256e1 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x425841-0x425842
u32 message_word = argument 1     # the WM_VSCROLL wParam: low 16 bits the scroll code, high 16 bits the thumb position ; 0x425844
u32 code = zx16(trunc16(message_word))                            ; 0x425847
if code <= 7 (unsigned)     # 8 (end scroll) and any other code, -1 included (0xffff), go straight to the thumbs ; 0x42584a-0x42584d
    switch code     # cases in the order of their code below    ; 0x425853
    # table 0x42585a, 32 bytes (jump)
    case 3: MapAreaScrollBySteps 0x43544b(3 down, u32[0x4bf694] page step down)     # page down ; 0x42587a-0x425882
        break     # on to the thumbs                             ; 0x425887
    case 1: MapAreaScrollBySteps 0x43544b(3 down, 1)     # line down ; 0x42588c-0x425890
        break                                                    ; 0x425895
    case 7: MapAreaScrollBySteps 0x43544b(3 down, u32[0x4bf698] end step down)     # bottom ; 0x42589a-0x4258a2
        break                                                    ; 0x4258a7
    case 2: MapAreaScrollBySteps 0x43544b(2 up, u32[0x4bf694] page step down)     # page up ; 0x4258ac-0x4258b4
        break                                                    ; 0x4258b9
    case 0: MapAreaScrollBySteps 0x43544b(2 up, 1)     # line up    ; 0x4258bb-0x4258bf
        break                                                    ; 0x4258c4
    case 6: MapAreaScrollBySteps 0x43544b(2 up, u32[0x4bf698] end step down)     # top ; 0x4258c6-0x4258ce
        break                                                    ; 0x4258d3
    case 4, 5: if u32[0x47fa9c] view == 0     # thumb position, thumb track; the world view ; 0x4258d5-0x4258dc
            if u32[0x47faf4] isometric world view switch == 0     # top-down ; 0x4258de-0x4258e5
                u32 position = zx16(trunc16(message_word >> 16))     # the new row; shr is unsigned and the and with 0xffff changes nothing ; 0x4258e7-0x4258ee
                WorldMapViewTopDownOriginSet 0x435171(u32[0x478018] top-down column, kept; position as the row) ; 0x4258f1-0x4258f8
                # on to the redraw ; 0x4258fd
            else
                u32 position = zx16(trunc16(message_word >> 16))     # the new y ; 0x4258ff-0x425906
                WorldMapViewIsometricOriginSet 0x435205(u32[0x47a70c] isometric x, kept; position as y) ; 0x425909-0x425910
                # on to the redraw ; 0x425915
            end
        else
            # the settlement view (1) and the battle view (2, which has no scroll bars)
            u32 position = zx16(trunc16(message_word >> 16))     # the new pixels down ; 0x425917-0x42591e
            SettlementViewOriginSet 0x435284(u32[0x480a78] pixels across, kept; position as the pixels down) ; 0x425921-0x425928
        end
        MapAreaRedraw 0x425168()                                  ; 0x42592d
        WorldMapViewSatellitePanelRefresh 0x42521a()              ; 0x425932
    end
end
MapAreaScrollBarThumbsSet 0x4256e1()     # both thumbs from the origin, for every code ; 0x425937
frame pop ebp; ret 4                                             ; 0x42593c-0x42593d
```
