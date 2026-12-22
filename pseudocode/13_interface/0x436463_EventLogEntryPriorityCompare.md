# 0x436463 EventLogEntryPriorityCompare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436463 |
| Name | EventLogEntryPriorityCompare |
| Range | 0x436463-0x4364a1 62 sha256:81be7419d16afec764e95535c9d3f41622032adb896b161f97a198a58f3b48d5 |
| System | 13 |
| File | 13_interface/0x436463_EventLogEntryPriorityCompare.md |
| Status | written |
| Build order | 1 |
| Tracker | 1157 |
| Rules | Appendix: Event messages |
| Arguments | cdecl; first_entry:ptr@[ebp+8] (message log entry); second_entry:ptr@[ebp+0xc] (message log entry) |
| Returns | i32@eax the second message's priority minus the first's; -1 when the two are equal |
| Reads | first_entry + 0 (i32 message number); second_entry + 0 (i32 message number); 0x47a8a0:i16 event message table + 0 priority (18-byte records, indexed) |
| Writes | none |
| Random | none |
| Calls | 0x436440 EventMessageIndexFindByNumber |
| Called by | ptr in 0x4364a1 |
| Data | events.json#tables.event_messages |
| Tests |  |

## What it does

Compare routine for sorting the message log: returns the second entry's priority minus the first's, so the highest priority comes first. Equal priorities give -1, never 0.

## How it is used

Passed to QuickSort 0x464ab4 by EventLogSortByPriority 0x4364a1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x436463-0x436467
ptr first_entry = argument 1                                 ; 0x436468
ptr second_entry = argument 2                                ; 0x43646b
i32 first_record = EventMessageIndexFindByNumber 0x436440(i32[first_entry + 0])     # + 0 message number of the log entry ; 0x43646e-0x436475
i32 second_record = EventMessageIndexFindByNumber 0x436440(i32[second_entry + 0]) ; 0x436477-0x436479
i32 difference = sx16(i16[0x47a8a0 + second_record * 18]) - sx16(i16[0x47a8a0 + first_record * 18])     # event message table + 0 priority: above 0 when the second entry has the higher priority ; 0x43647e-0x436494
if difference == 0                                           ; 0x436496-0x436498
    difference = -1     # equal priorities: the first argument counts as the earlier one, in whichever order the two are passed ; 0x43649a
end
# returns difference in eax
return difference                                                ; 0x4364a0
frame pop esi; pop ebx; pop ebp; ret                         ; 0x43649d-0x4364a0
```
