# 0x43544b MapAreaScrollBySteps
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43544b |
| Name | MapAreaScrollBySteps |
| Range | 0x43544b-0x43561d 466 sha256:4ef34a5bff8f5a520e6eacfbae0c426632118ef8e4b5eef4a9ea4f3e74911034 |
| System | 13 |
| File | 13_interface/0x43544b_MapAreaScrollBySteps.md |
| Status | written |
| Build order | 10 |
| Tracker | 1125 |
| Rules | F37.1 (.393524); UI U3.2 |
| Arguments | stdcall ret 8; direction:u32@[ebp+8] (0 left, 1 right, 2 up, 3 down; any other value moves nothing); steps:i32@[ebp+0xc] (number of steps: 1 for an arrow key, a scroll bar line or the screen edge; the scroll bars' page or end step) |
| Returns | i32@eax the moved coordinate of the origin after the origin routine held it in its limits (top-down column or row, isometric x or y, settlement pixels across or down); 0 when the direction is not 0 to 3; no caller reads it |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x47faf4:u32 isometric world view switch; 0x478018:u32 top-down view scroll position, columns; 0x47801c:u32 top-down view scroll position, rows; 0x47a70c:u32 isometric view origin x; 0x47a710:u32 isometric view origin y; 0x480a78:u32 settlement view scroll offset across (pixels); 0x480a7c:u32 settlement view scroll offset down (pixels) |
| Writes | none (the origin routines 0x435171, 0x435205, 0x435284 write the origin) |
| Random | none |
| Calls | 0x435171 WorldMapViewTopDownOriginSet; 0x435205 WorldMapViewIsometricOriginSet; 0x435284 SettlementViewOriginSet; 0x425168 MapAreaRedraw; 0x42521a WorldMapViewSatellitePanelRefresh |
| Called by | 0x425762 MapAreaEdgeScrollWhileDragging; 0x425841 MapAreaScrollBarVerticalMessage; 0x425940 MapAreaScrollBarHorizontalMessage; 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Moves the map view's origin by a number of steps in one direction and redraws: in the world view one step is one map cell (top-down origin 0x435171, isometric origin 0x435205); in the settlement and battle views a step is 50 pixels across or 25 pixels down (0x435284; the multiply wraps). The map and the satellite map are redrawn (0x425168, 0x42521a) for every direction, 0 to 3 or not.

## How it is used

The menu command switch 0x444b09 calls it for the arrow keys, commands 401 to 404, with (command - 401, 1) at 0x4450c1; the screen-edge scroll 0x425762 with (direction, 1) while a picture is on the pointer; the scroll bar handlers WM_VSCROLL 0x425841 (directions 2, 3) and WM_HSCROLL 0x425940 (directions 0, 1) with 1 for a line, the page step (0x4bf694 down, 0x4bf690 across) or the end step (0x4bf698, 0x4bf69c).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x43544b-0x43544e
i32 steps = argument 2     # 1 for an arrow key, a scroll bar line or the screen edge; a page or end step from the scroll bars ; 0x43544f
u32 direction = argument 1     # 0 left, 1 right, 2 up, 3 down   ; 0x435452
i32 position = 0     # returned when the direction is not 0 to 3  ; 0x435455
if u32[0x47fa9c] == 0     # view: the world view               ; 0x435457-0x43545e
    if u32[0x47faf4] == 0     # isometric world view switch off: the top-down map ; 0x435464-0x43546b
        # one step is one map cell, and WorldMapViewTopDownOriginSet holds each coordinate within the map
        if direction == 0     # left; sub 1 borrows          ; 0x435471-0x435474
            WorldMapViewTopDownOriginSet 0x435171(u32[0x478018] - steps, u32[0x47801c])     # top-down column, row ; 0x435483-0x435491
            position = u32[0x478018]                             ; 0x435496
        else if direction == 1     # right                     ; 0x435476
            WorldMapViewTopDownOriginSet 0x435171(steps + u32[0x478018], u32[0x47801c]) ; 0x4354a1-0x4354ae
            position = u32[0x478018]                             ; 0x4354b3
        else if direction == 2     # up                        ; 0x435478-0x435479
            WorldMapViewTopDownOriginSet 0x435171(u32[0x478018], u32[0x47801c] - steps) ; 0x4354be-0x4354cc
            position = u32[0x47801c]                             ; 0x4354d1
        else if direction == 3     # down                      ; 0x43547b-0x43547c
            WorldMapViewTopDownOriginSet 0x435171(u32[0x478018], steps + u32[0x47801c]) ; 0x4354dc-0x4354e9
            position = u32[0x47801c]                             ; 0x4354ee
        end
        # each case and any other direction jump on to the redraw ; 0x43547e, 0x43549c, 0x4354b9, 0x4354d7, 0x4354f4
    else
        # the isometric map: one step is one map cell, and WorldMapViewIsometricOriginSet holds each coordinate within the map
        if direction == 0     # left; sub 1 borrows          ; 0x4354f9-0x4354fc
            WorldMapViewIsometricOriginSet 0x435205(u32[0x47a70c] - steps, u32[0x47a710])     # isometric origin x, y ; 0x43550b-0x435519
            position = u32[0x47a70c]                             ; 0x43551e
        else if direction == 1     # right                     ; 0x4354fe
            WorldMapViewIsometricOriginSet 0x435205(steps + u32[0x47a70c], u32[0x47a710]) ; 0x435529-0x435536
            position = u32[0x47a70c]                             ; 0x43553b
        else if direction == 2     # up                        ; 0x435500-0x435501
            WorldMapViewIsometricOriginSet 0x435205(u32[0x47a70c], u32[0x47a710] - steps) ; 0x435546-0x435554
            position = u32[0x47a710]                             ; 0x435559
        else if direction == 3     # down                      ; 0x435503-0x435504
            WorldMapViewIsometricOriginSet 0x435205(u32[0x47a70c], steps + u32[0x47a710]) ; 0x435564-0x435571
            position = u32[0x47a710]                             ; 0x435576
        end
        # each case and any other direction jump on to the redraw ; 0x435506, 0x435524, 0x435541, 0x43555f, 0x43557c
    end
else
    # the settlement view (1) and the battle view (2): one step is 50 pixels across or 25 pixels down, and SettlementViewOriginSet holds each coordinate within the picture
    if direction == 0     # left; sub 1 borrows              ; 0x435581-0x435584
        SettlementViewOriginSet 0x435284(u32[0x480a78] - steps * 50, u32[0x480a7c])     # signed multiply, lower 32 bits kept; settlement origin across, down ; 0x435590-0x4355a2
        position = u32[0x480a78]                                 ; 0x4355a7
    else if direction == 1     # right                         ; 0x435586
        SettlementViewOriginSet 0x435284(steps * 50 + u32[0x480a78], u32[0x480a7c])     # signed multiply, lower 32 bits kept ; 0x4355af-0x4355bf
        position = u32[0x480a78]                                 ; 0x4355c4
    else if direction == 2     # up                            ; 0x435588-0x435589
        SettlementViewOriginSet 0x435284(u32[0x480a78], u32[0x480a7c] - steps * 25)     # steps x 5 x 5 by two lea, wraps ; 0x4355cc-0x4355e1
        position = u32[0x480a7c]                                 ; 0x4355e6
    else if direction == 3     # down                          ; 0x43558b-0x43558c
        SettlementViewOriginSet 0x435284(u32[0x480a78], steps * 25 + u32[0x480a7c])     # steps x 5 x 5 by two lea, wraps ; 0x4355ee-0x435601
        position = u32[0x480a7c]                                 ; 0x435606
    end
    # each case and any other direction jump on to the redraw (the down case falls through) ; 0x43558e, 0x4355ad, 0x4355ca, 0x4355ec
end
MapAreaRedraw 0x425168()     # every direction, 0 to 3 or not   ; 0x43560c
WorldMapViewSatellitePanelRefresh 0x42521a()                     ; 0x435611
return position     # the moved coordinate after the origin routine held it; no caller reads it ; 0x435616
frame pop ebx; pop ebp; ret 8                                    ; 0x435618-0x43561a
```
