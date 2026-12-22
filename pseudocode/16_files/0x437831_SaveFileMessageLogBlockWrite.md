# 0x437831 SaveFileMessageLogBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437831 |
| Name | SaveFileMessageLogBlockWrite |
| Range | 0x437831-0x4378f0 191 sha256:9e5973ce3d62e31abb8888f929b6df82a4c9586b90cc1ff971e93ad22e081b5f |
| System | 16 |
| File | 16_files/0x437831_SaveFileMessageLogBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1190 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the save 0x43846e) |
| Returns | i32@eax 1 when every entry was written, 0 at the first failed write |
| Reads | 0x5720d8:i32 message log count (0 to 50); 0x571db8:message log, 16-byte entries (entry i at 0x571db8 + 16 x i): +0 u16 message number, +4 ptr text, +8 u32 value 1, +0xc u32 value 2; the text each entry points to |
| Writes | none |
| Random | none |
| Calls | 0x4658ab; 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | save_layout.json#records.message_log |
| Tests |  |

## What it does

Writes block 7 of the save file: for each message log entry 0 up to, but not including, the count 0x5720d8, a 0xc-byte head (u16 message number, u16 text length L = min(lstrlen of the text, 0x3ff), u32 value 1, u32 value 2), then L bytes of the text with no terminating 0, so a longer text is cut to 0x3ff bytes. Stops and returns 0 at the first failed write.

## How it is used

Called by the save 0x43846e after the technologies block; a 0 result makes the save fail. Its reader is 0x4378f0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi     # locals: 0xc-byte head at [ebp-0x18], bytes_written [ebp-0xc], limit [ebp-8], length [ebp-4] ; 0x437831-0x437839
u32 file = argument 1                                            ; 0x43783a
ptr log = 0x571db8     # message log, 16-byte entries        ; 0x43783d
i32 entry = 0                                                    ; 0x437842
while entry < i32[0x5720d8] (signed)     # message log count; tested before each pass (the jump at 0x437844 goes to the test first) ; 0x437844, 0x4378d6-0x4378dc
    u16 head.number = u16[log + entry * 16 + 0]     # message number; head +0 at [ebp-0x18] ; 0x437849-0x437852
    i32 length = lstrlenA 0x4658ab(u32[log + entry * 16 + 4])     # text pointer ; 0x437856-0x437864
    i32 limit = 0x3ff                                            ; 0x437867
    if limit >= length (signed)                                  ; 0x43786e-0x437874
        u16 head.length = trunc16(length)     # head +2, read through the address of length ; 0x43787b-0x437881
    else
        head.length = trunc16(limit)     # head +2, read through the address of limit ; 0x437876-0x437879, 0x43787e
    end
    u32 head.value1 = u32[log + entry * 16 + 8]     # head +4  ; 0x437885-0x43788e
    u32 head.value2 = u32[log + entry * 16 + 0xc]     # head +8 ; 0x437891-0x43789a
    i32 written = WriteFile 0x465851(file, address of head, 0xc, address of u32 bytes_written, 0)     # bytes written not checked ; 0x43789d-0x4378aa
    if written == 0                                              ; 0x4378af-0x4378b1
        return 0     # jumps to the frame exit                   ; 0x4378d1-0x4378d3
    end
    written = WriteFile 0x465851(file, u32[log + entry * 16 + 4], sx16(head.length), address of bytes_written, 0)     # the text, no terminating 0 ; 0x4378b3-0x4378c8
    if written == 0, return 0     # falls into 0x4378d1 above   ; 0x4378cd-0x4378cf
    entry = entry + 1                                            ; 0x4378d5
end
return 1                                                         ; 0x4378e2
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x4378e7-0x4378ed
```
