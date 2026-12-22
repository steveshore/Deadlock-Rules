# 0x439a14 PaletteLogicalBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439a14 |
| Name | PaletteLogicalBuild |
| Range | 0x439a14-0x439b2c 280 sha256:a7e10f56ace0678d0cf5969c01f2d5307e0afb4013937c6dcce77a3807f38105 |
| System | 14 |
| File | 14_graphics/0x439a14_PaletteLogicalBuild.md |
| Status | written |
| Build order | 0 |
| Tracker | 1232 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4afbf0-0x4afff0:u8 live palette table, 256 entries of blue, green, red, fourth byte; 0x4d2d1c:u8, 0x4d2d1d:u8, 0x4d2d1e:u8 system static colors (20 entries of red, green, blue, flags at 0x4d2d1c-0x4d2d6c, indexed); 0x4dd8f4:u32 screen color planes (GetDeviceCaps 14); 0x4dd8f8:u32 screen bits a pixel (GetDeviceCaps 12) |
| Writes | 0x47d520-0x47d924:u8 logical palette (+0 version, +2 entry count, +4 256 entries of red, green, blue, flags; only the entries are written here); 0x4afbf0:u8 live palette table entries 0 to 9 and 246 to 255 (blue, green, red, fourth byte), and entries 0 and 255 (blue, green, red) when the screen test holds |
| Random | none |
| Calls | none |
| Called by | 0x439b2c PaletteRebuild |
| Data | palette.csv |
| Tests |  |

## What it does

Copies the 256 entries of the live table 0x4afbf0 (blue, green, red) into the logical palette 0x47d520 (red, green, blue) with flags 5; then puts the 20 system static colors into entries 0 to 9 and 246 to 255 of both, with flags and fourth byte 0. Unless the screen has 1 color plane at 8 bits a pixel, it then sets table entry 0 black and entry 255 white, while its logical-palette writes of that step go to entry 10 (the loop counter's end value), black and then white.

## How it is used

Called by the palette rebuild 0x439b2c (0x439b64) before CreatePalette.

## Pseudocode

```
frame push ebx; push esi                                        ; 0x439a14-0x439a15
ptr logical_palette = 0x47d520     # 0x47d520 logical palette: +0 version, +2 entry count, +4 256 entries of red, green, blue, flags ; 0x439a16
ptr table = 0x4afbf0     # 0x4afbf0 live palette table, 256 entries of blue, green, red, fourth byte ; 0x439a1b
# 1. every entry of the table into the logical palette, flags 5 (reserved for animation, never mapped onto another entry)
i32 entry = 0                                                   ; 0x439a20
while entry < 0x100 (signed)     # tested at the end of each pass; the first pass always runs ; 0x439a3f-0x439a44
{
    u8[logical_palette + entry * 4 + 4] = u8[table + entry * 4 + 2]     # red ; 0x439a22-0x439a26
    u8[logical_palette + entry * 4 + 5] = u8[table + entry * 4 + 1]     # green ; 0x439a2a-0x439a2e
    u8[logical_palette + entry * 4 + 6] = u8[table + entry * 4]     # blue ; 0x439a32-0x439a35
    u8[logical_palette + entry * 4 + 7] = 5     # flags ; 0x439a39
    entry = entry + 1                                           ; 0x439a3e
}
# 2. the 20 system static colors (0x4d2d1c, 20 entries of red, green, blue, flags, read at start-up) into entries 0 to 9 and 246 to 255 of both, flags and fourth byte 0
i32 low_entry = 0                                               ; 0x439a46
i32 high_entry = 0xff                                           ; 0x439a48
while low_entry < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x439ad0-0x439ad3
{
    u8 red = u8[0x4d2d1c + low_entry * 4]     # 0x4d2d1c system static colors, red ; 0x439a4d
    u8[logical_palette + low_entry * 4 + 4] = red               ; 0x439a54
    u8[table + low_entry * 4 + 2] = red                         ; 0x439a58
    u8 green = u8[0x4d2d1d + low_entry * 4]     # 0x4d2d1d green ; 0x439a5c
    u8[logical_palette + low_entry * 4 + 5] = green             ; 0x439a63
    u8[table + low_entry * 4 + 1] = green                       ; 0x439a67
    u8 blue = u8[0x4d2d1e + low_entry * 4]     # 0x4d2d1e blue ; 0x439a6b
    u8[logical_palette + low_entry * 4 + 6] = blue              ; 0x439a72
    u8[table + low_entry * 4] = blue                            ; 0x439a76
    u8[logical_palette + low_entry * 4 + 7] = 0     # flags ; 0x439a79-0x439a7b
    u8[table + low_entry * 4 + 3] = 0     # fourth byte ; 0x439a7f
    # high_entry = 255 - low_entry takes static color 19 - low_entry (system entry 255 - low_entry)
    red = u8[0x4d2d1c + (0x13 - low_entry) * 4]                 ; 0x439a83-0x439a8a
    u8[logical_palette + high_entry * 4 + 4] = red              ; 0x439a91
    u8[table + high_entry * 4 + 2] = red                        ; 0x439a95
    green = u8[0x4d2d1d + (0x13 - low_entry) * 4]               ; 0x439a99-0x439aa0
    u8[logical_palette + high_entry * 4 + 5] = green            ; 0x439aa7
    u8[table + high_entry * 4 + 1] = green                      ; 0x439aab
    blue = u8[0x4d2d1e + (0x13 - low_entry) * 4]                ; 0x439aaf-0x439ab6
    u8[logical_palette + high_entry * 4 + 6] = blue             ; 0x439abd
    u8[table + high_entry * 4] = blue                           ; 0x439ac1
    u8[logical_palette + high_entry * 4 + 7] = 0     # flags ; 0x439ac4-0x439ac6
    u8[table + high_entry * 4 + 3] = 0     # fourth byte ; 0x439aca
    low_entry = low_entry + 1                                   ; 0x439ace
    high_entry = high_entry - 1                                 ; 0x439acf
}
# 3. unless the screen has 1 color plane at 8 bits a pixel: table entry 0 black and entry 255 white
if u32[0x4dd8f4] != 1 or u32[0x4dd8f8] != 8     # 0x4dd8f4 screen color planes (GetDeviceCaps 14), 0x4dd8f8 screen bits a pixel (GetDeviceCaps 12) ; 0x439ad9-0x439ae9
{
    # low_entry is 10 here (the loop's end value): the logical palette lines write entry 10, not entry 0 or 255
    u8[logical_palette + low_entry * 4 + 4] = 0                 ; 0x439aeb-0x439aed
    u8[table + 2] = 0     # entry 0 red ; 0x439af1
    u8[logical_palette + low_entry * 4 + 5] = 0                 ; 0x439af4-0x439af6
    u8[table + 1] = 0     # entry 0 green ; 0x439afa
    u8[logical_palette + low_entry * 4 + 6] = 0                 ; 0x439afd-0x439aff
    u8[table] = 0     # entry 0 blue ; 0x439b03
    u8[logical_palette + low_entry * 4 + 4] = 0xff              ; 0x439b05-0x439b07
    u8[table + 0x3fe] = 0xff     # entry 255 red ; 0x439b0b
    u8[logical_palette + low_entry * 4 + 5] = 0xff              ; 0x439b11-0x439b13
    u8[table + 0x3fd] = 0xff     # entry 255 green ; 0x439b17
    u8[logical_palette + low_entry * 4 + 6] = 0xff              ; 0x439b1d-0x439b1f
    u8[table + 0x3fc] = 0xff     # entry 255 blue ; 0x439b23
}
frame pop esi; pop ebx; ret                                     ; 0x439b29-0x439b2b
```
