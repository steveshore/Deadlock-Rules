# 0x449a6a SettlementPictureSelectAsCurrentSurface
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449a6a |
| Name | SettlementPictureSelectAsCurrentSurface |
| Range | 0x449a6a-0x449ad8 110 sha256:48834a9db78668e35e88d5a4ca7a2647202f1ee4bff6c2c44264c752b83f5803 |
| System | 13 |
| File | 13_interface/0x449a6a_SettlementPictureSelectAsCurrentSurface.md |
| Status | written |
| Build order | 1 |
| Tracker | 1627 |
| Rules | UI U9.2 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x480a70:ptr settlement picture buffer; 0x576868:u32 settlement picture row start table (only its address is used, stored in 0x4d2d70; its offsets i x width are made by 0x44b01c); 0x577f74:i32 settlement picture width; 0x577f78:i32 settlement picture height; 0x4d2d74:i32 current surface width (read back for the clip); 0x4d2d78:i32 current surface height (read back for the clip) |
| Writes | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table; 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4d2d7c:i32 current surface row step; 0x4d1e58:i32 column clip box left; 0x4d1e5c:i32 column clip box top; 0x4d1e60:i32 column clip box right; 0x4d1e64:i32 column clip box bottom |
| Random | none |
| Calls | 0x439eda ClipBoxSetInsideSurface |
| Called by | 0x44aed7 SettlementPictureMake |
| Data | none |
| Tests |  |

## What it does

Makes the settlement picture the current drawing surface (pixels, row table 0x576868, width, height, row step = width; the surface number 0x4d2d80 is not written), sets the drawing clip box to the whole picture (0x439eda(0, 0, width, height)) and the column clip box of the column draw to 0, 0, width, height (UI U9.2 .83271).

## Pseudocode

```
frame push ebp; mov ebp, esp                                  ; 0x449a6a-0x449a6b
# the settlement picture becomes the current surface; the current surface number 0x4d2d80 is not written
ptr[0x4d2d6c] = ptr[0x480a70]     # current surface pixels = the settlement picture buffer ; 0x449a6d-0x449a72
ptr[0x4d2d70] = 0x576868     # current surface row table = the settlement picture's row start table (the address itself) ; 0x449a77
i32[0x4d2d74] = i32[0x577f74]     # current surface width = settlement picture width ; 0x449a81-0x449a86
i32[0x4d2d78] = i32[0x577f78]     # current surface height = settlement picture height ; 0x449a8b-0x449a90
i32[0x4d2d7c] = i32[0x577f74]     # current surface row step = settlement picture width (read again) ; 0x449a95-0x449a9a
ClipBoxSetInsideSurface 0x439eda(0, 0, i32[0x4d2d74], i32[0x4d2d78])     # drawing clip box 0x4dce9c-0x4dcea8 = the whole picture ; 0x449a9f-0x449aaf
i32[0x4d1e58] = 0     # column clip box left ; 0x449ab4-0x449ab6
i32[0x4d1e5c] = 0     # column clip box top ; 0x449abb-0x449abd
i32[0x4d1e60] = i32[0x4d2d74]     # column clip box right = picture width (one past the last column) ; 0x449ac2-0x449ac7
i32[0x4d1e64] = i32[0x4d2d78]     # column clip box bottom = picture height (one past the last row) ; 0x449acc-0x449ad1
frame pop ebp; ret                                             ; 0x449ad6-0x449ad7
```
