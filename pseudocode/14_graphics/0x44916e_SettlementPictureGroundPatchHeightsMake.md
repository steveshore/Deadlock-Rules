# 0x44916e SettlementPictureGroundPatchHeightsMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44916e |
| Name | SettlementPictureGroundPatchHeightsMake |
| Range | 0x44916e-0x449506 920 sha256:1d28ad05009bd07ede920575bc9fea475d1897211836a6beb2f0000943f223cf |
| System | 14 |
| File | 14_graphics/0x44916e_SettlementPictureGroundPatchHeightsMake.md |
| Status | written |
| Build order | 0 |
| Tracker | 1623 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x14; column:i32@[ebp+8] (1 to 5, the pixel's column in the 7 x 7 window); row:i32@[ebp+0xc] (1 to 5, the pixel's row in the window); window_heights:ptr@[ebp+0x10] (the 49 32-bit heights of 0x4490a7, 7 per row); patch_heights:ptr@[ebp+0x14] (100 32-bit numbers out, 10 rows of 10, index row x 10 + column); detail:i32@[ebp+0x18] (Settlement Detail level 0x47fad8, 1 to 4) |
| Returns | none |
| Reads | window_heights[row x 7 + column] and its four neighbors (-7, -1, +1, +7):u32 through argument 3 |
| Writes | patch_heights[0..99]:u32 through argument 4 |
| Random | none |
| Calls | none |
| Called by | 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x44916e-01 |

## What it does

Fills the 10 x 10 patch for one world pixel with the pixel's own height; from detail 2 (Low) on, raises bands of the patch toward each higher neighbor: from the north and west edges inwards by difference / 2 (difference 2 or more), x 4 / 10 (3 or more), x 3 / 10 (4 or more), / 5 (5 or more) and / 10 (10 or more), and the same mirrored from the east and south edges, all divisions rounding toward zero and each amount added as the sign-extended low byte of the quotient. The south bands are tested on the south difference but take their amounts from the north difference (see Findings).

## How it is used

The ground builder 0x449bd3 calls it for each of the 5 x 5 pixels of a square's block (column and row 1 to 5 in the window of 0x4490a7), then 0x449506 for the colors and 0x448f8b to draw the patch as a 20 x 10 diamond.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx; push esi; push edi ; 0x44916e-0x449176
ptr patch_heights = argument 4     # 100 32-bit heights, 10 rows of 10, index = patch row x 10 + patch column ; 0x449177
i32 column = argument 1                                      ; 0x44917a
u32 center = u32[argument 3 + (argument 2 * 7 + column) * 4]     # the pixel's own height in the 7 x 7 window ; 0x44917d-0x44918c
i32 index = 0                                                ; 0x44918f
while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x449195-0x449198
    u32[patch_heights + index * 4] = center                  ; 0x449191
    index = index + 1                                        ; 0x449194
end
if argument 5 >= 2 (signed)     # detail Low or more; else straight to the frame exit ; 0x44919a-0x44919e
    u32 north = u32[argument 3 + (argument 2 * 7 + column) * 4 - 0x1c]     # one window row up ; 0x4491a4-0x4491b7
    u32 west = u32[argument 3 + (argument 2 * 7 + column) * 4 - 4]          # one window column left ; 0x4491ba-0x4491cd
    u32 east = u32[argument 3 + (argument 2 * 7 + column) * 4 + 4]          # one window column right ; 0x4491d0-0x4491e3
    u32 south = u32[argument 3 + (argument 2 * 7 + column) * 4 + 0x1c]      # one window row down ; 0x4491e6-0x4491f9
    i32 north_difference = north - center                    ; 0x4491fc-0x4491ff
    i32 west_difference = west - center                      ; 0x449201-0x449204
    i32 east_difference = east - center                      ; 0x449206-0x44920b
    i32 south_difference = south - center                    ; 0x44920e-0x449211
    // every amount below is added as the sign-extended low byte of the quotient (sx8 of trunc8)
    // north side: patch rows 0 to 4 (indexes 0 to 49), the edge row first
    if north_difference >= 2 (signed)                        ; 0x449213-0x449216
        i32 amount = north_difference / 2 (signed, rounds toward zero: sar, then jns over the adc, which adds the carry only when the value is negative)     # north_difference >= 2 here ; 0x449218-0x449221
        index = 0                                            ; 0x449224
        while index < 0xa (10; signed)     # tested at the end of each pass; the first pass always runs ; 0x44922e-0x449231
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x449226-0x44922a
            index = index + 1                                ; 0x44922d
        end
    end
    if north_difference >= 3 (signed)                        ; 0x449233-0x449236
        amount = (north_difference << 2) / 10 (signed, rounds toward zero; quotient kept) ; 0x449238-0x449247
        index = 0xa                                          ; 0x44924a
        while index < 0x14 (20; signed)     # tested at the end of each pass; the first pass always runs ; 0x449257-0x44925a
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44924f-0x449253
            index = index + 1                                ; 0x449256
        end
    end
    if north_difference >= 4 (signed)                        ; 0x44925c-0x44925f
        amount = (north_difference * 3) / 10 (signed, rounds toward zero; quotient kept) ; 0x449261-0x44926e
        index = 0x14                                         ; 0x449271
        while index < 0x1e (30; signed)     # tested at the end of each pass; the first pass always runs ; 0x44927e-0x449281
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x449276-0x44927a
            index = index + 1                                ; 0x44927d
        end
    end
    if north_difference >= 5 (signed)                        ; 0x449283-0x449286
        amount = north_difference / 5 (signed, rounds toward zero; quotient kept) ; 0x449288-0x449294
        index = 0x1e                                         ; 0x449297
        while index < 0x28 (40; signed)     # tested at the end of each pass; the first pass always runs ; 0x4492a4-0x4492a7
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44929c-0x4492a0
            index = index + 1                                ; 0x4492a3
        end
    end
    if north_difference >= 0xa (10; signed)                  ; 0x4492a9-0x4492ac
        amount = north_difference / 10 (signed, rounds toward zero; quotient kept) ; 0x4492ae-0x4492ba
        index = 0x28                                         ; 0x4492bd
        while index < 0x32 (50; signed)     # tested at the end of each pass; the first pass always runs ; 0x4492ca-0x4492cd
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x4492c2-0x4492c6
            index = index + 1                                ; 0x4492c9
        end
    end
    // south side: patch rows 5 to 9 (indexes 50 to 99), the edge row last; the tests use south_difference but every amount is taken from north_difference
    if south_difference >= 0xa (10; signed)                  ; 0x4492cf-0x4492d2
        amount = north_difference / 10 (signed, rounds toward zero; quotient kept)     # north, not south ; 0x4492d4-0x4492e0
        index = 0x32                                         ; 0x4492e3
        while index < 0x3c (60; signed)     # tested at the end of each pass; the first pass always runs ; 0x4492f0-0x4492f3
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x4492e8-0x4492ec
            index = index + 1                                ; 0x4492ef
        end
    end
    if south_difference >= 5 (signed)                        ; 0x4492f5-0x4492f8
        amount = north_difference / 5 (signed, rounds toward zero; quotient kept)     # north, not south ; 0x4492fa-0x449306
        index = 0x3c                                         ; 0x449309
        while index < 0x46 (70; signed)     # tested at the end of each pass; the first pass always runs ; 0x449316-0x449319
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44930e-0x449312
            index = index + 1                                ; 0x449315
        end
    end
    if south_difference >= 4 (signed)                        ; 0x44931b-0x44931e
        amount = (north_difference * 3) / 10 (signed, rounds toward zero; quotient kept)     # north, not south ; 0x449320-0x44932d
        index = 0x46                                         ; 0x449330
        while index < 0x50 (80; signed)     # tested at the end of each pass; the first pass always runs ; 0x44933d-0x449340
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x449335-0x449339
            index = index + 1                                ; 0x44933c
        end
    end
    if south_difference >= 3 (signed)                        ; 0x449342-0x449345
        amount = (north_difference << 2) / 10 (signed, rounds toward zero; quotient kept)     # north, not south ; 0x449347-0x449356
        index = 0x50                                         ; 0x449359
        while index < 0x5a (90; signed)     # tested at the end of each pass; the first pass always runs ; 0x449366-0x449369
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44935e-0x449362
            index = index + 1                                ; 0x449365
        end
    end
    if south_difference > 2 (signed)     # jle: 3 or more, not 2 as on the other edges ; 0x44936b-0x44936e
        amount = north_difference / 2 (signed, rounds toward zero: sar, then jns over the adc, which adds the carry only when the value is negative; north_difference may be negative here)     # north, not south ; 0x449370-0x449376
        index = 0x5a                                         ; 0x449379
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x449385-0x449388
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44937e-0x449381
            index = index + 1                                ; 0x449384
        end
    end
    // west side: patch columns 0 to 4 (index = column, then every 10th), the edge column first
    if west_difference >= 2 (signed)                         ; 0x44938a-0x44938d
        amount = west_difference / 2 (signed, rounds toward zero: sar, then jns over the adc, which adds the carry only when the value is negative)     # west_difference >= 2 here ; 0x44938f-0x449395
        index = 0                                            ; 0x449398
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x4493a3-0x4493a6
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44939a-0x44939d
            index = index + 0xa                              ; 0x4493a0
        end
    end
    if west_difference >= 3 (signed)                         ; 0x4493a8-0x4493ab
        amount = (west_difference << 2) / 10 (signed, rounds toward zero; quotient kept) ; 0x4493ad-0x4493ba
        index = 1                                            ; 0x4493bc
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x4493ca-0x4493cd
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x4493c1-0x4493c4
            index = index + 0xa                              ; 0x4493c7
        end
    end
    if west_difference >= 4 (signed)                         ; 0x4493cf-0x4493d2
        amount = (west_difference * 3) / 10 (signed, rounds toward zero; quotient kept) ; 0x4493d4-0x4493df
        index = 2                                            ; 0x4493e1
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x4493ef-0x4493f2
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x4493e6-0x4493e9
            index = index + 0xa                              ; 0x4493ec
        end
    end
    if west_difference >= 5 (signed)                         ; 0x4493f4-0x4493f7
        amount = west_difference / 5 (signed, rounds toward zero; quotient kept) ; 0x4493f9-0x449403
        index = 3                                            ; 0x449405
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x449413-0x449416
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44940a-0x44940d
            index = index + 0xa                              ; 0x449410
        end
    end
    if west_difference >= 0xa (10; signed)                   ; 0x449418-0x44941b
        amount = west_difference / 10 (signed, rounds toward zero; quotient kept) ; 0x44941d-0x449427
        index = 4                                            ; 0x449429
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x449437-0x44943a
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44942e-0x449431
            index = index + 0xa                              ; 0x449434
        end
    end
    // east side: patch columns 5 to 9, the edge column last
    if east_difference >= 0xa (10; signed)                   ; 0x44943c-0x449440
        amount = east_difference / 10 (signed, rounds toward zero; quotient kept) ; 0x449442-0x44944d
        index = 5                                            ; 0x44944f
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x44945d-0x449460
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x449454-0x449457
            index = index + 0xa                              ; 0x44945a
        end
    end
    if east_difference >= 5 (signed)                         ; 0x449462-0x449466
        amount = east_difference / 5 (signed, rounds toward zero; quotient kept) ; 0x449468-0x449473
        index = 6                                            ; 0x449475
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x449483-0x449486
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x44947a-0x44947d
            index = index + 0xa                              ; 0x449480
        end
    end
    if east_difference >= 4 (signed)                         ; 0x449488-0x44948c
        amount = (east_difference * 3) / 10 (signed, rounds toward zero; quotient kept) ; 0x44948e-0x44949c
        index = 7                                            ; 0x44949e
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x4494ac-0x4494af
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x4494a3-0x4494a6
            index = index + 0xa                              ; 0x4494a9
        end
    end
    if east_difference >= 3 (signed)                         ; 0x4494b1-0x4494b5
        amount = (east_difference << 2) / 10 (signed, rounds toward zero; quotient kept) ; 0x4494b7-0x4494c5
        index = 8                                            ; 0x4494c7
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x4494d5-0x4494d8
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x4494cc-0x4494cf
            index = index + 0xa                              ; 0x4494d2
        end
    end
    if east_difference >= 2 (signed)                         ; 0x4494da-0x4494de
        amount = east_difference / 2 (signed, rounds toward zero: sar, then jns over the adc, which adds the carry only when the value is negative)     # east_difference >= 2 here ; 0x4494e0-0x4494e7
        index = 9                                            ; 0x4494ea
        while index < 0x64 (100; signed)     # tested at the end of each pass; the first pass always runs ; 0x4494f8-0x4494fb
            u32[patch_heights + index * 4] = u32[patch_heights + index * 4] + sx8(trunc8(amount)) ; 0x4494ef-0x4494f2
            index = index + 0xa                              ; 0x4494f5
        end
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x4494fd-0x449503
```
