# 0x424ac7 MapAreaScrollBarsRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x424ac7 |
| Name | MapAreaScrollBarsRemove |
| Range | 0x424ac7-0x424b10 73 sha256:7c169a10a8a1e980dc6a53130b420088057e3f3056059ab2c60a09d7cd4f5e8d |
| System | 13 |
| File | 13_interface/0x424ac7_MapAreaScrollBarsRemove.md |
| Status | written |
| Build order | 0 |
| Tracker | 815 |
| Rules | UI U4.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4bf684:u32 horizontal scroll bar window (0 when there is none); 0x4bf688:u32 vertical scroll bar window (0 when there is none) |
| Writes | 0x4bf684:u32 horizontal scroll bar window (0); 0x4bf688:u32 vertical scroll bar window (0); 0x478024:i32 vertical scroll bar width (0); 0x478028:i32 horizontal scroll bar height (0) |
| Random | none |
| Calls | 0x4659c5 |
| Called by | 0x4253ce MapAreaLayOutAgainAndRedraw |
| Data | none |
| Tests |  |

## What it does

Destroys the map area's horizontal (0x4bf684) and vertical (0x4bf688) scroll bars when they exist, then sets both handles and both bar sizes (0x478024 width, 0x478028 height) to 0.

## How it is used

The relayout of the map area 0x4253ce calls it near its start; the view-size routines then set the sizes again when the picture does not fit, and 0x424b10 makes the bars.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x424ac7-0x424ac8
if u32[0x4bf684] horizontal_scroll_bar != 0                  ; 0x424aca-0x424ad1
    DestroyWindow 0x4659c5(u32[0x4bf684])                    ; 0x424ad3-0x424ad9
end
if u32[0x4bf688] vertical_scroll_bar != 0                    ; 0x424ade-0x424ae5
    DestroyWindow 0x4659c5(u32[0x4bf688])                    ; 0x424ae7-0x424aed
end
u32[0x4bf688] vertical_scroll_bar = 0                        ; 0x424af2-0x424af4
u32[0x4bf684] horizontal_scroll_bar = 0                      ; 0x424af9-0x424afb
i32[0x478024] vertical_scroll_bar_width = 0                  ; 0x424b00-0x424b02
i32[0x478028] horizontal_scroll_bar_height = 0               ; 0x424b07-0x424b09
frame pop ebp; ret                                           ; 0x424b0e-0x424b0f
```
