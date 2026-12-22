# 0x43e88c WorldPicturePixelShadeAndShadow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43e88c |
| Name | WorldPicturePixelShadeAndShadow |
| Range | 0x43e88c-0x43e9e9 349 sha256:4e7a5741aea4c4239ff0a14c336b5b815ed4e5cc79c0205204dd0045cfc71e99 |
| System | 14 |
| File | 14_graphics/0x43e88c_WorldPicturePixelShadeAndShadow.md |
| Status | written |
| Build order | 1 |
| Tracker | 1335 |
| Rules | UI U4.6 + F18.2 (.448687) |
| Arguments | stdcall ret 12; height:i32@[ebp+8] (the pixel's height, raised by 32 to 39 on some band-0x38 pixels by the caller); right_height:i32@[ebp+0xc] (height of the pixel two columns right, or the pixel's own at the right edge); up_height:i32@[ebp+0x10] (height of the pixel two rows up, or the pixel's own in the top two rows) |
| Returns | i32@eax the pixel's shade, 0 (darkest) to 7, within its 8-shade color ramp |
| Reads | 0x4dd890:i32 slope length of the last land pixel shaded (read back after it is set: the 0 test and the two divisions); 0x4dd894:i32 shadow horizon of the current row (the caller sets it to 0 at each row start) |
| Writes | 0x4dd890:i32 slope length (land pixels only: the larger of \|dx\|, \|dy\| + half the smaller, at least 1; read by 0x43e85b); 0x4dd894:i32 shadow horizon (set to the pixel's height when not below it, then lowered by 24 for every pixel) |
| Random | second generator x3 @0x43e8b2,0x43e8cc,0x43e8e5 |
| Calls | 0x4636fc SecondGeneratorNext |
| Called by | 0x43ea14 WorldPictureShadesMake |
| Data | none |
| Tests | T3-0x43e88c-01 |

## What it does

Gives the shade of one world picture pixel. Water (height 0 or less): (height >> 2) + 7, at most 5 and at least 0 (sar, so rounded toward minus infinity), plus draw % 2; the height is then taken as 0. Land: dy = draw % 9 + up_height - height - 5, dx = draw % 9 + right_height - height - 5 (dy drawn first); L = the larger of |dx|, |dy| + half the smaller (rounded toward zero, at least 1) is kept in 0x4dd890; a = 141 - 100dx / L, b = -141 - 100dy / L (rounded toward zero); b is always the smaller, so shade = (a + b / 2) / 150 + 3 - (right_height - height) / 16, every division rounding toward zero. Then the shadow from the right: a height below the horizon 0x4dd894 loses (horizon - height) >> 3 shades, else it becomes the horizon; the horizon falls 24; the shade is held to 0 to 7.

## How it is used

Called once per pixel by the shading step 0x43ea14 (UI U4.6 .147337), each row from right to left with the horizon reset to 0 per row; the caller then passes 0x4dd890 to 0x43e85b. Draw order (its own draws, it calls nothing else): one draw for water (0x43e8b2); two for land, first the up difference (0x43e8cc), then the right difference (0x43e8e5).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx, esi, edi       ; 0x43e88c-0x43e892
i32 height = argument 1                                          ; 0x43e893
if height <= 0 (signed)     # water ; 0x43e896-0x43e898
{
    i32 shade = (height >> 2) + 7     # sar, rounds toward minus infinity ; 0x43e89a-0x43e89f
    if shade > 5 (signed), shade = 5                             ; 0x43e8a2-0x43e8a7
    if shade < 0 (signed), shade = 0                             ; 0x43e8ac-0x43e8b0
    i32 draw = SecondGeneratorNext 0x4636fc()     # the only draw for water ; 0x43e8b2
    shade = shade + draw % 2     # and 0x80000001 with the sign fix-up: the signed remainder; the draw is 0 to 2^31 - 1, so 0 or 1 ; 0x43e8b7-0x43e8c3
    height = 0     # water is taken as height 0 for the shadow; 0x4dd890 is not written ; 0x43e8c5-0x43e8c7
}
else
{
    i32 up_draw = SecondGeneratorNext 0x4636fc()     # first land draw: the up difference ; 0x43e8cc
    i32 up_difference = up_draw % 9 + (i32 argument 3 up_height - height) - 5     # signed division, remainder kept (0 to 8), so a random -5 to 3 ; 0x43e8d1-0x43e8e2
    i32 right_draw = SecondGeneratorNext 0x4636fc()     # second land draw: the right difference ; 0x43e8e5
    i32 right_difference = right_draw % 9 + (i32 argument 2 right_height - height) - 5     # signed division, remainder kept ; 0x43e8ea-0x43e8fb
    i32 up_size = abs(up_difference)     # cdq, xor, sub ; 0x43e8fe-0x43e907
    i32 right_size = abs(right_difference)     # cdq, xor, sub ; 0x43e909-0x43e912
    if right_size < up_size (signed)                             ; 0x43e914-0x43e916
    {
        i32[0x4dd890] slope_length = up_size + right_size / 2     # sar with the sign fix-up: rounds toward zero ; 0x43e918-0x43e927
    }
    else
    {
        i32[0x4dd890] slope_length = right_size + up_size / 2     # rounds toward zero ; 0x43e929-0x43e932
    }
    if i32[0x4dd890] slope_length == 0, i32[0x4dd890] slope_length = 1 ; 0x43e937-0x43e940
    i32 right_normal = lower32(right_difference * 100) / i32[0x4dd890] slope_length     # signed, rounds toward zero, quotient kept; -100 to 100 ; 0x43e94a-0x43e954
    i32 up_normal = lower32(up_difference * 100) / i32[0x4dd890] slope_length     # signed, rounds toward zero, quotient kept; -100 to 100 ; 0x43e956-0x43e960
    i32 light_a = 0x8d - right_normal     # 141 - right_normal: 41 to 241 ; 0x43e962-0x43e967
    i32 light_b = 0xffffff73 - up_normal     # -141 - up_normal: -241 to -41 ; 0x43e969-0x43e96e
    if light_b < light_a (signed)     # always so, by the ranges above ; 0x43e970-0x43e972
    {
        i32 light = light_b / 2 + light_a     # sar with the sign fix-up: rounds toward zero ; 0x43e974-0x43e97f
    }
    else
    {
        i32 light = light_a / 2 + light_b     # rounds toward zero; never reached ; 0x43e981-0x43e98a
    }
    i32 shade = light / 0x96 + 3     # / 150, signed, rounds toward zero, quotient kept ; 0x43e98c-0x43e998
    shade = shade - (right_height - height) / 16     # rounds toward zero (15 added to a negative value before sar 4) ; 0x43e99b-0x43e9aa
}
if height < i32[0x4dd894] horizon (signed)     # below the shadow line cast from the right ; 0x43e9ac-0x43e9b2
{
    shade = shade - ((i32[0x4dd894] horizon - height) >> 3)     # sar; the difference is positive here ; 0x43e9b4-0x43e9c0
}
else
{
    i32[0x4dd894] horizon = height                               ; 0x43e9c2
}
i32[0x4dd894] horizon = i32[0x4dd894] horizon - 0x18     # falls 24 per pixel ; 0x43e9c8
if shade < 0 (signed), shade = 0                                 ; 0x43e9cf-0x43e9d3
if shade > 7 (signed), shade = 7                                 ; 0x43e9d5-0x43e9da
return shade                                                     ; 0x43e9df
frame pop edi, esi, ebx; pop ecx; pop ebp; ret 0xc               ; 0x43e9e1-0x43e9e6
```
