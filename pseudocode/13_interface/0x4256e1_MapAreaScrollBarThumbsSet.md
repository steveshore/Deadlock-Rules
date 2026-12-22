# 0x4256e1 MapAreaScrollBarThumbsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4256e1 |
| Name | MapAreaScrollBarThumbsSet |
| Range | 0x4256e1-0x425762 129 sha256:e22b59d65c4e1eb247d24bec9a125330462869d35e92c2e1988cdc476f52de8a |
| System | 13 |
| File | 13_interface/0x4256e1_MapAreaScrollBarThumbsSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 835 |
| Rules | UI U4.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x47faf4:u32 isometric world view switch (0 top-down); 0x478018:i32 top-down view scroll position, columns; 0x47801c:i32 top-down view scroll position, rows; 0x47a70c:i32 isometric view origin x; 0x4d1e48:i32 isometric view origin x lower limit; 0x47a710:i32 isometric view origin y; 0x480a78:i32 settlement view scroll offset across, pixels; 0x480a7c:i32 settlement view scroll offset down, pixels; 0x4bf688:u32 vertical scroll bar window (0 when there is none); 0x4bf684:u32 horizontal scroll bar window (0 when there is none) |
| Writes | none |
| Random | none |
| Calls | 0x4659fb |
| Called by | 0x425762 MapAreaEdgeScrollWhileDragging; 0x425841 MapAreaScrollBarVerticalMessage; 0x425940 MapAreaScrollBarHorizontalMessage |
| Data | none |
| Tests |  |

## What it does

Sets the thumbs of the map-area scroll bars that exist from the view origin: the column and row of the top-down world view, the origin of the isometric world view (across counted from its lower limit), or the pixel offsets of the settlement and battle views.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4256e1-0x4256e4
# i32 position_across and i32 position_down are the thumb positions of the horizontal and the vertical bar
if u32[0x47fa9c] view == 0     # world view                  ; 0x4256e5-0x4256ec
    if u32[0x47faf4] isometric_switch == 0     # top-down    ; 0x4256ee-0x4256f5
        i32 position_across = i32[0x478018]     # scroll position, columns ; 0x4256f7-0x4256fd
    else
        # isometric
        i32 position_across = i32[0x47a70c] - i32[0x4d1e48]     # origin x less its lower limit ; 0x4256ff-0x425705
    end
    if u32[0x47faf4] == 0     # the same switch again        ; 0x42570b-0x425712
        i32 position_down = i32[0x47801c]     # scroll position, rows ; 0x425714-0x425719
    else
        i32 position_down = i32[0x47a710]     # origin y     ; 0x42571b-0x425720
    end
else
    # settlement and battle views, pixels
    i32 position_across = i32[0x480a78]                      ; 0x425722
    i32 position_down = i32[0x480a7c]                        ; 0x425728
end
if u32[0x4bf688] vertical_scroll_bar != 0                    ; 0x42572d-0x425734
    SetScrollPos 0x4659fb(u32[0x4bf688], 2, position_down, 1)     # 2 = the window is itself a scroll bar; 1 = redraw ; 0x425736-0x425741
end
if u32[0x4bf684] horizontal_scroll_bar != 0                  ; 0x425746-0x42574d
    SetScrollPos 0x4659fb(u32[0x4bf684], 2, position_across, 1) ; 0x42574f-0x42575a
end
frame pop ebx; pop ebp; ret                                  ; 0x42575f-0x425761
```
