# 0x427018 MercenaryLandingTerritoriesMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427018 |
| Name | MercenaryLandingTerritoriesMark |
| Range | 0x427018-0x427140 296 sha256:0e5ca5938e3b0eec8c6c0e5c9d32dfbcc335f63e898c8469091fcbf725d1a869 |
| System | 10 |
| File | 10_missions_events/0x427018_MercenaryLandingTerritoriesMark.md |
| Status | written |
| Build order | 2 |
| Tracker | 871 |
| Rules | F14.1 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x4bf75c:u32 unit type of the mercenary being bought (set at 0x427e10 from the offer's mercenary record, 0x47826c + 36 x offer); 0x47fb68:i16 territory count; 0x4dd920:u32 local player; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); territory + 0x20 (i8 owner, -1 none), + 0x5c0 (u16 values of neighbor bits, bit n of value w = territory number 16 x w + n); neighbor + 0x20 (i8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x7e (u8 cell count), + 0x1d (u8 flag byte, bit 0x1 = flag 0x100 of + 0x1c) |
| Writes | territory + 0x1c (u32 flags: bit 0x4 set on territory records 0 to the count, then cleared on each territory where the mercenary may land) |
| Random | none |
| Calls | 0x422521 TerritoryHasRoomForUnitType |
| Called by | 0x427181 MercenaryLandingDialogInitialize |
| Data | none |
| Tests |  |

## What it does

Marks where a bought mercenary may land (spec F14.1 .426029): it sets flag 0x4 of + 0x1c (barred) on territory records 0 to the territory count, then clears it on each territory of the local player (0x4dd920) that has room for the unit type 0x4bf75c (0x422521), and on each neighbor of such a territory that is the local player's or is unowned ocean, has cells (+ 0x7e), lacks flag 0x100 (+ 0x1d bit 0x1) and has room. The neighbors of every own territory are examined, whether or not that territory itself has room; the neighbor bits read are (count + 15) / 16 16-bit values, 16 territory numbers each.

## How it is used

Called by the landing dialog set-up 0x427181, which then takes the lowest-numbered territory without flag 0x4 (0x427140) as the choice, or closes the dialog when there is none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x427018-0x427020
i32 unit_type = u32[0x4bf75c] mercenary_unit_type     # local_0xc ; 0x427021-0x427026
i32 number = 0     # local_0x8                               ; 0x427029-0x42702b
ptr record = 0x4f241e     # territory records; local_0x4     ; 0x42702e
while number <= sx16(i16[0x47fb68]) territory_count (signed)     # tested first, jumped to at 0x427035 ; 0x427035, 0x427048-0x427052
{
    u32[record + 0x1c] = u32[record + 0x1c] | 4     # flag 0x4: barred ; 0x427037-0x42703a
    number = number + 1                                      ; 0x42703e
    record = record + 0x6ce                                  ; 0x427041
}
number = 0                                                   ; 0x427054-0x427056
record = 0x4f241e                                            ; 0x427059
while number <= sx16(i16[0x47fb68]) territory_count (signed)     # tested first, jumped to at 0x427060 ; 0x427060, 0x427129-0x427133
{
    if sx8(i8[record + 0x20]) == u32[0x4dd920] local_player     # owner is the local player ; 0x427065-0x427072
    {
        if TerritoryHasRoomForUnitType 0x422521(record, unit_type) != 0 ; 0x427078-0x427085
        {
            u32[record + 0x1c] = u32[record + 0x1c] & 0xfffffffb     # clear flag 0x4: allowed ; 0x427087-0x42708a
        }
        i32 word = 0     # local_0x10                        ; 0x42708e-0x427090
        # the bound: (count + 15) / 16, signed, rounds toward zero (add 15 again when negative, then sar 4)
        while word < (sx16(i16[0x47fb68]) + 15) / 16 (signed)     # tested first, jumped to at 0x427093 ; 0x427093, 0x427102-0x427119
        {
            u16 bits = u16[record + 0x5c0 + word * 2]     # neighbor bits, one per territory number ; 0x427095-0x42709b
            i32 bit = 0                                      ; 0x4270a3
            while bit < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4270fa-0x4270fd
            {
                if (bits & 1) != 0                           ; 0x4270a5-0x4270aa
                {
                    ptr neighbor = 0x4f241e + (word * 16 + bit) * 0x6ce     # territory number 16-bit value x 16 + bit; product signed, lower 32 bits kept ; 0x4270ac-0x4270ba
                    # a candidate: owned by the local player, or ocean (+ 0x21 = 0) and unowned (+ 0x20 = -1)
                    if sx8(i8[neighbor + 0x20]) == u32[0x4dd920] or (u8[neighbor + 0x21] == 0 and sx8(i8[neighbor + 0x20]) + 1 == 0) ; 0x4270c0-0x4270d7
                    {
                        if u8[neighbor + 0x7e] != 0 and (u8[neighbor + 0x1d] & 1) == 0     # has cells, flag 0x100 clear ; 0x4270d9-0x4270e3
                        {
                            if TerritoryHasRoomForUnitType 0x422521(neighbor, unit_type) != 0 ; 0x4270e5-0x4270f0
                            {
                                u32[neighbor + 0x1c] = u32[neighbor + 0x1c] & 0xfffffffb     # clear flag 0x4: allowed ; 0x4270f2
                            }
                        }
                    }
                }
                bit = bit + 1                                ; 0x4270f6
                bits = trunc16(sx16(bits) >> 1)     # sar, 16-bit; only bit 0 is tested, so the sign fill does not matter ; 0x4270f7
            }
            word = word + 1                                  ; 0x4270ff
        }
    }
    number = number + 1                                      ; 0x42711f
    record = record + 0x6ce                                  ; 0x427122
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x427139-0x42713f
```
