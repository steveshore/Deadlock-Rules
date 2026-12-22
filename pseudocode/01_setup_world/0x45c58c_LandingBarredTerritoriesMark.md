# 0x45c58c LandingBarredTerritoriesMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c58c |
| Name | LandingBarredTerritoriesMark |
| Range | 0x45c58c-0x45c62d 161 sha256:37b4ed4fc80495df8f01f253140e51ce07f7da64ab9acfbbfd96afcbd0432047 |
| System | 1 |
| File | 01_setup_world/0x45c58c_LandingBarredTerritoriesMark.md |
| Status | written |
| Build order | 0 |
| Tracker | 2001 |
| Rules | F29.1 |
| Arguments | stdcall ret 4; only_ocean_and_owned:i32@[ebp+8] (0: also bar every neighbor of an owned territory; not 0: bar only ocean and owned territories) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e territory records, 0x6ce bytes each: territory+0x20:i8 owner (-1 none), territory+0x21:u8 terrain (0 ocean), territory+0x5c0:u16 neighbor set ((count + 15) / 16 values, bit b of value w is territory 16w + b) |
| Writes | territory+0x1c:u32 flags, bit 0x4 barred for landing (set only, never cleared here) |
| Random | none |
| Calls | none |
| Called by | 0x45c66a LandingPickPrepare; 0x45c808 LandingTimerTick; 0x45ccc4 LandingHomeTerritoryApply |
| Data | none |
| Tests |  |

## What it does

Marks territories barred for landing (flag +0x1c bit 0x4): every ocean territory, every territory a colony owns and, when argument 1 is 0, every territory in an owned territory's neighbor set. It only sets the bit; the caller clears it first.

## How it is used

The landing screen 0x45c66a clears bits 0x4 and 0x2 of every territory (FlagBitsOfAllTerritoriesClear 0x4350f5(6)) and calls it with 0; when LandingFirstAllowedTerritory 0x45c62d then finds none, it clears them again and calls it with 1. After each landing 0x45c808 and command 46 0x45ccc4 call it again with the stored choice 0x57f5e0, adding the new colony's marks.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi ; 0x45c58c-0x45c591
i32 index = 0     # local_0x4                                ; 0x45c592-0x45c594
ptr territory = 0x4f241e     # territory records, 0x6ce bytes each ; 0x45c597
while sx16(i16[0x47fb68]) >= index (signed)     # 0x47fb68 territory count; the jump goes to this test first; runs for index 0 through the count itself ; 0x45c59c, 0x45c616-0x45c620
{
    if u8[territory + 0x21] == 0     # terrain 0: ocean      ; 0x45c59e-0x45c5a2
    {
        u32[territory + 0x1c] = u32[territory + 0x1c] | 4     # barred for landing ; 0x45c5a4
        go to next                                           ; 0x45c5a8
    }
    i32 owner = sx8(i8[territory + 0x20])                    ; 0x45c5aa
    if owner + 1 != 0     # owned by a colony (owner not -1) ; 0x45c5ae-0x45c5af
    {
        u32[territory + 0x1c] = u32[territory + 0x1c] | 4     # barred for landing ; 0x45c5b1
        if u32 argument 1 == 0     # argument 1, only ocean and owned: 0 bars the neighbors too ; 0x45c5b5-0x45c5b9
        {
            i32 word_index = 0                               ; 0x45c5bb
            while word_index < (sx16(i16[0x47fb68]) + 15) / 16 (signed)     # neighbor 16-bit values in use; signed division rounds toward zero (add 15 when negative, then sar 4); the jump goes to this test first ; 0x45c5bd, 0x45c5f5-0x45c60b
            {
                u16 bits = u16[territory + word_index * 2 + 0x5c0]     # neighbor set: bit b of 16-bit value w is territory 16w + b ; 0x45c5bf
                i32 bit = 0                                  ; 0x45c5c7
                while bits != 0 and bit < 16 (signed)     # the jump goes to this test first ; 0x45c5c9, 0x45c5ea-0x45c5f2
                {
                    if (bits & 1) != 0                       ; 0x45c5cb-0x45c5cd
                    {
                        ptr neighbor = 0x4f241e + (word_index * 16 + bit) * 0x6ce     # signed, lower 32 bits kept ; 0x45c5cf-0x45c5dc
                        u32[neighbor + 0x1c] = u32[neighbor + 0x1c] | 4     # barred for landing ; 0x45c5e2
                    }
                    bit = bit + 1                            ; 0x45c5e6
                    bits = trunc16(sx16(bits) >> 1)     # 16-bit sar: rounds toward minus infinity, so a set bit 15 keeps the value from reaching 0 and the bit limit ends the loop ; 0x45c5e7
                }
                word_index = word_index + 1                  ; 0x45c5f4
            }
        }
    }
    next: index = index + 1                                  ; 0x45c60d
    territory = territory + 0x6ce                            ; 0x45c610
}
frame pop esi; pop ebx; pop ecx; pop ebp; ret 4              ; 0x45c626-0x45c62a
```
