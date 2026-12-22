# 0x449ad8 SettlementViewSquareToPicturePoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449ad8 |
| Name | SettlementViewSquareToPicturePoint |
| Range | 0x449ad8-0x449b13 59 sha256:0426b9abee01b71d71fb88af1c00098156c2df5c628c88d144846e070f9c3f31 |
| System | 13 |
| File | 13_interface/0x449ad8_SettlementViewSquareToPicturePoint.md |
| Status | written |
| Build order | 0 |
| Tracker | 1628 |
| Rules | UI U5.1 |
| Arguments | stdcall ret 0x10; square_x:i32@[ebp+8] (grid column i); square_y:i32@[ebp+0xc] (grid row j); point_x_out:ptr@[ebp+0x10] (receives x in the settlement picture); point_y_out:ptr@[ebp+0x14] (receives y in the settlement picture) |
| Returns | none (the point goes out through point_x_out and point_y_out; eax holds point_y_out at the return) |
| Reads | 0x577f6c:i32 grid origin X0; 0x577f70:i32 grid origin Y0 |
| Writes | point_x_out (argument 3):i32 x in the settlement picture; point_y_out (argument 4):i32 y in the settlement picture |
| Random | none |
| Calls | none |
| Called by | 0x449b13 SettlementViewSquareToWindowPoint; 0x449bd3 SettlementPictureGroundMake; 0x44aed7 SettlementPictureMake |
| Data | none |
| Tests | T3-0x449ad8-01 |

## What it does

Gives the settlement picture point of square (i, j) (UI U5.1 .64955): x = (i - j) x 50 + X0 - 50, y = (i + j) x 25 + Y0, 32-bit and wrapping. The point is the top-left corner of the box round the square's diamond (100 wide, 50 high): the left corner is (x, y + 25), the top corner (x + 50, y) and the center (x + 50, y + 25), as the outline 0x449e73 draws it; 0x449b51 turns the center back into (i, j) and the point itself, the center of square (i - 1, j), into (i - 1, j).

## Pseudocode

```
frame push ebp; mov ebp, esp                                  ; 0x449ad8-0x449ad9
i32 square_y = argument 2                                      ; 0x449adb
i32 square_x = argument 1                                      ; 0x449ade
i32 difference = square_x - square_y                           ; 0x449ae1-0x449ae3
i32 sum = square_y + square_x                                  ; 0x449ae5-0x449ae7
i32 point_x = difference * 0x32     # x 50; imul, signed, lower 32 bits kept ; 0x449ae9-0x449aec
i32 point_y = sum * 25     # two lea steps, x 5 then x 5; wraps ; 0x449aee-0x449af4
point_x = point_x + i32[0x577f6c] - 0x32     # grid origin X0, - 50 ; 0x449af6-0x449afc
ptr point_x_out = argument 3                                   ; 0x449aff
i32[point_x_out] = point_x                                     ; 0x449b02
point_y = point_y + i32[0x577f70]     # grid origin Y0 ; 0x449b04
ptr point_y_out = argument 4                                   ; 0x449b0a
i32[point_y_out] = point_y                                     ; 0x449b0d
frame pop ebp; ret 0x10                                        ; 0x449b0f-0x449b10
```
