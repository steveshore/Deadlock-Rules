# 0x4556e8 LaunchOceanChoicesMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4556e8 |
| Name | LaunchOceanChoicesMark |
| Range | 0x4556e8-0x45577f 151 sha256:c208deab298f91961e279b15dc438aa1f1835ee32e6bf3d2ac2181c713e4f275 |
| System | 6 |
| File | 06_buildings/0x4556e8_LaunchOceanChoicesMark.md |
| Status | written |
| Build order | 0 |
| Tracker | 1892 |
| Rules | B15 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x57e9c4:ptr territory record of the Select Ship Launch Site dialog; territory + 0x5c0 (u16 values of neighbor bits, bit n of value w = territory number 16 x w + n); neighbor + 0x21 (u8 terrain, 0 ocean), + 0x7e (u8 cell count), + 0x1d (u8 flag byte, bit 0x1 = flag 0x100 of + 0x1c) |
| Writes | territory + 0x1c (u32 flags: bit 0x4 set on territory records 0 to the count, then cleared on each offered ocean neighbor) |
| Random | none |
| Calls | none |
| Called by | 0x4557b6 SelectShipLaunchSiteDialogInitialize |
| Data | none |
| Tests |  |

## What it does

Marks which territories the Select Ship Launch Site dialog offers (spec B15): it sets flag 0x4 of + 0x1c (not offered) on territory records 0 to the territory count, then clears it on each neighbor of the dialog's territory (0x57e9c4) that is ocean (+ 0x21 = 0), has cells (+ 0x7e not 0) and lacks flag 0x100 (+ 0x1d bit 0x1). The neighbor bits read are (count + 15) / 16 values, 16 territory numbers each.

## How it is used

Called by the dialog set-up 0x4557b6, which then takes the first territory without flag 0x4 (0x45577f) as the choice. The set-up closes the dialog when that answer is 0; with no free ocean the answer is -1 (0x4557b2), so the dialog stays open with nothing to choose (.166551).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push esi             ; 0x4556e8-0x4556ec
i32 number = 0                                               ; 0x4556ed
ptr record = 0x4f241e     # territory records; local_0x4     ; 0x4556ef
while number <= sx16(i16[0x47fb68]) territory_count (signed)     # tested first, jumped to at 0x4556f6 ; 0x4556f6, 0x455707-0x455710
{
    u32[record + 0x1c] = u32[record + 0x1c] | 4     # flag 0x4: not offered ; 0x4556f8-0x4556fb
    number = number + 1                                      ; 0x4556ff
    record = record + 0x6ce                                  ; 0x455700
}
ptr territory = u32[0x57e9c4] picker_territory     # local_0x4 ; 0x455712-0x455717
i32 word = 0                                                 ; 0x45571a
# the bound: (count + 15) / 16, signed, rounds toward zero (add 15 again when negative, then sar 4)
while word < (sx16(i16[0x47fb68]) + 15) / 16 (signed)     # tested first, jumped to at 0x45571c ; 0x45571c, 0x455763-0x455779
{
    u16 bits = u16[territory + 0x5c0 + word * 2]     # neighbor bits, one per territory number ; 0x45571e-0x455721
    i32 bit = 0                                              ; 0x455729
    while bit < 16 (signed)     # tested at the end of each pass; the first test would always pass ; 0x45575d-0x455760
    {
        if (bits & 1) != 0                                   ; 0x45572b-0x45572e
        {
            ptr neighbor = 0x4f241e + (word * 16 + bit) * 0x6ce     # territory number 16-bit value x 16 + bit ; 0x455730-0x45573d
            if u8[neighbor + 0x21] == 0 and u8[neighbor + 0x7e] != 0 and (u8[neighbor + 0x1d] & 1) == 0     # ocean, has cells, flag 0x100 clear ; 0x455743-0x455753
            {
                u32[neighbor + 0x1c] = u32[neighbor + 0x1c] & 0xfffffffb     # clear flag 0x4: offered ; 0x455755
            }
        }
        bit = bit + 1                                        ; 0x455759
        bits = trunc16(sx16(bits) >> 1)     # sar, 16-bit; only bit 0 is tested, so the sign fill does not matter ; 0x45575a
    }
    word = word + 1                                          ; 0x455762
}
frame pop esi; pop ecx; pop ebp; ret                         ; 0x45577b-0x45577e
```
