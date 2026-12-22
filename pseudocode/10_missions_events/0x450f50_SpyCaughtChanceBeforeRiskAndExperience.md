# 0x450f50 SpyCaughtChanceBeforeRiskAndExperience
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450f50 |
| Name | SpyCaughtChanceBeforeRiskAndExperience |
| Range | 0x450f50-0x450fc8 120 sha256:8b1c10786864b1e43a82a02adf8def95a16f3e03e2dc43461d0100eaec310667 |
| System | 10 |
| File | 10_missions_events/0x450f50_SpyCaughtChanceBeforeRiskAndExperience.md |
| Status | written |
| Build order | 0 |
| Tracker | 1795 |
| Rules | Formulas 13 |
| Arguments | stdcall ret 8; spy:ptr@[ebp+8] (unit record of the unit on the mission); territory:ptr@[ebp+0xc] (territory record where it acts) |
| Returns | i32@eax the caught chance before the mission factor and the experience halving: spy race base + owner race bonus + 10 when defenders are present + 10 per defender on Patrol |
| Reads | 0x4b884c:i16 race table row 42 spy caught base (working table 0x4b8600 + 14 x 42, 16-bit value per race); 0x4b885a:i16 race table row 43 spy catching bonus (0x4b8600 + 14 x 43, 16-bit value per race); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); spy + 0x8 (i8 owner); territory + 0x20 (i8 owner), + 0x76 (ptr defenders list); defender unit + 0x7 (i8 unit class), + 0x25 (i8 mission), + 0x54 (ptr next unit) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4511dc SpyCaughtRollAndRemove |
| Data | races.csv |
| Tests | T3-0x450f50-01 |

## What it does

Gives the base of the spy caught chance (Formulas 13): race row 42 of the spy's colony's race plus race row 43 of the territory owner's race, plus 10 once when the defenders list holds any unit that is not a warhead (class 9), plus 10 for each such non-warhead defender on Patrol (mission 9).

## How it is used

The caught check 0x4511dc multiplies it by the mission's risk factor and shifts it right by the spy's experience level (unit + 0x2a) before a roll below 100.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx     # the listing misdecodes these first bytes (55 8b ec 53) ; 0x450f50-0x450f53
ptr territory = argument 2                                       ; 0x450f54
i32 has_defender = 0                                             ; 0x450f57
ptr spy = argument 1                                             ; 0x450f59
i32 spy_player = sx8(i8[spy + 0x8])     # the spy's colony       ; 0x450f5c
i32 chance = sx16(i16[0x4b884c + sx8(i8[0x4ed50e + spy_player * 0x25e]) * 2])     # race table row 42 spy caught base, by the spy's race (player records + 2); the record offset is imul 0x12f (lower 32 bits kept) doubled in the address ; 0x450f60-0x450f6e
i32 owner = sx8(i8[territory + 0x20])     # the territory's owner; -1 when unowned ; 0x450f76
chance = chance + sx16(i16[0x4b885a + sx8(i8[0x4ed50e + owner * 0x25e]) * 2])     # race table row 43 spy catching bonus, by the owner's race ; 0x450f7a-0x450f90
ptr defender = u32[territory + 0x76]     # head of the defenders list ; 0x450f92
while defender != 0     # tested before the first pass at 0x450f95 and at the end of each pass ; 0x450f95-0x450f97, 0x450fb6-0x450fb8
{
    if sx8(i8[defender + 0x7]) != 9     # unit class 9 (warhead) is skipped ; 0x450f99-0x450fa0
        has_defender = 1                                         ; 0x450fa2
        if sx8(i8[defender + 0x25]) == 9, chance = chance + 10     # mission 9 Patrol ; 0x450fa7-0x450fb0
    end
    defender = u32[defender + 0x54]     # next unit in the list  ; 0x450fb3
}
if has_defender != 0, chance = chance + 10     # defenders present, once ; 0x450fba-0x450fbe
return chance                                                    ; 0x450fc1
frame pop ebx; pop ebp; ret 8                                    ; 0x450fc3-0x450fc5
```
