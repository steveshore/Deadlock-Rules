# 0x449b13 SettlementViewSquareToWindowPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449b13 |
| Name | SettlementViewSquareToWindowPoint |
| Range | 0x449b13-0x449b51 62 sha256:70226b0058b77f3fee1c8857933b49be29da99d70360d32de3e7396a8cca4342 |
| System | 13 |
| File | 13_interface/0x449b13_SettlementViewSquareToWindowPoint.md |
| Status | written |
| Build order | 1 |
| Tracker | 1629 |
| Rules | UI U5.1 |
| Arguments | stdcall ret 0x10; square_x:i32@[ebp+8] (grid column); square_y:i32@[ebp+0xc] (grid row); point_x_out:ptr@[ebp+0x10] (receives x); point_y_out:ptr@[ebp+0x14] (receives y) |
| Returns | none (the point goes out through point_x_out and point_y_out; eax holds y) |
| Reads | 0x480a78:i32 settlement view scroll offset across, pixels; 0x480a7c:i32 settlement view scroll offset down, pixels; 0x477edc:i32 view left edge in the window; 0x477ee0:i32 view top edge in the window |
| Writes | the point, through point_x_out and point_y_out |
| Random | none |
| Calls | 0x449ad8 SettlementViewSquareToPicturePoint |
| Called by | 0x44a66f SettlementViewDraw; 0x44ac60 SettlementViewSpritesCreate; 0x451c64 SpritePlaceAtPointInSquareThirds |
| Data | none |
| Tests |  |

## What it does

Turns a settlement square into a point of the window: the square's point in the settlement picture (0x449ad8), less the scroll offset, plus the corner of the map view.

## How it is used

The building draws and the battle and road-traffic sprites use it to find where a square lies on the screen.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x449b13-0x449b17
ptr point_y_out = argument 4                                 ; 0x449b18
ptr point_x_out = argument 3                                 ; 0x449b1b
SettlementViewSquareToPicturePoint 0x449ad8(argument 1, argument 2, point_x_out, point_y_out)     # the square's point in the settlement picture ; 0x449b1e-0x449b26
i32[point_x_out] = i32[point_x_out] - i32[0x480a78] scroll_across + i32[0x477edc] view_left ; 0x449b2b-0x449b39
i32[point_y_out] = i32[point_y_out] - i32[0x480a7c] scroll_down + i32[0x477ee0] view_top ; 0x449b3b-0x449b49
frame pop esi; pop ebx; pop ebp; ret 0x10                    ; 0x449b4b-0x449b4e
```
