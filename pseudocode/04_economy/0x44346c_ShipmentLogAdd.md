# 0x44346c ShipmentLogAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44346c |
| Name | ShipmentLogAdd |
| Range | 0x44346c-0x443516 170 sha256:749463bd65e7ebf35f1feb74788e8a4df279682e5b33d510c153f7f535111499 |
| System | 4 |
| File | 04_economy/0x44346c_ShipmentLogAdd.md |
| Status | written |
| Build order | 7 |
| Tracker | 1433 |
| Rules | F22.1 |
| Arguments | stdcall ret 0x14; destination:ptr@[ebp+8] (territory record); source:ptr@[ebp+0xc] (territory record); resource:i32@[ebp+0x10]; amount:i32@[ebp+0x14]; fee:i32@[ebp+0x18] |
| Returns | none |
| Reads | 0x47ff74:i32 shipment log count (0 to 100); 0x5720ec:shipment log, 100 entries of 20 bytes (i32 source territory number, i32 destination territory number, i32 resource, i32 amount, i32 fee; the address is used as a number); 0x4dd920:u32 local player; 0x4a1760:ptr text 'No Slots to record Shipments' (points to 0x4a608c); source + 0x1a (i16 territory number), destination + 0x1a (i16 territory number) |
| Writes | 0x47ff74:i32 shipment log count (+1 for a new entry); 0x5720ec:shipment log entries (+ 0xc amount and + 0x10 fee added to a matching entry, wrapping; or all five fields of a new entry) |
| Random | none |
| Calls | 0x437021 EventMessagePost |
| Called by | 0x4440a0 MaterialCollectByShipping |
| Data | none |
| Tests |  |

## What it does

Writes one shipment to the shipment log (spec F22.1): an entry with the same source, destination and resource gets the amount and fee added; otherwise a new entry is added while the log holds fewer than 100; with the log full the local player gets message 97 with the text 'No Slots to record Shipments' and the shipment is not logged.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x44346c-0x443470
ptr source = argument 2                                          ; 0x443471
ptr destination = argument 1                                     ; 0x443474
i32 index = 0                                                    ; 0x443477
go to test                                                       ; 0x443479
loop: ptr entry = 0x5720ec + index * 20     # shipment log entry of five 32-bit numbers ; 0x44347b-0x443483
if sx16(i16[source + 0x1a]) == i32[entry] and sx16(i16[destination + 0x1a]) == i32[entry + 4] and i32[entry + 8] == argument 3     # same source and destination territory numbers, same resource ; 0x443489-0x4434a0
    i32[entry + 0xc] = i32[entry + 0xc] + argument 4     # amount, wraps ; 0x4434a2-0x4434a5
    i32[entry + 0x10] = i32[entry + 0x10] + argument 5     # fee, wraps ; 0x4434a8-0x4434ab
    return     # jumps to the frame exit                         ; 0x4434ae
end
index = index + 1                                                ; 0x4434b0
test: if index < i32[0x47ff74] (signed), go to loop     # shipment log count ; 0x4434b1-0x4434b7
if i32[0x47ff74] < 100 (signed)                                  ; 0x4434b9-0x4434c0
    ptr entry = 0x5720ec + index * 20     # the first free entry (index = count) ; 0x4434c2-0x4434ca
    i32[entry] = sx16(i16[source + 0x1a])     # source territory number ; 0x4434d0-0x4434d4
    i32[entry + 4] = sx16(i16[destination + 0x1a])     # destination territory number ; 0x4434d6-0x4434da
    i32[entry + 8] = argument 3     # resource                   ; 0x4434dd-0x4434e0
    i32[entry + 0xc] = argument 4     # amount                   ; 0x4434e3-0x4434e6
    i32[entry + 0x10] = argument 5     # fee                     ; 0x4434e9-0x4434ec
    i32[0x47ff74] = i32[0x47ff74] + 1                            ; 0x4434ef
    return     # jumps to the frame exit                         ; 0x4434f5
end
EventMessagePost 0x437021(u32[0x4dd920], 97, u32[0x4a1760], 0, 0, 0)     # log full: post message 97 to the local player with the text 'No Slots to record Shipments' ; 0x4434f7-0x44350b
frame pop esi; pop ebx; pop ebp; ret 0x14                        ; 0x443510-0x443513
```
