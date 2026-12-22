# 0x448774 RandomEventTurnStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448774 |
| Name | RandomEventTurnStep |
| Range | 0x448774-0x4487e1 109 sha256:d015a0468119c14283abc4b7d531a2313a16488f22e6c6cf68d037434ff31d9a |
| System | 10 |
| File | 10_missions_events/0x448774_RandomEventTurnStep.md |
| Status | written |
| Build order | 9 |
| Tracker | 1605;190 |
| Rules | F15.1; Formulas 14 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x4ed500:i32 turn number; 0x47fb50:u32 Random Events option; 0x499c20:u32 tutorial runs; 0x5749a0:u32 event records + 0x0 type (0 = free; the first 25 records of 0x1c bytes only, of 0x5749a0-0x574f18; the address is used as a number); 0x4808e4:u32 event handler routine by event type (9 code pointers) |
| Writes | none (the event records through 0x447eb7 and the handlers) |
| Random | second generator x2 @0x44879f,0x4487b0 |
| Calls | 0x448560 SkirineenScandalRoll; 0x440678 RandomBelowLimit; 0x447eb7 EventRecordCreateOfType; indirect@0x4487d6 |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | events.json#tables.random_event_handlers |
| Tests | T3-0x448774-01 |

## What it does

The turn's random-event step (spec F15.1, F23.2): it first rolls the Skirineen scandals (0x448560); then, after turn 8 with Random Events on and no tutorial running, it draws below 100 ('CreateRnd', compared with 100, so it always passes), creates one event of type (draw below 8) + 1 ('CreateRnd2') in the first free of the 50 event records (0x447eb7), and runs the handler of every event record 0 to 24 whose type is not 0 (table 0x4808e4, the record as its one argument). When a test fails, no event is created and none runs.

## How it is used

Draw order: the draws of SkirineenScandalRoll 0x448560 (see its entry), then 'CreateRnd' (0x44879f) and 'CreateRnd2' (0x4487b0), then the handlers in record order 0 to 24. The handlers' draws are left to their own entries; by their code their draw sites are plague 0x447f22 ('Plague' 0x447f3d, 0x447f76), celebration 0x44800e ('Happy' 0x448032), new resources 0x4480bf ('Bonus' 0x4480e0, 'Bonus2' 0x448100, then ResourceBonusSquareAdd 0x43c4a4 'AddB'), faulty scan 0x44813d ('NoBonus' 0x44815e, 'NoBonus2' 0x44817e, then ResourceBonusSquareRemove 0x43c515), natives join 0x4481bb ('Natives' 0x4481df, 'Natives2' 0x448216), earthquake 0x448271 ('Earthquake' 0x448298, 'Earthquake2' 0x448343), crop plague 0x448417 ('Crop' 0x448438), ion storm 0x4483ab none of its own; which of them run on a given turn depends on the event records in use (indirect call at 0x4487d6 through the handler table 0x4808e4). Of their message posts (0x437021 and 0x437118, a computer player's reaction through 0x470b24, host only) only message 84 of the celebration (0x4480ab) draws, in PsychoPsusieMessageReaction 0x415138 (first generator, 0x415369 and, when that roll passes and the race has clips of the kind, 0x4153a3); messages 71, 72, 74, 75, 76, 79, 85 and 86 have no case there.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                                  ; 0x448774-0x448777
SkirineenScandalRoll 0x448560()     # every turn, before the tests below ; 0x448778
if i32[0x4ed500] > 8 (signed) and u32[0x47fb50] != 0 and u32[0x499c20] == 0     # turn number after 8, Random Events option on, no tutorial running; else the step ends here ; 0x44877d-0x448796
{
    if RandomBelowLimit 0x440678(100, "CreateRnd") < 100 (unsigned)     # 0 to 99: always passes ; 0x448798-0x4487a7
    {
        i32 event_type = RandomBelowLimit 0x440678(8, "CreateRnd2") + 1     # 1 to 8 ; 0x4487a9-0x4487b5
        EventRecordCreateOfType 0x447eb7(event_type)     # the result (1, or 0 when no slot is free) is not read ; 0x4487b6-0x4487b7
    }
    i32 slot_index = 0                                                   ; 0x4487bc
    while slot_index < 25 (signed)     # only the first 25 of the 50 event records; tested at the end of each pass; the first pass always runs ; 0x4487d8-0x4487dc
    {
        ptr slot = 0x5749a0 + slot_index * 0x1c     # event record, 28 bytes ; 0x4487be-0x4487c1
        if u32[slot + 0] != 0     # + 0 event type; 0 = free  ; 0x4487c7-0x4487ca
        {
            call through u32[0x4808e4 + u32[slot + 0] * 4](slot)     # the event type's handler (indirect@0x4487d6); stdcall, one argument ; 0x4487cc-0x4487d6
        }
        slot_index = slot_index + 1                                      ; 0x4487d8
    }
}
frame pop ebx; pop ebp; ret     # eax is left as the last step left it  ; 0x4487de-0x4487e0
```
