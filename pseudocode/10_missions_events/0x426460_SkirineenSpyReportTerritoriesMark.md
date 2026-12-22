# 0x426460 SkirineenSpyReportTerritoriesMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426460 |
| Name | SkirineenSpyReportTerritoriesMark |
| Range | 0x426460-0x4264ae 78 sha256:c2f0a371a7b7f6500ac67050dda74dddf327759f804853fb77961e432623586e |
| System | 10 |
| File | 10_missions_events/0x426460_SkirineenSpyReportTerritoriesMark.md |
| Status | written |
| Build order | 0 |
| Tracker | 853 |
| Rules | Formulas 14 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb60+0x8:i16 territory count (0x47fb68, read through the base 0x47fb60); 0x4dd920:u32 local player; 0x4f241e+0x66:i8 seen levels (territory records of 0x6ce bytes from 0x4f241e, + 0x66 + player: that player's seen level of the territory); 0x4f241e+0x1c:u32 territory flags |
| Writes | 0x4f241e+0x1c:u32 territory flags (bit 0x4 barred from the picker: set on territory records 0 to the count, then cleared on each the local player sees below level 3) |
| Random | none |
| Calls | none |
| Called by | 0x4264ef SkirineenInformationPurchaseDialogInitialize |
| Data | none |
| Tests |  |

## What it does

Marks which territories the Skirineen Spy Report Selection dialog offers (spec .79735): flag bit 0x4 (barred) is set on every territory record from 0 to the territory count, then cleared on each territory whose seen level by the local player (+ 0x66 + player, signed byte) is below 3.

## How it is used

Called by the Spy Report Selection dialog set-up 0x4264ef just before 0x4264ae picks the first territory left unbarred; with none (-1) the dialog closes.

## Pseudocode

```
frame push ebx                                                   ; 0x426460
ptr count_base = 0x47fb60     # i16[count_base + 8] is 0x47fb68, the territory count ; 0x426461
i32 index = 0                                                    ; 0x426466
ptr territory = 0x4f241e     # territory records, 0x6ce bytes each ; 0x426468
while index <= sx16(i16[count_base + 8]) (signed)     # territory records 0 to the count; the jump at 0x42646d goes to the test first ; 0x42646d, 0x426479-0x42647f
{
    u32[territory + 0x1c] = u32[territory + 0x1c] | 4     # flag bit 0x4: barred from the picker ; 0x42646f
    index = index + 1                                            ; 0x426473
    territory = territory + 0x6ce                                ; 0x426474
}
index = 0                                                        ; 0x426481
territory = 0x4f241e                                             ; 0x426483
while index <= sx16(i16[count_base + 8]) (signed)     # territory records 0 to the count; the jump at 0x426488 goes to the test first ; 0x426488, 0x4264a4-0x4264aa
{
    u32 local_player = u32[0x4dd920]     # local player          ; 0x42648a
    i32 seen_level = sx8(i8[territory + 0x66 + local_player])     # the local player's seen level of this territory ; 0x426490
    if seen_level < 3 (signed)                                   ; 0x426495-0x426498
    {
        u32[territory + 0x1c] = u32[territory + 0x1c] & 0xfffffffb     # flag bit 0x4 cleared: the territory may be picked ; 0x42649a
    }
    index = index + 1                                            ; 0x42649e
    territory = territory + 0x6ce                                ; 0x42649f
}
frame pop ebx; ret                                               ; 0x4264ac-0x4264ad
```
