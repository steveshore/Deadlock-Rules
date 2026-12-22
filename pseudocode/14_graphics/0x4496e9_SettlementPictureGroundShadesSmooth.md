# 0x4496e9 SettlementPictureGroundShadesSmooth
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4496e9 |
| Name | SettlementPictureGroundShadesSmooth |
| Range | 0x4496e9-0x4497d7 238 sha256:87b20d9b23e83554fe281fd5d9e7b75ad985a56d61204ad3d8b53828325fd89c |
| System | 14 |
| File | 14_graphics/0x4496e9_SettlementPictureGroundShadesSmooth.md |
| Status | written |
| Build order | 4 |
| Tracker | 1625 |
| Rules | UI U9.2 + F37.10 |
| Arguments | cdecl, no arguments |
| Returns | none (eax holds height - 1) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (1,024 signed 32-bit byte offsets of the rows from the pixels, made by 0x439d1e); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4d2d7c:i32 current surface row step (bytes from one row to the next: the width for top-down rows, minus the width for bottom-up rows); 0x577c68-0x577f68:i32 noise table (192 values 0 to 127 made by 0x448f63; entries 0 to 100 are read here); 0x577f68:i32 noise index; current surface pixels of rows 0 to height - 1, columns 0 to width - 1 (u8 palette index: color ramp in bits 0xf8, shade in bits 0 to 2) |
| Writes | 0x577f68:i32 noise index (set to draw & 0x3f at the start of each row, then 1 more per pixel, back to 0 when it reaches 101); current surface pixels of rows 1 to height - 2, columns 1 to width - 2 (shade bits 0 to 2 replaced, ramp kept) |
| Random | first generator xN @0x44971d loop |
| Calls | 0x44e7fa SoundTick; 0x440696 FirstGeneratorNext |
| Called by | 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x4496e9-01 |

## What it does

Smooths the shades of the ground picture on the current surface in place: for each pixel of rows 1 to height - 2 and columns 1 to width - 2, row by row and left to right, the shade (palette index bits 0 to 2) becomes (11 x its own shade + the shades of its left, right, above and below neighbors + the low 3 bits of the next noise table entry 0x577c68) / 16, 0 to 7 (a sum of 0 to 112 shifted right by 4), and the color ramp (bits 0xf8) is kept. The left and above neighbors are read after they were smoothed; each row starts the noise index 0x577f68 at one draw of the first generator & 0x3f (0 to 63), and the index goes back to 0 when it reaches 101.

## How it is used

Called by the ground builder 0x449bd3 after every patch is drawn, when Settlement Detail 0x47fad8 is Medium or High (3 or more), for the settlement and battle ground pictures (spec F37.10 .409912, UI .123787). Draw order: one draw of the first generator 0x440696 per row, at the start of the row, rows 1 to height - 2 in order (height - 2 draws); before that draw in rows 256, 512, ... the callee SoundTick 0x44e7fa runs and may itself draw once from the first generator through 0x44f5a3; nothing else it calls draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x4496e9-0x4496f1
i32 row = 1     # local_0x4; rows 1 to height - 2, the edge rows stay as they are ; 0x4496f2
while row < i32[0x4d2d78] - 1 (signed)     # current surface height; tested before each pass (the jump at 0x4496f9 goes to the test first) ; 0x4496f9, 0x4497c1-0x4497ca
{
    if trunc8(row) == 0     # low byte of the row only: rows 256, 512, ... ; 0x4496fe-0x449702
    {
        SoundTick 0x44e7fa(0)     # feeds the sound stream; through 0x44f5a3 it may draw once from the first generator ; 0x449704-0x449706
    }
    ptr pixel = ptr[0x4d2d6c] + i32[ptr[0x4d2d70] + row * 4] + 1     # current surface pixels + the row's offset from the row table: column 1 of the row ; 0x44970b-0x44971c
    i32 draw = FirstGeneratorNext 0x440696()     # one draw per row, 0 to 32,767 ; 0x44971d
    i32[0x577f68] noise_index = draw & 0x3f     # the row's noise starts at table entry 0 to 63 ; 0x449722-0x449725
    i32 column = 1     # columns 1 to width - 2, the edge columns stay as they are ; 0x44972a
    while column < i32[0x4d2d74] - 1 (signed)     # current surface width; tested before each pass (the jump at 0x44972f goes to the test first) ; 0x44972f, 0x4497b0-0x4497b8
    {
        u8 center = u8[pixel]                                        ; 0x449731
        u8 left = u8[pixel - 1]     # already smoothed in this pass (column 0 at column 1) ; 0x449733
        u8 right = u8[pixel + 1]     # local_0x5; not yet smoothed ; 0x449736-0x449739
        u8 below = u8[pixel + i32[0x4d2d7c]]     # local_0x6; row + 1 (the signed row step), not yet smoothed ; 0x44973c-0x449745
        u8 above = u8[pixel - i32[0x4d2d7c]]     # local_0x7; row - 1, already smoothed in the pass before (row 0 at row 1) ; 0x449748-0x449752
        i32 sum = (zx8(center) & 7) * 11 + (zx8(left) & 7) + (zx8(right) & 7) + (zx8(below) & 7) + (zx8(above) & 7)     # the shades only, whatever the neighbor's ramp; imul keeps the low 32 bits; 0 to 105 ; 0x449755-0x449778
        i32 entry = i32[0x577f68]     # noise index ; 0x44977a
        i32[0x577f68] = entry + 1                                    ; 0x449780
        sum = sum + (i32[0x577c68 + entry * 4] & 7)     # noise table entry (0 to 127, made by 0x448f63), its low 3 bits 0 to 7; sum 0 to 112 ; 0x449786-0x449790
        if i32[0x577f68] >= 101 (signed), i32[0x577f68] = 0     # so only entries 0 to 100 are read ; 0x449792-0x44979d
        u8[pixel] = (center & 0xf8) | trunc8(sum >> 4)     # sar 4 rounds toward minus infinity; sum is not negative, so the new shade is sum / 16, 0 to 7; the color ramp (bits 0xf8) is kept ; 0x4497a3-0x4497ac
        column = column + 1                                          ; 0x4497ae
        pixel = pixel + 1                                            ; 0x4497af
    }
    row = row + 1                                                    ; 0x4497be
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret     # eax holds height - 1 ; 0x4497d0-0x4497d6
```
