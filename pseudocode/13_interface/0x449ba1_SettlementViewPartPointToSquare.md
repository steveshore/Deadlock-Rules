# 0x449ba1 SettlementViewPartPointToSquare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449ba1 |
| Name | SettlementViewPartPointToSquare |
| Range | 0x449ba1-0x449bd3 50 sha256:db967b2e1149f8cd91af54a24645a1a16b1422aa1ce9c36da83fbbc34a8fc11e |
| System | 13 |
| File | 13_interface/0x449ba1_SettlementViewPartPointToSquare.md |
| Status | written |
| Build order | 1 |
| Tracker | 1631 |
| Rules |  |
| Arguments | stdcall ret 0x10; point_x:i32@[ebp+8] (x inside the map view); point_y:i32@[ebp+0xc] (y inside the map view); square_x_out:ptr@[ebp+0x10] (receives the grid column); square_y_out:ptr@[ebp+0x14] (receives the grid row) |
| Returns | none (the square goes out through square_x_out and square_y_out; eax holds the grid row) |
| Reads | 0x480a78:i32 settlement view scroll offset across, pixels; 0x480a7c:i32 settlement view scroll offset down, pixels; 0x577f6c:i32 grid origin X0; 0x577f70:i32 grid origin Y0 |
| Writes | the square, through square_x_out and square_y_out (by 0x449b51) |
| Random | none |
| Calls | 0x449b51 SettlementViewPicturePointToSquare |
| Called by | 0x425b7d MapAreaPointerRightButtonDown; 0x4339cd DemolishClickOnSettlementSquare; 0x433b44 ColonistDropOnSettlementSquare; 0x433e99 SettlementViewPointerLeftButtonDown; 0x434052 SettlementViewPointerDoubleClick; 0x435e0a BuildingSetDownClickOnSettlementSquare |
| Data | none |
| Tests |  |

## What it does

Turns a point inside the map view into a settlement square: adds the scroll offset, takes off the grid origin and hands the result to 0x449b51.

## How it is used

The callers that start from a window point (the map area's mouse handler 0x425b7d and the settlement clicks and drops 0x4339cd, 0x433b44, 0x435e0a) first find the part and the point inside it with MainWindowPartAtPoint 0x424ff8; 0x433e99 and 0x434052 pass on a point given to them.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x449ba1-0x449ba2
i32 grid_x = argument 1 + i32[0x480a78] scroll_across - i32[0x577f6c] grid_origin_x ; 0x449ba4-0x449bad
i32 grid_y = argument 2 + i32[0x480a7c] scroll_down - i32[0x577f70] grid_origin_y ; 0x449bb3-0x449bbc
SettlementViewPicturePointToSquare 0x449b51(grid_x, grid_y, argument 3, argument 4)     # stores the square's column and row through arguments 3 and 4 ; 0x449bc2-0x449bca
frame pop ebp; ret 0x10                                      ; 0x449bcf-0x449bd0
```
