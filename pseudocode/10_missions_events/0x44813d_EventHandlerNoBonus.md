# 0x44813d EventHandlerNoBonus
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44813d |
| Name | EventHandlerNoBonus |
| Range | 0x44813d-0x4481bb 126 sha256:a1678f59f5abdab8ed41039f24c009b5bd590371ee412b15b5694ea199816614 |
| System | 10 |
| File | 10_missions_events/0x44813d_EventHandlerNoBonus.md |
| Status | written |
| Build order | 7 |
| Tracker | 1597 |
| Rules | F15.7 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax as EventRecordClear 0x447efd leaves it) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4808a0:i32 bonus resource codes (5 entries: 4 iron, 6 endurium, 2 energy, 1 food, 3 wood; indexed by the draw); 0x4a1300:ptr bonus names (5 text pointers: 'iron deposit', 'endurium deposit', 'energy deposit', 'fertile plot', 'hardwood grove'; indexed by the draw); record+0x4:ptr territory record (0 for a new event); territory+0x30:u16 colonists; territory+0x20:i8 owner |
| Writes | territory + 0x144 + 32 x square (u8 bonus = 0, through ResourceBonusSquareRemove 0x43c515); record+0x0-0x1c:u8 the whole event record set to 0 (through EventRecordClear 0x447efd) |
| Random | second generator x2 @0x44815e,0x44817e |
| Calls | 0x440678 RandomBelowLimit; 0x43c515 ResourceBonusSquareRemove; 0x437021 EventMessagePost; 0x447efd EventRecordClear |
| Called by | ptr@0x4808f8 |
| Data | events.json#tables.random_event_handlers; events.json#tables.bonus_kinds; events.json#tables.event_messages |
| Tests | T3-0x44813d-01 |

## What it does

Handler of event type 5, 'NoBonus' (entry 5 of the handler table 0x4808e4, name table 0x480908 entry 5), the faulty scan: picks a random territory (unless the record already holds one) and, if it has colonists, picks a bonus kind evenly from iron, endurium, energy, food and wood and removes it completely from the first square holding it (ResourceBonusSquareRemove 0x43c515); when one was removed, the owner gets message 79 with the bonus name. The record is freed either way.

## How it is used

Draw order: RandomBelowLimit(territory count, 'NoBonus') at 0x44815e for the territory, only when record + 4 is 0 (always, from the event step); then, only when the territory has colonists, RandomBelowLimit(5, 'NoBonus2') at 0x44817e for the kind, then the callee's own draw RandomBelowLimit(36, 'RemoveB') at 0x43c523 (ResourceBonusSquareRemove 0x43c515) for the starting square. EventRecordClear 0x447efd draws nothing; the message posts 0x437021 and 0x437118 run the computer players' message reaction on the host (indirect call 0x43710b / 0x4371a2), whose draws stand in the files of those reactions (0x4153dd, 0x415138).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44813d-0x448142
ptr record = argument 1     # event record, one of the 50 at 0x5749a0 ; 0x448143
if u32[record + 0x4] != 0     # territory already set: never by the event step, which creates it with 0 ; 0x448146-0x44814a
    ptr territory = u32[record + 0x4]                            ; 0x44814c-0x44814f
else
    i32 drawn = RandomBelowLimit 0x440678(sx16(i16[0x47fb68]) territory count, 'NoBonus')     # 0 to count - 1 ; 0x448151-0x44815e
    territory = 0x4f241e + (drawn + 1) * 0x6ce     # territory record of number drawn + 1 (1 to count); product signed, lower 32 bits kept ; 0x448163-0x44816a
end
if u16[territory + 0x30] colonists != 0                          ; 0x448170-0x448175
    i32 kind = RandomBelowLimit 0x440678(5, 'NoBonus2')     # 0 iron, 1 endurium, 2 energy, 3 food, 4 wood ; 0x448177-0x448183
    i32 removed = ResourceBonusSquareRemove 0x43c515(territory, u32[0x4808a0 + kind * 4] resource code)     # codes 4, 6, 2, 1, 3 ; 0x448185-0x44818d
    if removed != 0                                              ; 0x448192-0x448194
        EventMessagePost 0x437021(sx8(i8[territory + 0x20]) owner, 79, u32[0x4a1300 + kind * 4] bonus name text, territory, 0, 0)     # post message 79, faulty scan ; 0x448196-0x4481a9
    end
end
EventRecordClear 0x447efd(record)     # the event lasts one step either way ; 0x4481ae-0x4481af
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x4481b4-0x4481b8
```
