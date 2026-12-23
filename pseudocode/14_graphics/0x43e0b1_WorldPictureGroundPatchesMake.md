# 0x43e0b1 WorldPictureGroundPatchesMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43e0b1 |
| Name | WorldPictureGroundPatchesMake |
| Range | 0x43e0b1-0x43e296 485 sha256:f82fd06f9e2f1a86726cddede3a2572e34319eb8fb2eddb80257e31177b053e5 |
| System | 14 |
| File | 14_graphics/0x43e0b1_WorldPictureGroundPatchesMake.md |
| Status | written |
| Build order | 9 |
| Tracker | 1331 |
| Rules | UI U4.6 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x47f7a0:i32 patch color by pass (5 values: 0x20, 0x18, 0x28, 0x38, 0x48); 0x47f7b4-0x47f82c:i32 patch count by ground kind and pass (6 kinds x 5 passes, 20 bytes a kind); 0x47f82c-0x47f8a4:i32 patch size by ground kind and pass; 0x47f8a4-0x47f91c:i32 patch paint percent by ground kind and pass; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4d2d10:u32 progress box window (dialog 9850); 0x4ee5a3:i8 world cell + 0x5 ground kind (cells 0x4ee59e, 10 bytes, 400 a row) |
| Writes | none directly (the color map bytes through 0x43dfe8) |
| Random | second generator xN @0x43e187,0x43e1aa,0x43e1c9,0x43e1f5,0x43e21d loop |
| Calls | 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x465a5b; 0x454266 VideoTick; 0x4636fc SecondGeneratorNext; 0x43dfe8 WorldPictureRoundPatchMake |
| Called by | 0x43f115 WorldPictureMake |
| Data | none |
| Tests | T3-0x43e0b1-01 |

## What it does

Paints the ground patches on the world picture's color map: five passes (colors 0x20, 0x18, 0x28, 0x38, 0x48), each over the cell rows from the top and each row's cells from the left; per cell the ground kind gives a count, a size and a percent, up to twice an even draw halves the count (sar, at least 1) and doubles the size, then each patch is painted by 0x43dfe8 at x = draw % 64 + 32 x column - 16, y = draw % 64 + 32 x row - 16, with size = size / 2 + draw % (size / 2) and percent = percent / 2 + draw % (percent / 2), each / 2 rounding toward zero and each % the signed remainder of a draw of 0 to 2^31 - 1. Every second cell row it runs the quit check 0x438944 (returning at once when the quit flag is set) and puts 10 x row / height + 50 x pass / 5 + 50 (two signed divisions rounding toward zero) into the progress bar; at columns 0, 16 and 32 of every row it runs the movie tick 0x454266.

## How it is used

The fourth step of the world picture 0x43f115 (UI U4.6 .146559), after the land and sea colors 0x43e9e9 and before the shading step 0x43ea14. Draw order: per pass, row and cell (in that nesting), the halving draws (0x43e187: one, or two when the first is even; no third draw after two halvings), then per patch in turn x (0x43e1aa), y (0x43e1c9), size (0x43e1f5, only when size / 2 is not 0), percent (0x43e21d, only when percent / 2 is not 0), then the patch's own draws in 0x43dfe8, one per pixel of its square that lies inside the picture, row by row from the top, each row from the left; 0x438944, 0x454266 and SetDlgItemInt draw nothing from this generator (0x454266 can start an idle clip of the advisor, which draws from the first generator, 0x42aafe, 0x42ab43).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx, esi, edi   ; 0x43e0b1-0x43e0b9
i32 pass = 0     # 0 to 4: one pass per patch color             ; 0x43e0ba-0x43e0bc
while pass < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43e285-0x43e289
{
    i32 row = 0     # cell row                                   ; 0x43e0bf-0x43e0c1
    while row < sx8(i8[0x47fb6b]) world height in cells (signed)     # tested at the start of each pass (the jump at 0x43e0c4 enters at the test) ; 0x43e0c4, 0x43e272-0x43e27c
    {
        if (u8 row & 1) == 0     # every second cell row: quit check and progress bar ; 0x43e0c9-0x43e0cd
        {
            if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0     # quit check: message pump, then the quit flag 0x4dd918 (Cancel) ; 0x43e0cf-0x43e0d4
            {
                return     # leave at once, through the frame line at the end ; 0x43e0d6
            }
            i32 bar = lower32(row * 10) / sx8(i8[0x47fb6b]) world height in cells     # row + row, then x 5; signed, rounds toward zero, quotient kept ; 0x43e0de-0x43e0f2
            bar = bar + lower32(pass * 0x32) / 5 + 0x32     # 50 + 10 x pass + 10 x row / height; signed, rounds toward zero, quotient kept ; 0x43e0f4-0x43e102
            SetDlgItemInt 0x465a5b(u32[0x4d2d10] progress box window, 0xc, bar, 0)     # control 12, the bar; not signed ; 0x43e0dc, 0x43e105-0x43e10e
        }
        i32 column = 0     # cell column                         ; 0x43e113-0x43e115
        while column < sx8(i8[0x47fb6a]) world width in cells (signed)     # tested at the start of each pass (the jump at 0x43e118 enters at the test) ; 0x43e118, 0x43e25f-0x43e269
        {
            if (u8 column & 0xf) == 0     # columns 0, 16, 32 of every cell row ; 0x43e11d-0x43e121
            {
                VideoTick 0x454266()     # keeps the progress box's movie running ; 0x43e123
            }
            i32 kind = sx8(i8[0x4ee5a3 + lower32(row * 0x32) * 8 + column * 10])     # world cell + 5, ground kind 0 to 5 (cells 0x4ee59e, 10 bytes, 400 a row) ; 0x43e128-0x43e139
            i32 count = i32[0x47f7b4 + kind * 20 + pass * 4]     # patch count of the kind in this pass ; 0x43e13d-0x43e14a
            i32 size = i32[0x47f82c + kind * 20 + pass * 4]     # patch size ; 0x43e14d-0x43e15a
            i32 percent = i32[0x47f8a4 + kind * 20 + pass * 4]     # patch paint percent ; 0x43e15d-0x43e16d
            i32 halvings = 0                                     ; 0x43e170
            while true     # entered at the draw (jump 0x43e172); left by the two tests below ; 0x43e172
            {
                i32 halving_draw = SecondGeneratorNext 0x4636fc()     # first draw of the cell, 0 to 2^31 - 1 ; 0x43e187
                if halving_draw % 2 != 0, leave the loop     # and 0x80000001 with the sign fix-up: the signed remainder, 0 or 1; odd: stop ; 0x43e18c-0x43e19a
                count = count >> 1     # even: sar, rounds toward minus infinity ; 0x43e174
                if count == 0, count = 1     # so a count of 0 in the table also becomes 1 here ; 0x43e176-0x43e17a
                size = size + size                               ; 0x43e17f
                halvings = halvings + 1                          ; 0x43e181
                if halvings >= 2 (signed), leave the loop     # at most two halvings, and no third draw ; 0x43e182-0x43e185
            }
            i32 patch = 0                                        ; 0x43e19c-0x43e19e
            while patch < count (signed)     # tested at the start (0x43e1a1) and again after each patch (0x43e253) ; 0x43e1a1-0x43e1a4, 0x43e253-0x43e256
            {
                i32 x_draw = SecondGeneratorNext 0x4636fc()      ; 0x43e1aa
                i32 x = x_draw % 64 + (column << 5) + -0x10     # and 0x8000003f with the sign fix-up: signed remainder 0 to 63; 16 pixels before to 47 after the cell's left edge ; 0x43e1af-0x43e1c6
                i32 y_draw = SecondGeneratorNext 0x4636fc()      ; 0x43e1c9
                i32 y = y_draw % 64 + (row << 5) + -0x10     # signed remainder 0 to 63; 16 pixels before to 47 after the cell's top edge ; 0x43e1ce-0x43e1e5
                i32 half_size = size / 2     # sar with the sign fix-up: rounds toward zero ; 0x43e1e8-0x43e1ee
                if half_size != 0                                ; 0x43e1f1-0x43e1f3
                {
                    i32 size_draw = SecondGeneratorNext 0x4636fc()     # made only when size / 2 is not 0 ; 0x43e1f5
                    i32 size_extra = size_draw % half_size     # signed division, remainder kept: 0 to half_size - 1 ; 0x43e1fa-0x43e1fd
                }
                else
                {
                    size_extra = 0     # no draw                 ; 0x43e1ff
                }
                i32 patch_size = size_extra + size / 2     # size / 2 rounds toward zero (sar with the sign fix-up) ; 0x43e201-0x43e20c
                i32 half_percent = percent / 2     # rounds toward zero ; 0x43e20f-0x43e216
                if half_percent != 0                             ; 0x43e219-0x43e21b
                {
                    i32 percent_draw = SecondGeneratorNext 0x4636fc()     # made only when percent / 2 is not 0 ; 0x43e21d
                    i32 percent_extra = percent_draw % half_percent     # signed division, remainder kept: 0 to half_percent - 1 ; 0x43e222-0x43e227
                }
                else
                {
                    percent_extra = 0     # no draw              ; 0x43e229
                }
                i32 patch_percent = percent_extra + percent / 2     # rounds toward zero ; 0x43e22b-0x43e235
                WorldPictureRoundPatchMake 0x43dfe8(x, y, i32[0x47f7a0 + pass * 4] patch color, patch_size, patch_percent)     # its own draws: one per pixel of its square inside the picture ; 0x43e237-0x43e24b
                patch = patch + 1                                ; 0x43e250
            }
            column = column + 1                                  ; 0x43e25c
        }
        row = row + 1                                            ; 0x43e26f
    }
    pass = pass + 1                                              ; 0x43e282
}
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret              ; 0x43e28f-0x43e295
```
