# 0x4497d7 SettlementPictureGroundRampEdgesClean
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4497d7 |
| Name | SettlementPictureGroundRampEdgesClean |
| Range | 0x4497d7-0x449a6a 659 sha256:965bd7267f020952cfafeae26fe35f204ce42220ebca92fd1dc75cbac304c2ca |
| System | 14 |
| File | 14_graphics/0x4497d7_SettlementPictureGroundRampEdgesClean.md |
| Status | written |
| Build order | 4 |
| Tracker | 1626 |
| Rules | UI U9.2 + F37.10 |
| Arguments | cdecl, no arguments |
| Returns | none (eax holds height - 2) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (1,024 signed 32-bit byte offsets of the rows from the pixels, made by 0x439d1e); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4d2d7c:i32 current surface row step (bytes from one row to the next: the width for top-down rows, minus the width for bottom-up rows); current surface pixels of rows 0 to height - 1, columns 0 to width - 2 (u8 palette index: color ramp in bits 0xf8, shade in bits 0 to 2) |
| Writes | current surface pixels of rows 1 to height - 2, columns 1 to width - 3 (ramp bits 0xf8 replaced when the test passes, shade bits 0 to 2 kept) |
| Random | none |
| Calls | 0x44e7fa SoundTick |
| Called by | 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x4497d7-01 |

## What it does

Cleans the color ramp edges of the ground picture on the current surface in place, with a 3 x 3 window of ramps (palette index & 0xf8) slid along each row: for each pixel of rows 1 to height - 2 and columns 1 to width - 3, a center of ramp 0x40, 0x10 or 0x20 with 5 or more of its 8 neighbors in another ramp takes the ramp of its upper-left neighbor; any other center with 5 or more neighbors of ramp 0x40, else 0x10, else 0x20 takes that ramp; the shade (bits 0 to 2) is kept. The window is not reloaded at the start of a row, so at column 1 its top two rows' left and middle columns still hold columns width - 3 and width - 2 of the row before (columns 1 and 2 of rows 0 and 1 for row 1), and the center tested there is the pixel at column width - 2 (column 2 for row 1).

## How it is used

Called by the ground builder 0x449bd3 after 0x4496e9 when Settlement Detail 0x47fad8 is High (4), for the settlement and battle ground pictures (spec F37.10 .409912, UI .123977). Draw order: it draws nothing itself; the callee SoundTick 0x44e7fa, run at passes 0, 256, 512, ... (rows 1, 257, 513, ...), may draw once from the first generator through 0x44f5a3.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2c; push ebx; push esi; push edi ; 0x4497d7-0x4497df
# The window is 3 x 3 ramps (palette index & 0xf8) of rows pass to pass + 2: top_left top_middle top_right, middle_left center middle_right, bottom_left bottom_middle bottom_right. The pixel written is row pass + 1, column column.
ptr row_pointer = ptr[0x4d2d6c] + i32[ptr[0x4d2d70] + 0]     # local_0x1c; current surface pixels + row 0's offset: row 0, column 0 ; 0x4497e0-0x4497ed
i32 center = zx8(u8[row_pointer + 1]) & 0xf8     # ebx; row 0, column 1 ; 0x4497f0-0x4497f6
i32 middle_right = zx8(u8[row_pointer + 2]) & 0xf8     # esi; row 0, column 2 ; 0x4497fc-0x449807
row_pointer = row_pointer + i32[0x4d2d7c]     # current surface row step (signed): row 1, column 0 ; 0x449809-0x44980e
i32 bottom_middle = zx8(u8[row_pointer + 1]) & 0xf8     # edi; row 1, column 1 ; 0x449811-0x44981c
i32 bottom_right = zx8(u8[row_pointer + 2]) & 0xf8     # local_0x18; row 1, column 2 ; 0x44981e-0x449829
# these four stand where the passes below expect the last window of the pass before: columns 1 and 2, not 0 and 1
i32 pass = 0     # local_0x20; the pixel row written is pass + 1 ; 0x44982c-0x44982e
while pass < i32[0x4d2d78] - 2 (signed)     # current surface height; rows 1 to height - 2 are written; tested before each pass (the jump at 0x449831 goes to the test first) ; 0x449831, 0x449a52-0x449a5d
{
    if trunc8(pass) == 0     # low byte only: passes 0, 256, 512, ... ; 0x449836-0x44983a
    {
        SoundTick 0x44e7fa(0)     # feeds the sound stream; through 0x44f5a3 it may draw once from the first generator ; 0x44983c-0x44983e
    }
    ptr target = row_pointer + 1     # local_0x24; row pass + 1, column 1 ; 0x449843-0x449847
    ptr top_pointer = row_pointer - i32[0x4d2d7c] + 1     # local_0x28; row pass, column 1 ; 0x44984a-0x449854
    row_pointer = row_pointer + i32[0x4d2d7c]     # row pass + 2, column 0 ; 0x449857-0x44985c
    # the window moves down one row, keeping the two left-hand columns of the pass before's last window (columns width - 3 and width - 2), not columns 0 and 1
    i32 top_middle = center     # local_0x8 ; 0x44985f
    i32 top_right = middle_right     # local_0xc ; 0x449862
    center = bottom_middle                                           ; 0x449865
    middle_right = bottom_right                                      ; 0x449867
    bottom_middle = zx8(u8[row_pointer]) & 0xf8     # row pass + 2, column 0 ; 0x44986a-0x449874
    bottom_right = zx8(u8[row_pointer + 1]) & 0xf8     # row pass + 2, column 1 ; 0x449876-0x449881
    i32 column = 1     # local_0x2c; columns 1 to width - 3 are written ; 0x449884
    while column < i32[0x4d2d74] - 2 (signed)     # current surface width; tested before each pass (the jump at 0x44988b goes to the test first) ; 0x44988b, 0x449a3e-0x449a49
    {
        top_pointer = top_pointer + 1     # row pass, column + 1 ; 0x449890
        i32 top_left = top_middle     # local_0x4 ; 0x449893-0x449896
        i32 middle_left = center     # local_0x10 ; 0x449899
        i32 bottom_left = bottom_middle     # local_0x14 ; 0x44989c
        top_middle = top_right                                       ; 0x44989f-0x4498a2
        center = middle_right                                        ; 0x4498a5
        bottom_middle = bottom_right                                 ; 0x4498a7
        top_right = zx8(u8[top_pointer]) & 0xf8     # row pass, column + 1: written in the pass before ; 0x4498aa-0x4498b4
        middle_right = zx8(u8[top_pointer + i32[0x4d2d7c]]) & 0xf8     # row pass + 1, column + 1: not yet written in this pass ; 0x4498b7-0x4498c8
        bottom_right = zx8(u8[top_pointer + i32[0x4d2d7c] * 2]) & 0xf8     # row pass + 2, column + 1 ; 0x4498ca-0x4498db
        if center == 0x40 or center == 0x10 or center == 0x20     # one of the three ramps cleaned ; 0x4498de-0x4498eb
        {
            i32 differ = 0                                           ; 0x4498ed
            if top_left != center, differ = differ + 1               ; 0x4498ef-0x4498f4
            if top_middle != center, differ = differ + 1             ; 0x4498f5-0x4498fa
            if top_right != center, differ = differ + 1              ; 0x4498fb-0x449900
            if middle_left != center, differ = differ + 1            ; 0x449901-0x449906
            if middle_right != center, differ = differ + 1           ; 0x449907-0x44990b
            if bottom_left != center, differ = differ + 1            ; 0x44990c-0x449911
            if bottom_middle != center, differ = differ + 1          ; 0x449912-0x449916
            if bottom_right != center, differ = differ + 1           ; 0x449917-0x44991c
            if differ >= 5 (signed)                                  ; 0x44991d-0x449920
            {
                u8[target] = (u8[target] & 7) | trunc8(top_left)     # the upper-left ramp; the shade is kept ; 0x449926-0x449932
            }
            jump past the else part                                  ; 0x449934
        }
        else
        {
            i32 count_10 = 0     # edx ; 0x449939
            i32 count_40 = 0     # ecx ; 0x44993b
            i32 count_20 = 0     # eax ; 0x44993d
            if top_left == 0x40, count_40 = count_40 + 1; else if top_left == 0x10, count_10 = count_10 + 1; else if top_left == 0x20, count_20 = count_20 + 1 ; 0x44993f-0x449957
            if top_middle == 0x40, count_40 = count_40 + 1; else if top_middle == 0x10, count_10 = count_10 + 1; else if top_middle == 0x20, count_20 = count_20 + 1 ; 0x449958-0x449970
            if top_right == 0x40, count_40 = count_40 + 1; else if top_right == 0x10, count_10 = count_10 + 1; else if top_right == 0x20, count_20 = count_20 + 1 ; 0x449971-0x449989
            if middle_left == 0x40, count_40 = count_40 + 1; else if middle_left == 0x10, count_10 = count_10 + 1; else if middle_left == 0x20, count_20 = count_20 + 1 ; 0x44998a-0x4499a2
            if middle_right == 0x40, count_40 = count_40 + 1; else if middle_right == 0x10, count_10 = count_10 + 1; else if middle_right == 0x20, count_20 = count_20 + 1 ; 0x4499a3-0x4499b8
            if bottom_left == 0x40, count_40 = count_40 + 1; else if bottom_left == 0x10, count_10 = count_10 + 1; else if bottom_left == 0x20, count_20 = count_20 + 1 ; 0x4499b9-0x4499d1
            if bottom_middle == 0x40, count_40 = count_40 + 1; else if bottom_middle == 0x10, count_10 = count_10 + 1; else if bottom_middle == 0x20, count_20 = count_20 + 1 ; 0x4499d2-0x4499e7
            if bottom_right == 0x40, count_40 = count_40 + 1; else if bottom_right == 0x10, count_10 = count_10 + 1; else if bottom_right == 0x20, count_20 = count_20 + 1 ; 0x4499e8-0x449a00
            if count_40 >= 5 (signed)                                ; 0x449a01-0x449a04
            {
                u8[target] = (u8[target] & 7) | 0x40     # the shade is kept ; 0x449a06-0x449a0f
                jump past the other tests                            ; 0x449a12
            }
            else if count_10 >= 5 (signed)                           ; 0x449a14-0x449a17
            {
                u8[target] = (u8[target] & 7) | 0x10                 ; 0x449a19-0x449a22
                jump past the other test                             ; 0x449a25
            }
            else if count_20 >= 5 (signed)                           ; 0x449a27-0x449a2a
            {
                u8[target] = (u8[target] & 7) | 0x20                 ; 0x449a2c-0x449a35
            }
        }
        column = column + 1                                          ; 0x449a38
        target = target + 1                                          ; 0x449a3b
    }
    pass = pass + 1                                                  ; 0x449a4f
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     # eax holds height - 2 ; 0x449a63-0x449a69
```
