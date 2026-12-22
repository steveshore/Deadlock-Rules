# 0x449e73 SettlementPictureSquareOutlineDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449e73 |
| Name | SettlementPictureSquareOutlineDraw |
| Range | 0x449e73-0x449ed5 98 sha256:5faa54276337304d4507fa565c39adc52b0d7c494b087147633baa87f6d6b360 |
| System | 13 |
| File | 13_interface/0x449e73_SettlementPictureSquareOutlineDraw.md |
| Status | written |
| Build order | 2 |
| Tracker | 1634 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (left column of the square's diamond in the settlement picture, from 0x449ad8 SettlementViewSquareToPicturePoint); y:i32@[ebp+0xc] (top row of the diamond); color:u32@[ebp+0x10] (palette index of the outline; the only caller passes 11) |
| Returns | none (eax is left as the last line draw left it) |
| Reads | none |
| Writes | none (draws four lines on the current surface through 0x43a425) |
| Random | none |
| Calls | 0x43a425 BoxLineBetweenPointsDrawInClipBox |
| Called by | 0x44aed7 SettlementPictureMake |
| Data | none |
| Tests |  |

## What it does

Outlines one square as a diamond 100 wide and 50 high in the given palette index with four clipped lines (0x43a425, both ends of each line drawn): left corner (x, y + 25) to top corner (x + 50, y), left corner to bottom corner (x + 50, y + 50), top corner to right corner (x + 100, y + 25), bottom corner to right corner.

## How it is used

Called by 0x44aed7 SettlementPictureMake for every square whose type value is not 0xfff (water), in palette 11, when it makes the picture of the settlement view (0x44b0d5) or of the battle field (0x44b346); the lines are cut to the drawing clip box that 0x449a6a set to the whole picture.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x449e73-0x449e78
u32 color = argument 3     # palette index of the outline (the caller passes 11) ; 0x449e79
i32 y = argument 2     # top row of the square's diamond in the settlement picture ; 0x449e7c
i32 x = argument 1     # left column of the square's diamond in the settlement picture ; 0x449e7f
# four lines of the diamond, 100 wide and 50 high; each line includes both its ends (0x454fd6)
BoxLineBetweenPointsDrawInClipBox 0x43a425(x, y + 25, x + 50, y, color)     # left corner to top corner ; 0x449e82-0x449e8d
BoxLineBetweenPointsDrawInClipBox 0x43a425(x, y + 25, x + 50, y + 50, color)     # left corner to bottom corner ; 0x449e92-0x449ea0
BoxLineBetweenPointsDrawInClipBox 0x43a425(x + 50, y, x + 100, y + 25, color)     # top corner to right corner ; 0x449ea5-0x449eb3
BoxLineBetweenPointsDrawInClipBox 0x43a425(x + 50, y + 50, x + 100, y + 25, color)     # bottom corner to right corner; the first two values are made by adding 50 to the y and x registers in place (0x449ec1, 0x449ec5), after the other pushes ; 0x449eb8-0x449ec9
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc               ; 0x449ece-0x449ed2
```
