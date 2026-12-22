# 0x43e9e9 WorldPictureLandAndSeaColorsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43e9e9 |
| Name | WorldPictureLandAndSeaColorsSet |
| Range | 0x43e9e9-0x43ea14 43 sha256:ad848f43bbe90ddf85054abdfd0ddaaab074e1cffbd88c08e949202e2f729693 |
| System | 14 |
| File | 14_graphics/0x43e9e9_WorldPictureLandAndSeaColorsSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1336 |
| Rules | UI U4.6 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4dd880:ptr world picture height map (signed 16-bit values, one per pixel); 0x4dd87c:ptr world picture color map (one palette byte per pixel); 0x4dd88c:i32 world picture pixel count (width x 32 times height x 32) |
| Writes | every byte of the color map (through 0x4dd87c): 0x40 or 0x30 |
| Random | none |
| Calls | none |
| Called by | 0x43f115 WorldPictureMake |
| Data | none |
| Tests | T3-0x43e9e9-01 |

## What it does

Sets every pixel of the world picture's color map from its height: 0x40 (sea) where the height is 0 or less (signed), 0x30 (land) elsewhere.

## Pseudocode

```
// no frame: no arguments, no saved registers
ptr height_pixel = u32[0x4dd880] height map     # signed 16-bit values, one per pixel ; 0x43e9e9
ptr color_pixel = u32[0x4dd87c] color map     # one palette byte per pixel ; 0x43e9ef
i32 index = 0                                                    ; 0x43e9f4-0x43e9f6
while index < i32[0x4dd88c] picture pixel count (signed)     # tested at the start of each pass ; 0x43ea0b-0x43ea11
{
    if i16[height_pixel] <= 0 (signed)                           ; 0x43e9f8-0x43e9fc
    {
        u8[color_pixel] = 0x40     # sea                        ; 0x43e9fe-0x43ea01
    }
    else
    {
        u8[color_pixel] = 0x30     # land                       ; 0x43ea03
    }
    height_pixel = height_pixel + 2                              ; 0x43ea06
    color_pixel = color_pixel + 1                              ; 0x43ea09
    index = index + 1                                            ; 0x43ea0a
}
frame ret                                                        ; 0x43ea13
```
