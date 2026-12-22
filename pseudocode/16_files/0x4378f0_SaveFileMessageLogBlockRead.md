# 0x4378f0 SaveFileMessageLogBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4378f0 |
| Name | SaveFileMessageLogBlockRead |
| Range | 0x4378f0-0x437992 162 sha256:7119d3c42977522b82bb55fb2a8a24240faaa5faa1b17370da23b7d8bfd0304b |
| System | 16 |
| File | 16_files/0x4378f0_SaveFileMessageLogBlockRead.md |
| Status | written |
| Build order | 6 |
| Tracker | 1191 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file, from the load 0x438579) |
| Returns | i32@eax 1 when every entry was read and added; 0 at the first failed ReadFile or when the add 0x436f73 fails (out of memory) |
| Reads | 0x5720d8:i32 message log count (set from the game header +0x3c by 0x4375a8, read before the log is cleared); the save file, block 7: per entry a 0xc-byte head (u16 message number, u16 text length L, u32 value 1, u32 value 2) and L bytes of text |
| Writes | 0x571dc0:u32 message log entry +8 value 1 (entry i at 0x571db8 + 16 x i); 0x571dc4:u32 message log entry +0xc value 2; the log itself through 0x4371aa (clear) and 0x436f73 (add: entry +0 number, +4 text pointer, the text area 0x4d1ed4, count 0x5720d8) |
| Random | none |
| Calls | 0x4371aa MessageLogClear; 0x465827; 0x436f73 EventLogEntryAdd |
| Called by | 0x438579 SavedGameFileRead |
| Data | save_layout.json#records.message_log |
| Tests |  |

## What it does

Reads block 7 of the save file: takes the message log count from 0x5720d8 (set by the header block), clears the log (0x4371aa), then for each entry reads the 0xc-byte head and the text into a 0x400-byte stack buffer, stores the two values in slot i and adds the text with its message number through the log's add routine 0x436f73. Returns 0 at the first failed read or failed add, else 1.

## How it is used

Called by the load 0x438579 after the technologies block; a 0 result makes the load fail with the 'is corrupt' box. Its writer is SaveFileMessageLogBlockWrite 0x437831.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x410; push ebx; push esi; push edi     # locals: text buffer [ebp-0x410] (0x400 bytes), 0xc-byte head at [ebp-0x10], bytes_read [ebp-4] ; 0x4378f0-0x4378fb
u32 file = argument 1                                            ; 0x4378fc
i32 count = i32[0x5720d8]     # message log count, set from the game header +0x3c by the header reader ; 0x4378ff
MessageLogClear 0x4371aa()     # clear the message log: entries, count 0x5720d8 = 0, text area ; 0x437905
i32 entry = 0                                                    ; 0x43790a
if count > entry (signed)                                        ; 0x43790c-0x43790e
    while count > entry (signed)     # tested at the end of each pass; the first pass always runs ; 0x437980-0x437982
        i32 read_ok = ReadFile 0x465827(file, address of head, 0xc, address of u32 bytes_read, 0)     # bytes_read not checked ; 0x437910-0x43791d
        if read_ok == 0, return 0     # jumps to 0x437942      ; 0x437922-0x437924
        read_ok = ReadFile 0x465827(file, address of text buffer, sx16(i16 head.length), address of bytes_read, 0)     # head +2 at [ebp-0xe]; not checked against the 0x400-byte buffer ; 0x437926-0x437939
        if read_ok == 0                                          ; 0x43793e-0x437940
            return 0                                             ; 0x437942-0x437944
        end
        u32[0x571dc0 + entry * 16] = u32 head.value1     # head +4 at [ebp-0xc] to log entry +8 (log 0x571db8) ; 0x437946-0x43794e
        u32[0x571dc4 + entry * 16] = u32 head.value2     # head +8 at [ebp-8] to log entry +0xc ; 0x437954-0x43795c
        i32 added = EventLogEntryAdd 0x436f73(address of text buffer, sx16(i16 head.number), sx16(i16 head.length))     # add the text to the log as message number head +0 ([ebp-0x10]); -1 when out of memory ; 0x437962-0x437973
        if added + 1 == 0                                        ; 0x437978-0x437979
            return 0     # jumps to the frame exit               ; 0x43797b-0x43797d
        end
        entry = entry + 1                                        ; 0x43797f
    end
end
return 1                                                         ; 0x437984
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x437989-0x43798f
```
