# 0x425e9b MapAreaPointerLeftButtonUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425e9b |
| Name | MapAreaPointerLeftButtonUp |
| Range | 0x425e9b-0x425ebc 33 sha256:dc46294759e49e7b195449612dce2dc920dd40824f4caffbba415b5fa2684cfc |
| System | 13 |
| File | 13_interface/0x425e9b_MapAreaPointerLeftButtonUp.md |
| Status | written |
| Build order | 6 |
| Tracker | 846 |
| Rules | F37.13 |
| Arguments | stdcall ret 4; point:u32@[ebp+8] (the message's lParam: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates, both read unsigned) |
| Returns | none (eax is left as PointerPictureDrop 0x430a38 left it) |
| Reads | none |
| Writes | none (0x430a38 clears the pointer picture record) |
| Random | none |
| Calls | 0x430a38 PointerPictureDrop |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The map area's left-button-up step: drops whatever is on the pointer (0x430a38), running its drop routine with the release point, so press, drag and release moves a picked-up item (F37.13); with nothing on the pointer it does nothing.

## How it is used

The map-area window procedure 0x425ebc sends it WM_LBUTTONUP (0x202) while no busy bit 0x47fa90 is set. The drop routine run is the one the pick-up set: ColonistDropOnSettlementSquare 0x433b44, DemolishClickOnSettlementSquare 0x4339cd, BuildingSetDownClickOnSettlementSquare 0x435e0a, or the world drops 0x434387, 0x434649, 0x434904. This routine draws no random number itself; the drop routines' draws, those of their map redraw 0x425168, are given in their own files.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x425e9b-0x425e9c
u32 point = argument 1     # lParam of WM_LBUTTONUP: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates ; 0x425e9e
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits; the shift is unsigned and the mask 0xffff changes nothing ; 0x425ea1-0x425eab
i32 x = zx16(trunc16(point))     # lower 16 bits, read unsigned         ; 0x425eaf
PointerPictureDrop 0x430a38(x, y)     # runs the drop routine of what is on the pointer, if anything; y pushed first ; 0x425eae, 0x425eb2-0x425eb3
frame pop ebp; ret 4                                             ; 0x425eb8-0x425eb9
```
