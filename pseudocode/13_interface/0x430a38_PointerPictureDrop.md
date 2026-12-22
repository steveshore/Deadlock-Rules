# 0x430a38 PointerPictureDrop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430a38 |
| Name | PointerPictureDrop |
| Range | 0x430a38-0x430a58 32 sha256:d9442768b0afa2e92b861f6b13bda5d6d76424ad1dce440f45bbf76fa6235918 |
| System | 13 |
| File | 13_interface/0x430a38_PointerPictureDrop.md |
| Status | written |
| Build order | 5 |
| Tracker | 1042 |
| Rules | UI U3.3 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (point of the press or release in the map-area window); y:i32@[ebp+0xc] |
| Returns | none |
| Reads | 0x4d1e44:ptr pointer picture record + 0x24 drop routine (0 none) |
| Writes | none |
| Random | none |
| Calls | 0x430a1d PointerPictureRemove; indirect@0x430a51 |
| Called by | 0x425a5b MapAreaPointerLeftButtonDown; 0x425e9b MapAreaPointerLeftButtonUp |
| Data | none |
| Tests |  |

## What it does

Drops the picture carried on the pointer: takes its drop routine, puts the map back and clears the record (0x430a1d), then, when there was a drop routine, calls it with the point (x, y).

## How it is used

The map area's left button down (0x425a5b, only while a picture is held, 0x430a58) and left button up (0x425e9b, always).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x430a38-0x430a3b
ptr drop_routine = ptr[0x4d1e44]     # read before the record is cleared ; 0x430a3c
PointerPictureRemove 0x430a1d()     # puts the map back and clears the record ; 0x430a42
if drop_routine != 0                                             ; 0x430a47-0x430a49
    call through drop_routine(argument 1, argument 2)     # the point x, y in the map-area window; the routine removes its arguments; its result is not used ; 0x430a4b-0x430a51
end
frame pop ebx; pop ebp; ret 8                                    ; 0x430a53-0x430a55
```
