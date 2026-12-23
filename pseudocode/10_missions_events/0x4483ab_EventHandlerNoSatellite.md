# 0x4483ab EventHandlerNoSatellite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4483ab |
| Name | EventHandlerNoSatellite |
| Range | 0x4483ab-0x448417 108 sha256:cae2deabf9b8b223bda7892b8bddc67517690fb9f8ab1f85355281807711eaf2 |
| System | 10 |
| File | 10_missions_events/0x4483ab_EventHandlerNoSatellite.md |
| Status | written |
| Build order | 7 |
| Tracker | 1600 |
| Rules | F15.5 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax as the last call leaves it) |
| Reads | record+0x8:i32 countdown (0 for a new event); 0x571da0:u32 event flags, bit 0 ion storm on (read as a byte at 0x4483b8) |
| Writes | record+0x8:i32 countdown (2 for a new storm, then 1 less each step; a record freed at 0x4483c2 is left at -1 until it is cleared again); 0x571da0:u32 event flags, bit 0 ion storm (set on the first run, cleared on the second); record+0x0-0x1c:u8 the whole event record set to 0 (through EventRecordClear 0x447efd) |
| Random | none |
| Calls | 0x447efd EventRecordClear; 0x441d36 SeenLevelsOfAllTerritoriesRefresh; 0x437021 EventMessagePost |
| Called by | ptr@0x4808f4 |
| Data | events.json#tables.random_event_handlers; events.json#tables.event_messages |
| Tests | T3-0x4483ab-01 |

## What it does

Handler of event type 4, 'NoSatellite' (entry 4 of the handler table 0x4808e4, name table 0x480908 entry 4), the ion storm: a new storm sets its countdown to 2; counted down to 1 it sets the storm flag (0x571da0 bit 0), refreshes seen levels (0x441d36) and posts message 76 to players 0 to 6; counted down to 0 it clears the flag, refreshes seen levels and frees the record. A new storm that finds the flag already set frees its record, then runs on to the end branch: the flag is cleared, seen levels refreshed and the record freed again, with no message.

## How it is used

Draws nothing of its own; EventRecordClear 0x447efd and 0x441d36 draw nothing; the message posts 0x437021 and 0x437118 run the computer players' message reaction on the host (indirect call 0x43710b / 0x4371a2), whose draws stand in the files of those reactions (0x4153dd, 0x415138).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4483ab-0x4483ae
ptr record = argument 1     # event record, one of the 50 at 0x5749a0 ; 0x4483af
if u32[record + 0x8] == 0     # countdown 0: a new event        ; 0x4483b2-0x4483b6
    if (u8[0x571da0] & 1) != 0     # a storm is already on       ; 0x4483b8-0x4483bf
        EventRecordClear 0x447efd(record)     # frees this record, then jumps on to the countdown with record + 8 now 0 ; 0x4483c1-0x4483c7
    else
        u32[record + 0x8] = 2                                    ; 0x4483c9
    end
end
u32[record + 0x8] = u32[record + 0x8] - 1     # a cleared record goes from 0 to -1 ; 0x4483d0
if i32[record + 0x8] > 0 (signed)     # the first run of a new storm ; 0x4483d3-0x4483d8
    u32[0x571da0] = u32[0x571da0] | 1     # ion storm flag on       ; 0x4483da
    call 0x441d36()     # refresh seen levels                    ; 0x4483e1
    i32 player = 0                                               ; 0x4483e6
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4483f9-0x4483fc
        EventMessagePost 0x437021(player, 76, 0, 0, 0, 0)     # post message 76, ion storm ; 0x4483e8-0x4483f3
        player = player + 1                                      ; 0x4483f8
    end
    return     # jumps to the frame exit                         ; 0x4483fe
else
    u32[0x571da0] = u32[0x571da0] & 0xfffffffe     # ion storm flag off ; 0x448400
    call 0x441d36()     # refresh seen levels                    ; 0x448407
    EventRecordClear 0x447efd(record)                            ; 0x44840c-0x44840d
end
frame pop ebx; pop ebp; ret 4                                    ; 0x448412-0x448414
```
