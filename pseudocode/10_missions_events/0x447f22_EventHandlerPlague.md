# 0x447f22 EventHandlerPlague
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447f22 |
| Name | EventHandlerPlague |
| Range | 0x447f22-0x44800e 236 sha256:d020fe0c47bcdae8cc6008e39a646f4c2359e66a14fbf01e1b91fd830dc808a5 |
| System | 10 |
| File | 10_missions_events/0x447f22_EventHandlerPlague.md |
| Status | written |
| Build order | 8 |
| Tracker | 1594 |
| Rules | F15.2 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax as the last call leaves it) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); record+0x4:ptr territory record; record+0x8:i32 length (turns left; 0 for a new event); territory+0x20:i8 owner (-1 none); territory+0x21:u8 terrain (0 ocean); territory+0x30:i16 colonists; territory+0x1a:i16 territory number; territory+0x1c:u32 flags |
| Writes | record+0x4:ptr territory record (a new event only); record+0x8:i32 length (2 or 3 when new, then 1 less each step); territory+0x1c:u32 flags, bit 0x20 plague (set while it kills, cleared when cured); territory+0x30:u16 colonists (a quarter die); record+0x0-0x1c:u8 the whole event record set to 0 when dropped or cured (through EventRecordClear 0x447efd) |
| Random | second generator x2 @0x447f3d,0x447f76 |
| Calls | 0x440678 RandomBelowLimit; 0x447efd EventRecordClear; 0x437021 EventMessagePost; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x437118 EventMessagePostWithLogValues |
| Called by | ptr@0x4808e8 |
| Data | events.json#tables.random_event_handlers; events.json#tables.event_messages |
| Tests | T3-0x447f22-01 |

## What it does

Handler of event type 1, 'Plague' (entry 1 of the handler table 0x4808e4, name table 0x480908 entry 1): a new plague picks a random territory and needs it settled, on land and with more than 50 colonists, else it is dropped; it gets a length of 2 or 3. Each step after that (the first one included): under 50 colonists, or the length counted down to 0, cures it (flag 0x20 cleared, message 72, record freed); otherwise a quarter of the colonists die (rounded down), workers are reassigned and message 71 gives the deaths and the turns left.

## How it is used

Draw order (own draws): for a new event only (length 0), RandomBelowLimit(territory count, 'Plague') at 0x447f3d for the territory, then, only when the territory qualifies, RandomBelowLimit(2, 'Plague') at 0x447f76 for the length; a plague spread by moving colonists (EventRecordCreateInTerritory 0x447e60, length 2) draws nothing. The callees TerritoryWorkersAssignAutomatically 0x4281d3 and EventRecordClear 0x447efd draw nothing; the message posts 0x437021 and 0x437118 run the computer players' message reaction on the host (indirect call 0x43710b / 0x4371a2), whose draws stand in the files of those reactions (0x4153dd, 0x415138).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x447f22-0x447f26
ptr record = argument 1     # event record, one of the 50 at 0x5749a0 ; 0x447f27
if u32[record + 0x8] == 0     # length 0: a new event, not yet placed ; 0x447f2a-0x447f2e
    i32 drawn = RandomBelowLimit 0x440678(sx16(i16[0x47fb68]) territory count, 'Plague')     # 0 to count - 1 ; 0x447f30-0x447f3d
    u32[record + 0x4] = 0x4f241e + (drawn + 1) * 0x6ce     # territory record of number drawn + 1 (1 to count); product signed, lower 32 bits kept ; 0x447f42-0x447f4f
    ptr placed = u32[record + 0x4]                               ; 0x447f52, 0x447f5c, 0x447f65
    if sx8(i8[placed + 0x20]) owner != -1 and u8[placed + 0x21] terrain != 0 and i16[placed + 0x30] colonists > 50 (signed)     # settled land territory with more than 50 colonists ; 0x447f55-0x447f5a, 0x447f5f-0x447f63, 0x447f68-0x447f6d
        i32 extra = RandomBelowLimit 0x440678(2, 'Plague')     # 0 or 1 ; 0x447f6f-0x447f76
        u32[record + 0x8] = extra + 2     # length 2 or 3; then on to the step below ; 0x447f7b-0x447f81
    else
        EventRecordClear 0x447efd(record)     # dropped without a message ; 0x447f83-0x447f84
        return     # jumps to the frame exit                     ; 0x447f89
    end
end
ptr territory = u32[record + 0x4]                                ; 0x447f8b
if i16[territory + 0x30] colonists >= 50 (signed)                ; 0x447f8e-0x447f93
    u32[record + 0x8] = u32[record + 0x8] - 1     # turns left   ; 0x447f95
    if i32[record + 0x8] > 0 (signed)                            ; 0x447f98-0x447f9d
        territory = u32[record + 0x4]                            ; 0x447fc6, 0x447fd0, 0x447fd7
        i32 deaths = sx16(i16[territory + 0x30]) >> 2     # a quarter of the colonists; sar, rounds toward minus infinity ; 0x447fc9-0x447fcd
        u32[territory + 0x1c] = u32[territory + 0x1c] | 0x20     # flags: plague ; 0x447fd3
        u16[territory + 0x30] = trunc16(u16[territory + 0x30] - trunc16(deaths))     # colonists ; 0x447fda
        TerritoryWorkersAssignAutomatically 0x4281d3(u32[record + 0x4]) ; 0x447fde-0x447fe1
        EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]) owner, 71, territory, deaths, u32[record + 0x8] turns left, 0, sx16(i16[territory + 0x1a]) territory number, 0)     # post message 71 with the two extra log fields; territory reloaded from record + 4 at 0x447fe8 and 0x447ffb ; 0x447fe6-0x448003
        return     # falls into the frame exit                   ; 0x448003
    end
end
# cured: fewer than 50 colonists, or the length has run out
territory = u32[record + 0x4]                                    ; 0x447f9f, 0x447fb1
u32[territory + 0x1c] = u32[territory + 0x1c] & 0xffffffdf     # flags: plague cleared ; 0x447fa2
EventMessagePost 0x437021(sx8(i8[territory + 0x20]) owner, 72, u32[record + 0x4] territory, 0, 0, 0)     # post message 72, plague over ; 0x447fa6-0x447faf, 0x447fb4-0x447fb9
EventRecordClear 0x447efd(record)                                ; 0x447fbe-0x447fbf
return     # jumps to the frame exit                             ; 0x447fc4
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x448008-0x44800b
```
