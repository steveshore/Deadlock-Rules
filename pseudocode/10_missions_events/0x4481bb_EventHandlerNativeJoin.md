# 0x4481bb EventHandlerNativeJoin
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4481bb |
| Name | EventHandlerNativeJoin |
| Range | 0x4481bb-0x448271 182 sha256:93522b2f790c47700996b25b71b1d48566da12e941f5317787f2d110de06ed77 |
| System | 10 |
| File | 10_missions_events/0x4481bb_EventHandlerNativeJoin.md |
| Status | written |
| Build order | 7 |
| Tracker | 1598 |
| Rules | F15.8 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax as EventRecordClear 0x447efd leaves it) |
| Reads | record+4:ptr territory record (0 for a new event); 0x47fb68:i16 territory count; 0x4f241e:territory records of 0x6ce bytes (territories 1 to the count); territory+0x30:i16 colonists; territory+0x27:i8 morale; territory+0x20:i8 owner |
| Writes | territory+0x30:u16 colonists (the joined number added, 16-bit); record+0x0-0x1c:u8 the whole event record set to 0 (through EventRecordClear 0x447efd) |
| Random | second generator x2 @0x4481df,0x448216 |
| Calls | 0x440678 RandomBelowLimit; 0x43f788 HousingRoomOfTerritory; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x437021 EventMessagePost; 0x447efd EventRecordClear |
| Called by | ptr@0x480904 |
| Data | events.json#tables.random_event_handlers; events.json#tables.event_messages |
| Tests | T3-0x4481bb-01 |

## What it does

Handler of event type 8, 'NativeJoin' (entry 8 of the handler table 0x4808e4; name table 0x480908 entry 8 points to 'NativeJoin'), spec F15.8: a new event picks a territory from 1 to the territory count at random; if it has colonists, room left in its housing (HousingRoomOfTerritory 0x43f788) and morale above 80, (1 + a random number below 10) x morale colonists join, cut to the free housing room, the colonists are put to work (0x4281d3) and the owner gets message 86 with the number and the territory. The record is cleared in every case.

## How it is used

Reached only through entry 8 of the handler table 0x4808e4, from the event step 0x448774. Draw order: RandomBelowLimit 0x440678 (second generator) for the territory pick @0x4481df only for a new event (record + 4 is 0, as EventRecordCreateOfType 0x447eb7 leaves it), then the factor below 10 @0x448216 only when the territory meets all three conditions; the callees HousingRoomOfTerritory, TerritoryWorkersAssignAutomatically and EventRecordClear draw none, and 0x437021 (event-message poster) draws nothing: message 86, posted here (0x44825d), has no case in the computer players' reaction routines 0x4153dd and 0x415138 that its indirect call at 0x43710b runs through the table 0x470b24.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x4481bb-0x4481c3
ptr record = argument 1     # event record                      ; 0x4481c4
if u32[record + 4] != 0     # the event already has its territory ; 0x4481c7-0x4481cb
    ptr territory = u32[record + 4]                              ; 0x4481cd-0x4481d0
else
    # a new event: pick its territory
    # the second argument is the debug label 'Natives' (never read)
    i32 pick = RandomBelowLimit 0x440678(sx16(i16[0x47fb68]) territory count, 0x480998) ; 0x4481d2-0x4481df
    territory = 0x4f241e + (pick + 1) * 0x6ce     # territories 1 to the count; product signed, lower 32 bits kept ; 0x4481e4-0x4481eb
end
if u16[territory + 0x30] colonists != 0                          ; 0x4481f1-0x4481f6
    i32 housing = HousingRoomOfTerritory 0x43f788(territory)     ; 0x4481f8-0x4481f9
    if housing > sx16(i16[territory + 0x30]) (signed)     # room left in the housing ; 0x4481fe-0x448204
        if sx8(i8[territory + 0x27]) morale > 80 (signed)        ; 0x448206-0x44820d
            # the second argument is the debug label 'Natives2' (never read)
            i32 factor = RandomBelowLimit 0x440678(10, 0x4809a0) + 1     # 1 to 10 ; 0x44820f-0x44821b
            i32 arrivals = factor * sx8(i8[territory + 0x27])     # one-operand imul: signed, lower 32 bits kept (local_0x4) ; 0x44821c-0x448222
            housing = HousingRoomOfTerritory 0x43f788(territory)     # asked again ; 0x448225-0x448226
            i32 room = housing - sx16(i16[territory + 0x30])     # free housing room (local_0x8) ; 0x44822b-0x448234
            if room < arrivals (signed)                          ; 0x448237-0x44823a
                i32 joined = room     # read through the address of local_0x8 ; 0x44823c-0x44823f, 0x448244
            else
                joined = arrivals     # read through the address of local_0x4; also on a tie ; 0x448241-0x448244
            end
            u16[territory + 0x30] = trunc16(u16[territory + 0x30] + trunc16(joined))     # colonists added, 16-bit ; 0x448246
            TerritoryWorkersAssignAutomatically 0x4281d3(territory)     # new colonists go to work ; 0x44824a-0x44824b
            # message 86 to the territory's owner (signed byte territory + 0x20), with the number joined and the territory
            EventMessagePost 0x437021(sx8(i8[territory + 0x20]) owner, 0x56, joined, territory, 0, 0)     # post event message ; 0x448250-0x44825d
        end
    end
end
EventRecordClear 0x447efd(record)     # the event is over in every case ; 0x448262-0x448263
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x448268-0x44826e
```
