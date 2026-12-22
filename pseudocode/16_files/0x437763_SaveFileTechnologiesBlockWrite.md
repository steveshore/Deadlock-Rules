# 0x437763 SaveFileTechnologiesBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437763 |
| Name | SaveFileTechnologiesBlockWrite |
| Range | 0x437763-0x4377ca 103 sha256:beca1be9df172bd5de4ca6901b79191375b90e2dda82e9ac65439b137050ce95 |
| System | 16 |
| File | 16_files/0x437763_SaveFileTechnologiesBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1188 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the save 0x43846e) |
| Returns | i32@eax 1 when all 36 writes succeeded, 0 at the first failed write |
| Reads | 0x498be4:technology table, records 0 to 35 of 0x28 bytes (record 0x498be4 + 0x28 x t): +0 u16 known-by-player bits, +2 u16 visible-to-player bits, +6 7 x u16 research progress of players 0 to 6 |
| Writes | none |
| Random | none |
| Calls | 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | save_layout.json#records.technologies; technologies.csv |
| Tests |  |

## What it does

Writes block 6 of the save file: for each technology 0 to 35 in order, a 0x12-byte stack buffer holding the record's known-by-player bits (+0), visible-to-player bits (+2) and the 7 research progress 16-bit values (+6), one WriteFile call each; the list position +4 and the fixed data from +0x14 are not saved. Stops and returns 0 at the first failed write.

## How it is used

Called by the save 0x43846e after the race table block; a 0 result makes the save fail.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi     # locals: 0x12-byte buffer at [ebp-0x18], bytes_written at [ebp-4] ; 0x437763-0x43776a
ptr buffer = address of local_0x18                               ; 0x43776b
i32 technology = 0                                               ; 0x43776e
while technology < 0x24 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437770
    ptr record = 0x498be4 + technology * 0x28     # technology table record (40 bytes) ; 0x437770-0x437778
    u16[buffer + 0] = u16[record + 0]     # known-by-player bits ; 0x43777e-0x437781
    u16[buffer + 2] = u16[record + 2]     # visible-to-player bits ; 0x437784-0x437788
    i32 player = 0                                               ; 0x43778c
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43778e
        u16[buffer + 4 + player * 2] = u16[record + 6 + player * 2]     # research progress of player ; 0x43778e-0x437793
        player = player + 1                                      ; 0x437798-0x43779c
    end
    i32 written = WriteFile 0x465851(argument 1 file, buffer, 0x12, address of u32 bytes_written, 0)     # bytes written not checked ; 0x43779e-0x4377aa
    if written == 0                                              ; 0x4377af-0x4377b1
        return 0     # jumps to the frame exit                   ; 0x4377b3-0x4377b5
    end
    technology = technology + 1                                  ; 0x4377b7-0x4377bb
end
return 1                                                         ; 0x4377bd
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4             ; 0x4377c2-0x4377c7
```
