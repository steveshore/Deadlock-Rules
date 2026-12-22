# 0x448271 EventHandlerEarthquake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448271 |
| Name | EventHandlerEarthquake |
| Range | 0x448271-0x4483ab 314 sha256:bb9cfc3e9d2c41e97a4768289d2dcab07e35db52e264f7506a92eac61426439a |
| System | 10 |
| File | 10_missions_events/0x448271_EventHandlerEarthquake.md |
| Status | written |
| Build order | 7 |
| Tracker | 1599 |
| Rules | F15.4 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax as EventRecordClear 0x447efd leaves it) |
| Reads | record+4:ptr territory record (0 for a new event); 0x47fb68:i16 territory count; 0x4f241e:territory records of 0x6ce bytes (territories 1 to the count); territory+0x30:i16 colonists; territory+0x20:i8 owner; territory+0x21:i8 terrain (passed on, never read by the callee); territory+0x154:ptr building record of each of the 36 slots, 32 bytes each; building+4:i8 type; building+0x14:i16 labor left; 0x4ed50c:player records of 0x25e bytes (owner's record passed to 0x4295cd); 0x4a1314-0x4a1330:ptr earthquake damage words of message 75, 7 string pointers |
| Writes | building+0x14:u16 labor left (raised by the damage, at most the full labor); record+0x0-0x1c:u8 the whole event record set to 0 (through EventRecordClear 0x447efd) |
| Random | second generator x1 @0x448298; second generator xN @0x448343 loop |
| Calls | 0x440678 RandomBelowLimit; 0x4295cd PriceOfBuildingType; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x437021 EventMessagePost; 0x447efd EventRecordClear |
| Called by | ptr@0x4808ec |
| Data | events.json#tables.random_event_handlers; events.json#tables.event_messages; events.json#tables.earthquake_words |
| Tests | T3-0x448271-01 |

## What it does

Handler of event type 2, 'Earthquake' (entry 2 of the handler table 0x4808e4; name table 0x480908 entry 2 points to 'Earthquake'), spec F15.4: a new event picks a territory from 1 to the territory count at random; if it has colonists, each of its 36 building slots in order has a 25% chance of 50 labor of damage (labor left raised, at most to the building's full labor from PriceOfBuildingType 0x4295cd), repeated while each new roll succeeds. The damage word is entry ((damage x 100 / labor built) / 20) + 1 of 0x4a1314 (both divisions signed, rounding toward zero; entry 0 'no' without damage), the colonists are put to work and the owner gets message 75 with the territory and the 16-bit value; the record is cleared in every case.

## How it is used

Reached only through entry 2 of the handler table 0x4808e4, from the event step 0x448774. Draw order: RandomBelowLimit 0x440678 (second generator) for the territory pick @0x448298 only for a new event (record + 4 is 0, as EventRecordCreateOfType 0x447eb7 leaves it); then, for each building slot 0 to 35 holding a building that is not yet fully damaged, rolls below 100 @0x448343 until one is 25 or more or the building's labor left reaches its full labor; the callees PriceOfBuildingType, TerritoryWorkersAssignAutomatically and EventRecordClear draw none, and 0x437021 (event-message poster) draws nothing: message 75, posted here (0x448395), has no case in the computer players' reaction routines 0x4153dd and 0x415138 that its indirect call at 0x43710b runs through the table 0x470b24.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x44; push ebx; push esi; push edi ; 0x448271-0x448279
ptr record = argument 1     # event record                      ; 0x44827a
if u32[record + 4] != 0     # the event already has its territory ; 0x44827d-0x448281
    ptr territory = u32[record + 4]                              ; 0x448283-0x448289
else
    # a new event: pick its territory; the second argument is the debug label 'Earthquake' (never read)
    i32 pick = RandomBelowLimit 0x440678(sx16(i16[0x47fb68]) territory count, 0x48093b) ; 0x44828b-0x448298
    territory = 0x4f241e + (pick + 1) * 0x6ce     # territories 1 to the count; product signed, lower 32 bits kept ; 0x44829d-0x4482a4
end
if u16[territory + 0x30] colonists != 0                          ; 0x4482aa-0x4482af
    i32 damage = 0     # labor of damage done (local_0x4)        ; 0x4482b5-0x4482b7
    i32 labor_built = 0     # labor already built, all buildings (local_0x8) ; 0x4482ba-0x4482bc
    i32 word_index = 0     # entry of the 16-bit value table 0x4a1314 (local_0xc) ; 0x4482bf-0x4482c1
    i32 slot = 0                                                 ; 0x4482c4
    while slot < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44834d-0x448351
        ptr building = u32[territory + 0x154 + slot * 32]     # building slots of 32 bytes; 0 when empty ; 0x4482c6-0x4482cb
        if building != 0                                         ; 0x4482d2-0x4482d4
            # price: 13 32-bit numbers at local_0x44; + 0 is the labor cost
            PriceOfBuildingType 0x4295cd(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e owner's player record, sx8(i8[building + 4]) type, sx8(i8[territory + 0x21]) terrain, address of price) ; 0x4482d6-0x4482f5
            labor_built = labor_built + (i32[price + 0] labor_cost - sx16(i16[building + 0x14]) labor_left) ; 0x4482fa-0x448303
            # loop on the damage rolls: entered at its test (0x448306 jumps to 0x448333)
            while sx16(i16[building + 0x14]) < i32[price + 0] (signed)     # not yet fully damaged ; 0x448306, 0x448333-0x44833a
                # the second argument is the debug label 'Earthquake2' (never read)
                i32 roll = RandomBelowLimit 0x440678(100, 0x4809a9) ; 0x44833c-0x448343
                if roll >= 25 (unsigned), break     # 25% chance to go on ; 0x448348-0x44834b
                i32 raised = sx16(i16[building + 0x14]) + 50     # (local_0x10) ; 0x448308-0x44830f
                if i32[price + 0] < raised (signed)              ; 0x448312-0x448318
                    i32 new_left = i32[price + 0]     # read through the address of local_0x44 ; 0x44831a-0x44831d, 0x448322
                else
                    new_left = raised     # read through the address of local_0x10; also on a tie ; 0x44831f-0x448322
                end
                damage = damage + (new_left - sx16(i16[building + 0x14])) ; 0x448324-0x44832c
                u16[building + 0x14] labor_left = trunc16(new_left) ; 0x44832f
            end
        end
        slot = slot + 1                                          ; 0x44834d
    end
    if labor_built != 0                                          ; 0x448357-0x44835b
        # two signed divisions (cdq; idiv), each rounding toward zero, quotients kept
        word_index = ((damage * 100) / labor_built) / 20     # product signed, lower 32 bits kept ; 0x44835d-0x44836d
    end
    if damage != 0, word_index = word_index + 1                  ; 0x448370-0x448376
    TerritoryWorkersAssignAutomatically 0x4281d3(territory)    ; 0x448379-0x44837a
    # message 75 to the territory's owner, with the territory and the damage word (u32[0x4a1314 + word_index * 4], a string pointer)
    EventMessagePost 0x437021(sx8(i8[territory + 0x20]) owner, 0x4b, territory, u32[0x4a1314 + word_index * 4], 0, 0)     # post event message ; 0x44837f-0x448395
end
EventRecordClear 0x447efd(record)     # the event is over in every case; argument 1 is read again ; 0x44839a-0x44839d
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     ; 0x4483a2-0x4483a8
```
