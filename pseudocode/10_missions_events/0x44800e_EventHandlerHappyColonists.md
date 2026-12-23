# 0x44800e EventHandlerHappyColonists
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44800e |
| Name | EventHandlerHappyColonists |
| Range | 0x44800e-0x4480bf 177 sha256:b4cf0e143455a4b944ad2156f9fa7bb256904c5a8369de321cf27f340cf29265 |
| System | 10 |
| File | 10_missions_events/0x44800e_EventHandlerHappyColonists.md |
| Status | written |
| Build order | 7 |
| Tracker | 1595 |
| Rules | F15.6 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax as EventRecordClear 0x447efd leaves it) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); record+0x4:ptr territory record (0 for a new event); territory+0x20:i8 owner (-1 none); territory+0x30:i16 colonists; territory+0x27:i8 morale; 0x4ed518:i32 player records + 0xc treasury (0x25e-byte records from 0x4ed50c; index the territory owner) |
| Writes | 0x4ed518:i32 player records + 0xc treasury of the territory owner (the larger of 50 and colonists / 10 added; wraps); territory+0x27:u8 morale (set to 100); record+0x0-0x1c:u8 the whole event record set to 0 (through EventRecordClear 0x447efd) |
| Random | second generator x1 @0x448032 |
| Calls | 0x440678 RandomBelowLimit; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x437021 EventMessagePost; 0x447efd EventRecordClear |
| Called by | ptr@0x4808fc |
| Data | events.json#tables.random_event_handlers; events.json#tables.event_messages |
| Tests | T3-0x44800e-01 |

## What it does

Handler of event type 6, 'HappyCol' (entry 6 of the handler table 0x4808e4, name table 0x480908 entry 6), the celebration: picks a random territory (unless the record already holds one) and, if it is settled, has colonists and morale of 90 or more, gives its owner the larger of 50 credits and colonists / 10 (rounded toward zero), sets morale to 100, reassigns workers and posts message 84. The record is freed either way.

## How it is used

Draw order (own draws): one, RandomBelowLimit(territory count, 'Happy') at 0x448032 for the territory, only when record + 4 is 0 (always, from the event step 0x448774). The callees TerritoryWorkersAssignAutomatically 0x4281d3 and EventRecordClear 0x447efd draw nothing; the message posts 0x437021 and 0x437118 run the computer players' message reaction on the host (indirect call 0x43710b / 0x4371a2), whose draws stand in the files of those reactions (0x4153dd, 0x415138).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x44800e-0x448016
ptr record = argument 1     # event record, one of the 50 at 0x5749a0 ; 0x448017
if u32[record + 0x4] != 0     # territory already set: never by the event step, which creates it with 0 ; 0x44801a-0x44801e
    ptr territory = u32[record + 0x4]                            ; 0x448020-0x448023
else
    i32 drawn = RandomBelowLimit 0x440678(sx16(i16[0x47fb68]) territory count, 'Happy')     # 0 to count - 1 ; 0x448025-0x448032
    territory = 0x4f241e + (drawn + 1) * 0x6ce     # territory record of number drawn + 1 (1 to count); product signed, lower 32 bits kept ; 0x448037-0x44803e
end
if sx8(i8[territory + 0x20]) owner != -1 and u16[territory + 0x30] colonists != 0 and sx8(i8[territory + 0x27]) morale >= 90 (signed) ; 0x448044-0x448049, 0x44804b-0x448050, 0x448052-0x448059
    i32 tenth = sx16(i16[territory + 0x30]) / 10     # idiv, rounds toward zero; quotient kept ; 0x44805b-0x448067
    i32 floor_amount = 50                                        ; 0x44806a
    i32 amount = (floor_amount <= tenth (signed)) ? tenth : floor_amount     # the larger of 50 and colonists / 10, read through a pointer to the chosen local ; 0x448071-0x448081
    i32[0x4ed518 + sx8(i8[territory + 0x20]) * 0x25e] = i32[0x4ed518 + sx8(i8[territory + 0x20]) * 0x25e] + amount     # owner's treasury (player records + 0xc); index product signed, lower 32 bits kept; wraps ; 0x448083-0x44808d
    u8[territory + 0x27] = 100     # morale                      ; 0x448094
    TerritoryWorkersAssignAutomatically 0x4281d3(territory)    ; 0x448098-0x448099
    EventMessagePost 0x437021(sx8(i8[territory + 0x20]) owner, 84, territory, amount, 0, 0)     # post message 84, celebration ; 0x44809e-0x4480ab
end
EventRecordClear 0x447efd(record)     # the event lasts one step either way ; 0x4480b0-0x4480b1
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x4480b6-0x4480bc
```
