# 0x436e83 EventLogHighestPriorityEntryDiscard
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436e83 |
| Name | EventLogHighestPriorityEntryDiscard |
| Range | 0x436e83-0x436f73 240 sha256:6cbe0ff1981afc8f3ae617b0889fbf4ab91490b77516b48e7d1e028f0f23ab0a |
| System | 13 |
| File | 13_interface/0x436e83_EventLogHighestPriorityEntryDiscard.md |
| Status | written |
| Build order | 4 |
| Tracker | 1168 |
| Rules | Appendix: Event messages |
| Arguments | stdcall ret 4; priority:i32@[ebp+8] (priority of the message that needs room) |
| Returns | i32@eax 1 when an entry was discarded; 0 when the log is empty or its highest priority is above the given one |
| Reads | 0x5720d8:i32 message log count; 0x571db8:i32 message log entries + 0 message number (16-byte entries); 0x571dbc:ptr message log entries + 4 text pointer (up to and with the slot after the last entry: 0x5720dc with 50 entries); 0x571dc8:message log entry 1 (the address is passed to the memory move); 0x47a8a0:i16 event message table + 0 priority (18-byte records, indexed); 0x47a85c:ptr next free byte of the message log text area 0x4d1ed4 |
| Writes | 0x571db8-0x5720d8:message log entries, sorted, then moved up one place; 0x571dbc:ptr message log entries + 4 text pointer, lowered for texts behind the removed one; 0x571da8:one entry before the log, the base for the address of the last entry, which is cleared (16 bytes); 0x47a85c:ptr next free byte of the message log text area; the text area 0x4d1ed4 (texts moved down, the freed end cleared); 0x5720d8:i32 message log count |
| Random | none |
| Calls | 0x4364a1 EventLogSortByPriority; 0x436440 EventMessageIndexFindByNumber; 0x45f3e4; 0x45f300; 0x45f34c |
| Called by | 0x436f73 EventLogEntryAdd; 0x437021 EventMessagePost |
| Data | events.json#tables.event_messages |
| Tests |  |

## What it does

Makes room in the message log: sorts it and, when the first entry's priority is not above the given one, discards that entry with its text and closes the gaps. It returns 1 when an entry was discarded, else 0.

## How it is used

Called by the log's add routine 0x436f73 while the text area has no room for a new text, and by EventMessagePost 0x437021 when 50 entries are logged.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x436e83-0x436e87
if i32[0x5720d8] message_log_count == 0                      ; 0x436e88-0x436e8f
    return 0     # nothing to discard                        ; 0x436f6b
end
EventLogSortByPriority 0x4364a1()     # highest priority first ; 0x436e95
i32 record = EventMessageIndexFindByNumber 0x436440(i32[0x571db8])     # the message number of entry 0 ; 0x436e9a-0x436ea0
if sx16(i16[0x47a8a0 + record * 18]) > argument 1 priority (signed)     # event message table + 0 priority ; 0x436ea5-0x436eb3
    return 0     # the first logged message has a higher priority than the new one: it stays ; 0x436f6b
end
i32 removed_length = strlen 0x45f3e4(ptr[0x571dbc]) + 1     # the text of entry 0 with its terminating 0; C runtime, pop ecx removes the argument ; 0x436eb9-0x436ec7
ptr removed_text = ptr[0x571dbc]                             ; 0x436ec8
memmove 0x45f300(removed_text, ptr[0x571dbc] + removed_length, ptr[0x47a85c] next_free_byte - (ptr[0x571dbc] + removed_length))     # destination, source, length: moves the texts behind it down; C runtime, cdecl ; 0x436ece-0x436ee5
ptr[0x47a85c] next_free_byte = ptr[0x47a85c] - removed_length ; 0x436ee8
memset 0x45f34c(ptr[0x47a85c], 0, removed_length)     # clears the freed end of the texts; C runtime, cdecl ; 0x436eee-0x436efc
i32 entry = 1                                                ; 0x436eff
while entry <= i32[0x5720d8] (signed)     # tested before each pass; the jump at 0x436f04 enters the loop at this test; the last pass looks at the slot after the last entry (with 50 entries its pointer is 0x5720dc, the handle of CTL3D32.DLL, which is 0 in this version, so nothing is changed) ; 0x436f04, 0x436f1f-0x436f25
    if removed_text < ptr[0x571dbc + entry * 16] (unsigned)     # the entry's text lay behind the removed one ; 0x436f06-0x436f11
        ptr[0x571dbc + entry * 16] = ptr[0x571dbc + entry * 16] - removed_length ; 0x436f13-0x436f18
    end
    entry = entry + 1                                        ; 0x436f1e
end
memmove 0x45f300(0x571db8, 0x571dc8, (i32[0x5720d8] - 1) << 4)     # entries 1 and later move up one place ; 0x436f27-0x436f40
memset 0x45f34c(0x571da8 + (i32[0x5720d8] << 4), 0, 16)     # clears the last entry (entry count - 1: 0x571da8 is one entry before the log) ; 0x436f43-0x436f5b
i32[0x5720d8] = i32[0x5720d8] - 1                            ; 0x436f5e
return 1     # an entry was discarded; jumps to the frame exit ; 0x436f64-0x436f69
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x436f6d-0x436f70
```
