# 0x4377ca SaveFileTechnologiesBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4377ca |
| Name | SaveFileTechnologiesBlockRead |
| Range | 0x4377ca-0x437831 103 sha256:7f4a73ec576efa343605cd50a7701ace5a6eecf612d373148901427d633950d4 |
| System | 16 |
| File | 16_files/0x4377ca_SaveFileTechnologiesBlockRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1189 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the load 0x438579) |
| Returns | i32@eax 1 when all 36 reads succeeded, 0 at the first failed read |
| Reads | none |
| Writes | 0x498be4:technology table, records 0 to 35 of 0x28 bytes (record 0x498be4 + 0x28 x t): +0 u16 known-by-player bits, +2 u16 visible-to-player bits, +6 7 x u16 research progress of players 0 to 6 |
| Random | none |
| Calls | 0x465827 |
| Called by | 0x438579 SavedGameFileRead |
| Data | save_layout.json#records.technologies; technologies.csv |
| Tests |  |

## What it does

Reads block 6 of the save file: for each technology 0 to 35 in order, reads 0x12 bytes into a stack buffer and copies them back to the record's known-by-player bits (+0), visible-to-player bits (+2) and 7 research progress 16-bit values (+6). A failed read returns 0 at once, with the technologies before it already restored.

## How it is used

Called by the load 0x438579 after the race table reader; a 0 result makes the load fail.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi     # locals: 0x12-byte buffer at [ebp-0x18], bytes_read at [ebp-4] ; 0x4377ca-0x4377d1
ptr buffer = address of local_0x18                               ; 0x4377d2
i32 technology = 0                                               ; 0x4377d5
while technology < 0x24 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4377d7
    i32 read = ReadFile 0x465827(argument 1 file, buffer, 0x12, address of u32 bytes_read, 0)     # bytes read not checked ; 0x4377d7-0x4377e3
    if read == 0                                                 ; 0x4377e8-0x4377ea
        return 0     # jumps to the frame exit; the technologies before this one are already restored ; 0x4377ec-0x4377ee
    end
    ptr record = 0x498be4 + technology * 0x28     # technology table record (40 bytes) ; 0x4377f0-0x4377f8
    u16[record + 0] = u16[buffer + 0]     # known-by-player bits ; 0x4377fe-0x437801
    u16[record + 2] = u16[buffer + 2]     # visible-to-player bits ; 0x437804-0x437808
    i32 player = 0                                               ; 0x43780c
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43780e
        u16[record + 6 + player * 2] = u16[buffer + 4 + player * 2]     # research progress of player ; 0x43780e-0x437813
        player = player + 1                                      ; 0x437818-0x43781c
    end
    technology = technology + 1                                  ; 0x43781e-0x437822
end
return 1                                                         ; 0x437824
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4             ; 0x437829-0x43782e
```
