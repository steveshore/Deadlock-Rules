# 0x448417 EventHandlerCropPlague
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448417 |
| Name | EventHandlerCropPlague |
| Range | 0x448417-0x448491 122 sha256:070d8b29348f680a64ecb3eec2be370707b069a8230b85ff5ed34b053a8eb1ac |
| System | 10 |
| File | 10_missions_events/0x448417_EventHandlerCropPlague.md |
| Status | written |
| Build order | 7 |
| Tracker | 1601 |
| Rules | F15.3 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax as EventRecordClear 0x447efd leaves it) |
| Reads | record+4:ptr territory record (0 for a new event); 0x47fb68:i16 territory count; 0x4f241e:territory records of 0x6ce bytes (territories 1 to the count); territory+0x20:i8 owner (-1 none); territory+0x21:u8 terrain (0 ocean); territory+0x3e:i32 Food stockpile (resource 1) |
| Writes | territory+0x3e:i32 Food stockpile (the half taken off); territory+0x1c:u32 flags, bit 0x40 crop-plague icon set; record+0x0-0x1c:u8 the whole event record set to 0 (through EventRecordClear 0x447efd) |
| Random | second generator x1 @0x448438 |
| Calls | 0x440678 RandomBelowLimit; 0x437021 EventMessagePost; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x447efd EventRecordClear |
| Called by | ptr@0x4808f0 |
| Data | events.json#tables.random_event_handlers; events.json#tables.event_messages |
| Tests | T3-0x448417-01 |

## What it does

Handler of event type 3, 'CropPlague' (entry 3 of the handler table 0x4808e4; name table 0x480908 entry 3 points to 'CropPlague'), spec F15.3: a new event picks a territory from 1 to the territory count at random; if it is settled (owner not -1), land and has food stored, half the food (sar, rounding toward minus infinity) is burned, the owner gets message 74 with the territory and the amount, the crop-plague icon flag (territory + 0x1c bit 0x40) is set and the colonists are put to work. The record is cleared in every case, so a plague with a territory (Poison Land, F27.5) also runs only once.

## How it is used

Reached only through entry 3 of the handler table 0x4808e4, from the event step 0x448774. Draw order: its one draw, RandomBelowLimit 0x440678 (second generator) for the territory pick @0x448438, comes only for a new event (record + 4 is 0, as EventRecordCreateOfType 0x447eb7 leaves it); the callees TerritoryWorkersAssignAutomatically and EventRecordClear draw none, and 0x437021 (event-message poster) draws nothing: message 74, posted here (0x44846f), has no case in the computer players' reaction routines 0x4153dd and 0x415138 that its indirect call at 0x43710b runs through the table 0x470b24.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x448417-0x44841c
ptr record = argument 1     # event record                      ; 0x44841d
if u32[record + 4] != 0     # the event already has its territory ; 0x448420-0x448424
    ptr territory = u32[record + 4]                              ; 0x448426-0x448429
else
    # a new event: pick its territory; the second argument is the debug label 'Crop' (never read)
    i32 pick = RandomBelowLimit 0x440678(sx16(i16[0x47fb68]) territory count, 0x4809b5) ; 0x44842b-0x448438
    territory = 0x4f241e + (pick + 1) * 0x6ce     # territories 1 to the count; product signed, lower 32 bits kept ; 0x44843d-0x448444
end
if sx8(i8[territory + 0x20]) owner + 1 != 0     # settled: owner is not -1 ; 0x44844a-0x44844f
    if u8[territory + 0x21] terrain != 0     # land (0 is ocean)  ; 0x448451-0x448455
        if u32[territory + 0x3e] food != 0     # stockpile of resource 1, Food ; 0x448457-0x44845b
            i32 burned = i32[territory + 0x3e] >> 1     # sar: signed, rounds toward minus infinity ; 0x44845d-0x448460
            # message 74 to the territory's owner, with the territory and the food burned
            EventMessagePost 0x437021(sx8(i8[territory + 0x20]) owner, 0x4a, territory, burned, 0, 0)     # post event message ; 0x448462-0x44846f
            i32[territory + 0x3e] = i32[territory + 0x3e] - sx16(trunc16(burned))     # only the lower 16 bits of the half, sign-extended, are taken off ; 0x448474-0x448477
            u32[territory + 0x1c] flags = u32[territory + 0x1c] | 0x40     # crop-plague icon on ; 0x44847a
            TerritoryWorkersAssignAutomatically 0x4281d3(territory) ; 0x44847e-0x44847f
        end
    end
end
EventRecordClear 0x447efd(record)     # the event is over in every case ; 0x448484-0x448485
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                 ; 0x44848a-0x44848e
```
