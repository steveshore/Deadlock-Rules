# 0x43e85b WorldPictureColorBandOfHeightAndSlope
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43e85b |
| Name | WorldPictureColorBandOfHeightAndSlope |
| Range | 0x43e85b-0x43e88c 49 sha256:4b04c8d48c4e2f3f17a787ca09b2cb1fe8a8efcb5b60859b32af6dd8fb26d816 |
| System | 14 |
| File | 14_graphics/0x43e85b_WorldPictureColorBandOfHeightAndSlope.md |
| Status | written |
| Build order | 0 |
| Tracker | 1334 |
| Rules | UI U4.6 |
| Arguments | stdcall ret 8; height:i32@[ebp+8] (the pixel's height, raised by 32 to 39 on some band-0x38 pixels for this step); slope_length:i32@[ebp+0xc] (the slope length kept in 0x4dd890 by 0x43e88c) |
| Returns | i32@eax the color band for the pixel: 0x40 for a height below 0, 0x10 for a height of 640 or more, 0x20 for a slope length over 100, else 0 (keep the band from the earlier steps) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43ea14 WorldPictureShadesMake |
| Data | none |
| Tests | T3-0x43e85b-01 |

## What it does

Gives the world picture's shading step the color band of one pixel: sea (0x40) below height 0, 0x10 at height 640 or more, 0x20 where the slope length is over 100, and 0 (keep the pixel's band) otherwise; the tests are signed and taken in that order.

## How it is used

Called once per pixel by the shading step 0x43ea14 (UI U4.6) with the pixel's height and the slope length 0x4dd890 that 0x43e88c has just set; a result of 0 keeps the band of the color map, any other replaces it.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43e85b-0x43e85c
i32 height = argument 1                                          ; 0x43e85e
i32 band = 0     # 0 = keep the pixel's band from the earlier steps ; 0x43e861
if height < 0 (signed)                                           ; 0x43e863-0x43e865
{
    band = 0x40     # sea                                        ; 0x43e867-0x43e86c
}
else if height >= 0x280 (signed)     # 640 or more               ; 0x43e86e-0x43e874
{
    band = 0x10                                                  ; 0x43e876-0x43e87b
}
else if i32 argument 2 slope_length > 0x64 (signed)     # over 100 ; 0x43e87d-0x43e881
{
    band = 0x20                                                  ; 0x43e883
}
return band; frame pop ebp; ret 8                                ; 0x43e888-0x43e889
```
