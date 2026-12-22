# 0x436440 EventMessageIndexFindByNumber
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436440 |
| Name | EventMessageIndexFindByNumber |
| Range | 0x436440-0x436463 35 sha256:193211192a81857d56782d03a2723f8bb2abfbc0fb6150d9816ab5c6a947d21a |
| System | 13 |
| File | 13_interface/0x436440_EventMessageIndexFindByNumber.md |
| Status | written |
| Build order | 0 |
| Tracker | 1156 |
| Rules | Appendix: Event messages |
| Arguments | stdcall ret 4; number:i32@[ebp+8] (event message number) |
| Returns | i32@eax the index of the record, 0 to 97; 0 when no record has the number |
| Reads | 0x47a8a6:i16 event message table + 6 message number (18-byte records from 0x47a8a0, indexed) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x436463 EventLogEntryPriorityCompare; 0x4364c0 EventMessageDialogEntryShow; 0x4366e5 EventMessageDialogProcedure; 0x436e83 EventLogHighestPriorityEntryDiscard; 0x436f73 EventLogEntryAdd; 0x437021 EventMessagePost; 0x43722d EventMessageLogHasMessageToShow; 0x458efa EventLogDialogRowDraw |
| Data | events.json#tables.event_messages |
| Tests |  |

## What it does

Returns the index of the first record of the event message table that has the given message number, or 0 (the record "No event.") when none has it.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x436440-0x436441
i32 number = argument 1                                      ; 0x436443
i32 index = 0                                                ; 0x436446
while index < 98 (signed)     # tested at the end of each pass; the first pass always runs ; 0x436458-0x43645b
    if number == sx16(i16[0x47a8a6 + index * 18])     # event message table + 6, the message number of record index ; 0x436448-0x436453
        return index     # jumps to the frame exit           ; 0x436455
    end
    index = index + 1                                        ; 0x436457
end
return 0     # not found: record 0, "No event."              ; 0x43645d
frame pop ebp; ret 4                                         ; 0x43645f-0x436460
```
