# 0x447f13 EventHandlerNoEvent
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447f13 |
| Name | EventHandlerNoEvent |
| Range | 0x447f13-0x447f22 15 sha256:d23d8022bc2060b1461864c8cbf1b7f57b6bdbdf60bd94f53c4c73b653898062 |
| System | 10 |
| File | 10_missions_events/0x447f13_EventHandlerNoEvent.md |
| Status | written |
| Build order | 1 |
| Tracker | 1593 |
| Rules | F15.1 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record) |
| Returns | none (eax as EventRecordClear 0x447efd leaves it) |
| Reads | none |
| Writes | record+0x0-0x1c:u8 the whole event record set to 0 (through EventRecordClear 0x447efd) |
| Random | none |
| Calls | 0x447efd EventRecordClear |
| Called by | ptr@0x4808e4 |
| Data | events.json#tables.random_event_handlers |
| Tests | T3-0x447f13-01 |

## What it does

Handler of event type 0, 'NoEvent' (entry 0 of the handler table 0x4808e4, whose name table 0x480908 starts with 'NoEvent'): frees the record.

## How it is used

Reached only through entry 0 of the handler table 0x4808e4; the event step skips records of type 0 (0x4487c7-0x4487ca), so it never runs.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x447f13-0x447f14
EventRecordClear 0x447efd(record)     # record = argument 1      ; 0x447f16-0x447f19
frame pop ebp; ret 4                                             ; 0x447f1e-0x447f1f
```
