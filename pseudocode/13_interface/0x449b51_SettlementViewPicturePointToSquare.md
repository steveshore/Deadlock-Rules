# 0x449b51 SettlementViewPicturePointToSquare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449b51 |
| Name | SettlementViewPicturePointToSquare |
| Range | 0x449b51-0x449ba1 80 sha256:cfe6c2b9392f3d4daaddcd81823b9783ce9d885d1b0ac38cc4f9ef85653c854f |
| System | 13 |
| File | 13_interface/0x449b51_SettlementViewPicturePointToSquare.md |
| Status | written |
| Build order | 0 |
| Tracker | 1630 |
| Rules | UI U5.1; UI U9.2 |
| Arguments | stdcall ret 0x10; point_x:i32@[ebp+8] (x relative to the grid origin X0); point_y:i32@[ebp+0xc] (y relative to the grid origin Y0); square_x_out:ptr@[ebp+0x10] (receives the grid column); square_y_out:ptr@[ebp+0x14] (receives the grid row) |
| Returns | none (the square goes out through square_x_out and square_y_out; eax holds the grid row at the return) |
| Reads | none |
| Writes | square_x_out (argument 3):i32 grid column; square_y_out (argument 4):i32 grid row |
| Random | none |
| Calls | none |
| Called by | 0x449ba1 SettlementViewPartPointToSquare; 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x449b51-01 |

## What it does

Turns a point relative to the grid origin into the square under it (UI U5.1 .64955): with h = x / 2, column = (h + y + 1,000) / 50 - 20 and row = (y + 1,000 - h) / 50 - 20, every division signed and rounding toward zero. It makes no bounds test.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x449b51-0x449b55
i32 point_y = argument 2     # relative to the grid origin (X0, Y0) ; 0x449b56
i32 point_x = argument 1     # relative to the grid origin (X0, Y0) ; 0x449b59
i32 half_x = point_x / 2     # signed, rounds toward zero: sar 1, then the shifted-out bit added back when the result is negative ; 0x449b5c-0x449b62
i32 sum = half_x + point_y + 0x3e8     # + 1,000 ; 0x449b65-0x449b67
i32 square_x = sum / 0x32 - 0x14     # / 50: cdq, idiv, signed, rounds toward zero, the quotient kept; then - 20 ; 0x449b6c-0x449b74
ptr square_x_out = argument 3                                  ; 0x449b77
i32[square_x_out] = square_x                                   ; 0x449b7a
i32 difference = point_y + 0x3e8     # + 1,000 ; 0x449b7c
half_x = point_x / 2     # computed again the same way: signed, rounds toward zero (sar 1, then the shifted-out bit added back when negative) ; 0x449b82-0x449b86
difference = difference - half_x                               ; 0x449b89
i32 square_y = difference / 0x32 - 0x14     # / 50: cdq, idiv, signed, rounds toward zero, the quotient kept; then - 20 ; 0x449b8b-0x449b93
ptr square_y_out = argument 4                                  ; 0x449b96
i32[square_y_out] = square_y                                   ; 0x449b99
frame pop esi; pop ebx; pop ebp; ret 0x10                      ; 0x449b9b-0x449b9e
```
