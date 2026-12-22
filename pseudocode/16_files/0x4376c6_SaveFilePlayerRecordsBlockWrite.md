# 0x4376c6 SaveFilePlayerRecordsBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4376c6 |
| Name | SaveFilePlayerRecordsBlockWrite |
| Range | 0x4376c6-0x4376ed 39 sha256:108c9b58d93452407ffcd4381599e8d7d1c26c8186d040aaaef4db7972d1c260 |
| System | 16 |
| File | 16_files/0x4376c6_SaveFilePlayerRecordsBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1184 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the save 0x43846e) |
| Returns | i32@eax the WriteFile result: not 0 when the write succeeded, 0 when it failed |
| Reads | 0x47fb48:u32 player count; 0x4ed50c:player count x 0x1092 bytes from the player records (the 7 records of 0x25e bytes, slot p at 0x4ed50c + 0x25e x p, then (player count - 1) x 0x1092 bytes of the memory after them: the world cells 0x4ee59e and, with 5 or more players, the start of the territory array 0x4f241e) |
| Writes | none |
| Random | none |
| Calls | 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | save_layout.json#records.player |
| Tests |  |

## What it does

Writes block 4 of the save file: player count x 0x1092 bytes from the player records 0x4ed50c with one WriteFile call. 0x1092 is the size of all 7 records (7 x 0x25e), so the block holds all 7 records and then (player count - 1) x 0x1092 bytes of the memory that follows them (the size is a signed 32-bit product, lower 32 bits kept).

## How it is used

Called by the save 0x43846e after the world seeds block; a 0 result makes the save fail.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx     # the 4-byte local bytes_written ; 0x4376c6-0x4376c9
u32 size = u32[0x47fb48] * 0x1092     # player count x 0x1092 (signed multiply, lower 32 bits kept); 0x1092 is all 7 records of 0x25e bytes, not one ; 0x4376ca-0x4376da
i32 result = WriteFile 0x465851(argument 1 file, 0x4ed50c player records, size, address of u32 bytes_written, 0)     # bytes written not checked ; 0x4376db-0x4376e3
return result                                                    ; 0x4376ea
frame pop ecx; pop ebp; ret 4     # returns result in eax: not 0 when the write succeeded ; 0x4376e8-0x4376ea
```
