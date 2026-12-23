# 0x43ea14 WorldPictureShadesMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ea14 |
| Name | WorldPictureShadesMake |
| Range | 0x43ea14-0x43eba3 399 sha256:8a20ad7edcbc0038fd6d90f1c39e59f050485aadf578dd949dd3d36bc5ffedd3 |
| System | 14 |
| File | 14_graphics/0x43ea14_WorldPictureShadesMake.md |
| Status | written |
| Build order | 9 |
| Tracker | 1337 |
| Rules | UI U4.6 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4d2d10:u32 progress box window (dialog 9850); 0x4dd87c:ptr world picture color map (one palette byte per pixel; band = byte & 0xf8); 0x4dd880:ptr world picture height map (signed 16-bit values, one per pixel: the pixel, the pixel two columns right, the pixel two rows up); 0x4dd884:i32 world picture height in pixels; 0x4dd888:i32 world picture row length in pixels; 0x4dd890:i32 slope length of the last land pixel shaded (set by 0x43e88c, passed to 0x43e85b) |
| Writes | 0x4dd894:i32 shadow horizon of the current row (set to 0 at each row start; 0x43e88c then moves it); every color map byte (through 0x4dd87c): band \| shade |
| Random | second generator xN @0x43eaa4,0x43eab5,0x43eb57 loop |
| Calls | 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x465a5b; 0x454266 VideoTick; 0x4636fc SecondGeneratorNext; 0x43e88c WorldPicturePixelShadeAndShadow; 0x43e85b WorldPictureColorBandOfHeightAndSlope |
| Called by | 0x43f115 WorldPictureMake |
| Data | none |
| Tests | T3-0x43ea14-01 |

## What it does

Shades the world picture: row by row from the top, each row from the right edge to the left with the shadow horizon 0x4dd894 reset to 0, every pixel gets its shade 0 to 7 from 0x43e88c(height, the height two columns right or its own at the right edge, the height two rows up or its own in the top two rows) and its band from 0x43e85b(height, slope length 0x4dd890) or, when that gives 0, from its own color byte & 0xf8; the byte becomes band | shade. A pixel of band 0x38 has, when a draw % 6 is 0, draw % 8 + 32 added to its own height for this step only (its right and up neighbors are always read from the height map), and a pixel given band 0x20 with a shade over 2 loses draw % 2; each % is the signed remainder of a draw of 0 to 2^31 - 1.

## How it is used

The fifth step of the world picture 0x43f115 (UI U4.6 .147337), after 'Scanning Terrain' and before the rivers 0x43e5b1. Every 16 pixel rows it runs the quit check 0x438944 (returning at once when the quit flag is set) and puts 100 x row / height (signed, rounding toward zero) into the progress bar; every pixel row it runs the movie tick 0x454266. Draw order per pixel, right to left: for band 0x38 the 1-in-6 draw (0x43eaa4) and, when it hits, the bump draw (0x43eab5); then the draws of 0x43e88c (one for water, height 0 or less; two for land, the up difference then the right difference); then, for band 0x20 with a shade over 2, the darkening draw (0x43eb57); 0x43e85b, 0x438944, 0x454266 and SetDlgItemInt draw nothing from this generator (0x454266 can draw idle clips from the first generator, 0x42aafe, 0x42ab43).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx, esi, edi    ; 0x43ea14-0x43ea1c
i32 y = 0     # pixel row                                        ; 0x43ea1d
while y < i32[0x4dd884] world picture height in pixels (signed)     # tested at the start of each pass (the jump at 0x43ea1f enters at the test) ; 0x43ea1f, 0x43eb90-0x43eb96
{
    if (y & 0xf) == 0     # every 16 pixel rows: quit check and progress bar ; 0x43ea24-0x43ea2a
    {
        if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0     # quit check: message pump, then the quit flag 0x4dd918 (Cancel) ; 0x43ea2c-0x43ea31
        {
            return     # leave at once, through the frame line at the end ; 0x43ea33
        }
        i32 bar = lower32(y * 0x64) / i32[0x4dd884] picture height     # 0 to 100%; signed, rounds toward zero, quotient kept ; 0x43ea3b-0x43ea3f
        SetDlgItemInt 0x465a5b(u32[0x4d2d10] progress box window, 0xc, bar, 0)     # control 12, the bar; not signed ; 0x43ea39, 0x43ea45-0x43ea4e
    }
    VideoTick 0x454266()     # every pixel row: keeps the progress box's movie running ; 0x43ea53
    i32[0x4dd894] shadow_horizon = 0     # the shadow line starts each row at 0 ; 0x43ea58-0x43ea5a
    i32 x = i32[0x4dd888] row width in pixels - 1     # each row from right to left ; 0x43ea5f-0x43ea65
    if x >= 0 (signed)                                           ; 0x43ea66-0x43ea68
    {
        while x >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43eb86-0x43eb89
        {
            i32 height = sx16(i16[u32[0x4dd880] height map + (lower32(y * i32[0x4dd888]) + x) * 2])     # signed 64-bit product, lower 32 bits kept ; 0x43ea6e-0x43ea7e
            i32 band = zx8(u8[u32[0x4dd87c] color map + lower32(y * i32[0x4dd888]) + x]) & 0xf8     # the pixel's color band (the bits above the shade) ; 0x43ea82-0x43ea9b
            if band == 0x38                                      ; 0x43ea9e-0x43eaa2
            {
                i32 bump_chance_draw = SecondGeneratorNext 0x4636fc()     # made for every band-0x38 pixel ; 0x43eaa4
                if bump_chance_draw % 6 == 0     # signed division, remainder kept (0 to 5): 1 time in 6 ; 0x43eaa9-0x43eab3
                {
                    i32 bump_draw = SecondGeneratorNext 0x4636fc()     ; 0x43eab5
                    height = height + (bump_draw % 8 + 0x20)     # and 0x80000007 with the sign fix-up: signed remainder 0 to 7; height raised by 32 to 39 for this pixel's own shading only ; 0x43eaba-0x43eac9
                }
            }
            if x < i32[0x4dd888] row width - 2 (signed)          ; 0x43eacb-0x43ead5
            {
                i32 right_height = sx16(i16[u32[0x4dd880] height map + (lower32(y * i32[0x4dd888]) + x) * 2 + 4])     # the pixel two columns right, its stored (not raised) height ; 0x43ead7-0x43eaec
            }
            else
            {
                right_height = height     # the right edge: the pixel's own, raised height ; 0x43eaee
            }
            if y >= 2 (signed)                                   ; 0x43eaf0-0x43eaf3
            {
                i32 up_height = sx16(i16[u32[0x4dd880] height map + (lower32((y - 2) * i32[0x4dd888]) + x) * 2])     # the pixel two rows up; imul, lower 32 bits kept ; 0x43eaf5-0x43eb0b
            }
            else
            {
                up_height = height     # the top two rows: the pixel's own height ; 0x43eb0d
            }
            i32 shade = WorldPicturePixelShadeAndShadow 0x43e88c(height, right_height, up_height)     # 0 to 7; its own draws: one for water, two for land; sets 0x4dd890 for land and moves 0x4dd894 ; 0x43eb0f-0x43eb17
            i32 new_band = WorldPictureColorBandOfHeightAndSlope 0x43e85b(height, i32[0x4dd890] slope length)     # 0x40, 0x10, 0x20, or 0 to keep the band ; 0x43eb1a-0x43eb26
            if new_band == 0                                     ; 0x43eb29-0x43eb2b
            {
                band = zx8(u8[u32[0x4dd87c] color map + lower32(y * i32[0x4dd888]) + x]) & 0xf8     # the pixel's band read again (unchanged since the first read) ; 0x43eb2d-0x43eb49
            }
            else
            {
                band = new_band                                  ; 0x43eb26
                if band == 0x20 and shade > 2 (signed)     # steep slope band ; 0x43eb4b-0x43eb55
                {
                    i32 darken_draw = SecondGeneratorNext 0x4636fc()     ; 0x43eb57
                    shade = shade - darken_draw % 2     # and 0x80000001 with the sign fix-up: signed remainder 0 or 1 ; 0x43eb5c-0x43eb68
                }
            }
            u8[u32[0x4dd87c] color map + lower32(y * i32[0x4dd888]) + x] = trunc8(band) | trunc8(shade)     # 8-bit or: band + shade ; 0x43eb6b-0x43eb83
            x = x - 1                                            ; 0x43eb86
        }
    }
    y = y + 1                                                    ; 0x43eb8f
}
frame pop edi, esi, ebx; pop ecx; pop ecx; pop ebp; ret          ; 0x43eb9c-0x43eba2
```
