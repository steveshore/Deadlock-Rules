# 0x4511dc SpyCaughtRollAndRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4511dc |
| Name | SpyCaughtRollAndRemove |
| Range | 0x4511dc-0x4512c2 230 sha256:5f1ee09480337447479eafdb9a3c18a2aa47e2fb85953c97b0f15e63bc79793e |
| System | 10 |
| File | 10_missions_events/0x4511dc_SpyCaughtRollAndRemove.md |
| Status | written |
| Build order | 7 |
| Tracker | 1801 |
| Rules | Formulas 13; 27 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record where the mission acts); unit:ptr@[ebp+0xc] (unit record on the mission); risk:i32@[ebp+0x10] (mission risk factor: 1 Spy, 2 Steal Technology and Subvert, 4 Mechanical Sabotage, Poison Land and Steal Resources) |
| Returns | i32@eax 1 when the unit is caught (it is then removed), 0 when not |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a1068:ptr race name strings (one 32-bit pointer per race); unit + 0x7 (i8 unit class), + 0x8 (i8 owner), + 0xb (name text, passed by address), + 0x2a (u16 rank); territory + 0x20 (i8 owner) |
| Writes | none (UnitRemoveWithCargo 0x4227fb removes the unit; 0x437021 posts the messages) |
| Random | second generator x1 @0x451202 |
| Calls | 0x450f50 SpyCaughtChanceBeforeRiskAndExperience; 0x440678 RandomBelowLimit; 0x437021 EventMessagePost; 0x4227fb UnitRemoveWithCargo |
| Called by | 0x451365 MissionPassResultsApply |
| Data | strings.json#tables.string_pointers |
| Tests | T3-0x4511dc-01 |

## What it does

The caught check of a covert mission (Formulas 13, F27.6): chance = SpyCaughtChanceBeforeRiskAndExperience 0x450f50 x the risk factor (signed, lower 32 bits), shifted right (signed) by the unit's rank, so halved per rank; the unit is caught when RandomBelowLimit(100) is below the chance (unsigned compare, so a chance of 100 or more, or below 0, always catches). Caught: message 6 (unit class 1, 6 or 7) or 7 (any other class) to the unit's colony, message 8 to the territory's owner, the unit is removed and 1 is returned; else 0.

## How it is used

Draw order: one draw, RandomBelowLimit 0x440678 at 0x451202 (label 'SpyCaught'), after 0x450f50 (no draws) and before the messages and the removal (UnitRemoveWithCargo draws none); of its messages, 6 and 7 have no case in the computer players' reactions that 0x437021 runs through the handler table 0x470b24, and 8 (0x4512a7) gives a computer colony on the host the draws of PsychoPsusieMessageReaction 0x415138 (first generator, 0x415369 and, when that roll passes and the race has clips of the kind, 0x4153a3). Called by the mission step 0x451365 with risk 4 for Mechanical Sabotage (0x45163d), 1 Spy (0x45186c), 2 Steal Technology (0x4518bf), 2 Subvert (0x4519b3), 4 Poison Land (0x451a75) and 4 Steal Resources (0x451afb).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x4511dc-0x4511e1
ptr unit = argument 2     # the unit on the mission          ; 0x4511e2
ptr territory = argument 1     # the territory where it acts ; 0x4511e5
i32 chance = SpyCaughtChanceBeforeRiskAndExperience 0x450f50(unit, territory) ; 0x4511e8-0x4511ea
chance = chance * argument 3     # the mission's risk factor; signed, lower 32 bits kept ; 0x4511ef-0x4511f1
chance = chance >> (u16[unit + 0x2a] & 31)     # rank; signed shift, rounds toward minus infinity (cl holds the low byte, the processor uses its low 5 bits) ; 0x4511f5-0x4511f9
u32 roll = RandomBelowLimit 0x440678(100, 0x4a72bc)     # 0 to 99; debug label 'SpyCaught' ; 0x4511fb-0x451202
if roll >= chance (unsigned), go to not_caught     # caught when the roll is below the chance ; 0x451207-0x451209
i32 class = sx8(i8[unit + 0x7])     # unit class ; 0x45120f
if class == 1 or sx8(i8[unit + 0x7]) == 7 or sx8(i8[unit + 0x7]) == 6     # infantry, Scout, Command Corps (dec then je for 1) ; 0x451213-0x451226
    EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 6, u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 4], unit + 0xb, territory, 0)     # post message 6 to the unit's colony: race name of the territory owner's race, the unit's name, the territory ; 0x451228-0x45124f
else
    EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 7, u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 4], unit + 0xb, territory, 0)     # post message 7 (any other class: a Spyjet) ; 0x451254, 0x451256-0x45127d
end
EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 8, u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e]) * 4], territory, 0, 0)     # post message 8 to the territory's owner: race name of the unit owner's race, the territory ; 0x451282-0x4512a7
UnitRemoveWithCargo 0x4227fb(unit)                               ; 0x4512ac-0x4512ad
return 1     # caught                                            ; 0x4512b2-0x4512b7
not_caught: return 0                                             ; 0x4512b9
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x4512bb-0x4512bf
```
