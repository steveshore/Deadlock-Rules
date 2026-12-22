# 0x44be48 ToolbarCountdownDigitsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44be48 |
| Name | ToolbarCountdownDigitsDraw |
| Range | 0x44be48-0x44bf9e 342 sha256:001a039ceded1e0fd0de492b51a0631fed365a5d7415e35dcc3711b6687f537b |
| System | 13 |
| File | 13_interface/0x44be48_ToolbarCountdownDigitsDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1668 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 4; item:ptr@[ebp+8] (toolbar item record, the item with button id 23) |
| Returns | none |
| Reads | 0x4816dc:i32 toolbar countdown seconds left; 0x48353c-0x48367c:frame records of sprite group 11, Digits (20 records of 16 bytes: + 0x4 i16 width, + 0x6 i16 height, + 0x8 ptr picture; 0 to 9 the normal digits, 10 to 19 the digits of the last 9 seconds); 0x483542:i16 height of digit frame 0 (17); toolbar record + 0x10 (i16 left), + 0x12 (i16 top), + 0x14 (i16 width), + 0x16 (i16 height) |
| Writes | none (pixels of the current surface through 0x43a60f; three digit record addresses in the local list [ebp-0x28]) |
| Random | none |
| Calls | 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x44bf9e ToolbarLayoutAndDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Draws the countdown seconds 0x4816dc, at most 999, as digit pictures centered on a toolbar item, with pixel 0 transparent: frames 0 to 9 of sprite group 11, or 10 to 19 while fewer than 10 seconds remain. Hundreds are shown only when not 0, tens when they or the hundreds are not 0, units always.

## How it is used

Called by the toolbar layout 0x44bf9e for an item with button id 23 (End Turn, Exit Battle Report) while the seconds are not 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x44be48-0x44be50
ptr item = argument 1     # toolbar item record                  ; 0x44be51
i32 x = sx16(i16[item + 0x10])     # item left; local [ebp-4]    ; 0x44be54-0x44be58
i32 y = (sx16(i16[item + 0x16]) - sx16(i16[0x483542])) / 2 + sx16(i16[item + 0x12])     # (item height - height of digit frame 0, 17 pixels) / 2, signed, rounds toward zero, + item top; local [ebp-8] ; 0x44be5b-0x44be75
i32 run_width = 1                                                ; 0x44be78
i32 digit_count = 0                                              ; 0x44be7d
i32 seconds = i32[0x4816dc]     # countdown seconds left; local [ebp-0xc] ; 0x44be7f-0x44be84
i32 first_frame = 0     # frames 0 to 9: the normal digits; local [ebp-0x10] ; 0x44be87-0x44be89
if seconds < 10 (signed), first_frame = 10     # frames 10 to 19: the digits of the last seconds ; 0x44be8c-0x44be92
i32 largest_shown = 999     # local [ebp-0x14]                   ; 0x44be99
if seconds >= largest_shown (signed), seconds = largest_shown     # the smaller of the two is stored back either way ; 0x44bea0-0x44beb2
i32 hundreds = seconds / 100     # idiv: signed, rounds toward zero, quotient kept ; 0x44beb5-0x44bec0
seconds = seconds - hundreds * 100                               ; 0x44bec2-0x44bec5
i32 tens = seconds / 10     # the same division; local [ebp-0x18]; ecx, the hundreds, is saved and put back ; 0x44bec8-0x44bed5
seconds = seconds - tens * 10                                    ; 0x44bed8-0x44bee0
i32 units = seconds     # local [ebp-0x1c]                       ; 0x44bee3-0x44bee6
// digit_records: up to 3 frame record addresses at [ebp-0x28]; a frame record is 16 bytes: + 4 width, + 6 height, + 8 picture
if hundreds != 0                                                 ; 0x44bee9-0x44beeb
    ptr[address of digit_records + digit_count * 4] = 0x48353c + (first_frame + hundreds) * 16     # frame list of sprite group 11, Digits ; 0x44beed-0x44befb
    run_width = run_width + sx16(i16[ptr[address of digit_records + digit_count * 4] + 4]) ; 0x44beff-0x44bf07
    digit_count = digit_count + 1                                ; 0x44bf09
end
if tens != 0 or hundreds != 0                                    ; 0x44bf0a-0x44bf12
    ptr[address of digit_records + digit_count * 4] = 0x48353c + (tens + first_frame) * 16 ; 0x44bf14-0x44bf23
    run_width = run_width + sx16(i16[ptr[address of digit_records + digit_count * 4] + 4]) ; 0x44bf27-0x44bf2f
    digit_count = digit_count + 1                                ; 0x44bf31
end
ptr[address of digit_records + digit_count * 4] = 0x48353c + (units + first_frame) * 16     # the units are always shown ; 0x44bf32-0x44bf41
run_width = run_width + sx16(i16[ptr[address of digit_records + digit_count * 4] + 4]) ; 0x44bf45-0x44bf4d
digit_count = digit_count + 1                                    ; 0x44bf4f
x = x + (sx16(i16[item + 0x14]) - run_width) / 2     # centered across the item; signed, rounds toward zero ; 0x44bf50-0x44bf5d
i32 index = 0                                                    ; 0x44bf60
while index < digit_count (signed)     # tested before the first pass and at the end of each pass ; 0x44bf62-0x44bf64, 0x44bf91-0x44bf93
    ptr digit = ptr[address of digit_records + index * 4]        ; 0x44bf66
    ScreenPictureCopyInClipped 0x43a60f(u32[digit + 8], x, y, sx16(i16[digit + 4]), sx16(i16[digit + 6]), sx16(i16[digit + 4]), 0)     # picture, place, width, height, row length = width, mode 0: pixel 0 transparent; the frame's hot spot (+ 0, + 2) is not used ; 0x44bf6a-0x44bf84
    x = x + sx16(i16[digit + 4])                                 ; 0x44bf89-0x44bf8d
    index = index + 1                                            ; 0x44bf90
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x44bf95-0x44bf9b
```
