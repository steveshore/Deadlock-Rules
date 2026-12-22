# 0x43722d EventMessageLogHasMessageToShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43722d |
| Name | EventMessageLogHasMessageToShow |
| Range | 0x43722d-0x43727e 81 sha256:2eb7dedbbd26b0230fcb4e690810a195610fd968e28af3ce14da83ee4f31e086 |
| System | 13 |
| File | 13_interface/0x43722d_EventMessageLogHasMessageToShow.md |
| Status | written |
| Build order | 1 |
| Tracker | 1174 |
| Rules | Appendix: Event messages |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when some logged message would be shown; 0 when none would |
| Reads | 0x5720d8:i32 message log count; 0x571db8:i32 message log entries + 0 message number (16-byte entries, indexed); 0x47a8a0:event message table, 18-byte records (the address is the base of the two fields); 0x47a8a2:ptr event message table + 2 handler; 0x47a8a8:i16 event message table + 8 category; 0x47fafc:i32 Message Viewing Options switches (16, one per category: 0 ignore, 1 log and show, 2 log only); 0x47faf8:u32 Change Borders setting, read as the switch of category -1 |
| Writes | none |
| Random | none |
| Calls | 0x436440 EventMessageIndexFindByNumber |
| Called by | 0x44269b StartOfTurnMessagesPost |
| Data | events.json#tables.event_messages; setup.json#tables.message_switches |
| Tests |  |

## What it does

Returns 1 when this turn's message log holds a message that Current Events would show: one whose record has a handler and whose category switch is 1; else 0. For category -1 the setting just before the switches, 0x47faf8, is read, as in the show routine 0x4364c0.

## How it is used

StartOfTurnMessagesPost calls it only while the Auto End timer is off (0x47fb78 = 0) and posts message 69 when it returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x43722d-0x437231
ptr event_message_table = 0x47a8a0     # 18-byte records     ; 0x437232
i32 entry = 0                                                ; 0x437237
while entry < i32[0x5720d8] message_log_count (signed)     # tested before each pass; the jump at 0x437239 enters the loop at this test ; 0x437239, 0x437270-0x437276
    i32 record = EventMessageIndexFindByNumber 0x436440(i32[0x571db8 + entry * 16])     # the entry's message number ; 0x43723b-0x437247
    i32 category = sx16(i16[event_message_table + record * 18 + 8])     # 0 to 13, or -1 ; 0x43724c-0x43724f
    if ptr[event_message_table + record * 18 + 2] != 0     # the record's handler; only record 0, "No event.", has none ; 0x437254-0x43725c
        if i32[0x47fafc + category * 4] == 1     # the category's Message Viewing Options switch: 1 = log it and show it; category -1 reads 0x47faf8, the Change Borders setting ; 0x43725e-0x437266
            return 1     # jumps to the frame exit           ; 0x437268-0x43726d
        end
    end
    entry = entry + 1                                        ; 0x43726f
end
return 0                                                     ; 0x437278
frame pop esi; pop ebx; pop ebp; ret                         ; 0x43727a-0x43727d
```
