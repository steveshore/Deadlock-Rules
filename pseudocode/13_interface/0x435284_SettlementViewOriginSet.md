# 0x435284 SettlementViewOriginSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435284 |
| Name | SettlementViewOriginSet |
| Range | 0x435284-0x43532a 166 sha256:d2fb8ce2146bea9f89756e663a63863a186983efd9c83b7545c96e1be06ff572 |
| System | 13 |
| File | 13_interface/0x435284_SettlementViewOriginSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1122 |
| Rules | UI U4.1 |
| Arguments | stdcall ret 8; x:i32@[ebp+8]; y:i32@[ebp+0xc] (x and y: the wanted view origin in the picture, pixels) |
| Returns | none (eax holds the new origin y) |
| Reads | 0x577f74:i32 settlement or battle picture width; 0x577f78:i32 settlement or battle picture height; 0x477ee4:i32 view width; 0x477ee8:i32 view height; 0x478024:i32 vertical scroll bar width (0 = no bar); 0x478028:i32 horizontal scroll bar height (0 = no bar) |
| Writes | 0x480a78:i32 settlement view scroll offset across, pixels (also the battle view's); 0x480a7c:i32 settlement view scroll offset down, pixels (also the battle view's) |
| Random | none |
| Calls | none |
| Called by | 0x425841 MapAreaScrollBarVerticalMessage; 0x425940 MapAreaScrollBarHorizontalMessage; 0x43544b MapAreaScrollBySteps |
| Data | none |
| Tests |  |

## What it does

Sets the pixel origin of the settlement and battle views to the given x and y, each raised to at least 0 and then lowered to the picture size less the view size without its scroll bar.

## How it is used

Used by the arrow keys and the scroll bars.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10                 ; 0x435284-0x435287
i32 x = the larger of argument 1 and 0 (signed)     # kept in argument 1's place; local [ebp-0x4] holds the 0 ; 0x43528a-0x4352a1
i32 y = the larger of argument 2 and 0 (signed)     # kept in argument 2's place; local [ebp-0x8] holds the 0 ; 0x4352a4-0x4352bb
i32 x_limit = i32[0x577f74] picture_width - (i32[0x477ee4] view_width - i32[0x478024] vertical_scroll_bar_width)     # local [ebp-0xc] ; 0x4352be-0x4352d1
x = the smaller of x and x_limit (signed)     # applied last, so a negative limit gives a negative origin ; 0x4352d4-0x4352e6
i32 y_limit = i32[0x577f78] picture_height - (i32[0x477ee8] view_height - i32[0x478028] horizontal_scroll_bar_height)     # local [ebp-0x10] ; 0x4352e9-0x4352fc
y = the smaller of y and y_limit (signed)                    ; 0x4352ff-0x435311
i32[0x480a78] view_origin_x = x                              ; 0x435314-0x435317
i32[0x480a7c] view_origin_y = y                              ; 0x43531c-0x43531f
frame mov esp, ebp; pop ebp; ret 8                           ; 0x435324-0x435327
```
