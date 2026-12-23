# 0x4480bf EventHandlerNewBonus
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4480bf |
| Name | EventHandlerNewBonus |
| Range | 0x4480bf-0x44813d 126 sha256:b65935918a5c1a83ea5efbcf119598cf2b297da7e423e43721f20242973868e0 |
| System | 10 |
| File | 10_missions_events/0x4480bf_EventHandlerNewBonus.md |
| Status | written |
| Build order | 7 |
| Tracker | 1596 |
| Rules | F15.7 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax as EventRecordClear 0x447efd leaves it) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4808a0:i32 bonus resource codes (5 entries: 4 iron, 6 endurium, 2 energy, 1 food, 3 wood; indexed by the draw); 0x4a1300:ptr bonus names (5 text pointers: 'iron deposit', 'endurium deposit', 'energy deposit', 'fertile plot', 'hardwood grove'; indexed by the draw); record+0x4:ptr territory record (0 for a new event); territory+0x30:u16 colonists; territory+0x20:i8 owner |
| Writes | territory + 0x144 + 32 x square (u8 bonus, through ResourceBonusSquareAdd 0x43c4a4); record+0x0-0x1c:u8 the whole event record set to 0 (through EventRecordClear 0x447efd) |
| Random | second generator x2 @0x4480e0,0x448100 |
| Calls | 0x440678 RandomBelowLimit; 0x43c4a4 ResourceBonusSquareAdd; 0x437021 EventMessagePost; 0x447efd EventRecordClear |
| Called by | ptr@0x480900 |
| Data | events.json#tables.random_event_handlers; events.json#tables.bonus_kinds; events.json#tables.event_messages |
| Tests | T3-0x4480bf-01 |

## What it does

Handler of event type 7, 'NewBonus' (entry 7 of the handler table 0x4808e4, name table 0x480908 entry 7), new resources: picks a random territory (unless the record already holds one) and, if it has colonists, picks a bonus kind evenly from iron, endurium, energy, food and wood and gives it to a free square of the matching type (ResourceBonusSquareAdd 0x43c4a4); when a square got it, the owner gets message 85 with the bonus name. The record is freed either way.

## How it is used

Draw order: RandomBelowLimit(territory count, 'Bonus') at 0x4480e0 for the territory, only when record + 4 is 0 (always, from the event step); then, only when the territory has colonists, RandomBelowLimit(5, 'Bonus2') at 0x448100 for the kind, then the callee's own draw RandomBelowLimit(36, 'AddB') at 0x43c4b7 (ResourceBonusSquareAdd 0x43c4a4) for the starting square. EventRecordClear 0x447efd draws nothing; the message posts 0x437021 and 0x437118 run the computer players' message reaction on the host (indirect call 0x43710b / 0x4371a2), whose draws stand in the files of those reactions (0x4153dd, 0x415138).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4480bf-0x4480c4
ptr record = argument 1     # event record, one of the 50 at 0x5749a0 ; 0x4480c5
if u32[record + 0x4] != 0     # territory already set: never by the event step, which creates it with 0 ; 0x4480c8-0x4480cc
    ptr territory = u32[record + 0x4]                            ; 0x4480ce-0x4480d1
else
    i32 drawn = RandomBelowLimit 0x440678(sx16(i16[0x47fb68]) territory count, 'Bonus')     # 0 to count - 1 ; 0x4480d3-0x4480e0
    territory = 0x4f241e + (drawn + 1) * 0x6ce     # territory record of number drawn + 1 (1 to count); product signed, lower 32 bits kept ; 0x4480e5-0x4480ec
end
if u16[territory + 0x30] colonists != 0                          ; 0x4480f2-0x4480f7
    i32 kind = RandomBelowLimit 0x440678(5, 'Bonus2')     # 0 iron, 1 endurium, 2 energy, 3 food, 4 wood ; 0x4480f9-0x448105
    i32 added = ResourceBonusSquareAdd 0x43c4a4(territory, u32[0x4808a0 + kind * 4] resource code)     # codes 4, 6, 2, 1, 3 ; 0x448107-0x44810f
    if added != 0                                                ; 0x448114-0x448116
        EventMessagePost 0x437021(sx8(i8[territory + 0x20]) owner, 85, u32[0x4a1300 + kind * 4] bonus name text, territory, 0, 0)     # post message 85, new resources ; 0x448118-0x44812b
    end
end
EventRecordClear 0x447efd(record)     # the event lasts one step either way ; 0x448130-0x448131
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x448136-0x44813a
```
