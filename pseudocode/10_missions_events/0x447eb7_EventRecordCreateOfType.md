# 0x447eb7 EventRecordCreateOfType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447eb7 |
| Name | EventRecordCreateOfType |
| Range | 0x447eb7-0x447efd 70 sha256:cb8870f856ad982c65a38cf119e93e3da6046fbdd2515732c1a7201893e4a09c |
| System | 10 |
| File | 10_missions_events/0x447eb7_EventRecordCreateOfType.md |
| Status | written |
| Build order | 0 |
| Tracker | 1591 |
| Rules | F15.1 |
| Arguments | stdcall ret 4; event_type:i32@[ebp+8] (event type 1 to 8) |
| Returns | i32@eax 1 when a free slot was filled, 0 when all 50 slots are taken |
| Reads | 0x5749a0:u32 event records + 0x0 type (0 = free; 50 records of 0x1c bytes scanned, 0x5749a0-0x574f18; records 25 to 49 lie on the deal log 0x574c5c, and RandomEventTurnStep 0x448774 runs only 0 to 24) |
| Writes | 0x5749a0:u32 event records + 0x0 type (the first free one of 50 records of 0x1c bytes, 0x5749a0-0x574f18), + 0x8 (i32 count set to 0: marks a new event; + 0x4 is not written) |
| Random | none |
| Calls | none |
| Called by | 0x448774 RandomEventTurnStep |
| Data | events.json#tables.random_event_handlers |
| Tests | T3-0x447eb7-01 |

## What it does

Puts a new event of the given type into the first free slot of the 50 event records and sets its count (+8) to 0, so its handler picks its own territory when it first runs; returns 1, or 0 when no slot is free.

## How it is used

The event step 0x448774 calls it once a turn with the type random below 8, plus 1 (0x4487b7, F15.1).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x447eb7-0x447eba
i32 event_type = argument 1                                      ; 0x447ebb
ptr events = 0x5749a0     # event records, 50 x 0x1c bytes       ; 0x447ebe
i32 slot = 0                                                     ; 0x447ec3
while slot < 50 (signed)     # tested at the end of each pass; the first pass always runs ; 0x447ef1-0x447ef4
    i32 offset = slot * 7     # (slot << 3) - slot; record is offset * 4 = slot * 0x1c ; 0x447ec5-0x447eca
    if u32[events + offset * 4] == 0     # type 0: the slot is free ; 0x447ecc-0x447ed0
        offset = slot * 7                                        ; 0x447ed2-0x447ed7
        u32[events + offset * 4] = event_type     # record + 0 type ; 0x447ed9
        offset = slot * 7     # in eax                           ; 0x447edc-0x447ee1
        u32[events + offset * 4 + 8] = 0     # record + 8 count: 0 marks a new event; record + 4 is not written ; 0x447ee3-0x447ee5
        return 1     # jumps to the frame exit                   ; 0x447ee9-0x447eee
    end
    slot = slot + 1                                              ; 0x447ef0
end
return 0     # all 50 slots taken                                ; 0x447ef6
frame pop ebx; pop ebp; ret 4     # returns eax                  ; 0x447ef8-0x447efa
```
