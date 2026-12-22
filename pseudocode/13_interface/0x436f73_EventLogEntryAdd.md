# 0x436f73 EventLogEntryAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436f73 |
| Name | EventLogEntryAdd |
| Range | 0x436f73-0x437021 174 sha256:5385b3cf0854055827caab1346c7322d8e6a42cbbcf301257667134e3ccf18c9 |
| System | 13 |
| File | 13_interface/0x436f73_EventLogEntryAdd.md |
| Status | written |
| Build order | 5 |
| Tracker | 1169 |
| Rules | Appendix: Event messages |
| Arguments | stdcall ret 0xc; text:ptr@[ebp+8] (finished message text); message:i32@[ebp+0xc] (event message number); text_length:i32@[ebp+0x10] (bytes of the text without a terminating 0) |
| Returns | i32@eax the index of the new entry; -1 when no room could be made |
| Reads | 0x47a8a0:i16 event message table + 0 priority (18-byte records, indexed); 0x47a85c:ptr next free byte of the message log text area 0x4d1ed4; 0x4d2ad3:end limit of the texts, 0xbff bytes into the text area (the address is used as a number); 0x5720d8:i32 message log count; 0x571dbc:ptr message log entries + 4 text pointer (as just set); 0x47d3b8:text 'Not enough memory to log event.' |
| Writes | 0x571db8:i32 message log entries + 0 message number; 0x571dbc:ptr message log entries + 4 text pointer; 0x47a85c:ptr next free byte of the message log text area; the text area 0x4d1ed4 (the new text and its terminating 0); 0x5720d8:i32 message log count; through 0x436e83: entries and texts discarded to make room |
| Random | none |
| Calls | 0x436440 EventMessageIndexFindByNumber; 0x436e83 EventLogHighestPriorityEntryDiscard; 0x430287 DebugLogMessageWrite; 0x45f4c4 |
| Called by | 0x437021 EventMessagePost; 0x4378f0 SaveFileMessageLogBlockRead |
| Data | events.json#tables.event_messages; strings.json#tables.code_literals |
| Tests |  |

## What it does

Adds a message and its text to this turn's message log and returns its entry number. While the text area has no room it discards the logged message of highest priority (0x436e83); when that is refused it writes a debug line and returns -1.

## How it is used

EventMessagePost 0x437021 calls it after its own check for 50 entries (0x437064); SaveFileMessageLogBlockRead 0x4378f0 calls it for each saved entry with no check of the count. The entry's two values at +8 and +0xc are not set here.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x436f73-0x436f78
i32 text_size = argument 3 text_length                       ; 0x436f79
i32 message = argument 2                                     ; 0x436f7c
i32 record = EventMessageIndexFindByNumber 0x436440(message) ; 0x436f7f-0x436f80
i32 priority = sx16(i16[0x47a8a0 + record * 18])     # event message table + 0 priority ; 0x436f85-0x436f88
text_size = text_size + 1     # room for the terminating 0   ; 0x436f90
while ptr[0x47a85c] next_free_byte + text_size >= 0x4d2ad3 (unsigned)     # tested before each pass; the jump at 0x436f91 enters the loop at this test; 0x4d2ad3 is 0xbff bytes into the text area 0x4d1ed4 ; 0x436f91, 0x436fac-0x436fb8
    if EventLogHighestPriorityEntryDiscard 0x436e83(priority) == 0     # nothing could be discarded: the log is empty or holds a message of higher priority ; 0x436f93-0x436f9b
        DebugLogMessageWrite 0x430287(0x47d3b8 "Not enough memory to log event.") ; 0x436f9d-0x436fa2
        return -1     # jumps to the frame exit              ; 0x436fa7-0x436faa
    end
end
ptr[0x571dbc + i32[0x5720d8] message_log_count * 16] = ptr[0x47a85c]     # the new entry's text pointer ; 0x436fba-0x436fc8
ptr[0x47a85c] = ptr[0x47a85c] + text_size                    ; 0x436fce
strncpy 0x45f4c4(ptr[0x571dbc + i32[0x5720d8] * 16], argument 1 text, text_size)     # C runtime, cdecl: copies at most text_size bytes and fills the rest with 0 ; 0x436fd4-0x436feb
u8[ptr[0x571dbc + i32[0x5720d8] * 16] + text_size - 1] = 0     # the terminating 0 ; 0x436fee-0x436ffc
i32[0x571db8 + i32[0x5720d8] * 16] = message     # the new entry's message number, stored as 32 bits ; 0x437001-0x437009
i32 new_entry = i32[0x5720d8]                                ; 0x43700f
i32[0x5720d8] = i32[0x5720d8] + 1                            ; 0x437014
# returns new_entry in eax
return new_entry                                                 ; 0x43701e
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc            ; 0x43701a-0x43701e
```
