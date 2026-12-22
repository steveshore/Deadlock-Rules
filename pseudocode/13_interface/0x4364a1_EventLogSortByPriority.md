# 0x4364a1 EventLogSortByPriority
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4364a1 |
| Name | EventLogSortByPriority |
| Range | 0x4364a1-0x4364c0 31 sha256:c208d02751601f05522b541380a3ac7ecefdc9d96bf73f7339b61e4a69d01578 |
| System | 13 |
| File | 13_interface/0x4364a1_EventLogSortByPriority.md |
| Status | written |
| Build order | 3 |
| Tracker | 1158 |
| Rules | Appendix: Event messages |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x5720d8:i32 message log count; 0x571db8:message log entries, 16 bytes each (the address is passed to QuickSort, which reads the entries) |
| Writes | 0x571db8-0x5720d8:message log entries, put in order by QuickSort 0x464ab4 |
| Random | none |
| Calls | 0x464ab4 QuickSort |
| Called by | 0x436e83 EventLogHighestPriorityEntryDiscard; 0x43727e EventLogSortAndCurrentEventsDialogOpen |
| Data | none |
| Tests |  |

## What it does

Sorts this turn's message log by priority, highest first. Messages of equal priority come in the order the sort routine leaves, the same each time for the same log.

## How it is used

Called before Current Events opens (0x43727e) and by the make-room step of a full log (0x436e83), which then looks at the first entry.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4364a1-0x4364a2
QuickSort 0x464ab4(0x571db8 message_log_entries, u32[0x5720d8] message_log_count, 16, 0x436463)     # 16 bytes an entry, compare routine EventLogEntryPriorityCompare; cdecl, the caller removes 16 bytes ; 0x4364a4-0x4364bb
frame pop ebp; ret                                           ; 0x4364be-0x4364bf
```
