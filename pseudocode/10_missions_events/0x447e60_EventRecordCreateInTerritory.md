# 0x447e60 EventRecordCreateInTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447e60 |
| Name | EventRecordCreateInTerritory |
| Range | 0x447e60-0x447eb7 87 sha256:221529f565cf404810b6df37143562799400c72afb912da74b2cf1ca6b812a48 |
| System | 10 |
| File | 10_missions_events/0x447e60_EventRecordCreateInTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 1590 |
| Rules | F15.2; F27.5 |
| Arguments | stdcall ret 0xc; event_type:i32@[ebp+8] (event type 1 to 8; callers pass 1 plague, 3 crop plague); territory:ptr@[ebp+0xc] (territory record); length:i32@[ebp+0x10] (turn count, 2 at both callers) |
| Returns | i32@eax 1 when a free slot was filled, 0 when all 50 slots are taken |
| Reads | 0x5749a0:u32 event records + 0x0 type (0 = free; 50 records of 0x1c bytes scanned, 0x5749a0-0x574f18; records 25 to 49 lie on the deal log 0x574c5c, and RandomEventTurnStep 0x448774 runs only 0 to 24) |
| Writes | 0x5749a0:u32 event records + 0x0 type (the first free one of 50 records of 0x1c bytes, 0x5749a0-0x574f18), + 0x4 (ptr territory record), + 0x8 (i32 length) |
| Random | none |
| Calls | none |
| Called by | 0x43f65c ColonistMoveCheckAndApply; 0x451365 MissionPassResultsApply |
| Data | events.json#tables.random_event_handlers |
| Tests | T3-0x447e60-01 |

## What it does

Puts an event of the given type into the first free slot of the 50 event records (type 16-bit value 0), with its territory and its length; returns 1, or 0 when no slot is free.

## How it is used

Moving colonists out of a plague territory starts a plague (type 1, length 2) in the destination (0x43f749, F15.2); a successful Poison Land starts a crop plague (type 3, length 2) in the target (0x451ad0, F27.5).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x447e60-0x447e64
ptr territory = argument 2                                       ; 0x447e65
i32 event_type = argument 1                                      ; 0x447e68
ptr events = 0x5749a0     # event records, 50 x 0x1c bytes       ; 0x447e6b
i32 slot = 0                                                     ; 0x447e70
while slot < 50 (signed)     # tested at the end of each pass; the first pass always runs ; 0x447eaa-0x447ead
    i32 offset = slot * 7     # (slot << 3) - slot; record is offset * 4 = slot * 0x1c ; 0x447e72-0x447e77
    if u32[events + offset * 4] == 0     # type 0: the slot is free ; 0x447e79-0x447e7d
        offset = slot * 7                                        ; 0x447e7f-0x447e84
        u32[events + offset * 4] = event_type     # record + 0 type ; 0x447e86
        offset = slot * 7                                        ; 0x447e89-0x447e8e
        i32 length = argument 3                                  ; 0x447e90
        u32[events + offset * 4 + 8] = length     # record + 8 length (turn count) ; 0x447e93
        offset = slot * 7     # in eax                           ; 0x447e97-0x447e9c
        u32[events + offset * 4 + 4] = territory     # record + 4 territory record pointer ; 0x447e9e
        return 1     # jumps to the frame exit                   ; 0x447ea2-0x447ea7
    end
    slot = slot + 1                                              ; 0x447ea9
end
return 0     # all 50 slots taken                                ; 0x447eaf
frame pop esi; pop ebx; pop ebp; ret 0xc     # returns eax       ; 0x447eb1-0x447eb4
```
